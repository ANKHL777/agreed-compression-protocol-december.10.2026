# ============ drift.py ============
# Этап 1: дрейф языка агентов за 8 поколений
# Правила: фонетические замены, 25% потеря последнего символа (слух),
# давление стоимости (не длиннее 4), минимальная длина 3, борьба со столкновениями.
import random, json

random.seed(42)

WORDS = ["attack","password","server","timeout",
         "error","crash","stop","move",
         "fix","login","retry","abort"]

SUBS = [("ti","sh"),("ck","k"),("ss","s"),("er","r"),("ee","i"),("ou","o")]

def apply_subs(word, subs=SUBS):
    changed = True
    while changed:
        changed = False
        for a, b in subs:
            if a in word:
                word = word.replace(a, b, 1)
                changed = True
    return word

def drift_generation(codes):
    new = []
    for c in codes:
        c = apply_subs(c)
        if random.random() < 0.25 and len(c) > 3:
            c = c[:-1]
        if len(c) > 4:
            c = c[:4]
        new.append(c)
    seen = set()
    result = []
    for orig, c in zip(WORDS, new):
        while c in seen and len(c) < len(apply_subs(orig)):
            c = apply_subs(orig)[:len(c) + 1]
        if c in seen:
            c = c + orig[len(c)]
        seen.add(c)
        result.append(c)
    return result

def avg_len(codes):
    return sum(len(c) for c in codes) / len(codes)

codes = list(WORDS)
history = {0: list(codes)}
for gen in range(1, 11):
    codes = drift_generation(codes)
    if gen in (4, 8, 9, 10):
        history[gen] = list(codes)

print("ДРЕЙФ ЯЗЫКА АГЕНТОВ (8 поколений)\n")
print(f"{'Значение':<10} {'Покол. 0':<10} {'Покол. 4':<10} {'Покол. 8':<10}")
for w, a, b, c in zip(WORDS, history[0], history[4], history[8]):
    print(f"{w:<10} {a:<10} {b:<10} {c:<10}")

print(f"\nСредняя длина: {avg_len(history[0]):.2f} -> {avg_len(history[4]):.2f} -> {avg_len(history[8]):.2f} символа")
print(f"Различимость в поколении 8: {'ДА (12/12)' if len(set(history[8])) == 12 else 'НЕТ'}")
print(f"Стабильность (покол. 8 == 9 == 10): "
      f"{'ДА' if history[8] == history[9] == history[10] else 'НЕТ'}")

with open("final_dict.json", "w") as f:
    json.dump(dict(zip(WORDS, history[8])), f, ensure_ascii=False)
print("\nСловарь сохранён в final_dict.json")
