"""Расчёт сроков по статьям 11 и 39 Закона РК «Об исполнительном производстве
и статусе судебных исполнителей». Это ориентир, а не юридическое заключение."""

import calendar
from datetime import date, timedelta


def add_months(d, n):
    """Прибавляет n месяцев; если такого числа нет (31 февраля), берёт последний день месяца."""
    total = d.month - 1 + n
    year = d.year + total // 12
    month = total % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def add_workdays(d, n):
    """Прибавляет n рабочих дней (понедельник-пятница). Праздники не учитываются."""
    cur = d
    while n > 0:
        cur += timedelta(days=1)
        if cur.weekday() < 5:
            n -= 1
    return cur


# Категории документов из пункта 1 статьи 11 (только те, где правило однозначно).
# years: срок в годах (статья 11, п. 1)
# from_label: от какой даты считается срок (статья 11, п. 2)
# next_day: True, если срок идёт со дня, СЛЕДУЮЩЕГО за этой датой
# early_limit: действует ли ограничение «не ранее 5 рабочих дней» (п. 1-1)
CATEGORIES = {
    "Судебный приказ или исполнительный лист по судебному акту (имущественное взыскание)": {
        "years": 3,
        "from_label": "Дата вступления судебного акта в законную силу (или окончания отсрочки/рассрочки)",
        "next_day": True,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 1 и п. 2, подп. 1",
    },
    "Исполнительный лист по определению о принудительном исполнении арбитражного решения": {
        "years": 3,
        "from_label": "Дата вступления решения в силу",
        "next_day": True,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 2 и п. 2, подп. 2",
    },
    "Постановление суда по делу об административном правонарушении": {
        "years": 1,
        "from_label": "Дата вынесения постановления",
        "next_day": False,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 3 и п. 2, подп. 3",
    },
    "Постановление органа (должностного лица) по делу об административном правонарушении": {
        "years": 1,
        "from_label": "Дата принятия решения о принудительном исполнении",
        "next_day": True,
        "early_limit": False,
        "ref": "ст. 11, п. 1, подп. 4 и п. 2, подп. 4",
    },
    "Исполнительная надпись": {
        "years": 3,
        "from_label": "Дата выдачи документа",
        "next_day": True,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 6-1 и п. 2, подп. 5",
    },
    "Постановление частного судебного исполнителя об утверждении сумм оплаты его деятельности": {
        "years": 3,
        "from_label": "Дата выдачи документа",
        "next_day": True,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 9 и п. 2, подп. 5",
    },
    "Предписание о выплате работодателем заработной платы": {
        "years": 3,
        "from_label": "Дата выдачи документа",
        "next_day": True,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 12 и п. 2, подп. 5",
    },
    "Налоговый приказ о взыскании задолженности физического лица": {
        "years": 3,
        "from_label": "Дата выдачи документа",
        "next_day": True,
        "early_limit": True,
        "ref": "ст. 11, п. 1, подп. 13 и п. 2, подп. 5",
    },
}


def presentation_deadline(category, start_date):
    """Срок предъявления исполнительного документа (статья 11)."""
    c = CATEGORIES[category]
    first_day = start_date + timedelta(days=1) if c["next_day"] else start_date
    last_day = add_months(start_date, 12 * c["years"])
    earliest = add_workdays(start_date, 5) if c["early_limit"] else None
    return {
        "years": c["years"],
        "first_day": first_day,
        "last_day": last_day,
        "earliest": earliest,
        "ref": c["ref"],
    }


# Сроки исполнения (статья 39)
EXEC_TYPES = {
    "Обычный документ (2 месяца)": (2, "ст. 39, п. 1"),
    "Снос строений, технологические операции, оценка имущества, экспертиза, реализация или розыск имущества (4 месяца)": (4, "ст. 39, п. 2"),
    "Срок оговорён письменно между взыскателем и частным судебным исполнителем (до 6 месяцев)": (None, "ст. 39, п. 3"),
}


def execution_deadline(kind, start_date, excluded_days=0, agreed_months=None):
    """Срок окончания исполнительного производства (статья 39)."""
    months, ref = EXEC_TYPES[kind]
    if months is None:
        months = min(max(int(agreed_months or 1), 1), 6)
    base = add_months(start_date, months)
    final = base + timedelta(days=max(int(excluded_days), 0))
    return {"months": months, "base": base, "final": final, "ref": ref}