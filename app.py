<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>منظومة فارس العصيمي المتكاملة 2026 — المحاكي الحي، إدارة المخاطر، الأمن السيبراني، والخرائط الذهنية</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@500;600;700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: 'Cairo', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background-color: #0b0f19;
      color: #f8fafc;
      overflow-x: hidden;
    }
    button { transition: transform 0.12s ease, background-color 0.15s ease, border-color 0.15s ease; }
    button:active { transform: scale(0.96); }
    .custom-scroll::-webkit-scrollbar { width: 6px; height: 6px; }
    .custom-scroll::-webkit-scrollbar-track { background: #0f172a; }
    .custom-scroll::-webkit-scrollbar-thumb { background: #334155; border-radius: 6px; }

    /* حركات التدفق السداسي في SVG */
    @keyframes dashFlow {
      to { stroke-dashoffset: -40; }
    }
    @keyframes hubPulse {
      0%, 100% { filter: drop-shadow(0 0 8px rgba(16, 185, 129, 0.45)); }
      50% { filter: drop-shadow(0 0 20px rgba(56, 189, 248, 0.85)); }
    }
    .svg-flow {
      stroke-dasharray: 8 5;
      animation: dashFlow 1.15s linear infinite;
    }
    .svg-hub-glow {
      animation: hubPulse 2.4s ease-in-out infinite;
    }
    @keyframes fadeSlide {
      from { opacity: 0; transform: translateY(-4px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .ripple-flash {
      animation: fadeSlide 0.25s ease-out;
    }
  </style>
</head>
<body class="min-h-screen pb-14">

  <!-- ======================================================================= -->
  <!-- الحاوية الرئيسية المتجاوبة (One-Thumb على الجوال + لوحة قيادة على الآيباد) -->
  <!-- ======================================================================= -->
  <div id="app" class="max-w-[980px] mx-auto px-2.5 sm:px-4 pt-2.5">

    <!-- الشريط العلوي المثبّت الحي (Live Synchronized Ecosystem Header) -->
    <header class="sticky top-1.5 z-40 bg-[#111827]/95 backdrop-blur-md border border-white/10 rounded-2xl p-2.5 sm:p-3 mb-2.5 shadow-2xl">
      <div class="flex flex-wrap justify-between items-center gap-2 text-[11px] sm:text-xs font-black">
        <div class="flex flex-wrap items-center gap-1.5">
          <span class="text-sm sm:text-base text-white">🌐 منظومة 2026</span>
          <span id="hdr-sakan-cov" class="bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 px-2 py-0.5 rounded-lg">🏢 سكن 3: 0/90 (0%)</span>
          <span id="hdr-rev-badge" class="bg-amber-500/20 text-amber-300 border border-amber-500/40 px-2 py-0.5 rounded-lg">🔍 مراجعة: 0</span>
          <span id="hdr-sla-badge" class="hidden bg-rose-500/25 text-rose-200 border border-rose-500/60 px-2 py-0.5 rounded-lg animate-pulse">🚨 +48س: 0</span>
        </div>
        <div class="flex flex-wrap items-center gap-1.5">
          <span id="hdr-maq-cash" class="bg-sky-500/20 text-sky-300 border border-sky-500/40 px-2 py-0.5 rounded-lg">🧴 مَقسوم: 0/132 ر.س</span>
          <span id="hdr-audit-cnt" class="bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 px-2 py-0.5 rounded-lg">🧾 Audit: 0</span>
          <span id="hdr-xp-badge" class="bg-purple-500/20 text-purple-300 border border-purple-500/40 px-2 py-0.5 rounded-lg">⚡ 0 XP</span>
        </div>
      </div>

      <!-- سطر المستوى والتعريف -->
      <div class="mt-1.5 pt-1.5 border-t border-white/5 flex flex-wrap justify-between items-center gap-1 text-[11px] text-slate-400 font-bold">
        <span>👤 المهندس والمشرف: <strong class="text-slate-200">فارس العصيمي</strong> • نواة معيارية حتمية + سلوك إنساني</span>
        <span id="hdr-level-title" class="text-emerald-400">🌱 المستوى 1: التأسيس الذكي</span>
      </div>

      <!-- شريط أثر آخر ضغطة على المنظومة (Live Ripple Strip) -->
      <div id="live-ripple-strip" class="mt-2 bg-[#0b0f19] border border-sky-500/35 rounded-xl px-2.5 py-1.5 text-[11px] sm:text-xs font-bold text-slate-200 leading-relaxed">
        <span class="text-amber-300 font-black">⚡ أثر آخر ضغطة على المنظومة:</span>
        <span>اضغط أي زر في «سكن 3» أو «مَقسوم» أو «الأمن» لترى الأثر المتزامن على الكود، المال/المخاطر، علم النفس، وسجل التدقيق.</span>
      </div>
    </header>

    <!-- شريط التنقل الرئيسي (6 تبويبات متكاملة) -->
    <nav class="grid grid-cols-3 sm:grid-cols-6 gap-1.5 mb-3">
      <button onclick="switchTab('rooms')" id="nav-rooms" class="nav-btn py-2.5 px-1.5 rounded-xl font-black text-xs border border-white/10 bg-[#111827] text-slate-200">
        1️⃣ سكن جامعة 3
      </button>
      <button onclick="switchTab('review')" id="nav-review" class="nav-btn py-2.5 px-1.5 rounded-xl font-black text-xs border border-white/10 bg-[#111827] text-slate-200">
        2️⃣ المراجعة (<span id="nav-rev-cnt">0</span>)
      </button>
      <button onclick="switchTab('maqsoom')" id="nav-maqsoom" class="nav-btn py-2.5 px-1.5 rounded-xl font-black text-xs border border-white/10 bg-[#111827] text-slate-200">
        3️⃣ مَقسوم والسيولة
      </button>
      <button onclick="switchTab('security')" id="nav-security" class="nav-btn py-2.5 px-1.5 rounded-xl font-black text-xs border border-white/10 bg-[#111827] text-slate-200">
        4️⃣ المخاطر والأمن 🛡️
      </button>
      <button onclick="switchTab('mindmap')" id="nav-mindmap" class="nav-btn py-2.5 px-1.5 rounded-xl font-black text-xs border border-white/10 bg-[#111827] text-slate-200">
        5️⃣ الخرائط والترابط 🧠
      </button>
      <button onclick="switchTab('learn')" id="nav-learn" class="nav-btn py-2.5 px-1.5 rounded-xl font-black text-xs border border-white/10 bg-[#111827] text-slate-200">
        6️⃣ التطور وعمر 15 🎓
      </button>
    </nav>

    <!-- منطقة الرسائل والإشعارات المخصصة (بديل آمن تماماً لـ alert/confirm) -->
    <div id="toast-area"></div>

    <!-- ======================================================================= -->
    <!-- التبويب 1: سكن جامعة 3 — المحاكي الميداني الحي + البوابات الذاتية      -->
    <!-- ======================================================================= -->
    <section id="tab-rooms" class="tab-panel space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3 items-start">

        <!-- العمود الأيمن: الإملاء السريع + الأدوار + الشبكة المتبخرة -->
        <div class="lg:col-span-7 space-y-2.5">
          <!-- شريط الإملاء السريع NLP -->
          <div class="bg-[#111827] border border-white/10 rounded-2xl p-2.5">
            <div class="flex gap-2">
              <input id="quick-cmd-input" type="text" placeholder="🎙️ إملاء سريع: مثلاً 304 صوبر ومكيف"
                onkeydown="if(event.key==='Enter') executeQuickCmd()"
                class="flex-1 bg-[#161f30] border border-white/15 rounded-xl px-3 py-2.5 text-xs sm:text-sm font-bold text-white placeholder-slate-400 focus:outline-none focus:border-sky-400" />
              <button onclick="executeQuickCmd()" class="bg-sky-500/25 hover:bg-sky-500/35 border-2 border-sky-400 text-sky-100 font-black px-4 py-2 rounded-xl text-xs sm:text-sm whitespace-nowrap">
                ⚡ نفّذ
              </button>
            </div>
            <div class="flex flex-wrap items-center gap-1.5 mt-2 text-[11px] font-bold">
              <span class="text-slate-400">جرب فوراً:</span>
              <button onclick="fillAndRunCmd('102 يطبخ')" class="bg-amber-500/15 border border-amber-400/40 text-amber-200 px-2 py-0.5 rounded-lg hover:bg-amber-500/25">102 يطبخ</button>
              <button onclick="fillAndRunCmd('304 صوبر ومكيف')" class="bg-sky-500/15 border border-sky-400/40 text-sky-200 px-2 py-0.5 rounded-lg hover:bg-sky-500/25">304 صوبر ومكيف</button>
              <button onclick="fillAndRunCmd('411 صوبر')" class="bg-cyan-500/15 border border-cyan-400/40 text-cyan-200 px-2 py-0.5 rounded-lg hover:bg-cyan-500/25">411 صوبر</button>
              <button onclick="fillAndRunCmd('105 نظيفة')" class="bg-emerald-500/15 border border-emerald-400/40 text-emerald-200 px-2 py-0.5 rounded-lg hover:bg-emerald-500/25">105 نظيفة</button>
              <button onclick="fillAndRunCmd('203 مبيد')" class="bg-purple-500/15 border border-purple-400/40 text-purple-200 px-2 py-0.5 rounded-lg hover:bg-purple-500/25">203 مبيد</button>
            </div>
          </div>

          <!-- أزرار الأدوار الستة -->
          <div id="floors-bar" class="grid grid-cols-6 gap-1.5"></div>

          <!-- الشبكة المتبخرة (تشك تشك) -->
          <div class="bg-[#111827] border border-white/10 rounded-2xl p-2.5">
            <div id="rooms-grid" class="grid grid-cols-4 sm:grid-cols-5 gap-1.5"></div>
            <div id="floor-radar" class="mt-2.5 bg-slate-800/70 border border-white/10 rounded-xl px-3 py-1.5 flex justify-between items-center text-xs font-extrabold text-slate-300"></div>
            <div id="batch-clean-wrap" class="mt-2"></div>
            <div id="vanish-toggle-wrap" class="mt-1.5"></div>
          </div>

          <!-- شريط سخانات الدور بانتظار سبت المُسلّم -->
          <div id="floor-cooking-bar"></div>
        </div>

        <!-- العمود الأيسر: بطاقة الغرفة + درع العدالة + أزرار الإبهام -->
        <div class="lg:col-span-5 space-y-2">
          <div id="room-hero-card"></div>
          <div id="shield-block-box"></div>

          <button onclick="recordDaily('نظيفة', 'نظيفة')" class="w-full h-14 rounded-2xl bg-emerald-500/25 hover:bg-emerald-500/35 border-2 border-emerald-400 text-emerald-200 font-black text-lg">
            🌟 نظيفة (تشك تشك)
          </button>

          <div class="grid grid-cols-2 gap-1.5">
            <button onclick="recordDaily('تنزيل سخان', 'سخان (يخلص طبخ وينزّله في السبت)')" class="py-3 rounded-2xl bg-yellow-500/20 hover:bg-yellow-500/30 border-2 border-yellow-500 text-yellow-200 font-black text-xs sm:text-sm">
              🍳 يطبخ (سبت المُسلّم)
            </button>
            <button onclick="recordDaily('سحب سخان', 'سحب سخان')" class="py-3 rounded-2xl bg-amber-500/15 hover:bg-amber-500/25 border-2 border-amber-400/60 text-amber-200 font-black text-xs sm:text-sm">
              🔌 سحب سخان
            </button>
            <button onclick="recordDaily('إنذار نظافة', 'نظافة')" class="py-3 rounded-2xl bg-amber-500/15 hover:bg-amber-500/25 border-2 border-amber-400/60 text-amber-200 font-black text-xs sm:text-sm">
              🗑️ نظافة
            </button>
            <button onclick="recordDaily('سخان ونظافة', 'سخان ونظافة')" class="py-3 rounded-2xl bg-amber-500/15 hover:bg-amber-500/25 border-2 border-amber-400/60 text-amber-200 font-black text-xs sm:text-sm">
              ⚠️ سخان + نظافة
            </button>
          </div>

          <button onclick="recordDaily('مبيد', 'دواء')" class="w-full py-3 rounded-2xl bg-purple-500/20 hover:bg-purple-500/30 border-2 border-purple-400/70 text-purple-200 font-black text-xs sm:text-sm">
            🪲 دواء حشرات (يُفعّل درع العدالة 🛡️)
          </button>

          <div class="grid grid-cols-3 gap-1.5">
            <button onclick="recordMaint('المكيف')" class="py-3 rounded-2xl bg-sky-500/15 hover:bg-sky-500/25 border-2 border-sky-400/60 text-sky-200 font-black text-xs sm:text-sm">
              ❄️ مكيف
            </button>
            <button onclick="recordMaint('تهريب خفيف')" class="py-3 rounded-2xl bg-sky-500/15 hover:bg-sky-500/25 border-2 border-sky-400/60 text-sky-200 font-black text-xs sm:text-sm">
              💧 موية
            </button>
            <button onclick="recordMaint('كهرباء / فيش')" class="py-3 rounded-2xl bg-sky-500/15 hover:bg-sky-500/25 border-2 border-sky-400/60 text-sky-200 font-black text-xs sm:text-sm">
              ⚡ كهرباء
            </button>
          </div>

          <div id="bottom-controls-bar" class="grid grid-cols-3 gap-1.5 pt-1"></div>
        </div>
      </div>

      <!-- لوحة محاكي بوابات السكان الذاتية (?basket=1 و ?verify=1) -->
      <div class="bg-[#111827] border border-emerald-500/35 rounded-2xl p-3">
        <div class="flex flex-wrap justify-between items-center gap-2 mb-2">
          <div>
            <h3 class="font-black text-sm text-emerald-300">📱 محاكي بوابات السكان الذاتية (QR / NFC Kiosk Simulator)</h3>
            <p class="text-[11px] text-slate-400 font-bold">جرّب التطبيق من منظور الطالب/الساكن وشاهد التحديث الفوري في لوحة المشرف وسجل التدقيق:</p>
          </div>
          <div class="flex gap-1.5">
            <button onclick="toggleKioskMode('basket')" id="btn-kiosk-basket" class="px-3 py-1.5 rounded-xl text-xs font-black border border-yellow-400/60 bg-yellow-500/15 text-yellow-200">
              📥 ?basket=1 (سبت المُسلّم)
            </button>
            <button onclick="toggleKioskMode('verify')" id="btn-kiosk-verify" class="px-3 py-1.5 rounded-xl text-xs font-black border border-sky-400/60 bg-sky-500/15 text-sky-200">
              👍 ?verify=1 (تأكيد الصيانة)
            </button>
          </div>
        </div>
        <div id="kiosk-simulator-body"></div>
      </div>
    </section>

    <!-- ======================================================================= -->
    <!-- التبويب 2: المراجعة المكانية + التنبؤ الوقائي + تقارير واتساب         -->
    <!-- ======================================================================= -->
    <section id="tab-review" class="tab-panel hidden space-y-3">
      <!-- بطاقة التنبؤ الوقائي التلقائي (باريتو 80/20) -->
      <div id="predictive-maint-panel"></div>

      <!-- شرح مختصر لترقية الفرز المكاني -->
      <div class="bg-[#111827] border border-sky-500/30 rounded-2xl px-3.5 py-2.5 text-xs font-bold text-slate-300 flex flex-wrap justify-between items-center gap-2">
        <span>🗺️ <strong class="text-sky-300">الفرز المكاني الذكي (Spatial Route Optimization):</strong> جميع المهام مرتبة تلقائياً حسب الدور (`M2 ➔ د4`) لتوفير 50% من حركة المصعد والدرج (Lean Motion Waste).</span>
      </div>

      <!-- قوائم المراجعة الحية -->
      <div id="review-content-area" class="space-y-3"></div>

      <!-- مولّد رسائل واتساب الفورية -->
      <div class="bg-[#111827] border border-white/15 rounded-2xl p-3 space-y-2.5">
        <h3 class="font-black text-sm text-emerald-300">📲 مولّد تقارير واتساب الذكية (تتغير لحظياً حسب بياناتك)</h3>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
          <button onclick="showWaPreview('operator')" class="py-2.5 px-3 rounded-xl bg-purple-600/30 hover:bg-purple-600/40 border border-purple-400 text-purple-100 font-black text-xs">
            👷 1. رسالة المشغّل (عربي + أوردو)
          </button>
          <button onclick="showWaPreview('supervisor')" class="py-2.5 px-3 rounded-xl bg-emerald-600/30 hover:bg-emerald-600/40 border border-emerald-400 text-emerald-100 font-black text-xs">
            📋 2. تقرير الإدارة المضغوط (KPIs)
          </button>
          <button onclick="showWaPreview('preventive')" class="py-2.5 px-3 rounded-xl bg-amber-600/30 hover:bg-amber-600/40 border border-amber-400 text-amber-100 font-black text-xs">
            🔧 3. خطة المسح الوقائي للمهندس
          </button>
        </div>
        <div id="wa-preview-box" class="hidden bg-[#0b0f19] border border-white/10 rounded-xl p-3">
          <pre id="wa-preview-text" class="whitespace-pre-wrap text-xs text-slate-200 leading-relaxed font-sans"></pre>
          <button onclick="copyTextValue(document.getElementById('wa-preview-text').textContent, '📋 تم نسخ رسالة واتساب للحافظة!')" class="mt-2.5 w-full py-2.5 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">
            📋 نسخ النص للحافظة
          </button>
        </div>
      </div>
    </section>

    <!-- ======================================================================= -->
    <!-- التبويب 3: مَقسوم وحارس السيولة (2+2) + نقطة التعادل المعدلة بالمخاطر -->
    <!-- ======================================================================= -->
    <section id="tab-maqsoom" class="tab-panel hidden space-y-3">
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3 items-start">

        <!-- واجهة الجمهور العام -->
        <div class="lg:col-span-7 space-y-2.5">
          <div id="maqsoom-public-card"></div>
          <div id="maqsoom-seats-list" class="space-y-1.5"></div>
          <div id="maqsoom-booking-area"></div>
        </div>

        <!-- بوابة الإدارة (رمز 9900) + حاسبة نقطة التعادل المعدلة بالمخاطر -->
        <div class="lg:col-span-5 space-y-3">
          <div class="bg-[#111827] border border-sky-500/40 rounded-2xl p-3 space-y-2.5">
            <h3 class="font-black text-sm text-sky-300">🔐 لوحة الإدارة المخفية (الرمز: 9900)</h3>
            <div id="maqsoom-admin-panel"></div>
          </div>

          <!-- حاسبة نقطة التعادل المعدلة بالمخاطر -->
          <div class="bg-[#111827] border border-amber-500/40 rounded-2xl p-3 space-y-2.5">
            <h3 class="font-black text-sm text-amber-300">🧮 نقطة التعادل المعدّلة بالمخاطر (Risk-Adjusted BEP)</h3>
            <div class="bg-[#0b0f19] border border-white/10 rounded-xl p-2 text-center font-mono text-xs text-emerald-300" dir="ltr">
              x_BEP_risk = (F + R_reserve) / (P - V)
            </div>
            <div class="grid grid-cols-2 gap-2 text-xs font-bold">
              <div>
                <label class="text-slate-400 block mb-1">سعر بيع المقعد (P):</label>
                <input id="bep-p" type="number" value="43" min="34" max="66" oninput="updateBepCalc()" class="w-full bg-[#161f30] border border-white/15 rounded-xl px-2.5 py-1.5 text-white font-black" />
              </div>
              <div>
                <label class="text-slate-400 block mb-1">تكلفة المورد للعبوة (V):</label>
                <input id="bep-v" type="number" value="33" min="20" max="50" oninput="updateBepCalc()" class="w-full bg-[#161f30] border border-white/15 rounded-xl px-2.5 py-1.5 text-white font-black" />
              </div>
              <div>
                <label class="text-slate-400 block mb-1">الشحن والتغليف الثابت (F):</label>
                <input id="bep-f" type="number" value="20" min="0" max="60" oninput="updateBepCalc()" class="w-full bg-[#161f30] border border-white/15 rounded-xl px-2.5 py-1.5 text-white font-black" />
              </div>
              <div>
                <label class="text-slate-400 block mb-1">مخصص المخاطر (R_reserve):</label>
                <input id="bep-r" type="number" value="10" min="0" max="40" oninput="updateBepCalc()" class="w-full bg-[#161f30] border border-white/15 rounded-xl px-2.5 py-1.5 text-white font-black" />
              </div>
            </div>
            <div id="bep-output-box" class="bg-[#161f30] border border-white/10 rounded-xl p-2.5 text-xs leading-relaxed"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- ======================================================================= -->
    <!-- التبويب 4: مختبر إدارة المخاطر (FMEA) والأمن السيبراني + سجل Audit     -->
    <!-- ======================================================================= -->
    <section id="tab-security" class="tab-panel hidden space-y-3">

      <!-- 1. محاكي معادلة المخاطر FMEA -->
      <div class="bg-[#111827] border border-amber-500/40 rounded-2xl p-3.5 space-y-3">
        <div class="flex flex-wrap justify-between items-center gap-2">
          <h2 class="font-black text-sm sm:text-base text-amber-300">📊 1. محاكي معادلة المخاطر التشغيلية (FMEA: R = P × I × D)</h2>
          <span class="text-[11px] bg-amber-500/15 border border-amber-400/40 text-amber-200 px-2 py-0.5 rounded-lg font-black">تحليل أنماط الفشل وآثاره</span>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs font-bold">
          <div class="bg-[#161f30] p-2.5 rounded-xl border border-white/10">
            <div class="flex justify-between mb-1"><span>احتمالية الوقوع (P):</span><strong id="fmea-p-val" class="text-sky-300">6</strong></div>
            <input id="fmea-p" type="range" min="1" max="10" value="6" oninput="renderFmea()" class="w-full accent-sky-400" />
          </div>
          <div class="bg-[#161f30] p-2.5 rounded-xl border border-white/10">
            <div class="flex justify-between mb-1"><span>شدة الضرر/الأثر (I):</span><strong id="fmea-i-val" class="text-rose-300">9</strong></div>
            <input id="fmea-i" type="range" min="1" max="10" value="9" oninput="renderFmea()" class="w-full accent-rose-400" />
          </div>
          <div class="bg-[#161f30] p-2.5 rounded-xl border border-white/10">
            <div class="flex justify-between mb-1"><span>زمن التأخير بالاكتشاف (D أيام):</span><strong id="fmea-d-val" class="text-amber-300">7</strong></div>
            <input id="fmea-d" type="range" min="1" max="10" value="7" oninput="renderFmea()" class="w-full accent-amber-400" />
          </div>
        </div>
        <div id="fmea-results-area"></div>
      </div>

      <!-- 2. مختبر الهجوم والدفاع السيبراني التفاعلي -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-3">

        <!-- أ) مختبر حقن الأكواد XSS -->
        <div class="bg-[#111827] border border-rose-500/40 rounded-2xl p-3.5 space-y-2.5">
          <h3 class="font-black text-sm text-rose-300">💉 أ) مختبر حقن الأكواد (Stored XSS Playground)</h3>
          <p class="text-xs text-slate-300 leading-relaxed">
            جرّب إدخال كود خبيث في خانة «اسم العميل» في مَقسوم، وشاهد الفرق بين عرضه مباشرة داخل HTML وبين تنظيفه عبر <code class="text-emerald-300">html.escape()</code>:
          </p>
          <input id="xss-test-input" type="text" value='<img src=x onerror="alert(&apos;سرقة الجلسة!&apos;)">'
            class="w-full bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-mono text-amber-200" dir="ltr" />
          <div class="grid grid-cols-2 gap-2">
            <button onclick="runXssLab('unsafe')" class="py-2 rounded-xl bg-rose-500/20 hover:bg-rose-500/30 border border-rose-400 text-rose-200 font-black text-xs">
              ❌ وضع غير محمي (unsafe)
            </button>
            <button onclick="runXssLab('safe')" class="py-2 rounded-xl bg-emerald-500/20 hover:bg-emerald-500/30 border border-emerald-400 text-emerald-200 font-black text-xs">
              ✅ وضع محمي بـ escape()
            </button>
          </div>
          <div id="xss-lab-output" class="bg-[#0b0f19] border border-white/10 rounded-xl p-2.5 text-xs text-slate-400">
            اضغط أحد الزرين أعلاه لمقارنة النتيجة بأمان تام.
          </div>
        </div>

        <!-- ب) مختبر سباق التزامن والكتابة الذرية -->
        <div class="bg-[#111827] border border-sky-500/40 rounded-2xl p-3.5 space-y-2.5">
          <h3 class="font-black text-sm text-sky-300">⚡ ب) محاكي سباق التزامن والكتابة الذرية (Lock + os.replace)</h3>
          <p class="text-xs text-slate-300 leading-relaxed">
            ماذا يحدث لو ضغط عميلان على <strong>المقعد الأخير (4/4)</strong> في نفس الميلي ثانية وتزامن ذلك مع انقطاع خادم السحابة؟
          </p>
          <button onclick="runRaceConditionSim()" class="w-full py-2.5 rounded-xl bg-sky-500/25 hover:bg-sky-500/35 border-2 border-sky-400 text-sky-100 font-black text-xs sm:text-sm">
            ⚡ محاكاة ضغط عميلين في نفس اللحظة + انقطاع السيرفر
          </button>
          <div id="race-sim-output" class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
            <div class="bg-[#0b0f19] border border-white/10 rounded-xl p-2.5 text-slate-400 col-span-full text-center">
              اضغط الزر أعلاه لتشغيل المحاكاة المقارنة بين الحفظ التقليدي والحفظ الذري.
            </div>
          </div>
        </div>
      </div>

      <!-- 3. أشهر الاختراقات العالمية وتشريح الرابط الملغم -->
      <div class="bg-[#111827] border border-purple-500/35 rounded-2xl p-3.5 space-y-3">
        <h3 class="font-black text-sm sm:text-base text-purple-300">🌍 3. أشهر الاختراقات العالمية وتشريح «الرابط الملغم»</h3>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2 text-xs">
          <div class="bg-[#161f30] border-t-4 border-rose-500 rounded-xl p-2.5">
            <div class="font-black text-rose-300 mb-1">🏨 فنادق MGM (2023)</div>
            <p class="text-slate-300 leading-relaxed">مكالمة هاتفية بـ <strong>100 مليون دولار</strong>! انتحال شخصية موظف من LinkedIn وإقناع الدعم الفني بإعادة تعيين كلمة المرور (هندسة اجتماعية).</p>
          </div>
          <div class="bg-[#161f30] border-t-4 border-amber-500 rounded-xl p-2.5">
            <div class="font-black text-amber-300 mb-1">🏥 Change Healthcare (2024)</div>
            <p class="text-slate-300 leading-relaxed">غياب <strong>التحقق الثنائي (MFA)</strong> على بوابة دخول عن بُعد أدى لشل الصيدليات ودفع فدية <strong>22 مليون دولار</strong>.</p>
          </div>
          <div class="bg-[#161f30] border-t-4 border-sky-500 rounded-xl p-2.5">
            <div class="font-black text-sky-300 mb-1">🚗 أوبر Uber (2022)</div>
            <p class="text-slate-300 leading-relaxed">هجوم <strong>إرهاق الإشعارات (MFA Fatigue)</strong> منتصف الليل ثم رسالة واتساب مزيفة باسم الدعم الفني لانتزاع الموافقة.</p>
          </div>
          <div class="bg-[#161f30] border-t-4 border-purple-500 rounded-xl p-2.5">
            <div class="font-black text-purple-300 mb-1">☀️ SolarWinds (2020)</div>
            <p class="text-slate-300 leading-relaxed">هجوم <strong>سلسلة التوريد</strong>: زرع كود خبيث داخل تحديث رسمي موثّق فدخل 18,000 جهة تلقائياً.</p>
          </div>
        </div>

        <div class="bg-[#0b0f19] border border-white/10 rounded-xl p-3">
          <div class="font-black text-xs sm:text-sm text-amber-300 mb-2">🔗 الأنواع الأربعة للرابط الملغم (وكيف تحمي نفسك):</div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-slate-300">
            <div class="bg-[#161f30] p-2.5 rounded-xl"><strong class="text-rose-300">1. صفحات التصيّد (Phishing):</strong> نسخ تصميم بنك أو شركة شحن على نطاق مشابه لسرقة البطاقة ورمز OTP. <span class="text-emerald-300 block mt-0.5">🛡️ الحل: افحص النطاق قبل .com/.sa ولا تدخل من روابط SMS.</span></div>
            <div class="bg-[#161f30] p-2.5 rounded-xl"><strong class="text-amber-300">2. سرقة الجلسة (Session Hijacking):</strong> وسيط يلتقط تذكرة الدخول (Cookie) بعد إدخال OTP ليدخل حسابك. <span class="text-emerald-300 block mt-0.5">🛡️ الحل: استخدم Passkeys / بصمة الوجه وتطبيق البنك الرسمي.</span></div>
            <div class="bg-[#161f30] p-2.5 rounded-xl"><strong class="text-sky-300">3. تحميل برمجيات خبيثة (Malware):</strong> رابط ينزّل ملف <code dir="ltr">.apk</code> أو <code dir="ltr">.exe</code> يقرأ رسائل SMS البنكية بالخلفية. <span class="text-emerald-300 block mt-0.5">🛡️ الحل: ممنوع تثبيت تطبيقات من خارج المتجر الرسمي.</span></div>
            <div class="bg-[#161f30] p-2.5 rounded-xl"><strong class="text-purple-300">4. ثغرات اليوم الصفر (Zero-Click):</strong> استغلال ثغرة نادرة ومكلفة بالملايين داخل النظام نفسه. <span class="text-emerald-300 block mt-0.5">🛡️ الحل: حدّث iOS/macOS فور صدور أي تحديث أمني.</span></div>
          </div>
        </div>
      </div>

      <!-- 4. سجل التدقيق الأمني والتشغيلي الحي (Immutable Audit Log) -->
      <div class="bg-[#111827] border border-indigo-500/40 rounded-2xl p-3.5">
        <div class="flex justify-between items-center mb-2">
          <h3 class="font-black text-sm text-indigo-300">🧾 4. سجل التدقيق الأمني والتشغيلي الحي (Immutable Audit Log)</h3>
          <span id="audit-total-pill" class="text-[11px] bg-indigo-500/20 border border-indigo-400/40 text-indigo-200 px-2 py-0.5 rounded-lg font-black">0 حركة</span>
        </div>
        <div id="live-audit-list" class="max-h-64 overflow-y-auto custom-scroll space-y-1.5 pr-1"></div>
      </div>
    </section>

    <!-- ======================================================================= -->
    <!-- التبويب 5: الخرائط الذهنية الـ 4 + الدائرة السداسية + القبعات + SECI   -->
    <!-- ======================================================================= -->
    <section id="tab-mindmap" class="tab-panel hidden space-y-3">

      <!-- 1. الخرائط الذهنية الشعاعية الحية (4 خرائط بوزان متفاعلة) -->
      <div class="bg-[#111827] border border-sky-500/35 rounded-2xl p-3.5">
        <div class="flex flex-wrap justify-between items-center gap-2 mb-2.5">
          <h2 class="font-black text-sm sm:text-base text-sky-300">🧠 1. الخرائط الذهنية الشعاعية الحية (نموذج توني بوزان SVG)</h2>
          <span class="text-[11px] text-slate-400 font-bold">تتحدث تلقائياً بكل حركة في السكن ومَقسوم</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-1.5 mb-3">
          <button onclick="setMindmapScope('building')" id="btn-mm-building" class="mm-btn py-2 px-1 rounded-xl font-black text-xs border border-white/15 bg-[#161f30] text-slate-300">🏢 خريطة السكن الحية</button>
          <button onclick="setMindmapScope('room')" id="btn-mm-room" class="mm-btn py-2 px-1 rounded-xl font-black text-xs border border-white/15 bg-[#161f30] text-slate-300">🚪 الغرفة النشطة (<span id="mm-room-num">103</span>)</button>
          <button onclick="setMindmapScope('ecosystem')" id="btn-mm-ecosystem" class="mm-btn py-2 px-1 rounded-xl font-black text-xs border border-white/15 bg-[#161f30] text-slate-300">🌐 الترابط الشامل</button>
          <button onclick="setMindmapScope('evolution')" id="btn-mm-evolution" class="mm-btn py-2 px-1 rounded-xl font-black text-xs border border-white/15 bg-[#161f30] text-slate-300">⚖️ تطور النماذج 0←4</button>
        </div>
        <div id="live-buzan-svg-container" class="bg-[#080c16] border border-white/10 rounded-2xl p-2 overflow-hidden"></div>
      </div>

      <!-- 2. محاكي الدائرة السداسية للتفاعل المتشابك -->
      <div class="bg-[#111827] border border-emerald-500/35 rounded-2xl p-3.5 space-y-3">
        <div>
          <h3 class="font-black text-sm sm:text-base text-emerald-300">🎛️ 2. كيف تؤثر الضغطة الواحدة على الدائرة كاملة؟ (محاكي الأثر السداسي)</h3>
          <p class="text-xs text-slate-400 mt-0.5">اضغط أي حدث واقعي لتشاهد تفاعل المحاور الستة وتوصية محرك القرارات الخلفي:</p>
        </div>
        <div id="ripple-scn-buttons" class="grid grid-cols-1 sm:grid-cols-3 gap-1.5"></div>
        <div id="ripple-hex-svg" class="bg-[#080c16] border border-white/10 rounded-2xl p-2 overflow-hidden"></div>
        <div id="ripple-6-cards" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2"></div>
        <div id="ripple-advisor-row" class="grid grid-cols-1 lg:grid-cols-2 gap-2.5"></div>
      </div>

      <!-- 3. قبعات التفكير الست + محرك المعرفة SECI -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-3">
        <div class="bg-[#111827] border border-purple-500/35 rounded-2xl p-3.5">
          <h3 class="font-black text-sm text-purple-300 mb-2">🎩 3. قبعات التفكير الست (دي بونو — تحليل وضعك الحي الآن)</h3>
          <div class="grid grid-cols-6 gap-1.5 mb-2.5" id="six-hats-bar"></div>
          <div id="six-hats-output" class="bg-[#161f30] border border-white/10 rounded-xl p-3 text-xs sm:text-sm leading-relaxed"></div>
        </div>

        <div class="bg-[#111827] border border-emerald-500/35 rounded-2xl p-3.5 space-y-2">
          <h3 class="font-black text-sm text-emerald-300">📚 4. محرك تحويل المعرفة المؤسسية (SECI — نوناكا وتاكيوتشي)</h3>
          <p class="text-xs text-slate-400">حوّل خبرتك الضمنية إلى قاعدة مؤسسية صريحة (+25 XP وتنعكس فوراً في الخريطة):</p>
          <select id="seci-mode-select" class="w-full bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white">
            <option value="التنشئة الاجتماعية">1. التنشئة الاجتماعية (ملاحظة وممارسة ميدانية)</option>
            <option value="التخارج">2. التخارج (تحويل الحدس إلى قاعدة مكتوبة)</option>
            <option value="التراكم">3. التراكم (دمج بيانات الأدوار والأنظمة)</option>
            <option value="الاستيعاب">4. الاستيعاب (تحويل القاعدة لعادة يومية)</option>
          </select>
          <div class="flex gap-2">
            <input id="seci-lesson-input" type="text" placeholder="مثال: فحص صوبر د2 استباقياً كل 45 يوم"
              onkeydown="if(event.key==='Enter') addSeciLesson()"
              class="flex-1 bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white" />
            <button onclick="addSeciLesson()" class="bg-emerald-500 text-slate-950 font-black px-4 py-2 rounded-xl text-xs whitespace-nowrap">💾 حفظ</button>
          </div>
          <div id="seci-lessons-list" class="max-h-36 overflow-y-auto custom-scroll space-y-1.5 pt-1"></div>
        </div>
      </div>
    </section>

    <!-- ======================================================================= -->
    <!-- التبويب 6: تطور النماذج 0←4 + سجل التطهير + التواصل + مختبر عمر 15 سنة -->
    <!-- ======================================================================= -->
    <section id="tab-learn" class="tab-panel hidden space-y-4">

      <!-- 1. تطور النماذج الخمسة (0 ← 4) -->
      <div class="bg-[#111827] border border-amber-500/35 rounded-2xl p-3.5">
        <h2 class="font-black text-sm sm:text-base text-amber-300 mb-1">⚖️ 1. التطور المعماري الكامل: من الكود البدائي إلى المنظومة المحصّنة (0 ← 4)</h2>
        <p class="text-xs text-slate-400 mb-3">اضغط على أي مرحلة لترى التعديلات الدقيقة، مستوى الابتكار، ولماذا انتقلنا إليها:</p>
        <div id="model-selector-bar" class="grid grid-cols-2 sm:grid-cols-5 gap-1.5 mb-3"></div>
        <div id="model-detail-card"></div>
      </div>

      <!-- 2. سجل التطهير الهندسي (وش حذفنا / وش أبقينا / وش أضفنا) -->
      <div class="bg-[#111827] border border-white/15 rounded-2xl p-3.5">
        <h3 class="font-black text-sm sm:text-base text-sky-300 mb-2.5">✂️ 2. المراجعة الهندسية الصريحة (التحرر من التكلفة الغارقة Sunk Cost)</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-2.5 text-xs leading-relaxed">
          <div class="bg-rose-500/10 border border-rose-400/40 rounded-2xl p-3 space-y-1.5">
            <h4 class="font-black text-rose-300 text-sm">✂️ وش حذفنا وليش؟ (الحشو)</h4>
            <p>• <strong>تسجيل الوجبات ورفع الصور داخل الموقع:</strong> حُذفت لأن الواتساب يوثق اللحظي مجاناً ورفع الصور يبطئ السيرفر.</p>
            <p>• <strong>البطاقات النظرية داخل شاشة الممر:</strong> نُقلت لمختبر التعلم لتصفير العبء المعرفي أثناء المشي.</p>
            <p>• <strong>أزرار إيشيكاوا الأربعة تحت كل بطاقة:</strong> استُبدلت بقائمة منسدلة واحدة خفيفة لا تظهر إلا عند التكرار (قانون هيك).</p>
          </div>
          <div class="bg-sky-500/10 border border-sky-400/40 rounded-2xl p-3 space-y-1.5">
            <h4 class="font-black text-sky-300 text-sm">💎 وش أبقينا؟ (الركائز الذهبية)</h4>
            <p>• <strong>الشبكة المتبخرة (تشك تشك):</strong> إخفاء المنجز + قفز لأقرب غرفة بيضاء (تأثير زيجارنيك + فيتس).</p>
            <p>• <strong>سبت المُسلّم (?basket=1):</strong> حفظ كرامة الطالب وتحويل المخالفة لتعاون طوعي.</p>
            <p>• <strong>درع العدالة (🛡️) + إيموجي وأوردو:</strong> إنصاف إجرائي وتواصل فوري بلا سوء فهم.</p>
            <p>• <strong>الكتابة الذرية + مكدس تراجع 30 خطوة:</strong> أمان بيانات وأمان نفسي 100%.</p>
          </div>
          <div class="bg-emerald-500/10 border border-emerald-400/40 rounded-2xl p-3 space-y-1.5">
            <h4 class="font-black text-emerald-300 text-sm">🚀 وش أضفنا لـ 2026؟ (قفزة الكفاءة)</h4>
            <p>• <strong>الفرز المكاني للمراجعة (M2 ➔ د4):</strong> خفض حركة المصعد والدرج 50%.</p>
            <p>• <strong>الإملاء الصوتي السريع + تحقق الساكن (?verify=1):</strong> إغلاق حلقة الجودة الحقيقية.</p>
            <p>• <strong>التنبؤ الوقائي (باريتو) + تصعيد SLA 48س:</strong> وقاية بـ 20 ريال تمنع خسارة 400 ريال.</p>
            <p>• <strong>تحصين سيبراني كامل:</strong> قفل 3 محاولات، <code>escape()</code>، منع تجميد السلال، وسجل Audit.</p>
          </div>
        </div>
      </div>

      <!-- 3. المترجم الوسيط: هندسة التواصل لكل تخصص -->
      <div class="bg-[#111827] border border-purple-500/35 rounded-2xl p-3.5 space-y-2.5">
        <h3 class="font-black text-sm sm:text-base text-purple-300">🗣️ 3. المترجم الوسيط: كيف تخاطب كل تخصص بلغته الذهنية؟</h3>
        <div id="stakeholder-buttons" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-1.5"></div>
        <div id="stakeholder-playbook-card"></div>
      </div>

      <!-- 4. مختبر الاستيعاب العميق لعمر 15 سنة (بدون مغالطات التبسيط المخل) -->
      <div class="bg-[#111827] border border-emerald-500/40 rounded-2xl p-3.5 space-y-3">
        <div>
          <h3 class="font-black text-base text-emerald-300">🧠🔬 4. مختبر الاستيعاب العميق لعمر 15 سنة (بدون مغالطات التبسيط المخل)</h3>
          <p class="text-xs text-slate-300 mt-1 leading-relaxed">
            مصمم لعقل شاب ذكي في سن 15 سنة (مرحلة الثانوي): لغة عربية صافية ومباشرة بلا طفولية، ومبنية على 3 طبقات متكاملة لكل مبدأ:
            <span class="text-amber-300 font-black">🎯 الشرح المنطقي المباشر</span> +
            <span class="text-sky-300 font-black">🔬 الضابط العلمي والهندسي الدقيق</span> +
            <span class="text-rose-300 font-black">⚠️ مغالطة التبسيط المخل التي يجب تجنبها</span>.
          </p>
        </div>

        <!-- فلاتر التصنيف -->
        <div id="learn-filter-chips" class="flex flex-wrap gap-1.5"></div>

        <!-- بطاقات المفاهيم العشرة -->
        <div id="fifteen-year-old-cards" class="space-y-3"></div>
      </div>

    </section>

  </div>

  <script>
    // ==========================================================================
    // 1. الثوابت المركزية (خريطة سكن جامعة 3 - 90 غرفة + ثوابت الحالات)
    // ==========================================================================
    const FLOORS = {
      "1": { short: "M2", name: "الدور M2", urdu: "ایم ٹو فلور M2", count: 7 },
      "2": { short: "M",  name: "الدور M",  urdu: "ایم فلور M",     count: 7 },
      "3": { short: "د1", name: "الدور الأول", urdu: "پہلی منزل 1",  count: 19 },
      "4": { short: "د2", name: "الدور الثاني", urdu: "دوسری منزل 2", count: 19 },
      "5": { short: "د3", name: "الدور الثالث", urdu: "تیسری منزل 3", count: 19 },
      "6": { short: "د4", name: "الدور الرابع", urdu: "چوتھی منزل 4", count: 19 }
    };
    const TOTAL_ROOMS = 90;
    const ADMIN_PIN = "9900";
    const RESERVE_TIMEOUT_SEC = 15 * 60;

    const ST_CLEAN = "غرفة نظيفة (تخطي) 🌟";
    const ST_LOCKED = "🔒 مقفلة";
    const ST_COOKING = "🍳 يطبخ — ينزّله في السبت";
    const ST_BASKET = "📥 في سبت المُسلّم ✅";
    const ST_CHECK = "بانتظار التشيك";
    const ST_PEST_WAIT = "📦 بانتظار تسليم المبيد";
    const ST_PEST_LATE = "⚠️ لم يُسلّم المبيد بعد";
    const ST_DONE = "تم ✅";

    const REP_OPEN = "مفتوح";
    const REP_VERIFY = "بانتظار تأكيد الساكن 👍";
    const REP_FIXED = "تم الإصلاح";

    const VANISH_STATES = new Set([ST_CLEAN, ST_DONE, ST_BASKET]);
    const RESOLVED_STATES = new Set([ST_DONE, ST_BASKET, ST_CLEAN]);
    const REPLACEABLE_STATES = new Set([ST_CHECK, ST_COOKING, ST_PEST_WAIT, ST_PEST_LATE, ST_CLEAN, ST_LOCKED]);
    const VIOLATION_CATS = new Set(["سحب سخان", "إنذار نظافة", "سخان ونظافة", "تنزيل سخان"]);

    const ROOT_CAUSES_ISHIKAWA = [
      "غير محدد",
      "نقص تجهيزات بالمبنى",
      "عدم وضوح التعليمات",
      "تأخر صيانة سابقة",
      "تكرار مخالفة متعمدة"
    ];

    const MAINT_URDU = {
      "المكيف": "❄️ اے سی ٹھیک کرنا ہے",
      "تهريب خفيف": "💧 پانی لیکج / فلوٹ والو ٹھیک کرنا ہے",
      "كهرباء / فيش": "⚡ بجلی / ساکٹ ٹھیک کرنا ہے"
    };
    const MAINT_EMOJI = { "المكيف": "❄️", "تهريب خفيف": "💧", "كهرباء / فيش": "⚡" };

    // ==========================================================================
    // 2. الحالة الحية المشتركة بين التبويبات الستة (Single Source of Truth)
    // ==========================================================================
    const NOW = Date.now();
    const state = {
      activeTab: "rooms",
      selFloor: "1",
      selRoom: "103",
      showHidden: false,
      kioskMode: "none",
      kioskConfirmId: "",
      shieldBlockMsg: "",
      undoStack: [],
      history: {
        "غرفة 101 (الدور M2)_نظيفة": 1,
        "غرفة 102 (الدور M2)_تنزيل سخان": 1,
        "غرفة 103 (الدور M2)_المكيف": 1,
        "غرفة 304 (الدور الأول)_سحب سخان": 2,
        "غرفة 404 (الدور الثاني)_تهريب خفيف": 1,
        "غرفة 407 (الدور الثاني)_تهريب خفيف": 1
      },
      followups: [
        {
          id: "f101", room_code: "101", loc: "غرفة 101 (الدور M2)",
          cat: "نظيفة", detail: "نظيفة", ts: NOW - 2 * 3600000,
          state: ST_CLEAN, count: 1, not_done: false, root_cause: ""
        },
        {
          id: "f102", room_code: "102", loc: "غرفة 102 (الدور M2)",
          cat: "تنزيل سخان", detail: "سخان (يخلص طبخ وينزّله في السبت)", ts: NOW - 1 * 3600000,
          state: ST_COOKING, count: 1, not_done: false, root_cause: ""
        },
        {
          id: "f304", room_code: "304", loc: "غرفة 304 (الدور الأول)",
          cat: "سحب سخان", detail: "سحب سخان", ts: NOW - 4 * 86400000,
          state: ST_CHECK, count: 2, not_done: true, root_cause: "نقص تجهيزات بالمبنى"
        }
      ],
      repairs: [
        {
          id: "r103", room_code: "103", loc: "غرفة 103 (الدور M2)",
          item: "المكيف", ts: NOW - 5 * 3600000, status: REP_OPEN, repeat: 1
        },
        {
          id: "r404", room_code: "404", loc: "غرفة 404 (الدور الثاني)",
          item: "تهريب خفيف", ts: NOW - 14 * 3600000, status: REP_OPEN, repeat: 1
        },
        {
          id: "r407", room_code: "407", loc: "غرفة 407 (الدور الثاني)",
          item: "تهريب خفيف", ts: NOW - 20 * 3600000, status: REP_OPEN, repeat: 1
        }
      ],
      maqsoom: {
        title: "باقة العطور الفاخرة (عرض 2+2)",
        capacity: 4,
        bundleCost: 132,
        seatPrice: 33,
        retailPrice: 66,
        closed: false,
        adminUnlocked: false,
        pinFails: 0,
        bookedSeatId: "",
        seats: [
          {
            id: "ms1", name: "أبو داحم", phone4: "4412",
            delivery: "📦 خزائن RedBox", amount: 33, paid: true, reservedAt: NOW - 10 * 60000
          },
          {
            id: "ms2", name: "خالد الحربي", phone4: "8891",
            delivery: "🤝 استلام مباشر (جدة)", amount: 33, paid: false, reservedAt: NOW - 3 * 60000
          }
        ]
      },
      auditLog: [
        { time: "الآن - تهيئة", actor: "النظام", action: "SYSTEM_BOOT", target: "سكن 3 + مَقسوم", note: "تشغيل النواة الحتمية + رصد بؤرة سباكة في الدور الثاني" },
        { time: "منذ 5س", actor: "فارس العصيمي", action: "RECORD_MAINT", target: "غرفة 103 (الدور M2)", note: "❄️ المكيف (تفعيل درع العدالة 🛡️)" },
        { time: "منذ 1س", actor: "فارس العصيمي", action: "RECORD_DAILY", target: "غرفة 102 (الدور M2)", note: "🍳 يطبخ — ينزّله في سبت المُسلّم" }
      ],
      seciLessons: [
        { time: "اليوم", mode: "التخارج", text: "تفعيل درع العدالة يمنع الصدام مع الساكن المتضرر من عطل لم يُصلحه المشغّل." },
        { time: "أمس", mode: "التراكم", text: "تجميع بلاغات صوبر السباكة في الدور الثاني يوفر 95% من تكاليف التلف." }
      ],
      mindmapScope: "building",
      activeRippleScn: "plumbing_spike",
      selectedHat: 0,
      selectedModelIdx: 4,
      selectedStakeholder: "plumber",
      learnCategory: "الكل",
      lastRipple: null
    };

    // ==========================================================================
    // 3. دوال مساعدة أساسية (التعقيم ضد XSS، الوقت، الفهرسة، السجل التدقيقي)
    // ==========================================================================
    function escapeHtml(str) {
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    }

    function normalizeDigits(str) {
      const ar = "٠١٢٣٤٥٦٧٨٩";
      return String(str || "").replace(/[٠-٩]/g, d => ar.indexOf(d));
    }

    function shortRoom(raw) {
      const clean = normalizeDigits(raw).trim();
      const digits = clean.replace(/\D/g, "");
      return digits || clean;
    }

    function isValidRoom(rc) {
      if (rc.length === 3 && /^\d{3}$/.test(rc) && FLOORS[rc[0]]) {
        const n = parseInt(rc.slice(1), 10);
        return n >= 1 && n <= FLOORS[rc[0]].count;
      }
      return false;
    }

    function formatRoom(raw) {
      const rc = shortRoom(raw);
      return (rc.length >= 3 && FLOORS[rc[0]]) ? `غرفة ${rc} (${FLOORS[rc[0]].name})` : `غرفة ${rc}`;
    }

    function timeNowLabel() {
      const d = new Date();
      const h = d.getHours();
      const m = String(d.getMinutes()).padStart(2, "0");
      const s = String(d.getSeconds()).padStart(2, "0");
      return `${h}:${m}:${s}`;
    }

    function hoursSince(ts) { return ts ? Math.floor((Date.now() - ts) / 3600000) : 0; }
    function daysSince(ts) { return ts ? Math.floor((Date.now() - ts) / 86400000) : 0; }
    function isSlaBreached(ts) { return Boolean(ts && (Date.now() - ts) >= 48 * 3600000); }

    function logAudit(action, target, note, actor = "فارس العصيمي") {
      state.auditLog.unshift({
        time: timeNowLabel(),
        actor,
        action,
        target,
        note
      });
      if (state.auditLog.length > 200) state.auditLog.pop();
    }

    function setRipple(actionTitle, codeEffect, financeEffect, psychEffect, auditCode) {
      state.lastRipple = { actionTitle, codeEffect, financeEffect, psychEffect, auditCode };
      const strip = document.getElementById("live-ripple-strip");
      if (!strip) return;
      strip.classList.remove("ripple-flash");
      void strip.offsetWidth;
      strip.classList.add("ripple-flash");
      strip.innerHTML = `
        <span class="text-amber-300 font-black">⚡ أثر آخر ضغطة (${escapeHtml(actionTitle)}):</span>
        <span class="text-sky-300">⚙️ ${escapeHtml(codeEffect)}</span> •
        <span class="text-emerald-300">💰 ${escapeHtml(financeEffect)}</span> •
        <span class="text-purple-300">🧠 ${escapeHtml(psychEffect)}</span> •
        <span class="text-indigo-300">🧾 ${escapeHtml(auditCode)}</span>
      `;
    }

    function showToast(msg, type = "success") {
      const area = document.getElementById("toast-area");
      const cls = type === "warn"
        ? "bg-amber-500/20 border-amber-400 text-amber-200"
        : (type === "error"
          ? "bg-rose-500/20 border-rose-400 text-rose-200"
          : "bg-emerald-500/20 border-emerald-400 text-emerald-200");
      area.innerHTML = `<div class="${cls} border-2 rounded-xl px-3 py-2 mb-2.5 text-center font-black text-xs sm:text-sm ripple-flash">${msg}</div>`;
      clearTimeout(window._toastTimer);
      window._toastTimer = setTimeout(() => { if (area) area.innerHTML = ""; }, 4200);
    }

    function copyTextValue(text, msg = "📋 تم النسخ بنجاح!") {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(ta);
      showToast(msg);
    }

    function buildRoomIndex() {
      const idx = {};
      state.followups.forEach(f => {
        if (!idx[f.room_code]) idx[f.room_code] = { f: null, r: [] };
        idx[f.room_code].f = f;
      });
      state.repairs.forEach(r => {
        if (r.status === REP_OPEN || r.status === REP_VERIFY) {
          if (!idx[r.room_code]) idx[r.room_code] = { f: null, r: [] };
          idx[r.room_code].r.push(r);
        }
      });
      return idx;
    }

    function getJusticeShieldReasons(rc, idx) {
      const info = idx[shortRoom(rc)];
      if (!info) return [];
      const reasons = [];
      info.r.forEach(r => {
        if (r.status === REP_OPEN) reasons.push(`${MAINT_EMOJI[r.item] || "🛠️"} ${r.item}`);
      });
      if (info.f && (info.f.state === ST_PEST_WAIT || info.f.state === ST_PEST_LATE)) {
        reasons.push("🪲 مبيد معلق");
      }
      return reasons;
    }

    function isRoomVanished(rc, idx) {
      const info = idx[rc];
      if (!info || info.r.length > 0) return false;
      return Boolean(info.f && VANISH_STATES.has(info.f.state));
    }

    function getUnvisitedInFloor(flrCode, idx) {
      const maxR = FLOORS[flrCode].count;
      const list = [];
      for (let i = 1; i <= maxR; i++) {
        const rm = String(parseInt(flrCode, 10) * 100 + i);
        if (!idx[rm]) list.push(rm);
      }
      return list;
    }

    function compressRoomRanges(codes) {
      const nums = Array.from(new Set(codes.filter(c => /^\d+$/.test(c)).map(Number))).sort((a, b) => a - b);
      const parts = [];
      let i = 0;
      while (i < nums.length) {
        let start = nums[i], end = nums[i];
        while (i + 1 < nums.length && nums[i + 1] === end + 1) { end = nums[i + 1]; i++; }
        const span = end - start + 1;
        parts.push(span >= 3 ? `${start} إلى ${end}` : (span === 2 ? `${start}، ${end}` : `${start}`));
        i++;
      }
      return parts.join("، ");
    }

    function getPredictiveAlert() {
      const flrPlumb = {}, flrAc = {};
      state.repairs.forEach(r => {
        if (r.status !== REP_OPEN) return;
        const fc = r.room_code[0];
        if (!FLOORS[fc]) return;
        if (r.item === "تهريب خفيف") {
          flrPlumb[fc] = flrPlumb[fc] || [];
          flrPlumb[fc].push(r.room_code);
        } else if (r.item === "المكيف") {
          flrAc[fc] = flrAc[fc] || [];
          flrAc[fc].push(r.room_code);
        }
      });

      const topPlumb = Object.entries(flrPlumb).sort((a, b) => b[1].length - a[1].length)[0];
      if (topPlumb && topPlumb[1].length >= 2) {
        const [fc, rms] = topPlumb;
        const fname = FLOORS[fc].name;
        const prevC = rms.length * 20;
        const reacC = rms.length * 400;
        const roi = Math.round(((reacC - prevC) / prevC) * 100);
        return {
          kind: "plumbing",
          title: `💧 بؤرة سباكة في ${fname} (${rms.length} غرف: ${rms.join("، ")})`,
          meeting: `اجتماع وقوف 10 دقائق مع مهندس/فني السباكة + مسح صوبر السيفونات لغرف ${fname} دفعة واحدة.`,
          math: `تكلفة وقائية ~${prevC} ر.س (20/صوبر) تمنع تلف أسقف ومياه ~${reacC} ر.س (وفر صافي ${reacC - prevC} ر.س • عائد ${roi}%).`,
          waScript: `السلام عليكم يا مهندس السباكة 💧\nعندنا ${rms.length} غرف في *${fname}* (${rms.join("، ")}) فيها تهريب مياه (صوبر سيفون). جهّز معك ${rms.length + 2} عوامات صوبر وعدتك، نمسح الدور كامل في 15 دقيقة ونقفلها اليوم ✅`
        };
      }

      const topAc = Object.entries(flrAc).sort((a, b) => b[1].length - a[1].length)[0];
      if (topAc && topAc[1].length >= 2) {
        const [fc, rms] = topAc;
        const fname = FLOORS[fc].name;
        const prevC = rms.length * 30;
        const reacC = rms.length * 900;
        const roi = Math.round(((reacC - prevC) / prevC) * 100);
        return {
          kind: "ac",
          title: `❄️ بؤرة تكييف في ${fname} (${rms.length} غرف: ${rms.join("، ")})`,
          meeting: `تجميع بلاغات ${fname} في مسار واحد مع مهندس التكييف لتنظيف ليّ التصريف والفلاتر.`,
          math: `غسيل وقائي ~${prevC} ر.س (30/مكيف) يمنع احتراق كمبروسرات ~${reacC} ر.س (وفر صافي ${reacC - prevC} ر.س • عائد ${roi}%).`,
          waScript: `حياك الله يا مهندس التكييف ❄️\nجمعت لك بلاغات *${fname}* (${rms.join("، ")}) في مسار واحد لتوفير وقتك (غسيل تصريف / فحص كباستور). نبدأ بالدور الحين ونقفلها قبل تجاوز 48 ساعة ✅`
        };
      }
      return null;
    }

    function computeKpis() {
      const inspected = state.followups.filter(f => f.state !== ST_LOCKED);
      const checkedLocs = new Set(inspected.map(f => f.loc));
      const compliantLocs = new Set(inspected.filter(f => RESOLVED_STATES.has(f.state)).map(f => f.loc));
      const coveragePct = Math.round((checkedLocs.size / TOTAL_ROOMS) * 100);
      const compliancePct = checkedLocs.size ? Math.round((compliantLocs.size / checkedLocs.size) * 100) : 0;

      const slaReps = state.repairs.filter(r => r.status === REP_OPEN && isSlaBreached(r.ts)).length;
      const slaPests = state.followups.filter(f => (f.state === ST_PEST_WAIT || f.state === ST_PEST_LATE) && isSlaBreached(f.ts)).length;

      const basketCnt = state.followups.filter(f => f.state === ST_BASKET).length;
      const fixedCnt = state.repairs.filter(r => r.status === REP_FIXED).length;
      const paidSeats = state.maqsoom.seats.filter(s => s.paid);
      const realizedCash = paidSeats.reduce((acc, s) => acc + Number(s.amount || 0), 0);

      const xp = (compliantLocs.size * 15) + (basketCnt * 25) + (fixedCnt * 25) + (state.seciLessons.length * 25) + (paidSeats.length * 20);
      let levelTitle = "🌱 المستوى 1: التأسيس الذكي";
      if (xp >= 450) levelTitle = "🏆 المستوى 4: مهندس منظومات محصّنة";
      else if (xp >= 240) levelTitle = "🚀 المستوى 3: قيادة استباقية رشيقة";
      else if (xp >= 100) levelTitle = "🌟 المستوى 2: انطلاقة الجودة";

      // الدور الذهبي وبؤرة التركيز
      const flrClean = {}, flrIssues = {};
      inspected.forEach(f => {
        const fc = f.room_code[0];
        if (!FLOORS[fc]) return;
        const fn = FLOORS[fc].name;
        if (RESOLVED_STATES.has(f.state)) flrClean[fn] = (flrClean[fn] || 0) + 1;
        else flrIssues[fn] = (flrIssues[fn] || 0) + 1;
      });
      let goldenFloor = "";
      const sortedClean = Object.entries(flrClean).sort((a, b) => b[1] - a[1]);
      if (sortedClean.length && !flrIssues[sortedClean[0][0]]) {
        goldenFloor = `${sortedClean[0][0]} (${sortedClean[0][1]} غرفة ملتزمة)`;
      }
      const sortedIssues = Object.entries(flrIssues).sort((a, b) => b[1] - a[1]);
      const hotspotFloor = sortedIssues.length ? `${sortedIssues[0][0]} (${sortedIssues[0][1]} ملاحظة)` : "";

      const cookingCnt = state.followups.filter(f => f.state === ST_COOKING).length;
      const openRepsCnt = state.repairs.filter(r => r.status === REP_OPEN).length;
      const verifyRepsCnt = state.repairs.filter(r => r.status === REP_VERIFY).length;
      const pestsCnt = state.followups.filter(f => f.state === ST_PEST_WAIT || f.state === ST_PEST_LATE).length;
      const pendingCnt = state.followups.filter(f => f.state === ST_CHECK).length;

      return {
        checkedCount: checkedLocs.size,
        coveragePct,
        compliancePct,
        slaBreaches: slaReps + slaPests,
        realizedCash,
        totalReviews: cookingCnt + openRepsCnt + verifyRepsCnt + pestsCnt + pendingCnt,
        xp,
        levelTitle,
        goldenFloor,
        hotspotFloor
      };
    }

    // ==========================================================================
    // 4. منطق التبويب 1: سكن جامعة 3 (التسجيل، الصيانة، درع العدالة، الإملاء، الكيوسك)
    // ==========================================================================
    function advanceToNextUnvisited(currentRoom) {
      const rc = shortRoom(currentRoom);
      if (rc.length < 3 || !FLOORS[rc[0]]) return;
      const flrCode = rc[0];
      const idx = buildRoomIndex();
      const unvisited = getUnvisitedInFloor(flrCode, idx);
      if (unvisited.length > 0) {
        const curN = parseInt(rc, 10);
        unvisited.sort((a, b) => {
          const da = Math.abs(parseInt(a, 10) - curN);
          const db = Math.abs(parseInt(b, 10) - curN);
          return da !== db ? da - db : parseInt(a, 10) - parseInt(b, 10);
        });
        state.selRoom = unvisited[0];
      } else {
        showToast(`🎉 بطل! مررت على جميع غرف ${FLOORS[flrCode].name} بالكامل!`);
      }
    }

    function recordDaily(cat, label, targetRoom = "") {
      const rawRoom = (targetRoom || state.selRoom).trim();
      if (!rawRoom) return;
      state.shieldBlockMsg = "";
      const loc = formatRoom(rawRoom);
      const isStar = cat === "نظيفة";
      const isLocked = cat === "مقفلة";
      const isPest = cat === "مبيد";
      const isDrop = cat === "تنزيل سخان";

      // حاجز درع العدالة التلقائي 🛡️
      if (VIOLATION_CATS.has(cat)) {
        const idx = buildRoomIndex();
        const shieldReasons = getJusticeShieldReasons(rawRoom, idx);
        if (shieldReasons.length > 0) {
          state.shieldBlockMsg = `🛡️ درع العدالة (هرم ماسلو والعدالة الإجرائية) منع تسجيل «${label}» على ${loc}: يوجد طلب معلق عند المشغّل (${shieldReasons.join(" + ")}). أصلح العطل الأساسي أولاً!`;
          logAudit("SHIELD_BLOCKED", loc, `منع ${label} بسبب: ${shieldReasons.join(" + ")}`);
          setRipple(
            `تفعيل درع العدالة 🛡️ في ${rawRoom}`,
            "إيقاف برمجي للمخالفة لحين إغلاق الصيانة",
            "حماية سمعة المنشأة ومنع الشكاوى",
            "تطبيق هرم ماسلو والعدالة الإجرائية",
            "SHIELD_BLOCKED"
          );
          renderAll();
          return;
        }
      }

      const existingIdx = state.followups.findIndex(f => f.loc === loc && REPLACEABLE_STATES.has(f.state));
      if (existingIdx !== -1 && state.followups[existingIdx].cat === cat) {
        advanceToNextUnvisited(rawRoom);
        renderAll();
        return;
      }

      let replacedRec = null;
      if (existingIdx !== -1) {
        replacedRec = state.followups.splice(existingIdx, 1)[0];
        const oldHk = `${loc}_${replacedRec.cat}`;
        if (state.history[oldHk]) state.history[oldHk] = Math.max(0, state.history[oldHk] - 1);
      }

      const hk = `${loc}_${cat}`;
      let cnt = 1;
      if (!isLocked) {
        state.history[hk] = (state.history[hk] || 0) + 1;
        cnt = state.history[hk];
      }

      let initState = ST_CHECK, detailTxt = label;
      if (isLocked) { initState = ST_LOCKED; detailTxt = "مقفلة"; }
      else if (isPest) { initState = ST_PEST_WAIT; detailTxt = "دواء حشرات"; }
      else if (isDrop) { initState = ST_COOKING; detailTxt = "سخان (يخلص طبخ وينزّله في السبت)"; }
      else if (isStar) { initState = ST_CLEAN; detailTxt = "نظيفة"; }

      const fid = "f_" + Math.random().toString(36).slice(2, 8);
      state.followups.push({
        id: fid, room_code: shortRoom(rawRoom), loc, cat, detail: detailTxt,
        ts: Date.now(), state: initState, count: cnt,
        not_done: cnt >= 2 && !(isStar || isPest || isDrop || isLocked),
        root_cause: ""
      });

      state.undoStack.push({ type: "daily", fid, h_key: isLocked ? "" : hk, prev_room: rawRoom, replaced_rec: replacedRec });
      if (state.undoStack.length > 30) state.undoStack.shift();

      logAudit("RECORD_DAILY", loc, `${detailTxt} (مرّة ${cnt})`);
      setRipple(
        `${label} — غرفة ${shortRoom(rawRoom)}`,
        isStar ? "تبخير الغرفة + قفز لأقرب غرفة بيضاء O(N)" : (isPest ? "تفعيل SLA 48س + درع العدالة" : "تحديث فهرس الحالات + مكدس التراجع"),
        isStar ? "توفير 73% من زمن الجولة" : "رصد مبكر للمخاطر التشغيلية",
        isStar ? "تأثير زيجارنيك + قانون فيتس" : (isDrop ? "التعزيز الإيجابي وحفظ الكرامة" : "فصل النظام الأول عن الثاني"),
        "RECORD_DAILY"
      );

      advanceToNextUnvisited(rawRoom);
      renderAll();
    }

    function recordMaint(issueLabel, targetRoom = "") {
      const rawRoom = (targetRoom || state.selRoom).trim();
      if (!rawRoom) return;
      state.shieldBlockMsg = "";
      const loc = formatRoom(rawRoom);

      if (state.repairs.some(r => r.loc === loc && r.item === issueLabel && (r.status === REP_OPEN || r.status === REP_VERIFY))) {
        advanceToNextUnvisited(rawRoom);
        renderAll();
        return;
      }

      const hk = `${loc}_${issueLabel}`;
      state.history[hk] = (state.history[hk] || 0) + 1;
      const tid = "r_" + Math.random().toString(36).slice(2, 8);
      state.repairs.push({
        id: tid, room_code: shortRoom(rawRoom), loc, item: issueLabel,
        ts: Date.now(), status: REP_OPEN, repeat: state.history[hk]
      });

      state.undoStack.push({ type: "maint", tid, h_key: hk, prev_room: rawRoom });
      if (state.undoStack.length > 30) state.undoStack.shift();

      logAudit("RECORD_MAINT", loc, `${MAINT_EMOJI[issueLabel] || "🛠️"} ${issueLabel} (تفعيل درع العدالة 🛡️)`);
      setRipple(
        `بلاغ ${issueLabel} — غرفة ${shortRoom(rawRoom)}`,
        "تفعيل درع العدالة + ساعة SLA 48س + فحص باريتو",
        "التدخل الوقائي يوفر 90% من تكلفة التلف",
        "إيموجي + أوردو لإزالة العبء المعرفي عن الفني",
        "RECORD_MAINT"
      );

      advanceToNextUnvisited(rawRoom);
      renderAll();
    }

    function markRemainingFloorClean(flrCode) {
      const idx = buildRoomIndex();
      const unvisited = getUnvisitedInFloor(flrCode, idx);
      if (unvisited.length === 0) return;
      const fids = [], hkeys = [];
      unvisited.forEach(rm => {
        const loc = formatRoom(rm);
        const hk = `${loc}_نظيفة`;
        state.history[hk] = (state.history[hk] || 0) + 1;
        const fid = "f_" + Math.random().toString(36).slice(2, 8);
        state.followups.push({
          id: fid, room_code: rm, loc, cat: "نظيفة", detail: "نظيفة",
          ts: Date.now(), state: ST_CLEAN, count: state.history[hk], not_done: false, root_cause: ""
        });
        fids.push(fid);
        hkeys.push(hk);
      });
      state.undoStack.push({ type: "batch_clean", fids, h_keys: hkeys, prev_room: unvisited[0] });
      logAudit("BATCH_CLEAN", FLOORS[flrCode].name, `إنهاء ${unvisited.length} غرف نظيفة بلمسة واحدة`);
      setRipple(
        `إنهاء ${FLOORS[flrCode].name} بلمسة`,
        `إغلاق ${unvisited.length} غرف في تمريرة واحدة O(N)`,
        "توفير فوري للوقت التشغيلي",
        "قانون فيتس + مكافأة اكتمال الدور",
        "BATCH_CLEAN"
      );
      showToast(`🌟 تم إنهاء ${unvisited.length} غرف نظيفة في ${FLOORS[flrCode].name}!`);
      renderAll();
    }

    function fillAndRunCmd(cmd) {
      document.getElementById("quick-cmd-input").value = cmd;
      executeQuickCmd();
    }

    function executeQuickCmd() {
      const inputEl = document.getElementById("quick-cmd-input");
      const txt = normalizeDigits(inputEl.value).trim();
      const m = txt.match(/\b([1-6]\d{2})\b/);
      if (!m) { showToast("⚠️ اكتب رقم الغرفة الصحيح (مثل: 304 صوبر ومكيف)", "warn"); return; }
      const rm = m[1];
      if (!isValidRoom(rm)) { showToast(`⚠️ رقم الغرفة ${rm} غير موجود في خريطة الـ 90 غرفة`, "warn"); return; }

      selectRoom(rm, false);
      const executed = [];
      if (txt.includes("مكيف")) { recordMaint("المكيف", rm); executed.push("❄️ مكيف"); }
      if (["موية", "ماء", "تهريب", "صوبر", "سيفون"].some(w => txt.includes(w))) { recordMaint("تهريب خفيف", rm); executed.push("💧 موية/صوبر"); }
      if (["كهرباء", "فيش", "لمبة"].some(w => txt.includes(w))) { recordMaint("كهرباء / فيش", rm); executed.push("⚡ كهرباء"); }

      if (txt.includes("نظيفة")) { recordDaily("نظيفة", "نظيفة", rm); executed.push("🌟 نظيفة"); }
      else if (txt.includes("مقفلة")) { recordDaily("مقفلة", "مقفلة", rm); executed.push("🔒 مقفلة"); }
      else if (["مبيد", "دواء", "حشرات"].some(w => txt.includes(w))) { recordDaily("مبيد", "دواء", rm); executed.push("🪲 مبيد"); }
      else if (["يطبخ", "سبت"].some(w => txt.includes(w))) { recordDaily("تنزيل سخان", "سخان (يخلص طبخ وينزّله في السبت)", rm); executed.push("🍳 يطبخ"); }
      else if (txt.includes("سخان") && txt.includes("نظافة")) { recordDaily("سخان ونظافة", "سخان ونظافة", rm); executed.push("⚠️ سخان + نظافة"); }
      else if (txt.includes("سخان")) { recordDaily("سحب سخان", "سحب سخان", rm); executed.push("🔌 سحب سخان"); }
      else if (txt.includes("نظافة")) { recordDaily("إنذار نظافة", "نظافة", rm); executed.push("🗑️ نظافة"); }

      inputEl.value = "";
      if (executed.length > 0) {
        showToast(`🎙️ نُفّذ أمر الإملاء السريع لغرفة ${rm}: ${executed.join(" + ")}`);
      } else {
        showToast(`🚪 تم الانتقال لغرفة ${rm} — اختر الحالة بالأسفل`);
      }
      renderAll();
    }

    function markHeaterInBasket(fid, actor = "فارس العصيمي") {
      const f = state.followups.find(x => x.id === fid);
      if (f) {
        f.state = ST_BASKET;
        f.ts = Date.now();
        logAudit("BASKET_RETURN", f.loc, "تسليم السخان طوعياً في سبت المُسلّم", actor);
        setRipple(
          `سبت المُسلّم — ${f.room_code}`,
          "تحويل الحالة آلياً إلى ST_BASKET وتبخيرها",
          "خفض خطر الحريق بدون جهد ملاحقة",
          "نظرية تقرير المصير وحفظ كرامة الساكن",
          "BASKET_RETURN"
        );
        showToast(`📥 بطل يا راعي ${f.loc}! تم توثيق تسليم السخان بالسبت (+25 XP)`);
        renderAll();
      }
    }

    function undoLastAction() {
      if (state.undoStack.length === 0) return;
      state.shieldBlockMsg = "";
      const act = state.undoStack.pop();
      if (act.type === "daily") {
        state.followups = state.followups.filter(f => f.id !== act.fid);
        if (act.h_key && state.history[act.h_key]) state.history[act.h_key] = Math.max(0, state.history[act.h_key] - 1);
        if (act.replaced_rec) {
          state.followups.push(act.replaced_rec);
          if (act.replaced_rec.state !== ST_LOCKED) {
            const ok = `${act.replaced_rec.loc}_${act.replaced_rec.cat}`;
            state.history[ok] = (state.history[ok] || 0) + 1;
          }
        }
      } else if (act.type === "batch_clean") {
        const setIds = new Set(act.fids);
        state.followups = state.followups.filter(f => !setIds.has(f.id));
        act.h_keys.forEach(hk => { if (state.history[hk]) state.history[hk] = Math.max(0, state.history[hk] - 1); });
      } else if (act.type === "maint") {
        state.repairs = state.repairs.filter(r => r.id !== act.tid);
        if (act.h_key && state.history[act.h_key]) state.history[act.h_key] = Math.max(0, state.history[act.h_key] - 1);
      }
      logAudit("UNDO", formatRoom(act.prev_room || ""), `تراجع عن (${act.type})`);
      setRipple("↩️ تراجع فوري (Undo)", "استعادة الحالة السابقة من مكدس الـ 30 خطوة", "منع تسجيل أخطاء مكلفة", "توفير الأمان النفسي في الواجهة", "UNDO");
      if (act.prev_room) selectRoom(act.prev_room, false);
      showToast(`↩️ تم التراجع عن آخر حركة بنجاح`);
      renderAll();
    }

    function clearRoomStatus(roomNum) {
      const loc = formatRoom(roomNum);
      state.shieldBlockMsg = "";
      state.followups = state.followups.filter(f => f.loc !== loc);
      state.repairs = state.repairs.filter(r => !(r.loc === loc && (r.status === REP_OPEN || r.status === REP_VERIFY)));
      logAudit("CLEAR_ROOM", loc, "تصفير حالة الغرفة");
      setRipple(`🧹 مسح ${roomNum}`, "إعادة الغرفة للحالة البيضاء ⚪", "تحديث دقة التقارير", "مرونة التصحيح السريع", "CLEAR_ROOM");
      showToast(`🧹 تم تصفير حالة ${loc}`);
      renderAll();
    }

    function toggleKioskMode(mode) {
      state.kioskMode = state.kioskMode === mode ? "none" : mode;
      state.kioskConfirmId = "";
      renderRoomsTab();
    }

    function residentVerifyAction(repId, isOk, actor = "الساكن (?verify=1)") {
      const r = state.repairs.find(x => x.id === repId);
      if (!r) return;
      if (isOk) {
        r.status = REP_FIXED;
        logAudit("RESIDENT_VERIFIED_OK", r.loc, `تأكيد الساكن: ${r.item}`, actor);
        setRipple(`تأكيد الساكن 👍 — ${r.room_code}`, "إغلاق نهائي لحلقة الصيانة (REP_FIXED)", "اعتماد جودة إنجاز المقاول", "إشراك صوت العميل (TQM Closed-Loop)", "RESIDENT_VERIFIED_OK");
        showToast(`👍 شكراً يا راعي ${r.loc}! أُغلق البلاغ نهائياً (+25 XP)`);
      } else {
        r.status = REP_OPEN;
        r.repeat = (r.repeat || 1) + 1;
        r.ts = Date.now();
        logAudit("RESIDENT_REJECTED", r.loc, `إعادة فتح بلاغ (${r.item}) — مرّة ${r.repeat}`, actor);
        setRipple(`رفض الساكن 👎 — ${r.room_code}`, "إعادة فتح البلاغ ورفع الأولوية وتفعيل الدرع", "منع قبول إصلاح شكلي رديء", "حماية حق الساكن في خدمة متكاملة", "RESIDENT_REJECTED");
        showToast(`🛠️ أُعيد فتح بلاغ ${r.loc} كأولوية عاجلة (مرّة ${r.repeat})!`, "warn");
      }
      renderAll();
    }

    function selectFloor(flrCode) {
      state.selFloor = flrCode;
      state.shieldBlockMsg = "";
      const idx = buildRoomIndex();
      const unvisited = getUnvisitedInFloor(flrCode, idx);
      state.selRoom = unvisited.length > 0 ? unvisited[0] : `${flrCode}01`;
      renderAll();
    }

    function selectRoom(rm, shouldRender = true) {
      state.selRoom = rm;
      state.shieldBlockMsg = "";
      if (rm.length >= 3 && FLOORS[rm[0]]) state.selFloor = rm[0];
      if (shouldRender) renderAll();
    }

    function renderRoomsTab() {
      const idx = buildRoomIndex();
      const flrCode = state.selFloor;
      const flrInfo = FLOORS[flrCode];

      // 1. الأدوار
      document.getElementById("floors-bar").innerHTML = Object.entries(FLOORS).map(([code, info]) => {
        const cls = code === flrCode
          ? "bg-sky-500 text-slate-950 border-sky-300"
          : "bg-[#111827] text-slate-200 border-white/15 hover:border-sky-400/50";
        return `<button onclick="selectFloor('${code}')" class="${cls} py-2 rounded-xl font-black text-xs sm:text-sm border">${info.short}</button>`;
      }).join("");

      // 2. الشبكة المتبخرة
      const allRooms = [];
      for (let i = 1; i <= flrInfo.count; i++) allRooms.push(String(parseInt(flrCode, 10) * 100 + i));
      const hiddenRooms = allRooms.filter(rm => isRoomVanished(rm, idx));
      const visibleRooms = state.showHidden ? allRooms : allRooms.filter(rm => !hiddenRooms.includes(rm));

      const gridEl = document.getElementById("rooms-grid");
      if (visibleRooms.length === 0) {
        gridEl.innerHTML = `<div class="col-span-full bg-emerald-500/20 border-2 border-emerald-400 rounded-xl p-3 text-center font-black text-emerald-200 text-sm">🎉 ${flrInfo.name} منجز بالكامل (${flrInfo.count}/${flrInfo.count}) — يعود بيضاء تلقائياً بعد 5 أيام!</div>`;
      } else {
        gridEl.innerHTML = visibleRooms.map(rm => {
          const info = idx[rm];
          let lbl = rm;
          if (info) {
            if (info.r.length > 0) lbl = `🛡️ ${rm}`;
            else if (info.f) {
              const st = info.f.state;
              if (st === ST_LOCKED) lbl = `🔒 ${rm}`;
              else if (st === ST_DONE || st === ST_BASKET) lbl = `☑️ ${rm}`;
              else if (st === ST_COOKING) lbl = `🍳 ${rm}`;
              else if (info.f.not_done || info.f.count >= 2) lbl = `❗ ${rm}`;
              else if (info.f.cat === "نظيفة") lbl = `🟢 ${rm}`;
              else if (info.f.cat === "مبيد") lbl = `🟣 ${rm}`;
              else lbl = `🟠 ${rm}`;
            }
          }
          const btnCls = rm === state.selRoom
            ? "border-2 border-emerald-400 bg-emerald-500/30 text-emerald-50 shadow-md"
            : "border border-white/15 bg-[#161f30] text-slate-200 hover:border-white/30";
          return `<button onclick="selectRoom('${rm}')" class="${btnCls} py-2 rounded-xl font-black text-xs sm:text-sm">${lbl}</button>`;
        }).join("");
      }

      // 3. رادار الدور + زر الإنهاء الجماعي + زر إظهار/إخفاء المنجز
      const unvisited = getUnvisitedInFloor(flrCode, idx);
      document.getElementById("floor-radar").innerHTML = `
        <span>📍 ${flrInfo.name} | ✅ منجزة: <strong class="text-emerald-400">${hiddenRooms.length}/${flrInfo.count}</strong></span>
        <span>⚪ متبقي: <strong class="text-amber-300">${unvisited.length}</strong></span>
      `;

      document.getElementById("batch-clean-wrap").innerHTML = (unvisited.length >= 1 && unvisited.length <= 4)
        ? `<button onclick="markRemainingFloorClean('${flrCode}')" class="w-full py-2 rounded-xl bg-emerald-500/15 hover:bg-emerald-500/25 border border-dashed border-emerald-400 text-emerald-200 font-black text-xs">🌟 الباقي كله نظيف (${unvisited.length} غرف) — إنهاء الدور بلمسة واحدة</button>`
        : "";

      document.getElementById("vanish-toggle-wrap").innerHTML = hiddenRooms.length > 0
        ? `<button onclick="state.showHidden=!state.showHidden; renderRoomsTab();" class="w-full py-2 rounded-xl bg-[#0b0f19] border border-dashed border-slate-500 text-slate-300 font-bold text-xs">${state.showHidden ? `🙈 إخفاء الغرف المنجزة (${hiddenRooms.length})` : `👁️ إظهار الغرف المنجزة (${hiddenRooms.length})`}</button>`
        : "";

      // 4. شريط السخانات في هذا الدور
      const cookingInFloor = state.followups.filter(f => f.state === ST_COOKING && f.room_code.startsWith(flrCode));
      document.getElementById("floor-cooking-bar").innerHTML = cookingInFloor.length > 0
        ? `<div class="bg-yellow-500/10 border border-yellow-500/40 rounded-2xl p-2.5">
            <div class="text-xs font-black text-yellow-300 mb-1.5">🍳 بانتظار تسليم السخان في ${flrInfo.name} (${cookingInFloor.length}):</div>
            <div class="grid grid-cols-2 sm:grid-cols-3 gap-1.5">
              ${cookingInFloor.map(ch => `<button onclick="markHeaterInBasket('${ch.id}')" class="py-2 px-2 rounded-xl bg-yellow-500/20 border-2 border-yellow-400 text-yellow-100 font-black text-xs">📥 ${ch.room_code} بالسبت ✅</button>`).join("")}
            </div>
          </div>`
        : "";

      // 5. بطاقة الغرفة النشطة + درع العدالة
      const activeRm = state.selRoom;
      const rInfo = idx[activeRm];
      const statuses = [];
      if (rInfo) {
        if (rInfo.f) {
          const f = rInfo.f;
          if (f.state === ST_LOCKED) statuses.push("🔒 مقفلة (مررت عليها)");
          else if (f.state === ST_DONE) statuses.push("☑️ ضبطت وصارت نظيفة");
          else if (f.state === ST_BASKET) statuses.push(ST_BASKET);
          else if (f.state === ST_COOKING) statuses.push("🍳 يطبخ (ينزّله في السبت)");
          else if (f.cat === "نظيفة") statuses.push("🌟 نظيفة (تعود بيضاء بعد 5 أيام)");
          else if (f.cat === "مبيد") statuses.push(`🪲 دواء حشرات${isSlaBreached(f.ts) ? " 🚨+48س" : ""}`);
          else statuses.push(`🟠 ${f.detail}${f.count > 1 ? ` (مرّة ${f.count})` : ""}`);
        }
        rInfo.r.forEach(r => {
          const stTxt = r.status === REP_VERIFY ? " (بانتظار تأكيد الساكن 👍)" : (isSlaBreached(r.ts) ? " 🚨+48س" : "");
          statuses.push(`${MAINT_EMOJI[r.item] || "🛠️"} ${r.item}${stTxt}`);
        });
      }
      const hasStatus = statuses.length > 0;
      const shieldReasons = getJusticeShieldReasons(activeRm, idx);
      const isShielded = shieldReasons.length > 0;

      document.getElementById("room-hero-card").innerHTML = `
        <div class="${isShielded ? "bg-gradient-to-br from-blue-950 to-slate-900 border-2 border-sky-400" : "bg-gradient-to-br from-emerald-950 to-slate-900 border-2 border-emerald-500"} rounded-2xl p-3 text-center shadow-md">
          <div class="text-xl font-black text-white">🚪 ${formatRoom(activeRm)}</div>
          <div class="text-xs font-extrabold ${isShielded ? "text-sky-200" : "text-emerald-200"} mt-1">${hasStatus ? statuses.join(" | ") : "⚪ لم تُفحص بعد"}</div>
          ${isShielded ? `<div class="inline-block mt-1.5 bg-sky-500/20 border border-sky-400 text-sky-200 rounded-lg px-2.5 py-0.5 text-[11px] font-black">🛡️ درع العدالة مفعّل — محمية لحين إغلاق طلب المشغّل</div>` : ""}
        </div>
      `;

      document.getElementById("shield-block-box").innerHTML = state.shieldBlockMsg
        ? `<div class="bg-sky-500/20 border-2 border-sky-400 rounded-xl p-2.5 text-center font-black text-xs text-sky-100 ripple-flash">${escapeHtml(state.shieldBlockMsg)}</div>`
        : "";

      // 6. صف التحكم السفلي
      const bottomBtns = [
        `<button onclick="recordDaily('مقفلة', 'مقفلة')" class="py-2.5 rounded-xl bg-slate-700/40 border border-slate-500 text-slate-200 font-black text-xs">🔒 مقفلة</button>`
      ];
      if (state.undoStack.length > 0) {
        bottomBtns.push(`<button onclick="undoLastAction()" class="py-2.5 rounded-xl bg-rose-500/20 border border-rose-500 text-rose-200 font-black text-xs">↩️ رجوع (${state.undoStack.length})</button>`);
      }
      if (hasStatus) {
        bottomBtns.push(`<button onclick="clearRoomStatus('${activeRm}')" class="py-2.5 rounded-xl bg-slate-800 border border-slate-600 text-slate-300 font-black text-xs">🧹 مسح</button>`);
      }
      const bBar = document.getElementById("bottom-controls-bar");
      bBar.className = `grid grid-cols-${bottomBtns.length} gap-1.5 pt-1`;
      bBar.innerHTML = bottomBtns.join("");

      // 7. محاكي بوابات السكان الذاتية (?basket=1 و ?verify=1)
      const kBody = document.getElementById("kiosk-simulator-body");
      const btnB = document.getElementById("btn-kiosk-basket");
      const btnV = document.getElementById("btn-kiosk-verify");
      btnB.className = state.kioskMode === "basket"
        ? "px-3 py-1.5 rounded-xl text-xs font-black border-2 border-yellow-400 bg-yellow-500/35 text-white"
        : "px-3 py-1.5 rounded-xl text-xs font-black border border-yellow-400/60 bg-yellow-500/15 text-yellow-200";
      btnV.className = state.kioskMode === "verify"
        ? "px-3 py-1.5 rounded-xl text-xs font-black border-2 border-sky-400 bg-sky-500/35 text-white"
        : "px-3 py-1.5 rounded-xl text-xs font-black border border-sky-400/60 bg-sky-500/15 text-sky-200";

      if (state.kioskMode === "none") {
        kBody.innerHTML = "";
      } else if (state.kioskMode === "basket") {
        const waiting = state.followups.filter(f => f.state === ST_COOKING);
        kBody.innerHTML = `
          <div class="mt-2 bg-[#0b0f19] border-2 border-yellow-400/60 rounded-2xl p-3 space-y-2">
            <div class="text-center font-black text-sm text-yellow-200">📥 شاشة «سَبَت المُسلَّم» الذاتي (?basket=1) — مع تأكيد ثنائي ضد الانتحال</div>
            ${waiting.length === 0
              ? `<div class="text-center text-xs text-slate-400 py-2">لا توجد سخانات مطلوبة للتسليم حالياً ✅ (سجّل غرفة كـ «🍳 يطبخ» لتجربتها هنا)</div>`
              : waiting.map(item => state.kioskConfirmId === item.id
                  ? `<div class="bg-amber-500/15 border border-amber-400 rounded-xl p-2.5 text-center space-y-2">
                      <div class="text-xs font-black text-amber-200">⚠️ تأكيد أمني: هل أنت راعي ${item.loc} ووضعت السخان داخل السبت؟</div>
                      <div class="grid grid-cols-2 gap-2">
                        <button onclick="state.kioskConfirmId=''; markHeaterInBasket('${item.id}', 'الساكن (?basket=1)');" class="py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">✅ نعم، أؤكد التسليم</button>
                        <button onclick="state.kioskConfirmId=''; renderRoomsTab();" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">❌ إلغاء</button>
                      </div>
                    </div>`
                  : `<button onclick="state.kioskConfirmId='${item.id}'; renderRoomsTab();" class="w-full py-2.5 rounded-xl bg-yellow-500/20 border border-yellow-400 text-yellow-100 font-black text-xs">📥 ${item.loc} — حطيت السخان في السبت ✅</button>`
                ).join("")
            }
          </div>
        `;
      } else if (state.kioskMode === "verify") {
        const toVerify = state.repairs.filter(r => r.status === REP_VERIFY);
        kBody.innerHTML = `
          <div class="mt-2 bg-[#0b0f19] border-2 border-sky-400/60 rounded-2xl p-3 space-y-2">
            <div class="text-center font-black text-sm text-sky-200">👍 شاشة «تأكيد جودة الصيانة» للساكن (?verify=1 — Closed-Loop TQM)</div>
            ${toVerify.length === 0
              ? `<div class="text-center text-xs text-slate-400 py-2">لا توجد صيانات بانتظار تأكيد الساكن الآن ✅ (اذهب لتبويب «2️⃣ المراجعة» واضغط «✅ تصلّح» على أي بلاغ ليظهر هنا)</div>`
              : toVerify.map(rep => `
                  <div class="bg-sky-500/15 border border-sky-400/60 rounded-xl p-2.5">
                    <div class="font-black text-xs sm:text-sm text-white mb-2">${MAINT_EMOJI[rep.item] || "🛠️"} ${rep.loc} — ${rep.item}</div>
                    <div class="grid grid-cols-2 gap-2">
                      <button onclick="residentVerifyAction('${rep.id}', true)" class="py-2 rounded-xl bg-emerald-500 text-slate-950 font-black text-xs">👍 ضبط 100% (إغلاق نهائي)</button>
                      <button onclick="residentVerifyAction('${rep.id}', false)" class="py-2 rounded-xl bg-rose-500/25 border border-rose-400 text-rose-200 font-black text-xs">👎 لا زال عطلان (إعادة فتح)</button>
                    </div>
                  </div>
                `).join("")
            }
          </div>
        `;
      }
    }

    // ==========================================================================
    // 5. منطق التبويب 2: المراجعة المكانية + التنبؤ الوقائي + تقارير واتساب
    // ==========================================================================
    function renderReviewTab() {
      // 1. بطاقة التنبؤ الوقائي (باريتو 80/20)
      const pred = getPredictiveAlert();
      document.getElementById("predictive-maint-panel").innerHTML = pred
        ? `<div class="bg-gradient-to-br from-purple-950/90 to-slate-900 border-2 border-amber-400 rounded-2xl p-3.5 space-y-1.5 shadow-lg">
            <div class="flex flex-wrap justify-between items-center gap-2">
              <span class="font-black text-sm text-amber-300">🔮 محرك التنبؤ الوقائي والقرارات الخلفية (باريتو 80/20)</span>
              <span class="text-[10px] bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2 py-0.5 rounded-lg font-black">توصية نشطة تلقائياً</span>
            </div>
            <div class="text-xs sm:text-sm font-black text-white">• البؤرة المكتشفة: ${pred.title}</div>
            <div class="text-xs text-slate-200">• <strong>القرار المقترح:</strong> ${pred.meeting}</div>
            <div class="text-xs text-emerald-300 font-extrabold">• الجدوى المالية (ROI): ${pred.math}</div>
            <button onclick="showWaPreview('preventive')" class="mt-1.5 py-2 px-3 rounded-xl bg-amber-500 text-slate-950 font-black text-xs">🔧 عرض ونسخ رسالة المسح الوقائي للمهندس</button>
          </div>`
        : `<div class="bg-[#111827] border border-white/10 rounded-2xl p-3 text-xs text-slate-400 font-bold">🔮 محرك التنبؤ الوقائي يراقب الأعطال: حالياً لا توجد بؤرة سباكة أو تكييف (≥2 في نفس الدور).</div>`;

      // 2. قوائم المراجعة المرتبة مكانياً
      const container = document.getElementById("review-content-area");
      const blocks = [];

      const cooking = state.followups.filter(f => f.state === ST_COOKING).sort((a, b) => a.room_code.localeCompare(b.room_code));
      const verifyReps = state.repairs.filter(r => r.status === REP_VERIFY).sort((a, b) => a.room_code.localeCompare(b.room_code));
      const pests = state.followups.filter(f => f.state === ST_PEST_WAIT || f.state === ST_PEST_LATE).sort((a, b) => a.room_code.localeCompare(b.room_code));
      const openReps = state.repairs.filter(r => r.status === REP_OPEN).sort((a, b) => a.room_code.localeCompare(b.room_code));
      const pending = state.followups.filter(f => f.state === ST_CHECK).sort((a, b) => a.room_code.localeCompare(b.room_code));
      const resolved = state.followups.filter(f => f.state === ST_DONE || f.state === ST_BASKET);

      if (cooking.length > 0) {
        blocks.push(`<h3 class="font-black text-sm text-yellow-300">🍳 1. بانتظار وضعه في سبت المُسلّم (${cooking.length})</h3>`);
        cooking.forEach(dh => {
          blocks.push(`
            <div class="bg-amber-500/15 border-2 border-amber-400 rounded-2xl p-3">
              <div class="font-black text-sm text-white mb-2">🍳 ${dh.loc} — كان يطبخ (ينزّله في السبت)</div>
              <div class="grid grid-cols-2 gap-2">
                <button onclick="markHeaterInBasket('${dh.id}')" class="py-2 rounded-xl bg-emerald-500/25 border border-emerald-400 text-emerald-200 font-black text-xs">📥 حطّه بالسبت ✅</button>
                <button onclick="escalateHeater('${dh.id}')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">❌ ما نزّله (تحويل سحب)</button>
              </div>
            </div>
          `);
        });
      }

      if (verifyReps.length > 0) {
        blocks.push(`<h3 class="font-black text-sm text-sky-300">👍 2. بانتظار تأكيد الساكن (?verify=1 — إغلاق حلقة الجودة) (${verifyReps.length})</h3>`);
        verifyReps.forEach(vr => {
          blocks.push(`
            <div class="bg-sky-500/15 border-2 border-sky-400 rounded-2xl p-3">
              <div class="flex flex-wrap justify-between items-center gap-2 mb-2">
                <div class="font-black text-sm text-white">${MAINT_EMOJI[vr.item] || "🛠️"} ${vr.loc} — ${vr.item} (أفاد الفني بالإصلاح)</div>
                <button onclick="switchTab('rooms'); state.kioskMode='verify'; renderRoomsTab();" class="bg-sky-400/25 border border-sky-300 text-sky-100 px-2 py-0.5 rounded-lg text-[11px] font-black">📱 افتح في بوابة ?verify=1</button>
              </div>
              <div class="grid grid-cols-2 gap-2">
                <button onclick="residentVerifyAction('${vr.id}', true, 'اعتماد المشرف')" class="py-2 rounded-xl bg-emerald-500/25 border border-emerald-400 text-emerald-200 font-black text-xs">✅ اعتماد الإغلاق النهائي</button>
                <button onclick="residentVerifyAction('${vr.id}', false, 'المشرف (رفض الإصلاح)')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">❌ لا زال عطلان (إعادة فتح)</button>
              </div>
            </div>
          `);
        });
      }

      if (pests.length > 0 || openReps.length > 0) {
        blocks.push(`<h3 class="font-black text-sm text-purple-300">👷 3. عند المشغّل — مرتبة مكانياً حسب الدور + مراقبة SLA 48س</h3>`);
        let lastFlr = "";
        const combined = [
          ...pests.map(p => ({ kind: "pest", room_code: p.room_code, obj: p })),
          ...openReps.map(r => ({ kind: "rep", room_code: r.room_code, obj: r }))
        ].sort((a, b) => a.room_code.localeCompare(b.room_code));

        combined.forEach(entry => {
          const fc = entry.room_code[0];
          if (FLOORS[fc] && fc !== lastFlr) {
            blocks.push(`<div class="bg-slate-800 border-r-4 border-sky-400 rounded-lg px-3 py-1 text-xs font-black text-sky-200">📍 ${FLOORS[fc].name}</div>`);
            lastFlr = fc;
          }
          if (entry.kind === "pest") {
            const p = entry.obj;
            const hrs = hoursSince(p.ts);
            const breached = isSlaBreached(p.ts);
            blocks.push(`
              <div class="${breached || p.state === ST_PEST_LATE ? "bg-rose-500/20 border-2 border-rose-500" : "bg-purple-500/15 border border-purple-400/60"} rounded-2xl p-3">
                <div class="flex justify-between items-start gap-2">
                  <div>
                    <div class="font-black text-sm">🪲 ${p.loc} — دواء حشرات ${p.state === ST_PEST_LATE ? "<span class='text-rose-300'>• ⚠️ لم يُسلّم</span>" : ""}</div>
                    <div class="text-xs mt-0.5 ${breached ? "text-rose-300 font-black" : "text-purple-200"}">${breached ? `🚨 تجاوز مهلة 48 ساعة (${hrs}س)` : `⏳ منذ ${hrs} ساعة`} • 🛡️ درع العدالة مفعّل</div>
                  </div>
                  ${!breached ? `<button onclick="simulateDelay('pest','${p.id}')" class="bg-rose-500/25 border border-rose-400 text-rose-200 px-2 py-1 rounded-lg text-[10px] font-black whitespace-nowrap">⏱️ محاكاة تأخير +48س</button>` : ""}
                </div>
                <div class="grid grid-cols-2 gap-2 mt-2">
                  <button onclick="deliverPest('${p.id}')" class="py-2 rounded-xl bg-emerald-500/25 border border-emerald-400 text-emerald-200 font-black text-xs">✅ وصل (ابدأ مراجعة 3 أيام)</button>
                  <button onclick="markPestLate('${p.id}')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">❌ ما وصل</button>
                </div>
              </div>
            `);
          } else {
            const r = entry.obj;
            const hrs = hoursSince(r.ts);
            const breached = isSlaBreached(r.ts);
            blocks.push(`
              <div class="${breached || r.repeat >= 2 ? "bg-rose-500/20 border-2 border-rose-500" : "bg-sky-500/15 border border-sky-400/60"} rounded-2xl p-3">
                <div class="flex justify-between items-start gap-2">
                  <div>
                    <div class="font-black text-sm">${MAINT_EMOJI[r.item] || "🛠️"} ${r.loc} — ${r.item} ${r.repeat > 1 ? `<span class="text-rose-300">• ❗ مرّة ${r.repeat}</span>` : ""}</div>
                    <div class="text-xs mt-0.5 ${breached ? "text-rose-300 font-black" : "text-sky-200"}">${breached ? `🚨 تجاوز مهلة 48 ساعة (${hrs}س)` : `⏳ منذ ${hrs} ساعة`} • 🛡️ درع العدالة مفعّل</div>
                  </div>
                  ${!breached ? `<button onclick="simulateDelay('rep','${r.id}')" class="bg-rose-500/25 border border-rose-400 text-rose-200 px-2 py-1 rounded-lg text-[10px] font-black whitespace-nowrap">⏱️ محاكاة تأخير +48س</button>` : ""}
                </div>
                <div class="grid grid-cols-2 gap-2 mt-2">
                  <button onclick="markRepairToVerify('${r.id}')" class="py-2 rounded-xl bg-emerald-500/25 border border-emerald-400 text-emerald-200 font-black text-xs">✅ تصلّح (تحويل لتأكيد الساكن 👍)</button>
                  <button onclick="repeatRepair('${r.id}')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">❌ ما تصلّح</button>
                </div>
              </div>
            `);
          }
        });
      }

      if (pending.length > 0) {
        blocks.push(`<h3 class="font-black text-sm text-amber-300">🔍 4. مراجعة المخالفات (مرتبة حسب الدور + قائمة إيشيكاوا المدمجة)</h3>`);
        let lastFlrV = "";
        pending.forEach(f => {
          const fc = f.room_code[0];
          if (FLOORS[fc] && fc !== lastFlrV) {
            blocks.push(`<div class="bg-slate-800 border-r-4 border-amber-400 rounded-lg px-3 py-1 text-xs font-black text-amber-200">📍 ${FLOORS[fc].name}</div>`);
            lastFlrV = fc;
          }
          const isRep = f.not_done || f.count >= 2;
          blocks.push(`
            <div class="${isRep ? "bg-rose-500/15 border-2 border-rose-500/70" : "bg-[#111827] border border-white/15"} rounded-2xl p-3">
              <div class="font-black text-sm">${f.loc} — ${f.detail} ${f.count > 1 ? `<span class="text-rose-300">• ❗ مرّة ${f.count}</span>` : ""}</div>
              <div class="text-xs text-amber-300 mt-0.5">🔔 مرّ ${daysSince(f.ts)} أيام</div>
              ${isRep ? `
                <div class="mt-2">
                  <select onchange="updateIshikawa('${f.id}', this.value)" class="w-full bg-[#161f30] border border-indigo-400/60 rounded-xl px-2.5 py-1.5 text-xs font-bold text-white">
                    ${ROOT_CAUSES_ISHIKAWA.map(rc => `<option value="${rc}" ${(f.root_cause || "غير محدد") === rc ? "selected" : ""}>🐟 السبب الجذري (إيشيكاوا): ${rc}</option>`).join("")}
                  </select>
                </div>
              ` : ""}
              <div class="grid grid-cols-2 gap-2 mt-2">
                <button onclick="resolveViolation('${f.id}')" class="py-2 rounded-xl bg-emerald-500/25 border border-emerald-400 text-emerald-200 font-black text-xs">✅ تم (ضبطت)</button>
                <button onclick="repeatViolation('${f.id}')" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400 text-rose-200 font-black text-xs">❌ ما تم</button>
              </div>
            </div>
          `);
        });
      }

      if (resolved.length > 0) {
        blocks.push(`<h3 class="font-black text-sm text-emerald-300 pt-1">✅ منجز ومغلق (${resolved.length})</h3>`);
        resolved.slice().reverse().forEach(res => {
          blocks.push(`<div class="bg-emerald-500/15 border border-emerald-500/50 rounded-xl px-3 py-2 text-xs font-bold text-emerald-200">✅ <b>${res.loc}</b> — ${res.detail} (${res.state})</div>`);
        });
      }

      if (blocks.length === 0) {
        blocks.push(`<div class="bg-emerald-500/20 border border-emerald-400 rounded-2xl p-4 text-center font-black text-emerald-200">🏆 ممتاز! لا توجد غرف تحتاج مراجعة الآن</div>`);
      }
      container.innerHTML = blocks.join("");
    }

    function escalateHeater(id) {
      const f = state.followups.find(x => x.id === id);
      if (f) {
        f.cat = "سحب سخان"; f.detail = "سحب سخان (ما نزّله في السبت)"; f.state = ST_CHECK; f.count += 1; f.not_done = true; f.ts = Date.now();
        logAudit("ESCALATE_HEATER", f.loc, "تحويل إلى سحب سخان لعدم التسليم");
        renderAll();
      }
    }
    function simulateDelay(type, id) {
      const pastTs = Date.now() - (50 * 3600000);
      if (type === "pest") { const p = state.followups.find(x => x.id === id); if (p) { p.ts = pastTs; logAudit("SLA_BREACH_SIM", p.loc, "تجاوز 50 ساعة على تسليم المبيد"); } }
      else { const r = state.repairs.find(x => x.id === id); if (r) { r.ts = pastTs; logAudit("SLA_BREACH_SIM", r.loc, `تجاوز 50 ساعة على صيانة ${r.item}`); } }
      setRipple("تصعيد SLA (+48س) 🚨", "حساب الفارق الزمني وتلوين البطاقة بالأحمر", "توثيق تأخر المقاول لحسم المستخلص", "إبراز الاختناقات في اجتماع الوقوف", "SLA_BREACH_SIM");
      showToast("🚨 تمت محاكاة مرور 50 ساعة — لاحظ تصعيد SLA الأحمر في الشريط العلوي والتقرير!", "warn");
      renderAll();
    }
    function deliverPest(id) {
      const p = state.followups.find(x => x.id === id);
      if (p) { p.state = ST_CHECK; p.ts = Date.now(); logAudit("PEST_DELIVERED", p.loc, "وصول المبيد ورفع درع العدالة"); renderAll(); }
    }
    function markPestLate(id) {
      const p = state.followups.find(x => x.id === id);
      if (p) { p.state = ST_PEST_LATE; logAudit("PEST_DELAYED", p.loc, "تأكيد عدم وصول المبيد"); renderAll(); }
    }
    function markRepairToVerify(id) {
      const r = state.repairs.find(x => x.id === id);
      if (r) {
        r.status = REP_VERIFY;
        logAudit("REPAIR_TO_VERIFY", r.loc, `تحويل ${r.item} لبوابة تأكيد الساكن (?verify=1)`);
        setRipple(`تحويل لتأكيد الساكن 👍 — ${r.room_code}`, "الانتقال لحالة REP_VERIFY بدل الإغلاق المباشر", "منع صرف مستحقات إصلاح غير مكتمل", "إغلاق حلقة الجودة التشاركية (TQM)", "REPAIR_TO_VERIFY");
        showToast(`👍 نُقل بلاغ ${r.loc} إلى بوابة تأكيد الساكن (?verify=1)`);
        renderAll();
      }
    }
    function repeatRepair(id) {
      const r = state.repairs.find(x => x.id === id);
      if (r) { r.repeat += 1; logAudit("REPAIR_PENDING", r.loc, `تأخر صيانة ${r.item} — مرّة ${r.repeat}`); renderAll(); }
    }
    function updateIshikawa(id, val) {
      const f = state.followups.find(x => x.id === id);
      if (f) { f.root_cause = val === "غير محدد" ? "" : val; logAudit("ISHIKAWA_CAUSE", f.loc, f.root_cause || "مسح السبب"); renderAll(); }
    }
    function resolveViolation(id) {
      const f = state.followups.find(x => x.id === id);
      if (f) { f.state = ST_DONE; f.not_done = false; f.ts = Date.now(); logAudit("CHECK_RESOLVED", f.loc, f.detail); renderAll(); }
    }
    function repeatViolation(id) {
      const f = state.followups.find(x => x.id === id);
      if (f) { f.count += 1; f.not_done = true; f.ts = Date.now(); logAudit("CHECK_REPEAT", f.loc, `مرّة ${f.count}`); renderAll(); }
    }

    function showWaPreview(type) {
      const box = document.getElementById("wa-preview-box");
      const pre = document.getElementById("wa-preview-text");
      box.classList.remove("hidden");

      if (type === "operator") {
        const pests = state.followups.filter(f => f.state === ST_PEST_WAIT || f.state === ST_PEST_LATE).sort((a, b) => a.room_code.localeCompare(b.room_code));
        const reps = state.repairs.filter(r => r.status === REP_OPEN).sort((a, b) => a.room_code.localeCompare(b.room_code));
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*",
          "المشرف: *فارس العصيمي* | سپروائزر: *فارس العصيمي*"
        ];
        if (pests.length > 0) {
          lines.push(`\n*🪲 دواء حشرات (${pests.length}) — (کیڑے مار دوا):*`);
          pests.forEach(p => {
            const flr = FLOORS[p.room_code[0]];
            const urg = isSlaBreached(p.ts) ? " 🚨 *(متأخر +48س)*" : "";
            lines.push(`• 🪲 *${p.room_code}* (${flr.name} / ${flr.urdu})${urg} — ✅ نعم | ❌ لا`);
          });
        }
        if (reps.length > 0) {
          lines.push(`\n*🛠️ صيانة مطلوبة (${reps.length}) — (مرمت کا کام):*`);
          reps.forEach(r => {
            const flr = FLOORS[r.room_code[0]];
            const urg = isSlaBreached(r.ts) ? " 🚨 *(متأخر +48س)*" : "";
            lines.push(`• ${MAINT_EMOJI[r.item]} *${r.room_code}* (${flr.urdu}) : *${r.item}* (${MAINT_URDU[r.item]})${urg} — ✅ نعم | ❌ لا`);
          });
        }
        if (pests.length === 0 && reps.length === 0) lines.push("\nلا توجد طلبات معلقة عند المشغّل حالياً ✅");
        lines.push("\n📲 *رد برقم الغرفة + ✅ عند الانتهاء | کمرہ نمبر + ✅ لکھ کر ریپلائی کریں*");
        pre.textContent = lines.join("\n");
      } else if (type === "preventive") {
        const pred = getPredictiveAlert();
        pre.textContent = pred
          ? pred.waScript
          : "✅ لا توجد حالياً بؤرة صيانة متكررة (≥2 بنفس الدور) تستدعي مسحاً وقائياً.";
      } else {
        const kpi = computeKpis();
        const cleanCodes = state.followups.filter(f => f.cat === "نظيفة").map(f => f.room_code);
        const viols = state.followups.filter(f => f.state === ST_CHECK);
        const cooking = state.followups.filter(f => f.state === ST_COOKING);
        const openReps = state.repairs.filter(r => r.status === REP_OPEN);
        const lines = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          "🏢 *سكن جامعة 3* — المشرف: *فارس العصيمي*",
          `📊 *المؤشرات:* التغطية *${kpi.checkedCount}/90* (${kpi.coveragePct}%) | الالتزام: *${kpi.compliancePct}%* | للمتابعة: *${kpi.totalReviews}*`
        ];
        if (kpi.goldenFloor) lines.push(`🏆 *الدور الذهبي:* ${kpi.goldenFloor}`);
        if (kpi.hotspotFloor) lines.push(`🎯 *بؤرة التركيز (80/20):* ${kpi.hotspotFloor}`);
        if (kpi.slaBreaches > 0) lines.push(`🚨 *متأخرات المشغّل (+48س SLA):* ${kpi.slaBreaches} بلاغ`);
        if (cooking.length > 0) lines.push(`\n🍳 *يطبخ (بانتظار سبت المُسلّم — ${cooking.length}):* ${compressRoomRanges(cooking.map(x => x.room_code))}`);
        if (viols.length > 0) {
          lines.push(`\n⚠️ *مخالفات قيد المتابعة (${viols.length}):*`);
          viols.forEach(v => lines.push(`  • ${v.room_code}: ${v.detail}${v.count > 1 ? ` (مرّة ${v.count})` : ""}${v.root_cause ? ` [السبب: ${v.root_cause}]` : ""}`));
        }
        if (openReps.length > 0) {
          lines.push(`\n🛠️ *صيانة مفتوحة (${openReps.length}):* ${openReps.map(r => `${r.room_code} (${MAINT_EMOJI[r.item]} ${r.item})`).join("، ")}`);
        }
        if (cleanCodes.length > 0) lines.push(`\n🌟 *الغرف النظيفة (${cleanCodes.length}):* ${compressRoomRanges(cleanCodes)}`);
        pre.textContent = lines.join("\n");
      }
    }

    // ==========================================================================
    // 6. منطق التبويب 3: مَقسوم وحارس السيولة + نقطة التعادل المعدلة بالمخاطر
    // ==========================================================================
    function purgeExpiredMaqsoomSeats(silent = true) {
      const m = state.maqsoom;
      if (m.closed) return 0;
      const now = Date.now();
      const kept = [];
      let dropped = 0;
      m.seats.forEach(s => {
        const ageSec = (now - s.reservedAt) / 1000;
        if (s.paid || ageSec <= RESERVE_TIMEOUT_SEC) kept.push(s);
        else dropped++;
      });
      if (dropped > 0) {
        m.seats = kept;
        if (!kept.some(s => s.id === m.bookedSeatId)) m.bookedSeatId = "";
        logAudit("MAQSOOM_AUTO_EXPIRE", "سلة 2+2", `إسقاط ${dropped} مقعد منتهي المهلة (15 دقيقة) تلقائياً`, "حارس السيولة");
        setRipple(`إسقاط تلقائي (${dropped} مقعد)`, "تحرير المقاعد غير المؤكدة آلياً بعد 15 دقيقة", "منع تجميد السلة بحجوزات وهمية", "تطبيق الندرة الزمنية الحقيقية", "MAQSOOM_AUTO_EXPIRE");
        if (!silent) showToast(`⏳ تم تحرير ${dropped} مقعد تلقائياً لانتهاء مهلة الـ 15 دقيقة!`, "warn");
      }
      return dropped;
    }

    function simulateMaqsoomTimeout() {
      const pending = state.maqsoom.seats.filter(s => !s.paid);
      if (pending.length === 0) {
        showToast("لا توجد مقاعد معلّقة غير مدفوعة حالياً لمحاكاة انتهاء مهلتها.", "warn");
        return;
      }
      pending.forEach(s => { s.reservedAt = Date.now() - (RESERVE_TIMEOUT_SEC + 10) * 1000; });
      purgeExpiredMaqsoomSeats(false);
      renderAll();
    }

    function bookMaqsoomSeat() {
      const m = state.maqsoom;
      purgeExpiredMaqsoomSeats(true);
      const nameRaw = document.getElementById("maq-name-in").value.trim();
      const phoneRaw = normalizeDigits(document.getElementById("maq-phone-in").value).trim();
      const deliv = document.getElementById("maq-deliv-in").value;

      if (!nameRaw || !/^\d{4}$/.test(phoneRaw)) {
        showToast("⚠️ أدخل الاسم وآخر 4 أرقام صحيحة من الجوال.", "warn");
        return;
      }
      if (m.seats.some(s => s.phone4 === phoneRaw)) {
        showToast("⚠️ هذا الرقم مسجل مسبقاً في السلة الحالية (حماية منع التجميد Rate-Limit).", "error");
        logAudit("RATE_LIMIT_BLOCK", "مَقسوم", `منع حجز مكرر للرقم **${phoneRaw}`, "درع الحماية");
        renderAll();
        return;
      }
      if (m.seats.length >= m.capacity) {
        showToast("عذراً، اكتملت السلة للتو!", "error");
        return;
      }

      const hadHtmlTags = /[<>]/.test(nameRaw);
      const newId = "ms_" + Math.random().toString(36).slice(2, 7);
      m.seats.push({
        id: newId,
        name: nameRaw,
        phone4: phoneRaw,
        delivery: deliv,
        amount: m.seatPrice,
        paid: false,
        reservedAt: Date.now()
      });
      m.bookedSeatId = newId;
      logAudit("MAQSOOM_BOOK", `مقعد ${m.seats.length}/${m.capacity}`, `${nameRaw} (**${phoneRaw}) — إيراد معلّق`, "عميل");
      if (hadHtmlTags) logAudit("XSS_SANITIZED", "مَقسوم", "تنظيف وسوم HTML في اسم العميل عبر escapeHtml", "درع XSS");

      setRipple(
        `حجز مقعد ${m.seats.length}/${m.capacity} في مَقسوم`,
        "قفل تزامن + تنظيف XSS + تشغيل عداد 15 دقيقة",
        "تسجيل 33 ر.س كإيراد معلّق (ممنوع الشراء بعد)",
        "تأثير اكتمال الهدف (Goal Gradient) + Zero-Friction",
        "MAQSOOM_BOOK"
      );
      showToast(`🎉 تم حجز مقعدك! لديك 15 دقيقة لإتمام التحويل (افتح الإدارة برمز 9900 لتأكيد الدفع).`);
      renderAll();
    }

    function unlockMaqsoomAdmin() {
      const m = state.maqsoom;
      const pinIn = normalizeDigits(document.getElementById("maq-pin-in").value).trim();
      if (m.pinFails >= 3) return;
      if (pinIn === ADMIN_PIN) {
        m.adminUnlocked = true;
        m.pinFails = 0;
        logAudit("ADMIN_UNLOCK", "لوحة مَقسوم", "دخول مصرح به برمز 9900");
        showToast("🔓 تم فتح لوحة إدارة مَقسوم بنجاح!");
      } else {
        m.pinFails += 1;
        logAudit("SECURITY_FAILED_PIN", "لوحة مَقسوم", `محاولة فاشلة (${m.pinFails}/3)`, "غير مصرح");
        setRipple("محاولة دخول خاطئة 🔐", "عداد حماية التخمين Brute-Force Lock", "حماية قرار الشراء من التلاعب", "توثيق أمني فوري للمحاولة", "SECURITY_FAILED_PIN");
        showToast(`❌ الرمز غير صحيح (المحاولة ${m.pinFails}/3)`, "error");
      }
      renderAll();
    }

    function resetMaqsoomPinFails() {
      state.maqsoom.pinFails = 0;
      showToast("🔄 تم إعادة ضبط عداد المحاولات للتجربة (الرمز الصحيح: 9900).");
      renderMaqsoomTab();
    }

    function confirmMaqsoomPayment(seatId) {
      const s = state.maqsoom.seats.find(x => x.id === seatId);
      if (s) {
        s.paid = true;
        logAudit("MAQSOOM_PAID", `${s.name} (**${s.phone4})`, `تأكيد كاش محقق +${s.amount} ر.س`);
        const realized = state.maqsoom.seats.filter(x => x.paid).reduce((a, b) => a + b.amount, 0);
        setRipple(
          `تأكيد دفع ${s.name}`,
          "تحويل المقعد من معلّق إلى مؤكد نهائياً",
          `الكاش المحقق الآن ${realized}/${state.maqsoom.bundleCost} ر.س`,
          "إشارة ثقة ومكافأة إنجاز جماعي",
          "MAQSOOM_PAID"
        );
        showToast(`✅ تم تأكيد استلام ${s.amount} ر.س من ${s.name}!`);
        renderAll();
      }
    }

    function closeMaqsoomOrder() {
      const m = state.maqsoom;
      const paid = m.seats.filter(s => s.paid);
      const realized = paid.reduce((a, b) => a + b.amount, 0);
      if (paid.length < m.capacity || realized < m.bundleCost) return;
      m.closed = true;
      logAudit("MAQSOOM_ORDER_CLOSED", "باقة 2+2", `اعتماد الطلب للمورد بكاش محقق ${realized} ر.س (0 مخزون راكد)`);
      setRipple("إغلاق السلة 9900 🔐", "إغلاق حتمي بعد تحقق شرط 4/4 كاش", "صفر رأس مال مجمد وصفر مخزون راكد", "انتصار جماعي للمشتركين (توفير 50%)", "MAQSOOM_ORDER_CLOSED");
      showToast("🚀 تم إغلاق السلة بنجاح واعتماد طلب باقة (2+2) من المورد بصفر مخاطرة!");
      renderAll();
    }

    function resetMaqsoomBasket() {
      const m = state.maqsoom;
      m.seats = [];
      m.closed = false;
      m.bookedSeatId = "";
      logAudit("MAQSOOM_NEW_BASKET", "سلة 2+2", "فتح سلة جديدة وتصفير المقاعد");
      showToast("🔄 تم فتح سلة (2+2) جديدة وجاهزة للحجوزات!");
      renderAll();
    }

    function renderMaqsoomTab() {
      const m = state.maqsoom;
      const occ = m.seats.length;
      const rem = Math.max(0, m.capacity - occ);
      const pct = Math.round((occ / m.capacity) * 100);
      const savingPct = Math.round(((m.retailPrice - m.seatPrice) / m.retailPrice) * 100);
      const paidSeats = m.seats.filter(s => s.paid);
      const pendingSeats = m.seats.filter(s => !s.paid);
      const realizedCash = paidSeats.reduce((a, b) => a + b.amount, 0);
      const pendingCash = pendingSeats.reduce((a, b) => a + b.amount, 0);

      // 1. بطاقة العرض العامة + شريط الثقة
      document.getElementById("maqsoom-public-card").innerHTML = `
        <div class="bg-gradient-to-br from-indigo-950 to-slate-900 border-2 border-emerald-500 rounded-2xl p-4 space-y-2.5 shadow-lg">
          <div class="flex flex-wrap justify-between items-center gap-2">
            <div class="text-base sm:text-lg font-black text-white">🧴 مَقسوم — ${escapeHtml(m.title)}</div>
            <button onclick="simulateMaqsoomTimeout()" class="bg-amber-500/20 hover:bg-amber-500/30 border border-amber-400 text-amber-200 px-2.5 py-1 rounded-xl text-[11px] font-black">
              ⏩ محاكاة انتهاء 15 دقيقة
            </button>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <span class="bg-emerald-500/25 border border-emerald-400 text-emerald-200 px-3 py-1 rounded-xl font-black text-sm">${m.seatPrice} ريال للمقعد</span>
            <span class="line-through text-slate-400 text-sm font-bold">${m.retailPrice} ريال</span>
            <span class="text-amber-300 font-black text-xs">(توفير ${savingPct}% — الارتكاز السعري)</span>
          </div>
          <div>
            <div class="flex justify-between text-xs font-extrabold mb-1">
              <span class="text-slate-200">اكتمال السلة (تأثير اكتمال الهدف): <strong>${occ}/${m.capacity}</strong> (${pct}%)</span>
              <span class="${m.closed ? "text-emerald-300" : "text-amber-300"}">${m.closed ? "🔒 مغلقة ومعتمدة" : (rem === 0 ? "⏳ بانتظار تأكيد آخر تحويل" : `🔥 باقي ${rem} مقعد وتُغلق!`)}</span>
            </div>
            <div class="w-full h-3 bg-slate-800 rounded-full overflow-hidden">
              <div class="h-full bg-gradient-to-l from-emerald-400 to-sky-400 transition-all duration-300" style="width:${pct}%"></div>
            </div>
          </div>
          <div class="bg-sky-500/15 border border-sky-400/40 rounded-xl px-2.5 py-1.5 text-[11px] text-sky-200 text-center font-extrabold">
            🛡️ حجز محمي بقفل ذري • خصوصية تامة للأرقام (**XX) • تحرير تلقائي للمقاعد غير المؤكدة خلال 15 دقيقة
          </div>
        </div>
      `;

      // 2. قائمة المقاعد الأربعة (مع عدادات حية محدثة كل ثانية + تعقيم XSS)
      const seatsHtml = [];
      for (let i = 0; i < m.capacity; i++) {
        if (i < m.seats.length) {
          const s = m.seats[i];
          const safeName = escapeHtml(s.name);
          const safeDeliv = escapeHtml(s.delivery);
          if (s.paid) {
            seatsHtml.push(`
              <div class="bg-emerald-500/15 border border-emerald-500/40 border-r-4 border-r-emerald-400 rounded-xl px-3 py-2.5 flex justify-between items-center text-xs sm:text-sm font-bold">
                <span>✅ <strong>المقعد ${i + 1}:</strong> ${safeName} <span class="text-slate-400 text-xs">(${safeDeliv})</span></span>
                <span class="bg-emerald-500/25 text-emerald-200 px-2 py-0.5 rounded-lg text-[11px] font-black">كاش مؤكد</span>
              </div>
            `);
          } else {
            const remSec = Math.max(0, Math.floor(RESERVE_TIMEOUT_SEC - (Date.now() - s.reservedAt) / 1000));
            const mm = String(Math.floor(remSec / 60)).padStart(2, "0");
            const ss = String(remSec % 60).padStart(2, "0");
            seatsHtml.push(`
              <div class="bg-amber-500/15 border border-amber-500/40 border-r-4 border-r-amber-400 rounded-xl px-3 py-2.5 flex justify-between items-center text-xs sm:text-sm font-bold">
                <span>⏳ <strong>المقعد ${i + 1}:</strong> ${safeName} <span class="text-slate-400 text-xs">(${safeDeliv})</span></span>
                <span data-seat-timer="${s.id}" class="bg-amber-500/25 text-amber-200 px-2 py-0.5 rounded-lg text-[11px] font-mono font-black">${mm}:${ss}</span>
              </div>
            `);
          }
        } else {
          seatsHtml.push(`<div class="bg-[#111827] border border-dashed border-white/20 rounded-xl px-3 py-2.5 text-xs sm:text-sm text-slate-400 font-bold">⚪ <strong>المقعد ${i + 1}:</strong> متاح للحجز الآن بـ ${m.seatPrice} ريال</div>`);
        }
      }
      document.getElementById("maqsoom-seats-list").innerHTML = seatsHtml.join("");

      // 3. نموذج الحجز السريع (مع Rate-Limiting للجلسة)
      const bookArea = document.getElementById("maqsoom-booking-area");
      const activeSessionSeat = m.seats.find(s => s.id === m.bookedSeatId && !s.paid);
      if (m.closed) {
        bookArea.innerHTML = `<div class="bg-emerald-500/20 border-2 border-emerald-400 rounded-2xl p-3 text-center font-black text-emerald-200 text-sm">🎉 اكتملت السلة وتم اعتماد الطلب للمورد بنجاح!</div>`;
      } else if (rem === 0) {
        bookArea.innerHTML = `<div class="bg-amber-500/15 border border-amber-400 rounded-2xl p-3 text-center font-bold text-amber-200 text-xs">⏳ جميع المقاعد محجوزة حالياً — إذا لم يحوّل أحد المعلّقين خلال 15 دقيقة سيُفتح مقعده تلقائياً.</div>`;
      } else if (activeSessionSeat) {
        bookArea.innerHTML = `
          <div class="bg-sky-500/15 border border-sky-400 rounded-2xl p-3 text-xs font-bold text-sky-200 space-y-2">
            <div>🛡️ <strong>حماية منع تجميد السلة (Rate-Limiting):</strong> لديك مقعد نشط بالفعل باسم (${escapeHtml(activeSessionSeat.name)}). أتمم تحويله أولاً قبل حجز مقعد إضافي.</div>
            <button onclick="state.maqsoom.bookedSeatId=''; renderMaqsoomTab();" class="bg-slate-800 border border-slate-500 text-slate-200 px-3 py-1 rounded-lg text-[11px] font-black">🔄 تحرير قيود الجلسة للتجربة كعميل آخر</button>
          </div>
        `;
      } else {
        bookArea.innerHTML = `
          <div class="bg-[#111827] border border-white/15 rounded-2xl p-3 space-y-2">
            <div class="font-black text-xs sm:text-sm text-emerald-300">🎟️ احجز مقعدك بلمسة واحدة (Zero-Friction + حماية XSS)</div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <input id="maq-name-in" type="text" maxlength="40" placeholder="الاسم / الكنية (مثلاً: أبو عصمت)" class="bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white" />
              <input id="maq-phone-in" type="text" maxlength="4" placeholder="آخر 4 أرقام جوال (مثلاً: 0567)" class="bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white" />
            </div>
            <select id="maq-deliv-in" class="w-full bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white">
              <option value="📦 خزائن RedBox">📦 استلام عبر خزائن RedBox</option>
              <option value="🤝 استلام مباشر (جدة)">🤝 استلام مباشر (جدة)</option>
            </select>
            <button onclick="bookMaqsoomSeat()" class="w-full py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black text-sm">✅ احجز مقعدي الآن (مهلة 15 دقيقة)</button>
          </div>
        `;
      }

      // 4. بوابة الإدارة (رمز 9900 + حارس السيولة)
      const adminEl = document.getElementById("maqsoom-admin-panel");
      if (!m.adminUnlocked) {
        if (m.pinFails >= 3) {
          adminEl.innerHTML = `
            <div class="bg-rose-500/20 border-2 border-rose-500 rounded-xl p-3 text-center space-y-2">
              <div class="font-black text-xs text-rose-200">🔒 تم قفل الدخول مؤقتاً لتجاوز 3 محاولات خاطئة (حماية Brute-Force).</div>
              <button onclick="resetMaqsoomPinFails()" class="bg-slate-800 border border-slate-500 text-slate-200 px-3 py-1.5 rounded-lg text-xs font-black">🔄 إعادة ضبط المحاولات للتجربة</button>
            </div>
          `;
        } else {
          adminEl.innerHTML = `
            <div class="text-xs text-slate-400 font-bold">جرّب إدخال رمز خاطئ 3 مرات لاختبار القفل الأمني، أو أدخل <strong class="text-emerald-300">9900</strong> للدخول:</div>
            <div class="flex gap-2">
              <input id="maq-pin-in" type="password" maxlength="6" placeholder="الرمز السري (9900)" onkeydown="if(event.key==='Enter') unlockMaqsoomAdmin()" class="flex-1 bg-[#161f30] border border-white/15 rounded-xl px-3 py-2 text-xs font-bold text-white" />
              <button onclick="unlockMaqsoomAdmin()" class="bg-sky-500 text-slate-950 font-black px-4 py-2 rounded-xl text-xs">🔓 دخول</button>
            </div>
          `;
        }
      } else {
        const canOrder = paidSeats.length >= m.capacity && realizedCash >= m.bundleCost;
        adminEl.innerHTML = `
          <div class="bg-[#161f30] border border-sky-400/50 rounded-xl p-2.5 text-xs space-y-1">
            <div class="font-black text-sky-300">🛡️ حارس السيولة والقيد المزدوج:</div>
            <div>• <strong>الكاش المحقق الفعلي:</strong> <span class="text-emerald-300 font-black">${realizedCash} ر.س</span> (${paidSeats.length}/${m.capacity} مقاعد)</div>
            <div>• <strong>الإيراد المعلّق (غير مضمون):</strong> <span class="text-amber-300 font-black">${pendingCash} ر.س</span></div>
            <div>• <strong>قرار الشراء من المورد (${m.bundleCost} ر.س):</strong> ${canOrder ? `<span class="text-emerald-300 font-black">✅ مسموح بالطلب</span>` : `<span class="text-rose-300 font-black">⛔ ممنوع قبل 4/4 كاش</span>`}</div>
          </div>
          <div class="space-y-1.5">
            ${pendingSeats.length === 0
              ? `<div class="text-[11px] text-slate-400 text-center py-1">لا توجد دفعات معلّقة بانتظار التأكيد.</div>`
              : pendingSeats.map(s => `
                  <div class="flex justify-between items-center gap-2 bg-[#0b0f19] border border-white/10 rounded-xl px-2.5 py-2 text-xs">
                    <span>⏳ <strong>${escapeHtml(s.name)}</strong> (**${escapeHtml(s.phone4)}) — ${s.amount} ر.س</span>
                    <button onclick="confirmMaqsoomPayment('${s.id}')" class="bg-emerald-500 text-slate-950 font-black px-2.5 py-1 rounded-lg text-[11px]">✅ تأكيد الدفع</button>
                  </div>
                `).join("")
            }
          </div>
          <button onclick="closeMaqsoomOrder()" ${canOrder && !m.closed ? "" : "disabled"} class="w-full py-2.5 rounded-xl font-black text-xs ${canOrder && !m.closed ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-500 cursor-not-allowed"}">
            ${m.closed ? "✅ تم إغلاق السلة واعتماد الطلب" : "🔐 إغلاق السلة واعتماد الطلب للمورد (4/4 كاش)"}
          </button>
          <div class="grid grid-cols-2 gap-2">
            <button onclick="resetMaqsoomBasket()" class="py-2 rounded-xl bg-amber-500/20 border border-amber-400 text-amber-200 font-black text-xs">🔄 سلة جديدة</button>
            <button onclick="state.maqsoom.adminUnlocked=false; renderMaqsoomTab();" class="py-2 rounded-xl bg-slate-800 border border-slate-600 text-slate-300 font-black text-xs">🔒 قفل الإدارة</button>
          </div>
        `;
      }

      updateBepCalc();
    }

    function updateBepCalc() {
      const p = parseFloat(document.getElementById("bep-p").value) || 0;
      const v = parseFloat(document.getElementById("bep-v").value) || 0;
      const f = parseFloat(document.getElementById("bep-f").value) || 0;
      const r = parseFloat(document.getElementById("bep-r").value) || 0;
      const box = document.getElementById("bep-output-box");
      const margin = p - v;
      if (margin <= 0) {
        box.innerHTML = `<span class="text-rose-300 font-black">⚠️ سعر البيع (P) يجب أن يكون أكبر من تكلفة المورد (V).</span>`;
        return;
      }
      const bepNormal = (f / margin).toFixed(1);
      const bepRisk = ((f + r) / margin).toFixed(1);
      const netProfit4 = ((4 * p) - (4 * v + f + r)).toFixed(1);
      box.innerHTML = `
        <div>• <strong>هامش المقعد (P - V):</strong> <span class="text-sky-300 font-black">${margin.toFixed(1)} ر.س</span></div>
        <div>• <strong>نقطة التعادل العادية:</strong> <span class="text-slate-300">${bepNormal} مقعد</span> | <strong>المحصّنة بالمخاطر:</strong> <span class="text-amber-300 font-black">${bepRisk} مقعد</span></div>
        <div class="mt-1.5 p-2 rounded-lg ${parseFloat(netProfit4) >= 0 ? "bg-emerald-500/15 text-emerald-200" : "bg-rose-500/15 text-rose-200"} font-black">
          ${parseFloat(netProfit4) >= 0
            ? `✅ عند 4/4 مقاعد: ربح صافي محصّن ${netProfit4} ر.س + صندوق طوارئ ${r} ر.س.`
            : `⚠️ عجز قدره ${Math.abs(netProfit4)} ر.س — ارفع السعر أو خفّض الشحن.`}
        </div>
      `;
    }

    // ==========================================================================
    // 7. منطق التبويب 4: FMEA + مختبر XSS + سباق التزامن + سجل التدقيق الحي
    // ==========================================================================
    function renderFmea() {
      const p = parseInt(document.getElementById("fmea-p").value, 10);
      const i = parseInt(document.getElementById("fmea-i").value, 10);
      const d = parseInt(document.getElementById("fmea-d").value, 10);
      document.getElementById("fmea-p-val").textContent = p;
      document.getElementById("fmea-i-val").textContent = i;
      document.getElementById("fmea-d-val").textContent = d;

      const rawR = p * i * d;
      const mitP = Math.max(1, Math.round(p * 0.35));
      const mitD = 1;
      const mitR = mitP * i * mitD;
      const redPct = rawR > 0 ? (((rawR - mitR) / rawR) * 100).toFixed(1) : "0";

      const rawWidth = Math.min(100, Math.round((rawR / 1000) * 100));
      const mitWidth = Math.min(100, Math.max(4, Math.round((mitR / 1000) * 100)));

      document.getElementById("fmea-results-area").innerHTML = `
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-center">
          <div class="bg-rose-500/15 border border-rose-400/50 rounded-xl p-2.5">
            <div class="text-[11px] text-rose-200 font-bold">❌ معامل الخطر بدون نظام</div>
            <div class="text-xl font-black text-rose-300 mt-0.5">${rawR} نقطة</div>
            <div class="w-full h-2 bg-slate-800 rounded-full mt-1.5 overflow-hidden"><div class="h-full bg-rose-500" style="width:${rawWidth}%"></div></div>
          </div>
          <div class="bg-emerald-500/15 border border-emerald-400/50 rounded-xl p-2.5">
            <div class="text-[11px] text-emerald-200 font-bold">✅ بعد التحصين (دورة 3 أيام + ?basket=1)</div>
            <div class="text-xl font-black text-emerald-300 mt-0.5">${mitR} نقطة</div>
            <div class="w-full h-2 bg-slate-800 rounded-full mt-1.5 overflow-hidden"><div class="h-full bg-emerald-400" style="width:${mitWidth}%"></div></div>
          </div>
          <div class="bg-sky-500/15 border border-sky-400/50 rounded-xl p-2.5 flex flex-col justify-center">
            <div class="text-[11px] text-sky-200 font-bold">📉 نسبة تقليص الخطر الحقيقية</div>
            <div class="text-2xl font-black text-sky-300">-${redPct}%</div>
          </div>
        </div>
      `;
    }

    function runXssLab(mode) {
      const val = document.getElementById("xss-test-input").value;
      const out = document.getElementById("xss-lab-output");
      if (mode === "unsafe") {
        out.innerHTML = `
          <div class="bg-rose-500/20 border-2 border-rose-500 rounded-xl p-2.5 text-rose-100 space-y-1 ripple-flash">
            <div class="font-black text-rose-300">🚨 محاكاة اختراق ناجح (وضع غير محمي):</div>
            <div>المتصفح فسّر الكود كتعليمة برمجية! لو كان هذا في موقع حقيقي لاستطاع المهاجم استبدال رقم الآيبان في صفحة مَقسوم برقم حسابه الشخصي وسرقة تحويلات العملاء.</div>
          </div>
        `;
        logAudit("XSS_SIM_UNSAFE", "مختبر الأمن", "محاكاة خطورة غياب html.escape()");
      } else {
        const safeText = escapeHtml(val);
        out.innerHTML = `
          <div class="bg-emerald-500/20 border-2 border-emerald-500 rounded-xl p-2.5 text-emerald-100 space-y-1 ripple-flash">
            <div class="font-black text-emerald-300">✅ تم تحييد الهجوم بالكامل عبر html.escape():</div>
            <div>تحوّلت الأقواس <code dir="ltr">&lt; &gt;</code> إلى نص خام بريء لا يُنفّذ أبداً:</div>
            <div class="bg-[#111827] p-1.5 rounded-lg font-mono text-[11px] text-amber-200 break-all" dir="ltr">${safeText}</div>
          </div>
        `;
        logAudit("XSS_BLOCKED", "مختبر الأمن", "تنظيف حقن XSS بنجاح عبر html.escape()");
        setRipple("صد هجوم XSS 🛡️", "تحويل الوسوم البرمجية لنص خام عبر escape()", "حماية تحويلات العملاء البنكية", "بناء ثقة رقمية كاملة", "XSS_BLOCKED");
      }
      renderHeaderAndAudit();
    }

    function runRaceConditionSim() {
      document.getElementById("race-sim-output").innerHTML = `
        <div class="bg-rose-500/15 border border-rose-500/60 rounded-xl p-2.5 space-y-1 ripple-flash">
          <div class="font-black text-rose-300">❌ الحفظ التقليدي (بدون Lock / Atomic):</div>
          <div class="text-slate-200">• العميل (أ) والعميل (ب) قرآ نفس الحالة (3/4) وحجزا المقعد الرابع معاً (5/4 مقاعد!).</div>
          <div class="text-rose-200">• انقطع السيرفر منتصف كتابة الملف ➔ <strong>تلف ملف JSON بالكامل (JSONDecodeError)</strong>.</div>
        </div>
        <div class="bg-emerald-500/15 border border-emerald-500/60 rounded-xl p-2.5 space-y-1 ripple-flash">
          <div class="font-black text-emerald-300">✅ الحفظ المحصّن (threading.Lock + os.replace):</div>
          <div class="text-slate-200">• القفل أدخل العميل (أ) أولاً (4/4) وأدرج العميل (ب) بأمان في الانتظار.</div>
          <div class="text-emerald-200">• كُتب التحديث في <code dir="ltr">.tmp</code> ثم استُبدل ذرياً ➔ <strong>صفر تلف وصفر ازدواج حجز</strong>.</div>
        </div>
      `;
      logAudit("ATOMIC_LOCK_SIM", "مختبر التزامن", "مقارنة الكتابة الذرية os.replace مقابل الحفظ التقليدي");
      setRipple("محاكاة التزامن ⚡", "قفل threading.Lock + استبدال ذري os.replace", "منع بيع نفس المقعد مرتين", "ضمان استقرار الخدمة 24/7", "ATOMIC_LOCK_SIM");
      renderHeaderAndAudit();
    }

    function renderSecurityTab() {
      renderFmea();
      renderAuditList();
    }

    function renderAuditList() {
      document.getElementById("audit-total-pill").textContent = `${state.auditLog.length} حركة موثّقة`;
      document.getElementById("live-audit-list").innerHTML = state.auditLog.map(lg => {
        const badgeCls = lg.action.includes("BLOCK") || lg.action.includes("FAILED") || lg.action.includes("SLA")
          ? "bg-rose-500/25 text-rose-200 border-rose-400/50"
          : (lg.action.includes("MAQSOOM")
            ? "bg-sky-500/25 text-sky-200 border-sky-400/50"
            : "bg-emerald-500/20 text-emerald-200 border-emerald-400/40");
        return `
          <div class="bg-[#161f30] border border-white/10 rounded-xl px-2.5 py-2 flex flex-wrap justify-between items-center gap-1.5 text-[11px]">
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="font-mono text-slate-400">[${escapeHtml(lg.time)}]</span>
              <span class="border px-1.5 py-0.5 rounded-md font-black ${badgeCls}">${escapeHtml(lg.action)}</span>
              <strong class="text-white">${escapeHtml(lg.target)}</strong>
              <span class="text-slate-300">— ${escapeHtml(lg.note)}</span>
            </div>
            <span class="text-slate-400 font-bold">👤 ${escapeHtml(lg.actor)}</span>
          </div>
        `;
      }).join("");
    }

    // ==========================================================================
    // 8. منطق التبويب 5: 4 خرائط بوزان + المحاكي السداسي + القبعات الست + SECI
    // ==========================================================================
    const RIPPLE_SCENARIOS = {
      plumbing_spike: {
        btn: "💧 بؤرة سباكة د2 + درع العدالة",
        project: "سكن جامعة 3 — التنبؤ الوقائي (باريتو 80/20)",
        title: "رصد 3 بلاغات صوبر 💧 في د2 + تفعيل درع العدالة 🛡️",
        nodes: {
          risk: ["🛡️ المخاطر والأمن", "وقف التسرب مبكراً يمنع تلف الجبس وانزلاق السكان وتماس الإضاءة."],
          finance: ["💰 المحاسبة والمال", "3 صوبر بـ 60 ر.س تمنع خسارة أسقف ومياه بـ 1,200 ر.س (عائد وقاية 1900%)."],
          code: ["⚙️ الهندسة الحتمية", "محرك Counter يكتشف البؤرة ويمنع مخالفة الغرف المتضررة برمجياً."],
          psych: ["🧠 علم النفس السلوكي", "الفني يرى رمز 💧 والقطعة (صوبر) مباشرة بلا فقرات طويلة؛ والساكن يشعر بالإنصاف."],
          quality: ["📊 الجودة الشاملة", "تطبيق باريتو 80/20 لتوجيه الجهد نحو الدور الأكثر أعطالاً بدل الصيانة العشوائية."],
          legal: ["⚖️ القيادة والقانون", "سجل Audit يوثق ساعة الاكتشاف والإبلاغ لحماية المسؤولية المهنية."]
        },
        advisor: "عقد اجتماع وقوف 10 دقائق مع مهندس السباكة + مسح وقائي لصوبر سيفونات الدور الثاني كاملاً في زيارة واحدة.",
        script: "«يا مهندس السباكة 💧، عندنا بؤرة تهريب في الدور الثاني (404، 407)؛ جهّز 6 عوامات صوبر نمسح الدور كامل في 15 دقيقة ونقفلها اليوم»."
      },
      sakan_clean: {
        btn: "🌟 لمسة «غرفة نظيفة» (تشك تشك)",
        project: "سكن جامعة 3 — السرعة الميدانية",
        title: "تبخير الغرفة النظيفة فوراً والقفز لأقرب غرفة بيضاء",
        nodes: {
          risk: ["🛡️ المخاطر والأمن", "حفظ ذري عبر os.replace يضمن عدم ضياع سجل الجولة عند انقطاع الشبكة."],
          finance: ["💰 المحاسبة والمال", "توفير 73% من زمن الجولة (من 4.5 ساعات إلى 72 دقيقة) يحرر وقت المشرف للأعطال المكلفة."],
          code: ["⚙️ الهندسة الحتمية", "فهرسة O(N) تخفي الغرفة، تشغّل مؤقت 5 أيام، وتضغط المتتاليات (من 101 إلى 105)."],
          psych: ["🧠 علم النفس السلوكي", "قانون فيتس (زر 60px) + تأثير زيجارنيك (تفريغ الذاكرة البصرية) + النظام الأول لكانمان."],
          quality: ["📊 الجودة الشاملة", "إلغاء هدر البحث والتنقل (Lean Muda) وإبراز «الدور الذهبي 🏆»."],
          legal: ["⚖️ القيادة والقانون", "تقرير KPIs مضغوط يثبت تغطية 90 غرفة بالأرقام للإدارة العليا."]
        },
        advisor: "استثمر الوقت المسترد في متابعة الغرف المتكررة ومقاول الصيانة بدلاً من الكتابة الورقية اليدوية.",
        script: "للإدارة: «تغطية اليوم 100% والالتزام 94%، والدور M2 محقق التزام كامل (الدور الذهبي 🏆)»."
      },
      sakan_basket: {
        btn: "📥 طالب يسلّم سخانه في ?basket=1",
        project: "سكن جامعة 3 — التعاون الذاتي",
        title: "تسليم طوعي بتأكيد ثنائي وإغلاق المخالفة ذاتياً",
        nodes: {
          risk: ["🛡️ المخاطر والأمن", "تأكيد ثنائي يمنع انتحال غرفة زميل + عزل بوابة السكان عن لوحة المشرف."],
          finance: ["💰 المحاسبة والمال", "خفض أحمال الكهرباء ومخاطر الحرائق بصفر تكلفة ملاحقة إدارية."],
          code: ["⚙️ الهندسة الحتمية", "تحديث حالة الغرفة إلى ST_BASKET وتزامنها حياً على الآيباد خلال ثوانٍ."],
          psych: ["🧠 علم النفس السلوكي", "نظرية تقرير المصير وحفظ الكرامة تحوّل المخالف إلى شريك متعاون بلا صدام."],
          quality: ["📊 الجودة الشاملة", "إغلاق فوري للتذكرة ورفع مؤشر التزام الدور تلقائياً."],
          legal: ["⚖️ القيادة والقانون", "توثيق التعاون في Audit Log دون الحاجة لسحب بطاقات جامعية."]
        },
        advisor: "توجيه أي طالب يطبخ لاستخدام ملصق ?basket=1 المعلق على سلة التسليم بالأسفل مع رسالة شكر فورية.",
        script: "«يا بطل، أكمل أكلك بالهناء، وبعدها نزّل السخان في السبت تحت وامسح الباركود برقم غرفتك عشان يتسجل لك تعاون وما يلحقك أي إنذار»."
      },
      maqsoom_seat: {
        btn: "🧴 مَقسوم: حجز 3/4 + عداد 15 دقيقة",
        project: "مَقسوم — الهندسة السلوكية والمالية",
        title: "حجز المقعد الثالث بلمسة (33 ر.س بدل 66) وتفعيل الندرة",
        nodes: {
          risk: ["🛡️ المخاطر والأمن", "تنظيف اسم العميل بـ escape() ضد XSS + منع تجميد السلة بـ Rate-Limit."],
          finance: ["💰 المحاسبة والمال", "إيراد معلّق (99 ر.س) مفصول عن الكاش المحقق؛ ممنوع الطلب من المورد بعد."],
          code: ["⚙️ الهندسة الحتمية", "مؤقت 15 دقيقة يسقط المقعد غير المدفوع تلقائياً دون تدخل يدوي."],
          psych: ["🧠 علم النفس السلوكي", "الارتكاز السعري (50% توفير) + تأثير اكتمال الهدف (3/4 باقي مقعد!) + الندرة الزمنية."],
          quality: ["📊 الجودة الشاملة", "إزالة احتكاك رفع الإيصال أثناء الحجز لرفع معدل إتمام الطلبات."],
          legal: ["⚖️ القيادة والقانون", "إخفاء أرقام الجوالات الكاملة عن الزوار لضمان الخصوصية."]
        },
        advisor: "نشر تحديث واحد في القروب فور الوصول لـ 3/4 مقاعد للاستفادة من ذروة تأثير اكتمال الهدف.",
        script: "«سلة (2+2) وصلت 3 من 4 مقاعد! سعر المقعد 33 ر.س بدل 66 (توفير 50%). باقي مقعد واحد وتُغلق السلة فوراً!»."
      },
      maqsoom_close: {
        btn: "🔐 مَقسوم: إغلاق 4/4 بالرمز 9900",
        project: "مَقسوم — الإغلاق المالي المحقق",
        title: "اكتمال 132 ر.س كاش واعتماد الشراء بصفر مخاطرة",
        nodes: {
          risk: ["🛡️ المخاطر والأمن", "حماية الرمز بـ Secrets + قفل 3 محاولات فاشلة ضد التخمين Brute-Force."],
          finance: ["💰 المحاسبة والمال", "تغطية 100% من تكلفة المورد قبل الشراء + مخصص مخاطر R_reserve في نقطة التعادل."],
          code: ["⚙️ الهندسة الحتمية", "فتح زر الاعتماد برمجياً فقط عندما يتحقق (paid_count == 4 && cash >= 132)."],
          psych: ["🧠 علم النفس السلوكي", "اكتمال الشريط الأخضر 100% يولّد شعور الانتصار الجماعي ويشجع التكرار."],
          quality: ["📊 الجودة الشاملة", "صفر مخزون راكد وصفر حسابات معقدة وقت التنفيذ."],
          legal: ["⚖️ القيادة والقانون", "توثيق الإغلاق المالي في سجل Audit قبل إصدار أمر الشراء للمورد."]
        },
        advisor: "إرسال الطلب المؤكد للمورد فوراً وتجهيز إشعارات خزائن RedBox أو الاستلام المباشر في جدة.",
        script: "للمورد: «طلب مؤكد ومدفوع لباقة (2+2) بقيمة 132 ريالاً جاهز للاستلام»."
      },
      sunk_cost: {
        btn: "✂️ قرار شجاع: حذف الحشو (التكلفة الغارقة)",
        project: "هندسة النظم الرشيقة 2026",
        title: "حذف رفع الصور والوجبات والبطاقات النظرية من شاشة الممر",
        nodes: {
          risk: ["🛡️ المخاطر والأمن", "تقليل عدد المدخلات والميزات غير الضرورية يقلّص سطح الثغرات والأخطاء."],
          finance: ["💰 المحاسبة والمال", "إبقاء الصور والوجبات في الواتساب يبقي الاستضافة مجانية 100% (Zero-Cost)."],
          code: ["⚙️ الهندسة الحتمية", "خفض حجم الكود التشغيلي 35% وتسريع استجابة الواجهة 3 أضعاف على الجوال."],
          psych: ["🧠 علم النفس السلوكي", "قانون هيك: كل زر تحذفه يسرّع القرار؛ والتحرر من التكلفة الغارقة يرفع النضج."],
          quality: ["📊 الجودة الشاملة", "فصل الحدث اللحظي (واتساب) عن الحالة التراكمية (التطبيق) — جوهر BPR."],
          legal: ["⚖️ القيادة والقانون", "التركيز على حفظ الأدلة الجوهرية (المخالفات، الصيانة، Audit) بأعلى دقة."]
        },
        advisor: "قاعدة التطوير الدائمة: شاشة الميدان للسرعة والرقم فقط، ومختبر المحاكاة للتعلم والتحليل العميق.",
        script: "«ولائي للنتيجة وسرعة الإنجاز، وليس للتعب الذي بذلته أمس في ميزة لا تخدم الميدان»."
      }
    };

    function setMindmapScope(scope) {
      state.mindmapScope = scope;
      renderMindmapTab();
    }

    function buildRadialBuzanSvg(centerTitle, centerSub, branches) {
      const cx = 380, cy = 245, r1 = 148;
      const parts = [
        `<svg viewBox="0 0 760 490" xmlns="http://www.w3.org/2000/svg" class="w-full h-auto select-none" style="font-family:Cairo,sans-serif;">`,
        `<defs><radialGradient id="hubGrad" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#10b981"/><stop offset="100%" stop-color="#064e3b"/></radialGradient></defs>`
      ];

      branches.forEach(br => {
        const rad = (br.angle * Math.PI) / 180;
        const bx = cx + r1 * Math.cos(rad);
        const by = cy + r1 * Math.sin(rad);
        const ctrlX = (cx + bx) / 2 + 16 * Math.sin(rad);
        const ctrlY = (cy + by) / 2 - 16 * Math.cos(rad);

        parts.push(`<path d="M ${cx} ${cy} Q ${ctrlX.toFixed(1)} ${ctrlY.toFixed(1)} ${bx.toFixed(1)} ${by.toFixed(1)}" stroke="${br.color}" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.9"/>`);

        br.leaves.forEach((leaf, lIdx) => {
          const offsetDeg = lIdx === 0 ? -22 : 22;
          const lRad = ((br.angle + offsetDeg) * Math.PI) / 180;
          const r2 = (br.angle === 270 || br.angle === 90) ? 92 : 102;
          let lx = Math.max(80, Math.min(680, bx + r2 * Math.cos(lRad)));
          let ly = Math.max(24, Math.min(466, by + r2 * Math.sin(lRad)));

          parts.push(`<path d="M ${bx.toFixed(1)} ${by.toFixed(1)} Q ${((bx + lx) / 2).toFixed(1)} ${by.toFixed(1)} ${lx.toFixed(1)} ${ly.toFixed(1)}" stroke="${br.color}" stroke-width="2.3" fill="none" stroke-linecap="round" opacity="0.75"/>`);
          parts.push(`<rect x="${(lx - 72).toFixed(1)}" y="${(ly - 13).toFixed(1)}" width="144" height="26" rx="8" fill="#111827" stroke="${br.color}" stroke-width="1.4"/>`);
          parts.push(`<text x="${lx.toFixed(1)}" y="${(ly + 4).toFixed(1)}" fill="#f8fafc" font-size="11" font-weight="800" text-anchor="middle">${escapeHtml(leaf)}</text>`);
        });

        parts.push(`<rect x="${(bx - 76).toFixed(1)}" y="${(by - 17).toFixed(1)}" width="152" height="34" rx="11" fill="#0f172a" stroke="${br.color}" stroke-width="2.4"/>`);
        parts.push(`<text x="${bx.toFixed(1)}" y="${(by + 5).toFixed(1)}" fill="${br.color}" font-size="12.5" font-weight="900" text-anchor="middle">${escapeHtml(br.title)}</text>`);
      });

      parts.push(`<circle cx="${cx}" cy="${cy}" r="58" fill="url(#hubGrad)" stroke="#6ee7b7" stroke-width="3.2" class="svg-hub-glow"/>`);
      parts.push(`<text x="${cx}" y="${cy - 4}" fill="#ffffff" font-size="15" font-weight="900" text-anchor="middle">${escapeHtml(centerTitle)}</text>`);
      parts.push(`<text x="${cx}" y="${cy + 16}" fill="#a7f3d0" font-size="11" font-weight="800" text-anchor="middle">${escapeHtml(centerSub)}</text>`);
      parts.push(`</svg>`);
      return parts.join("");
    }

    function renderMindmapTab() {
      const idx = buildRoomIndex();
      const kpi = computeKpis();
      const rm = state.selRoom;
      document.getElementById("mm-room-num").textContent = rm;

      // تحديث أزرار اختيار الخريطة
      ["building", "room", "ecosystem", "evolution"].forEach(sc => {
        const b = document.getElementById(`btn-mm-${sc}`);
        b.className = state.mindmapScope === sc
          ? "mm-btn py-2 px-1 rounded-xl font-black text-xs border-2 border-sky-400 bg-sky-500/25 text-sky-100"
          : "mm-btn py-2 px-1 rounded-xl font-black text-xs border border-white/15 bg-[#161f30] text-slate-300";
      });

      let svgHtml = "";
      if (state.mindmapScope === "building") {
        const openRepsCnt = state.repairs.filter(r => r.status === REP_OPEN).length;
        const cookingCnt = state.followups.filter(f => f.state === ST_COOKING).length;
        svgHtml = buildRadialBuzanSvg("سكن جامعة 3", `90 غرفة • ${kpi.coveragePct}%`, [
          { angle: 270, color: "#10b981", title: "🌟 الالتزام والتغطية", leaves: [`الالتزام: ${kpi.compliancePct}%`, `مفحوصة: ${kpi.checkedCount}/90`] },
          { angle: 330, color: "#38bdf8", title: "📋 العمليات (Lean)", leaves: [`صيانة مفتوحة: ${openRepsCnt}`, `سبت المُسلّم: ${cookingCnt}`] },
          { angle: 30,  color: "#fb7185", title: "🚨 المخاطر وSLA", leaves: [`تجاوز +48س: ${kpi.slaBreaches}`, `Audit: ${state.auditLog.length} حركة`] },
          { angle: 90,  color: "#c084fc", title: "🛡️ درع العدالة", leaves: ["حماية المتعطل تلقائياً", "تحقق الساكن ?verify=1"] },
          { angle: 150, color: "#34d399", title: "📚 معرفة SECI", leaves: [`دروس موثقة: ${state.seciLessons.length}`, "ذاكرة مؤسسية حية"] },
          { angle: 210, color: "#fbbf24", title: "⚡ التلعيب والوقاية", leaves: [`الرصيد: ${kpi.xp} XP`, "باريتو 80/20 نشط"] }
        ]);
      } else if (state.mindmapScope === "room") {
        const info = idx[rm] || { f: null, r: [] };
        const shield = getJusticeShieldReasons(rm, idx);
        const flrName = FLOORS[rm[0]] ? FLOORS[rm[0]].name : "السكن";
        svgHtml = buildRadialBuzanSvg(`غرفة ${rm}`, flrName, [
          { angle: 270, color: "#10b981", title: "🌟 الحالة الحالية", leaves: [info.f ? info.f.state.slice(0, 18) : "لم تُفحص بعد", `التكرار: ${info.f ? info.f.count : 0}`] },
          { angle: 330, color: "#38bdf8", title: "🛡️ درع العدالة", leaves: [shield.length ? "مفعّل (محمية)" : "غير مفعّل", shield[0] || "لا أعطال معلقة"] },
          { angle: 30,  color: "#fb7185", title: "🛠️ الصيانة", leaves: [`بلاغات نشطة: ${info.r.length}`, info.r[0] ? info.r[0].item : "الأنظمة سليمة"] },
          { angle: 90,  color: "#c084fc", title: "🔮 الوقاية", leaves: ["مسح صوبر ومكيف", "دورة 3 أيام"] },
          { angle: 150, color: "#34d399", title: "👍 إغلاق الحلقة", leaves: ["بوابة ?verify=1", "تأكيد جودة الإصلاح"] },
          { angle: 210, color: "#fbbf24", title: "🐟 إيشيكاوا", leaves: [info.f && info.f.root_cause ? info.f.root_cause.slice(0, 18) : "لا سبب مسجل", "تحليل السبب الجذري"] }
        ]);
      } else if (state.mindmapScope === "ecosystem") {
        svgHtml = buildRadialBuzanSvg("النواة المعيارية", "محرك واحد لـ 4 مشاريع", [
          { angle: 270, color: "#10b981", title: "🏢 سكن جامعة 3", leaves: ["90 غرفة • تشك تشك", "درع عدالة + ?basket=1"] },
          { angle: 330, color: "#38bdf8", title: "🧴 مَقسوم (2+2)", leaves: [`كاش: ${kpi.realizedCash}/132 ر.س`, "مؤقت 15د + رمز 9900"] },
          { angle: 30,  color: "#fbbf24", title: "🎾 قروب 99 بادل", leaves: ["حجز ملاعب جدة", "قوائم انتظار وواتساب"] },
          { angle: 90,  color: "#c084fc", title: "🏭 نموذج مكّوك", leaves: ["محرك DIOS الحتمي", "توسع B2B وROI>200%"] },
          { angle: 150, color: "#fb7185", title: "🛡️ الأمن والمخاطر", leaves: ["FMEA + SLA 48س", "XSS + Lock + Audit"] },
          { angle: 210, color: "#34d399", title: "🧠 علم النفس UX", leaves: ["هيك + فيتس + كانمان", "ماسلو + اكتمال الهدف"] }
        ]);
      } else {
        svgHtml = buildRadialBuzanSvg("تطور النماذج", "0 ➔ 1 ➔ 2 ➔ 3 ➔ 4", [
          { angle: 270, color: "#f43f5e", title: "النموذج 0 (بدائي)", leaves: ["ذاكرة RAM متطايرة", "8 حقول كتابية متعبة"] },
          { angle: 330, color: "#38bdf8", title: "النموذج 1 (Lean)", leaves: ["حذف الهدر + لمس", "فصل اللحظي عن التراكمي"] },
          { angle: 30,  color: "#c084fc", title: "النموذج 2 (HBDI)", leaves: ["قبعات دي بونو", "خريطة بوزان + SECI"] },
          { angle: 90,  color: "#fbbf24", title: "النموذج 3 (ذكي)", leaves: ["إملاء NLP + تلاشي", "فرز مكاني + ?verify=1"] },
          { angle: 150, color: "#10b981", title: "النموذج 4 (محصّن)", leaves: ["FMEA + SLA 48س", "XSS + 9900 + Audit"] },
          { angle: 210, color: "#34d399", title: "التطهير (Sunk Cost)", leaves: ["حذف الحشو والصور", "تسريع الواجهة 3 أضعاف"] }
        ]);
      }
      document.getElementById("live-buzan-svg-container").innerHTML = svgHtml;

      // 2. محاكي الدائرة السداسية للتفاعل
      document.getElementById("ripple-scn-buttons").innerHTML = Object.entries(RIPPLE_SCENARIOS).map(([k, s]) => {
        const active = state.activeRippleScn === k;
        return `<button onclick="state.activeRippleScn='${k}'; renderMindmapTab();" class="py-2.5 px-2 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500/25 text-emerald-100" : "border-white/15 bg-[#161f30] text-slate-300 hover:border-sky-400/50"}">${s.btn}</button>`;
      }).join("");

      const curScn = RIPPLE_SCENARIOS[state.activeRippleScn];
      document.getElementById("ripple-hex-svg").innerHTML = `
        <svg viewBox="0 0 900 185" class="w-full h-auto" style="font-family:Cairo,sans-serif;">
          <ellipse cx="450" cy="88" rx="390" ry="70" fill="none" stroke="rgba(16,185,129,0.22)" stroke-width="2" />
          <ellipse cx="450" cy="88" rx="390" ry="70" fill="none" stroke="#10b981" stroke-width="2.5" class="svg-flow" opacity="0.7" />
          <line x1="450" y1="88" x2="75"  y2="165" stroke="#f59e0b" stroke-width="2.5" class="svg-flow" />
          <line x1="450" y1="88" x2="225" y2="165" stroke="#10b981" stroke-width="2.5" class="svg-flow" />
          <line x1="450" y1="88" x2="375" y2="165" stroke="#38bdf8" stroke-width="2.5" class="svg-flow" />
          <line x1="450" y1="88" x2="525" y2="165" stroke="#c084fc" stroke-width="2.5" class="svg-flow" />
          <line x1="450" y1="88" x2="675" y2="165" stroke="#34d399" stroke-width="2.5" class="svg-flow" />
          <line x1="450" y1="88" x2="825" y2="165" stroke="#fb7185" stroke-width="2.5" class="svg-flow" />
          <circle cx="75"  cy="165" r="7" fill="#f59e0b" />
          <circle cx="225" cy="165" r="7" fill="#10b981" />
          <circle cx="375" cy="165" r="7" fill="#38bdf8" />
          <circle cx="525" cy="165" r="7" fill="#c084fc" />
          <circle cx="675" cy="165" r="7" fill="#34d399" />
          <circle cx="825" cy="165" r="7" fill="#fb7185" />
          <g class="svg-hub-glow">
            <rect x="175" y="16" width="550" height="78" rx="39" fill="#0f172a" stroke="#10b981" stroke-width="3" />
            <text x="450" y="45" text-anchor="middle" fill="#6ee7b7" font-size="13.5" font-weight="800">${escapeHtml(curScn.project)}</text>
            <text x="450" y="73" text-anchor="middle" fill="#ffffff" font-size="16" font-weight="900">${escapeHtml(curScn.title)}</text>
          </g>
        </svg>
      `;

      const nodeCols = [
        ["risk", "border-amber-400 text-amber-300"],
        ["finance", "border-emerald-400 text-emerald-300"],
        ["code", "border-sky-400 text-sky-300"],
        ["psych", "border-purple-400 text-purple-300"],
        ["quality", "border-teal-400 text-teal-300"],
        ["legal", "border-rose-400 text-rose-300"]
      ];
      document.getElementById("ripple-6-cards").innerHTML = nodeCols.map(([k, cls]) => {
        const [nt, nb] = curScn.nodes[k];
        return `
          <div class="bg-[#161f30] border border-white/10 border-t-4 ${cls.split(" ")[0]} rounded-xl p-2.5 text-xs">
            <div class="font-black ${cls.split(" ")[1]} mb-1">${nt}</div>
            <div class="text-slate-300 leading-relaxed">${nb}</div>
          </div>
        `;
      }).join("");

      document.getElementById("ripple-advisor-row").innerHTML = `
        <div class="bg-amber-500/10 border border-amber-400/60 rounded-xl p-3 text-xs leading-relaxed">
          <div class="font-black text-amber-300 mb-1">🤖 توصية محرك القرارات الخلفي:</div>
          <div class="text-slate-200">${curScn.advisor}</div>
        </div>
        <div class="bg-emerald-500/10 border border-emerald-400/60 rounded-xl p-3 text-xs leading-relaxed">
          <div class="font-black text-emerald-300 mb-1">🗣️ نص الحديث التنفيذي المختصر:</div>
          <div class="text-slate-200">${curScn.script}</div>
        </div>
      `;

      // 3. قبعات التفكير الست
      const hatsData = [
        { emoji: "🤍", name: "القبعة البيضاء (الحقائق والأرقام الحية)", color: "#f8fafc", text: `الحقائق الآن: تغطية سكن جامعة 3 هي ${kpi.checkedCount}/90 (${kpi.coveragePct}%)، الالتزام ${kpi.compliancePct}%، كاش مَقسوم المحقق ${kpi.realizedCash}/132 ر.س، وتأخيرات SLA هي ${kpi.slaBreaches}.` },
        { emoji: "❤️", name: "القبعة الحمراء (المشاعر والتعاطف)", color: "#fda4af", text: "الطالب الذي يتعطل مكيفه يشعر بالضيق؛ تفعيل درع العدالة 🛡️ يطمئنه، وعميل مَقسوم يخشى الاحتيال فيطمئن حين يرى الخصوصية التامة وحارس السيولة." },
        { emoji: "🖤", name: "القبعة السوداء (المخاطر والحذر)", color: "#cbd5e1", text: "أخطر تهديدين: شراء باقة مَقسوم بالإيراد المعلّق قبل الكاش المحقق، أو تجاهل بؤرة سباكة د2 حتى تتلف الأسقف وتضاعف التكلفة 20 ضعفاً." },
        { emoji: "💛", name: "القبعة الصفراء (المكاسب والقيمة)", color: "#fde047", text: "النواة المعيارية الواحدة وفّرت 73% من زمن الجولات، وأتاحت التوسع نحو مَقسوم وقروب 99 بصفر تكلفة استضافة." },
        { emoji: "💚", name: "القبعة الخضراء (الإبداع والبدائل)", color: "#6ee7b7", text: "بدائل إبداعية مطبّقة: تحويل السخان إلى «سبت المُسلّم ?basket=1»، والإملاء الصوتي السريع، وبوابة «تأكيد الساكن ?verify=1»." },
        { emoji: "💙", name: "القبعة الزرقاء (التحكم وتنظيم القرار)", color: "#7dd3fc", text: "خطة الحسم: 1) مسح وقائي لصوبر الدور الثاني، 2) إغلاق متأخرات SLA، 3) عدم طلب باقة مَقسوم قبل 4/4 كاش، 4) توثيق الدروس في SECI." }
      ];
      document.getElementById("six-hats-bar").innerHTML = hatsData.map((h, i) => `
        <button onclick="state.selectedHat=${i}; renderMindmapTab();" class="py-2 rounded-xl text-lg border ${state.selectedHat === i ? "border-amber-400 bg-amber-500/25" : "border-white/10 bg-[#161f30]"}">${h.emoji}</button>
      `).join("");
      const ch = hatsData[state.selectedHat];
      document.getElementById("six-hats-output").innerHTML = `<div class="font-black mb-1" style="color:${ch.color}">${ch.name}</div><div class="text-slate-200">${ch.text}</div>`;

      // 4. قائمة SECI
      document.getElementById("seci-lessons-list").innerHTML = state.seciLessons.slice().reverse().map(ls => `
        <div class="bg-[#161f30] border border-white/10 rounded-xl px-2.5 py-2 text-xs">
          <span class="text-emerald-400 font-black">[${escapeHtml(ls.mode)}]</span>
          <span class="text-slate-200 font-bold"> ${escapeHtml(ls.text)}</span>
        </div>
      `).join("");
    }

    function addSeciLesson() {
      const mode = document.getElementById("seci-mode-select").value;
      const inp = document.getElementById("seci-lesson-input");
      const txt = inp.value.trim();
      if (!txt) { showToast("⚠️ اكتب القاعدة المستفادة أولاً", "warn"); return; }
      state.seciLessons.push({ time: timeNowLabel(), mode, text: txt });
      inp.value = "";
      logAudit("SECI_KNOWLEDGE", mode, txt);
      setRipple("توثيق معرفة SECI 📚", "إضافة قاعدة جديدة للذاكرة المؤسسية وتحديث الخريطة", "منع تكرار الأخطاء عند تغير المشرفين", "تحويل الخبرة الضمنية إلى معرفة صريحة (+25 XP)", "SECI_KNOWLEDGE");
      showToast("📚 تم حفظ القاعدة في الذاكرة المؤسسية (+25 XP)!");
      renderAll();
    }

    // ==========================================================================
    // 9. منطق التبويب 6: النماذج 0←4 + التواصل + مختبر الاستيعاب العميق لعمر 15 سنة
    // ==========================================================================
    const MODELS_EVOLUTION = [
      {
        short: "النموذج 0",
        title: "النموذج 0: الكود البدائي التقليدي (ورقي / RAM مؤقتة)",
        level: "ما قبل الابتكار — النمط البيروقراطي",
        why: "كشف المشكلة الأساسية: ضياع البيانات عند التحديث واستنزاف 4.5 ساعات يومياً في الكتابة.",
        changes: [
          "الذاكرة: قائمة مؤقتة في RAM تضيع بالكامل بمجرد تحديث المتصفح.",
          "المدخلات: 8 حقول كتابية متعبة لكل غرفة مع زر حفظ صغير بلا تراجع.",
          "المخرجات: نص عشوائي طويل لا يفهمه العامل الأجنبي ولا يلخص للإدارة."
        ]
      },
      {
        short: "النموذج 1",
        title: "النموذج 1: النسخة الرشيقة (Lean & BPR)",
        level: "الابتكار التدريجي وإعادة هندسة العمليات",
        why: "حذف الهدر (Muda) وتفريق الحدث اللحظي (واتساب) عن الحالة التراكمية (التطبيق).",
        changes: [
          "الشبكة المتبخرة (تشك تشك) + أزرار إبهام كبيرة بالأسفل (قانون فيتس وهيك).",
          "حفظ دائم في JSON + مكدس تراجع 30 خطوة للأمان النفسي.",
          "ترجمة ثنائية اللغة (عربي/أوردو) مع الإيموجي وضغط النطاقات (101 إلى 116)."
        ]
      },
      {
        short: "النموذج 2",
        title: "النموذج 2: النسخة المعرفية والسلوكية (HBDI + SECI + بوزان)",
        level: "الابتكار المعرفي والسلوكي",
        why: "تحويل التطبيق من أداة تسجيل جامدة إلى عقل جماعي يراعي نفسية البشر ويحفظ الخبرة.",
        changes: [
          "دمج درع العدالة (هرم ماسلو) وبوابة «سبت المُسلّم ?basket=1» (حفظ الكرامة).",
          "إضافة الخريطة الذهنية الشعاعية (توني بوزان) وقبعات التفكير الست (دي بونو).",
          "تأسيس محرك تحويل المعرفة المؤسسية SECI (نوناكا وتاكيوتشي)."
        ]
      },
      {
        short: "النموذج 3",
        title: "النموذج 3: النسخة الذكية الميدانية (Spatial + NLP + ?verify=1)",
        level: "الابتكار التشغيلي التنبؤي",
        why: "تصفير هدر الحركة وإغلاق فجوة «الإصلاح الشكلي» عبر إشراك الساكن والتنبؤ الوقائي.",
        changes: [
          "الترتيب المكاني للمراجعة حسب الدور (M2 ➔ د4) لتوفير 50% من حركة المصعد.",
          "شريط الإملاء الصوتي السريع ('304 صوبر ومكيف') لتنفيذ أمرين في 3 ثوانٍ.",
          "بوابة تحقق الساكن (?verify=1) + محرك التنبؤ الوقائي (باريتو 80/20)."
        ]
      },
      {
        short: "النموذج 4",
        title: "النموذج 4: المنظومة المحصّنة 2026 (Anti-Fragile + الأمن السيبراني)",
        level: "النظام المضاد للهشاشة (Resilient Architecture)",
        why: "التحصين ضد الأخطاء البشرية، تعثر السيولة، تأخر المقاولين، والهجمات السيبرانية.",
        changes: [
          "إدارة المخاطر: معادلة FMEA، تصعيد SLA 48س، وحارس السيولة ومخصص المخاطر في مَقسوم.",
          "الأمن السيبراني: تنظيف XSS، قفل 3 محاولات، منع تجميد السلال، والكتابة الذرية os.replace + Lock.",
          "تطهير الحشو (Sunk Cost Cleanup) + سجل تدقيق Audit غير قابل للتلاعب."
        ]
      }
    ];

    const STAKEHOLDERS = {
      plumber: {
        btn: "💧 مهندس السباكة",
        mindset: "يفكر بـ <strong>القطعة والمكان والزمن</strong>. يقدّر تحديد نوع العطل (صوبر سيفون / عوامة / محبس) ليحضر عدّته من أول زيارة.",
        emoji: "• 💧 *404* (د2) : تهريب سيفون (صوبر) — ✅ نعم | ❌ لا",
        script: "«يا مهندس السباكة 💧، عندنا بؤرة تهريب في الدور الثاني (404، 407) — الغالب صوبر سيفون. جهّز 6 عوامات وعدتك، نمسح الدور كامل في 15 دقيقة ونقفلها اليوم».",
        why: "تحديد الدور والقطعة مسبقاً يختصر 60% من وقت التشخيص ويمنع ذهاب الفني وعودته للمستودع مرتين."
      },
      ac: {
        btn: "❄️ مهندس التكييف",
        mindset: "يفكر بـ <strong>المسار الهندسي وفرز الأعطال</strong>. يكره الصعود والنزول المتكرر لنفس الدور.",
        emoji: "• ❄️ *103* (ایم ٹو فلور M2) : المكيف (اے سی) 🚨 +48س — ✅ نعم | ❌ لا",
        script: "«حياك الله يا هندسة ❄️، جمعت لك بلاغات التكييف في مسار واحد حسب الدور: M2 (103) والدور الأول (304). نفرز غسيل التصريف عن الكباستور ونقفلها قبل 48 ساعة؟».",
        why: "تجميع الغرف المتجاورة يحترم طاقته اللوجستية ويجعله ينجز البلاغات بسرعة مع التزام بمهلة SLA."
      },
      worker: {
        btn: "🪲 العامل (أوردو)",
        mindset: "يحتاج <strong>وضوحاً بصرياً قاطعاً</strong> بلغته (الأوردو) مع أيقونة حسم (`✅ نعم | ❌ لا`) بلا فقرات طويلة.",
        emoji: "• 🪲 *203* (ایم فلور M) — دواء حشرات (کیڑے مار دوا دینی ہے) — ✅ نعم | ❌ لا",
        script: "رسالة واتساب آلية ثنائية اللغة + طلب الرد برقم الغرفة وعلامة ✅ فور التسليم.",
        why: "تطبيق نظرية الترميز المزدوج (Dual-Coding): الدماغ يعالج الأيقونة واللغة الأم فورياً بلا أخطاء تنفيذ."
      },
      exec: {
        btn: "📋 الإدارة العليا",
        mindset: "تفكر بلغة <strong>المؤشرات الصافية (KPIs) والاستثناءات والجدوى المالية (ROI)</strong>.",
        emoji: "📊 التغطية: 100% | الالتزام: 94% | 🏆 الدور الذهبي: M2 | 🚨 متأخر +48س: 1",
        script: "«تغطية اليوم 100% والالتزام 94%. نوصي بمسح وقائي لصوبر السباكة في د2 بتكلفة 60 ريالاً لتجنب تلف أسقف بقيمة 1,200 ريال، وتم تصعيد بلاغ المقاول المتأخر».",
        why: "الإدارة بالاستثناء (Management by Exception) تحترم وقت القائد وتسرّع اعتماد ميزانيات الوقاية."
      },
      resident: {
        btn: "🚪 الطالب / الساكن",
        mindset: "يستجيب لـ <strong>الاحترام والإنصاف وحفظ الكرامة</strong> (هرم ماسلو)، ويعاند أسلوب الإحراج.",
        emoji: "📥 سبت المُسلّم (?basket=1) • 🛡️ درع العدالة • 👍 تأكيد الصيانة (?verify=1)",
        script: "«يا بطل، غرفتك محمية بدرع العدالة 🛡️ لين يتصلح المكيف، وبخصوص السخان نزّله في السبت تحت وامسح الباركود برقم غرفتك عشان يتسجل لك تعاون 🌟».",
        why: "الإنصاف الإجرائي والتعزيز الإيجابي يحوّلان الساكن من خصم إلى شريك في جودة السكن."
      },
      maqsoom: {
        btn: "🧴 عميل ومورد مَقسوم",
        mindset: "العميل يبحث عن <strong>توفير واضح وأمان دفع</strong>، والمورد يريد <strong>طلباً جاهزاً مدفوعاً</strong>.",
        emoji: "🧴 سلة (2+2): 3/4 مقاعد | 33 ر.س بدل 66 (وفر 50%) | ⏳ 14:30",
        script: "للعميل: «باقي مقعد واحد وتُغلق سلة 2+2 بـ 33 ريالاً فقط!». للمورد بعد 9900: «طلب مؤكد ومدفوع لباقة 2+2 بقيمة 132 ريالاً».",
        why: "إزالة الاحتكاك النفسي للعميل وحماية السيولة للتاجر تضمن استدامة التجارة بصفر مخزون راكد."
      }
    };

    const CONCEPTS_15YO = [
      {
        cat: "الهندسة والبرمجة",
        title: "1. النواة المعيارية الواحدة وفصل اللحظي عن التراكمي (State Machine vs Event Stream)",
        explain15: "تخيّل إن عندك محرك سيارة ممتاز؛ بدل ما تصنع محركاً جديداً لكل سيارة، تقدر تركّب نفس المحرك في سيدان أو جيب أو فان بتغيير الهيكل فقط. في برمجتنا، «الغرفة» في سكن جامعة 3 و«مقعد العطر» في مَقسوم و«حجز الملعب» في قروب 99 كلها تتبع نفس المعادلة: (كيان + حالة + مؤقت + تراجع + مخرج واتساب). والسر الثاني إننا فصلنا «الحدث اللحظي» اللي ينتهي اليوم (مثل صور الوجبات ومكانه الواتساب) عن «الحالة التراكمية» اللي تمتد أياماً (مثل مراجعة سخان بعد 3 أيام ومكانها التطبيق).",
        rigor: "هندسياً، يُبنى النظام كآلة حالات محدودة (Finite State Machine) بفهرس خطي O(N) يقرأ كل السجلات في تمريرة واحدة دون حلقات متداخلة، بينما يُترك تدفق الأحداث اللحظية (Event Stream) لمنصات المراسلة لخفض تضخم قاعدة البيانات وحجم الحزم المنقولة.",
        fallacy: "مغالطة التبسيط المخل: الاعتقاد بأن «النواة الواحدة» تعني نسخ نفس الكود حرفياً بلا تعديل قيود المجال. الحقيقة أن قواعد الأمان والسيولة تختلف (في السكن درع عدالة وSLA 48س، وفي مَقسوم قفل سيولة 132 ر.س ومؤقت 15 دقيقة)، وإهمال قيود كل مجال يكسر النظام."
      },
      {
        cat: "الهندسة والبرمجة",
        title: "2. الذاكرة المتطايرة مقابل الكتابة الذرية وقفل التزامن (RAM vs Atomic os.replace + Lock)",
        explain15: "لو فتحت ملف وورد وكتبت عليه ثم طفت الكهرباء فجأة في منتصف الحفظ، غالباً سيتلف الملف. وفي المواقع، لو ضغط شخصان على آخر مقعد في نفس الجزء من الثانية، قد يبيع الموقع نفس المقعد للاثنين! الحل الذكي من خطوتين: أولاً نضع «قفل بوابة» (Lock) يدخل واحد تلو الآخر، ثانياً لا نكتب فوق الملف الأصلي مباشرة، بل نكتب في ملف جديد مؤقت (.tmp) وإذا اكتمل 100% نستبدله بالأصلي في حركة واحدة فورية (Atomic Replace).",
        rigor: "تعمل دالة os.replace() على مستوى نظام التشغيل (POSIX Atomic Rename) لضمان خاصية الذرية (Atomicity)؛ إما أن ينتقل الملف الجديد بالكامل أو يبقى القديم سليماً، مع استخدام threading.RLock لمنع حالات السباق (Race Conditions) والجمود المتبادل (Deadlocks).",
        fallacy: "مغالطة التبسيط المخل: الظن بأن وجود ملف JSON مع os.replace يكفي لملايين المستخدمين المتزامنين. في الأنظمة متعددة الخوادم (Multi-Server Cloud)، قفل الذاكرة المحلية لا يرى الخوادم الأخرى، لذا ننتقل عند التوسع إلى قواعد بيانات سحابية مثل Supabase/PostgreSQL بقيود معاملات ACID."
      },
      {
        cat: "علم النفس والقيادة",
        title: "3. إزالة الهدر (Lean) وقانونا هيك وفيتس والنظام الأول والثاني لكانمان",
        explain15: "دماغك له وضعان للتشغيل: «النظام الأول» السريع التلقائي وأنت تمشي في الممر وتقرر بلمح البصر، و«النظام الثاني» الهادئ التحليلي وأنت جالس تراجع الأرقام. لو حشوت شاشة المشي بـ 20 زراً صغيراً، سيضيع وقتك وتضغط بالخطأ! «قانون هيك» يقول إن زيادة الخيارات تبطئ القرار، و«قانون فيتس» يقول إن الزر الأكبر والأقرب لإبهامك أسرع وأدق. لذلك جعلنا شاشة الغرف (النظام 1) بأزرار ضخمة وتبخر فوري، وفصلنا شاشة المراجعة والتحليل (النظام 2) في تبويب مستقل.",
        rigor: "يُقاس قانون هيك لوغاريتمياً (T = a + b · log₂(n + 1)) وقانون فيتس بنسبة المسافة إلى عرض الهدف (ID = log₂(2D/W))؛ دمج هذين القانونين مع منهجية Lean (إزالة هدر الحركة Motion Waste عبر الفرز المكاني حسب الدور) هو ما حقق خفض زمن الجولة بنسبة 73%.",
        fallacy: "مغالطة التبسيط المخل: اختزال قانون هيك في «احذف كل الأزرار واجعل كل شيء في قوائم مخفية». إخفاء الإجراءات المتكررة جداً داخل قوائم منسدلة يزيد عدد النقرات ويبطئ العمل؛ الفن هو إبقاء الـ 20% الأكثر استخداماً (مثل «🌟 نظيفة») كزر ضخم ظاهر وإخفاء الـ 80% النادرة."
      },
      {
        cat: "علم النفس والقيادة",
        title: "4. درع العدالة (هرم ماسلو) وتأثير زيجارنيك (الشبكة المتبخرة)",
        explain15: "شيئان يتحكمان في نفسية الميدان: أولاً، حسب «هرم ماسلو»، الإنسان يحتاج الراحة والأمان (مكيف شغال وغرفة بلا تسريب) قبل أن تطالبه بالكمال في القوانين؛ لذلك يمنع «درع العدالة 🛡️» برمجياً مخالفة أي غرفة تنتظر إصلاحاً من المشغّل. ثانياً، «تأثير زيجارنيك» يقول إن الدماغ يظل متوتراً من المهام غير المكتملة؛ فعندما تختفي الغرف النظيفة فور لمسها (تشك تشك)، يصفو ذهنك ولا ترى أمامك إلا ما بقي فعلاً.",
        rigor: "العدالة الإجرائية (Procedural Justice) ترفع الامتثال الطوعي وتخفض الصراعات التنظيمية، بينما يعمل إخفاء العناصر المكتملة (VANISH_STATES) على تقليل الحمل المعرفي البصري (Visual Clutter) داخل الذاكرة العاملة المحدودة للبشر (4 إلى 7 عناصر في آن واحد).",
        fallacy: "مغالطة التبسيط المخل: الاعتقاد بأن «درع العدالة» يعني إعفاء الساكن تماماً من السلامة أو السماح بمخاطر الحريق. في التطبيق الواقعي، الدرع يحمي من المخالفات العادية الناتجة عن تقصير المشغّل، لكنه يُسجّل في سجل Audit ليُتابع المشغّل إغلاق الصيانة خلال 48 ساعة ثم تعود المساءلة الطبيعية."
      },
      {
        cat: "علم النفس والقيادة",
        title: "5. سبت المُسلّم (?basket=1) وعكس الافتراضات ونظرية تقرير المصير",
        explain15: "الطريقة التقليدية مع طالب يطبخ في غرفته هي: «أعطني بطاقتك وسأسحب السخان بالقوة» — والنتيجة صدام وعناد ومحاولة إخفاء السخان في المرة القادمة! هنا استخدمنا «عكس الافتراضات»: بدل أن يلاحق المشرف الطالب، نمنح الطالب خياراً محترماً (يكمل طبخه وينزّل السخان في السبت تحت ويمسح الباركود برقم غرفته). «نظرية تقرير المصير» تثبت أن الإنسان يلتزم بالقانون أكثر عندما يشعر أنه اختار الالتزام بكرامته لا تحت الإذلال.",
        rigor: "يجمع التصميم بين مرحلة التعاطف (Empathize) في التفكير التصميمي، ومبدأ الاستقلالية (Autonomy) في نظرية تقرير المصير (Deci & Ryan)، مع حوكمة أمنية مزدوجة: تأكيد ثنائي ضد انتحال الغرف + تصعيد تلقائي لحالة «سحب سخان» إذا لم يلتزم الطالب بالتسليم.",
        fallacy: "مغالطة التبسيط المخل: الظن بأن التحفيز الإيجابي يلغي الحاجة للضوابط والعواقب. بدون خيار التصعيد («❌ ما نزّله ➔ تحويل لسحب سخان ورفع التكرار») وسجل التدقيق، يتحول التساهل إلى ثغرة يُستغل فيها النظام؛ التوازن بين الاحترام والحزم هو جوهر القيادة."
      },
      {
        cat: "المال والمخاطر",
        title: "6. باريتو (80/20) ومخطط إيشيكاوا والتنبؤ الوقائي وسقف SLA 48 ساعة",
        explain15: "في أغلب المباني والمشاريع، 80% من المشاكل تأتي من 20% فقط من الأسباب أو الأماكن (قاعدة باريتو). لو ظهر لك 3 بلاغات تسريب في الدور الثاني، فهذه ليست صدفة؛ هنا يدخل «مخطط إيشيكاوا» ليسأل: ما السبب الجذري؟ (صوبر سيفون تالف). بدل إصلاح غرفة واحدة كل أسبوع، نرسل السباك يمسح الدور كله بـ 60 ريالاً وقائياً ونمنع تلف أسقف بـ 1,200 ريال. و«سقف SLA 48 ساعة» يضمن ألا يماطل المقاول بلا محاسبة.",
        rigor: "تتحول الصيانة من تفاعلية (Reactive) إلى وقائية وتنبؤية (Predictive Maintenance) عبر رصد التكتلات الإحصائية، مع قياس معامل الخطر FMEA (R = P × I × D) وربط المستخلصات المالية للمقاول بمؤشرات زمن الاستجابة الموثقة بالساعة.",
        fallacy: "مغالطة التبسيط المخل: التعامل مع نسبة 80/20 كقانون رياضي صارم يجب أن يساوي 80% و20% بالضبط! هي مبدأ إحصائي لتوزيع غير متماثل (Power Law) قد يكون 70/30 أو 90/10؛ هدفها ترتيب الأولويات لا إلغاء متابعة الأعطال الفردية الخطرة (كالتماس كهربائي في غرفة واحدة)."
      },
      {
        cat: "المال والمخاطر",
        title: "7. حارس السيولة والقيد المزدوج ونقطة التعادل المعدّلة بالمخاطر",
        explain15: "أكثر سبب يفلّس المشاريع الصغيرة هو الخلط بين «عميل قال بأشتري» وبين «فلوس دخلت الحساب فعلاً»! في مَقسوم، الـ 33 ريالاً التي حجزها العميل قبل التحويل هي «إيراد معلّق» وليست كاش. لو اشتريت الباقة بـ 132 ريالاً من جيبك قبل ما يحوّلون وتراجع اثنان، ستتورط ببضاعة راكدة. وفوق ذلك، لما تحسب متى تبدأ تربح (نقطة التعادل)، لا تفترض إن الدنيا وردية؛ أضف «مخصص مخاطر» (R_reserve) داخل التكاليف الثابتة عشان أي تلف أو شحن طارئ ما يأكل رأس مالك.",
        rigor: "المعادلة المحاسبية المحصّنة: x_BEP_risk = (F + R_reserve) / (P - V)؛ وهي تطبق مبدأ التحفظ المحاسبي (Conservatism) وإدارة التدفق النقدي (Cash Flow Management) عبر شرط حتمي يمنع إصدار أمر الشراء قبل تطابق الكاش المحقق مع تكلفة التوريد.",
        fallacy: "مغالطة التبسيط المخل: الاعتقاد بأن «الربح المحاسبي» يساوي «السيولة النقدية». قد يكون مشروعك رابحاً على الورق بهامش ممتاز، لكنه يتوقف عن العمل فعلياً (أزمة سيولة) إذا كانت أموالك معلّقة عند العملاء أو مجمدة في مخزون غير مُباع."
      },
      {
        cat: "الهندسة والبرمجة",
        title: "8. الذكاء الحتمي (Deterministic) مقابل الذكاء التوليدي (Generative AI) في 2026",
        explain15: "الذكاء التوليدي (مثل شات GPT أو Gemini) ممتاز جداً في الكتابة والترجمة وتوليد الأفكار والكود، لكنه يعمل بالاحتمالات؛ يعني لو سألته نفس السؤال مرتين قد يعطيك صياغتين مختلفتين أو يخطئ أحياناً في حساب دقيق. أما الكود الموجود داخل تطبيقاتك فهو «ذكاء حتمي» (1+1=2 دائماً بنسبة 100%): مستحيل يسمح بشراء باقة مَقسوم والكاش ناقص ريال واحد، ومستحيل ينسى تفعيل درع العدالة. العبقرية في 2026 إنك تستخدم التوليدي كمساعد بناء وتلخيص، وتجعل الحتمي هو الحارس الصارم للأموال والقواعد.",
        rigor: "تُعرف هذه المعمارية الحديثة بـ (Bounded AI + Deterministic Guardrails): حيث تُكتب قواعد الأعمال الحرجة (Business Logic, Auth, Ledger) بشيفرة حتمية قابلة للاختبار بنسبة خطأ 0%، ويُحصر النموذج اللغوي في الواجهة الدلالية ومعالجة النصوص.",
        fallacy: "مغالطة التبسيط المخل: الاعتقاد بأن الذكاء الاصطناعي التوليدي «يغني عن هندسة المنطق» أو أنه يصلح لإدارة قواعد البيانات المالية مباشرة دون شروط برمجية صارمة. ترك قرارات المال أو الصلاحيات لتخمين نموذجي احتمالي يُعد ثغرة معمارية جسيمة."
      },
      {
        cat: "الأمن السيبراني",
        title: "9. الأمن السيبراني العملي: حقن XSS، عزل الصلاحيات، والهندسة الاجتماعية",
        explain15: "الأمن السيبراني مو بس «هاكر بقبعة سوداء في غرفة مظلمة»؛ أغلب الاختراقات العالمية (مثل فنادق MGM وأوبر) صارت بمكالمة هاتفية تخدع الموظف أو بسبب ثغرة بسيطة في الكود! في موقعنا اكتشفنا 4 أشياء خطيرة وسكرناها: (1) لا تطبع كلام الزائر مباشرة كـ HTML وإلا سيحقن كوداً يسرق التحويلات (XSS) ➔ ننظفه بـ escape، (2) لا تكتب الرمز السري داخل كود عام ➔ نحفظه في Secrets ونقفل بعد 3 محاولات، (3) لا تفتح لوحة المشرف للطلاب، (4) امنع حجز كل المقاعد من شخص واحد لتعطيل البيع.",
        rigor: "تندرج هذه الضوابط تحت معايير OWASP Top 10: منع حقن الأكواد (Output Encoding)، ضبط الصلاحيات (Broken Access Control)، مقاومة التخمين (Brute-Force Rate Limiting)، والمقارنة التشفيرية الثابتة زمنياً (Constant-Time Comparison عبر hmac.compare_digest).",
        fallacy: "مغالطة التبسيط المخل: الاعتقاد بأن «الرابط الملغم» يسحب رصيدك البنكي بمجرد النقر عليه بالسحر في كل الحالات، أو أن إخفاء زر الإدارة في الواجهة يكفي للحماية. الحقيقة أن 95% من الروابط تعتمد على خداعك لإدخال OTP أو تثبيت ملف، والحماية الحقيقية تكون بالتحقق على الخادم (Server-Side) وتفعيل MFA/Passkeys."
      },
      {
        cat: "علم النفس والقيادة",
        title: "10. تحيز التكلفة الغارقة (Sunk Cost Fallacy) وإدارة المعرفة المؤسسية (SECI)",
        explain15: "تخيّل إنك تعبت 5 ساعات تبني ميزة رفع صور داخل الموقع، وبعد التجربة اكتشفت إنها تبطئ الموقع وما أحد يحتاجها. «تحيز التكلفة الغارقة» يوسوس لك: حرام أحذفها تعبت فيها! لكن المهندس الناضج يحذفها فوراً لأن إبقاءها يضر المستقبل. وفي نفس الوقت، عشان ما يضيع تعب وخبرة الميدان لما ينتقل المشرف، نستخدم نموذج «SECI» لتحويل الدروس التي في رأسك (المعرفة الضمنية) إلى قواعد مكتوبة في التطبيق (معرفة صريحة) يستفيد منها كل من يأتي بعدك.",
        rigor: "اقتصادياً، التكاليف الغارقة غير قابلة للاسترداد ويجب ألا تدخل في قرارات التخصيص المستقبلي (Marginal Utility). ومعرفياً، يحقق نموذج نوناكا وتاكيوتشي (Socialization, Externalization, Combination, Internalization) استدامة رأس المال الفكري للمؤسسة.",
        fallacy: "مغالطة التبسيط المخل: الخلط بين «التحرر من التكلفة الغارقة» وبين «التخلي السريع عن المشاريع عند أول صعوبة». الحذف الصحيح يكون مبنياً على قياس ميداني حقيقي يثبت أن الميزة لا تضيف قيمة (Dogfooding + Metrics)، لا على الملل أو الاندفاع العاطفي."
      }
    ];

    function renderLearnTab() {
      // 1. تطور النماذج 0 ← 4
      document.getElementById("model-selector-bar").innerHTML = MODELS_EVOLUTION.map((m, i) => {
        const active = state.selectedModelIdx === i;
        return `<button onclick="state.selectedModelIdx=${i}; renderLearnTab();" class="py-2 px-1 rounded-xl font-black text-xs border ${active ? "border-amber-400 bg-amber-500/25 text-amber-200" : "border-white/15 bg-[#161f30] text-slate-300"}">${m.short}</button>`;
      }).join("");

      const cm = MODELS_EVOLUTION[state.selectedModelIdx];
      document.getElementById("model-detail-card").innerHTML = `
        <div class="bg-[#161f30] border border-white/15 rounded-2xl p-3.5 space-y-2">
          <div class="flex flex-wrap justify-between items-center gap-2">
            <div class="font-black text-sm sm:text-base text-white">${cm.title}</div>
            <span class="bg-amber-500/20 border border-amber-400/50 text-amber-200 px-2.5 py-0.5 rounded-lg text-[11px] font-black">${cm.level}</span>
          </div>
          <div class="text-xs text-sky-300 font-bold">💡 لماذا حدث هذا الانتقال؟ ${cm.why}</div>
          <ul class="space-y-1.5 pt-1 text-xs sm:text-sm text-slate-200">
            ${cm.changes.map(c => `<li class="flex items-start gap-1.5"><span class="text-emerald-400 font-black">✦</span><span>${c}</span></li>`).join("")}
          </ul>
        </div>
      `;

      // 2. المترجم الوسيط (التواصل مع التخصصات الـ 6)
      document.getElementById("stakeholder-buttons").innerHTML = Object.entries(STAKEHOLDERS).map(([k, s]) => {
        const active = state.selectedStakeholder === k;
        return `<button onclick="state.selectedStakeholder='${k}'; renderLearnTab();" class="py-2 px-1.5 rounded-xl font-black text-xs border ${active ? "border-purple-400 bg-purple-500/25 text-purple-100" : "border-white/15 bg-[#161f30] text-slate-300"}">${s.btn}</button>`;
      }).join("");

      const stObj = STAKEHOLDERS[state.selectedStakeholder];
      document.getElementById("stakeholder-playbook-card").innerHTML = `
        <div class="bg-[#161f30] border border-purple-400/40 rounded-2xl p-3.5 text-xs sm:text-sm space-y-2 leading-relaxed">
          <div><strong class="text-purple-300">🧠 كيف يفكر هذا التخصص؟</strong> ${stObj.mindset}</div>
          <div class="bg-[#0b0f19] border border-white/10 rounded-xl p-2 font-mono text-xs text-sky-200">${escapeHtml(stObj.emoji)}</div>
          <div class="bg-emerald-500/10 border-r-4 border-emerald-400 rounded-xl p-2.5"><strong class="text-emerald-300">🗣️ نص الحديث المعتمد:</strong> ${stObj.script}</div>
          <div class="text-xs text-slate-400"><strong class="text-amber-300">✨ لماذا ينجح هذا الأسلوب علمياً؟</strong> ${stObj.why}</div>
        </div>
      `;

      // 3. مختبر الاستيعاب العميق لعمر 15 سنة (الفلاتر + الـ 10 بطاقات)
      const cats = ["الكل", "الهندسة والبرمجة", "علم النفس والقيادة", "المال والمخاطر", "الأمن السيبراني"];
      document.getElementById("learn-filter-chips").innerHTML = cats.map(c => {
        const active = state.learnCategory === c;
        return `<button onclick="state.learnCategory='${c}'; renderLearnTab();" class="px-3 py-1.5 rounded-xl font-black text-xs border ${active ? "border-emerald-400 bg-emerald-500/25 text-emerald-100" : "border-white/15 bg-[#161f30] text-slate-300"}">${c}</button>`;
      }).join("");

      const filtered = state.learnCategory === "الكل"
        ? CONCEPTS_15YO
        : CONCEPTS_15YO.filter(item => item.cat === state.learnCategory);

      document.getElementById("fifteen-year-old-cards").innerHTML = filtered.map(item => `
        <article class="bg-[#161f30] border border-white/15 rounded-2xl p-3.5 space-y-2.5">
          <div class="flex flex-wrap justify-between items-center gap-2">
            <h4 class="font-black text-sm sm:text-base text-emerald-300">${item.title}</h4>
            <span class="bg-white/5 border border-white/15 text-slate-300 px-2 py-0.5 rounded-lg text-[10px] font-black">${item.cat}</span>
          </div>
          <div class="bg-amber-500/10 border-r-4 border-amber-400 rounded-xl p-3">
            <div class="text-xs font-black text-amber-300 mb-1">🎯 الشرح الواضح (مستوى عمر 15 سنة — منطق واقعي مباشر):</div>
            <p class="text-xs sm:text-sm text-slate-100 leading-relaxed">${item.explain15}</p>
          </div>
          <div class="bg-sky-500/10 border-r-4 border-sky-400 rounded-xl p-3">
            <div class="text-xs font-black text-sky-300 mb-1">🔬 الضابط العلمي والهندسي الدقيق (كيف يُبنى ويُقاس فعلياً):</div>
            <p class="text-xs text-slate-200 leading-relaxed">${item.rigor}</p>
          </div>
          <div class="bg-rose-500/10 border-r-4 border-rose-400 rounded-xl p-3">
            <div class="text-xs font-black text-rose-300 mb-1">⚠️ مغالطة التبسيط المخل التي يجب تجنبها:</div>
            <p class="text-xs text-rose-100/90 leading-relaxed">${item.fallacy}</p>
          </div>
        </article>
      `).join("");
    }

    // ==========================================================================
    // 10. التنقل والتحديث المتزامن للشريط العلوي وجميع التبويبات + مؤقت الثواني
    // ==========================================================================
    function switchTab(tab) {
      state.activeTab = tab;
      document.querySelectorAll(".tab-panel").forEach(el => el.classList.add("hidden"));
      document.getElementById(`tab-${tab}`).classList.remove("hidden");

      document.querySelectorAll(".nav-btn").forEach(btn => {
        btn.classList.remove("bg-emerald-500", "text-slate-950", "border-emerald-400");
        btn.classList.add("bg-[#111827]", "text-slate-200");
      });
      const activeBtn = document.getElementById(`nav-${tab}`);
      activeBtn.classList.remove("bg-[#111827]", "text-slate-200");
      activeBtn.classList.add("bg-emerald-500", "text-slate-950", "border-emerald-400");

      renderAll();
    }

    function renderHeaderAndAudit() {
      const kpi = computeKpis();
      document.getElementById("hdr-sakan-cov").textContent = `🏢 سكن 3: ${kpi.checkedCount}/90 (${kpi.coveragePct}%)`;
      document.getElementById("hdr-rev-badge").textContent = `🔍 مراجعة: ${kpi.totalReviews}`;
      document.getElementById("nav-rev-cnt").textContent = kpi.totalReviews;
      document.getElementById("hdr-maq-cash").textContent = `🧴 مَقسوم: ${kpi.realizedCash}/132 ر.س`;
      document.getElementById("hdr-audit-cnt").textContent = `🧾 Audit: ${state.auditLog.length}`;
      document.getElementById("hdr-xp-badge").textContent = `⚡ ${kpi.xp} XP`;
      document.getElementById("hdr-level-title").textContent = kpi.levelTitle;

      const slaEl = document.getElementById("hdr-sla-badge");
      if (kpi.slaBreaches > 0) {
        slaEl.classList.remove("hidden");
        slaEl.textContent = `🚨 +48س: ${kpi.slaBreaches}`;
      } else {
        slaEl.classList.add("hidden");
      }

      if (state.activeTab === "security") renderAuditList();
    }

    function renderAll() {
      renderHeaderAndAudit();
      if (state.activeTab === "rooms") renderRoomsTab();
      else if (state.activeTab === "review") renderReviewTab();
      else if (state.activeTab === "maqsoom") renderMaqsoomTab();
      else if (state.activeTab === "security") renderSecurityTab();
      else if (state.activeTab === "mindmap") renderMindmapTab();
      else if (state.activeTab === "learn") renderLearnTab();
    }

    // تحديث حي لعدادات الـ 15 دقيقة في «مَقسوم» كل ثانية دون مقاطعة الكتابة
    setInterval(() => {
      if (state.maqsoom.closed) return;
      const expired = purgeExpiredMaqsoomSeats(true);
      if (expired > 0) {
        renderAll();
        return;
      }
      if (state.activeTab === "maqsoom") {
        state.maqsoom.seats.forEach(s => {
          if (s.paid) return;
          const el = document.querySelector(`[data-seat-timer="${s.id}"]`);
          if (el) {
            const remSec = Math.max(0, Math.floor(RESERVE_TIMEOUT_SEC - (Date.now() - s.reservedAt) / 1000));
            const mm = String(Math.floor(remSec / 60)).padStart(2, "0");
            const ss = String(remSec % 60).padStart(2, "0");
            el.textContent = `${mm}:${ss}`;
          }
        });
      }
    }, 1000);

    // التشغيل الأولي للتطبيق
    switchTab("rooms");
  </script>
</body>
</html>
