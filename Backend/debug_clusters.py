
from app import app, db
from dbModels import SummaryCluster, Course

with app.app_context():
    print("--- Summary Clusters ---")
    clusters = SummaryCluster.query.all()
    if not clusters:
        print("No clusters found in SummaryCluster table.")
    for c in clusters:
        print(f"ID: {c.id}, Course: {c.course_id}, Topic: {c.topic_id}, Index: {c.cluster_index}")
    
    print("\n--- Courses ---")
    courses = Course.query.all()
    for co in courses:
        print(f"ID: {co.id}, Name: {co.name}")
