from collections import Counter
from datetime import datetime, timedelta, timezone
import hmac
import html
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
import uuid
import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. التوجيه الذكي للمنظومة (سكن جامعة 3 + مَقسوم + المختبر التجريبي 2026)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

qp_app = ""
is_basket_kiosk = False
is_verify_kiosk = False
try:
    qp_app = str(st.query_params.get("app", "")).strip().lower()
    is_basket_kiosk = str(st.query_params.get("basket", "")) == "1"
    is_verify_kiosk = str(st.query_params.get("verify", "")) == "1"
except Exception:
    pass

if is_basket_kiosk or is_verify_kiosk:
    st.session_state["platform_mode"] = "sakan"
elif qp_app in {"sakan", "maqsoom", "lab"}:
    st.session_state["platform_mode"] = qp_app
elif "platform_mode" not in st.session_state:
    st.session_state["platform_mode"] = "sakan"

PLATFORM_MODE = st.session_state["platform_mode"]

PAGE_META = {
    "sakan": ("سكن جامعة 3", "🏢", "centered"),
    "maqsoom": ("مَقسوم | التجميع الذكي للعطور", "🧴", "centered"),
    "lab": ("المختبر التجريبي الشامل 2026", "🌐", "wide"),
}
_p_title, _p_icon, _p_layout = PAGE_META[PLATFORM_MODE]

st.set_page_config(
    page_title=_p_title,
    page_icon=_p_icon,
    layout=_p_layout,
    initial_sidebar_state="collapsed",
)


def switch_platform(target_mode: str):
    st.session_state["platform_mode"] = target_mode
    try:
        st.query_params["app"] = target_mode
    except Exception:
        pass


def trigger_full_rerun():
    try:
        st.rerun(scope="app")
    except TypeError:
        st.rerun()


def now_str() -> str:
    return datetime.now(KSA_TZ).strftime("%m/%d - %I:%M %p").replace("AM", "ص").replace("PM", "م")


# ==============================================================================
# 2. طبقة المزامنة السحابية الموحدة (Supabase اختياري + حفظ محلي ذري)
# ==============================================================================
def _get_secret(key: str) -> str:
    try:
        return str(st.secrets.get(key, "")).strip()
    except Exception:
        return ""


def get_cloud_config() -> dict:
    sb_url = _get_secret("SUPABASE_URL").rstrip("/")
    sb_key = _get_secret("SUPABASE_KEY")
    if sb_url and sb_key:
        return {"mode": "supabase", "url": sb_url, "key": sb_key}
    return {"mode": "local"}


def cloud_load_doc(doc_id: str) -> dict | None:
    cfg = get_cloud_config()
    if cfg["mode"] != "supabase":
        return None
    try:
        endpoint = f"{cfg['url']}/rest/v1/app_state?id=eq.{doc_id}&select=payload"
        req = urllib.request.Request(
            endpoint,
            headers={"apikey": cfg["key"], "Authorization": f"Bearer {cfg['key']}"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            rows = json.loads(resp.read().decode("utf-8"))
            if rows and isinstance(rows[0].get("payload"), dict):
                return rows[0]["payload"]
    except Exception:
        pass
    return None


def _push_cloud_doc_worker(doc_id: str, payload_obj: dict):
    cfg = get_cloud_config()
    if cfg["mode"] != "supabase":
        return
    try:
        endpoint = f"{cfg['url']}/rest/v1/app_state"
        body = json.dumps({"id": doc_id, "payload": payload_obj}, ensure_ascii=False).encode("utf-8")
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
        urllib.request.urlopen(req, timeout=4).read()
    except Exception:
        pass


# ==============================================================================
# ==============================================================================
# النظام الأول (الافتراضي): «سكن جامعة 3» — النسخة الميدانية الحية
# ==============================================================================
# ==============================================================================
if PLATFORM_MODE == "sakan":
    LOCATION_TAG = "سكن جامعة 3"
    LOCATION_URDU = "یونیورسٹی ہاسٹل 3"
    SUPERVISOR_NAME = "فارس العصيمي"
    DATA_FILE = "sakan_u3_pro.json"
    CLOUD_DOC_ID = "sakan_u3_main"
    MAX_RECORDS = 200
    MAX_AUDIT_LOGS = 500
    CHECK_CYCLE_DAYS = 3
    CLEAN_RESET_DAYS = 5
    SLA_HOURS = 48

    ST_CLEAN = "غرفة نظيفة (تخطي) 🌟"
    ST_LOCKED = "🔒 مقفلة"
    ST_COOKING = "🍳 يطبخ — ينزّله في السبت"
    ST_BASKET = "📥 في سبت المُسلّم ✅"
    ST_CHECK = "بانتظار التشيك"
    ST_PEST_WAIT = "📦 بانتظار تسليم المبيد"
    ST_PEST_LATE = "⚠️ لم يُسلّم المبيد بعد"
    ST_DONE = "تم ✅"

    REP_OPEN = "مفتوح"
    REP_VERIFY = "بانتظار تأكيد الساكن 👍"
    REP_FIXED = "تم الإصلاح"

    VANISH_STATES = {ST_CLEAN, ST_DONE, ST_BASKET}
    RESOLVED_STATES = {ST_DONE, ST_BASKET, ST_CLEAN}
    REPLACEABLE_STATES = {ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE, ST_CLEAN, ST_LOCKED}
    KEEP_NEXT_DAY_STATES = {ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE}
    VIOLATION_CATS = {"سحب سخان", "إنذار نظافة", "سخان ونظافة", "تنزيل سخان"}

    ROOT_CAUSES_ISHIKAWA = [
        "غير محدد",
        "نقص تجهيزات بالمبنى",
        "عدم وضوح التعليمات",
        "تأخر صيانة سابقة",
        "تكرار مخالفة متعمدة",
    ]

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
        "المكيف": "❄️ اے سی ٹھیک کرنا ہے",
        "تهريب خفيف": "💧 پانی لیکج / فلوٹ والو ٹھیک کرنا ہے",
        "كهرباء / فيش": "⚡ بجلی / ساکٹ ٹھیک کرنا ہے",
    }

    MAINT_EMOJI = {
        "المكيف": "❄️",
        "تهريب خفيف": "💧",
        "كهرباء / فيش": "⚡",
    }

    for k, v in [
        ("sel_floor", "1"),
        ("sel_room", "101"),
        ("active_tab", "rooms"),
        ("undo_stack", []),
        ("show_hidden", False),
        ("shield_block_msg", ""),
        ("quick_cmd_feedback", ""),
    ]:
        if k not in st.session_state:
            st.session_state[k] = v

    active_flr = st.session_state["sel_floor"]
    active_rm = st.session_state["sel_room"]
    cur_tab = st.session_state["active_tab"]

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

    div.st-key-b_star button {{ height: 60px !important; font-size: 1.2em !important; background: rgba(16, 185, 129, 0.24) !important; border: 2.5px solid #10b981 !important; color: #6ee7b7 !important; }}
    div.st-key-btn_batch_clean button {{ height: 44px !important; font-size: 0.93em !important; background: rgba(16, 185, 129, 0.14) !important; border: 1.5px dashed #34d399 !important; color: #a7f3d0 !important; }}
    div.st-key-btn_quick_exec button {{ height: 44px !important; font-size: 0.95em !important; background: rgba(56, 189, 248, 0.22) !important; border: 2px solid #38bdf8 !important; color: #e0f2fe !important; }}

    div.st-key-b_drop_heater button {{ background: rgba(234, 179, 8, 0.2) !important; border-color: #eab308 !important; color: #fef08a !important; }}
    div.st-key-b_heater button, div.st-key-b_clean button, div.st-key-b_both button {{ background: rgba(245, 158, 11, 0.16) !important; border-color: rgba(251, 191, 36, 0.55) !important; color: #fde68a !important; }}
    div.st-key-b_pest button {{ height: 50px !important; background: rgba(168, 85, 247, 0.2) !important; border-color: rgba(192, 132, 252, 0.65) !important; color: #e9d5ff !important; }}
    div.st-key-m_ac button, div.st-key-m_leak button, div.st-key-m_elec button {{ height: 47px !important; font-size: 0.94em !important; background: rgba(14, 165, 233, 0.16) !important; border-color: rgba(56, 189, 248, 0.5) !important; color: #bae6fd !important; }}
    div[class*="st-key-quick_drop_"] button, div[class*="st-key-kiosk_drop_"] button {{ height: 50px !important; background: rgba(234, 179, 8, 0.2) !important; border: 2px solid #eab308 !important; color: #fef08a !important; font-size: 0.98em !important; }}

    div.st-key-b_locked button {{ height: 46px !important; font-size: 0.94em !important; background: rgba(148, 163, 184, 0.16) !important; border: 1.5px solid #64748b !important; color: #e2e8f0 !important; }}
    div.st-key-btn_undo button {{ height: 46px !important; font-size: 0.94em !important; background: rgba(244, 63, 94, 0.18) !important; border: 1.5px solid #f43f5e !important; color: #fda4af !important; }}
    div.st-key-btn_clear_room button {{ height: 46px !important; font-size: 0.94em !important; background: rgba(148, 163, 184, 0.12) !important; border: 1.5px solid #475569 !important; color: #cbd5e1 !important; }}
    div.st-key-btn_toggle_hidden button {{ height: 40px !important; font-size: 0.86em !important; background: #111827 !important; border: 1px dashed #475569 !important; color: #94a3b8 !important; }}

    div[class*="st-key-deliv_ok_"] button, div[class*="st-key-chk_ok_"] button, div[class*="st-key-drop_ok_"] button, div[class*="st-key-ver_ok_"] button {{ height: 52px !important; background: rgba(16, 185, 129, 0.24) !important; border: 2px solid #10b981 !important; color: #6ee7b7 !important; font-size: 1.02em !important; }}
    div[class*="st-key-deliv_no_"] button, div[class*="st-key-chk_no_"] button, div[class*="st-key-drop_no_"] button, div[class*="st-key-ver_no_"] button {{ height: 52px !important; background: rgba(244, 63, 94, 0.18) !important; border: 2px solid rgba(244, 63, 94, 0.6) !important; color: #fda4af !important; font-size: 1.02em !important; }}

    .top-bar {{ display: flex; justify-content: space-between; align-items: center; background: #111827; border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px; padding: 7px 12px; margin-bottom: 6px; font-weight: 900; font-size: 0.87em; }}
    .radar-bar {{ display: flex; justify-content: space-between; align-items: center; background: rgba(30, 41, 59, 0.65); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; padding: 5px 10px; margin: 4px 0; font-size: 0.83em; font-weight: 800; color: #94a3b8; }}
    .floor-header-pill {{ background: #1e293b; border-right: 4px solid #38bdf8; border-radius: 8px; padding: 5px 10px; margin: 8px 0 4px 0; font-size: 0.88em; font-weight: 900; color: #bae6fd; }}
    .floor-wait-title {{ font-size: 0.85em; font-weight: 900; color: #fde047; margin: 5px 2px 3px 0; }}
    .room-hero {{ background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%); border: 2.5px solid #10b981; border-radius: 16px; padding: 9px 10px; margin: 5px 0 6px 0; text-align: center; }}
    .room-hero-shield {{ background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%) !important; border: 2.5px solid #38bdf8 !important; }}
    .room-hero-big {{ font-size: 1.4em; font-weight: 900; color: #ecfdf5; }}
    .room-hero-sub {{ font-size: 0.86em; color: #a7f3d0; margin-top: 2px; font-weight: 800; }}
    .shield-badge {{ display: inline-block; background: rgba(56, 189, 248, 0.2); border: 1px solid #38bdf8; color: #bae6fd; border-radius: 8px; padding: 2px 8px; font-size: 0.8em; margin-top: 4px; font-weight: 900; }}
    .shield-alert {{ background: rgba(56, 189, 248, 0.18); border: 2px solid #38bdf8; border-radius: 12px; padding: 9px 11px; margin: 5px 0; font-size: 0.88em; font-weight: 900; color: #e0f2fe; text-align: center; }}
    .done-banner {{ background: rgba(16, 185, 129, 0.22); border: 2px solid #34d399; border-radius: 13px; padding: 11px; margin: 5px 0; text-align: center; font-weight: 900; font-size: 0.96em; color: #a7f3d0; }}
    .pred-box {{ background: linear-gradient(135deg, #311042 0%, #0f172a 100%); border: 1.5px solid #f59e0b; border-radius: 14px; padding: 11px 13px; margin: 7px 0; font-size: 0.9em; line-height: 1.65; }}
    .kaizen-box {{ background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%); border: 1.5px solid #6366f1; border-radius: 14px; padding: 11px 13px; margin: 7px 0; font-size: 0.9em; line-height: 1.65; }}
    .task-card {{ background: #111827; border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 13px; padding: 10px 12px; margin-top: 5px; margin-bottom: 4px; font-size: 0.95em; }}
    .task-due {{ background: rgba(245, 158, 11, 0.18) !important; border: 2px solid #f59e0b !important; }}
    .task-repeat {{ background: rgba(244, 63, 94, 0.16) !important; border: 2px solid rgba(244, 63, 94, 0.6) !important; }}
    .task-sla {{ background: rgba(244, 63, 94, 0.24) !important; border: 2.5px solid #f43f5e !important; }}
    .task-worker {{ background: rgba(168, 85, 247, 0.15) !important; border: 2px solid rgba(192, 132, 252, 0.55) !important; }}
    .task-verify {{ background: rgba(14, 165, 233, 0.16) !important; border: 2px solid #38bdf8 !important; }}
    .task-resolved {{ background: rgba(16, 185, 129, 0.14) !important; border: 1.5px solid #10b981 !important; color: #a7f3d0 !important; }}
    .wa-btn {{ display: block; background: #10b981 !important; color: #022c22 !important; text-align: center; padding: 16px; border-radius: 15px; font-weight: 900; font-size: 1.1em; text-decoration: none !important; margin: 8px 0; }}
    .wa-btn-worker {{ display: block; background: linear-gradient(135deg, #8b5cf6 0%, #0ea5e9 100%) !important; color: #ffffff !important; text-align: center; padding: 16px; border-radius: 15px; font-weight: 900; font-size: 1.1em; text-decoration: none !important; margin: 8px 0; }}
    .wa-btn-pred {{ display: block; background: #d97706 !important; color: #ffffff !important; text-align: center; padding: 13px; border-radius: 14px; font-weight: 900; font-size: 0.98em; text-decoration: none !important; margin: 6px 0; }}
    </style>
    """,
        unsafe_allow_html=True,
    )

    def load_sakan_db() -> dict:
        local_data = None
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    local_data = json.load(f)
            except Exception:
                pass
        remote_data = cloud_load_doc(CLOUD_DOC_ID)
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
    def get_sakan_db():
        data = load_sakan_db()
        return {
            "lock": threading.Lock(),
            "updated_at": data.get("updated_at", 0),
            "repairs": data["repairs"],
            "followups": data["followups"],
            "history": data["history"],
            "audit_log": data["audit_log"],
        }

    db = get_sakan_db()

    def log_audit_event(action: str, target: str, note: str = ""):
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
        active = [f for f in db["followups"] if f["state"] not in VANISH_STATES]
        resolved = [f for f in db["followups"] if f["state"] in VANISH_STATES]
        keep_resolved = max(0, MAX_RECORDS - len(active))
        db["followups"] = (resolved[-keep_resolved:] + active) if keep_resolved > 0 else active

    def save_db():
        now_ts = time.time()
        db["updated_at"] = now_ts
        payload = {
            "updated_at": now_ts,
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
        if get_cloud_config()["mode"] == "supabase":
            threading.Thread(target=_push_cloud_doc_worker, args=(CLOUD_DOC_ID, payload), daemon=True).start()

    if hasattr(st, "fragment"):
        @st.fragment(run_every=8)
        def live_auto_sync_watcher():
            cutoff = time.time() - (CLEAN_RESET_DAYS * 86400)
            changed = False
            with db["lock"]:
                before_len = len(db["followups"])
                db["followups"] = [
                    f for f in db["followups"]
                    if not (f["state"] in VANISH_STATES and f.get("ts", 0) > 0 and f.get("ts", 0) <= cutoff)
                ]
                if len(db["followups"]) != before_len:
                    save_db()
                    changed = True
            remote = cloud_load_doc(CLOUD_DOC_ID)
            if remote and remote.get("updated_at", 0) > db.get("updated_at", 0) + 0.5:
                with db["lock"]:
                    db["updated_at"] = remote["updated_at"]
                    db["repairs"] = remote.get("repairs", [])
                    db["followups"] = remote.get("followups", [])
                    db["history"] = remote.get("history", {})
                    db["audit_log"] = remote.get("audit_log", [])
                    changed = True
            if changed:
                trigger_full_rerun()

        live_auto_sync_watcher()

    def days_since(ts_epoch: float) -> int:
        return int((time.time() - ts_epoch) // 86400) if ts_epoch else 0

    def hours_since(ts_epoch: float) -> int:
        return int((time.time() - ts_epoch) // 3600) if ts_epoch else 0

    def is_sla_breached(ts_epoch: float) -> bool:
        return bool(ts_epoch and (time.time() - ts_epoch) >= (SLA_HOURS * 3600))

    def wa_app_url(msg: str) -> str:
        return f"whatsapp://send?text={urllib.parse.quote(msg)}"

    def short_room(raw: str) -> str:
        clean = str(raw).strip().translate(ARABIC_DIGITS)
        digits = "".join(filter(str.isdigit, clean))
        return digits if digits else clean

    def is_valid_room(rc: str) -> bool:
        if len(rc) == 3 and rc.isdigit() and rc[0] in FLOORS:
            return 1 <= int(rc[1:]) <= FLOORS[rc[0]]["count"]
        return False

    def format_room(raw: str) -> str:
        rc = short_room(raw)
        if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
            return f"غرفة {rc} ({FLOORS[rc[0]]['name']})"
        return f"غرفة {rc}" if rc.isdigit() else rc

    def fmt_repair_list(reps: list[dict]) -> str:
        out = []
        for r in reps:
            code = r.get("room_code", r["loc"])
            emo = MAINT_EMOJI.get(r["item"], "🛠️")
            hrs = hours_since(r.get("ts", 0))
            sla_tag = f" 🚨{hrs}س" if is_sla_breached(r.get("ts", 0)) else ""
            out.append(f"{code} ({emo} {r['item']}{sla_tag})")
        return "، ".join(out)

    def build_room_index(followups: list[dict], repairs: list[dict]) -> dict[str, dict]:
        idx: dict[str, dict] = {}
        for f in followups:
            rc = str(f.get("room_code", ""))
            if rc:
                idx.setdefault(rc, {"f": None, "r": []})["f"] = f
        for r in repairs:
            if r.get("status") in {REP_OPEN, REP_VERIFY}:
                rc = str(r.get("room_code", ""))
                if rc:
                    idx.setdefault(rc, {"f": None, "r": []})["r"].append(r)
        return idx

    def get_justice_shield_reasons(room_num: str, room_idx: dict) -> list[str]:
        info = room_idx.get(short_room(room_num))
        if not info:
            return []
        reasons = []
        for r in info["r"]:
            if r.get("status") == REP_OPEN:
                reasons.append(f"{MAINT_EMOJI.get(r['item'], '🛠️')} {r['item']}")
        f = info["f"]
        if f and f["state"] in {ST_PEST_WAIT, ST_PEST_LATE}:
            reasons.append("🪲 مبيد معلق")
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
                    f["root_cause"] = "" if cause == "غير محدد" else cause
                    log_audit_event("ISHIKAWA_CAUSE", f["loc"], f["root_cause"] or "مسح السبب")
                    save_db()
                    break

    def compute_insights_and_predictions(followups: list[dict], repairs: list[dict]) -> dict:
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

        chronic = list(
            dict.fromkeys(
                str(f.get("room_code", f["loc"]))
                for f in inspected
                if (f.get("count", 1) >= 2 or f.get("not_done")) and f["state"] not in RESOLVED_STATES
            )
        )

        sla_breached_reps = [r for r in repairs if r.get("status") == REP_OPEN and is_sla_breached(r.get("ts", 0))]
        sla_breached_pests = [f for f in followups if f["state"] in {ST_PEST_WAIT, ST_PEST_LATE} and is_sla_breached(f.get("ts", 0))]

        flr_plumbing, flr_ac = Counter(), Counter()
        for r in repairs:
            rc = str(r.get("room_code", ""))
            if len(rc) >= 3 and rc[0] in FLOORS:
                if r["item"] == "تهريب خفيف":
                    flr_plumbing[rc[0]] += 1
                elif r["item"] == "المكيف":
                    flr_ac[rc[0]] += 1

        predictive_alert = None
        if flr_plumbing and flr_plumbing.most_common(1)[0][1] >= 2:
            f_code, cnt_p = flr_plumbing.most_common(1)[0]
            f_name = FLOORS[f_code]["name"]
            rooms_p = [r["room_code"] for r in repairs if str(r.get("room_code", "")).startswith(f_code) and r["item"] == "تهريب خفيف"]
            predictive_alert = {
                "title": f"💧 بؤرة سباكة في {f_name} ({cnt_p} غرف)",
                "action": f"اجتماع سباك 10 دقائق + مسح صوبر السيفونات لغرف {f_name} دفعة واحدة.",
                "math": f"تكلفة وقائية ~{cnt_p * 20} ريال تمنع تلف أسقف/مياه ~{cnt_p * 400} ريال.",
                "wa_script": (
                    f"السلام عليكم يا مهندس السباكة 💧\n"
                    f"عندنا {cnt_p} غرف في *{f_name}* ({'، '.join(rooms_p)}) فيها تهريب مياه (صوبر سيفون). "
                    f"جهّز معك {cnt_p + 2} عوامات صوبر وعدتك، نمسح الدور كامل في 15 دقيقة ونقفلها اليوم ✅"
                ),
            }
        elif flr_ac and flr_ac.most_common(1)[0][1] >= 2:
            f_code, cnt_a = flr_ac.most_common(1)[0]
            f_name = FLOORS[f_code]["name"]
            rooms_a = [r["room_code"] for r in repairs if str(r.get("room_code", "")).startswith(f_code) and r["item"] == "المكيف"]
            predictive_alert = {
                "title": f"❄️ بؤرة تكييف في {f_name} ({cnt_a} غرف)",
                "action": f"تجميع بلاغات {f_name} في مسار واحد لتنظيف ليّ التصريف والفلاتر.",
                "math": f"غسيل وقائي ~{cnt_a * 30} ريال يمنع احتراق كمبروسرات ~{cnt_a * 900} ريال.",
                "wa_script": (
                    f"حياك الله يا مهندس التكييف ❄️\n"
                    f"جمعت لك بلاغات *{f_name}* ({'، '.join(rooms_a)}) في مسار واحد لتوفير وقتك (غسيل تصريف / كباستور). "
                    f"نبدأ بالدور الحين ونقفلها قبل تجاوز 48 ساعة ✅"
                ),
            }

        return {
            "checked_count": len(checked),
            "coverage_pct": coverage_pct,
            "compliance_pct": compliance_pct,
            "golden_floor": golden_floor,
            "hotspot_floor": hotspot_floor,
            "chronic_rooms": chronic,
            "sla_breaches": len(sla_breached_reps) + len(sla_breached_pests),
            "predictive_alert": predictive_alert,
        }

    # --- بوابة 1: سبت المُسلّم الذاتي (?basket=1) ---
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

    # --- بوابة 2: تأكيد جودة الصيانة من الساكن (?verify=1) ---
    if is_verify_kiosk:
        verify_list = [r for r in db["repairs"] if r.get("status") == REP_VERIFY]
        st.markdown(
            f"""
            <div class="room-hero room-hero-shield">
                <div class="room-hero-big">👍 تأكيد جودة الصيانة — {LOCATION_TAG}</div>
                <div class="room-hero-sub">المس غرفتك وأكّد لنا إذا العطل تصلّح تماماً أو لا زال يحتاج متابعة</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.get("verify_done_msg"):
            st.markdown(f'<div class="done-banner">{st.session_state.pop("verify_done_msg")}</div>', unsafe_allow_html=True)

        if not verify_list:
            st.markdown('<div class="task-card" style="text-align:center;">لا توجد طلبات صيانة بانتظار التأكيد حالياً ✅</div>', unsafe_allow_html=True)
        else:
            for rep in verify_list:
                emo = MAINT_EMOJI.get(rep["item"], "🛠️")
                st.markdown(f"<div class='task-card task-verify'><b>{emo} {rep['loc']}</b> — {rep['item']}</div>", unsafe_allow_html=True)
                v1, v2 = st.columns(2)
                with v1:
                    if st.button("👍 ضبط 100%", key=f"ver_ok_{rep['id']}", use_container_width=True):
                        with db["lock"]:
                            rep["status"] = REP_FIXED
                            rep["closed"] = now_str()
                            log_audit_event("RESIDENT_VERIFIED_OK", rep["loc"], f"تأكيد الساكن: {rep['item']}")
                            save_db()
                        st.session_state["verify_done_msg"] = f"🌟 شكراً يا راعي {rep['loc']}! تم إغلاق البلاغ بنجاح."
                        st.rerun()
                with v2:
                    if st.button("👎 لا زال عطلان", key=f"ver_no_{rep['id']}", use_container_width=True):
                        with db["lock"]:
                            rep["status"] = REP_OPEN
                            rep["repeat"] = rep.get("repeat", 1) + 1
                            rep["ts"] = time.time()
                            log_audit_event("RESIDENT_REJECTED", rep["loc"], f"إعادة فتح بلاغ: {rep['item']}")
                            save_db()
                        st.session_state["verify_done_msg"] = f"🛠️ أبشر! أعدنا فتح البلاغ لـ {rep['loc']} كأولوية عاجلة."
                        st.rerun()
        st.stop()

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
                statuses.append(f"☑️ ضبطت (تعود بيضاء بعد {rem_d} يوم)")
            elif f["state"] == ST_BASKET:
                statuses.append(ST_BASKET)
            elif f["state"] == ST_COOKING:
                statuses.append("🍳 يطبخ (ينزّله في السبت)")
            elif f["cat"] == "نظيفة":
                rem_d = max(1, CLEAN_RESET_DAYS - days_since(f.get("ts", 0)))
                statuses.append(f"🌟 نظيفة (تعود بيضاء بعد {rem_d} يوم)")
            elif f["cat"] == "مبيد":
                hrs = hours_since(f.get("ts", 0))
                sla_s = f" 🚨{hrs}س" if is_sla_breached(f.get("ts", 0)) else ""
                statuses.append(f"🪲 دواء{sla_s}")
            else:
                rep_s = f" (مرّة {f['count']})" if f.get("count", 1) > 1 else ""
                statuses.append(f"🟠 {f['detail']}{rep_s}")
        for r in info["r"]:
            emo = MAINT_EMOJI.get(r["item"], "🛠️")
            if r.get("status") == REP_VERIFY:
                statuses.append(f"{emo} {r['item']} (بانتظار تأكيد الساكن 👍)")
            else:
                hrs = hours_since(r.get("ts", 0))
                sla_s = f" 🚨{hrs}س" if is_sla_breached(r.get("ts", 0)) else ""
                statuses.append(f"{emo} {r['item']}{sla_s}")
        return (" | ".join(statuses), True) if statuses else ("⚪ لم تُفحص بعد", False)

    def build_operator_whatsapp(undelivered_pests: list[dict], open_repairs: list[dict]) -> str:
        sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"
        lines = [
            "السلام عليكم ورحمة الله وبركاته 🌹",
            f"🏢 *{LOCATION_TAG}* | *{LOCATION_URDU}*",
            f"المشرف: *{sup_label}* | سپروائزر: *{sup_label}*",
        ]
        if undelivered_pests:
            lines.append(f"\n*🪲 دواء حشرات ({len(undelivered_pests)}) — (کیڑے مار دوا):*")
            for p in sorted(undelivered_pests, key=lambda x: str(x.get("room_code", ""))):
                rc = str(p.get("room_code", ""))
                urgent = " 🚨 *(متأخر +48س)*" if is_sla_breached(p.get("ts", 0)) else ""
                if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
                    flr = FLOORS[rc[0]]
                    lines.append(f"• 🪲 *{rc}* ({flr['name']} / {flr['urdu']}){urgent} — ✅ نعم | ❌ لا")
                else:
                    lines.append(f"• 🪲 {p['loc']}{urgent} — ✅ نعم | ❌ لا")
        if open_repairs:
            lines.append(f"\n*🛠️ صيانة مطلوبة ({len(open_repairs)}) — (مرمت کا کام):*")
            for r in sorted(open_repairs, key=lambda x: str(x.get("room_code", ""))):
                rc = str(r.get("room_code", ""))
                emo = MAINT_EMOJI.get(r["item"], "🛠️")
                urdu_act = MAINT_URDU.get(r["item"], r["item"])
                urgent = " 🚨 *(متأخر +48س)*" if is_sla_breached(r.get("ts", 0)) else ""
                if len(rc) >= 3 and rc[0] in FLOORS and rc.isdigit():
                    flr = FLOORS[rc[0]]
                    lines.append(f"• {emo} *{rc}* ({flr['urdu']}) : *{r['item']}* ({urdu_act}){urgent} — ✅ نعم | ❌ لا")
                else:
                    lines.append(f"• {emo} {r['loc']} : *{r['item']}* ({urdu_act}){urgent} — ✅ نعم | ❌ لا")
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
            f"📊 *المؤشرات:* التغطية *{kpi['checked_count']}/{TOTAL_ROOMS}* ({kpi['coverage_pct']}%) | الالتزام: *{kpi['compliance_pct']}%* | للمتابعة: *{len(active_f)}*",
        ]

        insights = []
        if kpi["golden_floor"]:
            insights.append(f"  • 🏆 الدور الذهبي: {kpi['golden_floor']}")
        if kpi["hotspot_floor"]:
            insights.append(f"  • 🎯 بؤرة التركيز (80/20): {kpi['hotspot_floor']}")
        if kpi["sla_breaches"] > 0:
            insights.append(f"  • 🚨 متأخرات المشغّل (+48 ساعة): {kpi['sla_breaches']} بلاغ")
        if kpi["chronic_rooms"]:
            insights.append(f"  • 🔁 غرف متكررة: {'، '.join(kpi['chronic_rooms'])}")
        if insights:
            lines.append("\n*💡 ملخص الأداء والمخاطر:*")
            lines.extend(insights)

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
                lines.append(f"  • عند المشغل ({len(wait_p)}): {compress_room_ranges([str(x.get('room_code', x['loc'])) for x in wait_p])}")
            if act_p:
                lines.append(f"  • وصل ونراجع بعد 3 أيام ({len(act_p)}): {compress_room_ranges([str(x.get('room_code', x['loc'])) for x in act_p])}")
        if open_reps:
            lines.append(f"\n🛠️ *صيانة مفتوحة ({len(open_reps)}):*\n  • {fmt_repair_list(open_reps)}")
        if in_basket:
            lines.append(f"\n📥 *تم تسليم السخان بالسبت ({len(in_basket)}):*\n  • {compress_room_ranges([str(x.get('room_code', x['loc'])) for x in in_basket])}")
        if done_clean:
            lines.append(f"\n✅ *غرف ضبطت وصارت نظيفة ({len(done_clean)}):*\n  • {compress_room_ranges([str(x.get('room_code', x['loc'])) for x in done_clean])}")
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

    def record_daily(cat: str, label: str, target_room: str = ""):
        raw_room = (target_room or st.session_state.get("sel_room", "")).strip()
        if not raw_room:
            return
        st.session_state["shield_block_msg"] = ""
        loc, ts, now_ep = format_room(raw_room), now_str(), time.time()
        is_star = cat == "نظيفة"
        is_locked = cat == "مقفلة"
        is_pest = cat == "مبيد"
        is_drop = cat == "تنزيل سخان"

        with db["lock"]:
            if cat in VIOLATION_CATS:
                cur_idx = build_room_index(db["followups"], db["repairs"])
                shield_reasons = get_justice_shield_reasons(raw_room, cur_idx)
                if shield_reasons:
                    st.session_state["shield_block_msg"] = (
                        f"🛡️ درع العدالة منع تسجيل «{label}» على {loc}: "
                        f"يوجد طلب معلق ({' + '.join(shield_reasons)})."
                    )
                    log_audit_event("SHIELD_BLOCKED", loc, f"منع {label}")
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

    def record_maint(issue_label: str, target_room: str = ""):
        raw_room = (target_room or st.session_state.get("sel_room", "")).strip()
        if not raw_room:
            return
        st.session_state["shield_block_msg"] = ""
        loc = format_room(raw_room)
        with db["lock"]:
            if any(r["loc"] == loc and r["item"] == issue_label and r["status"] in {REP_OPEN, REP_VERIFY} for r in db["repairs"]):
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
                "status": REP_OPEN,
                "repeat": db["history"][hk],
            })
            db["repairs"] = db["repairs"][-MAX_RECORDS:]
            log_audit_event("RECORD_MAINT", loc, f"{issue_label} (درع العدالة)")
            save_db()
            push_undo({"type": "maint", "tid": tid, "h_key": hk, "prev_room": raw_room})
        advance_to_next_unvisited(raw_room)

    def execute_quick_voice_command(raw_cmd: str):
        txt = str(raw_cmd).strip().translate(ARABIC_DIGITS)
        m = re.search(r"\b([1-6]\d{2})\b", txt)
        if not m:
            st.session_state["quick_cmd_feedback"] = "⚠️ اكتب رقم الغرفة الصحيح (مثل: 304 صوبر ومكيف)"
            return
        rm = m.group(1)
        if not is_valid_room(rm):
            st.session_state["quick_cmd_feedback"] = f"⚠️ رقم الغرفة {rm} غير موجود في خريطة السكن"
            return

        select_room(rm)
        executed = []

        if "مكيف" in txt:
            record_maint("المكيف", target_room=rm)
            executed.append("❄️ مكيف")
        if any(w in txt for w in ["موية", "ماء", "تهريب", "صوبر", "سيفون"]):
            record_maint("تهريب خفيف", target_room=rm)
            executed.append("💧 موية/صوبر")
        if any(w in txt for w in ["كهرباء", "فيش", "لمبة"]):
            record_maint("كهرباء / فيش", target_room=rm)
            executed.append("⚡ كهرباء")

        if "نظيفة" in txt:
            record_daily("نظيفة", "نظيفة", target_room=rm)
            executed.append("🌟 نظيفة")
        elif "مقفلة" in txt:
            record_daily("مقفلة", "مقفلة", target_room=rm)
            executed.append("🔒 مقفلة")
        elif any(w in txt for w in ["مبيد", "دواء", "حشرات"]):
            record_daily("مبيد", "دواء", target_room=rm)
            executed.append("🪲 مبيد")
        elif any(w in txt for w in ["يطبخ", "سبت"]):
            record_daily("تنزيل سخان", "سخان (يخلص طبخ وينزّله في السبت)", target_room=rm)
            executed.append("🍳 يطبخ")
        elif "سخان" in txt and "نظافة" in txt:
            record_daily("سخان ونظافة", "سخان ونظافة", target_room=rm)
            executed.append("⚠️ سخان + نظافة")
        elif "سخان" in txt:
            record_daily("سحب سخان", "سحب سخان", target_room=rm)
            executed.append("🔌 سحب سخان")
        elif "نظافة" in txt:
            record_daily("إنذار نظافة", "نظافة", target_room=rm)
            executed.append("🗑️ نظافة")

        if executed:
            st.session_state["quick_cmd_feedback"] = f"✅ نُفّذ لغرفة {rm}: {' + '.join(executed)}"
        else:
            st.session_state["quick_cmd_feedback"] = f"🚪 تم الانتقال لغرفة {rm} — اختر الحالة بالأسفل"

    def mark_remaining_floor_clean(flr_code: str):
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

    def clear_room_status(room_num: str):
        loc = format_room(room_num)
        st.session_state["shield_block_msg"] = ""
        with db["lock"]:
            rem_f = [f for f in db["followups"] if f["loc"] == loc]
            rem_r = [r for r in db["repairs"] if r["loc"] == loc and r["status"] in {REP_OPEN, REP_VERIFY}]
            if not rem_f and not rem_r:
                return
            db["followups"] = [f for f in db["followups"] if f["loc"] != loc]
            db["repairs"] = [r for r in db["repairs"] if not (r["loc"] == loc and r["status"] in {REP_OPEN, REP_VERIFY})]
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

    room_index = build_room_index(db["followups"], db["repairs"])
    open_reps = [r for r in db["repairs"] if r.get("status") == REP_OPEN]
    verify_reps = [r for r in db["repairs"] if r.get("status") == REP_VERIFY]
    fixed_reps = [r for r in db["repairs"] if r.get("status") == REP_FIXED]
    cooking_heaters = [f for f in db["followups"] if f["state"] == ST_COOKING]
    undelivered_pests = [f for f in db["followups"] if f["state"] in {ST_PEST_WAIT, ST_PEST_LATE}]
    pending_checks = [f for f in db["followups"] if f["state"] == ST_CHECK]
    resolved_today = [f for f in db["followups"] if f["state"] in {ST_DONE, ST_BASKET}]

    worker_basket_count = len(undelivered_pests) + len(open_reps)
    review_total_count = len(cooking_heaters) + worker_basket_count + len(verify_reps) + len(pending_checks)
    undo_len = len(st.session_state.get("undo_stack", []))
    kpi_data = compute_insights_and_predictions(db["followups"], db["repairs"])
    sync_icon = "☁️" if get_cloud_config()["mode"] == "supabase" else "💾"
    sla_badge = f" | 🚨 {kpi_data['sla_breaches']}" if kpi_data["sla_breaches"] > 0 else ""

    st.markdown(
        f"""
        <div class="top-bar">
            <span>🏢 {LOCATION_TAG} ({kpi_data['coverage_pct']}%) {sync_icon}</span>
            <span>🔍 للمراجعة: {review_total_count}{sla_badge} &nbsp;|&nbsp; ✅ تم: {len(resolved_today)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    n_cols = st.columns(3)
    n_cols[0].button("1️⃣ الغرف", key="nav_rooms", on_click=set_tab, args=("rooms",), use_container_width=True)
    n_cols[1].button(f"2️⃣ المراجعة ({review_total_count})", key="nav_review", on_click=set_tab, args=("review",), use_container_width=True)
    n_cols[2].button("3️⃣ واتساب 📲", key="nav_whatsapp", on_click=set_tab, args=("whatsapp",), use_container_width=True)

    if cur_tab == "rooms":
        qc1, qc2 = st.columns([2.3, 1])
        with qc1:
            q_txt = st.text_input(
                "أمر سريع:",
                placeholder="🎙️ إملاء سريع: مثلاً 304 صوبر ومكيف",
                label_visibility="collapsed",
                key="quick_voice_input",
            )
        with qc2:
            if st.button("⚡ نفّذ", key="btn_quick_exec", use_container_width=True):
                execute_quick_voice_command(q_txt)
                st.rerun()

        if st.session_state.get("quick_cmd_feedback"):
            st.markdown(f'<div class="done-banner">{st.session_state.pop("quick_cmd_feedback")}</div>', unsafe_allow_html=True)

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
                f'<div class="done-banner">🎉 {flr_info["name"]} منجز بالكامل ({room_count}/{room_count}) — يعود بيضاء بعد {CLEAN_RESET_DAYS} أيام!</div>',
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

        if 1 <= len(unvisited_flr) <= 4:
            st.button(
                f"🌟 الباقي كله نظيف ({len(unvisited_flr)} غرف) — إنهاء الدور بلمسة",
                key="btn_batch_clean",
                on_click=mark_remaining_floor_clean,
                args=(active_flr,),
                use_container_width=True,
            )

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

    elif cur_tab == "review":
        if not cooking_heaters and not undelivered_pests and not open_reps and not verify_reps and not pending_checks and not resolved_today:
            st.markdown('<div class="done-banner">🏆 ممتاز! لا توجد غرف تحتاج مراجعة الآن</div>', unsafe_allow_html=True)

        if cooking_heaters:
            st.markdown("##### 🍳 بانتظار وضعه في سبت المُسلّم")
            for dh in sorted(cooking_heaters, key=lambda x: str(x.get("room_code", ""))):
                st.markdown(f"<div class='task-card task-due'><b>🍳 {dh['loc']}</b> — كان يطبخ (ينزّله في السبت)</div>", unsafe_allow_html=True)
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
                            log_audit_event("ESCALATE_HEATER", dh["loc"], "تحويل إلى سحب سخان")
                            save_db()
                        st.rerun()

        if verify_reps:
            st.markdown("##### 👍 بانتظار تأكيد الساكن (?verify=1)")
            for vr in sorted(verify_reps, key=lambda x: str(x.get("room_code", ""))):
                emo = MAINT_EMOJI.get(vr["item"], "🛠️")
                st.markdown(f"<div class='task-card task-verify'><b>{emo} {vr['loc']}</b> — {vr['item']} (أفاد المشغّل بالإصلاح)</div>", unsafe_allow_html=True)
                v1, v2 = st.columns(2)
                with v1:
                    if st.button("✅ اعتماد الإغلاق", key=f"ver_ok_{vr['id']}", use_container_width=True):
                        with db["lock"]:
                            vr["status"] = REP_FIXED
                            vr["closed"] = now_str()
                            log_audit_event("SUP_VERIFIED_FIX", vr["loc"], vr["item"])
                            save_db()
                        st.rerun()
                with v2:
                    if st.button("❌ لا زال عطلان", key=f"ver_no_{vr['id']}", use_container_width=True):
                        with db["lock"]:
                            vr["status"] = REP_OPEN
                            vr["repeat"] = vr.get("repeat", 1) + 1
                            vr["ts"] = time.time()
                            log_audit_event("SUP_REOPEN_FIX", vr["loc"], vr["item"])
                            save_db()
                        st.rerun()

        if undelivered_pests or open_reps:
            st.markdown("##### 👷 عند المشغّل (مرتبة حسب الدور لتوفير الحركة)")
            if len(undelivered_pests) >= 2:
                if st.button(f"✅ الكل وصل ({len(undelivered_pests)})", key="deliv_all_pests", use_container_width=True):
                    with db["lock"]:
                        now_ep, now_t = time.time(), now_str()
                        for p in undelivered_pests:
                            p["state"], p["ts"], p["time"] = ST_CHECK, now_ep, now_t
                        log_audit_event("PEST_ALL_DELIVERED", "الكل", f"تسليم {len(undelivered_pests)} مبيد")
                        save_db()
                    st.rerun()

            for p in sorted(undelivered_pests, key=lambda x: str(x.get("room_code", ""))):
                hrs = hours_since(p.get("ts", 0))
                breached = is_sla_breached(p.get("ts", 0))
                is_late_marked = p["state"] == ST_PEST_LATE
                card_c = "task-card task-sla" if (breached or is_late_marked) else "task-card task-worker"
                late_tag = " • ⚠️ لم يُسلّم بعد" if is_late_marked else ""
                sla_line = (
                    f"<br><small style='color:#fda4af;'>🚨 <b>تجاوز 48س ({hrs}س)</b>{late_tag} • 🛡️ محمية</small>"
                    if breached
                    else f"<br><small style='color:#c4b5fd;'>⏳ منذ {hrs}س{late_tag} • 🛡️ محمية</small>"
                )
                st.markdown(f"<div class='{card_c}'><b>🪲 {p['loc']}</b> — دواء حشرات{sla_line}</div>", unsafe_allow_html=True)
                d1, d2 = st.columns(2)
                with d1:
                    if st.button("✅ وصل", key=f"deliv_ok_{p['id']}", use_container_width=True):
                        with db["lock"]:
                            p["state"], p["ts"], p["time"] = ST_CHECK, time.time(), now_str()
                            log_audit_event("PEST_DELIVERED", p["loc"], "وصول المبيد")
                            save_db()
                        st.rerun()
                with d2:
                    if st.button("❌ ما وصل", key=f"deliv_no_{p['id']}", use_container_width=True):
                        with db["lock"]:
                            p["state"] = ST_PEST_LATE
                            log_audit_event("PEST_DELAYED", p["loc"], f"تأخر المبيد ({hrs}س)")
                            save_db()
                        st.rerun()

            for r in sorted(open_reps, key=lambda x: str(x.get("room_code", ""))):
                hrs = hours_since(r.get("ts", 0))
                rep_cnt = r.get("repeat", 1)
                emo = MAINT_EMOJI.get(r["item"], "🛠️")
                breached = is_sla_breached(r.get("ts", 0))
                card_c = "task-card task-sla" if (breached or rep_cnt >= 2) else "task-card task-worker"
                rep_tag = f" • ❗ مرّة {rep_cnt}" if rep_cnt > 1 else ""
                sla_line = (
                    f"<br><small style='color:#fda4af;'>🚨 <b>تجاوز 48س ({hrs}س)</b> • 🛡️ محمية</small>"
                    if breached
                    else f"<br><small style='color:#bae6fd;'>⏳ منذ {hrs}س • 🛡️ محمية</small>"
                )
                st.markdown(f"<div class='{card_c}'><b>{emo} {r['loc']}</b> — {r['item']}{rep_tag}{sla_line}</div>", unsafe_allow_html=True)
                r1, r2 = st.columns(2)
                with r1:
                    if st.button("✅ تصلّح", key=f"chk_ok_rep_{r['id']}", use_container_width=True):
                        with db["lock"]:
                            r["status"] = REP_VERIFY
                            log_audit_event("REPAIR_TO_VERIFY", r["loc"], f"تحويل لتأكيد الساكن: {r['item']}")
                            save_db()
                        st.rerun()
                with r2:
                    if st.button("❌ ما تصلّح", key=f"chk_no_rep_{r['id']}", use_container_width=True):
                        with db["lock"]:
                            r["repeat"] = r.get("repeat", 1) + 1
                            log_audit_event("REPAIR_PENDING", r["loc"], f"تأخر: {r['item']}")
                            save_db()
                        st.rerun()

        if pending_checks:
            st.markdown("##### 🔍 مراجعة المخالفات (مرتبة حسب الدور 🗺️)")
            spatial_sorted = sorted(pending_checks, key=lambda x: (str(x.get("room_code", "999")), -x.get("count", 1)))
            last_flr_shown = None
            for f in spatial_sorted:
                rc = str(f.get("room_code", ""))
                flr_code = rc[0] if len(rc) >= 3 and rc[0] in FLOORS else ""
                if flr_code and flr_code != last_flr_shown:
                    st.markdown(f"<div class='floor-header-pill'>📍 {FLOORS[flr_code]['name']}</div>", unsafe_allow_html=True)
                    last_flr_shown = flr_code

                d_passed, cnt = days_since(f.get("ts", 0)), f.get("count", 1)
                is_due, is_rep = (d_passed >= CHECK_CYCLE_DAYS), (f.get("not_done") or cnt >= 2)
                card_cls = "task-card task-repeat" if is_rep else ("task-card task-due" if is_due else "task-card")
                age_badge = f"🔔 مرّ {d_passed} أيام (راجع الآن)" if is_due else f"⏳ مرّ {d_passed} يوم"
                attempt_badge = f" • ❗ مرّة {cnt}" if cnt > 1 else ""

                st.markdown(
                    f"<div class='{card_cls}'><b>{f['loc']}</b> — {f['detail']}{attempt_badge}<br>"
                    f"<small style='color:#fbbf24;'>{age_badge}</small></div>",
                    unsafe_allow_html=True,
                )

                if is_rep:
                    cur_c = f.get("root_cause", "") or "غير محدد"
                    idx_c = ROOT_CAUSES_ISHIKAWA.index(cur_c) if cur_c in ROOT_CAUSES_ISHIKAWA else 0
                    chosen_c = st.selectbox(
                        "السبب:",
                        ROOT_CAUSES_ISHIKAWA,
                        index=idx_c,
                        key=f"sel_rc_{f['id']}",
                        label_visibility="collapsed",
                    )
                    if chosen_c != cur_c:
                        set_ishikawa_cause(f["id"], chosen_c)
                        st.rerun()

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✅ تم (ضبطت)", key=f"chk_ok_{f['id']}", use_container_width=True):
                        with db["lock"]:
                            f["state"], f["ts"], f["checked_at"], f["not_done"] = ST_DONE, time.time(), now_str(), False
                            log_audit_event("CHECK_RESOLVED", f["loc"], f["detail"])
                            save_db()
                        st.rerun()
                with c2:
                    if st.button("❌ ما تم", key=f"chk_no_{f['id']}", use_container_width=True):
                        with db["lock"]:
                            hk = f"{f['loc']}_{f['cat']}"
                            db["history"][hk] = db["history"].get(hk, 1) + 1
                            f["count"], f["not_done"], f["ts"], f["checked_at"] = db["history"][hk], True, time.time(), now_str()
                            log_audit_event("CHECK_REPEAT", f["loc"], f"لم يتم — مرّة {f['count']}")
                            save_db()
                        st.rerun()

        if resolved_today:
            st.markdown("---")
            st.markdown(f"##### ✅ تم الإنجاز والمراجعة ({len(resolved_today)})")
            for res in reversed(resolved_today):
                st.markdown(f"<div class='task-card task-resolved'>✅ <b>{res['loc']}</b> — {res['detail']} ({res['state']})</div>", unsafe_allow_html=True)

    elif cur_tab == "whatsapp":
        sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"

        pred = kpi_data.get("predictive_alert")
        if pred:
            st.markdown(
                f"""
                <div class="pred-box">
                    <b>🔮 تنبيه الصيانة الوقائية (باريتو 80/20):</b><br>
                    • <b>البؤرة:</b> {pred['title']}<br>
                    • <b>التوصية:</b> {pred['action']}<br>
                    • <b>الجدوى:</b> <span style="color:#6ee7b7;">{pred['math']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(f'<a href="{wa_app_url(pred["wa_script"])}" class="wa-btn-pred">🔧 أرسل خطة المسح الوقائي للمهندس 📲</a>', unsafe_allow_html=True)

        golden_line = f"<br>🏆 <b>الدور الذهبي:</b> {kpi_data['golden_floor']}" if kpi_data["golden_floor"] else ""
        hotspot_line = f"<br>🎯 <b>بؤرة التركيز:</b> {kpi_data['hotspot_floor']}" if kpi_data["hotspot_floor"] else ""
        sla_line = f"<br>🚨 <b>تجاوز +48س:</b> {kpi_data['sla_breaches']} بلاغ" if kpi_data["sla_breaches"] > 0 else ""

        st.markdown(
            f"""
            <div class="kaizen-box">
                <b>📊 مؤشرات الجولة (KPIs):</b><br>
                • التغطية: <b>{kpi_data['checked_count']}/{TOTAL_ROOMS}</b> ({kpi_data['coverage_pct']}%) | الالتزام: <b>{kpi_data['compliance_pct']}%</b>
                {golden_line}{hotspot_line}{sla_line}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if worker_basket_count > 0:
            op_msg = build_operator_whatsapp(undelivered_pests, open_reps)
            st.markdown(f'<a href="{wa_app_url(op_msg)}" class="wa-btn-worker">👷 1. أرسل طلبات المشغّل ({worker_basket_count}) 📲</a>', unsafe_allow_html=True)

        sup_msg = build_supervisor_whatsapp(db["followups"], open_reps, fixed_reps, sup_label, kpi_data)
        st.markdown(f'<a href="{wa_app_url(sup_msg)}" class="wa-btn">📋 2. أرسل التقرير للإدارة 📲</a>', unsafe_allow_html=True)

        with st.expander("🔗 روابط البوابات الذاتية للسكان (QR / NFC)"):
            st.caption("ملصق سبت المُسلّم الذاتي للسخانات:")
            st.code("?basket=1", language="text")
            st.caption("ملصق تأكيد الساكن لإغلاق الصيانة:")
            st.code("?verify=1", language="text")

        with st.expander("💾 النسخ الاحتياطي وسجل التدقيق (Audit Log)"):
            if get_cloud_config()["mode"] == "supabase":
                st.success("☁️ المزامنة الحية الدائمة مع Supabase مفعّلة.")
            else:
                st.info("💾 وضع الحفظ المحلي الذري مفعّل.")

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
                "⬇️ تحميل نسخة احتياطية (JSON)",
                data=backup_json,
                file_name=f"sakan_u3_{datetime.now(KSA_TZ).strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                use_container_width=True,
            )

        if st.button("🌅 يوم جديد (احفظ الغرف اللي تحتاج مراجعة)", use_container_width=True):
            with db["lock"]:
                db["repairs"] = [r for r in db["repairs"] if r.get("status") != REP_FIXED]
                db["followups"] = [f for f in db["followups"] if f["state"] in KEEP_NEXT_DAY_STATES]
                log_audit_event("NEW_DAY_RESET", "النظام", "بدء يوم جديد")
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

        st.markdown("---")
        st.caption("🧭 التنقل السريع بين أنظمة المنظومة:")
        sw1, sw2 = st.columns(2)
        with sw1:
            st.button("🧴 تطبيق مَقسوم", key="sw_to_maq", on_click=switch_platform, args=("maqsoom",), use_container_width=True)
        with sw2:
            st.button("🌐 المختبر والخرائط", key="sw_to_lab", on_click=switch_platform, args=("lab",), use_container_width=True)


# ==============================================================================
# ==============================================================================
# النظام الثاني: «مَقسوم» — التجميع الجماعي للعطور وعزل الإدارة برمز 9900
# ==============================================================================
# ==============================================================================
elif PLATFORM_MODE == "maqsoom":
    DATA_FILE_MAQ = "maqsoom_pro.json"
    CLOUD_DOC_MAQ = "maqsoom_main"
    ADMIN_PIN = "9900"
    RESERVE_TIMEOUT_SEC = 15 * 60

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
        height: 48px !important; border-radius: 14px !important; font-weight: 900 !important;
        background: #10b981 !important; color: #022c22 !important; border: none !important;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )

    DEFAULT_BASKET = {
        "id": "BASKET_2PLUS2",
        "title": "باقة العطور الفاخرة (عرض 2+2)",
        "capacity": 4,
        "bundle_cost": 132.0,
        "seat_price": 33.0,
        "retail_price": 66.0,
        "closed": False,
        "seats": [],
    }

    def load_maqsoom_db() -> dict:
        local_data = None
        if os.path.exists(DATA_FILE_MAQ):
            try:
                with open(DATA_FILE_MAQ, "r", encoding="utf-8") as f:
                    local_data = json.load(f)
            except Exception:
                pass
        remote_data = cloud_load_doc(CLOUD_DOC_MAQ)
        if remote_data and local_data:
            chosen = remote_data if remote_data.get("updated_at", 0) >= local_data.get("updated_at", 0) else local_data
        else:
            chosen = remote_data or local_data or {}
        return {"basket": chosen.get("basket", DEFAULT_BASKET)}

    @st.cache_resource
    def get_maqsoom_db():
        data = load_maqsoom_db()
        return {"lock": threading.RLock(), "basket": data["basket"]}

    mdb = get_maqsoom_db()

    def save_maqsoom():
        payload = {"updated_at": time.time(), "basket": mdb["basket"]}
        try:
            tmp = f"{DATA_FILE_MAQ}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            os.replace(tmp, DATA_FILE_MAQ)
        except Exception:
            pass
        if get_cloud_config()["mode"] == "supabase":
            threading.Thread(target=_push_cloud_doc_worker, args=(CLOUD_DOC_MAQ, payload), daemon=True).start()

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
                        st.success("🎉 تم حجز مقعدك! لديك 15 دقيقة لإتمام التحويل.")
                        st.rerun()

    st.markdown("---")
    with st.expander("🔐 الإدارة (خاص بالمشرف)"):
        if not st.session_state["admin_unlocked"]:
            pin_in = st.text_input("الرمز السري:", type="password", max_chars=6)
            if st.button("🔓 دخول الإدارة", use_container_width=True):
                if hmac.compare_digest(str(pin_in).strip(), ADMIN_PIN):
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

    nav1, nav2 = st.columns(2)
    with nav1:
        st.button("🏢 سكن جامعة 3", key="maq_to_sakan", on_click=switch_platform, args=("sakan",), use_container_width=True)
    with nav2:
        st.button("🌐 المختبر 2026", key="maq_to_lab", on_click=switch_platform, args=("lab",), use_container_width=True)


# ==============================================================================
# ==============================================================================
# النظام الثالث: «المختبر التجريبي الشامل 2026» (الخرائط الذهنية + المحاكي الحي)
# ==============================================================================
# ==============================================================================
elif PLATFORM_MODE == "lab":
    st.markdown(
        """
    <style>
    header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
    html, body, .stApp {
        direction: rtl; text-align: right;
        background-color: #080c14 !important; color: #f8fafc !important;
        font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
    }
    .block-container { max-width: 1220px !important; padding: 0.9rem 1.2rem 3rem 1.2rem !important; }
    .hero-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #064e3b 100%);
        border: 2px solid #10b981; border-radius: 20px; padding: 18px 24px; margin-bottom: 14px;
    }
    .hero-title { font-size: 1.52em; font-weight: 900; color: #ffffff; margin-bottom: 4px; }
    .hero-sub { font-size: 0.95em; color: #cbd5e1; line-height: 1.6; }
    .kpi-box {
        background: #111827; border: 1.5px solid rgba(255,255,255,0.12);
        border-radius: 14px; padding: 11px 12px; text-align: center;
    }
    .kpi-lbl { font-size: 0.8em; color: #94a3b8; font-weight: 700; }
    .kpi-val { font-size: 1.26em; font-weight: 900; margin-top: 4px; }
    .panel-gold {
        background: linear-gradient(135deg, #172036 0%, #0f172a 100%);
        border: 2px solid #f59e0b; border-radius: 16px; padding: 15px 18px; line-height: 1.75;
    }
    .panel-green {
        background: #0b1324; border: 1.5px solid #10b981;
        border-radius: 14px; padding: 14px 16px; line-height: 1.7;
    }
    .audit-del { background: rgba(244, 63, 94, 0.10); border: 1.5px solid rgba(253, 164, 175, 0.45); border-radius: 14px; padding: 13px; height: 100%; }
    .audit-keep { background: rgba(56, 189, 248, 0.10); border: 1.5px solid rgba(56, 189, 248, 0.45); border-radius: 14px; padding: 13px; height: 100%; }
    .audit-new { background: rgba(16, 185, 129, 0.12); border: 1.5px solid rgba(52, 211, 153, 0.55); border-radius: 14px; padding: 13px; height: 100%; }
    div.stButton > button {
        border-radius: 14px !important; min-height: 52px !important; font-weight: 800 !important;
        font-size: 0.91em !important; border: 1.5px solid rgba(56, 189, 248, 0.35) !important;
        background: #161f30 !important; color: #f8fafc !important;
    }
    div.stButton > button:hover { border-color: #10b981 !important; background: #1e293b !important; }
    </style>
    """,
        unsafe_allow_html=True,
    )

    INTERLOCK_SCENARIOS = {
        "spatial_route": {
            "btn": "🗺️ 1. الترتيب المكاني للمراجعة (توفير المصعد)",
            "project": "سكن جامعة 3 — ترقية 2026 للمسار الميداني",
            "title": "فرز المراجعات حسب الدور (M2 ➔ د4) بدل القفز العشوائي",
            "kpis": {
                "time": "توفير 50% من حركة المصعد والدرج",
                "finance": "رفع طاقة الإشراف بدون توظيف إضافي",
                "risk": "عدم نسيان أي غرفة في الدور الواحد",
                "code": "فرز حتمي (floor_code, room_code)",
            },
            "nodes": {
                "risk": ("🛡️ إدارة المخاطر", "إنهاء كل ملاحظات الدور قبل مغادرته يمنع سقوط أي مخالفة سهواً."),
                "finance": ("💰 الكفاءة الاقتصادية", "اختصار زمن المراجعة اليومية من 45 دقيقة إلى 20 دقيقة."),
                "code": ("⚙️ الكود المحدّث", "استبدال الفرز بالتكرار فقط بالفرز المكاني المركّب مع فواصل بصرية لكل دور."),
                "psych": ("🧠 علم النفس (Flow State)", "الحركة الخطية المنظمة داخل الدور الواحد تحافظ على تركيز الدماغ وتمنع التشتت."),
                "quality": ("📊 منهجية Lean", "القضاء على هدر الحركة غير الضرورية (Motion Waste) أحد أركان Lean السبعة."),
                "legal": ("⚖️ الحوكمة والتوثيق", "توثيق إغلاق كل دور بالكامل في سجل Audit Log."),
            },
            "advisor": "النظام يجمع كل مهام الدور الواحد تحت ترويسة واحدة، فتُنهي الدور الثاني بالكامل قبل الصعود للدور الثالث.",
            "script": "«يا شباب، مراجعتنا اليوم تبدأ بالدور الأول ثم الثاني بالترتيب، ننهي كل دور بالكامل في 5 دقائق».",
        },
        "voice_cmd": {
            "btn": "🎙️ 2. الإدخال السريع بالصوت/النص (304 صوبر ومكيف)",
            "project": "سكن جامعة 3 — واجهة Zero-Tap 2026",
            "title": "تنفيذ أمرين معاً بجملة صوتية واحدة: '304 صوبر ومكيف'",
            "kpis": {
                "time": "تسجيل حالتين في 3 ثوانٍ",
                "finance": "دقة تحديد القطعة (صوبر) من أول لحظة",
                "risk": "تفعيل درع العدالة 🛡️ تلقائياً",
                "code": "محرك Regex ذكي + قفل تزامن",
            },
            "nodes": {
                "risk": ("🛡️ إدارة المخاطر", "سرعة التوثيق تمنع تأجيل تسجيل الأعطال أثناء المشي في الممرات."),
                "finance": ("💰 اقتصاديات الصيانة", "تحديد كلمة 'صوبر' يوجّه السباك لإحضار العوامة مباشرة دون زيارة استكشافية."),
                "code": ("⚙️ الكود المحدّث", "دالة execute_quick_voice_command تحلل الأرقام العربية/الإنجليزية وتنفذ المهام دفعة واحدة."),
                "psych": ("🧠 قانون فيتس والنظام الأول", "الاعتماد على ميكروفون لوحة مفاتيح الآيباد يلغي البحث عن الأزرار أثناء الحركة."),
                "quality": ("📊 دمج العمليات (BPR)", "دمج اختيار الدور + اختيار الغرفة + تسجيل الصيانة + تفعيل الدرع في أمر واحد."),
                "legal": ("⚖️ دقة السجل", "تسجيل البلاغ في لحظة المشاهدة الفورية يرفع موثوقية البيانات."),
            },
            "advisor": "بمجرد نطق أو كتابة '304 صوبر ومكيف'، ينتقل النظام لغرفة 304، يسجل بلاغ السباكة والتكييف، ويفعّل درع العدالة.",
            "script": "إملاء مباشر في خانة الأمر السريع: «304 صوبر ومكيف» ➔ ينفذ فوراً ويجهز رسالة الأوردو للعامل.",
        },
        "resident_verify": {
            "btn": "👍 3. إغلاق الحلقة عبر الساكن (?verify=1)",
            "project": "سكن جامعة 3 — إدارة الجودة الشاملة TQM",
            "title": "تحويل البلاغ إلى 'بانتظار تأكيد الساكن 👍' بدل الإغلاق الشكلي",
            "kpis": {
                "time": "إلغاء الحاجة لإعادة فحص المشرف",
                "finance": "عدم صرف مستحقات إصلاح شكلي غير مكتمل",
                "risk": "منع تكرار الأعطال بعد يومين",
                "code": "بوابة مستقلة ?verify=1 + إعادة فتح آلية",
            },
            "nodes": {
                "risk": ("🛡️ إدارة المخاطر", "كشف الإصلاحات الترقيعية فوراً قبل أن يتفاقم العطل أو يتلف الجهاز."),
                "finance": ("💰 حوكمة المقاولين", "ربط الإغلاق النهائي برضا المستفيد الفعلي يضمن جودة العمل مقابل المال."),
                "code": ("⚙️ الكود المحدّث", "حالة REP_VERIFY تربط رد الفني بتأكيد الساكن، وإذا رفض الساكن يُعاد فتح البلاغ تلقائياً."),
                "psych": ("🧠 صوت العميل (Voice of Customer)", "إشراك الساكن في تقييم الإصلاح يرفع شعوره بالاهتمام والعدالة."),
                "quality": ("📊 إغلاق حلقة الجودة (TQM)", "المعيار الحديث للجودة لا يكتفي بقول الفني 'تم'، بل يتحقق من النتيجة عند المستفيد."),
                "legal": ("⚖️ إثبات الإنجاز", "تأكيد الساكن الرقمي حجة قاطعة تثبت أن الخدمة قُدمت بالكامل."),
            },
            "advisor": "عندما يرد العامل '✅ تصلّح'، ينتقل البلاغ لقائمة التأكيد؛ يمسح الساكن ملصق ?verify=1 ويؤكد جودة التبريد أو السباكة.",
            "script": "«يا راعي غرفة 304، الفني أفاد بإصلاح المكيف، امسح الملصق وأكّد لنا إذا التبريد ممتاز 👍».",
        },
        "predictive_plumb": {
            "btn": "🔮 4. التنبؤ الوقائي (بؤرة صوبر السباكة)",
            "project": "سكن جامعة 3 — الصيانة الاستباقية 2026",
            "title": "اكتشاف تكتل 💧 في الدور الثاني واقتراح مسح وقائي شامل",
            "kpis": {
                "time": "إغلاق الدور كاملاً في 15 دقيقة",
                "finance": "80 ريال وقائي vs 1,600 ريال تلف",
                "risk": "منع تسرب المياه للأسقف والكهرباء",
                "code": "محرك Counter يراقب البؤر تلقائياً",
            },
            "nodes": {
                "risk": ("🛡️ الوقاية قبل الكارثة", "إيقاف التسربات الصغيرة يمنع تلف الجبس وانزلاق السكان وتماس الإضاءة."),
                "finance": ("💰 عائد الوقاية (ROI > 1900%)", "استبدال 4 عوامات صوبر بـ 80 ريالاً يوفر 1,520 ريالاً من تكاليف التلف وفواتير المياه."),
                "code": ("⚙️ الكود المحدّث", "دالة compute_insights_and_predictions تولّد بطاقة تحذير ورسالة واتساب جاهزة للمهندس."),
                "psych": ("🧠 مخاطبة الفني بلغته", "تحديد القطعة (صوبر سيفون) وعدد القطع المطلوبة يريح الفني ويسرّع استجابته."),
                "quality": ("📊 قاعدة باريتو (80/20)", "توجيه الجهد الوقائي نحو الـ 20% من الأدوار التي تسبب 80% من البلاغات."),
                "legal": ("⚖️ حماية الأصول", "تقليل مطالبات الصيانة الجسيمة وإطالة العمر الافتراضي للمبنى."),
            },
            "advisor": "بمجرد تسجيل بلاغين سباكة 💧 في دور واحد، يقترح النظام عقد اجتماع 10 دقائق مع السباك لمسح صوبر الدور كاملاً.",
            "script": "«يا مهندس السباكة 💧، عندنا بؤرة تهريب في الدور الثاني؛ جهّز 6 عوامات صوبر نمسح الدور كامل اليوم».",
        },
        "maqsoom_isolation": {
            "btn": "🔐 5. عزل جمهور «مَقسوم» عن الإدارة برمز 9900",
            "project": "مَقسوم — الأمان التجاري وحارس السيولة",
            "title": "العميل يرى الحجز والعداد فقط، والإدارة محمية بـ hmac 9900",
            "kpis": {
                "time": "حجز العميل في 4 ثوانٍ",
                "finance": "132 ريال كاش محقق قبل الشراء",
                "risk": "صفر عبث إداري أو عجز نقدي",
                "code": "تشفير hmac.compare_digest + RLock",
            },
            "nodes": {
                "risk": ("🛡️ إدارة المخاطر المالية والأمنية", "حجب أزرار تأكيد الدفع والتصفير عن الجمهور، ومنع الشراء بالإيراد المعلّق."),
                "finance": ("💰 اقتصاديات الوحدة (2+2)", "33 ريالاً للمقعد بدل 66 ريالاً (وفر 50%)، مع تطابق تام بين الكاش المحقق وتكلفة الباقة."),
                "code": ("⚙️ الكود المحدّث", "واجهة نظيفة للعميل + بوابة إدارة مشفرة برمز 9900 + إسقاط آلي للمقاعد بعد 15 دقيقة."),
                "psych": ("🧠 Zero-Friction + Goal Gradient", "تبسيط شاشة العميل يرفع معدل إتمام الحجز، وشريط 3/4 يحفزه لنشر الرابط."),
                "quality": ("📊 الوضوح العملي", "فصل مسار العميل عن مسار التاجر يمنع الأخطاء والارتباك."),
                "legal": ("⚖️ حماية البيانات", "عدم كشف أرقام الجوالات الكاملة أو لوحة الحسابات للزوار."),
            },
            "advisor": "العميل يرى شريط التقدم (3/4) والعداد (15 دقيقة) فقط؛ وعند اكتمال التحويل تدخل أنت برمز 9900 لتأكيد الكاش وطلب الباقة.",
            "script": "«باقي مقعد واحد وتُغلق سلة (2+2) بـ 33 ريالاً فقط للمقعد (توفير 50%) — احجز قبل انتهاء العداد!».",
        },
        "bloat_cleanup": {
            "btn": "✂️ 6. تطهير الكود من الحشو (تحيز التكلفة الغارقة)",
            "project": "هندسة البرمجيات الرشيقة 2026",
            "title": "حذف الميزات الثقيلة والبطاقات النظرية لرفع السرعة 3 أضعاف",
            "kpis": {
                "time": "استجابة لحظية على الجوال والآيباد",
                "finance": "صفر تكاليف خوادم أو تخزين صور",
                "risk": "تقليل أخطاء الواجهة والضغط الخاطئ",
                "code": "تخفيض حجم الكود التشغيلي 35%",
            },
            "nodes": {
                "risk": ("🛡️ تقليل سطح الأخطاء", "كل سطر كود غير مستخدم هو مصدر محتمل للأعطال؛ حذفه يرفع استقرار التطبيق."),
                "finance": ("💰 صفر هدر (Lean Muda)", "إبقاء الصور والوجبات اللحظية في الواتساب يوفر مساحة السيرفر ويبقي النظام مجانياً."),
                "code": ("⚙️ الكود المحدّث", "إزالة الشروحات الأكاديمية من شاشة الميدان واستبدال 4 أزرار إيشيكاوا بقائمة منسدلة خفيفة."),
                "psych": ("🧠 قانون هيك والتحرر النفسي", "تخليص الشاشة من الضجيج البصري يريح العين ويسرّع قرار الإبهام."),
                "quality": ("📊 Dogfooding (التجربة الميدانية)", "تطوير التطبيق بناءً على احتكاك الواقع الفعلي لا الافتراضات النظرية."),
                "legal": ("⚖️ التركيز على الجوهر", "حفظ البيانات الجوهرية (المخالفات، الصيانة، والتدقيق) بأعلى كفاءة."),
            },
            "advisor": "القاعدة المعتمدة: شاشة الميدان للسرعة والرقم فقط، ومختبر المحاكاة للتعلم والتحليل العميق.",
            "script": "«ما لا يسرّع خطوتك في الممر أو يحمي كاشك في التجارة، حذفه هو الترقية الحقيقية».",
        },
    }

    def render_master_mindmap():
        mm_html = """
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
        <meta charset="UTF-8">
        <style>
            body {
                margin: 0; padding: 8px; background: #080c14; color: #f8fafc;
                font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
                direction: rtl;
            }
            .wrap {
                background: radial-gradient(circle at 50% 25%, #16223b 0%, #090d16 80%);
                border: 1.5px solid rgba(16, 185, 129, 0.45);
                border-radius: 22px; padding: 16px;
            }
            .core {
                background: linear-gradient(135deg, #059669 0%, #1d4ed8 100%);
                border: 2.5px solid #6ee7b7; border-radius: 18px;
                padding: 14px 20px; text-align: center; max-width: 860px; margin: 0 auto 14px auto;
                box-shadow: 0 0 25px rgba(16, 185, 129, 0.3);
            }
            .core h3 { margin: 0 0 6px 0; font-size: 1.15em; color: #ffffff; }
            .eq {
                display: inline-block; background: rgba(8, 12, 20, 0.85);
                border: 1px solid #fbbf24; color: #fde047; padding: 5px 14px;
                border-radius: 99px; font-size: 0.86em; font-weight: 800;
            }
            .grid {
                display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 12px;
            }
            .card {
                background: #111827; border-radius: 14px; padding: 13px;
                border: 1px solid rgba(255,255,255,0.12);
            }
            .card h4 { margin: 0 0 8px 0; font-size: 0.98em; }
            .card ul { margin: 0; padding-right: 18px; font-size: 0.83em; color: #cbd5e1; line-height: 1.65; }
        </style>
        </head>
        <body>
            <div class="wrap">
                <div class="core">
                    <h3>🧬 الخريطة الذهنية المتشابكة للمنظومة المنقّاة 2026</h3>
                    <div class="eq">المعادلة الحاكمة = نواة معيارية O(N) + إيموجي/صوت + حواجز مخاطر (SLA &amp; Shield) + عزل مالي 9900</div>
                </div>
                <div class="grid">
                    <div class="card" style="border-top: 4px solid #10b981;">
                        <h4 style="color:#34d399;">1️⃣ السرعة الميدانية (سكن جامعة 3)</h4>
                        <ul>
                            <li><b>الشبكة المتبخرة (تشك تشك):</b> إخفاء المنجز + قفز لأقرب غرفة بيضاء.</li>
                            <li><b>الإملاء الصوتي/النصي:</b> '304 صوبر ومكيف' ينفذ حالتين في 3 ثوانٍ.</li>
                            <li><b>الفرز المكاني للمراجعة:</b> ترتيب المهام حسب الدور (M2 ➔ د4) لتوفير المصعد.</li>
                            <li><b>إغلاق الحلقة (?verify=1):</b> الساكن يؤكد جودة الإصلاح بنفسه.</li>
                        </ul>
                    </div>
                    <div class="card" style="border-top: 4px solid #f59e0b;">
                        <h4 style="color:#fbbf24;">2️⃣ إدارة المخاطر والتنبؤ الوقائي</h4>
                        <ul>
                            <li><b>درع العدالة (🛡️):</b> منع مخالفة أي غرفة تنتظر صيانة أو مبيداً.</li>
                            <li><b>تصعيد SLA 48 ساعة:</b> كشف تأخر المقاول بالأرقام وربطه بالمستخلص.</li>
                            <li><b>التنبؤ الوقائي (باريتو):</b> مسح صوبر السباكة بـ 80 ريالاً يمنع تلف 1,600 ريال.</li>
                            <li><b>سجل التدقيق (Audit Log):</b> توثيق زمني غير قابل للتلاعب يحمي المسؤولية.</li>
                        </ul>
                    </div>
                    <div class="card" style="border-top: 4px solid #38bdf8;">
                        <h4 style="color:#7dd3fc;">3️⃣ الأمان التجاري والسيولة (مَقسوم)</h4>
                        <ul>
                            <li><b>عزل الواجهات:</b> شاشة حجز نظيفة للجمهور، ولوحة إدارة مشفرة بـ 9900.</li>
                            <li><b>حارس السيولة:</b> ممنوع الشراء بالإيراد المعلّق قبل اكتمال 132 ريالاً كاش.</li>
                            <li><b>مخصص المخاطر:</b> إدراج R_reserve في معادلة نقطة التعادل لحماية رأس المال.</li>
                            <li><b>الندرة واكتمال الهدف:</b> توفير 50% + شريط 3/4 + مؤقت 15 دقيقة.</li>
                        </ul>
                    </div>
                    <div class="card" style="border-top: 4px solid #c084fc;">
                        <h4 style="color:#d8b4fe;">4️⃣ التطهير من الحشو والقيادة التحويلية</h4>
                        <ul>
                            <li><b>التحرر من التكلفة الغارقة:</b> حذف رفع الصور والوجبات والشروحات النظرية.</li>
                            <li><b>المترجم الوسيط:</b> إيموجي وأوردو للعامل، ومؤشرات KPIs مضغوطة للإدارة.</li>
                            <li><b>التعزيز الإيجابي:</b> سبت المُسلّم (?basket=1) والدور الذهبي 🏆 لحفظ الكرامة.</li>
                            <li><b>قابلية التوسع (مكّوك):</b> نفس النواة تصلح للسكن، التجارة، والمصانع.</li>
                        </ul>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        components.html(mm_html, height=430, scrolling=True)

    def render_interlock_circle(scn: dict):
        n = scn["nodes"]
        title = html.escape(scn["title"])
        proj = html.escape(scn["project"])
        specs = [
            ("risk", "#f59e0b"),
            ("finance", "#10b981"),
            ("code", "#38bdf8"),
            ("psych", "#c084fc"),
            ("quality", "#34d399"),
            ("legal", "#fb7185"),
        ]
        cards_html = ""
        for k, col in specs:
            t, b = html.escape(n[k][0]), html.escape(n[k][1])
            cards_html += f"""
            <div class="node" style="border-top: 4px solid {col};">
                <div class="ntitle" style="color:{col};">{t}</div>
                <div class="nbody">{b}</div>
            </div>
            """

        raw_html = """
        <!DOCTYPE html>
        <html lang="ar" dir="rtl">
        <head>
        <meta charset="UTF-8">
        <style>
            body {
                margin: 0; padding: 6px; background: #080c14; color: #f8fafc;
                font-family: -apple-system, BlinkMacSystemFont, "Cairo", "Segoe UI", sans-serif;
                direction: rtl;
            }
            .stage {
                background: radial-gradient(circle at 50% 45%, #162038 0%, #080c14 78%);
                border: 1.5px solid rgba(16, 185, 129, 0.35);
                border-radius: 22px; padding: 14px;
            }
            svg.net { width: 100%; height: 220px; display: block; }
            @keyframes pulseLine { to { stroke-dashoffset: -40; } }
            @keyframes coreBeat {
                0%, 100% { filter: drop-shadow(0 0 10px rgba(16, 185, 129, 0.45)); }
                50% { filter: drop-shadow(0 0 24px rgba(56, 189, 248, 0.85)); }
            }
            .edge { stroke-dasharray: 8 5; animation: pulseLine 1.1s linear infinite; }
            .core { animation: coreBeat 2.2s ease-in-out infinite; }
            .grid6 {
                display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
                gap: 10px; margin-top: 8px;
            }
            .node {
                background: #111827; border: 1px solid rgba(255,255,255,0.12);
                border-radius: 14px; padding: 12px 14px;
            }
            .ntitle { font-size: 0.96em; font-weight: 900; margin-bottom: 5px; }
            .nbody { font-size: 0.84em; color: #cbd5e1; line-height: 1.6; }
        </style>
        </head>
        <body>
            <div class="stage">
                <svg class="net" viewBox="0 0 1000 220" preserveAspectRatio="xMidYMid meet">
                    <ellipse cx="500" cy="108" rx="430" ry="86" fill="none" stroke="rgba(16,185,129,0.22)" stroke-width="2" />
                    <ellipse cx="500" cy="108" rx="430" ry="86" fill="none" stroke="#10b981" stroke-width="2.5" class="edge" opacity="0.7" />

                    <line x1="500" y1="108" x2="90" y2="192" stroke="#f59e0b" stroke-width="2.5" class="edge" />
                    <line x1="500" y1="108" x2="255" y2="192" stroke="#10b981" stroke-width="2.5" class="edge" />
                    <line x1="500" y1="108" x2="420" y2="192" stroke="#38bdf8" stroke-width="2.5" class="edge" />
                    <line x1="500" y1="108" x2="580" y2="192" stroke="#c084fc" stroke-width="2.5" class="edge" />
                    <line x1="500" y1="108" x2="745" y2="192" stroke="#34d399" stroke-width="2.5" class="edge" />
                    <line x1="500" y1="108" x2="910" y2="192" stroke="#fb7185" stroke-width="2.5" class="edge" />

                    <circle cx="90" cy="192" r="8" fill="#f59e0b" />
                    <circle cx="255" cy="192" r="8" fill="#10b981" />
                    <circle cx="420" cy="192" r="8" fill="#38bdf8" />
                    <circle cx="580" cy="192" r="8" fill="#c084fc" />
                    <circle cx="745" cy="192" r="8" fill="#34d399" />
                    <circle cx="910" cy="192" r="8" fill="#fb7185" />

                    <g class="core">
                        <rect x="190" y="18" width="620" height="90" rx="45" fill="#0f172a" stroke="#10b981" stroke-width="3" />
                        <text x="500" y="51" text-anchor="middle" fill="#6ee7b7" font-size="14.5" font-weight="800">__PROJ__</text>
                        <text x="500" y="82" text-anchor="middle" fill="#ffffff" font-size="17" font-weight="900">__TITLE__</text>
                    </g>
                </svg>
                <div class="grid6">__CARDS__</div>
            </div>
        </body>
        </html>
        """
        raw_html = raw_html.replace("__PROJ__", proj).replace("__TITLE__", title).replace("__CARDS__", cards_html)
        components.html(raw_html, height=550, scrolling=True)

    if "lab_scn" not in st.session_state:
        st.session_state["lab_scn"] = "spatial_route"

    top1, top2 = st.columns(2)
    with top1:
        st.button("🏢 العودة لتطبيق سكن جامعة 3", key="lab_back_sakan", on_click=switch_platform, args=("sakan",), use_container_width=True)
    with top2:
        st.button("🧴 الانتقال لتطبيق مَقسوم", key="lab_to_maq", on_click=switch_platform, args=("maqsoom",), use_container_width=True)

    st.markdown(
        """
        <div class="hero-box">
            <div class="hero-title">🌐 المختبر التجريبي الشامل 2026: الخرائط الذهنية، الترابط السداسي، ومحاكي القرارات</div>
            <div class="hero-sub">
                تطبيق تفاعلي يجمع <b>«سكن جامعة 3»</b> و<b>«مَقسوم»</b> و<b>«قروب 99»</b> ونموذج <b>«مكّوك»</b> بعد تطهير الكود من الحشو ودمج الترقيات الخمس
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    t_map, t_sim, t_audit, t_calc = st.tabs(
        [
            "🗺️ 1. الخريطة الذهنية وتشابك المنظومة",
            "🎛️ 2. محاكي التفاعل السداسي (اضغط وشاهد الأثر)",
            "⚖️ 3. سجل التطهير (وش حذفنا وليش وش ضفنا)",
            "🧮 4. مختبر الحسابات والمخاطر (What-If)",
        ]
    )

    with t_map:
        st.markdown("### 🧬 خريطة الترابط والتشابك بين المشاريع والعلوم")
        render_master_mindmap()

    with t_sim:
        st.markdown("#### 👇 اضغط على أي ترقية أو حدث لتشاهد تفاعل الدائرة السداسية وتوصية النظام:")
        keys = list(INTERLOCK_SCENARIOS.keys())
        r1 = st.columns(3)
        r2 = st.columns(3)
        slots = [r1[0], r1[1], r1[2], r2[0], r2[1], r2[2]]
        for i, k in enumerate(keys):
            with slots[i]:
                if st.button(INTERLOCK_SCENARIOS[k]["btn"], key=f"lbtn_{k}", use_container_width=True):
                    st.session_state["lab_scn"] = k

        cur = INTERLOCK_SCENARIOS[st.session_state["lab_scn"]]
        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>⏱️ أثر الوقت</div><div class='kpi-val' style='color:#38bdf8;'>{cur['kpis']['time']}</div></div>", unsafe_allow_html=True)
        k2.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>💰 الأثر المالي</div><div class='kpi-val' style='color:#10b981;'>{cur['kpis']['finance']}</div></div>", unsafe_allow_html=True)
        k3.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>🛡️ المخاطر والجودة</div><div class='kpi-val' style='color:#f59e0b;'>{cur['kpis']['risk']}</div></div>", unsafe_allow_html=True)
        k4.markdown(f"<div class='kpi-box'><div class='kpi-lbl'>⚙️ الهندسة البرمجية</div><div class='kpi-val' style='color:#c084fc;'>{cur['kpis']['code']}</div></div>", unsafe_allow_html=True)

        st.markdown("")
        render_interlock_circle(cur)

        c_a, c_b = st.columns([1.2, 1])
        with c_a:
            st.markdown(f"<div class='panel-gold'><b>🤖 قراءة محرك القرارات الخلفي:</b><br>{cur['advisor']}</div>", unsafe_allow_html=True)
        with c_b:
            st.markdown(f"<div class='panel-green'><b>🗣️ الصياغة التنفيذية المختصرة:</b><br>{cur['script']}</div>", unsafe_allow_html=True)

    with t_audit:
        st.markdown("### ⚖️ المراجعة الهندسية: ما الذي حذفناه؟ وما الذي أبقيناه؟ وما الذي أضفناه؟")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                """
                <div class="audit-del">
                    <h4 style="color:#fda4af;">✂️ ما حُذف (الحشو والتكرار)</h4>
                    • <b>البطاقات النظرية في شاشة التشغيل:</b> نقلنا شروحات FMEA وISO لمختبر التعلم لتخفيف العبء عن الإبهام في الممر.<br><br>
                    • <b>أزرار إيشيكاوا الأربعة تحت كل بطاقة:</b> استُبدلت بقائمة منسدلة واحدة تظهر عند التكرار فقط.<br><br>
                    • <b>الوجبات ورفع الصور داخل الموقع:</b> تُركت للواتساب لأنه يوثقها لحظياً مجاناً.
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                """
                <div class="audit-keep">
                    <h4 style="color:#7dd3fc;">💎 ما أُبقي (الركائز الذهبية)</h4>
                    • <b>الشبكة المتبخرة (تشك تشك):</b> إخفاء النظيفة والقفز لأقرب غرفة غير مفحوصة.<br><br>
                    • <b>سبت المُسلّم (?basket=1):</b> حفظ كرامة الطالب وتحويل السخانات لتعاون طوعي.<br><br>
                    • <b>درع العدالة (🛡️) + SLA 48h:</b> حماية المتعطل وتوثيق تأخر المقاول.<br><br>
                    • <b>الكتابة الذرية (os.replace) + تراجع 30:</b> أمان بيانات 100%.
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                """
                <div class="audit-new">
                    <h4 style="color:#6ee7b7;">🚀 ما أُضيف (قفزة 2026)</h4>
                    • <b>الترتيب المكاني للمراجعة:</b> فرز المهام حسب الدور (M2 ➔ د4) لتوفير المصعد.<br><br>
                    • <b>الإملاء الصوتي/النصي السريع:</b> أمر '304 صوبر ومكيف' ينفذ حالتين معاً.<br><br>
                    • <b>تحقق الساكن (?verify=1):</b> إغلاق حلقة الجودة بتأكيد المستفيد.<br><br>
                    • <b>التنبؤ الوقائي + عزل 9900:</b> اكتشاف بؤر السباكة/التكييف وعزل جمهور مَقسوم.
                </div>
                """,
                unsafe_allow_html=True,
            )

    with t_calc:
        st.markdown("### 🧮 مختبر الحسابات العلمية (الوقاية + السيولة + المخاطر)")
        s1, s2 = st.columns(2)
        with s1:
            st.markdown("#### 1️⃣ جدوى الصيانة الوقائية (السباكة / التكييف)")
            n_rooms = st.slider("عدد الغرف المتأثرة في الدور:", 1, 19, 4)
            c_prev = st.number_input("التكلفة الوقائية للغرفة (ريال):", 5.0, 200.0, 20.0, 5.0)
            c_reac = st.number_input("تكلفة التلف عند الإهمال (ريال):", 50.0, 2000.0, 400.0, 50.0)
            tot_p, tot_r = n_rooms * c_prev, n_rooms * c_reac
            st.success(f"💰 **صافي الوفر المحقق:** `{tot_r - tot_p:.0f} ريال` (بدفع `{tot_p:.0f}` بدل خسارة `{tot_r:.0f}` ريال).")

        with s2:
            st.markdown("#### 2️⃣ نقطة التعادل المحصّنة بالمخاطر في «مَقسوم»")
            p_seat = st.number_input("سعر بيع المقعد (P):", 33.0, 66.0, 43.0, 1.0)
            v_cost = st.number_input("تكلفة العبوة من المورد (V):", 20.0, 50.0, 33.0, 1.0)
            f_ship = st.number_input("الشحن الثابت للسلة (F):", 0.0, 50.0, 20.0, 5.0)
            r_res = st.number_input("مخصص المخاطر الاحتياطي (R_reserve):", 0.0, 40.0, 10.0, 2.0)
            if p_seat > v_cost:
                bep_r = (f_ship + r_res) / (p_seat - v_cost)
                prof_4 = (4 * p_seat) - (4 * v_cost + f_ship + r_res)
                st.info(f"📊 **نقطة التعادل المحصّنة:** `{bep_r:.1f} مقعد` | **صافي الربح عند 4/4:** `{prof_4:.1f} ريال` + `{r_res:.0f} ريال` احتياطي.")
