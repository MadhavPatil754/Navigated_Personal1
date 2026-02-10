
import React, { useState } from "react";
import { Badge, Button, Collapse, ListGroup } from "react-bootstrap";

/**
 * ClusterCard
 * A premium card component to display cluster information.
 *
 * Props:
 * - cluster: object { cluster_index, centroid_x, centroid_y, top_keywords: [], learners: [] }
 * - onHighlight: function(cluster) => void
 */
const ClusterCard = ({ cluster, onHighlight }) => {
  const [open, setOpen] = useState(false);

  // Extract cluster details (safe access)
  const index = cluster.cluster_index ?? "N/A";
  const learners = cluster.learners ?? [];
  const keywords = Array.isArray(cluster.top_keywords)
    ? cluster.top_keywords
    : [];

  // Gradient background for the header based on index to give variety
  // We can cycle through a few sophisticated gradients
  const gradients = [
    "linear-gradient(135deg, #667eea 0%, #764ba2 100%)", // Blue (G0)
    "linear-gradient(135deg, #FF6B6B 0%, #ee5253 100%)", // Red (G1)
    "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)", // Teal/Green (G2)
    "linear-gradient(135deg, #FC466B 0%, #3F5EFB 100%)", // Pink (G3)
    "linear-gradient(135deg, #f6d365 0%, #fda085 100%)", // Orange (G4)
  ];
  const bgGradient = gradients[index % gradients.length];

  return (
    <div
      style={{
        backgroundColor: "#fff",
        borderRadius: "12px",
        boxShadow: "0 4px 12px rgba(0,0,0,0.08)",
        overflow: "hidden",
        marginBottom: "20px",
        transition: "transform 0.2s ease, box-shadow 0.2s ease",
        border: "1px solid #f0f0f0",
      }}
      className="cluster-card"
    >
      {/* Header Area */}
      <div
        style={{
          background: bgGradient,
          padding: "16px 20px",
          color: "#fff",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div>
          <h5 style={{ margin: 0, fontWeight: 700, fontSize: "1.1rem" }}>
            Cluster {index}
          </h5>
          <small style={{ opacity: 0.9 }}>
            {learners.length} {learners.length === 1 ? "Learner" : "Learners"}
          </small>
          <div style={{ fontSize: "0.75rem", opacity: 0.8, marginTop: "2px" }}>
            Centroid: ({cluster.centroid_x?.toFixed(2)}, {cluster.centroid_y?.toFixed(2)})
          </div>
        </div>
        <Button
          variant="light"
          size="sm"
          style={{
            fontSize: "0.85rem",
            fontWeight: 600,
            color: "#444",
            boxShadow: "0 2px 4px rgba(0,0,0,0.1)",
          }}
          onClick={() => onHighlight(cluster)}
        >
          <i className="fa fa-map-marker" style={{ marginRight: "6px" }}></i>
          Highlight
        </Button>
      </div>

      {/* Body Area */}
      <div style={{ padding: "16px" }}>
        {/* Keywords Section */}
        <div style={{ marginBottom: "16px" }}>
          <h6
            style={{
              fontSize: "0.75rem",
              textTransform: "uppercase",
              letterSpacing: "1px",
              color: "#999",
              marginBottom: "8px",
              fontWeight: 700
            }}
          >
            Top Concepts (Keywords)
          </h6>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
            {keywords.length > 0 ? (
              keywords.slice(0, 10).map((kw, i) => (
                <Badge
                  key={i}
                  bg="info"
                  style={{
                    fontWeight: 500,
                    backgroundColor: "#e3f2fd",
                    color: "#1976d2",
                    fontSize: "0.8rem",
                    padding: "6px 10px",
                    borderRadius: "20px",
                    border: "1px solid #bbdefb"
                  }}
                >
                  {kw}
                </Badge>
              ))
            ) : (
              <span style={{ color: "#aaa", fontSize: "0.9rem" }}>
                No keywords generated yet.
              </span>
            )}
          </div>
        </div>

        {/* Learners List - Visible but constrained */}
        <div>
          <h6
            style={{
              fontSize: "0.75rem",
              textTransform: "uppercase",
              letterSpacing: "1px",
              color: "#999",
              marginBottom: "8px",
              fontWeight: 700
            }}
          >
            Learners in Group
          </h6>
          <div 
            style={{ 
              maxHeight: "150px", 
              overflowY: "auto", 
              border: "1px solid #f0f0f0", 
              borderRadius: "8px",
              backgroundColor: "#fdfdfd",
              scrollbarWidth: "thin",
              scrollbarColor: "#667eea #f0f0f0"
            }}
          >
            <ListGroup variant="flush">
              {learners.map((l) => (
                <ListGroup.Item
                  key={l.enroll_id}
                  style={{
                    padding: "8px 12px",
                    fontSize: "0.85rem",
                    backgroundColor: "transparent",
                    borderBottom: "1px solid #f5f5f5",
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                  }}
                >
                  <span style={{ fontWeight: 500, color: "#444" }}>
                    <i className="fa fa-user-circle" style={{ marginRight: "8px", color: "#667eea", opacity: 0.7 }}></i>
                    {l.learner_name ?? `ID: ${l.enroll_id}`}
                  </span>
                  <small style={{ color: "#aaa", fontSize: "0.7rem" }}>
                    #{l.enroll_id}
                  </small>
                </ListGroup.Item>
              ))}
              {learners.length === 0 && (
                <div style={{ padding: "20px", textAlign: "center", color: "#999", fontSize: "0.85rem" }}>
                  Waiting for enrollments...
                </div>
              )}
            </ListGroup>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ClusterCard;
