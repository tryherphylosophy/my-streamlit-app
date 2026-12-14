import hmac
import os

import streamlit as st


def _password():
    try:
        return st.secrets["APP_PASSWORD"]
    except Exception:
        return os.environ.get("APP_PASSWORD")


def require_login():
    pw = _password()
    if not pw:  # пароль не задан (запуск на своём компьютере)
        return
    if st.session_state.get("auth_ok"):
        return
    st.title("🔒 Вход")
    entered = st.text_input("Пароль", type="password")
    if st.button("Войти"):
        if hmac.compare_digest(entered, pw):
            st.session_state["auth_ok"] = True
            st.rerun()
        else:
            st.error("Неверный пароль")
    st.stop()