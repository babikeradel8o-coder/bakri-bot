import requests
import time
import os
import random
from datetime import datetime
from flask import Flask, request, jsonify
from threading import Thread

BOT_TOKEN = "8657067891:AAENEXG6CeTjZcZ4Ic1v-giNLFBIKjeornk"
DEVELOPER_NAME = "بكري بيس"
WATERMARK = "[BAKRI BIS AI]"
BOT_USERNAME = "BakriImageBot"

IMAGE_WIDTH = 2048
IMAGE_HEIGHT = 2048

app = Flask(__name__)
last_update_id = 0
processed_ids = set()

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=10)
    except:
        pass

def send_photo(chat_id, image_url, caption=""):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    try:
        requests.post(url, json={"chat_id": chat_id, "photo": image_url, "caption": caption[:1024]}, timeout=45)
    except:
        pass

def get_updates():
    global last_update_id
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    try:
        response = requests.get(url, params={"offset": last_update_id + 1, "timeout": 30, "limit": 100}, timeout=35)
        return response.json().get("result", [])
    except:
        return []

def generate_image(prompt):
    try:
        clean_prompt = prompt.strip()
        encoded = clean_prompt.replace(" ", "%20")
        quality_words = ["8K", "HDR", "professional", "masterpiece", "ultra high quality", "photorealistic", "cinematic"]
        enhancer = random.choice(quality_words)
        final_prompt = f"{clean_prompt}, {enhancer}"
        encoded_prompt = final_prompt.replace(" ", "%20")
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={IMAGE_WIDTH}&height={IMAGE_HEIGHT}&nologo=true&enhance=true&seed={int(time.time())}"
        return url
    except:
        return None

def get_welcome_message():
    return f"🌟 {WATERMARK} 🌟\n🎨 جودة {IMAGE_WIDTH}×{IMAGE_HEIGHT}\n✨ أرسل أي وصف وسأولد لك صورة\n👨‍💻 {DEVELOPER_NAME}"

def handle_message(text, chat_id):
    text_lower = text.lower().strip()
    if text_lower in ["/start", "ابدأ"]:
        return get_welcome_message()
    elif len(text) > 3:
        return None, text
    else:
        return "🎨 أرسل وصفاً للصورة (أكثر من 3 أحرف)"

def run_bot():
    global last_update_id, processed_ids
    while True:
        try:
            updates = get_updates()
            for update in updates:
                update_id = update.get("update_id")
                if update_id in processed_ids:
                    continue
                if "message" in update:
                    msg = update["message"]
                    chat_id = msg["chat"]["id"]
                    text = msg.get("text", "")
                    if text:
                        result = handle_message(text, chat_id)
                        if isinstance(result, tuple):
                            _, prompt = result
                            send_message(chat_id, f"🎨 جاري توليد الصورة...")
                            image_url = generate_image(prompt)
                            if image_url:
                                caption = f"✨ {WATERMARK}\n📝 {prompt}\n👨‍💻 {DEVELOPER_NAME}"
                                send_photo(chat_id, image_url, caption)
                            else:
                                send_message(chat_id, "❌ فشل التوليد")
                        elif result:
                            send_message(chat_id, result)
                        processed_ids.add(update_id)
                        if update_id > last_update_id:
                            last_update_id = update_id
                        if len(processed_ids) > 200:
                            processed_ids.clear()
            time.sleep(0.5)
        except Exception as e:
            time.sleep(5)

@app.route('/')
def home():
    return f"{WATERMARK} - بوت يعمل 24/7"

if __name__ == "__main__":
    bot_thread = Thread(target=run_bot)
    bot_thread.daemon = True
    bot_thread.start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
