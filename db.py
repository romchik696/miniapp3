import sqlite3
import json
import time


def get_conn():
    conn = sqlite3.connect('data.db', check_same_thread=False)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        balance INTEGER DEFAULT 0,
        last_claim INTEGER DEFAULT 0
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exam_type TEXT,
        subject TEXT,
        task_number INTEGER,
        question_text TEXT,
        options TEXT,
        correct INTEGER,
        explanation TEXT,
        source TEXT
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        question_id INTEGER,
        answer INTEGER,
        is_correct INTEGER,
        created_at INTEGER
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS game_wallet (
        user_id INTEGER PRIMARY KEY,
        coins INTEGER DEFAULT 0,
        total_earned INTEGER DEFAULT 0,
        last_daily INTEGER DEFAULT 0
    )""")
    return conn


# ---------- Баланс ----------
def get_balance(user_id):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()
    bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return bal


def add_balance(user_id, amount):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (amount, user_id))
    conn.commit()
    bal = conn.execute("SELECT balance FROM users WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return bal


def can_claim(user_id):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()
    last = conn.execute("SELECT last_claim FROM users WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return time.time() - last >= 86400


def set_claim_time(user_id):
    conn = get_conn()
    conn.execute("UPDATE users SET last_claim = ? WHERE user_id=?", (int(time.time()), user_id))
    conn.commit()
    conn.close()


# ---------- Вопросы ----------
def add_question(exam_type, subject, task_number, question_text, options, correct, explanation, source="demo"):
    conn = get_conn()
    conn.execute(
        "INSERT INTO questions (exam_type, subject, task_number, question_text, options, correct, explanation, source) VALUES (?,?,?,?,?,?,?,?)",
        (exam_type, subject, task_number, question_text, json.dumps(options, ensure_ascii=False), correct, explanation, source)
    )
    conn.commit()
    conn.close()


def add_generated_question(exam_type, subject, task):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO questions (exam_type, subject, task_number, question_text, options, correct, explanation, source) VALUES (?,?,?,?,?,?,?,?)",
        (exam_type, subject, task["task_number"], task["text"], json.dumps(task["options"], ensure_ascii=False), task["correct"], task["explanation"], "generated")
    )
    qid = cur.lastrowid
    conn.commit()
    conn.close()
    return qid


def count_questions():
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    conn.close()
    return n


def get_task_numbers(exam_type, subject):
    conn = get_conn()
    rows = conn.execute(
        "SELECT DISTINCT task_number FROM questions WHERE exam_type=? AND subject=? AND task_number IS NOT NULL ORDER BY task_number",
        (exam_type, subject)
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


def get_random_question(exam_type, subject, task_number=None):
    conn = get_conn()
    if task_number is not None:
        row = conn.execute(
            "SELECT id, question_text, options, correct, explanation FROM questions WHERE exam_type=? AND subject=? AND task_number=? ORDER BY RANDOM() LIMIT 1",
            (exam_type, subject, task_number)
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT id, question_text, options, correct, explanation FROM questions WHERE exam_type=? AND subject=? ORDER BY RANDOM() LIMIT 1",
            (exam_type, subject)
        ).fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0],
        "question_text": row[1],
        "options": json.loads(row[2]),
        "correct": row[3],
        "explanation": row[4]
    }


def get_question_by_id(qid):
    conn = get_conn()
    row = conn.execute(
        "SELECT id, question_text, options, correct, explanation FROM questions WHERE id=?",
        (qid,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0],
        "question_text": row[1],
        "options": json.loads(row[2]),
        "correct": row[3],
        "explanation": row[4]
    }


def save_attempt(user_id, question_id, answer, is_correct):
    conn = get_conn()
    conn.execute(
        "INSERT INTO attempts (user_id, question_id, answer, is_correct, created_at) VALUES (?,?,?,?,?)",
        (user_id, question_id, answer, 1 if is_correct else 0, int(time.time()))
    )
    conn.commit()
    conn.close()


def get_stats(user_id):
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM attempts WHERE user_id=?", (user_id,)).fetchone()[0]
    correct = conn.execute("SELECT COUNT(*) FROM attempts WHERE user_id=? AND is_correct=1", (user_id,)).fetchone()[0]
    conn.close()
    return {"total": total, "correct": correct}


# ---------- Игровой кошелёк ----------
def get_coins(user_id):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO game_wallet (user_id) VALUES (?)", (user_id,))
    conn.commit()
    coins = conn.execute("SELECT coins FROM game_wallet WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return coins


def add_coins(user_id, amount):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO game_wallet (user_id) VALUES (?)", (user_id,))
    conn.execute(
        "UPDATE game_wallet SET coins = coins + ?, total_earned = total_earned + ? WHERE user_id=?",
        (amount, amount, user_id)
    )
    conn.commit()
    coins = conn.execute("SELECT coins FROM game_wallet WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return coins


def spend_coins(user_id, amount):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO game_wallet (user_id) VALUES (?)", (user_id,))
    cur = conn.execute("SELECT coins FROM game_wallet WHERE user_id=?", (user_id,)).fetchone()[0]
    if cur < amount:
        conn.close()
        return None
    conn.execute("UPDATE game_wallet SET coins = coins - ? WHERE user_id=?", (amount, user_id))
    conn.commit()
    coins = conn.execute("SELECT coins FROM game_wallet WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return coins


def can_daily_bonus(user_id):
    conn = get_conn()
    conn.execute("INSERT OR IGNORE INTO game_wallet (user_id) VALUES (?)", (user_id,))
    conn.commit()
    last = conn.execute("SELECT last_daily FROM game_wallet WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return time.time() - last >= 86400


def set_daily_bonus(user_id):
    conn = get_conn()
    conn.execute("UPDATE game_wallet SET last_daily = ? WHERE user_id=?", (int(time.time()), user_id))
    conn.commit()
    conn.close()
