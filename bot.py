import telebot
from telebot import types
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# === БУДИЛЬНИК ДЛЯ UPTIMEROBOT ===
class FakeServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(b"Bot is alive!")
    def log_message(self, format, *args):
        pass

def run_fake_server():
    server = HTTPServer(('0.0.0.0', 8080), FakeServer)
    server.serve_forever()

threading.Thread(target=run_fake_server, daemon=True).start()
# ==================================

TOKEN = os.environ.get("BOT_TOKEN", "9240494719:AAGd4WjTNzFhtykI4qWsfo6syf51Tl2XXlI")
bot = telebot.TeleBot(TOKEN)

COMPONENTS = {
    "cpu": [
        {"name": "Intel Core i3-12100F", "price": 8000, "socket": "LGA1700", "tdp": 58},
        {"name": "AMD Ryzen 5 5600", "price": 12000, "socket": "AM4", "tdp": 65}
    ],
    "motherboard": [
        {"name": "MSI H610M (Intel)", "price": 6000, "socket": "LGA1700"},
        {"name": "Gigabyte B550M (AMD)", "price": 8000, "socket": "AM4"}
    ],
    "gpu": [
        {"name": "GTX 1650 (слабая)", "price": 15000, "tdp": 75},
        {"name": "RTX 3060 (мощная)", "price": 30000, "tdp": 170}
    ],
    "psu": [
        {"name": "БП 400W (слабый)", "price": 3000, "power": 400},
        {"name": "БП 650W (нормальный)", "price": 6000, "power": 650}
    ]
}

# Память игроков (добавили last_bonus)
players = {}

def get_player(user_id):
    if user_id not in players:
        players[user_id] = {
            "balance": 100000, # Стартовый баланс 100к
            "score": 0,
            "last_bonus": 0    # Время последнего бонуса (0 = никогда)
        }
    return players[user_id]

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🎮 Начать сборку ПК"))
    markup.add(types.KeyboardButton("🎁 Бонус"), types.KeyboardButton("🏆 Мой профиль"))
    markup.add(types.KeyboardButton("🥇 Топ игроков"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    player = get_player(message.chat.id)
    bot.send_message(
        message.chat.id, 
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Добро пожаловать в игру BuildYourPC! 🖥️\n"
        f"Твой стартовый капитал: {player['balance']} ₽\n"
        "Собирай ПК, зарабатывай очки и не сжигай деньги впустую! 💥\n\n"
        "Жми кнопку внизу, чтобы начать!", 
        reply_markup=get_main_keyboard()
    )

# === ОБРАБОТКА ЕЖЕДНЕВНОГО БОНУСА ===
@bot.message_handler(func=lambda message: message.text == "🎁 Бонус")
def daily_bonus(message):
    player = get_player(message.chat.id)
    current_time = time.time()
    cooldown = 24 * 60 * 60  # 24 часа в секундах

    time_passed = current_time - player['last_bonus']

    if time_passed >= cooldown:
        # Бонус доступен
        player['balance'] += 10000
        player['last_bonus'] = current_time
        bot.send_message(
            message.chat.id, 
            f"🎁 **Бонус получен!**\nТы получил +10 000 ₽.\n💰 Твой новый баланс: {player['balance']} ₽",
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    else:
        # Бонус еще не доступен, считаем сколько осталось
        remaining_seconds = cooldown - time_passed
        hours = int(remaining_seconds // 3600)
        minutes = int((remaining_seconds % 3600) // 60)
        bot.send_message(
            message.chat.id, 
            f"⏳ Ты уже забирал бонус!\nВозвращайся через: {hours} ч. {minutes} мин.",
            reply_markup=get_main_keyboard()
        )

@bot.message_handler(func=lambda message: message.text == "🏆 Мой профиль")
def profile(message):
    player = get_player(message.chat.id)
    bot.send_message(
        message.chat.id, 
        f"👤 Имя: {message.from_user.first_name}\n"
        f"💰 Баланс: {player['balance']} ₽\n"
        f"🏆 Очки: {player['score']}", 
        reply_markup=get_main_keyboard()
    )

@bot.message_handler(func=lambda message: message.text == "🥇 Топ игроков")
def top_players(message):
    if not players:
        bot.send_message(message.chat.id, "Пока никто не играл.")
        return
    top = sorted(players.items(), key=lambda x: x[1]['score'], reverse=True)[:5]
    text = "🥇 **Топ игроков:**\n\n"
    for i, (user_id, data) in enumerate(top, 1):
        text += f"{i}. Игрок {user_id}: {data['score']} очков\n"
    bot.send_message(message.chat.id, text, parse_mode='Markdown', reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "🎮 Начать сборку ПК")
def play(message):
    player = get_player(message.chat.id)
    if player['balance'] < 10000:
        bot.send_message(message.chat.id, "У тебя слишком мало денег для новой сборки! Забери бонус или зарабатывай очки.")
        return

    players[message.chat.id]['current_build'] = {"total_price": 0}
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for cpu in COMPONENTS["cpu"]:
        markup.add(types.InlineKeyboardButton(text=f"{cpu['name']} ({cpu['price']}₽)", callback_data=f"cpu_{cpu['name']}"))
    
    bot.send_message(
        message.chat.id, 
        f"💰 Твой баланс: {player['balance']} ₽\n\nШаг 1. Выбери процессор:", 
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('cpu_'))
def handle_cpu(call):
    cpu_name = call.data.split('_')[1]
    players[call.message.chat.id]['current_build']['cpu'] = cpu_name
    cpu_price = next(c['price'] for c in COMPONENTS["cpu"] if c['name'] == cpu_name)
    players[call.message.chat.id]['current_build']['total_price'] += cpu_price
    bot.answer_callback_query(call.id)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for mb in COMPONENTS["motherboard"]:
        markup.add(types.InlineKeyboardButton(text=f"{mb['name']} ({mb['price']}₽)", callback_data=f"mb_{mb['name']}"))
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"Процессор: {cpu_name}\n\nШаг 2. Выбери материнку:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('mb_'))
def handle_mb(call):
    mb_name = call.data.split('_')[1]
    players[call.message.chat.id]['current_build']['mb'] = mb_name
    mb_price = next(m['price'] for m in COMPONENTS["motherboard"] if m['name'] == mb_name)
    players[call.message.chat.id]['current_build']['total_price'] += mb_price
    bot.answer_callback_query(call.id)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for gpu in COMPONENTS["gpu"]:
        markup.add(types.InlineKeyboardButton(text=f"{gpu['name']} ({gpu['price']}₽)", callback_data=f"gpu_{gpu['name']}"))
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"Материнка: {mb_name}\n\nШаг 3. Выбери видеокарту:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('gpu_'))
def handle_gpu(call):
    gpu_name = call.data.split('_')[1]
    players[call.message.chat.id]['current_build']['gpu'] = gpu_name
    gpu_price = next(g['price'] for g in COMPONENTS["gpu"] if g['name'] == gpu_name)
    players[call.message.chat.id]['current_build']['total_price'] += gpu_price
    bot.answer_callback_query(call.id)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for psu in COMPONENTS["psu"]:
        markup.add(types.InlineKeyboardButton(text=f"{psu['name']} ({psu['price']}₽)", callback_data=f"psu_{psu['name']}"))
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"Видеокарта: {gpu_name}\n\nШаг 4. Выбери блок питания:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('psu_'))
def handle_psu(call):
    psu_name = call.data.split('_')[1]
    build = players[call.message.chat.id]['current_build']
    build['psu'] = psu_name
    psu_price = next(p['price'] for p in COMPONENTS["psu"] if p['name'] == psu_name)
    build['total_price'] += psu_price
    bot.answer_callback_query(call.id)
    
    player = get_player(call.message.chat.id)
    
    if build['total_price'] > player['balance']:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(text="🔄 Собрать заново", callback_data="restart_game"))
        bot.edit_message_text(
            chat_id=call.message.chat.id, 
            message_id=call.message.message_id, 
            text=f"❌ **Недостаточно средств!**\nСтоимость сборки: {build['total_price']}₽\nТвой баланс: {player['balance']}₽\n\nСборка отменена, деньги не списаны.", 
            parse_mode='Markdown', reply_markup=markup
        )
        return

    player['balance'] -= build['total_price']
    
    cpu_socket = next(c['socket'] for c in COMPONENTS["cpu"] if c['name'] == build['cpu'])
    mb_socket = next(m['socket'] for m in COMPONENTS["motherboard"] if m['name'] == build['mb'])
    cpu_tdp = next(c['tdp'] for c in COMPONENTS["cpu"] if c['name'] == build['cpu'])
    gpu_tdp = next(g['tdp'] for g in COMPONENTS["gpu"] if g['name'] == build['gpu'])
    psu_power = next(p['power'] for p in COMPONENTS["psu"] if p['name'] == build['psu'])

    if cpu_socket != mb_socket:
        result = f"💥 **ПК СГОРЕЛ!**\nСокет процессора ({cpu_socket}) не подходит к материнке ({mb_socket}).\nДеньги за детали списаны и сгорели!"
    elif (cpu_tdp + gpu_tdp) > psu_power:
        result = f"💥 **ПК СГОРЕЛ!**\nБлоку питания ({psu_power}W) не хватило мощности (нужно минимум {cpu_tdp + gpu_tdp + 100}W).\nДеньги за детали списаны и сгорели!"
    else:
        player['score'] += 10
        result = f"✅ **СБОРКА УСПЕШНА!**\nВсе детали совместимы. ПК работает!\nТы получаешь +10 очков.\nТвой счет: {player['score']}"

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text="🔄 Собрать заново", callback_data="restart_game"))

    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"Твоя сборка:\n🔹 Процессор: {build['cpu']}\n🔹 Материнка: {build['mb']}\n🔹 Видеокарта: {build['gpu']}\n🔹 БП: {build['psu']}\n\n💰 Стоимость: {build['total_price']}₽\n\n{result}\n\n💰 Твой новый баланс: {player['balance']} ₽",
        parse_mode='Markdown',
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data == "restart_game")
def restart_game(call):
    bot.answer_callback_query(call.id)
    play(call.message)

print("Бот запускается на сервере...")
bot.infinity_polling()
