"""
منظومة فارس العصيمي v15 — «المحرك الموحّد» (Single-State Reactive Engine)
=======================================================================
أربعة مشاريع في نواة واحدة وحالة واحدة (STATE):
  ١) سكن جامعة 3 (التوأم الرقمي)   ٢) مَقسوم (صيد الأيل)
  ٣) لقطة (المزاد الهولندي)        ٤) التجزئة الميدانية (حماية السيارة)
أي فعل في أي مشروع يمر عبر حلقة واحدة  emit → ripple  فيحدّث: الشريط العلوي، الرسم الزمني،
خريطة التأثير، المستشار، وتقارير واتساب. الصفحة مستقلة (localStorage) والخادم يحرس الدخول فقط.
تشغيل: streamlit run faris_os_v15.py   — أسرار اختيارية: FARIS_PIN (أو MAQSOOM_PIN) و LAQTA_PHONE
"""
import hmac
import re
import time

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="منظومة فارس v15", page_icon="🧭", layout="centered",
                   initial_sidebar_state="collapsed")


def _secret(name, default=""):
    try:
        return str(st.secrets.get(name, default)).strip()
    except Exception:
        return str(default)


PIN = _secret("FARIS_PIN") or _secret("MAQSOOM_PIN")
WA_PHONE = re.sub(r"\D", "", _secret("LAQTA_PHONE", "966566261868"))[:15]
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _qp(key):
    try:
        v = st.query_params.get(key, "")
        return v[0] if isinstance(v, list) else str(v)
    except Exception:
        return ""


ROOM = _qp("room").translate(AR_DIGITS)
ROOM = ROOM if re.fullmatch(r"[1-6][0-9]{2}", ROOM) else ""
BASKET = "1" if ROOM and _qp("basket") == "1" else ""
VERIFY = "1" if ROOM and _qp("verify") == "1" else ""

st.markdown("""<style>
header[data-testid="stHeader"], #MainMenu, footer, div[data-testid="stToolbar"]{display:none!important}
.stApp{background:#070b14!important}
.block-container{max-width:560px!important;padding:0!important;margin:0 auto!important}
iframe{width:100%!important;border:none!important;display:block!important}
</style>""", unsafe_allow_html=True)

# ---------------- بوابة الدخول (على الخادم: hmac + 3 محاولات ثم قفل 60 ثانية) ----------------
st.session_state.setdefault("ok", False)
st.session_state.setdefault("fail", 0)
st.session_state.setdefault("lock_until", 0.0)
ROLE = "resident" if ROOM else "owner"

if ROLE == "owner" and PIN and not st.session_state["ok"]:
    st.markdown("<div style='height:18vh'></div><div style='text-align:center;color:#d7ff3a;font-weight:900;font-size:26px'>"
                "منظومة فارس v15</div>", unsafe_allow_html=True)
    locked = time.time() < st.session_state["lock_until"]
    with st.form("gate", clear_on_submit=True):
        pin_in = st.text_input("رمز الدخول", type="password")
        if st.form_submit_button("دخول", use_container_width=True):
            if locked:
                st.error("محاولات كثيرة. انتظر دقيقة.")
            elif hmac.compare_digest(pin_in.strip().encode(), PIN.encode()):
                st.session_state["ok"] = True
                st.session_state["fail"] = 0
                st.rerun()
            else:
                st.session_state["fail"] += 1
                if st.session_state["fail"] >= 3:
                    st.session_state["lock_until"] = time.time() + 60
                    st.session_state["fail"] = 0
                st.error("رمز غير صحيح")
    st.stop()

HTML_APP = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;800;900&display=swap" rel="stylesheet">
<style>
:root{--bg:#070b14;--card:#0e1628;--line:#1d2a44;--ink:#e8eefc;--mut:#8fa0bf;
--core:#d7ff3a;--sakan:#38bdf8;--maq:#ffb020;--laq:#a3e635;--car:#ff7a59;--bad:#ff5a4e;--ok:#34d399}
*{box-sizing:border-box;min-width:0}
html,body{margin:0;background:var(--bg);color:var(--ink);font-family:'Cairo',system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
body{padding-bottom:84px}
button{font-family:inherit;cursor:pointer;color:inherit}
.kpis{position:sticky;top:0;z-index:20;display:grid;grid-template-columns:repeat(3,1fr);gap:6px;padding:8px;background:linear-gradient(var(--bg) 78%,transparent)}
.k{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:6px 8px;text-align:center;min-height:56px}
.k b{display:block;font-size:19px;font-weight:900;line-height:1.2}.k span{font-size:10.5px;color:var(--mut);font-weight:700}
.k.cash b{color:var(--core)}.k.sakan b{color:var(--sakan)}.k.maq b{color:var(--maq)}.k.laq b{color:var(--laq)}.k.car b{color:var(--car)}.k.gw b{color:#c4b5fd}
main{padding:4px 10px 12px}
h2{font-size:17px;margin:10px 0 6px}h3{font-size:14px;margin:12px 0 4px;color:#ffd98a}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:12px;margin:8px 0}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.grow{flex:1}
.btn{min-height:48px;padding:0 14px;border-radius:14px;border:1.5px solid var(--line);background:#111c33;font-weight:800;font-size:14px}
.btn.p{background:var(--core);color:#0a1000;border-color:var(--core)}.btn.d{border-color:var(--bad);color:#ffb4ae}
.btn.s{min-height:40px;font-size:12.5px;padding:0 10px}.btn[disabled]{opacity:.4}
.chip{min-height:40px;padding:0 12px;border-radius:99px;border:1.5px solid var(--line);background:transparent;font-weight:800;font-size:13px}
.chip.on{background:var(--core);color:#0a1000;border-color:var(--core)}
.sub{display:flex;gap:6px;overflow-x:auto;padding:2px 0 6px}.sub .chip{flex:none}
.mut{color:var(--mut);font-size:12px}.big{font-size:30px;font-weight:900}
.bar{height:10px;background:#16223a;border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;border-radius:99px;transition:width .4s}
.tog{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-weight:700;font-size:13px}
.sw{width:52px;height:30px;border-radius:99px;background:#26344f;border:0;position:relative;flex:none}
.sw::after{content:'';position:absolute;top:3px;inset-inline-end:3px;width:24px;height:24px;border-radius:50%;background:#fff;transition:.2s}
.sw.on{background:var(--ok)}.sw.on::after{inset-inline-end:25px}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.rm{min-height:46px;border-radius:12px;border:1.5px solid var(--line);background:#101a2e;font-weight:900;font-size:13px}
.rm.clean{border-color:#16a34a;color:#86efac}.rm.cooking{border-color:var(--maq);background:#3a2a06}.rm.basket{border-color:var(--ok);background:#06281c}
.rm.violation{border-color:var(--bad);background:#3a0d0a}.rm.fault{box-shadow:inset 0 -4px 0 var(--sakan)}
.nav{position:fixed;bottom:0;inset-inline:0;z-index:30;display:grid;grid-template-columns:repeat(5,1fr);background:#0a1122;border-top:1px solid var(--line);padding-bottom:env(safe-area-inset-bottom)}
.nav button{min-height:62px;border:0;background:transparent;font-size:11.5px;font-weight:800;color:var(--mut);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}
.nav button span{font-size:20px}.nav button.on{color:var(--core)}
.sheet,.gate{position:fixed;inset:0;z-index:50;display:none;background:rgba(0,0,0,.6)}
.sheet.on,.gate.on{display:block}
.sheet>div,.gate>div{position:absolute;bottom:0;inset-inline:0;max-height:88%;overflow:auto;background:#0e1526;border-top:2px solid var(--core);border-radius:22px 22px 0 0;padding:16px 14px 26px}
.gate>div{border-top-color:var(--bad)}
.feed div{padding:6px 0;border-bottom:1px dashed var(--line);font-size:12.5px}
.tag{font-size:10.5px;font-weight:900;padding:2px 8px;border-radius:99px;margin-inline-end:6px;color:#0a1000}
table{width:100%;border-collapse:collapse;font-size:12px}th,td{padding:6px 4px;border-bottom:1px solid var(--line);text-align:start;vertical-align:top}th{color:var(--mut)}
textarea{width:100%;min-height:130px;background:#0a1122;color:var(--ink);border:1px solid var(--line);border-radius:12px;padding:8px;font-family:inherit;font-size:13px}
input[type=range]{width:100%;accent-color:var(--core)}
.pulse{stroke-dasharray:6 6;animation:dash .9s linear 2}@keyframes dash{to{stroke-dashoffset:-24}}
.ring{position:relative;width:170px;height:170px;margin:4px auto}.ring svg{width:100%;height:100%;transform:rotate(-90deg)}
.ring .mid{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.hold{scroll-margin-top:170px;scroll-margin-bottom:100px;position:relative;width:100%;min-height:64px;border:0;border-radius:18px;background:#16243d;font-weight:900;font-size:16px;overflow:hidden;touch-action:none}
.hold i{position:absolute;inset:0;background:var(--core);transform-origin:right;transform:scaleX(0)}.hold span{position:relative}.hold.on span{color:#0a1000}
.wrap{position:relative;height:104px;border-radius:16px;overflow:hidden;border:2px solid var(--maq);background:#16223a;display:flex;align-items:center;justify-content:center;text-align:center}
.wrap canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none}
.toast{pointer-events:none;position:fixed;bottom:76px;inset-inline:14px;z-index:60;background:#fff;color:#0a1000;border-radius:14px;padding:10px 12px;font-weight:800;font-size:13px;text-align:center;transform:translateY(300px);opacity:0;transition:.25s}
.toast.on{transform:none;opacity:1}
@media (prefers-reduced-motion:reduce){.pulse{animation:none}}
</style></head><body>
<div class="kpis" id="kpis"></div>
<main id="view"></main>
<nav class="nav" id="nav"></nav>
<div class="sheet" id="sheet"><div id="sheetIn"></div></div>
<div class="gate" id="gate"><div id="gateIn"></div></div>
<div class="toast" id="toast"></div>
<script>
'use strict';
const ROLE='__ROLE__', ROOM='__ROOM__', WA_PHONE='__WA__', Q_BASKET='__BASKET__', Q_VERIFY='__VERIFY__';
let TESTING=false;
const KEY='faris_os_v15';
const SLA=48, PDAY=100, CCAP=3000;
const E=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const r1=x=>Math.round(x*10)/10, r0=Math.round;
const $=s=>document.querySelector(s);
const PROJ={sakan:{n:'سكن جامعة 3',c:'var(--sakan)',i:'🏢'},maq:{n:'مَقسوم',c:'var(--maq)',i:'🤝'},laq:{n:'لقطة',c:'var(--laq)',i:'⚡'},car:{n:'حماية السيارة',c:'var(--car)',i:'🚗'},core:{n:'النواة',c:'var(--core)',i:'🧭'}};
const STAGES=['استُلم','أُسند','قيد العمل','بانتظار تأكيد الساكن','أُغلق'];
const BIDDERS=[{id:'saad',n:'سعد (مندفع)',th:.15},{id:'nayef',n:'نايف (متوازن)',th:.45},{id:'rakan',n:'راكان (قناص)',th:.75}];
const FLOORS=[7,7,19,19,19,19];
const ROOMS=[];FLOORS.forEach((n,i)=>{for(let k=1;k<=n;k++)ROOMS.push(String(i+1)+String(k).padStart(2,'0'));});
const ITEMS=['مكيف','تسريب','كهرباء','أخرى'];
const UR={'مكيف':'اے سی','تسريب':'پانی کا رساؤ','كهرباء':'بجلی','أخرى':'دوسرا مسئلہ'};
const REWARDS=[{l:'🎁 قطعة إضافية مجاناً',w:45,p:'GIFT'},{l:'🤝 خصم 15 ريال لصديقك',w:35,p:'DUO'},{l:'⚡ تغليف فاخر وأولوية تسليم',w:15,p:'VIP'},{l:'🏆 خصم 10 ريال إضافي',w:5,p:'JACK'}];

/* ============ 1. الحالة الموحدة ============ */
const DEF=()=>({v:15,hours:0,
 pol:{shield:true,basket:true,pareto:true},
 rooms:{},closed:[],fstreak:[0,0,0,0,0,0],gw:50,complaints:0,peak:0,violations:0,shieldBlocks:0,sweeps:0,portalDone:{},
 maq:{cap:4,bundle:132,seat:44,retail:66,seats:[],profit:0,cycles:0,lam:.08},
 laq:{start:75,floor:45,unit:30,step:1,sec:15,stock:5,claimed:0,t0:Date.now(),skip:0,bidders:true,sold:{},sales:[],profit:0,over:false,lastPieceStep:null,user:null,round:1,name:'بكج حماية السيارة'},
 car:{capital:300,packs:10,price:60,sold:3,fuel:20,hours:2,share:60},
 gt:{R:10,T:14,P:-3,Sx:-6,g:.3,repair:65,delay:2},
 hist:[],feed:[],audit:[]});
const FREE=['rooms','portalDone','sold'];
function merge(d,s){if(!s||typeof s!=='object')return d;for(const k in d){if(!(k in s))continue;const a=d[k],b=s[k];
 if(FREE.includes(k)&&b&&typeof b==='object')d[k]=b;
 else if(a&&typeof a==='object'&&!Array.isArray(a)&&b&&typeof b==='object'&&!Array.isArray(b))d[k]=merge(a,b);
 else if(typeof a===typeof b||a===null)d[k]=b;}
 return d;}
let S=DEF();
try{S=merge(DEF(),JSON.parse(localStorage.getItem(KEY)||'null'));}catch(e){S=DEF();}
S.laq.sold=S.laq.sold||{};
const V={tab:'dash',sub:'sakan',floor:3,hide:false,auto:null};
const LASTD={},PULSE={};
let M={},G={};
function save(){if(TESTING)return;try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}

/* ============ 2. المحرك: المقاييس والمعادلات ============ */
const lateDays=h=>h>SLA?Math.ceil((h-SLA)/24):0;
function faults(){const o=[];for(const c in S.rooms){const f=S.rooms[c].fault;if(f)o.push(Object.assign({room:c,open:true},f));}S.closed.forEach(f=>o.push(Object.assign({open:false},f)));return o;}
function deduction(){return Math.min(CCAP,faults().reduce((a,f)=>a+lateDays(f.hoursOpen)*PDAY,0));}
function stagTrust(){const m=S.maq;let t=0;m.seats.forEach(s=>{t+=s.paid?1:(s.grace?.9*Math.exp(-m.lam*s.waitH*.5):Math.exp(-m.lam*s.waitH));});return 100*t/m.cap;}
function laqSec(){return (Date.now()-S.laq.t0)/1000+(S.laq.skip||0);}
function laqPrice(sec){const L=S.laq;return Math.max(L.floor,L.start-Math.floor(Math.max(0,sec)/L.sec+1e-9)*L.step);}
const laqStep=sec=>Math.floor(Math.max(0,sec)/S.laq.sec+1e-9);
const trigPrice=b=>S.laq.start-b.th*(S.laq.start-S.laq.floor);
const laqLeft=()=>S.laq.stock-S.laq.claimed;
function snatchRisk(){const L=S.laq;if(L.over||laqLeft()<=0)return 100;if(!L.bidders)return 0;
 const f=(L.start-laqPrice(laqSec()))/(L.start-L.floor);let keep=1;
 BIDDERS.forEach(b=>{if(L.sold[b.id])return;const q=f>=b.th?.5:.35*Math.pow(f/b.th,2);keep*=(1-q);});
 let r=1-keep;if(laqLeft()<=1)r=Math.min(1,r*1.25);return clamp(r*100,0,99);}
function optStop(){const L=S.laq;const left=laqLeft();if(L.over||left<=0)return null;if(!L.bidders)return L.floor;
 const act=BIDDERS.filter(b=>!L.sold[b.id]).map(trigPrice).sort((a,b)=>b-a);
 if(act.length<left)return L.floor;return Math.min(laqPrice(laqSec()),Math.ceil(act[left-1])+L.step);}
function carCalc(){const c=S.car;const gross=c.sold*c.price,net=gross-c.capital-c.fuel;
 return{gross,net,rec:100*gross/c.capital,hourly:c.hours?gross/c.hours:0,profit:Math.max(0,net),fShare:net>0?net*c.share/100:0,pShare:net>0?net*(100-c.share)/100:0};}
function computeSimMetrics(){
 const V0=ROOMS.filter(c=>S.rooms[c]&&S.rooms[c].status==='violation').length;
 const m=S.maq,L=S.laq,car=carCalc();
 const prices=L.sales.map(x=>x.price);
 const o={compliance:r0(100*(1-V0/ROOMS.length)),goodwill:r0(S.gw),peakEnd:r0(100*(S.peak+1)/(S.peak+S.complaints+2)),deduction:deduction(),
  maqNet:m.profit,stagTrust:r0(stagTrust()),laqNet:L.profit,avgClosed:prices.length?r1(prices.reduce((a,b)=>a+b,0)/prices.length):null,
  carNet:car.profit,recPct:r0(car.rec),snatch:r0(snatchRisk()),stop:optStop()};
 o.totalNet=o.maqNet+o.laqNet+o.carNet;return o;}
function computeGameTheoryState(){const g=S.gt,R=g.R,T=g.T,P=g.P,Sx=g.Sx;
 const pd=T>R&&R>P&&P>Sx,alt=2*R>T+Sx;
 const gs=pd?Math.min(1-(T-R)/(R-Sx),(R-P)/(T-P)):0;
 const DR=(PDAY*g.delay)/Math.max(1,g.repair);
 return{pd,alt,gStar:gs,stable:pd&&alt&&g.g<gs,DR,dominant:DR>1};}

/* ============ 3. حلقة التأثير الموحدة ============ */
function emit(src,msg,delta){S.feed.unshift({h:S.hours,ts:Date.now(),src,msg,delta:delta==null?null:delta});S.feed.length=Math.min(S.feed.length,40);
 S.audit.unshift({ts:Date.now(),src,msg});S.audit.length=Math.min(S.audit.length,200);if(delta!=null)LASTD[src]=delta;PULSE[src]=Date.now();}
function ripple(opt){M=computeSimMetrics();G=computeGameTheoryState();
 const last=S.hist[S.hist.length-1],pt={h:S.hours,cash:M.totalNet,comp:M.compliance,gw:M.goodwill,tr:M.stagTrust};
 if(!last||last.cash!==pt.cash||last.comp!==pt.comp||last.gw!==pt.gw||last.tr!==pt.tr||last.h!==pt.h){S.hist.push(pt);if(S.hist.length>150)S.hist.shift();}
 save();if(TESTING)return;renderKpis();if(!(opt&&opt.keep))renderView();}
function toast(t){if(TESTING)return;const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove('on'),2400);}
function openSheet(h){$('#sheetIn').innerHTML=h;$('#sheet').classList.add('on');}
function closeSheet(){$('#sheet').classList.remove('on');}
/* بوابة التمهّل (النظام البطيء): نقاط تحقق + تأخير 1.2ث قبل التفعيل */
function gate(title,checks,onOk,warn){
 $('#gateIn').innerHTML='<h2>'+E(title)+'</h2>'+(warn?'<div class="mut">'+E(warn)+'</div>':'')+checks.map((c,i)=>'<label class="tog"><span>'+E(c)+'</span><input type="checkbox" class="gc" style="width:26px;height:26px"></label>').join('')
 +'<div class="row" style="margin-top:12px"><button class="btn grow" data-a="gateX">إلغاء</button><button class="btn d grow" id="gateOk" disabled>تأكيد</button></div>';
 $('#gate').classList.add('on');let ready=false;setTimeout(()=>{ready=true;upd();},1200);
 const upd=()=>{$('#gateOk').disabled=!(ready&&[...document.querySelectorAll('.gc')].every(x=>x.checked));};
 document.querySelectorAll('.gc').forEach(x=>x.onchange=upd);
 $('#gateOk').onclick=()=>{$('#gate').classList.remove('on');onOk();};}

/* ============ 4. سكن جامعة 3 ============ */
const roomOf=c=>S.rooms[c]||(S.rooms[c]={status:'ok',fault:null});
const floorOf=c=>Number(c[0]);
function issueViolation(c,why){const r=roomOf(c);
 if(S.pol.shield&&r.fault){S.shieldBlocks++;emit('sakan','🛡️ درع العدالة منع مخالفة '+c+' (عطل مفتوح: '+r.fault.item+')');return false;}
 r.status='violation';S.fstreak[floorOf(c)-1]=0;S.complaints++;S.violations++;S.gw=clamp(S.gw-8,0,100);
 emit('sakan','مخالفة '+c+(why?' — '+why:'')+': سلسلة الدور تنكسر، الودّ −8',-8);return true;}
function detectHeater(c){const r=roomOf(c);if(r.status==='cooking'||r.status==='violation')return;
 if(S.pol.basket){r.status='cooking';emit('sakan','رصد سخان في '+c+' — دعوة «سبت المُسلّم» أُرسلت');}else issueViolation(c,'سخان (سبت المُسلّم معطّل)');}
function basketDeliver(c){const r=roomOf(c);
 if(r.status==='cooking'){r.status='basket';S.peak++;S.gw=clamp(S.gw+6,0,100);emit('sakan','الساكن '+c+' سلّم السخان طوعاً: لحظة ذروة + ودّ +6',6);return true;}
 if(r.status==='violation'){emit('sakan','ادّعاء تسليم من '+c+' بانتظار تأكيد المشرف (المخالفة قائمة)');return false;}
 emit('sakan','لا يوجد رصد سخان على '+c);return false;}
function addFault(c,item){const r=roomOf(c);if(r.fault)return false;r.fault={item,hoursOpen:0,stage:0,batch:null};emit('sakan','بلاغ '+item+' في '+c);return true;}
function advanceFault(c){const f=roomOf(c).fault;if(!f||f.stage>=3)return false;f.stage++;emit('sakan','بلاغ '+c+' → '+STAGES[f.stage]);return true;}
function verifyFault(c){const r=roomOf(c),f=r.fault;if(!f||f.stage!==3)return false;
 S.closed.push({room:c,item:f.item,hoursOpen:f.hoursOpen});r.fault=null;S.peak++;S.gw=clamp(S.gw+2,0,100);
 emit('sakan','الساكن '+c+' أكد الإصلاح ('+f.hoursOpen+'س) — أُغلق البلاغ'+(lateDays(f.hoursOpen)?' وحُسم '+lateDays(f.hoursOpen)*PDAY+' ر.س':''),2);return true;}
function hotspots(){const g={};for(const c in S.rooms){const f=S.rooms[c].fault;if(f&&!f.batch){const k=floorOf(c)+'|'+f.item;(g[k]=g[k]||[]).push(c);}}
 return Object.keys(g).filter(k=>g[k].length>=2).map(k=>({floor:+k.split('|')[0],item:k.split('|')[1],rooms:g[k]}));}
function sweep(floor,item){let n=0;const id='B'+Date.now();for(const c in S.rooms){const f=S.rooms[c].fault;if(f&&floorOf(c)==floor&&f.item===item&&!f.batch){f.batch=id;n++;}}
 if(n){S.sweeps++;emit('sakan','مسار فني واحد للدور '+floor+' ('+item+') يجمع '+n+' بلاغات (80/20)');}return n;}
function tickOneHour(){S.hours++;
 for(const c in S.rooms){const f=S.rooms[c].fault;if(f)f.hoursOpen++;}
 S.maq.seats.forEach(s=>{if(!s.paid)s.waitH++;});
 if(S.hours%24===0)S.fstreak=S.fstreak.map((v,i)=>ROOMS.some(c=>floorOf(c)===i+1&&S.rooms[c]&&S.rooms[c].status==='violation')?0:v+1);
 emit('core','مرّت ساعة (الساعة '+S.hours+')');ripple();}

/* ============ 5. مَقسوم (صيد الأيل) ============ */
function maqJoin(){const m=S.maq;if(m.seats.length>=m.cap)return false;m.seats.push({paid:false,grace:false,waitH:0});emit('maq','انضم مشترٍ — مقعد '+m.seats.length+' (بانتظار الكاش)');return true;}
function maqPay(i){const s=S.maq.seats[i];if(!s||s.paid)return false;s.paid=true;emit('maq','تم استلام كاش المقعد '+(i+1)+' — ثقة الأيل ترتفع',1);return true;}
function maqGrace(i){const s=S.maq.seats[i];if(!s||s.paid||s.grace)return false;s.grace=true;emit('maq','مهلة 15 دقيقة للمقعد '+(i+1)+' (تثبيت الالتزام قبل الانسحاب)');return true;}
function maqCanClose(){const m=S.maq;if(m.seats.length<m.cap)return 'السلة غير مكتملة ('+m.seats.length+'/'+m.cap+'): لا طلب للمورد (صفر مخاطر مخزون).';
 if(m.seats.some(s=>!s.paid))return 'يوجد مقعد غير مدفوع كاش.';return '';}
function maqClose(){const m=S.maq;if(maqCanClose())return false;const p=m.seat*m.cap-m.bundle;m.profit+=p;m.cycles++;m.seats=[];emit('maq','أُغلقت سلة 4/4 كاش: الربح +'+p+' ر.س → صافي الكاش',p);return true;}

/* ============ 6. لقطة (المزاد الهولندي) ============ */
function laqSell(who,price,user){const L=S.laq;L.claimed++;L.sales.push({who,price,sec:r0(laqSec()),user:!!user});L.profit+=price-L.unit;
 if(laqLeft()===1)L.lastPieceStep=laqStep(laqSec());if(laqLeft()<=0)L.over=true;
 emit('laq',who+' ثبّت '+price+' ر.س (ربح '+(price-L.unit)+')',price-L.unit);}
function laqRun(){const L=S.laq;if(L.over||!L.bidders)return false;let sold=false;const sec=laqSec(),p=laqPrice(sec),st=laqStep(sec);
 for(const b of BIDDERS){if(L.sold[b.id]||laqLeft()<=0||p>trigPrice(b)+1e-9)continue;
  if(b.id==='rakan'&&laqLeft()===1&&L.lastPieceStep!=null&&st-L.lastPieceStep<2)continue;
  L.sold[b.id]=1;laqSell(b.n,p);sold=true;}
 return sold;}
function laqLock(){const L=S.laq;if(L.over||laqLeft()<=0||L.user)return false;const p=laqPrice(laqSec());
 let h=0;const base='LQ'+L.round+'-'+p+'-'+L.sales.length;for(const ch of base)h=(h*131+ch.charCodeAt(0))>>>0;
 let pick=h%100,acc=0,rw=REWARDS[0];for(const r of REWARDS){acc+=r.w;if(pick<acc){rw=r;break;}}
 L.user={price:p,code:'LQ-'+(h%65536).toString(16).toUpperCase().padStart(4,'0'),reward:rw.l,rcode:rw.p+'-'+((h>>>8)%65536).toString(16).toUpperCase().padStart(4,'0')};
 laqSell('أنت',p,true);return true;}
function laqNewRound(preset){const L=S.laq;
 if(preset==='padel')Object.assign(L,{start:45,floor:20,unit:20,step:1,sec:15,stock:2,name:'مقعد بادل طارئ — قروب 99'});
 else if(preset==='car')Object.assign(L,{start:75,floor:45,unit:30,step:1,sec:15,stock:5,name:'بكج حماية السيارة'});
 Object.assign(L,{claimed:0,t0:Date.now(),skip:0,sold:{},sales:[],over:false,lastPieceStep:null,user:null,round:L.round+1});
 emit('laq','جولة جديدة: '+L.name+' ('+L.start+'→'+L.floor+')');}

/* ============ 7. التجزئة الميدانية ============ */
function carSell(){const c=S.car;if(c.sold>=c.packs)return false;c.sold++;const k=carCalc();emit('car','بيع بكج '+c.sold+'/'+c.packs+' — استرداد رأس المال '+r0(k.rec)+'%',c.price);return true;}
function carFuel(n){S.car.fuel+=n;emit('car','بنزين +'+n+' ر.س يخصم من الصافي',-n);}
function carHour(){S.car.hours++;emit('car','ساعة عمل إضافية — العائد/ساعة '+r0(carCalc().hourly)+' ر.س');}

/* ============ 8. التقارير ============ */
function reportUrdu(){const L=['*آج کا کام — سکن جامعہ 3*','───────────'];let n=0;
 for(const c in S.rooms){const r=S.rooms[c];if(r.fault){n++;L.push(n+'. کمرہ '+c+' — '+(UR[r.fault.item]||r.fault.item)+' ('+r.fault.hoursOpen+' گھنٹے)');L.push('   ✅ ہو گیا | ❌ نہیں ہوا');}}
 const cook=ROOMS.filter(c=>S.rooms[c]&&S.rooms[c].status==='cooking');
 cook.forEach(c=>{n++;L.push(n+'. کمرہ '+c+' — ہیٹر کی ٹوکری واپس لینی ہے');L.push('   ✅ ہو گیا | ❌ نہیں ہوا');});
 if(!n)L.push('آج کوئی کام نہیں ✅');return L.join('\n');}
function reportContractor(){const fs=faults();const L=['*مستخلص صيانة — أستاذ باسم*','سكن جامعة 3 • الساعة '+S.hours,'───────────'];
 if(!fs.length)L.push('لا بلاغات في الدورة.');
 fs.forEach(f=>{const d=lateDays(f.hoursOpen);L.push('• '+f.room+' — '+f.item+' — '+f.hoursOpen+'س — '+(f.open?'مفتوح':'مغلق')+(d?' — تأخير '+d+' يوم = −'+d*PDAY+' ر.س':' — ضمن SLA'));});
 L.push('───────────','إجمالي الحسم: *'+M.deduction+' ر.س*'+(M.deduction>=CCAP?' (بلغ السقف الشهري)':''),'(SLA '+SLA+' ساعة، '+PDAY+' ر.س/يوم، سقف '+CCAP+')');return L.join('\n');}
function reportPartners(){const k=carCalc();return ['*تصفية الشركاء — منظومة فارس*','───────────',
 '🚗 حماية السيارة: بيع '+S.car.sold+'/'+S.car.packs+' • إجمالي '+k.gross+' • بنزين '+S.car.fuel,
 k.net>0?'   صافي '+k.net+' → فارس '+S.car.share+'% = '+r1(k.fShare)+' • الشريك '+(100-S.car.share)+'% = '+r1(k.pShare):'   لم يُسترد رأس المال بعد ('+r0(k.rec)+'%)',
 '🤝 مَقسوم: '+S.maq.cycles+' سلة مغلقة = +'+S.maq.profit+' ر.س','⚡ لقطة: '+S.laq.sales.length+' صفقة = +'+r1(S.laq.profit)+' ر.س',
 '───────────','*صافي الأرباح المحققة: '+r1(M.totalNet)+' ر.س*'].join('\n');}
const waLink=t=>'https://wa.me/?text='+encodeURIComponent(t);

/* ============ 9. الواجهة ============ */
function kpiDefs(){return[
 {k:'cash',c:'cash',v:r1(M.totalNet),u:' ر.س',l:'صافي الكاش المحقق',f:'مَقسوم + لقطة + التجزئة (أرباح بعد استرداد رأس المال)'},
 {k:'comp',c:'sakan',v:M.compliance+'%',l:'التزام الغرف',f:'التزام% = 100 × (1 − غرف المخالفة ÷ 90)'},
 {k:'gw',c:'gw',v:M.goodwill+'%',l:'الودّ والتعاون',f:'يبدأ 50؛ تسليم طوعي +6، تأكيد إصلاح +2، مخالفة −8'},
 {k:'tr',c:'maq',v:M.stagTrust+'%',l:'ثقة صيد الأيل',f:'ثقة% = 100 × مجموع(درجة كل مقعد) ÷ السعة. المدفوع 1، المهلة 0.9، غير المدفوع e^(−λ·ساعات الانتظار)'},
 {k:'risk',c:'laq',v:M.snatch+'%',l:'خطر الاقتناص',f:'1 − Π(1 − qᵢ) على المنافسين غير المنفّذين؛ qᵢ=0.35·(الهبوط÷عتبته)² ثم 0.5 عند العبور (نموذج تقريبي)'},
 {k:'rec',c:'car',v:M.recPct+'%',l:'استرداد رأس المال',f:'الإجمالي ÷ رأس المال = '+carCalc().gross+' ÷ '+S.car.capital}];}
function renderKpis(){$('#kpis').innerHTML=kpiDefs().map(k=>'<button class="k '+k.c+'" data-a="kpi" data-k="'+k.k+'" style="border:1px solid var(--line)"><b>'+E(k.v)+(k.k==='cash'?'<small style="font-size:11px">'+k.u+'</small>':'')+'</b><span>'+E(k.l)+'</span></button>').join('');}
function renderNav(){const T=[['dash','🧭','القمرة'],['proj','🏗️','المشاريع'],['lab','🧪','المختبر'],['rep','📲','التقارير'],['file','📘','الملف']];
 $('#nav').innerHTML=T.map(t=>'<button class="'+(V.tab===t[0]?'on':'')+'" data-a="tab" data-t="'+t[0]+'"><span>'+t[1]+'</span>'+t[2]+'</button>').join('');}
function renderView(){renderNav();const v=$('#view');
 if(V.tab==='dash')v.innerHTML=vDash();else if(V.tab==='proj')v.innerHTML=subNav()+({sakan:vSakan,maq:vMaq,laq:vLaq,car:vCar}[V.sub])();
 else if(V.tab==='lab')v.innerHTML=vLab();else if(V.tab==='rep')v.innerHTML=vRep();else v.innerHTML=vFile();
 if(V.tab==='lab')bindLab();if(V.tab==='proj'&&V.sub==='laq')bindLaq();if(V.tab==='file')bindFile();}
function subNav(){return '<div class="sub">'+['sakan','maq','laq','car'].map(k=>'<button class="chip '+(V.sub===k?'on':'')+'" data-a="sub" data-s="'+k+'">'+PROJ[k].i+' '+PROJ[k].n+'</button>').join('')+'</div>';}

/* --- القمرة --- */
function advisor(){const a=[];
 faults().filter(f=>f.open&&f.stage<4).forEach(f=>{if(f.hoursOpen>=SLA)a.push(['sakan','بلاغ '+f.room+' تجاوز SLA ('+f.hoursOpen+'س): الحسم يجري '+PDAY+' ر.س/يوم']);else if(f.hoursOpen>=SLA-12)a.push(['sakan','بلاغ '+f.room+' يقترب من SLA ('+(SLA-f.hoursOpen)+'س متبقية)']);});
 hotspots().forEach(h=>a.push(['sakan','بؤرة باريتو: '+h.rooms.length+' بلاغات «'+h.item+'» في الدور '+h.floor+' — اجمعها في مسار واحد']));
 S.maq.seats.forEach((s,i)=>{if(!s.paid&&s.waitH>=6)a.push(['maq','مقعد '+(i+1)+' ينتظر الكاش منذ '+s.waitH+'س — فعّل مهلة 15 دقيقة']);});
 if(S.maq.seats.length===S.maq.cap&&!maqCanClose())a.push(['maq','السلة 4/4 كاش — جاهزة للإغلاق (+'+(S.maq.seat*S.maq.cap-S.maq.bundle)+' ر.س)']);
 if(!S.laq.over&&M.snatch>=60&&!S.laq.user)a.push(['laq','خطر الاقتناص '+M.snatch+'%: نقطة التوقف المثلى '+M.stop+' ر.س والسعر الآن '+laqPrice(laqSec())]);
 if(M.recPct>=100&&carCalc().net>0)a.push(['car','رأس المال استُرد: الفائض يُوزّع '+S.car.share+'/'+(100-S.car.share)]);
 if(!a.length)a.push(['core','كل شيء مستقر. شغّل الساعة أو نفّذ فعلاً لترى التأثير يتدفق عبر المشاريع.']);return a.slice(0,5);}
function graphSvg(){const N={sakan:[60,50],maq:[280,50],laq:[60,190],car:[280,190]},C=[170,120];const now=Date.now();
 const val={sakan:M.compliance+'%',maq:M.stagTrust+'%',laq:M.snatch+'%',car:M.recPct+'%'};
 let s='<svg viewBox="0 0 340 240" style="width:100%;height:auto">';
 for(const k in N){const p=N[k],pu=now-(PULSE[k]||0)<1800,d=LASTD[k];
  s+='<line x1="'+p[0]+'" y1="'+p[1]+'" x2="'+C[0]+'" y2="'+C[1]+'" stroke="'+(pu?'#d7ff3a':'#26344f')+'" stroke-width="'+(pu?3:2)+'" class="'+(pu?'pulse':'')+'"/>';
  if(d!=null)s+='<text x="'+((p[0]+C[0])/2)+'" y="'+((p[1]+C[1])/2-6)+'" fill="#d7ff3a" font-size="11" font-weight="900" text-anchor="middle">'+(d>0?'+':'')+d+'</text>';}
 s+='<circle cx="170" cy="120" r="34" fill="#13203b" stroke="#d7ff3a" stroke-width="2.5"/><text x="170" y="116" fill="#d7ff3a" font-size="12" font-weight="900" text-anchor="middle">النواة</text><text x="170" y="132" fill="#fff" font-size="13" font-weight="900" text-anchor="middle">'+r0(M.totalNet)+'</text>';
 for(const k in N){const p=N[k];s+='<g data-a="goproj" data-s="'+k+'" style="cursor:pointer"><circle cx="'+p[0]+'" cy="'+p[1]+'" r="34" fill="#0e1628" stroke="'+({sakan:'#38bdf8',maq:'#ffb020',laq:'#a3e635',car:'#ff7a59'}[k])+'" stroke-width="2.5"/><text x="'+p[0]+'" y="'+(p[1]-3)+'" fill="#fff" font-size="11" font-weight="900" text-anchor="middle">'+PROJ[k].n.split(' ')[0]+'</text><text x="'+p[0]+'" y="'+(p[1]+14)+'" fill="#e8eefc" font-size="13" font-weight="900" text-anchor="middle">'+val[k]+'</text></g>';}
 return s+'</svg>';}
function vDash(){const col={sakan:'var(--sakan)',maq:'var(--maq)',laq:'var(--laq)',car:'var(--car)',core:'var(--core)'};
 return '<div class="card"><div class="row"><b class="grow">🧭 خريطة التأثير (من يؤثر على من)</b><span class="mut">ساعة '+S.hours+'</span></div>'+graphSvg()
 +'<div class="row"><button class="btn p grow" data-a="tick1">+1 ساعة</button><button class="btn grow" data-a="tick24">+24 ساعة</button><button class="btn '+(V.auto?'d':'')+'" data-a="auto">'+(V.auto?'⏸ إيقاف':'▶ تلقائي')+'</button></div></div>'
 +'<div class="card"><b>💡 المستشار (يتغير مع الحالة)</b>'+advisor().map(a=>'<div class="feed"><div><span class="tag" style="background:'+col[a[0]]+'">'+PROJ[a[0]].n+'</span>'+E(a[1])+'</div></div>').join('')+'</div>'
 +'<div class="card"><b>🧾 سجل التأثير الحي</b><div class="feed">'+(S.feed.slice(0,8).map(f=>'<div><span class="tag" style="background:'+col[f.src]+'">'+PROJ[f.src].n+'</span>'+E(f.msg)+(f.delta!=null?' <b style="color:var(--core)">('+(f.delta>0?'+':'')+f.delta+')</b>':'')+'</div>').join('')||'<div class="mut">لا أحداث بعد.</div>')+'</div></div>';}

/* --- سكن جامعة 3 --- */
function tog(k,l){return '<div class="tog"><span>'+l+'</span><button class="sw '+(S.pol[k]?'on':'')+'" data-a="pol" data-k="'+k+'" aria-label="'+E(l)+'"></button></div>';}
function vSakan(){const fl=V.floor;const codes=ROOMS.filter(c=>floorOf(c)===fl&&!(V.hide&&['clean','basket'].includes((S.rooms[c]||{}).status)));
 const hs=hotspots(),fs=faults().filter(f=>f.open);
 const streak=S.fstreak.map((v,i)=>'<div class="tog"><span>الدور '+(i+1)+'</span><span>'+v+' يوم '+(v>=30?'🥇':v>=14?'🥈':v>=7?'🥉':'')+'</span></div>').join('');
 return '<div class="card"><b>⚙️ السياسات السلوكية</b>'+tog('shield','درع العدالة (يمنع المخالفة مع عطل مفتوح)')+tog('basket','سبت المُسلّم (تسليم طوعي بدل المخالفة)')+tog('pareto','منع بؤر باريتو (جمع الأعطال المتكررة)')+'</div>'
 +'<div class="card"><div class="sub">'+[1,2,3,4,5,6].map(f=>'<button class="chip '+(fl===f?'on':'')+'" data-a="floor" data-f="'+f+'">الدور '+f+'</button>').join('')+'<button class="chip '+(V.hide?'on':'')+'" data-a="hide">إخفاء المنتهية</button></div>'
 +'<div class="grid">'+codes.map(c=>{const r=S.rooms[c]||{};return '<button class="rm '+(r.status||'')+(r.fault?' fault':'')+'" data-a="room" data-c="'+c+'">'+c+'</button>';}).join('')+'</div>'
 +'<div class="mut" style="margin-top:6px">🟩 نظيفة • 🟧 رصد سخان • 🟢 سلّم • 🟥 مخالفة • الخط الأزرق = بلاغ مفتوح</div></div>'
 +(hs.length?'<div class="card"><b>🎯 بؤر باريتو</b>'+hs.map(h=>'<div class="tog"><span>'+h.rooms.length+' × «'+E(h.item)+'» في الدور '+h.floor+' ('+h.rooms.join('، ')+')</span>'+(S.pol.pareto?'<button class="btn s p" data-a="sweep" data-f="'+h.floor+'" data-i="'+E(h.item)+'">مسار واحد</button>':'<span class="mut">معطّل</span>')+'</div>').join('')+'</div>':'')
 +'<div class="card"><b>🛠️ البلاغات المفتوحة ('+fs.length+')</b>'+(fs.map(f=>{const d=lateDays(f.hoursOpen);return '<div style="padding:8px 0;border-bottom:1px solid var(--line)"><div class="row"><b class="grow">'+f.room+' — '+E(f.item)+'</b><span class="mut">'+f.hoursOpen+'س'+(d?' • حسم '+d*PDAY:'')+'</span></div><div class="bar"><i style="width:'+(f.stage+1)*20+'%;background:'+(d?'var(--bad)':'var(--sakan)')+'"></i></div><div class="row" style="margin-top:6px"><span class="mut grow">'+STAGES[f.stage]+(f.batch?' • مسار واحد':'')+'</span>'+(f.stage<3?'<button class="btn s" data-a="adv" data-c="'+f.room+'">المرحلة التالية</button>':'<button class="btn s p" data-a="verify" data-c="'+f.room+'">تأكيد الساكن</button>')+'</div></div>';}).join('')||'<div class="mut">لا بلاغات.</div>')
 +'<div class="row" style="margin-top:8px"><b class="grow">حسم المقاول المستحق</b><span class="big" style="font-size:22px;color:'+(M.deduction?'var(--bad)':'var(--ok)')+'">'+M.deduction+' ر.س</span></div><div class="mut">SLA '+SLA+'س • '+PDAY+' ر.س/يوم • سقف '+CCAP+'. لا يُغلق البلاغ إلا بتأكيد الساكن (يردع الإغلاق الصوري).</div><button class="btn s" data-a="newmonth" style="margin-top:6px">بدء شهر جديد</button></div>'
 +'<div class="card"><b>🔥 سلاسل التزام الأدوار</b>'+streak+'<div class="mut">🥉 7 أيام • 🥈 14 • 🥇 30. تنكسر عند أي مخالفة في الدور.</div></div>'
 +'<div class="card"><b>📊 الودّ</b><div class="bar" style="margin:6px 0"><i style="width:'+M.goodwill+'%;background:#c4b5fd"></i></div><div class="mut">لحظات الذروة '+S.peak+' • شكاوى '+S.complaints+' • رضا الذات المتذكرة '+M.peakEnd+'% • منع الدرع '+S.shieldBlocks+'</div></div>';}
function roomSheet(c){const r=roomOf(c);
 openSheet('<h2>غرفة '+c+'</h2><div class="mut">الحالة: '+E({ok:'لم تُفحص',clean:'نظيفة',cooking:'رصد سخان',basket:'سلّم طوعاً',violation:'مخالفة'}[r.status])+(r.fault?' • بلاغ: '+E(r.fault.item)+' ('+STAGES[r.fault.stage]+')':'')+'</div>'
 +'<div class="row" style="margin-top:10px"><button class="btn grow" data-a="rs" data-w="clean" data-c="'+c+'">✔ نظيفة</button><button class="btn grow" data-a="rs" data-w="heater" data-c="'+c+'">🔥 رصد سخان</button></div>'
 +'<div class="row" style="margin-top:8px"><button class="btn grow" data-a="rs" data-w="deliver" data-c="'+c+'">🧺 الساكن سلّم السخان</button><button class="btn d grow" data-a="rs" data-w="viol" data-c="'+c+'">⚠️ مخالفة</button></div>'
 +'<div class="row" style="margin-top:8px"><button class="btn grow" data-a="rs" data-w="reset" data-c="'+c+'">↺ إعادة للطبيعي</button></div>'
 +(r.fault?'':'<h3>بلاغ عطل</h3><div class="row">'+ITEMS.map(i=>'<button class="btn grow" data-a="fault" data-c="'+c+'" data-i="'+i+'">'+i+'</button>').join('')+'</div>')
 +'<h3>بوابة الساكن (NFC)</h3><div class="mut" style="direction:ltr;text-align:left">?room='+c+' &nbsp; ?room='+c+'&amp;basket=1 &nbsp; ?room='+c+'&amp;verify=1</div>');}

/* --- مَقسوم --- */
function vMaq(){const m=S.maq,why=maqCanClose();
 return '<div class="card"><div class="row"><b class="grow">🤝 صيد الأيل — باقة '+m.cap+' مقاعد</b><span class="mut">تكلفة '+m.bundle+' • مقعد '+m.seat+' • تجزئة '+m.retail+'</span></div>'
 +'<div class="bar" style="margin:8px 0"><i style="width:'+M.stagTrust+'%;background:var(--maq)"></i></div><div class="mut">ثقة صيد الأيل '+M.stagTrust+'% — كل ساعة انتظار لمقعد غير مدفوع تُنقصها.</div>'
 +[...Array(m.cap).keys()].map(i=>{const s=m.seats[i];return '<div class="tog"><span>مقعد '+(i+1)+': '+(!s?'<span class="mut">فارغ</span>':s.paid?'✅ كاش':s.grace?'⏳ مهلة 15د ('+s.waitH+'س)':'🕓 ينتظر ('+s.waitH+'س)')+'</span><span class="row">'+(!s?(i===m.seats.length?'<button class="btn s p" data-a="mjoin">انضمام</button>':''):s.paid?'':'<button class="btn s p" data-a="mpay" data-i="'+i+'">استلمت الكاش</button>'+(s.grace?'':'<button class="btn s" data-a="mgrace" data-i="'+i+'">مهلة 15د</button>'))+'</span></div>';}).join('')
 +'<button class="btn '+(why?'':'p')+'" style="width:100%;margin-top:10px" data-a="mclose">إغلاق السلة وطلب المورد (+'+(m.seat*m.cap-m.bundle)+' ر.س)</button>'
 +(why?'<div class="mut" style="margin-top:6px">🔒 '+E(why)+'</div>':'')+'</div>'
 +'<div class="card"><b>الحساب</b><div class="mut">دخل السلة '+m.seat*m.cap+' − تكلفة المورد '+m.bundle+' = <b style="color:var(--maq)">+'+(m.seat*m.cap-m.bundle)+' ر.س</b> • الكاش قبل الشراء (دورة نقدية سالبة) • المشتري يوفّر '+(m.retail-m.seat)+' ر.س عن التجزئة</div><div class="mut">سلال مغلقة: '+m.cycles+' • ربح محقق: '+m.profit+' ر.س</div></div>';}

/* --- لقطة --- */
function vLaq(){const L=S.laq;return '<div class="card" style="text-align:center"><b>'+E(L.name)+'</b> <span class="mut">جولة '+L.round+'</span>'
 +'<div class="ring"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" stroke="#1b2740" stroke-width="8" fill="none"/><circle id="lqRing" cx="60" cy="60" r="52" stroke="#a3e635" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="326.7" stroke-dashoffset="0"/></svg><div class="mid"><span class="mut">السعر الآن</span><span class="big" id="lqPrice" style="color:var(--laq)">0</span><span class="mut" id="lqLeft"></span></div></div>'
 +'<div class="mut" id="lqInfo"></div></div>'
 +'<div id="lqLockBox">'+(L.user?lqWin():'<button class="hold" id="lqHold" '+(L.over?'disabled':'')+'><i></i><span id="lqHoldTxt">اضغط مطولاً: اثبت هذا السعر</span></button>')+'</div>'
 +'<div class="card"><b>🧠 المنافسون الأذكياء</b>'+tog2()+BIDDERS.map(b=>'<div class="tog"><span>'+b.n+' — يقتنص عند هبوط '+r0(b.th*100)+'% من المدى (≈'+r1(trigPrice(b))+' ر.س)</span><span id="bd_'+b.id+'">'+(L.sold[b.id]?'✅ اشترى':'⏳')+'</span></div>').join('')
 +'<div class="tog"><span>خطر الاقتناص قبل النزلة القادمة</span><b id="lqRisk"></b></div><div class="tog"><span>نقطة التوقف المثلى P*</span><b id="lqStop"></b></div><div class="mut">P* = أعلى سعر آمن: اقفل قبل أن يصل السعر لعتبة المنافس الذي سيأخذ آخر قطعة. (نموذج تعليمي بمنافسين حتميين.)</div></div>'
 +'<div class="card"><div class="row"><button class="btn grow" data-a="lskip">⏩ تسريع 15 ثانية</button><button class="btn grow" data-a="lnew">جولة جديدة</button></div><div class="row" style="margin-top:8px"><button class="btn s grow" data-a="lpre" data-p="car">🚗 بكج 75→45</button><button class="btn s grow" data-a="lpre" data-p="padel">🎾 بادل 45→20</button></div></div>'
 +'<div class="card"><b>📒 الصفقات</b><div id="lqSales"></div><div class="mut" id="lqProfit"></div></div>';}
const tog2=()=>'<div class="tog"><span>تفعيل المنافسين الآليين</span><button class="sw '+(S.laq.bidders?'on':'')+'" data-a="lbid" aria-label="منافسون"></button></div>';
function lqWin(){const u=S.laq.user;const msg=['⚡ *حجز مؤكد من لقطة*','• العرض: *'+S.laq.name+'*','• السعر المثبّت: *'+u.price+' ريال*','• كود الحجز: *'+u.code+'*','• الهدية: *'+u.reward+'* ('+u.rcode+')'].join('\n');
 return '<div class="card" style="border-color:var(--ok)"><b>🎉 ثبّتَّ '+u.price+' ريال</b> <span class="mut">كود '+E(u.code)+'</span><div class="wrap" style="margin-top:8px"><div><b>'+E(u.reward)+'</b><div class="mut">رمز الهدية: '+E(u.rcode)+'</div></div><canvas id="scratch"></canvas></div><div class="mut">احتمالات الهدايا: 45% • 35% • 15% • 5% (معلنة، ولا ترتبط بأي دفع).</div>'
 +'<a class="btn p" style="display:block;text-align:center;line-height:48px;margin-top:8px;text-decoration:none" target="_blank" rel="noopener" href="https://wa.me/'+WA_PHONE+'?text='+encodeURIComponent(msg)+'">📲 أرسل الحجز عبر واتساب</a></div>';}
function updateLaqDom(){if(!(V.tab==='proj'&&V.sub==='laq')||!$('#lqPrice'))return;const L=S.laq,sec=laqSec(),p=laqPrice(sec);
 $('#lqPrice').textContent=L.over?'نفدت':p;$('#lqLeft').textContent='متبقي '+laqLeft()+' من '+L.stock;
 const into=sec%L.sec,at=p<=L.floor;$('#lqRing').style.strokeDashoffset=at||L.over?0:326.7*(into/L.sec);
 $('#lqInfo').textContent=L.over?'انتهت الجولة':at?'الأرضية: الكمية هي التي تنفد الآن':'ينزل '+L.step+' ر.س بعد '+Math.ceil(L.sec-into)+' ثانية';
 $('#lqRisk').textContent=r0(snatchRisk())+'%';const o=optStop();$('#lqStop').textContent=o==null?'—':o+' ر.س';
 BIDDERS.forEach(b=>{const e=$('#bd_'+b.id);if(e)e.textContent=L.sold[b.id]?'✅ اشترى':'⏳';});
 $('#lqSales').innerHTML=L.sales.length?'<table>'+L.sales.map(s=>'<tr><td>'+E(s.who)+'</td><td>'+s.price+' ر.س</td><td>+'+(s.price-L.unit)+'</td></tr>').join('')+'</table>':'<div class="mut">لا صفقات بعد.</div>';
 const avg=L.sales.length?r1(L.sales.reduce((a,b)=>a+b.price,0)/L.sales.length):'—';$('#lqProfit').textContent='ربح الجولة '+r1(L.profit)+' ر.س • متوسط الإغلاق '+avg+' • تكلفة الوحدة '+L.unit;}
function bindLaq(){updateLaqDom();const b=$('#lqHold');if(b){const f=b.querySelector('i');let raf=0,t0=0;
 const stop=()=>{cancelAnimationFrame(raf);f.style.transform='scaleX(0)';b.classList.remove('on');t0=0;};
 const step=()=>{const k=Math.min(1,(performance.now()-t0)/600);f.style.transform='scaleX('+k+')';if(k>=1){stop();if(laqLock()){if(navigator.vibrate)try{navigator.vibrate([30,30,60]);}catch(e){}ripple();initScratch();}}else raf=requestAnimationFrame(step);};
 b.onpointerdown=e=>{e.preventDefault();t0=performance.now();b.classList.add('on');raf=requestAnimationFrame(step);};['pointerup','pointercancel','pointerleave'].forEach(ev=>b.addEventListener(ev,stop));}
 if(S.laq.user)initScratch();}
function initScratch(){const c=$('#scratch');if(!c)return;const r=c.parentElement.getBoundingClientRect();c.width=r.width||320;c.height=r.height||104;const x=c.getContext('2d');
 const g=x.createLinearGradient(0,0,c.width,c.height);g.addColorStop(0,'#ffb020');g.addColorStop(.5,'#ffd56a');g.addColorStop(1,'#d98a0b');x.fillStyle=g;x.fillRect(0,0,c.width,c.height);
 x.fillStyle='#1a1200';x.font='900 15px Cairo,sans-serif';x.textAlign='center';x.fillText('امسح لكشف هديتك',c.width/2,c.height/2+5);let d=false,n=0;
 const sc=e=>{const b=c.getBoundingClientRect();x.globalCompositeOperation='destination-out';x.beginPath();x.arc(e.clientX-b.left,e.clientY-b.top,20,0,7);x.fill();
  if(++n%8===0){const px=x.getImageData(0,0,c.width,c.height).data;let a=0,t=0;for(let i=3;i<px.length;i+=64){t++;if(px[i]===0)a++;}if(a/t>.5){c.style.opacity=0;c.style.pointerEvents='none';}}};
 c.onpointerdown=e=>{d=true;try{c.setPointerCapture(e.pointerId);}catch(_){}sc(e);};c.onpointermove=e=>{if(d)sc(e);};c.onpointerup=()=>d=false;}

/* --- التجزئة --- */
function vCar(){const c=S.car,k=carCalc();
 return '<div class="card"><b>🚗 حماية السيارة — رأس مال '+c.capital+' ر.س ('+c.packs+' بكجات)</b>'
 +'<div class="row" style="margin:8px 0"><div class="grow"><span class="mut">المباع</span><div class="big" style="color:var(--car)">'+c.sold+'/'+c.packs+'</div></div><div class="grow"><span class="mut">الإجمالي</span><div class="big">'+k.gross+'</div></div></div>'
 +'<div class="bar"><i style="width:'+clamp(k.rec,0,100)+'%;background:var(--car)"></i></div><div class="mut">استرداد رأس المال '+r0(k.rec)+'% (يتحقق عند '+Math.ceil(c.capital/c.price)+' بكجات)</div>'
 +'<div class="row" style="margin-top:10px"><button class="btn p grow" data-a="csell">+ بيع بكج ('+c.price+')</button><button class="btn grow" data-a="cfuel">+ بنزين 5</button><button class="btn grow" data-a="chour">+ ساعة</button></div></div>'
 +'<div class="card"><b>الحساب</b><table><tr><td>الإجمالي</td><td>'+k.gross+'</td></tr><tr><td>− رأس المال</td><td>'+c.capital+'</td></tr><tr><td>− بنزين</td><td>'+c.fuel+'</td></tr><tr><td><b>الصافي</b></td><td><b style="color:'+(k.net>0?'var(--ok)':'var(--bad)')+'">'+k.net+'</b></td></tr><tr><td>العائد/ساعة ('+c.hours+'س)</td><td>'+r0(k.hourly)+'</td></tr></table>'
 +(k.net>0?'<div class="mut" style="margin-top:6px">استرد فارس رأس المال والبنزين أولاً، والفائض: فارس '+c.share+'% = <b>'+r1(k.fShare)+'</b> • الشريك '+(100-c.share)+'% = <b>'+r1(k.pShare)+'</b></div>':'<div class="mut" style="margin-top:6px">لم يتحقق ربح بعد: كل الإيراد يذهب لاسترداد رأس المال والبنزين.</div>')
 +'<label class="mut">حصة فارس: <b>'+c.share+'%</b></label><input type="range" min="0" max="100" step="5" value="'+c.share+'" data-a="cshare"></div>';}

/* --- المختبر --- */
function chart(key,col,w,h,title){const H=S.hist;if(H.length<2)return '<div class="mut">'+title+': شغّل الساعة أو نفّذ أفعالاً لتتكوّن السلسلة.</div>';
 const v=H.map(p=>p[key]),mn=Math.min(...v),mx=Math.max(...v),sp=mx-mn||1;
 const pts=v.map((y,i)=>(4+i*(w-8)/(v.length-1)).toFixed(1)+','+(h-6-(y-mn)/sp*(h-12)).toFixed(1)).join(' ');
 return '<div class="mut">'+title+' ('+mn+' → '+mx+')</div><svg viewBox="0 0 '+w+' '+h+'" style="width:100%;height:auto"><polyline points="'+pts+'" fill="none" stroke="'+col+'" stroke-width="2.5"/></svg>';}
function vLab(){const g=S.gt,sl=(k,l,mn,mx,st)=>'<label class="mut">'+l+': <b id="gv_'+k+'">'+g[k]+'</b></label><input type="range" min="'+mn+'" max="'+mx+'" step="'+(st||1)+'" value="'+g[k]+'" data-a="gt" data-k="'+k+'">';
 const ok=b=>b?'<b style="color:var(--ok)">✓</b>':'<b style="color:var(--bad)">✗</b>';
 return '<div class="card"><b>📈 السلسلة الزمنية الموحدة</b>'+chart('cash','#d7ff3a',320,70,'صافي الكاش')+chart('comp','#38bdf8',320,60,'التزام الغرف %')+chart('gw','#c4b5fd',320,60,'الودّ %')+chart('tr','#ffb020',320,60,'ثقة الأيل %')+'</div>'
 +'<div class="card"><b>🤝 توازن ناش التعاوني (Generous Tit-for-Tat)</b><div class="mut">مكافآت الساكن/المشرف: R تعاون متبادل • T إغراء المخالفة • P عقاب متبادل • S خسارة المتعاون</div>'+sl('R','R',-10,20)+sl('T','T',-10,25)+sl('P','P',-15,10)+sl('Sx','S',-15,10)+sl('g','احتمال التسامح g',0,1,.05)
 +'<table id="gtTab"></table></div>'
 +'<div class="card"><b>🏗️ الوكيل والموكل (المقاول)</b><div class="mut">قارن الحسم بتكلفة الإصلاح</div>'+sl('repair','تكلفة الإصلاح (ر.س)',10,300,5)+sl('delay','أيام التأخير المتوقعة لو ماطل',0,7)+'<div id="paTab" class="mut"></div></div>';}
function bindLab(){const upd=()=>{const g=S.gt;G=computeGameTheoryState();
 $('#gtTab').innerHTML='<tr><td>T > R > P > S (معضلة السجين)</td><td>'+ok(G.pd)+' '+g.T+'>'+g.R+'>'+g.P+'>'+g.Sx+'</td></tr><tr><td>2R > T + S (التعاون يتفوق على التناوب)</td><td>'+ok(G.alt)+' '+2*g.R+' > '+(g.T+g.Sx)+'</td></tr><tr><td>حد التسامح الأقصى g*</td><td>'+r1(G.gStar*100)/100+'</td></tr><tr><td><b>التوازن مستقر (g < g*)</b></td><td>'+ok(G.stable)+' g='+g.g+'</td></tr>';
 $('#paTab').innerHTML='معامل الردع = ('+PDAY+' × '+g.delay+') ÷ '+g.repair+' = <b>'+r1(G.DR*100)/100+'</b> → '+(G.dominant?'<b style="color:var(--ok)">الإصلاح الفوري استراتيجية مهيمنة للمقاول</b>':'<b style="color:var(--bad)">المماطلة أرخص: ارفع الحسم أو قلّل التأخير المسموح</b>');
 ['R','T','P','Sx','g','repair','delay'].forEach(k=>{const e=$('#gv_'+k);if(e)e.textContent=g[k];});};
 window.__labUpd=upd;upd();}
const ok=b=>b?'<b style="color:var(--ok)">✓</b>':'<b style="color:var(--bad)">✗</b>';

/* --- التقارير --- */
function rep(id,t,txt){return '<div class="card"><b>'+t+'</b><textarea id="'+id+'" readonly>'+E(txt)+'</textarea><div class="row" style="margin-top:6px"><button class="btn grow" data-a="copy" data-i="'+id+'">نسخ</button><a class="btn p grow" style="text-align:center;line-height:48px;text-decoration:none" target="_blank" rel="noopener" href="'+waLink(txt)+'">واتساب</a></div></div>';}
function vRep(){return rep('r1','🛠️ تقرير المشغل (أوردو)',reportUrdu())+rep('r2','📑 مستخلص أستاذ باسم',reportContractor())+rep('r3','🤝 تصفية الشركاء',reportPartners());}

/* --- الملف التنفيذي --- */
function vFile(){const m=S.maq,car=carCalc(),L=S.laq;const avg=L.sales.length?r1(L.sales.reduce((a,b)=>a+b.price,0)/L.sales.length):'~58';
 return '<div class="card"><b>📘 الجدول المالي الموحد (حي من المعاملات)</b><div style="overflow-x:auto"><table><tr><th>المسار</th><th>رأس المال</th><th>وحدة</th><th>بيع</th><th>ربح</th><th>الدورة</th></tr>'
 +'<tr><td>مَقسوم</td><td>0</td><td>'+m.bundle/m.cap+'/مقعد</td><td>'+m.seat+'</td><td>+'+(m.seat-m.bundle/m.cap)+'/مقعد (+'+(m.seat*m.cap-m.bundle)+'/سلة)</td><td>سالبة (كاش قبل الشراء)</td></tr>'
 +'<tr><td>لقطة (بكج)</td><td>من المخزون</td><td>'+L.unit+'</td><td>'+L.start+'→'+L.floor+' (متوسط '+avg+')</td><td>+'+(L.floor-L.unit)+' إلى +'+(L.start-L.unit)+'</td><td>سريعة</td></tr>'
 +'<tr><td>لقطة (بادل 99)</td><td>0</td><td>20</td><td>45→20</td><td>0 إلى +25</td><td>استرداد مقعد شاغر</td></tr>'
 +'<tr><td>التجزئة</td><td>'+S.car.capital+'</td><td>'+S.car.capital/S.car.packs+'</td><td>'+S.car.price+'</td><td>+'+r1((S.car.price*S.car.packs-S.car.capital-S.car.fuel)/S.car.packs)+'/بكج</td><td>استرداد ثم 60/40</td></tr>'
 +'<tr><td>سكن جامعة 3</td><td>0</td><td>~65</td><td>حسم '+PDAY+'/يوم بعد '+SLA+'س</td><td>وقاية حتى '+CCAP+'/شهر</td><td>وقائية</td></tr></table></div></div>'
 +'<div class="card"><b>🧭 الرؤية والمراحل</b><div class="mut">نظام تشغيل سلوكي واقتصادي يدمج المرافق الذكية بالتجارة التشاركية والتسعير الديناميكي.<br>١) الإثبات الميداني والتدفق النقدي السريع.<br>٢) الأتمتة والربط السحابي (Supabase / واتساب آلي / NFC لكل الوحدات).<br>٣) منصة SaaS وسوق: اشتراك للمجمعات والجامعات، وعمولة على صفقات «مَقسوم» و«لقطة».</div></div>'
 +'<div class="card"><b>🎓 ما تعلمناه</b><div class="mut">• البديل الكريم يهزم العقوبة المباشرة (سبت المُسلّم + درع العدالة).<br>• الكاش قبل المخزون يحمي رأس المال الصغير (مَقسوم).<br>• الذاكرة تضخّم الحوادث الأخيرة: استخدم متوسط 30 يوماً وسلاسل الالتزام.<br>• بوابة التمهّل تحمي الهوامش من قرارات الحماس.<br><i>ملاحظة: نسبة 5:1 قاعدة إرشادية مأخوذة من أبحاث العلاقات الزوجية (غوتمان)، وليست قانوناً مثبتاً للسكن.</i></div></div>'
 +'<div class="card"><b>🧮 المعادلات الحاكمة (بقيمك الحالية)</b><pre style="white-space:pre-wrap;direction:ltr;text-align:left;font-size:11.5px;margin:6px 0">'+E(
 'Compliance% = 100·(1 − V/90) = '+M.compliance+'\nDeduction = min('+CCAP+', Σ ceil((h−'+SLA+')/24)·'+PDAY+') = '+M.deduction+'\nPeakEnd% = 100·(peak+1)/(peak+complaints+2) = '+M.peakEnd+'\n'
 +'g* = min(1−(T−R)/(R−S), (R−P)/(T−P)) = '+r1(G.gStar*100)/100+'\nDeterrence = P_day·d / C_repair = '+r1(G.DR*100)/100+'\n'
 +'P(t) = max(floor, start − ⌊t/step_sec⌋·step) = '+laqPrice(laqSec())+'\nR_snatch = 1 − Π(1 − q_i) = '+M.snatch+'%\nP* = trig(U-th bidder)+step = '+(M.stop==null?'—':M.stop)+'\n'
 +'Net = maq + laq + max(0, gross − capital − fuel) = '+r1(M.totalNet)+'\nFaris = net·'+S.car.share+'% = '+r1(car.fShare)+' | Partner = '+r1(car.pShare))+'</pre></div>'
 +'<div class="card"><b>🔬 الفحوص الذاتية</b><div id="tests" class="mut">…</div></div>'
 +'<div class="card"><b>💾 البيانات</b><div class="row"><button class="btn grow" data-a="export">تصدير JSON</button><button class="btn grow" data-a="import">استيراد</button><button class="btn d grow" data-a="reset">تصفير الكل</button></div><textarea id="io" placeholder="هنا يظهر التصدير أو الصق نسخة للاستيراد"></textarea></div>'
 +'<div class="card"><b>🗂️ سجل العمليات (آخر 30)</b><div class="feed">'+S.audit.slice(0,30).map(a=>'<div>'+E(new Date(a.ts).toLocaleTimeString('ar-SA'))+' • '+E(PROJ[a.src].n)+' • '+E(a.msg)+'</div>').join('')+'</div></div>';}
function bindFile(){const r=runSelfTests();$('#tests').innerHTML=r.pass+'/'+r.total+' ✅'+(r.fail.length?'<br>فشل: '+E(r.fail.join('، ')):'');}

/* --- بوابة الساكن --- */
function portal(){const c=ROOM,r=roomOf(c),f=r.fault;
 document.body.style.paddingBottom='20px';$('#kpis').style.display='none';$('#nav').style.display='none';
 const stages=f?STAGES.map((s,i)=>'<div class="tog"><span>'+(i<=f.stage?'✅ ':'⬜ ')+s+'</span></div>').join(''):'<div class="mut">لا بلاغ مفتوح على غرفتك.</div>';
 $('#view').innerHTML='<div class="card"><h2>غرفة '+E(c)+'</h2><div class="mut">نسخة تجريبية تحفظ على هذا الجهاز.</div>'+stages+'</div>'
 +'<div class="card"><b>ماذا تريد؟</b>'+(f?'':'<div class="row" style="margin-top:8px">'+ITEMS.map(i=>'<button class="btn grow" data-a="pfault" data-i="'+i+'">بلّغ: '+i+'</button>').join('')+'</div>')
 +'<button class="btn p" style="width:100%;margin-top:8px;min-height:60px" data-a="pbasket">🧺 سلّمت السخان بنفسي</button>'
 +(f&&f.stage===3?'<button class="btn p" style="width:100%;margin-top:8px;min-height:60px" data-a="pverify">✅ تأكد: العطل أُصلح</button>':'')+'</div>';}

/* ============ 10. الأحداث ============ */
const A={
 tab:d=>{V.tab=d.t;renderView();},sub:d=>{V.sub=d.s;renderView();},goproj:d=>{V.tab='proj';V.sub=d.s;renderView();},
 floor:d=>{V.floor=+d.f;renderView();},hide:()=>{V.hide=!V.hide;renderView();},
 pol:d=>{S.pol[d.k]=!S.pol[d.k];emit('sakan','السياسة «'+d.k+'» '+(S.pol[d.k]?'مفعّلة':'معطّلة'));ripple();},
 room:d=>roomSheet(d.c),
 rs:d=>{closeSheet();const c=d.c,r=roomOf(c);
  if(d.w==='clean'){r.status='clean';emit('sakan','غرفة '+c+' نظيفة');}else if(d.w==='heater')detectHeater(c);else if(d.w==='deliver')basketDeliver(c);
  else if(d.w==='viol')issueViolation(c,'يدوية');else if(d.w==='reset'){r.status='ok';emit('sakan','غرفة '+c+' أُعيدت للطبيعي');}
  ripple();},
 fault:d=>{closeSheet();addFault(d.c,d.i);ripple();},adv:d=>{advanceFault(d.c);ripple();},verify:d=>{verifyFault(d.c);ripple();},
 sweep:d=>{sweep(d.f,d.i);ripple();},
 newmonth:()=>gate('بدء شهر جديد',['أرشفت مستخلص الشهر الحالي','أعلم أن الحسم المغلق سيُصفّر'],()=>{S.closed=[];emit('sakan','بدء شهر جديد: صُفّر الحسم المغلق');ripple();}),
 mjoin:()=>{maqJoin();ripple();},mpay:d=>{maqPay(+d.i);ripple();},mgrace:d=>{maqGrace(+d.i);ripple();},
 mclose:()=>{const w=maqCanClose();if(w){toast(w);return;}gate('إغلاق السلة وطلب المورد',['الكاش 4/4 وصل فعلاً (راجعت التحويلات)','تكلفة المورد '+S.maq.bundle+' ر.س مؤكدة','الهامش +'+(S.maq.seat*S.maq.cap-S.maq.bundle)+' ر.س مقبول'],()=>{maqClose();ripple();});},
 lbid:()=>{S.laq.bidders=!S.laq.bidders;emit('laq','المنافسون الآليون '+(S.laq.bidders?'يعملون':'متوقفون'));ripple();},
 lskip:()=>{S.laq.skip+=15;laqRun();ripple({keep:true});updateLaqDom();},
 lnew:()=>gate('جولة جديدة',['أنهيت الجولة الحالية','أعلم أن صفقاتها تبقى في الأرباح المحققة'],()=>{laqNewRound();ripple();}),
 lpre:d=>gate('تغيير العرض',['راجعت سعر البداية والأرضية وتكلفة الوحدة'],()=>{laqNewRound(d.p);ripple();}),
 csell:()=>{carSell();ripple();},cfuel:()=>{carFuel(5);ripple();},chour:()=>{carHour();ripple();},
 cshare:(d,el)=>{S.car.share=+el.value;ripple();},
 gt:(d,el)=>{S.gt[d.k]=+el.value;save();if(window.__labUpd)window.__labUpd();},
 tick1:()=>tickOneHour(),tick24:()=>{for(let i=0;i<24;i++){S.hours++;for(const c in S.rooms){const f=S.rooms[c].fault;if(f)f.hoursOpen++;}S.maq.seats.forEach(s=>{if(!s.paid)s.waitH++;});}
  S.fstreak=S.fstreak.map((v,i)=>ROOMS.some(c=>floorOf(c)===i+1&&S.rooms[c]&&S.rooms[c].status==='violation')?0:v+1);emit('core','مرّت 24 ساعة (الساعة '+S.hours+')');ripple();},
 auto:()=>{if(V.auto){clearInterval(V.auto);V.auto=null;}else V.auto=setInterval(()=>tickOneHour(),2000);renderView();},
 kpi:d=>{const k=kpiDefs().find(x=>x.k===d.k);openSheet('<h2>'+E(k.l)+'</h2><div class="big">'+E(k.v)+'</div><h3>كيف تُحسب؟</h3><div class="mut" style="font-size:13px;line-height:1.8">'+E(k.f)+'</div>');},
 copy:d=>{const t=$('#'+d.i);t.select();try{navigator.clipboard.writeText(t.value).then(()=>toast('تم النسخ'),()=>document.execCommand('copy'));}catch(e){try{document.execCommand('copy');toast('تم النسخ');}catch(_){}}},
 export:()=>{$('#io').value=JSON.stringify(S);toast('انسخ النص واحفظه');},
 import:()=>{let o;try{o=JSON.parse($('#io').value);if(!o||o.v!==15||!o.rooms)throw 0;}catch(e){toast('ملف غير صالح');return;}
  gate('استيراد نسخة',['أعلم أنها ستستبدل كل بياناتي الحالية','أخذت نسخة احتياطية أولاً'],()=>{S=merge(DEF(),o);emit('core','تم استيراد نسخة');ripple();});},
 reset:()=>gate('تصفير الكل',['أعلم أن كل البيانات ستُحذف','صدّرت نسخة احتياطية','أؤكد التصفير النهائي'],()=>{S=DEF();emit('core','تصفير كامل');ripple();}),
 gateX:()=>$('#gate').classList.remove('on'),
 pfault:d=>{if(!roomOf(ROOM).fault){addFault(ROOM,d.i);ripple();portal();}},pbasket:()=>{basketDeliver(ROOM);ripple();portal();toast('شكراً لتعاونك 🙏');},pverify:()=>{verifyFault(ROOM);ripple();portal();toast('تم تأكيد الإصلاح');}
};
document.addEventListener('click',e=>{if(e.target.id==='sheet'){closeSheet();return;}const b=e.target.closest('[data-a]');if(!b||b.tagName==='INPUT')return;const f=A[b.dataset.a];if(f)f(b.dataset,b);});
document.addEventListener('input',e=>{const b=e.target.closest('input[data-a]');if(b&&b.dataset.a!=='cshare'&&A[b.dataset.a])A[b.dataset.a](b.dataset,b);});
document.addEventListener('change',e=>{const b=e.target.closest('input[data-a]');if(b&&b.dataset.a==='cshare')A.cshare(b.dataset,b);});

/* ============ 11. فحوص ذاتية ============ */
function runSelfTests(){const keep=S,old=TESTING;TESTING=true;const res=[];const T=(n,f)=>{try{res.push([n,!!f()]);}catch(e){res.push([n+' (خطأ)',false]);}};
 const fresh=()=>{S=DEF();S.laq.t0=Date.now();ripple();};
 try{
 fresh();T('حسم: 49س=100، 73س=200',()=>{S.rooms['304']={status:'ok',fault:{item:'مكيف',hoursOpen:49,stage:0}};const a=deduction();S.rooms['304'].fault.hoursOpen=73;return a===100&&deduction()===200;});
 fresh();T('سقف الحسم 3000',()=>{S.rooms['304']={status:'ok',fault:{item:'مكيف',hoursOpen:48+24*60,stage:0}};return deduction()===CCAP;});
 fresh();T('الدرع يمنع المخالفة مع عطل',()=>{addFault('304','مكيف');return issueViolation('304')===false&&S.rooms['304'].status==='ok';});
 fresh();T('سبت المُسلّم: ذروة وودّ',()=>{detectHeater('305');const a=S.gw;basketDeliver('305');return S.rooms['305'].status==='basket'&&S.peak===1&&S.gw>a;});
 fresh();T('بدون السبت: مخالفة وكسر السلسلة',()=>{S.pol.basket=false;S.fstreak[2]=5;detectHeater('305');return S.rooms['305'].status==='violation'&&S.fstreak[2]===0&&S.complaints===1;});
 fresh();T('الإغلاق يتطلب تأكيد الساكن',()=>{addFault('304','تسريب');advanceFault('304');advanceFault('304');advanceFault('304');const a=roomOf('304').fault.stage===3;advanceFault('304');return a&&roomOf('304').fault.stage===3&&verifyFault('304')&&!roomOf('304').fault;});
 fresh();T('باريتو: عطلان متشابهان بنفس الدور',()=>{addFault('301','مكيف');addFault('302','مكيف');return hotspots().length===1&&sweep(3,'مكيف')===2&&hotspots().length===0;});
 fresh();T('مَقسوم: حارس السيولة',()=>{maqJoin();maqJoin();maqJoin();return !!maqCanClose()&&maqClose()===false;});
 fresh();T('مَقسوم: ربح +44',()=>{for(let i=0;i<4;i++){maqJoin();maqPay(i);}return maqClose()&&S.maq.profit===44;});
 fresh();T('ثقة الأيل تنخفض مع الانتظار',()=>{maqJoin();const a=stagTrust();S.maq.seats[0].waitH=10;return stagTrust()<a&&(maqPay(0),stagTrust()===25);});
 fresh();T('لقطة: P(0)=75، P(15)=74، القاع 45',()=>laqPrice(0)===75&&laqPrice(15)===74&&laqPrice(1e6)===45);
 fresh();T('لقطة: المنافسون يقتنصون بالترتيب',()=>{S.laq.skip=5*15;laqRun();return S.laq.sold.saad&&!S.laq.sold.nayef&&!S.laq.sold.rakan&&S.laq.claimed===1;});
 fresh();T('لقطة: حماية آخر قطعة لراكان دورتين',()=>{S.laq.stock=3;S.laq.skip=1e5;laqRun();const a=S.laq.claimed;return a===2&&!S.laq.sold.rakan&&(S.laq.skip+=1,true);});
 fresh();T('P* يرتفع مع نقص المخزون',()=>{const a=optStop();S.laq.claimed=4;return optStop()>a;});
 fresh();T('التجزئة: 10 بكجات = صافي 280 وفارس 168',()=>{S.car.sold=10;const k=carCalc();return k.net===280&&k.fShare===168&&k.pShare===112;});
 fresh();T('استقرار ناش: g*=0.75 والتوازن مستقر',()=>{const q=computeGameTheoryState();return Math.abs(q.gStar-.75)<1e-9&&q.pd&&q.alt&&q.stable;});
 fresh();T('معامل الردع > 1 بالقيم الافتراضية',()=>computeGameTheoryState().dominant);
 fresh();T('escHtml',()=>E('<a href="x">&\'')==='&lt;a href=&quot;x&quot;&gt;&amp;&#39;');
 fresh();T('الربح الموحد يجمع المشاريع',()=>{for(let i=0;i<4;i++){maqJoin();maqPay(i);}maqClose();S.laq.profit=10;S.car.sold=10;ripple();return M.totalNet===44+10+280;});
 }finally{S=keep;TESTING=old;M=computeSimMetrics();G=computeGameTheoryState();}
 const fail=res.filter(r=>!r[1]).map(r=>r[0]);return{pass:res.length-fail.length,total:res.length,fail};}

/* ============ 12. الإقلاع ============ */
setInterval(()=>{if(ROLE==='resident')return;if(laqRun()){ripple({keep:true});}updateLaqDom();},1000);
M=computeSimMetrics();G=computeGameTheoryState();
if(ROLE==='resident'){
 (function(){const k=ROOM+'|'+(Q_BASKET?'b':'')+(Q_VERIFY?'v':'');
  if(Q_BASKET&&!S.portalDone[ROOM+'|b']){S.portalDone[ROOM+'|b']=1;basketDeliver(ROOM);ripple({keep:true});}
  if(Q_VERIFY&&!S.portalDone[ROOM+'|v']){S.portalDone[ROOM+'|v']=1;verifyFault(ROOM);ripple({keep:true});}})();
 portal();
}else{renderKpis();renderView();}
</script></body></html>"""

PAGE = (HTML_APP.replace("__ROLE__", ROLE).replace("__ROOM__", ROOM).replace("__WA__", WA_PHONE)
        .replace("__BASKET__", BASKET).replace("__VERIFY__", VERIFY))
if hasattr(st, "iframe"):
    st.iframe(PAGE, height=1100)
else:
    components.html(PAGE, height=1100, scrolling=True)
