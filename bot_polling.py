import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "ضع_التوكن_هنا")
MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY", "ضع_مفتاح_API_هنا")

MINIMAX_URL = "https://api.minimax.io/v1/text/chatcompletion_v2"
MODEL_NAME = "MiniMax-Text-01"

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

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()


E0F
