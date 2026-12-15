from datetime import date

import streamlit as st

from deadlines import (CATEGORIES, EXEC_TYPES, execution_deadline,
                       presentation_deadline)

DAYS = ["понедельник", "вторник", "среда", "четверг", "пятница",
        "суббота", "воскресенье"]


def fmt(d):
    return f"{d.strftime('%d.%m.%Y')} ({DAYS[d.weekday()]})"


def remaining(last_day):
    left = (last_day - date.today()).days
    if left > 0:
        st.success(f"До этой даты осталось дней: {left}")
    elif left == 0:
        st.warning("Эта дата сегодня.")
    else:
        st.error(f"По расчёту эта дата прошла {-left} дн. назад.")
    return left


st.set_page_config(page_title="Калькулятор сроков", page_icon="🗓️")
from pathlib import Path

css_file = Path("style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

from auth import require_login
require_login()
st.title("Калькулятор сроков")
st.warning(
    "Это ориентир, а не юридическое заключение. Калькулятор не учитывает "
    "праздничные и перенесённые дни, перерыв срока (ст. 12), восстановление "
    "пропущенного срока (ст. 13) и другие особые случаи. Важные даты "
    "проверяйте по тексту закона."
)

tab1, tab2 = st.tabs(["Срок предъявления документа (ст. 11)",
                      "Срок исполнения производства (ст. 39)"])

with tab1:
    cat = st.selectbox("Вид исполнительного документа", list(CATEGORIES))
    info = CATEGORIES[cat]
    start = st.date_input(info["from_label"], value=date.today(),
                          format="DD.MM.YYYY", key="pres_start")
    res = presentation_deadline(cat, start)

    st.write(f"Срок предъявления: **{res['years']} г.** ({res['ref']}).")
    st.write(f"Срок начинает идти: **{fmt(res['first_day'])}**.")
    st.metric("Последний день предъявления (ориентир)", fmt(res["last_day"]))
    left = remaining(res["last_day"])
    if left < 0:
        st.info("Если срок пропущен, его можно восстановить через суд при "
                "уважительных причинах (ст. 13).")

    if res["earliest"]:
        st.write(f"Не ранее (через 5 рабочих дней): **{fmt(res['earliest'])}**. "
                 "Это ограничение не применяется к документам, подлежащим "
                 "немедленному исполнению (ст. 11, п. 1-1).")

    st.caption(
        "Для периодических платежей (алименты и др.) документ сохраняет силу "
        "на весь период платежей, срок считается по каждому платежу отдельно "
        "(ст. 11, п. 3). В списке нет некоторых документов (например, штрафы "
        "по уголовным делам, где срок зависит от тяжести преступления): "
        "смотрите полный перечень в п. 1 статьи 11."
    )

with tab2:
    kind = st.selectbox("Вид документа по срокам исполнения", list(EXEC_TYPES))
    start2 = st.date_input("Дата возбуждения исполнительного производства",
                           value=date.today(), format="DD.MM.YYYY",
                           key="exec_start")
    agreed = None
    if EXEC_TYPES[kind][0] is None:
        agreed = st.slider("Срок по соглашению, месяцев", 1, 6, 6)
    excluded = st.number_input(
        "Сколько дней не включается в срок (приостановление, отсрочка, "
        "обжалование и др., ст. 39, п. 4)", min_value=0, value=0, step=1)

    res2 = execution_deadline(kind, start2, excluded, agreed)
    st.write(f"Срок: **{res2['months']} мес.** ({res2['ref']}).")
    st.write(f"Без учёта исключаемых дней: **{fmt(res2['base'])}**.")
    st.metric("Срок окончания исполнения (ориентир)", fmt(res2["final"]))
    remaining(res2["final"])
    st.caption(
        "Двухмесячный срок не применяется к документам о взыскании "
        "периодических платежей и о порядке общения с ребёнком, а также там, "
        "где законами установлены иные сроки (ст. 39, п. 1)."
    )
