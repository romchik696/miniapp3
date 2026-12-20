import random
import math


def _shuffle_options(correct, distractors):
    options = [str(correct)] + [str(d) for d in distractors]
    random.shuffle(options)
    return options, options.index(str(correct))


# ============ ОГЭ: БЛОК 1–5 «ШИНЫ» (ДЕМО-2027) ============
def gen_oge_shiny_block():
    # Исходные данные из демоверсии: маркировка 175/70 R12
    width = 175
    profile = 70
    rim = 12
    side = width * profile / 100          # 122,5
    diameter = rim * 25.4 + 2 * side      # 549,8

    # 1) Наибольшая ширина для диска 13"
    q1 = {
        "text": "Шины какой наибольшей ширины можно устанавливать на автомобиль, если диаметр диска равен 13 дюймам? Ответ дайте в миллиметрах.",
        "options": ["175", "185", "195", "205"],
        "correct": 2,
        "explanation": "По таблице для диска 13″ допустимы 175, 185 и 195 мм. Наибольшая — 195 мм."
    }

    # 2) Высота боковины 175/70
    q2 = {
        "text": "Найдите высоту боковины шины 175/70 R12. Ответ дайте в миллиметрах.",
        "options": [str(round(side, 1)), "120,5", "125,0", "130,5"],
        "correct": 0,
        "explanation": "H = 175 · 70 / 100 = 122,5 мм."
    }

    # 3) Диаметр заводского колеса
    q3 = {
        "text": "Найдите диаметр колеса автомобиля, выходящего с завода (шины 175/70 R12). Ответ дайте в миллиметрах.",
        "options": [str(round(diameter, 1)), "540,8", "560,2", "549,8"],
        "correct": 3,
        "explanation": "D = 12·25,4 + 2·175·0,70 = 304,8 + 245 = 549,8 мм."
    }

    # 4) Радиус колеса 175/65 R13
    d_175_65 = 13 * 25.4 + 2 * 175 * 0.65   # 557,7
    r_175_65 = d_175_65 / 2                 # 278,85
    q4 = {
        "text": "Найдите радиус колеса с шиной 175/65 R13. Ответ дайте в миллиметрах.",
        "options": [str(round(r_175_65, 2)), "274,9", "278,85", "285,0"],
        "correct": 2,
        "explanation": "D = 13·25,4 + 2·175·0,65 = 557,7 мм; R = 557,7 / 2 = 278,85 мм."
    }

    # 5) Разница радиусов 185/60 R13 и 175/65 R13
    d_185_60 = 13 * 25.4 + 2 * 185 * 0.60   # 552,2
    diff = (d_175_65 - d_185_60) / 2        # 2,75
    q5 = {
        "text": "На сколько миллиметров радиус колеса с шиной 185/60 R13 меньше, чем радиус колеса с шиной 175/65 R13?",
        "options": [str(round(diff, 2)), "2,75", "5,50", "1,25"],
        "correct": 1,
        "explanation": "D₁ = 552,2 мм, D₂ = 557,7 мм. Разница радиусов = (557,7 − 552,2)/2 = 2,75 мм."
    }

    return [q1, q2, q3, q4, q5]


# ============ ОГЭ: 6–19 ============
def gen_oge_6():
    a, b = random.randint(2, 9), random.randint(2, 9)
    correct = a * b
    wrong = [a + b, correct + random.randint(1, 5), correct - random.randint(1, 5)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите значение выражения: {a} · {b}", "options": options, "correct": idx,
            "explanation": f"{a} · {b} = {correct}"}


def gen_oge_7():
    a, b = random.randint(-10, -1), random.randint(1, 10)
    correct = f"{a}; {b}"
    wrong = [f"{b}; {a}", f"{-a}; {b}", f"{a}; {-b}"]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Сравните числа {a} и {b}. В ответе запишите меньшее, затем большее.",
            "options": options, "correct": idx,
            "explanation": f"Меньшее: {a}, большее: {b}"}


def gen_oge_8():
    base, exp = random.randint(2, 9), random.randint(2, 4)
    correct = base ** exp
    wrong = [base * exp, base ** (exp - 1), correct + random.randint(1, 10)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Вычислите: {base}^{exp}", "options": options, "correct": idx,
            "explanation": f"{base}^{exp} = {correct}"}


def gen_oge_9():
    x1, x2 = random.randint(-10, 10), random.randint(-10, 10)
    while x1 == x2:
        x2 = random.randint(-10, 10)
    b, c = -(x1 + x2), x1 * x2
    b_part = f"+ {b}" if b > 0 else f"- {abs(b)}"
    c_part = f"+ {c}" if c > 0 else f"- {abs(c)}"
    roots = sorted([x1, x2])
    correct = f"{roots[0]}; {roots[1]}"
    wrong = [f"{roots[0] + 1}; {roots[1]}", f"{roots[0]}; {roots[1] - 1}", f"{-roots[0]}; {-roots[1]}"]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Решите уравнение: x² {b_part}x {c_part} = 0",
            "options": options, "correct": idx,
            "explanation": f"x₁+x₂={-b}, x₁·x₂={c}. Корни: {correct}."}


def gen_oge_10():
    total = random.choice([10, 20, 25, 40, 50])
    good = random.randint(1, total - 1)
    correct = round(good / total, 2)
    wrong = [round((total - good) / total, 2), round(good / (total + 10), 2), round(random.uniform(0.1, 0.9), 2)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"В коробке {total} шаров, из них {good} красных. Найдите вероятность того, что случайно выбранный шар окажется красным.",
            "options": options, "correct": idx,
            "explanation": f"P = {good}/{total} = {correct}"}


def gen_oge_11():
    funcs = ["y = kx + b", "y = ax²", "y = k/x"]
    correct = random.choice(funcs)
    wrong = [f for f in funcs if f != correct] + ["y = √x"]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": "График какой функции изображён на рисунке?",
            "options": options, "correct": idx,
            "explanation": f"График функции {correct}."}


def gen_oge_12():
    v, t = random.randint(10, 90), random.randint(2, 8)
    correct = v * t
    wrong = [v + t, correct + random.randint(5, 20), correct - random.randint(5, 20)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"По формуле S = v · t найдите S, если v = {v} км/ч, t = {t} ч.",
            "options": options, "correct": idx,
            "explanation": f"S = {v} · {t} = {correct} км"}


def gen_oge_13():
    a, b = random.randint(2, 9), random.randint(1, 10)
    c = random.randint(10, 40)
    while (c - b) % a != 0:
        c += 1
    boundary = (c - b) // a
    correct = boundary + 1
    wrong = [boundary, boundary + 2, boundary - 1]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Решите неравенство: {a}x + {b} > {c}. В ответе укажите наименьшее целое решение.",
            "options": options, "correct": idx,
            "explanation": f"{a}x > {c - b}; x > {boundary}. Наименьшее целое — {correct}."}


def gen_oge_14():
    a1, d, n = random.randint(1, 10), random.randint(2, 6), random.randint(5, 12)
    correct = a1 + d * (n - 1)
    wrong = [a1 + d * n, a1 * n, correct - d]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Арифметическая прогрессия: a₁ = {a1}, d = {d}. Найдите a_{n}.",
            "options": options, "correct": idx,
            "explanation": f"a_n = {a1} + {d}·{n - 1} = {correct}"}


def gen_oge_15():
    a, b = random.randint(30, 80), random.randint(30, 80)
    correct = 180 - a - b
    wrong = [180 - a, 180 - b, a + b]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"В треугольнике два угла равны {a}° и {b}°. Найдите третий угол.",
            "options": options, "correct": idx,
            "explanation": f"180° − {a}° − {b}° = {correct}°"}


def gen_oge_16():
    a = random.choice([30, 40, 50, 60, 70, 80, 90, 100, 110, 120])
    correct = a // 2
    wrong = [a, 180 - a, a * 2 if a * 2 <= 360 else a]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Центральный угол равен {a}°. Найдите вписанный угол, опирающийся на ту же дугу.",
            "options": options, "correct": idx,
            "explanation": f"{a}/2 = {correct}°"}


def gen_oge_17():
    a, b = random.randint(3, 20), random.randint(3, 20)
    correct = a * b
    wrong = [2 * (a + b), a + b, a * b + random.randint(1, 10)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите площадь прямоугольника со сторонами {a} см и {b} см.",
            "options": options, "correct": idx,
            "explanation": f"S = {a} · {b} = {correct} см²"}


def gen_oge_18():
    triples = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15)]
    a, b, c = random.choice(triples)
    correct = c
    wrong = [a + b, c + 1, a * b]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"На клетчатой бумаге точки A(0; 0) и B({a}; {b}). Найдите длину AB.",
            "options": options, "correct": idx,
            "explanation": f"AB = √({a}² + {b}²) = √{a * a + b * b} = {c}"}


def gen_oge_19():
    statements = [
        ("Все квадраты являются прямоугольниками.", True),
        ("Если диагонали параллелограмма равны, то это ромб.", False),
        ("Сумма углов любого треугольника равна 180°.", True),
        ("В любой трапеции диагонали равны.", False),
    ]
    correct_stmt, _ = random.choice(statements)
    wrong_stmts = [s for s, _ in statements if s != correct_stmt][:3]
    options, idx = _shuffle_options(correct_stmt, wrong_stmts)
    return {"text": "Выберите верное утверждение.",
            "options": options, "correct": idx,
            "explanation": f"Верно: {correct_stmt}"}


# ============ ЕГЭ: 1–7 ============
def gen_ege_1():
    perimeter = random.randint(20, 30)
    ab = random.randint(5, perimeter // 2 - 1)
    cd = perimeter // 2 - ab
    correct = cd
    wrong = [ab, cd + 1, cd - 1]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Периметр четырёхугольника, описанного около окружности, равен {perimeter}, AB = {ab}. Найдите CD.",
            "options": options, "correct": idx,
            "explanation": f"AB + CD = P/2 = {perimeter // 2}; CD = {cd}."}


def gen_ege_2():
    x1, y1 = random.randint(-5, 5), random.randint(-5, 5)
    x2, y2 = random.randint(-5, 5), random.randint(-5, 5)
    dot = x1 * x2 + y1 * y2
    correct = dot
    wrong = [dot + random.randint(1, 5), dot - random.randint(1, 5), x1 * y2 + y1 * x2]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Даны векторы a({x1}; {y1}) и b({x2}; {y2}). Найдите a · b.",
            "options": options, "correct": idx,
            "explanation": f"a · b = {x1}·{x2} + {y1}·{y2} = {dot}"}


def gen_ege_3():
    s = random.randint(10, 30)
    correct = s * 2
    wrong = [s, s + 10, s * 3]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Через среднюю линию основания призмы проведена плоскость. Площадь боковой поверхности отсечённой призмы = {s}. Найдите площадь боковой поверхности исходной.",
            "options": options, "correct": idx,
            "explanation": f"Площадь исходной призмы в 2 раза больше: {s}·2 = {correct}."}


def gen_ege_4():
    total = random.randint(50, 100)
    good = random.randint(10, total - 10)
    correct = round(good / total, 2)
    wrong = [round((total - good) / total, 2), round(good / (total + 10), 2), round(random.uniform(0.1, 0.9), 2)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Всего {total} билетов, в {good} из них вопрос про углеводороды. Найдите вероятность, что школьнику не попадётся вопрос про углеводороды.",
            "options": options, "correct": idx,
            "explanation": f"P = ({total} − {good}) / {total} = {round((total - good) / total, 2)}."}


def gen_ege_5():
    a, x, b = random.randint(2, 10), random.randint(-10, 10), random.randint(-20, 20)
    c = a * x + b
    correct = x
    wrong = [x + 1, x - 1, x + 2]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Решите уравнение: {a}x + {b} = {c}",
            "options": options, "correct": idx,
            "explanation": f"x = ({c} − ({b})) / {a} = {x}"}


def gen_ege_6():
    a, b, c = random.randint(1, 5), random.randint(1, 5), random.randint(1, 5)
    correct = a * b + c
    wrong = [a * (b + c), a + b + c, a * b - c]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите значение выражения: {a} · {b} + {c}",
            "options": options, "correct": idx,
            "explanation": f"{a}·{b} = {a * b}; {a * b} + {c} = {correct}."}


def gen_ege_7():
    n, a = random.randint(2, 5), random.randint(1, 5)
    correct = a * n
    wrong = [a, n, a + n]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите производную f(x) = {a}x^{n} в точке x = 1.",
            "options": options, "correct": idx,
            "explanation": f"f'(x) = {a}·{n}x^{n - 1}; f'(1) = {a}·{n} = {correct}"}


# ============ ВПР: 1–9 ============
def gen_vpr_1():
    a, b, c = random.randint(2, 9), random.randint(2, 9), random.randint(2, 9)
    correct = a * b + c
    wrong = [a * (b + c), a + b + c, a * b - c]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите значение выражения: {a} · {b} + {c}",
            "options": options, "correct": idx,
            "explanation": f"{a}·{b} = {a * b}; {a * b} + {c} = {correct}."}


def gen_vpr_2():
    base, exp = random.randint(2, 6), random.randint(2, 3)
    correct = base ** exp
    wrong = [base * exp, base ** (exp - 1), correct + random.randint(1, 5)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Вычислите: {base}^{exp}", "options": options, "correct": idx,
            "explanation": f"{base}^{exp} = {correct}"}


def gen_vpr_3():
    a, b, c = random.randint(2, 9), random.randint(2, 9), random.randint(2, 9)
    x = (c - b) / a
    correct = round(x, 1)
    wrong = [round(x + 1, 1), round(x - 1, 1), round(x * 2, 1)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите корень уравнения: {a}x + {b} = {c}",
            "options": options, "correct": idx,
            "explanation": f"{a}x = {c - b}; x = {correct}"}


def gen_vpr_4():
    a, b = random.randint(1, 5), random.randint(1, 5)
    correct = f"{a}/{b}"
    wrong = [f"{b}/{a}", f"{a + 1}/{b}", f"{a}/{b + 1}"]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Где на числовой прямой находится точка A({a}/{b})?",
            "options": options, "correct": idx,
            "explanation": f"A({a}/{b}) расположена между целыми."}


def gen_vpr_5():
    v, t = random.randint(40, 90), random.randint(2, 6)
    correct = v * t
    wrong = [v + t, correct + random.randint(10, 30), correct - random.randint(10, 30)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Скорость {v} км/ч. Какое расстояние за {t} ч?",
            "options": options, "correct": idx,
            "explanation": f"S = {v}·{t} = {correct} км."}


def gen_vpr_6():
    total = random.randint(10, 30)
    good = random.randint(1, total - 1)
    correct = round(good / total, 2)
    wrong = [round((total - good) / total, 2), round(good / (total + 5), 2), round(random.uniform(0.1, 0.9), 2)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"В классе {total} учеников, {good} девочек. Какова вероятность, что случайно выбранный — девочка?",
            "options": options, "correct": idx,
            "explanation": f"P = {good}/{total} = {correct}"}


def gen_vpr_7():
    a, b = random.randint(30, 80), random.randint(30, 80)
    correct = 180 - a - b
    wrong = [180 - a, 180 - b, a + b]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Два угла треугольника {a}° и {b}°. Найдите третий угол.",
            "options": options, "correct": idx,
            "explanation": f"180° − {a}° − {b}° = {correct}°"}


def gen_vpr_8():
    a, b = random.randint(3, 10), random.randint(3, 10)
    correct = a * b
    wrong = [2 * (a + b), a + b, a * b + random.randint(1, 5)]
    options, idx = _shuffle_options(correct, wrong)
    return {"text": f"Найдите площадь прямоугольника со сторонами {a} см и {b} см.",
            "options": options, "correct": idx,
            "explanation": f"S = {a}·{b} = {correct} см²"}


def gen_vpr_9():
    statements = [
        ("Если число делится на 2, то оно чётное.", True),
        ("Если число оканчивается на 5, то оно делится на 5.", True),
        ("Если число делится на 3, то оно делится на 9.", False),
        ("Если число делится на 9, то оно делится на 3.", True),
    ]
    correct_stmt, _ = random.choice(statements)
    wrong_stmts = [s for s, _ in statements if s != correct_stmt][:3]
    options, idx = _shuffle_options(correct_stmt, wrong_stmts)
    return {"text": "Выберите верное утверждение.",
            "options": options, "correct": idx,
            "explanation": f"Верно: {correct_stmt}"}


# ============ МАППИНГ ============
GENERATORS = {
    ("ОГЭ", "Математика"): {
        1: gen_oge_shiny_block,
        6: gen_oge_6, 7: gen_oge_7, 8: gen_oge_8, 9: gen_oge_9,
        10: gen_oge_10, 11: gen_oge_11, 12: gen_oge_12, 13: gen_oge_13,
        14: gen_oge_14, 15: gen_oge_15, 16: gen_oge_16, 17: gen_oge_17,
        18: gen_oge_18, 19: gen_oge_19,
    },
    ("ЕГЭ", "Математика"): {
        1: gen_ege_1, 2: gen_ege_2, 3: gen_ege_3, 4: gen_ege_4,
        5: gen_ege_5, 6: gen_ege_6, 7: gen_ege_7,
    },
    ("ВПР", "Математика"): {
        1: gen_vpr_1, 2: gen_vpr_2, 3: gen_vpr_3, 4: gen_vpr_4,
        5: gen_vpr_5, 6: gen_vpr_6, 7: gen_vpr_7, 8: gen_vpr_8, 9: gen_vpr_9,
    },
}
