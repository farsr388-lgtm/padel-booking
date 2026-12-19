"""
سكن جامعة 3 — دفتر الجولات السريع (v20 «المشي»)
محلي 100% (بدون كود سحابي • بدون NFC • بدون تسجيل دخول • بدون تنظيف أو مالية)
التركيز الكلي: أمشي ← ألمس مرة واحدة لكل غرفة ← أرسل تقارير واتساب (102 غرفة • سخانات • مبيدات • دواء بق)
الجديد في v20: وضع «المشي» (غرفة واحدة كبيرة وزر ✓ ضخم وينتقل للتالية تلقائياً)، إصلاح عدّ التغطية، تقرير «للمتابعة»، تنبيه النسخ الاحتياطي.
بياناتك القديمة (v19) تُحمَّل كما هي: مفتاح الحفظ لم يتغير.

التشغيل:
    streamlit run sakan_rounds_v20.py

اختياري (.streamlit/secrets.toml) لتوجيه واتساب مباشرة إلى رقم محدد:
    WHATSAPP_PHONE = "9665XXXXXXXX"
"""

import json
import re

import streamlit as st
import streamlit.components.v1 as components

# ------------------------------------------------------------------------------
# مصدر الحقيقة الواحد للسكن: 102 غرفة (دور M = 19 غرفة: 201–219)
# ------------------------------------------------------------------------------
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
    page_title="جولات سكن جامعة 3 (v20)",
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
<title>سكن جامعة 3 — دفتر الجولات v20</title>
<style>
  :root {
    --bg: #070c16;
    --surface: #0f172a;
    --surface-2: #162033;
    --surface-3: #1e293b;
    --line: rgba(148, 163, 184, 0.20);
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
    --heater-bg: rgba(245, 158, 11, 0.17);
    --spray: #38bdf8;
    --spray-bg: rgba(56, 189, 248, 0.17);
    --bedbug: #e879f9;
    --bedbug-bg: rgba(232, 121, 249, 0.17);
    --adj: #818cf8;
    --adj-bg: rgba(129, 140, 248, 0.12);
    --urg: #fb7185;
    --urg-bg: rgba(251, 113, 133, 0.15);
    --radius: 15px;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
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
    --locked-bg: rgba(5, 150, 105, 0.19);
    --basket: #0f766e;
    --basket-bg: rgba(20, 184, 166, 0.17);
    --heater: #b45309;
    --heater-bg: rgba(245, 158, 11, 0.17);
    --spray: #0369a1;
    --spray-bg: rgba(14, 165, 233, 0.15);
    --bedbug: #a21caf;
    --bedbug-bg: rgba(192, 38, 211, 0.13);
    --adj: #4338ca;
    --adj-bg: rgba(79, 70, 229, 0.10);
    --urg: #be123c;
    --urg-bg: rgba(225, 29, 72, 0.12);
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0; padding: 0 0 88px 0;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Arabic", "Segoe UI", "Tahoma", "Cairo", sans-serif;
    background: var(--bg); color: var(--ink);
    line-height: 1.45; overflow-x: hidden;
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
  }
  .wrap { max-width: 900px; margin: 0 auto; padding: 8px 9px 18px; display: flex; flex-direction: column; gap: 8px; }
  .card { background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius); padding: 10px 11px; }
  .row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .between { justify-content: space-between; }
  .title { font-size: 15px; font-weight: 900; margin: 0; }
  .sub { font-size: 11px; color: var(--muted); font-weight: 700; }

  button, a.btn-link {
    font-family: inherit; cursor: pointer; color: var(--ink);
    background: var(--surface-2); border: 1px solid var(--line);
    border-radius: 12px; padding: 8px 10px; font-size: 12px; font-weight: 800;
    text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 4px;
    transition: transform 90ms var(--ease), background 120ms var(--ease), border-color 120ms var(--ease);
  }
  button:active, a.btn-link:active { transform: scale(0.95); }
  button:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn-ok { background: var(--ok); color: #022c22; border-color: var(--ok); }
  .btn-spray { background: var(--spray); color: #082f49; border-color: var(--spray); }
  .btn-heater { background: var(--heater); color: #451a03; border-color: var(--heater); }
  .btn-bedbug { background: var(--bedbug); color: #2e0238; border-color: var(--bedbug); }
  .btn-wa { background: #25D366; color: #022c22; border-color: #25D366; font-weight: 900; }
  .btn-urg { background: var(--urg-bg); color: var(--urg); border-color: var(--urg); }
  .btn-ghost { background: transparent; border-color: var(--line); color: var(--muted); padding: 5px 8px; font-size: 11px; }

  .pill {
    display: inline-flex; align-items: center; gap: 4px;
    border-radius: 999px; padding: 2px 8px; font-size: 10px; font-weight: 800;
    border: 1px solid var(--line); background: var(--surface-2); color: var(--muted);
  }
  .p-ok { color: var(--ok); border-color: var(--ok); background: var(--ok-bg); }
  .p-heater { color: var(--heater); border-color: var(--heater); background: var(--heater-bg); }
  .p-spray { color: var(--spray); border-color: var(--spray); background: var(--spray-bg); }
  .p-bedbug { color: var(--bedbug); border-color: var(--bedbug); background: var(--bedbug-bg); }
  .p-urg { color: var(--urg); border-color: var(--urg); background: var(--urg-bg); }

  /* 4 أرقام حاسمة */
  .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 5px; }
  @media (max-width: 520px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
  .kpi { background: var(--surface-2); border: 1px solid var(--line); border-radius: 12px; padding: 6px 6px; text-align: center; }
  .kpi .lbl { font-size: 10px; color: var(--muted); font-weight: 700; }
  .kpi .val { font-size: 17px; font-weight: 900; line-height: 1.2; }
  .kpi .mini { font-size: 9px; color: var(--muted); font-weight: 700; }

  /* شريط الأدوار الستة */
  .floor-bar { display: grid; grid-template-columns: repeat(6, minmax(0,1fr)); gap: 4px; }
  .floor-btn { padding: 7px 2px; flex-direction: column; gap: 1px; font-size: 12px; }
  .floor-btn.active { border: 2px solid var(--ok); background: var(--ok-bg); color: var(--ink); }
  .floor-btn .cnt { font-size: 9px; color: var(--muted); font-weight: 700; }
  .progress { height: 6px; border-radius: 999px; background: var(--surface-3); overflow: hidden; margin-top: 6px; }
  .progress > span { display: block; height: 100%; background: var(--ok); transition: width 180ms var(--ease); }

  /* شريط الختم السريع (حط وامشي بضغطة واحدة!) */
  .stamp-bar { display: grid; grid-template-columns: repeat(7, minmax(0,1fr)); gap: 4px; }
  @media (max-width: 560px) { .stamp-bar { grid-template-columns: repeat(4, minmax(0,1fr)); } }
  .stamp-btn { padding: 8px 2px; flex-direction: column; gap: 1px; font-size: 10px; border-radius: 11px; }
  .stamp-btn .ico { font-size: 14px; line-height: 1.1; }
  .stamp-btn.active { border-width: 2px; box-shadow: 0 0 0 1px var(--ink) inset; }
  .stamp-inspect.active { border-color: var(--ink); background: var(--surface-3); color: var(--ink); }
  .stamp-ok.active { border-color: var(--ok); background: var(--ok-bg); color: var(--ok); }
  .stamp-locked.active { border-color: var(--locked); background: var(--locked-bg); color: var(--ok); border-style: dashed; }
  .stamp-heater.active { border-color: var(--heater); background: var(--heater-bg); color: var(--heater); }
  .stamp-basket.active { border-color: var(--basket); background: var(--basket-bg); color: var(--basket); }
  .stamp-spray.active { border-color: var(--spray); background: var(--spray-bg); color: var(--spray); }
  .stamp-bedbug.active { border-color: var(--bedbug); background: var(--bedbug-bg); color: var(--bedbug); }

  /* شبكة الإبهام ذات 5 أعمدة — لون + أيقونة + نمط حد */
  .room-grid { display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 5px; }
  .rm {
    min-height: 54px; padding: 7px 2px; border-radius: 12px;
    flex-direction: column; gap: 2px;
    border: 1.5px solid var(--line); background: var(--surface-2);
    font-size: 14px; font-weight: 900;
  }
  .rm .tag { font-size: 9px; font-weight: 800; line-height: 1.1; opacity: 0.95; }
  .rm.st-ok { background: var(--ok-bg); border-color: var(--ok); border-style: solid; }
  .rm.st-locked { background: var(--locked-bg); border-color: var(--locked); border-style: dashed; }
  .rm.st-basket { background: var(--basket-bg); border-color: var(--basket); border-style: solid; }
  .rm.st-heater { background: var(--heater-bg); border-color: var(--heater); border-width: 2px; }
  .rm.st-spray { background: var(--spray-bg); border-color: var(--spray); border-width: 2px; }
  .rm.st-bedbug { background: var(--bedbug-bg); border-color: var(--bedbug); border-width: 2.5px; }
  .rm.st-adj { background: var(--adj-bg); border-color: var(--adj); border-style: dashed; }
  .rm.st-sel { box-shadow: 0 0 0 2.5px var(--ink); }

  .act-4 { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 5px; }
  @media (max-width: 460px) { .act-4 { grid-template-columns: repeat(2, minmax(0,1fr)); } }
  .on-ok { background: var(--ok-bg); border: 2px solid var(--ok); color: var(--ok); }
  .on-locked { background: var(--locked-bg); border: 2px dashed var(--locked); color: var(--ok); }
  .on-heater { background: var(--heater-bg); border: 2px solid var(--heater); color: var(--heater); }
  .on-basket { background: var(--basket-bg); border: 2px solid var(--basket); color: var(--basket); }
  .on-spray { background: var(--spray-bg); border: 2px solid var(--spray); color: var(--spray); }
  .on-bedbug { background: var(--bedbug-bg); border: 2px solid var(--bedbug); color: var(--bedbug); }

  /* الشريط السفلي (3 تبويبات فقط) */
  .bottom-nav {
    position: fixed; bottom: 0; left: 0; right: 0; z-index: 40;
    background: var(--surface); border-top: 1px solid var(--line);
    padding: 6px 8px calc(6px + env(safe-area-inset-bottom));
    display: flex; justify-content: center;
  }
  .bottom-inner { width: 100%; max-width: 900px; display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 6px; }
  .nav-btn {
    border: 1px solid transparent; background: transparent; color: var(--muted);
    padding: 7px 4px; border-radius: 12px; font-size: 12px; font-weight: 800;
    flex-direction: column; gap: 1px;
  }
  .nav-btn.active { background: var(--ok-bg); border-color: rgba(16,185,129,.45); color: var(--ink); }

  input[type="text"], input[type="number"], textarea, select {
    width: 100%; font-family: inherit; font-size: 12px; font-weight: 700;
    background: var(--surface-2); color: var(--ink);
    border: 1px solid var(--line); border-radius: 11px; padding: 8px 10px;
  }
  input[type="checkbox"] { accent-color: var(--ok); width: 16px; height: 16px; vertical-align: middle; }
  pre.wa {
    margin: 0; background: var(--bg); border: 1px solid var(--line);
    border-radius: 12px; padding: 11px; font-family: inherit; font-size: 12px;
    white-space: pre-wrap; line-height: 1.72; max-height: 310px; overflow-y: auto;
  }
  .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 7px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 7px; }
  @media (max-width: 580px) { .grid-2, .grid-3 { grid-template-columns: 1fr; } }

  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 11px; min-width: 500px; }
  th, td { border: 1px solid var(--line); padding: 6px 6px; text-align: center; }
  th { background: var(--surface-2); font-weight: 900; }
  td:first-child, th:first-child { text-align: right; }

  .toast-bar {
    position: fixed; bottom: 84px; left: 50%; transform: translateX(-50%); z-index: 70;
    max-width: 94vw; min-width: 240px; background: var(--surface-2);
    border: 1.5px solid var(--ok); border-radius: 14px; padding: 8px 12px;
    font-size: 12px; font-weight: 800; display: flex; align-items: center; justify-content: space-between; gap: 10px;
    box-shadow: 0 10px 26px rgba(0,0,0,.38);
  }
  .toast-bar.warn { border-color: var(--heater); }
  .toast-bar.err { border-color: var(--urg); }
  .overlay {
    position: fixed; inset: 0; z-index: 60; background: rgba(2,6,23,.78);
    display: flex; align-items: center; justify-content: center; padding: 14px;
  }
  .modal {
    width: 100%; max-width: 420px; background: var(--surface);
    border: 1.5px solid var(--heater); border-radius: 18px; padding: 15px;
    display: flex; flex-direction: column; gap: 10px;
  }
  .check-row {
    width: 100%; justify-content: flex-start; text-align: right;
    padding: 9px 10px; background: var(--surface-2); border: 1px solid var(--line);
  }
  .check-row.ok { border-color: var(--ok); background: var(--ok-bg); }
  .walk-num { font-size: 72px; font-weight: 900; line-height: 1; letter-spacing: 1px; }
  .walk-ok { width: 100%; min-height: 96px; font-size: 26px; border-radius: 22px; background: var(--ok); color: #022c22; border: 2px solid var(--ok); }
  .walk-grid { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 7px; }
  .walk-grid button { min-height: 66px; font-size: 14px; border-radius: 16px; }
  .dots { display: flex; gap: 6px; justify-content: center; align-items: center; }
  .dot { min-width: 38px; height: 28px; border-radius: 9px; font-size: 11px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; border: 1.5px solid var(--line); background: var(--surface-2); }
  .dot.cur { border-color: var(--ink); box-shadow: 0 0 0 2px var(--ink) inset; }
  .dot.d-ok { background: var(--ok-bg); border-color: var(--ok); }
  .dot.d-bad { background: var(--heater-bg); border-color: var(--heater); }
  .dot.d-lock { background: var(--locked-bg); border-style: dashed; border-color: var(--locked); }
  .hidden { display: none !important; }
  .sep { height: 1px; background: var(--line); margin: 2px 0; }
</style>
</head>
<body>

<div id="toast-root"></div>
<div id="modal-root"></div>
<main id="app" class="wrap"></main>
<nav class="bottom-nav">
  <div id="nav-inner" class="bottom-inner"></div>
</nav>
<input id="json-in" type="file" accept=".json,application/json" class="hidden" />

<script>
(() => {
"use strict";

// -----------------------------------------------------------------------------
// 0. الثوابت: مصدر الحقيقة الواحد (102 غرفة — دور M = 19 غرفة: 201–219)
// -----------------------------------------------------------------------------
const CFG = __CFG_JSON__;
const FLOORS = CFG.floors;
const TOTAL_ROOMS = FLOORS.reduce((a, f) => a + f.count, 0); // 102
const VALID_CODES = new Set();
const FLOOR_BY_CODE = {};
FLOORS.forEach(f => {
  for (let i = 0; i < f.count; i++) {
    const c = String(f.start + i);
    VALID_CODES.add(c);
    FLOOR_BY_CODE[c] = f;
  }
});

const STORE_KEY = "sakan_u3_lite_v19";
const BB_STAGE_AR = ["—", "رُصد (يحتاج دواء)", "جرعة 1 (إعادة +14ي)", "إعادة / تأكيد"];
const BB_URDU = ["", "کھٹمل کی دوا درکار ہے", "پہلی دوا ہو گئی (14 دن بعد چیک)", "دوبارہ دوا / تصدیق باقی"];

// -----------------------------------------------------------------------------
// 1. نموذج البيانات (سريع، محلي، بدون تنظيف، بدون مالية، بدون NFC)
// -----------------------------------------------------------------------------
function blankRoom(code, floor) {
  return {
    code, floor,
    visited: false,
    okClear: false,     // فُحص ولا يوجد سخان/مبيد/بق
    locked: false,      // مقفلة (تُحسب تغطية، لا سلامة)
    heater: false,      // سخان نشط
    basket: false,      // سلّم السخان في السبت
    spray: false,       // مبيد عام
    sprayDone: false,   // تم رش المبيد العام
    bedbug: false,      // بق
    bedbugStage: 0,     // 0=لا | 1=رُصد | 2=جرعة 1 (+14ي) | 3=إعادة/تأكيد
    bedbugDueAt: null,
    checkedAt: null,
    notes: []           // [{ text, at }]
  };
}

function blankChronic() {
  return {
    clearCount: 0,
    heaterCount: 0,
    basketCount: 0,
    sprayCount: 0,
    bedbugCount: 0,
    bedbugHistory: []
  };
}

function defaultState() {
  const rooms = {}, chronic = {};
  FLOORS.forEach(f => {
    for (let i = 0; i < f.count; i++) {
      const c = String(f.start + i);
      rooms[c] = blankRoom(c, f.code);
      chronic[c] = blankChronic();
    }
  });
  return {
    ver: 20,
    theme: "dark",
    view: "walk",         // walk | round | stats | wa
    lastBackupAt: null,
    floor: "2",           // يبدأ بـ M (201–219 = 19 غرفة)
    selRoom: "201",
    lastVisited: null,
    stampMode: "inspect", // inspect | ok | locked | heater | basket | spray | bedbug
    hideHours: 24,        // 0 | 24 | 48 | 72
    showAdjacent: true,
    justiceShield: true,
    haptics: true,
    paperSecPerRoom: 25,  // تقدير مرجعي للورقة قابل للتعديل للقياس
    roundNum: 1,
    roundStartedAt: Date.now(),
    timing: { samplesSec: [], lastTapAt: null },
    roundHistory: [],     // [{ round, endedAt, visited, heaters, baskets, sprays, bedbugs, issues, avgSec }]
    waMode: "pest",       // pest | heaters | floor | todo | admin
    sentArchive: [],      // [{ at, mode, text }]
    rooms,
    chronic
  };
}

function safeParse(txt) {
  return JSON.parse(txt, (k, v) => (k === "__proto__" || k === "constructor" || k === "prototype") ? undefined : v);
}

function normalizeState(raw) {
  const out = defaultState();
  if (!raw || typeof raw !== "object") return out;
  out.theme = raw.theme === "light" ? "light" : "dark";
  out.view = ["walk", "round", "stats", "wa"].includes(raw.view) ? raw.view : "walk";
  out.lastBackupAt = Number(raw.lastBackupAt) || null;
  out.floor = FLOORS.some(f => f.code === String(raw.floor)) ? String(raw.floor) : "2";
  out.selRoom = VALID_CODES.has(String(raw.selRoom)) ? String(raw.selRoom) : "201";
  out.lastVisited = VALID_CODES.has(String(raw.lastVisited)) ? String(raw.lastVisited) : null;
  out.stampMode = ["inspect", "ok", "locked", "heater", "basket", "spray", "bedbug"].includes(raw.stampMode) ? raw.stampMode : "inspect";
  out.hideHours = [0, 24, 48, 72].includes(Number(raw.hideHours)) ? Number(raw.hideHours) : 24;
  out.showAdjacent = raw.showAdjacent !== false;
  out.justiceShield = raw.justiceShield !== false;
  out.haptics = raw.haptics !== false;
  out.paperSecPerRoom = Math.max(3, Math.min(300, Number(raw.paperSecPerRoom) || 25));
  out.roundNum = Math.max(1, Number(raw.roundNum) || 1);
  out.roundStartedAt = Number(raw.roundStartedAt) || Date.now();
  out.waMode = ["pest", "heaters", "floor", "todo", "admin"].includes(raw.waMode) ? raw.waMode : "pest";
  if (raw.timing && Array.isArray(raw.timing.samplesSec)) {
    out.timing.samplesSec = raw.timing.samplesSec.filter(x => Number.isFinite(x) && x > 0 && x < 600).slice(-250);
  }
  if (Array.isArray(raw.roundHistory)) out.roundHistory = raw.roundHistory.slice(-40);
  if (Array.isArray(raw.sentArchive)) out.sentArchive = raw.sentArchive.slice(0, 40);

  if (raw.rooms && typeof raw.rooms === "object") {
    VALID_CODES.forEach(c => {
      const r = raw.rooms[c];
      if (!r || typeof r !== "object") return;
      const d = out.rooms[c];
      d.visited = Boolean(r.visited);
      d.okClear = Boolean(r.okClear);
      d.locked = Boolean(r.locked);
      d.heater = Boolean(r.heater);
      d.basket = Boolean(r.basket);
      d.spray = Boolean(r.spray);
      d.sprayDone = Boolean(r.sprayDone);
      d.bedbug = Boolean(r.bedbug);
      d.bedbugStage = [0, 1, 2, 3].includes(Number(r.bedbugStage)) ? Number(r.bedbugStage) : (d.bedbug ? 1 : 0);
      d.bedbugDueAt = Number(r.bedbugDueAt) || null;
      d.checkedAt = Number(r.checkedAt) || null;
      if (Array.isArray(r.notes)) {
        d.notes = r.notes.slice(-15).map(n =>
          typeof n === "string" ? { text: n.slice(0, 140), at: Date.now() } :
          { text: String(n?.text || "").slice(0, 140), at: Number(n?.at) || Date.now() }
        );
      }
    });
  }
  if (raw.chronic && typeof raw.chronic === "object") {
    VALID_CODES.forEach(c => {
      const ch = raw.chronic[c];
      if (!ch || typeof ch !== "object") return;
      const d = out.chronic[c];
      d.clearCount = Math.max(0, Number(ch.clearCount) || 0);
      d.heaterCount = Math.max(0, Number(ch.heaterCount) || 0);
      d.basketCount = Math.max(0, Number(ch.basketCount) || 0);
      d.sprayCount = Math.max(0, Number(ch.sprayCount) || 0);
      d.bedbugCount = Math.max(0, Number(ch.bedbugCount) || 0);
      d.bedbugHistory = Array.isArray(ch.bedbugHistory) ? ch.bedbugHistory.map(Number).filter(Number.isFinite).slice(-20) : [];
    });
  }
  return out;
}

function loadState() {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    return raw ? normalizeState(safeParse(raw)) : defaultState();
  } catch (e) {
    return defaultState();
  }
}

let state = loadState();
document.documentElement.setAttribute("data-theme", state.theme);

// لمنع اختفاء الزر تحت إبهامك أثناء الختم السريع: تبقى الغرف الملموسة في الجلسة الحالية ظاهرة حتى تغيّر الدور أو تضغط «طي المنتهي»
let holdVisible = new Set();
let undoStack = [];
let modalState = null;
let toastTimer = null;

const clone = o => { try { return structuredClone(o); } catch (e) { return JSON.parse(JSON.stringify(o)); } };
const save = () => { try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) {} };
const buzz = (ms = 10) => { if (state.haptics && navigator.vibrate) try { navigator.vibrate(ms); } catch (e) {} };
const esc = v => String(v ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");

function pushUndo(label) {
  undoStack.push({ label, snap: clone({ rooms: state.rooms, chronic: state.chronic, lastVisited: state.lastVisited, timing: state.timing, selRoom: state.selRoom, floor: state.floor }) });
  if (undoStack.length > 25) undoStack.shift();
}
function doUndo() {
  const prev = undoStack.pop();
  if (!prev) { notify("لا خطوة سابقة للتراجع", "warn"); return; }
  state.rooms = prev.snap.rooms;
  state.chronic = prev.snap.chronic;
  state.lastVisited = prev.snap.lastVisited;
  state.timing = prev.snap.timing;
  if (VALID_CODES.has(prev.snap.selRoom)) { state.selRoom = prev.snap.selRoom; state.floor = FLOOR_BY_CODE[prev.snap.selRoom].code; }
  walkReview = true;
  save();
  notify(`↩️ تم التراجع: ${prev.label}`);
  render();
}

function notify(msg, kind = "ok", withUndo = false) {
  const root = document.getElementById("toast-root");
  if (!root) return;
  clearTimeout(toastTimer);
  const cls = kind === "warn" ? "toast-bar warn" : kind === "err" ? "toast-bar err" : "toast-bar";
  root.innerHTML = `<div class="${cls}"><span>${esc(msg)}</span>${withUndo ? `<button id="undo-t" class="btn-ghost" style="color:var(--ok);border-color:var(--ok)">↩️ تراجع</button>` : ""}</div>`;
  if (withUndo) document.getElementById("undo-t").onclick = doUndo;
  toastTimer = setTimeout(() => { if (root) root.innerHTML = ""; }, 3000);
}

function recordTapTime() {
  const now = Date.now();
  if (state.timing.lastTapAt) {
    const dt = (now - state.timing.lastTapAt) / 1000;
    if (dt >= 0.8 && dt <= 180) {
      state.timing.samplesSec.push(Math.round(dt * 10) / 10);
      if (state.timing.samplesSec.length > 250) state.timing.samplesSec.shift();
    }
  }
  state.timing.lastTapAt = now;
}

// -----------------------------------------------------------------------------
// 2. الحسابات والأمانة الإحصائية (102 غرفة • باريتو • الانحدار للمتوسط)
// -----------------------------------------------------------------------------
function adjacentRooms(code) {
  const fl = FLOOR_BY_CODE[code];
  if (!fl) return [];
  const n = Number(code), out = [];
  if (n - 1 >= fl.start) out.push(String(n - 1));
  if (n + 1 < fl.start + fl.count) out.push(String(n + 1));
  return out;
}

function isVisited(r) {
  // v20: «مُزار» = لمسته في هذه الجولة فقط. المبيد/البق المفتوح من جولة سابقة لا يُحسب تغطية.
  return r.visited;
}
function hasActiveIssue(r) {
  return (r.heater && !r.basket) || (r.spray && !r.sprayDone) || (r.bedbug && r.bedbugStage > 0);
}
function isDoneWithin(r, hours) {
  if (!hours || !r.checkedAt) return false;
  if ((Date.now() - r.checkedAt) / 3600000 > hours) return false;
  return !hasActiveIssue(r) && (r.okClear || r.locked || r.basket);
}
function chronicTotal(c) {
  const ch = state.chronic[c];
  return ch.heaterCount + ch.sprayCount + ch.bedbugCount;
}

function computeStats() {
  const now = Date.now();
  let visited = 0, locked = 0, heaterActive = 0, basketDone = 0;
  let sprayNeed = 0, sprayDone = 0;
  let bedbugActive = 0, bedbugNeedDose = 0, bedbugFollowUp = 0, bedbugDueNow = 0;
  const adjacentRisk = new Set();
  const byFloor = {}, floorHeaters = {}, floorSprays = {}, floorBedbugs = {};

  FLOORS.forEach(f => {
    byFloor[f.code] = { floor: f, visited: 0, locked: 0, heaterActive: 0, basketDone: 0, sprayNeed: 0, sprayDone: 0, bedbugActive: 0, adjCount: 0 };
    floorHeaters[f.code] = [];
    floorSprays[f.code] = [];
    floorBedbugs[f.code] = [];
  });

  VALID_CODES.forEach(c => {
    const r = state.rooms[c], bf = byFloor[r.floor];
    if (isVisited(r)) { visited++; bf.visited++; }
    if (r.locked) { locked++; bf.locked++; }
    if (r.heater && !r.basket) { heaterActive++; bf.heaterActive++; floorHeaters[r.floor].push(c); }
    if (r.basket) { basketDone++; bf.basketDone++; }
    if (r.spray && !r.sprayDone) { sprayNeed++; bf.sprayNeed++; floorSprays[r.floor].push(c); }
    if (r.sprayDone) { sprayDone++; bf.sprayDone++; }
    if (r.bedbug && r.bedbugStage > 0) {
      bedbugActive++; bf.bedbugActive++; floorBedbugs[r.floor].push(c);
      if (r.bedbugStage === 1) bedbugNeedDose++;
      else bedbugFollowUp++;
      if (r.bedbugDueAt && now >= r.bedbugDueAt) bedbugDueNow++;
      adjacentRooms(c).forEach(adj => { if (!state.rooms[adj].bedbug) adjacentRisk.add(adj); });
    }
  });
  adjacentRisk.forEach(c => { byFloor[state.rooms[c].floor].adjCount++; });

  // المقفلة تُحسب في التغطية (÷102) ولا تدخل في نسبة السلامة
  const safetyDenom = Array.from(VALID_CODES).filter(c => isVisited(state.rooms[c]) && !state.rooms[c].locked).length;
  const safeCount = Array.from(VALID_CODES).filter(c => isVisited(state.rooms[c]) && !state.rooms[c].locked && !hasActiveIssue(state.rooms[c])).length;
  const coveragePct = Math.round((visited / TOTAL_ROOMS) * 1000) / 10;
  const safetyPct = safetyDenom > 0 ? Math.round((safeCount / safetyDenom) * 1000) / 10 : null;

  // بؤر باريتو + قانون الأعداد الصغيرة (n < 5)
  const hotspots = [];
  FLOORS.forEach(f => {
    if (floorBedbugs[f.code].length >= 2) hotspots.push({ label: "بق", floor: f.name, rooms: floorBedbugs[f.code], small: floorBedbugs[f.code].length < 5, sev: 9 });
    if (floorHeaters[f.code].length >= 2) hotspots.push({ label: "سخانات", floor: f.name, rooms: floorHeaters[f.code], small: floorHeaters[f.code].length < 5, sev: 8 });
    if (floorSprays[f.code].length >= 2) hotspots.push({ label: "مبيدات", floor: f.name, rooms: floorSprays[f.code], small: floorSprays[f.code].length < 5, sev: 6 });
  });
  hotspots.sort((a, b) => (b.sev * b.rooms.length) - (a.sev * a.rooms.length));

  // الانحدار نحو المتوسط (مقارنة آخر 4 جولات)
  const totalIssues = heaterActive + sprayNeed + bedbugActive;
  const hist = state.roundHistory || [];
  let regAlert = "";
  if (hist.length >= 2) {
    const prevAvg = hist.slice(-4).reduce((s, h) => s + (h.issues || 0), 0) / Math.min(4, hist.length);
    if (prevAvg >= 1 && totalIssues >= prevAvg * 2.2) {
      regAlert = `قفزة شاذة (${totalIssues} حالة مقابل متوسط ${prevAvg.toFixed(1)} لآخر ${Math.min(4, hist.length)} جولات) — تحقق قبل التعميم.`;
    }
  }

  // قياس السرعة الحي مقارنة بتقدير الورقة
  const samp = state.timing.samplesSec;
  const avgSec = samp.length ? samp.reduce((a, b) => a + b, 0) / samp.length : null;
  const estFullMin = avgSec ? (avgSec * TOTAL_ROOMS) / 60 : null;
  const paperFullMin = (state.paperSecPerRoom * TOTAL_ROOMS) / 60;
  const savedPct = avgSec ? Math.round(((state.paperSecPerRoom - avgSec) / state.paperSecPerRoom) * 100) : null;

  return {
    visited, locked, heaterActive, basketDone, sprayNeed, sprayDone,
    bedbugActive, bedbugNeedDose, bedbugFollowUp, bedbugDueNow,
    adjacentRisk, byFloor, floorHeaters, floorSprays, floorBedbugs,
    safetyDenom, safeCount, coveragePct, safetyPct,
    hotspots, totalIssues, regAlert, avgSec, estFullMin, paperFullMin, savedPct
  };
}

// -----------------------------------------------------------------------------
// 3. تنفيذ الإجراء السريع على الغرفة (ختم بضغطة واحدة أو تعديل مباشر)
// -----------------------------------------------------------------------------
function applyAction(code, act, opts = {}) {
  const r = state.rooms[code], ch = state.chronic[code];
  if (!r || !ch) return false;
  const now = Date.now();

  // درع العدالة (Poka-Yoke): يمنع مخالفة سخان على غرفة فيها بق/مبيد نشط لم يُعالج
  if (act === "heater" && !r.heater && state.justiceShield && ((r.bedbug && r.bedbugStage > 0) || (r.spray && !r.sprayDone))) {
    buzz(25);
    notify(`🛡️ غرفة ${code} بها بلاغ مبيد/بق مفتوح — درع العدالة منع تسجيل السخان`, "warn");
    return false;
  }
  // منع إخفاء مشكلة مفتوحة بختم "سليمة" بالخطأ أثناء المشي السريع
  if (act === "ok" && !r.okClear && hasActiveIssue(r)) {
    buzz(20);
    notify(`⚠️ غرفة ${code} فيها حالة مفتوحة (سخان/مبيد/بق) — عالجها أو أغلقها أولاً`, "warn");
    return false;
  }

  pushUndo(`${code} (${act})`);
  recordTapTime();
  buzz(10);
  holdVisible.add(code);
  r.visited = true;
  r.checkedAt = now;

  if (act === "ok") {
    r.okClear = !r.okClear; r.locked = false;
    if (r.okClear) { ch.clearCount++; notify(`✅ ${code} سليمة`, "ok", true); }
    else notify(`أُلغيت علامة السليم ${code}`, "ok", true);
  } else if (act === "locked") {
    r.locked = !r.locked;
    if (r.locked) { r.okClear = false; notify(`🔒 ${code} مقفلة`, "ok", true); }
    else notify(`أُلغي القفل ${code}`, "ok", true);
  } else if (act === "heater") {
    r.heater = !r.heater; r.locked = false;
    if (r.heater) { r.okClear = false; r.basket = false; ch.heaterCount++; notify(`🔥 سخان في ${code} (×${ch.heaterCount})`, "warn", true); }
    else notify(`أُزيل السخان ${code}`, "ok", true);
  } else if (act === "basket") {
    r.basket = !r.basket;
    if (r.basket) { r.heater = true; r.okClear = false; r.locked = false; ch.basketCount++; notify(`📥 ${code} سلّم السخان بالسبت`, "ok", true); }
    else notify(`أُلغي السبت ${code}`, "ok", true);
  } else if (act === "spray") {
    if (!r.spray) { r.spray = true; r.sprayDone = false; r.okClear = false; ch.sprayCount++; notify(`💨 ${code} مبيد عام (×${ch.sprayCount})`, "ok", true); }
    else if (!r.sprayDone) { r.sprayDone = true; notify(`💧 تم رش ${code}`, "ok", true); }
    else { r.spray = false; r.sprayDone = false; notify(`أُغلق مبيد ${code}`, "ok", true); }
  } else if (act === "bedbug") {
    if (!r.bedbug) {
      r.bedbug = true; r.bedbugStage = 1; r.okClear = false; r.bedbugDueAt = null;
      ch.bedbugCount++;
      ch.bedbugHistory = (ch.bedbugHistory || []).filter(ts => (now - ts) <= 60 * 86400000);
      ch.bedbugHistory.push(now);
      notify(`🪲 بق في ${code} — افحص: ${adjacentRooms(code).join("، ")}`, "warn", true);
    } else if (r.bedbugStage === 1) {
      r.bedbugStage = 2; r.bedbugDueAt = now + 14 * 86400000;
      notify(`💊 ${code}: جرعة 1 (إعادة بعد 14ي)`, "ok", true);
    } else if (r.bedbugStage === 2) {
      r.bedbugStage = 3; r.bedbugDueAt = null;
      notify(`🔁 ${code}: مرحلة إعادة/تأكيد`, "warn", true);
    } else {
      r.bedbug = false; r.bedbugStage = 0; r.bedbugDueAt = null;
      notify(`✅ أُغلق بق ${code} (العدّاد محفوظ ×${ch.bedbugCount})`, "ok", true);
    }
  }

  // v20: «مُزار» تُحسب فقط إذا بقي على الغرفة ختم من هذه الجولة (إلغاء الختم يلغي الزيارة)
  r.visited = Boolean(r.okClear || r.locked || r.heater || r.basket || act === "spray" || act === "bedbug");
  state.lastVisited = code;
  save();
  if (!opts.silent) render();
  return true;
}

function tapRoom(code) {
  if (!VALID_CODES.has(code)) return;
  state.selRoom = code;
  if (state.stampMode === "inspect") {
    buzz(6);
    render();
  } else {
    applyAction(code, state.stampMode);
  }
}

function jumpNearest() {
  const fl = FLOOR_BY_CODE[state.selRoom] || FLOORS.find(f => f.code === state.floor);
  const anchor = Number(state.lastVisited || state.selRoom || fl.start);
  const cands = [];
  for (let i = 0; i < fl.count; i++) {
    const c = String(fl.start + i);
    if (!isVisited(state.rooms[c])) cands.push(c);
  }
  if (!cands.length) { notify(`🎉 أتممت جميع غرف ${fl.name}!`); return; }
  cands.sort((a, b) => Math.abs(Number(a) - anchor) - Math.abs(Number(b) - anchor));
  state.selRoom = cands[0];
  holdVisible.add(cands[0]);
  buzz(8); render();
}

// -----------------------------------------------------------------------------
// 3b. وضع «المشي» v20: غرفة واحدة كبيرة، لمسة واحدة، وينتقل للتالية تلقائياً
// -----------------------------------------------------------------------------
let walkSkipped = new Set();
let walkReview = false;   // true = أراجع غرفة سابقة (لا أنتقل تلقائياً لشاشة «اكتمل الدور»)
const floorCodes = fl => Array.from({ length: fl.count }, (_, i) => String(fl.start + i));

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
  save(); render();
}
function walkStamp(act) {
  const code = state.selRoom, r = state.rooms[code];
  if (!r) return;
  // في المشي الختم «تثبيت» لا «تبديل»: لمس سليمة على غرفة سليمة لا يلغيها
  const already = (act === "ok" && r.okClear) || (act === "locked" && r.locked) || (act === "heater" && r.heater) || (act === "basket" && r.basket);
  if (!already) { if (!applyAction(code, act, { silent: true })) return; }
  else { buzz(8); }
  walkAdvance(code);
}
function walkSkip() {
  const code = state.selRoom;
  walkSkipped.add(code);
  const nxt = walkNext(code);
  walkReview = false;
  if (nxt) state.selRoom = nxt;
  buzz(6); save(); render();
}
function walkPrev() {
  const fl = FLOOR_BY_CODE[state.selRoom] || FLOORS[0];
  const codes = floorCodes(fl), i = codes.indexOf(state.selRoom);
  state.selRoom = codes[(i - 1 + codes.length) % codes.length];
  walkReview = true; buzz(6); save(); render();
}
function walkNextFloor() {
  const i = FLOORS.findIndex(f => f.code === state.floor);
  const nf = FLOORS[i + 1];
  if (!nf) { state.view = "wa"; state.waMode = "admin"; save(); render(); notify("🎉 انتهت كل الأدوار — هذا ملخص الإدارة"); return; }
  setFloor(nf.code);
}
function walkRevisitLocked() {
  const fl = FLOORS.find(f => f.code === state.floor);
  const c = floorCodes(fl).find(x => state.rooms[x].locked);
  if (c) { state.selRoom = c; walkReview = true; save(); render(); }
}
function backupAgeDays() {
  if (!state.lastBackupAt) return null;
  return (Date.now() - state.lastBackupAt) / 86400000;
}
function backupPill() {
  const any = Array.from(VALID_CODES).some(c => state.rooms[c].checkedAt) || state.roundHistory.length;
  if (!any) return "";
  const d = backupAgeDays();
  if (d !== null && d < 3) return "";
  return `<button class="pill p-urg" onclick="setView('wa')">💾 ${d === null ? "لا نسخة احتياطية" : "آخر نسخة قبل " + Math.floor(d) + " أيام"}</button>`;
}

function renderWalk() {
  const st = computeStats();
  const fl = FLOORS.find(f => f.code === state.floor) || FLOORS[0];
  const codes = floorCodes(fl);
  if ((FLOOR_BY_CODE[state.selRoom] || {}).code !== fl.code) state.selRoom = walkNext(codes[codes.length - 1]) || codes[0];
  const doneN = codes.filter(c => isVisited(state.rooms[c])).length;
  const complete = doneN === fl.count && !walkReview;
  const bf = st.byFloor[fl.code];
  const remaining = TOTAL_ROOMS - st.visited;
  const eta = st.avgSec ? Math.max(1, Math.round(remaining * st.avgSec / 60)) : null;

  const head = `
  <section class="card" style="display:flex;flex-direction:column;gap:7px">
    <div class="row between">
      <div class="row">
        <span class="title">🚶 المشي</span>
        <span class="pill p-spray">جولة ${state.roundNum}</span>
        ${eta ? `<span class="pill p-ok">متبقي ≈ ${eta} د</span>` : ""}
        ${backupPill()}
      </div>
      <button class="btn-ghost" onclick="doUndo()" ${undoStack.length ? "" : "disabled"}>↩️ تراجع ${undoStack.length || ""}</button>
    </div>
    <div class="floor-bar">
      ${FLOORS.map(f => {
        const b = st.byFloor[f.code];
        const tag = (b.bedbugActive ? `🪲${b.bedbugActive}` : "") + (b.heaterActive ? `🔥${b.heaterActive}` : "");
        return `<button class="floor-btn ${f.code === state.floor ? "active" : ""}" onclick="setFloor('${f.code}')">${f.short}<span class="cnt">${b.visited}/${f.count}${tag ? ` ${tag}` : ""}</span></button>`;
      }).join("")}
    </div>
    <div class="progress"><span style="width:${Math.round((doneN / fl.count) * 100)}%"></span></div>
  </section>`;

  if (complete) {
    const lockedHere = codes.filter(c => state.rooms[c].locked);
    return head + `
    <section class="card" style="display:flex;flex-direction:column;gap:9px;border-color:var(--ok)">
      <div class="title" style="font-size:18px">✅ اكتمل ${esc(fl.name)}</div>
      <div class="row">
        <span class="pill p-heater">🔥 سخان ${bf.heaterActive}</span>
        <span class="pill p-spray">💨 مبيد ${bf.sprayNeed}</span>
        <span class="pill p-bedbug">🪲 بق ${bf.bedbugActive}</span>
        <span class="pill">🔒 مقفلة ${lockedHere.length}</span>
      </div>
      <button class="walk-ok" onclick="walkNextFloor()">${FLOORS.findIndex(f => f.code === state.floor) < FLOORS.length - 1 ? "الدور التالي ▶" : "🎉 ملخص الإدارة"}</button>
      <div class="grid-2">
        <button class="btn-wa" style="min-height:56px;border-radius:14px" onclick="goFloorReport()">📲 تقرير هذا الدور</button>
        ${lockedHere.length ? `<button style="min-height:56px;border-radius:14px" onclick="walkRevisitLocked()">🔒 عُد للمقفلة (${lockedHere.length})</button>` : `<button style="min-height:56px;border-radius:14px" onclick="walkPrev()">⬅ راجع غرفة</button>`}
      </div>
    </section>`;
  }

  const code = state.selRoom, r = state.rooms[code], ch = state.chronic[code];
  const issue = hasActiveIssue(r);
  const chips = [];
  if (ch.heaterCount) chips.push(`<span class="pill p-heater">🔥×${ch.heaterCount}</span>`);
  if (ch.sprayCount) chips.push(`<span class="pill p-spray">💨×${ch.sprayCount}</span>`);
  if (ch.bedbugCount) chips.push(`<span class="pill p-bedbug">🪲×${ch.bedbugCount}</span>`);
  if (chronicTotal(code) >= 3) chips.push(`<span class="pill p-urg">⚠️ غرفة متكررة</span>`);
  if (st.adjacentRisk.has(code)) chips.push(`<span class="pill" style="color:var(--adj);border-color:var(--adj)">🪲 مجاورة لغرفة بق — افحص بدقة</span>`);
  if (r.bedbug && r.bedbugStage > 0) chips.push(`<span class="pill p-bedbug">${BB_STAGE_AR[r.bedbugStage]}${r.bedbugDueAt && Date.now() >= r.bedbugDueAt ? " ⏰ حان موعد الإعادة" : ""}</span>`);
  if (r.spray && !r.sprayDone) chips.push(`<span class="pill p-spray">💨 مبيد مفتوح</span>`);
  if (r.heater && !r.basket) chips.push(`<span class="pill p-heater">🔥 سخان غير مسلّم</span>`);
  if (r.locked) chips.push(`<span class="pill">🔒 كانت مقفلة</span>`);
  if (r.okClear) chips.push(`<span class="pill p-ok">✓ فُحصت</span>`);

  const idx = codes.indexOf(code);
  const strip = codes.slice(Math.max(0, idx - 2), idx + 5).map(c => {
    const x = state.rooms[c];
    const cls = c === code ? "cur" : hasActiveIssue(x) ? "d-bad" : x.locked ? "d-lock" : isVisited(x) ? "d-ok" : "";
    return `<span class="dot ${cls}">${c}</span>`;
  }).join("");

  const sprayLbl = !r.spray ? "💨 مبيد" : !r.sprayDone ? "💧 تم الرش" : "إغلاق المبيد";
  const bugLbl = !r.bedbug ? "🪲 بق" : r.bedbugStage === 1 ? "💊 جرعة 1" : r.bedbugStage === 2 ? "🔁 إعادة" : "✅ إغلاق البق";

  return head + `
  <section class="card" style="display:flex;flex-direction:column;gap:10px;border-color:var(--line-strong)">
    <div class="row between" style="align-items:flex-start">
      <div><div class="sub">${esc(fl.name)} • ${doneN}/${fl.count}</div><div class="walk-num">${code}</div></div>
      <div class="row" style="justify-content:flex-end;max-width:62%">${chips.join("")}</div>
    </div>
    ${issue
      ? `<button class="walk-ok" style="background:var(--surface-3);color:var(--ink);border-color:var(--line)" onclick="walkAdvance('${code}')">⏭ الحالة مفتوحة — التالي</button>`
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
    <div class="row between">
      <button class="btn-ghost" onclick="walkPrev()">⬅ السابقة</button>
      <button class="btn-ghost" onclick="goDetails()">🗂️ ملاحظة / تفاصيل</button>
    </div>
  </section>`;
}

// -----------------------------------------------------------------------------
// 4. تقارير واتساب الجاهزة (مع بديل نسخ يعمل داخل Streamlit iframe على Safari!)
// -----------------------------------------------------------------------------
function buildReport(mode) {
  const st = computeStats();
  const fl = FLOORS.find(f => f.code === state.floor);

  if (mode === "pest") {
    const bb = [], sp = [];
    VALID_CODES.forEach(c => {
      const r = state.rooms[c], ch = state.chronic[c], fm = FLOOR_BY_CODE[c];
      if (r.bedbug && r.bedbugStage > 0) {
        const tag = ch.bedbugCount >= 2 ? `[بار بار ×${ch.bedbugCount}] ` : "";
        const due = r.bedbugDueAt ? ` | إعادة: ${new Date(r.bedbugDueAt).toLocaleDateString("ar-SA")}` : "";
        bb.push({ cnt: ch.bedbugCount, line: `• ${tag}🪲 غرفة ${c} (${fm.urdu}): ${BB_STAGE_AR[r.bedbugStage]} (${BB_URDU[r.bedbugStage]})${due} — ✅ نعم | ❌ لا` });
      }
      if (r.spray && !r.sprayDone) {
        const tag = ch.sprayCount >= 2 ? `[بار بار ×${ch.sprayCount}] ` : "";
        sp.push({ cnt: ch.sprayCount, line: `• ${tag}💨 غرفة ${c} (${fm.urdu}): مبيد عام (سپرے / دوائی) — ✅ نعم | ❌ لا` });
      }
    });
    bb.sort((a, b) => b.cnt - a.cnt);
    sp.sort((a, b) => b.cnt - a.cnt);
    const lines = [
      "السلام عليكم 🌹",
      `🏢 سكن جامعة 3 | یونیورسٹی ہاسٹل 3 — الجولة ${state.roundNum}`,
      `📊 غرف دواء البق: ${bb.length} | غرف المبيد العام: ${sp.length}`,
      "────────────────────"
    ];
    if (bb.length) { lines.push("🪲 *دواء البق (کھٹمل کی دوا — أولوية عالية):*"); bb.forEach(x => lines.push(x.line)); }
    if (sp.length) { lines.push("", "💨 *رش المبيد العام (کیڑے مار سپرے):*"); sp.forEach(x => lines.push(x.line)); }
    if (st.adjacentRisk.size) lines.push("", `🛡️ فحص وقائي للمجاور للبق (${st.adjacentRisk.size} غرفة): ${Array.from(st.adjacentRisk).sort().join("، ")}`);
    if (!bb.length && !sp.length) lines.push("✅ لا توجد غرف تحتاج مبيد أو دواء بق حالياً.");
    return lines.join("\n");
  }

  if (mode === "heaters") {
    const lines = [
      `🔥 السخانات والسبت — سكن جامعة 3 (الجولة ${state.roundNum})`,
      `• غير مسلّم: ${st.heaterActive} | تأكد بالسبت: ${st.basketDone}`,
      "────────────────────"
    ];
    let any = false;
    FLOORS.forEach(f => {
      const hs = st.floorHeaters[f.code];
      if (hs.length) {
        any = true;
        lines.push(`• ${f.name} (${hs.length}): ${hs.map(c => state.chronic[c].heaterCount >= 2 ? `${c}×${state.chronic[c].heaterCount}` : c).join("، ")}`);
      }
    });
    if (!any) lines.push("✅ لا سخانات غير مسلّمة في هذه الجولة.");
    return lines.join("\n");
  }

  if (mode === "floor") {
    const list = [];
    for (let i = 0; i < fl.count; i++) {
      const c = String(fl.start + i), r = state.rooms[c], parts = [];
      if (r.heater && !r.basket) parts.push("🔥 سخان");
      if (r.bedbug && r.bedbugStage > 0) parts.push(`🪲 بق (${BB_STAGE_AR[r.bedbugStage]})`);
      if (r.spray && !r.sprayDone) parts.push("💨 مبيد عام");
      if (parts.length) list.push(`• غرفة ${c}: ${parts.join(" + ")}`);
    }
    return [`📋 ${fl.name} فقط (مصفّاة):`, ...(list.length ? list : ["✅ لا ملاحظات مفتوحة في هذا الدور."])].join("\n");
  }

  if (mode === "todo") {
    const lines = [`🔁 للمتابعة — سكن جامعة 3 (الجولة ${state.roundNum})`, "────────────────────"];
    let any = false;
    FLOORS.forEach(f => {
      const codes = floorCodes(f);
      const un = codes.filter(c => !isVisited(state.rooms[c]));
      const lk = codes.filter(c => state.rooms[c].locked);
      if (un.length || lk.length) {
        any = true;
        lines.push(`• ${f.name}:` + (un.length ? ` لم تُفحص ${un.length}${un.length <= 12 ? " (" + un.join("، ") + ")" : ""}` : "") + (lk.length ? ` | مقفلة ${lk.length} (${lk.join("، ")})` : ""));
      }
    });
    if (!any) lines.push("✅ كل الغرف فُحصت ولا مقفلة.");
    return lines.join("\n");
  }

  const lines = [
    `📊 ملخص الجولة ${state.roundNum} — سكن جامعة 3`,
    `• التغطية الفعلية: ${st.visited}/${TOTAL_ROOMS} (${st.coveragePct}%) | مقفلة: ${st.locked}`,
    `• السلامة (المفحوصة غير المقفلة): ${st.safetyPct === null ? "لم يكتمل" : st.safetyPct + "%"} (${st.safeCount}/${st.safetyDenom})`,
    `• السخانات: غير مسلّم ${st.heaterActive} | بالسبت ${st.basketDone}`,
    `• المبيدات: عام يحتاج رش ${st.sprayNeed} (تم ${st.sprayDone})`,
    `• دواء البق: ${st.bedbugActive} غرفة (جرعة: ${st.bedbugNeedDose} | متابعة: ${st.bedbugFollowUp} | مستحق الآن: ${st.bedbugDueNow})`,
    `• مجاورة للبق (وقائي): ${st.adjacentRisk.size}`,
    st.hotspots.length ? `• بؤر باريتو: ${st.hotspots.map(h => `${h.floor} (${h.label}: n=${h.rooms.length}${h.small ? " عينة صغيرة" : ""})`).join(" • ")}` : `• بؤر باريتو: لا يوجد`,
    st.avgSec ? `• سرعة الفحص الحي: ${st.avgSec.toFixed(1)} ث/غرفة` : `• سرعة الفحص: تُقاس بعد نقرتين`,
    `• الأدوار (مُزار | سخان | مبيد | بق):`
  ];
  FLOORS.forEach(f => {
    const b = st.byFloor[f.code];
    lines.push(`  - ${f.short}: ${b.visited}/${f.count} | ${b.heaterActive} | ${b.sprayNeed} | ${b.bedbugActive}`);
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

function archiveAndCopy(reRender = true) {
  const txt = buildReport(state.waMode);
  const done = (ok) => {
    state.sentArchive.unshift({ at: Date.now(), mode: state.waMode, text: txt });
    if (state.sentArchive.length > 40) state.sentArchive.pop();
    save();
    notify(ok ? "📋 نُسخ التقرير وأُرشِف" : "أُرشِف — اضغط مطولاً على النص للنسخ", ok ? "ok" : "warn");
    if (reRender) setTimeout(render, 120);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(() => done(true)).catch(() => done(fallbackCopy(txt)));
  } else {
    done(fallbackCopy(txt));
  }
}

// -----------------------------------------------------------------------------
// 5. التصدير / الاستيراد المحلي JSON + بوابة التأكيد للقرارات النهائية فقط
// -----------------------------------------------------------------------------
function openGate(title, checks, cb) {
  modalState = { title, checks, ok: checks.map(() => false), cb };
  renderModal();
}
function renderModal() {
  const root = document.getElementById("modal-root");
  if (!modalState) { root.innerHTML = ""; return; }
  const ready = modalState.ok.every(Boolean);
  root.innerHTML = `<div class="overlay" onclick="if(event.target===this) closeModal()">
    <div class="modal">
      <div class="title" style="color:var(--heater)">${esc(modalState.title)}</div>
      ${modalState.checks.map((tx, i) => `<button class="check-row ${modalState.ok[i] ? "ok" : ""}" onclick="toggleGate(${i})"><span>${modalState.ok[i] ? "☑️" : "⬜"}</span><span style="font-size:12px">${esc(tx)}</span></button>`).join("")}
      <div class="grid-2">
        <button class="${ready ? "btn-ok" : ""}" ${ready ? "" : "disabled"} onclick="confirmGate()">تنفيذ</button>
        <button class="btn-urg" onclick="closeModal()">إلغاء</button>
      </div>
    </div></div>`;
}

function confirmNewRound() {
  const st = computeStats();
  openGate(`بدء الجولة ${state.roundNum + 1}`, [
    `التغطية الحالية: ${st.visited}/${TOTAL_ROOMS} (${st.coveragePct}%)`,
    `تُصفَّر حالات الجولة فقط (سليمة / مقفلة / سخان / سبت / مبيد مكتمل).`,
    `تبقى حالات البق المفتوحة (${st.bedbugActive}) والمبيدات غير المرشوشة (${st.sprayNeed}) وكل عدّادات التكرار محفوظة.`
  ], () => {
    state.roundHistory.unshift({
      round: state.roundNum, endedAt: Date.now(), visited: st.visited,
      heaters: st.heaterActive, baskets: st.basketDone, sprays: st.sprayNeed,
      bedbugs: st.bedbugActive, issues: st.totalIssues, avgSec: st.avgSec
    });
    if (state.roundHistory.length > 40) state.roundHistory.pop();
    state.roundNum++;
    state.roundStartedAt = Date.now();
    state.timing = { samplesSec: [], lastTapAt: null };
    holdVisible.clear();
    VALID_CODES.forEach(c => {
      const r = state.rooms[c];
      r.visited = false; r.okClear = false; r.locked = false; r.heater = false; r.basket = false;
      if (r.sprayDone) { r.spray = false; r.sprayDone = false; }
      r.checkedAt = null;
    });
    undoStack = [];
    save(); notify(`🔁 بدأت الجولة ${state.roundNum}`); render();
  });
}

function copyBackup() {
  state.lastBackupAt = Date.now(); save();
  const txt = JSON.stringify(state);
  const ok = () => { notify("📋 نُسخت النسخة الاحتياطية — الصقها في ملاحظات/واتساب لنفسك"); render(); };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(ok).catch(() => { if (fallbackCopy(txt)) ok(); else notify("تعذّر النسخ — استخدم التصدير", "warn"); });
  else if (fallbackCopy(txt)) ok(); else notify("تعذّر النسخ — استخدم التصدير", "warn");
}
function askImport(parsed, label) {
  openGate("استيراد نسخة JSON", [
    `سيستبدل (${label}) البيانات المحفوظة حالياً على هذا الجهاز.`,
    "يتم التحقق من الحقول وترحيلها بأمان (normalizeState)."
  ], () => {
    state = normalizeState(parsed); holdVisible.clear(); undoStack = []; walkSkipped.clear(); walkReview = false;
    save(); notify("✅ تم الاستيراد"); render();
  });
}
function importPasted() {
  const el = document.getElementById("json-paste");
  if (!el || !el.value.trim()) { notify("الصق النص أولاً", "warn"); return; }
  try { askImport(safeParse(el.value.trim()), "النص الملصوق"); } catch (e) { notify("⛔ نص غير صالح", "err"); }
}
function exportJson() {
  state.lastBackupAt = Date.now(); save();
  const txt = JSON.stringify(state, null, 2);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([txt], { type: "application/json" }));
  a.download = `sakan-u3-v20-round-${state.roundNum}.json`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  notify("⬇️ حُفظ ملف النسخة الاحتياطية JSON");
}

document.getElementById("json-in").addEventListener("change", (ev) => {
  const file = ev.target.files?.[0]; if (!file) return;
  const rd = new FileReader();
  rd.onload = () => {
    try {
      askImport(safeParse(String(rd.result)), file.name);
    } catch (e) { notify("⛔ ملف غير صالح", "err"); }
  };
  rd.readAsText(file);
  ev.target.value = "";
});

// -----------------------------------------------------------------------------
// 6. الشاشات الثلاث: الجولة • الأرقام • واتساب
// -----------------------------------------------------------------------------
function renderRound() {
  const st = computeStats();
  const fl = FLOORS.find(f => f.code === state.floor) || FLOORS[0];
  const flRooms = Array.from({ length: fl.count }, (_, i) => state.rooms[String(fl.start + i)]);
  const visRooms = state.hideHours > 0
    ? flRooms.filter(r => holdVisible.has(r.code) || !isDoneWithin(r, state.hideHours))
    : flRooms;
  const hiddenCnt = flRooms.length - visRooms.length;
  const readyToHide = state.hideHours > 0
    ? flRooms.filter(r => holdVisible.has(r.code) && isDoneWithin(r, state.hideHours)).length
    : 0;

  const flH = st.floorHeaters[fl.code], flS = st.floorSprays[fl.code], flB = st.floorBedbugs[fl.code];
  const ar = state.rooms[state.selRoom] || flRooms[0];
  const ch = state.chronic[ar.code];
  const isAdj = st.adjacentRisk.has(ar.code);
  const doneFl = flRooms.filter(isVisited).length;

  const stamps = [
    ["inspect", "👆", "تفاصيل"],
    ["ok", "✓", "سليمة"],
    ["locked", "🔒", "مقفلة"],
    ["heater", "🔥", "سخان"],
    ["basket", "📥", "بالسبت"],
    ["spray", "💨", "مبيد"],
    ["bedbug", "🪲", "بق"]
  ];

  return `
  <section class="card" style="display:flex;flex-direction:column;gap:7px">
    <div class="row between">
      <div class="row">
        <span class="title">⚡ سكن جامعة 3</span>
        <span class="pill p-spray">جولة ${state.roundNum}</span>
        ${st.avgSec ? `<span class="pill p-ok">${st.avgSec.toFixed(1)} ث/غرفة</span>` : ""}
      </div>
      <div class="row" style="gap:4px">
        <button class="btn-ghost" onclick="toggleTheme()" title="ليلي / نهاري">${state.theme === "dark" ? "☀️" : "🌙"}</button>
        <button class="btn-ghost" onclick="doUndo()" ${undoStack.length ? "" : "disabled"} title="تراجع">↩️ ${undoStack.length || ""}</button>
        <button class="btn-ghost" style="border-color:var(--spray);color:var(--spray)" onclick="confirmNewRound()">🔁 جولة جديدة</button>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">المُزار (÷102)</div><div class="val" style="color:var(--spray)">${st.visited}/102</div><div class="mini">${st.coveragePct}% • مقفلة ${st.locked}</div></div>
      <div class="kpi"><div class="lbl">🔥 سخانات نشطة</div><div class="val" style="color:var(--heater)">${st.heaterActive}</div><div class="mini">بالسبت ${st.basketDone}</div></div>
      <div class="kpi"><div class="lbl">💨 مبيدات عامة</div><div class="val" style="color:var(--spray)">${st.sprayNeed}</div><div class="mini">تم الرش ${st.sprayDone}</div></div>
      <div class="kpi"><div class="lbl">🪲 دواء البق</div><div class="val" style="color:var(--bedbug)">${st.bedbugActive}</div><div class="mini">جرعة ${st.bedbugNeedDose} • متابعة ${st.bedbugFollowUp}</div></div>
    </div>
  </section>

  <!-- شريط الأدوار الستة (M = 19 غرفة: 201–219) -->
  <section class="card" style="padding:8px">
    <div class="floor-bar">
      ${FLOORS.map(f => {
        const bf = st.byFloor[f.code];
        const tag = (bf.bedbugActive ? `🪲${bf.bedbugActive}` : "") + (bf.heaterActive ? `🔥${bf.heaterActive}` : "");
        return `<button class="floor-btn ${f.code === state.floor ? "active" : ""}" onclick="setFloor('${f.code}')">${f.short}<span class="cnt">${bf.visited}/${f.count}${tag ? ` ${tag}` : ""}</span></button>`;
      }).join("")}
    </div>
    <div class="progress"><span style="width:${Math.round((doneFl / fl.count) * 100)}%"></span></div>
  </section>

  <!-- تنبيه الدور الحالي فقط (يتبدل مع تغيير الدور) -->
  ${(flH.length || flB.length || flS.length) ? `
  <section class="card" style="padding:7px 10px;background:var(--surface-2);border-color:var(--heater);font-size:11px;font-weight:800;display:flex;flex-direction:column;gap:4px">
    ${flH.length ? `<div>🔥 سخانات ${fl.short} (${flH.length}): ${flH.map(c => `<button class="btn-ghost" style="padding:1px 6px;color:var(--heater);border-color:var(--heater)" onclick="pickRoom('${c}')">${c}</button>`).join(" ")}</div>` : ""}
    ${flB.length ? `<div>🪲 بق ${fl.short} (${flB.length}): ${flB.map(c => `<button class="btn-ghost" style="padding:1px 6px;color:var(--bedbug);border-color:var(--bedbug)" onclick="pickRoom('${c}')">${c}</button>`).join(" ")}</div>` : ""}
    ${flS.length ? `<div>💨 مبيد ${fl.short} (${flS.length}): ${flS.map(c => `<button class="btn-ghost" style="padding:1px 6px;color:var(--spray);border-color:var(--spray)" onclick="pickRoom('${c}')">${c}</button>`).join(" ")}</div>` : ""}
  </section>` : ""}

  <!-- وضع الختم السريع: اختر الختم ← المس الغرف وامشِ! -->
  <section class="card" style="padding:8px 9px;display:flex;flex-direction:column;gap:7px">
    <div class="row between">
      <span style="font-size:11px;font-weight:900">الختم السريع (لمسة واحدة لكل غرفة):</span>
      <div class="row" style="gap:4px">
        <button class="btn-spray" style="padding:4px 8px;font-size:11px" onclick="jumpNearest()">🧭 أقرب غير مفحوص</button>
        <select style="width:auto;padding:4px 6px;font-size:11px" onchange="setHideHours(this.value)">
          <option value="0" ${state.hideHours === 0 ? "selected" : ""}>إظهار الكل</option>
          <option value="24" ${state.hideHours === 24 ? "selected" : ""}>طي 24س</option>
          <option value="48" ${state.hideHours === 48 ? "selected" : ""}>طي 48س</option>
          <option value="72" ${state.hideHours === 72 ? "selected" : ""}>طي 72س</option>
        </select>
      </div>
    </div>
    <div class="stamp-bar">
      ${stamps.map(([k, ico, lbl]) => `<button class="stamp-btn stamp-${k} ${state.stampMode === k ? "active" : ""}" onclick="setStamp('${k}')"><span class="ico">${ico}</span><span>${lbl}</span></button>`).join("")}
    </div>

    ${(hiddenCnt > 0 || readyToHide > 0) ? `
    <div class="row between" style="font-size:11px">
      ${hiddenCnt > 0 ? `<span class="pill p-ok">مُطوى مؤقتاً: ${hiddenCnt} غرفة</span>` : `<span></span>`}
      ${readyToHide > 0 ? `<button class="btn-ghost" style="color:var(--ok);border-color:var(--ok)" onclick="collapseDoneNow()">طي المنتهي الآن (${readyToHide})</button>` : ""}
    </div>` : ""}

    <div class="room-grid">
      ${visRooms.map(r => {
        const adj = state.showAdjacent && st.adjacentRisk.has(r.code);
        let cls = "";
        if (r.bedbug && r.bedbugStage > 0) cls = "st-bedbug";
        else if (r.spray && !r.sprayDone) cls = "st-spray";
        else if (r.heater && !r.basket) cls = "st-heater";
        else if (r.basket) cls = "st-basket";
        else if (r.locked) cls = "st-locked";
        else if (r.okClear) cls = "st-ok";
        else if (adj) cls = "st-adj";
        if (r.code === ar.code) cls += " st-sel";
        const tag = [
          r.bedbug && r.bedbugStage > 0 ? `🪲${r.bedbugStage}` : "",
          r.spray && !r.sprayDone ? "💨" : r.sprayDone ? "💧" : "",
          r.heater && !r.basket ? "🔥" : r.basket ? "📥" : "",
          r.locked ? "🔒" : (r.okClear && !hasActiveIssue(r) ? "✓" : ""),
          adj && !r.bedbug ? "وقائي" : ""
        ].filter(Boolean).join(" ");
        const rep = chronicTotal(r.code);
        return `<button class="rm ${cls}" onclick="tapRoom('${r.code}')">${r.code}<span class="tag">${tag || "—"}${rep ? ` ×${rep}` : ""}</span></button>`;
      }).join("")}
    </div>
  </section>

  <!-- بطاقة الغرفة المختارة (تعديل متعدد العلامات + ملاحظة سريعة) -->
  <section class="card" style="display:flex;flex-direction:column;gap:7px;border-color:var(--line-strong)">
    <div class="row between">
      <div class="row">
        <span style="font-size:18px;font-weight:900">🚪 ${ar.code}</span>
        <span class="pill">مزمن: 🔥×${ch.heaterCount} • 💨×${ch.sprayCount} • 🪲×${ch.bedbugCount}</span>
        ${isAdj ? `<span class="pill" style="color:var(--adj);border-color:var(--adj)">مجاور لبق</span>` : ""}
      </div>
      ${state.justiceShield && ((ar.bedbug && ar.bedbugStage > 0) || (ar.spray && !ar.sprayDone)) ? `<span class="pill p-spray">🛡️ محمية</span>` : ""}
    </div>

    <div class="act-4">
      <button class="${ar.okClear && !hasActiveIssue(ar) ? "on-ok" : ""}" onclick="applyAction('${ar.code}','ok')">✓ سليمة</button>
      <button class="${ar.locked ? "on-locked" : ""}" onclick="applyAction('${ar.code}','locked')">🔒 مقفلة</button>
      <button class="${ar.heater && !ar.basket ? "on-heater" : ""}" onclick="applyAction('${ar.code}','heater')">🔥 سخان</button>
      <button class="${ar.basket ? "on-basket" : ""}" onclick="applyAction('${ar.code}','basket')">📥 بالسبت</button>
    </div>
    <div class="grid-2">
      <button class="${ar.spray ? "on-spray" : ""}" style="padding:10px" onclick="applyAction('${ar.code}','spray')">
        ${!ar.spray ? "💨 يحتاج مبيد عام" : !ar.sprayDone ? "💨 معلّم (اضغط: تم الرش)" : "💧 تم الرش (اضغط: إغلاق)"}
      </button>
      <button class="${ar.bedbug ? "on-bedbug" : ""}" style="padding:10px" onclick="applyAction('${ar.code}','bedbug')">
        ${!ar.bedbug ? "🪲 رصد بق (دواء)" : ar.bedbugStage === 1 ? "🪲 رُصد (اضغط: جرعة 1 +14ي)" : ar.bedbugStage === 2 ? "💊 جرعة 1 (اضغط: إعادة)" : "🔁 إعادة/تأكيد (اضغط: إغلاق)"}
      </button>
    </div>

    ${(ar.bedbug && ar.bedbugStage > 0) ? `
      <div class="sub" style="padding:6px 9px;border-radius:10px;background:var(--bedbug-bg);border:1px solid var(--bedbug);color:var(--ink)">
        <b>${BB_STAGE_AR[ar.bedbugStage]}</b>${ar.bedbugDueAt ? ` • إعادة: ${new Date(ar.bedbugDueAt).toLocaleDateString("ar-SA")}` : ""} • المجاورة للفحص: <b>${adjacentRooms(ar.code).join("، ")}</b>${ch.bedbugHistory.length >= 2 ? ` • تكرار 60ي: ×${ch.bedbugHistory.length}` : ""}
      </div>` : ""}

    <div class="row" style="flex-wrap:nowrap">
      <input id="note-in" type="text" maxlength="140" placeholder="ملاحظة سريعة (ميكروفون الكيبورد أدق للإملاء)..." />
      <button class="btn-spray" style="flex-shrink:0" onclick="saveNote('${ar.code}')">حفظ</button>
    </div>
    ${ar.notes.length ? `<div style="display:flex;flex-direction:column;gap:2px">${ar.notes.slice(-3).reverse().map(n => `<div class="sub">• ${esc(n.text)}</div>`).join("")}</div>` : ""}
  </section>
  `;
}

function renderStats() {
  const st = computeStats();
  const topChronic = Array.from(VALID_CODES)
    .map(c => ({ c, tot: chronicTotal(c), h: state.chronic[c].heaterCount, sp: state.chronic[c].sprayCount, bb: state.chronic[c].bedbugCount }))
    .filter(x => x.tot > 0).sort((a, b) => b.tot - a.tot).slice(0, 8);

  return `
  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between"><span class="title">📊 أرقام الجولة ${state.roundNum} (المصدر الواحد: 102 غرفة)</span><span class="pill p-ok">أمانة المقام</span></div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">التغطية (÷102)</div><div class="val" style="color:var(--spray)">${st.coveragePct}%</div><div class="mini">${st.visited}/102 • مقفلة ${st.locked}</div></div>
      <div class="kpi"><div class="lbl">السلامة (غير مقفلة)</div><div class="val" style="color:var(--ok)">${st.safetyPct === null ? "—" : st.safetyPct + "%"}</div><div class="mini">${st.safeCount}/${st.safetyDenom}</div></div>
      <div class="kpi"><div class="lbl">دواء البق + وقائي</div><div class="val" style="color:var(--bedbug)">${st.bedbugActive} + ${st.adjacentRisk.size}</div><div class="mini">مستحق الآن: ${st.bedbugDueNow}</div></div>
      <div class="kpi"><div class="lbl">مبيد عام / سخانات</div><div class="val" style="color:var(--heater)">${st.sprayNeed} / ${st.heaterActive}</div><div class="mini">تم رش ${st.sprayDone} • سبت ${st.basketDone}</div></div>
    </div>

    <div class="table-wrap"><table>
      <thead><tr><th>الدور</th><th>الإجمالي</th><th>مُزار</th><th>مقفلة</th><th>🔥 سخان</th><th>📥 سبت</th><th>💨 مبيد</th><th>🪲 بق</th><th>وقائي</th></tr></thead>
      <tbody>
        ${FLOORS.map(f => {
          const b = st.byFloor[f.code];
          return `<tr><td><b>${f.name} (${f.short})</b></td><td>${f.count}</td><td>${b.visited}</td><td>${b.locked}</td><td style="color:${b.heaterActive ? "var(--heater)" : ""}">${b.heaterActive}</td><td>${b.basketDone}</td><td style="color:${b.sprayNeed ? "var(--spray)" : ""}">${b.sprayNeed}</td><td style="color:${b.bedbugActive ? "var(--bedbug)" : ""}"><b>${b.bedbugActive}</b></td><td>${b.adjCount}</td></tr>`;
        }).join("")}
        <tr style="font-weight:900;background:var(--surface-2)"><td>الإجمالي</td><td>102</td><td>${st.visited}</td><td>${st.locked}</td><td>${st.heaterActive}</td><td>${st.basketDone}</td><td>${st.sprayNeed}</td><td>${st.bedbugActive}</td><td>${st.adjacentRisk.size}</td></tr>
      </tbody>
    </table></div>
  </section>

  <!-- قياس السرعة الفعلي مقارنة بالورقة -->
  <section class="card" style="display:flex;flex-direction:column;gap:7px">
    <div class="row between"><span class="title" style="font-size:14px">⏱️ قياس الجولة مقارنة بالورقة</span></div>
    <div class="grid-3">
      <label class="sub">تقدير الورقة (ث/غرفة، قابل للتعديل)<input type="number" min="3" max="300" value="${state.paperSecPerRoom}" onchange="setPaperSec(this.value)" /></label>
      <div class="kpi"><div class="lbl">سرعتك الحية (آخر ${state.timing.samplesSec.length} نقرة)</div><div class="val" style="color:var(--spray)">${st.avgSec ? st.avgSec.toFixed(1) + " ث" : "—"}</div><div class="mini">${st.estFullMin ? `≈ ${st.estFullMin.toFixed(1)} د لـ 102 غرفة` : "امسح غرفتين للقياس"}</div></div>
      <div class="kpi"><div class="lbl">الفرق عن الورقة (${st.paperFullMin.toFixed(1)} د)</div><div class="val" style="color:${st.savedPct !== null && st.savedPct >= 0 ? "var(--ok)" : "var(--heater)"}">${st.savedPct !== null ? (st.savedPct >= 0 ? `-${st.savedPct}%` : `+${Math.abs(st.savedPct)}%`) : "—"}</div><div class="mini">${st.savedPct !== null && st.savedPct >= 0 ? "أسرع من الورقة" : "أضبط التقدير بعد القياس"}</div></div>
    </div>
  </section>

  <!-- بؤر باريتو + الانحدار نحو المتوسط + التكرار المزمن -->
  <section class="card" style="display:flex;flex-direction:column;gap:7px">
    <span class="title" style="font-size:14px">🎯 بؤر باريتو والتكرار المزمن (محفوظ عبر الجولات)</span>
    ${st.regAlert ? `<div class="pill p-heater" style="border-radius:10px;padding:6px 10px">${esc(st.regAlert)}</div>` : ""}
    ${st.hotspots.length ? st.hotspots.map(h => `
      <div class="row between" style="padding:6px 9px;border-radius:10px;background:var(--surface-2);font-size:12px">
        <span><b>${esc(h.floor)}</b> — ${esc(h.label)}: ${h.rooms.join("، ")}</span>
        <span class="pill ${h.small ? "p-heater" : "p-urg"}">${h.small ? `n=${h.rooms.length} إشارة فحص` : `نمط n=${h.rooms.length}`}</span>
      </div>`).join("") : `<div class="sub">✅ لا بؤر حالياً (عطلان+ في نفس الدور يظهر هنا تلقائياً).</div>`}
    ${topChronic.length ? `<div class="sep"></div><div class="grid-2">${topChronic.map(x => `<button class="kpi" style="text-align:right" onclick="openRoom('${x.c}')"><div class="lbl">غرفة ${x.c}</div><div class="val" style="font-size:14px">×${x.tot} <span class="mini">🔥${x.h} 💨${x.sp} 🪲${x.bb}</span></div></button>`).join("")}</div>` : ""}
  </section>

  ${state.roundHistory.length ? `
  <section class="card" style="display:flex;flex-direction:column;gap:6px">
    <span class="title" style="font-size:14px">🕘 سجل آخر الجولات (${state.roundHistory.length})</span>
    <div class="table-wrap"><table>
      <thead><tr><th>الجولة</th><th>مُزار</th><th>🔥 سخان</th><th>💨 مبيد</th><th>🪲 بق</th><th>السرعة</th></tr></thead>
      <tbody>${state.roundHistory.slice(0, 6).map(h => `<tr><td>ج${h.round}</td><td>${h.visited}/102</td><td>${h.heaters}</td><td>${h.sprays}</td><td>${h.bedbugs}</td><td>${h.avgSec ? h.avgSec.toFixed(1) + " ث" : "—"}</td></tr>`).join("")}</tbody>
    </table></div>
  </section>` : ""}
  `;
}

function renderWa() {
  const txt = buildReport(state.waMode);
  const waHref = CFG.waPhone ? `https://wa.me/${CFG.waPhone}?text=${encodeURIComponent(txt)}` : `https://wa.me/?text=${encodeURIComponent(txt)}`;
  return `
  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between"><span class="title">📲 تقارير واتساب الجاهزة</span><span class="pill p-ok">عربي / أوردو</span></div>
    <div class="act-4">
      ${[["pest", "🪲💨 المبيدات والبق"], ["heaters", "🔥 السخانات"], ["floor", "📋 الدور الحالي"], ["todo", "🔁 للمتابعة"], ["admin", "📊 ملخص الإدارة"]].map(([k, l]) =>
        `<button class="${state.waMode === k ? "on-ok" : ""}" onclick="setWaMode('${k}')">${l}</button>`
      ).join("")}
    </div>
    <pre id="wa-box" class="wa"></pre>
    <div class="grid-2">
      <button class="btn-ok" onclick="archiveAndCopy(true)">📋 نسخ + أرشفة الإرسال</button>
      <a class="btn-link btn-wa" href="${waHref}" target="_blank" rel="noopener" onclick="archiveAndCopy(false)">📤 فتح واتساب مباشرة</a>
    </div>
  </section>

  ${state.sentArchive.length ? `
  <section class="card" style="display:flex;flex-direction:column;gap:6px">
    <span class="title" style="font-size:13px">🗂️ آخر التقارير المرسلة (${state.sentArchive.length})</span>
    ${state.sentArchive.slice(0, 6).map(a => `<div style="background:var(--surface-2);border:1px solid var(--line);border-radius:10px;padding:7px 9px;font-size:11px"><div class="row between"><b>${esc(a.mode)}</b><span class="sub">${new Date(a.at).toLocaleString("ar-SA")}</span></div><div class="sub" style="white-space:pre-line;max-height:48px;overflow:hidden">${esc(a.text)}</div></div>`).join("")}
  </section>` : ""}

  <!-- إعدادات محلية خفيفة + نسخ احتياطي JSON -->
  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <span class="title" style="font-size:13px">⚙️ النسخ الاحتياطي والإعدادات المحلية (بلا سحابة)</span>
    <div class="row" style="font-size:12px">
      <label><input type="checkbox" ${state.justiceShield ? "checked" : ""} onchange="setOpt('justiceShield',this.checked)" /> 🛡️ درع العدالة</label>
      <label><input type="checkbox" ${state.showAdjacent ? "checked" : ""} onchange="setOpt('showAdjacent',this.checked)" /> 🪲 تمييز المجاور للبق</label>
      <label><input type="checkbox" ${state.haptics ? "checked" : ""} onchange="setOpt('haptics',this.checked)" /> 📳 اهتزاز</label>
    </div>
    <div class="grid-3">
      <button class="btn-spray" onclick="copyBackup()">📋 نسخ احتياطية (الأسهل)</button>
      <button onclick="exportJson()">⬇️ تصدير ملف</button>
      <button class="btn-urg" onclick="confirmReset()">🗑️ تصفير الكل</button>
    </div>
    <textarea id="json-paste" rows="2" placeholder="للاستعادة: الصق نص النسخة الاحتياطية هنا"></textarea>
    <div class="grid-2">
      <button onclick="importPasted()">⬆️ استيراد من النص</button>
      <button onclick="document.getElementById('json-in').click()">⬆️ استيراد ملف</button>
    </div>
    <div class="sub">${state.lastBackupAt ? "آخر نسخة احتياطية: " + new Date(state.lastBackupAt).toLocaleString("ar-SA") : "لم تُحفظ نسخة احتياطية بعد — بياناتك على هذا الجهاز فقط."}</div>
  </section>
  `;
}

function renderNav() {
  const tabs = [["walk", "🚶", "المشي"], ["round", "🗂️", "الخريطة"], ["stats", "📊", "الأرقام"], ["wa", "📲", "واتساب"]];
  document.getElementById("nav-inner").innerHTML = tabs.map(([id, ico, lbl]) =>
    `<button class="nav-btn ${state.view === id ? "active" : ""}" onclick="setView('${id}')"><span style="font-size:16px">${ico}</span><span>${lbl}</span></button>`
  ).join("");
}

function render() {
  const app = document.getElementById("app");
  if (state.view === "walk") app.innerHTML = renderWalk();
  else if (state.view === "round") app.innerHTML = renderRound();
  else if (state.view === "stats") app.innerHTML = renderStats();
  else {
    app.innerHTML = renderWa();
    const wb = document.getElementById("wa-box");
    if (wb) wb.textContent = buildReport(state.waMode);
  }
  renderNav();
}

// -----------------------------------------------------------------------------
// 7. تصدير الدوال بأمان على window
// -----------------------------------------------------------------------------
window.setView = v => { state.view = v; holdVisible.clear(); save(); render(); };
window.setFloor = fc => {
  state.floor = fc;
  holdVisible.clear();
  const fl = FLOORS.find(f => f.code === fc);
  walkSkipped.clear(); walkReview = false;
  if (fl && FLOOR_BY_CODE[state.selRoom]?.code !== fc) state.selRoom = walkNext(String(fl.start + fl.count - 1)) || String(fl.start);
  buzz(6); save(); render();
};
window.pickRoom = c => { if (VALID_CODES.has(c)) { state.selRoom = c; holdVisible.add(c); state.stampMode = "inspect"; buzz(6); render(); } };
window.tapRoom = tapRoom;
window.walkStamp = walkStamp; window.walkSkip = walkSkip; window.walkPrev = walkPrev; window.walkAdvance = walkAdvance;
window.walkNextFloor = walkNextFloor; window.walkRevisitLocked = walkRevisitLocked;
window.copyBackup = copyBackup; window.importPasted = importPasted;
window.goFloorReport = () => { state.waMode = "floor"; setView("wa"); };
window.goDetails = () => { state.view = "round"; save(); render(); };
window.applyAction = applyAction;
window.setStamp = m => { state.stampMode = m; buzz(6); save(); render(); };
window.setHideHours = v => { state.hideHours = Number(v) || 0; holdVisible.clear(); save(); render(); };
window.collapseDoneNow = () => { holdVisible.clear(); buzz(8); render(); };
window.jumpNearest = jumpNearest;
window.openRoom = c => { if (VALID_CODES.has(c)) { state.floor = FLOOR_BY_CODE[c].code; state.selRoom = c; state.stampMode = "inspect"; state.view = "round"; holdVisible.add(c); render(); } };
window.setWaMode = m => { state.waMode = m; save(); render(); };
window.archiveAndCopy = archiveAndCopy;
window.setPaperSec = v => { state.paperSecPerRoom = Math.max(3, Math.min(300, Number(v) || 25)); save(); render(); };
window.setOpt = (k, v) => { state[k] = Boolean(v); save(); render(); };
window.toggleTheme = () => { state.theme = state.theme === "dark" ? "light" : "dark"; document.documentElement.setAttribute("data-theme", state.theme); save(); render(); };
window.doUndo = doUndo;
window.confirmNewRound = confirmNewRound;
window.exportJson = exportJson;
window.closeModal = () => { modalState = null; renderModal(); };
window.toggleGate = i => { if (modalState?.ok) { modalState.ok[i] = !modalState.ok[i]; renderModal(); } };
window.confirmGate = () => { if (modalState?.ok?.every(Boolean)) { const fn = modalState.cb; modalState = null; renderModal(); fn(); } };
window.confirmReset = () => openGate("تصفير جميع البيانات المحلية", [
  "سيحذف كل الجولات والغرف والتكرار المزمن من هذا المتصفح.",
  "يفضّل تصدير نسخة JSON قبل التصفير."
], () => { state = defaultState(); holdVisible.clear(); undoStack = []; save(); render(); notify("🔄 تم التصفير"); });
window.saveNote = code => {
  const el = document.getElementById("note-in");
  if (!el || !el.value.trim()) return;
  pushUndo(`ملاحظة ${code}`);
  state.rooms[code].notes.push({ text: el.value.trim().slice(0, 140), at: Date.now() });
  el.value = ""; save(); notify("تم حفظ الملاحظة", "ok", true); render();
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
