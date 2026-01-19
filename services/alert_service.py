import requests
# from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

def send_telegram_alert(
        image_url
        ):
    TELEGRAM_BOT_TOKEN = '8035108620:AAHXChbPKgxsh_j069fo3A3JGt3U1AnpkUo'
    TELEGRAM_CHAT_ID = '-1003660814029'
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




