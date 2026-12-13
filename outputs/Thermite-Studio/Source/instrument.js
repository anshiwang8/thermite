import {$,clamp} from './common.js';
import {C,CENTRE,panels,sample,sweep,response,pathsFor} from './propagation.mjs';
const signed=v=>(v>.005?'+':v<-.005?'−':'')+Math.abs(v).toFixed(2)+' dB';
const pct=x=>x<.0001&&x>0?'<0.01%':(100*x).toFixed(1)+'%';
export const rfDefaults={panel:'gypsum',floor:true,back:true,f:CENTRE,focus:0};
const active=s=>s.waves&&s.t>=5&&s.view!=='mount'&&s.view!=='cad';
let key='',curve=[],mapKey='',values=null,inSpace=false;
// Calculate the true narrowband path difference at 0.5 mm intervals. Zoom the
// patch separately so the room view does not alias the 12.4 mm carrier.
export function localMap(s) {
 if(mapKey===key)return;
 mapKey=key;
 const [x,h,z]=s.rf.points[s.rf.index],g=$('fringes').getContext('2d');
 const patch=document.createElement('canvas');patch.width=161;patch.height=41;
 const ctx=patch.getContext('2d'),pixels=ctx.createImageData(161,41);
 values=new Float32Array(161*41);
 let min=Infinity,max=-Infinity;
 for(let row=0;row<41;row++)for(let col=0;col<161;col++){
  const i=161*row+col,p=[x+(col-80)*.0005,h,z+(row-20)*.0005];
  const v=response(pathsFor(p),s).delta;values[i]=v;min=Math.min(min,v);max=Math.max(max,v);
  const u=Math.min(1,Math.abs(v)/6),c=v<0?[255,156,58]:[55,255,196];
  for(let j=0;j<3;j++)pixels.data[4*i+j]=[20,39,48][j]*(1-u)+c[j]*u;
  pixels.data[4*i+3]=255;
 }
 ctx.putImageData(pixels,0,0);
 g.drawImage(patch,-3,-3,966,246);
 g.lineWidth=3;g.strokeStyle='#fff';g.beginPath();g.arc(480,120,10,0,2*Math.PI);g.stroke();g.fillStyle='#ffffff';g.fillRect(477,117,6,6);
 $('spatialValue').textContent='Across patch  '+signed(min)+'  to  '+signed(max);
}
function plot(canvas,series,s,big){
 const c=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
 c.clearRect(0,0,w,h);
 const l=big?94:6,r=w-(big?22:6),m=h/2,d=big?22:6;
 const x=f=>l+(r-l)*f;
 const y=db=>m-(m-d)*clamp(db/12,-1,1);
 c.lineWidth=big?2:2;
 for(let i=-2;i<=2;i++){
  if(!big&&i!==0)continue;
  c.beginPath();c.moveTo(l,y(i*6));c.lineTo(r,y(i*6));
  c.strokeStyle=i?'#2a4249':'#638084';c.stroke();
  if(big){c.textAlign='right';c.textBaseline='middle';c.fillStyle='#bdd0d0';c.font='500 21px Plex';c.fillText(i===0?'0 dB':i*6,l-16,y(i*6))}
 }
 if(!series.length){
  c.font=big?'500 27px Manrope':'500 28px Manrope';c.fillStyle='#b9cbcd';c.textAlign='center';c.fillText('No person echo',w/2,h*.34);return
 }
 const grad=c.createLinearGradient(0,0,0,h);
 grad.addColorStop(0,'#6cf7cb');grad.addColorStop(.49,'#6cf7cb');grad.addColorStop(.51,'#ffbf76');grad.addColorStop(1,'#ffbf76');
 const line=()=>{c.beginPath();series.forEach((v,i)=>c.lineTo(x(i/(series.length-1)),y(v)))};
 line();c.lineWidth=big?4:4.7;c.strokeStyle=grad;c.stroke();
 c.lineTo(r,m);c.lineTo(l,m);c.closePath();c.globalAlpha=.12;c.fillStyle=grad;c.fill();c.globalAlpha=1;
 const xx=x((s.f-24e9)/.25e9);c.strokeStyle='#f5ffffbb';c.lineWidth=2;c.beginPath();c.moveTo(xx,d);c.lineTo(xx,h-d);c.stroke();
 c.fillStyle='#fff';c.beginPath();c.arc(xx,y(s.rf.delta),big?8:6,0,Math.PI*2);c.fill()
}
function detail(s){
 const r=s.rf,d=$('interference'),list=$('focus');
 list.innerHTML=r.points.length?r.points.map((_,i)=>'<option value="'+i+'">Person '+(i+1)+(i===0&&['pair','crowd'].includes(s.key)?' · Walking':s.key==='rest'?' · Lying down':' · Standing')+'</option>').join(''):'<option value="0">Empty room</option>';
 list.disabled=r.index<0;list.value=String(Math.max(r.index,0));
 $('partition').value=s.panel;$('floorBounce').checked=s.floor;$('backBounce').checked=s.back;
 $('floorBounce').disabled=r.index<0;
 $('rfFreq').value=s.f/1e6;$('rfFreq').style.setProperty('--at',((s.f-24e9)/.25e9*100)+'%');
 $('freqLabel').textContent=(s.f*1e-9).toFixed(3)+' GHz  ·  '+(C/s.f*1000).toFixed(2)+' mm';
 const none=r.index<0;
 if(none)inSpace=false;
 $('spaceTab').disabled=none;
 $('spaceTab').setAttribute('aria-pressed',String(inSpace));$('bandTab').setAttribute('aria-pressed',String(!inSpace));
 $('rfDetail').hidden=inSpace;$('spatial').hidden=!inSpace;
 if(inSpace)localMap(s);else plot($('rfDetail'),curve,s,true);
 $('effect').textContent=none?'No occupant to compare. Wall values use normal incidence.':signed(r.delta)+'  ·  '+(Math.abs(r.delta)<.005?'No change from the direct path':r.delta<0?'Reflections weaken the echo':'Reflections strengthen the echo');
 $('pathTable').innerHTML=none?'':'<table><thead><tr><th>One-way path</th><th>Length</th><th>Extra delay</th><th>Phase shift</th></tr></thead><tbody>'+r.paths.map((p,i)=>{
  const a=r.waves[i];return '<tr><th>'+p.name+'</th>'+(a.enabled?'<td>'+p.distance.toFixed(3)+' m</td><td>'+a.extraNs.toFixed(2)+' ns</td><td>'+Math.round(a.phase)+'°</td>':'<td colspan="3">Off</td>')+'</tr>'
 }).join('')+'</tbody></table>';
 const vals=[r.wall.trans,r.wall.reflect,r.wall.absorb];
 d.querySelectorAll('.power i').forEach((o,i)=>o.style.width=(100*vals[i])+'%');
 $('fractions').innerHTML=['Transmitted','Reflected','Absorbed'].map((name,i)=>'<span>'+name+' '+pct(vals[i]).replace('<','&lt;')+'</span>').join('');
 $('budget').textContent=none?'No person return. The wall calculation uses a perpendicular ray.':('The direct echo loses '+r.wall.loss.toFixed(2)+' dB across two wall crossings. With the selected reflections, the total change is '+signed(r.open)+' relative to the unobstructed direct echo.')
}
export function instrument(s){
 const on=active(s);
 s.rf=sample(s);
 $('wavebar').hidden=!on;
 $('view').parentElement.classList.toggle('wave-on',on);
 if(!on&&!$('interference').open)return;
 const r=s.rf,next=[s.elapsed,s.key,s.focus,s.floor,s.back,s.panel,s.f].join('|');
 if(key!==next){
  key=next;curve=sweep(r.paths,s,150);
  plot($('rfCurve'),curve,s,false);
  $('lossTitle').textContent=panels[s.panel].name+' · 2-way loss';
  $('rfLoss').textContent=r.wall.loss.toFixed(1)+' dB';
  $('rfTitle').textContent=(r.index>=0?'P'+(r.index+1)+' · ':'')+'Interference';
  $('rfValue').title='Echo change at '+(s.f*1e-9).toFixed(3)+' GHz';
  $('rfValue').textContent=r.index===-1?'No person':signed(r.delta);
  $('rfValue').dataset.effect=r.delta<-.005?'loss':'';
  $('rfCurve').setAttribute('aria-label',r.index<0?'No person echo':'Interference compared with direct echo, '+signed(r.delta)+' at '+(s.f*1e-9).toFixed(3)+' GHz');
 }
 if($('interference').open)detail(s)
}
export function bindWaves(s,trigger,open,cam){
 $('waves').onclick=()=>{
  s.waves=!s.waves;$('waves').setAttribute('aria-pressed',String(s.waves));
  if(s.waves&&['cad','mount'].includes(s.view))cam('wide');
  trigger()
 };
 $('examine').onclick=()=>{open('interference');detail(s)};
 $('spaceTab').onclick=()=>{inSpace=true;detail(s)};
 $('bandTab').onclick=()=>{inSpace=false;detail(s)};
 $('fringes').onpointermove=e=>{
  const rect=$('fringes').getBoundingClientRect(),i=clamp(Math.round((e.clientX-rect.left)*160/rect.width),0,160),j=clamp(Math.round((e.clientY-rect.top)*40/rect.height),0,40);
  $('spatialValue').textContent='X '+((i-80)/2)+' mm · Forward '+((20-j)/2)+' mm · '+signed(values[j*161+i])
 };
 $('fringes').onpointerleave=()=>{if(values)$('spatialValue').textContent='Across patch  '+signed(Math.min(...values))+'  to  '+signed(Math.max(...values))};
 $('focus').onchange=()=>{s.focus=+$('focus').value;trigger()};
 $('partition').onchange=()=>{s.panel=$('partition').value;trigger()};
 $('rfFreq').oninput=()=>{s.f=+$('rfFreq').value*1e6;trigger()};
 $('floorBounce').onchange=()=>{s.floor=$('floorBounce').checked;trigger()};
 $('backBounce').onchange=()=>{s.back=$('backBounce').checked;trigger()};
 $('rfDefault').onclick=()=>{Object.assign(s,rfDefaults);trigger()}
}


