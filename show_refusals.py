import json

with open("answers_v2.json", encoding="utf-8") as f:
    results = json.load(f)
with open("eval_questions.json", encoding="utf-8") as f:
    correct = {q["question"]: q["correct"] for q in json.load(f)}

for r in results:
    if r["type"] == "обычный" and r["refused"]:
        right = correct[r["question"]]
        got = any(n in r["articles"] for n in right)
        print("ВОПРОС:", r["question"])
        print("  правильные статьи:", right)
        print("  поиск нашёл:      ", r["articles"])
        print("  правильная статья среди найденных:", "ДА" if got else "НЕТ")