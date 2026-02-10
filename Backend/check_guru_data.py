
from dbModels import db, Learner, Enroll, Contribution
from init import app
import json

def check_guru_data():
    with app.app_context():
        print("Checking Guru's data...")
        learner = Learner.query.filter_by(username="guru").first()
        if not learner:
            print("Guru not found.")
            return

        enroll = Enroll.query.filter_by(learner_id=learner.id).first() # Assuming first course
        if not enroll:
            print("Guru has no enrollments.")
            return

        print(f"Guru Enroll {enroll.id} (Course {enroll.course_id})")
        
        # Check Contribution Records
        contribs = Contribution.query.filter_by(enroll_id=enroll.id).order_by(Contribution.id.asc()).all()
        print(f"Found {len(contribs)} contributions.")

        for i, c in enumerate(contribs):
            print(f"\nContribution {i+1} (ID: {c.id}):")
            print(f"  Type: {type(c.polyline)}")
            # Print first 50 chars of string representation to see if it's "[[...]]" or "[...]"
            val = c.polyline
            print(f"  Value (Head): {str(val)[:100]}")
            
            if isinstance(val, str):
                print("  WARNING: It is a STRING. Is it double-JSON'd?")
            elif isinstance(val, list):
                print(f"  OK: It is a LIST. Length: {len(val)}")
                if len(val) > 0:
                     print(f"  First Element: {val[0]} (Type: {type(val[0])})")

if __name__ == "__main__":
    check_guru_data()
