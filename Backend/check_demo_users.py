
from dbModels import db, Learner, Enroll, Contribution
from init import app

def check_demo_users():
    with app.app_context():
        names = ["Pavani", "Guru"]
        for name in names:
            print(f"\nSearching for '{name}'...")
            # Case insensitive search usually via simple filter
            learners = Learner.query.filter(Learner.name.like(f'%{name}%')).all()
            
            if not learners:
                print(f"No learner found with name containing '{name}'.")
                continue
            
            for l in learners:
                print(f"FOUND -> Name: '{l.name}', Username: '{l.username}', Password: '{l.password}'")
                
                enrolls = Enroll.query.filter_by(learner_id=l.id).all()
                for en in enrolls:
                    count = Contribution.query.filter_by(enroll_id=en.id).count()
                    print(f"   -> Enrolled in Course {en.course_id}. Contributions: {count}")

if __name__ == "__main__":
    check_demo_users()
