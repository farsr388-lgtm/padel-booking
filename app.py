import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# سكن جامعة 3 — النسخة الميدانية المبسّطة v24.0 (بمتناول الإبهام)
# إجمالي 102 غرفة: د4(19) • د3(19) • د2(19) • د1(19) • M(19: 201–219) • M2(7)
# نظافة + سخان مستقلة • سجل تعديلات حي • تقرير واتساب وأرشيف للرجوع له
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
    page_title="سكن جامعة 3 | الجولة المبسّطة v24.0",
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
    min-height: 98vh !important;
    border: none !important;
    display: block !important;
}
div[data-testid="stExpander"] {
    max-width: 460px;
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
ROOM = ROOM if re.fullmatch(r"(10[1-7]|[2-6](0[1-9]|1[0-9]))", ROOM) else ""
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
  <title>سكن جامعة 3 | الجولة المبسّطة</title>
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
<body class="max-w-[460px] mx-auto px-2.5 pt-2 pb-12 space-y-2.5">

  <!-- ===================================================================== -->
  <!-- شاشة المشرف الواحدة: الجولة ← نظافة عامة ← التقرير ← المحفوظات         -->
  <!-- ===================================================================== -->
  <div id="main-screen" class="space-y-2.5">

    <!-- 1. الرأس والأدوار الستة (M = 19 غرفة: 201–219 | الإجمالي 102) -->
    <section id="top-round" class="card p-2.5 space-y-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-1.5">
          <span class="text-sm font-black text-white">🏢 سكن جامعة 3</span>
          <span id="total-rooms-badge" class="text-[10px] font-black text-sky-300 bg-sky-500/15 px-2 py-0.5 rounded-lg">102 غرفة</span>
        </div>
        <div class="flex items-center gap-1">
          <button onclick="undoLast()" id="btn-undo"
                  class="hidden text-[11px] font-black px-2.5 py-1 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-200">
            ↩️ تراجع
          </button>
          <button onclick="scrollToEl('report-section')"
                  class="text-[11px] font-black px-2.5 py-1 rounded-lg bg-emerald-500/20 border border-emerald-400/50 text-emerald-200">
            ⬇️ التقرير
          </button>
        </div>
      </div>

      <!-- أزرار الأدوار الستة -->
      <div id="floor-bar" class="grid grid-cols-6 gap-1"></div>

      <!-- شريط نسب الجولة الحي -->
      <div id="stats-bar" class="space-y-1"></div>
    </section>

    <!-- 2. شاشة الغرفة وأزرار الإبهام -->
    <section class="card p-2.5 space-y-2">
      <!-- فلاتر بسيطة تخدم الجولة فعلياً -->
      <div id="filter-bar" class="grid grid-cols-4 gap-1"></div>

      <!-- شريط أرقام الغرف الأفقي -->
      <div id="room-chips-row" class="flex gap-1.5 overflow-x-auto no-scrollbar py-0.5"></div>

      <!-- بطاقة الغرفة الحالية -->
      <div id="room-stage"></div>

      <!-- اختصارات ملاحظات النظافة والصيانة بلمسة واحدة + خانة ملاحظة -->
      <div class="space-y-1.5">
        <div id="quick-note-chips" class="flex gap-1 overflow-x-auto no-scrollbar"></div>
        <div class="flex gap-1">
          <input id="room-note-input" type="text" maxlength="90"
                 placeholder="اكتب ملاحظة للغرفة (قوارير، أكل، صوبر...)..."
                 oninput="saveRoomNote(this.value)"
                 class="flex-1 bg-[#070b14] border border-white/15 focus:border-teal-400 outline-none rounded-xl px-3 py-2.5 text-xs font-bold text-white placeholder-slate-500" />
          <button onclick="clearRoomNote()" title="مسح الملاحظة"
                  class="px-3 rounded-xl bg-[#070b14] border border-white/15 text-slate-400 text-xs font-black">
            ✕
          </button>
        </div>
      </div>

      <!-- أزرار الإبهام الكبيرة (مستقلة ولا تمسح بعضها) -->
      <div id="thumb-controls" class="space-y-1.5 pt-0.5"></div>
    </section>

    <!-- 3. ملاحظات النظافة العامة (خارج الغرف: ممر / درج / دورات مياه المسجد) -->
    <section id="area-clean-section" class="card p-2.5 space-y-2"></section>

    <!-- 4. تقرير الواتساب الحي (كل تعديل يظهر هنا مباشرة) -->
    <section id="report-section" class="card p-3 space-y-2 border-emerald-500/40">
      <div class="flex items-center justify-between gap-2">
        <span class="text-sm font-black text-emerald-300">📲 تقرير الجولة (مباشر)</span>
        <span id="report-live-pill" class="text-[10px] font-black text-slate-300 bg-[#070b14] px-2 py-0.5 rounded-lg">0 تعديل</span>
      </div>

      <div class="grid grid-cols-2 gap-1.5">
        <button onclick="setReportMode('basem')" id="rep-btn-bm"
                class="py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
          🏛️ أ. باسم السلمي
        </button>
        <button onclick="setReportMode('operator')" id="rep-btn-op"
                class="py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs">
          👷 المشغّل (أردو)
        </button>
      </div>

      <label class="flex items-center gap-2 text-[11px] font-bold text-slate-300 px-1 cursor-pointer">
        <input type="checkbox" id="chk-include-log" onchange="toggleIncludeLog(this.checked)" class="w-4 h-4 accent-emerald-500" />
        <span>إدراج سجل آخر التعديلات داخل التقرير</span>
      </label>

      <pre id="wa-text-box"
           class="bg-[#060a14] border border-white/10 rounded-xl p-3 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed max-h-[46vh] overflow-y-auto"></pre>

      <a id="btn-direct-wa" href="#" target="_blank" onclick="autoSaveBeforeShare()"
         class="block w-full py-3.5 rounded-2xl bg-[#25D366] text-slate-950 font-black text-sm text-center no-underline shadow-lg">
        📲 إرسال عبر واتساب (ويُحفظ تلقائياً)
      </a>

      <div class="grid grid-cols-2 gap-1.5">
        <button onclick="copyLiveReport()"
                class="py-2.5 rounded-xl bg-slate-800 border border-white/15 text-white font-black text-xs">
          📋 نسخ التقرير
        </button>
        <button onclick="saveCurrentReport(true)"
                class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400/50 text-sky-200 font-black text-xs">
          💾 حفظ للرجوع له
        </button>
      </div>

      <button onclick="scrollToEl('top-round')"
              class="w-full py-2 rounded-xl bg-[#070b14] border border-white/10 text-slate-300 font-black text-xs">
        ⬆️ رجوع للجولة فوق
      </button>
    </section>

    <!-- 5. التقارير المحفوظة (عشان ترجع لأي تقرير قديم بأي وقت) -->
    <section id="archive-section" class="card p-2.5 space-y-2"></section>

    <!-- 6. أدوات التصفير في سطر واحد مخفي عشان ما يصير ضغط غلط -->
    <details class="card px-3 py-2">
      <summary class="flex items-center justify-between text-xs font-black text-slate-400 py-0.5">
        <span>⚙️ أدوات الدورة الجديدة والتصفير</span>
        <span class="text-[10px]">اضغط ▾</span>
      </summary>
      <div class="pt-2 space-y-1.5">
        <button onclick="startNewCycle()"
                class="w-full py-2.5 rounded-xl bg-amber-500/20 border border-amber-400/50 text-amber-200 font-black text-xs">
          🔄 بدء جولة جديدة (إظهار كل الـ 102 غرفة مع بقاء الإنذارات)
        </button>
        <button onclick="confirmClearWarnings()" id="btn-clear-warn"
                class="w-full py-2.5 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-xs">
          🧹 تصفير الإنذارات والمخالفات
        </button>
        <button onclick="confirmResetRound()" id="btn-reset-all"
                class="w-full py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs">
          🧼 مسح ملاحظات الجولة الحالية (يبقى أرشيف التقارير محفوظاً)
        </button>
      </div>
    </details>

  </div>

  <!-- ===================================================================== -->
  <!-- شاشة الساكن (تفتح فقط عبر ?room=XXX بدون دخول الإدارة)                -->
  <!-- ===================================================================== -->
  <div id="resident-screen" class="hidden space-y-2.5 pt-4"></div>

  <div id="toast-msg" class="fixed top-2.5 left-1/2 -translate-x-1/2 z-50 pointer-events-none"></div>

  <script>
    const FLOORS = [
      { code: "6", short: "د4", name: "الدور الرابع", urdu: "چوتھی منزل 4", count: 19 },
      { code: "5", short: "د3", name: "الدور الثالث", urdu: "تیسری منزل 3", count: 19 },
      { code: "4", short: "د2", name: "الدور الثاني", urdu: "دوسری منزل 2", count: 19 },
      { code: "3", short: "د1", name: "الدور الأول",  urdu: "پہلی منزل 1",  count: 19 },
      { code: "2", short: "M",  name: "الدور M",      urdu: "ایم فلور M",     count: 19 },
      { code: "1", short: "M2", name: "الدور M2",     urdu: "ایم ٹو فلور M2", count: 7 }
    ];
    const TOTAL_ROOMS = FLOORS.reduce((s, f) => s + f.count, 0); // 102

    const FAULT_META = {
      ac: { label: "تكييف", emoji: "❄️", urdu: "اے سی ٹھیک کرنا ہے", prefix: "AC" },
      pl: { label: "سباكة", emoji: "💧", urdu: "پانی لیکج / صوبر ٹھیک کرنا ہے", prefix: "PL" },
      el: { label: "كهرباء", emoji: "⚡", urdu: "بجلی / ساکٹ ٹھیک کرنا ہے", prefix: "EL" },
      ps: { label: "حشرات", emoji: "🪲", urdu: "کیڑے مار اسپرے کرنا ہے", prefix: "PS" }
    };

    const QUICK_CHIPS = [
      { label: "قوارير ماء", kind: "clean" },
      { label: "أكل مكشوف", kind: "clean" },
      { label: "نفايات", kind: "clean" },
      { label: "مسح/أوساخ", kind: "clean" },
      { label: "دورة مياه", kind: "clean" },
      { label: "صوبر يهرب", kind: "fault", fault: "pl" },
      { label: "بق/حشرات", kind: "fault", fault: "ps" }
    ];

    const INIT_ROOM = "__ROOM__";
    const INIT_ACTION = "__ACTION__";
    const STORE_KEY = "sakan_u3_v24";

    function pad2(n) { return String(n).padStart(2, "0"); }

    function nowTimeStr() {
      const d = new Date();
      let h = d.getHours();
      const ampm = h >= 12 ? "م" : "ص";
      h = h % 12 || 12;
      return `${h}:${pad2(d.getMinutes())} ${ampm}`;
    }

    function nowDateLabel() {
      const d = new Date();
      const days = ["الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"];
      return `${days[d.getDay()]} ${d.getDate()}/${d.getMonth() + 1}`;
    }

    function esc(s) {
      return String(s == null ? "" : s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function cleanHintUrdu(text) {
      const t = String(text || "");
      const out = [];
      if (/قوارير|ماء|مويه/.test(t)) out.push("پانی کی بوتلیں");
      if (/اكل|أكل/.test(t)) out.push("کھلا کھانا");
      if (/نفاي|زبال|قمام/.test(t)) out.push("کچرا");
      if (/مسح|وسخ|أوساخ|كنس|نظاف/.test(t)) out.push("صفائی / پونچھا");
      if (/دور[ةه] مياه|دورات مياه|حمام|مسجد/.test(t)) out.push("مسجد / واش روم");
      if (/ممر/.test(t)) out.push("راہداری");
      if (/درج/.test(t)) out.push("سیڑھیاں");
      if (/مدخل/.test(t)) out.push("انٹرنس");
      if (/سبت/.test(t)) out.push("ہیٹر ٹوکری");
      if (/صوبر|تسريب|تهريب/.test(t)) out.push("صوبر / پانی لیکج");
      if (/حشر|بق/.test(t)) out.push("اسپرے");
      return out.length ? [...new Set(out)].join(" • ") : "صفائی چیک کریں";
    }

    function blankRoom(code, floor) {
      return {
        code,
        floor,
        cleanDone: false,
        cleanTs: 0,
        locked: false,
        cleaning: false,
        heater: false,
        basket: false,
        warnings: 0,
        warningActive: false,
        fault: null,
        note: "",
        updatedTs: 0
      };
    }

    function createDefaultData() {
      const rooms = {};
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          rooms[code] = blankRoom(code, f.code);
        }
      });
      return {
        floor: "2", // يبدأ بدور M لتجربته فوراً أو غيّره لأي دور
        room: "201",
        filter: "all", // all | issues | locked | faults
        reportMode: "basem",
        includeLog: true,
        selectedArea: "",
        areaNotes: [],     // [{ id, place, note, timeStr }]
        editsLog: [],      // [{ id, timeStr, target, action }]
        savedReports: [],  // [{ id, dateLabel, timeLabel, mode, summary, text }]
        rooms
      };
    }

    function normalizeState(raw) {
      const base = createDefaultData();
      if (!raw || !raw.rooms) return base;

      const rooms = {};
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          const old = raw.rooms[code];
          if (!old) {
            rooms[code] = blankRoom(code, f.code);
          } else if (typeof old.cleanDone === "boolean") {
            rooms[code] = { ...blankRoom(code, f.code), ...old, code, floor: f.code };
          } else {
            // ترقية تلقائية من الإصدارات السابقة (v22 / v23 / v23.1)
            const hasNote = Boolean((old.note || "").trim());
            const isCleanStatus = old.status === "clean";
            rooms[code] = {
              code,
              floor: f.code,
              cleanDone: isCleanStatus && (old.checkedTs || 0) > 0 && !old.cleanNeed && !old.fault,
              cleanTs: old.checkedTs || 0,
              locked: old.status === "locked",
              cleaning: Boolean(old.cleanNeed) || (hasNote && !old.fault && isCleanStatus),
              heater: old.status === "heater",
              basket: old.status === "basket",
              warnings: typeof old.warnings === "number" ? old.warnings : (old.status === "violation" ? 2 : 0),
              warningActive: old.status === "warning" || old.status === "violation",
              fault: old.fault || null,
              note: typeof old.note === "string" ? old.note : "",
              updatedTs: old.checkedTs || 0
            };
          }
        }
      });

      const mergedArea = Array.isArray(raw.areaNotes)
        ? raw.areaNotes
        : (Array.isArray(raw.cleaningNotes)
            ? raw.cleaningNotes.map(n => ({ id: n.id, place: n.place, note: n.note, timeStr: n.timeStr || nowTimeStr() }))
            : []);

      const fl = FLOORS.some(f => f.code === raw.floor) ? raw.floor : "6";
      const rmCode = rooms[raw.room] ? raw.room : String(parseInt(fl, 10) * 100 + 1);

      return {
        floor: fl,
        room: rmCode,
        filter: ["all", "issues", "locked", "faults"].includes(raw.filter) ? raw.filter : "all",
        reportMode: raw.reportMode === "operator" ? "operator" : "basem",
        includeLog: typeof raw.includeLog === "boolean" ? raw.includeLog : true,
        selectedArea: typeof raw.selectedArea === "string" ? raw.selectedArea : "",
        areaNotes: mergedArea,
        editsLog: Array.isArray(raw.editsLog) ? raw.editsLog.slice(0, 120) : [],
        savedReports: Array.isArray(raw.savedReports) ? raw.savedReports.slice(0, 40) : [],
        rooms
      };
    }

    function loadApp() {
      const keys = [STORE_KEY, "sakan_u3_v23_1", "sakan_u3_v23", "sakan_u3_compliance3d_v22", "sakan_u3_coord_v21"];
      for (const k of keys) {
        try {
          const s = localStorage.getItem(k);
          if (!s) continue;
          const p = JSON.parse(s);
          if (p && p.rooms) return normalizeState(p);
        } catch (e) {}
      }
      return createDefaultData();
    }

    let app = loadApp();
    let undoSnapshot = null;
    let viewingArchiveId = null;
    let warnConfirmArmed = false;
    let resetConfirmArmed = false;
    let noteLogTimer = null;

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
      setTimeout(() => { if (el) el.innerHTML = ""; }, 1700);
    }

    function copyTextSafe(txt) {
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(txt).catch(() => fallbackCopy(txt));
      } else {
        fallbackCopy(txt);
      }
    }

    function fallbackCopy(txt) {
      try {
        const ta = document.createElement("textarea");
        ta.value = txt;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      } catch (e) {}
    }

    function logEdit(target, action, mergeSameNoteKey = null) {
      const timeStr = nowTimeStr();
      if (mergeSameNoteKey && app.editsLog.length && app.editsLog[0].mergeKey === mergeSameNoteKey) {
        app.editsLog[0].action = action;
        app.editsLog[0].timeStr = timeStr;
        return;
      }
      app.editsLog.unshift({
        id: "e-" + Date.now() + "-" + Math.floor(Math.random() * 999),
        timeStr,
        target,
        action,
        mergeKey: mergeSameNoteKey || ""
      });
      if (app.editsLog.length > 120) app.editsLog.length = 120;
    }

    function setUndoPoint() {
      undoSnapshot = JSON.stringify(app);
      const ub = document.getElementById("btn-undo");
      if (ub) ub.classList.remove("hidden");
    }

    function undoLast() {
      if (!undoSnapshot) return;
      app = JSON.parse(undoSnapshot);
      undoSnapshot = null;
      document.getElementById("btn-undo").classList.add("hidden");
      saveApp();
      renderAll();
      toast("↩️ تم التراجع");
    }

    // =========================================================================
    // منطق التصنيف والحساب (مجموع الفئات يساوي 102 دائماً بلا تكرار)
    // =========================================================================
    function hasAnyIssue(rm) {
      return Boolean(rm.cleaning || rm.heater || rm.warningActive);
    }

    function isHidden5Days(rm) {
      if (!rm.cleanDone || !rm.cleanTs) return false;
      const fiveDaysMs = 5 * 24 * 60 * 60 * 1000;
      const recent = (Date.now() - rm.cleanTs) < fiveDaysMs;
      return recent && !hasAnyIssue(rm) && !rm.fault && !rm.locked;
    }

    function classifyRoom(rm) {
      if (rm.fault) return "fault";
      if (hasAnyIssue(rm)) return "nonComplied";
      if (rm.locked) return "locked";
      if (rm.cleanDone || rm.basket) return "complied";
      return "unchecked";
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
      if (app.filter === "issues") return list.filter(r => hasAnyIssue(r));
      if (app.filter === "locked") return list.filter(r => r.locked);
      if (app.filter === "faults") return list.filter(r => Boolean(r.fault));
      return list.filter(r => !isHidden5Days(r));
    }

    function computeStats() {
      const all = Object.values(app.rooms);
      let complied = 0, nonComplied = 0, faultCnt = 0, lockedCnt = 0, unchecked = 0;

      const bothCleanHeater = [];
      const cleanList = [];
      const heaterList = [];
      const basketList = [];
      const firstWarnings = [];
      const repeatViolations = [];
      const faultList = [];
      const lockedList = [];
      let lateCount = 0;
      let deduction = 0;

      all.forEach(r => {
        const cat = classifyRoom(r);
        if (cat === "fault") faultCnt += 1;
        else if (cat === "nonComplied") nonComplied += 1;
        else if (cat === "locked") lockedCnt += 1;
        else if (cat === "complied") complied += 1;
        else unchecked += 1;

        if (r.cleaning && r.heater) bothCleanHeater.push(r);
        if (r.cleaning) cleanList.push(r);
        if (r.heater) heaterList.push(r);
        if (r.basket && !r.heater) basketList.push(r);
        if (r.warningActive) {
          if (r.warnings >= 2) repeatViolations.push(r);
          else firstWarnings.push(r);
        }
        if (r.fault) {
          faultList.push(r);
          const hrs = (Date.now() - r.fault.createdTs) / 3600000;
          if (hrs > 48) {
            lateCount += 1;
            deduction += Math.ceil((hrs - 48) / 24) * 100;
          }
        }
        if (r.locked) lockedList.push(r);
      });

      deduction = Math.min(3000, deduction);
      const decided = complied + nonComplied;
      const compPctDecided = decided > 0 ? Math.round((complied / decided) * 100) : 0;
      const nonCompPctDecided = decided > 0 ? (100 - compPctDecided) : 0;
      const compPctAll = Math.round((complied / TOTAL_ROOMS) * 1000) / 10;
      const nonCompPctAll = Math.round((nonComplied / TOTAL_ROOMS) * 1000) / 10;
      const faultPctAll = Math.round((faultCnt / TOTAL_ROOMS) * 1000) / 10;
      const lockedPctAll = Math.round((lockedCnt / TOTAL_ROOMS) * 1000) / 10;

      // رصد بؤر الأعطال الوقائية (تكرار نفس العطل في غرفتين أو أكثر بنفس الدور)
      const hotMap = {};
      faultList.forEach(r => {
        const k = `${r.floor}|${r.fault.type}`;
        hotMap[k] = (hotMap[k] || []).concat(r.code);
      });
      const hotspots = [];
      for (const [k, codes] of Object.entries(hotMap)) {
        if (codes.length >= 2) {
          const [fc, fType] = k.split("|");
          const fl = FLOORS.find(x => x.code === fc);
          hotspots.push({ floorName: fl.name, label: FAULT_META[fType].label, codes });
        }
      }

      const sortByCode = arr => arr.sort((a, b) => Number(a.code) - Number(b.code));
      sortByCode(bothCleanHeater);
      sortByCode(cleanList);
      sortByCode(heaterList);
      sortByCode(basketList);
      sortByCode(firstWarnings);
      sortByCode(repeatViolations);
      sortByCode(faultList);
      sortByCode(lockedList);

      return {
        complied, nonComplied, faultCnt, lockedCnt, unchecked, decided,
        compPctDecided, nonCompPctDecided,
        compPctAll, nonCompPctAll, faultPctAll, lockedPctAll,
        bothCleanHeater, cleanList, heaterList, basketList,
        firstWarnings, repeatViolations, faultList, lockedList,
        lateCount, deduction, hotspots,
        totalCleanObs: cleanList.length + app.areaNotes.length
      };
    }

    // =========================================================================
    // الإجراءات الميدانية البسيطة
    // =========================================================================
    function selectFloor(fc) {
      app.floor = fc;
      const filtered = getFilteredFloorRooms(fc);
      const fallback = getFloorRooms(fc);
      app.room = (filtered[0] || fallback[0]).code;
      saveApp();
      renderAll();
    }

    function setFilter(f) {
      app.filter = f;
      const filtered = getFilteredFloorRooms(app.floor);
      if (filtered.length && !filtered.some(r => r.code === app.room)) {
        app.room = filtered[0].code;
      }
      saveApp();
      renderInspector();
    }

    function selectRoom(code) {
      app.room = code;
      saveApp();
      renderInspector();
    }

    function moveNextRoom(fromCode) {
      const list = getFilteredFloorRooms(app.floor).filter(r => r.code !== fromCode);
      if (!list.length) {
        const order = ["6", "5", "4", "3", "2", "1"];
        const start = order.indexOf(app.floor);
        for (let step = 1; step < order.length; step++) {
          const fc = order[(start + step) % order.length];
          const nxt = getFilteredFloorRooms(fc);
          if (nxt.length) {
            app.floor = fc;
            app.room = nxt[0].code;
            toast(`انتقلت إلى ${FLOORS.find(x => x.code === fc).name}`);
            return;
          }
        }
        toast("🎉 اكتمل الفحص في هذا العرض!");
        return;
      }
      const curNum = parseInt(fromCode, 10);
      const ahead = list.filter(r => parseInt(r.code, 10) > curNum);
      if (ahead.length) app.room = ahead[0].code;
      else app.room = list[0].code;
    }

    function roomAct(action) {
      const rm = app.rooms[app.room];
      if (!rm) return;
      setUndoPoint();
      rm.updatedTs = Date.now();
      const code = rm.code;

      if (action === "cleaning") {
        rm.cleaning = !rm.cleaning;
        if (rm.cleaning) {
          rm.cleanDone = false;
          rm.locked = false;
          logEdit(`غرفة ${code}`, "تسجيل ملاحظة نظافة");
          toast(`🧹 نظافة (${code})`);
        } else {
          logEdit(`غرفة ${code}`, "إزالة ملاحظة نظافة");
          toast(`✅ أُغلقت النظافة (${code})`);
        }
      } else if (action === "heater") {
        if (!rm.heater) {
          rm.heater = true;
          rm.basket = false;
          rm.cleanDone = false;
          rm.locked = false;
          logEdit(`غرفة ${code}`, "رصد سخان غير مسلّم");
          toast(`🍳 سخان (${code})`);
        } else {
          rm.heater = false;
          rm.basket = true;
          logEdit(`غرفة ${code}`, "تسليم السخان بالسبت");
          toast(`📥 سُلّم سخان ${code} بالسبت`);
        }
      } else if (action === "both") {
        const turnOn = !(rm.cleaning && rm.heater);
        rm.cleaning = turnOn;
        rm.heater = turnOn;
        if (turnOn) {
          rm.basket = false;
          rm.cleanDone = false;
          rm.locked = false;
          logEdit(`غرفة ${code}`, "تسجيل نظافة + سخان معاً");
          toast(`🧹+🍳 نظافة وسخان (${code})`);
        } else {
          logEdit(`غرفة ${code}`, "إزالة نظافة + سخان");
          toast(`✅ أُزيلت نظافة وسخان (${code})`);
        }
      } else if (action === "warn") {
        if (rm.fault) {
          toast("🛡️ درع العدالة: الغرفة عليها عطل صيانة مفتوح");
          return;
        }
        rm.cleanDone = false;
        rm.locked = false;
        rm.warningActive = true;
        if (rm.warnings >= 1) {
          rm.warnings += 1;
          logEdit(`غرفة ${code}`, `قيد مخالفة تكرار (×${rm.warnings})`);
          toast(`🚨 مخالفة تكرار (${code} ×${rm.warnings})`);
        } else {
          rm.warnings = 1;
          logEdit(`غرفة ${code}`, "تسجيل إنذار أول");
          toast(`⚠️ إنذار أول (${code})`);
        }
      } else if (action.startsWith("fault:")) {
        const fType = action.split(":")[1];
        if (rm.fault && rm.fault.type === fType) {
          rm.fault = null;
          logEdit(`غرفة ${code}`, `إغلاق عطل ${FAULT_META[fType].label}`);
          toast(`✅ أُغلق ${FAULT_META[fType].label} (${code})`);
        } else {
          rm.fault = { type: fType, createdTs: Date.now() };
          rm.cleanDone = false;
          rm.locked = false;
          logEdit(`غرفة ${code}`, `فتح بلاغ ${FAULT_META[fType].label}`);
          toast(`${FAULT_META[fType].emoji} ${FAULT_META[fType].label} (${code})`);
        }
      } else if (action === "locked") {
        rm.locked = true;
        rm.cleanDone = false;
        logEdit(`غرفة ${code}`, "توثيق غرفة مقفلة");
        toast(`🔒 مقفلة (${code})`);
        moveNextRoom(code);
      } else if (action === "done") {
        rm.cleanDone = true;
        rm.cleanTs = Date.now();
        rm.locked = false;
        rm.cleaning = false;
        rm.heater = false;
        rm.warningActive = false;
        rm.fault = null;
        rm.note = "";
        logEdit(`غرفة ${code}`, "اعتماد تمام (نظيفة ومنضبطة)");
        toast(rm.warnings > 0 ? `🌟 تمام ${code} (إنذار سابق: ${rm.warnings})` : `🌟 تمام ${code}`);
        moveNextRoom(code);
      } else if (action === "next") {
        moveNextRoom(code);
      }

      saveApp();
      renderAll();
    }

    function applyQuickChip(idx) {
      const chip = QUICK_CHIPS[idx];
      const rm = app.rooms[app.room];
      if (!chip || !rm) return;
      setUndoPoint();

      const cur = (rm.note || "").trim();
      if (!cur) rm.note = chip.label;
      else if (!cur.includes(chip.label)) rm.note = `${cur}، ${chip.label}`.slice(0, 90);

      if (chip.kind === "clean") {
        rm.cleaning = true;
        rm.cleanDone = false;
        rm.locked = false;
        logEdit(`غرفة ${rm.code}`, `ملاحظة نظافة: ${chip.label}`);
        toast(`🧹 ${chip.label} (${rm.code})`);
      } else if (chip.kind === "fault") {
        rm.fault = { type: chip.fault, createdTs: Date.now() };
        rm.cleanDone = false;
        rm.locked = false;
        logEdit(`غرفة ${rm.code}`, `بلاغ ${FAULT_META[chip.fault].label}: ${chip.label}`);
        toast(`${FAULT_META[chip.fault].emoji} ${chip.label} (${rm.code})`);
      }

      rm.updatedTs = Date.now();
      saveApp();
      renderAll();
    }

    function saveRoomNote(val) {
      const rm = app.rooms[app.room];
      if (!rm) return;
      rm.note = val;
      rm.updatedTs = Date.now();
      if (val.trim() && !rm.fault && !rm.heater) {
        rm.cleaning = true;
        rm.cleanDone = false;
      }
      if (noteLogTimer) clearTimeout(noteLogTimer);
      noteLogTimer = setTimeout(() => {
        if (val.trim()) {
          logEdit(`غرفة ${rm.code}`, `ملاحظة: ${val.trim()}`, `note:${rm.code}`);
        }
        saveApp();
        renderReport();
        renderStatsBarOnly();
      }, 280);
      saveApp();
    }

    function clearRoomNote() {
      const rm = app.rooms[app.room];
      if (!rm) return;
      setUndoPoint();
      rm.note = "";
      rm.cleaning = false;
      logEdit(`غرفة ${rm.code}`, "مسح ملاحظة الغرفة");
      const inp = document.getElementById("room-note-input");
      if (inp) inp.value = "";
      saveApp();
      renderAll();
    }

    function clearRoomWarning(code) {
      const rm = app.rooms[code];
      if (!rm) return;
      setUndoPoint();
      rm.warnings = 0;
      rm.warningActive = false;
      logEdit(`غرفة ${code}`, "تصفير سجل الإنذار");
      saveApp();
      renderAll();
      toast(`🧹 تم مسح إنذار ${code}`);
    }

    // =========================================================================
    // ملاحظات النظافة العامة (خارج الغرف)
    // =========================================================================
    function pickArea(place) {
      app.selectedArea = app.selectedArea === place ? "" : place;
      saveApp();
      renderAreaClean();
    }

    function addAreaNote() {
      const inp = document.getElementById("area-note-input");
      const txt = (inp ? inp.value : "").trim();
      const fl = FLOORS.find(x => x.code === app.floor);
      const place = app.selectedArea || `ممر ${fl.short}`;
      if (!txt && !app.selectedArea) {
        toast("اختر موقعاً أو اكتب ملاحظة");
        return;
      }
      setUndoPoint();
      const finalNote = txt || "يحتاج تنظيف";
      app.areaNotes.unshift({
        id: "a-" + Date.now() + "-" + Math.floor(Math.random() * 999),
        place,
        note: finalNote,
        timeStr: nowTimeStr()
      });
      logEdit(place, `نظافة عامة: ${finalNote}`);
      if (inp) inp.value = "";
      app.selectedArea = "";
      saveApp();
      renderAll();
      toast(`🧹 سُجّلت في التقرير: ${place}`);
    }

    function removeAreaNote(id) {
      const found = app.areaNotes.find(x => x.id === id);
      setUndoPoint();
      app.areaNotes = app.areaNotes.filter(x => x.id !== id);
      if (found) logEdit(found.place, "إغلاق ملاحظة نظافة عامة");
      saveApp();
      renderAll();
    }

    // =========================================================================
    // بناء التقرير الحي والأرشيف المحفوظ للرجوع له
    // =========================================================================
    function fmtRoomLine(r, extra = "") {
      const notePart = (r.note || "").trim() ? ` — ${r.note.trim()}` : "";
      return `   - غرفة *${r.code}*${extra}${notePart}`;
    }

    function buildReportText(mode) {
      const st = computeStats();
      const dateStr = nowDateLabel();
      const timeStr = nowTimeStr();

      if (mode === "operator") {
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          `🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3* (${dateStr})`,
          "المشرف: *فارس العصيمي*",
          "────────────────────"
        ];
        if (!st.faultList.length && !st.cleanList.length && !st.heaterList.length && !app.areaNotes.length) {
          lines.push("✅ لا توجد مهام نظافة أو سخانات أو صيانة مفتوحة حالياً.");
        } else {
          if (st.bothCleanHeater.length) {
            lines.push("🧹🔥 *نظافة + سخان معاً (صفائی + ہیٹر):*");
            st.bothCleanHeater.forEach(r => {
              const fl = FLOORS.find(x => x.code === r.floor);
              const n = (r.note || "").trim();
              lines.push(`• غرفة *${r.code}* (${fl.urdu})${n ? ` : ${n} (${cleanHintUrdu(n)})` : ""} — ✅ نعم | ❌ لا`);
            });
            lines.push("");
          }
          const cleanOnly = st.cleanList.filter(r => !r.heater);
          if (cleanOnly.length || app.areaNotes.length) {
            lines.push("🧹 *ملاحظات النظافة (صفائی کے کام):*");
            cleanOnly.forEach(r => {
              const fl = FLOORS.find(x => x.code === r.floor);
              const n = (r.note || "").trim() || "تحتاج تنظيف";
              lines.push(`• غرفة *${r.code}* (${fl.urdu}) : *${n}* (${cleanHintUrdu(n)}) — ✅ نعم | ❌ لا`);
            });
            app.areaNotes.forEach(a => {
              lines.push(`• موقع *${a.place}* : *${a.note}* (${cleanHintUrdu(a.place + " " + a.note)}) — ✅ نعم | ❌ لا`);
            });
            lines.push("");
          }
          const heaterOnly = st.heaterList.filter(r => !r.cleaning);
          if (heaterOnly.length) {
            lines.push("🍳 *السخانات (ہیٹر):*");
            heaterOnly.forEach(r => {
              const fl = FLOORS.find(x => x.code === r.floor);
              const n = (r.note || "").trim();
              lines.push(`• غرفة *${r.code}* (${fl.urdu})${n ? ` : ${n}` : ""} — متابعة تسليم بالسبت — ✅ نعم | ❌ لا`);
            });
            lines.push("");
          }
          if (st.faultList.length) {
            lines.push("🛠️ *أعطال الصيانة (مرمت کے کام):*");
            st.faultList.forEach(r => {
              const fl = FLOORS.find(x => x.code === r.floor);
              const fm = FAULT_META[r.fault.type] || FAULT_META.ac;
              const hrs = Math.max(1, Math.round((Date.now() - r.fault.createdTs) / 3600000));
              const lateTag = hrs > 48 ? " 🚨 [تجاوز 48س]" : "";
              const n = (r.note || "").trim();
              lines.push(`• ${fm.emoji} غرفة *${r.code}* (${fl.urdu}) [${fm.prefix}-${r.code}] : *${fm.label}* (${fm.urdu})${n ? ` — ${n}` : ""}${lateTag} — ✅ نعم | ❌ لا`);
            });
          }
          if (st.hotspots.length) {
            lines.push("────────────────────");
            st.hotspots.forEach(h => {
              lines.push(`🔮 *فحص وقائي:* تكرار (${h.label}) في ${h.floorName}: ${h.codes.join("، ")}`);
            });
          }
        }
        return lines.join("\n");
      }

      // تقرير الإدارة (أ. باسم السلمي)
      const lines = [
        "سعادة *أستاذ باسم السلمي* المحترم",
        "السلام عليكم ورحمة الله وبركاته 🌹",
        `📊 *تقرير جولة سكن جامعة 3 — ${dateStr} (${timeStr})*`,
        "────────────────────",
        `• *الإجمالي:* ${TOTAL_ROOMS} غرفة (د4:19 • د3:19 • د2:19 • د1:19 • M:19 • M2:7)`,
        `• *نسب الامتثال (من المفحوص المؤكّد ${st.decided}):*`,
        `   - ✅ الممتثلون: *${st.decided ? st.compPctDecided + "%" : "0%"}* (${st.complied} | ${st.compPctAll}% من ${TOTAL_ROOMS})`,
        `   - ⚠️ غير الممتثلين: *${st.decided ? st.nonCompPctDecided + "%" : "0%"}* (${st.nonComplied} | ${st.nonCompPctAll}% من ${TOTAL_ROOMS})`,
        `   - 🛠️ عطل/درع: *${st.faultCnt}* | 🔒 مقفلة: *${st.lockedCnt}* | ⏳ متبقي: *${st.unchecked}*`,
        ""
      ];

      if (st.bothCleanHeater.length) {
        lines.push(`• 🧹🔥 *نظافة + سخان معاً (${st.bothCleanHeater.length}):*`);
        st.bothCleanHeater.forEach(r => lines.push(fmtRoomLine(r)));
      }

      lines.push(`• 🧹 *ملاحظات النظافة (${st.totalCleanObs}):*`);
      if (!st.cleanList.length && !app.areaNotes.length) {
        lines.push("   - لا توجد ملاحظات نظافة مفتوحة");
      } else {
        st.cleanList.forEach(r => lines.push(fmtRoomLine(r, r.heater ? " [مع سخان]" : "")));
        app.areaNotes.forEach(a => lines.push(`   - ${a.place}: ${a.note}`));
      }

      lines.push(`• 🍳 *السخانات غير المسلّمة (${st.heaterList.length}):*`);
      if (!st.heaterList.length) {
        lines.push("   - لا يوجد");
      } else {
        st.heaterList.forEach(r => lines.push(fmtRoomLine(r, r.cleaning ? " [مع ملاحظة نظافة]" : "")));
      }

      if (st.basketList.length) {
        lines.push(`• 📥 *سخانات سُلّمت بالسبت:* ${st.basketList.map(r => r.code).join("، ")}`);
      }

      lines.push(`• ⚠️ *الإنذارات والمخالفات:*`);
      lines.push(`   - إنذار أول: *${st.firstWarnings.length ? st.firstWarnings.map(r => r.code + (r.note ? ` (${r.note})` : "")).join("، ") : "لا يوجد"}*`);
      lines.push(`   - مخالفات تكرار: *${st.repeatViolations.length ? st.repeatViolations.map(r => `${r.code} (×${r.warnings}${r.note ? " - " + r.note : ""})`).join("، ") : "لا يوجد"}*`);

      lines.push(`• 🛠️ *أعطال الصيانة (SLA 48س):* *${st.faultList.length}* | تجاوز +48س: *${st.lateCount}* | الحسم المستحق: *${st.deduction} ريال*`);
      st.faultList.forEach(r => {
        const fm = FAULT_META[r.fault.type] || FAULT_META.ac;
        lines.push(`   - غرفة *${r.code}* [${fm.prefix}-${r.code}]: ${fm.label}${r.note ? ` (${r.note})` : ""}`);
      });

      if (st.lockedList.length) {
        lines.push(`• 🔒 *غرف مقفلة (${st.lockedList.length}):* ${st.lockedList.map(r => r.code).join("، ")}`);
      }

      if (st.hotspots.length) {
        st.hotspots.forEach(h => {
          lines.push(`• 🔮 *ملاحظة وقائية:* تكرار (${h.label}) في ${h.floorName} — ${h.codes.join("، ")}`);
        });
      }

      if (app.includeLog && app.editsLog.length) {
        lines.push("────────────────────");
        lines.push(`📝 *سجل التعديلات (${app.editsLog.length}):*`);
        app.editsLog.slice(0, 20).forEach(e => {
          lines.push(`   - [${e.timeStr}] ${e.target}: ${e.action}`);
        });
        if (app.editsLog.length > 20) lines.push(`   - ... و${app.editsLog.length - 20} تعديل آخر محفوظ`);
      }

      lines.push("────────────────────");
      lines.push("مقدّمه: *فارس العصيمي*");
      return lines.join("\n");
    }

    function setReportMode(mode) { app.reportMode = mode; saveApp(); renderReport(); }
    function toggleIncludeLog(val) { app.includeLog = Boolean(val); saveApp(); renderReport(); }

    function saveCurrentReport(showMsg = true) {
      const text = buildReportText(app.reportMode);
      const st = computeStats();
      if (!showMsg && app.savedReports.length && app.savedReports[0].text === text) {
        return; // تجنّب تكرار نفس النسخة حرفياً
      }
      const rec = {
        id: "rep-" + Date.now(),
        dateLabel: nowDateLabel(),
        timeLabel: nowTimeStr(),
        mode: app.reportMode,
        summary: `ممتثل ${st.decided ? st.compPctDecided + "%" : "—"} • نظافة ${st.totalCleanObs} • سخان ${st.heaterList.length} • أعطال ${st.faultList.length}`,
        text
      };
      app.savedReports.unshift(rec);
      if (app.savedReports.length > 40) app.savedReports.length = 40;
      viewingArchiveId = rec.id;
      saveApp();
      renderArchive();
      if (showMsg) toast("💾 حُفظ التقرير في السجل للرجوع له");
    }

    function autoSaveBeforeShare() {
      saveCurrentReport(false);
    }

    function copyLiveReport() {
      const text = buildReportText(app.reportMode);
      copyTextSafe(text);
      toast("📋 تم نسخ التقرير");
    }

    function viewArchive(id) {
      viewingArchiveId = viewingArchiveId === id ? null : id;
      renderArchive();
    }

    function copyArchive(id) {
      const rec = app.savedReports.find(x => x.id === id);
      if (!rec) return;
      copyTextSafe(rec.text);
      toast("📋 تم نسخ التقرير المحفوظ");
    }

    function deleteArchive(id) {
      app.savedReports = app.savedReports.filter(x => x.id !== id);
      if (viewingArchiveId === id) viewingArchiveId = null;
      saveApp();
      renderArchive();
      toast("🗑️ حُذف من السجل");
    }

    // =========================================================================
    // أدوات الدورة الجديدة والتصفير
    // =========================================================================
    function startNewCycle() {
      setUndoPoint();
      Object.values(app.rooms).forEach(r => {
        r.cleanDone = false;
        r.cleanTs = 0;
        r.locked = false;
      });
      logEdit("النظام", "بدء جولة جديدة (إظهار الـ 102 غرفة)");
      saveApp();
      renderAll();
      scrollToEl("top-round");
      toast("🔄 بدأت جولة جديدة للـ 102 غرفة");
    }

    function confirmClearWarnings() {
      const btn = document.getElementById("btn-clear-warn");
      if (!warnConfirmArmed) {
        warnConfirmArmed = true;
        btn.textContent = "⚠️ اضغط مرة ثانية للتأكيد (تصفير الإنذارات)";
        setTimeout(() => {
          warnConfirmArmed = false;
          if (btn) btn.textContent = "🧹 تصفير الإنذارات والمخالفات";
        }, 4000);
        return;
      }
      warnConfirmArmed = false;
      setUndoPoint();
      Object.values(app.rooms).forEach(r => {
        r.warnings = 0;
        r.warningActive = false;
      });
      logEdit("النظام", "تصفير جميع الإنذارات والمخالفات");
      saveApp();
      renderAll();
      btn.textContent = "🧹 تصفير الإنذارات والمخالفات";
      toast("🧹 تم تصفير الإنذارات");
    }

    function confirmResetRound() {
      const btn = document.getElementById("btn-reset-all");
      if (!resetConfirmArmed) {
        resetConfirmArmed = true;
        btn.textContent = "⚠️ اضغط مرة ثانية لمسح ملاحظات الجولة الحالية";
        setTimeout(() => {
          resetConfirmArmed = false;
          if (btn) btn.textContent = "🧼 مسح ملاحظات الجولة الحالية (يبقى أرشيف التقارير محفوظاً)";
        }, 4000);
        return;
      }
      resetConfirmArmed = false;
      setUndoPoint();
      saveCurrentReport(false); // يحفظ نسخة احتياطية تلقائية قبل المسح
      const savedCopy = app.savedReports.slice();
      const fresh = createDefaultData();
      fresh.savedReports = savedCopy;
      fresh.floor = app.floor;
      fresh.room = String(parseInt(app.floor, 10) * 100 + 1);
      app = fresh;
      saveApp();
      renderAll();
      btn.textContent = "🧼 مسح ملاحظات الجولة الحالية (يبقى أرشيف التقارير محفوظاً)";
      toast("🧼 صُفّرت الجولة (وحُفظ آخر تقرير في السجل)");
    }

    // =========================================================================
    // دوال العرض
    // =========================================================================
    function renderStatsBarOnly() {
      const st = computeStats();
      document.getElementById("stats-bar").innerHTML = `
        <div class="flex items-center justify-between text-[11px] font-black">
          <span class="text-emerald-300">✅ ممتثل ${st.decided ? st.compPctDecided + "%" : "0%"} (${st.complied})</span>
          <span class="text-rose-300">⚠️ غير ممتثل ${st.decided ? st.nonCompPctDecided + "%" : "0%"} (${st.nonComplied})</span>
          <span class="text-teal-300">🧹 ${st.totalCleanObs}</span>
          <span class="text-amber-300">🍳 ${st.heaterList.length}</span>
        </div>
        <div class="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden flex">
          <div class="bg-emerald-400 h-full" style="width:${st.compPctAll}%"></div>
          <div class="bg-rose-500 h-full" style="width:${st.nonCompPctAll}%"></div>
          <div class="bg-sky-400 h-full" style="width:${st.faultPctAll}%"></div>
          <div class="bg-slate-400 h-full" style="width:${st.lockedPctAll}%"></div>
        </div>
      `;
    }

    function renderInspector() {
      document.getElementById("total-rooms-badge").textContent = `${TOTAL_ROOMS} غرفة`;

      document.getElementById("floor-bar").innerHTML = FLOORS.map(f => {
        const active = app.floor === f.code;
        return `<button onclick="selectFloor('${f.code}')"
                        class="py-2 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500 text-slate-950" : "border-white/10 bg-[#070b14] text-slate-300"}">
                  <div>${f.short}</div>
                  <div class="text-[9px] opacity-80">${f.count}</div>
                </button>`;
      }).join("");

      renderStatsBarOnly();

      const floorRooms = getFloorRooms(app.floor);
      const cntAll = floorRooms.filter(r => !isHidden5Days(r)).length;
      const cntIssues = floorRooms.filter(r => hasAnyIssue(r)).length;
      const cntLocked = floorRooms.filter(r => r.locked).length;
      const cntFaults = floorRooms.filter(r => Boolean(r.fault)).length;

      document.getElementById("filter-bar").innerHTML = [
        { id: "all", lbl: `الكل (${cntAll})`, on: "bg-sky-500 text-slate-950 border-sky-300" },
        { id: "issues", lbl: `نظافة/سخان (${cntIssues})`, on: "bg-amber-400 text-slate-950 border-amber-200" },
        { id: "locked", lbl: `مقفلة (${cntLocked})`, on: "bg-slate-500 text-white border-slate-300" },
        { id: "faults", lbl: `أعطال (${cntFaults})`, on: "bg-indigo-500 text-white border-indigo-300" }
      ].map(b => `<button onclick="setFilter('${b.id}')" class="py-1.5 rounded-xl text-[10px] font-black border ${app.filter === b.id ? b.on : "bg-[#070b14] text-slate-400 border-white/10"}">${b.lbl}</button>`).join("");

      const visible = getFilteredFloorRooms(app.floor);
      document.getElementById("room-chips-row").innerHTML = visible.length
        ? visible.map(r => {
            const sel = r.code === app.room;
            let cls = "bg-[#161f30] text-slate-200 border-white/10";
            let pfx = "";
            if (r.cleaning && r.heater) { cls = "bg-orange-500/30 text-orange-100 border-orange-400"; pfx = "🧹🍳"; }
            else if (r.warningActive && r.warnings >= 2) { cls = "bg-rose-500/30 text-rose-100 border-rose-400"; pfx = "🚨"; }
            else if (r.heater) { cls = "bg-amber-500/25 text-amber-100 border-amber-400"; pfx = "🍳"; }
            else if (r.cleaning) { cls = "bg-teal-500/25 text-teal-100 border-teal-400"; pfx = "🧹"; }
            else if (r.warningActive) { cls = "bg-orange-500/25 text-orange-100 border-orange-400"; pfx = "⚠️"; }
            else if (r.fault) { cls = "bg-sky-500/25 text-sky-100 border-sky-400"; pfx = "🛠️"; }
            else if (r.locked) { cls = "bg-slate-700/70 text-slate-200 border-slate-500"; pfx = "🔒"; }
            const ring = sel ? "ring-2 ring-emerald-400 scale-105 text-white" : "";
            return `<button onclick="selectRoom('${r.code}')" class="${cls} ${ring} border rounded-xl px-3 py-1.5 text-xs font-black shrink-0">${pfx}${r.code}</button>`;
          }).join("")
        : `<span class="text-xs font-black text-emerald-300 py-1 px-1">✅ لا توجد غرف متبقية بهذا الفلتر</span>`;

      const rm = app.rooms[app.room];
      const fl = FLOORS.find(x => x.code === rm.floor);
      const badges = [];
      if (rm.cleaning && rm.heater) badges.push(`<span class="bg-orange-500/25 border border-orange-400 text-orange-100 px-2.5 py-0.5 rounded-full text-[11px] font-black">🧹+🍳 نظافة وسخان</span>`);
      else {
        if (rm.cleaning) badges.push(`<span class="bg-teal-500/25 border border-teal-400 text-teal-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">🧹 ملاحظة نظافة</span>`);
        if (rm.heater) badges.push(`<span class="bg-amber-500/25 border border-amber-400 text-amber-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">🍳 سخان</span>`);
      }
      if (rm.basket && !rm.heater) badges.push(`<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">📥 سُلّم بالسبت</span>`);
      if (rm.fault) {
        const fm = FAULT_META[rm.fault.type] || FAULT_META.ac;
        badges.push(`<span class="bg-sky-500/25 border border-sky-400 text-sky-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">${fm.emoji} ${fm.label} (🛡️ درع)</span>`);
      }
      if (rm.warningActive) {
        badges.push(rm.warnings >= 2
          ? `<span class="bg-rose-500/25 border border-rose-400 text-rose-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">🚨 مخالفة تكرار (×${rm.warnings})</span>`
          : `<span class="bg-orange-500/25 border border-orange-400 text-orange-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">⚠️ إنذار أول</span>`);
      } else if (rm.warnings >= 1) {
        badges.push(`<span class="bg-orange-500/15 border border-orange-400/50 text-orange-200 px-2.5 py-0.5 rounded-full text-[10px] font-black">إنذار سابق (${rm.warnings})</span>`);
      }
      if (rm.locked) badges.push(`<span class="bg-slate-700 border border-slate-500 text-slate-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">🔒 مقفلة</span>`);
      if (!badges.length) {
        badges.push(rm.cleanDone
          ? `<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2.5 py-0.5 rounded-full text-[11px] font-black">✅ تمام (مخفية 5 أيام)</span>`
          : `<span class="bg-slate-800 border border-white/10 text-slate-300 px-2.5 py-0.5 rounded-full text-[11px] font-black">جاهزة للفحص</span>`);
      }

      document.getElementById("room-stage").innerHTML = `
        <div class="bg-[#070b14] border border-white/10 rounded-2xl py-2.5 px-3 text-center space-y-1">
          <div class="text-[11px] font-bold text-slate-400">${fl.name} (${fl.count} غرفة)</div>
          <div class="text-5xl font-black text-white leading-none py-0.5">${rm.code}</div>
          <div class="flex flex-wrap justify-center gap-1 pt-0.5">${badges.join("")}</div>
          ${rm.warnings > 0 ? `<button onclick="clearRoomWarning('${rm.code}')" class="text-[10px] text-slate-400 underline font-bold">مسح الإنذار (${rm.warnings})</button>` : ""}
        </div>
      `;

      document.getElementById("quick-note-chips").innerHTML = QUICK_CHIPS.map((ch, idx) => {
        const active = (rm.note || "").includes(ch.label);
        const cls = ch.kind === "fault"
          ? (active ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] text-sky-200 border-sky-500/30")
          : (active ? "bg-teal-500 text-slate-950 border-teal-300" : "bg-[#070b14] text-teal-200 border-teal-500/30");
        return `<button onclick="applyQuickChip(${idx})" class="shrink-0 px-2.5 py-1.5 rounded-xl text-[11px] font-black border ${cls}">${ch.label}</button>`;
      }).join("");

      const noteEl = document.getElementById("room-note-input");
      if (noteEl && document.activeElement !== noteEl) noteEl.value = rm.note || "";

      const isRepeat = rm.warnings >= 1;
      document.getElementById("thumb-controls").innerHTML = `
        <!-- الصف 1: نظافة وسخان (أكبر وأوضح أزرار) -->
        <div class="grid grid-cols-3 gap-1.5">
          <button onclick="roomAct('cleaning')"
                  class="py-3 rounded-2xl font-black text-xs border ${rm.cleaning ? "bg-teal-500 text-slate-950 border-teal-200" : "bg-[#070b14] border-teal-500/40 text-teal-200"}">
            🧹 نظافة
          </button>
          <button onclick="roomAct('heater')"
                  class="py-3 rounded-2xl font-black text-xs border ${rm.heater ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#070b14] border-amber-500/40 text-amber-200"}">
            🍳 سخان
          </button>
          <button onclick="roomAct('both')"
                  class="py-3 rounded-2xl font-black text-xs border ${(rm.cleaning && rm.heater) ? "bg-orange-500 text-slate-950 border-orange-200" : "bg-[#070b14] border-orange-500/40 text-orange-200"}">
            🧹+🍳 معاً
          </button>
        </div>

        <!-- الصف 2: أعطال الصيانة + إنذار / تكرار -->
        <div class="grid grid-cols-4 gap-1">
          <button onclick="roomAct('fault:ac')"
                  class="py-2.5 rounded-xl font-black text-[11px] border ${rm.fault?.type === "ac" ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">
            ❄️ مكيف
          </button>
          <button onclick="roomAct('fault:pl')"
                  class="py-2.5 rounded-xl font-black text-[11px] border ${rm.fault?.type === "pl" ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">
            💧 سباكة
          </button>
          <button onclick="roomAct('fault:el')"
                  class="py-2.5 rounded-xl font-black text-[11px] border ${rm.fault?.type === "el" ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">
            ⚡ كهرباء
          </button>
          <button onclick="roomAct('warn')"
                  class="py-2.5 rounded-xl font-black text-[11px] border ${isRepeat ? "bg-rose-500/25 border-rose-400 text-rose-200" : "bg-orange-500/20 border-orange-400 text-orange-200"}">
            ${isRepeat ? "🚨 تكرار" : "⚠️ إنذار"}
          </button>
        </div>

        <!-- الصف 3: إنهاء الغرفة والانتقال السريع -->
        <div class="grid grid-cols-12 gap-1.5">
          <button onclick="roomAct('locked')"
                  class="col-span-4 py-3.5 rounded-2xl bg-slate-800 border border-slate-500 text-white font-black text-xs">
            🔒 مقفلة
          </button>
          <button onclick="roomAct('done')"
                  class="col-span-5 py-3.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm shadow-lg">
            🌟 تمام ➔
          </button>
          <button onclick="roomAct('next')"
                  class="col-span-3 py-3.5 rounded-2xl bg-[#070b14] border border-sky-400/50 text-sky-200 font-black text-xs">
            التالي ⬅️
          </button>
        </div>
      `;
    }

    function renderAreaClean() {
      const fl = FLOORS.find(x => x.code === app.floor);
      const presets = [`ممر ${fl.short}`, `درج ${fl.short}`, "دورات مياه المسجد", "المدخل", "سبت المُسلّم"];

      document.getElementById("area-clean-section").innerHTML = `
        <div class="flex items-center justify-between">
          <span class="text-xs font-black text-teal-300">🧹 نظافة عامة (خارج الغرف)</span>
          <span class="text-[10px] font-bold text-slate-400">${app.areaNotes.length} مسجّلة</span>
        </div>

        <div class="flex gap-1 overflow-x-auto no-scrollbar">
          ${presets.map(p => `<button onclick="pickArea('${p}')" class="shrink-0 px-2.5 py-1.5 rounded-xl text-[11px] font-black border ${app.selectedArea === p ? "bg-teal-500 text-slate-950 border-teal-200" : "bg-[#070b14] text-slate-300 border-white/10"}">${p}</button>`).join("")}
        </div>

        <div class="flex gap-1.5">
          <input id="area-note-input" type="text" maxlength="90"
                 placeholder="${app.selectedArea ? `ملاحظة لـ (${app.selectedArea})...` : "اختر موقعاً أو اكتب ملاحظة..."}"
                 class="flex-1 bg-[#070b14] border border-white/15 focus:border-teal-400 outline-none rounded-xl px-3 py-2 text-xs font-bold text-white placeholder-slate-500" />
          <button onclick="addAreaNote()" class="px-3.5 py-2 rounded-xl bg-teal-500 text-slate-950 font-black text-xs shrink-0">
            ➕ سجّل
          </button>
        </div>

        ${app.areaNotes.length ? `
          <div class="space-y-1">
            ${app.areaNotes.map(a => `
              <div class="bg-[#070b14] border border-teal-500/30 rounded-xl px-2.5 py-1.5 flex items-center justify-between gap-2 text-[11px]">
                <span class="text-slate-100"><b class="text-teal-300">${esc(a.place)}:</b> ${esc(a.note)}</span>
                <button onclick="removeAreaNote('${esc(a.id)}')" class="text-slate-400 font-black px-1 shrink-0">✕</button>
              </div>
            `).join("")}
          </div>
        ` : ""}
      `;
    }

    function renderReport() {
      const bBm = document.getElementById("rep-btn-bm");
      const bOp = document.getElementById("rep-btn-op");
      if (app.reportMode === "operator") {
        bOp.className = "py-2.5 rounded-xl bg-purple-600 text-white font-black text-xs";
        bBm.className = "py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs";
      } else {
        bBm.className = "py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs";
        bOp.className = "py-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 font-black text-xs";
      }

      const chk = document.getElementById("chk-include-log");
      if (chk) chk.checked = app.includeLog;

      const text = buildReportText(app.reportMode);
      document.getElementById("wa-text-box").textContent = text;
      document.getElementById("btn-direct-wa").href = `https://wa.me/?text=${encodeURIComponent(text)}`;
      document.getElementById("report-live-pill").textContent = `${app.editsLog.length} تعديل مسجّل`;
    }

    function renderArchive() {
      const el = document.getElementById("archive-section");
      const list = app.savedReports;
      el.innerHTML = `
        <div class="flex items-center justify-between">
          <span class="text-xs font-black text-sky-300">🗂️ التقارير المحفوظة للرجوع لها</span>
          <span class="text-[10px] font-bold text-slate-400">${list.length} تقرير</span>
        </div>
        ${list.length ? `
          <div class="space-y-1.5">
            ${list.map(r => {
              const isOpen = viewingArchiveId === r.id;
              return `
                <div class="bg-[#070b14] border ${isOpen ? "border-sky-400/60" : "border-white/10"} rounded-xl p-2 space-y-1.5">
                  <div class="flex items-center justify-between gap-2 text-[11px]">
                    <div class="min-w-0">
                      <div class="font-black text-white">${r.mode === "operator" ? "👷 المشغّل" : "🏛️ أ. باسم"} • ${esc(r.dateLabel)} (${esc(r.timeLabel)})</div>
                      <div class="text-[10px] text-slate-400 truncate">${esc(r.summary)}</div>
                    </div>
                    <div class="flex gap-1 shrink-0">
                      <button onclick="viewArchive('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-sky-200 font-black text-[10px]">${isOpen ? "إخفاء" : "عرض"}</button>
                      <button onclick="copyArchive('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-emerald-200 font-black text-[10px]">نسخ</button>
                      <button onclick="deleteArchive('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-rose-300 font-black text-[10px]">✕</button>
                    </div>
                  </div>
                  ${isOpen ? `
                    <pre class="bg-[#050811] border border-white/10 rounded-lg p-2.5 text-[11px] text-slate-200 whitespace-pre-wrap font-sans leading-relaxed max-h-56 overflow-y-auto">${esc(r.text)}</pre>
                    <a href="https://wa.me/?text=${encodeURIComponent(r.text)}" target="_blank"
                       class="block w-full py-2 rounded-lg bg-[#25D366] text-slate-950 font-black text-xs text-center no-underline">
                      📲 إعادة إرسال هذا التقرير
                    </a>
                  ` : ""}
                </div>
              `;
            }).join("")}
          </div>
        ` : `<div class="text-[11px] text-slate-500 text-center py-2">لا توجد تقارير محفوظة بعد — يُحفظ التقرير تلقائياً عند الإرسال أو الضغط على «💾 حفظ للرجوع له».</div>`}
      `;
    }

    function renderAll() {
      renderInspector();
      renderAreaClean();
      renderReport();
      renderArchive();
    }

    // =========================================================================
    // وضع الساكن (?room=XXX) — مبسّط جداً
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
      if (kind === "basket") {
        rm.heater = false; rm.basket = true;
        logEdit(`غرفة ${code}`, "الساكن وثّق تسليم السخان بالسبت");
        toast("✅ تم توثيق التسليم بالسبت، شكراً لك!");
      } else if (kind === "verify") {
        rm.fault = null;
        logEdit(`غرفة ${code}`, "الساكن أكّد اكتمال الإصلاح");
        toast("✅ تم تأكيد الإصلاح!");
      } else {
        rm.fault = { type: kind, createdTs: Date.now() };
        logEdit(`غرفة ${code}`, `بلاغ ساكن: ${FAULT_META[kind].label}`);
        toast("✅ تم تسجيل بلاغ الصيانة!");
      }
      saveApp();
      renderResidentMode(code);
    }

    if (INIT_ROOM && app.rooms[INIT_ROOM]) {
      if (INIT_ACTION === "basket") { app.rooms[INIT_ROOM].heater = false; app.rooms[INIT_ROOM].basket = true; saveApp(); }
      else if (INIT_ACTION === "verify") { app.rooms[INIT_ROOM].fault = null; saveApp(); }
      renderResidentMode(INIT_ROOM);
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
    HTML_APP.replace("__ROOM__", ROOM)
    .replace("__ACTION__", ACTION)
)

if hasattr(st, "iframe"):
    st.iframe(PAGE, height=1080)
else:
    components.html(PAGE, height=1080, scrolling=True)
