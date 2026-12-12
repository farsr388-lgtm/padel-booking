import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# منظومة فارس العصيمي المتكاملة 2026 — الإصدار v15.0 (تفاعلي ومستقل بالكامل)
# التوأم الرقمي الحي + محرك نظريات الألعاب المرن + منصة المزاد التنازلي (لقطة | LAQTA)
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
    page_title="منظومة فارس العصيمي 2026 | التوأم الرقمي ونظريات الألعاب v15.0",
    page_icon="🌐",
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
    max-width: 1080px;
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
if _qp("maq") == "1":
    START_VIEW = "maq"
elif _qp("laqta") == "1":
    START_VIEW = "laqta"
elif _qp("basket") == "1":
    START_VIEW = "basket"
elif _qp("verify") == "1":
    START_VIEW = "verify"
else:
    START_VIEW = ""

try:
    _host = str(st.context.headers.get("Host", ""))
except Exception:
    _host = ""
APP_HOST = _host if re.fullmatch(r"[A-Za-z0-9.\-]{1,200}(:[0-9]{1,5})?", _host) else ""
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
  <title>منظومة فارس العصيمي 2026 | التوأم الرقمي ونظريات الألعاب v15.0</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: 'Cairo', -apple-system, BlinkMacSystemFont, sans-serif;
      background: radial-gradient(circle at 50% 0%, #0d162c 0%, #050811 65%);
      color: #f8fafc;
      margin: 0;
      padding: 0;
      overflow-x: hidden;
    }
    button:active { transform: scale(0.96); }
    input[type="range"] { accent-color: #2dd4bf; cursor: pointer; }
    .glass-panel {
      background: rgba(15, 23, 42, 0.85);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(56, 189, 248, 0.22);
    }
    @keyframes pulseRing {
      0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.45); }
      50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
    }
    .pulse-live { animation: pulseRing 2s infinite; }
    @keyframes goldGlow {
      0%, 100% { box-shadow: 0 0 18px rgba(245, 158, 11, 0.25); }
      50% { box-shadow: 0 0 30px rgba(245, 158, 11, 0.55); }
    }
    .laqta-card {
      background: radial-gradient(circle at top, #182238 0%, #0a0f1c 100%);
      border: 2px solid rgba(245, 158, 11, 0.6);
      animation: goldGlow 2.8s infinite;
    }
    #laqta-scratch-canvas {
      border-radius: 14px;
      touch-action: none;
      cursor: pointer;
    }
    .custom-scroll::-webkit-scrollbar { width: 5px; height: 5px; }
    .custom-scroll::-webkit-scrollbar-track { background: #090d16; }
    .custom-scroll::-webkit-scrollbar-thumb { background: #334155; border-radius: 6px; }
  </style>
</head>
<body class="min-h-screen pb-14">

  <div id="app" class="max-w-[1080px] mx-auto px-3 pt-3 space-y-3">

    <!-- =================================================================== -->
    <!-- 1. الشريط العلوي: محرك الزمن والمؤشرات الحية                        -->
    <!-- =================================================================== -->
    <header class="glass-panel rounded-3xl p-3 shadow-2xl space-y-2.5">
      <div class="flex flex-wrap justify-between items-center gap-2">
        <div class="flex items-center gap-2 flex-wrap">
          <span class="text-base sm:text-lg font-black text-white">🌐 التوأم الرقمي الحي <span class="text-[11px] bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2 py-0.5 rounded-full">v15.0</span></span>
          <span id="sim-clock-badge" class="bg-sky-500/20 border border-sky-400/50 text-sky-200 px-2.5 py-0.5 rounded-xl text-xs font-black">📅 اليوم 1 • 08:00 ص</span>
          <span class="bg-amber-500/20 border border-amber-400/50 text-amber-200 px-2.5 py-0.5 rounded-xl text-xs font-black">♟️ نظريات الألعاب الحرة + لقطة</span>
        </div>

        <!-- أزرار آلة الزمن -->
        <div class="flex items-center gap-1.5 flex-wrap">
          <button onclick="toggleSimPlay()" id="btn-sim-play" class="px-3 py-1.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs pulse-live">
            ▶️ تشغيل الزمن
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
          <button onclick="toggleSound()" id="btn-sound" class="px-2.5 py-1.5 rounded-xl bg-slate-800 border border-white/15 text-slate-300 font-black text-xs" title="المؤثرات الصوتية">
            🔊
          </button>
        </div>
      </div>

      <!-- شريط المؤشرات الحية الستة (تشمل مؤشر الودّ والتعاون) -->
      <div class="grid grid-cols-2 sm:grid-cols-6 gap-1.5 text-center">
        <div class="bg-[#090e1a] border border-emerald-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🏢 التزام السكان</div>
          <div id="kpi-compliance" class="text-sm sm:text-base font-black text-emerald-300">92%</div>
        </div>
        <div class="bg-[#090e1a] border border-teal-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🤝 مؤشر الودّ والتعاون</div>
          <div id="kpi-goodwill" class="text-sm sm:text-base font-black text-teal-300">90%</div>
        </div>
        <div class="bg-[#090e1a] border border-sky-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🛠️ أعطال مفتوحة / +48س</div>
          <div id="kpi-repairs" class="text-sm sm:text-base font-black text-sky-300">2 / 0</div>
        </div>
        <div class="bg-[#090e1a] border border-amber-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">💼 حسم المقاول المستحق</div>
          <div id="kpi-deduction" class="text-sm sm:text-base font-black text-amber-300">0 ريال</div>
        </div>
        <div class="bg-[#090e1a] border border-pink-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">💰 مَقسوم + التجزئة + لقطة</div>
          <div id="kpi-commerce" class="text-sm sm:text-base font-black text-pink-300">+0 ريال</div>
        </div>
        <div class="bg-[#090e1a] border border-purple-500/30 rounded-xl p-1.5">
          <div class="text-[10px] text-slate-400 font-bold">🧠 رضا الذات المتذكرة</div>
          <div id="kpi-peakend" class="text-sm sm:text-base font-black text-purple-300">88%</div>
        </div>
      </div>

      <!-- شريط الأثر اللحظي -->
      <div id="ripple-ticker" class="bg-[#070b14] border border-white/10 rounded-xl px-3 py-1.5 text-[11px] sm:text-xs font-bold text-slate-200 flex items-center gap-2">
        <span class="text-amber-400 font-black shrink-0">⚡ نبض النظام:</span>
        <span id="ripple-msg" class="truncate">محرك نظريات الألعاب الحر (v15.0) جاهز — عدّل أوزان الودّ ومعاملات المزاد الهولندي بحرية تامة!</span>
      </div>
    </header>

    <!-- =================================================================== -->
    <!-- 2. شريط التنقل بين العدسات الأربع                                   -->
    <!-- =================================================================== -->
    <nav class="grid grid-cols-2 sm:grid-cols-4 gap-2">
      <button onclick="setView('twin')" id="tab-btn-twin" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border-2 border-emerald-400 bg-emerald-500/20 text-white">
        🏙️ 1. التوأم المعماري الحي
      </button>
      <button onclick="setView('lab')" id="tab-btn-lab" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border border-white/15 bg-[#0f172a] text-slate-300">
        ♟️ 2. مختبر الألعاب وكانيمان
      </button>
      <button onclick="setView('commerce')" id="tab-btn-commerce" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border border-white/15 bg-[#0f172a] text-slate-300">
        💰 3. التجارة والمزاد (لقطة ⚡)
      </button>
      <button onclick="setView('ops')" id="tab-btn-ops" class="view-tab py-2.5 px-2 rounded-2xl font-black text-xs sm:text-sm border border-white/15 bg-[#0f172a] text-slate-300">
        📲 4. الميدان وواتساب وبوابة NFC
      </button>
    </nav>

    <div id="toast-box"></div>

    <!-- =================================================================== -->
    <!-- العدسة 1: التوأم المعماري الحي (90 غرفة + باريتو + درع العدالة)     -->
    <!-- =================================================================== -->
    <section id="view-twin" class="lens-view space-y-3">
      <div class="glass-panel rounded-2xl p-2.5 space-y-2">
        <div class="flex flex-wrap justify-between items-center gap-2">
          <span class="text-xs font-black text-amber-300">⚡ حقن سيناريو مفاجئ في المحاكاة (اختبر صلابة منظومتك):</span>
          <span class="text-[10px] text-slate-400">اضغط على أي غرفة في المبنى للتفاعل معها مباشرة</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-1.5">
          <button onclick="injectScenario('heatwave')" class="py-2 px-2 rounded-xl bg-rose-500/15 hover:bg-rose-500/25 border border-rose-400/50 text-rose-200 font-black text-xs">
            🌡️ موجة حر (أعطال تكييف)
          </button>
          <button onclick="injectScenario('plumbing_hotspot')" class="py-2 px-2 rounded-xl bg-sky-500/15 hover:bg-sky-500/25 border border-sky-400/50 text-sky-200 font-black text-xs">
            💧 بؤرة صوبر في الدور 2
          </button>
          <button onclick="injectScenario('cooking_wave')" class="py-2 px-2 rounded-xl bg-amber-500/15 hover:bg-amber-500/25 border border-amber-400/50 text-amber-200 font-black text-xs">
            🍳 موجة طبخ مسائية (6 غرف)
          </button>
          <button onclick="injectScenario('payday_boom')" class="py-2 px-2 rounded-xl bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-400/50 text-emerald-200 font-black text-xs">
            💸 موسم الرواتب (26–30)
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-8 glass-panel rounded-2xl p-3 space-y-2">
          <div class="flex flex-wrap justify-between items-center gap-2 text-xs font-black">
            <span class="text-sky-300">🏢 المجسم المعماري الحي — سكن جامعة 3 (90 غرفة)</span>
            <div class="flex flex-wrap gap-2 text-[10px]">
              <span class="text-emerald-300">🟢 نظيفة</span>
              <span class="text-amber-300">🍳 تطبخ</span>
              <span class="text-sky-300">🛡️ محمية بالدرع</span>
              <span class="text-rose-300">🚨 عطل/تأخر</span>
            </div>
          </div>

          <div id="building-twin-container" class="space-y-2"></div>
          <div id="pareto-live-banner"></div>
        </div>

        <div class="lg:col-span-4 space-y-3">
          <div id="selected-room-inspector" class="glass-panel rounded-2xl p-3 space-y-2"></div>

          <div class="glass-panel rounded-2xl p-3 space-y-2">
            <div class="flex justify-between items-center">
              <span class="text-xs font-black text-purple-300">📡 البث الحي لتفاعلات الوكلاء</span>
              <span id="event-count-badge" class="text-[10px] text-slate-400">0 حدث</span>
            </div>
            <div id="live-feed-list" class="max-h-64 overflow-y-auto custom-scroll space-y-1.5 text-[11px]"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- العدسة 2: مختبر نظريات الألعاب (مصفوفة الودّ الحرة + الوكيل/الموكل) -->
    <!-- =================================================================== -->
    <section id="view-lab" class="lens-view hidden space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-5 glass-panel rounded-2xl p-3 space-y-2.5">
          <h3 class="font-black text-sm text-amber-300">🎛️ مفاتيح هندسة السلوك والودّ (أوقف أي قاعدة وشاهد الأثر!)</h3>
          <p class="text-[11px] text-slate-300 leading-relaxed">
            جرّب إيقاف <b>درع العدالة</b> أو <b>سبت المُسلّم</b> ثم راقب تحول مصفوفة الألعاب من توازن التعاون إلى فخ الاحتكاك:
          </p>
          <div id="policy-switches-list" class="space-y-2"></div>
        </div>

        <div class="lg:col-span-7 glass-panel rounded-2xl p-3 space-y-2">
          <div class="flex justify-between items-center">
            <h3 class="font-black text-sm text-sky-300">📈 منحنى المحاكاة الزمنية (الالتزام vs الودّ vs الشكاوى vs الكاش)</h3>
            <span class="text-[10px] text-slate-400">يتحدث تلقائياً مع الزمن</span>
          </div>
          <div class="bg-[#060a12] border border-white/10 rounded-2xl p-2">
            <canvas id="sim-chart-canvas" class="w-full h-56"></canvas>
          </div>
          <div id="kahneman-diagnosis-box" class="bg-[#090e1a] border border-purple-400/40 rounded-xl p-2.5 text-xs leading-relaxed"></div>
        </div>
      </div>

      <!-- محركا نظريات الألعاب القابلان للضبط التفاعلي الحر -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-3">
        <div id="goodwill-matrix-box" class="glass-panel rounded-2xl p-3 space-y-2.5 border border-teal-400/40"></div>
        <div id="principal-agent-box" class="glass-panel rounded-2xl p-3 space-y-2.5 border border-amber-400/40"></div>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div id="availability-game-box" class="glass-panel rounded-2xl p-3 space-y-2"></div>
        <div id="regression-radar-box" class="glass-panel rounded-2xl p-3 space-y-2"></div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- العدسة 3: محاكي الاقتصاد المزدوج + المزاد الهولندي الحر (لقطة)     -->
    <!-- =================================================================== -->
    <section id="view-commerce" class="lens-view hidden space-y-3">

      <!-- البطاقة المبتكرة الكبرى: محرك المزاد الهولندي الحي + لوحة الضبط الحرة -->
      <div class="laqta-card rounded-3xl p-4 shadow-2xl space-y-3">
        <div class="flex flex-wrap justify-between items-center gap-2">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="bg-rose-500/20 border border-rose-400 text-rose-200 px-2.5 py-0.5 rounded-full text-xs font-black flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-rose-400 animate-ping"></span> مزاد هولندي حي (لقطة | LAQTA)
            </span>
            <span id="laqta-stock-badge" class="bg-amber-500/20 border border-amber-400 text-amber-200 px-2.5 py-0.5 rounded-full text-xs font-black">
              🔥 متبقي 5 من 5
            </span>
            <button onclick="toggleLaqtaAiBidders()" id="btn-laqta-ai" class="px-2.5 py-0.5 rounded-full bg-purple-600/30 border border-purple-400 text-purple-200 text-xs font-black">
              🤖 منافسون أذكياء: OFF
            </button>
            <button onclick="toggleLaqtaTuning()" id="btn-laqta-tune" class="px-2.5 py-0.5 rounded-full bg-sky-500/20 border border-sky-400 text-sky-200 text-xs font-black">
              🎛️ ضبط المعادلات والمنافسين
            </button>
          </div>

          <!-- أزرار التبديل السريع بين عروض لقطة -->
          <div class="flex flex-wrap gap-1.5">
            <button onclick="setLaqtaPreset('car')" class="px-2.5 py-1 rounded-xl bg-slate-800 hover:bg-amber-500 hover:text-slate-950 border border-white/15 text-xs font-black">
              🚗 حماية سيارة
            </button>
            <button onclick="setLaqtaPreset('padel')" class="px-2.5 py-1 rounded-xl bg-slate-800 hover:bg-amber-500 hover:text-slate-950 border border-white/15 text-xs font-black">
              🎾 مقعد بادل 99
            </button>
            <button onclick="setLaqtaPreset('perfume')" class="px-2.5 py-1 rounded-xl bg-slate-800 hover:bg-amber-500 hover:text-slate-950 border border-white/15 text-xs font-black">
              🧴 باقة عطور
            </button>
            <button onclick="resetLaqtaRound()" class="px-2.5 py-1 rounded-xl bg-sky-500/20 border border-sky-400 text-sky-200 text-xs font-black">
              🔄 جولة جديدة
            </button>
          </div>
        </div>

        <!-- لوحة الضبط الحرة القابلة للطي لمعادلات المزاد والمنافسين الافتراضيين -->
        <div id="laqta-tuning-panel" class="hidden bg-[#070b14] border border-sky-400/40 rounded-2xl p-3 space-y-2.5 text-xs"></div>

        <!-- شريط نظرية التوقف الأمثل (Optimal Stopping & Snatch Risk) -->
        <div id="laqta-game-telemetry" class="bg-[#080d19]/90 border border-purple-400/30 rounded-2xl px-3 py-2 grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs"></div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
          <!-- العمود الأيمن: حلقة السعر التنازلي الحي -->
          <div class="lg:col-span-6 bg-[#080d19]/90 border border-white/10 rounded-2xl p-3 text-center space-y-2.5">
            <div>
              <h3 id="laqta-title" class="text-base sm:text-lg font-black text-white">🚗 بكج حماية السيارة (4 قطع + كيس باللوجو)</h3>
              <p id="laqta-subtitle" class="text-xs text-slate-300">مقاومة الخدوش والحرارة — تسليم فوري الآن</p>
            </div>

            <div class="relative w-40 h-40 mx-auto flex items-center justify-center">
              <svg class="w-full h-full -rotate-90" viewBox="0 0 120 120">
                <circle cx="60" cy="60" r="52" stroke="#1e293b" stroke-width="8" fill="none" />
                <circle id="laqta-ring" cx="60" cy="60" r="52" stroke="#f59e0b" stroke-width="8"
                        stroke-dasharray="326.7" stroke-dashoffset="0" stroke-linecap="round" fill="none" />
              </svg>
              <div class="absolute inset-0 flex flex-col items-center justify-center">
                <span class="text-[10px] text-slate-400 font-bold">السعر الآن</span>
                <div class="flex items-baseline gap-1">
                  <span id="laqta-live-price" class="text-3xl sm:text-4xl font-black text-emerald-300">75</span>
                  <span class="text-xs font-black text-emerald-200">ريال</span>
                </div>
                <span id="laqta-anchor-price" class="text-[10px] text-slate-400 line-through">بدلاً من 90 ريال</span>
              </div>
            </div>

            <div id="laqta-tick-banner" class="text-xs font-extrabold text-amber-300 bg-amber-500/10 border border-amber-400/30 rounded-xl py-1.5 px-2">
              ⏳ ينزل 1 ريال بعد <span id="laqta-sec-left">15</span> ثانية... أو يخطفه غيرك!
            </div>

            <div class="flex gap-2">
              <input id="laqta-buyer-input" type="text" maxlength="25" placeholder="اسم المشتري (اختياري)..."
                     class="flex-1 bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white text-center placeholder-slate-400" />
              <button id="btn-laqta-lock" onclick="lockLaqtaDeal()"
                      class="px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black text-xs sm:text-sm whitespace-nowrap shadow-lg">
                ⚡ اثبت السعر واحجز!
              </button>
            </div>
          </div>

          <!-- العمود الأيسر: بطاقة امسح واربح (HTML5 Canvas) + سجل الفائزين -->
          <div class="lg:col-span-6 space-y-2.5">
            <div id="laqta-scratch-panel" class="bg-[#080d19]/90 border border-amber-400/40 rounded-2xl p-3 space-y-2 text-center">
              <div class="flex justify-between items-center text-xs font-black">
                <span class="text-amber-300">🪙 بطاقة «امسح واربح» التفاعلية (إصبع / ماوس)</span>
                <span id="laqta-profit-badge" class="text-emerald-300">أرباح لقطة: +0 ريال</span>
              </div>

              <div id="laqta-locked-header" class="text-xs text-slate-300 bg-white/5 rounded-xl py-1.5 px-2">
                اضغط <b>«⚡ اثبت السعر واحجز!»</b> لتثبيت السعر وتفعيل بطاقة الخدش الذهبية
              </div>

              <div class="relative w-full h-28 mx-auto rounded-2xl overflow-hidden border-2 border-amber-400/70 bg-[#161f30] flex items-center justify-center p-3">
                <div id="laqta-reward-content" class="text-center">
                  <div id="laqta-reward-title" class="text-sm font-black text-amber-200">🎁 جائزة مفاجئة بانتظارك!</div>
                  <div id="laqta-reward-sub" class="text-[11px] text-slate-300 mt-1">اثبت سعرك أولاً ثم امسح الطبقة الذهبية</div>
                </div>
                <canvas id="laqta-scratch-canvas" class="absolute inset-0 w-full h-full"></canvas>
              </div>

              <a id="laqta-wa-btn" href="#" target="_blank"
                 class="hidden block w-full py-3 rounded-xl bg-[#25D366] text-slate-950 font-black text-xs sm:text-sm shadow-lg no-underline">
                📲 إرسال الحجز والهدية عبر واتساب الآن
              </a>
            </div>

            <!-- سجل صفقات لقطة المقتنصة -->
            <div class="bg-[#080d19]/90 border border-white/10 rounded-2xl p-2.5">
              <div class="text-[11px] font-black text-slate-300 mb-1">🏆 سجل اللقطات المقتنصة (أنت + المنافسون):</div>
              <div id="laqta-claims-list" class="max-h-24 overflow-y-auto custom-scroll space-y-1 text-[11px] text-slate-400">
                <div>لم تُقتنص أي لقطة بعد — العداد ينزل الآن!</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- الصف الثاني: محاكي مَقسوم (لعبة صيد الأيل) + محاكي التجزئة (حماية السيارة) -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-3">
        <div class="glass-panel rounded-2xl p-3 space-y-2.5">
          <div class="flex justify-between items-center">
            <h3 class="font-black text-sm text-indigo-300">🧴 1. محاكي «مَقسوم» (لعبة التنسيق — صيد الأيل Stag Hunt)</h3>
            <span class="text-[10px] bg-emerald-500/20 text-emerald-300 px-2 py-0.5 rounded-lg font-black">نشط</span>
          </div>

          <div class="grid grid-cols-3 gap-2 text-xs font-bold">
            <div>
              <label class="text-slate-400 block text-[10px]">سعر المقعد (ريال)</label>
              <input id="sim-maq-price" type="number" value="44" min="33" max="66" onchange="updateCommerceConfig()" class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1.5 text-white font-black" />
            </div>
            <div>
              <label class="text-slate-400 block text-[10px]">تكلفة الباقة (4 قطع)</label>
              <input id="sim-maq-cost" type="number" value="132" min="80" max="200" onchange="updateCommerceConfig()" class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1.5 text-white font-black" />
            </div>
            <div>
              <label class="text-slate-400 block text-[10px]">صياغة الرسالة</label>
              <select id="sim-maq-frame" onchange="updateCommerceConfig()" class="w-full bg-[#161f30] border border-white/15 rounded-lg px-1.5 py-1.5 text-white font-black text-[11px]">
                <option value="loss">⏳ لا تخسر 22 ر</option>
                <option value="gain">🎁 وفّر 22 ر</option>
              </select>
            </div>
          </div>

          <div id="maq-live-visual" class="space-y-2"></div>

          <div class="grid grid-cols-3 gap-1.5">
            <button onclick="simMaqCustomerJoin()" class="py-2.5 rounded-xl bg-indigo-500 text-white font-black text-xs">
              ➕ دخول مشتري
            </button>
            <button onclick="simMaqLock15MinTimer()" class="py-2.5 rounded-xl bg-amber-500/20 border border-amber-400 text-amber-200 font-black text-xs">
              ⏳ مهلة 15د
            </button>
            <button onclick="simMaqCloseCycle()" class="py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
              🔐 إغلاق السلة
            </button>
          </div>
        </div>

        <div class="glass-panel rounded-2xl p-3 space-y-2.5">
          <div class="flex justify-between items-center">
            <h3 class="font-black text-sm text-amber-300">🚗 2. محاكي «حماية السيارة» (تجزئة — 10 بكجات)</h3>
            <span id="car-recovery-pill" class="text-[10px] bg-amber-500/20 text-amber-300 px-2 py-0.5 rounded-lg font-black">استرداد: 0%</span>
          </div>

          <div class="grid grid-cols-3 gap-2 text-xs font-bold">
            <div>
              <label class="text-slate-400 block text-[10px]">سعر البكج (4 قطع)</label>
              <input id="sim-car-price" type="number" value="60" min="35" max="100" onchange="updateCommerceConfig()" class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1.5 text-white font-black" />
            </div>
            <div>
              <label class="text-slate-400 block text-[10px]">رأس المال (مدفوع)</label>
              <input id="sim-car-cap" type="number" value="300" min="100" max="1000" onchange="updateCommerceConfig()" class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1.5 text-white font-black" />
            </div>
            <div>
              <label class="text-slate-400 block text-[10px]">نسبة فارس من الربح</label>
              <input id="sim-car-share" type="number" value="60" min="50" max="80" onchange="updateCommerceConfig()" class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1.5 text-white font-black" />
            </div>
          </div>

          <div id="car-live-visual" class="space-y-2"></div>

          <div class="grid grid-cols-3 gap-1.5">
            <button onclick="simCarSellPack()" class="py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
              🛍️ بيع بكج
            </button>
            <button onclick="simCarAddFuel(20)" class="py-2.5 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 font-black text-xs">
              ⛽ بنزين 20ر
            </button>
            <button onclick="simCarAddHour()" class="py-2.5 rounded-xl bg-sky-500/20 border border-sky-400/50 text-sky-200 font-black text-xs">
              ⏱️ +1 ساعة
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- العدسة 4: الميدان، بوابة NFC للساكن، وتقارير واتساب الحية           -->
    <!-- =================================================================== -->
    <section id="view-ops" class="lens-view hidden space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-5 glass-panel rounded-2xl p-3 space-y-2.5">
          <div class="flex justify-between items-center">
            <h3 class="font-black text-sm text-emerald-300">📱 محاكي جوال الساكن (NFC ?room=<span id="nfc-room-lbl">304</span>)</h3>
            <select id="nfc-room-select" onchange="state.selectedRoom=this.value; renderAll();" class="bg-[#161f30] border border-white/15 rounded-lg px-2 py-1 text-xs font-black text-white"></select>
          </div>
          <div id="nfc-portal-card"></div>
        </div>

        <div class="lg:col-span-7 glass-panel rounded-2xl p-3 space-y-2.5">
          <h3 class="font-black text-sm text-sky-300">📲 مركز التقارير التنفيذية وواتساب (من بيانات المحاكاة الحية)</h3>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <button onclick="generateReport('operator')" class="py-2.5 px-2 rounded-xl bg-purple-600/30 border border-purple-400 text-purple-100 font-black text-xs">
              👷 1. أمر عمل المشغّل (أوردو)
            </button>
            <button onclick="generateReport('basem')" class="py-2.5 px-2 rounded-xl bg-amber-600/30 border border-amber-400 text-amber-100 font-black text-xs">
              🏛️ 2. تقرير أستاذ باسم والحسميات
            </button>
            <button onclick="generateReport('partners')" class="py-2.5 px-2 rounded-xl bg-emerald-600/30 border border-emerald-400 text-emerald-100 font-black text-xs">
              💰 3. تصفية مَقسوم والتجزئة ولقطة
            </button>
          </div>
          <pre id="wa-report-output" class="bg-[#060a12] border border-white/10 rounded-xl p-3 text-xs text-slate-200 whitespace-pre-wrap font-sans leading-relaxed max-h-72 overflow-y-auto custom-scroll"></pre>
          <button onclick="copyReport()" class="w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
            📋 نسخ التقرير للحافظة
          </button>
        </div>
      </div>
    </section>

    <div id="gate-modal" class="hidden"></div>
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
      { item: "المكيف", emoji: "❄️", urdu: "اے سی ٹھیک کرنا ہے", prefix: "AC" },
      { item: "تهريب خفيف", emoji: "💧", urdu: "پانی لیکج / صوبر ٹھیک کرنا ہے", prefix: "PL" },
      { item: "كهرباء / فيش", emoji: "⚡", urdu: "بجلی / ساکٹ ٹھیک کرنا ہے", prefix: "EL" }
    ];

    const LAQTA_PRESETS = {
      car: {
        title: "🚗 بكج حماية السيارة (4 قطع + كيس باللوجو)",
        subtitle: "مقاومة الخدوش والحرارة — تسليم فوري الآن",
        startPrice: 75,
        floorPrice: 45,
        unitCost: 30,
        stepSar: 1,
        stepSec: 15,
        stock: 5
      },
      padel: {
        title: "🎾 مقعد بادل طارئ — قروب 99 (90 دقيقة)",
        subtitle: "ملعب مكيف جاهز — السعر ينزل حتى يكتمل العدد",
        startPrice: 45,
        floorPrice: 20,
        unitCost: 20,
        stepSar: 1,
        stepSec: 12,
        stock: 2
      },
      perfume: {
        title: "🧴 باقة عطور النخبة (عرض تشاركي سريع)",
        subtitle: "أصلي ومضمون — السعر ينزل كل 20 ثانية",
        startPrice: 65,
        floorPrice: 44,
        unitCost: 33,
        stepSar: 1,
        stepSec: 20,
        stock: 4
      }
    };

    const LAQTA_REWARDS = [
      { label: "🎁 قطعة حماية إضافية مجاناً مع طلبك!", weight: 45, prefix: "GIFT" },
      { label: "🤝 خصم 15 ريال لصديقك إذا حجز معك الآن!", weight: 35, prefix: "DUO" },
      { label: "⚡ تغليف فاخر + أولوية تسليم فورية!", weight: 15, prefix: "VIP" },
      { label: "🏆 الجائزة الكبرى: خصم 10 ريال إضافي على سعرك!", weight: 5, prefix: "JACK" }
    ];

    const INIT_ROOM = "__ROOM__";
    const INIT_VIEW = "__START__";
    const WA_PHONE = "966566261868";

    let state = {
      view: "twin",
      playing: false,
      speed: 1,
      soundOn: true,
      simHours: 8,
      selectedRoom: INIT_ROOM || "304",
      selectedReport: "basem",
      availGuess: "",
      gate: null,

      policies: {
        justiceShield: true,
        basketReturn: true,
        paretoPrevent: true,
        system2Gate: true,
        positiveStreaks: true
      },

      gameTheory: {
        R: 10,
        T: 14,
        P: -6,
        S: -3,
        dailyRecovery: 1.0,
        goodwillScore: 90,
        goodwillGestures: 3,

        avgRepairCost: 65,

        tuningOpen: false,
        alpha: 45,
        beta: 35,
        aiBiddersActive: false,
        lastUnitFairChance: true,
        lastAiEvalSec: 0,
        aiBidders: [
          { id: "impulsive", name: "🤖 المندفع (سعد)", dropPct: 15, probPct: 18 },
          { id: "balanced",  name: "🤖 المتوازن (نايف)", dropPct: 45, probPct: 28 },
          { id: "sniper",    name: "🤖 قناص اللقطات (راكان)", dropPct: 75, probPct: 45 }
        ],

        stagTimerBoost: false,
        maqWaitHours: 2
      },

      rooms: {},
      floorStreaks: { "1": 14, "2": 9, "3": 21, "4": 4, "5": 11, "6": 16 },
      floorViolations30d: { "1": 1, "2": 2, "3": 1, "4": 5, "5": 2, "6": 1 },

      assetFaults: { "AC-304": 1, "PL-404": 1, "PL-407": 1 },
      contract: { slaHours: 48, penaltyPerDay: 100, monthlyCap: 3000, manager: "أستاذ باسم السلمي" },

      peakMoments: 14,
      painMoments: 2,
      complaintsCount: 1,

      maqsoom: {
        title: "باقة العطور الفاخرة (عرض 2+2)",
        capacity: 4,
        bundleCost: 132,
        seatPrice: 44,
        retailPrice: 66,
        frame: "loss",
        seats: [
          { name: "خالد", paid: true },
          { name: "سعد", paid: true },
          { name: "أبو داحم", paid: false }
        ],
        completedCycles: 2,
        realizedProfit: 88
      },

      retail: {
        capital: 300,
        totalPacks: 10,
        packPrice: 60,
        farisSharePct: 60,
        soldPacks: 3,
        fuelSpent: 20,
        hoursSpent: 2
      },

      laqta: {
        preset: "car",
        title: LAQTA_PRESETS.car.title,
        subtitle: LAQTA_PRESETS.car.subtitle,
        startPrice: LAQTA_PRESETS.car.startPrice,
        floorPrice: LAQTA_PRESETS.car.floorPrice,
        unitCost: LAQTA_PRESETS.car.unitCost,
        stepSar: LAQTA_PRESETS.car.stepSar,
        stepSec: LAQTA_PRESETS.car.stepSec,
        stock: LAQTA_PRESETS.car.stock,
        claimed: 0,
        startTs: Date.now() / 1000,
        currentPrice: LAQTA_PRESETS.car.startPrice,
        realizedProfit: 0,
        claimsLog: []
      },

      historySeries: [
        { day: 1, compliance: 91, goodwill: 90, complaints: 2, cash: 268 }
      ],
      feed: []
    };

    function initRooms() {
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const code = String(parseInt(f.code, 10) * 100 + i);
          state.rooms[code] = {
            code,
            floor: f.code,
            status: "clean",
            fault: null,
            cleanDays: 2
          };
        }
      });
      state.rooms["102"].status = "cooking";
      state.rooms["304"].fault = { item: "المكيف", emoji: "❄️", hoursOpen: 6, stage: 2, repeat: 1 };
      state.rooms["404"].fault = { item: "تهريب خفيف", emoji: "💧", hoursOpen: 52, stage: 2, repeat: 1 };
      state.rooms["407"].fault = { item: "تهريب خفيف", emoji: "💧", hoursOpen: 10, stage: 3, repeat: 1 };
      state.rooms["205"].status = "locked";
    }

    function playTone(freq = 520, dur = 0.08, type = "sine") {
      if (!state.soundOn) return;
      try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = type;
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(0.05, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + dur);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + dur);
      } catch (e) {}
    }

    function toggleSound() {
      state.soundOn = !state.soundOn;
      document.getElementById("btn-sound").textContent = state.soundOn ? "🔊" : "🔇";
    }

    function pushFeed(icon, text, tone = "slate") {
      const day = Math.floor(state.simHours / 24) + 1;
      const hr = state.simHours % 24;
      const stamp = `ي${day} ${String(hr).padStart(2, "0")}:00`;
      state.feed.unshift({ icon, text, tone, stamp });
      if (state.feed.length > 40) state.feed.pop();
      document.getElementById("ripple-msg").textContent = `${icon} ${text}`;
    }

    function showToast(msg, kind = "ok") {
      const box = document.getElementById("toast-box");
      const cls = kind === "warn"
        ? "bg-amber-500/20 border-amber-400 text-amber-200"
        : (kind === "err" ? "bg-rose-500/20 border-rose-400 text-rose-200" : "bg-emerald-500/20 border-emerald-400 text-emerald-200");
      box.innerHTML = `<div class="${cls} border-2 rounded-2xl px-3 py-2 text-center font-black text-xs">${msg}</div>`;
      setTimeout(() => { if (box) box.innerHTML = ""; }, 3500);
    }

    function computeGameTheoryState() {
      const m = computeSimMetrics();
      const GT = state.gameTheory;

      const isNashOrderOk = (GT.T > GT.R) && (GT.R > GT.P) && (GT.P > GT.S);
      const isNashSumOk = (2 * GT.R) > (GT.T + GT.S);
      const isNashStable = isNashOrderOk && isNashSumOk;

      const supCoop = state.policies.justiceShield && state.policies.basketReturn;
      const resCoop = m.compliancePct >= 88 && GT.goodwillScore >= 70;
      let activeCell = "CC";
      let cellTitle = "توازن ناش التعاوني (ودّ وثقة متبادلة Win-Win)";

      if (supCoop && resCoop) {
        activeCell = "CC";
        cellTitle = isNashStable
          ? "توازن ناش التعاوني المستقر (ودّ وثقة متبادلة Win-Win)"
          : "تعاون نشط (تنبيه: الأوزان الحالية خارج شرط استقرار ناش)";
      } else if (supCoop && !resCoop) {
        activeCell = "CD";
        cellTitle = "تسامح كريم (Generous Tit-for-Tat) — احتواء بدون تصعيد";
      } else if (!supCoop && resCoop) {
        activeCell = "DC";
        cellTitle = "تشدد إداري رغم التزام السكان (خطر تآكل الودّ)";
      } else {
        activeCell = "DD";
        cellTitle = "فخ الاحتكاك والشكاوى (Lose-Lose Defect-Defect)";
      }

      const twoDayPenalty = state.contract.penaltyPerDay * 2;
      const isDominantRepair = GT.avgRepairCost < twoDayPenalty;
      const deterrenceRatio = (twoDayPenalty / Math.max(1, GT.avgRepairCost)).toFixed(1);

      const L = state.laqta;
      const left = Math.max(0, L.stock - L.claimed);
      const totalDrop = Math.max(1, L.startPrice - L.floorPrice);
      const currentDrop = Math.max(0, L.startPrice - L.currentPrice);
      const dropProgress = Math.min(1, currentDrop / totalDrop);
      const scarcityFactor = L.stock > 0 ? (1 - (left / L.stock)) : 1;
      const snatchRiskPct = left === 0
        ? 100
        : Math.min(95, Math.max(5, Math.round((GT.alpha * dropProgress) + (GT.beta * scarcityFactor) + (GT.aiBiddersActive ? 15 : 0) + 5)));
      const optimalStopPrice = Math.round(L.floorPrice + totalDrop * (0.30 + 0.25 * ((L.stock - left + 1) / Math.max(1, L.stock))));
      const avgClosedPrice = L.claimsLog.length
        ? Math.round(L.claimsLog.reduce((acc, c) => acc + c.price, 0) / L.claimsLog.length)
        : L.currentPrice;

      const maq = state.maqsoom;
      const paidCount = maq.seats.filter(s => s.paid).length;
      const unpaidCount = maq.seats.filter(s => !s.paid).length;
      const rawTrust = Math.round((paidCount / maq.capacity) * 85 + (GT.stagTimerBoost ? 18 : 0) + (maq.frame === "loss" ? 7 : 0) - (GT.maqWaitHours * 3));
      const stagTrustPct = Math.max(15, Math.min(99, rawTrust));

      return {
        goodwillScore: Math.max(10, Math.min(100, Math.round(GT.goodwillScore))),
        isNashStable,
        isNashOrderOk,
        isNashSumOk,
        activeCell,
        cellTitle,
        isDominantRepair,
        deterrenceRatio,
        twoDayPenalty,
        snatchRiskPct,
        optimalStopPrice,
        avgClosedPrice,
        stagTrustPct,
        paidCount,
        unpaidCount
      };
    }

    function updateGoodwillWeight(key, val) {
      const num = parseFloat(val);
      if (Number.isNaN(num)) return;
      state.gameTheory[key] = num;
      const lbl = document.getElementById(`gw-val-${key}`);
      if (lbl) lbl.textContent = (num > 0 ? `+${num}` : `${num}`) + (key === "dailyRecovery" ? "%" : "");
      updateGoodwillCardSummary();
    }

    function updateGoodwillCardSummary() {
      const GT = state.gameTheory;
      const gt = computeGameTheoryState();
      const statusEl = document.getElementById("gw-nash-status");
      if (statusEl) {
        statusEl.className = `rounded-xl p-2 text-[11px] font-bold border ${gt.isNashStable ? "border-emerald-400/50 bg-emerald-500/15 text-emerald-200" : "border-amber-400/50 bg-amber-500/15 text-amber-200"}`;
        statusEl.innerHTML = gt.isNashStable
          ? `✅ <b>توازن ناش التعاوني مستقر:</b> الترتيب (${GT.T} > ${GT.R} > ${GT.P} > ${GT.S}) وشرط المجموع (2R=${2 * GT.R} > T+S=${GT.T + GT.S}) محققان.`
          : `⚠️ <b>تنبيه رياضي:</b> لكي يظل الودّ خياراً مستقراً يجب أن يكون (T > R > P > S) و (2R=${2 * GT.R} > T+S=${GT.T + GT.S}).`;
      }
      const ccVal = document.getElementById("gw-cell-cc");
      if (ccVal) ccVal.textContent = `+${GT.R} / +${GT.R}`;
      const cdVal = document.getElementById("gw-cell-cd");
      if (cdVal) cdVal.textContent = `+${GT.T} / ${GT.S >= 0 ? "+" + GT.S : GT.S}`;
      const dcVal = document.getElementById("gw-cell-dc");
      if (dcVal) dcVal.textContent = `${GT.S >= 0 ? "+" + GT.S : GT.S} / +${GT.T}`;
      const ddVal = document.getElementById("gw-cell-dd");
      if (ddVal) ddVal.textContent = `${GT.P >= 0 ? "+" + GT.P : GT.P} / ${GT.P >= 0 ? "+" + GT.P : GT.P}`;
    }

    function resetGoodwillWeights() {
      Object.assign(state.gameTheory, { R: 10, T: 14, P: -6, S: -3, dailyRecovery: 1.0 });
      renderLabView();
      showToast("🔄 أُعيدت أوزان مصفوفة الودّ إلى التوازن الافتراضي");
    }

    function triggerGoodwillGesture() {
      const boost = Math.max(4, Math.round(state.gameTheory.R * 0.8));
      state.gameTheory.goodwillScore = Math.min(100, state.gameTheory.goodwillScore + boost);
      state.gameTheory.goodwillGestures += 1;
      state.peakMoments += 2;
      Object.keys(state.floorStreaks).forEach(fc => {
        state.floorStreaks[fc] += 1;
      });
      playTone(740, 0.1);
      pushFeed("🤝", `بادرة ودّ استباقية (Generous Tit-for-Tat): +${boost}% ثقة وتمديد سلاسل التزام الأدوار!`, "emerald");
      showToast(`🤝 ارتفع مؤشر الودّ والتعاون التبادلي بمقدار +${boost}%!`);
      renderAll();
    }

    function toggleLaqtaTuning() {
      state.gameTheory.tuningOpen = !state.gameTheory.tuningOpen;
      const panel = document.getElementById("laqta-tuning-panel");
      if (panel) {
        panel.classList.toggle("hidden", !state.gameTheory.tuningOpen);
        if (state.gameTheory.tuningOpen) renderLaqtaTuningPanel();
      }
    }

    function updateLaqtaFormulaParam(key, val) {
      const num = parseFloat(val);
      if (Number.isNaN(num)) return;
      state.gameTheory[key] = num;
      const lbl = document.getElementById(`lqt-param-${key}`);
      if (lbl) lbl.textContent = num;
      renderLaqtaTelemetry();
    }

    function updateAiBidderParam(idx, field, val) {
      const num = parseFloat(val);
      if (Number.isNaN(num) || !state.gameTheory.aiBidders[idx]) return;
      state.gameTheory.aiBidders[idx][field] = num;
      const lbl = document.getElementById(`ai-b-${idx}-${field}`);
      if (lbl) lbl.textContent = `${num}%`;
    }

    function renderLaqtaTuningPanel() {
      const panel = document.getElementById("laqta-tuning-panel");
      if (!panel) return;
      const GT = state.gameTheory;
      panel.innerHTML = `
        <div class="flex flex-wrap justify-between items-center gap-2 border-b border-white/10 pb-2">
          <span class="font-black text-sky-300">🎛️ لوحة الضبط الحرة لمعادلات المزاد الهولندي والمنافسين الأذكياء</span>
          <label class="flex items-center gap-1.5 cursor-pointer text-[11px] font-bold text-amber-200">
            <input type="checkbox" ${GT.lastUnitFairChance ? "checked" : ""}
                   onchange="state.gameTheory.lastUnitFairChance=this.checked;" />
            🛡️ حماية آخر قطعة (مهلة دورتين عند القاع للمستخدم)
          </label>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div class="bg-[#0b1120] border border-white/10 rounded-xl p-2 space-y-1">
            <div class="flex justify-between text-[11px]">
              <span class="text-slate-300">وزن هبوط السعر (α) في خطر الاقتناص</span>
              <b id="lqt-param-alpha" class="text-sky-300">${GT.alpha}</b>
            </div>
            <input type="range" min="10" max="70" step="1" value="${GT.alpha}"
                   oninput="updateLaqtaFormulaParam('alpha', this.value)" class="w-full" />
          </div>
          <div class="bg-[#0b1120] border border-white/10 rounded-xl p-2 space-y-1">
            <div class="flex justify-between text-[11px]">
              <span class="text-slate-300">وزن ندرة المخزون (β) في خطر الاقتناص</span>
              <b id="lqt-param-beta" class="text-amber-300">${GT.beta}</b>
            </div>
            <input type="range" min="10" max="70" step="1" value="${GT.beta}"
                   oninput="updateLaqtaFormulaParam('beta', this.value)" class="w-full" />
          </div>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
          ${GT.aiBidders.map((b, idx) => `
            <div class="bg-[#0b1120] border border-purple-400/25 rounded-xl p-2 space-y-1.5">
              <div class="font-black text-[11px] text-purple-200">${b.name}</div>
              <div>
                <div class="flex justify-between text-[10px] text-slate-400">
                  <span>عتبة الدخول (هبوط %)</span>
                  <b id="ai-b-${idx}-dropPct" class="text-white">${b.dropPct}%</b>
                </div>
                <input type="range" min="5" max="90" step="5" value="${b.dropPct}"
                       oninput="updateAiBidderParam(${idx}, 'dropPct', this.value)" class="w-full" />
              </div>
              <div>
                <div class="flex justify-between text-[10px] text-slate-400">
                  <span>احتمال الاقتناص %</span>
                  <b id="ai-b-${idx}-probPct" class="text-emerald-300">${b.probPct}%</b>
                </div>
                <input type="range" min="5" max="90" step="5" value="${b.probPct}"
                       oninput="updateAiBidderParam(${idx}, 'probPct', this.value)" class="w-full" />
              </div>
            </div>
          `).join("")}
        </div>
      `;
    }

    function toggleLaqtaAiBidders() {
      state.gameTheory.aiBiddersActive = !state.gameTheory.aiBiddersActive;
      const btn = document.getElementById("btn-laqta-ai");
      if (state.gameTheory.aiBiddersActive) {
        btn.textContent = "🤖 منافسون أذكياء: ON 🔥";
        btn.classList.remove("bg-purple-600/30", "text-purple-200");
        btn.classList.add("bg-purple-500", "text-slate-950");
        pushFeed("🤖", "تم تفعيل المنافسين الأذكياء في مزاد لقطة وفق عتباتك المضبوطة!", "purple");
      } else {
        btn.textContent = "🤖 منافسون أذكياء: OFF";
        btn.classList.remove("bg-purple-500", "text-slate-950");
        btn.classList.add("bg-purple-600/30", "text-purple-200");
      }
      renderCommerceView();
    }

    function simulateAiBidderSnatch(stepsElapsed) {
      const L = state.laqta;
      const GT = state.gameTheory;
      const left = L.stock - L.claimed;
      if (left <= 0) return;

      const totalDrop = Math.max(1, L.startPrice - L.floorPrice);
      const dropPctNow = ((L.startPrice - L.currentPrice) / totalDrop) * 100;

      if (GT.lastUnitFairChance && left === 1) {
        const stepsToFloor = Math.ceil(totalDrop / Math.max(1, L.stepSar));
        const stepsAtFloor = Math.max(0, stepsElapsed - stepsToFloor);
        if (stepsAtFloor < 2) return;
      }

      for (const bot of GT.aiBidders) {
        if (dropPctNow >= bot.dropPct) {
          const boost = left <= 2 ? 15 : 0;
          const perSecChance = Math.min(0.85, ((bot.probPct + boost) / 100) * 0.35);
          if (Math.random() < perSecChance) {
            const lockedPrice = L.currentPrice;
            const claimId = "AI-" + Math.random().toString(36).substring(2, 6).toUpperCase();
            const netGain = Math.max(0, lockedPrice - L.unitCost);
            L.claimed += 1;
            L.realizedProfit += netGain;
            L.claimsLog.unshift({
              buyer: bot.name,
              price: lockedPrice,
              claimId,
              reward: "⚡ اقتناص آلي سريع",
              code: claimId
            });
            playTone(390, 0.09, "triangle");
            pushFeed("🤖", `${bot.name} اقتنص لقطة عند ${lockedPrice} ريال! متبقي ${L.stock - L.claimed} قطع فقط`, "amber");
            renderAll();
            break;
          }
        }
      }
    }

    function simMaqLock15MinTimer() {
      state.gameTheory.stagTimerBoost = true;
      state.gameTheory.maqWaitHours = 0;
      const unpaid = state.maqsoom.seats.find(s => !s.paid);
      if (unpaid) {
        unpaid.paid = true;
        pushFeed("⏳", `مهلة 15 دقيقة حوّلت حجز «${unpaid.name}» إلى دفع مؤكد (توازن صيد الأيل)!`, "emerald");
        showToast(`✅ ${unpaid.name} أكمل الدفع بفضل مؤقت الـ 15 دقيقة!`);
      } else {
        pushFeed("⏳", "تفعيل مؤقت 15 دقيقة لرفع ثقة اكتمال سلة مَقسوم!", "sky");
      }
      playTone(680, 0.08);
      renderAll();
    }

    function updateLaqtaTick() {
      const L = state.laqta;
      const left = Math.max(0, L.stock - L.claimed);
      const priceEl = document.getElementById("laqta-live-price");
      const secEl = document.getElementById("laqta-sec-left");
      const ringEl = document.getElementById("laqta-ring");
      const tickEl = document.getElementById("laqta-tick-banner");
      const btnEl = document.getElementById("btn-laqta-lock");
      if (!priceEl) return;

      const nowSec = Date.now() / 1000;

      if (left <= 0) {
        priceEl.textContent = "نفدت";
        if (tickEl) tickEl.textContent = "🔒 انتهت الكمية في هذه الجولة — اضغط «🔄 جولة جديدة»";
        if (btnEl) {
          btnEl.disabled = true;
          btnEl.style.opacity = "0.4";
        }
        renderLaqtaTelemetry();
        return;
      }
      if (btnEl) {
        btnEl.disabled = false;
        btnEl.style.opacity = "1";
      }

      const elapsed = Math.max(0, nowSec - L.startTs);
      const steps = Math.floor(elapsed / L.stepSec);
      const raw = L.startPrice - (steps * L.stepSar);
      L.currentPrice = Math.max(L.floorPrice, raw);
      priceEl.textContent = L.currentPrice;

      if (L.currentPrice <= L.floorPrice) {
        if (tickEl) tickEl.textContent = "🔥 وصل السعر لأقل حد ممكن! احجز قبل نفاد الكمية";
        if (ringEl) ringEl.style.strokeDashoffset = "326.7";
      } else {
        const rem = L.stepSec - Math.floor(elapsed % L.stepSec);
        if (secEl) secEl.textContent = rem;
        const ratio = rem / L.stepSec;
        if (ringEl) ringEl.style.strokeDashoffset = (326.7 * (1 - ratio)).toFixed(1);
      }

      if (state.gameTheory.aiBiddersActive && Math.floor(nowSec) > state.gameTheory.lastAiEvalSec) {
        state.gameTheory.lastAiEvalSec = Math.floor(nowSec);
        simulateAiBidderSnatch(steps);
      }
      renderLaqtaTelemetry();
    }

    function renderLaqtaTelemetry() {
      const box = document.getElementById("laqta-game-telemetry");
      if (!box) return;
      const gt = computeGameTheoryState();
      const riskColor = gt.snatchRiskPct >= 70 ? "text-rose-300" : (gt.snatchRiskPct >= 40 ? "text-amber-300" : "text-emerald-300");
      box.innerHTML = `
        <div class="flex justify-between sm:justify-start items-center gap-1.5">
          <span class="text-slate-400">🎯 نقطة التوقف المثلى:</span>
          <b class="text-emerald-300">${gt.optimalStopPrice} ريال</b>
        </div>
        <div class="flex justify-between sm:justify-center items-center gap-1.5">
          <span class="text-slate-400">⚡ خطر اقتناص المنافسين:</span>
          <b class="${riskColor}">${gt.snatchRiskPct}%</b>
        </div>
        <div class="flex justify-between sm:justify-end items-center gap-1.5">
          <span class="text-slate-400">📊 متوسط سعر الإغلاق:</span>
          <b class="text-sky-300">${gt.avgClosedPrice} ريال</b>
        </div>
      `;
    }

    setInterval(updateLaqtaTick, 250);

    function setLaqtaPreset(key) {
      const p = LAQTA_PRESETS[key];
      if (!p) return;
      Object.assign(state.laqta, {
        preset: key,
        title: p.title,
        subtitle: p.subtitle,
        startPrice: p.startPrice,
        floorPrice: p.floorPrice,
        unitCost: p.unitCost,
        stepSar: p.stepSar,
        stepSec: p.stepSec,
        stock: p.stock,
        claimed: 0,
        startTs: Date.now() / 1000,
        currentPrice: p.startPrice
      });
      document.getElementById("laqta-wa-btn").classList.add("hidden");
      document.getElementById("laqta-locked-header").innerHTML =
        `اضغط <b>«⚡ اثبت السعر واحجز!»</b> لتثبيت السعر وتفعيل بطاقة الخدش الذهبية`;
      renderAll();
      coverLaqtaCanvasLocked();
    }

    function resetLaqtaRound() {
      state.laqta.claimed = 0;
      state.laqta.startTs = Date.now() / 1000;
      state.laqta.currentPrice = state.laqta.startPrice;
      document.getElementById("laqta-wa-btn").classList.add("hidden");
      document.getElementById("laqta-locked-header").innerHTML =
        `اضغط <b>«⚡ اثبت السعر واحجز!»</b> لتثبيت السعر وتفعيل بطاقة الخدش الذهبية`;
      renderAll();
      coverLaqtaCanvasLocked();
      showToast("🔄 بدأت جولة لقطة جديدة!");
    }

    function coverLaqtaCanvasLocked() {
      const canvas = document.getElementById("laqta-scratch-canvas");
      if (!canvas) return;
      const rect = canvas.parentElement.getBoundingClientRect();
      canvas.width = rect.width || 360;
      canvas.height = rect.height || 112;
      const ctx = canvas.getContext("2d");
      ctx.globalCompositeOperation = "source-over";
      ctx.fillStyle = "#1e293b";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "#fbbf24";
      ctx.font = "900 14px Cairo, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("🔒 اثبت سعرك أولاً لفتح بطاقة الخدش", canvas.width / 2, canvas.height / 2 + 5);
      canvas.onmousedown = null;
      canvas.onmousemove = null;
      canvas.ontouchstart = null;
      canvas.ontouchmove = null;
    }

    function pickLaqtaReward() {
      const totalW = LAQTA_REWARDS.reduce((a, r) => a + r.weight, 0);
      let r = Math.random() * totalW;
      for (const item of LAQTA_REWARDS) {
        if (r <= item.weight) {
          const code = item.prefix + "-" + Math.random().toString(36).substring(2, 6).toUpperCase();
          return { label: item.label, code };
        }
        r -= item.weight;
      }
      return { label: LAQTA_REWARDS[0].label, code: "GIFT-9900" };
    }

    function lockLaqtaDeal() {
      const L = state.laqta;
      if (L.claimed >= L.stock) {
        showToast("انتهت الكمية في هذه الجولة!", "warn");
        return;
      }
      const buyer = (document.getElementById("laqta-buyer-input").value || "عميل لقطة").trim();
      const lockedPrice = L.currentPrice;
      const claimId = "LQT-" + Math.random().toString(36).substring(2, 6).toUpperCase();
      const reward = pickLaqtaReward();
      const netGain = Math.max(0, lockedPrice - L.unitCost);

      L.claimed += 1;
      L.realizedProfit += netGain;
      L.claimsLog.unshift({ buyer, price: lockedPrice, claimId, reward: reward.label, code: reward.code });
      document.getElementById("laqta-buyer-input").value = "";

      document.getElementById("laqta-locked-header").innerHTML =
        `🎉 تم تثبيت السعر لـ <b>${buyer}</b>: <b class="text-emerald-300">${lockedPrice} ريال</b> (كود: <span class="font-mono text-amber-300">${claimId}</span>)`;
      document.getElementById("laqta-reward-title").textContent = reward.label;
      document.getElementById("laqta-reward-sub").textContent = `رمز الهدية: ${reward.code} — امسح الطبقة الذهبية الآن!`;

      const msg = [
        "⚡ *حجز فوري من منصة لقطة*",
        `• العرض: *${L.title}*`,
        `• المشتري: *${buyer}*`,
        `• السعر المثبّت: *${lockedPrice} ريال*`,
        `• كود الحجز: *${claimId}*`,
        `• الهدية: *${reward.label}* (${reward.code})`
      ].join("\n");

      const waBtn = document.getElementById("laqta-wa-btn");
      waBtn.href = `https://wa.me/${WA_PHONE}?text=${encodeURIComponent(msg)}`;
      waBtn.classList.remove("hidden");

      playTone(760, 0.12);
      pushFeed("⚡", `لقطة جديدة! ${buyer} ثبّت السعر عند ${lockedPrice} ريال (+${netGain} ريال ربح)`, "amber");
      renderAll();
      initLaqtaScratchCanvas();
    }

    function initLaqtaScratchCanvas() {
      const canvas = document.getElementById("laqta-scratch-canvas");
      if (!canvas) return;
      const rect = canvas.parentElement.getBoundingClientRect();
      canvas.width = rect.width || 360;
      canvas.height = rect.height || 112;
      const ctx = canvas.getContext("2d");

      const grad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
      grad.addColorStop(0, "#f59e0b");
      grad.addColorStop(0.5, "#fbbf24");
      grad.addColorStop(1, "#d97706");
      ctx.globalCompositeOperation = "source-over";
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.fillStyle = "#090d16";
      ctx.font = "900 15px Cairo, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("🪙 امسح هنا بإصبعك لكشف هديتك الفورية", canvas.width / 2, canvas.height / 2 + 5);

      let drawing = false;
      const scratch = (x, y) => {
        ctx.globalCompositeOperation = "destination-out";
        ctx.beginPath();
        ctx.arc(x, y, 22, 0, Math.PI * 2);
        ctx.fill();
      };
      const getPos = (e) => {
        const r = canvas.getBoundingClientRect();
        const t = e.touches ? e.touches[0] : e;
        return { x: t.clientX - r.left, y: t.clientY - r.top };
      };

      canvas.onmousedown = (e) => { drawing = true; const p = getPos(e); scratch(p.x, p.y); };
      canvas.onmousemove = (e) => { if (!drawing) return; const p = getPos(e); scratch(p.x, p.y); };
      window.onmouseup = () => { drawing = false; };

      canvas.ontouchstart = (e) => { drawing = true; const p = getPos(e); scratch(p.x, p.y); };
      canvas.ontouchmove = (e) => { if (!drawing) return; const p = getPos(e); scratch(p.x, p.y); };
      canvas.ontouchend = () => { drawing = false; };
    }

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
        btn.textContent = "▶️ تشغيل الزمن";
        btn.classList.remove("bg-amber-400");
        btn.classList.add("bg-emerald-500");
        clearInterval(simTimer);
      }
    }

    function cycleSimSpeed() {
      const speeds = [1, 4, 12];
      const idx = (speeds.indexOf(state.speed) + 1) % speeds.length;
      state.speed = speeds[idx];
      document.getElementById("btn-sim-speed").textContent = `⏩ ${state.speed}x`;
      if (state.playing) startLoop();
    }

    function startLoop() {
      clearInterval(simTimer);
      const ms = Math.max(220, Math.round(1100 / state.speed));
      simTimer = setInterval(() => stepSimHours(1), ms);
    }

    function stepSimHours(hoursToAdvance) {
      for (let h = 0; h < hoursToAdvance; h++) {
        tickOneHour();
      }
      renderAll();
    }

    function tickOneHour() {
      state.simHours += 1;
      const hourOfDay = state.simHours % 24;
      const dayNum = Math.floor(state.simHours / 24) + 1;
      const roomCodes = Object.keys(state.rooms);
      const GT = state.gameTheory;

      roomCodes.forEach(rc => {
        const rm = state.rooms[rc];
        if (rm.fault) {
          rm.fault.hoursOpen += 1;
          if (rm.fault.hoursOpen >= 2 && rm.fault.stage === 1) rm.fault.stage = 2;
          if (rm.fault.hoursOpen >= 8 && rm.fault.stage === 2) rm.fault.stage = 3;
          if (hourOfDay >= 9 && hourOfDay <= 18 && rm.fault.stage === 3 && Math.random() < 0.28) {
            rm.fault.stage = 4;
            pushFeed("🔧", `الفني أنهى إصلاح ${rm.fault.item} في ${rc} ⬅️ بانتظار تأكيد الساكن`, "sky");
          } else if (rm.fault.stage === 4 && Math.random() < 0.45) {
            const item = rm.fault.item;
            rm.fault = null;
            state.peakMoments += 1;
            GT.goodwillScore = Math.min(100, GT.goodwillScore + Math.max(0.5, GT.R * 0.1));
            playTone(660, 0.07);
            pushFeed("👍", `ساكن ${rc} أكد إصلاح ${item} (?verify=1) — إغلاق حلقة الجودة ورفع الودّ!`, "emerald");
          }
        }
      });

      if (hourOfDay >= 19 && hourOfDay <= 23 && Math.random() < 0.35) {
        const pick = roomCodes[Math.floor(Math.random() * roomCodes.length)];
        const rm = state.rooms[pick];
        if (rm.status === "clean" && !rm.fault) {
          rm.status = "cooking";
          pushFeed("🍳", `رصد استخدام سخان في غرفة ${pick}`, "amber");
        }
      }

      roomCodes.forEach(rc => {
        const rm = state.rooms[rc];
        if (rm.status === "cooking" && Math.random() < 0.32) {
          if (state.policies.basketReturn) {
            rm.status = "basket";
            state.peakMoments += 1;
            const delta = Math.max(0.5, (GT.T - GT.R) * 0.25);
            GT.goodwillScore = Math.min(100, GT.goodwillScore + delta);
            pushFeed("📥", `ساكن ${rc} وضع السخان طوعاً في «سبت المُسلّم» (?basket=1) — تسامح كريم (+${delta.toFixed(1)}%)!`, "emerald");
          } else {
            rm.status = "violation";
            state.floorStreaks[rm.floor] = 0;
            state.floorViolations30d[rm.floor] = (state.floorViolations30d[rm.floor] || 0) + 1;
            state.painMoments += 1;
            state.complaintsCount += 1;
            const penalty = Math.max(2, Math.abs(GT.P) * 0.8);
            GT.goodwillScore = Math.max(10, GT.goodwillScore - penalty);
            pushFeed("⚠️", `مخالفة سخان في ${rc} (فخ الاحتكاك: انخفض الودّ -${penalty.toFixed(1)}% وارتفعت الشكاوى)`, "rose");
          }
        }
      });

      if (state.policies.paretoPrevent && hourOfDay === 11) {
        const hotspot = detectParetoHotspot();
        if (hotspot) {
          hotspot.rooms.forEach(rc => {
            if (state.rooms[rc].fault) state.rooms[rc].fault.stage = 3;
          });
          pushFeed("🔮", `باريتو الوقائي: تجميع أعطال ${hotspot.item} في ${hotspot.floorName} بمسار فني واحد!`, "purple");
        }
      }

      if (state.maqsoom.seats.some(s => !s.paid)) {
        GT.maqWaitHours += 1;
      }

      if (hourOfDay === 0) {
        let cleanFloors = 0;
        Object.keys(state.floorStreaks).forEach(fc => {
          const hasViol = Object.values(state.rooms).some(r => r.floor === fc && r.status === "violation");
          if (!hasViol) {
            state.floorStreaks[fc] += 1;
            cleanFloors += 1;
          }
        });
        if (cleanFloors > 0 && GT.dailyRecovery > 0) {
          GT.goodwillScore = Math.min(100, GT.goodwillScore + (cleanFloors / 6) * GT.dailyRecovery);
        }

        Object.values(state.rooms).forEach(r => {
          if (r.status === "basket") r.status = "clean";
        });

        if (state.maqsoom.seats.length < state.maqsoom.capacity && Math.random() < 0.65) {
          const names = ["نايف", "تركي", "بندر", "عبدالله", "راكان", "زياد"];
          const nm = names[Math.floor(Math.random() * names.length)];
          state.maqsoom.seats.push({ name: nm, paid: true });
          if (state.maqsoom.seats.length === state.maqsoom.capacity) {
            const profit = (state.maqsoom.seatPrice * state.maqsoom.capacity) - state.maqsoom.bundleCost;
            state.maqsoom.realizedProfit += Math.max(0, profit);
            state.maqsoom.completedCycles += 1;
            state.maqsoom.seats = [];
            GT.maqWaitHours = 0;
            pushFeed("🧴", `اكتملت سلة مَقسوم 4/4 كاش! صافي ربح السلة +${profit} ريال`, "emerald");
          }
        }

        const metrics = computeSimMetrics();
        const gt = computeGameTheoryState();
        state.historySeries.push({
          day: dayNum,
          compliance: metrics.compliancePct,
          goodwill: gt.goodwillScore,
          complaints: state.complaintsCount,
          cash: metrics.totalNetCash
        });
        if (state.historySeries.length > 30) state.historySeries.shift();
      }
    }

    function injectScenario(type) {
      playTone(440, 0.09, "triangle");
      if (type === "heatwave") {
        ["302", "309", "504"].forEach(rc => {
          state.rooms[rc].fault = { item: "المكيف", emoji: "❄️", hoursOpen: 3, stage: 1, repeat: 1 };
          state.assetFaults[`AC-${rc}`] = (state.assetFaults[`AC-${rc}`] || 0) + 1;
        });
        pushFeed("🌡️", "موجة حر مفاجئة! 3 بلاغات تكييف جديدة — درع العدالة 🛡️ يفعّل الحماية تلقائياً", "rose");
      } else if (type === "plumbing_hotspot") {
        ["402", "411", "415"].forEach(rc => {
          state.rooms[rc].fault = { item: "تهريب خفيف", emoji: "💧", hoursOpen: 4, stage: 2, repeat: 1 };
          state.assetFaults[`PL-${rc}`] = (state.assetFaults[`PL-${rc}`] || 0) + 1;
        });
        pushFeed("💧", "بؤرة سباكة في الدور الثاني (402, 411, 415) — كاشف باريتو يوصي بمسح صوبر شامل!", "sky");
      } else if (type === "cooking_wave") {
        ["104", "202", "305", "408", "502", "601"].forEach(rc => {
          if (!state.rooms[rc].fault) state.rooms[rc].status = "cooking";
        });
        pushFeed("🍳", "موجة طبخ مسائية في 6 غرف — راقب استجابة السكان لسبت المُسلّم!", "amber");
      } else if (type === "payday_boom") {
        state.retail.soldPacks = Math.min(state.retail.totalPacks, state.retail.soldPacks + 2);
        state.maqsoom.completedCycles += 1;
        state.maqsoom.realizedProfit += Math.max(0, (state.maqsoom.seatPrice * 4) - state.maqsoom.bundleCost);
        pushFeed("💸", "موسم الرواتب (26–30): قفزة في مبيعات بكجات حماية السيارة وسلال مَقسوم!", "emerald");
      }
      renderAll();
    }

    function selectRoom(code) {
      state.selectedRoom = code;
      playTone(580, 0.04);
      renderAll();
    }

    function roomAction(code, action) {
      const rm = state.rooms[code];
      const GT = state.gameTheory;
      if (!rm) return;

      if (action === "clean") {
        rm.status = "clean";
        rm.fault = null;
        state.peakMoments += 1;
        GT.goodwillScore = Math.min(100, GT.goodwillScore + Math.max(0.5, GT.R * 0.15));
        playTone(720, 0.08);
        pushFeed("🌟", `غرفة ${code} نظيفة ومعتمدة`, "emerald");
      } else if (action === "cooking") {
        rm.status = "cooking";
        pushFeed("🍳", `غرفة ${code} تطبخ — بانتظار تسليم السخان في السبت`, "amber");
      } else if (action === "basket") {
        rm.status = "basket";
        state.peakMoments += 1;
        const boost = Math.max(1, GT.R * 0.2);
        GT.goodwillScore = Math.min(100, GT.goodwillScore + boost);
        playTone(680, 0.08);
        pushFeed("📥", `غرفة ${code} سلّمت السخان في السبت (?basket=1) — ودّ متبادل (+${boost.toFixed(1)}%)`, "emerald");
      } else if (action === "violation") {
        if (state.policies.justiceShield && rm.fault) {
          GT.goodwillScore = Math.min(100, GT.goodwillScore + 2);
          playTone(220, 0.14, "sawtooth");
          showToast(`🛡️ درع العدالة منع مخالفة غرفة ${code} لأن لديها عطل (${rm.fault.item}) لم يُصلح بعد!`, "warn");
          pushFeed("🛡️", `درع العدالة منع مخالفة ظالمة على غرفة ${code} (عطل ${rm.fault.item} مفتوح)`, "sky");
          renderAll();
          return;
        }
        rm.status = "violation";
        state.floorStreaks[rm.floor] = 0;
        state.floorViolations30d[rm.floor] = (state.floorViolations30d[rm.floor] || 0) + 1;
        state.painMoments += 1;
        state.complaintsCount += 1;
        const drop = Math.max(2, Math.abs(GT.S) * 1.2);
        GT.goodwillScore = Math.max(10, GT.goodwillScore - drop);
        playTone(260, 0.1);
        pushFeed("🚨", `تسجيل مخالفة على غرفة ${code} (انكسرت سلسلة الدور وانخفض الودّ -${drop.toFixed(1)}%)`, "rose");
      } else if (action.startsWith("fault:")) {
        const fItem = action.split(":")[1];
        const fMeta = FAULT_TYPES.find(x => x.item === fItem) || FAULT_TYPES[0];
        rm.fault = { item: fMeta.item, emoji: fMeta.emoji, hoursOpen: 1, stage: 1, repeat: 1 };
        const aid = `${fMeta.prefix}-${code}`;
        state.assetFaults[aid] = (state.assetFaults[aid] || 0) + 1;
        playTone(480, 0.07);
        pushFeed("🛠️", `بلاغ ${fMeta.item} في ${code} (الأصل ${aid}) — تفعيل درع العدالة 🛡️`, "sky");
      } else if (action === "advance_fault" && rm.fault) {
        if (rm.fault.stage < 4) {
          rm.fault.stage += 1;
          pushFeed("⚙️", `تحديث مرحلة ${rm.fault.item} في ${code} إلى المرحلة ${rm.fault.stage}/4`, "sky");
        } else {
          rm.fault = null;
          state.peakMoments += 1;
          GT.goodwillScore = Math.min(100, GT.goodwillScore + Math.max(1, GT.R * 0.2));
          playTone(760, 0.09);
          pushFeed("👍", `تأكيد الساكن وإغلاق بلاغ ${code} بنجاح!`, "emerald");
        }
      }
      renderAll();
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

    function computeSimMetrics() {
      const all = Object.values(state.rooms);
      const viols = all.filter(r => r.status === "violation").length;
      const compliancePct = Math.round(((all.length - viols) / all.length) * 100);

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

      const maqNet = state.maqsoom.realizedProfit;
      const carGross = state.retail.soldPacks * state.retail.packPrice;
      const carNet = carGross - state.retail.capital - state.retail.fuelSpent;
      const laqtaNet = state.laqta.realizedProfit;
      const totalNetCash = maqNet + Math.max(0, carNet) + laqtaNet;

      const totalEndings = Math.max(1, state.peakMoments + state.painMoments);
      const peakEndPct = Math.round((state.peakMoments / totalEndings) * 100);

      return { compliancePct, openFaults, slaBreaches, deduction, maqNet, carGross, carNet, laqtaNet, totalNetCash, peakEndPct };
    }

    function openSystem2Gate(title, checks, onConfirm) {
      if (!state.policies.system2Gate) {
        onConfirm();
        return;
      }
      state.gate = { title, checks, ok: checks.map(() => false), onConfirm };
      renderGateModal();
    }

    function renderGateModal() {
      const el = document.getElementById("gate-modal");
      const G = state.gate;
      if (!G) {
        el.classList.add("hidden");
        el.innerHTML = "";
        return;
      }
      const ready = G.ok.every(Boolean);
      el.classList.remove("hidden");
      el.innerHTML = `
        <div class="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-3">
          <div class="w-full max-w-md bg-[#0f172a] border-2 border-purple-400 rounded-3xl p-4 space-y-3 shadow-2xl">
            <div class="font-black text-base text-purple-200">🐢 بوابة التمهّل (النظام 2 لكانيمان): ${G.title}</div>
            <p class="text-xs text-slate-300">عقلك السريع اتخذ القرار. راجع هذه الحقائق الثلاث قبل التنفيذ:</p>
            <div class="space-y-1.5">
              ${G.checks.map((txt, i) => `
                <button onclick="state.gate.ok[${i}]=!state.gate.ok[${i}]; renderGateModal();"
                        class="w-full text-right rounded-xl border p-2.5 text-xs font-bold ${G.ok[i] ? "border-emerald-400 bg-emerald-500/15 text-emerald-100" : "border-white/15 bg-[#161f30] text-slate-200"}">
                  ${G.ok[i] ? "☑️" : "⬜"} ${txt}
                </button>
              `).join("")}
            </div>
            <div class="grid grid-cols-2 gap-2 pt-1">
              <button onclick="confirmSystem2Gate()" class="py-2.5 rounded-xl font-black text-xs ${ready ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-500"}">
                ✅ اعتماد وتنفيذ
              </button>
              <button onclick="state.gate=null; renderGateModal();" class="py-2.5 rounded-xl bg-rose-500/20 text-rose-200 font-black text-xs">
                ↩️ تراجع
              </button>
            </div>
          </div>
        </div>
      `;
    }

    function confirmSystem2Gate() {
      if (!state.gate || !state.gate.ok.every(Boolean)) {
        showToast("🧠 أكمل النقاط الثلاث لتفعيل القرار", "warn");
        return;
      }
      const fn = state.gate.onConfirm;
      state.gate = null;
      renderGateModal();
      fn();
    }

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
        const badge = streak >= 30 ? "🥇" : (streak >= 14 ? "🥈" : (streak >= 7 ? "🥉" : "🔥"));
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
            <button onclick="setView('ops'); generateReport('operator');" class="px-3 py-1 rounded-lg bg-amber-400 text-slate-950 font-black text-[11px]">📲 أرسل خطة المسح للفني</button>
           </div>`
        : "";

      const rm = state.rooms[state.selectedRoom];
      const fl = FLOORS.find(x => x.code === rm.floor);
      const shieldActive = state.policies.justiceShield && Boolean(rm.fault);
      document.getElementById("selected-room-inspector").innerHTML = `
        <div class="flex justify-between items-center">
          <div>
            <div class="text-base font-black text-white">🚪 غرفة ${rm.code} <span class="text-xs text-slate-400">(${fl ? fl.name : ""})</span></div>
            <div class="text-[11px] font-bold ${rm.fault ? "text-sky-300" : "text-emerald-300"}">
              ${rm.fault ? `${rm.fault.emoji} عطل ${rm.fault.item} (${rm.fault.hoursOpen}س — مرحلة ${rm.fault.stage}/4)` : `الحالة: ${rm.status === "clean" ? "🌟 نظيفة" : rm.status === "cooking" ? "🍳 يطبخ" : rm.status === "basket" ? "📥 في السبت" : rm.status === "violation" ? "🚨 مخالفة" : "🔒 مقفلة"}`}
            </div>
          </div>
          ${shieldActive ? '<span class="bg-sky-500/20 border border-sky-400 text-sky-200 px-2 py-1 rounded-xl text-[10px] font-black">🛡️ محمية بالدرع</span>' : ""}
        </div>

        <div class="grid grid-cols-2 gap-1.5 pt-1">
          <button onclick="roomAction('${rm.code}','clean')" class="py-2 rounded-xl bg-emerald-500/20 border border-emerald-400 text-emerald-200 font-black text-xs">🌟 نظيفة</button>
          <button onclick="roomAction('${rm.code}','basket')" class="py-2 rounded-xl bg-teal-500/20 border border-teal-400 text-teal-200 font-black text-xs">📥 سبت المُسلّم</button>
          <button onclick="roomAction('${rm.code}','cooking')" class="py-2 rounded-xl bg-amber-500/20 border border-amber-400 text-amber-200 font-black text-xs">🍳 يطبخ</button>
          <button onclick="roomAction('${rm.code}','violation')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">🚨 مخالفة</button>
        </div>

        <div class="grid grid-cols-3 gap-1.5">
          <button onclick="roomAction('${rm.code}','fault:المكيف')" class="py-1.5 rounded-xl bg-sky-500/15 border border-sky-400/50 text-sky-200 font-black text-[11px]">❄️ مكيف</button>
          <button onclick="roomAction('${rm.code}','fault:تهريب خفيف')" class="py-1.5 rounded-xl bg-sky-500/15 border border-sky-400/50 text-sky-200 font-black text-[11px]">💧 سباكة</button>
          <button onclick="roomAction('${rm.code}','fault:كهرباء / فيش')" class="py-1.5 rounded-xl bg-sky-500/15 border border-sky-400/50 text-sky-200 font-black text-[11px]">⚡ كهرباء</button>
        </div>

        ${rm.fault ? `<button onclick="roomAction('${rm.code}','advance_fault')" class="w-full py-2 rounded-xl bg-sky-500 text-slate-950 font-black text-xs">⏭️ تقدّم مرحلة الإصلاح (${rm.fault.stage}/4)</button>` : ""}
      `;

      document.getElementById("event-count-badge").textContent = `${state.feed.length} حدث`;
      document.getElementById("live-feed-list").innerHTML = state.feed.length
        ? state.feed.map(ev => `<div class="bg-[#090e1a] border border-white/10 rounded-xl px-2.5 py-1.5 flex justify-between gap-2"><span class="text-slate-200">${ev.icon} ${ev.text}</span><span class="text-[10px] text-slate-500 shrink-0 font-mono">${ev.stamp}</span></div>`).join("")
        : `<div class="text-center text-slate-500 py-6">اضغط «▶️ تشغيل الزمن» لمشاهدة تفاعل السكان والفني تلقائياً</div>`;
    }

    function renderLabView() {
      const switches = [
        ["justiceShield", "🛡️ درع العدالة (Poka-Yoke)", "يمنع مخالفة الغرف المتضررة من أعطال الصيانة"],
        ["basketReturn", "📥 سبت المُسلّم (?basket=1)", "يمنح الساكن خياراً كريماً لتسليم السخان طوعاً"],
        ["paretoPrevent", "🔮 الصيانة الوقائية (باريتو 80/20)", "يعالج أعطال الدور المتكررة في مسار واحد"],
        ["system2Gate", "🐢 بوابة التمهّل (النظام 2 لكانيمان)", "يستدعي التفكير البطيء قبل القرارات المالية المكلفة"],
        ["positiveStreaks", "🔥 سلاسل التزام الأدوار (5:1)", "يعزز السلوك الإيجابي بالأقران بدل التشهير"]
      ];
      document.getElementById("policy-switches-list").innerHTML = switches.map(([k, title, desc]) => {
        const on = state.policies[k];
        return `
          <button onclick="state.policies.${k}=!state.policies.${k}; renderAll();"
                  class="w-full text-right rounded-2xl border p-2.5 transition-all ${on ? "border-emerald-400 bg-emerald-500/15" : "border-rose-400/50 bg-rose-950/20"}">
            <div class="flex justify-between items-center">
              <b class="text-xs text-white">${title}</b>
              <span class="text-xs font-black ${on ? "text-emerald-300" : "text-rose-300"}">${on ? "ON ✅" : "OFF ❌"}</span>
            </div>
            <div class="text-[11px] text-slate-400 mt-0.5">${desc}</div>
          </button>
        `;
      }).join("");

      const m = computeSimMetrics();
      const GT = state.gameTheory;
      const gt = computeGameTheoryState();

      document.getElementById("kahneman-diagnosis-box").innerHTML = `
        <b class="text-purple-300">🧠 التشخيص السلوكي الحي (كانيمان + نظرية الألعاب):</b><br>
        • <b>الذات المتذكرة (Peak-End):</b> ${m.peakEndPct >= 80 ? `مرتفعة (${m.peakEndPct}%) بفضل إغلاق البلاغات بتأكيد الساكن وسبت المُسلّم.` : `منخفضة (${m.peakEndPct}%) — فعّل درع العدالة وسبت المُسلّم لتقليل اللحظات السلبية.`}<br>
        • <b>حالة التوازن الاستراتيجي:</b> ${gt.cellTitle} | <b>الشكاوى المتراكمة:</b> ${state.complaintsCount} شكوى.
      `;

      const cellClass = (code) => gt.activeCell === code
        ? "border-2 border-teal-400 bg-teal-500/20 text-white shadow-lg"
        : "border border-white/10 bg-[#090e1a] text-slate-400";

      document.getElementById("goodwill-matrix-box").innerHTML = `
        <div class="flex flex-wrap justify-between items-center gap-2">
          <h4 class="font-black text-xs sm:text-sm text-teal-300">🤝 مصفوفة الودّ وتوازن ناش الحرة (Generous Tit-for-Tat)</h4>
          <div class="flex items-center gap-1.5">
            <span class="bg-teal-500/20 border border-teal-400 text-teal-200 px-2 py-0.5 rounded-lg text-xs font-black">الودّ: ${gt.goodwillScore}%</span>
            <button onclick="resetGoodwillWeights()" class="px-2 py-0.5 rounded-lg bg-slate-800 border border-white/15 text-[10px] font-bold text-slate-300">↺ ضبط</button>
          </div>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-5 gap-1.5 text-[10px] bg-[#070b14] border border-white/10 rounded-xl p-2">
          <div>
            <div class="flex justify-between text-slate-300"><span>ودّ متبادل R</span><b id="gw-val-R" class="text-emerald-300">+${GT.R}</b></div>
            <input type="range" min="5" max="20" step="1" value="${GT.R}" oninput="updateGoodwillWeight('R', this.value)" class="w-full" />
          </div>
          <div>
            <div class="flex justify-between text-slate-300"><span>تسامح T</span><b id="gw-val-T" class="text-sky-300">+${GT.T}</b></div>
            <input type="range" min="6" max="25" step="1" value="${GT.T}" oninput="updateGoodwillWeight('T', this.value)" class="w-full" />
          </div>
          <div>
            <div class="flex justify-between text-slate-300"><span>احتكاك P</span><b id="gw-val-P" class="text-rose-300">${GT.P}</b></div>
            <input type="range" min="-15" max="0" step="1" value="${GT.P}" oninput="updateGoodwillWeight('P', this.value)" class="w-full" />
          </div>
          <div>
            <div class="flex justify-between text-slate-300"><span>تشدد S</span><b id="gw-val-S" class="text-amber-300">${GT.S}</b></div>
            <input type="range" min="-15" max="5" step="1" value="${GT.S}" oninput="updateGoodwillWeight('S', this.value)" class="w-full" />
          </div>
          <div class="col-span-2 sm:col-span-1">
            <div class="flex justify-between text-slate-300"><span>تعافي/يوم</span><b id="gw-val-dailyRecovery" class="text-teal-300">+${GT.dailyRecovery}%</b></div>
            <input type="range" min="0" max="5" step="0.5" value="${GT.dailyRecovery}" oninput="updateGoodwillWeight('dailyRecovery', this.value)" class="w-full" />
          </div>
        </div>

        <div id="gw-nash-status"></div>

        <div class="grid grid-cols-2 gap-1.5 text-[11px]">
          <div class="${cellClass('CC')} rounded-xl p-2">
            <div class="font-black text-emerald-300">🌟 ودّ متبادل (CC: سبت + درع)</div>
            <div>الساكن / المشرف: <b id="gw-cell-cc">+${GT.R} / +${GT.R}</b></div>
            <div class="text-[10px] opacity-80">توازن ناش التعاوني المستدام</div>
          </div>
          <div class="${cellClass('CD')} rounded-xl p-2">
            <div class="font-black text-sky-300">🕊️ تسامح كريم (CD: احتواء)</div>
            <div>الساكن / المشرف: <b id="gw-cell-cd">+${GT.T} / ${GT.S >= 0 ? "+" + GT.S : GT.S}</b></div>
            <div class="text-[10px] opacity-80">يمتص الغضب ويمنع الشكاوى</div>
          </div>
          <div class="${cellClass('DC')} rounded-xl p-2">
            <div class="font-black text-amber-300">⚡ تشدد إداري (DC)</div>
            <div>الساكن / المشرف: <b id="gw-cell-dc">${GT.S >= 0 ? "+" + GT.S : GT.S} / +${GT.T}</b></div>
            <div class="text-[10px] opacity-80">يستنزف رصيد الثقة تدريجياً</div>
          </div>
          <div class="${cellClass('DD')} rounded-xl p-2">
            <div class="font-black text-rose-300">🔥 فخ الاحتكاك (DD)</div>
            <div>الساكن / المشرف: <b id="gw-cell-dd">${GT.P} / ${GT.P}</b></div>
            <div class="text-[10px] opacity-80">خسارة للطرفين وتصعيد</div>
          </div>
        </div>
        <button onclick="triggerGoodwillGesture()" class="w-full py-2 rounded-xl bg-teal-500 hover:bg-teal-400 text-slate-950 font-black text-xs">
          🤝 إطلاق بادرة ودّ استباقية (+${Math.max(4, Math.round(GT.R * 0.8))}% ثقة وتعاون)
        </button>
      `;

      updateGoodwillCardSummary();

      document.getElementById("principal-agent-box").innerHTML = `
        <div class="flex flex-wrap justify-between items-center gap-2">
          <h4 class="font-black text-xs sm:text-sm text-amber-300">⚖️ الوكيل والموكل (ردع المقاول + إشارة ?verify=1)</h4>
          <span class="px-2 py-0.5 rounded-lg text-[10px] font-black ${gt.isDominantRepair ? "bg-emerald-500/20 border border-emerald-400 text-emerald-200" : "bg-rose-500/20 border border-rose-400 text-rose-200"}">
            ${gt.isDominantRepair ? "✅ الإصلاح الفوري استراتيجية مهيمنة" : "⚠️ خطر مماطلة المقاول"}
          </span>
        </div>
        <div class="grid grid-cols-2 gap-2 text-xs">
          <div>
            <label class="text-slate-400 block text-[10px]">حسم التأخير اليومي (ريال)</label>
            <input type="number" value="${state.contract.penaltyPerDay}" min="20" max="500"
                   onchange="state.contract.penaltyPerDay=Math.max(20, Number(this.value)||100); renderAll();"
                   class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1 text-white font-black" />
          </div>
          <div>
            <label class="text-slate-400 block text-[10px]">متوسط تكلفة الإصلاح على المقاول</label>
            <input type="number" value="${GT.avgRepairCost}" min="20" max="400"
                   onchange="state.gameTheory.avgRepairCost=Math.max(20, Number(this.value)||65); renderAll();"
                   class="w-full bg-[#161f30] border border-white/15 rounded-lg px-2 py-1 text-white font-black" />
          </div>
        </div>
        <div class="bg-[#090e1a] border border-white/10 rounded-xl p-2 text-[11px] text-slate-300 leading-relaxed">
          • <b>معادلة الردع:</b> حسم يومين تأخير (<b>${gt.twoDayPenalty} ريال</b>) يساوي <b>${gt.deterrenceRatio}x</b> تكلفة الإصلاح الفوري (<b>${GT.avgRepairCost} ريال</b>).<br>
          • <b>إشارة التحقق (?verify=1):</b> تمنع الإغلاق الصوري للبلاغات وتجعل الالتزام بالـ ${state.contract.slaHours} ساعة الخيار الأربح للمقاول.
        </div>
      `;

      const actualTop = Object.entries(state.floorViolations30d).sort((a, b) => b[1] - a[1])[0];
      const topFl = FLOORS.find(x => x.code === actualTop[0]);
      document.getElementById("availability-game-box").innerHTML = `
        <h4 class="font-black text-xs sm:text-sm text-pink-300">🎯 اختبار تحيز الإتاحة (Availability Heuristic)</h4>
        <p class="text-[11px] text-slate-300">بدون النظر للأرقام: أي دور برأيك سجل أكبر عدد مخالفات في آخر 30 يوماً؟</p>
        <div class="grid grid-cols-6 gap-1">
          ${FLOORS.slice().reverse().map(f => `<button onclick="state.availGuess='${f.code}'; renderLabView();" class="py-1.5 rounded-lg border font-black text-xs ${state.availGuess === f.code ? "border-pink-400 bg-pink-500/25 text-white" : "border-white/15 bg-[#161f30] text-slate-300"}">${f.short}</button>`).join("")}
        </div>
        ${state.availGuess ? `<div class="text-xs font-bold ${state.availGuess === actualTop[0] ? "text-emerald-300" : "text-amber-300"}">${state.availGuess === actualTop[0] ? `✅ صحيح! ${topFl.name} (${actualTop[1]} مخالفات).` : `⚠️ البيانات الفعلية تقول: ${topFl.name} (${actualTop[1]} مخالفات) — دماغك تذكر الحادثة الأحدث لا الإحصاء!`}</div>` : ""}
      `;

      document.getElementById("regression-radar-box").innerHTML = `
        <h4 class="font-black text-xs sm:text-sm text-sky-300">📉 قاعدة الانحدار نحو المتوسط (Regression to the Mean)</h4>
        <p class="text-[11px] text-slate-300 leading-relaxed">
          عندما يسجل دورٌ ما أسبوعاً شاذّاً (5 مخالفات دفعة واحدة)، فإن عودته للأسبوع التالي بـ 1 مخالفة هي <b>رجوع طبيعي للمتوسط الإحصائي</b> وليست بالضرورة نتيجة الصراخ أو العقاب. لذلك نعتمد <b>متوسط 30 يوماً</b> وسلاسل الالتزام التراكمية.
        </p>
        <div class="bg-[#090e1a] rounded-xl p-2 text-[11px] text-emerald-300 font-bold">
          🏆 الدور المتصدر حالياً: ${FLOORS.slice().sort((a, b) => state.floorStreaks[b.code] - state.floorStreaks[a.code])[0].name} (${Math.max(...Object.values(state.floorStreaks))} يوم نظيف)
        </div>
      `;

      drawSimChart();
    }

    function drawSimChart() {
      const canvas = document.getElementById("sim-chart-canvas");
      if (!canvas) return;
      const rect = canvas.parentElement.getBoundingClientRect();
      canvas.width = rect.width || 520;
      canvas.height = 210;
      const ctx = canvas.getContext("2d");
      const data = state.historySeries;

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const pad = 28;
      const w = canvas.width - pad * 2;
      const h = canvas.height - pad * 2;

      ctx.strokeStyle = "rgba(255,255,255,0.08)";
      ctx.lineWidth = 1;
      for (let i = 0; i <= 4; i++) {
        const y = pad + (h / 4) * i;
        ctx.beginPath();
        ctx.moveTo(pad, y);
        ctx.lineTo(pad + w, y);
        ctx.stroke();
      }

      if (data.length < 2) {
        ctx.fillStyle = "#94a3b8";
        ctx.font = "bold 12px Cairo, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("اضغط «⏭️ +6 ساعات» أو «▶️ تشغيل الزمن» لرسم منحنيات المحاكاة", canvas.width / 2, canvas.height / 2);
        return;
      }

      function plotLine(vals, maxV, color) {
        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        ctx.beginPath();
        vals.forEach((v, idx) => {
          const x = pad + (idx / (vals.length - 1)) * w;
          const y = pad + h - (Math.min(maxV, v) / maxV) * h;
          if (idx === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.stroke();
      }

      plotLine(data.map(d => d.compliance), 100, "#10b981");
      plotLine(data.map(d => d.goodwill || 90), 100, "#2dd4bf");
      plotLine(data.map(d => Math.min(100, d.complaints * 10)), 100, "#f43f5e");
      plotLine(data.map(d => Math.min(1000, d.cash)), 1000, "#38bdf8");

      ctx.font = "bold 11px Cairo, sans-serif";
      ctx.textAlign = "right";
      ctx.fillStyle = "#10b981"; ctx.fillText("● الالتزام %", canvas.width - 12, 16);
      ctx.fillStyle = "#2dd4bf"; ctx.fillText("● الودّ %", canvas.width - 90, 16);
      ctx.fillStyle = "#f43f5e"; ctx.fillText("● الشكاوى", canvas.width - 155, 16);
      ctx.fillStyle = "#38bdf8"; ctx.fillText("● الكاش", canvas.width - 225, 16);
    }

    function updateCommerceConfig() {
      const newP = Number(document.getElementById("sim-maq-price").value) || 44;
      const newC = Number(document.getElementById("sim-maq-cost").value) || 132;
      const newFrame = document.getElementById("sim-maq-frame").value;
      const carP = Number(document.getElementById("sim-car-price").value) || 60;
      const carCap = Number(document.getElementById("sim-car-cap").value) || 300;
      const carShare = Number(document.getElementById("sim-car-share").value) || 60;

      const applyAll = () => {
        state.maqsoom.seatPrice = newP;
        state.maqsoom.bundleCost = newC;
        state.maqsoom.frame = newFrame;
        state.retail.packPrice = carP;
        state.retail.capital = carCap;
        state.retail.farisSharePct = carShare;
        renderAll();
      };

      if (newP !== state.maqsoom.seatPrice) {
        openSystem2Gate(
          `تعديل سعر مقعد مَقسوم إلى ${newP} ريال`,
          [
            `هامش المساهمة للمقعد سيصبح ${(newP - (newC / 4)).toFixed(1)} ريال قبل التغليف`,
            `الخصم الحقيقي للعميل مقارنة بسعر المتجر (66 ريال) هو ${Math.round((1 - newP / 66) * 100)}%`,
            "تم التحقق من سعر المورد وتوفر الكمية اليوم"
          ],
          applyAll
        );
      } else {
        applyAll();
      }
    }

    function simMaqCustomerJoin() {
      const m = state.maqsoom;
      if (m.seats.length >= m.capacity) {
        showToast("السلة مكتملة 4/4! اضغط إغلاق السلة", "warn");
        return;
      }
      const names = ["أبو عصمت", "مجدي", "أبو داحم", "فيصل", "عمر"];
      m.seats.push({ name: names[m.seats.length % names.length], paid: true });
      playTone(620, 0.07);
      pushFeed("🧴", `انضم مشتري جديد لسلة مَقسوم (${m.seats.length}/${m.capacity})`, "indigo");
      renderAll();
    }

    function simMaqCloseCycle() {
      const m = state.maqsoom;
      if (m.seats.length < m.capacity) {
        showToast("⛔ حارس السيولة: ممنوع الطلب قبل اكتمال 4/4 مقاعد كاش!", "err");
        return;
      }
      openSystem2Gate(
        "إغلاق سلة مَقسوم واعتماد الطلب للمورد",
        [
          `تم تحصيل ${m.seatPrice * 4} ريال كاش بالكامل (نسبة السيولة >= 1)`,
          `المورد أكد توفر الباقة بتكلفة ${m.bundleCost} ريال`,
          "تم تخصيص حصة Profit First (الربح أولاً) قبل أي صرف"
        ],
        () => {
          const profit = (m.seatPrice * 4) - m.bundleCost;
          m.realizedProfit += Math.max(0, profit);
          m.completedCycles += 1;
          m.seats = [];
          state.gameTheory.stagTimerBoost = false;
          state.gameTheory.maqWaitHours = 0;
          playTone(780, 0.1);
          pushFeed("🔐", `أُغلقت سلة مَقسوم بنجاح! ربح الدورة +${profit} ريال`, "emerald");
          renderAll();
        }
      );
    }

    function simCarSellPack() {
      const r = state.retail;
      if (r.soldPacks >= r.totalPacks) {
        showToast("🎉 مبروك! تم بيع جميع البكجات الـ 10 بالكامل!", "ok");
        return;
      }
      r.soldPacks += 1;
      playTone(700, 0.08);
      pushFeed("🛍️", `بيع بكج حماية سيارة بـ ${r.packPrice} ريال (${r.soldPacks}/${r.totalPacks})`, "emerald");
      renderAll();
    }

    function simCarAddFuel(amt) {
      state.retail.fuelSpent += amt;
      pushFeed("⛽", `قُيّد مصروف بنزين ${amt} ريال على مشروع السيارة`, "rose");
      renderAll();
    }

    function simCarAddHour() {
      state.retail.hoursSpent += 1;
      pushFeed("⏱️", `أُضيفت ساعة عمل ميداني (الإجمالي ${state.retail.hoursSpent} ساعة)`, "sky");
      renderAll();
    }

    function renderCommerceView() {
      const L = state.laqta;
      const left = Math.max(0, L.stock - L.claimed);
      document.getElementById("laqta-stock-badge").textContent = `🔥 متبقي ${left} من ${L.stock}`;
      document.getElementById("laqta-title").textContent = L.title;
      document.getElementById("laqta-subtitle").textContent = L.subtitle;
      document.getElementById("laqta-anchor-price").textContent = `بدلاً من ${L.startPrice + 15} ريال`;
      document.getElementById("laqta-profit-badge").textContent = `أرباح لقطة: +${L.realizedProfit} ريال`;

      if (state.gameTheory.tuningOpen) {
        renderLaqtaTuningPanel();
      }

      const claimsEl = document.getElementById("laqta-claims-list");
      claimsEl.innerHTML = L.claimsLog.length
        ? L.claimsLog.map(c => `<div class="bg-[#111827] rounded-lg px-2 py-1 text-slate-200 flex justify-between"><span>✅ <b>${c.buyer}</b> (${c.price} ر) — ${c.reward}</span><span class="font-mono text-amber-300">${c.claimId}</span></div>`).join("")
        : `<div>لم تُقتنص أي لقطة بعد — العداد ينزل الآن!</div>`;

      updateLaqtaTick();

      const m = state.maqsoom;
      const gt = computeGameTheoryState();
      const unitCost = m.bundleCost / m.capacity;
      const unitMargin = m.seatPrice - unitCost;
      const discPct = Math.round((1 - m.seatPrice / m.retailPrice) * 100);
      const saveSar = m.retailPrice - m.seatPrice;
      const shareCopy = m.frame === "loss"
        ? `⏳ لا تخسر ${saveSar} ريال! باقي ${m.capacity - m.seats.length} مقاعد وتُغلق السلة بـ ${m.seatPrice} ريال بدل ${m.retailPrice}`
        : `🎁 وفّر ${saveSar} ريال (${discPct}%)! احجز مقعدك بـ ${m.seatPrice} ريال بدل ${m.retailPrice}`;

      document.getElementById("maq-live-visual").innerHTML = `
        <div class="bg-[#090e1a] border border-indigo-400/40 rounded-xl p-2.5 text-xs space-y-1.5">
          <div class="flex justify-between">
            <span>المقاعد: <b>${m.seats.length}/${m.capacity}</b> (مدفوع: ${gt.paidCount} | معلق: ${gt.unpaidCount})</span>
            <span>هامش المقعد: <b class="${unitMargin > 0 ? "text-emerald-300" : "text-rose-300"}">${unitMargin.toFixed(1)} ريال</b></span>
          </div>
          <div class="flex gap-1">
            ${Array.from({ length: m.capacity }, (_, i) => {
              const s = m.seats[i];
              const col = !s ? "bg-slate-700" : (s.paid ? "bg-emerald-400" : "bg-amber-400 animate-pulse");
              return `<div class="flex-1 h-2.5 rounded-full ${col}"></div>`;
            }).join("")}
          </div>
          <div class="flex justify-between items-center text-[11px] bg-indigo-950/60 border border-indigo-400/30 rounded-lg px-2 py-1">
            <span class="text-indigo-200">🦌 ثقة توازن صيد الأيل (Stag Hunt):</span>
            <b class="${gt.stagTrustPct >= 75 ? "text-emerald-300" : "text-amber-300"}">${gt.stagTrustPct}%</b>
          </div>
          <div class="text-[11px] text-amber-200 bg-amber-500/10 rounded-lg p-1.5">${shareCopy}</div>
          <div class="text-[11px] text-slate-300">السلال المكتملة: <b>${m.completedCycles}</b> | صافي الربح المحقق: <b class="text-emerald-300">${m.realizedProfit} ريال</b></div>
        </div>
      `;

      const r = state.retail;
      const gross = r.soldPacks * r.packPrice;
      const recPct = Math.min(100, Math.round((gross / r.capital) * 100));
      const netProfit = gross - r.capital - r.fuelSpent;
      const bePacks = Math.ceil(r.capital / r.packPrice);
      const hourly = r.hoursSpent > 0 ? (gross / r.hoursSpent).toFixed(1) : 0;
      const distributable = Math.max(0, netProfit);
      const farisProfit = Math.round(distributable * (r.farisSharePct / 100));
      const partnerProfit = distributable - farisProfit;

      document.getElementById("car-recovery-pill").textContent = `استرداد رأس المال: ${recPct}%`;
      document.getElementById("car-live-visual").innerHTML = `
        <div class="bg-[#090e1a] border border-amber-400/40 rounded-xl p-2.5 text-xs space-y-1.5">
          <div class="flex justify-between">
            <span>المباع: <b>${r.soldPacks}/${r.totalPacks} بكجات</b> (التعادل عند ${bePacks})</span>
            <span>العائد/ساعة: <b class="text-sky-300">${hourly} ريال</b></span>
          </div>
          <div class="w-full bg-slate-800 rounded-full h-2.5 overflow-hidden">
            <div class="bg-emerald-400 h-2.5" style="width:${recPct}%"></div>
          </div>
          <div class="grid grid-cols-2 gap-1 text-[11px] pt-1">
            <div>الكاش المحصّل: <b>${gross} ريال</b></div>
            <div>البنزين: <b class="text-rose-300">${r.fuelSpent} ريال</b></div>
            <div>صافي الربح: <b class="${netProfit >= 0 ? "text-emerald-300" : "text-amber-300"}">${netProfit >= 0 ? "+" + netProfit : netProfit} ريال</b></div>
            <div>تصفية الشريك (${100 - r.farisSharePct}%): <b class="text-emerald-300">${partnerProfit} ريال</b></div>
          </div>
        </div>
      `;
    }

    function renderOpsView() {
      const sel = document.getElementById("nfc-room-select");
      if (!sel.options.length) {
        Object.keys(state.rooms).sort().forEach(rc => {
          const opt = document.createElement("option");
          opt.value = rc;
          opt.textContent = `غرفة ${rc}`;
          sel.appendChild(opt);
        });
      }
      sel.value = state.selectedRoom;
      document.getElementById("nfc-room-lbl").textContent = state.selectedRoom;

      const rm = state.rooms[state.selectedRoom];
      const fl = FLOORS.find(x => x.code === rm.floor);
      const stg = rm.fault ? rm.fault.stage : 0;
      const stages = ["1. تم الاستلام", "2. وُجّه للفني", "3. جاري الإصلاح", "4. تأكيدك ?verify=1"];

      document.getElementById("nfc-portal-card").innerHTML = `
        <div class="bg-[#090e1a] border-2 border-emerald-400/50 rounded-3xl p-4 text-center space-y-3">
          <div>
            <div class="text-[11px] text-slate-400">مرحباً يا ساكن غرفة</div>
            <div class="text-4xl font-black text-white">${rm.code}</div>
            <div class="text-xs text-slate-400">${fl ? fl.name + " • " + fl.urdu : ""}</div>
          </div>

          ${rm.fault ? `
            <div class="bg-sky-500/10 border border-sky-400/40 rounded-2xl p-2.5 space-y-2">
              <div class="text-xs font-black text-sky-200">👁️ الشفافية التشغيلية لبلاغك (${rm.fault.item}):</div>
              <div class="grid grid-cols-4 gap-1">
                ${stages.map((s, idx) => `<div class="text-[9px] font-black p-1 rounded-lg ${idx < stg ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-400"}">${s}</div>`).join("")}
              </div>
              ${stg === 4 ? `<button onclick="roomAction('${rm.code}','advance_fault')" class="w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">👍 أؤكد أن الإصلاح ضبط 100%</button>` : ""}
            </div>
          ` : ""}

          <div class="grid grid-cols-1 gap-2">
            <button onclick="roomAction('${rm.code}','fault:المكيف')" class="py-3 rounded-2xl bg-sky-500 text-slate-950 font-black text-sm">🛠️ أبلّغ عن عطل (تكييف / سباكة)</button>
            <button onclick="roomAction('${rm.code}','basket')" class="py-3 rounded-2xl bg-amber-500 text-slate-950 font-black text-sm">🔥 حطيت السخان بالسبت (?basket=1)</button>
          </div>
          <div class="text-[10px] text-slate-500">🔐 بدون تسجيل دخول • لا نحفظ اسمك أو رقم جوالك (PDPL)</div>
        </div>
      `;

      generateReport(state.selectedReport);
    }

    function generateReport(kind) {
      state.selectedReport = kind;
      const out = document.getElementById("wa-report-output");
      const m = computeSimMetrics();
      const gt = computeGameTheoryState();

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
          `• نسبة التزام الغرف: *${m.compliancePct}%* | مؤشر الودّ والتعاون: *${gt.goodwillScore}%*`,
          `• الأعطال المفتوحة: *${m.openFaults}* (تجاوز +48 ساعة: *${m.slaBreaches}*)`,
          `• الحسم المستحق على المقاول: *${m.deduction} ريال* (معامل الردع ${gt.deterrenceRatio}x)`,
          `• مؤشر رضا السكان (Peak-End): *${m.peakEndPct}%*`,
          `• عدد الغرف النظيفة المنضبطة: *${cleanCodes.length} غرفة*`,
          "مقدّمه: *فارس العصيمي*"
        ].join("\n");
      } else {
        const r = state.retail;
        const gross = r.soldPacks * r.packPrice;
        const net = gross - r.capital - r.fuelSpent;
        const dist = Math.max(0, net);
        const farisP = Math.round(dist * (r.farisSharePct / 100));
        const partnerP = dist - farisP;
        out.textContent = [
          "💰 *التقرير المالي الموحد (مَقسوم + التجزئة + لقطة)*",
          "────────────────────",
          `⚡ *أولاً: مزاد لقطة الهولندي (LAQTA):*`,
          `• اللقطات المقتنصة: *${state.laqta.claimed}* | متوسط سعر الإغلاق: *${gt.avgClosedPrice} ريال* | صافي الربح: *+${state.laqta.realizedProfit} ريال*`,
          "",
          `🧴 *ثانياً: مَقسوم (توازن صيد الأيل ${gt.stagTrustPct}%):*`,
          `• السلال المكتملة: *${state.maqsoom.completedCycles}* | صافي الربح: *+${state.maqsoom.realizedProfit} ريال*`,
          "",
          `🚗 *ثالثاً: حماية السيارة (التجزئة — ${r.soldPacks}/${r.totalPacks} بكجات):*`,
          `• الكاش المحصّل: *${gross} ريال* | البنزين: *${r.fuelSpent} ريال*`,
          `• صافي الربح: *${net >= 0 ? "+" + net : net} ريال*`,
          `• يرجع لفارس (رأس المال + البنزين): *${Math.min(gross, r.capital + r.fuelSpent)} ريال*`,
          `• نصيب فارس من الربح (${r.farisSharePct}%): *${farisP} ريال*`,
          `• نصيب الشريك من الربح (${100 - r.farisSharePct}%): *${partnerP} ريال*`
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
      btn.textContent = "▶️ تشغيل الزمن";
      btn.classList.remove("bg-amber-400");
      btn.classList.add("bg-emerald-500");

      state.simHours = 8;
      state.peakMoments = 14;
      state.painMoments = 2;
      state.complaintsCount = 1;
      state.gameTheory.goodwillScore = 90;
      state.gameTheory.stagTimerBoost = false;
      state.gameTheory.maqWaitHours = 2;
      state.feed = [];
      state.historySeries = [{ day: 1, compliance: 91, goodwill: 90, complaints: 2, cash: 268 }];
      initRooms();
      renderAll();
      showToast("🔄 تمت إعادة ضبط التوأم الرقمي ومحرك نظريات الألعاب لليوم الأول");
    }

    function renderAll() {
      const day = Math.floor(state.simHours / 24) + 1;
      const hr = state.simHours % 24;
      const ampm = hr >= 12 ? "م" : "ص";
      const hr12 = hr % 12 === 0 ? 12 : hr % 12;
      document.getElementById("sim-clock-badge").textContent = `📅 اليوم ${day} • ${String(hr12).padStart(2, "0")}:00 ${ampm}`;

      const m = computeSimMetrics();
      const gt = computeGameTheoryState();
      document.getElementById("kpi-compliance").textContent = `${m.compliancePct}%`;
      document.getElementById("kpi-goodwill").textContent = `${gt.goodwillScore}%`;
      document.getElementById("kpi-repairs").textContent = `${m.openFaults} / ${m.slaBreaches}`;
      document.getElementById("kpi-deduction").textContent = `${m.deduction} ريال`;
      document.getElementById("kpi-commerce").textContent = `+${m.totalNetCash} ريال`;
      document.getElementById("kpi-peakend").textContent = `${m.peakEndPct}%`;

      if (state.view === "twin") renderTwinView();
      else if (state.view === "lab") renderLabView();
      else if (state.view === "commerce") {
        renderCommerceView();
        if (document.getElementById("laqta-wa-btn").classList.contains("hidden")) {
          coverLaqtaCanvasLocked();
        }
      }
      else if (state.view === "ops") renderOpsView();
    }

    initRooms();
    if (INIT_ROOM) {
      state.selectedRoom = INIT_ROOM;
      setView("ops");
    } else if (INIT_VIEW === "maq" || INIT_VIEW === "laqta") {
      setView("commerce");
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
