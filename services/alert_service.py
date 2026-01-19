import requests
# from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from dotenv import load_dotenv
import os

load_dotenv()

BOT = os.getenv("TELEGRAM_BOT_TOKEN")
ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram_alert(
        image_url
        ):
    TELEGRAM_BOT_TOKEN = BOT
    TELEGRAM_CHAT_ID = ID
    # caption = f"🚨 Người lạ tại camera {camera_code}"
    r = requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto",
        data={
            "chat_id": TELEGRAM_CHAT_ID,
            "photo": image_url,
            "caption": "đáng yêu quá"
        }
    )

    print("STATUS:", r.status_code)
    print("RESPONSE:", r.text)




