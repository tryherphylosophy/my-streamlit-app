import json

with open("articles.json", encoding="utf-8") as f:
    articles = json.load(f)

# 1. Сколько статей содержат служебные пометки
print("Статей со словом «Сноска»:", sum("Сноска" in a["text"] for a in articles))

# 2. Самый простой поиск: статьи, где в названии есть слово «срок»
print("--- Статьи со словом «срок» в названии:")
found = []
for a in articles:
    if "срок" in a["title"].lower():
        print(a["number"], a["title"])
        found.append(a)

# 3. Покажем начало первой найденной статьи
if found:
    print("--- Начало статьи", found[0]["number"])
    print(found[0]["text"][:800])