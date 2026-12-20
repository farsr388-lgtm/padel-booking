"""
سكن جامعة 3 — دفتر الجولات + مركز القرار (v21 «القرار»)
محلي 100% (بدون كود سحابي • بدون NFC • بدون تسجيل دخول • بدون تنظيف أو مالية)
التركيز الكلي: أمشي ← ألمس مرة واحدة لكل غرفة ← أرسل تقارير واتساب (102 غرفة • سخانات • مبيدات • دواء بق)
الجديد في v21: تبويب «🎯 القرار» — عدّ فوري بدل الورقة (بق/سخان/مبيد/ملاحظات)، قرارات مرتّبة بالأولوية، إحصاء مبسّط (نطاق الثقة، تركّز الأدوار، تجمّع الجيران، اتجاه الجولات)، ومركز ملاحظات.
بياناتك القديمة (v19/v20) تُحمَّل كما هي.
بياناتك القديمة (v19) تُحمَّل كما هي: مفتاح الحفظ لم يتغير.

التشغيل:
    streamlit run sakan_rounds_v21.py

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
    page_title="جولات سكن جامعة 3 (v21)",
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
<title>سكن جامعة 3 — دفتر الجولات v21</title>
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
  .bottom-inner { width: 100%; max-width: 900px; display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 4px; }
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
  .tile-grid { display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 6px; }
  @media (max-width: 620px) { .tile-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
  .tile { flex-direction: column; align-items: stretch; text-align: right; padding: 9px 10px; border-radius: 14px; gap: 1px; }
  .tile .n { font-size: 30px; font-weight: 900; line-height: 1.05; }
  .tile .l { font-size: 11px; font-weight: 800; color: var(--muted); }
  .tile.zero { opacity: .5; }
  .tile.sel { box-shadow: 0 0 0 2.5px var(--ink) inset; }
  .act { border-radius: 14px; padding: 10px; border: 1.5px solid var(--line); background: var(--surface-2); display: flex; flex-direction: column; gap: 6px; }
  .act.urg { border-color: var(--urg); background: var(--urg-bg); }
  .act.warn { border-color: var(--heater); background: var(--heater-bg); }
  .act .t { font-size: 14px; font-weight: 900; }
  .chipset { display: flex; flex-wrap: wrap; gap: 4px; }
  .chipset button { padding: 3px 9px; font-size: 12px; border-radius: 9px; }
  .banner { border-radius: 16px; padding: 12px 13px; border: 2px solid var(--ok); background: var(--ok-bg); }
  .banner.urg { border-color: var(--urg); background: var(--urg-bg); }
  .banner.warn { border-color: var(--heater); background: var(--heater-bg); }
  .banner .b-t { font-size: 19px; font-weight: 900; line-height: 1.35; }
  .note-row { display: flex; align-items: center; gap: 6px; background: var(--surface-2); border: 1px solid var(--line); border-radius: 11px; padding: 6px 8px; font-size: 12px; font-weight: 700; }
  .note-row .nt { flex: 1; }
  .note-row.old { border-color: var(--urg); }
  .stat-line { font-size: 12px; font-weight: 700; line-height: 1.7; }
  details.how { font-size: 12px; font-weight: 700; color: var(--muted); }
  details.how summary { cursor: pointer; font-weight: 900; color: var(--ink); }
  details.how li { margin: 3px 0; }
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
    ver: 21,
    theme: "dark",
    view: "walk",         // walk | decide | round | stats | wa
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
    waMode: "pest",       // pest | heaters | floor | todo | decide | admin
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
  out.view = ["walk", "decide", "round", "stats", "wa"].includes(raw.view) ? raw.view : "walk";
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
  out.waMode = ["pest", "heaters", "floor", "todo", "decide", "admin"].includes(raw.waMode) ? raw.waMode : "pest";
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
          typeof n === "string" ? { text: n.slice(0, 140), at: Date.now(), done: false } :
          { text: String(n?.text || "").slice(0, 140), at: Number(n?.at) || Date.now(), done: Boolean(n?.done) }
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
    ${openNotes(r).length ? `<div style="display:flex;flex-direction:column;gap:4px">${openNotes(r).slice(-2).map(n => `<div class="note-row"><span class="nt">📝 ${esc(n.text)}</span><button class="btn-ghost" onclick="closeNote('${code}',${n.at})">✓ تم</button></div>`).join("")}</div>` : ""}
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
      <button class="btn-ghost" onclick="goNote()">📝 ملاحظة</button>
      <button class="btn-ghost" onclick="goDetails()">🗂️ تفاصيل</button>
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

  if (mode === "decide") return buildDecideReport();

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
  a.download = `sakan-u3-v21-round-${state.roundNum}.json`;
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
          openNotes(r).length ? "📝" : "",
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
      ${[["pest", "🪲💨 المبيدات والبق"], ["heaters", "🔥 السخانات"], ["floor", "📋 الدور الحالي"], ["todo", "🔁 للمتابعة"], ["decide", "🎯 قرار اليوم"], ["admin", "📊 ملخص الإدارة"]].map(([k, l]) =>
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

// -----------------------------------------------------------------------------
// 6b. مركز القرار v21 — عدّ فوري + إحصاء مبسّط + ملاحظات (بديل الورقة والقلم)
// -----------------------------------------------------------------------------
let decideSel = "bb", showAllNotes = false, permCache = { key: "", res: null };
const DAY = 86400000;
const openNotes = r => r.notes.filter(n => !n.done);
const gh = n => n === 1 ? "غرفة" : n === 2 ? "غرفتين" : n >= 3 && n <= 10 ? "غرف" : "غرفة";
const pctTxt = x => (x * 100).toFixed(x > 0 && x < 0.1 ? 1 : 0) + "%";
const allCodes = () => { const a = []; FLOORS.forEach(f => floorCodes(f).forEach(c => a.push(c))); return a; };

// ---- أدوات إحصائية صغيرة (بدون مكتبات)
function lgam(x) {
  if (x < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * x)) - lgam(1 - x);
  const c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  x -= 1; let a = c[0]; const t = x + 7.5;
  for (let i = 1; i < 9; i++) a += c[i] / (x + i);
  return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
}
const lch = (n, k) => (k < 0 || k > n) ? -Infinity : lgam(n + 1) - lgam(k + 1) - lgam(n - k + 1);
// P(X >= k): سحب n غرفة من N فيها K مصابة
function hyperTail(N, K, n, k) {
  let p = 0;
  for (let i = k; i <= Math.min(K, n); i++) { if (n - i > N - K) continue; p += Math.exp(lch(K, i) + lch(N - K, n - i) - lch(N, n)); }
  return Math.min(1, p);
}
function wilson(k, n, z = 1.96) {
  if (!n) return null;
  const p = k / n, d = 1 + z * z / n, c = p + z * z / (2 * n), m = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n));
  return { p, lo: Math.max(0, (c - m) / d), hi: Math.min(1, (c + m) / d) };
}
function betaBinomPmf(m, a, b) {
  const lb = (x, y) => lgam(x) + lgam(y) - lgam(x + y), out = [];
  for (let k = 0; k <= m; k++) out.push(Math.exp(lch(m, k) + lb(k + a, m - k + b) - lb(a, b)));
  return out;
}
function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---- القوائم الأساسية (هي ما كنت تعدّه بالورقة)
const TILE_DEFS = [
  ["bb", "🪲", "بق نشط", "--bedbug"],
  ["dose", "💊", "يحتاج جرعة", "--bedbug"],
  ["due", "⏰", "إعادة مستحقة", "--urg"],
  ["adj", "🛡️", "وقائي (جارة بق)", "--adj"],
  ["heat", "🔥", "سخان غير مسلّم", "--heater"],
  ["spr", "💨", "مبيد مفتوح", "--spray"],
  ["note", "📝", "غرف بملاحظات", "--ink"],
  ["rep", "🔁", "متكررة (3+)", "--urg"],
  ["lock", "🔒", "مقفلة", "--muted"],
  ["unv", "👀", "لم تُفحص", "--muted"]
];
function roomLists() {
  const st = computeStats(), now = Date.now();
  const L = { bb: [], dose: [], due: [], adj: [], heat: [], spr: [], note: [], rep: [], lock: [], unv: [] };
  allCodes().forEach(c => {
    const r = state.rooms[c];
    if (r.bedbug && r.bedbugStage > 0) {
      L.bb.push(c);
      if (r.bedbugStage === 1) L.dose.push(c);
      if (r.bedbugDueAt && now >= r.bedbugDueAt) L.due.push(c);
    }
    if (st.adjacentRisk.has(c)) L.adj.push(c);
    if (r.heater && !r.basket) L.heat.push(c);
    if (r.spray && !r.sprayDone) L.spr.push(c);
    if (openNotes(r).length) L.note.push(c);
    if (chronicTotal(c) >= 3) L.rep.push(c);
    if (r.locked) L.lock.push(c);
    if (!isVisited(r)) L.unv.push(c);
  });
  return L;
}

// ---- الإحصاء: كل شيء بلغة بسيطة، والأرقام تقديرية ومعلَنة
function computeInsights(L) {
  const N = TOTAL_ROOMS, ALL = allCodes(), act = new Set(L.bb), A = act.size;
  const obs = ALL.filter(c => isVisited(state.rooms[c]) && !state.rooms[c].locked);
  const n = obs.length, k = obs.filter(c => act.has(c)).length;
  const obsSet = new Set(obs);
  const m = ALL.filter(c => !obsSet.has(c) && !act.has(c)).length;   // غرف لم نرَها (لم تُفحص أو مقفلة) وليست معروفة الإصابة
  const ins = { A, n, k, m, wil: n >= 8 ? wilson(k, n) : null, hid: null, floors: [], cluster: null, trend: null, relapse: null, eb: {}, ebList: [] };

  // (1) ما قد يختبئ في غير المفحوص: Beta-Binomial مع مقدّم Jeffreys
  if (n >= 8 && m > 0) {
    const a = k + 0.5, b = n - k + 0.5, pmf = betaBinomPmf(m, a, b);
    let cum = 0, lo = 0, hi = m, gotLo = false;
    for (let i = 0; i <= m; i++) { cum += pmf[i]; if (!gotLo && cum >= 0.05) { lo = i; gotLo = true; } if (cum >= 0.95) { hi = i; break; } }
    ins.hid = { mean: m * a / (a + b), lo, hi };
  }

  // (2) تركّز في دور: احتمال فوق-هندسي + تصحيح لمقارنة 6 أدوار
  if (A >= 3) {
    FLOORS.forEach(f => {
      const kf = floorCodes(f).filter(c => act.has(c)).length;
      if (kf < 2) return;
      const p = hyperTail(N, A, f.count, kf), adj = 1 - Math.pow(1 - p, FLOORS.length);
      const restRate = (A - kf) / (N - f.count);
      if (adj < 0.2) ins.floors.push({ f, kf, p, adj, level: adj < 0.05 ? "strong" : "mid", rate: kf / f.count, restRate });
    });
    ins.floors.sort((a, b) => a.adj - b.adj);
  }

  // (3) هل البق متجمّع بين الجيران؟ اختبار تبديل (2000 محاكاة، بذرة ثابتة)
  if (A >= 3 && A <= N / 2) {
    const key = L.bb.join(",");
    if (permCache.key !== key) {
      const pairs = []; let off = 0;
      FLOORS.forEach(f => { for (let i = 0; i < f.count - 1; i++) pairs.push([off + i, off + i + 1]); off += f.count; });
      const obsPairs = pairs.filter(([i, j]) => act.has(ALL[i]) && act.has(ALL[j])).length;
      const rand = rng(1000 + A), idx = ALL.map((_, i) => i), SIMS = 2000;
      let ge = 0, sum = 0;
      for (let s = 0; s < SIMS; s++) {
        for (let i = 0; i < A; i++) { const j = i + Math.floor(rand() * (N - i)); const t = idx[i]; idx[i] = idx[j]; idx[j] = t; }
        const mark = new Uint8Array(N);
        for (let i = 0; i < A; i++) mark[idx[i]] = 1;
        let c = 0;
        for (const pr of pairs) if (mark[pr[0]] && mark[pr[1]]) c++;
        sum += c; if (c >= obsPairs) ge++;
      }
      permCache = { key, res: { obs: obsPairs, exp: sum / SIMS, p: (ge + 1) / (SIMS + 1) } };
    }
    ins.cluster = permCache.res;
  }

  // (4) الاتجاه: مخطط تحكم c-chart على عدد غرف البق نهاية كل جولة
  const series = (state.roundHistory || []).slice().reverse().map(h => h.bedbugs || 0).concat([A]);
  if (series.length >= 3) {
    const base = series.slice(0, -1), mu = base.reduce((a, b) => a + b, 0) / base.length, sd = Math.sqrt(Math.max(mu, 1));
    ins.trend = { series, mu, state: A > mu + 3 * sd ? "spike" : A > mu + 2 * sd ? "rise" : A < mu - 2 * sd ? "drop" : "normal" };
  } else ins.trend = { series, mu: null, state: "few" };

  // (5) الانتكاس
  const ever = ALL.filter(c => state.chronic[c].bedbugCount >= 1), rel = ever.filter(c => state.chronic[c].bedbugCount >= 2);
  ins.relapse = { ever: ever.length, rel: rel.length, rooms: rel };

  // (6) خطر الغرفة التاريخي مُلطَّف (Poisson-Gamma / Empirical Bayes): غرفة سُجّلت مرة لا تتفوق على غرفة تكررت
  const expo = Math.max(1, state.roundNum), tot = ALL.reduce((s, c) => s + state.chronic[c].bedbugCount, 0), l0 = tot / (N * expo);
  if (l0 > 0) {
    ALL.forEach(c => { const cnt = state.chronic[c].bedbugCount; if (cnt > 0) ins.eb[c] = ((cnt + 2 * l0) / (expo + 2)) / l0; });
    ins.ebList = Object.keys(ins.eb).filter(c => state.chronic[c].bedbugCount >= 2).sort((a, b) => ins.eb[b] - ins.eb[a]).slice(0, 5);
  }
  return ins;
}

// ---- القرارات مرتّبة بالأولوية
function computeActions(L, ins) {
  const acts = [], now = Date.now();
  const lvlName = { strong: "إشارة قوية", mid: "إشارة متوسطة" };
  if (L.dose.length) {
    const waits = L.dose.map(c => { const h = state.chronic[c].bedbugHistory || []; return h.length ? Math.floor((now - h[h.length - 1]) / DAY) : 0; });
    const mx = Math.max(...waits);
    acts.push({ k: "dose", ico: "💊", lvl: "urg", title: `ابدأ دواء البق في ${L.dose.length} ${gh(L.dose.length)}`, rooms: L.dose, why: `رُصدت ولم تُعالج${mx >= 1 ? ` — أقدمها منذ ${mx} يوم` : ""}. التأخير يرفع احتمال انتقالها للغرف المجاورة.` });
  }
  if (L.due.length) acts.push({ k: "due", ico: "⏰", lvl: "urg", title: `حان موعد إعادة الجرعة (14 يوم) في ${L.due.length} ${gh(L.due.length)}`, rooms: L.due, why: "التفويت يُضيّع أثر الجرعة الأولى." });
  ins.floors.forEach(x => acts.push({
    k: "floor" + x.f.code, ico: "🎯", lvl: x.level === "strong" ? "urg" : "warn",
    title: `${x.f.name}: ${x.kf} من ${x.f.count} غرفة فيها بق (${pctTxt(x.rate)}) مقابل ${pctTxt(x.restRate)} في بقية المبنى`,
    rooms: floorCodes(x.f).filter(c => L.bb.includes(c)),
    why: `${lvlName[x.level]}: احتمال أن هذا التركّز صدفة ≈ ${pctTxt(x.adj)} (بعد تصحيح مقارنة 6 أدوار). القرار: كثّف فحص الدور وخصّص له جولة وقائية.`
  }));
  if (ins.cluster && ins.cluster.p < 0.05) {
    const act = new Set(L.bb);
    const grp = L.bb.filter(c => adjacentRooms(c).some(x => act.has(x)));
    acts.push({ k: "cluster", ico: "🧬", lvl: "warn", title: "البق متجمّع بين الجيران (ليس عشوائياً)", rooms: grp, why: `وُجد ${ins.cluster.obs} زوج متجاور مقابل ≈ ${ins.cluster.exp.toFixed(1)} متوقع بالصدفة (احتمال الصدفة ${pctTxt(ins.cluster.p)}). القرار: افحص الغرف المحيطة بكل مجموعة قبل غيرها.` });
  }
  if (L.adj.length) {
    const act = new Set(L.bb);
    const ranked = L.adj.map(c => ({ c, n: adjacentRooms(c).filter(x => act.has(x)).length, e: ins.eb[c] || 0 })).sort((a, b) => b.n - a.n || b.e - a.e);
    acts.push({ k: "adj", ico: "🛡️", lvl: "warn", title: `فحص وقائي لـ ${L.adj.length} ${gh(L.adj.length)} مجاورة`, rooms: ranked.map(x => x.c), why: ranked[0].n >= 2 ? `ابدأ بـ ${ranked[0].c} (بين غرفتي بق). الترتيب: عدد الجيران المصابين ثم السجل التاريخي.` : "الترتيب: السجل التاريخي للغرفة ثم القرب." });
  }
  if (ins.relapse.rel >= 1) acts.push({ k: "relapse", ico: "🔁", lvl: "warn", title: `رجع البق في ${ins.relapse.rel} ${gh(ins.relapse.rel)} بعد علاجها`, rooms: ins.relapse.rooms, why: ins.relapse.ever >= 3 ? `${pctTxt(ins.relapse.rel / ins.relapse.ever)} من الغرف المصابة سابقاً (${ins.relapse.rel}/${ins.relapse.ever}) تكرر لها. إن كان الرقم مرتفعاً فراجع طريقة الدواء أو مصدر العدوى (أثاث/جيران/أغراض طلاب).` : "عيّنة صغيرة — راقب ولا تستنتج بعد." });
  if (L.heat.length) acts.push({ k: "heat", ico: "🔥", lvl: "info", title: `${L.heat.length} سخان غير مسلّم`, rooms: L.heat, why: "تابع التسليم بالسبت." });
  if (L.spr.length) acts.push({ k: "spr", ico: "💨", lvl: "info", title: `${L.spr.length} ${gh(L.spr.length)} تنتظر رش المبيد العام`, rooms: L.spr, why: "أرسلها للمشغل من تبويب واتساب." });
  const nn = allCodes().reduce((s, c) => s + openNotes(state.rooms[c]).length, 0);
  if (nn) {
    const old = allCodes().filter(c => openNotes(state.rooms[c]).some(x => now - x.at > 7 * DAY));
    acts.push({ k: "notes", ico: "📝", lvl: old.length ? "warn" : "info", title: `ملاحظات مفتوحة: ${nn} (في ${L.note.length} ${gh(L.note.length)})`, rooms: L.note, why: old.length ? `${old.length} ${gh(old.length)} فيها ملاحظة أقدم من 7 أيام — أغلقها أو نفّذها.` : "اضغط ✓ على الملاحظة بعد تنفيذها." });
  }
  if (L.unv.length || L.lock.length) acts.push({ k: "cover", ico: "👀", lvl: "info", title: `لم تُفحص: ${L.unv.length} • مقفلة: ${L.lock.length}`, rooms: L.unv.concat(L.lock.filter(c => !L.unv.includes(c))), why: "الأرقام أعلاه أدنى تقدير حتى تكتمل التغطية." });
  return acts;
}

function copyText(txt, okMsg) {
  const ok = () => notify(okMsg || "📋 نُسخ");
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(ok).catch(() => { fallbackCopy(txt) ? ok() : notify("تعذّر النسخ", "warn"); });
  else fallbackCopy(txt) ? ok() : notify("تعذّر النسخ", "warn");
}

function buildDecideReport() {
  const L = roomLists(), ins = computeInsights(L), acts = computeActions(L, ins), now = new Date().toLocaleDateString("ar-SA");
  const nn = allCodes().reduce((s, c) => s + openNotes(state.rooms[c]).length, 0);
  const lines = [
    `🎯 قرار اليوم — سكن جامعة 3 (الجولة ${state.roundNum})`, `📅 ${now}`,
    `• بق نشط: ${L.bb.length} | يحتاج جرعة: ${L.dose.length} | إعادة مستحقة: ${L.due.length} | وقائي: ${L.adj.length}`,
    `• سخان غير مسلّم: ${L.heat.length} | مبيد مفتوح: ${L.spr.length} | ملاحظات مفتوحة: ${nn}`,
    `• لم تُفحص: ${L.unv.length} | مقفلة: ${L.lock.length}`
  ];
  if (ins.hid) lines.push(`• قد يختبئ في غير المفحوص ≈ ${Math.round(ins.hid.mean)} غرفة (بين ${ins.hid.lo} و ${ins.hid.hi})`);
  lines.push("────────────────────");
  if (!acts.length) lines.push("✅ لا قرارات عاجلة.");
  acts.forEach((a, i) => lines.push(`${i + 1}) ${a.ico} ${a.title}${a.rooms.length ? `\n   الغرف: ${a.rooms.slice(0, 25).join("، ")}${a.rooms.length > 25 ? " …" : ""}` : ""}`));
  return lines.join("\n");
}

function spark(vals) {
  if (vals.length < 2) return "";
  const w = 240, h = 46, mx = Math.max(...vals, 1), step = w / (vals.length - 1);
  const pts = vals.map((v, i) => [i * step, h - 6 - (v / mx) * (h - 14)]);
  const last = pts[pts.length - 1];
  return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" style="direction:ltr" role="img" aria-label="اتجاه عدد غرف البق عبر الجولات"><polyline points="${pts.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="none" stroke="var(--bedbug)" stroke-width="2.5" stroke-linejoin="round"/><circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="4" fill="var(--bedbug)"/></svg>`;
}

function renderDecide() {
  const L = roomLists(), ins = computeInsights(L), acts = computeActions(L, ins), now = Date.now();
  const top = acts[0];
  const banner = top
    ? `<div class="banner ${top.lvl === "info" ? "" : top.lvl}"><div class="sub">القرار الأول الآن</div><div class="b-t">${top.ico} ${esc(top.title)}</div></div>`
    : `<div class="banner"><div class="sub">قرار اليوم</div><div class="b-t">✅ المبنى هادئ — لا شيء عاجل</div></div>`;

  const tiles = TILE_DEFS.map(([k, ico, lbl, col]) => {
    const n = L[k].length;
    return `<button class="tile ${n ? "" : "zero"} ${decideSel === k ? "sel" : ""}" onclick="setTile('${k}')"><span class="n" style="color:var(${col})">${n}</span><span class="l">${ico} ${lbl}</span></button>`;
  }).join("");
  const sd = TILE_DEFS.find(t => t[0] === decideSel), selRooms = L[decideSel] || [];
  const chip = c => {
    const r = state.rooms[c], extra = decideSel === "bb" ? ` 🪲${r.bedbugStage}` : decideSel === "rep" ? ` ×${chronicTotal(c)}` : decideSel === "note" ? ` 📝${openNotes(r).length}` : "";
    return `<button onclick="openRoom('${c}')">${c}${extra}</button>`;
  };

  // الحجم الحقيقي
  let size = `<div class="stat-line">المؤكد الآن: <b>${ins.A}</b> ${gh(ins.A)} فيها بق (${pctTxt(ins.A / TOTAL_ROOMS)} من ${TOTAL_ROOMS}).</div>`;
  if (ins.wil) {
    size += `<div class="stat-line">من <b>${ins.n}</b> غرفة فُحصت فعلاً (غير مقفلة) فيها بق <b>${ins.k}</b> → النسبة <b>${pctTxt(ins.wil.p)}</b> (المدى المعقول 95%: ${pctTxt(ins.wil.lo)} إلى ${pctTxt(ins.wil.hi)}).</div>`;
    if (ins.m > 0 && ins.hid) size += `<div class="stat-line">لم نرَ <b>${ins.m}</b> غرفة (لم تُفحص أو مقفلة). التقدير: قد يخفي ≈ <b>${Math.round(ins.hid.mean)}</b> غرفة إضافية (بين ${ins.hid.lo} و ${ins.hid.hi}). <b>الإجمالي المتوقع عند اكتمال الفحص: ${ins.A + ins.hid.lo} – ${ins.A + ins.hid.hi}.</b></div>`;
    else if (ins.m === 0) size += `<div class="stat-line">✅ كل الغرف مرصودة — الرقم نهائي.</div>`;
  } else size += `<div class="stat-line sub">افحص 8 غرف على الأقل (غير مقفلة) ليظهر تقدير الحجم الكامل.</div>`;

  // الاتجاه + التجمّع
  const T = ins.trend, trendTxt = { spike: "🔴 قفزة غير عادية مقارنة بالجولات السابقة", rise: "🟠 ارتفاع فوق المعتاد", drop: "🟢 انخفاض واضح عن المعتاد", normal: "🟢 ضمن المعتاد", few: "⏳ تحتاج 3 جولات على الأقل لقياس الاتجاه" }[T.state];
  let trend = `<div class="stat-line"><b>${trendTxt}</b>${T.mu !== null ? ` — المتوسط السابق ${T.mu.toFixed(1)} غرفة، الآن ${ins.A}` : ""}</div>${spark(T.series)}<div class="sub">${T.series.map((v, i) => (i === T.series.length - 1 ? "الآن" : "ج" + (i + 1)) + ": " + v).join(" • ")}</div>`;
  if (ins.cluster) trend += `<div class="stat-line">${ins.cluster.p < 0.05 ? "🧬 <b>البق متجمّع بين الجيران</b>" : "🎲 توزيع البق يشبه الصدفة"} — أزواج متجاورة: ${ins.cluster.obs} (متوقع بالصدفة ≈ ${ins.cluster.exp.toFixed(1)}).</div>`;
  else if (ins.A < 3) trend += `<div class="stat-line sub">اختبار التجمّع يحتاج 3 غرف بق فأكثر.</div>`;
  if (ins.relapse.ever >= 3) trend += `<div class="stat-line">🔁 الانتكاس: ${ins.relapse.rel} من ${ins.relapse.ever} غرف مصابة سابقاً (${pctTxt(ins.relapse.rel / ins.relapse.ever)}) رجع لها البق.</div>`;
  if (ins.ebList.length) trend += `<div class="stat-line">الأعلى خطراً تاريخياً: ${ins.ebList.map(c => `<button class="btn-ghost" style="padding:1px 7px" onclick="openRoom('${c}')">${c} ×${ins.eb[c].toFixed(1)}</button>`).join(" ")} <span class="sub">(× = كم ضعف المتوسط، بعد تلطيف الصدفة)</span></div>`;

  // الملاحظات
  const all = [];
  allCodes().forEach(c => state.rooms[c].notes.forEach(n => { if (!n.done) all.push({ c, n }); }));
  all.sort((a, b) => b.n.at - a.n.at);
  const closed = allCodes().reduce((s, c) => s + state.rooms[c].notes.filter(n => n.done).length, 0);
  const shown = showAllNotes ? all : all.slice(0, 8);
  const ageTxt = at => { const d = Math.floor((now - at) / DAY); return d < 1 ? "اليوم" : `قبل ${d} ي`; };
  const quick = ["طالب يشتكي", "رائحة", "فراش يحتاج فحص", "صيانة", "يحتاج متابعة", "غائب/مقفلة"];

  return `
  ${banner}

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between"><span class="title">📋 الأرقام (بدل الورقة)</span><span class="sub">اضغط أي رقم لترى غرفه</span></div>
    <div class="tile-grid">${tiles}</div>
    <div class="act" style="gap:7px">
      <div class="row between"><span class="t">${sd[1]} ${sd[2]} (${selRooms.length})</span>${selRooms.length ? `<button class="btn-ghost" onclick="copyList()">📋 نسخ القائمة</button>` : ""}</div>
      ${selRooms.length ? `<div class="chipset">${selRooms.map(chip).join("")}</div>` : `<div class="sub">لا توجد غرف في هذه الفئة ✅</div>`}
    </div>
  </section>

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between"><span class="title">🎯 قراراتك (مرتّبة بالأولوية)</span><button class="btn-ghost" onclick="copyDecide()">📋 نسخ</button></div>
    ${acts.length ? acts.map(a => `
      <div class="act ${a.lvl === "info" ? "" : a.lvl}">
        <div class="t">${a.ico} ${esc(a.title)}</div>
        <div class="sub" style="color:var(--ink);font-weight:700">${esc(a.why)}</div>
        ${a.rooms.length ? `<div class="chipset">${a.rooms.slice(0, 20).map(c => `<button onclick="openRoom('${c}')">${c}</button>`).join("")}${a.rooms.length > 20 ? `<span class="sub">+${a.rooms.length - 20}</span>` : ""}</div>` : ""}
      </div>`).join("") : `<div class="act"><div class="t">✅ لا قرارات عاجلة</div></div>`}
    <button class="btn-wa" style="min-height:44px;border-radius:12px" onclick="goDecideReport()">📲 أرسل «قرار اليوم» للواتساب</button>
  </section>

  <section class="card" style="display:flex;flex-direction:column;gap:6px">
    <span class="title">📐 الحجم الحقيقي (تقدير مع هامش خطأ)</span>
    ${size}
  </section>

  <section class="card" style="display:flex;flex-direction:column;gap:6px">
    <span class="title">📈 الاتجاه والانتشار</span>
    ${trend}
  </section>

  <section class="card" id="notes-card" style="display:flex;flex-direction:column;gap:7px">
    <div class="row between"><span class="title">📝 الملاحظات (${all.length} مفتوحة)</span>${closed ? `<span class="sub">${closed} منتهية</span>` : ""}</div>
    <div class="row" style="flex-wrap:nowrap">
      <input id="dn-room" type="text" inputmode="numeric" maxlength="3" value="${state.selRoom}" style="width:74px;flex-shrink:0;text-align:center" aria-label="رقم الغرفة" />
      <input id="dn-text" type="text" maxlength="140" placeholder="اكتب أو أملِ الملاحظة…" />
      <button class="btn-spray" style="flex-shrink:0" onclick="addNoteDecide()">حفظ</button>
    </div>
    <div class="chipset">${quick.map(q => `<button class="btn-ghost" onclick="fillNote('${q}')">${q}</button>`).join("")}</div>
    ${shown.map(({ c, n }) => `<div class="note-row ${now - n.at > 7 * DAY ? "old" : ""}"><button class="btn-ghost" onclick="openRoom('${c}')"><b>${c}</b></button><span class="nt">${esc(n.text)} <span class="sub">• ${ageTxt(n.at)}</span></span><button class="btn-ok" onclick="closeNote('${c}',${n.at})">✓</button></div>`).join("") || `<div class="sub">لا ملاحظات مفتوحة ✅</div>`}
    ${all.length > 8 ? `<button class="btn-ghost" onclick="toggleNotesAll()">${showAllNotes ? "إخفاء" : `عرض الكل (${all.length})`}</button>` : ""}
  </section>

  <section class="card">
    <details class="how"><summary>ℹ️ كيف حُسبت هذه الأرقام؟ (ولماذا أثق بها؟)</summary>
      <ul>
        <li><b>العدّ:</b> مباشر من علاماتك — لا تقدير فيه.</li>
        <li><b>النسبة والمدى (Wilson):</b> نسبة البق بين المفحوص مع هامش خطأ مناسب للعينات الصغيرة بدل القسمة العادية.</li>
        <li><b>ما قد يختبئ (Beta-Binomial):</b> يفترض أن غير المفحوص يشبه المفحوص؛ يضيق المدى كلما فحصت أكثر. إن كنت تفحص الغرف «المشبوهة» أولاً فالتقدير أعلى من الواقع.</li>
        <li><b>تركّز الدور (فوق-هندسي + تصحيح 6 أدوار):</b> هل عدد غرف البق في دور أكثر مما تعطيه الصدفة؟</li>
        <li><b>تجمّع الجيران (اختبار تبديل 2000 محاكاة):</b> هل المصابة متجاورة أكثر من الصدفة؟ لا يعرف شبكة الأنابيب أو الأثاث.</li>
        <li><b>الاتجاه (مخطط c):</b> هل رقم اليوم خارج المعتاد (متوسط ± 2–3 انحراف)؟ يُقاس بنهاية كل جولة، ويحتاج 3 جولات.</li>
        <li><b>الأعلى خطراً (Empirical Bayes):</b> يلطّف الصدفة: غرفة سُجّلت مرة لا تتفوق على غرفة تكررت.</li>
        <li><b>تنبيه:</b> كلها أدوات مساندة لقرارك، وليست حكماً نهائياً. العيّنة صغيرة (102 غرفة)، والقرار الميداني لك.</li>
      </ul>
    </details>
  </section>`;
}

function renderNav() {
  const tabs = [["walk", "🚶", "المشي"], ["decide", "🎯", "القرار"], ["round", "🗂️", "الخريطة"], ["stats", "📊", "الأرقام"], ["wa", "📲", "واتساب"]];
  document.getElementById("nav-inner").innerHTML = tabs.map(([id, ico, lbl]) =>
    `<button class="nav-btn ${state.view === id ? "active" : ""}" onclick="setView('${id}')"><span style="font-size:16px">${ico}</span><span>${lbl}</span></button>`
  ).join("");
}

function render() {
  const app = document.getElementById("app");
  if (state.view === "walk") app.innerHTML = renderWalk();
  else if (state.view === "decide") app.innerHTML = renderDecide();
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
window.setTile = k => { decideSel = k; buzz(6); render(); };
window.copyList = () => {
  const L = roomLists(), d = TILE_DEFS.find(t => t[0] === decideSel);
  copyText(`${d[1]} ${d[2]} (${L[decideSel].length}): ${L[decideSel].join("، ") || "—"}`, "📋 نُسخت القائمة");
};
window.copyDecide = () => copyText(buildDecideReport(), "📋 نُسخ قرار اليوم");
window.addNoteDecide = () => {
  const toEn = s => String(s || "").replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d));
  const rc = toEn((document.getElementById("dn-room") || {}).value).trim();
  const tx = ((document.getElementById("dn-text") || {}).value || "").trim();
  if (!VALID_CODES.has(rc)) { notify("رقم الغرفة غير صحيح", "warn"); return; }
  if (!tx) { notify("اكتب الملاحظة أولاً", "warn"); return; }
  pushUndo(`ملاحظة ${rc}`);
  const arr = state.rooms[rc].notes;
  arr.push({ text: tx.slice(0, 140), at: Date.now(), done: false });
  while (arr.length > 15) { const i = arr.findIndex(n => n.done); arr.splice(i >= 0 ? i : 0, 1); }
  save(); notify(`📝 حُفظت لغرفة ${rc}`, "ok", true); render();
};
window.fillNote = t => { const el = document.getElementById("dn-text"); if (el) { el.value = t; el.focus(); } };
window.closeNote = (code, at) => {
  const n = state.rooms[code] && state.rooms[code].notes.find(x => x.at === at && !x.done);
  if (!n) return;
  pushUndo(`إغلاق ملاحظة ${code}`);
  n.done = true; n.doneAt = Date.now();
  save(); notify(`✅ أُغلقت ملاحظة ${code}`, "ok", true); render();
};
window.toggleNotesAll = () => { showAllNotes = !showAllNotes; render(); };
window.goNote = () => {
  state.view = "decide"; save(); render();
  setTimeout(() => { const el = document.getElementById("dn-text"); if (el) { el.scrollIntoView({ block: "center" }); el.focus(); } }, 60);
};
window.goDecideReport = () => { state.waMode = "decide"; setView("wa"); };
window.saveNote = code => {
  const el = document.getElementById("note-in");
  if (!el || !el.value.trim()) return;
  pushUndo(`ملاحظة ${code}`);
  state.rooms[code].notes.push({ text: el.value.trim().slice(0, 140), at: Date.now(), done: false });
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
