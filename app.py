import streamlit as st

from answer import ask
from feedback_log import log_answer, log_rating, new_id

st.set_page_config(page_title="Помощник ЧСИ", page_icon="⚖️")
from pathlib import Path

css_file = Path("style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
pages = st.navigation([
    st.Page("home.py", title="Помощник ЧСИ", icon="⚖️", default=True),
    st.Page("pages/1_Postanovlenie.py", title="Постановление об аресте", icon="📄"),
    st.Page("pages/sroki.py", title="Калькулятор сроков", icon="🗓️"),
    st.Page("pages/journal.py", title="Журнал", icon="📒"),
])
pages.run()
