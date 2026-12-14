import json
import re

with open("articles_final.json", encoding="utf-8") as f:
    articles = [a for a in json.load(f) if not a["repealed"]]


def stems(s):
    words = re.findall(r"[а-яёa-z0-9]+", s.lower())
    return {w[:5] for w in words if len(w) > 3}


def search(question, top=5):
    q = stems(question)
    results = []
    for a in articles:
        title_stems = stems(a["title"])
        text = a["text"].lower()
        score = 0
        for s in q:
            if s in title_stems:
                score += 5
            score += min(text.count(s), 5)
        results.append((score, a))
    results.sort(key=lambda x: x[0], reverse=True)
    return results[:top]