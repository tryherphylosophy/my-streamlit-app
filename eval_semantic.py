import json
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/multilingual-e5-small")
emb = np.load("emb.npy")
with open("meta.json", encoding="utf-8") as f:
    meta = json.load(f)
with open("eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)


def search_sem(q, top=5):
    qv = model.encode("query: " + q, normalize_embeddings=True)
    scores = emb @ qv
    best = {}
    for s, m in zip(scores, meta):
        n = m["number"]
        if n not in best or s > best[n]:
            best[n] = s
    ranked = sorted(best.items(), key=lambda x: x[1], reverse=True)[:top]
    return [n for n, _ in ranked]


hits = 0
for item in questions:
    found = search_sem(item["question"])
    ok = any(n in found for n in item["correct"])
    hits += ok
    print("[OK]  " if ok else "[МИМО]", item["question"])
    if not ok:
        print("       ожидали:", item["correct"], "| нашли:", found)

print(f"Поиск по смыслу, попаданий: {hits} из {len(questions)}")