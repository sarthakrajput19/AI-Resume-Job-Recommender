import os
import smtplib
from pathlib import Path
from email.message import EmailMessage


def _load_local_env():
    """Load simple KEY=VALUE pairs from the project .env file if present."""
    env_path = Path(__file__).resolve().parent.parent / ".env"

    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key and value and not os.getenv(key):
            os.environ[key] = value


def send_otp_email(receiver_email, otp):
    _load_local_env()

    sender_email = os.getenv("CAREERMATCH_EMAIL")
    app_password = os.getenv("CAREERMATCH_APP_PASSWORD")

    if not sender_email or not app_password:
        return False, (
            "Email settings are not configured. Create a .env file in the "
            "project root with CAREERMATCH_EMAIL and CAREERMATCH_APP_PASSWORD."
        )

    message = EmailMessage()
    message["Subject"] = "CareerMatch AI - Password Reset OTP"
    message["From"] = sender_email
    message["To"] = receiver_email
    message.set_content(
        f"""Hello,

Your CareerMatch AI password reset OTP is: {otp}

This OTP is valid for 5 minutes.
If you did not request this, ignore this email.

Regards,
CareerMatch AI Team
"""
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
            server.login(sender_email, app_password)
            server.send_message(message)
        return True, "OTP sent successfully."
    except Exception as error:
        return False, f"Email sending failed: {error}"
