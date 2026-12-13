import fs from 'node:fs'
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright-core';
import {build} from 'esbuild'
const data={};for(const [id,f] of [['operator','maya'],['people','miami']])data[id]=fs.readFileSync(f+'-pack.glb').toString('base64')
const code=(await build({stdin:{contents:`import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
async function init(){
let scene=new T.Scene(),r=new T.WebGLRenderer({antialias:true});r.setSize(1400,520);document.body.appendChild(r.domElement);r.setClearColor(0xb8c2cb);
let cam=new T.OrthographicCamera(-3,3,1.114,-1.114,.01,15); cam.position.set(0,1,5);cam.lookAt(0,1,0);
scene.add(new T.HemisphereLight(0xfff8ef,0xaaaabb,2));const l=new T.DirectionalLight(0xfff7ee,2);l.position.set(2,4,4);scene.add(l)
for(const [i,id] of ['operator','people'].entries()){
const a=await new GLTFLoader().parseAsync(Uint8Array.from(atob(assets[id]),c=>c.charCodeAt(0)).buffer,'');scene.add(a.scene);
let mixer=new T.AnimationMixer(a.scene);mixer.clipAction(a.animations.find(q=>q.name.toLowerCase().startsWith('idle'))).play();mixer.setTime(1);scene.updateMatrixWorld(true);
let n=0;
a.scene.traverse(o=>{
 if(o.isMesh){
 const b=new T.Box3().setFromObject(o,true);
 console.log(o.name,JSON.stringify([b.min.toArray(),b.max.toArray()].map(q=>q.map(v=>v.toFixed(3)))));
 if(i){o.bindMode=T.DetachedBindMode;o.position.x= -1.17+(n++)*1.17;}
 }
 if(o.isBone&&(!i||/Arm|ToeBase|Head/.test(o.name)))console.log(o.name,o.getWorldPosition(new T.Vector3()).toArray().map(v=>v.toFixed(3)).join(' '));
})
if(!i)a.scene.position.x=-2.34;
}
r.render(scene,cam);window.done=true;}
init();`,resolveDir:process.cwd()},write:false,bundle:true,minify:true})).outputFiles[0].text;
fs.writeFileSync('probe.html','<body style="margin:0"><script>const assets='+JSON.stringify(data)+';'+code+'</script>');
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1400,height:520}});p.on('console',m=>console.log(m.text().slice(0,180)));p.on('pageerror',console.error);await p.goto(pathToFileURL(process.cwd()+'/probe.html').href);await p.waitForFunction(()=>window.done,null,{timeout:10000});await p.screenshot({path:'probe.png'});await b.close();
