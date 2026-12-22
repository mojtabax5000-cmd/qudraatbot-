import json
import os
import random
import sqlite3
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

# ==================== الإعدادات ====================
BOT_TOKEN = os.getenv("BOT_TOKEN", "ضع_توكن_البوت_هنا")
CHANNEL_URL = "https://t.me/+OMJIENaAu8Q3NDE0"
DB_PATH = os.getenv("DB_PATH", "bot_data.db")

QUANT_CATEGORIES = [
    "الجبر",
    "الهندسة",
    "الحساب",
    "الإحصاء والاحتمالات",
    "المقارنة الكمية",
    "المسائل الكلامية",
]

VERBAL_CATEGORIES = [
    "التناظر اللفظي",
    "إكمال الجمل",
    "الخطأ السياقي",
    "استيعاب المقروء",
    "المفردة الشاذة",
    "الارتباط والاختلاف",
]

SEED_QUESTIONS = [
    # كمي - الحساب
    {
        "id": "q_calc_e_1", "type": "كمي", "category": "الحساب", "difficulty": "سهل",
        "question": "إذا كان سعر 4 أقلام 12 ريالاً، فكم سعر 10 أقلام؟",
        "options": ["24 ريال", "30 ريال", "36 ريال", "40 ريال"], "answer_index": 1,
        "explanation": "سعر القلم = 12 ÷ 4 = 3، إذن 10 أقلام = 30 ريالاً."
    },
    {
        "id": "q_calc_m_1", "type": "كمي", "category": "الحساب", "difficulty": "متوسط",
        "question": "ما قيمة 25% من 480؟",
        "options": ["96", "110", "120", "140"], "answer_index": 2,
        "explanation": "25% تعني الربع، و480 ÷ 4 = 120."
    },
    {
        "id": "q_calc_h_1", "type": "كمي", "category": "الحساب", "difficulty": "صعب",
        "question": "إذا كان المتوسط الحسابي لخمسة أعداد متتالية هو 18، فما أكبر هذه الأعداد؟",
        "options": ["19", "20", "21", "22"], "answer_index": 1,
        "explanation": "الأعداد هي 16, 17, 18, 19, 20؛ أكبرها 20."
    },
    # كمي - الجبر
    {
        "id": "q_alg_e_1", "type": "كمي", "category": "الجبر", "difficulty": "سهل",
        "question": "إذا كان 2س + 4 = 14، فما قيمة س؟",
        "options": ["3", "5", "7", "9"], "answer_index": 1,
        "explanation": "2س = 10 إذن س = 5."
    },
    {
        "id": "q_alg_m_1", "type": "كمي", "category": "الجبر", "difficulty": "متوسط",
        "question": "إذا كان س² - ص² = 20 و س - ص = 4، فما قيمة س + ص؟",
        "options": ["4", "5", "8", "16"], "answer_index": 1,
        "explanation": "(س - ص)(س + ص) = 20 إذن 4(س + ص) = 20 إذن س + ص = 5."
    },
    {
        "id": "q_alg_h_1", "type": "كمي", "category": "الجبر", "difficulty": "صعب",
        "question": "إذا كان 2^(س+1) = 32، فما قيمة س؟",
        "options": ["3", "4", "5", "6"], "answer_index": 1,
        "explanation": "32 = 2^5 إذن س + 1 = 5 إذن س = 4."
    },
    # كمي - الهندسة
    {
        "id": "q_geo_e_1", "type": "كمي", "category": "الهندسة", "difficulty": "سهل",
        "question": "مربع محيطه 24 سم، فما مساحته؟",
        "options": ["24 سم²", "36 سم²", "48 سم²", "64 سم²"], "answer_index": 1,
        "explanation": "طول الضلع = 24 ÷ 4 = 6، المساحة = 6 × 6 = 36 سم²."
    },
    {
        "id": "q_geo_m_1", "type": "كمي", "category": "الهندسة", "difficulty": "متوسط",
        "question": "مثلث قائم الزاوية طولا ضلعي القائمة فيه 6 سم و8 سم، فما طول الوتر؟",
        "options": ["9 سم", "10 سم", "12 سم", "14 سم"], "answer_index": 1,
        "explanation": "حسب فيثاغورس: جذر(36 + 64) = 10 سم."
    },
    {
        "id": "q_geo_h_1", "type": "كمي", "category": "الهندسة", "difficulty": "صعب",
        "question": "دائرة مساحتها 36ط سم²، فما محيطها؟",
        "options": ["6ط سم", "12ط سم", "18ط سم", "36ط سم"], "answer_index": 1,
        "explanation": "نق² = 36 إذن نق = 6، المحيط = 2ط نق = 12ط سم."
    },
    # كمي - الإحصاء والاحتمالات
    {
        "id": "q_stat_e_1", "type": "كمي", "category": "الإحصاء والاحتمالات", "difficulty": "سهل",
        "question": "في كيس 3 كرات حمراء و7 زرقاء، ما احتمال سحب كرة حمراء عشوائياً؟",
        "options": ["3/10", "7/10", "1/3", "3/7"], "answer_index": 0,
        "explanation": "الاحتمال = عدد الحمراء ÷ المجموع = 3 ÷ 10."
    },
    {
        "id": "q_stat_m_1", "type": "كمي", "category": "الإحصاء والاحتمالات", "difficulty": "متوسط",
        "question": "ما منوال القيم: 4، 7، 9، 7، 2، 7، 4؟",
        "options": ["2", "4", "7", "9"], "answer_index": 2,
        "explanation": "العدد 7 هو الأكثر تكراراً (3 مرات)."
    },
    {
        "id": "q_stat_h_1", "type": "كمي", "category": "الإحصاء والاحتمالات", "difficulty": "صعب",
        "question": "بكم طريقة يمكن اختيار طالبين من 5 طلاب لتشكيل لجنة؟",
        "options": ["10", "15", "20", "25"], "answer_index": 0,
        "explanation": "توافيق 5 فوق 2 = (5 × 4) ÷ 2 = 10."
    },
    # كمي - المقارنة الكمية
    {
        "id": "q_cmp_e_1", "type": "كمي", "category": "المقارنة الكمية", "difficulty": "سهل",
        "question": "قارن بين: القيمة الأولى (0.5) والقيمة الثانية (3/4).",
        "options": ["القيمة الأولى أكبر", "القيمة الثانية أكبر", "القيمتان متساويتان", "المعطيات غير كافية"], "answer_index": 1,
        "explanation": "3/4 = 0.75 وهي أكبر من 0.5."
    },
    {
        "id": "q_cmp_m_1", "type": "كمي", "category": "المقارنة الكمية", "difficulty": "متوسط",
        "question": "قارن بين: القيمة الأولى (2 × 15) والقيمة الثانية (3 × 10).",
        "options": ["القيمة الأولى أكبر", "القيمة الثانية أكبر", "القيمتان متساويتان", "المعطيات غير كافية"], "answer_index": 2,
        "explanation": "كلا القيمتين تساوي 30."
    },
    {
        "id": "q_cmp_h_1", "type": "كمي", "category": "المقارنة الكمية", "difficulty": "صعب",
        "question": "إذا كان س عدداً حقيقياً، قارن بين: س² و س.",
        "options": ["القيمة الأولى أكبر", "القيمة الثانية أكبر", "القيمتان متساويتان", "المعطيات غير كافية"], "answer_index": 3,
        "explanation": "تعتمد على قيمة س (مثلاً 0.5 أو -2 أو 1)."
    },
    # كمي - المسائل الكلامية
    {
        "id": "q_word_e_1", "type": "كمي", "category": "المسائل الكلامية", "difficulty": "سهل",
        "question": "سيارة تسير بسرعة 90 كم/ساعة، كم تقطع في ساعتين؟",
        "options": ["120 كم", "150 كم", "180 كم", "200 كم"], "answer_index": 2,
        "explanation": "المسافة = السرعة × الزمن = 90 × 2 = 180 كم."
    },
    {
        "id": "q_word_m_1", "type": "كمي", "category": "المسائل الكلامية", "difficulty": "متوسط",
        "question": "عمر أب ثلاثة أمثال عمر ابنه، وبعد 10 سنوات يصبح مجموع عمريهما 60، فما عمر الابن الآن؟",
        "options": ["8 سنوات", "10 سنوات", "12 سنوات", "15 سنوات"], "answer_index": 1,
        "explanation": "المجموع الآن = 60 - 20 = 40؛ الابن = 10 والأب = 30."
    },
    {
        "id": "q_word_h_1", "type": "كمي", "category": "المسائل الكلامية", "difficulty": "صعب",
        "question": "ينهي عامل عملاً في 6 ساعات، وآخر في 12 ساعة، ففي كم ساعة ينهيانه معاً؟",
        "options": ["3 ساعات", "4 ساعات", "5 ساعات", "8 ساعات"], "answer_index": 1,
        "explanation": "1/6 + 1/12 = 3/12 = 1/4 إذن الزمن = 4 ساعات."
    },
    # لفظي - التناظر اللفظي
    {
        "id": "v_ana_e_1", "type": "لفظي", "category": "التناظر اللفظي", "difficulty": "سهل",
        "question": "عين : رؤية",
        "options": ["أذن : سمع", "يد : مشي", "قدم : كتابة", "فم : نوم"], "answer_index": 0,
        "explanation": "عضو ووظيفته؛ العين للرؤية والأذن للسمع."
    },
    {
        "id": "v_ana_m_1", "type": "لفظي", "category": "التناظر اللفظي", "difficulty": "متوسط",
        "question": "قلم : كتابة",
        "options": ["سكين : قطع", "مفتاح : سفر", "كوب : نوم", "كتاب : جري"], "answer_index": 0,
        "explanation": "أداة ووظيفتها."
    },
    {
        "id": "v_ana_h_1", "type": "لفظي", "category": "التناظر اللفظي", "difficulty": "صعب",
        "question": "جفاف : تصحر",
        "options": ["إهمال : فشل", "مطر : ري", "نوم : يقظة", "قراءة : نسيان"], "answer_index": 0,
        "explanation": "سبب ونتيجة سلبية."
    },
    # لفظي - إكمال الجمل
    {
        "id": "v_comp_e_1", "type": "لفظي", "category": "إكمال الجمل", "difficulty": "سهل",
        "question": "القراءة غذاء العقل، فهي تزيد الإنسان ...... وتوسع ......",
        "options": ["وعياً - مداركه", "كسلاً - جهله", "خوفاً - عزلته", "فقراً - ديونه"], "answer_index": 0,
        "explanation": "السياق إيجابي يقتضي الوعي واتساع المدارك."
    },
    {
        "id": "v_comp_m_1", "type": "لفظي", "category": "إكمال الجمل", "difficulty": "متوسط",
        "question": "النجاح لا يتحقق بـ ......، بل يحتاج إلى ...... مستمر.",
        "options": ["التمني - عمل", "التكاسل - نوم", "العجلة - فوضى", "التردد - خسارة"], "answer_index": 0,
        "explanation": "مقابلة منطقية بين التمني والعمل."
    },
    {
        "id": "v_comp_h_1", "type": "لفظي", "category": "إكمال الجمل", "difficulty": "صعب",
        "question": "الحكيم من يوازن بين ...... و...... قبل اتخاذ القرار.",
        "options": ["الحماس - الروية", "الغضب - التهور", "البخل - الإسراف", "الشك - الجهل"], "answer_index": 0,
        "explanation": "الموازنة تكون بين الدافع والعقلانية."
    },
    # لفظي - الخطأ السياقي
    {
        "id": "v_err_e_1", "type": "لفظي", "category": "الخطأ السياقي", "difficulty": "سهل",
        "question": "التعاون بين أفراد الفريق يؤدي إلى تفكك الصفوف وضعف الإنتاج.",
        "options": ["التعاون", "الفريق", "تفكك", "الإنتاج"], "answer_index": 2,
        "explanation": "الكلمة الشاذة سياقياً هي (تفكك) والصواب تماسك."
    },
    {
        "id": "v_err_m_1", "type": "لفظي", "category": "الخطأ السياقي", "difficulty": "متوسط",
        "question": "الأمانة صفة نبيلة تجعل الناس يبتعدون عنك ويفقدون الثقة فيك.",
        "options": ["الأمانة", "نبيلة", "يبتعدون", "الثقة"], "answer_index": 2,
        "explanation": "الأمانة تجعل الناس يقتربون لا يبتعدون."
    },
    {
        "id": "v_err_h_1", "type": "لفظي", "category": "الخطأ السياقي", "difficulty": "صعب",
        "question": "الاعتراف بالخطأ دليل على الجبن، بينما الإصرار عليه قمة الحكمة.",
        "options": ["الاعتراف", "الجبن", "الإصرار", "قمة"], "answer_index": 1,
        "explanation": "الاعتراف بالخطأ شجاعة لا جبن."
    },
    # لفظي - استيعاب المقروء
    {
        "id": "v_rc_e_1", "type": "لفظي", "category": "استيعاب المقروء", "difficulty": "سهل",
        "question": "نص: «النوم الكافي يساعد على تثبيت المعلومات في الذاكرة». ما الفكرة الرئيسة؟",
        "options": ["أهمية النوم للذاكرة", "أضرار الرياضة", "تاريخ الطب", "أنواع الكتب"], "answer_index": 0,
        "explanation": "النص يركز على أثر النوم في تثبيت المعلومات."
    },
    {
        "id": "v_rc_m_1", "type": "لفظي", "category": "استيعاب المقروء", "difficulty": "متوسط",
        "question": "نص: «تراجع استهلاك الورق بعد انتشار المنصات الرقمية». يُفهم من النص أن:",
        "options": ["الرقمنة أثرت على الورق", "الورق أغلى من الذهب", "المنصات توقفت", "الطباعة ممنوعة"], "answer_index": 0,
        "explanation": "الانتشار الرقمي ارتبط بتراجع استهلاك الورق."
    },
    {
        "id": "v_rc_h_1", "type": "لفظي", "category": "استيعاب المقروء", "difficulty": "صعب",
        "question": "نص: «المهارة لا تكتمل بالمعرفة النظرية وحدها دون تطبيق». العلاقة بين المعرفة والتطبيق:",
        "options": ["تكاملية", "تناقضية", "انفصالية", "عشوائية"], "answer_index": 0,
        "explanation": "المعرفة والتطبيق يكملان بعضهما."
    },
    # لفظي - المفردة الشاذة
    {
        "id": "v_odd_e_1", "type": "لفظي", "category": "المفردة الشاذة", "difficulty": "سهل",
        "question": "اختر المفردة الشاذة:",
        "options": ["تفاح", "موز", "برتقال", "جزر"], "answer_index": 3,
        "explanation": "الجزر من الجذور/الخضروات والبقية فواكه."
    },
    {
        "id": "v_odd_m_1", "type": "لفظي", "category": "المفردة الشاذة", "difficulty": "متوسط",
        "question": "اختر المفردة الشاذة:",
        "options": ["الرياض", "جدة", "الدمام", "النيل"], "answer_index": 3,
        "explanation": "النيل نهر والبقية مدن."
    },
    {
        "id": "v_odd_h_1", "type": "لفظي", "category": "المفردة الشاذة", "difficulty": "صعب",
        "question": "اختر المفردة الشاذة:",
        "options": ["شجاعة", "إقدام", "بسالة", "وجل"], "answer_index": 3,
        "explanation": "الوجل خوف، والبقية مرادفات للشجاعة."
    },
    # لفظي - الارتباط والاختلاف
    {
        "id": "v_rel_e_1", "type": "لفظي", "category": "الارتباط والاختلاف", "difficulty": "سهل",
        "question": "ما الكلمة الأكثر ارتباطاً بكلمة «مكتبة»؟",
        "options": ["مطالعة", "سباحة", "طيران", "زراعة"], "answer_index": 0,
        "explanation": "المكتبة ترتبط بالمطالعة والقراءة."
    },
    {
        "id": "v_rel_m_1", "type": "لفظي", "category": "الارتباط والاختلاف", "difficulty": "متوسط",
        "question": "ما الكلمة الأكثر ارتباطاً بكلمة «مختبر»؟",
        "options": ["تجربة", "ملعب", "مطار", "مسرح"], "answer_index": 0,
        "explanation": "المختبر مكان إجراء التجارب."
    },
    {
        "id": "v_rel_h_1", "type": "لفظي", "category": "الارتباط والاختلاف", "difficulty": "صعب",
        "question": "ما الكلمة الأكثر ارتباطاً بكلمة «أرشيف»؟",
        "options": ["توثيق", "تبديد", "إتلاف", "ارتجال"], "answer_index": 0,
        "explanation": "الأرشيف مرتبط بحفظ وتوثيق السجلات."
    },
]

# ==================== قاعدة البيانات ====================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_stats (
            user_id INTEGER PRIMARY KEY,
            solved INTEGER DEFAULT 0,
            correct INTEGER DEFAULT 0
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_mistakes (
            user_id INTEGER,
            question_id TEXT,
            question_json TEXT,
            PRIMARY KEY (user_id, question_id)
        )
    """)
    conn.commit()
    conn.close()

def record_answer(user_id: int, question: dict, is_correct: bool):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO user_stats (user_id, solved, correct) VALUES (?, 0, 0)", (user_id,))
    cur.execute(
        "UPDATE user_stats SET solved = solved + 1, correct = correct + ? WHERE user_id = ?",
        (1 if is_correct else 0, user_id),
    )
    if not is_correct:
        cur.execute(
            "INSERT OR REPLACE INTO user_mistakes (user_id, question_id, question_json) VALUES (?, ?, ?)",
            (user_id, question["id"], json.dumps(question, ensure_ascii=False)),
        )
    conn.commit()
    conn.close()

def get_stats(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT solved, correct FROM user_stats WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row if row else (0, 0)

def get_global_mistakes(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT question_json FROM user_mistakes WHERE user_id = ?", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return [json.loads(r[0]) for r in rows]

# ==================== الواجهات ====================
def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📐 التدريب الكمي", callback_data="type:كمي"),
            InlineKeyboardButton("📚 التدريب اللفظي", callback_data="type:لفظي"),
        ],
        [
            InlineKeyboardButton("🎯 التأسيس والشروحات", callback_data="info:foundation"),
            InlineKeyboardButton("📝 الأسئلة الشائعة", callback_data="info:faq"),
        ],
        [
            InlineKeyboardButton("📊 إحصائياتي", callback_data="stats"),
            InlineKeyboardButton("❌ أخطائي", callback_data="global_mistakes"),
        ],
        [
            InlineKeyboardButton("💬 المساعدة", callback_data="info:help"),
            InlineKeyboardButton("📢 قناة مصدرك للقدرات", url=CHANNEL_URL),
        ],
    ])

def build_categories_keyboard(q_type: str):
    cats = QUANT_CATEGORIES if q_type == "كمي" else VERBAL_CATEGORIES
    rows = []
    for i in range(0, len(cats), 2):
        row = [InlineKeyboardButton(cats[i], callback_data=f"cat:{i}")]
        if i + 1 < len(cats):
            row.append(InlineKeyboardButton(cats[i + 1], callback_data=f"cat:{i + 1}"))
        rows.append(row)
    rows.append([InlineKeyboardButton("🎲 تدريب شامل (كل الأقسام)", callback_data="cat:all")])
    rows.append([InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="main_menu")])
    return InlineKeyboardMarkup(rows)

def difficulty_keyboard(q_type: str):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🟢 سهل", callback_data="diff:سهل"),
            InlineKeyboardButton("🟡 متوسط", callback_data="diff:متوسط"),
            InlineKeyboardButton("🔴 صعب", callback_data="diff:صعب"),
        ],
        [InlineKeyboardButton("🔙 رجوع للأقسام", callback_data=f"type:{q_type}")],
    ])

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🎓 مصدرك للقدرات\n"
        "طريقك نحو الدرجة العالية يبدأ هنا ✨\n\n"
        "اختر وجهتك 👇"
    )
    if update.message:
        await update.message.reply_text(text, reply_markup=main_menu_keyboard())
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=main_menu_keyboard())

async def send_question(query, user_data: dict):
    session = user_data["session"]
    idx = session["index"]
    q = session["questions"][idx]
    letters = ["أ", "ب", "ج", "د"]

    buttons = [
        [InlineKeyboardButton(f"{letters[i]}) {opt}", callback_data=f"ans:{i}")]
        for i, opt in enumerate(q["options"])
    ]
    buttons.append([InlineKeyboardButton("⏹ إنهاء التدريب", callback_data="finish")])

    text = (
        f"{q['type']} | {q['category']} | {q['difficulty']}\n"
        f"السؤال {idx + 1} من {len(session['questions'])}\n\n"
        f"{q['question']}"
    )
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons))

async def show_results(query, user_data: dict):
    session = user_data.get("session")
    if not session:
        await query.edit_message_text("لا توجد جلسة نشطة.", reply_markup=main_menu_keyboard())
        return

    answered = session["answered"]
    correct = session["correct"]
    mistakes = session["mistakes"]
    wrong = len(mistakes)
    pct = round((correct / answered) * 100) if answered else 0

    buttons = []
    if wrong > 0:
        buttons.append([InlineKeyboardButton("🔍 عرض الأخطاء مع الحل", callback_data="show_mistakes:session")])
        buttons.append([InlineKeyboardButton("🔁 إعادة أخطائي", callback_data="retry:session")])
    buttons.append([InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")])

    text = (
        "🏁 انتهى التدريب — نتيجتك\n\n"
        f"• المحلولة: {answered}\n"
        f"• الصحيحة: {correct} ✅\n"
        f"• الأخطاء: {wrong} ❌\n"
        f"• النسبة: {pct}%"
    )
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons))

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    data = query.data
    user_id = query.from_user.id
    ud = context.user_data

    if data == "main_menu":
        await query.answer()
        await cmd_start(update, context)

    elif data.startswith("type:"):
        await query.answer()
        q_type = data.split(":", 1)[1]
        ud["q_type"] = q_type
        await query.edit_message_text(
            f"اختر القسم الفرعي في {q_type}:",
            reply_markup=build_categories_keyboard(q_type),
        )

    elif data.startswith("cat:"):
        await query.answer()
        raw = data.split(":", 1)[1]
        q_type = ud.get("q_type", "كمي")
        cats = QUANT_CATEGORIES if q_type == "كمي" else VERBAL_CATEGORIES
        cat_name = "شامل" if raw == "all" else cats[int(raw)]
        ud["category"] = cat_name
        await query.edit_message_text(
            f"القسم: {q_type} - {cat_name}\nاختر مستوى الصعوبة:",
            reply_markup=difficulty_keyboard(q_type),
        )

    elif data.startswith("diff:"):
        await query.answer()
        diff = data.split(":", 1)[1]
        q_type = ud.get("q_type", "كمي")
        cat_name = ud.get("category", "شامل")
        pool = [
            q for q in SEED_QUESTIONS
            if q["type"] == q_type
            and q["difficulty"] == diff
            and (cat_name == "شامل" or q["category"] == cat_name)
        ]
        if not pool:
            await query.edit_message_text(
                "لا توجد أسئلة كافية لهذا الاختيار حالياً.",
                reply_markup=difficulty_keyboard(q_type),
            )
            return
        random.shuffle(pool)
        ud["session"] = {
            "questions": pool,
            "index": 0,
            "answered": 0,
            "correct": 0,
            "mistakes": [],
            "locked": False,
        }
        await send_question(query, ud)

    elif data.startswith("ans:"):
        session = ud.get("session")
        if not session or session["index"] >= len(session["questions"]):
            await query.answer()
            await show_results(query, ud)
            return
        if session.get("locked"):
            await query.answer("تم تسجيل إجابتك لهذا السؤال.", show_alert=False)
            return

        session["locked"] = True
        chosen = int(data.split(":", 1)[1])
        q = session["questions"][session["index"]]
        is_correct = chosen == q["answer_index"]
        record_answer(user_id, q, is_correct)
        session["answered"] += 1

        letters = ["أ", "ب", "ج", "د"]
        correct_idx = q["answer_index"]
        correct_text = q["options"][correct_idx]

        if is_correct:
            session["correct"] += 1
            verdict = "صح ✅"
            toast = "صح ✅ إجابة صحيحة!"
        else:
            session["mistakes"].append(q)
            verdict = "خطأ ❌"
            toast = f"خطأ ❌ الصحيح: ({letters[correct_idx]}) {correct_text}"

        await query.answer(toast[:200], show_alert=False)

        option_rows = []
        for i, opt in enumerate(q["options"]):
            label = f"{letters[i]}) {opt}"
            if i == correct_idx:
                label = f"✅ {label}"
            elif i == chosen and not is_correct:
                label = f"❌ {label}"
            option_rows.append([InlineKeyboardButton(label, callback_data="noop")])

        has_next = (session["index"] + 1) < len(session["questions"])
        action_row = [
            InlineKeyboardButton("السؤال التالي ⏭️" if has_next else "عرض النتيجة 🏁", callback_data="next_q"),
            InlineKeyboardButton("⏹ إنهاء التدريب", callback_data="finish"),
        ]
        option_rows.append(action_row)

        text = (
            f"{q['type']} | {q['category']} | {q['difficulty']}\n"
            f"السؤال {session['index'] + 1} من {len(session['questions'])}\n\n"
            f"{q['question']}\n\n"
            f"النتيجة: {verdict}\n"
            f"💡 {q['explanation']}"
        )
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(option_rows))

    elif data == "next_q":
        await query.answer()
        session = ud.get("session")
        if not session:
            await cmd_start(update, context)
            return
        session["index"] += 1
        session["locked"] = False
        if session["index"] < len(session["questions"]):
            await send_question(query, ud)
        else:
            await show_results(query, ud)

    elif data == "noop":
        await query.answer()

    elif data == "finish":
        await query.answer()
        await show_results(query, ud)

    elif data.startswith("show_mistakes:"):
        await query.answer()
        scope = data.split(":", 1)[1]
        mistakes = get_global_mistakes(user_id) if scope == "global" else ud.get("session", {}).get("mistakes", [])
        if not mistakes:
            await query.edit_message_text("لا توجد أخطاء مسجلة 🎉", reply_markup=main_menu_keyboard())
            return
        lines = ["❌ الأخطاء والحلول:\n"]
        letters = ["أ", "ب", "ج", "د"]
        for i, q in enumerate(mistakes[:15], 1):
            ans = q["options"][q["answer_index"]]
            lines.append(f"{i}. {q['question']}\n✅ ({letters[q['answer_index']]}) {ans}\n💡 {q['explanation']}\n")
        retry_cb = "retry:global" if scope == "global" else "retry:session"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔁 إعادة أخطائي", callback_data=retry_cb)],
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")],
        ])
        await query.edit_message_text("\n".join(lines)[:4000], reply_markup=kb)

    elif data == "global_mistakes":
        await query.answer()
        mistakes = get_global_mistakes(user_id)
        if not mistakes:
            await query.edit_message_text("سجل أخطائك فارغ حالياً 👍", reply_markup=main_menu_keyboard())
            return
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔍 عرض أخطائي مع الحل", callback_data="show_mistakes:global")],
            [InlineKeyboardButton("🔁 إعادة حل جميع أخطائي", callback_data="retry:global")],
            [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="main_menu")],
        ])
        await query.edit_message_text(f"لديك {len(mistakes)} سؤال في سجل أخطائك.", reply_markup=kb)

    elif data.startswith("retry:"):
        await query.answer()
        scope = data.split(":", 1)[1]
        mistakes = list(get_global_mistakes(user_id) if scope == "global" else ud.get("session", {}).get("mistakes", []))
        if not mistakes:
            await query.edit_message_text("لا توجد أخطاء لإعادتها.", reply_markup=main_menu_keyboard())
            return
        random.shuffle(mistakes)
        ud["session"] = {
            "questions": mistakes,
            "index": 0,
            "answered": 0,
            "correct": 0,
            "mistakes": [],
            "locked": False,
        }
        await send_question(query, ud)

    elif data == "stats":
        await query.answer()
        solved, correct = get_stats(user_id)
        pct = round((correct / solved) * 100) if solved else 0
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="main_menu")]])
        await query.edit_message_text(
            f"📊 إحصائياتك\n\n• المحلولة: {solved}\n• الصحيحة: {correct}\n• النسبة: {pct}%",
            reply_markup=kb,
        )

    elif data.startswith("info:"):
        await query.answer()
        kind = data.split(":", 1)[1]
        texts = {
            "foundation": "🎯 التأسيس والشروحات\nراجع القوانين الأساسية وروابط الشروحات في قناة مصدرك للقدرات.",
            "faq": "📝 الأسئلة الشائعة\n• يمكنك إنهاء التدريب في أي وقت.\n• تُحفظ أخطاؤك تلقائياً لإعادتها.",
            "help": "💬 المساعدة\nاختر القسم الفرعي ثم الصعوبة، وبعد الإنهاء اضغط «عرض الأخطاء» أو «إعادة أخطائي».",
        }
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="main_menu")]])
        await query.edit_message_text(texts[kind], reply_markup=kb)

def main():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CallbackQueryHandler(on_callback))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
