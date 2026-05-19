import telebot
from environs import Env
from google import genai
from google.genai import types
import logging
import time
import threading

env = Env()
env.read_env()

TOKEN = env.str("TELEGRAM_BOT_TOKEN")
GEMINI_KEY = env.str("GEMINI_API_KEY")
MODEL_ID = env.str("MODEL_ID")

bot = telebot.TeleBot(TOKEN)
client = genai.Client(api_key=GEMINI_KEY)

logging.basicConfig(level=logging.INFO)

SYSTEM_PROMPT = (
    "Sen professional Senior Software Engineer-san. "
    "Javob ni uncha chuzma qisqa va anniq javob ber lekin kod ni profissional darajada yoz!"
    "Javobingni faqat Telegram HTML formatida ber. "
    "Kodlarni <pre><code>...</code></pre> teglariga o'ra. "
    "Qalin matn uchun <b>...</b> ishlat. "
    "Javobingda faqat toza HTML ishlat, Markdown belgilari umuman bo'lmasin."
)

def animate_loading(chat_id, message_id, stop_event):
    frames = [
        "Uylamoqda... ⌛",
        "Javob tayyorlanmoqda... ⏳",
        "Uylamoqda... ⏳",
        "Javob tayyorlanmoqda... ⌛"
    ]
    i = 0
    while not stop_event.is_set():
        try:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=frames[i]
            )
            i += 1
            time.sleep(1.5) 
        except:
            break

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Salom! Men sizning professional yordamchingizman. Kodingizni yuboring!")
frames = [
        "Uylamoqda... ⌛",
        "Javob tayyorlanmoqda... ⏳",
        "Uylamoqda... ⏳",
        "Javob tayyorlanmoqda... ⌛"
    ]
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    waiting_msg = bot.reply_to(message, frames[0])
    
    stop_animation = threading.Event()
    
    animation_thread = threading.Thread(
        target=animate_loading, 
        args=(message.chat.id, waiting_msg.message_id, stop_animation)
    )
    animation_thread.start()
    
    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=message.text,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
            )
        )

        stop_animation.set()
        animation_thread.join()

        bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=waiting_msg.message_id,
            text=response.text,
            parse_mode='HTML'
        )

    except Exception as e:
        stop_animation.set()
        logging.error(f"Xato: {e}")
        
        final_text = response.text if 'response' in locals() else "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring."
        
        try:
            bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=waiting_msg.message_id,
                text=final_text,
                parse_mode='HTML'
            )
        except:
            bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=waiting_msg.message_id,
                text=final_text
            )

if __name__ == '__main__':
    print(f"🚀 Bot {MODEL_ID} (Telebot) animatsiya bilan ishga tushdi...")
    bot.infinity_polling()