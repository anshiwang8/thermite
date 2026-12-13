import {chromium} from 'playwright-core'
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const url=pathToFileURL(process.cwd()+'/../../outputs/Thermite-Studio/Simulator.html').href;
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const errors=[],external=[];
try{
 const p=await b.newPage({viewport:{width:1440,height:900},acceptDownloads:true});
 p.on('pageerror',e=>errors.push(String(e)));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 p.on('request',r=>{if(r.url().startsWith('http'))external.push(r.url())});
 await p.context().setOffline(true)
 await p.goto(url+'#review')
 await p.waitForFunction(()=>window.done);
 const draw=()=>p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true)))));
 const seek=async t=>{await p.evaluate(t=>{review.seek(t);review.draw()},t);await draw()};
 const info=async()=>p.evaluate(()=>[document.querySelector('#count').textContent,document.querySelector('#verdict').textContent,document.querySelector('#peak').textContent,document.querySelector('#logit').textContent])
 await seek(2.5);
 assert(!await p.isVisible('#wavebar'));
 const item=await p.evaluate(()=>{
  const device=review.demo.device,cad=device.children[0];const min=[99,99,99],max=[-1,-1,-1]
  for(const m of cad.children){
   if(m.name==='Thumbtack')continue;
   const v=m.geometry.attributes.position,p=device.position.clone();
   for(let i=0;i<v.count;i++){
    p.fromBufferAttribute(v,i).applyMatrix4(m.matrixWorld);
    p.toArray().forEach((f,k)=>{min[k]=Math.min(min[k],f);max[k]=Math.max(max[k],f)})
   }
  }
  return [cad.children.length-1,min,max,max.map((f,i)=>Number(((f-min[i])*1000).toFixed(2)))]
 })
 console.log('CAD instances and bounds (m), size (mm)',JSON.stringify(item));assert.deepEqual(item[3],[126,98,28.6]);assert(Math.abs(item[1][2])<1e-5);
 await seek(44.9);assert.match((await info())[1],/Sampling/);assert.equal((await info())[2],'—');
 await p.click('#jump');await draw();
 for(const [s,n,flag] of [['pair',2,true],['crowd',3,true],['standing',1,true],['rest',1,false],['empty',0,false],['false',0,true]]){
  await p.selectOption('#scenario',s);await draw();
  const r=await info();console.log(s,r.join(' | '));assert(r[0].includes(n+' slot'));assert.equal(r[1].startsWith('Flag'),flag)
 }
 await p.selectOption('#scenario','pair')
 await seek(12);
 const rf=()=>p.evaluate(()=>[review.state.rf.delta,review.state.rf.wall.loss,review.state.rf.index,review.state.rf.paths.length]);
 const ref=await rf();assert(Math.abs(ref[0]-2.44556226)<1e-6);
 const live=await info();assert(await p.isVisible('#wavebar'));
 await p.click('#waves');await draw();assert(!await p.isVisible('#wavebar'));await p.click('#waves');await draw();
 await p.click('#examine');await draw();assert(await p.isVisible('#interference'));
 await p.click('#spaceTab');await draw();assert(await p.isVisible('#fringes'));
 assert.match(await p.locator('#spatialValue').textContent(),/−4.37 dB/);
 await p.uncheck('#floorBounce');await p.uncheck('#backBounce');await draw();
 assert.equal((await rf())[0],0);assert.deepEqual(await info(),live);
 await p.selectOption('#partition','air');await draw();assert.equal((await rf())[1],0);
 await p.selectOption('#partition','concrete');await draw();assert((await rf())[1]>85);
 await p.selectOption('#focus','1');await draw();assert.equal((await rf())[2],1);
 await p.click('#bandTab');await p.locator('#rfFreq').press('End');await draw();
 assert.match(await p.locator('#freqLabel').textContent(),/24.250/);
 await p.click('#rfDefault');await p.click('#interference .solid');await draw();assert.deepEqual(ref,await rf());
 await seek(31);await seek(12);assert.deepEqual(ref,await rf());
 await p.selectOption('#scenario','empty');await draw();assert.equal((await rf())[0],null);
 await p.click('#examine');await draw();assert(await p.isDisabled('#spaceTab'));await p.keyboard.press('Escape');
 await p.selectOption('#scenario','crowd');await draw();await p.click('#examine');
 await p.selectOption('#focus','3');await draw();assert.equal((await rf())[2],3);
 await p.click('#interference .solid');await p.selectOption('#scenario','rest');await draw();assert.equal((await rf())[2],0);
 await p.selectOption('#scenario','pair');await draw();await seek(12);assert.deepEqual(await rf(),ref);await seek(45);
 console.log('Waves after placement, toggles, all paths, local interference map, frequency, material, fourth person, empty room, independent phone and repeatable seeking passed.');
 await p.click('#settings');await p.selectOption('#mode','single');await p.selectOption('#stress','gap');await p.selectOption('#gain','2');await p.click('#options .solid');await draw();
 assert.match((await info())[0],/expired/);assert.match((await info())[1],/Miss/);
 let [dl]=await Promise.all([p.waitForEvent('download'),p.click('#export')]);
 let rows=fs.readFileSync(await dl.path(),'utf8').trim().split('\r\n').map(q=>q.split(','));
 assert.equal(rows.length,402);assert.equal(new Set(rows.map(r=>r.length)).size,1);
 assert.equal(rows[1][8],'1');assert.equal(rows[401][7],'stale');assert.equal(rows[401][8],'');assert.equal(rows[401][31],'NO_EVIDENCE');
 assert.equal(rows[0][36],'rf_panel_model');assert.equal(rows[1][36],'gypsum');assert.equal(+rows[1][37],24125);
 assert.equal(rows[71][3],'7.0');assert.equal(rows[71][38],'1');
 assert(Math.abs(+rows[71][44]-ref[0])<1e-6);assert(Math.abs(+rows[71][43]-ref[1])<1e-6);
 console.log('CSV shape',rows.length,rows[0].length,'including header. End status',rows[401][7]);
 await seek(12.8);assert.match((await info())[0],/1 slot/);await seek(12.9);assert.match((await info())[0],/expired/);await seek(14.9);assert.match((await info())[0],/1 slot/);
 await p.click('#settings');await p.click('#defaults');await p.selectOption('#stress','still');await p.click('#options .solid');await seek(9.1);assert.match((await info())[0],/0 slots/);
 await p.click('#settings');await p.click('#defaults');await p.click('#options .solid');await draw();assert.match((await info())[0],/2 slots/);
 await p.click('#settings');await p.selectOption('#stress','zero');await p.click('#options .solid');await draw();assert.match((await info())[0],/0 slots/);assert.match(await p.locator('#slots').textContent(),/Fresh frame/);
 await p.click('#settings');await p.click('#defaults');await p.click('#options .solid');await draw();
 console.log('Passed Single/Multi, interrupted frame expiry, recovery, fresh zero and default reset.');
 await p.click('#wall');await draw();assert(await p.evaluate(()=>review.state.solid));
 await p.click('#wall');await p.click('#truth');await draw();assert(!await p.evaluate(()=>review.state.show));
 await p.click('#truth');
 for(const v of ['mount','cad','top','room','wide','auto']){await p.click('[data-view='+v+']');await draw();assert.equal(await p.evaluate(()=>review.state.view),v)}
 await p.mouse.move(300,340);await p.mouse.down();await p.mouse.move(342,370,{steps:4});await p.mouse.up();await draw();assert(await p.isVisible('#reset'));await p.click('#reset');await draw();
 await p.click('#notes');assert(await p.isVisible('#info'));await p.keyboard.press('Escape')
 await p.click('#replay');await draw();assert(await p.evaluate(()=>review.state.t<3&&review.state.playing));
 await p.click('#play');await draw();assert(!await p.evaluate(()=>review.state.playing));
 await p.selectOption('#speed','8');await p.click('#capture');await draw();
 await p.waitForFunction(()=>review.state.t===45,null,{timeout:15000});
 console.log('All 6 views, wall, markers, controls, orbit, notes, auto-stop, 8x passed.');
 for(const [width,height] of [[1920,1080],[1440,900],[1366,768],[1280,720],[1024,768],[900,760],[780,960],[768,1024],[390,844],[320,740]]){
  await p.setViewportSize({width,height});await draw();
  const metrics=await p.evaluate(()=>{
   const bounds=s=>document.querySelector(s).getBoundingClientRect();
   return [document.documentElement.scrollWidth,document.documentElement.scrollHeight,Math.round(bounds('.home').top-bounds('.metric:last-child').bottom),Math.round(bounds('.transport').bottom),Math.round(bounds('.toolbar').bottom-bounds('.toolbar').top),Math.round(bounds('.phone').width)]
  })
  console.log('viewport',width,height,'document width/height, phone free space, timeline bottom, toolbar height, phone width',metrics.join(' '));
  assert(metrics[0]<=width);assert(metrics[2]>0);
  assert(await p.evaluate(()=>['wavebar','view'].every(id=>{const n=document.getElementById(id);return n.scrollWidth<=n.clientWidth+1})));
 }
 assert.equal(await p.evaluate(()=>review.demo.renderer.getContext().getError()),0);
 await p.setViewportSize({width:1366,height:768});
 await p.goto(url+'?test');await p.waitForFunction(()=>window.done);
 await p.waitForTimeout(500);await p.click('#play');assert.equal(await p.locator('#play').getAttribute('aria-label'),'Play')
 console.log('Launch from file with autoplay and no network passed.');assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
 console.log('No page errors, external network requests or WebGL errors.');
}finally{await b.close()}




