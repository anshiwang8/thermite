from pathlib import Path
from checkfit import items
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor as colour
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
import pymupdf, pypdf, math
root=Path('outputs/Thermite-V5')
dest=Path('output/pdf/Thermite-V5-Fit.pdf')
dest.parent.mkdir(exist_ok=True,parents=True)
W,H=[a/mm for a in letter]
cv=Canvas(str(dest),pagesize=letter,invariant=1)
cv.setTitle('Thermite V5  /  Full-size fit check')
cv.setCreator('Thermite V5')
cv.setAuthor('Thermite')
cv.setSubject('1 to 1 nominal locations for the radar, carrier and controller. Compare with unpowered hardware.')
for key,s in [('r','segoeui'),('m','seguisb'),('b','segoeuib'),('h','seguibl'),('c','consola'),('cb','consolab')]:
 pm.registerFont(TTFont(key,'C:/Windows/Fonts/'+s+'.ttf'))
ink='#102f39';teal='#006b65';light='#537076';pale='#e9f5f1';ivory='#f7faf8';smoke='#e5edec'
amber='#e49a2c';ochre='#85450b';tint='#fff4db';white='#ffffff';rule='#a7bfbb';guide='#739591'
def write(x,y,s,sz=9,f='r',col=ink,a='l',limit=1000,vert=False):
 width=pm.stringWidth(s,f,sz)/mm
 assert width<=limit+.03,(s,width,limit)
 cv.saveState()
 cv.setFillColor(colour(col));cv.setFont(f,sz)
 cv.translate(x*mm,(H-y)*mm)
 if vert:cv.rotate(90)
 {'l':cv.drawString,'c':cv.drawCentredString,'r':cv.drawRightString}[a](0,0,s)
 cv.restoreState()
def pen(col=ink,w=.22,fill=None):
 cv.setLineWidth(mm*w);cv.setStrokeColor(colour(col));cv.setLineCap(0);cv.setLineJoin(1)
 if fill:cv.setFillColor(colour(fill))
def line(x,y,xx,yy,col=ink,w=.22,dash=False):
 pen(col,w)
 if dash:cv.setDash(1.3*mm,.8*mm)
 cv.line(x*mm,(H-y)*mm,xx*mm,(H-yy)*mm)
 if dash:cv.setDash()
def rect(x,y,w,h,r=0,stroke=ink,fill=None,lw=.22):
 pen(stroke,lw,fill)
 cv.roundRect(x*mm,(H-y-h)*mm,w*mm,h*mm,r*mm,stroke=1,fill=1 if fill else 0)
def circle(x,y,r=1.3,stroke=teal,fill=white,w=.28):
 pen(stroke,w,fill)
 cv.circle(x*mm,(H-y)*mm,r*mm,stroke=1,fill=1 if fill else 0)
def cross(x,y,r=1.3,clr=teal):
 circle(x,y,r,clr,white,.24)
 k=r+.85
 line(x-k,y,x+k,y,clr,.14);line(x,y-k,x,y+k,clr,.14)
def triangle(x,y,c=teal):
 pen(c,.10,c);p=cv.beginPath()
 p.moveTo((x-1.3)*mm,(H-y+1.7)*mm);p.lineTo(x*mm,(H-y)*mm);p.lineTo((x+1.3)*mm,(H-y+1.7)*mm);p.close()
 cv.drawPath(p,fill=1)
def section(key,z,x0,y0,col,fill,w=.21):
 o=items[key].slice(z).to_polygons()
 assert len(o)>0
 path=cv.beginPath()
 for part in o:
  if key=='keeper' and 8.4<z<9 and (part[:,0].max()<15 or part[:,0].min()>33):continue
  for i,(x,y) in enumerate(part):
   (path.lineTo if i else path.moveTo)(float(x+x0)*mm,(H-y0+float(y))*mm)
  path.close()
 pen(col,w,fill)
 cv.drawPath(path,stroke=1,fill=1,fillMode=0)
def label(x,y,s,c=teal):
 write(x,y,s,8.75,'cb',c)
def ruler(x,y,vert=False):
 unit=50 if vert else 100
 off=3.25 if vert else 7
 cv.saveState();cv.translate(x*mm,(H-y)*mm)
 if vert:cv.rotate(90)
 pen(ink,.25)
 cv.line(0,0,unit*mm,0)
 for i in range(0,unit+1):
  length=2.45 if i%10==0 else 1.7 if i%5==0 else .85
  cv.line(i*mm,0,i*mm,length*mm)
 cv.setFont('cb',8.1);cv.setFillColor(colour(ink))
 cv.drawCentredString(unit*mm/2,3.65*mm,str(unit)+' mm')
 cv.restoreState()
def head(n,x,y,title):
 circle(x+3.4,y-1.3,3.4,teal,teal,.1)
 write(x+3.4,y-.2,str(n),9.2,'cb',white,'c')
 write(x+9.5,y,title,11,'b',ink,'l',42)
def lines(x,y,txt,sz=9.15,leading=4.5,width=53,col=ink):
 for i,s in enumerate(txt):
  write(x,y+i*leading,s,sz,'r',col,limit=width)
def tick(x,y,f=''):
 rect(x,y-2.6,2.9,2.9,.45,teal,None,.25)
 write(x+4.7,y,f,8.7,'m',ink)
def dimh(x1,x2,y,text,fy=0,col=teal):
 for x in [x1,x2]:
  line(x,fy,x,y+1.6,col,.15)
  line(x-.7,y+.7,x+.7,y-.7,col,.25)
 line(x1,y,x2,y,col,.2)
 write((x1+x2)/2,y-1.1,text,8.5,'cb',col,'c')
def dimv(x,y1,y2,text,fx,col=teal):
 for y in [y1,y2]:
  line(fx,y,x+1.6,y,col,.15)
  line(x-.7,y+.7,x+.7,y-.7,col,.24)
 line(x,y1,x,y2,col,.2)
 write(x+3.5,(y1+y2)/2,text,8.2,'cb',col,'c',vert=True)
# Letter canvas, 100 percent physical scale. Coordinates here use the upper left paper corner.
label(14,16,'THERMITE   /   V5     +     FIT CHECK')
ruler(101,17.5)
write(13.5,29.5,'Check the fit before printing',24,'b')
write(14,37,'Print at actual size (100%). Turn off page scaling. Check both rulers with a metric rule before using this sheet.',9.55,'r',ink,limit=188)
line(14,42,202,42,rule,.26)
write(14,49,'Installed positions',12.5,'b')
write(147,49,'1 : 1    /    mm    /    FRONT',8.6,'cb',light,'r')
# Project native slices. Preserve the exact XY of every service centre.
X=25.5;Y=150.5
ruler(17,130,True)
section('dock',-1.1,X,Y,'#bea572',tint,.22)
section('body',3.5,X,Y,guide,smoke)
section('trayR',6.6,X,Y,guide,ivory)
section('trayR',8.1,X,Y,guide,smoke,.17)
section('cpu',6.6,X,Y,guide,ivory)
section('cpu',8.4,X,Y,guide,smoke,.17)
# Nominal bounding boxes and crosshairs for the removable modules
rect(X+16.5,Y-74,15,44,0,teal,pale,.36)
rect(X+42,Y-73,26,46,2,teal,pale,.36)
rect(X+79,Y-74,24,48,3,teal,pale,.36)
for xx in [45.5,64.5]:
 for yy in [31,69]:cross(X+xx,Y-yy)
for xx in [83,99]:cross(X+xx,Y-35.4,1.3)
for xx,yy,name,dim in [(24,52,'Rd-03D_V2','15 x 44'),(55,50,'5A','26 x 46'),(91,50,'Plus2','24 x 48')]:
 x=X+xx; y=Y-yy
 write(x,y-.5,name,7.2 if xx==24 else 9,'b',teal,'c')
 write(x,y+4,dim,8.2,'cb',teal,'c')
for i,xx in enumerate([24,55,91],1):
 circle(X+xx,Y-83.2,3.4,teal,teal,.1)
 write(X+xx,Y-82.1,str(i),9.2,'cb',white,'c')
for xx,yy,w,h,r in [(24,30,10.2,5.2,.32),(91,26,12,6.8,.5)]:
 x=X+xx;y=Y-yy
 rect(x-w/2,y,w,h,r,teal,white,.2)
 write(x,y+h*.5+.78,'%g'%w,6.8,'cb',teal,'c')
 line(x,y+h+.55,x,y+11.5,teal,.36)
 triangle(x,y+12)
write(X+58,Y-6,'PORTS DOWN',8,'cb',light,'c')
# Check sequence
tx=155
head(1,tx,58.5,'Rd-03D_V2')
lines(tx,65,['Match the bare PCB to the','15 x 44 outline. The active','face points toward the wall.','Plug width shown in mm.'],8.95,4.25,47)
head(2,tx,90,'Carrier')
lines(tx,96.5,['Match the 26 x 46 board.','The four 2.6 mm holes form','a 19 x 38 pattern. Check both','lead paths before soldering.'],8.95,4.25,47)
head(3,tx,121.5,'StickC-Plus2')
lines(tx,128,['Compare the complete unit','with the 24 x 48 outline and','3 mm corner radius. Check','port and button access on','the loose sled.'],8.95,4.25,47)
line(14,160,202,160,rule,.26)
# Zoom-free comparative contact maps, both at paper scale
write(14,169,'Radar contact areas',11.8,'b')
write(81,169,'Controller back',11.8,'b')
write(146,169,'Measured values',11.8,'b')
line(76,166,76,247,rule,.18)
line(140,166,140,247,rule,.18)
xx=43.5;yy=224.9
ox=xx-24;oy=yy+25
section('trayR',6.5,ox,oy,guide,ivory,.23)
section('keeper',10.1,ox,oy,guide,smoke,.22)
section('keeper',8.3,ox,oy,teal,white,.28)
rect(xx-7.5,oy-74,15,44,0,teal,pale,.3)
section('keeper',8.73,ox,oy,ochre,amber,.22)
# Exact insert and case screw row placement. These are alternative rows, never interchangeable.
cx=105.5;cy=223.2
rect(cx-12,cy-48,24,48,3,teal,pale,.32)
write(cx,cy-39,'BACK',9.2,'cb',teal,'c')
for ax in [cx-8,cx+8]:
 cross(ax,cy-9.4)
 circle(ax,cy-4.5,1.4,ochre,tint,.2)
 for sign in [-1,1]:
  line(ax-.74,cy-4.5-.74*sign,ax+.74,cy-4.5+.74*sign,ochre,.3)
dimh(cx-8,cx+8,cy-22,'16',cy-11.65)
dimv(cx+18.5,cy-9.4,cy,'9.4',cx+10.15)
write(cx,cy-1.55,'PORT',7.6,'cb',teal,'c')
lines(14,232.5,['Seat all four rings in their recesses.','The three amber pads must touch','bare substrate only. Check both faces.'],8.85,4.4,59)
lines(81,232.5,['Use the upper pair of inserts.','Leave the two lower case screws','in place. Never drill the Stick.'],8.85,4.4,56)
for i,s in enumerate(['Radar thickness','Insert pitch','Usable thread depth','Plug width (radar)','Plug width (Stick)']):
 top=177+i*11.6
 write(146,top,s,8.8,'m',ink)
 line(146,top+5.5,191,top+5.5,guide,.22)
 write(194,top+5.5,'mm',8.4,'cb',light)
tick(146,238,'Both scale bars verified')
tick(146,244,'Power disconnected')
line(14,251,202,251,rule,.26)
write(14,257.5,'Nominal geometry only. Check clearances and screw depth on plate 1 before assembling.',9.15,'m',ink,limit=188)
write(14,264,'Use calipers for final dimensions. This sheet is for comparison only. Do not drill through it.',8.75,'r',light,limit=169)
write(202,264,'01 / 01',8.35,'cb',teal,'r')
cv.showPage();cv.save()
