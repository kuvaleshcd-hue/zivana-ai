import { useState, useEffect } from "react";
import { api } from "./api/cyberguard";
import NightModeToggle from "./components/NightModeToggle";
import AlertTimeline from "./components/AlertTimeline";
import StatusCard from "./components/StatusCard";
import SOSButton from "./components/SOSButton";

export default function App() {
  const [status, setStatus] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      const s = await api.getStatus();
      const a = await api.getAlerts();
      setStatus(s);
      setAlerts(a.alerts);
      setError(null);
    } catch (e) {
      setError("Cannot reach CyberGuard AI backend. Is it running?");
    }
  };

  const handleArm = async () => {
    setLoading(true);
    await api.arm();
    await loadData();
    setLoading(false);
  };

  const handleDisarm = async () => {
    setLoading(true);
    await api.disarm();
    await loadData();
    setLoading(false);
  };

  return (
    <div
      style={{
        fontFamily: "-apple-system, BlinkMacSystemFont, sans-serif",
        width: "100%",
        maxWidth: "480px",
        margin: "0 auto",
        padding: "20px 16px 40px",
        background: "#0a0a0a",
        minHeight: "100vh",
        color: "white",
        boxSizing: "border-box",
      }}
    >
      <h1 style={{
        textAlign: "center",
        color: "#00ff88",
        fontSize: "clamp(20px, 6vw, 24px)",
        marginBottom: "20px",
      }}>
        🛡️ CyberGuard AI
      </h1>

      {error && (
        <div style={{
          background: "#3a1a1a",
          color: "#ff8888",
          padding: "12px",
          borderRadius: "8px",
          marginBottom: "16px",
          fontSize: "14px",
          textAlign: "center",
        }}>
          {error}
        </div>
      )}

      {status && <StatusCard status={status} onUpdated={loadData} />}

      <NightModeToggle
        armed={status?.armed}
        onArm={handleArm}
        onDisarm={handleDisarm}
        loading={loading}
      />

      <SOSButton />

      <AlertTimeline alerts={alerts} />
    </div>
  );
}
