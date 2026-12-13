import * as T from 'three';
import {clone} from 'three/addons/utils/SkeletonUtils.js';
import {V,PI,lerp,step,clamp,pos,quat,group,attach,mesh,plane,canvas,texture,mapcolor} from './common.js';
function character(parent,asset,variant){
 const body=group(parent),person=clone(asset.scene);body.add(person);
 person.traverse(o=>{
  if(!o.isMesh)return;
  o.visible=!variant||o.name.startsWith(variant);
  o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;
  if(o.name.includes('ponytail')){o.material.alphaTest=.35;o.material.transparent=false}
  if(o.name.includes('casualsuit01_1')){o.material=mapcolor(0x235261);o.material.side=T.DoubleSide}
 });
 const mixer=new T.AnimationMixer(person);
 const action=(prefix)=>mixer.clipAction(asset.animations.find(a=>a.name.toLowerCase().startsWith(prefix))).play();
 const idle=action('idle'),walk=action('walk');
 return {body,person,mixer,idle,walk,bone:name=>person.getObjectByName(name),
   pose(t,motion=0,cycle=t){idle.weight=1-motion;walk.weight=motion;idle.time=t%idle.getClip().duration;walk.time=cycle%walk.getClip().duration;mixer.update(0);person.updateWorldMatrix(true,true)}}
}
function rotation(obj,q){obj.quaternion.copy(quat(obj.parent).invert().multiply(q));obj.updateWorldMatrix(true,true)}
function aim(bone,child,goal){
 const p=pos(bone),dir=pos(child).sub(p).normalize(),to=goal.clone().sub(p).normalize();
 rotation(bone,new T.Quaternion().setFromUnitVectors(dir,to).multiply(quat(bone)))
}
function basis(dir,radial){
 const y=dir.normalize(),z=radial.clone().cross(y).normalize(),x=y.clone().cross(z).normalize()
 return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))
}
function arms(actor,side,centre,grip,spread,retract){
 const s=side==='r'?1:-1, bone=n=>actor.bone(n+'_'+side);
 const arm=bone('upperarm'),fore=bone('lowerarm'),hand=bone('hand'),mid=bone('middle_01');
 const start=pos(arm),a=start.distanceTo(pos(fore)),b=pos(hand).distanceTo(pos(fore));
 const base=basis(mid.position.clone(),bone('index_01').position.clone().sub(bone('pinky_01').position));
 const world=basis(V(-s*.36,.76,-.49),V(-s,.02,.09));
 const rot=world.multiply(base.invert());
 const anchor=centre.clone().add(V(s*(.066+spread),-.008,.062+spread*.7+retract));
 const goal=anchor.sub(mid.position.clone().multiplyScalar(1.143174).applyQuaternion(rot));
 const axis=goal.clone().sub(start),d=clamp(axis.length(),Math.abs(a-b)+.001,a+b-.001);
 axis.normalize();const bend=V(s*.44,-1,.15);bend.addScaledVector(axis,-bend.dot(axis)).normalize();
 const l=(d*d+a*a-b*b)/(2*d);
 const elbow=start.clone().addScaledVector(axis,l).addScaledVector(bend,Math.sqrt(Math.max(0,a*a-l*l)));
 const backup=[arm,fore,hand].map(o=>o.quaternion.clone());
 aim(arm,fore,elbow);aim(fore,hand,goal);rotation(hand,rot);
 // Align the pads at the edges of the bezel. Both hands then retract together.
 for(const [i,n] of ['index','middle','ring','pinky','thumb'].entries()){
  const f=bone(n+'_01'),f2=bone(n+'_02'),f3=bone(n+'_03');
  const backup=[f,f2].map(o=>o.quaternion.clone());
  const offset=spread*(n=='thumb'?.95:1.1);
  const target=centre.clone().add(V(s*([.046,.061,.070,.080,.039][i]+offset),[.046,.048,.039,.023,-.038][i],[.032,.028,.026,.024,.034][i]+(i===4?.017:.014)+spread*.7+retract));
  const bendTo=target.clone().add(V(s*.008,-.011,.005));
  aim(f,f2,bendTo);aim(f2,f3,target);
  [f,f2].forEach((o,j)=>o.quaternion.slerp(backup[j],1-grip))
 }
 ;[arm,fore,hand].forEach((o,j)=>o.quaternion.slerp(backup[j],1-grip))
}
export function performers(root,operator,people,shadow){
 const tech=character(root,operator);
 const guests=['06','02','04','01'].map((n,i)=>{
  const a=character(root,people,n);a.body.scale.setScalar([.985,1.073,1.05,.98][i]);return a
 });
 const shades=[tech,...guests].map(a=>shadow(root,0,0,.76,.50,.50,.018));
 const feet=[tech,...guests].map((a,i)=>[0,1].map(j=>shadow(root,0,0,.22,.36,.74,.019)));
 function locate(a,i){
  const s=shades[i];s.visible=a.body.visible; s.position.x=a.body.position.x;s.position.z=a.body.position.z;
  feet[i].forEach((f,j)=>{
   f.visible=a.body.visible;
   if(!f.visible)return;
   const foot=pos(a.bone(i?'mixamorig'+(j?'Left':'Right')+'ToeBase':'ball_'+(j?'l':'r')));
   f.position.set(foot.x,.017,foot.z);f.rotation.z=a.body.rotation.y;f.material.opacity=.72*clamp(1-(foot.y-.06)*6,.1,1)
  })
 }
 let basePose=[];
 function update(t,state,device){
  for(const [bone,q] of basePose)bone.quaternion.copy(q);basePose=[];
  const {elapsed,run,key}=state;
  const lift=step(t,.12,1.88),press=step(t,1.35,2.36),release=step(t,2.97,3.51),lower=step(t,3.66,4.73);
  const centre=V(.035-.015*(1-lift),1.344-.217*(1-lift),.006*(1-press)+.143*(1-lift));
  device.position.copy(centre);
  tech.body.position.set(.035,0,.497);tech.body.rotation.y=PI;
  tech.pose(t);tech.person.traverse(o=>{if(o.isBone)basePose.push([o,o.quaternion.clone()])});
  tech.bone('head').rotateX(.24-.13*lift+.025*lower);
  tech.bone('spine_03').rotateX(.033+.036*(1-lift)-.024*lower);
  tech.person.updateWorldMatrix(true,true);
  if(lower<1)for(const side of ['r','l'])arms(tech,side,centre,1-lower,.059*release,.139*step(t,3.38,3.97));
  tech.body.updateMatrixWorld(true);locate(tech,0);
  guests.forEach((a,i)=>{
   const line=run.positions[i];
   a.body.visible=!!line;feet[i+1].forEach(o=>o.visible=!!line);shades[i+1].visible=!!line;
   if(!line)return;
   const frame=Math.min(679,elapsed*17),k=Math.floor(frame)*2;
   const interp=j=>lerp(line[k+j],line[Math.min(k+2,1358)+j],frame%1)/1000;
   const x=interp(0),d=interp(1);
   const moving=i==0 && (key==='pair'||key==='crowd');
   let dir=[.45,.69,-1.55,1.90][i],speed=0;
   if(moving){
    const p=(elapsed+.55)%10,half=p%5;
    const angle=Math.atan2(2.90,-.46);
    const turn=step(half,3.53,4.94);
    dir=p<5?lerp(angle,angle-PI,turn):lerp(angle-PI,angle,turn);
    const q=clamp(half/3.7,0,1);
    speed=step(t,4.96,5.25)*clamp(6*q*(1-q)*.95,0,1);
   }
   if(i===0&&key==='standing')dir=.08;
   a.body.position.set(x,moving?.003:.008,-d);a.body.rotation.set(0,dir,0);
   if(key==='rest'){
    a.body.rotation.set(-PI/2,0,PI/2,'ZXY');
    a.body.quaternion.setFromEuler(new T.Euler(-PI/2,0,PI/2,'YXZ'));
    a.body.position.set(.82,.151,-d)
   }
   a.pose(t+i*.927,speed,(dir<0?1.45-x:1.45+x)*1.62+.12);
   locate(a,i+1);
   if(key==='rest'){shades[1].visible=false;feet[1].forEach(o=>o.visible=false)}
  })
 }
 return {tech,guests,update}
}




