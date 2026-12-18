import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# سكن جامعة 3 — النسخة الصافية 80/20 مع التكرار الكامل في الواتساب (v25.2)
# 102 غرفة: د4(19) • د3(19) • د2(19) • د1(19) • M(19: 201–219) • M2(7: 101–107)
# ==============================================================================

st.set_page_config(
    page_title="سكن جامعة 3 | v25.2",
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
  <title>سكن جامعة 3 | v25.2</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700;800;900&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0; padding: 0;
      font-family: 'Cairo', sans-serif;
      background: #060a14; color: #f8fafc;
      scroll-behavior: smooth; overflow-x: hidden;
    }
    button:active { transform: scale(0.96); }
    .ns::-webkit-scrollbar { display: none; }
    .ns { scrollbar-width: none; }
    .card { background: #0f172a; border: 1px solid rgba(148,163,184,.16); border-radius: 16px; }
    details > summary { list-style: none; cursor: pointer; }
    details > summary::-webkit-details-marker { display: none; }
  </style>
</head>
<body class="max-w-[460px] mx-auto px-2 pt-2 pb-10 space-y-2">

  <!-- 1. الأدوار والنسب -->
  <section id="top" class="card p-2 space-y-1.5">
    <div class="flex items-center justify-between gap-1.5">
      <span class="text-sm font-black">🏢 سكن جامعة 3 <span class="text-[10px] text-sky-300">102</span></span>
      <div class="flex gap-1">
        <button id="btn-undo" onclick="undo()" class="hidden px-2 py-1 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-200 text-[11px] font-black">↩️</button>
        <button onclick="go('rep')" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 border border-emerald-400/50 text-emerald-200 text-[11px] font-black">⬇️ التقرير</button>
      </div>
    </div>
    <div id="floors" class="grid grid-cols-6 gap-1"></div>
    <div id="stats" class="space-y-1"></div>
  </section>

  <!-- 2. الغرفة وأزرار الإبهام -->
  <section class="card p-2 space-y-1.5">
    <div id="filters" class="grid grid-cols-4 gap-1"></div>
    <div id="rooms" class="flex gap-1 overflow-x-auto ns py-0.5"></div>
    <div id="stage"></div>
    <div id="chips" class="flex gap-1 overflow-x-auto ns"></div>
    <div class="flex gap-1">
      <input id="note" type="text" maxlength="90" placeholder="ملاحظة (قوارير، أكل، صوبر...)"
             oninput="onNote(this.value)"
             class="flex-1 bg-[#070b14] border border-white/15 focus:border-teal-400 outline-none rounded-xl px-3 py-2 text-xs font-bold text-white placeholder-slate-500" />
      <button onclick="clearNote()" class="px-2.5 rounded-xl bg-[#070b14] border border-white/15 text-slate-400 text-xs font-black">✕</button>
    </div>
    <div id="controls" class="space-y-1.5"></div>
  </section>

  <!-- 3. نظافة عامة (سطر واحد) -->
  <section id="area" class="card p-2 space-y-1.5"></section>

  <!-- 4. التقرير المباشر -->
  <section id="rep" class="card p-2.5 space-y-1.5 border-emerald-500/35">
    <div class="grid grid-cols-2 gap-1.5">
      <button id="rb-bm" onclick="setRep('basem')" class="py-2 rounded-xl bg-emerald-500 text-slate-950 text-xs font-black">🏛️ أ. باسم السلمي</button>
      <button id="rb-op" onclick="setRep('operator')" class="py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black">👷 المشغّل (أردو)</button>
    </div>
    <div id="rep-badge" class="hidden text-[11px] font-black text-rose-200 bg-rose-950/50 border border-rose-500/40 rounded-xl px-2.5 py-1 text-center"></div>
    <pre id="rep-txt" class="bg-[#060a14] border border-white/10 rounded-xl p-2.5 text-xs text-slate-100 whitespace-pre-wrap font-sans leading-relaxed max-h-[44vh] overflow-y-auto"></pre>
    <a id="wa-btn" href="#" target="_blank" onclick="return sendWa()"
       class="block w-full py-3 rounded-xl bg-[#25D366] text-slate-950 text-sm font-black text-center no-underline">
      📲 إرسال واتساب (يُحفظ تلقائياً)
    </a>
    <div class="grid grid-cols-3 gap-1">
      <button onclick="copyRep()" class="py-2 rounded-xl bg-slate-800 text-white text-xs font-black">📋 نسخ</button>
      <button onclick="saveRep(true)" class="py-2 rounded-xl bg-sky-500/20 border border-sky-400/50 text-sky-200 text-xs font-black">💾 حفظ</button>
      <button onclick="go('top')" class="py-2 rounded-xl bg-[#070b14] border border-white/10 text-slate-300 text-xs font-black">⬆️ فوق</button>
    </div>
  </section>

  <!-- 5. الأرشيف والتصفير (مطوي افتراضياً) -->
  <details id="arch-box" class="card px-2.5 py-2"></details>
  <details class="card px-2.5 py-2">
    <summary class="flex justify-between text-xs font-black text-slate-400">
      <span>⚙️ جولة جديدة / تصفير</span><span>▾</span>
    </summary>
    <div class="pt-2 space-y-1.5">
      <button onclick="newRound()" class="w-full py-2 rounded-xl bg-amber-500/20 border border-amber-400/50 text-amber-200 text-xs font-black">🔄 جولة جديدة (يحفظ سجل التكرار ويقارن بالجولة السابقة)</button>
      <button id="b-cw" onclick="clearWarns()" class="w-full py-2 rounded-xl bg-rose-500/20 border border-rose-400/50 text-rose-200 text-xs font-black">🧹 تصفير الإنذارات وسجل التكرار</button>
      <button id="b-wr" onclick="wipeRound()" class="w-full py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black">🧼 مسح الجولة (يبقى الأرشيف)</button>
    </div>
  </details>

  <div id="toast" class="fixed top-2.5 left-1/2 -translate-x-1/2 z-50 pointer-events-none"></div>

  <script>
    const FLOORS = [
      { code: "6", short: "د4", name: "الدور الرابع", urdu: "چوتھی منزل 4", count: 19 },
      { code: "5", short: "د3", name: "الدور الثالث", urdu: "تیسری منزل 3", count: 19 },
      { code: "4", short: "د2", name: "الدور الثاني", urdu: "دوسری منزل 2", count: 19 },
      { code: "3", short: "د1", name: "الدور الأول",  urdu: "پہلی منزل 1",  count: 19 },
      { code: "2", short: "M",  name: "الدور M",      urdu: "ایم فلور M",     count: 19 },
      { code: "1", short: "M2", name: "الدور M2",     urdu: "ایم ٹو فلور M2", count: 7 }
    ];
    const TOTAL = 102;
    const FM = {
      ac: { l: "تكييف", e: "❄️", u: "اے سی ٹھیک کرنا ہے", p: "AC" },
      pl: { l: "صوبر/سباكة", e: "💧", u: "پانی لیکج / صوبر ٹھیک کرنا ہے", p: "PL" },
      el: { l: "كهرباء", e: "⚡", u: "بجلی / ساکٹ ٹھیک کرنا ہے", p: "EL" },
      ps: { l: "بق/حشرات", e: "🪲", u: "کیڑے مار اسپرے کرنا ہے", p: "PS" }
    };
    const CHIPS = [
      { l: "قوارير ماء", k: "clean" },
      { l: "أكل مكشوف", k: "clean" },
      { l: "نفايات", k: "clean" },
      { l: "مسح/أوساخ", k: "clean" },
      { l: "دورة مياه", k: "clean" },
      { l: "صوبر", k: "fault", f: "pl" },
      { l: "بق", k: "fault", f: "ps" }
    ];
    const KEY = "sakan_u3_v25_2";

    const $ = id => document.getElementById(id);
    const pad = n => String(n).padStart(2, "0");
    const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    const timeStr = () => { const d = new Date(), h = d.getHours(); return `${h % 12 || 12}:${pad(d.getMinutes())} ${h >= 12 ? "م" : "ص"}`; };
    const dateStr = () => { const d = new Date(), n = ["الأحد","الإثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت"]; return `${n[d.getDay()]} ${d.getDate()}/${d.getMonth() + 1}`; };

    function ur(t) {
      const m = [["قوارير|ماء|مويه","پانی کی بوتلیں"],["أكل|اكل","کھلا کھانا"],["نفاي|زبال","کچرا"],
                 ["مسح|أوساخ|وسخ|نظاف","صفائی / پونچھا"],["مسجد|دور[ةه] مياه|حمام","واش روم / مسجد"],
                 ["ممر","راہداری"],["درج","سیڑھیاں"],["مدخل","انٹرنس"],["صوبر|تسريب|تهريب","صوبر / لیکج"],["بق|حشر","اسپرے"]];
      const out = m.filter(([r]) => new RegExp(r).test(t || "")).map(([, u]) => u);
      return out.length ? out.join(" • ") : "صفائی چیک کریں";
    }

    const blank = (code, floor) => ({
      code, floor, cleanDone: false, cleanTs: 0, locked: false,
      cleaning: false, heater: false, basket: false,
      warnings: 0, warningActive: false,
      cleanCount: 0, heaterCount: 0, faultCount: 0,
      fault: null, note: ""
    });

    function fresh() {
      const rooms = {};
      FLOORS.forEach(f => { for (let i = 1; i <= f.count; i++) { const c = String(+f.code * 100 + i); rooms[c] = blank(c, f.code); } });
      return { floor: "6", room: "601", filter: "all", rep: "basem", area: "", areaNotes: [], areaCounts: {}, prevBad: [], log: [], arch: [], rooms };
    }

    function normalize(raw) {
      const base = fresh();
      if (!raw || !raw.rooms) return base;
      FLOORS.forEach(f => {
        for (let i = 1; i <= f.count; i++) {
          const c = String(+f.code * 100 + i), o = raw.rooms[c];
          if (!o) continue;
          if (typeof o.cleanDone === "boolean") {
            const r = { ...blank(c, f.code), ...o, code: c, floor: f.code };
            r.cleanCount = typeof o.cleanCount === "number" ? o.cleanCount : (r.cleaning ? 1 : 0);
            r.heaterCount = typeof o.heaterCount === "number" ? o.heaterCount : (r.heater ? 1 : 0);
            r.faultCount = typeof o.faultCount === "number" ? o.faultCount : (r.fault ? 1 : 0);
            base.rooms[c] = r;
          } else {
            const isCl = Boolean(o.cleanNeed || ((o.note || "").trim() && !o.fault && o.status === "clean"));
            const isHt = o.status === "heater";
            base.rooms[c] = {
              ...blank(c, f.code),
              cleanDone: o.status === "clean" && (o.checkedTs || 0) > 0 && !o.cleanNeed && !o.fault,
              cleanTs: o.checkedTs || 0, locked: o.status === "locked",
              cleaning: isCl, heater: isHt, basket: o.status === "basket",
              warnings: +o.warnings || (o.status === "violation" ? 2 : 0),
              warningActive: o.status === "warning" || o.status === "violation",
              cleanCount: isCl ? 1 : 0, heaterCount: isHt ? 1 : 0, faultCount: o.fault ? 1 : 0,
              fault: o.fault || null, note: typeof o.note === "string" ? o.note : ""
            };
          }
        }
      });
      base.floor = FLOORS.some(f => f.code === raw.floor) ? raw.floor : "6";
      base.room = base.rooms[raw.room] ? raw.room : String(+base.floor * 100 + 1);
      base.filter = ["all", "issues", "repeat", "locked"].includes(raw.filter) ? raw.filter : "all";
      base.rep = (raw.reportMode || raw.rep) === "operator" ? "operator" : "basem";
      base.areaNotes = Array.isArray(raw.areaNotes) ? raw.areaNotes : (Array.isArray(raw.cleaningNotes) ? raw.cleaningNotes : []);
      if (raw.areaCounts && typeof raw.areaCounts === "object") {
        base.areaCounts = { ...raw.areaCounts };
      } else {
        base.areaNotes.forEach(a => { if (a && a.place) base.areaCounts[a.place] = (base.areaCounts[a.place] || 0) + 1; });
      }
      base.prevBad = Array.isArray(raw.prevBad) ? raw.prevBad.filter(c => base.rooms[c]) : [];
      base.log = Array.isArray(raw.editsLog) ? raw.editsLog.slice(0, 60) : (Array.isArray(raw.log) ? raw.log.slice(0, 60) : []);
      base.arch = Array.isArray(raw.savedReports) ? raw.savedReports.slice(0, 30) : (Array.isArray(raw.arch) ? raw.arch.slice(0, 30) : []);
      return base;
    }

    function load() {
      for (const k of [KEY, "sakan_u3_v25_1", "sakan_u3_v25", "sakan_u3_v24", "sakan_u3_v23_1", "sakan_u3_v23"]) {
        try { const r = localStorage.getItem(k); if (r) return normalize(JSON.parse(r)); } catch {}
      }
      return fresh();
    }

    let app = load(), undoSnap = null, openArch = null, armCW = false, armWR = false, noteT = null;
    const save = () => { try { localStorage.setItem(KEY, JSON.stringify(app)); } catch {} };
    const go = id => $(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
    const toast = t => {
      $("toast").innerHTML = `<div class="bg-slate-900/95 border border-emerald-400 text-emerald-200 px-3 py-1.5 rounded-full text-xs font-black shadow-xl whitespace-nowrap">${esc(t)}</div>`;
      setTimeout(() => { $("toast").innerHTML = ""; }, 1500);
    };
    const copy = t => {
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).catch(() => {});
      else { const ta = document.createElement("textarea"); ta.value = t; ta.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch {} ta.remove(); }
    };

    function markUndo() { undoSnap = JSON.stringify(app); $("btn-undo").classList.remove("hidden"); }
    function undo() { if (!undoSnap) return; app = JSON.parse(undoSnap); undoSnap = null; $("btn-undo").classList.add("hidden"); save(); render(); toast("↩️ تراجع"); }
    function log(target, action, mk = "") {
      const ts = timeStr();
      if (mk && app.log.length && app.log[0].mk === mk) { app.log[0].a = action; app.log[0].t = ts; return; }
      app.log.unshift({ t: ts, g: target, a: action, mk });
      if (app.log.length > 60) app.log.length = 60;
    }

    const hasIssue = r => Boolean(r.cleaning || r.heater || r.warningActive || r.fault);
    const hasWarnIssue = r => Boolean(r.cleaning || r.heater || r.warningActive);
    const isHidden = r => Boolean(r.cleanDone && r.cleanTs && (Date.now() - r.cleanTs < 432e6) && !hasIssue(r) && !r.locked);
    const maxRep = r => Math.max(r.warnings || 0, r.cleanCount || 0, r.heaterCount || 0, r.faultCount || 0);
    const isRepeated = r => Boolean(
      r.warnings >= 2 || r.cleanCount >= 2 || r.heaterCount >= 2 || r.faultCount >= 2 ||
      (app.prevBad.includes(r.code) && hasWarnIssue(r))
    );
    const repParts = r => {
      const p = [];
      if (r.warnings >= 2) p.push(`مخالفة ×${r.warnings}`);
      else if (r.warnings === 1) p.push("إنذار ×1");
      if (r.heaterCount >= 1) p.push(`سخان ×${r.heaterCount}`);
      if (r.cleanCount >= 1) p.push(`نظافة ×${r.cleanCount}`);
      if (r.faultCount >= 1) p.push(`عطل ×${r.faultCount}`);
      return p;
    };
    const repSummary = r => {
      const p = [];
      if (r.warnings >= 2) p.push(`مخالفة ×${r.warnings}`);
      if (r.heaterCount >= 2) p.push(`سخان ×${r.heaterCount}`);
      if (r.cleanCount >= 2) p.push(`نظافة ×${r.cleanCount}`);
      if (r.faultCount >= 2) p.push(`عطل ×${r.faultCount}`);
      if (app.prevBad.includes(r.code) && hasWarnIssue(r)) p.push("مستمر من الجولة السابقة");
      return p.join("، ");
    };
    const bTag = r => {
      const p = [];
      if (r.cleanCount >= 2) p.push(`نظافة ×${r.cleanCount}`);
      if (r.heaterCount >= 2) p.push(`سخان ×${r.heaterCount}`);
      if (r.warnings >= 2) p.push(`مخالفة ×${r.warnings}`);
      if (r.faultCount >= 2) p.push(`عطل ×${r.faultCount}`);
      return p.length ? ` [${p.join("، ")}]` : "";
    };
    const opRepTag = r => {
      const p = [];
      if (r.cleanCount >= 2) p.push(`نظافة ×${r.cleanCount}`);
      if (r.heaterCount >= 2) p.push(`سخان ×${r.heaterCount}`);
      if (r.warnings >= 2) p.push(`مخالفة ×${r.warnings}`);
      if (r.faultCount >= 2) p.push(`عطل ×${r.faultCount}`);
      if (app.prevBad.includes(r.code) && hasWarnIssue(r)) p.push("مستمر / پچھلے راؤنڈ سے جاری");
      return p.length ? ` [بار بار: ${p.join("، ")}]` : "";
    };

    const fRooms = fc => { const f = FLOORS.find(x => x.code === fc); return Array.from({ length: f.count }, (_, i) => app.rooms[String(+fc * 100 + i + 1)]); };
    const visRooms = fc => {
      const list = fRooms(fc);
      if (app.filter === "issues") return list.filter(hasIssue);
      if (app.filter === "repeat") return list.filter(isRepeated);
      if (app.filter === "locked") return list.filter(r => r.locked);
      return list.filter(r => !isHidden(r));
    };

    function stats() {
      const all = Object.values(app.rooms);
      let ok = 0, bad = 0, flt = 0, lk = 0, un = 0, late = 0, ded = 0;
      const cl = [], ht = [], bt = [], w1 = [], w2 = [], flts = [], lks = [], both = [], reps = [];
      all.forEach(r => {
        if (r.fault) { flt++; flts.push(r); const h = (Date.now() - r.fault.createdTs) / 36e5; if (h > 48) { late++; ded += Math.ceil((h - 48) / 24) * 100; } }
        else if (hasWarnIssue(r)) bad++;
        else if (r.locked) lk++;
        else if (r.cleanDone || r.basket) ok++;
        else un++;
        if (r.cleaning && r.heater) both.push(r);
        if (r.cleaning) cl.push(r);
        if (r.heater) ht.push(r);
        if (r.basket && !r.heater) bt.push(r);
        if (r.warningActive) (r.warnings >= 2 ? w2 : w1).push(r);
        if (r.locked) lks.push(r);
        if (isRepeated(r)) reps.push(r);
      });
      ded = Math.min(3000, ded);
      const dec = ok + bad, okP = dec ? Math.round(ok / dec * 100) : 0, badP = dec ? 100 - okP : 0;
      const hm = {};
      flts.forEach(r => { const k = `${r.floor}|${r.fault.type}`; (hm[k] = hm[k] || []).push(r.code); });
      const hot = Object.entries(hm).filter(([, c]) => c.length >= 2).map(([k, c]) => {
        const [fc, ft] = k.split("|"); return { fn: FLOORS.find(x => x.code === fc).name, l: FM[ft].l, c };
      });
      const srt = a => a.sort((x, y) => +x.code - +y.code);
      [cl, ht, bt, w1, w2, flts, lks, both].forEach(srt);
      reps.sort((x, y) => maxRep(y) - maxRep(x) || +x.code - +y.code);

      const repAreas = Object.entries(app.areaCounts || {})
        .filter(([, cnt]) => cnt >= 2)
        .sort((a, b) => b[1] - a[1]);

      const improved = [], persisted = [];
      app.prevBad.forEach(c => {
        const r = app.rooms[c]; if (!r) return;
        if (hasWarnIssue(r)) persisted.push(c);
        else if (r.cleanDone || r.basket) improved.push(c);
      });

      return { ok, bad, flt, lk, un, dec, okP, badP, late, ded, cl, ht, bt, w1, w2, flts, lks, both, reps, repAreas, hot, improved, persisted, cleanTot: cl.length + app.areaNotes.length };
    }

    function pickFloor(fc) { app.floor = fc; app.room = (visRooms(fc)[0] || fRooms(fc)[0]).code; save(); render(); }
    function setFilter(f) { app.filter = f; const v = visRooms(app.floor); if (v.length && !v.some(r => r.code === app.room)) app.room = v[0].code; save(); renderTop(); }
    function pickRoom(c) { app.room = c; save(); renderTop(); }

    function moveNext(from) {
      const list = visRooms(app.floor).filter(r => r.code !== from);
      if (!list.length) {
        const ord = ["6", "5", "4", "3", "2", "1"], i0 = ord.indexOf(app.floor);
        for (let s = 1; s < 6; s++) {
          const fc = ord[(i0 + s) % 6], nxt = visRooms(fc);
          if (nxt.length) { app.floor = fc; app.room = nxt[0].code; toast(`⬅️ ${FLOORS.find(x => x.code === fc).name}`); return; }
        }
        toast("🎉 اكتمل الفحص");
        return;
      }
      const ahead = list.filter(r => +r.code > +from);
      app.room = (ahead[0] || list[0]).code;
    }

    function act(k) {
      const r = app.rooms[app.room]; if (!r) return;
      if (k === "next") { moveNext(r.code); save(); render(); return; }
      markUndo();
      const c = r.code;
      if (k === "cleaning") {
        r.cleaning = !r.cleaning;
        if (r.cleaning) {
          r.cleanCount = (r.cleanCount || 0) + 1;
          r.cleanDone = false; r.locked = false;
          log(`غرفة ${c}`, r.cleanCount >= 2 ? `نظافة (تكرار ×${r.cleanCount})` : "نظافة");
          toast(r.cleanCount >= 2 ? `🧹 نظافة ${c} (×${r.cleanCount})` : `🧹 نظافة ${c}`);
        } else {
          log(`غرفة ${c}`, "إغلاق ملاحظة نظافة");
        }
      } else if (k === "heater") {
        if (!r.heater) {
          r.heater = true; r.basket = false; r.cleanDone = false; r.locked = false;
          r.heaterCount = (r.heaterCount || 0) + 1;
          log(`غرفة ${c}`, r.heaterCount >= 2 ? `سخان (تكرار ×${r.heaterCount})` : "سخان");
          toast(r.heaterCount >= 2 ? `🍳 سخان ${c} (×${r.heaterCount})` : `🍳 سخان ${c}`);
        } else {
          r.heater = false; r.basket = true;
          log(`غرفة ${c}`, "تسليم سخان بالسبت");
          toast(`📥 بالسبت ${c}`);
        }
      } else if (k === "warn") {
        if (r.fault) { toast("🛡️ درع: يوجد عطل مفتوح"); return; }
        r.cleanDone = false; r.locked = false; r.warningActive = true;
        r.warnings = r.warnings >= 1 ? r.warnings + 1 : 1;
        log(`غرفة ${c}`, r.warnings >= 2 ? `مخالفة تكرار ×${r.warnings}` : "إنذار أول");
        toast(r.warnings >= 2 ? `🚨 تكرار ${c} (×${r.warnings})` : `⚠️ إنذار أول ${c}`);
      } else if (k.startsWith("f:")) {
        const ft = k.slice(2);
        if (r.fault?.type === ft) {
          r.fault = null; log(`غرفة ${c}`, `إغلاق ${FM[ft].l}`);
        } else {
          r.fault = { type: ft, createdTs: Date.now() }; r.cleanDone = false; r.locked = false;
          r.faultCount = (r.faultCount || 0) + 1;
          log(`غرفة ${c}`, r.faultCount >= 2 ? `${FM[ft].l} (تكرار ×${r.faultCount})` : FM[ft].l);
          toast(r.faultCount >= 2 ? `${FM[ft].e} ${FM[ft].l} ${c} (×${r.faultCount})` : `${FM[ft].e} ${FM[ft].l} ${c}`);
        }
      } else if (k === "locked") {
        r.locked = true; r.cleanDone = false; log(`غرفة ${c}`, "مقفلة"); toast(`🔒 ${c}`); moveNext(c);
      } else if (k === "done") {
        r.cleanDone = true; r.cleanTs = Date.now(); r.locked = false; r.cleaning = false; r.heater = false; r.warningActive = false; r.fault = null; r.note = "";
        log(`غرفة ${c}`, "تمام"); toast(maxRep(r) >= 2 ? `🌟 تمام ${c} (السجل محفوظ)` : `🌟 تمام ${c}`); moveNext(c);
      }
      save(); render();
    }

    function toggleChip(i) {
      const ch = CHIPS[i], r = app.rooms[app.room]; if (!ch || !r) return;
      markUndo();
      let parts = (r.note || "").split(/[،,]\s*/).filter(Boolean);
      const has = parts.includes(ch.l);
      if (has) parts = parts.filter(x => x !== ch.l); else parts.push(ch.l);
      r.note = parts.join("، ").slice(0, 90);
      if (ch.k === "fault") {
        if (!has) {
          if (!r.fault || r.fault.type !== ch.f) r.faultCount = (r.faultCount || 0) + 1;
          r.fault = { type: ch.f, createdTs: Date.now() }; r.cleanDone = false; r.locked = false;
          log(`غرفة ${r.code}`, FM[ch.f].l);
        } else if (r.fault?.type === ch.f) {
          r.fault = null; log(`غرفة ${r.code}`, `إغلاق ${FM[ch.f].l}`);
        }
      } else {
        if (!has) {
          if (!r.cleaning) r.cleanCount = (r.cleanCount || 0) + 1;
          r.cleaning = true; r.cleanDone = false; r.locked = false;
          log(`غرفة ${r.code}`, r.cleanCount >= 2 ? `نظافة: ${ch.l} (×${r.cleanCount})` : `نظافة: ${ch.l}`);
        } else if (!parts.some(p => !CHIPS.some(x => x.k === "fault" && x.l === p))) {
          r.cleaning = false;
        }
      }
      save(); render();
    }

    function onNote(v) {
      const r = app.rooms[app.room]; if (!r) return;
      r.note = v;
      if (v.trim() && !r.fault && !r.heater && !r.cleaning) {
        r.cleaning = true;
        r.cleanCount = (r.cleanCount || 0) + 1;
        r.cleanDone = false;
      }
      clearTimeout(noteT);
      noteT = setTimeout(() => { if (v.trim()) log(`غرفة ${r.code}`, `ملاحظة: ${v.trim()}`, `n:${r.code}`); save(); renderRep(); renderStats(); }, 250);
      save();
    }
    function flushPendingNoteLog() {
      if (!noteT) return;
      clearTimeout(noteT);
      noteT = null;
      const r = app.rooms[app.room];
      if (r && (r.note || "").trim()) log(`غرفة ${r.code}`, `ملاحظة: ${r.note.trim()}`, `n:${r.code}`);
      save();
    }
    function clearNote() { const r = app.rooms[app.room]; markUndo(); r.note = ""; r.cleaning = false; $("note").value = ""; log(`غرفة ${r.code}`, "مسح ملاحظة"); save(); render(); }

    function clearRoomHistory() {
      const r = app.rooms[app.room]; if (!r) return;
      markUndo();
      r.warnings = 0; r.warningActive = false;
      r.cleanCount = r.cleaning ? 1 : 0;
      r.heaterCount = r.heater ? 1 : 0;
      r.faultCount = r.fault ? 1 : 0;
      app.prevBad = app.prevBad.filter(c => c !== r.code);
      log(`غرفة ${r.code}`, "تصفير سجل التكرار للغرفة");
      save(); render(); toast(`🧹 صُفّر تكرار ${r.code}`);
    }

    function pickArea(p) { app.area = app.area === p ? "" : p; save(); renderArea(); }
    function addArea() {
      const inp = $("area-in"), v = (inp?.value || "").trim(), fl = FLOORS.find(x => x.code === app.floor);
      const place = app.area || `ممر ${fl.short}`;
      if (!v && !app.area) { toast("اختر موقعاً أو اكتب ملاحظة"); return; }
      markUndo();
      const nt = v || "تحتاج تنظيف";
      app.areaCounts[place] = (app.areaCounts[place] || 0) + 1;
      const cnt = app.areaCounts[place];
      app.areaNotes.unshift({ id: "a" + Date.now(), place, note: nt, t: timeStr() });
      log(place, cnt >= 2 ? `نظافة (تكرار ×${cnt}): ${nt}` : `نظافة: ${nt}`);
      app.area = ""; save(); render(); toast(cnt >= 2 ? `🧹 ${place} (×${cnt})` : `🧹 ${place}`);
    }
    function delArea(id) { markUndo(); app.areaNotes = app.areaNotes.filter(x => x.id !== id); save(); render(); }

    function reportText(mode) {
      const s = stats(), n = r => (r.note || "").trim() ? ` — ${r.note.trim()}` : "";
      const xTag = cnt => cnt >= 2 ? ` ×${cnt}` : "";

      if (mode === "operator") {
        const L = ["السلام عليكم 🌹", `🏢 *سكن جامعة 3* (${dateStr()})`, "────────────────"];
        if (!s.cl.length && !s.ht.length && !s.w1.length && !s.w2.length && !s.flts.length && !app.areaNotes.length) {
          L.push("✅ لا توجد مهام أو متكررات مفتوحة حالياً.");
          return L.join("\n");
        }
        const opPriority = [
          ...s.reps.filter(hasIssue).map(r => `${r.code} (${repSummary(r)})`),
          ...s.repAreas.filter(([pl]) => app.areaNotes.some(a => a.place === pl)).map(([pl, cnt]) => `${pl} (×${cnt})`)
        ];
        if (opPriority.length) {
          L.push(`🔁 *أولوية قصوى — متكرر (بار بار):* ${opPriority.join(" | ")}`);
          L.push("");
        }
        if (s.cl.length || app.areaNotes.length) {
          L.push("🧹 *نظافة (صفائی):*");
          s.cl.forEach(r => {
            L.push(`• *${r.code}* (${FLOORS.find(f => f.code === r.floor).urdu})${r.heater ? " [مع سخان + ہیٹر]" : ""}${opRepTag(r)}: ${(r.note || "تحتاج تنظيف")} (${ur(r.note)}) — ✅ | ❌`);
          });
          app.areaNotes.forEach(a => {
            const ac = app.areaCounts[a.place] || 0;
            const repA = ac >= 2 ? ` [بار بار ×${ac}]` : "";
            L.push(`• *${a.place}*${repA}: ${a.note} (${ur(a.place + " " + a.note)}) — ✅ | ❌`);
          });
        }
        const htOnly = s.ht.filter(r => !r.cleaning);
        if (htOnly.length) {
          L.push("🍳 *سخان (ہیٹر):*");
          htOnly.forEach(r => {
            L.push(`• *${r.code}* (${FLOORS.find(f => f.code === r.floor).urdu})${opRepTag(r)}${n(r)} — تسليم بالسبت — ✅ | ❌`);
          });
        }
        const wOnly = [...s.w2, ...s.w1].filter(r => !r.cleaning && !r.heater);
        if (wOnly.length) {
          L.push("⚠️ *إنذارات ومخالفات (وارننگ / خلاف ورزی):*");
          wOnly.forEach(r => {
            const kind = r.warnings >= 2 ? `مخالفة تكرار ×${r.warnings} (بار بار خلاف ورزی)` : "إنذار أول (پہلی وارننگ)";
            L.push(`• *${r.code}* (${FLOORS.find(f => f.code === r.floor).urdu}): ${kind}${n(r)} — ✅ | ❌`);
          });
        }
        if (s.flts.length) {
          L.push("🛠️ *صيانة (مرمت):*");
          s.flts.forEach(r => {
            const f = FM[r.fault.type];
            L.push(`• ${f.e} *${r.code}* [${f.p}-${r.code}] ${f.l} (${f.u})${opRepTag(r)}${n(r)} — ✅ | ❌`);
          });
        }
        s.hot.forEach(h => L.push(`🔮 *تكرار عطل (بار بار خرابی):* ${h.l} في ${h.fn} (×${h.c.length}): ${h.c.join("، ")}`));
        return L.join("\n");
      }

      const L = [
        "سعادة *أ. باسم السلمي* المحترم 🌹",
        `📊 *تقرير سكن جامعة 3 — ${dateStr()} (${timeStr()})*`,
        "────────────────",
        `• ✅ ممتثل: *${s.dec ? s.okP + "%" : "—"}* (${s.ok}) | ⚠️ ملاحظات: *${s.dec ? s.badP + "%" : "—"}* (${s.bad}) | 🛠️ عطل: *${s.flt}* | 🔒 مقفلة: *${s.lk}* | ⏳ باقي: *${s.un}* (من ${TOTAL})`
      ];
      if (s.reps.length || s.repAreas.length) {
        const repLines = [
          ...s.reps.map(r => {
            const stLbl = hasIssue(r) ? "مفتوح ⚠️" : ((r.cleanDone || r.basket) ? "أُغلق ✅" : "مسجّل");
            return `${r.code} (${repSummary(r)} — ${stLbl})`;
          }),
          ...s.repAreas.map(([pl, cnt]) => `${pl} (نظافة عامة ×${cnt})`)
        ];
        L.push(`• 🔁 *المتكررون (${s.reps.length + s.repAreas.length}):* ${repLines.join(" | ")}`);
      }
      if (s.both.length) L.push(`• 🧹+🍳 *معاً (${s.both.length}):* ${s.both.map(r => `${r.code}${bTag(r)}${(r.note || "").trim() ? ` (${r.note.trim()})` : ""}`).join("، ")}`);
      L.push(`• 🧹 *نظافة (${s.cleanTot}):* ${s.cleanTot ? [...s.cl.map(r => `${r.code}${xTag(r.cleanCount)}${r.note ? ` (${r.note})` : ""}`), ...app.areaNotes.map(a => `${a.place}${xTag(app.areaCounts[a.place] || 0)}: ${a.note}`)].join(" | ") : "لا يوجد"}`);
      L.push(`• 🍳 *سخان (${s.ht.length}):* ${s.ht.length ? s.ht.map(r => `${r.code}${xTag(r.heaterCount)}${r.note ? ` (${r.note})` : ""}`).join("، ") : "لا يوجد"}${s.bt.length ? ` | 📥 سُلّم: ${s.bt.map(r => r.code).join("، ")}` : ""}`);
      if (s.w1.length || s.w2.length) {
        const w = [];
        if (s.w1.length) w.push(`إنذار: ${s.w1.map(r => r.code).join("، ")}`);
        if (s.w2.length) w.push(`مخالفة تكرار: ${s.w2.map(r => `${r.code}×${r.warnings}`).join("، ")}`);
        L.push(`• ⚠️ *الإنذارات:* ${w.join(" | ")}`);
      }
      L.push(`• 🛠️ *صيانة (${s.flts.length}):* ${s.flts.length ? s.flts.map(r => `${r.code}[${FM[r.fault.type].p}]${xTag(r.faultCount)} ${FM[r.fault.type].l}${r.note ? `(${r.note})` : ""}`).join(" | ") : "لا يوجد"}${s.late ? ` | تأخير +48س: *${s.late}* (حسم *${s.ded} ر*)` : ""}`);
      if (app.prevBad.length && (s.improved.length || s.persisted.length)) {
        L.push(`• 📌 *عن الجولة السابقة:* تحسّن ✅ *${s.improved.length ? s.improved.join("، ") : "—"}* | مستمر 🚨 *${s.persisted.length ? s.persisted.join("، ") : "لا يوجد"}*`);
      }
      if (s.lks.length) L.push(`• 🔒 *مقفلة (${s.lks.length}):* ${s.lks.map(r => r.code).join("، ")}`);
      s.hot.forEach(h => L.push(`• 🔮 *بؤرة تكرار:* ${h.l} في ${h.fn} (×${h.c.length}): ${h.c.join("، ")}`));
      if (app.log.length) {
        L.push("────────────────", `📝 *سجل التعديلات (${app.log.length}):*`);
        app.log.slice(0, 15).forEach(e => L.push(`- [${e.t}] ${e.g}: ${e.a}`));
        if (app.log.length > 15) L.push(`- ... و${app.log.length - 15} تعديل آخر محفوظ`);
      }
      L.push("────────────────", "فارس العصيمي");
      return L.join("\n");
    }

    function setRep(m) { app.rep = m; save(); renderRep(); }
    function copyRep() { flushPendingNoteLog(); renderRep(); copy(reportText(app.rep)); toast("📋 تم النسخ بالتكرار"); }
    function sendWa() {
      flushPendingNoteLog();
      const txt = reportText(app.rep);
      $("rep-txt").textContent = txt;
      $("wa-btn").href = `https://wa.me/?text=${encodeURIComponent(txt)}`;
      saveRep(false);
      return true;
    }
    function saveRep(notify) {
      const text = reportText(app.rep), s = stats();
      if (!notify && app.arch.length && app.arch[0].text === text) return;
      app.arch.unshift({ id: "r" + Date.now(), d: dateStr(), t: timeStr(), m: app.rep, sum: `ممتثل ${s.dec ? s.okP + "%" : "—"} • متكرر ${s.reps.length + s.repAreas.length} • نظافة ${s.cleanTot} • سخان ${s.ht.length}`, text });
      if (app.arch.length > 30) app.arch.length = 30;
      save(); renderArch();
      if (notify) toast("💾 حُفظ التقرير");
    }
    function toggleArch(id) { openArch = openArch === id ? null : id; renderArch(); }
    function copyArch(id) { const x = app.arch.find(r => r.id === id); if (x) { copy(x.text); toast("📋 نُسخ"); } }
    function delArch(id) { app.arch = app.arch.filter(r => r.id !== id); if (openArch === id) openArch = null; save(); renderArch(); }

    function newRound() {
      markUndo();
      const badNow = Object.values(app.rooms).filter(hasWarnIssue).map(r => r.code);
      if (badNow.length) app.prevBad = badNow;
      Object.values(app.rooms).forEach(r => { r.cleanDone = false; r.cleanTs = 0; r.locked = false; });
      log("النظام", `جولة جديدة (مرجعية غير الممتثلين: ${app.prevBad.length})`);
      save(); render(); go("top"); toast("🔄 جولة جديدة (التكرار محفوظ)");
    }
    function clearWarns() {
      const b = $("b-cw");
      if (!armCW) { armCW = true; b.textContent = "⚠️ اضغط مرة ثانية للتأكيد"; setTimeout(() => { armCW = false; b.textContent = "🧹 تصفير الإنذارات وسجل التكرار"; }, 3500); return; }
      armCW = false; b.textContent = "🧹 تصفير الإنذارات وسجل التكرار"; markUndo();
      Object.values(app.rooms).forEach(r => {
        r.warnings = 0; r.warningActive = false;
        r.cleanCount = r.cleaning ? 1 : 0;
        r.heaterCount = r.heater ? 1 : 0;
        r.faultCount = r.fault ? 1 : 0;
      });
      app.areaCounts = {};
      app.areaNotes.forEach(a => { app.areaCounts[a.place] = (app.areaCounts[a.place] || 0) + 1; });
      app.prevBad = [];
      log("النظام", "تصفير الإنذارات وسجل التكرار"); save(); render(); toast("🧹 صُفّرت");
    }
    function wipeRound() {
      const b = $("b-wr");
      if (!armWR) { armWR = true; b.textContent = "⚠️ اضغط مرة ثانية للمسح"; setTimeout(() => { armWR = false; b.textContent = "🧼 مسح الجولة (يبقى الأرشيف)"; }, 3500); return; }
      armWR = false; b.textContent = "🧼 مسح الجولة (يبقى الأرشيف)"; saveRep(false); const keep = app.arch.slice(), fl = app.floor; app = fresh(); app.arch = keep; app.floor = fl; app.room = String(+fl * 100 + 1); save(); render(); toast("🧼 مُسحت الجولة");
    }

    function renderStats() {
      const s = stats();
      $("stats").innerHTML = `
        <div class="flex justify-between text-[11px] font-black">
          <span class="text-emerald-300">✅ ${s.dec ? s.okP + "%" : "—"} (${s.ok})</span>
          <span class="text-teal-300">🧹 ${s.cleanTot}</span>
          <span class="text-amber-300">🍳 ${s.ht.length}</span>
          <span class="text-rose-300">🔁 ${s.reps.length + s.repAreas.length}</span>
          <span class="text-sky-300">🛠️ ${s.flt}</span>
          <span class="text-slate-400">⏳ ${s.un}</span>
        </div>
        <div class="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden flex">
          <div class="bg-emerald-400" style="width:${s.ok / TOTAL * 100}%"></div>
          <div class="bg-rose-500" style="width:${s.bad / TOTAL * 100}%"></div>
          <div class="bg-sky-400" style="width:${s.flt / TOTAL * 100}%"></div>
          <div class="bg-slate-400" style="width:${s.lk / TOTAL * 100}%"></div>
        </div>`;
    }

    function renderTop() {
      $("floors").innerHTML = FLOORS.map(f => {
        const rem = fRooms(f.code).filter(r => !isHidden(r)).length;
        return `<button onclick="pickFloor('${f.code}')" class="py-1.5 rounded-xl text-xs font-black border ${app.floor === f.code ? "bg-emerald-500 text-slate-950 border-emerald-300" : "bg-[#070b14] text-slate-300 border-white/10"}"><div>${f.short}</div><div class="text-[9px] opacity-80">${rem}/${f.count}</div></button>`;
      }).join("");
      renderStats();

      const fr = fRooms(app.floor), cA = fr.filter(r => !isHidden(r)).length, cI = fr.filter(hasIssue).length, cR = fr.filter(isRepeated).length, cL = fr.filter(r => r.locked).length;
      $("filters").innerHTML = [
        ["all", `الكل (${cA})`, "bg-sky-500 text-slate-950 border-sky-300"],
        ["issues", `ملاحظات (${cI})`, "bg-amber-400 text-slate-950 border-amber-200"],
        ["repeat", `متكرر (${cR})`, "bg-rose-500 text-white border-rose-300"],
        ["locked", `مقفلة (${cL})`, "bg-slate-500 text-white border-slate-300"]
      ].map(([id, lb, on]) => `<button onclick="setFilter('${id}')" class="py-1.5 rounded-xl text-[10px] font-black border ${app.filter === id ? on : "bg-[#070b14] text-slate-400 border-white/10"}">${lb}</button>`).join("");

      const vis = visRooms(app.floor);
      $("rooms").innerHTML = vis.length ? vis.map(r => {
        let cls = "bg-[#161f30] text-slate-200 border-white/10", px = "", mx = "";
        const topX = maxRep(r);
        if (topX >= 2) mx = `×${topX}`;
        if (r.cleaning && r.heater) { cls = "bg-orange-500/30 text-orange-100 border-orange-400"; px = "🧹🍳"; }
        else if (r.warningActive && r.warnings >= 2) { cls = "bg-rose-500/30 text-rose-100 border-rose-400"; px = "🚨"; }
        else if (r.heater) { cls = "bg-amber-500/25 text-amber-100 border-amber-400"; px = "🍳"; }
        else if (r.cleaning) { cls = "bg-teal-500/25 text-teal-100 border-teal-400"; px = "🧹"; }
        else if (r.warningActive) { cls = "bg-orange-500/25 text-orange-100 border-orange-400"; px = "⚠️"; }
        else if (r.fault) { cls = "bg-sky-500/25 text-sky-100 border-sky-400"; px = "🛠️"; }
        else if (r.locked) { cls = "bg-slate-700 text-slate-200 border-slate-500"; px = "🔒"; }
        else if (isRepeated(r)) { cls = "bg-rose-950/60 text-rose-200 border-rose-500/50"; px = "🔁"; }
        return `<button onclick="pickRoom('${r.code}')" class="${cls} ${r.code === app.room ? "ring-2 ring-emerald-400 text-white" : ""} border rounded-xl px-2.5 py-1.5 text-xs font-black shrink-0">${px}${r.code}${mx}</button>`;
      }).join("") : `<span class="text-xs font-black text-emerald-300 py-1">✅ خلصت هذا العرض</span>`;

      const r = app.rooms[app.room], fl = FLOORS.find(x => x.code === r.floor), tags = [];
      if (r.cleaning) tags.push(`<span class="bg-teal-500/25 border border-teal-400 text-teal-200 px-2 py-0.5 rounded-full text-[11px] font-black">🧹 نظافة${r.cleanCount >= 2 ? ` ×${r.cleanCount}` : ""}</span>`);
      if (r.heater) tags.push(`<span class="bg-amber-500/25 border border-amber-400 text-amber-200 px-2 py-0.5 rounded-full text-[11px] font-black">🍳 سخان${r.heaterCount >= 2 ? ` ×${r.heaterCount}` : ""}</span>`);
      if (r.basket && !r.heater) tags.push(`<span class="bg-emerald-500/20 border border-emerald-400 text-emerald-200 px-2 py-0.5 rounded-full text-[11px] font-black">📥 بالسبت</span>`);
      if (r.fault) tags.push(`<span class="bg-sky-500/25 border border-sky-400 text-sky-200 px-2 py-0.5 rounded-full text-[11px] font-black">${FM[r.fault.type].e} ${FM[r.fault.type].l}${r.faultCount >= 2 ? ` ×${r.faultCount}` : ""}</span>`);
      if (r.warningActive) tags.push(`<span class="${r.warnings >= 2 ? "bg-rose-500/25 border-rose-400 text-rose-200" : "bg-orange-500/25 border-orange-400 text-orange-200"} border px-2 py-0.5 rounded-full text-[11px] font-black">${r.warnings >= 2 ? `🚨 تكرار ×${r.warnings}` : "⚠️ إنذار 1"}</span>`);
      if (r.locked) tags.push(`<span class="bg-slate-700 border border-slate-500 text-slate-200 px-2 py-0.5 rounded-full text-[11px] font-black">🔒 مقفلة</span>`);

      const rHist = repParts(r);
      $("stage").innerHTML = `
        <div class="bg-[#070b14] border border-white/10 rounded-2xl py-2 px-3 text-center space-y-1">
          <div class="text-[11px] font-bold text-slate-400">${fl.name} (${fl.count})</div>
          <div class="text-5xl font-black text-white leading-none">${r.code}</div>
          <div class="flex flex-wrap justify-center gap-1 pt-0.5">${tags.length ? tags.join("") : `<span class="text-[11px] font-black text-emerald-300">${r.cleanDone ? "✅ تمام" : "جاهزة"}</span>`}</div>
          ${rHist.length ? `<button onclick="clearRoomHistory()" class="text-[10px] font-black px-2 py-0.5 rounded-lg bg-rose-950/50 border border-rose-500/35 text-rose-200">🔁 السجل: ${rHist.join(" • ")} — مسح ✕</button>` : ""}
        </div>`;

      const np = (r.note || "").split(/[،,]\s*/);
      $("chips").innerHTML = CHIPS.map((ch, i) => `<button onclick="toggleChip(${i})" class="shrink-0 px-2.5 py-1 rounded-lg text-[11px] font-black border ${np.includes(ch.l) ? (ch.k === "fault" ? "bg-sky-500 text-slate-950 border-sky-300" : "bg-teal-500 text-slate-950 border-teal-300") : "bg-[#070b14] text-slate-300 border-white/10"}">${ch.l}</button>`).join("");
      if (document.activeElement !== $("note")) $("note").value = r.note || "";

      const dirty = hasIssue(r);
      $("controls").innerHTML = `
        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="act('cleaning')" class="py-3 rounded-2xl text-sm font-black border ${r.cleaning ? "bg-teal-500 text-slate-950 border-teal-200" : "bg-[#070b14] border-teal-500/45 text-teal-200"}">🧹 نظافة${r.cleanCount >= 1 ? ` (${r.cleanCount})` : ""}</button>
          <button onclick="act('heater')" class="py-3 rounded-2xl text-sm font-black border ${r.heater ? "bg-amber-400 text-slate-950 border-amber-200" : "bg-[#070b14] border-amber-500/45 text-amber-200"}">🍳 سخان${r.heaterCount >= 1 ? ` (${r.heaterCount})` : ""}</button>
        </div>
        <div class="grid grid-cols-4 gap-1">
          <button onclick="act('warn')" class="py-2.5 rounded-xl text-[11px] font-black border ${r.warnings >= 1 ? "bg-rose-500/20 border-rose-400 text-rose-200" : "bg-orange-500/15 border-orange-400 text-orange-200"}">${r.warnings >= 1 ? `🚨 تكرار ×${r.warnings + 1}` : "⚠️ إنذار"}</button>
          <button onclick="act('f:ac')" class="py-2.5 rounded-xl text-[11px] font-black border ${r.fault?.type === "ac" ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">❄️ مكيف</button>
          <button onclick="act('f:pl')" class="py-2.5 rounded-xl text-[11px] font-black border ${r.fault?.type === "pl" ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">💧 صوبر</button>
          <button onclick="act('f:el')" class="py-2.5 rounded-xl text-[11px] font-black border ${r.fault?.type === "el" ? "bg-sky-500 text-slate-950 border-sky-200" : "bg-[#070b14] border-white/15 text-sky-200"}">⚡ كهرباء</button>
        </div>
        <div class="grid grid-cols-12 gap-1.5">
          <button onclick="act('locked')" class="${dirty ? "col-span-3" : "col-span-4"} py-3.5 rounded-2xl bg-slate-800 border border-slate-500 text-white text-xs font-black">🔒 مقفلة</button>
          ${dirty
            ? `<button onclick="act('next')" class="col-span-6 py-3.5 rounded-2xl bg-sky-500 text-slate-950 text-sm font-black">💾 التالي ➔</button>
               <button onclick="act('done')" class="col-span-3 py-3.5 rounded-2xl bg-emerald-500/20 border border-emerald-400 text-emerald-200 text-xs font-black">تمام</button>`
            : `<button onclick="act('done')" class="col-span-8 py-3.5 rounded-2xl bg-emerald-500 text-slate-950 text-sm font-black">🌟 تمام ➔</button>`}
        </div>`;
    }

    function renderArea() {
      const fl = FLOORS.find(x => x.code === app.floor), ps = [`ممر ${fl.short}`, `درج ${fl.short}`, "مسجد", "مدخل"];
      $("area").innerHTML = `
        <div class="flex gap-1 overflow-x-auto ns">
          ${ps.map(p => {
            const ac = app.areaCounts[p] || 0;
            return `<button onclick="pickArea('${p}')" class="shrink-0 px-2.5 py-1 rounded-lg text-[11px] font-black border ${app.area === p ? "bg-teal-500 text-slate-950 border-teal-200" : "bg-[#070b14] text-slate-300 border-white/10"}">${p}${ac >= 2 ? ` ×${ac}` : ""}</button>`;
          }).join("")}
        </div>
        <div class="flex gap-1">
          <input id="area-in" type="text" maxlength="80" onkeydown="if(event.key==='Enter')addArea()"
                 placeholder="${app.area ? `ملاحظة لـ ${app.area}` : "نظافة عامة (ممر / درج / مسجد)..."}"
                 class="flex-1 bg-[#070b14] border border-white/15 outline-none rounded-xl px-3 py-2 text-xs font-bold text-white placeholder-slate-500" />
          <button onclick="addArea()" class="px-3.5 rounded-xl bg-teal-500 text-slate-950 text-xs font-black">➕</button>
        </div>
        ${app.areaNotes.length ? `<div class="space-y-1">${app.areaNotes.map(a => {
          const ac = app.areaCounts[a.place] || 0;
          return `<div class="bg-[#070b14] border border-teal-500/25 rounded-lg px-2.5 py-1 flex justify-between text-[11px]"><span><b class="text-teal-300">${esc(a.place)}${ac >= 2 ? ` <span class="text-rose-300">×${ac}</span>` : ""}:</b> ${esc(a.note)}</span><button onclick="delArea('${esc(a.id)}')" class="text-slate-400 font-black px-1">✕</button></div>`;
        }).join("")}</div>` : ""}`;
    }

    function renderRep() {
      $("rb-bm").className = app.rep === "basem" ? "py-2 rounded-xl bg-emerald-500 text-slate-950 text-xs font-black" : "py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black";
      $("rb-op").className = app.rep === "operator" ? "py-2 rounded-xl bg-purple-600 text-white text-xs font-black" : "py-2 rounded-xl bg-[#070b14] border border-white/15 text-slate-300 text-xs font-black";
      const s = stats();
      const repTotal = s.reps.length + s.repAreas.length;
      const badge = $("rep-badge");
      if (repTotal > 0) {
        badge.classList.remove("hidden");
        badge.textContent = `🔁 مضمَّن في رسالة الواتساب: ${repTotal} بنود متكررة`;
      } else {
        badge.classList.add("hidden");
      }
      const txt = reportText(app.rep);
      $("rep-txt").textContent = txt;
      $("wa-btn").href = `https://wa.me/?text=${encodeURIComponent(txt)}`;
    }

    function renderArch() {
      $("arch-box").innerHTML = `
        <summary class="flex justify-between text-xs font-black text-sky-300">
          <span>🗂️ التقارير المحفوظة (${app.arch.length})</span><span>▾</span>
        </summary>
        <div class="pt-2 space-y-1.5">
          ${app.arch.length ? app.arch.map(r => {
            const open = openArch === r.id;
            return `<div class="bg-[#070b14] border border-white/10 rounded-xl p-2 space-y-1">
              <div class="flex justify-between items-center gap-1 text-[11px]">
                <div class="min-w-0"><div class="font-black">${r.m === "operator" ? "👷 المشغّل" : "🏛️ أ. باسم"} • ${esc(r.d)} ${esc(r.t)}</div><div class="text-[10px] text-slate-400 truncate">${esc(r.sum)}</div></div>
                <div class="flex gap-1 shrink-0">
                  <button onclick="toggleArch('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-sky-200 text-[10px] font-black">${open ? "إخفاء" : "عرض"}</button>
                  <button onclick="copyArch('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-emerald-200 text-[10px] font-black">نسخ</button>
                  <button onclick="delArch('${esc(r.id)}')" class="px-2 py-1 rounded-lg bg-slate-800 text-rose-300 text-[10px] font-black">✕</button>
                </div>
              </div>
              ${open ? `<pre class="bg-[#050811] border border-white/10 rounded-lg p-2 text-[11px] whitespace-pre-wrap font-sans max-h-48 overflow-y-auto">${esc(r.text)}</pre><a href="https://wa.me/?text=${encodeURIComponent(r.text)}" target="_blank" class="block w-full py-1.5 rounded-lg bg-[#25D366] text-slate-950 text-xs font-black text-center no-underline">📲 إعادة إرسال</a>` : ""}
            </div>`;
          }).join("") : `<div class="text-[11px] text-slate-500 text-center py-1">تُحفظ تلقائياً عند الإرسال أو «💾 حفظ».</div>`}
        </div>`;
    }

    function render() { renderTop(); renderArea(); renderRep(); renderArch(); }
    render();
  </script>
</body>
</html>
"""

if hasattr(st, "iframe"):
    st.iframe(HTML_APP, height=920)
else:
    components.html(HTML_APP, height=920, scrolling=True)
