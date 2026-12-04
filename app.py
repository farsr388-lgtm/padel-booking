from collections import Counter
from datetime import datetime, timedelta, timezone
import hmac
import html
import json
import math
import os
import random
import re
import threading
import time
import urllib.parse
import urllib.request
import uuid
import streamlit as st

# ==============================================================================
# 1. الثوابت المركزية وخريطة السكن (90 غرفة) وحوكمة الإبداع والابتكار
#    [الفصل 1: تعريف الإبداع والابتكار | الفصل 7: الإدارة الابتكارية | الفصل 14: المدن الذكية]
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
LOCATION_TAG = "سكن جامعة 3"
LOCATION_URDU = "یونیورسٹی ہاسٹل 3"
SUPERVISOR_NAME = "فارس العصيمي"
DATA_FILE = "sakan_u3_pro.json"
CLOUD_DOC_ID = "sakan_u3_main"
MAX_RECORDS = 200
MAX_AUDIT_LOGS = 500
CHECK_CYCLE_DAYS = 3       # دورة مراجعة المخالفات والسخانات (3 أيام - Sprint Cycle)
CLEAN_RESET_DAYS = 5       # عودة الغرف النظيفة بيضاء تلقائياً بعد 5 أيام
SLA_HOURS = 48             # سقف استجابة المشغّل قبل تصعيد التأخير (48 ساعة)
MAX_PIN_ATTEMPTS = 3       # قفل الدخول بعد 3 محاولات خاطئة (الأمن السيبراني - الفصل 11 و14)

# ثوابت الحالات (تدفق Kanban الرشيق - الفصل 6: الإدارة الرشيقة Agile & Lean)
ST_CLEAN = "غرفة نظيفة (تخطي) 🌟"
ST_LOCKED = "🔒 مقفلة"
ST_COOKING = "🍳 يطبخ — ينزّله في السبت"
ST_BASKET = "📥 في سبت المُسلّم ✅"
ST_CHECK = "بانتظار التشيك"
ST_PEST_WAIT = "📦 بانتظار تسليم المبيد"
ST_PEST_LATE = "⚠️ لم يُسلّم المبيد بعد"
ST_DONE = "تم ✅"

# حالات الصيانة (إغلاق الحلقة مع المستفيد - الفصل 6: الابتكار الخدمي)
REP_OPEN = "مفتوح"
REP_VERIFY = "بانتظار تأكيد الساكن 👍"
REP_FIXED = "تم الإصلاح"

VANISH_STATES = {ST_CLEAN, ST_DONE, ST_BASKET}
RESOLVED_STATES = {ST_DONE, ST_BASKET, ST_CLEAN}
REPLACEABLE_STATES = {ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE, ST_CLEAN, ST_LOCKED}
KEEP_NEXT_DAY_STATES = {ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE}
VIOLATION_CATS = {"سحب سخان", "إنذار نظافة", "سخان ونظافة", "تنزيل سخان"}

# ------------------------------------------------------------------------------
# [الفصل 5 + الفصل 6]: أدوات الجودة السبع (مخطط إيشيكاوا للسبب والنتيجة + الأسباب الخمسة 5 Whys)
# ------------------------------------------------------------------------------
ROOT_CAUSES_ISHIKAWA = [
    "غير محدد",
    "نقص تجهيزات بالمبنى (بيئة مادية)",
    "عدم وضوح التعليمات (تواصل)",
    "تأخر صيانة سابقة (عمليات)",
    "تكرار مخالفة متعمدة (سلوكي)",
    "ضغط امتحانات وظروف طارئة (إنساني)",
]

FIVE_WHYS_TEMPLATES = {
    "سحب سخان": "1. وجود سخان بالغرفة ← 2. حاجة الطالب لوجبة ساخنة ليلاً ← 3. بُعد أو إغلاق البوفيه ليلاً ← 4. غياب ركن تسخين آمن مشترك بالدور ← 5. الجذر: توفير ركن تسخين مركزي آمن يغني عن السخانات الفردية.",
    "إنذار نظافة": "1. تراكم نفايات بالغرفة ← 2. تأخر إخراجها للممرات ← 3. امتلاء سلة الدور أو نسيان موعد الجمع ← 4. غياب تذكير بصري محفز ← 5. الجذر: تفعيل لوحة الشرف والتذكير التعاوني بالدور.",
    "سخان ونظافة": "1. مخالفة مزدوجة ← 2. انشغال أو ضعف وعي باللوائح ← 3. غياب التوجيه المبكر ← 4. حاجة لتواصل إرشادي مباشر ← 5. الجذر: جلسة توعية ودية مع تطبيق درع العدالة.",
    "تهريب خفيف": "1. تسرب مياه مستمر ← 2. تلف جلدة أو عوامة السيفون ← 3. تآكل القطع الاستهلاكية في نفس الخط ← 4. الصيانة التفاعلية الفردية ← 5. الجذر: مسح وقائي شامل لخط السباكة بالدور دفعة واحدة.",
    "المكيف": "1. ضعف التبريد أو تنقيط ماء ← 2. انسداد ليّ التصريف أو اتساخ الفلتر ← 3. غياب الصيانة الدورية المجدولة ← 4. انتظار البلاغ بعد العطل ← 5. الجذر: جدول غسيل وقائي دوري قبل ذروة الصيف.",
}

# ------------------------------------------------------------------------------
# [الفصل 2 - الوحدة 2]: نموذج هيرمان الرباعي للدماغ (HBDI Whole Brain Model)
# ------------------------------------------------------------------------------
HERMANN_QUADRANTS = {
    "A_Analytical": {"name": "A التحليلي (الأرقام والتنبؤ)", "color": "#38bdf8", "icon": "📊"},
    "B_Sequential": {"name": "B التنظيمي (الإجراءات والانضباط)", "color": "#10b981", "icon": "📋"},
    "C_Interpersonal": {"name": "C التفاعلي (الإنساني والعدالة)", "color": "#fb7185", "icon": "🤝"},
    "D_Imaginative": {"name": "D التخيلي (الابتكار والرؤية)", "color": "#fbbf24", "icon": "💡"},
}

# ------------------------------------------------------------------------------
# [الفصل 9 - الوحدة 2]: قبعات التفكير الست لإدوارد دي بونو (Six Thinking Hats)
# ------------------------------------------------------------------------------
SIX_THINKING_HATS = [
    {"hat": "🤍 القبعة البيضاء (الحقائق والأرقام)", "color": "#f8fafc", "bg": "rgba(248,250,252,0.12)", "focus": "البيانات المجردة: نسبة التغطية، عدد البلاغات المفتوحة، وساعات التأخير."},
    {"hat": "❤️ القبعة الحمراء (المشاعر والتعاطف)", "color": "#fda4af", "bg": "rgba(244,63,94,0.15)", "focus": "شعور الساكن عند تعطل مكيفه: درع العدالة يحمي نفسيته من الظلم."},
    {"hat": "🖤 القبعة السوداء (المخاطر والحذر)", "color": "#cbd5e1", "bg": "rgba(100,116,139,0.22)", "focus": "مخاطر الحرائق من السخانات، وتلف الأسقف من تهريب السيفونات."},
    {"hat": "💛 القبعة الصفراء (الإيجابيات والقيمة)", "color": "#fde047", "bg": "rgba(234,179,8,0.16)", "focus": "التوفير المالي والبيئي، وارتفاع روح التعاون في سبت المُسلّم."},
    {"hat": "💚 القبعة الخضراء (الإبداع والبدائل)", "color": "#6ee7b7", "bg": "rgba(16,185,129,0.16)", "focus": "بدائل مبتكرة: ركن تسخين آمن، صيانة وقائية جماعية، وتلعيب الأدوار."},
    {"hat": "💙 القبعة الزرقاء (التحكم والقرار)", "color": "#7dd3fc", "bg": "rgba(14,165,233,0.18)", "focus": "خطة العمل التنفيذية الموحدة وتوزيع الأولويات حسب قاعدة 80/20."},
]

# ------------------------------------------------------------------------------
# [الفصل 12 - الوحدة 2]: نموذج التفكير التصميمي (Design Thinking - 5 مراحل)
# ------------------------------------------------------------------------------
DESIGN_THINKING_STAGES = [
    ("1. التعاطف (Empathize)", "فهم معاناة الطالب عند تعطل المكيف أو الماء عبر درع العدالة."),
    ("2. التعريف (Define)", "تحديد البؤر الحقيقية بدقة (مبيد معلق، سباكة دور، سخان وقت الطبخ)."),
    ("3. التخيل (Ideate)", "توليد حلول غير تقليدية (سبت المُسلّم الذاتي، المسح الوقائي المجمع)."),
    ("4. النمذجة (Prototype)", "تطبيق البوابات الذاتية (?basket=1, ?verify=1, ?ideas=1) بواجهة لمس واحدة."),
    ("5. الاختبار (Test)", "قياس رضا السكان (NPS) ومؤشرات الالتزام وتحسين النظام باستمرار (Kaizen)."),
]

# ------------------------------------------------------------------------------
# [الفصل 10 - الوحدة 3]: محفزات التفكير الجانبي والعكسي (Lateral & Reverse Thinking)
# ------------------------------------------------------------------------------
LATERAL_PROVOCATIONS = [
    "🔄 عكس الافتراضات: ماذا لو كافأنا الغرف الملتزمة بأوسمة شرف بدلاً من الاكتفاء برصد المخالفات؟ (مطبّق في الدور الذهبي!)",
    "🎲 كلمة عشوائية (مطار): في المطار تُصان الطائرة قبل الإقلاع لا بعد العطل — طبّق الصيانة التنبؤية قبل تفاقم البلاغات.",
    "🔙 التفكير العكسي: ابدأ من هدف «صفر بلاغات متأخرة» ← ما الذي يمنع الفني؟ المسافات! الحل: تجميع البلاغات مكانياً حسب الدور.",
    "🌉 استعارة من الطبيعة (خلية النحل): كل نحلة تعرف دورها دون بيروقراطية — بوابات السكان (?basket=1) تحول 90 طالباً لفريق جودة.",
    "⚡ الاستفزاز الإبداعي: «ماذا لو اختفت الغرف المنجزة من الشاشة؟» — ولد من هنا ابتكار الشبكة المتبخرة (Vanishing Grid) لتصفير العبء الذهني!",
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

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

st.set_page_config(
    page_title="سكن جامعة 3 — منظومة الإبداع والابتكار",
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
    ("quick_cmd_feedback", ""),
    ("is_supervisor", False),
    ("sup_pin_fails", 0),
    ("kiosk_confirm_id", ""),
    ("verify_confirm_id", ""),
    ("mindmap_scope", "building"),
    ("selected_hat_idx", 0),
    ("lateral_idx", 0),
]:
    if k not in st.session_state:
        st.session_state[k] = v

active_flr = st.session_state["sel_floor"]
active_rm = st.session_state["sel_room"]
cur_tab = st.session_state["active_tab"]


def _get_secret(key: str, default: str = "") -> str:
    try:
        val = str(st.secrets.get(key, "")).strip()
        return val if val else default
    except Exception:
        return default


SUP_PIN = _get_secret("SUP_PIN", "9900")

is_basket_kiosk = False
is_verify_kiosk = False
is_ideas_kiosk = False
url_sup_key = ""
try:
    is_basket_kiosk = str(st.query_params.get("basket", "")) == "1"
    is_verify_kiosk = str(st.query_params.get("verify", "")) == "1"
    is_ideas_kiosk = str(st.query_params.get("ideas", "")) == "1"
    url_sup_key = str(st.query_params.get("sup", "")).strip()
except Exception:
    pass

if url_sup_key and hmac.compare_digest(url_sup_key, SUP_PIN):
    st.session_state["is_supervisor"] = True
    st.session_state["sup_pin_fails"] = 0

# ==============================================================================
# 2. التصميم البصري المدمج (One-Thumb UX + مريح للعين + هوية إبداعية)
#    [الفصل 6: تحسين بيئة العمل | الفصل 12: التعلم المبتكر عبر الجوال m-Learning]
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
.block-container {{ max-width: 455px !important; width: 100% !important; padding: 0.35rem 0.6rem 2rem 0.6rem !important; margin: 0 auto !important; }}
div[data-testid="stHorizontalBlock"] {{ display: flex !important; flex-direction: row !important; flex-wrap: nowrap !important; gap: 5px !important; width: 100% !important; }}
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {{ flex: 1 1 0% !important; min-width: 0 !important; width: auto !important; }}
div.stButton {{ width: 100% !important; }}
div.stButton > button {{
    height: 52px !important; width: 100% !important; padding: 0 4px !important;
    font-size: 0.98em !important; font-weight: 900 !important; border-radius: 14px !important;
    margin-bottom: 4px !important; background: #161f30 !important; color: #f8fafc !important;
    border: 2px solid rgba(255, 255, 255, 0.14) !important; white-space: nowrap !important;
}}
div.stButton > button:active {{ transform: scale(0.95) !important; }}
div[class*="st-key-nav_"] button {{ height: 44px !important; font-size: 0.84em !important; border-radius: 11px !important; background: #111827 !important; border: 1.5px solid rgba(255, 255, 255, 0.14) !important; }}
div.st-key-nav_{cur_tab} button {{ background: #10b981 !important; color: #022c22 !important; border-color: #10b981 !important; }}
div[class*="st-key-flr_"] button {{ height: 40px !important; font-size: 0.9em !important; border-radius: 11px !important; background: #111827 !important; }}
div.st-key-flr_{active_flr} button {{ background: #0ea5e9 !important; color: #082f49 !important; border-color: #38bdf8 !important; }}
div[class*="st-key-rm_"] button {{ height: 40px !important; font-size: 0.89em !important; border-radius: 11px !important; background: #111827 !important; }}
div.st-key-rm_{active_rm} button {{ border: 3px solid #10b981 !important; background: rgba(16, 185, 129, 0.28) !important; color: #ecfdf5 !important; }}

div.st-key-b_star button {{ height: 58px !important; font-size: 1.18em !important; background: rgba(16, 185, 129, 0.24) !important; border: 2.5px solid #10b981 !important; color: #6ee7b7 !important; }}
div.st-key-btn_batch_clean button {{ height: 43px !important; font-size: 0.91em !important; background: rgba(16, 185, 129, 0.14) !important; border: 1.5px dashed #34d399 !important; color: #a7f3d0 !important; }}
div.st-key-btn_quick_exec button {{ height: 43px !important; font-size: 0.94em !important; background: rgba(56, 189, 248, 0.22) !important; border: 2px solid #38bdf8 !important; color: #e0f2fe !important; }}

div.st-key-b_drop_heater button {{ background: rgba(234, 179, 8, 0.2) !important; border-color: #eab308 !important; color: #fef08a !important; }}
div.st-key-b_heater button, div.st-key-b_clean button, div.st-key-b_both button {{ background: rgba(245, 158, 11, 0.16) !important; border-color: rgba(251, 191, 36, 0.55) !important; color: #fde68a !important; }}
div.st-key-b_pest button {{ height: 48px !important; background: rgba(168, 85, 247, 0.2) !important; border-color: rgba(192, 132, 252, 0.65) !important; color: #e9d5ff !important; }}
div.st-key-m_ac button, div.st-key-m_leak button, div.st-key-m_elec button {{ height: 46px !important; font-size: 0.93em !important; background: rgba(14, 165, 233, 0.16) !important; border-color: rgba(56, 189, 248, 0.5) !important; color: #bae6fd !important; }}
div[class*="st-key-quick_drop_"] button, div[class*="st-key-kiosk_drop_"] button {{ height: 48px !important; background: rgba(234, 179, 8, 0.2) !important; border: 2px solid #eab308 !important; color: #fef08a !important; font-size: 0.96em !important; }}

div.st-key-b_locked button {{ height: 45px !important; font-size: 0.92em !important; background: rgba(148, 163, 184, 0.16) !important; border: 1.5px solid #64748b !important; color: #e2e8f0 !important; }}
div.st-key-btn_undo button {{ height: 45px !important; font-size: 0.92em !important; background: rgba(244, 63, 94, 0.18) !important; border: 1.5px solid #f43f5e !important; color: #fda4af !important; }}
div.st-key-btn_clear_room button {{ height: 45px !important; font-size: 0.92em !important; background: rgba(148, 163, 184, 0.12) !important; border: 1.5px solid #475569 !important; color: #cbd5e1 !important; }}
div.st-key-btn_toggle_hidden button {{ height: 39px !important; font-size: 0.85em !important; background: #111827 !important; border: 1px dashed #475569 !important; color: #94a3b8 !important; }}

div[class*="st-key-deliv_ok_"] button, div[class*="st-key-chk_ok_"] button, div[class*="st-key-drop_ok_"] button, div[class*="st-key-ver_ok_"] button, div[class*="st-key-confirm_"] button, div[class*="st-key-adopt_idea_"] button {{ height: 50px !important; background: rgba(16, 185, 129, 0.24) !important; border: 2px solid #10b981 !important; color: #6ee7b7 !important; font-size: 0.98em !important; }}
div[class*="st-key-deliv_no_"] button, div[class*="st-key-chk_no_"] button, div[class*="st-key-drop_no_"] button, div[class*="st-key-ver_no_"] button, div[class*="st-key-cancel_"] button {{ height: 50px !important; background: rgba(244, 63, 94, 0.18) !important; border: 2px solid rgba(244, 63, 94, 0.6) !important; color: #fda4af !important; font-size: 0.98em !important; }}

.top-bar {{ display: flex; justify-content: space-between; align-items: center; background: #111827; border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px; padding: 7px 11px; margin-bottom: 5px; font-weight: 900; font-size: 0.84em; }}
.gamify-bar {{ display: flex; justify-content: space-between; align-items: center; background: linear-gradient(90deg, rgba(16,185,129,0.16) 0%, rgba(245,158,11,0.16) 100%); border: 1px solid rgba(251, 191, 36, 0.35); border-radius: 10px; padding: 5px 10px; margin-bottom: 5px; font-size: 0.8em; font-weight: 900; color: #fde68a; }}
.radar-bar {{ display: flex; justify-content: space-between; align-items: center; background: rgba(30, 41, 59, 0.65); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; padding: 5px 10px; margin: 4px 0; font-size: 0.82em; font-weight: 800; color: #94a3b8; }}
.floor-header-pill {{ background: #1e293b; border-right: 4px solid #38bdf8; border-radius: 8px; padding: 5px 10px; margin: 8px 0 4px 0; font-size: 0.88em; font-weight: 900; color: #bae6fd; }}
.floor-wait-title {{ font-size: 0.84em; font-weight: 900; color: #fde047; margin: 5px 2px 3px 0; }}
.room-hero {{ background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%); border: 2.5px solid #10b981; border-radius: 16px; padding: 9px 10px; margin: 5px 0 6px 0; text-align: center; }}
.room-hero-shield {{ background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%) !important; border: 2.5px solid #38bdf8 !important; }}
.room-hero-big {{ font-size: 1.36em; font-weight: 900; color: #ecfdf5; }}
.room-hero-sub {{ font-size: 0.85em; color: #a7f3d0; margin-top: 2px; font-weight: 800; }}
.shield-badge {{ display: inline-block; background: rgba(56, 189, 248, 0.2); border: 1px solid #38bdf8; color: #bae6fd; border-radius: 8px; padding: 2px 8px; font-size: 0.78em; margin-top: 4px; font-weight: 900; }}
.shield-alert {{ background: rgba(56, 189, 248, 0.18); border: 2px solid #38bdf8; border-radius: 12px; padding: 9px 11px; margin: 5px 0; font-size: 0.86em; font-weight: 900; color: #e0f2fe; text-align: center; }}
.done-banner {{ background: rgba(16, 185, 129, 0.22); border: 2px solid #34d399; border-radius: 13px; padding: 10px; margin: 5px 0; text-align: center; font-weight: 900; font-size: 0.93em; color: #a7f3d0; }}
.pred-box {{ background: linear-gradient(135deg, #311042 0%, #0f172a 100%); border: 1.5px solid #f59e0b; border-radius: 14px; padding: 11px 13px; margin: 6px 0; font-size: 0.88em; line-height: 1.65; }}
.kaizen-box {{ background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%); border: 1.5px solid #6366f1; border-radius: 14px; padding: 11px 13px; margin: 6px 0; font-size: 0.88em; line-height: 1.65; }}
.green-box {{ background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%); border: 1.5px solid #10b981; border-radius: 14px; padding: 11px 13px; margin: 6px 0; font-size: 0.88em; line-height: 1.65; }}
.mindmap-frame {{ background: radial-gradient(circle at center, #131c31 0%, #090d16 100%); border: 2px solid rgba(56, 189, 248, 0.45); border-radius: 16px; padding: 6px; margin: 6px 0; text-align: center; }}
.task-card {{ background: #111827; border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 13px; padding: 10px 12px; margin-top: 5px; margin-bottom: 4px; font-size: 0.92em; line-height: 1.55; }}
.task-due {{ background: rgba(245, 158, 11, 0.18) !important; border: 2px solid #f59e0b !important; }}
.task-repeat {{ background: rgba(244, 63, 94, 0.16) !important; border: 2px solid rgba(244, 63, 94, 0.6) !important; }}
.task-sla {{ background: rgba(244, 63, 94, 0.24) !important; border: 2.5px solid #f43f5e !important; }}
.task-worker {{ background: rgba(168, 85, 247, 0.15) !important; border: 2px solid rgba(192, 132, 252, 0.55) !important; }}
.task-verify {{ background: rgba(14, 165, 233, 0.16) !important; border: 2px solid #38bdf8 !important; }}
.task-resolved {{ background: rgba(16, 185, 129, 0.14) !important; border: 1.5px solid #10b981 !important; color: #a7f3d0 !important; }}
.wa-btn {{ display: block; background: #10b981 !important; color: #022c22 !important; text-align: center; padding: 15px; border-radius: 15px; font-weight: 900; font-size: 1.06em; text-decoration: none !important; margin: 7px 0; }}
.wa-btn-worker {{ display: block; background: linear-gradient(135deg, #8b5cf6 0%, #0ea5e9 100%) !important; color: #ffffff !important; text-align: center; padding: 15px; border-radius: 15px; font-weight: 900; font-size: 1.06em; text-decoration: none !important; margin: 7px 0; }}
.wa-btn-pred {{ display: block; background: #d97706 !important; color: #ffffff !important; text-align: center; padding: 13px; border-radius: 14px; font-weight: 900; font-size: 0.96em; text-decoration: none !important; margin: 6px 0; }}
.twin-bar {{ display: flex; gap: 3px; margin: 4px 0 6px 0; height: 10px; border-radius: 6px; overflow: hidden; background: #1e293b; padding: 1px; }}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# 3. طبقة البيانات وإدارة المعرفة المؤسسية (SECI Knowledge & Cloud Sync)
#    [الفصل 11: إدارة المعرفة (نوناكا وتاكيوتشي) + الحوسبة السحابية + الأمن]
# ==============================================================================
def get_cloud_config() -> dict:
    sb_url = _get_secret("SUPABASE_URL").rstrip("/")
    sb_key = _get_secret("SUPABASE_KEY")
    if sb_url and sb_key:
        return {"mode": "supabase", "url": sb_url, "key": sb_key}
    return {"mode": "local"}


def cloud_load() -> dict | None:
    cfg = get_cloud_config()
    if cfg["mode"] != "supabase":
        return None
    try:
        endpoint = f"{cfg['url']}/rest/v1/app_state?id=eq.{CLOUD_DOC_ID}&select=payload"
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


def _push_cloud_worker(payload_obj: dict):
    cfg = get_cloud_config()
    if cfg["mode"] != "supabase":
        return
    try:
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
        urllib.request.urlopen(req, timeout=4).read()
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
        # أصول إدارة المعرفة والابتكار المفتوح (الفصل 7 و 11 و 12)
        "ideas_box": chosen.get("ideas_box", []),          # العصف الذهني والابتكار المفتوح
        "knowledge_base": chosen.get("knowledge_base", []), # الذاكرة المؤسسية SECI & AAR
        "nps_scores": chosen.get("nps_scores", []),         # مؤشر رضا السكان NPS
    }


@st.cache_resource
def get_db():
    data = load_db()
    return {
        "lock": threading.Lock(),
        "updated_at": data.get("updated_at", 0),
        "repairs": data["repairs"],
        "followups": data["followups"],
        "history": data["history"],
        "audit_log": data["audit_log"],
        "ideas_box": data["ideas_box"],
        "knowledge_base": data["knowledge_base"],
        "nps_scores": data["nps_scores"],
    }


db = get_db()


def trigger_full_rerun():
    try:
        st.rerun(scope="app")
    except TypeError:
        st.rerun()


def now_str() -> str:
    return datetime.now(KSA_TZ).strftime("%m/%d - %I:%M %p").replace("AM", "ص").replace("PM", "م")


def log_audit_event(action: str, target: str, note: str = "", actor: str = SUPERVISOR_NAME):
    db.setdefault("audit_log", []).append({
        "ts": time.time(),
        "time": now_str(),
        "actor": actor,
        "action": action,
        "target": target,
        "note": note,
    })
    db["audit_log"] = db["audit_log"][-MAX_AUDIT_LOGS:]


def capture_seci_lesson(category: str, lesson: str, seci_mode: str = "التخارج (Externalization)"):
    """[الفصل 8 + الفصل 11]: تحويل المعرفة الضمنية إلى صريحة وحفظها في الذاكرة المؤسسية."""
    entry = {
        "id": uuid.uuid4().hex[:6],
        "time": now_str(),
        "category": category,
        "lesson": lesson,
        "seci_mode": seci_mode,
    }
    db.setdefault("knowledge_base", []).append(entry)
    db["knowledge_base"] = db["knowledge_base"][-60:]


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
        "ideas_box": db.get("ideas_box", []),
        "knowledge_base": db.get("knowledge_base", []),
        "nps_scores": db.get("nps_scores", []),
    }
    try:
        tmp_file = f"{DATA_FILE}.tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp_file, DATA_FILE)
    except Exception:
        pass

    if get_cloud_config()["mode"] == "supabase":
        threading.Thread(target=_push_cloud_worker, args=(payload,), daemon=True).start()


if hasattr(st, "fragment"):
    @st.fragment(run_every=8)
    def live_auto_sync_watcher():
        # [الفصل 2: مرحلة الاحتضان Incubation] معالجة تلقائية في الخلفية دون إرهاق المستخدم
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

        remote = cloud_load()
        if remote and remote.get("updated_at", 0) > db.get("updated_at", 0) + 0.5:
            with db["lock"]:
                db["updated_at"] = remote["updated_at"]
                db["repairs"] = remote.get("repairs", [])
                db["followups"] = remote.get("followups", [])
                db["history"] = remote.get("history", {})
                db["audit_log"] = remote.get("audit_log", [])
                db["ideas_box"] = remote.get("ideas_box", [])
                db["knowledge_base"] = remote.get("knowledge_base", [])
                db["nps_scores"] = remote.get("nps_scores", [])
                changed = True

        if changed:
            trigger_full_rerun()

    live_auto_sync_watcher()


def esc(val: object) -> str:
    return html.escape(str(val or ""))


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
    """
    [الفصل 4: هرم ماسلو (الأمان والفسيولوجيا قبل الانضباط) + الفصل 14: أخلاقيات الذكاء الاصطناعي]
    درع العدالة التفسيري: يمنع تسجيل مخالفة على غرفة لم تُلبَّ حاجاتها الأساسية من صيانة أو مبيد.
    """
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
                log_audit_event("BASKET_RETURN", f["loc"], "تسليم السخان في سبت المُسلّم", actor="الساكن (بوابة ذاتية)")
                capture_seci_lesson("الابتكار الخدمي", f"تعاون ذاتي من {f['loc']} عبر سبت المُسلّم دون احتكاك", "التنشئة الاجتماعية (Socialization)")
                save_db()
                break


def set_ishikawa_cause(item_id: str, cause: str):
    with db["lock"]:
        for f in db["followups"]:
            if f["id"] == item_id:
                f["root_cause"] = "" if cause == "غير محدد" else cause
                log_audit_event("ISHIKAWA_CAUSE", f["loc"], f["root_cause"] or "مسح السبب")
                if f["root_cause"]:
                    capture_seci_lesson("تحليل إيشيكاوا", f"{f['loc']}: {f['detail']} ← السبب: {f['root_cause']}", "التخارج (Externalization)")
                save_db()
                break


# ==============================================================================
# 4. محرك الذكاء التنبؤي والتلعيب والابتكار الأخضر ومؤشرات هيرمان
#    [الفصل 6: التنبؤ بالأعطال | الفصل 12: Gamification | الفصل 14: الابتكار الأخضر]
# ==============================================================================
def compute_insights_and_predictions(followups: list[dict], repairs: list[dict], ideas: list[dict], kb: list[dict], nps_list: list[dict]) -> dict:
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

    flr_plumbing = Counter()
    flr_ac = Counter()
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

    # --------------------------------------------------------------------------
    # [الفصل 12 - الوحدة 1]: محرك التلعيب والتحفيز الرقمي (Gamification XP & Levels)
    # --------------------------------------------------------------------------
    basket_cnt = sum(1 for f in followups if f["state"] == ST_BASKET)
    fixed_cnt = sum(1 for r in repairs if r.get("status") == REP_FIXED)
    xp_points = (len(compliant) * 10) + (basket_cnt * 25) + (fixed_cnt * 20) + (len(ideas) * 30) + (len(kb) * 15)
    if xp_points >= 800:
        level_badge = "🏆 المستوى 5: سكن نموذجي مستدام"
    elif xp_points >= 500:
        level_badge = "💎 المستوى 4: قيادة ابتكارية رشيقة"
    elif xp_points >= 250:
        level_badge = "🚀 المستوى 3: بيئة تعاونية نشطة"
    elif xp_points >= 100:
        level_badge = "🌟 المستوى 2: انطلاقة الجودة"
    else:
        level_badge = "🌱 المستوى 1: التأسيس الذكي"

    # --------------------------------------------------------------------------
    # [الفصل 14 - الوحدة 1]: مؤشرات الابتكار الأخضر والاستدامة (Green Innovation)
    # --------------------------------------------------------------------------
    fixed_leaks = sum(1 for r in repairs if r["item"] == "تهريب خفيف" and r.get("status") in {REP_VERIFY, REP_FIXED})
    open_leaks = sum(1 for r in repairs if r["item"] == "تهريب خفيف" and r.get("status") == REP_OPEN)
    heaters_removed = sum(1 for f in followups if f["cat"] in {"سحب سخان", "سخان ونظافة", "تنزيل سخان"} and f["state"] in {ST_DONE, ST_BASKET})
    water_saved_liters = (fixed_leaks * 450) + (open_leaks * 150)  # تقدير توفير المياه المعالجة مبكراً
    energy_saved_kwh = heaters_removed * 45                        # توفير الطاقة ومنع الأحمال الخطرة
    co2_reduced_kg = round((energy_saved_kwh * 0.65) + (water_saved_liters * 0.001), 1)

    # --------------------------------------------------------------------------
    # [الفصل 6 - الوحدة 3]: مؤشر صافي المروجين لرضا السكان (Net Promoter Score - NPS)
    # --------------------------------------------------------------------------
    if nps_list:
        promoters = sum(1 for s in nps_list if s >= 9)
        detractors = sum(1 for s in nps_list if s <= 6)
        nps_value = round(((promoters - detractors) / len(nps_list)) * 100)
    else:
        nps_value = None

    return {
        "checked_count": len(checked),
        "coverage_pct": coverage_pct,
        "compliance_pct": compliance_pct,
        "golden_floor": golden_floor,
        "hotspot_floor": hotspot_floor,
        "chronic_rooms": chronic,
        "sla_breaches": len(sla_breached_reps) + len(sla_breached_pests),
        "predictive_alert": predictive_alert,
        "xp_points": xp_points,
        "level_badge": level_badge,
        "water_saved_liters": water_saved_liters,
        "energy_saved_kwh": energy_saved_kwh,
        "co2_reduced_kg": co2_reduced_kg,
        "nps_value": nps_value,
        "ideas_count": len(ideas),
        "kb_count": len(kb),
    }


# ==============================================================================
# 5. مولّد الخريطة الذهنية الشعاعية الحية (Tony Buzan Radial Mind Map SVG)
#    [الفصل 10 - الوحدة 2: مبادئ تصميم الخرائط الذهنية الفعالة والألوان والرموز]
# ==============================================================================
def render_buzan_mind_map_svg(scope: str, active_rm: str, room_idx: dict, kpi: dict, open_reps: list[dict], pending_checks: list[dict]) -> str:
    """
    يبني خريطة ذهنية شعاعية تفاعلية وفق قواعد توني بوزان (Tony Buzan):
    1. مركز قوي مشع في المنتصف.
    2. 6 فروع رئيسية سميكة ومنحنية بألوان ذات دلالة نفسية (أخضر للنمو، أزرق للاستقرار، أحمر للأولويات...).
    3. كلمات مفتاحية مركزة + رموز وأيقونات + تدرج السماكة + توزيع متوازن 360 درجة.
    """
    if scope == "room":
        rc = short_room(active_rm)
        info = room_idx.get(rc, {"f": None, "r": []})
        f_obj = info["f"]
        r_list = info["r"]
        shield_r = get_justice_shield_reasons(rc, room_idx)
        flr_name = FLOORS[rc[0]]["name"] if len(rc) >= 3 and rc[0] in FLOORS else "السكن"
        hist_hits = sum(v for k, v in db["history"].items() if k.startswith(f"غرفة {rc}"))

        center_title = f"غرفة {rc}"
        center_sub = flr_name
        branches = [
            {
                "angle": 270, "color": "#10b981", "title": "🌟 الحالة الحالية",
                "leaves": [f_obj["state"][:18] if f_obj else "لم تُفحص بعد", f"سجل التاريخ: {hist_hits} مرة"],
            },
            {
                "angle": 330, "color": "#38bdf8", "title": "🛡️ درع العدالة",
                "leaves": ["مفعّل (محمية)" if shield_r else "غير مفعّل (متاحة)", shield_r[0][:18] if shield_r else "لا توجد عوائق"],
            },
            {
                "angle": 30, "color": "#fb7185", "title": "🛠️ الصيانة",
                "leaves": [f"{len(r_list)} بلاغ مفتوح", r_list[0]["item"][:18] if r_list else "جميع الأنظمة سليمة"],
            },
            {
                "angle": 90, "color": "#c084fc", "title": "🔮 التنبؤ والوقاية",
                "leaves": ["فحص صوبر ومكيف", "تذكير دورة 3 أيام"],
            },
            {
                "angle": 150, "color": "#34d399", "title": "🌱 الأثر الأخضر",
                "leaves": ["توفير مياه وطاقة", "بيئة سكنية آمنة"],
            },
            {
                "angle": 210, "color": "#fbbf24", "title": "🧠 التحليل المعرفي",
                "leaves": [f_obj.get("root_cause", "لا يوجد سبب جذري")[:18] if f_obj else "جاهزة للتقييم", "نموذج هيرمان متوازن"],
            },
        ]
    else:
        center_title = LOCATION_TAG
        center_sub = f"{TOTAL_ROOMS} غرفة • {kpi['coverage_pct']}%"
        branches = [
            {
                "angle": 270, "color": "#10b981", "title": "🌟 النمو والالتزام",
                "leaves": [f"الالتزام: {kpi['compliance_pct']}%", kpi["golden_floor"][:19] if kpi["golden_floor"] else "بناء الأدوار الذهبية"],
            },
            {
                "angle": 330, "color": "#38bdf8", "title": "📋 التنظيم والعمليات",
                "leaves": [f"التغطية: {kpi['checked_count']}/{TOTAL_ROOMS}", f"صيانة مفتوحة: {len(open_reps)}"],
            },
            {
                "angle": 30, "color": "#fb7185", "title": "🚨 الأولويات والمخاطر",
                "leaves": [f"تجاوز 48س: {kpi['sla_breaches']}", f"مراجعة: {len(pending_checks)} غرفة"],
            },
            {
                "angle": 90, "color": "#c084fc", "title": "🔮 التنبؤ (80/20)",
                "leaves": [kpi["predictive_alert"]["title"][:19] if kpi["predictive_alert"] else "لا بؤر حرجة حالياً", "صيانة استباقية"],
            },
            {
                "angle": 150, "color": "#34d399", "title": "🌱 الابتكار الأخضر",
                "leaves": [f"مياه: {kpi['water_saved_liters']} لتر", f"طاقة: {kpi['energy_saved_kwh']} ك.و.س"],
            },
            {
                "angle": 210, "color": "#fbbf24", "title": "💡 المعرفة والتلعيب",
                "leaves": [f"نقاط XP: {kpi['xp_points']}", f"أفكار: {kpi['ideas_count']} | معرفة: {kpi['kb_count']}"],
            },
        ]

    cx, cy = 350, 270
    r1 = 152
    svg_parts = [
        '<svg viewBox="0 0 700 540" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;font-family:Cairo,sans-serif;">',
        '<defs><radialGradient id="hubGrad" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#10b981"/><stop offset="100%" stop-color="#064e3b"/></radialGradient></defs>',
    ]

    # رسم الفروع الرئيسية السميكة والفرعية الرشيقة (تدرج السماكة حسب بوزان)
    for br in branches:
        rad = math.radians(br["angle"])
        bx = cx + r1 * math.cos(rad)
        by = cy + r1 * math.sin(rad)
        col = br["color"]

        # منحنى بيزييه عضوي من المركز إلى العقدة الرئيسية
        ctrl_x = (cx + bx) / 2 + (18 * math.sin(rad))
        ctrl_y = (cy + by) / 2 - (18 * math.cos(rad))
        svg_parts.append(
            f'<path d="M {cx} {cy} Q {ctrl_x:.1f} {ctrl_y:.1f} {bx:.1f} {by:.1f}" '
            f'stroke="{col}" stroke-width="6.5" fill="none" stroke-linecap="round" opacity="0.92"/>'
        )

        # الفروع الثانوية (Twigs) للكلمات المفتاحية
        for idx_l, leaf_txt in enumerate(br["leaves"]):
            offset_deg = -22 if idx_l == 0 else 22
            l_rad = math.radians(br["angle"] + offset_deg)
            r2 = 108 if br["angle"] in (270, 90) else 102
            lx = bx + r2 * math.cos(l_rad)
            ly = by + r2 * math.sin(l_rad)
            lx = max(72, min(628, lx))
            ly = max(32, min(508, ly))

            svg_parts.append(
                f'<path d="M {bx:.1f} {by:.1f} Q {(bx+lx)/2:.1f} {by:.1f} {lx:.1f} {ly:.1f}" '
                f'stroke="{col}" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="0.78"/>'
            )
            # كبسولة الكلمة المفتاحية الفرعية
            svg_parts.append(
                f'<rect x="{lx - 66:.1f}" y="{ly - 14:.1f}" width="132" height="28" rx="9" '
                f'fill="#111827" stroke="{col}" stroke-width="1.5"/>'
            )
            svg_parts.append(
                f'<text x="{lx:.1f}" y="{ly + 4:.1f}" fill="#f8fafc" font-size="11.5" font-weight="800" text-anchor="middle">{esc(leaf_txt)}</text>'
            )

        # كبسولة الفرع الرئيسي
        svg_parts.append(
            f'<rect x="{bx - 74:.1f}" y="{by - 18:.1f}" width="148" height="36" rx="12" '
            f'fill="#0f172a" stroke="{col}" stroke-width="2.5"/>'
        )
        svg_parts.append(
            f'<text x="{bx:.1f}" y="{by + 5:.1f}" fill="{col}" font-size="13" font-weight="900" text-anchor="middle">{esc(br["title"])}</text>'
        )

    # المركز المشع القوي (Central Hub)
    svg_parts.append(f'<circle cx="{cx}" cy="{cy}" r="58" fill="url(#hubGrad)" stroke="#6ee7b7" stroke-width="3.5"/>')
    svg_parts.append(f'<text x="{cx}" y="{cy - 4}" fill="#ffffff" font-size="15" font-weight="900" text-anchor="middle">{esc(center_title)}</text>')
    svg_parts.append(f'<text x="{cx}" y="{cy + 16}" fill="#a7f3d0" font-size="11.5" font-weight="800" text-anchor="middle">{esc(center_sub)}</text>')
    svg_parts.append("</svg>")
    return "".join(svg_parts)


# ==============================================================================
# بوابة 1: «سَبَت المُسَلَّم» الذاتي (?basket=1) — الابتكار الجذري والتعزيز السلوكي
# ==============================================================================
if is_basket_kiosk:
    waiting_list = [f for f in db["followups"] if f["state"] == ST_COOKING]
    basket_done_count = sum(1 for f in db["followups"] if f["state"] == ST_BASKET)
    st.markdown(
        f"""
        <div class="room-hero">
            <div class="room-hero-big">📥 سَبَت المُسَلَّم — {esc(LOCATION_TAG)}</div>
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
        st.markdown(f'<div class="done-banner">{esc(st.session_state.pop("kiosk_done_msg"))}</div>', unsafe_allow_html=True)

    if not waiting_list:
        st.markdown('<div class="task-card" style="text-align:center;">لا توجد سخانات مطلوبة للتسليم حالياً ✅</div>', unsafe_allow_html=True)
    else:
        for item in waiting_list:
            if st.session_state.get("kiosk_confirm_id") == item["id"]:
                st.markdown(
                    f'<div class="task-card task-due" style="text-align:center;">⚠️ تأكيد: هل وضعت سخان <b>{esc(item["loc"])}</b> داخل السبت؟</div>',
                    unsafe_allow_html=True,
                )
                kc1, kc2 = st.columns(2)
                with kc1:
                    if st.button("✅ نعم، أؤكد التسليم", key=f"confirm_kiosk_{item['id']}", use_container_width=True):
                        mark_heater_in_basket(item["id"])
                        st.session_state["kiosk_confirm_id"] = ""
                        st.session_state["kiosk_done_msg"] = f"🌟 بطل يا راعي {item['loc']}! تم توثيق تسليمك تلقائياً (+25 نقطة تعاون)."
                        st.rerun()
                with kc2:
                    if st.button("❌ إلغاء", key=f"cancel_kiosk_{item['id']}", use_container_width=True):
                        st.session_state["kiosk_confirm_id"] = ""
                        st.rerun()
            else:
                if st.button(f"📥 {item['loc']} — حطيت السخان في السبت ✅", key=f"kiosk_drop_{item['id']}", use_container_width=True):
                    st.session_state["kiosk_confirm_id"] = item["id"]
                    st.rerun()
    st.stop()

# ==============================================================================
# بوابة 2: إغلاق الحلقة من طرف الساكن (?verify=1) — الابتكار الخدمي وTQM
# ==============================================================================
if is_verify_kiosk:
    verify_list = [r for r in db["repairs"] if r.get("status") == REP_VERIFY]
    st.markdown(
        f"""
        <div class="room-hero room-hero-shield">
            <div class="room-hero-big">👍 تأكيد جودة الصيانة — {esc(LOCATION_TAG)}</div>
            <div class="room-hero-sub">المس غرفتك وأكّد لنا إذا العطل تصلّح تماماً أو لا زال يحتاج متابعة</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.get("verify_done_msg"):
        st.markdown(f'<div class="done-banner">{esc(st.session_state.pop("verify_done_msg"))}</div>', unsafe_allow_html=True)

    if not verify_list:
        st.markdown('<div class="task-card" style="text-align:center;">لا توجد طلبات صيانة بانتظار التأكيد حالياً ✅</div>', unsafe_allow_html=True)
    else:
        for rep in verify_list:
            emo = MAINT_EMOJI.get(rep["item"], "🛠️")
            st.markdown(f"<div class='task-card task-verify'><b>{emo} {esc(rep['loc'])}</b> — {esc(rep['item'])}</div>", unsafe_allow_html=True)
            v1, v2 = st.columns(2)
            with v1:
                if st.button("👍 ضبط 100%", key=f"ver_ok_{rep['id']}", use_container_width=True):
                    with db["lock"]:
                        rep["status"] = REP_FIXED
                        rep["closed"] = now_str()
                        log_audit_event("RESIDENT_VERIFIED_OK", rep["loc"], f"تأكيد الساكن: {rep['item']}", actor="الساكن (بوابة التحقق)")
                        capture_seci_lesson("إغلاق الجودة (TQM)", f"تم إصلاح {rep['item']} في {rep['loc']} بتأكيد الساكن 100%", "الاستيعاب (Internalization)")
                        save_db()
                    st.session_state["verify_done_msg"] = f"🌟 شكراً يا راعي {rep['loc']}! تم إغلاق البلاغ بنجاح."
                    st.rerun()
            with v2:
                if st.button("👎 لا زال عطلان", key=f"ver_no_{rep['id']}", use_container_width=True):
                    with db["lock"]:
                        rep["status"] = REP_OPEN
                        rep["repeat"] = rep.get("repeat", 1) + 1
                        rep["ts"] = time.time()
                        log_audit_event("RESIDENT_REJECTED", rep["loc"], f"إعادة فتح بلاغ: {rep['item']}", actor="الساكن (بوابة التحقق)")
                        save_db()
                    st.session_state["verify_done_msg"] = f"🛠️ أبشر! أعدنا فتح البلاغ لـ {rep['loc']} كأولوية عاجلة."
                    st.rerun()
    st.stop()

# ==============================================================================
# بوابة 3: الابتكار المفتوح والعصف الذهني الجماعي (?ideas=1)
#          [الفصل 7: الابتكار المفتوح | الفصل 10: العصف الذهني وتأجيل النقد | الفصل 6: NPS]
# ==============================================================================
if is_ideas_kiosk:
    st.markdown(
        f"""
        <div class="room-hero">
            <div class="room-hero-big">💡 بوابة الابتكار المفتوح — {esc(LOCATION_TAG)}</div>
            <div class="room-hero-sub">شارك فكرتك بحرية لتطوير السكن (قاعدة أوزبورن: لا نقد للأفكار، كل فكرة مرحب بها 🌟)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.get("idea_done_msg"):
        st.markdown(f'<div class="done-banner">{esc(st.session_state.pop("idea_done_msg"))}</div>', unsafe_allow_html=True)

    idea_rm = st.text_input("رقم غرفتك (اختياري):", max_chars=3, placeholder="مثلاً: 305")
    idea_txt = st.text_area("فكرتك الإبداعية لتحسين السكن أو البيئة:", max_chars=220, placeholder="اكتب أي مقترح لتحسين النظافة، الصيانة، أو الخدمات...")
    nps_val = st.slider("📊 تقييمك العام لجودة السكن (مؤشر NPS من 0 إلى 10):", 0, 10, 9)

    if st.button("🚀 أرسل فكرتي وتقييمي", key="submit_open_idea", use_container_width=True):
        clean_idea = str(idea_txt).strip()
        with db["lock"]:
            db.setdefault("nps_scores", []).append(int(nps_val))
            db["nps_scores"] = db["nps_scores"][-200:]
            if clean_idea:
                db.setdefault("ideas_box", []).append({
                    "id": uuid.uuid4().hex[:7],
                    "room": short_room(idea_rm) or "مشارك",
                    "text": clean_idea,
                    "votes": 1,
                    "adopted": False,
                    "time": now_str(),
                })
                db["ideas_box"] = db["ideas_box"][-80:]
                log_audit_event("OPEN_INNOVATION_IDEA", short_room(idea_rm) or "ساكن", clean_idea[:40], actor="الساكن (بوابة الابتكار)")
            save_db()
        st.session_state["idea_done_msg"] = "🌟 شكراً لإبداعك! تم تسجيل مشاركتك في بنك أفكار السكن."
        st.rerun()

    existing_ideas = list(reversed(db.get("ideas_box", [])))
    if existing_ideas:
        st.markdown("##### 🧠 أفكار السكان المطروحة (صوّت للفكرة الأجمل):")
        for id_item in existing_ideas[:12]:
            status_tag = " ✅ (معتمدة للتنفيذ)" if id_item.get("adopted") else ""
            st.markdown(
                f"<div class='task-card'><b>💡 {esc(id_item['text'])}</b>{status_tag}<br>"
                f"<small style='color:#94a3b8;'>غرفة {esc(id_item['room'])} • 👍 {id_item.get('votes', 1)} صوت</small></div>",
                unsafe_allow_html=True,
            )
            if st.button(f"👍 أدعم الفكرة ({id_item.get('votes', 1)})", key=f"vote_idea_{id_item['id']}", use_container_width=True):
                with db["lock"]:
                    id_item["votes"] = id_item.get("votes", 1) + 1
                    save_db()
                st.rerun()
    st.stop()

# ==============================================================================
# بوابة الحماية الأمنية للمشرف (Access Control + Brute-Force Protection)
# ==============================================================================
if not st.session_state.get("is_supervisor", False):
    st.markdown(
        f"""
        <div class="room-hero room-hero-shield">
            <div class="room-hero-big">🏢 {esc(LOCATION_TAG)}</div>
            <div class="room-hero-sub">منظومة الإبداع والابتكار الذكية — محمية بنظام الحوكمة الرقمية 🔒</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="task-card">
            <b>👋 بوابات الخدمة الذاتية للسكان:</b><br>
            • لتسليم سخان في <b>سَبَت المُسلَّم</b> أضف <code>?basket=1</code> للرابط.<br>
            • لتأكيد إصلاح <b>صيانة غرفتك</b> أضف <code>?verify=1</code> للرابط.<br>
            • لطرح فكرة في <b>الابتكار المفتوح</b> أضف <code>?ideas=1</code> للرابط.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("##### 🔐 دخول المشرف الميداني")
    fails = st.session_state.get("sup_pin_fails", 0)
    if fails >= MAX_PIN_ATTEMPTS:
        st.error("🔒 تم قفل الدخول مؤقتاً لتجاوز المحاولات المسموحة.")
        st.stop()

    pin_in = st.text_input("رمز المشرف السري:", type="password", max_chars=8, placeholder="أدخل رمز المشرف")
    if st.button("🔓 فتح لوحة الإشراف", use_container_width=True):
        if hmac.compare_digest(str(pin_in).strip(), SUP_PIN):
            st.session_state["is_supervisor"] = True
            st.session_state["sup_pin_fails"] = 0
            st.rerun()
        else:
            st.session_state["sup_pin_fails"] = fails + 1
            with db["lock"]:
                log_audit_event("SECURITY_FAILED_PIN", "لوحة المشرف", f"محاولة دخول خاطئة ({st.session_state['sup_pin_fails']}/{MAX_PIN_ATTEMPTS})", actor="غير مصرح")
                save_db()
            st.error(f"الرمز غير صحيح (المحاولة {st.session_state['sup_pin_fails']}/{MAX_PIN_ATTEMPTS})")
    st.stop()


# ==============================================================================
# 6. دوال التجميع والرسائل والتنقل الذكي والإدخال الصوتي/النصي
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
        f"📊 *المؤشرات:* التغطية *{kpi['checked_count']}/{TOTAL_ROOMS}* ({kpi['coverage_pct']}%) | الالتزام: *{kpi['compliance_pct']}%* | نقاط الابتكار: *{kpi['xp_points']} XP*",
        f"🌱 *الاستدامة الخضراء:* توفير ~*{kpi['water_saved_liters']}* لتر مياه | ~*{kpi['energy_saved_kwh']}* ك.و.س طاقة",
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
    """[الفصل 1 + الفصل 8]: المخاطرة المحسوبة والتجريب الآمن مع التراجع المتعدد."""
    stack = st.session_state.setdefault("undo_stack", [])
    stack.append(action_obj)
    if len(stack) > 30:
        stack.pop(0)


# ==============================================================================
# 7. دوال التسجيل المحصّنة + محرك الطلاقة اللفظية (Fluency Voice/Text Parser)
# ==============================================================================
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
                    f"🛡️ درع العدالة التفسيري (Explainable AI) منع تسجيل «{label}» على {loc}: "
                    f"وفق هرم ماسلو، لا يُطالب الساكن بالانضباط قبل تلبية حاجات الأمان والصيانة ({' + '.join(shield_reasons)})."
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
    """[الفصل 2: الطلاقة اللفظية والفكرية + معالجة اللغة الطبيعية NLP - الفصل 11]"""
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

    if "خريطة" in txt:
        st.session_state["mindmap_scope"] = "room"
        set_tab("mindmap")
        executed.append("🧠 خريطة ذهنية")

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


# ==============================================================================
# 8. التجهيز اللحظي والشريط العلوي وشريط التلعيب (Gamification & HUD)
# ==============================================================================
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
kpi_data = compute_insights_and_predictions(
    db["followups"],
    db["repairs"],
    db.get("ideas_box", []),
    db.get("knowledge_base", []),
    db.get("nps_scores", []),
)
sync_icon = "☁️" if get_cloud_config()["mode"] == "supabase" else "💾"
sla_badge = f" | 🚨 {kpi_data['sla_breaches']}" if kpi_data["sla_breaches"] > 0 else ""

st.markdown(
    f"""
    <div class="top-bar">
        <span>🏢 {esc(LOCATION_TAG)} ({kpi_data['coverage_pct']}%) {sync_icon} 🔒</span>
        <span>🔍 للمراجعة: {review_total_count}{sla_badge} &nbsp;|&nbsp; ✅ تم: {len(resolved_today)}</span>
    </div>
    <div class="gamify-bar">
        <span>{esc(kpi_data['level_badge'])}</span>
        <span>⚡ {kpi_data['xp_points']} XP</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# شريط التنقل الرباعي الرشيق (4 تبويبات متكاملة)
n_cols = st.columns(4)
n_cols[0].button("1️⃣ الغرف", key="nav_rooms", on_click=set_tab, args=("rooms",), use_container_width=True)
n_cols[1].button(f"2️⃣ المراجعة ({review_total_count})", key="nav_review", on_click=set_tab, args=("review",), use_container_width=True)
n_cols[2].button("3️⃣ الخريطة 🧠", key="nav_mindmap", on_click=set_tab, args=("mindmap",), use_container_width=True)
n_cols[3].button("4️⃣ الابتكار 📲", key="nav_whatsapp", on_click=set_tab, args=("whatsapp",), use_container_width=True)

# ==============================================================================
# الشاشة 1: الشبكة المتبخرة + التوأم الرقمي + الإملاء السريع + درع العدالة
#           [الفصل 1: الابتكار المعماري | الفصل 4: هرم ماسلو | الفصل 6: Digital Twin]
# ==============================================================================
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
        st.markdown(f'<div class="done-banner">{esc(st.session_state.pop("quick_cmd_feedback"))}</div>', unsafe_allow_html=True)

    f_cols = st.columns(6)
    for idx, (f_code, f_info) in enumerate(FLOORS.items()):
        f_cols[idx].button(f_info["short"], key=f"flr_{f_code}", on_click=select_floor, args=(f_code,), use_container_width=True)

    flr_info = FLOORS[active_flr]
    room_count = flr_info["count"]
    all_floor_rooms = [str(int(active_flr) * 100 + i) for i in range(1, room_count + 1)]

    # التوأم الرقمي المصغر للدور (Digital Twin Micro-Visualization - الفصل 6)
    twin_segments = []
    for rm in all_floor_rooms:
        info = room_index.get(rm)
        if not info:
            seg_c = "#334155"  # لم تُفحص
        elif info["r"]:
            seg_c = "#38bdf8"  # صيانة / درع عدالة
        elif info["f"] and info["f"]["state"] in VANISH_STATES:
            seg_c = "#10b981"  # منجزة
        elif info["f"] and info["f"]["state"] == ST_LOCKED:
            seg_c = "#64748b"  # مقفلة
        else:
            seg_c = "#f59e0b"  # ملاحظة متابعة
        twin_segments.append(f'<div style="flex:1;background:{seg_c};"></div>')
    st.markdown(f'<div class="twin-bar" title="التوأم الرقمي للدور">{"".join(twin_segments)}</div>', unsafe_allow_html=True)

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
            f'<div class="done-banner">🎉 {esc(flr_info["name"])} منجز بالكامل ({room_count}/{room_count}) — يعود بيضاء بعد {CLEAN_RESET_DAYS} أيام!</div>',
            unsafe_allow_html=True,
        )

    unvisited_flr = get_unvisited_in_floor(active_flr, room_index)
    locked_flr = get_locked_count_in_floor(active_flr, room_index)
    locked_txt = f" | 🔒 مقفلة: {locked_flr}" if locked_flr > 0 else ""
    st.markdown(
        f"""
        <div class="radar-bar">
            <span>📍 {esc(flr_info['name'])} | ✅ منجزة: {len(hidden_rooms)}/{room_count}</span>
            <span>⚪ متبقي: {len(unvisited_flr)}{locked_txt}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("floor_done_msg") and visible_rooms:
        st.markdown(f'<div class="done-banner">{esc(st.session_state["floor_done_msg"])}</div>', unsafe_allow_html=True)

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
            f'<div class="floor-wait-title">🍳 بانتظار تسليم السخان في {esc(flr_info["name"])} ({len(floor_cooking)}):</div>',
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
        "<div class='shield-badge'>🛡️ درع العدالة (ماسلو + الأخلاقيات) — محمية لحين إغلاق طلب المشغّل</div>"
        if active_shield_reasons
        else ""
    )

    st.markdown(
        f"""
        <div class="{hero_cls}">
            <div class="room-hero-big">🚪 {esc(format_room(active_rm))}</div>
            <div class="room-hero-sub">{esc(rm_status_txt)}</div>
            {shield_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("shield_block_msg"):
        st.markdown(f'<div class="shield-alert">{esc(st.session_state["shield_block_msg"])}</div>', unsafe_allow_html=True)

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

# ==============================================================================
# الشاشة 2: المراجعة المكانية + تحليل الأسباب الخمسة (5 Whys) + إيشيكاوا + AAR
#           [الفصل 5: تحليل المشكلات | الفصل 6: Lean & TQM | الفصل 8: التعلم من الأخطاء]
# ==============================================================================
elif cur_tab == "review":
    if not cooking_heaters and not undelivered_pests and not open_reps and not verify_reps and not pending_checks and not resolved_today:
        st.markdown('<div class="done-banner">🏆 ممتاز! لا توجد غرف تحتاج مراجعة الآن</div>', unsafe_allow_html=True)

    if cooking_heaters:
        st.markdown("##### 🍳 بانتظار وضعه في سبت المُسلّم")
        for dh in sorted(cooking_heaters, key=lambda x: str(x.get("room_code", ""))):
            st.markdown(f"<div class='task-card task-due'><b>🍳 {esc(dh['loc'])}</b> — كان يطبخ (ينزّله في السبت)</div>", unsafe_allow_html=True)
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
            st.markdown(f"<div class='task-card task-verify'><b>{emo} {esc(vr['loc'])}</b> — {esc(vr['item'])} (أفاد المشغّل بالإصلاح)</div>", unsafe_allow_html=True)
            v1, v2 = st.columns(2)
            with v1:
                if st.button("✅ اعتماد الإغلاق", key=f"ver_ok_{vr['id']}", use_container_width=True):
                    with db["lock"]:
                        vr["status"] = REP_FIXED
                        vr["closed"] = now_str()
                        log_audit_event("SUP_VERIFIED_FIX", vr["loc"], vr["item"])
                        capture_seci_lesson("مراجعة ما بعد الإجراء (AAR)", f"إغلاق ناجح لـ {vr['item']} في {vr['loc']}", "التراكم (Combination)")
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
        st.markdown("##### 👷 عند المشغّل (مسار Lean المكاني لتقليل الهدر)")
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
            st.markdown(f"<div class='{card_c}'><b>🪲 {esc(p['loc'])}</b> — دواء حشرات{sla_line}</div>", unsafe_allow_html=True)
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
            st.markdown(f"<div class='{card_c}'><b>{emo} {esc(r['loc'])}</b> — {esc(r['item'])}{rep_tag}{sla_line}</div>", unsafe_allow_html=True)
            if rep_cnt >= 2 and r["item"] in FIVE_WHYS_TEMPLATES:
                with st.expander(f"🔎 تحليل الأسباب الخمسة (5 Whys) لتكرار عطل {r['item']}"):
                    st.caption(FIVE_WHYS_TEMPLATES[r["item"]])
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
                st.markdown(f"<div class='floor-header-pill'>📍 {esc(FLOORS[flr_code]['name'])}</div>", unsafe_allow_html=True)
                last_flr_shown = flr_code

            d_passed, cnt = days_since(f.get("ts", 0)), f.get("count", 1)
            is_due, is_rep = (d_passed >= CHECK_CYCLE_DAYS), (f.get("not_done") or cnt >= 2)
            card_cls = "task-card task-repeat" if is_rep else ("task-card task-due" if is_due else "task-card")
            age_badge = f"🔔 مرّ {d_passed} أيام (راجع الآن)" if is_due else f"⏳ مرّ {d_passed} يوم"
            attempt_badge = f" • ❗ مرّة {cnt}" if cnt > 1 else ""

            st.markdown(
                f"<div class='{card_cls}'><b>{esc(f['loc'])}</b> — {esc(f['detail'])}{attempt_badge}<br>"
                f"<small style='color:#fbbf24;'>{age_badge}</small></div>",
                unsafe_allow_html=True,
            )

            if is_rep:
                cur_c = f.get("root_cause", "") or "غير محدد"
                idx_c = ROOT_CAUSES_ISHIKAWA.index(cur_c) if cur_c in ROOT_CAUSES_ISHIKAWA else 0
                chosen_c = st.selectbox(
                    "السبب الجذري (إيشيكاوا):",
                    ROOT_CAUSES_ISHIKAWA,
                    index=idx_c,
                    key=f"sel_rc_{f['id']}",
                    label_visibility="collapsed",
                )
                if chosen_c != cur_c:
                    set_ishikawa_cause(f["id"], chosen_c)
                    st.rerun()
                if f["cat"] in FIVE_WHYS_TEMPLATES:
                    with st.expander("🔎 سلسلة الأسباب الخمسة (5 Whys) واللوم الذكي"):
                        st.caption(FIVE_WHYS_TEMPLATES[f["cat"]])

            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ تم (ضبطت)", key=f"chk_ok_{f['id']}", use_container_width=True):
                    with db["lock"]:
                        f["state"], f["ts"], f["checked_at"], f["not_done"] = ST_DONE, time.time(), now_str(), False
                        log_audit_event("CHECK_RESOLVED", f["loc"], f["detail"])
                        capture_seci_lesson("تعزيز سلوكي إيجابي", f"التزام {f['loc']} بعد المتابعة الودية ({f['detail']})", "الاستيعاب (Internalization)")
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
            st.markdown(f"<div class='task-card task-resolved'>✅ <b>{esc(res['loc'])}</b> — {esc(res['detail'])} ({esc(res['state'])})</div>", unsafe_allow_html=True)

# ==============================================================================
# الشاشة 3: الخريطة الذهنية التفاعلية (Tony Buzan) + استوديو التفكير الإبداعي
#           [الفصل 2: التفكير الجانبي وهيرمان | الفصل 9: القبعات الست | الفصل 10: خرائط العقل]
# ==============================================================================
elif cur_tab == "mindmap":
    st.markdown("##### 🧠 الخريطة الذهنية التفاعلية (نموذج توني بوزان)")
    mm1, mm2 = st.columns(2)
    with mm1:
        if st.button("🏢 خريطة السكن (90 غرفة)", key="mm_scope_bld", use_container_width=True):
            st.session_state["mindmap_scope"] = "building"
            st.rerun()
    with mm2:
        if st.button(f"🚪 خريطة غرفة {active_rm}", key="mm_scope_rm", use_container_width=True):
            st.session_state["mindmap_scope"] = "room"
            st.rerun()

    cur_scope = st.session_state.get("mindmap_scope", "building")
    svg_code = render_buzan_mind_map_svg(cur_scope, active_rm, room_index, kpi_data, open_reps, pending_checks)
    st.markdown(f'<div class="mindmap-frame">{svg_code}</div>', unsafe_allow_html=True)

    # 1. التفكير الجانبي والعكسي (الفصل 2 - الوحدة 1 + الفصل 10 - الوحدة 3)
    st.markdown("##### 💡 محفز التفكير الجانبي والعكسي (دي بونو)")
    lat_i = st.session_state.get("lateral_idx", 0) % len(LATERAL_PROVOCATIONS)
    st.markdown(f'<div class="pred-box">{esc(LATERAL_PROVOCATIONS[lat_i])}</div>', unsafe_allow_html=True)
    if st.button("🎲 ولّد زاوية تفكير جانبية جديدة", key="btn_next_lateral", use_container_width=True):
        st.session_state["lateral_idx"] = (lat_i + 1) % len(LATERAL_PROVOCATIONS)
        st.rerun()

    # 2. قبعات التفكير الست لتحليل أي تحدٍ في السكن (الفصل 9 - الوحدة 2)
    st.markdown("##### 🎩 قبعات التفكير الست (إدارة التنوع واتخاذ القرار)")
    hat_cols = st.columns(6)
    hat_emojis = ["🤍", "❤️", "🖤", "💛", "💚", "💙"]
    for h_i, h_emo in enumerate(hat_emojis):
        if hat_cols[h_i].button(h_emo, key=f"hat_btn_{h_i}", use_container_width=True):
            st.session_state["selected_hat_idx"] = h_i
            st.rerun()

    sel_hat = SIX_THINKING_HATS[st.session_state.get("selected_hat_idx", 0)]
    st.markdown(
        f"""
        <div class="task-card" style="background:{sel_hat['bg']};border:1.5px solid {sel_hat['color']};">
            <b style="color:{sel_hat['color']};">{esc(sel_hat['hat'])}</b><br>
            {esc(sel_hat['focus'])}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3. نموذج التفكير التصميمي (Design Thinking) وتحليل SWOT الحي (الفصل 5 + الفصل 12)
    with st.expander("🎨 مراحل التفكير التصميمي (Design Thinking) في السكن"):
        for st_title, st_desc in DESIGN_THINKING_STAGES:
            st.markdown(f"**{st_title}:** {st_desc}")

    with st.expander("🧭 تحليل SWOT الحي للوضع التشغيلي للسكن"):
        st.markdown(
            f"""
            - **💪 نقاط القوة (Strengths):** تغطية لحظية **{kpi_data['coverage_pct']}%**، درع العدالة، وبوابات خدمة ذاتية.
            - **⚠️ نقاط الضعف (Weaknesses):** {len(kpi_data['chronic_rooms'])} غرف متكررة تحتاج معالجة جذرية.
            - **🌟 الفرص (Opportunities):** {kpi_data['ideas_count']} فكرة إبداعية من السكان + الصيانة الوقائية المجمعة.
            - **🚨 التهديدات (Threats):** {kpi_data['sla_breaches']} بلاغ متجاوز لـ 48 ساعة يتطلب تصعيداً فورياً.
            """
        )

# ==============================================================================
# الشاشة 4: الابتكار الأخضر + إدارة المعرفة SECI + هيرمان + واتساب
#           [الفصل 2: هيرمان | الفصل 7: مؤشرات الابتكار | الفصل 11: SECI | الفصل 14: الابتكار الأخضر]
# ==============================================================================
elif cur_tab == "whatsapp":
    sup_label = SUPERVISOR_NAME.strip() or "فارس العصيمي"

    pred = kpi_data.get("predictive_alert")
    if pred:
        st.markdown(
            f"""
            <div class="pred-box">
                <b>🔮 تنبيه الصيانة الوقائية (باريتو 80/20):</b><br>
                • <b>البؤرة:</b> {esc(pred['title'])}<br>
                • <b>التوصية:</b> {esc(pred['action'])}<br>
                • <b>الجدوى:</b> <span style="color:#6ee7b7;">{esc(pred['math'])}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(f'<a href="{wa_app_url(pred["wa_script"])}" class="wa-btn-pred">🔧 أرسل خطة المسح الوقائي للمهندس 📲</a>', unsafe_allow_html=True)

    # بطاقة الابتكار الأخضر والاستدامة (الفصل 14 - الوحدة 1)
    st.markdown(
        f"""
        <div class="green-box">
            <b>🌱 أثر الابتكار الأخضر والاستدامة البيئية:</b><br>
            • 💧 <b>وفورات المياه:</b> ~<b>{kpi_data['water_saved_liters']}</b> لتر (منع هدر السيفونات)<br>
            • ⚡ <b>وفورات الطاقة:</b> ~<b>{kpi_data['energy_saved_kwh']}</b> كيلوواط/ساعة (إزالة السخانات المخالفة)<br>
            • 🌍 <b>خفض الانبعاثات:</b> ~<b>{kpi_data['co2_reduced_kg']}</b> كجم CO₂
        </div>
        """,
        unsafe_allow_html=True,
    )

    golden_line = f"<br>🏆 <b>الدور الذهبي:</b> {esc(kpi_data['golden_floor'])}" if kpi_data["golden_floor"] else ""
    hotspot_line = f"<br>🎯 <b>بؤرة التركيز:</b> {esc(kpi_data['hotspot_floor'])}" if kpi_data["hotspot_floor"] else ""
    sla_line = f"<br>🚨 <b>تجاوز +48س:</b> {kpi_data['sla_breaches']} بلاغ" if kpi_data["sla_breaches"] > 0 else ""
    nps_line = f"<br>😊 <b>مؤشر رضا السكان (NPS):</b> {kpi_data['nps_value']}%" if kpi_data["nps_value"] is not None else ""

    st.markdown(
        f"""
        <div class="kaizen-box">
            <b>📊 مؤشرات الأداء الابتكاري (Input & Output KPIs):</b><br>
            • التغطية: <b>{kpi_data['checked_count']}/{TOTAL_ROOMS}</b> ({kpi_data['coverage_pct']}%) | الالتزام: <b>{kpi_data['compliance_pct']}%</b><br>
            • مخرجات الابتكار: <b>{kpi_data['ideas_count']}</b> فكرة | <b>{kpi_data['kb_count']}</b> درس معرفي موثق
            {golden_line}{hotspot_line}{sla_line}{nps_line}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if worker_basket_count > 0:
        op_msg = build_operator_whatsapp(undelivered_pests, open_reps)
        st.markdown(f'<a href="{wa_app_url(op_msg)}" class="wa-btn-worker">👷 1. أرسل طلبات المشغّل ({worker_basket_count}) 📲</a>', unsafe_allow_html=True)

    sup_msg = build_supervisor_whatsapp(db["followups"], open_reps, fixed_reps, sup_label, kpi_data)
    st.markdown(f'<a href="{wa_app_url(sup_msg)}" class="wa-btn">📋 2. أرسل التقرير الشامل للإدارة 📲</a>', unsafe_allow_html=True)

    # صندوق الأفكار والابتكار المفتوح (الفصل 7 و 10)
    with st.expander(f"💡 أفكار السكان والعصف الذهني ({len(db.get('ideas_box', []))})"):
        ideas_list = list(reversed(db.get("ideas_box", [])))
        if not ideas_list:
            st.caption("لا توجد أفكار مرسلة بعد — شارك رابط ?ideas=1 مع السكان لتفعيل الابتكار المفتوح.")
        else:
            for id_obj in ideas_list[:10]:
                adopted_badge = " ✅ معتمدة" if id_obj.get("adopted") else ""
                st.markdown(f"• **{esc(id_obj['text'])}** (غرفة {esc(id_obj['room'])} • 👍 {id_obj.get('votes', 1)}){adopted_badge}")
                if not id_obj.get("adopted"):
                    if st.button("🚀 اعتماد الفكرة للتنفيذ", key=f"adopt_idea_{id_obj['id']}", use_container_width=True):
                        with db["lock"]:
                            id_obj["adopted"] = True
                            log_audit_event("ADOPT_IDEA", f"غرفة {id_obj['room']}", id_obj["text"][:40])
                            capture_seci_lesson("الابتكار المفتوح", f"اعتماد فكرة السكان: {id_obj['text']}", "التراكم (Combination)")
                            save_db()
                        st.rerun()

    # بنك إدارة المعرفة المؤسسية SECI (الفصل 11: نوناكا وتاكيوتشي)
    with st.expander(f"📚 بنك المعرفة والذاكرة المؤسسية SECI ({len(db.get('knowledge_base', []))})"):
        kb_items = list(reversed(db.get("knowledge_base", [])[-10:]))
        if not kb_items:
            st.caption("سيتم بناء الذاكرة المعرفية تلقائياً مع كل معالجة ميدانية أو تحليل سبب جذري.")
        else:
            for kb_it in kb_items:
                st.caption(f"• `{kb_it['time']}` **[{kb_it['seci_mode']}]** {kb_it['category']}: {kb_it['lesson']}")

    # توازن الدماغ الكلي هيرمان (الفصل 2 - الوحدة 2)
    with st.expander("🧠 توازن نظام الإدارة وفق نموذج هيرمان الرباعي (HBDI)"):
        for q_key, q_info in HERMANN_QUADRANTS.items():
            st.markdown(f"**{q_info['icon']} {q_info['name']}:** مفعّل ومتكامل في دورة العمل.")

    with st.expander("🔗 روابط البوابات الذاتية ورابط المشرف السريع"):
        st.caption("رابطك السريع كمشرف (احفظه في مفضلة الآيباد):")
        st.code("?sup=9900", language="text")
        st.caption("ملصق سبت المُسلّم الذاتي للسخانات:")
        st.code("?basket=1", language="text")
        st.caption("ملصق تأكيد الساكن لإغلاق الصيانة:")
        st.code("?verify=1", language="text")
        st.caption("ملصق بوابة الابتكار المفتوح والعصف الذهني للسكان:")
        st.code("?ideas=1", language="text")

    with st.expander("🧾 سجل التدقيق الأمني والتشغيلي (آخر 15 حركة)"):
        recent_logs = list(reversed(db.get("audit_log", [])[-15:]))
        if not recent_logs:
            st.caption("لا توجد حركات مسجلة بعد.")
        else:
            for lg in recent_logs:
                st.caption(f"• `{lg['time']}` | **{lg['action']}** — {lg['target']} ({lg['note']})")

    with st.expander("💾 النسخ الاحتياطي وإلحاح البيانات"):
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
                "ideas_box": db.get("ideas_box", []),
                "knowledge_base": db.get("knowledge_base", []),
                "nps_scores": db.get("nps_scores", []),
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
                        db["ideas_box"] = restored.get("ideas_box", [])
                        db["knowledge_base"] = restored.get("knowledge_base", [])
                        db["nps_scores"] = restored.get("nps_scores", [])
                        log_audit_event("RESTORE_BACKUP", "النظام", "استعادة نسخة احتياطية")
                        save_db()
                    st.success("تمت استعادة جميع السجلات بنجاح!")
                    st.rerun()
                except Exception:
                    st.error("تعذر قراءة الملف، تأكد أنه ملف نسخة احتياطية صحيح.")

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
                db["ideas_box"].clear()
                db["knowledge_base"].clear()
                db["nps_scores"].clear()
                log_audit_event("FULL_WIPE", "النظام", "مسح كافة السجلات")
                save_db()
            st.session_state["undo_stack"].clear()
            st.session_state["floor_done_msg"] = ""
            st.rerun()
