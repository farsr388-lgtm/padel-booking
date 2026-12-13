# -*- coding: utf-8 -*-
"""
مشروع تخرج تفاعلي
«تصميم الحوافز في منظومة سكن جامعي ذكية: نظرية الألعاب وتصميم الآليات
 من خلال التوأم الرقمي ومنصة لقطة للمزاد التنازلي»

التشغيل:  streamlit run graduation_project.py
"""
from itertools import combinations

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="مشروع التخرج — نظرية الألعاب في المنظومة الذكية",
                   page_icon="🎓", layout="wide")

# ───────────────────────── التصميم ─────────────────────────
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
  background:#0b1020 !important; color:#e6ebf7; direction:rtl;
  font-family:'Segoe UI','Noto Sans Arabic',Tahoma,Arial,sans-serif;}
[data-testid="stHeader"], footer {display:none !important;}
.block-container {max-width:1100px !important; padding-top:1rem !important;}
* {direction:rtl;}
h1,h2,h3,h4 {color:#fff !important; text-align:right;}
p, li, label, span, div {text-align:right;}
.hero {background:linear-gradient(135deg,#1a2a6c,#2b1055 60%,#0f766e); border-radius:20px; padding:26px 28px; margin-bottom:14px;}
.hero h1 {margin:0 0 6px 0; font-size:1.9rem;} .hero p {color:#d6defa; margin:0; line-height:1.9;}
.card {background:#121a30; border:1px solid #243256; border-radius:16px; padding:14px 16px; margin:10px 0;}
.card h4 {margin:0 0 6px 0; color:#9db4ff !important;}
.key {background:#0f2a22; border:1px solid #14805a; border-radius:12px; padding:10px 14px; margin:8px 0; color:#b8f3d8;}
.warn {background:#33270a; border:1px solid #b9801a; border-radius:12px; padding:10px 14px; margin:8px 0; color:#ffe2a1;}
.kpi {display:inline-block; min-width:140px; background:#0e1730; border:1px solid #243256; border-radius:12px;
  padding:8px 12px; margin:4px; text-align:center;}
.kpi b {display:block; font-size:1.3rem; color:#fff;} .kpi span {font-size:.75rem; color:#8fa0c8;}
.stTabs [data-baseweb="tab-list"] {gap:2px; flex-wrap:wrap;}
.stTabs [data-baseweb="tab"] {padding:8px 12px; font-size:.9rem;}
code, pre {direction:ltr !important; text-align:left !important;}
[data-testid="stMetricValue"] {direction:ltr;}
</style>
""", unsafe_allow_html=True)


def card(title, body):
    st.markdown(f"<div class='card'><h4>{title}</h4>{body}</div>", unsafe_allow_html=True)


def key(text):
    st.markdown(f"<div class='key'>💡 {text}</div>", unsafe_allow_html=True)


def warn(text):
    st.markdown(f"<div class='warn'>⚠️ {text}</div>", unsafe_allow_html=True)


def kpis(items):
    st.markdown("".join(f"<div class='kpi'><b>{v}</b><span>{k}</span></div>" for k, v in items),
                unsafe_allow_html=True)


# ───────────────────────── 1) المزاد التنازلي ─────────────────────────
def dutch_prices(v, alphas, L, start, reserve, step, k, rng):
    """يعيد (المشترون الفائزون، أسعارهم). المزايد i يضغط حين تصل الساعة إلى b_i = L + a_i (v_i - L)."""
    T, n = v.shape
    b = L + alphas[None, :] * (v - L)
    b = np.minimum(b, start)
    # الساعة منفصلة: أول سعر على الشبكة (start - j*step) لا يزيد عن العرض
    j = np.ceil((start - b) / step - 1e-12)
    price = start - j * step
    ok = price >= reserve - 1e-9
    key_ = np.where(ok, price + rng.random((T, n)) * 1e-6, -np.inf)  # كسر التعادل عشوائياً (أسرع نقرة)
    order = np.argsort(-key_, axis=1)[:, :k]
    rows = np.arange(T)[:, None]
    win_price = np.where(ok[rows, order], price[rows, order], np.nan)
    return order, win_price


@st.cache_data(show_spinner=False)
def dutch_experiment(n, k, L, H, start, reserve, step, cost, alpha, T, seed, posted=True):
    rng = np.random.default_rng(seed)
    v = rng.uniform(L, H, (T, n))
    order, wp = dutch_prices(v, np.full(n, alpha), L, start, reserve, step, k, rng)
    sold = np.isfinite(wp)
    revenue = np.nansum(wp, axis=1)
    units = sold.sum(axis=1)
    profit = revenue - cost * units
    # سعر ثابت: أفضل سعر على الشبكة
    grid = np.linspace(max(reserve, 0.0), min(start, H), 60) if posted else np.array([])
    best_p, best_profit = 0.0, 0.0
    prof_curve = []
    for p in grid:
        demand = (v >= p).sum(axis=1)
        u = np.minimum(demand, k)
        pr = ((p - cost) * u).mean()
        prof_curve.append(pr)
        if pr > best_profit:
            best_p, best_profit = p, pr
    return {"profit": profit.mean(), "revenue": revenue.mean(), "units": units.mean(),
            "avg_price": (np.nansum(wp) / max(1, sold.sum())),
            "best_p": best_p, "best_profit": best_profit,
            "grid": grid, "curve": np.array(prof_curve)}


@st.cache_data(show_spinner=False)
def dutch_best_response(n, k, L, H, start, reserve, step, alpha_others, T, seed):
    rng = np.random.default_rng(seed)
    v = rng.uniform(L, H, (T, n))
    grid = np.round(np.arange(0.40, 1.0001, 0.02), 3)
    util = []
    for af in grid:
        alphas = np.full(n, alpha_others)
        alphas[0] = af
        rng2 = np.random.default_rng(seed + 1)  # أرقام عشوائية مشتركة لمقارنة عادلة
        order, wp = dutch_prices(v, alphas, L, start, reserve, step, k, rng2)
        win0 = (order == 0) & np.isfinite(wp)
        pay = np.where(win0, v[:, [0]] - wp, 0.0).sum(axis=1)
        util.append(pay.mean())
    return grid, np.array(util)


# ───────────────────────── 2) حلّال توازن ناش (ثنائي المصفوفة) ─────────────────────────
def nash_equilibria(A, B):
    """تعداد الدعامات: يجد كل توازنات ناش (نقية ومختلطة) للعبة غير المنحلّة."""
    A = np.array(A, float)
    B = np.array(B, float)
    m, n = A.shape
    out = []
    for k in range(1, min(m, n) + 1):
        for I in combinations(range(m), k):
            for J in combinations(range(n), k):
                M = np.zeros((k + 1, k + 1))
                M[:k, :k] = A[np.ix_(I, J)]
                M[:k, k] = -1
                M[k, :k] = 1
                rhs = np.zeros(k + 1)
                rhs[k] = 1
                M2 = np.zeros((k + 1, k + 1))
                M2[:k, :k] = B[np.ix_(I, J)].T
                M2[:k, k] = -1
                M2[k, :k] = 1
                try:
                    s1 = np.linalg.solve(M, rhs)
                    s2 = np.linalg.solve(M2, rhs)
                except np.linalg.LinAlgError:
                    continue
                y, v = s1[:k], s1[k]
                x, w = s2[:k], s2[k]
                if (y < -1e-9).any() or (x < -1e-9).any():
                    continue
                X = np.zeros(m)
                Y = np.zeros(n)
                X[list(I)] = x
                Y[list(J)] = y
                if (A @ Y).max() > v + 1e-7 or (X @ B).max() > w + 1e-7:
                    continue
                if not any(np.allclose(X, e[0], atol=1e-6) and np.allclose(Y, e[1], atol=1e-6) for e in out):
                    out.append((X, Y, float(X @ A @ Y), float(X @ B @ Y)))
    return out


def inspection_game(b, F, p, c, D, h, with_basket=False, g=0.0, m=0.0):
    """الصفوف: المقيم. الأعمدة: الإدارة {تفتيش، تجاهل}."""
    if not with_basket:
        A = [[b - p * F, b], [0, 0]]
        B = [[-c - (1 - p) * D - p * h, -D], [-c, 0]]
    else:
        A = [[b - p * F, b], [g, g], [0, 0]]
        B = [[-c - (1 - p) * D - p * h, -D], [-c - m, -m], [-c, 0]]
    return A, B


# ───────────────────────── 3) التكرار والتعاون ─────────────────────────
STRATS = {
    "متعاون دائماً": lambda me, ot, r: 1,
    "غادر دائماً": lambda me, ot, r: 0,
    "المعاملة بالمثل (TFT)": lambda me, ot, r: 1 if not ot else ot[-1],
    "الحقد الأبدي (Grim)": lambda me, ot, r: 0 if 0 in ot else 1,
    "بافلوف (WSLS)": lambda me, ot, r: 1 if not me else (me[-1] if me[-1] == ot[-1] else 1 - me[-1]),
    "TFT متسامح (2)": lambda me, ot, r: 0 if len(ot) >= 2 and ot[-1] == 0 and ot[-2] == 0 else 1,
    "عشوائي": lambda me, ot, r: int(r.random() < 0.5),
}


@st.cache_data(show_spinner=False)
def tournament(Tt, R, P, S, rounds, noise, reps, seed):
    names = list(STRATS)
    rng = np.random.default_rng(seed)
    pay = {(1, 1): (R, R), (1, 0): (S, Tt), (0, 1): (Tt, S), (0, 0): (P, P)}
    M = np.zeros((len(names), len(names)))
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            tot = 0.0
            for _ in range(reps):
                ha, hb, sa = [], [], 0.0
                for r in range(rounds):
                    x = STRATS[a](ha, hb, rng)
                    y = STRATS[b](hb, ha, rng)
                    if rng.random() < noise:
                        x = 1 - x
                    if rng.random() < noise:
                        y = 1 - y
                    sa += pay[(x, y)][0]
                    ha.append(x)
                    hb.append(y)
                tot += sa / rounds
            M[i, j] = tot / reps
    return names, M


# ───────────────────────── 4) المحاكاة القائمة على الوكلاء (تعلّم رووث-إيريف) ─────────────────────────
@st.cache_data(show_spinner=False)
def abm(basket, shield, n, days, runs, b_lo, b_hi, F, p, rho, g, phi, k_fair, k_unfair, seed):
    rng = np.random.default_rng(seed)
    cook_rate = np.zeros(days)
    complaints = fines = exempt = 0.0
    for _ in range(runs):
        b = rng.uniform(b_lo, b_hi, n)
        S = np.full((n, 3), 20.0)
        if not basket:
            S[:, 1] = 0.0
        for d in range(days):
            P = S / S.sum(axis=1, keepdims=True)
            a = np.minimum((rng.random(n)[:, None] > np.cumsum(P, axis=1)).sum(axis=1), 2)
            cook = a == 0
            inspected = np.zeros(n, bool)
            inspected[rng.permutation(n)[: int(round(rho * n))]] = True
            fault = rng.random(n) < phi
            detected = inspected & cook & (rng.random(n) < p)
            exempt_hit = detected & fault & shield
            fined = detected & ~exempt_hit
            unfair = fined & fault
            complaints += (fined & ~fault).sum() * k_fair + unfair.sum() * k_unfair
            fines += fined.sum()
            exempt += exempt_hit.sum()
            payoff = np.where(cook, b - F * fined, np.where(a == 1, g, 0.0))
            S *= 0.99
            S[np.arange(n), a] += payoff + F
            cook_rate[d] += cook.mean()
    return cook_rate / runs, complaints / runs, fines / runs, exempt / runs


# ═════════════════════════ الواجهة ═════════════════════════
st.markdown("""
<div class='hero'>
<h1>🎓 تصميم الحوافز في منظومة سكن جامعي ذكية</h1>
<p><b>نظرية الألعاب وتصميم الآليات</b> من خلال «التوأم الرقمي» ومنصة «لقطة» للمزاد التنازلي ومَقسوم والتجزئة.<br>
مشروع تخرج تفاعلي: الفكرة ← المعمارية ← النماذج الرياضية القابلة للتجربة ← محاكاة بالوكلاء ← النتائج والقيود.</p>
</div>""", unsafe_allow_html=True)

tabs = st.tabs(["🎓 الملخص", "💡 الفكرة", "🏗️ المعمارية", "🧩 خريطة النظرية", "🔨 مختبر المزاد",
                "🔥 لعبة السخان", "🔁 التعاون المتكرر", "⚖️ الشراكة", "🤖 محاكاة الوكلاء", "📝 الخاتمة"])

# ───────── الملخص ─────────
with tabs[0]:
    st.subheader("الملخص التنفيذي (Abstract)")
    st.markdown("""
يتناول المشروع نظاماً رقمياً لإدارة سكن جامعي من 90 غرفة (التزام السكان، صيانة الأعطال، عقد المقاول، مبيعات جانبية).
المشكلة الجوهرية ليست تقنية بل **سلوكية**: السكان والإدارة والمقاول والفنيون **أطراف لها مصالح متضاربة**، وقرار كل طرف يؤثر في الآخرين —
أي أننا أمام **ألعاب استراتيجية** لا أمام مسائل تحسين فردية.

يقدّم المشروع:
1. **تحليلاً بنيوياً** لمنظومة برمجية فعلية (Streamlit + واجهة JavaScript محاكية) وربط كل ميزة فيها بنظرية محددة.
2. **خمسة مختبرات تفاعلية** تحاكي النماذج: المزاد التنازلي، لعبة التفتيش مع «سبت المُسلّم»، التعاون المتكرر وسلاسل الأدوار، تقسيم الشراكة (شابلي/ناش)، ومحاكاة بالوكلاء المتعلمين.
3. **نتائج وقيوداً** بصراحة علمية: ما يثبته النموذج وما لا يثبته.
""")
    kpis([("وحدات سكنية", "90 غرفة"), ("عدسات النظام", "4"), ("نماذج ألعاب", "5"), ("طبقات المعمارية", "4")])
    key("كل تجربة في هذا التطبيق تفاعلية: غيّر المعاملات (الغرامة، احتمال الكشف، عدد المزايدين…) وراقب كيف يتغير <b>التوازن</b> والنتيجة.")
    warn("المعاملات الافتراضية <b>توضيحية</b> وليست مقاسة ميدانياً. المنهج صحيح رياضياً، أما الأرقام فيجب استبدالها ببيانات حقيقية قبل أي قرار تشغيلي.")

# ───────── الفكرة ─────────
with tabs[1]:
    st.subheader("1. المشكلة والفكرة")
    c1, c2 = st.columns(2)
    with c1:
        card("المشكلة", """
في السكن الجامعي: سكان يستخدمون سخانات الطبخ المحظورة (خطر حريق)، أعطال صيانة تتأخر، ومقاول يُحاسَب على التأخير.
الإدارة التقليدية تعتمد <b>العقاب والتفتيش</b>، فتنتج احتقاناً وشكاوى وتحايلاً.""")
        card("الفرضية المركزية", """
تغيير <b>قواعد اللعبة</b> (الحوافز والمعلومات والتسلسل الزمني) أنجع من تغيير <b>اللاعبين</b> (وعظهم أو معاقبتهم).
وهذا جوهر <b>تصميم الآليات (Mechanism Design)</b> — «الهندسة العكسية لنظرية الألعاب».""")
    with c2:
        card("أسئلة البحث", """
<ol><li>هل يخفض «سبت المُسلّم» (مسار كريم للتسليم الطوعي) المخالفات والتفتيش؟</li>
<li>كيف يسعّر المزاد التنازلي سلعة محدودة مقارنة بسعر ثابت؟</li>
<li>متى تستمر عادة الالتزام بين السكان (سلاسل الأدوار)؟</li>
<li>ما التقسيم العادل للأرباح بين الشريكين؟</li></ol>""")
        card("الإسهام", """
ربط <b>نظام برمجي حي</b> بنماذج رياضية قابلة للتجربة، وإظهار أن ميزات تبدو «واجهة» هي في الحقيقة آليات حوافز.""")
    st.markdown("#### اللاعبون وأهدافهم")
    st.dataframe(pd.DataFrame({
        "اللاعب": ["الساكن", "الإدارة/المشرف", "المقاول", "الفني", "المشتري (لقطة)", "الشريك التجاري"],
        "الهدف": ["الراحة والكرامة وتجنّب الغرامة", "السلامة وهدوء السكن بأقل تكلفة", "تقليل خسائر الحسم",
                  "إنهاء البلاغ بأقل جهد", "أقل سعر مع ضمان الحصول على السلعة", "حصة عادلة من الأرباح"],
        "الاستراتيجيات": ["التزام / مخالفة / تسليم طوعي", "تفتيش / تجاهل / عفو كريم", "إصلاح سريع / تأخير",
                          "إغلاق حقيقي / إغلاق شكلي", "اضغط الآن / انتظر انخفاض السعر", "تعاون / انسحاب"],
        "النموذج": ["لعبة التفتيش", "لعبة التفتيش", "لعبة المقاول (SLA)", "تحقق الساكن ?verify=1", "المزاد التنازلي", "شابلي/ناش"],
    }), use_container_width=True, hide_index=True)

# ───────── المعمارية ─────────
with tabs[2]:
    st.subheader("2. المعمارية (Architecture)")
    dot = """
digraph G {
  rankdir=LR; bgcolor="transparent"; fontname="Arial";
  node [shape=box, style="rounded,filled", fontname="Arial", color="#3b4f8a", fillcolor="#18223f", fontcolor="white"];
  edge [color="#8fa0c8", fontcolor="#c3cff0", fontname="Arial"];
  NFC [label="وسم NFC / QR\\n?room=304&basket=1&verify=1", fillcolor="#0f3d33"];
  Browser [label="المتصفح (iframe)\\nHTML + Tailwind + JavaScript\\nكائن state + محرك الزمن"];
  Streamlit [label="خادم Streamlit (Python)\\nبوابة PIN + قراءة الروابط\\nحقن القالب __ROOM__/__START__"];
  Secrets [label="st.secrets\\nMAQSOOM_PIN / أدوار", fillcolor="#3d2a0f"];
  WA [label="واتساب wa.me\\nتقارير جاهزة", fillcolor="#0f3d33"];
  Canvas [label="Canvas\\nبطاقة امسح واربح + المنحنيات"];
  NFC -> Streamlit [label="HTTP GET"];
  Secrets -> Streamlit;
  Streamlit -> Browser [label="HTML مُحقَن"];
  Browser -> Canvas;
  Browser -> WA [label="رابط مُرمَّز"];
}
"""
    st.graphviz_chart(dot, use_container_width=True)
    st.markdown("#### الطبقات الأربع")
    st.dataframe(pd.DataFrame({
        "الطبقة": ["العرض (Presentation)", "منطق المحاكاة (Simulation)", "الخدمة (Server)", "التكامل (Integration)"],
        "التقنية": ["HTML + Tailwind CDN + Canvas", "JavaScript: state + tickOneHour()", "Streamlit + hmac + session_state", "wa.me + NFC عبر معاملات الرابط"],
        "المسؤولية": ["عرض الغرف الـ90 والمؤشرات والمزاد", "تقدّم الزمن ساعة بساعة وسلوك الوكلاء",
                      "التحقق من الرمز وتمرير الغرفة والعدسة", "إرسال التقارير وفتح الواجهة من وسم المبنى"],
    }), use_container_width=True, hide_index=True)

    st.markdown("#### قرارات التصميم ولماذا")
    for t, d in [
        ("واجهة كاملة داخل iframe", "سرعة التفاعل (لا إعادة تحميل في كل نقرة) واستقلال الحالة؛ الثمن: الحالة لا تُحفظ بين الجلسات."),
        ("التحقق من الرمز على الخادم بـ hmac.compare_digest", "مقارنة بزمن ثابت تمنع هجمات قياس الزمن؛ مع قفل 60 ثانية بعد 3 محاولات خاطئة."),
        ("التحقق من رقم الغرفة بتعبير نمطي [1-6][0-9]{2}", "تعقيم المدخلات قبل حقنها في القالب (منع الحقن)."),
        ("وسوم NFC بدل التطبيقات", "صفر احتكاك: لمسة واحدة = رابط مباشر لغرفة الساكن، دون حساب ودون بيانات شخصية (PDPL)."),
        ("محرك زمن افتراضي", "اختبار السياسات (إيقاف درع العدالة…) دون المساس بالواقع: «ماذا لو؟» بلا مخاطرة."),
    ]:
        with st.expander(t):
            st.write(d)

    st.markdown("#### شرح مقاطع الكود الأصلي")
    with st.expander("① بوابة الإدارة: قفل المحاولات"):
        st.code("""if hmac.compare_digest(given, ADMIN_PIN.encode("utf-8")):
    ss.adm_ok = True
...
else:
    ss.adm_fails += 1
    if ss.adm_fails >= 3:
        ss.adm_lock = time.time() + 60""", language="python")
        st.write("**الفكرة:** رفع كلفة التخمين. في لغة الألعاب: نغيّر مصفوفة العوائد على المهاجم (كل تخمين خاطئ مكلف زمنياً) فيصبح «التخمين» استراتيجية مهيمَناً عليها.")
    with st.expander("② سعر المزاد التنازلي (لقطة)"):
        st.code("""const elapsed = Math.max(0, (Date.now() / 1000) - L.startTs);
const steps = Math.floor(elapsed / L.stepSec);
L.currentPrice = Math.max(L.floorPrice, L.startPrice - steps * L.stepSar);""", language="javascript")
        st.write("**الفكرة:** ساعة هولندية: يبدأ السعر عالياً وينزل بخطوة ثابتة حتى «أرضية الاحتياطي». أول من يضغط يفوز بالسعر الحالي. وهذه **لعبة توقيت** (متى أضغط؟).")
    with st.expander("③ تثبيت السعر وحساب الربح"):
        st.code("""const netGain = Math.max(0, lockedPrice - L.unitCost);
L.claimed += 1;
L.realizedProfit += netGain;""", language="javascript")
        st.write("ربح البائع لكل وحدة = السعر المثبّت − التكلفة. المخزون المحدود (stock) يعمل كـ**التزام مصداقي** بالندرة.")
    with st.expander("④ سبت المُسلّم مقابل المخالفة"):
        st.code("""if (rm.status === "cooking" && Math.random() < 0.32) {
  if (state.policies.basketReturn) { rm.status = "basket"; state.peakMoments += 1; }
  else { rm.status = "violation"; state.complaintsCount += 1; }
}""", language="javascript")
        st.write("**الفكرة:** نفس الحدث (ساكن يطبخ) يقود إلى مآلين حسب السياسة؛ هذه هي **الآلية** التي نحلّلها في تبويب «لعبة السخان».")
    with st.expander("⑤ درع العدالة (Poka-Yoke)"):
        st.code("""if (state.policies.justiceShield && rm.fault) {
  showToast("درع العدالة منع مخالفة ..."); return;
}""", language="javascript")
        st.write("يمنع تغريم غرفة لديها عطل صيانة مفتوح. **مكسب:** عدالة أعلى وشكاوى أقل. **كلفة محتملة:** *خطر أخلاقي (Moral Hazard)* — سنقيسه في المحاكاة.")
    with st.expander("⑥ شلال التصفية (Waterfall)"):
        st.code("""const net = gross - r.capital - r.fuelSpent;
const dist = Math.max(0, net);
const farisP = Math.round(dist * (r.farisSharePct / 100));""", language="javascript")
        st.write("رأس المال والبنزين يُسترجعان أولاً كـ«تعويض مساهمات» لا ربحاً، ثم يُقسَّم **الفائض فقط** بالنسبة المتفق عليها — انظر تبويب «الشراكة».")
    warn("""ملاحظات نقدية على الكود الأصلي (تذكر في المناقشة كـ«أعمال مستقبلية»):
<ul><li>الحالة كلها في ذاكرة المتصفح؛ لا حفظ دائم ولا قاعدة بيانات.</li>
<li>متغير الدور <code>CURRENT_ROLE</code> يُحسب في الخادم لكن الواجهة لا تستخدمه، فالصلاحيات شكلية حالياً.</li>
<li>رقم واتساب مكتوب في كود الواجهة (ظاهر لكل من يفحص الصفحة) — الأفضل جلبه من الإعدادات.</li>
<li>وجود رمز افتراضي احتياطي عند غياب الأسرار؛ يجب تعطيله في الإنتاج.</li>
<li>أسماء المشترين تُدرج في HTML دون تعقيم (خطر XSS) — يُستحسن استخدام <code>textContent</code>.</li></ul>""")

# ───────── خريطة النظرية ─────────
with tabs[3]:
    st.subheader("3. خريطة: ميزة في النظام ← نظرية ← أداة التحليل")
    st.dataframe(pd.DataFrame({
        "ميزة في النظام": ["لقطة: السعر ينزل كل 15 ثانية", "سبت المُسلّم (?basket=1)", "درع العدالة",
                           "سلاسل التزام الأدوار", "بوابة التمهّل (النظام 2)", "تصفية الشراكة (Waterfall)",
                           "السقف الأدنى لسعر لقطة", "حارس السيولة (4/4 مقاعد قبل الطلب)", "تأكيد الساكن ?verify=1"],
        "نظرية الألعاب / الاقتصاد": ["المزاد الهولندي ≡ المزاد بالسعر الأول", "لعبة التفتيش + تصميم الآليات",
                                     "عدالة إجرائية / خطر أخلاقي", "الألعاب المتكررة ومبرهنة الشعب (Folk)",
                                     "اقتصاد سلوكي (كانيمان)", "قيمة شابلي + مساومة ناش",
                                     "سعر الاحتياطي الأمثل (مايرسون 1981)", "الالتزام المصداقي (Commitment)",
                                     "إشارات مكلفة / حلقة جودة"],
        "المختبر": ["🔨 المزاد", "🔥 السخان", "🤖 المحاكاة", "🔁 التعاون", "—", "⚖️ الشراكة", "🔨 المزاد", "—", "—"],
    }), use_container_width=True, hide_index=True)
    key("المفهوم الأهم: <b>تصميم الآلية</b> يبدأ من <i>النتيجة المرغوبة</i> (سكن آمن، ربح معقول) ثم يصمم القواعد بحيث يكون السلوك المرغوب هو <b>رد الفعل الأمثل</b> لكل لاعب.")
    st.markdown("""
**مفاهيم أساسية يجب إتقانها للمناقشة**
- **توازن ناش:** ملف استراتيجيات لا يرغب أي لاعب في الانحراف عنه منفرداً.
- **الاستراتيجية المهيمَنة:** أفضل دائماً مهما فعل الآخرون (مثل التخمين بعد قفل البوابة).
- **التوازن المختلط:** يعشّي اللاعب بين فعلين باحتمالات تجعل الخصم غير مبالٍ بينهما (مثل التفتيش العشوائي).
- **التكافؤ الاستراتيجي:** المزاد الهولندي والمزاد المغلق بالسعر الأول متكافئان (فيكري 1961).
- **تكافؤ العائد:** تحت شروط معينة، تدرّ أنواع المزادات الشائعة نفس العائد المتوقع للبائع.
""")

# ───────── مختبر المزاد ─────────
with tabs[4]:
    st.subheader("4. مختبر المزاد التنازلي (لقطة)")
    st.markdown("""
**القاعدة في النظام:** السعر يبدأ عند `start` وينزل `step` ريال كل `stepSec` ثانية حتى `floor`. من يضغط أولاً يحجز بالسعر الحالي.
**النمذجة:** لكل مشتري قيمة خاصة $v_i$ (أقصى ما يدفعه). يقرر **متى** يضغط، أي يختار سعراً $b_i$ ويضغط حين تصل الساعة إليه.
بما أن الفائز يدفع سعره هو، فهو يُخفّض عرضه عن قيمته: $b_i = L + \\alpha\\,(v_i - L)$ حيث $\\alpha$ **معامل التظليل**.
""")
    st.latex(r"\text{توازن (وحدة واحدة، قيم منتظمة } U[L,H]):\quad \alpha^* = \frac{n-1}{n},\qquad E[\text{سعر الفوز}] = L + \frac{n-1}{n+1}(H-L)")
    c = st.columns(4)
    n = c[0].slider("عدد المشترين المحتملين n", 2, 15, 6)
    k = c[1].slider("المخزون (وحدات)", 1, 8, 2)
    L = c[2].number_input("أدنى قيمة للمشترين L", 10.0, 200.0, 35.0, 1.0)
    H = c[3].number_input("أعلى قيمة H", 20.0, 300.0, 85.0, 1.0)
    c = st.columns(4)
    start = c[0].number_input("سعر البداية", 10.0, 300.0, 75.0, 1.0)
    reserve = c[1].number_input("الأرضية (الاحتياطي)", 0.0, 300.0, 45.0, 1.0)
    step = c[2].number_input("خطوة النزول (ريال)", 0.1, 10.0, 1.0, 0.1)
    cost = c[3].number_input("تكلفة الوحدة", 0.0, 200.0, 30.0, 1.0)
    alpha = st.slider("معامل التظليل α للجميع (1 = يضغط عند قيمته الكاملة)", 0.40, 1.00, float(round((n - 1) / n, 2)), 0.01)
    if H <= L or start <= reserve:
        st.error("تأكد أن H > L وأن سعر البداية > الأرضية.")
    else:
        res = dutch_experiment(n, k, L, H, start, reserve, step, cost, alpha, 20000, 7)
        kpis([("ربح البائع/جولة (مزاد)", f"{res['profit']:.1f}"), ("متوسط سعر البيع", f"{res['avg_price']:.1f}"),
              ("وحدات مباعة/جولة", f"{res['units']:.2f}"),
              (f"أفضل سعر ثابت ({res['best_p']:.0f})", f"{res['best_profit']:.1f}")])
        if res["profit"] > res["best_profit"] + 0.3:
            key("المزاد التنازلي **تفوّق** على أفضل سعر ثابت: الساعة تلتقط قيماً مختلفة بدل سعر واحد.")
        elif res["profit"] < res["best_profit"] - 0.3:
            warn("السعر الثابت الأمثل تفوّق هنا. غالباً لأن α بعيد عن التوازن أو الأرضية/البداية تقيّدان المزاد. جرّب α قرب (n−1)/n.")
        else:
            st.info("النتيجتان متقاربتان.")
        st.markdown("**ربح السعر الثابت عند كل سعر** (لاحظ الذروة: هذا «السعر الاحتكاري» المقابل)")
        st.line_chart(pd.DataFrame({"ربح السعر الثابت": res["curve"]}, index=np.round(res["grid"], 1)))

        st.markdown("#### أ) اختبار التوازن: هل يربح أحد بالانحراف؟")
        st.write("نثبّت الجميع عند α ونترك مشترياً واحداً يجرّب معاملات مختلفة. قمة المنحنى = **أفضل رد** له. إن وقعت قمته عند α نفسه فنحن عند توازن.")
        grid, util = dutch_best_response(n, k, L, H, start, reserve, step, alpha, 20000, 11)
        st.line_chart(pd.DataFrame({"المنفعة المتوقعة للمنحرف": util}, index=grid))
        best_a = grid[int(np.argmax(util))]
        kpis([("أفضل رد رقمياً", f"{best_a:.2f}"), ("α المفترض للآخرين", f"{alpha:.2f}"),
              ("α النظري (k=1، بلا قيود)", f"{(n - 1) / n:.2f}")])
        if abs(best_a - alpha) <= 0.04:
            key("الانحراف لا يفيد: <b>توازن ناش تقريبي</b>.")
        else:
            warn(f"أفضل رد ({best_a:.2f}) يختلف عن α ({alpha:.2f}) ⇒ هذا ليس توازناً؛ سيتجه اللاعبون نحو {best_a:.2f}.")

        st.markdown("#### ب) فحص النظرية (تكافؤ العائد)")
        chk = dutch_experiment(n, 1, L, H, 10_000.0, 0.0, 0.01, 0.0, (n - 1) / n, 20000, 3, posted=False)
        theo = L + (n - 1) / (n + 1) * (H - L)
        kpis([("المتوسط المحاكى", f"{chk['avg_price']:.2f}"), ("المعادلة النظرية", f"{theo:.2f}")])
        st.caption("وحدة واحدة، بلا أرضية، بداية عالية جداً وخطوة دقيقة: يجب أن يتطابق الرقمان تقريباً — هذا اختبار صحة للمحاكاة.")
    key("لماذا الأرضية مهمة؟ في نظرية مايرسون: <b>سعر احتياطي</b> أعلى من تكلفة البائع يرفع عائده المتوقع لأنه يقتطع قيماً منخفضة. لكنه يخاطر بعدم البيع — وهذه المفاضلة هي ما يعالجه شريط الأرضية في «لقطة».")

# ───────── لعبة السخان ─────────
with tabs[5]:
    st.subheader("5. لعبة السخان: التفتيش مقابل «سبت المُسلّم»")
    st.markdown("""
**اللاعبان:** الساكن (يطبخ / يلتزم) والإدارة (تفتّش / تتجاهل). هذه **لعبة تفتيش (Inspection Game)** كلاسيكية؛ لا يوجد فيها توازن نقي، بل **توازن مختلط**:
الإدارة تفتّش بعشوائية محسوبة، والساكن يخالف بنسبة محسوبة.
""")
    c = st.columns(3)
    b = c[0].slider("منفعة الطبخ للساكن (b)", 1.0, 20.0, 6.0, 0.5)
    F = c[1].slider("الغرامة (F)", 1.0, 60.0, 20.0, 1.0)
    p = c[2].slider("احتمال الكشف عند التفتيش (p)", 0.1, 1.0, 0.7, 0.05)
    c = st.columns(3)
    cc = c[0].slider("تكلفة التفتيش على الإدارة (c)", 0.1, 10.0, 2.0, 0.1)
    D = c[1].slider("ضرر الحريق المتوقع من مخالفة غير مكتشفة (D)", 1.0, 100.0, 30.0, 1.0)
    h = c[2].slider("احتكاك/شكاوى عند التغريم (h)", 0.0, 50.0, 12.0, 0.5)
    st.markdown("**مع السبت:** يتوفر خيار ثالث للساكن (تسليم طوعي) بمنفعة معنوية g، وتكلفة معالجة m على الإدارة، واحتكاك أقل h'.")
    c = st.columns(3)
    g = c[0].slider("منفعة الكرامة/المعاملة الكريمة (g)", 0.0, 10.0, 2.0, 0.5)
    m_ = c[1].slider("تكلفة معالجة السبت (m)", 0.0, 5.0, 0.5, 0.1)
    h2 = c[2].slider("الاحتكاك مع السبت (h')", 0.0, 50.0, 4.0, 0.5)

    A1, B1 = inspection_game(b, F, p, cc, D, h)
    A2, B2 = inspection_game(b, F, p, cc, D, h2, True, g, m_)
    e1, e2 = nash_equilibria(A1, B1), nash_equilibria(A2, B2)

    def show(eq, rows, cols, title):
        st.markdown(f"##### {title}")
        if not eq:
            st.write("لا توازن مكتشف (لعبة منحلّة؟).")
            return None
        for X, Y, ua, ub in eq:
            dd = {r: f"{x:.1%}" for r, x in zip(rows, X)}
            dd.update({c_: f"{y:.1%}" for c_, y in zip(cols, Y)})
            st.dataframe(pd.DataFrame([dd]), hide_index=True, use_container_width=True)
            kpis([("منفعة الساكن", f"{ua:.2f}"), ("منفعة الإدارة", f"{ub:.2f}")])
        return eq[0]

    col1, col2 = st.columns(2)
    with col1:
        r1 = show(e1, ["يطبخ", "يلتزم"], ["تفتيش", "تجاهل"], "بدون سبت (غرامة فقط)")
    with col2:
        r2 = show(e2, ["يطبخ", "تسليم طوعي", "يلتزم"], ["تفتيش", "تجاهل"], "مع سبت المُسلّم")

    st.latex(r"q^{*}=\Pr[\text{مخالفة}]=\frac{c}{p\,(D-h)}\qquad x^{*}_{\text{بدون}}=\frac{b}{pF}\qquad x^{*}_{\text{مع السبت}}=\frac{b-g}{pF}")
    st.markdown("""
**قراءة النتيجة (وهي غير بديهية):**
- **نسبة المخالفة** في التوازن تحددها **حوافز المفتِّش** لا حوافز المخالف! ($c, p, D, h$). رفع الغرامة F **لا** يخفض المخالفة، بل **يخفض كمية التفتيش اللازمة**.
- السبت يخفض احتكاك التنفيذ ($h'<h$) فتزداد **مصداقية** التفتيش ⇒ تنخفض المخالفة؛ ويخفض التفتيش اللازم بمقدار $g$.
- ليس مجانياً: الإدارة تتحمل تكلفة المعالجة m — لذا قد ينخفض عائدها المباشر.
""")
    if D <= h or D <= h2:
        warn("D ≤ h: ضرر الحريق أقل من الاحتكاك؛ الصيغة الجبرية تنهار (لا تفتيش مجدٍ). هذه حالة تعليمية: الإدارة لا تفتّش أصلاً.")
    # مخطط حساسية: المخالفة مقابل الاحتكاك
    hs = np.linspace(0, max(D - 0.5, 1), 40)
    qs = [cc / (p * (D - x)) if D > x else np.nan for x in hs]
    st.markdown("**حساسية نسبة المخالفة تجاه الاحتكاك h** (كلما قلّ الاحتكاك قلّت المخالفة)")
    st.line_chart(pd.DataFrame({"نسبة المخالفة q*": np.clip(qs, 0, 1)}, index=np.round(hs, 1)))
    key("درس التصميم: لا تعاقب أكثر — <b>اجعل الإنفاذ أرخص وأكثر مصداقية</b>. هذا ما يفعله السبت و«درع العدالة».")

# ───────── التعاون المتكرر ─────────
with tabs[6]:
    st.subheader("6. التعاون المتكرر وسلاسل الأدوار")
    st.markdown("""
اللعبة المفردة بين سكّانين قد تكون **معضلة سجين**: الخيانة (مخالفة) مغرية رغم أن التعاون الجماعي أفضل.
لكن السكان **يلتقون يومياً** (لعبة مكررة). تُظهر **مبرهنة الشعب (Folk Theorem)** أن التعاون يصبح توازناً حين يكون وزن المستقبل كافياً.
""")
    c = st.columns(4)
    Tt = c[0].number_input("إغراء الخيانة T", 2.0, 20.0, 5.0, 0.5)
    R = c[1].number_input("مكافأة التعاون R", 1.0, 19.0, 3.0, 0.5)
    P = c[2].number_input("عقوبة الخيانة المتبادلة P", 0.0, 18.0, 1.0, 0.5)
    S = c[3].number_input("خسارة المخدوع S", -10.0, 17.0, 0.0, 0.5)
    if not (Tt > R > P > S and 2 * R > Tt + S):
        st.error("شروط معضلة السجين: T > R > P > S و 2R > T + S.")
    else:
        dstar = (Tt - R) / (Tt - P)
        delta = st.slider("وزن المستقبل δ (كم يهتم الساكن بالغد؟)", 0.0, 0.99, 0.6, 0.01)
        st.latex(r"\delta^{*}=\frac{T-R}{T-P}\quad\Rightarrow\quad \text{التعاون (الحقد الأبدي) توازن إن } \delta\ge\delta^{*}")
        kpis([("δ الحرج", f"{dstar:.2f}"), ("δ الحالي", f"{delta:.2f}"),
              ("الحكم", "✅ التعاون مستدام" if delta >= dstar else "❌ الخيانة أربح")])
        st.markdown("##### ما علاقة سلاسل الأدوار؟")
        st.write("إن كانت سلسلة الدور تمنح قيمة يومية s (فخر/سمعة/مكافأة)، وكانت منفعة المخالفة الواحدة b، فالامتناع توازن إذا:")
        st.latex(r"b\;\le\;s\cdot\frac{\delta}{1-\delta}")
        cs = st.columns(2)
        s_ = cs[0].slider("قيمة السلسلة اليومية s", 0.0, 5.0, 1.0, 0.1)
        b_ = cs[1].slider("منفعة مخالفة واحدة b", 0.0, 20.0, 4.0, 0.5)
        thr = s_ * delta / (1 - delta)
        kpis([("الحد الأقصى المحتمل للإغراء", f"{thr:.2f}"), ("الإغراء الفعلي b", f"{b_:.2f}")])
        (key if b_ <= thr else warn)("سلسلة الدور كافية لردع المخالفة." if b_ <= thr else "السلسلة ضعيفة: الإغراء يفوق ما يخسره الساكن من فقدانها. ارفع القيمة اليومية أو أطل أفق العلاقة.")

        st.markdown("##### بطولة أكسلرود (Axelrod): من يفوز في بيئة مليئة بالأخطاء؟")
        noise = st.slider("احتمال الخطأ في التنفيذ (ضجيج)", 0.0, 0.2, 0.02, 0.01)
        names, M = tournament(Tt, R, P, S, 100, noise, 12, 5)
        score = M.mean(axis=1)
        df = pd.DataFrame({"متوسط العائد": score}, index=names).sort_values("متوسط العائد", ascending=False)
        st.bar_chart(df)
        st.dataframe(pd.DataFrame(M, index=names, columns=names).round(2), use_container_width=True)
        key("الاستراتيجيات «الطيبة لكن الحازمة» (المعاملة بالمثل، بافلوف، المتسامح) تتفوق عادةً، ومع الضجيج يتفوق <b>التسامح</b> على الحقد الأبدي. وهذا يبرر «التشجيع الإيجابي 5:1» بدل التشهير.")

# ───────── الشراكة ─────────
with tabs[7]:
    st.subheader("7. الشراكة: ما التقسيم العادل؟ (لعبة تعاونية)")
    st.markdown("""
فارس يضع رأس المال والسيارة والبنزين، والشريك اختار المنتجات وصمّم اللوجو. كم يستحق كل منهما من **الربح**؟ أداتان:
**قيمة شابلي** (مساهمة كل لاعب بالمتوسط على كل ترتيبات الانضمام) و**حل ناش للمساومة** (توزيع الفائض فوق نقطة التهديد).
""")
    c = st.columns(3)
    pk = c[0].number_input("سعر البكج", 10.0, 200.0, 60.0, 1.0)
    npk = c[1].number_input("عدد البكجات", 1, 100, 10, 1)
    cap = c[2].number_input("رأس المال", 0.0, 2000.0, 300.0, 10.0)
    c = st.columns(3)
    fuel = c[0].number_input("البنزين والمواقف", 0.0, 500.0, 40.0, 5.0)
    vF = c[1].number_input("ربح فارس منفرداً v({F}) (بدون الشريك)", 0.0, 1000.0, 20.0, 5.0)
    vP = c[2].number_input("ربح الشريك منفرداً v({P}) (بلا رأس مال)", 0.0, 1000.0, 0.0, 5.0)
    Vtot = max(0.0, pk * npk - cap - fuel)
    phi_F = 0.5 * vF + 0.5 * (Vtot - vP)
    phi_P = 0.5 * vP + 0.5 * (Vtot - vF)
    st.latex(r"\varphi_F=\tfrac12 v(F)+\tfrac12\big[v(FP)-v(P)\big]\qquad \varphi_P=\tfrac12 v(P)+\tfrac12\big[v(FP)-v(F)\big]")
    beta = st.slider("قوة مساومة فارس β (ناش غير المتماثل)", 0.0, 1.0, 0.5, 0.05)
    surplus = Vtot - vF - vP
    nb_F = vF + beta * surplus
    nb_P = vP + (1 - beta) * surplus
    split = st.slider("نسبة فارس المتفق عليها (النظام: 60%)", 0, 100, 60, 1) / 100
    kpis([("الربح الصافي الكلي", f"{Vtot:.0f}"), ("فارس (شابلي)", f"{phi_F:.1f}"), ("الشريك (شابلي)", f"{phi_P:.1f}"),
          ("فارس (ناش β)", f"{nb_F:.1f}"), ("الشريك (ناش β)", f"{nb_P:.1f}")])
    st.dataframe(pd.DataFrame({
        "الطريقة": ["شابلي", "ناش (β)", f"النظام ({split:.0%}/{1 - split:.0%})"],
        "فارس": [phi_F, nb_F, Vtot * split], "الشريك": [phi_P, nb_P, Vtot * (1 - split)],
        "نسبة فارس": [phi_F / Vtot if Vtot else 0, nb_F / Vtot if Vtot else 0, split]}).round(2),
        hide_index=True, use_container_width=True)
    if surplus > 0:
        implied = (Vtot * split - vF) / surplus
        kpis([("قوة المساومة الضمنية لفارس في تقسيم النظام", f"{implied:.2f}")])
        st.caption("إن كانت قريبة من 0.5 فالتقسيم قريب من «العدل المتماثل»؛ أعلى بكثير تعني أن فارس يأخذ فوق مساهمته الهامشية (ربما مبرر برأس المال والمخاطرة).")
    st.markdown("""
**الشلال (Waterfall):** 1) إرجاع رأس المال لفارس ← 2) إرجاع البنزين ← 3) تقسيم **الفائض** فقط.
منطقياً هذا يعامل الأولين كـ«استرداد مساهمات» لا ربح، وهو متسق مع شابلي لأن مساهمة فارس النقدية تُعوَّض قبل الاقتسام.
""")
    warn("قيمة v({F}) و v({P}) تقديرات تفاوضية: هي ما يحصل عليه كل طرف لو انفصل. اتفقا عليها **قبل** البدء (إغلاق أبواب النزاع مسبقاً).")

# ───────── محاكاة الوكلاء ─────────
with tabs[8]:
    st.subheader("8. محاكاة بالوكلاء المتعلمين (Agent-Based + Roth–Erev)")
    st.markdown("""
كل ساكن **يتعلم بالتجربة**: يزيد ميله إلى الفعل الذي أعطاه عائداً أفضل (تعلم تعزيزي بسيط). الإدارة تفتّش نسبة ثابتة من الغرف يومياً.
نقارن **أربع سياسات**: (غرامة فقط) / (+درع العدالة) / (+سبت المُسلّم) / (الاثنان معاً).
""")
    c = st.columns(4)
    days = c[0].slider("عدد الأيام", 30, 200, 120, 10)
    runs = c[1].slider("عدد التكرارات", 5, 40, 15, 5)
    rho = c[2].slider("نسبة الغرف المفتَّشة يومياً ρ", 0.02, 0.6, 0.15, 0.01)
    phi_ = c[3].slider("نسبة الغرف ذات العطل المفتوح φ", 0.0, 0.6, 0.2, 0.05)
    c = st.columns(4)
    Fa = c[0].slider("الغرامة F", 1.0, 60.0, 15.0, 1.0, key="Fa")
    pa = c[1].slider("احتمال الكشف p", 0.1, 1.0, 0.6, 0.05, key="pa")
    ga = c[2].slider("منفعة التسليم الطوعي g", 0.0, 10.0, 3.0, 0.5, key="ga")
    blo, bhi = c[3].slider("نطاق منفعة الطبخ b عبر السكان", 0.0, 20.0, (2.0, 10.0), 0.5)
    c = st.columns(2)
    kf = c[0].slider("احتمال شكوى من غرامة عادلة", 0.0, 1.0, 0.1, 0.05)
    ku = c[1].slider("احتمال شكوى من غرامة ظالمة (غرفة لديها عطل)", 0.0, 1.0, 0.6, 0.05)

    scen = [("غرامة فقط", False, False), ("+ درع العدالة", False, True),
            ("+ سبت المُسلّم", True, False), ("سبت + درع", True, True)]
    series, rows = {}, []
    for name, bk, sh in scen:
        cr, comp, fn, ex = abm(bk, sh, 90, days, runs, blo, bhi, Fa, pa, rho, ga, phi_, kf, ku, 42)
        series[name] = cr
        rows.append({"السياسة": name, "مخالفات (آخر 30 يوماً)": f"{cr[-30:].mean():.1%}",
                     "إجمالي الشكاوى": round(comp, 1), "إجمالي الغرامات": round(fn, 0),
                     "مخالفات معفاة بالدرع": round(ex, 0)})
    st.line_chart(pd.DataFrame(series))
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.markdown("""
**كيف تقرأ النتائج؟**
- الخط الأدنى = أنجح سياسة في خفض المخالفة.
- **درع العدالة** يخفض الشكاوى لكنه يخلق **معفيين** (عمود «مخالفات معفاة») — هذا **الخطر الأخلاقي**: قد يتعلم بعض السكان أن العطل «تذكرة إعفاء». التوصية: الدرع لا يُفعَّل إلا بعد توثيق العطل فعلاً من الفني.
- **السبت** يفتح مساراً مقبولاً للتراجع؛ كلما زادت g تحوّل السكان إلى التسليم الطوعي.
""")
    warn("المحاكاة تبسّط الواقع (وكلاء مستقلون، تفتيش عشوائي، لا تأثير بين الجيران). هي أداة <b>استكشاف فرضيات</b> لا دليل إثبات؛ التحقق الحقيقي يتطلب تجربة ميدانية.")

# ───────── الخاتمة ─────────
with tabs[9]:
    st.subheader("9. النتائج والتوصيات والقيود")
    st.markdown("""
**النتائج الرئيسية**
1. **المزاد التنازلي** يستخرج قيماً متباينة من المشترين ويقترب من سعر ثابت أمثل حين يكون التظليل قرب التوازن؛ وتتحقق نظرية تكافؤ العائد رقمياً.
2. **لعبة السخان:** مخالفة التوازن تُحدَّد بحوافز المفتِّش؛ لذلك أفضل أدوات التخفيض هي خفض تكلفة التفتيش ورفع مصداقية الإنفاذ (احتكاك أقل) لا تضخيم الغرامة.
3. **التعاون المتكرر:** سلاسل الأدوار تعمل حين يكون أفق العلاقة طويلاً بما يكفي ($\\delta \\ge \\delta^*$)؛ والتسامح أفضل من الحقد في بيئة الأخطاء.
4. **الشراكة:** قيمة شابلي وحل ناش يوفران مرجعاً موضوعياً لتقييم تقسيم 60/40.
5. **المحاكاة:** درع العدالة يحسّن العدالة الإجرائية لكنه يحتاج حارساً ضد الخطر الأخلاقي.

**التوصيات**
- فعّل السبت مع إبقاء تفتيش عشوائي منخفض الكلفة.
- اربط درع العدالة بتوثيق فني للعطل.
- حافظ على أرضية سعر في «لقطة» وعلى مخزون محدود ومعلن (التزام مصداقي).
- وثّق اتفاق الشراكة قبل البدء بأرقام v({F}) و v({P}).

**القيود وأعمال مستقبلية**
- معاملات توضيحية غير مقاسة؛ تُجمع بيانات حقيقية (احتمال الكشف، منفعة الطبخ، قيم المشترين).
- نموذج المزاد افتراضه قيماً خاصة مستقلة منتظمة؛ الواقع قد يختلف (ارتباط، توقعات).
- النظام يحتاج حفظاً دائماً وصلاحيات فعلية (انظر الملاحظات النقدية في تبويب المعمارية).
- اختبار A/B ميداني بين مبنيين لقياس أثر السبت فعلياً.
""")
    st.markdown("#### أسئلة متوقعة في المناقشة (واستعد لها)")
    for q, a in [
        ("لماذا لا يوجد توازن نقي في لعبة السخان؟", "لو فتّشت الإدارة دائماً لالتزم الجميع فلا فائدة من التفتيش؛ ولو تجاهلت دائماً لخالف الجميع. لذا يُحافظ على عدم اليقين بتوازن مختلط."),
        ("ما الفرق بين المزاد الهولندي ومزاد فيكري؟", "فيكري (السعر الثاني): الفائز يدفع ثاني أعلى عرض والصدق استراتيجية مهيمنة. الهولندي ≡ السعر الأول: الفائز يدفع عرضه فيُظلِّل. العائد المتوقع متساوٍ نظرياً."),
        ("هل نتائجك قابلة للتعميم؟", "لا؛ هي نماذج مبسطة بمعاملات توضيحية. قيمتها في كشف **الاتجاهات والعلاقات** (مثل أن المخالفة تتحدد بحوافز المفتش) لا في الأرقام المطلقة."),
        ("لماذا تعدّ السبت آلية وليس مجرد لطف؟", "لأنه يغيّر مجموعة الاستراتيجيات المتاحة وعوائدها فيُحرّك التوازن؛ اللطف وحده لا يغيّر البنية."),
        ("ما الخطر الأخلاقي في درع العدالة؟", "الاستفادة الانتهازية: تعمد تسجيل عطل لتحصين الغرفة. العلاج: التحقق من الفني (إشارة مكلفة) وحد أقصى للإعفاء."),
        ("ما المقصود بتصميم الآليات؟", "الهندسة العكسية للألعاب: نختار القواعد بحيث يؤدي سعي كل لاعب لمصلحته إلى نتيجة مرغوبة اجتماعياً (توافق الحوافز)."),
    ]:
        with st.expander(q):
            st.write(a)

    st.markdown("#### المراجع")
    st.markdown("""
1. Nash, J. (1950). *Equilibrium points in n-person games.* PNAS.
2. Vickrey, W. (1961). *Counterspeculation, auctions, and competitive sealed tenders.* Journal of Finance.
3. Myerson, R. (1981). *Optimal auction design.* Mathematics of Operations Research.
4. Shapley, L. (1953). *A value for n-person games.* Contributions to the Theory of Games II.
5. Rubinstein, A. (1982). *Perfect equilibrium in a bargaining model.* Econometrica.
6. Axelrod, R. (1984). *The Evolution of Cooperation.* Basic Books.
7. Roth, A. & Erev, I. (1995). *Learning in extensive-form games.* Games and Economic Behavior.
8. Kahneman, D. & Tversky, A. (1979). *Prospect theory.* Econometrica.
9. Thaler, R. & Sunstein, C. (2008). *Nudge.* Yale University Press.
10. Milgrom, P. (2004). *Putting Auction Theory to Work.* Cambridge University Press.
11. Coase, R. (1972). *Durability and monopoly.* Journal of Law and Economics.
""")
