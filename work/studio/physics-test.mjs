import assert from 'node:assert/strict';
import {panels,wall,response,sample,sweep,pathsFor,fields,columns,ORIGIN,C,CENTRE} from './propagation.mjs';
import fs from 'node:fs';
import {gunzipSync} from 'node:zlib';
const html=fs.readFileSync(fs.existsSync('./Simulator.html')?'./Simulator.html':'../../outputs/Thermite-Studio/Simulator.html','utf8');
const assets=JSON.parse(html.split('<script>const assets=')[1].split(';</script>')[0]);
const {runs}=JSON.parse(gunzipSync(Buffer.from(assets.data,'base64')));
const close=(x,y,eps=1e-9)=>assert(Math.abs(x-y)<eps,x+' vs '+y);
const times=([a,b],[c,d])=>[a*c-b*d,a*d+b*c],plus=([a,b],[c,d])=>[a+c,b+d];
const factor=([a,b],s)=>[a*s,b*s],power=([a,b])=>a*a+b*b;
const divide=(x,[a,b])=>factor(times(x,[a,-b]),1/(a*a+b*b));
// Independent characteristic-matrix calculation checks the interface recursion.
function matrix(panel,f,cos){
 let A=[1,0],B=[0,0],Cc=[0,0],D=[1,0];
 for(const [name,d] of panels[panel].layers){
  const e=name==='air'?1:name==='gypsum'?2.73:5.24;
  const conductivity=name==='air'?0:name==='gypsum'?.0085*(f/1e9)**.9395:.0462*(f/1e9)**.7822;
  const x=e-1+cos*cos,y=-17.98*conductivity*1e9/f;
  const theta=Math.atan2(y,x)/2,mag=Math.sqrt(Math.hypot(x,y)),q=[Math.cos(theta)*mag,Math.sin(theta)*mag];
  const [a,b]=factor(q,2*Math.PI*f*d/C);
  const co=[Math.cos(a)*Math.cosh(b),-Math.sin(a)*Math.sinh(b)],js=[-Math.cos(a)*Math.sinh(b),Math.sin(a)*Math.cosh(b)];
  const tb=divide(js,q),tc=times(q,js);
  [A,B,Cc,D]=[plus(times(A,co),times(B,tc)),plus(times(A,tb),times(B,co)),plus(times(Cc,co),times(D,tc)),plus(times(Cc,tb),times(D,co))];
 }
 const left=plus(A,factor(B,cos)),right=plus(D,factor(Cc,1/cos));
 const t=divide([2,0],plus(left,right)),r=divide(plus(left,factor(right,-1)),plus(left,right));
 const phi=2*Math.PI*f*.114*cos/C;
 return {trans:power(t),reflect:power(r),rel:times(t,[Math.cos(phi),Math.sin(phi)])}
}
let count=0;
for(const name in panels)for(let angle=0;angle<=80;angle+=5)for(let mhz=24000;mhz<=24250;mhz+=5){
 const c=Math.cos(angle*Math.PI/180),f=mhz*1e6;
 const r=wall(c,f,name),other=matrix(name,f,c);
 close(r.trans,other.trans);close(r.reflect,other.reflect);close(r.rel[0],other.rel[0]);close(r.rel[1],other.rel[1]);
 close(r.trans+r.reflect+r.absorb,1);assert(r.loss>=0);if(name==='air')close(r.loss,0);count++
}
console.log('Wall transmission, phase, reflection and energy checked at '+count+' panel / angle / frequency combinations with an independent matrix method.');
const r=wall(1);close(r.loss,10.684083624857303);
console.log('Drywall at normal incidence and 24.125 GHz. Transmission '+r.trans.toFixed(6)+', reflection '+r.reflect.toFixed(6)+', absorption '+r.absorb.toFixed(6)+', direct echo loss '+r.loss.toFixed(4)+' dB.');
const d=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
let cases=0;
for(const [key,run] of Object.entries(runs)){
 for(let focus=0;focus<Math.max(1,run.positions.length);focus++){
  const s={run,key,focus,panel:'gypsum',f:CENTRE,floor:true,back:true};
  for(let t=0;t<=400;t++){
   const a=sample(s,t/10);const csv=fields(s,t/10);
   assert.equal(csv.length,columns.length);
   if(!run.positions.length){assert.equal(a.delta,null);assert.equal(csv[8],'');assert.equal(csv[2],'');continue}
   const p=a.points[focus];
   close(a.ns,2*d(p,ORIGIN)*1e9/C);
   close(a.open,a.delta-a.wall.loss);
   const paths=pathsFor(p);
   close(response(paths,{floor:false,back:false}).delta,0);
   for(const j of [1,2]){
    const b=paths[j];close(b.distance,d(ORIGIN,b.via)+d(b.via,p));assert(a.waves[j].extraNs>0)
   }
   assert(Number.isFinite(a.delta));cases++
  }
 }
}
console.log('Reflection geometry, delays, no-bounce baseline and CSV alignment passed for '+cases+' occupied time points and both empty scenarios.');
const s={run:runs.pair,key:'pair',focus:0,panel:'gypsum',f:CENTRE,floor:true,back:true},a=sample(s,7);
close(sweep(a.paths,s)[50],a.delta);
close(a.delta,2.44556226,1e-7);assert(sample(s,40).delta<0);
console.log('At playback 12 s, P1 echo change '+a.delta.toFixed(2)+' dB, wall loss '+a.wall.loss.toFixed(2)+' dB, net '+a.open.toFixed(2)+' dB relative to unobstructed direct echo.');
console.log('These checks validate the simplified calculation. No measured wall or receiver calibration was used.');
