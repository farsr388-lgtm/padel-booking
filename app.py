"""
سكن جامعة 3 | یونیورسٹی ہاسٹل 3
نسخة مترجمة بالكامل (عربي + أوردو في كل الواجهة والتقارير بلا استثناء) — v24
محلي 100% (بدون سحابة • بدون تسجيل دخول | مکمل لوکل — بغیر کلاؤڈ)
7 أدوار × 19 غرفة = 133 غرفة (101–119 إلى 701–719)
(ملاحظة: إذا أردت د5 = 10 غرف فقط 701–710 غيّر "count": 19 في سطر د5 إلى 10 و assert إلى 124)

التشغيل:
    streamlit run sakan_rounds_v24_clean.py

اختياري (.streamlit/secrets.toml):
    WHATSAPP_PHONE = "9665XXXXXXXX"
"""

import json
import re

import streamlit as st
import streamlit.components.v1 as components

# مصدر الحقيقة الواحد للسكن: 7 أدوار × 19 غرفة = 133 غرفة
FLOORS_DEF = (
    {"code": "7", "short": "د5", "shortUr": "م5",   "name": "الدور الخامس", "urdu": "پانچویں منزل (700)", "start": 701, "count": 19},
    {"code": "6", "short": "د4", "shortUr": "م4",   "name": "الدور الرابع", "urdu": "چوتھی منزل (600)",   "start": 601, "count": 19},
    {"code": "5", "short": "د3", "shortUr": "م3",   "name": "الدور الثالث", "urdu": "تیسری منزل (500)",   "start": 501, "count": 19},
    {"code": "4", "short": "د2", "shortUr": "م2",   "name": "الدور الثاني", "urdu": "دوسری منزل (400)",   "start": 401, "count": 19},
    {"code": "3", "short": "د1", "shortUr": "م1",   "name": "الدور الأول",  "urdu": "پہلی منزل (300)",    "start": 301, "count": 19},
    {"code": "2", "short": "M",  "shortUr": "ایم",  "name": "الدور M",      "urdu": "ایم فلور (200)",     "start": 201, "count": 19},
    {"code": "1", "short": "M2", "shortUr": "ایم2", "name": "الدور M2",     "urdu": "ایم ٹو فلور (100)",  "start": 101, "count": 19},
)
assert sum(f["count"] for f in FLOORS_DEF) == 133


def _wa_phone() -> str:
    try:
        raw = str(st.secrets.get("WHATSAPP_PHONE", "")).strip()
    except Exception:
        raw = ""
    return re.sub(r"\D", "", raw)


st.set_page_config(
    page_title="سكن جامعة 3 | یونیورسٹی ہاسٹل 3",
    page_icon="🧹",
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
<title>سكن جامعة 3 | یونیورسٹی ہاسٹل 3</title>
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
    --conf: #06b6d4;
    --conf-bg: rgba(6, 182, 212, 0.19);
    --clean: #fbbf24;
    --clean-bg: rgba(251, 191, 36, 0.17);
    --heater: #f97316;
    --heater-bg: rgba(249, 115, 22, 0.18);
    --both: #fb7185;
    --both-bg: rgba(251, 113, 133, 0.18);
    --pest: #c084fc;
    --pest-bg: rgba(192, 132, 252, 0.18);
    --fault: #38bdf8;
    --fault-bg: rgba(56, 189, 248, 0.18);
    --trans: #818cf8;
    --trans-bg: rgba(129, 140, 248, 0.16);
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
    --conf: #0e7490;
    --conf-bg: rgba(6, 182, 212, 0.16);
    --clean: #b45309;
    --clean-bg: rgba(245, 158, 11, 0.16);
    --heater: #c2410c;
    --heater-bg: rgba(234, 88, 12, 0.14);
    --both: #be123c;
    --both-bg: rgba(225, 29, 72, 0.13);
    --pest: #7e22ce;
    --pest-bg: rgba(168, 85, 247, 0.13);
    --fault: #0369a1;
    --fault-bg: rgba(14, 165, 233, 0.13);
    --trans: #4338ca;
    --trans-bg: rgba(79, 70, 229, 0.11);
    --urg: #be123c;
    --urg-bg: rgba(225, 29, 72, 0.12);
  }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body {
    margin: 0; padding: 0 0 28px 0;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Arabic", "Noto Naskh Arabic", "Noto Sans Arabic", "Geeza Pro", "Segoe UI", Tahoma, "Cairo", sans-serif;
    background: var(--bg); color: var(--ink);
    line-height: 1.48; overflow-x: hidden;
  }
  .ur {
    display: block;
    font-size: 0.78em;
    font-weight: 700;
    opacity: 0.92;
    line-height: 1.28;
    margin-top: 1px;
  }
  .ur-i {
    font-size: 0.88em;
    opacity: 0.92;
    font-weight: 700;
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
  .handoff-card { border: 1.5px solid var(--fault); }
  .row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .between { justify-content: space-between; }
  .title { font-size: 14.5px; font-weight: 900; margin: 0; line-height: 1.35; }
  .sub { font-size: 11px; color: var(--muted); font-weight: 700; line-height: 1.45; }

  button, a.btn-link {
    font-family: inherit; cursor: pointer; color: var(--ink);
    background: var(--surface-2); border: 1.5px solid var(--line);
    border-radius: 12px; padding: 8px 9px; font-size: 12.5px; font-weight: 800;
    text-decoration: none; display: inline-flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 1px;
    text-align: center; line-height: 1.25; overflow-wrap: break-word;
  }
  button.inl, a.btn-link.inl { flex-direction: row; gap: 4px; }
  button:active, a.btn-link:active { transform: scale(0.96); }
  button:disabled { opacity: 0.4; cursor: not-allowed; }
  .btn-ok { background: var(--ok); color: #022c22; border-color: var(--ok); font-weight: 900; }
  .btn-wa { background: #25D366; color: #022c22; border-color: #25D366; font-weight: 900; }
  .btn-fault { background: var(--fault); color: #082f49; border-color: var(--fault); font-weight: 900; }
  .btn-urg { background: var(--urg-bg); color: var(--urg); border-color: var(--urg); }
  .btn-save { background: var(--fault-bg); color: var(--fault); border-color: var(--fault); font-weight: 900; }
  .btn-ghost { background: transparent; border-color: var(--line); color: var(--muted); padding: 4px 8px; font-size: 11px; }
  .tab-btn { min-height: 48px; font-size: 13px; font-weight: 900; border-radius: 12px; background: var(--surface-2); color: var(--muted); }
  .tab-btn.active { background: var(--ok); color: #022c22; border-color: var(--ok); }

  .pill {
    display: inline-flex; align-items: center; gap: 3px;
    border-radius: 999px; padding: 2px 7px; font-size: 10px; font-weight: 800;
    border: 1px solid var(--line); background: var(--surface-2); color: var(--muted);
    line-height: 1.3;
  }
  .p-ok { color: var(--ok); border-color: var(--ok); background: var(--ok-bg); }
  .p-clean { color: var(--clean); border-color: var(--clean); background: var(--clean-bg); }
  .p-heater { color: var(--heater); border-color: var(--heater); background: var(--heater-bg); }
  .p-conf { color: var(--conf); border-color: var(--conf); background: var(--conf-bg); }
  .p-basket { color: var(--basket); border-color: var(--basket); background: var(--basket-bg); }
  .p-both { color: var(--both); border-color: var(--both); background: var(--both-bg); }
  .p-pest { color: var(--pest); border-color: var(--pest); background: var(--pest-bg); }
  .p-fault { color: var(--fault); border-color: var(--fault); background: var(--fault-bg); }
  .p-trans { color: var(--trans); border-color: var(--trans); background: var(--trans-bg); }
  .p-urg { color: var(--urg); border-color: var(--urg); background: var(--urg-bg); }

  .floor-bar { display: grid; grid-template-columns: repeat(7, minmax(0,1fr)); gap: 3px; }
  .floor-btn { padding: 5px 1px; gap: 0; font-size: 11px; border-radius: 10px; }
  .floor-btn.active { border: 2px solid var(--ok); background: var(--ok-bg); color: var(--ink); }
  .floor-btn .ur { font-size: 8.5px; margin-top: 0; }
  .floor-btn .cnt { font-size: 8.5px; color: var(--muted); font-weight: 700; margin-top: 1px; }
  .floor-btn .ind { font-size: 8.5px; font-weight: 900; color: var(--heater); line-height: 1; }
  .progress { height: 7px; border-radius: 999px; background: var(--surface-3); overflow: hidden; margin-top: 6px; }
  .progress > span { display: block; height: 100%; background: var(--ok); transition: width 180ms ease; }

  .walk-num { font-size: 62px; font-weight: 900; line-height: 1; letter-spacing: 1px; }
  .walk-ok { width: 100%; min-height: 76px; font-size: 19px; border-radius: 18px; background: var(--ok); color: #022c22; border: 2px solid var(--ok); font-weight: 900; }
  .walk-ok .ur { font-size: 13.5px; }
  .walk-grid { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 6px; }
  .walk-grid button { min-height: 64px; font-size: 11.5px; border-radius: 13px; padding: 6px 3px; }
  .worker-zone {
    border: 1px dashed var(--line-strong); border-radius: 13px; padding: 7px;
    display: flex; flex-direction: column; gap: 5px; background: var(--surface-2);
  }
  .worker-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .worker-grid button { min-height: 56px; font-size: 12px; border-radius: 12px; padding: 6px 4px; }

  .transfer-box {
    border: 1px dashed var(--line); border-radius: 11px; padding: 6px 8px;
    background: var(--surface-2);
  }
  .transfer-box[open] { border-color: var(--trans); background: var(--trans-bg); padding-bottom: 8px; }
  .transfer-box summary {
    font-size: 11.5px; color: var(--muted); font-weight: 800;
    cursor: pointer; list-style-position: inside; padding: 2px 0; line-height: 1.45;
  }
  .transfer-box[open] summary { color: var(--trans); }
  .transfer-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 6px; }
  .transfer-grid button { min-height: 46px; font-size: 12px; border-radius: 10px; padding: 5px 6px; }

  .clean-chips-box {
    background: var(--clean-bg); border: 1px dashed var(--clean); border-radius: 12px;
    padding: 7px 8px; display: flex; flex-direction: column; gap: 6px;
  }
  .chips-wrap { display: flex; flex-wrap: wrap; gap: 5px; }
  .chip-btn {
    padding: 5px 9px; font-size: 11px; border-radius: 14px;
    background: var(--surface); border: 1px solid var(--line); color: var(--ink);
  }
  .chip-btn .ur { font-size: 9.5px; }
  .chip-btn.on { background: var(--clean); color: #1c1917; border-color: var(--clean); font-weight: 900; }

  .note-box { display: flex; flex-direction: column; gap: 6px; }

  .on-ok { background: var(--ok-bg); border: 2px solid var(--ok); color: var(--ok); }
  .on-locked { background: var(--locked-bg); border: 2px dashed var(--locked); color: var(--ok); }
  .on-clean { background: var(--clean-bg); border: 2px solid var(--clean); color: var(--clean); }
  .on-heater { background: var(--heater-bg); border: 2px solid var(--heater); color: var(--heater); }
  .on-conf { background: var(--conf-bg); border: 2px solid var(--conf); color: var(--conf); }
  .on-both { background: var(--both-bg); border: 2px solid var(--both); color: var(--both); }
  .on-basket { background: var(--basket-bg); border: 2px solid var(--basket); color: var(--basket); }
  .on-pest { background: var(--pest-bg); border: 2px solid var(--pest); color: var(--pest); }
  .on-fault { background: var(--fault-bg); border: 2px solid var(--fault); color: var(--fault); }
  .on-trans { background: var(--trans-bg); border: 2px solid var(--trans); color: var(--trans); }
  .pin-on { background: var(--clean-bg); border-color: var(--clean); color: var(--clean); }

  .dots { display: flex; gap: 5px; justify-content: center; align-items: center; flex-wrap: wrap; }
  .dot { min-width: 38px; height: 28px; border-radius: 9px; font-size: 11px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center; border: 1.5px solid var(--line); background: var(--surface-2); padding: 0 4px; flex-direction: row; }
  .dot.cur { border-color: var(--ink); box-shadow: 0 0 0 2px var(--ink) inset; }
  .dot.d-ok { background: var(--ok-bg); border-color: var(--ok); }
  .dot.d-bad { background: var(--heater-bg); border-color: var(--heater); }
  .dot.d-work { background: var(--pest-bg); border-color: var(--pest); border-style: dotted; }
  .dot.d-lock { background: var(--locked-bg); border-style: dashed; border-color: var(--locked); }

  .room-grid { display: grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap: 5px; }
  .rm { min-height: 48px; padding: 5px 2px; border-radius: 11px; gap: 1px; font-size: 13px; font-weight: 900; }
  .rm .tag { font-size: 8.5px; font-weight: 800; line-height: 1; }
  .rm.st-ok { background: var(--ok-bg); border-color: var(--ok); }
  .rm.st-locked { background: var(--locked-bg); border-color: var(--locked); border-style: dashed; }
  .rm.st-conf { background: var(--conf-bg); border-color: var(--conf); }
  .rm.st-basket { background: var(--basket-bg); border-color: var(--basket); }
  .rm.st-clean { background: var(--clean-bg); border-color: var(--clean); border-width: 2px; }
  .rm.st-heater { background: var(--heater-bg); border-color: var(--heater); border-width: 2px; }
  .rm.st-both { background: var(--both-bg); border-color: var(--both); border-width: 2px; }
  .rm.st-pest { background: var(--pest-bg); border-color: var(--pest); border-style: dashed; }
  .rm.st-fault { background: var(--fault-bg); border-color: var(--fault); border-style: dashed; }
  .rm.st-trans { background: var(--trans-bg); border-color: var(--trans); border-style: dashed; }
  .rm.st-sel { box-shadow: 0 0 0 2.5px var(--ink); }

  .legend { display: flex; flex-wrap: wrap; gap: 7px; font-size: 10px; color: var(--muted); font-weight: 700; margin-top: 6px; justify-content: center; }
  .legend i { display: inline-block; width: 8px; height: 8px; border-radius: 999px; margin-left: 3px; vertical-align: middle; }

  .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 6px; }
  @media (max-width: 520px) { .kpi-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
  .kpi { background: var(--surface-2); border: 1px solid var(--line); border-radius: 12px; padding: 8px 6px; text-align: center; }
  .kpi .lbl { font-size: 10px; color: var(--muted); font-weight: 700; line-height: 1.3; }
  .kpi .val { font-size: 15.5px; font-weight: 900; line-height: 1.25; margin-top: 2px; }
  .kpi .mini { font-size: 9.5px; color: var(--muted); font-weight: 700; line-height: 1.3; margin-top: 2px; }

  .mode-bar { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 6px; }
  .mode-bar button { min-height: 50px; font-size: 12px; padding: 6px 6px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 6px; }
  .nav-bottom { display: grid; grid-template-columns: 1fr 1fr 1.25fr; gap: 6px; }
  .nav-bottom button { padding: 7px 6px; font-size: 11.5px; min-height: 46px; }
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 10.5px; min-width: 490px; }
  th, td { border: 1px solid var(--line); padding: 6px 4px; text-align: center; }
  th { background: var(--surface-2); font-weight: 900; line-height: 1.25; }
  th .ur { font-size: 9px; font-weight: 700; color: var(--muted); }
  td:first-child, th:first-child { text-align: right; }

  .pend-row {
    display: flex; flex-direction: column; gap: 6px;
    background: var(--surface-2); border: 1.5px solid var(--line);
    border-radius: 12px; padding: 8px 9px;
  }
  .pend-row.due { border-color: var(--urg); background: var(--urg-bg); }
  .pend-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; }
  .pend-acts { display: flex; gap: 5px; flex-wrap: wrap; }
  .pend-acts button { padding: 6px 9px; font-size: 11.5px; border-radius: 10px; flex: 1; min-width: 110px; min-height: 46px; }
  .rev-sub { font-size: 12px; font-weight: 900; margin-top: 2px; display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; }
  .inline-note summary { font-size: 11px; color: var(--muted); font-weight: 800; cursor: pointer; padding: 2px 0; }
  .inline-note .note-add-row { display: flex; gap: 5px; margin-top: 5px; align-items: center; }

  input[type="text"], textarea {
    width: 100%; font-family: inherit; font-size: 13px; font-weight: 700;
    background: var(--surface-2); color: var(--ink);
    border: 1.5px solid var(--line); border-radius: 11px; padding: 8px 10px;
  }
  textarea.code-box {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 11.5px; direction: ltr; text-align: left;
  }
  input[type="checkbox"] { accent-color: var(--ok); width: 16px; height: 16px; vertical-align: middle; flex-shrink: 0; }
  pre.wa {
    margin: 0; background: var(--bg); border: 1px solid var(--line);
    border-radius: 12px; padding: 12px; font-family: inherit; font-size: 12.5px;
    white-space: pre-wrap; line-height: 1.75; max-height: 380px; overflow-y: auto;
  }
  .note-row { display: flex; align-items: center; gap: 6px; background: var(--surface-2); border: 1px solid var(--line); border-radius: 10px; padding: 5px 8px; font-size: 12px; font-weight: 700; }
  .note-row .nt { flex: 1; }
  .seg { display: inline-flex; gap: 4px; flex-shrink: 0; }
  .seg-full { display: grid; grid-template-columns: repeat(3, 1fr); width: 100%; }
  .seg button { padding: 5px 7px; font-size: 11px; border-radius: 9px; min-height: 40px; }
  .seg button.active { background: var(--ok-bg); border-color: var(--ok); color: var(--ok); }
  .seg button.active-c { background: var(--clean-bg); border-color: var(--clean); color: var(--clean); }
  .seg button.active-w { background: var(--pest-bg); border-color: var(--pest); color: var(--pest); }

  .handoff-warn {
    background: var(--heater-bg); border: 1px dashed var(--heater); color: var(--ink);
    border-radius: 10px; padding: 6px 9px; font-size: 11px; font-weight: 800; line-height: 1.55;
  }
  .warn-banner {
    background: var(--urg-bg); border: 1.5px solid var(--urg); color: var(--urg);
    border-radius: 11px; padding: 8px 10px; font-size: 11.5px; font-weight: 800; text-align: center; line-height: 1.5;
  }
  .due-banner {
    width: 100%; background: var(--urg-bg); border: 1.5px solid var(--urg); color: var(--urg);
    border-radius: 11px; padding: 8px 10px; font-size: 11.5px; font-weight: 900; text-align: center;
  }
  .trend-box {
    background: var(--surface-2); border: 1px solid var(--line);
    border-radius: 12px; padding: 9px 11px; font-size: 12px; font-weight: 700; line-height: 1.75;
  }
  .sep-line { height: 1px; background: var(--line); margin: 2px 0; }
  .toast-bar {
    position: fixed; top: 104px; left: 50%; transform: translateX(-50%); z-index: 70;
    max-width: 92vw; min-width: 240px; background: var(--surface-2);
    border: 1.5px solid var(--ok); border-radius: 13px; padding: 8px 12px;
    font-size: 12px; font-weight: 800; display: flex; align-items: center; justify-content: space-between; gap: 10px;
    box-shadow: 0 8px 24px rgba(0,0,0,.4); line-height: 1.4;
  }
  .toast-bar.warn { border-color: var(--heater); }
  .overlay {
    position: fixed; inset: 0; z-index: 80; background: rgba(2,6,23,.76);
    display: flex; align-items: center; justify-content: center; padding: 14px;
  }
  .modal {
    width: 100%; max-width: 420px; background: var(--surface);
    border: 1.5px solid var(--line-strong); border-radius: 16px; padding: 15px;
    display: flex; flex-direction: column; gap: 10px;
  }
  .modal-body { font-size: 12px; color: var(--ink); font-weight: 700; line-height: 1.7; white-space: pre-line; }
  details summary { cursor: pointer; font-size: 13px; font-weight: 900; line-height: 1.45; }
  .hidden { display: none !important; }
  .worker-strip {
    background: var(--surface-2); border: 1px dashed var(--line); border-radius: 11px;
    padding: 7px 10px; font-size: 11px; font-weight: 800; display: flex; justify-content: space-between; align-items: center; gap: 6px; flex-wrap: wrap;
  }
</style>
</head>
<body>

<div id="toast-root"></div>
<div id="modal-root"></div>
<header class="top-nav"><div id="top-inner" class="top-inner"></div></header>
<main id="app" class="wrap"></main>
<input id="json-in" type="file" accept=".json,application/json" class="hidden" />

<script>
(() => {
"use strict";

const CFG = __CFG_JSON__;
const FLOORS = CFG.floors;
const TOTAL_ROOMS = FLOORS.reduce((a, f) => a + f.count, 0); // 133
const VALID_CODES = new Set();
const FLOOR_BY_CODE = {};
const floorCodes = fl => Array.from({ length: fl.count }, (_, i) => String(fl.start + i));
FLOORS.forEach(f => floorCodes(f).forEach(c => { VALID_CODES.add(c); FLOOR_BY_CODE[c] = f; }));

const STORE_KEY = "sakan_u3_clean_v24";
const MAX_HISTORY = 120;
const HEATER_STATES = ["none", "pending", "confiscated", "basket"];
const TRANSFER_STATES = ["none", "internal", "external"];
const TRANSFER_LABELS = {
  internal: "تحويل داخلي | اندرونی تبادلہ",
  external: "تحويل خارجي | بیرونی تبادلہ"
};
const ACT_LABELS = {
  ok: "سليمة / ٹھیک",
  locked: "مقفلة / بند کمرہ",
  clean: "نظافة / صفائی",
  heater_pending: "بانتظار التسليم / حوالے کا انتظار",
  heater_confiscated: "تم المصادرة / ضبط ہو گیا",
  heater_basket: "بالسبت / ٹوکری میں",
  both: "سخان+نظافة / ہیٹر + صفائی",
  pest: "مبيد / اسپرے",
  fault: "صيانة عامة / عام خرابی"
};
const PEST_REVIEW_DAYS = 3;
const DAY_MS = 86400000;
const CLEAN_PRESETS = [
  { ar: "أكل / بقايا", ur: "کھانا / بچا ہوا کھانا" },
  { ar: "نفايات / زبالة", ur: "کچرا / کوڑا" },
  { ar: "ترتيب / فرش", ur: "ترتیب / بستر" },
  { ar: "ملابس متناثرة", ur: "بکھرے کپڑے" },
  { ar: "رائحة / تهوية", ur: "بدبو / ہوا کا گزر" },
  { ar: "حمام / أرضية", ur: "غسل خانہ / فرش" },
  { ar: "أغراض / كراتين", ur: "سامان / ڈبے" }
];
const CLEAN_PRESET_MAP = Object.fromEntries(CLEAN_PRESETS.map(p => [p.ar, p.ur]));
const fmtCleanNote = txt => CLEAN_PRESET_MAP[txt] ? `${txt} (${CLEAN_PRESET_MAP[txt]})` : txt;
const bi = (ar, ur) => `${ar}<span class="ur">${ur}</span>`;

// =============================================================================
// 1. نموذج البيانات والحفظ المحلي الآمن (مع ترقية تلقائية لبيانات v24 السابقة)
// =============================================================================
function blankRoom(code, floor) {
  return {
    code, floor,
    okClear: false,
    locked: false,
    clean: false,
    cleanAt: null,
    cleanChecks: 0,
    cleanCarried: false,
    heaterStatus: "none", // none | pending | confiscated | basket
    pendingAt: null,
    resolvedAt: null,
    transfer: "none",     // none | internal | external
    transferAt: null,
    pest: false,
    pestAt: null,
    pestChecks: 0,
    pestCarried: false,
    fault: false,
    notes: [] // { id, text, target: "clean" | "sup" | "worker" }
  };
}

function defaultState() {
  const rooms = {};
  FLOORS.forEach(f => floorCodes(f).forEach(c => { rooms[c] = blankRoom(c, f.code); }));
  return {
    ver: 24,
    theme: "dark",
    view: "walk",         // walk | wa
    roundNum: 1,
    floor: "7",
    selRoom: "701",
    showMap: false,
    pinRoom: false,
    justiceShield: true,
    cleanReviewDays: 5,   // 5 أو 6 أيام لمراجعة النظافة
    noteTarget: "clean",  // clean | sup | worker
    waMode: "sup",        // sup | worker | heaters | handoff
    lastBackupAt: null,
    history: [],
    rooms
  };
}

function safeParse(txt) {
  return JSON.parse(txt, (k, v) => (k === "__proto__" || k === "constructor" || k === "prototype") ? undefined : v);
}

function normalizeState(raw) {
  const out = defaultState();
  if (!raw || typeof raw !== "object") return out;
  const now = Date.now();
  out.theme = raw.theme === "light" ? "light" : "dark";
  out.view = ["walk", "wa"].includes(raw.view) ? raw.view : "walk";
  out.roundNum = Math.max(1, Number(raw.roundNum) || 1);
  out.floor = FLOORS.some(f => f.code === String(raw.floor)) ? String(raw.floor) : "7";
  out.selRoom = VALID_CODES.has(String(raw.selRoom)) ? String(raw.selRoom) : String((FLOORS.find(f => f.code === out.floor) || FLOORS[0]).start);
  out.showMap = Boolean(raw.showMap);
  out.pinRoom = Boolean(raw.pinRoom);
  out.justiceShield = raw.justiceShield !== false;
  out.cleanReviewDays = Number(raw.cleanReviewDays) === 6 ? 6 : 5;
  out.noteTarget = ["clean", "sup", "worker"].includes(raw.noteTarget) ? raw.noteTarget : "clean";
  out.waMode = ["sup", "worker", "heaters", "handoff"].includes(raw.waMode) ? raw.waMode : "sup";
  out.lastBackupAt = Number(raw.lastBackupAt) || null;

  if (Array.isArray(raw.history)) {
    out.history = raw.history.slice(0, MAX_HISTORY).map(h => ({
      round: Math.max(1, Number(h?.round) || 1),
      at: Number(h?.at) || now,
      date: String(h?.date || "").slice(0, 20),
      supVisited: Math.max(0, Number(h?.supVisited) || 0),
      locked: Math.max(0, Number(h?.locked) || 0),
      safetyPct: (h?.safetyPct === null || h?.safetyPct === undefined) ? null : Number(h.safetyPct),
      cleanOnly: Math.max(0, Number(h?.cleanOnly) || 0),
      heaterPending: Math.max(0, Number(h?.heaterPending ?? h?.heaterOnly) || 0),
      both: Math.max(0, Number(h?.both) || 0),
      confiscated: Math.max(0, Number(h?.confiscated) || 0),
      baskets: Math.max(0, Number(h?.baskets) || 0),
    }));
  }

  if (raw.rooms && typeof raw.rooms === "object") {
    VALID_CODES.forEach(c => {
      const r = raw.rooms[c];
      if (!r || typeof r !== "object") return;
      const d = out.rooms[c];
      d.okClear = Boolean(r.okClear);
      d.locked = Boolean(r.locked);
      d.clean = Boolean(r.clean);
      d.cleanAt = d.clean ? (Number(r.cleanAt) || now) : null;
      d.cleanChecks = d.clean ? Math.max(1, Number(r.cleanChecks) || 1) : 0;
      d.cleanCarried = d.clean ? Boolean(r.cleanCarried) : false;

      if (HEATER_STATES.includes(r.heaterStatus)) {
        d.heaterStatus = r.heaterStatus;
      } else if (r.basket) {
        d.heaterStatus = "basket";
      } else if (r.heater) {
        d.heaterStatus = "pending";
      } else {
        d.heaterStatus = "none";
      }
      d.pendingAt = Number(r.pendingAt) || null;
      d.resolvedAt = Number(r.resolvedAt) || null;

      d.transfer = TRANSFER_STATES.includes(r.transfer) ? r.transfer : "none";
      d.transferAt = d.transfer !== "none" ? (Number(r.transferAt) || null) : null;

      d.pest = Boolean(r.pest);
      d.pestAt = d.pest ? (Number(r.pestAt) || now) : null;
      d.pestChecks = d.pest ? Math.max(1, Number(r.pestChecks) || 1) : 0;
      d.pestCarried = d.pest ? Boolean(r.pestCarried) : false;
      d.fault = Boolean(r.fault);

      if (Array.isArray(r.notes)) {
        d.notes = r.notes.slice(-15).map((n, idx) => ({
          id: Number(n?.id) || (idx + 1),
          text: String(n?.text || "").slice(0, 140),
          target: ["clean", "sup", "worker"].includes(n?.target) ? n.target : "sup"
        })).filter(n => n.text);
      }
    });
  }
  return out;
}

function nextNoteId(stObj) {
  let mx = 100;
  VALID_CODES.forEach(c => {
    stObj.rooms[c].notes.forEach(n => { if (n.id > mx) mx = n.id; });
  });
  return mx + 1;
}

let storageError = false;
let storageKB = 0;
let cachedHandoff = null;
let handoffReqId = 0;
let showHandoffBox = false;

function loadState() {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (!raw) return defaultState();
    storageKB = Math.round((new Blob([raw]).size / 1024) * 10) / 10;
    return normalizeState(safeParse(raw));
  } catch (e) {
    storageError = true;
    return defaultState();
  }
}

let state = loadState();
let noteSeq = nextNoteId(state);
document.documentElement.setAttribute("data-theme", state.theme);

function save(invalidateHandoff = true) {
  if (invalidateHandoff) cachedHandoff = null;
  try {
    const txt = JSON.stringify(state);
    localStorage.setItem(STORE_KEY, txt);
    storageKB = Math.round((new Blob([txt]).size / 1024) * 10) / 10;
    storageError = false;
  } catch (e) {
    storageError = true;
  }
}

let walkSkipped = new Set();
let walkReview = false;
let undoStack = [];
let toastTimer = null;
let activeModal = null;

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

function fmtShortDate(ts) { return fmtGregDate(ts).slice(0, 5); }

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

function riyadhDayNum(ts) {
  try {
    const p = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Asia/Riyadh", year: "numeric", month: "2-digit", day: "2-digit"
    }).formatToParts(new Date(ts));
    const y = Number(p.find(x => x.type === "year").value);
    const m = Number(p.find(x => x.type === "month").value);
    const d = Number(p.find(x => x.type === "day").value);
    return Math.floor(Date.UTC(y, m - 1, d) / DAY_MS);
  } catch (e) {
    const dt = new Date(ts);
    return Math.floor(Date.UTC(dt.getFullYear(), dt.getMonth(), dt.getDate()) / DAY_MS);
  }
}

function daysElapsed(fromTs, nowTs = Date.now()) {
  if (!fromTs) return 0;
  return Math.max(0, riyadhDayNum(nowTs) - riyadhDayNum(fromTs));
}

function dueDateShort(fromTs, cycleDays) {
  return fmtShortDate((fromTs || Date.now()) + cycleDays * DAY_MS);
}

function dayWordBi(n) {
  const ar = n === 1 ? "يوم واحد" : n === 2 ? "يومين" : (n >= 3 && n <= 10) ? `${n} أيام` : `${n} يوم`;
  return `${ar} (${n} دن)`;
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

function textBar(done, total) {
  if (!total || done <= 0) return "[□□□□□]";
  if (done >= total) return "[■■■■■]";
  const filled = Math.min(4, Math.round((done / total) * 5));
  return "[" + "■".repeat(filled) + "□".repeat(5 - filled) + "]";
}

function pushUndo(label) {
  undoStack.push({
    label,
    snap: clone({ rooms: state.rooms, selRoom: state.selRoom, floor: state.floor, cleanReviewDays: state.cleanReviewDays })
  });
  if (undoStack.length > 30) undoStack.shift();
}

function doUndo() {
  const prev = undoStack.pop();
  if (!prev) return;
  state.rooms = prev.snap.rooms;
  state.selRoom = prev.snap.selRoom;
  state.floor = prev.snap.floor;
  state.cleanReviewDays = prev.snap.cleanReviewDays || 5;
  walkReview = true;
  save();
  notify(`↩️ تم التراجع عن: ${prev.label} | واپسی ہو گئی`);
  render();
}

function notify(msg, kind = "ok", withUndo = false) {
  const root = document.getElementById("toast-root");
  if (!root) return;
  clearTimeout(toastTimer);
  root.innerHTML = `<div class="toast-bar ${kind === "warn" ? "warn" : ""}"><span>${esc(msg)}</span>${withUndo ? `<button id="undo-t" class="btn-ghost" style="color:var(--ok);border-color:var(--ok)">${bi("↩️ تراجع", "واپسی")}</button>` : ""}</div>`;
  if (withUndo) document.getElementById("undo-t").onclick = doUndo;
  toastTimer = setTimeout(() => { if (root) root.innerHTML = ""; }, 3000);
}

// =============================================================================
// 2. دوال الفصل الدقيق وحساب قوائم «انتظار المراجعة» (3 أيام مبيد / 5-6 أيام نظافة)
// =============================================================================
const isPendingHeater = r => r.heaterStatus === "pending";
const isCollectedHeater = r => r.heaterStatus === "confiscated" || r.heaterStatus === "basket";
const hasSupIssue = r => Boolean(r.clean || isPendingHeater(r));
const isSupVisited = r => Boolean(r.okClear || r.locked || (r.clean && !r.cleanCarried) || r.heaterStatus !== "none");
const isAnyVisited = r => Boolean(isSupVisited(r) || (r.pest && !r.pestCarried) || r.fault);

function cleanNotesOf(r) { return r.notes.filter(n => n.target === "clean"); }
function workerNotesOf(r) { return r.notes.filter(n => n.target === "worker"); }

function computeStats(stObj = state) {
  const now = Date.now();
  const cDays = stObj.cleanReviewDays || 5;
  const s = {
    supVisited: 0, locked: 0, safeCount: 0, safetyDenom: 0,
    cleanOnly: [], heaterPendingOnly: [], both: [],
    confiscated: [], baskets: [],
    transfersInternal: [], transfersExternal: [], transfersTotal: 0,
    lockedList: [], supUnvisited: [], supNotes: [], cleanNotesByRoom: {},
    pests: [], faults: [], workerNotes: [],
    pestReviews: [], cleanReviews: [],
    duePestCount: 0, dueCleanCount: 0, dueTotal: 0,
    anyVisited: 0,
    byFloor: {}
  };
  FLOORS.forEach(f => {
    s.byFloor[f.code] = {
      floor: f, anyVisited: 0, supVisited: 0, locked: 0,
      cleanOnly: [], heaterPendingOnly: [], both: [],
      confiscated: [], baskets: [], supIssueTotal: 0,
      unvisited: []
    };
  });

  VALID_CODES.forEach(c => {
    const r = stObj.rooms[c], bf = s.byFloor[r.floor];
    if (isAnyVisited(r)) { s.anyVisited++; bf.anyVisited++; }
    else { bf.unvisited.push(c); }

    if (isSupVisited(r)) {
      s.supVisited++; bf.supVisited++;
      if (!r.locked) {
        s.safetyDenom++;
        if (!hasSupIssue(r)) s.safeCount++;
      }
    } else {
      s.supUnvisited.push(c);
    }

    if (r.locked) { s.locked++; bf.locked++; s.lockedList.push(c); }
    if (r.heaterStatus === "confiscated") { s.confiscated.push(c); bf.confiscated.push(c); }
    if (r.heaterStatus === "basket") { s.baskets.push(c); bf.baskets.push(c); }

    if (r.transfer === "internal") s.transfersInternal.push(c);
    else if (r.transfer === "external") s.transfersExternal.push(c);

    const hPend = isPendingHeater(r);
    if (r.clean && hPend) { s.both.push(c); bf.both.push(c); bf.supIssueTotal++; }
    else if (r.clean) { s.cleanOnly.push(c); bf.cleanOnly.push(c); bf.supIssueTotal++; }
    else if (hPend) { s.heaterPendingOnly.push(c); bf.heaterPendingOnly.push(c); bf.supIssueTotal++; }

    if (r.clean) {
      const passed = daysElapsed(r.cleanAt || now, now);
      const left = Math.max(0, cDays - passed);
      const due = passed >= cDays;
      if (due) s.dueCleanCount++;
      s.cleanReviews.push({
        code: c, passed, left, due,
        checks: r.cleanChecks || 1,
        carried: Boolean(r.cleanCarried),
        dueStr: dueDateShort(r.cleanAt || now, cDays),
        notes: cleanNotesOf(r)
      });
    }

    if (r.pest) {
      s.pests.push(c);
      const passed = daysElapsed(r.pestAt || now, now);
      const left = Math.max(0, PEST_REVIEW_DAYS - passed);
      const due = passed >= PEST_REVIEW_DAYS;
      if (due) s.duePestCount++;
      s.pestReviews.push({
        code: c, passed, left, due,
        checks: r.pestChecks || 1,
        carried: Boolean(r.pestCarried),
        dueStr: dueDateShort(r.pestAt || now, PEST_REVIEW_DAYS),
        notes: workerNotesOf(r)
      });
    }
    if (r.fault) s.faults.push(c);

    r.notes.forEach(n => {
      if (n.target === "worker") s.workerNotes.push({ code: c, text: n.text });
      else if (n.target === "clean") {
        if (!s.cleanNotesByRoom[c]) s.cleanNotesByRoom[c] = [];
        s.cleanNotesByRoom[c].push(n.text);
      } else {
        s.supNotes.push({ code: c, text: n.text });
      }
    });
  });

  const revSort = (a, b) => (b.due ? 1 : 0) - (a.due ? 1 : 0) || a.left - b.left || Number(a.code) - Number(b.code);
  s.pestReviews.sort(revSort);
  s.cleanReviews.sort(revSort);
  s.dueTotal = s.duePestCount + s.dueCleanCount;
  s.transfersTotal = s.transfersInternal.length + s.transfersExternal.length;

  s.supCoveragePct = Math.round((s.supVisited / TOTAL_ROOMS) * 1000) / 10;
  s.safetyPct = s.safetyDenom > 0 ? Math.round((s.safeCount / s.safetyDenom) * 1000) / 10 : null;
  s.supIssuesTotal = s.cleanOnly.length + s.heaterPendingOnly.length + s.both.length;
  s.allCleanRooms = s.cleanOnly.length + s.both.length;
  s.allPendingHeaters = s.heaterPendingOnly.length + s.both.length;
  s.collectedHeaters = s.confiscated.length + s.baskets.length;
  s.totalHeatersSeen = s.allPendingHeaters + s.collectedHeaters;
  s.collectionPct = s.totalHeatersSeen > 0 ? Math.round((s.collectedHeaters / s.totalHeatersSeen) * 100) : null;
  s.workerTotal = s.pests.length + s.faults.length;

  return s;
}

// =============================================================================
// 3. تنفيذ الإجراءات وإدارة المراجعات والتحويل والتنقل السلس
// =============================================================================
function applyAction(code, act, opts = {}) {
  const r = state.rooms[code];
  if (!r) return false;

  if ((act === "heater_pending" && r.heaterStatus !== "pending") || (act === "both" && !(r.clean && r.heaterStatus === "pending"))) {
    if (state.justiceShield && r.pest) {
      buzz(25);
      notify(`🛡️ غرفة ${code} بها طلب مبيد مفتوح — درع العدالة منع «بانتظار التسليم» | کمرہ ${code} میں اسپرے کھلا ہے، انصاف شیلڈ نے انتظار روکا`, "warn");
      return false;
    }
  }
  if (act === "ok" && !r.okClear && hasSupIssue(r)) {
    buzz(20);
    notify(`⚠️ غرفة ${code} عليها نظافة أو سخان — أغلقها أولاً | کمرہ ${code} پر صفائی یا ہیٹر باقی ہے، پہلے بند کریں`, "warn");
    return false;
  }

  const now = Date.now();
  pushUndo(`${code} (${ACT_LABELS[act] || act})`);
  buzz(10);

  if (act === "ok") {
    r.okClear = !r.okClear;
    if (r.okClear) r.locked = false;
  } else if (act === "locked") {
    r.locked = !r.locked;
    if (r.locked) r.okClear = false;
  } else if (act === "clean") {
    if (r.clean && !r.cleanCarried) {
      r.clean = false; r.cleanAt = null; r.cleanChecks = 0; r.cleanCarried = false;
    } else {
      r.clean = true;
      r.cleanAt = r.cleanAt || now;
      r.cleanChecks = r.cleanChecks || 1;
      r.cleanCarried = false;
      r.okClear = false; r.locked = false;
    }
  } else if (act === "heater_pending") {
    if (r.heaterStatus === "pending") {
      r.heaterStatus = "none"; r.pendingAt = null;
    } else {
      r.heaterStatus = "pending"; r.pendingAt = r.pendingAt || now; r.resolvedAt = null;
      r.okClear = false; r.locked = false;
    }
  } else if (act === "heater_confiscated") {
    if (r.heaterStatus === "confiscated") {
      r.heaterStatus = "none"; r.resolvedAt = null;
    } else {
      r.heaterStatus = "confiscated"; r.resolvedAt = now;
      r.okClear = false; r.locked = false;
    }
  } else if (act === "heater_basket") {
    if (r.heaterStatus === "basket") {
      r.heaterStatus = "none"; r.resolvedAt = null;
    } else {
      r.heaterStatus = "basket"; r.resolvedAt = now;
      r.okClear = false; r.locked = false;
    }
  } else if (act === "both") {
    if (r.clean && r.heaterStatus === "pending" && !r.cleanCarried) {
      r.clean = false; r.cleanAt = null; r.cleanChecks = 0; r.cleanCarried = false;
      r.heaterStatus = "none"; r.pendingAt = null;
    } else {
      r.clean = true; r.cleanAt = r.cleanAt || now; r.cleanChecks = r.cleanChecks || 1; r.cleanCarried = false;
      r.heaterStatus = "pending"; r.pendingAt = r.pendingAt || now; r.resolvedAt = null;
      r.okClear = false; r.locked = false;
    }
  } else if (act === "pest") {
    if (r.pest && !r.pestCarried) {
      r.pest = false; r.pestAt = null; r.pestChecks = 0; r.pestCarried = false;
    } else {
      r.pest = true;
      r.pestAt = r.pestAt || now;
      r.pestChecks = r.pestChecks || 1;
      r.pestCarried = false;
    }
  } else if (act === "fault") {
    r.fault = !r.fault;
  }

  save();
  if (!opts.silent) render();
  return true;
}

function setTransfer(code, type) {
  const r = state.rooms[code];
  if (!r || !TRANSFER_STATES.includes(type)) return;
  const nextVal = (type === "none" || r.transfer === type) ? "none" : type;
  pushUndo(`تحويل / تبادلہ ${code}`);
  buzz(10);
  r.transfer = nextVal;
  r.transferAt = nextVal !== "none" ? Date.now() : null;
  save();
  if (nextVal === "none") notify(`أُلغي طلب التحويل لغرفة ${code} | کمرہ ${code} کے تبادلے کی درخواست ختم کر دی گئی`, "ok", true);
  else notify(`⇄ غرفة ${code}: ${TRANSFER_LABELS[nextVal]}`, "ok", true);
  render();
}

function toggleCleanChip(code, idx) {
  const preset = CLEAN_PRESETS[idx];
  const r = state.rooms[code];
  if (!r || !preset) return;
  pushUndo(`ملاحظة نظافة / صفائی نوٹ ${code}`);
  buzz(10);
  const existing = r.notes.findIndex(n => n.target === "clean" && n.text === preset.ar);
  if (existing >= 0) {
    r.notes.splice(existing, 1);
  } else {
    r.notes.push({ id: noteSeq++, text: preset.ar, target: "clean" });
    r.clean = true;
    r.cleanAt = r.cleanAt || Date.now();
    r.cleanChecks = r.cleanChecks || 1;
    r.cleanCarried = false;
    r.okClear = false;
    r.locked = false;
  }
  save(); render();
}

function resolveHeater(code, newStatus) {
  const r = state.rooms[code];
  if (!r || !["confiscated", "basket"].includes(newStatus)) return;
  pushUndo(`${code} (${newStatus === "confiscated" ? ACT_LABELS.heater_confiscated : ACT_LABELS.heater_basket})`);
  buzz(12);
  r.heaterStatus = newStatus;
  r.resolvedAt = Date.now();
  r.okClear = false;
  r.locked = false;
  save();
  notify(
    newStatus === "confiscated"
      ? `✅ غرفة ${code}: تم المصادرة | کمرہ ${code}: ہیٹر ضبط ہو گیا`
      : `📥 غرفة ${code}: بالسبت | کمرہ ${code}: ہیٹر ٹوکری میں`,
    "ok",
    true
  );
  render();
}

function resolveCleanReview(code, action) {
  const r = state.rooms[code];
  if (!r || !r.clean) return;
  const now = Date.now();
  pushUndo(`مراجعة نظافة / صفائی چیک ${code}`);
  buzz(12);
  if (action === "done") {
    r.clean = false;
    r.cleanAt = null;
    r.cleanChecks = 0;
    r.cleanCarried = false;
    r.notes = r.notes.filter(n => n.target !== "clean");
    if (r.heaterStatus === "none" && !r.locked) r.okClear = true;
    notify(`✅ غرفة ${code}: ضبطت النظافة | کمرہ ${code}: صفائی ٹھیک ہو گئی`, "ok", true);
  } else {
    r.cleanAt = now;
    r.cleanChecks = (r.cleanChecks || 1) + 1;
    r.cleanCarried = false;
    notify(`🔁 غرفة ${code}: أُجّلت ${state.cleanReviewDays} أيام (مرّة ${r.cleanChecks}) | ${state.cleanReviewDays} دن آگے بڑھائی گئی (بار ${r.cleanChecks})`, "warn", true);
  }
  save(); render();
}

function resolvePestReview(code, action) {
  const r = state.rooms[code];
  if (!r || !r.pest) return;
  const now = Date.now();
  pushUndo(`مراجعة مبيد / اسپرے چیک ${code}`);
  buzz(12);
  if (action === "done") {
    r.pest = false;
    r.pestAt = null;
    r.pestChecks = 0;
    r.pestCarried = false;
    notify(`✅ غرفة ${code}: أُغلقت متابعة المبيد | کمرہ ${code}: اسپرے فالو اپ مکمل`, "ok", true);
  } else {
    r.pestAt = now;
    r.pestChecks = (r.pestChecks || 1) + 1;
    r.pestCarried = false;
    notify(`🔁 غرفة ${code}: أُجّلت 3 أيام (مرّة ${r.pestChecks}) | 3 دن آگے بڑھائی گئی (بار ${r.pestChecks})`, "warn", true);
  }
  save(); render();
}

function addReviewNote(code, target) {
  const el = document.getElementById(`rev-note-${target}-${code}`);
  if (!el || !el.value.trim()) return;
  pushUndo(`ملاحظة / نوٹ ${code}`);
  state.rooms[code].notes.push({ id: noteSeq++, text: el.value.trim().slice(0, 140), target });
  el.value = "";
  save();
  notify(
    target === "clean"
      ? `📝 أُضيفت ملاحظة نظافة (${code}) | صفائی نوٹ محفوظ ہوا`
      : `📝 أُضيفت ملاحظة للعامل (${code}) | ورکر نوٹ محفوظ ہوا`,
    "ok",
    true
  );
  render();
}

function walkNext(code) {
  const fl = FLOOR_BY_CODE[code] || FLOORS.find(f => f.code === state.floor);
  const codes = floorCodes(fl), i = Math.max(0, codes.indexOf(code));
  const order = codes.slice(i + 1).concat(codes.slice(0, i), [code]);
  return order.find(c => !isAnyVisited(state.rooms[c]) && !walkSkipped.has(c))
      || order.find(c => !isAnyVisited(state.rooms[c])) || null;
}

function findNextUnvisitedFloor() {
  const curIdx = FLOORS.findIndex(f => f.code === state.floor);
  for (let offset = 1; offset <= FLOORS.length; offset++) {
    const fl = FLOORS[(curIdx + offset) % FLOORS.length];
    if (floorCodes(fl).some(c => !isAnyVisited(state.rooms[c]))) return fl;
  }
  return null;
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
  const stayHere = state.pinRoom && !["ok", "locked"].includes(act);

  if (act === "clean" && r.clean && r.cleanCarried) {
    r.cleanCarried = false; save(); buzz(8);
    if (stayHere) { notify(`تم تأكيد نظافة ${code} (مثبّتة) | صفائی کی تصدیق ہو گئی`, "ok", true); render(); }
    else walkAdvance(code);
    return;
  }
  if (act === "pest" && r.pest && r.pestCarried) {
    r.pestCarried = false; save(); buzz(8);
    if (stayHere) { notify(`تم تأكيد متابعة مبيد ${code} (مثبّتة) | اسپرے کی تصدیق ہو گئی`, "ok", true); render(); }
    else walkAdvance(code);
    return;
  }

  const already = !stayHere && (
    (act === "ok" && r.okClear) ||
    (act === "locked" && r.locked) ||
    (act === "clean" && r.clean && !r.cleanCarried) ||
    (act === "heater_pending" && r.heaterStatus === "pending") ||
    (act === "heater_confiscated" && r.heaterStatus === "confiscated") ||
    (act === "heater_basket" && r.heaterStatus === "basket") ||
    (act === "both" && r.clean && !r.cleanCarried && r.heaterStatus === "pending") ||
    (act === "pest" && r.pest && !r.pestCarried) ||
    (act === "fault" && r.fault)
  );
  if (!already) {
    if (!applyAction(code, act, { silent: true })) return;
  } else {
    buzz(8);
  }
  if (stayHere) {
    notify(`تم التحديث على ${code} (مثبّتة) | کمرہ ${code} اپ ڈیٹ ہو گیا`, "ok", true);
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
  buzz(6); save(); render();
}

function walkPrev() {
  const fl = FLOOR_BY_CODE[state.selRoom] || FLOORS[0];
  const codes = floorCodes(fl), i = codes.indexOf(state.selRoom);
  state.selRoom = codes[(i - 1 + codes.length) % codes.length];
  walkReview = true; buzz(6); save(); render();
}

function walkNextFloor() {
  const nf = findNextUnvisitedFloor();
  if (!nf) { state.view = "wa"; state.waMode = "sup"; save(); render(); return; }
  setFloor(nf.code);
}

// =============================================================================
// 4. التقارير المعزولة تماماً (كل الأسطر ثنائية اللغة: عربي | اردو بلا استثناء)
// =============================================================================
function deltaTxt(cur, prev, unit = "") {
  const d = Math.round((cur - prev) * 10) / 10;
  if (d === 0) return "ثابت / برقرار";
  return `${d > 0 ? "+" : ""}${d}${unit}`;
}

function cleanRoomTag(code, s) {
  const r = state.rooms[code];
  const ns = (s.cleanNotesByRoom[code] || []).map(fmtCleanNote);
  const parts = [];
  if (ns.length) parts.push(ns.join("، "));
  if ((r.cleanChecks || 1) > 1) parts.push(`مرّة/بار ${r.cleanChecks}`);
  if (r.clean) parts.push(`مراجعة/چیک ${dueDateShort(r.cleanAt, state.cleanReviewDays)}`);
  return parts.length ? `${code} (${parts.join(" • ")})` : code;
}

function buildReport(mode) {
  const s = computeStats();
  const now = Date.now();
  const stamp = `${fmtGregDate(now)} — ${fmtGregTime(now)}`;

  // 1. بطاقة تسليم الشفت (خاصة بين المشرفين فقط — لا تُرسل لقروب المدير)
  if (mode === "handoff") {
    const remTotal = TOTAL_ROOMS - s.anyVisited;
    const allPend = s.heaterPendingOnly.concat(s.both).sort((a, b) => Number(a) - Number(b));
    const lines = [
      `*تسليم شفت | شفٹ حوالگی — سكن جامعة 3 | یونیورسٹی ہاسٹل 3 (ج/راؤنڈ ${state.roundNum})*`,
      `${stamp}`,
      `(خاص بين المشرفين — لا يُرسل لقروب المدير | صرف سپروائزرز کے لیے — منیجر گروپ میں نہ بھیجیں)`,
      "────────────────────"
    ];

    const remFloors = FLOORS.filter(f => s.byFloor[f.code].unvisited.length > 0)
      .map(f => `${f.short}/${f.shortUr} (${s.byFloor[f.code].unvisited.length})`);
    if (remTotal > 0) {
      lines.push(`*1) المتبقي للفحص | باقی چیکنگ (${remTotal}):*`);
      lines.push(`▸ ${remFloors.join(" • ")}`);
    } else {
      lines.push(`*1) الفحص | چیکنگ:* مكتمل / مکمل (${TOTAL_ROOMS}/${TOTAL_ROOMS}) ✓`);
    }

    lines.push("", `*2) السخانات | ہیٹر:*`);
    if (allPend.length) lines.push(`▸ بانتظار التسليم | حوالے کا انتظار (${allPend.length}): ${compressRanges(allPend)}`);
    if (s.confiscated.length) lines.push(`▸ تم المصادرة | ضبط ہو گیا (${s.confiscated.length}): ${compressRanges(s.confiscated)}`);
    if (s.baskets.length) lines.push(`▸ بالسبت | ٹوکری میں (${s.baskets.length}): ${compressRanges(s.baskets)}`);
    if (!allPend.length && !s.confiscated.length && !s.baskets.length) {
      lines.push("▸ لا توجد سخانات مسجّلة | کوئی ہیٹر درج نہیں۔");
    }

    if (s.cleanReviews.length) {
      lines.push("", `*3) مراجعات النظافة | صفائی چیکنگ — كل/ہر ${state.cleanReviewDays} أيام/دن (${s.cleanReviews.length}):*`);
      s.cleanReviews.forEach(item => {
        const stTxt = item.due ? "مستحقة الآن / آج وقت" : `موعد/تاریخ ${item.dueStr}`;
        const nTxt = item.notes.length ? ` — ${item.notes.map(n => fmtCleanNote(n.text)).join("، ")}` : "";
        lines.push(`▸ ${item.code} (${stTxt})${nTxt}`);
      });
    }

    if (s.lockedList.length || s.supNotes.length || s.transfersTotal > 0) {
      lines.push("", "*4) مقفلة وملاحظات وتحويلات | بند کمرے، نوٹس اور تبادلے:*");
      if (s.lockedList.length) lines.push(`▸ مقفلة | بند (${s.locked}): ${compressRanges(s.lockedList)}`);
      if (s.transfersInternal.length) lines.push(`▸ طلب تحويل داخلي | اندرونی تبادلہ (${s.transfersInternal.length}): ${compressRanges(s.transfersInternal)}`);
      if (s.transfersExternal.length) lines.push(`▸ طلب تحويل خارجي | بیرونی تبادلہ (${s.transfersExternal.length}): ${compressRanges(s.transfersExternal)}`);
      s.supNotes.forEach(n => lines.push(`▸ ${n.code}: ${n.text}`));
    }

    if (s.pestReviews.length || s.faults.length || s.workerNotes.length) {
      lines.push("", "*5) متابعة العامل | ورکر فالو اپ (سري بين المشرفين فقط | صرف سپروائزرز کے لیے):*");
      if (s.pestReviews.length) {
        const pList = s.pestReviews.map(x => `${x.code} (${x.due ? "الآن/آج" : x.dueStr})`).join("، ");
        lines.push(`▸ مبيد كل 3 أيام | اسپرے ہر 3 دن (${s.pestReviews.length}): ${pList}`);
      }
      if (s.faults.length) lines.push(`▸ صيانة عامة | عام خرابی (${s.faults.length}): ${compressRanges(s.faults)}`);
      s.workerNotes.forEach(n => lines.push(`▸ ملاحظة عامل | ورکر نوٹ (${n.code}): ${n.text}`));
    }

    lines.push(
      "────────────────────",
      "لإكمال الجولة بنفس التواريخ على جوالك: انسخ كود التسليم (SJ3...END) والصقه في قسم «استلام كود التسليم».",
      "اپنے موبائل پر انہی تاریخوں کے ساتھ جاری رکھنے کے لیے: حوالگی کوڈ (SJ3...END) کاپی کر کے ایپ میں «کوڈ لوڈ کریں» میں پیسٹ کریں۔"
    );
    return lines.join("\n");
  }

  // 2. تقرير العامل فقط (مبيد + صيانة عامة بالأوردو والعربي — بدون نظافة أو سخانات أو تحويلات أو أسماء أو كلمة بق)
  if (mode === "worker") {
    const lines = [
      "السلام عليكم | السلام علیکم",
      "*سكن جامعة 3 | یونیورسٹی ہاسٹل 3*",
      stamp,
      `مبيد / کیڑے مار دوا: *${s.pests.length}* | صيانة عامة / عام خرابی: *${s.faults.length}*`,
      "────────────────────"
    ];
    if (s.pests.length) {
      lines.push("*مبيد (متابعة كل 3 أيام) | کیڑے مار دوا / سپرے (ہر 3 دن بعد چیک):*");
      s.pests.forEach(c => {
        const r = state.rooms[c];
        const due = dueDateShort(r.pestAt, PEST_REVIEW_DAYS);
        const rep = (r.pestChecks || 1) > 1 ? ` [×${r.pestChecks}]` : "";
        lines.push(`▸ غرفة/کمرہ *${c}* (${FLOOR_BY_CODE[c].urdu})${rep} : کیڑے مار دوا / سپرے | مراجعة/چیک ${due} — [✓ / ✕]`);
      });
    }
    if (s.faults.length) {
      if (s.pests.length) lines.push("");
      lines.push("*صيانة عامة | خرابی — چیک کر کے بتائیں:*");
      s.faults.forEach(c => {
        lines.push(`▸ غرفة/کمرہ *${c}* (${FLOOR_BY_CODE[c].urdu}) : خرابی چیک کر کے بتائیں — [✓ / ✕]`);
      });
    }
    if (s.workerNotes.length) {
      lines.push("", "*ملاحظات للعامل | ورکر کے لیے نوٹ:*");
      s.workerNotes.forEach(n => lines.push(`▸ غرفة/کمرہ ${n.code}: ${n.text}`));
    }
    if (!s.pests.length && !s.faults.length && !s.workerNotes.length) {
      lines.push("لا توجد طلبات مبيد أو صيانة عامة حالياً.");
      lines.push("ابھی کوئی سپرے یا خرابی درج نہیں ہے۔");
    } else {
      lines.push(
        "",
        "فضلاً افحص الغرفة وحدد المطلوب عند الزيارة، ورد برقم الغرفة + ✓ / ✕",
        "براہ کرم کمرہ چیک کر کے بتائیں کام کی ضرورت ہے یا مکمل ہو گیا: کمرہ نمبر + ✓ / ✕"
      );
    }
    return lines.join("\n");
  }

  // 3. تقرير السخانات فقط (بانتظار التسليم | تم المصادرة | بالسبت — عربي + أوردو)
  if (mode === "heaters") {
    const allPend = s.heaterPendingOnly.concat(s.both);
    const lines = [
      `*السخانات والمتابعة | ہیٹر فالو اپ — سكن جامعة 3 | یونیورسٹی ہاسٹل 3 (ج/راؤنڈ ${state.roundNum})*`,
      stamp,
      `• بانتظار التسليم | حوالے کا انتظار: *${allPend.length}*`,
      `• تم المصادرة | ضبط ہو گیا: *${s.confiscated.length}* | بالسبت | ٹوکری میں: *${s.baskets.length}*${s.collectionPct !== null ? ` (تحصيل/وصولی ${s.collectionPct}%)` : ""}`,
      `• مقفلة | بند: ${s.locked} | لم تُفحص | باقی: ${s.supUnvisited.length}`,
      "────────────────────"
    ];
    FLOORS.forEach(f => {
      const bf = s.byFloor[f.code];
      const fPend = bf.heaterPendingOnly.concat(bf.both);
      if (fPend.length) lines.push(`▸ ${f.short}/${f.shortUr} — بانتظار التسليم | انتظار (${fPend.length}): ${compressRanges(fPend)}`);
      if (bf.confiscated.length) lines.push(`▸ ${f.short}/${f.shortUr} — تم المصادرة | ضبط (${bf.confiscated.length}): ${compressRanges(bf.confiscated)}`);
      if (bf.baskets.length) lines.push(`▸ ${f.short}/${f.shortUr} — بالسبت | ٹوکری (${bf.baskets.length}): ${compressRanges(bf.baskets)}`);
    });
    if (s.lockedList.length) lines.push(`• مقفلة | بند (${s.locked}): ${compressRanges(s.lockedList)}`);
    if (!allPend.length && !s.confiscated.length && !s.baskets.length && !s.lockedList.length) {
      lines.push("لا توجد سخانات أو غرف مقفلة حالياً | ابھی کوئی ہیٹر یا بند کمرہ درج نہیں ہے۔");
    }
    return lines.join("\n");
  }

  // 4. التقرير العام للمشرف/المدير (عربي + أوردو — صفر مبيد وصفر صيانة!)
  const lines = [
    "السلام عليكم | السلام علیکم",
    `*تقرير النظافة والسخانات | صفائی اور ہیٹر رپورٹ — سكن جامعة 3 | یونیورسٹی ہاسٹل 3 (ج/راؤنڈ ${state.roundNum})*`,
    stamp,
    "────────────────────",
    `• التغطية | کوریج: *${s.supVisited}/${TOTAL_ROOMS}* (${s.supCoveragePct}%) | لم تُفحص | باقی: ${s.supUnvisited.length}`,
    `• مقفلة | بند: ${s.locked} | الالتزام والسلامة | درستگی: *${s.safetyPct === null ? "—" : s.safetyPct + "%"}* (${s.safeCount}/${s.safetyDenom})`,
    `• الملاحظات المفتوحة | کھلے نوٹس: *${s.supIssuesTotal}*`,
    `  - نظافة فقط | صرف صفائی (كل/ہر ${state.cleanReviewDays} أيام/دن): *${s.cleanOnly.length}*`,
    `  - سخان بانتظار التسليم | ہیٹر انتظار: *${s.heaterPendingOnly.length}*`,
    `  - انتظار + نظافة | انتظار + صفائی: *${s.both.length}*`,
    `• السخانات المنتهية | مکمل ہیٹر (ضبط + ٹوکری): *${s.collectedHeaters}*${s.collectionPct !== null ? ` (تحصيل/وصولی ${s.collectionPct}% من/میں سے ${s.totalHeatersSeen})` : ""}`,
    `  - تم المصادرة | ضبط ہو گیا: *${s.confiscated.length}* | بالسبت | ٹوکری میں: *${s.baskets.length}*`
  ];
  if (s.transfersTotal > 0) {
    lines.push(`• طلبات تحويل مرسلة | تبادلے کی درخواستیں: *${s.transfersTotal}* (داخلي/اندرونی: ${s.transfersInternal.length} | خارجي/بیرونی: ${s.transfersExternal.length})`);
  }

  if (state.history.length > 0) {
    const prev = state.history[0];
    const pClean = prev.cleanOnly + prev.both;
    const pPend = prev.heaterPending + prev.both;
    const pColl = (prev.confiscated || 0) + (prev.baskets || 0);
    const parts = [];
    if (s.safetyPct !== null && prev.safetyPct !== null) parts.push(`الالتزام/درستگی ${deltaTxt(s.safetyPct, prev.safetyPct, "%")}`);
    parts.push(`النظافة/صفائی ${deltaTxt(s.allCleanRooms, pClean)}`);
    parts.push(`انتظار/انتظار ${deltaTxt(s.allPendingHeaters, pPend)}`);
    parts.push(`مصادرة وسبت/ضبط و ٹوکری ${deltaTxt(s.collectedHeaters, pColl)}`);
    lines.push(`• التطور عن جولة | راؤنڈ ${prev.round} سے موازنہ: ${parts.join(" | ")}`);
  }

  lines.push("────────────────────");
  FLOORS.forEach(f => {
    const b = s.byFloor[f.code];
    const left = f.count - b.supVisited;
    const statusTxt = b.supVisited === 0 ? "لم يُفحص بعد / ابھی چیک نہیں ہوا" : left === 0 ? "مكتمل / مکمل" : `باقي / باقی ${left}`;
    lines.push(`*${f.short}/${f.shortUr}* ${textBar(b.supVisited, f.count)} ${b.supVisited}/${f.count} — ${statusTxt}`);
    if (b.cleanOnly.length) lines.push(`  ▸ نظافة | صفائی (${b.cleanOnly.length}): ${b.cleanOnly.map(c => cleanRoomTag(c, s)).join(" | ")}`);
    if (b.heaterPendingOnly.length) lines.push(`  ▸ سخان انتظار | ہیٹر انتظار (${b.heaterPendingOnly.length}): ${compressRanges(b.heaterPendingOnly)}`);
    if (b.both.length) lines.push(`  ▸ انتظار + نظافة | انتظار + صفائی (${b.both.length}): ${b.both.map(c => cleanRoomTag(c, s)).join(" | ")}`);
    if (b.confiscated.length) lines.push(`  ▸ تم المصادرة | ضبط ہو گیا (${b.confiscated.length}): ${compressRanges(b.confiscated)}`);
    if (b.baskets.length) lines.push(`  ▸ بالسبت | ٹوکری میں (${b.baskets.length}): ${compressRanges(b.baskets)}`);
  });

  const orphanCleanCodes = Object.keys(s.cleanNotesByRoom).filter(c => !state.rooms[c].clean);
  if (orphanCleanCodes.length) {
    lines.push("", `*ملاحظات نظافة إضافية | اضافی صفائی نوٹس (${orphanCleanCodes.length}):*`);
    orphanCleanCodes.forEach(c => lines.push(`  ▸ ${c}: ${s.cleanNotesByRoom[c].map(fmtCleanNote).join("، ")}`));
  }
  if (s.transfersTotal > 0) {
    lines.push("", `*تم إرسال طلب تحويل | تبادلے کی درخواستیں (${s.transfersTotal}):*`);
    if (s.transfersInternal.length) lines.push(`  ▸ داخلي | اندرونی (${s.transfersInternal.length}): ${compressRanges(s.transfersInternal)}`);
    if (s.transfersExternal.length) lines.push(`  ▸ خارجي | بیرونی (${s.transfersExternal.length}): ${compressRanges(s.transfersExternal)}`);
  }
  if (s.supNotes.length) {
    lines.push("", `*ملاحظات عامة | عام نوٹس (${s.supNotes.length}):*`);
    s.supNotes.forEach(n => lines.push(`  ▸ ${n.code}: ${n.text}`));
  }
  if (s.lockedList.length) {
    lines.push("", `*مقفلة | بند کمرے (${s.locked}):* ${compressRanges(s.lockedList)}`);
  }
  return lines.join("\n");
}

function fallbackCopy(txt) {
  try {
    const ta = document.createElement("textarea");
    ta.value = txt; ta.setAttribute("readonly", "");
    ta.style.position = "fixed"; ta.style.top = "0"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.focus(); ta.select();
    ta.setSelectionRange(0, txt.length);
    const ok = document.execCommand("copy");
    ta.remove();
    return ok;
  } catch (e) { return false; }
}

function copyText(txt, okMsg) {
  const done = ok => notify(ok ? okMsg : "اضغط مطولاً على النص للنسخ | کاپی کرنے کے لیے ٹیکسٹ کو دبا کر رکھیں", ok ? "ok" : "warn");
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(txt).then(() => done(true)).catch(() => done(fallbackCopy(txt)));
  } else done(fallbackCopy(txt));
}

// =============================================================================
// 5. محرك كود التسليم المضغوط للواتساب (SJ3...END)
// =============================================================================
function fnvHash(s) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return (h >>> 0).toString(36);
}

function b64Encode(bytes) {
  let bin = "";
  for (let i = 0; i < bytes.length; i += 8192) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
  }
  return btoa(bin);
}

function b64Decode(str) {
  const bin = atob(str);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

async function pipeBytes(bytes, stream) {
  const res = new Response(new Blob([bytes]).stream().pipeThrough(stream));
  return new Uint8Array(await res.arrayBuffer());
}

function compactStateForCode(stObj) {
  const rooms = {};
  VALID_CODES.forEach(c => {
    const r = stObj.rooms[c];
    if (!r) return;
    const hasTransfer = r.transfer && r.transfer !== "none";
    const hasData = r.okClear || r.locked || r.clean || r.heaterStatus !== "none" || hasTransfer || r.pest || r.fault || (r.notes && r.notes.length);
    if (!hasData) return;
    const o = {};
    if (r.okClear) o.okClear = true;
    if (r.locked) o.locked = true;
    if (r.clean) {
      o.clean = true;
      if (r.cleanAt) o.cleanAt = r.cleanAt;
      if ((r.cleanChecks || 1) > 1) o.cleanChecks = r.cleanChecks;
      if (r.cleanCarried) o.cleanCarried = true;
    }
    if (r.heaterStatus !== "none") {
      o.heaterStatus = r.heaterStatus;
      if (r.pendingAt) o.pendingAt = r.pendingAt;
      if (r.resolvedAt) o.resolvedAt = r.resolvedAt;
    }
    if (hasTransfer) {
      o.transfer = r.transfer;
      if (r.transferAt) o.transferAt = r.transferAt;
    }
    if (r.pest) {
      o.pest = true;
      if (r.pestAt) o.pestAt = r.pestAt;
      if ((r.pestChecks || 1) > 1) o.pestChecks = r.pestChecks;
      if (r.pestCarried) o.pestCarried = true;
    }
    if (r.fault) o.fault = true;
    if (r.notes && r.notes.length) {
      o.notes = r.notes.map(n => ({ id: n.id, text: n.text, target: n.target }));
    }
    rooms[c] = o;
  });
  return {
    ver: 24,
    roundNum: stObj.roundNum,
    floor: stObj.floor,
    selRoom: stObj.selRoom,
    cleanReviewDays: stObj.cleanReviewDays,
    justiceShield: stObj.justiceShield,
    exportedAt: Date.now(),
    history: stObj.history,
    rooms
  };
}

async function packData(obj) {
  let bytes = new TextEncoder().encode(JSON.stringify(obj));
  let mode = "J";
  if (typeof CompressionStream !== "undefined") {
    try {
      bytes = await pipeBytes(bytes, new CompressionStream("deflate-raw"));
      mode = "Z";
    } catch (e) {
      mode = "J";
    }
  }
  const d = b64Encode(bytes);
  return `SJ3${mode}.${fnvHash(d)}.${d}.END`;
}

async function unpackData(rawTxt) {
  const cleaned = String(rawTxt || "").replace(/[\s\u200B-\u200F\u202A-\u202E\u2066-\u2069]/g, "");
  const m = /SJ3([ZJ])\.([0-9a-z]+)\.([A-Za-z0-9+/=]+)\.END/.exec(cleaned);
  if (!m) {
    throw new Error(/SJ3[ZJ]\./.test(cleaned)
      ? "الكود ناقص: انسخ الرسالة كاملة حتى END | کوڈ ادھورا ہے: END تک مکمل کاپی کریں"
      : "لا يوجد كود تسليم صالح (SJ3...END) | اس ٹیکسٹ میں درست حوالگی کوڈ نہیں ملا");
  }
  if (fnvHash(m[3]) !== m[2]) {
    throw new Error("الكود تغيّر أو قُطع أثناء النسخ | کاپی کرتے وقت کوڈ خراب یا کٹ گیا");
  }
  let bytes = b64Decode(m[3]);
  if (m[1] === "Z") {
    if (typeof DecompressionStream === "undefined") {
      throw new Error("المتصفح لا يدعم فك الضغط — استخدم ملف JSON | براؤزر ان زپ سپورٹ نہیں کرتا، JSON فائل استعمال کریں");
    }
    bytes = await pipeBytes(bytes, new DecompressionStream("deflate-raw"));
  }
  return safeParse(new TextDecoder().decode(bytes));
}

async function buildHandoffMessage() {
  const s = computeStats(state);
  const now = Date.now();
  const compact = compactStateForCode(state);
  const code = await packData(compact);
  const header = `كود تسليم | حوالگی کوڈ — سكن جامعة 3 | یونیورسٹی ہاسٹل 3 (ج/راؤنڈ ${state.roundNum}) | ${fmtGregDate(now)} ${fmtGregTime(now)} | ${s.supVisited}/${TOTAL_ROOMS}`;
  return { code, msg: `${header}\n${code}`, chars: code.length };
}

async function refreshHandoffPreview() {
  const reqId = ++handoffReqId;
  try {
    const payload = await buildHandoffMessage();
    if (reqId !== handoffReqId || state.view !== "wa") return;
    cachedHandoff = payload;

    const metaEl = document.getElementById("handoff-meta");
    if (metaEl) {
      const bkStr = state.lastBackupAt ? `آخر نسخ / آخری کاپی: ${fmtShortDate(state.lastBackupAt)} ${fmtGregTime(state.lastBackupAt)} • ` : "";
      const warnLen = payload.msg.length > 6000 ? " (رسالة طويلة — يفضّل النسخ | لمبا میسج، کاپی بہتر)" : "";
      metaEl.textContent = `${bkStr}حجم الكود / کوڈ سائز: ${payload.chars} حرف${warnLen}`;
    }
    const outEl = document.getElementById("handoff-out");
    if (outEl) outEl.value = payload.msg;

    const linkEl = document.getElementById("wa-handoff-link");
    if (linkEl) {
      linkEl.setAttribute("href", `https://wa.me/?text=${encodeURIComponent(payload.msg)}`);
      linkEl.classList.remove("hidden");
    }
  } catch (e) {
    const metaEl = document.getElementById("handoff-meta");
    if (metaEl) metaEl.textContent = "تعذّر تجهيز الكود — استخدم ملف JSON | کوڈ تیار نہیں ہو سکا، JSON فائل استعمال کریں۔";
  }
}

async function copyHandoffCode() {
  let payload = cachedHandoff;
  if (!payload) {
    try {
      payload = await buildHandoffMessage();
      cachedHandoff = payload;
    } catch (e) {
      notify("تعذّر توليد كود التسليم | حوالگی کوڈ نہیں بن سکا", "warn");
      return;
    }
  }
  const outEl = document.getElementById("handoff-out");
  const done = ok => {
    if (ok) {
      state.lastBackupAt = Date.now();
      save(false);
      const metaEl = document.getElementById("handoff-meta");
      if (metaEl) {
        metaEl.textContent = `آخر نسخ / آخری کاپی: ${fmtShortDate(state.lastBackupAt)} ${fmtGregTime(state.lastBackupAt)} • حجم الكود / کوڈ سائز: ${payload.chars} حرف`;
      }
      notify(`📋 نُسخ كود التسليم (${payload.chars} حرف) | حوالگی کوڈ کاپی ہو گیا — پرائیویٹ چیٹ میں بھیجیں`);
    } else {
      showHandoffBox = true;
      if (outEl) {
        outEl.classList.remove("hidden");
        outEl.value = payload.msg;
        outEl.focus();
        outEl.select();
      }
      notify("انسخ الكود يدوياً من المربع | باکس سے دستی کاپی کریں", "warn");
    }
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(payload.msg).then(() => done(true)).catch(() => done(fallbackCopy(payload.msg)));
  } else {
    done(fallbackCopy(payload.msg));
  }
}

function toggleHandoffPreview() {
  showHandoffBox = !showHandoffBox;
  const outEl = document.getElementById("handoff-out");
  if (outEl) {
    outEl.classList.toggle("hidden", !showHandoffBox);
    if (showHandoffBox && cachedHandoff) {
      outEl.value = cachedHandoff.msg;
      outEl.focus();
      outEl.select();
    }
  }
}

async function restoreHandoffFromInput() {
  const el = document.getElementById("handoff-in");
  const raw = el ? el.value.trim() : "";
  if (!raw) {
    notify("الصق رسالة كود التسليم أولاً | پہلے حوالگی کوڈ پیسٹ کریں", "warn");
    return;
  }
  try {
    const parsed = raw.startsWith("{") ? safeParse(raw) : await unpackData(raw);
    if (!parsed || typeof parsed !== "object" || !parsed.rooms || typeof parsed.rooms !== "object") {
      throw new Error("محتوى الكود لا يحتوي على بيانات الغرف | کوڈ میں کمروں کا ڈیٹا نہیں ملا");
    }
    const incoming = normalizeState(parsed);
    incoming.theme = state.theme;
    incoming.showMap = state.showMap;
    incoming.pinRoom = state.pinRoom;
    incoming.noteTarget = state.noteTarget;
    incoming.waMode = state.waMode;

    const curS = computeStats(state);
    const incS = computeStats(incoming);
    const expStamp = parsed.exportedAt ? `${fmtGregDate(parsed.exportedAt)} — ${fmtGregTime(parsed.exportedAt)}` : "غير محدد / نامعلوم";
    const trTxt = incS.transfersTotal > 0 ? ` | تحويلات/تبادلے: ${incS.transfersTotal}` : "";

    activeModal = {
      title: "تأكيد استلام كود التسليم؟ | کیا حوالگی کوڈ لوڈ کریں؟",
      body:
        `تاريخ الكود / کوڈ کی تاریخ: ${expStamp}\n` +
        `• على جهازك الآن / آپ کے موبائل پر: ج/راؤنڈ ${state.roundNum} (${curS.supVisited}/${TOTAL_ROOMS} | محفوظ: ${state.history.length})\n` +
        `• في الكود / کوڈ میں: ج/راؤنڈ ${incoming.roundNum} (${incS.supVisited}/${TOTAL_ROOMS} | انتظار: ${incS.allPendingHeaters} | نظافة/صفائی: ${incS.cleanReviews.length} | مبيد/اسپرے: ${incS.pestReviews.length}${trTxt} | محفوظ: ${incoming.history.length})\n\n` +
        `سيستبدل هذا الاستلام البيانات الموجودة على جهازك.\nیہ لوڈ کرنے سے موجودہ ڈیٹا تبدیل ہو جائے گا۔`,
      okLabel: "⬆️ تأكيد الاستلام",
      okLabelUr: "تصدیق کر کے لوڈ کریں",
      okClass: "btn-ok",
      cb: () => {
        state = incoming;
        noteSeq = nextNoteId(state);
        walkSkipped.clear();
        walkReview = false;
        undoStack = [];
        save();
        if (storageError) notify("حُمِّل الكود في الشاشة لكن تعذّر حفظه | اسکرین پر لوڈ ہوا مگر میموری میں محفوظ نہیں ہو سکا", "warn");
        else notify(`✅ تم استلام الجولة ${state.roundNum} | راؤنڈ ${state.roundNum} لوڈ ہو گیا`);
        render();
      }
    };
    renderModal();
  } catch (e) {
    notify(e && e.message ? e.message : "تعذّرت قراءة الكود | کوڈ پڑھا نہیں جا سکا", "warn");
  }
}

// =============================================================================
// 6. التطور بين الجولات + النسخ الاحتياطي JSON
// =============================================================================
function sparkSvg(points) {
  if (points.length < 2) return "";
  const w = 260, h = 48, step = w / (points.length - 1);
  const coords = points.map((v, i) => [i * step, h - 6 - (Math.max(0, Math.min(100, v)) / 100) * (h - 14)]);
  const last = coords[coords.length - 1];
  return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" style="direction:ltr" role="img" aria-label="تطور نسبة الالتزام / درستگی کی پیش رفت"><polyline points="${coords.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="none" stroke="var(--ok)" stroke-width="2.5" stroke-linejoin="round"/><circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="4" fill="var(--ok)"/></svg>`;
}

function openSaveNewRoundModal() {
  const s = computeStats();
  const trNote = s.transfersTotal > 0 ? `، وتحويلات/تبادلے ${s.transfersTotal}` : "";
  activeModal = {
    title: `حفظ الجولة ${state.roundNum} وبدء ${state.roundNum + 1}؟ | راؤنڈ ${state.roundNum} محفوظ کر کے نیا شروع کریں؟`,
    body:
      `تأكد من إرسال تقارير واتساب أولاً. سيُحفظ الملخص (${s.supVisited}/${TOTAL_ROOMS} • نظافة/صفائی: ${s.allCleanRooms} • انتظار: ${s.allPendingHeaters} • مصادرة/ضبط: ${s.confiscated.length} • سبت/ٹوکری: ${s.baskets.length}).\n` +
      `پہلے واٹس ایپ رپورٹس بھیج دیں، پھر خلاصہ محفوظ ہو کر نیا راؤنڈ شروع ہوگا۔`,
    extraHtml: `<label class="sub" style="display:flex;align-items:center;gap:6px;color:var(--ink)"><input type="checkbox" id="carry-reviews" checked /> <span>ترحيل متابعات «انتظار المراجعة» (المبيد ${s.pestReviews.length} كل 3 أيام، النظافة ${s.cleanReviews.length} كل ${state.cleanReviewDays} أيام${trNote})<span class="ur">چیکنگ فالو اپ اگلے راؤنڈ میں منتقل کریں (اسپرے ${s.pestReviews.length}، صفائی ${s.cleanReviews.length})</span></span></label>`,
    okLabel: "💾 حفظ وبدء الجديدة",
    okLabelUr: "محفوظ کریں اور نیا راؤنڈ",
    okClass: "btn-ok",
    cb: (carryFlag) => {
      const st = computeStats();
      state.history.unshift({
        round: state.roundNum,
        at: Date.now(),
        date: fmtGregDate(Date.now()),
        supVisited: st.supVisited,
        locked: st.locked,
        safetyPct: st.safetyPct,
        cleanOnly: st.cleanOnly.length,
        heaterPending: st.heaterPendingOnly.length,
        both: st.both.length,
        confiscated: st.confiscated.length,
        baskets: st.baskets.length
      });
      if (state.history.length > MAX_HISTORY) state.history.pop();
      state.roundNum++;
      state.floor = "7";
      state.selRoom = "701";

      FLOORS.forEach(f => floorCodes(f).forEach(c => {
        const old = state.rooms[c];
        const fresh = blankRoom(c, f.code);
        if (carryFlag) {
          if (old.clean) {
            fresh.clean = true;
            fresh.cleanAt = old.cleanAt || Date.now();
            fresh.cleanChecks = old.cleanChecks || 1;
            fresh.cleanCarried = true;
            fresh.notes.push(...old.notes.filter(n => n.target === "clean"));
          }
          if (old.pest) {
            fresh.pest = true;
            fresh.pestAt = old.pestAt || Date.now();
            fresh.pestChecks = old.pestChecks || 1;
            fresh.pestCarried = true;
            fresh.notes.push(...old.notes.filter(n => n.target === "worker"));
          }
          if (old.transfer && old.transfer !== "none") {
            fresh.transfer = old.transfer;
            fresh.transferAt = old.transferAt || Date.now();
          }
        }
        state.rooms[c] = fresh;
      }));

      walkSkipped.clear(); walkReview = false; undoStack = [];
      save();
      notify(`✅ بدأت الجولة ${state.roundNum} | راؤنڈ ${state.roundNum} شروع ہو گیا${carryFlag ? " (مع ترحيل المراجعات / فالو اپ منتقل)" : ""}`);
      render();
    }
  };
  renderModal();
}

function openResetAllModal() {
  activeModal = {
    title: "مسح كل البيانات؟ | سب ڈیٹا صاف کریں؟",
    body:
      "سيحذف كل الجولات المحفوظة محلياً وحالة الغرف الحالية من هذا المتصفح. يفضّل حفظ كود التسليم أو JSON أولاً.\n" +
      "اس سے تمام محفوظ راؤنڈز اور کمروں کا ڈیٹا مٹ جائے گا۔ پہلے بیک اپ رکھ لیں۔",
    okLabel: "🗑️ نعم، امسح الكل",
    okLabelUr: "جی ہاں، سب مٹا دیں",
    okClass: "btn-urg",
    cb: () => {
      const theme = state.theme;
      state = defaultState();
      state.theme = theme;
      noteSeq = 101;
      walkSkipped.clear(); walkReview = false; undoStack = [];
      save();
      notify("🔄 تم المسح الكامل | سب کچھ صاف ہو گیا");
      render();
    }
  };
  renderModal();
}

function copyBackup() {
  state.lastBackupAt = Date.now(); save(false);
  copyText(JSON.stringify(state), "📋 نُسخ JSON | JSON کاپی ہو گیا — محفوظ جگہ پیسٹ کریں");
}

function exportJson() {
  state.lastBackupAt = Date.now(); save(false);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(state, null, 2)], { type: "application/json" }));
  a.download = `sakan-u3-clean-r${state.roundNum}.json`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  notify("⬇️ حُفظ ملف JSON | JSON فائل محفوظ ہو گئی");
}

function askImport(parsed, label) {
  activeModal = {
    title: "استيراد نسخة احتياطية؟ | بیک اپ واپس لوڈ کریں؟",
    body: `سيتم استبدال البيانات الحالية على هذا الجهاز بـ (${label}).\nموجودہ ڈیٹا اس فائل سے تبدیل ہو جائے گا۔`,
    okLabel: "⬆️ استيراد",
    okLabelUr: "لوڈ کریں",
    okClass: "btn-ok",
    cb: () => {
      state = normalizeState(parsed);
      noteSeq = nextNoteId(state);
      document.documentElement.setAttribute("data-theme", state.theme);
      walkSkipped.clear(); walkReview = false; undoStack = [];
      save();
      notify("✅ تم الاستيراد بنجاح | بیک اپ کامیابی سے لوڈ ہو گیا");
      render();
    }
  };
  renderModal();
}

document.getElementById("json-in").addEventListener("change", (ev) => {
  const file = ev.target.files?.[0]; if (!file) return;
  const rd = new FileReader();
  rd.onload = () => {
    try { askImport(safeParse(String(rd.result)), file.name); }
    catch (e) { notify("⛔ ملف غير صالح | یہ درست فائل نہیں ہے", "warn"); }
  };
  rd.readAsText(file);
  ev.target.value = "";
});

// =============================================================================
// 7. الواجهة (عربي + أوردو في كل عنصر مرئي بلا استثناء)
// =============================================================================
function renderTop() {
  const s = computeStats();
  const tab2Count = s.allPendingHeaters + s.dueTotal;
  document.getElementById("top-inner").innerHTML = `
    <div class="row between">
      <div class="row" style="gap:4px">
        <span class="title">سكن جامعة 3<span class="ur">یونیورسٹی ہاسٹل 3</span></span>
        <span class="pill p-ok">ج/ر${state.roundNum}</span>
        <span class="pill">${s.supVisited}/${TOTAL_ROOMS}</span>
        ${s.allCleanRooms ? `<span class="pill p-clean">🗑️${s.allCleanRooms}</span>` : ""}
        ${s.allPendingHeaters ? `<span class="pill p-heater">⏳${s.allPendingHeaters}</span>` : ""}
        ${s.dueTotal ? `<span class="pill p-urg">🔔${s.dueTotal}</span>` : ""}
      </div>
      <div class="row" style="gap:4px">
        <button class="btn-ghost" onclick="toggleTheme()" title="ليلي / نهاري | دن / رات">${state.theme === "dark" ? bi("☀️ نهاري", "دن") : bi("🌙 ليلي", "رات")}</button>
        <button class="btn-ghost" onclick="doUndo()" ${undoStack.length ? "" : "disabled"}>${bi(`↩️ تراجع ${undoStack.length || ""}`, "واپسی")}</button>
      </div>
    </div>
    ${storageError ? `<div class="warn-banner">⚠️ تعذّر الحفظ المحلي على المتصفح — انسخ كود التسليم قبل إغلاق الصفحة<span class="ur">براؤزر میں محفوظ نہیں ہو سکا — بند کرنے سے پہلے حوالگی کوڈ کاپی کریں</span></div>` : ""}
    <div class="nav-tabs">
      <button class="tab-btn ${state.view === "walk" ? "active" : ""}" onclick="setView('walk')">${bi("🚶 الجولة", "راؤنڈ")}</button>
      <button class="tab-btn ${state.view === "wa" ? "active" : ""}" onclick="setView('wa')">${bi(`📲 التقارير والتسليم${tab2Count ? ` (${tab2Count})` : ""}`, "رپورٹس اور حوالگی")}</button>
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
  const doneN = codes.filter(c => isAnyVisited(state.rooms[c])).length;
  const complete = doneN === fl.count && !walkReview;
  const bf = s.byFloor[fl.code];

  const dueBanner = s.dueTotal > 0
    ? `<button class="due-banner" onclick="setView('wa')">${bi(
        `🔔 حان موعد المراجعة اليوم: ${s.duePestCount ? `مبيد (${s.duePestCount})` : ""}${s.duePestCount && s.dueCleanCount ? " • " : ""}${s.dueCleanCount ? `نظافة (${s.dueCleanCount})` : ""}`,
        `آج چیک کرنے کا وقت: ${s.duePestCount ? `اسپرے (${s.duePestCount})` : ""}${s.duePestCount && s.dueCleanCount ? " • " : ""}${s.dueCleanCount ? `صفائی (${s.dueCleanCount})` : ""} — کھولنے کے لیے دبائیں`
      )}</button>`
    : "";

  const floorHeader = `
  <section class="card" style="padding:7px">
    <div class="floor-bar">
      ${FLOORS.map(f => {
        const b = s.byFloor[f.code];
        return `<button class="floor-btn ${f.code === state.floor ? "active" : ""}" onclick="setFloor('${f.code}')">${f.short}<span class="ur">${f.shortUr}</span><span class="cnt">${b.anyVisited}/${f.count}</span>${b.supIssueTotal ? `<span class="ind">●${b.supIssueTotal}</span>` : ""}</button>`;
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
          if (r.clean && isPendingHeater(r)) cls = "st-both";
          else if (isPendingHeater(r)) cls = "st-heater";
          else if (r.clean) cls = "st-clean";
          else if (r.heaterStatus === "confiscated") cls = "st-conf";
          else if (r.heaterStatus === "basket") cls = "st-basket";
          else if (r.locked) cls = "st-locked";
          else if (r.okClear) cls = "st-ok";
          else if (r.pest) cls = "st-pest";
          else if (r.fault) cls = "st-fault";
          else if (r.transfer && r.transfer !== "none") cls = "st-trans";
          if (c === state.selRoom) cls += " st-sel";
          const hIco = r.heaterStatus === "pending" ? "⏳" : r.heaterStatus === "confiscated" ? "✅" : r.heaterStatus === "basket" ? "📥" : "";
          const tag = [
            r.clean ? "🗑️" : "",
            hIco,
            r.locked ? "🔒" : (r.okClear && !hasSupIssue(r) && !hIco ? "✓" : ""),
            r.pest ? "🪲" : "",
            r.fault ? "🔧" : "",
            r.transfer && r.transfer !== "none" ? "⇄" : "",
            r.notes.length ? "📝" : ""
          ].filter(Boolean).join("");
          return `<button class="rm ${cls}" onclick="pickRoom('${c}')">${c}<span class="tag">${tag || "—"}</span></button>`;
        }).join("")}
      </div>
      <div class="legend">
        <span><i style="background:var(--ok)"></i>سليمة/ٹھیک</span>
        <span><i style="background:var(--clean)"></i>نظافة/صفائی</span>
        <span><i style="background:var(--heater)"></i>انتظار/انتظار</span>
        <span><i style="background:var(--conf)"></i>مصادرة/ضبط</span>
        <span><i style="background:var(--basket)"></i>سبت/ٹوکری</span>
        <span><i style="background:var(--pest)"></i>مبيد/اسپرے</span>
        <span><i style="background:var(--fault)"></i>صيانة/خرابی</span>
        <span><i style="background:var(--trans)"></i>تحويل/تبادلہ</span>
      </div>
    </section>`;
  }

  if (complete) {
    const lockedHere = codes.filter(c => state.rooms[c].locked);
    const nextFl = findNextUnvisitedFloor();
    return dueBanner + floorHeader + `
    <section class="card" style="display:flex;flex-direction:column;gap:9px;border-color:var(--ok)">
      <div class="title" style="font-size:17px">✅ اكتمل ${esc(fl.name)}<span class="ur">${esc(fl.urdu)} مکمل ہو گیا</span></div>
      <div class="row">
        <span class="pill p-clean">🗑️ نظافة/صفائی ${bf.cleanOnly.length + bf.both.length}</span>
        <span class="pill p-heater">⏳ انتظار ${bf.heaterPendingOnly.length + bf.both.length}</span>
        <span class="pill p-conf">✅ مصادرة/ضبط ${bf.confiscated.length}</span>
        <span class="pill p-basket">📥 سبت/ٹوکری ${bf.baskets.length}</span>
        <span class="pill">🔒 مقفلة/بند ${lockedHere.length}</span>
      </div>
      <button class="walk-ok" onclick="walkNextFloor()">${nextFl ? bi(`${esc(nextFl.name)} التالي ▶`, `اگلی منزل: ${esc(nextFl.urdu)}`) : bi("📲 التقارير والتسليم", "رپورٹس اور حوالگی دیکھیں")}</button>
      <div class="grid-2">
        <button onclick="toggleMap()">${state.showMap ? bi("إخفاء الخريطة", "نقشہ چھپائیں") : bi("🗺️ عرض الخريطة", "نقشہ دکھائیں")}</button>
        ${lockedHere.length ? `<button onclick="revisitLocked()">${bi(`🔒 المقفلة (${lockedHere.length})`, "بند کمروں پر جائیں")}</button>` : `<button onclick="walkPrev()">${bi("⬅ راجع غرفة", "پچھلا کمرہ")}</button>`}
      </div>
    </section>` + mapHtml;
  }

  const code = state.selRoom, r = state.rooms[code];
  const supIssue = hasSupIssue(r);
  const chips = [];
  if (r.clean && isPendingHeater(r)) chips.push(`<span class="pill p-both">⚠️ انتظار + نظافة | صفائی</span>`);
  else {
    if (r.clean) {
      const cPassed = daysElapsed(r.cleanAt);
      const cDue = cPassed >= state.cleanReviewDays;
      chips.push(`<span class="pill ${cDue ? "p-urg" : "p-clean"}">🗑️ نظافة/صفائی${cDue ? " • حان الموعد/آج" : ` • چیک ${dueDateShort(r.cleanAt, state.cleanReviewDays)}`}</span>`);
    }
    if (isPendingHeater(r)) chips.push(`<span class="pill p-heater">⏳ انتظار | حوالے کا انتظار</span>`);
  }
  if (r.heaterStatus === "confiscated") chips.push(`<span class="pill p-conf">✅ مصادرة | ضبط</span>`);
  if (r.heaterStatus === "basket") chips.push(`<span class="pill p-basket">📥 سبت | ٹوکری</span>`);
  if (r.locked) chips.push(`<span class="pill">🔒 مقفلة | بند</span>`);
  if (r.okClear && !supIssue) chips.push(`<span class="pill p-ok">✓ سليمة | ٹھیک</span>`);
  if (r.pest) {
    const pPassed = daysElapsed(r.pestAt);
    const pDue = pPassed >= PEST_REVIEW_DAYS;
    chips.push(`<span class="pill ${pDue ? "p-urg" : "p-pest"}">🪲 مبيد/اسپرے${pDue ? " • الآن/آج" : ` • چیک ${dueDateShort(r.pestAt, PEST_REVIEW_DAYS)}`}</span>`);
  }
  if (r.fault) chips.push(`<span class="pill p-fault">🔧 صيانة/خرابی</span>`);
  if (r.transfer && r.transfer !== "none") {
    chips.push(`<span class="pill p-trans">⇄ ${TRANSFER_LABELS[r.transfer]}</span>`);
  }

  const idx = codes.indexOf(code);
  const strip = codes.slice(Math.max(0, idx - 2), idx + 5).map(c => {
    const x = state.rooms[c];
    const cls = c === code ? "cur" : hasSupIssue(x) ? "d-bad" : x.locked ? "d-lock" : isSupVisited(x) ? "d-ok" : (x.pest || x.fault) ? "d-work" : "";
    return `<button class="dot ${cls}" onclick="pickRoom('${c}')">${c}</button>`;
  }).join("");

  const mainBtn = supIssue
    ? `<button class="walk-ok" style="background:var(--surface-3);color:var(--ink);border-color:var(--line)" onclick="walkAdvance('${code}')">${bi("⏭ التالي", "اگلا کمرہ")}</button>`
    : isCollectedHeater(r)
      ? `<button class="walk-ok" style="background:var(--conf-bg);color:var(--conf);border-color:var(--conf)" onclick="walkAdvance('${code}')">${bi("⏭ التالي (تم استلام السخان)", "اگلا کمرہ (ہیٹر موصول)")}</button>`
      : `<button class="walk-ok" onclick="walkStamp('ok')">${bi("✓ سليمة (نظافة/سخان)", "ٹھیک ہے (صفائی اور ہیٹر)")}</button>`;

  const cleanNoteSet = new Set(cleanNotesOf(r).map(n => n.text));
  const cleanChipsHtml = (r.clean || state.noteTarget === "clean") ? `
    <div class="clean-chips-box">
      <div class="row between">
        <span class="sub" style="color:var(--clean)">🗑️ ملاحظات نظافة سريعة (للمشرف فقط)<span class="ur">صفائی کے تیز نوٹس (صرف سپروائزر کے لیے)</span></span>
        <span class="sub">مراجعة كل ${state.cleanReviewDays} أيام<span class="ur">ہر ${state.cleanReviewDays} دن بعد چیک</span></span>
      </div>
      <div class="chips-wrap">
        ${CLEAN_PRESETS.map((p, i) => `<button class="chip-btn ${cleanNoteSet.has(p.ar) ? "on" : ""}" onclick="toggleCleanChip('${code}',${i})">${bi(esc(p.ar), esc(p.ur))}</button>`).join("")}
      </div>
    </div>` : "";

  const notePh = state.noteTarget === "clean"
    ? `ملاحظة نظافة (${code}) | صفائی نوٹ...`
    : state.noteTarget === "worker"
      ? `ملاحظة للعامل (${code}) | ورکر نوٹ...`
      : `ملاحظة للمشرف (${code}) | سپروائزر نوٹ...`;

  const hasTr = r.transfer && r.transfer !== "none";
  const transferBoxHtml = `
    <details class="transfer-box" ${hasTr ? "open" : ""}>
      <summary>⇄ تم إرسال طلب تحويل (داخلي / خارجي)${hasTr ? ` — ${TRANSFER_LABELS[r.transfer]}` : " — نادر"}<span class="ur">تبادلے کی درخواست بھیجی گئی (اندرونی / بیرونی)${hasTr ? "" : " — کم استعمال"}</span></summary>
      <div class="transfer-grid">
        <button class="${r.transfer === "internal" ? "on-trans" : ""}" onclick="setTransfer('${code}','internal')">${bi("⇄ تحويل داخلي", "اندرونی تبادلہ")}</button>
        <button class="${r.transfer === "external" ? "on-trans" : ""}" onclick="setTransfer('${code}','external')">${bi("⇄ تحويل خارجي", "بیرونی تبادلہ")}</button>
      </div>
      ${hasTr ? `<div class="row between" style="margin-top:6px"><span class="sub">${r.transferAt ? `سُجّل / درج: ${fmtShortDate(r.transferAt)} ${fmtGregTime(r.transferAt)}` : "تم إرسال الطلب / درخواست بھیج دی گئی"}</span><button class="btn-ghost" onclick="setTransfer('${code}','none')">${bi("✕ إلغاء", "ختم کریں")}</button></div>` : ""}
    </details>`;

  return dueBanner + floorHeader + `
  <section class="card" style="display:flex;flex-direction:column;gap:9px;border-color:var(--line-strong)">
    <div class="row between" style="align-items:flex-start">
      <div>
        <div class="sub">${esc(fl.name)} • ${doneN}/${fl.count}<span class="ur">${esc(fl.urdu)}</span></div>
        <div class="walk-num">${code}</div>
      </div>
      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:5px;max-width:62%">
        <div class="row" style="gap:4px">
          <button class="btn-ghost ${state.pinRoom ? "pin-on" : ""}" onclick="togglePin()">${state.pinRoom ? bi("📌 مثبّتة", "پن شدہ") : bi("📌 ثبّت", "پن کریں")}</button>
          <button class="btn-ghost" onclick="toggleMap()">${state.showMap ? bi("✖ الخريطة", "نقشہ بند") : bi("🗺️ الخريطة", "نقشہ")}</button>
        </div>
        <div class="row" style="justify-content:flex-end;gap:3px">${chips.join("")}</div>
      </div>
    </div>

    ${mainBtn}

    <div class="walk-grid">
      <button class="${r.clean && !isPendingHeater(r) ? "on-clean" : ""}" onclick="walkStamp('clean')">${bi("🗑️ نظافة", "صفائی")}</button>
      <button class="${isPendingHeater(r) && !r.clean ? "on-heater" : ""}" onclick="walkStamp('heater_pending')">${bi("⏳ بانتظار التسليم", "حوالے کا انتظار")}</button>
      <button class="${r.heaterStatus === "confiscated" ? "on-conf" : ""}" onclick="walkStamp('heater_confiscated')">${bi("✅ تم المصادرة", "ضبط ہو گیا")}</button>
      <button class="${r.clean && isPendingHeater(r) ? "on-both" : ""}" onclick="walkStamp('both')">${bi("⚠️ سخان+نظافة", "ہیٹر + صفائی")}</button>
      <button class="${r.heaterStatus === "basket" ? "on-basket" : ""}" onclick="walkStamp('heater_basket')">${bi("📥 بالسبت", "ٹوکری میں")}</button>
      <button class="${r.locked ? "on-locked" : ""}" onclick="walkStamp('locked')">${bi("🔒 مقفلة", "بند کمرہ")}</button>
    </div>

    <div class="worker-zone">
      <span class="sub">👷 للعامل فقط (المبيد مراجعته كل 3 أيام — لا يظهر للمشرف)<span class="ur">صرف ورکر کے لیے (اسپرے ہر 3 دن بعد چیک — سپروائزر کو نظر نہیں آتا)</span></span>
      <div class="worker-grid">
        <button class="${r.pest ? "on-pest" : ""}" onclick="walkStamp('pest')">${bi("🪲 بق ← مبيد (3 أيام)", "کیڑے مار دوا (3 دن)")}</button>
        <button class="${r.fault ? "on-fault" : ""}" onclick="walkStamp('fault')">${bi("🔧 صيانة عامة", "عام خرابی چیک")}</button>
      </div>
    </div>

    ${cleanChipsHtml}

    <div class="dots">${strip}</div>

    <div class="note-box">
      <div class="seg seg-full">
        <button class="${state.noteTarget === "clean" ? "active-c" : ""}" onclick="setNoteTarget('clean')">${bi("نظافة", "صفائی")}</button>
        <button class="${state.noteTarget === "sup" ? "active" : ""}" onclick="setNoteTarget('sup')">${bi("مشرف", "سپروائزر")}</button>
        <button class="${state.noteTarget === "worker" ? "active-w" : ""}" onclick="setNoteTarget('worker')">${bi("عامل", "ورکر")}</button>
      </div>
      <div class="row" style="flex-wrap:nowrap">
        <input id="note-in" type="text" maxlength="140" placeholder="${notePh}" onkeydown="if(event.key==='Enter') addNote('${code}')" />
        <button class="btn-fault" style="flex-shrink:0;padding:7px 11px" onclick="addNote('${code}')">${bi("حفظ", "محفوظ")}</button>
      </div>
    </div>

    ${r.notes.length ? `<div style="display:flex;flex-direction:column;gap:4px">${r.notes.map(n => {
      const pCls = n.target === "worker" ? "p-pest" : n.target === "clean" ? "p-clean" : "p-ok";
      const pLbl = n.target === "worker" ? "عامل/ورکر" : n.target === "clean" ? "نظافة/صفائی" : "مشرف/سپروائزر";
      const disp = n.target === "clean" ? fmtCleanNote(n.text) : n.text;
      return `<div class="note-row"><span class="pill ${pCls}">${pLbl}</span><span class="nt">${esc(disp)}</span><button class="btn-ghost" onclick="delNote('${code}',${n.id})" aria-label="حذف / ہٹائیں">✖</button></div>`;
    }).join("")}</div>` : ""}

    ${transferBoxHtml}

    <div class="nav-bottom">
      <button class="btn-ghost" onclick="walkPrev()">${bi("⬅ السابقة", "پچھلا")}</button>
      <button class="btn-ghost" onclick="walkSkip()">${bi("⏭ تخطي", "چھوڑیں")}</button>
      <button class="btn-ghost" onclick="setView('wa')">${bi("📲 التقارير ←", "رپورٹس دیکھیں")}</button>
    </div>
  </section>` + mapHtml;
}

function renderReports() {
  const s = computeStats();
  const txt = buildReport(state.waMode);
  const waHref = CFG.waPhone && state.waMode !== "handoff"
    ? `https://wa.me/${CFG.waPhone}?text=${encodeURIComponent(txt)}`
    : `https://wa.me/?text=${encodeURIComponent(txt)}`;

  const histChron = state.history.slice().reverse();
  const safetyPts = histChron.map(h => h.safetyPct).filter(v => v !== null);
  if (s.safetyPct !== null) safetyPts.push(s.safetyPct);

  let trendSummary = "";
  if (state.history.length > 0) {
    const prev = state.history[0];
    const pClean = prev.cleanOnly + prev.both;
    const pPend = prev.heaterPending + prev.both;
    const pColl = (prev.confiscated || 0) + (prev.baskets || 0);
    const bits = [];
    if (s.safetyPct !== null && prev.safetyPct !== null) bits.push(`الالتزام/درستگی <b>${deltaTxt(s.safetyPct, prev.safetyPct, "%")}</b>`);
    bits.push(`النظافة/صفائی <b>${deltaTxt(s.allCleanRooms, pClean)}</b>`);
    bits.push(`انتظار <b>${deltaTxt(s.allPendingHeaters, pPend)}</b>`);
    bits.push(`مصادرة وسبت/ضبط و ٹوکری <b>${deltaTxt(s.collectedHeaters, pColl)}</b>`);
    trendSummary = `مقارنة بالجولة ${prev.round} (${prev.date}) | راؤنڈ ${prev.round} سے موازنہ:<br>${bits.join(" • ")}`;
  } else {
    trendSummary = `بعد إرسال تقارير هذه الجولة، اضغط <b>«حفظ الجولة في التطور»</b> بالأسفل.<span class="ur">اس راؤنڈ کی رپورٹس بھیجنے کے بعد نیچے «محفوظ کریں اور نیا راؤنڈ» دبائیں۔</span>`;
  }

  const allPendingCodes = s.heaterPendingOnly.concat(s.both).sort((a, b) => Number(a) - Number(b));
  const pendingPanelHtml = allPendingCodes.length ? `
  <section class="card" style="display:flex;flex-direction:column;gap:7px;border-color:var(--heater)">
    <div class="row between">
      <span class="title">⏳ سخانات بانتظار التسليم (${allPendingCodes.length})<span class="ur">حوالے کے منتظر ہیٹر</span></span>
      <span class="sub">حدّث فور انتهاء الطبخ<span class="ur">کھانا پکنے کے بعد اپ ڈیٹ کریں</span></span>
    </div>
    ${allPendingCodes.map(c => {
      const r = state.rooms[c];
      const f = FLOOR_BY_CODE[c];
      const timeTag = r.pendingAt ? ` • منذ/سے ${fmtGregTime(r.pendingAt)}` : "";
      const cleanTag = r.clean ? ` <span class="pill p-clean">مع نظافة/صفائی سمیت</span>` : "";
      return `
      <div class="pend-row">
        <div class="pend-top">
          <div class="row" style="gap:5px">
            <button class="btn-ghost" style="font-size:13px;font-weight:900;color:var(--ink)" onclick="jumpToRoom('${c}')">${c}</button>
            <span class="sub">${f.short}/${f.shortUr}${timeTag}</span>${cleanTag}
          </div>
          <div class="pend-acts" style="flex:0 0 auto">
            <button class="on-conf" onclick="resolveHeater('${c}','confiscated')">${bi("✅ تم المصادرة", "ضبط ہو گیا")}</button>
            <button class="on-basket" onclick="resolveHeater('${c}','basket')">${bi("📥 بالسبت", "ٹوکری میں")}</button>
          </div>
        </div>
      </div>`;
    }).join("")}
  </section>` : "";

  const transferCodes = s.transfersInternal.concat(s.transfersExternal).sort((a, b) => Number(a) - Number(b));
  const transfersPanelHtml = transferCodes.length ? `
  <section class="card" style="display:flex;flex-direction:column;gap:6px;border-color:var(--trans)">
    <div class="row between">
      <span class="title" style="font-size:14px">⇄ طلبات تحويل مرسلة (${transferCodes.length})<span class="ur">تبادلے کی بھیجی گئی درخواستیں</span></span>
      <span class="sub">داخلي/اندرونی: ${s.transfersInternal.length} • خارجي/بیرونی: ${s.transfersExternal.length}</span>
    </div>
    ${transferCodes.map(c => {
      const r = state.rooms[c];
      const lbl = TRANSFER_LABELS[r.transfer] || r.transfer;
      const tTag = r.transferAt ? ` • ${fmtShortDate(r.transferAt)} ${fmtGregTime(r.transferAt)}` : "";
      return `
      <div class="note-row">
        <button class="btn-ghost" style="font-size:12.5px;font-weight:900;color:var(--ink)" onclick="jumpToRoom('${c}')">${c}</button>
        <span class="pill p-trans">${lbl}</span>
        <span class="nt sub">${FLOOR_BY_CODE[c].short}/${FLOOR_BY_CODE[c].shortUr}${tTag}</span>
        <button class="btn-ghost" onclick="setTransfer('${c}','none')" title="إلغاء / ختم کریں">✕</button>
      </div>`;
    }).join("")}
  </section>` : "";

  const totalReviews = s.pestReviews.length + s.cleanReviews.length;
  const reviewStatusBadge = (item, cycleDays) => {
    if (item.due) {
      return item.passed > cycleDays
        ? `<span class="pill p-urg">🔔 متأخر/تاخیر ${dayWordBi(item.passed - cycleDays)} (${item.dueStr})</span>`
        : `<span class="pill p-urg">🔔 حان الموعد اليوم | آج چیک (${item.dueStr})</span>`;
    }
    return `<span class="pill">⏳ باقي/باقی ${dayWordBi(item.left)} (${item.dueStr})</span>`;
  };

  const reviewPanelHtml = `
  <section class="card" style="display:flex;flex-direction:column;gap:8px;border-color:${s.dueTotal ? "var(--urg)" : "var(--line-strong)"}">
    <div class="row between">
      <span class="title">📅 انتظار المراجعة (${totalReviews}${s.dueTotal ? ` • مستحق ${s.dueTotal}` : ""})<span class="ur">چیکنگ کا انتظار${s.dueTotal ? ` • آج واجب ${s.dueTotal}` : ""}</span></span>
      <div class="seg" aria-label="دورة مراجعة النظافة / صفائی چیک کا دورانیہ">
        <button class="${state.cleanReviewDays === 5 ? "active-c" : ""}" onclick="setCleanCycle(5)">${bi("نظافة 5 أيام", "صفائی 5 دن")}</button>
        <button class="${state.cleanReviewDays === 6 ? "active-c" : ""}" onclick="setCleanCycle(6)">${bi("نظافة 6 أيام", "صفائی 6 دن")}</button>
      </div>
    </div>

    ${!totalReviews ? `<div class="sub">لا توجد غرف في انتظار المراجعة حالياً.<span class="ur">ابھی کوئی کمرہ چیکنگ کے انتظار میں نہیں ہے۔</span></div>` : ""}

    ${s.pestReviews.length ? `
      <div class="rev-sub">
        <span style="color:var(--pest)">🪲 متابعة المبيد — كل 3 أيام (${s.pestReviews.length})<span class="ur">اسپرے فالو اپ — ہر 3 دن بعد</span></span>
        ${s.duePestCount ? `<span class="pill p-urg">مستحق/واجب ${s.duePestCount}</span>` : ""}
      </div>
      ${s.pestReviews.map(item => `
        <div class="pend-row ${item.due ? "due" : ""}">
          <div class="pend-top">
            <div class="row" style="gap:4px">
              <button class="btn-ghost" style="font-size:13px;font-weight:900;color:var(--ink)" onclick="jumpToRoom('${item.code}')">${item.code}</button>
              <span class="sub">${FLOOR_BY_CODE[item.code].short}/${FLOOR_BY_CODE[item.code].shortUr}</span>
              ${item.checks > 1 ? `<span class="pill p-pest">مرّة/بار ${item.checks}</span>` : ""}
              ${item.carried ? `<span class="pill">مرحّلة/منتقل</span>` : ""}
            </div>
            ${reviewStatusBadge(item, PEST_REVIEW_DAYS)}
          </div>
          ${item.notes.length ? `<div class="sub" style="color:var(--ink)">📝 ${esc(item.notes.map(n => n.text).join(" | "))}</div>` : ""}
          <div class="pend-acts">
            <button class="on-ok" onclick="resolvePestReview('${item.code}','done')">${bi("✅ تم / خلصت", "مکمل ہو گیا")}</button>
            <button class="on-pest" onclick="resolvePestReview('${item.code}','snooze')">${bi("🔁 لسه (+3 أيام)", "باقی ہے (+3 دن)")}</button>
          </div>
        </div>
      `).join("")}
    ` : ""}

    ${s.cleanReviews.length ? `
      <div class="rev-sub" style="margin-top:4px">
        <span style="color:var(--clean)">🗑️ متابعة النظافة — كل ${state.cleanReviewDays} أيام (${s.cleanReviews.length})<span class="ur">صفائی فالو اپ — ہر ${state.cleanReviewDays} دن بعد</span></span>
        ${s.dueCleanCount ? `<span class="pill p-urg">مستحق/واجب ${s.dueCleanCount}</span>` : ""}
      </div>
      ${s.cleanReviews.map(item => `
        <div class="pend-row ${item.due ? "due" : ""}">
          <div class="pend-top">
            <div class="row" style="gap:4px">
              <button class="btn-ghost" style="font-size:13px;font-weight:900;color:var(--ink)" onclick="jumpToRoom('${item.code}')">${item.code}</button>
              <span class="sub">${FLOOR_BY_CODE[item.code].short}/${FLOOR_BY_CODE[item.code].shortUr}</span>
              ${item.checks > 1 ? `<span class="pill p-clean">مرّة/بار ${item.checks}</span>` : ""}
              ${item.carried ? `<span class="pill">مرحّلة/منتقل</span>` : ""}
              ${isPendingHeater(state.rooms[item.code]) ? `<span class="pill p-heater">مع سخان/ہیٹر سمیت</span>` : ""}
            </div>
            ${reviewStatusBadge(item, state.cleanReviewDays)}
          </div>
          ${item.notes.length ? `<div class="sub" style="color:var(--ink)">🗑️ ${esc(item.notes.map(n => fmtCleanNote(n.text)).join("، "))}</div>` : `<div class="sub">بدون ملاحظة نظافة بعد | ابھی صفائی کا کوئی نوٹ نہیں</div>`}
          <details class="inline-note">
            <summary>+ إضافة ملاحظة نظافة | صفائی نوٹ شامل کریں</summary>
            <div class="note-add-row">
              <input id="rev-note-clean-${item.code}" type="text" maxlength="140" placeholder="ملاحظة نظافة / صفائی نوٹ..." onkeydown="if(event.key==='Enter') addReviewNote('${item.code}','clean')" />
              <button class="btn-ok" style="flex-shrink:0;padding:6px 10px" onclick="addReviewNote('${item.code}','clean')">${bi("حفظ", "محفوظ")}</button>
            </div>
          </details>
          <div class="pend-acts">
            <button class="on-ok" onclick="resolveCleanReview('${item.code}','done')">${bi("✅ ضبطت", "ٹھیک ہو گیا")}</button>
            <button class="on-clean" onclick="resolveCleanReview('${item.code}','snooze')">${bi(`🔁 باقي (+${state.cleanReviewDays} أيام)`, `باقی ہے (+${state.cleanReviewDays} دن)`)}</button>
          </div>
        </div>
      `).join("")}
    ` : ""}
  </section>`;

  const bkMetaTxt = state.lastBackupAt
    ? `آخر نسخ / آخری کاپی: ${fmtShortDate(state.lastBackupAt)} ${fmtGregTime(state.lastBackupAt)} • جارٍ تجهيز الكود / کوڈ تیار ہو رہا ہے...`
    : "جارٍ تجهيز الكود المضغوط / کوڈ تیار ہو رہا ہے...";

  const handoffCardHtml = `
  <section class="card handoff-card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between">
      <span class="title">🤝 كود التسليم للواتساب (بدون سحابة)<span class="ur">واٹس ایپ حوالگی کوڈ (بغیر کلاؤڈ)</span></span>
      <span class="pill p-fault">SJ3 مضغوط/کمپریسڈ</span>
    </div>
    <div class="handoff-warn">⚠️ للمشرف التالي أو لنفسك في الخاص فقط — الكود يحوي كل البيانات (مع المبيد والصيانة). لا ترسله في قروب المدير.<span class="ur">صرف اگلے سپروائزر یا اپنے پرائیویٹ چیٹ کے لیے — کوڈ میں مکمل ڈیٹا ہے، منیجر گروپ میں نہ بھیجیں۔</span></div>
    <div class="sub" id="handoff-meta">${bkMetaTxt}</div>
    <div class="grid-2">
      <button class="btn-fault" onclick="copyHandoffCode()">${bi("📋 نسخ كود التسليم", "حوالگی کوڈ کاپی کریں")}</button>
      <a id="wa-handoff-link" class="btn-link btn-wa hidden" href="https://wa.me/" target="_blank" rel="noopener noreferrer">${bi("📤 إرسال الكود بواتساب", "کوڈ واٹس ایپ پر بھیجیں")}</a>
    </div>
    <button class="btn-ghost" onclick="toggleHandoffPreview()">${showHandoffBox ? bi("إخفاء نص الكود", "کوڈ چھپائیں") : bi("👁️ إظهار نص الكود للنسخ اليدوي", "دستی کاپی کے لیے کوڈ دکھائیں")}</button>
    <textarea id="handoff-out" class="code-box ${showHandoffBox ? "" : "hidden"}" rows="3" readonly aria-label="كود التسليم / حوالگی کوڈ"></textarea>
    <div class="sep-line"></div>
    <span class="sub" style="color:var(--ink);font-weight:900">📥 استلام كود تسليم من مشرف آخر (أو استعادة نسختك)<span class="ur">دوسرے سپروائزر سے حوالگی کوڈ لوڈ کریں (یا اپنا بیک اپ بحال کریں)</span></span>
    <textarea id="handoff-in" class="code-box" rows="2" placeholder="الصق رسالة الكود (SJ3...END) | کوڈ یہاں پیسٹ کریں..."></textarea>
    <button class="btn-ok" onclick="restoreHandoffFromInput()">${bi("⬆️ استعادة / استلام الكود", "کوڈ لوڈ کریں")}</button>
  </section>`;

  return reviewPanelHtml + pendingPanelHtml + transfersPanelHtml + `
  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between">
      <span class="title">🧹 إحصائية المشرف (نظافة وسخانات فقط)<span class="ur">سپروائزر کے اعداد و شمار (صرف صفائی اور ہیٹر)</span></span>
      <span class="pill p-ok">ج/راؤنڈ ${state.roundNum}</span>
    </div>
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">${bi("المُزار", "چیک شدہ")}</div><div class="val">${s.supVisited}/${TOTAL_ROOMS}</div><div class="mini">${s.supCoveragePct}% • مقفلة/بند ${s.locked}</div></div>
      <div class="kpi"><div class="lbl">${bi("الالتزام", "درستگی")}</div><div class="val" style="color:var(--ok)">${s.safetyPct === null ? "—" : s.safetyPct + "%"}</div><div class="mini">${s.safeCount}/${s.safetyDenom} غير مقفلة/کھلے</div></div>
      <div class="kpi"><div class="lbl">${bi("نظافة | انتظار | مشترك", "صفائی | انتظار | دونوں")}</div><div class="val" style="color:var(--clean);font-size:14px">${s.cleanOnly.length} | ${s.heaterPendingOnly.length} | ${s.both.length}</div><div class="mini">مفتوح/کھلے ${s.supIssuesTotal}</div></div>
      <div class="kpi"><div class="lbl">${bi("مصادرة | سبت", "ضبط | ٹوکری")}</div><div class="val" style="color:var(--conf);font-size:14px">${s.confiscated.length} | ${s.baskets.length}</div><div class="mini">${s.collectionPct !== null ? `تحصيل/وصولی ${s.collectionPct}%` : "لا سخانات / ہیٹر نہیں"}</div></div>
    </div>

    <div class="table-wrap"><table>
      <thead><tr>
        <th>${bi("الدور", "منزل")}</th>
        <th>${bi("مُزار", "چیک شدہ")}</th>
        <th>${bi("مقفل", "بند")}</th>
        <th>${bi("نظافة", "صفائی")}</th>
        <th>${bi("انتظار", "انتظار")}</th>
        <th>${bi("مشترك", "دونوں")}</th>
        <th>${bi("مصادرة", "ضبط")}</th>
        <th>${bi("سبت", "ٹوکری")}</th>
      </tr></thead>
      <tbody>
        ${FLOORS.map(f => {
          const b = s.byFloor[f.code];
          return `<tr><td><b>${f.name} (${f.short})</b><span class="ur">${f.urdu}</span></td><td>${b.supVisited}/${f.count}</td><td>${b.locked}</td><td style="color:${b.cleanOnly.length ? "var(--clean)" : ""}">${b.cleanOnly.length}</td><td style="color:${b.heaterPendingOnly.length ? "var(--heater)" : ""}">${b.heaterPendingOnly.length}</td><td style="color:${b.both.length ? "var(--both)" : ""}"><b>${b.both.length}</b></td><td style="color:${b.confiscated.length ? "var(--conf)" : ""}">${b.confiscated.length}</td><td>${b.baskets.length}</td></tr>`;
        }).join("")}
      </tbody>
    </table></div>

    <div class="worker-strip">
      <span>👷 للعامل فقط (منفصل تماماً عن المشرف)<span class="ur">صرف ورکر کے لیے (سپروائزر سے مکمل الگ)</span></span>
      <span class="row" style="gap:4px">
        <span class="pill p-pest">🪲 مبيد/اسپرے ${s.pests.length}</span>
        <span class="pill p-fault">🔧 صيانة/خرابی ${s.faults.length}</span>
      </span>
    </div>
  </section>

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <span class="title">📲 إرسال التقارير (كل تقرير معزول)<span class="ur">واٹس ایپ رپورٹس بھیجیں (ہر رپورٹ الگ)</span></span>
    <div class="mode-bar">
      <button class="${state.waMode === "sup" ? "on-ok" : ""}" onclick="setWaMode('sup')">${bi("📊 المشرف / المدير", "سپروائزر / منیجر")}</button>
      <button class="${state.waMode === "worker" ? "on-pest" : ""}" onclick="setWaMode('worker')">${bi("👷 العامل (أردو)", "ورکر (اردو)")}</button>
      <button class="${state.waMode === "heaters" ? "on-heater" : ""}" onclick="setWaMode('heaters')">${bi("🔥 السخانات فقط", "صرف ہیٹر")}</button>
      <button class="${state.waMode === "handoff" ? "on-fault" : ""}" onclick="setWaMode('handoff')">${bi("🤝 تسليم الشفت", "شفٹ حوالگی")}</button>
    </div>
    <pre id="wa-box" class="wa">${esc(txt)}</pre>
    <div class="grid-2">
      <button class="btn-ok" onclick="copyReport()">${bi("📋 نسخ الرسالة", "میسج کاپی کریں")}</button>
      <a class="btn-link btn-wa" href="${waHref}" target="_blank" rel="noopener noreferrer">${bi("📤 فتح واتساب مباشرة", "واٹس ایپ کھولیں")}</a>
    </div>
  </section>

  ${handoffCardHtml}

  <section class="card" style="display:flex;flex-direction:column;gap:8px">
    <div class="row between">
      <span class="title">📈 تطور النظافة والسخانات<span class="ur">صفائی اور ہیٹر کی پیش رفت</span></span>
      <span class="pill">${state.history.length} جولة/راؤنڈ</span>
    </div>
    <div class="trend-box">${trendSummary}</div>
    ${safetyPts.length >= 2 ? sparkSvg(safetyPts) : ""}
    ${state.history.length ? `
    <div class="table-wrap"><table>
      <thead><tr>
        <th>${bi("الجولة", "راؤنڈ")}</th>
        <th>${bi("التاريخ", "تاریخ")}</th>
        <th>${bi("مُزار", "چیک شدہ")}</th>
        <th>${bi("الالتزام", "درستگی")}</th>
        <th>${bi("نظافة", "صفائی")}</th>
        <th>${bi("انتظار", "انتظار")}</th>
        <th>${bi("مشترك", "دونوں")}</th>
        <th>${bi("مصادرة", "ضبط")}</th>
        <th>${bi("سبت", "ٹوکری")}</th>
      </tr></thead>
      <tbody>
        ${state.history.slice(0, 10).map(h => `<tr><td>ج${h.round}</td><td>${esc(h.date)}</td><td>${h.supVisited}/${TOTAL_ROOMS}</td><td>${h.safetyPct === null ? "—" : h.safetyPct + "%"}</td><td>${h.cleanOnly}</td><td>${h.heaterPending}</td><td>${h.both}</td><td>${h.confiscated || 0}</td><td>${h.baskets}</td></tr>`).join("")}
      </tbody>
    </table></div>` : ""}
    <button class="btn-save" style="width:100%" onclick="openSaveNewRoundModal()">${bi(`💾 حفظ الجولة ${state.roundNum} وبدء جولة جديدة`, `راؤنڈ ${state.roundNum} محفوظ کریں اور نیا شروع کریں`)}</button>
  </section>

  <section class="card">
    <details>
      <summary>⚙️ النسخ الاحتياطي JSON والإعدادات (${storageKB} KB)<span class="ur">بیک اپ اور سیٹنگز (${storageKB} KB محفوظ)</span></summary>
      <div style="display:flex;flex-direction:column;gap:8px;margin-top:9px">
        <label class="sub" style="display:flex;align-items:center;gap:6px"><input type="checkbox" ${state.justiceShield ? "checked" : ""} onchange="setShield(this.checked)" /> <span>🛡️ درع العدالة (يمنع تسجيل «بانتظار التسليم» على غرفة فيها طلب مبيد مفتوح)<span class="ur">انصاف شیلڈ (اسپرے والے کمرے پر ہیٹر انتظار نہیں لگاتا)</span></span></label>
        <div class="grid-3">
          <button class="btn-save" onclick="copyBackup()">${bi("📋 نسخ JSON", "JSON کاپی")}</button>
          <button onclick="exportJson()">${bi("⬇️ ملف JSON", "JSON فائل")}</button>
          <button class="btn-urg" onclick="openResetAllModal()">${bi("🗑️ مسح الكل", "سب صاف")}</button>
        </div>
        <textarea id="json-paste" rows="2" placeholder="الصق نص ملف JSON | JSON ٹیکسٹ یہاں پیسٹ کریں..."></textarea>
        <div class="grid-2">
          <button onclick="importPasted()">${bi("⬆️ استيراد JSON", "JSON لوڈ")}</button>
          <button onclick="document.getElementById('json-in').click()">${bi("⬆️ استيراد ملف", "فائل لوڈ")}</button>
        </div>
        <div class="sub">${state.lastBackupAt ? `آخر نسخة / آخری بیک اپ: ${fmtGregDate(state.lastBackupAt)}` : "لم تُأخذ نسخة بعد / ابھی کوئی بیک اپ نہیں لیا گیا"} • Safari على الآيفون قد يمسح التخزين إذا لم يُفتح الرابط لنحو أسبوع، فاحتفظ بكود التسليم في واتساب.<span class="ur">آئی فون Safari تقریباً 7 دن نہ کھولنے پر ڈیٹا مٹا سکتا ہے، اس لیے حوالگی کوڈ واٹس ایپ پر محفوظ رکھیں۔</span></div>
      </div>
    </details>
  </section>
  `;
}

function renderModal() {
  const root = document.getElementById("modal-root");
  if (!activeModal) { root.innerHTML = ""; return; }
  const okTxt = activeModal.okLabelUr ? bi(esc(activeModal.okLabel), esc(activeModal.okLabelUr)) : esc(activeModal.okLabel);
  root.innerHTML = `<div class="overlay" onclick="if(event.target===this) closeModal()">
    <div class="modal">
      <div class="title">${esc(activeModal.title)}</div>
      <div class="modal-body">${esc(activeModal.body)}</div>
      ${activeModal.extraHtml || ""}
      <div class="grid-2">
        <button class="${activeModal.okClass}" onclick="confirmModal()">${okTxt}</button>
        <button onclick="closeModal()">${bi("إلغاء", "منسوخ")}</button>
      </div>
    </div>
  </div>`;
}

function render() {
  renderTop();
  document.getElementById("app").innerHTML = state.view === "walk" ? renderWalk() : renderReports();
  renderModal();
  if (state.view === "wa") refreshHandoffPreview();
}

window.setView = v => { state.view = v; save(false); render(); };
window.setFloor = fc => {
  state.floor = fc; walkSkipped.clear(); walkReview = false;
  const fl = FLOORS.find(f => f.code === fc);
  if (fl && FLOOR_BY_CODE[state.selRoom]?.code !== fc) {
    state.selRoom = walkNext(String(fl.start + fl.count - 1)) || String(fl.start);
  }
  buzz(6); save(false); render();
};
window.pickRoom = c => { if (VALID_CODES.has(c)) { state.selRoom = c; state.floor = FLOOR_BY_CODE[c].code; walkReview = true; buzz(6); save(false); render(); } };
window.jumpToRoom = c => { if (VALID_CODES.has(c)) { state.selRoom = c; state.floor = FLOOR_BY_CODE[c].code; state.view = "walk"; walkReview = true; buzz(6); save(false); render(); } };
window.toggleMap = () => { state.showMap = !state.showMap; save(false); render(); };
window.togglePin = () => { state.pinRoom = !state.pinRoom; save(false); notify(state.pinRoom ? "📌 مثبّتة لإضافة أكثر من علامة | کمرہ پن کر دیا گیا" : "الانتقال التلقائي مفعّل | خودکار اگلا کمرہ فعال"); render(); };
window.toggleTheme = () => { state.theme = state.theme === "dark" ? "light" : "dark"; document.documentElement.setAttribute("data-theme", state.theme); save(false); render(); };
window.setShield = v => { state.justiceShield = Boolean(v); save(); render(); };
window.setCleanCycle = d => { state.cleanReviewDays = Number(d) === 6 ? 6 : 5; save(); notify(`مراجعة النظافة كل ${state.cleanReviewDays} أيام | صفائی چیک ہر ${state.cleanReviewDays} دن بعد`); render(); };
window.setNoteTarget = t => { state.noteTarget = ["clean", "sup", "worker"].includes(t) ? t : "clean"; save(false); render(); };
window.setTransfer = setTransfer;
window.toggleCleanChip = toggleCleanChip;
window.walkStamp = walkStamp; window.walkSkip = walkSkip; window.walkPrev = walkPrev;
window.walkAdvance = walkAdvance; window.walkNextFloor = walkNextFloor;
window.resolveHeater = resolveHeater;
window.resolveCleanReview = resolveCleanReview;
window.resolvePestReview = resolvePestReview;
window.addReviewNote = addReviewNote;
window.revisitLocked = () => {
  const fl = FLOORS.find(f => f.code === state.floor);
  const c = floorCodes(fl).find(x => state.rooms[x].locked);
  if (c) { state.selRoom = c; walkReview = true; save(false); render(); }
};
window.doUndo = doUndo;
window.setWaMode = m => { state.waMode = m; save(false); render(); };
window.copyReport = () => copyText(buildReport(state.waMode), "📋 نُسخت الرسالة | میسج کاپی ہو گیا");
window.copyHandoffCode = copyHandoffCode;
window.toggleHandoffPreview = toggleHandoffPreview;
window.restoreHandoffFromInput = restoreHandoffFromInput;
window.addNote = code => {
  const el = document.getElementById("note-in");
  if (!el || !el.value.trim()) return;
  pushUndo(`ملاحظة / نوٹ ${code}`);
  state.rooms[code].notes.push({ id: noteSeq++, text: el.value.trim().slice(0, 140), target: state.noteTarget });
  el.value = ""; save();
  const lbl = state.noteTarget === "worker" ? "للعامل | ورکر" : state.noteTarget === "clean" ? "نظافة | صفائی" : "للمشرف | سپروائزر";
  notify(`📝 أُضيفت ملاحظة ${lbl} (${code}) | نوٹ محفوظ ہو گیا`, "ok", true);
  render();
};
window.delNote = (code, id) => {
  pushUndo(`حذف ملاحظة / نوٹ ختم ${code}`);
  state.rooms[code].notes = state.rooms[code].notes.filter(n => n.id !== id);
  save(); render();
};
window.openSaveNewRoundModal = openSaveNewRoundModal;
window.openResetAllModal = openResetAllModal;
window.closeModal = () => { activeModal = null; renderModal(); };
window.confirmModal = () => {
  if (!activeModal) return;
  const carryEl = document.getElementById("carry-reviews");
  const carryFlag = carryEl ? Boolean(carryEl.checked) : true;
  const fn = activeModal.cb;
  activeModal = null;
  renderModal();
  fn(carryFlag);
};
window.copyBackup = copyBackup;
window.exportJson = exportJson;
window.importPasted = () => {
  const el = document.getElementById("json-paste");
  if (!el || !el.value.trim()) { notify("الصق نص ملف JSON أولاً | پہلے JSON ٹیکسٹ پیسٹ کریں", "warn"); return; }
  try { askImport(safeParse(el.value.trim()), "النص الملصوق / پیسٹ کیا گیا ٹیکسٹ"); }
  catch (e) { notify("⛔ نص غير صالح | درست JSON نہیں ہے", "warn"); }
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