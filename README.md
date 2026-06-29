# CyberGuard AI — Setup & Run Guide

A working AI security system: webcam human detection + email alerts + a
web dashboard to arm/disarm remotely.

```
dashboard (React, browser)  ──HTTP──▶  backend (FastAPI, port 8000)  ──▶  webcam + YOLOv8
```

You need **two things running at once**, in **two separate Terminal windows/tabs**.

---

## 0. Tools you need installed (one-time)

| Tool | Check if installed | Install if missing |
|---|---|---|
| Python 3.10+ | `python3 --version` | https://www.python.org/downloads/ (or `brew install python3`) |
| Node.js 18+ | `node -v` | `brew install node` |
| Terminal app | built into macOS | — |

This guide assumes **macOS** with the built-in **Terminal** app (what you've been using). Any terminal works the same way.

---

## 1. Unzip and open the folder

Unzip `cyberguard-ai-package.zip` anywhere you like (e.g. your home folder), then:

```bash
cd cyberguard-ai-package
```

You'll see two folders:
- `backend/` — the Python AI engine + API
- `dashboard/` — the React web dashboard

---

## 2. Set up the Backend (one-time)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

This installs OpenCV, YOLOv8 (ultralytics), FastAPI, and Uvicorn. Takes a few minutes the first time.

### Add your email credentials

```bash
cp .env.example .env
nano .env
```

Fill in:
```
EMAIL_SENDER=your_gmail@gmail.com
EMAIL_APP_PASSWORD=your_16_char_app_password_no_spaces
EMAIL_RECEIVER=receiver1@gmail.com,receiver2@gmail.com
```

> **Where to get the App Password:** Go to https://myaccount.google.com/apppasswords,
> create one named "CyberGuard AI", and paste the 16-character code here
> (remove spaces). Regular Gmail passwords will NOT work — Google blocks them for scripts.
>
> ⚠️ Never share this password in chat, email, or screenshots. It lives only in this `.env` file.

Save with `Ctrl+O`, Enter, then exit with `Ctrl+X`.

---

## 3. Set up the Dashboard (one-time)

Open a **second Terminal tab** (Cmd+T), then:

```bash
cd cyberguard-ai-package/dashboard
npm install
```

This downloads React and Vite. Takes a minute or two the first time.

---

## 4. Running it every day

### Terminal Tab 1 — Start the Backend

```bash
cd cyberguard-ai-package/backend
source venv/bin/activate
python3 main.py
```

Wait for:
```
API running at http://localhost:8000
```

Mac will ask camera permission the first time — click **OK**.

### Terminal Tab 2 — Start the Dashboard

```bash
cd cyberguard-ai-package/dashboard
npm run dev
```

Wait for:
```
Local:   http://localhost:5173/
```

### Open the Dashboard

Open your browser to:
```
http://localhost:5173
```

You'll see the CyberGuard AI dashboard with a big green **ARM NOW** button.

---

## 5. Using it

1. Click the big button to **ARM** — it turns red
2. Sit/walk in front of your webcam
3. Within a few seconds: an alert appears in the timeline + an email lands in your inbox
4. Click the red button to **DISARM** when done

---

## 6. Stopping everything

In each Terminal tab, press:
```
Ctrl + C
```

Both backend and dashboard stop cleanly. Your `.env`, alert history (while running), and code are all saved on disk — nothing is lost.

---

## 7. Starting again tomorrow

You don't need to redo any setup steps (1-3). Just repeat **Step 4**:

```bash
# Tab 1
cd cyberguard-ai-package/backend
source venv/bin/activate
python3 main.py
```

```bash
# Tab 2
cd cyberguard-ai-package/dashboard
npm run dev
```

Then open `http://localhost:5173`.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'cv2'` | You forgot `source venv/bin/activate` — check your prompt shows `(venv)` |
| Dashboard shows "Cannot reach backend" | Make sure Tab 1 (backend) is running BEFORE opening the dashboard |
| Camera permission denied | macOS Settings → Privacy & Security → Camera → enable Terminal, then fully quit and reopen Terminal |
| Email not sending | Double check `.env` — App Password must have NO spaces, and 2-Step Verification must be ON in your Google Account |
| Port 8000 already in use | Another backend instance is already running somewhere — close other Terminal tabs running `main.py` |

---

## Project Structure

```
cyberguard-ai-package/
├── backend/
│   ├── main.py              ← FastAPI + AI detection engine
│   ├── requirements.txt     ← Python dependencies
│   ├── .env.example         ← Template (copy to .env, fill in real values)
│   └── snapshots/           ← Alert photos saved here automatically
│
└── dashboard/
    ├── src/
    │   ├── App.jsx           ← Main dashboard layout
    │   ├── api/cyberguard.js ← Talks to backend API
    │   └── components/
    │       ├── NightModeToggle.jsx
    │       ├── StatusCard.jsx
    │       └── AlertTimeline.jsx
    └── package.json
```
