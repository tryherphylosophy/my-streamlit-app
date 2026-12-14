import re
import json

with open("zakon.txt", encoding="utf-8") as f:
    text = f.read()

# Ищем строки, которые начинаются со слова "Статья", номера и точки
pattern = re.compile(r"^Статья\s+(\d+(?:-\d+)?)\.\s*(.*)$", re.MULTILINE)
matches = list(pattern.finditer(text))

articles = []
for i, m in enumerate(matches):
    start = m.end()
    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
    articles.append({
        "number": m.group(1),
        "title": m.group(2).strip(),
        "text": text[start:end].strip(),
    })

with open("articles.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

print("Найдено статей:", len(articles))
print("Первая:", articles[0]["number"], articles[0]["title"])
print("Последняя:", articles[-1]["number"], articles[-1]["title"])
print("---")
print(articles[0]["text"][:600])