static const char PHONE[] PROGMEM=R"THERMITE(<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#101820">
<title>Thermite · Position</title>
<style>
*{box-sizing:border-box}html{color-scheme:dark;background:#101820;color:#f2f6f7;font-family:system-ui,sans-serif;font-size:15px}body{margin:0 auto;width:min(100%,520px);padding:20px 18px calc(18px + env(safe-area-inset-bottom))}
header,.top,.meta,#status,.brand{display:flex;align-items:center;justify-content:space-between}header{margin-bottom:30px}.brand{gap:10px;font-size:14px;font-weight:800;letter-spacing:2px}.brand svg{width:29px;height:29px}
#status{font-size:12px;font-weight:600;gap:7px;color:var(--status,#ffbd61)}#status:before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor;box-shadow:0 0 8px currentColor}
h1{font-size:26px;letter-spacing:-.8px;line-height:1.1;font-weight:610;margin:0}button{background:#21313f;border:1px solid #364c59;border-radius:9px;padding:10px 13px;font:600 13px system-ui;color:#d3e0e6}button:active{background:#425664}
.meta{color:#9eb1be;margin:10px 0 13px;font-variant-numeric:tabular-nums;font-size:12px}canvas{display:block;width:100%;aspect-ratio:1.18;background:#14222e;border:1px solid #2a3c47;border-radius:15px}
table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums;text-align:right}th,td{padding:13px 3px;border-bottom:1px solid #2a3b48}th{font-weight:500;font-size:12px;color:#9eb1be}th:first-child,td:first-child{text-align:left}td:first-child{font-weight:650}
small{display:block;font-size:12px;color:#a4b7c4;line-height:1.55;margin-top:18px}#empty{font-size:14px;color:#c0ced8;margin:16px 0 14px}#demo{background:#ffbf58;color:#332109;padding:9px;text-align:center;font-size:12px;border-radius:7px;margin:0 0 18px;font-weight:700}
@media(max-width:350px){body{padding:14px 12px}td{font-size:13px}header{margin-bottom:21px}}
</style>
<body>
<div id="demo" hidden>SIMULATED DATA · OFFLINE PREVIEW</div>
<header><div class="brand"><svg viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="#ffbc53" stroke-width="3.4" stroke-linecap="round"><path d="M4 10 Q16 -1 28 10 M9 16 Q16 10 23 16 M14 22 Q16 20 18 22"/><circle cx="16" cy="27" r="1.1"/></svg>THERMITE</div><span role="status" id="status">Connecting</span></header>
<div class="top"><h1>Position</h1><button id="units">Metres ⇄ Feet</button></div>
<div class="meta"><span id="power">Battery —</span><span id="scale"></span></div>
<canvas id="plot" aria-label="Position plot centered on the sensor. Values listed below."></canvas>
<table><thead><tr><th>Slot</th><th id="x">X</th><th id="y">Y</th><th>Distance</th></tr></thead><tbody id="rows"></tbody></table>
<p id="empty">Waiting for the first report…</p>
<small>X is lateral and Y is forward from the sensor. Battery voltage is approximate. Slots may change between reports. A missing target does not mean the area is clear.</small>
<script>
'use strict';
const $=id=>document.getElementById(id), c=$('plot'), ctx=c.getContext('2d');
const colors=['#50e1c2','#ffbc53','#a7afff'];
let feet=false, points=[], state='Connecting', message='Waiting for the first report…';
const metric=n=>(n*(feet?3.28084:1)).toFixed(2);
function draw(){
 const w=c.clientWidth,h=c.clientHeight,d=Math.min(3,window.devicePixelRatio||1);
 c.width=w*d;c.height=h*d;ctx.scale(d,d);
 let maxX=0,maxY=0,minY=0;
 for(const [,x,y] of points){maxX=Math.max(maxX,Math.abs(x)/1000);maxY=Math.max(maxY,y/1000);minY=Math.min(minY,y/1000)}
 const step=feet?1.524:1, u=feet?'ft':'m';
 let nx=Math.max(feet?2:3,Math.ceil(maxX/step)),ny=Math.max(feet?3:4,Math.ceil(maxY/step)),down=Math.ceil(-minY/step);
 const px=Math.min((w-52)/(nx*2),(h-55)/(ny+down)),cx=w/2,cy=(h-12+(ny-down)*px)/2;
 const a=cx-nx*px,b=cx+nx*px,t=cy-ny*px,end=cy+down*px;
 const line=(x1,y1,x2,y2,col)=>{ctx.beginPath();ctx.strokeStyle=col;ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke()};
 ctx.font="11px system-ui";ctx.textAlign="center";ctx.fillStyle="#90a7b8";
 const grid=Math.max(1,Math.ceil(24/px));
 for(let i=-nx;i<=nx;i++){if(i%grid)continue;const xx=cx+i*px;line(xx,t,xx,end,i?'#243948':'#4c6879');if(i)ctx.fillText(i*(feet?5:1),xx,end+18)}
 for(let j=-down;j<=ny;j++){if(j%grid)continue;const yy=cy-j*px;line(a,yy,b,yy,j?'#243948':'#4c6879');if(j)ctx.fillText(j*(feet?5:1),a-14,yy+3)}
 ctx.save();ctx.beginPath();ctx.rect(a,t,b-a,end-t);ctx.clip();
 for(let i=grid;i<=ny;i+=grid){ctx.beginPath();ctx.arc(cx,cy,px*i,Math.PI,Math.PI*2);ctx.strokeStyle='#36515f';ctx.stroke()}
 ctx.restore();ctx.fillStyle='#e2edef';ctx.beginPath();ctx.moveTo(cx-6,cy+4);ctx.lineTo(cx,cy-7);ctx.lineTo(cx+6,cy+4);ctx.fill();ctx.font="600 10px system-ui";ctx.fillText("SENSOR",cx,end+19);
 for(const [slot,x,y] of points){
   const xx=cx+px*x/1000/step,yy=cy-px*y/1000/step,col=colors[slot-1];
   for(const r of [14,5]){ctx.beginPath();ctx.fillStyle=r>5?col+'2b':col;ctx.arc(xx,yy,r,0,Math.PI*2);ctx.fill()}
   ctx.font='bold 12px system-ui';ctx.fillText('T'+slot,xx,yy-12);
 }
 $('scale').textContent='Grid '+(feet?5:1)*grid+' '+u;
 $('x').textContent='X ('+u+')';$('y').textContent='Y ('+u+')';
 $('rows').replaceChildren();
 for(const [id,x,y] of points){
   const tr=document.createElement('tr');
   for(const val of ['T'+id,metric(x/1000),metric(y/1000),metric(Math.hypot(x,y)/1000)+' '+u]){
    const td=document.createElement('td');td.textContent=val;tr.appendChild(td)
   }
   tr.firstChild.style.color=colors[id-1];$('rows').appendChild(tr);
 }
 $('empty').hidden=!!points.length;$('empty').textContent=message;
 $('status').textContent=state;$('status').style.setProperty('--status',state==='Live'?'#50e1c2':'#ffbc53');
}
$('units').onclick=()=>{feet=!feet;$('units').textContent=feet?'Feet ⇄ Metres':'Metres ⇄ Feet';draw()};
window.addEventListener('resize',draw);draw();
function show(next,rows,msg,mv){$('power').textContent=Number.isFinite(mv)&&mv>0?'Battery '+(mv/1000).toFixed(2)+' V':'Battery —';state=next;points=rows;message=msg;draw()}
// NETWORK
let last=0;
async function poll(){
 const abort=new AbortController(),timer=setTimeout(()=>abort.abort(),1000);
 try {
  const response=await fetch('/state',{cache:'no-store',signal:abort.signal});
  if(!response.ok)throw Error();
  const data=await response.json();last=Date.now();
  if(data.ok)show('Live',data.targets,'No targets in this report.',data.mv);
  else show('No radar data',[],'Check sensor power and the serial cable.',data.mv);
 } catch(e){
  show('Offline',[],'Reconnect to the Thermite Wi-Fi network.');
 } finally {clearTimeout(timer);setTimeout(poll,260)}
}
setInterval(()=>{if(last && Date.now()-last>1500 && state==='Live')show('Offline',[],'Position data expired.')},250);
document.addEventListener('visibilitychange',()=>{if(document.hidden)show('Paused',[],'Waiting for fresh data…')});
poll();
</script></body></html>)THERMITE";
