
# Assume we are running from inside the Backend directory
import json
import numpy as np
from app import app, db
from dbModels import Enroll, SummaryCoordinates, SummaryCluster
from learning_summary_core import cluster_summaries, extract_keywords_for_text

def backfill_clusters():
    with app.app_context():
        print("Starting backfill for Course-Wide Clusters...")
        
        # 1. Get all distinct course IDs
        course_ids = [r[0] for r in db.session.query(Enroll.course_id).distinct().all()]
        print(f"Found {len(course_ids)} courses: {course_ids}")

        for course_id in course_ids:
            if not course_id: 
                continue
                
            print(f"Processing Course {course_id}...")
            
            # --- Cloned Logic from app.py ---
            
            # 1. Get Enrolls
            all_enrolls = Enroll.query.filter_by(course_id=course_id).all()
            print(f"  - Found {len(all_enrolls)} enrollments.")
            
            poly_arrays = []
            keywords_per_summary = []
            enroll_with_data = []

            for en in all_enrolls:
                if not en.polyline:
                    continue
                
                try:
                    raw_poly = en.polyline
                    if isinstance(raw_poly, str):
                        pl = json.loads(raw_poly)
                    else:
                        pl = raw_poly
                    app.logger.info(f"Polyline type: {type(pl)}")
                    
                    if not pl: 
                       continue
                       
                    arr = np.array([p["y"] for p in pl], dtype=float)
                    poly_arrays.append(arr)
                    
                    # Get latest summary text
                    latest_sc = SummaryCoordinates.query.filter_by(enroll_id=en.id).order_by(SummaryCoordinates.id.desc()).first()
                    summary_text = latest_sc.summary if latest_sc else ""
                    
                    kws, _ = extract_keywords_for_text(summary_text, num_keywords=10)
                    keywords_per_summary.append(kws)
                    enroll_with_data.append(en)
                except Exception as e:
                    print(f"    ! Error processing enroll {en.id}: {e}")
                    continue

            if not poly_arrays:
                print("  - No valid polylines found. Skipping.")
                continue
                
            print(f"  - Clustering {len(poly_arrays)} learners...")
            labels, top_keywords = cluster_summaries(poly_arrays, keywords_per_summary)
            
            # 2. Cleanup Old Global Clusters
            SummaryCluster.query.filter_by(course_id=course_id, topic_id=None).delete()
            db.session.flush()
            
            # 3. Save New Clusters
            from collections import defaultdict
            cluster_points = defaultdict(list)
            for en, lab in zip(enroll_with_data, labels):
                if en.x_coordinate is not None and en.y_coordinate is not None:
                    cluster_points[int(lab)].append(
                        (float(en.x_coordinate), float(en.y_coordinate))
                    )
            
            clusters_by_index = {}
            for lab, pts in cluster_points.items():
                if not pts:
                    cx, cy = 0.0, 0.0 # Fallback
                else:
                    cx = sum(p[0] for p in pts) / len(pts)
                    cy = sum(p[1] for p in pts) / len(pts)
                
                cluster = SummaryCluster(
                    course_id=course_id,
                    topic_id=None, # Global
                    cluster_index=int(lab),
                    centroid_x=cx,
                    centroid_y=cy,
                    top_keywords=top_keywords.get(lab, [])
                )
                db.session.add(cluster)
                db.session.flush()
                clusters_by_index[lab] = cluster
                
            # 4. Update Enrolls
            for en, lab in zip(enroll_with_data, labels):
                cluster_obj = clusters_by_index.get(int(lab))
                if cluster_obj:
                    en.cluster_id = cluster_obj.id
            
            db.session.commit()
            print(f"  - Success! Created {len(clusters_by_index)} clusters.")
            
        print("\nBackfill Complete.")

if __name__ == "__main__":
    backfill_clusters()
