import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# منظومة إدارة سكن جامعة 3 — الإصدار الميداني العلمي v17.0 (Mobile-First)
# بدون NFC • جولات ذكية (5 أيام) • حوكمة المقاول (SLA 48h) • تقارير علمية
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
    page_title="سكن جامعة 3 | المنظومة الميدانية العلمية v17.0",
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
    min-height: 98vh !important;
    border: none !important;
    display: block !important;
}
div[data-testid="stExpander"] {
    max-width: 560px;
    margin: 6px auto 0 auto;
    background: #0f172a;
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 14px;
}
div[data-testid="stExpander"] * { color: #e2e8f0; font-family: 'Cairo', sans-serif; }
div[data-testid="stExpander"] input { background: #1e293b !important; color: #ffffff !important; }
div[data-testid="stExpander"] button { background: #10b981 !important; color: #022c22 !important; font-weight: 900; border: 0; }
div[data-testid="stExpander"] button * { color: #022c22 !important; }
</style>
''',
    unsafe_allow_html=True,
)

# ---------------- بوابة الإدارة والصلاحيات على الخادم ----------------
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
if _qp("basket") == "1":
    START_ACTION = "basket"
elif _qp("verify") == "1":
    START_ACTION = "verify"
else:
    START_ACTION = ""

try:
    _host = str(st.context.headers.get("Host", ""))
except Exception:
    _host = ""
APP_HOST = _host if re.fullmatch(r"[A-Za-z0-9.\-]{1,200}(:[0-9]{1,5})?", _host) else ""
RESIDENT_LINK = bool(ROOM) and not ss.adm_ok and not ss.role

if not RESIDENT_LINK:
    with st.expander("🔐 بوابة الصلاحيات (التحقق على الخادم)", expanded=False):
        if ss.adm_ok:
            st.success("✅ صلاحية المالك مفعّلة.")
            if st.button("🚪 تسجيل خروج"):
                ss.adm_ok = False
                st.rerun()
        elif ss.role:
            st.success(f"✅ الدور النشط: {ss.role}")
            if st.button("🚪 تسجيل خروج", key="role_out"):
                ss.role = ""
                st.rerun()
        else:
            wait = int(ss.adm_lock - time.time())
            if wait > 0:
                st.error(f"🔒 مقفل مؤقتاً. حاول بعد {wait} ثانية.")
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
                            st.error("🔒 قفل 60 ثانية بعد 3 محاولات خاطئة.")
                        else:
                            st.error(f"❌ رمز خاطئ ({ss.adm_fails}/3)")
            if not PIN_FROM_SECRETS:
                st.caption("⚠️ الرمز الافتراضي نشط. عرّف MAQSOOM_PIN في Secrets.")

HTML_APP = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>سكن جامعة 3 | المنظومة الميدانية العلمية v17.0</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      font-family: 'Cairo', -apple-system, BlinkMacSystemFont, sans-serif;
      background: #050811;
      color: #f8fafc;
      margin: 0;
      padding: 0;
      overflow-x: hidden;
    }
    button:active { transform: scale(0.97); }
    .card {
      background: #0d1424;
      border: 1px solid rgba(56, 189, 248, 0.2);
    }
    .custom-scroll::-webkit-scrollbar { width: 4px; height: 4px; }
    .custom-scroll::-webkit-scrollbar-track { background: #070b14; }
    .custom-scroll::-webkit-scrollbar-thumb { background: #334155; border-radius: 6px; }
  </style>
</head>
<body class="min-h-screen pb-20">

  <div id="app" class="max-w-[540px] mx-auto px-2.5 pt-2.5 space-y-2.5">

    <!-- =================================================================== -->
    <!-- 1. الشريط العلوي للجوال: مؤشرات الأداء العلمية الحية (90 غرفة)      -->
    <!-- =================================================================== -->
    <header class="card rounded-2xl p-2.5 shadow-xl space-y-2">
      <div class="flex justify-between items-center">
        <div>
          <div class="text-sm font-black text-white flex items-center gap-1.5">
            <span>🏢 سكن جامعة 3</span>
            <span class="text-[10px] bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-1.5 py-0.5 rounded-md">v17.0</span>
          </div>
          <div id="today-date-lbl" class="text-[10px] text-slate-400 font-bold">المشرف: فارس العصيمي • حفظ تلقائي على الجوال</div>
        </div>
        <button onclick="advanceOneDay()" class="px-2.5 py-1.5 rounded-xl bg-slate-800 border border-white/15 text-sky-200 font-black text-[11px]" title="محاكاة مرور 24 ساعة لاختبار المهلة والحسم">
          ⏱️ +24 ساعة
        </button>
      </div>

      <!-- 4 مؤشرات علمية أساسية للجوال -->
      <div class="grid grid-cols-4 gap-1 text-center">
        <div class="bg-[#070b14] border border-emerald-500/30 rounded-xl py-1.5 px-1">
          <div class="text-[9px] text-slate-400 font-bold">الانضباط</div>
          <div id="kpi-compliance" class="text-sm font-black text-emerald-300">96%</div>
        </div>
        <div class="bg-[#070b14] border border-teal-500/30 rounded-xl py-1.5 px-1">
          <div class="text-[9px] text-slate-400 font-bold">التعاون</div>
          <div id="kpi-coop" class="text-sm font-black text-teal-300">92%</div>
        </div>
        <div class="bg-[#070b14] border border-sky-500/30 rounded-xl py-1.5 px-1">
          <div class="text-[9px] text-slate-400 font-bold">أعطال / +48س</div>
          <div id="kpi-faults" class="text-sm font-black text-sky-300">2 / 1</div>
        </div>
        <div class="bg-[#070b14] border border-amber-500/30 rounded-xl py-1.5 px-1">
          <div class="text-[9px] text-slate-400 font-bold">حسم المقاول</div>
          <div id="kpi-deduction" class="text-sm font-black text-amber-300">100 ر</div>
        </div>
      </div>
    </header>

    <div id="toast-box"></div>

    <!-- =================================================================== -->
    <!-- 2. شريط التنقل السفلي الثابت للإبهام (Thumb-Zone Navigation)         -->
    <!-- =================================================================== -->
    <nav class="fixed bottom-0 left-0 right-0 z-40 bg-[#090e1a]/95 backdrop-blur border-t border-white/15">
      <div class="max-w-[540px] mx-auto grid grid-cols-4 gap-1 p-1.5">
        <button onclick="setTab('round')" id="nav-round" class="nav-btn py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-[11px]">
          🧭 الجولة
        </button>
        <button onclick="setTab('building')" id="nav-building" class="nav-btn py-2 rounded-xl bg-slate-900 text-slate-300 font-black text-[11px]">
          🏗️ المبنى (90)
        </button>
        <button onclick="setTab('resident')" id="nav-resident" class="nav-btn py-2 rounded-xl bg-slate-900 text-slate-300 font-black text-[11px]">
          📲 بوابة الساكن
        </button>
        <button onclick="setTab('reports')" id="nav-reports" class="nav-btn py-2 rounded-xl bg-slate-900 text-slate-300 font-black text-[11px]">
          📊 التقارير
        </button>
      </div>
    </nav>

    <!-- =================================================================== -->
    <!-- التبويب 1: الجولة الميدانية الذكية للجوال                           -->
    <!-- =================================================================== -->
    <section id="tab-round" class="tab-view space-y-2.5">
      <!-- اختيار الدور -->
      <div class="card rounded-2xl p-2.5 space-y-2">
        <div class="flex justify-between items-center text-xs font-black">
          <span class="text-slate-300">اختر الدور الميداني:</span>
          <label class="flex items-center gap-1.5 text-[11px] text-emerald-300 cursor-pointer">
            <input type="checkbox" id="chk-hide-5d" checked onchange="state.hideCompleted=this.checked; renderRoundTab();" />
            إخفاء المفحوصة (5 أيام)
          </label>
        </div>
        <div id="floor-pills" class="grid grid-cols-6 gap-1"></div>
      </div>

      <!-- ملخص الدور الحالي + حصر السخانات الخاص بالدور فقط -->
      <div id="floor-scoped-summary"></div>

      <!-- بطاقة الفحص السريع للغرفة المختارة -->
      <div id="active-room-card" class="card rounded-2xl p-3 space-y-2.5 border-2 border-emerald-400/40"></div>

      <!-- شبكة غرف الدور + زر أقرب غرفة غير مفحوصة -->
      <div class="card rounded-2xl p-2.5 space-y-2">
        <div class="flex justify-between items-center gap-2">
          <span id="floor-grid-title" class="text-xs font-black text-sky-300">غرف الدور المتبقية للفحص</span>
          <button onclick="jumpToNearestUnchecked()" class="px-3 py-1.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
            🎯 أقرب غرفة غير مفحوصة
          </button>
        </div>
        <div id="floor-rooms-grid" class="grid grid-cols-5 gap-1.5"></div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- التبويب 2: الخريطة المعمارية الكاملة (90 غرفة) + كاشف باريتو 80/20  -->
    <!-- =================================================================== -->
    <section id="tab-building" class="tab-view hidden space-y-2.5">
      <div id="pareto-alert-box"></div>
      <div id="full-building-map" class="space-y-2"></div>
    </section>

    <!-- =================================================================== -->
    <!-- التبويب 3: بوابة الساكن الذكية (QR / رابط مباشر — بدون NFC)         -->
    <!-- =================================================================== -->
    <section id="tab-resident" class="tab-view hidden space-y-2.5">
      <div class="card rounded-2xl p-3 space-y-2.5">
        <div class="flex justify-between items-center gap-2 border-b border-white/10 pb-2">
          <div class="flex items-center gap-1.5">
            <span class="text-xs font-black text-emerald-300">📲 بوابة الغرفة (QR):</span>
            <select id="res-room-picker" onchange="state.selectedRoom=this.value; renderAll();" class="bg-[#161f30] border border-white/15 rounded-lg px-2 py-1 text-xs font-black text-white"></select>
          </div>
          <div class="flex gap-1">
            <button onclick="setResLang('ar')" id="rlang-ar" class="px-2 py-1 rounded-lg bg-emerald-500 text-slate-950 font-black text-[10px]">عربي</button>
            <button onclick="setResLang('ur')" id="rlang-ur" class="px-2 py-1 rounded-lg bg-slate-800 text-slate-300 font-black text-[10px]">اردو</button>
            <button onclick="setResLang('en')" id="rlang-en" class="px-2 py-1 rounded-lg bg-slate-800 text-slate-300 font-black text-[10px]">EN</button>
          </div>
        </div>

        <div id="resident-portal-body"></div>
      </div>

      <!-- مولّد رابط الغرفة المباشر ورمز QR للطباعة أو الإرسال -->
      <div id="room-qr-card" class="card rounded-2xl p-3 space-y-2 text-center"></div>
    </section>

    <!-- =================================================================== -->
    <!-- التبويب 4: التقارير العلمية المنطقية ونسخ واتساب                   -->
    <!-- =================================================================== -->
    <section id="tab-reports" class="tab-view hidden space-y-2.5">
      <div class="card rounded-2xl p-3 space-y-2.5">
        <div class="text-xs font-black text-sky-300">📊 اختر نوع التقرير العلمي:</div>
        <div class="grid grid-cols-3 gap-1.5">
          <button onclick="setReportType('operator')" id="rep-btn-operator" class="py-2.5 px-1.5 rounded-xl bg-purple-600/30 border border-purple-400 text-purple-100 font-black text-[11px]">
            👷 أمر عمل (أردو)
          </button>
          <button onclick="setReportType('basem')" id="rep-btn-basem" class="py-2.5 px-1.5 rounded-xl bg-amber-600/30 border border-amber-400 text-amber-100 font-black text-[11px]">
            🏛️ تقرير أ. باسم
          </button>
          <button onclick="setReportType('round')" id="rep-btn-round" class="py-2.5 px-1.5 rounded-xl bg-emerald-600/30 border border-emerald-400 text-emerald-100 font-black text-[11px]">
            🧭 ملخص الجولة
          </button>
        </div>

        <pre id="report-preview" class="bg-[#060a12] border border-white/10 rounded-xl p-3 text-xs text-slate-200 whitespace-pre-wrap font-sans leading-relaxed max-h-80 overflow-y-auto custom-scroll"></pre>

        <div class="grid grid-cols-2 gap-2">
          <button onclick="copyCurrentReport()" class="py-3 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
            📋 نسخ التقرير لواتساب
          </button>
          <button onclick="exportJsonBackup()" class="py-3 rounded-xl bg-slate-800 border border-white/15 text-sky-200 font-black text-xs">
            💾 نسخ احتياطي (JSON)
          </button>
        </div>
      </div>

      <!-- إعدادات الحوكمة والتصفير -->
      <div class="card rounded-2xl p-3 space-y-2 text-xs">
        <div class="font-black text-amber-300">⚙️ ضوابط الحوكمة المفعّلة:</div>
        <label class="flex items-center justify-between bg-[#070b14] p-2 rounded-xl cursor-pointer">
          <span>🛡️ درع العدالة (منع مخالفة الغرف ذات الأعطال المفتوحة)</span>
          <input type="checkbox" id="chk-shield" checked onchange="state.justiceShield=this.checked; saveState(); renderAll();" />
        </label>
        <div class="grid grid-cols-2 gap-2 pt-1">
          <button onclick="startNew5DayCycle()" class="py-2 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-200 font-black text-xs">
            🔄 بدء دورة فحص (5 أيام)
          </button>
          <button onclick="resetAllData()" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">
            🗑️ تصفير البيانات الافتراضية
          </button>
        </div>
      </div>
    </section>

  </div>

  <script>
    const FLOORS = [
      { code: "6", short: "د4", name: "الدور الرابع", urdu: "چوتھی منزل 4", count: 19 },
      { code: "5", short: "د3", name: "الدور الثالث", urdu: "تیسری منزل 3", count: 19 },
      { code: "4", short: "د2", name: "الدور الثاني", urdu: "دوسری منزل 2", count: 19 },
      { code: "3", short: "د1", name: "الدور الأول",  urdu: "پہلی منزل 1",  count: 19 },
      { code: "2", short: "M",  name: "الدور M",      urdu: "ایم فلور M",     count: 7 },
      { code: "1", short: "M2", name: "الدور M2",     urdu: "ایم ٹو فلور M2", count: 7 }
    ];

    const FAULTS = [
      { id: "ac", item: "تكييف", emoji: "❄️", urdu: "اے سی ٹھیک کرنا ہے", en: "AC Issue", prefix: "AC" },
      { id: "pl", item: "سباكة / صوبر", emoji: "💧", urdu: "پانی لیکج / صوبر ٹھیک کرنا ہے", en: "Plumbing / Float", prefix: "PL" },
      { id: "el", item: "كهرباء / فيش", emoji: "⚡", urdu: "بجلی / ساکٹ ٹھیک کرنا ہے", en: "Electrical", prefix: "EL" },
      { id: "ps", item: "مكافحة حشرات", emoji: "🪲", urdu: "کیڑے مار اسپرے کرنا ہے", en: "Pest Control", prefix: "PS" }
    ];

    const INIT_ROOM = "__ROOM__";
    const INIT_ACTION = "__ACTION__";
    const APP_HOST = "__HOST__";
    const STORAGE_KEY = "sakan_u3_v17_state";

    function buildDefaultState() {
      const rooms = {};
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          rooms[code] = {
            code,
            floor: f.code,
            status: "clean", // clean | heater | basket | violation | locked
            fault: null,     // { id, item, emoji, hoursOpen, stage }
            inspectedAtHour: -999
          };
        }
      });

      // حالات أولية واقعية للتجربة الفورية
      rooms["304"].fault = { id: "ac", item: "تكييف", emoji: "❄️", hoursOpen: 8, stage: 2 };
      rooms["404"].fault = { id: "pl", item: "سباكة / صوبر", emoji: "💧", hoursOpen: 54, stage: 3 };
      rooms["407"].fault = { id: "pl", item: "سباكة / صوبر", emoji: "💧", hoursOpen: 14, stage: 4 };
      rooms["102"].status = "heater";
      rooms["205"].status = "locked";

      return {
        tab: "round",
        activeFloor: "3",
        selectedRoom: "304",
        resLang: "ar",
        reportType: "basem",
        hideCompleted: true,
        justiceShield: true,
        simHours: 10,
        basketCount: 4,
        violationCount: 1,
        verifiedCount: 5,
        slaHours: 48,
        penaltyPerDay: 100,
        monthlyCap: 3000,
        rooms
      };
    }

    let state = loadState();

    function loadState() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && parsed.rooms && parsed.rooms["304"]) return parsed;
        }
      } catch (e) {}
      return buildDefaultState();
    }

    function saveState() {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      } catch (e) {}
    }

    function showToast(msg, tone = "ok") {
      const box = document.getElementById("toast-box");
      const cls = tone === "warn"
        ? "bg-amber-500/20 border-amber-400 text-amber-200"
        : (tone === "err" ? "bg-rose-500/20 border-rose-400 text-rose-200" : "bg-emerald-500/20 border-emerald-400 text-emerald-200");
      box.innerHTML = `<div class="${cls} border rounded-xl px-3 py-2 text-center font-black text-xs">${msg}</div>`;
      setTimeout(() => { if (box) box.innerHTML = ""; }, 3000);
    }

    // =========================================================================
    // الحسابات العلمية (الالتزام، التعاون الطوعي، حسم المقاول، وباريتو 80/20)
    // =========================================================================
    function isHiddenInCycle(rm) {
      if (!state.hideCompleted) return false;
      const diff = state.simHours - rm.inspectedAtHour;
      return diff >= 0 && diff < 120 && rm.status === "clean" && !rm.fault;
    }

    function detectParetoHotspot() {
      const map = {};
      Object.values(state.rooms).forEach(r => {
        if (r.fault) {
          const key = `${r.floor}|${r.fault.item}`;
          map[key] = (map[key] || []).concat(r.code);
        }
      });
      for (const [k, codes] of Object.entries(map)) {
        if (codes.length >= 2) {
          const [fc, item] = k.split("|");
          const fl = FLOORS.find(x => x.code === fc);
          return { floor: fc, floorName: fl ? fl.name : fc, item, codes };
        }
      }
      return null;
    }

    function computeScientificMetrics() {
      const all = Object.values(state.rooms);
      const violations = all.filter(r => r.status === "violation").length;
      const compliancePct = Math.round(((all.length - violations) / all.length) * 100);

      const coopTotal = Math.max(1, state.basketCount + state.violationCount);
      const coopPct = Math.round((state.basketCount / coopTotal) * 100);

      let openFaults = 0;
      let slaBreaches = 0;
      let totalLateDays = 0;
      const breachDetails = [];

      all.forEach(r => {
        if (r.fault) {
          openFaults += 1;
          if (r.fault.hoursOpen > state.slaHours) {
            slaBreaches += 1;
            const days = Math.ceil((r.fault.hoursOpen - state.slaHours) / 24);
            totalLateDays += days;
            const fMeta = FAULTS.find(x => x.item === r.fault.item) || FAULTS[0];
            breachDetails.push(`غرفة ${r.code} (${fMeta.prefix}-${r.code}: ${r.fault.item} — تأخير ${r.fault.hoursOpen} ساعة = ${days} يوم)`);
          }
        }
      });

      const deduction = Math.min(state.monthlyCap, totalLateDays * state.penaltyPerDay);
      const inspected5d = all.filter(isHiddenInCycle).length;
      const lockedRooms = all.filter(r => r.status === "locked").map(r => r.code);
      const heaterRooms = all.filter(r => r.status === "heater" || r.status === "violation").map(r => r.code);

      return {
        compliancePct,
        coopPct,
        openFaults,
        slaBreaches,
        deduction,
        breachDetails,
        inspected5d,
        lockedRooms,
        heaterRooms
      };
    }

    // =========================================================================
    // الإجراءات الميدانية وتحديث الحالة
    // =========================================================================
    function setTab(t) {
      state.tab = t;
      document.querySelectorAll(".tab-view").forEach(el => el.classList.add("hidden"));
      document.getElementById(`tab-${t}`).classList.remove("hidden");
      document.querySelectorAll(".nav-btn").forEach(b => {
        b.className = "nav-btn py-2 rounded-xl bg-slate-900 text-slate-300 font-black text-[11px]";
      });
      document.getElementById(`nav-${t}`).className = "nav-btn py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-[11px]";
      saveState();
      renderAll();
    }

    function selectFloor(fc) {
      state.activeFloor = fc;
      const fl = FLOORS.find(x => x.code === fc);
      const firstCode = String(parseInt(fc, 10) * 100 + 1);
      if (state.rooms[state.selectedRoom]?.floor !== fc) {
        state.selectedRoom = firstCode;
      }
      saveState();
      renderRoundTab();
    }

    function jumpToNearestUnchecked() {
      const fc = state.activeFloor;
      const fl = FLOORS.find(x => x.code === fc);
      const curNum = parseInt(state.selectedRoom, 10);
      const list = [];

      for (let i = 1; i <= fl.count; i++) {
        const code = String(parseInt(fc, 10) * 100 + i);
        const rm = state.rooms[code];
        if (!isHiddenInCycle(rm)) {
          list.push({ code, dist: Math.abs(parseInt(code, 10) - curNum) });
        }
      }
      if (!list.length) {
        showToast(`✅ اكتمل فحص جميع غرف ${fl.name} لدورة الـ 5 أيام!`);
        return;
      }
      list.sort((a, b) => a.dist - b.dist);
      state.selectedRoom = list[0].code;
      saveState();
      renderRoundTab();
      showToast(`🎯 أقرب غرفة غير مفحوصة: ${state.selectedRoom}`);
    }

    function applyRoomAction(code, action, autoNext = false) {
      const rm = state.rooms[code];
      if (!rm) return;

      if (action === "clean") {
        rm.status = "clean";
        rm.fault = null;
        rm.inspectedAtHour = state.simHours;
        showToast(`🌟 اعتُمدت غرفة ${code} (مخفية 5 أيام)`);
      } else if (action === "locked") {
        rm.status = "locked";
        rm.inspectedAtHour = state.simHours;
        showToast(`🔒 سُجّلت غرفة ${code} كمقفلة`);
      } else if (action === "heater") {
        rm.status = "heater";
        rm.inspectedAtHour = state.simHours;
        showToast(`🍳 رُصد سخان في غرفة ${code}`, "warn");
      } else if (action === "basket") {
        rm.status = "basket";
        rm.inspectedAtHour = state.simHours;
        state.basketCount += 1;
        showToast(`📥 وُثّق تسليم السخان في السبت لغرفة ${code}`);
      } else if (action === "violation") {
        if (state.justiceShield && rm.fault) {
          showToast(`🛡️ درع العدالة منع مخالفة غرفة ${code} لوجود عطل (${rm.fault.item}) مفتوح!`, "warn");
          return;
        }
        rm.status = "violation";
        rm.inspectedAtHour = state.simHours;
        state.violationCount += 1;
        showToast(`🚨 سُجّلت مخالفة على غرفة ${code}`, "err");
      } else if (action.startsWith("fault:")) {
        const fid = action.split(":")[1];
        const fMeta = FAULTS.find(x => x.id === fid) || FAULTS[0];
        rm.fault = { id: fMeta.id, item: fMeta.item, emoji: fMeta.emoji, hoursOpen: 1, stage: 1 };
        rm.inspectedAtHour = state.simHours;
        showToast(`🛠️ فُتح بلاغ ${fMeta.item} (${fMeta.prefix}-${code}) وفُعّل درع العدالة`);
      } else if (action === "advance_fault" && rm.fault) {
        if (rm.fault.stage < 4) {
          rm.fault.stage += 1;
          showToast(`⚙️ تقدّم الإصلاح إلى المرحلة ${rm.fault.stage}/4`);
        } else {
          rm.fault = null;
          state.verifiedCount += 1;
          showToast(`👍 تم تأكيد الإصلاح (?verify=1) وإغلاق بلاغ ${code}`);
        }
      }

      saveState();
      renderAll();
      if (autoNext) jumpToNearestUnchecked();
    }

    function advanceOneDay() {
      state.simHours += 24;
      Object.values(state.rooms).forEach(r => {
        if (r.fault) r.fault.hoursOpen += 24;
        if (r.status === "basket") r.status = "clean";
      });
      saveState();
      renderAll();
      showToast("⏱️ تم تقديم الزمن +24 ساعة لتحديث مدد الصيانة وحسم المقاول");
    }

    function startNew5DayCycle() {
      Object.values(state.rooms).forEach(r => { r.inspectedAtHour = -999; });
      saveState();
      renderAll();
      showToast("🔄 بدأت دورة فحص جديدة (5 أيام) لجميع الغرف");
    }

    function resetAllData() {
      localStorage.removeItem(STORAGE_KEY);
      state = buildDefaultState();
      saveState();
      renderAll();
      showToast("🗑️ تمت إعادة ضبط جميع البيانات الافتراضية");
    }

    // =========================================================================
    // دوال العرض لكل تبويب
    // =========================================================================
    function renderRoundTab() {
      const pillsEl = document.getElementById("floor-pills");
      pillsEl.innerHTML = FLOORS.map(f => {
        const active = state.activeFloor === f.code;
        return `<button onclick="selectFloor('${f.code}')"
                        class="py-2 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500/20 text-white" : "border-white/15 bg-[#070b14] text-slate-400"}">
                  ${f.short}
                </button>`;
      }).join("");

      const fc = state.activeFloor;
      const fl = FLOORS.find(x => x.code === fc);
      const floorRooms = [];
      for (let i = 1; i <= fl.count; i++) {
        floorRooms.push(state.rooms[String(parseInt(fc, 10) * 100 + i)]);
      }

      const hiddenCnt = floorRooms.filter(isHiddenInCycle).length;
      const floorHeaters = floorRooms.filter(r => r.status === "heater" || r.status === "violation").map(r => r.code);
      const floorLocked = floorRooms.filter(r => r.status === "locked").map(r => r.code);

      // حصر السخانات الخاص بالدور الحالي فقط
      document.getElementById("floor-scoped-summary").innerHTML = `
        <div class="card rounded-2xl p-2.5 grid grid-cols-3 gap-1.5 text-center text-xs">
          <div class="bg-[#070b14] rounded-xl p-1.5">
            <span class="text-[9px] text-slate-400 block">منجز (${fl.name})</span>
            <b class="text-emerald-300">${hiddenCnt} / ${fl.count}</b>
          </div>
          <div class="bg-[#070b14] rounded-xl p-1.5">
            <span class="text-[9px] text-slate-400 block">🔥 سخانات الدور</span>
            <b class="text-amber-300">${floorHeaters.length ? floorHeaters.join("، ") : "0"}</b>
          </div>
          <div class="bg-[#070b14] rounded-xl p-1.5">
            <span class="text-[9px] text-slate-400 block">🔒 مقفلة بالدور</span>
            <b class="text-slate-200">${floorLocked.length ? floorLocked.join("، ") : "0"}</b>
          </div>
        </div>
      `;

      const rm = state.rooms[state.selectedRoom];
      const shieldOn = state.justiceShield && Boolean(rm.fault);
      document.getElementById("active-room-card").innerHTML = `
        <div class="flex justify-between items-center">
          <div>
            <div class="text-lg font-black text-white">🚪 غرفة ${rm.code} <span class="text-xs text-slate-400">(${fl.name})</span></div>
            <div class="text-[11px] font-bold ${rm.fault ? "text-sky-300" : "text-emerald-300"}">
              ${rm.fault
                ? `${rm.fault.emoji} عطل ${rm.fault.item} (${rm.fault.hoursOpen} ساعة • مرحلة ${rm.fault.stage}/4)`
                : `الحالة: ${rm.status === "clean" ? "🌟 نظيفة" : rm.status === "heater" ? "🍳 سخان مرصود" : rm.status === "basket" ? "📥 سُلّم بالسبت" : rm.status === "locked" ? "🔒 مقفلة" : "🚨 مخالفة"}`}
            </div>
          </div>
          ${shieldOn ? '<span class="bg-sky-500/20 border border-sky-400 text-sky-200 px-2 py-1 rounded-lg text-[10px] font-black">🛡️ محمية</span>' : ""}
        </div>

        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="applyRoomAction('${rm.code}','clean', true)" class="py-3 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
            🌟 نظيفة + التالي
          </button>
          <button onclick="applyRoomAction('${rm.code}','locked', true)" class="py-3 rounded-xl bg-slate-800 border border-white/15 text-white font-black text-xs">
            🔒 مقفلة + التالي
          </button>
          <button onclick="applyRoomAction('${rm.code}','heater', false)" class="py-2.5 rounded-xl bg-amber-500/20 border border-amber-400 text-amber-200 font-black text-xs">
            🍳 رصد سخان
          </button>
          <button onclick="applyRoomAction('${rm.code}','basket', false)" class="py-2.5 rounded-xl bg-teal-500/20 border border-teal-400 text-teal-200 font-black text-xs">
            📥 سبت المُسلّم
          </button>
        </div>

        <div class="grid grid-cols-4 gap-1">
          ${FAULTS.map(f => `<button onclick="applyRoomAction('${rm.code}','fault:${f.id}', false)" class="py-2 rounded-xl bg-sky-500/15 border border-sky-400/40 text-sky-200 font-black text-[10px]">${f.emoji} ${f.item.split(" ")[0]}</button>`).join("")}
        </div>

        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="applyRoomAction('${rm.code}','violation', false)" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-xs">
            🚨 تسجيل مخالفة
          </button>
          ${rm.fault
            ? `<button onclick="applyRoomAction('${rm.code}','advance_fault', false)" class="py-2 rounded-xl bg-sky-500 text-slate-950 font-black text-xs">⏭️ مرحلة الإصلاح (${rm.fault.stage}/4)</button>`
            : `<button onclick="setTab('resident')" class="py-2 rounded-xl bg-indigo-500/20 border border-indigo-400 text-indigo-200 font-black text-xs">📲 بوابة الغرفة</button>`}
        </div>
      `;

      document.getElementById("floor-grid-title").textContent = `${fl.name} — المتبقي (${fl.count - hiddenCnt})`;
      const visible = floorRooms.filter(r => !isHiddenInCycle(r));
      document.getElementById("floor-rooms-grid").innerHTML = visible.length
        ? visible.map(r => {
            const sel = r.code === state.selectedRoom ? "ring-2 ring-white" : "";
            const cls = r.fault ? "bg-sky-500/25 border-sky-400 text-sky-100"
              : (r.status === "violation" ? "bg-rose-500/25 border-rose-400 text-rose-200"
              : (r.status === "heater" ? "bg-amber-500/25 border-amber-400 text-amber-200"
              : (r.status === "locked" ? "bg-slate-800 border-slate-600 text-slate-300"
              : "bg-[#161f30] border-white/15 text-white")));
            return `<button onclick="state.selectedRoom='${r.code}'; renderRoundTab();" class="${cls} ${sel} border rounded-xl py-2 font-black text-xs">${r.code}</button>`;
          }).join("")
        : `<div class="col-span-5 text-center text-emerald-300 font-black text-xs py-3">🎉 اكتمل فحص جميع غرف ${fl.name}!</div>`;
    }

    function renderBuildingTab() {
      const hot = detectParetoHotspot();
      document.getElementById("pareto-alert-box").innerHTML = hot
        ? `<div class="bg-purple-950/70 border border-amber-400 rounded-2xl p-2.5 text-xs space-y-1.5">
            <div class="font-black text-amber-300">🔮 تنبيه باريتو الوقائي (80/20):</div>
            <div class="text-slate-200">تكرار أعطال <b>${hot.item}</b> في <b>${hot.floorName}</b> (غرف: ${hot.codes.join("، ")}). يُنصح بمسح وقائي شامل للدور في زيارة واحدة.</div>
           </div>`
        : "";

      document.getElementById("full-building-map").innerHTML = FLOORS.map(f => {
        const list = [];
        for (let i = 1; i <= f.count; i++) list.push(state.rooms[String(parseInt(f.code, 10) * 100 + i)]);
        return `
          <div class="card rounded-2xl p-2 space-y-1.5">
            <div class="flex justify-between text-[11px] font-black">
              <span class="text-slate-200">${f.name} (${f.short})</span>
              <span class="text-slate-400">${f.count} غرفة</span>
            </div>
            <div class="grid grid-cols-7 gap-1">
              ${list.map(r => {
                let cls = "bg-emerald-500/15 border-emerald-500/40 text-emerald-200";
                let icon = "";
                if (r.fault) {
                  cls = r.fault.hoursOpen > state.slaHours ? "bg-rose-500/30 border-rose-400 text-white" : "bg-sky-500/25 border-sky-400 text-sky-100";
                  icon = state.justiceShield ? "🛡️" : r.fault.emoji;
                } else if (r.status === "violation") { cls = "bg-rose-500/25 border-rose-400 text-rose-200"; icon = "🚨"; }
                else if (r.status === "heater") { cls = "bg-amber-500/25 border-amber-400 text-amber-200"; icon = "🍳"; }
                else if (r.status === "basket") { cls = "bg-teal-500/25 border-teal-400 text-teal-100"; icon = "📥"; }
                else if (r.status === "locked") { cls = "bg-slate-800 border-slate-600 text-slate-400"; icon = "🔒"; }
                return `<button onclick="state.selectedRoom='${r.code}'; state.activeFloor='${r.floor}'; setTab('round');" class="${cls} border rounded-lg py-1 text-[10px] font-black">${icon}${r.code}</button>`;
              }).join("")}
            </div>
          </div>
        `;
      }).join("");
    }

    function setResLang(l) {
      state.resLang = l;
      ["ar", "ur", "en"].forEach(k => {
        const b = document.getElementById(`rlang-${k}`);
        if (b) b.className = k === l ? "px-2 py-1 rounded-lg bg-emerald-500 text-slate-950 font-black text-[10px]" : "px-2 py-1 rounded-lg bg-slate-800 text-slate-300 font-black text-[10px]";
      });
      renderResidentTab();
    }

    function renderResidentTab() {
      const sel = document.getElementById("res-room-picker");
      if (sel && !sel.options.length) {
        Object.keys(state.rooms).sort().forEach(rc => {
          const opt = document.createElement("option");
          opt.value = rc;
          opt.textContent = `غرفة ${rc}`;
          sel.appendChild(opt);
        });
      }
      if (sel) sel.value = state.selectedRoom;

      const rm = state.rooms[state.selectedRoom];
      const fl = FLOORS.find(x => x.code === rm.floor);
      const t = {
        ar: {
          sub: "بوابة الخدمة الذاتية للغرفة (بدون تسجيل دخول)",
          ac: "❄️ بلاغ تكييف",
          pl: "💧 بلاغ سباكة / صوبر",
          el: "⚡ بلاغ كهرباء",
          ps: "🪲 مكافحة حشرات",
          basket: "📥 وضعت السخان في سبت المُسلّم (?basket=1)",
          verify: "👍 أؤكد أن الإصلاح اكتمل بنجاح (?verify=1)",
          pdpl: "🔒 لا نطلب اسمك أو رقم جوالك — خصوصيتك محفوظة"
        },
        ur: {
          sub: "کمرے کا سیلف سروس پورٹل (بغیر لاگ ان)",
          ac: "❄️ اے سی شکایت",
          pl: "💧 پانی لیکج / صوبر",
          el: "⚡ بجلی / ساکٹ",
          ps: "🪲 کیڑے مار اسپرے",
          basket: "📥 ہیٹر ٹوکری میں رکھ دیا ہے (?basket=1)",
          verify: "👍 مرمت مکمل ہو گئی ہے (?verify=1)",
          pdpl: "🔒 آپ کا نام یا فون نمبر محفوظ نہیں کیا جاتا"
        },
        en: {
          sub: "Room Self-Service Portal (No Login Required)",
          ac: "❄️ AC Issue",
          pl: "💧 Plumbing / Float",
          el: "⚡ Electrical",
          ps: "🪲 Pest Control",
          basket: "📥 Heater Placed in Return Basket (?basket=1)",
          verify: "👍 Confirm Repair Completed (?verify=1)",
          pdpl: "🔒 Zero personal data stored (PDPL Compliant)"
        }
      }[state.resLang];

      const stages = ["1. استُلم", "2. وُجّه للفني", "3. جاري الإصلاح", "4. تأكيدك"];
      const stg = rm.fault ? rm.fault.stage : 0;

      document.getElementById("resident-portal-body").innerHTML = `
        <div class="bg-[#070b14] border border-white/10 rounded-2xl p-3 text-center space-y-3">
          <div>
            <div class="text-[11px] text-slate-400">${t.sub}</div>
            <div class="text-4xl font-black text-white mt-0.5">${rm.code}</div>
            <div class="text-xs text-emerald-300 font-bold">${fl ? fl.name + " • " + fl.urdu : ""}</div>
          </div>

          ${rm.fault ? `
            <div class="bg-sky-500/10 border border-sky-400/40 rounded-xl p-2.5 space-y-2">
              <div class="text-xs font-black text-sky-200">متابعة البلاغ (${rm.fault.item} — ${rm.fault.hoursOpen}س):</div>
              <div class="grid grid-cols-4 gap-1">
                ${stages.map((s, idx) => `<div class="text-[9px] font-black p-1 rounded ${idx < stg ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-400"}">${s}</div>`).join("")}
              </div>
              ${stg === 4 ? `<button onclick="applyRoomAction('${rm.code}','advance_fault', false)" class="w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">${t.verify}</button>` : ""}
            </div>
          ` : ""}

          <div class="grid grid-cols-2 gap-1.5">
            <button onclick="applyRoomAction('${rm.code}','fault:ac', false)" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${t.ac}</button>
            <button onclick="applyRoomAction('${rm.code}','fault:pl', false)" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${t.pl}</button>
            <button onclick="applyRoomAction('${rm.code}','fault:el', false)" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${t.el}</button>
            <button onclick="applyRoomAction('${rm.code}','fault:ps', false)" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${t.ps}</button>
          </div>

          <button onclick="applyRoomAction('${rm.code}','basket', false)" class="w-full py-3 rounded-xl bg-amber-500 text-slate-950 font-black text-xs">
            ${t.basket}
          </button>
          <div class="text-[10px] text-slate-500">${t.pdpl}</div>
        </div>
      `;

      const baseUrl = APP_HOST ? `https://${APP_HOST}` : window.location.origin;
      const roomUrl = `${baseUrl}/?room=${rm.code}`;
      const qrApi = `https://api.qrserver.com/v1/create-qr-code/?size=140x140&data=${encodeURIComponent(roomUrl)}`;

      document.getElementById("room-qr-card").innerHTML = `
        <div class="text-xs font-black text-sky-300">🖨️ رمز QR ورابط الغرفة المباشر (بديل عملي بدون NFC)</div>
        <img src="${qrApi}" alt="QR ${rm.code}" class="w-32 h-32 mx-auto rounded-xl bg-white p-1.5" />
        <div class="text-[11px] font-mono text-amber-300 break-all bg-[#070b14] p-2 rounded-lg border border-white/10">${roomUrl}</div>
        <button onclick="navigator.clipboard?.writeText('${roomUrl}'); showToast('📋 تم نسخ رابط غرفة ${rm.code}');" class="w-full py-2 rounded-xl bg-slate-800 border border-white/15 text-white font-black text-xs">
          🔗 نسخ رابط الغرفة لإرساله للساكن
        </button>
      `;
    }

    function setReportType(type) {
      state.reportType = type;
      saveState();
      renderReportsTab();
    }

    function renderReportsTab() {
      const m = computeScientificMetrics();
      const hot = detectParetoHotspot();
      const out = document.getElementById("report-preview");

      if (state.reportType === "operator") {
        const faults = Object.values(state.rooms).filter(r => r.fault);
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*",
          "المشرف: *فارس العصيمي*",
          "────────────────────"
        ];
        if (!faults.length) {
          lines.push("✅ لا توجد أعطال صيانة مفتوحة حالياً.");
        } else {
          faults.forEach(r => {
            const fl = FLOORS.find(x => x.code === r.floor);
            const fMeta = FAULTS.find(x => x.item === r.fault.item) || FAULTS[0];
            const urgent = r.fault.hoursOpen > state.slaHours ? " 🚨 [تجاوز 48س]" : "";
            lines.push(`• ${fMeta.emoji} غرفة *${r.code}* (${fl ? fl.urdu : ""}) [${fMeta.prefix}-${r.code}] : *${r.fault.item}* (${fMeta.urdu})${urgent} — ✅ نعم | ❌ لا`);
          });
        }
        if (hot) {
          lines.push("────────────────────");
          lines.push(`🔮 *توصية مسح وقائي (باريتو):* فحص جميع غرف ${hot.floorName} لعطل (${hot.item}) في زيارة واحدة.`);
        }
        out.textContent = lines.join("\n");
      } else if (state.reportType === "basem") {
        const cleanCodes = Object.values(state.rooms).filter(r => r.status === "clean" && !r.fault).map(r => Number(r.code)).sort((a, b) => a - b);
        const lines = [
          "سعادة *أستاذ باسم السلمي* المحترم",
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "📊 *التقرير التشغيلي العلمي ومستخلص الصيانة — سكن جامعة 3*",
          "────────────────────",
          `1️⃣ *مؤشرات الانضباط والتعاون (90 غرفة):*`,
          `• نسبة الانضباط التشغيلي: *${m.compliancePct}%* (${cleanCodes.length} غرفة منضبطة)`,
          `• مؤشر التسليم الطوعي والتعاون: *${m.coopPct}%*`,
          "",
          `2️⃣ *تحليل الصيانة وحوكمة المقاول (SLA = 48 ساعة):*`,
          `• الأعطال المفتوحة: *${m.openFaults}* | المتجاوزة للحد التعاقدي (+48س): *${m.slaBreaches}*`,
          `• الحسم المالي المستحق على المقاول: *${m.deduction} ريال*`,
          ...(m.breachDetails.length ? m.breachDetails.map(d => `   - ${d}`) : ["   - لا توجد تجاوزات زمنية مستحقة للحسم حالياً."]),
          "",
          `3️⃣ *التحليل الوقائي (قاعدة باريتو 80/20):*`,
          hot
            ? `• رُصد تركز أعطال *${hot.item}* في *${hot.floorName}* (غرف: ${hot.codes.join("، ")})، وتم توجيه الصيانة الوقائية لمعالجتها جذرياً.`
            : "• توزيع الأعطال طبيعي ولا توجد بؤر تكرار حرجة.",
          "────────────────────",
          "مقدّمه: *فارس العصيمي*"
        ];
        out.textContent = lines.join("\n");
      } else {
        const lines = [
          "🧭 *ملخص الجولة الميدانية — سكن جامعة 3*",
          "المشرف: *فارس العصيمي*",
          "────────────────────",
          `• إنجاز دورة الفحص (5 أيام): *${m.inspected5d} / 90 غرفة*`,
          `• الغرف المقفلة أثناء المرور: *${m.lockedRooms.length ? m.lockedRooms.join("، ") : "لا يوجد"}*`,
          `• السخانات غير المسلّمة حالياً: *${m.heaterRooms.length ? m.heaterRooms.join("، ") : "لا يوجد"}*`,
          `• نسبة الانضباط العامة: *${m.compliancePct}%*`
        ];
        out.textContent = lines.join("\n");
      }
    }

    function copyCurrentReport() {
      const txt = document.getElementById("report-preview").textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
      showToast("📋 تم نسخ التقرير للحافظة!");
    }

    function exportJsonBackup() {
      const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `sakan_u3_backup_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      showToast("💾 تم تنزيل ملف النسخة الاحتياطية");
    }

    function renderAll() {
      const m = computeScientificMetrics();
      document.getElementById("kpi-compliance").textContent = `${m.compliancePct}%`;
      document.getElementById("kpi-coop").textContent = `${m.coopPct}%`;
      document.getElementById("kpi-faults").textContent = `${m.openFaults} / ${m.slaBreaches}`;
      document.getElementById("kpi-deduction").textContent = `${m.deduction} ر`;

      const chk5 = document.getElementById("chk-hide-5d");
      if (chk5) chk5.checked = state.hideCompleted;
      const chkSh = document.getElementById("chk-shield");
      if (chkSh) chkSh.checked = state.justiceShield;

      if (state.tab === "round") renderRoundTab();
      else if (state.tab === "building") renderBuildingTab();
      else if (state.tab === "resident") renderResidentTab();
      else if (state.tab === "reports") renderReportsTab();
    }

    // معالجة الروابط المباشرة للغرفة (?room=304 & ?basket=1 & ?verify=1)
    if (INIT_ROOM && state.rooms[INIT_ROOM]) {
      state.selectedRoom = INIT_ROOM;
      state.activeFloor = state.rooms[INIT_ROOM].floor;
      if (INIT_ACTION === "basket") applyRoomAction(INIT_ROOM, "basket", false);
      else if (INIT_ACTION === "verify") applyRoomAction(INIT_ROOM, "advance_fault", false);
      setTab("resident");
    } else {
      renderAll();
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
    HTML_APP.replace("__ROLE__", CURRENT_ROLE)
    .replace("__ROOM__", ROOM)
    .replace("__ACTION__", START_ACTION)
    .replace("__HOST__", APP_HOST)
)

if hasattr(st, "iframe"):
    st.iframe(PAGE, height=920)
else:
    components.html(PAGE, height=920, scrolling=True)
