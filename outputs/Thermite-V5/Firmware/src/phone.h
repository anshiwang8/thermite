#pragma once
static const char PHONE[]=R"THERMITE(<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0a191e">
<title>Thermite • Sensor view</title>
<style>
:root{color-scheme:dark;--bg:#09171d;--panel:#10252b;--text:#edf7f4;--sub:#a4babe;--line:#29434a;--ok:#7be3bf;--warn:#ffd18b;--shade:#173337;--one:#7be3bf;--two:#ffbc78;--three:#9abeff}
*{box-sizing:border-box}
body{margin:0;color:var(--text);background:var(--bg);font:15px/1.38 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:690px;margin:auto;padding:max(14px,env(safe-area-inset-top)) 19px 24px}
header,.row,.group,.bar,.hint,.data,button,#preview{display:flex;align-items:center}
header,.row,.bar,.hint,.data,#preview{justify-content:space-between;gap:8px}
header{padding-bottom:14px;border-bottom:1px solid var(--line)}
.brand{font-weight:800;font-size:14px;letter-spacing:.15em;gap:10px}
.logo{width:29px;height:29px}
#power{font-size:14px;font-weight:600}
h1{font-size:clamp(24px,6.6vw,34px);font-weight:600;line-height:1.12;letter-spacing:-.035em;margin:0}
p{margin:0}
button,select{font:inherit;color:var(--text);border:1px solid var(--line);background:var(--panel);cursor:pointer;border-radius:10px;min-height:42px;padding:0 13px;justify-content:center;gap:6px;font-weight:600;font-size:14px;touch-action:manipulation}
button[aria-pressed=true]{background:var(--shade);border-color:#438476;color:var(--ok)}
button:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--warn);outline-offset:3px}
#unit{min-width:48px}
#preview{font-size:12px;font-weight:700;letter-spacing:.06em;background:#ffcf86;color:#281c06;margin-bottom:14px;padding:7px 10px;border-radius:10px}
select{border-color:#74540e;color:#382504;background:#ffe1ab;max-width:55%;font-size:14px;padding:0 8px}
.lead{padding:18px 0 12px}
.live{color:var(--ok)}.warn{color:var(--warn)}
#status{font-weight:600;font-size:13px;display:flex;gap:6px;align-items:center}
#status:before{content:'';width:7px;height:7px;border-radius:50%;background:currentColor}
#age{color:var(--sub);font-size:13px}
.hint{margin-top:8px}
.plot{position:relative;background:var(--panel);border:1px solid #214148;border-radius:18px;padding:10px 6px 7px;overflow:hidden}
.bar{padding:0 5px}
.bar button{background:transparent;border-color:transparent;min-height:38px;padding:0 8px}
.bar button[aria-pressed=true]{background:var(--shade);border-color:#438476}
.bar button svg{width:18px;height:18px}
#extent{color:var(--sub);font-size:13px;padding-left:6px}
#map{display:block;width:100%;height:auto}
#map text{font:12px -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;fill:var(--sub);text-anchor:middle}
#map .tag{font-size:13px;font-weight:750;fill:#0d1d23}
#map .axis{font-size:11px;font-weight:650;letter-spacing:.11em}
#origin{font-size:12px;text-align:center;color:var(--sub);padding:0 0 2px}
table{width:100%;border-collapse:collapse;text-align:right;white-space:nowrap}
th,td{padding:10px 3px;border-bottom:1px solid var(--line);width:26%}
th{font-size:12px;color:var(--sub);font-weight:500;padding-top:16px}
td{font-weight:600;font-size:16px}
th:first-child,td:first-child{text-align:left;width:22%}
.badge{border-radius:8px;display:inline-flex;align-items:center;justify-content:center;color:#0a191e;width:29px;height:27px;font-size:14px;font-weight:750}
#empty{color:var(--warn);padding:14px 0;border-bottom:1px solid var(--line);font-size:14px;line-height:1.5}
#empty:empty{display:none}
.small{font-size:13px;color:var(--sub);line-height:1.5}
#axes{margin:12px 0 14px}
summary{cursor:pointer;padding:13px 0;font-weight:600;font-size:14px}
details{border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:0 0 14px}
details>.small{margin:6px 0 14px}
.data{padding:5px 0;color:var(--sub);font-size:14px}
.data span:last-child{color:var(--text);text-align:right;overflow-wrap:anywhere}
footer{padding-bottom:15px}
#caution{color:var(--warn)}
@media(max-width:350px){main{padding-left:12px;padding-right:12px}td{font-size:14px}th{font-size:11px}.brand{font-size:12px}.bar button{font-size:13px}.bar{padding:0}#extent{font-size:12px}.lead{padding-top:12px}}
@media(min-width:720px){main{padding-top:32px}.plot{padding-left:30px;padding-right:30px}}
</style>
</head>
<body>
<main>

<header>
<div class="brand group"><svg class="logo" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#7be3bf"/><path d="M6 8h20l-2 4H8zm4 7h12l-6 11z" fill="#0b2125"/></svg>THERMITE</div>
<div class="group" style="gap:8px"><svg width="20" height="16" viewBox="0 0 24 16" fill="none" stroke="#a4babe" stroke-width="1.7" aria-hidden="true"><rect x="1" y="2" width="19" height="12" rx="3"/><path d="M23 6v4m-11-6-4 5h5l-3 4"/></svg><span id="power">— V</span></div>
</header>
<section class="lead">
<div class="row"><h1 id="title">Connecting</h1><button id="unit" aria-label="Show feet" type="button">m</button></div>
<div class="hint"><span id="status" class="warn" role="status">Waiting for device</span><span id="age">—</span></div>
</section>
<section class="plot" aria-label="Overhead sensor plot">
<div class="bar"><span id="extent">Sensor view</span><button id="mirror" aria-pressed="false" type="button"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M10 1v18M7 5 1 14h6zM13 5l6 9h-6z"/></svg>Mirror X</button><button id="scale" aria-pressed="false" type="button">Fit</button></div>
<svg id="map" viewBox="0 0 370 224" role="img" aria-label="Target locations relative to the radar. Coordinates are listed in the table."><g id="grid"></g><g id="dots"></g></svg>
<p id="origin">Sensor • forward is up</p>
</section>
<table aria-label="Latest sensor report">
<thead><tr><th>Slot</th><th id="tx">X · m</th><th id="ty">Y · m</th><th id="tv">Speed · m/s</th></tr></thead>
<tbody id="rows"></tbody>
</table>
<p id="empty"></p>
<p id="axes" class="small"></p>
<details id="health">
<summary>Sensor diagnostics</summary>
<div class="data"><span>Accepted frames</span><span id="seq">—</span></div>
<div class="data"><span>Bad frames / filtered / UART</span><span id="errors">—</span></div>
<div class="data"><span>Reported resolution</span><span id="cell">—</span></div>
<div class="data"><span>Last mode command</span><span id="cmd">—</span></div>
<p class="small">Hold B for 2 seconds on the controller’s live screen. Choose a mode with B, then confirm with A. The last acknowledgement is valid for that command only.</p>
<p class="small">Check left and right with a known movement before using Mirror X. Plot rings show radial distance from the sensor. Speed is negative on approach. Display units and mirroring stay on this page.</p>
</details>
<footer class="small"><span id="caution">A missing target cannot establish that a room is empty.</span> Slot numbers can change. Positions are estimates from the sensor. Drywall performance is unverified.</footer>
</main>
<script>
'use strict';
const $=id=>document.getElementById(id);
const el=(id,v)=>{$(id).textContent=v};
const palette=['#7be3bf','#ffbc78','#9abeff'];
let imperial=false,mirror=false,fit=false,model=null,receipt=0,expires=0,lastSeq=null,firstSeen=0;
const factor=()=>imperial?3.280839895:1, unit=()=>imperial?'ft':'m';
function number(v){const x=v*factor();return Math.abs(x)<.005?'0.00':x.toFixed(2).replace('-','−')}
function svg(parent,tag,attrs,txt){
  const n=document.createElementNS('http://www.w3.org/2000/svg',tag);
  Object.keys(attrs).forEach(k=>n.setAttribute(k,attrs[k]));
  if(txt!=null)n.textContent=txt;
  parent.appendChild(n);return n
}
let gridKey='';
function graph(points){
  let max=8;
  if(fit&&points.length) max=Math.min(8,Math.max(2,2*Math.ceil(Math.max(...points.map(p=>Math.hypot(p[1],p[2])))/2000)));
  const g=$('grid'),d=$('dots'),k=161/max,cx=185,cy=187,key=[max,imperial].join();
  const label=v=>Number((v*factor()).toFixed(1))+' '+unit();
  if(key!==gridKey) {
    gridKey=key;g.replaceChildren();
    el('extent',label(max)+' radius');
    for(let i=-3;i<=3;i++){
      const x=cx+i*161/4;
      svg(g,'path',{d:'M'+x+' '+cy+'V'+(cy-Math.sqrt(161*161-(x-cx)**2)),stroke:'#244147','stroke-dasharray':i?'3 5':'5 4'})
    }
    for(let i=1;i<=4;i++) {
      const r=i*161/4;
      svg(g,'path',{d:'M'+(cx-r)+' '+cy+'a'+r+' '+r+' 0 0 1 '+r*2+' 0',stroke:i===4?'#527077':'#325259',fill:'none'});
      svg(g,'text',{x:cx,y:cy-r-5,stroke:'#10252b','stroke-width':4,'paint-order':'stroke'},label(max*i/4))
    }
    svg(g,'path',{d:'M18 187H352',stroke:'#66868a','stroke-width':1.2});
    svg(g,'path',{d:'M185 177l8 15h-16z',fill:'#f1faf8',stroke:'#10252b','stroke-width':2});
    [-1,1].forEach(side=>svg(g,'text',{x:cx+side*143,y:210},(side<0?'−':'+')+label(max)));
    svg(g,'text',{x:cx,y:212,class:'axis'},'RADAR')
  }
  d.replaceChildren();
  const pixel=points.map(([slot,x,y])=>({slot,x:cx+x*k/1000,y:cy-y*k/1000,color:palette[slot-1]}));
  const tags=[];
  for(const p of pixel) {
    let best=null;
    for(let r of [0,28,44,60]) for(let j=0;j<12;j++) {
      const x=p.x+r*Math.sin(j*Math.PI/6),y=p.y-r*Math.cos(j*Math.PI/6);
      if(x<13||x>357||y<13||y>201)continue;
      const clear=tags.every(t=>Math.hypot(t.x-x,t.y-y)>27)&&
        pixel.every(t=>t===p||Math.hypot(t.x-x,t.y-y)>22)&&Math.hypot(cx-x,cy-y)>19;
      if(clear&&!best)best={x,y,r};
    }
    tags.push(best||{x:p.x,y:p.y,r:0})
  }
  pixel.forEach((p,i)=>{
    const t=tags[i];
    svg(d,'circle',{cx:p.x,cy:p.y,r:18,fill:p.color,opacity:.11});
    if(t.r){
      svg(d,'line',{x1:p.x,y1:p.y,x2:t.x,y2:t.y,stroke:p.color,'stroke-width':1.3});
      svg(d,'circle',{cx:p.x,cy:p.y,r:3.5,fill:p.color})
    }
  });
  pixel.forEach((p,i)=>{
    const t=tags[i];
    svg(d,'circle',{cx:t.x,cy:t.y,r:11.5,stroke:'#10252b','stroke-width':1.5,fill:p.color});
    svg(d,'text',{x:t.x,y:t.y+4.4,class:'tag'},String(p.slot))
  })
}

const states={
 connecting:['Connecting','Waiting for device',''],
 waiting:['Waiting for radar','Device online','No report received. Check sensor power and both data leads.'],
 stale:['Report expired','Radar paused','No fresh report. Old positions have been cleared.'],
 framing:['Frame error','Report rejected','Unexpected serial data. Check the module, connector and baud rate.'],
 uart:['Serial error','Check wiring','The controller detected a serial fault. Check ground, 5 V and the UART leads.'],
 range:['Check report','Report filtered','A slot is outside the display limits or has invalid resolution. The full report is hidden.'],
 changing:['Changing mode','Configuration in progress','Waiting for the module to acknowledge the command.'],
 resuming:['Waiting for data','Mode command ended','A fresh radar report is required before showing positions.'],
 invalid:['Check device','Response rejected','The device response could not be read. Check the firmware version.'],
 offline:['Device offline','Phone disconnected','Join the Thermite Wi-Fi network. This page will retry automatically.']
};
const resultNames={none:'No command sent',pending:'In progress',timeout:'Timed out',uart:'UART error',nack:'Rejected',ack:'Acknowledged'};
function paint(){
 const s=model||{},live=s.ok===true&&performance.now()<expires,pts=live?s.targets.map(a=>[a[0],mirror?-a[1]:a[1],a[2],a[3]]):[];
 const key=s.ok?'stale':s.status||'connecting';
 const labels=live?[pts.length===0?'No reported targets':pts.length===1?'1 target':pts.length+' targets','Live radar',pts.length?'':'Fresh report with zero active slots. A still or obscured person can be missed.']:states[key]||states.invalid;
 el('title',labels[0]);el('status',labels[1]);el('empty',labels[2]);
 $('status').className=live?'live':'warn';
 el('power',s.mv>0&&s.mv<10000?(s.mv/1000).toFixed(2)+' V':'— V');
 el('age',live?Math.max(0,Math.round(performance.now()-receipt+s.age))+' ms old':'—');
 el('seq',s.seq==null?'—':s.seq.toLocaleString());
 el('errors',s.bad==null?'—':[s.bad,s.rejected,s.errors].join(' / '));
 el('cell',live&&pts.length?s.cell.join(' / ')+' mm':'—');
 el('cmd',s.cmd==='ack'?(s.mode==='multi'?'Multi':'Single')+' acknowledged':resultNames[s.cmd]||'—');
 el('axes',(mirror?'X is mirrored. ':'X uses the sensor’s sign. ')+'Y measures forward distance. Negative speed means approaching.');
 el('unit',unit());$('unit').setAttribute('aria-label',imperial?'Show metres':'Show feet');
 el('tx','X · '+unit());el('ty','Y · '+unit());el('tv','Speed · '+unit()+'/s');
 $('mirror').setAttribute('aria-pressed',String(mirror));$('scale').setAttribute('aria-pressed',String(fit));
 const rows=$('rows');rows.replaceChildren();
 for(const [id,x,y,v] of pts){
  const row=rows.insertRow();const badge=document.createElement('span');badge.className='badge';badge.style.background=palette[id-1];badge.textContent=id;
  row.insertCell().appendChild(badge);
  [x/1000,y/1000,v/100].forEach(n=>row.insertCell().textContent=number(n))
 }
 graph(pts)
}
const uint=v=>Number.isInteger(v)&&v>=0&&v<=4294967295;
function valid(s) {
 if(!s||typeof s.ok!=='boolean'||(s.ok?s.status!=='live':!['stale','waiting','range','uart','framing','changing','resuming'].includes(s.status)))return false;
 if(![s.seq,s.age,s.bad,s.rejected,s.errors].every(uint)||!Number.isInteger(s.mv)||s.ttl!==1000||!['single','multi','unknown'].includes(s.mode)||!Object.keys(resultNames).includes(s.cmd)||s.cmd==='ack'&&s.mode==='unknown')return false;
 if(!Array.isArray(s.targets)||s.targets.length>3||!s.ok&&s.targets.length||!Array.isArray(s.cell)||s.cell.length!==s.targets.length||!s.cell.every(v=>uint(v)&&v>0&&v<=65535))return false;
 const seen=new Set();
 return s.targets.every(p=>{
   if(!Array.isArray(p)||p.length!==4||!p.every(Number.isInteger)||p[0]<1||p[0]>3||seen.has(p[0])||Math.abs(p[3])>32767)return false;
   seen.add(p[0]);let r=Math.hypot(p[1],p[2]);return p[2]>=0&&r>0&&r<=8000
 })
}
function drop(reason) {model={ok:false,status:reason};expires=0;paint()}
function receive(s,started) {
 if(!valid(s)){drop('invalid');return}
 model=s;receipt=started;
 if(s.ok) {
  if(lastSeq!==s.seq){lastSeq=s.seq;firstSeen=started-s.age}
  else firstSeen=Math.min(firstSeen,started-s.age);
  expires=firstSeen+s.ttl;
  receipt=firstSeen+s.age
 }else expires=0;
 paint()
}
function expire() {
 if(model&&model.ok){
  if(performance.now()>=expires){
   model=Object.assign({},model,{ok:false,status:'stale',targets:[],cell:[]});paint()
  }else el('age',Math.round(performance.now()-receipt+model.age)+' ms old')
 }
}
$('unit').onclick=()=>{imperial=!imperial;paint()};
$('mirror').onclick=()=>{mirror=!mirror;paint()};
$('scale').onclick=()=>{fit=!fit;paint()};
paint();
setInterval(expire,50);
let next=0,active=null,ticket=0;
async function poll() {
 if(document.hidden)return;
 const id=++ticket,started=performance.now(),ctl=new AbortController();
 active=ctl;
 const timeout=setTimeout(()=>ctl.abort(),900);
 try{
   const r=await fetch('/state',{cache:'no-store',signal:ctl.signal,credentials:'omit',redirect:'error'});
   if(!r.ok)throw Error();
   const data=await r.json();
   if(id===ticket&&!document.hidden)receive(data,started)
 }catch(e){if(id===ticket)drop(e instanceof SyntaxError?'invalid':'offline')}
 finally{
   clearTimeout(timeout);
   if(id===ticket){active=null;next=setTimeout(poll,model&&model.status==='offline'?800:200)}
 }
}
function suspend(){ticket++;clearTimeout(next);if(active)active.abort();active=null;drop('connecting')}
document.addEventListener('visibilitychange',()=>{suspend();if(!document.hidden)poll()});
window.addEventListener('pagehide',suspend);
window.addEventListener('pageshow',e=>{if(e.persisted){suspend();poll()}});
poll();
</script>
</body>
</html>)THERMITE";
