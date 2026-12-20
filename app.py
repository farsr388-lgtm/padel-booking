"""
سكن جامعة 3 — نسخة «مباشر للواتساب» (v22)
بدون تخزين محلي • بدون JSON • بدون سجل تراكمي • بدون تعقيد إحصائي
التركيز الكلي: امشِ ← المس مرة واحدة ← أرسل الإحصائية الحالية بالأرقام على واتساب

التشغيل:
    streamlit run sakan_rounds_v22_live.py

اختياري (.streamlit/secrets.toml):
    WHATSAPP_PHONE = "9665XXXXXXXX"
"""

import json
import re

import streamlit as st
import streamlit.components.v1 as components

# مصدر الحقيقة الواحد للسكن: 102 غرفة (دور M = 19 غرفة: 201–219)
FLOORS_DEF = (
    {"code": "6", "short": "د4", "name": "الدور الرابع", "urdu": "چوتھی منزل 4", "start": 601, "count": 19},
    {"code": "5", "short": "د3", "name": "الدور الثالث", "urdu": "تیسری منزل 3", "start": 501, "count": 19},
    {"code": "4", "short": "د2", "name": "الدور الثاني", "urdu": "دوسری منزل 2", "start": 401, "count": 19},
    {"code": "3", "short": "د1", "name": "الدور الأول",  "urdu": "پہلی منزل 1",  "start": 301, "count": 19},
    {"code": "2", "short": "M",  "name": "الدور M",      "urdu": "ایم فلور M",    "start": 201, "count": 19},
    {"code": "1", "short": "M2", "name": "الدور M2",     "urdu": "ایم ٹو فلور M2","start": 101, "count": 7},
)
assert sum(f["count"] for f in FLOORS_DEF) == 102


def _wa_phone() -> str:
    try:
        raw = str(st.secrets.get("WHATSAPP_PHONE", "")).strip()
    except Exception:
        raw = ""
    return re.sub(r"\D", "", raw)


st.set_page_config(
    page_title="جولات سكن جامعة 3",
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
<title>سكن جامعة 3 — مباشر</title>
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
    --spray: #38bdf8;
    --spray-bg: rgba(56, 189, 248, 0.18);
    --bedbug: #e879f9;
    --bedbug-bg: rgba(232, 121, 249, 0.18);
    --adj: #818cf8;
    --adj-bg: rgba(129, 140, 248, 0.14);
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
    --spray: #0369a1;
    --spray-bg: rgba(14, 165, 233, 0.14);
    --bedbug: #a21caf;
    --bedbug-bg: rgba(192, 38, 211, 0.12);
    --adj: #4338ca;
    --adj-bg: rgba(79, 70, 229, 0.10);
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
  .btn-spray { background: var(--spray); color: #082f49; border-color: var(--spray); }
  .btn-urg { background: var(--urg-bg); color: var(--urg); border-color: var(--urg); }
  .btn-ghost { background: transparent; border-color: var(--line); color: var(--muted); padding: 5px 9px; font-size: 11px; }
  .tab-btn { min-height: 44px; font-size: 14px; font-weight: 900; border-radius: 12px; background: var(--surface-2); color: var(--muted); }
  .tab-btn.active { background: var(--ok); color: #022c22; border-color: var(--ok); }

  .pill {
    display: inline-flex; align-items: center; gap: 3px;
    border-radius: 999px; padding: 2px 8px; font-size: 11px; font-weight: 800;
    border: 1px solid var(--line); background: var(--surface-2); color: var(--muted);
  }
  .p-ok { color: var(--ok); border-color: var(--ok); background: var(--ok-bg); }
  .p-heater { color: var(--heater); border-color: var(--heater); background: var(--heater-bg); }
  .p-spray { color: var(--spray); border-color: var(--spray); background: var(--spray-bg); }
  .p-bedbug { color: var(--bedbug); border-color: var(--bedbug); background: var(--bedbug-bg); }
  .p-adj { color: var(--adj); border-color: var(--adj); background: var(--adj-bg); }
  .p-urg { color: var(--urg); border-color: var(--urg); background: var(--urg-bg); }

  .floor-bar { display: grid; grid-template-columns: repeat(6, minmax(0,1fr)); gap: 4px; }
  .floor-btn { padding: 7px 2px; flex-direction: column; gap: 1px; font-size: 12px; }
  .floor-btn.active { border: 2px solid var(--ok); background: var(--ok-bg); color: var(--ink); }
  .floor-btn .cnt { font-size: 9px; color: var(--muted); font-weight: 700; }
  .progress { height: 7px; border-radius: 999px; background: var(--surface-3); overflow: hidden; margin-top: 6px; }
  .progress > span { display: block; height: 100%; background: var(--ok); transition: width 180ms ease; }

  .walk-num { font-size: 68px; font-weight: 900; line-height: 1; letter-spacing: 1px; }
  .walk-ok { width: 100%; min-height: 84px; font-size: 25px; border-radius: 18px; background: var(--ok); color: #022c22; border: 2px solid var(--ok); font-weight: 900; }
  .walk-grid { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 6px; }
  .walk-grid button { min-height: 62px; font-size: 14px; border-radius: 14px; }
  .on-ok { background: var(--ok-bg); border: 2px solid var(--ok); color: var(--ok); }
  .on-locked { background: var(--locked-bg); border: 2px dashed var(--locked); color: var(--ok); }
  .on-heater { background: var(--heater-bg); border: 2px solid var(--heater); color: var(--heater); }
  .on-basket { background: var(--basket-bg); border: 2px solid var(--basket); color: var(--basket); }
  .on-spray { background: var(--spray-bg); border: 2px solid var(--spray); color: var(--spray); }
  .on-bedbug { background: var(--bedbug-bg); border: 2px solid var(--bedbug); color: var(--bedbug); }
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
  .rm.st-spray { background: var(--spray-bg); border-color: var(--spray); border-width: 2px; }
  .rm.st-bedbug { background: var(--bedbug-bg); border-color: var(--bedbug); border-width: 2px; }
  .rm.st-adj { background: var(--adj-bg); border-color: var(--adj); border-style: dashed; }
  .rm.st-sel { box-shadow: 0 0 0 2.5px var(--ink); }

  .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 6px; }
  @media (max-width: 500px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
  .kpi { background: var(--surface-2); border: 1px solid var(--line); border-radius: 12px; padding: 8px 6px; text-align: center; }
  .kpi .lbl { font-size: 10px; color: var(--muted); font-weight: 700; }
  .kpi .val { font-size: 19px; font-weight: 900; line-height: 1.2; }
  .kpi .mini { font-size: 10px; color: var(--muted); font-weight: 700; }

  .mode-bar { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 6px; }
  .mode-bar button { min-height: 44px; font-size: 12px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 11px; min-width: 420px; }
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
const TOTAL_ROOMS = FLOORS.reduce((a, f) => a + f.count, 0); // 102
const VALID_CODES = new Set();
const FLOOR_BY_CODE = {};
const floorCodes = fl => Array.from({ length: fl.count }, (_, i) => String(fl.start + i));

FLOORS.forEach(f => {
  floorCodes(f).forEach(c => { VALID_CODES.add(c); FLOOR_BY_CODE[c] = f; });
});

const BB_STAGE_AR = ["—", "رُصد (يحتاج دواء)", "جرعة 1 (إعادة +14ي)", "إعادة / تأكيد"];
const BB_URDU = ["", "کھٹمل کی دوا درکار ہے", "پہلی دوا ہو گئی (14 دن بعد چیک)", "دوبارہ دوا / تصدیق باقی"];

// =============================================================================
// 1. حالة الذاكرة المؤقتة (صفر تخزين محلي — الرسالة على واتساب هي الأرشيف)
// =============================================================================
function blankRoom(code, floor) {
  return {
    code, floor,
    visited: false, okClear: false, locked: false,
    heater: false, basket: false,
    spray: false, sprayDone: false,
    bedbug: false, bedbugStage: 0, bedbugDueAt: null,
    notes: [] // [{ id, text }]
  };
}

function defaultState() {
  const rooms = {};
  FLOORS.forEach(f => floorCodes(f).forEach(c => { rooms[c] = blankRoom(c, f.code); }));
  return {
    theme: "dark",
    view: "walk",       // walk | wa
    floor: "2",         // M (201–219 = 19 غرفة)
    selRoom: "201",
    showMap: false,
    pinRoom: false,     // عند التفعيل تبقى على نفس الغرفة لإضافة أكثر من حالة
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
// 2. الحسابات الحية للرسالة واللوحة
// =============================================================================
function adjacentRooms(code) {
  const fl = FLOOR_BY_CODE[code];
  if (!fl) return [];
  const n = Number(code), out = [];
  if (n - 1 >= fl.start) out.push(String(n - 1));
  if (n + 1 < fl.start + fl.count) out.push(String(n + 1));
  return out;
}

const isVisited = r => Boolean(r.visited);
const hasActiveIssue = r => Boolean((r.heater && !r.basket) || (r.spray && !r.sprayDone) || (r.bedbug && r.bedbugStage > 0));

function computeStats() {
  const s = {
    visited: 0, locked: 0, safeCount: 0, safetyDenom: 0,
    heaters: [], baskets: [], sprays: [], spraysDone: [],
    bedbugs: [], bbDose: 0, bbFollow: 0,
    lockedList: [], unvisited: [], notesList: [],
    adjRisk: new Set(), byFloor: {}
  };
  FLOORS.forEach(f => {
    s.byFloor[f.code] = { floor: f, visited: 0, locked: 0, heaters: [], baskets: [], sprays: [], bedbugs: [] };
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
    if (r.heater && !r.basket) { s.heaters.push(c); bf.heaters.push(c); }
    if (r.basket) { s.baskets.push(c); bf.baskets.push(c); }
    if (r.spray && !r.sprayDone) { s.sprays.push(c); bf.sprays.push(c); }
    if (r.sprayDone) s.spraysDone.push(c);
    if (r.bedbug && r.bedbugStage > 0) {
      s.bedbugs.push(c); bf.bedbugs.push(c);
      if (r.bedbugStage === 1) s.bbDose++; else s.bbFollow++;
      adjacentRooms(c).forEach(adj => { if (!state.rooms[adj].bedbug) s.adjRisk.add(adj); });
    }
    r.notes.forEach(n => s.notesList.push({ code: c, text: n.text }));
  });

  s.coveragePct = Math.round((s.visited / TOTAL_ROOMS) * 1000) / 10;
  s.safetyPct = s.safetyDenom > 0 ? Math.round((s.safeCount / s.safetyDenom) * 1000) / 10 : null;
  return s;
}

// =============================================================================
// 3. تنفيذ الإجراءات والتنقل (مع إصلاح السخان/السبت والتثبيت)
// =============================================================================
function applyAction(code, act, opts = {}) {
  const r = state.rooms[code];
  if (!r) return false;

  if (act === "heater" && !r.heater && state.justiceShield && ((r.bedbug && r.bedbugStage > 0) || (r.spray && !r.sprayDone))) {
    buzz(25);
    notify(`🛡️ غرفة ${code} فيها بلاغ مبيد/بق — درع العدالة منع السخان`, "warn");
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
    else { r.basket = false; } // إصلاح: إلغاء السخان يلغي السبت تلقائياً
  } else if (act === "basket") {
    r.basket = !r.basket;
    if (r.basket) { r.heater = true; r.okClear = false; r.locked = false; }
  } else if (act === "spray") {
    if (!r.spray) { r.spray = true; r.sprayDone = false; r.okClear = false; }
    else if (!r.sprayDone) { r.sprayDone = true; }
    else { r.spray = false; r.sprayDone = false; }
  } else if (act === "bedbug") {
    if (!r.bedbug) {
      r.bedbug = true; r.bedbugStage = 1; r.okClear = false; r.bedbugDueAt = null;
    } else if (r.bedbugStage === 1) {
      r.bedbugStage = 2; r.bedbugDueAt = Date.now() + 14 * 86400000;
    } else if (r.bedbugStage === 2) {
      r.bedbugStage = 3; r.bedbugDueAt = null;
    } else {
      r.bedbug = false; r.bedbugStage = 0; r.bedbugDueAt = null;
    }
  }

  r.visited = Boolean(r.okClear || r.locked || r.heater || r.basket || r.spray || r.bedbug);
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
    (act === "basket" && r.basket)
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
  const i = FLOORS.findIndex(f => f.code === state.floor);
  const nf = FLOORS[i + 1];
  if (!nf) { state.view = "wa"; state.waMode = "full"; render(); return; }
  setFloor(nf.code);
}

// =============================================================================
// 4. بناء رسائل واتساب (الإحصائية الحالية الكاملة بالأرقام داخل الرسالة)
// =============================================================================
function buildReport(mode) {
  const s = computeStats();
  const now = Date.now();
  const stamp = `${fmtGregDate(now)} — ${fmtGregTime(now)}`;

  if (mode === "worker") {
    const lines = [
      "السلام عليكم 🌹",
      `🏢 سكن جامعة 3 | یونیورسٹی ہاسٹل 3`,
      `📅 ${stamp}`,
      `📊 بق: ${s.bedbugs.length} | مبيد عام: ${s.sprays.length}`,
      "────────────────────"
    ];
    if (s.bedbugs.length) {
      lines.push("🪲 *دواء البق (کھٹمل کی دوا — أولوية):*");
      s.bedbugs.forEach(c => {
        const r = state.rooms[c], fm = FLOOR_BY_CODE[c];
        const due = r.bedbugDueAt ? ` | إعادة: ${fmtGregDate(r.bedbugDueAt)}` : "";
        lines.push(`• غرفة ${c} (${fm.urdu}): ${BB_STAGE_AR[r.bedbugStage]} (${BB_URDU[r.bedbugStage]})${due} — ✅ | ❌`);
      });
    }
    if (s.sprays.length) {
      lines.push("", "💨 *رش مبيد عام (کیڑے مار سپرے):*");
      s.sprays.forEach(c => {
        lines.push(`• غرفة ${c} (${FLOOR_BY_CODE[c].urdu}): سپرے / دوائی — ✅ | ❌`);
      });
    }
    if (s.adjRisk.size) {
      lines.push("", `🛡️ فحص مجاور للبق (${s.adjRisk.size}): ${compressRanges(Array.from(s.adjRisk))}`);
    }
    if (!s.bedbugs.length && !s.sprays.length) {
      lines.push("✅ لا توجد طلبات مبيد أو بق حالياً.");
    }
    lines.push("", "📲 رد برقم الغرفة + ✅ عند الانتهاء");
    return lines.join("\n");
  }

  if (mode === "heaters") {
    const lines = [
      `🔥 السخانات والمتابعة — سكن جامعة 3`,
      `📅 ${stamp}`,
      `• سخانات غير مسلّمة: ${s.heaters.length} | بالسبت: ${s.baskets.length}`,
      `• مقفلة: ${s.locked} | لم تُفحص: ${s.unvisited.length}`,
      "────────────────────"
    ];
    FLOORS.forEach(f => {
      const bf = s.byFloor[f.code];
      if (bf.heaters.length) lines.push(`• ${f.name} — سخان (${bf.heaters.length}): ${compressRanges(bf.heaters)}`);
      if (bf.baskets.length) lines.push(`• ${f.name} — بالسبت (${bf.baskets.length}): ${compressRanges(bf.baskets)}`);
    });
    if (s.lockedList.length) lines.push(`🔒 مقفلة (${s.locked}): ${compressRanges(s.lockedList)}`);
    if (s.unvisited.length && s.unvisited.length <= 25) lines.push(`👀 لم تُفحص (${s.unvisited.length}): ${compressRanges(s.unvisited)}`);
    else if (s.unvisited.length) lines.push(`👀 لم تُفحص: ${s.unvisited.length} غرفة`);
    if (!s.heaters.length && !s.baskets.length && !s.lockedList.length) lines.push("✅ لا سخانات أو غرف مقفلة.");
    return lines.join("\n");
  }

  // التقرير الرئيسي: الإحصائية الحالية الكاملة بالأرقام
  const lines = [
    "السلام عليكم 🌹",
    `📊 *التقرير الحالي بالأرقام — سكن جامعة 3*`,
    `📅 ${stamp}`,
    "────────────────────",
    `• المفحوص: *${s.visited}/${TOTAL_ROOMS}* (${s.coveragePct}%) | لم يُفحص: ${s.unvisited.length}`,
    `• مقفلة: ${s.locked} | السلامة (غير المقفلة): *${s.safetyPct === null ? "—" : s.safetyPct + "%"}* (${s.safeCount}/${s.safetyDenom})`,
    `• سخانات غير مسلّمة: *${s.heaters.length}* | بالسبت: *${s.baskets.length}*`,
    `• مبيد عام مفتوح: *${s.sprays.length}* (تم الرش: ${s.spraysDone.length})`,
    `• بق نشط: *${s.bedbugs.length}* (جرعة: ${s.bbDose} | متابعة: ${s.bbFollow}) | وقائي مجاور: ${s.adjRisk.size}`,
    `• ملاحظات: *${s.notesList.length}*`,
    "────────────────────"
  ];

  if (s.heaters.length) {
    lines.push(`🔥 *سخانات غير مسلّمة (${s.heaters.length}):*`);
    FLOORS.forEach(f => {
      const hs = s.byFloor[f.code].heaters;
      if (hs.length) lines.push(`  • ${f.short}: ${compressRanges(hs)}`);
    });
  }
  if (s.baskets.length) lines.push(`📥 *بالسبت (${s.baskets.length}):* ${compressRanges(s.baskets)}`);
  if (s.sprays.length) lines.push(`💨 *مبيد عام (${s.sprays.length}):* ${compressRanges(s.sprays)}`);
  if (s.bedbugs.length) {
    lines.push(`🪲 *دواء البق (${s.bedbugs.length}):*`);
    s.bedbugs.forEach(c => {
      const r = state.rooms[c];
      const due = r.bedbugDueAt ? ` | إعادة: ${fmtGregDate(r.bedbugDueAt)}` : "";
      lines.push(`  • ${c}: ${BB_STAGE_AR[r.bedbugStage]}${due}`);
    });
  }
  if (s.adjRisk.size) lines.push(`🛡️ *مجاور للبق — وقائي (${s.adjRisk.size}):* ${compressRanges(Array.from(s.adjRisk))}`);
  if (s.notesList.length) {
    lines.push(`📝 *الملاحظات (${s.notesList.length}):*`);
    s.notesList.forEach(n => lines.push(`  • ${n.code}: ${n.text}`));
  }
  if (s.lockedList.length) lines.push(`🔒 *مقفلة (${s.locked}):* ${compressRanges(s.lockedList)}`);

  lines.push("────────────────────", "*الأدوار (مُزار | مقفل | سخان | مبيد | بق):*");
  FLOORS.forEach(f => {
    const b = s.byFloor[f.code];
    lines.push(`• ${f.short}: ${b.visited}/${f.count} | ${b.locked} | ${b.heaters.length} | ${b.sprays.length} | ${b.bedbugs.length}`);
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
      <div class="row" style="gap:5px">
        <span class="title">⚡ سكن جامعة 3</span>
        <span class="pill p-spray">${s.visited}/${TOTAL_ROOMS}</span>
        ${s.bedbugs.length ? `<span class="pill p-bedbug">🪲${s.bedbugs.length}</span>` : ""}
        ${s.heaters.length ? `<span class="pill p-heater">🔥${s.heaters.length}</span>` : ""}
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
  <section class="card" style="padding:8px">
    <div class="floor-bar">
      ${FLOORS.map(f => {
        const b = s.byFloor[f.code];
        const tag = (b.bedbugs.length ? `🪲${b.bedbugs.length}` : "") + (b.heaters.length ? `🔥${b.heaters.length}` : "");
        return `<button class="floor-btn ${f.code === state.floor ? "active" : ""}" onclick="setFloor('${f.code}')">${f.short}<span class="cnt">${b.visited}/${f.count}${tag ? ` ${tag}` : ""}</span></button>`;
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
          const adj = s.adjRisk.has(c);
          let cls = "";
          if (r.bedbug && r.bedbugStage > 0) cls = "st-bedbug";
          else if (r.spray && !r.sprayDone) cls = "st-spray";
          else if (r.heater && !r.basket) cls = "st-heater";
          else if (r.basket) cls = "st-basket";
          else if (r.locked) cls = "st-locked";
          else if (r.okClear) cls = "st-ok";
          else if (adj) cls = "st-adj";
          if (c === state.selRoom) cls += " st-sel";
          const tag = [
            r.bedbug && r.bedbugStage > 0 ? `🪲${r.bedbugStage}` : "",
            r.spray && !r.sprayDone ? "💨" : r.sprayDone ? "💧" : "",
            r.heater && !r.basket ? "🔥" : r.basket ? "📥" : "",
            r.locked ? "🔒" : (r.okClear && !hasActiveIssue(r) ? "✓" : ""),
            r.notes.length ? "📝" : "",
            adj && !r.bedbug ? "وقائي" : ""
          ].filter(Boolean).join(" ");
          return `<button class="rm ${cls}" onclick="pickRoom('${c}')">${c}<span class="tag">${tag || "—"}</span></button>`;
        }).join("")}
      </div>
    </section>`;
  }

  if (complete) {
    const lockedHere = codes.filter(c => state.rooms[c].locked);
    return floorHeader + `
    <section class="card" style="display:flex;flex-direction:column;gap:9px;border-color:var(--ok)">
      <div class="title" style="font-size:18px">✅ اكتمل ${esc(fl.name)}</div>
      <div class="row">
        <span class="pill p-heater">🔥 سخان ${bf.heaters.length}</span>
        <span class="pill p-spray">💨 مبيد ${bf.sprays.length}</span>
        <span class="pill p-bedbug">🪲 بق ${bf.bedbugs.length}</span>
        <span class="pill">🔒 مقفلة ${lockedHere.length}</span>
      </div>
      <button class="walk-ok" onclick="walkNextFloor()">${FLOORS.findIndex(f => f.code === state.floor) < FLOORS.length - 1 ? "الدور التالي ▶" : "📲 شوف الإحصائية والرسالة"}</button>
      <div class="grid-2">
        <button onclick="toggleMap()">${state.showMap ? "إخفاء الخريطة" : "🗺️ عرض الخريطة"}</button>
        ${lockedHere.length ? `<button onclick="revisitLocked()">🔒 ارجع للمقفلة (${lockedHere.length})</button>` : `<button onclick="walkPrev()">⬅ راجع غرفة</button>`}
      </div>
    </section>` + mapHtml;
  }

  const code = state.selRoom, r = state.rooms[code];
  const issue = hasActiveIssue(r);
  const chips = [];
  if (s.adjRisk.has(code)) chips.push(`<span class="pill p-adj">🛡️ مجاورة لبق — افحص بدقة</span>`);
  if (r.bedbug && r.bedbugStage > 0) chips.push(`<span class="pill p-bedbug">${BB_STAGE_AR[r.bedbugStage]}</span>`);
  if (r.spray && !r.sprayDone) chips.push(`<span class="pill p-spray">💨 مبيد مفتوح</span>`);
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

  const sprayLbl = !r.spray ? "💨 مبيد" : !r.sprayDone ? "💧 تم الرش" : "إغلاق المبيد";
  const bugLbl = !r.bedbug ? "🪲 بق" : r.bedbugStage === 1 ? "💊 جرعة 1" : r.bedbugStage === 2 ? "🔁 إعادة" : "✅ إغلاق البق";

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
      <button class="${r.spray ? "on-spray" : ""}" onclick="walkStamp('spray')">${sprayLbl}</button>
      <button class="${r.bedbug ? "on-bedbug" : ""}" onclick="walkStamp('bedbug')">${bugLbl}</button>
      <button onclick="walkSkip()">⏭ تخطي</button>
    </div>

    <div class="dots">${strip}</div>

    <div class="row" style="flex-wrap:nowrap">
      <input id="note-in" type="text" maxlength="140" placeholder="ملاحظة سريعة لغرفة ${code}..." onkeydown="if(event.key==='Enter') addNote('${code}')" />
      <button class="btn-spray" style="flex-shrink:0" onclick="addNote('${code}')">إضافة</button>
    </div>
    ${r.notes.length ? `<div style="display:flex;flex-direction:column;gap:4px">${r.notes.map(n => `<div class="note-row"><span class="nt">📝 ${esc(n.text)}</span><button class="btn-ghost" onclick="delNote('${code}',${n.id})">✖</button></div>`).join("")}</div>` : ""}

    <div class="row between">
      <button class="btn-ghost" onclick="walkPrev()">⬅ السابقة</button>
      <button class="btn-ghost" onclick="setView('wa')">📊 عرض الأرقام ←</button>
    </div>
  </section>` + mapHtml;
}

function renderWa() {
  const s = computeStats();
  const txt = buildReport(state.waMode);
  const waHref = CFG.waPhone
    ? `https://wa.me/${CFG.waPhone}?text=${encodeURIComponent(txt)}`
    : `https://wa.me/?text=${encodeURIComponent(txt)}`;

  return `
  <div class="notice">بدون تخزين محلي — أرسل الرسالة على واتساب قبل إغلاق الصفحة لتبقى الإحصائية محفوظة عندك</div>

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between">
      <span class="title">📊 الإحصائية الحالية (102 غرفة)</span>
      <label class="sub"><input type="checkbox" ${state.justiceShield ? "checked" : ""} onchange="setShield(this.checked)" /> 🛡️ درع العدالة</label>
    </div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">المُزار</div><div class="val" style="color:var(--spray)">${s.visited}/102</div><div class="mini">${s.coveragePct}% • مقفلة ${s.locked}</div></div>
      <div class="kpi"><div class="lbl">السلامة</div><div class="val" style="color:var(--ok)">${s.safetyPct === null ? "—" : s.safetyPct + "%"}</div><div class="mini">${s.safeCount}/${s.safetyDenom} غير مقفلة</div></div>
      <div class="kpi"><div class="lbl">سخان / بالسبت</div><div class="val" style="color:var(--heater)">${s.heaters.length} / ${s.baskets.length}</div><div class="mini">ملاحظات ${s.notesList.length}</div></div>
      <div class="kpi"><div class="lbl">مبيد / بق</div><div class="val" style="color:var(--bedbug)">${s.sprays.length} / ${s.bedbugs.length}</div><div class="mini">وقائي ${s.adjRisk.size}</div></div>
    </div>

    <div class="table-wrap"><table>
      <thead><tr><th>الدور</th><th>مُزار</th><th>مقفل</th><th>🔥 سخان</th><th>💨 مبيد</th><th>🪲 بق</th></tr></thead>
      <tbody>
        ${FLOORS.map(f => {
          const b = s.byFloor[f.code];
          return `<tr><td><b>${f.name} (${f.short})</b></td><td>${b.visited}/${f.count}</td><td>${b.locked}</td><td style="color:${b.heaters.length ? "var(--heater)" : ""}">${b.heaters.length}</td><td style="color:${b.sprays.length ? "var(--spray)" : ""}">${b.sprays.length}</td><td style="color:${b.bedbugs.length ? "var(--bedbug)" : ""}"><b>${b.bedbugs.length}</b></td></tr>`;
        }).join("")}
      </tbody>
    </table></div>
  </section>

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <span class="title">📲 رسالة واتساب جاهزة</span>
    <div class="mode-bar">
      <button class="${state.waMode === "full" ? "on-ok" : ""}" onclick="setWaMode('full')">📊 الإحصائية كاملة</button>
      <button class="${state.waMode === "worker" ? "on-ok" : ""}" onclick="setWaMode('worker')">👷 العامل (عربي/أوردو)</button>
      <button class="${state.waMode === "heaters" ? "on-ok" : ""}" onclick="setWaMode('heaters')">🔥 السخانات والمقفلة</button>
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
      <div class="sub" style="color:var(--ink)">تأكد أنك أرسلت رسالة واتساب أولاً لأن البيانات لا تُخزّن على الجهاز.</div>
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

// تصدير الدوال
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