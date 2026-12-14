from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

BLANK = "________"

LAW_FULL = ("Закона Республики Казахстан от 2 апреля 2010 года № 261-IV "
            "«Об исполнительном производстве и статусе судебных исполнителей» "
            "(далее – Закон)")

REQUIRED = {
    "office": "Название конторы",
    "address": "Адрес конторы",
    "proc_no": "Номер исполнительного производства",
    "position": "Должность",
    "fio": "Фамилия и инициалы",
    "doc_type": "Вид исполнительного документа",
    "doc_no": "Номер исполнительного документа",
    "issuer": "Кем выдан исполнительный документ",
    "creditor": "Взыскатель",
    "debtor": "Должник",
    "subject": "Что и сколько взыскивается",
}


def v(text):
    text = (text or "").strip()
    return text if text else BLANK


def dot(text):
    """Добавляет точку в конце, если её там ещё нет."""
    text = v(text)
    return text if text.endswith(".") else text + "."


def fmt_date(d):
    return d.strftime("%d.%m.%Y")


def check_required(data):
    missing = [name for key, name in REQUIRED.items()
               if not (data.get(key) or "").strip()]
    if data.get("mode") == "specific" and not (data.get("property") or "").strip():
        missing.append("Описание имущества")
    return missing


def build_blocks(d):
    """Собирает документ как список пар (вид абзаца, текст)."""
    b = []
    b.append(("left", f"{v(d['office'])}\n{v(d['address'])}"))
    b.append(("title", "ПОСТАНОВЛЕНИЕ"))
    b.append(("center", "о наложении ареста на имущество должника"))
    b.append(("left", f"Дата вынесения: {fmt_date(d['date'])}\n"
                      f"Исполнительное производство № {v(d['proc_no'])}"))

    b.append(("bold", "Основания:"))
    b.append(("justify",
              f"Исполнительное производство № {v(d['proc_no'])} находится в "
              f"производстве судебного исполнителя на основании исполнительного "
              f"документа: {v(d['doc_type'])} № {v(d['doc_no'])} от "
              f"{fmt_date(d['doc_date'])}.\n"
              f"Орган, выдавший документ: {dot(d['issuer'])}\n"
              f"Взыскатель: {dot(d['creditor'])}\n"
              f"Должник: {dot(d['debtor'])}\n"
              f"Предмет взыскания: {dot(d['subject'])}"))
    b.append(("justify",
              f"В соответствии с пунктом 1 статьи 62 {LAW_FULL}, судебный "
              f"исполнитель в целях обеспечения исполнения исполнительного "
              f"документа обязан наложить арест на имущество должника и вправе "
              f"наложить арест на все принадлежащее должнику имущество, "
              f"соразмерное взыскиваемой сумме. Арест имущества состоит в "
              f"запрете на распоряжение этим имуществом (пункт 2 статьи 62 "
              f"Закона). Принадлежность имущества должнику и имеющееся на нем "
              f"обременение выясняются в порядке, предусмотренном пунктом 1 "
              f"статьи 63 Закона."))

    b.append(("bold", "ПОСТАНОВИЛ:"))
    items = []
    if d["mode"] == "specific":
        items.append(f"Наложить арест на имущество должника ({v(d['debtor'])}): "
                     f"{dot(d['property'])}")
    else:
        items.append(f"Наложить арест на имущество должника ({v(d['debtor'])}) "
                     f"в пределах суммы взыскания: {v(d['subject'])}.")
    items.append("Запретить должнику распоряжаться арестованным имуществом "
                 "(пункт 2 статьи 62 Закона).")
    if d.get("money"):
        banks = (d.get("banks") or "").strip()
        tail = f", в том числе: {banks}" if banks else ""
        items.append("Запретить должнику пользоваться и распоряжаться "
                     "денежными суммами, находящимися в банках и иных "
                     f"организациях, осуществляющих отдельные виды банковских "
                     f"операций{tail} (пункт 2 статьи 62 Закона).")
    if (d.get("reg_body") or "").strip():
        items.append(f"Направить настоящее постановление в орган, "
                     f"осуществляющий государственную регистрацию имущества: "
                     f"{d['reg_body'].strip()} (пункт 2 статьи 63 Закона).")
    if (d.get("pledgee") or "").strip():
        items.append(f"Известить залогодержателя ({d['pledgee'].strip()}) о "
                     f"наложении ареста на заложенное имущество (пункт 3 "
                     f"статьи 63 Закона).")
    if (d.get("prosecutor") or "").strip():
        items.append(f"Арест налагается с санкции прокурора "
                     f"({d['prosecutor'].strip()}) (пункт 1 статьи 62 Закона).")
    for i, text in enumerate(items, 1):
        b.append(("justify", f"{i}. {text}"))

    b.append(("justify",
              "Постановление вступает в силу со дня его вынесения и подлежит "
              "обязательному исполнению (пункт 5 статьи 10 Закона)."))
    b.append(("bold", "Порядок обжалования:"))
    b.append(("justify",
              "Постановление может быть обжаловано в суд в течение десяти "
              "рабочих дней в порядке, установленном законодательством "
              "Республики Казахстан об административном судопроизводстве "
              "(пункт 5 статьи 10 Закона)."))
    b.append(("left", f"{v(d['position'])}      ________________      "
                      f"{v(d['fio'])}"))
    b.append(("note",
              "Служебная пометка (удалить перед использованием): проект "
              "подготовлен автоматически по перечню обязательных реквизитов "
              "пункта 2 статьи 10 Закона. Это не типовая форма, которую "
              "утверждает уполномоченный орган (пункт 6 статьи 10 Закона). "
              "Проверьте текст и приведите его в соответствие с утвержденной "
              "формой. Убедитесь, что арестуемое имущество не относится к "
              "имуществу, на которое наложение ареста не допускается "
              "(пункт 3 статьи 62 Закона)."))
    return b


def blocks_to_text(blocks):
    return "\n\n".join(text for _, text in blocks)


def build_docx(blocks):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    for kind, text in blocks:
        p = doc.add_paragraph()
        run = p.add_run(text)
        if kind == "title":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run.bold = True
            run.font.size = Pt(14)
        elif kind == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run.bold = True
        elif kind == "bold":
            run.bold = True
        elif kind == "justify":
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif kind == "note":
            run.italic = True
            run.font.size = Pt(9)

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()