"""Вспомогательные функции для Телеграм-бота (без зависимости от telegram)."""

import html
import re
import time
from collections import deque


def to_html(text):
    """Превращает ответ нейросети в безопасный HTML для Телеграма."""
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t, flags=re.S)
    t = re.sub(r"^\s*[-*] ", "• ", t, flags=re.M)
    return t


def split_text(text, size=3800):
    """Режет длинный текст на части (в Телеграме лимит 4096 символов)."""
    parts = []
    while len(text) > size:
        cut = text.rfind("\n", 0, size)
        if cut < size // 2:
            cut = size
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    if text:
        parts.append(text)
    return parts


def parse_ids(value):
    ids = set()
    for x in (value or "").replace(";", ",").split(","):
        x = x.strip()
        if x.isdigit():
            ids.add(int(x))
    return ids


def make_view(text, expanded):
    """Возвращает (что показать, можно ли свернуть). Длинный ответ сначала
    показывается одним абзацем, остальное по кнопке."""
    parts = text.split("\n\n")
    collapsible = len(text) > 700 and len(parts) >= 2
    shown = text if (expanded or not collapsible) else parts[0]
    return shown, collapsible


class RateLimiter:
    """Не больше `limit` вопросов от одного человека за `per_seconds` секунд."""

    def __init__(self, limit=10, per_seconds=3600):
        self.limit = limit
        self.per = per_seconds
        self.hits = {}

    def allow(self, user_id, now=None):
        now = time.time() if now is None else now
        q = self.hits.setdefault(user_id, deque())
        while q and now - q[0] > self.per:
            q.popleft()
        if len(q) >= self.limit:
            wait_min = int((self.per - (now - q[0])) // 60) + 1
            return False, wait_min
        q.append(now)
        return True, 0