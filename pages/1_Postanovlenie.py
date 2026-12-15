import re
from datetime import date

import streamlit as st

from arrest_doc import (blocks_to_text, build_blocks, build_docx,
                        check_required)

st.set_page_config(page_title="Постановление об аресте", page_icon="📄")
from pathlib import Path

css_file = Path("style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

from auth import require_login
require_login()
st.title("Постановление о наложении ареста")
st.info(
    "Данные из этой формы обрабатываются только на вашем компьютере и "
    "не отправляются в нейросеть."
)
st.warning(
    "Это проект по перечню обязательных реквизитов статьи 10 Закона, а не "
    "утвержденная типовая форма. Перед использованием проверьте текст."
)

with st.form("arrest_form"):
    st.subheader("Контора и исполнитель")
    office = st.text_input("Название конторы")
    address = st.text_input("Адрес конторы")
    position = st.text_input("Должность", value="Частный судебный исполнитель")
    fio = st.text_input("Фамилия и инициалы исполнителя", placeholder="Иванов А.А.")
    doc_date_issued = st.date_input("Дата вынесения постановления", value=date.today())

    st.subheader("Исполнительное производство")
    proc_no = st.text_input("Номер исполнительного производства")
    doc_type = st.text_input("Вид исполнительного документа", value="исполнительный лист")
    doc_no = st.text_input("Номер исполнительного документа")
    doc_date = st.date_input("Дата исполнительного документа", value=date.today())
    issuer = st.text_input("Орган, выдавший исполнительный документ")
    creditor = st.text_input("Взыскатель")
    debtor = st.text_input("Должник")
    subject = st.text_input("Что и сколько взыскивается", placeholder="1 000 000 тенге")

    st.subheader("Имущество")
    mode_label = st.radio(
        "На что налагается арест",
        ["В пределах суммы взыскания", "На конкретное имущество"],
    )
    prop = st.text_area("Описание имущества (только если арест на конкретное имущество)")
    money = st.checkbox("Запретить должнику пользоваться деньгами в банках")
    banks = st.text_input("Банки (необязательно)")

    st.subheader("Если применимо (можно оставить пустым)")
    reg_body = st.text_input(
        "Орган регистрации (для имущества с регистрацией: недвижимость, транспорт)"
    )
    pledgee = st.text_input("Залогодержатель (если имущество в залоге)")
    prosecutor = st.text_input("Санкция прокурора (номер и дата, если нужна по закону)")

    submitted = st.form_submit_button("Подготовить проект")

if submitted:
    data = {
        "office": office, "address": address, "position": position,
        "fio": fio, "date": doc_date_issued, "proc_no": proc_no,
        "doc_type": doc_type, "doc_no": doc_no, "doc_date": doc_date,
        "issuer": issuer, "creditor": creditor, "debtor": debtor,
        "subject": subject,
        "mode": "specific" if mode_label == "На конкретное имущество" else "sum",
        "property": prop, "money": money, "banks": banks,
        "reg_body": reg_body, "pledgee": pledgee, "prosecutor": prosecutor,
    }
    missing = check_required(data)
    if missing:
        st.session_state.pop("arrest_blocks", None)
        st.error("Заполните обязательные поля: " + ", ".join(missing))
    else:
        st.session_state["arrest_blocks"] = build_blocks(data)

blocks = st.session_state.get("arrest_blocks")
if blocks:
    st.subheader("Проект документа")
    st.text_area(
        "Текст документа",
        value=blocks_to_text(blocks),
        height=500,
        disabled=True,
        label_visibility="collapsed",
    )
    name = st.text_input("Название файла (без .docx)", value="Постановление об аресте")
    safe_name = re.sub(r'[\\/:*?"<>|]', "", name).strip() or "Постановление"
    st.download_button(
        "Скачать в Word (.docx)",
        data=build_docx(blocks),
        file_name=f"{safe_name}.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
