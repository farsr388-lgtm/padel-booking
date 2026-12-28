
‏import streamlit as st
‏import streamlit.components.v1 as components

‏st.set_page_config(
‏    page_title="جولات السكن",
‏    page_icon="🚪",
‏    layout="wide",
‏    initial_sidebar_state="collapsed",
)

‏st.markdown(
    """
‏<style>
‏#MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stHeader"] {display: none !important;}
‏.block-container {padding: 0 !important; margin: 0 !important; max-width: 100% !important;}
‏[data-testid="stAppViewContainer"], .stApp {background: #071011 !important; overflow: hidden !important;}
‏@media (prefers-color-scheme: light) {
‏  [data-testid="stAppViewContainer"], .stApp {background: #f2f5f4 !important;}
}
‏iframe {
‏  position: fixed !important;
‏  inset: 0 !important;
‏  width: 100vw !important;
‏  height: 100vh !important;
‏  height: 100dvh !important;
‏  border: 0 !important;
‏  z-index: 99999 !important;
}
‏</style>
""",
‏    unsafe_allow_html=True,
)

‏HTML = r'''
‏<!DOCTYPE html>
‏<html lang="ar" dir="rtl">
‏<head>
‏<meta charset="utf-8">
‏<title>جولات السكن</title>
‏<meta name="description" content="أداة جولات السكن السريعة للموبايل: الأدوار 200-700، فصل مخالفات النظافة عن السخان، مصادرة وترجيع السخانات، وتقارير واتساب للمدير والعامل.">
‏<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
‏<meta name="apple-mobile-web-app-capable" content="yes">
‏<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
‏<meta name="mobile-web-app-capable" content="yes">
‏<meta name="apple-mobile-web-app-title" content="جولات السكن">
‏<meta name="theme-color" id="themeMeta" content="#0f5054">
‏<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 128 128'%3E%3Crect width='128' height='128' rx='30' fill='%230c4548'/%3E%3Crect x='34' y='22' width='60' height='84' rx='12' fill='none' stroke='%23ffffff' stroke-width='8'/%3E%3Ccircle cx='78' cy='66' r='5.5' fill='%23ff8259'/%3E%3Cpath d='M48 48h32M48 64h16' stroke='%23ffffff' stroke-width='6' stroke-linecap='round' opacity='.75'/%3E%3C/svg%3E">
‏<link rel="apple-touch-icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 180 180'%3E%3Crect width='180' height='180' rx='40' fill='%230c4548'/%3E%3Crect x='48' y='30' width='84' height='120' rx='16' fill='none' stroke='%23ffffff' stroke-width='10'/%3E%3Ccircle cx='110' cy='92' r='7.5' fill='%23ff8259'/%3E%3Cpath d='M68 66h44M68 88h22' stroke='%23ffffff' stroke-width='8' stroke-linecap='round' opacity='.8'/%3E%3C/svg%3E">
‏<link rel="preconnect" href="https://fonts.googleapis.com">
‏<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap">
‏<style>
‏:root{
‏  color-scheme:light dark;
‏  --spring:cubic-bezier(.22,1,.36,1);
‏  --ease:cubic-bezier(.4,0,.2,1);

‏  --bg:#f2f5f4;--surface:#ffffff;--surface2:#e7edeb;--glass:rgba(255,255,255,.80);
‏  --ink:#0d2325;--dim:#546e70;--line:rgba(13,35,37,.10);--line-strong:rgba(13,35,37,.18);
‏  --shadow:0 10px 30px rgba(10,36,38,.09),0 1px 3px rgba(10,36,38,.05);
‏  --shadow-lg:0 20px 52px rgba(8,28,30,.22);

  /* أولويات الغرف */
‏  --door-a:#0f5054;--door-b:#072a2d;--door-glow:rgba(76,214,205,.24);
‏  --ok-bg:#d1fadf;--ok-ink:#05603a;--ok-bd:#6ce9a6;--ok-door-a:#0e6e48;--ok-door-b:#063925;--ok-glow:rgba(82,228,175,.30);
‏  --lock-bg:#e4e9ec;--lock-ink:#475467;--lock-bd:#98a2b3;--lock-door-a:#40515e;--lock-door-b:#232e36;--lock-glow:rgba(180,196,208,.18);
‏  --med-bg:#fef0c7;--med-ink:#7a4f01;--med-bd:#fec84b;--med-door-a:#9a6b06;--med-door-b:#503603;--med-glow:rgba(254,200,75,.34);
‏  --high-bg:#ffead5;--high-ink:#9c2a10;--high-bd:#fd853a;--high-door-a:#b54708;--high-door-b:#5c2004;--high-glow:rgba(253,133,58,.36);
‏  --crit-bg:#d92d20;--crit-ink:#ffffff;--crit-bd:#912018;--crit-door-a:#c02318;--crit-door-b:#570c07;--crit-glow:rgba(255,107,94,.42);

  /* ترجيع السخان (تركوازي) منفصل عن التراجع (أزرق) */
‏  --ret-bg:#d9f5f3;--ret-ink:#0b5652;--ret-bd:#5fc7c0;
‏  --undo:#1d4ed8;--onundo:#ffffff;

‏  --accent:#0f5054;--onaccent:#fff;--hot:#d92d20;--onhot:#fff;
‏  --radius:16px;--radius-sm:12px;--radius-pill:999px;
‏  --nav-h:68px;
}
‏@media(prefers-color-scheme:dark){
‏  :root:not([data-theme=light]){
‏    --bg:#071011;--surface:#0f1d1f;--surface2:#172a2d;--glass:rgba(15,29,31,.82);
‏    --ink:#ebf5f3;--dim:#8ea8aa;--line:rgba(235,245,243,.10);--line-strong:rgba(235,245,243,.20);
‏    --shadow:0 12px 34px rgba(0,0,0,.42),0 1px 0 rgba(255,255,255,.04) inset;
‏    --shadow-lg:0 24px 64px rgba(0,0,0,.62);
‏    --ok-bg:#0d3b29;--ok-ink:#7ee7bc;--ok-bd:#1f7a55;
‏    --lock-bg:#1e2c33;--lock-ink:#b4c6d0;--lock-bd:#4b606b;
‏    --med-bg:#473307;--med-ink:#ffd570;--med-bd:#9c700c;
‏    --high-bg:#552309;--high-ink:#feb273;--high-bd:#b84c0c;
‏    --crit-bg:#d92d20;--crit-ink:#ffffff;--crit-bd:#ff8a80;
‏    --ret-bg:#113d3b;--ret-ink:#7ee6de;--ret-bd:#2a8580;
‏    --undo:#2563eb;--onundo:#ffffff;
‏    --accent:#1a7a7e;--hot:#ff5a4e;--onhot:#fff;
  }
}
‏:root[data-theme=dark]{
‏  color-scheme:dark;
‏  --bg:#071011;--surface:#0f1d1f;--surface2:#172a2d;--glass:rgba(15,29,31,.82);
‏  --ink:#ebf5f3;--dim:#8ea8aa;--line:rgba(235,245,243,.10);--line-strong:rgba(235,245,243,.20);
‏  --shadow:0 12px 34px rgba(0,0,0,.42),0 1px 0 rgba(255,255,255,.04) inset;
‏  --shadow-lg:0 24px 64px rgba(0,0,0,.62);
‏  --ok-bg:#0d3b29;--ok-ink:#7ee7bc;--ok-bd:#1f7a55;
‏  --lock-bg:#1e2c33;--lock-ink:#b4c6d0;--lock-bd:#4b606b;
‏  --med-bg:#473307;--med-ink:#ffd570;--med-bd:#9c700c;
‏  --high-bg:#552309;--high-ink:#feb273;--high-bd:#b84c0c;
‏  --crit-bg:#d92d20;--crit-ink:#ffffff;--crit-bd:#ff8a80;
‏  --ret-bg:#113d3b;--ret-ink:#7ee6de;--ret-bd:#2a8580;
‏  --undo:#2563eb;--onundo:#ffffff;
‏  --accent:#1a7a7e;--hot:#ff5a4e;--onhot:#fff;
}
‏:root[data-theme=light]{color-scheme:light}

‏*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
‏[hidden]{display:none!important}
‏html,body{height:100%;margin:0;padding:0;background:var(--bg);color:var(--ink)}
‏body{
‏  height:100dvh;display:flex;flex-direction:column;overflow:hidden;
‏  font:15.5px/1.5 "IBM Plex Sans Arabic",-apple-system,BlinkMacSystemFont,"SF Pro Arabic","Segoe UI",Tahoma,sans-serif;
‏  text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased;
}
‏button,input,textarea,select{font:inherit;color:inherit}
‏svg.ic{width:19px;height:19px;flex:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;fill:none}
‏svg.ic-sm{width:16px;height:16px}
‏svg.ic-lg{width:23px;height:23px}

‏button,.btn{
‏  min-height:46px;border:0;border-radius:var(--radius-sm);
‏  background:var(--surface2);color:var(--ink);
‏  padding:8px 13px;cursor:pointer;font-weight:600;
‏  touch-action:manipulation;text-decoration:none;
‏  display:inline-flex;align-items:center;justify-content:center;gap:7px;text-align:center;
‏  transition:transform .16s var(--spring),background .22s var(--ease),opacity .18s var(--ease),box-shadow .22s var(--ease);
}
‏button:active,.btn:active{transform:scale(.955)}
‏button:disabled,.btn[aria-disabled=true]{opacity:.42;pointer-events:none}
‏:focus-visible{outline:2.5px solid var(--undo);outline-offset:2px}
‏.main{background:var(--accent);color:var(--onaccent);box-shadow:0 6px 18px rgba(15,80,84,.24)}
‏.hot{background:var(--hot);color:var(--onhot);box-shadow:0 6px 18px rgba(217,45,32,.26)}
‏.ghost{background:transparent;border:1px solid var(--line-strong)}

‏input[type=text],input[type=search],textarea{
‏  width:100%;min-height:46px;border:1px solid var(--line-strong);
‏  border-radius:var(--radius-sm);background:var(--surface);
‏  padding:9px 13px;font-size:16px;outline:none;
‏  transition:border-color .18s var(--ease),box-shadow .18s var(--ease);
}
‏input:focus,textarea:focus{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 18%,transparent)}
‏textarea{min-height:88px;resize:vertical;line-height:1.6}

‏.topbar{
‏  position:relative;z-index:20;
‏  display:flex;align-items:center;gap:8px;
‏  padding:calc(env(safe-area-inset-top,0px) + 8px) 14px 8px;
‏  background:var(--glass);
‏  backdrop-filter:blur(22px) saturate(170%);-webkit-backdrop-filter:blur(22px) saturate(170%);
‏  border-bottom:1px solid var(--line);
}
‏.brand{display:flex;align-items:center;gap:10px;flex:1;min-width:0}
‏.ring-wrap{position:relative;width:36px;height:36px;flex:none;display:grid;place-items:center}
‏.ring-wrap svg{width:36px;height:36px;transform:rotate(-90deg)}
‏.ring-bg{fill:none;stroke:var(--line-strong);stroke-width:3.4}
‏.ring-fg{fill:none;stroke:var(--accent);stroke-width:3.4;stroke-linecap:round;transition:stroke-dashoffset .5s var(--spring),stroke .3s var(--ease)}
‏.ring-txt{position:absolute;font-size:10px;font-weight:700;font-variant-numeric:tabular-nums;color:var(--ink)}
‏.brand-txt{display:flex;flex-direction:column;min-width:0;line-height:1.2}
‏.brand-txt h1{margin:0;font-size:16px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
‏.brand-txt span{font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
‏.icon-btn{min-width:40px;min-height:40px;padding:0;border-radius:50%;background:var(--surface2);color:var(--ink)}
‏.top-undo{min-height:40px;padding:0 13px;border-radius:var(--radius-pill);font-size:13.5px;font-weight:700}
‏.top-undo:not(:disabled){background:var(--undo);color:var(--onundo);box-shadow:0 4px 12px rgba(29,78,216,.30)}

‏main{flex:1;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;position:relative}
‏.wrap{max-width:680px;margin:0 auto;padding:12px 16px calc(var(--nav-h) + env(safe-area-inset-bottom,0px) + 26px)}
‏h2{font-size:16.5px;font-weight:700;margin:18px 0 9px;display:flex;align-items:center;justify-content:space-between;gap:8px}
‏h2:first-child{margin-top:2px}
‏p{margin:6px 0}.dim{color:var(--dim);font-size:13px}
‏.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.row>.g{flex:1}
‏.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px;box-shadow:var(--shadow)}
‏.card+.card{margin-top:10px}
‏.banner{
‏  display:flex;gap:10px;align-items:center;justify-content:space-between;
‏  background:var(--med-bg);color:var(--med-ink);
‏  border-radius:var(--radius-sm);padding:8px 12px;font-size:13px;font-weight:600;
‏  border:1px solid color-mix(in srgb,var(--med-bd) 55%,transparent);
}
‏.banner.heat{background:var(--high-bg);color:var(--high-ink);border-color:color-mix(in srgb,var(--high-bd) 55%,transparent)}
‏.banner.crit{background:var(--crit-bg);color:var(--crit-ink);border-color:transparent}
‏.banner button{min-height:34px;padding:3px 12px;font-size:12.5px;background:var(--surface);color:var(--ink);flex:none;border-radius:var(--radius-pill)}

‏#round{
‏  height:100%;max-width:680px;margin:0 auto;
‏  padding:8px 14px calc(var(--nav-h) + env(safe-area-inset-bottom,0px) + 12px);
‏  display:flex;flex-direction:column;gap:8px;
}
‏.alerts-row{display:flex;flex-direction:column;gap:6px;flex:none}
‏.scroll{overflow-x:auto;display:flex;gap:6px;scrollbar-width:none;padding:3px 2px;scroll-behavior:smooth}
‏.scroll::-webkit-scrollbar{display:none}
‏.scroll>*{flex:none}

‏.door-card{
‏  position:relative;flex:1;min-height:218px;
‏  border-radius:26px;padding:12px 12px 14px;
‏  display:flex;flex-direction:column;justify-content:space-between;
‏  color:#fff;overflow:hidden;touch-action:pan-y;user-select:none;-webkit-user-select:none;
‏  background:radial-gradient(120% 90% at 50% 0%,var(--d-glow,var(--door-glow)),transparent 60%),linear-gradient(160deg,var(--d-a,var(--door-a)),var(--d-b,var(--door-b)));
‏  box-shadow:0 18px 40px rgba(7,30,32,.26),inset 0 1px 0 rgba(255,255,255,.16);
‏  transition:background .38s var(--spring),box-shadow .32s var(--ease);
}
‏.door-card[data-mood=ok]{--d-a:var(--ok-door-a);--d-b:var(--ok-door-b);--d-glow:var(--ok-glow)}
‏.door-card[data-mood=lock]{--d-a:var(--lock-door-a);--d-b:var(--lock-door-b);--d-glow:var(--lock-glow)}
‏.door-card[data-mood=med]{--d-a:var(--med-door-a);--d-b:var(--med-door-b);--d-glow:var(--med-glow)}
‏.door-card[data-mood=high]{--d-a:var(--high-door-a);--d-b:var(--high-door-b);--d-glow:var(--high-glow)}
‏.door-card[data-mood=crit]{--d-a:var(--crit-door-a);--d-b:var(--crit-door-b);--d-glow:var(--crit-glow);box-shadow:0 18px 42px rgba(192,35,24,.38),inset 0 1px 0 rgba(255,255,255,.22)}

‏.door-card::after{
‏  content:"";position:absolute;inset:0;pointer-events:none;
‏  background:linear-gradient(180deg,rgba(255,255,255,.07),transparent 36%,rgba(0,0,0,.18));
}
‏.door-top{position:relative;z-index:2;display:flex;flex-direction:column;gap:7px}
‏.fl-chip{
‏  min-height:36px;padding:4px 12px;border-radius:var(--radius-pill);
‏  background:rgba(255,255,255,.14);color:rgba(255,255,255,.94);
‏  font-size:13px;font-weight:500;border:1px solid rgba(255,255,255,.10);
‏  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
}
‏.fl-chip b{font-weight:700;font-variant-numeric:tabular-nums;opacity:.85;font-size:12px}
‏.fl-chip .crit-dot{width:8px;height:8px;border-radius:50%;background:#ff6b5e;box-shadow:0 0 0 2px rgba(255,255,255,.7);display:inline-block}
‏.fl-chip[aria-pressed=true]{background:#fff;color:#0b3a3d;font-weight:700;box-shadow:0 4px 12px rgba(0,0,0,.18)}
‏.fl-chip[aria-pressed=true] b{color:#0f5054;opacity:1}

‏.door-meta{
‏  display:flex;align-items:center;justify-content:space-between;gap:8px;
‏  font-size:12.5px;color:rgba(255,255,255,.84);padding-inline:4px;
}
‏.door-meta .pill-btn{
‏  min-height:30px;padding:2px 10px;border-radius:var(--radius-pill);
‏  background:rgba(255,255,255,.18);color:#fff;font-size:12px;font-weight:600;
‏  border:1px solid rgba(255,255,255,.20);
}
‏.prio-pill{
‏  display:inline-flex;align-items:center;gap:5px;
‏  border-radius:var(--radius-pill);padding:3px 11px;font-size:12.5px;font-weight:700;
‏  background:#fff;color:#912018;box-shadow:0 4px 14px rgba(0,0,0,.22);
‏  animation:pulseSoft 2.1s ease-in-out infinite;
}
‏@keyframes pulseSoft{0%,100%{transform:scale(1)}50%{transform:scale(1.045)}}

‏.plate{
‏  position:relative;z-index:2;
‏  display:grid;grid-template-columns:52px minmax(0,1fr) 52px;
‏  align-items:center;gap:4px;margin:auto 0;
}
‏.plate>.nav-arr{
‏  background:rgba(255,255,255,.13);color:#fff;height:76px;border-radius:18px;padding:0;
‏  border:1px solid rgba(255,255,255,.12);
}
‏.plate>.num-wrap{
‏  position:relative;background:none;height:auto;color:#fff;
‏  flex-direction:column;gap:2px;padding:4px 0;will-change:transform;
}
‏.plate .num-txt{
‏  font-size:clamp(74px,23vw,126px);line-height:.95;font-weight:700;
‏  font-variant-numeric:tabular-nums;letter-spacing:-.025em;
‏  text-shadow:0 8px 26px rgba(0,0,0,.28);
}
‏.plate .num-sub{
‏  font-size:12px;color:rgba(255,255,255,.84);font-weight:500;
‏  display:inline-flex;align-items:center;gap:5px;font-variant-numeric:tabular-nums;
}
‏.swipe-hint{
‏  position:absolute;top:50%;transform:translateY(-50%);
‏  padding:6px 12px;border-radius:var(--radius-pill);
‏  background:rgba(0,0,0,.40);color:#fff;font-size:14px;font-weight:700;
‏  font-variant-numeric:tabular-nums;pointer-events:none;opacity:0;
‏  transition:opacity .12s linear;backdrop-filter:blur(8px);z-index:4;
}
‏.swipe-hint.r{right:14px}.swipe-hint.l{left:14px}

‏.anim-next{animation:slideNext .26s var(--spring)}
‏.anim-prev{animation:slidePrev .26s var(--spring)}
‏@keyframes slideNext{from{opacity:.25;transform:translateX(-28px) scale(.97)}to{opacity:1;transform:none}}
‏@keyframes slidePrev{from{opacity:.25;transform:translateX(28px) scale(.97)}to{opacity:1;transform:none}}
‏@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-7px)}55%{transform:translateX(7px)}80%{transform:translateX(-3px)}}
‏.shake{animation:shake .34s var(--ease)}

‏.door-bot{position:relative;z-index:2;display:flex;flex-direction:column;gap:7px;align-items:center}
‏.tags{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;min-height:26px}
‏.tag-pill{
‏  display:inline-flex;align-items:center;gap:5px;
‏  border-radius:var(--radius-pill);padding:3px 11px;font-size:12.5px;font-weight:600;
‏  background:rgba(255,255,255,.18);color:#fff;border:1px solid rgba(255,255,255,.20);
‏  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
}
‏.tag-pill.tonight{background:#fff;color:#b42318;border-color:transparent;font-weight:700}
‏.tag-pill.warn{background:rgba(254,200,75,.30);border-color:rgba(254,200,75,.72);color:#fff}
‏.tag-pill.ret{background:rgba(95,199,192,.32);border-color:rgba(155,240,234,.75);color:#fff}
‏.rev-inline{
‏  width:100%;display:flex;align-items:center;justify-content:space-between;gap:8px;
‏  background:rgba(255,255,255,.95);color:#0d2325;
‏  border-radius:14px;padding:6px 10px;font-size:13px;font-weight:600;
‏  box-shadow:0 6px 16px rgba(0,0,0,.18);
}
‏.rev-inline button{min-height:34px;padding:3px 11px;font-size:12.5px;border-radius:var(--radius-pill)}

/* ===== مربعات الغرف: بدون ليبل — اللون يعبّر عن الأولوية ===== */
‏.cells{flex:none}
‏.cells button{
‏  position:relative;padding:0;min-width:48px;min-height:44px;
‏  font-size:15.5px;font-weight:700;line-height:1;font-variant-numeric:tabular-nums;
‏  border-radius:12px;border:1.5px solid var(--line-strong);
‏  background:var(--surface);color:var(--ink);
‏  box-shadow:0 1px 2px rgba(0,0,0,.04);
}
‏.cells .cur{outline:3px solid var(--ink);outline-offset:1px;transform:scale(1.06);z-index:2}
‏.cells .cnt{
‏  position:absolute;top:-5px;left:-5px;font-style:normal;
‏  min-width:18px;height:18px;padding:0 4px;border-radius:99px;
‏  background:#111827;color:#fff;font-size:10px;font-weight:700;
‏  display:grid;place-items:center;border:1.5px solid var(--bg);
}
‏.cells .p-crit .cnt{background:#fff;color:#b42318;border-color:#b42318}
‏.map{display:grid;grid-template-columns:repeat(auto-fill,minmax(50px,1fr));gap:7px;padding:4px 2px;max-height:124px;overflow-y:auto}
‏.map.full{max-height:none}

‏.p-ok{background:var(--ok-bg)!important;color:var(--ok-ink)!important;border-color:var(--ok-bd)!important}
‏.p-lock{background:var(--lock-bg)!important;color:var(--lock-ink)!important;border-style:dashed!important;border-color:var(--lock-bd)!important}
‏.p-med{background:var(--med-bg)!important;color:var(--med-ink)!important;border-color:var(--med-bd)!important}
‏.p-high{background:var(--high-bg)!important;color:var(--high-ink)!important;border-color:var(--high-bd)!important}
‏.p-crit{background:var(--crit-bg)!important;color:var(--crit-ink)!important;border-color:var(--crit-bd)!important;box-shadow:0 3px 10px rgba(217,45,32,.30)!important}
‏.p-ret{background:var(--ret-bg)!important;color:var(--ret-ink)!important;border-color:var(--ret-bd)!important}

‏.legend{display:flex;gap:10px;flex-wrap:wrap;align-items:center;font-size:12px;color:var(--dim);padding:4px 2px 6px}
‏.legend span{display:inline-flex;align-items:center;gap:4px}
‏.legend i{width:10px;height:10px;border-radius:3px;display:inline-block;border:1px solid transparent}
‏.legend .l-crit{background:var(--crit-bg)}
‏.legend .l-high{background:var(--high-bg);border-color:var(--high-bd)}
‏.legend .l-med{background:var(--med-bg);border-color:var(--med-bd)}
‏.legend .l-ok{background:var(--ok-bg);border-color:var(--ok-bd)}
‏.legend .l-lock{background:var(--lock-bg);border:1px dashed var(--lock-bd)}

‏.acts{flex:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
‏.acts button{min-height:54px;padding:6px 4px;border-radius:15px;border:2px solid transparent;flex-direction:column;gap:2px;font-size:13px}
‏.acts button[aria-pressed=true]{border-color:var(--ink);box-shadow:0 4px 12px rgba(0,0,0,.10)}
‏.acts .big{
‏  grid-column:span 2;min-height:66px;flex-direction:row;gap:8px;
‏  font-size:19px;font-weight:700;border-radius:18px;
‏  box-shadow:0 6px 16px rgba(10,36,38,.08);
}
‏.acts .big.p-ok[aria-pressed=true]{background:#0e7a55!important;color:#fff!important;border-color:transparent}
‏.acts .big.p-lock[aria-pressed=true]{background:#3c4d5a!important;color:#fff!important;border-color:transparent}
‏.acts .sm{min-height:44px;flex-direction:row;gap:5px;font-size:12.5px;background:var(--surface);border:1px solid var(--line)}
‏.acts .sm[aria-pressed=true]{background:var(--accent);color:#fff;border-color:transparent}

‏.dock-wrap{
‏  position:fixed;inset-inline:0;bottom:0;z-index:30;
‏  padding:0 14px calc(env(safe-area-inset-bottom,0px) + 10px);
‏  pointer-events:none;display:flex;justify-content:center;
}
‏nav.dock{
‏  pointer-events:auto;width:100%;max-width:440px;
‏  display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;padding:5px;
‏  background:var(--glass);
‏  backdrop-filter:blur(26px) saturate(190%);-webkit-backdrop-filter:blur(26px) saturate(190%);
‏  border:1px solid var(--line-strong);border-radius:26px;
‏  box-shadow:var(--shadow-lg);
}
‏nav.dock button{
‏  position:relative;background:none;border-radius:20px;min-height:50px;
‏  padding:5px 2px;flex-direction:column;gap:1px;font-size:11.5px;font-weight:600;color:var(--dim);
}
‏nav.dock [aria-current=page]{color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,transparent);font-weight:700}
‏:root[data-theme=dark] nav.dock [aria-current=page]{color:#7de6dc;background:rgba(125,230,220,.14)}
‏@media(prefers-color-scheme:dark){
‏  :root:not([data-theme=light]) nav.dock [aria-current=page]{color:#7de6dc;background:rgba(125,230,220,.14)}
}
‏nav.dock .badge{
‏  position:absolute;top:4px;left:50%;transform:translateX(-18px);
‏  min-width:18px;height:18px;padding:0 5px;border-radius:99px;
‏  background:var(--hot);color:#fff;font-size:10.5px;font-weight:700;
‏  display:grid;place-items:center;font-variant-numeric:tabular-nums;
}

‏.seg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px;background:var(--surface2);border-radius:14px;padding:4px}
‏.seg.tri{grid-template-columns:repeat(3,minmax(0,1fr))}
‏.seg button{background:none;min-height:38px;padding:4px 6px;border-radius:10px;font-size:13.5px;color:var(--dim)}
‏.seg [aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:700;box-shadow:0 2px 8px rgba(0,0,0,.08)}

‏.kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin-bottom:12px}
‏.kpi-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:10px 5px;text-align:center;box-shadow:var(--shadow)}
‏.kpi-card.k-crit{border-color:color-mix(in srgb,var(--crit-bg) 45%,transparent)}
‏.kpi-card.k-crit b{color:var(--crit-bg)}
‏.kpi-card b{display:block;font-size:22px;line-height:1.15;font-weight:700;font-variant-numeric:tabular-nums}
‏.kpi-card span{display:block;font-size:11px;color:var(--dim);margin-top:2px}

‏pre.rep-box{
‏  white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:14.5px;line-height:1.8;
‏  background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
‏  padding:14px;margin:10px 0;max-height:46vh;overflow:auto;
}
‏.item{border-bottom:1px solid var(--line);padding:11px 0}.item:last-child{border-bottom:0;padding-bottom:2px}
‏.item b.rm{font-size:21px;font-variant-numeric:tabular-nums;letter-spacing:-.02em}
‏.late{color:var(--hot);font-weight:700}

‏.conf-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 6px}
‏.conf-chip{
‏  display:inline-flex;align-items:center;gap:5px;min-height:34px;padding:4px 10px;
‏  border-radius:var(--radius-pill);background:var(--surface);border:1px solid var(--high-bd);
‏  color:var(--high-ink);font-size:13px;font-weight:700;font-variant-numeric:tabular-nums;
}
‏.conf-chip.is-ret{background:var(--ret-bg);border-color:var(--ret-bd);color:var(--ret-ink)}
‏.conf-chip small{font-size:11px;font-weight:600;opacity:.82}
‏.conf-list{display:flex;flex-direction:column;gap:8px;max-height:52vh;overflow:auto;margin-bottom:10px}
‏.conf-item{background:var(--surface2);border:1px solid var(--line-strong);border-radius:14px;padding:10px;display:flex;flex-direction:column;gap:7px}
‏.conf-item.is-ret{border-color:var(--ret-bd);background:color-mix(in srgb,var(--ret-bg) 35%,var(--surface2))}
‏.conf-item input[type=text]{min-height:38px;font-size:14px;padding:6px 10px}

‏.step-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 0}
‏.step-row+.step-row{border-top:1px solid var(--line)}
‏.stepper{display:inline-flex;align-items:center;gap:6px}
‏.stepper button{min-width:36px;min-height:34px;padding:0;border-radius:10px;font-size:17px;font-weight:700}
‏.stepper b{min-width:30px;text-align:center;font-size:15.5px;font-variant-numeric:tabular-nums}

‏.fr{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr) 50px;gap:6px;margin-bottom:6px}
‏label.chk{display:flex;gap:10px;align-items:center;min-height:42px;cursor:pointer;font-size:14px}
‏label.chk input{width:20px;height:20px;accent-color:var(--hot);flex:none}
‏.chart-svg{display:block;width:100%;height:170px;overflow:visible}
‏.chart-svg text{fill:var(--dim);font-size:12px;font-family:inherit}
‏table{width:100%;border-collapse:collapse;font-size:13.5px}
‏td,th{text-align:start;padding:8px 4px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
‏th{color:var(--dim);font-weight:600;font-size:12px}
‏summary{min-height:42px;display:flex;align-items:center;justify-content:space-between;cursor:pointer;font-weight:600}

‏dialog{
‏  border:0;padding:8px 16px calc(20px + env(safe-area-inset-bottom,0px));
‏  background:var(--surface);color:var(--ink);
‏  width:100%;max-width:560px;margin:auto auto 0;
‏  border-radius:26px 26px 0 0;max-height:88dvh;overflow:auto;
‏  box-shadow:var(--shadow-lg);
}
‏dialog[open]{animation:sheetUp .3s var(--spring)}
‏dialog::backdrop{background:rgba(4,16,18,.52);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);animation:fadeIn .22s var(--ease)}
‏@keyframes sheetUp{from{transform:translateY(42px);opacity:.4}to{transform:none;opacity:1}}
‏@keyframes fadeIn{from{opacity:0}to{opacity:1}}
‏.grab{width:38px;height:4.5px;border-radius:99px;background:var(--line-strong);margin:2px auto 12px}
‏dialog h2{margin:0 0 10px;font-size:19px}
‏.clean-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-block:12px}
‏.clean-opts button{min-height:74px;font-size:18px;font-weight:700;border-radius:18px;border:2.5px solid transparent;flex-direction:column;gap:2px}
‏.clean-opts button small{font-size:11.5px;font-weight:600;opacity:.85}
‏.clean-opts .opt-mess[aria-pressed=true]{background:var(--med-bg);color:var(--med-ink);border-color:var(--med-bd)}
‏.clean-opts .opt-dirty[aria-pressed=true]{background:var(--high-bg);color:var(--high-ink);border-color:var(--high-bd)}
‏.clean-opts .opt-dirty.is-crit[aria-pressed=true]{background:var(--crit-bg);color:#fff;border-color:var(--crit-bd)}

‏.stack{display:flex;flex-direction:column;gap:8px;margin-top:10px}.stack>*{width:100%}
‏.fchips{display:flex;gap:6px;overflow-x:auto;padding:4px 0 6px;scrollbar-width:none}.fchips::-webkit-scrollbar{display:none}
‏.fchips button{flex:none;min-height:36px;padding:4px 12px;border-radius:var(--radius-pill);font-size:13px;background:var(--surface2)}
‏.fchips [aria-pressed=true]{background:var(--accent);color:#fff}
‏.fl-progress{height:4px;border-radius:99px;background:var(--surface2);overflow:hidden;margin:4px 0 8px}
‏.fl-progress>i{display:block;height:100%;background:var(--accent);border-radius:99px;transition:width .3s var(--spring)}

‏#toast{
‏  position:fixed;inset-inline:14px;bottom:calc(var(--nav-h) + env(safe-area-inset-bottom,0px) + 18px);
‏  max-width:440px;margin:0 auto;z-index:80;
‏  display:flex;align-items:center;justify-content:space-between;gap:8px;
‏  background:#0e2022;color:#f3faf8;border:1px solid rgba(255,255,255,.14);
‏  border-radius:var(--radius-pill);padding:8px 10px 8px 14px;font-size:13.5px;font-weight:500;
‏  box-shadow:0 14px 36px rgba(0,0,0,.40);
‏  transform:translateY(22px) scale(.94);opacity:0;pointer-events:none;
‏  transition:transform .28s var(--spring),opacity .2s var(--ease);
}
‏#toast.on{transform:none;opacity:1;pointer-events:auto}
‏#toast .t-msg{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
‏#toast .t-acts{display:flex;gap:5px;flex:none}
‏#toast .t-undo{min-height:32px;padding:2px 13px;border-radius:var(--radius-pill);background:var(--undo);color:#fff;font-size:13px;font-weight:700;flex:none}
‏#toast .t-undo.alt{background:rgba(255,255,255,.16);font-weight:600}
‏.theme-pill{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;background:var(--surface2);border-radius:12px;padding:4px}
‏.theme-pill button{min-height:38px;background:none;border-radius:9px;font-size:13.5px;color:var(--dim)}
‏.theme-pill [aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:700;box-shadow:0 2px 6px rgba(0,0,0,.08)}

‏@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}button:active{transform:none}}
‏@media(max-height:700px){
‏  .door-card{min-height:178px;padding:9px 10px 10px}
‏  .plate .num-txt{font-size:66px}.plate>.nav-arr{height:58px}
‏  .acts button{min-height:46px}.acts .big{min-height:54px;font-size:17px}
‏  .map{max-height:92px}
}
‏</style>
‏</head>
‏<body>

‏<header class="topbar">
‏  <div class="brand">
‏    <div class="ring-wrap" aria-hidden="true">
‏      <svg viewBox="0 0 36 36">
‏        <circle class="ring-bg" cx="18" cy="18" r="14.5"/>
‏        <circle class="ring-fg" id="ringFg" cx="18" cy="18" r="14.5" stroke-dasharray="91.1" stroke-dashoffset="91.1"/>
‏      </svg>
‏      <span class="ring-txt" id="ringPct">0%</span>
‏    </div>
‏    <div class="brand-txt">
‏      <h1>جولات السكن</h1>
‏      <span id="cov">0 من 0</span>
‏    </div>
‏  </div>
‏  <button class="icon-btn" data-a="jump" aria-label="بحث وخريطة الغرف" title="بحث سريع"></button>
‏  <button class="icon-btn" data-a="theme" id="themeBtn" aria-label="تغيير المظهر" title="المظهر"></button>
‏  <button class="top-undo" id="undo" data-a="undo" aria-label="تراجع عن آخر خطوة"></button>
‏</header>

‏<main id="view"></main>

‏<div class="dock-wrap">
‏  <nav class="dock" id="nav" aria-label="الأقسام"></nav>
‏</div>

‏<dialog id="dlg"></dialog>

‏<div id="toast" role="status" aria-live="polite">
‏  <span class="t-msg" id="toastMsg"></span>
‏  <span class="t-acts">
‏    <button class="t-undo" id="toastUndo" data-a="undo" hidden>تراجع</button>
‏    <button class="t-undo alt" id="toastRedo" data-a="redo" hidden>إعادة</button>
‏  </span>
‏</div>

‏<script>
‏'use strict';

‏const IC={
‏  ok:'<path d="M5 12.5l4.2 4.2L19 7"/>',
‏  lock:'<rect x="5" y="11" width="14" height="9" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
‏  clean:'<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/>',
‏  heat:'<path d="M12 21c3.8 0 6.5-2.6 6.5-6.2 0-3-2-5.1-3.3-6.6-.4-.4-1.1-.1-1 .5.2 1.2-.2 2.4-1.1 3 .2-2.6-1-5.6-3.1-7.7-.5-.5-1.3-.1-1.2.6.2 2.1-.6 3.8-1.7 5.2C6 11.2 5.5 13 5.5 14.8 5.5 18.4 8.2 21 12 21z"/>',
‏  pest:'<path d="M9 7a3 3 0 0 1 6 0M6 12h12M7 17l-2.5 2M17 17l2.5 2M6.5 9L4 7.5M17.5 9L20 7.5"/><rect x="8" y="8" width="8" height="11" rx="4"/>',
‏  maint:'<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L4 17l3 3 5.3-5.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-2.5z"/>',
‏  pin:'<path d="M12 17v5M7 4h10l-1.5 6 2.5 3H6l2.5-3z"/>',
‏  map:'<rect x="4" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.8"/>',
‏  note:'<path d="M6 4h9l4 4v12a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z"/><path d="M9 12h6M9 16h4"/>',
‏  more:'<circle cx="5.5" cy="12" r="1.6" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.6" fill="currentColor" stroke="none"/><circle cx="18.5" cy="12" r="1.6" fill="currentColor" stroke="none"/>',
‏  search:'<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.2 4.2"/>',
‏  undo:'<path d="M9 14L4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
‏  arrR:'<path d="M9 6l6 6-6 6"/>',
‏  arrL:'<path d="M15 6l-6 6 6 6"/>',
‏  sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>',
‏  moon:'<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a6.8 6.8 0 0 0 10.5 10.5z"/>',
‏  auto:'<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor" stroke="none" opacity=".75"/>',
‏  door:'<path d="M6 20V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v15"/><path d="M3 20h18"/><circle cx="14.5" cy="12" r="1" fill="currentColor" stroke="none"/>',
‏  clock:'<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v5l3.2 2"/>',
‏  chart:'<path d="M4 19h16M7 15v-4M12 15V7M17 15v-6"/>',
‏  gear:'<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.01a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51h.01a1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.01a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
‏  copy:'<rect x="9" y="9" width="10" height="10" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
‏  share:'<path d="M12 15V4M7.5 8.5L12 4l4.5 4.5"/><path d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/>',
‏  dl:'<path d="M12 4v11M7.5 11.5L12 16l4.5-4.5"/><path d="M5 19h14"/>',
‏  ul:'<path d="M12 16V5M7.5 8.5L12 4l4.5 4.5"/><path d="M5 19h14"/>',
‏  trash:'<path d="M5 7h14M10 4h4M7 7l1 13h8l1-13"/>',
‏  next:'<path d="M19 12H5M10 7l-5 5 5 5"/>'
};
‏const ico=(n,c='')=>`<svg class="ic ${c}" viewBox="0 0 24 24" aria-hidden="true">${IC[n]||''}</svg>`;

/* ===== ثوابت: الأدوار 200-700 (700 = 8 غرف: 701-708) — الإجمالي 103 غرف ===== */
‏const KEY='sakan.data.v1', PKEY='sakan.prefs.v1', UKEY='sakan.undo.v1';
‏const MAXH=120, MAXU=30, MAXU_PERSIST=12, MAX_CONF=400, PEST_DAYS=3, VIOL_AT=3, MAX_CNT=99;
‏const TAGS=[
  ['عدم ترتيب','بے ترتیبی'],
  ['وسخة','گندگی']
];
‏const HEAT={
‏  wait:['⏳','سخان معلّق','ہیٹر باقی'],
‏  taken:['✅','تم المصادرة','ضبط'],
‏  basket:['📥','بالسبت','ٹوکری میں'],
‏  returned:['↩️','تم الترجيع','واپس']
};
‏const TRANS={in:['داخلي','اندرونی'],out:['خارجي','بیرونی']};
‏const $=s=>document.querySelector(s);
‏const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
‏const latin=s=>String(s).replace(/[٠-٩]/g,d=>d.charCodeAt(0)-1632).replace(/[۰-۹]/g,d=>d.charCodeAt(0)-1776);

‏const today=(t=Date.now())=>new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Riyadh',year:'numeric',month:'2-digit',day:'2-digit'}).format(t);
‏const addDays=(d,n)=>new Date(Date.parse(d+'T00:00:00Z')+n*864e5).toISOString().slice(0,10);
‏const dayDiff=(a,b)=>Math.round((Date.parse(a+'T00:00:00Z')-Date.parse(b+'T00:00:00Z'))/864e5);
‏const fmtDay=d=>new Intl.DateTimeFormat('ar-u-ca-gregory-nu-latn',{timeZone:'UTC',weekday:'long',day:'numeric',month:'numeric'}).format(Date.parse(d+'T00:00:00Z'));
‏const fmtTime=t=>new Intl.DateTimeFormat('ar-u-ca-gregory-nu-latn',{timeZone:'Asia/Riyadh',day:'numeric',month:'numeric',hour:'numeric',minute:'2-digit'}).format(t);
‏const newRound=()=>({id:Date.now().toString(36),t:Date.now(),rooms:{}});
‏const uid=p=>`${p}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2,6)}`;

‏const FLOORS=[
  ['دور 200','201-219'],
  ['دور 300','301-319'],
  ['دور 400','401-419'],
  ['دور 500','501-519'],
  ['دور 600','601-619'],
  ['دور 700','701-708']
];
‏const blank=()=>({tv:3,site:'سكن جامعة 3',siteUr:'جامعہ 3 ہاسٹل',floors:FLOORS.map(f=>[...f]),cleanDays:5,round:newRound(),rev:{},rec:{},conf:[],hist:[],at:0});

‏function parseRooms(txt){
‏  const out=[],seen=new Set();
‏  const clean=latin(txt).replace(/\s*([-–—])\s*/g,'$1');
‏  for(const p of clean.split(/[,،؛;\s]+/)){
‏    const m=p.match(/^(\d{1,5})(?:[-–—](\d{1,5}))?$/);if(!m)continue;
‏    let a=+m[1],b=+(m[2]||a);if(b<a)[a,b]=[b,a];if(b-a>400)continue;
‏    for(let i=a;i<=b;i++){const k=String(i);if(!seen.has(k)){seen.add(k);out.push(k)}}
  }
‏  return out;
}
‏const str=(x,n=300)=>typeof x==='string'?x.slice(0,n):'';
‏const num=(x,d=0)=>Number.isFinite(x)?x:d;

/* ترقية تلقائية لأي بيانات محفوظة سابقة إلى الأدوار 200-700 مع فصل عدّادات النظافة والسخان */
‏function sanitize(x){
‏  if(!x||typeof x!=='object'||!x.round||typeof x.round.rooms!=='object')throw Error('بيانات غير صالحة');
‏  const isV2=x.tv>=2,isV3=x.tv>=3;
‏  const d=blank();
‏  d.site=str(x.site,60)||d.site;d.siteUr=str(x.siteUr,60)||d.siteUr;
‏  if(isV3&&Array.isArray(x.floors)){
‏    const f=x.floors.slice(0,40).filter(Array.isArray).map(f=>[str(f[0],30),str(f[1],200)]).filter(f=>parseRooms(f[1]).length);
‏    if(f.length)d.floors=f;
  }
‏  d.cleanDays=x.cleanDays===6?6:5;d.at=num(x.at);
‏  d.round={id:str(x.round.id,20)||d.round.id,t:num(x.round.t,Date.now()),rooms:{}};
‏  for(const[k,r]of Object.entries(x.round.rooms||{})){
‏    if(!/^\d{1,5}$/.test(k)||!r||typeof r!=='object')continue;
‏    const o={};if(r.v)o.v=1;if(['ok','lock'].includes(r.s))o.s=r.s;
‏    const rawC=Array.isArray(r.c)?r.c:[];
‏    const mapped=isV2
‏      ?rawC.filter(i=>i===0||i===1)
‏      :rawC.filter(i=>Number.isInteger(i)&&i>=0&&i<7).map(i=>(i===2||i===3||i===6)?0:1);
‏    if(mapped.length)o.c=[...new Set(mapped)].sort((a,b)=>a-b);
‏    for(const q of['cn','wn','tn'])if(str(r[q]))o[q]=str(r[q]);
‏    if(Object.hasOwn(HEAT,r.h)){o.h=r.h;o.ht=num(r.ht,Date.now());if(r.hc)o.hc=1}
‏    if(r.p)o.p=1;if(r.m)o.m=1;if(Object.hasOwn(TRANS,r.t))o.t=r.t;
‏    d.round.rooms[k]=o;
  }
‏  for(const r of Object.values(x.rev||{})){
‏    if(!r||!['pest','clean'].includes(r.k)||!/^\d{1,5}$/.test(r.n)||!/^\d{4}-\d\d-\d\d$/.test(r.due)||isNaN(Date.parse(r.due+'T00:00:00Z')))continue;
‏    d.rev[r.k+r.n]={k:r.k,n:r.n,due:r.due,c:num(r.c),src:str(r.src,20),again:str(r.again,20),note:str(r.note)};
  }
‏  if(x.rec&&typeof x.rec==='object'){
‏    for(const[k,v]of Object.entries(x.rec)){
‏      if(!/^\d{1,5}$/.test(k)||!v||typeof v!=='object')continue;
‏      const cl=Math.max(0,Math.min(MAX_CNT,Math.round(num(v.cl,(num(v.c)+num(v.b))))));
‏      const ht=Math.max(0,Math.min(MAX_CNT,Math.round(num(v.ht,(num(v.h)+num(v.b))))));
‏      const pm=Math.max(0,Math.min(MAX_CNT,Math.round(num(v.pm))));
‏      const ok=Math.max(0,Math.round(num(v.ok)));
‏      if(cl||ht||pm||ok)d.rec[k]={cl,ht,pm,ok};
    }
  }
‏  if(Array.isArray(x.conf)){
‏    d.conf=x.conf.filter(c=>c&&/^\d{1,5}$/.test(String(c.n))&&Number.isFinite(c.t)).map(c=>({
‏      id:str(c.id,36).replace(/:/g,'_')||uid('cf'),
‏      n:String(c.n),
‏      f:str(c.f,30),
‏      t:num(c.t,Date.now()),
‏      rt:num(c.rt,num(c.t,Date.now())),
‏      retAt:num(c.retAt,0),
‏      st:c.st==='returned'?'returned':'taken',
‏      rid:str(c.rid,20),
‏      note:str(c.note,200),
‏      retNote:str(c.retNote,200)
    }));
  }
‏  for(const[k,r]of Object.entries(d.round.rooms)){
‏    if((r.h==='taken'||r.h==='returned')&&!d.conf.some(c=>c.n===k&&c.rid===d.round.id)){
‏      const fi=d.floors.findIndex(fl=>parseRooms(fl[1]).includes(k));
‏      d.conf.push({
‏        id:d.round.id+'_'+k,n:k,f:fi>=0?d.floors[fi][0]:'',
‏        t:num(r.ht,d.round.t||Date.now()),rt:num(r.ht,d.round.t||Date.now()),
‏        retAt:r.h==='returned'?Date.now():0,st:r.h==='returned'?'returned':'taken',
‏        rid:d.round.id,note:'',retNote:''
      });
    }
  }
‏  d.conf.sort((a,b)=>a.t-b.t);
‏  if(d.conf.length>MAX_CONF)d.conf=d.conf.slice(-MAX_CONF);
‏  d.hist=(Array.isArray(x.hist)?x.hist:[]).filter(h=>Array.isArray(h)&&h.length>=10&&h.slice(0,8).every(Number.isFinite)).map(h=>h.slice(0,10).map(v=>Number.isFinite(v)?v:null)).slice(-MAXH);
‏  return d;
}

‏const store={
‏  get(k){try{return JSON.parse(localStorage.getItem(k))}catch{return null}},
‏  set(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}}
};
‏const rawStored=store.get(KEY);
‏const upgradedV3=!!(rawStored&&typeof rawStored==='object'&&!(rawStored.tv>=3));
‏let D;try{D=sanitize(rawStored)}catch{D=blank()}
‏const P=Object.assign({cur:'201',pin:false,map:false,shield:true,rooms:true,theme:'auto',lastCleanTags:[]},store.get(PKEY)||{});
‏P.lastCleanTags=(P.lastCleanTags||[]).filter(i=>i===0||i===1);

‏let ORD=[],FL={},undoS=[],redoS=[],tab='round',rep='boss',chartMode='comp',sheet=null,impD=null,storeOk=true;
‏let jFilter='all',jQuery='',confFilter='all',animDir='',sessT0=0,sessCount=0,suppressClickUntil=0;

‏function loadUndo(){
‏  try{const arr=store.get(UKEY);if(Array.isArray(arr))undoS=arr.filter(x=>x&&typeof x.s==='string').slice(-MAXU)}catch{}
}
‏function saveUndo(){
‏  try{store.set(UKEY,undoS.slice(-MAXU_PERSIST))}catch{}
}
‏if(upgradedV3){undoS=[];redoS=[];saveUndo();P.rooms=true}else{loadUndo()}

‏function index(){
‏  ORD=[];FL={};
‏  D.floors.forEach((f,i)=>parseRooms(f[1]).forEach(n=>{if(!(n in FL)){FL[n]=i;ORD.push(n)}}));
‏  if(!(P.cur in FL))P.cur=ORD[0]||'';
}
‏index();
‏const resume=()=>{P.cur=ORD.find(n=>!R(n).v)||ORD[0]||''};
‏function savePrefs(){store.set(PKEY,P)}
‏function save(){D.at=Date.now();storeOk=store.set(KEY,D);savePrefs()}
‏if(upgradedV3)save();

/* ===== سجل المصادرة والترجيع الدائم ===== */
‏const confList=()=>[...(D.conf||[])].sort((a,b)=>Math.max(b.retAt||0,b.t)-Math.max(a.retAt||0,a.t));
‏const roomConf=n=>(D.conf||[]).filter(c=>c.n===n);
‏const roomActiveConf=n=>(D.conf||[]).filter(c=>c.n===n&&c.st!=='returned');
‏const roomReturnedConf=n=>(D.conf||[]).filter(c=>c.n===n&&c.st==='returned');

‏function syncConf(n,action,spottedAt){
‏  D.conf=D.conf||[];
‏  const rid=D.round.id;
‏  if(action==='taken'){
‏    if(!D.conf.some(c=>c.n===n&&c.rid===rid&&c.st==='taken')){
‏      D.conf.push({id:uid('cf'),n,f:D.floors[FL[n]]?.[0]||'',t:Date.now(),rt:spottedAt||Date.now(),retAt:0,st:'taken',rid,note:'',retNote:''});
‏      if(D.conf.length>MAX_CONF)D.conf.shift();
    }
‏  }else if(action==='returned'){
‏    const openIdx=[...D.conf].reverse().findIndex(c=>c.n===n&&c.st!=='returned');
‏    if(openIdx>=0){
‏      const realIdx=D.conf.length-1-openIdx;
‏      D.conf[realIdx].st='returned';D.conf[realIdx].retAt=Date.now();
‏    }else if(!D.conf.some(c=>c.n===n&&c.rid===rid&&c.st==='returned')){
‏      D.conf.push({id:uid('cf'),n,f:D.floors[FL[n]]?.[0]||'',t:spottedAt||Date.now(),rt:spottedAt||Date.now(),retAt:Date.now(),st:'returned',rid,note:'',retNote:''});
‏      if(D.conf.length>MAX_CONF)D.conf.shift();
    }
‏  }else if(action==='untake'){
‏    const idx=D.conf.findIndex(c=>c.n===n&&c.rid===rid&&c.st==='taken');
‏    if(idx>=0)D.conf.splice(idx,1);
‏  }else if(action==='unreturn'){
‏    const idx=D.conf.findIndex(c=>c.n===n&&c.rid===rid&&c.st==='returned');
‏    if(idx>=0){D.conf[idx].st='taken';D.conf[idx].retAt=0}
  }
}

/* ===== التراجع والإعادة (Undo/Redo — منفصل تمامًا عن ترجيع السخانات) ===== */
‏function snap(lbl='تعديل',keepRedo=false){
‏  undoS.push({s:JSON.stringify([D,P.cur]),lbl:String(lbl||'تعديل'),t:Date.now()});
‏  if(undoS.length>MAXU)undoS.shift();
‏  if(!keepRedo)redoS=[];
‏  saveUndo();
}
‏function undo(){
‏  const u=undoS.pop();if(!u)return toast('لا يوجد ما يمكن التراجع عنه');
‏  redoS.push({s:JSON.stringify([D,P.cur]),lbl:u.lbl||'تعديل',t:Date.now()});
‏  if(redoS.length>MAXU)redoS.shift();
‏  try{[D,P.cur]=JSON.parse(u.s)}catch{return toast('تعذّر التراجع')}
‏  index();save();saveUndo();render();if(sheet&&sheet.t!=='ask')redraw();
‏  toast(`تراجع عن: ${u.lbl||'آخر خطوة'}`,true);
}
‏function redo(){
‏  const r=redoS.pop();if(!r)return toast('لا توجد خطوة للإعادة');
‏  undoS.push({s:JSON.stringify([D,P.cur]),lbl:r.lbl||'تعديل',t:Date.now()});
‏  if(undoS.length>MAXU)undoS.shift();
‏  try{[D,P.cur]=JSON.parse(r.s)}catch{return toast('تعذّرت الإعادة')}
‏  index();save();saveUndo();render();if(sheet&&sheet.t!=='ask')redraw();
‏  toast(`أُعيد: ${r.lbl||'آخر خطوة'}`,true);
}

‏function applyTheme(){
‏  const t=P.theme||'auto';
‏  if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;
‏  else document.documentElement.removeAttribute('data-theme');
‏  const dark=t==='dark'||(t==='auto'&&matchMedia('(prefers-color-scheme: dark)').matches);
‏  const m=$('#themeMeta');if(m)m.content=dark?'#071011':'#0f5054';
‏  const tb=$('#themeBtn');if(tb){tb.innerHTML=ico(t==='light'?'sun':t==='dark'?'moon':'auto');tb.title=t==='light'?'فاتح':t==='dark'?'داكن':'تلقائي'}
}
‏try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',applyTheme)}catch{}

/* ===== محرّك الأولويات + عدّادات منفصلة تمامًا (نظافة ≠ سخان ≠ مبيد) ===== */
‏const R=n=>D.round.rooms[n]||{};
‏const dirty=r=>!!(r.c?.length||r.cn);
‏const getRec=n=>D.rec[n]||{cl:0,ht:0,pm:0,ok:0};
‏function ensureRec(n){return D.rec[n]||(D.rec[n]={cl:0,ht:0,pm:0,ok:0})}

‏function cleanStats(n){
‏  const r=R(n),rec=getRec(n),active=dirty(r);
‏  const total=(rec.cl||0)+(active?1:0);
‏  const isViol=active&&total>=VIOL_AT;
‏  const isWarn=!isViol&&active&&total===VIOL_AT-1;
‏  return{active,hist:rec.cl||0,total,isViol,isWarn};
}
‏function heatStats(n){
‏  const r=R(n),rec=getRec(n);
‏  const hasCur=r.h==='wait'||r.h==='taken'||r.h==='basket';
  // السخان المرحّل من جولة سابقة (hc=1) لا يُضاعَف إلا بعد زيارته وتأكيده في الجولة الحالية
‏  const curAdd=hasCur&&(!r.hc||r.v)?1:0;
‏  const total=(rec.ht||0)+curAdd;
‏  const pending=r.h==='wait';
‏  const isViol=hasCur&&total>=VIOL_AT;
‏  const isWarn=!isViol&&hasCur&&total===VIOL_AT-1;
‏  return{active:hasCur,pending,hist:rec.ht||0,curAdd,total,isViol,isWarn};
}
‏function pestStats(n){
‏  const r=R(n),rec=getRec(n),active=!!(r.p||D.rev['pest'+n]);
‏  const total=(rec.pm||0)+(active?1:0);
‏  const isViol=active&&total>=VIOL_AT;
‏  const isWarn=!isViol&&active&&total===VIOL_AT-1;
‏  return{active,hist:rec.pm||0,total,isViol,isWarn};
}
‏const pestOpen=n=>pestStats(n).active;
‏const viol=n=>{const r=R(n);return dirty(r)||(r.h==='wait'&&!(P.shield&&pestOpen(n)))};

‏function issues(n){
‏  const r=R(n),cs=cleanStats(n),hs=heatStats(n),ps=pestStats(n);
‏  const hasMess=!!(r.c?.includes(0));
‏  const hasDirty=!!(r.c?.includes(1)||r.cn);
‏  const hasClean=cs.active;
‏  const hasHeat=hs.pending;
‏  const hasPest=!!r.p;
‏  const pestLinked=ps.active;
‏  const hasMaint=!!r.m;
‏  const hasTrans=!!r.t;
‏  const tonight=hasDirty&&pestLinked;
‏  const bothCH=hasClean&&hasHeat;
‏  const anyViol=cs.isViol||hs.isViol||ps.isViol;
‏  const count=(hasHeat?1:0)+(hasPest?1:0)+(hasDirty?1:0)+(hasMess&&!hasDirty?1:0)+(hasMaint?1:0)+(hasTrans?1:0);
‏  return{hasMess,hasDirty,hasClean,hasHeat,hasPest,pestLinked,hasMaint,hasTrans,tonight,bothCH,anyViol,count,cs,hs,ps};
}

‏function prio(n){
‏  const r=R(n),q=issues(n);
‏  if(r.s==='lock'&&!q.count&&!r.h&&!q.anyViol)return{tier:'lock',score:0,count:0,tonight:false,anyViol:false,label:'مقفلة'};
‏  const stacked=q.bothCH||(q.hasHeat&&(q.pestLinked||q.hasMaint))||q.count>=3;
‏  if(q.anyViol||q.tonight||stacked){
‏    const sc=100+(q.anyViol?50:0)+(q.tonight?40:0)+(q.hasHeat?25:0)+(q.pestLinked?20:0)+(q.hasDirty?15:0)+(q.hasMaint?10:0)+q.count*5;
‏    const label=q.anyViol?'مخالفة (3+)':(q.tonight?'عاجل الليلة':'حرج مركّب');
‏    return{tier:'crit',score:sc,count:Math.max(q.count,2),tonight:q.tonight,anyViol:q.anyViol,label};
  }
‏  if(q.hasHeat||q.hasDirty||q.hasPest||q.hasMaint||q.cs.isWarn||q.hs.isWarn||q.ps.isWarn){
‏    const sc=50+(q.cs.isWarn||q.hs.isWarn||q.ps.isWarn?16:0)+(q.hasHeat?15:0)+(q.hasPest?12:0)+(q.hasDirty?10:0)+(q.hasMaint?8:0);
‏    return{tier:'high',score:sc,count:q.count,tonight:false,anyViol:false,label:'أولوية عالية'};
  }
‏  if(q.hasMess||q.hasTrans)return{tier:'med',score:20+(q.hasMess?5:0),count:q.count,tonight:false,anyViol:false,label:'بسيطة'};
‏  if(r.s==='lock')return{tier:'lock',score:0,count:0,tonight:false,anyViol:false,label:'مقفلة'};
‏  if(r.v)return{tier:'ok',score:1,count:0,tonight:false,anyViol:false,label:'سليمة'};
‏  return{tier:'',score:-1,count:0,tonight:false,anyViol:false,label:''};
}

‏function tidy(n){
‏  const r=D.round.rooms[n];if(!r)return;
‏  for(const k of Object.keys(r))if(!r[k]||(Array.isArray(r[k])&&!r[k].length))delete r[k];
‏  if(!Object.keys(r).some(k=>!['v','ht','hc'].includes(k)))delete D.round.rooms[n];
}
‏function syncReview(k,n,on){
‏  const id=k+n,v=D.rev[id];
‏  if(on&&!v)D.rev[id]={k,n,due:addDays(today(),k==='pest'?PEST_DAYS:D.cleanDays),c:0,src:D.round.id,again:'',note:''};
‏  if(!on&&v&&v.src===D.round.id&&!v.c)delete D.rev[id];
}
‏function edit(n,fn,lbl){
‏  snap(lbl||`${n} • تعديل`);const was=!!R(n).v;
‏  const r=D.round.rooms[n]||={};r.v=1;fn(r);tidy(n);
‏  syncReview('clean',n,dirty(R(n)));syncReview('pest',n,!!R(n).p);
‏  if(!was&&R(n).v){if(!sessT0)sessT0=Date.now();sessCount++}
‏  save();
}
‏function setStatus(n,s){
‏  const r=R(n);
‏  if(r.s===s){edit(n,r=>{delete r.s},`${n} • إلغاء الحالة`);return'cleared'}
‏  if(dirty(r))return reject('عليها ملاحظة نظافة، امسحها أولًا');
‏  if(s==='ok'&&r.h==='wait')return reject('السخان ما زال معلّقًا');
‏  edit(n,r=>{r.s=s},`${n} • ${s==='ok'?'سليمة':'مقفلة'}`);return s;
}
‏function setHeat(n,h,visit=true){
‏  const prevH=R(n).h,removing=prevH===h&&!R(n).hc,spotted=R(n).ht||Date.now(),v=R(n).v;
‏  edit(n,r=>{
‏    if(r.h===h&&!r.hc){delete r.h;delete r.ht}
‏    else{if(!r.ht)r.ht=Date.now();r.h=h;if(visit)delete r.hc}
‏    if((h==='wait'||r.s==='lock')&&visit)delete r.s;
‏    if(!visit&&!v)delete r.v;
‏  },`${n} • ${removing?'إلغاء سخان':HEAT[h][1]}`);
‏  const nowH=R(n).h;
‏  if(nowH==='taken')syncConf(n,'taken',spotted);
‏  else if(nowH==='returned')syncConf(n,'returned',spotted);
‏  else if(removing&&prevH==='taken')syncConf(n,'untake',spotted);
‏  else if(removing&&prevH==='returned')syncConf(n,'unreturn',spotted);
‏  save();
‏  return true;
}
‏function toggleTag(n,i){
‏  const had=!!R(n).c?.includes(i);
‏  edit(n,r=>{
‏    r.c=r.c||[];
‏    r.c=r.c.includes(i)?r.c.filter(x=>x!==i):[...r.c,i].sort((a,b)=>a-b);
‏    delete r.s;
‏  },`${n} • ${had?'إزالة ':'إضافة '}${TAGS[i][0]}`);
}
‏function resolveIfClear(r){
‏  if(!dirty(r)&&r.h!=='wait'&&!r.p&&!r.m&&!r.t)r.s='ok';
}
‏function archivePest(n){
‏  const r=D.round.rooms[n];
‏  if(r?.p){const rec=ensureRec(n);rec.pm=Math.min(MAX_CNT,(rec.pm||0)+1);delete r.p;resolveIfClear(r);tidy(n)}
}
‏function reviewDone(id){
‏  const v=D.rev[id];if(!v)return;
‏  snap(`${v.n} • إنهاء مراجعة`);
‏  if(v.k==='pest')archivePest(v.n);
‏  delete D.rev[id];save();
}
‏function reviewMore(id){
‏  const v=D.rev[id];if(!v)return;
‏  snap(`${v.n} • تمديد مراجعة`);
‏  v.due=addDays(today(),v.k==='pest'?PEST_DAYS:D.cleanDays);v.c++;v.again=D.round.id;
‏  if(v.k==='pest'){const r=D.round.rooms[v.n]||={};r.v=1;r.p=1;delete r.s}
‏  save();
}
‏const revs=k=>Object.values(D.rev).filter(v=>!k||v.k===k).sort((a,b)=>a.due.localeCompare(b.due)||a.n-b.n);
‏const due=k=>revs(k).filter(v=>v.due<=today());

‏function stats(){
‏  const s={total:ORD.length,visited:0,locked:0,clean:0,wait:0,taken:0,basket:0,returned:0,bad:0,insp:0,crit:0,viols:0,clViols:0,htViols:0};
‏  for(const n of ORD){
‏    const r=R(n),p=prio(n),cs=cleanStats(n),hs=heatStats(n),ps=pestStats(n);
‏    if(p.tier==='crit')s.crit++;
‏    if(cs.isViol)s.clViols++;
‏    if(hs.isViol)s.htViols++;
‏    if(cs.isViol||hs.isViol||ps.isViol)s.viols++;
‏    if(r.h&&s[r.h]!==undefined)s[r.h]++;
‏    if(!r.v)continue;
‏    s.visited++;if(r.s==='lock'){s.locked++;continue}
‏    s.insp++;if(dirty(r))s.clean++;if(viol(n))s.bad++;
  }
‏  const pc=(a,b)=>b?Math.round(a/b*100):null;
‏  s.cov=pc(s.visited,s.total)??0;s.comp=pc(s.insp-s.bad,s.insp);s.cleanP=pc(s.insp-s.clean,s.insp);return s;
}
‏function paceLabel(left){
‏  if(sessCount<2||!sessT0||left<=0)return'';
‏  const avg=(Date.now()-sessT0)/1000/sessCount;
‏  if(avg<2||avg>420)return'';
‏  const mins=Math.max(1,Math.round(left*avg/60));
‏  return`~${Math.round(avg)} ث/غرفة • ~${mins} د متبقي`;
}
‏const histRow=()=>{const s=stats();return[D.round.t,s.total,s.visited,s.locked,s.clean,s.wait,s.taken,s.basket,s.comp,s.cleanP]};

/* عند إنهاء الجولة: يُضاف +1 لكل نوع على حدة (نظافة وحدها، سخان وحده، مبيد وحده) */
‏function startRound(carry){
‏  snap('إنهاء الجولة وبدء جديدة');
‏  if(stats().visited)D.hist=[...D.hist,histRow()].slice(-MAXH);
‏  for(const[n,r]of Object.entries(D.round.rooms)){
‏    if(!r||typeof r!=='object'||!(n in FL))continue;
‏    if(r.h==='taken')syncConf(n,'taken',r.ht||D.round.t||Date.now());
‏    else if(r.h==='returned')syncConf(n,'returned',r.ht||D.round.t||Date.now());

‏    const rec=ensureRec(n);
‏    if(r.v&&dirty(r))rec.cl=Math.min(MAX_CNT,(rec.cl||0)+1);
‏    const htCounted=(r.h==='wait'&&(r.v||!r.hc))||((r.h==='taken'||r.h==='basket')&&!r.hc);
‏    if(htCounted)rec.ht=Math.min(MAX_CNT,(rec.ht||0)+1);
‏    if(r.p)rec.pm=Math.min(MAX_CNT,(rec.pm||0)+1);
‏    if(r.v&&r.s==='ok'&&!dirty(r)&&r.h!=='wait'&&!r.p)rec.ok=(rec.ok||0)+1;
  }
‏  const old=D.round.rooms;D.round=newRound();
‏  for(const[n,r]of Object.entries(old))if(r.h==='wait'&&(n in FL))D.round.rooms[n]={h:'wait',ht:r.ht,hc:1};
‏  if(!carry)D.rev={};
‏  sessT0=0;sessCount=0;P.cur=ORD[0]||'';save();
}
‏function nearestFree(n){
‏  const i=ORD.indexOf(n),free=x=>!R(x).v;
‏  return ORD.slice(i+1).find(free)||ORD.slice(0,i).find(free)||'';
}
‏function goNext(n,msgPrefix=''){
‏  const x=nearestFree(n);
‏  if(x){
‏    const looped=ORD.indexOf(x)<ORD.indexOf(n);
‏    animDir=looped?'prev':'next';P.cur=x;savePrefs();
‏    toast(msgPrefix?`${msgPrefix} ← ${x}`:(looped?`غرفة متبقية: ${x}`:`التالية: ${x}`),true);
‏  }else{
‏    toast('اكتملت كل الغرف — التقرير جاهز',true);
  }
}
‏const step=d=>{const i=ORD.indexOf(P.cur);if(i<0)return;animDir=d>0?'next':'prev';P.cur=ORD[(i+d+ORD.length)%ORD.length];savePrefs()};

/* ===== التقارير (المدير عربي فقط + العامل عربي/أردو — بدون شفت ولا SJ4) ===== */
‏const PESTW=/(^|[^\u0621-\u064A])((?:و|ف)?(?:ال|لل|بال|ب|ل)?)بق(?![\u0621-\u064A])/g;
‏const softPest=s=>s.replace(PESTW,'$1$2مبيد');
‏const hidden=s=>s.search(PESTW)>=0||/مبيد|حشر|صيان|صراصير|كتمل|کھٹمل|رش(?![\u0621-\u064A])/.test(s);
‏const safeNote=s=>hidden(s)?'':s.trim();
‏const noIds=s=>latin(s).replace(/\d{9,}/g,'•••');
‏const pcT=p=>p==null?'—':p+'%';
‏const sign=n=>'\u200E'+(n>0?'+':'')+n;
‏const pick=f=>ORD.filter(n=>f(R(n),n));

‏function rangesCompact(list){
‏  return D.floors.map((fl,i)=>{
‏    const a=ORD.filter(n=>FL[n]===i),out=[];let g=[];
‏    for(const n of[...a,null]){
‏      if(n&&list.includes(n))g.push(n);
‏      else{if(g.length>2)out.push(`${g[0]}-${g.at(-1)}`);else out.push(...g);g=[]}
    }
‏    return out.length?`${fl[0]}: ${out.join('، ')}`:'';
‏  }).filter(Boolean).join('\n');
}

‏function bossBuckets(){
‏  const buckets={crit:[],high:[],med:[]};
‏  for(const n of ORD){
‏    const r=R(n),q=issues(n),cs=q.cs,hs=q.hs,parts=[];
‏    if(q.hasHeat)parts.push(`سخان معلّق (${hs.isViol?'مخالفة '+hs.total+' مرات':hs.total+'/'+VIOL_AT})`);
‏    if(q.hasClean){
‏      const cn=safeNote(r.cn||'');
‏      const labels=[];
‏      if(r.c?.includes(1))labels.push('وسخة');
‏      if(r.c?.includes(0))labels.push('عدم ترتيب');
‏      if(cn)labels.push(cn);
‏      if(!labels.length&&q.tonight)labels.push('وسخة');
‏      if(labels.length)parts.push(`${labels.join(' / ')} (${cs.isViol?'مخالفة '+cs.total+' مرات':cs.total+'/'+VIOL_AT})`);
    }
‏    if(q.hasTrans){
‏      const tn=safeNote(r.tn||'');
‏      parts.push(`تحويل ${TRANS[r.t][0]}${tn?' ('+tn+')':''}`);
    }
‏    if(!parts.length)continue;
‏    let tier='med';
‏    if(cs.isViol||hs.isViol||q.tonight||(q.hasHeat&&q.hasClean))tier='crit';
‏    else if(q.hasHeat||q.hasDirty||cs.isWarn||hs.isWarn)tier='high';
‏    const sc=(tier==='crit'?100:tier==='high'?50:20)+(cs.isViol||hs.isViol?50:0)+(q.tonight?40:0)+(q.hasHeat?15:0)+(q.hasDirty?10:0)+Math.max(cs.total,hs.total)*3;
‏    const tag=q.tonight?' *(متابعة الليلة)*':'';
‏    buckets[tier].push({n,sc,txt:`• *${n}* — ${parts.join(' + ')}${tag}`});
  }
‏  for(const k of['crit','high','med'])buckets[k].sort((a,b)=>b.sc-a.sc||(+a.n)-(+b.n));
‏  return buckets;
}

‏function deltaShort(){
‏  const p=D.hist.at(-1);if(!p)return'';
‏  const s=stats(),bits=[];
‏  if(s.comp!=null&&p[8]!=null)bits.push(`الالتزام ${sign(s.comp-p[8])}`);
‏  if(p[5]!=null&&s.wait!==p[5])bits.push(`المعلّق ${sign(s.wait-p[5])}`);
‏  return bits.length?`\nعن السابقة: ${bits.join(' | ')}`:'';
}

‏function confText(){
‏  const list=confList();if(!list.length)return'';
‏  const taken=list.filter(c=>c.st!=='returned'),ret=list.filter(c=>c.st==='returned');
‏  let out=`*سجل السخانات (مصادرة / ترجيع) - ${D.site}*\n`;
‏  if(taken.length)out+=`\n✅ *تم المصادرة (${taken.length})*\n`+taken.map(c=>`• *${c.n}*${c.f?` (${c.f})`:''} — ${fmtTime(c.t)}${c.note?' — '+c.note:''}`).join('\n')+'\n';
‏  if(ret.length)out+=`\n↩️ *تم الترجيع (${ret.length})*\n`+ret.map(c=>`• *${c.n}*${c.f?` (${c.f})`:''} — ${fmtTime(c.retAt||c.t)}${c.retNote?' — '+c.retNote:(c.note?' — '+c.note:'')}`).join('\n');
‏  return out.trim();
}

‏const REP={
‏  boss(){
‏    const s=stats(),lock=pick(r=>r.s==='lock'),b=bossBuckets();
‏    const takenR=pick(r=>r.h==='taken'),retR=pick(r=>r.h==='returned'),baskR=pick(r=>r.h==='basket');
‏    let out=`*ملخص جولة - ${D.site}*\n${fmtTime(D.round.t)}\n`;
‏    out+=`المفحوص: ${s.visited}/${s.total} (${s.cov}%) | الالتزام: ${pcT(s.comp)} | مقفلة: ${lock.length}\n`;
‏    if(b.crit.length)out+=`\n🔴 *مخالفات (3+) / عاجل (${b.crit.length})*\n${b.crit.map(x=>x.txt).join('\n')}\n`;
‏    if(b.high.length)out+=`\n🟠 *أولوية عالية (${b.high.length})*\n${b.high.map(x=>x.txt).join('\n')}\n`;
‏    if(b.med.length)out+=`\n🟡 *ملاحظات بسيطة (${b.med.length})*\n${b.med.map(x=>x.txt).join('\n')}\n`;
‏    if(!b.crit.length&&!b.high.length&&!b.med.length)out+=`\n✅ لا توجد ملاحظات نظافة أو سخانات معلّقة.\n`;
‏    const hs=[];
‏    if(s.wait)hs.push(`${s.wait} معلّق`);
‏    if(takenR.length)hs.push(`تم المصادرة (${takenR.length}): ${takenR.join('، ')}`);
‏    if(retR.length)hs.push(`تم الترجيع (${retR.length}): ${retR.join('، ')}`);
‏    if(baskR.length)hs.push(`بالسبت (${baskR.length}): ${baskR.join('، ')}`);
‏    if(hs.length)out+=`\n*السخانات:* ${hs.join(' | ')}`;
‏    if(lock.length)out+=`\n*المقفلة:*\n${rangesCompact(lock)}`;
‏    out+=deltaShort();
‏    return out.trim();
  },
‏  worker(){
‏    const pestViol=ORD.filter(n=>pestStats(n).isViol);
‏    const tonight=ORD.filter(n=>issues(n).tonight&&!pestViol.includes(n));
‏    const p=ORD.filter(n=>R(n).p&&!pestViol.includes(n)&&!tonight.includes(n));
‏    const again=revs('pest').filter(v=>v.again===D.round.id&&!R(v.n).p&&!pestViol.includes(v.n)&&!tonight.includes(v.n)&&v.n in FL).map(v=>v.n);
‏    const m=pick(r=>r.m),w=pick(r=>r.wn);
‏    if(!pestViol.length&&!tonight.length&&!p.length&&!again.length&&!m.length&&!w.length)return'';
‏    let out=`*أعمال العامل - ${D.site}*\n${fmtTime(D.round.t)}\n`;
‏    if(pestViol.length)out+=`\n🔴 *مخالفة مبيد متكررة (3+) / بار بار سپرے (${pestViol.length})*\n${pestViol.map(n=>`• *${n}* — ${pestStats(n).total} مرات`).join('\n')}\n`;
‏    if(tonight.length)out+=`\n🔴 *عاجل الليلة / آج رات لازمی (${tonight.length})*\n${tonight.map(n=>`• *${n}* — وسخة + مبيد / گندگی + سپرے`).join('\n')}\n`;
‏    if(p.length)out+=`\n🧴 *مبيد / سپرے (${p.length})*\n${p.map(n=>`${n} (${pestStats(n).total}/${VIOL_AT})`).join('، ')}\n`;
‏    if(again.length)out+=`\n🔄 *إعادة مبيد / دوبارہ سپرے (${again.length})*\n${again.join('، ')}\n`;
‏    if(m.length)out+=`\n🔧 *صيانة / مرمت (${m.length})*\n${m.join('، ')}\n`;
‏    if(w.length)out+=`\n📝 *ملاحظات / ہدایات*\n${w.map(n=>`• ${n}: ${softPest(R(n).wn)}`).join('\n')}\n`;
‏    out+=`\nالرد: ✓ تم / ہو گیا • ✕ لم يتم + السبب / نہیں ہوا + وجہ`;
‏    return out.trim();
  }
};
‏const repText=()=>REP[rep]().trim();

/* ===== الإشعارات ===== */
‏let tT;
‏function toast(m,withUndo=false){
‏  const t=$('#toast'),ub=$('#toastUndo'),rb=$('#toastRedo');
‏  $('#toastMsg').textContent=m;
‏  const showU=withUndo&&undoS.length>0,showR=withUndo&&redoS.length>0;
‏  ub.hidden=!showU;rb.hidden=!showR;
‏  t.classList.add('on');clearTimeout(tT);
‏  tT=setTimeout(()=>t.classList.remove('on'),(showU||showR)?5500:2600);
}
‏function reject(m){
‏  toast(m);try{navigator.vibrate?.([35,35,35])}catch{}
‏  const target=$('#dlg').open?$('#dlg'):$('#doorCard');
‏  if(target){target.classList.remove('shake');void target.offsetWidth;target.classList.add('shake')}
‏  return false;
}
‏const b=(a,t,c='',on)=>`<button data-a="${a}" class="${c}"${on===undefined?'':` aria-pressed="${!!on}"`}>${t}</button>`;

/* مربع غرفة نظيف بدون ليبل نصي — اللون وحده + عداد صغير للمخالفة أو التكدّس */
‏const cell=n=>{
‏  const p=prio(n),q=issues(n);
‏  const cls=p.tier?'p-'+p.tier:'';
‏  const maxV=Math.max(q.cs.isViol?q.cs.total:0,q.hs.isViol?q.hs.total:0,q.ps.isViol?q.ps.total:0);
‏  const dot=maxV?`<i class="cnt" title="مخالفة (${maxV})">${maxV}</i>`:(p.tonight?`<i class="cnt" title="الليلة">!</i>`:(p.count>=2?`<i class="cnt">${p.count}</i>`:''));
‏  return`<button data-a="go:${n}" class="${cls} ${n===P.cur?'cur':''}"${n===P.cur?' aria-current="true"':''} aria-label="غرفة ${n}">${n}${dot}</button>`;
};

‏const VIEW={
‏  round(){
‏    const n=P.cur,r=R(n),f=FL[n],p=prio(n),q=issues(n),cs=q.cs,hs=q.hs,ps=q.ps;
‏    const fRooms=ORD.filter(x=>FL[x]===f),fIdx=fRooms.indexOf(n)+1;
‏    const fWait=fRooms.filter(x=>R(x).h==='wait');
‏    const dn=due().filter(v=>v.n in FL);
‏    const mine=['pest','clean'].map(k=>D.rev[k+n]).filter(v=>v&&v.due<=today());

‏    const fl=D.floors.map((x,i)=>{
‏      const a=ORD.filter(z=>FL[z]===i),v=a.filter(z=>R(z).v).length;
‏      const hasCrit=a.some(z=>prio(z).tier==='crit');
‏      return`<button data-a="floor:${i}" class="fl-chip" aria-pressed="${i===f}">${hasCrit?'<i class="crit-dot"></i>':''}${esc(x[0])} <b>${v}/${a.length}</b></button>`;
‏    }).join('');

‏    const tg=[];
‏    if(cs.isViol)tg.push(['tonight',`مخالفة نظافة (${cs.total})`]);
‏    else if(cs.active)tg.push([cs.isWarn?'warn':'',`نظافة (${cs.total}/${VIOL_AT})`]);

‏    if(hs.isViol)tg.push(['tonight',`مخالفة سخان (${hs.total})`]);
‏    else if(hs.pending)tg.push([hs.isWarn?'warn':'',`سخان معلّق (${hs.total}/${VIOL_AT})`]);

‏    if(ps.isViol)tg.push(['tonight',`مخالفة مبيد (${ps.total})`]);
‏    else if(ps.active)tg.push([ps.isWarn?'warn':'',`مبيد (${ps.total}/${VIOL_AT})`]);

‏    if(q.tonight)tg.push(['tonight','الليلة: وسخة + مبيد']);
‏    if(r.s==='ok')tg.push(['','سليمة']);
‏    if(r.s==='lock')tg.push(['','مقفلة']);
‏    if(r.c?.includes(1)&&!q.tonight)tg.push(['','وسخة']);
‏    if(r.c?.includes(0))tg.push(['','عدم ترتيب']);
‏    if(r.cn)tg.push(['','ملاحظة']);
‏    if(r.h&&r.h!=='wait')tg.push([r.h==='returned'?'ret':'',HEAT[r.h][1]+(hs.hist&&!hs.isViol?` (${hs.total})`:'')]);
‏    if(r.m)tg.push(['','صيانة']);
‏    if(r.t)tg.push(['','تحويل '+TRANS[r.t][0]]);
‏    if(r.wn)tg.push(['','ملاحظة عامل']);

‏    const leftCount=ORD.filter(z=>!R(z).v).length,pace=paceLabel(leftCount);
‏    const animCls=animDir==='next'?'anim-next':animDir==='prev'?'anim-prev':'';animDir='';

‏    return`<div id="round">
‏      <div class="alerts-row">
‏        ${dn.length?`<div class="banner"><span>مراجعات مستحقة: ${dn.length}</span>${b('tab:rev','عرض')}</div>`:''}
‏        ${fWait.length?`<div class="banner heat"><span>سخانات معلّقة في ${esc(D.floors[f][0])}: ${fWait.length}</span>${b('floorheat','تسوية / ترجيع')}</div>`:''}
‏      </div>

‏      <section class="door-card" id="doorCard" data-mood="${p.tier}">
‏        <span class="swipe-hint r" id="hintR" aria-hidden="true"></span>
‏        <span class="swipe-hint l" id="hintL" aria-hidden="true"></span>

‏        <div class="door-top">
‏          <div class="scroll fl">${fl}</div>
‏          <div class="door-meta">
‏            <span>${fIdx}/${fRooms.length} • ${esc(D.floors[f][0])}${pace?' • '+pace:''}</span>
‏            ${p.tier==='crit'?`<span class="prio-pill">${q.anyViol?'مخالفة 3+':(q.tonight?'عاجل الليلة':'حرج ×'+p.count)}</span>`
‏              :(r.v&&leftCount?`<button class="pill-btn" data-a="nextfree">${ico('next','ic-sm')}أقرب متبقية</button>`:`<span>${leftCount?leftCount+' متبقية':'اكتملت'}</span>`)}
‏          </div>
‏        </div>

‏        <div class="plate">
‏          <button class="nav-arr" data-a="step:-1" aria-label="السابقة">${ico('arrR')}</button>
‏          <button class="num-wrap ${animCls}" id="plateNum" data-a="jump" aria-label="غرفة ${n}، بحث أو سحب">
‏            <span class="num-txt">${n}</span>
‏            <span class="num-sub">${ico('search','ic-sm')} نظافة: ${cs.total}/${VIOL_AT} • سخان: ${hs.total}/${VIOL_AT}${ps.total?` • مبيد: ${ps.total}`:''}</span>
‏          </button>
‏          <button class="nav-arr" data-a="step:1" aria-label="التالية">${ico('arrL')}</button>
‏        </div>

‏        <div class="door-bot">
‏          <div class="tags">${tg.map(t=>`<span class="tag-pill ${t[0]}">${esc(t[1])}</span>`).join('')||'<span class="tag-pill">لم تُسجّل</span>'}</div>
‏          ${mine.map(v=>`<div class="rev-inline"><span>مراجعة ${v.k==='pest'?'مبيد':'نظافة'}</span><span class="row" style="gap:5px">${b('rdone:'+v.k+n,'خلصت','p-ok')}${b('rmore:'+v.k+n,'باقي','p-med')}</span></div>`).join('')}
‏        </div>
‏      </section>

‏      <div class="cells ${P.map?'map':'scroll'}" id="strip">${fRooms.map(cell).join('')}</div>

‏      <div class="acts">
‏        <button data-a="st:ok" class="big p-ok" aria-pressed="${r.s==='ok'}">${ico('ok','ic-lg')}سليمة</button>
‏        <button data-a="st:lock" class="big p-lock" aria-pressed="${r.s==='lock'}">${ico('lock','ic-lg')}مقفلة</button>
‏        <button data-a="sheet:clean" class="${cs.isViol||q.tonight?'p-crit':(r.c?.includes(1)||r.cn?'p-high':(r.c?.includes(0)?'p-med':''))}" aria-pressed="${dirty(r)}">${ico('clean')}نظافة</button>
‏        <button data-a="sheet:heat" class="${hs.isViol?'p-crit':(r.h==='wait'?'p-high':(r.h==='taken'?'p-ok':(r.h==='returned'?'p-ret':'')))}" aria-pressed="${!!r.h}">${ico('heat')}سخان</button>
‏        <button data-a="pest" class="${ps.isViol||q.tonight?'p-crit':(r.p?'p-high':'')}" aria-pressed="${!!r.p}">${ico('pest')}مبيد</button>
‏        <button data-a="maint" class="${r.m?'p-high':''}" aria-pressed="${!!r.m}">${ico('maint')}صيانة</button>
‏        <button data-a="pin" class="sm" aria-pressed="${P.pin}">${ico('pin','ic-sm')}${P.pin?'مثبّت':'تلقائي'}</button>
‏        <button data-a="map" class="sm" aria-pressed="${P.map}">${ico('map','ic-sm')}الخريطة</button>
‏        <button data-a="sheet:notes" class="sm" aria-pressed="${!!(r.cn||r.wn)}">${ico('note','ic-sm')}ملاحظات</button>
‏        <button data-a="sheet:more" class="sm">${ico('more','ic-sm')}المزيد</button>
‏      </div>
‏    </div>`;
  },

‏  rev(){
‏    const one=v=>{
‏      const d=dayDiff(v.due,today()),pest=v.k==='pest',days=pest?PEST_DAYS:D.cleanDays;
‏      const st=pest?pestStats(v.n):cleanStats(v.n);
‏      const cntLbl=pest?`مبيد: ${st.total}/${VIOL_AT}`:`نظافة: ${st.total}/${VIOL_AT}`;
‏      return`<div class="item">
‏        <div class="row"><b class="rm" style="${st.isViol?'color:var(--crit-bg)':''}">${v.n}</b><span class="dim">${esc(D.floors[FL[v.n]]?.[0]||'')}</span><span class="g ${d<=0||st.isViol?'late':'dim'}">${st.isViol?'مخالفة • ':''}${d<0?'متأخرة '+(-d)+' ي':d===0?'اليوم':'بعد '+d+' ي • '+fmtDay(v.due)}</span><span class="${st.isViol?'late':'dim'}">${cntLbl}</span></div>
‏        <div class="row" style="margin-top:8px">${b('go:'+v.n,ico('door','ic-sm')+'فتح','ghost')}${b('rdone:'+v.k+v.n,'خلصت','g p-ok')}${b('rmore:'+v.k+v.n,`باقي (+${days} ي)`,'g '+(st.isViol?'p-crit':'p-med'))}</div>
‏        <div class="row" style="margin-top:8px"><input type="text" data-rn="${v.k+v.n}" value="${esc(v.note)}" maxlength="300" placeholder="ملاحظة المراجعة" aria-label="ملاحظة مراجعة ${v.n}"></div>
‏      </div>`;
    };
‏    const list=(k,t,iconName)=>{
‏      const arr=revs(k),dueN=arr.filter(v=>v.due<=today()).length;
‏      return`<div class="card"><h2><span>${ico(iconName,'ic-sm')} ${t} (${arr.length})</span>${dueN?`<span class="late" style="font-size:13px">${dueN} مستحقة</span>`:''}</h2>${arr.map(one).join('')||'<p class="dim">لا توجد مراجعات.</p>'}</div>`;
    };
‏    return`<div class="wrap">${list('pest','مراجعة المبيد','pest')}${list('clean','مراجعة النظافة','clean')}
‏      <div class="card" style="margin-top:12px"><h2>مدة مراجعة النظافة</h2>
‏        <div class="seg">${[5,6].map(d=>`<button data-a="days:${d}" aria-pressed="${D.cleanDays===d}">${d} أيام</button>`).join('')}</div>
‏      </div></div>`;
  },

‏  rep(){
‏    const s=stats(),t=repText(),w=pick(r=>r.h==='wait'),rows=[...D.hist,...(s.visited?[histRow()]:[])];
‏    const cList=confList(),takenN=cList.filter(c=>c.st!=='returned').length,retN=cList.filter(c=>c.st==='returned').length;
‏    return`<div class="wrap">
‏      <div class="kpi-grid">
‏        <div class="kpi-card k-crit"><b>${s.viols}</b><span>مخالفات (3+)</span></div>
‏        <div class="kpi-card"><b>${pcT(s.comp)}</b><span>الالتزام</span></div>
‏        <div class="kpi-card"><b>${s.visited}/${s.total}</b><span>التغطية</span></div>
‏        <div class="kpi-card"><b>${s.wait}</b><span>معلّق</span></div>
‏      </div>

‏      <div class="seg">
‏        <button data-a="rep:boss" aria-pressed="${rep==='boss'}">المدير (عربي)</button>
‏        <button data-a="rep:worker" aria-pressed="${rep==='worker'}">العامل (عربي + أردو)</button>
‏      </div>

‏      ${t?`<pre class="rep-box" id="out" dir="rtl" tabindex="0">${esc(t)}</pre>
‏        <div class="row">
‏          <button data-a="copy" class="g main">${ico('copy','ic-sm')}نسخ لواتساب</button>
‏          <button data-a="share" class="g ghost">${ico('share','ic-sm')}مشاركة</button>
‏          <a class="btn g p-ok" id="wa" data-a="wa" target="_blank" rel="noopener">واتساب</a>
‏        </div>`
‏      :`<div class="card" style="margin-top:10px;text-align:center"><p class="dim">لا توجد طلبات للعامل حاليًا.</p></div>`}

‏      ${w.length&&rep==='boss'?`<div class="card" style="margin-top:12px"><h2>سخانات معلّقة (${w.length})</h2>
‏        ${w.map(n=>{const hs=heatStats(n);return`<div class="item"><div class="row"><b class="rm" style="${hs.isViol?'color:var(--crit-bg)':''}">${n}</b><span class="dim g">${fmtTime(R(n).ht)} • ${hs.total}/${VIOL_AT}</span>${b('hq:taken:'+n,'مصادرة','p-ok')}${b('hq:basket:'+n,'بالسبت','p-med')}${b('hq:returned:'+n,'ترجيع','p-ret')}</div></div>`}).join('')}</div>`:''}

‏      ${rep==='boss'&&cList.length?`<div class="card" style="margin-top:12px">
‏        <h2><span>سجل المصادرة والترجيع</span><span class="dim" style="font-size:12.5px">${takenN} مصادَر • ${retN} مرجّع</span></h2>
‏        <div class="conf-chips">${cList.slice(0,12).map(c=>`<button class="conf-chip${c.st==='returned'?' is-ret':''}" data-a="sheet:conflog">${c.st==='returned'?'↩️':'✅'} ${c.n}<small>${c.st==='returned'?'مرجّع':'مصادَر'}</small></button>`).join('')}</div>
‏        <div class="row" style="margin-top:6px">
‏          ${b('sheet:conflog','إدارة وترجيع السخانات','g main')}
‏          ${b('copyconf',ico('copy','ic-sm')+'نسخ السجل','ghost')}
‏        </div>
‏      </div>`:''}

‏      <div class="card" style="margin-top:12px">
‏        <h2><span>الأداء</span>
‏          <div class="seg" style="width:150px"><button data-a="chartmode:comp" aria-pressed="${chartMode==='comp'}">الالتزام</button><button data-a="chartmode:cleanP" aria-pressed="${chartMode==='cleanP'}">النظافة</button></div>
‏        </h2>
‏        ${rows.length>1?`<svg id="chart" class="chart-svg" role="img" aria-label="رسم تطور النسب"></svg><p class="dim" id="tip">اضغط على نقطة للتفاصيل.</p>`:'<p class="dim">يظهر الرسم بعد جولتين.</p>'}
‏        ${rows.length?`<details><summary>السجل (${rows.length})</summary><table><thead><tr><th>الجولة</th><th>الالتزام</th><th>النظافة</th><th>معلّق</th><th>مسوّى</th></tr></thead><tbody>${rows.slice().reverse().map(h=>`<tr><td>${fmtTime(h[0])}</td><td>${pcT(h[8])}</td><td>${pcT(h[9])}</td><td>${h[5]}</td><td>${h[6]+h[7]}</td></tr>`).join('')}</tbody></table></details>`:''}
‏      </div>

‏      <div class="row" style="margin-top:16px">
‏        <button data-a="newround" class="g hot">إنهاء الجولة وبدء جديدة</button>
‏      </div>
‏    </div>`;
  },

‏  set(){
‏    const cList=confList(),takenN=cList.filter(c=>c.st!=='returned').length,retN=cList.filter(c=>c.st==='returned').length;
‏    return`<div class="wrap">
‏      <div class="card"><h2>المظهر</h2>
‏        <div class="theme-pill">${[['auto','تلقائي'],['light','فاتح'],['dark','داكن']].map(x=>`<button data-a="theme:${x[0]}" aria-pressed="${(P.theme||'auto')===x[0]}">${x[1]}</button>`).join('')}</div>
‏      </div>

‏      <div class="card" style="margin-top:12px"><h2>الأدوار والغرف (${ORD.length})</h2>
‏        <p class="dim">مثال: 201-219 أو 701-708 (النظافة والسخان منفصلان عند العدّ).</p>
‏        ${D.floors.map((f,i)=>`<div class="fr"><input type="text" data-f="${i}:0" value="${esc(f[0])}" maxlength="30" aria-label="اسم الدور"><input type="text" data-f="${i}:1" value="${esc(f[1])}" dir="ltr" maxlength="200" aria-label="غرف ${esc(f[0])}">${b('fdel:'+i,ico('trash','ic-sm'),'')}</div>`).join('')}
‏        <div class="row" style="margin-top:8px">${b('fadd','إضافة دور','g')}${b('confirmrooms',P.rooms?'معتمد':'اعتماد العدد','g'+(P.rooms?'':' main'))}</div>
‏      </div>

‏      <div class="card" style="margin-top:12px"><h2>اسم السكن</h2>
‏        <div class="stack">
‏          <input type="text" data-s="site" value="${esc(D.site)}" maxlength="60" placeholder="بالعربي" aria-label="بالعربي">
‏          <input type="text" data-s="siteUr" value="${esc(D.siteUr)}" maxlength="60" placeholder="بالأردو (لتقرير العامل فقط)" aria-label="بالأردو">
‏        </div>
‏      </div>

‏      <div class="card" style="margin-top:12px"><h2>سجل المصادرة والترجيع (${cList.length})</h2>
‏        <p class="dim">${takenN} مصادَر • ${retN} تم الترجيع. محفوظ عبر الجولات (مختلف عن زر تراجع الأزرق).</p>
‏        <div class="row" style="margin-top:8px">
‏          ${b('sheet:conflog','إدارة السجل','g main')}
‏          ${cList.length?b('exportconfcsv',ico('dl','ic-sm')+'CSV السخانات','g'):''}
‏        </div>
‏      </div>

‏      <div class="card" style="margin-top:12px"><h2>درع العدالة</h2>
‏        <label class="chk"><input type="checkbox" id="shield" ${P.shield?'checked':''}><span>عدم خصم السخان من نسبة الالتزام عند وجود مبيد مفتوح (يبقى محسوبًا في عدّاد السخان)</span></label>
‏      </div>

‏      <div class="card" style="margin-top:12px"><h2>النسخ الاحتياطي المحلي</h2>
‏        <p class="dim">${storeOk?'محفوظ محليًا على هذا الجهاز مع آخر 12 خطوة تراجع.':'المتصفح يمنع الحفظ المحلي — صدّر نسخة JSON.'}</p>
‏        <div class="row" style="margin-top:8px">
‏          <button data-a="export" class="g">${ico('dl','ic-sm')}JSON</button>
‏          <button data-a="exportcsv" class="g">${ico('dl','ic-sm')}CSV</button>
‏          <label class="btn g" style="cursor:pointer">${ico('ul','ic-sm')}استرجاع<input type="file" id="file" accept=".json,application/json" style="position:absolute;opacity:0;width:1px;height:1px"></label>
‏        </div>
‏      </div>
‏    </div>`;
  }
};

‏function updateHeader(s,dn){
‏  const circ=91.1,off=circ-(circ*(s.cov/100));
‏  const rf=$('#ringFg');if(rf){rf.style.strokeDashoffset=off;rf.style.stroke=s.cov===100?'var(--ok-ink)':(s.crit?'var(--hot)':'var(--accent)')}
‏  $('#ringPct').textContent=s.cov+'%';
‏  $('#cov').textContent=`${s.visited}/${s.total}${s.viols?` • ${s.viols} مخالفة`:''}`;
‏  const ub=$('#undo');ub.disabled=!undoS.length;ub.innerHTML=ico('undo','ic-sm')+(undoS.length?`تراجع (${undoS.length})`:'تراجع');
‏  const sb=document.querySelector('[data-a=jump]');if(sb)sb.innerHTML=ico('search');
‏  $('#nav').innerHTML=[
‏    ['round','الجولة','door'],
‏    ['rev','المراجعات','clock'],
‏    ['rep','التقارير','chart'],
‏    ['set','الإعدادات','gear']
‏  ].map(t=>`<button data-a="tab:${t[0]}"${tab===t[0]?' aria-current="page"':''}>${ico(t[2])}${t[0]==='rev'&&dn?`<span class="badge">${dn}</span>`:''}<span>${t[1]}</span></button>`).join('');
}

‏function setWa(){
‏  const w=$('#wa');if(!w)return;
‏  const txt=repText(),u='https://wa.me/?text='+encodeURIComponent(txt);
‏  w.hidden=!txt||u.length>=12000;
‏  if(!w.hidden)w.href=u;
}

‏function render(){
‏  applyTheme();
‏  const v=$('#view'),y=v.scrollTop,same=v.dataset.t===tab;v.dataset.t=tab;
‏  v.innerHTML=ORD.length||tab==='set'?VIEW[tab]():`<div class="wrap"><div class="card"><p>أضف الأدوار من الإعدادات.</p></div></div>`;
‏  v.scrollTop=same?y:0;
‏  updateHeader(stats(),due().length);
‏  if(tab==='round'){
‏    for(const q of['#strip .cur','.fl [aria-pressed=true]']){
‏      const c=$(q);if(c){const p=c.parentElement,a=c.getBoundingClientRect(),z=p.getBoundingClientRect();p.scrollLeft+=a.left+a.width/2-z.left-z.width/2}
    }
  }
‏  if(tab==='rep'){setWa();drawChart()}
}

‏function drawChart(){
‏  const el=$('#chart');if(!el)return;
‏  const s=stats(),idx=chartMode==='cleanP'?9:8;
‏  const rows=[...D.hist,...(s.visited?[histRow()]:[])].filter(h=>h[idx]!=null).slice(-14);
‏  if(rows.length<2)return;
‏  const W=Math.max(el.clientWidth||300,260),H=165,padR=40,padL=14,top=14,bot=128;
‏  const x=i=>W-padR-i*(W-padR-padL)/(rows.length-1);
‏  const y=v=>top+(100-Math.max(0,Math.min(100,v)))*(bot-top)/100;
‏  const stroke=chartMode==='cleanP'?'var(--ok-ink)':'var(--accent)';
‏  let dLine=`M ${x(0).toFixed(1)} ${y(rows[0][idx]).toFixed(1)}`;
‏  for(let i=1;i<rows.length;i++){
‏    const mx=((x(i-1)+x(i))/2).toFixed(1);
‏    dLine+=` C ${mx} ${y(rows[i-1][idx]).toFixed(1)}, ${mx} ${y(rows[i][idx]).toFixed(1)}, ${x(i).toFixed(1)} ${y(rows[i][idx]).toFixed(1)}`;
  }
‏  const dArea=`${dLine} L ${x(rows.length-1).toFixed(1)} ${bot} L ${x(0).toFixed(1)} ${bot} Z`;
‏  el.setAttribute('viewBox',`0 0 ${W} ${H}`);
‏  el.innerHTML=`<defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${stroke}" stop-opacity=".28"/><stop offset="100%" stop-color="${stroke}" stop-opacity="0"/></linearGradient></defs>`
‏    +[0,50,100].map(v=>`<line x1="${padL}" x2="${W-padR+4}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" stroke-dasharray="${v===50?'4 4':''}"/><text x="${W-2}" y="${y(v)+4}" direction="ltr" text-anchor="end">${v}%</text>`).join('')
‏    +`<path d="${dArea}" fill="url(#cg)"/><path d="${dLine}" fill="none" stroke="${stroke}" stroke-width="2.6" stroke-linecap="round"/>`
‏    +rows.map((h,i)=>`<g data-tip="${i}" tabindex="0" role="button"><circle cx="${x(i)}" cy="${y(h[idx])}" r="18" fill="transparent"/><circle cx="${x(i)}" cy="${y(h[idx])}" r="${i===rows.length-1?6:4.5}" fill="${stroke}" stroke="var(--surface)" stroke-width="2.2"/></g>`).join('')
‏    +`<text x="${W-padR}" y="${H-6}" text-anchor="start">الأقدم</text><text x="${padL}" y="${H-6}" text-anchor="end">الأحدث</text>`;
‏  el.onpointerover=el.onclick=el.onfocusin=e=>{const g=e.target.closest('[data-tip]');if(g){const h=rows[g.dataset.tip];$('#tip').textContent=`${fmtTime(h[0])} • الالتزام ${pcT(h[8])} • النظافة ${pcT(h[9])}`}};
}

‏function filterMatch(n){
‏  const r=R(n),p=prio(n),q=issues(n);
‏  if(jFilter==='viol'&&!q.anyViol)return false;
‏  if(jFilter==='crit'&&p.tier!=='crit')return false;
‏  if(jFilter==='high'&&p.tier!=='high')return false;
‏  if(jFilter==='med'&&p.tier!=='med')return false;
‏  if(jFilter==='taken'&&r.h!=='taken'&&!roomActiveConf(n).length)return false;
‏  if(jFilter==='returned'&&r.h!=='returned'&&!roomReturnedConf(n).length)return false;
‏  if(jFilter==='todo'&&r.v)return false;
‏  if(jFilter==='lock'&&p.tier!=='lock')return false;
‏  if(jQuery){
‏    const s=latin(jQuery).trim().toLowerCase();
‏    if(![n,D.floors[FL[n]][0],r.cn||'',r.wn||'',r.tn||''].join(' ').toLowerCase().includes(s))return false;
  }
‏  return true;
}
‏function jumpResultsHtml(){
‏  return D.floors.map((f,i)=>{
‏    const all=ORD.filter(n=>FL[n]===i),vis=all.filter(filterMatch);
‏    if(!vis.length)return'';
‏    const pct=all.length?Math.round(all.filter(n=>R(n).v).length/all.length*100):0;
‏    return`<div style="margin-top:10px"><div class="row" style="justify-content:space-between"><b>${esc(f[0])}</b><span class="dim">${vis.length} • ${pct}%</span></div><div class="fl-progress"><i style="width:${pct}%"></i></div><div class="cells map full">${vis.map(cell).join('')}</div></div>`;
‏  }).filter(Boolean).join('')||'<p class="dim" style="text-align:center;padding:18px 0">لا توجد غرف مطابقة.</p>';
}

‏const SHEET={
‏  clean:n=>{
‏    const r=R(n),hasMess=!!r.c?.includes(0),hasDirty=!!r.c?.includes(1),hasPest=pestOpen(n),cs=cleanStats(n);
‏    const nextN=cs.active?cs.total:cs.hist+1;
‏    const willTonight=hasPest&&(hasDirty||!!r.cn);
‏    const lt=P.lastCleanTags||[],same=lt.length&&JSON.stringify([...(r.c||[])].sort())===JSON.stringify([...lt].sort());
‏    return`<div class="grab"></div><h2>نظافة ${n} <span class="dim" style="font-size:13px">(نظافة فقط: ${nextN}/${VIOL_AT})</span></h2>
‏      ${nextN>=VIOL_AT?`<div class="banner crit" style="margin-bottom:8px"><span>مخالفة نظافة (${nextN} مرات) — مستقلة عن السخان</span></div>`:(willTonight?`<div class="banner crit" style="margin-bottom:8px"><span>عاجل الليلة: وسخة + مبيد</span></div>`:(hasPest?`<div class="banner heat" style="margin-bottom:8px"><span>تنبيه: اختيار «وسخة» يرفعها لأولوية الليلة</span></div>`:''))}
‏      ${lt.length&&!same?`<button data-a="applylast" class="ghost" style="width:100%;font-size:13.5px;min-height:40px">${ico('copy','ic-sm')}مثل السابقة (${lt.map(i=>TAGS[i][0]).join(' + ')})</button>`:''}
‏      <div class="clean-opts">
‏        <button data-a="tag:0" class="opt-mess" aria-pressed="${hasMess}">عدم ترتيب<small>أولوية بسيطة</small></button>
‏        <button data-a="tag:1" class="opt-dirty ${hasPest||nextN>=VIOL_AT?'is-crit':''}" aria-pressed="${hasDirty}">وسخة<small>${hasPest?'الليلة (مع مبيد)':'أولوية عالية'}</small></button>
‏      </div>
‏      <div class="row">${dirty(r)?b('clearclean','مسح','ghost'):''}${b('cleannote',ico('note','ic-sm')+'ملاحظة','g')}${b('cleanok',P.pin?'تم':'تم، التالية','g main')}</div>`;
  },
‏  heat:n=>{
‏    const hs=heatStats(n),nextN=hs.active?hs.total:hs.hist+1,cf=roomConf(n);
‏    const activeCf=cf.filter(c=>c.st!=='returned').length,retCf=cf.filter(c=>c.st==='returned').length;
‏    return`<div class="grab"></div><h2>سخان ${n} <span class="dim" style="font-size:13px">(سخان فقط: ${nextN}/${VIOL_AT})</span></h2>
‏      ${nextN>=VIOL_AT?`<div class="banner crit" style="margin-bottom:8px"><span>مخالفة سخان (${nextN} مرات) — مستقلة عن النظافة</span></div>`:''}
‏      <div class="stack">${Object.entries(HEAT).map(([k,h])=>b('heat:'+k,h[0]+' '+h[1],R(n).h===k?'main':(k==='taken'?'p-ok':(k==='returned'?'p-ret':(k==='wait'&&nextN>=VIOL_AT?'p-crit':'p-high'))),R(n).h===k)).join('')}</div>
‏      <p class="dim" style="margin-top:8px">${R(n).ht?`رُصد ${fmtTime(R(n).ht)} • `:''}«تم الترجيع» يعني إعادة السخان المصادَر لصاحبه (وليس زر «تراجع» الأزرق).</p>
‏      ${cf.length?`<div class="row" style="margin-top:8px;justify-content:space-between"><span class="dim">مصادَر: ${activeCf} • مرجّع: ${retCf}</span>${b('sheet:conflog','فتح السجل','ghost')}</div>`:''}`;
  },
‏  conflog:()=>{
‏    const all=confList();
‏    const list=all.filter(c=>confFilter==='all'||(confFilter==='returned'?c.st==='returned':c.st!=='returned'));
‏    const takenN=all.filter(c=>c.st!=='returned').length,retN=all.filter(c=>c.st==='returned').length;
‏    return`<div class="grab"></div><h2>سجل المصادرة والترجيع (${all.length})</h2>
‏      <div class="seg tri" style="margin-bottom:8px">
‏        <button data-a="cfilter:all" aria-pressed="${confFilter==='all'}">الكل (${all.length})</button>
‏        <button data-a="cfilter:taken" aria-pressed="${confFilter==='taken'}">مصادَر (${takenN})</button>
‏        <button data-a="cfilter:returned" aria-pressed="${confFilter==='returned'}">مرجّع (${retN})</button>
‏      </div>
‏      ${all.length?`<div class="row" style="margin-bottom:8px">
‏        ${b('copyconf',ico('copy','ic-sm')+'نسخ لواتساب','g main')}
‏        ${b('exportconfcsv',ico('dl','ic-sm')+'CSV','ghost')}
‏      </div>
‏      <div class="conf-list">${list.length?list.map(c=>`<div class="conf-item${c.st==='returned'?' is-ret':''}">
‏        <div class="row" style="justify-content:space-between">
‏          <div class="row" style="gap:7px">
‏            <button data-a="go:${c.n}" class="${c.st==='returned'?'p-ret':'p-high'}" style="min-height:34px;padding:2px 10px;font-size:15px;font-weight:700">${c.n}</button>
‏            <div>
‏              <div style="font-size:13px;font-weight:700">${esc(c.f||'')} • ${c.st==='returned'?'تم الترجيع':'مصادَر'}</div>
‏              <div class="dim" style="font-size:11.5px">مصادرة: ${fmtTime(c.t)}${c.retAt?` • ترجيع: ${fmtTime(c.retAt)}`:''}</div>
‏            </div>
‏          </div>
‏          <div class="row" style="gap:5px">
‏            ${c.st==='returned'?b(`unretconf:${c.id}`,'إعادة لمصادَر','ghost'):b(`retconf:${c.id}`,'↩️ ترجيع','p-ret')}
‏            ${b(`delconf:${c.id}`,ico('trash','ic-sm'),'ghost')}
‏          </div>
‏        </div>
‏        <input type="text" data-cnote="${c.id}" value="${esc(c.st==='returned'?c.retNote:c.note)}" maxlength="200" placeholder="${c.st==='returned'?'ملاحظة الترجيع…':'ملاحظة المصادرة (نوع السخان مثلًا)…'}" aria-label="ملاحظة ${c.n}">
‏      </div>`).join(''):'<p class="dim" style="text-align:center;padding:12px 0">لا توجد سجلات هنا.</p>'}</div>
‏      <div class="stack">${b('close','إغلاق')}</div>`
‏      :`<p class="dim">لا توجد سخانات مصادرة أو مرجّعة بعد.</p><div class="stack">${b('close','إغلاق')}</div>`}`;
  },
‏  floorheat:()=>{
‏    const f=FL[P.cur],list=ORD.filter(q=>FL[q]===f&&R(q).h==='wait');
‏    return`<div class="grab"></div><h2>سخانات ${esc(D.floors[f][0])} (${list.length})</h2>
‏      ${list.length?list.map(n=>{const hs=heatStats(n);return`<div class="item"><div class="row"><b class="rm">${n}</b><span class="dim g">${fmtTime(R(n).ht)} • ${hs.total}/${VIOL_AT}</span>${b('hq:taken:'+n,'مصادرة','p-ok')}${b('hq:basket:'+n,'بالسبت','p-med')}${b('hq:returned:'+n,'ترجيع','p-ret')}</div></div>`}).join(''):'<p class="dim">تمت التسوية.</p>'}
‏      <div class="stack">${b('close','إغلاق')}</div>`;
  },
‏  notes:n=>`<div class="grab"></div><h2>ملاحظات ${n}</h2>
‏    ${[['cn','نظافة (في ملخص المدير)'],['wn','للعامل (تصل كما كتبتها)']].map(x=>`<p style="margin-top:10px"><label for="n-${x[0]}" style="font-size:13.5px;font-weight:600">${x[1]}</label><textarea id="n-${x[0]}" data-n="${x[0]}" maxlength="300">${esc(R(n)[x[0]])}</textarea></p>`).join('')}
‏    <p class="dim">أي رقم من 9 خانات فأكثر يُحجب تلقائيًا.</p>
‏    <div class="stack">${b('close','تم','main')}</div>`,
‏  more:n=>{
‏    const cs=cleanStats(n),hs=heatStats(n),ps=pestStats(n),rec=getRec(n),cf=roomConf(n);
‏    return`<div class="grab"></div><h2>غرفة ${n}</h2>
‏      <div class="card" style="background:var(--surface2);border:0;margin-bottom:10px">
‏        <div class="step-row">
‏          <div><b>سجل النظافة (مخالفة عند ${VIOL_AT})</b><div class="dim">الحالي مع الجولة: ${cs.total}${cs.isViol?' (مخالفة)':''}</div></div>
‏          <div class="stepper">${b(`adj:${n}:cl:-1`,'−')}<b>${rec.cl||0}</b>${b(`adj:${n}:cl:1`,'+')}</div>
‏        </div>
‏        <div class="step-row">
‏          <div><b>سجل السخان (مخالفة عند ${VIOL_AT})</b><div class="dim">الحالي مع الجولة: ${hs.total}${hs.isViol?' (مخالفة)':''}</div></div>
‏          <div class="stepper">${b(`adj:${n}:ht:-1`,'−')}<b>${rec.ht||0}</b>${b(`adj:${n}:ht:1`,'+')}</div>
‏        </div>
‏        <div class="step-row">
‏          <div><b>سجل المبيد (مخالفة عند ${VIOL_AT})</b><div class="dim">الحالي مع الجولة: ${ps.total}${ps.isViol?' (مخالفة)':''}</div></div>
‏          <div class="stepper">${b(`adj:${n}:pm:-1`,'−')}<b>${rec.pm||0}</b>${b(`adj:${n}:pm:1`,'+')}</div>
‏        </div>
‏        <div class="step-row">
‏          <div><b>مصادرة / ترجيع السخانات</b><div class="dim">مصادَر: ${cf.filter(c=>c.st!=='returned').length} • مرجّع: ${cf.filter(c=>c.st==='returned').length}</div></div>
‏          ${b('sheet:conflog','السجل','ghost')}
‏        </div>
‏        ${rec.cl||rec.ht||rec.pm?`<div style="margin-top:8px">${b('resetrec:'+n,'تصفير عدّادات الغرفة','ghost')}</div>`:''}
‏      </div>
‏      <p style="font-weight:600;font-size:14px">طلب تحويل</p>
‏      <div class="clean-opts">${Object.entries(TRANS).map(([k,t])=>b('trans:'+k,t[0],'opt-mess',R(n).t===k)).join('')}</div>
‏      ${R(n).t?`<textarea data-n="tn" maxlength="300" placeholder="تفاصيل التحويل" aria-label="تفاصيل التحويل">${esc(R(n).tn)}</textarea>`:''}
‏      <div class="stack">${b('wipe',ico('trash','ic-sm')+'مسح تسجيل الجولة الحالية','ghost')}${b('close','تم','main')}</div>`;
  },
‏  jump:()=>`<div class="grab"></div><h2>خريطة الأولويات</h2>
‏    <input type="search" id="jsearch" value="${esc(jQuery)}" placeholder="رقم غرفة أو ملاحظة…" aria-label="بحث عن غرفة" autocomplete="off">
‏    <div class="fchips">${[['all','الكل'],['viol','مخالفات (3+)'],['crit','عاجل/الليلة'],['high','عالية'],['med','بسيطة'],['taken','مصادَر'],['returned','تم الترجيع'],['todo','متبقية'],['lock','مقفلة']].map(x=>`<button data-a="jfilter:${x[0]}" aria-pressed="${jFilter===x[0]}">${x[1]}</button>`).join('')}</div>
‏    <div class="legend"><span><i class="l-crit"></i>مخالفة 3+/مركّب</span><span><i class="l-high"></i>عالية</span><span><i class="l-med"></i>بسيطة</span><span><i class="l-ok"></i>سليمة</span><span><i class="l-lock"></i>مقفلة</span></div>
‏    <div id="jresults">${jumpResultsHtml()}</div>
‏    <div class="stack">${b('close','إغلاق')}</div>`,
‏  ask:()=>`<div class="grab"></div><h2>${esc(sheet.title)}</h2>${sheet.html}<div class="stack">${sheet.btns.map((x,i)=>b('ans:'+i,x[0],x[2]||'')).join('')}</div>`
};

‏let noteSnap=false;
‏function open(t,x){
‏  if(t==='jump'){jQuery='';jFilter='all'}
‏  sheet={t,...x};noteSnap=false;
‏  const d=$('#dlg');d.innerHTML=SHEET[t](P.cur);if(!d.open)d.showModal();
‏  if(t==='jump')setTimeout(()=>{const s=$('#jsearch');if(s)s.focus()},120);
}
‏const redraw=()=>{if(sheet)$('#dlg').innerHTML=SHEET[sheet.t](P.cur)};
‏const close=()=>$('#dlg').close();
‏const ask=(title,html,btns)=>open('ask',{title,html,btns});
‏$('#dlg').addEventListener('close',()=>{
‏  if(noteSnap){
‏    const r=D.round.rooms[P.cur];
‏    if(r){for(const k of['cn','wn','tn'])if(r[k])r[k]=noIds(r[k].trim());if(r.cn)delete r.s}
‏    tidy(P.cur);syncReview('clean',P.cur,dirty(R(P.cur)));save();
  }
‏  noteSnap=false;sheet=null;render();
});
‏$('#dlg').addEventListener('click',e=>{if(e.target===e.currentTarget)close()});

‏async function copy(t){
‏  try{await navigator.clipboard.writeText(t);return true}catch{}
‏  const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.append(a);a.select();
‏  let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok;
}
‏function dlFile(name,content,type){
‏  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));
‏  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5e3);
}
‏function compare(d){
‏  impD=d;
‏  const c=x=>{const o=D,p=[...ORD],q=FL;D=x;index();const s=stats(),n=revs().length,m=ORD.length;D=o;ORD=p;FL=q;return[fmtTime(x.round.t),m,s.visited,s.wait,(x.conf||[]).length,n]};
‏  const keep=P.cur,a=c(D),z=c(d);P.cur=keep;
‏  ask('استبدال بيانات الجهاز؟',`<table><thead><tr><th></th><th>الحالي</th><th>الملف</th></tr></thead><tbody>${['بداية الجولة','عدد الغرف','زيارات','سخان معلّق','سجل السخانات','مراجعات'].map((l,i)=>`<tr><td>${l}</td><td>${a[i]}</td><td>${z[i]}</td></tr>`).join('')}</tbody></table>`,[
    ['استبدال',()=>{snap('استرجاع ملف');D=impD;index();resume();P.rooms=true;save();toast('تم الاسترجاع',true)},'hot'],
    ['إلغاء',()=>{}]
  ]);
}

/* ===== السحب للتنقل ===== */
‏let sw=null;
‏document.addEventListener('pointerdown',e=>{
‏  const card=e.target.closest('#doorCard');if(!card||e.button!==0)return;
‏  if(e.target.closest('button')&&!e.target.closest('#plateNum'))return;
‏  sw={x0:e.clientX,y0:e.clientY,dx:0,active:false};
});
‏document.addEventListener('pointermove',e=>{
‏  if(!sw)return;
‏  const dx=e.clientX-sw.x0,dy=e.clientY-sw.y0;
‏  if(!sw.active){
‏    if(Math.abs(dx)>12&&Math.abs(dx)>Math.abs(dy)*1.2)sw.active=true;
‏    else if(Math.abs(dy)>18){sw=null;return}
‏    else return;
  }
‏  sw.dx=dx;
‏  const plate=$('#plateNum');if(plate){plate.style.transition='none';plate.style.transform=`translateX(${dx*0.52}px) rotate(${dx*0.012}deg)`}
‏  const idx=ORD.indexOf(P.cur),hr=$('#hintR'),hl=$('#hintL');
‏  const pct=Math.min(1,Math.max(0,(Math.abs(dx)-18)/65));
‏  if(hr){hr.textContent=`${ORD[(idx-1+ORD.length)%ORD.length]} →`;hr.style.opacity=dx<-18?pct:0}
‏  if(hl){hl.textContent=`← ${ORD[(idx+1)%ORD.length]}`;hl.style.opacity=dx>18?pct:0}
});
‏function endSwipe(){
‏  if(!sw)return;
‏  const{active,dx}=sw;sw=null;
‏  const plate=$('#plateNum'),hr=$('#hintR'),hl=$('#hintL');
‏  if(hr)hr.style.opacity=0;if(hl)hl.style.opacity=0;
‏  if(!active)return;
‏  suppressClickUntil=Date.now()+280;
‏  if(Math.abs(dx)>=58){step(dx>0?1:-1);buzz();render()}
‏  else if(plate){plate.style.transition='transform .28s var(--spring)';plate.style.transform=''}
}
‏document.addEventListener('pointerup',endSwipe);
‏document.addEventListener('pointercancel',endSwipe);

/* ===== الأوامر ===== */
‏let lastTap=0;
‏const buzz=()=>{try{navigator.vibrate?.(14)}catch{}};
‏function done(n,label){
‏  buzz();
‏  if(!P.pin&&R(n).v)goNext(n,label?`${n} • ${label}`:'');
‏  else if(label)toast(`${n} • ${label}`,true);
}
‏const ACT={
‏  undo,redo,
‏  tab(t){tab=t;render()},
‏  rep(t){rep=t;render()},
‏  chartmode(m){chartMode=m;render()},
‏  step(d){step(+d);render()},
‏  go(n){P.cur=n;savePrefs();tab='round';if(sheet)close();else render()},
‏  nextfree(){const x=nearestFree(P.cur);if(x){animDir=ORD.indexOf(x)<ORD.indexOf(P.cur)?'prev':'next';P.cur=x;savePrefs();render()}else toast('اكتملت كل الغرف')},
‏  floor(i){const a=ORD.filter(n=>FL[n]===+i);if(a.length)P.cur=a.find(n=>!R(n).v)||a[0];savePrefs();render()},
‏  floorheat(){open('floorheat')},
‏  jump(){open('jump')},
‏  jfilter(f){jFilter=f;document.querySelectorAll('.fchips button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.a==='jfilter:'+f));const jr=$('#jresults');if(jr)jr.innerHTML=jumpResultsHtml()},
‏  cfilter(f){confFilter=f;redraw()},
‏  sheet(t){open(t)},
‏  close,
‏  theme(v){
‏    const modes=['auto','light','dark'];
‏    P.theme=v||modes[(modes.indexOf(P.theme||'auto')+1)%3];
‏    savePrefs();applyTheme();
‏    if(tab==='set')render();else toast(P.theme==='light'?'فاتح':P.theme==='dark'?'داكن':'تلقائي');
  },
‏  st(s){const n=P.cur,res=setStatus(n,s);if(res)done(n,res==='cleared'?'أُلغيت':s==='ok'?'سليمة':'مقفلة');render()},
‏  pest(){
‏    const n=P.cur,was=!!R(n).p;
‏    edit(n,r=>{r.p=r.p?0:1;if(r.s==='lock')delete r.s},`${n} • ${was?'إلغاء مبيد':'مبيد'}`);
‏    const q=issues(n);
‏    done(n,R(n).p?(q.ps.isViol?`مخالفة مبيد (${q.ps.total})`:(q.tonight?'عاجل الليلة (وسخة + مبيد)':`مبيد (${q.ps.total}/${VIOL_AT})`)):'أُلغي المبيد');
‏    render();
  },
‏  maint(){const n=P.cur,was=!!R(n).m;edit(n,r=>{r.m=r.m?0:1;if(r.s==='lock')delete r.s},`${n} • ${was?'إلغاء صيانة':'صيانة'}`);done(n,R(n).m?'صيانة':'أُلغيت الصيانة');render()},
‏  pin(){P.pin=!P.pin;savePrefs();render();toast(P.pin?'مثبّت':'تلقائي')},
‏  map(){P.map=!P.map;savePrefs();render()},
‏  tag(i){toggleTag(P.cur,+i);redraw()},
‏  applylast(){
‏    const lt=P.lastCleanTags||[];if(!lt.length)return;
‏    edit(P.cur,r=>{r.c=[...new Set([...(r.c||[]),...lt])].sort((a,b)=>a-b);delete r.s},`${P.cur} • نسخ نظافة السابقة`);redraw();
  },
‏  clearclean(){edit(P.cur,r=>{delete r.c;delete r.cn},`${P.cur} • مسح النظافة`);redraw()},
‏  cleannote(){open('notes')},
‏  cleanok(){
‏    const n=P.cur,r=R(n);
‏    if(r.c?.length){P.lastCleanTags=[...r.c];savePrefs()}
‏    if(dirty(r)){
‏      const q=issues(n),cs=q.cs;
‏      const lbl=cs.isViol?`مخالفة نظافة (${cs.total})`:(q.tonight?'عاجل الليلة (وسخة + مبيد)':`نظافة (${cs.total}/${VIOL_AT})`);
‏      done(n,lbl);
    }
‏    close();
  },
‏  heat(k){
‏    const n=P.cur;
‏    if(setHeat(n,k)){
‏      if(R(n).h){
‏        const hs=heatStats(n);
‏        const msg=k==='wait'?(hs.isViol?`مخالفة سخان (${hs.total})`:`سخان (${hs.total}/${VIOL_AT})`):HEAT[k][1];
‏        done(n,msg);
      }
‏      close();
    }
  },
‏  hq(k,n){
‏    if(setHeat(n,k,false)){
‏      toast(`${n}: ${HEAT[k][1]}`,true);
‏      if(sheet?.t==='floorheat'){
‏        const f=FL[P.cur];
‏        if(!ORD.some(q=>FL[q]===f&&R(q).h==='wait'))close();else redraw();
‏      }else render();
    }
  },
‏  retconf(id){
‏    const c=(D.conf||[]).find(x=>x.id===id);if(!c)return;
‏    snap(`${c.n} • تم الترجيع`);
‏    c.st='returned';c.retAt=Date.now();
‏    if(c.rid===D.round.id&&D.round.rooms[c.n]){D.round.rooms[c.n].h='returned'}
‏    save();redraw();render();toast(`${c.n}: تم الترجيع`,true);
  },
‏  unretconf(id){
‏    const c=(D.conf||[]).find(x=>x.id===id);if(!c)return;
‏    snap(`${c.n} • إعادة لمصادَر`);
‏    c.st='taken';c.retAt=0;
‏    if(c.rid===D.round.id&&D.round.rooms[c.n]){D.round.rooms[c.n].h='taken'}
‏    save();redraw();render();toast(`${c.n}: عاد إلى مصادَر`,true);
  },
‏  delconf(id){
‏    const idx=(D.conf||[]).findIndex(x=>x.id===id);if(idx<0)return;
‏    const item=D.conf[idx];
‏    snap(`${item.n} • حذف سجل سخان`);
‏    D.conf.splice(idx,1);save();redraw();render();toast(`حُذف سجل ${item.n}`,true);
  },
‏  adj(n,field,delta){
‏    if(!['cl','ht','pm'].includes(field))return;
‏    snap(`${n} • تعديل عدّاد`);
‏    const rec=ensureRec(n);
‏    rec[field]=Math.max(0,Math.min(MAX_CNT,(rec[field]||0)+(+delta)));
‏    if(!rec.cl&&!rec.ht&&!rec.pm&&!rec.ok)delete D.rec[n];
‏    save();redraw();
  },
‏  resetrec(n){if(!D.rec[n])return;snap(`${n} • تصفير العدّادات`);delete D.rec[n];save();redraw();toast(`صُفّرت عدّادات ${n}`,true)},
‏  trans(k){const rem=R(P.cur).t===k;edit(P.cur,r=>{if(r.t===k){delete r.t;delete r.tn}else r.t=k},`${P.cur} • ${rem?'إلغاء تحويل':'تحويل '+TRANS[k][0]}`);redraw()},
‏  wipe(){
‏    const n=P.cur;
‏    if(D.round.rooms[n]){
‏      snap(`${n} • مسح الغرفة`);
‏      const ph=D.round.rooms[n].h;
‏      delete D.round.rooms[n];
‏      if(ph==='taken')syncConf(n,'untake');
‏      else if(ph==='returned')syncConf(n,'unreturn');
‏      syncReview('clean',n,false);syncReview('pest',n,false);save();toast(`مُسح ${n}`,true);
    }
‏    close();
  },
‏  rdone(id){reviewDone(id);render();toast('أُغلقت المراجعة',true)},
‏  rmore(id){reviewMore(id);render();toast('الموعد الجديد: '+fmtDay(D.rev[id].due),true)},
‏  days(d){snap(`مدة النظافة: ${d} أيام`);D.cleanDays=+d;save();render()},
‏  async copy(){toast(await copy(repText())?'نُسخ لواتساب':'تعذّر النسخ')},
‏  async copyconf(){const t=confText();if(t)toast(await copy(t)?'نُسخ سجل السخانات':'تعذّر النسخ')},
‏  async share(){
‏    const txt=repText();
‏    if(navigator.share){try{await navigator.share({title:'جولات السكن',text:txt});return}catch(e){if(e?.name==='AbortError')return}}
‏    toast(await copy(txt)?'نُسخ النص':'تعذّرت المشاركة');
  },
‏  wa(){copy(repText())},
‏  newround(){
‏    const s=stats(),left=s.total-s.visited,rv=revs().length;
‏    ask('بدء جولة جديدة؟',`<p>${left?`بقيت ${left} غرفة. `:''}تُحفظ عدّادات النظافة والسخان والمبيد كلٌ على حدة وسجل المصادرة والترجيع، وتنتقل السخانات المعلّقة (${s.wait}) معك.</p>${rv?`<label class="chk"><input type="checkbox" id="carry" checked><span>نقل المراجعات (${rv})</span></label>`:''}`,[
      ['بدء الجديدة',()=>{startRound($('#carry')?.checked??true);tab='round';toast('بدأت جولة جديدة',true)},'hot'],
      ['إلغاء',()=>{}]
    ]);
  },
‏  ans(i){sheet.btns[i][1]();close()},
‏  fadd(){snap('إضافة دور');const m=Math.max(0,...ORD.map(Number)),x=(Math.floor(m/100)+1)*100;D.floors.push(['دور '+x,`${x+1}-${x+10}`]);index();save();render()},
‏  fdel(i){if(D.floors.length<2)return toast('يلزم دور واحد على الأقل');snap('حذف دور');D.floors.splice(+i,1);index();save();render();toast('حُذف الدور',true)},
‏  confirmrooms(){P.rooms=true;savePrefs();toast('اعتُمد: '+ORD.length+' غرفة');tab='round';render()},
‏  export(){dlFile('sakan-'+today()+'.json',JSON.stringify(D),'application/json')},
‏  exportcsv(){
‏    const q=v=>`"${String(v??'').replace(/"/g,'""')}"`;
‏    const head=['الدور','الغرفة','الأولوية','مرات النظافة','مخالفة نظافة','مرات السخان','مخالفة سخان','مرات المبيد','حالة السخان','مصادرات','ترجيعات','الحالة','النظافة','صيانة','تحويل','ملاحظات'];
‏    const lines=[head.map(q).join(',')];
‏    for(const n of ORD){
‏      const r=R(n),p=prio(n),cs=cleanStats(n),hs=heatStats(n),ps=pestStats(n);
‏      lines.push([
‏        D.floors[FL[n]][0],n,p.label,cs.total,cs.isViol?'نعم':'',hs.total,hs.isViol?'نعم':'',ps.total,
‏        r.h?HEAT[r.h][1]:'',roomActiveConf(n).length,roomReturnedConf(n).length,
‏        r.s==='ok'?'سليمة':r.s==='lock'?'مقفلة':'',
‏        (r.c||[]).map(i=>TAGS[i][0]).join(' + '),r.m?'نعم':'',r.t?TRANS[r.t][0]:'',[r.cn,r.wn].filter(Boolean).join(' | ')
‏      ].map(q).join(','));
    }
‏    dlFile('sakan-'+today()+'.csv','\uFEFF'+lines.join('\n'),'text/csv;charset=utf-8');
  },
‏  exportconfcsv(){
‏    const list=confList();if(!list.length)return toast('السجل فارغ');
‏    const q=v=>`"${String(v??'').replace(/"/g,'""')}"`;
‏    const head=['الغرفة','الدور','الحالة','وقت المصادرة','وقت الترجيع','ملاحظة'];
‏    const lines=[head.map(q).join(',')];
‏    for(const c of list){
‏      lines.push([c.n,c.f||'',c.st==='returned'?'تم الترجيع':'مصادَر',fmtTime(c.t),c.retAt?fmtTime(c.retAt):'',c.st==='returned'?c.retNote:c.note].map(q).join(','));
    }
‏    dlFile('sakan-heaters-'+today()+'.csv','\uFEFF'+lines.join('\n'),'text/csv;charset=utf-8');
  }
};

‏document.addEventListener('click',e=>{
‏  const el=e.target.closest('[data-a]');if(!el||el.disabled||el.getAttribute('aria-disabled')==='true')return;
‏  if(el.id==='plateNum'&&Date.now()<suppressClickUntil){e.preventDefault();return}
‏  const[a,...x]=el.dataset.a.split(':');
‏  if(['st','pest','maint','heat','cleanok'].includes(a)){
‏    const t=Date.now();if(t-lastTap<260)return;lastTap=t;
  }
‏  ACT[a]?.(...x,e);
});
‏document.addEventListener('input',e=>{
‏  const t=e.target;
‏  if(t.id==='jsearch'){jQuery=t.value;const jr=$('#jresults');if(jr)jr.innerHTML=jumpResultsHtml();return}
‏  if(t.dataset.cnote){
‏    const c=(D.conf||[]).find(x=>x.id===t.dataset.cnote);
‏    if(c){if(c.st==='returned')c.retNote=t.value;else c.note=t.value;save()}
‏    return;
  }
‏  const n=t.dataset.n;
‏  if(n){if(!noteSnap){snap(`${P.cur} • ملاحظة`);noteSnap=true}const r=D.round.rooms[P.cur]||={};if(!r.v)r.v=1;r[n]=t.value;save()}
‏  if(t.dataset.rn&&D.rev[t.dataset.rn]){D.rev[t.dataset.rn].note=t.value;save()}
‏  if(t.dataset.s){D[t.dataset.s]=t.value;save()}
});
‏document.addEventListener('change',async e=>{
‏  const t=e.target;
‏  if(t.dataset.cnote){
‏    const c=(D.conf||[]).find(x=>x.id===t.dataset.cnote);
‏    if(c){const clean=noIds(t.value.trim());if(c.st==='returned')c.retNote=clean;else c.note=clean;save()}
‏    return;
  }
‏  if(t.dataset.rn&&D.rev[t.dataset.rn]){D.rev[t.dataset.rn].note=noIds(t.value.trim());save()}
‏  if(t.id==='shield'){P.shield=t.checked;savePrefs()}
‏  if(t.dataset.f){
‏    const[i,k]=t.dataset.f.split(':');
‏    if(k==='1'&&!parseRooms(t.value).length){toast('اكتب مثل 201-219 أو 701-708');return render()}
‏    snap('تعديل الأدوار');D.floors[i][k]=k==='1'?latin(t.value.trim()):t.value.trim()||'دور';
‏    index();P.rooms=false;save();render();
  }
‏  if(t.id==='file'&&t.files[0]){
‏    try{compare(sanitize(JSON.parse(await t.files[0].text())))}
‏    catch{toast('ملف غير صالح')}
‏    t.value='';
  }
});
‏document.addEventListener('keydown',e=>{
‏  if(e.target.matches('input,textarea,select'))return;
‏  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'){e.preventDefault();return e.shiftKey?redo():undo()}
‏  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='y'){e.preventDefault();return redo()}
‏  if(tab!=='round'||$('#dlg').open||e.metaKey||e.ctrlKey||e.altKey)return;
‏  const k=e.key;
‏  if(k==='ArrowLeft'){step(1);render()}
‏  else if(k==='ArrowRight'){step(-1);render()}
‏  else if(k==='1')ACT.st('ok');
‏  else if(k==='2')ACT.st('lock');
‏  else if(k==='3')ACT.sheet('clean');
‏  else if(k==='4')ACT.sheet('heat');
‏  else if(k==='5')ACT.pest();
‏  else if(k==='6')ACT.maint();
‏  else if(k==='/'){e.preventDefault();open('jump')}
});
‏addEventListener('resize',()=>{if(tab==='rep')drawChart()});
‏let lock=null;
‏async function wake(){try{if(document.visibilityState==='visible'&&navigator.wakeLock&&(!lock||lock.released))lock=await navigator.wakeLock.request('screen')}catch{}}
‏document.addEventListener('visibilitychange',()=>{wake();if(document.visibilityState==='visible'&&!sheet&&!document.activeElement?.matches('input,textarea'))render()});
‏document.addEventListener('pointerdown',wake,{once:true});
‏try{navigator.storage?.persist?.().catch(()=>{})}catch{}

‏render();
‏</script>
‏</body>
‏</html>
'''

‏components.html(HTML, height=844, scrolling=False)

