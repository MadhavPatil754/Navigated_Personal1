
from app import app
from dbModels import SummaryCoordinates
with app.app_context():
    course_id = 1
    print(f"--- Checking SummaryCoordinates for Course {course_id} ---")
    scs = SummaryCoordinates.query.filter_by(course_id=course_id).all()
    print(f"Total entries: {len(scs)}")
    topic_counts = {}
    for sc in scs:
        topic_counts[sc.topic_id] = topic_counts.get(sc.topic_id, 0) + 1
    print(f"Topic counts: {topic_counts}")
