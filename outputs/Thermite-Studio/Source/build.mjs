import fs from 'node:fs';import credits from './notices.mjs';
import zlib from 'node:zlib';
import {build} from 'esbuild';
import {createHash} from 'node:crypto';
const read=f=>fs.readFileSync(f);
const b64=b=>b.toString('base64');
const pack=f=>b64(zlib.gzipSync(read(f),{level:7}));
const source=read('../Simulator.html').toString();
const assets=JSON.parse(source.split('<script>const assets=')[1].split(';</script>')[0]);
if(fs.existsSync('data.json'))assets.data=pack('data.json');
const code=(await build({entryPoints:['main.js'],bundle:true,write:false,format:'iife',minify:true,legalComments:'inline',target:'es2021'})).outputFiles[0].text;
let html=read('index.html').toString().replace('@css',()=>read('studio.css').toString()).replace('@font',b64(read('node_modules/@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2'))).replace('@mono',b64(read('node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2'))).replace('@assets',()=>JSON.stringify(assets)).replace('@code',()=>code);
const dest='./';
html=html.replace('</body>',()=>'<script id="credits" type="text/plain">'+credits+'</script></body>');fs.writeFileSync(dest+'Simulator.html',html);
console.log((html.length/1e6).toFixed(2),'MB',createHash('sha256').update(html).digest('hex').slice(0,12));

