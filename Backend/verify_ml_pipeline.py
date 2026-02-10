
import json
import numpy as np
from learning_summary_core import (
    summary_to_coordinates, 
    update_cumulative_polyline,
    cluster_summaries,
    extract_keywords_for_text
)

# Mock Data
mock_summary = """
Startups are dynamic entities characterized by high uncertainty and potential for growth. 
They typically begin with an idea or a problem solution fit. 
Funding is often a major hurdle, with stages ranging from bootstrapping to Series A, B, and C.
Market validation is crucial before scaling.
"""

# Mock Topic Embeddings (3 topics, 768 dim)
# In reality these come from topic_embeddings_loader
mock_topic_embeddings = [np.random.rand(768).tolist() for _ in range(3)]

print("--- 1. Testing Keyword Extraction (KeyBERT) ---")
kws, weights = extract_keywords_for_text(mock_summary, num_keywords=5)
print(f"Keywords: {kws}")
print(f"Weights: {weights}")
if not kws:
    print("[FAIL] No keywords extracted")
    exit(1)

print("\n--- 2. Testing Summary -> Coordinates (BERT + Radial) ---")
try:
    polyline, x, y = summary_to_coordinates(mock_summary, mock_topic_embeddings)
    print(f"Polyline (first 1): {polyline[0]}")
    print(f"Coordinates: ({x}, {y})")
    
    # Check valid range
    if not (-1.5 <= x <= 1.5) or not (-1.5 <= y <= 1.5):
        print("[WARN] Coordinates outside expected unit circle range (approx)")
    
    # Check polyline values
    y_vals = [p['y'] for p in polyline]
    if min(y_vals) < 0 or max(y_vals) > 1:
        print("[FAIL] Polyline values out of 0-1 range")
        exit(1)
        
except Exception as e:
    print(f"[FAIL] Error in summary_to_coordinates: {e}")
    exit(1)

print("\n--- 3. Testing Cumulative Update (Max Logic) ---")
old_poly = [{'x': 0, 'y': 0.2}, {'x': 1, 'y': 0.8}, {'x': 2, 'y': 0.1}]
new_poly = [{'x': 0, 'y': 0.5}, {'x': 1, 'y': 0.6}, {'x': 2, 'y': 0.9}]
# Explicitly use json dump for old_poly as it would come from DB
expected = [0.5, 0.8, 0.9] # Max of each
result = update_cumulative_polyline(json.dumps(old_poly), new_poly)
print(f"Old: {[p['y'] for p in old_poly]}")
print(f"New: {[p['y'] for p in new_poly]}")
print(f"Result: {result}")

if not np.allclose(result, expected):
    print(f"[FAIL] Cumulative logic incorrect. Expected {expected}, got {result}")
    exit(1)

print("\n--- 4. Testing Clustering (KMeans) ---")
# Create 10 fake polyline arrays for clustering
fake_cohort = [np.random.rand(3) for _ in range(10)]
fake_keywords = [['startups', 'money'] for _ in range(10)]

try:
    labels, top_kws = cluster_summaries(fake_cohort, fake_keywords)
    print(f"Labels ({len(labels)}): {labels}")
    print(f"Top Keywords per Cluster: {top_kws}")
    
    if len(labels) != 10:
        print("[FAIL] Label count mismatch")
        exit(1)
        
except Exception as e:
    print(f"[FAIL] Clustering error: {e}")
    exit(1)

print("\n[SUCCESS] All ML Backend checks passed.")
