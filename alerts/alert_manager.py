from datetime import datetime
from typing import Any

from alerts.email_alert import send_email_alert
from alerts.telegram_alert import send_telegram_alert
from utils.config_loader import load_config
from utils.logging_config import get_logger

logger = get_logger("alert_manager", "alerts")


def build_message(event: str, severity: str, details: str) -> str:
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    return f"[{timestamp}] {event} - Severity: {severity}\nDetails: {details}"


def emit_alert(event: str, severity: str, details: str, context: dict[str, Any] | None = None) -> None:
    severity = severity.upper()
    message = build_message(event, severity, details)

    logger.info(message)
    logger.debug(f"Alert context: {context}")

    config = load_config().get("alerts", {})
    threshold = config.get("severity_threshold", "HIGH").upper()
    enabled_email = config.get("email", {}).get("enabled", False)
    enabled_telegram = config.get("telegram", {}).get("enabled", False)

    if enabled_email and severity in ["HIGH", "CRITICAL"]:
        send_email_alert(f"Vortex Alert: {event}", message)

    if enabled_telegram and severity in ["HIGH", "CRITICAL"]:
        send_telegram_alert(message)

    if severity in ["HIGH", "CRITICAL"]:
        print(message)
