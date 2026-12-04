from collections import Counter
from datetime import datetime, timedelta, timezone
import html
import json
import math
import os
import threading
import time
import urllib.parse
import uuid
import streamlit as st

# ==============================================================================
# 1. الثوابت المعرفية والتنظيمية (مقررات الإبداع والابتكار - الفصول 1 إلى 11)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
BUILDING_TAG = "سكن جامعة 3"
BUILDING_URDU = "یونیورسٹی ہاسٹل 3"
SUPERVISOR = "فارس العصيمي"
DB_PATH = "sakan_v2_radical_hbdi.json"

FLOORS = {
    "1": {"short": "M2", "name": "الدور M2", "urdu": "ایم ٹو فلور M2", "count": 7},
    "2": {"short": "M", "name": "الدور M", "urdu": "ایم فلور M", "count": 7},
    "3": {"short": "د1", "name": "الدور الأول", "urdu": "پہلی منزل 1", "count": 19},
    "4": {"short": "د2", "name": "الدور الثاني", "urdu": "دوسری منزل 2", "count": 19},
    "5": {"short": "د3", "name": "الدور الثالث", "urdu": "تیسری منزل 3", "count": 19},
    "6": {"short": "د4", "name": "الدور الرابع", "urdu": "چوتھی منزل 4", "count": 19},
}
TOTAL_ROOMS = sum(f["count"] for f in FLOORS.values())

# حالات تدفق Kanban (الفصل 6 - نظام تويوتا الرشيق)
K_DETECTED = "1_رصد_ميداني"
K_WORKER = "2_عند_المشغل"
K_VERIFY = "3_تحقق_الساكن"
K_CLOSED = "4_مغلق_وموثق"

# أدوات تحليل الجذور (إيشيكاوا + الخمسة أسباب - الفصل 5 و 6)
ISHIKAWA_ROOTS = [
    "غير محدد بعد",
    "تجهيزات المبنى (ضعف صيانة سابقة)",
    "البيئة والسلوك (غياب بديل آمن للطبخ)",
    "التواصل والتعليمات (عدم وضوح اللوائح)",
    "العمليات والوقت (تأخر استجابة المشغل)",
]

# قبعات التفكير الست (إدوارد دي بونو - الفصل 9 و 10)
DE_BONO_HATS = {
    "🤍 البيضاء (الحقائق والأرقام)": "تعتمد على البيانات الصرفة: نسبة التغطية، عدد الأعطال المتكررة، والدور الأعلى في البلاغات.",
    "❤️ الحمراء (المشاعر والإنصاف)": "تقيس الأثر النفسي: كيف يشعر الساكن عندما يُصلح مكيفه أولاً قبل مساءلته عن مخالفة؟",
    "🖤 السوداء (المخاطر والحذر)": "تكشف المخاطر قبل وقوعها: تسرب مياه السيفون لأكثر من 48 ساعة يهدد الأسقف والكهرباء.",
    "💛 الصفراء (القيمة والفوائد)": "تُبرز المكاسب: إغلاق الساكن للبلاغ ذاتياً يوفر 60% من جولات التحقق الميداني.",
    "💚 الخضراء (البدائل والابتكار)": "تولّد حلولاً خارج الصندوق: مسح وقائي شامل لصوبر السيفونات في الدور البؤرة دفعة واحدة.",
    "💙 الزرقاء (القيادة وتنظيم العمليات)": "تضبط المسار: تحويل الدروس الميدانية إلى قواعد دائمة في ذاكرة SECI المؤسسية.",
}

# تحويلات المعرفة الأربع (نموذج نوناكا وتاكيوتشي SECI - الفصل 11)
SECI_QUADRANTS = [
    "التنشئة الاجتماعية (ملاحظة سلوك ميداني)",
    "التخارج (توثيق قاعدة تشغيلية جديدة)",
    "التراكم (دمج بيانات الأدوار في مؤشرات)",
    "الاستيعاب (تحويل القاعدة لعادة يومية)",
]

MAINT_URDU = {
    "مكيف": "❄️ اے سی کی مرمت",
    "تهريب مياه": "💧 پانی لیکج / فلوٹ والو",
    "كهرباء": "⚡ بجلی / ساکٹ کی مرمت",
}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

st.set_page_config(page_title="سكن جامعة 3 — النظام المبتكر HBDI", page_icon="🧠", layout="centered")

for k, v in [
    ("hbdi_quad", "B_org"),   # A_ana | B_org | C_hum | D_img
    ("sel_floor", "1"),
    ("sel_room", "101"),
    ("map_mode", "building"),  # building | room
    ("hat_key", "💚 الخضراء (البدائل والابتكار)"),
    ("undo_log", []),
    ("feedback_banner", ""),
    ("maslow_alert", ""),
]:
    if k not in st.session_state:
        st.session_state[k] = v


# ==============================================================================
# 2. طبقة البيانات المعرفية المستدامة (SECI Knowledge Base + Kanban Store)
# ==============================================================================
@st.cache_resource
def get_knowledge_db():
    default_db = {
        "cards": [],          # بطاقات Kanban
        "history": {},        # عداد التكرار التراكمي
        "seci_notes": [],     # الذاكرة المؤسسية SECI
        "deferred_ideas": [], # أرشيف الأفكار المؤجلة (الفصل 5، ص 164)
        "student_ideas": [],  # أفكار التعهيد الجماعي
        "nps_ratings": [],    # مؤشر رضا السكان NPS
        "meal_stream": {"state": "منتظم ✅", "updated": ""},
    }
    if os.path.exists(DB_PATH):
        try:
            with open(DB_PATH, "r", encoding="utf-8") as f:
                default_db.update(json.load(f))
        except Exception:
            pass
    default_db["lock"] = threading.Lock()
    return default_db


kdb = get_knowledge_db()


def save_kdb():
    snap = {k: v for k, v in kdb.items() if k != "lock"}
    tmp = f"{DB_PATH}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(snap, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DB_PATH)


def now_txt() -> str:
    return datetime.now(KSA_TZ).strftime("%m/%d - %I:%M %p").replace("AM", "ص").replace("PM", "م")


def esc(val: object) -> str:
    return html.escape(str(val or ""))


def norm_room(raw: str) -> str:
    s = str(raw).strip().translate(ARABIC_DIGITS)
    d = "".join(filter(str.isdigit, s))
    return d if d else s


def room_label(rc: str) -> str:
    rc = norm_room(rc)
    if len(rc) >= 3 and rc[0] in FLOORS:
        return f"غرفة {rc} ({FLOORS[rc[0]]['name']})"
    return f"غرفة {rc}"


# ==============================================================================
# 3. بوابات الابتكار المفتوح والتعهيد الجماعي (?portal=student / ?portal=worker)
# ==============================================================================
portal_mode = ""
try:
    portal_mode = str(st.query_params.get("portal", "")).strip().lower()
except Exception:
    pass

st.markdown(
    """
<style>
html, body, .stApp { direction: rtl; text-align: right; background: #070b14 !important; color: #f8fafc !important; }
.block-container { max-width: 450px !important; padding: 0.45rem 0.65rem 2rem 0.65rem !important; }
div.stButton > button {
    height: 50px !important; width: 100% !important; border-radius: 13px !important;
    font-weight: 900 !important; font-size: 0.94em !important;
    background: #131c2e !important; color: #f8fafc !important; border: 1.5px solid #2d3b55 !important;
}
.hbdi-card { background: #0f172a; border: 1.5px solid #334155; border-radius: 15px; padding: 11px 13px; margin: 6px 0; line-height: 1.65; }
.hbdi-a { border-right: 5px solid #38bdf8 !important; }
.hbdi-b { border-right: 5px solid #10b981 !important; }
.hbdi-c { border-right: 5px solid #f43f5e !important; }
.hbdi-d { border-right: 5px solid #f59e0b !important; }
.hero-banner { background: linear-gradient(135deg, #0f172a, #1e1b4b); border: 2px solid #6366f1; border-radius: 16px; padding: 10px; text-align: center; margin: 6px 0; }
.maslow-shield { background: rgba(244,63,94,0.16); border: 2px solid #f43f5e; border-radius: 12px; padding: 9px; text-align: center; font-weight: 800; margin: 5px 0; color: #fecdd3; }
.success-pill { background: rgba(16,185,129,0.2); border: 1.5px solid #10b981; border-radius: 12px; padding: 8px; text-align: center; font-weight: 800; margin: 5px 0; color: #a7f3d0; }
.svg-frame { background: #0b1120; border: 2px solid #f59e0b; border-radius: 16px; padding: 6px; margin: 6px 0; text-align: center; }
.wa-btn { display: block; background: #10b981 !important; color: #022c22 !important; text-align: center; padding: 14px; border-radius: 14px; font-weight: 900; text-decoration: none !important; margin: 6px 0; }
</style>
""",
    unsafe_allow_html=True,
)

# بوابة الساكن: تأكيد إغلاق الصيانة + صندوق الأفكار + مقياس NPS
if portal_mode == "student":
    st.markdown(f'<div class="hero-banner"><h3>💡 بوابة السكان الذكية — {esc(BUILDING_TAG)}</h3><p>أكّد إصلاح غرفتك أو شاركنا فكرة تطويرية</p></div>', unsafe_allow_html=True)
    verify_cards = [c for c in kdb["cards"] if c["stage"] == K_VERIFY]
    for vc in verify_cards:
        st.markdown(f"<div class='hbdi-card hbdi-c'>🛠️ <b>{esc(room_label(vc['room']))}</b> — {esc(vc['title'])}</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button("👍 تم الإصلاح 100%", key=f"st_ok_{vc['id']}"):
            with kdb["lock"]:
                vc["stage"] = K_CLOSED
                vc["closed_at"] = now_txt()
                save_kdb()
            st.success("شكراً لتأكيدك! تم إغلاق البلاغ.")
            st.rerun()
        if c2.button("👎 لا زال العطل", key=f"st_no_{vc['id']}"):
            with kdb["lock"]:
                vc["stage"] = K_WORKER
                vc["repeat"] = vc.get("repeat", 1) + 1
                save_kdb()
            st.warning("تمت إعادة البلاغ للمشغل كأولوية.")
            st.rerun()

    st.markdown("##### ✨ التعهيد الجماعي للأفكار وقياس الرضا (NPS)")
    s_room = st.text_input("رقم غرفتك (اختياري):", max_chars=4)
    s_idea = st.text_input("مقترحك لتحسين السكن:")
    s_nps = st.slider("تقييمك لخدمات السكن (1 إلى 10):", 1, 10, 9)
    if st.button("🚀 إرسال المشاركة"):
        with kdb["lock"]:
            kdb["nps_ratings"].append(int(s_nps))
            if s_idea.strip():
                kdb["student_ideas"].append({"room": norm_room(s_room) or "ساكن", "idea": s_idea.strip(), "time": now_txt()})
            save_kdb()
        st.success("تم تسجيل فكرتك وتقييمك بنجاح!")
    st.stop()

# بوابة المشغّل الميداني: واجهة ثنائية اللغة (عربي / أوردو) لإنجاز البلاغات
if portal_mode == "worker":
    st.markdown(f'<div class="hero-banner"><h3>👷 بوابة المشغل الميداني — {esc(BUILDING_URDU)}</h3></div>', unsafe_allow_html=True)
    worker_cards = [c for c in kdb["cards"] if c["stage"] == K_WORKER]
    if not worker_cards:
        st.info("لا توجد مهام صيانة معلقة حالياً ✅ | فی الحال کوئی کام باقی نہیں ہے")
    for wc in sorted(worker_cards, key=lambda x: x["room"]):
        urdu_desc = MAINT_URDU.get(wc["title"], "🪲 کیڑے مار دوا")
        st.markdown(f"<div class='hbdi-card hbdi-b'><b>{esc(wc['room'])}</b> — {esc(wc['title'])}<br><small>{esc(urdu_desc)}</small></div>", unsafe_allow_html=True)
        if st.button(f"✅ أتممت الإصلاح ({wc['room']}) | کام مکمل ہو گیا", key=f"wk_done_{wc['id']}"):
            with kdb["lock"]:
                wc["stage"] = K_VERIFY
                save_kdb()
            st.success("تم إرسال إشعار التأكيد للساكن!")
            st.rerun()
    st.stop()


# ==============================================================================
# 4. محرك التحليلات المعرفية (هرم ماسلو + باريتو + المخاطر + الخريطة الذهنية)
# ==============================================================================
def compute_hbdi_metrics() -> dict:
    cards = kdb["cards"]
    visited_rooms = {c["room"] for c in cards}
    closed_rooms = {c["room"] for c in cards if c["stage"] == K_CLOSED}
    cov_pct = round((len(visited_rooms) / TOTAL_ROOMS) * 100)
    comp_pct = round((len(closed_rooms) / len(visited_rooms)) * 100) if visited_rooms else 0

    # مقياس هرم ماسلو التشغيلي: نسبة إشباع الحاجات الأساسية (صيانة/مبيد) مقابل الضبط السلوكي
    basic_needs_open = sum(1 for c in cards if c["domain"] in {"maint", "pest"} and c["stage"] != K_CLOSED)
    basic_needs_done = sum(1 for c in cards if c["domain"] in {"maint", "pest"} and c["stage"] == K_CLOSED)
    maslow_index = round((basic_needs_done / (basic_needs_open + basic_needs_done)) * 100) if (basic_needs_open + basic_needs_done) else 100

    # تحليل باريتو 80/20 للأدوار
    flr_counter = Counter(c["room"][0] for c in cards if c["stage"] != K_CLOSED and len(c["room"]) >= 3 and c["room"][0] in FLOORS)
    hotspot = ""
    if flr_counter:
        top_f, top_cnt = flr_counter.most_common(1)[0]
        hotspot = f"{FLOORS[top_f]['name']} ({top_cnt} بطاقات نشطة)"

    # مصفوفة المخاطر (تقنية، سلوكية، مالية، تنظيمية - الفصل 7)
    tech_risk = sum(1 for c in cards if c["domain"] == "maint" and c["stage"] != K_CLOSED)
    behav_risk = sum(1 for c in cards if c["domain"] == "violation" and c.get("repeat", 1) >= 2 and c["stage"] != K_CLOSED)

    # رصيد التميز التحفيزي (النظرية السلوكية - الفصل 4)
    xp_points = (len(visited_rooms) * 10) + (len(closed_rooms) * 20) + (len(kdb["seci_notes"]) * 30)
    nps_list = kdb["nps_ratings"]
    nps_avg = round(sum(nps_list) / len(nps_list), 1) if nps_list else 0.0

    return {
        "visited": len(visited_rooms),
        "cov_pct": cov_pct,
        "comp_pct": comp_pct,
        "maslow_index": maslow_index,
        "hotspot": hotspot,
        "tech_risk": tech_risk,
        "behav_risk": behav_risk,
        "xp": xp_points,
        "nps_avg": nps_avg,
    }


def generate_buzan_svg(mode: str, metrics: dict) -> str:
    """مولد الخريطة الذهنية الشعاعية الحية (نموذج توني بوزان - الفصل 10)."""
    w, h = 410, 410
    cx, cy = w // 2, h // 2

    if mode == "room":
        rc = st.session_state["sel_room"]
        r_cards = [c for c in kdb["cards"] if c["room"] == rc]
        center_main = f"غرفة {rc}"
        center_sub = FLOORS[rc[0]]["short"] if len(rc) >= 3 and rc[0] in FLOORS else "سكن"
        branches = [
            {"name": "المسار", "color": "#10b981", "items": [r_cards[-1]["stage"][2:] if r_cards else "لم تُفحص", f"بطاقات: {len(r_cards)}"]},
            {"name": "ماسلو", "color": "#f43f5e", "items": ["🛡️ محمية" if any(c["domain"] in {"maint", "pest"} and c["stage"] != K_CLOSED for c in r_cards) else "🔓 متوازنة", "أمان وصيانة"]},
            {"name": "الجذور", "color": "#f59e0b", "items": [r_cards[-1].get("ishikawa", "طبيعي")[:14] if r_cards else "لا أعطال", "إيشيكاوا"]},
            {"name": "السلوك", "color": "#38bdf8", "items": [f"تكرار: {max([c.get('repeat', 1) for c in r_cards], default=0)}", "تعزيز إيجابي"]},
            {"name": "المعرفة", "color": "#a855f7", "items": ["ذاكرة SECI", "توثيق لحظي"]},
            {"name": "القرار", "color": "#14b8a6", "items": ["إغلاق ذاتي" if any(c["stage"] == K_VERIFY for c in r_cards) else "متابعة", "تحديث حي"]},
        ]
    else:
        center_main = BUILDING_TAG
        center_sub = f"تغطية {metrics['cov_pct']}%"
        branches = [
            {"name": "التحليل (A)", "color": "#38bdf8", "items": [f"{metrics['visited']}/{TOTAL_ROOMS} غرفة", f"التزام {metrics['comp_pct']}%"]},
            {"name": "التنظيم (B)", "color": "#10b981", "items": [f"نشط: {sum(1 for c in kdb['cards'] if c['stage'] != K_CLOSED)}", "نظام Kanban"]},
            {"name": "الإنسان (C)", "color": "#f43f5e", "items": [f"ماسلو: {metrics['maslow_index']}%", f"رضا: {metrics['nps_avg']}/10"]},
            {"name": "الخيال (D)", "color": "#f59e0b", "items": ["قبعات دي بونو", f"مؤجل: {len(kdb['deferred_ideas'])}"]},
            {"name": "المعرفة", "color": "#a855f7", "items": [f"دروس SECI: {len(kdb['seci_notes'])}", f"أفكار: {len(kdb['student_ideas'])}"]},
            {"name": "المخاطر", "color": "#14b8a6", "items": [f"تقنية: {metrics['tech_risk']}", f"سلوكية: {metrics['behav_risk']}"]},
        ]

    svg = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Cairo, sans-serif;">',
        '<defs><radialGradient id="cGrad"><stop offset="0%" stop-color="#f59e0b"/><stop offset="100%" stop-color="#b45309"/></radialGradient></defs>',
    ]
    for i, br in enumerate(branches):
        ang = math.radians(-90 + i * 60)
        bx, by = cx + 112 * math.cos(ang), cy + 112 * math.sin(ang)
        qx, qy = cx + 58 * math.cos(ang + 0.2), cy + 58 * math.sin(ang + 0.2)
        svg.append(f'<path d="M {cx} {cy} Q {qx:.1f} {qy:.1f} {bx:.1f} {by:.1f}" stroke="{br["color"]}" stroke-width="5.5" fill="none" stroke-linecap="round"/>')
        for j, leaf in enumerate(br["items"]):
            la = ang + (-0.24 if j == 0 else 0.24)
            lx, ly = cx + 178 * math.cos(la), cy + 178 * math.sin(la)
            svg.append(f'<path d="M {bx:.1f} {by:.1f} L {lx:.1f} {ly:.1f}" stroke="{br["color"]}" stroke-width="2" stroke-dasharray="3,2"/>')
            svg.append(f'<rect x="{lx - 43:.1f}" y="{ly - 11:.1f}" width="86" height="22" rx="7" fill="#0f172a" stroke="{br["color"]}" stroke-width="1.3"/>')
            svg.append(f'<text x="{lx:.1f}" y="{ly + 4:.1f}" fill="#f8fafc" font-size="9.5" font-weight="800" text-anchor="middle">{esc(leaf)}</text>')
        svg.append(f'<rect x="{bx - 42:.1f}" y="{by - 14:.1f}" width="84" height="28" rx="11" fill="#1e293b" stroke="{br["color"]}" stroke-width="2.3"/>')
        svg.append(f'<text x="{bx:.1f}" y="{by + 4:.1f}" fill="#ffffff" font-size="10.5" font-weight="900" text-anchor="middle">{esc(br["name"])}</text>')

    svg.append(f'<circle cx="{cx}" cy="{cy}" r="45" fill="url(#cGrad)" stroke="#fef08a" stroke-width="2.5"/>')
    svg.append(f'<text x="{cx}" y="{cy - 3}" fill="#ffffff" font-size="11.5" font-weight="900" text-anchor="middle">{esc(center_main)}</text>')
    svg.append(f'<text x="{cx}" y="{cy + 13}" fill="#fef3c7" font-size="9.5" font-weight="800" text-anchor="middle">{esc(center_sub)}</text>')
    svg.append("</svg>")
    return "".join(svg)


# ==============================================================================
# 5. عمليات إنشاء البطاقات وتطبيق درع ماسلو والتفكير العكسي
# ==============================================================================
def create_kanban_card(domain: str, title: str):
    rc = st.session_state["sel_room"]
    st.session_state["maslow_alert"] = ""
    with kdb["lock"]:
        # قاعدة هرم ماسلو: حماية الغرفة ذات العطل الأساسي من العقوبات التنظيمية
        if domain == "violation":
            open_basic = [c["title"] for c in kdb["cards"] if c["room"] == rc and c["domain"] in {"maint", "pest"} and c["stage"] != K_CLOSED]
            if open_basic:
                st.session_state["maslow_alert"] = (
                    f"🛡️ مبدأ هرم ماسلو منع تسجيل «{title}» على {room_label(rc)}: "
                    f"يجب إشباع حاجة الصيانة أولاً ({'، '.join(open_basic)})."
                )
                return

        if any(c["room"] == rc and c["title"] == title and c["stage"] != K_CLOSED for c in kdb["cards"]):
            st.session_state["feedback_banner"] = f"ℹ️ بطاقة «{title}» مفتوحة مسبقاً لغرفة {rc}"
            return

        hk = f"{rc}_{title}"
        kdb["history"][hk] = kdb["history"].get(hk, 0) + 1
        init_stage = K_CLOSED if domain == "clean" else (K_WORKER if domain in {"maint", "pest"} else K_DETECTED)
        cid = uuid.uuid4().hex[:8]
        kdb["cards"].append({
            "id": cid,
            "room": rc,
            "domain": domain,  # clean | violation | maint | pest
            "title": title,
            "stage": init_stage,
            "repeat": kdb["history"][hk],
            "ishikawa": "غير محدد بعد",
            "created_at": now_txt(),
        })
        save_kdb()
        st.session_state["undo_log"].append({"id": cid, "hk": hk, "room": rc})
        st.session_state["feedback_banner"] = f"✅ أُنشئت بطاقة Kanban ({title}) لـ {room_label(rc)}"

    # انتقال تلقائي لأقرب غرفة غير مفحوصة في الدور
    if len(rc) >= 3 and rc[0] in FLOORS:
        fc = rc[0]
        visited = {c["room"] for c in kdb["cards"] if c["room"].startswith(fc)}
        unvis = [str(int(fc) * 100 + i) for i in range(1, FLOORS[fc]["count"] + 1) if str(int(fc) * 100 + i) not in visited]
        if unvis:
            st.session_state["sel_room"] = min(unvis, key=lambda x: abs(int(x) - int(rc)))


# ==============================================================================
# 6. الواجهة الرئيسية بنظام هيرمان الرباعي للدماغ (HBDI 4-Quadrant UI)
# ==============================================================================
metrics = compute_hbdi_metrics()
st.markdown(
    f"""
    <div class="hero-banner">
        <div style="font-size:1.22em;font-weight:900;">🧠 {esc(BUILDING_TAG)} — محرك هيرمان الرباعي (HBDI)</div>
        <div style="font-size:0.84em;color:#c7d2fe;font-weight:800;">
            التغطية: {metrics['cov_pct']}% &nbsp;|&nbsp; توازن ماسلو: {metrics['maslow_index']}% &nbsp;|&nbsp; رصيد التميز: {metrics['xp']} XP
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# أزرار الأرباع المعرفية الأربعة لهيرمان (الفصل 2، ص 49)
q1, q2, q3, q4 = st.columns(4)
if q1.button("🟢 B تنظيمي\n(Kanban)", key="q_b"):
    st.session_state["hbdi_quad"] = "B_org"
    st.rerun()
if q2.button("🔴 C إنساني\n(ماسلو)", key="q_c"):
    st.session_state["hbdi_quad"] = "C_hum"
    st.rerun()
if q3.button("🟡 D تخيلي\n(خرائط)", key="q_d"):
    st.session_state["hbdi_quad"] = "D_img"
    st.rerun()
if q4.button("🔵 A تحليلي\n(SECI)", key="q_a"):
    st.session_state["hbdi_quad"] = "A_ana"
    st.rerun()

if st.session_state.get("feedback_banner"):
    st.markdown(f'<div class="success-pill">{esc(st.session_state.pop("feedback_banner"))}</div>', unsafe_allow_html=True)

quad = st.session_state["hbdi_quad"]

# ------------------------------------------------------------------------------
# الربع B: النمط التنظيمي — خط إنتاج Kanban & JIT الميداني
# ------------------------------------------------------------------------------
if quad == "B_org":
    st.markdown("##### 🟢 الربع التنظيمي (B): الرصد الميداني وتدفق Kanban")
    f_cols = st.columns(6)
    for i, (fc, fi) in enumerate(FLOORS.items()):
        if f_cols[i].button(fi["short"], key=f"fbtn_{fc}"):
            st.session_state["sel_floor"] = fc
            st.session_state["sel_room"] = f"{fc}01"
            st.rerun()

    af = st.session_state["sel_floor"]
    r_list = [str(int(af) * 100 + i) for i in range(1, FLOORS[af]["count"] + 1)]
    open_map = {c["room"]: c for c in kdb["cards"] if c["stage"] != K_CLOSED}
    done_set = {c["room"] for c in kdb["cards"] if c["stage"] == K_CLOSED}

    for s in range(0, len(r_list), 5):
        cols = st.columns(5)
        for j in range(5):
            if s + j < len(r_list):
                rm = r_list[s + j]
                ico = "🟠" if rm in open_map else ("🟢" if rm in done_set else "")
                if cols[j].button(f"{ico}{rm}", key=f"rbtn_{rm}"):
                    st.session_state["sel_room"] = rm
                    st.rerun()

    cur_r = st.session_state["sel_room"]
    st.markdown(f"<div class='hbdi-card hbdi-b'>🚪 الغرفة النشطة: <b>{esc(room_label(cur_r))}</b></div>", unsafe_allow_html=True)
    if st.session_state.get("maslow_alert"):
        st.markdown(f"<div class='maslow-shield'>{esc(st.session_state['maslow_alert'])}</div>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    if c1.button("🌟 نظيفة (إغلاق فوري)", key="kb_clean"):
        create_kanban_card("clean", "غرفة نظيفة")
        st.rerun()
    if c2.button("🔌 سحب سخان", key="kb_heat"):
        create_kanban_card("violation", "سحب سخان")
        st.rerun()

    c3, c4, c5 = st.columns(3)
    if c3.button("❄️ مكيف", key="kb_ac"):
        create_kanban_card("maint", "مكيف")
        st.rerun()
    if c4.button("💧 مياه", key="kb_wat"):
        create_kanban_card("maint", "تهريب مياه")
        st.rerun()
    if c5.button("🪲 مبيد", key="kb_pst"):
        create_kanban_card("pest", "مبيد حشري")
        st.rerun()

    # لوحة Kanban وتحليل إيشيكاوا للبطاقات النشطة
    active_cards = [c for c in kdb["cards"] if c["stage"] != K_CLOSED]
    if active_cards:
        st.markdown("##### 📋 لوحة Kanban وتحليل الأسباب الجذرية (إيشيكاوا)")
        for card in sorted(active_cards, key=lambda x: x["room"]):
            rep_s = f" | ❗ تكرار {card['repeat']}" if card.get("repeat", 1) > 1 else ""
            st.markdown(
                f"<div class='hbdi-card hbdi-b'><b>{esc(room_label(card['room']))}</b> — {esc(card['title'])} "
                f"<span style='color:#38bdf8;'>[{esc(card['stage'][2:])}]</span>{rep_s}</div>",
                unsafe_allow_html=True,
            )
            if card.get("repeat", 1) >= 2:
                cur_ish = card.get("ishikawa", ISHIKAWA_ROOTS[0])
                idx_ish = ISHIKAWA_ROOTS.index(cur_ish) if cur_ish in ISHIKAWA_ROOTS else 0
                new_ish = st.selectbox("السبب الجذري (إيشيكاوا):", ISHIKAWA_ROOTS, index=idx_ish, key=f"ish_{card['id']}", label_visibility="collapsed")
                if new_ish != cur_ish:
                    with kdb["lock"]:
                        card["ishikawa"] = new_ish
                        save_kdb()
                    st.rerun()
            b_next, b_close = st.columns(2)
            if b_next.button("⏭️ المرحلة التالية", key=f"nxt_{card['id']}"):
                with kdb["lock"]:
                    order = [K_DETECTED, K_WORKER, K_VERIFY, K_CLOSED]
                    idx_o = order.index(card["stage"])
                    card["stage"] = order[min(idx_o + 1, len(order) - 1)]
                    save_kdb()
                st.rerun()
            if b_close.button("✅ إغلاق البطاقة", key=f"cls_{card['id']}"):
                with kdb["lock"]:
                    card["stage"] = K_CLOSED
                    save_kdb()
                st.rerun()

# ------------------------------------------------------------------------------
# الربع C: النمط التفاعلي والإنساني — هرم ماسلو والتعزيز والابتكار المفتوح
# ------------------------------------------------------------------------------
elif quad == "C_hum":
    st.markdown("##### 🔴 الربع الإنساني والتفاعلي (C): هرم ماسلو والابتكار المفتوح")
    st.markdown(
        f"""
        <div class="hbdi-card hbdi-c">
            <b>🏛️ مؤشر توازن هرم ماسلو التشغيلي: {metrics['maslow_index']}%</b><br>
            • القاعدة الفسيولوجية والأمان: إغلاق أعطال التكييف والمياه والمبيد أولاً.<br>
            • التقدير والانتماء: التحفيز الإيجابي للغرف الملتزمة ومشاركة السكان في التطوير.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # إرسال المهام المترجمة للأوردو وتقرير الإدارة
    w_cards = [c for c in kdb["cards"] if c["stage"] == K_WORKER]
    if w_cards:
        w_lines = [f"السلام عليكم 🌹\n🏢 *{BUILDING_TAG}* | *{BUILDING_URDU}*"]
        for c in sorted(w_cards, key=lambda x: x["room"]):
            u_txt = MAINT_URDU.get(c["title"], "🪲 کیڑے مار دوا")
            w_lines.append(f"• *{c['room']}*: *{c['title']}* ({u_txt})")
        st.markdown(f'<a href="whatsapp://send?text={urllib.parse.quote(chr(10).join(w_lines))}" class="wa-btn">👷 إرسال مهام المشغّل بالعربية والأوردو ({len(w_cards)}) 📲</a>', unsafe_allow_html=True)

    st.markdown("##### 💡 أفكار التعهيد الجماعي الواردة من السكان (`?portal=student`)")
    if not kdb["student_ideas"]:
        st.caption("لم تصل مقترحات من السكان بعد. شاركهم رابط البوابة: ?portal=student")
    else:
        for idx_i, idea in enumerate(reversed(kdb["student_ideas"][-8:])):
            st.markdown(f"<div class='hbdi-card hbdi-c'>💬 <b>غرفة {esc(idea['room'])}:</b> {esc(idea['idea'])}</div>", unsafe_allow_html=True)
            if st.button("📌 احفظ في أرشيف الأفكار المؤجلة للتطوير", key=f"def_{idx_i}"):
                with kdb["lock"]:
                    kdb["deferred_ideas"].append(idea)
                    save_kdb()
                st.success("تم نقل الفكرة لأرشيف الأفكار المستقبلية (الفصل 5)!")

# ------------------------------------------------------------------------------
# الربع D: النمط التخيلي — خريطة بوزان الذهنية + قبعات دي بونو والتفكير الجانبي
# ------------------------------------------------------------------------------
elif quad == "D_img":
    st.markdown("##### 🟡 الربع التخيلي (D): الخريطة الذهنية وقبعات التفكير الست")
    mc1, mc2 = st.columns(2)
    if mc1.button("🏢 خريطة السكن الكاملة", key="mm_b"):
        st.session_state["map_mode"] = "building"
        st.rerun()
    if mc2.button(f"🚪 خريطة غرفة {st.session_state['sel_room']}", key="mm_r"):
        st.session_state["map_mode"] = "room"
        st.rerun()

    st.markdown(f'<div class="svg-frame">{generate_buzan_svg(st.session_state["map_mode"], metrics)}</div>', unsafe_allow_html=True)

    st.markdown("##### 🎩 قبعات التفكير الست (إدوارد دي بونو)")
    chosen_hat = st.selectbox("اختر زاوية التفكير:", list(DE_BONO_HATS.keys()), label_visibility="collapsed")
    st.markdown(f"<div class='hbdi-card hbdi-d'><b>{esc(chosen_hat)}</b><br>{esc(DE_BONO_HATS[chosen_hat])}</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="hbdi-card hbdi-d">
            <b>⚡ تقنية عكس الافتراضات (التفكير الجانبي — الفصل 10):</b><br>
            • <i>الافتراض التقليدي:</i> المشرف يمر على 90 غرفة ليتأكد هل أُصلح العطل أم لا.<br>
            • <i>عكس الافتراض:</i> الساكن والعامل هما من يغلقان البطاقة عبر <code>?portal=student</code> و <code>?portal=worker</code>، والمشرف يتدخل في الاستثناءات فقط!
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------------------
# الربع A: النمط التحليلي — باريتو 80/20 والمخاطر وذاكرة المعرفة SECI
# ------------------------------------------------------------------------------
elif quad == "A_ana":
    st.markdown("##### 🔵 الربع التحليلي (A): المؤشرات وإدارة المعرفة SECI")
    st.markdown(
        f"""
        <div class="hbdi-card hbdi-a">
            <b>📊 لوحة مؤشرات المدخلات والمخرجات (الفصل 7):</b><br>
            • التغطية الميدانية: <b>{metrics['visited']}/{TOTAL_ROOMS}</b> ({metrics['cov_pct']}%) | الإغلاق: <b>{metrics['comp_pct']}%</b><br>
            • بؤرة التركيز (باريتو 80/20): <b>{esc(metrics['hotspot'] or 'متوازنة حالياً')}</b><br>
            • مصفوفة المخاطر: تقنية (<b>{metrics['tech_risk']}</b>) | سلوكية متكررة (<b>{metrics['behav_risk']}</b>)<br>
            • مؤشر رضا السكان (NPS): <b>{metrics['nps_avg']}/10</b>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("##### 📚 محرك تحويل المعرفة (نوناكا وتاكيوتشي SECI — الفصل 11)")
    s_mode = st.selectbox("نمط تحويل المعرفة:", SECI_QUADRANTS, label_visibility="collapsed")
    s_note = st.text_input("وثّق قاعدة أو درساً مستفاداً ليصبح معرفة صريحة:")
    if st.button("💾 توثيق في الذاكرة التنظيمية (+30 XP)"):
        if s_note.strip():
            with kdb["lock"]:
                kdb["seci_notes"].append({"mode": s_mode, "text": s_note.strip(), "time": now_txt()})
                save_kdb()
            st.success("تم تحويل الخبرة الضمنية إلى معرفة مؤسسية صريحة!")
            st.rerun()

    for note in reversed(kdb["seci_notes"][-6:]):
        st.caption(f"• `{note['time']}` | **{note['mode']}**: {note['text']}")

    if kdb["deferred_ideas"]:
        with st.expander(f"🗂️ أرشيف الأفكار المؤجلة والمستبعدة ({len(kdb['deferred_ideas'])}) — الفصل 5"):
            for d_id in kdb["deferred_ideas"]:
                st.caption(f"• `{d_id['time']}` — **غرفة {d_id['room']}**: {d_id['idea']}")
