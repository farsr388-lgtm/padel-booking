"""
سكن جامعة 3 — نسخة «مباشر للواتساب» (v23)
7 أدوار × 19 غرفة = 133 غرفة (101–119 إلى 701–719)
بدون تخزين محلي • بدون أسماء أشخاص • مبيدات وأعطال عامة بالأوردو

التشغيل:
    streamlit run sakan_rounds_v23_live.py

اختياري (.streamlit/secrets.toml):
    WHATSAPP_PHONE = "9665XXXXXXXX"
"""

import json
import re

import streamlit as st
import streamlit.components.v1 as components

# مصدر الحقيقة الواحد للسكن: 7 أدوار × 19 غرفة = 133 غرفة
FLOORS_DEF = (
    {"code": "7", "short": "د5", "name": "الدور الخامس", "urdu": "پانچویں منزل (700)", "start": 701, "count": 19},
    {"code": "6", "short": "د4", "name": "الدور الرابع", "urdu": "چوتھی منزل (600)",   "start": 601, "count": 19},
    {"code": "5", "short": "د3", "name": "الدور الثالث", "urdu": "تیسری منزل (500)",   "start": 501, "count": 19},
    {"code": "4", "short": "د2", "name": "الدور الثاني", "urdu": "دوسری منزل (400)",   "start": 401, "count": 19},
    {"code": "3", "short": "د1", "name": "الدور الأول",  "urdu": "پہلی منزل (300)",    "start": 301, "count": 19},
    {"code": "2", "short": "M",  "name": "الدور M",      "urdu": "ایم فلور (200)",     "start": 201, "count": 19},
    {"code": "1", "short": "M2", "name": "الدور M2",     "urdu": "ایم ٹو فلور (100)",  "start": 101, "count": 19},
)
assert sum(f["count"] for f in FLOORS_DEF) == 133


def _wa_phone() -> str:
    try:
        raw = str(st.secrets.get("WHATSAPP_PHONE", "")).strip()
    except Exception:
        raw = ""
    return re.sub(r"\D", "", raw)


st.set_page_config(
    page_title="سكن جامعة 3",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"] { display: none !important; }
.stApp { background: #070c16 !important; }
.block-container { padding: 0 !important; margin: 0 !important; max-width: 100% !important; }
iframe { width: 100% !important; min-height: 98vh !important; border: none !important; display: block !important; }
</style>
""",
    unsafe_allow_html=True,
)

APP_CFG = {
    "floors": list(FLOORS_DEF),
    "waPhone": _wa_phone(),
}

HTML_APP = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>سكن جامعة 3</title>
<style>
  :root {
    --bg: #070c16;
    --surface: #0f172a;
    --surface-2: #162033;
    --surface-3: #1e293b;
    --line: rgba(148, 163, 184, 0.22);
    --line-strong: rgba(56, 189, 248, 0.45);
    --ink: #f8fafc;
    --muted: #94a3b8;
    --ok: #10b981;
    --ok-bg: rgba(16, 185, 129, 0.16);
    --locked: #059669;
    --locked-bg: rgba(5, 150, 105, 0.20);
    --basket: #14b8a6;
    --basket-bg: rgba(20, 184, 166, 0.18);
    --heater: #f59e0b;
    --heater-bg: rgba(245, 158, 11, 0.18);
    --pest: #a855f7;
    --pest-bg: rgba(168, 85, 247, 0.20);
    --fault: #38bdf8;
    --fault-bg: rgba(56, 189, 248, 0.18);
    --urg: #fb7185;
    --urg-bg: rgba(251, 113, 133, 0.16);
    --radius: 15px;
  }
  html[data-theme="light"] {
    --bg: #f1f5f9;
    --surface: #ffffff;
    --surface-2: #f8fafc;
    --surface-3: #e2e8f0;
    --line: rgba(15, 23, 42, 0.14);
    --line-strong: rgba(2, 132, 199, 0.50);
    --ink: #0f172a;
    --muted: #475569;
    --ok: #047857;
    --ok-bg: rgba(16, 185, 129, 0.16);
    --locked: #047857;
    --locked-bg: rgba(5, 150, 105, 0.18);
    --basket: #0f766e;
    --basket-bg: rgba(20, 184, 166, 0.16);
    --heater: #b45309;
    --heater-bg: rgba(245, 158, 11, 0.16);
    --pest: #7e22ce;
    --pest-bg: rgba(168, 85, 247, 0.14);
    --fault: #0369a1;
    --fault-bg: rgba(14, 165, 233, 0.14);
    --urg: #be123c;
    --urg-bg: rgba(225, 29, 72, 0.12);
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0; padding: 0 0 28px 0;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Arabic", "Segoe UI", "Tahoma", "Cairo", sans-serif;
    background: var(--bg); color: var(--ink);
    line-height: 1.45; overflow-x: hidden;
  }
  .top-nav {
    position: sticky; top: 0; z-index: 40;
    background: var(--surface); border-bottom: 1px solid var(--line);
    padding: 7px 9px;
  }
  .top-inner { max-width: 680px; margin: 0 auto; display: flex; flex-direction: column; gap: 6px; }
  .nav-tabs { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .wrap { max-width: 680px; margin: 0 auto; padding: 9px; display: flex; flex-direction: column; gap: 9px; }
  .card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 11px; }
  .row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .between { justify-content: space-between; }
  .title { font-size: 15px; font-weight: 900; margin: 0; }
  .sub { font-size: 11px; color: var(--muted); font-weight: 700; }

  button, a.btn-link {
    font-family: inherit; cursor: pointer; color: var(--ink);
    background: var(--surface-2); border: 1.5px solid var(--line);
    border-radius: 12px; padding: 9px 10px; font-size: 13px; font-weight: 800;
    text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 5px;
  }
  button:active, a.btn-link:active { transform: scale(0.96); }
  button:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn-ok { background: var(--ok); color: #022c22; border-color: var(--ok); font-weight: 900; }
  .btn-wa { background: #25D366; color: #022c22; border-color: #25D366; font-weight: 900; }
  .btn-fault { background: var(--fault); color: #082f49; border-color: var(--fault); }
  .btn-urg { background: var(--urg-bg); color: var(--urg); border-color: var(--urg); }
  .btn-ghost { background: transparent; border-color: var(--line); color: var(--muted); padding: 5px 9px; font-size: 11px; }
  .tab-btn { min-height: 44px; font-size: 14px; font-weight: 900; border-radius: 12px; background: var(--surface-2); color: var(--muted); }
  .tab-btn.active { background: var(--ok); color: #022c22; border-color: var(--ok); }

  .pill {
    display: inline-flex; align-items: center; gap: 3px;
    border-radius: 999px; padding: 2px 7px; font-size: 10.5px; font-weight: 800;
    border: 1px solid var(--line); background: var(--surface-2); color: var(--muted);
  }
  .p-ok { color: var(--ok); border-color: var(--ok); background: var(--ok-bg); }
  .p-heater { color: var(--heater); border-color: var(--heater); background: var(--heater-bg); }
  .p-pest { color: var(--pest); border-color: var(--pest); background: var(--pest-bg); }
  .p-fault { color: var(--fault); border-color: var(--fault); background: var(--fault-bg); }

  /* 7 أدوار مضغوطة بشكل نظيف للجوال */
  .floor-bar { display: grid; grid-template-columns: repeat(7, minmax(0,1fr)); gap: 3px; }
  .floor-btn { padding: 6px 1px; flex-direction: column; gap: 1px; font-size: 11px; border-radius: 10px; position: relative; }
  .floor-btn.active { border: 2px solid var(--ok); background: var(--ok-bg); color: var(--ink); }
  .floor-btn .cnt { font-size: 8.5px; color: var(--muted); font-weight: 700; }
  .floor-btn .ind { font-size: 8.5px; font-weight: 900; color: var(--heater); line-height: 1; }
  .progress { height: 7px; border-radius: 999px; background: var(--surface-3); overflow: hidden; margin-top: 6px; }
  .progress > span { display: block; height: 100%; background: var(--ok); transition: width 180ms ease; }

  .walk-num { font-size: 68px; font-weight: 900; line-height: 1; letter-spacing: 1px; }
  .walk-ok { width: 100%; min-height: 84px; font-size: 25px; border-radius: 18px; background: var(--ok); color: #022c22; border: 2px solid var(--ok); font-weight: 900; }
  .walk-grid { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 6px; }
  .walk-grid button { min-height: 62px; font-size: 13.5px; border-radius: 14px; padding: 6px 4px; }
  .on-ok { background: var(--ok-bg); border: 2px solid var(--ok); color: var(--ok); }
  .on-locked { background: var(--locked-bg); border: 2px dashed var(--locked); color: var(--ok); }
  .on-heater { background: var(--heater-bg); border: 2px solid var(--heater); color: var(--heater); }
  .on-basket { background: var(--basket-bg); border: 2px solid var(--basket); color: var(--basket); }
  .on-pest { background: var(--pest-bg); border: 2px solid var(--pest); color: var(--pest); }
  .on-fault { background: var(--fault-bg); border: 2px solid var(--fault); color: var(--fault); }
  .pin-on { background: var(--heater-bg); border-color: var(--heater); color: var(--heater); }

  .dots { display: flex; gap: 5px; justify-content: center; align-items: center; flex-wrap: wrap; }
  .dot { min-width: 38px; height: 28px; border-radius: 9px; font-size: 11px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; border: 1.5px solid var(--line); background: var(--surface-2); padding: 0 4px; }
  .dot.cur { border-color: var(--ink); box-shadow: 0 0 0 2px var(--ink) inset; }
  .dot.d-ok { background: var(--ok-bg); border-color: var(--ok); }
  .dot.d-bad { background: var(--heater-bg); border-color: var(--heater); }
  .dot.d-lock { background: var(--locked-bg); border-style: dashed; border-color: var(--locked); }

  .room-grid { display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 5px; }
  .rm { min-height: 48px; padding: 5px 2px; border-radius: 11px; flex-direction: column; gap: 1px; font-size: 13px; font-weight: 900; }
  .rm .tag { font-size: 9px; font-weight: 800; line-height: 1; }
  .rm.st-ok { background: var(--ok-bg); border-color: var(--ok); }
  .rm.st-locked { background: var(--locked-bg); border-color: var(--locked); border-style: dashed; }
  .rm.st-basket { background: var(--basket-bg); border-color: var(--basket); }
  .rm.st-heater { background: var(--heater-bg); border-color: var(--heater); border-width: 2px; }
  .rm.st-pest { background: var(--pest-bg); border-color: var(--pest); border-width: 2px; }
  .rm.st-fault { background: var(--fault-bg); border-color: var(--fault); border-width: 2px; }
  .rm.st-sel { box-shadow: 0 0 0 2.5px var(--ink); }

  .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 6px; }
  @media (max-width: 500px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
  .kpi { background: var(--surface-2); border: 1px solid var(--line); border-radius: 12px; padding: 8px 6px; text-align: center; }
  .kpi .lbl { font-size: 10px; color: var(--muted); font-weight: 700; }
  .kpi .val { font-size: 19px; font-weight: 900; line-height: 1.2; }
  .kpi .mini { font-size: 10px; color: var(--muted); font-weight: 700; }

  .analysis-box {
    background: var(--surface-2); border: 1px solid var(--line);
    border-radius: 12px; padding: 9px 11px; font-size: 12px; font-weight: 700; line-height: 1.75;
  }
  .mode-bar { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 6px; }
  .mode-bar button { min-height: 44px; font-size: 12px; padding: 6px 4px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 11px; min-width: 440px; }
  th, td { border: 1px solid var(--line); padding: 6px; text-align: center; }
  th { background: var(--surface-2); font-weight: 900; }
  td:first-child, th:first-child { text-align: right; }

  input[type="text"] {
    width: 100%; font-family: inherit; font-size: 14px; font-weight: 700;
    background: var(--surface-2); color: var(--ink);
    border: 1.5px solid var(--line); border-radius: 11px; padding: 9px 10px;
  }
  input[type="checkbox"] { accent-color: var(--ok); width: 16px; height: 16px; vertical-align: middle; }
  pre.wa {
    margin: 0; background: var(--bg); border: 1px solid var(--line);
    border-radius: 12px; padding: 12px; font-family: inherit; font-size: 12.5px;
    white-space: pre-wrap; line-height: 1.72; max-height: 360px; overflow-y: auto;
  }
  .note-row { display: flex; align-items: center; gap: 6px; background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px; padding: 5px 8px; font-size: 12px; font-weight: 700; }
  .note-row .nt { flex: 1; }
  .toast-bar {
    position: fixed; top: 104px; left: 50%; transform: translateX(-50%); z-index: 70;
    max-width: 92vw; min-width: 220px; background: var(--surface-2);
    border: 1.5px solid var(--ok); border-radius: 13px; padding: 8px 12px;
    font-size: 12px; font-weight: 800; display: flex; align-items: center; justify-content: space-between; gap: 10px;
    box-shadow: 0 8px 24px rgba(0,0,0,.4);
  }
  .toast-bar.warn { border-color: var(--heater); }
  .overlay {
    position: fixed; inset: 0; z-index: 80; background: rgba(2,6,23,.76);
    display: flex; align-items: center; justify-content: center; padding: 14px;
  }
  .modal {
    width: 100%; max-width: 390px; background: var(--surface);
    border: 1.5px solid var(--urg); border-radius: 16px; padding: 15px;
    display: flex; flex-direction: column; gap: 10px;
  }
  .notice {
    font-size: 11px; font-weight: 700; color: var(--muted);
    background: var(--surface-2); border: 1px dashed var(--line);
    border-radius: 10px; padding: 7px 10px; text-align: center;
  }
</style>
</head>
<body>

<div id="toast-root"></div>
<div id="modal-root"></div>
<header class="top-nav"><div id="top-inner" class="top-inner"></div></header>
<main id="app" class="wrap"></main>

<script>
(() => {
"use strict";

const CFG = __CFG_JSON__;
const FLOORS = CFG.floors;
const TOTAL_ROOMS = FLOORS.reduce((a, f) => a + f.count, 0); // 133
const VALID_CODES = new Set();
const FLOOR_BY_CODE = {};
const floorCodes = fl => Array.from({ length: fl.count }, (_, i) => String(fl.start + i));

FLOORS.forEach(f => {
  floorCodes(f).forEach(c => { VALID_CODES.add(c); FLOOR_BY_CODE[c] = f; });
});

// =============================================================================
// 1. حالة الجلسة الحية (صفر تخزين محلي — الرسالة هي السجل)
// =============================================================================
function blankRoom(code, floor) {
  return {
    code, floor,
    visited: false, okClear: false, locked: false,
    heater: false, basket: false,
    pest: false,    // في التطبيق بق/مبيد ← وفي واتساب يُرسل مبيد بالأوردو فقط
    fault: false,   // عطل عام ← العامل يفحصه ويحدد المطلوب
    notes: []       // [{ id, text }]
  };
}

function defaultState() {
  const rooms = {};
  FLOORS.forEach(f => floorCodes(f).forEach(c => { rooms[c] = blankRoom(c, f.code); }));
  return {
    theme: "dark",
    view: "walk",       // walk | wa
    floor: "7",         // يبدأ من الدور الخامس (701–719)
    selRoom: "701",
    showMap: false,
    pinRoom: false,
    justiceShield: true,
    waMode: "full",     // full | worker | heaters
    rooms
  };
}

let state = defaultState();
let noteSeq = 1;
let walkSkipped = new Set();
let walkReview = false;
let undoStack = [];
let toastTimer = null;
let showResetModal = false;

const clone = o => { try { return structuredClone(o); } catch (e) { return JSON.parse(JSON.stringify(o)); } };
const esc = v => String(v ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
const buzz = (ms = 10) => { if (navigator.vibrate) try { navigator.vibrate(ms); } catch (e) {} };

function fmtGregDate(ts) {
  try {
    return new Intl.DateTimeFormat("en-GB", {
      timeZone: "Asia/Riyadh", day: "2-digit", month: "2-digit", year: "numeric"
    }).format(new Date(ts));
  } catch (e) {
    const d = new Date(ts);
    return `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}/${d.getFullYear()}`;
  }
}

function fmtGregTime(ts) {
  try {
    return new Intl.DateTimeFormat("en-GB", {
      timeZone: "Asia/Riyadh", hour: "2-digit", minute: "2-digit", hour12: false
    }).format(new Date(ts));
  } catch (e) {
    const d = new Date(ts);
    return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
  }
}

function compressRanges(codes) {
  const nums = Array.from(new Set(codes.map(Number).filter(Number.isFinite))).sort((a, b) => a - b);
  const out = [];
  let i = 0;
  while (i < nums.length) {
    const start = nums[i];
    let end = start;
    while (i + 1 < nums.length && nums[i + 1] === end + 1) { end = nums[i + 1]; i++; }
    if (end - start + 1 >= 3) out.push(`${start}–${end}`);
    else if (end > start) out.push(`${start}، ${end}`);
    else out.push(String(start));
    i++;
  }
  return out.join("، ");
}

function pushUndo(label) {
  undoStack.push({ label, snap: clone({ rooms: state.rooms, selRoom: state.selRoom, floor: state.floor }) });
  if (undoStack.length > 30) undoStack.shift();
}

function doUndo() {
  const prev = undoStack.pop();
  if (!prev) return;
  state.rooms = prev.snap.rooms;
  state.selRoom = prev.snap.selRoom;
  state.floor = prev.snap.floor;
  walkReview = true;
  notify(`↩️ تراجعت عن: ${prev.label}`);
  render();
}

function notify(msg, kind = "ok", withUndo = false) {
  const root = document.getElementById("toast-root");
  if (!root) return;
  clearTimeout(toastTimer);
  root.innerHTML = `<div class="toast-bar ${kind === "warn" ? "warn" : ""}"><span>${esc(msg)}</span>${withUndo ? `<button id="undo-t" class="btn-ghost" style="color:var(--ok);border-color:var(--ok)">↩️ تراجع</button>` : ""}</div>`;
  if (withUndo) document.getElementById("undo-t").onclick = doUndo;
  toastTimer = setTimeout(() => { if (root) root.innerHTML = ""; }, 2600);
}

// =============================================================================
// 2. الحسابات والتحليل الحي للبيانات الحالية
// =============================================================================
const isVisited = r => Boolean(r.visited);
const hasActiveIssue = r => Boolean((r.heater && !r.basket) || r.pest || r.fault);

function computeStats() {
  const s = {
    visited: 0, locked: 0, safeCount: 0, safetyDenom: 0,
    heaters: [], baskets: [], pests: [], faults: [],
    lockedList: [], unvisited: [], notesList: [],
    multiIssueRooms: [], byFloor: {}
  };
  FLOORS.forEach(f => {
    s.byFloor[f.code] = { floor: f, visited: 0, locked: 0, heaters: [], baskets: [], pests: [], faults: [], issueTotal: 0 };
  });

  VALID_CODES.forEach(c => {
    const r = state.rooms[c], bf = s.byFloor[r.floor];
    if (isVisited(r)) {
      s.visited++; bf.visited++;
      if (!r.locked) {
        s.safetyDenom++;
        if (!hasActiveIssue(r)) s.safeCount++;
      }
    } else {
      s.unvisited.push(c);
    }
    if (r.locked) { s.locked++; bf.locked++; s.lockedList.push(c); }

    const activeFlags = [];
    if (r.heater && !r.basket) { s.heaters.push(c); bf.heaters.push(c); bf.issueTotal++; activeFlags.push("سخان"); }
    if (r.basket) { s.baskets.push(c); bf.baskets.push(c); }
    if (r.pest) { s.pests.push(c); bf.pests.push(c); bf.issueTotal++; activeFlags.push("مبيد"); }
    if (r.fault) { s.faults.push(c); bf.faults.push(c); bf.issueTotal++; activeFlags.push("عطل"); }
    if (activeFlags.length >= 2) s.multiIssueRooms.push({ code: c, labels: activeFlags.join(" + ") });

    r.notes.forEach(n => s.notesList.push({ code: c, text: n.text }));
  });

  s.coveragePct = Math.round((s.visited / TOTAL_ROOMS) * 1000) / 10;
  s.safetyPct = s.safetyDenom > 0 ? Math.round((s.safeCount / s.safetyDenom) * 1000) / 10 : null;
  s.totalIssues = s.heaters.length + s.pests.length + s.faults.length;
  s.totalHeatersSeen = s.heaters.length + s.baskets.length;
  s.basketRate = s.totalHeatersSeen > 0 ? Math.round((s.baskets.length / s.totalHeatersSeen) * 100) : null;

  // نسب كل نوع من إجمالي البلاغات
  s.heaterShare = s.totalIssues > 0 ? Math.round((s.heaters.length / s.totalIssues) * 100) : 0;
  s.pestShare = s.totalIssues > 0 ? Math.round((s.pests.length / s.totalIssues) * 100) : 0;
  s.faultShare = s.totalIssues > 0 ? Math.round((s.faults.length / s.totalIssues) * 100) : 0;

  // أكثر دور تركزاً للبلاغات
  const rankedFloors = FLOORS.map(f => s.byFloor[f.code]).filter(b => b.issueTotal > 0).sort((a, b) => b.issueTotal - a.issueTotal);
  if (rankedFloors.length) {
    const maxVal = rankedFloors[0].issueTotal;
    s.topFloors = rankedFloors.filter(b => b.issueTotal === maxVal);
    s.topFloorPct = s.totalIssues > 0 ? Math.round((maxVal / s.totalIssues) * 100) : 0;
  } else {
    s.topFloors = [];
    s.topFloorPct = 0;
  }
  return s;
}

// =============================================================================
// 3. تنفيذ الإجراءات والتنقل السلس عبر كل الأدوار السبعة
// =============================================================================
function applyAction(code, act, opts = {}) {
  const r = state.rooms[code];
  if (!r) return false;

  if (act === "heater" && !r.heater && state.justiceShield && r.pest) {
    buzz(25);
    notify(`🛡️ غرفة ${code} بها طلب مبيد مفتوح — درع العدالة منع السخان`, "warn");
    return false;
  }
  if (act === "ok" && !r.okClear && hasActiveIssue(r)) {
    buzz(20);
    notify(`⚠️ غرفة ${code} عليها حالة مفتوحة — أغلقها أولاً`, "warn");
    return false;
  }

  pushUndo(`${code} (${act})`);
  buzz(10);

  if (act === "ok") {
    r.okClear = !r.okClear;
    if (r.okClear) r.locked = false;
  } else if (act === "locked") {
    r.locked = !r.locked;
    if (r.locked) r.okClear = false;
  } else if (act === "heater") {
    r.heater = !r.heater;
    if (r.heater) { r.okClear = false; r.locked = false; r.basket = false; }
    else { r.basket = false; }
  } else if (act === "basket") {
    r.basket = !r.basket;
    if (r.basket) { r.heater = true; r.okClear = false; r.locked = false; }
  } else if (act === "pest") {
    r.pest = !r.pest;
    if (r.pest) { r.okClear = false; r.locked = false; }
  } else if (act === "fault") {
    r.fault = !r.fault;
    if (r.fault) { r.okClear = false; r.locked = false; }
  }

  r.visited = Boolean(r.okClear || r.locked || r.heater || r.basket || r.pest || r.fault);
  if (!opts.silent) render();
  return true;
}

function walkNext(code) {
  const fl = FLOOR_BY_CODE[code] || FLOORS.find(f => f.code === state.floor);
  const codes = floorCodes(fl), i = Math.max(0, codes.indexOf(code));
  const order = codes.slice(i + 1).concat(codes.slice(0, i), [code]);
  return order.find(c => !isVisited(state.rooms[c]) && !walkSkipped.has(c))
      || order.find(c => !isVisited(state.rooms[c])) || null;
}

function findNextUnvisitedFloor() {
  const curIdx = FLOORS.findIndex(f => f.code === state.floor);
  for (let offset = 1; offset <= FLOORS.length; offset++) {
    const fl = FLOORS[(curIdx + offset) % FLOORS.length];
    if (floorCodes(fl).some(c => !isVisited(state.rooms[c]))) return fl;
  }
  return null;
}

function walkAdvance(code) {
  walkSkipped.delete(code);
  walkReview = false;
  const nxt = walkNext(code);
  if (nxt) state.selRoom = nxt;
  render();
}

function walkStamp(act) {
  const code = state.selRoom, r = state.rooms[code];
  if (!r) return;
  const stayHere = state.pinRoom && !["ok", "locked"].includes(act);
  const already = !stayHere && (
    (act === "ok" && r.okClear) ||
    (act === "locked" && r.locked) ||
    (act === "heater" && r.heater && !r.basket) ||
    (act === "basket" && r.basket) ||
    (act === "pest" && r.pest) ||
    (act === "fault" && r.fault)
  );
  if (!already) {
    if (!applyAction(code, act, { silent: true })) return;
  } else {
    buzz(8);
  }
  if (stayHere) {
    notify(`تم التحديث على ${code} (مثبّتة)`, "ok", true);
    render();
  } else {
    walkAdvance(code);
  }
}

function walkSkip() {
  walkSkipped.add(state.selRoom);
  walkReview = false;
  const nxt = walkNext(state.selRoom);
  if (nxt) state.selRoom = nxt;
  buzz(6); render();
}

function walkPrev() {
  const fl = FLOOR_BY_CODE[state.selRoom] || FLOORS[0];
  const codes = floorCodes(fl), i = codes.indexOf(state.selRoom);
  state.selRoom = codes[(i - 1 + codes.length) % codes.length];
  walkReview = true; buzz(6); render();
}

function walkNextFloor() {
  const nf = findNextUnvisitedFloor();
  if (!nf) { state.view = "wa"; state.waMode = "full"; render(); return; }
  setFloor(nf.code);
}

// =============================================================================
// 4. بناء رسائل واتساب (بدون أي أسماء أشخاص • مبيد وأعطال بالأوردو • تحليل كامل)
// =============================================================================
function buildReport(mode) {
  const s = computeStats();
  const now = Date.now();
  const stamp = `${fmtGregDate(now)} — ${fmtGregTime(now)}`;

  // 1. رسالة العامل (مبيدات + أعطال عامة بالأوردو — بدون اسم، تصلح للإرسال لأكثر من شخص)
  if (mode === "worker") {
    const lines = [
      "السلام عليكم 🌹",
      "🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*",
      `📅 ${stamp}`,
      `📊 مبيد / سپرے: *${s.pests.length}* | عطل عام / خرابی: *${s.faults.length}*`,
      "────────────────────"
    ];
    if (s.pests.length) {
      lines.push("🪲 *مبيد (کیڑے مار دوا / سپرے):*");
      s.pests.forEach(c => {
        lines.push(`• کمرہ *${c}* (${FLOOR_BY_CODE[c].urdu}) : کیڑے مار دوا / سپرے — ✅ | ❌`);
      });
    }
    if (s.faults.length) {
      if (s.pests.length) lines.push("");
      lines.push("🔧 *عطل عام (خرابی — چیک کرنا ہے):*");
      s.faults.forEach(c => {
        lines.push(`• کمرہ *${c}* (${FLOOR_BY_CODE[c].urdu}) : خرابی چیک کر کے بتائیں — ✅ | ❌`);
      });
    }
    if (!s.pests.length && !s.faults.length) {
      lines.push("✅ لا توجد مبيدات أو أعطال حالياً.");
      lines.push("✅ ابھی کوئی سپرے یا خرابی درج نہیں ہے۔");
    } else {
      lines.push(
        "",
        "براہ کرم کمرہ چیک کر کے بتائیں کام کی ضرورت ہے یا مکمل ہو گیا: کمرہ نمبر + ✅ / ❌",
        "فضلاً افحص الغرفة وحدد المطلوب عند الزيارة، ورد برقم الغرفة + ✅ / ❌"
      );
    }
    return lines.join("\n");
  }

  // 2. السخانات والمقفلة فقط
  if (mode === "heaters") {
    const lines = [
      "🔥 *السخانات والمتابعة — سكن جامعة 3*",
      `📅 ${stamp}`,
      `• سخانات غير مسلّمة: *${s.heaters.length}* | بالسبت: *${s.baskets.length}*${s.basketRate !== null ? ` (نسبة التسليم: ${s.basketRate}%)` : ""}`,
      `• مقفلة: ${s.locked} | لم تُفحص: ${s.unvisited.length}`,
      "────────────────────"
    ];
    FLOORS.forEach(f => {
      const bf = s.byFloor[f.code];
      if (bf.heaters.length) lines.push(`• ${f.name} — سخان (${bf.heaters.length}): ${compressRanges(bf.heaters)}`);
      if (bf.baskets.length) lines.push(`• ${f.name} — بالسبت (${bf.baskets.length}): ${compressRanges(bf.baskets)}`);
    });
    if (s.lockedList.length) lines.push(`🔒 مقفلة (${s.locked}): ${compressRanges(s.lockedList)}`);
    if (!s.heaters.length && !s.baskets.length && !s.lockedList.length) {
      lines.push("✅ لا سخانات أو غرف مقفلة حالياً.");
    }
    return lines.join("\n");
  }

  // 3. الملخص التحليلي الكامل (سخانات + مبيدات + أعطال عامة + تحليل الأدوار)
  const lines = [
    "السلام عليكم 🌹",
    "📊 *ملخص الجولة والتحليل — سكن جامعة 3*",
    `📅 ${stamp}`,
    "────────────────────",
    "*📌 المؤشرات العامة:*",
    `• التغطية: *${s.visited}/${TOTAL_ROOMS}* (${s.coveragePct}%) | لم تُفحص: ${s.unvisited.length}`,
    `• مقفلة: ${s.locked} | السلامة (غير المقفلة): *${s.safetyPct === null ? "—" : s.safetyPct + "%"}* (${s.safeCount}/${s.safetyDenom})`,
    `• إجمالي البلاغات النشطة: *${s.totalIssues}*`,
  ];

  if (s.totalIssues > 0) {
    lines.push(
      `  - 🔥 سخانات غير مسلّمة: *${s.heaters.length}* (${s.heaterShare}%) | بالسبت: *${s.baskets.length}*${s.basketRate !== null ? ` (تسليم ${s.basketRate}%)` : ""}`,
      `  - 🪲 مبيدات (کیڑے مار دوا): *${s.pests.length}* (${s.pestShare}%)`,
      `  - 🔧 أعطال عامة (خرابی — للفحص): *${s.faults.length}* (${s.faultShare}%)`
    );
  } else {
    lines.push(`  - 🔥 سخانات: 0 | بالسبت: ${s.baskets.length} | 🪲 مبيدات: 0 | 🔧 أعطال: 0`);
  }
  if (s.notesList.length) lines.push(`• ملاحظات مضافة: *${s.notesList.length}*`);

  // سطور التحليل المركّز
  if (s.topFloors.length || s.multiIssueRooms.length) {
    lines.push("", "*🔎 التحليل:*");
    if (s.topFloors.length) {
      const names = s.topFloors.map(b => `${b.floor.name} (${b.issueTotal})`).join("، ");
      lines.push(`• أعلى تركّز للبلاغات: ${names} — ${s.topFloorPct}% من إجمالي البلاغات.`);
    }
    if (s.multiIssueRooms.length) {
      lines.push(`• غرف بها أكثر من حالة (${s.multiIssueRooms.length}): ${s.multiIssueRooms.map(x => `${x.code} (${x.labels})`).join("، ")}`);
    }
  }

  lines.push("────────────────────");
  if (s.heaters.length) {
    lines.push(`🔥 *سخانات غير مسلّمة (${s.heaters.length}):*`);
    FLOORS.forEach(f => {
      const hs = s.byFloor[f.code].heaters;
      if (hs.length) lines.push(`  • ${f.short}: ${compressRanges(hs)}`);
    });
  }
  if (s.baskets.length) lines.push(`📥 *بالسبت (${s.baskets.length}):* ${compressRanges(s.baskets)}`);
  if (s.pests.length) {
    lines.push(`🪲 *مبيدات — کیڑے مار دوا (${s.pests.length}):*`);
    FLOORS.forEach(f => {
      const ps = s.byFloor[f.code].pests;
      if (ps.length) lines.push(`  • ${f.short}: ${compressRanges(ps)}`);
    });
  }
  if (s.faults.length) {
    lines.push(`🔧 *أعطال عامة — خرابی / چیک کرنا ہے (${s.faults.length}):*`);
    FLOORS.forEach(f => {
      const fs = s.byFloor[f.code].faults;
      if (fs.length) lines.push(`  • ${f.short}: ${compressRanges(fs)}`);
    });
  }
  if (s.notesList.length) {
    lines.push(`📝 *الملاحظات (${s.notesList.length}):*`);
    s.notesList.forEach(n => lines.push(`  • ${n.code}: ${n.text}`));
  }
  if (s.lockedList.length) lines.push(`🔒 *مقفلة (${s.locked}):* ${compressRanges(s.lockedList)}`);

  lines.push("────────────────────", "*الأدوار (مُزار | مقفل | سخان | مبيد | عطل):*");
  FLOORS.forEach(f => {
    const b = s.byFloor[f.code];
    lines.push(`• ${f.short}: ${b.visited}/${f.count} | ${b.locked} | ${b.heaters.length} | ${b.pests.length} | ${b.faults.length}`);
  });
  return lines.join("\n");
}

function fallbackCopy(txt) {
  try {
    const ta = document.createElement("textarea");
    ta.value = txt; ta.setAttribute("readonly", "");
    ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    const ok = document.execCommand("copy");
    ta.remove();
    return ok;
  } catch (e) { return false; }
}

function copyReport() {
  const txt = buildReport(state.waMode);
  const done = ok => notify(ok ? "📋 نُسخت الرسالة" : "اضغط مطولاً على النص للنسخ", ok ? "ok" : "warn");
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(() => done(true)).catch(() => done(fallbackCopy(txt)));
  } else done(fallbackCopy(txt));
}

// =============================================================================
// 5. العرض (شريط علوي ثابت + شاشتان فقط)
// =============================================================================
function renderTop() {
  const s = computeStats();
  document.getElementById("top-inner").innerHTML = `
    <div class="row between">
      <div class="row" style="gap:4px">
        <span class="title">سكن جامعة 3</span>
        <span class="pill p-fault">${s.visited}/${TOTAL_ROOMS}</span>
        ${s.heaters.length ? `<span class="pill p-heater">🔥${s.heaters.length}</span>` : ""}
        ${s.pests.length ? `<span class="pill p-pest">🪲${s.pests.length}</span>` : ""}
        ${s.faults.length ? `<span class="pill p-fault">🔧${s.faults.length}</span>` : ""}
      </div>
      <div class="row" style="gap:4px">
        <button class="btn-ghost" onclick="toggleTheme()" title="ليلي/نهاري">${state.theme === "dark" ? "☀️" : "🌙"}</button>
        <button class="btn-ghost" onclick="doUndo()" ${undoStack.length ? "" : "disabled"}>↩️ ${undoStack.length || ""}</button>
      </div>
    </div>
    <div class="nav-tabs">
      <button class="tab-btn ${state.view === "walk" ? "active" : ""}" onclick="setView('walk')">🚶 الجولة</button>
      <button class="tab-btn ${state.view === "wa" ? "active" : ""}" onclick="setView('wa')">📲 الأرقام وواتساب</button>
    </div>
  `;
}

function renderWalk() {
  const s = computeStats();
  const fl = FLOORS.find(f => f.code === state.floor) || FLOORS[0];
  const codes = floorCodes(fl);
  if ((FLOOR_BY_CODE[state.selRoom] || {}).code !== fl.code) {
    state.selRoom = walkNext(codes[codes.length - 1]) || codes[0];
  }
  const doneN = codes.filter(c => isVisited(state.rooms[c])).length;
  const complete = doneN === fl.count && !walkReview;
  const bf = s.byFloor[fl.code];

  const floorHeader = `
  <section class="card" style="padding:7px">
    <div class="floor-bar">
      ${FLOORS.map(f => {
        const b = s.byFloor[f.code];
        return `<button class="floor-btn ${f.code === state.floor ? "active" : ""}" onclick="setFloor('${f.code}')">${f.short}<span class="cnt">${b.visited}/${f.count}</span>${b.issueTotal ? `<span class="ind">●${b.issueTotal}</span>` : ""}</button>`;
      }).join("")}
    </div>
    <div class="progress"><span style="width:${Math.round((doneN / fl.count) * 100)}%"></span></div>
  </section>`;

  let mapHtml = "";
  if (state.showMap) {
    mapHtml = `
    <section class="card" style="padding:8px">
      <div class="room-grid">
        ${codes.map(c => {
          const r = state.rooms[c];
          let cls = "";
          if (r.pest) cls = "st-pest";
          else if (r.fault) cls = "st-fault";
          else if (r.heater && !r.basket) cls = "st-heater";
          else if (r.basket) cls = "st-basket";
          else if (r.locked) cls = "st-locked";
          else if (r.okClear) cls = "st-ok";
          if (c === state.selRoom) cls += " st-sel";
          const tag = [
            r.pest ? "🪲" : "",
            r.fault ? "🔧" : "",
            r.heater && !r.basket ? "🔥" : r.basket ? "📥" : "",
            r.locked ? "🔒" : (r.okClear && !hasActiveIssue(r) ? "✓" : ""),
            r.notes.length ? "📝" : ""
          ].filter(Boolean).join(" ");
          return `<button class="rm ${cls}" onclick="pickRoom('${c}')">${c}<span class="tag">${tag || "—"}</span></button>`;
        }).join("")}
      </div>
    </section>`;
  }

  if (complete) {
    const lockedHere = codes.filter(c => state.rooms[c].locked);
    const nextFl = findNextUnvisitedFloor();
    return floorHeader + `
    <section class="card" style="display:flex;flex-direction:column;gap:9px;border-color:var(--ok)">
      <div class="title" style="font-size:18px">✅ اكتمل ${esc(fl.name)}</div>
      <div class="row">
        <span class="pill p-heater">🔥 سخان ${bf.heaters.length}</span>
        <span class="pill p-pest">🪲 مبيد ${bf.pests.length}</span>
        <span class="pill p-fault">🔧 عطل ${bf.faults.length}</span>
        <span class="pill">🔒 مقفلة ${lockedHere.length}</span>
      </div>
      <button class="walk-ok" onclick="walkNextFloor()">${nextFl ? `${esc(nextFl.name)} التالي ▶` : "📲 شوف الملخص والرسالة"}</button>
      <div class="grid-2">
        <button onclick="toggleMap()">${state.showMap ? "إخفاء الخريطة" : "🗺️ عرض الخريطة"}</button>
        ${lockedHere.length ? `<button onclick="revisitLocked()">🔒 ارجع للمقفلة (${lockedHere.length})</button>` : `<button onclick="walkPrev()">⬅ راجع غرفة</button>`}
      </div>
    </section>` + mapHtml;
  }

  const code = state.selRoom, r = state.rooms[code];
  const issue = hasActiveIssue(r);
  const chips = [];
  if (r.pest) chips.push(`<span class="pill p-pest">🪲 مبيد</span>`);
  if (r.fault) chips.push(`<span class="pill p-fault">🔧 عطل عام</span>`);
  if (r.heater && !r.basket) chips.push(`<span class="pill p-heater">🔥 سخان</span>`);
  if (r.basket) chips.push(`<span class="pill p-ok">📥 بالسبت</span>`);
  if (r.locked) chips.push(`<span class="pill">🔒 مقفلة</span>`);
  if (r.okClear) chips.push(`<span class="pill p-ok">✓ سليمة</span>`);

  const idx = codes.indexOf(code);
  const strip = codes.slice(Math.max(0, idx - 2), idx + 5).map(c => {
    const x = state.rooms[c];
    const cls = c === code ? "cur" : hasActiveIssue(x) ? "d-bad" : x.locked ? "d-lock" : isVisited(x) ? "d-ok" : "";
    return `<button class="dot ${cls}" onclick="pickRoom('${c}')">${c}</button>`;
  }).join("");

  return floorHeader + `
  <section class="card" style="display:flex;flex-direction:column;gap:9px;border-color:var(--line-strong)">
    <div class="row between" style="align-items:flex-start">
      <div>
        <div class="sub">${esc(fl.name)} • ${doneN}/${fl.count}</div>
        <div class="walk-num">${code}</div>
      </div>
      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:5px;max-width:58%">
        <div class="row" style="gap:4px">
          <button class="btn-ghost ${state.pinRoom ? "pin-on" : ""}" onclick="togglePin()">${state.pinRoom ? "📌 مثبّتة" : "📌 ثبّت"}</button>
          <button class="btn-ghost" onclick="toggleMap()">${state.showMap ? "✖ الخريطة" : "🗺️ الخريطة"}</button>
        </div>
        <div class="row" style="justify-content:flex-end;gap:4px">${chips.join("")}</div>
      </div>
    </div>

    ${issue
      ? `<button class="walk-ok" style="background:var(--surface-3);color:var(--ink);border-color:var(--line)" onclick="walkAdvance('${code}')">⏭ التالي</button>`
      : `<button class="walk-ok" onclick="walkStamp('ok')">✓ سليمة</button>`}

    <div class="walk-grid">
      <button class="${r.locked ? "on-locked" : ""}" onclick="walkStamp('locked')">🔒 مقفلة</button>
      <button class="${r.heater && !r.basket ? "on-heater" : ""}" onclick="walkStamp('heater')">🔥 سخان</button>
      <button class="${r.basket ? "on-basket" : ""}" onclick="walkStamp('basket')">📥 بالسبت</button>
      <button class="${r.pest ? "on-pest" : ""}" onclick="walkStamp('pest')">🪲 بق / مبيد</button>
      <button class="${r.fault ? "on-fault" : ""}" onclick="walkStamp('fault')">🔧 عطل عام</button>
      <button onclick="walkSkip()">⏭ تخطي</button>
    </div>

    <div class="dots">${strip}</div>

    <div class="row" style="flex-wrap:nowrap">
      <input id="note-in" type="text" maxlength="140" placeholder="ملاحظة سريعة لغرفة ${code}..." onkeydown="if(event.key==='Enter') addNote('${code}')" />
      <button class="btn-fault" style="flex-shrink:0" onclick="addNote('${code}')">إضافة</button>
    </div>
    ${r.notes.length ? `<div style="display:flex;flex-direction:column;gap:4px">${r.notes.map(n => `<div class="note-row"><span class="nt">📝 ${esc(n.text)}</span><button class="btn-ghost" onclick="delNote('${code}',${n.id})">✖</button></div>`).join("")}</div>` : ""}

    <div class="row between">
      <button class="btn-ghost" onclick="walkPrev()">⬅ السابقة</button>
      <button class="btn-ghost" onclick="setView('wa')">📊 عرض الملخص ←</button>
    </div>
  </section>` + mapHtml;
}

function renderWa() {
  const s = computeStats();
  const txt = buildReport(state.waMode);
  const waHref = CFG.waPhone
    ? `https://wa.me/${CFG.waPhone}?text=${encodeURIComponent(txt)}`
    : `https://wa.me/?text=${encodeURIComponent(txt)}`;

  const analysisParts = [];
  if (s.totalIssues > 0) {
    analysisParts.push(`• توزيع البلاغات (${s.totalIssues}): سخانات <b>${s.heaterShare}%</b> • مبيدات <b>${s.pestShare}%</b> • أعطال عامة <b>${s.faultShare}%</b>`);
    if (s.topFloors.length) {
      analysisParts.push(`• أعلى تركّز: <b>${s.topFloors.map(b => `${b.floor.name} (${b.issueTotal})`).join("، ")}</b> — ${s.topFloorPct}% من البلاغات`);
    }
  } else {
    analysisParts.push("• لا توجد بلاغات نشطة مسجّلة حتى الآن.");
  }
  if (s.basketRate !== null) {
    analysisParts.push(`• نسبة تسليم السخانات بالسبت: <b>${s.basketRate}%</b> (${s.baskets.length} من ${s.totalHeatersSeen})`);
  }
  if (s.multiIssueRooms.length) {
    analysisParts.push(`• غرف بها أكثر من حالة: <b>${s.multiIssueRooms.map(x => `${x.code} (${x.labels})`).join("، ")}</b>`);
  }

  return `
  <div class="notice">بدون تخزين محلي — أرسل الرسالة على واتساب قبل إغلاق الصفحة</div>

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between">
      <span class="title">📊 الملخص والتحليل (${TOTAL_ROOMS} غرفة)</span>
      <label class="sub"><input type="checkbox" ${state.justiceShield ? "checked" : ""} onchange="setShield(this.checked)" /> 🛡️ درع العدالة</label>
    </div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">المُزار</div><div class="val" style="color:var(--fault)">${s.visited}/${TOTAL_ROOMS}</div><div class="mini">${s.coveragePct}% • مقفلة ${s.locked}</div></div>
      <div class="kpi"><div class="lbl">السلامة</div><div class="val" style="color:var(--ok)">${s.safetyPct === null ? "—" : s.safetyPct + "%"}</div><div class="mini">${s.safeCount}/${s.safetyDenom} غير مقفلة</div></div>
      <div class="kpi"><div class="lbl">سخان / بالسبت</div><div class="val" style="color:var(--heater)">${s.heaters.length} / ${s.baskets.length}</div><div class="mini">ملاحظات ${s.notesList.length}</div></div>
      <div class="kpi"><div class="lbl">مبيد / عطل</div><div class="val" style="color:var(--pest)">${s.pests.length} / ${s.faults.length}</div><div class="mini">المجموع ${s.totalIssues}</div></div>
    </div>

    <div class="analysis-box">${analysisParts.join("<br>")}</div>

    <div class="table-wrap"><table>
      <thead><tr><th>الدور</th><th>مُزار</th><th>مقفل</th><th>🔥 سخان</th><th>📥 سبت</th><th>🪲 مبيد</th><th>🔧 عطل</th></tr></thead>
      <tbody>
        ${FLOORS.map(f => {
          const b = s.byFloor[f.code];
          return `<tr><td><b>${f.name} (${f.short})</b></td><td>${b.visited}/${f.count}</td><td>${b.locked}</td><td style="color:${b.heaters.length ? "var(--heater)" : ""}">${b.heaters.length}</td><td>${b.baskets.length}</td><td style="color:${b.pests.length ? "var(--pest)" : ""}">${b.pests.length}</td><td style="color:${b.faults.length ? "var(--fault)" : ""}"><b>${b.faults.length}</b></td></tr>`;
        }).join("")}
      </tbody>
    </table></div>
  </section>

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <span class="title">📲 رسالة واتساب جاهزة</span>
    <div class="mode-bar">
      <button class="${state.waMode === "full" ? "on-ok" : ""}" onclick="setWaMode('full')">📊 الملخص التحليلي</button>
      <button class="${state.waMode === "worker" ? "on-ok" : ""}" onclick="setWaMode('worker')">👷 العامل (أردو)</button>
      <button class="${state.waMode === "heaters" ? "on-ok" : ""}" onclick="setWaMode('heaters')">🔥 السخانات فقط</button>
    </div>
    <pre id="wa-box" class="wa">${esc(txt)}</pre>
    <div class="grid-2">
      <button class="btn-ok" onclick="copyReport()">📋 نسخ الرسالة</button>
      <a class="btn-link btn-wa" href="${waHref}" target="_blank" rel="noopener noreferrer">📤 فتح واتساب مباشرة</a>
    </div>
  </section>

  <section class="card">
    <button class="btn-urg" style="width:100%" onclick="askReset()">🔄 تصفير الشاشة وبدء جولة جديدة</button>
  </section>
  `;
}

function renderModal() {
  const root = document.getElementById("modal-root");
  if (!showResetModal) { root.innerHTML = ""; return; }
  root.innerHTML = `<div class="overlay" onclick="if(event.target===this) closeReset()">
    <div class="modal">
      <div class="title" style="color:var(--urg)">تصفير الشاشة؟</div>
      <div class="sub" style="color:var(--ink)">تأكد أنك أرسلت الرسائل على واتساب أولاً لأن البيانات لا تُخزّن على الجهاز.</div>
      <div class="grid-2">
        <button class="btn-urg" onclick="doReset()">نعم، صفّر</button>
        <button onclick="closeReset()">إلغاء</button>
      </div>
    </div>
  </div>`;
}

function render() {
  renderTop();
  document.getElementById("app").innerHTML = state.view === "walk" ? renderWalk() : renderWa();
  renderModal();
}

window.setView = v => { state.view = v; render(); };
window.setFloor = fc => {
  state.floor = fc; walkSkipped.clear(); walkReview = false;
  const fl = FLOORS.find(f => f.code === fc);
  if (fl && FLOOR_BY_CODE[state.selRoom]?.code !== fc) {
    state.selRoom = walkNext(String(fl.start + fl.count - 1)) || String(fl.start);
  }
  buzz(6); render();
};
window.pickRoom = c => { if (VALID_CODES.has(c)) { state.selRoom = c; state.floor = FLOOR_BY_CODE[c].code; walkReview = true; buzz(6); render(); } };
window.toggleMap = () => { state.showMap = !state.showMap; render(); };
window.togglePin = () => { state.pinRoom = !state.pinRoom; notify(state.pinRoom ? "📌 الغرفة مثبّتة لإضافة أكثر من حالة" : "الانتقال التلقائي مفعّل"); render(); };
window.toggleTheme = () => { state.theme = state.theme === "dark" ? "light" : "dark"; document.documentElement.setAttribute("data-theme", state.theme); render(); };
window.setShield = v => { state.justiceShield = Boolean(v); render(); };
window.walkStamp = walkStamp; window.walkSkip = walkSkip; window.walkPrev = walkPrev;
window.walkAdvance = walkAdvance; window.walkNextFloor = walkNextFloor;
window.revisitLocked = () => {
  const fl = FLOORS.find(f => f.code === state.floor);
  const c = floorCodes(fl).find(x => state.rooms[x].locked);
  if (c) { state.selRoom = c; walkReview = true; render(); }
};
window.doUndo = doUndo;
window.setWaMode = m => { state.waMode = m; render(); };
window.copyReport = copyReport;
window.addNote = code => {
  const el = document.getElementById("note-in");
  if (!el || !el.value.trim()) return;
  pushUndo(`ملاحظة ${code}`);
  state.rooms[code].notes.push({ id: noteSeq++, text: el.value.trim().slice(0, 140) });
  el.value = ""; notify(`📝 حُفظت ملاحظة ${code}`, "ok", true); render();
};
window.delNote = (code, id) => {
  pushUndo(`حذف ملاحظة ${code}`);
  state.rooms[code].notes = state.rooms[code].notes.filter(n => n.id !== id);
  render();
};
window.askReset = () => { showResetModal = true; renderModal(); };
window.closeReset = () => { showResetModal = false; renderModal(); };
window.doReset = () => {
  const theme = state.theme;
  state = defaultState();
  state.theme = theme;
  walkSkipped.clear(); walkReview = false; undoStack = []; showResetModal = false;
  notify("🔄 تم تصفير الشاشة لجولة جديدة"); render();
};

render();
})();
</script>
</body>
</html>
"""

SAFE_CFG = json.dumps(APP_CFG, ensure_ascii=False).replace("</", "<\\/")
PAGE = HTML_APP.replace("__CFG_JSON__", SAFE_CFG)

if hasattr(st, "iframe"):
    st.iframe(PAGE, height=960)
else:
    components.html(PAGE, height=960, scrolling=True)