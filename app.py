import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# سكن جامعة 3 — النسخة الميدانية بالتنقل الذكي ونظام الإنذار والتكرار (v18.3)
# إنذار أول ثم قيد مخالفة عند التكرار • تنقل ذكي • بيد واحدة • تقارير واتساب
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
    page_title="سكن جامعة 3 | الجولة الذكية",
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
    min-height: 92vh !important;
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
  <title>سكن جامعة 3 | الجولة الذكية</title>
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
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
  </style>
</head>
<body class="max-w-[480px] mx-auto px-2.5 pt-2 pb-16">

  <!-- ===================================================================== -->
  <!-- شاشة الفحص الميداني بالتنقل الذكي بعد التسجيل                         -->
  <!-- ===================================================================== -->
  <div id="inspector-screen" class="space-y-1.5">

    <!-- 1. شريط الأدوار الستة + مفتاح التنقل الذكي -->
    <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2 space-y-1.5">
      <div class="flex justify-between items-center gap-1 px-0.5">
        <span class="text-xs font-black text-slate-300">🏢 سكن جامعة 3</span>
        <div class="flex items-center gap-1.5">
          <button onclick="toggleAutoNext()" id="btn-autonext"
                  class="text-[10px] font-black px-2 py-0.5 rounded-lg bg-sky-500/20 border border-sky-400 text-sky-200">
            🧭 تنقل تلقائي: شغال
          </button>
          <span id="top-stats-pill" class="text-[10px] font-black text-emerald-300 bg-emerald-500/15 px-2 py-0.5 rounded-lg">
            0/90 • ⚠️ 0 • 🚨 0
          </span>
        </div>
      </div>
      <div id="floor-bar" class="grid grid-cols-6 gap-1"></div>
    </div>

    <!-- 2. تنبيه السخانات والإنذارات في هذا الدور فقط -->
    <div id="floor-heater-strip"></div>

    <!-- 3. شريط أرقام غرف الدور المتبقية -->
    <div class="bg-[#0d1424] border border-white/10 rounded-2xl p-2 space-y-1">
      <div class="flex justify-between items-center text-[11px] px-1">
        <span id="floor-remaining-lbl" class="font-black text-sky-300">المتبقي في الدور: 19</span>
        <div class="flex items-center gap-2">
          <span id="walk-dir-lbl" class="text-[10px] text-slate-400 font-bold">اتجاه: تصاعدي ⬆️</span>
          <button onclick="undoLastAction()" id="btn-undo" class="text-amber-300 font-black hidden">↩️ تراجع</button>
        </div>
      </div>
      <div id="room-chips-row" class="flex gap-1.5 overflow-x-auto no-scrollbar py-0.5"></div>
    </div>

    <!-- 4. بطاقة الغرفة الحالية -->
    <div id="center-room-stage"></div>

    <!-- 5. أزرار التسجيل السريع في متناول الإبهام -->
    <div id="thumb-controls" class="space-y-1.5"></div>

  </div>

  <!-- ===================================================================== -->
  <!-- شاشة التقارير السريعة (واتساب للمشغّل ولأستاذ باسم)                  -->
  <!-- ===================================================================== -->
  <div id="reports-screen" class="hidden space-y-2">
    <div class="grid grid-cols-2 gap-1.5">
      <button onclick="switchReport('operator')" id="rep-tab-op" class="py-2.5 rounded-2xl bg-purple-600 text-white font-black text-xs">
        👷 1. أمر عمل المشغّل (أردو)
      </button>
      <button onclick="switchReport('basem')" id="rep-tab-bm" class="py-2.5 rounded-2xl bg-slate-800 text-slate-300 font-black text-xs">
        🏛️ 2. تقرير أستاذ باسم
      </button>
    </div>

    <pre id="wa-text-box" class="bg-[#0b1120] border border-white/15 rounded-2xl p-3 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed max-h-[50vh] overflow-y-auto"></pre>

    <div class="space-y-1.5">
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
  </div>

  <!-- ===================================================================== -->
  <!-- شاشة الساكن (تفتح تلقائياً عند دخول الرابط ?room=XXX)                 -->
  <!-- ===================================================================== -->
  <div id="resident-screen" class="hidden space-y-2.5"></div>

  <!-- إشعار عائم خفيف -->
  <div id="toast-msg" class="fixed top-2.5 left-1/2 -translate-x-1/2 z-50 pointer-events-none"></div>

  <!-- ===================================================================== -->
  <!-- شريط التنقل السفلي الثابت للإبهام (زران فقط)                          -->
  <!-- ===================================================================== -->
  <nav class="fixed bottom-0 left-0 right-0 z-40 bg-[#090e1a]/95 backdrop-blur border-t border-white/15">
    <div class="max-w-[480px] mx-auto grid grid-cols-2 gap-2 p-1.5">
      <button onclick="openMainTab('inspector')" id="bnav-inspector" class="py-2.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm">
        🧭 الجولة السريعة
      </button>
      <button onclick="openMainTab('reports')" id="bnav-reports" class="py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-sm">
        📲 تقارير واتساب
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

    const INIT_ROOM = "__ROOM__";
    const INIT_ACTION = "__ACTION__";
    const STORE_KEY = "sakan_u3_smartnav_v18_3";

    function createDefaultData() {
      const rooms = {};
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          rooms[code] = {
            code,
            floor: f.code,
            status: "clean", // clean | heater | basket | locked | warning | violation
            warnings: 0,     // 0 = سجل نظيف، 1 = إنذار أول، >= 2 = قيد مخالفة (تكرار)
            fault: null,     // { type: 'ac'|'pl'|'el', createdTs }
            checkedTs: 0
          };
        }
      });
      return {
        floor: "3",
        room: "301",
        walkDir: 1,
        autoNext: true,
        reportMode: "operator",
        rooms
      };
    }

    let app = loadApp();
    let undoSnapshot = null;
    let navTimer = null;

    function loadApp() {
      try {
        const raw = localStorage.getItem(STORE_KEY) || localStorage.getItem("sakan_u3_smartnav_v18_2");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && parsed.rooms && parsed.rooms["301"]) {
            if (typeof parsed.walkDir !== "number") parsed.walkDir = 1;
            if (typeof parsed.autoNext !== "boolean") parsed.autoNext = true;
            Object.values(parsed.rooms).forEach(r => {
              if (typeof r.warnings !== "number") {
                r.warnings = r.status === "violation" ? 2 : 0;
              }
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
      el.innerHTML = `<div class="bg-slate-900/95 border border-emerald-400 text-emerald-200 px-3.5 py-1.5 rounded-full text-xs font-black shadow-2xl whitespace-nowrap">${text}</div>`;
      setTimeout(() => { if (el) el.innerHTML = ""; }, 1800);
    }

    function isHidden5Days(rm) {
      if (!rm.checkedTs) return false;
      const fiveDaysMs = 5 * 24 * 60 * 60 * 1000;
      const isRecent = (Date.now() - rm.checkedTs) < fiveDaysMs;
      return isRecent && rm.status === "clean" && !rm.fault;
    }

    function getFloorRooms(floorCode) {
      const fl = FLOORS.find(x => x.code === floorCode);
      const list = [];
      for (let i = 1; i <= fl.count; i++) {
        list.push(app.rooms[String(parseInt(floorCode, 10) * 100 + i)]);
      }
      return list;
    }

    function getNextIncompleteFloor(currentFloorCode) {
      const order = ["3", "4", "5", "6", "2", "1"];
      const startIdx = order.indexOf(currentFloorCode);
      for (let step = 1; step < order.length; step++) {
        const fc = order[(startIdx + step) % order.length];
        const rem = getFloorRooms(fc).filter(r => !isHidden5Days(r));
        if (rem.length) return FLOORS.find(x => x.code === fc);
      }
      return null;
    }

    function jumpSmart(floorCode, fromCode) {
      const remaining = getFloorRooms(floorCode).filter(r => !isHidden5Days(r) && r.code !== fromCode);
      if (!remaining.length) {
        const stillSame = getFloorRooms(floorCode).filter(r => !isHidden5Days(r));
        if (stillSame.length) {
          app.room = stillSame[0].code;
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
      toast(app.autoNext ? "🧭 تم تفعيل التنقل التلقائي بعد التسجيل" : "⏸️ تم إيقاف التنقل التلقائي (لتعدد الملاحظات)");
    }

    function doRoomAction(action) {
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
        // اعتماد النظافة مع الاحتفاظ بسجل الإنذارات السابقة لكشف التكرار مستقبلاً
        rm.status = "clean";
        rm.fault = null;
        rm.checkedTs = Date.now();
        toast(rm.warnings > 0 ? `🌟 ${recordedCode} نظيفة (سجلها: ${rm.warnings} إنذار)` : `🌟 ${recordedCode} نظيفة`);
      } else if (action === "locked") {
        rm.status = "locked";
        rm.checkedTs = Date.now();
        toast(`🔒 ${recordedCode} مقفلة`);
      } else if (action === "heater") {
        rm.status = rm.status === "heater" ? "basket" : "heater";
        rm.checkedTs = Date.now();
        toast(rm.status === "heater" ? `🍳 سُجّل سخان في ${recordedCode}` : `📥 سُلّم سخان ${recordedCode} بالسبت`);
      } else if (action === "warn_or_violate") {
        // درع العدالة يمنع الإنذار أو المخالفة إذا كان هناك عطل صيانة مفتوح
        if (rm.fault) {
          toast(`🛡️ درع العدالة: لا مخالفة لوجود عطل مفتوح`);
          return;
        }
        if (rm.warnings === 0) {
          rm.warnings = 1;
          rm.status = "warning";
          rm.checkedTs = Date.now();
          toast(`⚠️ إنذار أول على ${recordedCode} (التكرار = مخالفة)`);
        } else {
          rm.warnings += 1;
          rm.status = "violation";
          rm.checkedTs = Date.now();
          toast(`🚨 قُيّدت مخالفة على ${recordedCode} (تكرار للمرة ${rm.warnings})`);
        }
      } else if (action.startsWith("fault:")) {
        const fType = action.split(":")[1];
        if (rm.fault && rm.fault.type === fType) {
          rm.fault = null;
          toast(`✅ أُغلق بلاغ ${FAULT_META[fType].label} في ${recordedCode}`);
        } else {
          rm.fault = { type: fType, createdTs: Date.now() };
          toast(`🛠️ بلاغ ${FAULT_META[fType].label} في ${recordedCode}`);
        }
        rm.checkedTs = Date.now();
      }

      saveApp();
      renderInspector(true);

      if (app.autoNext) {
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
      if (rm.status === "warning" || rm.status === "violation") {
        rm.status = "clean";
      }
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
      const rooms = getFloorRooms(fc);
      const firstUnchecked = rooms.find(r => !isHidden5Days(r)) || rooms[0];
      app.room = firstUnchecked.code;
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
      const insp = document.getElementById("inspector-screen");
      const reps = document.getElementById("reports-screen");
      const b1 = document.getElementById("bnav-inspector");
      const b2 = document.getElementById("bnav-reports");

      if (tab === "inspector") {
        insp.classList.remove("hidden");
        reps.classList.add("hidden");
        b1.className = "py-2.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm";
        b2.className = "py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-sm";
        renderInspector(false);
      } else {
        insp.classList.add("hidden");
        reps.classList.remove("hidden");
        b2.className = "py-2.5 rounded-2xl bg-emerald-500 text-slate-950 font-black text-sm";
        b1.className = "py-2.5 rounded-2xl bg-slate-900 text-slate-300 font-black text-sm";
        renderReports();
      }
    }

    function renderInspector(justRecorded = false) {
      const allRooms = Object.values(app.rooms);
      const doneAll = allRooms.filter(isHidden5Days).length;
      const warnAll = allRooms.filter(r => r.warnings === 1 && r.status !== "violation").length;
      const violAll = allRooms.filter(r => r.status === "violation").length;
      document.getElementById("top-stats-pill").textContent = `${doneAll}/90 • ⚠️${warnAll} • 🚨${violAll}`;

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

      const fl = FLOORS.find(x => x.code === app.floor);
      const floorRooms = getFloorRooms(app.floor);

      const floorHeaters = floorRooms.filter(r => r.status === "heater").map(r => r.code);
      const floorViolations = floorRooms.filter(r => r.status === "violation").map(r => `${r.code}(×${r.warnings})`);
      const alertsHtml = [];
      if (floorHeaters.length) {
        alertsHtml.push(`<div class="bg-amber-500/15 border border-amber-400/50 rounded-xl px-3 py-1 text-xs font-black text-amber-200 flex justify-between"><span>🔥 سخانات (${fl.name}):</span><span>${floorHeaters.join(" ، ")}</span></div>`);
      }
      if (floorViolations.length) {
        alertsHtml.push(`<div class="bg-rose-500/15 border border-rose-400/50 rounded-xl px-3 py-1 text-xs font-black text-rose-200 flex justify-between"><span>🚨 مخالفات تكرار (${fl.name}):</span><span>${floorViolations.join(" ، ")}</span></div>`);
      }
      document.getElementById("floor-heater-strip").innerHTML = alertsHtml.join("");

      const remaining = floorRooms.filter(r => !isHidden5Days(r));
      document.getElementById("floor-remaining-lbl").textContent = `${fl.name} • المتبقي: ${remaining.length} من ${fl.count}`;
      document.getElementById("walk-dir-lbl").textContent = app.walkDir === 1 ? "اتجاه: تصاعدي ⬆️" : "اتجاه: تنازلي ⬇️";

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
        : `<span class="text-xs font-black text-emerald-300 px-2">✅ تم فحص جميع غرف ${fl.name}</span>`;

      const rm = app.rooms[app.room];
      const nextFloor = !remaining.length ? getNextIncompleteFloor(app.floor) : null;

      let statusBadge = `<span class="bg-emerald-500/15 border border-emerald-400/40 text-emerald-300 px-3 py-0.5 rounded-full text-xs font-black">🌟 جاهزة للاعتماد</span>`;
      if (rm.fault) {
        const fm = FAULT_META[rm.fault.type];
        statusBadge = `<span class="bg-sky-500/20 border border-sky-400 text-sky-200 px-3 py-0.5 rounded-full text-xs font-black">${fm.emoji} بلاغ ${fm.label} مسجّل (🛡️ محمية)</span>`;
      } else if (rm.status === "violation") {
        statusBadge = `<span class="bg-rose-500/25 border border-rose-400 text-rose-200 px-3 py-0.5 rounded-full text-xs font-black">🚨 مخالفة مقيدة (تكرار للمرة ${rm.warnings})</span>`;
      } else if (rm.status === "warning") {
        statusBadge = `<span class="bg-orange-500/25 border border-orange-400 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">⚠️ إنذار أول (المرة القادمة مخالفة)</span>`;
      } else if (rm.status === "heater") {
        statusBadge = `<span class="bg-amber-500/20 border border-amber-400 text-amber-200 px-3 py-0.5 rounded-full text-xs font-black">🍳 سخان غير مسلّم</span>`;
      } else if (rm.status === "basket") {
        statusBadge = `<span class="bg-teal-500/20 border border-teal-400 text-teal-200 px-3 py-0.5 rounded-full text-xs font-black">📥 سُلّم السخان بالسبت</span>`;
      } else if (rm.status === "locked") {
        statusBadge = `<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-3 py-0.5 rounded-full text-xs font-black">🔒 غرفة مقفلة (مُنجزة)</span>`;
      } else if (rm.warnings >= 1) {
        statusBadge = `<span class="bg-orange-500/15 border border-orange-400/50 text-orange-200 px-3 py-0.5 rounded-full text-xs font-black">🌟 نظيفة (⚠️ عليها ${rm.warnings} إنذار سابق)</span>`;
      }

      const cardFlash = justRecorded ? "border-emerald-400 bg-emerald-950/30 scale-[0.99]" : "border-white/15 bg-[#0d1424]";

      document.getElementById("center-room-stage").innerHTML = `
        <div class="${cardFlash} border rounded-2xl py-2.5 px-3 text-center space-y-1 shadow-lg transition-all">
          <div class="text-[11px] font-bold text-slate-400">${fl.name}</div>
          <div class="text-5xl font-black text-white leading-none py-0.5">${rm.code}</div>
          <div>${statusBadge}</div>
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
          ` : ""}
        </div>
      `;

      // الزر الذكي المتدرج: إنذار في المرة الأولى، ومخالفة عند التكرار في المرة الثانية
      const isRepeat = rm.warnings >= 1;
      const warnBtnClass = isRepeat
        ? "col-span-4 py-3.5 rounded-2xl bg-rose-500/25 border border-rose-400 text-rose-200 font-black text-xs"
        : "col-span-4 py-3.5 rounded-2xl bg-orange-500/25 border border-orange-400 text-orange-200 font-black text-xs";
      const warnBtnLabel = isRepeat
        ? `🚨 مخالفة تكرار ➔`
        : `⚠️ إنذار (1) ➔`;

      document.getElementById("thumb-controls").innerHTML = `
        <div class="grid grid-cols-4 gap-1.5">
          <button onclick="doRoomAction('heater')"
                  class="py-2.5 rounded-2xl font-black text-xs border ${rm.status === "heater" ? "bg-amber-500 text-slate-950 border-amber-300" : "bg-[#0d1424] border-white/15 text-amber-200"}">
            🍳 سخان
          </button>
          <button onclick="doRoomAction('fault:ac')"
                  class="py-2.5 rounded-2xl font-black text-xs border ${rm.fault?.type === "ac" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#0d1424] border-white/15 text-sky-200"}">
            ❄️ مكيف
          </button>
          <button onclick="doRoomAction('fault:pl')"
                  class="py-2.5 rounded-2xl font-black text-xs border ${rm.fault?.type === "pl" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#0d1424] border-white/15 text-sky-200"}">
            💧 سباكة
          </button>
          <button onclick="doRoomAction('fault:el')"
                  class="py-2.5 rounded-2xl font-black text-xs border ${rm.fault?.type === "el" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#0d1424] border-white/15 text-sky-200"}">
            ⚡ كهرباء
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

    function switchReport(mode) {
      app.reportMode = mode;
      saveApp();
      renderReports();
    }

    function renderReports() {
      const bOp = document.getElementById("rep-tab-op");
      const bBm = document.getElementById("rep-tab-bm");
      if (app.reportMode === "operator") {
        bOp.className = "py-2.5 rounded-2xl bg-purple-600 text-white font-black text-xs";
        bBm.className = "py-2.5 rounded-2xl bg-slate-800 text-slate-300 font-black text-xs";
      } else {
        bBm.className = "py-2.5 rounded-2xl bg-amber-500 text-slate-950 font-black text-xs";
        bOp.className = "py-2.5 rounded-2xl bg-slate-800 text-slate-300 font-black text-xs";
      }

      const all = Object.values(app.rooms);
      const faults = all.filter(r => r.fault);
      let txt = "";

      if (app.reportMode === "operator") {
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
            const fm = FAULT_META[r.fault.type];
            const hrs = Math.max(1, Math.round((Date.now() - r.fault.createdTs) / 3600000));
            const lateTag = hrs > 48 ? " 🚨 [تجاوز 48س]" : "";
            lines.push(`• ${fm.emoji} غرفة *${r.code}* (${fl.urdu}) [${fm.prefix}-${r.code}] : *${fm.label}* (${fm.urdu})${lateTag} — ✅ نعم | ❌ لا`);
          });
        }
        txt = lines.join("\n");
      } else {
        const cleanRooms = all.filter(r => r.status === "clean" && !r.fault).map(r => Number(r.code)).sort((a, b) => a - b);
        const firstWarnings = all.filter(r => r.warnings === 1 && r.status !== "violation").map(r => r.code);
        const repeatViolations = all.filter(r => r.status === "violation").map(r => `${r.code} (تكرار للمرة ${r.warnings})`);
        const heaters = all.filter(r => r.status === "heater").map(r => r.code);
        const compliancePct = Math.round(((90 - repeatViolations.length) / 90) * 100);

        let lateCount = 0;
        let deduction = 0;
        faults.forEach(r => {
          const hrs = (Date.now() - r.fault.createdTs) / 3600000;
          if (hrs > 48) {
            lateCount += 1;
            deduction += Math.ceil((hrs - 48) / 24) * 100;
          }
        });
        deduction = Math.min(3000, deduction);

        txt = [
          "سعادة *أستاذ باسم السلمي* المحترم",
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "📊 *التقرير التشغيلي اليومي — سكن جامعة 3*",
          "────────────────────",
          `• نسبة انضباط الغرف: *${compliancePct}%* (${cleanRooms.length} / 90 غرفة منضبطة)`,
          `• الأعطال المفتوحة: *${faults.length}* (تجاوز +48 ساعة: *${lateCount}*)`,
          `• الحسم المستحق على المقاول: *${deduction} ريال*`,
          `• إنذارات أولى (تنبيه): *${firstWarnings.length ? firstWarnings.join("، ") : "لا يوجد"}*`,
          `• مخالفات مقيدة (تكرار): *${repeatViolations.length ? repeatViolations.join("، ") : "لا يوجد"}*`,
          `• سخانات قيد المتابعة: *${heaters.length ? heaters.join("، ") : "لا يوجد"}*`,
          "────────────────────",
          "مقدّمه: *فارس العصيمي*"
        ].join("\n");
      }

      document.getElementById("wa-text-box").textContent = txt;
      document.getElementById("btn-direct-wa").href = `https://wa.me/?text=${encodeURIComponent(txt)}`;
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
      toast("🔄 بدأت دورة فحص جديدة (5 أيام) مع حفظ الإنذارات");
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
          <button onclick="residentTap('${rm.code}','ac')" class="w-full py-3.5 rounded-2xl bg-sky-500 text-slate-950 font-black text-sm">
            ❄️ بلاغ تكييف (AC Issue)
          </button>
          <button onclick="residentTap('${rm.code}','pl')" class="w-full py-3.5 rounded-2xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-sm">
            💧 بلاغ سباكة (Plumbing)
          </button>
          <button onclick="residentTap('${rm.code}','basket')" class="w-full py-3.5 rounded-2xl bg-amber-500 text-slate-950 font-black text-sm">
            📥 وضعت السخان في سبت المُسلّم
          </button>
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
    st.iframe(PAGE, height=680)
else:
    components.html(PAGE, height=680, scrolling=False)
