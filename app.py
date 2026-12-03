from datetime import datetime, timedelta, timezone
import hmac
import json
import os
import threading
import time
import urllib.parse
import uuid
import streamlit as st

# ==============================================================================
# 1. الثوابت المالية والتشغيلية (مَقسوم — التجميع الجماعي للعطور)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
DATA_FILE = "maqsoom_pro.json"
ADMIN_PIN = "9900"
RESERVE_TIMEOUT_SEC = 15 * 60  # مهلة 15 دقيقة للتحويل

st.set_page_config(
    page_title="مَقسوم | التجميع الذكي للعطور",
    page_icon="🧴",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
html, body, .stApp {
    direction: rtl; text-align: right;
    background-color: #0b0f19 !important; color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", sans-serif;
}
.block-container { max-width: 440px !important; padding: 0.5rem 0.75rem 2.5rem 0.75rem !important; margin: 0 auto !important; }
.deal-card {
    background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
    border: 2px solid #10b981; border-radius: 18px; padding: 14px 16px; margin-bottom: 10px;
}
.price-tag {
    display: inline-block; background: rgba(16, 185, 129, 0.22); border: 1.5px solid #10b981;
    color: #6ee7b7; border-radius: 10px; padding: 4px 10px; font-weight: 900; font-size: 1.05em;
}
.seat-pill {
    background: #111827; border: 1px solid rgba(255,255,255,0.14);
    border-radius: 12px; padding: 9px 12px; margin-bottom: 6px; font-size: 0.93em;
}
.seat-paid { border-right: 4px solid #10b981; background: rgba(16, 185, 129, 0.12); }
.seat-wait { border-right: 4px solid #f59e0b; background: rgba(245, 158, 11, 0.12); }
.guard-box {
    background: #161f30; border: 1.5px solid #38bdf8; border-radius: 14px;
    padding: 12px 14px; margin: 8px 0; font-size: 0.92em; line-height: 1.65;
}
div.stButton > button {
    height: 50px !important; border-radius: 14px !important; font-weight: 900 !important;
    background: #10b981 !important; color: #022c22 !important; border: none !important;
}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# 2. طبقة البيانات المحصّنة (RLock + الكتابة الذرية + إسقاط الراحلين تلقائياً)
# ==============================================================================
DEFAULT_BASKET = {
    "id": "BASKET_2PLUS2",
    "title": "باقة العطور الفاخرة (عرض 2+2)",
    "capacity": 4,
    "bundle_cost": 132.0,
    "seat_price": 33.0,
    "retail_price": 66.0,
    "fixed_shipping": 0.0,
    "risk_reserve": 0.0,
    "closed": False,
    "seats": [],
}


def load_maqsoom() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "basket" in data:
                    return data
        except Exception:
            pass
    return {"basket": DEFAULT_BASKET, "undo_stack": []}


@st.cache_resource
def get_maqsoom_db():
    data = load_maqsoom()
    return {
        "lock": threading.RLock(),
        "basket": data["basket"],
        "undo_stack": data.get("undo_stack", []),
    }


mdb = get_maqsoom_db()


def save_maqsoom():
    payload = {
        "updated_at": time.time(),
        "basket": mdb["basket"],
        "undo_stack": mdb["undo_stack"][-30:],
    }
    try:
        tmp = f"{DATA_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)
    except Exception:
        pass


def purge_expired_seats() -> int:
    with mdb["lock"]:
        now = time.time()
        b = mdb["basket"]
        if b.get("closed"):
            return 0
        kept, dropped = [], 0
        for s in b.get("seats", []):
            if s.get("paid", False) or (now - s.get("reserved_at", now)) <= RESERVE_TIMEOUT_SEC:
                kept.append(s)
            else:
                dropped += 1
        if dropped > 0:
            b["seats"] = kept
            save_maqsoom()
        return dropped


def verify_pin(pin_str: str) -> bool:
    return hmac.compare_digest(str(pin_str).strip(), ADMIN_PIN)


if "admin_unlocked" not in st.session_state:
    st.session_state["admin_unlocked"] = False

expired_now = purge_expired_seats()
basket = mdb["basket"]
seats = basket["seats"]
cap = basket["capacity"]
paid_seats = [s for s in seats if s.get("paid", False)]
pending_seats = [s for s in seats if not s.get("paid", False)]
occupied_count = len(seats)
remaining_seats = max(0, cap - occupied_count)
saving_pct = round(((basket["retail_price"] - basket["seat_price"]) / basket["retail_price"]) * 100)

# ==============================================================================
# 3. واجهة الجمهور العام (تركيز تام على الحجز السريع واكتمال الهدف)
# ==============================================================================
st.markdown(
    f"""
    <div class="deal-card">
        <div style="font-size:1.3em; font-weight:900; color:#ffffff;">🧴 مَقسوم — {basket['title']}</div>
        <div style="margin:8px 0;">
            <span class="price-tag">{basket['seat_price']:.0f} ريال للمقعد</span>
            <span style="text-decoration:line-through; color:#94a3b8; margin-right:8px;">{basket['retail_price']:.0f} ريال</span>
            <span style="color:#fbbf24; font-weight:800; margin-right:6px;">(توفير {saving_pct}%)</span>
        </div>
        <div style="font-size:0.9em; color:#cbd5e1;">
            • <b>اكتمال السلة:</b> {occupied_count} من {cap} مقاعد ({int((occupied_count / cap) * 100)}%)<br>
            • <b>الحالة:</b> {'🔒 السلة مكتملة ومغلقة' if basket.get('closed') else f'🔥 باقي {remaining_seats} مقعد وتُغلق السلة فوراً!'}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.progress(min(1.0, occupied_count / cap))

if expired_now > 0:
    st.info(f"⏳ تم تحرير {expired_now} مقعد تلقائياً لانتهاء مهلة التحويل (15 دقيقة).")

# عرض المقاعد الحالية بشكل بصري مبسط
for idx in range(cap):
    if idx < len(seats):
        s = seats[idx]
        if s.get("paid"):
            st.markdown(
                f"<div class='seat-pill seat-paid'>✅ <b>المقعد {idx + 1}:</b> {s['name']} ({s['delivery']}) — <b>مؤكد</b></div>",
                unsafe_allow_html=True,
            )
        else:
            rem_sec = max(0, int(RESERVE_TIMEOUT_SEC - (time.time() - s.get("reserved_at", time.time()))))
            mins, secs = divmod(rem_sec, 60)
            st.markdown(
                f"<div class='seat-pill seat-wait'>⏳ <b>المقعد {idx + 1}:</b> {s['name']} — بانتظار التحويل ({mins:02d}:{secs:02d})</div>",
                unsafe_allow_html=True,
            )
    else:
        st.markdown(f"<div class='seat-pill'>⚪ <b>المقعد {idx + 1}:</b> متاح للحجز الآن</div>", unsafe_allow_html=True)

# نموذج الحجز بلمسة واحدة (Zero-Friction)
if not basket.get("closed") and remaining_seats > 0:
    st.markdown("#### 🎟️ احجز مقعدك الآن (مهلة التحويل 15 دقيقة)")
    c_name = st.text_input("الاسم / الكنية:", placeholder="مثال: أبو عصمت")
    c_phone = st.text_input("آخر 4 أرقام من الجوال:", max_chars=4, placeholder="مثال: 0567")
    c_deliv = st.radio("طريقة الاستلام:", ["📦 خزائن RedBox", "🤝 استلام مباشر (جدة)"], horizontal=True)

    if st.button("✅ احجز مقعدي الآن بلمسة", use_container_width=True):
        if not c_name.strip() or len(c_phone.strip()) < 4:
            st.warning("أدخل الاسم وآخر 4 أرقام من الجوال لتأكيد الحجز.")
        else:
            with mdb["lock"]:
                purge_expired_seats()
                if len(mdb["basket"]["seats"]) >= cap:
                    st.error("عذراً، اكتملت السلة للتو!")
                else:
                    mdb["basket"]["seats"].append({
                        "id": uuid.uuid4().hex[:8],
                        "name": c_name.strip(),
                        "phone4": c_phone.strip(),
                        "delivery": c_deliv,
                        "amount": basket["seat_price"],
                        "paid": False,
                        "reserved_at": time.time(),
                    })
                    save_maqsoom()
                    st.success("🎉 تم حجز مقعدك! لديك 15 دقيقة لإتمام التحويل وتأكيده عبر واتساب.")
                    st.rerun()

# ==============================================================================
# 4. بوابة الإدارة المخفية برمز 9900 (حارس السيولة والمخاطر)
# ==============================================================================
st.markdown("---")
with st.expander("🔐 الإدارة (خاص بالمشرف)"):
    if not st.session_state["admin_unlocked"]:
        pin_in = st.text_input("الرمز السري:", type="password", max_chars=6)
        if st.button("🔓 دخول الإدارة", use_container_width=True):
            if verify_pin(pin_in):
                st.session_state["admin_unlocked"] = True
                st.rerun()
            else:
                st.error("الرمز غير صحيح.")
    else:
        realized_cash = sum(float(s["amount"]) for s in paid_seats)
        pending_cash = sum(float(s["amount"]) for s in pending_seats)
        can_order = len(paid_seats) >= cap and realized_cash >= basket["bundle_cost"]

        st.markdown(
            f"""
            <div class="guard-box">
                <b>🛡️ حارس السيولة والقيد المزدوج:</b><br>
                • <b>الكاش المحقق الفعلي:</b> <span style="color:#6ee7b7; font-weight:900;">{realized_cash:.0f} ريال</span> ({len(paid_seats)}/{cap} مقاعد)<br>
                • <b>الإيراد المعلّق (غير مضمون):</b> <span style="color:#fbbf24;">{pending_cash:.0f} ريال</span><br>
                • <b>تكلفة الباقة من المورد:</b> {basket['bundle_cost']:.0f} ريال |
                <b>قرار الشراء:</b> {'✅ جاهز للطلب' if can_order else '⛔ ممنوع الشراء قبل اكتمال الكاش'}
            </div>
            """,
            unsafe_allow_html=True,
        )

        # تأكيد الدفعات المعلقة
        for s in seats:
            if not s.get("paid"):
                a1, a2 = st.columns([2, 1])
                a1.write(f"⏳ **{s['name']}** ({s['phone4']}) — {s['amount']:.0f} ريال")
                if a2.button("✅ تأكيد الدفع", key=f"pay_{s['id']}", use_container_width=True):
                    with mdb["lock"]:
                        s["paid"] = True
                        save_maqsoom()
                    st.rerun()

        if can_order and not basket.get("closed"):
            if st.button("🔐 إغلاق السلة نهائياً واعتماد الطلب للمورد", use_container_width=True):
                with mdb["lock"]:
                    mdb["basket"]["closed"] = True
                    save_maqsoom()
                st.rerun()

        if st.button("🔄 فتح سلة جديدة (تصفير المقاعد)", use_container_width=True):
            with mdb["lock"]:
                mdb["basket"]["seats"] = []
                mdb["basket"]["closed"] = False
                save_maqsoom()
            st.rerun()
