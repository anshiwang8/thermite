import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS,EXTTextureWebP} from '@gltf-transform/extensions';
import {prune,textureCompress,dedup} from '@gltf-transform/functions';
import {execFileSync} from 'node:child_process';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
for(const id of ['miami','maya']){
 const doc=await io.read(id+'.glb'),root=doc.getRoot();
 root.listNodes().forEach(n=>{
  if(/LOD|Phone|Jogger|Older/.test(n.getName()) && n.getMesh()) n.dispose()
 });
 root.listAnimations().forEach(a=>{if(!['idle','walk','Idle_Standing','Walk_Relaxed'].includes(a.getName())) a.dispose()})
 root.listMaterials().forEach(m=>{
 if(id=='miami')m.setAlphaMode('OPAQUE').setDoubleSided(false).setMetallicRoughnessTexture(null).setRoughnessFactor(.85);
 m.setExtension('KHR_materials_sheen',null).setExtension('KHR_materials_specular',null);
 })
 await doc.transform(prune(),dedup());
 doc.createExtension(EXTTextureWebP).setRequired(true);
 for(const tex of root.listTextures()){
   const out=execFileSync('ffmpeg',['-loglevel','error','-i','pipe:0','-vf','scale=w=min(iw\\,1024):h=min(ih\\,1024):force_original_aspect_ratio=decrease','-vcodec','libwebp','-quality','90','-f','webp','pipe:1'],{input:tex.getImage(),maxBuffer:1e7});
   tex.setImage(out).setMimeType('image/webp')
 }
 await io.write(id+'-pack.glb',doc);
}




