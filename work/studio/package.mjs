import fs from 'node:fs'
import {createHash} from 'node:crypto'
const dest='../../outputs/Thermite-Studio/',src=dest+'Source/';
fs.mkdirSync(src,{recursive:true});
for(const file of ['index.html','main.js','actors.js','stage.js','waves.js','instrument.js','propagation.mjs','physics-test.mjs','phone.js','room.js','common.js','studio.css','package.json','package-lock.json','source.py','signals.py','decode.cpp','people.mjs','film.mjs','verify.mjs','motion.mjs','build.mjs','notices.mjs']){
 let text=fs.readFileSync(file,'utf8');
 if(file==='build.mjs'){
  text=text.replace(/const assets=.*/, `const source=read('../Simulator.html').toString();
const assets=JSON.parse(source.split('<script>const assets=')[1].split(';</script>')[0]);
if(fs.existsSync('data.json'))assets.data=pack('data.json');`).replace('const dest=\'../../outputs/Thermite-Studio/\'','const dest=\'./\'');
 }else if(file==='notices.mjs')text=text.replace('../../outputs/Thermite-Studio/','./');
 else if(file.endsWith('mjs')){
  text=text.replaceAll('../../outputs/Thermite-Studio/','./')
 }else if(file==='source.py')text=text.replace('../../tmp/walllab/uwb.zip','uwb.zip').replace('../../outputs/Thermite-WallLab','../../Thermite-WallLab');
 else text=text.replace('../../outputs/Thermite','../../Thermite');
 fs.writeFileSync(src+file,text)
}
fs.copyFileSync('verification.log',dest+'Browser-checks.txt')
fs.copyFileSync('rf-checks.log',dest+'Propagation-checks.txt')
const data=JSON.parse(fs.readFileSync('data.json','utf8'));
let csv='scenario,people,uwb_input,echo_scale,variation,peak,band,peak_rule,logistic_margin,logistic_rule,blocks\r\n';
for(const [k,a] of Object.entries(data.runs))for(const [i,r] of a.traces.entries()){
 const mix=Array.isArray(a.src);
 csv+=[k,a.positions.length,mix?'synthetic':'recorded',mix?[1,.25,.06,0][i]:'',...r.f,r.ref.decision,r.ref.margin,r.ref.logistic,mix?a.src.join('|'):a.src].join(',')+'\r\n'
}
fs.writeFileSync(dest+'Frozen-results.csv',csv)
fs.copyFileSync('review.md',dest+'README.md')
fs.copyFileSync('develop.md',src+'README.md')


