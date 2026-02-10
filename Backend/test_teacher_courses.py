
from app import app
from repository import teacher_course
import json

with app.app_context():
    response = teacher_course(2)
    data = json.loads(response.data)
    print("--- Teacher Courses for ID 2 ---")
    for i, c in enumerate(data):
        print(f"Index: {i} | ID: {c['course_id']} | Name: {c['course_name']}")
