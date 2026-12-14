import json
import numpy as np
from sentence_transformers import SentenceTransformer

with open("articles_final.json", encoding="utf-8") as f:
    articles = [a for a in json.load(f) if not a["repealed"]]


def make_chunks(text, limit=1000):
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks, current = [], ""
    for p in paragraphs:
        if current and len(current) + len(p) > limit:
            chunks.append(current)
            current = p
        else:
            current = (current + " " + p).strip()
    if current:
        chunks.append(current)
    return chunks


texts, meta = [], []
for a in articles:
    for chunk in make_chunks(a["text"]):
        texts.append(f"passage: {a['title']}. {chunk}")
        meta.append({"number": a["number"], "title": a["title"]})

print("Кусков текста:", len(texts))

model = SentenceTransformer("intfloat/multilingual-e5-small")
emb = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

np.save("emb.npy", emb)
with open("meta.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False)

print("Готово. Сохранено в emb.npy и meta.json")