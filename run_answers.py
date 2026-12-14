import json
from answer import ask

with open("eval_questions.json", encoding="utf-8") as f:
    normal = [q["question"] for q in json.load(f)]

traps = [
    "Какие налоги платит индивидуальный предприниматель на упрощёнке",
    "Как оформить развод через суд",
    "Какой штраф за превышение скорости на дороге",
    "Какой размер минимального расчётного показателя в 2026 году",
    "Как зарегистрировать индивидуальное предпринимательство",
    "Как получить гражданство Казахстана",
]

items = [(q, "обычный") for q in normal] + [(q, "ловушка") for q in traps]
results = []

for i, (q, kind) in enumerate(items, 1):
    print(f"{i}/{len(items)}: {q}")
    text, arts = ask(q)
    refused = "ответа нет" in text.lower()
    results.append({
        "question": q,
        "type": kind,
        "answer": text,
        "articles": [a["number"] for a in arts],
        "refused": refused,
    })

with open("answers_v2.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

with open("answers_v2.txt", "w", encoding="utf-8") as f:
    for r in results:
        f.write("=" * 70 + "\n")
        f.write(f"[{r['type']}] {r['question']}\n")
        f.write(f"Найденные статьи: {r['articles']}\n\n{r['answer']}\n\n")

normal_res = [r for r in results if r["type"] == "обычный"]
trap_res = [r for r in results if r["type"] == "ловушка"]
print("--- ИТОГ ---")
print("Ловушки, где бот правильно отказался:",
      sum(r["refused"] for r in trap_res), "из", len(trap_res))
print("Обычные вопросы, где бот отказался зря:",
      sum(r["refused"] for r in normal_res), "из", len(normal_res))
print("Подробные ответы лежат в файле answers.txt")