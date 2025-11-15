import tkinter as tk
from tkinter import messagebox
import mysql.connector
import hashlib

# ---------- Connect to DB ----------
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",  # 🔁 Change if needed
        password="Sandeep@3640",  # 🔁 Change if needed
        database="attendance_system"
    )

# ---------- Hash Password ----------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------- Verify Login ----------
def verify_login(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash, role FROM users WHERE name = %s", (username,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row:
        stored_hash, role = row
        if stored_hash == hash_password(password):
            return role
    return None

# ---------- Login Action ----------
def login():
    username = user_entry.get().strip()
    password = pass_entry.get()

    if not username or not password:
        messagebox.showwarning("Input Error", "Please enter both username and password.")
        return

    role = verify_login(username, password)
    if role == "admin":
        messagebox.showinfo("Login Success", f"Welcome Admin {username}!")
        # TODO: Redirect to admin dashboard
    elif role == "user":
        messagebox.showinfo("Login Success", f"Welcome {username}!")
        # TODO: Redirect to user dashboard
    else:
        messagebox.showerror("Login Failed", "Invalid credentials.")

# ---------- GUI ----------
root = tk.Tk()
root.title("Login")

tk.Label(root, text="Username:").grid(row=0, column=0, sticky='e')
tk.Label(root, text="Password:").grid(row=1, column=0, sticky='e')

user_entry = tk.Entry(root)
pass_entry = tk.Entry(root, show='*')

user_entry.grid(row=0, column=1)
pass_entry.grid(row=1, column=1)

tk.Button(root, text="Login", command=login).grid(row=2, column=0, columnspan=2, pady=10)

root.mainloop()
