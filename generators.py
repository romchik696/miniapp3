import random
import math


def _shuffle_options(correct, distractors):
    options = [str(correct)] + [str(d) for d in distractors]
    random.shuffle(options)
    return options, options.index(str(correct))


def gen_linear_equation():
    a = random.randint(2, 12)
    x = random.randint(-12, 12)
    b = random.randint(-25, 25)
    c = a * x + b
    correct = x
    wrong = [x + random.choice([-3, -2, -1, 1, 2, 3]) for _ in range(3)]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 1,
        "text": f"Решите уравнение: {a}x + {b} = {c}",
        "options": options,
        "correct": idx,
        "explanation": f"x = ({c} - ({b})) / {a} = {x}"
    }


def gen_percent():
    price = random.randint(200, 5000)
    percent = random.choice([5, 10, 15, 20, 25, 30])
    discount = price * percent // 100
    final = price - discount
    wrong = [final + random.randint(10, 200), final - random.randint(10, 200), price]
    options, idx = _shuffle_options(final, wrong)
    return {
        "task_number": 2,
        "text": f"Товар стоит {price} руб. Скидка {percent}%. Сколько стоит товар после скидки?",
        "options": options,
        "correct": idx,
        "explanation": f"Скидка = {price} * {percent}% = {discount}. Итог = {final} руб."
    }


def gen_area_square():
    side = random.randint(3, 20)
    correct = side * side
    wrong = [side * 4, side * 2, side * side + random.randint(1, 10)]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 3,
        "text": f"Найдите площадь квадрата со стороной {side} см.",
        "options": options,
        "correct": idx,
        "explanation": f"S = a² = {side}² = {correct} см²"
    }


def gen_probability():
    total = random.randint(10, 40)
    good = random.randint(1, total - 1)
    correct = round(good / total, 2)
    wrong = [round((total - good) / total, 2), round(good / (total + 1), 2), round(random.uniform(0.1, 0.9), 2)]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 4,
        "text": f"В коробке {total} шаров, из них {good} красных. Найдите вероятность того, что случайно выбранный шар окажется красным.",
        "options": options,
        "correct": idx,
        "explanation": f"P = {good}/{total} = {correct}"
    }


def gen_powers():
    base = random.randint(2, 9)
    exp = random.randint(2, 4)
    correct = base ** exp
    wrong = [base * exp, base ** (exp - 1), correct + random.randint(1, 15)]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 5,
        "text": f"Вычислите: {base}^{exp}",
        "options": options,
        "correct": idx,
        "explanation": f"{base}^{exp} = {correct}"
    }


def gen_sqrt():
    n = random.choice([4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144])
    correct = int(math.isqrt(n))
    wrong = [correct + 1, correct - 1, n // 2]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 6,
        "text": f"Вычислите: √{n}",
        "options": options,
        "correct": idx,
        "explanation": f"√{n} = {correct}, так как {correct}² = {n}"
    }


def gen_progression():
    a1 = random.randint(1, 10)
    d = random.randint(2, 6)
    n = random.randint(5, 12)
    correct = a1 + d * (n - 1)
    wrong = [a1 + d * n, a1 * n, correct - d]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 7,
        "text": f"Дана арифметическая прогрессия: a₁ = {a1}, d = {d}. Найдите a_{n}.",
        "options": options,
        "correct": idx,
        "explanation": f"a_n = a₁ + d(n-1) = {a1} + {d}*{n-1} = {correct}"
    }


def gen_text_motion():
    speed = random.randint(40, 90)
    time = random.randint(2, 6)
    correct = speed * time
    wrong = [speed + time, correct + speed, correct - time]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 8,
        "text": f"Автомобиль едет со скоростью {speed} км/ч. Какое расстояние он проедет за {time} ч?",
        "options": options,
        "correct": idx,
        "explanation": f"S = v * t = {speed} * {time} = {correct} км"
    }


def gen_quadratic():
    b = random.randint(-10, 10)
    c = random.randint(-15, 15)
    text = f"Решите уравнение: x² + ({b})x + ({c}) = 0"
    D = b * b - 4 * c
    if D < 0:
        return gen_quadratic()
    x1 = (-b + int(math.sqrt(D))) / 2
    x2 = (-b - int(math.sqrt(D))) / 2
    correct = f"{int(x1)}; {int(x2)}" if x1 != x2 else f"{int(x1)}"
    wrong = [f"{int(x1)}; {int(x2)+1}", f"{int(x2)}; {int(x1)+1}", f"{-b}; {c}"]
    options, idx = _shuffle_options(correct, wrong)
    return {
        "task_number": 9,
        "text": text,
        "options": options,
        "correct": idx,
        "explanation": f"D = {D}, x₁ = {int(x1)}, x₂ = {int(x2)}"
    }


GENERATORS = {
    ("ОГЭ", "Математика"): {
        1: gen_linear_equation,
        2: gen_percent,
        3: gen_area_square,
        4: gen_probability,
        5: gen_powers,
        6: gen_sqrt,
        7: gen_progression,
        8: gen_text_motion,
        9: gen_quadratic,
    },
    ("ЕГЭ", "Математика"): {
        1: gen_linear_equation,
        2: gen_percent,
        3: gen_probability,
        4: gen_powers,
        5: gen_sqrt,
        6: gen_progression,
        7: gen_quadratic,
    },
    ("ВПР", "Математика"): {
        1: gen_linear_equation,
        2: gen_percent,
        3: gen_area_square,
        4: gen_powers,
    },
}
