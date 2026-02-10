import json
import numpy as np
from app import app, db
from sqlalchemy import text
from dbModels import Enroll, SummaryCoordinates, SummaryCluster, Course, Topic, User
from learning_summary_core import update_cumulative_polyline, rad_plot_axes, radial_centroid, cluster_summaries, extract_keywords_for_text

def run_migration():
    with app.app_context():
        print("--- Step 1: Updating Schema ---")
        try:
            # Add cluster_id to enroll table if it doesn't exist
            db.session.execute(text("ALTER TABLE enroll ADD COLUMN cluster_id INT NULL;"))
            db.session.execute(text("ALTER TABLE enroll ADD CONSTRAINT fk_enroll_cluster FOREIGN KEY (cluster_id) REFERENCES summary_cluster(id);"))
            db.session.commit()
            print("Successfully added cluster_id to enroll table.")
        except Exception as e:
            db.session.rollback()
            print(f"Schema update (enroll.cluster_id) failed or already exists: {e}")

        try:
            # Ensure topic_id in summary_cluster can be NULL
            db.session.execute(text("ALTER TABLE summary_cluster MODIFY topic_id INT NULL;"))
            db.session.commit()
            print("Successfully ensured summary_cluster.topic_id is nullable.")
        except Exception as e:
            db.session.rollback()
            print(f"Schema update (summary_cluster.topic_id) failed or already exists: {e}")

        print("\n--- Step 2: Backfilling Enrollments ---")
        courses = Course.query.all()
        for course in courses:
            print(f"Processing Course: {course.name} (ID: {course.id})")
            
            # Fetch topics to know dimensions
            topics = Topic.query.filter_by(course_id=course.id).order_by(Topic.id).all()
            if not topics:
                print(f"  No topics found for course {course.id}. Skipping.")
                continue
            
            num_topics = len(topics)
            tlen, theta = rad_plot_axes(num_topics, 1, 1)
            
            enrolls = Enroll.query.filter_by(course_id=course.id).all()
            for enroll in enrolls:
                # Find all summaries for this enrollment
                summaries = SummaryCoordinates.query.filter_by(enroll_id=enroll.id).all()
                if not summaries:
                    continue
                
                # Aggregate polylines
                cumulative_poly = None
                for sc in summaries:
                    sc_poly = json.loads(sc.polyline) if sc.polyline else []
                    if not sc_poly: continue
                    
                    # Convert list of dicts to list of floats if needed
                    if isinstance(sc_poly, list) and len(sc_poly) > 0 and isinstance(sc_poly[0], dict):
                        new_vals = [p['y'] for p in sc_poly]
                    else:
                        new_vals = sc_poly
                    
                    if cumulative_poly is None:
                        cumulative_poly = new_vals
                    else:
                        cumulative_poly = np.maximum(cumulative_poly, new_vals).tolist()
                
                if cumulative_poly:
                    enroll.polyline = json.dumps(cumulative_poly)
                    cx, cy = radial_centroid(np.array(cumulative_poly), tlen, theta)
                    enroll.x_coordinate = cx
                    enroll.y_coordinate = cy
                    print(f"  Updated Enroll {enroll.id}: Pos({cx:.2f}, {cy:.2f})")

            db.session.commit()

            print(f"\n--- Step 3: Re-clustering Course {course.id} ---")
            # Same logic as routes_summary.py
            all_enrolls = Enroll.query.filter_by(course_id=course.id).all()
            enroll_polylines = []
            keywords_per_enroll = []
            active_ids = []

            for en in all_enrolls:
                if en.polyline:
                    pl = en.polyline
                    if isinstance(pl, str):
                        pl = json.loads(pl)
                    
                    # Debug print
                    arr = np.array(pl)
                    if arr.ndim > 1:
                        # If it's a list of dicts or list of lists, try to flatten or extract 'y'
                        if isinstance(pl[0], dict):
                            arr = np.array([p.get('y', 0) for p in pl], dtype=float)
                        else:
                            # If it's a list of lists, maybe take the first one or average
                            arr = arr[0] if arr.shape[0] > 0 else np.zeros(num_topics)
                    
                    arr = arr.astype(float)
                    
                    # Ensure correct length for KMeans
                    if len(arr) != num_topics:
                        print(f"  Warning: Enroll {en.id} polyline length {len(arr)} != {num_topics}. Adjusting.")
                        new_arr = np.zeros(num_topics)
                        min_len = min(len(arr), num_topics)
                        new_arr[:min_len] = arr[:min_len]
                        arr = new_arr
                    
                    enroll_polylines.append(arr)
                    active_ids.append(en.id)
                    
                    summaries = SummaryCoordinates.query.filter_by(enroll_id=en.id).all()
                    combined_text = " ".join([s.summary for s in summaries])
                    kws, _ = extract_keywords_for_text(combined_text, num_keywords=10)
                    keywords_per_enroll.append(kws)

            if len(enroll_polylines) >= 2:
                labels, top_keywords = cluster_summaries(enroll_polylines, keywords_per_enroll)
                
                # 🔹 Reset Enroll records first to avoid FK violations
                Enroll.query.filter_by(course_id=course.id).update({Enroll.cluster_id: None})
                db.session.flush()

                SummaryCluster.query.filter_by(course_id=course.id, topic_id=None).delete()
                db.session.flush()

                from collections import defaultdict
                cluster_points = defaultdict(list)
                enroll_to_label = {eid: lab for eid, lab in zip(active_ids, labels)}

                for eid, lab in enroll_to_label.items():
                    en = next((e for e in all_enrolls if e.id == eid), None)
                    if en and en.x_coordinate is not None:
                        cluster_points[int(lab)].append((float(en.x_coordinate), float(en.y_coordinate)))

                clusters_by_index = {}
                for lab, pts in cluster_points.items():
                    if not pts: continue
                    avg_cx = sum(p[0] for p in pts) / len(pts)
                    avg_cy = sum(p[1] for p in pts) / len(pts)
                    
                    cl_obj = SummaryCluster(
                        course_id=course.id,
                        topic_id=None,
                        cluster_index=int(lab),
                        centroid_x=avg_cx,
                        centroid_y=avg_cy,
                        top_keywords=top_keywords.get(lab, [])
                    )
                    db.session.add(cl_obj)
                    db.session.flush()
                    clusters_by_index[lab] = cl_obj

                for en in all_enrolls:
                    if en.id in enroll_to_label:
                        lab = enroll_to_label[en.id]
                        if lab in clusters_by_index:
                            en.cluster_id = clusters_by_index[lab].id
                
                db.session.commit()
                print(f"  Re-clustered Course {course.id} into {len(clusters_by_index)} groups.")

if __name__ == "__main__":
    run_migration()
