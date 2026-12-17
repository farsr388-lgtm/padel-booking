# -*- coding: utf-8 -*-
"""
مشروع تخرج تفاعلي + وضع الحياة الموحّدة (تصميم آليات الذات)
«تصميم الحوافز في منظومة سكن جامعي ذكية وحياتك اليومية:
 نظرية الألعاب وتصميم الآليات من خلال التوأم الرقمي ومنصة لقطة للمزاد التنازلي»

التشغيل:  streamlit run graduation_project.py
"""
import datetime
import math
import re
from itertools import combinations

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="تصميم الحوافز — وضع الحياة الموحّدة ومشروع التخرج",
    page_icon="🎓",
    layout="wide",
)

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
.hero {background:linear-gradient(135deg,#1a2a6c,#2b1055 60%,#0f766e); border-radius:20px; padding:24px 26px; margin-bottom:12px;}
.hero h1 {margin:0 0 6px 0; font-size:1.85rem;} .hero p {color:#d6defa; margin:0; line-height:1.85;}
.card {background:#121a30; border:1px solid #243256; border-radius:16px; padding:14px 16px; margin:10px 0;}
.card h4 {margin:0 0 6px 0; color:#9db4ff !important;}
.key {background:#0f2a22; border:1px solid #14805a; border-radius:12px; padding:10px 14px; margin:8px 0; color:#b8f3d8;}
.warn {background:#33270a; border:1px solid #b9801a; border-radius:12px; padding:10px 14px; margin:8px 0; color:#ffe2a1;}
.kpi {display:inline-block; min-width:140px; background:#0e1730; border:1px solid #243256; border-radius:12px;
  padding:8px 12px; margin:4px; text-align:center;}
.kpi b {display:block; font-size:1.25rem; color:#fff;} .kpi span {font-size:.75rem; color:#8fa0c8;}
.stTabs [data-baseweb="tab-list"] {gap:2px; flex-wrap:wrap;}
.stTabs [data-baseweb="tab"] {padding:8px 12px; font-size:.9rem;}
code, pre {direction:ltr !important; text-align:left !important;}
[data-testid="stMetricValue"] {direction:ltr;}
div[role="radiogroup"] {gap:8px;}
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
    j = np.ceil((start - b) / step - 1e-12)
    price = start - j * step
    ok = price >= reserve - 1e-9
    key_ = np.where(ok, price + rng.random((T, n)) * 1e-6, -np.inf)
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
        rng2 = np.random.default_rng(seed + 1)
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
    """الصفوف: المقيم (أو الذات الحالية). الأعمدة: الإدارة (أو الذات المنظِّمة) {تفتيش، تجاهل}."""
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


# ───────────────────────── 4) المحاكاة القائمة على الوكلاء (رووث-إيريف) ─────────────────────────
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


# ───────────────────────── 5) نموذج الحساسات وفلتر الضجيج ─────────────────────────
def _sf(x, mu, sd):
    return 0.5 * math.erfc((x - mu) / (sd * math.sqrt(2)))


def sensor_pf(thr, confirm_s, heater_mu=4.5, heater_sd=0.9):
    p = _sf(thr, heater_mu, heater_sd)
    steady = [(0.10, 0.1, 0.1), (0.35, 0.4, 0.12), (0.30, 0.5, 0.12), (0.25, 1.0, 0.2)]
    f_steady = sum(w * _sf(thr, mu, sd) for w, mu, sd in steady)
    f_spike = 0.3 * _sf(thr, 6.0, 1.0) * math.exp(-confirm_s / 1.2)
    return p, min(1.0, f_steady + f_spike)


def idea_filter_pf(thresh, cool_days):
    """نموذج مماثل لنافذة التأكيد الزمني: يفصل الأفكار الجوهرية عن ومضات الحماس العابرة."""
    p_keep = _sf(thresh, 7.5, 1.2)
    f_low = 0.5 * _sf(thresh, 3.5, 1.2)
    f_hype = 0.5 * _sf(thresh, 7.2, 1.0) * math.exp(-cool_days / 2.0)
    return p_keep, min(1.0, f_low + f_hype)


@st.cache_data(show_spinner=False)
def life_continuity_sim(days, noise_prob, runs, seed):
    """مقارنة 30 يوماً: نظام صارم (Grim) مقابل نظام متسامح + اليوم المصغّر (Forgiving + MVD)."""
    rng = np.random.default_rng(seed)
    strict_daily = np.zeros(days)
    mvd_daily = np.zeros(days)
    strict_longest = 0.0
    mvd_longest = 0.0
    strict_total = 0.0
    mvd_total = 0.0

    for _ in range(runs):
        s_active = True
        s_cur = s_max = 0
        m_cur = m_max = 0
        prev_bad = False

        for d in range(days):
            bad_day = rng.random() < noise_prob

            # الصارم: يوم تعثر واحد يهدم السلسلة ويضعف العودة مؤقتاً
            if s_active:
                if bad_day:
                    s_active = False
                    s_cur = 0
                else:
                    s_cur += 1
                    strict_daily[d] += 1
                    strict_total += 1
            else:
                # فرصة بطيئة لإعادة الإقلاع بعد الهبوط النفسي
                if not bad_day and rng.random() < 0.25:
                    s_active = True
                    s_cur = 1
                    strict_daily[d] += 1
                    strict_total += 1
            if s_cur > s_max:
                s_max = s_cur

            # المتسامح + اليوم المصغّر: يتحمل يوماً مضطرباً واحداً، ولا تنكسر السلسلة إلا مع تعثرين متتاليين دون MVD
            if bad_day:
                if prev_bad and rng.random() < 0.55:
                    m_cur = 0
                else:
                    # يوم مصغّر يحافظ على الزخم (75% من وزن الالتزام الكامل)
                    m_cur += 1
                    mvd_daily[d] += 0.75
                    mvd_total += 0.75
                prev_bad = True
            else:
                m_cur += 1
                mvd_daily[d] += 1.0
                mvd_total += 1.0
                prev_bad = False
            if m_cur > m_max:
                m_max = m_cur

        strict_longest += s_max
        mvd_longest += m_max

    return (
        strict_daily / runs,
        mvd_daily / runs,
        strict_longest / runs,
        mvd_longest / runs,
        strict_total / runs,
        mvd_total / runs,
    )


def default_life_db():
    return pd.DataFrame([
        {"البند": "مراجعة أعطال سكن جامعة 3 + إغلاق التنسيق 5:00 م", "المسار": "سكن جامعة 3", "طاقة WHOOP": "أي طاقة", "الحالة": "نشط", "الموعد": "يومياً 17:00", "رابط / ملاحظة": "إرسال تحديث استباقي لأي متأخر قبل السؤال"},
        {"البند": "متابعة القطع والملاحظات مع أ. باسم والمشغّل", "المسار": "سكن جامعة 3", "طاقة WHOOP": "أصفر", "الحالة": "بانتظار رد", "الموعد": "غداً 10:00", "رابط / ملاحظة": "المطلوب + المسؤول + موعد التحديث"},
        {"البند": "مذاكرة دبلوم ريادة الأعمال والابتكار (جامعة الملك فيصل)", "المسار": "دراسة", "طاقة WHOOP": "أخضر", "الحالة": "نشط", "الموعد": "مساءً 18:30", "رابط / ملاحظة": "Blackboard (اليوم المصغّر: 10 دقائق)"},
        {"البند": "حسم قرار / التقديم على دبلوم إنترنت الأشياء بجامعة الطائف", "المسار": "مقابلة / حدث", "طاقة WHOOP": "أخضر", "الحالة": "نشط", "الموعد": "2026-12-24", "رابط / ملاحظة": "تنبيه قبل بيوم + قبل بساعة"},
        {"البند": "تمرين Fast Fitness (أو مشي 15 د لليوم الأصفر/الأحمر)", "المسار": "صحة ونوم", "طاقة WHOOP": "أخضر", "الحالة": "مركون", "الموعد": "حسب جدول الأسبوع", "رابط / ملاحظة": "يُفعّل تلقائياً باللون الأخضر"},
        {"البند": "ليلة بادل مع قروب بادل جدة / طلعة", "المسار": "طلعات / بادل", "طاقة WHOOP": "أخضر", "الحالة": "مركون", "الموعد": "نهاية الأسبوع", "رابط / ملاحظة": "كتم إشعارات الدوام"},
        {"البند": "تصميم أو تجربة على Bambu Lab A1 mini / تصوير Nikon Z7", "المسار": "مشروع نشط", "طاقة WHOOP": "أخضر", "الحالة": "مركون", "الموعد": "بعد 30 يوم تجميد", "رابط / ملاحظة": "خزنة الأفكار — لا يُفتح قبل إغلاق النشط"},
        {"البند": "تطوير فكرة مَقسوم أو منصة لقطة أو Padel 99", "المسار": "مشروع نشط", "طاقة WHOOP": "أخضر", "الحالة": "مركون", "الموعد": "بدون موعد", "رابط / ملاحظة": "خزنة الأفكار المركونة"},
    ])


def build_life_ics(df):
    now = datetime.datetime.now()
    stamp = now.strftime("%Y%m%dT%H%M00")
    today_s = now.strftime("%Y%m%d")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Faris Al-Osaimi//Unified Life Mechanism Design//AR",
        "CALSCALE:GREGORIAN",
    ]

    def add_event(uid, dt_start, dt_end, summary, desc="", rrule=""):
        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{uid}@life-mechanism-design")
        lines.append(f"DTSTAMP:{stamp}")
        lines.append(f"DTSTART:{dt_start}")
        lines.append(f"DTEND:{dt_end}")
        lines.append(f"SUMMARY:{summary}")
        if desc:
            lines.append(f"DESCRIPTION:{desc}")
        if rrule:
            lines.append(f"RRULE:{rrule}")
        for trig, lbl in (("-P1D", "تذكير قبل يوم"), ("-PT1H", "تذكير قبل ساعة")):
            lines.append("BEGIN:VALARM")
            lines.append("ACTION:DISPLAY")
            lines.append(f"DESCRIPTION:{lbl}: {summary}")
            lines.append(f"TRIGGER:{trig}")
            lines.append("END:VALARM")
        lines.append("END:VEVENT")

    # المواعيد الروتينية الأربعة الأساسية
    add_event("whoop-morning", f"{today_s}T071500", f"{today_s}T072500",
              "بداية اليوم — شيك تعافي WHOOP 5.0 وتحديد 3 مهام",
              "أخضر: كامل | أصفر: روتين | أحمر: اليوم المصغّر", "FREQ=DAILY")
    add_event("coord-5pm", f"{today_s}T170000", f"{today_s}T171000",
              "إغلاق التنسيق اليومي (5 دقائق) — عمود بانتظار رد",
              "أرسل تحديثاً استباقياً لأي متأخر قبل أن يسألك أحد", "FREQ=DAILY")
    add_event("sleep-prep", f"{today_s}T223000", f"{today_s}T224500",
              "وضع النوم — إغلاق الشاشات وتفريغ الأفكار في Reminders",
              "التزام بوقت النوم حسب WHOOP", "FREQ=DAILY")
    add_event("weekly-review", f"{today_s}T200000", f"{today_s}T202000",
              "مراجعة الأسبوع (20 دقيقة) — فرز المعلّق وأهم 3 أولويات",
              "تحقق من Notion وتقويم أبل وملخص WHOOP", "FREQ=WEEKLY;BYDAY=TH")

    # أي بنود في الجدول لها تاريخ YYYY-MM-DD
    for idx, row in df.iterrows():
        due_str = str(row.get("الموعد", "")).strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", due_str):
            d_compact = due_str.replace("-", "")
            title = str(row.get("البند", "موعد")).strip()
            note = str(row.get("رابط / ملاحظة", "")).strip()
            add_event(f"db-{idx}-{d_compact}", f"{d_compact}T090000", f"{d_compact}T100000", title, note)

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines).encode("utf-8")


# ───────────────────────── 6) الماكيتات (محاكاة Arduino حية في المتصفح) ─────────────────────────
ARDUINO_SKETCH = """// ماكيت 1: كاشف السخان + سبت المُسلّم  (Tinkercad Circuits - Arduino Uno R3)
// التوصيل: A0=مقاومة متغيرة (تحاكي حساس تيار) | A1=TMP36 | D2=زر (INPUT_PULLUP)
//          D6=LED أخضر | D7=LED أحمر | D8=Piezo
const int PIN_CURRENT = A0;
const int PIN_TEMP    = A1;
const int PIN_BASKET  = 2;
const int LED_GREEN   = 6;
const int LED_RED     = 7;
const int BUZZER      = 8;

const int   THRESH_ADC     = 256;    // ~2.5 امبير من مقياس 10 امبير
const float TEMP_LIMIT_C   = 45.0;
const unsigned long CONFIRM_MS = 3000;  // نافذة التأكيد الزمني (تقلل الإنذارات الكاذبة)

unsigned long overSince = 0;
unsigned long greenUntil = 0;
bool alarmLatched = false;
int handedCount = 0;

void setup() {
  pinMode(LED_GREEN, OUTPUT);
  pinMode(LED_RED, OUTPUT);
  pinMode(BUZZER, OUTPUT);
  pinMode(PIN_BASKET, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  int adc = analogRead(PIN_CURRENT);
  float volts = analogRead(PIN_TEMP) * 5.0 / 1024.0;
  float tempC = (volts - 0.5) * 100.0;
  bool over = (adc > THRESH_ADC) || (tempC > TEMP_LIMIT_C);
  unsigned long now = millis();

  if (over) {
    if (overSince == 0) overSince = now;
    if (!alarmLatched && now - overSince >= CONFIRM_MS) {
      alarmLatched = true;
      Serial.println("ALARM,confirmed");
    }
  } else {
    overSince = 0;
  }

  if (digitalRead(PIN_BASKET) == LOW && alarmLatched) {
    alarmLatched = false;
    overSince = 0;
    handedCount++;
    greenUntil = now + 2000;
    Serial.print("HANDED,");
    Serial.println(handedCount);
    delay(250);                    // تخلص من ارتداد الزر
  }

  digitalWrite(LED_RED, alarmLatched ? HIGH : LOW);
  digitalWrite(LED_GREEN, now < greenUntil ? HIGH : LOW);
  if (alarmLatched) tone(BUZZER, 1800); else noTone(BUZZER);
  delay(20);
}
"""

_MK_CSS = """
*{box-sizing:border-box} body{margin:0;background:#0b1020;color:#e6ebf7;font-family:'Segoe UI',Tahoma,Arial,sans-serif;font-size:13px}
.wrap{padding:6px} .panel{background:#121a30;border:1px solid #243256;border-radius:14px;padding:8px;margin-bottom:8px}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:4px 0}
label{font-size:12px;color:#9db4ff;display:flex;gap:6px;align-items:center}
button{background:#1d2a50;color:#fff;border:1px solid #3a4f8a;border-radius:10px;padding:9px 13px;cursor:pointer;font-weight:700;font-size:13px}
button:active{transform:scale(.96)} button.good{background:#0f766e;border-color:#14b8a6} button.bad{background:#9f1239;border-color:#fb7185}
input[type=range]{width:130px} select{background:#0e1730;color:#fff;border:1px solid #3a4f8a;border-radius:8px;padding:6px}
pre{direction:ltr;text-align:left;background:#080c18;border:1px solid #243256;border-radius:10px;padding:8px;margin:0;height:190px;overflow:auto;font-size:11px;color:#b8f3d8;white-space:pre-wrap}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:8px} .k{display:inline-block;background:#0e1730;border:1px solid #243256;border-radius:10px;padding:5px 10px;margin:2px;text-align:center}
.k b{display:block;font-size:16px;color:#fff} .k span{font-size:11px;color:#8fa0c8} .note{color:#8fa0c8;font-size:11px}
svg{width:100%;height:auto;display:block;direction:ltr} text{font-family:'Segoe UI',Tahoma,Arial,sans-serif}
"""

_MK_CSV_JS = """
function toCSV(rows){return '\\ufeff'+rows.map(r=>r.map(c=>'"'+String(c).replace(/"/g,'""')+'"').join(',')).join('\\n');}
function downloadTrace(name,rows){
  const blob=new Blob([toCSV(rows)],{type:'text/csv;charset=utf-8'});
  const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name;
  document.body.appendChild(a); a.click(); setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove();},500);
}
"""

MOCKUP_A = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>__CSS__</style></head><body><div class="wrap">
<div class="panel">
<svg id="svg" viewBox="0 0 660 335">
  <rect x="8" y="30" width="190" height="280" rx="10" fill="#0c6fb0" stroke="#064a78" stroke-width="3"/>
  <text x="103" y="58" fill="#fff" font-size="16" font-weight="700" text-anchor="middle">ARDUINO UNO</text>
  <text x="103" y="78" fill="#bfe3ff" font-size="11" text-anchor="middle">ATmega328P</text>
  <rect x="70" y="95" width="60" height="34" rx="4" fill="#111"/><text x="100" y="116" fill="#888" font-size="9" text-anchor="middle">CHIP</text>
  <g font-size="11" fill="#fff">
    <circle cx="198" cy="90" r="5" fill="#ffd54a"/><text x="186" y="94" text-anchor="end">A0</text>
    <circle cx="198" cy="125" r="5" fill="#ffd54a"/><text x="186" y="129" text-anchor="end">A1</text>
    <circle cx="198" cy="170" r="5" fill="#ffd54a"/><text x="186" y="174" text-anchor="end">D2</text>
    <circle cx="198" cy="215" r="5" fill="#ffd54a"/><text x="186" y="219" text-anchor="end">D6</text>
    <circle cx="198" cy="250" r="5" fill="#ffd54a"/><text x="186" y="254" text-anchor="end">D7</text>
    <circle cx="198" cy="285" r="5" fill="#ffd54a"/><text x="186" y="289" text-anchor="end">D8</text>
  </g>
  <rect x="250" y="20" width="400" height="300" rx="10" fill="#e9e9e4" stroke="#c9c9c0"/>
  <g stroke-width="3" fill="none">
    <path id="w0" d="M203 90 H300" stroke="#f59e0b"/><path id="w1" d="M203 125 H300" stroke="#22c55e"/>
    <path id="w2" d="M203 170 H300" stroke="#3b82f6"/><path id="w3" d="M203 215 H300" stroke="#16a34a"/>
    <path id="w4" d="M203 250 H300" stroke="#dc2626"/><path id="w5" d="M203 285 H300" stroke="#a855f7"/>
  </g>
  <circle cx="330" cy="90" r="22" fill="#333"/><line id="knob" x1="330" y1="90" x2="330" y2="72" stroke="#ffd54a" stroke-width="4" stroke-linecap="round"/>
  <text x="372" y="86" fill="#111" font-size="12" font-weight="700">حساس التيار</text><text id="adcTxt" x="372" y="104" fill="#444" font-size="11">A0 = 0</text>
  <path d="M312 140 h36 v-8 a18 18 0 0 0 -36 0z" fill="#222" transform="translate(0,2)"/>
  <text x="372" y="124" fill="#111" font-size="12" font-weight="700">حرارة TMP36</text><text id="tempTxt" x="372" y="141" fill="#444" font-size="11">26 C</text>
  <rect x="312" y="155" width="36" height="30" rx="5" fill="#444"/><circle id="btnCap" cx="330" cy="170" r="9" fill="#999"/>
  <text x="372" y="168" fill="#111" font-size="12" font-weight="700">زر تسليم السبت</text><text x="372" y="184" fill="#444" font-size="11">D2 (INPUT_PULLUP)</text>
  <circle id="ledG" cx="330" cy="215" r="13" fill="#14532d" stroke="#052e16" stroke-width="2"/>
  <text x="372" y="219" fill="#111" font-size="12" font-weight="700">LED أخضر: تم التسليم</text>
  <circle id="ledR" cx="330" cy="250" r="13" fill="#450a0a" stroke="#220505" stroke-width="2"/>
  <text x="372" y="254" fill="#111" font-size="12" font-weight="700">LED أحمر: إنذار مؤكَّد</text>
  <circle cx="330" cy="285" r="14" fill="#222"/><circle cx="330" cy="285" r="4" fill="#666"/>
  <g id="waves" stroke="#ef4444" stroke-width="3" fill="none" opacity="0"><path d="M352 275 q8 10 0 20"/><path d="M360 270 q13 15 0 30"/></g>
  <text x="372" y="289" fill="#111" font-size="12" font-weight="700">جرس Piezo</text>
  <rect x="520" y="30" width="122" height="70" rx="10" fill="#fff" stroke="#bbb"/>
  <text x="581" y="58" font-size="26" text-anchor="middle" id="devIcon">💻</text>
  <text id="devName" x="581" y="85" fill="#111" font-size="12" font-weight="700" text-anchor="middle">لابتوب</text>
  <rect x="520" y="200" width="122" height="100" rx="10" fill="#fff" stroke="#bbb"/>
  <text x="581" y="240" font-size="34" text-anchor="middle">🧺</text>
  <text x="581" y="265" fill="#111" font-size="12" font-weight="700" text-anchor="middle">سبت المُسلّم</text>
  <text id="handedTxt" x="581" y="286" fill="#0f766e" font-size="13" font-weight="700" text-anchor="middle">0 مسلَّم</text>
  <rect x="270" y="298" width="360" height="12" rx="6" fill="#cfcfc8"/><rect id="bar" x="270" y="298" width="0" height="12" rx="6" fill="#f59e0b"/>
  <text x="450" y="324" fill="#555" font-size="10" text-anchor="middle">مؤقّت التأكيد الزمني</text>
</svg>
<div class="row">
  <label>الجهاز الموصول <select id="sel">
    <option value="phone">شاحن جوال (مسموح)</option><option value="laptop" selected>لابتوب (مسموح)</option>
    <option value="fan">مروحة (مسموح)</option><option value="fridge">ثلاجة صغيرة (مسموح)</option>
    <option value="heater">سخان طبخ 4.5A (ممنوع)</option><option value="hotplate">سخان كهربائي 7A (ممنوع)</option>
    <option value="none">لا شيء</option></select></label>
  <label>عتبة التيار <input id="thr" type="range" min="1" max="8" step="0.1" value="2.5"><b id="thrV">2.5A</b></label>
  <label>نافذة التأكيد <input id="conf" type="range" min="0" max="6" step="0.5" value="3"><b id="confV">3s</b></label>
</div>
<div class="row">
  <button id="spike">⚡ نبضة عابرة 1 ثانية (تشغيل مروحة/شاحن)</button>
  <button id="basket" class="good">🧺 سلّمتُ السخان للسبت</button>
  <button id="clear">🧹 تصفير العدّادات</button>
  <button id="csv">⬇️ تنزيل الأثر CSV</button>
</div>
<div>
  <span class="k"><b id="kTP">0</b><span>إنذارات صحيحة</span></span>
  <span class="k"><b id="kFP">0</b><span>إنذارات كاذبة</span></span>
  <span class="k"><b id="kPR">—</b><span>الدقة (Precision)</span></span>
  <span class="k"><b id="kH">0</b><span>تسليم طوعي</span></span>
</div>
<div class="note">🔒 يعمل بالكامل داخل المتصفح: لا إرسال ولا تخزين سحابي. الأثر (Trace) في الذاكرة فقط ويُنزَّل محلياً عند طلبك.</div>
</div>
<div class="grid2"><div><div class="note">Serial Monitor (الأثر الحي)</div><pre id="serial"></pre></div>
<div><div class="note">الكود يتحدّث بقيمك الحالية</div><pre id="code"></pre></div></div>
</div>
<script>
__CSV__
const $=id=>document.getElementById(id), FULL=10;
const P={phone:{n:"شاحن جوال",a:.1,bad:false,i:"🔌"},laptop:{n:"لابتوب",a:.4,bad:false,i:"💻"},fan:{n:"مروحة",a:.5,bad:false,i:"🌀"},
 fridge:{n:"ثلاجة صغيرة",a:1,bad:false,i:"🧊"},heater:{n:"سخان طبخ",a:4.5,bad:true,i:"🔥"},hotplate:{n:"سخان كهربائي",a:7,bad:true,i:"♨️"},none:{n:"لا شيء",a:0,bad:false,i:"—"}};
const S={key:"laptop",temp:26,since:null,alarm:false,greenUntil:0,TP:0,FP:0,handed:0,spikeUntil:0,log:[],t0:Date.now(),lastStat:0};
function log(ev,d){const t=((Date.now()-S.t0)/1000).toFixed(1);S.log.push([t,ev,d]);if(S.log.length>2000)S.log.shift();
  $("serial").textContent=S.log.slice(-14).map(r=>r[0].padStart(6)+"s  "+r[1]+"  "+r[2]).join("\\n");$("serial").scrollTop=1e9;}
function setDevice(k){S.key=k;$("sel").value=k;$("devIcon").textContent=P[k].i;$("devName").textContent=P[k].n+(P[k].bad?" ⚠":"");log("LOAD",P[k].n+" "+P[k].a+"A");}
$("sel").onchange=e=>setDevice(e.target.value);
$("spike").onclick=()=>{S.spikeUntil=Date.now()+1000;log("SPIKE","6A / 1s");};
$("basket").onclick=()=>{ if(S.alarm){S.alarm=false;S.since=null;S.handed++;S.greenUntil=Date.now()+2000;setDevice("none");log("HANDED",S.handed);}
  else log("BTN","pressed (no alarm)"); $("btnCap").setAttribute("fill","#e11d48");setTimeout(()=>$("btnCap").setAttribute("fill","#999"),200);};
$("clear").onclick=()=>{S.TP=S.FP=S.handed=0;S.log=[];S.alarm=false;S.since=null;$("serial").textContent="";};
$("csv").onclick=()=>downloadTrace("heater_detector_trace.csv",[["t_seconds","event","detail"]].concat(S.log));
function render(adc,thrAdc,confMs,now){
  $("thrV").textContent=(+$("thr").value).toFixed(1)+"A";$("confV").textContent=$("conf").value+"s";
  $("adcTxt").textContent="A0 = "+adc;$("tempTxt").textContent=S.temp.toFixed(1)+" C";
  $("knob").setAttribute("transform","rotate("+(adc/1023*270-135)+" 330 90)");
  $("ledR").setAttribute("fill",S.alarm?"#ff2d2d":"#450a0a");$("ledR").setAttribute("style",S.alarm?"filter:drop-shadow(0 0 8px #ff2d2d)":"");
  const g=now<S.greenUntil;$("ledG").setAttribute("fill",g?"#22ff6a":"#14532d");$("ledG").setAttribute("style",g?"filter:drop-shadow(0 0 8px #22ff6a)":"");
  $("waves").setAttribute("opacity",S.alarm&&Math.floor(now/250)%2?1:0);
  const prog=S.since&&!S.alarm&&confMs>0?Math.min(1,(now-S.since)/confMs):(S.alarm?1:0);$("bar").setAttribute("width",360*prog);
  $("w0").setAttribute("stroke",adc>thrAdc?"#ef4444":"#f59e0b");
  $("handedTxt").textContent=S.handed+" مسلَّم";$("kTP").textContent=S.TP;$("kFP").textContent=S.FP;$("kH").textContent=S.handed;
  $("kPR").textContent=(S.TP+S.FP)?Math.round(S.TP/(S.TP+S.FP)*100)+"%":"—";
  $("code").textContent="const int   THRESH_ADC   = "+thrAdc+";   // ~"+(+$("thr").value).toFixed(1)+" A\\nconst float TEMP_LIMIT_C = 45.0;\\nconst unsigned long CONFIRM_MS = "+confMs+";\\n\\n// مباشر الآن:\\n// adc="+adc+"  temp="+S.temp.toFixed(1)+"C\\n// over="+(adc>thrAdc||S.temp>45)+"  alarmLatched="+S.alarm+"\\n// handedCount="+S.handed;
}
function tick(){
  const now=Date.now(),spike=now<S.spikeUntil,base=P[S.key].a;
  const amps=(spike?6:base)+(Math.random()-.5)*.1;
  const adc=Math.max(0,Math.min(1023,Math.round(amps/FULL*1023)));
  S.temp+=((26+(base>2.5?22:base*2))-S.temp)*.01;
  const thrAdc=Math.round(+$("thr").value/FULL*1023),confMs=Math.round(+$("conf").value*1000);
  const over=adc>thrAdc||S.temp>45;
  if(over){ if(S.since===null)S.since=now;
    if(!S.alarm&&now-S.since>=confMs){S.alarm=true;if(P[S.key].bad){S.TP++;log("ALARM","TRUE  "+P[S.key].n);}else{S.FP++;log("ALARM","FALSE "+P[S.key].n);}} }
  else S.since=null;
  if(now-S.lastStat>1000){S.lastStat=now;log("STAT","A0="+adc+" T="+S.temp.toFixed(1)+" over="+(over?1:0));}
  render(adc,thrAdc,confMs,now);
}
setDevice("laptop");setInterval(tick,50);
</script></body></html>"""

MOCKUP_B = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>__CSS__
.lcd{fill:#9bd16b;stroke:#2f4a1b;stroke-width:3} .lcdt{font-family:'Courier New',monospace;font-size:20px;font-weight:700;fill:#1c2b0f}
table{width:100%;border-collapse:collapse;font-size:11px} td,th{padding:3px 4px;border-bottom:1px solid #243256;text-align:center}
</style></head><body><div class="wrap">
<div class="panel">
<svg viewBox="0 0 660 250">
  <rect x="8" y="10" width="170" height="230" rx="10" fill="#0c6fb0" stroke="#064a78" stroke-width="3"/>
  <text x="93" y="40" fill="#fff" font-size="15" font-weight="700" text-anchor="middle">ARDUINO UNO</text>
  <text x="93" y="60" fill="#bfe3ff" font-size="11" text-anchor="middle">كشك لقطة LAQTA</text>
  <path d="M178 80 H260" stroke="#3b82f6" stroke-width="3" fill="none"/><path d="M178 130 H260" stroke="#16a34a" stroke-width="3" fill="none"/>
  <path d="M178 170 H260" stroke="#dc2626" stroke-width="3" fill="none"/><path d="M178 210 H260" stroke="#a855f7" stroke-width="3" fill="none"/>
  <rect x="215" y="12" width="430" height="228" rx="10" fill="#e9e9e4"/>
  <rect x="250" y="25" width="300" height="80" rx="8" class="lcd"/>
  <text id="l1" x="266" y="58" class="lcdt">PRICE 75 SAR</text><text id="l2" x="266" y="88" class="lcdt">NEXT -1 IN 15s</text>
  <rect x="250" y="120" width="40" height="30" rx="5" fill="#444"/><circle id="cap" cx="270" cy="135" r="10" fill="#999"/>
  <text x="300" y="140" fill="#111" font-size="12" font-weight="700">زر «اثبت السعر» D2</text>
  <circle id="gl" cx="270" cy="170" r="12" fill="#14532d"/><text x="292" y="174" fill="#111" font-size="12" font-weight="700">أخضر: متاح</text>
  <circle id="rl" cx="270" cy="205" r="12" fill="#450a0a"/><text x="292" y="209" fill="#111" font-size="12" font-weight="700">أحمر: نفد</text>
  <text x="520" y="190" font-size="40" text-anchor="middle">🛍️</text><text id="stk" x="520" y="222" fill="#111" font-size="13" font-weight="700" text-anchor="middle">5/5</text>
</svg>
<div class="row">
  <label>سعر البداية <input id="start" type="range" min="50" max="120" value="75"><b id="startV">75</b></label>
  <label>الأرضية <input id="floor" type="range" min="20" max="70" value="45"><b id="floorV">45</b></label>
  <label>خطوة كل (ث) <input id="step" type="range" min="3" max="30" value="15"><b id="stepV">15</b></label>
  <label>سرعة الزمن ×<input id="speed" type="range" min="1" max="60" value="8"><b id="speedV">8</b></label>
</div>
<div class="row">
  <label>مشترون افتراضيون n <input id="n" type="range" min="2" max="12" value="6"><b id="nV">6</b></label>
  <label>تظليل α <input id="alpha" type="range" min="0.5" max="1" step="0.01" value="0.83"><b id="alphaV">0.83</b></label>
  <label>المخزون <input id="stock" type="range" min="1" max="8" value="5"><b id="stockV">5</b></label>
  <label>تكلفة الوحدة <input id="cost" type="range" min="10" max="60" value="30"><b id="costV">30</b></label>
</div>
<div class="row">
  <button id="claim" class="good">⚡ اثبت السعر واحجز (أنت ضد المشترين)</button>
  <button id="newr">🔄 جولة جديدة</button><button id="csv">⬇️ تنزيل الأثر CSV</button>
</div>
<div>
  <span class="k"><b id="kRound">1</b><span>الجولة</span></span><span class="k"><b id="kSold">0</b><span>وحدات مباعة (كلياً)</span></span>
  <span class="k"><b id="kRev">0</b><span>الإيراد</span></span><span class="k"><b id="kProf">0</b><span>الربح</span></span>
  <span class="k"><b id="kAvg">—</b><span>متوسط سعر البيع</span></span>
  <span class="k"><b id="kStar">0.83</b><span>α* النظري (n−1)/n</span></span>
</div>
<div class="note">🔒 كل شيء داخل المتصفح بلا خادم ولا تخزين. المشترون الافتراضيون يضغطون عند b = L + α(v−L) (نفس نموذج مختبر المزاد).</div>
</div>
<div class="grid2"><div><div class="note">المشترون (قيمتهم ومتى يضغطون)</div><div style="height:190px;overflow:auto"><table id="bots"></table></div></div>
<div><div class="note">Serial Monitor (الأثر الحي)</div><pre id="serial"></pre></div></div>
</div>
<script>
__CSV__
const $=id=>document.getElementById(id);
const B={t0:Date.now(),round:1,sold:0,roundSold:0,rev:0,prof:0,bots:[],log:[],endAt:0,over:false};
const v=id=>+$(id).value;
function log(ev,d){const t=((Date.now()-B.t0)/1000).toFixed(1);B.log.push([t,ev,d]);if(B.log.length>3000)B.log.shift();
  $("serial").textContent=B.log.slice(-14).map(r=>r[0].padStart(6)+"s  "+r[1]+"  "+r[2]).join("\\n");$("serial").scrollTop=1e9;}
function newRound(){B.t0r=Date.now();B.roundSold=0;B.over=false;B.endAt=0;const n=v("n"),L=35,H=85;
  B.bots=[];for(let i=0;i<n;i++){const val=L+(H-L)*Math.random();B.bots.push({id:i+1,val,bid:L+v("alpha")*(val-L),done:false,paid:null});}
  B.bots.sort((a,b)=>b.bid-a.bid);log("ROUND",B.round+" n="+n+" stock="+v("stock"));}
function price(){const el=(Date.now()-B.t0r)/1000*v("speed");return Math.max(v("floor"),v("start")-Math.floor(el/v("step")));}
function sell(who,p){B.sold++;B.roundSold++;B.rev+=p;B.prof+=p-v("cost");log("SOLD",who+" @ "+p);}
$("claim").onclick=()=>{ if(B.over||B.roundSold>=v("stock")){log("BTN","sold out");return;} sell("YOU",price());$("cap").setAttribute("fill","#e11d48");setTimeout(()=>$("cap").setAttribute("fill","#999"),200);};
$("newr").onclick=()=>{B.round++;newRound();};
$("csv").onclick=()=>downloadTrace("laqta_kiosk_trace.csv",[["t_seconds","event","detail"]].concat(B.log));
["start","floor","step","speed","n","alpha","stock","cost"].forEach(id=>$(id).oninput=()=>{$(id+"V").textContent=$(id).value;$("kStar").textContent=((v("n")-1)/v("n")).toFixed(2);if(id==="n"||id==="alpha"){B.round++;newRound();}});
function tick(){
  const p=price(),stock=v("stock"),now=Date.now();
  if(!B.over){
    for(const b of B.bots){ if(!b.done&&B.roundSold<stock&&b.bid>=p&&b.bid>=v("floor")){b.done=true;b.paid=p;sell("BOT"+b.id,p);} }
    const el=(now-B.t0r)/1000*v("speed"),maxT=(v("start")-v("floor")+2)*v("step");
    if(B.roundSold>=stock||el>maxT){B.over=true;B.endAt=now;log("END",B.roundSold>=stock?"sold out":"time up @"+p);}
  } else if(now-B.endAt>2500){B.round++;newRound();}
  const left=stock-B.roundSold,el=(now-B.t0r)/1000*v("speed"),nextIn=Math.max(0,Math.ceil(v("step")-(el%v("step"))));
  $("l1").textContent=B.over&&left<=0?"SOLD OUT":"PRICE "+p+" SAR";
  $("l2").textContent=B.over?(left<=0?"ROUND "+B.round+" DONE":"NO BUYER @ "+p):(p<=v("floor")?"FLOOR REACHED":"NEXT -1 IN "+nextIn+"s");
  $("gl").setAttribute("fill",!B.over&&left>0?"#22ff6a":"#14532d");$("rl").setAttribute("fill",left<=0?"#ff2d2d":"#450a0a");
  $("stk").textContent=Math.max(0,left)+"/"+stock;
  $("kRound").textContent=B.round;$("kSold").textContent=B.sold;$("kRev").textContent=B.rev;$("kProf").textContent=B.prof;
  $("kAvg").textContent=B.sold?(B.rev/B.sold).toFixed(1):"—";
  $("bots").innerHTML="<tr><th>#</th><th>قيمته v</th><th>يضغط عند b</th><th>الحالة</th></tr>"+B.bots.map(b=>"<tr><td>"+b.id+"</td><td>"+b.val.toFixed(1)+"</td><td>"+b.bid.toFixed(1)+"</td><td>"+(b.done?"اشترى @"+b.paid:(b.bid<v("floor")?"أقل من الأرضية":"ينتظر"))+"</td></tr>").join("");
}
newRound();setInterval(tick,100);
</script></body></html>"""


def mockup_html(tpl):
    return tpl.replace("__CSS__", _MK_CSS).replace("__CSV__", _MK_CSV_JS)


# ═════════════════════════ الوضع الجديد: الحياة الموحّدة (تصميم آليات الذات) ═════════════════════════
def render_life_mode():
    if "life_db" not in st.session_state:
        st.session_state["life_db"] = default_life_db()

    st.subheader("🧭 وضع الحياة الموحّدة — تطبيق نظرية الألعاب على يومك")
    st.markdown(
        "بدل فصل **الدراسة، السكن، المشاريع، الطلعات، النوم، والمقابلات** في تطبيقات متباعدة، "
        "يطبق هذا الوضع نفس معادلات مشروع التخرج لتنظيم **الجانبين داخلك (المبدع والمنظّم)** في دورة واحدة."
    )

    lt = st.tabs([
        "⚡ ① طاقة اليوم واليوم المصغّر",
        "🧠 ② خزنة الأفكار وفلتر الضجيج",
        "🔁 ③ استمرارية 30 يوماً",
        "⚖️ ④ توزيع المساء (شابلي)",
        "🔗 ⑤ الجدول الموحّد والتصدير",
    ])

    # ───────── ① طاقة اليوم (WHOOP × لعبة التفتيش × اليوم المصغّر) ─────────
    with lt[0]:
        st.markdown("#### نمذجة الصراع اليومي: الذات الحالية (راحة/تشتت) × الذات المستقبلية (التزام/استمرارية)")
        whoop = st.radio(
            "لون تعافي WHOOP 5.0 اليوم:",
            ["أخضر (طاقة عالية)", "أصفر (طاقة متوسطة)", "أحمر (طاقة منخفضة — اليوم المصغّر)"],
            horizontal=True,
            key="life_whoop",
        )
        if whoop.startswith("أخضر"):
            presets = dict(b=5.0, F=18.0, p=0.75, c=1.5, D=30.0, h=11.0, g=2.5, m=0.4, h2=3.5, hrs=4.5)
            plan_txt = (
                "1. **سكن جامعة 3:** دوام كامل + إغلاق 5:00 م (5 د) وتحديث استباقي.\n"
                "2. **دراسة / مشروع نشط:** جلسة مركّزة 60–90 دقيقة (مسار واحد فقط).\n"
                "3. **نفسك:** تمرين **Fast Fitness** أو ليلة بادل، والتزام بوقت النوم."
            )
            tag = "l_green"
        elif whoop.startswith("أصفر"):
            presets = dict(b=7.5, F=18.0, p=0.65, c=2.5, D=30.0, h=13.0, g=3.5, m=0.5, h2=4.0, hrs=3.25)
            plan_txt = (
                "1. **سكن جامعة 3:** الأساسيات + إغلاق 5:00 م ورسائل المتابعة.\n"
                "2. **دراسة:** 30 دقيقة مراجعة خفيفة بدون بدء مشاريع جديدة.\n"
                "3. **نفسك:** مشي 20–30 دقيقة + نوم منتظم."
            )
            tag = "l_yellow"
        else:
            presets = dict(b=11.0, F=16.0, p=0.55, c=4.0, D=30.0, h=16.0, g=5.0, m=0.5, h2=4.0, hrs=2.0)
            plan_txt = (
                "1. **سكن جامعة 3:** رسالة تحديث استباقية واحدة مهمة + الطارئ فقط.\n"
                "2. **دراسة (اليوم المصغّر):** 10 دقائق فقط لحفظ السلسلة.\n"
                "3. **نفسك:** مشي 15 دقيقة وتأجيل الطلعات الثقيلة + نوم مبكر."
            )
            tag = "l_red"

        card("خطة «الثلاثة فقط» المقترحة لطاقة اليوم", plan_txt.replace("\n", "<br>"))

        with st.expander("عدّل معاملات لعبة الذات (اختياري)"):
            c1, c2, c3 = st.columns(3)
            b = c1.slider("إغراء التأجيل/التشتت (b)", 1.0, 20.0, presets["b"], 0.5, key=f"lb_{tag}")
            F = c2.slider("تكلفة الشعور بالذنب/الانتقاد (F)", 5.0, 40.0, presets["F"], 1.0, key=f"lF_{tag}")
            p = c3.slider("احتمال رصد الانحراف (p)", 0.2, 1.0, presets["p"], 0.05, key=f"lp_{tag}")
            c1, c2, c3 = st.columns(3)
            cc = c1.slider("جهد مراقبة النفس (c)", 0.2, 10.0, presets["c"], 0.1, key=f"lc_{tag}")
            D = c2.slider("ضرر تراجع السمعة/الاستمرارية (D)", 10.0, 60.0, presets["D"], 1.0, key=f"lD_{tag}")
            h = c3.slider("احتكاك وجلد الذات بدون اليوم المصغّر (h)", 0.0, 35.0, presets["h"], 0.5, key=f"lh_{tag}")
            c1, c2, c3 = st.columns(3)
            g = c1.slider("ارتياح اليوم المصغّر (g)", 0.5, 10.0, presets["g"], 0.5, key=f"lg_{tag}")
            m_ = c2.slider("كلفة ترتيب اليوم المصغّر (m)", 0.1, 3.0, presets["m"], 0.1, key=f"lm_{tag}")
            h2 = c3.slider("احتكاك أقل مع اليوم المصغّر (h')", 0.0, 25.0, presets["h2"], 0.5, key=f"lh2_{tag}")

        A1, B1 = inspection_game(b, F, p, cc, D, h, with_basket=False)
        A2, B2 = inspection_game(b, F, p, cc, D, h2, with_basket=True, g=g, m=m_)
        e1, e2 = nash_equilibria(A1, B1), nash_equilibria(A2, B2)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### بدون «اليوم المصغّر» (الكل أو لا شيء)")
            if e1:
                X, Y, ua, ub = e1[0]
                st.dataframe(pd.DataFrame([{"تأجيل/تسويف": f"{X[0]:.1%}", "التزام كامل": f"{X[1]:.1%}",
                                            "مراقبة مشددة": f"{Y[0]:.1%}", "تجاهل": f"{Y[1]:.1%}"}]),
                             hide_index=True, use_container_width=True)
                kpis([("احتمال التسويف", f"{X[0]:.1%}"), ("منفعة الذات المنظِّمة", f"{ub:.2f}")])
            else:
                warn("لا توازن واضح بهذه القيم.")
        with col2:
            st.markdown("##### مع «اليوم المصغّر» (بديل كريم مثل سبت المُسلّم)")
            if e2:
                X, Y, ua, ub = e2[0]
                st.dataframe(pd.DataFrame([{"تأجيل/تسويف": f"{X[0]:.1%}", "اليوم المصغّر": f"{X[1]:.1%}",
                                            "التزام كامل": f"{X[2]:.1%}", "مراقبة مشددة": f"{Y[0]:.1%}"}]),
                             hide_index=True, use_container_width=True)
                kpis([("احتمال التسويف", f"{X[0]:.1%}"), ("منفعة الذات المنظِّمة", f"{ub:.2f}")])
            else:
                warn("لا توازن واضح بهذه القيم.")

        if D <= h or D <= h2:
            warn("قيمة D ≤ h تعني أن الاحتكاك وجلد الذات صارا أثقل من فائدة الالتزام؛ خفّض h باستخدام اليوم المصغّر.")
        else:
            q_no = cc / (p * (D - h))
            q_mvd = cc / (p * (D - h2))
            if q_mvd < q_no:
                key(f"اليوم المصغّر (النسخة الشخصية من <b>سبت المُسلّم</b>) يخفض احتمال التسويف التوازني تقريباً من <b>{min(q_no,1):.1%}</b> إلى <b>{min(q_mvd,1):.1%}</b> لأنه يخفض احتكاك البدء.")

    # ───────── ② خزنة الأفكار وفلتر الضجيج (مثل نافذة التأكيد الزمني CONFIRM_MS) ─────────
    with lt[1]:
        st.markdown("#### فلتر الأفكار والطلبات الجديدة (نفس مبدأ نافذة التأكيد في كاشف السخان)")
        st.write("الأفكار الحماسية العابرة تشبه **النبضة الكهربائية العابرة (1 ثانية)**: لو نفّذت كل فكرة لحظة ظهورها تكسر استمراريتك. الحل: ضعها في **خزنة الأفكار** وانتظر نافذة تهدئة قبل تحويلها لمشروع نشط.")

        c1, c2 = st.columns(2)
        ithr = c1.slider("عتبة القيمة المطلوبة لفتح مشروع جديد (من 10)", 3.0, 9.0, 6.0, 0.2, key="life_ithr")
        icool = c2.slider("نافذة التهدئة داخل «خزنة الأفكار» (أيام)", 0, 14, 3, 1, key="life_icool")
        pk, fp = idea_filter_pf(ithr, icool)
        fp0 = idea_filter_pf(ithr, 0)[1]

        kpis([
            ("التقاط الأفكار الحقيقية (p)", f"{pk:.1%}"),
            ("تسرّب المشتّتات بلا تهدئة", f"{fp0:.1%}"),
            (f"تسرّب المشتّتات مع ({icool} يوم)", f"{fp:.1%}"),
        ])
        days_grid = np.arange(0, 15)
        st.line_chart(pd.DataFrame({
            "أفكار حقيقية تمر": [idea_filter_pf(ithr, d)[0] for d in days_grid],
            "مشتّتات عابرة تخدعك": [idea_filter_pf(ithr, d)[1] for d in days_grid],
        }, index=days_grid))
        st.caption("المحور الأفقي = أيام الانتظار في خزنة الأفكار قبل التنفيذ.")

        st.markdown("##### التقاط سريع داخل الخزنة (بدون تخريب جدول اليوم)")
        ic1, ic2, ic3 = st.columns([3, 2, 1])
        new_idea = ic1.text_input("فكرة جديدة / مشروع / أداة:", placeholder="مثال: إضافة تنبيه جديد لتطبيق السكن...", key="life_new_idea")
        idea_track = ic2.selectbox("المسار:", ["مشروع نشط", "سكن جامعة 3", "دراسة", "مقابلة / حدث", "طلعات / بادل"], key="life_idea_track")
        if ic3.button("➕ اركنها", key="life_idea_btn", use_container_width=True):
            if new_idea.strip():
                new_row = pd.DataFrame([{
                    "البند": new_idea.strip(),
                    "المسار": idea_track,
                    "طاقة WHOOP": "أخضر",
                    "الحالة": "مركون",
                    "الموعد": "بعد التهدئة",
                    "رابط / ملاحظة": f"أُضيفت في {datetime.date.today().isoformat()} (تهدئة {icool} أيام)",
                }])
                st.session_state["life_db"] = pd.concat([st.session_state["life_db"], new_row], ignore_index=True)
                st.success("حُفظت الفكرة في «خزنة الأفكار» (الحالة: مركون) بدون كسر جدول اليوم.")
            else:
                st.warning("اكتب الفكرة أولاً.")

        key("الالتزام المصداقي (Commitment Device): خلال تحدي **تجميد الأدوات 30 يوماً**، كل فكرة تطبيق أو قالب جديد تذهب إلى `مركون` فقط حتى يُغلق المشروع النشط الحالي.")

    # ───────── ③ استمرارية 30 يوماً (مبرهنة الشعب + التسامح في بيئة الضجيج) ─────────
    with lt[2]:
        st.markdown("#### لماذا لا يجب أن يصفّرك يوم واحد سيئ؟ (التسامح + مبرهنة الشعب)")
        c1, c2 = st.columns(2)
        noise_p = c1.slider("احتمال يوم مضطرب (تعب / طلعة متأخرة / طارئ سكن)", 0.0, 0.45, 0.18, 0.02, key="life_noise")
        delta_l = c2.slider("وزن المستقبل δ (كم تهتم بنسختك بعد شهر؟)", 0.1, 0.98, 0.72, 0.02, key="life_delta")

        s_curve, m_curve, s_long, m_long, s_tot, m_tot = life_continuity_sim(30, noise_p, 200, 17)
        st.line_chart(pd.DataFrame({
            "النظام الصارم (Grim — انقطاع بعد أول زلّة)": s_curve * 100,
            "المتسامح + اليوم المصغّر (Forgiving + MVD)": m_curve * 100,
        }, index=np.arange(1, 31)))
        kpis([
            ("متوسط أطول سلسلة (صارم)", f"{s_long:.1f} يوم"),
            ("متوسط أطول سلسلة (متسامح)", f"{m_long:.1f} يوم"),
            ("إجمالي أيام الإنجاز / 30 (صارم)", f"{s_tot:.1f}"),
            ("إجمالي أيام الإنجاز / 30 (متسامح)", f"{m_tot:.1f}"),
        ])

        st.markdown("##### فحص مبرهنة الشعب لسلاسل العادات اليومية")
        c1, c2 = st.columns(2)
        s_day = c1.slider("القيمة اليومية للسلسلة والسمعة (s)", 0.5, 5.0, 1.5, 0.1, key="life_s_val")
        b_temp = c2.slider("إغراء كسر الروتين اليوم (b)", 0.5, 20.0, 3.5, 0.5, key="life_b_val")
        max_allow = s_day * delta_l / (1 - delta_l)
        kpis([("الحد الأقصى المحتمل للإغراء", f"{max_allow:.1f}"), ("الإغراء الفعلي b", f"{b_temp:.1f}")])
        if b_temp <= max_allow:
            key("السلسلة قوية بما يكفي لصدّ التشتت اليومي. قاعدة التنفيذ: **لا تترك يومين متتاليين يفوتان أبداً**.")
        else:
            warn("الإغراء أعلى من القيمة المتصوَّرة للسلسلة: صغّر المهمة باليوم المصغّر أو ذكّر نفسك بأثر الشهر القادم (رفع δ).")

    # ───────── ④ توزيع وقت المساء والطاقة (قيمة شابلي + شلال الأولويات) ─────────
    with lt[3]:
        st.markdown("#### شلال توزيع المساء (5:30 م – 10:30 م) بأسلوب الشراكة وشابلي")
        st.write("بنفس منطق **شلال التصفية (Waterfall)** في مشروع التخرج: نخصم الثوابت أولاً (إغلاق التنسيق اليومي + تجهيز النوم)، ثم نوزّع الساعات الصافية الباقية بين أركان حياتك الأربعة.")

        c1, c2, c3 = st.columns(3)
        ev_total = c1.slider("إجمالي ساعات المساء المتاحة (حسب WHOOP)", 1.5, 6.0, presets["hrs"], 0.25, key=f"ev_tot_{tag}")
        ov_coord = c2.number_input("خصم ثابت: إغلاق 5:00 م والوصول (ساعة)", 0.0, 1.5, 0.5, 0.1, key="life_ov_coord")
        ov_sleep = c3.number_input("خصم ثابت: تجهيز النوم بلا شاشات (ساعة)", 0.0, 1.5, 0.5, 0.1, key="life_ov_sleep")

        net_hrs = max(0.0, ev_total - ov_coord - ov_sleep)
        pillars = ["الدراسة (KFU)", "المشروع النشط الواحد", "الصحة والحركة", "الطلعات / البادل / الراحة"]
        with st.expander("اضبط الحد الأدنى ووزن كل ركن (القيمة التفاوضية v والوزن w)"):
            col_v = st.columns(4)
            v_vals = [
                col_v[0].number_input("أدنى: دراسة (س)", 0.0, 2.0, 0.25, 0.1, key="lv_study"),
                col_v[1].number_input("أدنى: مشروع (س)", 0.0, 2.0, 0.25, 0.1, key="lv_proj"),
                col_v[2].number_input("أدنى: صحة (س)", 0.0, 2.0, 0.25, 0.1, key="lv_health"),
                col_v[3].number_input("أدنى: طلعات/راحة (س)", 0.0, 2.0, 0.25, 0.1, key="lv_social"),
            ]
            col_w = st.columns(4)
            w_vals = [
                col_w[0].slider("وزن: دراسة", 0, 10, 4, key="lw_study"),
                col_w[1].slider("وزن: مشروع", 0, 10, 3, key="lw_proj"),
                col_w[2].slider("وزن: صحة", 0, 10, 2, key="lw_health"),
                col_w[3].slider("وزن: طلعات/راحة", 0, 10, 2, key="lw_social"),
            ]

        mins = np.array(v_vals, float)
        weights = np.array(w_vals, float)
        weights = np.ones(4) / 4.0 if weights.sum() == 0 else weights / weights.sum()
        if mins.sum() <= net_hrs:
            surplus = net_hrs - mins.sum()
            alloc = mins + weights * surplus
        else:
            warn("ساعات المساء المتاحة أقل من مجموع الحدود الدنيا — جرى تقليصها نسبياً لتناسب طاقة اليوم.")
            alloc = mins * (net_hrs / max(mins.sum(), 1e-9))

        alloc_df = pd.DataFrame({
            "الركن": pillars,
            "الحد الأدنى (د)": np.round(mins * 60).astype(int),
            "المخصص اليوم (ساعة)": np.round(alloc, 2),
            "المخصص اليوم (دقيقة)": np.round(alloc * 60).astype(int),
        })
        kpis([("إجمالي المساء", f"{ev_total:.2f} س"), ("الثوابت المخصومة", f"{ov_coord + ov_sleep:.2f} س"),
              ("الصافي للتوزيع", f"{net_hrs:.2f} س")])
        st.dataframe(alloc_df, hide_index=True, use_container_width=True)
        st.bar_chart(alloc_df.set_index("الركن")["المخصص اليوم (دقيقة)"])
        key("في الأيام المزدحمة (مثل ليلة بادل)، ارفع وزن «الطلعات/الراحة» وحافظ على الحد الأدنى فقط للدراسة والمشروع — الاستمتاع المجدوَل يحمي الاستمرارية.")

    # ───────── ⑤ الجدول الموحّد + التصدير (Notion CSV + Apple Calendar .ics + WhatsApp) ─────────
    with lt[4]:
        st.markdown("#### قاعدة البيانات الواحدة (مطابقة لهيكل Notion RTL) + حارس قاعدة الثلاثة")
        edited = st.data_editor(
            st.session_state["life_db"],
            num_rows="dynamic",
            use_container_width=True,
            key="life_editor",
            column_config={
                "المسار": st.column_config.SelectboxColumn(
                    "المسار",
                    options=["سكن جامعة 3", "دراسة", "مشروع نشط", "مقابلة / حدث", "طلعات / بادل", "صحة ونوم"],
                    required=True,
                ),
                "طاقة WHOOP": st.column_config.SelectboxColumn(
                    "طاقة WHOOP",
                    options=["أي طاقة", "أخضر", "أصفر", "أحمر"],
                    required=True,
                ),
                "الحالة": st.column_config.SelectboxColumn(
                    "الحالة",
                    options=["نشط", "بانتظار رد", "مركون", "منجز"],
                    required=True,
                ),
            },
        )

        active_cnt = int((edited["الحالة"] == "نشط").sum()) if "الحالة" in edited.columns else 0
        wait_cnt = int((edited["الحالة"] == "بانتظار رد").sum()) if "الحالة" in edited.columns else 0
        vault_cnt = int((edited["الحالة"] == "مركون").sum()) if "الحالة" in edited.columns else 0
        kpis([("نشط الآن (الحد 3)", f"{active_cnt}"), ("بانتظار رد", f"{wait_cnt}"), ("خزنة الأفكار (مركون)", f"{vault_cnt}")])
        if active_cnt > 3:
            warn(f"لديك الآن {active_cnt} بنود نشطة (أكثر من قاعدة الثلاثة). انقل الزائد إلى «مركون» لتفادي التشتّت.")

        bc1, bc2, bc3 = st.columns(3)
        if bc1.button("💾 حفظ تعديلات الجدول", key="life_save_db", use_container_width=True):
            st.session_state["life_db"] = edited.copy()
            st.success("تم حفظ الجدول في هذه الجلسة.")
        bc2.download_button(
            "⬇️ تنزيل CSV لـ Notion / Excel",
            edited.to_csv(index=False).encode("utf-8-sig"),
            "notion_unified_life_hub.csv",
            "text/csv",
            key="life_dl_csv",
            use_container_width=True,
        )
        bc3.download_button(
            "🍎 تصدير مواعيد .ics لتقويم أبل",
            build_life_ics(edited),
            "unified_life_schedule.ics",
            "text/calendar",
            key="life_dl_ics",
            use_container_width=True,
        )
        st.caption("ملف .ics يضيف تلقائياً: بداية اليوم (7:15 ص)، إغلاق التنسيق (5:00 م)، تجهيز النوم (10:30 م)، المراجعة الأسبوعية (الخميس 8:00 م)، وأي صف له تاريخ بصيغة YYYY-MM-DD مثل 2026-12-24.")

        st.markdown("##### مولّد رسالة المتابعة الاستباقية لواتساب (3 عناصر)")
        wm = st.radio("نوع الرسالة:", ["تثبيت اتفاق بعد اتصال/لقاء", "تحديث استباقي عند التأخير"], horizontal=True, key="life_wa_mode")
        wc1, wc2, wc3 = st.columns(3)
        w_what = wc1.text_input("المطلوب / الموضوع:", "متابعة صيانة غرفة 304", key="life_wa_what")
        w_who = wc2.text_input("المسؤول / الجهة:", "المشغّل (الفني)", key="life_wa_who")
        w_when = wc3.text_input("موعد التحديث القادم:", "غداً 10:00 ص", key="life_wa_when")
        if wm.startswith("تحديث"):
            w_reason = st.text_input("الحالة الحالية / سبب الانتظار:", "بانتظار توفر القطعة من المورد", key="life_wa_reason")
            wa_txt = (
                "السلام عليكم ورحمة الله وبركاته\n"
                f"تحديث سريع بخصوص: *{w_what}*\n"
                f"• الحالة الحالية: *{w_reason}*\n"
                f"• المتابعة مع: *{w_who}*\n"
                f"• موعد التحديث القادم مني: *{w_when}*"
            )
        else:
            wa_txt = (
                "السلام عليكم ورحمة الله وبركاته\n"
                "توثيق سريع لما اتفقنا عليه:\n"
                f"• المطلوب: *{w_what}*\n"
                f"• المسؤول: *{w_who}*\n"
                f"• موعد التحديث / التسليم: *{w_when}*"
            )
        st.code(wa_txt, language="text")


# ═════════════════════════ الوضع الأصلي: مشروع التخرج (11 تبويباً كاملةً) ═════════════════════════
def render_graduation_project():
    tabs = st.tabs(["🎓 الملخص", "💡 الفكرة", "🏗️ المعمارية", "🧩 خريطة النظرية", "🔨 مختبر المزاد",
                    "🔥 لعبة السخان", "🔁 التعاون المتكرر", "⚖️ الشراكة", "🤖 محاكاة الوكلاء", "🔌 الماكيتات", "📝 الخاتمة"])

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
4. **وضعاً وظيفياً تطبيقياً («وضع الحياة الموحّدة»)** ينقل نفس المفاهيم لتنظيم يومك ومشاريعك ودراستك وطاقتك.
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
                               "السقف الأدنى لسعر لقطة", "حارس السيولة (4/4 مقاعد قبل الطلب)", "تأكيد الساكن ?verify=1",
                               "وضع الحياة الموحّدة (اليوم المصغّر + خزنة الأفكار)"],
            "نظرية الألعاب / الاقتصاد": ["المزاد الهولندي ≡ المزاد بالسعر الأول", "لعبة التفتيش + تصميم الآليات",
                                         "عدالة إجرائية / خطر أخلاقي", "الألعاب المتكررة ومبرهنة الشعب (Folk)",
                                         "اقتصاد سلوكي (كانيمان)", "قيمة شابلي + مساومة ناش",
                                         "سعر الاحتياطي الأمثل (مايرسون 1981)", "الالتزام المصداقي (Commitment)",
                                         "إشارات مكلفة / حلقة جودة", "دمج التفتيش + نافذة التأكيد + شابلي + التسامح"],
            "المختبر": ["🔨 المزاد", "🔥 السخان", "🤖 المحاكاة", "🔁 التعاون", "—", "⚖️ الشراكة", "🔨 المزاد", "—", "—", "🧭 الوضع الجديد"],
        }), use_container_width=True, hide_index=True)
        key("المفهوم الأهم: <b>تصميم الآلية</b> يبدأ من <i>النتيجة المرغوبة</i> (سكن آمن، حياة متوازنة، ربح معقول) ثم يصمم القواعد بحيث يكون السلوك المرغوب هو <b>رد الفعل الأمثل</b> لكل لاعب.")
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
            show(e1, ["يطبخ", "يلتزم"], ["تفتيش", "تجاهل"], "بدون سبت (غرامة فقط)")
        with col2:
            show(e2, ["يطبخ", "تسليم طوعي", "يلتزم"], ["تفتيش", "تجاهل"], "مع سبت المُسلّم")

        st.latex(r"q^{*}=\Pr[\text{مخالفة}]=\frac{c}{p\,(D-h)}\qquad x^{*}_{\text{بدون}}=\frac{b}{pF}\qquad x^{*}_{\text{مع السبت}}=\frac{b-g}{pF}")
        st.markdown("""
**قراءة النتيجة (وهي غير بديهية):**
- **نسبة المخالفة** في التوازن تحددها **حوافز المفتِّش** لا حوافز المخالف! ($c, p, D, h$). رفع الغرامة F **لا** يخفض المخالفة، بل **يخفض كمية التفتيش اللازمة**.
- السبت يخفض احتكاك التنفيذ ($h'<h$) فتزداد **مصداقية** التفتيش ⇒ تنخفض المخالفة؛ ويخفض التفتيش اللازم بمقدار $g$.
- ليس مجانياً: الإدارة تتحمل تكلفة المعالجة m — لذا قد ينخفض عائدها المباشر.
""")
        if D <= h or D <= h2:
            warn("D ≤ h: ضرر الحريق أقل من الاحتكاك؛ الصيغة الجبرية تنهار (لا تفتيش مجدٍ). هذه حالة تعليمية: الإدارة لا تفتّش أصلاً.")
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

    # ───────── الماكيتات ─────────
    with tabs[9]:
        st.subheader("9. الماكيتات الحيّة (Tinkercad-style) — من النظرية إلى النموذج الأولي")
        st.markdown("""
تحوّل هذه الماكيتات الفكرة من معادلات إلى **نموذج أولي يعمل**: لوحة Arduino مع حساسات ومخارج، تُحاكى لحظياً داخل المتصفح.
كل ماكيت يطابق **آلية** في اللعبة: الكاشف يغيّر <b>احتمال الكشف p</b> و<b>تكلفة التفتيش c</b>، والكشك يجسّد <b>المزاد التنازلي</b>.
""", unsafe_allow_html=True)
        st.markdown("<div class='key'>🔒 لا تخزين سحابي: الماكيتات تعمل بالكامل في متصفحك، ولا يُرسل شيء لأي خادم. «الأثر» (Trace) يبقى في الذاكرة ويُنزَّل <b>محلياً</b> CSV عند طلبك.</div>", unsafe_allow_html=True)
        mt = st.tabs(["① كاشف السخان + السبت", "② كشك لقطة (LCD)", "③ الأثر على اللعبة", "④ تطور التجربة", "⑤ انقله إلى Tinkercad"])

        with mt[0]:
            st.markdown("جرّب: وصّل **لابتوب** (مسموح) ثم **نبضة عابرة** — لن يُنذر بفضل نافذة التأكيد. ثم وصّل **سخان طبخ** وانتظر 3 ثوانٍ، ثم اضغط «سلّمتُ السخان».")
            components.html(mockup_html(MOCKUP_A), height=880, scrolling=True)
            key("نافذة التأكيد الزمني تحوّل النبضات العابرة (إنذارات كاذبة) إلى لا حدث؛ وهذا يرفع <b>مصداقية</b> الإنفاذ ويخفض احتكاك h.")

        with mt[1]:
            st.markdown("أنت تنافس مشترين افتراضيين على المخزون: السعر ينزل، ومن يضغط أولاً يثبّت السعر. غيّر α وn وراقب متوسط سعر البيع والربح.")
            components.html(mockup_html(MOCKUP_B), height=830, scrolling=True)
            key("إذا ضبطت α قرب (n−1)/n فالمشترون في وضع التوازن؛ ومع α=1 (صدق كامل) يتراجع ربح البائع، ومع α صغير يفوت المشترون الصفقات.")

        with mt[2]:
            st.markdown("**كيف يغيّر الماكيت قواعد اللعبة؟** الحساس يعطي $p$ (الكشف) و$f$ (الإنذار الكاذب)، والإنذار الكاذب يرفع الاحتكاك: $h_{\\text{eff}} = h_{\\text{سبت}} + H_f\\cdot f$.")
            c = st.columns(4)
            thr = c[0].slider("عتبة التيار (أمبير)", 0.5, 8.0, 2.5, 0.1, key="mk_thr")
            conf = c[1].slider("نافذة التأكيد (ثانية)", 0.0, 6.0, 3.0, 0.5, key="mk_conf")
            cs = c[2].slider("تكلفة الفحص الآلي c", 0.05, 2.0, 0.4, 0.05, key="mk_cs")
            Hf = c[3].slider("كلفة الاتهام الخاطئ H_f", 0.0, 80.0, 30.0, 1.0, key="mk_hf")
            pS, fS = sensor_pf(thr, conf)
            thrs = np.linspace(0.5, 8.0, 60)
            roc = pd.DataFrame({"الكشف p": [sensor_pf(t, conf)[0] for t in thrs],
                                "الإنذار الكاذب f": [sensor_pf(t, conf)[1] for t in thrs]}, index=np.round(thrs, 2))
            st.line_chart(roc)
            st.caption("المحور الأفقي = عتبة التيار. العتبة المنخفضة تكشف أكثر لكن تُنذر خطأً أكثر (المفاضلة الكلاسيكية).")
            D_, b_, F_, g_, m_ = 30.0, 6.0, 20.0, 2.0, 0.5
            hS = 4.0 + Hf * fS
            q_man = 2.0 / (0.7 * (D_ - 12.0))
            q_sen = cs / (pS * (D_ - hS)) if D_ > hS and pS > 0 else float("nan")
            kpis([("p (الكشف)", f"{pS:.2f}"), ("f (إنذار كاذب)", f"{fS:.3f}"),
                  ("إنذارات كاذبة/100 جهاز مسموح", f"{fS * 100:.1f}"),
                  ("h الفعلي", f"{hS:.1f}"), ("المخالفة q* يدوي", f"{q_man:.1%}"),
                  ("المخالفة q* بالكاشف", "—" if math.isnan(q_sen) else f"{min(q_sen, 1):.1%}")])
            A_, B_ = inspection_game(b_, F_, max(pS, 0.01), cs, D_, hS, True, g_, m_)
            eqs = nash_equilibria(A_, B_)
            if eqs:
                X, Y, ua, ub = eqs[0]
                st.dataframe(pd.DataFrame([{**{r: f"{x:.1%}" for r, x in zip(["يطبخ", "تسليم طوعي", "يلتزم"], X)},
                                            **{c_: f"{y:.1%}" for c_, y in zip(["تفتيش", "تجاهل"], Y)}}]),
                             hide_index=True, use_container_width=True)
            if not math.isnan(q_sen) and q_sen < q_man:
                key(f"الكاشف خفّض المخالفة التوازنية من {q_man:.1%} إلى {min(q_sen, 1):.1%}: ما فعله الماكيت هو خفض c ورفع p دون تضخيم الغرامة.")
            else:
                warn("ضبط الكاشف الحالي لا يحسّن التوازن: إما الإنذارات الكاذبة مرتفعة (ارفع العتبة/النافذة) أو الكشف ضعيف.")

        with mt[3]:
            st.markdown("**تطور التجربة**: خمس نسخ متتالية، كل نسخة تغيّر معاملات اللعبة (تقديرات توضيحية قابلة للتعديل بالقياس الفعلي).")
            Hf2 = st.slider("كلفة الاتهام الخاطئ H_f", 0.0, 80.0, 30.0, 1.0, key="ev_hf")
            p1, f1 = sensor_pf(2.5, 0.0)
            p2, f2 = sensor_pf(2.5, 3.0)
            rows_ev = [
                ("V0 يدوي", "جولات تفتيش بشرية", 2.0, 0.5, 12.0, 0.0),
                ("V1 كاشف تيار", "Arduino + حساس + جرس (بلا تأكيد)", 0.6, p1, 12.0 + Hf2 * f1, f1),
                ("V2 + تأكيد زمني", "نفس العتاد + نافذة 3 ثوانٍ", 0.6, p2, 12.0 + Hf2 * f2, f2),
                ("V3 + سبت ذكي", "زر/حساس تسليم + LED أخضر", 0.6, p2, 4.0 + Hf2 * f2, f2),
                ("V4 + لوحة شبكية", "ESP32 + لوحة متابعة (محلية)", 0.25, p2, 4.0 + Hf2 * f2, f2),
            ]
            out = []
            for nm, comp, c_, p_, h_, f_ in rows_ev:
                q_ = c_ / (p_ * (30.0 - h_)) if 30.0 > h_ and p_ > 0 else float("nan")
                out.append({"النسخة": nm, "المكوّنات": comp, "c": c_, "p": round(p_, 2), "f": round(f_, 3),
                            "h": round(h_, 1), "مخالفة التوازن q*": None if math.isnan(q_) else round(min(q_, 1.0), 3)})
            dfe = pd.DataFrame(out)
            st.dataframe(dfe, hide_index=True, use_container_width=True)
            st.bar_chart(dfe.set_index("النسخة")["مخالفة التوازن q*"])
            st.markdown("""
**كيف تقرأ التطور؟**
- **V1** يخفض c لكنه يرفع h بسبب الإنذارات الكاذبة — قد يكون أسوأ من اليدوي!
- **V2** يعالج ذلك بنافذة التأكيد (إشارة أنظف).
- **V3** يخفض الاحتكاك بمسار تسليم كريم.
- **V4** يخفض تكلفة المتابعة، لكنه يضيف تعقيداً: قيّمه بتجربة ميدانية قبل اعتماده.

**الأثر المتوقع على الأطراف:** السكان (أقل احتكاكاً وأعدل)، الإدارة (تفتيش أرخص)، السلامة (مخالفة أقل). **المخاطر:** الخصوصية (حساس تيار على غرفة السكن)، لذا يُقتصر القياس على «نمط الحمل» دون تسجيل هوية أو تتبع الأجهزة المسموحة، وتُعلَن السياسة للسكان.
""")
            warn("قيم c وh وأسعار المكونات تقديرية. القياس الفعلي لتيار الأجهزة وأعداد الإنذارات الكاذبة في غرفة تجريبية هو ما يجعل هذا الجدول دليلاً علمياً.")

        with mt[4]:
            st.markdown("نفس الماكيت الأول يمكن بناؤه في **Tinkercad Circuits** (كما في صورتك) وتشغيله هناك:")
            st.dataframe(pd.DataFrame({
                "المكوّن في Tinkercad": ["Arduino Uno R3", "Potentiometer (يحاكي حساس التيار)", "TMP36 Temperature Sensor",
                                         "Pushbutton", "LED أخضر + مقاومة 220Ω", "LED أحمر + مقاومة 220Ω", "Piezo"],
                "الدبوس": ["—", "A0", "A1", "D2 (INPUT_PULLUP، الطرف الآخر GND)", "D6", "D7", "D8 (الطرف الآخر GND)"],
            }), hide_index=True, use_container_width=True)
            st.markdown("الخطوات: Circuits ← Create ← ضع المكونات ← **Code ← Text** ← الصق الكود ← Start Simulation. حرّك المقاومة المتغيرة فوق العتبة 3 ثوانٍ ليُنذر، ثم اضغط الزر.")
            st.code(ARDUINO_SKETCH, language="cpp")
            st.download_button("⬇️ تنزيل ملف .ino", ARDUINO_SKETCH.encode("utf-8"), "heater_detector.ino", "text/plain")
            warn("في الواقع لا يُوصَّل حساس تيار بجهد الشبكة (220 فولت) إلا بوحدات معتمدة وتحت إشراف مختص كهرباء. الماكيت هنا تعليمي بجهد منخفض فقط.")

    # ───────── الخاتمة ─────────
    with tabs[10]:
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
5. Rubinstein, R. (1982). *Perfect equilibrium in a bargaining model.* Econometrica.
6. Axelrod, R. (1984). *The Evolution of Cooperation.* Basic Books.
7. Roth, A. & Erev, I. (1995). *Learning in extensive-form games.* Games and Economic Behavior.
8. Kahneman, D. & Tversky, A. (1979). *Prospect theory.* Econometrica.
9. Thaler, R. & Sunstein, C. (2008). *Nudge.* Yale University Press.
10. Milgrom, P. (2004). *Putting Auction Theory to Work.* Cambridge University Press.
11. Coase, R. (1972). *Durability and monopoly.* Journal of Law and Economics.
""")


# ═════════════════════════ الواجهة الرئيسية ومبدّل الوضعين ═════════════════════════
st.markdown("""
<div class='hero'>
<h1>🎓 تصميم الحوافز في منظومة سكن جامعي ذكية + وضع الحياة الموحّدة</h1>
<p><b>نظرية الألعاب وتصميم الآليات</b> مطبّقة على «التوأم الرقمي»، ومنصة «لقطة»، وتنظيم حياتك اليومية بالكامل
(الدوام، الدراسة، المشاريع، الطلعات، النوم، والمقابلات) عبر نفس المعادلات.</p>
</div>""", unsafe_allow_html=True)

app_mode = st.radio(
    "اختر الوضع:",
    ["🧭 وضع الحياة الموحّدة (الوضع الوظيفي التطبيقي)", "🎓 مشروع التخرج التفاعلي (الـ 11 تبويباً كاملةً)"],
    horizontal=True,
    key="app_mode_radio",
)

if app_mode.startswith("🧭"):
    render_life_mode()
else:
    render_graduation_project()
