import yagmail

# SETUP YOUR EMAIL HERE
YOUR_EMAIL = "sandeepkorukonda550@gmail.com"
APP_PASSWORD = "Sandeep@3640"  # App password or Gmail password (less secure apps)

def send_email(to_email, subject, body):
    try:
        yag = yagmail.SMTP(YOUR_EMAIL, APP_PASSWORD)
        yag.send(to=to_email, subject=subject, contents=body)
        print(f"✅ Email sent to {to_email}")
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
