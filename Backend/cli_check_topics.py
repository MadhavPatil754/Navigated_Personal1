
from app import app, db
from dbModels import Topic

def check_topic_count():
    with app.app_context():
        course_id = 2 # Assuming this is the main demo course from logs
        count = Topic.query.filter_by(course_id=course_id).count()
        print(f"COURSE_2_TOPIC_COUNT={count}")

if __name__ == "__main__":
    check_topic_count()
