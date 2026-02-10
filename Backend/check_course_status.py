
from app import app, db
from dbModels import SummaryCluster, Enroll, Course

with app.app_context():
    print(f"{'Course ID':<10} | {'Name':<40} | {'Learners':<10} | {'Clusters':<10}")
    print("-" * 80)
    for c in Course.query.all():
        l_count = Enroll.query.filter_by(course_id=c.id).count()
        cl_count = SummaryCluster.query.filter_by(course_id=c.id, topic_id=None).count()
        print(f"{c.id:<10} | {c.name[:38]:<40} | {l_count:<10} | {cl_count:<10}")
