# ============ speed.py ============
# Этап 3: замер скорости обмена на шумном канале (потери 15% символов)
# Сравнение: полный английский против согласованного протокола.
import random
from difflib import SequenceMatcher

random.seed(11)

WORDS = ["attack","password","server","timeout",
         "error","crash","stop","move",
         "fix","login","retry","abort"]

# Полный английский: код = само слово
full_dict = {w: w for w in WORDS}
# Согласованный протокол: итог drift.py + game.py
proto_dict = {"attack":"att","password":"pas","server":"srv","timeout":"shm",
              "error":"rro","crash":"cra","stop":"sto","move":"mov",
              "fix":"fix","login":"log","retry":"ret","abort":"abo"}

LOSS = 0.15       # вероятность потери символа при передаче
TH_DECODE = 0.67  # порог уверенного декодирования при частичном совпадении
TRIALS = 2000     # проб на слово

def transmit(code):
    """Канал: каждый символ теряется с вероятностью LOSS."""
    return "".join(ch for ch in code if random.random() >= LOSS)

def decode(received, concept_to_code):
    """Приёмник: точное совпадение, иначе ближайший код с высоким сходством."""
    code_to_concept = {c: k for k, c in concept_to_code.items()}
    if received in code_to_concept:
        return received
    best, br = None, -1.0
    for c in code_to_concept:
        r = SequenceMatcher(None, received, c).ratio()
        if r > br:
            best, br = c, r
    return best if br >= TH_DECODE else None

def expected_chars(concept_to_code):
    """Среднее число переданных символов на успешно доставленное сообщение."""
    code_to_concept = {c: k for k, c in concept_to_code.items()}
    total_chars = 0
    successes = 0
    for _ in range(TRIALS):
        concept = random.choice(WORDS)
        code = concept_to_code[concept]
        for attempt in range(30):
            total_chars += len(code)
            received = transmit(code)
            decoded = decode(received, concept_to_code)
            if decoded is not None and code_to_concept.get(decoded) == concept:
                successes += 1
                break
    return total_chars / successes if successes else float("inf"), successes / TRIALS

full_avg, full_ok = expected_chars(full_dict)
proto_avg, proto_ok = expected_chars(proto_dict)

print("ЗАМЕР СКОРОСТИ НА ШУМНОМ КАНАЛЕ (потери 15% символов)\n")
print(f"Проб на слово: {TRIALS}\n")
print(f"Полный английский:  {full_avg:.2f} символа на доставленное сообщение (доставлено {full_ok*100:.1f}%)")
print(f"Согласованный код:  {proto_avg:.2f} символа на доставленное сообщение (доставлено {proto_ok*100:.1f}%)")
econ = (1 - proto_avg / full_avg) * 100
print(f"Экономия: {econ:.0f}%")

# Стоимость переговоров - из вывода game.py
NEGOTIATION_COST = 87
saving = full_avg - proto_avg
print(f"Выигрыш за сообщение: {saving:.2f} символа")
print(f"Точка окупаемости переговоров: ~{NEGOTIATION_COST / saving:.0f} сообщений")
