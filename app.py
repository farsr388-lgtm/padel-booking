from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
import random
import threading
import time
import uuid
import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. إعدادات النظام والمخزن الدائم (لقطة | LAQTA — محرك المزاد التنازلي الحي)
# ==============================================================================
KSA_TZ = timezone(timedelta(hours=3))
DATA_FILE = "laqta_drops.json"
ADMIN_PIN = str(st.secrets.get("LAQTA_PIN", "5050")).strip()
WHATSAPP_PHONE = "966566261868"

PRESETS = {
    "car": {
        "title": "🚗 بكج حماية السيارة (4 قطع + كيس باللوجو)",
        "subtitle": "مقاومة الخدوش والحرارة — تسليم فوري الآن",
        "start_price": 75,
        "floor_price": 45,
        "step_sar": 1,
        "step_sec": 20,
        "stock": 5,
    },
    "padel": {
        "title": "🎾 مقعد بادل طارئ — قروب 99 (90 دقيقة)",
        "subtitle": "ملعب مكيف جاهز — السعر ينزل حتى يكتمل العدد",
        "start_price": 45,
        "floor_price": 20,
        "step_sar": 1,
        "step_sec": 15,
        "stock": 2,
    },
    "perfume": {
        "title": "🧴 باقة عطور النخبة (عرض تشاركي سريع)",
        "subtitle": "أصلي ومضمون — السعر ينزل كل 25 ثانية",
        "start_price": 65,
        "floor_price": 44,
        "step_sar": 1,
        "step_sec": 25,
        "stock": 4,
    },
}

REWARDS_POOL = [
    {"label": "🎁 قطعة حماية إضافية مجاناً مع طلبك!", "weight": 45, "code_prefix": "GIFT"},
    {"label": "🤝 خصم 15 ريال لصديقك إذا حجز معك الآن!", "weight": 35, "code_prefix": "DUO"},
    {"label": "⚡ تغليف فاخر + أولوية تسليم فورية!", "weight": 15, "code_prefix": "VIP"},
    {"label": "🏆 الجائزة الكبرى: خصم 10 ريال إضافي على سعرك!", "weight": 5, "code_prefix": "JACK"},
]

st.set_page_config(
    page_title="لقطة | السعر ينزل قدامك",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"] {
    display: none !important;
}
.stApp {
    background-color: #070b14 !important;
}
.block-container {
    max-width: 460px !important;
    padding: 0.4rem 0.5rem 2rem 0.5rem !important;
    margin: 0 auto !important;
}
iframe {
    width: 100% !important;
    border: none !important;
    display: block !important;
}
div[data-testid="stExpander"] {
    background: #111827 !important;
    border: 1px solid rgba(251, 191, 36, 0.4) !important;
    border-radius: 14px !important;
    margin-top: 8px !important;
}
div[data-testid="stExpander"] * {
    color: #f8fafc !important;
    font-family: 'Cairo', sans-serif !important;
}
div[data-testid="stExpander"] input {
    background: #1e293b !important;
    color: #ffffff !important;
}
div[data-testid="stExpander"] button {
    background: #f59e0b !important;
    color: #090d16 !important;
    font-weight: 900 !important;
    border: none !important;
    border-radius: 10px !important;
}
</style>
""",
    unsafe_allow_html=True,
)


def default_drop() -> dict:
    p = PRESETS["car"]
    return {
        "drop_id": uuid.uuid4().hex[:6].upper(),
        "title": p["title"],
        "subtitle": p["subtitle"],
        "start_price": p["start_price"],
        "floor_price": p["floor_price"],
        "step_sar": p["step_sar"],
        "step_sec": p["step_sec"],
        "stock": p["stock"],
        "claimed": 0,
        "start_ts": time.time(),
        "active": True,
        "claims": [],
    }


def load_db() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "title" in data:
                    return data
        except Exception:
            pass
    return default_drop()


@st.cache_resource
def get_shared():
    return {"lock": threading.Lock(), "drop": load_db()}


shared = get_shared()


def save_db():
    try:
        tmp = f"{DATA_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(shared["drop"], f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)
    except Exception:
        pass


def pick_weighted_reward() -> dict:
    total_w = sum(r["weight"] for r in REWARDS_POOL)
    pick = random.uniform(0, total_w)
    acc = 0.0
    for r in REWARDS_POOL:
        acc += r["weight"]
        if pick <= acc:
            token = hashlib.sha256(f"{uuid.uuid4()}".encode()).hexdigest()[:4].upper()
            return {"label": r["label"], "code": f"{r['code_prefix']}-{token}"}
    return {"label": REWARDS_POOL[0]["label"], "code": "GIFT-9900"}


# ==============================================================================
# 2. واجهة العميل الغامرة (عداد تنازلي حي + بطاقة امسح واربح HTML5 Canvas)
# ==============================================================================
drop = shared["drop"]
reward_obj = pick_weighted_reward()
remaining_stock = max(0, int(drop["stock"]) - int(drop["claimed"]))

CLIENT_HTML = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700;800;900&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; user-select: none; -webkit-user-select: none; }}
    body {{
      font-family: 'Cairo', sans-serif;
      background: #070b14;
      color: #f8fafc;
      margin: 0;
      padding: 6px;
    }}
    @keyframes pulseGlow {{
      0%, 100% {{ box-shadow: 0 0 18px rgba(16, 185, 129, 0.35); }}
      50% {{ box-shadow: 0 0 32px rgba(245, 158, 11, 0.65); }}
    }}
    .live-card {{
      background: radial-gradient(circle at top, #131c31 0%, #0b101d 100%);
      border: 2px solid rgba(245, 158, 11, 0.55);
      border-radius: 24px;
      animation: pulseGlow 2.8s infinite;
    }}
    .lock-btn {{
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: #022c22;
      transition: transform 0.1s ease;
    }}
    .lock-btn:active {{ transform: scale(0.95); }}
    #scratch-canvas {{
      border-radius: 16px;
      touch-action: none;
      cursor: pointer;
    }}
  </style>
</head>
<body>
  <div class="live-card p-4 space-y-3 text-center">
    <!-- شريط الحالة والندرة -->
    <div class="flex justify-between items-center text-xs font-black">
      <span class="bg-rose-500/20 border border-rose-400/60 text-rose-200 px-2.5 py-1 rounded-full flex items-center gap-1.5">
        <span class="w-2 h-2 rounded-full bg-rose-400 animate-ping"></span> بث حي الآن
      </span>
      <span class="bg-amber-500/20 border border-amber-400/60 text-amber-200 px-2.5 py-1 rounded-full">
        🔥 متبقي {remaining_stock} من {drop['stock']} فقط
      </span>
    </div>

    <!-- عنوان العرض -->
    <div>
      <h1 class="text-lg font-black text-white leading-snug">{drop['title']}</h1>
      <p class="text-xs text-slate-300 mt-0.5">{drop['subtitle']}</p>
    </div>

    <!-- مرحلة 1: شاشة المزاد التنازلي الحي -->
    <div id="stage-auction" class="space-y-3">
      <div class="relative w-44 h-44 mx-auto flex items-center justify-center">
        <svg class="w-full h-full -rotate-90" viewBox="0 0 120 120">
          <circle cx="60" cy="60" r="52" stroke="#1e293b" stroke-width="8" fill="none" />
          <circle id="ring-progress" cx="60" cy="60" r="52" stroke="#f59e0b" stroke-width="8"
                  stroke-dasharray="326.7" stroke-dashoffset="0" stroke-linecap="round" fill="none" />
        </svg>
        <div class="absolute inset-0 flex flex-col items-center justify-center">
          <span class="text-[11px] text-slate-400 font-bold">السعر الحالي</span>
          <div class="flex items-baseline gap-1">
            <span id="live-price" class="text-4xl font-black text-emerald-300">{drop['start_price']}</span>
            <span class="text-sm font-black text-emerald-200">ريال</span>
          </div>
          <span class="text-[11px] text-slate-400 line-through">بدلاً من {drop['start_price'] + 15} ريال</span>
        </div>
      </div>

      <div id="tick-info" class="text-xs font-extrabold text-amber-300 bg-amber-500/10 border border-amber-400/30 rounded-xl py-1.5 px-2">
        ⏳ ينزل {drop['step_sar']} ريال بعد <span id="sec-left">{drop['step_sec']}</span> ثانية... أو يأخذه غيرك!
      </div>

      <input id="buyer-name" type="text" maxlength="25" placeholder="اكتب اسمك الأول (اختياري)..."
             class="w-full bg-[#161f30] border border-white/15 rounded-xl px-3 py-2.5 text-sm font-bold text-white text-center placeholder-slate-400 focus:outline-none focus:border-emerald-400" />

      <button id="btn-lock" onclick="lockPriceNow()"
              class="lock-btn w-full py-4 rounded-2xl font-black text-base shadow-lg">
        ⚡ اثبت هذا السعر واحجز الآن!
      </button>
    </div>

    <!-- مرحلة 2: بطاقة امسح واربح (بعد تثبيت السعر) -->
    <div id="stage-scratch" class="hidden space-y-3">
      <div class="bg-emerald-500/15 border-2 border-emerald-400 rounded-2xl p-3">
        <div class="text-xs font-bold text-emerald-200">🎉 مبروك! تم تثبيت سعرك الحصري:</div>
        <div id="locked-price-lbl" class="text-3xl font-black text-white my-1">0 ريال</div>
        <div class="text-[11px] text-slate-300">كود الحجز: <span id="claim-id-lbl" class="font-mono text-amber-300 font-black"></span></div>
      </div>

      <div class="space-y-1.5">
        <div class="text-xs font-black text-amber-300">🪙 امسح البطاقة الذهبية بإصبعك لكشف هديتك الفورية:</div>
        <div class="relative w-full h-28 mx-auto rounded-2xl overflow-hidden border-2 border-amber-400/70 bg-[#161f30] flex items-center justify-center p-3">
          <div id="reward-reveal" class="text-center">
            <div class="text-sm font-black text-amber-200">{reward_obj['label']}</div>
            <div class="text-[11px] text-slate-300 mt-1">رمز الهدية: <b class="text-emerald-300">{reward_obj['code']}</b></div>
          </div>
          <canvas id="scratch-canvas" class="absolute inset-0 w-full h-full"></canvas>
        </div>
      </div>

      <a id="wa-claim-link" href="#" target="_blank"
         class="block w-full py-4 rounded-2xl bg-[#25D366] text-slate-950 font-black text-base shadow-lg no-underline">
        📲 أرسل الحجز والهدية عبر واتساب الآن
      </a>
    </div>
  </div>

  <script>
    const CFG = {{
      dropId: "{drop['drop_id']}",
      title: {json.dumps(drop['title'], ensure_ascii=False)},
      startPrice: {float(drop['start_price'])},
      floorPrice: {float(drop['floor_price'])},
      stepSar: {float(drop['step_sar'])},
      stepSec: {int(drop['step_sec'])},
      startTs: {float(drop['start_ts'])},
      stockLeft: {int(remaining_stock)},
      active: {"true" if drop['active'] else "false"},
      rewardLabel: {json.dumps(reward_obj['label'], ensure_ascii=False)},
      rewardCode: "{reward_obj['code']}",
      waPhone: "{WHATSAPP_PHONE}"
    }};

    let locked = false;
    let currentPrice = CFG.startPrice;

    function updateAuction() {{
      if (locked) return;
      if (!CFG.active || CFG.stockLeft <= 0) {{
        document.getElementById("live-price").textContent = "نفدت";
        document.getElementById("tick-info").textContent = "🔒 انتهت الكمية في هذه الجولة!";
        const btn = document.getElementById("btn-lock");
        btn.disabled = true;
        btn.style.opacity = "0.4";
        btn.textContent = "انتهت الكمية";
        return;
      }}
      const nowSec = Date.now() / 1000;
      const elapsed = Math.max(0, nowSec - CFG.startTs);
      const steps = Math.floor(elapsed / CFG.stepSec);
      const rawPrice = CFG.startPrice - (steps * CFG.stepSar);
      currentPrice = Math.max(CFG.floorPrice, rawPrice);

      document.getElementById("live-price").textContent = currentPrice;

      if (currentPrice <= CFG.floorPrice) {{
        document.getElementById("tick-info").textContent = "🔥 وصل السعر لأقل حد ممكن! احجز قبل نفاد الكمية";
        const secEl = document.getElementById("sec-left");
        if (secEl) secEl.textContent = "0";
        document.getElementById("ring-progress").style.strokeDashoffset = "326.7";
      }} else {{
        const remInStep = CFG.stepSec - Math.floor(elapsed % CFG.stepSec);
        const secEl = document.getElementById("sec-left");
        if (secEl) secEl.textContent = remInStep;
        const ratio = remInStep / CFG.stepSec;
        const offset = 326.7 * (1 - ratio);
        document.getElementById("ring-progress").style.strokeDashoffset = offset.toFixed(1);
      }}
    }}

    setInterval(updateAuction, 250);
    updateAuction();

    function lockPriceNow() {{
      if (locked || CFG.stockLeft <= 0) return;
      locked = true;
      const buyer = (document.getElementById("buyer-name").value || "عميل لقطة").trim();
      const claimToken = "LQT-" + Math.random().toString(36).substring(2, 6).toUpperCase();

      document.getElementById("stage-auction").classList.add("hidden");
      document.getElementById("stage-scratch").classList.remove("hidden");
      document.getElementById("locked-price-lbl").textContent = currentPrice + " ريال";
      document.getElementById("claim-id-lbl").textContent = claimToken;

      const msg = [
        "⚡ *حجز فوري من منصة لقطة*",
        "• العرض: *" + CFG.title + "*",
        "• الاسم: *" + buyer + "*",
        "• السعر المثبّت: *" + currentPrice + " ريال*",
        "• كود الحجز: *" + claimToken + "*",
        "• الهدية: *" + CFG.rewardLabel + "* (" + CFG.rewardCode + ")"
      ].join("\\n");

      document.getElementById("wa-claim-link").href =
        "https://wa.me/" + CFG.waPhone + "?text=" + encodeURIComponent(msg);

      initScratchCard();
    }}

    function initScratchCard() {{
      const canvas = document.getElementById("scratch-canvas");
      const rect = canvas.parentElement.getBoundingClientRect();
      canvas.width = rect.width || 340;
      canvas.height = rect.height || 112;
      const ctx = canvas.getContext("2d");

      const grad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
      grad.addColorStop(0, "#f59e0b");
      grad.addColorStop(0.5, "#fbbf24");
      grad.addColorStop(1, "#d97706");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.fillStyle = "#090d16";
      ctx.font = "900 16px Cairo, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("🪙 امسح هنا بإصبعك لكشف هديتك", canvas.width / 2, canvas.height / 2 + 6);

      let drawing = false;
      function scratch(x, y) {{
        ctx.globalCompositeOperation = "destination-out";
        ctx.beginPath();
        ctx.arc(x, y, 22, 0, Math.PI * 2);
        ctx.fill();
      }}
      function getPos(e) {{
        const r = canvas.getBoundingClientRect();
        const touch = e.touches ? e.touches[0] : e;
        return {{ x: touch.clientX - r.left, y: touch.clientY - r.top }};
      }}

      canvas.addEventListener("mousedown", (e) => {{ drawing = true; const p = getPos(e); scratch(p.x, p.y); }});
      canvas.addEventListener("mousemove", (e) => {{ if (!drawing) return; const p = getPos(e); scratch(p.x, p.y); }});
      window.addEventListener("mouseup", () => {{ drawing = false; }});

      canvas.addEventListener("touchstart", (e) => {{ drawing = true; const p = getPos(e); scratch(p.x, p.y); }}, {{ passive: true }});
      canvas.addEventListener("touchmove", (e) => {{ if (!drawing) return; const p = getPos(e); scratch(p.x, p.y); }}, {{ passive: true }});
      canvas.addEventListener("touchend", () => {{ drawing = false; }});
    }}
  </script>
</body>
</html>
"""

if hasattr(st, "iframe"):
    st.iframe(CLIENT_HTML, height=540)
else:
    components.html(CLIENT_HTML, height=540, scrolling=False)

# ==============================================================================
# 3. غرفة تحكم المبتكر (إطلاق جولة جديدة أو خصم قطعة عند البيع)
# ==============================================================================
st.session_state.setdefault("laqta_adm", False)

with st.expander("🎛️ لوحة تحكم المبتكر (إطلاق مزاد / خصم قطعة مباعة)", expanded=False):
    if not st.session_state["laqta_adm"]:
        with st.form("laqta_login", clear_on_submit=True):
            pin_val = st.text_input("رمز الإدارة:", type="password")
            if st.form_submit_button("🔓 فتح التحكم"):
                if hmac.compare_digest(pin_val.strip().encode("utf-8"), ADMIN_PIN.encode("utf-8")):
                    st.session_state["laqta_adm"] = True
                    st.rerun()
                else:
                    st.error("رمز غير صحيح")
    else:
        c_p1, c_p2, c_p3 = st.columns(3)
        if c_p1.button("🚗 حماية سيارة"):
            with shared["lock"]:
                p = PRESETS["car"]
                shared["drop"].update({**p, "drop_id": uuid.uuid4().hex[:6].upper(), "claimed": 0, "start_ts": time.time(), "active": True})
                save_db()
            st.rerun()
        if c_p2.button("🎾 بادل 99"):
            with shared["lock"]:
                p = PRESETS["padel"]
                shared["drop"].update({**p, "drop_id": uuid.uuid4().hex[:6].upper(), "claimed": 0, "start_ts": time.time(), "active": True})
                save_db()
            st.rerun()
        if c_p3.button("🧴 عطور"):
            with shared["lock"]:
                p = PRESETS["perfume"]
                shared["drop"].update({**p, "drop_id": uuid.uuid4().hex[:6].upper(), "claimed": 0, "start_ts": time.time(), "active": True})
                save_db()
            st.rerun()

        st.markdown("---")
        s1, s2 = st.columns(2)
        if s1.button("✅ تم بيع قطعة (-1 من المتبقي)"):
            with shared["lock"]:
                if shared["drop"]["claimed"] < shared["drop"]["stock"]:
                    shared["drop"]["claimed"] += 1
                    save_db()
            st.rerun()
        if s2.button("🔄 إعادة تصفير المؤقت الآن"):
            with shared["lock"]:
                shared["drop"]["start_ts"] = time.time()
                save_db()
            st.rerun()

        with st.form("custom_drop_form"):
            t_in = st.text_input("عنوان العرض:", value=drop["title"])
            sub_in = st.text_input("الوصف المختصر:", value=drop["subtitle"])
            col_a, col_b = st.columns(2)
            sp_in = col_a.number_input("سعر البداية (ريال):", value=int(drop["start_price"]), min_value=5)
            fp_in = col_b.number_input("أقل سعر أرضية (ريال):", value=int(drop["floor_price"]), min_value=1)
            col_c, col_d = st.columns(2)
            sec_in = col_c.number_input("ينزل 1 ريال كل (ثانية):", value=int(drop["step_sec"]), min_value=3)
            stk_in = col_d.number_input("الكمية المتاحة:", value=int(drop["stock"]), min_value=1)
            if st.form_submit_button("🚀 إطلاق الجولة الآن"):
                with shared["lock"]:
                    shared["drop"].update({
                        "drop_id": uuid.uuid4().hex[:6].upper(),
                        "title": t_in.strip(),
                        "subtitle": sub_in.strip(),
                        "start_price": int(sp_in),
                        "floor_price": int(fp_in),
                        "step_sar": 1,
                        "step_sec": int(sec_in),
                        "stock": int(stk_in),
                        "claimed": 0,
                        "start_ts": time.time(),
                        "active": True,
                    })
                    save_db()
                st.rerun()
