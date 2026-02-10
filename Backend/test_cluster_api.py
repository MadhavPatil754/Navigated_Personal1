
import json
from app import app
from routes_clusters import clusters_bp

def test_routes():
    with app.app_context():
        with app.test_client() as client:
            print("--- Testing /course-clusters/6 ---")
            resp = client.get("/course-clusters/6")
            print(f"Status: {resp.status_code}")
            data = resp.get_json()
            print(f"Clusters count: {len(data.get('clusters', []))}")
            if data.get('clusters'):
                print(f"First cluster indices: {[c['cluster_index'] for c in data['clusters']]}")
            
            print("\n--- Testing /summary-clusters/6/1 ---")
            resp = client.get("/summary-clusters/6/1")
            print(f"Status: {resp.status_code}")
            data = resp.get_json()
            print(f"Clusters count: {len(data.get('clusters', []))}")
            if data.get('clusters'):
                print(f"First cluster learners count: {len(data['clusters'][0].get('learners', []))}")

test_routes()
