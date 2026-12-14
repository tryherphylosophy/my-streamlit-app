import json
from retrieval import retrieve

with open("eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)

found = {}
for item in questions:
    arts = retrieve(item["question"], top=15)
    found[item["question"]] = [a["number"] for a in arts]

for k in (3, 5, 8, 10, 15):
    hits = sum(
        any(n in found[item["question"]][:k] for n in item["correct"])
        for item in questions
    )
    print(f"Если показывать боту {k} статей: правильная найдена в {hits} из {len(questions)}")