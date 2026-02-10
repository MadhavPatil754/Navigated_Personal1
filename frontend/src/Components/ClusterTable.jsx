import { Table, Button, Badge, Alert } from "react-bootstrap";
import React, { useEffect, useState } from "react";
import ClusterCard from "./ClusterCard"; // Ensure this matches your file path
import { getResponseGet } from "../lib/utils";

const ClusterTable = ({ courseId, topicId, onHighlightCluster, onClustersLoaded }) => {
  const [loading, setLoading] = useState(false);
  const [clusters, setClusters] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    const load = async () => {
      if (!courseId) {
        setClusters([]);
        return;
      }
      setLoading(true);
      setError(null);
      try {
        // 🔹 Use topic-specific clusters if topicId is active, else global
        const endpoint = topicId 
          ? `/summary-clusters/${courseId}/${topicId}`
          : `/course-clusters/${courseId}`;
          
        const resp = await getResponseGet(endpoint);
        const data = resp?.data ?? resp;
        const clusterList = data?.clusters ?? [];
        setClusters(clusterList);
        if (onClustersLoaded) onClustersLoaded(clusterList);
      } catch (err) {
        console.error("Failed to load clusters", err);
        setError("Failed to load clusters");
        setClusters([]);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [courseId, topicId]);

  if (!courseId)
    return (
      <div 
        style={{ 
          marginTop: 20, 
          padding: 20, 
          textAlign: "center", 
          color: "#888",
          backgroundColor: "#f9f9f9", 
          borderRadius: "8px",
          border: "1px dashed #ccc"
        }}
      >
        Select a course to view cohort clusters.
      </div>
    );

  return (
    <div style={{ marginTop: 24 }}>
      <div style={{ display: "flex", alignItems: "center", marginBottom: 16 }}>
        <h5 style={{ margin: 0, fontWeight: 700, color: "#333" }}>Learner Cohorts</h5>
        <Badge bg="secondary" style={{ marginLeft: 10, fontSize: "0.8rem" }}>
          {clusters.length} Groups
        </Badge>
      </div>

      {loading && (
        <div style={{ textAlign: "center", padding: 40, color: "#666" }}>
          <i className="fa fa-spinner fa-spin" style={{ marginRight: 8 }}></i>
          Analyzing learner data...
        </div>
      )}

      {error && (
        <Alert variant="danger" style={{ fontSize: "0.9rem" }}>
          <i className="fa fa-exclamation-triangle" style={{ marginRight: 8 }}></i>
          {error}
        </Alert>
      )}

      {!loading && clusters.length === 0 && !error && (
        <div style={{ padding: 20, textAlign: "center", color: "#666", fontStyle: "italic" }}>
          No clusters formed yet. Wait for learners to submit summaries.
        </div>
      )}

      {/* Responsive Grid Layout */}
      <div 
        style={{ 
          display: "grid", 
          gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))", 
          gap: "20px" 
        }}
      >
        {clusters.map((c) => (
          <ClusterCard
            key={c.cluster_index}
            cluster={c}
            onHighlight={onHighlightCluster}
          />
        ))}
      </div>
    </div>
  );
};

export default ClusterTable;
