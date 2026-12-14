import json
import re

with open("articles.json", encoding="utf-8") as f:
    articles = json.load(f)

MAX_NOTE_LINES = 60
hit_cap = 0
par_re = re.compile(r"^Параграф\s+\d+\.")


def split_notes(text):
    global hit_cap
    lines = text.split("\n")
    clean, notes = [], []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("Сноска") or line.startswith("Примечание РЦПИ"):
            note = [line]
            while (not note[-1].rstrip().endswith(".")
                   and i + 1 < len(lines) and len(note) < MAX_NOTE_LINES):
                i += 1
                note.append(lines[i])
            if len(note) >= MAX_NOTE_LINES:
                hit_cap += 1
            notes.append(" ".join(l.strip() for l in note))
        else:
            clean.append(line)
        i += 1
    return "\n".join(clean).strip(), notes


current_par = ""
pending_par = ""
last_chapter = None

for a in articles:
    if a["chapter"] != last_chapter:
        current_par = ""
        last_chapter = a["chapter"]
    if pending_par:
        current_par = pending_par
        pending_par = ""
    a["paragraph"] = current_par

    # 1. убираем номера страниц вида "11 / 134"
    text = re.sub(r"^\s*\d+ / \d+\s*$", "", a["text"], flags=re.MULTILINE)

    # 2. выносим сноски
    text, notes = split_notes(text)

    # 3. заголовок параграфа в конце текста относится к СЛЕДУЮЩЕЙ статье
    lines = text.split("\n")
    for k in range(len(lines) - 1, max(len(lines) - 4, -1), -1):
        if par_re.match(lines[k]):
            pending_par = " ".join(l.strip() for l in lines[k:])
            text = "\n".join(lines[:k]).strip()
            break

    a["text"] = text
    a["footnotes"] = notes
    a["repealed"] = len(text) < 40 and any(
        ("исключ" in n or "утрат" in n) for n in notes)

with open("articles_clean.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

# ---- проверки ----
print("Статей:", len(articles))
print("Сносок вынесено:", sum(len(a["footnotes"]) for a in articles))
print("Сносок, дошедших до предела строк (возможно, обрезаны):", hit_cap)
print("Номера страниц остались в", sum(
    bool(re.search(r"^\d+ / \d+$", a["text"], re.MULTILINE)) for a in articles),
    "статьях")
print("Заголовок «Параграф» остался в", sum(
    bool(re.search(r"^Параграф\s+\d+\.", a["text"], re.MULTILINE))
    for a in articles), "статьях")

short = [a for a in articles if len(a["text"]) < 40]
print("--- Пустые или очень короткие статьи:", len(short))
for a in short:
    print(a["number"], a["title"][:60], "| исключена:", a["repealed"])
    print("   текст:", repr(a["text"]))
    print("   сноска:", a["footnotes"][0][:250] if a["footnotes"] else "нет")