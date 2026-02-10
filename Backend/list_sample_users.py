
from dbModels import db, User
from init import app

def list_users():
    with app.app_context():
        users = User.query.limit(5).all()
        print("\n=== Valid Users found in DB ===")
        for u in users:
            print(f"Username: '{u.username}', Password: '{u.password}'")

if __name__ == "__main__":
    list_users()
