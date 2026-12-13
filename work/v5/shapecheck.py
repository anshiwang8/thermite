import math,sys,vtkmodules
sys.modules['vtk']=vtkmodules
import cadquery as q,itertools
from pathlib import Path
def color(c):return q.Color(*[int(c[i:i+2],16)/255 for i in [0,2,4]])
def put(part,shape,c):
 assert shape.isValid(),part
 if oriented:shape=shape.rotate((0,0,0),(0,0,1),-90)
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

oriented=True

def find_overlap(items):
 # Compare all candidate solids before creating reference models.
 for (i,u),(j,v) in itertools.combinations(items.items(),2):
  x,y=u.BoundingBox(),v.BoundingBox()
  if any(getattr(x,k+'max')<=getattr(y,k+'min')+.000001 or getattr(y,k+'max')<=getattr(x,k+'min')+.000001 for k in 'xyz'):continue
  ov=u.intersect(v).Volume()
  if ov>1e-5:print('overlap',i,j,ov)
solids={};paints={}
gold='d3a032';tin='b5b7b7';black='121b23';cream='f0e6cd'

asm=q.Assembly(name='Rd-03D V2')
board=q.Workplane('XY').rect(44,15).extrude(1.2).edges('|Z').fillet(1.95)
for x,y in [(21.22,6.72),(-21.22,-6.72)]:board=board.cut(q.Workplane('XY').center(x,y).circle(1.1).extrude(1.2))
put('Module PCB',board.val(),'0e232a')
for i in range(7):put('Test land '+str(i+1),q.Workplane('XY').center(-18.7+i*2.54,5.99).circle(.65).extrude(.035).translate((0,0,1.2)).val(),gold)
# Indicative external features, based on figures 3 and 4. This is a placement envelope
# for service and fit checks only. No RF layer stack or electrical copper definition.
for i,(cx,cy,dy) in enumerate([(-13.42,-2.23,-1),(-13.42,4.18,-1),(8.35,2.38,-1)]):
 for j in [-1,1]:
  put('Front contact region %d %d'%(i,j),box(cx+3.76*j,cy,-.035,3.32,3.32,.035),gold)
  put('Foil neck %d %d'%(i,j),box(cx+j*3.76,cy+dy*1.92,-.035,.23,.52,.035),gold)
 put('Foil strip '+str(i),box(cx,cy+dy*2.27,-.035,7.75,.18,.035),gold)
put('Front IC',box(0,-3.54,-.85,3.86,3.86,.85).rotate((0,-3.54,0),(0,-3.54,1),45),black)
put('Front passive',box(2.43,-6.60,-.53,2.36,.78,.53),'493b28')
put('Front device',box(-1.64,3.73,-.78,1.26,1.84,.78),black)
for x,y in [(-2.93,2.80),(-2.93,4.79),(-.21,3.74)]:
 put('Front terminal '+str(y),box(x,y,-.20,.82,.80,.20),tin)
# Back reference parts. Hardware revision and some actual package heights are unknown.
for i,(x,y,w,h,z,c) in enumerate([(-10.5,-.18,4.27,4.04,.92,black),(-14.70,-4.82,2.16,2.85,.92,tin),(0,2.10,3.1,1.92,1.25,black),(4.96,-.12,2.36,3.20,1.1,tin),(-.64,4.22,1.52,1.97,.8,black),(5.90,-6.07,2.1,2.35,.95,'404049'),(9.27,-6.05,1.28,1.97,.65,'404049'),(9.44,-2.0,1.52,1.95,.72,black),(-3.40,2.63,1.04,1.5,.7,black)]):
 put('Back component '+str(i),box(x,y,1.2,w,h,z),c)
# Approximated component extents for testing, with indicative terminations.
def chip(n,x,y,wd=1.75,h=.85):
 put('Chip '+str(n),box(x,y,1.2,wd,h,.55),['493b28','242430','745437'][n%3])
 for k in [-1,1]:put('End %d.%d'%(n,k),box(x+(wd*.5-.13)*k,y,1.75,.26,h,.035),tin)
positions=[(-15.9,1.91),(-15.9,.62),(-15.9,-.65),(-15.9,-1.94),
(-12.71,3.67),(-7.62,3.62),(-6.70,1.28),(-5.18,-.20),(-5.18,-1.46),
(-.77,5.99),(1.71,6.19),(4.16,6.19),(3.79,3.96),(4.11,2.32),(4.12,-2.86),
(8.91,1.18),(11.67,-.53),(-3.08,-2.24),(-3.08,-3.28),(-3.08,-4.32),(-3.08,-5.36),(-3.08,-6.4)]
for i,(x,y) in enumerate(positions):chip(i,x,y)
for i,(x,y) in enumerate([(-5.51,2.99),(-2.68,.56),(-2.67,-.69),(2.22,4.21),(7.33,3.36),(8.64,3.36),(10.01,3.36),(11.36,3.36),(7.57,-6.00),(11.52,-6.05)]):
 chip(i+len(positions),x,y,.78,1.48 if i not in [1,2] else .95)
put('Sensor header',box(18.3,0,1.2,7.4,10.2,3.3),cream)
for k in range(6): put('Socket land '+str(k+1),box(13.8,3.125-1.25*k,1.2,1.6,.55,.22),tin)
for j in [-1,1]:put('Header tab '+str(j),box(16.62,j*5.82,1.2,2.74,1.34,.24),tin)
find_overlap(solids)
assert min(s.BoundingBox().xmin for s in solids.values())>=-22.0001

import json
table={}
for name,part in solids.items():
 b=part.BoundingBox()
 table[name]=[round(x,4) for x in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]]
Path('work/v5/build/radar.json').write_text(json.dumps(table,indent=1))
print('reference bodies',len(table))
