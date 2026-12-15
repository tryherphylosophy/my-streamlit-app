import streamlit as st

from answer import ask
from feedback_log import log_answer, log_rating, new_id

st.set_page_config(page_title="Помощник ЧСИ", page_icon="⚖️")
from pathlib import Path

css_file = Path("style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

from auth import require_login
require_login()
st.title("⚖️ Помощник ЧСИ")
st.caption(
    "Отвечает только по Закону РК «Об исполнительном производстве и статусе "
    "судебных исполнителей» от 02.04.2010 № 261-IV. "
    "Редакция: 20.10.2026"
)
st.warning(
    "Это автоматическая подсказка, а не юридическая консультация. "
    "Ответ нужно сверять с текстом статей, они показаны ниже. "
    "Не вводите персональные данные (ФИО, ИИН) и сведения о реальных делах: "
    "текст вопроса обрабатывается внешним сервисом."
)

with st.form("question_form"):
    question = st.text_input(
        "Ваш вопрос",
        placeholder="Например: какой срок предъявления исполнительного листа?",
    )
    submitted = st.form_submit_button("Найти ответ")

if submitted and question.strip():
    try:
        with st.spinner("Ищу в законе..."):
            text, arts = ask(question.strip())
    except SystemExit as e:
        st.error(str(e))
        st.stop()
    except Exception as e:
        st.error(f"Что-то пошло не так: {e}")
        st.stop()

    qid = new_id()
    refused = "ответа нет" in text.lower()
    log_answer(qid, question.strip(), text, [a["number"] for a in arts], refused)
    st.session_state["last"] = {
        "id": qid, "text": text, "arts": arts, "refused": refused, "rated": None,
    }

last = st.session_state.get("last")
if last:
    text, arts, refused = last["text"], last["arts"], last["refused"]

    if refused:
        st.info("В найденных статьях ответа нет. Проверьте текст закона "
                "или обратитесь к специалисту.")
    else:
        parts = text.split("\n\n")
        if len(text) <= 700 or len(parts) < 2:
            st.markdown(text)
        else:
            st.markdown(parts[0])
            with st.expander("Показать полный ответ"):
                st.markdown("\n\n".join(parts[1:]))

    st.divider()
    if last["rated"] is None:
        st.write("Ответ был полезен?")
        comment = st.text_input("Комментарий (необязательно)", key="fb_comment")
        col1, col2 = st.columns(2)
        if col1.button("👍 Полезно", use_container_width=True):
            log_rating(last["id"], "up", comment)
            last["rated"] = "up"
            st.rerun()
        if col2.button("👎 Не полезно", use_container_width=True):
            log_rating(last["id"], "down", comment)
            last["rated"] = "down"
            st.rerun()
    else:
        st.success("Спасибо за оценку! Она записана в журнал.")

    if refused:
        st.caption("Ниже статьи, которые поиск счёл ближайшими. "
                   "Ответа на ваш вопрос в них не нашлось.")
        title = "Ближайшие статьи (ответа в них нет)"
    else:
        title = "Найденные статьи (проверьте ответ по ним)"

    st.subheader(title)
    for a in arts:
        with st.expander(f"Статья {a['number']}. {a['title']}"):
            if a.get("chapter"):
                st.caption(a["chapter"])
            st.text(a["text"])
