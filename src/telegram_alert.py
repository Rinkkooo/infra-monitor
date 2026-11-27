import os

import requests
from dotenv import load_dotenv

load_dotenv()


def send_telegram_message(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("[WARNING] Telegram credentials are not configured")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as error:
        # The request URL contains the bot token. Log only a safe error summary.
        detail = (
            f"HTTP {error.response.status_code}"
            if error.response is not None
            else type(error).__name__
        )
        print(f"[WARNING] Failed to send Telegram alert: {detail}")
