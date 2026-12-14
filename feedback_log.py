import json
import os
import uuid
from datetime import datetime

FILE = "feedback_log.jsonl"


def new_id():
    return uuid.uuid4().hex[:12]


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _append(entry):
    with open(FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def log_answer(qid, question, answer, articles, refused):
    _append({"type": "answer", "id": qid, "time": _now(), "question": question,
             "answer": answer, "articles": articles, "refused": refused})


def log_rating(qid, rating, comment=""):
    """rating: 'up' или 'down'"""
    _append({"type": "rating", "id": qid, "time": _now(),
             "rating": rating, "comment": comment})


def load_records():
    """Склеивает записи об ответах и оценках в один список."""
    if not os.path.exists(FILE):
        return []
    records = {}
    with open(FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            r = records.setdefault(
                e["id"], {"id": e["id"], "rating": None, "comment": ""})
            if e["type"] == "answer":
                r.update(time=e["time"], question=e["question"],
                         answer=e["answer"], articles=e["articles"],
                         refused=e["refused"])
            elif e["type"] == "rating":
                r["rating"] = e["rating"]
                r["comment"] = e.get("comment", "")
    done = [r for r in records.values() if "question" in r]
    return sorted(done, key=lambda r: r["time"], reverse=True)