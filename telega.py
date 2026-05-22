# 1. Импорты
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# 2. Обработчик команды /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот для получения ID.\n"
        "В личке используй /get_ids\n"
        "В группе используй /get_chat_id"
    )

# 3. Обработчик команды /get_ids (только личка)
async def get_ids(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    if chat_id == user_id:  # личный диалог
        await update.message.reply_text(f"Твой user_id: {user_id}\nChat_id этого чата: {chat_id}")
    else:
        await update.message.reply_text("Эта команда работает только в личном диалоге.")

# 4. Обработчик команды /get_chat_id (только группа)
async def get_chat_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id < 0:  # группа
        await update.message.reply_text(f"Chat_id этой беседы: {chat_id}")
    else:
        await update.message.reply_text("Эта команда работает только в группе.")

# 5. Основная функция запуска
def main():
    # Токен - замените на ваш
    TOKEN = "8772387153:AAFmIm43qHVsFALa3IRyOK8QnOHhr1A4r_E"
    
    # Создаём приложение
    app = Application.builder().token(TOKEN).build()
    
    # Регистрируем обработчики команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("get_ids", get_ids))
    app.add_handler(CommandHandler("get_chat_id", get_chat_id))
    
    # Запускаем бота
    print("Бот запущен. Нажми Ctrl+C для остановки.")
    app.run_polling()

if __name__ == "__main__":
    main()