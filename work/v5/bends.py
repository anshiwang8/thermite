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
 asm.export('work/v5/imp/'+tag+'.step')
 for c in set(paints.values()):
  group=q.Compound.makeCompound([s for k,s in solids.items() if paints[k]==c])
  group.exportStl('work/v5/mesh/'+tag+'-'+c+'.stl',tolerance=.01,angularTolerance=.20,relative=False)
 print(tag,len(solids),set(paints.values()))
def box(x,y,z,w,d,h,r=0):
 v=q.Workplane('XY',origin=(x,y,z)).box(w,d,h,centered=(True,True,False))
 if r:v=v.edges('|Z').fillet(r)
 return v.val()
def cyl(x,y,z,r,h):return q.Solid.makeCylinder(r,h,(x,y,z))
black='15212b';yellow='ffb41b';nickel='a7b8c2';white='f5f2e5';brass='efb454'

from math import sqrt
import numpy as np
from itertools import combinations
import csv
solids={};paints={}; samples={};segments={}; spec=[]
def route(tag,pts,r,col,limit=3.25):
 v=[q.Vector(*p) for p in pts]
 last=v[0];edges=[];rr=[]
 for j,(a,b,c) in enumerate(zip(v,v[1:],v[2:])):
  back=(a-b).normalized();ahead=(c-b).normalized()
  ang=math.acos(max(-1,min(1,back.dot(ahead))))
  if abs(ang-math.pi)<.002:continue
  d=min((a-b).Length*(.90 if j==0 else .475),(c-b).Length*(.88 if j==len(v)-3 else .475),limit/math.tan(ang/2))
  st=b+back*d;end=b+ahead*d
  rad=math.tan(ang*.5)*d;rr.append(rad)
  assert rad>r+.1,(rad,tag,a,b,c)
  center=b+(back+ahead).normalized()*math.hypot(rad,d)
  mid=center-(back+ahead).normalized()*rad
  edges.extend([q.Edge.makeLine(last,st),q.Edge.makeThreePointArc(st,mid,end)])
  last=end
 edges.append(q.Edge.makeLine(last,v[-1]))
 curve=q.Wire.assembleEdges(edges)
 X=curve.Length()
 sample=[curve.positionAt(i/300).toTuple() for i in range(301)]
 samples[tag]=(np.array(sample),r)
 tube=q.Workplane('XY',origin=pts[0]).circle(r).sweep(curve,isFrenet=False)
 put(tag,tube.val(),col)
 x,y,z=pts[0]
 put(tag+' core',q.Solid.makeCylinder(.21,z-4.93,q.Vector(x,y,4.93)),'b86a3e')
 spec.append((tag,round(r*2,2),round(X,2),round(z-4.93,2),round(min(rr),2)))
 segments[tag]=pts
def check():
 for (tag,(s,r)),(name,(t,w0)) in combinations(samples.items(),2):
  d=np.linalg.norm(s[:,None,:]-t[None,:,:],axis=-1)
  i,j=np.unravel_index(d.argmin(),d.shape)
  gap=d[i,j]-r-w0
  if gap < .15:print('CLOSE',tag,name,round(gap,3),s[i].round(2),t[j].round(2))
 for (name,a),(tag,b) in combinations(solids.items(),2):
  one,two=a.BoundingBox(),b.BoundingBox()
  if any(getattr(one,k+'max')<=getattr(two,k+'min')+.000001 or getattr(two,k+'max')<=getattr(one,k+'min')+.000001 for k in 'xyz'):continue
  ov=a.intersect(b).Volume()
  if ov>1e-5:print('error',name,tag,ov)
asm=q.Assembly(name='Controller harness')
for i,shade in enumerate(['cc4934','182126','fdbb26','eee9db']):
 x=65;y=45.75-2.5*i;z=16.6-1.55*i;cx=68.9-.15*i;endx=[92,94,90,88][i];yl=[8.2,6.2,10.2,12.2][i]
 route('J1-'+str(i+1),[(65,y,7.65),(65,y,z),(cx,y-6.2,z),(cx,yl,z),(endx-7.0,yl,13.17),(endx,yl,13.17),(endx,19.2,13.17)],.54,shade)
put('HY2 plug shell',box(91,22.6,11.02,12,6.8,4.30,.5),white)
put('Release',box(91,22.5,15.32,4.4,5.7,.65),white)
check();output('GroveB')
solids={};paints={};asm=q.Assembly(name='Radar harness')
for i,shade in enumerate(['cc4934','182126','e79717','3287ad']):
 y=45.75-2.5*i;z=15.8-1.5*i;cx=41.25+.16*i;endx=27.125-1.25*i;yl=16.1-1.7*i
 route('J2-'+str(i+1),[(45,y,7.65),(45,y,z),(cx,y-6.2,z),(cx,yl,z),(endx+6.6,yl,10.35),(endx,yl,10.35),(endx,24.8,10.35)],.45,shade)
put('Sensor pigtail plug',box(24,27.4,8.85,10.2,5.2,3,.32),white)
put('Latch',box(24,27.35,11.85,3.8,4.7,.55),white)
check();output('PigtailB')
with open('work/v5/reports/leads.csv','w',newline='') as f:
 io=csv.writer(f);io.writerow(['Lead','OD mm','Insulation path mm','Bare reference mm','Minimum model radius mm']);io.writerows(spec)
print(*spec,sep='\n')
import json
Path('work/v5/build/paths.json').write_text(json.dumps(segments,indent=1))

