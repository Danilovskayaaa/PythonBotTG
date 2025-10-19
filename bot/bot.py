import os
import telebot
import psycopg2
from telebot import types

TOKEN = os.getenv("TELEGRAM_TOKEN")
DB_HOST = os.getenv("DB_HOST", "host.docker.internal")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "Samoletik")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

bot = telebot.TeleBot(TOKEN)

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

def init_db():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS test_orders (
                id SERIAL PRIMARY KEY,
                product_name VARCHAR(100),
                quantity INT,
                total NUMERIC(10, 2)
            );
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("Ошибка инициализации БД:", e)


@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(
        types.KeyboardButton("Показать заказы"),
        types.KeyboardButton("Добавить заказ"),
        types.KeyboardButton("Удалить заказ"),
        types.KeyboardButton("ℹПомощь")
    )
    bot.send_message(message.chat.id, "Привет! Я бот для управления заказами.", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "Показать заказы")
def show_orders(message):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, product_name, quantity, total FROM test_orders ORDER BY id;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if not rows:
            bot.send_message(message.chat.id, "База пуста")
            return
        text = "*Список заказов:*\n\n"
        for r in rows:
            text += f"#{r[0]} — {r[1]}: {r[2]} шт. — {r[3]} руб.\n"
        bot.send_message(message.chat.id, text, parse_mode='Markdown')
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка: {e}")

@bot.message_handler(func=lambda m: m.text == "➕ Добавить заказ")
def add_order_start(message):
    msg = bot.send_message(message.chat.id, "Введите заказ в формате:\n`Название, количество, сумма`", parse_mode='Markdown')
    bot.register_next_step_handler(msg, add_order_finish)

def add_order_finish(message):
    try:
        name, qty, total = [x.strip() for x in message.text.split(',')]
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO test_orders (product_name, quantity, total) VALUES (%s, %s, %s);",
            (name, int(qty), float(total))
        )
        conn.commit()
        cur.close()
        conn.close()
        bot.send_message(message.chat.id, f"Заказ `{name}` добавлен.", parse_mode='Markdown')
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка добавления: {e}")

@bot.message_handler(func=lambda m: m.text == "Удалить заказ")
def delete_order(message):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, product_name FROM test_orders ORDER BY id;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if not rows:
            bot.send_message(message.chat.id, "Нет заказов для удаления.")
            return
        markup = types.InlineKeyboardMarkup()
        for r in rows:
            markup.add(types.InlineKeyboardButton(f"Удалить {r[1]} (#{r[0]})", callback_data=f"delete_{r[0]}"))
        bot.send_message(message.chat.id, "Выберите заказ для удаления:", reply_markup=markup)
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка: {e}")

@bot.callback_query_handler(func=lambda call: call.data.startswith("delete_"))
def confirm_delete(call):
    order_id = int(call.data.split("_")[1])
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM test_orders WHERE id = %s;", (order_id,))
    conn.commit()
    cur.close()
    conn.close()
    bot.answer_callback_query(call.id, "Удалено")
    bot.edit_message_text("Заказ удалён.", call.message.chat.id, call.message.message_id)

@bot.message_handler(func=lambda m: True)
def handle_help_and_buttons(message):
    if message.text == "ℹПомощь" or message.text == "/help":
        bot.send_message(
            message.chat.id,
            "*Команды:*\n"
            "/start — Главное меню\n"
            "/status — Проверка состояния\n"
            "/help — Помощь\n"
            "Показать заказы — вывести все заказы\n"
            "Добавить заказ — добавить новый заказ\n"
            "Удалить заказ — удалить существующий заказ",
            parse_mode='Markdown'
        )

    elif message.text == "Показать заказы":
        show_orders(message)
    elif message.text == "Добавить заказ":
        add_order_start(message)
    elif message.text == "Удалить заказ":
        delete_order(message)


@bot.message_handler(commands=['status'])
def status_cmd(message):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM test_orders;")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        bot.send_message(message.chat.id, f"БД работает.\nВсего заказов: {count}")
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка: {e}")

if __name__ == "__main__":
    init_db()
    print("Бот запущен...")
    bot.polling(none_stop=True)
