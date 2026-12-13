import * as T from 'three';
import {ORIGIN, BACK} from './propagation.mjs';
import {V,group,canvas,texture,clamp} from './common.js';

// Slowed wave envelopes. Geometry uses the same mirror points as the phasor calculation.
// The visible crest spacing represents many carrier cycles compressed into one symbol.
const vertex=`
 varying vec3 pt;
 varying vec2 tex;
 void main(){
  vec4 world=modelMatrix*vec4(position,1.);
  pt=world.xyz;tex=uv;
  gl_Position=projectionMatrix*viewMatrix*world;
 }`;
const end=`
 #include <colorspace_fragment>
 }`;
function shader(uniforms,fragment){
 return new T.ShaderMaterial({uniforms,vertexShader:vertex,fragmentShader:`
  varying vec3 pt;
  varying vec2 tex;
  uniform float time;
  uniform float strength;
  uniform vec3 hue;
  `+fragment+end,
  depthWrite:false,transparent:true,side:T.DoubleSide,forceSinglePass:true,toneMapped:false})
}
const uniforms=(c)=>({hue:{value:new T.Color(c)},time:{value:0},strength:{value:1}});
function add(root,g,m,order){
 const o=new T.Mesh(g,m);o.renderOrder=order;o.frustumCulled=false;root.add(o);return o
}
const cyan=0x04e9ff,amber=0xffa00e,violet=0xb055fd;
function fronts(parent,inward){
 const u={...uniforms(inward?amber:cyan),origin:{value:V()},axis:{value:V()},travel:{value:1},echo:{value:inward?1:0}};
 const mat=shader(u,`
 uniform vec3 origin;
 uniform vec3 axis;
 uniform float travel;
 uniform float echo;
 void main(){
  vec3 v=pt-origin;
  float r=length(v);
  if(pt.z>0.012 || pt.z< -5.025 || pt.x< -2.5 || pt.x>2.61 || pt.y<0.025)discard;
  float along=dot(v,axis);
  float f=along/max(r,0.001);
  float width=echo>.5 ? smoothstep(.926,.996,f) : smoothstep(.47,.83,f);
  float a=width*smoothstep(.015,.14,r)*(1.-smoothstep(travel*.83,travel,r));
  if(a<.003)discard;
  float start=echo>.5?travel:0.;
  float x=(time-start-r)/.73;
  float edge=min(.13,max(.015,fwidth(x)*.64));
  float phase=fract(x+.22)-.22;
  float peak=1.-smoothstep(.008,.022+edge,abs(phase));
  float glow=exp(-abs(phase)*10.);
  float tail=exp(-max(phase,0.)*5.)*smoothstep(-.012,.014,phase);
  float soft=(.74*peak+.26*glow+.24*tail+.055);
  vec3 col=mix(hue*.34,hue,clamp(peak+glow*.5,0.,1.));
  gl_FragColor=vec4(col,min(1.,a*strength*soft));
 `);
 const sheet=add(parent,new T.PlaneGeometry(12,6),mat,inward?44:40);
 return (point,elapsed,gain)=>{
  sheet.visible=!!point;if(!point)return;
  const a=V(...ORIGIN),b=V(...point),p=inward?b:a,target=inward?a:b;
  const dir=target.clone().sub(p).normalize();
  const right=V().crossVectors(dir,V(0,1,0)).normalize();
  const m=new T.Matrix4().makeBasis(right,dir,V().crossVectors(right,dir));
  sheet.quaternion.setFromRotationMatrix(m);
  sheet.position.copy(p).addScaledVector(dir,3);
  u.origin.value.copy(p);u.axis.value.copy(dir);u.travel.value=inward?a.distanceTo(b):5.55;
  u.time.value=elapsed*1.84;u.strength.value=gain
 }
}
// A narrow core and bright, fading pulse move along each modelled return.
function beam(parent,c,multi){
 const u={...uniforms(c),distLen:{value:1},start:{value:0},bounce:{value:multi?1:0}};
 const mat=shader(u,`
 uniform float distLen;
 uniform float start;
 uniform float bounce;
 void main(){
  float s=tex.y*distLen;
  float w=fract((time-start-s)/.73+.05)-.05;
  float pulse=exp(-abs(w)*18.);
  float dash=mix(1.,1.-smoothstep(.54,.64,fract((start+s)*8.)),bounce);
  float alpha=max(.8*dash,pulse);
  vec3 color=mix(hue,vec3(1.),.88*pulse);
  gl_FragColor=vec4(color,alpha*strength);
 `);
 
 const tube=add(parent,new T.CylinderGeometry(.012,.012,1,8,1,true),mat,47);
 const core=add(parent,new T.SphereGeometry(1,12,10),new T.MeshBasicMaterial({color:c,transparent:true,depthWrite:false}),49);
 return (p,q,elapsed,prefix,gain,thickness=1)=>{
  tube.visible=core.visible=!!p&&gain>.001;if(!tube.visible)return;
  const v=q.clone().sub(p),d=v.length();
  tube.position.copy(p).lerp(q,.5);tube.scale.set(thickness,d,thickness);
  tube.quaternion.setFromUnitVectors(V(0,1,0),v.normalize());
  u.time.value=elapsed*1.84;u.start.value=prefix;u.strength.value=gain;u.distLen.value=d;
  const span=1.46,travel=((elapsed*1.84-prefix)%span+span)%span;
  core.visible=travel<d;core.position.copy(p).addScaledVector(v,travel);core.scale.setScalar(.03*thickness);
  core.material.opacity=gain
 }
}
function sparkleMap(){
 const g=canvas(96,96),grad=g.createRadialGradient(48,48,0,48,48,48);
 for(const [s,a] of [[0,1],[.15,.97],[.22,.61],[.5,.21],[1,0]])grad.addColorStop(s,'rgba(255,255,255,'+a+')');
 g.fillStyle=grad;g.fillRect(0,0,96,96);return texture(g)
}
export function waveScene(scene){
 const root=group(scene),source=V(...ORIGIN),gradient=sparkleMap();
 function glint(color){
  const o=new T.Sprite(new T.SpriteMaterial({map:gradient,color,opacity:.85,transparent:true,depthWrite:false}));
  root.add(o);o.renderOrder=50;
  return (loc,gain=1,scale=.28)=>{o.visible=!!loc;if(!loc)return;o.position.copy(loc);o.scale.setScalar(scale);o.material.opacity=gain}
 }
 const emit=fronts(root,false),pin=glint(cyan);
 const direct=Array.from({length:4},()=>({beam:beam(root,amber,false),front:fronts(root,true),pin:glint(amber)}));
 const echoes=Array.from({length:2},()=>({first:beam(root,violet,true),second:beam(root,violet,true),pin:glint(violet)}));
 const ghost=beam(root,amber,false),ghostPin=glint(amber);
 const outbound=beam(root,cyan,false);
 return (s,on)=>{
  root.visible=on;if(!on)return;
  const r=s.rf,t=s.elapsed,bare=!r.points.length;
  // Compressed display brightness. Deliberately preserve some visibility of weak paths.
  const gain=clamp(Math.pow(r.wall.trans,.26)*1.24,.06,1);
  emit([0,.89,-5.03],t,.93*gain);
  pin(V(0,1.35,-.119),1,.34);
  let focus=bare?V(0,ORIGIN[1],BACK):V(...r.points[r.index]);
  outbound(source,focus,t,0,.8*gain,.83);
  direct.forEach((obj,i)=>{
   const here=r.points[i],p=here?V(...here):null;
   const selected=i===r.index;
   obj.front(here,t,gain*(selected?.98:.46));
   obj.pin(p,gain,selected?.28:.15);
   obj.beam(p,source,t,p?.distanceTo(source)??0,gain*(selected?1:.66),selected?1.38:.71)
  });
  echoes.forEach((o,j)=>{
   const i=j+1;
   const via=r.waves[i]?.enabled?V(...r.paths[i].via):null;
   const b=r.paths[0]?.distance||0;
   const alpha=via?clamp(.6+r.waves[i].relative*2,.66,1)*gain:0;
   o.first(via?focus:null,via,t,b,alpha,1.1);
   o.second(via,source,t,b+(via?focus.distanceTo(via):0),alpha,1.1);o.pin(via,alpha,.37)
  });
  // Empty controls have no person echo, only a diagram of a static far-wall return.
  ghost(bare&&s.back?focus:null,source,t,source.distanceTo(focus),gain*.8,.84);
  ghostPin(bare&&s.back?focus:null,gain,.2)
 }
}

