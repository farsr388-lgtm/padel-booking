import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# سكن جامعة 3 — الإصدار v22.0 (الجولة + النسب لـ 3 أيام + التنسيق + المحاكيات)
# نفس الأرقام الثابتة (90 غرفة • 5 أيام • 48س • 100ر/يوم • سقف 3000ر • حد 3 جاري)
# ==============================================================================


def _admin_pin():
    try:
        pin = str(st.secrets.get("MAQSOOM_PIN", "")).strip()
    except Exception:
        pin = ""
    return (pin, True) if pin else ("9900", False)


ADMIN_PIN, PIN_FROM_SECRETS = _admin_pin()


def _role_pins():
    out = {}
    for role, key in (("manager", "MANAGER_PIN"), ("assistant", "ASSISTANT_PIN"), ("tech", "TECH_PIN")):
        try:
            v = str(st.secrets.get(key, "")).strip()
        except Exception:
            v = ""
        if v:
            out[role] = v
    return out


ROLE_PINS = _role_pins()
RBAC_ON = bool(ROLE_PINS)

st.set_page_config(
    page_title="سكن جامعة 3 | الجولة والنسب والتنسيق v22.0",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    '''
<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"] {
    display: none !important;
}
.stApp {
    background-color: #050811 !important;
}
.block-container {
    padding: 0 !important;
    margin: 0 !important;
    max-width: 100% !important;
}
iframe {
    width: 100% !important;
    min-height: 94vh !important;
    border: none !important;
    display: block !important;
}
div[data-testid="stExpander"] {
    max-width: 520px;
    margin: 4px auto 0 auto;
    background: #0f172a;
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 12px;
}
div[data-testid="stExpander"] * { color: #e2e8f0; font-family: 'Cairo', sans-serif; }
div[data-testid="stExpander"] input { background: #1e293b !important; color: #ffffff !important; }
div[data-testid="stExpander"] button { background: #10b981 !important; color: #022c22 !important; font-weight: 900; border: 0; }
div[data-testid="stExpander"] button * { color: #022c22 !important; }
</style>
''',
    unsafe_allow_html=True,
)

# ---------------- بوابة الدخول على الخادم ----------------
ss = st.session_state
ss.setdefault("adm_ok", False)
ss.setdefault("adm_fails", 0)
ss.setdefault("adm_lock", 0.0)
ss.setdefault("role", "")
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _qp(key):
    try:
        val = st.query_params.get(key, "")
    except Exception:
        val = ""
    if isinstance(val, list):
        val = val[0] if val else ""
    return str(val).strip()


ROOM = _qp("room").translate(AR_DIGITS)
ROOM = ROOM if re.fullmatch(r"[1-6][0-9]{2}", ROOM) else ""
ACTION = _qp("basket") == "1" and "basket" or (_qp("verify") == "1" and "verify" or "")
RESIDENT_LINK = bool(ROOM) and not ss.adm_ok and not ss.role

if not RESIDENT_LINK:
    with st.expander("🔐 رمز الإدارة", expanded=False):
        if ss.adm_ok:
            st.success("✅ صلاحية المالك مفعّلة.")
            if st.button("🚪 خروج"):
                ss.adm_ok = False
                st.rerun()
        elif ss.role:
            st.success(f"✅ الدور: {ss.role}")
            if st.button("🚪 خروج", key="role_out"):
                ss.role = ""
                st.rerun()
        else:
            wait = int(ss.adm_lock - time.time())
            if wait > 0:
                st.error(f"🔒 مقفل مؤقتاً ({wait} ثانية).")
            else:
                with st.form("admin_login", clear_on_submit=True):
                    pin_in = st.text_input("رمز الدخول", type="password")
                    sent = st.form_submit_button("🔓 دخول")
                if sent:
                    given = pin_in.strip().translate(AR_DIGITS).encode("utf-8")
                    role_hit = ""
                    for role, pin in ROLE_PINS.items():
                        if hmac.compare_digest(given, pin.encode("utf-8")):
                            role_hit = role
                    if hmac.compare_digest(given, ADMIN_PIN.encode("utf-8")):
                        ss.adm_ok = True
                        ss.role = ""
                        ss.adm_fails = 0
                        st.rerun()
                    elif role_hit:
                        ss.role = role_hit
                        ss.adm_fails = 0
                        st.rerun()
                    else:
                        ss.adm_fails += 1
                        if ss.adm_fails >= 3:
                            ss.adm_lock = time.time() + 60
                            ss.adm_fails = 0
                            st.error("🔒 قفل 60 ثانية.")
                        else:
                            st.error(f"❌ رمز خاطئ ({ss.adm_fails}/3)")

HTML_APP = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>سكن جامعة 3 | الجولة والنسب والتنسيق v22.0</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0;
      padding: 0;
      font-family: 'Cairo', -apple-system, BlinkMacSystemFont, sans-serif;
      background: #050811;
      color: #f8fafc;
      overflow-x: hidden;
    }
    button:active { transform: scale(0.96); }
    input[type="range"] { accent-color: #10b981; cursor: pointer; }
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }

    @keyframes wireFlow {
      from { stroke-dashoffset: 24; }
      to { stroke-dashoffset: 0; }
    }
    .wire-active {
      stroke-dasharray: 6 6;
      animation: wireFlow 0.55s linear infinite;
    }
    @keyframes fanSpin {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }
    .spin-active {
      transform-origin: center;
      transform-box: fill-box;
      animation: fanSpin 0.85s linear infinite;
    }
    @keyframes ledPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .led-pulse { animation: ledPulse 0.9s infinite; }

    .floor-slab {
      transition: transform 0.28s ease, box-shadow 0.28s ease, margin 0.28s ease;
    }
    .bb-pattern {
      background-color: #f1f5f9;
      background-image: radial-gradient(#94a3b8 1.25px, transparent 1.25px);
      background-size: 10px 10px;
    }
  </style>
</head>
<body class="max-w-[520px] mx-auto px-2.5 pt-2 pb-16">

  <!-- ===================================================================== -->
  <!-- 1. شاشة الفحص الميداني + شريط النسب الحي + فلاتر المتابعة لبكرة/بعده  -->
  <!-- ===================================================================== -->
  <div id="inspector-screen" class="space-y-1.5">

    <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2 space-y-1.5">
      <div class="flex justify-between items-center gap-1 px-0.5">
        <span class="text-xs font-black text-slate-300">🏢 سكن جامعة 3 <span id="active-day-badge" class="text-[10px] text-amber-300">• اليوم</span></span>
        <div class="flex items-center gap-1.5">
          <button onclick="toggleAutoNext()" id="btn-autonext"
                  class="text-[10px] font-black px-2 py-0.5 rounded-lg bg-sky-500/20 border border-sky-400 text-sky-200">
            🧭 تنقل تلقائي: شغال
          </button>
          <span id="top-stats-pill" class="text-[10px] font-black text-emerald-300 bg-emerald-500/15 px-2 py-0.5 rounded-lg">
            0/90 • ⚠️0 • 🚨0
          </span>
        </div>
      </div>
      <div id="floor-bar" class="grid grid-cols-6 gap-1"></div>
      <!-- شريط النسب المختصر (يفتح تبويب النسب 3 أيام بضغطة واحدة) -->
      <button onclick="jumpToComplianceTab()" id="live-pct-strip"
              class="w-full bg-[#070b14] border border-white/10 rounded-xl px-2.5 py-1.5 space-y-1 text-right">
      </button>
    </div>

    <div id="floor-heater-strip"></div>

    <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2 space-y-1">
      <div class="flex justify-between items-center text-[11px] px-0.5 gap-1">
        <span id="floor-remaining-lbl" class="font-black text-sky-300">المتبقي في الدور: 19</span>
        <div class="flex items-center gap-1.5">
          <span id="walk-dir-lbl" class="text-[10px] text-slate-400 font-bold">تصاعدي ⬆️</span>
          <button onclick="undoLastAction()" id="btn-undo" class="text-amber-300 font-black hidden">↩️ تراجع</button>
        </div>
      </div>
      <!-- فلتر المتابعة اليومية: الكل / غير ممتثلين فقط / مقفلة فقط -->
      <div id="round-filter-bar" class="grid grid-cols-3 gap-1"></div>
      <div id="room-chips-row" class="flex gap-1.5 overflow-x-auto no-scrollbar py-0.5"></div>
    </div>

    <div id="center-room-stage"></div>

    <div id="thumb-controls" class="space-y-1.5"></div>

  </div>

  <!-- ===================================================================== -->
  <!-- 2. شاشة التنسيق والاستمرارية (لوحة 4 أعمدة • مواعيد .ics • واتساب • محاكاة) -->
  <!-- ===================================================================== -->
  <div id="coord-screen" class="hidden space-y-2">

    <div class="bg-[#0d1424] border border-teal-400/35 rounded-2xl p-2 space-y-1.5">
      <div class="flex justify-between items-center gap-2 px-0.5">
        <span class="text-xs font-black text-teal-300">📋 مركز التنسيق والاستمرارية</span>
        <span id="coord-kpi-pill" class="text-[10px] font-black px-2 py-0.5 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-200">
          انتظار: 0 • جاري: 0/3
        </span>
      </div>
      <div class="grid grid-cols-4 gap-1">
        <button onclick="openCoordTab('board')" id="ctab-board" class="py-2 rounded-xl bg-teal-500 text-slate-950 font-black text-[11px]">
          📌 اللوحة
        </button>
        <button onclick="openCoordTab('schedule')" id="ctab-schedule" class="py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]">
          📅 المواعيد
        </button>
        <button onclick="openCoordTab('comms')" id="ctab-comms" class="py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]">
          💬 التواصل
        </button>
        <button onclick="openCoordTab('sim')" id="ctab-sim" class="py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]">
          📈 المحاكاة
        </button>
      </div>
    </div>

    <div id="coord-panel-board" class="space-y-2"></div>
    <div id="coord-panel-schedule" class="hidden space-y-2"></div>
    <div id="coord-panel-comms" class="hidden space-y-2"></div>
    <div id="coord-panel-sim" class="hidden space-y-2"></div>

  </div>

  <!-- ===================================================================== -->
  <!-- 3. شاشة المحاكيات (3D Designs • Circuits • Codeblocks)                -->
  <!-- ===================================================================== -->
  <div id="simulators-screen" class="hidden space-y-2">

    <div class="bg-[#0d1424] border border-sky-400/30 rounded-2xl p-2 space-y-1.5">
      <div class="flex justify-between items-center gap-2 px-0.5">
        <span class="text-xs font-black text-sky-300">🧪 مختبر المحاكيات</span>
        <div class="flex items-center gap-1.5">
          <span class="text-[10px] text-slate-400 font-bold">الغرفة:</span>
          <select id="sim-room-select" onchange="selectSimRoom(this.value)"
                  class="bg-[#161f30] border border-white/15 rounded-lg px-2 py-0.5 text-[11px] font-black text-white"></select>
        </div>
      </div>
      <div class="grid grid-cols-3 gap-1">
        <button onclick="openSimTab('3d')" id="stab-3d" class="py-2 rounded-xl bg-sky-500 text-slate-950 font-black text-[11px]">
          🧊 3D Designs
        </button>
        <button onclick="openSimTab('circuits')" id="stab-circuits" class="py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]">
          🔌 Circuits
        </button>
        <button onclick="openSimTab('codeblocks')" id="stab-codeblocks" class="py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]">
          🧩 Codeblocks
        </button>
      </div>
    </div>

    <div id="sim-panel-3d" class="space-y-2"></div>
    <div id="sim-panel-circuits" class="hidden space-y-2"></div>
    <div id="sim-panel-codeblocks" class="hidden space-y-2"></div>

  </div>

  <!-- ===================================================================== -->
  <!-- 4. شاشة التقارير + النسب (اليوم / بكرة / بعد بكرة) + عناصر المشروع   -->
  <!-- ===================================================================== -->
  <div id="reports-screen" class="hidden space-y-2">
    <div class="grid grid-cols-4 gap-1">
      <button onclick="switchReport('operator')" id="rep-tab-op" class="py-2 rounded-2xl bg-purple-600 text-white font-black text-[10px]">
        👷 المشغّل
      </button>
      <button onclick="switchReport('basem')" id="rep-tab-bm" class="py-2 rounded-2xl bg-slate-800 text-slate-300 font-black text-[10px]">
        🏛️ أ. باسم
      </button>
      <button onclick="switchReport('compliance')" id="rep-tab-cp" class="py-2 rounded-2xl bg-slate-800 text-slate-300 font-black text-[10px]">
        📊 النسب (3أ)
      </button>
      <button onclick="switchReport('matrix')" id="rep-tab-mx" class="py-2 rounded-2xl bg-slate-800 text-slate-300 font-black text-[10px]">
        🧩 المشروع
      </button>
    </div>

    <div id="wa-report-wrapper" class="space-y-2">
      <pre id="wa-text-box" class="bg-[#0b1120] border border-white/15 rounded-2xl p-3 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed max-h-[48vh] overflow-y-auto"></pre>

      <a id="btn-direct-wa" href="#" target="_blank"
         class="block w-full py-3 rounded-2xl bg-[#25D366] text-slate-950 font-black text-sm text-center no-underline shadow-lg">
        📲 إرسال عبر واتساب مباشرة
      </a>

      <div class="grid grid-cols-3 gap-1.5">
        <button onclick="copyReportText()" class="py-2.5 rounded-2xl bg-slate-800 border border-white/15 text-white font-black text-[11px]">
          📋 نسخ النص
        </button>
        <button onclick="startNewCycle()" class="py-2.5 rounded-2xl bg-amber-500/20 border border-amber-400/50 text-amber-200 font-black text-[11px]">
          🔄 دورة 5 أيام
        </button>
        <button onclick="clearAllWarnings()" class="py-2.5 rounded-2xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-[11px]">
          🧹 تصفير الإنذارات
        </button>
      </div>
    </div>

    <!-- لوحة النسب والامتثال عبر 3 أيام (اليوم / بكرة / بعد بكرة) -->
    <div id="compliance-3day-wrapper" class="hidden space-y-2"></div>

    <div id="project-matrix-wrapper" class="hidden space-y-2"></div>
  </div>

  <!-- ===================================================================== -->
  <!-- 5. شاشة الساكن (تفتح تلقائياً عند دخول الرابط ?room=XXX)              -->
  <!-- ===================================================================== -->
  <div id="resident-screen" class="hidden space-y-2.5"></div>

  <!-- إشعار عائم خفيف -->
  <div id="toast-msg" class="fixed top-2.5 left-1/2 -translate-x-1/2 z-50 pointer-events-none"></div>

  <!-- ===================================================================== -->
  <!-- شريط التنقل السفلي الثابت للإبهام (4 أزرار متناسقة)                   -->
  <!-- ===================================================================== -->
  <nav class="fixed bottom-0 left-0 right-0 z-40 bg-[#090e1a]/95 backdrop-blur border-t border-white/15">
    <div class="max-w-[520px] mx-auto grid grid-cols-4 gap-1 p-1.5">
      <button onclick="openMainTab('inspector')" id="bnav-inspector" class="py-2.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-[11px]">
        🧭 الجولة
      </button>
      <button onclick="openMainTab('coord')" id="bnav-coord" class="py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-[11px]">
        📋 التنسيق
      </button>
      <button onclick="openMainTab('simulators')" id="bnav-simulators" class="py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-[11px]">
        🧪 المحاكيات
      </button>
      <button onclick="openMainTab('reports')" id="bnav-reports" class="py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-[11px]">
        📲 التقارير
      </button>
    </div>
  </nav>

  <script>
    const FLOORS = [
      { code: "6", short: "د4", name: "الدور الرابع", urdu: "چوتھی منزل 4", count: 19 },
      { code: "5", short: "د3", name: "الدور الثالث", urdu: "تیسری منزل 3", count: 19 },
      { code: "4", short: "د2", name: "الدور الثاني", urdu: "دوسری منزل 2", count: 19 },
      { code: "3", short: "د1", name: "الدور الأول",  urdu: "پہلی منزل 1",  count: 19 },
      { code: "2", short: "M",  name: "الدور M",      urdu: "ایم فلور M",     count: 7 },
      { code: "1", short: "M2", name: "الدور M2",     urdu: "ایم ٹو فلور M2", count: 7 }
    ];

    const FAULT_META = {
      ac: { label: "تكييف", emoji: "❄️", urdu: "اے سی ٹھیک کرنا ہے", prefix: "AC" },
      pl: { label: "سباكة", emoji: "💧", urdu: "پانی لیکج / صوبر ٹھیک کرنا ہے", prefix: "PL" },
      el: { label: "كهرباء", emoji: "⚡", urdu: "بجلی / ساکٹ ٹھیک کرنا ہے", prefix: "EL" }
    };

    const COORD_COLS = [
      { id: "todo", lbl: "مطلوب", badge: "bg-slate-700 text-slate-200" },
      { id: "doing", lbl: "جاري (حد 3)", badge: "bg-sky-500/25 text-sky-200" },
      { id: "waiting", lbl: "بانتظار طرف", badge: "bg-amber-500/25 text-amber-200" },
      { id: "done", lbl: "تم الإغلاق", badge: "bg-emerald-500/25 text-emerald-200" }
    ];

    const INIT_ROOM = "__ROOM__";
    const INIT_ACTION = "__ACTION__";
    const STORE_KEY = "sakan_u3_compliance3d_v22";

    function pad2(n) { return String(n).padStart(2, "0"); }

    function localIsoToday() {
      const d = new Date();
      return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
    }

    function getDayMeta(idx) {
      const parts = (app.planStartIso || localIsoToday()).split("-").map(Number);
      const dt = new Date(parts[0], (parts[1] || 1) - 1, (parts[2] || 1) + idx);
      const names = ["الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"];
      const prefixes = ["اليوم", "بكرة", "بعد بكرة"];
      return {
        idx,
        prefix: prefixes[idx] || `يوم ${idx + 1}`,
        dayName: names[dt.getDay()],
        dateShort: `${dt.getDate()}/${dt.getMonth() + 1}`
      };
    }

    function defaultCoordData() {
      const now = Date.now();
      return {
        subTab: "board",
        filterCol: "all",
        tasks: [
          {
            id: "t-starter-1",
            title: "مراجعة الغرف المقفلة بنهاية الجولة",
            room: "",
            column: "todo",
            owner: "فارس العصيمي",
            dueLabel: "اليوم 4:30 م",
            urgent: false,
            updatedTs: now
          },
          {
            id: "t-starter-2",
            title: "تأكيد إصلاح التكييف والسباكة المتأخرة",
            room: "",
            column: "waiting",
            owner: "المشغّل (الفني)",
            dueLabel: "بكرة 10:00 ص",
            urgent: true,
            updatedTs: now - 1000 * 60 * 60 * 5
          },
          {
            id: "t-starter-3",
            title: "رفع ملخص الجولة لأستاذ باسم",
            room: "",
            column: "doing",
            owner: "أ. باسم السلمي",
            dueLabel: "اليوم 5:15 م",
            urgent: false,
            updatedTs: now - 1000 * 60 * 60
          }
        ],
        dailyChecks: [
          { id: "d1", text: "مرور 5 دقائق على عمود «بانتظار طرف آخر»", done: false },
          { id: "d2", text: "إرسال تحديث استباقي لأي طلب متأخر قبل السؤال", done: false },
          { id: "d3", text: "تسجيل أي طلب شفهي أو واتساب كبطاقة في «مطلوب»", done: false },
          { id: "d4", text: "عدم نقل أي بطاقة إلى «تم الإغلاق» إلا بعد التأكيد", done: false }
        ],
        weeklyChecks: [
          { id: "w1", text: "فرز المهام العالقة أكثر من 3 أيام", done: false },
          { id: "w2", text: "اختيار أهم 3 أولويات فقط للأسبوع القادم", done: false },
          { id: "w3", text: "تحديث المواعيد والتذكيرات المتكررة في تقويم أبل", done: false }
        ],
        events: [
          { id: "ev1", title: "إغلاق التنسيق والمتابعة اليومي (5 د)", time: "17:00", repeat: "daily" },
          { id: "ev2", title: "المراجعة الأسبوعية وتحديد أهم 3 أولويات (15 د)", time: "16:45", repeat: "weekly" },
          { id: "ev3", title: "دورة فحص سكن جامعة 3", time: "09:00", repeat: "every5d" }
        ],
        comms: {
          mode: "confirm",
          what: "فحص وإصلاح التكييف في غرفة 304",
          who: "المشغّل (الفني)",
          when: "بكرة 10:00 ص",
          reason: "بانتظار توفر القطعة من المورد"
        },
        simCfg: {
          dailyLoad: 5,
          days: 14,
          useBoard: true,
          useDaily5pm: true,
          useProactiveWA: true,
          useWeeklyReview: true,
          stressSpike: true
        }
      };
    }

    function createDefaultData() {
      const rooms = {};
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          rooms[code] = {
            code,
            floor: f.code,
            status: "clean",
            warnings: 0,
            supplyNeed: false,
            fault: null,
            checkedTs: 0
          };
        }
      });
      return {
        floor: "3",
        room: "301",
        walkDir: 1,
        autoNext: true,
        roundFilter: "all", // all | nonComplied | locked
        planStartIso: localIsoToday(),
        activeDayIdx: 0,    // 0 = اليوم، 1 = بكرة، 2 = بعد بكرة
        daySnapshots: [null, null, null],
        reportMode: "operator",
        rules: {
          graduatedWarn: true,
          justiceShield: true,
          autoNmos: true,
          hide5Days: true,
          supplyToOp: true
        },
        coord: defaultCoordData(),
        rooms
      };
    }

    let app = loadApp();
    let undoSnapshot = null;
    let navTimer = null;

    let sim = {
      tab: "3d",
      viewName: "iso",
      rx: 34,
      ry: -14,
      scale: 0.96,
      tool3d: "view",
      circuitModel: "nmos",
      loadType: "ac",
      gateV: 0.0,
      lastTrace: []
    };

    function esc(s) {
      return String(s == null ? "" : s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function loadApp() {
      try {
        const raw =
          localStorage.getItem(STORE_KEY) ||
          localStorage.getItem("sakan_u3_coord_v21") ||
          localStorage.getItem("sakan_u3_tinker_v20") ||
          localStorage.getItem("sakan_u3_pm9_v19") ||
          localStorage.getItem("sakan_u3_smartnav_v18_3");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && parsed.rooms && parsed.rooms["301"]) {
            if (typeof parsed.walkDir !== "number") parsed.walkDir = 1;
            if (typeof parsed.autoNext !== "boolean") parsed.autoNext = true;
            if (!parsed.roundFilter) parsed.roundFilter = "all";
            if (!parsed.planStartIso) parsed.planStartIso = localIsoToday();
            if (typeof parsed.activeDayIdx !== "number") parsed.activeDayIdx = 0;
            if (!Array.isArray(parsed.daySnapshots) || parsed.daySnapshots.length !== 3) {
              parsed.daySnapshots = [null, null, null];
            }
            if (!parsed.rules) {
              parsed.rules = {
                graduatedWarn: true,
                justiceShield: true,
                autoNmos: true,
                hide5Days: true,
                supplyToOp: true
              };
            }
            if (!parsed.coord) {
              parsed.coord = defaultCoordData();
            } else {
              const def = defaultCoordData();
              if (!Array.isArray(parsed.coord.tasks)) parsed.coord.tasks = def.tasks;
              if (!Array.isArray(parsed.coord.dailyChecks)) parsed.coord.dailyChecks = def.dailyChecks;
              if (!Array.isArray(parsed.coord.weeklyChecks)) parsed.coord.weeklyChecks = def.weeklyChecks;
              if (!Array.isArray(parsed.coord.events)) parsed.coord.events = def.events;
              if (!parsed.coord.comms) parsed.coord.comms = def.comms;
              if (!parsed.coord.simCfg) parsed.coord.simCfg = def.simCfg;
              if (!parsed.coord.subTab) parsed.coord.subTab = "board";
              if (!parsed.coord.filterCol) parsed.coord.filterCol = "all";
            }
            Object.values(parsed.rooms).forEach(r => {
              if (typeof r.warnings !== "number") r.warnings = r.status === "violation" ? 2 : 0;
              if (typeof r.supplyNeed !== "boolean") r.supplyNeed = false;
            });
            return parsed;
          }
        }
      } catch (e) {}
      return createDefaultData();
    }

    function saveApp() {
      try {
        localStorage.setItem(STORE_KEY, JSON.stringify(app));
      } catch (e) {}
    }

    function toast(text) {
      const el = document.getElementById("toast-msg");
      el.innerHTML = `<div class="bg-slate-900/95 border border-emerald-400 text-emerald-200 px-3.5 py-1.5 rounded-full text-xs font-black shadow-2xl whitespace-nowrap">${esc(text)}</div>`;
      setTimeout(() => { if (el) el.innerHTML = ""; }, 1900);
    }

    // تصنيف كل غرفة من الـ 90 في فئة واحدة فقط لمنع أي ازدواج في الحساب
    function classifyRoom(rm) {
      if (rm.status === "violation" || rm.status === "warning" || rm.status === "heater") return "nonComplied";
      if (rm.fault) return "shielded";
      if (rm.status === "locked") return "locked";
      if (rm.status === "basket" || (rm.status === "clean" && rm.checkedTs > 0)) return "complied";
      return "unchecked";
    }

    function computeComplianceStats() {
      const all = Object.values(app.rooms);
      const compliedCodes = [];
      const nonCompliedCodes = [];
      const shieldedCodes = [];
      const lockedCodes = [];
      const uncheckedCodes = [];
      const heaterCodes = [];
      const warningCodes = [];
      const violationCodes = [];
      const basketCodes = [];

      all.forEach(r => {
        const cat = classifyRoom(r);
        if (cat === "complied") {
          compliedCodes.push(r.code);
          if (r.status === "basket") basketCodes.push(r.code);
        } else if (cat === "nonComplied") {
          nonCompliedCodes.push(r.code);
          if (r.status === "heater") heaterCodes.push(r.code);
          else if (r.status === "warning") warningCodes.push(r.code);
          else if (r.status === "violation") violationCodes.push(r.code);
        } else if (cat === "shielded") {
          shieldedCodes.push(r.code);
        } else if (cat === "locked") {
          lockedCodes.push(r.code);
        } else {
          uncheckedCodes.push(r.code);
        }
      });

      const complied = compliedCodes.length;
      const nonComplied = nonCompliedCodes.length;
      const shielded = shieldedCodes.length;
      const locked = lockedCodes.length;
      const unchecked = uncheckedCodes.length;
      const decided = complied + nonComplied;
      const compPctDecided = decided > 0 ? Math.round((complied / decided) * 100) : 0;
      const nonCompPctDecided = decided > 0 ? (100 - compPctDecided) : 0;
      const compPct90 = Math.round((complied / 90) * 1000) / 10;
      const nonCompPct90 = Math.round((nonComplied / 90) * 1000) / 10;
      const shieldedPct90 = Math.round((shielded / 90) * 1000) / 10;
      const lockedPct90 = Math.round((locked / 90) * 1000) / 10;
      const uncheckedPct90 = Math.max(0, Math.round((100 - compPct90 - nonCompPct90 - shieldedPct90 - lockedPct90) * 10) / 10);

      const perFloor = FLOORS.map(f => {
        const list = getFloorRooms(f.code);
        let c = 0, nc = 0, sh = 0, lk = 0, uc = 0;
        list.forEach(r => {
          const cat = classifyRoom(r);
          if (cat === "complied") c += 1;
          else if (cat === "nonComplied") nc += 1;
          else if (cat === "shielded") sh += 1;
          else if (cat === "locked") lk += 1;
          else uc += 1;
        });
        const d = c + nc;
        return {
          code: f.code,
          short: f.short,
          name: f.name,
          total: f.count,
          complied: c,
          nonComplied: nc,
          shielded: sh,
          locked: lk,
          unchecked: uc,
          pctDecided: d > 0 ? Math.round((c / d) * 100) : null
        };
      });

      return {
        total: 90,
        complied, nonComplied, shielded, locked, unchecked, decided,
        compPctDecided, nonCompPctDecided,
        compPct90, nonCompPct90, shieldedPct90, lockedPct90, uncheckedPct90,
        compliedCodes, nonCompliedCodes, shieldedCodes, lockedCodes, uncheckedCodes,
        heaterCodes, warningCodes, violationCodes, basketCodes,
        perFloor
      };
    }

    function saveDaySnapshot(idx, advanceNext = false) {
      const st = computeComplianceStats();
      const dm = getDayMeta(idx);
      app.daySnapshots[idx] = {
        prefix: dm.prefix,
        dayName: dm.dayName,
        dateShort: dm.dateShort,
        savedAt: new Date().toLocaleTimeString("ar-SA", { hour: "2-digit", minute: "2-digit" }),
        complied: st.complied,
        nonComplied: st.nonComplied,
        shielded: st.shielded,
        locked: st.locked,
        unchecked: st.unchecked,
        decided: st.decided,
        compPctDecided: st.compPctDecided,
        nonCompPctDecided: st.nonCompPctDecided,
        compPct90: st.compPct90,
        nonCompPct90: st.nonCompPct90,
        heaters: st.heaterCodes.slice(),
        warnings: st.warningCodes.slice(),
        violations: st.violationCodes.slice(),
        compliedCodes: st.compliedCodes.slice(),
        nonCompliedCodes: st.nonCompliedCodes.slice(),
        lockedCodes: st.lockedCodes.slice()
      };
      if (advanceNext && idx < 2) {
        app.activeDayIdx = idx + 1;
        if (st.nonComplied > 0) {
          app.roundFilter = "nonComplied";
          const firstNC = app.rooms[st.nonCompliedCodes[0]];
          if (firstNC) {
            app.floor = firstNC.floor;
            app.room = firstNC.code;
          }
        }
        toast(`💾 حُفظت لقطة ${dm.prefix} وترحّلت غير الممتثلة (${st.nonComplied}) إلى ${getDayMeta(idx + 1).prefix}`);
      } else {
        toast(`💾 حُفظت لقطة ${dm.prefix} (${dm.dayName} ${dm.dateShort})`);
      }
      saveApp();
      if (app.reportMode === "compliance") renderCompliance3Day();
      else renderReports();
    }

    function setActiveDayIdx(idx) {
      app.activeDayIdx = idx;
      saveApp();
      if (app.reportMode === "compliance") renderCompliance3Day();
      renderInspector(false);
    }

    function resetPlanStartToday() {
      app.planStartIso = localIsoToday();
      app.activeDayIdx = 0;
      app.daySnapshots = [null, null, null];
      saveApp();
      renderCompliance3Day();
      toast("📅 أُعيد ضبط البداية إلى اليوم (مع بقاء أرقام الغرف كما هي)");
    }

    function isHidden5Days(rm) {
      if (!app.rules.hide5Days || !rm.checkedTs) return false;
      const fiveDaysMs = 5 * 24 * 60 * 60 * 1000;
      const isRecent = (Date.now() - rm.checkedTs) < fiveDaysMs;
      return isRecent && rm.status === "clean" && !rm.fault && !rm.supplyNeed;
    }

    function getFloorRooms(floorCode) {
      const fl = FLOORS.find(x => x.code === floorCode);
      const list = [];
      for (let i = 1; i <= fl.count; i++) {
        list.push(app.rooms[String(parseInt(floorCode, 10) * 100 + i)]);
      }
      return list;
    }

    function getFilteredFloorRooms(floorCode) {
      const list = getFloorRooms(floorCode);
      if (app.roundFilter === "nonComplied") return list.filter(r => classifyRoom(r) === "nonComplied");
      if (app.roundFilter === "locked") return list.filter(r => classifyRoom(r) === "locked");
      return list.filter(r => !isHidden5Days(r));
    }

    function setRoundFilter(f) {
      app.roundFilter = f;
      const matches = getFilteredFloorRooms(app.floor);
      if (matches.length && !matches.some(r => r.code === app.room)) {
        app.room = matches[0].code;
      }
      saveApp();
      renderInspector(false);
    }

    function getNextIncompleteFloor(currentFloorCode) {
      const order = ["3", "4", "5", "6", "2", "1"];
      const startIdx = order.indexOf(currentFloorCode);
      for (let step = 1; step < order.length; step++) {
        const fc = order[(startIdx + step) % order.length];
        const rem = getFilteredFloorRooms(fc);
        if (rem.length) return FLOORS.find(x => x.code === fc);
      }
      return null;
    }

    function jumpSmart(floorCode, fromCode) {
      const remaining = getFilteredFloorRooms(floorCode).filter(r => r.code !== fromCode);
      if (!remaining.length) {
        const stillSame = getFilteredFloorRooms(floorCode);
        if (stillSame.length) {
          app.room = stillSame[0].code;
        } else if (app.roundFilter === "nonComplied") {
          toast("✅ انتهت متابعة غير الممتثلين في هذا الدور!");
        } else if (app.roundFilter === "locked") {
          toast("✅ انتهت متابعة الغرف المقفلة في هذا الدور!");
        } else {
          toast("🎉 اكتمل فحص هذا الدور بالكامل!");
        }
        return;
      }

      const curNum = parseInt(fromCode, 10);
      const dir = app.walkDir || 1;

      const ahead = remaining.filter(r => {
        const n = parseInt(r.code, 10);
        return dir === 1 ? n > curNum : n < curNum;
      });

      if (ahead.length) {
        ahead.sort((a, b) => Math.abs(parseInt(a.code, 10) - curNum) - Math.abs(parseInt(b.code, 10) - curNum));
        app.room = ahead[0].code;
      } else {
        app.walkDir = dir * -1;
        remaining.sort((a, b) => Math.abs(parseInt(a.code, 10) - curNum) - Math.abs(parseInt(b.code, 10) - curNum));
        app.room = remaining[0].code;
      }
    }

    function toggleAutoNext() {
      app.autoNext = !app.autoNext;
      saveApp();
      renderInspector(false);
      toast(app.autoNext ? "🧭 تم تفعيل التنقل التلقائي بعد التسجيل" : "⏸️ تم إيقاف التنقل التلقائي");
    }

    function jumpToComplianceTab() {
      app.reportMode = "compliance";
      saveApp();
      openMainTab("reports");
    }

    function doRoomAction(action, stayHere = false) {
      const rm = app.rooms[app.room];
      if (!rm) return;

      if (navTimer) {
        clearTimeout(navTimer);
        navTimer = null;
      }

      undoSnapshot = JSON.stringify(app);
      document.getElementById("btn-undo").classList.remove("hidden");

      const recordedCode = rm.code;

      if (action === "clean") {
        rm.status = "clean";
        rm.fault = null;
        rm.supplyNeed = false;
        rm.checkedTs = Date.now();
        if (app.rules.autoNmos) sim.gateV = 0.0;
        toast(rm.warnings > 0 ? `🌟 ${recordedCode} نظيفة (سجلها: ${rm.warnings} إنذار)` : `🌟 ${recordedCode} نظيفة`);
      } else if (action === "locked") {
        rm.status = "locked";
        rm.checkedTs = Date.now();
        toast(`🔒 ${recordedCode} مقفلة`);
      } else if (action === "heater") {
        rm.status = rm.status === "heater" ? "basket" : "heater";
        rm.checkedTs = Date.now();
        if (app.rules.autoNmos && rm.status === "heater") {
          sim.loadType = "heater";
          sim.gateV = 5.0;
        }
        toast(rm.status === "heater" ? `🍳 سُجّل سخان في ${recordedCode}` : `📥 سُلّم سخان ${recordedCode} بالسبت`);
      } else if (action === "supply") {
        rm.supplyNeed = !rm.supplyNeed;
        rm.checkedTs = Date.now();
        toast(rm.supplyNeed ? `📦 طُلب تزويد/قطع غيار لغرفة ${recordedCode}` : `✅ أُغلق طلب التزويد لغرفة ${recordedCode}`);
      } else if (action === "warn_or_violate") {
        if (app.rules.justiceShield && rm.fault) {
          toast("🛡️ درع العدالة: لا مخالفة لوجود عطل مفتوح");
          return;
        }
        if (!app.rules.graduatedWarn || rm.warnings >= 1) {
          rm.warnings = Math.max(2, rm.warnings + 1);
          rm.status = "violation";
          rm.checkedTs = Date.now();
          toast(`🚨 قُيّدت مخالفة على ${recordedCode} (تكرار للمرة ${rm.warnings})`);
        } else {
          rm.warnings = 1;
          rm.status = "warning";
          rm.checkedTs = Date.now();
          toast(`⚠️ إنذار أول على ${recordedCode} (التكرار = مخالفة)`);
        }
      } else if (action.startsWith("fault:")) {
        const fType = action.split(":")[1];
        if (rm.fault && rm.fault.type === fType) {
          rm.fault = null;
          if (app.rules.autoNmos) sim.gateV = 0.0;
          toast(`✅ أُغلق بلاغ ${FAULT_META[fType].label} في ${recordedCode}`);
        } else {
          rm.fault = { type: fType, createdTs: Date.now() };
          if (app.rules.autoNmos && (fType === "ac" || fType === "pl")) {
            sim.loadType = fType;
            sim.gateV = 5.0;
          }
          toast(`🛠️ بلاغ ${FAULT_META[fType].label} في ${recordedCode}`);
        }
        rm.checkedTs = Date.now();
      }

      saveApp();
      renderInspector(true);

      if (app.autoNext && !stayHere) {
        navTimer = setTimeout(() => {
          jumpSmart(app.floor, recordedCode);
          saveApp();
          renderInspector(false);
        }, 320);
      }
    }

    function resetRoomWarnings(code) {
      const rm = app.rooms[code];
      if (!rm) return;
      undoSnapshot = JSON.stringify(app);
      document.getElementById("btn-undo").classList.remove("hidden");
      rm.warnings = 0;
      if (rm.status === "warning" || rm.status === "violation") rm.status = "clean";
      saveApp();
      renderInspector(false);
      toast(`🧹 تم تصفير سجل إنذارات غرفة ${code}`);
    }

    function undoLastAction() {
      if (navTimer) {
        clearTimeout(navTimer);
        navTimer = null;
      }
      if (!undoSnapshot) return;
      app = JSON.parse(undoSnapshot);
      undoSnapshot = null;
      document.getElementById("btn-undo").classList.add("hidden");
      saveApp();
      renderInspector(false);
      toast("↩️ تم التراجع والعودة للغرفة السابقة");
    }

    function selectFloor(fc) {
      if (navTimer) clearTimeout(navTimer);
      app.floor = fc;
      app.walkDir = 1;
      const filtered = getFilteredFloorRooms(fc);
      const fallback = getFloorRooms(fc);
      app.room = (filtered[0] || fallback[0]).code;
      saveApp();
      renderInspector(false);
    }

    function selectRoomChip(code) {
      if (navTimer) clearTimeout(navTimer);
      if (code !== app.room && app.rooms[code]?.floor === app.floor) {
        app.walkDir = parseInt(code, 10) > parseInt(app.room, 10) ? 1 : -1;
      }
      app.room = code;
      saveApp();
      renderInspector(false);
    }

    function openMainTab(tab) {
      const screens = {
        inspector: document.getElementById("inspector-screen"),
        coord: document.getElementById("coord-screen"),
        simulators: document.getElementById("simulators-screen"),
        reports: document.getElementById("reports-screen")
      };
      const btns = {
        inspector: document.getElementById("bnav-inspector"),
        coord: document.getElementById("bnav-coord"),
        simulators: document.getElementById("bnav-simulators"),
        reports: document.getElementById("bnav-reports")
      };

      Object.keys(screens).forEach(k => {
        screens[k].classList.add("hidden");
        btns[k].className = "py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-[11px]";
      });

      screens[tab].classList.remove("hidden");
      if (tab === "coord") {
        btns[tab].className = "py-2.5 rounded-2xl bg-teal-500 text-slate-950 font-black text-[11px]";
        renderCoord();
      } else if (tab === "simulators") {
        btns[tab].className = "py-2.5 rounded-2xl bg-sky-500 text-slate-950 font-black text-[11px]";
        renderSimulators();
      } else if (tab === "reports") {
        btns[tab].className = "py-2.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-[11px]";
        renderReports();
      } else {
        btns[tab].className = "py-2.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-[11px]";
        renderInspector(false);
      }
    }

    // =========================================================================
    // 1. عرض شاشة الفحص الميداني + شريط النسب + الفلاتر
    // =========================================================================
    function renderInspector(justRecorded = false) {
      const st = computeComplianceStats();
      const dm = getDayMeta(app.activeDayIdx || 0);
      document.getElementById("active-day-badge").textContent = `• ${dm.prefix} ${dm.dateShort}`;
      document.getElementById("top-stats-pill").textContent = `${st.complied}/90 • ⚠️${st.warningCodes.length} • 🚨${st.violationCodes.length}`;

      const autoBtn = document.getElementById("btn-autonext");
      if (app.autoNext) {
        autoBtn.textContent = "🧭 تنقل تلقائي: شغال";
        autoBtn.className = "text-[10px] font-black px-2 py-0.5 rounded-lg bg-sky-500/20 border border-sky-400 text-sky-200";
      } else {
        autoBtn.textContent = "⏸️ تنقل يدوي";
        autoBtn.className = "text-[10px] font-black px-2 py-0.5 rounded-lg bg-amber-500/20 border border-amber-400 text-amber-200";
      }

      document.getElementById("floor-bar").innerHTML = FLOORS.map(f => {
        const active = app.floor === f.code;
        return `<button onclick="selectFloor('${f.code}')"
                        class="py-1.5 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500 text-slate-950" : "border-white/10 bg-[#070b14] text-slate-300"}">
                  ${f.short}
                </button>`;
      }).join("");

      // شريط النسب الحي المختصر
      const pctStrip = document.getElementById("live-pct-strip");
      const wC = st.compPct90;
      const wN = st.nonCompPct90;
      const wS = st.shieldedPct90;
      const wL = st.lockedPct90;
      pctStrip.innerHTML = `
        <div class="flex justify-between items-center text-[10px] font-black">
          <span class="text-emerald-300">✅ ممتثل: ${st.decided > 0 ? st.compPctDecided + "%" : "0%"} (${st.complied})</span>
          <span class="text-rose-300">⚠️ غير ممتثل: ${st.decided > 0 ? st.nonCompPctDecided + "%" : "0%"} (${st.nonComplied})</span>
          <span class="text-slate-400">متبقي: ${st.unchecked} • 📊</span>
        </div>
        <div class="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden flex">
          <div class="bg-emerald-400 h-full" style="width:${wC}%"></div>
          <div class="bg-rose-500 h-full" style="width:${wN}%"></div>
          <div class="bg-sky-400 h-full" style="width:${wS}%"></div>
          <div class="bg-slate-400 h-full" style="width:${wL}%"></div>
        </div>
      `;

      const fl = FLOORS.find(x => x.code === app.floor);
      const floorRooms = getFloorRooms(app.floor);

      const floorHeaters = floorRooms.filter(r => r.status === "heater").map(r => r.code);
      const floorViolations = floorRooms.filter(r => r.status === "violation").map(r => `${r.code}(×${r.warnings})`);
      const floorSupplies = floorRooms.filter(r => r.supplyNeed).map(r => r.code);
      const alertsHtml = [];
      if (floorHeaters.length) {
        alertsHtml.push(`<div class="bg-amber-500/15 border border-amber-400/50 rounded-xl px-3 py-1 text-xs font-black text-amber-200 flex justify-between"><span>🔥 سخانات (${fl.name}):</span><span>${floorHeaters.join(" ، ")}</span></div>`);
      }
      if (floorViolations.length) {
        alertsHtml.push(`<div class="bg-rose-500/15 border border-rose-400/50 rounded-xl px-3 py-1 text-xs font-black text-rose-200 flex justify-between"><span>🚨 مخالفات تكرار (${fl.name}):</span><span>${floorViolations.join(" ، ")}</span></div>`);
      }
      if (floorSupplies.length) {
        alertsHtml.push(`<div class="bg-indigo-500/15 border border-indigo-400/50 rounded-xl px-3 py-1 text-xs font-black text-indigo-200 flex justify-between"><span>📦 طلبات تزويد (${fl.name}):</span><span>${floorSupplies.join(" ، ")}</span></div>`);
      }
      document.getElementById("floor-heater-strip").innerHTML = alertsHtml.join("");

      // فلاتر المتابعة (الكل / غير ممتثلين / مقفلة)
      const fAllCnt = floorRooms.filter(r => !isHidden5Days(r)).length;
      const fNcCnt = floorRooms.filter(r => classifyRoom(r) === "nonComplied").length;
      const fLkCnt = floorRooms.filter(r => classifyRoom(r) === "locked").length;
      document.getElementById("round-filter-bar").innerHTML = [
        { id: "all", lbl: `الكل (${fAllCnt})`, on: "bg-sky-500 text-slate-950 border-sky-300" },
        { id: "nonComplied", lbl: `غير ممتثلين (${fNcCnt})`, on: "bg-rose-500 text-white border-rose-300" },
        { id: "locked", lbl: `مقفلة (${fLkCnt})`, on: "bg-slate-600 text-white border-slate-400" }
      ].map(fb => `<button onclick="setRoundFilter('${fb.id}')" class="py-1 rounded-lg text-[10px] font-black border ${app.roundFilter === fb.id ? fb.on : "bg-[#070b14] text-slate-400 border-white/10"}">${fb.lbl}</button>`).join("");

      const remaining = getFilteredFloorRooms(app.floor);
      document.getElementById("floor-remaining-lbl").textContent = `${fl.name} • المعروض: ${remaining.length} من ${fl.count}`;
      document.getElementById("walk-dir-lbl").textContent = app.walkDir === 1 ? "تصاعدي ⬆️" : "تنازلي ⬇️";

      document.getElementById("room-chips-row").innerHTML = remaining.length
        ? remaining.map(r => {
            const sel = r.code === app.room;
            let bg = "bg-[#161f30] text-slate-200 border-white/10";
            let prefix = "";
            if (r.status === "violation") {
              bg = "bg-rose-500/25 text-rose-200 border-rose-400/60";
              prefix = "🚨";
            } else if (r.warnings >= 1) {
              bg = "bg-orange-500/25 text-orange-200 border-orange-400/60";
              prefix = "⚠️";
            } else if (r.fault) {
              bg = "bg-sky-500/25 text-sky-200 border-sky-400/50";
              prefix = "🛠️";
            } else if (r.supplyNeed) {
              bg = "bg-indigo-500/25 text-indigo-200 border-indigo-400/50";
              prefix = "📦";
            } else if (r.status === "heater") {
              bg = "bg-amber-500/25 text-amber-200 border-amber-400/50";
              prefix = "🍳";
            } else if (r.status === "locked") {
              bg = "bg-emerald-950/50 text-emerald-300 border-emerald-500/40";
              prefix = "🔒";
            }
            const ring = sel ? "ring-2 ring-emerald-400 bg-emerald-500/25 text-white" : "";
            return `<button onclick="selectRoomChip('${r.code}')" class="${bg} ${ring} border rounded-xl px-2.5 py-1 text-xs font-black shrink-0">${prefix}${r.code}</button>`;
          }).join("")
        : `<span class="text-xs font-black text-emerald-300 px-2">✅ ${app.roundFilter === "nonComplied" ? "لا توجد غرف غير ممتثلة في هذا الدور" : (app.roundFilter === "locked" ? "لا توجد غرف مقفلة في هذا الدور" : "تم فحص جميع غرف " + fl.name)}</span>`;

      const rm = app.rooms[app.room];
      const nextFloor = !remaining.length ? getNextIncompleteFloor(app.floor) : null;

      let statusBadge = `<span class="bg-emerald-500/15 border border-emerald-400/40 text-emerald-300 px-3 py-0.5 rounded-full text-xs font-black">🌟 جاهزة للاعتماد</span>`;
      if (rm.fault) {
        const fm = FAULT_META[rm.fault.type];
        statusBadge = `<span class="bg-sky-500/20 border border-sky-400 text-sky-200 px-3 py-0.5 rounded-full text-xs font-black">${fm.emoji} بلاغ ${fm.label} مسجّل ${app.rules.justiceShield ? "(🛡️ محمية)" : ""}</span>`;
      } else if (rm.status === "violation") {
        statusBadge = `<span class="bg-rose-500/25 border border-rose-400 text-rose-200 px-3 py-0.5 rounded-full text-xs font-black">🚨 مخالفة مقيدة (تكرار للمرة ${rm.warnings})</span>`;
      } else if (rm.status === "warning") {
        statusBadge = `<span class="bg-orange-500/25 border border-orange-400 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">⚠️ إنذار أول (المرة القادمة مخالفة)</span>`;
      } else if (rm.status === "heater") {
        statusBadge = `<span class="bg-amber-500/20 border border-amber-400 text-amber-200 px-3 py-0.5 rounded-full text-xs font-black">🍳 سخان غير مسلّم</span>`;
      } else if (rm.status === "basket") {
        statusBadge = `<span class="bg-teal-500/20 border border-teal-400 text-teal-200 px-3 py-0.5 rounded-full text-xs font-black">📥 ممتثل — سُلّم السخان بالسبت</span>`;
      } else if (rm.status === "locked") {
        statusBadge = `<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-3 py-0.5 rounded-full text-xs font-black">🔒 غرفة مقفلة (مُؤجلة للمراجعة)</span>`;
      } else if (rm.checkedTs > 0) {
        statusBadge = rm.warnings >= 1
          ? `<span class="bg-orange-500/15 border border-orange-400/50 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">✅ ممتثلة اليوم (⚠️ عليها ${rm.warnings} إنذار سابق)</span>`
          : `<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-3 py-0.5 rounded-full text-xs font-black">✅ ممتثلة (مخفية 5 أيام)</span>`;
      } else if (rm.warnings >= 1) {
        statusBadge = `<span class="bg-orange-500/15 border border-orange-400/50 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">🌟 جاهزة (⚠️ عليها ${rm.warnings} إنذار سابق)</span>`;
      }

      const supplyTag = rm.supplyNeed
        ? `<div class="pt-0.5"><span class="bg-indigo-500/20 border border-indigo-400 text-indigo-200 px-2.5 py-0.5 rounded-full text-[10px] font-black">📦 مطلوب تزويد / قطع غيار</span></div>`
        : "";

      const cardFlash = justRecorded ? "border-emerald-400 bg-emerald-950/30 scale-[0.99]" : "border-white/15 bg-[#0d1424]";

      document.getElementById("center-room-stage").innerHTML = `
        <div class="${cardFlash} border rounded-2xl py-2.5 px-3 text-center space-y-1 shadow-lg transition-all">
          <div class="text-[11px] font-bold text-slate-400">${fl.name}</div>
          <div class="text-5xl font-black text-white leading-none py-0.5">${rm.code}</div>
          <div>${statusBadge}</div>
          ${supplyTag}
          ${rm.warnings > 0 ? `
            <div class="pt-0.5">
              <button onclick="resetRoomWarnings('${rm.code}')" class="text-[10px] text-slate-400 underline font-bold">
                مسح سجل الإنذار (${rm.warnings})
              </button>
            </div>
          ` : ""}
          ${nextFloor ? `
            <div class="pt-1.5">
              <button onclick="selectFloor('${nextFloor.code}')" class="px-4 py-1.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
                انتقل للدور التالي (${nextFloor.name}) ➔
              </button>
            </div>
          ` : (!remaining.length && app.roundFilter !== "all" ? `
            <div class="pt-1.5">
              <button onclick="setRoundFilter('all')" class="px-4 py-1.5 rounded-xl bg-sky-500 text-slate-950 font-black text-xs">
                إظهار كل غرف الدور
              </button>
            </div>
          ` : "")}
        </div>
      `;

      const isRepeat = !app.rules.graduatedWarn || rm.warnings >= 1;
      const warnBtnClass = isRepeat
        ? "col-span-4 py-3.5 rounded-2xl bg-rose-500/25 border border-rose-400 text-rose-200 font-black text-xs"
        : "col-span-4 py-3.5 rounded-2xl bg-orange-500/25 border border-orange-400 text-orange-200 font-black text-xs";
      const warnBtnLabel = isRepeat ? "🚨 مخالفة تكرار ➔" : "⚠️ إنذار (1) ➔";

      document.getElementById("thumb-controls").innerHTML = `
        <div class="grid grid-cols-5 gap-1">
          <button onclick="doRoomAction('heater')"
                  class="py-2.5 rounded-2xl font-black text-[11px] border ${rm.status === "heater" ? "bg-amber-500 text-slate-950 border-amber-300" : "bg-[#0d1424] border-white/15 text-amber-200"}">
            🍳 سخان
          </button>
          <button onclick="doRoomAction('fault:ac')"
                  class="py-2.5 rounded-2xl font-black text-[11px] border ${rm.fault?.type === "ac" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#0d1424] border-white/15 text-sky-200"}">
            ❄️ مكيف
          </button>
          <button onclick="doRoomAction('fault:pl')"
                  class="py-2.5 rounded-2xl font-black text-[11px] border ${rm.fault?.type === "pl" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#0d1424] border-white/15 text-sky-200"}">
            💧 سباكة
          </button>
          <button onclick="doRoomAction('fault:el')"
                  class="py-2.5 rounded-2xl font-black text-[11px] border ${rm.fault?.type === "el" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#0d1424] border-white/15 text-sky-200"}">
            ⚡ كهرباء
          </button>
          <button onclick="doRoomAction('supply')"
                  class="py-2.5 rounded-2xl font-black text-[11px] border ${rm.supplyNeed ? "bg-indigo-500 text-white border-indigo-300" : "bg-[#0d1424] border-white/15 text-indigo-200"}">
            📦 تزويد
          </button>
        </div>

        <div class="grid grid-cols-12 gap-1.5">
          <button onclick="doRoomAction('warn_or_violate')" class="${warnBtnClass}">
            ${warnBtnLabel}
          </button>
          <button onclick="doRoomAction('locked')"
                  class="col-span-4 py-3.5 rounded-2xl bg-emerald-950/60 border border-emerald-500/50 text-emerald-200 font-black text-xs">
            🔒 مقفلة ➔
          </button>
          <button onclick="doRoomAction('clean')"
                  class="col-span-4 py-3.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm shadow-lg">
            🌟 نظيفة ➔
          </button>
        </div>
      `;
    }

    // =========================================================================
    // 2. مركز التنسيق والاستمرارية (لوحة 4 أعمدة + مواعيد .ics + واتساب + محاكاة 14 يوم)
    // =========================================================================
    function openCoordTab(t) {
      app.coord.subTab = t;
      saveApp();
      renderCoord();
    }

    function renderCoord() {
      const c = app.coord;
      const waitCount = c.tasks.filter(t => t.column === "waiting").length;
      const doingCount = c.tasks.filter(t => t.column === "doing").length;
      const kpiPill = document.getElementById("coord-kpi-pill");
      if (kpiPill) {
        kpiPill.textContent = `انتظار: ${waitCount} • جاري: ${doingCount}/3`;
        kpiPill.className = doingCount > 3
          ? "text-[10px] font-black px-2 py-0.5 rounded-lg bg-rose-500/25 border border-rose-400 text-rose-200"
          : "text-[10px] font-black px-2 py-0.5 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-200";
      }

      ["board", "schedule", "comms", "sim"].forEach(k => {
        const b = document.getElementById(`ctab-${k}`);
        const p = document.getElementById(`coord-panel-${k}`);
        if (k === c.subTab) {
          b.className = "py-2 rounded-xl bg-teal-500 text-slate-950 font-black text-[11px]";
          p.classList.remove("hidden");
        } else {
          b.className = "py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]";
          p.classList.add("hidden");
        }
      });

      if (c.subTab === "board") renderCoordBoard();
      else if (c.subTab === "schedule") renderCoordSchedule();
      else if (c.subTab === "comms") renderCoordComms();
      else renderCoordSim();
    }

    function addCoordTask() {
      const title = (document.getElementById("ct-title")?.value || "").trim();
      if (!title) { toast("اكتب عنوان المهمة أولاً"); return; }
      app.coord.tasks.unshift({
        id: "t-" + Date.now() + "-" + Math.floor(Math.random() * 999),
        title,
        room: "",
        column: document.getElementById("ct-col")?.value || "todo",
        owner: (document.getElementById("ct-owner")?.value || "فارس العصيمي").trim(),
        dueLabel: (document.getElementById("ct-due")?.value || "اليوم 5:00 م").trim(),
        urgent: false,
        updatedTs: Date.now()
      });
      saveApp();
      renderCoord();
      toast("📌 تمت إضافة البطاقة إلى اللوحة");
    }

    function moveCoordTask(taskId, targetCol) {
      const t = app.coord.tasks.find(x => x.id === taskId);
      if (!t) return;
      if (targetCol === "doing" && t.column !== "doing") {
        if (app.coord.tasks.filter(x => x.column === "doing").length >= 3) {
          toast("⚠️ تنبيه: لديك 3 مهام جارية بالفعل");
        }
      }
      t.column = targetCol;
      t.updatedTs = Date.now();
      saveApp();
      renderCoord();
    }

    function deleteCoordTask(taskId) {
      app.coord.tasks = app.coord.tasks.filter(x => x.id !== taskId);
      saveApp();
      renderCoord();
      toast("🗑️ حُذفت البطاقة");
    }

    function setBoardFilter(col) {
      app.coord.filterCol = col;
      saveApp();
      renderCoordBoard();
    }

    function syncHousingToBoard() {
      const existingRooms = new Set(app.coord.tasks.filter(t => t.column !== "done" && t.room).map(t => `${t.room}:${t.kind || ""}`));
      let added = 0;
      Object.values(app.rooms).forEach(r => {
        if (r.fault && !existingRooms.has(`${r.code}:fault`)) {
          const fm = FAULT_META[r.fault.type];
          const hrs = Math.round((Date.now() - r.fault.createdTs) / 3600000);
          app.coord.tasks.unshift({
            id: "sync-f-" + r.code + "-" + Date.now() + "-" + added,
            title: `${fm.emoji} ${fm.label} — غرفة ${r.code}`,
            room: r.code, kind: "fault", column: "waiting",
            owner: "المشغّل (الفني)",
            dueLabel: hrs > 48 ? "عاجل (+48س)" : "خلال 48س",
            urgent: hrs > 48, updatedTs: Date.now()
          });
          added += 1;
        }
        if (r.supplyNeed && !existingRooms.has(`${r.code}:supply`)) {
          app.coord.tasks.unshift({
            id: "sync-s-" + r.code + "-" + Date.now() + "-" + added,
            title: `📦 تزويد / قطع غيار — غرفة ${r.code}`,
            room: r.code, kind: "supply", column: "waiting",
            owner: "المورد / المشتريات", dueLabel: "بكرة 12:00 م",
            urgent: false, updatedTs: Date.now()
          });
          added += 1;
        }
        if ((r.status === "heater" || r.status === "warning" || r.status === "violation") && !existingRooms.has(`${r.code}:nc`)) {
          const lbl = r.status === "heater" ? "🍳 سخان غير مسلّم" : (r.status === "warning" ? "⚠️ متابعة إنذار (1)" : `🚨 مخالفة تكرار (×${r.warnings})`);
          app.coord.tasks.unshift({
            id: "sync-nc-" + r.code + "-" + Date.now() + "-" + added,
            title: `${lbl} — غرفة ${r.code}`,
            room: r.code, kind: "nc", column: "todo",
            owner: "ساكن غرفة " + r.code, dueLabel: "بكرة / بعد بكرة",
            urgent: r.status === "violation", updatedTs: Date.now()
          });
          added += 1;
        }
      });
      saveApp();
      renderCoord();
      toast(added > 0 ? `⚡ تمت مزامنة ${added} مهمة جديدة من السكن` : "✅ اللوحة محدّثة ولا توجد مهام ناقصة");
    }

    function sendProactiveForTask(taskId) {
      const t = app.coord.tasks.find(x => x.id === taskId);
      if (!t) return;
      app.coord.comms = {
        mode: "proactive",
        what: t.title,
        who: t.owner,
        when: "بكرة 10:00 ص",
        reason: `ما زالت في عمود «${t.column === "waiting" ? "بانتظار طرف آخر" : "قيد التنفيذ"}»`
      };
      app.coord.subTab = "comms";
      saveApp();
      renderCoord();
    }

    function renderCoordBoard() {
      const panel = document.getElementById("coord-panel-board");
      const c = app.coord;
      const doingCount = c.tasks.filter(t => t.column === "doing").length;
      const colsToShow = c.filterCol === "all" ? COORD_COLS : COORD_COLS.filter(x => x.id === c.filterCol);

      panel.innerHTML = `
        <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2.5 space-y-1.5">
          <div class="flex justify-between items-center gap-2">
            <span class="text-[11px] font-black text-teal-300">➕ إضافة مهمة سريعة (قاعدة 3 عناصر)</span>
            <button onclick="syncHousingToBoard()" class="px-2 py-1 rounded-lg bg-sky-500/20 border border-sky-400 text-sky-200 font-black text-[10px]">
              ⚡ اسحب من السكن
            </button>
          </div>
          <input id="ct-title" type="text" placeholder="المطلوب (مثال: تأكيد موعد المورد أو متابعة غرفة)..."
                 class="w-full bg-[#070b14] border border-white/15 rounded-xl px-2.5 py-2 text-xs font-bold text-white placeholder-slate-400" />
          <div class="grid grid-cols-3 gap-1">
            <input id="ct-owner" type="text" value="المشغّل (الفني)" placeholder="المسؤول"
                   class="bg-[#070b14] border border-white/15 rounded-xl px-2 py-1.5 text-[11px] font-bold text-white" />
            <input id="ct-due" type="text" value="بكرة 10:00 ص" placeholder="الموعد"
                   class="bg-[#070b14] border border-white/15 rounded-xl px-2 py-1.5 text-[11px] font-bold text-white" />
            <select id="ct-col" class="bg-[#070b14] border border-white/15 rounded-xl px-1.5 py-1.5 text-[11px] font-bold text-white">
              <option value="todo">مطلوب</option>
              <option value="doing">جاري</option>
              <option value="waiting">بانتظار طرف</option>
            </select>
          </div>
          <button onclick="addCoordTask()" class="w-full py-2 rounded-xl bg-teal-500 text-slate-950 font-black text-xs">
            📌 أضف للوحة
          </button>
        </div>

        ${doingCount > 3 ? `
          <div class="bg-rose-500/15 border border-rose-400/50 rounded-xl px-3 py-1.5 text-[11px] font-black text-rose-200">
            ⚠️ عندك ${doingCount} مهام جارية الآن (أكثر من حد 3 مهام) — انقل إحداها إلى «بانتظار طرف» أو أغلقها أولاً.
          </div>
        ` : ""}

        <div class="flex gap-1 overflow-x-auto no-scrollbar">
          <button onclick="setBoardFilter('all')" class="px-2.5 py-1 rounded-xl text-[10px] font-black border shrink-0 ${c.filterCol === "all" ? "bg-white text-slate-950 border-white" : "bg-[#0d1424] text-slate-300 border-white/15"}">الكل (${c.tasks.length})</button>
          ${COORD_COLS.map(col => {
            const cnt = c.tasks.filter(t => t.column === col.id).length;
            return `<button onclick="setBoardFilter('${col.id}')" class="px-2.5 py-1 rounded-xl text-[10px] font-black border shrink-0 ${c.filterCol === col.id ? "bg-teal-500 text-slate-950 border-teal-300" : "bg-[#0d1424] text-slate-300 border-white/15"}">${col.lbl} (${cnt})</button>`;
          }).join("")}
        </div>

        <div class="space-y-2">
          ${colsToShow.map(col => {
            const items = c.tasks.filter(t => t.column === col.id);
            const highlight = col.id === "waiting" ? "border-amber-400/45" : (col.id === "doing" ? "border-sky-400/35" : "border-white/10");
            return `
              <div class="bg-[#0d1424] border ${highlight} rounded-2xl p-2 space-y-1.5">
                <div class="flex justify-between items-center px-1">
                  <span class="text-xs font-black text-white">${col.lbl}</span>
                  <span class="text-[10px] font-black px-2 py-0.5 rounded-lg ${col.badge}">${items.length}</span>
                </div>
                ${items.length ? items.map(t => `
                  <div class="bg-[#070b14] border ${t.urgent ? "border-rose-400/60" : "border-white/10"} rounded-xl p-2 space-y-1.5">
                    <div class="flex justify-between items-start gap-2">
                      <div class="text-xs font-black text-slate-100 leading-snug">${esc(t.title)}</div>
                      <button onclick="deleteCoordTask('${esc(t.id)}')" class="text-[10px] text-slate-500 shrink-0">✕</button>
                    </div>
                    <div class="flex flex-wrap gap-1.5 text-[10px] text-slate-300 font-bold">
                      <span class="bg-slate-800 px-1.5 py-0.5 rounded">👤 ${esc(t.owner)}</span>
                      <span class="bg-slate-800 px-1.5 py-0.5 rounded">⏰ ${esc(t.dueLabel)}</span>
                    </div>
                    <div class="grid grid-cols-4 gap-1 pt-0.5">
                      ${COORD_COLS.filter(target => target.id !== col.id).map(target => {
                        const shortLbl = target.id === "todo" ? "مطلوب" : (target.id === "doing" ? "جاري" : (target.id === "waiting" ? "انتظار" : "تم ✅"));
                        return `<button onclick="moveCoordTask('${esc(t.id)}','${target.id}')" class="py-1 rounded-lg bg-slate-800/90 border border-white/10 text-[9px] font-black text-slate-200">${shortLbl}</button>`;
                      }).join("")}
                      <button onclick="sendProactiveForTask('${esc(t.id)}')" class="py-1 rounded-lg bg-emerald-500/20 border border-emerald-400/50 text-[9px] font-black text-emerald-200">💬 تحديث</button>
                    </div>
                  </div>
                `).join("") : `<div class="text-[10px] text-slate-500 text-center py-2">لا توجد بطاقات هنا</div>`}
              </div>
            `;
          }).join("")}
        </div>
      `;
    }

    function toggleRoutineCheck(group, id) {
      const list = group === "daily" ? app.coord.dailyChecks : app.coord.weeklyChecks;
      const item = list.find(x => x.id === id);
      if (!item) return;
      item.done = !item.done;
      saveApp();
      renderCoordSchedule();
    }

    function resetRoutineChecks(group) {
      const list = group === "daily" ? app.coord.dailyChecks : app.coord.weeklyChecks;
      list.forEach(x => { x.done = false; });
      saveApp();
      renderCoordSchedule();
      toast("🔄 تم تجديد القائمة");
    }

    function addCoordEvent() {
      const title = (document.getElementById("ev-title")?.value || "").trim();
      const timeVal = document.getElementById("ev-time")?.value || "17:00";
      const repeat = document.getElementById("ev-repeat")?.value || "daily";
      if (!title) { toast("اكتب عنوان الموعد"); return; }
      app.coord.events.push({ id: "ev-" + Date.now(), title, time: timeVal, repeat });
      saveApp();
      renderCoordSchedule();
      toast("📅 أُضيف الموعد (جاهز للتصدير لتقويم أبل)");
    }

    function deleteCoordEvent(id) {
      app.coord.events = app.coord.events.filter(x => x.id !== id);
      saveApp();
      renderCoordSchedule();
    }

    function exportAppleCalendarICS() {
      const now = new Date();
      const y = now.getFullYear();
      const m = pad2(now.getMonth() + 1);
      const d = pad2(now.getDate());
      const stamp = `${y}${m}${d}T${pad2(now.getHours())}${pad2(now.getMinutes())}00`;
      const lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0",
        "PRODID:-//Faris Al-Osaimi//Coordination v22//AR", "CALSCALE:GREGORIAN"
      ];
      app.coord.events.forEach(ev => {
        const parts = (ev.time || "17:00").split(":");
        const hh = pad2(parseInt(parts[0], 10) || 17);
        const mm = pad2(parseInt(parts[1], 10) || 0);
        const endH = pad2(Math.min(23, (parseInt(parts[0], 10) || 17)));
        const endM = pad2(Math.min(59, (parseInt(parts[1], 10) || 0) + 15));
        const rrule = ev.repeat === "daily" ? "FREQ=DAILY"
          : (ev.repeat === "weekly" ? "FREQ=WEEKLY"
          : (ev.repeat === "every5d" ? "FREQ=DAILY;INTERVAL=5" : ""));
        lines.push("BEGIN:VEVENT");
        lines.push(`UID:${ev.id}@sakan-u3-coord`);
        lines.push(`DTSTAMP:${stamp}`);
        lines.push(`DTSTART:${y}${m}${d}T${hh}${mm}00`);
        lines.push(`DTEND:${y}${m}${d}T${endH}${endM}00`);
        lines.push(`SUMMARY:${ev.title}`);
        if (rrule) lines.push(`RRULE:${rrule}`);
        lines.push("BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:تذكير مبكر: ${ev.title}`, "TRIGGER:-P1D", "END:VALARM");
        lines.push("BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:موعد قريب: ${ev.title}`, "TRIGGER:-PT1H", "END:VALARM");
        lines.push("END:VEVENT");
      });
      lines.push("END:VCALENDAR");

      const blob = new Blob([lines.join("\r\n")], { type: "text/calendar;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "sakan_u3_continuity_schedule.ics";
      a.click();
      toast("🍎 تم تنزيل ملف .ics — افتحه لإضافته لتقويم أبل");
    }

    function renderCoordSchedule() {
      const panel = document.getElementById("coord-panel-schedule");
      const c = app.coord;
      const dDone = c.dailyChecks.filter(x => x.done).length;
      const wDone = c.weeklyChecks.filter(x => x.done).length;
      const repLabel = { once: "مرة واحدة", daily: "يومياً", weekly: "أسبوعياً", every5d: "كل 5 أيام" };

      panel.innerHTML = `
        <div class="bg-[#0d1424] border border-emerald-400/35 rounded-2xl p-2.5 space-y-1.5">
          <div class="flex justify-between items-center">
            <span class="text-xs font-black text-emerald-300">🕔 روتين الإغلاق اليومي (5 د • 5:00 م)</span>
            <button onclick="resetRoutineChecks('daily')" class="text-[10px] font-black text-slate-300 underline">تصفير (${dDone}/${c.dailyChecks.length})</button>
          </div>
          <div class="space-y-1">
            ${c.dailyChecks.map(item => `
              <button onclick="toggleRoutineCheck('daily','${item.id}')"
                      class="w-full text-right rounded-xl border px-2.5 py-2 text-[11px] font-bold flex items-center gap-2 ${item.done ? "bg-emerald-500/15 border-emerald-400/50 text-emerald-200 line-through" : "bg-[#070b14] border-white/10 text-slate-200"}">
                <span>${item.done ? "✅" : "⬜"}</span>
                <span>${esc(item.text)}</span>
              </button>
            `).join("")}
          </div>
        </div>

        <div class="bg-[#0d1424] border border-sky-400/35 rounded-2xl p-2.5 space-y-1.5">
          <div class="flex justify-between items-center">
            <span class="text-xs font-black text-sky-300">📆 التثبيت الأسبوعي (15 د • خميس / أحد)</span>
            <button onclick="resetRoutineChecks('weekly')" class="text-[10px] font-black text-slate-300 underline">تصفير (${wDone}/${c.weeklyChecks.length})</button>
          </div>
          <div class="space-y-1">
            ${c.weeklyChecks.map(item => `
              <button onclick="toggleRoutineCheck('weekly','${item.id}')"
                      class="w-full text-right rounded-xl border px-2.5 py-2 text-[11px] font-bold flex items-center gap-2 ${item.done ? "bg-sky-500/15 border-sky-400/50 text-sky-200 line-through" : "bg-[#070b14] border-white/10 text-slate-200"}">
                <span>${item.done ? "✅" : "⬜"}</span>
                <span>${esc(item.text)}</span>
              </button>
            `).join("")}
          </div>
        </div>

        <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2.5 space-y-2">
          <div class="flex justify-between items-center gap-2">
            <span class="text-xs font-black text-amber-300">🍎 المواعيد المتكررة (تقويم أبل والساعة)</span>
            <button onclick="exportAppleCalendarICS()" class="px-2.5 py-1 rounded-xl bg-white text-slate-950 font-black text-[10px]">
              ⬇️ تصدير .ics
            </button>
          </div>
          <div class="space-y-1">
            ${c.events.map(ev => `
              <div class="bg-[#070b14] border border-white/10 rounded-xl px-2.5 py-1.5 flex justify-between items-center text-[11px]">
                <div>
                  <div class="font-black text-slate-100">${esc(ev.title)}</div>
                  <div class="text-[10px] text-slate-400">⏰ ${esc(ev.time)} • ${repLabel[ev.repeat] || ev.repeat} • تنبيه قبل يوم وساعة</div>
                </div>
                <button onclick="deleteCoordEvent('${esc(ev.id)}')" class="text-slate-500 px-1.5">✕</button>
              </div>
            `).join("")}
          </div>
          <div class="grid grid-cols-12 gap-1 pt-0.5">
            <input id="ev-title" type="text" placeholder="موعد أو تذكير جديد..." class="col-span-6 bg-[#070b14] border border-white/15 rounded-xl px-2 py-1.5 text-[11px] font-bold text-white placeholder-slate-400" />
            <input id="ev-time" type="time" value="17:00" class="col-span-3 bg-[#070b14] border border-white/15 rounded-xl px-1 py-1.5 text-[11px] font-bold text-white" />
            <select id="ev-repeat" class="col-span-3 bg-[#070b14] border border-white/15 rounded-xl px-1 py-1.5 text-[10px] font-bold text-white">
              <option value="daily">يومياً</option>
              <option value="weekly">أسبوعياً</option>
              <option value="every5d">كل 5 أيام</option>
              <option value="once">مرة واحدة</option>
            </select>
          </div>
          <button onclick="addCoordEvent()" class="w-full py-2 rounded-xl bg-amber-500 text-slate-950 font-black text-xs">
            ➕ إضافة موعد
          </button>
        </div>
      `;
    }

    function updateCommsField(k, v) { app.coord.comms[k] = v; saveApp(); updateCommsPreview(); }
    function setCommsMode(m) { app.coord.comms.mode = m; saveApp(); renderCoordComms(); }

    function buildCommsText() {
      const cm = app.coord.comms;
      if (cm.mode === "proactive") {
        return [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          `تحديث سريع بخصوص: *${cm.what}*`,
          `• الحالة الحالية: *${cm.reason || "ما زال قيد المتابعة مع الطرف المختص"}*`,
          `• الجهة المتابع معها: *${cm.who}*`,
          `• موعد التحديث القادم مني: *${cm.when}*`
        ].join("\n");
      }
      return [
        "السلام عليكم ورحمة الله وبركاته 🌹",
        "توثيق سريع بعد الاتفاق:",
        `• المطلوب: *${cm.what}*`,
        `• المسؤول: *${cm.who}*`,
        `• موعد التحديث / التسليم: *${cm.when}*`
      ].join("\n");
    }

    function updateCommsPreview() {
      const txt = buildCommsText();
      const box = document.getElementById("comms-preview-box");
      const link = document.getElementById("comms-wa-link");
      if (box) box.textContent = txt;
      if (link) link.href = `https://wa.me/?text=${encodeURIComponent(txt)}`;
    }

    function copyCommsText() {
      const txt = buildCommsText();
      if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
      toast("📋 تم نسخ رسالة المتابعة");
    }

    function renderCoordComms() {
      const panel = document.getElementById("coord-panel-comms");
      const cm = app.coord.comms;
      const txt = buildCommsText();

      panel.innerHTML = `
        <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2.5 space-y-2">
          <div class="grid grid-cols-2 gap-1">
            <button onclick="setCommsMode('confirm')" class="py-2 rounded-xl text-[11px] font-black border ${cm.mode === "confirm" ? "bg-teal-500 text-slate-950 border-teal-300" : "bg-[#070b14] text-slate-300 border-white/15"}">
              ✅ تثبيت اتفاق (3 عناصر)
            </button>
            <button onclick="setCommsMode('proactive')" class="py-2 rounded-xl text-[11px] font-black border ${cm.mode === "proactive" ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#070b14] text-slate-300 border-white/15"}">
              ⚡ تحديث استباقي عند التأخير
            </button>
          </div>

          <div class="space-y-1.5 text-xs">
            <input type="text" value="${esc(cm.what)}" oninput="updateCommsField('what', this.value)" placeholder="1. المطلوب بالضبط..."
                   class="w-full bg-[#070b14] border border-white/15 rounded-xl px-2.5 py-2 font-bold text-white" />
            <div class="grid grid-cols-2 gap-1.5">
              <input type="text" value="${esc(cm.who)}" oninput="updateCommsField('who', this.value)" placeholder="2. المسؤول..."
                     class="bg-[#070b14] border border-white/15 rounded-xl px-2.5 py-2 font-bold text-white" />
              <input type="text" value="${esc(cm.when)}" oninput="updateCommsField('when', this.value)" placeholder="3. موعد التحديث..."
                     class="bg-[#070b14] border border-white/15 rounded-xl px-2.5 py-2 font-bold text-white" />
            </div>
            ${cm.mode === "proactive" ? `
              <input type="text" value="${esc(cm.reason)}" oninput="updateCommsField('reason', this.value)" placeholder="سبب الانتظار / الوضع الحالي..."
                     class="w-full bg-[#070b14] border border-amber-400/40 rounded-xl px-2.5 py-2 font-bold text-amber-100" />
            ` : ""}
          </div>

          <pre id="comms-preview-box" class="bg-[#060a12] border border-white/10 rounded-xl p-2.5 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed">${esc(txt)}</pre>

          <div class="grid grid-cols-2 gap-1.5">
            <a id="comms-wa-link" href="https://wa.me/?text=${encodeURIComponent(txt)}" target="_blank"
               class="py-2.5 rounded-xl bg-[#25D366] text-slate-950 font-black text-xs text-center no-underline">
              📲 إرسال واتساب
            </a>
            <button onclick="copyCommsText()" class="py-2.5 rounded-xl bg-slate-800 border border-white/15 text-white font-black text-xs">
              📋 نسخ الرسالة
            </button>
          </div>
        </div>
      `;
    }

    function runCoordSimulation(cfg) {
      const days = 14;
      const trace = [];
      let backlog = 2, totalIncoming = 0, totalLost = 0, totalDone = 0;
      let reactiveChases = 0, proactiveUpdates = 0, cumDelayHours = 0;

      for (let d = 1; d <= days; d++) {
        const isSpike = cfg.stressSpike && (d === 4 || d === 9);
        const incoming = cfg.dailyLoad + (isSpike ? 6 : 0);
        totalIncoming += incoming;

        const forgetRate = (cfg.useBoard ? 0.05 : 0.21) + (backlog > 12 && !cfg.useBoard ? 0.08 : 0);
        const lostToday = Math.max(0, Math.round(incoming * forgetRate));
        totalLost += lostToday;

        backlog += (incoming - lostToday);
        const baseCap = Math.max(4, cfg.dailyLoad + 0.5);
        const focusFactor = cfg.useBoard ? 1.05 : 0.78;
        const reviewBoost = (cfg.useWeeklyReview && (d === 7 || d === 14)) ? 2.5 : 0;
        const cap = Math.round(baseCap * focusFactor + reviewBoost);

        const doneToday = Math.min(backlog, cap);
        backlog = Math.max(0, backlog - doneToday);
        totalDone += doneToday;

        const waitingPool = Math.round(backlog * 0.6);
        let proactiveToday = 0, reactiveToday = 0;
        if (cfg.useDaily5pm && cfg.useProactiveWA) {
          proactiveToday = waitingPool;
          reactiveToday = backlog > 10 ? 1 : 0;
        } else if (cfg.useDaily5pm || cfg.useProactiveWA) {
          proactiveToday = Math.round(waitingPool * 0.45);
          reactiveToday = Math.round(waitingPool * 0.35);
        } else {
          reactiveToday = Math.max(0, Math.round(waitingPool * 0.72) + (isSpike ? 2 : 0));
        }
        proactiveUpdates += proactiveToday;
        reactiveChases += reactiveToday;

        cumDelayHours += Math.round(10 + backlog * (cfg.useBoard ? 4.5 : 9.0));
        const lostRatio = totalLost / Math.max(1, totalIncoming);
        const chasePenalty = Math.min(35, (reactiveChases / Math.max(1, d)) * 7);
        const overloadPenalty = Math.min(25, backlog * 1.4);
        const score = Math.max(15, Math.min(99, Math.round(100 - lostRatio * 95 - chasePenalty - overloadPenalty)));
        trace.push({ day: d, isSpike, backlog, score });
      }
      return { trace, totalIncoming, totalLost, totalDone, reactiveChases, proactiveUpdates, avgDelayHours: Math.round(cumDelayHours / days), finalScore: trace[trace.length - 1].score };
    }

    function setSimCfg(key, val) { app.coord.simCfg[key] = val; saveApp(); renderCoordSim(); }

    function applySimPreset(mode) {
      const cfg = app.coord.simCfg;
      const flag = mode !== "old";
      cfg.useBoard = flag; cfg.useDaily5pm = flag; cfg.useProactiveWA = flag; cfg.useWeeklyReview = flag;
      saveApp(); renderCoordSim();
    }

    function renderCoordSim() {
      const panel = document.getElementById("coord-panel-sim");
      const cfg = app.coord.simCfg;
      const oldRes = runCoordSimulation({ dailyLoad: cfg.dailyLoad, days: 14, useBoard: false, useDaily5pm: false, useProactiveWA: false, useWeeklyReview: false, stressSpike: cfg.stressSpike });
      const curRes = runCoordSimulation(cfg);

      const W = 320, H = 128, padL = 28, padR = 12, padT = 14, padB = 22;
      const innerW = W - padL - padR, innerH = H - padT - padB;
      const toX = (i) => padL + (i / 13) * innerW;
      const toY = (score) => padT + innerH - (score / 100) * innerH;
      const oldPath = oldRes.trace.map((pt, i) => `${i === 0 ? "M" : "L"} ${toX(i).toFixed(1)} ${toY(pt.score).toFixed(1)}`).join(" ");
      const curPath = curRes.trace.map((pt, i) => `${i === 0 ? "M" : "L"} ${toX(i).toFixed(1)} ${toY(pt.score).toFixed(1)}`).join(" ");
      const spikeMarks = cfg.stressSpike ? [3, 8].map(idx => `<line x1="${toX(idx).toFixed(1)}" y1="${padT}" x2="${toX(idx).toFixed(1)}" y2="${padT + innerH}" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3 3" opacity="0.65"/>`).join("") : "";
      const levers = [
        { k: "useBoard", lbl: "لوحة 4 أعمدة (انتظار + حد 3)" },
        { k: "useDaily5pm", lbl: "إغلاق يومي 5 د (5:00 م)" },
        { k: "useProactiveWA", lbl: "تحديث استباقي قبل السؤال" },
        { k: "useWeeklyReview", lbl: "مراجعة أسبوعية (15 د)" },
        { k: "stressSpike", lbl: "🔥 ضغط مفاجئ (+6 طلبات يوم 4 و9)" }
      ];
      const deltaScore = curRes.finalScore - oldRes.finalScore;

      panel.innerHTML = `
        <div class="bg-[#0d1424] border border-teal-400/35 rounded-2xl p-2.5 space-y-2">
          <div class="flex justify-between items-center gap-1">
            <span class="text-xs font-black text-teal-300">📈 محاكاة 14 يوماً (أثر التنسيق والاستمرارية)</span>
            <div class="flex gap-1">
              <button onclick="applySimPreset('old')" class="px-2 py-0.5 rounded-lg bg-rose-500/20 border border-rose-400/50 text-rose-200 text-[9px] font-black">القديم</button>
              <button onclick="applySimPreset('new')" class="px-2 py-0.5 rounded-lg bg-emerald-500/20 border border-emerald-400/50 text-emerald-200 text-[9px] font-black">الجديد</button>
            </div>
          </div>

          <svg viewBox="0 0 ${W} ${H}" class="w-full rounded-xl bg-[#060a12] border border-white/10">
            <line x1="${padL}" y1="${toY(100)}" x2="${W - padR}" y2="${toY(100)}" stroke="#1e293b" stroke-width="1"/>
            <line x1="${padL}" y1="${toY(50)}" x2="${W - padR}" y2="${toY(50)}" stroke="#1e293b" stroke-width="1"/>
            <line x1="${padL}" y1="${toY(0)}" x2="${W - padR}" y2="${toY(0)}" stroke="#334155" stroke-width="1"/>
            ${spikeMarks}
            <path d="${oldPath}" fill="none" stroke="#f43f5e" stroke-width="2" stroke-dasharray="4 3"/>
            <path d="${curPath}" fill="none" stroke="#10b981" stroke-width="2.6"/>
            <text x="${padL - 4}" y="${toY(100) + 3}" text-anchor="end" fill="#64748b" font-size="7">100%</text>
            <text x="${padL - 4}" y="${toY(50) + 3}" text-anchor="end" fill="#64748b" font-size="7">50%</text>
            <text x="${padL - 4}" y="${toY(0) + 3}" text-anchor="end" fill="#64748b" font-size="7">0%</text>
            <text x="${toX(0)}" y="${H - 6}" text-anchor="middle" fill="#64748b" font-size="7">ي1</text>
            <text x="${toX(3)}" y="${H - 6}" text-anchor="middle" fill="#fbbf24" font-size="7">ي4</text>
            <text x="${toX(6)}" y="${H - 6}" text-anchor="middle" fill="#64748b" font-size="7">ي7</text>
            <text x="${toX(8)}" y="${H - 6}" text-anchor="middle" fill="#fbbf24" font-size="7">ي9</text>
            <text x="${toX(13)}" y="${H - 6}" text-anchor="middle" fill="#64748b" font-size="7">ي14</text>
            <text x="${W - 12}" y="11" text-anchor="end" fill="#10b981" font-size="7.5" font-weight="900">● الحالي (${curRes.finalScore}%)</text>
            <text x="${W - 135}" y="11" text-anchor="end" fill="#f43f5e" font-size="7.5" font-weight="900">┅ القديم (${oldRes.finalScore}%)</text>
          </svg>

          <div class="grid grid-cols-2 gap-1.5 text-[11px]">
            <div class="bg-[#070b14] border border-emerald-500/30 rounded-xl p-2 text-center">
              <div class="text-[9px] text-slate-400">مؤشر الاستمرارية (اليوم 14)</div>
              <div class="text-base font-black text-emerald-300">${curRes.finalScore}% <span class="text-[10px]">(${deltaScore >= 0 ? "+" : ""}${deltaScore})</span></div>
              <div class="text-[9px] text-slate-400">مقابل القديم: ${oldRes.finalScore}%</div>
            </div>
            <div class="bg-[#070b14] border border-rose-500/30 rounded-xl p-2 text-center">
              <div class="text-[9px] text-slate-400">مهام ضائعة / منسية</div>
              <div class="text-base font-black text-amber-200">${curRes.totalLost} من ${curRes.totalIncoming}</div>
              <div class="text-[9px] text-rose-300">مقابل القديم: ${oldRes.totalLost}</div>
            </div>
            <div class="bg-[#070b14] border border-sky-500/30 rounded-xl p-2 text-center">
              <div class="text-[9px] text-slate-400">مرات «سألوك قبل تبلّغ»</div>
              <div class="text-base font-black text-sky-300">${curRes.reactiveChases}</div>
              <div class="text-[9px] text-slate-400">مقابل القديم: ${oldRes.reactiveChases}</div>
            </div>
            <div class="bg-[#070b14] border border-indigo-500/30 rounded-xl p-2 text-center">
              <div class="text-[9px] text-slate-400">متوسط زمن الإغلاق (تقريبي)</div>
              <div class="text-base font-black text-indigo-300">${curRes.avgDelayHours} س</div>
              <div class="text-[9px] text-slate-400">مقابل القديم: ${oldRes.avgDelayHours} س</div>
            </div>
          </div>

          <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 space-y-1">
            <div class="flex justify-between text-[11px]">
              <span class="text-slate-300">متوسط الطلبات اليومية:</span>
              <b class="text-emerald-300">${cfg.dailyLoad} طلبات / يوم</b>
            </div>
            <input type="range" min="2" max="12" step="1" value="${cfg.dailyLoad}"
                   oninput="setSimCfg('dailyLoad', parseInt(this.value, 10))" class="w-full" />
          </div>

          <div class="grid grid-cols-1 gap-1">
            ${levers.map(l => {
              const on = Boolean(cfg[l.k]);
              return `<button onclick="setSimCfg('${l.k}', ${!on})"
                              class="w-full flex justify-between items-center rounded-xl border px-2.5 py-2 text-[11px] font-black ${on ? "bg-teal-500/15 border-teal-400 text-teal-100" : "bg-[#070b14] border-white/10 text-slate-400"}">
                        <span>${l.lbl}</span><span>${on ? "ON ✅" : "OFF ❌"}</span>
                      </button>`;
            }).join("")}
          </div>
        </div>
      `;
    }

    // =========================================================================
    // 3. مختبر المحاكيات (3D Designs + Circuits + Codeblocks)
    // =========================================================================
    function populateSimRoomSelect() {
      const sel = document.getElementById("sim-room-select");
      if (!sel) return;
      if (!sel.options.length) {
        Object.keys(app.rooms).sort().forEach(rc => {
          const opt = document.createElement("option");
          opt.value = rc;
          opt.textContent = `غرفة ${rc}`;
          sel.appendChild(opt);
        });
      }
      sel.value = app.room;
    }

    function selectSimRoom(code) {
      if (!app.rooms[code]) return;
      app.room = code;
      app.floor = app.rooms[code].floor;
      saveApp();
      renderSimulators();
    }

    function openSimTab(t) { sim.tab = t; renderSimulators(); }

    function renderSimulators() {
      populateSimRoomSelect();
      ["3d", "circuits", "codeblocks"].forEach(t => {
        const btn = document.getElementById(`stab-${t}`);
        const pnl = document.getElementById(`sim-panel-${t}`);
        if (t === sim.tab) {
          btn.className = "py-2 rounded-xl bg-sky-500 text-slate-950 font-black text-[11px]";
          pnl.classList.remove("hidden");
        } else {
          btn.className = "py-2 rounded-xl bg-slate-800 text-slate-300 font-black text-[11px]";
          pnl.classList.add("hidden");
        }
      });

      if (sim.tab === "3d") render3DDesigns();
      else if (sim.tab === "circuits") renderCircuits();
      else renderCodeblocks();
    }

    function set3DView(name) {
      sim.viewName = name;
      if (name === "top") { sim.rx = 52; sim.ry = 0; sim.scale = 0.92; }
      else if (name === "front") { sim.rx = 4; sim.ry = 0; sim.scale = 1.0; }
      else if (name === "right") { sim.rx = 18; sim.ry = -28; sim.scale = 0.92; }
      else { sim.rx = 34; sim.ry = -14; sim.scale = 0.96; }
      render3DDesigns();
    }

    function nudge3D(drx, dry, ds) {
      sim.viewName = "custom";
      sim.rx = Math.max(0, Math.min(58, sim.rx + drx));
      sim.ry = Math.max(-36, Math.min(36, sim.ry + dry));
      sim.scale = Math.max(0.76, Math.min(1.12, +(sim.scale + ds).toFixed(2)));
      render3DDesigns();
    }

    function set3DTool(tool) { sim.tool3d = tool; render3DDesigns(); }

    function tap3DRoom(code) {
      const rm = app.rooms[code];
      if (!rm) return;
      app.room = code;
      app.floor = rm.floor;
      if (sim.tool3d !== "view") {
        undoSnapshot = JSON.stringify(app);
        if (sim.tool3d === "clean") { rm.status = "clean"; rm.fault = null; rm.supplyNeed = false; rm.checkedTs = Date.now(); toast(`🌟 نظيفة (${code})`); }
        else if (sim.tool3d === "heater") { rm.status = rm.status === "heater" ? "basket" : "heater"; rm.checkedTs = Date.now(); toast(`🍳 سخان (${code})`); }
        else if (sim.tool3d === "ac") { rm.fault = rm.fault?.type === "ac" ? null : { type: "ac", createdTs: Date.now() }; rm.checkedTs = Date.now(); toast(`❄️ عطل تكييف (${code})`); }
        else if (sim.tool3d === "pl") { rm.fault = rm.fault?.type === "pl" ? null : { type: "pl", createdTs: Date.now() }; rm.checkedTs = Date.now(); toast(`💧 سباكة (${code})`); }
        else if (sim.tool3d === "supply") { rm.supplyNeed = !rm.supplyNeed; rm.checkedTs = Date.now(); toast(`📦 تزويد (${code})`); }
        else if (sim.tool3d === "locked") { rm.status = "locked"; rm.checkedTs = Date.now(); toast(`🔒 مقفلة (${code})`); }
        saveApp();
      }
      render3DDesigns();
      populateSimRoomSelect();
    }

    function room3DColor(rm) {
      if (rm.status === "violation") return "bg-rose-500 border-rose-300 text-white";
      if (rm.fault) return "bg-sky-500 border-sky-200 text-slate-950";
      if (rm.warnings >= 1) return "bg-orange-500 border-orange-200 text-slate-950";
      if (rm.status === "heater") return "bg-amber-400 border-amber-200 text-slate-950";
      if (rm.supplyNeed) return "bg-indigo-500 border-indigo-200 text-white";
      if (rm.status === "locked") return "bg-slate-600 border-slate-400 text-white";
      if (isHidden5Days(rm)) return "bg-emerald-500 border-emerald-200 text-slate-950";
      return "bg-[#1e293b] border-slate-600 text-slate-200";
    }

    function render3DDesigns() {
      const panel = document.getElementById("sim-panel-3d");
      const tools = [
        { id: "view", lbl: "👆 عرض" }, { id: "clean", lbl: "🌟 نظيفة" }, { id: "heater", lbl: "🍳 سخان" },
        { id: "ac", lbl: "❄️ مكيف" }, { id: "pl", lbl: "💧 سباكة" }, { id: "supply", lbl: "📦 تزويد" }, { id: "locked", lbl: "🔒 قفل" }
      ];
      const views = [
        { id: "top", lbl: "TOP أعلى" }, { id: "front", lbl: "FRONT أمام" },
        { id: "right", lbl: "RIGHT يمين" }, { id: "iso", lbl: "ISO مائل" }
      ];
      const gapPx = sim.viewName === "front" ? 6 : (sim.viewName === "top" ? 4 : 8);
      const sx = sim.ry < 0 ? 5 : (sim.ry > 0 ? -5 : 0);
      const sy = sim.rx > 15 ? 7 : 3;

      const floorsHtml = FLOORS.map(f => {
        const list = getFloorRooms(f.code);
        const gridCols = f.count <= 7 ? "grid-cols-7" : "grid-cols-10";
        return `
          <div class="floor-slab rounded-xl border border-sky-400/35 bg-[#0f172a]/95 p-1.5"
               style="transform: perspective(760px) rotateX(${sim.rx}deg) rotateY(${sim.ry}deg) scale(${sim.scale}); box-shadow: ${sx}px ${sy}px 0 rgba(14,116,144,0.42), ${sx * 1.6}px ${sy * 1.6}px 14px rgba(0,0,0,0.6); margin-bottom: ${gapPx}px;">
            <div class="flex justify-between items-center text-[9px] font-black text-sky-200 px-0.5 mb-1">
              <span>${f.name} (${f.short})</span>
              <span class="text-slate-400">${list.filter(isHidden5Days).length}/${f.count} منجز</span>
            </div>
            <div class="grid ${gridCols} gap-1">
              ${list.map(r => `<button onclick="tap3DRoom('${r.code}')" class="${room3DColor(r)} ${r.code === app.room ? "ring-2 ring-white scale-110 z-10" : ""} border rounded text-[8px] font-black py-1 leading-none">${r.code}</button>`).join("")}
            </div>
          </div>
        `;
      }).join("");

      const rm = app.rooms[app.room];
      panel.innerHTML = `
        <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2 space-y-1.5">
          <div class="flex justify-between items-center text-[10px] font-black text-slate-300">
            <span>🎲 View It (منظور المكعب)</span>
            <span>Move It (تدوير وتكبير)</span>
          </div>
          <div class="flex justify-between gap-1">
            <div class="grid grid-cols-4 gap-1 flex-1">
              ${views.map(v => `<button onclick="set3DView('${v.id}')" class="py-1 rounded-lg text-[9px] font-black border ${sim.viewName === v.id ? "bg-rose-500 text-white border-rose-300" : "bg-[#070b14] text-slate-300 border-white/15"}">${v.lbl}</button>`).join("")}
            </div>
            <div class="flex gap-1">
              <button onclick="nudge3D(0,-8,0)" class="px-2 py-1 rounded-lg bg-[#070b14] border border-white/15 text-[10px] font-black">◀</button>
              <button onclick="nudge3D(0,8,0)" class="px-2 py-1 rounded-lg bg-[#070b14] border border-white/15 text-[10px] font-black">▶</button>
              <button onclick="nudge3D(0,0,0.06)" class="px-2 py-1 rounded-lg bg-[#070b14] border border-white/15 text-[10px] font-black">＋</button>
              <button onclick="nudge3D(0,0,-0.06)" class="px-2 py-1 rounded-lg bg-[#070b14] border border-white/15 text-[10px] font-black">－</button>
            </div>
          </div>
          <div class="flex items-center gap-1 overflow-x-auto no-scrollbar pt-0.5">
            <span class="text-[9px] font-black text-amber-300 shrink-0">Place It:</span>
            ${tools.map(t => `<button onclick="set3DTool('${t.id}')" class="px-2 py-1 rounded-lg text-[10px] font-black shrink-0 border ${sim.tool3d === t.id ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#070b14] text-slate-300 border-white/15"}">${t.lbl}</button>`).join("")}
          </div>
        </div>

        <div class="bg-[#060b16] border border-sky-400/20 rounded-2xl p-2.5 overflow-hidden"
             style="background-image: linear-gradient(rgba(56,189,248,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.07) 1px, transparent 1px); background-size: 16px 16px;">
          ${floorsHtml}
        </div>

        <div class="bg-[#0d1424] border border-white/10 rounded-xl px-3 py-2 flex justify-between items-center text-[11px]">
          <span>غرفة <b class="text-white">${rm.code}</b> — ${rm.fault ? FAULT_META[rm.fault.type].label : (rm.status === "violation" ? "مخالفة تكرار" : (rm.status === "heater" ? "سخان" : (rm.status === "locked" ? "مقفلة" : (rm.warnings === 1 ? "إنذار 1" : (isHidden5Days(rm) ? "منجزة 5 أيام" : "جاهزة")))))}</span>
          <div class="flex gap-1.5">
            <button onclick="openSimTab('circuits')" class="px-2 py-1 rounded-lg bg-sky-500/20 border border-sky-400 text-sky-200 font-black text-[10px]">🔌 الدائرة</button>
            <button onclick="openMainTab('inspector')" class="px-2 py-1 rounded-lg bg-emerald-500 text-slate-950 font-black text-[10px]">🧭 فحص</button>
          </div>
        </div>
      `;
    }

    function setCircuitModel(m) { sim.circuitModel = m; renderCircuits(); }
    function setCircuitLoad(l) { sim.loadType = l; renderCircuits(); }
    function setGateVoltage(v) { sim.gateV = Math.max(0, Math.min(5, parseFloat(v) || 0)); renderCircuits(); }

    function applyCircuitToRoom() {
      const rm = app.rooms[app.room];
      if (!rm) return;
      const isOn = sim.gateV >= 2.0;
      undoSnapshot = JSON.stringify(app);
      if (isOn) {
        if (sim.loadType === "heater") {
          rm.status = "heater";
          toast(`🔌 تم تفعيل سخان في غرفة ${rm.code}`);
        } else {
          rm.fault = { type: sim.loadType, createdTs: Date.now() };
          toast(`🔌 تم تسجيل بلاغ ${FAULT_META[sim.loadType].label} في غرفة ${rm.code}`);
        }
      } else {
        rm.fault = null;
        if (rm.status === "heater") rm.status = "clean";
        toast(`✅ تم إيقاف الحمل وتنظيف حالة غرفة ${rm.code}`);
      }
      rm.checkedTs = Date.now();
      saveApp();
      renderCircuits();
    }

    function tapSensorButton() { doRoomAction("warn_or_violate", true); renderCircuits(); }

    function renderCircuits() {
      const panel = document.getElementById("sim-panel-circuits");
      const rm = app.rooms[app.room];
      const vgs = sim.gateV;
      const isOn = vgs >= 2.0;
      const idMa = isOn ? Math.min(850, Math.round((vgs - 2.0) * 280 + 10)) : 0;
      const loadMeta = {
        ac: { title: "مروحة التكييف", pin: "D9" },
        pl: { title: "صمام الماء (صوبر)", pin: "D10" },
        heater: { title: "جرس إنذار السخان", pin: "D11" }
      }[sim.loadType];

      let bodyHtml = "";
      if (sim.circuitModel === "nmos") {
        bodyHtml = `
          <div class="bg-[#0b1220] border border-sky-400/30 rounded-2xl p-2 space-y-2">
            <div class="flex justify-between items-center text-[10px] font-black px-0.5">
              <span class="text-sky-300">⚡ دائرة nmos111 (Arduino + 9V + NMOS + Breadboard)</span>
              <span class="px-2 py-0.5 rounded-md ${isOn ? "bg-emerald-500/20 text-emerald-300" : "bg-slate-800 text-slate-400"}">${isOn ? "ON • يمر تيار" : "OFF • قطع"}</span>
            </div>
            <svg viewBox="0 0 360 155" class="w-full rounded-xl bg-[#e2e8f0] border border-slate-300">
              <rect x="132" y="18" width="122" height="120" rx="6" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/>
              <line x1="138" y1="28" x2="248" y2="28" stroke="#ef4444" stroke-width="2"/>
              <line x1="138" y1="36" x2="248" y2="36" stroke="#2563eb" stroke-width="2"/>
              <line x1="138" y1="120" x2="248" y2="120" stroke="#ef4444" stroke-width="2"/>
              <line x1="138" y1="128" x2="248" y2="128" stroke="#2563eb" stroke-width="2"/>
              <g fill="#64748b" opacity="0.55">
                <circle cx="148" cy="56" r="1.5"/><circle cx="164" cy="56" r="1.5"/><circle cx="180" cy="56" r="1.5"/><circle cx="196" cy="56" r="1.5"/><circle cx="212" cy="56" r="1.5"/><circle cx="228" cy="56" r="1.5"/>
                <circle cx="148" cy="74" r="1.5"/><circle cx="164" cy="74" r="1.5"/><circle cx="180" cy="74" r="1.5"/><circle cx="196" cy="74" r="1.5"/><circle cx="212" cy="74" r="1.5"/><circle cx="228" cy="74" r="1.5"/>
                <circle cx="148" cy="92" r="1.5"/><circle cx="164" cy="92" r="1.5"/><circle cx="180" cy="92" r="1.5"/><circle cx="196" cy="92" r="1.5"/><circle cx="212" cy="92" r="1.5"/><circle cx="228" cy="92" r="1.5"/>
              </g>
              <rect x="8" y="34" width="96" height="92" rx="6" fill="#0284c7" stroke="#0369a1" stroke-width="2"/>
              <rect x="1" y="56" width="12" height="22" rx="2" fill="#475569"/>
              <rect x="18" y="42" width="76" height="10" rx="2" fill="#0f172a"/>
              <rect x="18" y="108" width="76" height="10" rx="2" fill="#0f172a"/>
              <rect x="34" y="70" width="46" height="22" rx="2" fill="#1e293b"/>
              <text x="57" y="84" text-anchor="middle" fill="#e0f2fe" font-size="8" font-weight="900">UNO R3</text>
              <text x="57" y="65" text-anchor="middle" fill="#bae6fd" font-size="6.5" font-weight="700">${loadMeta.pin} (PWM)</text>
              <text x="57" y="103" text-anchor="middle" fill="#bae6fd" font-size="6.5" font-weight="700">GND</text>
              <rect x="278" y="18" width="66" height="44" rx="6" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>
              <rect x="278" y="18" width="66" height="12" rx="4" fill="#d97706"/>
              <text x="311" y="45" text-anchor="middle" fill="#fbbf24" font-size="11" font-weight="900">9V</text>
              <text x="311" y="56" text-anchor="middle" fill="#94a3b8" font-size="6.5">مصدر الحمل</text>
              <rect x="174" y="66" width="38" height="26" rx="3" fill="#0f172a" stroke="${isOn ? "#10b981" : "#64748b"}" stroke-width="2"/>
              <text x="193" y="79" text-anchor="middle" fill="#f8fafc" font-size="7.5" font-weight="900">NMOS</text>
              <text x="193" y="88" text-anchor="middle" fill="#38bdf8" font-size="6">G  D  S</text>
              <rect x="148" y="96" width="18" height="8" rx="2" fill="#d6b48c" stroke="#78350f"/>
              <line x1="157" y1="104" x2="157" y2="128" stroke="#1e293b" stroke-width="1.5"/>
              <text x="157" y="114" text-anchor="middle" fill="#334155" font-size="5.5" font-weight="700">10kΩ</text>
              <circle cx="311" cy="108" r="24" fill="${isOn ? "#ecfdf5" : "#cbd5e1"}" stroke="${isOn ? "#10b981" : "#475569"}" stroke-width="2.5"/>
              <g class="${isOn ? "spin-active" : ""}">
                <line x1="311" y1="92" x2="311" y2="124" stroke="${isOn ? "#059669" : "#64748b"}" stroke-width="3" stroke-linecap="round"/>
                <line x1="295" y1="108" x2="327" y2="108" stroke="${isOn ? "#059669" : "#64748b"}" stroke-width="3" stroke-linecap="round"/>
              </g>
              <text x="311" y="144" text-anchor="middle" fill="#0f172a" font-size="7" font-weight="900">${loadMeta.title}</text>
              <path d="M 104 47 L 157 47 L 157 79 L 174 79" fill="none" stroke="${isOn ? "#f59e0b" : "#94a3b8"}" stroke-width="2.5" class="${isOn ? "wire-active" : ""}"/>
              <path d="M 104 113 L 138 128" fill="none" stroke="#1e293b" stroke-width="2"/>
              <path d="M 206 92 L 206 128 L 248 128" fill="none" stroke="#1e293b" stroke-width="2"/>
              <path d="M 278 36 L 266 36 L 266 108 L 287 108" fill="none" stroke="${isOn ? "#ef4444" : "#94a3b8"}" stroke-width="2.5" class="${isOn ? "wire-active" : ""}"/>
              <path d="M 193 66 L 193 48 L 262 48 L 262 120 L 288 120" fill="none" stroke="${isOn ? "#10b981" : "#64748b"}" stroke-width="2.5" class="${isOn ? "wire-active" : ""}"/>
            </svg>
            <div class="grid grid-cols-3 gap-1">
              <button onclick="setCircuitLoad('ac')" class="py-1.5 rounded-lg text-[10px] font-black border ${sim.loadType === "ac" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] text-slate-300 border-white/15"}">❄️ تكييف (D9)</button>
              <button onclick="setCircuitLoad('pl')" class="py-1.5 rounded-lg text-[10px] font-black border ${sim.loadType === "pl" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] text-slate-300 border-white/15"}">💧 صوبر (D10)</button>
              <button onclick="setCircuitLoad('heater')" class="py-1.5 rounded-lg text-[10px] font-black border ${sim.loadType === "heater" ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#070b14] text-slate-300 border-white/15"}">🍳 سخان (D11)</button>
            </div>
            <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 space-y-1.5">
              <div class="flex justify-between text-[11px]">
                <span class="text-slate-300">جهد بوابة NMOS (Vgs):</span>
                <b class="${isOn ? "text-emerald-300" : "text-slate-400"}">${vgs.toFixed(1)} V &nbsp;|&nbsp; التيار ≈ ${idMa} mA</b>
              </div>
              <input type="range" min="0" max="5" step="0.5" value="${vgs}" oninput="setGateVoltage(this.value)" class="w-full" />
            </div>
            <button onclick="applyCircuitToRoom()" class="w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
              ⬇️ طبّق حالة الدائرة على غرفة ${rm.code} الآن
            </button>
          </div>
        `;
      } else if (sim.circuitModel === "sensor") {
        const gOn = rm.status === "clean" && !rm.fault && rm.warnings === 0;
        const oOn = rm.warnings === 1 && rm.status !== "violation";
        const rOn = rm.status === "violation" || Boolean(rm.fault) || rm.status === "heater";
        bodyHtml = `
          <div class="bg-[#0b1220] border border-sky-400/30 rounded-2xl p-3 space-y-2.5 text-center">
            <div class="text-[11px] font-black text-sky-300">🔴 لوحة حساس وإنذار غرفة ${rm.code} (Arduino + Breadboard)</div>
            <div class="bb-pattern rounded-2xl border-2 border-slate-400 p-4 flex justify-around items-center">
              <div class="space-y-1"><div class="w-10 h-10 rounded-full mx-auto border-2 border-emerald-900 ${gOn ? "bg-emerald-400 shadow-[0_0_18px_#34d399]" : "bg-emerald-950"}"></div><div class="text-[10px] font-black text-slate-800">آمن (D4)</div></div>
              <div class="space-y-1"><div class="w-10 h-10 rounded-full mx-auto border-2 border-orange-900 ${oOn ? "bg-orange-400 led-pulse shadow-[0_0_18px_#fb923c]" : "bg-orange-950"}"></div><div class="text-[10px] font-black text-slate-800">إنذار 1 (D5)</div></div>
              <div class="space-y-1"><div class="w-10 h-10 rounded-full mx-auto border-2 border-rose-900 ${rOn ? "bg-rose-500 led-pulse shadow-[0_0_18px_#f43f5e]" : "bg-rose-950"}"></div><div class="text-[10px] font-black text-slate-800">خطر/عطل (D6)</div></div>
            </div>
            <button onclick="tapSensorButton()" class="w-full py-3 rounded-xl bg-amber-500 text-slate-950 font-black text-xs">
              🔘 اضغط زر الحساس (تجربة إنذار / تكرار على غرفة ${rm.code})
            </button>
          </div>
        `;
      } else {
        const fl = FLOORS.find(x => x.code === app.floor);
        const list = getFloorRooms(app.floor);
        bodyHtml = `
          <div class="bg-[#0b1220] border border-sky-400/30 rounded-2xl p-3 space-y-2">
            <div class="flex justify-between text-[11px] font-black">
              <span class="text-sky-300">💡 مصفوفة لمبات Breadboard — ${fl.name}</span>
              <span class="text-slate-400">${list.length} LED</span>
            </div>
            <div class="bb-pattern rounded-2xl border-2 border-slate-400 p-3 grid grid-cols-7 gap-2">
              ${list.map(r => {
                let led = "bg-slate-400";
                if (r.status === "violation") led = "bg-rose-500 led-pulse shadow-[0_0_10px_#f43f5e]";
                else if (r.fault) led = "bg-sky-500 shadow-[0_0_10px_#38bdf8]";
                else if (r.warnings === 1) led = "bg-orange-400 shadow-[0_0_10px_#fb923c]";
                else if (r.status === "heater") led = "bg-amber-400 shadow-[0_0_10px_#fbbf24]";
                else if (isHidden5Days(r)) led = "bg-emerald-500 shadow-[0_0_10px_#10b981]";
                return `<button onclick="selectSimRoom('${r.code}')" class="flex flex-col items-center gap-0.5"><span class="w-5 h-5 rounded-full border border-slate-700 ${led} ${r.code === app.room ? "ring-2 ring-slate-900 scale-110" : ""}"></span><span class="text-[8px] font-black text-slate-900">${r.code}</span></button>`;
              }).join("")}
            </div>
          </div>
        `;
      }

      panel.innerHTML = `
        <div class="grid grid-cols-3 gap-1">
          <button onclick="setCircuitModel('nmos')" class="py-1.5 rounded-xl text-[10px] font-black border ${sim.circuitModel === "nmos" ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#0d1424] text-slate-300 border-white/15"}">⚡ nmos111</button>
          <button onclick="setCircuitModel('sensor')" class="py-1.5 rounded-xl text-[10px] font-black border ${sim.circuitModel === "sensor" ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#0d1424] text-slate-300 border-white/15"}">🔘 حساس وإنذار</button>
          <button onclick="setCircuitModel('floorleds')" class="py-1.5 rounded-xl text-[10px] font-black border ${sim.circuitModel === "floorleds" ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#0d1424] text-slate-300 border-white/15"}">💡 لمبات الدور</button>
        </div>
        ${bodyHtml}
      `;
    }

    function toggleRuleBlock(key) { app.rules[key] = !app.rules[key]; saveApp(); renderCodeblocks(); }

    function runCodeblocksTest() {
      const rm = app.rooms[app.room];
      const trace = [
        `🔍 فحص الكتل على غرفة ${rm.code}:`,
        app.rules.justiceShield ? (rm.fault ? "🛡️ [درع العدالة]: يوجد عطل مفتوح ← منع أي مخالفة." : "🛡️ [درع العدالة]: لا يوجد عطل ← مسموح بالتقييم.") : "⚪ [درع العدالة]: متوقف.",
        app.rules.graduatedWarn ? (rm.warnings === 0 ? "⚠️ [التدرج]: أول مرة ← إنذار (1)." : `🚨 [التدرج]: سجل سابق (${rm.warnings}) ← مخالفة تكرار.`) : "🚨 [التدرج متوقف]: المخالفة من أول مرة.",
        app.rules.autoNmos ? ((rm.fault || rm.status === "heater") ? "⚡ [nmos111]: Gate = 5.0V (ON)." : "⚡ [nmos111]: Gate = 0.0V (OFF).") : "⚪ [nmos111]: متوقف."
      ];
      if (app.rules.hide5Days) trace.push(isHidden5Days(rm) ? "🧭 [دورة 5 أيام]: مخفية مؤقتاً." : "🧭 [دورة 5 أيام]: ظاهرة في الجولة.");
      if (app.rules.supplyToOp) trace.push(rm.supplyNeed ? "📦 [التزويد]: ستُضاف لأمر عمل المشغّل." : "📦 [التزويد]: لا يوجد نقص.");
      sim.lastTrace = trace;
      renderCodeblocks();
      toast(`▶️ اكتمل اختبار الكتل على غرفة ${rm.code}`);
    }

    function renderCodeblocks() {
      const panel = document.getElementById("sim-panel-codeblocks");
      const blocks = [
        { key: "graduatedWarn", color: "border-orange-400 bg-orange-950/30", title: "إذا (الإنذارات == 0) ← إنذار (1) وإلا ← مخالفة تكرار", sub: "Graduated Warning Block" },
        { key: "justiceShield", color: "border-sky-400 bg-sky-950/30", title: "إذا (يوجد عطل مفتوح) ← فعّل درع العدالة وامنع المخالفة", sub: "Poka-Yoke Shield Block" },
        { key: "autoNmos", color: "border-amber-400 bg-amber-950/30", title: "إذا (سخان أو عطل سباكة/تكييف) ← افتح بوابة NMOS (5V)", sub: "nmos111 Hardware Trigger Block" },
        { key: "hide5Days", color: "border-emerald-400 bg-emerald-950/30", title: "إذا (نظيفة بدون أعطال وتزويد) ← أخفِ الغرفة 5 أيام", sub: "5-Day Cycle Auto-Hide Block" },
        { key: "supplyToOp", color: "border-indigo-400 bg-indigo-950/30", title: "إذا (طلب تزويد مفتوح) ← أدرج الغرفة بأمر عمل المشغّل", sub: "Procurement Sync Block" }
      ];
      panel.innerHTML = `
        <div class="space-y-1.5">
          ${blocks.map((b, i) => {
            const on = app.rules[b.key];
            return `<button onclick="toggleRuleBlock('${b.key}')" class="w-full text-right rounded-2xl border-2 p-2.5 ${on ? b.color : "border-slate-700 bg-[#0d1424] opacity-60"}">
                      <div class="flex justify-between items-center gap-2">
                        <span class="text-xs font-black text-white">${i + 1}. ${b.title}</span>
                        <span class="text-[10px] font-black px-2 py-0.5 rounded-lg shrink-0 ${on ? "bg-emerald-500 text-slate-950" : "bg-slate-700 text-slate-300"}">${on ? "ON" : "OFF"}</span>
                      </div>
                      <div class="text-[9px] text-slate-300 mt-0.5 font-mono">${b.sub}</div>
                    </button>`;
          }).join("")}
        </div>
        <button onclick="runCodeblocksTest()" class="w-full py-3 rounded-2xl bg-purple-600 text-white font-black text-xs shadow-lg">▶️ اختبر الكتل البرمجية على غرفة ${app.room}</button>
        ${sim.lastTrace.length ? `<div class="bg-[#070b14] border border-purple-400/40 rounded-2xl p-2.5 space-y-1 text-[11px] text-slate-200">${sim.lastTrace.map(line => `<div>${esc(line)}</div>`).join("")}</div>` : ""}
      `;
    }

    // =========================================================================
    // 4. شاشة التقارير + النسب عبر 3 أيام (اليوم / بكرة / بعد بكرة) + المشروع
    // =========================================================================
    function switchReport(mode) { app.reportMode = mode; saveApp(); renderReports(); }

    function renderReports() {
      const bOp = document.getElementById("rep-tab-op");
      const bBm = document.getElementById("rep-tab-bm");
      const bCp = document.getElementById("rep-tab-cp");
      const bMx = document.getElementById("rep-tab-mx");
      const waWrap = document.getElementById("wa-report-wrapper");
      const cpWrap = document.getElementById("compliance-3day-wrapper");
      const mxWrap = document.getElementById("project-matrix-wrapper");

      [bOp, bBm, bCp, bMx].forEach(b => b.className = "py-2 rounded-2xl bg-slate-800 text-slate-300 font-black text-[10px]");
      waWrap.classList.add("hidden");
      cpWrap.classList.add("hidden");
      mxWrap.classList.add("hidden");

      if (app.reportMode === "compliance") {
        bCp.className = "py-2 rounded-2xl bg-emerald-500 text-slate-950 font-black text-[10px]";
        cpWrap.classList.remove("hidden");
        renderCompliance3Day();
        return;
      }
      if (app.reportMode === "matrix") {
        bMx.className = "py-2 rounded-2xl bg-sky-500 text-slate-950 font-black text-[10px]";
        mxWrap.classList.remove("hidden");
        renderProjectMatrix();
        return;
      }

      waWrap.classList.remove("hidden");
      const all = Object.values(app.rooms);
      const faults = all.filter(r => r.fault);
      const supplies = app.rules.supplyToOp ? all.filter(r => r.supplyNeed).map(r => r.code) : [];
      const waitingTasks = app.coord.tasks.filter(t => t.column === "waiting").length;
      let txt = "";

      if (app.reportMode === "operator") {
        bOp.className = "py-2 rounded-2xl bg-purple-600 text-white font-black text-[10px]";
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*",
          "المشرف: *فارس العصيمي*",
          "────────────────────"
        ];
        if (!faults.length && !supplies.length) {
          lines.push("✅ لا توجد أعطال صيانة أو طلبات تزويد مفتوحة حالياً.");
        } else {
          faults.forEach(r => {
            const fl = FLOORS.find(x => x.code === r.floor);
            const fm = FAULT_META[r.fault.type];
            const hrs = Math.max(1, Math.round((Date.now() - r.fault.createdTs) / 3600000));
            const lateTag = hrs > 48 ? " 🚨 [تجاوز 48س]" : "";
            lines.push(`• ${fm.emoji} غرفة *${r.code}* (${fl.urdu}) [${fm.prefix}-${r.code}] : *${fm.label}* (${fm.urdu})${lateTag} — ✅ نعم | ❌ لا`);
          });
          if (supplies.length) {
            lines.push(`• 📦 *تزويد وقطع غيار (سامان درکار):* غرف ${supplies.join("، ")}`);
          }
        }
        txt = lines.join("\n");
      } else {
        bBm.className = "py-2 rounded-2xl bg-amber-500 text-slate-950 font-black text-[10px]";
        const st = computeComplianceStats();
        const done5d = all.filter(isHidden5Days).length;
        const repeatDetails = st.violationCodes.map(c => `${c} (تكرار للمرة ${app.rooms[c].warnings})`);

        let lateCount = 0, deduction = 0;
        faults.forEach(r => {
          const hrs = (Date.now() - r.fault.createdTs) / 3600000;
          if (hrs > 48) {
            lateCount += 1;
            deduction += Math.ceil((hrs - 48) / 24) * 100;
          }
        });
        deduction = Math.min(3000, deduction);

        const dayLines = [];
        for (let i = 0; i < 3; i++) {
          const s = app.daySnapshots[i];
          if (s) {
            dayLines.push(`   - ${s.prefix} (${s.dayName} ${s.dateShort}): ممتثل *${s.compPctDecided}% (${s.complied})* | غير ممتثل *${s.nonCompPctDecided}% (${s.nonComplied})*`);
          }
        }

        txt = [
          "سعادة *أستاذ باسم السلمي* المحترم",
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "📊 *التقرير التشغيلي ونسب الامتثال — سكن جامعة 3*",
          "────────────────────",
          `• *النطاق والمدة:* فحص *${done5d} / 90 غرفة* (دورة 5 أيام)`,
          `• *نسب الامتثال (من المفحوص المؤكّد ${st.decided}):*`,
          `   - ✅ الممتثلون: *${st.decided > 0 ? st.compPctDecided + "%" : "0%"}* (${st.complied} غرفة | ${st.compPct90}% من الـ 90)`,
          `   - ⚠️ غير الممتثلين: *${st.decided > 0 ? st.nonCompPctDecided + "%" : "0%"}* (${st.nonComplied} غرفة | ${st.nonCompPct90}% من الـ 90)`,
          `   - 🛡️ محمية بعطل مفتوح: *${st.shielded}* (${st.shieldedPct90}%) | 🔒 مقفلة: *${st.locked}* (${st.lockedPct90}%) | لم تُفحص: *${st.unchecked}* (${st.uncheckedPct90}%)`,
          ...(dayLines.length ? ["• *التتبع خلال 3 أيام (اليوم / بكرة / بعد بكرة):*", ...dayLines] : []),
          `• *الصيانة والتكلفة:* *${faults.length}* أعطال | تجاوز +48س: *${lateCount}* | الحسم المستحق: *${deduction} ريال*`,
          `• *المتابعة والتنسيق:* *${waitingTasks}* مهمة في عمود «بانتظار طرف آخر»`,
          `• *تفصيل غير الممتثلين:*`,
          `   - إنذار أول (تنبيه): *${st.warningCodes.length ? st.warningCodes.join("، ") : "لا يوجد"}*`,
          `   - مخالفات مقيدة (تكرار): *${repeatDetails.length ? repeatDetails.join("، ") : "لا يوجد"}*`,
          `   - سخانات غير مسلّمة: *${st.heaterCodes.length ? st.heaterCodes.join("، ") : "لا يوجد"}*`,
          `• *التزويد والموارد:* ${supplies.length ? `مطلوب قطع غيار لغرف (${supplies.join("، ")})` : "المخزون والموارد مكتملة"}`,
          "────────────────────",
          "مقدّمه: *فارس العصيمي*"
        ].join("\n");
      }

      document.getElementById("wa-text-box").textContent = txt;
      document.getElementById("btn-direct-wa").href = `https://wa.me/?text=${encodeURIComponent(txt)}`;
    }

    // ---------- لوحة النسب والامتثال لـ 3 أيام (اليوم / بكرة / بعد بكرة) ----------
    function renderCompliance3Day() {
      const wrap = document.getElementById("compliance-3day-wrapper");
      const st = computeComplianceStats();
      const idx = app.activeDayIdx || 0;
      const curDm = getDayMeta(idx);

      // حساب التحوّل بين آخر لقطتين محفوظتين
      const savedList = [0, 1, 2].map(i => app.daySnapshots[i]).filter(Boolean);
      let diffHtml = "";
      if (savedList.length >= 2) {
        const prev = savedList[savedList.length - 2];
        const curr = savedList[savedList.length - 1];
        const prevNC = new Set(prev.nonCompliedCodes || []);
        const improved = (curr.compliedCodes || []).filter(c => prevNC.has(c));
        const persisted = (curr.nonCompliedCodes || []).filter(c => prevNC.has(c));
        const deltaPct = curr.compPctDecided - prev.compPctDecided;
        diffHtml = `
          <div class="bg-[#0d1424] border border-teal-400/40 rounded-2xl p-2.5 space-y-1 text-[11px]">
            <div class="font-black text-teal-300">🔁 المقارنة بين ${prev.prefix} ← ${curr.prefix}:</div>
            <div>• تغيّر نسبة الامتثال: <b class="${deltaPct >= 0 ? "text-emerald-300" : "text-rose-300"}">${deltaPct >= 0 ? "+" : ""}${deltaPct}%</b> (${prev.compPctDecided}% ← ${curr.compPctDecided}%)</div>
            <div>• تحوّلوا إلى ممتثلين ✅: <b class="text-emerald-300">${improved.length ? improved.join("، ") : "لا يوجد"}</b></div>
            <div>• استمروا غير ممتثلين 🚨: <b class="text-rose-300">${persisted.length ? persisted.join("، ") : "لا يوجد"}</b></div>
          </div>
        `;
      }

      wrap.innerHTML = `
        <!-- بطاقة الملخص الحي بنفس الأرقام (90 غرفة) -->
        <div class="bg-[#0d1424] border border-emerald-400/35 rounded-2xl p-2.5 space-y-2">
          <div class="flex justify-between items-center">
            <span class="text-xs font-black text-emerald-300">📊 النسب الحية (إجمالي 90 غرفة ثابت)</span>
            <button onclick="resetPlanStartToday()" class="text-[10px] text-slate-400 underline font-bold">ضبط البداية: اليوم</button>
          </div>

          <div class="grid grid-cols-2 gap-1.5 text-center">
            <div class="bg-[#070b14] border border-emerald-500/35 rounded-xl p-2">
              <div class="text-[10px] text-slate-400 font-bold">✅ الممتثلون (من المفحوص)</div>
              <div class="text-2xl font-black text-emerald-300">${st.decided > 0 ? st.compPctDecided + "%" : "0%"}</div>
              <div class="text-[10px] text-slate-300">${st.complied} غرفة • ${st.compPct90}% من الـ 90</div>
            </div>
            <div class="bg-[#070b14] border border-rose-500/35 rounded-xl p-2">
              <div class="text-[10px] text-slate-400 font-bold">⚠️ غير الممتثلين (من المفحوص)</div>
              <div class="text-2xl font-black text-rose-300">${st.decided > 0 ? st.nonCompPctDecided + "%" : "0%"}</div>
              <div class="text-[10px] text-slate-300">${st.nonComplied} غرفة • ${st.nonCompPct90}% من الـ 90</div>
            </div>
          </div>

          <div class="grid grid-cols-3 gap-1 text-center text-[10px] font-bold">
            <div class="bg-[#070b14] rounded-lg py-1.5 border border-sky-500/30 text-sky-200">🛡️ درع عطل: <b>${st.shielded}</b> (${st.shieldedPct90}%)</div>
            <div class="bg-[#070b14] rounded-lg py-1.5 border border-slate-600 text-slate-200">🔒 مقفلة: <b>${st.locked}</b> (${st.lockedPct90}%)</div>
            <div class="bg-[#070b14] rounded-lg py-1.5 border border-white/10 text-slate-300">⏳ متبقي: <b>${st.unchecked}</b> (${st.uncheckedPct90}%)</div>
          </div>

          <div class="text-[10px] text-slate-300 bg-[#070b14] rounded-xl px-2.5 py-1.5">
            غير الممتثلين = <b class="text-amber-300">سخان (${st.heaterCodes.length})</b> + <b class="text-orange-300">إنذار أول (${st.warningCodes.length})</b> + <b class="text-rose-300">مخالفة تكرار (${st.violationCodes.length})</b>
          </div>
        </div>

        <!-- تتبع 3 أيام: اليوم ← بكرة ← بعد بكرة -->
        <div class="bg-[#0d1424] border border-sky-400/35 rounded-2xl p-2.5 space-y-2">
          <div class="text-xs font-black text-sky-300">📅 سجل المتابعة لـ 3 أيام (اليوم / بكرة / بعد بكرة)</div>
          <div class="grid grid-cols-3 gap-1.5">
            ${[0, 1, 2].map(i => {
              const dm = getDayMeta(i);
              const snap = app.daySnapshots[i];
              const isAct = idx === i;
              return `
                <button onclick="setActiveDayIdx(${i})"
                        class="rounded-xl p-2 text-center border ${isAct ? "border-emerald-400 bg-emerald-500/15" : "border-white/10 bg-[#070b14]"}">
                  <div class="text-[11px] font-black text-white">${dm.prefix}</div>
                  <div class="text-[9px] text-slate-400">${dm.dayName} ${dm.dateShort}</div>
                  ${snap
                    ? `<div class="text-[10px] font-black text-emerald-300 mt-1">✅ ${snap.compPctDecided}% (${snap.complied})</div>
                       <div class="text-[10px] font-black text-rose-300">⚠️ ${snap.nonCompPctDecided}% (${snap.nonComplied})</div>`
                    : `<div class="text-[9px] text-slate-500 mt-1">لم تُحفظ لقطة</div>`}
                </button>
              `;
            }).join("")}
          </div>

          <div class="grid grid-cols-2 gap-1.5">
            <button onclick="saveDaySnapshot(${idx}, false)" class="py-2 rounded-xl bg-sky-500 text-slate-950 font-black text-[11px]">
              💾 حفظ لقطة ${curDm.prefix} فقط
            </button>
            <button onclick="saveDaySnapshot(${idx}, true)" class="py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-[11px]">
              ${idx < 2 ? `➡️ حفظ وترحيل لـ ${getDayMeta(idx + 1).prefix}` : "💾 حفظ الإغلاق النهائي"}
            </button>
          </div>
          <button onclick="openMainTab('inspector'); setRoundFilter('nonComplied');"
                  class="w-full py-2 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-[11px]">
            🎯 افتح الجولة بفلتر «غير الممتثلين فقط» (${st.nonComplied} غرفة)
          </button>
        </div>

        ${diffHtml}

        <!-- تفصيل الأدوار الستة بنفس الأرقام (19, 19, 19, 19, 7, 7) -->
        <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2.5 space-y-1.5">
          <div class="text-xs font-black text-amber-300">🏢 النسب لكل دور (المجموع 90 غرفة)</div>
          <div class="space-y-1 text-[10px]">
            ${st.perFloor.map(f => `
              <div class="bg-[#070b14] border border-white/10 rounded-xl px-2 py-1.5 flex items-center justify-between gap-2">
                <span class="font-black text-white w-14 shrink-0">${f.short} (${f.total})</span>
                <div class="flex-1 flex gap-1.5 font-bold justify-center">
                  <span class="text-emerald-300">✅${f.complied}</span>
                  <span class="text-rose-300">⚠️${f.nonComplied}</span>
                  <span class="text-sky-300">🛡️${f.shielded}</span>
                  <span class="text-slate-300">🔒${f.locked}</span>
                  <span class="text-slate-500">⏳${f.unchecked}</span>
                </div>
                <span class="font-black w-12 text-left ${f.pctDecided === null ? "text-slate-500" : (f.pctDecided >= 80 ? "text-emerald-300" : "text-amber-300")}">
                  ${f.pctDecided === null ? "—" : f.pctDecided + "%"}
                </span>
              </div>
            `).join("")}
          </div>
        </div>
      `;
    }

    function renderProjectMatrix() {
      const st = computeComplianceStats();
      const all = Object.values(app.rooms);
      const done5d = all.filter(isHidden5Days).length;
      const faults = all.filter(r => r.fault);
      const supplies = all.filter(r => r.supplyNeed).map(r => r.code);
      const waitingCnt = app.coord.tasks.filter(t => t.column === "waiting").length;

      let deduction = 0;
      faults.forEach(r => {
        const hrs = (Date.now() - r.fault.createdTs) / 3600000;
        if (hrs > 48) deduction += Math.ceil((hrs - 48) / 24) * 100;
      });
      deduction = Math.min(3000, deduction);

      document.getElementById("project-matrix-wrapper").innerHTML = `
        <div class="bg-[#0d1424] border border-sky-400/30 rounded-2xl p-2.5 space-y-1.5">
          <div class="text-[11px] font-black text-sky-300">⬆️ قيود المشروع الأربعة (مباشر من البيانات الحية):</div>
          <div class="grid grid-cols-2 gap-1.5 text-xs">
            <div class="bg-[#070b14] border border-white/10 rounded-xl p-2"><div class="text-[10px] text-slate-400">1. النطاق (Scope)</div><b class="text-white">${done5d} / 90 غرفة (6 أدوار)</b></div>
            <div class="bg-[#070b14] border border-white/10 rounded-xl p-2"><div class="text-[10px] text-slate-400">2. المدة (Time)</div><b class="text-amber-300">دورة 5 أيام • SLA 48س</b></div>
            <div class="bg-[#070b14] border border-white/10 rounded-xl p-2"><div class="text-[10px] text-slate-400">3. التكلفة (Cost)</div><b class="text-rose-300">حسم التأخير: ${deduction} ريال</b></div>
            <div class="bg-[#070b14] border border-white/10 rounded-xl p-2"><div class="text-[10px] text-slate-400">4. الجودة (Quality)</div><b class="text-emerald-300">امتثال ${st.decided > 0 ? st.compPctDecided + "%" : "—"}</b></div>
          </div>
        </div>
        <div class="bg-gradient-to-l from-teal-600/30 via-emerald-600/30 to-sky-600/30 border border-emerald-400/50 rounded-xl py-1.5 px-3 text-center text-[11px] font-black text-white">
          🔗 ربط العناصر: الجولة + النسب (3 أيام) + التنسيق (${waitingCnt} انتظار) + المحاكيات + التقارير
        </div>
        <div class="bg-[#0d1424] border border-emerald-400/30 rounded-2xl p-2.5 space-y-1.5 text-[11px]">
          <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 flex justify-between"><span class="text-slate-400">5. الموارد:</span><b class="text-slate-200">المشرف + الفني + سبت المُسلّم</b></div>
          <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 flex justify-between"><span class="text-slate-400">6. التواصل:</span><b class="text-sky-300">واتساب (3 عناصر + أردو) + .ics</b></div>
          <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 flex justify-between"><span class="text-slate-400">7. المخاطر:</span><b class="text-amber-200">⚠️ ${st.warningCodes.length} إنذار • 🚨 ${st.violationCodes.length} تكرار • 🔥 ${st.heaterCodes.length} سخان</b></div>
          <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 flex justify-between"><span class="text-slate-400">8. التزويد:</span><b class="text-indigo-300">${supplies.length ? `غرف (${supplies.join("، ")})` : "لا يوجد نقص حالياً"}</b></div>
          <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 flex justify-between"><span class="text-slate-400">9. المعنيون:</span><b class="text-emerald-200">أ. باسم السلمي • المشرف • الفني • السكان</b></div>
        </div>
      `;
    }

    function copyReportText() {
      const txt = document.getElementById("wa-text-box").textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
      toast("📋 تم نسخ التقرير!");
    }

    function startNewCycle() {
      Object.values(app.rooms).forEach(r => { r.checkedTs = 0; });
      saveApp();
      openMainTab("inspector");
      toast("🔄 بدأت دورة فحص جديدة (5 أيام) مع حفظ الإنذارات واللقطات");
    }

    function clearAllWarnings() {
      Object.values(app.rooms).forEach(r => {
        r.warnings = 0;
        if (r.status === "warning" || r.status === "violation") r.status = "clean";
      });
      saveApp();
      renderReports();
      toast("🧹 تم تصفير جميع الإنذارات والمخالفات");
    }

    function renderResidentMode(roomCode) {
      document.getElementById("inspector-screen").classList.add("hidden");
      document.getElementById("coord-screen").classList.add("hidden");
      document.getElementById("simulators-screen").classList.add("hidden");
      document.getElementById("reports-screen").classList.add("hidden");
      document.querySelector("nav").classList.add("hidden");

      const resEl = document.getElementById("resident-screen");
      resEl.classList.remove("hidden");
      const rm = app.rooms[roomCode];
      const fl = FLOORS.find(x => x.code === rm.floor);

      resEl.innerHTML = `
        <div class="bg-[#0d1424] border border-white/15 rounded-2xl p-4 text-center space-y-1.5">
          <div class="text-xs text-slate-400">سكن جامعة 3 • بوابة الغرفة</div>
          <div class="text-5xl font-black text-white">${rm.code}</div>
          <div class="text-xs text-emerald-300 font-bold">${fl.name} • ${fl.urdu}</div>
        </div>
        <div class="space-y-2">
          <button onclick="residentTap('${rm.code}','ac')" class="w-full py-3.5 rounded-2xl bg-sky-500 text-slate-950 font-black text-sm">❄️ بلاغ تكييف (AC Issue)</button>
          <button onclick="residentTap('${rm.code}','pl')" class="w-full py-3.5 rounded-2xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-sm">💧 بلاغ سباكة (Plumbing)</button>
          <button onclick="residentTap('${rm.code}','basket')" class="w-full py-3.5 rounded-2xl bg-amber-500 text-slate-950 font-black text-sm">📥 وضعت السخان في سبت المُسلّم</button>
        </div>
      `;
    }

    function residentTap(code, kind) {
      const rm = app.rooms[code];
      if (!rm) return;
      if (kind === "basket") {
        rm.status = "basket";
        toast("✅ تم توثيق وضع السخان في السبت، شكراً لتعاونك!");
      } else {
        rm.fault = { type: kind, createdTs: Date.now() };
        toast("✅ تم إرسال بلاغ الصيانة للمشرف والفني!");
      }
      saveApp();
    }

    if (INIT_ROOM && app.rooms[INIT_ROOM]) {
      if (INIT_ACTION === "basket") {
        app.rooms[INIT_ROOM].status = "basket";
        saveApp();
      } else if (INIT_ACTION === "verify") {
        app.rooms[INIT_ROOM].fault = null;
        saveApp();
      }
      renderResidentMode(INIT_ROOM);
    } else {
      renderInspector(false);
    }
  </script>
</body>
</html>
"""

if ss.adm_ok:
    CURRENT_ROLE = "owner"
elif ss.role in ("manager", "assistant", "tech"):
    CURRENT_ROLE = ss.role
elif ROOM:
    CURRENT_ROLE = "resident"
elif not RBAC_ON:
    CURRENT_ROLE = "owner"
else:
    CURRENT_ROLE = "guest"

PAGE = (
    HTML_APP.replace("__ROOM__", ROOM)
    .replace("__ACTION__", ACTION)
)

if hasattr(st, "iframe"):
    st.iframe(PAGE, height=780)
else:
    components.html(PAGE, height=780, scrolling=True)
