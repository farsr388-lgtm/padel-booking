from datetime import datetime, timedelta, timezone
import html
import json
import os
import threading
import time
import urllib.parse
import uuid
import streamlit as st

# ==============================================================================
# 1. الثوابت والخريطة المكانية (تطبيق منهجية Lean لإزالة الهدر والتكرار)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
BUILDING_NAME = "سكن جامعة 3"
BUILDING_URDU = "یونیورسٹی ہاسٹل 3"
SUPERVISOR = "فارس العصيمي"
DATA_FILE = "sakan_v1_lean.json"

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
    "مكيف": "❄️ اے سی ٹھیک کرنا ہے",
    "تهريب مياه": "💧 پانی لیکج / فلوٹ والو ٹھیک کرنا ہے",
    "كهرباء": "⚡ بجلی / ساکٹ ٹھیک کرنا ہے",
}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

st.set_page_config(page_title="سكن جامعة 3 — النسخة المعدّلة", page_icon="🏢", layout="centered")

for key, val in [
    ("floor", "1"),
    ("room", "101"),
    ("tab", "inspect"),
    ("undo_stack", []),
    ("shield_msg", ""),
    ("toast_msg", ""),
]:
    if key not in st.session_state:
        st.session_state[key] = val


# ==============================================================================
# 2. طبقة الذاكرة التنظيمية المستدامة (بدلاً من records = [] المؤقتة)
# ==============================================================================
@st.cache_resource
def get_store():
    data = {"records": [], "history": {}, "meal_pulse": {"status": "بانتظار الوجبة", "time": ""}}
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                data.update(loaded)
        except Exception:
            pass
    data["lock"] = threading.Lock()
    return data


store = get_store()


def persist():
    payload = {
        "records": store["records"],
        "history": store["history"],
        "meal_pulse": store["meal_pulse"],
    }
    tmp = f"{DATA_FILE}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)


def now_ksa() -> str:
    return datetime.now(KSA_TZ).strftime("%m/%d - %I:%M %p").replace("AM", "ص").replace("PM", "م")


def clean_room(raw: str) -> str:
    s = str(raw).strip().translate(ARABIC_DIGITS)
    d = "".join(filter(str.isdigit, s))
    return d if d else s


def room_title(rc: str) -> str:
    rc = clean_room(rc)
    if len(rc) >= 3 and rc[0] in FLOORS:
        return f"غرفة {rc} ({FLOORS[rc[0]]['name']})"
    return f"غرفة {rc}"


# ==============================================================================
# 3. تصميم مريح للإبهام (قانون فيتس وهيك — Fitts & Hick UX)
# ==============================================================================
cur_flr = st.session_state["floor"]
cur_rm = st.session_state["room"]
cur_tab = st.session_state["tab"]

st.markdown(
    f"""
<style>
html, body, .stApp {{ direction: rtl; text-align: right; background: #0b0f19 !important; color: #f8fafc !important; }}
.block-container {{ max-width: 440px !important; padding: 0.5rem 0.7rem 2rem 0.7rem !important; }}
div.stButton > button {{
    height: 52px !important; width: 100% !important; border-radius: 14px !important;
    font-weight: 900 !important; font-size: 0.98em !important;
    background: #161f30 !important; color: #f8fafc !important; border: 1.5px solid #334155 !important;
}}
div.st-key-tab_{cur_tab} button {{ background: #10b981 !important; color: #022c22 !important; border-color: #10b981 !important; }}
div.st-key-flr_{cur_flr} button {{ background: #0ea5e9 !important; color: #082f49 !important; border-color: #38bdf8 !important; }}
div.st-key-rm_{cur_rm} button {{ background: rgba(16,185,129,0.28) !important; border: 2.5px solid #10b981 !important; }}
div.st-key-act_clean button {{ height: 60px !important; background: rgba(16,185,129,0.22) !important; border: 2px solid #10b981 !important; color: #6ee7b7 !important; font-size: 1.15em !important; }}
div.st-key-act_undo button {{ background: rgba(244,63,94,0.18) !important; border: 1.5px solid #f43f5e !important; color: #fda4af !important; }}
.hero-card {{ background: linear-gradient(135deg, #064e3b, #0f172a); border: 2px solid #10b981; border-radius: 16px; padding: 10px; text-align: center; margin: 6px 0; }}
.meal-bar {{ background: #1e293b; border-right: 4px solid #f59e0b; border-radius: 10px; padding: 6px 10px; margin-bottom: 6px; font-size: 0.85em; font-weight: 800; }}
.shield-warn {{ background: rgba(56,189,248,0.18); border: 2px solid #38bdf8; border-radius: 12px; padding: 8px; text-align: center; font-weight: 800; margin: 5px 0; }}
.ok-banner {{ background: rgba(16,185,129,0.2); border: 1.5px solid #10b981; border-radius: 12px; padding: 8px; text-align: center; font-weight: 800; margin: 5px 0; color: #a7f3d0; }}
.task-item {{ background: #111827; border: 1px solid #334155; border-radius: 12px; padding: 9px 11px; margin: 5px 0; }}
.wa-link {{ display: block; background: #10b981 !important; color: #022c22 !important; text-align: center; padding: 14px; border-radius: 14px; font-weight: 900; text-decoration: none !important; margin: 6px 0; }}
.wa-worker {{ display: block; background: #6366f1 !important; color: #ffffff !important; text-align: center; padding: 14px; border-radius: 14px; font-weight: 900; text-decoration: none !important; margin: 6px 0; }}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# 4. منطق العمل المحصّن (درع العدالة + الانتقال الذكي + ضغط النطاقات)
# ==============================================================================
def get_open_maintenance(rc: str) -> list[str]:
    return [r["label"] for r in store["records"] if r["room"] == rc and r["kind"] == "maint" and not r["done"]]


def advance_nearest_room(rc: str):
    if len(rc) < 3 or rc[0] not in FLOORS:
        return
    f_code = rc[0]
    visited = {r["room"] for r in store["records"] if r["room"].startswith(f_code)}
    all_r = [str(int(f_code) * 100 + i) for i in range(1, FLOORS[f_code]["count"] + 1)]
    unvisited = [x for x in all_r if x not in visited]
    if unvisited:
        cur_num = int(rc)
        st.session_state["room"] = min(unvisited, key=lambda x: (abs(int(x) - cur_num), int(x) < cur_num))
    else:
        st.session_state["toast_msg"] = f"🎉 تم فحص جميع غرف {FLOORS[f_code]['name']} بالكامل!"


def log_entry(kind: str, label: str):
    rc = st.session_state["room"]
    st.session_state["shield_msg"] = ""
    with store["lock"]:
        # تطبيق درع العدالة (هرم ماسلو): لا مخالفة سخان/نظافة لغرفة لها صيانة معلقة
        if kind == "violation":
            open_m = get_open_maintenance(rc)
            if open_m:
                st.session_state["shield_msg"] = f"🛡️ درع العدالة منع «{label}» على {room_title(rc)}: يوجد عطل معلق ({'، '.join(open_m)})."
                return

        # منع التكرار لنفس الحالة المفتوحة
        if any(r["room"] == rc and r["label"] == label and not r["done"] for r in store["records"]):
            advance_nearest_room(rc)
            return

        hk = f"{rc}_{label}"
        store["history"][hk] = store["history"].get(hk, 0) + 1
        rec_id = uuid.uuid4().hex[:8]
        store["records"].append({
            "id": rec_id,
            "room": rc,
            "kind": kind,  # clean | violation | maint | pest
            "label": label,
            "count": store["history"][hk],
            "time": now_ksa(),
            "done": kind == "clean",
        })
        persist()
        st.session_state["undo_stack"].append({"id": rec_id, "hk": hk, "prev_room": rc})
        st.session_state["toast_msg"] = f"✅ سُجّل ({label}) لـ {room_title(rc)}"
    advance_nearest_room(rc)


def undo_last():
    if not st.session_state["undo_stack"]:
        return
    last = st.session_state["undo_stack"].pop()
    with store["lock"]:
        store["records"] = [r for r in store["records"] if r["id"] != last["id"]]
        hk = last["hk"]
        if hk in store["history"]:
            store["history"][hk] = max(0, store["history"][hk] - 1)
        persist()
    st.session_state["room"] = last["prev_room"]
    st.session_state["toast_msg"] = f"↩️ تم التراجع عن آخر حركة في غرفة {last['prev_room']}"


def compress_ranges(codes: list[str]) -> str:
    nums = sorted({int(c) for c in codes if c.isdigit()})
    out, i = [], 0
    while i < len(nums):
        s = e = nums[i]
        while i + 1 < len(nums) and nums[i + 1] == e + 1:
            e = nums[i + 1]
            i += 1
        out.append(f"{s} إلى {e}" if (e - s + 1) >= 3 else (f"{s}، {e}" if e > s else str(s)))
        i += 1
    return "، ".join(out)


# ==============================================================================
# 5. واجهة المستخدم المدمجة (فصل الوجبات اللحظية + التبويبات الثلاثة)
# ==============================================================================
# أ) شريط نبض الوجبة اللحظي (معزول تماماً عن سجل الغرف التراكمي)
mp = store["meal_pulse"]
st.markdown(
    f'<div class="meal-bar">🍱 نبض الوجبات اللحظي: <b>{html.escape(mp["status"])}</b> {html.escape(mp["time"])}</div>',
    unsafe_allow_html=True,
)
mc1, mc2, mc3 = st.columns(3)
if mc1.button("✅ وصلت الوجبة", key="m_ok"):
    with store["lock"]:
        store["meal_pulse"] = {"status": "وصلت بانتظام ✅", "time": f"({now_ksa()})"}
        persist()
    st.rerun()
if mc2.button("➕ يوجد فائض", key="m_extra"):
    with store["lock"]:
        store["meal_pulse"] = {"status": "يوجد فائض وجبات ➕", "time": f"({now_ksa()})"}
        persist()
    st.rerun()
if mc3.button("⚠️ يوجد نقص", key="m_short"):
    with store["lock"]:
        store["meal_pulse"] = {"status": "يوجد نقص وجبات ⚠️", "time": f"({now_ksa()})"}
        persist()
    st.rerun()

# ب) شريط التنقل الرئيسي
t1, t2, t3 = st.columns(3)
if t1.button("1️⃣ الفحص الميداني", key="tab_inspect"):
    st.session_state["tab"] = "inspect"
    st.rerun()
open_cnt = sum(1 for r in store["records"] if not r["done"])
if t2.button(f"2️⃣ المتابعة ({open_cnt})", key="tab_review"):
    st.session_state["tab"] = "review"
    st.rerun()
if t3.button("3️⃣ التقارير 📲", key="tab_reports"):
    st.session_state["tab"] = "reports"
    st.rerun()

if st.session_state.get("toast_msg"):
    st.markdown(f'<div class="ok-banner">{html.escape(st.session_state.pop("toast_msg"))}</div>', unsafe_allow_html=True)

# --- التبويب 1: الفحص الميداني السريع ---
if st.session_state["tab"] == "inspect":
    f_cols = st.columns(6)
    for idx, (fc, fi) in enumerate(FLOORS.items()):
        if f_cols[idx].button(fi["short"], key=f"flr_{fc}"):
            st.session_state["floor"] = fc
            st.session_state["room"] = f"{fc}01"
            st.rerun()

    flr = FLOORS[st.session_state["floor"]]
    rooms_list = [str(int(st.session_state["floor"]) * 100 + i) for i in range(1, flr["count"] + 1)]
    rec_map = {r["room"]: r for r in store["records"] if not r["done"]}
    clean_set = {r["room"] for r in store["records"] if r["done"]}

    for start in range(0, len(rooms_list), 5):
        cols = st.columns(5)
        for j in range(5):
            if start + j < len(rooms_list):
                rm = rooms_list[start + j]
                badge = "🟠" if rm in rec_map else ("🟢" if rm in clean_set else "")
                if cols[j].button(f"{badge}{rm}", key=f"rm_{rm}"):
                    st.session_state["room"] = rm
                    st.rerun()

    active_rm = st.session_state["room"]
    rm_rec = rec_map.get(active_rm)
    status_txt = f"{rm_rec['label']} (مرّة {rm_rec['count']})" if rm_rec else ("🟢 نظيفة ومنجزة" if active_rm in clean_set else "⚪ لم تُفحص بعد")
    st.markdown(
        f'<div class="hero-card"><div style="font-size:1.3em;font-weight:900;">🚪 {room_title(active_rm)}</div>'
        f'<div style="color:#a7f3d0;font-weight:800;">{html.escape(status_txt)}</div></div>',
        unsafe_allow_html=True,
    )

    if st.session_state.get("shield_msg"):
        st.markdown(f'<div class="shield-warn">{html.escape(st.session_state["shield_msg"])}</div>', unsafe_allow_html=True)

    if st.button("🌟 غرفة نظيفة (تخطي تلقائي)", key="act_clean"):
        log_entry("clean", "نظيفة")
        st.rerun()

    b1, b2 = st.columns(2)
    if b1.button("🔌 سحب سخان", key="act_heater"):
        log_entry("violation", "سحب سخان")
        st.rerun()
    if b2.button("🗑️ إنذار نظافة", key="act_dirty"):
        log_entry("violation", "إنذار نظافة")
        st.rerun()

    m1, m2, m3, m4 = st.columns(4)
    if m1.button("❄️ مكيف", key="act_ac"):
        log_entry("maint", "مكيف")
        st.rerun()
    if m2.button("💧 مياه", key="act_water"):
        log_entry("maint", "تهريب مياه")
        st.rerun()
    if m3.button("⚡ كهرباء", key="act_elec"):
        log_entry("maint", "كهرباء")
        st.rerun()
    if m4.button("🪲 مبيد", key="act_pest"):
        log_entry("pest", "مبيد حشري")
        st.rerun()

    if st.session_state["undo_stack"]:
        if st.button(f"↩️ تراجع عن آخر خطوة ({len(st.session_state['undo_stack'])})", key="act_undo"):
            undo_last()
            st.rerun()

# --- التبويب 2: المتابعة المكانية وإغلاق الحالات ---
elif st.session_state["tab"] == "review":
    open_items = sorted([r for r in store["records"] if not r["done"]], key=lambda x: x["room"])
    if not open_items:
        st.markdown('<div class="ok-banner">🏆 لا توجد أي ملاحظات مفتوحة حالياً!</div>', unsafe_allow_html=True)
    for item in open_items:
        rep_txt = f" • ❗ مرّة {item['count']}" if item["count"] > 1 else ""
        st.markdown(
            f"<div class='task-item'><b>{html.escape(room_title(item['room']))}</b> — {html.escape(item['label'])}{rep_txt}<br>"
            f"<small style='color:#94a3b8;'>⏱️ {html.escape(item['time'])}</small></div>",
            unsafe_allow_html=True,
        )
        if st.button("✅ تم الإنجاز / الإغلاق", key=f"done_{item['id']}"):
            with store["lock"]:
                item["done"] = True
                persist()
            st.rerun()

# --- التبويب 3: التقارير الذكية (ثنائية اللغة للمشغل + مضغوطة النطاقات للإدارة) ---
elif st.session_state["tab"] == "reports":
    open_maint = [r for r in store["records"] if not r["done"] and r["kind"] in {"maint", "pest"}]
    open_viol = [r for r in store["records"] if not r["done"] and r["kind"] == "violation"]
    clean_rooms = [r["room"] for r in store["records"] if r["kind"] == "clean"]

    # 1. رسالة المشغل بالعربية والأوردو
    worker_lines = [f"السلام عليكم 🌹\n🏢 *{BUILDING_NAME}* | *{BUILDING_URDU}*"]
    for r in sorted(open_maint, key=lambda x: x["room"]):
        flr_u = FLOORS[r["room"][0]]["urdu"] if r["room"][0] in FLOORS else ""
        act_u = MAINT_URDU.get(r["label"], "🪲 کیڑے مار دوا دینی ہے")
        worker_lines.append(f"• *{r['room']}* ({flr_u}): *{r['label']}* ({act_u})")
    worker_msg = "\n".join(worker_lines)

    # 2. تقرير الإدارة بضغط النطاقات
    checked_cnt = len({r["room"] for r in store["records"]})
    cov_pct = round((checked_cnt / TOTAL_ROOMS) * 100)
    mgr_lines = [
        f"📋 *تقرير {BUILDING_NAME}* — المشرف: *{SUPERVISOR}*",
        f"📅 {now_ksa()} | التغطية: *{checked_cnt}/{TOTAL_ROOMS}* ({cov_pct}%)",
        f"🍱 الوجبات: {store['meal_pulse']['status']}",
    ]
    if open_viol:
        mgr_lines.append(f"\n⚠️ *مخالفات قيد المتابعة ({len(open_viol)}):* {compress_ranges([r['room'] for r in open_viol])}")
    if open_maint:
        mgr_lines.append(f"\n🛠️ *صيانة ومبيد عند المشغل ({len(open_maint)}):* {compress_ranges([r['room'] for r in open_maint])}")
    if clean_rooms:
        mgr_lines.append(f"\n🌟 *الغرف النظيفة ({len(set(clean_rooms))}):* {compress_ranges(clean_rooms)}")
    mgr_msg = "\n".join(mgr_lines)

    if open_maint:
        st.markdown(f'<a href="whatsapp://send?text={urllib.parse.quote(worker_msg)}" class="wa-worker">👷 إرسال مهام المشغّل (عربي + أوردو) 📲</a>', unsafe_allow_html=True)
    st.markdown(f'<a href="whatsapp://send?text={urllib.parse.quote(mgr_msg)}" class="wa-link">📋 إرسال التقرير المختصر للإدارة 📲</a>', unsafe_allow_html=True)
