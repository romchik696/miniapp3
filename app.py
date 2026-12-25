import hashlib
import hmac
import json
import os
import random
from urllib.parse import parse_qsl

import telebot
from telebot import types
from flask import Flask, request, send_file, jsonify

from generators import GENERATORS
from task_info import TASK_INFO
from db import (
    get_balance, add_balance, can_claim, set_claim_time,
    count_questions, add_question, get_random_question, get_question_by_id,
    save_attempt, get_stats, get_task_numbers, add_generated_question,
    get_coins, add_coins, spend_coins, can_daily_bonus, set_daily_bonus
)

# ============ НАСТРОЙКИ ============
BOT_TOKEN = "9098239870:AAHZWgs5MqpRw6ZJfilN1F3EFvuP5einF24"

bot = telebot.TeleBot(BOT_TOKEN, threaded=False)
app = Flask(__name__)

BASE_URL = "https://miniapp3.onrender.com/"


def get_base_url():
    return BASE_URL


def seed_questions():
    if count_questions() > 0:
        return

    add_question("ОГЭ", "Русский язык", 1,
                 "В каком слове ударение падает на второй слог?",
                 ["звонит", "торты", "банты", "шарфы"], 0,
                 "Правильно: звони́т.", source="demo")
    add_question("ОГЭ", "Русский язык", 2,
                 "В каком слове пишется НН?",
                 ["деревянный", "серебряный", "стекляный", "кожаный"], 0,
                 "Деревянный — исключение, пишется НН.", source="demo")
    add_question("ЕГЭ", "Русский язык", 1,
                 "В каком слове ударение падает на второй слог?",
                 ["звонит", "торты", "банты", "шарфы"], 0,
                 "Правильно: звони́т.", source="demo")
    add_question("ЕГЭ", "Русский язык", 2,
                 "Укажите слово с приставкой ПРЕ-",
                 ["прекрасный", "приехать", "пришить", "присесть"], 0,
                 "«Прекрасный» — приставка ПРЕ- в значении «очень».", source="demo")


seed_questions()


def validate_init_data(init_data):
    if not init_data:
        return None

    token = BOT_TOKEN.strip()

    for drop_signature in (True, False):
        data = dict(parse_qsl(init_data, keep_blank_values=True))
        hash_ = data.pop('hash', None)
        if not hash_:
            continue

        if drop_signature:
            check_data = {k: v for k, v in data.items() if k != 'signature'}
        else:
            check_data = data

        check_string = '\n'.join(f"{k}={v}" for k, v in sorted(check_data.items()))
        secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
        calc = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()

        if hmac.compare_digest(calc, hash_):
            try:
                return json.loads(data['user'])['id']
            except Exception:
                return None

    return None


# ============ БОТ ============
@bot.message_handler(commands=['start'])
def start(message):
    uid = message.from_user.id
    bal = get_balance(uid)
    base = get_base_url()
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🚀 Открыть Mini App (баланс)",
                                   web_app=types.WebAppInfo(url=base)),
        types.InlineKeyboardButton("📚 Тренажёр ЕГЭ/ОГЭ/ВПР",
                                   web_app=types.WebAppInfo(url=base + "exam")),
        types.InlineKeyboardButton("♟ Шахматы (2D)",
                                   web_app=types.WebAppInfo(url=base + "chess")),
        types.InlineKeyboardButton("🐦 Flappy Bird",
                                   web_app=types.WebAppInfo(url=base + "games"))
    )
    bot.send_message(uid, f"Ваш баланс: {bal}$\n\nВыберите действие:", reply_markup=markup)


@bot.message_handler(commands=['exam'])
def exam(message):
    base = get_base_url()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("📚 Открыть тренажёр",
                                          web_app=types.WebAppInfo(url=base + "exam")))
    bot.send_message(message.chat.id, "Нажмите кнопку:", reply_markup=markup)


@bot.message_handler(commands=['chess'])
def chess_game(message):
    base = get_base_url()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("♟ Шахматы (2D)",
                                          web_app=types.WebAppInfo(url=base + "chess")))
    bot.send_message(message.chat.id, "Нажмите кнопку, чтобы открыть шахматы:", reply_markup=markup)


@bot.message_handler(commands=['flappy'])
def flappy_game(message):
    base = get_base_url()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🐦 Flappy Bird",
                                          web_app=types.WebAppInfo(url=base + "games")))
    bot.send_message(message.chat.id, "Нажмите кнопку, чтобы открыть Flappy Bird:", reply_markup=markup)


@bot.message_handler(commands=['games'])
def games_hub(message):
    base = get_base_url()
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🐦 Flappy Bird",
                                          web_app=types.WebAppInfo(url=base + "games")))
    bot.send_message(message.chat.id, "Нажмите кнопку, чтобы открыть игру:", reply_markup=markup)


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


@app.route('/chess')
def chess_page():
    return send_file('chess.html')


@app.route('/games')
def games_page():
    return send_file('games.html')


# ============ СЛУЖЕБНОЕ ============
@app.route('/reset_db')
def reset_db():
    try:
        os.remove('data.db')
        seed_questions()
        return 'DB удалена. Таблицы пересозданы и засеяны демо-вопросами.'
    except FileNotFoundError:
        seed_questions()
        return 'Файла data.db не было. Таблицы созданы и засеяны.'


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
@app.route('/api/exam/task_numbers')
def api_task_numbers():
    exam_type = request.args.get('exam_type', 'ЕГЭ')
    subject = request.args.get('subject', 'Математика')

    numbers = set(get_task_numbers(exam_type, subject) or [])
    gen = GENERATORS.get((exam_type, subject), {})
    numbers.update(gen.keys())

    info = TASK_INFO.get((exam_type, subject), {})
    tasks = []
    for n in sorted(numbers):
        item = info.get(n, {})
        tasks.append({
            "number": n,
            "title": item.get("title", f"Задание {n}"),
            "description": item.get("description", "Описание типа задания пока не добавлено."),
            "tip": item.get("tip", ""),
            "has_generator": n in gen,
        })

    return jsonify(tasks=tasks)


@app.route('/api/exam/practice_block')
def api_practice_block():
    exam_type = request.args.get('exam_type', 'ОГЭ')
    subject = request.args.get('subject', 'Математика')
    if exam_type == "ОГЭ" and subject == "Математика":
        questions = GENERATORS[("ОГЭ", "Математика")][1]()
        result = []
        for q in questions:
            q["task_number"] = 1
            qid = add_generated_question(exam_type, subject, q)
            result.append({
                "id": qid,
                "question_text": q["text"],
                "options": q["options"]
            })
        return jsonify(questions=result)
    return jsonify(error='no_block'), 404


@app.route('/api/exam/question')
def api_exam_question():
    exam_type = request.args.get('exam_type', 'ЕГЭ')
    subject = request.args.get('subject', 'Математика')
    task_number = request.args.get('task_number')

    if task_number is not None:
        try:
            task_number = int(task_number)
        except ValueError:
            task_number = None

    gen = GENERATORS.get((exam_type, subject), {})

    if task_number is None:
        available = set(gen.keys())
        db_numbers = get_task_numbers(exam_type, subject) or []
        available.update(db_numbers)
        if not available:
            return jsonify(error='no_questions'), 404
        task_number = random.choice(sorted(available))

    if task_number == 1 and exam_type == "ОГЭ" and subject == "Математика":
        return jsonify(error='use_practice_block'), 400

    if task_number in gen:
        task = gen[task_number]()
        task["task_number"] = task_number
        qid = add_generated_question(exam_type, subject, task)
        return jsonify(id=qid, task_number=task_number,
                       question_text=task["text"], options=task["options"])

    q = get_random_question(exam_type, subject, task_number)
    if not q:
        return jsonify(error='no_questions'), 404
    return jsonify(id=q['id'], task_number=task_number,
                   question_text=q['question_text'], options=q['options'])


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
    return jsonify(correct=is_correct, correct_index=q['correct'], explanation=q['explanation'])


@app.route('/api/exam/stats', methods=['POST'])
def api_exam_stats():
    uid = validate_init_data((request.json or {}).get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403
    return jsonify(get_stats(uid))


# ============ API ИГРОВОГО ХАБА ============
@app.route('/api/game/me', methods=['POST'])
def api_game_me():
    uid = validate_init_data((request.json or {}).get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403
    return jsonify(
        coins=get_coins(uid),
        balance=get_balance(uid),
        can_daily=can_daily_bonus(uid)
    )


@app.route('/api/game/reward', methods=['POST'])
def api_game_reward():
    data = request.json or {}
    uid = validate_init_data(data.get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403

    try:
        amount = int(data.get('amount', 10))
    except (ValueError, TypeError):
        return jsonify(error='bad_amount'), 400

    if amount < 1 or amount > 200:
        return jsonify(error='bad_amount'), 400

    coins = add_coins(uid, amount)
    return jsonify(coins=coins, added=amount)


@app.route('/api/game/spend', methods=['POST'])
def api_game_spend():
    data = request.json or {}
    uid = validate_init_data(data.get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403

    try:
        amount = int(data.get('amount', 0))
    except (ValueError, TypeError):
        return jsonify(error='bad_amount'), 400

    if amount < 1 or amount > 10000:
        return jsonify(error='bad_amount'), 400

    left = spend_coins(uid, amount)
    if left is None:
        return jsonify(error='not_enough'), 400

    return jsonify(coins=left)


@app.route('/api/game/daily', methods=['POST'])
def api_game_daily():
    uid = validate_init_data((request.json or {}).get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403
    if not can_daily_bonus(uid):
        return jsonify(error='already_claimed'), 400
    set_daily_bonus(uid)
    coins = add_coins(uid, 100)
    try:
        bot.send_message(uid, "🎁 Ежедневный бонус: +100 монет!")
    except Exception:
        pass
    return jsonify(coins=coins, added=100)


@app.route('/api/game/exchange', methods=['POST'])
def api_game_exchange():
    data = request.json or {}
    uid = validate_init_data(data.get('initData'))
    if not uid:
        return jsonify(error='bad initData'), 403

    try:
        coins_to_spend = int(data.get('coins', 0))
    except (ValueError, TypeError):
        return jsonify(error='bad_amount'), 400

    if coins_to_spend < 10:
        return jsonify(error='min_10'), 400

    left = spend_coins(uid, coins_to_spend)
    if left is None:
        return jsonify(error='not_enough'), 400

    money = coins_to_spend * 20
    bal = add_balance(uid, money)

    try:
        bot.send_message(uid, f"💱 Обмен: {coins_to_spend} монет → {money}$\nБаланс: {bal}$")
    except Exception:
        pass

    return jsonify(coins=left, balance=bal, added_money=money)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
