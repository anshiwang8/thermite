import {instrument,rfDefaults,bindWaves,localMap} from './instrument.js';
import {columns,fields} from './propagation.mjs';
import {createIcons,BookOpen,Download,Maximize,Minimize,Users,ChevronDown,SlidersHorizontal,MapPin,PanelsLeftBottom,Video,Hand,Cpu,Box,Armchair,Scan,Rotate3d,Wifi,BatteryFull,ScanLine,SkipForward,RotateCcw,Play,Pause,X,Radio,ChevronRight} from 'lucide';
import {$,unpack,clamp} from './common.js';
import {stage} from './stage.js';
import {phone,score,fmt} from './phone.js';
const icons={BookOpen,Download,Maximize,Minimize,Users,ChevronDown,SlidersHorizontal,MapPin,PanelsLeftBottom,Video,Hand,Cpu,Box,Armchair,Scan,Rotate3d,Wifi,BatteryFull,ScanLine,SkipForward,RotateCcw,Play,Pause,X,Radio,ChevronRight};
createIcons({icons});
const details={
 pair:'One person walks across the room and one stands still. Reduce the echo amplitude to 6% and compare both frozen decisions with the unchanged V5 simulation.',
 crowd:'Four people share the room. A V5 frame has three slots at most. Switching to Single reduces the limit to one. The simulator keeps the first eligible positions in scene order.',
 standing:'One person stands 2.5 m ahead. Compare this held-out positive recording with the lying-down example. The two recordings have different participants and wall setups.',
 rest:'The 3 m lying-down recording falls below the peak threshold. This known miss shows why a negative reading cannot establish vacancy.',
 empty:'An empty reference recording produces no flag. Compare it with the false alert to see how background variation can trigger the same rule.',
 false:'This held-out control was empty. The model still flags it. The plotted V5 slots come from the separate room simulation.'
};
const state={waves:true,...rfDefaults,key:'pair',mode:'multi',stress:'clean',gain:0,view:'auto',show:true,solid:false,t:0,playing:false};
let demo,runs,model,hash,queued=false,last=0,phoneKey='',returnView='auto',pendingResume=false;
const buttons=[...document.querySelectorAll('[data-view]')];
function trigger(){if(!queued){queued=true;requestAnimationFrame(loop)}}
function refresh(){
 const s=state;
 s.run=runs[s.key];s.record=s.run.phone[s.mode+s.stress];
 s.trace=s.run.traces[s.gain]||s.run.traces[0];s.outcome=score(model,s.trace.f);
 s.elapsed=clamp(s.t-5,0,40);s.frame=Math.floor(s.elapsed*10+.00001);
 s.report=s.t>=5?s.record[s.frame][2]:null;
}
function draw(){
 if(!demo)return;
 refresh();const s=state;
 instrument(s);demo.draw(s);
 const k=[s.key,s.mode,s.stress,s.gain,Math.floor(s.t*10+.00001)].join();
 if(k!==phoneKey){phone(s);phoneKey=k}
 $('time').innerHTML=fmt(s.t)+' <span>/ 00:45</span>';
 $('seek').value=s.t;$('seek').style.setProperty('--at',s.t/45*100+'%');
 $('mountstart').classList.toggle('active',s.t<5);$('capture').classList.toggle('active',s.t>=5&&s.t<45);$('finish').classList.toggle('active',s.t===45);
 const n=s.run.positions.length,reported=s.report?.length;
 $('count').textContent=s.t<5?(s.t<1.9?'Positioning V5':s.t<3?'Pressing onto wall':'Releasing sensor'):n+' in room  ·  '+(s.report?reported+' slot'+(reported!==1?'s':''):'Report expired');
 const msg=s.t<5?'The radar faces the wall. Sampling starts after placement.':
 s.view==='cad'&&s.t<45?'The radar centre sits 35 mm left of the case centre and 6 mm above it. Use this offset for alignment.':
 !s.report?'The last V5 frame is at least 1 s old. The phone has cleared all slots.':
 s.t===45&&s.outcome.flag!==!!n?(n?'The frozen model missed an occupied scene. A negative result cannot clear the room.':'The frozen model flagged an empty recording. Check the background before interpreting a flag.'):
 s.record[s.frame][1]>0?'Reports have stopped. Last positions remain visible for less than a second.':
 s.stress==='zero'&&n?'Fresh reports contain no slots even though someone is in the room. Wall response is unknown.':
 reported<n? (reported===(s.mode==='single'?1:3)?'The '+s.mode+'-target limit hides additional people. Slots cannot give a reliable headcount.':'A person is still present after their simulated track drops out.'):
 s.key==='empty' || s.key==='false'?'This control has no occupants. The lower display uses a recorded empty scene.':
 s.t===45?'The frozen model flags the full 40 s sample. It cannot count or locate people.':
 s.key==='rest'?'A person is lying on the mat. Compare the final model result with the room.':
 s.key==='standing'?'The room matches the standing distance in this X4M200 recording. V5 tracks are simulated.':
 s.waves?'Waves are slowed and enlarged. Inspect compares reflected and direct echoes. Phone data stays separate.':
 'Upper plot shows simulated V5 tracks. The frozen model uses separate UWB echoes.';
 $('insight').textContent=msg;
 const ended=s.t>=45;
 if(ended!==($('jump').dataset.end==='true')){
  $('jump').dataset.end=ended;$('jump').innerHTML=ended?'<i data-lucide="rotate-ccw"></i>Replay placement':'View result<i data-lucide="skip-forward"></i>';createIcons({icons,root:$('jump')})
 }
}
function loop(now){
 queued=false;
 if(state.playing){
  if(last)state.t=Math.min(45,state.t+Math.min((now-last)/1000,.16)*Number($('speed').value));
  last=now;
  if(state.t>=45)play(false)
 }
 draw();
 if(state.playing)trigger()
}
function play(value){
 if(value&&state.t>=45){state.t=0;camera('auto')}
 state.playing=value;last=0;
 $('play').innerHTML=value?'<i data-lucide="pause"></i>':'<i data-lucide="play"></i>';
 $('play').setAttribute('aria-label',value?'Pause':'Play');createIcons({icons,root:$('play')});trigger()
}
function seek(t,resume=false){state.t=clamp(t,0,45);play(resume);trigger()}
function camera(view){
 if(view==='free'&&state.view!=='free')returnView=state.view;
 state.view=view;
 if(view==='wide'||view==='room'){state.solid=false;$('wall').setAttribute('aria-pressed','false')}
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(view===b.dataset.view)));
 $('reset').hidden=view!=='free';trigger()
}
function restart(){camera('auto');seek(0,true)}
function settings(){
 const synthetic=runs[$('scenario').value].traces.length>1;
 if(state.key!==$('scenario').value)state.focus=0;
 Object.assign(state,{key:$('scenario').value,mode:$('mode').value,stress:$('stress').value,gain:synthetic?+$('gain').value:0});
 $('modified').hidden=state.mode==='multi'&&state.stress==='clean'&&!state.gain;
 $('gain').disabled=!synthetic;
 $('gaindesc').textContent=synthetic?'Scales only the added UWB signal. This tests the frozen rules against the same background. The percentages are illustrative.':'The recorded UWB sample stays unchanged. Select a multi-person scene to adjust echo amplitude.';
 $('stressdesc').textContent={zero:'Send valid zero-slot frames even when people are present. This explores a failure to obtain tracks. The UWB model remains independent.',clean:'Continuous simulated input at 10 Hz with small position jitter.',still:'Drop stationary reports after 2.5 s and during pauses in the walk. The model input stays unchanged.',gap:'Stop V5 reports at sample times 7, 19 and 36.8 s. Jump to the result to inspect an expired frame.'}[state.stress];
 $('specific').textContent=details[state.key];
 $('origin').textContent=(synthetic?'Synthetic mix of held-out standing recordings over an empty background. Block IDs '+runs[state.key].src.join(', ')+'.':'Held-out measurement '+runs[state.key].src+' from the '+(state.key==='rest'?'20 cm lying':'30 cm standing')+' setup.')+' University of West Attica, Zenodo 10779256. The room is illustrative. The weights are frozen at release 2.';
 trigger()
}
function exportRun(){
 refresh();const s=state;
 const hdr=['scene','v5_sim_mode','v5_sim_test','sample_s','room_count','seq','age_ms','status','slots'];
 for(let i=1;i<=4;i++)hdr.push('room'+i+'_x_mm','room'+i+'_y_mm');
 for(let i=1;i<=3;i++)hdr.push('slot'+i+'_x_mm','slot'+i+'_y_mm','slot'+i+'_speed_cm_s');
 hdr.push('uwb_source','uwb_echo_scale','variation','peak','band','peak_decision','logistic_margin','logistic_decision','model_sha256','source_blocks');
 const baseWidth=hdr.length;hdr.push(...columns);const lines=[hdr.join(',')];
 for(const [i,[seq,age,targets]] of s.record.entries()){
  const row=[s.key,s.mode,s.stress,(i/10).toFixed(1),s.run.positions.length,seq,age,targets?'live':'stale',targets?.length??''];
  for(let j=0;j<4;j++){const p=s.run.positions[j],k=Math.min(679,Math.round(1.7*i))*2;row.push(p?.[k],p?.[k+1])}
  for(let j=1;j<=3;j++){const target=targets?.find(a=>a[0]===j);row.push(target?.[1],target?.[2],target?.[3])}
  const mix=s.run.traces.length>1;
  row.push(mix?'X4M200_synthetic':'X4M200_replay',mix?[1,.25,.06,0][s.gain]:'');
  if(i===400)row.push(...s.trace.f,s.outcome.flag?'FLAG':'NO_EVIDENCE',s.outcome.margin,s.outcome.margin>0?'FLAG':'NO_EVIDENCE',hash,mix?s.run.src.join('|'):s.run.src);
  while(row.length<baseWidth)row.push('');
  row.push(...fields(s,i/10));lines.push(row.join(','))
 }
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([lines.join('\r\n')],{type:'text/csv'}));
 a.href=url;a.download='Thermite-sim-'+s.key+'-'+s.mode+'-'+s.stress+'-'+s.gain+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)
}
function bind(){
 buttons.forEach(b=>b.onclick=()=>camera(b.dataset.view));$('reset').onclick=()=>camera(returnView);
 $('play').onclick=()=>play(!state.playing);$('replay').onclick=restart;
 $('seek').oninput=()=>seek(+$('seek').value);
 $('jump').onclick=()=>state.t>=45?restart():seek(45);
 $('finish').onclick=()=>seek(45);$('mountstart').onclick=restart;$('capture').onclick=()=>seek(5,true);
 $('scenario').onchange=()=>{settings();if(state.view==='mount'||state.view==='cad')camera('auto');if(state.t<5)seek(5,true)};
 $('truth').onclick=()=>{$('truth').setAttribute('aria-pressed',String(state.show=!state.show));trigger()};
 $('wall').onclick=()=>{if(['mount','cad'].includes(state.view)||state.t<5&&state.view==='auto')camera('wide');$('wall').setAttribute('aria-pressed',String(state.solid=!state.solid));trigger()};
 function open(id){pendingResume=state.playing;play(false);$(id).showModal()}
 bindWaves(state,trigger,open,camera);
 for(const dlg of document.querySelectorAll('dialog')){
  dlg.querySelectorAll('.close').forEach(o=>o.onclick=()=>dlg.close());
  dlg.onclose=()=>{if(pendingResume)play(true);pendingResume=false}
 }
 $('notes').onclick=()=>open('info');$('settings').onclick=()=>open('options');
 for(const id of ['stress','mode','gain'])$(id).onchange=settings;
 $('defaults').onclick=()=>{for(const id of ['stress','mode','gain'])$(id).selectedIndex=0;settings()};
 $('export').onclick=exportRun;
 $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
 if(!document.fullscreenEnabled)$('full').hidden=true;
 document.onfullscreenchange=()=>{$('full').innerHTML='<i data-lucide="'+(document.fullscreenElement?'minimize':'maximize')+'"></i>';createIcons({icons,root:$('full')})};
 document.addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]')||e.target.matches('button,select,input')||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.code==='Space'){e.preventDefault();play(!state.playing)}
  else if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();seek(state.t+(e.key==='ArrowLeft'?-1:1))}
 });
 document.addEventListener('visibilitychange',()=>{last=0});
 new ResizeObserver(trigger).observe($('view'))
}
async function init(){
 ({runs,model,hash}=JSON.parse(new TextDecoder().decode(await unpack('data'))));
 for(const run of Object.values(runs))for(const r of run.traces){
  const o=score(model,r.f);
  if(Math.abs(o.margin-r.ref.margin)>1e-10||o.flag!==(r.ref.decision==='FLAG')|| (o.margin>0)!==(r.ref.logistic==='FLAG'))throw Error('Model replay mismatch')
 }
 demo=await stage(trigger,()=>camera('free'));
 await document.fonts.ready;bind();settings();
 const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
 if(reduced)state.t=45;
 draw();$('loading').hidden=true;
 if(!reduced)play(true);
 window.done=true;
 if(location.hash==='#review'){
  play(false);
  window.snap=(t,view,key='pair')=>{$('scenario').value=key;settings();camera(view);seek(t);draw()};
  window.film=(t,view,orbit)=>{state.t=t;state.view=view;state.orbit=orbit;draw()};
  window.review={state,demo,model,runs,score,seek,draw,localMap}
 }
}
init().catch(err=>{console.error(err);$('loading').textContent='Unable to start the simulator. Open the complete file in Chrome or Edge with WebGL 2 enabled.'})



