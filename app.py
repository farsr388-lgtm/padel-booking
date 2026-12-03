from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import os
import threading
import time
import urllib.parse
import urllib.request
import uuid
import streamlit as st

# ==============================================================================
# 1. الثوابت المركزية، معايير الجودة (ISO)، وحواجز المخاطر (SLA & FMEA)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
LOCATION_TAG = "سكن جامعة 3"
LOCATION_URDU = "یونیورسٹی ہاسٹل 3"
SUPERVISOR_NAME = "فارس العصيمي"
DATA_FILE = "sakan_u3_pro.json"
CLOUD_DOC_ID = "sakan_u3_main"
MAX_RECORDS = 200
MAX_AUDIT_LOGS = 500
CHECK_CYCLE_DAYS = 3       # دورة مراجعة الملاحظات (Sprint)
CLEAN_RESET_DAYS = 5       # مدة اختفاء الغرفة النظيفة قبل عودتها بيضاء تلقائياً
SLA_HOURS = 48             # الحد الأقصى لاستجابة المشغّل قبل تصعيد المخاطر (48 ساعة)

# ثوابت الحالات
ST_CLEAN = "غرفة نظيفة (تخطي) 🌟"
ST_LOCKED = "🔒 مقفلة"
ST_COOKING = "🍳 يطبخ — ينزّله في السبت"
ST_BASKET = "📥 في سبت المُسلّم ✅"
ST_CHECK = "بانتظار التشيك"
ST_PEST_WAIT = "📦 بانتظار تسليم المبيد"
ST_PEST_LATE = "⚠️ لم يُسلّم المبيد بعد"
ST_DONE = "تم ✅"

VANISH_STATES = {ST_CLEAN, ST_DONE, ST_BASKET}
RESOLVED_STATES = {ST_DONE, ST_BASKET, ST_CLEAN}
REPLACEABLE_STATES = {ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE, ST_CLEAN, ST_LOCKED}
KEEP_NEXT_DAY_STATES = {ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE}
VIOLATION_CATS = {"سحب سخان", "إنذار نظافة", "سخان ونظافة", "تنزيل سخان"}

# أسباب إيشيكاوا الجذرية لتكرار المخالفات
ROOT_CAUSES_ISHIKAWA = [
    "نقص تجهيزات بالمبنى",
    "عدم وضوح التعليمات",
    "تأخر صيانة سابقة",
    "تكرار مخالفة متعمدة",
]

# معيار ISO 9001 الموحد للفحص الميداني بين المشرف والمشرف المساعد
ISO_STANDARD_RULES = (
    "1) خلو الغرفة تماماً من أجهزة الطبخ المكشوفة.\n"
    "2) نظافة الأرضية وعدم تكدس النفايات أو بقايا الطعام.\n"
    "3) سلامة المكيف والسباكة والكهرباء دون تسريب أو عبث."
)

FLOORS = {
    "1": {"short": "M2", "name": "الدور M2", "urdu": "ایم ٹو فلور M2", "count": 7},
    "2": {"short": "M", "name": "الدور M", "urdu": "ایم فلور M", "count": 7},
    "3": {"short": "د1", "name": "الدور الأول", "urdu": "پہلی منزل 1", "count": 19},
    "4": {"short": "د2", "name": "الدور الثاني", "urdu": "دوسری منزل 2", "count": 19},
    "5": {"short": "د3", "name": "الدور الثالث", "urdu": "تیسری منزل 3", "count": 19},
    "6": {"short": "د4", "name": "الدور الرابع", "urdu": "چوتھی منزل 4", "count": 19},
}

TOTAL_ROOMS = sum(f["count"] for f in FLOORS.values())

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

for k, v in [
    ("sel_floor", "1"),
    ("sel_room", "101"),
    ("active_tab", "rooms"),
    ("undo_stack", []),
    ("show_hidden", False),
    ("shield_block_msg", ""),
]:
    if k not in st.session_state:
        st.session_state[k] = v

active_flr = st.session_state["sel_floor"]
active_rm = st.session_state["sel_room"]
cur_tab = st.session_state["active_tab"]

is_basket_kiosk = False
try:
    is_basket_kiosk = str(st.query_params.get("basket", "")) == "1"
except Exception:
    pass

# ==============================================================================
# 2. التصميم البصري المدمج (أقل ضغطات + وضوح تام + مؤشرات المخاطر)
# ==============================================================================
st.markdown(
    f"""
<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="InputInstructions"] {{ display: none !important; }}
html, body, .stApp {{
    direction: rtl; text-align: right;
    background-color: #0b0f19 !important; color: #f8fafc !important;
    font-family: -apple-system, BlinkMacSystemFont, "Cairo", sans-serif;
    overflow-x: hidden !important;
}}
.block-container {{ max-width: 435px !important; width: 100% !important; padding: 0.35rem 0.6rem 2rem 0.6rem !important; margin: 0 auto !important; }}
div[data-testid="stHorizontalBlock"] {{ display: flex !important; flex-direction: row !important; flex-wrap: nowrap !important; gap: 6px !important; width: 100% !important; }}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{ flex: 1 1 0% !important; min-width: 0 !important; width: auto !important; }}
div.stButton {{ width: 100% !important; }}
div.stButton > button {{
    height: 54px !important; width: 100% !important; padding: 0 4px !important;
    font-size: 1.01em !important; font-weight: 900 !important; border-radius: 14px !important;
    margin-bottom: 4px !important; background: #161f30 !important; color: #f8fafc !important;
    border: 2px solid rgba(255, 255, 255, 0.14) !important; white-space: nowrap !important;
}}
div.stButton > button:active {{ transform: scale(0.95) !important; }}
div[class*="st-key-nav_"] button {{ height: 46px !important; font-size: 0.94em !important; border-radius: 12px !important; background: #111827 !important; border: 1.5px solid rgba(255, 255, 255, 0.14) !important; }}
div.st-key-nav_{cur_tab} button {{ background: #10b981 !important; color: #022c22 !important; border-color: #10b981 !important; }}
div[class*="st-key-flr_"] button {{ height: 41px !important; font-size: 0.91em !important; border-radius: 11px !important; background: #111827 !important; }}
div.st-key-flr_{active_flr} button {{ background: #0ea5e9 !important; color: #082f49 !important; border-color: #38bdf8 !important; }}
div[class*="st-key-rm_"] button {{ height: 41px !important; font-size: 0.9em !important; border-radius: 11px !important; background: #111827 !important; }}
div.st-key-rm_{active_rm} button {{ border: 3px solid #10b981 !important; background: rgba(16, 185, 129, 0.28) !important; color: #ecfdf5 !important; }}

/* زر نظيفة الضخم بعرض كامل */
div.st-key-b_star button {{ height: 60px !important; font-size: 1.2em !important; background: rgba(16, 185, 129, 0.24) !important; border: 2.5px solid #10b981 !important; color: #6ee7b7 !important; }}

/* زر الإنهاء الجماعي السريع */
div.st-key-btn_batch_clean button {{ height: 44px !important; font-size: 0.93em !important; background: rgba(16, 185, 129, 0.14) !important; border: 1.5px dashed #34d399 !important; color: #a7f3d0 !important; }}

div.st-key-b_drop_heater button {{ background: rgba(234, 179, 8, 0.2) !important; border-color: #eab308 !important; color: #fef08a !important; }}
div.st-key-b_heater button, div.st-key-b_clean button, div.st-key-b_both button {{ background: rgba(245, 158, 11, 0.16) !important; border-color: rgba(251, 191, 36, 0.55) !important; color: #fde68a !important; }}
div.st-key-b_pest button {{ height: 50px !important; background: rgba(168, 85, 247, 0.2) !important; border-color: rgba(192, 132, 252, 0.65) !important; color: #e9d5ff !important; }}
div.st-key-m_ac button, div.st-key-m_leak button, div.st-key-m_elec button {{ height: 47px !important; font-size: 0.94em !important; background: rgba(14, 165, 233, 0.16) !important; border-color: rgba(56, 189, 248, 0.5) !important; color: #bae6fd !important; }}
div[class*="st-key-quick_drop_"] button, div[class*="st-key-kiosk_drop_"] button {{ height: 50px !important; background: rgba(234, 179, 8, 0.2) !important; border: 2px solid #eab308 !important; color: #fef08a !important; font-size: 0.98em !important; }}

/* أزرار اختيار السبب الجذري (إيشيكاوا) المدمجة */
div[class*="st-key-rc_"] button {{ height: 38px !important; font-size: 0.81em !important; border-radius: 10px !important; background: #1e293b !important; border: 1.5px solid #6366f1 !important; color: #c7d2fe !important; }}

/* صف التحكم السفلي: مقفلة + رجوع + مسح */
div.st-key-b_locked button {{ height: 46px !important; font-size: 0.94em !important; background: rgba(148, 163, 184, 0.16) !important; border: 1.5px solid #64748b !important; color: #e2e8f0 !important; }}
div.st-key-btn_undo button {{ height: 46px !important; font-size: 0.94em !important; background: rgba(244, 63, 94, 0.18) !important; border: 1.5px solid #f43f5e !important; color: #fda4af !important; }}
div.st-key-btn_clear_room button {{ height: 46px !important; font-size: 0.94em !important; background: rgba(148, 163, 184, 0.12) !important; border: 1.5px solid #475569 !important; color: #cbd5e1 !important; }}

div.st-key-btn_toggle_hidden button {{ height: 40px !important; font-size: 0.86em !important; background: #111827 !important; border: 1px dashed #475569 !important; color: #94a3b8 !important; }}
div[class*="st-key-deliv_ok_"] button, div[class*="st-key-chk_ok_"] button, div[class*="st-key-drop_ok_"] button {{ height: 52px !important; background: rgba(16, 185, 129, 0.24) !important; border: 2px solid #10b981 !important; color: #6ee7b7 !important; font-size: 1.02em !important; }}
div[class*="st-key-deliv_no_"] button, div[class*="st-key-chk_no_"] button, div[class*="st-key-drop_no_"] button {{ height: 52px !important; background: rgba(244, 63, 94, 0.18) !important; border: 2px solid rgba(244, 63, 94, 0.6) !important; color: #fda4af !important; font-size: 1.02em !important; }}

.top-bar {{ display: flex; justify-content: space-between; align-items: center; background: #111827; border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px; padding: 7px 12px; margin-bottom: 6px; font-weight: 900; font-size: 0.88em; }}
.radar-bar {{ display: flex; justify-content: space-between; align-items: center; background: rgba(30, 41, 59, 0.65); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; padding: 5px 10px; margin: 4px 0; font-size: 0.83em; font-weight: 800; color: #94a3b8; }}
.floor-wait-title {{ font-size: 0.85em; font-weight: 900; color: #fde047; margin: 5px 2px 3px 0; }}
.room-hero {{ background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%); border: 2.5px solid #10b981; border-radius: 16px; padding: 9px 10px; margin: 5px 0 6px 0; text-align: center; }}
.room-hero-shield {{ background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%) !important; border: 2.5px solid #38bdf8 !important; }}
.room-hero-big {{ font-size: 1.4em; font-weight: 900; color: #ecfdf5; }}
.room-hero-sub {{ font-size: 0.86em; color: #a7f3d0; margin-top: 2px; font-weight: 800; }}
.shield-badge {{ display: inline-block; background: rgba(56, 189, 248, 0.2); border: 1px solid #38bdf8; color: #bae6fd; border-radius: 8px; padding: 2px 8px; font-size: 0.8em; margin-top: 4px; font-weight: 900; }}
.shield-alert {{ background: rgba(56, 189, 248, 0.18); border: 2px solid #38bdf8; border-radius: 12px; padding: 9px 11px; margin: 5px 0; font-size: 0.88em; font-weight: 900; color: #e0f2fe; text-align: center; }}
.done-banner {{ background: rgba(16, 185, 129, 0.22); border: 2px solid #34d399; border-radius: 13px; padding: 12px; margin: 6px 0; text-align: center; font-weight: 900; font-size: 1.0em; color: #a7f3d0; }}
.kaizen-box {{ background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%); border: 1.5px solid #6366f1; border-radius: 14px; padding: 11px 13px; margin: 8px 0; font-size: 0.91em; line-height: 1.65; }}
.risk-box {{ background: linear-gradient(135deg, #3b0764 0%, #0f172a 100%); border: 1.5px solid #f59e0b; border-radius: 14px; padding: 11px 13px; margin: 8px 0; font-size: 0.9em; line-height: 1.65; }}
.standup-box {{ background: linear-gradient(135deg, #0f2942 0%, #0f172a 100%); border: 1.5px solid #0ea5e9; border-radius: 14px; padding: 11px 13px; margin: 8px 0; font-size: 0.9em; line-height: 1.65; }}
.task-card {{ background: #111827; border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 13px; padding: 10px 12px; margin-top: 6px; margin-bottom: 4px; font-size: 0.96em; }}
.task-due {{ background: rgba(245, 158, 11, 0.18) !important; border: 2px solid #f59e0b !important; }}
.task-repeat {{ background: rgba(244, 63, 94, 0.16) !important; border: 2px solid rgba(244, 63, 94, 0.6) !important; }}
.task-sla {{ background: rgba(244, 63, 94, 0.24) !important; border: 2.5px solid #f43f5e !important; }}
.task-worker {{ background: rgba(168, 85, 247, 0.15) !important; border: 2px solid rgba(192, 132, 252, 0.55) !important; }}
.task-resolved {{ background: rgba(16, 185, 129, 0.14) !important; border: 1.5px solid #10b981 !important; color: #a7f3d0 !important; }}
.wa-btn {{ display: block; background: #10b981 !important; color: #022c22 !important; text-align: center; padding: 16px; border-radius: 15px; font-weight: 900; font-size: 1.1em; text-decoration: none !important; margin: 8px 0; }}
.wa-btn-worker {{ display: block; background: linear-gradient(135deg, #8b5cf6 0%, #0ea5e9 100%) !important; color: #ffffff !important; text-align: center; padding: 16px; border-radius: 15px; font-weight: 900; font-size: 1.1em; text-decoration: none !important; margin: 8px 0; }}
.wa-btn-standup {{ display: block; background: #0284c7 !important; color: #f0f9ff !important; text-align: center; padding: 13px; border-radius: 14px; font-weight: 900; font-size: 1.0em; text-decoration: none !important; margin: 6px 0; }}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# 3. طبقة البيانات المحصّنة (كتابة ذرية os.replace + قفل تزامن + سجل تدقيق Audit)
# ==============================================================================
def _get_secret(key: str) -> str:
    try:
        return str(st.secrets.get(key, "")).strip()
    except Exception:
        return ""


def get_cloud_config() -> dict:
    sb_url = _get_secret("SUPABASE_URL").rstrip("/")
    sb_key = _get_secret("SUPABASE_KEY")
    webhook = _get_secret("CLOUD_SYNC_URL")
    if sb_url and sb_key:
        return {"mode": "supabase", "url": sb_url, "key": sb_key}
    if webhook:
        return {"mode": "webhook", "url": webhook}
    return {"mode": "local"}


def cloud_load() -> dict | None:
    cfg = get_cloud_config()
    try:
        if cfg["mode"] == "supabase":
            endpoint = f"{cfg['url']}/rest/v1/app_state?id=eq.{CLOUD_DOC_ID}&select=payload"
            req = urllib.request.Request(
                endpoint,
                headers={
                    "apikey": cfg["key"],
                    "Authorization": f"Bearer {cfg['key']}",
                },
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                rows = json.loads(resp.read().decode("utf-8"))
                if rows and isinstance(rows[0].get("payload"), dict):
                    return rows[0]["payload"]
        elif cfg["mode"] == "webhook":
            req = urllib.request.Request(cfg["url"])
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict) and "followups" in data:
                    return data
    except Exception:
        pass
    return None


def _push_cloud_worker(payload_obj: dict):
    cfg = get_cloud_config()
    try:
        if cfg["mode"] == "supabase":
            endpoint = f"{cfg['url']}/rest/v1/app_state"
            body = json.dumps({"id": CLOUD_DOC_ID, "payload": payload_obj}, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                endpoint,
                data=body,
                method="POST",
                headers={
                    "apikey": cfg["key"],
                    "Authorization": f"Bearer {cfg['key']}",
                    "Content-Type": "application/json",
                    "Prefer": "resolution=merge-duplicates",
                },
            )
            urllib.request.urlopen(req, timeout=5).read()
        elif cfg["mode"] == "webhook":
            body = json.dumps(payload_obj, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                cfg["url"],
                data=body,
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            urllib.request.urlopen(req, timeout=5).read()
    except Exception:
        pass


def load_db() -> dict:
    local_data = None
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                local_data = json.load(f)
        except Exception:
            pass

    remote_data = cloud_load()

    if remote_data and local_data:
        chosen = remote_data if remote_data.get("updated_at", 0) >= local_data.get("updated_at", 0) else local_data
    else:
        chosen = remote_data or local_data or {}

    return {
        "updated_at": chosen.get("updated_at", 0),
        "repairs": chosen.get("repairs", []),
        "followups": chosen.get("followups", []),
        "history": chosen.get("history", {}),
        "audit_log": chosen.get("audit_log", []),
    }


@st.cache_resource
def get_db():
    data = load_db()
    return {
        "lock": threading.Lock(),
        "repairs": data.get("repairs", []),
        "followups": data.get("followups", []),
        "history": data.get("history", {}),
        "audit_log": data.get("audit_log", []),
    }


db = get_db()


def now_str() -> str:
    return datetime.now(KSA_TZ).strftime("%m/%d - %I:%M %p").replace("AM", "ص").replace("PM", "م")


def log_audit_event(action: str, target: str, note: str = ""):
    """سجل تدقيقي غير قابل للتلاعب لتوثيق المسؤولية القانونية والتشغيلية."""
    db.setdefault("audit_log", []).append({
        "ts": time.time(),
        "time": now_str(),
        "actor": SUPERVISOR_NAME,
        "action": action,
        "target": target,
        "note": note,
    })
    db["audit_log"] = db["audit_log"][-MAX_AUDIT_LOGS:]


def trim_followups():
    """حماية الغرف قيد المتابعة من الحذف التلقائي، واقتصار التقليم على السجلات المنتهية فقط."""
    active = [f for f in db["followups"] if f["state"] not in VANISH_STATES]
    resolved = [f for f in db["followups"] if f["state"] in VANISH_STATES]
    keep_resolved = max(0, MAX_RECORDS - len(active))
    db["followups"] = (resolved[-keep_resolved:] + active) if keep_resolved > 0 else active


def save_db():
    payload = {
        "updated_at": time.time(),
        "repairs": db["repairs"],
        "followups": db["followups"],
        "history": db["history"],
        "audit_log": db.get("audit_log", []),
    }
    try:
        tmp_file = f"{DATA_FILE}.tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp_file, DATA_FILE)
    except Exception:
        pass

    if get_cloud_config()["mode"] != "local":
        threading.Thread(target=_push_cloud_worker, args=(payload,), daemon=True).start()


def days_since(ts_epoch: float) -> int:
    return int((time.time() - ts_epoch) // 86400) if ts_epoch else 0


def hours_since(ts_epoch: float) -> int:
    return int((time.time() - ts_epoch) // 3600) if ts_epoch else 0


def is_sla_breached(ts_epoch: float) -> bool:
    return bool(ts_epoch and (time.time() - ts_epoch) >= (SLA_HOURS * 3600))


def auto_expire_completed_rooms():
    """إعادة الغرف النظيفة والمنجزة إلى الحالة البيضاء تلقائياً بعد مرور CLEAN_RESET_DAYS أيام."""
    cutoff = time.time() - (CLEAN_RESET_DAYS * 86400)
    with db["lock"]:
        before_len = len(db["followups"])
        db["followups"] = [
            f
            for f in db["followups"]
            if not (f["state"] in VANISH_STATES and f.get("ts", 0) > 0 and f.get("ts", 0) <= cutoff)
        ]
        if len(db["followups"]) != before_len:
            save_db()


auto_expire_completed_rooms()


def wa_app_url(msg: str) -> str:
    return f"whatsapp://send?text={urllib.parse.quote(msg)}"


def short_room(raw: str) -> str:
    clean = str(raw).strip().translate(ARABIC_DIGITS)
    digits = "".join(filter(str.isdigit, clean))
    return digits if digits else clean


def format_room(raw: str) -> str:
    rc = short_room(raw)
    if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
        return f"غرفة {rc} ({FLOORS[rc[0]]['name']})"
    return f"غرفة {rc}" if rc.isdigit() else rc


def fmt_repair_list(reps: list[dict]) -> str:
    out = []
    for r in reps:
        code = r.get("room_code", r["loc"])
        hrs = hours_since(r.get("ts", 0))
        sla_tag = f" 🚨تأخر {hrs}س" if is_sla_breached(r.get("ts", 0)) else ""
        out.append(f"{code} ({r['item']}{sla_tag})")
    return "، ".join(out)


def build_room_index(followups: list[dict], repairs: list[dict]) -> dict[str, dict]:
    idx: dict[str, dict] = {}
    for f in followups:
        rc = str(f.get("room_code", ""))
        if rc:
            idx.setdefault(rc, {"f": None, "r": []})["f"] = f
    for r in repairs:
        if r.get("status") == "مفتوح":
            rc = str(r.get("room_code", ""))
            if rc:
                idx.setdefault(rc, {"f": None, "r": []})["r"].append(r)
    return idx


def get_justice_shield_reasons(room_num: str, room_idx: dict) -> list[str]:
    """درع العدالة التلقائي 🛡️: يمنع مخالفة أي غرفة تنتظر إصلاحاً أو مبيداً من المشغّل."""
    info = room_idx.get(short_room(room_num))
    if not info:
        return []
    reasons = []
    for r in info["r"]:
        reasons.append(f"صيانة مفتوحة ({r['item']})")
    f = info["f"]
    if f and f["state"] in {ST_PEST_WAIT, ST_PEST_LATE}:
        reasons.append("بانتظار تسليم دواء حشرات من المشغّل")
    return reasons


def is_room_vanished(room_num: str, room_idx: dict) -> bool:
    info = room_idx.get(room_num)
    if not info or info["r"]:
        return False
    f = info["f"]
    return bool(f and f["state"] in VANISH_STATES)


def mark_heater_in_basket(item_id: str):
    with db["lock"]:
        for f in db["followups"]:
            if f["id"] == item_id:
                f["state"] = ST_BASKET
                f["ts"] = time.time()
                f["checked_at"] = now_str()
                log_audit_event("BASKET_RETURN", f["loc"], "تسليم السخان في سبت المُسلّم")
                save_db()
                break


def set_ishikawa_cause(item_id: str, cause: str):
    with db["lock"]:
        for f in db["followups"]:
            if f["id"] == item_id:
                f["root_cause"] = "" if f.get("root_cause") == cause else cause
                log_audit_event("ISHIKAWA_CAUSE", f["loc"], f["root_cause"] or "إزالة السبب")
                save_db()
                break


def compute_kaizen_insights(followups: list[dict], repairs: list[dict]) -> dict:
    inspected = [f for f in followups if f["state"] != ST_LOCKED]
    checked = {f["loc"] for f in inspected}
    compliant = {f["loc"] for f in inspected if f["state"] in RESOLVED_STATES}
    coverage_pct = round((len(checked) / TOTAL_ROOMS) * 100) if TOTAL_ROOMS else 0
    compliance_pct = round((len(compliant) / len(checked)) * 100) if checked else 0

    flr_issues, flr_clean = Counter(), Counter()
    for f in inspected:
        rc = str(f.get("room_code", ""))
        if len(rc) >= 3 and rc[0] in FLOORS:
            f_name = FLOORS[rc[0]]["name"]
            if f["state"] in RESOLVED_STATES:
                flr_clean[f_name] += 1
            else:
                flr_issues[f_name] += 1

    golden_floor = ""
    if flr_clean:
        best_flr, best_cnt = flr_clean.most_common(1)[0]
        if flr_issues[best_flr] == 0:
            golden_floor = f"{best_flr} ({best_cnt} غرفة ملتزمة)"

    hotspot_floor = ""
    if flr_issues:
        hot_flr, hot_cnt = flr_issues.most_common(1)[0]
        hotspot_floor = f"{hot_flr} ({hot_cnt} ملاحظات)"

    rep_counter = Counter(r["item"] for r in repairs if r.get("item"))
    top_repair = f"{rep_counter.most_common(1)[0][0]} ({rep_counter.most_common(1)[0][1]} بلاغ)" if rep_counter else ""

    chronic = list(
        dict.fromkeys(
            str(f.get("room_code", f["loc"]))
            for f in inspected
            if (f.get("count", 1) >= 2 or f.get("not_done")) and f["state"] not in RESOLVED_STATES
        )
    )

    cause_counter = Counter(
        f["root_cause"]
        for f in inspected
        if f.get("root_cause") and f["state"] not in RESOLVED_STATES
    )
    top_cause = (
        f"{cause_counter.most_common(1)[0][0]} ({cause_counter.most_common(1)[0][1]})"
        if cause_counter
        else ""
    )

    sla_breached_reps = [r for r in repairs if r.get("status") == "مفتوح" and is_sla_breached(r.get("ts", 0))]
    sla_breached_pests = [f for f in followups if f["state"] in {ST_PEST_WAIT, ST_PEST_LATE} and is_sla_breached(f.get("ts", 0))]
    high_risk_heaters = [
        str(f.get("room_code", f["loc"]))
        for f in inspected
        if "سخان" in f.get("cat", "") and f.get("count", 1) >= 2 and f["state"] not in RESOLVED_STATES
    ]

    return {
        "checked_count": len(checked),
        "coverage_pct": coverage_pct,
        "compliance_pct": compliance_pct,
        "golden_floor": golden_floor,
        "hotspot_floor": hotspot_floor,
        "top_repair": top_repair,
        "chronic_rooms": chronic,
        "top_cause": top_cause,
        "sla_breaches": len(sla_breached_reps) + len(sla_breached_pests),
        "sla_breached_reps": sla_breached_reps,
        "high_risk_heaters": list(dict.fromkeys(high_risk_heaters)),
    }


def build_daily_standup_summary(followups: list[dict], open_reps: list[dict], kpi: dict) -> str:
    """توليد أجندة اجتماع الوقوف اليومي (Agile Stand-up — 5 دقائق) مع المشرف المساعد."""
    overdue = [f for f in followups if f["state"] == ST_CHECK and days_since(f.get("ts", 0)) >= CHECK_CYCLE_DAYS]
    late_pest = [f for f in followups if f["state"] == ST_PEST_LATE]
    focus = kpi["hotspot_floor"] or "لا توجد بؤرة حرجة اليوم"
    lines = [
        f"⚡ *اجتماع الوقوف السريع (Stand-up — 5 دقائق) | {LOCATION_TAG}*",
        f"📅 {now_str()}",
        f"🎯 *هدف اليوم (MBO):* التركيز على {focus}",
        f"🚨 *تصعيد المخاطر (تجاوز 48 ساعة SLA):* {kpi['sla_breaches']} بلاغ متأخر عند المشغّل",
        f"🔔 *متأخرات المراجعة:* {len(overdue)} ملاحظة (3+ أيام) | {len(late_pest)} مبيد | {len(open_reps)} صيانة مفتوحة",
    ]
    if kpi["high_risk_heaters"]:
        lines.append(f"🔥 *خطر سلامة (سخانات متكررة FMEA):* {'، '.join(kpi['high_risk_heaters'])}")
    if kpi["top_cause"]:
        lines.append(f"🔍 *أبرز سبب جذري (إيشيكاوا):* {kpi['top_cause']}")
    lines.append(f"📏 *معيار التقييم الموحد (ISO 9001):*\n{ISO_STANDARD_RULES}")
    return "\n".join(lines)


# ==============================================================================
# وضع «سَبَت المُسَلَّم» الذاتي (?basket=1) — تسجيل الطالب ذاتياً بدون ID
# ==============================================================================
if is_basket_kiosk:
    waiting_list = [f for f in db["followups"] if f["state"] == ST_COOKING]
    basket_done_count = sum(1 for f in db["followups"] if f["state"] == ST_BASKET)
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
        st.markdown(f'<div class="done-banner">{st.session_state.pop("kiosk_done_msg")}</div>', unsafe_allow_html=True)

    if not waiting_list:
        st.markdown('<div class="task-card" style="text-align:center;">لا توجد سخانات مطلوبة للتسليم حالياً ✅</div>', unsafe_allow_html=True)
    else:
        for item in waiting_list:
            if st.button(f"📥 {item['loc']} — حطيت السخان في السبت ✅", key=f"kiosk_drop_{item['id']}", use_container_width=True):
                mark_heater_in_basket(item["id"])
                st.session_state["kiosk_done_msg"] = f"🌟 بطل يا راعي {item['loc']}! تم توثيق تسليمك تلقائياً."
                st.rerun()
    st.stop()


# ==============================================================================
# 4. دوال التجميع والرسائل والرادار العشوائي
# ==============================================================================
def compress_room_ranges(codes: list[str]) -> str:
    nums = sorted({int(c) for c in codes if str(c).isdigit()})
    others = list(dict.fromkeys([str(c) for c in codes if not str(c).isdigit()]))
    parts, i = [], 0
    while i < len(nums):
        start = end = nums[i]
        while i + 1 < len(nums) and nums[i + 1] == end + 1:
            end = nums[i + 1]
            i += 1
        span = end - start + 1
        parts.append(f"{start} إلى {end}" if span >= 3 else (f"{start}، {end}" if span == 2 else str(start)))
        i += 1
    parts.extend(others)
    return "، ".join(parts)


def format_category_by_floor(items: list[dict]) -> str:
    if not items:
        return ""
    by_flr = {f_code: [] for f_code in FLOORS}
    others = []
    for it in items:
        rc = str(it.get("room_code", ""))
        cnt = it.get("count", 1)
        rcause = it.get("root_cause", "")
        cause_tag = f" - {rcause}" if rcause else ""
        label = f"{rc} (مرّة {cnt}{cause_tag})" if cnt > 1 else (f"{rc} ({rcause})" if rcause else rc)
        if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
            by_flr[rc[0]].append((rc, cnt, rcause, label))
        else:
            others.append(f"{it['loc']} (مرّة {cnt}{cause_tag})" if cnt > 1 else it["loc"])

    lines = []
    for f_code, f_info in FLOORS.items():
        entries = by_flr[f_code]
        if not entries:
            continue
        singles = [rc for rc, cnt, rcause, _ in entries if cnt == 1 and not rcause]
        multis = [lbl for _, cnt, rcause, lbl in entries if cnt > 1 or rcause]
        segs = ([compress_room_ranges(singles)] if singles else []) + ([" | ".join(multis)] if multis else [])
        lines.append(f"  • {f_info['name']}: {' | '.join(segs)}")
    for o in dict.fromkeys(others):
        lines.append(f"  • {o}")
    return "\n".join(lines)


def get_unvisited_in_floor(flr_code: str, room_idx: dict) -> list[str]:
    max_r = FLOORS[flr_code]["count"]
    return [str(int(flr_code) * 100 + i) for i in range(1, max_r + 1) if str(int(flr_code) * 100 + i) not in room_idx]


def get_locked_count_in_floor(flr_code: str, room_idx: dict) -> int:
    max_r = FLOORS[flr_code]["count"]
    cnt = 0
    for i in range(1, max_r + 1):
        info = room_idx.get(str(int(flr_code) * 100 + i))
        if info and info["f"] and info["f"]["state"] == ST_LOCKED:
            cnt += 1
    return cnt


def get_room_label(room_num: str, room_idx: dict) -> str:
    info = room_idx.get(room_num)
    if not info:
        return room_num
    f = info["f"]
    if info["r"]:
        return f"🛡️ {room_num}"
    if f:
        if f["state"] == ST_LOCKED:
            return f"🔒 {room_num}"
        if f["state"] in {ST_DONE, ST_BASKET}:
            return f"☑️ {room_num}"
        if f["state"] == ST_COOKING:
            return f"🍳 {room_num}"
        if f.get("not_done") or f.get("count", 1) >= 2:
            return f"❗ {room_num}"
        if f["cat"] == "نظيفة":
            return f"🟢 {room_num}"
        if f["cat"] == "مبيد":
            return f"🟣 {room_num}"
        return f"🟠 {room_num}"
    return room_num


def get_room_status_summary(room_num: str, room_idx: dict) -> tuple[str, bool]:
    info = room_idx.get(short_room(room_num))
    if not info:
        return "⚪ لم تُفحص بعد", False
    statuses = []
    f = info["f"]
    if f:
        if f["state"] == ST_LOCKED:
            statuses.append("🔒 مقفلة (مررت عليها)")
        elif f["state"] == ST_DONE:
            rem_d = max(1, CLEAN_RESET_DAYS - days_since(f.get("ts", 0)))
            statuses.append(f"☑️ ضبطت (تعود تلقائياً بعد {rem_d} يوم)")
        elif f["state"] == ST_BASKET:
            statuses.append(ST_BASKET)
        elif f["state"] == ST_COOKING:
            statuses.append("🍳 يطبخ (ينزّله في السبت)")
        elif f["cat"] == "نظيفة":
            rem_d = max(1, CLEAN_RESET_DAYS - days_since(f.get("ts", 0)))
            statuses.append(f"🌟 نظيفة (تعود تلقائياً بعد {rem_d} يوم)")
        elif f["cat"] == "مبيد":
            hrs = hours_since(f.get("ts", 0))
            sla_s = f" 🚨تأخر {hrs}س" if is_sla_breached(f.get("ts", 0)) else ""
            statuses.append(f"🪲 دواء{sla_s}")
        else:
            rep_s = f" (مرّة {f['count']})" if f.get("count", 1) > 1 else ""
            cause_s = f" • 🔍 {f['root_cause']}" if f.get("root_cause") else ""
            statuses.append(f"🟠 {f['detail']}{rep_s}{cause_s}")
    for r in info["r"]:
        hrs = hours_since(r.get("ts", 0))
        sla_s = f" 🚨تأخر {hrs}س" if is_sla_breached(r.get("ts", 0)) else ""
        statuses.append(f"🛠️ {r['item']}{sla_s}")
    return (" | ".join(statuses), True) if statuses else ("⚪ لم تُفحص بعد", False)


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
            urgent = " 🚨 *(متأخر +48 ساعة / فوری)*" if is_sla_breached(p.get("ts", 0)) else ""
            if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
                flr = FLOORS[rc[0]]
                lines.append(f"• غرفة *{rc}* ({flr['name']} / {flr['urdu']}){urgent} — ✅ نعم | ❌ لا")
            else:
                lines.append(f"• {p['loc']}{urgent} — ✅ نعم | ❌ لا")
    if open_repairs:
        lines.append(f"\n*🛠️ صيانة مطلوبة ({len(open_repairs)}) — (مرمت کا کام):*")
        for r in open_repairs:
            rc = str(r.get("room_code", ""))
            urdu_act = MAINT_URDU.get(r["item"], r["item"])
            urgent = " 🚨 *(متأخر +48 ساعة / فوری)*" if is_sla_breached(r.get("ts", 0)) else ""
            if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
                flr = FLOORS[rc[0]]
                lines.append(f"• غرفة *{rc}* ({flr['urdu']}) : *{r['item']}* ({urdu_act}){urgent} — ✅ نعم | ❌ لا")
            else:
                lines.append(f"• {r['loc']} : *{r['item']}* ({urdu_act}){urgent} — ✅ نعم | ❌ لا")
    lines.append("\n📲 *رد برقم الغرفة + ✅ عند الانتهاء | کمرہ نمبر + ✅ لکھ کر ریپلائی کریں*")
    return "\n".join(lines)


def build_supervisor_whatsapp(followups: list[dict], open_reps: list[dict], fixed_reps: list[dict], sup_label: str, kpi: dict) -> str:
    valid_f = [f for f in followups if f["state"] != ST_LOCKED]
    active_f = [f for f in valid_f if f["state"] not in RESOLVED_STATES]
    cooking_w = [f for f in active_f if f["state"] == ST_COOKING]
    heater_r = [f for f in active_f if f["cat"] == "سحب سخان"]
    clean_r = [f for f in active_f if f["cat"] == "إنذار نظافة"]
    both_r = [f for f in active_f if f["cat"] == "سخان ونظافة"]
    pest_r = [f for f in active_f if f["cat"] == "مبيد"]
    done_clean = [f for f in valid_f if f["state"] == ST_DONE]
    in_basket = [f for f in valid_f if f["state"] == ST_BASKET]
    star_recs = [f for f in valid_f if f["cat"] == "نظيفة"]

    lines = [
        "السلام عليكم ورحمة الله وبركاته 🌹",
        f"🏢 *{LOCATION_TAG}* — المشرف: *{sup_label}*",
        f"📅 {now_str()}",
        f"📊 *مؤشرات الأداء (KPIs):* التغطية *{kpi['checked_count']}/{TOTAL_ROOMS}* ({kpi['coverage_pct']}%) | الالتزام: *{kpi['compliance_pct']}%* | للمتابعة: *{len(active_f)}*",
    ]

    risk_notes = []
    if kpi["sla_breaches"] > 0:
        risk_notes.append(f"  • 🚨 تجاوز مهلة المشغّل (SLA +48 ساعة): {kpi['sla_breaches']} بلاغ متأخر")
    if kpi["high_risk_heaters"]:
        risk_notes.append(f"  • 🔥 مخاطر سلامة متكررة (سخانات FMEA): {'، '.join(kpi['high_risk_heaters'])}")
    if risk_notes:
        lines.append("\n*🛡️ تنبيهات إدارة المخاطر والحوكمة (Risk & SLA):*")
        lines.extend(risk_notes)

    kaizen_notes = []
    if kpi["golden_floor"]:
        kaizen_notes.append(f"  • 🏆 الدور الذهبي: {kpi['golden_floor']}")
    if kpi["hotspot_floor"]:
        kaizen_notes.append(f"  • 🎯 بؤرة التركيز (باريتو): {kpi['hotspot_floor']}")
    if kpi["top_repair"]:
        kaizen_notes.append(f"  • 🔧 أكثر عطل متكرر: {kpi['top_repair']}")
    if kpi["chronic_rooms"]:
        kaizen_notes.append(f"  • 🔁 غرف متكررة (AAR): {'، '.join(kpi['chronic_rooms'])}")
    if kpi["top_cause"]:
        kaizen_notes.append(f"  • 🔍 أبرز سبب جذري (إيشيكاوا): {kpi['top_cause']}")
    if kaizen_notes:
        lines.append("\n*💡 مؤشرات الجودة والتحسين المستمر (TQM & Kaizen):*")
        lines.extend(kaizen_notes)

    if cooking_w:
        lines.append(f"\n🍳 *يطبخ وقت الجولة (بانتظار سبت المُسلّم — {len(cooking_w)}):*\n{format_category_by_floor(cooking_w)}")
    if heater_r:
        lines.append(f"\n🔌 *سحب سخان — للمراجعة ({len(heater_r)}):*\n{format_category_by_floor(heater_r)}")
    if clean_r:
        lines.append(f"\n🗑️ *إنذار نظافة — للمراجعة ({len(clean_r)}):*\n{format_category_by_floor(clean_r)}")
    if both_r:
        lines.append(f"\n⚠️ *سخان ونظافة — للمراجعة ({len(both_r)}):*\n{format_category_by_floor(both_r)}")
    if pest_r:
        wait_p = [p for p in pest_r if p["state"] in {ST_PEST_WAIT, ST_PEST_LATE}]
        act_p = [p for p in pest_r if p["state"] == ST_CHECK]
        lines.append(f"\n🪲 *طلبات دواء حشرات ({len(pest_r)}):*")
        if wait_p:
            wait_codes = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in wait_p])
            lines.append(f"  • عند المشغل لم يُسلّم ({len(wait_p)}): {wait_codes}")
        if act_p:
            act_codes = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in act_p])
            lines.append(f"  • وصل ونراجع بعد 3 أيام ({len(act_p)}): {act_codes}")
    if open_reps:
        lines.append(f"\n🛠️ *صيانة مفتوحة ({len(open_reps)}):*\n  • {fmt_repair_list(open_reps)}")
    if in_basket:
        basket_codes = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in in_basket])
        lines.append(f"\n📥 *تم تسليم السخان في سبت المُسلّم ({len(in_basket)}):*\n  • {basket_codes}")
    if done_clean:
        done_codes = compress_room_ranges([str(x.get("room_code", x["loc"])) for x in done_clean])
        lines.append(f"\n✅ *غرف ضبطت وصارت نظيفة ({len(done_clean)}):*\n  • {done_codes}")
    if star_recs:
        clean_flr_lines = []
        for f_code, f_info in FLOORS.items():
            c_codes = sorted({str(x["room_code"]) for x in star_recs if str(x.get("room_code", "")).startswith(f_code)})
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
        lines.append(f"\n✔️ *صيانة تصلّحت ({len(fixed_reps)}):* {fmt_repair_list(fixed_reps)}")

    lines.append(f"\nمع التحية والتقدير، *{sup_label}*")
    return "\n".join(lines)


def advance_to_next_unvisited(current_room: str):
    """الانتقال الذكي لأقرب غرفة بيضاء غير مفحوصة في نفس الدور."""
    rc = short_room(current_room)
    if len(rc) < 3 or not rc.isdigit() or rc[0] not in FLOORS:
        return
    f_code = rc[0]
    cur_idx = build_room_index(db["followups"], db["repairs"])
    unvisited = get_unvisited_in_floor(f_code, cur_idx)

    if unvisited:
        cur_n = int(rc)
        nearest = min(unvisited, key=lambda r: (abs(int(r) - cur_n), int(r) < cur_n))
        st.session_state["sel_room"] = nearest
        st.session_state["floor_done_msg"] = ""
    else:
        locked_cnt = get_locked_count_in_floor(f_code, cur_idx)
        flr_name = FLOORS[f_code]["name"]
        if locked_cnt > 0:
            st.session_state["floor_done_msg"] = f"✅ مررت على كل {flr_name} (متبقي {locked_cnt} غرفة مقفلة 🔒)"
        else:
            st.session_state["floor_done_msg"] = f"🎉 بطل! خلّصت {flr_name} بالكامل ({FLOORS[f_code]['count']}/{FLOORS[f_code]['count']})"


def set_tab(tab_name: str):
    st.session_state["active_tab"] = tab_name
    st.session_state["shield_block_msg"] = ""


def select_floor(f_code: str):
    st.session_state["sel_floor"] = f_code
    cur_idx = build_room_index(db["followups"], db["repairs"])
    unvisited = get_unvisited_in_floor(f_code, cur_idx)
    st.session_state["sel_room"] = unvisited[0] if unvisited else f"{f_code}01"
    st.session_state["floor_done_msg"] = ""
    st.session_state["shield_block_msg"] = ""


def select_room(room_num: str):
    st.session_state["sel_room"] = room_num
    rc = short_room(room_num)
    if len(rc) >= 3 and rc.isdigit() and rc[0] in FLOORS:
        st.session_state["sel_floor"] = rc[0]
    st.session_state["floor_done_msg"] = ""
    st.session_state["shield_block_msg"] = ""


def toggle_show_hidden():
    st.session_state["show_hidden"] = not st.session_state.get("show_hidden", False)


def push_undo(action_obj: dict):
    stack = st.session_state.setdefault("undo_stack", [])
    stack.append(action_obj)
    if len(stack) > 30:
        stack.pop(0)


# ==============================================================================
# 5. دوال التسجيل المحصّنة (مع درع العدالة التلقائي + سجل التدقيق)
# ==============================================================================
def record_daily(cat: str, label: str):
    raw_room = st.session_state.get("sel_room", "").strip()
    if not raw_room:
        return
    st.session_state["shield_block_msg"] = ""
    loc, ts, now_ep = format_room(raw_room), now_str(), time.time()
    is_star = cat == "نظيفة"
    is_locked = cat == "مقفلة"
    is_pest = cat == "مبيد"
    is_drop = cat == "تنزيل سخان"

    with db["lock"]:
        # حاجز درع العدالة التلقائي 🛡️: منع تسجيل مخالفة على غرفة تنتظر إصلاحاً من المشغّل
        if cat in VIOLATION_CATS:
            cur_idx = build_room_index(db["followups"], db["repairs"])
            shield_reasons = get_justice_shield_reasons(raw_room, cur_idx)
            if shield_reasons:
                st.session_state["shield_block_msg"] = (
                    f"🛡️ درع العدالة منع تسجيل «{label}» على {loc}: "
                    f"يوجد طلب معلق عند المشغّل ({' + '.join(shield_reasons)})."
                )
                log_audit_event("SHIELD_BLOCKED", loc, f"منع {label} بسبب: {' + '.join(shield_reasons)}")
                save_db()
                return

        existing_idx = next(
            (i for i, f in enumerate(db["followups"]) if f["loc"] == loc and f["state"] in REPLACEABLE_STATES),
            None,
        )
        if existing_idx is not None and db["followups"][existing_idx]["cat"] == cat:
            advance_to_next_unvisited(raw_room)
            return

        replaced_rec = None
        if existing_idx is not None:
            replaced_rec = db["followups"].pop(existing_idx)
            old_hk = f"{loc}_{replaced_rec['cat']}"
            if old_hk in db["history"]:
                db["history"][old_hk] = max(0, db["history"][old_hk] - 1)

        hk = f"{loc}_{cat}"
        if not is_locked:
            db["history"][hk] = db["history"].get(hk, 0) + 1
            cnt = db["history"][hk]
        else:
            cnt = 1

        if is_locked:
            init_state, detail_txt = ST_LOCKED, "مقفلة"
        elif is_pest:
            init_state, detail_txt = ST_PEST_WAIT, "دواء حشرات"
        elif is_drop:
            init_state, detail_txt = ST_COOKING, "سخان (يخلص طبخ وينزّله في السبت)"
        elif is_star:
            init_state, detail_txt = ST_CLEAN, "نظيفة"
        else:
            init_state, detail_txt = ST_CHECK, label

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
            "not_done": cnt >= 2 and not (is_star or is_pest or is_drop or is_locked),
            "root_cause": "",
        })
        log_audit_event("RECORD_DAILY", loc, f"{detail_txt} (مرّة {cnt})")
        trim_followups()
        save_db()
        push_undo({
            "type": "daily",
            "fid": fid,
            "h_key": "" if is_locked else hk,
            "prev_room": raw_room,
            "replaced_rec": replaced_rec,
        })

    advance_to_next_unvisited(raw_room)


def mark_remaining_floor_clean(flr_code: str):
    """إنهاء جميع الغرف البيضاء المتبقية في الدور بضغطة زر واحدة مع إمكانية التراجع."""
    cur_idx = build_room_index(db["followups"], db["repairs"])
    unvisited = get_unvisited_in_floor(flr_code, cur_idx)
    if not unvisited:
        return
    ts, now_ep = now_str(), time.time()
    added_ids, added_keys = [], []
    with db["lock"]:
        for rm in unvisited:
            loc = format_room(rm)
            hk = f"{loc}_نظيفة"
            db["history"][hk] = db["history"].get(hk, 0) + 1
            fid = uuid.uuid4().hex[:8]
            db["followups"].append({
                "id": fid,
                "room_code": rm,
                "loc": loc,
                "cat": "نظيفة",
                "detail": "نظيفة",
                "time": ts,
                "checked_at": "",
                "ts": now_ep,
                "state": ST_CLEAN,
                "count": db["history"][hk],
                "not_done": False,
                "root_cause": "",
            })
            added_ids.append(fid)
            added_keys.append(hk)
        log_audit_event("BATCH_CLEAN", FLOORS[flr_code]["name"], f"إنهاء {len(unvisited)} غرفة")
        trim_followups()
        save_db()
        push_undo({
            "type": "batch_clean",
            "fids": added_ids,
            "h_keys": added_keys,
            "prev_room": unvisited[0],
        })
    advance_to_next_unvisited(unvisited[-1])


def record_maint(issue_label: str):
    raw_room = st.session_state.get("sel_room", "").strip()
    if not raw_room:
        return
    st.session_state["shield_block_msg"] = ""
    loc = format_room(raw_room)
    with db["lock"]:
        if any(r["loc"] == loc and r["item"] == issue_label and r["status"] == "مفتوح" for r in db["repairs"]):
            advance_to_next_unvisited(raw_room)
            return
        hk = f"{loc}_{issue_label}"
        db["history"][hk] = db["history"].get(hk, 0) + 1
        tid = uuid.uuid4().hex[:8]
        db["repairs"].append({
            "id": tid,
            "room_code": short_room(raw_room),
            "loc": loc,
            "item": issue_label,
            "time": now_str(),
            "ts": time.time(),
            "closed": "",
            "status": "مفتوح",
            "repeat": db["history"][hk],
        })
        db["repairs"] = db["repairs"][-MAX_RECORDS:]
        log_audit_event("RECORD_MAINT", loc, f"{issue_label} (تفعيل درع العدالة)")
        save_db()
        push_undo({"type": "maint", "tid": tid, "h_key": hk, "prev_room": raw_room})
    advance_to_next_unvisited(raw_room)


def clear_room_status(room_num: str):
    loc = format_room(room_num)
    st.session_state["shield_block_msg"] = ""
    with db["lock"]:
        rem_f = [f for f in db["followups"] if f["loc"] == loc]
        rem_r = [r for r in db["repairs"] if r["loc"] == loc and r["status"] == "مفتوح"]
        if not rem_f and not rem_r:
            return
        db["followups"] = [f for f in db["followups"] if f["loc"] != loc]
        db["repairs"] = [r for r in db["repairs"] if not (r["loc"] == loc and r["status"] == "مفتوح")]
        for f in rem_f:
            if f["state"] != ST_LOCKED:
                hk = f"{loc}_{f['cat']}"
                if hk in db["history"]:
                    db["history"][hk] = max(0, db["history"][hk] - 1)
        for r in rem_r:
            hk = f"{loc}_{r['item']}"
            if hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)
        log_audit_event("CLEAR_ROOM", loc, "تصفير حالة الغرفة")
        save_db()
        push_undo({"type": "clear_room", "prev_room": room_num, "removed_f": rem_f, "removed_r": rem_r})


def undo_multi():
    stack = st.session_state.get("undo_stack", [])
    if not stack:
        return
    st.session_state["shield_block_msg"] = ""
    act = stack.pop()
    with db["lock"]:
        atype = act.get("type")
        if atype == "daily":
            db["followups"] = [f for f in db["followups"] if f["id"] != act.get("fid")]
            hk = act.get("h_key")
            if hk and hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)
            rep_rec = act.get("replaced_rec")
            if rep_rec:
                db["followups"].append(rep_rec)
                if rep_rec["state"] != ST_LOCKED:
                    old_k = f"{rep_rec['loc']}_{rep_rec['cat']}"
                    db["history"][old_k] = db["history"].get(old_k, 0) + 1
        elif atype == "batch_clean":
            fids_set = set(act.get("fids", []))
            db["followups"] = [f for f in db["followups"] if f["id"] not in fids_set]
            for hk in act.get("h_keys", []):
                if hk in db["history"]:
                    db["history"][hk] = max(0, db["history"][hk] - 1)
        elif atype == "maint":
            db["repairs"] = [r for r in db["repairs"] if r["id"] != act.get("tid")]
            hk = act.get("h_key")
            if hk and hk in db["history"]:
                db["history"][hk] = max(0, db["history"][hk] - 1)
        elif atype == "clear_room":
            for f in act.get("removed_f", []):
                db["followups"].append(f)
                if f["state"] != ST_LOCKED:
                    hk = f"{f['loc']}_{f['cat']}"
                    db["history"][hk] = db["history"].get(hk, 0) + 1
            for r in act.get("removed_r", []):
                db["repairs"].append(r)
                hk = f"{r['loc']}_{r['item']}"
                db["history"][hk] = db["history"].get(hk, 0) + 1
        log_audit_event("UNDO", format_room(act.get("prev_room", "")), f"تراجع عن ({atype})")
        save_db()

    prev_rm = act.get("prev_room", "")
    if prev_rm:
        select_room(prev_rm)


# ==============================================================================
# 6. التجهيز اللحظي والشريط العلوي الثابت (مع مؤشر المخاطر SLA)
# ==============================================================================
room_index = build_room_index(db["followups"], db["repairs"])
open_reps = [r for r in db["repairs"] if r["status"] == "مفتوح"]
fixed_reps = [r for r in db["repairs"] if r["status"] == "تم الإصلاح"]
cooking_heaters = [f for f in db["followups"] if f["state"] == ST_COOKING]
undelivered_pests = [f for f in db["followups"] if f["state"] in {ST_PEST_WAIT, ST_PEST_LATE}]
pending_checks = [f for f in db["followups"] if f["state"] == ST_CHECK]
resolved_today = [f for f in db["followups"] if f["state"] in {ST_DONE, ST_BASKET}]

worker_basket_count = len(undelivered_pests) + len(open_reps)
review_total_count = len(cooking_heaters) + worker_basket_count + len(pending_checks)
undo_len = len(st.session_state.get("undo_stack", []))
kpi_data = compute_kaizen_insights(db["followups"], db["repairs"])
cloud_mode = get_cloud_config()["mode"]
sync_badge = "☁️" if cloud_mode != "local" else "💾"
sla_badge = f" | 🚨 {kpi_data['sla_breaches']}" if kpi_data["sla_breaches"] > 0 else ""

st.markdown(
    f"""
    <div class="top-bar">
        <span>🏢 {LOCATION_TAG} ({kpi_data['coverage_pct']}%) {sync_badge}</span>
        <span>🔍 للمراجعة: {review_total_count}{sla_badge} &nbsp;|&nbsp; ✅ تم: {len(resolved_today)}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

n_cols = st.columns(3)
n_cols[0].button("1️⃣ الغرف", key="nav_rooms", on_click=set_tab, args=("rooms",), use_container_width=True)
n_cols[1].button(f"2️⃣ المراجعة ({review_total_count})", key="nav_review", on_click=set_tab, args=("review",), use_container_width=True)
n_cols[2].button("3️⃣ واتساب 📲", key="nav_whatsapp", on_click=set_tab, args=("whatsapp",), use_container_width=True)

# ==============================================================================
# الشاشة 1: الشبكة المتبخرة («تشك تشك») + درع العدالة التلقائي 🛡️
# ==============================================================================
if cur_tab == "rooms":
    f_cols = st.columns(6)
    for idx, (f_code, f_info) in enumerate(FLOORS.items()):
        f_cols[idx].button(f_info["short"], key=f"flr_{f_code}", on_click=select_floor, args=(f_code,), use_container_width=True)

    flr_info = FLOORS[active_flr]
    room_count = flr_info["count"]
    all_floor_rooms = [str(int(active_flr) * 100 + i) for i in range(1, room_count + 1)]

    hidden_rooms = [rm for rm in all_floor_rooms if is_room_vanished(rm, room_index)]
    show_all = st.session_state.get("show_hidden", False)
    visible_rooms = all_floor_rooms if show_all else [rm for rm in all_floor_rooms if rm not in hidden_rooms]

    if visible_rooms:
        for r_start in range(0, len(visible_rooms), 4):
            g_cols = st.columns(4)
            for c_i in range(4):
                idx_rm = r_start + c_i
                if idx_rm < len(visible_rooms):
                    rm_num = visible_rooms[idx_rm]
                    g_cols[c_i].button(get_room_label(rm_num, room_index), key=f"rm_{rm_num}", on_click=select_room, args=(rm_num,), use_container_width=True)
    else:
        st.markdown(
            f'<div class="done-banner">🎉 {flr_info["name"]} نظيف ومنجز بالكامل ({room_count}/{room_count}) — يعود تلقائياً بعد {CLEAN_RESET_DAYS} أيام!</div>',
            unsafe_allow_html=True,
        )

    unvisited_flr = get_unvisited_in_floor(active_flr, room_index)
    locked_flr = get_locked_count_in_floor(active_flr, room_index)
    locked_txt = f" | 🔒 مقفلة: {locked_flr}" if locked_flr > 0 else ""
    st.markdown(
        f"""
        <div class="radar-bar">
            <span>📍 {flr_info['name']} | ✅ منجزة: {len(hidden_rooms)}/{room_count}</span>
            <span>⚪ متبقي: {len(unvisited_flr)}{locked_txt}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("floor_done_msg") and visible_rooms:
        st.markdown(f'<div class="done-banner">{st.session_state["floor_done_msg"]}</div>', unsafe_allow_html=True)

    # زر الإنهاء الجماعي بضغطة واحدة عندما يتبقى 1 إلى 4 غرف بيضاء في الدور
    if 1 <= len(unvisited_flr) <= 4:
        st.button(
            f"🌟 الباقي كله نظيف ({len(unvisited_flr)} غرف) — إنهاء الدور بلمسة",
            key="btn_batch_clean",
            on_click=mark_remaining_floor_clean,
            args=(active_flr,),
            use_container_width=True,
        )

    # عزل ذكي: إظهار سخانات الدور الحالي فقط
    floor_cooking = [ch for ch in cooking_heaters if str(ch.get("room_code", "")).startswith(active_flr)]
    if floor_cooking:
        st.markdown(
            f'<div class="floor-wait-title">🍳 بانتظار تسليم السخان في {flr_info["name"]} ({len(floor_cooking)}):</div>',
            unsafe_allow_html=True,
        )
        for start in range(0, len(floor_cooking), 3):
            batch = floor_cooking[start : start + 3]
            q_cols = st.columns(len(batch))
            for idx_c, ch in enumerate(batch):
                with q_cols[idx_c]:
                    if st.button(f"📥 {ch['room_code']} بالسبت", key=f"quick_drop_{ch['id']}", use_container_width=True):
                        mark_heater_in_basket(ch["id"])
                        st.rerun()

    rm_status_txt, rm_has_status = get_room_status_summary(active_rm, room_index)
    active_shield_reasons = get_justice_shield_reasons(active_rm, room_index)
    hero_cls = "room-hero room-hero-shield" if active_shield_reasons else "room-hero"
    shield_html = (
        "<div class='shield-badge'>🛡️ درع العدالة مفعّل — محمية لحين إغلاق طلب المشغّل</div>"
        if active_shield_reasons
        else ""
    )

    st.markdown(
        f"""
        <div class="{hero_cls}">
            <div class="room-hero-big">🚪 {format_room(active_rm)}</div>
            <div class="room-hero-sub">{rm_status_txt}</div>
            {shield_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("shield_block_msg"):
        st.markdown(f'<div class="shield-alert">{st.session_state["shield_block_msg"]}</div>', unsafe_allow_html=True)

    # زر نظيفة بعرض كامل (100%) في القمة لأسرع ضغطة إبهام
    st.button("🌟 نظيفة", key="b_star", on_click=record_daily, args=("نظيفة", "نظيفة"), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.button("🍳 يطبخ (سبت المُسلّم)", key="b_drop_heater", on_click=record_daily, args=("تنزيل سخان", "سخان (يخلص طبخ وينزّله في السبت)"), use_container_width=True)
        st.button("🗑️ نظافة", key="b_clean", on_click=record_daily, args=("إنذار نظافة", "نظافة"), use_container_width=True)
    with c2:
        st.button("🔌 سحب سخان", key="b_heater", on_click=record_daily, args=("سحب سخان", "سحب سخان"), use_container_width=True)
        st.button("⚠️ سخان + نظافة", key="b_both", on_click=record_daily, args=("سخان ونظافة", "سخان ونظافة"), use_container_width=True)

    st.button("🪲 دواء حشرات", key="b_pest", on_click=record_daily, args=("مبيد", "دواء"), use_container_width=True)

    m1, m2, m3 = st.columns(3)
    with m1:
        st.button("❄️ مكيف", key="m_ac", on_click=record_maint, args=("المكيف",), use_container_width=True)
    with m2:
        st.button("💧 موية", key="m_leak", on_click=record_maint, args=("تهريب خفيف",), use_container_width=True)
    with m3:
        st.button("⚡ كهرباء", key="m_elec", on_click=record_maint, args=("كهرباء / فيش",), use_container_width=True)

    # صف التحكم السفلي الموحد: مقفلة + رجوع + مسح
    bottom_btns = ["lock"]
    if undo_len > 0:
        bottom_btns.append("undo")
    if rm_has_status:
        bottom_btns.append("clear")

    b_cols = st.columns(len(bottom_btns))
    for i_b, b_type in enumerate(bottom_btns):
        with b_cols[i_b]:
            if b_type == "lock":
                st.button("🔒 مقفلة", key="b_locked", on_click=record_daily, args=("مقفلة", "مقفلة"), use_container_width=True)
            elif b_type == "undo":
                st.button(f"↩️ رجوع ({undo_len})", key="btn_undo", on_click=undo_multi, use_container_width=True)
            elif b_type == "clear":
                st.button("🧹 مسح", key="btn_clear_room", on_click=clear_room_status, args=(active_rm,), use_container_width=True)

    if hidden_rooms:
        toggle_lbl = f"🙈 إخفاء الغرف المنجزة ({len(hidden_rooms)})" if show_all else f"👁️ إظهار الغرف المنجزة ({len(hidden_rooms)})"
        st.button(toggle_lbl, key="btn_toggle_hidden", on_click=toggle_show_hidden, use_container_width=True)

# ==============================================================================
# الشاشة 2: المراجعة (2️⃣ المراجعة) + تصعيد SLA 48 ساعة + إيشيكاوا
# ==============================================================================
elif cur_tab == "review":
    if not cooking_heaters and not undelivered_pests and not open_reps and not pending_checks and not resolved_today:
        st.markdown('<div class="done-banner">🏆 ممتاز! لا توجد غرف تحتاج مراجعة الآن</div>', unsafe_allow_html=True)

    if cooking_heaters:
        st.markdown("##### 🍳 بانتظار وضعه في سبت المُسلّم (كل الأدوار)")
        for dh in reversed(cooking_heaters):
            st.markdown(f"<div class='task-card task-due'><b>🍳 {dh['loc']}</b> — كان يطبخ (ينزّله في السبت تحت)</div>", unsafe_allow_html=True)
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
                        dh["state"] = ST_CHECK
                        hk = f"{dh['loc']}_سحب سخان"
                        db["history"][hk] = db["history"].get(hk, 1) + 1
                        dh["count"] = db["history"][hk]
                        dh["not_done"] = True
                        dh["ts"] = time.time()
                        log_audit_event("ESCALATE_HEATER", dh["loc"], "تحويل إلى سحب سخان لعدم التسليم")
                        save_db()
                    st.rerun()

    if undelivered_pests or open_reps:
        st.markdown("##### 👷 عند المشغل (مراقبة SLA 48 ساعة + درع العدالة 🛡️)")
        if len(undelivered_pests) >= 2:
            if st.button(f"✅ الكل وصل ({len(undelivered_pests)})", key="deliv_all_pests", use_container_width=True):
                with db["lock"]:
                    now_ep, now_t = time.time(), now_str()
                    for p in undelivered_pests:
                        p["state"], p["ts"], p["time"] = ST_CHECK, now_ep, now_t
                    log_audit_event("PEST_ALL_DELIVERED", "الكل", f"تسليم {len(undelivered_pests)} مبيد")
                    save_db()
                st.rerun()

        sorted_pests = sorted(undelivered_pests, key=lambda x: x.get("ts", 0))
        for p in sorted_pests:
            hrs = hours_since(p.get("ts", 0))
            breached = is_sla_breached(p.get("ts", 0))
            is_late_marked = p["state"] == ST_PEST_LATE
            card_c = "task-card task-sla" if (breached or is_late_marked) else "task-card task-worker"
            late_tag = " • ⚠️ <b>تم التأكيد: لم يُسلّم بعد</b>" if is_late_marked else ""
            sla_line = (
                f"<br><small style='color:#fda4af;'>🚨 <b>تجاوز مهلة 48 ساعة (متأخر {hrs} ساعة)</b>{late_tag} — درع العدالة مفعّل 🛡️</small>"
                if breached
                else f"<br><small style='color:#c4b5fd;'>⏳ منذ {hrs} ساعة{late_tag} • درع العدالة مفعّل 🛡️</small>"
            )
            st.markdown(f"<div class='{card_c}'><b>🪲 {p['loc']}</b> — دواء حشرات{sla_line}</div>", unsafe_allow_html=True)
            d1, d2 = st.columns(2)
            with d1:
                if st.button("✅ وصل", key=f"deliv_ok_{p['id']}", use_container_width=True):
                    with db["lock"]:
                        p["state"], p["ts"], p["time"] = ST_CHECK, time.time(), now_str()
                        log_audit_event("PEST_DELIVERED", p["loc"], "وصول المبيد (رفع درع العدالة)")
                        save_db()
                    st.rerun()
            with d2:
                if st.button("❌ ما وصل", key=f"deliv_no_{p['id']}", use_container_width=True):
                    with db["lock"]:
                        p["state"] = ST_PEST_LATE
                        log_audit_event("PEST_DELAYED", p["loc"], f"تأخر وصول المبيد ({hrs} ساعة)")
                        save_db()
                    st.rerun()

        sorted_reps = sorted(open_reps, key=lambda x: x.get("ts", 0))
        for r in sorted_reps:
            hrs = hours_since(r.get("ts", 0))
            rep_cnt = r.get("repeat", 1)
            breached = is_sla_breached(r.get("ts", 0))
            card_c = "task-card task-sla" if (breached or rep_cnt >= 2) else "task-card task-worker"
            rep_tag = f" • ❗ مرّة {rep_cnt}" if rep_cnt > 1 else ""
            sla_line = (
                f"<br><small style='color:#fda4af;'>🚨 <b>تجاوز مهلة 48 ساعة (متأخر {hrs} ساعة)</b> — درع العدالة مفعّل 🛡️</small>"
                if breached
                else f"<br><small style='color:#bae6fd;'>⏳ منذ {hrs} ساعة • درع العدالة مفعّل 🛡️</small>"
            )
            st.markdown(f"<div class='{card_c}'><b>🛠️ {r['loc']}</b> — {r['item']}{rep_tag}{sla_line}</div>", unsafe_allow_html=True)
            r1, r2 = st.columns(2)
            with r1:
                if st.button("✅ تصلّح", key=f"chk_ok_rep_{r['id']}", use_container_width=True):
                    with db["lock"]:
                        r["status"], r["closed"] = "تم الإصلاح", now_str()
                        log_audit_event("REPAIR_FIXED", r["loc"], f"إغلاق صيانة: {r['item']}")
                        save_db()
                    st.rerun()
            with r2:
                if st.button("❌ ما تصلّح", key=f"chk_no_rep_{r['id']}", use_container_width=True):
                    with db["lock"]:
                        r["repeat"] = r.get("repeat", 1) + 1
                        log_audit_event("REPAIR_PENDING", r["loc"], f"تأخر صيانة: {r['item']} ({hrs}س)")
                        save_db()
                    st.rerun()

    if pending_checks:
        st.markdown("##### 🔍 مراجعة النظافة والسخانات (كل 3 أيام)")
        sorted_checks = sorted(pending_checks, key=lambda x: (x.get("count", 1), days_since(x.get("ts", 0))), reverse=True)
        for f in sorted_checks:
            d_passed, cnt = days_since(f.get("ts", 0)), f.get("count", 1)
            is_due, is_rep = (d_passed >= CHECK_CYCLE_DAYS), (f.get("not_done") or cnt >= 2)
            card_cls = "task-card task-repeat" if is_rep else ("task-card task-due" if is_due else "task-card")
            age_badge = f"🔔 مرّ {d_passed} أيام (راجع الآن)" if is_due else f"⏳ مرّ {d_passed} يوم"
            attempt_badge = f" • ❗ مرّة {cnt}" if cnt > 1 else " • مرّة 1"
            cur_cause = f.get("root_cause", "")
            cause_line = f"<br><small style='color:#a5b4fc;'>🔍 السبب الجذري (إيشيكاوا): <b>{cur_cause}</b></small>" if cur_cause else ""

            st.markdown(
                f"<div class='{card_cls}'><b>{f['loc']}</b> — {f['detail']}{attempt_badge}<br>"
                f"<small style='color:#fbbf24;'>{age_badge}</small>{cause_line}</div>",
                unsafe_allow_html=True,
            )

            # قائمة اختيار السبب الجذري (إيشيكاوا) عند تكرار المخالفة
            if is_rep:
                rc_row1 = st.columns(2)
                rc_row2 = st.columns(2)
                rc_slots = [rc_row1[0], rc_row1[1], rc_row2[0], rc_row2[1]]
                for idx_rc, cause_txt in enumerate(ROOT_CAUSES_ISHIKAWA):
                    is_selected = cur_cause == cause_txt
                    btn_prefix = "✔️ " if is_selected else "🔍 "
                    with rc_slots[idx_rc]:
                        st.button(
                            f"{btn_prefix}{cause_txt}",
                            key=f"rc_{f['id']}_{idx_rc}",
                            on_click=set_ishikawa_cause,
                            args=(f["id"], cause_txt),
                            use_container_width=True,
                        )

            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ تم (ضبطت)", key=f"chk_ok_{f['id']}", use_container_width=True):
                    with db["lock"]:
                        f["state"], f["ts"], f["checked_at"], f["not_done"] = ST_DONE, time.time(), now_str(), False
                        log_audit_event("CHECK_RESOLVED", f["loc"], f"تمت المعالجة: {f['detail']}")
                        save_db()
                    st.rerun()
            with c2:
                if st.button("❌ ما تم", key=f"chk_no_{f['id']}", use_container_width=True):
                    with db["lock"]:
                        hk = f"{f['loc']}_{f['cat']}"
                        db["history"][hk] = db["history"].get(hk, 1) + 1
                        f["count"], f["not_done"], f["ts"], f["checked_at"] = db["history"][hk], True, time.time(), now_str()
                        log_audit_event("CHECK_REPEAT", f["loc"], f"لم يتم ({f['detail']}) — مرّة {f['count']}")
                        save_db()
                    st.rerun()

    if resolved_today:
        st.markdown("---")
        st.markdown(f"##### ✅ تم الإنجاز والمراجعة ({len(resolved_today)})")
        for res in reversed(resolved_today):
            st.markdown(f"<div class='task-card task-resolved'>✅ <b>{res['loc']}</b> — {res['detail']} ({res['state']})</div>", unsafe_allow_html=True)

# ==============================================================================
# الشاشة 3: لوحة المخاطر وكايزن، اجتماع الوقوف، والإرسال للواتساب (3️⃣ واتساب 📲)
# ==============================================================================
elif cur_tab == "whatsapp":
    sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"

    sla_txt = (
        f"<br>🚨 <b>تجاوز مهلة المشغّل (SLA +48 ساعة):</b> {kpi_data['sla_breaches']} بلاغ متأخر"
        if kpi_data["sla_breaches"] > 0
        else "<br>✅ <b>التزام المشغّل (SLA 48h):</b> لا توجد بلاغات متأخرة"
    )
    heater_risk_txt = (
        f"<br>🔥 <b>مخاطر سلامة متكررة (سخانات FMEA):</b> {'، '.join(kpi_data['high_risk_heaters'])}"
        if kpi_data["high_risk_heaters"]
        else ""
    )
    st.markdown(
        f"""
        <div class="risk-box">
            <b>🛡️ رادار إدارة المخاطر والحوكمة (Risk &amp; SLA):</b>
            {sla_txt}{heater_risk_txt}
            <br>🧾 <b>سجل التدقيق الموثّق (Audit Trail):</b> {len(db.get('audit_log', []))} حركة مسجلة بالوقت
        </div>
        """,
        unsafe_allow_html=True,
    )

    golden_line = f"<br>🏆 <b>الدور الذهبي:</b> {kpi_data['golden_floor']}" if kpi_data["golden_floor"] else ""
    hotspot_line = f"<br>🎯 <b>بؤرة التركيز (باريتو):</b> {kpi_data['hotspot_floor']}" if kpi_data["hotspot_floor"] else ""
    repair_line = f"<br>🔧 <b>أكثر عطل متكرر:</b> {kpi_data['top_repair']}" if kpi_data["top_repair"] else ""
    chronic_line = f"<br>🔁 <b>غرف متكررة (AAR):</b> {'، '.join(kpi_data['chronic_rooms'])}" if kpi_data["chronic_rooms"] else ""
    cause_kpi_line = f"<br>🔍 <b>أبرز سبب جذري (إيشيكاوا):</b> {kpi_data['top_cause']}" if kpi_data["top_cause"] else ""

    st.markdown(
        f"""
        <div class="kaizen-box">
            <b>📊 لوحة الجودة والتحسين المستمر (TQM &amp; Kaizen):</b><br>
            • التغطية: <b>{kpi_data['checked_count']}/{TOTAL_ROOMS}</b> ({kpi_data['coverage_pct']}%) | الالتزام: <b>{kpi_data['compliance_pct']}%</b>
            {golden_line}{hotspot_line}{repair_line}{chronic_line}{cause_kpi_line}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if worker_basket_count > 0:
        op_msg = build_operator_whatsapp(undelivered_pests, open_reps)
        st.markdown(f'<a href="{wa_app_url(op_msg)}" class="wa-btn-worker">👷 1. أرسل طلبات المشغل ({worker_basket_count}) 📲</a>', unsafe_allow_html=True)

    sup_msg = build_supervisor_whatsapp(db["followups"], open_reps, fixed_reps, sup_label, kpi_data)
    st.markdown(f'<a href="{wa_app_url(sup_msg)}" class="wa-btn">📋 2. أرسل التقرير للواتساب 📲</a>', unsafe_allow_html=True)

    standup_msg = build_daily_standup_summary(db["followups"], open_reps, kpi_data)
    st.markdown(f'<a href="{wa_app_url(standup_msg)}" class="wa-btn-standup">⚡ 3. أرسل أجندة اجتماع الوقوف (5 دقائق) 📲</a>', unsafe_allow_html=True)

    with st.expander("🧾 آخر 15 حركة في سجل التدقيق القانوني (Audit Log)"):
        recent_logs = list(reversed(db.get("audit_log", [])[-15:]))
        if not recent_logs:
            st.caption("لا توجد حركات مسجلة بعد.")
        else:
            for lg in recent_logs:
                st.caption(f"• `{lg['time']}` | **{lg['action']}** — {lg['target']} ({lg['note']})")

    with st.expander("📏 معيار الفحص الموحد (ISO 9001) وأجندة Stand-up"):
        st.text_area("اجتماع الوقوف:", value=standup_msg, height=160, label_visibility="collapsed")

    with st.expander("👁️ قراءة التقرير الكامل قبل الإرسال"):
        st.text_area("التقرير:", value=sup_msg, height=220, label_visibility="collapsed")

    with st.expander("📥 رابط ملصق سبت المُسلّم (لتسجيل الطالب ذاتياً بدون ID)"):
        st.caption("أضف ?basket=1 في نهاية رابط موقعك وضعه في QR أو NFC على سلة التسليم تحت:")
        st.code("https://maqsoom-deals.streamlit.app/?basket=1", language="text")

    with st.expander("💾 النسخ الاحتياطي وإلحاح البيانات (حفظ واستعادة)"):
        if cloud_mode != "local":
            st.success(f"☁️ الحفظ السحابي الدائم مفعّل ({cloud_mode}) — بياناتك محفوظة تلقائياً.")
        else:
            st.info("💾 وضع الحفظ المحلي الذري مفعّل. لتفعيل المزامنة السحابية الدائمة أضف SUPABASE_URL و SUPABASE_KEY في Secrets.")

        backup_json = json.dumps(
            {
                "updated_at": time.time(),
                "repairs": db["repairs"],
                "followups": db["followups"],
                "history": db["history"],
                "audit_log": db.get("audit_log", []),
            },
            ensure_ascii=False,
            indent=2,
        )
        st.download_button(
            "⬇️ تحميل نسخة احتياطية الآن (JSON)",
            data=backup_json,
            file_name=f"sakan_u3_backup_{datetime.now(KSA_TZ).strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            use_container_width=True,
        )

        uploaded_backup = st.file_uploader("⬆️ استعادة البيانات من ملف احتياطي", type=["json"], label_visibility="collapsed")
        if uploaded_backup is not None:
            if st.button("✅ تأكيد استعادة الملف الآن", use_container_width=True):
                try:
                    restored = json.loads(uploaded_backup.read().decode("utf-8"))
                    with db["lock"]:
                        db["repairs"] = restored.get("repairs", [])
                        db["followups"] = restored.get("followups", [])
                        db["history"] = restored.get("history", {})
                        db["audit_log"] = restored.get("audit_log", [])
                        log_audit_event("RESTORE_BACKUP", "النظام", "استعادة نسخة احتياطية")
                        save_db()
                    st.success("تمت استعادة جميع سجلات الغرف بنجاح!")
                    st.rerun()
                except Exception:
                    st.error("تعذر قراءة الملف، تأكد أنه ملف نسخة احتياطية صحيح.")

    if st.button("🌅 يوم جديد (احفظ الغرف اللي تحتاج مراجعة)", use_container_width=True):
        with db["lock"]:
            db["repairs"] = [r for r in db["repairs"] if r["status"] == "مفتوح"]
            db["followups"] = [f for f in db["followups"] if f["state"] in KEEP_NEXT_DAY_STATES]
            log_audit_event("NEW_DAY_RESET", "النظام", "بدء يوم جديد مع الاحتفاظ بالمعلقات")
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
                log_audit_event("FULL_WIPE", "النظام", "مسح كافة السجلات")
                save_db()
            st.session_state["undo_stack"].clear()
            st.session_state["floor_done_msg"] = ""
            st.rerun()
