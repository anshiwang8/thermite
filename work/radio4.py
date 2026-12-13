import math,sys,vtkmodules
sys.modules['vtk']=vtkmodules
import cadquery as q,itertools
from pathlib import Path
def color(c):return q.Color(*[int(c[i:i+2],16)/255 for i in [0,2,4]])
def put(part,shape,c):
 assert shape.isValid(),part
 asm.add(shape,name=part,color=color(c));solids[part]=shape;paints[part]=c

import shutil
def output(tag):
 asm.export('work/imp/'+tag+'.step')
 for c in set(paints.values()):
  group=q.Compound.makeCompound([s for k,s in solids.items() if paints[k]==c])
  group.exportStl('work/mesh/'+tag+'-'+c+'.stl',tolerance=.01,angularTolerance=.20,relative=False)
 print(tag,len(solids),set(paints.values()))
def box(x,y,z,w,d,h,r=0):
 v=q.Workplane('XY',origin=(x,y,z)).box(w,d,h,centered=(True,True,False))
 if r:v=v.edges('|Z').fillet(r)
 return v.val()
def cyl(x,y,z,r,h):return q.Solid.makeCylinder(r,h,(x,y,z))
black='15212b';yellow='ffb41b';nickel='a7b8c2';white='f5f2e5';brass='efb454'
asm=q.Assembly(name='K016-P2 purchased controller envelope')
solids={};paints={}
# X increases toward the USB and HY2.0 interface
body=box(0,0,0,48,24,13.12,3)
# recesses for battery and board indicative only
body=body.cut(box(-4,0,1,35,19.8,9.5,1)).cut(box(22,0,2.4,10,12.8,6)).cut(box(22,0,8.8,10,10,3.95)).cut(box(-24,0,8,5,21,3.1)).cut(box(0,0,6.61,50,26,.22).cut(box(0,0,6.5,47.6,23.6,.6,2.85)))
for i,y in enumerate([-8,8]):
 body=body.cut(cyl(14.6,y,-.1,1.85,3.1))
 put('Mount insert '+str(i+1),cyl(14.6,y,0,1.83,3).cut(cyl(14.6,y,-.1,1.05,2.8)),brass)
put('Housing',body,yellow)
put('Internal battery volume - indicative only',box(-6,0,1.1,26,18,4.9,1.2),nickel)
put('Cell insulation',box(-6,0,6,26,18,.16,1.2),brass)
put('Radio and power PCB - envelope',box(-4,0,6.4,34,19,1,1),'156154')
put('ESP32 package - indicative',box(-7,0,7.4,7,7,1.25,.23),black)
for i,x in enumerate([3,8]):put(['Charger envelope','Boost envelope'][i],box(x,3,7.4,3.6,4,1.3,.2),black)
put('Display glass',box(-7.9,0,13.12,27,16.2,.38,1.1),black)
put('Front key',box(14.2,0,13.12,9.5,14.5,.38,1.5),black)
# side buttons recessed within 24 mm
put('HY2.0 socket',box(20.6,0,2.5,6.8,12.5,5.75).cut(box(23,0,3.25,8,10.25,4.25)),white)
for i in range(4):put('Grove '+str(i+1),box(21,3-i*2,5.16,4,.42,.42),brass)
put('Type C shroud',q.Workplane(obj=box(20.6,0,9.0,6.8,9.5,3.55)).edges('|X').fillet(1.53).val().cut(q.Workplane(obj=box(21,0,9.26,7,8.95,3.03)).edges('|X').fillet(1.4).val()),nickel)
put('Type C tongue',box(20.6,0,10.5,5.8,6.7,.55),black)
put('HAT insulator',box(-22.73,0,8.1,2.46,20.6,2.9),black)
for i in range(8):put('HAT '+str(i+1),box(-23.99,(i-3.5)*2.54,9,.02,1.1,1.1),brass)
output('Radio')
shutil.copyfile('work/imp/Radio.step','outputs/Thermite-V4/Electronics/Models/StickC-Plus2.step')
paints={}
samples={}
def wire(part,pts,r,paint,sign):
 v=[q.Vector(*p) for p in pts]
 last=v[0];edges=[]
 for a,b,c in zip(v,v[1:],v[2:]):
  back=(a-b).normalized();ahead=(c-b).normalized()
  ang=math.acos(back.dot(ahead))
  dist=min((a-b).Length*.465,(c-b).Length*.465,3.9 if sign==0 else 1.9)
  st=b+back*dist;end=b+ahead*dist
  rad=math.tan(ang*.5)*dist
  if rad<r+.1:print('bend radius',rad);assert rad>r+.1
  center=b+(back+ahead).normalized()*math.hypot(rad,dist)
  mid=center-(back+ahead).normalized()*rad
  edges.append(q.Edge.makeLine(last,st))
  edges.append(q.Edge.makeThreePointArc(st,mid,end));last=end
 edges.append(q.Edge.makeLine(last,v[-1]))
 curve=q.Wire.assembleEdges(edges)
 samples[part]=[curve.positionAt(v/150).toTuple() for v in range(151)]
 cable=q.Workplane('XY' if sign else 'YZ',origin=pts[0]).circle(r).sweep(curve,isFrenet=False)
 put(part,cable.val(),paint)
 if not sign:return
 x,y,z=pts[0]
 put(part+' conductor',q.Solid.makeCylinder(.2,z-8.82,q.Vector(x,y,8.82)),'bc723b')
solids={}
asm=q.Assembly(name='Cable assembly')
for i,paint in enumerate(['c13928','182126','e29716','2672ab']):
 y=24.75-2.5*i
 yy=22.875-1.25*i
 mid=(y+yy)/2
 wire('Sensor '+str(i+1),[(46.5,y,11.25),(46.5,y,12.95),(53.8,yy,12.95),(53.8,yy,6.5),(51.4,yy,6.5)],.385,paint,-1)
 ty=21+(1.5-i)*.9
 wire('Radio '+str(i+1),[(37.5,y,11.3),(37.5,y,15.65),(52.8,ty,15.65),(55.4,ty,12.6),(56.4,ty,12.6)],.385,[paint,paint,'ffc114',white][i],1)
 endy=[22,24,20,18][i]
 turn=[69,66.7,68,67.5][i]
 wire('Return '+str(i+1),[(63,ty,12.6),(turn,ty,12.6),(turn,endy,25.77),(58.8,endy,25.77)],.385,[paint,paint,'ffc114',white][i],0)
put('Grommet sleeve',q.Solid.makeCylinder(1.87,6.6,q.Vector(56.4,21,12.6),q.Vector(1,0,0)),'273b43')

put('HY2.0 plug',box(55.4,21,23.62,6.8,12,4.3,.45),white)
put('Latch',box(55.3,21,27.92,5.7,4.4,.65),white)
def clashes(solids):
 for (n,x),(m,y) in itertools.combinations(solids.items(),2):
  a,b=x.BoundingBox(),y.BoundingBox()
  if not any(getattr(a,k+'max')<getattr(b,k+'min')-1e-6 or getattr(b,k+'max')<getattr(a,k+'min')-1e-6 for k in 'xyz'):
   overlap=x.intersect(y).Volume()
   if overlap>.000001: print('overlap',n,m,overlap)
import numpy as np
for (n,x),(m,y) in itertools.combinations(samples.items(),2):
 delta=np.array(x)[:,None,:]-np.array(y)[None,:,:]
 d=np.linalg.norm(delta,axis=2).min()
 if d<.7699:
  i,j=np.unravel_index(np.linalg.norm(delta,axis=2).argmin(),(151,151));print(n,m,d,x[i],y[j])

clashes(solids)
output('Harness')
ss=q.importers.importStep('work/imp/Board4.step').solids().vals()
def stl(name,indices):
 q.Compound.makeCompound([ss[k-1] for k in indices]).exportStl('work/mesh/'+name+'.stl',tolerance=.012,angularTolerance=.19,relative=False)
stl('wPCB',[len(ss)]);stl('wCap',[2,3,5,7,8]);stl('wIC',[1,4,6,9,10,11])
stl('wCu',[i for i,s in enumerate(ss,1) if i>11 and s.BoundingBox().zmax<1.56 and i<len(ss)])
stl('wPads',[i for i,s in enumerate(ss,1) if i>11 and s.BoundingBox().zmax>=1.56])

