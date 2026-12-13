import {chromium} from 'playwright-core';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {pathToFileURL} from 'node:url';
const preview=process.argv.includes('preview');
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
try{
const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:1.2});
p.on('pageerror',console.error);await p.goto(pathToFileURL(process.cwd()+'/../../outputs/Thermite-Studio/Simulator.html').href+'#review');
await p.waitForFunction(()=>window.done);
await p.addStyleTag({content:`
body{height:900px;overflow:hidden}
.toolbar,.camera,.transport,nav,#finding{display:none}
header{height:70px;padding:0 40px} .title{font-size:18px}
aside{margin:0 5% 0 0}
.phone{height:710px}
.stage{min-height:754px;height:754px;grid-template-columns:1fr 431px}
#chapter{font:500 16px Plex;color:#05645e;letter-spacing:1.6px}
footer{height:76px;box-sizing:border-box;background:#fff;display:flex;align-items:center;padding:0 40px;font-size:19px;gap:24px;font-weight:560}
footer b{color:#075950;border-right:1px solid #b5c5c3;padding-right:24px}footer small{margin-left:auto;color:#546d6b;font:500 16px Plex}
#progress{position:fixed;left:0;bottom:0;height:4px;background:#0b8b7e}
#tag span{font-size:14px}
.wavebar{max-width:1058px;bottom:12px}
.keygroup b,.reading b{font-size:16px}.wavekey,.reading span{font-size:14px}.smallgraph{max-width:265px}
#examine{display:none}
.wave-on #view{height:calc(100% - 88px)}
#patch{position:absolute;left:35px;top:24%;width:273px;background:#10292df5;color:white;padding:20px 16px;border-radius:15px;font-size:14px}
#patch b{font-size:18px;display:block;margin-bottom:9px}
#patch canvas{display:block;margin:13px 0 9px;width:100%}
#patch div{display:flex;justify-content:space-between;font:500 12px Plex}
#patch p{color:#d6ede8;font-size:14px;line-height:1.5;margin-top:15px}
`});
await p.evaluate(()=>{
 document.querySelector('header').insertAdjacentHTML('beforeend','<span id="chapter"></span>');
 document.querySelector('main').insertAdjacentHTML('beforeend','<footer><b></b><span></span><small></small></footer><div id="progress"></div>');
 document.querySelector('.world').insertAdjacentHTML('beforeend','<div id="patch" hidden><b>Local interference</b>80 × 20 mm around P1<canvas width="960" height="240"></canvas><div><span style="color:#ffc48d">−6 dB</span><span>0</span><span style="color:#95ffd3">+6 dB</span></div><p>Amber marks weaker returns. Green marks stronger returns. The circle shows the point reflector.</p></div>');
 window.take=t=>{
  let v='auto',a=0;
  let h='01   /   WALL PLACEMENT',l='Thermite V5',d='The installer raises the docked assembly with the radar facing the wall.';
  if(t>=1.9)d='The housing is 126 × 98 mm. This motion illustrates placement only.';
  if(t>=3.7)d='The radar sits left of centre. The controller screen remains accessible.';
  if(t>=5){
   h='02   /   RADAR WAVES';l='24 GHz FMCW';d='Cyan waves travel out. Amber echoes return. Speed and spacing are exaggerated for visibility.';
   a=.035*(t-8.5);
  }
  if(t>=8.5){l='Reflected paths';d='Violet paths bounce off the floor and the rear wall. These echoes travel farther and arrive later.'}
  if(t>=12){
   v='room';a=.017*(t-15);l='Interference';d='At 24.125 GHz the wavelength is 12.4 mm. Motion changes how the echoes combine.';
  }
  if(t>=18){
   v='cad';a=.085*(t-20.5);l='V5 display';d='The decoder reads simulated tracks. Real V5 hardware does not report this interference curve.';
  }
  if(t>=23){
   v='top';a=0;h='03   /   INTERFERENCE';l='Local variation';d='The graph shows how the echo changes with frequency. The white dot marks 24.125 GHz.';
  }
  if(t>=29){
   v='wide';a=.18-.021*(t-29);l='Wall loss';d='The signal crosses the drywall twice. The estimate changes with the angle of the path.';
  }
  if(t>=32.5){l='Reflected power';d='Positive dB means the bounces strengthen the echo. Negative dB means the bounces weaken it.'}
  if(t>=36){
   h='04   /   FROZEN MODEL';l='Separate inputs';d='The lower phone plot mixes X4M200 recordings. The wave calculation does not drive the frozen model.';
  }
  if(t>=41){
   a=-.072+.018*(t-41);l='40-second sample';d='The frozen model gives one decision for the entire scene.';
  }
  if(t>=45){
   a=0;h='05   /   SIMULATION RESULT';l='Presence flagged';d='Both rules flagged this synthetic mix. Actual performance through drywall remains untested.';
  }
  if(t===25){l='Paused at 25 s';d='The inset shows an 80 × 20 mm area around P1. Samples are half a millimetre apart.'}
  document.querySelector('#chapter').textContent=h;
  document.querySelector('footer b').textContent=l;
  document.querySelector('footer span').textContent=d;
  document.querySelector('footer small').textContent='00:'+String(Math.floor(t)).padStart(2,'0')+' / 00:45';
  document.querySelector('#progress').style.width=t*100/45+'%';
  film(t,v,a)
  const patch=document.querySelector('#patch');patch.hidden=t!==25;
  if(!patch.hidden){
   review.localMap(review.state);
   patch.querySelector('canvas').getContext('2d').drawImage(document.getElementById('fringes'),0,0)
  }
 }
});
const fps=30;
const enc=preview?null:spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate',String(fps),'-f','image2pipe','-vcodec','mjpeg','-i','-','-vf','tpad=stop_mode=clone:stop_duration=4,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','6','-movflags','+faststart','../../outputs/Thermite-Studio/Walkthrough.mp4'],{windowsHide:true,stdio:['pipe','inherit','inherit']});
const frames=preview?[1.2,3.5,5,13,21.5,25,30,45]:Array.from({length:fps*45+1},(_,i)=>i/fps);
for(const t of frames){
 await p.evaluate(t=>take(t),t);
 if(preview){await p.waitForTimeout(120);await p.screenshot({path:'film'+t+'.png',scale:'css'});continue}
 const jpg=await p.screenshot({type:'jpeg',quality:98,scale:'device'});
 if(!enc.stdin.write(jpg))await once(enc.stdin,'drain');
 if(t===25)for(let i=0;i<fps*5;i++)if(!enc.stdin.write(jpg))await once(enc.stdin,'drain');
 if(t%5===0)console.log(t,new Date().toISOString())
}
if(enc){enc.stdin.end();const [exit]=await once(enc,'exit');if(exit!==0)throw new Error('FFmpeg '+exit)}
}finally{await b.close()}

