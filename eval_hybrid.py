import json
import numpy as np
from sentence_transformers import SentenceTransformer
from search_lib import search

model = SentenceTransformer("intfloat/multilingual-e5-small")
emb = np.load("emb.npy")
with open("meta.json", encoding="utf-8") as f:
    meta = json.load(f)
with open("eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)


def rank_words(q):
    return [a["number"] for s, a in search(q, top=1000)]


def rank_meaning(q):
    qv = model.encode("query: " + q, normalize_embeddings=True)
    scores = emb @ qv
    best = {}
    for s, m in zip(scores, meta):
        n = m["number"]
        if n not in best or s > best[n]:
            best[n] = s
    return [n for n, _ in sorted(best.items(), key=lambda x: -x[1])]


def rank_hybrid(q, k=60):
    points = {}
    for ranking in (rank_words(q), rank_meaning(q)):
        for place, n in enumerate(ranking):
            points[n] = points.get(n, 0) + 1 / (k + place + 1)
    return [n for n, _ in sorted(points.items(), key=lambda x: -x[1])]


methods = {
    "по словам": rank_words,
    "по смыслу": rank_meaning,
    "объединённый": rank_hybrid,
}

for top in (3, 5):
    print(f"--- Правильная статья в первых {top}:")
    for name, fn in methods.items():
        hits = sum(
            any(n in fn(item["question"])[:top] for n in item["correct"])
            for item in questions
        )
        print(f"  {name}: {hits} из {len(questions)}")

print("--- Промахи объединённого поиска (первые 5):")
for item in questions:
    found = rank_hybrid(item["question"])[:5]
    if not any(n in found for n in item["correct"]):
        print(" ", item["question"])
        print("     ожидали:", item["correct"], "| нашли:", found)