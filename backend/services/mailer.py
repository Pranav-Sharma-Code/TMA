"""Email helper (SMTP).

WHAT: send a single email, plain text or HTML.
WHY : requirement - the daily trek reminder and the monthly admin report must
      be emailed, not just printed to the terminal / saved to a file.
HOW : smtplib + STARTTLS against the server named in .env (Gmail's SMTP by
      default - use an App Password, not the account password). If
      SMTP_USERNAME/SMTP_PASSWORD are blank, sending is skipped (and logged)
      instead of raising, so a missing .env setting never crashes a job.
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from flask import current_app


def send_email(to, subject, body, html=False):
    cfg = current_app.config
    if not cfg.get("SMTP_USERNAME") or not cfg.get("SMTP_PASSWORD"):
        print(f"[mailer] SMTP not configured in .env - skipped email to {to}: {subject}")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = cfg["SMTP_FROM"]
    msg["To"] = to
    msg.attach(MIMEText(body, "html" if html else "plain"))

    try:
        with smtplib.SMTP(cfg["SMTP_HOST"], cfg["SMTP_PORT"], timeout=10) as server:
            server.starttls()
            server.login(cfg["SMTP_USERNAME"], cfg["SMTP_PASSWORD"])
            server.sendmail(cfg["SMTP_FROM"], [to], msg.as_string())
        print(f"[mailer] sent to {to}: {subject}")
        return True
    except smtplib.SMTPException as e:
        print(f"[mailer] failed to send to {to}: {e}")
        return False
