import hashlib
import hmac
import json
from urllib.parse import parse_qsl
import os

import telebot
from telebot import types
from flask import Flask, request, send_file, jsonify, has_request_context

from db import (
    get_balance, add_balance, can_claim, set_claim_time,
    count_questions, add_question, get_random_question, get_question_by_id,
    save_attempt, get_stats
)

# ============ НАСТРОЙКИ ============
BOT_TOKEN = "9240003020:AAFwEiGO2tPo5-Spsa0_GnoS0F5iUnQ5CHo"

bot = telebot.TeleBot(BOT_TOKEN, threaded=False)
app = Flask(__name__)

# Render автоматически задаёт эту переменную окружения
BASE_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip('/') + "/"


# ============ БАЗОВЫЙ URL ============
def get_base_url():
    if BASE_URL:
        return BASE_URL
    if has_request_context():
        return request.url_root.rstrip('/') + '/'
    return "https://miniapp3.onrender.com/"


# ============ ДЕМО-ВОПРОСЫ ============
def seed_questions():
    if count_questions() > 0:
        return

    add_question("ЕГЭ", "Математика", "Найдите значение выражения: 2 + 3 * 4",
                 ["10", "14", "20", "24"], 1,
                 "Сначала умножение: 3 * 4 = 12, затем 2 + 12 = 14.")

    add_question("ЕГЭ", "Математика", "Решите уравнение: x + 5 = 12",
                 ["5", "7", "17", "12"], 1,
                 "x = 12 - 5 = 7.")

    add_question("ЕГЭ", "Математика", "Найдите производную функции f(x) = x^2",
                 ["2x", "x", "2", "x^2"], 0,
                 "Производная x^2 равна 2x.")

    add_question("ЕГЭ", "Русский язык", "В каком слове ударение падает на второй слог?",
                 ["звонит", "торты", "банты", "шарфы"], 0,
                 "Правильно: звони́т.")

    add_question("ЕГЭ", "Русский язык", "Укажите слово с приставкой ПРЕ-",
                 ["прекрасный", "приехать", "пришить", "присесть"], 0,
                 "«Прекрасный» — приставка ПРЕ-.")

    add_question("ОГЭ", "Математика", "Решите уравнение: 3x = 15",
                 ["3", "5", "12", "18"], 1,
                 "x = 15 / 3 = 5.")

    add_question("ОГЭ", "Математика", "Чему равна площадь квадрата со стороной 6 см?",
                 ["12 см²", "24 см²", "36 см²", "48 см²"], 2,
                 "S = a² = 6² = 36 см².")

    add_question("ОГЭ", "Русский язык", "В каком слове пишется НН?",
                 ["деревянный", "серебряный", "стекляный", "кожаный"], 0,
                 "Деревянный — исключение, пишется НН.")

    add_question("ОГЭ", "Русский язык", "Укажите слово с чередующейся гласной в корне",
                 ["растение", "вода", "лесной", "зима"], 0,
                 "Корень -раст-/-рос- чередующийся.")

    add_question("ВПР", "Математика", "Сколько будет 7 * 8?",
                 ["54", "56", "64", "48"], 1,
                 "7 * 8 = 56.")

    add_question("ВПР", "Математика", "Решите: 15 - 8 + 3",
                 ["8", "10", "12", "9"], 1,
                 "15 - 8 = 7, 7 + 3 = 10.")

    add_question("ВПР", "Русский язык", "Какая часть речи отвечает на вопросы «какой?», «какая?», «какое?»",
                 ["Существительное", "Прилагательное", "Глагол", "Наречие"], 1,
                 "Это имя прилагательное.")


seed_questions()


# ============ ПРОВЕРКА initData ============
def validate_init_data(init_data):
    if not init_data:
        return None
    data = dict(parse_qsl(init_data))
    hash_ = data.pop('hash', None)
    if not hash_:
        return None
    check_string = '\n'.join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    calc = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc, hash_):
        return None
    try:
        return json.loads(data['user'])['id']
    except Exception:
        return None


# ============ БОТ ============
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    bal = get_balance(uid)
    base = get_base_url()
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton(
            "🚀 Открыть Mini App (баланс)",
            web_app=types.WebAppInfo(url=base)
        ),
        types.InlineKeyboardButton(
            "📚 Тренажёр ЕГЭ/ОГЭ/ВПР",
            web_app=types.WebAppInfo(url=base + "exam")
        )
    )
    bot.send_message(uid, f"Ваш баланс: {bal}$\n\nВыберите действие:", reply_markup=markup)


@bot.message_handler(commands=['exam'])
def exam(message):
    base = get_base_url()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(
        "📚 Открыть тренажёр",
        web_app=types.WebAppInfo(url=base + "exam")
    ))
    bot.send_message(message.chat.id, "Нажмите кнопку:", reply_markup=markup)


@bot.message_handler(commands=['balance'])
def balance(message):
    bot.send_message(message.from_user.id, f"Ваш баланс: {get_balance(message.from_user.id)}$")


# ============ WEBHOOK ============
@app.route('/webhook/<token>', methods=['POST'])
def webhook(token):
    if token != BOT_TOKEN:
        return 'forbidden', 403
    update = types.Update.de_json(request.get_data().decode('utf-8'))
    bot.process_new_updates([update])
    return 'ok', 200


@app.route('/set_webhook')
def set_webhook():
    try:
        base = request.url_root.rstrip('/')
        url = f"{base}/webhook/{BOT_TOKEN}"
        bot.remove_webhook()
        res = bot.set_webhook(url=url)
        return f"Webhook set: {url} | result: {res}"
    except Exception as e:
        return f"ERROR: {e}", 500
    

# ============ СТРАНИЦЫ ============
@app.route('/')
def index():
    return send_file('index.html')


@app.route('/exam')
def exam_page():
    return send_file('exam.html')


# ============ API БАЛАНСА ============
@app.route('/api/me', methods=['POST'])
def api_me():
    uid = validate_init_data((request.json or {}).get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403
    return jsonify(balance=get_balance(uid), can_claim=can_claim(uid))


@app.route('/api/click', methods=['POST'])
def api_click():
    uid = validate_init_data((request.json or {}).get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403

    if not can_claim(uid):
        return jsonify(error='already_claimed', balance=get_balance(uid)), 400

    set_claim_time(uid)
    bal = add_balance(uid, 1000)
    try:
        bot.send_message(uid, f"💰 Вам начислено 1000$!\nВаш баланс: {bal}$")
    except Exception:
        pass
    return jsonify(balance=bal)


# ============ API ТРЕНАЖЁРА ============
@app.route('/api/exam/question')
def api_exam_question():
    exam_type = request.args.get('exam_type', 'ЕГЭ')
    subject = request.args.get('subject', 'Математика')
    q = get_random_question(exam_type, subject)
    if not q:
        return jsonify(error='no_questions'), 404
    return jsonify(id=q['id'], question_text=q['question_text'], options=q['options'])


@app.route('/api/exam/answer', methods=['POST'])
def api_exam_answer():
    data = request.json or {}
    uid = validate_init_data(data.get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403

    qid = data.get('question_id')
    answer = data.get('answer')
    q = get_question_by_id(qid)
    if not q:
        return jsonify(error='not_found'), 404

    is_correct = (answer == q['correct'])
    save_attempt(uid, qid, answer, is_correct)

    return jsonify(
        correct=is_correct,
        correct_index=q['correct'],
        explanation=q['explanation']
    )


@app.route('/api/exam/stats', methods=['POST'])
def api_exam_stats():
    uid = validate_init_data((request.json or {}).get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403
    return jsonify(get_stats(uid))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
