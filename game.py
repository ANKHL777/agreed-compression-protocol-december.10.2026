# ============ game.py ============
# Этап 2: signaling game - согласование словарей через ДА / НАВЕРНОЕ / НЕТ
# Агент A и агент B после дрейфа говорят на разных кодах.
# Протокол: B предлагает смысл, A подтверждает или исправляет.
# Предохранитель: три "НАВЕРНОЕ" подряд -> эскалация на явную подсказку.
import random
from difflib import SequenceMatcher

random.seed(7)

WORDS = ["attack","password","server","timeout",
         "error","crash","stop","move",
         "fix","login","retry","abort"]

# Словарь агента A - итог дрейфа из drift.py (обрезка справа)
dict_A = {"attack":"att","password":"pas","server":"srv","timeout":"shm",
          "error":"rro","crash":"cra","stop":"sto","move":"mov",
          "fix":"fix","login":"log","retry":"ret","abort":"abo"}

# Словарь агента B - свой дрейф: замены в другом порядке, обрезка слева
SUBS_B = [("er","r"),("ss","s"),("ti","sh"),("ck","k")]

def make_dict_B():
    d = {}
    for w in WORDS:
        c = w
        for a, b in SUBS_B:
            if a in c:
                c = c.replace(a, b, 1)
        c = c[-4:] if len(c) > 4 else c      # обрезка слева
        d[w] = c
    # Ловушка из нашего диалога: у B код "mov" закреплён за "stop".
    # Когда A пришлёт "mov" (смысл: move), B уверенно ответит ДА со смыслом stop.
    d["stop"] = "mov"
    return d

def sim(a, b):
    return SequenceMatcher(None, a, b).ratio()

TH_FUZZY = 0.55   # порог частичного совпадения
MAX_TRIES = 3     # три "НАВЕРНОЕ" подряд -> эскалация

def respond(agent_dict, code):
    # точное совпадение -> ДА
    for concept, c in agent_dict.items():
        if c == code:
            return "ДА", concept
    # лучший частичный кандидат
    best, best_r = None, -1.0
    for concept, c in agent_dict.items():
        r = sim(code, c)
        if r > best_r:
            best, best_r = concept, r
    if best_r >= TH_FUZZY:
        return "НАВЕРНОЕ", best
    return "НЕТ", None

dict_B = make_dict_B()
order = WORDS[:]
random.shuffle(order)

stats = {"ДА": 0, "НАВЕРНОЕ": 0, "НЕТ": 0}
guessed_right = 0
guessed_wrong = 0
hints = 0
escalations = 0
total = 0
cost_chars = 0

for concept in order:
    code = dict_A[concept]
    tries = 0
    while True:
        total += 1
        cost_chars += len(code)
        answer, guess = respond(dict_B, code)
        if answer == "ДА":
            stats["ДА"] += 1
            if guess == concept:
                dict_B[concept] = code          # словарь Б дописан
                break
            else:
                # ловушка "mov": уверенное ДА с чужим смыслом -> явная подсказка
                hints += 1
                cost_chars += len(concept) + 1
                dict_B[concept] = code
                total += 1
                break
        elif answer == "НАВЕРНОЕ":
            stats["НАВЕРНОЕ"] += 1
            if guess == concept:
                guessed_right += 1
                dict_B[concept] = code
                break
            guessed_wrong += 1
            tries += 1
            if tries >= MAX_TRIES:
                escalations += 1
                hints += 1
                cost_chars += len(concept) + 1
                dict_B[concept] = code
                total += 1
                break
        else:
            stats["НЕТ"] += 1
            hints += 1
            cost_chars += len(concept) + 1
            dict_B[concept] = code
            total += 1
            break

ok = sum(1 for w in WORDS if dict_B.get(w) == dict_A[w])

print("SIGNALING GAME: согласование словарей\n")
print(f"Обменов всего: {total}")
print(f"  ДА:        {stats['ДА']}")
print(f"  НАВЕРНОЕ:  {stats['НАВЕРНОЕ']}  (угадано верно: {guessed_right}, ошибочно: {guessed_wrong})")
print(f"  НЕТ:       {stats['НЕТ']}")
print(f"Явных подсказок: {hints}  (из них эскалаций после петель: {escalations})")
print(f"Стоимость переговоров: {cost_chars} символов")
print(f"Итоговая проверка: {ok}/12 кодов совпадают в словарях A и B")

print("\nИтоговый общий словарь:")
for w in WORDS:
    print(f"  {w:<10} -> {dict_A[w]}")
