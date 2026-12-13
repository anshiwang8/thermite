import sys,vtkmodules
sys.modules['vtk']=vtkmodules
import cadquery as q,math
from pathlib import Path
dest=Path('outputs/Thermite-V3/Electronics/Models')
def box(x,y,z,a,b,h):
 return q.Workplane('XY').box(a,b,h,centered=(True,True,False)).translate((x,y,z)).val()
def color(c):return q.Color(*[int(c[i:i+2],16)/255 for i in [0,2,4]])
def put(part,shape,c):asm.add(shape,name=part,color=color(c))
def finish(n):
 asm.export(str(dest/(n+'.step')))
 print(n,len(asm.children))
gold='d3a032';tin='b5b7b7';black='121b23';cream='f0e6cd'
asm=q.Assembly(name='Red indicator')
led=q.Workplane('XY').circle(2.9).extrude(1).cut(q.Workplane('XY').center(-3.65,0).rect(2.1,7).extrude(1)).faces('>Z').workplane().circle(2.5).extrude(5.1).union(q.Workplane('XY').sphere(2.5).translate((0,0,6.1)))
put('Red lens',led.val(),'cf0906')
for i in [-1,1]:put('Lead'+str(i),box(i*1.27,0,-2.35,.48,.48,2.35),tin)
finish('Red-5mm')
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
put('Front IC',box(0,3.7,-.85,3.75,3.75,.85).rotate((0,3.7,0),(0,3.7,1),45),black)
for i,(x,y,w,h,z,c) in enumerate([(-10.5,0,4.4,4.4,.92,black),(-14.5,-4.1,3.1,2.3,.92,tin),(3,1,3.6,5,1.25,black),(8,-3.5,3,2.5,1.1,'404049'),(-4.3,-2.5,2,3.2,.8,black),(5,5,2.5,1,.55,tin)]):
 put('Back component '+str(i),box(x,y,1.2,w,h,z),c)
for j,(x,cy,num) in enumerate([(-16,1,5),(-6.3,1.3,5),(-1.4,-.9,8),(11.5,.5,7),(7.2,1.7,4),(-10.6,-4.6,2),(1,-4.5,2)]):
 for i in range(num):
  y=cy+(i-(num-1)/2)*1.21
  put('Chip %d.%d'%(i,j),box(x,y,1.2,1.5,.76,.55),['493b28','242430','745437'][(i+j)%3])
  for k in [-1,1]:put('Cap %d.%d.%d'%(i,j,k),box(x+.64*k,y,1.75,.22,.76,.035),tin)
put('Sensor header',box(18,0,1.2,6.8,9.5,3),cream)
put('Plug envelope',box(22.65,0,1.55,2.5,6.8,2.3),'d7d8ce')
for k in range(4):put('Contact '+str(k+1),box(13.8,1.875-1.25*k,1.2,1.6,.55,.22),tin)
finish('Rd-03D_V2')

