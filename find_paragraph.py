import json
import re

with open("articles_clean.json", encoding="utf-8") as f:
    articles = json.load(f)

for a in articles:
    m = re.search(r"^Параграф\s+\d+\..*$", a["text"], re.MULTILINE)
    if m:
        print("Статья", a["number"], a["title"])
        k = m.start()
        print(a["text"][max(0, k - 200):k + 300])