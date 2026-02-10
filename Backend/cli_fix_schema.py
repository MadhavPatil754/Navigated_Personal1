
from app import app, db
from sqlalchemy import text

def fix_schema():
    with app.app_context():
        print("Attempting to ALTER table summary_cluster to allow NULL topic_id...")
        try:
            # MySQL syntax to modify column definition
            db.session.execute(text("ALTER TABLE summary_cluster MODIFY topic_id INT NULL;"))
            db.session.commit()
            print("Successfully altered schema!")
        except Exception as e:
            print(f"Schema alter failed: {e}")
            db.session.rollback()

if __name__ == "__main__":
    fix_schema()
