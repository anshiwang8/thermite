from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
import json,math
root=Path(__file__).resolve().parent
out=root.parent/'outputs'/'Thermite-V4'
E=out/'Electronics'
def save(name,value):(E/name).write_text(value,encoding='utf-8')
def uid(s):return str(uuid5(NAMESPACE_URL,'thermite/v4/'+s))
def iden(s):return '(uuid "'+uid(s)+'")'
def f(a):return f'{a:.5f}'.rstrip('0').rstrip('.') or '0'
def xy(x,y):return f(x)+' '+f(y)
def fx(size=1.27,b=False,just='',hide=False):return '(effects (font (size '+xy(size,size)+')'+(' (bold yes)' if b else '')+')'+(' (justify '+just+')' if just else '')+(' (hide yes)' if hide else '')+')'
def prop(n,s,x=0,y=0,h=True,size=1.27):return f'(property "{n}" "{s}" (at {xy(x,y)} 0) {fx(size,hide=h)})'
rootid=uid('root')
pro=json.loads((root/'template.json').read_text())
pro['meta']['filename']='Thermite.kicad_pro';pro['sheets']=[[rootid,"Root"]]
pro['board']['design_settings']['rules'].update(min_clearance=.2,min_hole_clearance=.2)
pro['net_settings']['classes'][0].update(clearance=.2,track_width=.3)
save('Thermite.kicad_pro',json.dumps(pro,indent=2))
for k,p in [('sym','kicad_sym'),('fp','pretty')]:
 save(k+'-lib-table',f'({k}_lib_table (version 7) (lib (name "Thermite")(type "KiCad")(uri "$'+'{KIPRJMOD}/Thermite.'+p+'")(options "")(descr "Thermite interface")))')
data='https://docs.ai-thinker.com/en/Rd-03D_V2/index.html'
V,G,W,T,R='5V','GND','3V3','RAD_TX','RAD_RX'
nets=[None,V,G,W,T,R,'IO32_RX','IO33_TX','unconnected-(U1-NC-Pad4)']
parts={}
def add(r,k,value,fp,x,y,n,desc,ds=''):parts[r]=(k,value,fp,x,y,n,desc,ds)
add('J1','StickPlus2','StickC-Plus2','K016_P2_Harness',37.5,21,[V,G,'IO32_RX','IO33_TX'],'K016-P2 module with integral 200 mAh battery, charger, 5 V boost and Wi-Fi. Pin numbers refer to carrier pads.','https://docs.m5stack.com/en/core/StickC-Plus2')
add('J2','Module','Rd-03D_V2','Module_4',46.5,21,[V,G,T,R],'Sensor harness. Check plug orientation',data)
add('D2','ESD','PESD5V0S1BA','SOD323',36.9,28,[V,G],'Bidirectional transient suppressor','https://assets.nexperia.com/documents/data-sheet/PESD5V0S1BA.pdf')
add('U1','Reg','AP2112K-3.3','SOT23_5',21,24,[V,G,V,nets[8],W],'AP2112K-3.3TRG1 regulator for pull-ups','https://www.diodes.com/assets/Datasheets/AP2112.pdf')
for i,(x,y,n,val) in enumerate([(42,19.75,['IO32_RX',T],'47R'),(42,17.25,['IO33_TX',R],'47R'),(33,13.5,[W,T],'10k'),(33,10.3,[W,R],'10k')],1):add('R'+str(i),'R',val,'R0805',x,y,n,'0805 chip resistor, 1 percent')
for i,(x,y,n,val) in enumerate([(45.5,27.8,[V,G],'100nF'),(40.95,27.8,[V,G],'10uF'),(18.6,28.1,[V,G],'1uF'),(24.5,28.1,[W,G],'1uF'),(29.9,27.7,[V,G],'22uF')],1):add('C'+str(i),'C',val,'C1206' if i in (2,5) else 'C0805',x,y,n,'Ceramic X7R, 10 V minimum')
for i,(x,y) in enumerate([(15,33),(45,33),(15,9),(45,9)],1):add('H'+str(i),'Hole','M2','Mount_M2',x,y,[],'Non-plated mounting hole, 2.4 mm')
u=1.27
def S(a,b):return xy(a*u,b*u)
stroke='(stroke (width 0.254) (type solid))'
def poly(pts):return '(polyline (pts '+' '.join('(xy '+S(*v)+')' for v in pts)+') '+stroke+' (fill (type none)))'
def box(w,h):return f'(rectangle (start {S(-w,h)}) (end {S(w,-h)}) {stroke} (fill (type none)))'
def circ(r):return f'(circle (center 0 0) (radius {f(r*u)}) {stroke} (fill (type none)))'
def pin(num,name,x,y,a,kind='passive',length=2):return f'(pin {kind} line (at {S(x,y)} {a}) (length {f(length*u)}) (name "{name}" {fx(1.04)}) (number "{num}" {fx(1)}))'
sym={}
for r,(k,val,fp,x,y,n,desc,ds) in parts.items():
 if k in sym:continue
 art='';pins=''
 if k=='Hole':art=circ(1.85)+circ(.95)
 elif k in ('StickPlus2','Module'):
  art=box(7,7)
  for i,nm in enumerate((['+5V OUT','GND','G32 RX','G33 TX'] if k=='StickPlus2' else ['+5V','GND','TX','RX'])):
   pins+=pin(i+1,nm,9 if k=='StickPlus2' else -9,5-i*3,180 if k=='StickPlus2' else 0,(['power_out','power_out','input','output'] if k=='StickPlus2' else ['power_in','power_in','output','input'])[i])
 elif k=='Reg':
  art=box(8,7)
  for args in [(1,'IN',-10,4,0,'power_in'),(2,'GND',0,-9,90,'power_in'),(3,'EN',-10,-2,0,'input'),(4,'NC',10,-2,180,'no_connect'),(5,'OUT',10,4,180,'power_out')]:pins+=pin(*args)
 elif k=='C':
  art=poly([(-2,.5),(2,.5)])+poly([(-2,-.5),(2,-.5)])
  pins=pin(1,'~',0,3,270,length=2.5)+pin(2,'~',0,-3,90,length=2.5)
 elif k=='R':art=box(2.5,1);pins=pin(1,'~',-5,0,0,length=2.5)+pin(2,'~',5,0,180,length=2.5)
 elif k=='LED':
  art=poly([(-1.5,1.7),(-1.5,-1.7),(1.5,0),(-1.5,1.7)])+poly([(1.5,1.7),(1.5,-1.7)])
  for z in [-.7,.7]:art+=poly([(z,2),(z+1.4,3.4),(z+.7,3.4),(z+1.4,3.4),(z+1.4,2.7)])
  pins=pin(1,'K',4,0,180,length=2.5)+pin(2,'A',-4,0,0,length=2.5)
 elif k=='ESD':
  art=poly([(-1.5,2),(1.5,2),(-1.5,-2),(1.5,-2),(-1.5,2)])+poly([(-2,-.5),(-1.5,0),(1.5,0),(2,.5)])
  pins=pin(1,'~',0,4,270)+pin(2,'~',0,-4,90)
 head='(pin_names (offset 1.016)'+(' hide' if k not in ('StickPlus2','Module','Reg') else '')+') (exclude_from_sim no) (in_bom yes) (on_board yes)'
 sym[k]=head+prop('Reference',r[0],0,12,False)+prop('Value',k,0,9,False)+prop('Footprint','Thermite:'+fp)+prop('Datasheet',ds)+prop('Description',desc)+f'(symbol "{k}_0_1" {art})'+(f'(symbol "{k}_1_1" {pins})' if pins else '')
def lib(p):return '\n'.join(f'(symbol "{p}{k}" {body})' for k,body in sym.items())
save('Thermite.kicad_sym','(kicad_symbol_lib (version 20231120) (generator "Thermite")\n'+lib('')+'\n)')
sch=[f'(kicad_sch (version 20231120) (generator "Thermite") (uuid "{rootid}") (paper "A4") (title_block (title "Thermite   /   Battery-powered radar") (date "2026-12-11") (rev "4A") (company "StickC-Plus2  /  Wi-Fi   /   3.3 V UART   /   38 x 30 mm")) (lib_symbols '+lib('Thermite:')+')']
def use(r,x,y,side=0):
 k,val,fp,_,_,n,desc,ds=parts[r]
 yy={'StickPlus2':12,'Module':12,'Reg':12,'C':5,'R':5,'ESD':6,'Hole':5,'LED':7}[k]
 if side:fields=prop('Reference',r,(x+side)*u,(y-1.7)*u,False)+prop('Value',val,(x+side)*u,(y+1)*u,False)
 else:fields=prop('Reference',r,x*u,(y-yy)*u,False,1.5)+prop('Value',val,x*u,(y-yy+2.35)*u,False)
 fields+=prop('Footprint','Thermite:'+fp)+prop('Datasheet',ds)+prop('Description',desc)
 pp=''.join(f'(pin "{i+1}" {iden(r+"pin"+str(i))})' for i in range(len(n)))
 sch.append(f'(symbol (lib_id "Thermite:{k}") (at {S(x,y)} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if k=="Hole" else "yes"}) (on_board yes) (dnp no) {iden(r)} {fields} {pp} (instances (project "Thermite" (path "/{rootid}" (reference "{r}") (unit 1)))))')
def mark():return iden('sch'+str(len(sch)))
def wire(*pts):
 for p,q in zip(pts,pts[1:]):sch.append(f'(wire (pts (xy {S(*p)}) (xy {S(*q)})) (stroke (width 0) (type solid)) {mark()})')
def label(name,x,y,right=False):
 a=180 if right else 0
 sch.append(f'(label "{name}" (at {S(x,y)} {a}) {fx(1.27,False,"right bottom" if right else "left bottom")} {mark()})')
def dot(x,y):sch.append(f'(junction (at {S(x,y)}) (diameter 0) (color 0 0 0 0) {mark()})')
def txt(msg,x,y,h=1.45,b=False):sch.append(f'(text "{msg}" (exclude_from_sim no) (at {S(x,y)} 0) {fx(h,b,"left")} {mark()})')
def line(x,y,x1,y1):sch.append(f'(polyline (pts (xy {S(x,y)}) (xy {S(x1,y1)})) {stroke} (fill (type none)) {mark()})')
txt('THERMITE    /    04',16,14,2.8,True);txt('Rechargeable wireless carrier',91,14,2.05,True);line(16,19,216,19)
txt('01    SERIAL INTERFACE',16,25,1.75,True);txt('3.3 V logic     /     J1 numbers are carrier pads, see wire colors below',87,25)
use('J1',28,47);use('J2',201,47)
for x,dx in [(37,12),(192,-12)]:
 for y,n in [(42,V),(45,G)]:wire((x,y),(x+dx,y));label(n,x+dx,y,dx<0)
for i,(y,net) in enumerate([(48,T),(61,R)]):
 use(f'R{i+1}',85,y)
 a=48+i*3
 wire((37,a),(60,a))
 if i:wire((60,a),(60,y))
 wire((60,y),(80,y));label('IO32_RX' if not i else 'IO33_TX',65,y)
 x=111+i*26;wire((90,y),(x,y),(170,y));dot(x,y)
 if i:wire((170,y),(170,a))
 wire((170,a),(192,a));label(net,149,y)
 use(f'R{i+3}',x-5,37);wire((x,37),(x,y));wire((x-10,37),(x-17,37));label(W,x-17,37)
txt('200 mAh  +  Wi-Fi',19,59);txt('Module harness',193,59)
line(16,69,216,69)
txt('02    PULL-UP SUPPLY',16,75,1.75,True);txt('03    INPUT AND BYPASS',126,75,1.75,True)
use('U1',66,97);use('C3',30,102,5.5);use('C4',98,102,5.5)
wire((20,93),(30,93),(47,93),(56,93));label(V,20,93);dot(30,93);dot(47,93);wire((47,93),(47,99),(56,99));wire((30,93),(30,99));wire((76,93),(98,93),(109,93));dot(98,93);label(W,109,93);wire((98,93),(98,99));wire((30,105),(30,112),(66,112),(98,112),(98,105));wire((66,106),(66,112));dot(66,112);label(G,66,112)
sch.append(f'(no_connect (at {S(76,99)}) {mark()})')
use('D2',135,101,8.6);use('C1',158,101,6);use('C2',178,101,6);use('C5',198,101,6)
for y,n in [(89,V),(112,G)]:
 wire((135,y),(158,y),(178,y),(198,y));dot(158,y);dot(178,y);label(n,149,y)
 for x,pitch in [(135,4),(158,3),(178,3),(198,3)]:wire((x,y),(x,101+(-pitch if y==89 else pitch)))
line(16,118,216,118);line(117,73,117,116)
txt('04    CONTROLLER    /    K016-P2',16,124,1.75,True)
txt('USB-C charge    /    onboard 5 V boost    /    Wi-Fi AP',16,130)
txt('J1.1  Red    +5 V                 J1.2  Black    Ground',16,136)
txt('J1.3  Yellow    G32 RX      J1.4  White    G33 TX',16,142)
txt('05    M2 MOUNTS',100,124,1.75,True)
for i in range(4):use('H'+str(1+i),106+8*i,138)
txt('Hole pitch    30 x 24 mm',100,145)
txt('Single source only. Unplug HY2.0 before charging.',152,123,1.18)
txt('J2 pins    1   5V      2   GND      3   TX      4   RX',152,128.5,1.18)
sch.append('(sheet_instances (path "/" (page "1"))))')
save('Thermite.kicad_sch','\n'.join(sch))

def pt(x,y):return xy(120+x,126-y)
pcb=[(root/'template.pcb').read_text().split('(net 0')[0].replace('IndicatorLayout','Thermite').replace('5 V power indicator','Thermite interface').replace('LED enclosure   /   40 x 24 mm','Rd-03D V2   /   38 x 30 mm').replace('128 117','131 120').replace('rev "A"','rev "4A"')]
def nm(n):return '/'+n if n!=nets[-1] else n
pcb.extend(f'(net {i} "{nm(n) if n else ""}")' for i,n in enumerate(nets))
def pid():return iden('pcb'+str(len(pcb)))
def gr(a,b,w=.15,layer='F.SilkS'):pcb.append(f'(gr_line (start {pt(*a)}) (end {pt(*b)}) (stroke (width {w}) (type solid)) (layer "{layer}") {pid()})')
def arc(a,m,b):pcb.append(f'(gr_arc (start {pt(*a)}) (mid {pt(*m)}) (end {pt(*b)}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") {pid()})')
def silk(t,x,y,h=.82,w=.135,back=False):
 layer='B.SilkS' if back else 'F.SilkS'
 pcb.append(f'(gr_text "{t}" (at {pt(x,y)} 0) (layer "{layer}") {pid()} (effects (font (size {h} {h}) (thickness {w})) '+('(justify mirror)' if back else '')+'))')
for a,b in [((13,36),(47,36)),((13,6),(47,6)),((11,8),(11,34)),((49,8),(49,34))]:gr(a,b,.05,'Edge.Cuts')
for ix in [-1,1]:
 for iy in [-1,1]:
  a,b=30+ix*17,21+iy*13
  arc((a,b+2*iy),(a+ix*math.sqrt(2),b+iy*math.sqrt(2)),(a+2*ix,b))
models={'SOT23_5':'Package_TO_SOT_SMD.3dshapes/SOT-23-5','SOD323':'Diode_SMD.3dshapes/D_SOD-323','C1206':'Capacitor_SMD.3dshapes/C_1206_3216Metric','C0805':'Capacitor_SMD.3dshapes/C_0805_2012Metric','R0805':'Resistor_SMD.3dshapes/R_0805_2012Metric'}
def model(file,x=0,y=0,z=0):return f'(model "{file}.step" (offset (xyz {x} {y} {z})) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'
offsets={'U1':(0,-2.65),'D1':(0,-3.95),'R5':(0,1.65),'J1':(-.75,-6.1),'J2':(0,-6.1),'R1':(0,1.55),'R2':(0,-1.55),'R3':(-3.6,0),'R4':(-3.6,0)}
pos={}
for r,(k,val,fp,x,y,n,desc,ds) in parts.items():
 def make(isLib):
  rd=r if not isLib else 'REF**'
  name=fp if isLib else 'Thermite:'+fp
  intro='(version 20240108) (generator "Thermite")' if isLib else ''
  location='' if isLib else f'{iden("foot"+r)} (at {pt(x,y)})'
  ele=[f'(footprint "{name}" {intro} (layer "F.Cu") {location} (descr "{desc}")']
  def ii():return iden(('lib'+fp if isLib else 'fp'+r)+str(len(ele)))
  ox,oy=offsets.get(r,(0,1.7))
  if isLib:ox,oy=0,7
  for propname,propval,layer,hide,where in [('Reference',rd,'F.SilkS',k=='Hole',xy(ox,-oy)),('Value',fp if isLib else val,'F.Fab',True,'0 0'),('Description',desc,'F.Fab',True,'0 0'),('Datasheet',ds,'F.Fab',True,'0 0')]:
   ele.append(f'(property "{propname}" "{propval}" (at {where} 0) (layer "{layer}") {ii()} {"(hide yes)" if hide else ""} (effects (font (size 0.82 0.82) (thickness 0.14))))')
  if not isLib:ele.append(f'(path "/{uid(r)}") (sheetname "/") (sheetfile "Thermite.kicad_sch")')
  kind='through_hole' if k in ['LED','StickPlus2','Module'] else ('exclude_from_bom exclude_from_pos_files' if k=='Hole' else 'smd')
  ele.append(f'(attr {kind})')
  def ring(radius,layer='F.CrtYd',width=.05):ele.append(f'(fp_circle (center 0 0) (end {radius} 0) (stroke (width {width}) (type solid)) (fill none) (layer "{layer}") {ii()})')
  def rect(a,b,layer='F.CrtYd',width=.05):ele.append(f'(fp_rect (start {xy(-a,-b)}) (end {xy(a,b)}) (stroke (width {width}) (type solid)) (fill none) (layer "{layer}") {ii()})')
  def pad(num,a,b,sx,sy,hole=None,shape='roundrect'):
   kind=('np_thru_hole' if not num else 'thru_hole') if hole else 'smd'
   lay='"*.Cu" "*.Mask"' if hole else '"F.Cu" "F.Paste" "F.Mask"'
   extra='(drill '+f(hole)+')' if hole else '(roundrect_rratio 0.18)'
   if num and not isLib:
    net=n[num-1];extra+=f' (net {nets.index(net)} "{nm(net)}")';pos[r+str(num)]=(x+a,y+b)
   ele.append(f'(pad "{num or ""}" {kind} {shape} (at {xy(a,-b)}) (size {sx} {sy}) {extra} (layers {lay}) {ii()})')
  if k=='Hole':
   pad(None,0,0,2.4,2.4,2.4,'circle');ring(2.55);ring(2.22,'F.SilkS',.16)
  elif k in ('StickPlus2','Module'):
   rect(1.27,5);rect(1.18,4.93,'F.SilkS',.14)
   for i in range(4):pad(i+1,0,3.75-2.5*i,1.85,1.85,1,'circle' if i else 'rect')
   if k=='StickPlus2':ele.append(model('$'+'{KIPRJMOD}/Models/StickC-Plus2',-9.5,0,9.605))
   if k=='Module':ele.append(model('$'+'{KIPRJMOD}/Models/Rd-03D_V2',-19,0,-6.995))
  elif k=='LED':
   ring(3.2);ring(3,'F.SilkS',.15);pad(1,-1.27,0,1.85,1.85,1,'rect');pad(2,1.27,0,1.85,1.85,1,'circle')
   ele.append(model('$'+'{KIPRJMOD}/Models/Red-5mm'))
  elif k=='Reg':
   rect(2.05,1.75);rect(.77,1.45,'F.Fab',.1)
   for i,(a,b) in enumerate([(-1,1),(-1,0),(-1,-1),(1,-1),(1,1)]):pad(i+1,a*1.1375,b*.95,1.325,.6)
  else:
   a,l,w={'R0805':(.9125,1.025,1.4),'C0805':(.95,1,1.45),'C1206':(1.475,1.15,1.8),'SOD323':(1.05,.95,1)}[fp]
   rect(a+l/2+.21,w/2+.24);rect(a,w/2-.07,'F.Fab',.1)
   for i in [1,2]:pad(i,a*(-1 if i==1 else 1),0,l,w)
  if fp in models:ele.append(model('$'+'{KICAD10_3DMODEL_DIR}/'+models[fp]))
  return '\n'.join(ele)+')'
 save('Thermite.pretty/'+fp+'.kicad_mod',make(True))
 pcb.append(make(False))
def track(net,*points,width=.3,layer='F.Cu'):
 ps=[pos[p] if isinstance(p,str) else p for p in points]
 for a,b in zip(ps,ps[1:]):
  if a!=b:pcb.append(f'(segment (start {pt(*a)}) (end {pt(*b)}) (width {width}) (layer "{layer}") (net {nets.index(net)}) {pid()})')
def via(n,x,y):
 pcb.append(f'(via (at {pt(x,y)}) (size 0.7) (drill 0.3) (layers "F.Cu" "B.Cu") (net {nets.index(n)}) {pid()})')
def ground(p,x,y):track(G,p,(x,y),width=.38);via(G,x,y)
track(V,'J11','J21',width=.66)
for p in ['C11','C21','D21']:
 x,y=pos[p];track(V,p,(x,24.75),width=.52)
# D2 to rail with a dogleg
track(V,'J11',(35.2,24.75),(34.2,25.75),(34.2,29.6),(33,30.8),(18.9,30.8),(17.65,29.55),'C31',width=.46)
track(V,'C31',(17.65,25.75),(18.45,24.95),'U11',width=.38)
track(V,'U11',(18,24.95),(17.05,24),(18,23.05),'U13')
track(V,'C51',(28.425,30.8),width=.45);ground('C52',31.375,26.05)
track(W,'U15',(23.55,24.95),'C41')
track(W,(23.55,24.95),(25.1,23.4),(25.1,17.5),(29.1,13.5),'R31','R41')
track('IO32_RX','J13','R11');track('IO33_TX','J14','R21')
track(T,'R12','J23');track(R,'R22','J24')
track(T,'J23',(47.25,19.75),(48.15,18.85),(48.15,15.4),(46.25,13.5),'R32')
track(R,'R22',(42.9125,16.1),(41.95,15.1375),(38.915,15.1375),(37.9,14.5))
via(R,37.9,14.5);via(R,35.5,12.1)
track(R,(37.9,14.5),(35.5,12.1),layer='B.Cu');track(R,(35.5,12.1),(35.5,11.3),(34.5,10.3),'R42')
for p,x,y in [('D22',37.95,29.25),('C12',46.45,29.1),('C22',42.425,29.2),('C32',19.55,26.8),('C42',25.45,26.8),('U12',20.98,24)]:ground(p,x,y)
pcb.append(f'(zone (net 2) (net_name "/GND") (layer "B.Cu") {pid()} (hatch edge 0.5) (connect_pads yes (clearance 0.28)) (min_thickness 0.25) (fill yes (thermal_gap 0.35) (thermal_bridge_width 0.4)) (polygon (pts (xy 130 89) (xy 170 89) (xy 170 121) (xy 130 121))))')
for y,s in zip([24.75,22.25,19.75,17.25],['5V','G','RX','TX']):silk(s,34.9,y)
for y,s in zip([24.75,22.25,19.75,17.25],['5V','G','TX','RX']):silk(s,44.3,y,.8,.12)
silk('G32 / G33',29.6,21,.85,.14)
silk('THERMITE',25.1,33.2,1.55,.28);silk('REV 4A',36.5,33.2,1.05,.18)
silk('M5  /  WIFI',19.3,17,1,.17);silk('3V3 LOGIC',19.3,14.6,.92)
silk('RD-03D V2',23.5,9.3,.96,.16)
silk('WALL SIDE   /   04',29.5,9.6,1.15,.22,True)
gr((19.5,26.25),(20.25,26.25),.3)
gr((19,31.4),(41,31.4),.19);gr((13.2,19),(25,19),.2);gr((13.2,12.8),(25,12.8),.2)
gr((19,7.7),(40.6,7.7),.18)
pcb.append(')')
save('Thermite.kicad_pcb','\n'.join(pcb))

