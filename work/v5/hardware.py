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
asm=q.Assembly(name='K016-P2 purchased controller envelope')
solids={};paints={}
# X increases toward the USB and HY2.0 interface
body=box(0,0,0,48,24,13.12,3)
# recesses for battery and board indicative only
body=body.cut(box(-4,0,1,35,19.8,9.5,1)).cut(box(22,0,2.4,10,12.8,6)).cut(box(22,0,8.8,10,10,3.95)).cut(box(-24,0,8,5,21,3.1)).cut(box(0,0,6.61,50,26,.22).cut(box(0,0,6.5,47.6,23.6,.6,2.85)))
for i,y in enumerate([-8,8]):
 body=body.cut(cyl(14.6,y,-.1,1.85,3.1))
 put('Mount insert '+str(i+1),cyl(14.6,y,0,1.83,3).cut(cyl(14.6,y,-.1,1.05,2.8)),brass)
# Visible side keys. Locations are envelope estimates.
for name,x,y,width in [('Power C',-8.4,-12,5.1),('Mode B',14.2,12,5.4)]:
 body=body.cut(box(x,y,5.25,width+0.5,1.32,2.68))
 put(name,box(x,y*.974,5.42,width,.61,2.32,.2),black)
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

find_overlap(solids)
output('Compute')
shutil.copyfile('work/v5/imp/Compute.step','outputs/Thermite-V5/Electronics/Models/StickC-Plus2.step')
solids={};paints={}
gold='d3a032';tin='b5b7b7';black='121b23';cream='f0e6cd'

asm=q.Assembly(name='Rd-03D V2')
board=q.Workplane('XY').rect(44,15).extrude(1.2).edges('|Z').fillet(1.95)
for x,y in [(21.22,6.72),(-21.22,-6.72)]:board=board.cut(q.Workplane('XY').center(x,y).circle(1.1).extrude(1.2))
put('Module PCB',board.val(),'0e232a')
for i in range(7):put('Test land '+str(i+1),q.Workplane('XY').center(-18.7+i*2.54,5.99).circle(.65).extrude(.035).translate((0,0,1.2)).val(),gold)
# Front-side antenna shapes identify the face on the mechanical reference model.
for i,(cx,cy) in enumerate([(-9,0),(10,3.35),(10,-3.35)]):
 for j in [-1,1]:
  put('Patch %d %d'%(i,j),box(cx+3.9*j,cy,-.035,3.35,3.35,.035),gold)
  put('Neck %d %d'%(i,j),box(cx+j*3.9,cy+2.025,-.035,.26,.70,.035),gold)
 put('Bridge '+str(i),box(cx,cy+2.47,-.035,8.06,.19,.035),gold)
put('Front IC',box(0,3.5,-.85,3.75,3.75,.85).rotate((0,3.5,0),(0,3.5,1),45),black)
for i,(x,y,w,h,z,c) in enumerate([(-10.5,0,4.4,4.4,.92,black),(-14.5,-4.1,3.1,2.3,.92,tin),(3,1,3.6,5,1.25,black),(8,-3.5,3,2.5,1.1,'404049'),(-4.3,-2.5,2,3.2,.8,black),(5,5,2.5,1,.55,tin)]):
 put('Back component '+str(i),box(x,y,1.2,w,h,z),c)
for j,(x,cy,num) in enumerate([(-16,1,5),(-6.3,1.3,5),(-1.4,-.9,8),(11.5,.5,7),(7.2,1.7,4),(-10.6,-4.6,2),(1,-4.5,2)]):
 for i in range(num):
  y=cy+(i-(num-1)/2)*1.21
  put('Chip %d.%d'%(i,j),box(x,y,1.2,1.5,.76,.55),['493b28','242430','745437'][(i+j)%3])
  for k in [-1,1]:put('Cap %d.%d.%d'%(i,j,k),box(x+.64*k,y,1.75,.22,.76,.035),tin)
put('Sensor header',box(18.3,0,1.2,7.4,10.2,3.3),cream)

for k in range(4): put('Signal '+str(k+1),box(13.8,3.125-1.25*k,1.2,1.6,.55,.22),tin)
find_overlap(solids)
output('Radar')
shutil.copyfile('work/v5/imp/Radar.step','outputs/Thermite-V5/Electronics/Models/Rd-03D_V2.step')
ss=q.importers.importStep('work/v5/imp/Interface.step').solids().vals()
print('KiCad parts',len(ss))
for i,s in enumerate(ss[:12]):print(i+1, [round(float(j),3) for j in s.Center().toTuple()],round(s.BoundingBox().zlen,3))
