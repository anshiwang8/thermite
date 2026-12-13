import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright-core';
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
try{
 const p=await b.newPage({viewport:{width:+process.env.W||1080,height:+process.env.H||680}});
 p.on('console',m=>{if(m.type()!=='info')console.log(m.type(),m.text().slice(0,250))});
 p.on('pageerror',e=>console.log(e.stack));
 await p.goto(pathToFileURL(process.cwd()+'/../../outputs/Thermite-Studio/Simulator.html').href+'#review');
 await p.waitForFunction(()=>window.done,null,{timeout:18000});
 for(const arg of process.argv.slice(2)){
  const [t,v,key]=arg.split('-');await p.evaluate(([t,v,key])=>window.snap?.(+t,v,key),[t,v,key]);await p.waitForTimeout(100);await p.screenshot({path:arg+'.png',fullPage:true})
 }
}finally{await b.close()}

