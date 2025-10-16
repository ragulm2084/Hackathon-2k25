from typing import Optional
import smtplib
from email.message import EmailMessage
from ..config import get_settings


def send_email(recipient: str, subject: str, body: str) -> bool:
    settings = get_settings()
    if not (settings.SMTP_HOST and settings.SMTP_PORT and settings.SMTP_FROM):
        # No SMTP configured
        return False
    msg = EmailMessage()
    msg["From"] = settings.SMTP_FROM
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            server = smtplib.SMTP(settings.SMTP_HOST, int(settings.SMTP_PORT))
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        else:
            server = smtplib.SMTP(settings.SMTP_HOST, int(settings.SMTP_PORT))
        server.send_message(msg)
        server.quit()
        return True
    except Exception:
        return False
