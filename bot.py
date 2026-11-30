import telebot
from telebot import types
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# Фейковый сервер для Render
def run_fake_server():
    server = HTTPServer(('0.0.0.0', 8080), BaseHTTPRequestHandler)
    server.serve_forever()

threading.Thread(target=run_fake_server, daemon=True).start()

TOKEN = os.environ.get("BOT_TOKEN", "9240494719:AAGd4WjTNzFhtykI4qWsfo6syf51Tl2XXlI")
bot = telebot.TeleBot(TOKEN)

# БАЗА КОМПЛЕКТУЮЩИХ (пока маленькая, для теста)
COMPONENTS = {
    "cpu": [
        {"name": "Intel Core i3-12100F", "price": 8000, "socket": "LGA1700", "tdp": 58},
        {"name": "AMD Ryzen 5 5600", "price": 12000, "socket": "AM4", "tdp": 65}
    ],
    "gpu": [
        {"name": "GTX 1650", "price": 15000, "tdp": 75, "length": 200},
        {"name": "RTX 3060", "price": 30000, "tdp": 170, "length": 242}
    ],
    "motherboard": [
        {"name": "MSI H610M", "price": 6000, "socket": "LGA1700", "memory": "DDR4"},
        {"name": "Gigabyte B550M", "price": 8000, "socket": "AM4", "memory": "DDR4"}
    ]
}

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
        "Здесь ты сможешь собрать свой идеальный компьютер, не рискуя реальными деньгами.\n\n"
        "Жми кнопку внизу, чтобы начать!",
        reply_markup=get_main_keyboard()
    )

@bot.message_handler(func=lambda message: message.text == "🎮 Начать сборку ПК")
def play(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("1", "2", "3")
    bot.send_message(
        message.chat.id,
        "Отлично! Выбирай бюджет своей сборки:\n"
        "1️⃣ Эконом (50 000 ₽)\n"
        "2️⃣ Средний (100 000 ₽)\n"
        "3️⃣ Богач (200 000 ₽)\n\n"
        "Напиши цифру 1, 2 или 3",
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: message.text in ["1", "2", "3"])
def choose_budget(message):
    # Создаем кнопки для процессоров
    markup = types.InlineKeyboardMarkup(row_width=1)
    for cpu in COMPONENTS["cpu"]:
        btn = types.InlineKeyboardButton(text=f"{cpu['name']} ({cpu['price']}₽)", callback_data=f"cpu_{cpu['name']}")
        markup.add(btn)
    
    bot.send_message(
        message.chat.id,
        "Отлично! Теперь выбери процессор:",
        reply_markup=markup
    )

# Обработка нажатия на кнопку процессора
@bot.callback_query_handler(func=lambda call: call.data.startswith('cpu_'))
def handle_cpu_choice(call):
    cpu_name = call.data.split('_')[1]
    bot.answer_callback_query(call.id)
    
    # Создаем кнопки для материнок
    markup = types.InlineKeyboardMarkup(row_width=1)
    for mb in COMPONENTS["motherboard"]:
        btn = types.InlineKeyboardButton(text=f"{mb['name']} ({mb['price']}₽)", callback_data=f"mb_{mb['name']}")
        markup.add(btn)
        
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Ты выбрал процессор: {cpu_name}\n\nТеперь выбери материнскую плату:",
        reply_markup=markup
    )

# Обработка нажатия на материнку (здесь мы потом добавим проверку)
@bot.callback_query_handler(func=lambda call: call.data.startswith('mb_'))
def handle_mb_choice(call):
    mb_name = call.data.split('_')[1]
    bot.answer_callback_query(call.id)
    
    # Временная заглушка (проверку совместимости добавим в следующий раз)
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Ты выбрал материнку: {mb_name}\n\n(Скоро здесь будет проверка на совместимость и сгорит ли ПК!)"
    )

print("Бот запускается на сервере...")
bot.infinity_polling()
