# routes_summary.py

from flask import Blueprint, request, jsonify
import json
import numpy as np
from flask import Blueprint, request, jsonify
from sqlalchemy import func

from dbModels import (
    db,
    SummaryCluster,
    SummaryCoordinates,
    Enroll,
    Learner,
)


from dbModels import db, Enroll, SummaryCoordinates, SummaryCluster, Topic
from learning_summary_core import (
    summary_to_coordinates,
    cluster_summaries,
    extract_keywords_for_text,
)
from topic_embeddings_loader import get_topic_embeddings

summary_bp = Blueprint("summary_bp", __name__)


@summary_bp.route("/api/summary", methods=["POST"])
def submit_learning_summary():
    try:
        data = request.get_json() or {}

        enroll_id = data.get("enroll_id")
        course_id = data.get("course_id")
        topic_id = data.get("topic_id")
        summary_text = data.get("summary_text", "")

        # ---- basic validation ----
        if not enroll_id or not course_id or not topic_id or not summary_text:
            return jsonify({"error": "Missing enroll_id, course_id, topic_id or summary_text"}), 400

        enroll = Enroll.query.get(enroll_id)
        if not enroll:
            return jsonify({"error": "Invalid enroll_id"}), 400

        # Optional: sanity check that this topic belongs to this course
        topic = Topic.query.get(topic_id)
        if not topic or topic.course_id != course_id:
            return jsonify({"error": "topic_id does not belong to given course_id"}), 400

        # ---- load topic embeddings for this course (unchanged logic) ----
        topic_embeddings = get_topic_embeddings(course_id)
        if not topic_embeddings:
            return jsonify({"error": "No topics/embeddings for this course"}), 400

        # ---- summary -> polyline + coordinates ----
        summary_polyline, _, _ = summary_to_coordinates(
            summary_text,
            topic_embeddings=topic_embeddings,
            num_keywords=10,
            beta=15.0,
        )

        # ---- Aggregation Logic (logic.py Highline) ----
        # We update the enrollment's cumulative polyline
        old_polyline_json = enroll.polyline
        
        from learning_summary_core import (
            update_cumulative_polyline, 
            beta_scale_array, 
            rad_plot_axes, 
            radial_centroid,
            extract_keywords_for_text
        )

        cumulative_poly_list = update_cumulative_polyline(old_polyline_json, summary_polyline)
        cumulative_poly_json = json.dumps(cumulative_poly_list)

        # Update 2D position based on CUMULATIVE polyline
        num_topics = len(topic_embeddings)
        tlen, theta = rad_plot_axes(num_topics, 1, 1)
        cx, cy = radial_centroid(np.array(cumulative_poly_list), tlen, theta)

        # create summary row (store the specific summary polyline for history)
        sc = SummaryCoordinates(
            enroll_id=enroll_id,
            course_id=course_id,
            topic_id=topic_id,
            summary=summary_text,
            polyline=json.dumps(summary_polyline),
            x_coordinate=cx,
            y_coordinate=cy,
        )
        db.session.add(sc)

        # Update ENROLLMENT (the course-level status)
        enroll.x_coordinate = cx
        enroll.y_coordinate = cy
        enroll.polyline = cumulative_poly_list # Assign LIST directly (db.JSON handles serialization)

        db.session.flush()  # so sc.id is available

        # ---- recompute clusters for the ENTIRE COURSE cohort (Course-level clustering) ----

        # 1. Fetch all enrollments for this course
        all_enrolls = Enroll.query.filter_by(course_id=course_id).all()

        if len(all_enrolls) < 2:
            # Only one student, just assign to cluster 0 or leave None
            db.session.commit()
            return jsonify({
                "summary_id": sc.id,
                "new_position": {"x": float(cx), "y": float(cy)},
                "course_id": course_id,
                "topic_id": topic_id,
                "cluster_id": None
            })

        # 2. Extract cumulative polylines and aggregated keywords
        enroll_polylines = []
        keywords_per_enroll = []
        active_enroll_ids = []

        for en in all_enrolls:
            if not en.polyline:
                continue
            
            # Safe handle polyline
            if isinstance(en.polyline, str):
                try:
                    pl_data = json.loads(en.polyline)
                except:
                    pl_data = []
            else:
                pl_data = en.polyline

            # Normalize: If list of dicts (old format), extract 'y'. If list of floats, use as is.
            final_pl = []
            if isinstance(pl_data, list) and len(pl_data) > 0:
                if isinstance(pl_data[0], dict) and 'y' in pl_data[0]:
                    final_pl = [p['y'] for p in pl_data]
                else:
                    final_pl = pl_data
            else:
                final_pl = pl_data

            if not final_pl: 
                continue

            # extra safety: ensure it's a list of numbers AND correct length
            try:
                numeric_pl = np.array(final_pl, dtype=float)
                
                # Filter out polylines that don't match current topic count (Fixes Inhomogeneous Shape error)
                if len(numeric_pl) != num_topics:
                    print(f"Skipping mismatch polyline len={len(numeric_pl)} expected={num_topics} for enroll {en.id}")
                    continue

                enroll_polylines.append(numeric_pl)
                active_enroll_ids.append(en.id)
            except Exception as e:
                print(f"Skipping malformed polyline for enroll {en.id}: {e}")
                continue

            # Aggregate keywords from all summaries of THIS enrollment
            summaries = SummaryCoordinates.query.filter_by(enroll_id=en.id).all()
            combined_text = " ".join([s.summary for s in summaries])
            kws, _ = extract_keywords_for_text(combined_text, num_keywords=10)
            keywords_per_enroll.append(kws)

        if not enroll_polylines:
            db.session.commit()
            return jsonify({"summary_id": sc.id})

        # 3. Cluster Enrollments
        labels, top_keywords = cluster_summaries(enroll_polylines, keywords_per_enroll)

        # 4. Update SummaryCluster table (topic_id=None for course level)
        # 🔹 Reset Enroll and SummaryCoordinates records first to avoid FK violations
        Enroll.query.filter_by(course_id=course_id).update({Enroll.cluster_id: None})
        SummaryCoordinates.query.filter_by(course_id=course_id).update({SummaryCoordinates.cluster_id: None})
        db.session.flush()

        SummaryCluster.query.filter_by(course_id=course_id, topic_id=None).delete()
        db.session.flush()

        from collections import defaultdict
        cluster_points = defaultdict(list)

        # Group positions to find centroids
        enroll_to_label = {eid: lab for eid, lab in zip(active_enroll_ids, labels)}

        for eid, lab in enroll_to_label.items():
            en = next((e for e in all_enrolls if e.id == eid), None)
            if en and en.x_coordinate is not None and en.y_coordinate is not None:
                cluster_points[int(lab)].append((float(en.x_coordinate), float(en.y_coordinate)))

        # Create new clusters
        clusters_by_index = {}
        for lab, pts in cluster_points.items():
            if not pts: continue
            avg_cx = sum(p[0] for p in pts) / len(pts)
            avg_cy = sum(p[1] for p in pts) / len(pts)
            
            cluster_obj = SummaryCluster(
                course_id=course_id,
                topic_id=None, # Course-level
                cluster_index=int(lab),
                centroid_x=avg_cx,
                centroid_y=avg_cy,
                top_keywords=top_keywords.get(lab, [])
            )
            db.session.add(cluster_obj)
            db.session.flush()
            clusters_by_index[lab] = cluster_obj

        # 5. Assign cluster_id to enrollments
        for en in all_enrolls:
            if en.id in enroll_to_label:
                lab = enroll_to_label[en.id]
                cluster_obj = clusters_by_index.get(int(lab))
                if cluster_obj:
                    en.cluster_id = cluster_obj.id

        db.session.commit()

        return jsonify({
            "summary_id": sc.id,
            "new_position": {"x": float(cx), "y": float(cy)},
            "course_id": course_id,
            "topic_id": topic_id,
            "cluster_id": enroll.cluster_id,
            "cluster_index": enroll.cluster.cluster_index if enroll.cluster else None,
            "cluster_keywords": clusters_by_index.get(enroll_to_label.get(enroll.id)).top_keywords if enroll.id in enroll_to_label and clusters_by_index.get(enroll_to_label.get(enroll.id)) else []
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e), "message": "Internal Server Error"}), 500
# Removed legacy get_summary_clusters. 
# Topic-aware clusters are now handled by routes_clusters.py
