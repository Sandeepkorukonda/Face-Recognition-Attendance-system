import tkinter as tk
from tkinter import messagebox
import cv2
import os
import mysql.connector
import hashlib

# ---------- DB CONNECTION ----------
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",                   # 🔁 Use your actual MySQL username
        password="Sandeep@3640",      # 🔁 Use your actual MySQL password
        database="attendance_system"
    )

# ---------- HASH PASSWORD ----------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------- SAVE USER TO DB ----------
def save_user(name, email, password, role):
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (name, email, password_hash, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, hash_password(password), role))
        conn.commit()
        return True
    except mysql.connector.IntegrityError:
        messagebox.showerror("Error", f"User '{name}' already exists.")
        return False
    finally:
        cursor.close()
        conn.close()

# ---------- CAPTURE FACE ----------
def capture_face(name):
    save_path = os.path.join("dataset", name)
    os.makedirs(save_path, exist_ok=True)

    cap = cv2.VideoCapture(0)
    cv2.namedWindow("Capture Face - Press Space to Capture")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("Capture Face - Press Space to Capture", frame)
        key = cv2.waitKey(1)
        if key == 27:  # ESC to cancel
            break
        elif key == 32:  # SPACE to capture
            face_path = os.path.join(save_path, "image.jpg")
            cv2.imwrite(face_path, frame)
            messagebox.showinfo("Success", f"Face image saved at {face_path}")
            break

    cap.release()
    cv2.destroyAllWindows()

# ---------- REGISTER FUNCTION ----------
def register():
    name = name_entry.get().strip()
    email = email_entry.get().strip()
    password = password_entry.get()
    role = role_var.get()

    if not all([name, email, password]):
        messagebox.showwarning("Input Error", "All fields are required.")
        return

    if save_user(name, email, password, role):
        capture_face(name)
        messagebox.showinfo("Success", f"User '{name}' registered successfully!")

# ---------- GUI ----------
root = tk.Tk()
root.title("Face Registration")

tk.Label(root, text="Name:").grid(row=0, column=0, sticky='e')
tk.Label(root, text="Email:").grid(row=1, column=0, sticky='e')
tk.Label(root, text="Password:").grid(row=2, column=0, sticky='e')
tk.Label(root, text="Role:").grid(row=3, column=0, sticky='e')

name_entry = tk.Entry(root)
email_entry = tk.Entry(root)
password_entry = tk.Entry(root, show='*')
role_var = tk.StringVar(value="user")
role_menu = tk.OptionMenu(root, role_var, "user", "admin")

name_entry.grid(row=0, column=1)
email_entry.grid(row=1, column=1)
password_entry.grid(row=2, column=1)
role_menu.grid(row=3, column=1)

tk.Button(root, text="Register", command=register).grid(row=4, column=0, columnspan=2, pady=10)

root.mainloop()
