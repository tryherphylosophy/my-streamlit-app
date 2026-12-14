import json
from search_lib import search

with open("eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)

hits = 0
for item in questions:
    found = [a["number"] for score, a in search(item["question"], top=5)]
    ok = any(n in found for n in item["correct"])
    hits += ok
    print("[OK]  " if ok else "[МИМО]", item["question"])
    if not ok:
        print("       ожидали:", item["correct"], "| нашли:", found)

print(f"Попаданий: {hits} из {len(questions)}")