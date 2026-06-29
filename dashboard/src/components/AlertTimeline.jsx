import { SNAPSHOT_BASE } from "../api/cyberguard";

export default function AlertTimeline({ alerts }) {
  if (!alerts || alerts.length === 0) {
    return (
      <div style={{ textAlign: "center", color: "#444", marginTop: "40px" }}>
        No alerts yet. Your shop is safe ✅
      </div>
    );
  }

  return (
    <div style={{ marginTop: "30px" }}>
      <h3 style={{ color: "#ff4444", fontSize: "16px" }}>
        🚨 Recent Alerts ({alerts.length})
      </h3>
      {alerts
        .slice()
        .reverse()
        .map((alert) => (
          <div
            key={alert.id}
            style={{
              background: "#1a1a1a",
              border: "1px solid #333",
              borderRadius: "10px",
              padding: "15px",
              marginBottom: "10px",
            }}
          >
            <p style={{ color: "#ff4444", margin: 0, fontWeight: "600" }}>
              🚨 Human Detected ({Math.round(alert.confidence * 100)}%)
            </p>
            <p style={{ color: "#888", fontSize: "12px", margin: "4px 0" }}>
              {new Date(alert.timestamp).toLocaleString("en-IN")}
            </p>
            {alert.snapshot && (
              <img
                src={`${SNAPSHOT_BASE}/${alert.snapshot}`}
                alt="Alert snapshot"
                style={{
                  width: "100%",
                  borderRadius: "8px",
                  marginTop: "8px",
                }}
              />
            )}
          </div>
        ))}
    </div>
  );
}
