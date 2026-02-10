
from app import app
from dbModels import Topic, User, Learner
with app.app_context():
    print("--- Topics for Discrete Math (ID 1) ---")
    topics = Topic.query.filter_by(course_id=1).all()
    for t in topics:
        print(f"ID: {t.id} | Name: {t.name}")
    
    print("\n--- Sample Users and Passwords ---")
    users = User.query.limit(10).all()
    for u in users:
        print(f"Username: {u.username} | Password: {u.password} | Name: {u.name}")
