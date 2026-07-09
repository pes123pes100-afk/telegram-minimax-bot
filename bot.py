import os
import requests
from flask import Flask, request
from telegram import Update, Bot
from telegram.ext import Application, ContextTypes, MessageHandler, CommandHandler, filters
import asyncio

# ضع القيم هنا كمتغيرات بيئة في لوحة Render (Environment Variables)
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL")  # رابط تطبيقك على Render، مثلا: https://your-app.onrender.com

MINIMAX_URL = "https://api.minimax.io/v1/text/chatcompletion_v2"
MODEL_NAME = "MiniMax-Text-01"  # عدّل حسب النموذج المتاح لك

flask_app = Flask(__name__)
telegram_app = Application.builder().token(TELEGRAM_TOKEN).build()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً! أرسل لي أي رسالة وسأجاوبك عبر MiniMax.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    headers = {
        "Authorization": f"Bearer {MINIMAX_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": user_text}],
    }

    try:
        response = requests.post(MINIMAX_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        reply_text = data["choices"][0]["message"]["content"]
    except Exception as e:
        reply_text = f"صار خطأ أثناء الاتصال بـ MiniMax: {e}"

    await update.message.reply_text(reply_text)


telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))


@flask_app.route("/webhook", methods=["POST"])
def webhook():
    asyncio.run(process_update())
    return "ok"


async def process_update():
    data = request.get_json(force=True)
    update = Update.de_json(data, telegram_app.bot)
    async with telegram_app:
        await telegram_app.process_update(update)


@flask_app.route("/")
def home():
    return "Bot is running!"


@flask_app.route("/set_webhook")
def set_webhook():
    bot = Bot(TELEGRAM_TOKEN)
    asyncio.run(bot.set_webhook(url=f"{WEBHOOK_URL}/webhook"))
    return "Webhook set!"


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    flask_app.run(host="0.0.0.0", port=port)
