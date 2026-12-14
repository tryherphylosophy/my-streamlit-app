import json

FILE = "spent.json"
LIMIT = 2.0


def total():
    try:
        with open(FILE) as f:
            return json.load(f)["spent"]
    except (FileNotFoundError, ValueError, KeyError):
        return 0.0


def check():
    if total() >= LIMIT:
        raise SystemExit(
            f"Достигнут лимит {LIMIT}$. Проверьте расход на сайте "
            "и только потом поднимите LIMIT вручную."
        )


def add(cost):
    new_total = total() + cost
    with open(FILE, "w") as f:
        json.dump({"spent": new_total}, f)