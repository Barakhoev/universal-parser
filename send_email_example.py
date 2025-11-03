#!/usr/bin/env python3
import os, sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib, ssl

def send_email(smtp_host, smtp_port, smtp_user, smtp_pass, sender, recipients, subject, html_file):
    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(html, "html"))
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_host, int(smtp_port), context=context) as s:
        s.login(smtp_user, smtp_pass)
        s.sendmail(sender, recipients, msg.as_string())

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: send_email_example.py <report.html>")
        sys.exit(1)
    html = sys.argv[1]
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = os.getenv("SMTP_PORT", "465")
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    sender = os.getenv("EMAIL_FROM")
    to = os.getenv("EMAIL_TO", "")
    recipients = [x.strip() for x in to.split(",") if x.strip()]
    if not all([smtp_host, smtp_user, smtp_pass, sender, recipients]):
        print("Please set SMTP_HOST, SMTP_USER, SMTP_PASS, EMAIL_FROM, EMAIL_TO environment variables.")
        sys.exit(2)
    send_email(smtp_host, smtp_port, smtp_user, smtp_pass, sender, recipients, "Автоматический отчёт", html)
    print("Email sent (attempt).")
