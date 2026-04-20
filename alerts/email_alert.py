import smtplib
from email.message import EmailMessage
from utils.config_loader import load_config


def send_email_alert(subject: str, body: str) -> bool:
    config = load_config().get("alerts", {}).get("email", {})
    if not config.get("enabled", False):
        return False

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = config.get("sender", "ghostnet@local")
    message["To"] = ", ".join(config.get("recipients", []))
    message.set_content(body)

    try:
        with smtplib.SMTP(config.get("smtp_host", "localhost"), int(config.get("smtp_port", 25))) as smtp:
            smtp.send_message(message)
        return True
    except Exception:
        return False
