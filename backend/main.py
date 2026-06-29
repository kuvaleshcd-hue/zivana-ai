import cv2
import time
import os
import threading
import smtplib
import subprocess
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime
from ultralytics import YOLO
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from twilio.rest import Client

load_dotenv()
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD")
EMAIL_RECEIVER_RAW = os.getenv("EMAIL_RECEIVER")
EMAIL_RECEIVERS = [e.strip() for e in EMAIL_RECEIVER_RAW.split(",")] if EMAIL_RECEIVER_RAW else []
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
OWNER_WHATSAPP = os.getenv("OWNER_WHATSAPP")
NGROK_URL = os.getenv("NGROK_URL", "")
CONFIDENCE_THRESHOLD = 0.65
ALERT_COOLDOWN = 60
VIDEO_SOURCE = os.getenv("VIDEO_SOURCE", "0")

os.makedirs("snapshots", exist_ok=True)

state = {
    "armed": False,
    "shop_name": "My Shop",
    "alerts": [],
    "running": True
}

print("Loading AI model...")
model = YOLO("yolov8n.pt")


def play_siren():
    try:
        if os.path.exists("siren.wav"):
            subprocess.Popen(["afplay", "siren.wav"])
            print("🔊 Siren playing!")
        else:
            print("⚠️ siren.wav not found - skipping sound")
    except Exception as e:
        print(f"Sound error: {e}")


def send_whatsapp_alert(confidence, snapshot_path=None, is_sos=False):
    if not TWILIO_SID or not TWILIO_TOKEN or not OWNER_WHATSAPP:
        print("WhatsApp not configured - check .env")
        return
    try:
        client = Client(TWILIO_SID, TWILIO_TOKEN)
        now = datetime.now().strftime("%d %b %Y, %I:%M %p")

        if is_sos:
            body = (
                f"🆘 *SOS EMERGENCY ALERT*\n\n"
                f"🏪 Shop: {state['shop_name']}\n"
                f"⏰ Time: {now}\n\n"
                f"⚠️ OWNER HAS TRIGGERED EMERGENCY SOS\n"
                f"Please respond immediately!\n\n"
                f"_CyberGuard AI — Emergency Response_"
            )
        else:
            body = (
                f"🚨 *CyberGuard AI Alert*\n\n"
                f"🏪 Shop: {state['shop_name']}\n"
                f"⏰ Time: {now}\n"
                f"🎯 Confidence: {confidence:.0%}\n\n"
                f"A person was detected after closing time.\n"
                f"Please check your shop immediately.\n\n"
                f"_CyberGuard AI — Protecting your shop 24/7_"
            )

        msg_params = {
            "from_": "whatsapp:+14155238886",
            "to": f"whatsapp:{OWNER_WHATSAPP}",
            "body": body
        }

        # Add photo if snapshot exists and ngrok is configured
        if snapshot_path and NGROK_URL and not is_sos:
            photo_url = f"{NGROK_URL}/{snapshot_path}"
            msg_params["media_url"] = [photo_url]
            print(f"📸 Attaching photo: {photo_url}")

        client.messages.create(**msg_params)
        print(f"✅ WhatsApp {'SOS' if is_sos else 'alert'} sent to {OWNER_WHATSAPP}")
    except Exception as e:
        print(f"❌ WhatsApp failed: {e}")


def send_email_alert(snapshot_path, confidence):
    if not EMAIL_SENDER or not EMAIL_APP_PASSWORD or not EMAIL_RECEIVERS:
        print("Email not configured - check .env")
        return
    try:
        now = datetime.now().strftime("%d %b %Y, %I:%M %p")
        msg = MIMEMultipart()
        msg["From"] = EMAIL_SENDER
        msg["To"] = ", ".join(EMAIL_RECEIVERS)
        msg["Subject"] = f"CyberGuard AI Alert - {state['shop_name']}"
        body = (
            f"CyberGuard AI Security Alert\n\n"
            f"Shop: {state['shop_name']}\n"
            f"Time: {now}\n"
            f"Confidence: {confidence:.0%}\n\n"
            f"A person was detected at your shop after closing time.\n"
            f"Snapshot attached.\n\nCyberGuard AI"
        )
        msg.attach(MIMEText(body, "plain"))
        with open(snapshot_path, "rb") as f:
            img = MIMEImage(f.read())
            img.add_header("Content-Disposition", "attachment",
                           filename="alert_snapshot.jpg")
            msg.attach(img)
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_APP_PASSWORD)
        server.send_message(msg, to_addrs=EMAIL_RECEIVERS)
        server.quit()
        print(f"✅ Email sent to {', '.join(EMAIL_RECEIVERS)}")
    except Exception as e:
        print(f"❌ Email failed: {e}")


def detection_loop():
    source = int(VIDEO_SOURCE) if VIDEO_SOURCE.isdigit() else VIDEO_SOURCE
    print(f"Connecting to video source: {source}")
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"Could not open video source: {source}")
        return

    last_alert_time = 0
    consecutive_failures = 0
    print("Detection loop started. Waiting for ARM command from API...")

    while state["running"]:
        ret, frame = cap.read()
        if not ret:
            consecutive_failures += 1
            if consecutive_failures > 30:
                print("Lost connection. Reconnecting...")
                cap.release()
                time.sleep(2)
                cap = cv2.VideoCapture(source)
                consecutive_failures = 0
            continue
        consecutive_failures = 0

        human_found = False
        best_confidence = 0.0

        if state["armed"]:
            results = model(frame, verbose=False)
            for result in results:
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    if cls_id == 0 and confidence >= CONFIDENCE_THRESHOLD:
                        human_found = True
                        best_confidence = max(best_confidence, confidence)
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)

            if human_found:
                current_time = time.time()
                if current_time - last_alert_time > ALERT_COOLDOWN:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    snapshot_path = f"snapshots/alert_{timestamp}.jpg"
                    cv2.imwrite(snapshot_path, frame)
                    alert = {
                        "id": len(state["alerts"]) + 1,
                        "timestamp": datetime.now().isoformat(),
                        "confidence": round(best_confidence, 2),
                        "snapshot": snapshot_path
                    }
                    state["alerts"].append(alert)
                    print(f"🚨 HUMAN DETECTED! Confidence: {best_confidence:.0%}")
                    play_siren()
                    send_whatsapp_alert(best_confidence, snapshot_path=snapshot_path)
                    send_email_alert(snapshot_path, best_confidence)
                    last_alert_time = current_time

        time.sleep(0.03)

    cap.release()
    print("Detection loop stopped.")


app = FastAPI(title="CyberGuard AI API")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])
app.mount("/snapshots", StaticFiles(directory="snapshots"), name="snapshots")


@app.get("/")
def root():
    return {"message": "CyberGuard AI Running"}


@app.get("/status")
def get_status():
    return {
        "armed": state["armed"],
        "shop_name": state["shop_name"],
        "total_alerts": len(state["alerts"]),
        "last_alert": state["alerts"][-1] if state["alerts"] else None
    }


@app.post("/arm")
def arm_system():
    state["armed"] = True
    print("API: System ARMED")
    return {"status": "armed", "message": "System Armed"}


@app.post("/disarm")
def disarm_system():
    state["armed"] = False
    print("API: System DISARMED")
    return {"status": "disarmed", "message": "System Disarmed"}


@app.get("/alerts")
def get_alerts():
    return {"alerts": state["alerts"]}


@app.post("/sos")
def sos_alert():
    print("🆘 SOS triggered manually!")
    threading.Thread(
        target=send_whatsapp_alert,
        args=(0, None, True),
        daemon=True
    ).start()
    play_siren()
    return {"status": "sos_sent", "message": "SOS alert sent!"}


class ShopConfig(BaseModel):
    shop_name: str


@app.post("/config")
def update_config(config: ShopConfig):
    state["shop_name"] = config.shop_name.strip() or "My Shop"
    print(f"API: Shop name updated to '{state['shop_name']}'")
    return {"message": "Shop name updated", "shop_name": state["shop_name"]}


if __name__ == "__main__":
    import uvicorn
    detection_thread = threading.Thread(target=detection_loop, daemon=True)
    detection_thread.start()
    print("\n=== CyberGuard AI API ===")
    print("API running at http://localhost:8000")
    print("Docs at http://localhost:8000/docs\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
