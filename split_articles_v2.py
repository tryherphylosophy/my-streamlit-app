import re
import json

with open("zakon.txt", encoding="utf-8") as f:
    lines = f.read().split("\n")

article_re = re.compile(r"^Статья\s+(\d+(?:-\d+)?)\.\s*(.*)$")
chapter_re = re.compile(r"^(РАЗДЕЛ|Глава)\s+\d")

articles = []
current = None
chapter = ""
i = 0

while i < len(lines):
    line = lines[i]

    m = article_re.match(line)
    if m:
        title = m.group(2).strip()
        j = i + 1
        # название оборвалось: следующая строка начинается с маленькой буквы
        while j < len(lines) and lines[j] and lines[j][0].islower():
            title += " " + lines[j].strip()
            j += 1
        current = {"number": m.group(1), "title": title,
                   "chapter": chapter, "lines": []}
        articles.append(current)
        i = j
        continue

    if chapter_re.match(line):
        chapter = line.strip()
        j = i + 1
        # название главы тоже может переноситься (оно из больших букв)
        while j < len(lines) and lines[j].strip() and lines[j].strip().isupper():
            chapter += " " + lines[j].strip()
            j += 1
        i = j
        continue

    if current is not None:
        current["lines"].append(line)
    i += 1

for a in articles:
    a["text"] = "\n".join(a.pop("lines")).strip()

with open("articles.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

print("Статей:", len(articles))
print("--- Статьи про сроки:")
for a in articles:
    if "срок" in a["title"].lower():
        print(a["number"], a["title"])

print("--- Глава статьи 11:", [a["chapter"] for a in articles if a["number"] == "11"])

for num in ["11", "39"]:
    a = next(x for x in articles if x["number"] == num)
    k = a["text"].find("Сноска")
    print("=====", num, "пример сноски:")
    print(a["text"][k:k + 600] if k != -1 else "нет сноски")