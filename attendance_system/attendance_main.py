import cv2
import numpy as np
import os
from deepface import DeepFace
from utils.email_alerts import send_email
import mysql.connector
from datetime import datetime, timedelta

# ---------- DB CONNECT ----------
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",           # 🔁 Replace with your username
        password="Sandeep@3640",  # 🔁 Replace with your password
        database="attendance_system"
    )

# ---------- Load Embeddings ----------
def load_embeddings(dataset_path):
    db = []
    for person in os.listdir(dataset_path):
        person_dir = os.path.join(dataset_path, person)
        if not os.path.isdir(person_dir): continue
        for img_file in os.listdir(person_dir):
            img_path = os.path.join(person_dir, img_file)
            try:
                rep = DeepFace.represent(img_path=img_path, model_name='SFace', detector_backend='opencv')[0]
                db.append({"name": person, "embedding": np.array(rep["embedding"])})
            except:
                continue
    return db

# ---------- Liveness Check ----------
def is_live_face(frame):
    try:
        analysis = DeepFace.analyze(frame, actions=['emotion'], detector_backend='opencv')
        return analysis is not None
    except:
        return False

# ---------- Cosine Similarity ----------
def cosine_similarity(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    return np.dot(a, b)

# ---------- Recognize Face ----------
def recognize_face(face_img, db, threshold=0.4):
    if not is_live_face(face_img):
        return None
    try:
        rep = DeepFace.represent(face_img, model_name='SFace', detector_backend='opencv')[0]["embedding"]
        face_emb = np.array(rep)
    except:
        return None

    best_name = None
    best_score = -1
    for entry in db:
        score = cosine_similarity(face_emb, entry["embedding"])
        if score > best_score:
            best_score = score
            best_name = entry["name"]

    if 1 - best_score < threshold:
        return best_name
    return None

# ---------- Log Attendance ----------
def log_attendance(name):
    conn = connect_db()
    cursor = conn.cursor()

    # Get user details
    cursor.execute("SELECT id, email FROM users WHERE name = %s", (name,))
    result = cursor.fetchone()
    if not result:
        print(f"User '{name}' not found in DB.")
        return
    user_id, user_email = result

    now = datetime.now()
    today = now.date()
    session = get_session(now.time())

    # Check for existing check-in today for this session
    cursor.execute("""
        SELECT id, check_in FROM attendance
        WHERE user_id = %s AND DATE(check_in) = %s AND session = %s
    """, (user_id, today, session))

    row = cursor.fetchone()
    if row:
        record_id, check_in_time = row
        duration = int((now - check_in_time).total_seconds())
        cursor.execute("""
            UPDATE attendance
            SET check_out = %s, duration_seconds = %s
            WHERE id = %s
        """, (now, duration, record_id))
        print(f"[✓] Updated check-out for {name}. Duration: {duration}s")
    else:
        cursor.execute("""
            INSERT INTO attendance (user_id, check_in, session, status)
            VALUES (%s, %s, %s, %s)
        """, (user_id, now, session, "Present"))
        print(f"[+] Check-in recorded for {name} at {now.strftime('%H:%M:%S')}")

        # 🔔 Trigger email on first check-in (e.g., if late)
        if session == "morning" and now.time() > datetime.strptime("09:00", "%H:%M").time():
            send_email(
                to_email=user_email,
                subject="🚨 Late Arrival Alert",
                body=f"Hi {name}, you arrived late for the morning session at {now.strftime('%H:%M:%S')}."
            )

    conn.commit()
    cursor.close()
    conn.close()

def detect_anomalies(user_id, name, check_in, duration_minutes, session):
    issues = []

    if duration_minutes < 15:
        issues.append("Short attendance (<15 min)")

    if check_in.time() > datetime.strptime("09:00", "%H:%M").time() and session == "morning":
        issues.append("Late arrival (after 9 AM)")

    # More rules can go here

    if issues:
        conn = connect_db()
        cursor = conn.cursor()
        for issue in issues:
            cursor.execute("""
                INSERT INTO anomalies (user_id, date, issue, session)
                VALUES (%s, %s, %s, %s)
            """, (user_id, check_in.date(), issue, session))
            print(f"⚠️ Anomaly Detected for {name}: {issue}")
        conn.commit()
        cursor.close()
        conn.close()
  


# ---------- Determine Session ----------
def get_session(current_time):
    if current_time < datetime.strptime("12:00", "%H:%M").time():
        return "morning"
    elif current_time < datetime.strptime("15:00", "%H:%M").time():
        return "afternoon"
    else:
        return "quit_time"

# ---------- Main Loop ----------
def run_attendance():
    print("🔍 Loading embeddings...")
    db = load_embeddings("dataset")
    print(f"✅ Loaded {len(db)} faces.")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Failed to access webcam.")
        return

    print("🎥 Webcam started. Press 'q' to quit.")
    seen_names = set()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        face_img = cv2.resize(frame, (160, 160))
        name = recognize_face(face_img, db)

        if name and name not in seen_names:
            seen_names.add(name)
            log_attendance(name)

        cv2.imshow("Attendance - Press 'q' to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("✅ Attendance session ended.")

# ---------- Run ----------
if __name__ == "__main__":
    run_attendance()
