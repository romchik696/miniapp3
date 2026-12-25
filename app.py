import os
import threading
from pathlib import Path

import telebot
from flask import Flask, send_from_directory, jsonify
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

# ============================================================
# CONFIG
# ============================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9098239870:AAHZWgs5MqpRw6ZJfilN1F3EFvuP5einF24")
# Укажи публичный HTTPS URL, по которому доступен этот Flask-сервер.
# Например: https://example.com/games
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://ТВОЙ-ДОМЕН.ru/games")
PORT = int(os.getenv("PORT", "5000"))

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "games.html"

if BOT_TOKEN == "ВСТАВЬ_СЮДА_ТОКЕН_БОТА":
    raise RuntimeError(
        "Не задан BOT_TOKEN. Вставь токен в app.py "
        "или задай переменную окружения BOT_TOKEN."
    )

if not WEBAPP_URL.startswith("https://"):
    raise RuntimeError("WEBAPP_URL должен начинаться с https://")

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)


@app.get("/")
def index():
    return (
        "<h2>Flappy Bird Mini App</h2>"
        '<p><a href="/games">Открыть игру</a></p>'
    )


@app.get("/games")
def games():
    if not HTML_FILE.is_file():
        return "Файл games.html не найден рядом с app.py", 404
    return send_from_directory(BASE_DIR, "games.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


def game_keyboard():
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton(
            text="🐤 Играть в Flappy Bird",
            web_app=WebAppInfo(url=WEBAPP_URL),
        )
    )
    return keyboard


@bot.message_handler(commands=["start", "game"])
def send_game(message):
    bot.send_message(
        message.chat.id,
        "🐤 Flappy Bird\n\n"
        "Пролетай между трубами, не сталкивайся с ними "
        "и постарайся побить свой рекорд!",
        reply_markup=game_keyboard(),
    )


@bot.message_handler(func=lambda message: True)
def fallback(message):
    bot.send_message(
        message.chat.id,
        "Чтобы открыть игру, нажми /start или /game.",
        reply_markup=game_keyboard(),
    )


def run_web():
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)


if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    print(f"Flask запущен на порту {PORT}")
    print("Telegram-бот запущен")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
