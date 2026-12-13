import {N8AOPass} from 'n8ao';import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {V,PI,step,lerp,clamp,pos,group,attach,mesh,plane,texture,canvas,$,unpack,gltf} from './common.js';
import {room,box,shadow} from './room.js';
import {performers} from './actors.js';
import {waveScene} from './waves.js';
function sensor(root,bin){
 const device=group(root),cad=group(device,-.059,-.046,.003);
 cad.scale.setScalar(.001);
 const {instances,parts}=assets.catalog,cache={};
 const bytes=new DataView(bin);
 for(const i of instances){
  if(!cache[i.mesh]){
   const g=new T.BufferGeometry(),{first,count}=parts[i.mesh];
   const v=new Float32Array(count*3),n=new Float32Array(count*3);
   for(let k=0;k<count;k++)for(let c=0;c<3;c++){
    v[k*3+c]=bytes.getInt16((first+k)*10+c*2,true)/200;
    n[k*3+c]=bytes.getInt8((first+k)*10+6+c)/127
   }
   g.setAttribute('position',new T.BufferAttribute(v,3));g.setAttribute('normal',new T.BufferAttribute(n,3));cache[i.mesh]=g;
  }
  const steel=['bolts','pins','lidfix','sfix','bfix'].includes(i.group);
  const mat=new T.MeshStandardMaterial({color:'#'+i.color,metalness:steel?.78:.09,roughness:steel?.31:.61});
  const m=mesh(cad,cache[i.mesh],mat,...i.position);m.name=i.mesh
 }
 const ctx=canvas(135,240),led=texture(ctx);
 const display=plane(cad,14.2,25.25,new T.MeshBasicMaterial({map:led}),91,55,21.339);
 display.receiveShadow=false;
 const occlusion=shadow(root,.035,.0008,.24,.18,.72,1.344);occlusion.rotation.x=0;
 function update(state){
  const {t,report}=state;
  occlusion.material.opacity=.59*step(t,1,2.36);
  ctx.fillStyle='#061316';ctx.fillRect(0,0,135,240);
  ctx.fillStyle='#dce4dd';ctx.font='bold 26px monospace';ctx.fillText('V5',8,29);
  ctx.fillStyle='#56dcc4';ctx.font='19px monospace';ctx.fillText(state.mode.toUpperCase(),65,27);
  ctx.strokeStyle='#32555a';ctx.lineWidth=2;
  for(let i=1;i<=4;i++){ctx.beginPath();ctx.arc(67,168,29*i,PI,PI*2);ctx.stroke()}
  ctx.fillStyle='#efae48';ctx.fillRect(63,164,8,8);
  if(report)for(const [slot,x,y] of report){ctx.fillStyle='#69f4d8';ctx.beginPath();ctx.arc(67+x*.029,168-y*.029,6,0,2*PI);ctx.fill()}
  ctx.font='bold 24px monospace';ctx.fillStyle=report?'#e9f5f5':'#ffbf73';ctx.fillText(report?report.length+' SLOTS':t<5?'WAIT':'STALE',10,213);led.needsUpdate=true
 }
 return {device,update}
}
function truth(root){
 const dots=[];
 for(let i=0;i<4;i++){
  const ring=group(root);
  const circle=mesh(ring,new T.RingGeometry(.352,.367,72),new T.MeshBasicMaterial({color:0x08726b,transparent:true,opacity:.95}),0,0,0);
  circle.rotation.x=-PI/2;circle.castShadow=false;
  const fill=plane(ring,.71,.71,new T.MeshBasicMaterial({color:0x16b6a5,transparent:true,opacity:.11}),0,-.001,0);
  fill.geometry=new T.CircleGeometry(.352,64);fill.rotation.x=-PI/2;
  const line=new T.Line(new T.BufferGeometry().setFromPoints([V(),V()]),new T.LineDashedMaterial({dashSize:.058,gapSize:.049,color:0x116a63,transparent:true,opacity:.72}));
  root.add(line);dots.push({ring,line})
 }
 return (state,show,waves)=>{
  dots.forEach(({ring,line},i)=>{
   const p=state.run.positions[i];
   ring.visible=!!p&&show&&state.key!='rest';line.visible=!!p&&show&&!waves;
   if(!p||!show)return;
   const j=Math.min(679,Math.round(state.elapsed*17))*2,x=p[j]*.001,d=p[j+1]*.001;
   ring.position.set(x,.023,-d);
   const v=line.geometry.attributes.position;v.setXYZ(0,0,.024,-.115);v.setXYZ(1,x,.024,-d);v.needsUpdate=true;
   line.computeLineDistances();line.frustumCulled=false;
  })
 }
}
export async function stage(onChange,onManual){
 const renderer=new T.WebGLRenderer({canvas:$('view'),antialias:true,alpha:true,powerPreference:'high-performance',preserveDrawingBuffer:true});
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(33,1,.004,75);
 const ao=renderer.extensions.has('EXT_color_buffer_float')?new N8AOPass(scene,camera,512,512):null;
 if(ao){ao.renderToScreen=true;Object.assign(ao.configuration,{screenSpaceRadius:true,aoRadius:36,distanceFalloff:.29,intensity:3.9,halfRes:true,transparencyAware:false});ao.beautyRenderTarget.samples=4}
 const control=new OrbitControls(camera,renderer.domElement);
 control.maxPolarAngle=PI*.49;control.minDistance=.145;control.maxDistance=20;control.zoomSpeed=.77;
 control.addEventListener('start',onManual);
 let internal=false;control.addEventListener('change',()=>{if(!internal)onChange()});
 const env=new RoomEnvironment(),pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(env,.026).texture;env.dispose();pm.dispose();scene.environmentIntensity=.27;
 const key=attach(scene,new T.DirectionalLight(0xffefd4,2.35),-4.2,6.5,-4.8);
 key.castShadow=true;
 const d=key.shadow;Object.assign(d.camera,{near:.03,far:18,left:-4.8,right:4.8,bottom:-4.8,top:4.8});d.mapSize.set(2048,2048);d.bias=-.00019;d.normalBias=.009;d.radius=3;
 attach(scene,key.target,0,.2,-1.6);
 attach(scene,new T.HemisphereLight(0xf2f7ff,0xe6cec0,.92));
 const fill=attach(scene,new T.DirectionalLight(0xfaf7f0,1.06),2.5,4.5,3.6);
 fill.castShadow=true;Object.assign(fill.shadow.camera,{near:.1,far:10,left:-.85,right:.85,bottom:-.85,top:.85});
 fill.shadow.mapSize.set(1024,1024);fill.shadow.bias=-.00017;fill.shadow.normalBias=.0015;
 attach(scene,fill.target,0,1.35,0);
 const set=room(scene);
 const [bin,a,b]=await Promise.all([unpack('cad'),gltf('operator'),gltf('people')]);
 const sensorModel=sensor(scene,bin),actors=performers(scene,a,b,shadow);
 const under=shadow(scene,0,-1.75,10.0,11.9,.40,-.19);
 const mark=truth(scene),waves=waveScene(scene);
 const center=V(.035,1.344,.01),device=sensorModel.device;
 let width=0,height=0,first=true;
 function frame(state){
  let {t,view}=state;
  const short=Math.max(1,1.46/camera.aspect);
  const wide=[V(8.68,5.64,2.32),V(.1,.675,-1.73),(state.waves&&t>=5?37.5:40.8)*short];
  const posD=device.position;
  const near=[V(.42,1.493,.474),V(.047,1.332,.052),44];
  const detail=[V(.088,1.411,.224),center,35.8];
  const medium=[V(1.27,1.623,1.06),V(-.01,1.215,.25),41];
  let chosen=wide;
  if(view==='auto'){
   // Start at the person's shoulder, follow the press and release, then reveal the room.
   const lead=step(t,.42,2.46),cam=medium[0].clone().lerp(near[0],lead),look=medium[1].clone().lerp(near[1],lead);
   const sel=step(t,3.68,4.6);
   cam.lerp(detail[0],sel);look.lerp(detail[1],sel);
   chosen=t<5?[cam,look,lerp(41,36,sel)]:wide;
  }else if(view==='mount')chosen=medium;
  else if(view==='cad')chosen=[posD.clone().add(V(.089,.065,.224)),posD.clone().add(V(0,0,.014)),39];
  else if(view==='top')chosen=[V(0,14.1,-1.615),V(0,.5,-1.62),42*short];
  else if(view==='room')chosen=[V(3.1,1.89,.03),V(-.12,1.03,-2.79),50*short];
  if(state.orbit){chosen[0].sub(chosen[1]).applyAxisAngle(V(0,1,0),state.orbit).add(chosen[1])}
  if(view!=='free'||first){
   internal=true;control.target.copy(chosen[1]);camera.position.copy(chosen[0]);camera.fov=clamp(chosen[2],22,78);control.update();internal=false;first=false
  }
  camera.updateProjectionMatrix();
 }
 function draw(state){
  const w=$('view').clientWidth,h=$('view').clientHeight;
  if(w!==width||h!==height){
   width=w;height=h;renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.75));renderer.setSize(w,h,false);camera.aspect=w/h;ao?.setSize(renderer.domElement.width,renderer.domElement.height)
  }
  actors.update(state.t,state,device);sensorModel.update(state);
  frame(state);
  set.extension.visible=state.solid||state.view==='mount'||state.view==='cad'||(state.view==='auto'&&state.t<5);
  set.section.visible=!set.extension.visible;set.mat.visible=state.key==='rest';
  const side=camera.position.x>-2.52,rear=camera.position.z>-5;
  set.side.visible=side;set.rear.visible=rear;
  const enabled=!$('wavebar').hidden;
  mark(state,state.show&&state.t>=5,enabled);waves(state,enabled);
  if(ao)ao.render(renderer,null,null,.016,false);else renderer.render(scene,camera);
  const spot=pos(device).add(V(-.035,.006,.010365)).project(camera);
  const tag=$('tag');tag.hidden=!(state.view==='wide'||state.view==='auto'&&state.t>=5)||state.solid;
  tag.style.left=(spot.x*.5+.5)*w+'px';tag.style.top=(.5-spot.y*.5)*h+'px';
  const label=$('personTag'),i=state.rf.index;
  label.hidden=!enabled||i<0||!['auto','wide','top','room'].includes(state.view);
  if(!label.hidden){
   const p=V(...state.rf.points[i]);p.y+=state.key==='rest'?.41:.78;p.project(camera);
   const x=(p.x*.5+.5)*w+(state.view==='top'?36:0),y=(.5-p.y*.5)*h;
   label.style.left=x+'px';label.style.top=y+'px';
   label.textContent='P'+(i+1);label.hidden=y<77||x<24||x>w-24||y>h-63
  }
 }
 return {draw,actors,renderer,device,camera,scene}
}



