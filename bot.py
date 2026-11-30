import telebot
from telebot import types
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# Фейковый сервер для Render (чтобы сервер не выдавал ошибку)
def run_fake_server():
    server = HTTPServer(('0.0.0.0', 8080), BaseHTTPRequestHandler)
    server.serve_forever()

threading.Thread(target=run_fake_server, daemon=True).start()

TOKEN = os.environ.get("BOT_TOKEN", "9240494719:AAGd4WjTNzFhtykI4qWsfo6syf51Tl2XXlI")
bot = telebot.TeleBot(TOKEN)

# БАЗА КОМПЛЕКТУЮЩИХ
COMPONENTS = {
    "cpu": [
        {"name": "Intel Core i3-12100F", "price": 8000, "socket": "LGA1700"},
        {"name": "AMD Ryzen 5 5600", "price": 12000, "socket": "AM4"}
    ],
    "motherboard": [
        {"name": "MSI H610M (Intel)", "price": 6000, "socket": "LGA1700"},
        {"name": "Gigabyte B550M (AMD)", "price": 8000, "socket": "AM4"}
    ]
}

# Временная память для выбора пользователя
user_data = {}

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🎮 Начать сборку ПК"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id, 
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Добро пожаловать в игру BuildYourPC! 🖥️\n"
        "Собери ПК правильно, иначе он сгорит! 💥\n\n"
        "Жми кнопку внизу, чтобы начать!", 
        reply_markup=get_main_keyboard()
    )

@bot.message_handler(func=lambda message: message.text == "🎮 Начать сборку ПК")
def play(message):
    user_data[message.chat.id] = {} # Очищаем память для нового пользователя
    markup = types.InlineKeyboardMarkup(row_width=1)
    for cpu in COMPONENTS["cpu"]:
        markup.add(types.InlineKeyboardButton(text=f"{cpu['name']} ({cpu['price']}₽)", callback_data=f"cpu_{cpu['name']}"))
    
    bot.send_message(message.chat.id, "Шаг 1. Выбери процессор:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('cpu_'))
def handle_cpu(call):
    cpu_name = call.data.split('_')[1]
    user_data[call.message.chat.id]['cpu'] = cpu_name
    bot.answer_callback_query(call.id)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for mb in COMPONENTS["motherboard"]:
        markup.add(types.InlineKeyboardButton(text=f"{mb['name']} ({mb['price']}₽)", callback_data=f"mb_{mb['name']}"))
        
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Ты выбрал процессор: {cpu_name}\n\nШаг 2. Теперь выбери материнскую плату:",
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('mb_'))
def handle_mb(call):
    mb_name = call.data.split('_')[1]
    cpu_name = user_data.get(call.message.chat.id, {}).get('cpu')
    bot.answer_callback_query(call.id)
    
    if not cpu_name:
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text="Ошибка. Начни сборку заново.")
        return

    # Ищем сокеты в базе данных
    cpu_socket = next((c['socket'] for c in COMPONENTS["cpu"] if c['name'] == cpu_name), None)
    mb_socket = next((m['socket'] for m in COMPONENTS["motherboard"] if m['name'] == mb_name), None)

    # ПРОВЕРКА СОВМЕСТИМОСТИ (СГОРИТ ИЛИ НЕТ)
    if cpu_socket == mb_socket:
        result = "✅ **СБОРКА УСПЕШНА!**\nПК запустился без проблем. Ты получаешь +10 очков в рейтинг! 🏆\n(Рейтинг добавим позже)"
    else:
        result = f"💥 **ПК СГОРЕЛ!**\nПроцессор с сокетом {cpu_socket} физически не влезает в материнку с сокетом {mb_socket}. \nПопробуй снова!"

    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Твой выбор:\nПроцессор: {cpu_name}\nМатеринка: {mb_name}\n\n{result}",
        parse_mode='Markdown'
    )

print("Бот запускается на сервере...")
bot.infinity_polling()
