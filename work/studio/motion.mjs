import {chromium} from 'playwright-core';
import {pathToFileURL} from 'node:url';
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});
try{
const p=await b.newPage({viewport:{width:1200,height:760}});
p.on('pageerror',console.error);await p.goto(pathToFileURL(process.cwd()+'/../../outputs/Thermite-Studio/Simulator.html').href+'#review');
await p.waitForFunction(()=>window.done);
console.log(await p.evaluate(()=>{
 const {demo,state}=review,{actors,device}=demo;
 let skin;
 actors.tech.person.traverse(o=>{if(o.isMesh&&o.name.includes('anatomical'))skin=o});
 const out=[];
 for(let i=0;i<=50;i++){
   const t=i/10;
   actors.update(t,state,device);
   const v=device.position.clone();
   let wall=1000,near=1000,contact=0;let corners=[1,1,1,1],quad=[1,1,1,1];
   for(let j=0;j<skin.geometry.attributes.position.count;j++){
    skin.getVertexPosition(j,v).applyMatrix4(skin.matrixWorld);
    wall=Math.min(wall,v.z);
    v.sub(device.position);
    const idx=(v.x>0?2:0)+(v.y>0?1:0);corners[idx]=Math.min(corners[idx],Math.hypot(Math.abs(v.x)-.051,Math.abs(v.y)-.038,v.z-.0286));if(Math.abs(v.x)<.059&&Math.abs(v.y)<.046)quad[idx]=Math.min(quad[idx],v.z);
    if(Math.abs(v.x)<.059&&Math.abs(v.y)<.046){near=Math.min(near,v.z);contact+=v.z<=.0286}
   }
   if(i===24)out.push([...corners,...quad].map(a=>Math.round(a*1000)));if(i%5===0||wall<0||near<.01)out.push([t,Math.round(wall*1000),Math.min(999,Math.round(near*1000)),contact]);
 }
 return [demo.renderer.getContext().getParameter(demo.renderer.getContext().getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),out]
}));
console.log(await p.evaluate(()=>{
 const {demo,state}=review,{actors,device}=demo;
 let skin; actors.guests[0].person.traverse(o=>{if(o.isMesh&&o.visible)skin=o});
 const out=[];
 for(let i=0;i<=32;i++){
   const t=5+i*.15;state.elapsed=t-5;
   actors.update(t,state,device);actors.guests[0].body.updateMatrixWorld(true)
   const v=device.position.clone();let floor=1000;
   for(let j=0;j<skin.geometry.attributes.position.count;j++){
    skin.getVertexPosition(j,v).applyMatrix4(skin.matrixWorld);floor=Math.min(floor,v.y);
   }
   const coords=['Left','Right'].map(s=>actors.guests[0].bone('mixamorig'+s+'ToeBase').getWorldPosition(v).toArray().slice(0,2).map(x=>Math.round(x*1e3)))
   out.push([t.toFixed(2),Math.round(floor*1e3),...coords.flat()].join('  '));
 }
return out.join('\n')
}))
console.time('20 frames');
for(let i=0;i<20;i++){await p.evaluate(t=>snap(t,'auto'),6+i/30);await p.screenshot({type:'jpeg',quality:95})}
console.timeEnd('20 frames')
}finally{await b.close()}


