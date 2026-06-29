import { useState } from "react";
import { api } from "../api/cyberguard";

export default function StatusCard({ status, onUpdated }) {
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState(status?.shop_name || "");
  const [saving, setSaving] = useState(false);

  if (!status) return null;

  const startEdit = () => {
    setValue(status.shop_name);
    setEditing(true);
  };

  const save = async () => {
    const name = value.trim();
    if (!name || name === status.shop_name) {
      setEditing(false);
      return;
    }
    setSaving(true);
    await api.updateShopName(name);
    setSaving(false);
    setEditing(false);
    if (onUpdated) onUpdated();
  };

  return (
    <div
      style={{
        background: "#1a1a1a",
        border: "1px solid #333",
        borderRadius: "12px",
        padding: "14px 16px",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        gap: "12px",
      }}
    >
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ color: "#888", fontSize: "11px", letterSpacing: "0.5px" }}>
          SHOP
        </div>
        {editing ? (
          <input
            autoFocus
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onBlur={save}
            onKeyDown={(e) => {
              if (e.key === "Enter") save();
              if (e.key === "Escape") setEditing(false);
            }}
            maxLength={40}
            style={{
              background: "#0a0a0a",
              border: "1px solid #00ff88",
              borderRadius: "6px",
              color: "white",
              fontSize: "16px",
              fontWeight: "600",
              padding: "4px 8px",
              width: "100%",
              boxSizing: "border-box",
              marginTop: "2px",
            }}
          />
        ) : (
          <div
            onClick={startEdit}
            style={{
              color: "white",
              fontSize: "16px",
              fontWeight: "600",
              cursor: "pointer",
              overflow: "hidden",
              textOverflow: "ellipsis",
              whiteSpace: "nowrap",
            }}
            title="Tap to rename"
          >
            {saving ? "Saving..." : status.shop_name} ✏️
          </div>
        )}
      </div>
      <div style={{ textAlign: "right", flexShrink: 0 }}>
        <div style={{ color: "#888", fontSize: "11px", letterSpacing: "0.5px" }}>
          ALERTS
        </div>
        <div
          style={{
            color: status.total_alerts > 0 ? "#ff4444" : "#00ff88",
            fontSize: "20px",
            fontWeight: "bold",
          }}
        >
          {status.total_alerts}
        </div>
      </div>
    </div>
  );
}
