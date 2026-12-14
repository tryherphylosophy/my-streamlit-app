import json

with open("articles.json", encoding="utf-8") as f:
    articles = json.load(f)

numbers = [a["number"] for a in articles]

with_dash = [n for n in numbers if "-" in n]
print("Статей с дефисом:", len(with_dash))
print(with_dash)

repeats = {n for n in numbers if numbers.count(n) > 1}
print("Повторяются:", repeats)

main_numbers = {int(n.split("-")[0]) for n in numbers}
missing = [i for i in range(1, 176) if i not in main_numbers]
print("Пропущенные номера:", missing)