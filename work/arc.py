import math,sys,vtkmodules
sys.modules['vtk']=vtkmodules
import cadquery as q,itertools
from pathlib import Path
def color(c):return q.Color(*[int(c[i:i+2],16)/255 for i in [0,2,4]])
def put(part,shape,c):
 assert shape.isValid(),part
 asm.add(shape,name=part,color=color(c));solids[part]=shape
samples={}
def wire(part,pts,r,paint,sign):
 v=[q.Vector(*p) for p in pts]
 last=v[0];edges=[]
 for a,b,c in zip(v,v[1:],v[2:]):
  back=(a-b).normalized();ahead=(c-b).normalized()
  ang=math.acos(back.dot(ahead))
  dist=min((a-b).Length*.465,(c-b).Length*.465,1.9)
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
 cable=q.Workplane('XY',origin=pts[0]).circle(r).sweep(curve,isFrenet=False)
 put(part,cable.val(),paint)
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
 wire('Host '+str(i+1),[(37.5,y,11.3),(37.5,y,15.65),(52.8,ty,15.65),(55.4,ty,12.6),(56.4,ty,12.6)],.385,paint,1)
put('Host sheath',q.Solid.makeCylinder(1.87,6.6,q.Vector(56.4,21,12.6),q.Vector(1,0,0)),'273b43')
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
 if d<1.1:
  i,j=np.unravel_index(np.linalg.norm(delta,axis=2).argmin(),(151,151));print(n,m,d,x[i],y[j])
asm.export('work/imp/ArcLoom.step')
for n,s in solids.items():
 b=s.BoundingBox();print(n,[round(x,3) for x in [b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax]])
