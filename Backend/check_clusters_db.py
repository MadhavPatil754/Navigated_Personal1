
from app import app
from dbModels import SummaryCluster, SummaryCoordinates, Topic, Course
with app.app_context():
    course_id = 1
    print(f"--- Checking Clusters for Course {course_id} ---")
    clusters = SummaryCluster.query.filter_by(course_id=course_id).all()
    print(f"Total clusters for course {course_id}: {len(clusters)}")
    for cl in clusters:
        print(f"CL_ID: {cl.id} | TopicID: {cl.topic_id} | Index: {cl.cluster_index} | Keywords: {cl.top_keywords}")
    
    # Check if there are any coordinates for these clusters
    coords = SummaryCoordinates.query.filter_by(course_id=course_id).count()
    print(f"Total summary coordinates for course {course_id}: {coords}")

    # Check the first topic specifically
    # ID for 'Propositional Logic' in Course 1 is likely 1
    topic_id = 1
    t_clusters = SummaryCluster.query.filter_by(course_id=course_id, topic_id=topic_id).all()
    print(f"\nClusters for Topic {topic_id}: {len(t_clusters)}")
