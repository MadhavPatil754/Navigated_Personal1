
from app import app
from dbModels import Topic
with app.app_context():
    topics = Topic.query.filter_by(course_id=6).all()
    for t in topics:
        print(f"ID: {t.id} | Name: {t.name}")
