import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. إعداد الصفحة والتصميم البصري (RTL عربي متكامل)
# ==============================================================================
st.set_page_config(
    page_title="الخريطة الذهنية الحية للإدارة والجودة",
    page_icon="🧠",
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
    background-color: #0b0f19 !important;
    color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
}
.block-container {
    max-width: 1120px !important;
    padding: 1rem 1.2rem 3rem 1.2rem !important;
}
.hero-header {
    background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 55%, #064e3b 100%);
    border: 2px solid #38bdf8;
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 14px;
}
.hero-title {
    font-size: 1.55em;
    font-weight: 900;
    color: #f8fafc;
    margin-bottom: 4px;
}
.hero-sub {
    font-size: 0.96em;
    color: #cbd5e1;
}
.role-card {
    background: #111827;
    border: 1.5px solid rgba(56, 189, 248, 0.35);
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 10px;
}
.pillar-bpr { border-right: 5px solid #38bdf8; }
.pillar-agile { border-right: 5px solid #10b981; }
.pillar-tqm { border-right: 5px solid #a855f7; }
.metric-box {
    background: #161f30;
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 12px;
    padding: 12px;
    text-align: center;
}
div.stButton > button {
    border-radius: 12px !important;
    font-weight: 800 !important;
    border: 1.5px solid rgba(255,255,255,0.18) !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ==============================================================================
# 2. قاعدة المعرفة المتكاملة (المفاهيم + ربطها بالوظائف المتعددة)
# ==============================================================================
ROLES_DATA = {
    "supervisor": {
        "title": "👷 المشرف الميداني (إدارة المرافق والتشغيل)",
        "summary": "يركّز على سرعة الجولة الميدانية، منع تكرار المخالفات، وتنسيق العمل اليومي مع المساعدين والعمال.",
        "bpr": {
            "concept": "دمج الفحص والتوثيق وإرسال التقرير في خطوة واحدة (Lean) بدلاً من الورق ثم الإكسل ثم الواتساب.",
            "action": "استخدام تطبيق جوال يختصر جولة 90 غرفة من ساعتين إلى 35 دقيقة مع مؤشر تغطية لحظي (KPI).",
        },
        "agile": {
            "concept": "العمل بنظام سباقات مراجعة كل 3 أيام (Sprints) واجتماع وقوف صباحي 5 دقائق (Stand-up).",
            "action": "تحديد هدف يومي للمساعد بالنتائج (MBO: رفع التزام الدور الثاني إلى 95%) بدلاً من مراقبة وقت حضوره.",
        },
        "tqm": {
            "concept": "توحيد معايير الفحص (ISO 9001) وتحليل أسباب تكرار المخالفات (إيشيكاوا) في بؤر باريتو.",
            "action": "وضع 3 شروط مكتوبة للغرفة النظيفة يطبقها الجميع بنفس الدرجة، وتطوير النظام يومياً (Kaizen).",
        },
    },
    "technician": {
        "title": "🛠️ الفني / المشغّل التنفيذي (صيانة وتشغيل)",
        "summary": "يركّز على إنجاز البلاغات من أول مرة بأقل أخطاء، واستلام المهام مباشرة دون تأخير إداري.",
        "bpr": {
            "concept": "التحول من الهيكل الهرمي إلى الشبكي المرن؛ البلاغ يصل للفني فوراً بلغة واضحة وموقع محدد.",
            "action": "تقليل الأخطاء وإعادة الإصلاح (Six Sigma) عبر قائمة تحقق سريعة قبل إغلاق التذكرة.",
        },
        "agile": {
            "concept": "الاستجابة السريعة للبلاغات الطارئة وتحديث الحالة فور الانتهاء لتغذية الفريق بالمعلومة.",
            "action": "التقييم بناءً على نسبة الإصلاح الناجح من الزيارة الأولى (MBO) وليس عدد ساعات الجلوس في الورشة.",
        },
        "tqm": {
            "concept": "الالتزام بمواصفات الصيانة القياسية (ISO 9001) وتوثيق سبب العطل الحقيقي لمنع تكراره.",
            "action": "اكتشاف أن تهريب المكيف المتكرر سببه انسداد تصريف وليس نقص فريون (تحليل السبب الجذري).",
        },
    },
    "quality_mgr": {
        "title": "📊 مدير العمليات والجودة (التخطيط والتحليل)",
        "summary": "يركّز على قراءة البيانات، توجيه الموارد نحو الأهم (80/20)، وبناء ثقافة الجودة عبر الأقسام.",
        "bpr": {
            "concept": "إعادة تصميم مسارات العمل المتعثرة وتطبيق التغييرات تدريجياً مع قياس الأثر عبر KPIs.",
            "action": "مراقبة زمن إغلاق البلاغات ونسبة الالتزام الأسبوعية وتعديل المسار بناءً على التغذية الراجعة.",
        },
        "agile": {
            "concept": "ربط أهداف كل قسم بالرؤية الاستراتيجية للمؤسسة (MBO) وتعزيز التعاون بين الفرق المختلفة.",
            "action": "عقد مراجعة أسبوعية قصيرة بين الصيانة والنظافة والإشراف لحل نقاط الاختناق المشتركة.",
        },
        "tqm": {
            "concept": "استخدام أدوات الجودة السبع (باريتو وإيشيكاوا) وتدريب الموظفين على ثقافة الجودة الشاملة.",
            "action": "توجيه 80% من ميزانية الوقاية نحو أكثر 20% من الأعطال والمواقع تسبباً في الشكاوى.",
        },
    },
    "entrepreneur": {
        "title": "💼 صاحب المشروع / التاجر (ريادة الأعمال)",
        "summary": "يركّز على القيمة المضافة للعميل، تقليل الهدر المالي، وسرعة التكيف مع متطلبات السوق المتغيرة.",
        "bpr": {
            "concept": "تطبيق Lean Management لحذف أي خطوة أو مصروف لا يدفع العميل مقابله قيمة حقيقية.",
            "action": "أتمتة الطلبات والفواتير والتوصيل لتقليل التكلفة التشغيلية وزيادة سرعة الخدمة.",
        },
        "agile": {
            "concept": "إطلاق المنتج أو العرض في دورات قصيرة (Sprints) والتعديل السريع بناءً على رأي العملاء.",
            "action": "اختبار باقة جديدة لمدة أسبوع وقياس المبيعات الفعلية (MBO) قبل التوسع فيها.",
        },
        "tqm": {
            "concept": "جعل العميل محور كل قرار، قياس رضاه بانتظام، والاعتماد على الحقائق والأرقام لا التخمين.",
            "action": "وضع رمز QR/NFC للتقييم الفوري بعد الخدمة واستخدام الملاحظات في تطوير المنتج باستمرار (Kaizen).",
        },
    },
}

# ==============================================================================
# 3. دالة رسم الخريطة الذهنية التفاعلية (HTML/SVG عربي أصيل 100%)
# ==============================================================================
def render_interactive_mindmap(role_key: str, branch_filter: str, show_examples: bool):
    role = ROLES_DATA[role_key]

    bpr_nodes = [
        ("الهياكل الشبكية المرنة", "انسيابية المعلومات بدل البيروقراطية الهرمية"),
        ("منهجية Lean", "حذف الهدر في الوقت والجهد والموارد"),
        ("دمج العمليات", "إلغاء الازدواجية وتوحيد الخطوات المتشابهة"),
        ("تقنية Six Sigma", "تقليل الأخطاء والوصول لجودة قياسية"),
        ("مسارات القيمة ومؤشرات KPIs", "تصميم منطقي للعمل + قياس دقيق + تطبيق تدريجي"),
    ]
    agile_nodes = [
        ("الإدارة بالأهداف (MBO)", "ربط الأهداف بالرؤية + حرية اختيار الوسيلة"),
        ("التقييم بالنتائج", "التركيز على المخرجات الفعلية لا الحضور الشكلي"),
        ("السباقات القصيرة (Sprints)", "تسريع دورة الإنجاز والحصول على تغذية راجعة سريعة"),
        ("اجتماعات الوقوف (Stand-up)", "اجتماع يومي قصير لمتابعة التقدم وحل العوائق فوراً"),
        ("التعاون بين الأقسام", "تكامل وانسجام مستمر بين الفرق المختلفة"),
    ]
    tqm_nodes = [
        ("التركيز على العميل", "فهم احتياجات العميل المتغيرة وقياس رضاه دورياً"),
        ("التحسين المستمر (Kaizen)", "تطوير يومي متدرج لكل العمليات والخدمات"),
        ("قرارات مبنية على البيانات", "الاعتماد على الحقائق والأرقام لا التخمين العشوائي"),
        ("باريتو وإيشيكاوا", "تحديد الأولويات (80/20) وتحليل الأسباب الجذرية"),
        ("نظام ISO 9001 والتدريب", "توحيد المعايير وبناء ثقافة الجودة لدى جميع الموظفين"),
    ]

    def build_branch_html(title: str, subtitle: str, color: str, bg: str, nodes: list[tuple[str, str]], role_tip: dict) -> str:
        items_html = ""
        for n_title, n_desc in nodes:
            items_html += f"""
            <div class="leaf" style="border-right: 3px solid {color};">
                <div class="leaf-title">{n_title}</div>
                <div class="leaf-desc">{n_desc}</div>
            </div>
            """
        example_block = ""
        if show_examples:
            example_block = f"""
            <div class="role-app" style="background:{bg}; border: 1px dashed {color};">
                <b>🎯 تطبيقها في دور ({role['title'].split('(')[0].strip()}):</b><br>
                • <b>المفهوم:</b> {role_tip['concept']}<br>
                • <b>الممارسة:</b> {role_tip['action']}
            </div>
            """
        return f"""
        <div class="branch-card" style="border-top: 4px solid {color};">
            <div class="branch-head" style="color:{color};">{title}</div>
            <div class="branch-sub">{subtitle}</div>
            <div class="connector-line" style="background:{color};"></div>
            <div class="leaves-wrap">{items_html}</div>
            {example_block}
        </div>
        """

    branches_to_render = []
    if branch_filter in ("الكل", "إعادة هيكلة العمليات (BPR)"):
        branches_to_render.append(
            build_branch_html(
                "1️⃣ إعادة هيكلة العمليات (BPR)",
                "إعادة هندسة جذرية لتحسين الأداء والجودة والخدمة",
                "#38bdf8",
                "rgba(56, 189, 248, 0.10)",
                bpr_nodes,
                role["bpr"],
            )
        )
    if branch_filter in ("الكل", "الأساليب الإدارية الحديثة"):
        branches_to_render.append(
            build_branch_html(
                "2️⃣ الأساليب الإدارية الحديثة",
                "الإدارة بالأهداف والنتائج (MBO) + الإدارة الرشيقة (Agile)",
                "#10b981",
                "rgba(16, 185, 129, 0.10)",
                agile_nodes,
                role["agile"],
            )
        )
    if branch_filter in ("الكل", "إدارة الجودة الشاملة (TQM)"):
        branches_to_render.append(
            build_branch_html(
                "3️⃣ إدارة الجودة الشاملة (TQM)",
                "ثقافة الجودة، التحسين المستمر، وأدوات التحليل",
                "#c084fc",
                "rgba(192, 132, 252, 0.10)",
                tqm_nodes,
                role["tqm"],
            )
        )

    cols_css = "1fr" if len(branches_to_render) == 1 else "repeat(auto-fit, minmax(300px, 1fr))"
    height_px = 860 if show_examples else 650
    if len(branches_to_render) == 1:
        height_px = 640 if show_examples else 500

    html_code = f"""
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
    <meta charset="UTF-8">
    <style>
        body {{
            margin: 0;
            padding: 8px;
            background: #0b0f19;
            color: #f8fafc;
            font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
            direction: rtl;
        }}
        .mindmap-root {{
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        .center-node {{
            background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
            border: 2.5px solid #93c5fd;
            border-radius: 50px;
            padding: 14px 28px;
            text-align: center;
            box-shadow: 0 0 25px rgba(59, 130, 246, 0.35);
            max-width: 540px;
        }}
        .center-title {{
            font-size: 1.18em;
            font-weight: 900;
            color: #ffffff;
        }}
        .center-role {{
            font-size: 0.86em;
            color: #e0e7ff;
            margin-top: 4px;
            font-weight: 700;
        }}
        .stem {{
            width: 3px;
            height: 22px;
            background: linear-gradient(to bottom, #93c5fd, #475569);
        }}
        .horizontal-bus {{
            width: 82%;
            height: 3px;
            background: #334155;
            border-radius: 3px;
            margin-bottom: 14px;
        }}
        .branches-grid {{
            display: grid;
            grid-template-columns: {cols_css};
            gap: 14px;
            width: 100%;
        }}
        .branch-card {{
            background: #111827;
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 16px;
            padding: 14px;
            transition: transform 0.2s ease;
        }}
        .branch-card:hover {{
            transform: translateY(-2px);
        }}
        .branch-head {{
            font-size: 1.08em;
            font-weight: 900;
            margin-bottom: 3px;
        }}
        .branch-sub {{
            font-size: 0.82em;
            color: #94a3b8;
            margin-bottom: 8px;
        }}
        .connector-line {{
            height: 2px;
            width: 45px;
            margin-bottom: 10px;
            opacity: 0.7;
        }}
        .leaves-wrap {{
            display: flex;
            flex-direction: column;
            gap: 7px;
        }}
        .leaf {{
            background: #161f30;
            border-radius: 10px;
            padding: 8px 10px;
        }}
        .leaf-title {{
            font-size: 0.91em;
            font-weight: 800;
            color: #f1f5f9;
        }}
        .leaf-desc {{
            font-size: 0.8em;
            color: #94a3b8;
            margin-top: 2px;
        }}
        .role-app {{
            margin-top: 10px;
            border-radius: 10px;
            padding: 10px;
            font-size: 0.83em;
            line-height: 1.55;
            color: #e2e8f0;
        }}
    </style>
    </head>
    <body>
        <div class="mindmap-root">
            <div class="center-node">
                <div class="center-title">🧠 منظومة التطوير الإداري والجودة الشاملة</div>
                <div class="center-role">العدسة الوظيفية النشطة: {role['title']}</div>
            </div>
            <div class="stem"></div>
            <div class="horizontal-bus"></div>
            <div class="branches-grid">
                {''.join(branches_to_render)}
            </div>
        </div>
    </body>
    </html>
    """
    components.html(html_code, height=height_px, scrolling=True)


# ==============================================================================
# 4. واجهة التطبيق الرئيسية وشريط التحكم في الوظائف المتعددة
# ==============================================================================
st.markdown(
    """
    <div class="hero-header">
        <div class="hero-title">🧠 المختبر الحي للخريطة الذهنية: إعادة الهيكلة، الإدارة الحديثة، والجودة الشاملة</div>
        <div class="hero-sub">بدّل بين الوظائف المختلفة وشاهد كيف تتغيّر الخريطة الذهنية والتطبيقات العملية والمحاكاة الرقمية</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# اختيار الوظيفة (تعدد الوظائف)
role_keys = list(ROLES_DATA.keys())
selected_role = st.selectbox(
    "🎭 اختر الوظيفة / الدور الإداري لتطبيق المفاهيم عليه:",
    options=role_keys,
    format_func=lambda k: ROLES_DATA[k]["title"],
)

role_obj = ROLES_DATA[selected_role]
st.info(f"**دور هذه الوظيفة في المنظومة:** {role_obj['summary']}")

tab_map, tab_sim, tab_quiz = st.tabs(
    [
        "🗺️ 1. الخريطة الذهنية التفاعلية",
        "⚙️ 2. محاكي التطبيق الواقعي (Lean + Pareto + Ishikawa)",
        "📝 3. اختبر فهمك السريع",
    ]
)

# ==============================================================================
# التبويب 1: الخريطة الذهنية التفاعلية
# ==============================================================================
with tab_map:
    c1, c2 = st.columns([2, 1])
    with c1:
        branch_choice = st.radio(
            "تصفية فروع الخريطة الذهنية:",
            options=[
                "الكل",
                "إعادة هيكلة العمليات (BPR)",
                "الأساليب الإدارية الحديثة",
                "إدارة الجودة الشاملة (TQM)",
            ],
            horizontal=True,
        )
    with c2:
        show_role_examples = st.toggle("إظهار التطبيق العملي للوظيفة داخل الخريطة", value=True)

    render_interactive_mindmap(selected_role, branch_choice, show_role_examples)

    st.markdown("#### 🔍 تفصيل الربط العملي للوظيفة المختارة:")
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown(
            f"""
            <div class="role-card pillar-bpr">
                <b>1️⃣ إعادة الهيكلة (BPR)</b><br><br>
                <b>المفهوم:</b> {role_obj['bpr']['concept']}<br><br>
                <b>التطبيق:</b> {role_obj['bpr']['action']}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        st.markdown(
            f"""
            <div class="role-card pillar-agile">
                <b>2️⃣ الإدارة الحديثة (MBO & Agile)</b><br><br>
                <b>المفهوم:</b> {role_obj['agile']['concept']}<br><br>
                <b>التطبيق:</b> {role_obj['agile']['action']}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_c:
        st.markdown(
            f"""
            <div class="role-card pillar-tqm">
                <b>3️⃣ الجودة الشاملة (TQM)</b><br><br>
                <b>المفهوم:</b> {role_obj['tqm']['concept']}<br><br>
                <b>التطبيق:</b> {role_obj['tqm']['action']}
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==============================================================================
# التبويب 2: محاكي التطبيق الواقعي
# ==============================================================================
with tab_sim:
    st.markdown("### 📉 أولاً: محاكي إعادة الهيكلة وتقليل الهدر (BPR & Lean)")
    s1, s2, s3 = st.columns(3)
    with s1:
        daily_tasks = st.slider("عدد المعاملات / الغرف يومياً", 10, 200, 90)
    with s2:
        old_mins = st.slider("الزمن التقليدي لكل معاملة (بالدقائق)", 1.0, 15.0, 3.0, step=0.5)
    with s3:
        new_mins = st.slider("الزمن بعد دمج العمليات (بالدقائق)", 0.2, 10.0, 0.8, step=0.2)

    saved_daily_hrs = max(0.0, ((old_mins - new_mins) * daily_tasks) / 60.0)
    saved_monthly_hrs = saved_daily_hrs * 26
    efficiency_gain = round(((old_mins - new_mins) / old_mins) * 100, 1) if old_mins > 0 else 0

    m1, m2, m3 = st.columns(3)
    m1.markdown(f"<div class='metric-box'>⏱️ <b>توفير يومي</b><br><h3>{saved_daily_hrs:.1f} ساعة</h3></div>", unsafe_allow_html=True)
    m2.markdown(f"<div class='metric-box'>📅 <b>توفير شهري (26 يوم)</b><br><h3>{saved_monthly_hrs:.1f} ساعة</h3></div>", unsafe_allow_html=True)
    m3.markdown(f"<div class='metric-box'>🚀 <b>قفزة الكفاءة (KPI)</b><br><h3>{efficiency_gain}%</h3></div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📊 ثانياً: محاكي باريتو (80/20) وتحليل إيشيكاوا للسبب الجذري")
    st.caption("أدخل أعداد المشكلات أو الشكاوى في مشروعك ليكتشف النظام البؤرة ذات الأولوية القصوى:")

    p1, p2, p3, p4 = st.columns(4)
    c_ac = p1.number_input("أعطال التكييف", min_value=0, value=28)
    c_leak = p2.number_input("تهريب السباكة", min_value=0, value=19)
    c_elec = p3.number_input("أعطال الكهرباء", min_value=0, value=7)
    c_clean = p4.number_input("ملاحظات النظافة", min_value=0, value=6)

    issues = sorted(
        [
            ("أعطال التكييف", c_ac),
            ("تهريب السباكة", c_leak),
            ("أعطال الكهرباء", c_elec),
            ("ملاحظات النظافة", c_clean),
        ],
        key=lambda x: x[1],
        reverse=True,
    )
    total_issues = sum(x[1] for x in issues)

    if total_issues > 0:
        cum = 0
        vital_few = []
        for name, val in issues:
            pct = (val / total_issues) * 100
            cum += pct
            if cum <= 82 or len(vital_few) == 0:
                vital_few.append(f"{name} ({pct:.0f}%)")
            st.write(f"**{name}:** {val} بلاغ ({pct:.1f}%) — التراكمي: {cum:.1f}%")
            st.progress(min(1.0, val / total_issues))

        st.success(f"🎯 **قرار باريتو (80/20):** ركّز مواردك أولاً على: **{' + '.join(vital_few)}** لأنها تمثل الحصة الأكبر من المشاكل.")

        top_problem = issues[0][0]
        st.markdown(f"#### 🐟 مخطط إيشيكاوا (عظمة السمكة) لتحليل السبب الجذري لـ: **{top_problem}**")
        ish1, ish2 = st.columns(2)
        with ish1:
            st.warning("👤 **1. العنصر البشري:** نقص تدريب الفني أو سوء استخدام المستفيد.")
            st.warning("⚙️ **2. المعدات والمواد:** انتهاء العمر الافتراضي أو رداءة قطع الغيار.")
        with ish2:
            st.warning("📋 **3. الإجراءات (ISO):** غياب الصيانة الوقائية الدورية المجدولة.")
            st.warning("🏢 **4. بيئة التشغيل:** ضغط الاستخدام العالي أو ارتفاع الحرارة.")

# ==============================================================================
# التبويب 3: اختبار تفاعلي سريع
# ==============================================================================
with tab_quiz:
    st.markdown("### 📝 اختبر استيعابك للمفاهيم قبل الاختبار")

    q1 = st.radio(
        "1) عند الانتقال من الهيكل الهرمي التقليدي إلى الهيكل الشبكي المرن ودمج العمليات المتشابهة، فإننا نطبق:",
        [
            "إدارة الجودة الشاملة (TQM)",
            "إعادة هيكلة العمليات (BPR)",
            "مخطط إيشيكاوا",
            "الإدارة بالأهداف فقط",
        ],
    )
    q2 = st.radio(
        "2) تقييم أداء الموظف بناءً على النتائج المحققة مع منحه حرية اختيار الوسائل هو مبدأ:",
        [
            "الإدارة بالأهداف والنتائج (MBO)",
            "نظام ISO 9001",
            "تقنية Six Sigma",
            "مخطط باريتو",
        ],
    )
    q3 = st.radio(
        "3) الأداة التي تحلل المشكلة للوصول إلى أسبابها الجذرية ضمن أدوات الجودة السبع هي:",
        [
            "السباقات القصيرة (Sprints)",
            "اجتماعات الوقوف (Stand-up)",
            "مخطط إيشيكاوا (Ishikawa)",
            "منهجية Lean",
        ],
    )

    if st.button("✅ تصحيح الإجابات الآن", use_container_width=True):
        score = 0
        if q1 == "إعادة هيكلة العمليات (BPR)":
            score += 1
        if q2 == "الإدارة بالأهداف والنتائج (MBO)":
            score += 1
        if q3 == "مخطط إيشيكاوا (Ishikawa)":
            score += 1

        if score == 3:
            st.success("🌟 ممتاز (3/3)! استيعابك للمفاهيم وربطها العملي جاهز للاختبار والتطبيق.")
        else:
            st.warning(f"حصلت على {score}/3 — راجع التوضيح:")
            st.write("• **السؤال 1:** إعادة هيكلة العمليات (BPR) تشمل الهياكل الشبكية ودمج العمليات وإلغاء الازدواجية.")
            st.write("• **السؤال 2:** الإدارة بالأهداف (MBO) تمنح الموظف حرية اختيار الوسيلة وتحاسبه على النتيجة لا الحضور الشكلي.")
            st.write("• **السؤال 3:** مخطط إيشيكاوا (عظمة السمكة) متخصص في تحليل الأسباب الجذرية للمشكلات.")
