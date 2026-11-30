import telebot
from telebot import types
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# Токен берем из настроек
TOKEN = os.environ.get("BOT_TOKEN", "9240494719:AAGd4WjTNzFhtykI4qWsfo6syf51Tl2XXlI")

bot = telebot.TeleBot(TOKEN)

# Фейковый сервер для Render
def run_fake_server():
    server = HTTPServer(('0.0.0.0', 8080), BaseHTTPRequestHandler)
    server.serve_forever()

threading.Thread(target=run_fake_server, daemon=True).start()

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("🎮 Начать сборку ПК")
    markup.add(btn1)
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
    bot.send_message(
        message.chat.id,
        "Отлично! Выбирай бюджет своей сборки:\n"
        "1️⃣ Эконом (50 000 ₽)\n"
        "2️⃣ Средний (100 000 ₽)\n"
        "3️⃣ Богач (200 000 ₽)\n\n"
        "(Пока это тест, дальше будет выбор комплектующих)"
    )

print("Бот запускается на сервере...")
bot.infinity_polling()
