import html
import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. إعداد الصفحة والهوية البصرية (RTL عربي احترافي)
# ==============================================================================
st.set_page_config(
    page_title="التطبيق التجريبي الشامل 2026 | فارس العصيمي",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
html, body, .stApp {
    direction: rtl; text-align: right;
    background-color: #080c14 !important; color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
}
.block-container { max-width: 1220px !important; padding: 0.9rem 1.2rem 3rem 1.2rem !important; }
.hero-box {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #064e3b 100%);
    border: 2px solid #10b981; border-radius: 20px; padding: 18px 24px; margin-bottom: 14px;
}
.hero-title { font-size: 1.52em; font-weight: 900; color: #ffffff; margin-bottom: 4px; }
.hero-sub { font-size: 0.95em; color: #cbd5e1; line-height: 1.6; }
.kpi-box {
    background: #111827; border: 1.5px solid rgba(255,255,255,0.12);
    border-radius: 14px; padding: 11px 12px; text-align: center;
}
.kpi-lbl { font-size: 0.8em; color: #94a3b8; font-weight: 700; }
.kpi-val { font-size: 1.26em; font-weight: 900; margin-top: 4px; }
.panel-gold {
    background: linear-gradient(135deg, #172036 0%, #0f172a 100%);
    border: 2px solid #f59e0b; border-radius: 16px; padding: 15px 18px; line-height: 1.75;
}
.panel-green {
    background: #0b1324; border: 1.5px solid #10b981;
    border-radius: 14px; padding: 14px 16px; line-height: 1.7;
}
.audit-del { background: rgba(244, 63, 94, 0.10); border: 1.5px solid rgba(253, 164, 175, 0.45); border-radius: 14px; padding: 13px; height: 100%; }
.audit-keep { background: rgba(56, 189, 248, 0.10); border: 1.5px solid rgba(56, 189, 248, 0.45); border-radius: 14px; padding: 13px; height: 100%; }
.audit-new { background: rgba(16, 185, 129, 0.12); border: 1.5px solid rgba(52, 211, 153, 0.55); border-radius: 14px; padding: 13px; height: 100%; }
div.stButton > button {
    border-radius: 14px !important; min-height: 54px !important; font-weight: 800 !important;
    font-size: 0.91em !important; border: 1.5px solid rgba(56, 189, 248, 0.35) !important;
    background: #161f30 !important; color: #f8fafc !important;
}
div.stButton > button:hover { border-color: #10b981 !important; background: #1e293b !important; }
</style>
""",
    unsafe_allow_html=True,
)

# ==============================================================================
# 2. قاعدة البيانات التفاعلية للتشابك والتفاعل (6 سيناريوهات محدّثة 2026)
# ==============================================================================
INTERLOCK_SCENARIOS = {
    "spatial_route": {
        "btn": "🗺️ 1. الترتيب المكاني للمراجعة (توفير المصعد)",
        "project": "سكن جامعة 3 — ترقية 2026 للمسار الميداني",
        "title": "فرز المراجعات حسب الدور (M2 ➔ د4) بدل القفز العشوائي",
        "kpis": {
            "time": "توفير 50% من حركة المصعد والدرج",
            "finance": "رفع طاقة الإشراف بدون توظيف إضافي",
            "risk": "عدم نسيان أي غرفة في الدور الواحد",
            "code": "فرز حتمي (floor_code, room_code)",
        },
        "nodes": {
            "risk": ("🛡️ إدارة المخاطر", "إنهاء كل ملاحظات الدور قبل مغادرته يمنع سقوط أي مخالفة سهواً."),
            "finance": ("💰 الكفاءة الاقتصادية", "اختصار زمن المراجعة اليومية من 45 دقيقة إلى 20 دقيقة."),
            "code": ("⚙️ الكود المحدّث", "استبدال الفرز بالتكرار فقط بالفرز المكاني المركّب مع فواصل بصرية لكل دور."),
            "psych": ("🧠 علم النفس (Flow State)", "الحركة الخطية المنظمة داخل الدور الواحد تحافظ على تركيز الدماغ وتمنع التشتت."),
            "quality": ("📊 منهجية Lean", "القضاء على هدر الحركة غير الضرورية (Motion Waste) أحد أركان Lean السبعة."),
            "legal": ("⚖️ الحوكمة والتوثيق", "توثيق إغلاق كل دور بالكامل في سجل Audit Log."),
        },
        "advisor": "النظام يجمع كل مهام الدور الواحد تحت ترويسة واحدة، فتُنهي الدور الثاني بالكامل قبل الصعود للدور الثالث.",
        "script": "«يا شباب، مراجعتنا اليوم تبدأ بالدور الأول ثم الثاني بالترتيب، ننهي كل دور بالكامل في 5 دقائق».",
    },
    "voice_cmd": {
        "btn": "🎙️ 2. الإدخال السريع بالصوت/النص (304 صوبر ومكيف)",
        "project": "سكن جامعة 3 — واجهة Zero-Tap 2026",
        "title": "تنفيذ أمرين معاً بجملة صوتية واحدة: '304 صوبر ومكيف'",
        "kpis": {
            "time": "تسجيل حالتين في 3 ثوانٍ",
            "finance": "دقة تحديد القطعة (صوبر) من أول لحظة",
            "risk": "تفعيل درع العدالة 🛡️ تلقائياً",
            "code": "محرك Regex ذكي + قفل تزامن",
        },
        "nodes": {
            "risk": ("🛡️ إدارة المخاطر", "سرعة التوثيق تمنع تأجيل تسجيل الأعطال أثناء المشي في الممرات."),
            "finance": ("💰 اقتصاديات الصيانة", "تحديد كلمة 'صوبر' يوجّه السباك لإحضار العوامة مباشرة دون زيارة استكشافية."),
            "code": ("⚙️ الكود المحدّث", "دالة execute_quick_voice_command تحلل الأرقام العربية/الإنجليزية وتنفذ المهام دفعة واحدة."),
            "psych": ("🧠 قانون فيتس والنظام الأول", "الاعتماد على ميكروفون لوحة مفاتيح الآيباد يلغي البحث عن الأزرار أثناء الحركة."),
            "quality": ("📊 دمج العمليات (BPR)", "دمج اختيار الدور + اختيار الغرفة + تسجيل الصيانة + تفعيل الدرع في أمر واحد."),
            "legal": ("⚖️ دقة السجل", "تسجيل البلاغ في لحظة المشاهدة الفورية يرفع موثوقية البيانات."),
        },
        "advisor": "بمجرد نطق أو كتابة '304 صوبر ومكيف'، ينتقل النظام لغرفة 304، يسجل بلاغ السباكة والتكييف، ويفعّل درع العدالة.",
        "script": "إملاء مباشر في خانة الأمر السريع: «304 صوبر ومكيف» ➔ ينفذ فوراً ويجهز رسالة الأوردو للعامل.",
    },
    "resident_verify": {
        "btn": "👍 3. إغلاق الحلقة عبر الساكن (?verify=1)",
        "project": "سكن جامعة 3 — إدارة الجودة الشاملة TQM",
        "title": "تحويل البلاغ إلى 'بانتظار تأكيد الساكن 👍' بدل الإغلاق الشكلي",
        "kpis": {
            "time": "إلغاء الحاجة لإعادة فحص المشرف",
            "finance": "عدم صرف مستحقات إصلاح شكلي غير مكتمل",
            "risk": "منع تكرار الأعطال بعد يومين",
            "code": "بوابة مستقلة ?verify=1 + إعادة فتح آلية",
        },
        "nodes": {
            "risk": ("🛡️ إدارة المخاطر", "كشف الإصلاحات الترقيعية فوراً قبل أن يتفاقم العطل أو يتلف الجهاز."),
            "finance": ("💰 حوكمة المقاولين", "ربط الإغلاق النهائي برضا المستفيد الفعلي يضمن جودة العمل مقابل المال."),
            "code": ("⚙️ الكود المحدّث", "حالة REP_VERIFY تربط رد الفني بتأكيد الساكن، وإذا رفض الساكن يُعاد فتح البلاغ تلقائياً."),
            "psych": ("🧠 صوت العميل (Voice of Customer)", "إشراك الساكن في تقييم الإصلاح يرفع شعوره بالاهتمام والعدالة."),
            "quality": ("📊 إغلاق حلقة الجودة (TQM)", "المعيار الحديث للجودة لا يكتفي بقول الفني 'تم'، بل يتحقق من النتيجة عند المستفيد."),
            "legal": ("⚖️ إثبات الإنجاز", "تأكيد الساكن الرقمي حجة قاطعة تثبت أن الخدمة قُدمت بالكامل."),
        },
        "advisor": "عندما يرد العامل '✅ تصلّح'، ينتقل البلاغ لقائمة التأكيد؛ يمسح الساكن ملصق ?verify=1 ويؤكد جودة التبريد أو السباكة.",
        "script": "«يا راعي غرفة 304، الفني أفاد بإصلاح المكيف، امسح الملصق وأكّد لنا إذا التبريد ممتاز 👍».",
    },
    "predictive_plumb": {
        "btn": "🔮 4. التنبؤ الوقائي (بؤرة صوبر السباكة)",
        "project": "سكن جامعة 3 — الصيانة الاستباقية 2026",
        "title": "اكتشاف تكتل 💧 في الدور الثاني واقتراح مسح وقائي شامل",
        "kpis": {
            "time": "إغلاق الدور كاملاً في 15 دقيقة",
            "finance": "80 ريال وقائي vs 1,600 ريال تلف",
            "risk": "منع تسرب المياه للأسقف والكهرباء",
            "code": "محرك Counter يراقب البؤر تلقائياً",
        },
        "nodes": {
            "risk": ("🛡️ الوقاية قبل الكارثة", "إيقاف التسربات الصغيرة يمنع تلف الجبس وانزلاق السكان وتماس الإضاءة."),
            "finance": ("💰 عائد الوقاية (ROI > 1900%)", "استبدال 4 عوامات صوبر بـ 80 ريالاً يوفر 1,520 ريالاً من تكاليف التلف وفواتير المياه."),
            "code": ("⚙️ الكود المحدّث", "دالة compute_insights_and_predictions تولّد بطاقة تحذير ورسالة واتساب جاهزة للمهندس."),
            "psych": ("🧠 مخاطبة الفني بلغته", "تحديد القطعة (صوبر سيفون) وعدد القطع المطلوبة يريح الفني ويسرّع استجابته."),
            "quality": ("📊 قاعدة باريتو (80/20)", "توجيه الجهد الوقائي نحو الـ 20% من الأدوار التي تسبب 80% من البلاغات."),
            "legal": ("⚖️ حماية الأصول", "تقليل مطالبات الصيانة الجسيمة وإطالة العمر الافتراضي للمبنى."),
        },
        "advisor": "بمجرد تسجيل بلاغين سباكة 💧 في دور واحد، يقترح النظام عقد اجتماع 10 دقائق مع السباك لمسح صوبر الدور كاملاً.",
        "script": "«يا مهندس السباكة 💧، عندنا بؤرة تهريب في الدور الثاني؛ جهّز 6 عوامات صوبر نمسح الدور كامل اليوم».",
    },
    "maqsoom_isolation": {
        "btn": "🔐 5. عزل جمهور «مَقسوم» عن الإدارة برمز 9900",
        "project": "مَقسوم — الأمان التجاري وحارس السيولة",
        "title": "العميل يرى الحجز والعداد فقط، والإدارة محمية بـ hmac 9900",
        "kpis": {
            "time": "حجز العميل في 4 ثوانٍ",
            "finance": "132 ريال كاش محقق قبل الشراء",
            "risk": "صفر عبث إداري أو عجز نقدي",
            "code": "تشفير hmac.compare_digest + RLock",
        },
        "nodes": {
            "risk": ("🛡️ إدارة المخاطر المالية والأمنية", "حجب أزرار تأكيد الدفع والتصفير عن الجمهور، ومنع الشراء بالإيراد المعلّق."),
            "finance": ("💰 اقتصاديات الوحدة (2+2)", "33 ريالاً للمقعد بدل 66 ريالاً (وفر 50%)، مع تطابق تام بين الكاش المحقق وتكلفة الباقة."),
            "code": ("⚙️ الكود المحدّث", "واجهة نظيفة للعميل + بوابة إدارة مشفرة برمز 9900 + إسقاط آلي للمقاعد بعد 15 دقيقة."),
            "psych": ("🧠 Zero-Friction + Goal Gradient", "تبسيط شاشة العميل يرفع معدل إتمام الحجز، وشريط 3/4 يحفزه لنشر الرابط."),
            "quality": ("📊 الوضوح العملي", "فصل مسار العميل عن مسار التاجر يمنع الأخطاء والارتباك."),
            "legal": ("⚖️ حماية البيانات", "عدم كشف أرقام الجوالات الكاملة أو لوحة الحسابات للزوار."),
        },
        "advisor": "العميل يرى شريط التقدم (3/4) والعداد (15 دقيقة) فقط؛ وعند اكتمال التحويل تدخل أنت برمز 9900 لتأكيد الكاش وطلب الباقة.",
        "script": "«باقي مقعد واحد وتُغلق سلة (2+2) بـ 33 ريالاً فقط للمقعد (توفير 50%) — احجز قبل انتهاء العداد!».",
    },
    "bloat_cleanup": {
        "btn": "✂️ 6. تطهير الكود من الحشو (تحيز التكلفة الغارقة)",
        "project": "هندسة البرمجيات الرشيقة 2026",
        "title": "حذف الميزات الثقيلة والبطاقات النظرية لرفع السرعة 3 أضعاف",
        "kpis": {
            "time": "استجابة لحظية على الجوال والآيباد",
            "finance": "صفر تكاليف خوادم أو تخزين صور",
            "risk": "تقليل أخطاء الواجهة والضغط الخاطئ",
            "code": "تخفيض حجم الكود التشغيلي 35%",
        },
        "nodes": {
            "risk": ("🛡️ تقليل سطح الأخطاء", "كل سطر كود غير مستخدم هو مصدر محتمل للأعطال؛ حذفه يرفع استقرار التطبيق."),
            "finance": ("💰 صفر هدر (Lean Muda)", "إبقاء الصور والوجبات اللحظية في الواتساب يوفر مساحة السيرفر ويبقي النظام مجانياً."),
            "code": ("⚙️ الكود المحدّث", "إزالة الشروحات الأكاديمية من شاشة الميدان واستبدال 4 أزرار إيشيكاوا بقائمة منسدلة خفيفة."),
            "psych": ("🧠 قانون هيك والتحرر النفسي", "تخليص الشاشة من الضجيج البصري يريح العين ويسرّع قرار الإبهام."),
            "quality": ("📊 Dogfooding (التجربة الميدانية)", "تطوير التطبيق بناءً على احتكاك الواقع الفعلي لا الافتراضات النظرية."),
            "legal": ("⚖️ التركيز على الجوهر", "حفظ البيانات الجوهرية (المخالفات، الصيانة، والتدقيق) بأعلى كفاءة."),
        },
        "advisor": "القاعدة المعتمدة: شاشة الميدان للسرعة والرقم فقط، ومختبر المحاكاة للتعلم والتحليل العميق.",
        "script": "«ما لا يسرّع خطوتك في الممر أو يحمي كاشك في التجارة، حذفه هو الترقية الحقيقية».",
    },
}

# ==============================================================================
# 3. رسم الخريطة الذهنية التفاعلية الشاملة (SVG Mind Map 2026)
# ==============================================================================
def render_master_mindmap():
    mm_html = """
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0; padding: 8px; background: #080c14; color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
            direction: rtl;
        }
        .wrap {
            background: radial-gradient(circle at 50% 25%, #16223b 0%, #090d16 80%);
            border: 1.5px solid rgba(16, 185, 129, 0.45);
            border-radius: 22px; padding: 16px;
        }
        .core {
            background: linear-gradient(135deg, #059669 0%, #1d4ed8 100%);
            border: 2.5px solid #6ee7b7; border-radius: 18px;
            padding: 14px 20px; text-align: center; max-width: 860px; margin: 0 auto 14px auto;
            box-shadow: 0 0 25px rgba(16, 185, 129, 0.3);
        }
        .core h3 { margin: 0 0 6px 0; font-size: 1.15em; color: #ffffff; }
        .eq {
            display: inline-block; background: rgba(8, 12, 20, 0.85);
            border: 1px solid #fbbf24; color: #fde047; padding: 5px 14px;
            border-radius: 99px; font-size: 0.86em; font-weight: 800;
        }
        .grid {
            display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 12px;
        }
        .card {
            background: #111827; border-radius: 14px; padding: 13px;
            border: 1px solid rgba(255,255,255,0.12);
        }
        .card h4 { margin: 0 0 8px 0; font-size: 0.98em; }
        .card ul { margin: 0; padding-right: 18px; font-size: 0.83em; color: #cbd5e1; line-height: 1.65; }
    </style>
    </head>
    <body>
        <div class="wrap">
            <div class="core">
                <h3>🧬 الخريطة الذهنية المتشابكة للمنظومة المنقّاة 2026</h3>
                <div class="eq">المعادلة الحاكمة = نواة معيارية O(N) + إيموجي/صوت + حواجز مخاطر (SLA &amp; Shield) + عزل مالي 9900</div>
            </div>
            <div class="grid">
                <div class="card" style="border-top: 4px solid #10b981;">
                    <h4 style="color:#34d399;">1️⃣ السرعة الميدانية (سكن جامعة 3)</h4>
                    <ul>
                        <li><b>الشبكة المتبخرة (تشك تشك):</b> إخفاء المنجز + قفز لأقرب غرفة بيضاء.</li>
                        <li><b>الإملاء الصوتي/النصي:</b> '304 صوبر ومكيف' ينفذ حالتين في 3 ثوانٍ.</li>
                        <li><b>الفرز المكاني للمراجعة:</b> ترتيب المهام حسب الدور (M2 ➔ د4) لتوفير المصعد.</li>
                        <li><b>إغلاق الحلقة (?verify=1):</b> الساكن يؤكد جودة الإصلاح بنفسه.</li>
                    </ul>
                </div>
                <div class="card" style="border-top: 4px solid #f59e0b;">
                    <h4 style="color:#fbbf24;">2️⃣ إدارة المخاطر والتنبؤ الوقائي</h4>
                    <ul>
                        <li><b>درع العدالة (🛡️):</b> منع مخالفة أي غرفة تنتظر صيانة أو مبيداً.</li>
                        <li><b>تصعيد SLA 48 ساعة:</b> كشف تأخر المقاول بالأرقام وربطه بالمستخلص.</li>
                        <li><b>التنبؤ الوقائي (باريتو):</b> مسح صوبر السباكة بـ 80 ريالاً يمنع تلف 1,600 ريال.</li>
                        <li><b>سجل التدقيق (Audit Log):</b> توثيق زمني غير قابل للتلاعب يحمي المسؤولية.</li>
                    </ul>
                </div>
                <div class="card" style="border-top: 4px solid #38bdf8;">
                    <h4 style="color:#7dd3fc;">3️⃣ الأمان التجاري والسيولة (مَقسوم)</h4>
                    <ul>
                        <li><b>عزل الواجهات:</b> شاشة حجز نظيفة للجمهور، ولوحة إدارة مشفرة بـ 9900.</li>
                        <li><b>حارس السيولة:</b> ممنوع الشراء بالإيراد المعلّق قبل اكتمال 132 ريالاً كاش.</li>
                        <li><b>مخصص المخاطر:</b> إدراج R_reserve في معادلة نقطة التعادل لحماية رأس المال.</li>
                        <li><b>الندرة واكتمال الهدف:</b> توفير 50% + شريط 3/4 + مؤقت 15 دقيقة.</li>
                    </ul>
                </div>
                <div class="card" style="border-top: 4px solid #c084fc;">
                    <h4 style="color:#d8b4fe;">4️⃣ التطهير من الحشو والقيادة التحويلية</h4>
                    <ul>
                        <li><b>التحرر من التكلفة الغارقة:</b> حذف رفع الصور والوجبات والشروحات النظرية.</li>
                        <li><b>المترجم الوسيط:</b> إيموجي وأوردو للعامل، ومؤشرات KPIs مضغوطة للإدارة.</li>
                        <li><b>التعزيز الإيجابي:</b> سبت المُسلّم (?basket=1) والدور الذهبي 🏆 لحفظ الكرامة.</li>
                        <li><b>قابلية التوسع (مكّوك):</b> نفس النواة تصلح للسكن، التجارة، والمصانع.</li>
                    </ul>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    components.html(mm_html, height=430, scrolling=True)


# ==============================================================================
# 4. رسم الدائرة السداسية المتحركة للتفاعل الفوري
# ==============================================================================
def render_interlock_circle(scn: dict):
    n = scn["nodes"]
    title = html.escape(scn["title"])
    proj = html.escape(scn["project"])

    specs = [
        ("risk", "#f59e0b"),
        ("finance", "#10b981"),
        ("code", "#38bdf8"),
        ("psych", "#c084fc"),
        ("quality", "#34d399"),
        ("legal", "#fb7185"),
    ]
    cards_html = ""
    for k, col in specs:
        t, b = html.escape(n[k][0]), html.escape(n[k][1])
        cards_html += f"""
        <div class="node" style="border-top: 4px solid {col};">
            <div class="ntitle" style="color:{col};">{t}</div>
            <div class="nbody">{b}</div>
        </div>
        """

    raw_html = """
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0; padding: 6px; background: #080c14; color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
            direction: rtl;
        }
        .stage {
            background: radial-gradient(circle at 50% 45%, #162038 0%, #080c14 78%);
            border: 1.5px solid rgba(16, 185, 129, 0.35);
            border-radius: 22px; padding: 14px;
        }
        svg.net { width: 100%; height: 220px; display: block; }
        @keyframes pulseLine { to { stroke-dashoffset: -40; } }
        @keyframes coreBeat {
            0%, 100% { filter: drop-shadow(0 0 10px rgba(16, 185, 129, 0.45)); }
            50% { filter: drop-shadow(0 0 24px rgba(56, 189, 248, 0.85)); }
        }
        .edge { stroke-dasharray: 8 5; animation: pulseLine 1.1s linear infinite; }
        .core { animation: coreBeat 2.2s ease-in-out infinite; }
        .grid6 {
            display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
            gap: 10px; margin-top: 8px;
        }
        .node {
            background: #111827; border: 1px solid rgba(255,255,255,0.12);
            border-radius: 14px; padding: 12px 14px;
        }
        .ntitle { font-size: 0.96em; font-weight: 900; margin-bottom: 5px; }
        .nbody { font-size: 0.84em; color: #cbd5e1; line-height: 1.6; }
    </style>
    </head>
    <body>
        <div class="stage">
            <svg class="net" viewBox="0 0 1000 220" preserveAspectRatio="xMidYMid meet">
                <ellipse cx="500" cy="108" rx="430" ry="86" fill="none" stroke="rgba(16,185,129,0.22)" stroke-width="2" />
                <ellipse cx="500" cy="108" rx="430" ry="86" fill="none" stroke="#10b981" stroke-width="2.5" class="edge" opacity="0.7" />

                <line x1="500" y1="108" x2="90" y2="192" stroke="#f59e0b" stroke-width="2.5" class="edge" />
                <line x1="500" y1="108" x2="255" y2="192" stroke="#10b981" stroke-width="2.5" class="edge" />
                <line x1="500" y1="108" x2="420" y2="192" stroke="#38bdf8" stroke-width="2.5" class="edge" />
                <line x1="500" y1="108" x2="580" y2="192" stroke="#c084fc" stroke-width="2.5" class="edge" />
                <line x1="500" y1="108" x2="745" y2="192" stroke="#34d399" stroke-width="2.5" class="edge" />
                <line x1="500" y1="108" x2="910" y2="192" stroke="#fb7185" stroke-width="2.5" class="edge" />

                <circle cx="90" cy="192" r="8" fill="#f59e0b" />
                <circle cx="255" cy="192" r="8" fill="#10b981" />
                <circle cx="420" cy="192" r="8" fill="#38bdf8" />
                <circle cx="580" cy="192" r="8" fill="#c084fc" />
                <circle cx="745" cy="192" r="8" fill="#34d399" />
                <circle cx="910" cy="192" r="8" fill="#fb7185" />

                <g class="core">
                    <rect x="190" y="18" width="620" height="90" rx="45" fill="#0f172a" stroke="#10b981" stroke-width="3" />
                    <text x="500" y="51" text-anchor="middle" fill="#6ee7b7" font-size="14.5" font-weight="800">__PROJ__</text>
                    <text x="500" y="82" text-anchor="middle" fill="#ffffff" font-size="17" font-weight="900">__TITLE__</text>
                </g>
            </svg>
            <div class="grid6">__CARDS__</div>
        </div>
    </body>
    </html>
    """
    raw_html = raw_html.replace("__PROJ__", proj).replace("__TITLE__", title).replace("__CARDS__", cards_html)
    components.html(raw_html, height=550, scrolling=True)


# ==============================================================================
# 5. واجهة المختبر التجريبي الشامل
# ==============================================================================
if "lab_scn" not in st.session_state:
    st.session_state["lab_scn"] = "spatial_route"

st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">🌐 المختبر التجريبي الشامل 2026: الخرائط الذهنية، الترابط السداسي، ومحاكي القرارات</div>
        <div class="hero-sub">
            تطبيق تفاعلي يجمع <b>«سكن جامعة 3»</b> و<b>«مَقسوم»</b> و<b>«قروب 99»</b> ونموذج <b>«مكّوك»</b> بعد تطهير الكود من الحشو ودمج الترقيات الخمس
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

t_map, t_sim, t_audit, t_calc = st.tabs(
    [
        "🗺️ 1. الخريطة الذهنية وتشابك المنظومة",
        "🎛️ 2. محاكي التفاعل السداسي (اضغط وشاهد الأثر)",
        "⚖️ 3. سجل التطهير (وش حذفنا وليش وش ضفنا)",
        "🧮 4. مختبر الحسابات والمخاطر (What-If)",
    ]
)

with t_map:
    st.markdown("### 🧬 خريطة الترابط والتشابك بين المشاريع والعلوم")
    render_master_mindmap()

with t_sim:
    st.markdown("#### 👇 اضغط على أي ترقية أو حدث لتشاهد تفاعل الدائرة السداسية وتوصية النظام:")
    keys = list(INTERLOCK_SCENARIOS.keys())
    r1 = st.columns(3)
    r2 = st.columns(3)
    slots = [r1[0], r1[1], r1[2], r2[0], r2[1], r2[2]]
    for i, k in enumerate(keys):
        with slots[i]:
            if st.button(INTERLOCK_SCENARIOS[k]["btn"], key=f"lbtn_{k}", use_container_width=True):
                st.session_state["lab_scn"] = k

    cur = INTERLOCK_SCENARIOS[st.session_state["lab_scn"]]
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>⏱️ أثر الوقت</div><div class='kpi-val' style='color:#38bdf8;'>{cur['kpis']['time']}</div></div>", unsafe_allow_html=True)
    k2.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>💰 الأثر المالي</div><div class='kpi-val' style='color:#10b981;'>{cur['kpis']['finance']}</div></div>", unsafe_allow_html=True)
    k3.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>🛡️ المخاطر والجودة</div><div class='kpi-val' style='color:#f59e0b;'>{cur['kpis']['risk']}</div></div>", unsafe_allow_html=True)
    k4.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>⚙️ الهندسة البرمجية</div><div class='kpi-val' style='color:#c084fc;'>{cur['kpis']['code']}</div></div>", unsafe_allow_html=True)

    st.markdown("")
    render_interlock_circle(cur)

    c_a, c_b = st.columns([1.2, 1])
    with c_a:
        st.markdown(f"<div class='panel-gold'><b>🤖 قراءة محرك القرارات الخلفي:</b><br>{cur['advisor']}</div>", unsafe_allow_html=True)
    with c_b:
        st.markdown(f"<div class='panel-green'><b>🗣️ الصياغة التنفيذية المختصرة:</b><br>{cur['script']}</div>", unsafe_allow_html=True)

with t_audit:
    st.markdown("### ⚖️ المراجعة الهندسية: ما الذي حذفناه؟ وما الذي أبقيناه؟ وما الذي أضفناه؟")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="audit-del">
                <h4 style="color:#fda4af;">✂️ ما حُذف (الحشو والتكرار)</h4>
                • <b>البطاقات النظرية في شاشة التشغيل:</b> نقلنا شروحات FMEA وISO لمختبر التعلم لتخفيف العبء عن الإبهام في الممر.<br><br>
                • <b>أزرار إيشيكاوا الأربعة تحت كل بطاقة:</b> استُبدلت بقائمة منسدلة واحدة تظهر عند التكرار فقط.<br><br>
                • <b>الوجبات ورفع الصور داخل الموقع:</b> تُركت للواتساب لأنه يوثقها لحظياً مجاناً.
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="audit-keep">
                <h4 style="color:#7dd3fc;">💎 ما أُبقي (الركائز الذهبية)</h4>
                • <b>الشبكة المتبخرة (تشك تشك):</b> إخفاء النظيفة والقفز لأقرب غرفة غير مفحوصة.<br><br>
                • <b>سبت المُسلّم (?basket=1):</b> حفظ كرامة الطالب وتحويل السخانات لتعاون طوعي.<br><br>
                • <b>درع العدالة (🛡️) + SLA 48h:</b> حماية المتعطل وتوثيق تأخر المقاول.<br><br>
                • <b>الكتابة الذرية (os.replace) + تراجع 30:</b> أمان بيانات 100%.
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="audit-new">
                <h4 style="color:#6ee7b7;">🚀 ما أُضيف (قفزة 2026)</h4>
                • <b>الترتيب المكاني للمراجعة:</b> فرز المهام حسب الدور (M2 ➔ د4) لتوفير المصعد.<br><br>
                • <b>الإملاء الصوتي/النصي السريع:</b> أمر '304 صوبر ومكيف' ينفذ حالتين معاً.<br><br>
                • <b>تحقق الساكن (?verify=1):</b> إغلاق حلقة الجودة بتأكيد المستفيد.<br><br>
                • <b>التنبؤ الوقائي + عزل 9900:</b> اكتشاف بؤر السباكة/التكييف وعزل جمهور مَقسوم.
            </div>
            """,
            unsafe_allow_html=True,
        )

with t_calc:
    st.markdown("### 🧮 مختبر الحسابات العلمية (الوقاية + السيولة + المخاطر)")
    s1, s2 = st.columns(2)
    with s1:
        st.markdown("#### 1️⃣ جدوى الصيانة الوقائية (السباكة / التكييف)")
        n_rooms = st.slider("عدد الغرف المتأثرة في الدور:", 1, 19, 4)
        c_prev = st.number_input("التكلفة الوقائية للغرفة (ريال):", 5.0, 200.0, 20.0, 5.0)
        c_reac = st.number_input("تكلفة التلف عند الإهمال (ريال):", 50.0, 2000.0, 400.0, 50.0)
        tot_p, tot_r = n_rooms * c_prev, n_rooms * c_reac
        st.success(f"💰 **صافي الوفر المحقق:** `{tot_r - tot_p:.0f} ريال` (بدفع `{tot_p:.0f}` بدل خسارة `{tot_r:.0f}` ريال).")

    with s2:
        st.markdown("#### 2️⃣ نقطة التعادل المحصّنة بالمخاطر في «مَقسوم»")
        p_seat = st.number_input("سعر بيع المقعد (P):", 33.0, 66.0, 43.0, 1.0)
        v_cost = st.number_input("تكلفة العبوة من المورد (V):", 20.0, 50.0, 33.0, 1.0)
        f_ship = st.number_input("الشحن الثابت للسلة (F):", 0.0, 50.0, 20.0, 5.0)
        r_res = st.number_input("مخصص المخاطر الاحتياطي (R_reserve):", 0.0, 40.0, 10.0, 2.0)
        if p_seat > v_cost:
            bep_r = (f_ship + r_res) / (p_seat - v_cost)
            prof_4 = (4 * p_seat) - (4 * v_cost + f_ship + r_res)
            st.info(f"📊 **نقطة التعادل المحصّنة:** `{bep_r:.1f} مقعد` | **صافي الربح عند 4/4:** `{prof_4:.1f} ريال` + `{r_res:.0f} ريال` احتياطي.")
