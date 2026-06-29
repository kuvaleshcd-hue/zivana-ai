export default function NightModeToggle({ armed, onArm, onDisarm, loading }) {
  return (
    <div style={{ textAlign: "center", margin: "30px 0" }}>
      <p style={{ color: "#888", marginBottom: "16px", fontSize: "15px" }}>
        {armed ? "Your shop is protected" : "Tap to protect your shop"}
      </p>
      <button
        onClick={armed ? onDisarm : onArm}
        disabled={loading}
        style={{
          width: "200px",
          height: "200px",
          borderRadius: "50%",
          border: "none",
          background: armed
            ? "radial-gradient(circle, #ff4444, #990000)"
            : "radial-gradient(circle, #00ff88, #006633)",
          color: "white",
          fontSize: "20px",
          fontWeight: "bold",
          cursor: loading ? "wait" : "pointer",
          opacity: loading ? 0.6 : 1,
          boxShadow: armed
            ? "0 0 40px rgba(255,68,68,0.6)"
            : "0 0 40px rgba(0,255,136,0.6)",
          transition: "all 0.2s ease",
        }}
      >
        {loading ? "..." : armed ? "🔴\nARMED" : "🟢\nARM NOW"}
      </button>
    </div>
  );
}
