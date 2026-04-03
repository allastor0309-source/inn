import os
import logging
from datetime import date, timedelta
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DATE = date(1899, 12, 31)

def decode_inn(inn: str) -> dict | None:
    inn = inn.strip()
    if not inn.isdigit() or len(inn) != 10:
        return None

    # Контрольна цифра
    digits = [int(c) for c in inn]
    weights = [-1, 5, 7, 9, 4, 6, 10, 5, 7]
    checksum = sum(w * d for w, d in zip(weights, digits[:9]))
    control = checksum % 11 % 10
    if control != digits[9]:
        return None

    days = int(inn[:5])
    birth_date = BASE_DATE + timedelta(days=days)

    serial = int(inn[5:9])
    gender = "Чоловіча" if digits[8] % 2 == 1 else "Жіноча"

    return {
        "birth_date": birth_date.strftime("%d.%m.%Y"),
        "gender": gender,
        "serial": serial,
    }

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Надішліть ІПН (10 цифр) — отримаєте розшифровку:\n"
        "📅 Дата народження\n"
        "⚧ Стать\n"
        "🔢 Порядковий номер реєстрації"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    result = decode_inn(text)

    if result is None:
        await update.message.reply_text(
            "❌ Невірний ІПН. Переконайтесь що:\n"
            "• рівно 10 цифр\n"
            "• контрольна цифра коректна"
        )
        return

    await update.message.reply_text(
        f"✅ Розшифровка ІПН `{text}`\n\n"
        f"📅 Дата народження: *{result['birth_date']}*\n"
        f"⚧ Стать: *{result['gender']}*\n"
        f"🔢 Порядковий №: *{result['serial']}*",
        parse_mode="Markdown"
    )

def main():
    token = os.environ["TELEGRAM_TOKEN"]
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
