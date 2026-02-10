
from dbModels import db, Learner, Enroll, Contribution
from init import app

def check_contributions():
    with app.app_context():
        # 1. Get Learner
        learner = Learner.query.filter_by(username="dana.wood_586").first()
        if not learner:
            print("Learner 'dana.wood_586' not found.")
            return

        print(f"Learner ID: {learner.id}")

        # 2. Get Enrollments
        enrolls = Enroll.query.filter_by(learner_id=learner.id).all()
        print(f"Found {len(enrolls)} enrollments.")

        for en in enrolls:
            print(f"-- Enroll ID: {en.id} (Course ID: {en.course_id})")
            print(f"   Current Polyline in Enroll: {type(en.polyline)} - {str(en.polyline)[:50]}...")

            # 3. Get Contributions
            time_contribs = Contribution.query.filter_by(enroll_id=en.id).count()
            print(f"   Total Contributions: {time_contribs}")

if __name__ == "__main__":
    check_contributions()
