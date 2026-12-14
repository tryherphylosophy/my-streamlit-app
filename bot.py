import asyncio
import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatAction, ParseMode
from telegram.error import BadRequest
from telegram.ext import (Application, CallbackQueryHandler, CommandHandler,
                          ContextTypes, MessageHandler, filters)

from answer import ask
from bot_utils import (RateLimiter, make_view, parse_ids, split_text,
                       to_html)
from feedback_log import log_answer, log_rating, new_id

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
ALLOWED = parse_ids(os.environ.get("ALLOWED_IDS", ""))
LIMITER = RateLimiter(limit=10, per_seconds=3600)  # 10 вопросов в час на человека
MAX_SAVED = 300
LOCK = asyncio.Lock()

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

START_TEXT = (
    "⚖️ <b>Помощник ЧСИ</b>\n\n"
    "Задайте вопрос по Закону РК «Об исполнительном производстве и статусе "
    "судебных исполнителей» от 02.04.2010 № 261-IV, и я отвечу по тексту "
    "закона со ссылками на статьи.\n\n"
    "⚠️ Это автоматическая подсказка, а не юридическая консультация. "
    "Ответ нужно сверять с текстом статей (кнопки «ст. ...» под ответом).\n\n"
    "🔒 Не пишите персональные данные (ФИО, ИИН) и сведения о реальных делах: "
    "вопрос обрабатывается внешними сервисами (Telegram и нейросеть).\n\n"
    "Команды: /help, /id"
)

HELP_TEXT = (
    "Просто напишите вопрос обычными словами, например:\n"
    "• Какой срок предъявления исполнительного листа?\n"
    "• Можно ли арестовать банковский счёт должника?\n\n"
    "Под ответом есть кнопки: «ст. N» показывает текст статьи, 👍/👎 оценка ответа.\n"
    "Если в законе нет ответа, я так и скажу.\n"
    f"Лимит: {LIMITER.limit} вопросов в час."
)


class LimitReached(Exception):
    pass


def safe_ask(question):
    """Вызов нейросети; превращает SystemExit (лимит расхода) в обычную ошибку."""
    try:
        return ask(question)
    except SystemExit as e:
        raise LimitReached(str(e))


def is_allowed(user_id):
    return not ALLOWED or user_id in ALLOWED


def keyboard(qid, entry):
    rows = []
    if not entry["refused"]:
        if entry["collapsible"] and not entry["expanded"]:
            rows.append([InlineKeyboardButton(
                "Показать полностью", callback_data=f"full:{qid}:x")])
        btns = [InlineKeyboardButton(f"ст. {a['number']}",
                                     callback_data=f"art:{qid}:{i}")
                for i, a in enumerate(entry["arts"])]
        for i in range(0, len(btns), 4):
            rows.append(btns[i:i + 4])
    if entry["rated"] is None:
        rows.append([
            InlineKeyboardButton("👍 Полезно", callback_data=f"fb:{qid}:up"),
            InlineKeyboardButton("👎 Не полезно", callback_data=f"fb:{qid}:down"),
        ])
    return InlineKeyboardMarkup(rows) if rows else None


def message_html(entry):
    if entry["refused"]:
        return ("В найденных статьях ответа нет. Проверьте текст закона "
                "или обратитесь к специалисту.")
    shown, _ = make_view(entry["text"], entry["expanded"])
    return (to_html(shown) + "\n\n<i>Подсказка, а не юридическая "
            "консультация. Сверьте с текстом статей (кнопки «ст. ...»).</i>")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(START_TEXT, parse_mode=ParseMode.HTML)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Ваш Telegram ID: {update.effective_user.id}")


async def on_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text(
            "Этот бот закрыт для личного использования. "
            f"Ваш ID: {user_id}")
        return

    question = (update.message.text or "").strip()
    if len(question) < 5:
        await update.message.reply_text("Напишите вопрос полностью, пожалуйста.")
        return
    if len(question) > 500:
        await update.message.reply_text(
            "Вопрос слишком длинный. Сократите его до 500 символов.")
        return

    ok, wait_min = LIMITER.allow(user_id)
    if not ok:
        await update.message.reply_text(
            f"Лимит вопросов исчерпан. Попробуйте через {wait_min} мин.")
        return

    await update.effective_chat.send_action(ChatAction.TYPING)
    note = await update.message.reply_text("Ищу в законе...")
    try:
        async with LOCK:
            text, arts = await asyncio.to_thread(safe_ask, question)
    except LimitReached as e:
        await note.edit_text(str(e))
        return
    except Exception:
        logging.exception("Ошибка при ответе на вопрос")
        await note.edit_text("Что-то пошло не так. Попробуйте ещё раз позже.")
        return

    qid = new_id()
    refused = "ответа нет" in text.lower()
    log_answer(qid, question, text, [a["number"] for a in arts], refused)

    _, collapsible = make_view(text, False)
    entry = {"user_id": user_id, "text": text, "arts": arts, "refused": refused,
             "rated": None, "expanded": False, "collapsible": collapsible}
    store = context.bot_data.setdefault("answers", {})
    store[qid] = entry
    while len(store) > MAX_SAVED:
        store.pop(next(iter(store)))

    await note.delete()
    body = message_html(entry)
    try:
        if len(body) > 4000:
            raise BadRequest("слишком длинно")
        await update.message.reply_text(
            body, parse_mode=ParseMode.HTML, reply_markup=keyboard(qid, entry))
    except BadRequest:
        await update.message.reply_text(
            text[:4000], reply_markup=keyboard(qid, entry))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    try:
        kind, qid, arg = query.data.split(":")
    except ValueError:
        await query.answer()
        return

    entry = context.bot_data.get("answers", {}).get(qid)
    if entry is None:
        await query.answer("Эти данные уже недоступны. Задайте вопрос заново.",
                           show_alert=True)
        return
    if entry["user_id"] != query.from_user.id:
        await query.answer("Это чужой вопрос.")
        return

    if kind == "full":
        entry["expanded"] = True
        try:
            await query.edit_message_text(
                message_html(entry), parse_mode=ParseMode.HTML,
                reply_markup=keyboard(qid, entry))
        except BadRequest:
            pass
        await query.answer()

    elif kind == "fb":
        if entry["rated"]:
            await query.answer("Вы уже оценили этот ответ.")
            return
        log_rating(qid, arg, "")
        entry["rated"] = arg
        try:
            await query.edit_message_reply_markup(reply_markup=keyboard(qid, entry))
        except BadRequest:
            pass
        await query.answer("Спасибо за оценку!")

    elif kind == "art":
        await query.answer()
        a = entry["arts"][int(arg)]
        header = f"Статья {a['number']}. {a['title']}"
        if a.get("chapter"):
            header += f"\n{a['chapter']}"
        chunks = split_text(header + "\n\n" + a["text"], 3900)
        for chunk in chunks[:3]:
            await context.bot.send_message(query.message.chat_id, chunk)
        if len(chunks) > 3:
            await context.bot.send_message(
                query.message.chat_id,
                "(Текст статьи сокращён. Полный текст смотрите в законе.)")


async def on_error(update, context: ContextTypes.DEFAULT_TYPE):
    logging.error("Ошибка бота", exc_info=context.error)


def main():
    if not TOKEN:
        print("Не найдена переменная TELEGRAM_BOT_TOKEN. "
              "Выполните setx TELEGRAM_BOT_TOKEN \"ваш_токен\" и перезапустите PyCharm.")
        return
    if not ALLOWED:
        print("ВНИМАНИЕ: список ALLOWED_IDS пуст, бот открыт для всех, "
              "кто знает его имя. Это может тратить ваш баланс.")

    app = (Application.builder().token(TOKEN)
           .concurrent_updates(True).build())
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("id", my_id))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, on_question))
    app.add_error_handler(on_error)
    print("Бот запущен. Остановить: кнопка Stop в PyCharm или Ctrl+C.")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()