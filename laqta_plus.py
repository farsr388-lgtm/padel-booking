"""
لقطة+ | LAQTA PLUS — «مزاد الأعصاب»
مزاد تنازلي حي: السعر ينزل مع الوقت، والكمية محدودة، والخوف من أن يسبقك غيرك هو اللعبة.
الجديد مقارنة بنسخة «لقطة» الأولى:
  1) الخادم هو الحَكَم: السعر والمقاعد تُحسب بساعة الخادم لا بساعة جوال المشتري.
  2) «احجز لي عند سعر»: تحدد سعرك وتغادر، والنظام ينفّذ طلبك تلقائياً لحظة وصول السعر.
  3) حائط الجمهور: ترى على منحنى السعر أين ينتظر الآخرون (بدون أسماء) وكم مقعداً قبلك.
  4) كود حجز موقّع (HMAC) لا يمكن تزويره، والهدية تُحسب من الكود نفسه فلا تتغير بإعادة التحميل.
  5) لا «سعر قبل» وهمي: السعر المعتاد يظهر فقط إذا أدخله التاجر.
"""
import hashlib
import hmac
import html
import json
import math
import os
import threading
import time
import uuid
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components


# ==============================================================================
# 1. الإعدادات والمنطق الصافي (بدون واجهة — قابل للاختبار)
# ==============================================================================
def _secret(name, default):
    try:
        return str(st.secrets.get(name, default)).strip()
    except Exception:
        return str(default)


DATA_FILE = "laqta_plus.json"
ADMIN_PIN = _secret("LAQTA_PIN", "5050")
SIGN_KEY = _secret("LAQTA_SECRET", "laqta-" + ADMIN_PIN).encode()
WHATSAPP_PHONE = _secret("LAQTA_PHONE", "966566261868")
MAX_ORDERS_PER_SESSION = 3

PRESETS = {
    "car": dict(title="🚗 بكج حماية السيارة (4 قطع + كيس باللوجو)",
                subtitle="مقاومة الخدوش والحرارة — تسليم فوري",
                start_price=75, floor_price=45, step_sar=1, step_sec=20, stock=5, orig_price=0),
    "padel": dict(title="🎾 مقعد بادل طارئ — قروب 99 (90 دقيقة)",
                  subtitle="ملعب مكيف جاهز — السعر ينزل حتى يكتمل العدد",
                  start_price=45, floor_price=20, step_sar=1, step_sec=15, stock=2, orig_price=0),
    "perfume": dict(title="🧴 باقة عطور النخبة",
                    subtitle="أصلي ومضمون — السعر ينزل كل 25 ثانية",
                    start_price=65, floor_price=44, step_sar=1, step_sec=25, stock=4, orig_price=0),
}

REWARDS_POOL = [
    {"label": "🎁 قطعة إضافية مجاناً مع طلبك", "weight": 45, "prefix": "GIFT"},
    {"label": "🤝 خصم 15 ريال لصديقك إذا حجز معك", "weight": 35, "prefix": "DUO"},
    {"label": "⚡ تغليف فاخر + أولوية تسليم", "weight": 15, "prefix": "VIP"},
    {"label": "🏆 الجائزة الكبرى: خصم 10 ريال إضافي", "weight": 5, "prefix": "JACK"},
]


def new_drop(preset=None):
    p = dict(PRESETS["car"] if preset is None else preset)
    p.update(drop_id=uuid.uuid4().hex[:6].upper(), start_ts=time.time(), seq=0, orders=[])
    return p


def price_at(d, t):
    if t <= d["start_ts"]:
        return d["start_price"]
    steps = int((t - d["start_ts"] + 1e-6) // d["step_sec"])
    return max(d["floor_price"], d["start_price"] - steps * d["step_sar"])


def steps_to(d, price):
    if price >= d["start_price"]:
        return 0
    return math.ceil((d["start_price"] - price) / d["step_sar"])


def trigger_ts(d, o):
    """اللحظة التي يتحقق فيها شرط الطلب (الآن، أو وصول السعر إلى الهدف)."""
    c = o["created"]
    if o["kind"] == "now" or price_at(d, c) <= o["target"]:
        return c
    return max(c, d["start_ts"] + steps_to(d, o["target"]) * d["step_sec"] + 0.001)


def settle(d, now):
    """تسوية حتمية كسولة: ترتّب الطلبات بحسب لحظة التنفيذ ثم الأسبق، وأول «stock» يفوزون.
    الفائز لا يُسحب منه فوزه أبداً (أي طلب جديد يتحقق شرطه الآن لا يسبق من تحقق قبله)."""
    rows = sorted(((trigger_ts(d, o), o["n"], o) for o in d["orders"]), key=lambda r: (r[0], r[1]))
    res, won = {}, 0
    for idx, (trig, _, o) in enumerate(rows):
        if idx < d["stock"]:
            if trig <= now:
                won += 1
                res[o["code"]] = dict(status="won", trigger=trig, paid=price_at(d, trig), rank=idx + 1)
            else:
                res[o["code"]] = dict(status="waiting", trigger=trig, paid=None, rank=idx + 1)
        else:
            res[o["code"]] = dict(status="outside", trigger=trig, paid=None, rank=idx + 1)
    return res, won


def preview_rank(d, now, kind, target):
    """كم مقعداً سيسبقك لو حجزت الآن بهذا الهدف (بحسب الطلبات الحالية فقط)."""
    fake = dict(kind=kind, target=target, created=now, n=10**9, code="?")
    tt = trigger_ts(d, fake)
    ahead = sum(1 for o in d["orders"] if (trigger_ts(d, o), o["n"]) < (tt, fake["n"]))
    return tt, ahead


def sign_code(drop_id, n, name):
    mac = hmac.new(SIGN_KEY, f"{drop_id}|{n}|{name}".encode(), hashlib.sha256).hexdigest()
    return f"LQ{n:02d}-{mac[:4].upper()}"


def reward_for(code, drop_id):
    h = int(hashlib.sha256(f"{code}|{drop_id}".encode()).hexdigest(), 16)
    total = sum(r["weight"] for r in REWARDS_POOL)
    pick = h % total
    acc = 0
    for r in REWARDS_POOL:
        acc += r["weight"]
        if pick < acc:
            return dict(label=r["label"], code=f"{r['prefix']}-{(h >> 20) % 65536:04X}")
    return dict(label=REWARDS_POOL[0]["label"], code="GIFT-0000")


def clean_name(s):
    s = "".join(ch for ch in str(s or "") if ch.isprintable()).strip()
    s = " ".join(s.split())[:25]
    return s or "عميل لقطة"


def fmt_dur(s):
    s = int(max(0, s))
    m, sec = divmod(s, 60)
    return f"{m}:{sec:02d}"


# ==== UI ====
st.set_page_config(page_title="لقطة+ | مزاد الأعصاب", page_icon="⚡", layout="centered",
                   initial_sidebar_state="collapsed")


def load_db():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "orders" in data and "start_ts" in data:
                return data
        except Exception:
            pass
    return new_drop()


@st.cache_resource
def get_shared():
    return {"lock": threading.Lock(), "drop": load_db()}


shared = get_shared()


def save_db():
    try:
        tmp = f"{DATA_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(shared["drop"], f, ensure_ascii=False, indent=1)
        os.replace(tmp, DATA_FILE)
    except Exception:
        pass


def place_order(kind, name, target):
    """يُنشئ الطلب على الخادم بساعة الخادم. يعيد (code|None, رسالة)."""
    with shared["lock"]:
        d = shared["drop"]
        now = time.time()
        _, won = settle(d, now)
        if won >= d["stock"]:
            return None, "نفدت الكمية قبل لحظات."
        if kind == "target":
            if not (d["floor_price"] <= target <= d["start_price"]):
                return None, "هدف خارج النطاق."
        d["seq"] += 1
        n = d["seq"]
        code = sign_code(d["drop_id"], n, name)
        d["orders"].append(dict(n=n, code=code, name=name, kind=kind,
                                target=int(target) if kind == "target" else None,
                                created=now, delivered=False))
        save_db()
        return code, "تم"


def cancel_order(code):
    with shared["lock"]:
        d = shared["drop"]
        res, _ = settle(d, time.time())
        if res.get(code, {}).get("status") in ("waiting", "outside"):
            d["orders"] = [o for o in d["orders"] if o["code"] != code]
            save_db()


# ---------- التنسيق ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@600;800;900&display=swap');
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"]{display:none!important}
.stApp{background:#070b14!important;direction:rtl}
html,body,.stApp,.stApp p,.stApp label,.stApp div,.stApp button,.stApp input,.stApp a,.lq-card span{font-family:'Cairo',system-ui,sans-serif}
.block-container{max-width:480px!important;padding:.6rem .7rem 3rem!important}
.stApp label,.stApp p,.stApp span,.stApp li{color:#e8eefc}
.lq-card{background:radial-gradient(circle at 50% 0,#14203a 0,#0b1120 70%);border:1.5px solid rgba(215,255,58,.35);
 border-radius:22px;padding:14px;text-align:center}
.lq-row{display:flex;justify-content:space-between;gap:8px;align-items:center;font-size:12px;font-weight:800}
.lq-pill{padding:3px 10px;border-radius:99px;border:1px solid}
.lq-live{color:#ffd2cd;border-color:#ff5a4e;background:rgba(255,90,78,.15)}
.lq-stock{color:#f4ffb8;border-color:#d7ff3a;background:rgba(215,255,58,.1)}
.lq-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff5a4e;margin-left:6px;animation:lqp 1s infinite}
@keyframes lqp{50%{opacity:.25}}
.lq-title{font-size:18px;font-weight:900;color:#fff;line-height:1.35;margin:8px 0 2px}
.lq-sub{font-size:12px;color:#9fb0d0}
.lq-ring{position:relative;width:190px;height:190px;margin:6px auto}
.lq-ring svg{width:100%;height:100%;transform:rotate(-90deg)}
.lq-ring .mid{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.lq-price{font-size:46px;font-weight:900;color:#d7ff3a;line-height:1}
.lq-cur{font-size:13px;color:#eaffa0;font-weight:800}
.lq-tick{font-size:12px;font-weight:800;color:#ffd98a;background:rgba(255,176,32,.1);border:1px solid rgba(255,176,32,.3);
 border-radius:12px;padding:6px 8px;margin:4px 0 8px}
.lq-seats{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin:6px 0}
.lq-seat{width:26px;height:26px;border-radius:8px;border:2px solid #334155}
.s-sold{background:#ffb020;border-color:#ffb020}.s-wait{border-color:#d7ff3a;background:rgba(215,255,58,.18)}
.lq-leg{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;font-size:11px;color:#9fb0d0;margin-top:2px}
.lq-leg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-left:4px;vertical-align:-1px}
.lq-note{font-size:11px;color:#8fa0bf;margin-top:6px}
.lq-box,.lq-card{color:#e8eefc}
.lq-box{border-radius:14px;padding:10px 12px;margin:8px 0;font-size:13px;font-weight:700;text-align:right}
.b-ok{background:rgba(16,185,129,.14);border:1.5px solid #10b981}
.b-wait{background:rgba(215,255,58,.08);border:1.5px solid rgba(215,255,58,.5)}
.b-bad{background:rgba(255,90,78,.1);border:1.5px solid rgba(255,90,78,.6)}
.lq-big{font-size:26px;font-weight:900;color:#fff}
.lq-code{font-family:monospace;color:#ffd98a;font-weight:900;letter-spacing:1px}
div[data-testid="stButton"] button,div[data-testid="stLinkButton"] a{min-height:52px;border-radius:14px;font-weight:900;font-size:16px}
div[data-testid="stButton"] button[kind="primary"]{background:#d7ff3a;border:none}
div[data-testid="stButton"] button[kind="primary"] *{color:#0a1000!important}
div[data-testid="stExpander"]{background:#0e1526;border:1px solid rgba(255,176,32,.35);border-radius:14px}
iframe{width:100%!important;border:none!important}
</style>""", unsafe_allow_html=True)


# ---------- الرسم ----------
def chart_svg(d, res, now, preview=None):
    W, H, L, R, T, B = 340, 170, 34, 10, 16, 24
    span = max(1, d["start_price"] - d["floor_price"])
    n = max(1, steps_to(d, d["floor_price"]))
    dur = n * d["step_sec"]
    s0 = d["start_ts"]

    def X(t):
        return L + max(0.0, min(1.0, (t - s0) / dur)) * (W - L - R)

    def Y(p):
        return T + (d["start_price"] - p) / span * (H - T - B)

    stride = max(1, math.ceil(n / 120))
    pts = [f"M{X(s0):.1f} {Y(d['start_price']):.1f}"]
    k = 0
    while k < n:
        k2 = min(n, k + stride)
        p = max(d["floor_price"], d["start_price"] - k2 * d["step_sar"])
        pts.append(f"H{X(s0 + k2 * d['step_sec']):.1f}V{Y(p):.1f}")
        k = k2
    path = "".join(pts)
    nx = X(now)
    out = [f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto;direction:ltr" role="img" aria-label="منحنى السعر">',
           f'<defs><clipPath id="lqpast"><rect x="0" y="0" width="{nx:.1f}" height="{H}"/></clipPath></defs>',
           f'<path d="{path}" fill="none" stroke="#2a3753" stroke-width="2.5"/>',
           f'<path d="{path}" fill="none" stroke="#d7ff3a" stroke-width="3" clip-path="url(#lqpast)"/>',
           f'<text x="{L-5}" y="{Y(d["start_price"])+4:.0f}" fill="#8fa0bf" font-size="10" text-anchor="end">{d["start_price"]}</text>',
           f'<text x="{L-5}" y="{Y(d["floor_price"])+4:.0f}" fill="#8fa0bf" font-size="10" text-anchor="end">{d["floor_price"]}</text>',
           f'<text x="{L}" y="{H-6}" fill="#8fa0bf" font-size="10">البداية</text>',
           f'<text x="{W-R}" y="{H-6}" fill="#8fa0bf" font-size="10" text-anchor="end">الأرضية</text>']
    stack = {}
    colors = {"won": ("#ffb020", "#ffb020"), "waiting": ("#d7ff3a", "#d7ff3a"), "outside": ("none", "#ff5a4e")}
    for o in d["orders"]:
        r = res.get(o["code"])
        if not r:
            continue
        cx = X(r["trigger"])
        key = round(cx)
        i = stack.get(key, 0)
        stack[key] = i + 1
        cy = Y(price_at(d, r["trigger"])) - 9 - 8 * i
        fill, stroke = colors[r["status"]]
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
    if preview is not None:
        px, py = X(preview), Y(price_at(d, preview)) - 9
        out.append(f'<path d="M{px:.1f} {py-6:.1f}L{px+6:.1f} {py:.1f}L{px:.1f} {py+6:.1f}L{px-6:.1f} {py:.1f}Z" fill="#fff"/>')
        out.append(f'<text x="{px:.1f}" y="{py-10:.1f}" fill="#fff" font-size="10" text-anchor="middle">هدفك</text>')
    out.append(f'<circle cx="{nx:.1f}" cy="{Y(price_at(d, now)):.1f}" r="5.5" fill="#fff" stroke="#d7ff3a" stroke-width="3"/>')
    out.append("</svg>")
    return "".join(out)


def ring_svg(ratio, at_floor):
    c = 2 * math.pi * 52
    col = "#ff5a4e" if at_floor else "#d7ff3a"
    off = 0 if at_floor else c * (1 - ratio)
    return (f'<svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" stroke="#1b2740" stroke-width="8" fill="none"/>'
            f'<circle cx="60" cy="60" r="52" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" style="transition:stroke-dashoffset .9s linear"/></svg>')


def seats_html(d, res, won):
    waiting = sum(1 for v in res.values() if v["status"] == "waiting")
    chips = []
    for i in range(min(d["stock"], 30)):
        cls = "s-sold" if i < won else ("s-wait" if i < won + waiting else "")
        chips.append(f'<span class="lq-seat {cls}"></span>')
    return '<div class="lq-seats">' + "".join(chips) + "</div>"


def _frag(**kw):
    f = getattr(st, "fragment", None)
    return f(**kw) if f else (lambda fn: fn)


@_frag(run_every=1)
def live_board():
    d = shared["drop"]
    now = time.time()
    res, won = settle(d, now)
    sold_out = won >= d["stock"]
    price = price_at(d, now)
    at_floor = price <= d["floor_price"]
    into = (now - d["start_ts"]) % d["step_sec"] if now > d["start_ts"] else 0
    ratio = (d["step_sec"] - into) / d["step_sec"]
    t_floor = d["start_ts"] + steps_to(d, d["floor_price"]) * d["step_sec"]
    waiting = sum(1 for v in res.values() if v["status"] == "waiting")
    left = d["stock"] - won
    if sold_out:
        tick = "🔒 نفدت الكمية في هذه الجولة"
        big, cur = "نفدت", ""
    elif at_floor:
        tick = "🔥 وصل السعر لأقل حد! الكمية هي التي تنفد الآن"
        big, cur = str(price), "ريال"
    else:
        tick = f"⏳ ينزل {d['step_sar']} ريال بعد {int(math.ceil(d['step_sec'] - into))} ثانية — أو يسبقك غيرك"
        big, cur = str(price), "ريال"
    prev = None
    ps = st.session_state
    tkey = f"tgt_{d['drop_id']}"
    if ps.get("mode") == "target" and tkey in ps:
        prev = preview_rank(d, now, "target", ps[tkey])[0]
    orig = (f'<div class="lq-note">السعر المعتاد (يحدده التاجر): {d["orig_price"]} ريال</div>'
            if d.get("orig_price") else "")
    st.markdown(
        '<div class="lq-card">'
        '<div class="lq-row"><span class="lq-pill lq-live"><span class="lq-dot"></span>بث حي</span>'
        f'<span class="lq-pill lq-stock">🔥 متبقي {left} من {d["stock"]}</span></div>'
        f'<div class="lq-title">{html.escape(d["title"])}</div><div class="lq-sub">{html.escape(d["subtitle"])}</div>'
        f'<div class="lq-ring">{ring_svg(ratio, at_floor or sold_out)}<div class="mid">'
        f'<span class="lq-note" style="margin:0">السعر الآن</span><span class="lq-price">{big}</span>'
        f'<span class="lq-cur">{cur}</span></div></div>{orig}'
        f'<div class="lq-tick">{tick}</div>'
        f'{seats_html(d, res, won)}'
        '<div class="lq-leg"><span><i style="background:#ffb020"></i>مباع</span>'
        '<span><i style="background:#d7ff3a"></i>ينتظر سعره</span><span><i style="background:#ff5a4e"></i>خارج المقاعد</span></div>'
        f'{chart_svg(d, res, now, prev)}'
        f'<div class="lq-note">الأرضية بعد {fmt_dur(t_floor - now)} • ينتظر عند أسعار أقل: {waiting} • '
        'النقاط = الجمهور (بدون أسماء)</div></div>', unsafe_allow_html=True)


# ---------- الواجهة ----------
d0 = shared["drop"]
st.markdown('<div style="text-align:center;font-weight:900;font-size:22px;color:#d7ff3a;margin:2px 0 6px">لقطة+ <span style="font-size:13px;color:#9fb0d0">مزاد الأعصاب</span></div>',
            unsafe_allow_html=True)
live_board()

with st.expander("🧠 كيف تلعب؟"):
    st.markdown(
        "- **السعر ينزل مع الوقت**، لكن الكمية محدودة؛ كل ما انتظرت وفّرت أكثر… وخاطرت أكثر.\n"
        "- **احجز الآن**: تثبّت السعر الظاهر فوراً.\n"
        "- **احجز لي عند سعر**: تحدد سعرك وتغادر، والنظام ينفّذ طلبك تلقائياً لحظة وصول السعر إليه (إذا بقي مقعد).\n"
        "- **الأسبق تنفيذاً يفوز**: من تحقق شرطه أولاً يأخذ المقعد؛ والفائز لا يُسحب منه حجزه أبداً.\n"
        "- الدفع والتسليم عبر واتساب مع التاجر؛ كود حجزك موقّع ولا يمكن تزويره.")

st.session_state.setdefault("mine", [])
st.session_state.setdefault("mode", "now")
mine_n = sum(1 for c in st.session_state["mine"] if any(o["code"] == c for o in d0["orders"]))

mode_label = st.radio("طريقتك", ["⚡ احجز الآن بالسعر الحالي", "🎯 احجز لي تلقائياً عند سعر"],
                      horizontal=True, key="mode_radio", label_visibility="collapsed")
st.session_state["mode"] = "target" if mode_label.startswith("🎯") else "now"
name_in = st.text_input("اسمك الأول (اختياري)", max_chars=25, key="nm")
target_val = None
if st.session_state["mode"] == "target":
    lo, hi = int(d0["floor_price"]), int(d0["start_price"])
    target_val = st.slider("السعر الذي تريد الحجز عنده (ريال)", lo, hi,
                           value=int(lo + (hi - lo) * 0.35), key=f"tgt_{d0['drop_id']}")
    tt, ahead = preview_rank(d0, time.time(), "target", target_val)
    seats_free = d0["stock"] - ahead
    when = fmt_dur(tt - time.time())
    if seats_free <= 0:
        st.markdown(f'<div class="lq-box b-bad">⚠️ قبلك الآن {ahead} طلبات تملأ كل المقاعد. بهذا الهدف لن تدخل إلا إذا ألغى أحدهم. جرّب سعراً أعلى.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="lq-box b-wait">🎯 ينفَّذ طلبك بعد ~{when} عند سعر {price_at(d0, tt)} ريال. '
                    f'قبلك الآن {ahead} من {d0["stock"]} مقاعد → يبقى لك {seats_free}. '
                    'كل ما خفضت هدفك زاد توفيرك وزاد خطر أن يسبقك غيرك.</div>', unsafe_allow_html=True)

if st.button("✅ تأكيد الحجز", type="primary", use_container_width=True):
    if mine_n >= MAX_ORDERS_PER_SESSION:
        st.warning("وصلت الحد الأقصى من الطلبات في هذه الجولة.")
    else:
        code, msg = place_order(st.session_state["mode"], clean_name(name_in), target_val)
        if code:
            st.session_state["mine"].append(code)
            st.toast("تم تسجيل طلبك ✅", icon="⚡")
        else:
            st.error(msg)

# ---------- طلباتي ----------
SCRATCH = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:0;font-family:Cairo,system-ui,sans-serif;background:transparent}
.w{position:relative;height:112px;border-radius:16px;overflow:hidden;border:2px solid #ffb020;background:#16223a;display:flex;align-items:center;justify-content:center;text-align:center;color:#ffe3a3}
b{color:#d7ff3a}canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;transition:opacity .5s}</style></head><body>
<div class="w"><div><div style="font-weight:900;font-size:15px" id="l"></div><div style="font-size:12px;margin-top:4px">رمز الهدية: <b id="c"></b></div></div><canvas id="k"></canvas></div>
<script>{const L=__L__,C=__C__;document.getElementById('l').textContent=L;document.getElementById('c').textContent=C;
const k=document.getElementById('k'),r=k.getBoundingClientRect();k.width=r.width||340;k.height=r.height||112;const x=k.getContext('2d');
const g=x.createLinearGradient(0,0,k.width,k.height);g.addColorStop(0,'#ffb020');g.addColorStop(.5,'#ffd56a');g.addColorStop(1,'#d98a0b');
x.fillStyle=g;x.fillRect(0,0,k.width,k.height);x.fillStyle='#1a1200';x.font='900 16px Cairo,sans-serif';x.textAlign='center';
x.fillText('امسح بإصبعك لكشف هديتك',k.width/2,k.height/2+6);let down=false,n=0;
function sc(e){const b=k.getBoundingClientRect();x.globalCompositeOperation='destination-out';x.beginPath();x.arc(e.clientX-b.left,e.clientY-b.top,20,0,7);x.fill();
if(++n%8==0){const d=x.getImageData(0,0,k.width,k.height).data;let c=0,t=0;for(let i=3;i<d.length;i+=64){t++;if(d[i]===0)c++}if(c/t>.5){k.style.opacity=0;k.style.pointerEvents='none'}}}
k.addEventListener('pointerdown',e=>{down=true;k.setPointerCapture(e.pointerId);sc(e)});k.addEventListener('pointermove',e=>{if(down)sc(e)});
k.addEventListener('pointerup',()=>down=false);}</script></body></html>"""


def scratch_card(code, drop_id):
    rw = reward_for(code, drop_id)
    page = SCRATCH.replace("__L__", json.dumps(rw["label"], ensure_ascii=False)).replace("__C__", json.dumps(rw["code"]))
    if hasattr(st, "iframe"):
        st.iframe(page, height=125)
    else:
        components.html(page, height=125)
    return rw


@_frag(run_every=2)
def my_orders():
    d = shared["drop"]
    if not st.session_state["mine"]:
        return
    st.markdown('<div style="font-weight:900;color:#d7ff3a;margin:10px 0 2px">📋 طلباتي</div>', unsafe_allow_html=True)
    res, _ = settle(d, time.time())
    for code in reversed(st.session_state["mine"]):
        o = next((x for x in d["orders"] if x["code"] == code), None)
        if o is None:
            st.markdown(f'<div class="lq-box b-bad">الطلب <span class="lq-code">{html.escape(code)}</span> ألغي أو من جولة سابقة.</div>', unsafe_allow_html=True)
            continue
        r = res[code]
        nm = html.escape(o["name"])
        if r["status"] == "won":
            saved = d["start_price"] - r["paid"]
            st.markdown(
                f'<div class="lq-box b-ok">🎉 مبروك يا {nm}! تم تثبيت سعرك<div class="lq-big">{r["paid"]} ريال</div>'
                f'كود الحجز: <span class="lq-code">{html.escape(code)}</span><br>'
                f'ترتيبك #{r["rank"]} من {d["stock"]}' + (f' • وفّرت {saved} ريال عن سعر البداية' if saved > 0 else '') + '</div>', unsafe_allow_html=True)
            rw = scratch_card(code, d["drop_id"])
            msg = "\n".join(["⚡ *حجز مؤكد من لقطة+*", f"• العرض: *{d['title']}*", f"• الاسم: *{o['name']}*",
                             f"• السعر المثبّت: *{r['paid']} ريال*", f"• كود الحجز: *{code}*",
                             f"• الهدية: *{rw['label']}* ({rw['code']})"])
            st.link_button("📲 أرسل الحجز والهدية عبر واتساب", f"https://wa.me/{WHATSAPP_PHONE}?text={quote(msg)}",
                           use_container_width=True)
        elif r["status"] == "waiting":
            eta = fmt_dur(r["trigger"] - time.time())
            what = "ينفَّذ الآن" if r["trigger"] <= time.time() else f"ينفَّذ تلقائياً بعد {eta} عند {price_at(d, r['trigger'])} ريال"
            st.markdown(f'<div class="lq-box b-wait">⏳ طلب <span class="lq-code">{html.escape(code)}</span> — {what}.<br>ترتيبك الحالي #{r["rank"]} من {d["stock"]} مقاعد.</div>', unsafe_allow_html=True)
            st.button("إلغاء هذا الطلب", key=f"c_{code}", on_click=cancel_order, args=(code,))
        else:
            st.markdown(f'<div class="lq-box b-bad">لا مقعد حالياً لطلب <span class="lq-code">{html.escape(code)}</span> (ترتيبك #{r["rank"]} والمقاعد {d["stock"]}). '
                        'يدخل فقط إذا ألغى من قبلك.</div>', unsafe_allow_html=True)
            st.button("إلغاء هذا الطلب", key=f"c_{code}", on_click=cancel_order, args=(code,))


my_orders()

def _toggle_delivered(code):
    with shared["lock"]:
        for o in shared["drop"]["orders"]:
            if o["code"] == code:
                o["delivered"] = bool(st.session_state.get(f"dl_{code}"))
        save_db()


# ---------- لوحة المبتكر ----------
st.session_state.setdefault("adm", False)
st.session_state.setdefault("adm_fail", 0)
st.session_state.setdefault("adm_lock", 0.0)

with st.expander("🎛️ لوحة التاجر"):
    if not st.session_state["adm"]:
        locked = time.time() < st.session_state["adm_lock"]
        with st.form("adm_login", clear_on_submit=True):
            pin = st.text_input("رمز الإدارة", type="password")
            if st.form_submit_button("فتح") and not locked:
                if hmac.compare_digest(pin.strip().encode(), ADMIN_PIN.encode()):
                    st.session_state["adm"] = True
                    st.session_state["adm_fail"] = 0
                    st.rerun()
                else:
                    st.session_state["adm_fail"] += 1
                    if st.session_state["adm_fail"] >= 3:
                        st.session_state["adm_lock"] = time.time() + 60
                        st.session_state["adm_fail"] = 0
                    st.error("رمز غير صحيح")
            elif locked:
                st.error("محاولات كثيرة، انتظر دقيقة.")
    else:
        def launch(p):
            with shared["lock"]:
                shared["drop"] = new_drop(p)
                save_db()
            st.rerun()

        c1, c2, c3 = st.columns(3)
        if c1.button("🚗 سيارة"):
            launch(PRESETS["car"])
        if c2.button("🎾 بادل"):
            launch(PRESETS["padel"])
        if c3.button("🧴 عطور"):
            launch(PRESETS["perfume"])
        with st.form("custom"):
            t_in = st.text_input("عنوان العرض", value=d0["title"])
            s_in = st.text_input("الوصف", value=d0["subtitle"])
            a, b = st.columns(2)
            sp = a.number_input("سعر البداية", 2, 5000, int(d0["start_price"]))
            fp = b.number_input("أرضية السعر", 1, 4999, int(d0["floor_price"]))
            c, e = st.columns(2)
            ss = c.number_input("ينزل كل (ثانية)", 3, 3600, int(d0["step_sec"]))
            sk = e.number_input("الكمية", 1, 500, int(d0["stock"]))
            og = st.number_input("السعر المعتاد (0 = لا يظهر)", 0, 10000, int(d0.get("orig_price") or 0))
            if st.form_submit_button("🚀 إطلاق جولة جديدة"):
                if fp >= sp:
                    st.error("الأرضية لازم تكون أقل من سعر البداية.")
                else:
                    launch(dict(title=t_in.strip() or "عرض", subtitle=s_in.strip(), start_price=int(sp),
                                floor_price=int(fp), step_sar=1, step_sec=int(ss), stock=int(sk), orig_price=int(og)))
        st.markdown("**🔎 تحقق من كود عميل**")
        vc = st.text_input("الكود", key="vc").strip().upper()
        if vc:
            o = next((x for x in d0["orders"] if x["code"] == vc), None)
            if o and hmac.compare_digest(sign_code(d0["drop_id"], o["n"], o["name"]), vc):
                r, _ = settle(d0, time.time())
                st.success(f"كود صحيح ✓ — {o['name']} — {r[vc]['status']} — {r[vc]['paid'] or '-'} ريال")
                st.checkbox("تم التسليم", value=o["delivered"], key=f"dl_{vc}",
                            on_change=lambda c=vc: _toggle_delivered(c))
            else:
                st.error("كود غير موجود أو غير صالح في هذه الجولة.")
        rr, wn = settle(d0, time.time())
        st.markdown(f"**الطلبات ({len(d0['orders'])})** — مباع {wn} من {d0['stock']}")
        if d0["orders"]:
            st.table([{"الكود": o["code"], "الاسم": o["name"], "النوع": "الآن" if o["kind"] == "now" else f"عند {o['target']}",
                       "الحالة": rr[o["code"]]["status"], "السعر": rr[o["code"]]["paid"] or "-",
                       "سُلّم": "✓" if o["delivered"] else ""} for o in d0["orders"]])
        st.download_button("⬇️ نسخة احتياطية JSON", json.dumps(d0, ensure_ascii=False, indent=1),
                           file_name="laqta_plus_backup.json")
        if st.button("خروج من لوحة التاجر"):
            st.session_state["adm"] = False
            st.rerun()
