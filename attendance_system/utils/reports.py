import pandas as pd
import mysql.connector
from datetime import datetime

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sandeep@3640",
        database="attendance_system"
    )

def generate_attendance_report(period="monthly"):
    conn = connect_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT u.name, a.check_in, a.check_out, a.session, a.duration_seconds
        FROM attendance a
        JOIN users u ON a.user_id = u.id
    """)

    records = cursor.fetchall()
    df = pd.DataFrame(records)

    if df.empty:
        print("⚠️ No attendance data found.")
        return

    # Convert timestamps
    df["check_in"] = pd.to_datetime(df["check_in"])
    df["check_out"] = pd.to_datetime(df["check_out"])
    df["date"] = df["check_in"].dt.date
    df["duration_minutes"] = (df["duration_seconds"] / 60).round(2)

    # Group by user and time period
    if period == "weekly":
        df["week"] = df["check_in"].dt.to_period("W").apply(lambda r: r.start_time.date())
        group_field = "week"
    else:
        df["month"] = df["check_in"].dt.to_period("M").astype(str)
        group_field = "month"

    report_file = f"attendance_report_{period}_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    with pd.ExcelWriter(report_file, engine='xlsxwriter') as writer:
        grouped = df.groupby(["name", group_field, "session"]).agg({
            "date": "nunique",
            "duration_minutes": "sum"
        }).reset_index()

        grouped.rename(columns={"date": "Days Present"}, inplace=True)
        grouped.to_excel(writer, sheet_name="Summary", index=False)

        # Raw detail sheet
        df.to_excel(writer, sheet_name="Raw Data", index=False)

    print(f"✅ {period.capitalize()} attendance report saved to {report_file}")

    cursor.close()
    conn.close()
