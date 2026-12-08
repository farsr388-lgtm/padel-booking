from datetime import datetime, timedelta, timezone
import json
import os
import re
import threading
import urllib.parse
import uuid
import pandas as pd
import streamlit as st

# ==============================================================================
# 1. الإعدادات الأساسية والواجهة الميدانية (420px RTL — الإبهام الواحد)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
DATA_FILE = "car_retail_pro.json"
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

st.set_page_config(
    page_title="حماية السيارة | إدارة المبيعات والربحية",
    page_icon="🚗",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
.block-container {
    max-width: 430px !important;
    padding-top: 0.45rem !important;
    padding-bottom: 2.2rem !important;
    margin: 0 auto !important;
}
html, body, [class*="css"] {
    direction: rtl;
    text-align: right;
    background-color: #0b0f19 !important;
    color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", sans-serif;
}
div.stButton > button {
    height: 54px !important;
    font-size: 1.0em !important;
    font-weight: 900 !important;
    border-radius: 14px !important;
    width: 100% !important;
    margin-bottom: 5px !important;
    background: #161f30 !important;
    color: #f8fafc !important;
    border: 1.5px solid rgba(56, 189, 248, 0.45) !important;
}
div.stButton > button:active, div.stButton > button:hover {
    background: #10b981 !important;
    color: #022c22 !important;
    border-color: #10b981 !important;
}
div[data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 6px !important;
}
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
    min-width: 0 !important;
}
.hero-card {
    background: linear-gradient(135deg, #0f172a 0%, #111827 100%);
    border: 1.5px solid rgba(16, 185, 129, 0.5);
    border-radius: 14px;
    padding: 11px 12px;
    margin-bottom: 8px;
}
.metric-box {
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 9px 8px;
    text-align: center;
    margin-bottom: 6px;
}
.metric-lbl { font-size: 0.78em; color: #94a3b8; font-weight: 700; }
.metric-val { font-size: 1.12em; font-weight: 900; margin-top: 2px; }
.win-banner {
    background: rgba(16, 185, 129, 0.16);
    border: 1.5px solid #10b981;
    border-radius: 12px;
    padding: 10px 12px;
    color: #6ee7b7;
    font-weight: 800;
    font-size: 0.92em;
    margin-bottom: 8px;
}
.warn-banner {
    background: rgba(245, 158, 11, 0.14);
    border: 1.5px solid #f59e0b;
    border-radius: 12px;
    padding: 10px 12px;
    color: #fde68a;
    font-weight: 800;
    font-size: 0.92em;
    margin-bottom: 8px;
}
.loss-banner {
    background: rgba(244, 63, 94, 0.14);
    border: 1.5px solid #f43f5e;
    border-radius: 12px;
    padding: 10px 12px;
    color: #fda4af;
    font-weight: 800;
    font-size: 0.92em;
    margin-bottom: 8px;
}
.prog-bg {
    background: #1e293b;
    height: 10px;
    border-radius: 999px;
    overflow: hidden;
    margin: 6px 0;
}
.prog-fill {
    background: linear-gradient(90deg, #10b981 0%, #34d399 100%);
    height: 100%;
    border-radius: 999px;
}
.log-row {
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 8px 10px;
    font-size: 0.88em;
    margin-bottom: 5px;
}
.wa-btn {
    display: block;
    background: #10b981 !important;
    color: #022c22 !important;
    text-align: center;
    padding: 14px;
    border-radius: 13px;
    font-weight: 900;
    font-size: 1.03em;
    text-decoration: none !important;
    margin: 7px 0;
}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# 2. قاعدة البيانات الدائمة (JSON + Thread Lock + سجل التراجع المتعدد)
# ==============================================================================
def default_state() -> dict:
    return {
        "config": {
            "capital": 300.0,       # رأس المال المدفوع من فارس
            "total_packs": 10,      # إجمالي البكجات المشتراة
            "items_per_pack": 4,    # عدد القطع داخل كل بكج + كيس باللوجو
            "pack_price": 60.0,     # سعر بيع البكج الكامل (قابل للتعديل الفوري)
            "single_price": 20.0,   # سعر القطعة المفردة (للارتكاز أو البيع الفردي)
            "faris_share_pct": 60,  # نسبة فارس من صافي الربح (والشريك 40%)
            "location": "مغسلة سيارات / مول (نهاية الشهر)",
        },
        "events": [],  # كل حركة بيع أو بنزين أو ساعات عمل
    }


def load_db() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
                base = default_state()
                base["config"].update(raw.get("config", {}))
                base["events"] = raw.get("events", [])
                return base
        except Exception:
            pass
    return default_state()


@st.cache_resource
def get_db():
    return {"lock": threading.Lock(), "data": load_db()}


shared = get_db()


def save_db():
    try:
        tmp = f"{DATA_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(shared["data"], f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)
    except Exception:
        pass


def now_str() -> str:
    return (
        datetime.now(KSA_TZ)
        .strftime("%m/%d - %I:%M %p")
        .replace("AM", "ص")
        .replace("PM", "م")
    )


def wa_url(text: str) -> str:
    return f"https://api.whatsapp.com/send?text={urllib.parse.quote(text)}"


# ==============================================================================
# 3. المحرك المالي والتشغيلي (حساب الربحية واسترداد رأس المال وتصفية الشراكة)
# ==============================================================================
def compute_metrics() -> dict:
    cfg = shared["data"]["config"]
    events = shared["data"]["events"]

    capital = float(cfg["capital"])
    total_packs = int(cfg["total_packs"])
    items_per_pack = int(cfg["items_per_pack"])
    total_items = total_packs * items_per_pack
    pack_price = float(cfg["pack_price"])
    single_price = float(cfg["single_price"])
    faris_pct = int(cfg["faris_share_pct"])

    gross_sales = 0.0
    packs_sold = 0
    items_sold = 0
    fuel_expense = 0.0
    hours_spent = 0.0
    customers_count = 0

    for ev in events:
        etype = ev["type"]
        if etype == "sale_pack":
            qty = int(ev.get("qty", 1))
            gross_sales += float(ev["amount"])
            packs_sold += qty
            items_sold += qty * items_per_pack
            customers_count += 1
        elif etype == "sale_single":
            qty = int(ev.get("qty", 1))
            gross_sales += float(ev["amount"])
            items_sold += qty
            customers_count += 1
        elif etype == "expense":
            fuel_expense += float(ev["amount"])
        elif etype == "hours":
            hours_spent += float(ev["hours"])

    total_outflow = capital + fuel_expense
    net_profit = gross_sales - total_outflow
    recovery_pct = min(100, round((gross_sales / capital) * 100)) if capital > 0 else 100
    remaining_to_recover = max(0.0, capital - gross_sales)

    unit_pack_cost = (capital / total_packs) if total_packs > 0 else 0.0
    pack_margin = pack_price - unit_pack_cost
    pack_margin_pct = round((pack_margin / pack_price) * 100) if pack_price > 0 else 0
    be_packs = int(-(-capital // pack_price)) if pack_price > 0 else 0

    packs_left = max(0.0, round(total_packs - (items_sold / items_per_pack), 2)) if items_per_pack > 0 else 0
    items_left = max(0, total_items - items_sold)
    avg_ticket = round(gross_sales / customers_count, 1) if customers_count > 0 else 0.0
    hourly_net = round(net_profit / hours_spent, 1) if hours_spent > 0 else 0.0
    hourly_gross = round(gross_sales / hours_spent, 1) if hours_spent > 0 else 0.0

    # تصفية الشراكة العادلة (Waterfall Split):
    # 1) يُسدد رأس مال فارس (300 ريال) أولاً من الكاش المحصّل
    faris_cap_back = min(gross_sales, capital)
    cash_after_cap = max(0.0, gross_sales - faris_cap_back)
    # 2) يُسدد مصروف البنزين والمشاوير لفارس ثانياً
    faris_fuel_back = min(cash_after_cap, fuel_expense)
    distributable_profit = max(0.0, cash_after_cap - faris_fuel_back)
    # 3) يُقسّم صافي الربح المتبقي بين فارس والشريك
    faris_profit_share = round(distributable_profit * (faris_pct / 100.0), 2)
    partner_profit_share = round(distributable_profit - faris_profit_share, 2)
    faris_total_cash = round(faris_cap_back + faris_fuel_back + faris_profit_share, 2)

    return {
        "capital": capital,
        "total_packs": total_packs,
        "total_items": total_items,
        "pack_price": pack_price,
        "single_price": single_price,
        "faris_pct": faris_pct,
        "partner_pct": 100 - faris_pct,
        "gross_sales": round(gross_sales, 2),
        "packs_sold": packs_sold,
        "items_sold": items_sold,
        "packs_left": packs_left,
        "items_left": items_left,
        "fuel_expense": round(fuel_expense, 2),
        "total_outflow": round(total_outflow, 2),
        "net_profit": round(net_profit, 2),
        "recovery_pct": recovery_pct,
        "remaining_to_recover": round(remaining_to_recover, 2),
        "unit_pack_cost": round(unit_pack_cost, 2),
        "pack_margin": round(pack_margin, 2),
        "pack_margin_pct": pack_margin_pct,
        "be_packs": be_packs,
        "customers_count": customers_count,
        "avg_ticket": avg_ticket,
        "hours_spent": round(hours_spent, 1),
        "hourly_net": hourly_net,
        "hourly_gross": hourly_gross,
        "faris_cap_back": round(faris_cap_back, 2),
        "faris_fuel_back": round(faris_fuel_back, 2),
        "distributable_profit": round(distributable_profit, 2),
        "faris_profit_share": faris_profit_share,
        "partner_profit_share": partner_profit_share,
        "faris_total_cash": faris_total_cash,
    }


def add_event(ev_type: str, label: str, amount: float = 0.0, qty: int = 1, hours: float = 0.0):
    with shared["lock"]:
        shared["data"]["events"].append({
            "id": uuid.uuid4().hex[:8],
            "type": ev_type,
            "label": label,
            "amount": round(float(amount), 2),
            "qty": int(qty),
            "hours": round(float(hours), 2),
            "time": now_str(),
        })
        save_db()


def undo_last_event():
    with shared["lock"]:
        if shared["data"]["events"]:
            removed = shared["data"]["events"].pop()
            save_db()
            st.session_state["flash_msg"] = f"↩️ تم التراجع عن: {removed['label']}"


def parse_and_run_command():
    raw = st.session_state.get("cmd_box", "").strip().translate(ARABIC_DIGITS)
    if not raw:
        return
    cfg = shared["data"]["config"]
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", raw)]

    if any(w in raw for w in ["بنزين", "وقود", "مصروف", "مواقف", "كيس"]):
        amt = nums[0] if nums else 20.0
        add_event("expense", f"⛽ بنزين / مصروف ({amt:.0f} ريال)", amount=amt)
        st.session_state["flash_msg"] = f"✅ قُيّد مصروف {amt:.0f} ريال"
    elif any(w in raw for w in ["ساعة", "ساعات", "ساعتين", "وقت"]):
        hrs = 2.0 if "ساعتين" in raw else (nums[0] if nums else 1.0)
        add_event("hours", f"⏱️ عمل ميداني ({hrs:g} ساعة)", hours=hrs)
        st.session_state["flash_msg"] = f"✅ أُضيفت {hrs:g} ساعة للعمل الميداني"
    elif any(w in raw for w in ["قطعة", "قطع", "قطعتين", "حبة", "حبتين", "مفرد"]):
        qty = 2 if ("قطعتين" in raw or "حبتين" in raw) else 1
        default_amt = qty * float(cfg["single_price"])
        amt = nums[0] if (nums and nums[0] >= 5) else default_amt
        add_event("sale_single", f"🔹 بيع مفرد ({qty} قطعة)", amount=amt, qty=qty)
        st.session_state["flash_msg"] = f"✅ بيع مفرد بـ {amt:.0f} ريال"
    else:
        # الافتراضي: بيع بكج كامل بالسعر المحدد أو بالسعر المذكور في الأمر
        amt = nums[0] if (nums and nums[0] >= 15) else float(cfg["pack_price"])
        qty = int(nums[0]) if (nums and nums[0] < 15) else 1
        total_amt = amt if (nums and nums[0] >= 15) else (qty * float(cfg["pack_price"]))
        add_event("sale_pack", f"🛍️ بيع بكج كامل (×{qty})", amount=total_amt, qty=qty)
        st.session_state["flash_msg"] = f"🎉 تم تسجيل بيع بكج بـ {total_amt:.0f} ريال"

    st.session_state["cmd_box"] = ""


def build_whatsapp_report(m: dict) -> str:
    cfg = shared["data"]["config"]
    status_line = (
        f"ربحان صافي: *+{m['net_profit']} ريال* ✅"
        if m["net_profit"] > 0
        else (
            "نقطة التعادل (0 ريال خسارة) ⚖️"
            if m["net_profit"] == 0
            else f"متبقي لتغطية رأس المال والبنزين: *{abs(m['net_profit'])} ريال* ⏳"
        )
    )
    sales_lines = [
        f"• {e['time']} — {e['label']} ({e['amount']} ريال)"
        for e in shared["data"]["events"]
        if e["type"] in ["sale_pack", "sale_single"]
    ]
    exp_lines = [
        f"• {e['time']} — {e['label']}"
        for e in shared["data"]["events"]
        if e["type"] == "expense"
    ]

    return f"""*🚗 تقرير مشروع حماية السيارة — التجزئة*
*الموقع:* {cfg['location']}
*التوقيت:* {now_str()}
────────────────────
*1️⃣ ملخص المبيعات والمخزون:*
• إجمالي الكاش المحصّل: *{m['gross_sales']} ريال* ({m['customers_count']} زبون)
• متوسط الفاتورة للزبون: *{m['avg_ticket']} ريال*
• المباع: *{m['items_sold']} قطعة* من أصل {m['total_items']}
• المتبقي في السيارة: *{m['packs_left']} بكج* ({m['items_left']} قطعة)

*2️⃣ التكاليف والربحية (هل المشروع ناجح؟):*
• رأس المال (مدفوع من فارس): {m['capital']} ريال
• مصاريف البنزين والتشغيل: {m['fuel_expense']} ريال
• استرداد رأس المال: *{m['recovery_pct']}%*
• النتيجة الحالية: {status_line}
• ساعات الميدان: {m['hours_spent']} ساعة (العائد: *{m['hourly_gross']} ريال/ساعة*)

*3️⃣ تصفية الشراكة العادلة (فارس {m['faris_pct']}% | الشريك {m['partner_pct']}%):*
• يرجع لفارس (رأس المال المحصّل): *{m['faris_cap_back']} ريال*
• يرجع لفارس (بدل البنزين): *{m['faris_fuel_back']} ريال*
• صافي الربح القابل للتوزيع: *{m['distributable_profit']} ريال*
  - نصيب فارس من الربح ({m['faris_pct']}%): *{m['faris_profit_share']} ريال* (الإجمالي لفارس: *{m['faris_total_cash']} ريال*)
  - نصيب الشريك من الربح ({m['partner_pct']}%): *{m['partner_profit_share']} ريال*

*📋 سجل المبيعات:*
{chr(10).join(sales_lines) if sales_lines else '• لا توجد مبيعات مسجلة بعد'}

*⛽ سجل البنزين والمصاريف:*
{chr(10).join(exp_lines) if exp_lines else '• لا يوجد'}"""


# ==============================================================================
# 4. الواجهة التفاعلية (3 تبويبات: 1. البيع والأوامر | 2. التحكم بالأسعار | 3. التقرير والواتساب)
# ==============================================================================
m = compute_metrics()
cfg = shared["data"]["config"]

st.markdown(
    f"""
    <div class="hero-card">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <b style="font-size:1.08em;">🚗 حماية السيارة | لوحة الميدان</b>
            <span style="background:rgba(16,185,129,0.2);color:#6ee7b7;padding:2px 8px;border-radius:8px;font-size:0.8em;font-weight:900;">
                متبقي: {m['packs_left']} بكج
            </span>
        </div>
        <div style="font-size:0.83em;color:#cbd5e1;margin-top:6px;">
            استرداد رأس المال ({m['capital']:.0f} ريال): <b>{m['gross_sales']:.0f} ريال ({m['recovery_pct']}%)</b>
        </div>
        <div class="prog-bg"><div class="prog-fill" style="width:{m['recovery_pct']}%;"></div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("flash_msg"):
    st.success(st.session_state["flash_msg"])

tab_ops, tab_ctrl, tab_rep = st.tabs([
    "⚡ 1. البيع والأوامر",
    "🎛️ 2. الأسعار والبنزين",
    "📲 3. الربحية والواتساب",
])

# ------------------------------------------------------------------------------
# التبويب 1: البيع السريع والأوامر الميدانية
# ------------------------------------------------------------------------------
with tab_ops:
    c_cmd, c_go = st.columns([3.1, 1.1])
    with c_cmd:
        st.text_input(
            "أمر سريع:",
            placeholder="مثال: بكج 65 أو بنزين 25 أو قطعتين 35",
            key="cmd_box",
            label_visibility="collapsed",
            on_change=parse_and_run_command,
        )
    with c_go:
        st.button("⚡ نفّذ", key="btn_exec_cmd", on_click=parse_and_run_command)

    st.caption("لمسة واحدة للتسجيل الفوري:")
    if st.button(f"🛍️ بيع بكج كامل ({m['pack_price']:.0f} ريال)", key="btn_sell_pack"):
        add_event("sale_pack", "🛍️ بيع بكج كامل (4 قطع + لوجو)", amount=m["pack_price"], qty=1)
        st.session_state["flash_msg"] = f"🎉 تم تسجيل بيع بكج بـ {m['pack_price']:.0f} ريال"
        st.rerun()

    b1, b2 = st.columns(2)
    with b1:
        if st.button(f"🔹 قطعة مفردة ({m['single_price']:.0f} ر)", key="btn_sell_1"):
            add_event("sale_single", "🔹 بيع قطعة مفردة", amount=m["single_price"], qty=1)
            st.session_state["flash_msg"] = f"✅ بيع قطعة مفردة بـ {m['single_price']:.0f} ريال"
            st.rerun()
    with b2:
        if st.button("⛽ بنزين (+20 ريال)", key="btn_fuel_20"):
            add_event("expense", "⛽ بنزين مشاوير (20 ريال)", amount=20.0)
            st.session_state["flash_msg"] = "⛽ قُيّد 20 ريال بنزين"
            st.rerun()

    b3, b4 = st.columns(2)
    with b3:
        if st.button("⏱️ +1 ساعة ميدان", key="btn_hr_1"):
            add_event("hours", "⏱️ عمل ميداني (1 ساعة)", hours=1.0)
            st.session_state["flash_msg"] = "⏱️ أُضيفت ساعة عمل"
            st.rerun()
    with b4:
        st.button(
            f"↩️ تراجع ({len(shared['data']['events'])})",
            key="btn_undo_ev",
            on_click=undo_last_event,
            disabled=len(shared["data"]["events"]) == 0,
        )

    # بطاقة الارتكاز السعري لعرضها على الزبون في الممر
    anchor_total = m["single_price"] * cfg["items_per_pack"]
    saving_val = max(0.0, anchor_total - m["pack_price"])
    st.markdown(
        f"""
        <div class="win-banner" style="text-align:center;">
            🎯 عرض الزبون: القطعة مفردة بـ <b>{m['single_price']:.0f} ريال</b> (4 قطع = <del>{anchor_total:.0f}</del> ريال)<br>
            🔥 <b>البكج الكامل بالكيس واللوجو: {m['pack_price']:.0f} ريال فقط (توفير {saving_val:.0f} ريال!)</b>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # مؤشرات لحظية مختصرة
    k1, k2 = st.columns(2)
    with k1:
        st.markdown(
            f"<div class='metric-box'><div class='metric-lbl'>💵 الكاش المحصّل</div>"
            f"<div class='metric-val' style='color:#34d399;'>{m['gross_sales']:.0f} ريال</div></div>",
            unsafe_allow_html=True,
        )
    with k2:
        net_col = "#34d399" if m["net_profit"] >= 0 else "#fda4af"
        st.markdown(
            f"<div class='metric-box'><div class='metric-lbl'>🏆 صافي الربح / الخسارة</div>"
            f"<div class='metric-val' style='color:{net_col};'>{m['net_profit']:+.0f} ريال</div></div>",
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------------------
# التبويب 2: التحكم المرن في الأسعار والبنزين والشراكة
# ------------------------------------------------------------------------------
with tab_ctrl:
    st.markdown("##### 🎛️ تعديل الأسعار والمعطيات في أي لحظة:")
    p_c1, p_c2 = st.columns(2)
    with p_c1:
        new_pack_p = st.number_input("سعر البكج الكامل (ريال):", min_value=10.0, max_value=500.0, value=float(cfg["pack_price"]), step=5.0)
    with p_c2:
        new_single_p = st.number_input("سعر القطعة المفردة (ريال):", min_value=5.0, max_value=200.0, value=float(cfg["single_price"]), step=5.0)

    c_c1, c_c2 = st.columns(2)
    with c_c1:
        new_cap = st.number_input("رأس المال الكلي (ريال):", min_value=50.0, max_value=10000.0, value=float(cfg["capital"]), step=50.0)
    with c_c2:
        new_packs = st.number_input("عدد البكجات المشتراة:", min_value=1, max_value=500, value=int(cfg["total_packs"]), step=1)

    new_share = st.slider("نسبة فارس من صافي الربح (%):", min_value=50, max_value=80, value=int(cfg["faris_share_pct"]), step=5)
    new_loc = st.text_input("موقع البيع الحالي:", value=str(cfg["location"]))

    if st.button("💾 حفظ واعتماد الأسعار الجديدة", key="btn_save_cfg"):
        with shared["lock"]:
            shared["data"]["config"].update({
                "pack_price": float(new_pack_p),
                "single_price": float(new_single_p),
                "capital": float(new_cap),
                "total_packs": int(new_packs),
                "faris_share_pct": int(new_share),
                "location": new_loc.strip() or "جدة",
            })
            save_db()
        st.success("✅ تم تحديث التسعير وإعادة حساب الربحية فوراً!")
        st.rerun()

    st.markdown("---")
    st.markdown("##### ⛽ إضافة بنزين أو مصروف تشغيل مخصص:")
    ex_c1, ex_c2 = st.columns([2, 1.3])
    with ex_c1:
        custom_fuel = st.number_input("المبلغ (ريال):", min_value=1.0, max_value=1000.0, value=25.0, step=5.0, key="in_fuel_val")
    with ex_c2:
        st.write("")
        if st.button("➕ أضف بنزين", key="btn_add_fuel_custom"):
            add_event("expense", f"⛽ بنزين / مصروف ({custom_fuel:.0f} ريال)", amount=custom_fuel)
            st.success(f"⛽ أُضيف {custom_fuel:.0f} ريال")
            st.rerun()

    # تحليل جدوى السعر المختار قبل البيع
    test_cost = new_cap / new_packs
    test_margin = new_pack_p - test_cost
    test_be = int(-(-new_cap // new_pack_p)) if new_pack_p > 0 else 0
    st.info(
        f"📊 **تحليل السعر المختار ({new_pack_p:.0f} ريال):**\n"
        f"• تكلفة البكج الواحد: **{test_cost:.1f} ريال** | ربح البكج: **{test_margin:.1f} ريال**\n"
        f"• تسترد رأس مالك ({new_cap:.0f} ريال) بعد بيع **{test_be} بكجات** فقط."
    )

# ------------------------------------------------------------------------------
# التبويب 3: تقييم نجاح المشروع + تصفية الشراكة + التقرير عبر واتساب
# ------------------------------------------------------------------------------
with tab_rep:
    # 1. الحكم الموضوعي: هل المشروع ناجح أم خاسر؟
    if m["net_profit"] > 0 and m["pack_margin_pct"] >= 40:
        st.markdown(
            f"<div class='win-banner'>🚀 <b>المشروع ناجح ومربح!</b><br>"
            f"استرددت رأس مالك وغطيت البنزين وحققت صافي ربح <b>+{m['net_profit']} ريال</b> (هامش البكج {m['pack_margin_pct']}%).</div>",
            unsafe_allow_html=True,
        )
    elif m["gross_sales"] > 0 and m["net_profit"] <= 0:
        st.markdown(
            f"<div class='warn-banner'>⏳ <b>في مرحلة استرداد رأس المال:</b><br>"
            f"حصّلت <b>{m['gross_sales']} ريال</b> من أصل <b>{m['total_outflow']} ريال</b> (رأس المال + البنزين). باقي <b>{abs(m['net_profit'])} ريال</b> وتدخل الربح الصافي.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div class='loss-banner'>📌 <b>لم تبدأ المبيعات بعد:</b><br>"
            f"تحتاج بيع <b>{m['be_packs']} بكجات</b> بسعر {m['pack_price']:.0f} ريال لاسترداد الـ {m['capital']:.0f} ريال.</div>",
            unsafe_allow_html=True,
        )

    # 2. بطاقة تصفية الشراكة العادلة
    st.markdown(
        f"""
        <div class="hero-card">
            <b style="color:#38bdf8;">🤝 تصفية الشراكة العادلة الآن:</b><br>
            <small style="color:#cbd5e1;">
            1️⃣ استرداد رأس مال فارس: <b>{m['faris_cap_back']} / {m['capital']} ريال</b><br>
            2️⃣ استرداد بنزين سيارة فارس: <b>{m['faris_fuel_back']} / {m['fuel_expense']} ريال</b><br>
            3️⃣ صافي الربح القابل للتوزيع: <b>{m['distributable_profit']} ريال</b><br>
            • نصيب فارس ({m['faris_pct']}%): <b>{m['faris_profit_share']} ريال</b> (إجمالي ما يأخذه فارس: <b>{m['faris_total_cash']} ريال</b>)<br>
            • نصيب الشريك ({m['partner_pct']}%): <b>{m['partner_profit_share']} ريال</b>
            </small>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3. زر مشاركة التقرير عبر واتساب بلمسة واحدة
    rep_text = build_whatsapp_report(m)
    st.markdown(
        f'<a href="{wa_url(rep_text)}" target="_blank" class="wa-btn">📲 إرسال التقرير والحسابات عبر واتساب</a>',
        unsafe_allow_html=True,
    )
    with st.expander("👁️ معاينة نص التقرير قبل الإرسال"):
        st.text_area("نص التقرير:", value=rep_text, height=230, label_visibility="collapsed")

    # 4. تنزيل سجل البيانات Excel/CSV + سجل الحركات
    if shared["data"]["events"]:
        df_ev = pd.DataFrame(shared["data"]["events"])
        st.download_button(
            "📥 تحميل سجل المبيعات والمصاريف (CSV)",
            data=df_ev.to_csv(index=False).encode("utf-8-sig"),
            file_name="Car_Protection_Sales.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.markdown("##### 🧾 آخر الحركات المسجلة:")
        for ev in reversed(shared["data"]["events"][-8:]):
            st.markdown(
                f"<div class='log-row'><b>{ev['label']}</b> — {ev['amount']} ريال "
                f"<small style='color:#94a3b8;'>({ev['time']})</small></div>",
                unsafe_allow_html=True,
            )

    st.markdown("---")
    if st.checkbox("تأكيد بدء دورة بضاعة جديدة (مسح السجل)"):
        if st.button("🗑️ تصفير السجل وبدء دورة جديدة", key="btn_reset_retail"):
            with shared["lock"]:
                shared["data"]["events"].clear()
                save_db()
            st.session_state["flash_msg"] = "✅ تم بدء دورة جديدة!"
            st.rerun()
