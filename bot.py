import os
import random
import sqlite3
import logging
from datetime import datetime, timezone

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

# =========================
# إعدادات البوت
# =========================
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/YourChannelUsername").strip()
ADMIN_IDS = {
    int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
}
DB_PATH = os.getenv("DB_PATH", "qudrat_bot.db")

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

WELCOME = (
    "أهلاً بك في بوت مصدرك للقدرات 📚\n\n"
    "تدرّب على الكمي واللفظي، اختبر مستواك، وتابع نتيجتك.\n"
    "اختر من القائمة:"
)

# ملاحظة: هذه عينة تأسيسية قصيرة وليست 500 سؤالاً مزعوماً.
# أضف أسئلة موثوقة من إعدادك عبر أمر /addq أو بتعديل القائمة.
QUESTIONS = [
    {
        "section": "quant",
        "question": "إذا كان 3س = 15، فما قيمة س؟",
        "options": ["3", "5", "12", "45"],
        "answer": 1,
        "explanation": "نقسم الطرفين على 3، إذن س = 15 ÷ 3 = 5.",
        "level": "سهل",
    },
    {
        "section": "quant",
        "question": "مربع محيطه 20 سم، فما مساحته؟",
        "options": ["16 سم²", "20 سم²", "25 سم²", "100 سم²"],
        "answer": 2,
        "explanation": "طول الضلع = 20 ÷ 4 = 5 سم، والمساحة = 5 × 5 = 25 سم².",
        "level": "سهل",
    },
    {
        "section": "quant",
        "question": "ما قيمة 25% من 200؟",
        "options": ["25", "40", "50", "75"],
        "answer": 2,
        "explanation": "25% تساوي الربع، و200 ÷ 4 = 50.",
        "level": "سهل",
    },
    {
        "section": "quant",
        "question": "قطع شخص 120 كم في ساعتين بسرعة ثابتة. ما سرعته؟",
        "options": ["40 كم/س", "50 كم/س", "60 كم/س", "80 كم/س"],
        "answer": 2,
        "explanation": "السرعة = المسافة ÷ الزمن = 120 ÷ 2 = 60 كم/س.",
        "level": "سهل",
    },
    {
        "section": "quant",
        "question": "إذا كان ثمن 4 دفاتر 28 ريالاً، فكم ثمن 7 دفاتر بالسعر نفسه؟",
        "options": ["42", "49", "56", "63"],
        "answer": 1,
        "explanation": "ثمن الدفتر = 28 ÷ 4 = 7 ريالات، وثمن 7 دفاتر = 49 ريالاً.",
        "level": "متوسط",
    },
    {
        "section": "verbal",
        "question": "تناظر لفظي: كتاب : صفحات",
        "options": ["شجرة : أوراق", "قلم : حبر", "سيارة : شارع", "باب : مفتاح"],
        "answer": 0,
        "explanation": "الكتاب يتكوّن من صفحات، والشجرة تتكوّن من أوراق.",
        "level": "سهل",
    },
    {
        "section": "verbal",
        "question": "أكمل: القراءة ____ العقل وتزيد الوعي.",
        "options": ["تهمل", "تثري", "تعطل", "تضعف"],
        "answer": 1,
        "explanation": "كلمة «تثري» تناسب المعنى الإيجابي للجملة.",
        "level": "سهل",
    },
    {
        "section": "verbal",
        "question": "حدد الكلمة غير المناسبة للسياق: النجاح يحتاج إلى الصبر والكسل والمثابرة.",
        "options": ["النجاح", "الصبر", "الكسل", "المثابرة"],
        "answer": 2,
        "explanation": "الكسل لا يتناسب مع الصبر والمثابرة اللازمين للنجاح.",
        "level": "سهل",
    },
    {
        "section": "verbal",
        "question": "تناظر لفظي: عين : رؤية",
        "options": ["أذن : سمع", "يد : مشي", "أنف : كتابة", "قدم : نظر"],
        "answer": 0,
        "explanation": "العين أداة الرؤية، والأذن أداة السمع.",
        "level": "سهل",
    },
    {
        "section": "verbal",
        "question": "ما أقرب معنى لكلمة «وجيز»؟",
        "options": ["طويل", "مختصر", "غامض", "قديم"],
        "answer": 1,
        "explanation": "وجيز تعني مختصر أو قصير.",
        "level": "متوسط",
    },
]

FAQ = [
    ("ما الفرق بين الكمي واللفظي؟",
     "الكمي يقيس مهارات التعامل مع الأعداد والعلاقات الرياضية، واللفظي يقيس مهارات اللغة والفهم والاستدلال."),
    ("هل تكفي التجميعات وحدها؟",
     "الأفضل الجمع بين فهم الأساسيات والتدرب على أسئلة متنوعة؛ لا تعتمد على حفظ الإجابات فقط."),
    ("كيف أراجع أخطائي؟",
     "سجّل السؤال الذي أخطأت فيه، وافهم سبب الخطأ، ثم أعد حله لاحقاً دون النظر إلى الإجابة."),
    ("أين أجد مواعيد التسجيل؟",
     "تحقق من منصة قياس والجهات الرسمية؛ المواعيد والرسوم قد تتغير."),
    ("كيف أستعد للاختبار؟",
     "ضع خطة واقعية، تدرب بانتظام، وخصص وقتاً لمراجعة الأخطاء والراحة."),
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT,
                joined_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stats (
                user_id INTEGER PRIMARY KEY,
                correct INTEGER NOT NULL DEFAULT 0,
                total INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section TEXT NOT NULL,
                question TEXT NOT NULL,
                options TEXT NOT NULL,
                answer INTEGER NOT NULL,
                explanation TEXT NOT NULL,
                level TEXT NOT NULL DEFAULT 'متوسط'
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        if count == 0:
            import json
            conn.executemany(
                """INSERT INTO questions
                   (section, question, options, answer, explanation, level)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                [
                    (q["section"], q["question"], json.dumps(q["options"], ensure_ascii=False),
                     q["answer"], q["explanation"], q["level"])
                    for q in QUESTIONS
                ]
            )

def register_user(user):
    with db() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users(user_id, name, joined_at) VALUES (?, ?, ?)",
            (user.id, user.full_name, datetime.now(timezone.utc).isoformat())
        )
        conn.execute("INSERT OR IGNORE INTO stats(user_id) VALUES (?)", (user.id,))

def get_stats(user_id):
    with db() as conn:
        row = conn.execute(
            "SELECT correct, total FROM stats WHERE user_id = ?", (user_id,)
        ).fetchone()
    return (row["correct"], row["total"]) if row else (0, 0)

def update_stats(user_id, is_correct):
    with db() as conn:
        conn.execute(
            """INSERT INTO stats(user_id, correct, total) VALUES (?, ?, 1)
               ON CONFLICT(user_id) DO UPDATE SET
               correct = correct + excluded.correct,
               total = total + 1""",
            (user_id, 1 if is_correct else 0)
        )

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎯 ابدأ التدريب", callback_data="practice")],
        [InlineKeyboardButton("📊 نتيجتي", callback_data="my_stats"),
         InlineKeyboardButton("❓ الأسئلة الشائعة", callback_data="faq")],
        [InlineKeyboardButton("📢 قناة القدرات", url=CHANNEL_URL)],
    ])

def practice_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📐 تدريب كمي", callback_data="section:quant")],
        [InlineKeyboardButton("📖 تدريب لفظي", callback_data="section:verbal")],
        [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="home")],
    ])

def question_keyboard(qid, options):
    rows = [
        [InlineKeyboardButton(f"{i+1}) {option}", callback_data=f"answer:{qid}:{i}")]
        for i, option in enumerate(options)
    ]
    rows.append([InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="home")])
    return InlineKeyboardMarkup(rows)

def fetch_question(section):
    import json
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM questions WHERE section = ?", (section,)
        ).fetchall()
    if not rows:
        return None
    row = random.choice(rows)
    item = dict(row)
    item["options"] = json.loads(item["options"])
    return item

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update.effective_user)
    await update.message.reply_text(WELCOME, reply_markup=main_keyboard())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "الأوامر المتاحة:\n/start — القائمة الرئيسية\n/help — المساعدة\n"
        "/stats — نتيجتك\n\nللمشرف: /addq لإضافة سؤال جديد."
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    register_user(update.effective_user)
    correct, total = get_stats(update.effective_user.id)
    percent = (correct / total * 100) if total else 0
    await update.message.reply_text(
        f"📊 نتيجتك\nالصحيح: {correct}\nالمحاولات: {total}\n"
        f"النسبة: {percent:.1f}%"
    )

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    register_user(query.from_user)

    if data == "home":
        await query.edit_message_text(WELCOME, reply_markup=main_keyboard())
        return
    if data == "practice":
        await query.edit_message_text("اختر القسم الذي تريد التدريب عليه:", reply_markup=practice_keyboard())
        return
    if data == "my_stats":
        correct, total = get_stats(query.from_user.id)
        percent = (correct / total * 100) if total else 0
        await query.edit_message_text(
            f"📊 نتيجتك\n\nالإجابات الصحيحة: {correct}\n"
            f"إجمالي المحاولات: {total}\nنسبة الدقة: {percent:.1f}%",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎯 متابعة التدريب", callback_data="practice")],
                [InlineKeyboardButton("🏠 الرئيسية", callback_data="home")]
            ])
        )
        return
    if data == "faq":
        rows = [[InlineKeyboardButton(q, callback_data=f"faqitem:{i}")]
                for i, (q, _) in enumerate(FAQ)]
        rows.append([InlineKeyboardButton("🏠 الرئيسية", callback_data="home")])
        await query.edit_message_text("اختر سؤالاً:", reply_markup=InlineKeyboardMarkup(rows))
        return
    if data.startswith("faqitem:"):
        index = int(data.split(":")[1])
        q, a = FAQ[index]
        await query.edit_message_text(
            f"❓ {q}\n\n💡 {a}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 الأسئلة الشائعة", callback_data="faq")],
                [InlineKeyboardButton("🏠 الرئيسية", callback_data="home")]
            ])
        )
        return
    if data.startswith("section:"):
        section = data.split(":")[1]
        item = fetch_question(section)
        if not item:
            await query.edit_message_text("لا توجد أسئلة في هذا القسم حالياً.")
            return
        context.user_data["active_question"] = item["id"]
        title = "الكمي" if section == "quant" else "اللفظي"
        text = f"🎯 تدريب {title} | المستوى: {item['level']}\n\n{item['question']}"
        await query.edit_message_text(text, reply_markup=question_keyboard(item["id"], item["options"]))
        return
    if data.startswith("answer:"):
        _, qid_text, chosen_text = data.split(":")
        qid, chosen = int(qid_text), int(chosen_text)
        import json
        with db() as conn:
            row = conn.execute("SELECT * FROM questions WHERE id = ?", (qid,)).fetchone()
        if not row:
            await query.edit_message_text("تعذر العثور على السؤال. ابدأ سؤالاً جديداً من القائمة.")
            return
        item = dict(row)
        options = json.loads(item["options"])
        if context.user_data.get("answered_question") == qid:
            await query.answer("تم احتساب إجابة هذا السؤال مسبقاً.", show_alert=True)
            return
        context.user_data["answered_question"] = qid
        is_correct = chosen == item["answer"]
        update_stats(query.from_user.id, is_correct)
        correct_text = options[item["answer"]]
        verdict = "✅ إجابة صحيحة، أحسنت!" if is_correct else f"❌ ليست صحيحة. الإجابة: {correct_text}"
        correct, total = get_stats(query.from_user.id)
        await query.edit_message_text(
            f"{verdict}\n\n💡 الشرح: {item['explanation']}\n\n"
            f"📊 نتيجتك: {correct}/{total}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎲 سؤال جديد", callback_data=f"section:{item['section']}")],
                [InlineKeyboardButton("📚 تغيير القسم", callback_data="practice")],
                [InlineKeyboardButton("🏠 الرئيسية", callback_data="home")]
            ])
        )
        return

async def add_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("هذا الأمر مخصص للمشرف.")
        return
    # الصيغة: /addq quant | السؤال | خيار1 | خيار2 | خيار3 | خيار4 | رقم الإجابة 1-4 | الشرح
    raw = update.message.text.partition(" ")[2]
    parts = [p.strip() for p in raw.split("|")]
    if len(parts) != 8 or parts[0] not in ("quant", "verbal"):
        await update.message.reply_text(
            "الصيغة:\n/addq quant | السؤال | خيار1 | خيار2 | خيار3 | خيار4 | رقم الإجابة 1-4 | الشرح"
        )
        return
    section, question, *rest = parts
    options = rest[:4]
    answer_number = rest[4]
    explanation = rest[5]
    if not all(options) or not question or not explanation or not answer_number.isdigit() or not 1 <= int(answer_number) <= 4:
        await update.message.reply_text("تأكد من تعبئة السؤال والخيارات والشرح، وأن رقم الإجابة من 1 إلى 4.")
        return
    import json
    with db() as conn:
        conn.execute(
            """INSERT INTO questions(section, question, options, answer, explanation, level)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (section, question, json.dumps(options, ensure_ascii=False), int(answer_number)-1, explanation, "متوسط")
        )
    await update.message.reply_text("تمت إضافة السؤال بنجاح ✅")

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.exception("Unhandled exception", exc_info=context.error)

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN غير مضبوط. أضفه كمتغير بيئة في الاستضافة.")
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("addq", add_question))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_error_handler(error_handler)
    logger.info("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
