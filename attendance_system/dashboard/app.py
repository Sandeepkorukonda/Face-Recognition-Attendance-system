import streamlit as st
import pandas as pd
import mysql.connector
from datetime import datetime

# ----------------- DB Connection -----------------
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sandeep@3640",
        database="attendance_system"
    )

# ----------------- Fetch Attendance -----------------
def get_attendance_data():
    conn = connect_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT u.name, u.email, a.check_in, a.check_out, a.session, a.duration_seconds
        FROM attendance a
        JOIN users u ON a.user_id = u.id
        ORDER BY a.check_in DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame()
    
    df["check_in"] = pd.to_datetime(df["check_in"])
    df["check_out"] = pd.to_datetime(df["check_out"])
    df["date"] = df["check_in"].dt.date
    df["duration_minutes"] = (df["duration_seconds"] / 60).round(2)
    return df

# ----------------- Streamlit App -----------------
st.set_page_config(page_title="Attendance Dashboard", layout="wide")
st.title("📊 Attendance Dashboard")

df = get_attendance_data()

if df.empty:
    st.warning("No attendance data found.")
    st.stop()

#---new---
st.subheader("⚠️ Attendance Anomalies")

conn = connect_db()
cursor = conn.cursor(dictionary=True)
cursor.execute("""
    SELECT a.date, u.name, a.session, a.issue
    FROM anomalies a
    JOIN users u ON a.user_id = u.id
    ORDER BY a.date DESC
""")
anom_df = pd.DataFrame(cursor.fetchall())
cursor.close()
conn.close()

if not anom_df.empty:
    st.dataframe(anom_df, use_container_width=True)
else:
    st.success("🎉 No anomalies detected!")

# ----------------- Filters -----------------
with st.sidebar:
    st.header("🔎 Filters")
    selected_names = st.multiselect("Select Users", df["name"].unique(), default=list(df["name"].unique()))
    selected_sessions = st.multiselect("Select Sessions", df["session"].unique(), default=list(df["session"].unique()))
    selected_dates = st.date_input("Select Date Range", [])

# Apply filters
filtered_df = df[
    df["name"].isin(selected_names) &
    df["session"].isin(selected_sessions)
]

if selected_dates:
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
        filtered_df = filtered_df[
            (filtered_df["date"] >= start_date) & (filtered_df["date"] <= end_date)
        ]

# ----------------- Summary Stats -----------------
st.subheader("📌 Summary")
col1, col2, col3 = st.columns(3)
col1.metric("Total Records", len(filtered_df))
col2.metric("Total Users", filtered_df["name"].nunique())
col3.metric("Total Minutes", filtered_df["duration_minutes"].sum())

# ----------------- Data Table -----------------
st.subheader("📄 Attendance Records")
st.dataframe(filtered_df, use_container_width=True)

# ----------------- Charts -----------------
st.subheader("📈 Attendance by User")
chart_data = filtered_df.groupby("name")["duration_minutes"].sum().sort_values()
st.bar_chart(chart_data)

# ----------------- Export -----------------
st.subheader("📁 Export Data")
if st.button("Download CSV"):
    st.download_button("Click to download", filtered_df.to_csv(index=False), file_name="attendance_filtered.csv")

