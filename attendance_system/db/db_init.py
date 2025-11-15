import mysql.connector

# Update with your MySQL credentials
conn = mysql.connector.connect(
    host="localhost",
    user="root",       # 🔁 Replace with your MySQL username
    password="Sandeep@3640",   # 🔁 Replace with your MySQL password
    database="attendance_system"
)

cursor = conn.cursor()

# Create users table (admin/user roles)
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'user') DEFAULT 'user',
    UNIQUE(name)
)
""")

# Create attendance logs table
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    check_in DATETIME,
    check_out DATETIME,
    duration_seconds INT,
    session ENUM('morning', 'afternoon', 'quit_time'),
    status VARCHAR(50),
    FOREIGN KEY (user_id) REFERENCES users(id)
)
""")

# Create permissions table (5/month default)
cursor.execute("""
CREATE TABLE IF NOT EXISTS permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    month_year VARCHAR(7),
    remaining INT DEFAULT 5,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(user_id, month_year)
)
""")

conn.commit()
print("✅ Tables created successfully.")

cursor.close()
conn.close()
