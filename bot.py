import random
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

cat_list = ["Nice cat", "Fine cat", "Good cat", "Rare cat", "Legendary cat",
            "Baby cat", "Wild cat", "Spinning cat", "Larry", "Chipi Chapa cat",
            "Corrupted cat", "Reverse cat", "Epic cat", "8 bit cat", "Rick Roll cat"]

probability = [15, 20, 8, 3, 5, 7, 5, 7, 1, 2, 5, 4, 4, 7, 7]

caught_cats = {}
active_cats = {}
known_chats = set()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    known_chats.add(chat_id)

    await update.message.reply_text("Bot ready 😎 Cats will spawn soon...")


async def catch_cat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    text = update.message.text.lower()

    if chat_id in active_cats and text == "cat":
        cat_name = active_cats.pop(chat_id)

        if user_id not in caught_cats:
            caught_cats[user_id] = {}

        caught_cats[user_id][cat_name] = caught_cats[user_id].get(cat_name, 0) + 1

        await update.message.reply_text(
            f"You caught {cat_name}! You now have {caught_cats[user_id][cat_name]} 😎"
        )


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    known_chats.add(update.effective_chat.id)

    await catch_cat(update, context)


async def spawn_job(context: ContextTypes.DEFAULT_TYPE):
    app = context.application

    for chat_id in known_chats:
        if chat_id not in active_cats:
            choice = random.choices(cat_list, weights=probability, k=1)[0]
            active_cats[chat_id] = choice
            await app.bot.send_message(
                chat_id,
                f"{choice} has appeared! Type 'cat' to catch it 🐱"
            )
        # 🔥 schedule NEXT spawn at random time
    next_time = random.randint(30, 300)  # 30 sec to 3 min
    context.job_queue.run_once(spawn_job, when=next_time)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"⚠️ Error: {context.error}")


if __name__ == "__main__":
    app = ApplicationBuilder().token("7961782511:AAGHFHKJtv87NEnaYs2_OdKSHyvdIsswxvw").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    app.add_error_handler(error_handler)

    # ✅ THIS is how you run the loop properly
    app.job_queue.run_once(spawn_job, when=10)

    print("Bot is running...")
    app.run_polling()