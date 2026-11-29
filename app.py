from datetime import datetime, timedelta, timezone
import json
import os
import threading
import time
import urllib.parse
import uuid
import streamlit as st

# ==============================================================================
# 1. الإعدادات وخريطة السكن (90 غرفة)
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
if "undo_stack" not in st.session_state:
    st.session_state["undo_stack"] = []

active_flr = st.session_state["sel_floor"]
active_rm = st.session_state["sel_room"]

# ==============================================================================
# 2. التصميم البصري فائق البساطة (أزرار كبيرة + ألوان واضحة + بدون تشتيت)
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
    max-width: 430px !important;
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
    height: 56px !important;
    width: 100% !important;
    padding: 0 4px !important;
    font-size: 1.05em !important;
    font-weight: 900 !important;
    border-radius: 15px !important;
    margin-bottom: 4px !important;
    background: #161f30 !important;
    color: #f8fafc !important;
    border: 2px solid rgba(255, 255, 255, 0.14) !important;
    white-space: nowrap !important;
}}
div.stButton > button:active {{
    transform: scale(0.95) !important;
}}

/* شريط الأدوار */
div[class*="st-key-flr_"] button {{
    height: 42px !important;
    font-size: 0.92em !important;
    border-radius: 11px !important;
    background: #111827 !important;
}}
div.st-key-flr_{active_flr} button {{
    background: #10b981 !important;
    color: #022c22 !important;
    border-color: #10b981 !important;
}}

/* شبكة الغرف */
div[class*="st-key-rm_"] button {{
    height: 42px !important;
    font-size: 0.92em !important;
    border-radius: 11px !important;
    background: #111827 !important;
}}
div.st-key-rm_{active_rm} button {{
    border: 3px solid #10b981 !important;
    background: rgba(16, 185, 129, 0.28) !important;
    color: #ecfdf5 !important;
}}

/* زر نظيفة (أخضر ضخم) */
div.st-key-b_star button {{
    height: 60px !important;
    font-size: 1.2em !important;
    background: rgba(16, 185, 129, 0.22) !important;
    border: 2.5px solid #10b981 !important;
    color: #6ee7b7 !important;
}}

/* أزرار سخان ونظافة (برتقالي) */
div.st-key-b_heater button, div.st-key-b_clean button, div.st-key-b_both button {{
    background: rgba(245, 158, 11, 0.18) !important;
    border-color: rgba(251, 191, 36, 0.6) !important;
    color: #fde68a !important;
}}

/* زر دواء (بنفسجي) */
div.st-key-b_pest button {{
    background: rgba(168, 85, 247, 0.2) !important;
    border-color: rgba(192, 132, 252, 0.65) !important;
    color: #e9d5ff !important;
}}

/* أزرار صيانة (أزرق) */
div.st-key-m_ac button, div.st-key-m_leak button, div.st-key-m_elec button {{
    height: 48px !important;
    font-size: 0.95em !important;
    background: rgba(14, 165, 233, 0.16) !important;
    border-color: rgba(56, 189, 248, 0.5) !important;
    color: #bae6fd !important;
}}

/* زر الرجوع وزر مسح الغرفة */
div.st-key-btn_undo button {{
    height: 48px !important;
    background: rgba(244, 63, 94, 0.18) !important;
    border: 1.5px solid #f43f5e !important;
    color: #fda4af !important;
}}
div.st-key-btn_clear_room button {{
    height: 48px !important;
    background: rgba(148, 163, 184, 0.16) !important;
    border: 1.5px solid #94a3b8 !important;
    color: #e2e8f0 !important;
}}

/* زر التذكير بالغرفة المنسية */
div.st-key-btn_jump_missed button {{
    height: 46px !important;
    background: rgba(245, 158, 11, 0.22) !important;
    border: 2px solid #fbbf24 !important;
    color: #fef08a !important;
}}

/* أزرار الصح والخطأ في المراجعة */
div[class*="st-key-deliv_ok_"] button,
div[class*="st-key-chk_ok_"] button {{
    height: 54px !important;
    background: rgba(16, 185, 129, 0.22) !important;
    border: 2px solid #10b981 !important;
    color: #6ee7b7 !important;
    font-size: 1.05em !important;
}}
div[class*="st-key-deliv_no_"] button,
div[class*="st-key-chk_no_"] button {{
    height: 54px !important;
    background: rgba(244, 63, 94, 0.18) !important;
    border: 2px solid rgba(244, 63, 94, 0.6) !important;
    color: #fda4af !important;
    font-size: 1.05em !important;
}}

button[data-baseweb="tab"] {{
    flex: 1 !important;
    justify-content: center !important;
    font-weight: 900 !important;
    font-size: 0.96em !important;
}}

.top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 8px 12px;
    margin-bottom: 6px;
    font-weight: 900;
    font-size: 0.92em;
}}

.room-hero {{
    background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%);
    border: 2.5px solid #10b981;
    border-radius: 16px;
    padding: 10px;
    margin: 5px 0 6px 0;
    text-align: center;
}}
.room-hero-big {{
    font-size: 1.45em;
    font-weight: 900;
    color: #ecfdf5;
}}
.room-hero-sub {{
    font-size: 0.88em;
    color: #a7f3d0;
    margin-top: 2px;
    font-weight: 800;
}}

.done-banner {{
    background: rgba(16, 185, 129, 0.22);
    border: 2px solid #34d399;
    border-radius: 13px;
    padding: 10px;
    margin: 6px 0;
    text-align: center;
    font-weight: 900;
    font-size: 1.0em;
    color: #a7f3d0;
}}

.task-card {{
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 13px;
    padding: 10px 12px;
    margin-top: 6px;
    margin-bottom: 4px;
    font-size: 0.98em;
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
# 3. قاعدة البيانات والمحرك الحسابي الذكي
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


def compress_room_ranges(codes: list[str]) -> str:
    """ضغط الأرقام المتتالية (301..305 -> 301 إلى 305) لاختصار رسائل واتساب"""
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
    """تجميع الغرف حسب الدور مع إظهار التكرار (×2) إن وجد"""
    if not items:
        return ""
    by_flr = {f_code: [] for f_code in FLOORS}
    others = []

    for it in items:
        rc = str(it.get("room_code", ""))
        cnt = it.get("count", 1)
        label = f"{rc} (×{cnt})" if cnt > 1 else rc
        if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
            by_flr[rc[0]].append((rc, cnt, label))
        else:
            others.append(f"{it['loc']} (×{cnt})" if cnt > 1 else it["loc"])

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
    """يبحث فقط في الغرف التي تجاوزتها خلفك في نفس الدور؛ وإذا لم تتجاوز شيئاً لا يظهر"""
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
    """رسالة واضحة للمشغل بالعربي والأوردو في أقل عدد أسطر"""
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
) -> str:
    """تقرير واتساب صافي ومباشر: يوضح هنا سخان، هنا نظافة، وما يحتاج مراجعة بأقل كلام"""
    active_f = [
        f for f in all_followups if f["state"] not in ["تم ✅", "غرفة نظيفة (تخطي) 🌟"]
    ]
    heater_recs = [f for f in active_f if f["cat"] == "سحب سخان"]
    clean_recs = [f for f in active_f if f["cat"] == "إنذار نظافة"]
    both_recs = [f for f in active_f if f["cat"] == "سخان ونظافة"]
    pest_recs = [f for f in active_f if f["cat"] == "مبيد"]
    done_recs = [f for f in all_followups if f["state"] == "تم ✅"]
    star_recs = [f for f in all_followups if f["cat"] == "نظيفة"]

    # الحساب الذكي
    total_checked_rooms = len(set(f["loc"] for f in all_followups))
    clean_rooms_count = len(set(f["loc"] for f in all_followups if f["cat"] == "نظيفة" or f["state"] == "تم ✅"))
    clean_pct = round((clean_rooms_count / total_checked_rooms) * 100) if total_checked_rooms else 0
    due_now = [f for f in active_f if f["state"] == "بانتظار التشيك" and days_since(f.get("ts", 0)) >= CHECK_CYCLE_DAYS]

    lines = [
        "السلام عليكم ورحمة الله وبركاته 🌹",
        f"🏢 *{LOCATION_TAG}* — المشرف: *{sup_label}*",
        f"📅 {now_str()}",
        f"📊 *الخلاصة:* فحصنا *{total_checked_rooms}* من {TOTAL_ROOMS} غرفة | الالتزام: *{clean_pct}%* | للمراجعة: *{len(active_f)}*",
    ]

    if due_now:
        due_codes = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in due_now])
        lines.append(f"\n🔔 *تحتاج مراجعة اليوم (مرّ 3 أيام — {len(due_now)}):*\n  • {due_codes}")

    if heater_recs:
        lines.append(f"\n🔌 *هنا سخان — للمراجعة ({len(heater_recs)}):*\n{format_category_by_floor(heater_recs)}")

    if clean_recs:
        lines.append(f"\n🗑️ *هنا نظافة — للمراجعة ({len(clean_recs)}):*\n{format_category_by_floor(clean_recs)}")

    if both_recs:
        lines.append(f"\n⚠️ *هنا سخان ونظافة — للمراجعة ({len(both_recs)}):*\n{format_category_by_floor(both_recs)}")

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

    if done_recs:
        done_txt = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in done_recs])
        lines.append(f"\n✅ *تمت المراجعة والوضع سليم ({len(done_recs)}):*\n  • {done_txt}")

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
            lines.append(f"\n🌟 *الغرف النظيفة ({len(set(x['loc'] for x in star_recs))}):*")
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
                statuses.append("☑️ سليمة")
            elif f["cat"] == "نظيفة":
                statuses.append("🌟 نظيفة")
            elif f["cat"] == "مبيد":
                statuses.append("🪲 دواء")
            else:
                rep_s = f" ×{f['count']}" if f.get("count", 1) > 1 else ""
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
            if f["state"] == "تم ✅":
                return f"☑️ {room_num}"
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
# 4. دوال التسجيل والمسح والتراجع المتعدد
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

    with db["lock"]:
        existing_idx = None
        for idx, f in enumerate(db["followups"]):
            if f["loc"] == loc and f["state"] in [
                "بانتظار التشيك",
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
            "not_done": cnt >= 2 and not is_star and not is_pest,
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
# 5. الواجهة (3 خطوات واضحة لعمر 5 سنوات — بدون أي تشتيت)
# ==============================================================================
open_reps = [r for r in db["repairs"] if r["status"] == "مفتوح"]
fixed_reps = [r for r in db["repairs"] if r["status"] == "تم الإصلاح"]
undelivered_pests = [
    f for f in db["followups"] if f["state"] in ["📦 بانتظار تسليم المبيد", "⚠️ لم يُسلّم المبيد بعد"]
]
pending_checks = [f for f in db["followups"] if f["state"] == "بانتظار التشيك"]
worker_basket_count = len(undelivered_pests) + len(open_reps)
undo_len = len(st.session_state.get("undo_stack", []))

st.markdown(
    f"""
    <div class="top-bar">
        <span>🏢 {LOCATION_TAG}</span>
        <span>🔍 للمراجعة: {len(pending_checks)} &nbsp;|&nbsp; 👷 للمشغل: {worker_basket_count}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs([
    "1️⃣ الغرف",
    f"2️⃣ المراجعة ({worker_basket_count + len(pending_checks)})",
    "3️⃣ واتساب 📲",
])

# --- الخطوة 1: شاشة التلوين البسيطة ---
with tab1:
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

    # يظهر فقط إذا تجاوزت غرفة خلفك بدون تسجيل (ولا يذكّرك بالغرف التي أمامك)
    first_skipped = get_first_skipped_behind(active_flr, active_rm)
    if first_skipped:
        st.button(
            f"👈 نسيت غرفة {first_skipped} — ارجع لها",
            key="btn_jump_missed",
            on_click=select_room,
            args=(first_skipped,),
            use_container_width=True,
        )

    # بطاقة الغرفة الحالية بحجم واضح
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

    # زر نظيفة الضخم
    st.button(
        "🌟 نظيفة",
        key="b_star",
        on_click=record_daily,
        args=("نظيفة", "نظيفة"),
        use_container_width=True,
    )

    # أزرار سخان ونظافة ودواء
    c1, c2 = st.columns(2)
    with c1:
        st.button("🔌 سخان", key="b_heater", on_click=record_daily, args=("سحب سخان", "سخان"), use_container_width=True)
        st.button("⚠️ سخان + نظافة", key="b_both", on_click=record_daily, args=("سخان ونظافة", "سخان ونظافة"), use_container_width=True)
    with c2:
        st.button("🗑️ نظافة", key="b_clean", on_click=record_daily, args=("إنذار نظافة", "نظافة"), use_container_width=True)
        st.button("🪲 دواء", key="b_pest", on_click=record_daily, args=("مبيد", "دواء"), use_container_width=True)

    # أزرار الصيانة الثلاثة
    m1, m2, m3 = st.columns(3)
    with m1:
        st.button("❄️ مكيف", key="m_ac", on_click=record_maint, args=("المكيف",), use_container_width=True)
    with m2:
        st.button("💧 موية", key="m_leak", on_click=record_maint, args=("تهريب خفيف",), use_container_width=True)
    with m3:
        st.button("⚡ كهرباء", key="m_elec", on_click=record_maint, args=("كهرباء / فيش",), use_container_width=True)

    # زر الرجوع وزر مسح الغرفة (تظهر عند الحاجة فقط)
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

# --- الخطوة 2: المراجعة (✅ تم / ❌ ما تم) ---
with tab2:
    if not undelivered_pests and not open_reps and not pending_checks:
        st.markdown(
            '<div class="done-banner">🏆 ممتاز! لا توجد غرف تحتاج مراجعة الآن</div>',
            unsafe_allow_html=True,
        )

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
        st.markdown("##### 🔍 غرف تحتاج مراجعة (سخان / نظافة / دواء)")
        sorted_checks = sorted(
            pending_checks,
            key=lambda x: days_since(x.get("ts", 0)),
            reverse=True,
        )
        for f in sorted_checks:
            d_passed = days_since(f.get("ts", 0))
            is_due = d_passed >= CHECK_CYCLE_DAYS
            is_rep = f.get("not_done") or f.get("count", 1) >= 2
            card_cls = "task-card task-repeat" if is_rep else ("task-card task-due" if is_due else "task-card")
            age_badge = f"🔔 مرّ {d_passed} أيام (راجع الآن)" if is_due else f"⏳ مرّ {d_passed} يوم"
            rep_badge = f" • ×{f['count']}" if f.get("count", 1) > 1 else ""

            st.markdown(
                f"<div class='{card_cls}'><b>{f['loc']}</b> — {f['detail']}{rep_badge}<br>"
                f"<small style='color:#fbbf24;'>{age_badge}</small></div>",
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ تم", key=f"chk_ok_{f['id']}", use_container_width=True):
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

# --- الخطوة 3: الإرسال للواتساب بلمسة واحدة ---
with tab3:
    sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"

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
    )
    st.markdown(
        f'<a href="{wa_app_url(sup_msg)}" class="wa-btn">📋 2. أرسل التقرير للواتساب 📲</a>',
        unsafe_allow_html=True,
    )

    with st.expander("👁️ قراءة التقرير قبل الإرسال"):
        st.text_area("التقرير:", value=sup_msg, height=220, label_visibility="collapsed")

    if st.button("🌅 يوم جديد (احفظ الغرف اللي تحتاج مراجعة)", use_container_width=True):
        with db["lock"]:
            db["repairs"] = [r for r in db["repairs"] if r["status"] == "مفتوح"]
            db["followups"] = [
                f
                for f in db["followups"]
                if f["state"] in ["بانتظار التشيك", "📦 بانتظار تسليم المبيد", "⚠️ لم يُسلّم المبيد بعد"]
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
