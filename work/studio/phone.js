import {canvas,$,clamp,lerp,PI} from './common.js';
const colors=['#62efc5','#ffb45d','#9eb9ff'];
function signalImage(trace){
 const g=canvas(170,46),values=atob(trace.heat);
 const palette=[[7,21,31],[13,41,58],[13,75,95],[8,135,137],[61,210,170],[248,220,114],[255,158,54],[255,246,209]];
 for(let i=0;i<170;i++)for(let j=0;j<46;j++){
  const u=values.charCodeAt(i*46+j)*6.999/255,k=Math.floor(u);
  const rgb=palette[k].map((v,n)=>Math.round(lerp(v,palette[k+1][n],u-k)));
  g.fillStyle='rgb('+rgb.join(',')+')';g.fillRect(i,45-j,1,1)
 }
 return g.canvas
}
export const fmt=t=>'00:'+String(Math.floor(t)).padStart(2,'0');
export function score(model,f){
 let margin=model.bias;
 for(let i=0;i<3;i++)margin+=(Math.log(f[i])-model.mean[i])/model.scale[i]*model.weights[i]
 return {flag:f[1]>model.peak_threshold,margin,peak:f[1]}
}
function radar(st){
 const c=$('map').getContext('2d');c.clearRect(0,0,600,368);
 const cx=300,cy=338,k=76;
 const rad=c.createRadialGradient(cx,cy,0,cx,cy,315);
 rad.addColorStop(0,'#10423e');rad.addColorStop(.7,'#103032');rad.addColorStop(1,'#0b1b20');
 c.fillStyle=rad;c.beginPath();c.arc(cx,cy,k*4,PI,PI*2);c.fill();
 c.strokeStyle='#315153';c.lineWidth=1.6;
 for(let i=-3;i<=3;i++){
  const a=PI*1.5+i*PI/6;
  c.beginPath();c.moveTo(cx,cy);c.lineTo(cx+Math.cos(a)*k*4,cy+Math.sin(a)*k*4);c.stroke()
 }
 c.textAlign='center';c.textBaseline='middle';c.font='500 23px Plex,monospace';
 for(let i=1;i<=4;i++){
  c.beginPath();c.arc(cx,cy,k*i,PI,2*PI);c.stroke();
  c.fillStyle='#102729';c.fillRect(273,cy-k*i-13,54,26);
  c.fillStyle='#98b1b2';c.fillText(i+'m',cx,cy-k*i)
 }
 c.fillStyle='#dffff1';c.beginPath();c.moveTo(cx,cy-18);c.lineTo(cx+13,cy+7);c.lineTo(cx-13,cy+7);c.fill();
 c.font='500 22px Plex,monospace';c.fillStyle='#94adae';c.fillText('−X',24,cy+17);c.fillText('+X',573,cy+17)
 if(!st.report)return;
 // Never bridge a stale frame or dropped slot with a trail.
 for(const [slot,x,y] of st.report){
  const color=colors[slot-1],px=cx+x*k/1000,py=cy-y*k/1000;
  let last=[px,py];
  for(let j=1;j<=Math.min(20,st.frame);j++){
   const earlier=st.record[st.frame-j][2]?.find(p=>p[0]===slot);if(!earlier)break;
   const q=[cx+earlier[1]*k/1000,cy-earlier[2]*k/1000];
   c.globalAlpha=(21-j)/23;c.lineWidth=6;c.lineCap='round';c.strokeStyle=color;c.beginPath();c.moveTo(...last);c.lineTo(...q);c.stroke();last=q
  }
  c.globalAlpha=1;
  for(const [r,alpha] of [[33,'19'],[21,'36'],[11,'ff']]){
   c.fillStyle=color+alpha;c.beginPath();c.arc(px,py,r,0,2*PI);c.fill()
  }
  c.font='bold 26px Plex,monospace';c.fillStyle=color;c.fillText(String(slot),px+(x>0?30:-30),py-16)
 }
}
export function phone(st){
 const {t,elapsed,report,trace,outcome,run,mode,frame,record}=st,pre=t<5,expired=!pre&&!report,final=t>=45;
 $('clock').textContent=fmt(t);
 $('live').className=pre||expired?'wait':'';
 $('live').textContent=pre?'Waiting':expired?'Expired':record[frame][1]?record[frame][1]+' ms':'Replay';
 $('monitor').textContent=mode.toUpperCase()+' · SIMULATED';
 $('source').textContent=run.traces.length===1?'UWB REPLAY':'UWB MIX';
 radar(st);
 $('slots').innerHTML=report?.length?report.map(([slot,x,y,v])=>'<div class="slot"><b style="color:'+colors[slot-1]+'">S'+slot+'</b><span>X '+(x/1000).toFixed(2)+'</span><span>Y '+(y/1000).toFixed(2)+'</span><span>'+Math.hypot(x/1000,y/1000).toFixed(2)+' m</span></div>').join(''):'<div class="slot empty">'+(pre?'Awaiting placement':expired?'Report expired · cleared':'Fresh frame · 0 slots')+'</div>';
 const h=$('heat').getContext('2d');
 h.fillStyle='#14262e';h.fillRect(0,0,510,132);
 const w=elapsed/40*510;
 for(let j=1;j<=3;j++){h.fillStyle='#243943';h.fillRect(127.5*j,0,1,132);h.fillRect(0,j*33,510,1)}
 trace.img??=signalImage(trace);
 if(w>0){
  h.save();h.beginPath();h.rect(0,0,w,132);h.clip();h.drawImage(trace.img,0,0,510,132);h.restore();
  h.fillStyle='#c6ffe9';h.fillRect(w-3,0,3,132)
 }
 const good=outcome.flag===!!run.positions.length;
 $('verdict').className=final?(good?'':'warn'):'neutral';
 const verdict=pre?'Waiting for a 40 s sample':final?(outcome.flag?'Flag':'No evidence')+' · '+(good?'Matches scene':outcome.flag?'False alert':'Miss'):'Sampling · '+Math.floor(elapsed)+' / 40 s';
 if($('verdict').textContent!==verdict)$('verdict').textContent=verdict;
 $('peak').textContent=final?outcome.peak.toFixed(1)+(outcome.flag?' > ':' ≤ ')+'182.9':'—';
 $('logit').textContent=final?(outcome.margin>0?'+':'')+outcome.margin.toFixed(2)+(outcome.margin>0?' · Flag':' · No flag'):'—'
}
