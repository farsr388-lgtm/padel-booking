import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# سكن جامعة 3 — النسخة العملية الموحّدة v23.0 (صفحة واحدة للجوال)
# الجولة فوق ← النسب (اليوم/بكرة/بعد بكرة) ← تقرير الواتساب تحت مباشرة
# نفس الأرقام الثابتة: 90 غرفة • 5 أيام • 48س • 100ر/يوم • سقف 3000ر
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
    page_title="سكن جامعة 3 | الجولة والتقرير v23.0",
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
    background-color: #060a14 !important;
}
.block-container {
    padding: 0 !important;
    margin: 0 !important;
    max-width: 100% !important;
}
iframe {
    width: 100% !important;
    min-height: 96vh !important;
    border: none !important;
    display: block !important;
}
div[data-testid="stExpander"] {
    max-width: 480px;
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
ACTION = "basket" if _qp("basket") == "1" else ("verify" if _qp("verify") == "1" else "")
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
  <title>سكن جامعة 3 | الجولة والتقرير</title>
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
      background: #060a14;
      color: #f8fafc;
      overflow-x: hidden;
      scroll-behavior: smooth;
      -webkit-overflow-scrolling: touch;
    }
    button:active { transform: scale(0.96); }
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
    .card {
      background: #0f172a;
      border: 1px solid rgba(148, 163, 184, 0.16);
      border-radius: 18px;
    }
    details > summary { list-style: none; cursor: pointer; }
    details > summary::-webkit-details-marker { display: none; }
  </style>
</head>
<body class="max-w-[490px] mx-auto px-2.5 pt-2 pb-10 space-y-2.5">

  <!-- ===================================================================== -->
  <!-- شاشة المشرف الموحّدة: الجولة فوق ← النسب بالنص ← تقرير الواتساب تحت  -->
  <!-- ===================================================================== -->
  <div id="main-screen" class="space-y-2.5">

    <!-- 1. الرأس المدمج + الأدوار الستة + شريط النسبة الحي -->
    <section id="top-round" class="card p-2.5 space-y-2">
      <div class="flex items-center justify-between gap-1.5">
        <div class="flex items-center gap-1.5 min-w-0">
          <span class="text-sm font-black text-white">🏢 سكن جامعة 3</span>
          <span id="active-day-badge" class="text-[10px] font-black text-amber-300 bg-amber-500/15 px-2 py-0.5 rounded-lg shrink-0">اليوم</span>
        </div>
        <div class="flex items-center gap-1">
          <button onclick="undoLastAction()" id="btn-undo"
                  class="hidden text-[11px] font-black px-2 py-1 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-200">
            ↩️ تراجع
          </button>
          <button onclick="toggleAutoNext()" id="btn-autonext"
                  class="text-[11px] font-black px-2 py-1 rounded-lg bg-sky-500/20 border border-sky-400/60 text-sky-200">
            🧭 تلقائي
          </button>
        </div>
      </div>

      <!-- الأدوار الستة (19 / 19 / 19 / 19 / 7 / 7 = 90) -->
      <div id="floor-bar" class="grid grid-cols-6 gap-1"></div>

      <!-- شريط النسبة المختصر (يوضّح الممتثل / غير الممتثل / المتبقي) -->
      <div id="live-pct-strip" class="space-y-1 pt-0.5"></div>
    </section>

    <!-- تنبيهات الدور الحالي فقط (تختفي تماماً إذا لا يوجد شيء) -->
    <div id="floor-alerts" class="space-y-1 empty:hidden"></div>

    <!-- 2. الفلتر السريع + أرقام الغرف + بطاقة الغرفة + أزرار الإبهام -->
    <section class="card p-2.5 space-y-2">
      <!-- فلتر + اتجاه المشي -->
      <div class="flex items-center justify-between gap-1.5">
        <div id="round-filter-bar" class="grid grid-cols-3 gap-1 flex-1"></div>
        <span id="walk-dir-lbl" class="text-[10px] text-slate-400 font-black shrink-0 px-1">⬆️ تصاعدي</span>
      </div>

      <!-- أرقام الغرف المتبقية بالتمرير الأفقي -->
      <div id="room-chips-row" class="flex gap-1.5 overflow-x-auto no-scrollbar py-0.5"></div>

      <!-- بطاقة الغرفة الرئيسية -->
      <div id="center-room-stage"></div>

      <!-- ملاحظة اختيارية خفيفة للغرفة (ما تقفّل الكيبورد أثناء الكتابة) -->
      <input id="room-note-input" type="text" maxlength="80"
             placeholder="ملاحظة سريعة للغرفة (اختياري: صوبر، أكل مكشوف، قوارير)..."
             oninput="saveRoomNote(this.value)"
             class="w-full bg-[#070b14] border border-white/10 focus:border-sky-400 outline-none rounded-xl px-3 py-2 text-xs font-bold text-slate-100 placeholder-slate-500" />

      <!-- أزرار التسجيل السريع في متناول الإبهام -->
      <div id="thumb-controls" class="space-y-1.5 pt-0.5"></div>

      <!-- شريط القفز السريع للتقرير تحت -->
      <button onclick="scrollToEl('report-section')"
              class="w-full py-2 rounded-xl bg-[#070b14] border border-emerald-500/35 text-emerald-300 font-black text-xs flex items-center justify-center gap-1.5">
        <span id="jump-report-lbl">⬇️ التقرير جاهز تحت بعد ما تخلص</span>
      </button>
    </section>

    <!-- 3. إدخال سريع بالكتابة أو الإملاء الصوتي (مقفول افتراضياً عشان ما يزحم الشاشة) -->
    <details id="quick-batch-box" class="card px-3 py-2">
      <summary class="flex items-center justify-between text-xs font-black text-sky-300 py-0.5">
        <span>⚡ إدخال سريع بالكتابة أو الإملاء (دفعة وحدة)</span>
        <span class="text-[10px] text-slate-400">اضغط للفتح</span>
      </summary>
      <div class="pt-2 space-y-1.5">
        <textarea id="quick-batch-input" rows="2"
                  placeholder="مثال: 609 تمام، 604 سخان، 512 إنذار أكل مكشوف، 404 صوبر يهرب، 308 مقفلة"
                  class="w-full bg-[#070b14] border border-white/15 rounded-xl p-2.5 text-xs font-bold text-white placeholder-slate-500 outline-none focus:border-sky-400"></textarea>
        <button onclick="applyQuickBatch()"
                class="w-full py-2.5 rounded-xl bg-sky-500 text-slate-950 font-black text-xs">
          ⚡ سجّل الكل وحدّث التقرير تحت
        </button>
      </div>
    </details>

    <!-- 4. النسب وتتبع 3 أيام (اليوم / بكرة / بعد بكرة) بشكل مضغوط ومرتّب -->
    <section id="compliance-section" class="card p-2.5 space-y-2"></section>

    <!-- 5. تقرير الواتساب تحت مباشرة بعد ما تخلص الجولة -->
    <section id="report-section" class="card p-3 space-y-2 border-emerald-500/35">
      <div class="flex items-center justify-between gap-2">
        <div class="text-sm font-black text-emerald-300">📲 تقرير الواتساب</div>
        <span id="report-meta-pill" class="text-[10px] font-black text-slate-300 bg-[#070b14] px-2 py-0.5 rounded-lg">مباشر</span>
      </div>

      <!-- تبديل سريع بين التقريرين -->
      <div class="grid grid-cols-2 gap-1.5">
        <button onclick="switchReport('basem')" id="rep-tab-bm"
                class="py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
          🏛️ أ. باسم السلمي
        </button>
        <button onclick="switchReport('operator')" id="rep-tab-op"
                class="py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs">
          👷 المشغّل (أردو)
        </button>
      </div>

      <!-- نص التقرير الجاهز للواتساب -->
      <pre id="wa-text-box"
           class="bg-[#060a14] border border-white/10 rounded-xl p-3 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed max-h-[44vh] overflow-y-auto"></pre>

      <!-- أزرار الإرسال والنسخ الكبيرة -->
      <a id="btn-direct-wa" href="#" target="_blank"
         class="block w-full py-3.5 rounded-2xl bg-[#25D366] text-slate-950 font-black text-sm text-center no-underline shadow-lg">
        📲 إرسال عبر واتساب الآن
      </a>
      <div class="grid grid-cols-2 gap-1.5">
        <button onclick="copyReportText()"
                class="py-2.5 rounded-xl bg-slate-800 border border-white/15 text-white font-black text-xs">
          📋 نسخ التقرير
        </button>
        <button onclick="scrollToEl('top-round')"
                class="py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-sky-300 font-black text-xs">
          ⬆️ رجوع للجولة فوق
        </button>
      </div>
    </section>

    <!-- 6. أدوات إضافية مخفية داخل سطر واحد (صفر زحمة) -->
    <details class="card px-3 py-2">
      <summary class="flex items-center justify-between text-xs font-black text-slate-400 py-0.5">
        <span>⚙️ أدوات إضافية (دورة 5 أيام / تصفير / نسخ احتياطي)</span>
        <span class="text-[10px]">اضغط</span>
      </summary>
      <div class="pt-2 space-y-1.5">
        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="startNewCycle()"
                  class="py-2.5 rounded-xl bg-amber-500/20 border border-amber-400/50 text-amber-200 font-black text-[11px]">
            🔄 دورة 5 أيام جديدة
          </button>
          <button onclick="clearAllWarnings()"
                  class="py-2.5 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-[11px]">
            🧹 تصفير الإنذارات
          </button>
          <button onclick="exportBackupJson()"
                  class="py-2.5 rounded-xl bg-slate-800 border border-white/15 text-sky-200 font-black text-[11px]">
            💾 نسخ احتياطي JSON
          </button>
          <button onclick="resetPlanStartToday()"
                  class="py-2.5 rounded-xl bg-slate-800 border border-white/15 text-slate-200 font-black text-[11px]">
            📅 ضبط اليوم كالبداية
          </button>
        </div>
        <button onclick="copyRoomLink()"
                class="w-full py-2 rounded-xl bg-[#070b14] border border-white/10 text-emerald-300 font-black text-[11px]" id="btn-copy-room-link">
          🔗 نسخ رابط الساكن للغرفة الحالية
        </button>
      </div>
    </details>

  </div>

  <!-- ===================================================================== -->
  <!-- شاشة الساكن (تفتح فقط عبر ?room=XXX بدون دخول الإدارة)                -->
  <!-- ===================================================================== -->
  <div id="resident-screen" class="hidden space-y-2.5 pt-4"></div>

  <!-- إشعار عائم خفيف -->
  <div id="toast-msg" class="fixed top-2.5 left-1/2 -translate-x-1/2 z-50 pointer-events-none"></div>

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
      el: { label: "كهرباء", emoji: "⚡", urdu: "بجلی / ساکٹ ٹھیک کرنا ہے", prefix: "EL" },
      ps: { label: "مكافحة حشرات", emoji: "🪲", urdu: "کیڑے مار اسپرے کرنا ہے", prefix: "PS" }
    };

    const INIT_ROOM = "__ROOM__";
    const INIT_ACTION = "__ACTION__";
    const STORE_KEY = "sakan_u3_v23";

    function pad2(n) { return String(n).padStart(2, "0"); }

    function localIsoToday() {
      const d = new Date();
      return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
    }

    function normalizeDigits(str) {
      return String(str || "").replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d));
    }

    function esc(s) {
      return String(s == null ? "" : s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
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
            note: "",
            fault: null,
            checkedTs: 0
          };
        }
      });
      return {
        floor: "6",
        room: "601",
        walkDir: 1,
        autoNext: true,
        roundFilter: "all",
        planStartIso: localIsoToday(),
        activeDayIdx: 0,
        daySnapshots: [null, null, null],
        reportMode: "basem",
        rooms
      };
    }

    function loadApp() {
      const keys = [
        STORE_KEY,
        "sakan_u3_compliance3d_v22",
        "sakan_u3_coord_v21",
        "sakan_u3_tinker_v20",
        "sakan_u3_pm9_v19",
        "sakan_u3_smartnav_v18_3"
      ];
      for (const k of keys) {
        try {
          const raw = localStorage.getItem(k);
          if (!raw) continue;
          const p = JSON.parse(raw);
          if (p && p.rooms && p.rooms["301"]) {
            if (typeof p.walkDir !== "number") p.walkDir = 1;
            if (typeof p.autoNext !== "boolean") p.autoNext = true;
            if (!p.roundFilter) p.roundFilter = "all";
            if (!p.planStartIso) p.planStartIso = localIsoToday();
            if (typeof p.activeDayIdx !== "number") p.activeDayIdx = 0;
            if (!Array.isArray(p.daySnapshots) || p.daySnapshots.length !== 3) p.daySnapshots = [null, null, null];
            if (p.reportMode !== "operator" && p.reportMode !== "basem") p.reportMode = "basem";
            Object.values(p.rooms).forEach(r => {
              if (typeof r.warnings !== "number") r.warnings = r.status === "violation" ? 2 : 0;
              if (typeof r.supplyNeed !== "boolean") r.supplyNeed = false;
              if (typeof r.note !== "string") r.note = "";
            });
            return p;
          }
        } catch (e) {}
      }
      return createDefaultData();
    }

    let app = loadApp();
    let undoSnapshot = null;
    let navTimer = null;

    function saveApp() {
      try {
        localStorage.setItem(STORE_KEY, JSON.stringify(app));
      } catch (e) {}
    }

    function scrollToEl(id) {
      const el = document.getElementById(id);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function toast(text) {
      const el = document.getElementById("toast-msg");
      el.innerHTML = `<div class="bg-slate-900/95 border border-emerald-400 text-emerald-200 px-3.5 py-1.5 rounded-full text-xs font-black shadow-2xl whitespace-nowrap">${esc(text)}</div>`;
      setTimeout(() => { if (el) el.innerHTML = ""; }, 1800);
    }

    // =========================================================================
    // تصنيف الغرف والنسب الثابتة (مجموعها دائماً 90 غرفة)
    // =========================================================================
    function classifyRoom(rm) {
      if (rm.status === "violation" || rm.status === "warning" || rm.status === "heater") return "nonComplied";
      if (rm.fault) return "shielded";
      if (rm.status === "locked") return "locked";
      if (rm.status === "basket" || (rm.status === "clean" && rm.checkedTs > 0)) return "complied";
      return "unchecked";
    }

    function isHidden5Days(rm) {
      if (!rm.checkedTs) return false;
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

    function detectParetoHotspots() {
      const map = {};
      Object.values(app.rooms).forEach(r => {
        if (r.fault) {
          const k = `${r.floor}|${r.fault.type}`;
          map[k] = (map[k] || []).concat(r.code);
        }
      });
      const out = [];
      for (const [k, codes] of Object.entries(map)) {
        if (codes.length >= 2) {
          const [fc, fType] = k.split("|");
          const fl = FLOORS.find(x => x.code === fc);
          const fm = FAULT_META[fType] || FAULT_META.ac;
          out.push({ floorName: fl ? fl.name : fc, faultLabel: fm.label, codes });
        }
      }
      return out;
    }

    function computeStats() {
      const all = Object.values(app.rooms);
      const compliedCodes = [], nonCompliedCodes = [], shieldedCodes = [], lockedCodes = [], uncheckedCodes = [];
      const heaterCodes = [], warningCodes = [], violationCodes = [], supplyCodes = [];

      all.forEach(r => {
        if (r.supplyNeed) supplyCodes.push(r.code);
        const cat = classifyRoom(r);
        if (cat === "complied") compliedCodes.push(r.code);
        else if (cat === "nonComplied") {
          nonCompliedCodes.push(r.code);
          if (r.status === "heater") heaterCodes.push(r.code);
          else if (r.status === "warning") warningCodes.push(r.code);
          else if (r.status === "violation") violationCodes.push(r.code);
        } else if (cat === "shielded") shieldedCodes.push(r.code);
        else if (cat === "locked") lockedCodes.push(r.code);
        else uncheckedCodes.push(r.code);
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
        return { short: f.short, name: f.name, total: f.count, complied: c, nonComplied: nc, shielded: sh, locked: lk, unchecked: uc, pct: d > 0 ? Math.round((c / d) * 100) : null };
      });

      const faults = all.filter(r => r.fault);
      let lateCount = 0, deduction = 0;
      faults.forEach(r => {
        const hrs = (Date.now() - r.fault.createdTs) / 3600000;
        if (hrs > 48) {
          lateCount += 1;
          deduction += Math.ceil((hrs - 48) / 24) * 100;
        }
      });
      deduction = Math.min(3000, deduction);

      return {
        complied, nonComplied, shielded, locked, unchecked, decided,
        compPctDecided, nonCompPctDecided,
        compPct90, nonCompPct90, shieldedPct90, lockedPct90, uncheckedPct90,
        compliedCodes, nonCompliedCodes, heaterCodes, warningCodes, violationCodes, supplyCodes,
        faults, lateCount, deduction, perFloor
      };
    }

    // =========================================================================
    // الإجراءات الميدانية + التنقل الذكي + الإدخال السريع
    // =========================================================================
    function getNextIncompleteFloor(currentFloorCode) {
      const order = ["6", "5", "4", "3", "2", "1"];
      const startIdx = order.indexOf(currentFloorCode);
      for (let step = 1; step < order.length; step++) {
        const fc = order[(startIdx + step) % order.length];
        if (getFilteredFloorRooms(fc).length) return FLOORS.find(x => x.code === fc);
      }
      return null;
    }

    function jumpSmart(floorCode, fromCode) {
      const remaining = getFilteredFloorRooms(floorCode).filter(r => r.code !== fromCode);
      if (!remaining.length) {
        const stillSame = getFilteredFloorRooms(floorCode);
        if (stillSame.length) app.room = stillSame[0].code;
        else toast(app.roundFilter === "nonComplied" ? "✅ خلّصت غير الممتثلين بهذا الدور" : (app.roundFilter === "locked" ? "✅ خلّصت المقفلة بهذا الدور" : "🎉 اكتمل هذا الدور!"));
        return;
      }
      const curNum = parseInt(fromCode, 10);
      const dir = app.walkDir || 1;
      const ahead = remaining.filter(r => (dir === 1 ? parseInt(r.code, 10) > curNum : parseInt(r.code, 10) < curNum));
      if (ahead.length) {
        ahead.sort((a, b) => Math.abs(parseInt(a.code, 10) - curNum) - Math.abs(parseInt(b.code, 10) - curNum));
        app.room = ahead[0].code;
      } else {
        app.walkDir = dir * -1;
        remaining.sort((a, b) => Math.abs(parseInt(a.code, 10) - curNum) - Math.abs(parseInt(b.code, 10) - curNum));
        app.room = remaining[0].code;
      }
    }

    function setUndoPoint() {
      undoSnapshot = JSON.stringify(app);
      const ub = document.getElementById("btn-undo");
      if (ub) ub.classList.remove("hidden");
    }

    function undoLastAction() {
      if (navTimer) { clearTimeout(navTimer); navTimer = null; }
      if (!undoSnapshot) return;
      app = JSON.parse(undoSnapshot);
      undoSnapshot = null;
      document.getElementById("btn-undo").classList.add("hidden");
      saveApp();
      renderAll(false);
      toast("↩️ تم التراجع");
    }

    function toggleAutoNext() {
      app.autoNext = !app.autoNext;
      saveApp();
      renderInspector(false);
      toast(app.autoNext ? "🧭 التنقل التلقائي شغال" : "⏸️ التنقل يدوي");
    }

    function setRoundFilter(f) {
      app.roundFilter = f;
      const matches = getFilteredFloorRooms(app.floor);
      if (matches.length && !matches.some(r => r.code === app.room)) app.room = matches[0].code;
      saveApp();
      renderInspector(false);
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

    function saveRoomNote(val) {
      const rm = app.rooms[app.room];
      if (!rm) return;
      rm.note = val;
      saveApp();
      renderReport();
    }

    function doRoomAction(action) {
      const rm = app.rooms[app.room];
      if (!rm) return;
      if (navTimer) { clearTimeout(navTimer); navTimer = null; }
      setUndoPoint();

      const recordedCode = rm.code;
      if (action === "clean") {
        rm.status = "clean";
        rm.fault = null;
        rm.supplyNeed = false;
        rm.note = "";
        rm.checkedTs = Date.now();
        toast(rm.warnings > 0 ? `🌟 ${recordedCode} نظيفة (إنذار سابق: ${rm.warnings})` : `🌟 ${recordedCode} نظيفة`);
      } else if (action === "locked") {
        rm.status = "locked";
        rm.checkedTs = Date.now();
        toast(`🔒 ${recordedCode} مقفلة`);
      } else if (action === "heater") {
        rm.status = rm.status === "heater" ? "basket" : "heater";
        rm.checkedTs = Date.now();
        toast(rm.status === "heater" ? `🍳 سخان في ${recordedCode}` : `📥 سُلّم سخان ${recordedCode} بالسبت`);
      } else if (action === "supply") {
        rm.supplyNeed = !rm.supplyNeed;
        rm.checkedTs = Date.now();
        toast(rm.supplyNeed ? `📦 تزويد لغرفة ${recordedCode}` : `✅ أُلغي التزويد (${recordedCode})`);
      } else if (action === "warn_or_violate") {
        // درع العدالة: يمنع الإنذار أو المخالفة عند وجود عطل مفتوح
        if (rm.fault) {
          toast("🛡️ درع العدالة: يوجد عطل مفتوح");
          return;
        }
        if (rm.warnings >= 1) {
          rm.warnings += 1;
          rm.status = "violation";
          toast(`🚨 مخالفة تكرار على ${recordedCode} (×${rm.warnings})`);
        } else {
          rm.warnings = 1;
          rm.status = "warning";
          toast(`⚠️ إنذار أول على ${recordedCode}`);
        }
        rm.checkedTs = Date.now();
      } else if (action.startsWith("fault:")) {
        const fType = action.split(":")[1];
        if (rm.fault && rm.fault.type === fType) {
          rm.fault = null;
          toast(`✅ أُغلق ${FAULT_META[fType].label} (${recordedCode})`);
        } else {
          rm.fault = { type: fType, createdTs: Date.now() };
          toast(`🛠️ ${FAULT_META[fType].label} (${recordedCode})`);
        }
        rm.checkedTs = Date.now();
      }

      saveApp();
      renderAll(true);

      if (app.autoNext) {
        navTimer = setTimeout(() => {
          jumpSmart(app.floor, recordedCode);
          saveApp();
          renderInspector(false);
        }, 280);
      }
    }

    function resetRoomWarnings(code) {
      const rm = app.rooms[code];
      if (!rm) return;
      setUndoPoint();
      rm.warnings = 0;
      if (rm.status === "warning" || rm.status === "violation") rm.status = "clean";
      saveApp();
      renderAll(false);
      toast(`🧹 تم مسح إنذار غرفة ${code}`);
    }

    // إدخال سريع بالكتابة أو الإملاء الصوتي (مثال: 609 تمام 604 سخان 404 صوبر يهرب)
    function applyQuickBatch() {
      const box = document.getElementById("quick-batch-input");
      const raw = normalizeDigits(box ? box.value : "").trim();
      if (!raw) { toast("اكتب الملاحظات أولاً"); return; }

      const matches = [...raw.matchAll(/(?<!\d)([1-6]\d{2})(?!\d)/g)];
      if (!matches.length) { toast("ما لقيت أرقام غرف صحيحة (101–619)"); return; }

      setUndoPoint();
      let updated = 0;
      let shieldedHits = 0;

      for (let i = 0; i < matches.length; i++) {
        const code = matches[i][1];
        const rm = app.rooms[code];
        if (!rm) continue;
        const start = matches[i].index + code.length;
        const end = i + 1 < matches.length ? matches[i + 1].index : raw.length;
        const seg = raw.slice(start, end).replace(/^[،,:\-\s]+|[،,:\-\s]+$/g, "").trim();
        if (!seg) continue;

        let touched = false;
        if (/مقفل|قفل|مغلق/.test(seg)) {
          rm.status = "locked";
          touched = true;
        } else if (/سبت|سلم|مسلم/.test(seg)) {
          rm.status = "basket";
          touched = true;
        } else if (/سخان|طبخ|قدر|دافور/.test(seg)) {
          rm.status = "heater";
          touched = true;
        } else if (/نظيف|تمام|سليم|اوك|أوكي|جاهز/.test(seg)) {
          rm.status = "clean";
          rm.fault = null;
          rm.supplyNeed = false;
          rm.note = "";
          touched = true;
        }

        if (/مكيف|تكييف|\bac\b/i.test(seg)) {
          rm.fault = { type: "ac", createdTs: Date.now() };
          touched = true;
        } else if (/صوبر|سباك|تسريب|تهريب|سيفون|حنفي|مغسل|ماء|مويه/.test(seg)) {
          rm.fault = { type: "pl", createdTs: Date.now() };
          touched = true;
        } else if (/كهرب|فيش|لمب|اضاء|إضاء/.test(seg)) {
          rm.fault = { type: "el", createdTs: Date.now() };
          touched = true;
        } else if (/حشر|بق/.test(seg)) {
          rm.fault = { type: "ps", createdTs: Date.now() };
          touched = true;
        }

        if (/تزويد|ناقص|ريموت|قطع/.test(seg)) {
          rm.supplyNeed = true;
          touched = true;
        }

        if (/مخالف|تكرار|انذار|إنذار|تنبيه|وسخ|قوارير|اكل|أكل/.test(seg)) {
          if (rm.fault) {
            shieldedHits += 1;
          } else if (rm.warnings >= 1) {
            rm.warnings += 1;
            rm.status = "violation";
          } else {
            rm.warnings = 1;
            rm.status = "warning";
          }
          touched = true;
        }

        // احفظ التفاصيل النصية إذا كانت أطول من كلمة واحدة بسيطة
        const cleanNote = seg.replace(/^(تمام|نظيفة?|مقفلة?|سخان|مخالفة|إنذار|انذار|تزويد)\s*/g, "").trim();
        if (cleanNote && !/^(تمام|نظيفة?|مقفلة?|سخان|مكيف|سباكة|كهرباء|تزويد|بالسبت|سبت)$/.test(cleanNote)) {
          rm.note = cleanNote.slice(0, 75);
        }

        if (touched) {
          rm.checkedTs = Date.now();
          app.room = code;
          app.floor = rm.floor;
          updated += 1;
        }
      }

      if (!updated) { toast("لم أتمكن من فهم الحالة — اكتب مثل: 604 سخان"); return; }
      if (box) box.value = "";
      saveApp();
      renderAll(true);
      toast(shieldedHits ? `✅ سُجّلت ${updated} غرف (🛡️ حُميت ${shieldedHits})` : `✅ سُجّلت ${updated} غرف وتحدّث التقرير تحت`);
    }

    // =========================================================================
    // تتبع 3 أيام: اليوم / بكرة / بعد بكرة
    // =========================================================================
    function saveDaySnapshot(idx, advanceNext) {
      const st = computeStats();
      const dm = getDayMeta(idx);
      app.daySnapshots[idx] = {
        prefix: dm.prefix,
        dayName: dm.dayName,
        dateShort: dm.dateShort,
        complied: st.complied,
        nonComplied: st.nonComplied,
        decided: st.decided,
        compPctDecided: st.compPctDecided,
        nonCompPctDecided: st.nonCompPctDecided,
        compliedCodes: st.compliedCodes.slice(),
        nonCompliedCodes: st.nonCompliedCodes.slice()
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
        saveApp();
        renderAll(false);
        scrollToEl("top-round");
        toast(`➡️ حُفظ ${dm.prefix} وترحّلت غير الممتثلة (${st.nonComplied}) إلى ${getDayMeta(idx + 1).prefix}`);
      } else {
        saveApp();
        renderAll(false);
        toast(`💾 حُفظت لقطة ${dm.prefix}`);
      }
    }

    function setActiveDayIdx(idx) {
      app.activeDayIdx = idx;
      saveApp();
      renderAll(false);
    }

    function resetPlanStartToday() {
      app.planStartIso = localIsoToday();
      app.activeDayIdx = 0;
      app.daySnapshots = [null, null, null];
      saveApp();
      renderAll(false);
      toast("📅 ضُبط اليوم كبداية للـ 3 أيام");
    }

    function startNewCycle() {
      setUndoPoint();
      Object.values(app.rooms).forEach(r => { r.checkedTs = 0; });
      saveApp();
      renderAll(false);
      scrollToEl("top-round");
      toast("🔄 بدأت دورة 5 أيام جديدة");
    }

    function clearAllWarnings() {
      setUndoPoint();
      Object.values(app.rooms).forEach(r => {
        r.warnings = 0;
        if (r.status === "warning" || r.status === "violation") r.status = "clean";
      });
      saveApp();
      renderAll(false);
      toast("🧹 تم تصفير الإنذارات");
    }

    function exportBackupJson() {
      const blob = new Blob([JSON.stringify(app, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `sakan_u3_backup_${localIsoToday()}.json`;
      a.click();
      toast("💾 نُزّلت النسخة الاحتياطية");
    }

    function copyRoomLink() {
      const url = `${window.location.origin}/?room=${app.room}`;
      if (navigator.clipboard) navigator.clipboard.writeText(url).catch(() => {});
      toast(`🔗 نُسخ رابط غرفة ${app.room}`);
    }

    // =========================================================================
    // دوال العرض
    // =========================================================================
    function renderInspector(justRecorded) {
      const st = computeStats();
      const dm = getDayMeta(app.activeDayIdx || 0);
      document.getElementById("active-day-badge").textContent = `${dm.prefix} ${dm.dateShort}`;

      const autoBtn = document.getElementById("btn-autonext");
      if (app.autoNext) {
        autoBtn.textContent = "🧭 تلقائي";
        autoBtn.className = "text-[11px] font-black px-2 py-1 rounded-lg bg-sky-500/20 border border-sky-400/60 text-sky-200";
      } else {
        autoBtn.textContent = "⏸️ يدوي";
        autoBtn.className = "text-[11px] font-black px-2 py-1 rounded-lg bg-amber-500/20 border border-amber-400/60 text-amber-200";
      }

      document.getElementById("floor-bar").innerHTML = FLOORS.map(f => {
        const active = app.floor === f.code;
        return `<button onclick="selectFloor('${f.code}')"
                        class="py-2 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500 text-slate-950" : "border-white/10 bg-[#070b14] text-slate-300"}">
                  ${f.short}
                </button>`;
      }).join("");

      document.getElementById("live-pct-strip").innerHTML = `
        <div class="flex justify-between items-center text-[11px] font-black">
          <span class="text-emerald-300">✅ ممتثل ${st.decided ? st.compPctDecided + "%" : "0%"} (${st.complied})</span>
          <span class="text-rose-300">⚠️ غير ممتثل ${st.decided ? st.nonCompPctDecided + "%" : "0%"} (${st.nonComplied})</span>
          <span class="text-slate-400">باقي ${st.unchecked}</span>
        </div>
        <div class="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden flex">
          <div class="bg-emerald-400 h-full" style="width:${st.compPct90}%"></div>
          <div class="bg-rose-500 h-full" style="width:${st.nonCompPct90}%"></div>
          <div class="bg-sky-400 h-full" style="width:${st.shieldedPct90}%"></div>
          <div class="bg-slate-400 h-full" style="width:${st.lockedPct90}%"></div>
        </div>
      `;

      const fl = FLOORS.find(x => x.code === app.floor);
      const floorRooms = getFloorRooms(app.floor);

      const floorHeaters = floorRooms.filter(r => r.status === "heater").map(r => r.code);
      const floorViolations = floorRooms.filter(r => r.status === "violation").map(r => `${r.code}(×${r.warnings})`);
      const floorSupplies = floorRooms.filter(r => r.supplyNeed).map(r => r.code);
      const alertsHtml = [];
      if (floorHeaters.length) alertsHtml.push(`<div class="bg-amber-500/15 border border-amber-400/50 rounded-xl px-3 py-1.5 text-xs font-black text-amber-200 flex justify-between"><span>🔥 سخانات (${fl.short}):</span><span>${floorHeaters.join(" ، ")}</span></div>`);
      if (floorViolations.length) alertsHtml.push(`<div class="bg-rose-500/15 border border-rose-400/50 rounded-xl px-3 py-1.5 text-xs font-black text-rose-200 flex justify-between"><span>🚨 تكرار (${fl.short}):</span><span>${floorViolations.join(" ، ")}</span></div>`);
      if (floorSupplies.length) alertsHtml.push(`<div class="bg-indigo-500/15 border border-indigo-400/50 rounded-xl px-3 py-1.5 text-xs font-black text-indigo-200 flex justify-between"><span>📦 تزويد (${fl.short}):</span><span>${floorSupplies.join(" ، ")}</span></div>`);
      document.getElementById("floor-alerts").innerHTML = alertsHtml.join("");

      const fAllCnt = floorRooms.filter(r => !isHidden5Days(r)).length;
      const fNcCnt = floorRooms.filter(r => classifyRoom(r) === "nonComplied").length;
      const fLkCnt = floorRooms.filter(r => classifyRoom(r) === "locked").length;
      document.getElementById("round-filter-bar").innerHTML = [
        { id: "all", lbl: `الكل (${fAllCnt})`, on: "bg-sky-500 text-slate-950 border-sky-300" },
        { id: "nonComplied", lbl: `غير ممتثل (${fNcCnt})`, on: "bg-rose-500 text-white border-rose-300" },
        { id: "locked", lbl: `مقفلة (${fLkCnt})`, on: "bg-slate-600 text-white border-slate-400" }
      ].map(fb => `<button onclick="setRoundFilter('${fb.id}')" class="py-1.5 rounded-xl text-[11px] font-black border ${app.roundFilter === fb.id ? fb.on : "bg-[#070b14] text-slate-400 border-white/10"}">${fb.lbl}</button>`).join("");

      document.getElementById("walk-dir-lbl").textContent = app.walkDir === 1 ? "⬆️ تصاعدي" : "⬇️ تنازلي";

      const remaining = getFilteredFloorRooms(app.floor);
      document.getElementById("room-chips-row").innerHTML = remaining.length
        ? remaining.map(r => {
            const sel = r.code === app.room;
            let bg = "bg-[#161f30] text-slate-200 border-white/10";
            let prefix = "";
            if (r.status === "violation") { bg = "bg-rose-500/25 text-rose-200 border-rose-400/60"; prefix = "🚨"; }
            else if (r.warnings >= 1) { bg = "bg-orange-500/25 text-orange-200 border-orange-400/60"; prefix = "⚠️"; }
            else if (r.fault) { bg = "bg-sky-500/25 text-sky-200 border-sky-400/50"; prefix = "🛠️"; }
            else if (r.supplyNeed) { bg = "bg-indigo-500/25 text-indigo-200 border-indigo-400/50"; prefix = "📦"; }
            else if (r.status === "heater") { bg = "bg-amber-500/25 text-amber-200 border-amber-400/50"; prefix = "🍳"; }
            else if (r.status === "locked") { bg = "bg-emerald-950/50 text-emerald-300 border-emerald-500/40"; prefix = "🔒"; }
            const ring = sel ? "ring-2 ring-emerald-400 bg-emerald-500/25 text-white" : "";
            return `<button onclick="selectRoomChip('${r.code}')" class="${bg} ${ring} border rounded-xl px-3 py-1.5 text-xs font-black shrink-0">${prefix}${r.code}</button>`;
          }).join("")
        : `<span class="text-xs font-black text-emerald-300 px-1 py-1">✅ اكتمل هذا الجزء من ${fl.name}</span>`;

      const rm = app.rooms[app.room];
      const nextFloor = !remaining.length ? getNextIncompleteFloor(app.floor) : null;

      let statusBadge = `<span class="bg-emerald-500/15 border border-emerald-400/40 text-emerald-300 px-3 py-0.5 rounded-full text-xs font-black">جاهزة للاعتماد</span>`;
      if (rm.fault) {
        const fm = FAULT_META[rm.fault.type] || FAULT_META.ac;
        statusBadge = `<span class="bg-sky-500/20 border border-sky-400 text-sky-200 px-3 py-0.5 rounded-full text-xs font-black">${fm.emoji} ${fm.label} (🛡️ محمية)</span>`;
      } else if (rm.status === "violation") {
        statusBadge = `<span class="bg-rose-500/25 border border-rose-400 text-rose-200 px-3 py-0.5 rounded-full text-xs font-black">🚨 مخالفة تكرار (×${rm.warnings})</span>`;
      } else if (rm.status === "warning") {
        statusBadge = `<span class="bg-orange-500/25 border border-orange-400 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">⚠️ إنذار أول (التكرار = مخالفة)</span>`;
      } else if (rm.status === "heater") {
        statusBadge = `<span class="bg-amber-500/20 border border-amber-400 text-amber-200 px-3 py-0.5 rounded-full text-xs font-black">🍳 سخان غير مسلّم</span>`;
      } else if (rm.status === "basket") {
        statusBadge = `<span class="bg-teal-500/20 border border-teal-400 text-teal-200 px-3 py-0.5 rounded-full text-xs font-black">📥 ممتثل — بالسبت</span>`;
      } else if (rm.status === "locked") {
        statusBadge = `<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-3 py-0.5 rounded-full text-xs font-black">🔒 مقفلة (مؤجلة)</span>`;
      } else if (rm.checkedTs > 0) {
        statusBadge = rm.warnings >= 1
          ? `<span class="bg-orange-500/15 border border-orange-400/50 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">✅ ممتثلة (⚠️ إنذار سابق ${rm.warnings})</span>`
          : `<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-3 py-0.5 rounded-full text-xs font-black">✅ ممتثلة (مخفية 5 أيام)</span>`;
      } else if (rm.warnings >= 1) {
        statusBadge = `<span class="bg-orange-500/15 border border-orange-400/50 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">⚠️ عليها إنذار سابق (${rm.warnings})</span>`;
      }

      const cardFlash = justRecorded ? "border-emerald-400 bg-emerald-950/35 scale-[0.99]" : "border-white/10 bg-[#070b14]";

      document.getElementById("center-room-stage").innerHTML = `
        <div class="${cardFlash} border rounded-2xl py-2.5 px-3 text-center space-y-1 transition-all">
          <div class="text-[11px] font-bold text-slate-400">${fl.name}</div>
          <div class="text-5xl font-black text-white leading-none py-0.5">${rm.code}</div>
          <div>${statusBadge}</div>
          ${rm.supplyNeed ? `<div><span class="bg-indigo-500/20 border border-indigo-400 text-indigo-200 px-2.5 py-0.5 rounded-full text-[10px] font-black">📦 مطلوب تزويد</span></div>` : ""}
          ${rm.warnings > 0 ? `<button onclick="resetRoomWarnings('${rm.code}')" class="text-[10px] text-slate-400 underline font-bold">مسح الإنذار (${rm.warnings})</button>` : ""}
          ${nextFloor ? `<div class="pt-1"><button onclick="selectFloor('${nextFloor.code}')" class="px-4 py-1.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">انتقل إلى ${nextFloor.name} ➔</button></div>` : ""}
        </div>
      `;

      const noteEl = document.getElementById("room-note-input");
      if (noteEl && document.activeElement !== noteEl) {
        noteEl.value = rm.note || "";
      }

      const linkBtn = document.getElementById("btn-copy-room-link");
      if (linkBtn) linkBtn.textContent = `🔗 نسخ رابط الساكن لغرفة ${rm.code}`;

      const isRepeat = rm.warnings >= 1;
      const warnBtnClass = isRepeat
        ? "col-span-4 py-3.5 rounded-2xl bg-rose-500/25 border border-rose-400 text-rose-200 font-black text-xs"
        : "col-span-4 py-3.5 rounded-2xl bg-orange-500/25 border border-orange-400 text-orange-200 font-black text-xs";

      document.getElementById("thumb-controls").innerHTML = `
        <div class="grid grid-cols-5 gap-1">
          <button onclick="doRoomAction('heater')" class="py-2.5 rounded-xl font-black text-[11px] border ${rm.status === "heater" ? "bg-amber-500 text-slate-950 border-amber-300" : "bg-[#070b14] border-white/15 text-amber-200"}">🍳 سخان</button>
          <button onclick="doRoomAction('fault:ac')" class="py-2.5 rounded-xl font-black text-[11px] border ${rm.fault?.type === "ac" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] border-white/15 text-sky-200"}">❄️ مكيف</button>
          <button onclick="doRoomAction('fault:pl')" class="py-2.5 rounded-xl font-black text-[11px] border ${rm.fault?.type === "pl" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] border-white/15 text-sky-200"}">💧 سباكة</button>
          <button onclick="doRoomAction('fault:el')" class="py-2.5 rounded-xl font-black text-[11px] border ${rm.fault?.type === "el" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] border-white/15 text-sky-200"}">⚡ كهرباء</button>
          <button onclick="doRoomAction('supply')" class="py-2.5 rounded-xl font-black text-[11px] border ${rm.supplyNeed ? "bg-indigo-500 text-white border-indigo-300" : "bg-[#070b14] border-white/15 text-indigo-200"}">📦 تزويد</button>
        </div>

        <div class="grid grid-cols-12 gap-1.5">
          <button onclick="doRoomAction('warn_or_violate')" class="${warnBtnClass}">${isRepeat ? "🚨 تكرار ➔" : "⚠️ إنذار ➔"}</button>
          <button onclick="doRoomAction('locked')" class="col-span-4 py-3.5 rounded-2xl bg-emerald-950/60 border border-emerald-500/50 text-emerald-200 font-black text-xs">🔒 مقفلة ➔</button>
          <button onclick="doRoomAction('clean')" class="col-span-4 py-3.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm shadow-lg">🌟 نظيفة ➔</button>
        </div>
      `;

      const jLbl = document.getElementById("jump-report-lbl");
      if (jLbl) {
        jLbl.textContent = `⬇️ التقرير جاهز تحت (أعطال: ${st.faults.length} • غير ممتثل: ${st.nonComplied})`;
      }
    }

    function renderCompliance() {
      const st = computeStats();
      const idx = app.activeDayIdx || 0;
      const curDm = getDayMeta(idx);

      const savedList = [0, 1, 2].map(i => app.daySnapshots[i]).filter(Boolean);
      let diffHtml = "";
      if (savedList.length >= 2) {
        const prev = savedList[savedList.length - 2];
        const curr = savedList[savedList.length - 1];
        const prevNC = new Set(prev.nonCompliedCodes || []);
        const improved = (curr.compliedCodes || []).filter(c => prevNC.has(c));
        const persisted = (curr.nonCompliedCodes || []).filter(c => prevNC.has(c));
        const delta = curr.compPctDecided - prev.compPctDecided;
        diffHtml = `
          <div class="bg-[#070b14] border border-teal-500/35 rounded-xl p-2 text-[11px] space-y-0.5">
            <div class="font-black text-teal-300">🔁 ${prev.prefix} ← ${curr.prefix} (<span class="${delta >= 0 ? "text-emerald-300" : "text-rose-300"}">${delta >= 0 ? "+" : ""}${delta}%</span>)</div>
            <div>• تحوّلوا لممتثلين ✅: <b class="text-emerald-300">${improved.length ? improved.join("، ") : "لا يوجد"}</b></div>
            <div>• استمروا غير ممتثلين 🚨: <b class="text-rose-300">${persisted.length ? persisted.join("، ") : "لا يوجد"}</b></div>
          </div>
        `;
      }

      document.getElementById("compliance-section").innerHTML = `
        <div class="flex items-center justify-between">
          <span class="text-xs font-black text-sky-300">📊 النسب وتتبع 3 أيام (ثابت: 90 غرفة)</span>
          <span class="text-[10px] font-bold text-slate-400">🛡️ ${st.shielded} • 🔒 ${st.locked} • ⏳ ${st.unchecked}</span>
        </div>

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
                  ? `<div class="text-[10px] font-black text-emerald-300 mt-0.5">✅ ${snap.compPctDecided}% (${snap.complied})</div>
                     <div class="text-[10px] font-black text-rose-300">⚠️ ${snap.nonCompPctDecided}% (${snap.nonComplied})</div>`
                  : `<div class="text-[9px] text-slate-500 mt-1">—</div>`}
              </button>
            `;
          }).join("")}
        </div>

        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="saveDaySnapshot(${idx}, false)" class="py-2 rounded-xl bg-sky-500/20 border border-sky-400/60 text-sky-200 font-black text-[11px]">
            💾 حفظ ${curDm.prefix}
          </button>
          <button onclick="saveDaySnapshot(${idx}, true)" class="py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-[11px]">
            ${idx < 2 ? `➡️ حفظ وترحيل لـ ${getDayMeta(idx + 1).prefix}` : "💾 حفظ الإغلاق النهائي"}
          </button>
        </div>

        ${diffHtml}

        <details class="pt-0.5">
          <summary class="text-[11px] font-black text-slate-400 py-1 flex justify-between">
            <span>تفصيل الأدوار الستة (19 / 19 / 19 / 19 / 7 / 7)</span>
            <span>عرض ▾</span>
          </summary>
          <div class="space-y-1 pt-1 text-[10px]">
            ${st.perFloor.map(f => `
              <div class="bg-[#070b14] border border-white/10 rounded-lg px-2 py-1 flex items-center justify-between gap-2">
                <span class="font-black text-white w-14 shrink-0">${f.short} (${f.total})</span>
                <div class="flex-1 flex gap-1.5 justify-center font-bold">
                  <span class="text-emerald-300">✅${f.complied}</span>
                  <span class="text-rose-300">⚠️${f.nonComplied}</span>
                  <span class="text-sky-300">🛡️${f.shielded}</span>
                  <span class="text-slate-300">🔒${f.locked}</span>
                  <span class="text-slate-500">⏳${f.unchecked}</span>
                </div>
                <span class="font-black w-10 text-left ${f.pct === null ? "text-slate-500" : (f.pct >= 80 ? "text-emerald-300" : "text-amber-300")}">${f.pct === null ? "—" : f.pct + "%"}</span>
              </div>
            `).join("")}
          </div>
        </details>
      `;
    }

    function switchReport(mode) {
      app.reportMode = mode;
      saveApp();
      renderReport();
    }

    function renderReport() {
      const bBm = document.getElementById("rep-tab-bm");
      const bOp = document.getElementById("rep-tab-op");
      if (app.reportMode === "operator") {
        bOp.className = "py-2.5 rounded-xl bg-purple-600 text-white font-black text-xs";
        bBm.className = "py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs";
      } else {
        bBm.className = "py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs";
        bOp.className = "py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs";
      }

      const st = computeStats();
      const hotspots = detectParetoHotspots();
      const dm = getDayMeta(app.activeDayIdx || 0);
      let txt = "";

      if (app.reportMode === "operator") {
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          `🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3* (${dm.dateShort})`,
          "المشرف: *فارس العصيمي*",
          "────────────────────"
        ];
        if (!st.faults.length && !st.supplyCodes.length) {
          lines.push("✅ لا توجد أعطال صيانة أو طلبات تزويد مفتوحة حالياً.");
        } else {
          st.faults.forEach(r => {
            const fl = FLOORS.find(x => x.code === r.floor);
            const fm = FAULT_META[r.fault.type] || FAULT_META.ac;
            const hrs = Math.max(1, Math.round((Date.now() - r.fault.createdTs) / 3600000));
            const lateTag = hrs > 48 ? " 🚨 [تجاوز 48س]" : "";
            const notePart = r.note ? ` — (${r.note})` : "";
            lines.push(`• ${fm.emoji} غرفة *${r.code}* (${fl.urdu}) [${fm.prefix}-${r.code}] : *${fm.label}* (${fm.urdu})${notePart}${lateTag} — ✅ نعم | ❌ لا`);
          });
          if (st.supplyCodes.length) {
            lines.push(`• 📦 *تزويد وقطع غيار (سامان درکار):* غرف ${st.supplyCodes.join("، ")}`);
          }
          if (hotspots.length) {
            lines.push("────────────────────");
            hotspots.forEach(h => {
              lines.push(`🔮 *فحص وقائي:* تكرار (${h.faultLabel}) في ${h.floorName} — غرف: ${h.codes.join("، ")}`);
            });
          }
        }
        txt = lines.join("\n");
      } else {
        const done5d = Object.values(app.rooms).filter(isHidden5Days).length;
        const repeatDetails = st.violationCodes.map(c => {
          const rm = app.rooms[c];
          return rm.note ? `${c} (×${rm.warnings} - ${rm.note})` : `${c} (×${rm.warnings})`;
        });
        const warnDetails = st.warningCodes.map(c => {
          const rm = app.rooms[c];
          return rm.note ? `${c} (${rm.note})` : c;
        });
        const dayLines = [];
        for (let i = 0; i < 3; i++) {
          const s = app.daySnapshots[i];
          if (s) dayLines.push(`   - ${s.prefix} (${s.dayName} ${s.dateShort}): ممتثل *${s.compPctDecided}% (${s.complied})* | غير ممتثل *${s.nonCompPctDecided}% (${s.nonComplied})*`);
        }

        const lines = [
          "سعادة *أستاذ باسم السلمي* المحترم",
          "السلام عليكم ورحمة الله وبركاته 🌹",
          `📊 *التقرير التشغيلي ونسب الامتثال — سكن جامعة 3 (${dm.dayName} ${dm.dateShort})*`,
          "────────────────────",
          `• *نطاق الفحص:* ${done5d} / 90 غرفة (دورة 5 أيام)`,
          `• *النسب (من المفحوص المؤكّد ${st.decided}):*`,
          `   - ✅ الممتثلون: *${st.decided ? st.compPctDecided + "%" : "0%"}* (${st.complied} | ${st.compPct90}% من الـ 90)`,
          `   - ⚠️ غير الممتثلين: *${st.decided ? st.nonCompPctDecided + "%" : "0%"}* (${st.nonComplied} | ${st.nonCompPct90}% من الـ 90)`,
          `   - 🛡️ درع عطل: *${st.shielded}* (${st.shieldedPct90}%) | 🔒 مقفلة: *${st.locked}* (${st.lockedPct90}%) | متبقي: *${st.unchecked}* (${st.uncheckedPct90}%)`,
          ...(dayLines.length ? ["• *سجل 3 أيام:*", ...dayLines] : []),
          `• *الصيانة والحسم (SLA 48س):* *${st.faults.length}* أعطال | تجاوز +48س: *${st.lateCount}* | الحسم المستحق: *${st.deduction} ريال*`,
          `• *تفصيل غير الممتثلين:*`,
          `   - إنذار أول: *${warnDetails.length ? warnDetails.join("، ") : "لا يوجد"}*`,
          `   - مخالفات تكرار: *${repeatDetails.length ? repeatDetails.join("، ") : "لا يوجد"}*`,
          `   - سخانات غير مسلّمة: *${st.heaterCodes.length ? st.heaterCodes.join("، ") : "لا يوجد"}*`,
          `• *التزويد:* ${st.supplyCodes.length ? `غرف (${st.supplyCodes.join("، ")})` : "لا يوجد نقص"}`,
          ...(hotspots.length ? hotspots.map(h => `• 🔮 *ملاحظة وقائية:* تكرار (${h.faultLabel}) في ${h.floorName} (${h.codes.join("، ")})`) : []),
          "────────────────────",
          "مقدّمه: *فارس العصيمي*"
        ];
        txt = lines.join("\n");
      }

      document.getElementById("wa-text-box").textContent = txt;
      document.getElementById("btn-direct-wa").href = `https://wa.me/?text=${encodeURIComponent(txt)}`;
      const pill = document.getElementById("report-meta-pill");
      if (pill) pill.textContent = `${st.complied + st.nonComplied}/90 مفحوص • ${st.faults.length} أعطال`;
    }

    function copyReportText() {
      const txt = document.getElementById("wa-text-box").textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
      toast("📋 تم نسخ التقرير!");
    }

    function renderAll(justRecorded) {
      renderInspector(justRecorded);
      renderCompliance();
      renderReport();
    }

    // =========================================================================
    // وضع الساكن (?room=XXX) — مبسّط جداً بدون دخول الإدارة
    // =========================================================================
    function renderResidentMode(roomCode) {
      document.getElementById("main-screen").classList.add("hidden");
      const resEl = document.getElementById("resident-screen");
      resEl.classList.remove("hidden");
      const rm = app.rooms[roomCode];
      const fl = FLOORS.find(x => x.code === rm.floor);
      resEl.innerHTML = `
        <div class="card p-5 text-center space-y-1.5">
          <div class="text-xs text-slate-400">سكن جامعة 3 • بوابة الغرفة</div>
          <div class="text-5xl font-black text-white">${rm.code}</div>
          <div class="text-xs text-emerald-300 font-bold">${fl.name} • ${fl.urdu}</div>
        </div>
        <div class="space-y-2">
          <button onclick="residentTap('${rm.code}','ac')" class="w-full py-3.5 rounded-2xl bg-sky-500 text-slate-950 font-black text-sm">❄️ بلاغ تكييف (AC)</button>
          <button onclick="residentTap('${rm.code}','pl')" class="w-full py-3.5 rounded-2xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-sm">💧 بلاغ سباكة (Plumbing)</button>
          <button onclick="residentTap('${rm.code}','el')" class="w-full py-3.5 rounded-2xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-sm">⚡ بلاغ كهرباء (Electrical)</button>
          <button onclick="residentTap('${rm.code}','basket')" class="w-full py-3.5 rounded-2xl bg-amber-500 text-slate-950 font-black text-sm">📥 وضعت السخان في سبت المُسلّم</button>
          ${rm.fault ? `<button onclick="residentTap('${rm.code}','verify')" class="w-full py-3.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm">👍 أؤكد اكتمال الإصلاح</button>` : ""}
        </div>
      `;
    }

    function residentTap(code, kind) {
      const rm = app.rooms[code];
      if (!rm) return;
      if (kind === "basket") { rm.status = "basket"; rm.checkedTs = Date.now(); toast("✅ تم توثيق التسليم بالسبت، شكراً لك!"); }
      else if (kind === "verify") { rm.fault = null; toast("✅ تم تأكيد الإصلاح وإغلاق البلاغ!"); }
      else { rm.fault = { type: kind, createdTs: Date.now() }; toast("✅ تم تسجيل بلاغ الصيانة!"); }
      saveApp();
      renderResidentMode(code);
    }

    if (INIT_ROOM && app.rooms[INIT_ROOM]) {
      if (INIT_ACTION === "basket") { app.rooms[INIT_ROOM].status = "basket"; app.rooms[INIT_ROOM].checkedTs = Date.now(); saveApp(); }
      else if (INIT_ACTION === "verify") { app.rooms[INIT_ROOM].fault = null; saveApp(); }
      renderResidentMode(INIT_ROOM);
    } else {
      renderAll(false);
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
    st.iframe(PAGE, height=920)
else:
    components.html(PAGE, height=920, scrolling=True)
