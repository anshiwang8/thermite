// Standalone, deterministic RF comparison. Metres, Hz, fields with exp(+j omega t).
// No dependency on the UWB features or on the generated V5 serial reports.
export const C=299792458, CENTRE=24.125e9, ORIGIN=[0,1.35,.010365], BACK=-5.03;
export const panels={
 gypsum:{name:'Drywall',layers:[['gypsum',.013],['air',.088],['gypsum',.013]]},
 double:{name:'Double layers',layers:[['gypsum',.026],['air',.062],['gypsum',.026]]},
 concrete:{name:'Concrete',layers:[['concrete',.114]]},
 air:{name:'Air reference',layers:[['air',.114]]}
};
const pi2=2*Math.PI,unit=[1,0];
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]], sub=(a,b)=>[a[0]-b[0],a[1]-b[1]];
const mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]];
const mag2=a=>a[0]*a[0]+a[1]*a[1],scale=(a,k)=>[a[0]*k,a[1]*k];
const div=(a,b)=>scale(mul(a,[b[0],-b[1]]),1/mag2(b));
const polar=(phase,amp=1)=>[Math.cos(phase)*amp,Math.sin(phase)*amp];
const db=p=>10*Math.log10(Math.max(1e-30,p));
const arg=a=>Math.atan2(a[1],a[0])*360/pi2;
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
// ITU-R P.2040-4, Table 3, examples for the 24 GHz band.
const properties={air:[1,0,0],gypsum:[2.73,.0085,.9395],wood:[1.99,.0047,1.0718],concrete:[5.24,.0462,.7822]};
function q(material,cos,f){
 const [er,c,d]=properties[material],ghz=f*1e-9;
 const loss=17.98*c*ghz**d/ghz,real=er-1+cos*cos;
 const re=Math.sqrt(.5*(real+Math.hypot(real,loss)));
 return [re,-loss/(2*re)];
}
// TE tangential field. Recursively combine the load at each loss-bearing interface.
// The outgoing side and incident side are air. Divide out the phase of the air replaced.
export function wall(cos,f=CENTRE,panel='gypsum'){
 const layers=panels[panel].layers,k=pi2*f/C;
 let prev=[cos,0],T=unit,R=[0,0],depth=0;
 for(let j=layers.length-1;j>=-1;j--){
  const y=j<0?[cos,0]:q(layers[j][0],cos,f);
  const refl=div(sub(y,prev),add(y,prev)),den=add(unit,mul(refl,R));
  T=div(mul(add(unit,refl),T),den);
  R=div(add(refl,R),den);
  if(j>=0){
   const d=layers[j][1],P=polar(-k*d*y[0],Math.exp(k*d*y[1]));
   depth+=d;T=mul(T,P);R=mul(R,mul(P,P))
  }
  prev=y
 }
 const trans=mag2(T),reflect=mag2(R);
 return {trans,reflect,absorb:Math.max(0,1-trans-reflect),rel:mul(T,polar(k*depth*cos)),loss:Math.max(0,-2*db(trans))}
}
export function pointAt(key,idx,elapsed,run){
 const p=run.positions[idx];
 if(!p)return null;
 if(idx===0&&(key==='pair'||key==='crowd')){
  // Use the smooth source trajectory before the reporting path rounds to mm.
  const phase=(Math.min(679/17,elapsed)+.55)%10, u=clamp((phase%5)/3.7,0,1),s=u*u*(3-2*u),a=phase<5?s:1-s;
  return [-1.45+2.9*a,1.16,-1.64-.46*a]
 }
 return [p[0]*.001,key==='rest'?.245:[1.16,1.24,1.22,1.13][idx],-p[1]*.001]
}
export function pathsFor(point){
 if(!point)return [];
 const [x,h,z]=point,[,H,Z]=ORIGIN;
 const direct=Math.hypot(x,h-H,z-Z),floor=Math.hypot(x,h+H,z-Z),back=Math.hypot(x,h-H,2*BACK-z-Z);
 const u=H/(H+h),v=(BACK-Z)/(2*BACK-z-Z);
 return [
  {name:'Direct',distance:direct,cos:(Z-z)/direct},
  {name:'Floor',distance:floor,cos:(Z-z)/floor,surface:'wood',hit:(H+h)/floor,via:[x*u,0,Z+u*(z-Z)]},
  {name:'Back wall',distance:back,cos:(Z+z-2*BACK)/back,surface:'gypsum',hit:(Z+z-2*BACK)/back,via:[x*v,H+(h-H)*v,BACK]}
 ]
}
export function response(paths,{panel='gypsum',floor=true,back=true,f=CENTRE}={}){
 if(!paths.length)return {wall:wall(1,f,panel),difference:null,delta:null,ns:null,open:null,waves:[]};
 let sum=[0,0],direct,partition;
 const waves=paths.map((p,i)=>{
  const barrier=wall(p.cos,f,panel),k=pi2*f/C;
  const air=[p.hit,0],m=p.surface?q(p.surface,p.hit,f):null;
  const reflection=m?div(sub(air,m),add(air,m)):unit;
  const field=mul(mul(barrier.rel,reflection),polar(-k*(p.distance-paths[0].distance),paths[0].distance/p.distance));
  if(!i){direct=field;partition=barrier}
  const rel=div(field,direct),enabled=i===0||(i===1?floor:back);
  if(enabled)sum=add(sum,rel);
  return {enabled,relative:Math.sqrt(mag2(rel)),phase:arg(rel),extraNs:(p.distance-paths[0].distance)*1e9/C}
 });
 // Reciprocity, single ideal isotropic point scatterer, same paths on transmit/receive.
 // Normalized round-trip field = (1 + b_floor + b_back)^2.
 const delta=2*db(mag2(sum));
 return {wall:partition,delta:Math.abs(delta)<1e-10?0:delta,open:delta-partition.loss,ns:paths[0].distance*2e9/C,waves}
}
export function sample(state,t=state.elapsed){
 const points=state.run.positions.map((_,i)=>pointAt(state.key,i,t,state.run));
 const index=points.length?Math.min(state.focus,points.length-1):-1;
 const paths=pathsFor(points[index]);
 return {index,points,paths,...response(paths,state)}
}
export function sweep(paths,opts,n=100){
 if(!paths.length)return [];
 return Array.from({length:n+1},(_,i)=>response(paths,{...opts,f:24e9+.25e9*i/n}).delta)
}
export const columns=['rf_panel_model','rf_mhz','rf_focus_person','rf_floor_on','rf_back_wall_on','rf_incidence_deg','rf_direct_geometric_roundtrip_ns','rf_wall_direct_two_way_loss_db','rf_multipath_change_db','rf_net_vs_open_direct_db','rf_partition_reflected_fraction','rf_floor_extra_ns','rf_back_wall_extra_ns'];
export function fields(s,t){
 const r=sample(s,t),n=x=>x==null?'':+x.toFixed(7);
 return [s.panel,s.f/1e6,r.index<0?'':r.index+1,+s.floor,+s.back,n(Math.acos(r.paths[0]?.cos??1)*360/pi2),n(r.ns),n(r.wall.loss),n(r.delta),n(r.open),n(r.wall.reflect),...([1,2].map(i=>n(r.waves[i]?.enabled?r.waves[i].extraNs:null)))]
}
