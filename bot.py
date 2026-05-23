import os
import re
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# ========== إعدادات البوت ==========
TOKEN = "8636806122:AAGv88SGAIa2VS3ZUDa2Xl3fi1fOr7C37xg"
DOWNLOAD_PATH = "downloads/"

# إنشاء المجلد إذا لم يكن موجودًا
if not os.path.exists(DOWNLOAD_PATH):
    os.makedirs(DOWNLOAD_PATH)

# ========== دالة تحميل الفيديو ==========
async def download_video(url: str):
    ydl_opts = {
        'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s.%(ext)s'),
        'format': 'bestvideo+bestaudio/best',
        'merge_output_format': 'mp4',
        'quiet': True,
        'no_warnings': True,
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = await asyncio.to_thread(ydl.extract_info, url, download=True)
            file_path = ydl.prepare_filename(info)
            if not file_path.endswith('.mp4'):
                file_path = file_path.rsplit('.', 1)[0] + '.mp4'
            return file_path
    except Exception as e:
        print(f"خطأ: {e}")
        return None

# ========== دالة التحقق من الرابط ==========
def is_supported_platform(url: str):
    patterns = {
        'تويتر': r'(https?://)?(www\.)?(twitter\.com|x\.com)/\S+',
        'تيك توك': r'(https?://)?(www\.)?(tiktok\.com)/\S+',
        'انستقرام': r'(https?://)?(www\.)?(instagram\.com)/\S+',
        'سناب شات': r'(https?://)?(www\.)?(snapchat\.com)/\S+'
    }
    for platform, pattern in patterns.items():
        if re.match(pattern, url):
            return platform
    return None

# ========== أمر /start ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎥 *مرحبًا بك في بوت تحميل الفيديوهات*\n\n"
        "أرسل لي رابط فيديو من:\n"
        "✅ تويتر (X)\n"
        "✅ تيك توك\n"
        "✅ انستقرام\n"
        "✅ سناب شات\n\n"
        "سأقوم بتحميله لك بجودة عالية وبدون علامة مائية 💎",
        parse_mode="Markdown"
    )

# ========== معالجة الروابط ==========
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    platform = is_supported_platform(url)
    
    if not platform:
        await update.message.reply_text("❌ الرابط غير مدعوم. أرسل رابطًا من تويتر، تيك توك، انستقرام، أو سناب شات.")
        return
    
    status_msg = await update.message.reply_text(f"⏳ جاري تحميل الفيديو من {platform} ...")
    
    file_path = await download_video(url)
    
    if file_path and os.path.exists(file_path):
        with open(file_path, 'rb') as video:
            await update.message.reply_video(
                video=video,
                caption=f"✅ تم التحميل بنجاح من {platform}\n🎬 جودة عالية | بدون علامة مائية",
                supports_streaming=True
            )
        os.remove(file_path)
        await status_msg.delete()
    else:
        await status_msg.edit_text(f"❌ فشل التحميل. تأكد من الرابط وحاول مرة أخرى.")

# ========== تشغيل البوت ==========
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    
    print("✅ البوت يعمل... ارسل له رابط الآن")
    app.run_polling()

if __name__ == "__main__":
    main()