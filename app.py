import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# منظومة فارس العصيمي المتكاملة 2026 — الإصدار v15.0
# التوأم الرقمي الحي + محرك نظريات الألعاب (الودّ وتصميم الآليات) + منصة لقطة (LAQTA)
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
    """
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
""",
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
          <span class="bg-amber-500/20 border border-amber-400/50 text-amber-200 px-2.5 py-0.5 rounded-xl text-xs font-black">♟️ نظريات الألعاب + لقطة</span>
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
        <span id="ripple-msg" class="truncate">محرك نظريات الألعاب (v15.0) نشط — اختبر مصفوفة الودّ أو نافس المشترين الأذكياء في لقطة!</span>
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
    <!-- العدسة 2: مختبر نظريات الألعاب (الودّ + الوكيل/الموكل) وكانيمان      -->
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

      <!-- الصف الجديد: محركا نظريات الألعاب (مصفوفة الودّ + الوكيل والموكل) -->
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
    <!-- العدسة 3: محاكي الاقتصاد المزدوج + المزاد التنازلي (لقطة | LAQTA)   -->
    <!-- =================================================================== -->
    <section id="view-commerce" class="lens-view hidden space-y-3">

      <!-- البطاقة المبتكرة الكبرى: محرك المزاد الهولندي الحي + المنافسون الأذكياء + امسح واربح -->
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

    const AI_BIDDER_PROFILES = [
      { name: "🤖 منافس مندفع (سعد)", dropRatio: 0.18, probPerSec: 0.16 },
      { name: "🤖 منافس متوازن (نايف)", dropRatio: 0.48, probPerSec: 0.24 },
      { name: "🤖 قناص الأسعار (راكان)", dropRatio: 0.80, probPerSec: 0.35 }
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

      // محرك نظريات الألعاب (الإصدار v15.0)
      gameTheory: {
        goodwillScore: 90,
        goodwillGestures: 3,
        avgRepairCost: 65,
        aiBiddersActive: false,
        lastAiEvalSec: 0,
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

    // =========================================================================
    // محرك نظريات الألعاب (الودّ + الوكيل/الموكل + المزاد الهولندي + صيد الأيل)
    // =========================================================================
    function computeGameTheoryState() {
      const m = computeSimMetrics();
      const GT = state.gameTheory;

      // 1. مصفوفة الودّ وتوازن ناش التعاوني (Generous Tit-for-Tat)
      const supCoop = state.policies.justiceShield && state.policies.basketReturn;
      const resCoop = m.compliancePct >= 88 && GT.goodwillScore >= 70;
      let activeCell = "CC"; // Cooperate-Cooperate (Win-Win)
      let cellTitle = "توازن ناش التعاوني (ودّ وثقة متبادلة Win-Win)";
      let resPayoff = "+10";
      let supPayoff = "+10";

      if (supCoop && resCoop) {
        activeCell = "CC";
        cellTitle = "توازن ناش التعاوني (ودّ وثقة متبادلة Win-Win)";
        resPayoff = "+10";
        supPayoff = "+10";
      } else if (supCoop && !resCoop) {
        activeCell = "CD";
        cellTitle = "تسامح كريم (Generous Tit-for-Tat) — احتواء بدون تصعيد";
        resPayoff = "+6";
        supPayoff = "-2";
      } else if (!supCoop && resCoop) {
        activeCell = "DC";
        cellTitle = "تشدد إداري رغم التزام السكان (خطر تآكل الودّ)";
        resPayoff = "-4";
        supPayoff = "+3";
      } else {
        activeCell = "DD";
        cellTitle = "فخ الاحتكاك والشكاوى (Lose-Lose Defect-Defect)";
        resPayoff = "-8";
        supPayoff = "-5";
      }

      // 2. مشكلة الوكيل والموكل (Principal-Agent) للمقاول
      const twoDayPenalty = state.contract.penaltyPerDay * 2;
      const isDominantRepair = GT.avgRepairCost < twoDayPenalty;
      const deterrenceRatio = (twoDayPenalty / Math.max(1, GT.avgRepairCost)).toFixed(1);

      // 3. المزاد الهولندي ونقطة التوقف المثلى (Dutch Auction & Optimal Stopping)
      const L = state.laqta;
      const left = Math.max(0, L.stock - L.claimed);
      const totalDrop = Math.max(1, L.startPrice - L.floorPrice);
      const currentDrop = Math.max(0, L.startPrice - L.currentPrice);
      const dropProgress = Math.min(1, currentDrop / totalDrop);
      const scarcityFactor = L.stock > 0 ? (1 - (left / L.stock)) : 1;
      const snatchRiskPct = left === 0
        ? 100
        : Math.min(96, Math.round((dropProgress * 55) + (scarcityFactor * 30) + (GT.aiBiddersActive ? 15 : 5)));
      const optimalStopPrice = Math.round(L.floorPrice + totalDrop * (left <= 2 ? 0.55 : 0.38));
      const avgClosedPrice = L.claimsLog.length
        ? Math.round(L.claimsLog.reduce((acc, c) => acc + c.price, 0) / L.claimsLog.length)
        : L.currentPrice;

      // 4. لعبة التنسيق صيد الأيل (Stag Hunt) في مقسوم
      const maq = state.maqsoom;
      const paidCount = maq.seats.filter(s => s.paid).length;
      const unpaidCount = maq.seats.filter(s => !s.paid).length;
      const rawTrust = Math.round((paidCount / maq.capacity) * 85 + (GT.stagTimerBoost ? 18 : 0) + (maq.frame === "loss" ? 7 : 0) - (GT.maqWaitHours * 3));
      const stagTrustPct = Math.max(15, Math.min(99, rawTrust));

      return {
        goodwillScore: Math.max(10, Math.min(100, Math.round(GT.goodwillScore))),
        activeCell,
        cellTitle,
        resPayoff,
        supPayoff,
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

    function triggerGoodwillGesture() {
      state.gameTheory.goodwillScore = Math.min(100, state.gameTheory.goodwillScore + 8);
      state.gameTheory.goodwillGestures += 1;
      state.peakMoments += 2;
      Object.keys(state.floorStreaks).forEach(fc => {
        state.floorStreaks[fc] += 1;
      });
      playTone(740, 0.1);
      pushFeed("🤝", "بادرة ودّ استباقية (Generous Tit-for-Tat): تثبيت الثقة وتمديد سلاسل التزام الأدوار!", "emerald");
      showToast("🤝 ارتفع مؤشر الودّ والتعاون التبادلي في السكن!");
      renderAll();
    }

    function toggleLaqtaAiBidders() {
      state.gameTheory.aiBiddersActive = !state.gameTheory.aiBiddersActive;
      const btn = document.getElementById("btn-laqta-ai");
      if (state.gameTheory.aiBiddersActive) {
        btn.textContent = "🤖 منافسون أذكياء: ON 🔥";
        btn.classList.remove("bg-purple-600/30", "text-purple-200");
        btn.classList.add("bg-purple-500", "text-slate-950");
        pushFeed("🤖", "تم تفعيل 3 منافسين أذكياء في مزاد لقطة (مندفع، متوازن، قناص)!", "purple");
      } else {
        btn.textContent = "🤖 منافسون أذكياء: OFF";
        btn.classList.remove("bg-purple-500", "text-slate-950");
        btn.classList.add("bg-purple-600/30", "text-purple-200");
      }
      renderCommerceView();
    }

    function simulateAiBidderSnatch() {
      const L = state.laqta;
      if (L.claimed >= L.stock) return;
      const totalDrop = Math.max(1, L.startPrice - L.floorPrice);
      const dropRatio = (L.startPrice - L.currentPrice) / totalDrop;

      for (const bot of AI_BIDDER_PROFILES) {
        if (dropRatio >= bot.dropRatio && Math.random() < bot.probPerSec) {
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

    // =========================================================================
    // محرك المزاد التنازلي وبطاقة امسح واربح (لقطة | LAQTA)
    // =========================================================================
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

      // تقييم المنافسين الأذكياء مرة كل ثانية
      if (state.gameTheory.aiBiddersActive && Math.floor(nowSec) > state.gameTheory.lastAiEvalSec) {
        state.gameTheory.lastAiEvalSec = Math.floor(nowSec);
        simulateAiBidderSnatch();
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

    // =========================================================================
    // محرك المحاكاة الزمنية وسلوك الوكلاء
    // =========================================================================
    let simTimer = null;

    function toggleSimPlay() {
      state.playing = !state.playing
