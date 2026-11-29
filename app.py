from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import os
import threading
import time
import urllib.parse
import uuid
import streamlit as st

# ==============================================================================
# 1. الإعدادات وخريطة السكن (M2: 101-107 | M: 201-207 | د1-د4: 19 غرفة = 90 غرفة)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
LOCATION_TAG = "سكن جامعة 3"
LOCATION_URDU = "یونیورسٹی ہاسٹل 3"
SUPERVISOR_NAME = "فارس العصيمي"
DATA_FILE = "sakan_u3_pro.json"
MAX_RECORDS = 150
CHECK_CYCLE_DAYS = 3

FLOORS = {
    "1": {"short": "M2", "name": "الدور M2", "urdu": "ایم ٹو فلور M2", "count": 7},
    "2": {"short": "M", "name": "الدور M", "urdu": "ایم فلور M", "count": 7},
    "3": {"short": "د1", "name": "الدور الأول", "urdu": "پہلی منزل 1", "count": 19},
    "4": {"short": "د2", "name": "الدور الثاني", "urdu": "دوسری منزل 2", "count": 19},
    "5": {"short": "د3", "name": "الدور الثالث", "urdu": "تیسری منزل 3", "count": 19},
    "6": {"short": "د4", "name": "الدور الرابع", "urdu": "چوتھی منزل 4", "count": 19},
}

TOTAL_ROOMS = sum(f["count"] for f in FLOORS.values())  # 90 غرفة

MAINT_URDU = {
    "المكيف": "اے سی ٹھیک کرنا ہے",
    "تهريب خفيف": "پانی لیکج ٹھیک کرنا ہے",
    "كهرباء / فيش": "بجلی / ساکٹ ٹھیک کرنا ہے",
}

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

st.set_page_config(
    page_title="سكن جامعة 3",
    page_icon="🏢",
    layout="centered",
    initial_sidebar_state="collapsed",
)

if "sel_floor" not in st.session_state:
    st.session_state["sel_floor"] = "1"
if "sel_room" not in st.session_state:
    st.session_state["sel_room"] = "101"
if "active_tab" not in st.session_state:
    st.session_state["active_tab"] = "rooms"
if "undo_stack" not in st.session_state:
    st.session_state["undo_stack"] = []

active_flr = st.session_state["sel_floor"]
active_rm = st.session_state["sel_room"]
cur_tab = st.session_state["active_tab"]

is_basket_kiosk = False
try:
    q_val = st.query_params.get("basket", "")
    if str(q_val) == "1":
        is_basket_kiosk = True
except Exception:
    pass

# ==============================================================================
# 2. التصميم البصري المتمحور حول المستخدم (فلسفة آبل: وضوح + لمسة إبهام واحدة)
# ==============================================================================
st.markdown(
    f"""
<style>
header[data-testid="stHeader"], #MainMenu, footer {{ display: none !important; }}
div[data-testid="InputInstructions"] {{ display: none !important; }}

html, body, .stApp {{
    direction: rtl;
    text-align: right;
    background-color: #0b0f19 !important;
    color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", sans-serif;
    overflow-x: hidden !important;
}}

.block-container {{
    max-width: 435px !important;
    width: 100% !important;
    padding: 0.35rem 0.6rem 2rem 0.6rem !important;
    margin: 0 auto !important;
}}

div[data-testid="stHorizontalBlock"] {{
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 6px !important;
    width: 100% !important;
}}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{
    flex: 1 1 0% !important;
    min-width: 0 !important;
    width: auto !important;
}}

div.stButton {{ width: 100% !important; }}
div.stButton > button {{
    height: 54px !important;
    width: 100% !important;
    padding: 0 4px !important;
    font-size: 1.01em !important;
    font-weight: 900 !important;
    border-radius: 14px !important;
    margin-bottom: 4px !important;
    background: #161f30 !important;
    color: #f8fafc !important;
    border: 2px solid rgba(255, 255, 255, 0.14) !important;
    white-space: nowrap !important;
}}
div.stButton > button:active {{
    transform: scale(0.95) !important;
}}

div[class*="st-key-nav_"] button {{
    height: 46px !important;
    font-size: 0.94em !important;
    border-radius: 12px !important;
    background: #111827 !important;
    border: 1.5px solid rgba(255, 255, 255, 0.14) !important;
}}
div.st-key-nav_{cur_tab} button {{
    background: #10b981 !important;
    color: #022c22 !important;
    border-color: #10b981 !important;
}}

div[class*="st-key-flr_"] button {{
    height: 41px !important;
    font-size: 0.91em !important;
    border-radius: 11px !important;
    background: #111827 !important;
}}
div.st-key-flr_{active_flr} button {{
    background: #0ea5e9 !important;
    color: #082f49 !important;
    border-color: #38bdf8 !important;
}}

div[class*="st-key-rm_"] button {{
    height: 41px !important;
    font-size: 0.9em !important;
    border-radius: 11px !important;
    background: #111827 !important;
}}
div.st-key-rm_{active_rm} button {{
    border: 3px solid #10b981 !important;
    background: rgba(16, 185, 129, 0.28) !important;
    color: #ecfdf5 !important;
}}

div.st-key-b_star button {{
    height: 58px !important;
    font-size: 1.18em !important;
    background: rgba(16, 185, 129, 0.22) !important;
    border: 2.5px solid #10b981 !important;
    color: #6ee7b7 !important;
}}

div.st-key-b_drop_heater button {{
    background: rgba(234, 179, 8, 0.2) !important;
    border-color: #eab308 !important;
    color: #fef08a !important;
}}

div.st-key-b_heater button, div.st-key-b_clean button, div.st-key-b_both button {{
    background: rgba(245, 158, 11, 0.16) !important;
    border-color: rgba(251, 191, 36, 0.55) !important;
    color: #fde68a !important;
}}

div.st-key-b_pest button {{
    height: 50px !important;
    background: rgba(168, 85, 247, 0.2) !important;
    border-color: rgba(192, 132, 252, 0.65) !important;
    color: #e9d5ff !important;
}}

div.st-key-m_ac button, div.st-key-m_leak button, div.st-key-m_elec button {{
    height: 47px !important;
    font-size: 0.94em !important;
    background: rgba(14, 165, 233, 0.16) !important;
    border-color: rgba(56, 189, 248, 0.5) !important;
    color: #bae6fd !important;
}}

div[class*="st-key-quick_drop_"] button,
div[class*="st-key-kiosk_drop_"] button {{
    height: 54px !important;
    background: rgba(16, 185, 129, 0.22) !important;
    border: 2px solid #10b981 !important;
    color: #6ee7b7 !important;
    font-size: 1.02em !important;
}}

div.st-key-btn_undo button {{
    height: 46px !important;
    background: rgba(244, 63, 94, 0.18) !important;
    border: 1.5px solid #f43f5e !important;
    color: #fda4af !important;
}}
div.st-key-btn_clear_room button {{
    height: 46px !important;
    background: rgba(148, 163, 184, 0.16) !important;
    border: 1.5px solid #94a3b8 !important;
    color: #e2e8f0 !important;
}}

div.st-key-btn_jump_missed button {{
    height: 45px !important;
    background: rgba(245, 158, 11, 0.22) !important;
    border: 2px solid #fbbf24 !important;
    color: #fef08a !important;
}}

div[class*="st-key-deliv_ok_"] button,
div[class*="st-key-chk_ok_"] button,
div[class*="st-key-drop_ok_"] button {{
    height: 52px !important;
    background: rgba(16, 185, 129, 0.24) !important;
    border: 2px solid #10b981 !important;
    color: #6ee7b7 !important;
    font-size: 1.02em !important;
}}
div[class*="st-key-deliv_no_"] button,
div[class*="st-key-chk_no_"] button,
div[class*="st-key-drop_no_"] button {{
    height: 52px !important;
    background: rgba(244, 63, 94, 0.18) !important;
    border: 2px solid rgba(244, 63, 94, 0.6) !important;
    color: #fda4af !important;
    font-size: 1.02em !important;
}}

.top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 7px 12px;
    margin-bottom: 6px;
    font-weight: 900;
    font-size: 0.9em;
}}

.room-hero {{
    background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%);
    border: 2.5px solid #10b981;
    border-radius: 16px;
    padding: 9px 10px;
    margin: 5px 0 6px 0;
    text-align: center;
}}
.room-hero-big {{
    font-size: 1.4em;
    font-weight: 900;
    color: #ecfdf5;
}}
.room-hero-sub {{
    font-size: 0.86em;
    color: #a7f3d0;
    margin-top: 2px;
    font-weight: 800;
}}

.done-banner {{
    background: rgba(16, 185, 129, 0.22);
    border: 2px solid #34d399;
    border-radius: 13px;
    padding: 12px;
    margin: 6px 0;
    text-align: center;
    font-weight: 900;
    font-size: 1.0em;
    color: #a7f3d0;
}}

.kaizen-box {{
    background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
    border: 1.5px solid #6366f1;
    border-radius: 14px;
    padding: 11px 13px;
    margin: 8px 0;
    font-size: 0.91em;
    line-height: 1.65;
}}

.task-card {{
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 13px;
    padding: 10px 12px;
    margin-top: 6px;
    margin-bottom: 4px;
    font-size: 0.96em;
}}
.task-due {{
    background: rgba(245, 158, 11, 0.18) !important;
    border: 2px solid #f59e0b !important;
}}
.task-repeat {{
    background: rgba(244, 63, 94, 0.16) !important;
    border: 2px solid rgba(244, 63, 94, 0.6) !important;
}}
.task-worker {{
    background: rgba(168, 85, 247, 0.15) !important;
    border: 2px solid rgba(192, 132, 252, 0.55) !important;
}}
.task-resolved {{
    background: rgba(16, 185, 129, 0.14) !important;
    border: 1.5px solid #10b981 !important;
    color: #a7f3d0 !important;
}}

.wa-btn {{
    display: block;
    background: #10b981 !important;
    color: #022c22 !important;
    text-align: center;
    padding: 16px;
    border-radius: 15px;
    font-weight: 900;
    font-size: 1.1em;
    text-decoration: none !important;
    margin: 8px 0;
}}
.wa-btn-worker {{
    display: block;
    background: linear-gradient(135deg, #8b5cf6 0%, #0ea5e9 100%) !important;
    color: #ffffff !important;
    text-align: center;
    padding: 16px;
    border-radius: 15px;
    font-weight: 900;
    font-size: 1.1em;
    text-decoration: none !important;
    margin: 8px 0;
}}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# 3. قاعدة البيانات ومحرك كايزن وباريتو (التحليل القائم على البيانات TQM)
# ==============================================================================
def load_db() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"repairs": [], "followups": [], "history": {}}


@st.cache_resource
def get_db():
    data = load_db()
    return {
        "lock": threading.Lock(),
        "repairs": data.get("repairs", []),
        "followups": data.get("followups", []),
        "history": data.get("history", {}),
    }


db = get_db()


def save_db():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "repairs": db["repairs"],
                    "followups": db["followups"],
                    "history": db["history"],
                },
                f,
                ensure_ascii=False,
            )
    except Exception:
        pass


def wa_app_url(msg: str) -> str:
    return f"whatsapp://send?text={urllib.parse.quote(msg)}"


def now_str() -> str:
    return (
        datetime.now(KSA_TZ)
        .strftime("%m/%d - %I:%M %p")
        .replace("AM", "ص")
        .replace("PM", "م")
    )


def days_since(ts_epoch: float) -> int:
    if not ts_epoch:
        return 0
    return int((time.time() - ts_epoch) // 86400)


def format_room(raw: str) -> str:
    clean = str(raw).strip().translate(ARABIC_DIGITS)
    digits = "".join(filter(str.isdigit, clean))
    if len(digits) >= 3 and digits[0] in FLOORS:
        return f"غرفة {digits} ({FLOORS[digits[0]]['name']})"
    return f"غرفة {digits}" if digits else clean


def short_room(raw: str) -> str:
    clean = str(raw).strip().translate(ARABIC_DIGITS)
    digits = "".join(filter(str.isdigit, clean))
    return digits if digits else clean


def mark_heater_in_basket(item_id: str):
    with db["lock"]:
        for f in db["followups"]:
            if f["id"] == item_id:
                f["state"] = "📥 في سبت المُسلّم ✅"
                f["checked_at"] = now_str()
                save_db()
                break


def compute_kaizen_insights(all_followups: list[dict], all_repairs: list[dict]) -> dict:
    """
    محرك إدارة الجودة الشاملة (TQM) وتحليل باريتو (80/20) والتعزيز الإيجابي:
    يستخرج الدور الذهبي (الأكثر التزاماً) + النقطة الساخنة (أكثر دور فيه ملاحظات)
    + أكثر عطل متكرر للتدخل الاستباقي (After Action Review).
    """
    resolved_states = {"تم ✅", "📥 في سبت المُسلّم ✅", "غرفة نظيفة (تخطي) 🌟"}
    checked_rooms = {f["loc"] for f in all_followups}
    compliant_rooms = {f["loc"] for f in all_followups if f["state"] in resolved_states}
    coverage_pct = round((len(checked_rooms) / TOTAL_ROOMS) * 100) if TOTAL_ROOMS else 0
    compliance_pct = round((len(compliant_rooms) / len(checked_rooms)) * 100) if checked_rooms else 0

    # حساب أداء كل دور لاكتشاف الدور الذهبي والنقطة الساخنة
    floor_issues = Counter()
    floor_clean = Counter()
    for f in all_followups:
        rc = str(f.get("room_code", ""))
        if len(rc) >= 3 and rc[0] in FLOORS:
            f_name = FLOORS[rc[0]]["name"]
            if f["state"] in resolved_states:
                floor_clean[f_name] += 1
            else:
                floor_issues[f_name] += 1

    golden_floor = ""
    if floor_clean:
        best_flr, best_cnt = floor_clean.most_common(1)[0]
        if floor_issues[best_flr] == 0:
            golden_floor = f"{best_flr} ({best_cnt} غرفة ملتزمة بلا ملاحظات)"

    hotspot_floor = ""
    if floor_issues:
        hot_flr, hot_cnt = floor_issues.most_common(1)[0]
        hotspot_floor = f"{hot_flr} ({hot_cnt} ملاحظات نشطة)"

    # تحليل باريتو لأكثر عطل صيانة متكرر
    repair_counter = Counter(r["item"] for r in all_repairs if r.get("item"))
    top_repair = ""
    if repair_counter:
        rep_name, rep_cnt = repair_counter.most_common(1)[0]
        top_repair = f"{rep_name} ({rep_cnt} بلاغ)"

    # مؤشر الحالات المتكررة (AAR: مراجعة ما بعد الإجراء)
    chronic_rooms = [
        str(f.get("room_code", f["loc"]))
        for f in all_followups
        if (f.get("count", 1) >= 2 or f.get("not_done")) and f["state"] not in resolved_states
    ]

    return {
        "checked_count": len(checked_rooms),
        "coverage_pct": coverage_pct,
        "compliance_pct": compliance_pct,
        "golden_floor": golden_floor,
        "hotspot_floor": hotspot_floor,
        "top_repair": top_repair,
        "chronic_rooms": list(dict.fromkeys(chronic_rooms)),
    }


# ==============================================================================
# وضع «سَبَت المُسَلَّم» الذاتي (?basket=1) مع التعزيز السلوكي الإيجابي
# ==============================================================================
if is_basket_kiosk:
    waiting_list = [f for f in db["followups"] if f["state"] == "🍳 يطبخ — ينزّله في السبت"]
    basket_done_count = len([f for f in db["followups"] if f["state"] == "📥 في سبت المُسلّم ✅"])
    st.markdown(
        f"""
        <div class="room-hero">
            <div class="room-hero-big">📥 سَبَت المُسَلَّم — {LOCATION_TAG}</div>
            <div class="room-hero-sub">ضع السخان داخل السبت ثم المس رقم غرفتك — تعاونكم يرفع جودة السكن 🌟</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if basket_done_count > 0:
        st.markdown(
            f'<div class="task-card task-resolved" style="text-align:center;">🤝 عدد الطلاب المتعاونين اليوم: <b>{basket_done_count}</b> — شكراً لوعيكم!</div>',
            unsafe_allow_html=True,
        )
    if st.session_state.get("kiosk_done_msg"):
        st.markdown(
            f'<div class="done-banner">{st.session_state.pop("kiosk_done_msg")}</div>',
            unsafe_allow_html=True,
        )

    if not waiting_list:
        st.markdown(
            '<div class="task-card" style="text-align:center;">لا توجد سخانات مطلوبة للتسليم حالياً ✅</div>',
            unsafe_allow_html=True,
        )
    else:
        for item in waiting_list:
            if st.button(
                f"📥 {item['loc']} — حطيت السخان في السبت ✅",
                key=f"kiosk_drop_{item['id']}",
                use_container_width=True,
            ):
                mark_heater_in_basket(item["id"])
                st.session_state["kiosk_done_msg"] = (
                    f"🌟 بطل يا راعي {item['loc']}! تم توثيق تسليمك تلقائياً دون أي إجراء إضافي."
                )
                st.rerun()
    st.stop()


# ==============================================================================
# 4. دوال التجميع والرسائل والخريطة
# ==============================================================================
def compress_room_ranges(codes: list[str]) -> str:
    nums = sorted({int(c) for c in codes if str(c).isdigit()})
    others = list(dict.fromkeys([str(c) for c in codes if not str(c).isdigit()]))
    parts = []

    i = 0
    while i < len(nums):
        start = nums[i]
        end = start
        while i + 1 < len(nums) and nums[i + 1] == end + 1:
            end = nums[i + 1]
            i += 1
        span = end - start + 1
        if span >= 3:
            parts.append(f"{start} إلى {end}")
        elif span == 2:
            parts.append(f"{start}، {end}")
        else:
            parts.append(str(start))
        i += 1

    parts.extend(others)
    return "، ".join(parts) if parts else ""


def format_category_by_floor(items: list[dict]) -> str:
    if not items:
        return ""
    by_flr = {f_code: [] for f_code in FLOORS}
    others = []

    for it in items:
        rc = str(it.get("room_code", ""))
        cnt = it.get("count", 1)
        label = f"{rc} (مرّة {cnt})" if cnt > 1 else rc
        if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
            by_flr[rc[0]].append((rc, cnt, label))
        else:
            others.append(f"{it['loc']} (مرّة {cnt})" if cnt > 1 else it["loc"])

    lines = []
    for f_code, f_info in FLOORS.items():
        entries = by_flr[f_code]
        if not entries:
            continue
        single_codes = [rc for rc, cnt, _ in entries if cnt == 1]
        multi_labels = [lbl for _, cnt, lbl in entries if cnt > 1]
        segs = []
        if single_codes:
            segs.append(compress_room_ranges(single_codes))
        if multi_labels:
            segs.append(" | ".join(multi_labels))
        lines.append(f"  • {f_info['name']}: {' | '.join(segs)}")

    for o in dict.fromkeys(others):
        lines.append(f"  • {o}")
    return "\n".join(lines)


def get_recorded_room_codes() -> set[str]:
    recorded = {str(f.get("room_code", "")) for f in db["followups"] if f.get("room_code")}
    recorded.update({str(r.get("room_code", "")) for r in db["repairs"] if r.get("room_code")})
    return recorded


def get_first_skipped_behind(flr_code: str, cur_room: str) -> str:
    digits = "".join(filter(str.isdigit, str(cur_room)))
    if len(digits) < 3 or not digits.startswith(flr_code):
        return ""
    cur_num = int(digits)
    start_num = int(flr_code) * 100 + 1
    max_num = int(flr_code) * 100 + FLOORS[flr_code]["count"]
    upper = min(cur_num, max_num + 1)

    recorded = get_recorded_room_codes()
    for r_n in range(start_num, upper):
        r_str = str(r_n)
        if r_str not in recorded:
            return r_str
    return ""


def build_operator_whatsapp(undelivered_pests: list[dict], open_repairs: list[dict]) -> str:
    sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"
    lines = [
        "السلام عليكم ورحمة الله وبركاته 🌹",
        f"🏢 *{LOCATION_TAG}* | *{LOCATION_URDU}*",
        f"المشرف: *{sup_label}* | سپروائزر: *{sup_label}*",
    ]

    if undelivered_pests:
        lines.append(f"\n*🪲 أعطِ دواء حشرات ({len(undelivered_pests)}) — (کیڑے مار دوا دینی ہے):*")
        for p in undelivered_pests:
            rc = str(p.get("room_code", ""))
            if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
                flr = FLOORS[rc[0]]
                lines.append(f"• غرفة *{rc}* ({flr['name']} / {flr['urdu']}) — ✅ نعم | ❌ لا")
            else:
                lines.append(f"• {p['loc']} — ✅ نعم | ❌ لا")

    if open_repairs:
        lines.append(f"\n*🛠️ صيانة مطلوبة ({len(open_repairs)}) — (مرمت کا کام):*")
        for r in open_repairs:
            rc = str(r.get("room_code", ""))
            urdu_act = MAINT_URDU.get(r["item"], r["item"])
            if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
                flr = FLOORS[rc[0]]
                lines.append(f"• غرفة *{rc}* ({flr['urdu']}) : *{r['item']}* ({urdu_act}) — ✅ نعم | ❌ لا")
            else:
                lines.append(f"• {r['loc']} : *{r['item']}* ({urdu_act}) — ✅ نعم | ❌ لا")

    lines.append("\n📲 *رد برقم الغرفة + ✅ عند الانتهاء | کمرہ نمبر + ✅ لکھ کر ریپلائی کریں*")
    return "\n".join(lines)


def build_supervisor_whatsapp(
    all_followups: list[dict],
    open_reps: list[dict],
    fixed_reps: list[dict],
    sup_label: str,
    kpi: dict,
) -> str:
    resolved_states = [
        "تم ✅",
        "📥 في سبت المُسلّم ✅",
        "غرفة نظيفة (تخطي) 🌟",
    ]
    active_f = [f for f in all_followups if f["state"] not in resolved_states]

    cooking_waiting = [f for f in active_f if f["state"] == "🍳 يطبخ — ينزّله في السبت"]
    heater_recs = [f for f in active_f if f["cat"] == "سحب سخان"]
    clean_recs = [f for f in active_f if f["cat"] == "إنذار نظافة"]
    both_recs = [f for f in active_f if f["cat"] == "سخان ونظافة"]
    pest_recs = [f for f in active_f if f["cat"] == "مبيد"]

    done_clean_recs = [f for f in all_followups if f["state"] == "تم ✅"]
    in_basket_recs = [f for f in all_followups if f["state"] == "📥 في سبت المُسلّم ✅"]
    star_recs = [f for f in all_followups if f["cat"] == "نظيفة"]

    lines = [
        "السلام عليكم ورحمة الله وبركاته 🌹",
        f"🏢 *{LOCATION_TAG}* — المشرف: *{sup_label}*",
        f"📅 {now_str()}",
        f"📊 *مؤشرات الأداء (KPIs):* التغطية *{kpi['checked_count']}/{TOTAL_ROOMS}* ({kpi['coverage_pct']}%) | الالتزام: *{kpi['compliance_pct']}%* | للمتابعة: *{len(active_f)}*",
    ]

    # قسم التحسين المستمر (كايزن وباريتو) للتدخل الاستباقي
    kaizen_notes = []
    if kpi["golden_floor"]:
        kaizen_notes.append(f"  • 🏆 الدور الذهبي (تعزيز إيجابي): {kpi['golden_floor']}")
    if kpi["hotspot_floor"]:
        kaizen_notes.append(f"  • 🎯 بؤرة التركيز (باريتو): {kpi['hotspot_floor']}")
    if kpi["top_repair"]:
        kaizen_notes.append(f"  • 🔧 أكثر عطل متكرر: {kpi['top_repair']}")
    if kpi["chronic_rooms"]:
        kaizen_notes.append(f"  • 🔁 غرف متكررة تحتاج متابعة خاصة: {'، '.join(kpi['chronic_rooms'])}")
    if kaizen_notes:
        lines.append("\n*💡 مؤشرات الجودة والتحسين المستمر (Kaizen):*")
        lines.extend(kaizen_notes)

    if cooking_waiting:
        cook_txt = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in cooking_waiting])
        lines.append(f"\n🍳 *يطبخ وقت الجولة (بانتظار وضعه في سبت المُسلّم — {len(cooking_waiting)}):*\n  • {cook_txt}")

    if heater_recs:
        lines.append(f"\n🔌 *سحب سخان — للمراجعة ({len(heater_recs)}):*\n{format_category_by_floor(heater_recs)}")

    if clean_recs:
        lines.append(f"\n🗑️ *إنذار نظافة — للمراجعة ({len(clean_recs)}):*\n{format_category_by_floor(clean_recs)}")

    if both_recs:
        lines.append(f"\n⚠️ *سخان ونظافة — للمراجعة ({len(both_recs)}):*\n{format_category_by_floor(both_recs)}")

    if pest_recs:
        wait_p = [p for p in pest_recs if "بانتظار" in p["state"] or "لم يُسلّم" in p["state"]]
        act_p = [p for p in pest_recs if p["state"] == "بانتظار التشيك"]
        lines.append(f"\n🪲 *طلبات دواء حشرات ({len(pest_recs)}):*")
        if wait_p:
            lines.append(f"  • عند المشغل لم يُسلّم ({len(wait_p)}): {compress_room_ranges([str(x.get('room_code', x['loc'])) for x in wait_p])}")
        if act_p:
            lines.append(f"  • وصل ونراجع بعد 3 أيام ({len(act_p)}): {compress_room_ranges([str(x.get('room_code', x['loc'])) for x in act_p])}")

    if open_reps:
        maint_txt = "، ".join([f"{r.get('room_code', r['loc'])} ({r['item']})" for r in open_reps])
        lines.append(f"\n🛠️ *صيانة مفتوحة ({len(open_reps)}):*\n  • {maint_txt}")

    if in_basket_recs:
        basket_txt = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in in_basket_recs])
        lines.append(f"\n📥 *تم تسليم السخان في سبت المُسلّم ({len(in_basket_recs)}):*\n  • {basket_txt}")

    if done_clean_recs:
        done_txt = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in done_clean_recs])
        lines.append(f"\n✅ *غرف ضبطت وصارت نظيفة — تم التشيك ({len(done_clean_recs)}):*\n  • {done_txt}")

    if star_recs:
        clean_flr_lines = []
        for f_code, f_info in FLOORS.items():
            c_codes = sorted({
                str(x["room_code"])
                for x in star_recs
                if str(x.get("room_code", "")).startswith(f_code)
            })
            if not c_codes:
                continue
            if len(c_codes) >= f_info["count"]:
                clean_flr_lines.append(f"  • {f_info['name']}: كاملة ({f_info['count']}/{f_info['count']}) 🌟")
            else:
                clean_flr_lines.append(f"  • {f_info['name']}: {compress_room_ranges(c_codes)}")
        if clean_flr_lines:
            lines.append(f"\n🌟 *الغرف النظيفة في الجولة ({len(set(x['loc'] for x in star_recs))}):*")
            lines.extend(clean_flr_lines)

    if fixed_reps:
        fx_txt = "، ".join([f"{r.get('room_code', r['loc'])} ({r['item']})" for r in fixed_reps])
        lines.append(f"\n✔️ *صيانة تصلّحت ({len(fixed_reps)}):* {fx_txt}")

    lines.append(f"\nمع التحية والتقدير، *{sup_label}*")
    return "\n".join(lines)


def get_room_status_summary(room_num: str) -> tuple[str, bool]:
    loc = format_room(room_num)
    statuses = []
    has_active = False

    for f in reversed(db["followups"]):
        if f["loc"] == loc:
            has_active = True
            if f["state"] == "تم ✅":
                statuses.append("☑️ ضبطت (تم)")
            elif f["state"] == "📥 في سبت المُسلّم ✅":
                statuses.append("📥 في سبت المُسلّم ✅")
            elif f["state"] == "🍳 يطبخ — ينزّله في السبت":
                statuses.append("🍳 يطبخ (ينزّله في السبت)")
            elif f["cat"] == "نظيفة":
                statuses.append("🌟 نظيفة")
            elif f["cat"] == "مبيد":
                statuses.append("🪲 دواء")
            else:
                rep_s = f" (مرّة {f['count']})" if f.get("count", 1) > 1 else ""
                statuses.append(f"🟠 {f['detail']}{rep_s}")
            break

    for r in db["repairs"]:
        if r["loc"] == loc and r["status"] == "مفتوح":
            has_active = True
            statuses.append(f"🛠️ {r['item']}")

    if statuses:
        return " | ".join(statuses), True
    return "⚪ جاهزة", False


def get_room_label(room_num: str) -> str:
    loc = format_room(room_num)
    for f in reversed(db["followups"]):
        if f["loc"] == loc:
            if f["state"] in ["تم ✅", "📥 في سبت المُسلّم ✅"]:
                return f"☑️ {room_num}"
            if f["state"] == "🍳 يطبخ — ينزّله في السبت":
                return f"🍳 {room_num}"
            if f.get("not_done") or f.get("count", 1) >= 2:
                return f"❗ {room_num}"
            if f["cat"] == "نظيفة":
                return f"🟢 {room_num}"
            if f["cat"] == "مبيد":
                return f"🟣 {room_num}"
            return f"🟠 {room_num}"
    for r in reversed(db["repairs"]):
        if r["loc"] == loc and r["status"] == "مفتوح":
            return f"🔵 {room_num}"
    return room_num


def advance_to_next_room(current_room: str):
    digits = "".join(filter(str.isdigit, str(current_room)))
    if len(digits) >= 3 and digits[0] in FLOORS:
        f_code = digits[0]
        r_idx = int(digits[1:])
        max_r = FLOORS[f_code]["count"]
        if r_idx < max_r:
            st.session_state["sel_room"] = str(int(f_code) * 100 + r_idx + 1)
            st.session_state["floor_done_msg"] = ""
        else:
            st.session_state["floor_done_msg"] = (
                f"🎉 بطل! خلّصت {FLOORS[f_code]['name']} بالكامل ({max_r}/{max_r})"
            )


def set_tab(tab_name: str):
    st.session_state["active_tab"] = tab_name


def select_floor(f_code: str):
    st.session_state["sel_floor"] = f_code
    st.session_state["sel_room"] = f"{f_code}01"
    st.session_state["floor_done_msg"] = ""


def select_room(room_num: str):
    st.session_state["sel_room"] = room_num
    digits = "".join(filter(str.isdigit, str(room_num)))
    if len(digits) >= 3 and digits[0] in FLOORS:
        st.session_state["sel_floor"] = digits[0]
    st.session_state["floor_done_msg"] = ""


def push_undo(action_obj: dict):
    stack = st.session_state.setdefault("undo_stack", [])
    stack.append(action_obj)
    if len(stack) > 30:
        stack.pop(0)


# ==============================================================================
# 5. دوال التسجيل والمسح والتراجع المتعدد
# ==============================================================================
def record_daily(cat: str, label: str):
    raw_room = st.session_state.get("sel_room", "").strip()
    if not raw_room:
        return

    loc = format_room(raw_room)
    ts = now_str()
    now_ep = time.time()
    is_star = cat == "نظيفة"
    is_pest = cat == "مبيد"
    is_drop = cat == "تنزيل سخان"

    with db["lock"]:
        existing_idx = None
        for idx, f in enumerate(db["followups"]):
            if f["loc"] == loc and f["state"] in [
                "بانتظار التشيك",
                "🍳 يطبخ — ينزّله في السبت",
                "📦 بانتظار تسليم المبيد",
                "⚠️ لم يُسلّم المبيد بعد",
                "غرفة نظيفة (تخطي) 🌟",
            ]:
                existing_idx = idx
                break

        if existing_idx is not None and db["followups"][existing_idx]["cat"] == cat:
            advance_to_next_room(raw_room)
            return

        replaced_record = None
        if existing_idx is not None:
            replaced_record = db["followups"].pop(existing_idx)
            old_h_key = f"{loc}_{replaced_record['cat']}"
            if old_h_key in db["history"]:
                db["history"][old_h_key] = max(0, db["history"][old_h_key] - 1)

        h_key = f"{loc}_{cat}"
        db["history"][h_key] = db["history"].get(h_key, 0) + 1
        cnt = db["history"][h_key]

        if is_pest:
            init_state = "📦 بانتظار تسليم المبيد"
            detail_txt = "دواء حشرات"
        elif is_drop:
            init_state = "🍳 يطبخ — ينزّله في السبت"
            detail_txt = "سخان (يخلص طبخ وينزّله في السبت)"
        elif is_star:
            init_state = "غرفة نظيفة (تخطي) 🌟"
            detail_txt = "نظيفة"
        else:
            init_state = "بانتظار التشيك"
            detail_txt = label

        fid = uuid.uuid4().hex[:8]
        db["followups"].append({
            "id": fid,
            "room_code": short_room(raw_room),
            "loc": loc,
            "cat": cat,
            "detail": detail_txt,
            "time": ts,
            "checked_at": "",
            "ts": now_ep,
            "state": init_state,
            "count": cnt,
            "not_done": cnt >= 2 and not is_star and not is_pest and not is_drop,
        })
        db["followups"] = db["followups"][-MAX_RECORDS:]
        save_db()

        push_undo({
            "type": "daily",
            "fid": fid,
            "h_key": h_key,
            "prev_room": raw_room,
            "replaced_rec": replaced_record,
        })

    advance_to_next_room(raw_room)


def record_maint(issue_label: str):
    raw_room = st.session_state.get("sel_room", "").strip()
    if not raw_room:
        return

    loc = format_room(raw_room)
    ts = now_str()

    with db["lock"]:
        for r in db["repairs"]:
            if r["loc"] == loc and r["item"] == issue_label and r["status"] == "مفتوح":
                advance_to_next_room(raw_room)
                return

        h_key = f"{loc}_{issue_label}"
        db["history"][h_key] = db["history"].get(h_key, 0) + 1
        rep = db["history"][h_key]

        tid = uuid.uuid4().hex[:8]
        db["repairs"].append({
            "id": tid,
            "room_code": short_room(raw_room),
            "loc": loc,
            "item": issue_label,
            "time": ts,
            "closed": "",
            "status": "مفتوح",
            "repeat": rep,
        })
        db["repairs"] = db["repairs"][-MAX_RECORDS:]
        save_db()

        push_undo({
            "type": "maint",
            "tid": tid,
            "h_key": h_key,
            "prev_room": raw_room,
        })

    advance_to_next_room(raw_room)


def clear_room_status(room_num: str):
    loc = format_room(room_num)
    with db["lock"]:
        removed_f = [f for f in db["followups"] if f["loc"] == loc]
        removed_r = [r for r in db["repairs"] if r["loc"] == loc and r["status"] == "مفتوح"]
        if not removed_f and not removed_r:
            return

        db["followups"] = [f for f in db["followups"] if f["loc"] != loc]
        db["repairs"] = [r for r in db["repairs"] if not (r["loc"] == loc and r["status"] == "مفتوح")]

        for f in removed_f:
            hk = f"{loc}_{f['cat']}"
            if hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)
        for r in removed_r:
            hk = f"{loc}_{r['item']}"
            if hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)

        save_db()
        push_undo({
            "type": "clear_room",
            "prev_room": room_num,
            "removed_f": removed_f,
            "removed_r": removed_r,
        })


def undo_multi():
    stack = st.session_state.get("undo_stack", [])
    if not stack:
        return
    act = stack.pop()
    with db["lock"]:
        atype = act.get("type")
        if atype == "daily":
            fid = act.get("fid")
            hk = act.get("h_key")
            rep_rec = act.get("replaced_rec")
            db["followups"] = [f for f in db["followups"] if f["id"] != fid]
            if hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)
            if rep_rec:
                db["followups"].append(rep_rec)
                old_k = f"{rep_rec['loc']}_{rep_rec['cat']}"
                db["history"][old_k] = db["history"].get(old_k, 0) + 1
        elif atype == "maint":
            tid = act.get("tid")
            hk = act.get("h_key")
            db["repairs"] = [r for r in db["repairs"] if r["id"] != tid]
            if hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)
        elif atype == "clear_room":
            for f in act.get("removed_f", []):
                db["followups"].append(f)
                hk = f"{f['loc']}_{f['cat']}"
                db["history"][hk] = db["history"].get(hk, 0) + 1
            for r in act.get("removed_r", []):
                db["repairs"].append(r)
                hk = f"{r['loc']}_{r['item']}"
                db["history"][hk] = db["history"].get(hk, 0) + 1
        save_db()

    prev_rm = act.get("prev_room", "")
    if prev_rm:
        st.session_state["sel_room"] = prev_rm
        digits = "".join(filter(str.isdigit, str(prev_rm)))
        if len(digits) >= 3 and digits[0] in FLOORS:
            st.session_state["sel_floor"] = digits[0]
    st.session_state["floor_done_msg"] = ""


# ==============================================================================
# 6. الحسابات والشريط العلوي الثابت
# ==============================================================================
open_reps = [r for r in db["repairs"] if r["status"] == "مفتوح"]
fixed_reps = [r for r in db["repairs"] if r["status"] == "تم الإصلاح"]
cooking_heaters = [f for f in db["followups"] if f["state"] == "🍳 يطبخ — ينزّله في السبت"]
undelivered_pests = [
    f for f in db["followups"] if f["state"] in ["📦 بانتظار تسليم المبيد", "⚠️ لم يُسلّم المبيد بعد"]
]
pending_checks = [f for f in db["followups"] if f["state"] == "بانتظار التشيك"]
resolved_today = [
    f for f in db["followups"] if f["state"] in ["تم ✅", "📥 في سبت المُسلّم ✅"]
]

worker_basket_count = len(undelivered_pests) + len(open_reps)
review_total_count = len(cooking_heaters) + worker_basket_count + len(pending_checks)
undo_len = len(st.session_state.get("undo_stack", []))
kpi_data = compute_kaizen_insights(db["followups"], db["repairs"])

st.markdown(
    f"""
    <div class="top-bar">
        <span>🏢 {LOCATION_TAG} ({kpi_data['coverage_pct']}%)</span>
        <span>🔍 للمراجعة: {review_total_count} &nbsp;|&nbsp; ✅ تم: {len(resolved_today)}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

n_cols = st.columns(3)
n_cols[0].button("1️⃣ الغرف", key="nav_rooms", on_click=set_tab, args=("rooms",), use_container_width=True)
n_cols[1].button(f"2️⃣ المراجعة ({review_total_count})", key="nav_review", on_click=set_tab, args=("review",), use_container_width=True)
n_cols[2].button("3️⃣ واتساب 📲", key="nav_whatsapp", on_click=set_tab, args=("whatsapp",), use_container_width=True)

# ==============================================================================
# الشاشة 1: تلوين الغرف (1️⃣ الغرف) — بساطة آبل المطلقة
# ==============================================================================
if cur_tab == "rooms":
    f_cols = st.columns(6)
    for idx, (f_code, f_info) in enumerate(FLOORS.items()):
        f_cols[idx].button(
            f_info["short"],
            key=f"flr_{f_code}",
            on_click=select_floor,
            args=(f_code,),
            use_container_width=True,
        )

    flr_info = FLOORS[active_flr]
    room_count = flr_info["count"]
    floor_rooms = [str(int(active_flr) * 100 + i) for i in range(1, room_count + 1)]

    for r_start in range(0, room_count, 4):
        g_cols = st.columns(4)
        for c_i in range(4):
            idx_rm = r_start + c_i
            if idx_rm < room_count:
                rm_num = floor_rooms[idx_rm]
                g_cols[c_i].button(
                    get_room_label(rm_num),
                    key=f"rm_{rm_num}",
                    on_click=select_room,
                    args=(rm_num,),
                    use_container_width=True,
                )

    if st.session_state.get("floor_done_msg"):
        st.markdown(
            f'<div class="done-banner">{st.session_state["floor_done_msg"]}</div>',
            unsafe_allow_html=True,
        )

    first_skipped = get_first_skipped_behind(active_flr, active_rm)
    if first_skipped:
        st.button(
            f"👈 نسيت غرفة {first_skipped} — ارجع لها",
            key="btn_jump_missed",
            on_click=select_room,
            args=(first_skipped,),
            use_container_width=True,
        )

    if cooking_heaters:
        q_cols = st.columns(min(3, len(cooking_heaters)))
        for idx, ch in enumerate(cooking_heaters[:3]):
            with q_cols[idx]:
                if st.button(
                    f"📥 {ch['room_code']} بالسبت",
                    key=f"quick_drop_{ch['id']}",
                    use_container_width=True,
                ):
                    mark_heater_in_basket(ch["id"])
                    st.rerun()

    rm_status_txt, rm_has_status = get_room_status_summary(active_rm)
    st.markdown(
        f"""
        <div class="room-hero">
            <div class="room-hero-big">🚪 {format_room(active_rm)}</div>
            <div class="room-hero-sub">{rm_status_txt}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.button(
        "🌟 نظيفة",
        key="b_star",
        on_click=record_daily,
        args=("نظيفة", "نظيفة"),
        use_container_width=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.button("🍳 يطبخ (سبت المُسلّم)", key="b_drop_heater", on_click=record_daily, args=("تنزيل سخان", "سخان (يخلص طبخ وينزّله في السبت)"), use_container_width=True)
        st.button("🗑️ نظافة", key="b_clean", on_click=record_daily, args=("إنذار نظافة", "نظافة"), use_container_width=True)
    with c2:
        st.button("🔌 سحب سخان", key="b_heater", on_click=record_daily, args=("سحب سخان", "سحب سخان"), use_container_width=True)
        st.button("⚠️ سخان + نظافة", key="b_both", on_click=record_daily, args=("سخان ونظافة", "سخان ونظافة"), use_container_width=True)

    st.button(
        "🪲 دواء حشرات",
        key="b_pest",
        on_click=record_daily,
        args=("مبيد", "دواء"),
        use_container_width=True,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.button("❄️ مكيف", key="m_ac", on_click=record_maint, args=("المكيف",), use_container_width=True)
    with m2:
        st.button("💧 موية", key="m_leak", on_click=record_maint, args=("تهريب خفيف",), use_container_width=True)
    with m3:
        st.button("⚡ كهرباء", key="m_elec", on_click=record_maint, args=("كهرباء / فيش",), use_container_width=True)

    if undo_len > 0 or rm_has_status:
        ctrl_cols = st.columns(2 if (undo_len > 0 and rm_has_status) else 1)
        ptr = 0
        if undo_len > 0:
            with ctrl_cols[ptr]:
                st.button(f"↩️ رجوع ({undo_len})", key="btn_undo", on_click=undo_multi, use_container_width=True)
            ptr += 1
        if rm_has_status:
            with ctrl_cols[ptr]:
                st.button("🧹 مسح الغرفة", key="btn_clear_room", on_click=clear_room_status, args=(active_rm,), use_container_width=True)

# ==============================================================================
# الشاشة 2: المراجعة (2️⃣ المراجعة) — Kanban ومتابعة التدفق
# ==============================================================================
elif cur_tab == "review":
    if not cooking_heaters and not undelivered_pests and not open_reps and not pending_checks and not resolved_today:
        st.markdown(
            '<div class="done-banner">🏆 ممتاز! لا توجد غرف تحتاج مراجعة الآن</div>',
            unsafe_allow_html=True,
        )

    if cooking_heaters:
        st.markdown("##### 🍳 بانتظار وضعه في سبت المُسلّم (بدون ID)")
        for dh in reversed(cooking_heaters):
            st.markdown(
                f"<div class='task-card task-due'><b>🍳 {dh['loc']}</b> — كان يطبخ (ينزّله في السبت تحت)</div>",
                unsafe_allow_html=True,
            )
            dh1, dh2 = st.columns(2)
            with dh1:
                if st.button("📥 حطّه بالسبت ✅", key=f"drop_ok_{dh['id']}", use_container_width=True):
                    mark_heater_in_basket(dh["id"])
                    st.rerun()
            with dh2:
                if st.button("❌ ما نزّله", key=f"drop_no_{dh['id']}", use_container_width=True):
                    with db["lock"]:
                        dh["cat"] = "سحب سخان"
                        dh["detail"] = "سحب سخان (ما نزّله في السبت)"
                        dh["state"] = "بانتظار التشيك"
                        hk = f"{dh['loc']}_سحب سخان"
                        db["history"][hk] = db["history"].get(hk, 1) + 1
                        dh["count"] = db["history"][hk]
                        dh["not_done"] = True
                        dh["ts"] = time.time()
                        save_db()
                    st.rerun()

    if undelivered_pests or open_reps:
        st.markdown("##### 👷 عند المشغل (هل وصل الدواء / تصلّح العطل؟)")
        if len(undelivered_pests) >= 2:
            if st.button(f"✅ الكل وصل ({len(undelivered_pests)})", key="deliv_all_pests", use_container_width=True):
                with db["lock"]:
                    now_ep = time.time()
                    now_t = now_str()
                    for p in undelivered_pests:
                        p["state"] = "بانتظار التشيك"
                        p["ts"] = now_ep
                        p["time"] = now_t
                    save_db()
                st.rerun()

        for p in reversed(undelivered_pests):
            st.markdown(f"<div class='task-card task-worker'><b>🪲 {p['loc']}</b> — دواء حشرات</div>", unsafe_allow_html=True)
            d1, d2 = st.columns(2)
            with d1:
                if st.button("✅ وصل", key=f"deliv_ok_{p['id']}", use_container_width=True):
                    with db["lock"]:
                        p["state"] = "بانتظار التشيك"
                        p["ts"] = time.time()
                        p["time"] = now_str()
                        save_db()
                    st.rerun()
            with d2:
                if st.button("❌ ما وصل", key=f"deliv_no_{p['id']}", use_container_width=True):
                    with db["lock"]:
                        p["state"] = "⚠️ لم يُسلّم المبيد بعد"
                        save_db()
                    st.rerun()

        for r in reversed(open_reps):
            st.markdown(f"<div class='task-card task-worker'><b>🛠️ {r['loc']}</b> — {r['item']}</div>", unsafe_allow_html=True)
            r1, r2 = st.columns(2)
            with r1:
                if st.button("✅ تصلّح", key=f"chk_ok_rep_{r['id']}", use_container_width=True):
                    with db["lock"]:
                        r["status"] = "تم الإصلاح"
                        r["closed"] = now_str()
                        save_db()
                    st.rerun()
            with r2:
                if st.button("❌ ما تصلّح", key=f"chk_no_rep_{r['id']}", use_container_width=True):
                    with db["lock"]:
                        r["repeat"] = r.get("repeat", 1) + 1
                        save_db()
                    st.rerun()

    if pending_checks:
        st.markdown("##### 🔍 مراجعة النظافة والسخانات (كل 3 أيام)")
        sorted_checks = sorted(
            pending_checks,
            key=lambda x: (x.get("count", 1), days_since(x.get("ts", 0))),
            reverse=True,
        )
        for f in sorted_checks:
            d_passed = days_since(f.get("ts", 0))
            cnt = f.get("count", 1)
            is_due = d_passed >= CHECK_CYCLE_DAYS
            is_rep = f.get("not_done") or cnt >= 2
            card_cls = "task-card task-repeat" if is_rep else ("task-card task-due" if is_due else "task-card")
            age_badge = f"🔔 مرّ {d_passed} أيام (راجع الآن)" if is_due else f"⏳ مرّ {d_passed} يوم"
            attempt_badge = f" • ❗ مرّة {cnt}" if cnt > 1 else " • مرّة 1"

            st.markdown(
                f"<div class='{card_cls}'><b>{f['loc']}</b> — {f['detail']}{attempt_badge}<br>"
                f"<small style='color:#fbbf24;'>{age_badge}</small></div>",
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ تم (ضبطت)", key=f"chk_ok_{f['id']}", use_container_width=True):
                    with db["lock"]:
                        f["state"] = "تم ✅"
                        f["checked_at"] = now_str()
                        f["not_done"] = False
                        save_db()
                    st.rerun()
            with c2:
                if st.button("❌ ما تم", key=f"chk_no_{f['id']}", use_container_width=True):
                    with db["lock"]:
                        h_key = f"{f['loc']}_{f['cat']}"
                        db["history"][h_key] = db["history"].get(h_key, 1) + 1
                        f["count"] = db["history"][h_key]
                        f["not_done"] = True
                        f["ts"] = time.time()
                        f["checked_at"] = now_str()
                        save_db()
                    st.rerun()

    if resolved_today:
        st.markdown("---")
        st.markdown(f"##### ✅ تم الإنجاز والمراجعة ({len(resolved_today)})")
        for res in reversed(resolved_today):
            st.markdown(
                f"<div class='task-card task-resolved'>✅ <b>{res['loc']}</b> — {res['detail']} ({res['state']})</div>",
                unsafe_allow_html=True,
            )

# ==============================================================================
# الشاشة 3: لوحة كايزن (KPIs + Pareto) والإرسال للواتساب (3️⃣ واتساب 📲)
# ==============================================================================
elif cur_tab == "whatsapp":
    sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"

    # بطاقة التحليلات الذكية (Kaizen & Pareto & TQM)
    golden_line = f"<br>🏆 <b>الدور الذهبي:</b> {kpi_data['golden_floor']}" if kpi_data["golden_floor"] else ""
    hotspot_line = f"<br>🎯 <b>بؤرة التركيز (باريتو):</b> {kpi_data['hotspot_floor']}" if kpi_data["hotspot_floor"] else ""
    repair_line = f"<br>🔧 <b>أكثر عطل متكرر:</b> {kpi_data['top_repair']}" if kpi_data["top_repair"] else ""
    chronic_line = (
        f"<br>🔁 <b>غرف متكررة (AAR):</b> {'، '.join(kpi_data['chronic_rooms'])}"
        if kpi_data["chronic_rooms"]
        else ""
    )

    st.markdown(
        f"""
        <div class="kaizen-box">
            <b>📊 لوحة الجودة والتحسين المستمر (Kaizen & KPIs):</b><br>
            • التغطية: <b>{kpi_data['checked_count']}/{TOTAL_ROOMS}</b> ({kpi_data['coverage_pct']}%) | الالتزام: <b>{kpi_data['compliance_pct']}%</b>
            {golden_line}{hotspot_line}{repair_line}{chronic_line}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if worker_basket_count > 0:
        op_msg = build_operator_whatsapp(undelivered_pests, open_reps)
        st.markdown(
            f'<a href="{wa_app_url(op_msg)}" class="wa-btn-worker">👷 1. أرسل طلبات المشغل ({worker_basket_count}) 📲</a>',
            unsafe_allow_html=True,
        )

    sup_msg = build_supervisor_whatsapp(
        db["followups"],
        open_reps,
        fixed_reps,
        sup_label,
        kpi_data,
    )
    st.markdown(
        f'<a href="{wa_app_url(sup_msg)}" class="wa-btn">📋 2. أرسل التقرير للواتساب 📲</a>',
        unsafe_allow_html=True,
    )

    with st.expander("👁️ قراءة التقرير قبل الإرسال"):
        st.text_area("التقرير:", value=sup_msg, height=220, label_visibility="collapsed")

    with st.expander("📥 رابط ملصق سبت المُسلّم (لتسجيل الطالب ذاتياً بدون ID)"):
        st.caption("أضف ?basket=1 في نهاية رابط موقعك وضعه في QR أو NFC على سلة التسليم تحت:")
        st.code("https://رابط-تطبيقك.streamlit.app/?basket=1", language="text")

    if st.button("🌅 يوم جديد (احفظ الغرف اللي تحتاج مراجعة)", use_container_width=True):
        with db["lock"]:
            db["repairs"] = [r for r in db["repairs"] if r["status"] == "مفتوح"]
            db["followups"] = [
                f
                for f in db["followups"]
                if f["state"] in [
                    "بانتظار التشيك",
                    "🍳 يطبخ — ينزّله في السبت",
                    "📦 بانتظار تسليم المبيد",
                    "⚠️ لم يُسلّم المبيد بعد",
                ]
            ]
            save_db()
        st.session_state["undo_stack"].clear()
        st.session_state["floor_done_msg"] = ""
        st.rerun()

    if st.checkbox("تأكيد مسح كل السجلات"):
        if st.button("🗑️ مسح الكل", use_container_width=True):
            with db["lock"]:
                db["repairs"].clear()
                db["followups"].clear()
                db["history"].clear()
                save_db()
            st.session_state["undo_stack"].clear()
            st.session_state["floor_done_msg"] = ""
            st.rerun()
