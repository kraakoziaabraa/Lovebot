import json
import os
import logging
from datetime import datetime, date, time as dt_time, timedelta
from dateutil.parser import parse as parse_date
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import pytz
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ========== ЛОГИРОВАНИЕ ==========
logging.basicConfig(level=logging.ERROR)

# ========== КОНФИГУРАЦИЯ ==========
TOKEN = "8772387153:AAFmIm43qHVsFALa3IRyOK8QnOHhr1A4r_E"          # <--- ОБЯЗАТЕЛЬНО
ADMIN_ID = 988555560                      # Ваш user_id
LOVER_ID = 6412022175                    # ID второй половинки (или проверочного)
GROUP_ID = -5253844263                    # ID беседы (группы)
DATA_FILE = "love_data.json"
MY_TIMEZONE = pytz.timezone('Europe/Moscow')  # Ваш часовой пояс

# ========== ФУНКЦИИ ДЛЯ РАБОТЫ С ДАННЫМИ ==========
def load_data():
    if not os.path.exists(DATA_FILE):
        default_data = {
            "admin_id": ADMIN_ID,
            "lover_id": LOVER_ID,
            "group_id": GROUP_ID,
            "relationship_start": "2020-09-30",   # Ваша дата
            "distance": {"active": False, "start_date": None},
            "daily_compliments": [
                "Я тебя очень сильно люблю",
                "Ты делаешь мой мир ярче",
                "Ты — моя самая любимая мысль",
                "Спасибо, что ты есть",
                "Ты — лучшее, что со мной случалось",
                "Ты — самый важный человек в моей жизни",
                "Каждый день я выбираю тебя",
                "С тобой я чувствую себя дома",
                "Твоя любовь делает меня лучше",
                "Я так благодарна тебе за твою нежность",
                "С тобой я ничего не боюсь",
                "С каждым днём я люблю тебя сильнее",
                "Ты — моя первая и последняя мысль за день",
                "Я бесконечно тебя люблю",
                "Ты — моя сбывшаяся мечта",
                "Я люблю тебя такой, какая ты есть",
                "С тобой я хочу быть лучше каждый день",
                "Ты — мой самый родной человек",
                "С тобой я забываю о времени",
                "С тобой я стала счастливее просто потому, что ты есть",
                "Ты — моя любимая нежность по утрам",
                "С тобой я улыбаюсь даже без причины",
                "Я люблю тебя даже за то, как ты дышишь",
                "Твои руки — моя опора",
                "Я люблю тебя вечно, это не заканчивается"
            ],
            "reminders": [],
            "thoughts": {
                "admin": 0,
                "lover": 0,
                "last_reset_date": date.today().isoformat()
            },
            "last_compliment_index": 0
        }
        save_data(default_data)
        return default_data
    else:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def days_between(date1_str, date2_str):
    d1 = datetime.strptime(date1_str, "%Y-%m-%d").date()
    d2 = datetime.strptime(date2_str, "%Y-%m-%d").date()
    return abs((d2 - d1).days)

def get_days_string(data):
    rel_start = data["relationship_start"]
    today_str = date.today().isoformat()
    days_together = days_between(rel_start, today_str)
    if data["distance"]["active"] and data["distance"]["start_date"]:
        days_apart = days_between(data["distance"]["start_date"], today_str)
        return f"{days_together}.{days_apart}"
    else:
        return str(days_together)

# ========== ОБРАБОТЧИКИ КОМАНД ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот любви.\n\n"
        "Команды:\n"
        "/think — отметить мысль о тебе (кнопка)\n" 
        "/get_ids — Узнать свой ID"
    )

async def think(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("💭 Подумала о Котёночке", callback_data="think")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Нажми кнопку, когда думаешь о Котёночке 💕", reply_markup=reply_markup)

async def think_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = load_data()
    if user_id == data["admin_id"]:
        data["thoughts"]["admin"] += 1
        save_data(data)
        thought_count = data["thoughts"]["admin"]
    elif user_id == data["lover_id"]:
        data["thoughts"]["lover"] += 1
        save_data(data)
        thought_count = data["thoughts"]["lover"]
    else:
        if query.message.text != "Извините, я бот для личного использования.":
            await query.edit_message_text("Извините, я бот для личного использования.")
        return
    new_text = f"💕 Всего мыслей о Котёночке сегодня: {thought_count}"
    if query.message.text != new_text:
        await query.edit_message_text(text=new_text, reply_markup=query.message.reply_markup)

async def start_distance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.args:
        await update.message.reply_text("Формат: /start_distance 2025-05-20")
        return
    date_str = context.args[0]
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        await update.message.reply_text("Неверный формат даты. Используйте ГГГГ-ММ-ДД")
        return
    data = load_data()
    data["distance"]["active"] = True
    data["distance"]["start_date"] = date_str
    save_data(data)
    await update.message.reply_text(f"✅ Разлука включена. Дата начала: {date_str}")

async def end_distance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    data = load_data()
    data["distance"]["active"] = False
    data["distance"]["start_date"] = None
    save_data(data)
    await update.message.reply_text("✅ Разлука выключена.")

async def reset_thoughts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    data = load_data()
    data["thoughts"]["admin"] = 0
    data["thoughts"]["lover"] = 0
    data["thoughts"]["last_reset_date"] = (date.today() - timedelta(days=1)).isoformat()
    save_data(data)
    await update.message.reply_text("✅ Счётчики мыслей обнулены и сброшена дата последнего отчёта.")

# ========== ЕЖЕДНЕВНЫЕ ЗАДАЧИ ==========
async def morning_job(context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    days_str = get_days_string(data)
    compliment = random.choice(data["daily_compliments"])
    full_text = f"{days_str}. {compliment}"
    try:
        await context.bot.send_message(chat_id=data["group_id"], text=full_text)
    except Exception as e:
        logging.error(f"Ошибка утренней рассылки: {e}")

async def evening_job(context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    today = date.today().isoformat()
    if data["thoughts"]["last_reset_date"] == today:
        return
    admin_count = data["thoughts"]["admin"]
    lover_count = data["thoughts"]["lover"]
    report_text = f"💕 Мысли за сегодня:\nВарежка думала о своей любви: {admin_count} раз\nТанчик думала о своей любви: {lover_count} раз"
    try:
        await context.bot.send_message(chat_id=data["group_id"], text=report_text)
    except Exception as e:
        logging.error(f"Ошибка вечернего отчёта: {e}")
    data["thoughts"]["admin"] = 0
    data["thoughts"]["lover"] = 0
    data["thoughts"]["last_reset_date"] = today
    save_data(data)

async def get_ids(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    if chat_id == user_id:  # личный диалог
        await update.message.reply_text(f"Твой user_id: {user_id}")

# ========== ЗАПУСК ==========
def main():
    app = Application.builder().token(TOKEN).build()
    
    # Обработчики команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("think", think))
    app.add_handler(CommandHandler("start_distance", start_distance))
    app.add_handler(CommandHandler("end_distance", end_distance))
    app.add_handler(CommandHandler("reset_thoughts", reset_thoughts))
    app.add_handler(CallbackQueryHandler(think_callback, pattern="^think$"))
    app.add_handler(CommandHandler("get_ids", get_ids))
    
    # Настройка ежедневных задач через JobQueue (с поддержкой часового пояса)
    job_queue = app.job_queue
    if job_queue:
        job_queue.run_daily(morning_job, time=dt_time(hour=7, minute=00, tzinfo=MY_TIMEZONE))
        job_queue.run_daily(evening_job, time=dt_time(hour=21, minute=59, tzinfo=MY_TIMEZONE))
        print("✅ Задачи запланированы на 7:00 и 23:59 по вашему часовому поясу.")
    
    print("Бот запущен.")
    app.run_polling()

if __name__ == "__main__":
    main()