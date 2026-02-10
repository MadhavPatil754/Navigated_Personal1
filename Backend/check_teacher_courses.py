
from app import app, db
from dbModels import User, Teacher, Course, Enroll, Learner

with app.app_context():
    print("--- Users ---")
    for u in User.query.all():
        print(f"ID: {u.id} | Name: {u.name} | Username: {u.username} | TeacherID: {u.teacher_id} | LearnerID: {u.learner_id}")
    
    print("\n--- Teachers ---")
    for t in Teacher.query.all():
        print(f"ID: {t.id} | Name: {t.name} | Username: {t.username}")

    print("\n--- Courses ---")
    for c in Course.query.all():
        print(f"ID: {c.id} | Name: {c.name[:30]} | T_ID: {c.teacher_id} | T1_ID: {c.teacher_id_1} | T2_ID: {c.teacher_id_2}")

    # Check if 'Foundations of AI' (Course 6) has any enrollments for a learner that might be linked to the teacher
    print("\n--- Enrollments for Course 6 ---")
    enrolls = Enroll.query.filter_by(course_id=6).all()
    print(f"Total enrollments in Course 6: {len(enrolls)}")
    
    # Check if the teacher user also has a learner_id
    teacher_user = User.query.filter_by(username='teacher').first()
    if teacher_user and teacher_user.learner_id:
        print(f"\n'teacher' user (ID {teacher_user.id}) has learner_id: {teacher_user.learner_id}")
        enrolled = Enroll.query.filter_by(learner_id=teacher_user.learner_id, course_id=6).first()
        if enrolled:
            print(f"Teacher is enrolled in Course 6 (Enroll ID: {enrolled.id})")
        else:
            print("Teacher is NOT enrolled in Course 6 as a learner.")
