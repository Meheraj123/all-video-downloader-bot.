import os
import asyncio
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# Flask Web Server Setup (To keep the server alive)
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    flask_app.run(host='0.0.0.0', port=port)

# এখানে আপনার BotFather থেকে পাওয়া Token বসান
TOKEN = "8921861827:AAEqJKHTjcoqrXLeyCLeioOuXfZugx87hFo"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to AllVideoDownloaderXBot!\n\n"
        "🎥 Send me any video link (TikTok, FB, YouTube etc.), and I will try to download it for you!"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📥 Just send a supported video link.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    if not url.startswith("http"):
        await update.message.reply_text("❌ Please send a valid video link!")
        return

    status_message = await update.message.reply_text("⏳ Processing your link... Please wait...")

    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': 'downloaded_video.%(ext)s',
        'max_filesize': 50 * 1024 * 1024,
        'quiet': True
    }

    try:
        loop = asyncio.get_event_loop()
        await status_message.edit_text("📥 Downloading video to server...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(url, download=True))
            filename = ydl.prepare_filename(info)

        await status_message.edit_text("📤 Uploading video to Telegram...")
        with open(filename, 'rb') as video_file:
            await update.message.reply_video(video=video_file, caption="✅ Here is your downloaded video!")
        
        if os.path.exists(filename):
            os.remove(filename)
        await status_message.delete()

    except Exception as e:
        await status_message.edit_text(f"❌ Failed to download video. Reason: {str(e)}")
        if 'filename' in locals() and os.path.exists(filename):
            os.remove(filename)

# Bot Setup
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

if __name__ == "__main__":
    print("✅ Starting Web Server...")
    # Flask রান করা ব্যাকগ্রাউন্ড থ্রেডে
    threading.Thread(target=run_flask, daemon=True).start()
    
    print("✅ Bot is running...")
    app.run_polling(close_loop=False)