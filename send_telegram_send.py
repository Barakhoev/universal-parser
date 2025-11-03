#!/usr/bin/env python3
import os, sys, requests

def send_file_telegram(token, chat_id, file_path):
    url = f"https://api.telegram.org/bot{token}/sendDocument"
    with open(file_path, "rb") as f:
        files = {"document": f}
        data = {"chat_id": chat_id, "caption": "Отчёт тестов"}
        r = requests.post(url, data=data, files=files, timeout=30)
    return r

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: send_telegram_send.py <report.html>")
        sys.exit(1)
    html = sys.argv[1]
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("Please set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables.")
        sys.exit(2)
    resp = send_file_telegram(token, chat_id, html)
    print("Telegram response:", resp.status_code, resp.text)
