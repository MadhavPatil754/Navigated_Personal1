
from app import app
from dbModels import Enroll, SummaryCluster
with app.app_context():
    course_id = 1
    print(f"--- Checking Enrollments for Course {course_id} ---")
    enrolls = Enroll.query.filter_by(course_id=course_id).all()
    print(f"Total enrollments: {len(enrolls)}")
    cluster_counts = {}
    for en in enrolls:
        cluster_counts[en.cluster_id] = cluster_counts.get(en.cluster_id, 0) + 1
    print(f"Cluster ID counts: {cluster_counts}")
