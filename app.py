import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="جولات السكن",
    page_icon="🚪",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
#MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stHeader"] {display: none !important;}
.block-container {padding: 0 !important; margin: 0 !important; max-width: 100% !important;}
[data-testid="stAppViewContainer"], .stApp {background: #071011 !important; overflow: hidden !important;}
@media (prefers-color-scheme: light) {
  [data-testid="stAppViewContainer"], .stApp {background: #f2f5f4 !important;}
}
iframe {
  position: fixed !important;
  inset: 0 !important;
  width: 100vw !important;
  height: 100vh !important;
  height: 100dvh !important;
  border: 0 !important;
  z-index: 99999 !important;
}
</style>
""",
    unsafe_allow_html=True,
)

HTML = r'''
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>جولات السكن</title>
<meta name="description" content="جولات السكن: كل الأدوار، سجل مصادرة وترجيع السخانات، طلبات متعددة لكل غرفة، النقطة الحمراء، ترشيح الغرف المتميزة للشكر، وخاصية رجوع واضحة.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="جولات السكن">
<meta name="theme-color" id="themeMeta" content="#0f5054">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 128 128'%3E%3Crect width='128' height='128' rx='30' fill='%230c4548'/%3E%3Crect x='34' y='22' width='60' height='84' rx='12' fill='none' stroke='%23ffffff' stroke-width='8'/%3E%3Ccircle cx='78' cy='66' r='5.5' fill='%23ff8259'/%3E%3Cpath d='M48 48h32M48 64h16' stroke='%23ffffff' stroke-width='6' stroke-linecap='round' opacity='.75'/%3E%3C/svg%3E">
<link rel="apple-touch-icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 180 180'%3E%3Crect width='180' height='180' rx='40' fill='%230c4548'/%3E%3Crect x='48' y='30' width='84' height='120' rx='16' fill='none' stroke='%23ffffff' stroke-width='10'/%3E%3Ccircle cx='110' cy='92' r='7.5' fill='%23ff8259'/%3E%3Cpath d='M68 66h44M68 88h22' stroke='%23ffffff' stroke-width='8' stroke-linecap='round' opacity='.8'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap">
<style>
:root{
  color-scheme:light dark;
  --spring:cubic-bezier(.22,1,.36,1);
  --ease:cubic-bezier(.4,0,.2,1);

  --bg:#f2f5f4;--surface:#ffffff;--surface2:#e7edeb;--glass:rgba(255,255,255,.84);
  --ink:#0d2325;--dim:#546e70;--line:rgba(13,35,37,.09);--line-strong:rgba(13,35,37,.17);
  --shadow:0 8px 26px rgba(10,36,38,.08),0 1px 2px rgba(10,36,38,.04);
  --shadow-lg:0 20px 52px rgba(8,28,30,.22);

  --door-a:#0f5054;--door-b:#072a2d;--door-glow:rgba(76,214,205,.24);
  --ok-bg:#d1fadf;--ok-ink:#05603a;--ok-bd:#6ce9a6;--ok-door-a:#0e6e48;--ok-door-b:#063925;--ok-glow:rgba(82,228,175,.30);
  --lock-bg:#e4e9ec;--lock-ink:#475467;--lock-bd:#98a2b3;--lock-door-a:#40515e;--lock-door-b:#232e36;--lock-glow:rgba(180,196,208,.18);
  --med-bg:#fef0c7;--med-ink:#7a4f01;--med-bd:#fec84b;--med-door-a:#9a6b06;--med-door-b:#503603;--med-glow:rgba(254,200,75,.34);
  --high-bg:#ffead5;--high-ink:#9c2a10;--high-bd:#fd853a;--high-door-a:#b54708;--high-door-b:#5c2004;--high-glow:rgba(253,133,58,.36);
  --crit-bg:#d92d20;--crit-ink:#ffffff;--crit-bd:#912018;--crit-door-a:#c02318;--crit-door-b:#570c07;--crit-glow:rgba(255,107,94,.44);

  /* ترجيع السخان (تركوازي) مستقل عن زر رجوع (أزرق) */
  --ret-bg:#d9f5f3;--ret-ink:#0b5652;--ret-bd:#5fc7c0;
  --undo:#1d4ed8;--onundo:#ffffff;--undo-soft:#e0ecff;--undo-ink:#1e3a8a;

  --accent:#0f5054;--onaccent:#fff;--hot:#d92d20;--onhot:#fff;
  --radius:16px;--radius-sm:12px;--radius-pill:999px;
  --nav-h:66px;
}
@media(prefers-color-scheme:dark){
  :root:not([data-theme=light]){
    --bg:#071011;--surface:#0f1d1f;--surface2:#172a2d;--glass:rgba(15,29,31,.86);
    --ink:#ebf5f3;--dim:#8ea8aa;--line:rgba(235,245,243,.09);--line-strong:rgba(235,245,243,.19);
    --shadow:0 12px 34px rgba(0,0,0,.42),0 1px 0 rgba(255,255,255,.04) inset;
    --shadow-lg:0 24px 64px rgba(0,0,0,.62);
    --ok-bg:#0d3b29;--ok-ink:#7ee7bc;--ok-bd:#1f7a55;
    --lock-bg:#1e2c33;--lock-ink:#b4c6d0;--lock-bd:#4b606b;
    --med-bg:#473307;--med-ink:#ffd570;--med-bd:#9c700c;
    --high-bg:#552309;--high-ink:#feb273;--high-bd:#b84c0c;
    --crit-bg:#d92d20;--crit-ink:#ffffff;--crit-bd:#ff8a80;
    --ret-bg:#113d3b;--ret-ink:#7ee6de;--ret-bd:#2a8580;
    --undo:#2563eb;--onundo:#ffffff;--undo-soft:rgba(59,130,246,.20);--undo-ink:#93c5fd;
    --accent:#1a7a7e;--hot:#ff5a4e;--onhot:#fff;
  }
}
:root[data-theme=dark]{
  color-scheme:dark;
  --bg:#071011;--surface:#0f1d1f;--surface2:#172a2d;--glass:rgba(15,29,31,.86);
  --ink:#ebf5f3;--dim:#8ea8aa;--line:rgba(235,245,243,.09);--line-strong:rgba(235,245,243,.19);
  --shadow:0 12px 34px rgba(0,0,0,.42),0 1px 0 rgba(255,255,255,.04) inset;
  --shadow-lg:0 24px 64px rgba(0,0,0,.62);
  --ok-bg:#0d3b29;--ok-ink:#7ee7bc;--ok-bd:#1f7a55;
  --lock-bg:#1e2c33;--lock-ink:#b4c6d0;--lock-bd:#4b606b;
  --med-bg:#473307;--med-ink:#ffd570;--med-bd:#9c700c;
  --high-bg:#552309;--high-ink:#feb273;--high-bd:#b84c0c;
  --crit-bg:#d92d20;--crit-ink:#ffffff;--crit-bd:#ff8a80;
  --ret-bg:#113d3b;--ret-ink:#7ee6de;--ret-bd:#2a8580;
  --undo:#2563eb;--onundo:#ffffff;--undo-soft:rgba(59,130,246,.20);--undo-ink:#93c5fd;
  --accent:#1a7a7e;--hot:#ff5a4e;--onhot:#fff;
}
:root[data-theme=light]{color-scheme:light}

*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
html,body{height:100%;margin:0;padding:0;background:var(--bg);color:var(--ink)}
body{
  height:100dvh;display:flex;flex-direction:column;overflow:hidden;
  font:15.5px/1.48 "IBM Plex Sans Arabic",-apple-system,BlinkMacSystemFont,"SF Pro Arabic","Segoe UI",Tahoma,sans-serif;
  text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased;
}
button,input,textarea{font:inherit;color:inherit}
svg.ic{width:19px;height:19px;flex:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;fill:none}
svg.ic-sm{width:16px;height:16px}
svg.ic-lg{width:23px;height:23px}

button,.btn{
  min-height:44px;border:0;border-radius:var(--radius-sm);
  background:var(--surface2);color:var(--ink);
  padding:7px 12px;cursor:pointer;font-weight:600;
  touch-action:manipulation;text-decoration:none;
  display:inline-flex;align-items:center;justify-content:center;gap:6px;text-align:center;
  transition:transform .15s var(--spring),background .2s var(--ease),opacity .18s var(--ease),box-shadow .2s var(--ease);
}
button:active,.btn:active{transform:scale(.955)}
button:disabled{opacity:.38;pointer-events:none}
:focus-visible{outline:2.5px solid var(--undo);outline-offset:2px}
.main{background:var(--accent);color:var(--onaccent);box-shadow:0 6px 16px rgba(15,80,84,.22)}
.hot{background:var(--hot);color:var(--onhot);box-shadow:0 6px 16px rgba(217,45,32,.24)}
.ghost{background:transparent;border:1px solid var(--line-strong)}

input[type=text],input[type=search],textarea{
  width:100%;min-height:44px;border:1px solid var(--line-strong);
  border-radius:var(--radius-sm);background:var(--surface);
  padding:8px 12px;font-size:16px;outline:none;
  transition:border-color .18s var(--ease),box-shadow .18s var(--ease);
}
input:focus,textarea:focus{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 18%,transparent)}
textarea{min-height:78px;resize:vertical;line-height:1.55}

.topbar{
  position:relative;z-index:20;
  display:flex;align-items:center;gap:8px;
  padding:calc(env(safe-area-inset-top,0px) + 7px) 14px 7px;
  background:var(--glass);
  backdrop-filter:blur(22px) saturate(170%);-webkit-backdrop-filter:blur(22px) saturate(170%);
  border-bottom:1px solid var(--line);
}
.brand{display:flex;align-items:center;gap:9px;flex:1;min-width:0}
.ring-wrap{position:relative;width:36px;height:36px;flex:none;display:grid;place-items:center}
.ring-wrap svg{width:36px;height:36px;transform:rotate(-90deg)}
.ring-bg{fill:none;stroke:var(--line-strong);stroke-width:3.4}
.ring-fg{fill:none;stroke:var(--accent);stroke-width:3.4;stroke-linecap:round;transition:stroke-dashoffset .45s var(--spring),stroke .3s var(--ease)}
.ring-txt{position:absolute;font-size:10px;font-weight:700;font-variant-numeric:tabular-nums;color:var(--ink)}
.brand-txt{display:flex;flex-direction:column;min-width:0;line-height:1.18}
.brand-txt h1{margin:0;font-size:15.5px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brand-txt span{font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.icon-btn{min-width:38px;min-height:38px;padding:0;border-radius:50%;background:var(--surface2)}
.top-undo{min-height:38px;padding:0 13px;border-radius:var(--radius-pill);font-size:13.5px;font-weight:700;border:1px solid var(--line-strong)}
.top-undo:not(:disabled){background:var(--undo);color:var(--onundo);border-color:transparent;box-shadow:0 4px 14px rgba(29,78,216,.34)}

main{flex:1;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}
.wrap{max-width:680px;margin:0 auto;padding:12px 14px calc(var(--nav-h) + env(safe-area-inset-bottom,0px) + 26px)}
h2{font-size:15.5px;font-weight:700;margin:0 0 8px;display:flex;align-items:center;justify-content:space-between;gap:8px}
p{margin:5px 0}.dim{color:var(--dim);font-size:13px}
.row{display:flex;gap:7px;flex-wrap:wrap;align-items:center}.row>.g{flex:1}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:13px;box-shadow:var(--shadow)}
.card+.card{margin-top:10px}

.banner{
  display:flex;gap:8px;align-items:center;justify-content:space-between;
  background:var(--med-bg);color:var(--med-ink);
  border-radius:var(--radius-sm);padding:7px 11px;font-size:13px;font-weight:600;
  border:1px solid color-mix(in srgb,var(--med-bd) 55%,transparent);
}
.banner.heat{background:var(--high-bg);color:var(--high-ink);border-color:color-mix(in srgb,var(--high-bd) 55%,transparent)}
.banner.crit{background:var(--crit-bg);color:var(--crit-ink);border-color:transparent}
.banner button{min-height:32px;padding:2px 11px;font-size:12.5px;background:var(--surface);color:var(--ink);flex:none;border-radius:var(--radius-pill)}

/* ===== Round Screen ===== */
#round{
  height:100%;max-width:680px;margin:0 auto;
  padding:8px 13px calc(var(--nav-h) + env(safe-area-inset-bottom,0px) + 10px);
  display:flex;flex-direction:column;gap:7px;
}
.alerts-row{display:flex;flex-direction:column;gap:5px;flex:none}
.scroll{overflow-x:auto;display:flex;gap:6px;scrollbar-width:none;padding:3px 2px;scroll-behavior:smooth}
.scroll::-webkit-scrollbar{display:none}
.scroll>*{flex:none}

.door-card{
  position:relative;flex:1;min-height:190px;
  border-radius:26px;padding:11px 12px 12px;
  display:flex;flex-direction:column;justify-content:space-between;
  color:#fff;overflow:hidden;touch-action:pan-y;user-select:none;-webkit-user-select:none;
  background:radial-gradient(120% 90% at 50% 0%,var(--d-glow,var(--door-glow)),transparent 60%),linear-gradient(160deg,var(--d-a,var(--door-a)),var(--d-b,var(--door-b)));
  box-shadow:0 18px 38px rgba(7,30,32,.24),inset 0 1px 0 rgba(255,255,255,.16);
  transition:background .35s var(--spring),box-shadow .3s var(--ease);
}
.door-card[data-mood=ok]{--d-a:var(--ok-door-a);--d-b:var(--ok-door-b);--d-glow:var(--ok-glow)}
.door-card[data-mood=lock]{--d-a:var(--lock-door-a);--d-b:var(--lock-door-b);--d-glow:var(--lock-glow)}
.door-card[data-mood=med]{--d-a:var(--med-door-a);--d-b:var(--med-door-b);--d-glow:var(--med-glow)}
.door-card[data-mood=high]{--d-a:var(--high-door-a);--d-b:var(--high-door-b);--d-glow:var(--high-glow)}
.door-card[data-mood=crit]{--d-a:var(--crit-door-a);--d-b:var(--crit-door-b);--d-glow:var(--crit-glow);box-shadow:0 18px 42px rgba(192,35,24,.38),inset 0 1px 0 rgba(255,255,255,.22)}
.door-card::after{
  content:"";position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(180deg,rgba(255,255,255,.07),transparent 36%,rgba(0,0,0,.18));
}
.door-top{position:relative;z-index:2;display:flex;flex-direction:column;gap:6px}
.fl-chip{
  min-height:33px;padding:3px 11px;border-radius:var(--radius-pill);
  background:rgba(255,255,255,.14);color:rgba(255,255,255,.94);
  font-size:12.5px;font-weight:500;border:1px solid rgba(255,255,255,.10);
  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
}
.fl-chip b{font-weight:700;font-variant-numeric:tabular-nums;opacity:.85;font-size:11.5px}
.fl-chip .crit-dot{width:8px;height:8px;border-radius:50%;background:#ff4b3e;box-shadow:0 0 0 2px rgba(255,255,255,.85);display:inline-block}
.fl-chip[aria-pressed=true]{background:#fff;color:#0b3a3d;font-weight:700;box-shadow:0 4px 12px rgba(0,0,0,.18)}
.fl-chip[aria-pressed=true] b{color:#0f5054;opacity:1}

.door-meta{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12.5px;color:rgba(255,255,255,.84);padding-inline:4px}
.door-meta .pill-btn{min-height:28px;padding:2px 9px;border-radius:var(--radius-pill);background:rgba(255,255,255,.18);color:#fff;font-size:12px;font-weight:600;border:1px solid rgba(255,255,255,.20)}
.prio-pill{display:inline-flex;align-items:center;gap:5px;border-radius:var(--radius-pill);padding:2px 10px;font-size:12px;font-weight:700;background:#fff;color:#912018;box-shadow:0 4px 12px rgba(0,0,0,.22)}
.rdot{width:8px;height:8px;border-radius:50%;background:#d92d20;display:inline-block;flex:none}
.rdot.pulse{animation:rdPulse 1.5s ease-in-out infinite}
@keyframes rdPulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.3);opacity:.7}}

.plate{position:relative;z-index:2;display:grid;grid-template-columns:56px minmax(0,1fr) 56px;align-items:center;gap:4px;margin:auto 0}
.plate>.nav-arr{
  background:rgba(255,255,255,.15);color:#fff;height:74px;border-radius:18px;padding:4px 2px;
  border:1px solid rgba(255,255,255,.16);flex-direction:column;gap:2px;font-size:10.5px;font-weight:600;
}
.plate>.num-wrap{position:relative;background:none;height:auto;color:#fff;flex-direction:column;gap:2px;padding:3px 0;will-change:transform}
.plate .num-txt{font-size:clamp(68px,22vw,118px);line-height:.94;font-weight:700;font-variant-numeric:tabular-nums;letter-spacing:-.025em;text-shadow:0 8px 26px rgba(0,0,0,.28)}
.plate .num-sub{font-size:12px;color:rgba(255,255,255,.82);font-weight:500;display:inline-flex;align-items:center;gap:5px}
.swipe-hint{position:absolute;top:50%;transform:translateY(-50%);padding:5px 11px;border-radius:var(--radius-pill);background:rgba(0,0,0,.42);color:#fff;font-size:13.5px;font-weight:700;font-variant-numeric:tabular-nums;pointer-events:none;opacity:0;transition:opacity .12s linear;z-index:4}
.swipe-hint.r{right:14px}.swipe-hint.l{left:14px}

.anim-next{animation:slideNext .24s var(--spring)}
.anim-prev{animation:slidePrev .24s var(--spring)}
@keyframes slideNext{from{opacity:.25;transform:translateX(-26px) scale(.97)}to{opacity:1;transform:none}}
@keyframes slidePrev{from{opacity:.25;transform:translateX(26px) scale(.97)}to{opacity:1;transform:none}}
@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-7px)}55%{transform:translateX(7px)}80%{transform:translateX(-3px)}}
.shake{animation:shake .32s var(--ease)}

.door-bot{position:relative;z-index:2;display:flex;flex-direction:column;gap:6px;align-items:center}
.tags{display:flex;gap:5px;flex-wrap:wrap;justify-content:center;min-height:24px}
.tag-pill{display:inline-flex;align-items:center;gap:5px;border-radius:var(--radius-pill);padding:2px 10px;font-size:12.5px;font-weight:600;background:rgba(255,255,255,.18);color:#fff;border:1px solid rgba(255,255,255,.18)}
.tag-pill.tonight{background:#fff;color:#b42318;border-color:transparent;font-weight:700}
.tag-pill.try-warn{background:rgba(254,200,75,.3);border-color:rgba(254,200,75,.72);color:#fff}
.tag-pill.ret-tag{background:rgba(95,199,192,.32);border-color:rgba(155,240,234,.75);color:#fff}

.pest-bar{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%}
.pest-bar button{
  min-height:33px;padding:3px 12px;border-radius:var(--radius-pill);font-size:12.5px;font-weight:700;
  background:rgba(255,255,255,.22);color:#fff;border:1px solid rgba(255,255,255,.36);
  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
}
.pest-bar button.is-red{background:#fff;color:#b42318;border-color:#fff;box-shadow:0 4px 12px rgba(0,0,0,.22)}

.rev-inline{width:100%;display:flex;align-items:center;justify-content:space-between;gap:8px;background:rgba(255,255,255,.95);color:#0d2325;border-radius:14px;padding:5px 10px;font-size:12.5px;font-weight:600;box-shadow:0 6px 16px rgba(0,0,0,.18)}
.rev-inline button{min-height:32px;padding:2px 10px;font-size:12px;border-radius:var(--radius-pill)}

/* ===== Cells: color = priority ===== */
.cells{flex:none}
.cells button{
  position:relative;padding:0;min-width:48px;min-height:44px;
  font-size:15.5px;font-weight:700;line-height:1;font-variant-numeric:tabular-nums;
  border-radius:12px;border:1.5px solid var(--line-strong);
  background:var(--surface);color:var(--ink);
}
.cells .cur{outline:3px solid var(--ink);outline-offset:1px;transform:scale(1.06);z-index:2}
.cells .cnt{
  position:absolute;top:-5px;left:-5px;font-style:normal;
  min-width:17px;height:17px;padding:0 4px;border-radius:99px;
  background:#111827;color:#fff;font-size:9.5px;font-weight:700;
  display:grid;place-items:center;border:1.5px solid var(--bg);
}
.cells .p-crit .cnt{background:#fff;color:#b42318;border-color:#b42318}
.cells .rd-pin{
  position:absolute;top:-4px;right:-4px;width:11px;height:11px;border-radius:50%;
  background:#ff2d20;border:2px solid var(--bg);box-shadow:0 0 0 1px #912018;
}
.map{display:grid;grid-template-columns:repeat(auto-fill,minmax(50px,1fr));gap:7px;padding:4px 2px;max-height:116px;overflow-y:auto}
.map.full{max-height:none}

.p-ok{background:var(--ok-bg)!important;color:var(--ok-ink)!important;border-color:var(--ok-bd)!important}
.p-lock{background:var(--lock-bg)!important;color:var(--lock-ink)!important;border-style:dashed!important;border-color:var(--lock-bd)!important}
.p-med{background:var(--med-bg)!important;color:var(--med-ink)!important;border-color:var(--med-bd)!important}
.p-high{background:var(--high-bg)!important;color:var(--high-ink)!important;border-color:var(--high-bd)!important}
.p-crit{background:var(--crit-bg)!important;color:var(--crit-ink)!important;border-color:var(--crit-bd)!important;box-shadow:0 3px 10px rgba(217,45,32,.28)!important}
.p-ret{background:var(--ret-bg)!important;color:var(--ret-ink)!important;border-color:var(--ret-bd)!important}

.legend{display:flex;gap:9px;flex-wrap:wrap;align-items:center;font-size:11.5px;color:var(--dim);padding:4px 2px 6px}
.legend span{display:inline-flex;align-items:center;gap:4px}
.legend i{width:10px;height:10px;border-radius:3px;display:inline-block;border:1px solid transparent}
.legend .l-crit{background:var(--crit-bg);border-radius:50%}
.legend .l-high{background:var(--high-bg);border-color:var(--high-bd)}
.legend .l-med{background:var(--med-bg);border-color:var(--med-bd)}
.legend .l-ok{background:var(--ok-bg);border-color:var(--ok-bd)}
.legend .l-lock{background:var(--lock-bg);border:1px dashed var(--lock-bd)}

.acts{flex:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.acts button{position:relative;min-height:50px;padding:5px 4px;border-radius:15px;border:2px solid transparent;flex-direction:column;gap:2px;font-size:12.5px}
.acts button[aria-pressed=true]{border-color:var(--ink);box-shadow:0 4px 10px rgba(0,0,0,.09)}
.acts .big{grid-column:span 2;min-height:60px;flex-direction:row;gap:8px;font-size:18.5px;font-weight:700;border-radius:18px;box-shadow:0 5px 14px rgba(10,36,38,.07)}
.acts .big.p-ok[aria-pressed=true]{background:#0e7a55!important;color:#fff!important;border-color:transparent}
.acts .big.p-lock[aria-pressed=true]{background:#3c4d5a!important;color:#fff!important;border-color:transparent}
.acts .sm{min-height:39px;flex-direction:row;gap:5px;font-size:12.5px;background:var(--surface);border:1px solid var(--line)}
.acts .sm[aria-pressed=true]{background:var(--accent);color:#fff;border-color:transparent}
.acts .req-cnt{
  position:absolute;top:-5px;left:-4px;min-width:19px;height:19px;padding:0 5px;border-radius:99px;
  background:var(--accent);color:#fff;font-size:11px;font-weight:700;display:grid;place-items:center;
  border:2px solid var(--bg);font-variant-numeric:tabular-nums;
}

/* ===== شريط «رجوع» البارز (أزرق) ===== */
.undo-bar{
  flex:none;display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:6px;align-items:stretch;
}
.undo-bar button{
  min-height:46px;border-radius:15px;font-size:13.5px;padding:5px 12px;
  background:var(--surface);border:1px solid var(--line-strong);
  box-shadow:0 2px 8px rgba(10,36,38,.05);
}
.undo-bar .ub-main{justify-content:flex-start;gap:8px;overflow:hidden}
.undo-bar .ub-main:not(:disabled){
  background:var(--undo);color:var(--onundo);border-color:transparent;
  box-shadow:0 6px 18px rgba(29,78,216,.30);
}
.undo-bar .ub-txt{flex:1;text-align:start;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:700;font-size:14.5px}
.undo-bar .ub-txt small{opacity:.88;font-weight:500;margin-inline-start:6px;font-size:12px}
.undo-bar .ub-hist{gap:5px;padding-inline:11px;font-variant-numeric:tabular-nums;font-size:13px}
.undo-bar .ub-hist:not(:disabled){background:var(--undo-soft);color:var(--undo-ink);border-color:color-mix(in srgb,var(--undo) 30%,transparent)}
.undo-bar .ub-redo{min-width:72px;padding-inline:10px;font-size:13px}
.undo-bar .ub-redo:not(:disabled){background:var(--undo-soft);color:var(--undo-ink);border-color:color-mix(in srgb,var(--undo) 30%,transparent)}

.uh-list{display:flex;flex-direction:column;gap:6px;max-height:52vh;overflow:auto;margin-bottom:8px}
.uh-row{width:100%;justify-content:space-between;min-height:46px;padding:8px 12px;border-radius:13px;background:var(--surface2);font-size:14px}
.uh-row span{text-align:start;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.uh-row small{color:var(--dim);font-size:12px;font-weight:500;flex:none;font-variant-numeric:tabular-nums}
.uh-row.is-top{background:var(--undo-soft);color:var(--undo-ink);border:1px solid color-mix(in srgb,var(--undo) 35%,transparent)}

/* ===== Multi-Request Sheet & Cards ===== */
.req-list{display:flex;flex-direction:column;gap:7px;margin-bottom:12px}
.req-card{
  background:var(--surface2);border:1px solid var(--line-strong);
  border-inline-start:4px solid var(--accent);border-radius:14px;padding:9px 10px;
  display:flex;flex-direction:column;gap:6px;
}
.req-card.rp-crit{border-inline-start-color:var(--crit-bg)}
.req-card.rp-high{border-inline-start-color:var(--high-bd)}
.req-card.rp-med{border-inline-start-color:var(--med-bd)}
.req-card.st-done{opacity:.65;border-inline-start-color:var(--ok-bd)}
.req-card.st-done .rq-title{text-decoration:line-through}
.rq-top{display:flex;align-items:center;justify-content:space-between;gap:6px}
.rq-title{font-size:14px;font-weight:700;display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.rq-meta{font-size:11.5px;color:var(--dim)}
.rq-acts{display:flex;gap:5px;flex-wrap:wrap}
.rq-acts button{min-height:33px;padding:2px 10px;font-size:12px;border-radius:9px}

.cat-strip{display:flex;gap:6px;overflow-x:auto;padding:2px 0 6px;scrollbar-width:none}.cat-strip::-webkit-scrollbar{display:none}
.cat-strip button{flex:none;min-height:40px;padding:4px 12px;border-radius:var(--radius-pill);font-size:13px;background:var(--surface2);border:1.5px solid transparent}
.cat-strip [aria-pressed=true]{background:var(--accent);color:#fff;border-color:transparent}
.preset-row{display:flex;flex-wrap:wrap;gap:5px;margin:4px 0 8px}
.preset-row button{min-height:33px;padding:2px 10px;font-size:12.5px;border-radius:var(--radius-pill);background:var(--surface2);border:1px solid var(--line-strong)}
.preset-row button[aria-pressed=true]{background:var(--high-bg);color:var(--high-ink);border-color:var(--high-bd)}
.mini-seg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px;background:var(--surface2);border-radius:11px;padding:3px}
.mini-seg button{background:none;min-height:34px;padding:2px 4px;border-radius:8px;font-size:12.5px;color:var(--dim)}
.mini-seg [aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:700;box-shadow:0 2px 5px rgba(0,0,0,.08)}

/* ===== Dock ===== */
.dock-wrap{position:fixed;inset-inline:0;bottom:0;z-index:30;padding:0 14px calc(env(safe-area-inset-bottom,0px) + 10px);pointer-events:none;display:flex;justify-content:center}
nav.dock{
  pointer-events:auto;width:100%;max-width:440px;
  display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;padding:5px;
  background:var(--glass);backdrop-filter:blur(26px) saturate(190%);-webkit-backdrop-filter:blur(26px) saturate(190%);
  border:1px solid var(--line-strong);border-radius:26px;box-shadow:var(--shadow-lg);
}
nav.dock button{position:relative;background:none;border-radius:20px;min-height:49px;padding:4px 2px;flex-direction:column;gap:1px;font-size:11.5px;font-weight:600;color:var(--dim)}
nav.dock [aria-current=page]{color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,transparent);font-weight:700}
:root[data-theme=dark] nav.dock [aria-current=page]{color:#7de6dc;background:rgba(125,230,220,.14)}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) nav.dock [aria-current=page]{color:#7de6dc;background:rgba(125,230,220,.14)}}
nav.dock .badge{position:absolute;top:4px;left:50%;transform:translateX(-18px);min-width:17px;height:17px;padding:0 5px;border-radius:99px;background:var(--hot);color:#fff;font-size:10px;font-weight:700;display:grid;place-items:center;font-variant-numeric:tabular-nums}

/* ===== Reports ===== */
.seg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px;background:var(--surface2);border-radius:14px;padding:4px}
.seg button{background:none;min-height:38px;padding:4px 8px;border-radius:10px;font-size:14px;color:var(--dim)}
.seg [aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:700;box-shadow:0 2px 8px rgba(0,0,0,.08)}

.kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin-bottom:10px}
.kpi-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:9px 5px;text-align:center;box-shadow:var(--shadow)}
.kpi-card.k-crit{border-color:color-mix(in srgb,var(--crit-bg) 45%,transparent)}
.kpi-card.k-crit b{color:var(--crit-bg)}
.kpi-card.k-ok{border-color:color-mix(in srgb,var(--ok-bd) 65%,transparent)}
.kpi-card.k-ok b{color:var(--ok-ink)}
.kpi-card b{display:block;font-size:22px;line-height:1.15;font-weight:700;font-variant-numeric:tabular-nums}
.kpi-card span{display:block;font-size:11px;color:var(--dim);margin-top:2px}

.rep-bar{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:10px 0 8px}
.share-strip{display:grid;grid-template-columns:1.25fr 1fr .85fr;gap:7px;margin-bottom:12px}
.share-strip .btn,.share-strip button{min-height:44px;font-size:14px;border-radius:13px}

.tier-head{display:flex;align-items:center;justify-content:space-between;font-size:13px;font-weight:700;margin:12px 2px 6px;color:var(--dim)}
.tier-head b{display:inline-flex;align-items:center;gap:6px;color:var(--ink)}
.tier-head i{width:9px;height:9px;border-radius:50%;display:inline-block}
.t-crit i{background:var(--crit-bg)}.t-high i{background:var(--high-bd)}.t-med i{background:var(--med-bd)}.t-ok i{background:var(--ok-bd)}

.task-row{
  display:flex;align-items:center;gap:9px;
  background:var(--surface);border:1px solid var(--line);
  border-inline-start:4px solid var(--line-strong);
  border-radius:14px;padding:9px 11px;margin-bottom:7px;box-shadow:var(--shadow);
}
.task-row.r-crit{border-inline-start-color:var(--crit-bg)}
.task-row.r-high{border-inline-start-color:var(--high-bd)}
.task-row.r-med{border-inline-start-color:var(--med-bd)}
.task-row .rm-btn{
  min-width:52px;min-height:38px;padding:0 8px;border-radius:10px;
  font-size:17px;font-weight:700;font-variant-numeric:tabular-nums;
  background:var(--surface2);flex:none;
}
.task-row.r-crit .rm-btn{background:var(--crit-bg);color:#fff}
.task-row.r-high .rm-btn{background:var(--high-bg);color:var(--high-ink)}
.task-row.r-med .rm-btn{background:var(--med-bg);color:var(--med-ink)}
.task-info{flex:1;min-width:0;line-height:1.35}
.task-info .ttl{font-size:14px;font-weight:600;display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.task-info .sub{font-size:12px;color:var(--dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mini-tag{font-size:11px;font-weight:700;padding:1px 7px;border-radius:99px;background:var(--crit-bg);color:#fff}
.mini-tag.warn{background:var(--high-bg);color:var(--high-ink)}
.mini-tag.prog{background:var(--med-bg);color:var(--med-ink)}
.task-acts{display:flex;gap:5px;flex:none;flex-wrap:wrap;justify-content:flex-end}
.task-acts button{min-height:34px;padding:2px 9px;font-size:12px;border-radius:10px}

.conf-box{
  background:color-mix(in srgb,var(--high-bg) 32%,var(--surface));
  border:1px solid color-mix(in srgb,var(--high-bd) 55%,transparent);
  border-radius:var(--radius);padding:12px;margin-top:12px;box-shadow:var(--shadow);
}
.conf-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 6px}
.conf-chip{
  display:inline-flex;align-items:center;gap:5px;
  min-height:34px;padding:4px 10px;border-radius:var(--radius-pill);
  background:var(--surface);border:1px solid var(--high-bd);color:var(--high-ink);
  font-size:13px;font-weight:700;font-variant-numeric:tabular-nums;
}
.conf-chip small{font-size:11px;font-weight:600;opacity:.82}
.conf-chip.is-ret{background:var(--ret-bg);border-color:var(--ret-bd);color:var(--ret-ink)}
.conf-list{display:flex;flex-direction:column;gap:8px;max-height:52vh;overflow:auto;margin-bottom:10px}
.conf-item{
  background:var(--surface2);border:1px solid var(--line-strong);
  border-radius:14px;padding:10px;display:flex;flex-direction:column;gap:7px;
}
.conf-item.is-ret{border-color:var(--ret-bd);background:color-mix(in srgb,var(--ret-bg) 38%,var(--surface2))}
.conf-item input[type=text]{min-height:38px;font-size:14px;padding:6px 10px}

.praise-box{
  background:color-mix(in srgb,var(--ok-bg) 42%,var(--surface));
  border:1px solid color-mix(in srgb,var(--ok-bd) 65%,transparent);
  border-radius:var(--radius);padding:12px;margin-top:12px;box-shadow:var(--shadow);
}
.praise-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 10px}
.praise-chip{
  display:inline-flex;align-items:center;gap:5px;
  min-height:34px;padding:4px 10px;border-radius:var(--radius-pill);
  background:var(--surface);border:1px solid var(--ok-bd);color:var(--ok-ink);
  font-size:13.5px;font-weight:700;font-variant-numeric:tabular-nums;
}
.praise-chip small{font-size:11px;font-weight:600;opacity:.8}

.meta-strip{
  display:flex;flex-wrap:wrap;gap:6px 12px;font-size:12.5px;color:var(--dim);
  background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:9px 12px;margin-top:8px;
}
pre.rep-box{
  white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:14.5px;line-height:1.8;
  background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:14px;margin:0 0 12px;max-height:52vh;overflow:auto;
}

.step-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 0}
.step-row+.step-row{border-top:1px solid var(--line)}
.stepper{display:inline-flex;align-items:center;gap:6px}
.stepper button{min-width:36px;min-height:34px;padding:0;border-radius:10px;font-size:17px;font-weight:700}
.stepper b{min-width:32px;text-align:center;font-size:15.5px;font-variant-numeric:tabular-nums}

.item{border-bottom:1px solid var(--line);padding:11px 0}.item:last-child{border-bottom:0;padding-bottom:2px}
.item b.rm{font-size:21px;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.late{color:var(--hot);font-weight:700}

.fr{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr) 48px;gap:6px;margin-bottom:6px}
label.chk{display:flex;gap:10px;align-items:center;min-height:42px;cursor:pointer;font-size:14px}
label.chk input{width:20px;height:20px;accent-color:var(--hot);flex:none}
.chart-svg{display:block;width:100%;height:158px;overflow:visible}
.chart-svg text{fill:var(--dim);font-size:11.5px;font-family:inherit}
table{width:100%;border-collapse:collapse;font-size:13px}
td,th{text-align:start;padding:7px 4px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
th{color:var(--dim);font-weight:600;font-size:12px}
summary{min-height:40px;display:flex;align-items:center;justify-content:space-between;cursor:pointer;font-weight:600;font-size:14px}

dialog{
  border:0;padding:8px 16px calc(20px + env(safe-area-inset-bottom,0px));
  background:var(--surface);color:var(--ink);
  width:100%;max-width:560px;margin:auto auto 0;
  border-radius:26px 26px 0 0;max-height:89dvh;overflow:auto;box-shadow:var(--shadow-lg);
}
dialog[open]{animation:sheetUp .28s var(--spring)}
dialog::backdrop{background:rgba(4,16,18,.52);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);animation:fadeIn .2s var(--ease)}
@keyframes sheetUp{from{transform:translateY(38px);opacity:.4}to{transform:none;opacity:1}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
.grab{width:38px;height:4.5px;border-radius:99px;background:var(--line-strong);margin:2px auto 12px}
dialog h2{margin:0 0 10px;font-size:18.5px}
.clean-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-block:10px}
.clean-opts button{min-height:74px;font-size:18px;font-weight:700;border-radius:18px;border:2.5px solid transparent;flex-direction:column;gap:2px}
.clean-opts button small{font-size:11.5px;font-weight:600;opacity:.85}
.clean-opts .opt-mess[aria-pressed=true]{background:var(--med-bg);color:var(--med-ink);border-color:var(--med-bd)}
.clean-opts .opt-dirty[aria-pressed=true]{background:var(--high-bg);color:var(--high-ink);border-color:var(--high-bd)}
.clean-opts .opt-dirty.is-crit[aria-pressed=true]{background:var(--crit-bg);color:#fff;border-color:var(--crit-bd)}
.stack{display:flex;flex-direction:column;gap:8px;margin-top:10px}.stack>*{width:100%}
.fchips{display:flex;gap:6px;overflow-x:auto;padding:4px 0 6px;scrollbar-width:none}.fchips::-webkit-scrollbar{display:none}
.fchips button{flex:none;min-height:35px;padding:3px 12px;border-radius:var(--radius-pill);font-size:13px;background:var(--surface2)}
.fchips [aria-pressed=true]{background:var(--accent);color:#fff}
.fl-progress{height:4px;border-radius:99px;background:var(--surface2);overflow:hidden;margin:4px 0 8px}
.fl-progress>i{display:block;height:100%;background:var(--accent);border-radius:99px;transition:width .3s var(--spring)}

#toast{
  position:fixed;inset-inline:12px;bottom:calc(var(--nav-h) + env(safe-area-inset-bottom,0px) + 12px);
  max-width:460px;margin:0 auto;z-index:80;
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  background:#0e2022;color:#f3faf8;border:1px solid rgba(255,255,255,.14);
  border-radius:var(--radius-pill);padding:8px 10px 8px 14px;font-size:13.5px;font-weight:500;
  box-shadow:0 14px 36px rgba(0,0,0,.40);
  transform:translateY(20px) scale(.94);opacity:0;pointer-events:none;
  transition:transform .24s var(--spring),opacity .18s var(--ease);
}
#toast.on{transform:none;opacity:1;pointer-events:auto}
#toast .t-msg{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#toast .t-acts{display:flex;gap:5px;flex:none}
#toast .t-undo{min-height:34px;padding:3px 14px;border-radius:var(--radius-pill);background:var(--undo);color:#fff;font-size:13px;font-weight:700;flex:none}
#toast .t-undo.alt{background:rgba(255,255,255,.16);color:#fff;font-weight:600}

.theme-pill{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;background:var(--surface2);border-radius:12px;padding:4px}
.theme-pill button{min-height:38px;background:none;border-radius:9px;font-size:13.5px;color:var(--dim)}
.theme-pill [aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:700;box-shadow:0 2px 6px rgba(0,0,0,.08)}

@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}button:active{transform:none}}
@media(max-height:700px){
  .door-card{min-height:148px;padding:8px 10px 9px}
  .plate .num-txt{font-size:58px}.plate>.nav-arr{height:58px;font-size:10px}
  .acts button{min-height:42px}.acts .big{min-height:48px;font-size:16.5px}
  .acts .sm{min-height:34px;font-size:12px}
  .undo-bar button{min-height:40px;font-size:12.5px}
  .map{max-height:80px}
}
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">
    <div class="ring-wrap" aria-hidden="true">
      <svg viewBox="0 0 36 36">
        <circle class="ring-bg" cx="18" cy="18" r="14.5"/>
        <circle class="ring-fg" id="ringFg" cx="18" cy="18" r="14.5" stroke-dasharray="91.1" stroke-dashoffset="91.1"/>
      </svg>
      <span class="ring-txt" id="ringPct">0%</span>
    </div>
    <div class="brand-txt">
      <h1>جولات السكن</h1>
      <span id="cov">0/0</span>
    </div>
  </div>
  <button class="icon-btn" data-a="jump" aria-label="بحث وخريطة الغرف" title="بحث"></button>
  <button class="icon-btn" data-a="theme" id="themeBtn" aria-label="المظهر" title="المظهر"></button>
  <button class="top-undo" id="undo" data-a="undo" aria-label="رجوع عن آخر خطوة"></button>
</header>

<main id="view"></main>

<div class="dock-wrap">
  <nav class="dock" id="nav" aria-label="الأقسام"></nav>
</div>

<dialog id="dlg"></dialog>

<div id="toast" role="status" aria-live="polite">
  <span class="t-msg" id="toastMsg"></span>
  <span class="t-acts">
    <button class="t-undo" id="toastUndo" data-a="undo" hidden>رجوع</button>
    <button class="t-undo alt" id="toastRedo" data-a="redo" hidden>إعادة</button>
  </span>
</div>

<script>
'use strict';

const IC={
  ok:'<path d="M5 12.5l4.2 4.2L19 7"/>',
  lock:'<rect x="5" y="11" width="14" height="9" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  clean:'<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/>',
  heat:'<path d="M12 21c3.8 0 6.5-2.6 6.5-6.2 0-3-2-5.1-3.3-6.6-.4-.4-1.1-.1-1 .5.2 1.2-.2 2.4-1.1 3 .2-2.6-1-5.6-3.1-7.7-.5-.5-1.3-.1-1.2.6.2 2.1-.6 3.8-1.7 5.2C6 11.2 5.5 13 5.5 14.8 5.5 18.4 8.2 21 12 21z"/>',
  pest:'<path d="M9 7a3 3 0 0 1 6 0M6 12h12M7 17l-2.5 2M17 17l2.5 2M6.5 9L4 7.5M17.5 9L20 7.5"/><rect x="8" y="8" width="8" height="11" rx="4"/>',
  maint:'<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-2.5z"/>',
  plus:'<path d="M12 5v14M5 12h14"/>',
  drop:'<path d="M12 3s6.5 6.8 6.5 11.5a6.5 6.5 0 1 1-13 0C5.5 9.8 12 3 12 3z"/>',
  snow:'<path d="M12 3v18M4.5 7.5l15 9M19.5 7.5l-15 9"/>',
  zap:'<path d="M13 2L4.5 13H11l-1 9 9.5-11H13z"/>',
  swap:'<path d="M7 7h11l-3-3M17 17H6l3 3"/>',
  pin:'<path d="M12 17v5M7 4h10l-1.5 6 2.5 3H6l2.5-3z"/>',
  map:'<rect x="4" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.8"/>',
  note:'<path d="M6 4h9l4 4v12a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z"/><path d="M9 12h6M9 16h4"/>',
  more:'<circle cx="5.5" cy="12" r="1.6" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.6" fill="currentColor" stroke="none"/><circle cx="18.5" cy="12" r="1.6" fill="currentColor" stroke="none"/>',
  search:'<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.2 4.2"/>',
  undo:'<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
  redo:'<path d="M15 14l5-5-5-5"/><path d="M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>',
  arrR:'<path d="M9 6l6 6-6 6"/>',
  arrL:'<path d="M15 6l-6 6 6 6"/>',
  sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>',
  moon:'<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a6.8 6.8 0 0 0 10.5 10.5z"/>',
  auto:'<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor" stroke="none" opacity=".75"/>',
  door:'<path d="M6 20V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v15"/><path d="M3 20h18"/><circle cx="14.5" cy="12" r="1" fill="currentColor" stroke="none"/>',
  clock:'<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v5l3.2 2"/>',
  chart:'<path d="M4 19h16M7 15v-4M12 15V7M17 15v-6"/>',
  gear:'<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.01a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51h.01a1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.01a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  copy:'<rect x="9" y="9" width="10" height="10" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
  share:'<path d="M12 15V4M7.5 8.5L12 4l4.5 4.5"/><path d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/>',
  dl:'<path d="M12 4v11M7.5 11.5L12 16l4.5-4.5"/><path d="M5 19h14"/>',
  ul:'<path d="M12 16V5M7.5 8.5L12 4l4.5 4.5"/><path d="M5 19h14"/>',
  trash:'<path d="M5 7h14M10 4h4M7 7l1 13h8l1-13"/>',
  next:'<path d="M19 12H5M10 7l-5 5 5 5"/>',
  star:'<path d="M12 3l2.7 5.5 6.1.9-4.4 4.3 1 6.1L12 16.9l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
  x:'<path d="M6 6l12 12M18 6L6 18"/>'
};
const ico=(n,c='')=>`<svg class="ic ${c}" viewBox="0 0 24 24" aria-hidden="true">${IC[n]||''}</svg>`;

/* ===== ثوابت (كل الأدوار السبعة) ===== */
const KEY='sakan.data.v1', PKEY='sakan.prefs.v1', UKEY='sakan.undo.v1';
const MAXH=120, MAXU=25, MAXU_PERSIST=12, MAX_CONF=400, PEST_DAYS=3, LIMIT=3, MAX_COUNT=99;
const TAGS=[['عدم ترتيب','بے ترتیبی'],['وسخة','گندگی']];
const HEAT={
  wait:['⏳','سخان معلّق'],
  taken:['✅','تم المصادرة'],
  basket:['📥','بالسبت'],
  returned:['↩️','تم الترجيع']
};
const REQ_TYPES={
  plumb:{ar:'سباكة',ur:'پلمبنگ',to:'tech',ic:'drop',presets:['تسريب ماء','مغسلة مسدودة','شطاف / مرحاض','صرف أرضي']},
  ac:{ar:'تكييف',ur:'اے سی',to:'tech',ic:'snow',presets:['لا يبرد','تسريب ماء','صوت عالي','ريموت']},
  wh:{ar:'سخان ماء',ur:'گیزر',to:'tech',ic:'heat',presets:['لا يسخن','تهريب ماء','قاطع فاصل']},
  elec:{ar:'كهرباء',ur:'بجلی',to:'tech',ic:'zap',presets:['إنارة طافية','فيش / مفتاح','قاطع كهرباء']},
  pest:{ar:'بق / مبيد',ur:'کھٹمل سپرے',to:'worker',ic:'pest',presets:['بق / كتمل','صراصير / حشرات','إعادة مبيد']},
  maint:{ar:'صيانة عامة',ur:'عمومی مرمت',to:'tech',ic:'maint',presets:['باب / قفل','سرير / دولاب','أرضية / حمام','نافذة']},
  trans:{ar:'تحويل',ur:'منتقلی',to:'sup',ic:'swap',presets:['داخلي','خارجي']}
};
const REQ_PRI={crit:['عاجل','فوری'],high:['عادي','عام'],med:['بسيط','ہلکا']};
const REQ_TO={worker:['العامل','کارکن'],tech:['الفني','ٹیکنیشن'],sup:['المشرف','سپروائزر']};
const REQ_ST={open:['مفتوح','کھلا'],prog:['قيد التنفيذ','جاری'],done:['تم','ہو گیا']};
const TRANS={in:'داخلي',out:'خارجي'};

const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const latin=s=>String(s).replace(/[٠-٩]/g,d=>d.charCodeAt(0)-1632).replace(/[۰-۹]/g,d=>d.charCodeAt(0)-1776);
const today=(t=Date.now())=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Riyadh',year:'numeric',month:'2-digit',day:'2-digit'}).format(t);
const addDays=(d,n)=>new Date(Date.parse(d+'T00:00:00Z')+n*864e5).toISOString().slice(0,10);
const dayDiff=(a,b)=>Math.round((Date.parse(a+'T00:00:00Z')-Date.parse(b+'T00:00:00Z'))/864e5);
const fmtDay=d=>new Intl.DateTimeFormat('ar-u-ca-gregory-nu-latn',{timeZone:'UTC',weekday:'long',day:'numeric',month:'numeric'}).format(Date.parse(d+'T00:00:00Z'));
const fmtTime=t=>new Intl.DateTimeFormat('ar-u-ca-gregory-nu-latn',{timeZone:'Asia/Riyadh',day:'numeric',month:'numeric',hour:'numeric',minute:'2-digit'}).format(t);
const fmtClock=t=>t?new Intl.DateTimeFormat('ar-u-ca-gregory-nu-latn',{timeZone:'Asia/Riyadh',hour:'numeric',minute:'2-digit'}).format(t):'';
const newRound=()=>({id:Date.now().toString(36),t:Date.now(),rooms:{}});
const uid=p=>`${p}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2,6)}`;

const FLOORS=[
  ['دور 100','101-119'],
  ['دور 200','201-219'],
  ['د1','301-319'],
  ['د2','401-419'],
  ['د3','501-519'],
  ['د4','601-619'],
  ['د5','701-719']
];
const blank=()=>({tv:8,site:'سكن جامعة 3',siteUr:'جامعہ 3 ہاسٹل',floors:FLOORS.map(f=>[...f]),cleanDays:5,round:newRound(),rev:{},rec:{},conf:[],hist:[],at:0});

function parseRooms(txt){
  const out=[],seen=new Set(),clean=latin(txt).replace(/\s*([-–—])\s*/g,'$1');
  for(const p of clean.split(/[,،؛;\s]+/)){
    const m=p.match(/^(\d{1,5})(?:[-–—](\d{1,5}))?$/);if(!m)continue;
    let a=+m[1],b=+(m[2]||a);if(b<a)[a,b]=[b,a];if(b-a>400)continue;
    for(let i=a;i<=b;i++){const k=String(i);if(!seen.has(k)){seen.add(k);out.push(k)}}
  }
  return out;
}
const str=(x,n=300)=>typeof x==='string'?x.slice(0,n):'';
const num=(x,d=0)=>Number.isFinite(x)?x:d;

function sanitize(x){
  if(!x||typeof x!=='object'||!x.round||typeof x.round.rooms!=='object')throw Error('بيانات غير صالحة');
  const isV2=x.tv>=2,isV8=x.tv>=8,d=blank();
  d.site=str(x.site,60)||d.site;d.siteUr=str(x.siteUr,60)||d.siteUr;
  if(Array.isArray(x.floors)){
    const f=x.floors.slice(0,40).filter(Array.isArray).map(f=>[str(f[0],30),str(f[1],200)]).filter(f=>parseRooms(f[1]).length);
    const wasRestrictedDefault=!isV8&&f.length===1&&parseRooms(f[0][1]).join(',')==='101,102,103,104,105,106,107';
    if(f.length&&!wasRestrictedDefault)d.floors=f;
  }
  d.cleanDays=x.cleanDays===6?6:5;d.at=num(x.at);
  d.round={id:str(x.round.id,20)||d.round.id,t:num(x.round.t,Date.now()),rooms:{}};
  for(const[k,r]of Object.entries(x.round.rooms||{})){
    if(!/^\d{1,5}$/.test(k)||!r||typeof r!=='object')continue;
    const o={};if(r.v)o.v=1;if(['ok','lock'].includes(r.s))o.s=r.s;
    const rawC=Array.isArray(r.c)?r.c:[];
    const mapped=isV2?rawC.filter(i=>i===0||i===1):rawC.filter(i=>Number.isInteger(i)&&i>=0&&i<7).map(i=>(i===2||i===3||i===6)?0:1);
    if(mapped.length)o.c=[...new Set(mapped)].sort((a,b)=>a-b);
    for(const q of['cn','wn','tn'])if(str(r[q]))o[q]=str(r[q]);
    if(Object.hasOwn(HEAT,r.h)){o.h=r.h;o.ht=num(r.ht,Date.now());if(r.hc)o.hc=1}
    if(r.pr)o.pr=1;
    if(Number.isInteger(r.pc)&&r.pc>0)o.pc=Math.min(30,r.pc);
    else if(r.p||r.pr)o.pc=1;

    const reqs=[],seenLeg=new Set();
    if(Array.isArray(r.reqs)){
      for(const q of r.reqs.slice(0,40)){
        if(!q||typeof q!=='object'||!Object.hasOwn(REQ_TYPES,q.cat))continue;
        reqs.push({
          id:str(q.id,36).replace(/:/g,'_')||uid('q'),
          cat:q.cat,
          pri:Object.hasOwn(REQ_PRI,q.pri)?q.pri:'high',
          to:Object.hasOwn(REQ_TO,q.to)?q.to:REQ_TYPES[q.cat].to,
          st:Object.hasOwn(REQ_ST,q.st)?q.st:'open',
          t:num(q.t,d.round.t||Date.now()),
          dt:num(q.dt,0),
          note:str(q.note,200)
        });
        seenLeg.add(q.cat);
      }
    }
    if((r.p||r.pr)&&!seenLeg.has('pest')){
      reqs.push({id:'leg_p_'+k,cat:'pest',pri:r.pr?'crit':'high',to:'worker',st:'open',t:num(d.round.t,Date.now()),dt:0,note:''});
    }
    if(r.m&&!seenLeg.has('maint')){
      reqs.push({id:'leg_m_'+k,cat:'maint',pri:'high',to:'tech',st:'open',t:num(d.round.t,Date.now()),dt:0,note:''});
    }
    if(Object.hasOwn(TRANS,r.t)&&!seenLeg.has('trans')){
      const tn=str(r.tn,180);
      reqs.push({id:'leg_t_'+k,cat:'trans',pri:'med',to:'sup',st:'open',t:num(d.round.t,Date.now()),dt:0,note:TRANS[r.t]+(tn?' - '+tn:'')});
    }
    if(reqs.length)o.reqs=reqs;
    d.round.rooms[k]=o;
  }
  for(const r of Object.values(x.rev||{})){
    if(!r||!['pest','clean'].includes(r.k)||!/^\d{1,5}$/.test(r.n)||!/^\d{4}-\d\d-\d\d$/.test(r.due)||isNaN(Date.parse(r.due+'T00:00:00Z')))continue;
    d.rev[r.k+r.n]={k:r.k,n:r.n,due:r.due,c:num(r.c),src:str(r.src,20),again:str(r.again,20),note:str(r.note)};
  }
  if(x.rec&&typeof x.rec==='object'){
    for(const[k,v]of Object.entries(x.rec)){
      if(!/^\d{1,5}$/.test(k)||!v||typeof v!=='object')continue;
      const t=Math.max(0,Math.min(MAX_COUNT,Math.round(num(v.t))));
      const ok=Math.max(0,Math.round(num(v.ok)));
      const c=Math.max(0,Math.round(num(v.c)));
      const h=Math.max(0,Math.round(num(v.h)));
      const b=Math.max(0,Math.round(num(v.b)));
      const pm=Math.max(0,Math.min(MAX_COUNT,Math.round(num(v.pm))));
      const tk=Math.max(0,Math.min(MAX_COUNT,Math.round(num(v.tk))));
      if(t||ok||c||h||b||pm||tk)d.rec[k]={t,ok,c,h,b,pm,tk};
    }
  }
  if(Array.isArray(x.conf)){
    d.conf=x.conf.filter(c=>c&&/^\d{1,5}$/.test(String(c.n))&&Number.isFinite(c.t)).map(c=>({
      id:str(c.id,36).replace(/:/g,'_')||(num(c.t).toString(36)+'_'+String(c.n)),
      n:String(c.n),
      f:str(c.f,30),
      t:num(c.t,Date.now()),
      rt:num(c.rt,num(c.t,Date.now())),
      retAt:num(c.retAt,0),
      st:c.st==='returned'?'returned':'taken',
      rid:str(c.rid,20),
      note:str(c.note,200),
      retNote:str(c.retNote,200)
    }));
  }
  for(const[k,r]of Object.entries(d.round.rooms)){
    if((r.h==='taken'||r.h==='returned')&&!d.conf.some(c=>c.n===k&&c.rid===d.round.id)){
      const fi=d.floors.findIndex(fl=>parseRooms(fl[1]).includes(k));
      d.conf.push({
        id:d.round.id+'_'+k,
        n:k,
        f:fi>=0?d.floors[fi][0]:'',
        t:num(r.ht,d.round.t||Date.now()),
        rt:num(r.ht,d.round.t||Date.now()),
        retAt:r.h==='returned'?Date.now():0,
        st:r.h==='returned'?'returned':'taken',
        rid:d.round.id,
        note:'',
        retNote:''
      });
    }
  }
  d.conf.sort((a,b)=>a.t-b.t);
  if(d.conf.length>MAX_CONF)d.conf=d.conf.slice(-MAX_CONF);
  d.hist=(Array.isArray(x.hist)?x.hist:[]).filter(h=>Array.isArray(h)&&h.length>=10&&h.slice(0,8).every(Number.isFinite)).map(h=>h.slice(0,10).map(v=>Number.isFinite(v)?v:null)).slice(-MAXH);
  return d;
}

const store={
  get(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}},
  set(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}}
};
const rawStored=store.get(KEY);
const upgradedToV8=!!(rawStored&&typeof rawStored==='object'&&!(rawStored.tv>=8));
let D;try{D=sanitize(rawStored)}catch{D=blank()}
const P=Object.assign({cur:'101',pin:false,map:false,shield:true,rooms:true,theme:'auto',repView:'cards',opsFilter:'all',lastCleanTags:[]},store.get(PKEY)||{});
P.lastCleanTags=(P.lastCleanTags||[]).filter(i=>i===0||i===1);

let ORD=[],FL={},undoS=[],redoS=[],tab='round',rep='boss',chartMode='comp',sheet=null,impD=null,storeOk=true;
let jFilter='all',jQuery='',confFilter='all',animDir='',sessT0=0,sessCount=0,suppressClickUntil=0;
let draftReq={cat:'plumb',pri:'high',to:'tech',note:''};

function loadUndo(){
  try{
    const arr=store.get(UKEY);
    if(Array.isArray(arr))undoS=arr.filter(x=>x&&typeof x.s==='string').slice(-MAXU);
  }catch{}
}
function saveUndo(){
  try{store.set(UKEY,undoS.slice(-MAXU_PERSIST))}catch{}
}
if(upgradedToV8){undoS=[];redoS=[];saveUndo();P.rooms=true}else{loadUndo()}

function index(){
  ORD=[];FL={};
  D.floors.forEach((f,i)=>parseRooms(f[1]).forEach(n=>{if(!(n in FL)){FL[n]=i;ORD.push(n)}}));
  if(!(P.cur in FL))P.cur=ORD[0]||'';
}
index();
const resume=()=>{P.cur=ORD.find(n=>!R(n).v)||ORD[0]||''};
function savePrefs(){store.set(PKEY,P)}
function save(){D.at=Date.now();storeOk=store.set(KEY,D);savePrefs()}
if(upgradedToV8)save();

/* ===== سجل المصادرة والترجيع الدائم ===== */
const confList=()=>[...(D.conf||[])].sort((a,b)=>Math.max(b.retAt||0,b.t)-Math.max(a.retAt||0,a.t));
const roomConf=n=>(D.conf||[]).filter(c=>c.n===n);
const roomActiveConf=n=>(D.conf||[]).filter(c=>c.n===n&&c.st!=='returned');
const roomReturnedConf=n=>(D.conf||[]).filter(c=>c.n===n&&c.st==='returned');

function syncConf(n,action,spottedAt){
  D.conf=D.conf||[];
  const rid=D.round.id;
  if(action==='taken'){
    const hasOpen=D.conf.some(c=>c.n===n&&c.rid===rid&&c.st==='taken');
    if(!hasOpen){
      D.conf.push({
        id:uid('cf'),
        n,
        f:D.floors[FL[n]]?.[0]||'',
        t:Date.now(),
        rt:spottedAt||Date.now(),
        retAt:0,
        st:'taken',
        rid,
        note:'',
        retNote:''
      });
      if(D.conf.length>MAX_CONF)D.conf.shift();
    }
  }else if(action==='returned'){
    const openIdx=[...D.conf].reverse().findIndex(c=>c.n===n&&c.st!=='returned');
    if(openIdx>=0){
      const realIdx=D.conf.length-1-openIdx;
      D.conf[realIdx].st='returned';
      D.conf[realIdx].retAt=Date.now();
    }else{
      const alreadyToday=D.conf.some(c=>c.n===n&&c.rid===rid&&c.st==='returned');
      if(!alreadyToday){
        D.conf.push({
          id:uid('cf'),
          n,
          f:D.floors[FL[n]]?.[0]||'',
          t:spottedAt||Date.now(),
          rt:spottedAt||Date.now(),
          retAt:Date.now(),
          st:'returned',
          rid,
          note:'',
          retNote:''
        });
        if(D.conf.length>MAX_CONF)D.conf.shift();
      }
    }
  }else if(action==='untake'){
    const idx=D.conf.findIndex(c=>c.n===n&&c.rid===rid&&c.st==='taken');
    if(idx>=0)D.conf.splice(idx,1);
  }else if(action==='unreturn'){
    const idx=D.conf.findIndex(c=>c.n===n&&c.rid===rid&&c.st==='returned');
    if(idx>=0){D.conf[idx].st='taken';D.conf[idx].retAt=0}
  }
}

/* ===== نظام «رجوع» والإعادة (منفصل تمامًا عن ترجيع السخانات) ===== */
function snap(lbl='تعديل',keepRedo=false){
  undoS.push({s:JSON.stringify([D,P.cur]),lbl:String(lbl||'تعديل'),t:Date.now()});
  if(undoS.length>MAXU)undoS.shift();
  if(!keepRedo)redoS=[];
  saveUndo();
}
function undo(){
  const u=undoS.pop();
  if(!u)return toast('لا توجد خطوة للرجوع عنها');
  redoS.push({s:JSON.stringify([D,P.cur]),lbl:u.lbl||'تعديل',t:Date.now()});
  if(redoS.length>MAXU)redoS.shift();
  try{[D,P.cur]=JSON.parse(u.s)}catch{return toast('تعذّر الرجوع')}
  index();save();saveUndo();
  render();if(sheet&&sheet.t!=='ask')redraw();
  toast(`تم الرجوع عن: ${u.lbl||'آخر خطوة'}`,true);
}
function redo(){
  const r=redoS.pop();
  if(!r)return toast('لا توجد خطوة للإعادة');
  undoS.push({s:JSON.stringify([D,P.cur]),lbl:r.lbl||'تعديل',t:Date.now()});
  if(undoS.length>MAXU)undoS.shift();
  try{[D,P.cur]=JSON.parse(r.s)}catch{return toast('تعذّرت الإعادة')}
  index();save();saveUndo();
  render();if(sheet&&sheet.t!=='ask')redraw();
  toast(`تمت إعادة: ${r.lbl||'آخر خطوة'}`,true);
}
function undoTo(steps){
  const n=Math.min(+steps||0,undoS.length);
  if(n<1)return;
  let lastLbl='';
  for(let i=0;i<n;i++){
    const u=undoS.pop();
    redoS.push({s:JSON.stringify([D,P.cur]),lbl:u.lbl||'تعديل',t:Date.now()});
    if(redoS.length>MAXU)redoS.shift();
    try{[D,P.cur]=JSON.parse(u.s)}catch{}
    lastLbl=u.lbl||'تعديل';
  }
  index();save();saveUndo();
  if(sheet)close();else render();
  toast(n===1?`تم الرجوع عن: ${lastLbl}`:`رجعت ${n} خطوات (${lastLbl})`,true);
}

function applyTheme(){
  const t=P.theme||'auto';
  if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;
  else document.documentElement.removeAttribute('data-theme');
  const dark=t==='dark'||(t==='auto'&&matchMedia('(prefers-color-scheme: dark)').matches);
  const m=$('#themeMeta');if(m)m.content=dark?'#071011':'#0f5054';
  const tb=$('#themeBtn');if(tb){tb.innerHTML=ico(t==='light'?'sun':t==='dark'?'moon':'auto');tb.title=t==='light'?'فاتح':t==='dark'?'داكن':'تلقائي'}
}
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',applyTheme)}catch{}

/* ===== منطق الغرف والطلبات المتعددة والنقطة الحمراء ===== */
const PESTW=/(^|[^\u0621-\u064A])((?:و|ف)?(?:ال|لل|بال|ب|ل)?)بق(?![\u0621-\u064A])/g;
const softPest=s=>s.replace(PESTW,'$1$2مبيد');
const hidden=s=>s.search(PESTW)>=0||/مبيد|حشر|صيان|صراصير|كتمل|کھٹمل|رش(?![\u0621-\u064A])/.test(s);
const safeNote=s=>hidden(s)?'':s.trim();
const noIds=s=>latin(s).replace(/\d{9,}/g,'•••');

const R=n=>D.round.rooms[n]||{};
const dirty=r=>!!(r.c?.length||r.cn);
const getRec=n=>D.rec[n]||{t:0,ok:0,c:0,h:0,b:0,pm:0,tk:0};
function ensureRec(n){return D.rec[n]||(D.rec[n]={t:0,ok:0,c:0,h:0,b:0,pm:0,tk:0})}

const allReqs=n=>Array.isArray(R(n).reqs)?R(n).reqs:[];
const openReqs=(n,cat)=>allReqs(n).filter(q=>q.st!=='done'&&(!cat||q.cat===cat));

function pestStats(n){
  const r=R(n),rec=getRec(n),pReqs=openReqs(n,'pest');
  const active=!!(pReqs.length||r.pr||D.rev['pest'+n]);
  const curPc=r.pc||((pReqs.length||r.pr)?1:0);
  const total=(rec.pm||0)+curPc;
  const red=active&&total>LIMIT;
  return{active,hist:rec.pm||0,curPc,total,red};
}
const pestOpen=n=>pestStats(n).active;
const viol=n=>{const r=R(n);return dirty(r)||(r.h==='wait'&&!(P.shield&&pestOpen(n)))};

function issues(n){
  const r=R(n),ps=pestStats(n),oReqs=openReqs(n);
  const hasMess=!!(r.c?.includes(0));
  const hasDirty=!!(r.c?.includes(1)||r.cn);
  const hasClean=dirty(r);
  const hasHeat=r.h==='wait';
  const techReqs=oReqs.filter(q=>q.to==='tech');
  const transReqs=oReqs.filter(q=>q.cat==='trans');
  const critReqs=oReqs.filter(q=>q.pri==='crit');
  const tonight=hasDirty&&ps.active;
  const bothCH=hasClean&&hasHeat;
  const count=(hasHeat?1:0)+(hasDirty?1:0)+(hasMess&&!hasDirty?1:0)+oReqs.length;
  return{
    hasMess,hasDirty,hasClean,hasHeat,
    pestLinked:ps.active,pestRed:ps.red,pestTotal:ps.total,
    techCount:techReqs.length,transCount:transReqs.length,critReqCount:critReqs.length,
    openReqCount:oReqs.length,tonight,bothCH,count
  };
}

function tryInfo(n){
  const rec=getRec(n),r=R(n),q=issues(n),ps=pestStats(n);
  const curCH=q.hasClean||q.hasHeat;
  const chTotal=(rec.t||0)+(curCH?1:0);
  const chRed=(curCH&&chTotal>LIMIT)||(rec.t>LIMIT&&r.v&&r.s!=='ok'&&r.s!=='lock');
  const chWarn=!chRed&&curCH&&chTotal===LIMIT;
  const redDot=chRed||ps.red;
  const maxCount=Math.max(chRed?chTotal:0,ps.red?ps.total:0);
  const curKind=q.bothCH?'نظافة + سخان':q.hasClean?'نظافة':q.hasHeat?'سخان':'';
  return{hist:rec.t||0,ok:rec.ok||0,pm:rec.pm||0,tk:rec.tk||0,chTotal,chRed,chWarn,pestTotal:ps.total,pestRed:ps.red,redDot,maxCount,curCH,curKind,rec};
}

function praiseRooms(){
  return ORD.filter(n=>{
    const r=R(n),ps=pestStats(n);
    return r.v&&r.s==='ok'&&!dirty(r)&&r.h!=='wait'&&!ps.active&&!r.wn;
  }).map(n=>{
    const rec=getRec(n);
    return{n,notes:(rec.t||0)+(rec.pm||0)+roomConf(n).length,okStreak:(rec.ok||0)+1};
  }).sort((a,b)=>a.notes-b.notes||b.okStreak-a.okStreak||(+a.n)-(+b.n));
}
const isPraiseRoom=n=>{
  const r=R(n),ps=pestStats(n);
  return!!(r.v&&r.s==='ok'&&!dirty(r)&&r.h!=='wait'&&!ps.active&&!r.wn);
};

function prio(n){
  const r=R(n),q=issues(n),tr=tryInfo(n);
  if(r.s==='lock'&&!q.count&&!r.h&&!tr.redDot)return{tier:'lock',score:0,count:0,tonight:false,redDot:false,label:'مقفلة'};
  const stacked=q.bothCH||(q.hasHeat&&(q.pestLinked||q.openReqCount>0))||q.count>=3;
  if(tr.redDot||q.tonight||stacked||q.critReqCount>0){
    const sc=100+(tr.redDot?70+tr.maxCount*4:0)+(q.tonight?40:0)+(q.critReqCount*20)+(q.hasHeat?22:0)+(q.pestLinked?18:0)+(q.hasDirty?14:0)+q.count*5;
    const label=tr.redDot?`النقطة الحمراء (${tr.maxCount})`:(q.tonight?'الليلة':(q.critReqCount?'طلب عاجل':'حرج'));
    return{tier:'crit',score:sc,count:Math.max(q.count,2),tonight:q.tonight,redDot:tr.redDot,maxCount:tr.maxCount,label};
  }
  if(q.hasHeat||q.hasDirty||q.pestLinked||q.techCount>0||tr.chTotal===LIMIT||tr.pestTotal===LIMIT){
    const sc=50+(tr.chTotal===LIMIT||tr.pestTotal===LIMIT?20:0)+(q.hasHeat?15:0)+(q.pestLinked?12:0)+(q.hasDirty?10:0)+(q.techCount*6);
    return{tier:'high',score:sc,count:q.count,tonight:false,redDot:false,maxCount:0,label:'عالية'};
  }
  if(q.hasMess||q.transCount>0)return{tier:'med',score:20+(q.hasMess?5:0),count:q.count,tonight:false,redDot:false,maxCount:0,label:'بسيطة'};
  if(r.s==='lock')return{tier:'lock',score:0,count:0,tonight:false,redDot:false,maxCount:0,label:'مقفلة'};
  if(r.v)return{tier:'ok',score:1,count:0,tonight:false,redDot:false,maxCount:0,label:'سليمة'};
  return{tier:'',score:-1,count:0,tonight:false,redDot:false,maxCount:0,label:''};
}

function tidy(n){
  const r=D.round.rooms[n];if(!r)return;
  for(const k of Object.keys(r))if(!r[k]||(Array.isArray(r[k])&&!r[k].length))delete r[k];
  if(!Object.keys(r).some(k=>!['v','ht','hc'].includes(k)))delete D.round.rooms[n];
}
function syncReview(k,n,on){
  const id=k+n,v=D.rev[id];
  if(on&&!v)D.rev[id]={k,n,due:addDays(today(),k==='pest'?PEST_DAYS:D.cleanDays),c:0,src:D.round.id,again:'',note:''};
  if(!on&&v&&v.src===D.round.id&&!v.c)delete D.rev[id];
}
function edit(n,fn,lbl){
  snap(lbl||`${n} • تعديل`);const was=!!R(n).v;
  const r=D.round.rooms[n]||={};r.v=1;fn(r);tidy(n);
  syncReview('clean',n,dirty(R(n)));
  syncReview('pest',n,openReqs(n,'pest').length>0||!!R(n).pr);
  if(!was&&R(n).v){if(!sessT0)sessT0=Date.now();sessCount++}
  save();
}
function setStatus(n,s){
  const r=R(n);
  if(r.s===s){edit(n,r=>{delete r.s},`${n} • إلغاء حالة`);return'cleared'}
  if(dirty(r))return reject('عليها ملاحظة نظافة، امسحها أولًا');
  if(s==='ok'&&r.h==='wait')return reject('السخان ما زال معلّقًا');
  if(s==='ok'&&pestStats(n).red)return reject('الغرفة في النقطة الحمراء (بق/كتمل) — أنهِ المتابعة أولًا');
  edit(n,r=>{r.s=s},`${n} • ${s==='ok'?'سليمة':'مقفلة'}`);return s;
}
function setHeat(n,h,visit=true){
  const prevH=R(n).h,removing=prevH===h&&!R(n).hc,spotted=R(n).ht||Date.now();
  const v=R(n).v;
  edit(n,r=>{
    if(r.h===h&&!r.hc){delete r.h;delete r.ht}
    else{if(!r.ht)r.ht=Date.now();r.h=h;if(visit)delete r.hc}
    if((h==='wait'||r.s==='lock')&&visit)delete r.s;
    if(!visit&&!v)delete r.v;
  },`${n} • ${removing?'إلغاء سخان':HEAT[h][1]}`);
  const nowH=R(n).h;
  if(nowH==='taken')syncConf(n,'taken',spotted);
  else if(nowH==='returned')syncConf(n,'returned',spotted);
  else if(removing&&prevH==='taken')syncConf(n,'untake',spotted);
  else if(removing&&prevH==='returned')syncConf(n,'unreturn',spotted);
  save();
  return true;
}
function toggleTag(n,i){
  const had=!!R(n).c?.includes(i);
  edit(n,r=>{
    r.c=r.c||[];
    r.c=r.c.includes(i)?r.c.filter(x=>x!==i):[...r.c,i].sort((a,b)=>a-b);
    delete r.s;
  },`${n} • ${had?'إزالة ':'إضافة '}${TAGS[i][0]}`);
}
function resolveIfClear(r){
  const oReqs=(r.reqs||[]).filter(q=>q.st!=='done');
  if(!dirty(r)&&r.h!=='wait'&&!oReqs.length&&!r.pr)r.s='ok';
}
function resetRoomTries(n){
  if(!D.rec[n])return;
  snap(`${n} • تصفير السجل`);delete D.rec[n];save();
}
function archivePest(n){
  const r=D.round.rooms[n];
  const curPc=r?(r.pc||((openReqs(n,'pest').length||r.pr)?1:0)):0;
  if(curPc>0){const rec=ensureRec(n);rec.pm=Math.min(MAX_COUNT,(rec.pm||0)+curPc)}
  if(r){
    if(Array.isArray(r.reqs))r.reqs.forEach(q=>{if(q.cat==='pest'&&q.st!=='done'){q.st='done';q.dt=Date.now()}});
    delete r.pr;delete r.pc;resolveIfClear(r);tidy(n);
  }
}
function reviewDone(id){
  const v=D.rev[id];if(!v)return;
  snap(`${v.n} • إنهاء مراجعة`);
  if(v.k==='pest')archivePest(v.n);
  delete D.rev[id];save();
}
function reviewMore(id){
  const v=D.rev[id];if(!v)return;
  snap(`${v.n} • تمديد مراجعة`);
  v.due=addDays(today(),v.k==='pest'?PEST_DAYS:D.cleanDays);v.c++;v.again=D.round.id;
  if(v.k==='pest'){
    const r=D.round.rooms[v.n]||={};
    r.v=1;r.reqs=r.reqs||[];
    if(!r.reqs.some(q=>q.cat==='pest'&&q.st!=='done')){
      r.reqs.push({id:uid('q'),cat:'pest',pri:'crit',to:'worker',st:'open',t:Date.now(),dt:0,note:'إعادة مبيد'});
    }
    r.pc=Math.min(30,(r.pc||0)+1);
    if((getRec(v.n).pm||0)+r.pc>LIMIT)r.pr=1;
    delete r.s;
  }
  save();
}
const revs=k=>Object.values(D.rev).filter(v=>!k||v.k===k).sort((a,b)=>a.due.localeCompare(b.due)||a.n-b.n);
const due=k=>revs(k).filter(v=>v.due<=today());

function allOpenReqEntries(){
  const out=[];
  for(const n of ORD){
    for(const q of openReqs(n))out.push({n,q});
  }
  const pOrder={crit:0,high:1,med:2};
  return out.sort((a,b)=>(pOrder[a.q.pri]-pOrder[b.q.pri])||(a.q.t-b.q.t)||(+a.n)-(+b.n));
}

function stats(){
  const s={total:ORD.length,visited:0,locked:0,clean:0,wait:0,taken:0,basket:0,returned:0,bad:0,insp:0,red:0,pestRed:0,chRed:0,praise:0,openReqs:0,critReqs:0};
  for(const n of ORD){
    const r=R(n),tr=tryInfo(n),oReqs=openReqs(n);
    s.openReqs+=oReqs.length;
    s.critReqs+=oReqs.filter(q=>q.pri==='crit').length;
    if(tr.redDot)s.red++;
    if(tr.pestRed)s.pestRed++;
    if(tr.chRed)s.chRed++;
    if(isPraiseRoom(n))s.praise++;
    if(r.h&&s[r.h]!==undefined)s[r.h]++;
    if(!r.v)continue;
    s.visited++;if(r.s==='lock'){s.locked++;continue}
    s.insp++;if(dirty(r))s.clean++;if(viol(n))s.bad++;
  }
  const pc=(a,b)=>b?Math.round(a/b*100):null;
  s.cov=pc(s.visited,s.total)??0;s.comp=pc(s.insp-s.bad,s.insp);s.cleanP=pc(s.insp-s.clean,s.insp);return s;
}
function paceLabel(left){
  if(sessCount<2||!sessT0||left<=0)return'';
  const avg=(Date.now()-sessT0)/1000/sessCount;
  if(avg<2||avg>420)return'';
  const mins=Math.max(1,Math.round(left*avg/60));
  return`~${Math.round(avg)} ث/غرفة • ~${mins} د`;
}
const histRow=()=>{const s=stats();return[D.round.t,s.total,s.visited,s.locked,s.clean,s.wait,s.taken,s.basket,s.comp,s.cleanP]};

function startRound(carryRev,carryReqs){
  snap('إنهاء الجولة وبدء جديدة');
  if(stats().visited)D.hist=[...D.hist,histRow()].slice(-MAXH);
  for(const[n,r]of Object.entries(D.round.rooms)){
    if(!r||typeof r!=='object'||!(n in FL))continue;
    if(r.h==='taken'){
      syncConf(n,'taken',r.ht||D.round.t||Date.now());
      const rec=ensureRec(n);rec.tk=Math.min(MAX_COUNT,(rec.tk||0)+1);
    }else if(r.h==='returned'){
      syncConf(n,'returned',r.ht||D.round.t||Date.now());
    }
  }
  for(const n of ORD){
    const r=R(n);if(!r.v)continue;
    const curC=dirty(r),curH=r.h==='wait',curTaken=r.h==='taken',curPc=r.pc||((openReqs(n,'pest').length||r.pr)?1:0);
    const rec=ensureRec(n);
    if(curPc>0)rec.pm=Math.min(MAX_COUNT,(rec.pm||0)+curPc);
    if(curC||curH){
      rec.t=Math.min(MAX_COUNT,(rec.t||0)+1);
      if(curC&&curH)rec.b=(rec.b||0)+1;
      else if(curC)rec.c=(rec.c||0)+1;
      else rec.h=(rec.h||0)+1;
    }else if(r.s==='ok'&&!curPc&&!curTaken){
      rec.ok=(rec.ok||0)+1;
    }
  }
  const old=D.round.rooms;D.round=newRound();
  for(const[n,r]of Object.entries(old)){
    if(!(n in FL))continue;
    const nr={};
    if(r.h==='wait'){nr.h='wait';nr.ht=r.ht;nr.hc=1}
    if(carryReqs&&Array.isArray(r.reqs)){
      const kept=r.reqs.filter(q=>q.st!=='done');
      if(kept.length){nr.reqs=kept;if(r.pr)nr.pr=1;if(r.pc)nr.pc=r.pc}
    }
    if(Object.keys(nr).length)D.round.rooms[n]=nr;
  }
  if(!carryRev)D.rev={};
  sessT0=0;sessCount=0;P.cur=ORD[0]||'';save();
}
function nearestFree(n){
  const i=ORD.indexOf(n),free=x=>!R(x).v;
  return ORD.slice(i+1).find(free)||ORD.slice(0,i).find(free)||'';
}
function goNext(n,msg=''){
  const x=nearestFree(n);
  if(x){
    const looped=ORD.indexOf(x)<ORD.indexOf(n);
    animDir=looped?'prev':'next';P.cur=x;savePrefs();
    toast(msg?`${msg} ← ${x}`:(looped?`غرفة متبقية: ${x}`:`التالية: ${x}`),true);
  }else toast('اكتملت الجولة!',true);
}
const step=d=>{const i=ORD.indexOf(P.cur);if(i<0)return;animDir=d>0?'next':'prev';P.cur=ORD[(i+d+ORD.length)%ORD.length];savePrefs()};

/* ===== التقارير ===== */
const pcT=p=>p==null?'—':p+'%';
const sign=n=>'\u200E'+(n>0?'+':'')+n;
const pick=f=>ORD.filter(n=>f(R(n),n));

function rangesCompact(list){
  const out=[];let g=[];
  const sorted=[...list].sort((a,b)=>(+a)-(+b));
  for(const n of[...sorted,null]){
    if(n&&(!g.length||(+n)===(+g.at(-1))+1))g.push(n);
    else{if(g.length>2)out.push(`${g[0]}-${g.at(-1)}`);else out.push(...g);g=n?[n]:[]}
  }
  return out.join('، ');
}

function bossBuckets(){
  const out={crit:[],high:[],med:[]};
  for(const n of ORD){
    const r=R(n),q=issues(n),tr=tryInfo(n),parts=[];
    const cleanNote=safeNote(r.cn||'');
    if(q.hasHeat)parts.push('سخان معلّق');
    if(r.c?.includes(1))parts.push('وسخة');
    if(r.c?.includes(0))parts.push('عدم ترتيب');
    if(cleanNote)parts.push(cleanNote);
    if(q.tonight&&!r.c?.includes(1)&&!cleanNote)parts.push('وسخة');
    if(!parts.length&&!tr.chRed)continue;
    if(!parts.length&&tr.chRed)parts.push('تكرار نظافة/سخان');

    let tier='med';
    if(tr.chRed||q.tonight||q.bothCH)tier='crit';
    else if(q.hasHeat||q.hasDirty||tr.chWarn)tier='high';

    const sc=(tier==='crit'?100:tier==='high'?50:20)+(tr.chRed?60+tr.chTotal*4:0)+(q.tonight?40:0)+(q.bothCH?25:0)+(q.hasHeat?15:0)+(q.hasDirty?10:0);
    const badges=[];
    if(tr.chRed)badges.push(`النقطة الحمراء: ${tr.chTotal} مرات`);
    else if(tr.curCH)badges.push(`${tr.chTotal}/${LIMIT}`);
    if(q.tonight)badges.push('الليلة');
    out[tier].push({
      n,sc,tonight:q.tonight,chRed:tr.chRed,chTotal:tr.chTotal,hasHeat:q.hasHeat,hasClean:dirty(r),
      ht:r.ht||0,txt:parts.join(' + '),
      line:`• *${n}* — ${parts.join(' + ')}${badges.length?` *(${badges.join(' • ')})*`:''}`
    });
  }
  for(const k of['crit','high','med'])out[k].sort((a,b)=>b.sc-a.sc||(+a.n)-(+b.n));
  return out;
}

function opsData(){
  const entries=allOpenReqEntries();
  const redPest=ORD.filter(n=>pestStats(n).red);
  const tonight=ORD.filter(n=>issues(n).tonight&&!redPest.includes(n));
  const workerReqs=entries.filter(e=>e.q.to==='worker');
  const techReqs=entries.filter(e=>e.q.to==='tech');
  const supReqs=entries.filter(e=>e.q.to==='sup');
  const again=revs('pest').filter(v=>v.again===D.round.id&&!redPest.includes(v.n)&&!tonight.includes(v.n)&&!openReqs(v.n,'pest').length&&v.n in FL).map(v=>v.n);
  const notes=pick(r=>r.wn);
  return{entries,redPest,tonight,workerReqs,techReqs,supReqs,again,notes,total:entries.length+again.length+notes.length};
}

function praiseText(){
  const list=praiseRooms();
  if(!list.length)return'';
  return`🌟 *شكر وتقدير — ${D.site}*\nنشكر سكان الغرف الملتزمة بالنظافة والأنظمة في جولة اليوم:\n*${list.slice(0,12).map(x=>x.n).join('، ')}*\nنقدّر تعاونكم وحرصكم الدائم.`;
}

function confText(){
  const list=confList();
  if(!list.length)return'';
  const taken=list.filter(c=>c.st!=='returned'),ret=list.filter(c=>c.st==='returned');
  let out=`*سجل السخانات (المصادرة والترجيع) - ${D.site}*\n`;
  if(taken.length){
    out+=`\n✅ *تم المصادرة / محفوظة (${taken.length})*\n`
      +taken.map(c=>`• *${c.n}*${c.f?` (${c.f})`:''} — ${fmtTime(c.t)}${c.note?` — ${c.note}`:''}`).join('\n')+'\n';
  }
  if(ret.length){
    out+=`\n↩️ *تم الترجيع (${ret.length})*\n`
      +ret.map(c=>`• *${c.n}*${c.f?` (${c.f})`:''} — أُعيد ${fmtTime(c.retAt||c.t)}${c.retNote?` — ${c.retNote}`:(c.note?` — ${c.note}`:'')}`).join('\n');
  }
  return out.trim();
}

function deltaShort(){
  const p=D.hist.at(-1);if(!p)return'';
  const s=stats(),bits=[];
  if(s.comp!=null&&p[8]!=null)bits.push(`الالتزام ${sign(s.comp-p[8])}`);
  if(p[5]!=null&&s.wait!==p[5])bits.push(`السخانات ${sign(s.wait-p[5])}`);
  return bits.length?`\nعن السابقة: ${bits.join(' | ')}`:'';
}

const REP={
  boss(){
    const s=stats(),lock=pick(r=>r.s==='lock'),bk=bossBuckets(),pr=praiseRooms();
    const takenRooms=pick(r=>r.h==='taken'),basketRooms=pick(r=>r.h==='basket'),retRooms=pick(r=>r.h==='returned');
    let out=`*ملخص - ${D.site}* | ${fmtTime(D.round.t)}\n`;
    out+=`المفحوص: ${s.visited}/${s.total} (${s.cov}%) | الالتزام: ${pcT(s.comp)} | مقفلة: ${lock.length}\n`;
    if(bk.crit.length)out+=`\n🔴 *النقطة الحمراء / الليلة (${bk.crit.length})*\n${bk.crit.map(x=>x.line).join('\n')}\n`;
    if(bk.high.length)out+=`\n🟠 *عالية (${bk.high.length})*\n${bk.high.map(x=>x.line).join('\n')}\n`;
    if(bk.med.length)out+=`\n🟡 *بسيطة (${bk.med.length})*\n${bk.med.map(x=>x.line).join('\n')}\n`;
    if(!bk.crit.length&&!bk.high.length&&!bk.med.length)out+=`\n✅ لا توجد ملاحظات نظافة أو سخانات معلّقة.\n`;
    if(takenRooms.length)out+=`\n✅ *تم المصادرة (${takenRooms.length}):* ${takenRooms.join('، ')}`;
    if(retRooms.length)out+=`\n↩️ *تم الترجيع (${retRooms.length}):* ${retRooms.join('، ')}`;
    if(basketRooms.length)out+=`\n📥 *بالسبت (${basketRooms.length}):* ${basketRooms.join('، ')}`;
    if(s.openReqs)out+=`\n*طلبات تشغيلية مفتوحة:* ${s.openReqs}${s.critReqs?` (عاجل: ${s.critReqs})`:''}`;
    if(pr.length)out+=`\n🌟 *تستحق الشكر (سليمة — ${pr.length}):* ${pr.slice(0,10).map(x=>x.n).join('، ')}${pr.length>10?'…':''}`;
    if(lock.length)out+=`\nمقفلة: ${rangesCompact(lock)}`;
    out+=deltaShort();
    return out.trim();
  },
  ops(){
    const o=opsData(),f=P.opsFilter||'all';
    if(f==='worker'){
      const pReqs=o.workerReqs.filter(e=>!o.redPest.includes(e.n)&&!o.tonight.includes(e.n));
      if(!o.redPest.length&&!o.tonight.length&&!pReqs.length&&!o.again.length&&!o.notes.length)return'';
      let out=`*أعمال العامل - ${D.site}*\n${fmtTime(D.round.t)}\n`;
      if(o.redPest.length)out+=`\n🔴 *النقطة الحمراء — بق/كتمل أكثر من 3 / کھٹمل 3 بار سے زیادہ (${o.redPest.length})*\n${o.redPest.map(n=>`• *${n}* — ${pestStats(n).total} مرات${issues(n).hasDirty?' + وسخة / گندگی':''}`).join('\n')}\n`;
      if(o.tonight.length)out+=`\n🔴 *عاجل الليلة / آج رات لازمی (${o.tonight.length})*\n${o.tonight.map(n=>`• *${n}* — وسخة + مبيد / گندگی + سپرے`).join('\n')}\n`;
      if(pReqs.length)out+=`\n🧴 *طلبات العامل / کارکن کے کام (${pReqs.length})*\n${pReqs.map(e=>`• *${e.n}* — ${REQ_TYPES[e.q.cat].ar} / ${REQ_TYPES[e.q.cat].ur}${e.q.note?' ('+softPest(e.q.note)+')':''}${e.q.st==='prog'?' [جاري]':''}`).join('\n')}\n`;
      if(o.again.length)out+=`\n🔄 *إعادة مبيد / دوبارہ سپرے (${o.again.length}):* ${o.again.join('، ')}\n`;
      if(o.notes.length)out+=`\n📝 *ملاحظات / ہدایات*\n${o.notes.map(n=>`• ${n}: ${softPest(R(n).wn)}`).join('\n')}\n`;
      out+=`\nالرد: ✓ تم / ہو گیا • ✕ لم يتم + السبب / وجہ`;
      return out.trim();
    }
    if(f==='tech'){
      if(!o.techReqs.length)return'';
      let out=`*بلاغات الصيانة - ${D.site}*\n${fmtTime(D.round.t)} | المفتوحة: ${o.techReqs.length}\n`;
      const fmtLine=e=>`• *${e.n}* — ${REQ_TYPES[e.q.cat].ar}${e.q.note?' ('+e.q.note+')':''} — ${fmtClock(e.q.t)}${e.q.st==='prog'?' [قيد التنفيذ]':''}`;
      const cr=o.techReqs.filter(e=>e.q.pri==='crit'),hi=o.techReqs.filter(e=>e.q.pri!=='crit');
      if(cr.length)out+=`\n🔴 *عاجل (${cr.length})*\n${cr.map(fmtLine).join('\n')}\n`;
      if(hi.length)out+=`\n🔧 *عادي / بسيط (${hi.length})*\n${hi.map(fmtLine).join('\n')}\n`;
      return out.trim();
    }
    if(f==='sup'){
      if(!o.supReqs.length)return'';
      return`*طلبات التحويل والمشرف - ${D.site}*\n${fmtTime(D.round.t)}\n\n`
        +o.supReqs.map(e=>`• *${e.n}* — ${REQ_TYPES[e.q.cat].ar}${e.q.note?' ('+e.q.note+')':''} — ${fmtClock(e.q.t)}`).join('\n');
    }
    if(!o.total&&!o.redPest.length&&!o.tonight.length)return'';
    let out=`*الطلبات المفتوحة - ${D.site}*\n${fmtTime(D.round.t)} | الإجمالي: ${o.entries.length}\n`;
    if(o.redPest.length)out+=`\n🔴 *النقطة الحمراء — بق/كتمل / کھٹمل (${o.redPest.length}):* ${o.redPest.map(n=>`${n} (${pestStats(n).total})`).join('، ')}\n`;
    if(o.tonight.length)out+=`\n🔴 *عاجل الليلة (${o.tonight.length}):* ${o.tonight.join('، ')}\n`;
    if(o.workerReqs.length){
      const wp=o.workerReqs.filter(e=>!o.redPest.includes(e.n)&&!o.tonight.includes(e.n));
      if(wp.length)out+=`\n🧴 *العامل / کارکن (${wp.length})*\n${wp.map(e=>`• *${e.n}* — ${REQ_TYPES[e.q.cat].ar}${e.q.note?' ('+softPest(e.q.note)+')':''}`).join('\n')}\n`;
    }
    if(o.techReqs.length){
      out+=`\n🔧 *الفني / الصيانة (${o.techReqs.length})*\n${o.techReqs.map(e=>`• *${e.n}* ${e.q.pri==='crit'?'🔴 ':''}— ${REQ_TYPES[e.q.cat].ar}${e.q.note?' ('+e.q.note+')':''} — ${fmtClock(e.q.t)}`).join('\n')}\n`;
    }
    if(o.supReqs.length){
      out+=`\n🔁 *المشرف / تحويلات (${o.supReqs.length})*\n${o.supReqs.map(e=>`• *${e.n}* — ${e.q.note||REQ_TYPES[e.q.cat].ar}`).join('\n')}`;
    }
    return out.trim();
  }
};
const repText=()=>REP[rep]().trim();

/* ===== إشعار «رجوع» السريع ===== */
let tT;
function toast(m,withUndo=false){
  const t=$('#toast'),ub=$('#toastUndo'),rb=$('#toastRedo');
  $('#toastMsg').textContent=m;
  const showU=withUndo&&undoS.length>0,showR=withUndo&&redoS.length>0;
  ub.hidden=!showU;rb.hidden=!showR;
  t.classList.add('on');clearTimeout(tT);
  tT=setTimeout(()=>t.classList.remove('on'),(showU||showR)?6500:2600);
}
function reject(m){
  toast(m);try{navigator.vibrate?.([35,35,35])}catch{}
  const el=$('#dlg').open?$('#dlg'):$('#doorCard');
  if(el){el.classList.remove('shake');void el.offsetWidth;el.classList.add('shake')}
  return false;
}
const b=(a,t,c='',on)=>`<button data-a="${a}" class="${c}"${on===undefined?'':` aria-pressed="${!!on}"`}>${t}</button>`;
const cell=n=>{
  const p=prio(n),tr=tryInfo(n),cls=p.tier?'p-'+p.tier:'';
  let badge='';
  if(tr.redDot)badge=`<i class="rd-pin" title="النقطة الحمراء"></i><i class="cnt" title="النقطة الحمراء (${tr.maxCount} مرات)">${tr.maxCount}</i>`;
  else if(p.tonight)badge=`<i class="cnt" title="الليلة">!</i>`;
  else if(tr.chWarn||tr.pestTotal===LIMIT)badge=`<i class="cnt" title="3 مرات">3</i>`;
  else if(p.count>=2)badge=`<i class="cnt">${p.count}</i>`;
  else if(isPraiseRoom(n)&&tr.hist===0&&tr.pm===0)badge=`<i class="cnt" style="background:#05603a;color:#fff" title="سليمة بلا ملاحظات">★</i>`;
  return`<button data-a="go:${n}" class="${cls} ${n===P.cur?'cur':''}"${n===P.cur?' aria-current="true"':''} aria-label="غرفة ${n}">${n}${badge}</button>`;
};

/* ===== صندوق سجل المصادرة والترجيع الدائم ===== */
function confBoxHtml(){
  const list=confList();
  if(!list.length)return'';
  const takenN=list.filter(c=>c.st!=='returned').length;
  const retN=list.filter(c=>c.st==='returned').length;
  return`<div class="conf-box">
    <div class="row" style="justify-content:space-between">
      <b style="font-size:14px;color:var(--high-ink);display:inline-flex;align-items:center;gap:6px">♨️ السخانات: ${takenN} مصادَر • ${retN} مرجّع</b>
      <div class="row" style="gap:5px">
        <button data-a="copyconf" class="p-high" style="min-height:32px;padding:2px 10px;font-size:12px;border-radius:99px">${ico('copy','ic-sm')}نسخ السجل</button>
        <button data-a="sheet:conflog" class="ghost" style="min-height:32px;padding:2px 10px;font-size:12px;border-radius:99px">إدارة وترجيع</button>
      </div>
    </div>
    <p class="dim" style="margin:3px 0 4px">اضغط «إدارة وترجيع» لترجيع أي سخان مصادَر لصاحبه وحفظ وقت الترجيع</p>
    <div class="conf-chips">${list.slice(0,12).map(c=>`<button class="conf-chip${c.st==='returned'?' is-ret':''}" data-a="sheet:conflog">${c.st==='returned'?'↩️':'✅'} ${c.n}<small>${c.st==='returned'?'مرجّع':'محفوظ'}</small></button>`).join('')}</div>
  </div>`;
}

/* ===== اللوحة التفاعلية في التقارير ===== */
function bossBoardHtml(){
  const s=stats(),lock=pick(r=>r.s==='lock'),bk=bossBuckets(),pr=praiseRooms();
  const rowHtml=(x,t)=>`<div class="task-row r-${t}">
    <button class="rm-btn" data-a="go:${x.n}" title="فتح الغرفة">${x.n}</button>
    <div class="task-info">
      <div class="ttl">${esc(x.txt)}${x.chRed?`<span class="mini-tag">● النقطة الحمراء (${x.chTotal})</span>`:''}${x.tonight?'<span class="mini-tag">الليلة</span>':''}${!x.chRed&&x.chTotal>=2?`<span class="mini-tag warn">${x.chTotal}/${LIMIT}</span>`:''}</div>
      <div class="sub">${esc(D.floors[FL[x.n]][0])}${x.hasHeat&&x.ht?' • '+fmtTime(x.ht):''}</div>
    </div>
    <div class="task-acts">
      ${x.hasHeat?b('hq:taken:'+x.n,'مصادرة','p-ok')+b('hq:basket:'+x.n,'سبت','p-med')+b('hq:returned:'+x.n,'ترجيع','p-ret'):''}
      ${x.hasClean?b('doneclean:'+x.n,'✓ تم','ghost'):''}
    </div>
  </div>`;
  const sec=(t,title,list)=>list.length?`<div class="tier-head t-${t}"><b><i></i>${title}</b><span>${list.length}</span></div>${list.map(x=>rowHtml(x,t)).join('')}`:'';
  const body=sec('crit','النقطة الحمراء (أكثر من 3 مرات) / الليلة',bk.crit)+sec('high','أولوية عالية',bk.high)+sec('med','بسيطة',bk.med);

  const praiseHtml=pr.length?`<div class="praise-box">
    <div class="row" style="justify-content:space-between">
      <b style="font-size:14.5px;color:var(--ok-ink);display:inline-flex;align-items:center;gap:6px">${ico('star','ic-sm')}غرف تستحق الشكر (${pr.length})</b>
      <button data-a="copypraise" class="p-ok" style="min-height:32px;padding:2px 11px;font-size:12px;border-radius:99px">${ico('copy','ic-sm')}نسخ رسالة الشكر</button>
    </div>
    <p class="dim" style="margin:3px 0 4px">من الغرف التي مررت عليها وأعطيتها «سليمة» فقط</p>
    <div class="praise-chips">${pr.slice(0,14).map(x=>`<button class="praise-chip" data-a="go:${x.n}">${x.n}<small>${x.notes===0?'0 ملاحظات':x.notes+' سابقة'}</small></button>`).join('')}</div>
  </div>`:'';

  const meta=[];
  if(s.taken)meta.push(`مصادرة (الجولة): ${s.taken}`);
  if(s.returned)meta.push(`ترجيع (الجولة): ${s.returned}`);
  if(s.basket)meta.push(`بالسبت: ${s.basket}`);
  if(s.openReqs)meta.push(`طلبات مفتوحة: ${s.openReqs}`);
  if(lock.length)meta.push(`مقفلة (${lock.length}): ${rangesCompact(lock)}`);
  const dTxt=deltaShort().trim();if(dTxt)meta.push(dTxt);
  return(body||`<div class="card" style="text-align:center"><p class="dim">لا توجد ملاحظات نظافة أو سخانات معلّقة.</p></div>`)
    +confBoxHtml()
    +praiseHtml
    +(meta.length?`<div class="meta-strip">${meta.map(m=>`<span>${esc(m)}</span>`).join('')}</div>`:'');
}

function opsBoardHtml(){
  const o=opsData(),f=P.opsFilter||'all';
  const filtered=o.entries.filter(e=>f==='all'||e.q.to===f);
  const reqCard=e=>{
    const rt=REQ_TYPES[e.q.cat],isPestRed=e.q.cat==='pest'&&pestStats(e.n).red;
    const tier=isPestRed||e.q.pri==='crit'?'crit':(e.q.pri==='high'?'high':'med');
    const stLbl=e.q.st==='prog'?'قيد التنفيذ':'مفتوح';
    return`<div class="task-row r-${tier}">
      <button class="rm-btn" data-a="reqopen:${e.n}" title="فتح طلبات ${e.n}">${e.n}</button>
      <div class="task-info">
        <div class="ttl">${ico(rt.ic,'ic-sm')} ${esc(rt.ar)}${e.q.note?' — '+esc(e.q.note):''}${isPestRed?`<span class="mini-tag">● ${pestStats(e.n).total} مرات</span>`:(e.q.pri==='crit'?'<span class="mini-tag">عاجل</span>':'')}${e.q.st==='prog'?'<span class="mini-tag prog">جاري</span>':''}</div>
        <div class="sub">${esc(D.floors[FL[e.n]][0])} • ${REQ_TO[e.q.to][0]} • ${fmtClock(e.q.t)}</div>
      </div>
      <div class="task-acts">
        ${e.q.cat==='pest'?b('pestbump:'+e.n,'+1','ghost'):''}
        ${e.q.st==='open'?b(`reqst:${e.n}:${e.q.id}:prog`,'جاري','p-med'):''}
        ${b(`reqst:${e.n}:${e.q.id}:done`,'✓ تم','p-ok')}
      </div>
    </div>`;
  };
  let html='';
  if(filtered.length){
    html+=`<div class="tier-head t-${filtered.some(e=>e.q.pri==='crit')?'crit':'high'}"><b><i></i>الطلبات المفتوحة</b><span>${filtered.length}</span></div>`+filtered.map(reqCard).join('');
  }
  if((f==='all'||f==='worker')&&o.again.length){
    html+=`<div class="tier-head t-high"><b><i></i>إعادة مبيد (مراجعات)</b><span>${o.again.length}</span></div>`
      +o.again.map(n=>`<div class="task-row r-high"><button class="rm-btn" data-a="go:${n}">${n}</button><div class="task-info"><div class="ttl">إعادة مبيد</div><div class="sub">${esc(D.floors[FL[n]][0])}</div></div><div class="task-acts">${b('rdone:pest'+n,'✓ تم','p-ok')}</div></div>`).join('');
  }
  return html||`<div class="card" style="text-align:center"><p class="dim">لا توجد طلبات مفتوحة في هذا التصنيف.</p></div>`;
}

/* ===== الشاشات ===== */
const VIEW={
  round(){
    const n=P.cur,r=R(n),f=FL[n],p=prio(n),q=issues(n),tr=tryInfo(n),ps=pestStats(n),cf=roomConf(n),oReqs=openReqs(n);
    const fRooms=ORD.filter(x=>FL[x]===f),fIdx=fRooms.indexOf(n)+1;
    const fWait=fRooms.filter(x=>R(x).h==='wait');
    const dn=due().filter(v=>v.n in FL);
    const mine=['pest','clean'].map(k=>D.rev[k+n]).filter(v=>v&&v.due<=today());
    const lastUndo=undoS.at(-1);

    const fl=D.floors.map((x,i)=>{
      const a=ORD.filter(z=>FL[z]===i),v=a.filter(z=>R(z).v).length;
      const hasRed=a.some(z=>tryInfo(z).redDot||prio(z).tier==='crit');
      return`<button data-a="floor:${i}" class="fl-chip" aria-pressed="${i===f}">${hasRed?'<i class="crit-dot"></i>':''}${esc(x[0])} <b>${v}/${a.length}</b></button>`;
    }).join('');

    const tg=[];
    if(tr.pestRed)tg.push(['tonight',`● النقطة الحمراء: بق/كتمل (${ps.total})`]);
    else if(ps.active)tg.push([ps.total===LIMIT?'try-warn':'',`بق/كتمل: ${ps.total}`]);
    else if(ps.hist>0)tg.push([ps.hist>=LIMIT?'try-warn':'',`سجل بق: ${ps.hist}`]);

    if(tr.chRed)tg.push(['tonight',`● النقطة الحمراء: نظافة/سخان (${tr.chTotal})`]);
    else if(tr.curCH)tg.push([tr.chTotal===LIMIT?'try-warn':'',`${tr.curKind} (${tr.chTotal}/${LIMIT})`]);
    else if(tr.hist>0)tg.push([tr.hist>=LIMIT?'try-warn':'',`سجل نظافة/سخان: ${tr.hist}`]);

    if(q.tonight)tg.push(['tonight','الليلة: وسخة + مبيد']);
    if(r.s==='ok')tg.push(['',tr.hist===0&&tr.pm===0&&!cf.length&&tr.ok>0?`سليمة (×${tr.ok+1})`:'سليمة']);
    if(r.s==='lock')tg.push(['','مقفلة']);
    if(r.c?.includes(1)&&!q.tonight)tg.push(['','وسخة']);
    if(r.c?.includes(0))tg.push(['','عدم ترتيب']);
    if(r.cn)tg.push(['','ملاحظة']);
    if(r.h)tg.push([r.h==='returned'?'ret-tag':'',HEAT[r.h][1]]);
    if(oReqs.length)tg.push([oReqs.some(x=>x.pri==='crit')?'tonight':'',`${oReqs.length} طلب: ${[...new Set(oReqs.map(x=>REQ_TYPES[x.cat].ar))].slice(0,2).join(' + ')}`]);
    if(r.wn)tg.push(['','ملاحظة عامل']);

    const leftCount=ORD.filter(z=>!R(z).v).length,pace=paceLabel(leftCount);
    const animCls=animDir==='next'?'anim-next':animDir==='prev'?'anim-prev':'';animDir='';

    return`<div id="round">
      <div class="alerts-row">
        ${dn.length?`<div class="banner"><span>مراجعات مستحقة: ${dn.length}</span>${b('tab:rev','عرض')}</div>`:''}
        ${fWait.length?`<div class="banner heat"><span>سخانات ${esc(D.floors[f][0])}: ${fWait.length} معلّق</span>${b('floorheat','إدارة / ترجيع')}</div>`:''}
      </div>

      <section class="door-card" id="doorCard" data-mood="${p.tier}">
        <span class="swipe-hint r" id="hintR" aria-hidden="true"></span>
        <span class="swipe-hint l" id="hintL" aria-hidden="true"></span>

        <div class="door-top">
          <div class="scroll fl">${fl}</div>
          <div class="door-meta">
            <span>${fIdx}/${fRooms.length} • ${esc(D.floors[f][0])}${pace?' • '+pace:''}</span>
            ${tr.redDot?`<span class="prio-pill"><i class="rdot pulse"></i>النقطة الحمراء (${tr.maxCount})</span>`
              :(p.tier==='crit'?`<span class="prio-pill">${q.tonight?'عاجل الليلة':'طلب عاجل'}</span>`
              :(r.v&&leftCount?`<button class="pill-btn" data-a="nextfree">${ico('next','ic-sm')}أقرب متبقية</button>`:`<span>${leftCount?leftCount+' متبقية':'اكتملت'}</span>`))}
          </div>
        </div>

        <div class="plate">
          <button class="nav-arr" data-a="step:-1" aria-label="الغرفة السابقة">${ico('arrR')}<span>السابقة</span></button>
          <button class="num-wrap ${animCls}" id="plateNum" data-a="jump" aria-label="غرفة ${n}">
            <span class="num-txt">${n}</span>
            <span class="num-sub">${ico('search','ic-sm')} بحث • نظافة/سخان: ${tr.chTotal} • بق: ${ps.total}</span>
          </button>
          <button class="nav-arr" data-a="step:1" aria-label="الغرفة التالية">${ico('arrL')}<span>التالية</span></button>
        </div>

        <div class="door-bot">
          <div class="tags">${tg.map(t=>`<span class="tag-pill ${t[0]}">${esc(t[1])}</span>`).join('')||'<span class="tag-pill">لم تُسجّل</span>'}</div>
          ${ps.active?`<div class="pest-bar">
            <button data-a="pestbump:${n}" class="${ps.red?'is-red':''}">${ps.red?`● النقطة الحمراء (${ps.total}) • +1`:`+1 بق / كتمل (${ps.total})`}</button>
            <button data-a="donepest:${n}">✓ تم المبيد</button>
          </div>`:''}
          ${mine.map(v=>`<div class="rev-inline"><span>مراجعة ${v.k==='pest'?'بق/كتمل':'نظافة'}</span><span class="row" style="gap:5px">${b('rdone:'+v.k+n,'خلصت','p-ok')}${b('rmore:'+v.k+n,'باقي','p-crit')}</span></div>`).join('')}
        </div>
      </section>

      <div class="cells ${P.map?'map':'scroll'}" id="strip">${fRooms.map(cell).join('')}</div>

      <div class="acts">
        <button data-a="st:ok" class="big p-ok" aria-pressed="${r.s==='ok'}">${ico('ok','ic-lg')}سليمة</button>
        <button data-a="st:lock" class="big p-lock" aria-pressed="${r.s==='lock'}">${ico('lock','ic-lg')}مقفلة</button>
        <button data-a="sheet:clean" class="${tr.chRed||q.tonight?'p-crit':(r.c?.includes(1)||r.cn?'p-high':(r.c?.includes(0)?'p-med':''))}" aria-pressed="${dirty(r)}">${ico('clean')}نظافة</button>
        <button data-a="sheet:heat" class="${tr.chRed&&r.h==='wait'?'p-crit':(r.h==='wait'?'p-high':(r.h==='taken'?'p-ok':(r.h==='returned'?'p-ret':'')))}" aria-pressed="${!!r.h}">${ico('heat')}سخان</button>
        <button data-a="pest" class="${ps.red||q.tonight?'p-crit':(ps.active?'p-high':'')}" aria-pressed="${ps.active}">${ico('pest')}مبيد</button>
        <button data-a="sheet:reqs" class="${oReqs.some(x=>x.pri==='crit')?'p-crit':(oReqs.length?'p-high':'')}" aria-pressed="${oReqs.length>0}">${ico('plus')}طلبات${oReqs.length?`<i class="req-cnt">${oReqs.length}</i>`:''}</button>
        <button data-a="pin" class="sm" aria-pressed="${P.pin}">${ico('pin','ic-sm')}${P.pin?'مثبّت':'تلقائي'}</button>
        <button data-a="map" class="sm" aria-pressed="${P.map}">${ico('map','ic-sm')}الخريطة</button>
        <button data-a="sheet:notes" class="sm" aria-pressed="${!!(r.cn||r.wn)}">${ico('note','ic-sm')}ملاحظات</button>
        <button data-a="sheet:more" class="sm">${ico('more','ic-sm')}المزيد</button>
      </div>

      <div class="undo-bar" role="group" aria-label="الرجوع والإعادة">
        <button class="ub-main" data-a="undo"${undoS.length?'':' disabled'}>
          ${ico('undo','ic-sm')}
          <span class="ub-txt">${lastUndo?`رجوع<small>${esc(lastUndo.lbl)}</small>`:`لا توجد خطوة للرجوع`}</span>
        </button>
        <button class="ub-hist" data-a="sheet:undohist"${undoS.length?'':' disabled'} title="سجل الرجوع" aria-label="سجل الرجوع">${ico('clock','ic-sm')}<span>${undoS.length}</span></button>
        <button class="ub-redo" data-a="redo"${redoS.length?'':' disabled'} aria-label="إعادة">${ico('redo','ic-sm')}إعادة</button>
      </div>
    </div>`;
  },

  rev(){
    const one=v=>{
      const d=dayDiff(v.due,today()),days=v.k==='pest'?PEST_DAYS:D.cleanDays,tr=tryInfo(v.n),ps=pestStats(v.n);
      const isRed=v.k==='pest'?ps.red:tr.chRed;
      const cntTxt=v.k==='pest'?`بق/كتمل: ${ps.total}`:`نظافة/سخان: ${tr.chTotal}`;
      return`<div class="item">
        <div class="row"><b class="rm" style="${isRed?'color:var(--crit-bg)':''}">${v.n}</b><span class="dim">${esc(D.floors[FL[v.n]]?.[0]||'')}</span><span class="g ${d<=0||isRed?'late':'dim'}">${isRed?'● النقطة الحمراء • ':''}${d<0?'متأخرة '+(-d)+' ي':d===0?'اليوم':'بعد '+d+' ي • '+fmtDay(v.due)}</span><span class="${isRed?'late':'dim'}">${cntTxt}</span></div>
        <div class="row" style="margin-top:7px">${b('go:'+v.n,ico('door','ic-sm')+'فتح','ghost')}${b('rdone:'+v.k+v.n,'خلصت','g p-ok')}${b('rmore:'+v.k+v.n,`باقي (+${days} ي)`,'g '+(v.k==='pest'?'p-crit':'p-med'))}</div>
        <div class="row" style="margin-top:7px"><input type="text" data-rn="${v.k+v.n}" value="${esc(v.note)}" maxlength="300" placeholder="ملاحظة…" aria-label="ملاحظة مراجعة ${v.n}"></div>
      </div>`;
    };
    const list=(k,t,iconName)=>{
      const arr=revs(k),dueN=arr.filter(v=>v.due<=today()).length;
      return`<div class="card"><h2><span>${ico(iconName,'ic-sm')} ${t} (${arr.length})</span>${dueN?`<span class="late" style="font-size:12.5px">${dueN} مستحقة</span>`:''}</h2>${arr.map(one).join('')||'<p class="dim">لا توجد مراجعات.</p>'}</div>`;
    };
    return`<div class="wrap">${list('pest','مراجعة البق / الكتمل','pest')}${list('clean','مراجعة النظافة','clean')}
      <div class="card" style="margin-top:10px"><h2>مدة مراجعة النظافة</h2>
        <div class="seg">${[5,6].map(d=>`<button data-a="days:${d}" aria-pressed="${D.cleanDays===d}">${d} أيام</button>`).join('')}</div>
      </div></div>`;
  },

  rep(){
    const s=stats(),t=repText(),rows=[...D.hist,...(s.visited?[histRow()]:[])];
    const o=opsData(),bk=bossBuckets();
    const kpiRed=rep==='ops'?s.critReqs+s.pestRed:bk.crit.length;
    return`<div class="wrap">
      <div class="kpi-grid">
        <div class="kpi-card k-crit"><b>${kpiRed}</b><span>${rep==='ops'?'عاجل / حمراء':'● حمراء / الليلة'}</span></div>
        <div class="kpi-card"><b>${pcT(s.comp)}</b><span>الالتزام</span></div>
        <div class="kpi-card"><b>${s.visited}/${s.total}</b><span>التغطية</span></div>
        <div class="kpi-card k-ok"><b>${s.praise}</b><span>للشكر (سليمة)</span></div>
      </div>

      <div class="seg">
        <button data-a="rep:boss" aria-pressed="${rep==='boss'}">المدير (النظافة والسخان)</button>
        <button data-a="rep:ops" aria-pressed="${rep==='ops'}">الطلبات والعمّال${o.total?` (${o.total})`:''}</button>
      </div>

      ${rep==='ops'?`<div class="fchips" style="margin-top:8px">${[['all','الكل'],['worker','العامل (مبيد)'],['tech','الفني (صيانة)'],['sup','المشرف (تحويل)']].map(x=>`<button data-a="opsfilter:${x[0]}" aria-pressed="${(P.opsFilter||'all')===x[0]}">${x[1]}</button>`).join('')}</div>`:''}

      <div class="rep-bar">
        <span class="dim">${rep==='boss'?'الأولويات + المصادرة والترجيع + الشكر':(P.opsFilter==='worker'?'عربي + أردو للعامل':(P.opsFilter==='tech'?'بلاغات الفنيين بالأولوية والوقت':'تصفية الطلبات بالمسؤول'))}</span>
        <div class="seg" style="width:132px;padding:3px">
          <button data-a="repview:cards" style="min-height:30px;font-size:12px" aria-pressed="${P.repView!=='text'}">بطاقات</button>
          <button data-a="repview:text" style="min-height:30px;font-size:12px" aria-pressed="${P.repView==='text'}">نص</button>
        </div>
      </div>

      ${t?`<div class="share-strip">
        <a class="btn p-ok" id="wa" data-a="wa" target="_blank" rel="noopener">إرسال واتساب</a>
        <button data-a="copy" class="main">${ico('copy','ic-sm')}نسخ</button>
        <button data-a="share" class="ghost">${ico('share','ic-sm')}مشاركة</button>
      </div>`:''}

      ${P.repView==='text'
        ?(t?`<pre class="rep-box" id="out" dir="rtl" tabindex="0">${esc(t)}</pre>`:`<div class="card" style="text-align:center"><p class="dim">لا توجد طلبات حاليًا.</p></div>`)
        :(rep==='boss'?bossBoardHtml():opsBoardHtml())}

      <div class="card" style="margin-top:14px">
        <h2><span>الأداء</span>
          <div class="seg" style="width:144px;padding:3px"><button data-a="chartmode:comp" style="min-height:30px;font-size:12px" aria-pressed="${chartMode==='comp'}">الالتزام</button><button data-a="chartmode:cleanP" style="min-height:30px;font-size:12px" aria-pressed="${chartMode==='cleanP'}">النظافة</button></div>
        </h2>
        ${rows.length>1?`<svg id="chart" class="chart-svg" role="img" aria-label="تطور الأداء"></svg><p class="dim" id="tip">اضغط على نقطة للتفاصيل.</p>`:'<p class="dim">يظهر الرسم بعد جولتين.</p>'}
        ${rows.length?`<details><summary>السجل (${rows.length})</summary><table><thead><tr><th>الجولة</th><th>الالتزام</th><th>النظافة</th><th>معلّق</th><th>مسوّى</th></tr></thead><tbody>${rows.slice().reverse().map(h=>`<tr><td>${fmtTime(h[0])}</td><td>${pcT(h[8])}</td><td>${pcT(h[9])}</td><td>${h[5]}</td><td>${h[6]+h[7]}</td></tr>`).join('')}</tbody></table></details>`:''}
      </div>

      <div class="row" style="margin-top:14px">
        <button data-a="newround" class="g hot">إنهاء الجولة وبدء جديدة</button>
      </div>
    </div>`;
  },

  set(){
    const cList=confList(),takenN=cList.filter(c=>c.st!=='returned').length,retN=cList.filter(c=>c.st==='returned').length;
    return`<div class="wrap">
      <div class="card"><h2>المظهر</h2>
        <div class="theme-pill">${[['auto','تلقائي'],['light','فاتح'],['dark','داكن']].map(x=>`<button data-a="theme:${x[0]}" aria-pressed="${(P.theme||'auto')===x[0]}">${x[1]}</button>`).join('')}</div>
      </div>

      <div class="card" style="margin-top:10px"><h2>الأدوار والغرف (${ORD.length})</h2>
        <p class="dim">عدّل أي نطاق ليطابق الواقع (مثال: 201-219 أو 701-710، 715).</p>
        ${D.floors.map((f,i)=>`<div class="fr"><input type="text" data-f="${i}:0" value="${esc(f[0])}" maxlength="30" aria-label="اسم الدور"><input type="text" data-f="${i}:1" value="${esc(f[1])}" dir="ltr" maxlength="200" aria-label="غرف ${esc(f[0])}">${b('fdel:'+i,ico('trash','ic-sm'),'')}</div>`).join('')}
        <div class="row" style="margin-top:8px">${b('fadd','إضافة دور','g')}${b('confirmrooms',P.rooms?'معتمد':'اعتماد العدد','g'+(P.rooms?'':' main'))}</div>
      </div>

      <div class="card" style="margin-top:10px"><h2>اسم السكن</h2>
        <input type="text" data-s="site" value="${esc(D.site)}" maxlength="60" placeholder="الاسم بالعربي" aria-label="اسم السكن">
      </div>

      <div class="card" style="margin-top:10px"><h2>سجل المصادرة والترجيع (${cList.length})</h2>
        <p class="dim">${takenN} محفوظ بالمصادرة • ${retN} تم الترجيع. كل عملية تبقى محفوظة عبر الجولات.</p>
        <div class="row" style="margin-top:8px">
          ${b('sheet:conflog','عرض وإدارة السجل','g main')}
          ${cList.length?b('exportconfcsv',ico('dl','ic-sm')+'CSV السخانات','g'):''}
        </div>
      </div>

      <div class="card" style="margin-top:10px"><h2>درع العدالة</h2>
        <label class="chk"><input type="checkbox" id="shield" ${P.shield?'checked':''}><span>عدم خصم السخان من نسبة الالتزام عند وجود مبيد مفتوح</span></label>
      </div>

      <div class="card" style="margin-top:10px"><h2>النسخ الاحتياطي</h2>
        <p class="dim">${storeOk?'محفوظ محليًا على الجهاز. يُنصح بحفظ JSON دوريًا احتياطًا.':'المتصفح يمنع الحفظ المحلي — صدّر ملف JSON.'}</p>
        <div class="row" style="margin-top:8px">
          <button data-a="export" class="g">${ico('dl','ic-sm')}JSON</button>
          <button data-a="exportcsv" class="g">${ico('dl','ic-sm')}CSV</button>
          <label class="btn g" style="cursor:pointer">${ico('ul','ic-sm')}استرجاع<input type="file" id="file" accept=".json,application/json" style="position:absolute;opacity:0;width:1px;height:1px"></label>
        </div>
      </div>
    </div>`;
  }
};

function updateHeader(s,dn){
  const circ=91.1,off=circ-(circ*(s.cov/100));
  const rf=$('#ringFg');if(rf){rf.style.strokeDashoffset=off;rf.style.stroke=s.cov===100?'var(--ok-ink)':(s.red?'var(--hot)':'var(--accent)')}
  $('#ringPct').textContent=s.cov+'%';
  $('#cov').textContent=`${s.visited}/${s.total}${s.red?` • ● ${s.red}`:''}`;
  const ub=$('#undo');ub.disabled=!undoS.length;ub.innerHTML=ico('undo','ic-sm')+(undoS.length?`رجوع (${undoS.length})`:'رجوع');
  document.querySelector('[data-a=jump]').innerHTML=ico('search');
  $('#nav').innerHTML=[
    ['round','الجولة','door'],
    ['rev','المراجعات','clock'],
    ['rep','التقارير','chart'],
    ['set','الإعدادات','gear']
  ].map(t=>`<button data-a="tab:${t[0]}"${tab===t[0]?' aria-current="page"':''}>${ico(t[2])}${t[0]==='rev'&&dn?`<span class="badge">${dn}</span>`:''}<span>${t[1]}</span></button>`).join('');
}

function setWa(){
  const w=$('#wa');if(!w)return;
  const txt=repText(),u='https://wa.me/?text='+encodeURIComponent(txt);
  w.hidden=!txt||u.length>=12000;
  if(!w.hidden)w.href=u;
}

function render(){
  applyTheme();
  const v=$('#view'),y=v.scrollTop,same=v.dataset.t===tab;v.dataset.t=tab;
  v.innerHTML=ORD.length||tab==='set'?VIEW[tab]():`<div class="wrap"><div class="card"><p>أضف الأدوار من الإعدادات.</p></div></div>`;
  v.scrollTop=same?y:0;
  updateHeader(stats(),due().length);
  if(tab==='round'){
    for(const q of['#strip .cur','.fl [aria-pressed=true]']){
      const c=$(q);if(c){const p=c.parentElement,a=c.getBoundingClientRect(),z=p.getBoundingClientRect();p.scrollLeft+=a.left+a.width/2-z.left-z.width/2}
    }
  }
  if(tab==='rep'){setWa();drawChart()}
}

function drawChart(){
  const el=$('#chart');if(!el)return;
  const s=stats(),idx=chartMode==='cleanP'?9:8;
  const rows=[...D.hist,...(s.visited?[histRow()]:[])].filter(h=>h[idx]!=null).slice(-14);
  if(rows.length<2)return;
  const W=Math.max(el.clientWidth||300,260),H=156,padR=38,padL=14,top=12,bot=120;
  const x=i=>W-padR-i*(W-padR-padL)/(rows.length-1);
  const y=v=>top+(100-Math.max(0,Math.min(100,v)))*(bot-top)/100;
  const stroke=chartMode==='cleanP'?'var(--ok-ink)':'var(--accent)';
  let dLine=`M ${x(0).toFixed(1)} ${y(rows[0][idx]).toFixed(1)}`;
  for(let i=1;i<rows.length;i++){
    const mx=((x(i-1)+x(i))/2).toFixed(1);
    dLine+=` C ${mx} ${y(rows[i-1][idx]).toFixed(1)}, ${mx} ${y(rows[i][idx]).toFixed(1)}, ${x(i).toFixed(1)} ${y(rows[i][idx]).toFixed(1)}`;
  }
  const dArea=`${dLine} L ${x(rows.length-1).toFixed(1)} ${bot} L ${x(0).toFixed(1)} ${bot} Z`;
  el.setAttribute('viewBox',`0 0 ${W} ${H}`);
  el.innerHTML=`<defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${stroke}" stop-opacity=".28"/><stop offset="100%" stop-color="${stroke}" stop-opacity="0"/></linearGradient></defs>`
    +[0,50,100].map(v=>`<line x1="${padL}" x2="${W-padR+4}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" stroke-dasharray="${v===50?'4 4':''}"/><text x="${W-2}" y="${y(v)+4}" direction="ltr" text-anchor="end">${v}%</text>`).join('')
    +`<path d="${dArea}" fill="url(#cg)"/><path d="${dLine}" fill="none" stroke="${stroke}" stroke-width="2.5" stroke-linecap="round"/>`
    +rows.map((h,i)=>`<g data-tip="${i}" tabindex="0" role="button"><circle cx="${x(i)}" cy="${y(h[idx])}" r="18" fill="transparent"/><circle cx="${x(i)}" cy="${y(h[idx])}" r="${i===rows.length-1?6:4.2}" fill="${stroke}" stroke="var(--surface)" stroke-width="2"/></g>`).join('')
    +`<text x="${W-padR}" y="${H-5}" text-anchor="start">الأقدم</text><text x="${padL}" y="${H-5}" text-anchor="end">الأحدث</text>`;
  el.onpointerover=el.onclick=el.onfocusin=e=>{const g=e.target.closest('[data-tip]');if(g){const h=rows[g.dataset.tip];$('#tip').textContent=`${fmtTime(h[0])} • الالتزام ${pcT(h[8])} • النظافة ${pcT(h[9])}`}};
}

/* ===== بحث وخريطة الأولويات ===== */
function filterMatch(n){
  const r=R(n),p=prio(n),tr=tryInfo(n);
  if(jFilter==='red'&&!tr.redDot)return false;
  if(jFilter==='taken'&&r.h!=='taken'&&!roomActiveConf(n).length)return false;
  if(jFilter==='returned'&&r.h!=='returned'&&!roomReturnedConf(n).length)return false;
  if(jFilter==='reqs'&&!openReqs(n).length)return false;
  if(jFilter==='praise'&&!isPraiseRoom(n))return false;
  if(jFilter==='high'&&p.tier!=='high')return false;
  if(jFilter==='todo'&&r.v)return false;
  if(jFilter==='lock'&&p.tier!=='lock')return false;
  if(jQuery){
    const q=latin(jQuery).trim().toLowerCase();
    const reqNotes=allReqs(n).map(x=>REQ_TYPES[x.cat].ar+' '+x.note).join(' ');
    if(![n,D.floors[FL[n]][0],r.cn||'',r.wn||'',reqNotes].join(' ').toLowerCase().includes(q))return false;
  }
  return true;
}
function jumpResultsHtml(){
  return D.floors.map((f,i)=>{
    const all=ORD.filter(n=>FL[n]===i),vis=all.filter(filterMatch);
    if(!vis.length)return'';
    const pct=all.length?Math.round(all.filter(n=>R(n).v).length/all.length*100):0;
    return`<div style="margin-top:10px"><div class="row" style="justify-content:space-between"><b>${esc(f[0])}</b><span class="dim">${vis.length} • ${pct}%</span></div><div class="fl-progress"><i style="width:${pct}%"></i></div><div class="cells map full">${vis.map(cell).join('')}</div></div>`;
  }).filter(Boolean).join('')||'<p class="dim" style="text-align:center;padding:18px 0">لا توجد غرف مطابقة.</p>';
}

/* ===== النوافذ السفلية ===== */
const SHEET={
  clean:n=>{
    const r=R(n),hasMess=!!r.c?.includes(0),hasDirty=!!r.c?.includes(1),hasPest=pestOpen(n),tr=tryInfo(n);
    const willTonight=hasPest&&(hasDirty||!!r.cn);
    const lt=P.lastCleanTags||[],same=lt.length&&JSON.stringify([...(r.c||[])].sort())===JSON.stringify([...lt].sort());
    const nextN=(tr.hist||0)+1;
    return`<div class="grab"></div><h2>نظافة ${n} <span class="dim" style="font-size:13px">(مرة رقم ${tr.curCH?tr.chTotal:nextN})</span></h2>
      ${nextN>LIMIT&&!tr.curCH||tr.chRed?`<div class="banner crit" style="margin-bottom:8px"><span>● تتجاوز 3 مرات ← تدخل النقطة الحمراء</span></div>`:(willTonight?`<div class="banner crit" style="margin-bottom:8px"><span>عاجل الليلة: وسخة + مبيد</span></div>`:(hasPest?`<div class="banner heat" style="margin-bottom:8px"><span>اختيار «وسخة» يرفعها لأولوية الليلة</span></div>`:''))}
      ${lt.length&&!same?`<button data-a="applylast" class="ghost" style="width:100%;font-size:13px;min-height:38px">${ico('copy','ic-sm')}مثل السابقة (${lt.map(i=>TAGS[i][0]).join(' + ')})</button>`:''}
      <div class="clean-opts">
        <button data-a="tag:0" class="opt-mess" aria-pressed="${hasMess}">عدم ترتيب<small>بسيطة</small></button>
        <button data-a="tag:1" class="opt-dirty ${hasPest||nextN>LIMIT?'is-crit':''}" aria-pressed="${hasDirty}">وسخة<small>${hasPest?'الليلة (مع مبيد)':'عالية'}</small></button>
      </div>
      <div class="row">${dirty(r)?b('clearclean','مسح','ghost'):''}${b('cleannote',ico('note','ic-sm')+'ملاحظة','g')}${b('cleanok',P.pin?'تم':'تم، التالية','g main')}</div>`;
  },
  heat:n=>{
    const tr=tryInfo(n),nextN=tr.curCH?tr.chTotal:tr.hist+1,cf=roomConf(n);
    const activeCf=cf.filter(c=>c.st!=='returned').length,retCf=cf.filter(c=>c.st==='returned').length;
    return`<div class="grab"></div><h2>سخان ${n} <span class="dim" style="font-size:13px">(${nextN>LIMIT?'● النقطة الحمراء':`مرة رقم ${nextN}`})</span></h2>
      <div class="stack">${Object.entries(HEAT).map(([k,h])=>b('heat:'+k,h[0]+' '+h[1],R(n).h===k?'main':(k==='taken'?'p-ok':(k==='returned'?'p-ret':(k==='wait'&&nextN>LIMIT?'p-crit':'p-high'))),R(n).h===k)).join('')}</div>
      <p class="dim" style="margin-top:8px">${R(n).ht?`رُصد ${fmtTime(R(n).ht)} • `:''}«تم الترجيع» يعني إرجاع السخان المصادَر لصاحبه (غير زر «رجوع» الأزرق).</p>
      ${cf.length?`<div class="meta-strip" style="margin-top:6px"><span>محفوظ مصادَر: ${activeCf} • تم الترجيع: ${retCf}</span><button data-a="sheet:conflog" class="ghost" style="min-height:28px;padding:1px 9px;font-size:12px">فتح السجل</button></div>`:''}`;
  },
  reqs:n=>{
    const list=allReqs(n),curType=REQ_TYPES[draftReq.cat]||REQ_TYPES.plumb;
    const reqsHtml=list.length?`<div class="req-list">${list.map(q=>{
      const rt=REQ_TYPES[q.cat];
      return`<div class="req-card rp-${q.pri} st-${q.st}">
        <div class="rq-top">
          <div class="rq-title">${ico(rt.ic,'ic-sm')} ${esc(rt.ar)}${q.note?' — '+esc(q.note):''}</div>
          <button data-a="reqdel:${n}:${q.id}" class="ghost" style="min-width:30px;min-height:30px;padding:0;border-radius:8px" aria-label="حذف">${ico('x','ic-sm')}</button>
        </div>
        <div class="rq-meta">${REQ_PRI[q.pri][0]} • ${REQ_TO[q.to][0]} • ${REQ_ST[q.st][0]} • ${fmtClock(q.t)}${q.dt&&q.st==='done'?` ← تم ${fmtClock(q.dt)}`:''}</div>
        <div class="rq-acts">
          ${q.st!=='open'?b(`reqst:${n}:${q.id}:open`,'إعادة فتح','ghost'):''}
          ${q.st==='open'?b(`reqst:${n}:${q.id}:prog`,'قيد التنفيذ','p-med'):''}
          ${q.st!=='done'?b(`reqst:${n}:${q.id}:done`,'✓ تم','p-ok'):''}
        </div>
      </div>`;
    }).join('')}</div>`:'';

    return`<div class="grab"></div><h2>طلبات غرفة ${n} ${list.length?`<span class="dim" style="font-size:13px">(${list.filter(q=>q.st!=='done').length} مفتوح)</span>`:''}</h2>
      ${reqsHtml}
      <div class="card" style="background:var(--surface2);border:0;padding:11px">
        <div style="font-size:13.5px;font-weight:700;margin-bottom:4px">إضافة طلب جديد</div>
        <div class="cat-strip">${Object.entries(REQ_TYPES).map(([k,v])=>`<button data-a="rcat:${k}" aria-pressed="${draftReq.cat===k}">${ico(v.ic,'ic-sm')}${v.ar}</button>`).join('')}</div>
        <div class="preset-row">${curType.presets.map(pr=>`<button data-a="rpre:${esc(pr)}" aria-pressed="${draftReq.note===pr}">${esc(pr)}</button>`).join('')}</div>
        <input type="text" id="reqNote" value="${esc(draftReq.note)}" maxlength="200" placeholder="وصف مختصر (يدعم مايك الإملاء)…" aria-label="وصف الطلب">
        <div class="row" style="margin-top:8px;display:grid;grid-template-columns:1fr 1fr;gap:7px">
          <div class="mini-seg">${Object.entries(REQ_PRI).map(([k,v])=>`<button data-a="rpri:${k}" aria-pressed="${draftReq.pri===k}">${v[0]}</button>`).join('')}</div>
          <div class="mini-seg">${Object.entries(REQ_TO).map(([k,v])=>`<button data-a="rto:${k}" aria-pressed="${draftReq.to===k}">${v[0]}</button>`).join('')}</div>
        </div>
        <div class="row" style="margin-top:9px">
          ${b(`reqadd:${n}`,ico('plus','ic-sm')+'إضافة للغرفة','g main')}
          ${b('reqdone',P.pin?'تم':'تم، التالية','ghost')}
        </div>
      </div>`;
  },
  conflog:()=>{
    const all=confList();
    const list=all.filter(c=>confFilter==='all'||(confFilter==='returned'?c.st==='returned':c.st!=='returned'));
    const takenN=all.filter(c=>c.st!=='returned').length,retN=all.filter(c=>c.st==='returned').length;
    return`<div class="grab"></div><h2>سجل المصادرة والترجيع (${all.length})</h2>
      <div class="mini-seg" style="margin-bottom:8px">
        <button data-a="cfilter:all" aria-pressed="${confFilter==='all'}">الكل (${all.length})</button>
        <button data-a="cfilter:taken" aria-pressed="${confFilter==='taken'}">مصادَر (${takenN})</button>
        <button data-a="cfilter:returned" aria-pressed="${confFilter==='returned'}">مرجّع (${retN})</button>
      </div>
      ${all.length?`<div class="row" style="margin-bottom:8px">
        ${b('copyconf',ico('copy','ic-sm')+'نسخ لواتساب','g main')}
        ${b('exportconfcsv',ico('dl','ic-sm')+'CSV','ghost')}
      </div>
      <div class="conf-list">${list.length?list.map(c=>`<div class="conf-item${c.st==='returned'?' is-ret':''}">
        <div class="row" style="justify-content:space-between">
          <div class="row" style="gap:7px">
            <button data-a="go:${c.n}" class="${c.st==='returned'?'p-ret':'p-high'}" style="min-height:34px;padding:2px 10px;font-size:15px;font-weight:700">${c.n}</button>
            <div>
              <div style="font-size:13px;font-weight:700">${esc(c.f||'')} • ${c.st==='returned'?'تم الترجيع':'محفوظ (مصادَر)'}</div>
              <div class="dim" style="font-size:11.5px">مصادرة: ${fmtTime(c.t)}${c.retAt?` • ترجيع: ${fmtTime(c.retAt)}`:''}</div>
            </div>
          </div>
          <div class="row" style="gap:4px">
            ${c.st==='returned'?b(`unretconf:${c.id}`,'إعادة لمصادَر','ghost'):b(`retconf:${c.id}`,'↩️ تم الترجيع','p-ret')}
            ${b(`delconf:${c.id}`,ico('trash','ic-sm'),'ghost')}
          </div>
        </div>
        <input type="text" data-cnote="${c.id}" value="${esc(c.st==='returned'?c.retNote:c.note)}" maxlength="200" placeholder="${c.st==='returned'?'ملاحظة الترجيع (مثل: تعهد / إخلاء)…':'ملاحظة المصادرة (مثل: نوع السخان)…'}" aria-label="ملاحظة ${c.n}">
      </div>`).join(''):'<p class="dim" style="text-align:center;padding:12px 0">لا توجد سجلات في هذا التصنيف.</p>'}</div>
      <div class="stack">${b('clearconf',ico('trash','ic-sm')+'مسح السجل بالكامل','ghost')}${b('close','إغلاق')}</div>`
      :`<p class="dim">لا توجد سخانات مسجّلة بعد.</p><div class="stack">${b('close','إغلاق')}</div>`}`;
  },
  undohist:()=>{
    if(!undoS.length)return`<div class="grab"></div><h2>سجل الرجوع</h2><p class="dim">لا توجد خطوات محفوظة.</p><div class="stack">${b('close','إغلاق')}</div>`;
    const list=undoS.map((u,i)=>({u,steps:undoS.length-i})).reverse();
    return`<div class="grab"></div><h2>سجل الرجوع (${undoS.length})</h2>
      <p class="dim" style="margin-bottom:8px">اضغط على أي خطوة للرجوع لما قبلها فورًا</p>
      <div class="uh-list">${list.map(x=>`<button class="uh-row${x.steps===1?' is-top':''}" data-a="undoto:${x.steps}"><span>${esc(x.u.lbl||'تعديل')}</span><small>${x.u.t?fmtClock(x.u.t)+' • ':''}${x.steps===1?'الأخيرة':`رجوع ${x.steps}`}</small></button>`).join('')}</div>
      <div class="stack">${redoS.length?b('redo',ico('redo','ic-sm')+'إعادة آخر خطوة','ghost'):''}${b('close','إغلاق')}</div>`;
  },
  floorheat:()=>{
    const f=FL[P.cur],list=ORD.filter(q=>FL[q]===f&&R(q).h==='wait');
    return`<div class="grab"></div><h2>سخانات ${esc(D.floors[f][0])} (${list.length})</h2>
      ${list.length?list.map(n=>`<div class="item"><div class="row"><b class="rm">${n}</b><span class="dim g">${fmtTime(R(n).ht)}</span>${b('hq:taken:'+n,'تم المصادرة','p-ok')}${b('hq:basket:'+n,'بالسبت','p-med')}${b('hq:returned:'+n,'تم الترجيع','p-ret')}</div></div>`).join(''):'<p class="dim">تمت التسوية.</p>'}
      <div class="stack">${b('close','إغلاق')}</div>`;
  },
  notes:n=>`<div class="grab"></div><h2>ملاحظات ${n}</h2>
    ${[['cn','نظافة (للمدير)'],['wn','للعامل (ملاحظة عامة)']].map(x=>`<p style="margin-top:9px"><label for="n-${x[0]}" style="font-size:13.5px;font-weight:600">${x[1]}</label><textarea id="n-${x[0]}" data-n="${x[0]}" maxlength="300">${esc(R(n)[x[0]])}</textarea></p>`).join('')}
    <p class="dim">أي رقم من 9 خانات فأكثر يُحجب تلقائيًا.</p>
    <div class="stack">${b('close','تم','main')}</div>`,
  more:n=>{
    const tr=tryInfo(n),rec=tr.rec,ps=pestStats(n),cf=roomConf(n);
    const activeCf=cf.filter(c=>c.st!=='returned').length,retCf=cf.filter(c=>c.st==='returned').length;
    return`<div class="grab"></div><h2>غرفة ${n}</h2>
      <div class="card" style="margin-bottom:10px;background:var(--surface2);border:0">
        <div class="step-row">
          <div><b>سجل نظافة / سخان</b><div class="dim">الإجمالي الحالي: ${tr.chTotal}${tr.chRed?' (● النقطة الحمراء)':''}</div></div>
          <div class="stepper">${b(`adjt:${n}:-1`,'−')}<b aria-label="العدد">${rec.t||0}</b>${b(`adjt:${n}:1`,'+')}</div>
        </div>
        <div class="step-row">
          <div><b>سجل بق / كتمل</b><div class="dim">الإجمالي الحالي: ${ps.total}${ps.red?' (● النقطة الحمراء)':''}</div></div>
          <div class="stepper">${b(`adjpm:${n}:-1`,'−')}<b aria-label="العدد">${rec.pm||0}</b>${b(`adjpm:${n}:1`,'+')}</div>
        </div>
        <div class="step-row">
          <div><b>السخانات (مصادرة / ترجيع)</b><div class="dim">محفوظ: ${activeCf} • مرجّع: ${retCf}</div></div>
          ${b('sheet:conflog','السجل','ghost')}
        </div>
        ${rec.t||rec.pm?`<div style="margin-top:8px">${b('resettry:'+n,'تصفير عدّادات المحاولات','ghost')}</div>`:''}
      </div>
      <div class="stack">${b('wipe',ico('trash','ic-sm')+'مسح تسجيل الجولة الحالية','ghost')}${b('close','تم','main')}</div>`;
  },
  jump:()=>`<div class="grab"></div><h2>خريطة الأولويات</h2>
    <input type="search" id="jsearch" value="${esc(jQuery)}" placeholder="رقم غرفة أو عطل أو ملاحظة…" aria-label="بحث" autocomplete="off">
    <div class="fchips">${[['all','الكل'],['red','● النقطة الحمراء'],['reqs','عليها طلبات'],['taken','مصادَر'],['returned','تم الترجيع'],['praise','للشكر (سليمة)'],['high','عالية'],['todo','متبقية'],['lock','مقفلة']].map(x=>`<button data-a="jfilter:${x[0]}" aria-pressed="${jFilter===x[0]}">${x[1]}</button>`).join('')}</div>
    <div class="legend"><span><i class="l-crit"></i>النقطة الحمراء (&gt;3)/عاجل</span><span><i class="l-high"></i>عالية</span><span><i class="l-med"></i>بسيطة</span><span><i class="l-ok"></i>سليمة (★)</span><span><i class="l-lock"></i>مقفلة</span></div>
    <div id="jresults">${jumpResultsHtml()}</div>
    <div class="stack">${b('close','إغلاق')}</div>`,
  ask:()=>`<div class="grab"></div><h2>${esc(sheet.title)}</h2>${sheet.html}<div class="stack">${sheet.btns.map((x,i)=>b('ans:'+i,x[0],x[2]||'')).join('')}</div>`
};

let noteSnap=false;
function open(t,x){
  if(t==='jump'){jQuery='';jFilter='all'}
  if(t==='reqs'){draftReq={cat:draftReq.cat||'plumb',pri:'high',to:REQ_TYPES[draftReq.cat||'plumb'].to,note:''}}
  sheet={t,...x};noteSnap=false;
  const d=$('#dlg');d.innerHTML=SHEET[t](sheet.n||P.cur);if(!d.open)d.showModal();
  if(t==='jump')setTimeout(()=>{const s=$('#jsearch');if(s)s.focus()},110);
}
const redraw=()=>{if(sheet)$('#dlg').innerHTML=SHEET[sheet.t](sheet.n||P.cur)};
const close=()=>$('#dlg').close();
const ask=(title,html,btns)=>open('ask',{title,html,btns});
$('#dlg').addEventListener('close',()=>{
  if(noteSnap){
    const r=D.round.rooms[P.cur];
    if(r){for(const k of['cn','wn'])if(r[k])r[k]=noIds(r[k].trim());if(r.cn)delete r.s}
    tidy(P.cur);syncReview('clean',P.cur,dirty(R(P.cur)));save();
  }
  noteSnap=false;sheet=null;render();
});
$('#dlg').addEventListener('click',e=>{if(e.target===e.currentTarget)close()});

async function copy(t){
  try{await navigator.clipboard.writeText(t);return true}catch{}
  const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.append(a);a.select();
  let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok;
}
function dlFile(name,content,type){
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5e3);
}
function compare(d){
  impD=d;
  const c=x=>{const o=D,p=[...ORD],q=FL;D=x;index();const s=stats(),n=revs().length,m=ORD.length;D=o;ORD=p;FL=q;return[fmtTime(x.round.t),m,s.visited,s.wait,(x.conf||[]).length,s.openReqs,n]};
  const keep=P.cur,a=c(D),z=c(d);P.cur=keep;
  ask('استبدال بيانات الجهاز؟',`<table><thead><tr><th></th><th>الحالي</th><th>الملف</th></tr></thead><tbody>${['بداية الجولة','الغرف','زيارات','سخان معلّق','سجل السخانات','طلبات مفتوحة','مراجعات'].map((l,i)=>`<tr><td>${l}</td><td>${a[i]}</td><td>${z[i]}</td></tr>`).join('')}</tbody></table>`,[
    ['استبدال',()=>{snap('استرجاع ملف');D=impD;index();resume();P.rooms=true;save();toast('تم الاسترجاع',true)},'hot'],
    ['إلغاء',()=>{}]
  ]);
}

/* ===== السحب للتنقل ===== */
let sw=null;
document.addEventListener('pointerdown',e=>{
  const card=e.target.closest('#doorCard');if(!card||e.button!==0)return;
  if(e.target.closest('button')&&!e.target.closest('#plateNum'))return;
  sw={x0:e.clientX,y0:e.clientY,dx:0,active:false};
});
document.addEventListener('pointermove',e=>{
  if(!sw)return;
  const dx=e.clientX-sw.x0,dy=e.clientY-sw.y0;
  if(!sw.active){
    if(Math.abs(dx)>12&&Math.abs(dx)>Math.abs(dy)*1.2)sw.active=true;
    else if(Math.abs(dy)>18){sw=null;return}
    else return;
  }
  sw.dx=dx;
  const plate=$('#plateNum');if(plate){plate.style.transition='none';plate.style.transform=`translateX(${dx*0.52}px) rotate(${dx*0.012}deg)`}
  const idx=ORD.indexOf(P.cur),hr=$('#hintR'),hl=$('#hintL');
  const pct=Math.min(1,Math.max(0,(Math.abs(dx)-18)/65));
  if(hr){hr.textContent=`${ORD[(idx-1+ORD.length)%ORD.length]} →`;hr.style.opacity=dx<-18?pct:0}
  if(hl){hl.textContent=`← ${ORD[(idx+1)%ORD.length]}`;hl.style.opacity=dx>18?pct:0}
});
function endSwipe(){
  if(!sw)return;
  const{active,dx}=sw;sw=null;
  const plate=$('#plateNum'),hr=$('#hintR'),hl=$('#hintL');
  if(hr)hr.style.opacity=0;if(hl)hl.style.opacity=