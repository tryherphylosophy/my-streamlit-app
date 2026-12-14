import json
from search_lib import search, articles

FILE = "eval_questions.json"

try:
    with open(FILE, encoding="utf-8") as f:
        data = json.load(f)
except FileNotFoundError:
    data = []

print("Вопросов в списке сейчас:", len(data))

while True:
    q = input("\nВведите вопрос (пустая строка = выход): ").strip()
    if not q:
        break

    for score, a in search(q, top=8):
        preview = a["text"].replace("\n", " ")[:250]
        print(f"\n--- Статья {a['number']}. {a['title']}\n    {preview}...")

    while True:
        ans = input("\nНомера правильных статей через пробел (например: 11 12).\n"
                    "Чтобы прочитать статью целиком, напишите: п 62\n"
                    "Если ни одна не подходит, просто Enter: ").strip()
        if ans.startswith("п "):
            num = ans[2:].strip()
            found = next((a for a in articles if a["number"] == num), None)
            print(found["text"][:3000] if found else "Такой статьи нет")
            continue
        break

    if ans:
        data.append({"question": q, "correct": ans.split()})
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("Сохранено. Вопросов:", len(data))
    else:
        print("Пропущено. Этот вопрос потом найдём через Ctrl+F в PDF.")