"""
🤖 JARVIS — Telegram AI Ассистент
Тіл: Қазақша
"""

import logging
import os
import sys
import asyncio
from dotenv import load_dotenv

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

from calendar_service import CalendarService
from ai_service import AIService


# ─────────────────────────────────────────────────────────────
# ✅ ENV жүктеу
# ─────────────────────────────────────────────────────────────
load_dotenv()


# ─────────────────────────────────────────────────────────────
# ✅ UTF‑8 LOGGING
# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("jarvis.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# ✅ Сервистер
# ─────────────────────────────────────────────────────────────
calendar_service = CalendarService()
ai_service = AIService()


# ─────────────────────────────────────────────────────────────
# ✅ Текстер
# ─────────────────────────────────────────────────────────────
WELCOME_TEXT = """
🤖 *Сәлем! Мен — JARVIS*

Мен сіздің жеке AI-көмекшіңізмін.

📅 Google Calendar  
🧠 AI кеңес  
✅ Істерді жоспарлау  

*Пәрмендер:*
/today — Бүгін
/week — Апта
/ask — AI сұрақ
/plan — Жоспарлау
/summary — Анализ
/help — Көмек
"""

HELP_TEXT = """
📖 *JARVIS Пәрмендері:*

/today — Бүгінгі кесте
/week — Апталық кесте
/ask [сұрақ] — AI-ға сұрақ
/plan — Жоспарлау ұсынысы
/summary — Апта анализі
/help — Көмек
"""


# ─────────────────────────────────────────────────────────────
# ✅ Командалар
# ─────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("📅 Бүгін", callback_data="today"),
            InlineKeyboardButton("🗓️ Апта", callback_data="week"),
        ],
        [
            InlineKeyboardButton("🧠 AI кеңес", callback_data="ask_ai"),
            InlineKeyboardButton("✅ Жоспарлау", callback_data="plan"),
        ],
    ]

    await update.message.reply_text(
        WELCOME_TEXT,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_today(update)


async def week_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_week(update)


async def ask_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "💬 Сұрақ жазыңыз:\n`/ask Бүгін немен бастаймын?`",
            parse_mode="Markdown"
        )
        return

    question = " ".join(context.args)
    await ask_ai(update, question)


async def plan_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Кестені талдап жатырмын...")

    events = calendar_service.get_upcoming_events(days=7)
    calendar_text = format_events(events)

    prompt = f"""
Алдағы 7 күндегі кестем:
{calendar_text}

Маған жоспарлау ұсыныстары бер. Қазақша жаз.
"""

    response = await ai_service.ask(prompt)

    await update.message.reply_text(
        f"✅ *Ұсыныстар:*\n\n{response}",
        parse_mode="Markdown"
    )


async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📊 Апта анализі...")

    events = calendar_service.get_upcoming_events(days=7)
    calendar_text = format_events(events)

    prompt = f"""
Менің апталық кестем:
{calendar_text}

Қысқаша анализ жаса.
"""

    response = await ai_service.ask(prompt)

    await update.message.reply_text(
        f"📊 *Апта анализі:*\n\n{response}",
        parse_mode="Markdown"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_ai(update, update.message.text)


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "today":
        await send_today(update, from_callback=True)

    elif query.data == "week":
        await send_week(update, from_callback=True)

    elif query.data == "ask_ai":
        await query.message.reply_text("💬 Сұрағыңызды жазыңыз.")

    elif query.data == "plan":
        await plan_command(update, context)


# ─────────────────────────────────────────────────────────────
# ✅ Көмекші функциялар
# ─────────────────────────────────────────────────────────────

async def send_today(update, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    await msg.reply_text("⏳ Жүктелуде...")

    events = calendar_service.get_today_events()

    if not events:
        await msg.reply_text("📭 Бүгін жоспар жоқ.")
        return

    text = format_events(events)
    await msg.reply_text(f"📅 *Бүгін:*\n\n{text}", parse_mode="Markdown")


async def send_week(update, from_callback=False):
    msg = update.callback_query.message if from_callback else update.message
    await msg.reply_text("⏳ Жүктелуде...")

    events = calendar_service.get_upcoming_events(days=7)

    if not events:
        await msg.reply_text("📭 Аптада жоспар жоқ.")
        return

    text = format_events(events)
    await msg.reply_text(f"🗓️ *Апта:*\n\n{text}", parse_mode="Markdown")


async def ask_ai(update, question: str):
    events = calendar_service.get_upcoming_events(days=7)
    calendar_text = format_events(events)

    prompt = f"""
Сен JARVIS ассистентісің. Қазақша жауап бер.

Кесте:
{calendar_text}

Сұрақ:
{question}
"""

    response = await ai_service.ask(prompt)

    msg = update.message if update.message else update.callback_query.message
    await msg.reply_text(
        f"🤖 *JARVIS:*\n\n{response}",
        parse_mode="Markdown"
    )


def format_events(events):
    if not events:
        return "Іс-шара жоқ."

    lines = []
    for e in events:
        start = e.get("start", "")
        title = e.get("title", "Атаусыз")
        lines.append(f"• {start} — {title}")

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────
# ✅ ERROR HANDLER
# ─────────────────────────────────────────────────────────────

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error("Exception:", exc_info=context.error)


# ─────────────────────────────────────────────────────────────
# ✅ MAIN (PYTHON 3.14 SAFE VERSION)
# ─────────────────────────────────────────────────────────────

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("❌ TELEGRAM_BOT_TOKEN табылмады!")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("today", today_command))
    app.add_handler(CommandHandler("week", week_command))
    app.add_handler(CommandHandler("ask", ask_command))
    app.add_handler(CommandHandler("plan", plan_command))
    app.add_handler(CommandHandler("summary", summary_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.add_error_handler(error_handler)

    logger.info("🚀 JARVIS іске қосылды!")
    print("✅ JARVIS жұмыс істеп тұр...")

    # ✅ Python 3.14 үшін loop қолмен жасаймыз
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(app.run_polling())
    finally:
        loop.close()


if __name__ == "__main__":
    main()