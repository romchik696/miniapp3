import os
import telebot
from telebot import types
from flask import Flask, request, send_file

BOT_TOKEN = "9098239870:AAHZWgs5MqpRw6ZJfilN1F3EFvuP5einF24"
WEBAPP_URL = os.environ.get("RENDER_EXTERNAL_URL", "https://ваш-сервис.onrender.com").rstrip('/') + "/"

bot = telebot.TeleBot(BOT_TOKEN, threaded=False)
app = Flask(__name__)


@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(
        "🐦 Играть в Flappy Bird",
        web_app=types.WebAppInfo(url=WEBAPP_URL + "games")
    ))
    bot.send_message(
        message.chat.id,
        "Привет! Нажми на кнопку, чтобы открыть игру 🎮",
        reply_markup=markup
    )


@app.route('/')
def index():
    return 'OK'


@app.route('/games')
def games():
    return send_file('games.html')


@app.route('/webhook/<token>', methods=['POST'])
def webhook(token):
    if token != BOT_TOKEN:
        return 'forbidden', 403
    update = types.Update.de_json(request.get_data().decode('utf-8'))
    bot.process_new_updates([update])
    return 'ok', 200


@app.route('/set_webhook')
def set_webhook():
    base = request.url_root.rstrip('/')
    url = f"{base}/webhook/{BOT_TOKEN}"
    bot.remove_webhook()
    res = bot.set_webhook(url=url)
    return f"Webhook set: {url} | result: {res}"


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
