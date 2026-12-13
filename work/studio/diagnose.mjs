import {chromium} from 'playwright-core';
import {pathToFileURL} from 'node:url';
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});
try{
const p=await b.newPage({viewport:{width:1366,height:768}});
p.on('pageerror',console.error);p.on('console',m=>{if(m.type()==='error')console.log(m.text())});
await p.goto(pathToFileURL(process.cwd()+'/../../outputs/Thermite-Studio/Simulator.html').href+'#review');
await p.waitForFunction(()=>window.done);
await p.evaluate(()=>snap(12,'wide','pair'));
const shot=async name=>{await p.waitForTimeout(190);await p.screenshot({path:name+'.png',fullPage:true})};
await shot('waveDesktop');await p.click('#examine');await shot('inspect');await p.click('#spaceTab');await shot('spaceMap');
await p.selectOption('#focus','1');await p.selectOption('#partition','concrete');await p.click('#interference .solid');await shot('heavy');
await p.click('#examine');await p.click('#rfDefault');await p.click('#interference .solid');
for(const width of [800,390,320]){
 await p.setViewportSize({width,height:844});
 await shot('small'+width);
 await p.click('#examine');await shot('dialog'+width);await p.keyboard.press('Escape')
}
}finally{await b.close()}
