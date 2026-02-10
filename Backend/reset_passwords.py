
from dbModels import db, Learner, Teacher, TA, User
from init import app

def reset_all_passwords(new_password="1234"):
    with app.app_context():
        print(f"Resetting all passwords to: '{new_password}'")
        
        # 1. Update Learners
        learners = Learner.query.all()
        for learner in learners:
            learner.password = new_password
        print(f"Updated {len(learners)} Learners.")

        # 2. Update Teachers
        teachers = Teacher.query.all()
        for teacher in teachers:
            teacher.password = new_password
        print(f"Updated {len(teachers)} Teachers.")

        # 3. Update TAs
        tas = TA.query.all()
        for ta in tas:
            ta.password = new_password
        print(f"Updated {len(tas)} TAs.")

        # 4. Update Users (Generic User table)
        users = User.query.all()
        for user in users:
            user.password = new_password
        print(f"Updated {len(users)} Generic Users.")

        db.session.commit()
        print("Done! All changes committed.")

if __name__ == "__main__":
    reset_all_passwords()
