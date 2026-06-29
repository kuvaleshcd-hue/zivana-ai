const BASE = "http://localhost:8000";

export const api = {
  getStatus: () =>
    fetch(`${BASE}/status`).then((r) => r.json()),

  arm: () =>
    fetch(`${BASE}/arm`, { method: "POST" }).then((r) => r.json()),

  disarm: () =>
    fetch(`${BASE}/disarm`, { method: "POST" }).then((r) => r.json()),

  getAlerts: () =>
    fetch(`${BASE}/alerts`).then((r) => r.json()),

  updateShopName: (shop_name) =>
    fetch(`${BASE}/config`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ shop_name }),
    }).then((r) => r.json()),
};

export const SNAPSHOT_BASE = BASE;
