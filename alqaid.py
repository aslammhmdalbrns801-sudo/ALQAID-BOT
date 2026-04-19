import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp
import os

# توكن البوت الخاص بك
API_TOKEN = '8569468189:AAGUZyP4LlK_OYIpmmvLqIICIlOgFroDhK8'
bot = telebot.TeleBot(API_TOKEN)

URLS_CACHE = {}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "👑 **أهلاً بك في بوت القائد للتحميل**\n\n"
        "أرسل لي أي رابط (TikTok, YT, FB, Insta)\n"
        "وسأقوم بالواجب فوراً!"
    )
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    url = message.text
    if "http" not in url:
        bot.reply_to(message, "❌ القائد يطلب منك إرسال رابط صحيح.")
        return

    msg = bot.reply_to(message, "⏳ جاري استخراج البيانات برأس مرفوعة...", parse_mode='Markdown')
    URLS_CACHE[message.chat.id] = url

    markup = InlineKeyboardMarkup()
    btn_video = InlineKeyboardButton("🎥 فيديو", callback_data="vid")
    btn_audio = InlineKeyboardButton("🎵 صوت", callback_data="aud")
    markup.add(btn_video, btn_audio)

    bot.edit_message_text("🌑 **اختر كيف تريد التحميل يا بطل:**", 
                          chat_id=message.chat.id, 
                          message_id=msg.message_id, 
                          reply_markup=markup, 
                          parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    chat_id = call.message.chat.id
    url = URLS_CACHE.get(chat_id)
    
    if not url:
        bot.answer_callback_query(call.id, "حدث خطأ، أعد إرسال الرابط.")
        return

    bot.edit_message_text("🚀 القائد ينفذ العملية الآن... انتظر قليلاً", 
                          chat_id=chat_id, 
                          message_id=call.message.message_id)

    ydl_opts = {}
    if call.data == "vid":
        ydl_opts = {'format': 'best', 'outtmpl': f'video_{chat_id}.%(ext)s', 'quiet': True}
        mode = 'video'
    else:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'audio_{chat_id}.%(ext)s',
            'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
            'quiet': True
        }
        mode = 'audio'

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if mode == 'audio':
                filename = filename.rsplit('.', 1)[0] + '.mp3'

        with open(filename, 'rb') as f:
            if mode == 'video':
                bot.send_video(chat_id, f, caption="✨ تم التنفيذ بأمر القائد")
            else:
                bot.send_audio(chat_id, f, caption="✨ تم التنفيذ بأمر القائد")
        
        os.remove(filename)
        bot.delete_message(chat_id, call.message.message_id)
    except Exception as e:
        bot.send_message(chat_id, f"❌ حدث خطأ: {str(e)}")

print("🌑 Al-Qaid Bot is active...")
bot.infinity_polling()

