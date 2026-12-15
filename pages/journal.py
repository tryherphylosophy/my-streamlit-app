import pandas as pd
import streamlit as st

from feedback_log import load_records

st.set_page_config(page_title="Журнал", page_icon="📒")
from pathlib import Path

css_file = Path("style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

from auth import require_login
require_login()
st.title("Журнал вопросов и оценок")
# st.caption("Все данные хранятся в файле feedback_log.jsonl на этом компьютере.")

records = load_records()
if not records:
    st.info("Пока нет записей. Задайте вопрос на главной странице.")
    st.stop()

up = sum(r["rating"] == "up" for r in records)
down = sum(r["rating"] == "down" for r in records)
refused = sum(bool(r["refused"]) for r in records)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Вопросов", len(records))
c2.metric("👍", up)
c3.metric("👎", down)
c4.metric("Отказов «ответа нет»", refused)
rated = up + down
if rated:
    st.write(f"Доля полезных среди оценённых: **{round(100 * up / rated)}%** "
             f"({rated} оценок)")

label = {"up": "👍", "down": "👎", None: ""}
table = pd.DataFrame([{
    "Время": r["time"],
    "Вопрос": r["question"],
    "Оценка": label.get(r["rating"], ""),
    "Отказ": "да" if r["refused"] else "",
    "Статьи": ", ".join(r["articles"]),
    "Комментарий": r["comment"],
} for r in records])
st.dataframe(table, use_container_width=True, hide_index=True)

st.download_button("Скачать таблицу (CSV для Excel)",
                   data=table.to_csv(index=False).encode("utf-8-sig"),
                   file_name="zhurnal.csv", mime="text/csv")

bad = [r for r in records if r["rating"] == "down"]
if bad:
    st.subheader("Ответы с оценкой 👎 (разберите, что не так)")
    for r in bad:
        with st.expander(r["question"]):
            st.markdown(r["answer"])
            if r["comment"]:
                st.caption("Комментарий: " + r["comment"])
