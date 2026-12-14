import json
import numpy as np
from sentence_transformers import SentenceTransformer
from search_lib import search, articles

model = SentenceTransformer("intfloat/multilingual-e5-small")
emb = np.load("emb.npy")
with open("meta.json", encoding="utf-8") as f:
    meta = json.load(f)
by_number = {a["number"]: a for a in articles}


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


def retrieve(q, top=5, k=60):
    points = {}
    for ranking in (rank_words(q), rank_meaning(q)):
        for place, n in enumerate(ranking):
            points[n] = points.get(n, 0) + 1 / (k + place + 1)
    ranked = [n for n, _ in sorted(points.items(), key=lambda x: -x[1])][:top]
    return [by_number[n] for n in ranked]