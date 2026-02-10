# routes_clusters.py
from flask import Blueprint, jsonify, request
from dbModels import db, SummaryCluster, SummaryCoordinates, Enroll, Learner, User, Course, Topic
# adjust imports above to match your dbModels names

clusters_bp = Blueprint("clusters_bp", __name__)

@clusters_bp.route("/summary-clusters/<int:course_id>/<int:topic_id>", methods=["GET"])
def get_summary_clusters(course_id, topic_id):
    # 1. Try fetching specific topic clusters
    clusters = (
        SummaryCluster.query
        .filter_by(course_id=course_id, topic_id=topic_id)
        .order_by(SummaryCluster.cluster_index)
        .all()
    )

    # 2. FALLBACK: if no topic-level clusters, fetch course-level (topic_id=None)
    is_fallback = False
    if not clusters:
        is_fallback = True
        clusters = (
            SummaryCluster.query
            .filter_by(course_id=course_id, topic_id=None)
            .order_by(SummaryCluster.cluster_index)
            .all()
        )

    if not clusters:
        return jsonify({"clusters": []})

    out = []
    for cl in clusters:
        top_keywords = cl.top_keywords or []

        # 3. Find learners assigned to this cluster
        if is_fallback:
            # For course-level clusters, get from Enroll table
            enrolls = (
                db.session.query(Enroll, User)
                .join(User, Enroll.learner_id == User.learner_id)
                .filter(Enroll.course_id == course_id, Enroll.cluster_id == cl.id)
                .all()
            )
            learners = []
            for en, user in enrolls:
                learners.append({
                    "enroll_id": en.id,
                    "learner_id": user.learner_id,
                    "learner_name": user.name or f"Learner {en.id}",
                    "x_coordinate": float(en.x_coordinate) if en.x_coordinate is not None else None,
                    "y_coordinate": float(en.y_coordinate) if en.y_coordinate is not None else None,
                })
        else:
            # Legacy topic-specific logic if topic_id clusters ever exist
            sc_rows = (
                SummaryCoordinates.query
                .filter_by(course_id=course_id, topic_id=topic_id, cluster_id=cl.id)
                .all()
            )
            learners = []
            for sc in sc_rows:
                en = Enroll.query.get(sc.enroll_id)
                if en:
                    user = User.query.filter_by(learner_id=en.learner_id).first()
                    learners.append({
                        "enroll_id": en.id,
                        "learner_id": en.learner_id,
                        "learner_name": user.name if user else f"Learner {en.id}",
                        "x_coordinate": float(sc.x_coordinate),
                        "y_coordinate": float(sc.y_coordinate),
                    })

        out.append({
            "cluster_index": cl.cluster_index,
            "centroid_x": float(cl.centroid_x) if cl.centroid_x is not None else None,
            "centroid_y": float(cl.centroid_y) if cl.centroid_y is not None else None,
            "top_keywords": top_keywords,
            "learners": learners
        })

    return jsonify({"clusters": out})
@clusters_bp.route("/course-clusters/<int:course_id>", methods=["GET"])
def get_course_clusters(course_id):
    """
    Return global clusters for a given course (topic_id is None).
    Now fetches learners from the Enroll table using the cluster_id.
    """
    clusters = (
        SummaryCluster.query
        .filter_by(course_id=course_id, topic_id=None)
        .order_by(SummaryCluster.cluster_index)
        .all()
    )

    if not clusters:
        return jsonify({"clusters": []})

    out = []
    for cl in clusters:
        # Fetch learners assigned to this cluster from Enroll table
        enrolls = (
            db.session.query(Enroll, User)
            .join(User, Enroll.learner_id == User.learner_id)
            .filter(Enroll.cluster_id == cl.id)
            .all()
        )

        learners = []
        for en, user in enrolls:
            learners.append({
                "enroll_id": en.id,
                "learner_name": user.name or f"Learner {en.id}",
                "x_coordinate": float(en.x_coordinate) if en.x_coordinate is not None else None,
                "y_coordinate": float(en.y_coordinate) if en.y_coordinate is not None else None,
            })

        out.append({
            "cluster_index": cl.cluster_index,
            "centroid_x": float(cl.centroid_x) if cl.centroid_x is not None else None,
            "centroid_y": float(cl.centroid_y) if cl.centroid_y is not None else None,
            "top_keywords": cl.top_keywords or [],
            "learners": learners
        })

    return jsonify({"clusters": out})
