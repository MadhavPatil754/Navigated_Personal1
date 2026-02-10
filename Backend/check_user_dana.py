
from dbModels import db, User, Learner
from init import app

def check_dana():
    with app.app_context():
        # Check User table (Case sensitive usually, but depends on DB collation)
        print("Checking 'User' table for 'Dana'...")
        user = User.query.filter_by(username="Dana").first()
        if user:
            print(f"Found User: id={user.id}, username='{user.username}', password='{user.password}'")
        else:
            print("User 'Dana' NOT found in User table.")
            
            # Check lowercase
            user_lower = User.query.filter_by(username="dana").first()
            if user_lower:
                print(f"Found User (lowercase): id={user_lower.id}, username='{user_lower.username}', password='{user_lower.password}'")

        # Check Learner table
        print("\nChecking 'Learner' table for 'Dana'...")
        learner = Learner.query.filter_by(username="Dana").first()
        if learner:
             print(f"Found Learner: id={learner.id}, username='{learner.username}', password='{learner.password}'")
        else:
             print("Learner 'Dana' NOT found.")

if __name__ == "__main__":
    check_dana()
