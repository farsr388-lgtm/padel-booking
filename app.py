import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# سكن جامعة 3 — النسخة الإشرافية الصافية (v26.1 | البلاغ والتوقيت فقط)
# 102 غرفة: د4(19) • د3(19) • د2(19) • د1(19) • M(19: 201–219) • M2(7: 101–107)
# بلا أي تفاصيل مالية أو عقود • توثيق العطل + وقت الرصد + وقت الإرسال الفعلي
# ==============================================================================

st.set_page_config(
    page_title="سكن جامعة 3 | v26.1",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    '''
<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"] { display: none !important; }
.stApp { background: #060a14 !important; }
.block-container { padding: 0 !important; margin: 0 !important; max-width: 100% !important; }
iframe { width: 100% !important; min-height: 98vh !important; border: none !important; display: block !important; }
</style>
''',
    unsafe_allow_html=True,
)

HTML_APP = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>سكن جامعة 3 | v26.1</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0; padding: 0;
      font-family: 'Cairo', -apple-system, BlinkMacSystemFont, sans-serif;
      background: #060a14; color: #f8fafc;
      scroll-behavior: smooth; overflow-x: hidden;
    }
    button:active { transform: scale(0.96); }
    .ns::-webkit-scrollbar { display: none; }
    .ns { scrollbar-width: none; -ms-overflow-style: none; }
    .card { background: #0f172a; border: 1px solid rgba(148,163,184,.16); border-radius: 16px; }
    details > summary { list-style: none; cursor: pointer; }
    details > summary::-webkit-details-marker { display: none; }
  </style>
</head>
<body class="max-w-[470px] mx-auto px-2 pt-2 pb-12 space-y-2">

  <!-- 1. الشريط العلوي والأدوار الستة والنسب الحية -->
  <section id="top" class="card p-2 space-y-1.5">
    <div class="flex items-center justify-between gap-1.5">
      <div class="flex items-center gap-1.5 min-w-0">
        <span class="text-sm font-black text-white">🏢 سكن جامعة 3</span>
        <span id="round-badge" class="text-[10px] font-black text-sky-300 bg-sky-500/15 px-2 py-0.5 rounded-lg shrink-0">جولة 1 • 102</span>
      </div>
      <div class="flex items-center gap-1">
        <button id="btn-undo" onclick="undo()" class="hidden px-2 py-1 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-200 text-[11px] font-black">↩️</button>
        <button id="btn-dir" onclick="toggleDir()" class="px-2 py-1 rounded-lg bg-[#070b14] border border-white/15 text-slate-300 text-[10px] font-black">⬇️</button>
        <button onclick="go('rep')" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 border border-emerald-400/50 text-emerald-200 text-[11px] font-black">البلاغ ⬇️</button>
      </div>
    </div>
    <div id="floors" class="grid grid-cols-6 gap-1"></div>
    <div id="stats" class="space-y-1"></div>
  </section>

  <!-- 2. شاشة الغرفة والفلاتر والصيانة وأزرار الإبهام -->
  <section class="card p-2 space-y-1.5">
    <div id="filters" class="grid grid-cols-5 gap-1"></div>
    <div id="rooms" class="flex gap-1 overflow-x-auto ns py-0.5"></div>
    <div id="stage"></div>
    <div id="chips" class="flex gap-1 overflow-x-auto ns py-0.5"></div>
    <div class="flex gap-1">
      <input id="note" type="text" maxlength="100" placeholder="وصف إضافي للغرفة أو الموقع (اختياري)..."
             oninput="onNote(this.value)"
             class="flex-1 bg-[#070b14] border border-white/15 focus:border-sky-400 outline-none rounded-xl px-3 py-2 text-xs font-bold text-white placeholder-slate-500" />
      <button onclick="clearNote()" class="px-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-400 text-xs font-black">✕</button>
    </div>
    <div id="controls" class="space-y-1.5"></div>
  </section>

  <!-- 3. المرافق العامة (نظافة + صيانة/مياه المسجد والممرات) -->
  <section id="area" class="card p-2 space-y-1.5"></section>

  <!-- 4. بلاغ وتقرير الواتساب المباشر -->
  <section id="rep" class="card p-2.5 space-y-1.5 border-emerald-500/35">
    <div class="grid grid-cols-2 gap-1.5">
      <button id="rb-bm" onclick="setRep('basem')" class="py-2 rounded-xl bg-emerald-500 text-slate-950 text-xs font-black">🏛️ أ. باسم السلمي</button>
      <button id="rb-op" onclick="setRep('operator')" class="py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black">👷 المشغّل (أردو)</button>
    </div>
    <div id="rep-badge" class="hidden text-[10px] font-black rounded-xl px-2.5 py-1 text-center border"></div>
    <pre id="rep-txt" class="bg-[#060a14] border border-white/10 rounded-xl p-2.5 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed max-h-[46vh] overflow-y-auto"></pre>
    <a id="wa-btn" href="#" target="_blank" onclick="return sendWa()"
       class="block w-full py-3 rounded-xl bg-[#25D366] text-slate-950 text-sm font-black text-center no-underline shadow-lg">
      📲 إرسال البلاغ عبر واتساب (يوثّق الوقت)
    </a>
    <div class="grid grid-cols-4 gap-1">
      <button onclick="copyRep()" class="py-2 rounded-xl bg-slate-800 text-white text-[11px] font-black">📋 نسخ</button>
      <button onclick="markSentManual()" class="py-2 rounded-xl bg-emerald-500/20 border border-emerald-400/50 text-emerald-200 text-[10px] font-black">✓ أُرسل</button>
      <button onclick="saveRep(true)" class="py-2 rounded-xl bg-sky-500/20 border border-sky-400/50 text-sky-200 text-[11px] font-black">💾 حفظ</button>
      <button onclick="go('top')" class="py-2 rounded-xl bg-[#070b14] border border-white/10 text-slate-300 text-[11px] font-black">⬆️ فوق</button>
    </div>
  </section>

  <!-- 5. الأرشيف المحفوظ (مطوي) -->
  <details id="arch-box" class="card px-2.5 py-2"></details>

  <!-- 6. الإعدادات والنسخ الاحتياطي والتصفير (مطوي) -->
  <details id="cfg-box" class="card px-2.5 py-2">
    <summary class="flex justify-between items-center text-xs font-black text-slate-400">
      <span>⚙️ جولة جديدة / أرقام واتساب / نسخ احتياطي / تصفير</span><span>▾</span>
    </summary>
    <div class="pt-2.5 space-y-2">
      <div class="bg-[#070b14] border border-white/10 rounded-xl p-2 space-y-1.5">
        <div class="text-[10px] font-black text-slate-400">أرقام واتساب اختيارية (تُحفظ على جهازك فقط):</div>
        <div class="grid grid-cols-2 gap-1.5">
          <input id="ph-bm" type="tel" dir="ltr" placeholder="أ. باسم: 05xxxxxxxx" oninput="savePhone('basem', this.value)"
                 class="bg-[#0f172a] border border-white/15 rounded-lg px-2 py-1.5 text-[11px] font-bold text-white placeholder-slate-500 text-center outline-none" />
          <input id="ph-op" type="tel" dir="ltr" placeholder="المشغّل: 05xxxxxxxx" oninput="savePhone('operator', this.value)"
                 class="bg-[#0f172a] border border-white/15 rounded-lg px-2 py-1.5 text-[11px] font-bold text-white placeholder-slate-500 text-center outline-none" />
        </div>
        <label class="flex items-center gap-2 text-[11px] font-bold text-slate-300 pt-0.5 cursor-pointer">
          <input id="chk-log" type="checkbox" onchange="toggleLog(this.checked)" class="w-4 h-4 accent-emerald-500" />
          <span>إدراج سجل التعديلات والإرسال في تقرير أ. باسم</span>
        </label>
      </div>

      <button onclick="newRound()" class="w-full py-2.5 rounded-xl bg-amber-500/20 border border-amber-400/50 text-amber-200 text-xs font-black">
        🔄 جولة جديدة (تُبقي البلاغات المفتوحة وتوقيت إرسالها والتكرار)
      </button>

      <div class="grid grid-cols-2 gap-1.5">
        <button onclick="exportJson()" class="py-2 rounded-xl bg-slate-800 border border-white/15 text-sky-200 text-[11px] font-black">💾 تنزيل نسخة JSON</button>
        <label class="py-2 rounded-xl bg-slate-800 border border-white/15 text-emerald-200 text-[11px] font-black text-center cursor-pointer">
          📂 استيراد JSON
          <input type="file" accept=".json,application/json" onchange="importJson(this)" class="hidden" />
        </label>
      </div>

      <div class="grid grid-cols-2 gap-1.5">
        <button id="b-cw" onclick="clearWarns()" class="py-2 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 text-[11px] font-black">🧹 تصفير الإنذارات والتكرار</button>
        <button id="b-wr" onclick="wipeAll()" class="py-2 rounded-xl bg-[#070b14] border border-rose-500/40 text-slate-300 text-[11px] font-black">🗑️ مسح الجولة (يبقى الأرشيف)</button>
      </div>
    </div>
  </details>

  <div id="toast" class="fixed top-2.5 left-1/2 -translate-x-1/2 z-50 pointer-events-none"></div>

  <script>
    // =========================================================================
    // الثوابت الإشرافية (102 غرفة • بلا أي تفاصيل مالية أو تعاقدية)
    // =========================================================================
    const FLOORS = [
      { code: "6", short: "د4", name: "الدور الرابع", urdu: "چوتھی منزل 4", count: 19 },
      { code: "5", short: "د3", name: "الدور الثالث", urdu: "تیسری منزل 3", count: 19 },
      { code: "4", short: "د2", name: "الدور الثاني", urdu: "دوسری منزل 2", count: 19 },
      { code: "3", short: "د1", name: "الدور الأول",  urdu: "پہلی منزل 1",  count: 19 },
      { code: "2", short: "M",  name: "الدور M",      urdu: "ایم فلور M",     count: 19 },
      { code: "1", short: "M2", name: "الدور M2",     urdu: "ایم ٹو فلور M2", count: 7 }
    ];
    const TOTAL = 102;
    const FIVE_DAYS_MS = 5 * 24 * 60 * 60 * 1000;
    const FAULT_KEYS = ["ac", "pl", "el", "ps", "gn"];

    const FM = {
      ac: { l: "تكييف",    e: "❄️", u: "اے سی مرمت",         p: "AC" },
      pl: { l: "سباكة",    e: "💧", u: "پانی لیکج / صوبر",   p: "PL" },
      el: { l: "كهرباء",   e: "⚡", u: "بجلی / ساکٹ مرمت",   p: "EL" },
      ps: { l: "حشرات",    e: "🪲", u: "کیڑے مار اسپرے",     p: "PS" },
      gn: { l: "باب/أخرى", e: "🚪", u: "دروازہ / دیگر مرمت", p: "GN" }
    };

    const DETAIL_CHIPS = {
      pl: ["صوبر", "سيفون", "تسريب/هدر ماء", "مغسلة/حنفية", "تصريف"],
      ac: ["لا يبرد", "تسريب مكيف", "ريموت/ثرموستات", "صوت/عطل"],
      el: ["لمبة", "فيش/سوكيت", "قاطع"],
      ps: ["بق", "صراصير", "رش وقائي"],
      gn: ["باب/قفل", "نافذة", "سرير/أثاث"],
      clean: ["قوارير ماء", "أكل مكشوف", "نفايات", "مسح/أوساخ", "دورة مياه"]
    };

    const AREA_CHIPS = {
      clean: ["مسح/أوساخ", "نفايات", "قوارير ماء", "رائحة"],
      maint: ["صوبر", "سيفون", "تسريب/هدر ماء", "لمبة", "باب/قفل"]
    };

    const KEY = "sakan_u3_v26_1";
    const DAYS_AR = ["الأحد","الإثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت"];
    const $ = id => document.getElementById(id);
    const pad = n => String(n).padStart(2, "0");
    const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

    function fmtClock(ts) {
      const d = new Date(ts), h = d.getHours();
      return `${h % 12 || 12}:${pad(d.getMinutes())} ${h >= 12 ? "م" : "ص"}`;
    }
    function fmtDT(ts) {
      if (!ts) return "—";
      const d = new Date(ts);
      return `${DAYS_AR[d.getDay()]} ${d.getDate()}/${d.getMonth() + 1} – ${fmtClock(ts)}`;
    }
    function fmtShortDT(ts) {
      if (!ts) return "—";
      const d = new Date(ts);
      return `${d.getDate()}/${d.getMonth() + 1} (${fmtClock(ts)})`;
    }
    const timeStr = () => fmtClock(Date.now());
    const dateStr = () => { const d = new Date(); return `${DAYS_AR[d.getDay()]} ${d.getDate()}/${d.getMonth() + 1}`; };

    function normalizePhone(p) {
      const d = String(p || "").replace(/[^\d]/g, "");
      if (!d) return "";
      if (d.startsWith("05") && d.length === 10) return "966" + d.slice(1);
      if (d.startsWith("5") && d.length === 9) return "966" + d;
      return d;
    }

    function ur(t) {
      const map = [
        ["لا يبرد", "ٹھنڈک نہیں"], ["تسريب مكيف", "اے سی لیکج"], ["ريموت|ثرموستات", "ریموٹ / تھرموسٹیٹ"], ["صوت", "آواز"],
        ["صوبر", "فلوٹ والو (صوبر)"], ["سيفون", "فلش / سائفن"], ["تسريب|تهريب|هدر", "پانی لیکج"], ["مغسل|حنفي", "بیسن / نل"], ["تصريف", "نالی بند"],
        ["لمب|إضاء|اضاء", "بلب / لائٹ"], ["فيش|سوكيت", "ساکٹ / پاور"], ["قاطع", "بریکر"],
        ["بق", "کھٹمل اسپرے"], ["صراصير|حشر", "کیڑے مار اسپرے"], ["رش وقائي", "حفاظتی اسپرے"],
        ["باب|قفل", "دروازہ / لاک"], ["نافذ", "کھڑکی"], ["سرير|أثاث|اثاث", "بیڈ / فرنیچر"],
        ["قوارير|ماء|مويه", "پانی کی بوتلیں"], ["أكل|اكل", "کھلا کھانا"], ["نفاي|زبال", "کچرا"], ["مسح|أوساخ|وسخ|نظاف", "صفائی / پونچھا"], ["رائح|ريح", "بدبو"],
        ["مسجد|دور[ةه] مياه|دورات مياه|حمام", "مسجد / واش روم"], ["ممر", "راہداری"], ["درج", "سیڑھیاں"], ["مدخل", "انٹرنس"], ["سبت", "ہیٹر ٹوکری"]
      ];
      const out = map.filter(([r]) => new RegExp(r).test(t || "")).map(([, u]) => u);
      return out.length ? [...new Set(out)].join(" • ") : "چیک کریں";
    }

    const blankFaultCounts = () => ({ ac: 0, pl: 0, el: 0, ps: 0, gn: 0 });
    const blankRoom = (code, floor) => ({
      code, floor,
      cleanDone: false, cleanTs: 0, locked: false,
      cleaning: false, cleanObsTs: 0, cleanSentOpTs: 0, cleanSentBmTs: 0,
      heater: false, heaterObsTs: 0, heaterSentOpTs: 0, heaterSentBmTs: 0,
      basket: false,
      warnings: 0, warningActive: false, warnObsTs: 0, warnSentOpTs: 0, warnSentBmTs: 0,
      cleanCount: 0, heaterCount: 0,
      faultCounts: blankFaultCounts(),
      faults: {}, // { ac: { type, createdTs, ticket, detail, sentOpTs, sentBmTs }, ... }
      note: ""
    });

    function fresh() {
      const rooms = {};
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const c = String(+f.code * 100 + i);
          rooms[c] = blankRoom(c, f.code);
        }
      });
      return {
        v: 26.1,
        roundNo: 1,
        floor: "6",
        room: "601",
        walkDir: 1,
        filter: "all",
        rep: "basem",
        includeLog: true,
        phones: { basem: "", operator: "" },
        areaType: "clean",
        area: "",
        areaNotes: [], // [{ id, kind, place, key, note, ts, sentOpTs, sentBmTs, t }]
        areaCounts: {},
        prevBad: [],
        log: [],
        arch: [],
        rooms
      };
    }

    function normalize(raw) {
      const base = fresh();
      if (!raw || typeof raw !== "object" || !raw.rooms) return base;
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const c = String(+f.code * 100 + i), o = raw.rooms[c];
          if (!o) continue;
          const r = blankRoom(c, f.code);
          r.cleanDone = Boolean(o.cleanDone);
          r.cleanTs = +o.cleanTs || 0;
          r.locked = Boolean(o.locked);
          r.cleaning = Boolean(o.cleaning);
          r.cleanObsTs = +o.cleanObsTs || 0;
          r.cleanSentOpTs = +o.cleanSentOpTs || 0;
          r.cleanSentBmTs = +o.cleanSentBmTs || 0;
          r.heater = Boolean(o.heater);
          r.heaterObsTs = +o.heaterObsTs || 0;
          r.heaterSentOpTs = +o.heaterSentOpTs || 0;
          r.heaterSentBmTs = +o.heaterSentBmTs || 0;
          r.basket = Boolean(o.basket);
          r.warnings = +o.warnings || 0;
          r.warningActive = Boolean(o.warningActive);
          r.warnObsTs = +o.warnObsTs || 0;
          r.warnSentOpTs = +o.warnSentOpTs || 0;
          r.warnSentBmTs = +o.warnSentBmTs || 0;
          r.cleanCount = +o.cleanCount || (r.cleaning ? 1 : 0);
          r.heaterCount = +o.heaterCount || (r.heater ? 1 : 0);
          r.note = typeof o.note === "string" ? o.note : "";
          r.faultCounts = { ...blankFaultCounts(), ...(o.faultCounts && typeof o.faultCounts === "object" ? o.faultCounts : {}) };
          if (o.faults && typeof o.faults === "object") {
            FAULT_KEYS.forEach(k => {
              if (o.faults[k]) {
                r.faults[k] = {
                  type: k,
                  createdTs: +o.faults[k].createdTs || Date.now(),
                  ticket: o.faults[k].ticket || `${FM[k].p}-${c}`,
                  detail: typeof o.faults[k].detail === "string" ? o.faults[k].detail : "",
                  sentOpTs: +o.faults[k].sentOpTs || 0,
                  sentBmTs: +o.faults[k].sentBmTs || 0
                };
              }
            });
          } else if (o.fault && FM[o.fault.type]) {
            const k = o.fault.type;
            r.faults[k] = {
              type: k,
              createdTs: +o.fault.createdTs || Date.now(),
              ticket: `${FM[k].p}-${c}`,
              detail: "",
              sentOpTs: 0,
              sentBmTs: 0
            };
            if (!r.faultCounts[k]) r.faultCounts[k] = 1;
          }
          base.rooms[c] = r;
        }
      });
      base.roundNo = Math.max(1, +raw.roundNo || 1);
      base.floor = FLOORS.some(f => f.code === raw.floor) ? raw.floor : "6";
      base.room = base.rooms[raw.room] ? raw.room : String(+base.floor * 100 + 1);
      base.walkDir = raw.walkDir === -1 ? -1 : 1;
      base.filter = ["all", "issues", "faults", "repeat", "locked"].includes(raw.filter) ? raw.filter : "all";
      base.rep = raw.rep === "operator" ? "operator" : "basem";
      base.includeLog = typeof raw.includeLog === "boolean" ? raw.includeLog : true;
      base.phones = { basem: String(raw.phones?.basem || ""), operator: String(raw.phones?.operator || "") };
      base.areaType = raw.areaType === "maint" ? "maint" : "clean";
      base.areaNotes = Array.isArray(raw.areaNotes) ? raw.areaNotes.map(a => ({
        ...a,
        ts: +a.ts || Date.now(),
        sentOpTs: +a.sentOpTs || 0,
        sentBmTs: +a.sentBmTs || 0
      })) : [];
      base.areaCounts = raw.areaCounts && typeof raw.areaCounts === "object" ? { ...raw.areaCounts } : {};
      base.prevBad = Array.isArray(raw.prevBad) ? raw.prevBad.filter(c => base.rooms[c]) : [];
      base.log = Array.isArray(raw.log) ? raw.log.slice(0, 80) : [];
      base.arch = Array.isArray(raw.arch) ? raw.arch.slice(0, 40) : [];
      return base;
    }

    function load() {
      for (const k of [KEY, "sakan_u3_v26_fresh"]) {
        try {
          const s = localStorage.getItem(k);
          if (s) return normalize(JSON.parse(s));
        } catch {}
      }
      return fresh();
    }

    let app = load(), undoSnap = null, openArch = null, armCW = false, armWR = false, noteT = null;
    const save = () => { try { localStorage.setItem(KEY, JSON.stringify(app)); } catch {} };
    const go = id => $(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
    const toast = t => {
      $("toast").innerHTML = `<div class="bg-slate-900/95 border border-emerald-400 text-emerald-200 px-3 py-1.5 rounded-full text-xs font-black shadow-xl whitespace-nowrap">${esc(t)}</div>`;
      setTimeout(() => { $("toast").innerHTML = ""; }, 1600);
    };
    const copy = t => {
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).catch(() => {});
      else {
        const ta = document.createElement("textarea");
        ta.value = t; ta.style.cssText = "position:fixed;opacity:0";
        document.body.appendChild(ta); ta.select();
        try { document.execCommand("copy"); } catch {}
        ta.remove();
      }
    };

    function markUndo() { undoSnap = JSON.stringify(app); $("btn-undo").classList.remove("hidden"); }
    function undo() {
      if (!undoSnap) return;
      app = JSON.parse(undoSnap); undoSnap = null;
      $("btn-undo").classList.add("hidden");
      save(); render(); toast("↩️ تراجع");
    }
    function log(target, action, mk = "") {
      const ts = fmtShortDT(Date.now());
      if (mk && app.log.length && app.log[0].mk === mk) { app.log[0].a = action; app.log[0].t = ts; return; }
      app.log.unshift({ t: ts, g: target, a: action, mk });
      if (app.log.length > 80) app.log.length = 80;
    }

    // =========================================================================
    // دوال القواعد والتصنيف
    // =========================================================================
    const openFaultKeys = r => FAULT_KEYS.filter(k => Boolean(r.faults && r.faults[k]));
    const hasOpenFault = r => openFaultKeys(r).length > 0;
    const hasComplianceIssue = r => Boolean(r.cleaning || r.heater || r.warningActive);
    const hasAnyActive = r => hasComplianceIssue(r) || hasOpenFault(r);
    const isHidden = r => Boolean(r.cleanDone && r.cleanTs && (Date.now() - r.cleanTs < FIVE_DAYS_MS) && !hasAnyActive(r) && !r.locked);
    const maxFaultTypeRep = r => Math.max(0, ...FAULT_KEYS.map(k => +r.faultCounts?.[k] || 0));
    const maxRep = r => Math.max(r.warnings || 0, r.cleanCount || 0, r.heaterCount || 0, maxFaultTypeRep(r));
    const isRepeated = r => Boolean(
      r.warnings >= 2 || r.cleanCount >= 2 || r.heaterCount >= 2 || maxFaultTypeRep(r) >= 2 ||
      (app.prevBad.includes(r.code) && hasComplianceIssue(r))
    );

    function repDetailsList(r, onlyRepeated = false) {
      const p = [];
      const minV = onlyRepeated ? 2 : 1;
      if (r.warnings >= minV) p.push(r.warnings >= 2 ? `مخالفة ×${r.warnings}` : "إنذار ×1");
      if (r.heaterCount >= minV) p.push(`سخان ×${r.heaterCount}`);
      if (r.cleanCount >= minV) p.push(`نظافة ×${r.cleanCount}`);
      FAULT_KEYS.forEach(k => {
        const cnt = +r.faultCounts?.[k] || 0;
        if (cnt >= minV) p.push(`${FM[k].l} ×${cnt}`);
      });
      if (onlyRepeated && app.prevBad.includes(r.code) && hasComplianceIssue(r)) p.push("مستمر من السابقة");
      return p;
    }

    function faultDescText(fo, roomNote) {
      const parts = [];
      if ((fo.detail || "").trim()) parts.push(fo.detail.trim());
      if ((roomNote || "").trim()) parts.push(roomNote.trim());
      return parts.join(" — ");
    }

    const fRooms = fc => {
      const f = FLOORS.find(x => x.code === fc);
      return Array.from({ length: f.count }, (_, i) => app.rooms[String(+fc * 100 + i + 1)]);
    };
    const visRooms = fc => {
      const list = fRooms(fc);
      if (app.filter === "issues") return list.filter(hasComplianceIssue);
      if (app.filter === "faults") return list.filter(hasOpenFault);
      if (app.filter === "repeat") return list.filter(isRepeated);
      if (app.filter === "locked") return list.filter(r => r.locked);
      return list.filter(r => !isHidden(r));
    };

    function stats() {
      const all = Object.values(app.rooms);
      let ok = 0, bad = 0, fltRooms = 0, lk = 0, un = 0;
      let openTickets = 0, sentOpTickets = 0, unsentTickets = 0;
      const cl = [], ht = [], bt = [], w1 = [], w2 = [], fltList = [], lks = [], reps = [];
      const hotMap = {};

      all.forEach(r => {
        const fks = openFaultKeys(r);
        if (fks.length) {
          fltRooms++;
          fltList.push(r);
          fks.forEach(k => {
            openTickets++;
            if (r.faults[k].sentOpTs) sentOpTickets++;
            else unsentTickets++;
            const hk = `${r.floor}|${k}`;
            (hotMap[hk] = hotMap[hk] || []).push(r.code);
          });
        } else if (hasComplianceIssue(r)) {
          bad++;
        } else if (r.locked) {
          lk++;
        } else if (r.cleanDone || r.basket) {
          ok++;
        } else {
          un++;
        }

        if (r.cleaning) cl.push(r);
        if (r.heater) ht.push(r);
        if (r.basket && !r.heater) bt.push(r);
        if (r.warningActive) (r.warnings >= 2 ? w2 : w1).push(r);
        if (r.locked) lks.push(r);
        if (isRepeated(r)) reps.push(r);
      });

      const areaClean = app.areaNotes.filter(a => a.kind !== "maint");
      const areaMaint = app.areaNotes.filter(a => a.kind === "maint");
      areaMaint.forEach(a => {
        openTickets++;
        if (a.sentOpTs) sentOpTickets++;
        else unsentTickets++;
      });

      const dec = ok + bad, okP = dec ? Math.round(ok / dec * 100) : 0, badP = dec ? 100 - okP : 0;

      const hot = Object.entries(hotMap)
        .filter(([, codes]) => codes.length >= 2)
        .map(([hk, codes]) => {
          const [fc, k] = hk.split("|");
          return { fn: FLOORS.find(x => x.code === fc).name, l: FM[k].l, c: codes };
        });

      const repAreas = Object.entries(app.areaCounts || {})
        .filter(([, cnt]) => cnt >= 2)
        .sort((a, b) => b[1] - a[1]);

      const srt = a => a.sort((x, y) => +x.code - +y.code);
      [cl, ht, bt, w1, w2, fltList, lks].forEach(srt);
      reps.sort((x, y) => maxRep(y) - maxRep(x) || +x.code - +y.code);

      const improved = [], persisted = [];
      app.prevBad.forEach(c => {
        const r = app.rooms[c]; if (!r) return;
        if (hasComplianceIssue(r)) persisted.push(c);
        else if (r.cleanDone || r.basket) improved.push(c);
      });

      return {
        ok, bad, fltRooms, lk, un, dec, okP, badP,
        openTickets, sentOpTickets, unsentTickets,
        cl, ht, bt, w1, w2, fltList, lks, reps, repAreas, hot,
        improved, persisted, areaClean, areaMaint,
        cleanTot: cl.length + areaClean.length
      };
    }

    // =========================================================================
    // توثيق وقت الإرسال الفعلي للمشغّل أو للإدارة
    // =========================================================================
    function markSent(mode, nowTs = Date.now()) {
      let stamped = 0;
      const isOp = mode === "operator";
      Object.values(app.rooms).forEach(r => {
        openFaultKeys(r).forEach(k => {
          const fo = r.faults[k];
          if (isOp && !fo.sentOpTs) { fo.sentOpTs = nowTs; stamped++; }
          if (!isOp && !fo.sentBmTs) { fo.sentBmTs = nowTs; stamped++; }
        });
        if (r.cleaning) {
          if (isOp && !r.cleanSentOpTs) { r.cleanSentOpTs = nowTs; stamped++; }
          if (!isOp && !r.cleanSentBmTs) { r.cleanSentBmTs = nowTs; stamped++; }
        }
        if (r.heater) {
          if (isOp && !r.heaterSentOpTs) { r.heaterSentOpTs = nowTs; stamped++; }
          if (!isOp && !r.heaterSentBmTs) { r.heaterSentBmTs = nowTs; stamped++; }
        }
        if (r.warningActive) {
          if (isOp && !r.warnSentOpTs) { r.warnSentOpTs = nowTs; stamped++; }
          if (!isOp && !r.warnSentBmTs) { r.warnSentBmTs = nowTs; stamped++; }
        }
      });
      app.areaNotes.forEach(a => {
        if (isOp && !a.sentOpTs) { a.sentOpTs = nowTs; stamped++; }
        if (!isOp && !a.sentBmTs) { a.sentBmTs = nowTs; stamped++; }
      });
      if (stamped > 0) {
        log("البلاغات", isOp ? `إرسال للمشغّل (${stamped} بند)` : `إرسال للإدارة (${stamped} بند)`);
      }
      save();
      return stamped;
    }

    // =========================================================================
    // الإجراءات الميدانية والتنقل الذكي
    // =========================================================================
    function toggleDir() {
      app.walkDir = app.walkDir === 1 ? -1 : 1;
      save(); renderTop();
      toast(app.walkDir === 1 ? "الاتجاه: تصاعدي ⬆️" : "الاتجاه: تنازلي ⬇️");
    }
    function pickFloor(fc) {
      flushNote();
      app.floor = fc;
      app.room = (visRooms(fc)[0] || fRooms(fc)[0]).code;
      save(); render();
    }
    function setFilter(f) {
      flushNote();
      app.filter = f;
      const v = visRooms(app.floor);
      if (v.length && !v.some(r => r.code === app.room)) app.room = v[0].code;
      save(); renderTop();
    }
    function pickRoom(c) {
      flushNote();
      if (c !== app.room && app.rooms[c]?.floor === app.floor) {
        app.walkDir = +c > +app.room ? 1 : -1;
      }
      app.room = c;
      save(); renderTop();
    }

    function moveNext(from) {
      const list = visRooms(app.floor).filter(r => r.code !== from);
      if (!list.length) {
        const ord = ["6", "5", "4", "3", "2", "1"], i0 = ord.indexOf(app.floor);
        for (let s = 1; s < 6; s++) {
          const fc = ord[(i0 + s) % 6], nxt = visRooms(fc);
          if (nxt.length) {
            app.floor = fc;
            app.room = app.walkDir === 1 ? nxt[0].code : nxt[nxt.length - 1].code;
            toast(`⬅️ ${FLOORS.find(x => x.code === fc).name}`);
            return;
          }
        }
        toast("🎉 اكتمل الفحص في هذا العرض");
        return;
      }
      const cur = +from;
      const ahead = list.filter(r => app.walkDir === 1 ? +r.code > cur : +r.code < cur);
      if (ahead.length) {
        ahead.sort((a, b) => Math.abs(+a.code - cur) - Math.abs(+b.code - cur));
        app.room = ahead[0].code;
      } else {
        app.walkDir *= -1;
        list.sort((a, b) => Math.abs(+a.code - cur) - Math.abs(+b.code - cur));
        app.room = list[0].code;
      }
    }

    function act(k) {
      flushNote();
      const r = app.rooms[app.room]; if (!r) return;
      if (k === "next") { moveNext(r.code); save(); render(); return; }
      markUndo();
      const c = r.code;

      if (k === "cleaning") {
        r.cleaning = !r.cleaning;
        if (r.cleaning) {
          r.cleanObsTs = Date.now(); r.cleanSentOpTs = 0; r.cleanSentBmTs = 0;
          r.cleanCount = (r.cleanCount || 0) + 1;
          r.cleanDone = false; r.locked = false;
          log(`غرفة ${c}`, r.cleanCount >= 2 ? `رصد نظافة (×${r.cleanCount})` : "رصد ملاحظة نظافة");
          toast(r.cleanCount >= 2 ? `🧹 نظافة ${c} (×${r.cleanCount})` : `🧹 نظافة ${c}`);
        } else {
          r.cleanObsTs = 0; r.cleanSentOpTs = 0; r.cleanSentBmTs = 0;
          log(`غرفة ${c}`, "إغلاق ملاحظة النظافة");
        }
      } else if (k === "heater") {
        if (!r.heater) {
          r.heater = true; r.heaterObsTs = Date.now(); r.heaterSentOpTs = 0; r.heaterSentBmTs = 0;
          r.basket = false; r.cleanDone = false; r.locked = false;
          r.heaterCount = (r.heaterCount || 0) + 1;
          log(`غرفة ${c}`, r.heaterCount >= 2 ? `رصد سخان (×${r.heaterCount})` : "رصد سخان غير مسلّم");
          toast(r.heaterCount >= 2 ? `🍳 سخان ${c} (×${r.heaterCount})` : `🍳 سخان ${c}`);
        } else {
          r.heater = false; r.heaterObsTs = 0; r.heaterSentOpTs = 0; r.heaterSentBmTs = 0;
          r.basket = true;
          log(`غرفة ${c}`, "تسليم السخان بالسبت");
          toast(`📥 بالسبت ${c}`);
        }
      } else if (k === "warn") {
        if (hasOpenFault(r)) {
          toast("🛡️ درع العدالة: يوجد عطل مفتوح");
          return;
        }
        r.cleanDone = false; r.locked = false; r.warningActive = true;
        r.warnObsTs = Date.now(); r.warnSentOpTs = 0; r.warnSentBmTs = 0;
        r.warnings = r.warnings >= 1 ? r.warnings + 1 : 1;
        log(`غرفة ${c}`, r.warnings >= 2 ? `مخالفة تكرار ×${r.warnings}` : "إنذار أول");
        toast(r.warnings >= 2 ? `🚨 تكرار ${c} (×${r.warnings})` : `⚠️ إنذار أول ${c}`);
      } else if (k.startsWith("f:")) {
        const ft = k.slice(2);
        if (r.faults[ft]) {
          const tk = r.faults[ft].ticket;
          delete r.faults[ft];
          log(`غرفة ${c}`, `إغلاق بلاغ ${FM[ft].l} [${tk}]`);
          toast(`✅ أُغلق ${FM[ft].l} (${c})`);
        } else {
          const tk = `${FM[ft].p}-${c}`;
          r.faults[ft] = { type: ft, createdTs: Date.now(), ticket: tk, detail: "", sentOpTs: 0, sentBmTs: 0 };
          r.faultCounts[ft] = (+r.faultCounts[ft] || 0) + 1;
          r.cleanDone = false; r.locked = false;
          const cnt = r.faultCounts[ft];
          log(`غرفة ${c}`, `رصد عطل ${FM[ft].l} [${tk}]${cnt >= 2 ? ` (×${cnt})` : ""}`);
          toast(`${FM[ft].e} ${FM[ft].l} ${c}${cnt >= 2 ? ` (×${cnt})` : ""}`);
        }
      } else if (k === "locked") {
        r.locked = true; r.cleanDone = false;
        log(`غرفة ${c}`, "غرفة مقفلة");
        toast(`🔒 مقفلة ${c}`);
        moveNext(c);
      } else if (k === "done") {
        r.cleanDone = true; r.cleanTs = Date.now();
        r.locked = false;
        r.cleaning = false; r.cleanObsTs = 0; r.cleanSentOpTs = 0; r.cleanSentBmTs = 0;
        r.heater = false; r.heaterObsTs = 0; r.heaterSentOpTs = 0; r.heaterSentBmTs = 0;
        r.warningActive = false; r.warnObsTs = 0; r.warnSentOpTs = 0; r.warnSentBmTs = 0;
        r.faults = {}; r.note = "";
        log(`غرفة ${c}`, "اعتماد تمام وإغلاق الملاحظات");
        toast(maxRep(r) >= 2 ? `🌟 تمام ${c} (سجل التكرار محفوظ)` : `🌟 تمام ${c}`);
        moveNext(c);
      }
      save(); render();
    }

    let currentChips = [];
    function toggleChip(i) {
      const ch = currentChips[i], r = app.rooms[app.room];
      if (!ch || !r) return;
      markUndo();

      if (ch.k === "clean") {
        let parts = (r.note || "").split(/[،,]\s*/).filter(Boolean);
        const has = parts.includes(ch.l);
        if (has) parts = parts.filter(x => x !== ch.l);
        else parts.push(ch.l);
        r.note = parts.join("، ").slice(0, 100);
        if (!has && !r.cleaning) {
          r.cleaning = true; r.cleanObsTs = Date.now(); r.cleanSentOpTs = 0; r.cleanSentBmTs = 0;
          r.cleanCount = (r.cleanCount || 0) + 1;
          r.cleanDone = false; r.locked = false;
        }
        log(`غرفة ${r.code}`, has ? `إزالة تفاصيل: ${ch.l}` : `نظافة: ${ch.l}`);
      } else {
        const fo = r.faults[ch.k];
        if (!fo) return;
        let parts = (fo.detail || "").split(/[،,]\s*/).filter(Boolean);
        const has = parts.includes(ch.l);
        if (has) parts = parts.filter(x => x !== ch.l);
        else parts.push(ch.l);
        fo.detail = parts.join("، ").slice(0, 90);
        log(`غرفة ${r.code}`, `تفاصيل ${FM[ch.k].l} [${fo.ticket}]: ${fo.detail || "عام"}`, `fd:${r.code}:${ch.k}`);
      }
      save(); render();
    }

    function onNote(v) {
      const r = app.rooms[app.room]; if (!r) return;
      r.note = v;
      if (v.trim() && !hasOpenFault(r) && !r.heater && !r.cleaning) {
        r.cleaning = true; r.cleanObsTs = Date.now(); r.cleanSentOpTs = 0; r.cleanSentBmTs = 0;
        r.cleanCount = (r.cleanCount || 0) + 1;
        r.cleanDone = false;
      }
      clearTimeout(noteT);
      noteT = setTimeout(() => {
        if (v.trim()) log(`غرفة ${r.code}`, `ملاحظة: ${v.trim()}`, `n:${r.code}`);
        save(); renderRep(); renderStats();
      }, 250);
      save();
    }
    function flushNote() {
      if (!noteT) return;
      clearTimeout(noteT); noteT = null;
      const r = app.rooms[app.room];
      if (r && (r.note || "").trim()) log(`غرفة ${r.code}`, `ملاحظة: ${r.note.trim()}`, `n:${r.code}`);
      save();
    }
    function clearNote() {
      const r = app.rooms[app.room]; if (!r) return;
      markUndo(); r.note = ""; $("note").value = "";
      log(`غرفة ${r.code}`, "مسح الوصف الإضافي");
      save(); render();
    }
    function clearRoomHistory() {
      const r = app.rooms[app.room]; if (!r) return;
      markUndo();
      r.warnings = 0; r.warningActive = false; r.warnObsTs = 0; r.warnSentOpTs = 0; r.warnSentBmTs = 0;
      r.cleanCount = r.cleaning ? 1 : 0;
      r.heaterCount = r.heater ? 1 : 0;
      r.faultCounts = blankFaultCounts();
      openFaultKeys(r).forEach(k => { r.faultCounts[k] = 1; });
      app.prevBad = app.prevBad.filter(c => c !== r.code);
      log(`غرفة ${r.code}`, "تصفير سجل التكرار للغرفة");
      save(); render(); toast(`🧹 صُفّر سجل ${r.code}`);
    }

    // =========================================================================
    // المرافق العامة (نظافة + صيانة/مياه)
    // =========================================================================
    let currentAreaPresets = [];
    function setAreaType(t) { app.areaType = t; save(); renderArea(); }
    function pickArea(i) { const p = currentAreaPresets[i]; if (!p) return; app.area = app.area === p ? "" : p; save(); renderArea(); }
    function appendAreaChip(txt) {
      const inp = $("area-in"); if (!inp) return;
      const cur = inp.value.trim();
      inp.value = !cur ? txt : (cur.includes(txt) ? cur : `${cur}، ${txt}`);
      inp.focus();
    }
    function addArea() {
      const inp = $("area-in"), v = (inp?.value || "").trim();
      const fl = FLOORS.find(x => x.code === app.floor);
      const place = app.area || (app.areaType === "maint" ? "دورات مياه المسجد" : `ممر ${fl.short}`);
      if (!v && !app.area) { toast("اختر موقعاً أو اكتب وصفاً"); return; }
      markUndo();
      const nt = v || (app.areaType === "maint" ? "يحتاج فحص وإصلاح" : "تحتاج تنظيف");
      const key = `${app.areaType === "maint" ? "صيانة " : ""}${place}`;
      app.areaCounts[key] = (app.areaCounts[key] || 0) + 1;
      const cnt = app.areaCounts[key];
      app.areaNotes.unshift({
        id: "a" + Date.now(), kind: app.areaType, place, key, note: nt,
        ts: Date.now(), sentOpTs: 0, sentBmTs: 0, t: timeStr()
      });
      log(place, `${app.areaType === "maint" ? "صيانة مرافق" : "نظافة عامة"}${cnt >= 2 ? ` (×${cnt})` : ""}: ${nt}`);
      app.area = "";
      save(); render();
      toast(cnt >= 2 ? `${place} (×${cnt})` : `✅ ${place}`);
    }
    function delArea(id) {
      const f = app.areaNotes.find(x => x.id === id);
      markUndo();
      app.areaNotes = app.areaNotes.filter(x => x.id !== id);
      if (f) log(f.place, "إغلاق ملاحظة مرافق عامة");
      save(); render();
    }

    // =========================================================================
    // التقارير الصافية: توضيح العطل/الملاحظة + متى رُصد + متى أُرسل (صفر مالية)
    // =========================================================================
    function sendLineForBasem(sentOpTs, sentBmTs) {
      const opPart = sentOpTs ? `أُرسل للمشغّل: ${fmtDT(sentOpTs)}` : "لم يُرسل للمشغّل بعد";
      const bmPart = sentBmTs ? ` | أُرسل للإدارة: ${fmtShortDT(sentBmTs)}` : "";
      return opPart + bmPart;
    }

    function sendLineForOp(sentOpTs, sendingNowTs) {
      if (sentOpTs) return `أُرسل سابقاً: ${fmtDT(sentOpTs)}`;
      if (sendingNowTs) return `وقت الإرسال: ${fmtDT(sendingNowTs)}`;
      return "جديد (لم يُرسل بعد)";
    }

    function reportText(mode, sendingNowTs = 0) {
      const s = stats();
      const repRoomTag = (r, urduMode = false) => {
        const list = repDetailsList(r, true);
        if (!list.length) return "";
        return urduMode ? ` [بار بار: ${list.join("، ")}]` : ` [${list.join("، ")}]`;
      };
      const xTag = c => c >= 2 ? ` ×${c}` : "";

      if (mode === "operator") {
        const L = [
          "السلام عليكم ورحمة الله وبركاته 🌹",
          `🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*`,
          `📅 *تاريخ البلاغ:* ${fmtDT(sendingNowTs || Date.now())}`,
          "المشرف: *فارس العصيمي*",
          "────────────────────"
        ];
        const hasAnything = s.fltList.length || s.cl.length || s.ht.length || s.w1.length || s.w2.length || app.areaNotes.length;
        if (!hasAnything) { L.push("✅ لا توجد بلاغات مفتوحة حالياً."); return L.join("\n"); }

        const prio = [
          ...s.reps.filter(hasAnyActive).map(r => `${r.code} (${repDetailsList(r, true).join("، ")})`),
          ...s.repAreas.filter(([k]) => app.areaNotes.some(a => a.key === k)).map(([k, cnt]) => `${k} (×${cnt})`)
        ];
        if (prio.length) L.push(`🔁 *متكرر (بار بار):* ${prio.join(" | ")}`, "");

        if (s.fltList.length || s.areaMaint.length) {
          L.push("🛠️ *بلاغات الصيانة (مرمت کے کام):*");
          s.fltList.forEach(r => {
            const fl = FLOORS.find(f => f.code === r.floor);
            openFaultKeys(r).forEach(k => {
              const fo = r.faults[k], meta = FM[k];
              const repF = (+r.faultCounts[k] || 0) >= 2 ? ` [بار بار ×${r.faultCounts[k]}]` : "";
              const desc = faultDescText(fo, r.note);
              L.push(`• ${meta.e} *غرفة ${r.code}* (${fl.urdu}) [${fo.ticket}] — *${meta.l}* (${meta.u})${repF}${desc ? `\n  الوصف: ${desc} (${ur(desc)})` : ""}\n  رُصد: ${fmtDT(fo.createdTs)} | ${sendLineForOp(fo.sentOpTs, sendingNowTs)} — ✅ نعم | ❌ لا`);
            });
          });
          s.areaMaint.forEach(a => {
            const ac = app.areaCounts[a.key] || 0;
            L.push(`• 💧 *${a.place}*${ac >= 2 ? ` [بار بار ×${ac}]` : ""} — ${a.note} (${ur(a.place + " " + a.note)})\n  رُصد: ${fmtDT(a.ts)} | ${sendLineForOp(a.sentOpTs, sendingNowTs)} — ✅ نعم | ❌ لا`);
          });
          L.push("");
        }

        if (s.cl.length || s.areaClean.length) {
          L.push("🧹 *ملاحظات النظافة (صفائی کے کام):*");
          s.cl.forEach(r => {
            const fl = FLOORS.find(f => f.code === r.floor);
            const nt = (r.note || "").trim() || "تحتاج تنظيف";
            L.push(`• *غرفة ${r.code}* (${fl.urdu})${r.heater ? " [مع سخان + ہیٹر]" : ""}${repRoomTag(r, true)} — ${nt} (${ur(nt)})\n  رُصد: ${fmtDT(r.cleanObsTs || Date.now())} | ${sendLineForOp(r.cleanSentOpTs, sendingNowTs)} — ✅ نعم | ❌ لا`);
          });
          s.areaClean.forEach(a => {
            const ac = app.areaCounts[a.key] || 0;
            L.push(`• *${a.place}*${ac >= 2 ? ` [بار بار ×${ac}]` : ""} — ${a.note} (${ur(a.place + " " + a.note)})\n  رُصد: ${fmtDT(a.ts)} | ${sendLineForOp(a.sentOpTs, sendingNowTs)} — ✅ نعم | ❌ لا`);
          });
          L.push("");
        }

        const htOnly = s.ht.filter(r => !r.cleaning);
        if (htOnly.length) {
          L.push("🍳 *السخانات (ہیٹر):*");
          htOnly.forEach(r => {
            const nt = (r.note || "").trim();
            L.push(`• *غرفة ${r.code}* (${FLOORS.find(f => f.code === r.floor).urdu})${repRoomTag(r, true)}${nt ? ` — ${nt}` : ""} — متابعة تسليم بالسبت\n  رُصد: ${fmtDT(r.heaterObsTs || Date.now())} | ${sendLineForOp(r.heaterSentOpTs, sendingNowTs)} — ✅ نعم | ❌ لا`);
          });
          L.push("");
        }

        const wOnly = [...s.w2, ...s.w1].filter(r => !r.cleaning && !r.heater);
        if (wOnly.length) {
          L.push("⚠️ *إنذارات ومخالفات (وارننگ / خلاف ورزی):*");
          wOnly.forEach(r => {
            const kTxt = r.warnings >= 2 ? `مخالفة تكرار ×${r.warnings} (بار بار)` : "إنذار أول (پہلی وارننگ)";
            const nt = (r.note || "").trim();
            L.push(`• *غرفة ${r.code}* (${FLOORS.find(f => f.code === r.floor).urdu}): ${kTxt}${nt ? ` — ${nt}` : ""}\n  رُصد: ${fmtDT(r.warnObsTs || Date.now())} | ${sendLineForOp(r.warnSentOpTs, sendingNowTs)} — ✅ نعم | ❌ لا`);
          });
        }

        s.hot.forEach(h => L.push(`🔮 *تكرار نفس العطل في الدور:* ${h.l} في ${h.fn} (${h.c.join("، ")})`));
        return L.join("\n").trim();
      }

      // تقرير أ. باسم السلمي — إشراف وتوثيق البلاغ والتوقيت فقط
      const L = [
        "سعادة *أ. باسم السلمي* المحترم 🌹",
        `📋 *بلاغ وتقرير جولة سكن جامعة 3 — الجولة #${app.roundNo}*`,
        `📅 *وقت التقرير:* ${fmtDT(sendingNowTs || Date.now())}`,
        "────────────────────",
        `• *الإجمالي:* ${TOTAL} غرفة (د4:19 • د3:19 • د2:19 • د1:19 • M:19 • M2:7)`,
        `• *ملخص الجولة:* ✅ ممتثل: *${s.dec ? s.okP + "%" : "—"}* (${s.ok}) | ⚠️ ملاحظات: *${s.dec ? s.badP + "%" : "—"}* (${s.bad}) | 🛠️ عطل: *${s.fltRooms}* | 🔒 مقفلة: *${s.lk}* | ⏳ متبقي: *${s.un}*`
      ];

      L.push("", `• 🛠️ *بلاغات الصيانة (${s.openTickets} مفتوحة | أُرسل للمشغّل: ${s.sentOpTickets} • لم يُرسل: ${s.unsentTickets}):*`);
      if (!s.fltList.length && !s.areaMaint.length) {
        L.push("   - لا توجد أعطال صيانة مرصودة حالياً");
      } else {
        s.fltList.forEach(r => {
          const fl = FLOORS.find(f => f.code === r.floor);
          openFaultKeys(r).forEach(k => {
            const fo = r.faults[k], meta = FM[k];
            const desc = faultDescText(fo, r.note);
            L.push(`   - غرفة *${r.code}* (${fl.short}) [${fo.ticket}] — *${meta.l}*${xTag(+r.faultCounts[k] || 0)}${desc ? `: ${desc}` : ""}`);
            L.push(`     رُصد: ${fmtDT(fo.createdTs)} | ${sendLineForBasem(fo.sentOpTs, fo.sentBmTs || sendingNowTs)}`);
          });
        });
        s.areaMaint.forEach(a => {
          const ac = app.areaCounts[a.key] || 0;
          L.push(`   - *${a.place}*${xTag(ac)}: ${a.note}`);
          L.push(`     رُصد: ${fmtDT(a.ts)} | ${sendLineForBasem(a.sentOpTs, a.sentBmTs || sendingNowTs)}`);
        });
      }

      L.push("", `• 🧹 *ملاحظات النظافة (${s.cleanTot}):*`);
      if (!s.cleanTot) L.push("   - لا توجد ملاحظات نظافة مفتوحة");
      else {
        s.cl.forEach(r => {
          const nt = (r.note || "").trim();
          L.push(`   - غرفة *${r.code}*${xTag(r.cleanCount)}${r.heater ? " [مع سخان]" : ""}${nt ? `: ${nt}` : ""}`);
          L.push(`     رُصد: ${fmtDT(r.cleanObsTs || Date.now())} | ${sendLineForBasem(r.cleanSentOpTs, r.cleanSentBmTs || sendingNowTs)}`);
        });
        s.areaClean.forEach(a => {
          const ac = app.areaCounts[a.key] || 0;
          L.push(`   - *${a.place}*${xTag(ac)}: ${a.note}`);
          L.push(`     رُصد: ${fmtDT(a.ts)} | ${sendLineForBasem(a.sentOpTs, a.sentBmTs || sendingNowTs)}`);
        });
      }

      L.push("", `• 🍳 *السخانات غير المسلّمة (${s.ht.length}):* ${s.ht.length ? "" : "لا يوجد"}${s.bt.length ? `${s.ht.length ? " | " : ""}📥 سُلّم بالسبت: ${s.bt.map(r => r.code).join("، ")}` : ""}`);
      s.ht.forEach(r => {
        L.push(`   - غرفة *${r.code}*${xTag(r.heaterCount)}${r.cleaning ? " [مع نظافة]" : ""} — رُصد: ${fmtShortDT(r.heaterObsTs || Date.now())} | ${r.heaterSentOpTs ? `أُرسل للمشغّل: ${fmtShortDT(r.heaterSentOpTs)}` : "لم يُرسل بعد"}`);
      });

      if (s.w1.length || s.w2.length) {
        L.push("", "• ⚠️ *الإنذارات والمخالفات:*");
        if (s.w1.length) L.push(`   - إنذار أول: ${s.w1.map(r => `${r.code}${r.warnObsTs ? ` (${fmtShortDT(r.warnObsTs)})` : ""}`).join("، ")}`);
        if (s.w2.length) L.push(`   - مخالفة تكرار: ${s.w2.map(r => `${r.code} ×${r.warnings}${r.warnObsTs ? ` (${fmtShortDT(r.warnObsTs)})` : ""}`).join("، ")}`);
      }

      if (s.reps.length || s.repAreas.length) {
        const items = [
          ...s.reps.map(r => `${r.code} (${repDetailsList(r, true).join("، ")} — ${hasAnyActive(r) ? "مفتوح" : ((r.cleanDone || r.basket) ? "أُغلق" : "مسجّل")})`),
          ...s.repAreas.map(([k, cnt]) => `${k} (×${cnt})`)
        ];
        L.push("", `• 🔁 *المتكررون (${items.length}):* ${items.join(" | ")}`);
      }

      if (app.prevBad.length && (s.improved.length || s.persisted.length)) {
        L.push(`• 📌 *مقارنة بالجولة السابقة:* تحسّن ✅ *${s.improved.length ? s.improved.join("، ") : "—"}* | مستمر *${s.persisted.length ? s.persisted.join("، ") : "لا يوجد"}*`);
      }

      if (s.lks.length) L.push(`• 🔒 *غرف مقفلة (${s.lks.length}):* ${s.lks.map(r => r.code).join("، ")}`);
      s.hot.forEach(h => L.push(`• 🔮 *ملاحظة متكررة في الدور:* ${h.l} في ${h.fn} (${h.c.join("، ")})`));

      if (app.includeLog && app.log.length) {
        L.push("────────────────────", `📝 *سجل الرصد والإرسال (${app.log.length}):*`);
        app.log.slice(0, 15).forEach(e => L.push(`- [${e.t}] ${e.g}: ${e.a}`));
        if (app.log.length > 15) L.push(`- ... و${app.log.length - 15} حركة محفوظة`);
      }

      L.push(
        "────────────────────",
        "يقتصر هذا التقرير على توثيق ما رُصد في الجولة وتوقيت الإبلاغ فقط، وما عدا ذلك من إجراءات أو تعاملات تنفيذية فهو خارج نطاق الإشراف.",
        "فارس العصيمي"
      );
      return L.join("\n");
    }

    function waUrlFor(mode, text) {
      const num = normalizePhone(app.phones?.[mode] || "");
      return num ? `https://wa.me/${num}?text=${encodeURIComponent(text)}` : `https://wa.me/?text=${encodeURIComponent(text)}`;
    }

    function setRep(m) { app.rep = m; save(); renderRep(); }
    function toggleLog(v) { app.includeLog = Boolean(v); save(); renderRep(); }
    function savePhone(who, v) { app.phones[who] = v; save(); renderRep(); }
    function copyRep() { flushNote(); renderRep(); copy(reportText(app.rep)); toast("📋 تم النسخ (اضغط «✓ أُرسل» لو أرسلته)"); }

    function markSentManual() {
      flushNote();
      const cnt = markSent(app.rep, Date.now());
      saveRep(false);
      render();
      toast(cnt ? `✓ توثّق وقت الإرسال لـ ${cnt} بند` : "كل البنود الحالية موثّق إرسالها مسبقاً");
    }

    function sendWa() {
      flushNote();
      const now = Date.now();
      const txt = reportText(app.rep, now);
      $("wa-btn").href = waUrlFor(app.rep, txt);
      markSent(app.rep, now);
      saveRepWithText(txt, false);
      setTimeout(() => render(), 80);
      return true;
    }

    function saveRepWithText(text, notify) {
      const s = stats();
      if (!notify && app.arch.length && app.arch[0].text === text) return;
      app.arch.unshift({
        id: "r" + Date.now(), d: dateStr(), t: timeStr(), m: app.rep,
        sum: `ج${app.roundNo} • صيانة ${s.openTickets} (مُرسل ${s.sentOpTickets}) • نظافة ${s.cleanTot} • متكرر ${s.reps.length + s.repAreas.length}`,
        text
      });
      if (app.arch.length > 40) app.arch.length = 40;
      save();
      if (notify) { renderArch(); toast("💾 حُفظ البلاغ بالأرشيف"); }
    }

    function saveRep(notify) {
      saveRepWithText(reportText(app.rep), notify);
    }

    function toggleArch(id) { openArch = openArch === id ? null : id; renderArch(); }
    function copyArch(id) { const x = app.arch.find(r => r.id === id); if (x) { copy(x.text); toast("📋 نُسخ"); } }
    function delArch(id) { app.arch = app.arch.filter(r => r.id !== id); if (openArch === id) openArch = null; save(); renderArch(); }

    // =========================================================================
    // الجولة الجديدة، النسخ الاحتياطي، والتصفير الآمن
    // =========================================================================
    function newRound() {
      flushNote(); markUndo();
      const badNow = Object.values(app.rooms).filter(hasComplianceIssue).map(r => r.code);
      if (badNow.length) app.prevBad = badNow;
      app.roundNo += 1;
      Object.values(app.rooms).forEach(r => { r.cleanDone = false; r.cleanTs = 0; r.locked = false; });
      log("النظام", `بدء الجولة #${app.roundNo} (مرجعية المتابعة: ${app.prevBad.length})`);
      save(); render(); go("top");
      toast(`🔄 بدأت الجولة #${app.roundNo}`);
    }

    function clearWarns() {
      const b = $("b-cw");
      if (!armCW) { armCW = true; b.textContent = "⚠️ تأكيد التصفير؟"; setTimeout(() => { armCW = false; b.textContent = "🧹 تصفير الإنذارات والتكرار"; }, 3500); return; }
      armCW = false; b.textContent = "🧹 تصفير الإنذارات والتكرار";
      markUndo();
      Object.values(app.rooms).forEach(r => {
        r.warnings = 0; r.warningActive = false; r.warnObsTs = 0; r.warnSentOpTs = 0; r.warnSentBmTs = 0;
        r.cleanCount = r.cleaning ? 1 : 0;
        r.heaterCount = r.heater ? 1 : 0;
        r.faultCounts = blankFaultCounts();
        openFaultKeys(r).forEach(k => { r.faultCounts[k] = 1; });
      });
      app.areaCounts = {};
      app.areaNotes.forEach(a => { app.areaCounts[a.key] = (app.areaCounts[a.key] || 0) + 1; });
      app.prevBad = [];
      log("النظام", "تصفير الإنذارات وسجل التكرار");
      save(); render(); toast("🧹 صُفّرت الإنذارات والتكرار");
    }

    function wipeAll() {
      const b = $("b-wr");
      if (!armWR) { armWR = true; b.textContent = "⚠️ تأكيد المسح الكامل؟"; setTimeout(() => { armWR = false; b.textContent = "🗑️ مسح الجولة (يبقى الأرشيف)"; }, 3500); return; }
      armWR = false; b.textContent = "🗑️ مسح الجولة (يبقى الأرشيف)";
      markUndo(); saveRep(false);
      const keepArch = app.arch.slice(), keepPhones = { ...app.phones };
      app = fresh(); app.arch = keepArch; app.phones = keepPhones;
      save(); render(); go("top");
      toast("🗑️ بداية جديدة صفرية (الأرشيف محفوظ)");
    }

    function exportJson() {
      const blob = new Blob([JSON.stringify(app, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `sakan_u3_v26_1_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      toast("💾 نُزّلت النسخة الاحتياطية");
    }

    function importJson(inp) {
      const file = inp?.files?.[0]; if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const parsed = JSON.parse(String(reader.result || "{}"));
          if (!parsed.rooms) { toast("❌ ملف غير صالح"); return; }
          markUndo();
          app = normalize(parsed);
          save(); render(); toast("✅ تم استيراد النسخة");
        } catch { toast("❌ تعذّرت قراءة الملف"); }
      };
      reader.readAsText(file);
      inp.value = "";
    }

    // =========================================================================
    // دوال العرض
    // =========================================================================
    function renderStats() {
      const s = stats();
      $("stats").innerHTML = `
        <div class="flex justify-between text-[11px] font-black">
          <span class="text-emerald-300">✅ ${s.dec ? s.okP + "%" : "—"} (${s.ok})</span>
          <span class="text-sky-300">🛠️ ${s.openTickets}${s.unsentTickets ? ` <span class="text-amber-300">📤${s.unsentTickets}</span>` : ""}</span>
          <span class="text-teal-300">🧹 ${s.cleanTot}</span>
          <span class="text-amber-300">🍳 ${s.ht.length}</span>
          <span class="text-rose-300">🔁 ${s.reps.length + s.repAreas.length}</span>
          <span class="text-slate-400">⏳ ${s.un}</span>
        </div>
        <div class="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden flex">
          <div class="bg-emerald-400" style="width:${s.ok / TOTAL * 100}%"></div>
          <div class="bg-rose-500" style="width:${s.bad / TOTAL * 100}%"></div>
          <div class="bg-sky-400" style="width:${s.fltRooms / TOTAL * 100}%"></div>
          <div class="bg-slate-400" style="width:${s.lk / TOTAL * 100}%"></div>
        </div>`;
    }

    function renderTop() {
      $("round-badge").textContent = `جولة ${app.roundNo} • ${TOTAL}`;
      $("btn-dir").textContent = app.walkDir === 1 ? "⬆️" : "⬇️";
      $("floors").innerHTML = FLOORS.map(f => {
        const rem = fRooms(f.code).filter(r => !isHidden(r)).length;
        return `<button onclick="pickFloor('${f.code}')" class="py-1.5 rounded-xl text-xs font-black border ${app.floor === f.code ? "bg-emerald-500 text-slate-950 border-emerald-300" : "bg-[#070b14] text-slate-300 border-white/10"}"><div>${f.short}</div><div class="text-[9px] opacity-80">${rem}/${f.count}</div></button>`;
      }).join("");
      renderStats();

      const fr = fRooms(app.floor);
      $("filters").innerHTML = [
        ["all",    `الكل(${fr.filter(r => !isHidden(r)).length})`,         "bg-sky-500 text-slate-950 border-sky-300"],
        ["issues", `ملاحظات(${fr.filter(hasComplianceIssue).length})`,     "bg-amber-400 text-slate-950 border-amber-200"],
        ["faults", `أعطال(${fr.filter(hasOpenFault).length})`,             "bg-indigo-500 text-white border-indigo-300"],
        ["repeat", `متكرر(${fr.filter(isRepeated).length})`,               "bg-rose-500 text-white border-rose-300"],
        ["locked", `مقفلة(${fr.filter(r => r.locked).length})`,            "bg-slate-500 text-white border-slate-300"]
      ].map(([id, lb, on]) => `<button onclick="setFilter('${id}')" class="py-1.5 rounded-xl text-[9.5px] font-black border ${app.filter === id ? on : "bg-[#070b14] text-slate-400 border-white/10"}">${lb}</button>`).join("");

      const vis = visRooms(app.floor);
      $("rooms").innerHTML = vis.length ? vis.map(r => {
        let cls = "bg-[#161f30] text-slate-200 border-white/10", px = "";
        const mx = maxRep(r) >= 2 ? `×${maxRep(r)}` : "";
        if (r.warningActive && r.warnings >= 2) { cls = "bg-rose-500/30 text-rose-100 border-rose-400"; px = "🚨"; }
        else if (r.cleaning && r.heater) { cls = "bg-orange-500/30 text-orange-100 border-orange-400"; px = "🧹🍳"; }
        else if (hasOpenFault(r)) { cls = "bg-sky-500/25 text-sky-100 border-sky-400"; px = "🛠️"; }
        else if (r.heater) { cls = "bg-amber-500/25 text-amber-100 border-amber-400"; px = "🍳"; }
        else if (r.cleaning) { cls = "bg-teal-500/25 text-teal-100 border-teal-400"; px = "🧹"; }
        else if (r.warningActive) { cls = "bg-orange-500/25 text-orange-100 border-orange-400"; px = "⚠️"; }
        else if (r.locked) { cls = "bg-slate-700 text-slate-200 border-slate-500"; px = "🔒"; }
        else if (isRepeated(r)) { cls = "bg-rose-950/60 text-rose-200 border-rose-500/50"; px = "🔁"; }
        return `<button onclick="pickRoom('${r.code}')" class="${cls} ${r.code === app.room ? "ring-2 ring-emerald-400 text-white" : ""} border rounded-xl px-2.5 py-1.5 text-xs font-black shrink-0">${px}${r.code}${mx}</button>`;
      }).join("") : `<span class="text-xs font-black text-emerald-300 py-1">✅ لا توجد غرف متبقية بهذا الفلتر</span>`;

      const r = app.rooms[app.room], fl = FLOORS.find(x => x.code === r.floor), tags = [], timeLines = [];
      const fks = openFaultKeys(r);
      fks.forEach(k => {
        const fo = r.faults[k];
        const sentTxt = fo.sentOpTs ? `أُرسل ${fmtShortDT(fo.sentOpTs)} ✓` : "لم يُرسل بعد";
        tags.push(`<span class="bg-sky-500/25 border border-sky-400 text-sky-100 px-2 py-0.5 rounded-full text-[10px] font-black">${FM[k].e} ${fo.ticket}${fo.detail ? ` (${esc(fo.detail)})` : ""}${(+r.faultCounts[k] || 0) >= 2 ? ` ×${r.faultCounts[k]}` : ""}</span>`);
        timeLines.push(`<div class="text-[10px] text-slate-300 font-bold">${FM[k].e} <b>${FM[k].l}</b> — رُصد: ${fmtShortDT(fo.createdTs)} • <span class="${fo.sentOpTs ? "text-emerald-300" : "text-amber-300"}">${sentTxt}</span></div>`);
      });
      if (r.cleaning) {
        tags.push(`<span class="bg-teal-500/25 border border-teal-400 text-teal-200 px-2 py-0.5 rounded-full text-[10px] font-black">🧹 نظافة${r.cleanCount >= 2 ? ` ×${r.cleanCount}` : ""}</span>`);
        timeLines.push(`<div class="text-[10px] text-slate-300 font-bold">🧹 نظافة — رُصد: ${fmtShortDT(r.cleanObsTs || Date.now())} • <span class="${r.cleanSentOpTs ? "text-emerald-300" : "text-amber-300"}">${r.cleanSentOpTs ? `أُرسل ${fmtShortDT(r.cleanSentOpTs)} ✓` : "لم يُرسل بعد"}</span></div>`);
      }
      if (r.heater) {
        tags.push(`<span class="bg-amber-500/25 border border-amber-400 text-amber-200 px-2 py-0.5 rounded-full text-[10px] font-black">🍳 سخان${r.heaterCount >= 2 ? ` ×${r.heaterCount}` : ""}</span>`);
      }
      if (r.basket && !r.heater) tags.push(`<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2 py-0.5 rounded-full text-[10px] font-black">📥 سُلّم بالسبت</span>`);
      if (r.warningActive) tags.push(`<span class="${r.warnings >= 2 ? "bg-rose-500/25 border-rose-400 text-rose-200" : "bg-orange-500/25 border-orange-400 text-orange-200"} border px-2 py-0.5 rounded-full text-[10px] font-black">${r.warnings >= 2 ? `🚨 مخالفة ×${r.warnings}` : "⚠️ إنذار 1"}</span>`);
      if (r.locked) tags.push(`<span class="bg-slate-700 border border-slate-500 text-slate-200 px-2 py-0.5 rounded-full text-[10px] font-black">🔒 مقفلة</span>`);

      const rHist = repDetailsList(r, false);
      $("stage").innerHTML = `
        <div class="bg-[#070b14] border border-white/10 rounded-2xl py-2 px-3 text-center space-y-1">
          <div class="text-[11px] font-bold text-slate-400">${fl.name} (${fl.count} غرفة)</div>
          <div class="text-5xl font-black text-white leading-none">${r.code}</div>
          <div class="flex flex-wrap justify-center gap-1 pt-0.5">${tags.length ? tags.join("") : `<span class="text-[11px] font-black text-emerald-300">${r.cleanDone ? "✅ تمام (مخفية 5 أيام)" : "جاهزة للفحص"}</span>`}</div>
          ${timeLines.length ? `<div class="bg-[#0f172a] border border-white/10 rounded-xl px-2 py-1 space-y-0.5 text-center">${timeLines.join("")}</div>` : ""}
          ${rHist.length ? `<button onclick="clearRoomHistory()" class="text-[10px] font-black px-2 py-0.5 rounded-lg bg-rose-950/50 border border-rose-500/35 text-rose-200">🔁 السجل: ${rHist.join(" • ")} — مسح ✕</button>` : ""}
        </div>`;

      // شرائح التفاصيل: تفاصيل كل عطل مفتوح تُحفظ جوا العطل نفسه، وشرائح النظافة تُحفظ في وصف الغرفة
      currentChips = [];
      fks.forEach(k => (DETAIL_CHIPS[k] || []).forEach(l => currentChips.push({ l, k })));
      if (!fks.length || r.cleaning) DETAIL_CHIPS.clean.forEach(l => currentChips.push({ l, k: "clean" }));

      const cleanParts = (r.note || "").split(/[،,]\s*/);
      $("chips").innerHTML = currentChips.map((ch, i) => {
        const active = ch.k === "clean"
          ? cleanParts.includes(ch.l)
          : ((r.faults[ch.k]?.detail || "").split(/[،,]\s*/).includes(ch.l));
        const cls = ch.k === "clean"
          ? (active ? "bg-teal-500 text-slate-950 border-teal-300" : "bg-[#070b14] text-teal-200 border-teal-500/30")
          : (active ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] text-sky-200 border-sky-500/30");
        return `<button onclick="toggleChip(${i})" class="shrink-0 px-2.5 py-1 rounded-lg text-[11px] font-black border ${cls}">${ch.k === "clean" ? ch.l : `${FM[ch.k].e} ${ch.l}`}</button>`;
      }).join("");

      if (document.activeElement !== $("note")) $("note").value = r.note || "";

      const shielded = hasOpenFault(r);
      const activeAny = hasAnyActive(r);
      $("controls").innerHTML = `
        <div class="grid grid-cols-3 gap-1.5">
          <button onclick="act('cleaning')" class="py-2.5 rounded-2xl text-xs font-black border ${r.cleaning ? "bg-teal-500 text-slate-950 border-teal-200" : "bg-[#070b14] border-teal-500/45 text-teal-200"}">🧹 نظافة${r.cleanCount ? ` (${r.cleanCount})` : ""}</button>
          <button onclick="act('heater')" class="py-2.5 rounded-2xl text-xs font-black border ${r.heater ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#070b14] border-amber-500/45 text-amber-200"}">🍳 سخان${r.heaterCount ? ` (${r.heaterCount})` : ""}</button>
          <button onclick="act('warn')" class="py-2.5 rounded-2xl text-xs font-black border ${shielded ? "bg-slate-900 border-sky-500/40 text-sky-300/80" : (r.warnings >= 1 ? "bg-rose-500/20 border-rose-400 text-rose-200" : "bg-orange-500/15 border-orange-400 text-orange-200")}">${shielded ? "🛡️ محمية" : (r.warnings >= 1 ? `🚨 تكرار ×${r.warnings + 1}` : "⚠️ إنذار")}</button>
        </div>

        <div class="grid grid-cols-5 gap-1">
          ${FAULT_KEYS.map(k => {
            const on = Boolean(r.faults[k]);
            const fc = +r.faultCounts?.[k] || 0;
            return `<button onclick="act('f:${k}')" class="py-2 rounded-xl text-[10px] font-black border ${on ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">${FM[k].e} ${FM[k].l}${fc >= 2 ? ` ×${fc}` : ""}</button>`;
          }).join("")}
        </div>

        <div class="grid grid-cols-12 gap-1.5">
          <button onclick="act('locked')" class="${activeAny ? "col-span-3" : "col-span-4"} py-3.5 rounded-2xl bg-slate-800 border border-slate-500 text-white text-xs font-black">🔒 مقفلة</button>
          ${activeAny
            ? `<button onclick="act('next')" class="col-span-6 py-3.5 rounded-2xl bg-sky-500 text-slate-950 text-sm font-black">💾 التالي ➔</button>
               <button onclick="act('done')" class="col-span-3 py-3.5 rounded-2xl bg-emerald-500/20 border border-emerald-400 text-emerald-200 text-xs font-black">✅ إغلاق</button>`
            : `<button onclick="act('done')" class="col-span-8 py-3.5 rounded-2xl bg-emerald-500 text-slate-950 text-sm font-black shadow-lg">🌟 تمام ➔</button>`}
        </div>`;
    }

    function renderArea() {
      const fl = FLOORS.find(x => x.code === app.floor);
      currentAreaPresets = [`ممر ${fl.short}`, `درج ${fl.short}`, "دورات مياه المسجد", "المدخل", "سبت المُسلّم"];
      const chips = AREA_CHIPS[app.areaType] || [];
      $("area").innerHTML = `
        <div class="flex items-center justify-between gap-2">
          <span class="text-xs font-black text-teal-300">🏢 مرافق عامة (${app.areaNotes.length})</span>
          <div class="flex gap-1">
            <button onclick="setAreaType('clean')" class="px-2 py-0.5 rounded-lg text-[10px] font-black border ${app.areaType === "clean" ? "bg-teal-500 text-slate-950 border-teal-300" : "bg-[#070b14] text-slate-400 border-white/10"}">🧹 نظافة</button>
            <button onclick="setAreaType('maint')" class="px-2 py-0.5 rounded-lg text-[10px] font-black border ${app.areaType === "maint" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-[#070b14] text-slate-400 border-white/10"}">💧 صيانة/مياه</button>
          </div>
        </div>
        <div class="flex gap-1 overflow-x-auto ns">
          ${currentAreaPresets.map((p, i) => {
            const k = `${app.areaType === "maint" ? "صيانة " : ""}${p}`;
            const ac = app.areaCounts[k] || 0;
            return `<button onclick="pickArea(${i})" class="shrink-0 px-2.5 py-1 rounded-lg text-[10px] font-black border ${app.area === p ? "bg-emerald-500 text-slate-950 border-emerald-200" : "bg-[#070b14] text-slate-300 border-white/10"}">${p}${ac >= 2 ? ` ×${ac}` : ""}</button>`;
          }).join("")}
        </div>
        <div class="flex gap-1 overflow-x-auto ns">
          ${chips.map(ch => `<button onclick="appendAreaChip('${ch}')" class="shrink-0 px-2 py-0.5 rounded-lg text-[10px] font-bold bg-[#070b14] border border-white/10 text-slate-300">+ ${ch}</button>`).join("")}
        </div>
        <div class="flex gap-1">
          <input id="area-in" type="text" maxlength="90" onkeydown="if(event.key==='Enter')addArea()"
                 placeholder="${app.area ? `وصف لـ (${app.area})...` : (app.areaType === "maint" ? "صيانة المسجد/الممر (صوبر، سيفون...)" : "نظافة عامة (ممر / درج / مسجد)...")}"
                 class="flex-1 bg-[#070b14] border border-white/15 outline-none rounded-xl px-3 py-2 text-xs font-bold text-white placeholder-slate-500" />
          <button onclick="addArea()" class="px-3.5 rounded-xl bg-teal-500 text-slate-950 text-xs font-black">➕</button>
        </div>
        ${app.areaNotes.length ? `<div class="space-y-1">${app.areaNotes.map(a => {
          const ac = app.areaCounts[a.key] || 0;
          const isM = a.kind === "maint";
          const stTxt = a.sentOpTs ? `أُرسل ${fmtShortDT(a.sentOpTs)} ✓` : "لم يُرسل";
          return `<div class="bg-[#070b14] border ${isM ? "border-sky-500/35" : "border-teal-500/30"} rounded-lg px-2.5 py-1 flex justify-between items-center gap-2 text-[11px]">
            <div class="min-w-0">
              <div>${isM ? "💧" : "🧹"} <b class="${isM ? "text-sky-300" : "text-teal-300"}">${esc(a.place)}${ac >= 2 ? ` <span class="text-rose-300">×${ac}</span>` : ""}:</b> ${esc(a.note)}</div>
              <div class="text-[9.5px] text-slate-400">رُصد: ${fmtShortDT(a.ts)} • <span class="${a.sentOpTs ? "text-emerald-300" : "text-amber-300"}">${stTxt}</span></div>
            </div>
            <button onclick="delArea('${esc(a.id)}')" class="text-slate-400 font-black px-1 shrink-0">✕</button>
          </div>`;
        }).join("")}</div>` : ""}`;
    }

    function renderRep() {
      $("rb-bm").className = app.rep === "basem" ? "py-2 rounded-xl bg-emerald-500 text-slate-950 text-xs font-black" : "py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black";
      $("rb-op").className = app.rep === "operator" ? "py-2 rounded-xl bg-purple-600 text-white text-xs font-black" : "py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black";
      const s = stats(), b = $("rep-badge");
      const repTot = s.reps.length + s.repAreas.length;
      if (s.openTickets || s.cleanTot || repTot) {
        b.className = `text-[10px] font-black rounded-xl px-2.5 py-1 text-center border ${s.unsentTickets ? "text-amber-200 bg-amber-950/40 border-amber-500/40" : "text-emerald-200 bg-emerald-950/35 border-emerald-500/40"}`;
        b.textContent = `صيانة: ${s.openTickets} (أُرسل للمشغّل: ${s.sentOpTickets} • لم يُرسل: ${s.unsentTickets}) • نظافة: ${s.cleanTot} • متكرر: ${repTot}`;
      } else {
        b.className = "hidden";
      }
      const txt = reportText(app.rep);
      $("rep-txt").textContent = txt;
      $("wa-btn").href = waUrlFor(app.rep, txt);
    }

    function renderArch() {
      $("arch-box").innerHTML = `
        <summary class="flex justify-between text-xs font-black text-sky-300">
          <span>🗂️ البلاغات والتقارير المحفوظة (${app.arch.length})</span><span>▾</span>
        </summary>
        <div class="pt-2 space-y-1.5">
          ${app.arch.length ? app.arch.map(r => {
            const open = openArch === r.id;
            return `<div class="bg-[#070b14] border border-white/10 rounded-xl p-2 space-y-1">
              <div class="flex justify-between items-center gap-1 text-[11px]">
                <div class="min-w-0">
                  <div class="font-black">${r.m === "operator" ? "👷 المشغّل" : "🏛️ أ. باسم"} • ${esc(r.d)} ${esc(r.t)}</div>
                  <div class="text-[10px] text-slate-400 truncate">${esc(r.sum)}</div>
                </div>
                <div class="flex gap-1 shrink-0">
                  <button onclick="toggleArch('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-sky-200 text-[10px] font-black">${open ? "إخفاء" : "عرض"}</button>
                  <button onclick="copyArch('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-emerald-200 text-[10px] font-black">نسخ</button>
                  <button onclick="delArch('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-rose-300 text-[10px] font-black">✕</button>
                </div>
              </div>
              ${open ? `<pre class="bg-[#050811] border border-white/10 rounded-lg p-2 text-[11px] whitespace-pre-wrap font-sans max-h-48 overflow-y-auto">${esc(r.text)}</pre><a href="${waUrlFor(r.m, r.text)}" target="_blank" class="block w-full py-1.5 rounded-lg bg-[#25D366] text-slate-950 text-xs font-black text-center no-underline">📲 إعادة إرسال</a>` : ""}
            </div>`;
          }).join("") : `<div class="text-[11px] text-slate-500 text-center py-1">تُحفظ تلقائياً عند الإرسال أو «💾 حفظ».</div>`}
        </div>`;
    }

    function renderCfg() {
      if (document.activeElement !== $("ph-bm")) $("ph-bm").value = app.phones.basem || "";
      if (document.activeElement !== $("ph-op")) $("ph-op").value = app.phones.operator || "";
      $("chk-log").checked = Boolean(app.includeLog);
    }

    function render() { renderTop(); renderArea(); renderRep(); renderArch(); renderCfg(); }
    render();
  </script>
</body>
</html>
"""

if hasattr(st, "iframe"):
    st.iframe(HTML_APP, height=980)
else:
    components.html(HTML_APP, height=980, scrolling=True)
