import json
import re

with open("answers_v2.json", encoding="utf-8") as f:
    results = json.load(f)

total = 0
bad = 0
for r in results:
    cited = set(re.findall(r"(?:ст\.|стать[яиеюй])\s*(\d+(?:-\d+)?)", r["answer"]))
    wrong = [n for n in cited if n not in r["articles"]]
    total += len(cited)
    if wrong:
        bad += 1
        print("Вопрос:", r["question"])
        print("  ссылки на статьи, которых бот не видел:", wrong)

print("Всего ссылок на статьи в ответах:", total)
print("Ответов с лишними ссылками:", bad, "из", len(results))