import json
import random
import numpy as np
from faker import Faker
from app import app, db
from dbModels import User, Learner, Enroll, SummaryCoordinates, SummaryCluster, Course, Topic
from learning_summary_core import cluster_summaries, extract_keywords_for_text, rad_plot_axes, radial_centroid

fake = Faker()

def seed_demo_data():
    with app.app_context():
        # Target specific courses from your DB logs (1, 2, 5, 6)
        courses = Course.query.filter(Course.id.in_([1, 2, 5, 6])).all()
        
        for course in courses:
            print(f"--- Seeding Demo Data for Course {course.name} (ID: {course.id}) ---")
            
            topics = Topic.query.filter_by(course_id=course.id).order_by(Topic.id).all()
            if not topics:
                print(f"  No topics found for course {course.id}. Skipping.")
                continue
            
            num_topics = len(topics)
            tlen, theta = rad_plot_axes(num_topics, 1, 1)

            # Archetypes for diverse distribution
            archetypes = [
                {"name": "Fast Learners", "count": 8, "base": 0.85, "vol": 0.1, "kws": ["excellent", "profound", "comprehensive", "advanced", "precise"]},
                {"name": "Steady Progress", "count": 12, "base": 0.55, "vol": 0.15, "kws": ["clear", "consistent", "standard", "understood", "improving"]},
                {"name": "Early Strugglers", "count": 10, "base": 0.3, "vol": 0.2, "kws": ["confused", "vague", "difficult", "basics", "help needed"]}
            ]

            for arch in archetypes:
                print(f"  Adding {arch['count']} students of type '{arch['name']}'...")
                for _ in range(arch['count']):
                    # 1. Identity
                    fname = fake.first_name()
                    lname = fake.last_name()
                    username = f"{fname.lower()}.{lname.lower()}_{random.randint(100,999)}"
                    
                    learner = Learner(
                        name=f"{fname} {lname}",
                        username=username,
                        password="password123",
                        cgpa=round(random.uniform(2.5, 4.0), 2)
                    )
                    db.session.add(learner)
                    db.session.flush()

                    user = User(
                        name=f"{fname} {lname}",
                        username=username,
                        password="password123",
                        learner_id=learner.id
                    )
                    db.session.add(user)
                    db.session.flush()

                    # 2. Progress Data (Polyline)
                    # Generate a realistic cumulative polyline
                    poly_values = []
                    for i in range(num_topics):
                        val = min(1.0, max(0.0, np.random.normal(arch['base'], arch['vol'])))
                        # Add some "topic-specific bias" for variety
                        val = val * (0.8 + 0.4 * random.random())
                        poly_values.append(float(round(val, 3)))
                    
                    cx, cy = radial_centroid(np.array(poly_values), tlen, theta)
                    
                    enroll = Enroll(
                        learner_id=learner.id,
                        course_id=course.id,
                        polyline=json.dumps(poly_values),
                        x_coordinate=cx,
                        y_coordinate=cy
                    )
                    db.session.add(enroll)
                    db.session.flush()

                    # 3. Reflection Summary
                    chosen_kws = random.sample(arch['kws'], k=3)
                    summary_text = f"My experience with {course.name} has been {random.choice(['great', 'interesting', 'tough'])}. I have {chosen_kws[0]} understanding of {topics[0].name} and {chosen_kws[1]} feedback on {topics[-1].name if num_topics > 1 else topics[0].name}. Overall, {chosen_kws[2]}."
                    
                    sc = SummaryCoordinates(
                        enroll_id=enroll.id,
                        course_id=course.id,
                        topic_id=topics[0].id,
                        summary=summary_text,
                        x_coordinate=cx,
                        y_coordinate=cy,
                        polyline=json.dumps(poly_values)
                    )
                    db.session.add(sc)

            db.session.commit()
            print(f"  Committing Course {course.id}...")

        # --- Re-Clustering Everything ---
        print("\n--- Final Re-Clustering Step ---")
        for course in courses:
            all_enrolls = Enroll.query.filter_by(course_id=course.id).all()
            if len(all_enrolls) < 2: continue
            
            poly_arrays = []
            kw_list = []
            active_ids = []
            
            for en in all_enrolls:
                if not en.polyline: continue
                pl = en.polyline
                if isinstance(pl, str):
                    pl = json.loads(pl)
                
                # Robust extraction of 1D array
                if isinstance(pl, list) and len(pl) > 0:
                    if isinstance(pl[0], dict):
                        arr = np.array([p.get('y', 0) for p in pl], dtype=float)
                    elif isinstance(pl[0], (list, tuple)):
                        # If it's a list of lists, take the first child's values or flatten
                        arr = np.array(pl[0], dtype=float)
                    else:
                        arr = np.array(pl, dtype=float)
                else:
                    arr = np.zeros(num_topics)
                
                # Pad or truncate to match course dimensions
                if len(arr) != num_topics:
                    new_arr = np.zeros(num_topics)
                    min_len = min(len(arr), num_topics)
                    new_arr[:min_len] = arr[:min_len]
                    arr = new_arr
                
                poly_arrays.append(arr)
                active_ids.append(en.id)
                
                # Keywords from summaries
                summs = SummaryCoordinates.query.filter_by(enroll_id=en.id).all()
                txt = " ".join([s.summary for s in summs])
                kws, _ = extract_keywords_for_text(txt, num_keywords=10)
                kw_list.append(kws)

            if len(poly_arrays) >= 2:
                labels, top_keywords = cluster_summaries(poly_arrays, kw_list)
                
                # Clear old course-level cluster references from Enroll to avoid FK error
                for en in all_enrolls:
                    en.cluster_id = None
                db.session.flush()

                # Delete old global clusters
                SummaryCluster.query.filter_by(course_id=course.id, topic_id=None).delete()
                db.session.flush()
                
                from collections import defaultdict
                cls_pts = defaultdict(list)
                id_to_lab = {eid: lab for eid, lab in zip(active_ids, labels)}
                
                for eid, lab in id_to_lab.items():
                    en = db.session.get(Enroll, eid) # updated for sqlalchemy compatibility
                    if en and en.x_coordinate:
                        cls_pts[int(lab)].append((float(en.x_coordinate), float(en.y_coordinate)))
                
                cls_map = {}
                for lab, pts in cls_pts.items():
                    avg_x = sum(p[0] for p in pts) / len(pts)
                    avg_y = sum(p[1] for p in pts) / len(pts)
                    cl_obj = SummaryCluster(
                        course_id=course.id,
                        topic_id=None,
                        cluster_index=int(lab),
                        centroid_x=avg_x,
                        centroid_y=avg_y,
                        top_keywords=top_keywords.get(int(lab), [])
                    )
                    db.session.add(cl_obj)
                    db.session.flush()
                    cls_map[int(lab)] = cl_obj
                
                for en in all_enrolls:
                    if en.id in id_to_lab:
                        en.cluster_id = cls_map[id_to_lab[en.id]].id
            
            db.session.commit()
            print(f"  Course {course.id} re-clustered.")

if __name__ == "__main__":
    seed_demo_data()
