import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# منظومة الإسكان الذكي والتوأم المعماري — سكن جامعة 3 (الإصدار v16.0)
# بوابة تسجيل واستلام السكان NFC + محرك الجولات الميدانية + حوكمة المقاول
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
    page_title="سكن جامعة 3 | التوأم المعماري وبوابة الساكن الذكية v16.0",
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
    max-width: 1100px;
    margin: 8px auto 0 auto;
    background: #0f172a;
    border: 1px solid rgba(56, 189, 248, 0.4);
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
if _qp("checkin") == "1":
    START_VIEW = "checkin"
elif _qp("basket") == "1":
    START_VIEW = "basket"
elif _qp("verify") == "1":
    START_VIEW = "verify"
else:
    START_VIEW = ""

RESIDENT_LINK = bool(ROOM) and not ss.adm_ok and not ss.role

if not RESIDENT_LINK:
    with st.expander("🔐 بوابة الإدارة والصلاحيات (التحقق على الخادم)", expanded=False):
        if ss.adm_ok:
            st.success("✅ أنت داخل بصلاحية المالك الكاملة.")
            if st.button("🚪 تسجيل خروج"):
                ss.adm_ok = False
                st.rerun()
        elif ss.role:
            st.success(f"✅ دخلت بدور: {ss.role}")
            if st.button("🚪 تسجيل خروج", key="role_out"):
                ss.role = ""
                st.rerun()
        else:
            wait = int(ss.adm_lock - time.time())
            if wait > 0:
                st.error(f"🔒 مقفل مؤقتاً بعد 3 محاولات خاطئة. حاول بعد {wait} ثانية.")
            else:
                with st.form("admin_login", clear_on_submit=True):
                    pin_in = st.text_input("رمز الإدارة أو الدور", type="password")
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
                            st.error("🔒 3 محاولات خاطئة: قفل 60 ثانية.")
                        else:
                            st.error(f"❌ رمز خاطئ ({ss.adm_fails}/3)")
            if not PIN_FROM_SECRETS:
                st.warning("⚠️ الرمز الافتراضي القديم مفعّل. عرّف MAQSOOM_PIN في Secrets.")

HTML_APP = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>سكن جامعة 3 | التوأم المعماري وبوابة الساكن الذكية v16.0</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: 'Cairo', -apple-system, BlinkMacSystemFont, sans-serif;
      background: radial-gradient(circle at 50% 0%, #0b162c 0%, #04070f 70%);
      color: #f8fafc;
      margin: 0;
      padding: 0;
      overflow-x: hidden;
    }
    button:active { transform: scale(0.97); }
    input[type="range"] { accent-color: #10b981; cursor: pointer; }
    .glass-panel {
      background: rgba(15, 23, 42, 0.88);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(56, 189, 248, 0.22);
    }
    @keyframes pulseRing {
      0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.45); }
      50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
    }
    .pulse-live { animation: pulseRing 2s infinite; }
    .custom-scroll::-webkit-scrollbar { width: 5px; height: 5px; }
    .custom-scroll::-webkit-scrollbar-track { background: #090d16; }
    .custom-scroll::-webkit-scrollbar-thumb { background: #334155; border-radius: 6px; }
  </style>
</head>
<body class="min-h-screen pb-14">

  <div id="app" class="max-w-[1100px] mx-auto px-3 pt-3 space-y-3">

    <!-- =================================================================== -->
    <!-- 1. الشريط العلوي: التوأم المعماري والمؤشرات التشغيلية الحية          -->
    <!-- =================================================================== -->
    <header class="glass-panel rounded-3xl p-3 shadow-2xl space-y-2.5">
      <div class="flex flex-wrap justify-between items-center gap-2">
        <div class="flex items-center gap-2 flex-wrap">
          <span class="text-base sm:text-lg font-black text-white">🏢 سكن جامعة 3 — التوأم المعماري الذكي <span class="text-[11px] bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2 py-0.5 rounded-full">v16.0</span></span>
          <span id="sim-clock-badge" class="bg-sky-500/20 border border-sky-400/50 text-sky-200 px-2.5 py-0.5 rounded-xl text-xs font-black">📅 اليوم 1 • 08:00 ص</span>
          <span class="bg-teal-500/20 border border-teal-400/50 text-teal-200 px-2.5 py-0.5 rounded-xl text-xs font-black">📲 NFC + حوكمة + جولات ذكية</span>
        </div>

        <div class="flex items-center gap-1.5 flex-wrap">
          <button onclick="toggleSimPlay()" id="btn-sim-play" class="px-3 py-1.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs pulse-live">
            ▶️ محاكاة الزمن
          </button>
          <button onclick="cycleSimSpeed()" id="btn-sim-speed" class="px-2.5 py-1.5 rounded-xl bg-slate-800 border border-white/15 text-amber-300 font-black text-xs">
            ⏩ 1x
          </button>
          <button onclick="stepSimHours(6)" class="px-2.5 py-1.5 rounded-xl bg-slate-800 border border-white/15 text-sky-200 font-black text-xs">
            ⏭️ +6 ساعات
          </button>
          <button onclick="resetSimulation()" class="px-2.5 py-1.5 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-xs">
            🔄 تصفير
          </button>
        </div>
      </div>

      <!-- المؤشرات التشغيلية الستة للإسكان -->
      <div class="grid grid-cols-2 sm:grid-cols-6 gap-1.5 text-center">
        <div class="bg-[#090e1a] border border-emerald-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🏢 التزام الغرف (90)</div>
          <div id="kpi-compliance" class="text-sm sm:text-base font-black text-emerald-300">94%</div>
        </div>
        <div class="bg-[#090e1a] border border-teal-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🤝 مؤشر الودّ والثقة</div>
          <div id="kpi-goodwill" class="text-sm sm:text-base font-black text-teal-300">91%</div>
        </div>
        <div class="bg-[#090e1a] border border-indigo-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🪪 غرف مسجّلة رقمياً</div>
          <div id="kpi-registered" class="text-sm sm:text-base font-black text-indigo-300">78 / 90</div>
        </div>
        <div class="bg-[#090e1a] border border-sky-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🛠️ أعطال / تجاوز 48س</div>
          <div id="kpi-repairs" class="text-sm sm:text-base font-black text-sky-300">3 / 1</div>
        </div>
        <div class="bg-[#090e1a] border border-amber-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">💼 حسم المقاول المستحق</div>
          <div id="kpi-deduction" class="text-sm sm:text-base font-black text-amber-300">100 ريال</div>
        </div>
        <div class="bg-[#090e1a] border border-purple-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🧠 رضا الذات المتذكرة</div>
          <div id="kpi-peakend" class="text-sm sm:text-base font-black text-purple-300">89%</div>
        </div>
      </div>

      <div class="bg-[#070b14] border border-white/10 rounded-xl px-3 py-1.5 text-[11px] sm:text-xs font-bold text-slate-200 flex items-center gap-2">
        <span class="text-emerald-400 font-black shrink-0">📡 نبض الإسكان:</span>
        <span id="ripple-msg" class="truncate">المنظومة جاهزة — استكشف التوأم المعماري أو جرّب تسجيل واستلام غرفة عبر NFC!</span>
      </div>
    </header>

    <!-- =================================================================== -->
    <!-- 2. شريط التنقل بين الوحدات الأربع لمشروع الإسكان                    -->
    <!-- =================================================================== -->
    <nav class="grid grid-cols-2 sm:grid-cols-4 gap-2">
      <button onclick="setView('twin')" id="tab-btn-twin" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border-2 border-emerald-400 bg-emerald-500/20 text-white">
        🏗️ 1. التوأم المعماري والأصول
      </button>
      <button onclick="setView('resident')" id="tab-btn-resident" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border border-white/15 bg-[#0f172a] text-slate-300">
        📲 2. تجربة الساكن والتسجيل NFC
      </button>
      <button onclick="setView('rounds')" id="tab-btn-rounds" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border border-white/15 bg-[#0f172a] text-slate-300">
        🧭 3. الجولات الميدانية الذكية
      </button>
      <button onclick="setView('governance')" id="tab-btn-governance" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border border-white/15 bg-[#0f172a] text-slate-300">
        ⚖️ 4. حوكمة المقاول وواتساب
      </button>
    </nav>

    <div id="toast-box"></div>

    <!-- =================================================================== -->
    <!-- الوحدة 1: التوأم المعماري والإنشائي الحي (90 غرفة + باريتو + درع)  -->
    <!-- =================================================================== -->
    <section id="view-twin" class="lens-view space-y-3">
      <div class="glass-panel rounded-2xl p-2.5 space-y-2">
        <div class="flex flex-wrap justify-between items-center gap-2">
          <span class="text-xs font-black text-amber-300">⚡ محاكاة الضغوط التشغيلية على المبنى:</span>
          <span class="text-[10px] text-slate-400">اضغط على أي غرفة لفتح ملفها الإنشائي والتشغيلي</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-1.5">
          <button onclick="injectScenario('heatwave')" class="py-2 px-2 rounded-xl bg-rose-500/15 hover:bg-rose-500/25 border border-rose-400/50 text-rose-200 font-black text-xs">
            🌡️ موجة حر (أعطال تكييف)
          </button>
          <button onclick="injectScenario('plumbing_hotspot')" class="py-2 px-2 rounded-xl bg-sky-500/15 hover:bg-sky-500/25 border border-sky-400/50 text-sky-200 font-black text-xs">
            💧 بؤرة سباكة في الدور 2
          </button>
          <button onclick="injectScenario('cooking_wave')" class="py-2 px-2 rounded-xl bg-amber-500/15 hover:bg-amber-500/25 border border-amber-400/50 text-amber-200 font-black text-xs">
            🍳 موجة سخانات مسائية
          </button>
          <button onclick="injectScenario('new_intake')" class="py-2 px-2 rounded-xl bg-indigo-500/15 hover:bg-indigo-500/25 border border-indigo-400/50 text-indigo-200 font-black text-xs">
            🪪 دفعة تسكين طلاب جدد
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-8 glass-panel rounded-2xl p-3 space-y-2">
          <div class="flex flex-wrap justify-between items-center gap-2 text-xs font-black">
            <span class="text-sky-300">🏢 المقطع المعماري الحي — سكن جامعة 3 (6 أدوار • 90 غرفة)</span>
            <div class="flex flex-wrap gap-2 text-[10px]">
              <span class="text-emerald-300">🟢 منضبطة</span>
              <span class="text-amber-300">🍳 سخان</span>
              <span class="text-sky-300">🛡️ درع العدالة</span>
              <span class="text-rose-300">🚨 عطل/مخالفة</span>
              <span class="text-slate-400">🔒 مقفلة</span>
            </div>
          </div>

          <div id="building-twin-container" class="space-y-2"></div>
          <div id="pareto-live-banner"></div>
        </div>

        <div class="lg:col-span-4 space-y-3">
          <div id="selected-room-inspector" class="glass-panel rounded-2xl p-3 space-y-2"></div>

          <div class="glass-panel rounded-2xl p-3 space-y-2">
            <div class="flex justify-between items-center">
              <span class="text-xs font-black text-purple-300">📡 سجل الأحداث المعمارية والتشغيلية</span>
              <span id="event-count-badge" class="text-[10px] text-slate-400">0 حدث</span>
            </div>
            <div id="live-feed-list" class="max-h-64 overflow-y-auto custom-scroll space-y-1.5 text-[11px]"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- الوحدة 2: تجربة الساكن والتسجيل الذكي المبتكر (NFC + 30s Check-In)  -->
    <!-- =================================================================== -->
    <section id="view-resident" class="lens-view hidden space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <!-- العمود الأيمن: محاكي جوال الساكن التفاعلي -->
        <div class="lg:col-span-6 glass-panel rounded-3xl p-4 border-2 border-emerald-400/40 space-y-3">
          <div class="flex flex-wrap justify-between items-center gap-2 border-b border-white/10 pb-2">
            <div class="flex items-center gap-2">
              <span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2.5 py-0.5 rounded-full text-xs font-black">📲 بوابة الباب الذكية NFC</span>
              <select id="res-room-select" onchange="state.selectedRoom=this.value; renderAll();" class="bg-[#161f30] border border-white/15 rounded-lg px-2 py-1 text-xs font-black text-white"></select>
            </div>
            <!-- مبدل اللغة الفوري للساكن -->
            <div class="flex gap-1">
              <button onclick="setResidentLang('ar')" id="lang-btn-ar" class="px-2 py-1 rounded-lg bg-emerald-500 text-slate-950 font-black text-[11px]">عربي</button>
              <button onclick="setResidentLang('ur')" id="lang-btn-ur" class="px-2 py-1 rounded-lg bg-slate-800 text-slate-300 font-black text-[11px]">اردو</button>
              <button onclick="setResidentLang('en')" id="lang-btn-en" class="px-2 py-1 rounded-lg bg-slate-800 text-slate-300 font-black text-[11px]">EN</button>
            </div>
          </div>

          <div id="resident-mobile-screen"></div>
        </div>

        <!-- العمود الأيسر: بطاقة الغرفة الرقمية + سجل التسكين الذكي -->
        <div class="lg:col-span-6 space-y-3">
          <div id="digital-room-passport" class="glass-panel rounded-2xl p-3.5 space-y-2.5 border border-indigo-400/40"></div>

          <div class="glass-panel rounded-2xl p-3.5 space-y-2">
            <h4 class="font-black text-xs sm:text-sm text-sky-300">✨ لماذا تتفوق طريقة التسجيل هذه على الطرق التقليدية؟</h4>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-slate-300">
              <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2.5">
                <b class="text-emerald-300 block mb-0.5">1. صفر كلمات مرور (Zero-Friction)</b>
                ملصق NFC على باب الغرفة يربط الساكن بغرفته فوراً دون تحميل تطبيق أو إنشاء حساب.
              </div>
              <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2.5">
                <b class="text-indigo-300 block mb-0.5">2. حماية الاستلام الأول (Handover Shield)</b>
                توثيق حالة المكيف والسباكة لحظة السكن يحمي الساكن الجديد من أعطال من سبقه.
              </div>
              <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2.5">
                <b class="text-amber-300 block mb-0.5">3. شمولية لغوية فورية</b>
                واجهة أيقونية بثلاث لغات (عربي، أردو، إنجليزي) تخدم جميع السكان والعمالة بسلاسة.
              </div>
              <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2.5">
                <b class="text-teal-300 block mb-0.5">4. خصوصية PDPL كاملة</b>
                النظام يتعامل برقم الغرفة وبطاقة الاستلام الرقمية دون تخزين بيانات شخصية حساسة.
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- الوحدة 3: محرك الجولات الميدانية الذكية للمشرف                      -->
    <!-- =================================================================== -->
    <section id="view-rounds" class="lens-view hidden space-y-3">
      <div class="glass-panel rounded-2xl p-3 space-y-3">
        <div class="flex flex-wrap justify-between items-center gap-2 border-b border-white/10 pb-2">
          <div>
            <h3 class="font-black text-sm sm:text-base text-emerald-300">🧭 مساعد الجولة الميدانية الذكية (دورة إخفاء 5 أيام)</h3>
            <p class="text-[11px] text-slate-300">ينقلك لأقرب غرفة غير مفحوصة دون إلزامك بالترتيب، ويخفي الغرف المعتمدة تلقائياً لمدة 5 أيام.</p>
          </div>
          <div class="flex flex-wrap gap-1.5 items-center">
            <label class="flex items-center gap-1.5 text-xs font-bold bg-[#090e1a] border border-white/15 px-2.5 py-1.5 rounded-xl cursor-pointer">
              <input type="checkbox" id="chk-hide-inspected" checked onchange="state.rounds.hideCompleted=this.checked; renderRoundsView();" />
              إخفاء المفحوصة (5 أيام)
            </label>
            <button onclick="jumpToNearestUnchecked()" class="px-3 py-1.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
              🎯 أقرب غرفة غير مفحوصة
            </button>
            <button onclick="resetInspectionCycle()" class="px-2.5 py-1.5 rounded-xl bg-slate-800 border border-white/15 text-amber-300 font-black text-xs">
              🔄 دورة جديدة
            </button>
          </div>
        </div>

        <!-- اختيار الدور للجولة وحصر السخانات الخاصة بالدور -->
        <div class="grid grid-cols-3 sm:grid-cols-6 gap-1.5" id="rounds-floor-tabs"></div>

        <div id="rounds-floor-summary"></div>

        <!-- بطاقة الفحص السريع للغرفة الحالية في الجولة -->
        <div id="rounds-active-card"></div>

        <!-- شبكة غرف الدور المفلترة -->
        <div id="rounds-room-grid" class="grid grid-cols-5 sm:grid-cols-10 gap-1.5"></div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- الوحدة 4: حوكمة المقاول، مصفوفة الودّ، وتقارير واتساب التنفيذية     -->
    <!-- =================================================================== -->
    <section id="view-governance" class="lens-view hidden space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <!-- مفاتيح الحوكمة ومصفوفة الودّ -->
        <div class="lg:col-span-6 space-y-3">
          <div class="glass-panel rounded-2xl p-3 space-y-2">
            <h3 class="font-black text-sm text-amber-300">🎛️ قواعد هندسة السلوك وحماية العدالة</h3>
            <div id="policy-switches-list" class="space-y-1.5"></div>
          </div>

          <div id="goodwill-governance-box" class="glass-panel rounded-2xl p-3 space-y-2 border border-teal-400/40"></div>
        </div>

        <!-- مركز تقارير واتساب الثلاثة -->
        <div class="lg:col-span-6 glass-panel rounded-2xl p-3 space-y-2.5">
          <h3 class="font-black text-sm text-sky-300">📲 مركز التقارير التنفيذية وواتساب (مباشرة من بيانات السكن)</h3>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-1.5">
            <button onclick="generateReport('operator')" class="py-2.5 px-2 rounded-xl bg-purple-600/30 border border-purple-400 text-purple-100 font-black text-xs">
              👷 1. أمر عمل المشغّل (أوردو)
            </button>
            <button onclick="generateReport('basem')" class="py-2.5 px-2 rounded-xl bg-amber-600/30 border border-amber-400 text-amber-100 font-black text-xs">
              🏛️ 2. مستخلص أستاذ باسم
            </button>
            <button onclick="generateReport('rounds')" class="py-2.5 px-2 rounded-xl bg-emerald-600/30 border border-emerald-400 text-emerald-100 font-black text-xs">
              🧭 3. ملخص الجولة والسخانات
            </button>
          </div>
          <pre id="wa-report-output" class="bg-[#060a12] border border-white/10 rounded-xl p-3 text-xs text-slate-200 whitespace-pre-wrap font-sans leading-relaxed max-h-80 overflow-y-auto custom-scroll"></pre>
          <button onclick="copyReport()" class="w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
            📋 نسخ التقرير وإرساله عبر واتساب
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

    const FAULT_TYPES = [
      { item: "المكيف", emoji: "❄️", urdu: "اے سی ٹھیک کرنا ہے", en: "AC Repair", prefix: "AC" },
      { item: "تهريب خفيف", emoji: "💧", urdu: "پانی لیکج / صوبر ٹھیک کرنا ہے", en: "Plumbing Leak", prefix: "PL" },
      { item: "كهرباء / فيش", emoji: "⚡", urdu: "بجلی / ساکٹ ٹھیک کرنا ہے", en: "Electrical Socket", prefix: "EL" }
    ];

    const INIT_ROOM = "__ROOM__";
    const INIT_VIEW = "__START__";

    let state = {
      view: "twin",
      playing: false,
      speed: 1,
      simHours: 8,
      selectedRoom: INIT_ROOM || "304",
      residentLang: "ar",
      selectedReport: "basem",

      policies: {
        justiceShield: true,
        basketReturn: true,
        paretoPrevent: true,
        positiveStreaks: true
      },

      goodwillScore: 91,
      peakMoments: 18,
      painMoments: 2,
      complaintsCount: 1,

      rounds: {
        activeFloor: "3",
        hideCompleted: true,
        hideDays: 5
      },

      rooms: {},
      floorStreaks: { "1": 14, "2": 9, "3": 21, "4": 4, "5": 11, "6": 16 },
      assetHistory: { "AC-304": 1, "PL-404": 2, "PL-407": 1 },
      contract: { slaHours: 48, penaltyPerDay: 100, monthlyCap: 3000, manager: "أستاذ باسم السلمي" },
      feed: []
    };

    function initRooms() {
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          const isPreRegistered = i <= 16;
          state.rooms[code] = {
            code,
            floor: f.code,
            status: "clean",
            fault: null,
            inspectedAtHour: i % 3 === 0 ? 4 : -999,
            registered: isPreRegistered,
            passport: isPreRegistered ? {
              passId: `U3-${code}-2026`,
              alias: `ساكن ${code}`,
              lang: "ar",
              checkedInDay: 1,
              handoverNotes: "سليمة 100% عند الاستلام"
            } : null
          };
        }
      });

      // حالات ميدانية واقعية ابتدائية
      state.rooms["102"].status = "cooking";
      state.rooms["304"].fault = { item: "المكيف", emoji: "❄️", hoursOpen: 6, stage: 2 };
      state.rooms["304"].registered = false;
      state.rooms["304"].passport = null;
      state.rooms["404"].fault = { item: "تهريب خفيف", emoji: "💧", hoursOpen: 54, stage: 3 };
      state.rooms["407"].fault = { item: "تهريب خفيف", emoji: "💧", hoursOpen: 12, stage: 4 };
      state.rooms["205"].status = "locked";
    }

    function pushFeed(icon, text) {
      const day = Math.floor(state.simHours / 24) + 1;
      const hr = state.simHours % 24;
      const stamp = `ي${day} ${String(hr).padStart(2, "0")}:00`;
      state.feed.unshift({ icon, text, stamp });
      if (state.feed.length > 45) state.feed.pop();
      document.getElementById("ripple-msg").textContent = `${icon} ${text}`;
    }

    function showToast(msg, kind = "ok") {
      const box = document.getElementById("toast-box");
      const cls = kind === "warn"
        ? "bg-amber-500/20 border-amber-400 text-amber-200"
        : (kind === "err" ? "bg-rose-500/20 border-rose-400 text-rose-200" : "bg-emerald-500/20 border-emerald-400 text-emerald-200");
      box.innerHTML = `<div class="${cls} border-2 rounded-2xl px-3 py-2 text-center font-black text-xs">${msg}</div>`;
      setTimeout(() => { if (box) box.innerHTML = ""; }, 3600);
    }

    // =========================================================================
    // محرك المحاكاة الزمنية لسكن جامعة 3
    // =========================================================================
    let simTimer = null;

    function toggleSimPlay() {
      state.playing = !state.playing;
      const btn = document.getElementById("btn-sim-play");
      if (state.playing) {
        btn.textContent = "⏸️ إيقاف مؤقت";
        btn.classList.remove("bg-emerald-500");
        btn.classList.add("bg-amber-400");
        startLoop();
      } else {
        btn.textContent = "▶️ محاكاة الزمن";
        btn.classList.remove("bg-amber-400");
        btn.classList.add("bg-emerald-500");
        clearInterval(simTimer);
      }
    }

    function cycleSimSpeed() {
      const speeds = [1, 4, 12];
      state.speed = speeds[(speeds.indexOf(state.speed) + 1) % speeds.length];
      document.getElementById("btn-sim-speed").textContent = `⏩ ${state.speed}x`;
      if (state.playing) startLoop();
    }

    function startLoop() {
      clearInterval(simTimer);
      simTimer = setInterval(() => stepSimHours(1), Math.max(240, Math.round(1100 / state.speed)));
    }

    function stepSimHours(hours) {
      for (let i = 0; i < hours; i++) tickOneHour();
      renderAll();
    }

    function tickOneHour() {
      state.simHours += 1;
      const hr = state.simHours % 24;
      const codes = Object.keys(state.rooms);

      codes.forEach(rc => {
        const rm = state.rooms[rc];
        if (rm.fault) {
          rm.fault.hoursOpen += 1;
          if (rm.fault.hoursOpen >= 2 && rm.fault.stage === 1) rm.fault.stage = 2;
          if (rm.fault.hoursOpen >= 8 && rm.fault.stage === 2) rm.fault.stage = 3;
          if (hr >= 9 && hr <= 18 && rm.fault.stage === 3 && Math.random() < 0.25) {
            rm.fault.stage = 4;
            pushFeed("🔧", `الفني أنهى إصلاح ${rm.fault.item} في ${rc} ⬅️ بانتظار تأكيد الساكن (?verify=1)`);
          } else if (rm.fault.stage === 4 && Math.random() < 0.4) {
            const item = rm.fault.item;
            rm.fault = null;
            state.peakMoments += 1;
            state.goodwillScore = Math.min(100, state.goodwillScore + 1);
            pushFeed("👍", `ساكن ${rc} أكد جودة إصلاح ${item} عبر NFC — إغلاق حلقة الجودة!`);
          }
        }
      });

      if (hr >= 19 && hr <= 23 && Math.random() < 0.3) {
        const pick = codes[Math.floor(Math.random() * codes.length)];
        const rm = state.rooms[pick];
        if (rm.status === "clean" && !rm.fault) {
          rm.status = "cooking";
          pushFeed("🍳", `رصد سخان في غرفة ${pick}`);
        }
      }

      codes.forEach(rc => {
        const rm = state.rooms[rc];
        if (rm.status === "cooking" && Math.random() < 0.35) {
          if (state.policies.basketReturn) {
            rm.status = "basket";
            state.peakMoments += 1;
            state.goodwillScore = Math.min(100, state.goodwillScore + 1);
            pushFeed("📥", `ساكن ${rc} وضع السخان طوعاً في «سبت المُسلّم» (?basket=1)`);
          } else {
            rm.status = "violation";
            state.floorStreaks[rm.floor] = 0;
            state.painMoments += 1;
            state.complaintsCount += 1;
            state.goodwillScore = Math.max(15, state.goodwillScore - 4);
            pushFeed("🚨", `مخالفة سخان في ${rc} (غياب سبت المُسلّم خفض الودّ ورفع الاحتكاك)`);
          }
        }
      });

      if (state.policies.paretoPrevent && hr === 11) {
        const hot = detectParetoHotspot();
        if (hot) {
          hot.rooms.forEach(rc => {
            if (state.rooms[rc].fault) state.rooms[rc].fault.stage = 3;
          });
          pushFeed("🔮", `باريتو الوقائي (80/20): تجميع أعطال ${hot.item} في ${hot.floorName} بمسار فني موحّد!`);
        }
      }

      if (hr === 0) {
        Object.keys(state.floorStreaks).forEach(fc => {
          const hasViol = Object.values(state.rooms).some(r => r.floor === fc && r.status === "violation");
          if (!hasViol) state.floorStreaks[fc] += 1;
        });
        Object.values(state.rooms).forEach(r => {
          if (r.status === "basket") r.status = "clean";
        });
      }
    }

    function injectScenario(type) {
      if (type === "heatwave") {
        ["302", "309", "504"].forEach(rc => {
          state.rooms[rc].fault = { item: "المكيف", emoji: "❄️", hoursOpen: 3, stage: 1 };
          state.assetHistory[`AC-${rc}`] = (state.assetHistory[`AC-${rc}`] || 0) + 1;
        });
        pushFeed("🌡️", "موجة حر: 3 بلاغات تكييف جديدة — درع العدالة 🛡️ يفعّل الحماية تلقائياً");
      } else if (type === "plumbing_hotspot") {
        ["402", "411", "415"].forEach(rc => {
          state.rooms[rc].fault = { item: "تهريب خفيف", emoji: "💧", hoursOpen: 4, stage: 2 };
          state.assetHistory[`PL-${rc}`] = (state.assetHistory[`PL-${rc}`] || 0) + 1;
        });
        pushFeed("💧", "بؤرة سباكة في الدور الثاني (402, 411, 415) — كاشف باريتو يوصي بمسح شامل!");
      } else if (type === "cooking_wave") {
        ["104", "202", "305", "408", "502", "601"].forEach(rc => {
          if (!state.rooms[rc].fault) state.rooms[rc].status = "cooking";
        });
        pushFeed("🍳", "موجة سخانات مسائية في 6 غرف — راقب استجابة السكان لسبت المُسلّم!");
      } else if (type === "new_intake") {
        ["304", "318", "419", "518"].forEach(rc => {
          state.rooms[rc].registered = false;
          state.rooms[rc].passport = null;
        });
        state.selectedRoom = "304";
        setView("resident");
        showToast("🪪 وصلت دفعة تسكين جديدة! جرّب تسجيل غرفة 304 عبر NFC الآن");
        return;
      }
      renderAll();
    }

    // =========================================================================
    // منطق الغرف والتسجيل الذكي (NFC 1-Tap Check-In)
    // =========================================================================
    function selectRoom(code) {
      state.selectedRoom = code;
      state.rounds.activeFloor = state.rooms[code].floor;
      renderAll();
    }

    function setResidentLang(lang) {
      state.residentLang = lang;
      ["ar", "ur", "en"].forEach(l => {
        const b = document.getElementById(`lang-btn-${l}`);
        if (!b) return;
        if (l === lang) {
          b.className = "px-2 py-1 rounded-lg bg-emerald-500 text-slate-950 font-black text-[11px]";
        } else {
          b.className = "px-2 py-1 rounded-lg bg-slate-800 text-slate-300 font-black text-[11px]";
        }
      });
      renderResidentView();
    }

    function submitSmartCheckIn() {
      const rm = state.rooms[state.selectedRoom];
      const alias = (document.getElementById("checkin-alias")?.value || `ساكن ${rm.code}`).trim();
      const acOk = document.getElementById("chk-handover-ac")?.checked ?? true;
      const plOk = document.getElementById("chk-handover-pl")?.checked ?? true;
      const elOk = document.getElementById("chk-handover-el")?.checked ?? true;
      const clOk = document.getElementById("chk-handover-cl")?.checked ?? true;

      const issues = [];
      if (!acOk) issues.push("المكيف");
      if (!plOk) issues.push("تهريب خفيف");
      if (!elOk) issues.push("كهرباء / فيش");
      if (!clOk) issues.push("تجهيز ونظافة الاستلام");

      const dayNum = Math.floor(state.simHours / 24) + 1;
      const passId = `U3-${rm.code}-${Math.random().toString(36).substring(2, 6).toUpperCase()}`;

      rm.registered = true;
      rm.passport = {
        passId,
        alias,
        lang: state.residentLang,
        checkedInDay: dayNum,
        handoverNotes: issues.length ? `ملاحظات استلام مسبقة: ${issues.join(" + ")}` : "سليمة 100% عند الاستلام"
      };

      if (issues.length) {
        const primaryFault = issues[0] === "تجهيز ونظافة الاستلام" ? "المكيف" : issues[0];
        rm.fault = { item: primaryFault, emoji: "🛡️", hoursOpen: 1, stage: 1 };
        pushFeed("🪪", `تسجيل ذكي لغرفة ${rm.code} (${passId}) + تفعيل درع العدالة لملاحظة استلام مسبقة (${issues.join("، ")})`);
        showToast(`✅ تم إصدار بطاقة الغرفة ${passId} وتفعيل درع العدالة لحمايتك!`);
      } else {
        rm.status = "clean";
        state.peakMoments += 1;
        state.goodwillScore = Math.min(100, state.goodwillScore + 1);
        pushFeed("🪪", `تسجيل ذكي لغرفة ${rm.code} (${passId}) — استلام سليم 100% في 30 ثانية!`);
        showToast(`🎉 مرحباً بك في سكن جامعة 3! بطاقتك الرقمية: ${passId}`);
      }
      renderAll();
    }

    function roomAction(code, action) {
      const rm = state.rooms[code];
      if (!rm) return;

      if (action === "clean") {
        rm.status = "clean";
        rm.fault = null;
        rm.inspectedAtHour = state.simHours;
        state.peakMoments += 1;
        state.goodwillScore = Math.min(100, state.goodwillScore + 1);
        pushFeed("🌟", `اعتماد غرفة ${code} (نظيفة ومنضبطة — مخفية 5 أيام)`);
      } else if (action === "locked") {
        rm.status = "locked";
        rm.inspectedAtHour = state.simHours;
        pushFeed("🔒", `توثيق غرفة ${code} كمقفلة أثناء الجولة`);
      } else if (action === "cooking") {
        rm.status = "cooking";
        rm.inspectedAtHour = state.simHours;
        pushFeed("🍳", `رصد سخان في غرفة ${code} — بانتظار التسليم الطوعي في السبت`);
      } else if (action === "basket") {
        rm.status = "basket";
        rm.inspectedAtHour = state.simHours;
        state.peakMoments += 1;
        state.goodwillScore = Math.min(100, state.goodwillScore + 2);
        pushFeed("📥", `ساكن ${code} سلّم السخان في السبت (?basket=1) — حفظ الكرامة ورفع الودّ`);
      } else if (action === "violation") {
        if (state.policies.justiceShield && rm.fault) {
          showToast(`🛡️ درع العدالة منع مخالفة غرفة ${code} لوجود عطل (${rm.fault.item}) لم يُصلح بعد!`, "warn");
          pushFeed("🛡️", `درع العدالة منع مخالفة على غرفة ${code} بسبب عطل صيانة مفتوح`);
          renderAll();
          return;
        }
        rm.status = "violation";
        rm.inspectedAtHour = state.simHours;
        state.floorStreaks[rm.floor] = 0;
        state.painMoments += 1;
        state.complaintsCount += 1;
        state.goodwillScore = Math.max(15, state.goodwillScore - 5);
        pushFeed("🚨", `تسجيل مخالفة على غرفة ${code} (انكسرت سلسلة الدور)`);
      } else if (action.startsWith("fault:")) {
        const fItem = action.split(":")[1];
        const fMeta = FAULT_TYPES.find(x => x.item === fItem) || FAULT_TYPES[0];
        rm.fault = { item: fMeta.item, emoji: fMeta.emoji, hoursOpen: 1, stage: 1 };
        const aid = `${fMeta.prefix}-${code}`;
        state.assetHistory[aid] = (state.assetHistory[aid] || 0) + 1;
        pushFeed("🛠️", `بلاغ ${fMeta.item} في ${code} (الأصل ${aid}) — تفعيل درع العدالة 🛡️`);
      } else if (action === "advance_fault" && rm.fault) {
        if (rm.fault.stage < 4) {
          rm.fault.stage += 1;
          pushFeed("⚙️", `تحديث مرحلة صيانة ${rm.fault.item} في ${code} إلى ${rm.fault.stage}/4`);
        } else {
          rm.fault = null;
          state.peakMoments += 1;
          state.goodwillScore = Math.min(100, state.goodwillScore + 2);
          pushFeed("👍", `تأكيد الساكن (?verify=1) وإغلاق بلاغ ${code} بنجاح!`);
        }
      }
      renderAll();
    }

    // =========================================================================
    // محرك الجولات الميدانية الذكية (أقرب غرفة + إخفاء 5 أيام + حصر الدور)
    // =========================================================================
    function isRoomHiddenByCycle(rm) {
      if (!state.rounds.hideCompleted) return false;
      const hoursSince = state.simHours - rm.inspectedAtHour;
      return hoursSince >= 0 && hoursSince < (state.rounds.hideDays * 24) && rm.status === "clean" && !rm.fault;
    }

    function jumpToNearestUnchecked() {
      const fc = state.rounds.activeFloor;
      const fl = FLOORS.find(x => x.code === fc);
      const currentNum = parseInt(state.selectedRoom, 10);
      const candidates = [];

      for (let i = 1; i <= fl.count; i++) {
        const code = String(parseInt(fc, 10) * 100 + i);
        const rm = state.rooms[code];
        if (!isRoomHiddenByCycle(rm)) {
          candidates.push({ code, dist: Math.abs(parseInt(code, 10) - currentNum) });
        }
      }

      if (!candidates.length) {
        showToast(`🎉 اكتمل فحص جميع غرف ${fl.name} لهذه الدورة (5 أيام)!`, "ok");
        return;
      }
      candidates.sort((a, b) => a.dist - b.dist);
      state.selectedRoom = candidates[0].code;
      renderRoundsView();
      showToast(`🎯 الانتقال لأقرب غرفة غير مفحوصة: غرفة ${state.selectedRoom}`);
    }

    function resetInspectionCycle() {
      Object.values(state.rooms).forEach(r => { r.inspectedAtHour = -999; });
      renderAll();
      showToast("🔄 بدأت دورة فحص ميدانية جديدة لجميع الغرف الـ 90");
    }

    function detectParetoHotspot() {
      const counts = {};
      Object.values(state.rooms).forEach(r => {
        if (r.fault) {
          const key = `${r.floor}|${r.fault.item}`;
          counts[key] = (counts[key] || []).concat(r.code);
        }
      });
      for (const [k, rms] of Object.entries(counts)) {
        if (rms.length >= 2) {
          const [fc, item] = k.split("|");
          const fl = FLOORS.find(x => x.code === fc);
          return { floor: fc, floorName: fl ? fl.name : fc, item, rooms: rms };
        }
      }
      return null;
    }

    function computeMetrics() {
      const all = Object.values(state.rooms);
      const viols = all.filter(r => r.status === "violation").length;
      const compliancePct = Math.round(((all.length - viols) / all.length) * 100);
      const regCount = all.filter(r => r.registered).length;

      let openFaults = 0;
      let slaBreaches = 0;
      let lateDays = 0;
      all.forEach(r => {
        if (r.fault) {
          openFaults += 1;
          if (r.fault.hoursOpen > state.contract.slaHours) {
            slaBreaches += 1;
            lateDays += Math.ceil((r.fault.hoursOpen - state.contract.slaHours) / 24);
          }
        }
      });
      const deduction = Math.min(state.contract.monthlyCap, lateDays * state.contract.penaltyPerDay);
      const totalEndings = Math.max(1, state.peakMoments + state.painMoments);
      const peakEndPct = Math.round((state.peakMoments / totalEndings) * 100);

      return { compliancePct, regCount, openFaults, slaBreaches, deduction, peakEndPct };
    }

    // =========================================================================
    // دوال العرض للوحدات الأربع
    // =========================================================================
    function setView(v) {
      state.view = v;
      document.querySelectorAll(".lens-view").forEach(el => el.classList.add("hidden"));
      document.getElementById(`view-${v}`).classList.remove("hidden");
      document.querySelectorAll(".view-tab").forEach(btn => {
        btn.classList.remove("border-2", "border-emerald-400", "bg-emerald-500/20", "text-white");
        btn.classList.add("border", "border-white/15", "bg-[#0f172a]", "text-slate-300");
      });
      const activeBtn = document.getElementById(`tab-btn-${v}`);
      activeBtn.classList.remove("border", "border-white/15", "bg-[#0f172a]", "text-slate-300");
      activeBtn.classList.add("border-2", "border-emerald-400", "bg-emerald-500/20", "text-white");
      renderAll();
    }

    function renderTwinView() {
      const hotspot = detectParetoHotspot();
      const bContainer = document.getElementById("building-twin-container");

      bContainer.innerHTML = FLOORS.map(f => {
        const floorRooms = [];
        for (let i = 1; i <= f.count; i++) {
          floorRooms.push(state.rooms[String(parseInt(f.code, 10) * 100 + i)]);
        }
        const streak = state.floorStreaks[f.code] || 0;
        const badge = streak >= 21 ? "🥇" : (streak >= 14 ? "🥈" : "🔥");
        const isHotFloor = hotspot && hotspot.floor === f.code;

        return `
          <div class="rounded-2xl border ${isHotFloor ? "border-rose-400 bg-rose-950/20" : "border-white/10 bg-[#090e1a]"} p-2">
            <div class="flex justify-between items-center mb-1.5 text-[11px] font-black">
              <span class="text-slate-200">${f.name} (${f.short}) ${isHotFloor ? '<span class="text-rose-300 animate-pulse">⚠️ بؤرة باريتو</span>' : ""}</span>
              <span class="text-amber-300">${badge} سلسلة الالتزام: ${streak} يوم</span>
            </div>
            <div class="grid grid-cols-7 sm:grid-cols-10 gap-1">
              ${floorRooms.map(r => {
                let cls = "bg-emerald-500/15 border-emerald-500/40 text-emerald-200";
                let icon = "";
                if (r.fault) {
                  const late = r.fault.hoursOpen > state.contract.slaHours;
                  cls = late ? "bg-rose-500/30 border-rose-400 text-white animate-pulse" : "bg-sky-500/25 border-sky-400 text-sky-100";
                  icon = state.policies.justiceShield ? "🛡️" : r.fault.emoji;
                } else if (r.status === "violation") {
                  cls = "bg-rose-500/25 border-rose-400 text-rose-200";
                  icon = "🚨";
                } else if (r.status === "cooking") {
                  cls = "bg-amber-500/25 border-amber-400 text-amber-200";
                  icon = "🍳";
                } else if (r.status === "basket") {
                  cls = "bg-teal-500/25 border-teal-400 text-teal-100";
                  icon = "📥";
                } else if (r.status === "locked") {
                  cls = "bg-slate-800 border-slate-600 text-slate-400";
                  icon = "🔒";
                }
                const selRing = r.code === state.selectedRoom ? "ring-2 ring-white scale-105" : "";
                return `<button onclick="selectRoom('${r.code}')" class="${cls} ${selRing} border rounded-lg py-1 text-[10px] font-black transition-all">${icon}${r.code}</button>`;
              }).join("")}
            </div>
          </div>
        `;
      }).join("");

      document.getElementById("pareto-live-banner").innerHTML = hotspot
        ? `<div class="bg-purple-950/60 border border-amber-400 rounded-xl p-2.5 text-xs flex flex-wrap justify-between items-center gap-2">
            <div><b class="text-amber-300">🔮 تنبيه باريتو الوقائي (80/20):</b> رُصدت ${hotspot.rooms.length} أعطال <b>${hotspot.item}</b> في <b>${hotspot.floorName}</b> (${hotspot.rooms.join("، ")}).</div>
            <button onclick="setView('governance'); generateReport('operator');" class="px-3 py-1 rounded-lg bg-amber-400 text-slate-950 font-black text-[11px]">📲 أرسل خطة المسح للمشغّل</button>
           </div>`
        : "";

      const rm = state.rooms[state.selectedRoom];
      const fl = FLOORS.find(x => x.code === rm.floor);
      const shieldActive = state.policies.justiceShield && Boolean(rm.fault);
      document.getElementById("selected-room-inspector").innerHTML = `
        <div class="flex justify-between items-center">
          <div>
            <div class="text-base font-black text-white">🚪 ملف غرفة ${rm.code} <span class="text-xs text-slate-400">(${fl ? fl.name : ""})</span></div>
            <div class="text-[11px] font-bold ${rm.registered ? "text-indigo-300" : "text-amber-300"}">
              ${rm.registered ? `🪪 بطاقة: ${rm.passport.passId} (${rm.passport.alias})` : "⚠️ غرفة غير مسجّلة رقمياً بعد"}
            </div>
          </div>
          ${shieldActive ? '<span class="bg-sky-500/20 border border-sky-400 text-sky-200 px-2 py-1 rounded-xl text-[10px] font-black">🛡️ محمية بالدرع</span>' : ""}
        </div>

        <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2 text-[11px] text-slate-300">
          ${rm.fault
            ? `🛠️ <b>عطل نشط:</b> ${rm.fault.item} (${rm.fault.hoursOpen}س — مرحلة ${rm.fault.stage}/4)`
            : `✅ <b>الحالة الإنشائية:</b> ${rm.status === "clean" ? "سليمة ومنضبطة" : rm.status === "cooking" ? "سخان مرصود" : rm.status === "basket" ? "تم التسليم في السبت" : rm.status === "locked" ? "مقفلة" : "مخالفة"}`}
        </div>

        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="roomAction('${rm.code}','clean')" class="py-2 rounded-xl bg-emerald-500/20 border border-emerald-400 text-emerald-200 font-black text-xs">🌟 اعتماد نظيفة</button>
          <button onclick="roomAction('${rm.code}','basket')" class="py-2 rounded-xl bg-teal-500/20 border border-teal-400 text-teal-200 font-black text-xs">📥 سبت المُسلّم</button>
          <button onclick="roomAction('${rm.code}','cooking')" class="py-2 rounded-xl bg-amber-500/20 border border-amber-400 text-amber-200 font-black text-xs">🍳 رصد سخان</button>
          <button onclick="roomAction('${rm.code}','violation')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">🚨 مخالفة</button>
        </div>

        <div class="grid grid-cols-3 gap-1.5">
          <button onclick="roomAction('${rm.code}','fault:المكيف')" class="py-1.5 rounded-xl bg-sky-500/15 border border-sky-400/50 text-sky-200 font-black text-[11px]">❄️ مكيف</button>
          <button onclick="roomAction('${rm.code}','fault:تهريب خفيف')" class="py-1.5 rounded-xl bg-sky-500/15 border border-sky-400/50 text-sky-200 font-black text-[11px]">💧 سباكة</button>
          <button onclick="roomAction('${rm.code}','fault:كهرباء / فيش')" class="py-1.5 rounded-xl bg-sky-500/15 border border-sky-400/50 text-sky-200 font-black text-[11px]">⚡ كهرباء</button>
        </div>

        ${rm.fault ? `<button onclick="roomAction('${rm.code}','advance_fault')" class="w-full py-2 rounded-xl bg-sky-500 text-slate-950 font-black text-xs">⏭️ تقدّم مرحلة الإصلاح (${rm.fault.stage}/4)</button>` : ""}
        <button onclick="setView('resident')" class="w-full py-2 rounded-xl bg-indigo-500/20 border border-indigo-400 text-indigo-200 font-black text-xs">📲 فتح شاشة جوال ساكن غرفة ${rm.code}</button>
      `;

      document.getElementById("event-count-badge").textContent = `${state.feed.length} حدث`;
      document.getElementById("live-feed-list").innerHTML = state.feed.length
        ? state.feed.map(ev => `<div class="bg-[#090e1a] border border-white/10 rounded-xl px-2.5 py-1.5 flex justify-between gap-2"><span class="text-slate-200">${ev.icon} ${ev.text}</span><span class="text-[10px] text-slate-500 shrink-0 font-mono">${ev.stamp}</span></div>`).join("")
        : `<div class="text-center text-slate-500 py-6">اضغط «▶️ محاكاة الزمن» لمشاهدة تفاعل السكان والفني تلقائياً</div>`;
    }

    function renderResidentView() {
      const sel = document.getElementById("res-room-select");
      if (sel && !sel.options.length) {
        Object.keys(state.rooms).sort().forEach(rc => {
          const opt = document.createElement("option");
          opt.value = rc;
          opt.textContent = `باب غرفة ${rc}`;
          sel.appendChild(opt);
        });
      }
      if (sel) sel.value = state.selectedRoom;

      const rm = state.rooms[state.selectedRoom];
      const fl = FLOORS.find(x => x.code === rm.floor);
      const lang = state.residentLang;

      const dict = {
        ar: {
          welcome: "مرحباً بك في بوابة غرفتك الذكية",
          checkinTitle: "🪪 التسجيل والاستلام السريع (30 ثانية — بدون كلمة مرور)",
          aliasPh: "لقبك الاختياري (مثال: أبو محمد)...",
          handoverSub: "افحص غرفتك لحظة الاستلام لحماية حقك:",
          ac: "❄️ التكييف سليم",
          pl: "💧 السباكة سليمة",
          el: "⚡ الكهرباء سليمة",
          cl: "🛏️ النظافة والأثاث",
          btnReg: "✨ إصدار بطاقة الغرفة الرقمية الآن",
          repAc: "❄️ بلاغ تكييف",
          repPl: "💧 بلاغ سباكة",
          repEl: "⚡ بلاغ كهرباء",
          basketBtn: "📥 وضعت السخان في سبت المُسلّم (?basket=1)",
          verifyBtn: "👍 أؤكد أن الإصلاح ضبط 100% (?verify=1)"
        },
        ur: {
          welcome: "آپ کے سمارٹ روم پورٹل میں خوش آمدید",
          checkinTitle: "🪪 تیز رجسٹریشن اور کمرہ چیک ان (30 سیکنڈ)",
          aliasPh: "آپ کا نام (اختیاری)...",
          handoverSub: "اپنے حق کے تحفظ کے لیے کمرے کی حالت چیک کریں:",
          ac: "❄️ اے سی ٹھیک ہے",
          pl: "💧 پانی / پلمبنگ ٹھیک ہے",
          el: "⚡ بجلی ٹھیک ہے",
          cl: "🛏️ صفائی اور فرنیچر",
          btnReg: "✨ ڈیجیٹل روم کارڈ حاصل کریں",
          repAc: "❄️ اے سی شکایت",
          repPl: "💧 پانی لیکج شکایت",
          repEl: "⚡ بجلی شکایت",
          basketBtn: "📥 ہیٹر ٹوکری میں رکھ دیا ہے (?basket=1)",
          verifyBtn: "👍 مرمت 100% مکمل ہو گئی ہے (?verify=1)"
        },
        en: {
          welcome: "Welcome to Your Smart Room Portal",
          checkinTitle: "🪪 30-Second Zero-Password Room Check-In",
          aliasPh: "Optional Nickname...",
          handoverSub: "Verify room condition on arrival (Handover Shield):",
          ac: "❄️ AC Working",
          pl: "💧 Plumbing OK",
          el: "⚡ Electricity OK",
          cl: "🛏️ Clean & Furnished",
          btnReg: "✨ Issue Digital Room Pass",
          repAc: "❄️ AC Issue",
          repPl: "💧 Plumbing Issue",
          repEl: "⚡ Power Issue",
          basketBtn: "📥 Heater Placed in Return Basket (?basket=1)",
          verifyBtn: "👍 Confirm Repair Completed (?verify=1)"
        }
      }[lang];

      const stages = ["1. استُلم", "2. وُجّه للفني", "3. جاري الإصلاح", "4. تأكيدك"];
      const stg = rm.fault ? rm.fault.stage : 0;

      document.getElementById("resident-mobile-screen").innerHTML = `
        <div class="bg-[#090e1a] border border-white/10 rounded-3xl p-4 space-y-3 text-center">
          <div>
            <div class="text-xs text-slate-400">${dict.welcome}</div>
            <div class="text-4xl font-black text-white mt-0.5">${rm.code}</div>
            <div class="text-xs text-emerald-300 font-bold">${fl ? fl.name + " • " + fl.urdu : ""}</div>
          </div>

          ${!rm.registered ? `
            <div class="bg-indigo-950/50 border border-indigo-400/50 rounded-2xl p-3 text-right space-y-2.5">
              <div class="text-xs font-black text-indigo-200 text-center">${dict.checkinTitle}</div>
              <input id="checkin-alias" type="text" maxlength="24" placeholder="${dict.aliasPh}"
                     class="w-full bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white text-center placeholder-slate-400" />
              <div class="text-[11px] font-bold text-slate-300">${dict.handoverSub}</div>
              <div class="grid grid-cols-2 gap-1.5 text-xs font-bold">
                <label class="flex items-center gap-1.5 bg-[#161f30] p-2 rounded-xl cursor-pointer">
                  <input type="checkbox" id="chk-handover-ac" checked /> <span>${dict.ac}</span>
                </label>
                <label class="flex items-center gap-1.5 bg-[#161f30] p-2 rounded-xl cursor-pointer">
                  <input type="checkbox" id="chk-handover-pl" checked /> <span>${dict.pl}</span>
                </label>
                <label class="flex items-center gap-1.5 bg-[#161f30] p-2 rounded-xl cursor-pointer">
                  <input type="checkbox" id="chk-handover-el" checked /> <span>${dict.el}</span>
                </label>
                <label class="flex items-center gap-1.5 bg-[#161f30] p-2 rounded-xl cursor-pointer">
                  <input type="checkbox" id="chk-handover-cl" checked /> <span>${dict.cl}</span>
                </label>
              </div>
              <button onclick="submitSmartCheckIn()" class="w-full py-2.5 rounded-xl bg-indigo-500 hover:bg-indigo-400 text-white font-black text-xs shadow-lg">
                ${dict.btnReg}
              </button>
            </div>
          ` : `
            <div class="bg-emerald-500/10 border border-emerald-400/40 rounded-2xl p-2.5 text-xs flex justify-between items-center">
              <span class="text-emerald-200 font-black">🪪 مسجّل: ${rm.passport.alias}</span>
              <span class="font-mono text-amber-300 font-black">${rm.passport.passId}</span>
            </div>
          `}

          ${rm.fault ? `
            <div class="bg-sky-500/10 border border-sky-400/40 rounded-2xl p-2.5 space-y-2">
              <div class="text-xs font-black text-sky-200">👁️ متابعة بلاغك (${rm.fault.item}):</div>
              <div class="grid grid-cols-4 gap-1">
                ${stages.map((s, idx) => `<div class="text-[9px] font-black p-1 rounded-lg ${idx < stg ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-400"}">${s}</div>`).join("")}
              </div>
              ${stg === 4 ? `<button onclick="roomAction('${rm.code}','advance_fault')" class="w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">${dict.verifyBtn}</button>` : ""}
            </div>
          ` : ""}

          <div class="grid grid-cols-3 gap-1.5">
            <button onclick="roomAction('${rm.code}','fault:المكيف')" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${dict.repAc}</button>
            <button onclick="roomAction('${rm.code}','fault:تهريب خفيف')" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${dict.repPl}</button>
            <button onclick="roomAction('${rm.code}','fault:كهرباء / فيش')" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-100 font-black text-xs">${dict.repEl}</button>
          </div>

          <button onclick="roomAction('${rm.code}','basket')" class="w-full py-2.5 rounded-xl bg-amber-500 text-slate-950 font-black text-xs">
            ${dict.basketBtn}
          </button>
        </div>
      `;

      document.getElementById("digital-room-passport").innerHTML = `
        <div class="flex justify-between items-center">
          <h4 class="font-black text-xs sm:text-sm text-indigo-300">🪪 بطاقة الغرفة الرقمية (Digital Room Passport)</h4>
          <span class="text-[10px] px-2 py-0.5 rounded-lg font-black ${rm.registered ? "bg-emerald-500/20 text-emerald-300" : "bg-amber-500/20 text-amber-300"}">
            ${rm.registered ? "مفعّلة ✅" : "بانتظار الاستلام ⏳"}
          </span>
        </div>
        ${rm.registered ? `
          <div class="bg-[#090e1a] border border-white/10 rounded-xl p-3 text-xs space-y-1.5">
            <div class="flex justify-between"><span class="text-slate-400">رقم البطاقة الرقمية:</span><b class="font-mono text-amber-300">${rm.passport.passId}</b></div>
            <div class="flex justify-between"><span class="text-slate-400">الغرفة والدور:</span><b>غرفة ${rm.code} (${fl ? fl.name : ""})</b></div>
            <div class="flex justify-between"><span class="text-slate-400">اسم العرض الاختياري:</span><b>${rm.passport.alias}</b></div>
            <div class="flex justify-between"><span class="text-slate-400">حالة محضر الاستلام:</span><b class="text-emerald-300">${rm.passport.handoverNotes}</b></div>
          </div>
          <button onclick="state.rooms['${rm.code}'].registered=false; state.rooms['${rm.code}'].passport=null; renderAll();" class="w-full py-2 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-xs">
            🚪 محاكاة إخلاء طرف وتسليم الغرفة لساكن جديد
          </button>
        ` : `
          <div class="bg-[#090e1a] border border-white/10 rounded-xl p-3 text-xs text-slate-300 leading-relaxed">
            هذه الغرفة جاهزة للاستلام. استخدم شاشة الجوال المجاورة لمحاكاة مسح الساكن الجديد لملصق <b>NFC</b> على الباب وإصدار بطاقته في 30 ثانية.
          </div>
        `}
      `;
    }

    function renderRoundsView() {
      const tabsEl = document.getElementById("rounds-floor-tabs");
      tabsEl.innerHTML = FLOORS.map(f => {
        const active = state.rounds.activeFloor === f.code;
        return `<button onclick="state.rounds.activeFloor='${f.code}'; renderRoundsView();"
                        class="py-2 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500/20 text-white" : "border-white/15 bg-[#090e1a] text-slate-300"}">
                  ${f.name} (${f.short})
                </button>`;
      }).join("");

      const fc = state.rounds.activeFloor;
      const fl = FLOORS.find(x => x.code === fc);
      const floorRooms = [];
      for (let i = 1; i <= fl.count; i++) {
        floorRooms.push(state.rooms[String(parseInt(fc, 10) * 100 + i)]);
      }

      const hiddenCount = floorRooms.filter(isRoomHiddenByCycle).length;
      const unreturnedHeaters = floorRooms.filter(r => r.status === "cooking" || r.status === "violation").map(r => r.code);
      const lockedRooms = floorRooms.filter(r => r.status === "locked").map(r => r.code);

      document.getElementById("rounds-floor-summary").innerHTML = `
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
          <div class="bg-[#090e1a] border border-emerald-500/30 rounded-xl p-2">
            <span class="text-slate-400 block text-[10px]">✅ مفحوصة ومخفية (دورة 5 أيام)</span>
            <b class="text-emerald-300">${hiddenCount} / ${fl.count} غرفة</b>
          </div>
          <div class="bg-[#090e1a] border border-amber-500/30 rounded-xl p-2">
            <span class="text-slate-400 block text-[10px]">🔥 سخانات غير مسلّمة في ${fl.name}</span>
            <b class="text-amber-300">${unreturnedHeaters.length ? unreturnedHeaters.join("، ") : "لا يوجد (0)"}</b>
          </div>
          <div class="bg-[#090e1a] border border-slate-600 rounded-xl p-2">
            <span class="text-slate-400 block text-[10px]">🔒 غرف مقفلة أثناء الجولة</span>
            <b class="text-slate-200">${lockedRooms.length ? lockedRooms.join("، ") : "لا يوجد (0)"}</b>
          </div>
        </div>
      `;

      const rm = state.rooms[state.selectedRoom];
      document.getElementById("rounds-active-card").innerHTML = `
        <div class="bg-[#090e1a] border border-sky-400/40 rounded-2xl p-3 flex flex-wrap justify-between items-center gap-2">
          <div>
            <div class="text-sm font-black text-white">📍 الغرفة المحددة للفحص السريع: <span class="text-emerald-300">${rm.code}</span></div>
            <div class="text-[11px] text-slate-400">اضغط الإجراء لتوثيقه فوراً والانتقال للغرفة التالية</div>
          </div>
          <div class="flex flex-wrap gap-1.5">
            <button onclick="roomAction('${rm.code}','clean'); jumpToNearestUnchecked();" class="px-3 py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">🌟 نظيفة + التالي</button>
            <button onclick="roomAction('${rm.code}','locked'); jumpToNearestUnchecked();" class="px-3 py-2 rounded-xl bg-slate-700 text-white font-black text-xs">🔒 مقفلة + التالي</button>
            <button onclick="roomAction('${rm.code}','cooking');" class="px-3 py-2 rounded-xl bg-amber-500/20 border border-amber-400 text-amber-200 font-black text-xs">🍳 رصد سخان</button>
            <button onclick="roomAction('${rm.code}','fault:المكيف');" class="px-3 py-2 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-200 font-black text-xs">🛠️ بلاغ عطل</button>
          </div>
        </div>
      `;

      const visibleRooms = floorRooms.filter(r => !isRoomHiddenByCycle(r));
      document.getElementById("rounds-room-grid").innerHTML = visibleRooms.length
        ? visibleRooms.map(r => {
            const sel = r.code === state.selectedRoom ? "ring-2 ring-white" : "";
            const bg = r.status === "locked" ? "bg-slate-800 border-slate-600 text-slate-300"
              : (r.status === "cooking" || r.status === "violation" ? "bg-amber-500/25 border-amber-400 text-amber-200"
              : (r.fault ? "bg-sky-500/25 border-sky-400 text-sky-200" : "bg-[#161f30] border-white/15 text-white"));
            return `<button onclick="state.selectedRoom='${r.code}'; renderRoundsView();" class="${bg} ${sel} border rounded-xl py-2 font-black text-xs">${r.code}</button>`;
          }).join("")
        : `<div class="col-span-full text-center text-emerald-300 font-black text-xs py-4">🎉 تم فحص واعتماد جميع غرف ${fl.name} لهذه الدورة!</div>`;
    }

    function renderGovernanceView() {
      const switches = [
        ["justiceShield", "🛡️ درع العدالة (Poka-Yoke)", "يمنع مخالفة الغرف المتضررة من أعطال الصيانة"],
        ["basketReturn", "📥 سبت المُسلّم (?basket=1)", "يمنح الساكن خياراً كريماً لتسليم السخان طوعاً"],
        ["paretoPrevent", "🔮 الصيانة الوقائية (باريتو 80/20)", "يعالج أعطال الدور المتكررة في مسار واحد"],
        ["positiveStreaks", "🔥 سلاسل التزام الأدوار (5:1)", "يعزز السلوك الإيجابي بالأقران بدل التصعيد"]
      ];
      document.getElementById("policy-switches-list").innerHTML = switches.map(([k, title, desc]) => {
        const on = state.policies[k];
        return `
          <button onclick="state.policies.${k}=!state.policies.${k}; renderAll();"
                  class="w-full text-right rounded-2xl border p-2.5 ${on ? "border-emerald-400 bg-emerald-500/15" : "border-rose-400/50 bg-rose-950/20"}">
            <div class="flex justify-between items-center">
              <b class="text-xs text-white">${title}</b>
              <span class="text-xs font-black ${on ? "text-emerald-300" : "text-rose-300"}">${on ? "ON ✅" : "OFF ❌"}</span>
            </div>
            <div class="text-[11px] text-slate-400 mt-0.5">${desc}</div>
          </button>
        `;
      }).join("");

      const m = computeMetrics();
      document.getElementById("goodwill-governance-box").innerHTML = `
        <div class="flex justify-between items-center">
          <h4 class="font-black text-xs sm:text-sm text-teal-300">🤝 توازن التعاون وحوكمة المقاول</h4>
          <span class="bg-teal-500/20 border border-teal-400 text-teal-200 px-2 py-0.5 rounded-lg text-xs font-black">الودّ: ${state.goodwillScore}%</span>
        </div>
        <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2.5 text-xs text-slate-300 space-y-1">
          <div>• <b>الوكيل والموكل (SLA 48 ساعة):</b> الحسم اليومي <b>${state.contract.penaltyPerDay} ريال</b> بعد 48 ساعة + اشتراط تأكيد الساكن <code>?verify=1</code> يجعل الإصلاح الفوري الخيار الأربح للمقاول.</div>
          <div>• <b>توازن الودّ:</b> سبت المُسلّم + درع العدالة يحافظان على رضا الذات المتذكرة عند <b>${m.peakEndPct}%</b>.</div>
        </div>
      `;

      generateReport(state.selectedReport);
    }

    function generateReport(kind) {
      state.selectedReport = kind;
      const out = document.getElementById("wa-report-output");
      const m = computeMetrics();

      if (kind === "operator") {
        const faults = Object.values(state.rooms).filter(r => r.fault);
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*",
          "المشرف: *فارس العصيمي*",
          "────────────────────"
        ];
        faults.forEach(r => {
          const fl = FLOORS.find(x => x.code === r.floor);
          const meta = FAULT_TYPES.find(x => x.item === r.fault.item) || FAULT_TYPES[0];
          lines.push(`• ${meta.emoji} غرفة *${r.code}* (${fl ? fl.urdu : ""}) : *${r.fault.item}* (${meta.urdu}) — ✅ نعم | ❌ لا`);
        });
        if (!faults.length) lines.push("✅ لا توجد أعطال مفتوحة حالياً.");
        out.textContent = lines.join("\n");
      } else if (kind === "basem") {
        const cleanCodes = Object.values(state.rooms).filter(r => r.status === "clean" && !r.fault).map(r => Number(r.code)).sort((a, b) => a - b);
        out.textContent = [
          `سعادة *${state.contract.manager}* المحترم`,
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "📊 *ملخص التشغيل ومستخلص المقاول — سكن جامعة 3*",
          "────────────────────",
          `• نسبة التزام الغرف: *${m.compliancePct}%* | مؤشر الودّ والتعاون: *${state.goodwillScore}%*`,
          `• الغرف المسجّلة رقمياً عبر NFC: *${m.regCount} / 90 غرفة*`,
          `• الأعطال المفتوحة: *${m.openFaults}* (تجاوز +48 ساعة: *${m.slaBreaches}*)`,
          `• الحسم المستحق على المقاول: *${m.deduction} ريال*`,
          `• مؤشر رضا السكان (Peak-End): *${m.peakEndPct}%*`,
          `• عدد الغرف المنضبطة: *${cleanCodes.length} غرفة*`,
          "مقدّمه: *فارس العصيمي*"
        ].join("\n");
      } else {
        const heaters = Object.values(state.rooms).filter(r => r.status === "cooking" || r.status === "violation").map(r => r.code);
        const locked = Object.values(state.rooms).filter(r => r.status === "locked").map(r => r.code);
        const hidden = Object.values(state.rooms).filter(isRoomHiddenByCycle).length;
        out.textContent = [
          "🧭 *تقرير الجولة الميدانية — سكن جامعة 3*",
          "المشرف: *فارس العصيمي*",
          "────────────────────",
          `• الغرف المعتمدة في دورة الـ 5 أيام: *${hidden} / 90 غرفة*`,
          `• سخانات غير مسلّمة حالياً: *${heaters.length ? heaters.join("، ") : "لا يوجد"}*`,
          `• غرف مقفلة أثناء المرور: *${locked.length ? locked.join("، ") : "لا يوجد"}*`,
          `• نسبة الالتزام العامة: *${m.compliancePct}%*`
        ].join("\n");
      }
    }

    function copyReport() {
      const txt = document.getElementById("wa-report-output").textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(txt).catch(() => {});
      showToast("📋 تم نسخ التقرير للحافظة!");
    }

    function resetSimulation() {
      state.playing = false;
      clearInterval(simTimer);
      const btn = document.getElementById("btn-sim-play");
      btn.textContent = "▶️ محاكاة الزمن";
      btn.classList.remove("bg-amber-400");
      btn.classList.add("bg-emerald-500");
      state.simHours = 8;
      state.goodwillScore = 91;
      state.peakMoments = 18;
      state.painMoments = 2;
      state.complaintsCount = 1;
      state.feed = [];
      initRooms();
      renderAll();
      showToast("🔄 تمت إعادة ضبط منظومة الإسكان لليوم الأول");
    }

    function renderAll() {
      const day = Math.floor(state.simHours / 24) + 1;
      const hr = state.simHours % 24;
      const ampm = hr >= 12 ? "م" : "ص";
      const hr12 = hr % 12 === 0 ? 12 : hr % 12;
      document.getElementById("sim-clock-badge").textContent = `📅 اليوم ${day} • ${String(hr12).padStart(2, "0")}:00 ${ampm}`;

      const m = computeMetrics();
      document.getElementById("kpi-compliance").textContent = `${m.compliancePct}%`;
      document.getElementById("kpi-goodwill").textContent = `${state.goodwillScore}%`;
      document.getElementById("kpi-registered").textContent = `${m.regCount} / 90`;
      document.getElementById("kpi-repairs").textContent = `${m.openFaults} / ${m.slaBreaches}`;
      document.getElementById("kpi-deduction").textContent = `${m.deduction} ريال`;
      document.getElementById("kpi-peakend").textContent = `${m.peakEndPct}%`;

      if (state.view === "twin") renderTwinView();
      else if (state.view === "resident") renderResidentView();
      else if (state.view === "rounds") renderRoundsView();
      else if (state.view === "governance") renderGovernanceView();
    }

    initRooms();
    if (INIT_ROOM) {
      state.selectedRoom = INIT_ROOM;
      setView("resident");
    } else if (INIT_VIEW === "checkin" || INIT_VIEW === "basket" || INIT_VIEW === "verify") {
      setView("resident");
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
    .replace("__START__", START_VIEW)
)

if hasattr(st, "iframe"):
    st.iframe(PAGE, height=980)
else:
    components.html(PAGE, height=980, scrolling=True)
