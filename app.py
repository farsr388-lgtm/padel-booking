"""
لقطة+ | «المصعد» — مزاد تنازلي بلا أزرار ولا نماذج
=====================================================
الفكرة: السعر مصعد ينزل عبر الأدوار. أنت تقف في الدور الذي تريد النزول عنده (تسحب أيقونتك على السلّم)،
ولما يصل المصعد لدورك يُحجز لك مقعد تلقائياً إن بقي مقعد. أو تضغط مطولاً لتقفز الآن.

كل تفاعل مبني على مبدأ تجاري/نفسي، وزر «المجهر» يكشف المبدأ خلف كل عنصر.
الخادم هو الحَكَم (ساعته هي الأساس)، وكود الحجز موقّع HMAC، والهدايا تُعرض احتمالاتها بشفافية.
"""
import hashlib
import hmac
import json
import math
import os
import re
import threading
import time
import uuid

import streamlit as st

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
SID_RE = re.compile(r"^[a-z0-9]{10,24}$")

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

ANIMALS = [("🦅", "صقر"), ("🐪", "جمل"), ("🦊", "ثعلب"), ("🐎", "فرس"), ("🦁", "أسد"),
           ("🐺", "ذيب"), ("🦉", "بومة"), ("🐆", "نمر"), ("🦌", "غزال"), ("🐢", "سلحفاة")]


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
    """اللحظة التي يتحقق فيها شرط الطلب (الآن، أو وصول المصعد إلى دور الهدف)."""
    c = o["created"]
    if o["kind"] == "now" or price_at(d, c) <= o["target"]:
        return c
    return max(c, d["start_ts"] + steps_to(d, o["target"]) * d["step_sec"] + 0.001)


def settle(d, now):
    """تسوية حتمية: نرتّب الطلبات بحسب لحظة التنفيذ ثم الأسبق، وأول «stock» يفوزون.
    من فاز لا يُسحب منه فوزه أبداً (طلب جديد لا يسبق من تحقق شرطه قبله)."""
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


def nick_of(sid):
    h = int(hashlib.sha256(sid.encode()).hexdigest(), 16)
    e, n = ANIMALS[h % len(ANIMALS)]
    return f"{e} {n}{(h >> 8) % 90 + 10}"


def sign_code(drop_id, n, nick):
    mac = hmac.new(SIGN_KEY, f"{drop_id}|{n}|{nick}".encode(), hashlib.sha256).hexdigest()
    return f"LQ{n:02d}-{mac[:4].upper()}"


def reward_for(code, drop_id):
    h = int(hashlib.sha256(f"{code}|{drop_id}".encode()).hexdigest(), 16)
    total = sum(r["weight"] for r in REWARDS_POOL)
    pick, acc = h % total, 0
    for r in REWARDS_POOL:
        acc += r["weight"]
        if pick < acc:
            return dict(label=r["label"], code=f"{r['prefix']}-{(h >> 20) % 65536:04X}")
    return dict(label=REWARDS_POOL[0]["label"], code="GIFT-0000")


def fmt_dur(s):
    s = int(max(0, s))
    return f"{s // 60}:{s % 60:02d}"


# ==== UI ====
st.set_page_config(page_title="لقطة+ | المصعد", page_icon="⚡", layout="centered",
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


def _nick(o):
    return o.get("nick") or o.get("name") or "؟"


def place_order(sid, kind, target, replace):
    """ينشئ الطلب على الخادم بساعة الخادم. يعيد رسالة خطأ أو None."""
    with shared["lock"]:
        d = shared["drop"]
        now = time.time()
        if replace:
            res, _ = settle(d, now)
            d["orders"] = [o for o in d["orders"]
                           if not (o.get("sid") == sid and res[o["code"]]["status"] in ("waiting", "outside"))]
        _, won = settle(d, now)
        if won >= d["stock"]:
            return "نفدت الكمية قبل لحظات."
        if sum(1 for o in d["orders"] if o.get("sid") == sid) >= MAX_ORDERS_PER_SESSION:
            return "وصلت الحد الأقصى من الطلبات في هذه الجولة."
        if kind == "target" and not (d["floor_price"] <= target <= d["start_price"]):
            return "هدف خارج النطاق."
        d["seq"] += 1
        n, nick = d["seq"], nick_of(sid)
        d["orders"].append(dict(n=n, code=sign_code(d["drop_id"], n, nick), nick=nick, sid=sid, kind=kind,
                                target=int(target) if kind == "target" else None,
                                created=now, delivered=False))
        save_db()
    return None


def cancel_order(sid, code):
    with shared["lock"]:
        d = shared["drop"]
        res, _ = settle(d, time.time())
        if res.get(code, {}).get("status") in ("waiting", "outside"):
            d["orders"] = [o for o in d["orders"] if not (o["code"] == code and o.get("sid") == sid)]
            save_db()


def build_data(sid):
    d = shared["drop"]
    now = time.time()
    res, won = settle(d, now)
    orders = []
    for o in d["orders"]:
        r = res[o["code"]]
        mine = bool(sid) and o.get("sid") == sid
        orders.append(dict(nick=_nick(o), target=o.get("target"), trigger=r["trigger"], status=r["status"],
                           paid=r["paid"], rank=r["rank"], mine=mine, code=o["code"] if mine else None,
                           reward=reward_for(o["code"], d["drop_id"]) if mine and r["status"] == "won" else None))
    paid = [v["paid"] for v in res.values() if v["status"] == "won"]
    total_w = sum(x["weight"] for x in REWARDS_POOL)
    return dict(
        drop={k: d[k] for k in ("drop_id", "title", "subtitle", "start_price", "floor_price", "step_sar",
                                 "step_sec", "stock", "start_ts", "orig_price")},
        now=now, won=won, orders=orders, sid_seen=sid, me=nick_of(sid) if sid else None,
        clearing=min(paid) if paid else None,
        odds=[dict(label=r["label"], pct=round(100 * r["weight"] / total_w)) for r in REWARDS_POOL],
        phone=WHATSAPP_PHONE, flash=st.session_state.get("flash"))


# ---------- الغلاف العام للصفحة ----------
st.markdown("""
<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"]{display:none!important}
.stApp{background:#070b14!important}
.block-container{max-width:480px!important;padding:.4rem .5rem 3rem!important}
div[data-testid="stExpander"]{background:#0e1526;border:1px solid rgba(255,176,32,.35);border-radius:14px}
div[data-testid="stExpander"] *{color:#e8eefc}
</style>""", unsafe_allow_html=True)

# ==============================================================================
# 2. المصعد (مكوّن تفاعلي ثنائي الاتجاه): HTML + CSS + JS
# ==============================================================================
LIFT_HTML = """
<div class="app" id="app" dir="rtl">
  <div class="top">
    <span class="logo">لقطة<b>+</b></span>
    <span class="live" data-l="scarcity"><i></i>بث حي</span>
    <button class="lensbtn" id="lensbtn" type="button">🔬 المجهر</button>
  </div>
  <div class="hero"><h1 id="ttl"></h1><p id="sub"></p></div>
  <div class="seats" id="seats" data-l="goal"></div>
  <div class="ticker" id="ticker" data-l="social"></div>
  <div class="ladder" id="ladder" data-l="dutch"><div class="rail" id="rail"></div></div>
  <div class="dock" id="dock"></div>
  <div class="toast" id="toast"></div>
  <div class="sheet" id="sheet"></div>
  <div class="conf" id="conf"></div>
</div>
"""

LIFT_CSS = """
:host{display:block}
*{box-sizing:border-box;min-width:0}
.app{font-family:'Cairo',system-ui,sans-serif;color:#e8eefc;background:radial-gradient(120% 60% at 50% 0,#13203b 0,#070b14 70%);
 border:1.5px solid rgba(215,255,58,.28);border-radius:24px;padding:12px;position:relative;overflow:hidden;
 -webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
button{font-family:inherit;cursor:pointer}
.top{display:flex;align-items:center;gap:8px;justify-content:space-between}
.logo{font-weight:900;font-size:22px;color:#fff}.logo b{color:#d7ff3a}
.live{font-size:12px;font-weight:800;color:#ffd2cd;border:1px solid #ff5a4e;background:rgba(255,90,78,.14);padding:3px 10px;border-radius:99px}
.live i{display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff5a4e;margin-inline-end:6px;animation:p 1s infinite}
@keyframes p{50%{opacity:.25}}
.lensbtn{min-height:44px;padding:0 12px;border-radius:12px;border:1.5px solid #38bdf8;background:rgba(56,189,248,.1);color:#bae6fd;font-weight:800;font-size:13px}
.lens .lensbtn{background:#38bdf8;color:#04121c}
.hero{text-align:center;margin:8px 0 4px}h1{font-size:18px;line-height:1.35;margin:0;font-weight:900}
p{margin:2px 0 0;font-size:12px;color:#9fb0d0}
.seats{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin:8px 0 4px;min-height:30px}
.seat{width:26px;height:26px;border-radius:8px;border:2px solid #334155;display:grid;place-items:center;font-size:14px;line-height:1}
.seat.w{border-color:#d7ff3a;background:rgba(215,255,58,.16)}.seat.s{border-color:#ffb020;background:#ffb020;color:#1a1200}
.seats .num{font-weight:900;color:#d7ff3a;font-size:14px;align-self:center}
.ticker{text-align:center;font-size:12px;color:#ffd98a;min-height:20px;font-weight:700}
.ladder{position:relative;height:410px;margin:6px 0;border-radius:18px;background:linear-gradient(#0b1424,#0a101d);border:1px solid #1d2a44}
.rail{position:absolute;inset:0;touch-action:none;cursor:ns-resize}
.gl{position:absolute;inset-inline:0;height:0;border-top:1px dashed rgba(143,160,191,.16)}
.lb{position:absolute;inset-inline-end:8px;transform:translateY(-50%);font-size:11px;color:#8fa0bf;font-weight:700;pointer-events:none}
.past{position:absolute;inset-inline:0;top:0;background:rgba(5,8,14,.55);pointer-events:none;transition:height .8s linear}
.danger{position:absolute;inset-inline:0;bottom:0;pointer-events:none;
 background:repeating-linear-gradient(135deg,rgba(255,90,78,.16) 0 6px,rgba(255,90,78,.04) 6px 12px);border-top:1.5px dashed #ff5a4e}
.danger span{position:absolute;inset-inline-start:10px;top:4px;font-size:11px;color:#ff9a92;font-weight:800}
.car{position:absolute;inset-inline:10px;height:46px;margin-top:-23px;border-radius:14px;background:linear-gradient(#e6ff6a,#b9e61a);
 color:#0a1000;display:flex;align-items:center;justify-content:center;gap:8px;font-weight:900;box-shadow:0 0 24px rgba(215,255,58,.45);
 transition:top .8s linear;z-index:3;overflow:hidden}
.car .pr{font-size:26px}.car .cu{font-size:12px}
.car .bar{position:absolute;bottom:0;inset-inline-start:0;height:4px;background:rgba(0,0,0,.45);transition:width .3s linear}
.av{position:absolute;width:26px;height:26px;margin:-13px 0 0 0;border-radius:50%;display:grid;place-items:center;font-size:15px;line-height:1;
 background:#101a2e;border:2px solid #d7ff3a;z-index:2;pointer-events:none}
.av.o{border:2px dashed #ff5a4e;opacity:.8}.av.w{border-color:#ffb020;background:#3a2a06}
.av.me{width:34px;height:34px;margin-top:-17px;font-size:19px;box-shadow:0 0 0 4px rgba(215,255,58,.25),0 0 18px #d7ff3a;z-index:4}
.av.me.w{box-shadow:0 0 0 4px rgba(255,176,32,.3),0 0 18px #ffb020}
.av .tag{position:absolute;top:-17px;font-size:10px;font-weight:900;color:#d7ff3a;white-space:nowrap}
.ghost{position:absolute;width:34px;height:34px;margin-top:-17px;border-radius:50%;display:grid;place-items:center;font-size:19px;background:#fff;
 border:3px solid #d7ff3a;z-index:5;pointer-events:none;box-shadow:0 0 22px #fff}
.line{position:absolute;inset-inline:0;height:0;border-top:2px solid #fff;z-index:4;pointer-events:none}
.bub{position:absolute;inset-inline:14px;z-index:6;pointer-events:none;background:#fff;color:#0a1000;border-radius:12px;padding:6px 10px;
 font-size:12px;font-weight:900;text-align:center;box-shadow:0 6px 24px rgba(0,0,0,.5)}
.bub.bad{background:#ff5a4e;color:#fff}
.dock{margin-top:6px;min-height:92px}
.hold{position:relative;width:100%;min-height:68px;border:0;border-radius:18px;background:#16243d;color:#fff;font-weight:900;font-size:16px;overflow:hidden;touch-action:none}
.hold .fill{position:absolute;inset:0;background:#d7ff3a;transform-origin:right;transform:scaleX(0)}
.hold span{position:relative;z-index:1}
.hold.on span{color:#0a1000}
.hint{font-size:12px;color:#9fb0d0;text-align:center;margin-top:6px}
.box{border-radius:16px;padding:10px 12px;font-weight:700;font-size:13px;text-align:center;line-height:1.7}
.b-wait{background:rgba(215,255,58,.08);border:1.5px solid rgba(215,255,58,.5)}
.b-ok{background:rgba(16,185,129,.14);border:1.5px solid #10b981}
.b-end{background:rgba(255,176,32,.08);border:1.5px solid rgba(255,176,32,.5)}
.big{font-size:28px;font-weight:900;color:#fff;display:block}
.mini{min-height:44px;padding:0 14px;border-radius:12px;border:1.5px solid #475569;background:transparent;color:#e8eefc;font-weight:800;font-size:13px;margin-top:6px}
.env{position:relative;width:100%;min-height:78px;margin-top:8px;border:2px solid #ffb020;border-radius:16px;background:linear-gradient(135deg,#ffb020,#ffd56a);color:#1a1200;font-weight:900;font-size:15px}
.env.open{background:#16223a;color:#ffe3a3}
.odds{font-size:11px;color:#9fb0d0;margin-top:4px;text-align:center}
a.wa{display:block;margin-top:8px;min-height:56px;line-height:56px;border-radius:16px;background:#25D366;color:#04210f;font-weight:900;font-size:16px;text-decoration:none;text-align:center}
.toast{position:absolute;inset-inline:16px;bottom:14px;z-index:20;background:#fff;color:#0a1000;border-radius:14px;padding:10px 12px;font-weight:800;font-size:13px;
 text-align:center;transform:translateY(160%);transition:transform .25s;display:flex;gap:8px;align-items:center;justify-content:space-between;overflow:hidden}
.toast.on{transform:none}.toast button{min-height:44px;border-radius:10px;border:0;background:#0a1000;color:#fff;font-weight:900;padding:0 14px}
.toast .pb{position:absolute;bottom:0;inset-inline:0;height:3px;background:#b9e61a;transform-origin:right}
.sheet{position:absolute;inset-inline:0;bottom:0;z-index:30;max-height:82%;overflow:auto;background:#0e1526;border-top:2px solid #38bdf8;border-radius:22px 22px 0 0;
 padding:16px 14px 20px;transform:translateY(105%);transition:transform .3s;box-shadow:0 -12px 40px rgba(0,0,0,.6)}
.sheet.on{transform:none}
.sheet h2{margin:0 0 4px;font-size:17px;color:#7dd3fc}.sheet h3{margin:10px 0 2px;font-size:12px;color:#ffd98a}
.sheet .who{font-size:11px;color:#9fb0d0}.sheet .tx{font-size:13px;line-height:1.75}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.chip{min-height:40px;padding:0 10px;border-radius:99px;border:1px solid #334155;background:#101a2e;color:#cbd5e1;font-size:12px;font-weight:700}
.chip.cur{border-color:#38bdf8;color:#7dd3fc}
.x{float:inline-start;min-height:44px;min-width:44px;border-radius:12px;border:0;background:#1b2740;color:#fff;font-size:18px}
.lens [data-l]{outline:2px dashed rgba(56,189,248,.8);outline-offset:2px}
.conf{position:absolute;inset:0;pointer-events:none;z-index:40;overflow:hidden}
.conf i{position:absolute;top:-10px;width:8px;height:14px;border-radius:2px;animation:f 2.2s ease-in forwards}
@keyframes f{to{transform:translateY(700px) rotate(540deg);opacity:.2}}
@media (prefers-reduced-motion:reduce){.car,.past{transition:none}.conf{display:none}.live i{animation:none}}
"""

LIFT_JS = r"""
const THEORY = {
 dutch:{t:'المزاد الهولندي واكتشاف السعر',w:'مزاد ينزل فيه السعر حتى يقبله أحد (يستخدم في مزادات الزهور بهولندا). أثبت الاقتصادي ويليام فيكري (1961) أنه يعادل رياضياً مزاداً مغلقاً بسعر أول: هدفك على السلّم هو «عرضك المختوم».',h:'السلّم يرسم السعر والزمن معاً، وأيقونتك تحدد عرضك. «منطقة الفوات» ترسمها طلبات الناس الفعلية.',c:'قاعدة عملية: لا تضع هدفك عند أقصى ما تدفعه، بل أقل منه بقدر ما تتحمل خطر الفوات.'},
 anchor:{t:'التثبيت (Anchoring)',w:'أول رقم تراه يصبح مرجعاً لحكمك على كل رقم بعده (تفيرسكي وكانمان، 1974).',h:'سعر البداية أعلى السلّم هو المرجع، ولا نعرض سعراً «قبل» وهمياً. إن وُجد «سعر معتاد» فمصدره التاجر نفسه.',c:'التثبيت أثر قوي لكنه يضعف حين يعرف الناس أن الرقم عشوائي، لذلك الصدق جزء من التصميم.'},
 loss:{t:'كره الخسارة',w:'الخسارة تؤلم أكثر من فرحة الربح المماثل، بنحو ضعفين تقريباً في دراسات كانمان وتفيرسكي (1992، معامل ~2.25).',h:'المصعد يمر بدورك فيتحول «التوفير» إلى «خسارة المقعد»، وهذا ما يجعل الانتظار مشدوداً.',c:'حجم الأثر يختلف بحسب السياق، وبعض الباحثين (Gal وRucker، 2018) يرونه أضعف مما يُشاع.'},
 scarcity:{t:'الندرة',w:'ما قلّ توفره يبدو أثمن (تجربة علبة البسكويت: وورشيل 1975؛ وشيالديني 1984).',h:'المقاعد حقيقية ومحسوبة من الخادم، لا عدّاد وهمي ولا «بقي 2» مختلقة.',c:'الندرة المزيفة تنقلب ثقة مكسورة. لذلك كل رقم هنا مصدره الطلبات الفعلية.'},
 social:{t:'الإثبات الاجتماعي',w:'نستدل على الصواب مما يفعله غيرنا (شيالديني).',h:'الأيقونات الصغيرة والخبر الأخير هم أشخاص حقيقيون بألقاب تلقائية، لا مزيفون.',c:'يعمل أقوى حين يشبهنا الآخرون؛ لذلك الألقاب محلية وبسيطة.'},
 goal:{t:'انحدار الهدف',w:'نسرّع كلما اقتربنا من خط النهاية (هل 1932؛ كيفتس 2006).',h:'المقاعد تمتلئ أمامك فترى القرب من نفاد الكمية بالعين، بلا أرقام معقدة.',c:'يشجع القرار لكنه قد يستعجل، لذلك الحجز مطوّل أو قابل للتراجع.'},
 ikea:{t:'أثر إيكيا',w:'نقدّر أكثر ما شاركنا في صنعه (نورتون وموتشون وأريلي، 2012).',h:'أنت من وضع أيقونتك على الدور بيدك، فيصبح الحجز «قرارك» لا عرضاً مفروضاً.',c:'يرفع التعلق، فاحذر مغالطة التكلفة الغارقة: إن تغيّر المشهد، حرّك أيقونتك.'},
 default:{t:'الافتراضي وقانون الجهد الأقل',w:'الناس يقبلون الخيار المعدّ مسبقاً (جونسون وغولدشتاين، 2003، التبرع بالأعضاء) ويتجنبون الجهد الذهني.',h:'لا اسم ولا نموذج ولا تسجيل: لقب مستعار يُولّد تلقائياً ويبقى معك في جهازك.',c:'الافتراضي قوي، فاخترناه لصالح المستخدم: أقل بيانات شخصية ممكنة.'},
 undo:{t:'التراجع بدل التأكيد',w:'نوافذ «هل أنت متأكد؟» يتعوّد عليها الناس فيضغطون موافق بلا تفكير. التراجع بعد الفعل أسرع وأأمن (مبدأ تحمّل الأخطاء).',h:'تحرّك الأيقونة فيبدأ عدّاد قصير تستطيع فيه التراجع، بلا شاشة تأكيد.',c:'مناسب للقرارات القابلة للتراجع فقط؛ ولذلك الشراء الفوري له بوابة أخرى.'},
 hold:{t:'الاحتكاك المقصود (النظام البطيء)',w:'كانمان: قرارات التكلفة تستفيد من لحظة إبطاء تُنشّط التفكير البطيء.',h:'القفز الآن لا رجعة فيه، فنطلب ضغطاً مطولاً قصيراً: إحساس جسدي بالالتزام بدل نافذة مملة.',c:'الاحتكاك يوضع حيث يوجد خطر فقط؛ وحيثما أمكن التراجع نزيله.'},
 commit:{t:'الالتزام والاتساق',w:'من يتخذ خطوة صغيرة علنية يميل للاستمرار فيها (فريدمان وفريزر 1966؛ شيالديني).',h:'وضع أيقونتك علناً بين الناس التزام صغير يجعلك تتابع حتى النهاية.',c:'لا نستغله للضغط: الإلغاء بضغطة واحدة دائماً.'},
 variable:{t:'المكافأة المتغيرة',w:'مكافأة غير متوقعة تفعّل الدوبامين أكثر من المضمونة (سكنر؛ شولتز).',h:'المظروف يحمل هدية عشوائية تُكشف بلمسة، لكن احتمالاتها معلنة أمامك.',c:'أخلاقياً: لا نربط المظروف بأي دفع إضافي، وإلا صار قماراً.'},
 peak:{t:'الذروة والنهاية',w:'نحكم على التجربة بلحظة ذروتها ونهايتها لا بمتوسطها (كانمان 1993).',h:'لحظة فوزك مصمّمة: اهتزاز وبريق ثم المظروف ثم واتساب فوراً، فتنتهي بإحساس جيد.',c:'التجربة الجيدة لا تعوّض خدمة سيئة بعدها.'},
 fitts:{t:'قانون فيتس والإبهام',w:'زمن الوصول إلى هدف يقل كلما كبر وقرب (فيتس 1954).',h:'زر ضخم في منطقة الإبهام السفلية، وسحب عمودي بحركة واحدة على السلّم.',c:'على الشاشات الصغيرة الهدف الأقل من 44px يضاعف الأخطاء.'}
};
const ORDER = ['dutch','anchor','loss','scarcity','social','goal','ikea','default','undo','hold','commit','variable','peak','fitts'];

function priceAt(D,t){ if(t<=D.start_ts) return D.start_price; const k=Math.floor((t-D.start_ts+1e-6)/D.step_sec); return Math.max(D.floor_price, D.start_price-k*D.step_sar); }
function stepsTo(D,p){ return p>=D.start_price?0:Math.ceil((D.start_price-p)/D.step_sar); }
function trigFor(D,target,now){ if(priceAt(D,now)<=target) return now; return Math.max(now, D.start_ts+stepsTo(D,target)*D.step_sec+0.001); }
function mmss(s){ s=Math.max(0,Math.floor(s)); return Math.floor(s/60)+':'+String(s%60).padStart(2,'0'); }
function mk(tag,cls,txt){ const e=document.createElement(tag); if(cls) e.className=cls; if(txt!=null) e.textContent=txt; return e; }
function vib(p){ try{ navigator.vibrate && navigator.vibrate(p); }catch(e){} }
function rnd(){ return Math.random().toString(36).slice(2,10); }

function init(root){
  if(!document.getElementById('lq-font')){
    const l=document.createElement('link'); l.id='lq-font'; l.rel='stylesheet';
    l.href='https://fonts.googleapis.com/css2?family=Cairo:wght@600;800;900&display=swap'; document.head.appendChild(l);
  }
  const q=s=>root.querySelector(s);
  const S={D:null,orders:[],off:0,lens:false,drag:null,pending:null,busy:false,flash:null,sidSent:false,dockKey:'',lastData:null,seen:{}};
  try{
    S.sid=localStorage.getItem('lq_sid');
    if(!S.sid||!/^[a-z0-9]{10,24}$/.test(S.sid)){ S.sid=(rnd()+rnd()+rnd()).slice(0,16); localStorage.setItem('lq_sid',S.sid); }
    S.seen=JSON.parse(localStorage.getItem('lq_seen')||'{}');
  }catch(e){ S.sid=(rnd()+rnd()+rnd()).slice(0,16); }
  const app=q('#app'), rail=q('#rail'), ladder=q('#ladder');
  const now=()=>Date.now()/1000+S.off;
  const mine=()=>S.orders.filter(o=>o.mine);
  const myWon=()=>mine().find(o=>o.status==='won');
  const myWait=()=>mine().find(o=>o.status==='waiting'||o.status==='outside');
  const soldOut=()=>!!S.lastData && S.lastData.won>=S.D.stock;
  const H=()=>ladder.clientHeight, PAD=28;
  const span=()=>Math.max(1,S.D.start_price-S.D.floor_price);
  const yOf=p=>PAD+(S.D.start_price-p)/span()*(H()-2*PAD);
  const pOf=y=>S.D.start_price-(y-PAD)/(H()-2*PAD)*span();

  function toast(msg,undo,ms){
    const t=q('#toast'); t.innerHTML=''; t.appendChild(mk('span',null,msg));
    if(undo){ const b=mk('button',null,'تراجع'); b.type='button'; b.onclick=undo; t.appendChild(b);
      const pb=mk('div','pb'); pb.style.transition='transform '+ms+'ms linear'; t.appendChild(pb);
      requestAnimationFrame(()=>requestAnimationFrame(()=>{ pb.style.transform='scaleX(0)'; })); }
    t.classList.add('on'); clearTimeout(S.tt); if(!undo) S.tt=setTimeout(()=>t.classList.remove('on'),ms||2600);
  }
  function hideToast(){ clearTimeout(S.tt); q('#toast').classList.remove('on'); }
  function send(kind,target){ S.busy=true; S.dockKey=''; S.api.order({kind:kind,target:target==null?null:target,nonce:rnd()+Date.now()}); }

  // ---------- المجهر ----------
  function openSheet(key){
    const th=THEORY[key]; if(!th) return; const sh=q('#sheet'); sh.innerHTML='';
    const x=mk('button','x','✕'); x.type='button'; x.onclick=()=>sh.classList.remove('on'); sh.appendChild(x);
    sh.appendChild(mk('h2',null,th.t)); sh.appendChild(mk('div','who','المبدأ العلمي/التجاري'));
    sh.appendChild(mk('div','tx',th.w)); sh.appendChild(mk('h3',null,'كيف استخدمناه هنا'));
    sh.appendChild(mk('div','tx',th.h)); sh.appendChild(mk('h3',null,'تنبيه علمي'));
    sh.appendChild(mk('div','tx',th.c));
    const ch=mk('div','chips'); ORDER.forEach(k=>{ const c=mk('button','chip'+(k===key?' cur':''),THEORY[k].t); c.type='button'; c.onclick=()=>openSheet(k); ch.appendChild(c); });
    sh.appendChild(ch); sh.classList.add('on');
  }
  q('#lensbtn').onclick=()=>{
    S.lens=!S.lens; app.classList.toggle('lens',S.lens);
    if(!S.lens) q('#sheet').classList.remove('on'); else toast('المجهر شغّال: المس أي عنصر محدد بالأزرق لتعرف المبدأ خلفه',null,3200);
  };
  ['click','pointerdown'].forEach(ev=>app.addEventListener(ev,e=>{
    if(!S.lens) return;
    if(e.target.closest('#lensbtn')||e.target.closest('#sheet')) return;
    const t=e.target.closest('[data-l]');
    if(t){ e.preventDefault(); e.stopPropagation(); if(ev==='click') openSheet(t.getAttribute('data-l')); }
    else if(ev==='pointerdown'){ e.stopPropagation(); }
  },true));
  // السلّم والمصعد يظهران كعناصر مجهر حتى وإن كانت اللمسة على الأيقونات
  function dangerPrice(){
    const D=S.D, others=S.orders.filter(o=>!o.mine).map(o=>o.trigger).sort((a,b)=>a-b);
    if(others.length<D.stock) return null; return priceAt(D,others[D.stock-1]);
  }

  // ---------- السلّم ----------
  function layout(){
    const D=S.D; if(!D) return; rail.innerHTML='';
    const sp=D.start_price-D.floor_price, nl=Math.min(6,sp), seen={};
    for(let i=0;i<=nl;i++){
      const p=Math.round(D.start_price-sp*i/nl); if(seen[p]) continue; seen[p]=1;
      const g=mk('div','gl'); g.style.top=yOf(p)+'px'; rail.appendChild(g);
      const l=mk('div','lb',p+(i===0?' ر.س':'')); l.style.top=yOf(p)+'px'; rail.appendChild(l);
    }
    const dp=dangerPrice();
    if(dp!==null && !myWon()){ const z=mk('div','danger'); z.style.top=yOf(dp)+'px'; z.appendChild(mk('span',null,'لا مقاعد هنا')); rail.appendChild(z); }
    S.pastEl=mk('div','past'); rail.appendChild(S.pastEl);
    const lanes={};
    S.orders.slice().sort((a,b)=>a.trigger-b.trigger).forEach(o=>{
      const p=priceAt(D,o.trigger), i=lanes[p]||0; lanes[p]=i+1;
      const a=mk('div','av'+(o.status==='won'?' w':o.status==='outside'?' o':'')+(o.mine?' me':''),o.nick.split(' ')[0]);
      a.style.top=yOf(p)+'px'; a.style.insetInlineEnd=(46+i*(o.mine?38:30))+'px'; a.dataset.trig=o.trigger; a.dataset.st=o.status;
      if(o.mine) a.appendChild(mk('span','tag','أنت'));
      rail.appendChild(a);
    });
    S.car=mk('div','car'); S.carPr=mk('span','pr','0'); S.car.appendChild(S.carPr); S.car.appendChild(mk('span','cu','ر.س'));
    S.carBar=mk('div','bar'); S.car.appendChild(S.carBar); rail.appendChild(S.car);
    tick(true);
  }
  function aheadFor(target){
    const tt=trigFor(S.D,target,now());
    return {tt:tt, ahead:S.orders.filter(o=>!o.mine&&o.trigger<=tt).length};
  }
  function ghostAt(y){
    const D=S.D, maxT=priceAt(D,now())-D.step_sar;
    return Math.max(D.floor_price,Math.min(maxT,Math.round(pOf(y))));
  }
  function drawDrag(y){
    const D=S.D, p=ghostAt(y); S.drag.p=p;
    let g=rail.querySelector('.ghost'), ln=rail.querySelector('.line'), bb=rail.querySelector('.bub');
    if(!g){ g=mk('div','ghost',(S.me||'🦅 ').split(' ')[0]); rail.appendChild(g); ln=mk('div','line'); rail.appendChild(ln); bb=mk('div','bub'); rail.appendChild(bb); }
    const yy=yOf(p); g.style.top=yy+'px'; g.style.insetInlineEnd='46px'; ln.style.top=yy+'px';
    const a=aheadFor(p), free=D.stock-a.ahead;
    bb.className='bub'+(free<=0?' bad':'');
    bb.textContent=p+' ر.س • بعد '+mmss(a.tt-now())+(free<=0?' • لا مقعد لك هنا':' • قبلك '+a.ahead+' من '+D.stock);
    bb.style.top=(yy<H()/2? yy+26 : yy-62)+'px';
  }
  function clearDrag(){ ['.ghost','.line','.bub'].forEach(s=>{ const e=rail.querySelector(s); if(e) e.remove(); }); }
  function canDrag(){ return S.D && !myWon() && !soldOut() && priceAt(S.D,now())>S.D.floor_price && !S.busy; }
  rail.addEventListener('pointerdown',e=>{
    if(S.lens) return;
    if(!canDrag()){ if(S.D && !soldOut() && !myWon() && priceAt(S.D,now())<=S.D.floor_price) toast('المصعد وصل للأرضية: لا دور أقل. اقفز الآن!',null,2600); return; }
    S.drag={}; hideToast(); if(S.pending){ clearTimeout(S.pending.tm); S.pending=null; }
    try{ rail.setPointerCapture(e.pointerId); }catch(_){}
    drawDrag(e.clientY-ladder.getBoundingClientRect().top); e.preventDefault();
  });
  rail.addEventListener('pointermove',e=>{ if(S.drag) drawDrag(e.clientY-ladder.getBoundingClientRect().top); });
  function endDrag(){
    if(!S.drag) return; const target=S.drag.p; S.drag=null; clearDrag(); vib(12);
    const ms=2500;
    S.pending={target:target, tm:setTimeout(()=>{ S.pending=null; hideToast(); send('target',target); },ms)};
    toast('سيُسجَّل طلبك عند '+target+' ر.س',()=>{ if(S.pending) clearTimeout(S.pending.tm); S.pending=null; hideToast(); toast('تم التراجع',null,1500); },ms);
  }
  rail.addEventListener('pointerup',endDrag);
  rail.addEventListener('pointercancel',()=>{ S.drag=null; clearDrag(); });

  // ---------- المقاعد والشريط ----------
  function drawSeats(){
    const D=S.D, box=q('#seats'); box.innerHTML=''; const won=S.lastData.won;
    const waiting=S.orders.filter(o=>o.status==='waiting').length;
    if(D.stock>14){ box.appendChild(mk('span','num','المباع '+won+' • ينتظر '+waiting+' • من '+D.stock)); return; }
    for(let i=0;i<D.stock;i++) box.appendChild(mk('span','seat'+(i<won?' s':i<won+waiting?' w':''),i<won?'✓':''));
  }
  function drawTicker(){
    const won=S.orders.filter(o=>o.status==='won').sort((a,b)=>b.trigger-a.trigger)[0], t=q('#ticker');
    if(won){ const ago=Math.max(0,Math.round(now()-won.trigger)); t.textContent=won.nick+' ثبّت '+won.paid+' ر.س قبل '+(ago<90?ago+' ث':Math.round(ago/60)+' د'); }
    else { const w=S.orders.length; t.textContent=w?(w+' على السلّم الآن'):'لا أحد على السلّم بعد… كن أول من يحدد دوره'; }
  }

  // ---------- الرصيف السفلي ----------
  function holdBtn(label){
    const b=mk('button','hold'); b.type='button'; b.setAttribute('data-l','hold');
    const f=mk('div','fill'), sp=mk('span',null,label); b.appendChild(f); b.appendChild(sp);
    let raf=0,t0=0;
    const stop=()=>{ cancelAnimationFrame(raf); f.style.transform='scaleX(0)'; b.classList.remove('on'); t0=0; };
    const step=()=>{ const k=Math.min(1,(performance.now()-t0)/650); f.style.transform='scaleX('+k+')'; if(k>=1){ stop(); vib([20,30,60]); send('now'); } else raf=requestAnimationFrame(step); };
    b.addEventListener('pointerdown',e=>{ if(S.lens||S.busy) return; e.preventDefault(); try{b.setPointerCapture(e.pointerId);}catch(_){} t0=performance.now(); b.classList.add('on'); raf=requestAnimationFrame(step); });
    ['pointerup','pointercancel','pointerleave'].forEach(ev=>b.addEventListener(ev,stop));
    return b;
  }
  function renderDock(){
    const D=S.D, dock=q('#dock'), w=myWon(), wt=myWait(), so=soldOut();
    const key=[w?'W'+w.code:'',wt?'T'+wt.code+wt.status:'',so?'S':''].join('|');
    if(key===S.dockKey) return; S.dockKey=key; dock.innerHTML='';
    if(w){
      const saved=D.start_price-w.paid, b=mk('div','box b-ok');
      b.appendChild(mk('span',null,'🎉 مبروك '+w.nick+'! ثبّتَّ سعرك')); b.appendChild(mk('span','big',w.paid+' ريال'));
      b.appendChild(mk('span',null,'كود الحجز '+w.code+' • ترتيبك #'+w.rank+' من '+D.stock+(saved>0?' • وفّرت '+saved+' ريال':'')));
      dock.appendChild(b);
      const env=mk('button','env','✉️ المس لتفتح هديتك'); env.type='button'; env.setAttribute('data-l','variable');
      env.onclick=()=>{ if(S.lens||env.classList.contains('open')) return; env.classList.add('open'); vib(30); env.textContent=w.reward.label+'  •  '+w.reward.code; };
      dock.appendChild(env);
      dock.appendChild(mk('div','odds','احتمالات الهدايا: '+S.lastData.odds.map(o=>o.pct+'% '+o.label.replace(/^\S+\s/,'')).join(' | ')));
      const msg=['⚡ *حجز مؤكد من لقطة+*','• العرض: *'+D.title+'*','• اللقب: *'+w.nick+'*','• السعر المثبّت: *'+w.paid+' ريال*','• كود الحجز: *'+w.code+'*','• الهدية: *'+w.reward.label+'* ('+w.reward.code+')'].join('\n');
      const a=mk('a','wa','📲 أرسل الحجز عبر واتساب'); a.href='https://wa.me/'+S.lastData.phone+'?text='+encodeURIComponent(msg); a.target='_blank'; a.rel='noopener'; a.setAttribute('data-l','peak'); dock.appendChild(a);
    } else if(wt){
      const b=mk('div','box b-wait'); b.id='waitbox'; b.setAttribute('data-l','commit'); dock.appendChild(b);
      const c=mk('button','mini','إلغاء طلبي'); c.type='button'; c.onclick=()=>{ S.busy=true; S.dockKey=''; S.api.cancel({code:wt.code,nonce:rnd()+Date.now()}); }; dock.appendChild(c);
      dock.appendChild(mk('div','hint','اسحب أيقونتك على السلّم لتغيير دورك، أو اقفز الآن:'));
      const h=holdBtn(''); h.querySelector('span').id='holdtxt'; dock.appendChild(h);
    } else if(so){
      const b=mk('div','box b-end'); b.appendChild(mk('span',null,'🔒 نفدت الكمية في هذه الجولة'));
      const cl=S.lastData.clearing; if(cl!=null){ b.appendChild(mk('span','big',cl+' ريال')); b.appendChild(mk('span',null,'السعر الذي كشفته الجولة (آخر من اشترى)')); }
      dock.appendChild(b);
    } else {
      const h=holdBtn(''); h.querySelector('span').id='holdtxt'; dock.appendChild(h);
      dock.appendChild(mk('div','hint','اضغط مطولاً للقفز الآن • أو اسحب على السلّم لتحدد الدور الذي تنزل عنده'));
    }
  }

  function tick(force){
    const D=S.D; if(!D||!root.isConnected||!S.car) return; const t=now(), p=priceAt(D,t), so=soldOut();
    S.carPr.textContent=so?'نفدت':p; S.car.style.top=yOf(p)+'px'; S.pastEl.style.height=yOf(p)+'px';
    const into=(t-D.start_ts)>0?((t-D.start_ts)%D.step_sec):0;
    S.carBar.style.width=(p<=D.floor_price?100:Math.max(0,100*(1-into/D.step_sec)))+'%';
    rail.querySelectorAll('.av').forEach(a=>{ if(a.dataset.st==='waiting' && +a.dataset.trig<=t) a.classList.add('w'); });
    const hb=q('#holdtxt'); if(hb) hb.textContent='اقفز الآن بـ '+p+' ريال';
    const wt=myWait(), wb=q('#waitbox');
    if(wt&&wb){ wb.textContent=(wt.status==='outside'
      ?'⚠️ لا مقعد لك حالياً: قبلك '+(wt.rank-1)+' طلبات تملأ المقاعد. حرّك أيقونتك لدور أعلى.'
      :'⏳ طلبك ينتظر عند '+priceAt(D,wt.trigger)+' ر.س • ينفّذ تلقائياً بعد '+mmss(wt.trigger-t)+' • ترتيبك #'+wt.rank+' من '+D.stock); }
    if(force||!S._tk||t-S._tk>5){ S._tk=t; drawTicker(); }
  }

  function celebrate(){
    const c=q('#conf'); c.innerHTML=''; const cols=['#d7ff3a','#ffb020','#ff5a4e','#38bdf8','#fff'];
    for(let i=0;i<34;i++){ const e=mk('i'); e.style.left=Math.random()*100+'%'; e.style.background=cols[i%5]; e.style.animationDelay=Math.random()*.5+'s'; c.appendChild(e); }
    vib([40,40,90]); setTimeout(()=>{ c.innerHTML=''; },3200);
  }

  S.update=function(data){
    S.lastData=data; S.D=data.drop; S.orders=data.orders; S.me=data.me; S.off=data.now-Date.now()/1000; S.busy=false;
    if(data.sid_seen!==S.sid && !S.sidSent){ S.sidSent=true; S.api.sid(S.sid); }
    if(data.sid_seen===S.sid) S.sidSent=false;
    q('#ttl').textContent=S.D.title;
    q('#sub').textContent=S.D.subtitle+(S.D.orig_price?' • السعر المعتاد (من التاجر): '+S.D.orig_price+' ر.س':'');
    if(data.flash && data.flash.id!==S.flash){ S.flash=data.flash.id; toast(data.flash.msg,null,3200); }
    if(!S.drag && !S.pending) layout();
    drawSeats(); renderDock();
    const w=myWon(); if(w && !S.seen[w.code]){ S.seen[w.code]=1; try{ localStorage.setItem('lq_seen',JSON.stringify(S.seen)); }catch(e){} celebrate(); }
    tick(true);
  };
  S.timer=setInterval(()=>{ if(!root.isConnected){ clearInterval(S.timer); return; } tick(false); },250);
  return S;
}

export default function(component){
  const {data,parentElement,setTriggerValue,setStateValue}=component;
  let S=parentElement.__lq;
  if(!S){ S=parentElement.__lq=init(parentElement); }
  S.api={ order:v=>setTriggerValue('order',v), cancel:v=>setTriggerValue('cancel',v), sid:v=>setStateValue('sid',v) };
  S.update(data);
}
"""

lift = st.components.v2.component("laqta_lift", html=LIFT_HTML, css=LIFT_CSS, js=LIFT_JS)


def _frag(**kw):
    f = getattr(st, "fragment", None)
    return f(**kw) if f else (lambda fn: fn)


@_frag(run_every=2)
def arena():
    ss = st.session_state
    sid = ss.get("sid")
    res = lift(data=build_data(sid), key="lift", on_order_change=lambda: None,
               on_cancel_change=lambda: None, on_sid_change=lambda: None)
    changed = False
    new_sid = res.sid
    if isinstance(new_sid, str) and SID_RE.match(new_sid) and new_sid != sid:
        ss["sid"] = sid = new_sid
        changed = True
    ss["flash"] = None
    o = res.order
    if sid and isinstance(o, dict) and o.get("nonce") and o.get("nonce") != ss.get("last_order_nonce"):
        ss["last_order_nonce"] = o["nonce"]
        kind, target = o.get("kind"), o.get("target")
        if kind == "now" or (kind == "target" and isinstance(target, (int, float))):
            err = place_order(sid, kind, int(target) if kind == "target" else None, replace=True)
            if err:
                ss["flash"] = {"id": uuid.uuid4().hex[:6], "msg": err}
        changed = True
    c = res.cancel
    if sid and isinstance(c, dict) and c.get("nonce") and c.get("nonce") != ss.get("last_cancel_nonce"):
        ss["last_cancel_nonce"] = c["nonce"]
        cancel_order(sid, str(c.get("code", "")))
        changed = True
    if changed:
        st.rerun(scope="fragment")


arena()

with st.expander("📖 دليل سريع"):
    st.markdown(
        "- **السعر مصعد ينزل**؛ كل دور سعر. الكمية محدودة، والأسبق يفوز.\n"
        "- **اقفز الآن:** اضغط مطولاً على الزر الكبير (لحظة التزام قصيرة بدل نافذة تأكيد).\n"
        "- **حدّد دورك:** اسحب إصبعك على السلّم حتى السعر الذي تريده ثم ارفعه. لديك 2.5 ثانية للتراجع.\n"
        "- **المنطقة المخططة بالأحمر:** لا مقاعد فيها بحسب الطلبات الحالية. خفّض دورك بحذر.\n"
        "- **المجهر 🔬:** شغّله ثم المس أي عنصر لتعرف المبدأ النفسي/التجاري خلفه.\n"
        "- الدفع والتسليم عبر واتساب مع التاجر. كود حجزك موقّع ولا يمكن تزويره.")


# ==============================================================================
# 3. لوحة التاجر + تحليل الجولة
# ==============================================================================
def _toggle_delivered(code):
    with shared["lock"]:
        for o in shared["drop"]["orders"]:
            if o["code"] == code:
                o["delivered"] = bool(st.session_state.get(f"dl_{code}"))
        save_db()


st.session_state.setdefault("adm", False)
st.session_state.setdefault("adm_fail", 0)
st.session_state.setdefault("adm_lock", 0.0)
d0 = shared["drop"]

with st.expander("🎛️ لوحة التاجر"):
    if not st.session_state["adm"]:
        locked = time.time() < st.session_state["adm_lock"]
        with st.form("adm_login", clear_on_submit=True):
            pin = st.text_input("رمز الإدارة", type="password")
            if st.form_submit_button("فتح"):
                if locked:
                    st.error("محاولات كثيرة، انتظر دقيقة.")
                elif hmac.compare_digest(pin.strip().encode(), ADMIN_PIN.encode()):
                    st.session_state["adm"] = True
                    st.session_state["adm_fail"] = 0
                    st.rerun()
                else:
                    st.session_state["adm_fail"] += 1
                    if st.session_state["adm_fail"] >= 3:
                        st.session_state["adm_lock"] = time.time() + 60
                        st.session_state["adm_fail"] = 0
                    st.error("رمز غير صحيح")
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
            ss_ = c.number_input("ينزل كل (ثانية)", 3, 3600, int(d0["step_sec"]))
            sk = e.number_input("الكمية", 1, 500, int(d0["stock"]))
            og = st.number_input("السعر المعتاد (0 = لا يظهر)", 0, 10000, int(d0.get("orig_price") or 0))
            if st.form_submit_button("🚀 إطلاق جولة جديدة"):
                if fp >= sp:
                    st.error("الأرضية لازم تكون أقل من سعر البداية.")
                else:
                    launch(dict(title=t_in.strip() or "عرض", subtitle=s_in.strip(), start_price=int(sp),
                                floor_price=int(fp), step_sar=1, step_sec=int(ss_), stock=int(sk), orig_price=int(og)))
        rr, wn = settle(d0, time.time())
        won_rows = [(o, rr[o["code"]]) for o in d0["orders"] if rr[o["code"]]["status"] == "won"]
        st.markdown(f"**📊 تحليل الجولة** — مباع {wn} من {d0['stock']} • طلبات {len(d0['orders'])}")
        if won_rows:
            paid = [r["paid"] for _, r in won_rows]
            clear_p = min(paid)
            t_sell = max(r["trigger"] for _, r in won_rows) - d0["start_ts"]
            st.markdown(f"- **السعر الذي كشفته الجولة:** {clear_p} ريال • المتوسط: {sum(paid) / len(paid):.1f} • الزمن حتى البيع: {fmt_dur(t_sell)}")
            sug_start, sug_floor = math.ceil(clear_p * 1.25), max(1, math.floor(clear_p * 0.9))
            st.caption(f"قاعدة تقريبية للجولة القادمة (ليست قانوناً): ابدأ من {sug_start} وأرضية {sug_floor}، "
                       f"لأن السوق انتهى قرب {clear_p}.")
            if st.button("طبّق الاقتراح كجولة جديدة"):
                launch(dict(title=d0["title"], subtitle=d0["subtitle"], start_price=sug_start, floor_price=sug_floor,
                            step_sar=1, step_sec=d0["step_sec"], stock=d0["stock"], orig_price=d0.get("orig_price", 0)))
        else:
            st.caption("لم يُبَع شيء بعد: التحليل يظهر بعد أول عملية بيع.")
        st.markdown("**🔎 تحقق من كود عميل**")
        vc = st.text_input("الكود", key="vc").strip().upper()
        if vc:
            o = next((x for x in d0["orders"] if x["code"] == vc), None)
            if o and hmac.compare_digest(sign_code(d0["drop_id"], o["n"], _nick(o)), vc):
                st.success(f"كود صحيح ✓ — {_nick(o)} — {rr[vc]['status']} — {rr[vc]['paid'] or '-'} ريال")
                st.checkbox("تم التسليم", value=o["delivered"], key=f"dl_{vc}", on_change=_toggle_delivered, args=(vc,))
            else:
                st.error("كود غير موجود أو غير صالح في هذه الجولة.")
        if d0["orders"]:
            st.table([{"الكود": o["code"], "اللقب": _nick(o), "النوع": "الآن" if o["kind"] == "now" else f"عند {o['target']}",
                       "الحالة": rr[o["code"]]["status"], "السعر": rr[o["code"]]["paid"] or "-",
                       "سُلّم": "✓" if o["delivered"] else ""} for o in d0["orders"]])
        st.download_button("⬇️ نسخة احتياطية JSON", json.dumps(d0, ensure_ascii=False, indent=1),
                           file_name="laqta_plus_backup.json")
        if st.button("خروج من لوحة التاجر"):
            st.session_state["adm"] = False
            st.rerun()
