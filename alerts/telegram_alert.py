import requests
from utils.config_loader import load_config


def send_telegram_alert(message: str) -> bool:
    config = load_config().get("alerts", {}).get("telegram", {})
    if not config.get("enabled", False):
        return False

    bot_token = config.get("bot_token")
    chat_id = config.get("chat_id")
    if not bot_token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception:
        return False
