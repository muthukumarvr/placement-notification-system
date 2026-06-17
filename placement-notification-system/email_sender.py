import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

SMTP_SERVER = "smtp.gmail.com"   # or your provider
SMTP_PORT = 587
SENDER_EMAIL = os.getenv("EMAIL_USER", "your-email@gmail.com")
SENDER_PASSWORD = os.getenv("EMAIL_PASS", "your-app-password")

def send_placement_email(student_name, student_email, company, role, date, venue, reg_link):
    """
    Send a personalized email to a single student.
    """
    subject = f"Placement Drive: {company} - {role}"
    body = f"""
Dear {student_name},

We are pleased to inform you about the upcoming placement drive for {company}.

Role: {role}
Date: {date}
Venue: {venue}

Please register using the following link:
{reg_link}

Best regards,
Placement Cell
    """

    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = student_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send email to {student_email}: {e}")
        return False