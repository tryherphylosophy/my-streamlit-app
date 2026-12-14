import json

with open("articles_clean.json", encoding="utf-8") as f:
    articles = json.load(f)

for i, a in enumerate(articles):
    if a["number"] == "156-1":
        lines = a["text"].split("\n")
        stray = lines.pop()
        a["text"] = "\n".join(lines).strip()
        articles[i + 1]["paragraph"] = stray
        print("Убрано из 156-1:", stray)
        print("Перенесено в статью", articles[i + 1]["number"])

with open("articles_final.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

active = [a for a in articles if not a["repealed"]]
print("Всего статей:", len(articles))
print("Действующих:", len(active))