# -*- coding: utf-8 -*-
"""
عالم الأبطال الصغار × التوأم الحي  (v15)
ملف واحد: انسخه كاملاً والصقه في app.py ثم شغّل:  streamlit run app.py

- وضع الأطفال (افتراضي): 6 مغامرات تفاعلية، بدون دخول وبدون فلوس حقيقية وبدون بيانات شخصية.
- وضع الكبار: خلف بوابة حسابية (توأم حي، مختبر، لقطة، ميدان، أدلة، حوكمة).
- كل شيء يعمل في المتصفح؛ الحفظ في localStorage على جهاز المستخدم فقط.
- روابط NFC:  ?room=304   (يُتحقق منها بنمط صارم قبل أي استعمال)
"""
import re
import streamlit as st

st.set_page_config(page_title="عالم الأبطال الصغار × التوأم الحي", page_icon="🌈",
                   layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"]{background:#070b18 !important}
header[data-testid="stHeader"], footer, [data-testid="stToolbar"], #MainMenu{display:none !important}
.block-container{padding:0 !important;max-width:100% !important}
iframe{border:0 !important;display:block}
</style>""", unsafe_allow_html=True)


def _param(name: str) -> str:
    try:
        v = st.query_params.get(name, "")
    except Exception:
        return ""
    if isinstance(v, list):
        v = v[0] if v else ""
    return str(v)


# قائمة بيضاء صارمة: لا يدخل في الصفحة إلا ما يطابق هذه الأنماط
_room = _param("room").strip()
ROOM = _room if re.fullmatch(r"[1-6][0-9]{2}", _room) else ""
_start = _param("start").strip().lower()
START = _start if _start in {"guard", "shop", "detect", "feel", "ask", "wait"} else "hub"

PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>عالم الأبطال الصغار × التوأم الحي — v15</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@500;700;800;900&display=swap" rel="stylesheet">
<style>
:root{--ink:#f8fafc;--mut:#94a3b8;--card:rgba(15,23,42,.78);--line:rgba(255,255,255,.14);--gold:#fbbf24;--mint:#34d399;--sky:#38bdf8;--rose:#fb7185;--vio:#a78bfa}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{background:#1e1b4b}html,body{margin:0;padding:0}
body{font-family:'Cairo','Segoe UI',Tahoma,sans-serif;color:var(--ink);min-height:100vh;overflow-x:hidden;background:#070b18;font-size:17px;line-height:1.6}
body.kids{background:linear-gradient(180deg,#1e1b4b 0%,#312e81 40%,#5b21b6 75%,#9d174d 100%) fixed}
body.adult{background:radial-gradient(circle at 50% -10%,#10213f 0%,#070b18 62%) fixed}
.aurora{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:0}
.aurora i{position:absolute;border-radius:50%;filter:blur(70px);opacity:.35;animation:drift 18s ease-in-out infinite alternate}
.aurora i:nth-child(1){width:380px;height:380px;background:#22d3ee;top:-80px;right:-60px}
.aurora i:nth-child(2){width:420px;height:420px;background:#f472b6;bottom:-120px;left:-80px;animation-delay:-6s}
.aurora i:nth-child(3){width:300px;height:300px;background:#facc15;top:40%;left:40%;opacity:.18;animation-delay:-11s}
@keyframes drift{to{transform:translate(40px,-30px) scale(1.15)}}
#app{position:relative;z-index:1;max-width:1040px;margin:0 auto;padding:10px 12px 90px}
button{font-family:inherit;color:inherit;cursor:pointer;border:0}
.btn{min-height:56px;padding:10px 18px;border-radius:20px;font-weight:900;font-size:1.05rem;background:rgba(255,255,255,.12);border:2px solid var(--line);transition:transform .08s,filter .15s}
.btn:active{transform:scale(.95)}.btn:hover{filter:brightness(1.15)}
.btn:focus-visible,[data-act]:focus-visible{outline:4px solid #fff;outline-offset:2px}
.btn.go{background:linear-gradient(135deg,#10b981,#34d399);color:#022c22;border-color:#a7f3d0}
.btn.sun{background:linear-gradient(135deg,#f59e0b,#fde047);color:#422006;border-color:#fef08a}
.btn.rose{background:linear-gradient(135deg,#e11d48,#fb7185);color:#fff1f2;border-color:#fecdd3}
.btn.sky{background:linear-gradient(135deg,#0284c7,#38bdf8);color:#04121f;border-color:#bae6fd}
.btn.big{min-height:72px;font-size:1.25rem;border-radius:26px}
.btn[disabled]{opacity:.4;cursor:not-allowed}
.card{background:var(--card);backdrop-filter:blur(10px);border:1.5px solid var(--line);border-radius:26px;padding:14px 16px;margin:10px 0}
.kids .card{background:rgba(23,20,70,.55);border-color:rgba(255,255,255,.35)}.kids .mut,.kids .tiny{color:#e0e7ff}.kids .btn:not(.go):not(.sun):not(.rose):not(.sky){background:rgba(23,20,70,.55)}.kids .btn.go,.kids .btn.sun,.kids .btn.rose,.kids .btn.sky{border-color:#fff}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.sp{justify-content:space-between}
.grid{display:grid;gap:10px}.g2{grid-template-columns:repeat(2,minmax(0,1fr))}.g3{grid-template-columns:repeat(3,minmax(0,1fr))}.g4{grid-template-columns:repeat(4,minmax(0,1fr))}.g5{grid-template-columns:repeat(5,minmax(0,1fr))}
@media(max-width:640px){.g4,.g5{grid-template-columns:repeat(2,minmax(0,1fr))}.g3.keep3{grid-template-columns:repeat(3,minmax(0,1fr))}.g3{grid-template-columns:repeat(2,minmax(0,1fr))}}
h1,h2,h3{margin:.2em 0;line-height:1.3}h2{font-size:1.35rem}h3{font-size:1.1rem}
.mut{color:var(--mut);font-size:.82rem}.tiny{font-size:.72rem;color:var(--mut)}
.pill{display:inline-block;padding:2px 11px;border-radius:99px;font-weight:800;font-size:.8rem;border:1.5px solid var(--line);background:rgba(255,255,255,.07)}
.top{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:8px 4px}
.logo{font-weight:900;font-size:1.15rem}
.stars{font-weight:900;color:var(--gold);font-size:1.15rem;background:rgba(0,0,0,.25);border-radius:99px;padding:3px 14px}
.hubgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
@media(max-width:640px){.hubgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
.island{position:relative;border-radius:28px;padding:14px 8px 12px;text-align:center;min-height:150px;font-weight:900;border:3px solid rgba(255,255,255,.55);box-shadow:0 8px 0 rgba(0,0,0,.25);transition:transform .1s}
.island:active{transform:translateY(5px);box-shadow:0 3px 0 rgba(0,0,0,.25)}
.island .em{font-size:2.8rem;display:block;animation:bob 3s ease-in-out infinite}
.island .nm{display:block;font-size:1.02rem;margin-top:2px;color:#fff}.island .st{display:block;font-size:1.1rem;margin-top:4px;letter-spacing:2px}
@keyframes bob{50%{transform:translateY(-6px) rotate(3deg)}}
.bubble{position:relative;background:#fff;color:#1e1b4b;border-radius:24px;padding:12px 16px;font-weight:800;font-size:1.05rem;box-shadow:0 6px 0 rgba(0,0,0,.18)}
.bubble:before{content:"";position:absolute;right:-10px;top:26px;border:10px solid transparent;border-left-color:#fff;border-right:0;transform:rotate(0)}
.say{background:#ede9fe;color:#4c1d95;border-radius:99px;padding:2px 10px;font-weight:900;font-size:.9rem;margin-inline-start:6px;min-height:32px}
.bar{height:16px;background:rgba(0,0,0,.3);border-radius:99px;overflow:hidden}.bar>i{display:block;height:100%;background:linear-gradient(90deg,#fde047,#fb923c);border-radius:99px;transition:width .5s}
.svgbox svg{width:100%;height:auto;display:block;border-radius:22px}
.win{cursor:pointer;transition:filter .15s}.win:hover{filter:brightness(1.35)}
@keyframes blink{50%{opacity:.35}}.blink{animation:blink 1s infinite}
@keyframes floaty{50%{transform:translateY(-7px)}}.floaty{animation:floaty 4s ease-in-out infinite;transform-box:fill-box}
@keyframes twinkle{50%{opacity:.2}}.twk{animation:twinkle 2.6s infinite}
@keyframes cloud{from{transform:translateX(-80px)}to{transform:translateX(720px)}}.cld{animation:cloud 70s linear infinite}
@keyframes pop{0%{transform:scale(.4);opacity:0}70%{transform:scale(1.12)}100%{transform:scale(1);opacity:1}}.pop{animation:pop .5s ease-out}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}
.tab{min-height:48px;padding:6px 12px;border-radius:16px;background:rgba(255,255,255,.07);border:1.5px solid var(--line);font-weight:900;font-size:.88rem}
.tab.on{background:rgba(52,211,153,.22);border-color:var(--mint);color:#fff}
input,select,textarea{font-family:inherit;font-size:1rem;background:#111a2e;color:#fff;border:1.5px solid var(--line);border-radius:14px;padding:10px 12px;min-height:48px;width:100%}
.kids input{background:#fff;color:#1e1b4b}
label{font-weight:800;font-size:.85rem;color:var(--mut);display:block;margin-bottom:3px}
.mock{background:#fff;color:#1f2937;border-radius:18px;padding:12px;font-weight:700;border:3px dashed #a78bfa}
.mock .b{display:inline-block;background:#16a34a;color:#fff;border-radius:10px;padding:6px 14px;font-weight:900;margin:3px}
.mock .b.gray{background:#e5e7eb;color:#6b7280;font-size:.7rem}
.opt{width:100%;text-align:right;min-height:64px;border-radius:20px;padding:10px 14px;font-weight:800;background:rgba(255,255,255,.14);border:2.5px solid rgba(255,255,255,.4);margin:5px 0}
.opt.ok{background:#16a34a;border-color:#bbf7d0}.opt.no{background:#be123c;border-color:#fecdd3}
#toast{position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:50;max-width:94vw}
#toast div{background:#0f172a;border:2px solid var(--gold);color:#fff;border-radius:18px;padding:10px 16px;font-weight:900;text-align:center;box-shadow:0 8px 30px rgba(0,0,0,.5)}
.tbl{width:100%;border-collapse:collapse;font-size:.8rem}.tbl th{background:rgba(255,255,255,.08);padding:5px 7px;text-align:right}.tbl td{padding:5px 7px;border-top:1px solid var(--line);vertical-align:top}
.feed{max-height:230px;overflow:auto;font-size:.76rem}.feed div{padding:5px 8px;border-bottom:1px solid var(--line)}
.kpi{background:rgba(0,0,0,.28);border:1.5px solid var(--line);border-radius:16px;padding:6px;text-align:center}.kpi b{display:block;font-size:1.05rem}.kpi small{color:var(--mut);font-size:.66rem}
canvas{max-width:100%}
.ring{transform:rotate(-90deg)}
.conf{position:fixed;inset:0;pointer-events:none;z-index:40;overflow:hidden}.conf i{position:absolute;top:-20px;font-style:normal;font-size:1.6rem;animation:fall 2.6s linear forwards}
@keyframes fall{to{transform:translateY(110vh) rotate(540deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body class="kids">
<div class="aurora"><i></i><i></i><i></i></div>
<div id="app" aria-live="polite"></div>
<div id="toast"></div>
<script>
"use strict";
/* ============ عالم الأبطال الصغار × التوأم الحي — v15 ============ */
const ROOM=(/^[1-6][0-9]{2}$/.test("__ROOM__")?"__ROOM__":"");
const START=(/^[a-z]{2,10}$/.test("__START__")?"__START__":"hub");
const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const AR=s=>String(s).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).trim();
const nf=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:1});
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const rnd=(a,b)=>a+Math.floor(Math.random()*(b-a+1));
const pick=a=>a[Math.floor(Math.random()*a.length)];
function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function hash(n){let x=Math.sin(n*12.9898+78.233)*43758.5453;return x-Math.floor(x)}

/* ---------- حفظ محلي (على جهاز المستخدم فقط) ---------- */
const KEY='sakan_v15';
let S={stars:2,done:{},voice:true,sound:true,lights:{},decisions:[],exps:[],offers:[],sales:[],gov:{},appUrl:'',wa:'',av:'🐻'};
try{const r=localStorage.getItem(KEY);if(r){const o=JSON.parse(r);if(o&&typeof o==='object')Object.assign(S,o)}}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}}
let V={mode:'kids',view:'hub',tab:'twin'},M={},POST=null,TM=[];
function clearTimers(){TM.forEach(clearInterval);TM=[]}

/* ---------- صوت ونطق ---------- */
let AC=null;
function beep(f,d,t){if(!S.sound)return;try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();const o=AC.createOscillator(),g=AC.createGain();o.type=t||'sine';o.frequency.value=f;g.gain.value=.07;o.connect(g);g.connect(AC.destination);o.start();g.gain.exponentialRampToValueAtTime(.0001,AC.currentTime+(d||.12));o.stop(AC.currentTime+(d||.12))}catch(e){}}
const ding=()=>{beep(660,.1);setTimeout(()=>beep(880,.16),90)};
const oops=()=>beep(200,.22,'triangle');
const tick=()=>beep(520,.05);
function speak(t){if(!S.voice||!window.speechSynthesis)return;try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(String(t).replace(/<[^>]+>/g,''));u.lang='ar-SA';u.rate=.9;speechSynthesis.speak(u)}catch(e){}}
let toastT=0;
function toast(t){const el=$('#toast');el.innerHTML='<div role="status">'+esc(t)+'</div>';clearTimeout(toastT);toastT=setTimeout(()=>{el.innerHTML=''},2800)}
function confetti(){const c=document.createElement('div');c.className='conf';c.setAttribute('aria-hidden','true');const em=['🎉','⭐','✨','🎈','💛','🌟'];let h='';for(let i=0;i<26;i++)h+='<i style="left:'+Math.random()*100+'%;animation-delay:'+Math.random()*.9+'s">'+em[i%6]+'</i>';c.innerHTML=h;document.body.appendChild(c);setTimeout(()=>c.remove(),3800)}
function fin(id,st){const old=S.done[id]||0,add=Math.max(0,st-old);if(add>0){S.done[id]=st;S.stars+=add;save();ding();if(st>=3)confetti();toast('🎉 +'+add+' نجمة! لأنك فكّرت وجرّبت')}else{toast('💪 تدريب حلو! نجومك محفوظة')}}

/* ---------- فن توليدي ---------- */
function bear(m,sz){m=m||'happy';sz=sz||84;const mo=m==='wow'?'<ellipse cx="50" cy="68" rx="6" ry="8" fill="#5b2c0e"/>':m==='think'?'<path d="M40 70 q10 -4 20 0" stroke="#5b2c0e" stroke-width="3" fill="none" stroke-linecap="round"/>':'<path d="M38 66 q12 13 24 0" stroke="#5b2c0e" stroke-width="3.5" fill="none" stroke-linecap="round"/>';
return '<svg viewBox="0 0 100 100" width="'+sz+'" height="'+sz+'" role="img" aria-label="الدب دبدوب" class="floaty"><circle cx="24" cy="24" r="13" fill="#b4793c"/><circle cx="76" cy="24" r="13" fill="#b4793c"/><circle cx="24" cy="24" r="6" fill="#f3c999"/><circle cx="76" cy="24" r="6" fill="#f3c999"/><circle cx="50" cy="52" r="38" fill="#c98a4b"/><ellipse cx="50" cy="63" rx="17" ry="13" fill="#f3c999"/><circle cx="37" cy="45" r="5" fill="#2b1608"/><circle cx="63" cy="45" r="5" fill="#2b1608"/><circle cx="38.6" cy="43.4" r="1.8" fill="#fff"/><circle cx="64.6" cy="43.4" r="1.8" fill="#fff"/><ellipse cx="50" cy="57" rx="5" ry="3.5" fill="#2b1608"/>'+mo+'</svg>'}
function guide(text,m){return '<div class="row" style="flex-wrap:nowrap;align-items:flex-start;gap:14px;margin:8px 0"><div style="flex:0 0 auto">'+bear(m,78)+'</div><div class="bubble" style="flex:1">'+text+' <button class="btn say" data-act="say" data-t="'+esc(text.replace(/<[^>]+>/g,''))+'" aria-label="اقرأ بصوت عالٍ" style="min-height:36px;padding:0 10px">🔊</button></div></div>'}
function skyCols(h){if(h<5||h>=20)return['#0b1030','#26337a',1];if(h<7)return['#4c2a7a','#f9a8a0',.5];if(h<17)return['#38bdf8','#bae6fd',0];return['#6d28d9','#fb923c',.4]}
function mural(h){
 const c=skyCols(h),night=c[2]>=1,isSun=h>=6&&h<18;
 const prog=isSun?(h-6)/12:((h>=18?h-18:h+6)/12);
 const sx=60+prog*480,sy=250-Math.sin(clamp(prog,0,1)*Math.PI)*190;
 let s='<svg viewBox="0 0 600 340" role="img" aria-label="لوحة المبنى الحي: السماء تتغير حسب الساعة"><defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="'+c[0]+'"/><stop offset="1" stop-color="'+c[1]+'"/></linearGradient></defs><rect width="600" height="340" fill="url(#sk)"/>';
 if(night||c[2]>0){for(let i=0;i<34;i++){s+='<circle class="twk" cx="'+(hash(i)*600).toFixed(0)+'" cy="'+(hash(i+99)*170).toFixed(0)+'" r="'+(1+hash(i+7)*1.8).toFixed(1)+'" fill="#fff" opacity="'+(night?.9:.35)+'" style="animation-delay:'+(hash(i+3)*3).toFixed(1)+'s"/>'}}
 s+=isSun?'<circle cx="'+sx+'" cy="'+sy+'" r="26" fill="#fde047"/><circle cx="'+sx+'" cy="'+sy+'" r="38" fill="#fde047" opacity=".25"/>':'<circle cx="'+sx+'" cy="'+sy+'" r="22" fill="#fefce8"/><circle cx="'+(sx+9)+'" cy="'+(sy-5)+'" r="19" fill="'+c[0]+'"/>';
 if(!night){s+='<g class="cld" opacity=".85"><ellipse cx="0" cy="60" rx="40" ry="14" fill="#fff"/><ellipse cx="22" cy="50" rx="24" ry="14" fill="#fff"/></g><g class="cld" style="animation-delay:-35s" opacity=".7"><ellipse cx="0" cy="105" rx="34" ry="11" fill="#fff"/><ellipse cx="-18" cy="96" rx="20" ry="11" fill="#fff"/></g>'}
 s+='<path d="M0 285 Q150 240 300 280 T600 270 L600 340 L0 340Z" fill="'+(night?'#14532d':'#22c55e')+'"/><path d="M0 310 Q200 280 400 312 T600 300 L600 340 L0 340Z" fill="'+(night?'#166534':'#16a34a')+'"/>';
 s+='<rect x="170" y="70" width="260" height="225" rx="10" fill="'+(night?'#334155':'#e2e8f0')+'"/><rect x="160" y="60" width="280" height="18" rx="6" fill="'+(night?'#1e293b':'#94a3b8')+'"/><text x="300" y="73" text-anchor="middle" font-size="12" font-weight="900" fill="#fff" font-family="Cairo,sans-serif">سكن جامعة ٣</text>';
 for(let r=0;r<4;r++)for(let k=0;k<5;k++){const i=r*5+k,x=190+k*47,y=92+r*46,occ=(i*7+3)%4===0,off=S.lights[i];
  const lit=night&&(occ||!off);const fill=lit?'#fde68a':(night?'#1e293b':'#7dd3fc');
  s+='<g class="win" data-act="win" data-i="'+i+'" role="button" tabindex="0" aria-label="نافذة '+(i+1)+'"><rect x="'+x+'" y="'+y+'" width="34" height="34" rx="6" fill="'+fill+'" stroke="'+(night?'#475569':'#64748b')+'" stroke-width="2"/>'+(occ&&night?'<circle cx="'+(x+17)+'" cy="'+(y+14)+'" r="6" fill="#92400e"/><rect x="'+(x+9)+'" y="'+(y+20)+'" width="16" height="12" rx="5" fill="#92400e"/>':'')+'</g>'}
 s+='<rect x="278" y="262" width="44" height="33" rx="8" fill="#92400e"/><circle cx="314" cy="280" r="2.5" fill="#fde047"/>';
 const nf2=Math.min(26,S.stars);for(let i=0;i<nf2;i++){const fx=20+hash(i+300)*560,fy=300+hash(i+500)*34,col=['#f472b6','#facc15','#fb7185','#c084fc','#fff'][i%5];if(fx>150&&fx<450&&fy<298)continue;s+='<g class="floaty" style="animation-delay:'+(hash(i)*4).toFixed(1)+'s"><line x1="'+fx.toFixed(0)+'" y1="'+(fy+8).toFixed(0)+'" x2="'+fx.toFixed(0)+'" y2="'+(fy+16).toFixed(0)+'" stroke="#15803d" stroke-width="2"/><circle cx="'+fx.toFixed(0)+'" cy="'+fy.toFixed(0)+'" r="6" fill="'+col+'"/><circle cx="'+fx.toFixed(0)+'" cy="'+fy.toFixed(0)+'" r="2.3" fill="#fde047"/></g>'}
 return s+'</svg>'}
function badge(id,col,em,on){return '<svg viewBox="0 0 80 90" width="64" height="72" aria-hidden="true" style="opacity:'+(on?1:.28)+'"><path d="M40 4 L72 20 V50 Q72 74 40 86 Q8 74 8 50 V20Z" fill="'+col+'" stroke="#fff" stroke-width="3"/><circle cx="40" cy="42" r="22" fill="rgba(255,255,255,.28)"/><text x="40" y="52" text-anchor="middle" font-size="26">'+em+'</text></svg>'}

/* ---------- الإطار العام ---------- */
const ACT={},INP={},KV={};
function render(){clearTimers();POST=null;document.body.className=V.mode==='kids'?'kids':'adult';
 const body=V.mode==='kids'?(KV[V.view]||KV.hub)():V.mode==='gate'?gateView():adultView();
 $('#app').innerHTML=topbar()+body;if(POST)POST()}
function topbar(){const lv=Math.floor(S.stars/6)+1;
 return '<div class="top"><span class="logo">'+(V.mode==='kids'?'🌈 عالم الأبطال الصغار':'🏙️ التوأم الحي — منصة الأبحاث والعمليات')+'</span><div class="row"><span class="stars">⭐ '+S.stars+'</span><span class="pill">مستوى '+lv+'</span>'+(V.mode==='kids'?'<button class="btn" data-act="gate" style="min-height:48px">🧑‍💼 للكبار</button>':'<button class="btn" data-act="tokids" style="min-height:48px">🧒 للأطفال</button>')+'</div></div>'}
document.addEventListener('click',e=>{const t=e.target.closest('[data-act]');if(!t)return;const f=ACT[t.dataset.act];if(f){f(t.dataset,t);}});
document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('g[data-act]')){e.preventDefault();e.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}});
document.addEventListener('input',e=>{const t=e.target.closest('[data-in]');if(!t)return;const f=INP[t.dataset.in];if(f)f(t.value,t,t.dataset)});
ACT.say=d=>speak(d.t);
ACT.home=()=>{V.view='hub';render();window.scrollTo(0,0)};
ACT.go=d=>{V.view=d.v;M[d.v]=null;render();window.scrollTo(0,0);speak(KV_INTRO[d.v]||'')};
ACT.voice=()=>{S.voice=!S.voice;save();render()};
ACT.sound=()=>{S.sound=!S.sound;save();render()};
ACT.tokids=()=>{V.mode='kids';V.view='hub';render();window.scrollTo(0,0)};
let KH=new Date().getHours();
INP.sun=v=>{KH=+v;const el=$('#mural');if(el)el.innerHTML=mural(KH);const l=$('#hl');if(l)l.textContent=KH+':00'};
ACT.win=d=>{const i=+d.i,c=skyCols(KH);if(c[2]<1){toast('🌞 الوقت نهار! حرّك الشمس لتصير ليل 🌙');return}
 const occ=(i*7+3)%4===0;if(occ){oops();toast('😴 فيه ساكن نايم داخل! ما نطفي ضوء غرفته');return}
 S.lights[i]=!S.lights[i];tick();save();$('#mural').innerHTML=mural(KH);
 let empties=0,off=0;for(let k=0;k<20;k++){if((k*7+3)%4!==0){empties++;if(S.lights[k])off++}}
 $('#lcount').textContent='💡 أطفأت '+off+' من '+empties+' نوافذ فاضية';
 if(off===empties&&!S.done.lights){fin('lights',1);$('#topstars')&&0;render()}};

/* ---------- الجزر ---------- */
const MISSIONS=[
 {id:'guard',nm:'حارس البناية',em:'🛠️',bg:'linear-gradient(160deg,#0ea5e9,#2563eb)'},
 {id:'shop',nm:'مقصف الأبطال',em:'🍋',bg:'linear-gradient(160deg,#f59e0b,#ea580c)'},
 {id:'detect',nm:'كاشف الحيل',em:'🕵️',bg:'linear-gradient(160deg,#a855f7,#6d28d9)'},
 {id:'feel',nm:'رحلة الشعور',em:'🎈',bg:'linear-gradient(160deg,#ec4899,#be185d)'},
 {id:'ask',nm:'اسأل صح',em:'🎤',bg:'linear-gradient(160deg,#10b981,#047857)'},
 {id:'wait',nm:'لعبة الصبر',em:'⏳',bg:'linear-gradient(160deg,#14b8a6,#0e7490)'}];
const KV_INTRO={guard:'رتّب خطوات البلاغ ثم تعلّم متى تنادي كبير',shop:'افتح مقصفك واختر السعر المناسب',detect:'دورك تكتشف الحيل في الشاشات',feel:'كيف نتذكر الأشياء؟ جرّب بنفسك',ask:'اختر السؤال الذكي',wait:'هل تشتري الحين أو تنتظر؟'};
function stars3(n){return '⭐'.repeat(n)+'<span style="opacity:.3">'+'⭐'.repeat(3-n)+'</span>'}
function back(){return '<button class="btn" data-act="home" style="min-height:48px">⬅️ الخريطة</button>'}
KV.hub=function(){
 const lv=Math.floor(S.stars/6),pc=Math.round((S.stars%6)/6*100);
 let empties=0,off=0;for(let k=0;k<20;k++){if((k*7+3)%4!==0){empties++;if(S.lights[k])off++}}
 let h=guide(ROOM?'أهلاً يا بطل غرفة '+esc(ROOM)+'! أنا دبدوب. اختر مغامرة، أو حرّك الشمس وأطفئ الأنوار الفاضية!':'أهلاً يا بطل! أنا دبدوب 🐻 اختر مغامرة. عندك نجمتين هدية، وكل ما جرّبت وفكّرت تكبر نجومك!','happy');
 h+='<div class="card"><div class="row sp"><b>⭐ الطريق للمستوى '+(lv+2)+'</b><span class="mut" dir="ltr">'+(S.stars%6)+' / 6</span></div><div class="bar" role="progressbar" aria-valuenow="'+pc+'" aria-valuemin="0" aria-valuemax="100"><i style="width:'+pc+'%"></i></div></div>';
 h+='<div class="card svgbox"><div id="mural">'+mural(KH)+'</div><div class="row sp" style="margin-top:8px"><label for="sunr" style="margin:0">☀️ حرّك الساعة: <b id="hl">'+KH+':00</b></label><span id="lcount" class="pill">💡 أطفأت '+off+' من '+empties+' نوافذ فاضية</span></div><input id="sunr" type="range" min="0" max="23" value="'+KH+'" data-in="sun" aria-label="ساعة اليوم" style="padding:0;accent-color:#fbbf24"><div class="tiny">في الليل: اضغط النوافذ الفاضية لتطفئها 🌙 (لا تطفئ نافذة فيها ساكن!). الورود تنبت تحت المبنى كلما كبرت نجومك 🌸</div></div>';
 h+='<div class="hubgrid">'+MISSIONS.map(m=>'<button class="island" data-act="go" data-v="'+m.id+'" style="background:'+m.bg+'"><span class="em">'+m.em+'</span><span class="nm">'+m.nm+'</span><span class="st">'+stars3(S.done[m.id]||0)+'</span></button>').join('')+'</div>';
 const all=MISSIONS.every(m=>(S.done[m.id]||0)>=1);
 h+='<div class="card"><b>🏅 أوسمتي</b><div class="row" style="justify-content:center;margin-top:6px">'+MISSIONS.map(m=>badge(m.id,['#2563eb','#ea580c','#7c3aed','#be185d','#047857','#0e7490'][MISSIONS.indexOf(m)],m.em,(S.done[m.id]||0)>=1)).join('')+badge('all','#ca8a04','🏆',all&&MISSIONS.every(m=>(S.done[m.id]||0)>=3))+'</div>'+(all?'<div class="mut" style="text-align:center">🎊 أنهيت كل المغامرات! أعد أي مغامرة لتصير خبيراً (٣ نجوم)</div>':'')+'</div>';
 h+='<div class="row" style="justify-content:center"><button class="btn" data-act="voice" aria-pressed="'+S.voice+'">'+(S.voice?'🔊 الصوت يقرأ: شغّال':'🔇 القراءة: مطفية')+'</button><button class="btn" data-act="sound" aria-pressed="'+S.sound+'">'+(S.sound?'🎵 المؤثرات: شغّالة':'🔕 المؤثرات: مطفية')+'</button></div><div class="tiny" style="text-align:center;margin-top:10px">لعبة بدون إنترنت وبدون فلوس حقيقية وبدون أسماء أو أرقام. كل شيء يُحفظ في جهازك فقط.</div>';
 return h};
/* ================= مغامرات الأطفال ================= */
function head(t,em){return '<div class="row sp" style="margin:6px 0">'+back()+'<h2>'+em+' '+t+'</h2></div>'}
function retryBtn(id){return '<button class="btn sun big" data-act="go" data-v="'+id+'">🔁 جرّب من جديد</button>'}

/* 1) حارس البناية */
const GCARDS=[['✍️','أكتب البلاغ (أو أقول لكبير)'],['📥','المشرف يستلم البلاغ'],['🔧','الفني يصلّح العطل'],['✅','أتأكد أن الصنبور انضبط']];
const GSIT=[['👃','ريحة غاز في المطبخ!',1,'الغاز خطير! نطلع بره وننادي كبير فوراً.'],['💧','الصنبور يقطر قطرة قطرة',0,'مزعج لكن مو خطير. بلاغ عادي يكفي.'],['⚡','شرارة من فيشة الكهرباء!',1,'الكهرباء خطر! ما نلمسها وننادي كبير الحين.'],['💡','اللمبة محروقة في الغرفة',0,'بلاغ عادي، والفني يغيّرها.']];
KV.guard=function(){
 const g=M.guard||(M.guard={ph:0,seq:[],sit:{},shuf:[2,0,3,1]});let h=head('حارس البناية','🛠️');
 if(g.ph===0){
  h+=guide('الصنبور في الحمام يقطر! 🚰 رتّب الخطوات من ١ إلى ٤. اضغط أول خطوة تصير.','think');
  h+='<div class="card"><div class="grid g4 keep3" style="grid-template-columns:repeat(4,1fr)">'+[0,1,2,3].map(i=>'<div class="kpi" style="min-height:62px"><b style="font-size:1.5rem">'+(g.seq[i]!==undefined?GCARDS[g.seq[i]][0]:'<span class="mut">'+(i+1)+'</span>')+'</b></div>').join('')+'</div></div>';
  h+=g.shuf.filter(i=>!g.seq.includes(i)).map(i=>'<button class="opt" data-act="gpick" data-i="'+i+'">'+GCARDS[i][0]+' '+GCARDS[i][1]+'</button>').join('');
  if(g.hint)h+='<div class="card" style="background:rgba(251,191,36,.2)">'+g.hint+'</div>';
 }else if(g.ph===1){
  h+=guide('ممتاز! كل بلاغ له طريق واضح، مثل طرد تتابعه 📦. الحين: متى نقول «كبير الحين!»؟','wow');
  h+=GSIT.map((s,i)=>{const a=g.sit[i];return '<div class="card"><div style="font-size:1.15rem;font-weight:900">'+s[0]+' '+s[1]+'</div>'+(a===undefined?'<div class="grid g2" style="margin-top:6px"><button class="btn rose" data-act="gsit" data-i="'+i+'" data-v="1">🚨 كبير الحين!</button><button class="btn sky" data-act="gsit" data-i="'+i+'" data-v="0">📝 بلاغ عادي</button></div>':'<div style="margin-top:6px;font-weight:800">'+((a==s[2])?'✅ صح! ':'🤔 فكّر مرة ثانية: ')+s[3]+'</div>')+'</div>'}).join('');
 }else{
  const ok=GSIT.filter((s,i)=>g.sit[i]==s[2]).length,st=1+(ok===4?2:ok>=3?1:0);
  h+=guide('أنت حارس شاطر! أخذت '+st+' نجمة لأنك رتّبت ورتبّت قراراتك. القاعدة الذهبية: <b>خطر = كبير فوراً</b>.','wow')+'<div class="card" style="text-align:center;font-size:2rem">'+stars3(st)+'</div><div class="row" style="justify-content:center">'+retryBtn('guard')+back()+'</div>'}
 return h};
ACT.gpick=d=>{const g=M.guard,i=+d.i;if(i===g.seq.length+0&&GCARDS[i]&&i===g.seq.length){g.seq.push(i);g.hint='';tick()}else{oops();g.hint=g.seq.length===0?'💭 فكّر: أول شي لازم أحد يعرف إن فيه مشكلة!':'💭 فكّر: مين يسوي الخطوة اللي بعد «'+GCARDS[g.seq.length][1]+'»؟'}
 if(g.seq.length===4){g.ph=1;ding()}render()};
ACT.gsit=d=>{const g=M.guard;g.sit[+d.i]=+d.v;(+d.v===GSIT[+d.i][2])?ding():oops();
 if(Object.keys(g.sit).length===4){const ok=GSIT.filter((s,i)=>g.sit[i]==s[2]).length;fin('guard',1+(ok===4?2:ok>=3?1:0));setTimeout(()=>{g.ph=2;render()},1800)}render()};
/* the ordering rule: the tapped index must equal the next step number */

/* 2) مقصف الأبطال */
const WEATHER=[['☀️','حار! الناس عطشانين',14],['🌤️','جو عادي',11],['🥶','بارد بالمرة',8]];
function expProfit(p,w){return 10*clamp(1-p/w,0,1)*(p-1)}
function bestPrice(w){let b=1,bv=-9;for(let p=1;p<=10;p++){const v=expProfit(p,w);if(v>bv){bv=v;b=p}}return[b,bv]}
KV.shop=function(){
 const s=M.shop||(M.shop={rd:1,w:pick(WEATHER),price:0,tests:3,msg:'',res:null,used:0,score:0,best:0,prof:0});let h=head('مقصف الأبطال','🍋');
 if(s.rd>3){const st=1+(s.used>0?1:0)+(s.score/s.best>=.8?1:0);
  h+=guide('انتهت ٣ أيام! ربحك الكلي <b>'+s.prof+'</b> عملة. لاحظ: الطقس يغيّر السعر الصح، والسؤال قبل البيع يقلل المخاطرة.','wow')+'<div class="card" style="text-align:center"><div style="font-size:2rem">'+stars3(st)+'</div><div class="mut">النجوم تقيس قراراتك (مو الحظ): جرّبت الأسئلة؟ '+(s.used>0?'✅':'❌')+' — اخترت أسعار قريبة من الأفضل؟ '+(s.score/s.best>=.8?'✅':'❌')+'</div></div><div class="row" style="justify-content:center">'+retryBtn('shop')+back()+'</div>';
  if(!s.fin){s.fin=1;fin('shop',st)}return h}
 const w=s.w;
 h+=guide('اليوم '+s.rd+' من ٣: '+w[0]+' '+w[1]+'. كل كوب يكلفك عملة. اختر سعر البيع! تقدر تسأل ٥ زباين قبل ما تبدأ (عندك '+s.tests+' أسئلة).','happy');
 h+='<div class="card"><div class="grid g5" style="grid-template-columns:repeat(5,1fr)">'+[1,2,3,4,5,6,7,8,9,10].map(p=>'<button class="btn '+(s.price===p?'sun':'')+'" data-act="shp" data-p="'+p+'" aria-pressed="'+(s.price===p)+'" style="padding:6px">'+p+'</button>').join('')+'</div><div class="mut" style="margin-top:6px">السعر المختار: <b>'+(s.price||'؟')+'</b> عملة</div></div>';
 h+='<div class="row" style="justify-content:center"><button class="btn sky" data-act="shtest" '+(s.price&&s.tests>0&&!s.res?'':'disabled')+'>🔍 اسأل ٥ زباين ('+s.tests+')</button><button class="btn go big" data-act="shopen" '+(s.price&&!s.res?'':'disabled')+'>🏪 افتح المقصف!</button></div>';
 if(s.msg)h+='<div class="card pop" style="background:rgba(56,189,248,.2)">'+s.msg+'</div>';
 if(s.res){const r=s.res;h+='<div class="card pop"><div style="font-size:1.3rem;font-weight:900">'+r.sold+' زبون اشتروا من ١٠ → ربح '+r.profit+' عملة</div><div class="mut">كان ممكن يطلع الربح بين <b>'+r.lo+'</b> و<b>'+r.hi+'</b> — لأن الزباين ما يتصرفون نفس الشي كل مرة! (اللعب فيه صدفة، والقرار الذكي هو اللي نحاسبك عليه)</div><div class="mut">السعر الأفضل لهذا الجو تقريباً: <b>'+r.opt+'</b></div><button class="btn go big" data-act="shnext" style="margin-top:8px">'+(s.rd<3?'➡️ اليوم التالي':'🏁 النتيجة')+'</button></div>'}
 return h};
ACT.shp=d=>{const s=M.shop;if(s.res)return;s.price=+d.p;s.msg='';tick();render()};
ACT.shtest=()=>{const s=M.shop;s.tests--;s.used++;const p=clamp(1-s.price/s.w[2],0,1);let y=0;for(let i=0;i<5;i++)if(Math.random()<p)y++;s.msg='سألت ٥ زباين عن سعر '+s.price+': <b>'+y+' قالوا «نشتري»</b>. تذكّر: ٥ أشخاص عدد صغير، ممكن يغشّك!';beep(440,.1);render()};
ACT.shopen=()=>{const s=M.shop;const p=clamp(1-s.price/s.w[2],0,1);let sold=0;for(let i=0;i<10;i++)if(Math.random()<p)sold++;
 const mu=10*p,sd=Math.sqrt(10*p*(1-p)),pr=s.price-1,lo=Math.max(0,Math.round((mu-1.28*sd)*pr)),hi=Math.round((mu+1.28*sd)*pr),b=bestPrice(s.w[2]);
 const profit=sold*pr;s.prof+=profit;s.score+=Math.max(0,expProfit(s.price,s.w[2]));s.best+=b[1];s.res={sold,profit,lo,hi,opt:b[0]};profit>=0?ding():oops();render()};
ACT.shnext=()=>{const s=M.shop;s.rd++;s.w=pick(WEATHER);s.price=0;s.res=null;s.msg='';render()};

/* 3) كاشف الحيل */
const TY={urgency:'⏰ ضغط الوقت',scarcity:'📦 قطعة وهمية',hidden:'🔘 زر مخفي',sneak:'☑️ مربع جاهز بدون طلبك',shame:'😢 تأنيب',fee:'💸 رسوم مخفية'};
const DCARDS=[
 {t:'urgency',m:'🎁 عرض خاص! ينتهي بعد <b class="blink" style="color:#dc2626">00:09</b><br><span class="b">اشترِ الحين!</span>',why:'الوقت المخيف يخليك تستعجل ولا تفكر. العرض الصادق ما يعيد العدّ من جديد!',ok:'عرض صادق: «ينتهي الخميس» — موعد ثابت.'},
 {t:'scarcity',m:'🔥 باقي قطعة وحدة!! ١٩ شخص يشاهدونها الحين<br><span class="b">أضف للسلة</span>',why:'الرقم مصنوع عشان تخاف تفوتك. الصدق: تكتب العدد الحقيقي من المخزن.',ok:'«باقي ١٢ قطعة» — رقم حقيقي.'},
 {t:'hidden',m:'اشترك في النشرة!<br><span class="b" style="font-size:1.3rem;padding:10px 26px">أبي أشترك ✅</span><br><span class="b gray">لا شكراً</span>',why:'زر «لا» صغير ورمادي عشان ما تشوفه. الأزرار الصادقة نفس الحجم.',ok:'زران بنفس الحجم واللون الواضح.'},
 {t:'sneak',m:'سلة المشتريات: كتاب ١٥ ريال<br>☑️ <b>أضف تأمين +٩ ريال</b> <span class="tiny" style="color:#6b7280">(مفعّل تلقائياً)</span><br><span class="b">ادفع</span>',why:'حطّوا علامة صح بدون ما تطلب! الصدق: الخانة فاضية وأنت تقرر.',ok:'الخانة فاضية ولك حرية الاختيار.'},
 {t:'shame',m:'اشترك واحصل على خصم!<br><span class="b">نعم، أبي أوفّر!</span><br><span class="b gray" style="font-size:.85rem">لا، أنا ما أحب أوفّر فلوسي 😢</span>',why:'كلمة الرفض تخليك تحس بالذنب! الصدق: «لا شكراً» وبس.',ok:'«نعم» و«لا شكراً» بدون إحراج.'},
 {t:'fee',m:'سماعة 🎧 <b>٢٠ ريال</b><br><span class="tiny" style="color:#6b7280">في آخر خطوة: + رسوم خدمة ٧ + توصيل ٥</span><br><b style="color:#dc2626">المجموع ٣٢!</b>',why:'السعر الأول يغرّيك، والباقي يظهر في الآخر. الصدق: السعر الكامل من أول صفحة.',ok:'«السعر الكامل ٣٢ ريال» يظهر من البداية.'}];
KV.detect=function(){
 const d=M.detect||(M.detect={i:0,ok:0,ans:null,order:shuffle([0,1,2,3,4,5])});let h=head('كاشف الحيل','🕵️');
 if(d.i>=6){const st=d.ok>=6?3:d.ok>=5?2:d.ok>=3?1:0;if(!d.fin){d.fin=1;if(st>0)fin('detect',st)}
  return h+guide('عرفت '+d.ok+' من ٦ حيل! الحين لما تشوف شاشة تضغطك، قول: «هذي حيلة!». وإذا بنيت تطبيق، سوّه صادق.','wow')+'<div class="card" style="text-align:center;font-size:2rem">'+stars3(st)+'</div><div class="row" style="justify-content:center">'+retryBtn('detect')+back()+'</div>'}
 const c=DCARDS[d.order[d.i]];if(!d.opts||d.optsFor!==d.i){d.opts=shuffle([c.t].concat(shuffle(Object.keys(TY).filter(k=>k!==c.t)).slice(0,2)));d.optsFor=d.i}
 h+=guide('الشاشة '+(d.i+1)+' من ٦: فيها حيلة! أي نوع هي؟','think')+'<div class="mock">'+c.m+'</div>';
 h+=d.opts.map(k=>'<button class="opt '+(d.ans?(k===c.t?'ok':(k===d.ans?'no':'')):'')+'" data-act="dans" data-k="'+k+'" '+(d.ans?'disabled':'')+'>'+TY[k]+'</button>').join('');
 if(d.ans){h+='<div class="card pop">'+(d.ans===c.t?'✅ ممتاز! ':'🤔 ')+'<b>'+TY[c.t]+'</b>: '+c.why+'<br><span style="color:#6ee7b7">👍 النسخة الصادقة: '+c.ok+'</span></div><button class="btn go big" data-act="dnext">'+(d.i<5?'➡️ التالي':'🏁 النتيجة')+'</button>'}
 return h};
ACT.dans=x=>{const d=M.detect;if(d.ans)return;d.ans=x.k;if(x.k===DCARDS[d.order[d.i]].t){d.ok++;ding()}else oops();render()};
ACT.dnext=()=>{const d=M.detect;d.i++;d.ans=null;render()};

/* 4) رحلة الشعور */
const FM=[['🚪','وصلت',7],['⏰','انتظرت طويل',3],['🎮','لعبت',9],['😕','ضاع دورك',2],['👋','ودّعوك',5]];
function feelCalc(v){const mx=Math.max.apply(null,v),last=v[v.length-1];return{mem:(mx+last)/2,avg:v.reduce((a,b)=>a+b,0)/v.length}}
KV.feel=function(){
 const f=M.feel||(M.feel={v:FM.map(x=>x[2]),tried:{}});const c=feelCalc(f.v),base=feelCalc(FM.map(x=>x[2]));let h=head('رحلة الشعور','🎈');
 h+=guide('هذي زيارة ممتعة وفيها لحظات سيئة. الناس ما يتذكرون كل شي — يتذكرون <b>أحلى لحظة</b> و<b>آخر لحظة</b>. جرّب تغيّر لحظة وشوف الذكرى!','think');
 const W=300,H=130,pts=f.v.map((v,i)=>[30+i*60,H-12-v*10]);
 h+='<div class="card svgbox"><svg viewBox="0 0 '+(W+60)+' '+(H+34)+'" direction="ltr" role="img" aria-label="منحنى المشاعر خلال الزيارة"><rect width="'+(W+60)+'" height="'+(H+34)+'" fill="rgba(0,0,0,.25)"/><polyline fill="none" stroke="#fde047" stroke-width="4" stroke-linejoin="round" points="'+pts.map(p=>p.join(',')).join(' ')+'"/>'+pts.map((p,i)=>'<circle cx="'+p[0]+'" cy="'+p[1]+'" r="'+(f.v[i]===Math.max.apply(null,f.v)||i===4?9:6)+'" fill="'+(i===4?'#fb7185':'#fff')+'"/><text x="'+p[0]+'" y="'+(H+22)+'" text-anchor="middle" font-size="16">'+FM[i][0]+'</text>').join('')+'</svg></div>';
 h+='<div class="grid g2"><div class="kpi"><b style="font-size:1.6rem">'+nf(c.avg)+'</b><small>متوسط الشعور الحقيقي</small></div><div class="kpi" style="border-color:#fb7185"><b style="font-size:1.6rem">'+nf(c.mem)+'</b><small>الذكرى (أحلى + آخر لحظة)</small></div></div>';
 h+='<div class="card"><b>🎁 اختر لحظة تعطيها هدية (+٣):</b><div class="grid g5" style="grid-template-columns:repeat(5,1fr);margin-top:6px">'+FM.map((m,i)=>'<button class="btn" data-act="fgift" data-i="'+i+'" style="padding:4px;font-size:1.5rem" aria-label="هدية عند '+m[1]+'">'+m[0]+'</button>').join('')+'</div><div class="row" style="margin-top:8px;justify-content:center"><button class="btn go" data-act="ffix">🔧 أصلح اللحظة الأسوأ</button><button class="btn" data-act="freset">↩️ من الأول</button></div></div>';
 const pn=Object.keys(f.tried).length;h+='<div class="card">🔬 اكتشافاتك: '+(f.tried.any?'✅ جرّبت':'⬜')+' تغيير — '+(f.tried.end?'✅ الهدية آخر الزيارة':'⬜ جرّب هدية للّحظة الأخيرة 👋')+' — '+(f.tried.fix?'✅ أصلحت الألم':'⬜ جرّب إصلاح اللحظة الأسوأ')+'</div>';
 h+='<div class="tiny">ملاحظة الكبار: الهدية تحسّن الذكرى، لكن الأفضل دائماً تصلح المشكلة نفسها — لا نستعمل الحيلة لإخفاء ألم حقيقي. (Kahneman et al., 1993)</div>';
 return h};
function feelCheck(){const f=M.feel,st=(f.tried.any?1:0)+(f.tried.end?1:0)+(f.tried.fix?1:0);if(st>0)fin('feel',st)}
ACT.fgift=d=>{const f=M.feel,i=+d.i;f.v[i]=Math.min(10,f.v[i]+3);f.tried.any=1;if(i===4)f.tried.end=1;ding();feelCheck();render()};
ACT.ffix=()=>{const f=M.feel;let mi=0;f.v.forEach((x,i)=>{if(x<f.v[mi])mi=i});f.v[mi]=Math.max(f.v[mi],6);f.tried.any=1;f.tried.fix=1;ding();feelCheck();render()};
ACT.freset=()=>{M.feel.v=FM.map(x=>x[2]);render()};

/* 5) اسأل صح */
const QS=[
 ['صاحبك يبي يفتح مقصف. أي سؤال أحسن؟',['هل فكرتي حلوة؟','آخر مرة جعت في الفسحة، وش سويت؟'],1,'الناس يجاملونك لو سألت «حلوة؟». اسأل عن قصة حقيقية صارت لهم.'],
 ['تبي تعرف كيف ينظمون واجباتهم:',['لو سويت تطبيق واجبات، تشتريه؟','كيف تنظم واجباتك الحين؟ ورّني!'],1,'«لو» كلام خيال. الأفضل تشوف وش يسوّون فعلاً.'],
 ['تبي تعرف وش يضايقهم في حجز الملعب:',['وش أكثر شي يضايقك لما تحجز؟','تحب الحجز بالجوال؟ ايه ولا لا؟'],0,'السؤال المفتوح يخليهم يحكون. السؤال «ايه/لا» يوجّههم.'],
 ['عن السعر:',['كم دفعت آخر مرة على شي مثل هذا؟','كم ممكن تدفع لو سويته؟'],0,'اللي صار فعلاً أصدق من التخمين.'],
 ['صاحبك متحمس لفكرته وقال:',['أكيد الفكرة تعجبك، صح؟','وش جرّبت قبل عشان تحل المشكلة؟'],1,'السؤال الأول يجبرك تقول نعم. الثاني يكشف إن المشكلة تهمهم فعلاً.'],
 ['بعد ما تخلص الكلام:',['مين ثاني عنده نفس المشكلة أكلمه؟','قل لأصحابك عن فكرتي!'],0,'تطلب أسماء حقيقية تتكلم معها، وتتعلم أكثر.']];
const FR=['إيه إيه حلوة جداً... 😅','أحكي لك: كنت أمس أحتاج وما لقيت!','يمكن... أشوف...','صار لي هالموضوع مرتين هالأسبوع، وجرّبت حل ما نفع.'];
KV.ask=function(){
 const a=M.ask||(M.ask={i:0,ok:0,ans:null,flip:QS.map(()=>Math.random()<.5)});let h=head('اسأل صح','🎤');
 if(a.i>=QS.length){const st=a.ok>=6?3:a.ok>=5?2:a.ok>=3?1:0;if(!a.fin){a.fin=1;if(st>0)fin('ask',st)}
  return h+guide('أسئلتك الصح: '+a.ok+' من ٦. القاعدة: اسأل عن <b>اللي صار</b> مو عن <b>اللي ممكن يصير</b>. هذي طريقة المبتكرين الكبار!','wow')+'<div class="card" style="text-align:center;font-size:2rem">'+stars3(st)+'</div><div class="row" style="justify-content:center">'+retryBtn('ask')+back()+'</div>'}
 const q=QS[a.i],fl=a.flip[a.i],opts=fl?[1,0]:[0,1];
 h+=guide(q[0],'think')+opts.map(k=>'<button class="opt '+(a.ans!==null?(k===q[2]?'ok':(k===a.ans?'no':'')):'')+'" data-act="aans" data-k="'+k+'" '+(a.ans!==null?'disabled':'')+'>'+esc(q[1][k])+'</button>').join('');
 if(a.ans!==null){h+='<div class="card pop"><div class="mut">رد صاحبك:</div><b>«'+(a.ans===q[2]?FR[3]:FR[(a.i%2)*2])+'»</b><br>'+(a.ans===q[2]?'✅ ':'🤔 ')+q[3]+'</div><button class="btn go big" data-act="anext">'+(a.i<5?'➡️ التالي':'🏁 النتيجة')+'</button>'}
 return h};
ACT.aans=d=>{const a=M.ask;if(a.ans!==null)return;a.ans=+d.k;if(a.ans===QS[a.i][2]){a.ok++;ding()}else oops();render()};
ACT.anext=()=>{const a=M.ask;a.i++;a.ans=null;render()};

/* 6) لعبة الصبر */
const WT={lo:55,hi:80};
function availability(p){return clamp((p-WT.lo+1)/(WT.hi-WT.lo+1),0,1)}
KV.wait=function(){
 const w=M.wait||(M.wait={rd:1,st:'idle',price:100,target:0,res:[]});let h=head('لعبة الصبر','⏳');
 if(w.rd>3){const bought=w.res.filter(r=>r.b),avg=bought.length?bought.reduce((a,r)=>a+r.p,0)/bought.length:0,st=1+(bought.length>=2?1:0)+(bought.length>=2&&avg<=75?1:0);
  if(!w.fin){w.fin=1;fin('wait',st)}
  return h+guide('اشتريت '+bought.length+' من ٣'+(bought.length?' بمتوسط سعر '+nf(avg):'')+'. الانتظار يوفّر، لكن فيه خطر يخلص الغرض. اللعبة بفلوس لعب فقط 🎮','wow')+'<div class="card" style="text-align:center;font-size:2rem">'+stars3(st)+'</div><div class="card"><table class="tbl"><tr><th>الجولة</th><th>النتيجة</th></tr>'+w.res.map((r,i)=>'<tr><td>'+(i+1)+'</td><td>'+(r.b?'اشتريت بـ '+r.p+' (وفّرت '+(100-r.p)+')':'🤖 الروبوت سبقك (اشترى عند '+r.t+')')+'</td></tr>').join('')+'</table></div><div class="row" style="justify-content:center">'+retryBtn('wait')+back()+'</div>'}
 h+=guide('جولة '+w.rd+' من ٣: سعر الدراجة 🚲 ينزل مع الوقت. الروبوت 🤖 ينتظر سعر معيّن بين <b>'+WT.lo+'</b> و<b>'+WT.hi+'</b> ثم يشتري. اضغط «اشترِ» في الوقت المناسب!','think');
 h+='<div class="card" style="text-align:center"><div style="font-size:4rem" class="floaty">🚲</div><div style="font-size:2.6rem;font-weight:900;color:#fde047" id="wp">'+w.price+'</div><div class="mut">عملة لعب</div><div class="bar" style="margin:8px 0"><i id="wb" style="width:'+Math.round(availability(w.price)*100)+'%;background:linear-gradient(90deg,#34d399,#22d3ee)"></i></div><div class="mut">🔍 فرصة أن الدراجة لسّا موجودة: <b id="wv">'+Math.round(availability(w.price)*100)+'%</b> (نفتح لك الحساب بالكامل!)</div></div>';
 h+=w.st==='idle'?'<button class="btn go big" style="width:100%" data-act="wstart">▶️ ابدأ</button>':'<button class="btn rose big" style="width:100%;min-height:90px;font-size:1.5rem" data-act="wbuy">🛒 اشترِ الحين!</button>';
 if(w.st==='lost')h+='<div class="card">🤖 الروبوت اشتراها!</div>';
 if(w.st==='run')POST=()=>{clearTimers();TM.push(setInterval(wtick,250))};
 return h};
function wtick(){const w=M.wait;if(!w||w.st!=='run')return;w.price--;if(w.price<=w.target){w.st='done';w.res.push({b:0,t:w.target});clearTimers();oops();setTimeout(()=>{w.rd++;w.st='idle';w.price=100;render()},1700);const el=$('#wp');if(el)el.textContent=w.price;toast('🤖 الروبوت اشترى عند '+w.target);return}
 if(w.price<=30){w.st='done';w.res.push({b:0,t:w.target});clearTimers();w.rd++;w.st='idle';w.price=100;render();return}
 const el=$('#wp'),b=$('#wb'),v=$('#wv');if(el)el.textContent=w.price;const a=Math.round(availability(w.price)*100);if(b)b.style.width=a+'%';if(v)v.textContent=a+'%'}
ACT.wstart=()=>{const w=M.wait;w.st='run';w.price=100;w.target=rnd(WT.lo,WT.hi);render()};
ACT.wbuy=()=>{const w=M.wait;if(w.st!=='run')return;clearTimers();w.res.push({b:1,p:w.price});ding();toast('🎉 اشتريت بـ '+w.price+' ووفّرت '+(100-w.price));w.rd++;w.st='idle';w.price=100;render()};
/* ================= وضع الكبار ================= */
ACT.gate=()=>{M.gate={a:rnd(6,9),b:rnd(6,9),err:''};V.mode='gate';render()};
function gateView(){const g=M.gate;return '<div class="card" style="max-width:420px;margin:40px auto;text-align:center"><div style="font-size:2.4rem">🔒</div><h2>بوابة الكبار</h2><p class="mut">هذا القسم للأهل والمشرفين (فيه تقارير وعروض). حل المسألة:</p><div style="font-size:2rem;font-weight:900;margin:8px">'+g.a+' × '+g.b+' = ؟</div><input id="gans" inputmode="numeric" autocomplete="off" aria-label="الجواب" data-in="gans" style="text-align:center;font-size:1.4rem"><div style="color:#fb7185;min-height:26px">'+g.err+'</div><div class="row" style="justify-content:center"><button class="btn go" data-act="gok">دخول</button><button class="btn" data-act="tokids">رجوع للأطفال</button></div></div>'}
INP.gans=()=>{};
ACT.gok=()=>{const g=M.gate,v=parseInt(AR($('#gans').value),10);if(v===g.a*g.b){V.mode='adult';V.tab=V.tab||'twin';render();window.scrollTo(0,0)}else{g.err='جواب غير صحيح، حاول مرة ثانية';render()}};
const TABS=[['twin','🏙️ التوأم الحي'],['lab','🧪 المختبر'],['laqta','🏷️ لقطة والتجارة'],['field','📡 الميدان والتقارير'],['evid','📚 الأدلة والتجارب'],['gov','🛡️ الحوكمة']];
function adultView(){return '<div class="tabs" role="tablist">'+TABS.map(t=>'<button class="tab '+(V.tab===t[0]?'on':'')+'" role="tab" aria-selected="'+(V.tab===t[0])+'" data-act="tab" data-t="'+t[0]+'">'+t[1]+'</button>').join('')+'</div>'+(AV[V.tab]||AV.twin)()}
ACT.tab=d=>{V.tab=d.t;render()};
const AV={};

/* ---------- التوأم الحي: محاكاة ---------- */
const FLOORS=[['M2',7,'الميزانين ٢'],['M',7,'الميزانين'],['1',19,'الدور ١'],['2',19,'الدور ٢'],['3',19,'الدور ٣'],['4',19,'الدور ٤']];
const LOAD=[.1,.08,.06,.06,.08,.15,.3,.45,.5,.4,.35,.3,.3,.3,.35,.4,.5,.65,.8,.95,1,.9,.6,.3];
function poisson(l){const L=Math.exp(-l);let k=0,p=1;do{k++;p*=Math.random()}while(p>L);return k-1}
function newSim(techs,rate){return{h:8,day:1,techs,rate,tk:[],log:[],done:0,waits:[],nid:1,created:0}}
function roomIds(){const r=[];FLOORS.forEach(f=>{for(let i=1;i<=f[1];i++)r.push(f[0]+'-'+String(i).padStart(2,'0'))});return r}
const ROOMS=roomIds();
function stepSim(s,quiet){
 const n=poisson(s.rate*LOAD[s.h]*0.5);
 for(let i=0;i<n;i++){const free=ROOMS.filter(r=>!s.tk.some(t=>t.r===r));if(!free.length)break;const r=pick(free);s.tk.push({id:s.nid++,r,st:0,work:rnd(1,3),age:0,k:pick(['صنبور','إضاءة','تكييف','باب','نت'])});s.created++;if(!quiet)s.log.unshift('🆕 '+String(s.h).padStart(2,'0')+':00 بلاغ جديد في '+r)}
 const sup=s.h>=7&&s.h<=22;
 s.tk.forEach(t=>{t.age++;if(t.st===0&&sup)t.st=1});
 if(s.h>=8&&s.h<17){let cap=s.techs;s.tk.filter(t=>t.st>=1&&t.st<3).sort((a,b)=>a.id-b.id).forEach(t=>{if(cap>0){cap--;t.st=2;t.work--;if(t.work<=0){t.st=3}}})}
 s.tk=s.tk.filter(t=>{if(t.st===3&&t.fresh){s.done++;s.waits.push(t.age);if(!quiet)s.log.unshift('✅ '+t.r+' أُغلق بعد '+t.age+' ساعة');return false}if(t.st===3)t.fresh=1;return true});
 if(s.log.length>40)s.log.length=40;
 s.h++;if(s.h>=24){s.h=0;s.day++}}
function monte(techs,rate,runs){const out=[];for(let r=0;r<runs;r++){const s=newSim(techs,rate);for(let i=0;i<24*20;i++)stepSim(s,1);const w=s.waits;out.push(w.length?w.reduce((a,b)=>a+b,0)/w.length:0)}out.sort((a,b)=>a-b);return{p50:out[Math.floor(runs*.5)],p90:out[Math.floor(runs*.9)]}}
let T=newSim(2,1),TP=null,MC=null;
function twinBody(){const s=T,c=skyCols(s.h),by={};s.tk.forEach(t=>by[t.r]=t);
 const col=t=>!t?'#10b981':['#ef4444','#f59e0b','#3b82f6','#a855f7'][t.st];
 let g='<svg viewBox="0 0 600 '+(FLOORS.length*34+10)+'" direction="ltr" role="img" aria-label="خريطة الغرف الحية">';
 FLOORS.slice().reverse().forEach((f,fi)=>{const y=6+fi*34;g+='<text x="22" y="'+(y+18)+'" text-anchor="middle" font-size="13" font-weight="700" fill="#cbd5e1" font-family="Cairo">'+f[0]+'</text>';for(let i=1;i<=f[1];i++){const id=f[0]+'-'+String(i).padStart(2,'0'),t=by[id];g+='<rect x="'+(44+(i-1)*29)+'" y="'+y+'" width="25" height="26" rx="5" fill="'+col(t)+'" opacity="'+(t?1:.75)+'" class="'+(t&&t.st===0?'blink':'')+'" data-act="room" data-r="'+id+'" tabindex="0" role="button" aria-label="غرفة '+id+(t?' — '+t.k:' — سليمة')+'" style="cursor:pointer"/>'}});
 g+='</svg>';
 const open=s.tk.length,avg=s.waits.length?s.waits.reduce((a,b)=>a+b,0)/s.waits.length:0;
 return '<div class="grid g4"><div class="kpi"><b>'+String(s.h).padStart(2,'0')+':00</b><small>اليوم '+s.day+'</small></div><div class="kpi"><b>'+open+'</b><small>بلاغات مفتوحة</small></div><div class="kpi"><b>'+s.done+'</b><small>أُغلقت</small></div><div class="kpi"><b>'+nf(avg)+' س</b><small>متوسط زمن الإغلاق</small></div></div><div class="card svgbox" style="background:linear-gradient(180deg,'+c[0]+'55,rgba(15,23,42,.8))">'+g+'<div class="tiny">🟢 سليمة 🔴 جديد 🟠 مستلم 🔵 قيد الإصلاح 🟣 بانتظار تأكيد الساكن — الفنيون يعملون ٨:٠٠–١٧:٠٠ فقط</div></div><div class="card feed" aria-label="سجل الأحداث">'+(s.log.length?s.log.map(x=>'<div>'+esc(x)+'</div>').join(''):'<div class="mut">اضغط ▶️ لتشغيل الزمن…</div>')+'</div>'}
AV.twin=function(){
 const mcT=MC?'<table class="tbl"><tr><th>عدد الفنيين</th><th>الوسيط (P50)</th><th>الأسوأ ١٠٪ (P90)</th></tr>'+MC.map((r,i)=>'<tr><td>'+(i+1)+'</td><td>'+nf(r.p50)+' س</td><td>'+nf(r.p90)+' س</td></tr>').join('')+'</table><div class="tiny">متوسط زمن الإغلاق عبر ١٠٠ تشغيل × ٢٠ يوماً لكل صف. هذا نموذج مبسّط بافتراضات مفتوحة (أدناه)، وليس بيانات فعلية.</div>':'<div class="mut">اضغط «قارن» لترى مدى النتائج الممكنة، لا رقماً واحداً.</div>';
 setTimeout(()=>{if(TP)drawTwin()},0);
 return '<div class="card"><h2>🏙️ التوأم الحي — ٩٠ غرفة</h2><div class="mut">نموذج حيّ يوضّح كيف تتراكم البلاغات ولماذا تهم السعة. القيم افتراضية قابلة للتغيير.</div></div><div class="card row"><button class="btn go" data-act="tplay">'+(TP?'⏸️ إيقاف':'▶️ تشغيل')+'</button><button class="btn" data-act="tstep" data-n="1">+١ ساعة</button><button class="btn" data-act="tstep" data-n="24">+١ يوم</button><button class="btn" data-act="treset">↩️ إعادة</button><div style="flex:1;min-width:150px"><label for="tt">الفنيون: <b id="ttv">'+T.techs+'</b></label><input id="tt" type="range" min="1" max="4" value="'+T.techs+'" data-in="ttech" style="padding:0;accent-color:#34d399"></div><div style="flex:1;min-width:150px"><label for="tr">معدل البلاغات: <b id="trv">×'+T.rate+'</b></label><input id="tr" type="range" min="0.5" max="3" step="0.5" value="'+T.rate+'" data-in="trate" style="padding:0;accent-color:#fb7185"></div></div><div id="twinbody">'+twinBody()+'</div><div class="card"><div class="row sp"><b>🎲 مونت كارلو: كم يتأخر الإغلاق؟</b><button class="btn sky" data-act="tmc" id="mcb">قارن ١–٤ فنيين</button></div><div id="mc">'+mcT+'</div></div><div class="card tiny">الافتراضات: البلاغات ~ بواسون حسب ساعة اليوم، استلام المشرف ٧–٢٢، إصلاح ١–٣ ساعات لكل بلاغ، لكل فني بلاغ واحد في الساعة، تأكيد الساكن بعد ساعة. غيّرها قبل أن تبني قراراً عليها.</div>'};
function drawTwin(){const b=$('#twinbody');if(b)b.innerHTML=twinBody()}
ACT.tplay=()=>{if(TP){clearInterval(TP);TP=null}else{TP=setInterval(()=>{if(V.mode!=='adult'||V.tab!=='twin'){clearInterval(TP);TP=null;return}stepSim(T);drawTwin()},500)}render()};
ACT.tstep=d=>{for(let i=0;i<+d.n;i++)stepSim(T);drawTwin()};
ACT.treset=()=>{T=newSim(T.techs,T.rate);drawTwin()};
ACT.room=d=>{const t=T.tk.find(x=>x.r===d.r);toast(t?('غرفة '+d.r+' — '+t.k+' — '+['جديد','مستلم','قيد الإصلاح','بانتظار التأكيد'][t.st]+' (منذ '+t.age+' س)'):'غرفة '+d.r+' سليمة ✅')};
INP.ttech=v=>{T.techs=+v;$('#ttv').textContent=v};
INP.trate=v=>{T.rate=+v;$('#trv').textContent='×'+v};
ACT.tmc=()=>{const b=$('#mcb');b.textContent='⏳ أحسب…';setTimeout(()=>{MC=[1,2,3,4].map(t=>monte(t,T.rate,100));$('#mc').innerHTML='';render()},30)};

/* ---------- المختبر ---------- */
let LB={base:20,eff:8.7,n:2000,hc:1.4/8.7,decoy:false};
function powerN(base,effPP){const p1=base/100,p2=p1+effPP/100,pb=(p1+p2)/2,d=p2-p1;return d<=0?Infinity:Math.ceil(2*Math.pow(1.96+0.84,2)*pb*(1-pb)/(d*d))}
AV.lab=function(){
 const real=LB.eff*LB.hc,nn=powerN(LB.base,real),ok=LB.n/2>=nn;
 return '<div class="card"><h2>🧪 المختبر: «قصّ الواقعية»</h2><div class="mut">الأوراق الأكاديمية تبلّغ عن أثر كبير؛ التجارب التشغيلية الواسعة تُظهر أثراً أصغر. أدخل أثر الورقة وسنقصّه إلى توقّع واقعي ونحسب حجم العيّنة اللازم.</div></div>'+
 '<div class="card grid g2"><div><label>نسبة الاستجابة الحالية %: <b id="lbv">'+LB.base+'</b></label><input type="range" min="2" max="70" value="'+LB.base+'" data-in="lbase" style="padding:0"></div><div><label>الأثر المذكور في الورقة (نقطة مئوية): <b id="lev">'+LB.eff+'</b></label><input type="range" min="1" max="20" step="0.1" value="'+LB.eff+'" data-in="leff" style="padding:0"></div><div><label>حجم الجمهور المتاح: <b id="lnv">'+LB.n+'</b></label><input type="range" min="200" max="100000" step="100" value="'+LB.n+'" data-in="ln" style="padding:0"></div><div><label>معامل القص: <b id="lhv">'+nf(LB.hc)+'</b> (=١٫٤ ÷ ٨٫٧)</label><input type="range" min="0.05" max="1" step="0.01" value="'+LB.hc+'" data-in="lhc" style="padding:0"></div></div><div id="labout">'+labOut()+'</div>'+
 '<div class="card"><h3>🎭 مثال الطُّعم (Decoy)</h3><div class="mut">الباقة «ب-» أسوأ من «ب» بكل المقاييس. نظرياً تدفع الناس لـ«ب». لكن إعادة التجارب أظهرت أثراً أضعف مما شاع، فلا تبنِ عليه وحده.</div><div class="grid g3 keep3" style="margin-top:8px"><div class="kpi"><b>باقة أ</b><small>١٠ ر — صغيرة</small></div><div class="kpi" style="border-color:#34d399"><b>باقة ب</b><small>٢٠ ر — كبيرة</small></div>'+(LB.decoy?'<div class="kpi pop" style="opacity:.6;border-style:dashed"><b>ب-</b><small>٢٠ ر — متوسطة</small></div>':'<div class="kpi" style="opacity:.2"><b>—</b></div>')+'</div><button class="btn" data-act="decoy" style="margin-top:8px">'+(LB.decoy?'أخفِ الطُّعم':'أضف الطُّعم')+'</button><div class="tiny">استعمل هذه الأداة لفهم الفكرة وليس لإخفاء خيارات عن العميل.</div></div>'};
function labOut(){const real=LB.eff*LB.hc,nn=powerN(LB.base,real),ok=LB.n/2>=nn;
 return '<div class="grid g3 keep3"><div class="kpi"><b dir="ltr">+'+nf(LB.eff)+'</b><small>أثر الورقة (نقطة)</small></div><div class="kpi" style="border-color:#fbbf24"><b dir="ltr">+'+nf(real)+'</b><small>توقع واقعي (نقطة)</small></div><div class="kpi"><b>'+(isFinite(nn)?nn.toLocaleString('en-US'):'—')+'</b><small>لكل مجموعة (قدرة ٨٠٪)</small></div></div><div class="card" style="border-color:'+(ok?'#34d399':'#fb7185')+'">'+(ok?'✅ جمهورك ('+LB.n.toLocaleString('en-US')+') يكفي لاكتشاف هذا الأثر.':'⚠️ جمهورك لا يكفي: تحتاج '+(isFinite(nn)?(nn*2).toLocaleString('en-US'):'عيّنة أكبر')+' مشارك تقريباً، وإلا ستخرج بنتيجة غير حاسمة.')+'<div class="tiny">الحساب: اختبار نسبتين بطرفين، α=٠٫٠٥، قدرة ٨٠٪، تقريب طبيعي. ٨٫٧ = متوسط ورقات المجلات؛ ١٫٤ = متوسط «وحدات الدفع» في ورقة DellaVigna &amp; Linos (٢٠٢٢): الرقم الأول ظهر في نسخة NBER، الثاني في النسخة المنشورة.</div></div>'}
const lab=()=>{const o=$('#labout');if(o)o.innerHTML=labOut()};
INP.lbase=v=>{LB.base=+v;$('#lbv').textContent=v;lab()};INP.leff=v=>{LB.eff=+v;$('#lev').textContent=v;lab()};INP.ln=v=>{LB.n=+v;$('#lnv').textContent=v;lab()};INP.lhc=v=>{LB.hc=+v;$('#lhv').textContent=nf(v);lab()};
ACT.decoy=()=>{LB.decoy=!LB.decoy;render()};

/* ---------- لقطة والتجارة ---------- */
function offerPrice(o,now){const el=Math.max(0,now-o.ts)/60000,fr=Math.min(1,el/o.mins);return Math.max(o.floor,Math.round((o.start-(o.start-o.floor)*fr)*100)/100)}
function audit(o){const items=[[o.floor>=o.cost,'سعر الأرضية لا يقل عن التكلفة (لا بيع بخسارة)'],[o.stock>0,'المخزون حقيقي ويظهر للجميع'],[o.mins>=5,'المدة ٥ دقائق أو أكثر (لا استعجال مصطنع)'],[true,'العدّاد مبني على وقت البدء المحفوظ — لا يُعاد عند التحديث'],[true,'قاعدة نزول السعر منشورة بوضوح'],[o.floor<o.start,'الأرضية أقل من سعر البداية فعلاً']];return{items,score:Math.round(items.filter(i=>i[0]).length/items.length*100)}}
let LQ={name:'',start:100,floor:60,cost:40,stock:5,mins:30,buyer:''};
AV.laqta=function(){
 const now=Date.now();
 POST=()=>{TM.push(setInterval(()=>{const n=Date.now();document.querySelectorAll('[data-p]').forEach(el=>{const o=S.offers[+el.dataset.p];if(o)el.textContent=nf(offerPrice(o,n))+' ر'})},3000))};
 const offers=S.offers.length?S.offers.map((o,i)=>{const p=offerPrice(o,now),a=audit(o),left=Math.max(0,o.mins*60000-(now-o.ts));return '<div class="card"><div class="row sp"><b>'+esc(o.name)+'</b><span class="pill">متبقي '+o.stock+' / '+o.total+'</span></div><div style="font-size:2rem;font-weight:900;color:#fde047" data-p="'+i+'">'+nf(p)+' ر</div><div class="mut">القاعدة: ينزل من '+o.start+' إلى '+o.floor+' خلال '+o.mins+' دقيقة. '+(left>0?'يصل الأرضية بعد ~'+Math.ceil(left/60000)+' د':'وصل الأرضية')+'</div><div class="row" style="margin-top:6px"><input placeholder="اسم المشتري (اختياري)" data-in="lbuyer" style="max-width:220px" maxlength="30" aria-label="اسم المشتري"><button class="btn go" data-act="lbuy" data-i="'+i+'" '+(o.stock>0?'':'disabled')+'>اشترِ بالسعر الحالي</button><button class="btn" data-act="ldel" data-i="'+i+'">🗑️ حذف</button></div><div class="card" style="background:rgba(0,0,0,.25)"><b>🔎 مراجع الأمانة: '+a.score+'%</b>'+a.items.map(x=>'<div class="tiny">'+(x[0]?'✅':'⚠️')+' '+esc(x[1])+'</div>').join('')+'</div></div>'}).join(''):'<div class="card mut">لا توجد عروض بعد. أنشئ عرضاً تجريبياً!</div>';
 const sales=S.sales.length?'<table class="tbl"><tr><th>العرض</th><th>المشتري</th><th>السعر</th></tr>'+S.sales.slice(-8).reverse().map(x=>'<tr><td>'+esc(x.o)+'</td><td>'+esc(x.b||'—')+'</td><td>'+nf(x.p)+'</td></tr>').join('')+'</table>':'<div class="mut">لا مبيعات.</div>';
 return '<div class="card"><h2>🏷️ لقطة — المزاد التنازلي الصادق</h2><div class="mut">السعر ينزل بقاعدة معلنة. لا عدّاد وهمي ولا مخزون وهمي. (تجريبي: لا دفع حقيقي)</div></div><div class="card grid g2"><div><label>اسم العرض</label><input data-in="lq_name" value="'+esc(LQ.name)+'" maxlength="40" placeholder="مثال: ملعب بادل ٨م"></div><div><label>سعر البداية</label><input type="number" data-in="lq_start" value="'+LQ.start+'" min="1"></div><div><label>أقل سعر (أرضية)</label><input type="number" data-in="lq_floor" value="'+LQ.floor+'" min="1"></div><div><label>التكلفة عليك</label><input type="number" data-in="lq_cost" value="'+LQ.cost+'" min="0"></div><div><label>الكمية</label><input type="number" data-in="lq_stock" value="'+LQ.stock+'" min="1" max="999"></div><div><label>المدة بالدقائق</label><input type="number" data-in="lq_mins" value="'+LQ.mins+'" min="1" max="1440"></div></div><button class="btn go big" data-act="lnew" style="width:100%">➕ أنشئ العرض</button><div id="loffers">'+offers+'</div><div class="card"><b>🧾 آخر المبيعات</b>'+sales+'</div>'+splitCard()};
['name','start','floor','cost','stock','mins'].forEach(k=>{INP['lq_'+k]=v=>{LQ[k]=(k==='name')?v:Math.max(0,+v||0)}});
INP.lbuyer=v=>{LQ.buyer=v};
ACT.lnew=()=>{const o={name:(LQ.name||'عرض').trim().slice(0,40),start:+LQ.start,floor:+LQ.floor,cost:+LQ.cost,stock:Math.floor(+LQ.stock),total:Math.floor(+LQ.stock),mins:Math.max(1,+LQ.mins),ts:Date.now()};
 if(!(o.start>0&&o.floor>0&&o.stock>0)){toast('تأكد من الأرقام');return}if(o.floor>o.start){toast('الأرضية يجب ألا تتجاوز سعر البداية');return}
 S.offers.push(o);save();render()};
ACT.lbuy=d=>{const o=S.offers[+d.i];if(!o||o.stock<=0)return;const p=offerPrice(o,Date.now());o.stock--;S.sales.push({o:o.name,b:LQ.buyer.trim().slice(0,30),p,t:Date.now()});S.sales=S.sales.slice(-100);save();ding();toast('تم البيع بـ '+nf(p));render()};
ACT.ldel=d=>{S.offers.splice(+d.i,1);save();render()};
let SP={total:240,n:4};
function splitCard(){const c=Math.round(SP.total*100),n=Math.max(1,SP.n),base=Math.floor(c/n),rem=c-base*n;const parts=[];for(let i=0;i<n;i++)parts.push((base+(i<rem?1:0))/100);
 return '<div class="card"><h3>🤝 مقسوم — تقسيم عادل بدون كسور مفقودة</h3><div class="grid g2"><div><label>المبلغ</label><input type="number" data-in="sp_t" value="'+SP.total+'" min="0"></div><div><label>عدد الأشخاص</label><input type="number" data-in="sp_n" value="'+SP.n+'" min="1" max="30"></div></div><div id="spout" class="row" style="margin-top:6px">'+spOut(parts)+'</div></div>'}
function spOut(p){return p.map((x,i)=>'<span class="pill">شخص '+(i+1)+': '+nf(x)+'</span>').join('')+'<div class="tiny" style="width:100%">المجموع = '+nf(p.reduce((a,b)=>a+b,0))+' (الهللات الزائدة توزَّع على أول الأشخاص بالدور)</div>'}
function spUp(){const c=Math.round(SP.total*100),n=Math.max(1,Math.min(30,SP.n|0)),base=Math.floor(c/n),rem=c-base*n,p=[];for(let i=0;i<n;i++)p.push((base+(i<rem?1:0))/100);$('#spout').innerHTML=spOut(p)}
INP.sp_t=v=>{SP.total=Math.max(0,+v||0);spUp()};INP.sp_n=v=>{SP.n=Math.max(1,Math.min(30,parseInt(v,10)||1));spUp()};

/* ---------- الميدان والتقارير ---------- */
let FD={room:'304',phone:''};
AV.field=function(){
 const okr=/^[1-6][0-9]{2}$/.test(FD.room);const base=S.appUrl?S.appUrl.replace(/[?#].*$/,''):'';const link=okr?(base?base+'?room='+FD.room:'?room='+FD.room):'';
 const avg=T.waits.length?T.waits.reduce((a,b)=>a+b,0)/T.waits.length:0;
 const rep='تقرير التوأم الحي — اليوم '+T.day+'\nبلاغات مفتوحة: '+T.tk.length+'\nأُغلقت: '+T.done+'\nمتوسط زمن الإغلاق: '+nf(avg)+' ساعة\nالفنيون: '+T.techs+' | معدل البلاغات ×'+T.rate+'\n(محاكاة تجريبية وليست بيانات فعلية)';
 const wa=/^[0-9]{8,15}$/.test(S.wa)?'https://wa.me/'+S.wa+'?text='+encodeURIComponent(rep):'';
 return '<div class="card"><h2>📡 الميدان: روابط NFC وتقارير</h2></div><div class="card"><h3>رابط بطاقة الساكن</h3><div class="grid g2"><div><label>رقم الغرفة (١٠١–٦٩٩)</label><input data-in="fd_room" value="'+esc(FD.room)+'" maxlength="3" inputmode="numeric"></div><div><label>رابط التطبيق (اختياري)</label><input data-in="fd_url" value="'+esc(S.appUrl)+'" placeholder="https://..." maxlength="200"></div></div><div id="fdlink" class="mock" style="margin-top:8px;direction:ltr;word-break:break-all">'+(okr?esc(link):'رقم غرفة غير صالح')+'</div><div class="tiny">اكتب هذا الرابط على بطاقة NFC. التحقق من رقم الغرفة يتم بنمط صارم، ولا يُعرض أي نص آخر.</div></div><div class="card"><h3>تقرير جاهز</h3><textarea readonly rows="6" id="rep" aria-label="نص التقرير" style="direction:rtl">'+esc(rep)+'</textarea><div class="grid g2" style="margin-top:8px"><div><label>رقم واتساب (دولي، أرقام فقط، اختياري)</label><input data-rr="1" data-in="fd_wa" value="'+esc(S.wa)+'" inputmode="numeric" maxlength="15" placeholder="9665xxxxxxxx"></div><div style="align-self:end">'+(wa?'<a class="btn go" href="'+esc(wa)+'" target="_blank" rel="noopener noreferrer" style="display:flex;align-items:center;justify-content:center;text-decoration:none">📤 أرسل عبر واتساب</a>':'<div class="tiny">أدخل رقماً صالحاً لتفعيل الإرسال. الرقم يُحفظ في جهازك فقط.</div>')+'</div></div></div>'};
INP.fd_room=v=>{FD.room=AR(v);const o=$('#fdlink');const okr=/^[1-6][0-9]{2}$/.test(FD.room);const base=S.appUrl?S.appUrl.replace(/[?#].*$/,''):'';o.textContent=okr?(base?base+'?room='+FD.room:'?room='+FD.room):'رقم غرفة غير صالح'};
INP.fd_url=v=>{S.appUrl=/^https?:\/\/[^\s<>"']*$/.test(v)?v:'';save()};
INP.fd_wa=v=>{const d=AR(v).replace(/\D/g,'');S.wa=d;save()};
/* ---------- الأدلة والتجارب ---------- */
const PAPERS=[
 {k:'dl',lv:'تحليل تجميعي لتجارب ميدانية',ver:1,t:'DellaVigna, S., &amp; Linos, E. (2022). RCTs to scale: Comprehensive evidence from two nudge units. <i>Econometrica, 90</i>(1), 81–116.',c:'١٢٦ تجربة عشوائية و٢٣ مليون شخص: متوسط أثر وحدات الدفع ≈ ١٫٤ نقطة مئوية (≈٨٪) مقابل أثر أكبر بكثير في الأوراق الأكاديمية، ويُفسَّر معظم الفرق بانتقاء النشر. رقم ٨٫٧ نقطة للأوراق ورد في نسخة NBER (WP 27594).',u:'المختبر: «قصّ الواقعية»'},
 {k:'gr',lv:'تصنيف / مراجعة',ver:1,t:'Gray, C. M., Santos, C., Bielova, N., &amp; Mildner, T. (2024). An ontology of dark patterns knowledge. <i>CHI ’24</i>, Article 289, 1–22. https://doi.org/10.1145/3613904.3642436',c:'يجمع ٦٤ نوعاً من الأنماط المظلمة في هيكل واحد.',u:'كاشف الحيل + مراجع الأمانة'},
 {k:'ca',lv:'تجارب عشوائية على ريادة الأعمال',ver:1,t:'Camuffo, A., Gambardella, A., Messinese, D., Novelli, E., Paolucci, E., &amp; Spina, C. (2024). A scientific approach to entrepreneurial decision-making: Large-scale replication and extension. <i>Strategic Management Journal, 45</i>(6), 1209–1237. https://doi.org/10.1002/smj.3580',c:'٤ تجارب عشوائية على ٧٥٩ شركة: من تدرّبوا على نهج «الفرضية والاختبار» أنهوا الأفكار غير الواعدة أكثر.',u:'سجل التجارب + معايير الإيقاف'},
 {k:'cm',lv:'تجارب عشوائية',ver:0,t:'Camuffo, A., Cordova, A., Gambardella, A., &amp; Spina, C. (2020). A scientific approach to entrepreneurial decision making: Evidence from a randomized control trial. <i>Management Science, 66</i>(2), 564–586.',c:'أول تجربة عشوائية تُظهر أثر التفكير العلمي على قرارات رواد الأعمال.',u:'سجل التجارب'},
 {k:'nd',lv:'تجارب',ver:0,t:'Nunes, J. C., &amp; Drèze, X. (2006). The endowed progress effect. <i>Journal of Consumer Research, 32</i>(4), 504–512.',c:'منح تقدّماً مبدئياً (بطاقة مختومة مسبقاً) يرفع إتمام المهمة.',u:'نجمتان هدية في وضع الأطفال'},
 {k:'lg',lv:'تجربة ميدانية',ver:0,t:'Lepper, M. R., Greene, D., &amp; Nisbett, R. E. (1973). Undermining children’s intrinsic interest with extrinsic reward. <i>Journal of Personality and Social Psychology, 28</i>(1), 129–137.',c:'المكافأة المتوقعة قد تقلل الاهتمام الذاتي؛ لذلك النجوم هنا «معلومات» وبلا استغلال متكرر.',u:'منع تكرار النجوم'},
 {k:'md',lv:'تجارب',ver:0,t:'Mueller, C. M., &amp; Dweck, C. S. (1998). Praise for intelligence can undermine children’s motivation and performance. <i>Journal of Personality and Social Psychology, 75</i>(1), 33–52.',c:'مدح الجهد والعملية أفضل من مدح «الذكاء».',u:'رسائل المدح في الألعاب'},
 {k:'mt',lv:'دراسة قياسية',ver:0,t:'Mathur, A., Acar, G., Friedman, M. J., Lucherini, E., Mayer, J., Chetty, M., &amp; Narayanan, A. (2019). Dark patterns at scale. <i>Proceedings of the ACM on Human-Computer Interaction, 3</i>(CSCW), Article 81.',c:'مسح لنحو ١١ ألف موقع تسوق وجد أنماطاً مظلمة منتشرة، بينها عدّادات وندرة مضللة.',u:'مراجع الأمانة'},
 {k:'kh',lv:'تجارب مخبرية',ver:0,t:'Kahneman, D., Fredrickson, B. L., Schreiber, C. A., &amp; Redelmeier, D. A. (1993). When more pain is preferred to less: Adding a better end. <i>Psychological Science, 4</i>(6), 401–405.',c:'الذكرى تتأثر بالذروة واللحظة الأخيرة أكثر من المدة.',u:'رحلة الشعور'},
 {k:'fr',lv:'مراجعة وتحليل تجميعي',ver:0,t:'Frederick, S., Lee, L., &amp; Baskin, E. (2014). The limits of attraction. <i>Journal of Marketing Research, 51</i>(4), 487–507.',c:'أثر الطُّعم أضعف وأقل ثباتاً مما شاع.',u:'مثال الطُّعم'},
 {k:'sc',lv:'تحليل تجميعي',ver:0,t:'Scheibehenne, B., Greifeneder, R., &amp; Todd, P. M. (2010). Can there ever be too many options? <i>Journal of Consumer Research, 37</i>(3), 409–425.',c:'أثر كثرة الخيارات يتفاوت ومتوسطه قريب من الصفر.',u:'تقليل الخيارات بحذر'},
 {k:'rk',lv:'تجارب',ver:0,t:'Roediger, H. L., &amp; Karpicke, J. D. (2006). Test-enhanced learning. <i>Psychological Science, 17</i>(3), 249–255.',c:'الاختبار الذاتي يعزز التذكر أكثر من إعادة القراءة.',u:'أسئلة «اسأل صح» و«كاشف الحيل»'},
 {k:'lv',lv:'مراجعة نظرية',ver:0,t:'Lemon, K. N., &amp; Verhoef, P. C. (2016). Understanding customer experience throughout the customer journey. <i>Journal of Marketing, 80</i>(6), 69–96.',c:'إطار رحلة العميل وتجربته عبر نقاط التماس.',u:'التوأم والخرائط'},
 {k:'ico',lv:'تنظيم / إرشاد',ver:0,t:'UK Information Commissioner’s Office. (2020). <i>Age appropriate design: A code of practice for online services.</i>',c:'معايير تصميم آمن للأطفال: تقليل البيانات وعدم استغلال الانتباه.',u:'وضع الأطفال'},
 {k:'mm',lv:'كتاب',ver:0,t:'Fitzpatrick, R. (2013). <i>The Mom Test.</i>',c:'اسأل عن الماضي لا عن المستقبل المتخيَّل.',u:'اسأل صح'}];
let PF='all';
AV.evid=function(){
 const list=PAPERS.filter(p=>PF==='all'||(PF==='ver'&&p.ver)||(PF==='unv'&&!p.ver));
 return '<div class="card"><h2>📚 الأدلة</h2><div class="mut">✅ = تحققت من المؤلفين والمجلة والسنة عبر بحث في الويب أثناء بناء هذه النسخة. 🔎 = من معرفتي ولم أتحقق منها هنا، <b>راجعها قبل الاستشهاد الرسمي</b>. لا أضمن أن فكرة «لم تُرَ في أي تطبيق»؛ هذه قائمة ميزات مدمجة أراها غير شائعة.</div><div class="row" style="margin-top:6px">'+[['all','الكل'],['ver','✅ متحقق'],['unv','🔎 للمراجعة']].map(x=>'<button class="tab '+(PF===x[0]?'on':'')+'" data-act="pf" data-f="'+x[0]+'">'+x[1]+'</button>').join('')+'</div></div>'+list.map(p=>'<div class="card"><div class="row sp"><span class="pill">'+(p.ver?'✅ متحقق':'🔎 للمراجعة')+'</span><span class="pill">'+p.lv+'</span></div><div dir="ltr" style="text-align:left;font-size:.82rem;margin:6px 0">'+p.t+'</div><div>'+p.c+'</div><div class="tiny">مستخدم في: '+p.u+'</div></div>').join('')+expCard()};
ACT.pf=d=>{PF=d.f;render()};
let EX={h:'',m:'',n:'',kill:''};
function expCard(){return '<div class="card"><h2>🧾 سجل التجارب المسبق</h2><div class="mut">اكتب الفرضية ومعيار الإيقاف <b>قبل</b> أن ترى النتائج. هذا ما يمنعنا من تبرير الفشل لاحقاً.</div><div class="grid g2" style="margin-top:6px"><div><label>الفرضية</label><input data-in="ex_h" value="'+esc(EX.h)+'" maxlength="140" placeholder="لو غيّرنا ... فإن ... سيرتفع"></div><div><label>المقياس</label><input data-in="ex_m" value="'+esc(EX.m)+'" maxlength="80"></div><div><label>حجم العيّنة المخطط</label><input data-in="ex_n" value="'+esc(EX.n)+'" inputmode="numeric" maxlength="8"></div><div><label>معيار الإيقاف (Kill)</label><input data-in="ex_k" value="'+esc(EX.kill)+'" maxlength="100" placeholder="نوقف إذا الأثر أقل من ..."></div></div><button class="btn go" data-act="exadd" style="margin-top:8px;width:100%">➕ سجّل التجربة</button>'+(S.exps.length?'<table class="tbl" style="margin-top:8px"><tr><th>الفرضية</th><th>المقياس</th><th>N</th><th>الإيقاف</th><th>الحالة</th><th></th></tr>'+S.exps.map((e,i)=>'<tr><td>'+esc(e.h)+'</td><td>'+esc(e.m)+'</td><td>'+esc(e.n)+'</td><td>'+esc(e.k)+'</td><td><button class="tab" data-act="exst" data-i="'+i+'">'+esc(e.s)+'</button></td><td><button class="tab" data-act="exdel" data-i="'+i+'" aria-label="حذف">🗑️</button></td></tr>').join('')+'</table>':'<div class="mut" style="margin-top:8px">لا توجد تجارب بعد.</div>')+'</div>'}
INP.ex_h=v=>{EX.h=v};INP.ex_m=v=>{EX.m=v};INP.ex_n=v=>{EX.n=AR(v)};INP.ex_k=v=>{EX.kill=v};
ACT.exadd=()=>{if(!EX.h.trim()||!EX.kill.trim()){toast('الفرضية ومعيار الإيقاف مطلوبان');return}S.exps.push({h:EX.h.trim().slice(0,140),m:EX.m.trim().slice(0,80),n:EX.n.trim().slice(0,8),k:EX.kill.trim().slice(0,100),s:'مخطط',d:new Date().toISOString().slice(0,10)});EX={h:'',m:'',n:'',kill:''};save();render()};
ACT.exst=d=>{const e=S.exps[+d.i],o=['مخطط','جارٍ','أُوقفت','استمرار'];e.s=o[(o.indexOf(e.s)+1)%4];save();render()};
ACT.exdel=d=>{S.exps.splice(+d.i,1);save();render()};

/* ---------- الحوكمة ---------- */
const GUARD=[['k1','لا فلوس حقيقية ولا دفع في وضع الأطفال',1],['k2','لا أسماء ولا أرقام هواتف ولا مواقع من الطفل',1],['k3','بوابة حسابية قبل وضع الكبار',1],['k4','لا عدّادات وهمية ولا ندرة وهمية',1],['k5','يمكن الإيقاف والتكرار بلا عقوبة',1],['k6','احترام «تقليل الحركة» في الجهاز',1],['k7','النجوم لا تتكرر لنفس المهمة (منع الاستغلال)',1],['a1','مراجعة ولي الأمر لمحتوى الأطفال دورياً',0],['a2','تحديد من يرى التقارير وكم مدة الاحتفاظ بها',0],['a3','اختبار مع أطفال حقيقيين بموافقة الأهل قبل الإطلاق',0]];
let SL={join:2,cancel:2};
AV.gov=function(){
 const ratio=SL.cancel/Math.max(1,SL.join);
 const decs=S.decisions.length?S.decisions.slice().reverse().slice(0,10).map(d=>'<div>'+esc(d.d)+' — '+esc(d.t)+'</div>').join(''):'<div class="mut">لا قرارات بعد.</div>';
 return '<div class="card"><h2>🛡️ الحوكمة وسلامة الأطفال</h2></div><div class="card"><b>قائمة الضمانات</b>'+GUARD.map(g=>'<div style="padding:7px 0;border-bottom:1px solid var(--line)">'+(g[2]?'✅':'<button class="tab '+(S.gov[g[0]]?'on':'')+'" data-act="gv" data-k="'+g[0]+'" aria-pressed="'+!!S.gov[g[0]]+'">'+(S.gov[g[0]]?'☑️':'⬜')+'</button>')+' '+g[1]+(g[2]?' <span class="tiny">(مدمج في التطبيق)</span>':'')+'</div>').join('')+'</div>'+
 '<div class="card"><h3>🧲 مقياس الاحتكاك (Sludge)</h3><div class="mut">كم خطوة للاشتراك وكم للإلغاء؟ الاحتكاك غير المتكافئ علامة خطر.</div><div class="grid g2"><div><label>خطوات الاشتراك: <b id="slj">'+SL.join+'</b></label><input type="range" min="1" max="10" value="'+SL.join+'" data-in="slj" style="padding:0"></div><div><label>خطوات الإلغاء: <b id="slc">'+SL.cancel+'</b></label><input type="range" min="1" max="10" value="'+SL.cancel+'" data-in="slc" style="padding:0"></div></div><div id="slr" class="kpi" style="margin-top:8px;border-color:'+(ratio>1.5?'#fb7185':'#34d399')+'"><b>'+nf(ratio)+' ×</b><small>'+(ratio>1.5?'⚠️ الإلغاء أصعب بوضوح — أعد التصميم':'✅ متوازن')+'</small></div></div>'+
 '<div class="card"><h3>📓 سجل القرارات</h3><div class="row"><input id="dec" data-in="dec" maxlength="140" placeholder="مثال: قررنا إيقاف تجربة X لأن ..." style="flex:1"><button class="btn go" data-act="decadd">سجّل</button></div><div class="feed" style="margin-top:6px">'+decs+'</div><button class="btn" data-act="exp" style="margin-top:8px">📤 تصدير كل بياناتي (JSON)</button><textarea id="expt" readonly rows="5" style="display:none;direction:ltr;margin-top:8px" aria-label="بيانات التصدير"></textarea><button class="btn rose" data-act="wipe" style="margin-top:8px">🧹 مسح بياناتي من هذا الجهاز</button></div>'};
ACT.gv=d=>{S.gov[d.k]=!S.gov[d.k];save();render()};
INP.slj=v=>{SL.join=+v;$('#slj').textContent=v;slr()};INP.slc=v=>{SL.cancel=+v;$('#slc').textContent=v;slr()};
function slr(){const r=SL.cancel/Math.max(1,SL.join),e=$('#slr');e.style.borderColor=r>1.5?'#fb7185':'#34d399';e.innerHTML='<b>'+nf(r)+' ×</b><small>'+(r>1.5?'⚠️ الإلغاء أصعب بوضوح — أعد التصميم':'✅ متوازن')+'</small>'}
let DEC='';INP.dec=v=>{DEC=v};
ACT.decadd=()=>{if(!DEC.trim())return;S.decisions.push({d:new Date().toISOString().slice(0,10),t:DEC.trim().slice(0,140)});DEC='';save();render()};
ACT.exp=()=>{const t=$('#expt');t.style.display='block';t.value=JSON.stringify({exps:S.exps,decisions:S.decisions,offers:S.offers,sales:S.sales,gov:S.gov},null,1);t.focus();t.select()};
ACT.wipe=()=>{if(confirm('سيُمسح كل ما حفظته على هذا الجهاز (النجوم والعروض والتجارب). متأكد؟')){try{localStorage.removeItem(KEY)}catch(e){}S={stars:2,done:{},voice:true,sound:true,lights:{},decisions:[],exps:[],offers:[],sales:[],gov:{},appUrl:'',wa:'',av:'🐻'};V={mode:'kids',view:'hub',tab:'twin'};render()}};

/* ---------- الإقلاع ---------- */
document.addEventListener('change',e=>{if(e.target.dataset&&e.target.dataset.rr)render()});
if(START!=='hub'&&KV[START]){V.view=START}
render();
if(V.view==='hub'&&!S.done.welcomed){S.done.welcomed=1;save();setTimeout(()=>speak('أهلاً يا بطل! اختر مغامرة'),400)}
</script>
</body>
</html>
"""

PAGE = PAGE.replace("__ROOM__", ROOM).replace("__START__", START)

try:
    st.iframe(PAGE, width="stretch", height=1100)
except Exception:  # إصدارات أقدم من ستريمليت
    import streamlit.components.v1 as components
    components.html(PAGE, height=1100, scrolling=True)
