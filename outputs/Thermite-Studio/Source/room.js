import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {V,PI,clamp,lerp,attach,group,mesh,plane,canvas,texture,mapcolor} from './common.js';
let shadeTexture;
export function shadow(root,x,z,w,d,opacity=.42,y=.014,radial=true){
 if(!shadeTexture){
  const g=canvas(128,128);
  const grad=g.createRadialGradient(64,64,0,64,64,64);
  for(const [f,a] of [[0,1],[.22,.83],[.4,.52],[.64,.18],[1,0]])grad.addColorStop(f,'rgba(28,19,13,'+a+')')
  g.fillStyle=grad;g.fillRect(0,0,128,128);shadeTexture=texture(g);
 }
 const m=new T.MeshBasicMaterial({map:shadeTexture,transparent:true,depthWrite:false,opacity})
 const o=plane(root,w,d,m,x,y,z);o.rotation.x=-PI/2;return o
}
export const box=(p,w,h,d,m,x,y,z,r=0)=>mesh(p,r?new RoundedBoxGeometry(w,h,d,3,r):new T.BoxGeometry(w,h,d),m,x,y,z);
function cylinder(p,rt,rb,h,m,x,y,z){return mesh(p,new T.CylinderGeometry(rt,rb,h,36),m,x,y,z)}
function bar(p,a,b,r,m){
 const v=b.clone().sub(a),c=a.clone().lerp(b,.5)
 const o=cylinder(p,r,r,v.length(),m,c.x,c.y,c.z);o.quaternion.setFromUnitVectors(V(0,1,0),v.normalize());return o
}
function load(name,x,y,color=true){
 const t=new T.TextureLoader().load('data:image/jpeg;base64,'+assets[name]);t.anisotropy=8;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(x,y);if(color)t.colorSpace=T.SRGBColorSpace;return t
}
function grain(){
 const c=canvas(512,512);let seed=144;
 for(let y=0;y<512;y++)for(let x=0;x<512;x++){
  seed=seed*16807%2147483647;const value=Math.round(207+(x%2)*16+(y%2)*14+17*seed/2147483647);
  c.fillStyle='rgb('+value+','+value+','+value+')';c.fillRect(x,y,1,1)
 }
 const t=texture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(3,2);return t
}
const flat=c=>new T.MeshBasicMaterial({color:c});
export function room(scene){
 const root=group(scene),fabric=grain(),wallNormal=load('plaster',3,2,false);
 const plaster=c=>new T.MeshStandardMaterial({color:c,roughness:.98,normalMap:wallNormal,normalScale:new T.Vector2(.32,.32)});
 const white=plaster(0xf3efe6),cream=plaster(0xdad4c8),linen=plaster(0xe0ddd5),trim=mapcolor(0xf9f7f2),edge=mapcolor(0xbfc1bd);
 const dark=mapcolor(0x273332),bronze=new T.MeshStandardMaterial({color:0xb08a58,roughness:.4,metalness:.58});
 const upholstery=c=>new T.MeshStandardMaterial({color:c,map:fabric,bumpMap:fabric,bumpScale:.004});
 const oak=new T.MeshStandardMaterial({color:0xffeddd,map:load('floor',.52,.5),roughness:.65});
 const flooring=load('floor',3.06,3.86),floorMat=new T.MeshStandardMaterial({map:flooring,color:0xfff8ef,roughness:.72,bumpMap:flooring,bumpScale:.002});
 floorMat.color.multiplyScalar(1.28);
 box(root,5.32,.158,6.98,edge,0,-.082,-1.70,.013);
 box(root,5.27,.025,6.92,oak,0,-.013,-1.70);
 const floor=plane(root,5.27,6.92,floorMat,0,.0001,-1.70);floor.rotation.x=-PI/2;
 function fade(p,x,y,z,w,h,angle,alpha=.24){
  const c=canvas(8,256),q=c.createLinearGradient(0,256,0,0);
  for(const [u,a] of [[0,1],[.08,.69],[.22,.4],[.48,.15],[1,0]])q.addColorStop(u,'rgba(40,25,16,'+a+')')
  c.fillStyle=q;c.fillRect(0,0,8,256);
  const f=plane(p,w,h,new T.MeshBasicMaterial({map:texture(c),transparent:true,depthWrite:false,opacity:alpha}),x,y,z);f.rotation.x=angle;return f
 }
 function wall(p,start,end,z,depth,m){
  const w=end-start,x=start+w/2;
  const b=box(p,w,2.68,depth,m,x,1.34,z-depth/2);b.castShadow=false;
  box(p,w,.107,.022,trim,x,.054,z+.01,.003);
  box(p,w,.107,.022,trim,x,.054,z-depth-.01,.003);
  fade(p,x,.26,z+.001,w,.52,0);fade(p,x,.26,z-depth-.001,w,.52,0).rotation.y=PI;
  fade(p,x,.005,z+.22,w,.44,-PI/2).rotateZ(PI);
  fade(p,x,.005,z-depth-.22,w,.44,-PI/2);
  box(p,w,.021,depth+.004,edge,x,2.68,z-depth/2);
 }
 // Architectural section. The missing half of the partition is restored on demand.
 wall(root,-2.64,.31,0,.114,white);
 const extension=group(root);wall(extension,.31,2.64,0,.114,white);
 const section=group(root);
 box(section,.003,2.68,.112,oak,.311,1.34,-.057);
 for(const z of [-.0065,-.1075])box(section,.005,2.68,.013,trim,.312,1.34,z);
 box(section,2.33,.002,.114,0xc4b8a6,1.475,.003,-.057);
 const rear=group(root);wall(rear,-2.64,2.64,-5.03,.12,cream);
 // Paired tall windows, recessed glazing, frame and linen drapes.
 const side=group(root);
 for(const [a,b] of [[-5.03,-3.68],[-1.04,1.76]]){
  box(side,.125,2.68,b-a,linen,-2.57,1.34,(a+b)/2).castShadow=false;
 }
 for(const [h,y] of [[.39,.195],[.23,2.565]])box(side,.125,h,2.64,linen,-2.57,y,-2.36).castShadow=false;
 box(side,.023,.106,6.8,trim,-2.495,.053,-1.635);
 box(side,.215,.04,2.77,trim,-2.547,.405,-2.36,.006);
 const sky=canvas(512,512),gradient=sky.createLinearGradient(0,0,0,512);
 for(const [t,col] of [[0,'#daeaf3'],[.52,'#fffcf3'],[.83,'#eff1df'],[1,'#dce5d6']])gradient.addColorStop(t,col);
 sky.fillStyle=gradient;sky.fillRect(0,0,512,512);
 const pane=plane(side,2.64,2.04,new T.MeshBasicMaterial({map:texture(sky),side:T.DoubleSide}),-2.615,1.43,-2.36);pane.rotation.y=PI/2;
 for(const z of [-3.65,-2.8,-1.92,-1.07])box(side,.09,2.05,.052,trim,-2.56,1.43,z);
 for(const y of [.45,1.86,2.42])box(side,.09,.042,2.64,trim,-2.56,y,-2.36);
 bar(side,V(-2.36,2.56,-3.99),V(-2.36,2.56,-.71),.015,bronze);
 for(const z of [-3.7,-1.03]){
  const geo=new T.PlaneGeometry(.65,2.49,72,30),p=geo.attributes.position;
  for(let i=0;i<p.count;i++){
   const u=p.getX(i),v=p.getY(i);
   p.setZ(i,.052*Math.sin(64*u+v*.15)+.014*Math.cos(91*u-v*.12));p.setX(i,u*(1.02-v*.116))
  }
  geo.computeVertexNormals();
  const m=upholstery(0xf1e6d2);m.side=T.DoubleSide;
  const curtain=mesh(side,geo,m,-2.36,1.296,z);curtain.rotation.y=PI/2;
 }
 // Recessed power switch and outlet at the operator side.
 for(const [x,y,n] of [[-.68,1.19,1],[-1.28,.29,2]]){
  box(root,.077,.129,.008,trim,x,y,.004,.004);
  if(n===1)box(root,.034,.068,.009,linen,x,y,.01,.003);
  else for(const dy of [-.025,.025]){
   box(root,.034,.034,.006,linen,x,y+dy,.011,.005);
   for(const dx of [-.006,.006])box(root,.002,.009,.002,dark,x+dx,y+dy,.015)
  }
 }
 // Ottoman, sofa, stitched cushions and wool rug.
 const sofa=group(rear,.28,0,-4.48);
 const rug=upholstery(0xbdbbae);
 box(rear,3.66,.012,2.28,rug,.21,.006,-3.81,.005);
 for(const i of [-1,1])for(let j=0;j<4;j++)box(rear,3.6,.001,.009,0x887c68,.21,.0125,-3.81+i*(1.05-j*.018));
 shadow(sofa,0,0,3.65,1.82,.8,.016);
 const couch=upholstery(0xa9ac9b),cushion=upholstery(0xb6b9aa);
 for(const x of [-1.17,1.17])for(const z of [-.34,.32])cylinder(sofa,.034,.023,.19,dark,x,.1,z);
 box(sofa,2.64,.23,.9,couch,0,.254,0,.052);
 box(sofa,2.6,.56,.21,couch,0,.545,-.36,.064);
 for(const x of [-1.21,1.21])box(sofa,.218,.43,.88,couch,x,.435,0,.068);
 for(let j=-1;j<=1;j++){
  box(sofa,.733,.164,.69,cushion,j*.739,.415,.102,.065);
  box(sofa,.739,.495,.214,cushion,j*.739,.704,-.181,.077).rotation.x=-.18;
 }
 for(const [x,col,r] of [[-.88,0xae643e,.24],[-.57,0xe2d4b6,-.18],[.96,0x435b55,-.33]]){
  const o=box(sofa,.415,.395,.175,upholstery(col),x,.695,.07,.08);o.rotation.set(-.23,r*.7,r);
 }
 // Framed abstract diptych. Pigments, linen backing and timber frames.
 for(const [i,x] of [-.22,.765].entries()){
  const frame=group(rear,x,1.72,-4.988);
  box(frame,.862,1.18,.053,oak,0,0,0,.004);box(frame,.825,1.145,.008,trim,0,0,.028);
  const print=canvas(480,660);
  print.fillStyle=i?'#e2d4bf':'#f0e5cf';print.fillRect(0,0,480,660);
  const circle=(x,y,r,c)=>{print.fillStyle=c;print.beginPath();print.arc(x,y,r,0,Math.PI*2);print.fill()};
  if(i){circle(411,100,219,'#2d554e');circle(457,90,186,'#67857b');circle(86,486,172,'#ba6133');circle(60,590,154,'#dd8e48')}
  else {circle(260,136,82,'#bd6436');circle(135,647,352,'#7a937f');circle(90,705,286,'#244945')}
  print.strokeStyle='#f8ecd1';print.lineWidth=4;
  for(let j=0;j<18;j++){print.beginPath();print.arc(i?480:0,462,154+j*9,0,2*PI);print.stroke()}
  plane(frame,.718,1.012,new T.MeshStandardMaterial({map:texture(print)}),0,0,.033);
 }
 // Sideboard, books and ceramic vessels.
 const sideboard=group(side,-2.25,0,-.65);sideboard.rotation.y=PI/2;
 box(sideboard,.98,.58,.385,oak,0,.406,0,.012);
 for(let i=-1;i<=1;i++){
  box(sideboard,.317,.538,.025,oak,i*.322,.411,.194,.003);
  box(sideboard,.089,.011,.028,bronze,i*.322,.595,.21,.003);
 }
 for(const x of [-.412,.412])for(const z of [-.14,.14])cylinder(sideboard,.021,.014,.14,dark,x,.07,z);
 const books=(p,x,y,z)=>[0xd4a158,0xefe9dd,0x233b40].forEach((m,i)=>{let b=box(p,.264,.032,.18,m,x,y+.016+i*.034,z,.004);b.rotation.y=i*.145});
 books(sideboard,.182,.697,0);
 function vase(parent,x,y,z,mat){
  const points=[[.03,0],[.076,.009],[.083,.076],[.068,.143],[.041,.184],[.034,.249],[.029,.249],[.028,.22]].map(p=>new T.Vector2(...p));
  mesh(parent,new T.LatheGeometry(points,44),mat,x,y,z);
 }
 vase(sideboard,-.242,.7,-.013,trim);
 const table=group(rear,-.69,0,-3.66);
 shadow(table,0,0,1.23,.98,.55,.017);
 cylinder(table,.38,.368,.055,oak,0,.392,0);
 for(let j=0;j<3;j++){
  const a=j*2*PI/3;bar(table,V(.26*Math.cos(a),.018,.26*Math.sin(a)),V(.18*Math.cos(a),.37,.18*Math.sin(a)),.024,dark)
 }
 books(table,.024,.42,-.034);cylinder(table,.042,.037,.084,trim,.09,.565,-.072);
 // Reading lamp.
 const lamp=group(rear,1.94,0,-4.48);
 cylinder(lamp,.242,.25,.036,dark,0,.023,0);cylinder(lamp,.013,.018,1.62,bronze,0,.836,0);
 const shade=upholstery(0xffefd4);shade.emissive.set(0xffcc8b);shade.emissiveIntensity=.36;
 cylinder(lamp,.19,.28,.35,shade,0,1.617,0);cylinder(lamp,.012,.012,.08,bronze,0,1.813,0);
 attach(lamp,new T.PointLight(0xffc385,1.15,2.18),0,1.38,0);
 // Variegated potted ficus with curved individual leaves.
 function plant(p,x,z,size){
  const pot=group(p,x,.006,z);pot.scale.setScalar(size);
  cylinder(pot,.227,.174,.383,upholstery(0xc9b6a1),0,.19,0);
  cylinder(pot,.21,.21,.024,0x372b1d,0,.382,0);shadow(pot,0,0,.91,.82,.56,.009);
  const leafM=[0x33573b,0x497345,0x6d8643,0x416340].map(c=>{const m=mapcolor(c);m.side=T.DoubleSide;return m});
  for(let j=0;j<6;j++){
   const a=j*2.4,h=1.6-.117*j;
   const pt=V(Math.sin(a)*.21,h,Math.cos(a)*.22);
   bar(pot,V(0,.38,0),pt,.012,0x806342);
   for(let k=0;k<7;k++){
    const r=a+k*2.4;const g=new T.PlaneGeometry(.156,.318,8,16),v=g.attributes.position;
    for(let m=0;m<v.count;m++){const t=v.getY(m)/.318+.5,u=v.getX(m);v.setXYZ(m,u*Math.sin(PI*t)**.7,.25*t-.29*t*t-Math.abs(u)*.39,t*.30)}
    g.computeVertexNormals();const leaf=mesh(pot,g,leafM[(j+k)%4],pt.x*(1-.06*k),pt.y-k*.09,pt.z*(1-.06*k));leaf.rotation.set(.2*Math.cos(k*2.37),r,.18,'YXZ');
   }
  }
 }
 plant(rear,-1.77,-4.38,1.13);plant(side,-2.01,1.11,.89);
 const mat=group(root,0,0,-3);
 box(mat,2.10,.021,.81,0x577270,0,.026,0,.01);
 shadow(mat,0,0,2.18,.72,.86,.038);
 return {extension,section,side,rear,mat}
}
