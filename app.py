# -*- coding: utf-8 -*-
"""
البيع المتجول والتجزئة — منتجات حماية السيارة
تطبيق Streamlit عربي (RTL) بواجهة إبهام واحد، يقيس الزمن والمواقع تلقائياً.
التشغيل:  streamlit run retail_app.py
"""
import copy
import csv
import html
import io
import json
import os
import re
import threading
import time
import urllib.parse
import uuid
from datetime import datetime, timedelta, timezone

import streamlit as st

# ───────────────────────── ثوابت ─────────────────────────
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "retail_telemetry.json")
TZ = timezone(timedelta(hours=3))  # توقيت السعودية
MAX_UNDO = 20
SUNK_MIN = 45          # دقائق بدون أي بيعة في الموقع
FUEL_LIMIT = 0.15      # 15% من المبيعات
PRESET_SPOTS = ["مغسلة سيارات", "مواقف بادل", "مول تجاري", "مواقف عامة"]
REASONS = ["غالي", "ما أحتاجه", "لا يوجد كاش"]
_LOCK = threading.Lock()

DEFAULT_STATE = {
    "settings": {
        "capital": 300.0,
        "pkg_price": 60.0,
        "piece_price": 20.0,
        "partner_pct": 40.0,
        "pkgs_total": 10,
        "pieces_per_pkg": 4,
        "products": ["منتج 1", "منتج 2", "منتج 3"],
        "phone": "",
    },
    "events": [],
    "visits": [],
    "current": None,   # {"visit": id, "spot": name}
    "transit": None,   # {"left_ts": ts, "from": name}
    "spots": [],       # مواقف أضافها المستخدم
    "undo": [],
}


# ───────────────────────── التخزين الدائم ─────────────────────────
def _read_unlocked():
    state = copy.deepcopy(DEFAULT_STATE)
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for k, v in data.items():
                if k == "settings" and isinstance(v, dict):
                    state["settings"].update(v)
                else:
                    state[k] = v
        except (ValueError, OSError):
            try:  # ملف تالف: نحتفظ بنسخة ولا نخسر شيئاً
                os.replace(DATA_FILE, DATA_FILE + ".corrupt")
            except OSError:
                pass
    return state


def _write_unlocked(state):
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, DATA_FILE)


def load_state():
    with _LOCK:
        return _read_unlocked()


def mutate(fn, snapshot=True):
    """يقرأ الحالة، يسجل لقطة تراجع، ينفذ التعديل ويحفظ ذرياً."""
    with _LOCK:
        s = _read_unlocked()
        if snapshot:
            snap = {k: copy.deepcopy(s[k]) for k in ("events", "visits", "current", "transit", "spots")}
            s["undo"].append(snap)
            s["undo"] = s["undo"][-MAX_UNDO:]
        result = fn(s)
        _write_unlocked(s)
        return result


# ───────────────────────── أدوات مساعدة ─────────────────────────
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫،", "01234567890123456789.,")


def now_ts():
    return time.time()


def fmt_dur(sec):
    if sec is None:
        return "—"
    sec = max(0, int(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}س {m:02d}د"
    return f"{m}د {s:02d}ث"


def fmt_num(x):
    if x is None:
        return "—"
    x = round(float(x), 1)
    return f"{x:,.0f}" if abs(x - round(x)) < 0.05 else f"{x:,.1f}"


def fmt_clock(ts):
    return datetime.fromtimestamp(ts, TZ).strftime("%H:%M:%S")


def esc(x):
    return html.escape(str(x))


def flash(msg):
    st.session_state["_flash"] = msg


# ───────────────────────── المحرك الحسابي ─────────────────────────
def sales_events(s):
    return [e for e in s["events"] if e["type"] in ("pkg", "piece")]


def compute(s, now=None):
    now = now or now_ts()
    st_ = s["settings"]
    ev = s["events"]
    sales = sales_events(s)
    rejects = [e for e in ev if e["type"] == "reject"]
    fuel = sum(e["amount"] for e in ev if e["type"] == "fuel")
    revenue = sum(e["amount"] for e in sales)
    pkgs_sold = sum(e["qty"] for e in ev if e["type"] == "pkg")
    pieces_sold = sum(e["qty"] for e in ev if e["type"] == "piece")
    ppk = max(1, int(st_["pieces_per_pkg"]))
    total_pieces = int(st_["pkgs_total"]) * ppk
    rem_pieces = total_pieces - pkgs_sold * ppk - pieces_sold
    rem_pkgs, rem_loose = divmod(max(rem_pieces, 0), ppk)
    tx = len(sales)
    offers = tx + len(rejects)
    conv = (tx / offers * 100) if offers else None

    gaps = [e["gap"] for e in sales if e.get("gap") is not None]
    avg_gap = sum(gaps) / len(gaps) if gaps else None

    # الزمن
    visits = s["visits"]
    transit_sec = sum(v.get("transit_sec") or 0 for v in visits)
    if s["transit"]:
        transit_sec += now - s["transit"]["left_ts"]
    active_sec = sum(((v["end"] or now) - v["start"]) for v in visits)
    stamps = [v["start"] for v in visits] + [e["ts"] for e in ev]
    start_ts = min(stamps) if stamps else None
    live = bool(s["current"] or s["transit"])
    ends = [v["end"] for v in visits if v["end"]] + [e["ts"] for e in ev]
    end_ts = now if live else (max(ends) if ends else None)
    total_hours = ((end_ts - start_ts) / 3600) if start_ts and end_ts else 0
    yield_hr = ((revenue - fuel) / total_hours) if total_hours > 0.01 else None
    active_hours = active_sec / 3600
    active_rate = (revenue / active_hours) if active_hours > 0.01 else None
    transit_hours = transit_sec / 3600
    wasted = (transit_hours * active_rate) if active_rate else None
    transit_pct = (transit_sec / (transit_sec + active_sec) * 100) if (transit_sec + active_sec) > 0 else None

    # توزيع المنتجات
    prod_count = {p: 0 for p in st_["products"]}
    for e in ev:
        if e["type"] == "piece" and e.get("product"):
            prod_count[e["product"]] = prod_count.get(e["product"], 0) + e["qty"]

    # المواقع
    spots = {}
    for v in visits:
        d = spots.setdefault(v["spot"], {"sec": 0, "rev": 0.0, "cost": 0.0, "tx": 0, "rej": 0, "gaps": []})
        d["sec"] += (v["end"] or now) - v["start"]
    for e in ev:
        name = e.get("spot") or "بدون موقع"
        d = spots.setdefault(name, {"sec": 0, "rev": 0.0, "cost": 0.0, "tx": 0, "rej": 0, "gaps": []})
        if e["type"] in ("pkg", "piece"):
            d["rev"] += e["amount"]
            d["tx"] += 1
            if e.get("gap") is not None:
                d["gaps"].append(e["gap"])
        elif e["type"] == "reject":
            d["rej"] += 1
        elif e["type"] == "fuel":
            d["cost"] += e["amount"]
    board = []
    for name, d in spots.items():
        hrs = d["sec"] / 3600
        net = d["rev"] - d["cost"]
        offers_s = d["tx"] + d["rej"]
        board.append({
            "spot": name,
            "hours": hrs,
            "net": net,
            "per_hr": (net / hrs) if hrs > 0.01 else None,
            "avg_gap": (sum(d["gaps"]) / len(d["gaps"])) if d["gaps"] else None,
            "close": (d["tx"] / offers_s * 100) if offers_s else None,
            "tx": d["tx"],
            "rev": d["rev"],
        })
    board.sort(key=lambda r: (r["per_hr"] is None, -(r["per_hr"] or 0)))
    with_gap = [r for r in board if r["avg_gap"] is not None]
    if with_gap:
        fastest = min(with_gap, key=lambda r: r["avg_gap"])["spot"]
    else:
        ranked = [r for r in board if r["per_hr"] is not None]
        fastest = ranked[0]["spot"] if ranked else None

    wf = waterfall(revenue, fuel, st_)
    return {
        "revenue": revenue, "fuel": fuel, "tx": tx, "rejects": len(rejects), "conv": conv,
        "pkgs_sold": pkgs_sold, "pieces_sold": pieces_sold, "rem_pieces": rem_pieces,
        "rem_pkgs": rem_pkgs, "rem_loose": rem_loose, "avg_gap": avg_gap, "gaps": gaps,
        "transit_sec": transit_sec, "active_sec": active_sec, "transit_pct": transit_pct,
        "wasted": wasted, "yield_hr": yield_hr, "total_hours": total_hours,
        "prod_count": prod_count, "board": board, "fastest": fastest, "wf": wf,
    }


def waterfall(revenue, fuel, st_):
    cap = float(st_["capital"])
    part_pct = float(st_["partner_pct"])
    f_pct = 100 - part_pct
    step1 = min(revenue, cap)
    step2 = min(revenue - step1, fuel)
    profit = max(revenue - cap - fuel, 0.0)
    f_share = profit * f_pct / 100
    p_share = profit * part_pct / 100
    return {
        "cap_back": step1, "fuel_back": step2, "profit": profit,
        "deficit": max(cap + fuel - revenue, 0.0),
        "f_pct": f_pct, "p_pct": part_pct,
        "f_share": f_share, "p_share": p_share,
        "faris_total": step1 + step2 + f_share, "partner_total": p_share,
    }


def pace_state(sales):
    """🔥 تتسارع أم ❄️ تتباطأ: آخر فاصل مقابل متوسط ما قبله."""
    gaps = [e["gap"] for e in sales if e.get("gap") is not None]
    if len(gaps) < 2:
        return None
    last = gaps[-1]
    prev = sum(gaps[:-1]) / len(gaps[:-1])
    return "fast" if last <= prev else "slow"


# ───────────────────────── العمليات (callbacks) ─────────────────────────
def _new_event(s, etype, qty=0, amount=0.0, product=None, reason=None):
    ts = now_ts()
    spot = s["current"]["spot"] if s["current"] else "بدون موقع"
    visit = s["current"]["visit"] if s["current"] else None
    gap = None
    if etype in ("pkg", "piece"):
        prev = [e for e in s["events"] if e["type"] in ("pkg", "piece")]
        if prev:
            gap = ts - prev[-1]["ts"]
    ev = {"id": uuid.uuid4().hex[:8], "ts": ts, "type": etype, "qty": qty, "amount": float(amount),
          "product": product, "reason": reason, "spot": spot, "visit": visit, "gap": gap}
    s["events"].append(ev)
    return ev


def cur_product():
    return st.session_state.get("prod")


def act_sale_pkg(qty=1, amount=None):
    def fn(s):
        price = amount if amount is not None else s["settings"]["pkg_price"] * qty
        _new_event(s, "pkg", qty, price)
    mutate(fn)
    flash("✅ بكج مباع")


def act_sale_piece(qty=1, amount=None, product=None):
    prod = product or cur_product()

    def fn(s):
        if prod not in s["settings"]["products"]:
            p = s["settings"]["products"][0]
        else:
            p = prod
        price = amount if amount is not None else s["settings"]["piece_price"] * qty
        _new_event(s, "piece", qty, price, product=p)
    mutate(fn)
    flash("✅ قطعة مباعة")


def act_reject(reason=None):
    mutate(lambda s: _new_event(s, "reject", reason=reason or "—"))
    flash("👋 سُجّل الرفض")


def act_fuel(amount):
    if amount and amount > 0:
        mutate(lambda s: _new_event(s, "fuel", amount=amount))
        flash(f"⛽ +{fmt_num(amount)} ريال")


def act_fuel_custom():
    v = st.session_state.get("fuel_custom") or 0
    act_fuel(float(v))
    st.session_state["fuel_custom"] = 0.0


def act_start_spot():
    typed = (st.session_state.get("spot_typed") or "").strip()
    name = typed or st.session_state.get("spot_pick") or PRESET_SPOTS[0]
    now = now_ts()

    def fn(s):
        if s["current"]:  # إنهاء الموقع السابق تلقائياً
            for v in s["visits"]:
                if v["id"] == s["current"]["visit"] and v["end"] is None:
                    v["end"] = now
            s["transit"] = {"left_ts": now, "from": s["current"]["spot"]}
            s["current"] = None
        transit_sec = None
        if s["transit"]:
            transit_sec = now - s["transit"]["left_ts"]
        vid = uuid.uuid4().hex[:8]
        s["visits"].append({
            "id": vid, "spot": name, "start": now, "end": None,
            "transit_sec": transit_sec, "from": (s["transit"] or {}).get("from"),
        })
        s["transit"] = None
        s["current"] = {"visit": vid, "spot": name}
        if name not in PRESET_SPOTS and name not in s["spots"]:
            s["spots"].append(name)
    mutate(fn)
    st.session_state["spot_typed"] = ""
    flash(f"📍 بدأ البيع: {name}")


def act_leave_spot():
    now = now_ts()

    def fn(s):
        if not s["current"]:
            return
        for v in s["visits"]:
            if v["id"] == s["current"]["visit"] and v["end"] is None:
                v["end"] = now
        s["transit"] = {"left_ts": now, "from": s["current"]["spot"]}
        s["current"] = None
    mutate(fn)
    flash("🚗 بدأ التنقل")


def act_undo():
    def fn(s):
        if not s["undo"]:
            return False
        snap = s["undo"].pop()
        for k, v in snap.items():
            s[k] = v
        return True
    ok = mutate(fn, snapshot=False)
    flash("↩️ تم التراجع" if ok else "لا يوجد ما يُتراجع عنه")


def act_reset():
    if not st.session_state.get("confirm_reset"):
        flash("فعّل خانة التأكيد أولاً")
        return

    def fn(s):
        s["events"], s["visits"], s["current"], s["transit"] = [], [], None, None
    mutate(fn)
    st.session_state["confirm_reset"] = False
    flash("🧹 تم تصفير البيانات (يمكن التراجع)")


def set_setting(key, widget_key, cast=float):
    def cb():
        val = st.session_state.get(widget_key)
        if val is None:
            return

        def fn(s):
            s["settings"][key] = cast(val)
        mutate(fn, snapshot=False)
    return cb


def set_products():
    names = [(st.session_state.get(f"pname_{i}") or "").strip() or f"منتج {i + 1}" for i in range(3)]

    def fn(s):
        s["settings"]["products"] = names
    mutate(fn, snapshot=False)


def set_phone():
    ph = re.sub(r"\D", "", (st.session_state.get("phone_in") or "").translate(AR_DIGITS))
    mutate(lambda s: s["settings"].__setitem__("phone", ph), snapshot=False)


# ───────────────────────── الأوامر النصية الذكية ─────────────────────────
def norm_ar(t):
    t = t.translate(AR_DIGITS).lower()
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ة", "ه"), ("ى", "ي")):
        t = t.replace(a, b)
    return re.sub(r"[ً-ْـ]", "", t)


def parse_command(text, s):
    """يعيد (نوع، تفاصيل) أو None."""
    t = norm_ar(text.strip())
    if not t:
        return None
    products = s["settings"]["products"]

    # المنتج: «منتج 2» أو اسمه
    prod = None
    m = re.search(r"منتج\s*([123])", t)
    if m:
        prod = products[int(m.group(1)) - 1]
        t = t.replace(m.group(0), " ")
    else:
        for p in products:
            pn = norm_ar(p)
            if pn and pn in t:
                prod = p
                t = t.replace(pn, " ")
                break
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t)]

    if any(k in t for k in ("بنزين", "وقود", "موقف", "مواقف", "باركن")):
        return ("fuel", nums[0]) if nums else None
    if any(k in t for k in ("رفض", "لم يشتر", "ما اشتر", "غالي", "كاش", "احتاج")):
        reason = "غالي" if "غالي" in t else "لا يوجد كاش" if "كاش" in t else "ما أحتاجه" if "احتاج" in t else "—"
        return ("reject", reason)

    def qty_price(word_qty, default_unit):
        qty = word_qty
        amount = None
        if len(nums) >= 2:
            qty, amount = max(1, int(nums[0])), nums[-1]
        elif len(nums) == 1:
            n = nums[0]
            if word_qty == 1 and n <= 10 and n == int(n):
                qty = int(n)          # «3 قطع» = كمية بسعر افتراضي
            else:
                amount = n            # «بكج 65» = سعر
        return qty, (amount if amount is not None else default_unit * qty)

    if any(k in t for k in ("بكج", "باكج", "باكيج", "package")):
        wq = 2 if re.search(r"(بكجين|بكجان|باكجين|باكجان)", t) else 1
        qty, amt = qty_price(wq, s["settings"]["pkg_price"])
        return ("pkg", (qty, amt))
    if any(k in t for k in ("قطع", "حبه", "حبات", "piece")):
        wq = 2 if re.search(r"(قطعتين|قطعتان|حبتين)", t) else 1
        qty, amt = qty_price(wq, s["settings"]["piece_price"])
        return ("piece", (qty, amt, prod))
    return None


def run_command():
    text = st.session_state.get("cmd", "")
    st.session_state["cmd"] = ""
    if not text.strip():
        return
    s = load_state()
    res = parse_command(text, s)
    if not res:
        flash("❓ لم أفهم الأمر — جرّب: بكج 65 / قطعتين 35 / بنزين 25")
        return
    kind, d = res
    if kind == "pkg":
        act_sale_pkg(d[0], d[1])
    elif kind == "piece":
        act_sale_piece(d[0], d[1], d[2])
    elif kind == "reject":
        act_reject(d)
    elif kind == "fuel":
        act_fuel(d)


# ───────────────────────── التقرير وواتساب ─────────────────────────
def build_report(s, c):
    wf, stt = c["wf"], s["settings"]
    best = c["fastest"] or "—"
    lines = [
        "📊 *تقرير البيع المتجول — حماية السيارة*",
        f"💰 إجمالي المبيعات: {fmt_num(c['revenue'])} ريال ({c['tx']} عملية)",
        f"📦 المتبقي: {c['rem_pkgs']} بكج + {c['rem_loose']} قطعة (من {stt['pkgs_total']} بكجات)",
        f"🎯 معدل التحويل: {fmt_num(c['conv']) + '%' if c['conv'] is not None else '—'} "
        f"({c['tx']} شراء / {c['rejects']} رفض)",
        f"🏆 أسرع موقع في البيع: {best}",
        f"⏱️ متوسط الزمن بين البيعات: {fmt_dur(c['avg_gap'])}",
        f"📈 صافي العائد/ساعة (بعد البنزين): {fmt_num(c['yield_hr'])} ريال",
        f"🚗 زمن التنقل: {fmt_dur(c['transit_sec'])} | ⛽ بنزين ومواقف: {fmt_num(c['fuel'])} ريال",
        "",
        "🤝 *تصفية الشراكة*",
        f"1) رأس المال لفارس: {fmt_num(wf['cap_back'])} ريال",
        f"2) البنزين لفارس: {fmt_num(wf['fuel_back'])} ريال",
        f"3) صافي الربح: {fmt_num(wf['profit'])} ريال",
        f"   • فارس ({fmt_num(wf['f_pct'])}%): {fmt_num(wf['f_share'])} ريال",
        f"   • الشريك ({fmt_num(wf['p_pct'])}%): {fmt_num(wf['p_share'])} ريال",
        "",
        f"✅ المستحق لفارس: {fmt_num(wf['faris_total'])} ريال",
        f"✅ المستحق للشريك: {fmt_num(wf['partner_total'])} ريال",
    ]
    if wf["deficit"] > 0:
        lines.append(f"⚠️ لم يُسترد بعد: {fmt_num(wf['deficit'])} ريال")
    return "\n".join(lines)


def whatsapp_url(s, msg):
    base = "https://wa.me/" + (s["settings"].get("phone") or "")
    return base + "?text=" + urllib.parse.quote(msg)


def csv_bytes(rows, header):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def events_csv(s):
    tname = {"pkg": "بيع بكج", "piece": "بيع قطعة", "reject": "رفض", "fuel": "بنزين/مواقف"}
    rows = [[datetime.fromtimestamp(e["ts"], TZ).strftime("%Y-%m-%d %H:%M:%S"), tname.get(e["type"], e["type"]),
             e["qty"], e["amount"], e.get("product") or "", e.get("reason") or "", e.get("spot") or "",
             round(e["gap"]) if e.get("gap") is not None else ""] for e in s["events"]]
    return csv_bytes(rows, ["الوقت", "النوع", "الكمية", "المبلغ", "المنتج", "السبب", "الموقع", "ثواني منذ البيعة السابقة"])


def visits_csv(s):
    def f(ts):
        return datetime.fromtimestamp(ts, TZ).strftime("%Y-%m-%d %H:%M:%S") if ts else ""
    rows = [[v["spot"], f(v["start"]), f(v["end"]),
             round(((v["end"] or now_ts()) - v["start"]) / 60, 1),
             round((v.get("transit_sec") or 0) / 60, 1)] for v in s["visits"]]
    return csv_bytes(rows, ["الموقع", "الوصول", "المغادرة", "دقائق البقاء", "دقائق التنقل قبله"])


# ───────────────────────── التصميم ─────────────────────────
CSS = """
<style>
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
  background:#0b0f19 !important; color:#e8ecf5; direction:rtl;
  font-family:'Segoe UI','Noto Sans Arabic',Tahoma,Arial,sans-serif;
}
[data-testid="stHeader"], footer, #MainMenu {display:none !important;}
.block-container {max-width:420px !important; padding:.6rem .7rem 5rem !important; margin:auto;}
* {direction:rtl;}
h1,h2,h3,h4 {color:#fff !important; text-align:right; margin:.4rem 0 .3rem !important;}
p, label, span, div {text-align:right;}
.stButton > button, .stDownloadButton > button {
  width:100%; height:56px; border-radius:14px; font-size:1.02rem; font-weight:700;
  background:#1a2236; color:#e8ecf5; border:1px solid #2a3552; transition:transform .06s;
}
.stButton > button:active {transform:scale(.97);}
.stButton > button:hover {border-color:#4f7cff; color:#fff;}
.st-key-b_pkg button {background:linear-gradient(135deg,#0fa968,#12c27a); border:none; color:#04140c; height:64px; font-size:1.15rem;}
.st-key-b_piece button {background:linear-gradient(135deg,#2f6bff,#4f8cff); border:none; color:#fff;}
.st-key-b_start button {background:#12c27a; color:#04140c; border:none;}
.st-key-b_leave button {background:#f59e0b; color:#1a1100; border:none;}
.st-key-b_rej button {background:#3a1f28; border:1px solid #7a2e44; color:#ffb3c4;}
.st-key-b_undo button {background:#222a3f; color:#cfd6ea; height:48px;}
.st-key-b_rg button, .st-key-b_rm button, .st-key-b_rk button {height:44px; font-size:.85rem; background:#2a1a22; border:1px solid #6b2a40; color:#ffc6d3;}
.st-key-b_f20 button, .st-key-b_f30 button, .st-key-b_fc button {background:#2a2412; border:1px solid #6e5a1a; color:#ffe08a;}
.card {background:#121a2c; border:1px solid #223050; border-radius:16px; padding:12px 14px; margin:8px 0;}
.card h4 {margin:0 0 6px !important; font-size:.95rem; color:#9fb0d6 !important; font-weight:600;}
.big {font-size:1.7rem; font-weight:800; color:#fff; line-height:1.2;}
.mut {color:#8b97b5; font-size:.8rem;}
.kpis {display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin:6px 0;}
.kpi {background:#121a2c; border:1px solid #223050; border-radius:12px; padding:8px 6px; text-align:center;}
.kpi b {display:block; font-size:1.15rem; color:#fff;} .kpi span {font-size:.7rem; color:#8b97b5;}
.bar {height:16px; background:#1b2540; border-radius:99px; overflow:hidden; margin:6px 0;}
.bar > i {display:block; height:100%; background:linear-gradient(90deg,#f59e0b,#12c27a); border-radius:99px;}
.bar.prod > i {background:#4f8cff;}
.alert {border-radius:12px; padding:10px 12px; margin:6px 0; font-weight:600; font-size:.9rem;}
.alert.red {background:#3a1620; border:1px solid #b3314f; color:#ffc2cf;}
.alert.amber {background:#38290a; border:1px solid #b9801a; color:#ffe2a1;}
.alert.green {background:#0c2e22; border:1px solid #12805a; color:#a8f0d1;}
.live {display:flex; justify-content:space-between; gap:8px;}
.timer {font-size:1.5rem; font-weight:800; font-variant-numeric:tabular-nums; direction:ltr; text-align:right;}
.anchor {text-align:center; padding:16px;}
.anchor .old {font-size:1.6rem; color:#ff7a8f; text-decoration:line-through; font-weight:700;}
.anchor .new {font-size:3rem; color:#2be39a; font-weight:900; line-height:1.1;}
.wa {display:block; text-align:center; background:#25d366; color:#06210f !important; font-weight:800;
  font-size:1.05rem; padding:16px 10px; border-radius:14px; text-decoration:none !important; margin:8px 0;}
table.t {width:100%; border-collapse:collapse; font-size:.78rem;}
table.t th {color:#8b97b5; font-weight:600; padding:4px 2px; border-bottom:1px solid #223050;}
table.t td {padding:6px 2px; border-bottom:1px solid #18213a; text-align:center;}
.stTabs [data-baseweb="tab-list"] {gap:0; overflow-x:auto;}
.stTabs [data-baseweb="tab"] {padding:8px 9px; font-size:.82rem; color:#8b97b5;}
.stTabs [aria-selected="true"] {color:#fff !important;}
input, textarea, [data-baseweb="select"] > div {background:#121a2c !important; color:#fff !important; border-radius:12px !important;}
[data-testid="stNumberInput"] input {text-align:center;}
div[role="radiogroup"] {gap:6px; flex-wrap:wrap;}
</style>
"""


def card(title, body):
    return f"<div class='card'><h4>{title}</h4>{body}</div>"


# ───────────────────────── مكونات الواجهة ─────────────────────────
def live_panel():
    """بطاقة حية: الموقع، المؤقتات، وتنبيهات التكلفة الغارقة والبنزين."""
    s = load_state()
    c = compute(s)
    now = now_ts()
    sales = sales_events(s)
    out = []

    if s["current"]:
        v = next((x for x in s["visits"] if x["id"] == s["current"]["visit"]), None)
        stay = now - v["start"] if v else 0
        transit_prev = fmt_dur(v.get("transit_sec")) if v and v.get("transit_sec") is not None else "—"
        out.append(card(
            f"📍 {esc(s['current']['spot'])}",
            f"<div class='live'><div><div class='mut'>مدة البقاء</div><div class='timer'>{fmt_dur(stay)}</div></div>"
            f"<div><div class='mut'>تنقّل سبقه</div><div class='timer'>{transit_prev}</div></div></div>"))
    elif s["transit"]:
        out.append(card(
            "🚗 في الطريق… (هدر تشغيلي)",
            f"<div class='timer' style='color:#f59e0b'>{fmt_dur(now - s['transit']['left_ts'])}</div>"
            f"<div class='mut'>من {esc(s['transit']['from'])} — اضغط «بدء البيع» عند الوصول</div>"))
    else:
        out.append(card("📍 لم تبدأ بعد", "<div class='mut'>اختر الموقع واضغط «بدء البيع في هذا الموقع»</div>"))

    # عداد الفاصل بين البيعات
    if sales:
        since = now - sales[-1]["ts"]
        pace = pace_state(sales)
        icon = {"fast": "🔥 تتسارع", "slow": "❄️ تتباطأ", None: "⏱️"}[pace]
        last_gap = fmt_dur(sales[-1].get("gap")) if sales[-1].get("gap") is not None else "—"
        out.append(card(
            f"⏱️ منذ آخر بيعة — {icon}",
            f"<div class='live'><div class='timer'>{fmt_dur(since)}</div>"
            f"<div><div class='mut'>آخر فاصل: {last_gap}</div><div class='mut'>المتوسط: {fmt_dur(c['avg_gap'])}</div></div></div>"))

    # تنبيه التكلفة الغارقة
    if s["current"]:
        vid = s["current"]["visit"]
        v = next((x for x in s["visits"] if x["id"] == vid), None)
        last_act = max([v["start"]] + [e["ts"] for e in sales if e.get("visit") == vid]) if v else now
        idle = now - last_act
        if idle >= SUNK_MIN * 60:
            out.append(f"<div class='alert red'>🛑 {int(idle // 60)} دقيقة بلا بيعة في «{esc(s['current']['spot'])}» — "
                       f"غادر فوراً، الوقت الذي مضى لا يُسترد.</div>")
    # تنبيه تآكل البنزين
    if c["fuel"] > 0 and (c["revenue"] == 0 or c["fuel"] / c["revenue"] > FUEL_LIMIT):
        share = f"{c['fuel'] / c['revenue'] * 100:.0f}% من المبيعات" if c["revenue"] else "ولا مبيعات بعد"
        out.append(f"<div class='alert amber'>⛽ البنزين والمواقف {fmt_num(c['fuel'])} ريال = {share} "
                   f"(الحد الآمن 15%).</div>")
    st.markdown("".join(out), unsafe_allow_html=True)


_fragment = getattr(st, "fragment", None)
if _fragment:
    live_panel = _fragment(run_every="1s")(live_panel)


def header(s, c):
    conv = f"{c['conv']:.0f}%" if c["conv"] is not None else "—"
    st.markdown(
        f"<div class='kpis'>"
        f"<div class='kpi'><b>{fmt_num(c['revenue'])}</b><span>المبيعات ر.س</span></div>"
        f"<div class='kpi'><b>{c['rem_pkgs']}<small style='font-size:.7rem'> +{c['rem_loose']}ق</small></b><span>متبقي بكج</span></div>"
        f"<div class='kpi'><b>{conv}</b><span>التحويل</span></div></div>",
        unsafe_allow_html=True)


def tab_field(s, c):
    cur = s["current"]
    st.markdown("#### 📍 الموقع")
    if not cur:
        opts = PRESET_SPOTS + [x for x in s["spots"] if x not in PRESET_SPOTS]
        st.selectbox("الموقع", opts, key="spot_pick", label_visibility="collapsed")
        st.text_input("موقع آخر", key="spot_typed", placeholder="أو اكتب موقعاً جديداً…",
                      label_visibility="collapsed")
        st.button("📍 بدء البيع في هذا الموقع", key="b_start", on_click=act_start_spot, use_container_width=True)
    else:
        st.button("🚗 مغادرة الموقع (بدء التنقل)", key="b_leave", on_click=act_leave_spot, use_container_width=True)

    live_panel()

    st.markdown("#### ⚡ بيع")
    st.button(f"🛍️ بيع بكج كامل · {fmt_num(s['settings']['pkg_price'])}", key="b_pkg",
              on_click=act_sale_pkg, use_container_width=True)
    st.radio("المنتج", s["settings"]["products"], key="prod", horizontal=True, label_visibility="collapsed")
    st.button(f"🔹 بيع قطعة مفردة · {fmt_num(s['settings']['piece_price'])}", key="b_piece",
              on_click=act_sale_piece, use_container_width=True)

    st.markdown("#### 👋 لم يشترِ")
    st.button("👋 عرض لم يشترِ", key="b_rej", on_click=act_reject, use_container_width=True)
    r1, r2, r3 = st.columns(3)
    r1.button("💸 غالي", key="b_rg", on_click=act_reject, args=("غالي",), use_container_width=True)
    r2.button("🙅 ما أحتاجه", key="b_rm", on_click=act_reject, args=("ما أحتاجه",), use_container_width=True)
    r3.button("💳 بلا كاش", key="b_rk", on_click=act_reject, args=("لا يوجد كاش",), use_container_width=True)

    st.markdown("#### ⛽ بنزين / مواقف")
    f1, f2, f3 = st.columns(3)
    f1.button("+20", key="b_f20", on_click=act_fuel, args=(20,), use_container_width=True)
    f2.button("+30", key="b_f30", on_click=act_fuel, args=(30,), use_container_width=True)
    f3.button("➕ مبلغ", key="b_fc", on_click=act_fuel_custom, use_container_width=True)
    st.number_input("مبلغ مخصص", min_value=0.0, step=5.0, key="fuel_custom", label_visibility="collapsed")

    st.markdown("#### ⌨️ أمر سريع")
    st.text_input("أمر", key="cmd", on_change=run_command, label_visibility="collapsed",
                  placeholder="بكج 65 · قطعتين 35 · بنزين 25 · رفض غالي")
    st.button(f"↩️ تراجع ({len(s['undo'])})", key="b_undo", on_click=act_undo, use_container_width=True)


def tab_analysis(s, c):
    wf = c["wf"]
    target = float(s["settings"]["capital"]) + c["fuel"]
    pct = min(c["revenue"] / target * 100, 100) if target else 0
    if c["revenue"] >= target:
        msg = f"<div class='alert green'>🎉 منطقة الربح الصافي! الربح الآن {fmt_num(wf['profit'])} ريال</div>"
    else:
        msg = f"<div class='mut'>باقي {fmt_num(target - c['revenue'])} ريال لاسترداد رأس المال والبنزين</div>"
    st.markdown(card(
        f"🎯 استرداد رأس المال ({fmt_num(s['settings']['capital'])} + بنزين {fmt_num(c['fuel'])})",
        f"<div class='big'>{pct:.0f}%</div><div class='bar'><i style='width:{pct:.0f}%'></i></div>{msg}"),
        unsafe_allow_html=True)

    st.markdown(card("📈 الأداء", (
        f"<div class='kpis'>"
        f"<div class='kpi'><b>{fmt_num(c['yield_hr'])}</b><span>صافي/ساعة</span></div>"
        f"<div class='kpi'><b>{fmt_dur(c['avg_gap'])}</b><span>بين البيعات</span></div>"
        f"<div class='kpi'><b>{c['tx']}/{c['rejects']}</b><span>شراء/رفض</span></div></div>")),
        unsafe_allow_html=True)

    # التنقل مقابل البنزين
    tp = f"{c['transit_pct']:.0f}%" if c["transit_pct"] is not None else "—"
    waste = f"≈ {fmt_num(c['wasted'])} ريال مبيعات فائتة" if c["wasted"] is not None else "—"
    st.markdown(card("🚗 هدر التنقل مقابل البنزين", (
        f"<div class='kpis'><div class='kpi'><b>{fmt_dur(c['transit_sec'])}</b><span>زمن التنقل</span></div>"
        f"<div class='kpi'><b>{tp}</b><span>من الوقت</span></div>"
        f"<div class='kpi'><b>{fmt_num(c['fuel'])}</b><span>بنزين ر.س</span></div></div>"
        f"<div class='mut'>قيمة الوقت الضائع في الطريق: {waste}</div>")), unsafe_allow_html=True)

    # لوحة المواقع
    board = c["board"]
    if board:
        rows = "".join(
            f"<tr><td>{esc(r['spot'])}</td><td>{fmt_num(r['per_hr'])}</td>"
            f"<td>{fmt_dur(r['avg_gap'])}</td>"
            f"<td>{(str(round(r['close'])) + '%') if r['close'] is not None else '—'}</td></tr>"
            for r in board)
        st.markdown(card("🏁 ترتيب المواقع", (
            "<table class='t'><tr><th>الموقع</th><th>ر.س/ساعة</th><th>بين البيعات</th><th>الإغلاق</th></tr>"
            f"{rows}</table>")), unsafe_allow_html=True)
        ranked = [r for r in board if r["per_hr"] is not None]
        if len(ranked) >= 2:
            st.markdown(f"<div class='alert green'>✅ ابدأ في: <b>{esc(ranked[0]['spot'])}</b> "
                        f"({fmt_num(ranked[0]['per_hr'])} ر.س/س)</div>"
                        f"<div class='alert red'>🚫 تجنّب: <b>{esc(ranked[-1]['spot'])}</b> "
                        f"({fmt_num(ranked[-1]['per_hr'])} ر.س/س)</div>", unsafe_allow_html=True)
        else:
            st.caption("زُر موقعين على الأقل لتظهر التوصية.")
    else:
        st.caption("لا توجد بيانات مواقع بعد.")

    # المنتج الأكثر طلباً
    pc = c["prod_count"]
    mx = max(pc.values()) if pc and max(pc.values()) > 0 else 1
    bars = "".join(
        f"<div style='margin:6px 0'><div class='live'><span>{esc(n)}</span><b>{q}</b></div>"
        f"<div class='bar prod'><i style='width:{q / mx * 100:.0f}%'></i></div></div>" for n, q in pc.items())
    st.markdown(card("🏷️ المنتج الأكثر طلباً (مفرد)", bars), unsafe_allow_html=True)

    # أسباب الرفض
    rs = {}
    for e in s["events"]:
        if e["type"] == "reject":
            rs[e.get("reason") or "—"] = rs.get(e.get("reason") or "—", 0) + 1
    if rs:
        txt = " · ".join(f"{esc(k)}: <b>{v}</b>" for k, v in sorted(rs.items(), key=lambda kv: -kv[1]))
        st.markdown(card("👋 أسباب الرفض", txt), unsafe_allow_html=True)


def scenario_cards(s, fuel_est, n_pkgs):
    cap, st_ = float(s["settings"]["capital"]), s["settings"]
    scen = [("💰 أيام الرواتب", 65, 75), ("⚖️ السعر القياسي", 60, 60), ("⚡ التصريف السريع", 50, 50)]
    out = ""
    for name, lo, hi in scen:
        def one(p):
            return waterfall(n_pkgs * p, fuel_est, st_)
        wl, wh = one(lo), one(hi)
        net_lo = n_pkgs * lo - cap - fuel_est
        net_hi = n_pkgs * hi - cap - fuel_est
        price = f"{lo}–{hi}" if lo != hi else f"{lo}"
        net = f"{fmt_num(net_lo)} → {fmt_num(net_hi)}" if lo != hi else fmt_num(net_lo)
        fr = f"{fmt_num(wl['faris_total'])}–{fmt_num(wh['faris_total'])}" if lo != hi else fmt_num(wl["faris_total"])
        pr = f"{fmt_num(wl['partner_total'])}–{fmt_num(wh['partner_total'])}" if lo != hi else fmt_num(wl["partner_total"])
        out += card(f"{name} · {price} ر.س/بكج",
                    f"<div class='big'>{net} <small style='font-size:.8rem'>ر.س صافي</small></div>"
                    f"<div class='mut'>فارس يستلم {fr} · الشريك {pr}</div>")
    return out


def tab_prices(s, c):
    stt = s["settings"]
    strike = stt["piece_price"] * stt["pieces_per_pkg"]
    st.markdown(
        f"<div class='card anchor'><div class='mut'>{stt['pieces_per_pkg']} قطع مفردة</div>"
        f"<div class='old'>{fmt_num(strike)} ريال</div>"
        f"<div class='mut'>البكج مع كيس اللوجو</div><div class='new'>{fmt_num(stt['pkg_price'])}</div>"
        f"<div class='mut'>وفّرت {fmt_num(strike - stt['pkg_price'])} ريال 🎁</div></div>",
        unsafe_allow_html=True)

    st.markdown("#### 🎛️ التحكم بالأسعار")
    a, b = st.columns(2)
    a.number_input("سعر البكج", min_value=1.0, step=5.0, value=float(stt["pkg_price"]), key="w_pkg",
                   on_change=set_setting("pkg_price", "w_pkg"))
    b.number_input("سعر القطعة", min_value=1.0, step=1.0, value=float(stt["piece_price"]), key="w_piece",
                   on_change=set_setting("piece_price", "w_piece"))
    st.slider("حصة الشريك من صافي الربح %", 0, 100, int(stt["partner_pct"]), 5, key="w_part",
              on_change=set_setting("partner_pct", "w_part"))

    st.markdown("#### 🧮 محاكي «ماذا لو؟»")
    n_pkgs = int(stt["pkgs_total"])
    fuel_est = st.number_input("بنزين/مواقف متوقع (ر.س)", min_value=0.0, step=5.0,
                               value=float(c["fuel"]), key="sim_fuel")
    st.markdown(scenario_cards(s, fuel_est, n_pkgs), unsafe_allow_html=True)
    custom = st.slider("سعر مخصص للبكج", 30, 100, int(stt["pkg_price"]), 1, key="sim_custom")
    w = waterfall(n_pkgs * custom, fuel_est, stt)
    st.markdown(card(f"🎚️ عند {custom} ر.س × {n_pkgs} بكجات",
                     f"<div class='big'>{fmt_num(n_pkgs * custom - stt['capital'] - fuel_est)} ر.س</div>"
                     f"<div class='mut'>فارس {fmt_num(w['faris_total'])} · الشريك {fmt_num(w['partner_total'])}</div>"),
                unsafe_allow_html=True)


def tab_settle(s, c):
    wf, stt = c["wf"], s["settings"]
    steps = (
        f"<div class='live'><span>① رأس المال لفارس</span><b>{fmt_num(wf['cap_back'])}</b></div>"
        f"<div class='live'><span>② البنزين لفارس</span><b>{fmt_num(wf['fuel_back'])}</b></div>"
        f"<div class='live'><span>③ صافي الربح</span><b>{fmt_num(wf['profit'])}</b></div>"
        f"<div class='live mut'><span>• فارس {fmt_num(wf['f_pct'])}%</span><span>{fmt_num(wf['f_share'])}</span></div>"
        f"<div class='live mut'><span>• الشريك {fmt_num(wf['p_pct'])}%</span><span>{fmt_num(wf['p_share'])}</span></div>")
    st.markdown(card("🤝 التصفية التسلسلية", steps), unsafe_allow_html=True)
    st.markdown(
        f"<div class='kpis' style='grid-template-columns:1fr 1fr'>"
        f"<div class='kpi'><b>{fmt_num(wf['faris_total'])}</b><span>المستحق لفارس</span></div>"
        f"<div class='kpi'><b>{fmt_num(wf['partner_total'])}</b><span>المستحق للشريك</span></div></div>",
        unsafe_allow_html=True)
    if wf["deficit"] > 0:
        st.markdown(f"<div class='alert amber'>لم يُسترد بعد {fmt_num(wf['deficit'])} ريال من رأس المال والبنزين — "
                    f"لا ربح للتقسيم حتى الآن.</div>", unsafe_allow_html=True)

    report = build_report(s, c)
    st.markdown(f"<a class='wa' href='{esc(whatsapp_url(s, report))}' target='_blank' rel='noopener'>"
                f"📲 إرسال التقرير الشامل وتصفية الشراكة عبر واتساب</a>", unsafe_allow_html=True)
    with st.expander("معاينة الرسالة"):
        st.text(report)
    st.text_input("رقم واتساب (اختياري، بصيغة دولية بدون +)", value=stt.get("phone", ""), key="phone_in",
                  on_change=set_phone, placeholder="9665XXXXXXXX")


def tab_log(s, c):
    st.markdown("#### 📜 آخر العمليات")
    icons = {"pkg": "🛍️", "piece": "🔹", "reject": "👋", "fuel": "⛽"}
    rows = ""
    for e in reversed(s["events"][-15:]):
        detail = e.get("product") or e.get("reason") or ""
        amt = fmt_num(e["amount"]) if e["type"] != "reject" else ""
        rows += (f"<tr><td>{fmt_clock(e['ts'])}</td><td>{icons.get(e['type'], '')} {esc(detail)}</td>"
                 f"<td>{amt}</td><td>{esc(e.get('spot') or '')}</td></tr>")
    if rows:
        st.markdown(f"<table class='t'><tr><th>الوقت</th><th>العملية</th><th>ر.س</th><th>الموقع</th></tr>{rows}</table>",
                    unsafe_allow_html=True)
    else:
        st.caption("لا توجد عمليات بعد.")

    st.markdown("#### 📤 تصدير")
    d1, d2 = st.columns(2)
    d1.download_button("📄 العمليات CSV", events_csv(s), "sales_log.csv", "text/csv", use_container_width=True)
    d2.download_button("📍 المواقع CSV", visits_csv(s), "spots_log.csv", "text/csv", use_container_width=True)

    st.markdown("#### ⚙️ الإعدادات")
    a, b = st.columns(2)
    a.number_input("رأس المال", min_value=0.0, step=10.0, value=float(s["settings"]["capital"]), key="w_cap",
                   on_change=set_setting("capital", "w_cap"))
    b.number_input("عدد البكجات", min_value=1, step=1, value=int(s["settings"]["pkgs_total"]), key="w_n",
                   on_change=set_setting("pkgs_total", "w_n", int))
    st.number_input("قطع في البكج", min_value=1, step=1, value=int(s["settings"]["pieces_per_pkg"]), key="w_ppk",
                    on_change=set_setting("pieces_per_pkg", "w_ppk", int))
    for i, name in enumerate(s["settings"]["products"]):
        st.text_input(f"اسم المنتج {i + 1}", value=name, key=f"pname_{i}", on_change=set_products)

    st.markdown("#### 🧹 تصفير")
    st.checkbox("أؤكد مسح كل العمليات", key="confirm_reset")
    st.button("🧹 تصفير البيانات", key="b_reset", on_click=act_reset, use_container_width=True)


# ───────────────────────── التشغيل ─────────────────────────
def main():
    st.set_page_config(page_title="البيع المتجول — حماية السيارة", page_icon="🚗", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)
    msg = st.session_state.pop("_flash", None)
    if msg:
        st.toast(msg)

    s = load_state()
    c = compute(s)
    header(s, c)

    t1, t2, t3, t4, t5 = st.tabs(["⚡ ميدان", "📊 تحليل", "🧮 أسعار", "🤝 تصفية", "📜 سجل"])
    with t1:
        tab_field(s, c)
    with t2:
        tab_analysis(s, c)
    with t3:
        tab_prices(s, c)
    with t4:
        tab_settle(s, c)
    with t5:
        tab_log(s, c)


main()
