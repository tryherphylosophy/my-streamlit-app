from anthropic import Anthropic
from retrieval import retrieve
from cost_guard import check, add, total

client = Anthropic()  # ключ берётся из ANTHROPIC_API_KEY

SYSTEM = """Ты помощник частного судебного исполнителя в Республике Казахстан.
Отвечай ТОЛЬКО на основе статей закона, которые даны в блоке <статьи>.
Правила:
1. Не используй знания вне этих статей. Не выдумывай номера статей, сроки и суммы.
2. Отвечай коротко: от 2 до 4 предложений или список не длиннее 4 пунктов. Отвечай только на заданный вопрос, без дополнительных сведений.
3. После утверждений указывай источник в скобках, например (ст. 11, п. 1).
4. Если в статьях нет ответа на вопрос, напиши только: «В найденных статьях ответа нет. Проверьте текст закона или обратитесь к специалисту.»
5. В конце добавь короткую строку: «Проверьте по тексту закона.»"""

def ask(question):
    check()
    arts = retrieve(question, top=5)
    context = "\n\n".join(
        f'<статья номер="{a["number"]}" название="{a["title"]}">\n{a["text"][:6000]}\n</статья>'
        for a in arts
    )
    resp = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=3000,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": f"<статьи>\n{context}\n</статьи>\n\nВопрос: {question}",
        }],
    )
    u = resp.usage
    cost = u.input_tokens / 1e6 * 0.10 + u.output_tokens / 1e6 * 0.50
    add(cost)
    print(f"[токенов: {u.input_tokens} + {u.output_tokens}, ${cost:.4f}, всего потрачено ${total():.3f}]")
    text = "".join(b.text for b in resp.content if b.type == "text")
    if resp.stop_reason == "max_tokens":
        text += "\n[ВНИМАНИЕ: ответ обрезан, не хватило лимита длины]"
    if not text:
        text = f"[Нет текстового ответа, причина остановки: {resp.stop_reason}]"
    return text, arts

if __name__ == "__main__":
    tests = [
        "Какой срок есть у взыскателя, чтобы предъявить исполнительный лист",
        "Можно ли арестовать банковский счёт должника",
        "Какие налоги платит индивидуальный предприниматель на упрощёнке",
    ]
    for q in tests:
        answer, arts = ask(q)
        print("=" * 70)
        print("ВОПРОС:", q)
        print(answer)
        print("Найденные статьи:", [a["number"] for a in arts])