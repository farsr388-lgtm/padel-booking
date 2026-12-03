import html
import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. إعداد الصفحة والهوية البصرية (مريحة للعين + دعم كامل للعربية RTL)
# ==============================================================================
st.set_page_config(
    page_title="مختبر المنظومة المتكاملة | فارس العصيمي",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
html, body, .stApp {
    direction: rtl;
    text-align: right;
    background-color: #090d16 !important;
    color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
}
.block-container {
    max-width: 1180px !important;
    padding: 0.9rem 1.2rem 3rem 1.2rem !important;
}
.hero-banner {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #064e3b 100%);
    border: 2px solid #38bdf8;
    border-radius: 20px;
    padding: 18px 24px;
    margin-bottom: 14px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
}
.hero-title {
    font-size: 1.55em;
    font-weight: 900;
    color: #f8fafc;
    margin-bottom: 4px;
}
.hero-desc {
    font-size: 0.96em;
    color: #cbd5e1;
    line-height: 1.6;
}
.kpi-card {
    background: #111827;
    border: 1.5px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 12px 14px;
    text-align: center;
}
.kpi-val {
    font-size: 1.45em;
    font-weight: 900;
    margin: 4px 0;
}
.kpi-lbl {
    font-size: 0.82em;
    color: #94a3b8;
    font-weight: 700;
}
.story-card {
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-right: 5px solid #38bdf8;
    border-radius: 14px;
    padding: 15px 18px;
    margin-bottom: 12px;
    line-height: 1.75;
}
.compare-before {
    background: rgba(244, 63, 94, 0.10);
    border: 1.5px solid rgba(253, 164, 175, 0.45);
    border-radius: 14px;
    padding: 14px;
    height: 100%;
}
.compare-after {
    background: rgba(16, 185, 129, 0.12);
    border: 1.5px solid rgba(52, 211, 153, 0.55);
    border-radius: 14px;
    padding: 14px;
    height: 100%;
}
.output-box {
    background: #0f172a;
    border: 1.5px dashed #6366f1;
    border-radius: 14px;
    padding: 14px;
    font-size: 0.92em;
    line-height: 1.65;
}
div.stButton > button {
    border-radius: 14px !important;
    min-height: 54px !important;
    font-weight: 800 !important;
    font-size: 0.94em !important;
    border: 1.5px solid rgba(56, 189, 248, 0.35) !important;
    background: #161f30 !important;
    color: #f8fafc !important;
    transition: all 0.18s ease !important;
}
div.stButton > button:hover {
    border-color: #10b981 !important;
    background: #1e293b !important;
    transform: translateY(-1px);
}
</style>
""",
    unsafe_allow_html=True,
)

# ==============================================================================
# 2. قاعدة سيناريوهات المحاكاة الحية (كيف تؤثر الضغطة الواحدة في الدائرة كاملة)
# ==============================================================================
SCENARIOS = {
    "sakan_clean": {
        "btn": "🌟 سكن 3: لمسة «غرفة نظيفة» (تشك تشك)",
        "project": "سكن جامعة 3 (90 غرفة / 6 أدوار)",
        "event_title": "ضغطة واحدة: تسجيل غرفة 305 نظيفة 🌟",
        "event_story": (
            "أثناء مشيك في الدور الأول (د1)، لمست زر «🌟 نظيفة» الكبير بإبهامك. "
            "اختفت الغرفة فوراً من الشاشة، وقفز المؤشر تلقائياً لأقرب غرفة غير مفحوصة (306)، "
            "وارتفع شريط التقدم الأخضر إلى 17/19، وضُغطت الغرف المتتالية في تقرير الإدارة (من 301 إلى 305)."
        ),
        "metrics": {
            "time_saved": "2.2 دقيقة وفرتها هذه اللمسة",
            "cash_or_kpi": "التغطية: 89% | الالتزام: 94%",
            "risk_level": "صفر تشتت بصري (Lean)",
            "engine_speed": "O(N) تمريرة واحدة (0.001 ث)",
        },
        "circle": {
            "finance": {
                "title": "💰 الوضوح المالي والتشغيلي",
                "impact": "توفير 73% من وقت الجولة الميدانية يحرر المشرف لمتابعة الأعطال المكلفة بدل إهدار الساعات في الكتابة اليدوية.",
            },
            "code": {
                "title": "⚙️ الهندسة الحتمية O(N)",
                "impact": "الفهرس build_room_index يُخفي الغرفة فوراً، يفعّل مؤقت التصفير التلقائي (5 أيام)، ويحسب أقرب غرفة بيضاء رياضياً.",
            },
            "psych": {
                "title": "🧠 علم النفس السلوكي (UX)",
                "impact": "قانون فيتس (زر 60px للإبهام) + النظام الأول لكانمان (لا تفكير أثناء المشي) + تأثير اكتمال الهدف (17/19) + تعزيز إيجابي.",
            },
            "quality": {
                "title": "📊 الجودة الشاملة (BPR & Lean)",
                "impact": "إلغاء الهدر (Muda) عبر التبخير الفوري، وضغط الأرقام المتتالية في التقرير ليقرأ المدير المؤشر الصافي فوراً.",
            },
            "human": {
                "title": "🤝 القيادة والترجمة الوسيطة",
                "impact": "التنويه بـ «الدور الذهبي» يرفع روح السكان المعنوية (هرم ماسلو للتقدير) دون صدام أو إحراج.",
            },
        },
        "generated_output": (
            "📋 **مخرج التقرير الإداري المضغوط تلقائياً:**\n"
            "• الدور الأول: نظيفة (من 301 إلى 305) 🌟\n"
            "• 🏆 الدور الذهبي: الدور الأول (نسبة التزام 100%)\n"
            "• ⏳ مؤقت العودة التلقائية للحالة البيضاء: بعد 5 أيام."
        ),
    },
    "sakan_basket": {
        "btn": "📥 سكن 3: طالب يُنزل سخانه في ?basket=1",
        "project": "سكن جامعة 3 (بوابة التعاون الذاتي)",
        "event_title": "حدث ذاتي: طالب 412 وضع السخان في السبت ✅",
        "event_story": (
            "وجدت طالباً يطبخ في غرفة 412؛ بدلاً من سحب بطاقته أو الدخول في جدال، طلبت منه إنزال السخان في السبت تحت. "
            "نزل الطالب، وضع السخان، ومسح ملصق ?basket=1 ولمس رقم غرفته بنفسه دون إدخال أي ID."
        ),
        "metrics": {
            "time_saved": "إغلاق المخالفة ذاتياً بدون مشرف",
            "cash_or_kpi": "حفظ كرامة الطالب = تعاون طوعي",
            "risk_level": "صفر صدامات أو شكاوى",
            "engine_speed": "تحويل الحالة آلياً إلى ST_BASKET",
        },
        "circle": {
            "finance": {
                "title": "💰 اقتصاديات التشغيل",
                "impact": "خفض استهلاك الكهرباء ومخاطر الحريق دون تكلفة ملاحقة إدارية أو تعطيل وقت المشرف في إعادة التفتيش.",
            },
            "code": {
                "title": "⚙️ معمارية القفل الآمن",
                "impact": "رابط ?basket=1 يعزل واجهة الطالب عن لوحة المشرف، ويحدّث ملف JSON بقفل تزامن threading.Lock.",
            },
            "psych": {
                "title": "🧠 التعزيز الإيجابي وماسلو",
                "impact": "الاحترام والتقدير يولّدان التزاماً ذاتياً أقوى من العقاب؛ رسالة الشكر الفورية تعزز السلوك الإيجابي لدى بقية الطلاب.",
            },
            "quality": {
                "title": "📊 كايزن وإغلاق الحلقة",
                "impact": "تُغلق التذكرة في تبويب «2️⃣ صح وخطأ» تلقائياً وتُحسب نقطة إيجابية في مؤشر التزام الدور الثاني.",
            },
            "human": {
                "title": "🤝 القيادة التحويلية",
                "impact": "تحويل العلاقة من (مراقب ومخالف) إلى (شركاء في جودة السكن) عبر توفير مخرج آمن ومشرف للخطأ.",
            },
        },
        "generated_output": (
            "🌟 **رسالة النظام الفورية للطالب على الشاشة:**\n"
            "«بطل يا راعي غرفة 412! تم توثيق تسليمك تلقائياً في سبت المُسلّم ✅ — تعاونكم يرفع جودة السكن»."
        ),
    },
    "sakan_shield": {
        "btn": "🛡️ سكن 3: بلاغ مكيف + درع العدالة",
        "project": "سكن جامعة 3 (الترجمة متعددة الوظائف)",
        "event_title": "حدث ميداني: مكيف 204 متعطل + تفعيل درع العدالة 🛡️",
        "event_story": (
            "أبلغ ساكن 204 عن تعطل المكيف. لمست زر «❄️ مكيف»؛ فعّل النظام «درع العدالة 🛡️» لمنع تسجيل أي مخالفة "
            "على الغرفة ما دامت تنتظر الصيانة، وولّد فوراً رسالة ثنائية اللغة (عربي/أوردو) للعامل."
        ),
        "metrics": {
            "time_saved": "ترجمة فورية للعامل بلمسة",
            "cash_or_kpi": "توجيه 80/20 لأكثر الأعطال (باريتو)",
            "risk_level": "درع العدالة يمنع الظلم التشغيلي",
            "engine_speed": "فصل الصيانة عن المخالفات في الفهرس",
        },
        "circle": {
            "finance": {
                "title": "💰 أولوية الإنفاق (باريتو 80/20)",
                "impact": "رصد تكرار أعطال المكيفات يكشف أين تذهب 80% من ميزانية الصيانة لاتخاذ قرار استبدال وقائي بدل الترقيع.",
            },
            "code": {
                "title": "⚙️ فصل المسارات في البيانات",
                "impact": "حفظ البلاغ في قائمة repairs المستقلة مع عداد تكرار history لا يُمسح حتى بعد الضغط على «🌅 يوم جديد».",
            },
            "psych": {
                "title": "🧠 إزالة العبء المعرفي",
                "impact": "العامل الناطق بالأوردو لا يحتاج قراءة فقرات؛ الأيقونات (❄️ + ✅ نعم | ❌ لا) تحسم الفهم في ثانيتين.",
            },
            "quality": {
                "title": "📊 التغذية الراجعة ومراجعة AAR",
                "impact": "متابعة البلاغ في تبويب المراجعة تضمن عدم نسيانه، وتكراره يرفع تنبيه مراجعة ما بعد الإجراء (AAR).",
            },
            "human": {
                "title": "🤝 المترجم الوسيط والإنصاف",
                "impact": "المشرف يترجم لغة الميدان للعمال بالأوردو وللإدارة بالأرقام، ويحمي الساكن بدرع العدالة حتى يصل الفني.",
            },
        },
        "generated_output": (
            "👷 **رسالة واتساب المولّدة للعامل (عربي / أوردو):**\n"
            "• غرفة *204* (ایم فلور M) : *المكيف* (اے سی ٹھیک کرنا ہے) — ✅ نعم | ❌ لا\n"
            "🛡️ *حالة الغرفة:* محمية بدرع العدالة لحين إغلاق الصيانة."
        ),
    },
    "maqsoom_seat": {
        "btn": "🧴 مَقسوم: حجز مقعد 3/4 + مؤقت 15 دقيقة",
        "project": "مَقسوم (التجميع الجماعي للعطور)",
        "event_title": "حدث تجاري: عميل يحجز المقعد الثالث (3/4) في سلة 2+2",
        "event_story": (
            "دخل عميل عبر الرابط، رأى أن سعر المقعد 33 ريالاً بدل 66 ريالاً (توفير 50%) وأن السلة وصلت إلى 3/4 مقاعد. "
            "حجز مقعده بلمسة واحدة دون إجباره على رفع إيصال، فانطلق عداد 15 دقيقة للتحويل."
        ),
        "metrics": {
            "time_saved": "حجز في 4 ثوانٍ (Zero-Friction)",
            "cash_or_kpi": "إيراد معلّق: 99 ريال (ممنوع الشراء بعد)",
            "risk_level": "قفل threading.Lock يمنع ازدواج المقعد",
            "engine_speed": "نواة معيارية مطابقة لسكن جامعة 3",
        },
        "circle": {
            "finance": {
                "title": "💰 حارس السيولة والقيد المزدوج",
                "impact": "الـ 99 ريالاً تُسجّل «إيراد معلّق»؛ النظام يمنع طلب الباقة (132 ريالاً) من المورد قبل تحصيل المقعد الرابع كاش.",
            },
            "code": {
                "title": "⚙️ التزامن والمعمارية المعيارية",
                "impact": "نفس نواة السكن (كيان + حالة + مؤقت + تراجع) تحمي المقعد الرابع بقفل threading.Lock ضد الحجز المزدوج.",
            },
            "psych": {
                "title": "🧠 الارتكاز + اكتمال الهدف + الندرة",
                "impact": "الارتكاز السعري (33 vs 66) + اكتمال الهدف (3/4 باقي مقعد!) + الندرة الزمنية (15 دقيقة) تدفع العميل للنشر والتحويل فوراً.",
            },
            "quality": {
                "title": "📊 التنظيف التلقائي للراحلين",
                "impact": "إذا انتهت الـ 15 دقيقة دون تحويل، يسقط الحجز تلقائياً ويعود المقعد متاحاً دون تدخل يدوي منك.",
            },
            "human": {
                "title": "🤝 الثقة والبساطة للعميل",
                "impact": "عدم تعقيد العميل بنماذج رفع صور داخل الموقع يرفع معدل إتمام الطلبات ويجعل التجربة ممتعة وسريعة.",
            },
        },
        "generated_output": (
            "⏳ **حالة السلة الحية على شاشة العملاء:**\n"
            "• التقدم: [■■■□] **3 من 4 مقاعد (75%) — باقي مقعد واحد وتُغلق السلة!**\n"
            "• التوفير المباشر: 33 ريالاً (50%) | مهلة التحويل المتبقية: 14:58 دقيقة."
        ),
    },
    "maqsoom_close": {
        "btn": "🔐 مَقسوم: اكتمال 4/4 وإغلاق بالرمز 9900",
        "project": "مَقسوم (الإغلاق المالي المحقق)",
        "event_title": "حدث مالي: تحصيل 132 ريال كاش وإغلاق السلة بالرمز 9900",
        "event_story": (
            "اكتمل تحويل المقعد الرابع، فأصبح الكاش المحقق في حسابك 132 ريالاً. أدخلت الرمز الإداري 9900؛ "
            "فأغلق النظام السلة، حوّل الإيراد من معلّق إلى محقق، واعتمد طلب باقة (2+2) من المورد بصفر مخاطرة."
        ),
        "metrics": {
            "time_saved": "توفير 132 ريالاً للمجموعة كاملة",
            "cash_or_kpi": "كاش محقق: 132 ريال (تغطية 100%)",
            "risk_level": "حماية hmac.compare_digest للرمز 9900",
            "engine_speed": "قرار حتمي 100% لشراء باقة 2+2",
        },
        "circle": {
            "finance": {
                "title": "💰 اقتصاديات الوحدة ونقطة التعادل",
                "impact": "تكلفة الباقة 132 ريالاً (33/مقعد) مغطاة بالكامل من جيوب المشتركين قبل الشراء: صفر رأس مال مجمد وصفر مخزون راكد.",
            },
            "code": {
                "title": "⚙️ الأمان التشفيري والحتمية",
                "impact": "التحقق من الرمز الإداري عبر hmac.compare_digest يمنع العبث، والقرار الحتمي يطابق عدد المقاعد مع عرض المورد.",
            },
            "psych": {
                "title": "🧠 مكافأة الإنجاز الجماعي",
                "impact": "رؤية شريط السلة يكتمل إلى 100% باللون الأخضر المريح يولّد شعور الانتصار الجماعي ويشجع على تكرار الشراء.",
            },
            "quality": {
                "title": "📊 الوضوح العملي مقابل التعقيد",
                "impact": "تسعير الباقة مسبقاً قبل النشر يجعل المعادلة واضحة في 5 ثوانٍ دون حسابات معقدة أثناء البيع.",
            },
            "human": {
                "title": "🤝 مصداقية التاجر مع المورد والعميل",
                "impact": "تُرسل للمورد طلباً جاهزاً مدفوعاً، وتُرسل للمشتركين تأكيد الطلب وتفاصيل التسليم عبر RedBox أو الاستلام المباشر.",
            },
        },
        "generated_output": (
            "✅ **تأكيد الإغلاق المالي والتشغيلي (رمز 9900):**\n"
            "• الباقة المعتمدة: عرض 2+2 (4 عبوات) | الكاش المحقق: 132/132 ريال\n"
            "• حالة المخزون: 0 عبوات راكدة | حالة السلة: مغلقة وجاهزة للطلب من المورد."
        ),
    },
    "sunk_cost": {
        "btn": "✂️ قرار شجاع: حذف ميزات ثقيلة (التكلفة الغارقة)",
        "project": "التطوير المستمر (سكن 3 + مَقسوم)",
        "event_title": "قرار قيادي: حذف رفع الصور وتسجيل الوجبات رغم تعب برمجتها",
        "event_story": (
            "بعد تجربة التطبيقين بنفسك في الميدان (Dogfooding)، اكتشفت أن تسجيل الوجبات ورفع الصور داخل الموقع "
            "يبطئان السيرفر ويكرران جهداً يقوم به الواتساب تلقائياً؛ فقررت حذفها فوراً والتحرر من تحيز التكلفة الغارقة."
        ),
        "metrics": {
            "time_saved": "تسريع التطبيق 3 أضعاف على الجوال",
            "cash_or_kpi": "صفر تكلفة خوادم أو تخزين صور",
            "risk_level": "التحرر من Sunk Cost Fallacy",
            "engine_speed": "سقف MAX_RECORDS=150 يحفظ الخفة",
        },
        "circle": {
            "finance": {
                "title": "💰 صفر تكاليف إضافية",
                "impact": "إبقاء الصور والوجبات اللحظية في الواتساب يوفر مساحة التخزين ويبقي المنظومة مجانية بالكامل (Zero-Cost).",
            },
            "code": {
                "title": "⚙️ تقليم الكود وحمايته",
                "impact": "تقليل الدوال غير الضرورية يمنع أخطاء SyntaxError، وضبط سقف السجلات النشطة يحافظ على سرعة الاستجابة.",
            },
            "psych": {
                "title": "🧠 قانون هيك والتحرر النفسي",
                "impact": "قانون هيك: كل زر تحذفه يسرّع قرار المستخدم. التحرر من التكلفة الغارقة يعني أن ولاءك للنتيجة لا لتعبك الماضي.",
            },
            "quality": {
                "title": "📊 التمييز بين اللحظي والتراكمي",
                "impact": "الحدث اللحظي مكانه الواتساب، والحالة التراكمية مكانها التطبيق؛ هذا الفصل هو جوهر إعادة الهندسة (BPR).",
            },
            "human": {
                "title": "🤝 ثقافة التجريب السريع (Fast Fail)",
                "impact": "الاعتراف السريع بأن ميزة ما لا تخدم الواقع الميداني وحذفها هو قمة النضج الإداري والريادي.",
            },
        },
        "generated_output": (
            "🧭 **القاعدة الذهبية المستخلصة:**\n"
            "«لا تتمسك بكودٍ أو خطوةٍ لمجرد أنك تعبت في بنائها؛ ما لا يسرّع حركتك في الميدان أو يزيد وضوحك المالي، حذفه هو الترقية الحقيقية»."
        ),
    },
}

# ==============================================================================
# 3. دالة رسم الدائرة الحية المتحركة (SVG Interactive Ripple Ecosystem)
# ==============================================================================
def render_living_circle(scn: dict):
    c = scn["circle"]
    title = html.escape(scn["event_title"])
    proj = html.escape(scn["project"])

    f_t, f_i = html.escape(c["finance"]["title"]), html.escape(c["finance"]["impact"])
    c_t, c_i = html.escape(c["code"]["title"]), html.escape(c["code"]["impact"])
    p_t, p_i = html.escape(c["psych"]["title"]), html.escape(c["psych"]["impact"])
    q_t, q_i = html.escape(c["quality"]["title"]), html.escape(c["quality"]["impact"])
    h_t, h_i = html.escape(c["human"]["title"]), html.escape(c["human"]["impact"])

    html_code = """
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0;
            padding: 6px;
            background: #090d16;
            color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
            direction: rtl;
        }
        .stage {
            position: relative;
            width: 100%;
            max-width: 1120px;
            margin: 0 auto;
            background: radial-gradient(circle at 50% 48%, #131c31 0%, #090d16 75%);
            border: 1.5px solid rgba(56, 189, 248, 0.25);
            border-radius: 22px;
            padding: 14px;
            box-sizing: border-box;
        }
        svg.connections {
            width: 100%;
            height: 230px;
            display: block;
        }
        @keyframes pulseFlow {
            to { stroke-dashoffset: -36; }
        }
        @keyframes coreGlow {
            0%, 100% { filter: drop-shadow(0 0 10px rgba(16, 185, 129, 0.45)); }
            50% { filter: drop-shadow(0 0 22px rgba(56, 189, 248, 0.85)); }
        }
        .flow-line {
            stroke-dasharray: 7 5;
            animation: pulseFlow 1.2s linear infinite;
        }
        .core-circle {
            animation: coreGlow 2.4s ease-in-out infinite;
        }
        .nodes-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 10px;
            margin-top: 6px;
        }
        .node-card {
            background: #111827;
            border-radius: 15px;
            padding: 12px;
            border: 1.5px solid rgba(255, 255, 255, 0.12);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .node-card:hover {
            transform: translateY(-3px);
        }
        .n-fin { border-top: 4px solid #f59e0b; }
        .n-cod { border-top: 4px solid #38bdf8; }
        .n-psy { border-top: 4px solid #c084fc; }
        .n-qua { border-top: 4px solid #10b981; }
        .n-hum { border-top: 4px solid #fb7185; }
        .node-title {
            font-size: 0.96em;
            font-weight: 900;
            margin-bottom: 6px;
        }
        .node-body {
            font-size: 0.84em;
            color: #cbd5e1;
            line-height: 1.6;
        }
    </style>
    </head>
    <body>
        <div class="stage">
            <svg class="connections" viewBox="0 0 1000 230" preserveAspectRatio="xMidYMid meet">
                <!-- حلقة الربط الخارجية بين جميع التخصصات -->
                <ellipse cx="500" cy="115" rx="410" ry="88" fill="none" stroke="rgba(148,163,184,0.22)" stroke-width="2" />
                <ellipse cx="500" cy="115" rx="410" ry="88" fill="none" stroke="#38bdf8" stroke-width="2.5" class="flow-line" opacity="0.65" />

                <!-- خطوط التفاعل من المركز إلى المحاور الخمسة -->
                <line x1="500" y1="115" x2="110" y2="195" stroke="#f59e0b" stroke-width="2.5" class="flow-line" />
                <line x1="500" y1="115" x2="305" y2="195" stroke="#38bdf8" stroke-width="2.5" class="flow-line" />
                <line x1="500" y1="115" x2="500" y2="195" stroke="#c084fc" stroke-width="2.5" class="flow-line" />
                <line x1="500" y1="115" x2="695" y2="195" stroke="#10b981" stroke-width="2.5" class="flow-line" />
                <line x1="500" y1="115" x2="890" y2="195" stroke="#fb7185" stroke-width="2.5" class="flow-line" />

                <!-- نقاط مضيئة على المحيط -->
                <circle cx="110" cy="195" r="8" fill="#f59e0b" />
                <circle cx="305" cy="195" r="8" fill="#38bdf8" />
                <circle cx="500" cy="195" r="8" fill="#c084fc" />
                <circle cx="695" cy="195" r="8" fill="#10b981" />
                <circle cx="890" cy="195" r="8" fill="#fb7185" />

                <!-- نواة الحدث الحي في المركز -->
                <g class="core-circle">
                    <rect x="235" y="24" width="530" height="92" rx="46" fill="#0f172a" stroke="#10b981" stroke-width="3" />
                    <text x="500" y="58" text-anchor="middle" fill="#6ee7b7" font-size="15" font-weight="800">__PROJ__</text>
                    <text x="500" y="90" text-anchor="middle" fill="#ffffff" font-size="18" font-weight="900">__TITLE__</text>
                </g>
            </svg>

            <div class="nodes-grid">
                <div class="node-card n-fin">
                    <div class="node-title" style="color:#fbbf24;">__F_T__</div>
                    <div class="node-body">__F_I__</div>
                </div>
                <div class="node-card n-cod">
                    <div class="node-title" style="color:#38bdf8;">__C_T__</div>
                    <div class="node-body">__C_I__</div>
                </div>
                <div class="node-card n-psy">
                    <div class="node-title" style="color:#d8b4fe;">__P_T__</div>
                    <div class="node-body">__P_I__</div>
                </div>
                <div class="node-card n-qua">
                    <div class="node-title" style="color:#34d399;">__Q_T__</div>
                    <div class="node-body">__Q_I__</div>
                </div>
                <div class="node-card n-hum">
                    <div class="node-title" style="color:#fda4af;">__H_T__</div>
                    <div class="node-body">__H_I__</div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    html_code = (
        html_code.replace("__PROJ__", proj)
        .replace("__TITLE__", title)
        .replace("__F_T__", f_t)
        .replace("__F_I__", f_i)
        .replace("__C_T__", c_t)
        .replace("__C_I__", c_i)
        .replace("__P_T__", p_t)
        .replace("__P_I__", p_i)
        .replace("__Q_T__", q_t)
        .replace("__Q_I__", q_i)
        .replace("__H_T__", h_t)
        .replace("__H_I__", h_i)
    )
    components.html(html_code, height=495, scrolling=True)


# ==============================================================================
# 4. دالة رسم الخريطة الذهنية الشاملة للمعمارية المعيارية (SVG Mind Map)
# ==============================================================================
def render_architecture_mindmap():
    mindmap_html = """
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0;
            padding: 8px;
            background: #090d16;
            color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
            direction: rtl;
        }
        .wrap {
            background: #0f172a;
            border: 1.5px solid rgba(99, 102, 241, 0.4);
            border-radius: 20px;
            padding: 16px;
        }
        .core-box {
            background: linear-gradient(135deg, #1d4ed8 0%, #6d28d9 100%);
            border: 2px solid #93c5fd;
            border-radius: 18px;
            padding: 14px 20px;
            text-align: center;
            max-width: 720px;
            margin: 0 auto 14px auto;
        }
        .core-box h3 {
            margin: 0 0 6px 0;
            font-size: 1.15em;
            color: #ffffff;
        }
        .formula-pill {
            display: inline-block;
            background: rgba(15, 23, 42, 0.75);
            border: 1px solid #6ee7b7;
            color: #6ee7b7;
            padding: 5px 14px;
            border-radius: 99px;
            font-size: 0.88em;
            font-weight: 800;
        }
        .apps-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 10px;
            margin-bottom: 16px;
        }
        .app-pill {
            background: #161f30;
            border: 1.5px solid #10b981;
            border-radius: 12px;
            padding: 10px 12px;
            font-size: 0.85em;
        }
        .pillars-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(245px, 1fr));
            gap: 12px;
        }
        .pillar {
            background: #111827;
            border-radius: 14px;
            padding: 12px 14px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .pillar h4 {
            margin: 0 0 8px 0;
            font-size: 0.98em;
        }
        .pillar ul {
            margin: 0;
            padding-right: 18px;
            font-size: 0.83em;
            color: #cbd5e1;
            line-height: 1.65;
        }
    </style>
    </head>
    <body>
        <div class="wrap">
            <div class="core-box">
                <h3>🧬 النواة البرمجية المعيارية الواحدة (Modular Architecture)</h3>
                <div class="formula-pill">المعادلة الأم = كيان + حالة بصرية + مؤقت آلي + سجل تراجع (30) + مخرج واتساب</div>
            </div>

            <div class="apps-row">
                <div class="app-pill"><b>🏢 سكن جامعة 3:</b> 90 غرفة × 6 أدوار | دورة مراجعة 3 أيام | تصفير نظافة 5 أيام | بوابة ?basket=1</div>
                <div class="app-pill"><b>🧴 مَقسوم:</b> 4 مقاعد (2+2) | 132 ريال (33/مقعد) | مؤقت 15 دقيقة | رمز إغلاق 9900</div>
                <div class="app-pill"><b>🎾 قروب 99:</b> حجوزات البادل | إغلاق تلقائي للعدد | قوائم انتظار + دعوات واتساب</div>
                <div class="app-pill"><b>🏭 نموذج مكّوك (DIOS):</b> محرك حتمي يعالج قيود المصانع المتعارضة بعائد ROI &gt; 200%</div>
            </div>

            <div class="pillars-grid">
                <div class="pillar" style="border-right: 4px solid #38bdf8;">
                    <h4 style="color:#38bdf8;">1️⃣ هندسة العمليات والبيانات</h4>
                    <ul>
                        <li><b>اللحظي vs التراكمي:</b> الواتساب للوجبات والصور، والتطبيق لما يمتد عبر الأيام.</li>
                        <li><b>الفهرسة O(N):</b> تمريرة واحدة عبر build_room_index لسرعة لحظية.</li>
                        <li><b>الأمان والتزامن:</b> JSON + cache_resource + threading.Lock + undo_stack.</li>
                        <li><b>الحتمية vs التوليدي:</b> الخوارزمية للقرار المالي/اللوجستي، والذكاء للصياغة.</li>
                    </ul>
                </div>
                <div class="pillar" style="border-right: 4px solid #c084fc;">
                    <h4 style="color:#d8b4fe;">2️⃣ علم النفس السلوكي (Behavioral UX)</h4>
                    <ul>
                        <li><b>كانمان (النظام 1 و 2):</b> لمسات سريعة في الممر (1) ومراجعة تحليلية هادئة (2).</li>
                        <li><b>هيك وفيتس:</b> تقليل الخيارات وتكبير أزرار الإبهام (53px–60px) بالأسفل.</li>
                        <li><b>اكتمال الهدف والندرة:</b> شريط 3/4 مقاعد و16/19 غرفة + عداد 15 دقيقة.</li>
                        <li><b>التعزيز الإيجابي:</b> ألوان هادئة (#fda4af) وسبت المُسلّم والدور الذهبي.</li>
                    </ul>
                </div>
                <div class="pillar" style="border-right: 4px solid #10b981;">
                    <h4 style="color:#34d399;">3️⃣ الجودة الشاملة والقيادة</h4>
                    <ul>
                        <li><b>BPR & Lean:</b> اختصار الدورة إلى 3 خطوات (اختيار، حسم، إرسال).</li>
                        <li><b>باريتو وكايزن:</b> التركيز على الـ 20% المتكررة وتطوير المنتج ميدانياً (Dogfooding).</li>
                        <li><b>المترجم الوسيط ودرع العدالة:</b> لغة أوردو للعمال، KPIs للإدارة، وحماية المتعطل.</li>
                        <li><b>التحرر من التكلفة الغارقة:</b> حذف الميزات الثقيلة ورفع الأمان النفسي (Fast Fail).</li>
                    </ul>
                </div>
                <div class="pillar" style="border-right: 4px solid #f59e0b;">
                    <h4 style="color:#fbbf24;">4️⃣ المحاسبة واقتصاديات الوحدة</h4>
                    <ul>
                        <li><b>فصل التدفقات النقدية:</b> عدم الشراء من المورد بالإيراد المعلّق قبل الكاش المحقق.</li>
                        <li><b>اقتصاديات الوحدة:</b> 33 ريالاً للمقعد بدل 66 ريالاً (وفر 50% واضح مسبقاً).</li>
                        <li><b>طرح كثيرات الحدود:</b> صافي الربح TP(x) = TR(x) - TC(x) ونقطة التعادل.</li>
                        <li><b>الوضوح العملي:</b> معادلة بسيطة تُنفذ في 5 ثوانٍ أقوى من تعقيد معطّل.</li>
                    </ul>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    components.html(mindmap_html, height=530, scrolling=True)


# ==============================================================================
# 5. رأس الصفحة واختيار السيناريو التفاعلي
# ==============================================================================
if "active_scn" not in st.session_state:
    st.session_state["active_scn"] = "sakan_clean"

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">🌐 مختبر المنظومة الحية: من العشوائية الورقية إلى هندسة النظم الرشيقة</div>
        <div class="hero-desc">
            اضغط على أي حدث ميداني أو تجاري أدناه وشاهد كيف تتفاعل <b>الدائرة الكاملة</b> (المال، البرمجة، علم النفس، الجودة، والقيادة) في لحظة واحدة
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_sim, tab_story, tab_compare, tab_sandbox = st.tabs(
    [
        "🎛️ 1. محاكي الدائرة الحية (اضغط وشاهد الأثر)",
        "📖 2. القصة الكاملة والخريطة الذهنية",
        "⚖️ 3. كيف كنا وكيف صرنا (التحول الجذري)",
        "🧮 4. مختبر الحسابات والقرارات (What-If)",
    ]
)

# ==============================================================================
# التبويب 1: محاكي الدائرة الحية
# ==============================================================================
with tab_sim:
    st.markdown("#### 👇 اختر حدثاً واقعياً واضغط لتشغيل سلسلة التفاعل:")
    scn_keys = list(SCENARIOS.keys())
    row1 = st.columns(3)
    row2 = st.columns(3)
    slots = [row1[0], row1[1], row1[2], row2[0], row2[1], row2[2]]

    for idx, k in enumerate(scn_keys):
        with slots[idx]:
            if st.button(SCENARIOS[k]["btn"], key=f"btn_scn_{k}", use_container_width=True):
                st.session_state["active_scn"] = k

    cur = SCENARIOS[st.session_state["active_scn"]]

    # مؤشرات التأثير الفوري للضغطة
    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(f"<div class='kpi-card'><div class='kpi-lbl'>⏱️ أثر الوقت والجهد</div><div class='kpi-val' style='color:#38bdf8;'>{cur['metrics']['time_saved']}</div></div>", unsafe_allow_html=True)
    m2.markdown(f"<div class='kpi-card'><div class='kpi-lbl'>💰 الأثر المالي / KPI</div><div class='kpi-val' style='color:#10b981;'>{cur['metrics']['cash_or_kpi']}</div></div>", unsafe_allow_html=True)
    m3.markdown(f"<div class='kpi-card'><div class='kpi-lbl'>🛡️ الحماية والجودة</div><div class='kpi-val' style='color:#fbbf24;'>{cur['metrics']['risk_level']}</div></div>", unsafe_allow_html=True)
    m4.markdown(f"<div class='kpi-card'><div class='kpi-lbl'>⚙️ المحرك البرمجي</div><div class='kpi-val' style='color:#c084fc;'>{cur['metrics']['engine_speed']}</div></div>", unsafe_allow_html=True)

    st.markdown("")
    render_living_circle(cur)

    col_s, col_o = st.columns([1.3, 1])
    with col_s:
        st.markdown(
            f"""
            <div class="story-card">
                <b>🎬 ماذا حدث خلف الكواليس في هذه اللحظة؟</b><br>
                {cur['event_story']}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_o:
        st.markdown(
            f"""
            <div class="output-box">
                {cur['generated_output'].replace(chr(10), '<br>')}
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==============================================================================
# التبويب 2: القصة الكاملة والخريطة الذهنية
# ==============================================================================
with tab_story:
    st.markdown("### 🗺️ الخريطة الذهنية الشاملة للمنظومة")
    render_architecture_mindmap()

    st.markdown("### 📖 قصة التحول في 5 فصول مترابطة")

    chapters = [
        (
            "الفصل الأول: فخ الذاكرة البشرية وازدواجية الورق",
            "بدأت القصة في الميدان بين 90 غرفة موزعة على 6 أدوار (M2 إلى د4)، مع مهام يومية متداخلة: توزيع وجبات، متابعة سخانات، صيانة مكيفات، ومبيدات حشرية. كان الاعتماد على الورقة ثم نقلها للجوال يستنزف ساعات طويلة، والأخطر أن الحالات التي تمتد عبر الأيام (مثل مراجعة السخان بعد 3 أيام) كانت تضيع في زحمة الرسائل اليومية.",
        ),
        (
            "الفصل الثاني: اكتشاف المعادلة المعيارية الواحدة (على خطى مكّوك)",
            "هنا جاءت نقلة إعادة الهندسة (BPR): بدلاً من نسخ الورقة إلى الشاشة، فرّقنا بين «الحدث اللحظي» (الوجبات والصور مكانها الواتساب) و«الحالة التراكمية» (مكانها التطبيق). واكتشفنا أن النواة البرمجية الواحدة (كيان + حالة بصرية + مؤقت + تراجع + مخرج واتساب) تصلح لإدارة 90 غرفة في السكن، كما تصلح لإدارة 4 مقاعد في «مَقسوم» وحجوزات البادل في «قروب 99»، تماماً مثل محرك DIOS الحتمي في «مكّوك».",
        ),
        (
            "الفصل الثالث: هندسة الدماغ البشري (علم النفس السلوكي)",
            "أدركنا أن المشرف في الممر يفكر بـ «النظام الأول» السريع لكانمان؛ فكبرنا أزرار الإبهام (53–60px) في الأسفل (قانون فيتس)، وقللنا الخيارات (قانون هيك)، وجعلنا الغرف النظيفة تتبخر («تشك تشك») مع القفز لأقرب غرفة غير مفحوصة. وفي «مَقسوم» أزلنا احتكاك رفع الإيصال عند الحجز، ودمجنا الارتكاز السعري (33 vs 66 ريالاً) مع تأثير اكتمال الهدف (3/4 مقاعد) ومؤقت الـ 15 دقيقة (الندرة الزمنية).",
        ),
        (
            "الفصل الرابع: حارس السيولة والتحرر من التكلفة الغارقة",
            "محاسبياً، وضعنا جداراً فولاذياً بين «الإيراد المعلّق» و«الكاش المحقق»؛ فلا تُشترى باقة 2+2 (132 ريالاً) من المورد إلا بعد اكتمال الدفع (4/4) وإغلاق السلة بالرمز 9900 المحمي بـ hmac.compare_digest. وبرمجياً، تحررنا من «تحيز التكلفة الغارقة» فحذفنا ميزات تعبنا في برمجتها (كرفع الصور والوجبات) لأن حذفها ضاعف سرعة التطبيق وخفف الحمل عن السيرفر.",
        ),
        (
            "الفصل الخامس: القيادة التحويلية، درع العدالة، وحدود التكنولوجيا",
            "التكنولوجيا تحسم الحسابات والقيود، لكنها لا تحل محل الذكاء الاجتماعي. لذلك عمل التطبيق كـ «مترجم وسيط»: رسالة أوردو واضحة للعامل، مؤشرات KPIs مضغوطة للإدارة، بوابة ?basket=1 و«الدور الذهبي» لتعزيز السكان إيجابياً دون إحراج، و«درع العدالة 🛡️» لمنع مخالفة أي غرفة تنتظر إصلاحاً من المشغل.",
        ),
    ]

    for ch_title, ch_body in chapters:
        st.markdown(
            f"""
            <div class="story-card">
                <b style="color:#38bdf8; font-size:1.05em;">{ch_title}</b><br>
                {ch_body}
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==============================================================================
# التبويب 3: كيف كنا وكيف صرنا
# ==============================================================================
with tab_compare:
    st.markdown("### ⚖️ المقارنة الجذرية: كيف كنا وكيف صرنا؟")

    comparisons = [
        (
            "1️⃣ إدارة الجولة الميدانية والزمن",
            "❌ **كيف كنا:** مسار خطي جامد، كتابة أرقام الغرف يدوياً، تذكر مواعيد المراجعة بالذهن، واستغراق ~4.5 ساعات في الفحص والنقل والتنسيق.",
            "✅ **كيف صرنا:** رادار عشوائي يقفز لأقرب غرفة غير مفحوصة، شبكة متبخرة («تشك تشك»)، تصفير تلقائي للنظيفة بعد 5 أيام، ومراجعة آلية كل 3 أيام في ~72 دقيقة (توفير 73%).",
        ),
        (
            "2️⃣ التواصل بين المشرف والعامل والإدارة",
            "❌ **كيف كنا:** رسائل نصية طويلة يضيع فيها العامل الناطق بالأوردو، وتقارير إدارية مبعثرة تذكر كل غرفة في سطر مستقل.",
            "✅ **كيف صرنا:** مترجم وسيط ذكي: أيقونات ثنائية اللغة (عربي/أوردو) للعامل، وتقرير KPIs مضغوط للإدارة (`من 101 إلى 116`) مع رصد بؤر باريتو (80/20).",
        ),
        (
            "3️⃣ التعامل مع السكان والعملاء",
            "❌ **كيف كنا:** أسلوب رقابي عقابي يولّد التوتر، ألوان حمراء صارخة، وتعقيد العميل بطلب إثباتات قبل حجز المقعد.",
            "✅ **كيف صرنا:** تعزيز إيجابي (`🌟 نظيفة`، `الدور الذهبي`، وبوابة `?basket=1` لحفظ الكرامة)، درع عدالة (`🛡️`) يحمي المتعطل، وحجز بلمسة واحدة (`Zero-Friction`) مع عداد 15 دقيقة.",
        ),
        (
            "4️⃣ السيولة المالية واقتصاديات الوحدة",
            "❌ **كيف كنا:** الخلط بين الحجوزات المعلقة والكاش الفعلي، أو المخاطرة بشراء كميات قبل اكتمال المشترين مما يجمد رأس المال.",
            "✅ **كيف صرنا:** فصل صارم بين الإيراد المعلّق والمحقق، تسعير مسبق واضح (`33 ريالاً` بدل `66 ريالاً` = توفير 50%)، وعدم طلب الباقة قبل اكتمال `4/4` وإغلاقها بالرمز `9900`.",
        ),
        (
            "5️⃣ هندسة البرمجيات واستقرار البيانات",
            "❌ **كيف كنا:** بيانات متطايرة في `session_state` تضيع عند التحديث، تضارب عند الضغط المتزامن، وخوف من الخطأ لغياب التراجع.",
            "✅ **كيف صرنا:** تخزين دائم في JSON مع `@st.cache_resource` وقفل `threading.Lock`، فهرسة $O(N)$ لحظية، مكدس تراجع لـ 30 خطوة (`undo_stack`)، وسقف أداء يحمي السيرفر.",
        ),
        (
            "6️⃣ القرار التطويري وتصميم الواجهة",
            "❌ **كيف كنا:** التمسك بكل ميزة تمت برمجتها (التكلفة الغارقة) وحشر الشاشة بالأزرار والحقول المتشابهة.",
            "✅ **كيف صرنا:** تطبيق قانون هيك وفيتس، فصل النظام الأول (إدخال سريع) عن النظام الثاني (مراجعة هادئة)، وحذف كل ميزة لا تضيف قيمة ميدانية حقيقية.",
        ),
    ]

    for dim_title, before_txt, after_txt in comparisons:
        st.markdown(f"#### {dim_title}")
        c_b, c_a = st.columns(2)
        with c_b:
            st.markdown(f"<div class='compare-before'>{before_txt}</div>", unsafe_allow_html=True)
        with c_a:
            st.markdown(f"<div class='compare-after'>{after_txt}</div>", unsafe_allow_html=True)

# ==============================================================================
# التبويب 4: مختبر التجارب والحسابات (What-If Sandbox)
# ==============================================================================
with tab_sandbox:
    st.markdown("### 🧮 مختبر «ماذا لو؟» — جرّب الأرقام بنفسك وشاهد القرار الحتمي")

    sb1, sb2 = st.columns(2)

    with sb1:
        st.markdown("#### 1️⃣ محاكي السيولة واختيار الباقة في «مَقسوم»")
        paid_seats = st.slider("عدد المقاعد المدفوعة فعلياً (كاش محقق):", 0, 8, 4)
        sell_price = st.number_input("سعر بيع المقعد للعميل (ريال):", min_value=33.0, max_value=66.0, value=33.0, step=1.0)
        fixed_cost = st.number_input("مصاريف التغليف/التوصيل الثابتة للسلة (ريال):", min_value=0.0, max_value=50.0, value=0.0, step=5.0)

        realized_cash = paid_seats * sell_price
        customer_saving_pct = round(((66.0 - sell_price) / 66.0) * 100, 1)

        st.write(f"• **الكاش المحقق الفعلي في حسابك:** `{realized_cash:.0f} ريال` | **توفير العميل:** `{customer_saving_pct}%`")

        if paid_seats < 4:
            st.error(f"⛔ **قرار حارس السيولة:** ممنوع الشراء من المورد! متبقي `{4 - paid_seats}` مقعد مؤكد لإكمال باقة `2+2` (132 ريالاً).")
        elif paid_seats < 6:
            profit_4 = (4 * sell_price) - (132.0 + fixed_cost)
            st.success(f"✅ **القرار الحتمي الأمثل:** اشترِ **باقة 2+2 (4 عبوات بـ 132 ريالاً)** | صافي ربحك: `{profit_4:.0f} ريال` | المخزون الراكد: `صفر`.")
        else:
            profit_6 = (6 * sell_price) - (180.0 + fixed_cost)
            st.success(f"🚀 **القرار الحتمي الأمثل:** اشترِ **باقة 3+3 (6 عبوات بـ 180 ريالاً)** | صافي ربحك: `{profit_6:.0f} ريال` | المخزون الراكد: `صفر`.")

    with sb2:
        st.markdown("#### 2️⃣ محاكي الوفورات التشغيلية في «سكن جامعة 3»")
        rooms_per_day = st.slider("عدد الغرف المفحوصة يومياً:", 15, 90, 90)
        days_month = st.slider("أيام الجولات في الشهر:", 10, 30, 22)

        old_hours = (rooms_per_day * 3.0 * days_month) / 60.0
        new_hours = (rooms_per_day * 0.8 * days_month) / 60.0
        saved_hours = old_hours - new_hours

        st.write(f"• **الجهد الشهري بالطريقة التقليدية:** `{old_hours:.1f} ساعة`")
        st.write(f"• **الجهد الشهري بمنظومة «تشك تشك»:** `{new_hours:.1f} ساعة`")
        st.info(f"⚡ **صافي الوقت المسترد شهرياً:** `{saved_hours:.1f} ساعة` (تُستثمر في التطوير وقيادة الفريق بدل الكتابة اليدوية).")

    st.markdown("---")
    st.markdown("#### 3️⃣ خريطة الترقية القادمة (الانتقال من JSON المحلي إلى السحابة الدائمة)")
    st.info(
        "عندما تقرر فتح **«مَقسوم»** للجمهور العام على نطاق واسع أو حفظ أرشيف سنوي لـ **«سكن جامعة 3»** لا يتأثر بإعادة تشغيل خادم Streamlit:\n"
        "1. استبدل القراءة/الكتابة داخل دالتي `load_db()` و `save_db()` فقط بجدول في **Supabase** مع الإبقاء على `threading.Lock`.\n"
        "2. اجعل واجهة الجمهور تعرض تبويب **الحجز والعداد التنازلي** فقط، واحجب لوحة **تأكيد التحويلات والتقارير** خلف الرمز الإداري `9900`."
    )
