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

TOKEN = os.environ.get("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

COMPONENTS = {
    "cpu": [
        {"name": "Intel Core i3-12100F", "price": 8000, "socket": "LGA1700", "tdp": 58},
        {"name": "Intel Core i5-12400F", "price": 15000, "socket": "LGA1700", "tdp": 65},
        {"name": "AMD Ryzen 5 5600", "price": 12000, "socket": "AM4", "tdp": 65},
        {"name": "AMD Ryzen 7 5800X", "price": 22000, "socket": "AM4", "tdp": 105}
    ],
    "motherboard": [
        {"name": "MSI H610M (LGA1700/DDR4)", "price": 6000, "socket": "LGA1700", "memory": "DDR4"},
        {"name": "Asus B660M (LGA1700/DDR4)", "price": 10000, "socket": "LGA1700", "memory": "DDR4"},
        {"name": "Gigabyte B550M (AM4/DDR4)", "price": 8000, "socket": "AM4", "memory": "DDR4"},
        {"name": "MSI X570 (AM4/DDR4)", "price": 14000, "socket": "AM4", "memory": "DDR4"}
    ],
    "ram": [
        {"name": "8GB DDR4 3200MHz", "price": 3000, "type": "DDR4"},
        {"name": "16GB DDR4 3200MHz", "price": 5000, "type": "DDR4"},
        {"name": "32GB DDR4 3600MHz", "price": 9000, "type": "DDR4"}
    ],
    "gpu": [
        {"name": "GTX 1650 (слабая)", "price": 15000, "tdp": 75, "length": 200, "res": "1080p"},
        {"name": "RTX 3060 (средняя)", "price": 30000, "tdp": 170, "length": 242, "res": "1440p"},
        {"name": "RTX 4070 (мощная)", "price": 60000, "tdp": 200, "length": 300, "res": "4K"}
    ],
    "psu": [
        {"name": "БП 400W (слабый)", "price": 3000, "power": 400},
        {"name": "БП 650W (нормальный)", "price": 6000, "power": 650},
        {"name": "БП 800W (мощный)", "price": 9000, "power": 800}
    ],
    "case": [
        {"name": "Мини-корпус (до 250мм)", "price": 4000, "max_gpu_length": 250},
        {"name": "Миди-корпус (до 320мм)", "price": 7000, "max_gpu_length": 320},
        {"name": "Full-Tower (до 400мм)", "price": 10000, "max_gpu_length": 400}
    ],
    "cooler": [
        {"name": "Башенный кулер (до 65W)", "price": 2000, "power": 65},
        {"name": "Средний кулер (до 100W)", "price": 4000, "power": 100},
        {"name": "СЖО (Водянка) (до 200W)", "price": 8000, "power": 200}
    ],
    "monitor": [
        {"name": "Монитор 1080p (60Hz)", "price": 8000, "res": "1080p"},
        {"name": "Монитор 1440p (144Hz)", "price": 15000, "res": "1440p"},
        {"name": "Монитор 4K (60Hz)", "price": 25000, "res": "4K"}
    ]
}

players = {}

def get_player(user_id):
    if user_id not in players:
        players[user_id] = {"balance": 150000, "score": 0, "last_bonus": 0, "premium_until": 0}
    return players[user_id]

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("🎮 Начать сборку ПК"))
    markup.add(types.KeyboardButton("🎁 Бонус"), types.KeyboardButton("🏆 Мой профиль"))
    markup.add(types.KeyboardButton("💎 Премиум"), types.KeyboardButton("🥇 Топ игроков"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    player = get_player(message.chat.id)
    bot.send_message(message.chat.id, f"Привет, {message.from_user.first_name}! 👋\nТвой стартовый капитал: {player['balance']} ₽\nСобирай ПК правильно!", reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "💎 Премиум")
def premium_info(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text="Купить Премиум (50 Stars)", pay=True))
    bot.send_message(
        message.chat.id, 
        "💎 **Премиум-подписка BuildYourPC**\n\n"
        "Что она дает:\n"
        "✅ Увеличенный бонус: **25 000 ₽** вместо 10 000 ₽\n"
        "✅ Скидка 10% на все комплектующие\n"
        "✅ +15 очков за успешную сборку (вместо 10)\n"
        "✅ Страховка: при сгорании ПК теряешь только 50% денег\n"
        "✅ Значок 👑 в профиле\n\n"
        "Цена: 50 Telegram Stars за 30 дней.",
        parse_mode='Markdown',
        reply_markup=markup
    )

@bot.pre_checkout_query_handler(func=lambda query: True)
def process_pre_checkout_query(pre_checkout_query: types.PreCheckoutQuery):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    player = get_player(message.chat.id)
    player['premium_until'] = time.time() + (30 * 24 * 60 * 60)
    bot.send_message(
        message.chat.id, 
        "🎉 **Оплата прошла успешно!**\nТы получил Премиум на 30 дней.\nНаслаждайся бонусами! 👑",
        parse_mode='Markdown'
    )

@bot.message_handler(func=lambda message: message.text == "🎁 Бонус")
def daily_bonus(message):
    player = get_player(message.chat.id)
    current_time = time.time()
    cooldown = 24 * 60 * 60
    time_passed = current_time - player['last_bonus']
    is_premium = current_time < player['premium_until']

    if time_passed >= cooldown:
        bonus_amount = 25000 if is_premium else 10000
        player['balance'] += bonus_amount
        player['last_bonus'] = current_time
        bot.send_message(message.chat.id, f"🎁 Бонус получен! +{bonus_amount} ₽.\n💰 Баланс: {player['balance']} ₽", reply_markup=get_main_keyboard())
    else:
        remaining_seconds = cooldown - time_passed
        hours = int(remaining_seconds // 3600)
        minutes = int((remaining_seconds % 3600) // 60)
        bot.send_message(message.chat.id, f"⏳ Жди еще: {hours} ч. {minutes} мин.", reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "🏆 Мой профиль")
def profile(message):
    player = get_player(message.chat.id)
    is_premium = time.time() < player['premium_until']
    status = "👑 Премиум" if is_premium else "👤 Обычный"
    
    bot.send_message(
        message.chat.id, 
        f"👤 Имя: {message.from_user.first_name}\n"
        f"Статус: {status}\n"
        f"💰 Баланс: {player['balance']} ₽\n"
        f"🏆 Очки: {player['score']}", 
        reply_markup=get_main_keyboard()
    )

# === СБОРКА С УЧЕТОМ ПРЕМИУМА ===
@bot.message_handler(func=lambda message: message.text == "🎮 Начать сборку ПК")
def play(message):
    player = get_player(message.chat.id)
    if player['balance'] < 20000:
        bot.send_message(message.chat.id, "Мало денег! Забери бонус.")
        return
    players[message.chat.id]['current_build'] = {"total_price": 0}
    markup = types.InlineKeyboardMarkup(row_width=1)
    for cpu in COMPONENTS["cpu"]:
        markup.add(types.InlineKeyboardButton(text=f"{cpu['name']} ({cpu['price']}₽)", callback_data=f"cpu_{cpu['name']}"))
    bot.send_message(message.chat.id, f"💰 Баланс: {player['balance']} ₽\n\nШаг 1. Процессор:", reply_markup=markup)

def next_step(call, step_name, next_key, next_title):
    item_name = call.data.split('_')[1]
    build = players[call.message.chat.id]['current_build']
    build[step_name] = item_name
    build['total_price'] += next(x['price'] for x in COMPONENTS[step_name] if x['name'] == item_name)
    bot.answer_callback_query(call.id)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    for item in COMPONENTS[next_key]:
        markup.add(types.InlineKeyboardButton(text=f"{item['name']} ({item['price']}₽)", callback_data=f"{next_key}_{item['name']}"))
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"Выбрано: {item_name}\n\n{next_title}:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('cpu_'))
def h_cpu(call): next_step(call, "cpu", "motherboard", "Шаг 2. Материнка")

@bot.callback_query_handler(func=lambda call: call.data.startswith('motherboard_'))
def h_mb(call): next_step(call, "motherboard", "ram", "Шаг 3. ОЗУ")

@bot.callback_query_handler(func=lambda call: call.data.startswith('ram_'))
def h_ram(call): next_step(call, "ram", "gpu", "Шаг 4. Видеокарта")

@bot.callback_query_handler(func=lambda call: call.data.startswith('gpu_'))
def h_gpu(call): next_step(call, "gpu", "psu", "Шаг 5. Блок питания")

@bot.callback_query_handler(func=lambda call: call.data.startswith('psu_'))
def h_psu(call): next_step(call, "psu", "case", "Шаг 6. Корпус")

@bot.callback_query_handler(func=lambda call: call.data.startswith('case_'))
def h_case(call): next_step(call, "case", "cooler", "Шаг 7. Охлаждение")

@bot.callback_query_handler(func=lambda call: call.data.startswith('cooler_'))
def h_cooler(call): next_step(call, "cooler", "monitor", "Шаг 8. Монитор")

@bot.callback_query_handler(func=lambda call: call.data.startswith('monitor_'))
def h_monitor(call):
    item_name = call.data.split('_')[1]
    build = players[call.message.chat.id]['current_build']
    build['monitor'] = item_name
    build['total_price'] += next(m['price'] for m in COMPONENTS["monitor"] if m['name'] == item_name)
    bot.answer_callback_query(call.id)
    
    player = get_player(call.message.chat.id)
    is_premium = time.time() < player['premium_until']
    
    # Скидка 10% для премиумов
    final_price = build['total_price']
    if is_premium:
        final_price = int(final_price * 0.9) # Скидка 10%
        
    if final_price > player['balance']:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(text="🔄 Собрать заново", callback_data="restart_game"))
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=f"❌ **Недостаточно средств!**\nСтоимость: {final_price}₽\nБаланс: {player['balance']}₽", parse_mode='Markdown', reply_markup=markup)
        return

    player['balance'] -= final_price
    
    cpu = next(c for c in COMPONENTS["cpu"] if c['name'] == build['cpu'])
    mb = next(m for m in COMPONENTS["motherboard"] if m['name'] == build['mb'])
    ram = next(r for r in COMPONENTS["ram"] if r['name'] == build['ram'])
    gpu = next(g for g in COMPONENTS["gpu"] if g['name'] == build['gpu'])
    psu = next(p for p in COMPONENTS["psu"] if p['name'] == build['psu'])
    case = next(c for c in COMPONENTS["case"] if c['name'] == build['case'])
    cooler = next(c for c in COMPONENTS["cooler"] if c['name'] == build['cooler'])
    monitor = next(m for m in COMPONENTS["monitor"] if m['name'] == build['monitor'])

    errors = []
    if cpu['socket'] != mb['socket']: errors.append("• Сокет проца не тот.")
    if ram['type'] != mb['memory']: errors.append("• Память не подходит.")
    if (cpu['tdp'] + gpu['tdp']) > psu['power']: errors.append("• БП слабый.")
    if gpu['length'] > case['max_gpu_length']: errors.append("• Видюха не влезет.")
    if cpu['tdp'] > cooler['power']: errors.append("• Кулер слабый.")

    if errors:
        # Страховка для премиума (теряет только 50%)
        if is_premium:
            refund = int(final_price * 0.5)
            player['balance'] += refund
            result = f"💥 **ПК СГОРЕЛ!**\n" + "\n".join(errors) + f"\n\n👑 **Страховка Премиум:** тебе вернули 50% ({refund} ₽)."
        else:
            result = f"💥 **ПК СГОРЕЛ!**\n" + "\n".join(errors) + "\n\nДеньги сгорели!"
    else:
        reward = int(final_price * 0.15)
        if gpu['res'] == monitor['res']:
            reward += 5000
            result = f"✅ **СБОРКА УСПЕШНА!**\nМонитор подходит (+5000₽).\n"
        else:
            result = f"✅ **СБОРКА УСПЕШНА!**\n"
            
        player['balance'] += reward
        points = 15 if is_premium else 10
        player['score'] += points
        result += f"🏆 +{points} очков.\n💵 Премия: +{reward} ₽"

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(text="🔄 Собрать заново", callback_data="restart_game"))
    bot.edit_message_text(
        chat_id=call.message.chat.id, 
        message_id=call.message.message_id, 
        text=f"**Сборка:**\n🔹 {build['cpu']}\n🔹 {build['mb']}\n🔹 {build['gpu']}\n\n💰 Стоимость: {final_price}₽\n\n{result}\n\n💰 Баланс: {player['balance']} ₽",
        parse_mode='Markdown', 
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data == "restart_game")
def restart_game(call):
    bot.answer_callback_query(call.id)
    play(call.message)

print("Бот запускается...")
bot.infinity_polling()
