import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const PI=Math.PI, lerp=T.MathUtils.lerp,step=(t,a,b)=>T.MathUtils.smoothstep(t,a,b),clamp=T.MathUtils.clamp;
export const pos=o=>o.getWorldPosition(V()),quat=o=>o.getWorldQuaternion(new T.Quaternion());
export const $=id=>document.getElementById(id);
export async function unpack(k){
 let b=Uint8Array.from(atob(assets[k]),c=>c.charCodeAt(0));
 return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
export async function gltf(k){return new GLTFLoader().parseAsync(await unpack(k),'')}
export function canvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d')}
export function texture(g){const t=new T.CanvasTexture(g.canvas);t.colorSpace=T.SRGBColorSpace;return t}
export function attach(parent,o,x=0,y=0,z=0){
 o.position.set(x,y,z);parent.add(o);return o
}
export function group(parent,...args){return attach(parent,new T.Group(),...args)}
export function mapcolor(color){return new T.MeshStandardMaterial({color,roughness:.83})}
export function mesh(parent,geo,mat,...args){
 const o=attach(parent,new T.Mesh(geo,mat.isMaterial?mat:mapcolor(mat)),...args);
 o.castShadow=o.receiveShadow=true;return o;
}
export function plane(parent,w,h,m,x,y,z){const o=mesh(parent,new T.PlaneGeometry(w,h),m,x,y,z);o.castShadow=false;return o}
