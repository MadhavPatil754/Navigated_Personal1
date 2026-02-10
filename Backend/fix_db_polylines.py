
import json
from app import app
from dbModels import db, Enroll, Contribution

def fix_polylines():
    with app.app_context():
        print("Starting Polyline Fix...")
        
        # 1. Fix Enrollments
        enrolls = Enroll.query.all()
        fixed_enrolls = 0
        for enroll in enrolls:
            if isinstance(enroll.polyline, str):
                try:
                    # Try to parse it
                    parsed = json.loads(enroll.polyline)
                    if isinstance(parsed, list):
                        print(f"Fixing Enroll {enroll.id}: Str -> List")
                        enroll.polyline = parsed
                        fixed_enrolls += 1
                except Exception as e:
                    print(f"Error parsing Enroll {enroll.id}: {e}")
        
        # 2. Fix Contributions
        contributions = Contribution.query.all()
        fixed_contributions = 0
        for c in contributions:
            # Fix polyline
            if isinstance(c.polyline, str):
                try:
                    c.polyline = json.loads(c.polyline)
                    fixed_contributions += 1
                    print(f"Fixed Contribution {c.id} polyline")
                except:
                    pass
            
            # Fix prev_polyline
            if isinstance(c.prev_polyline, str):
                try:
                    c.prev_polyline = json.loads(c.prev_polyline)
                    fixed_contributions += 1
                    print(f"Fixed Contribution {c.id} prev_polyline")
                except:
                    pass

            # Fix contribution_polyline
            if isinstance(c.contribution_polyline, str):
                try:
                    c.contribution_polyline = json.loads(c.contribution_polyline)
                    fixed_contributions += 1
                    print(f"Fixed Contribution {c.id} contribution_polyline")
                except:
                    pass

        if fixed_enrolls > 0 or fixed_contributions > 0:
            db.session.commit()
            print(f"COMMIT: Fixed {fixed_enrolls} Enrollments and {fixed_contributions} Contribution fields.")
        else:
            print("No changes needed. Data looks clean.")

if __name__ == "__main__":
    fix_polylines()
