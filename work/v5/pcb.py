from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
import json,math
root=Path(__file__).resolve().parent
out=root.parent.parent/'outputs'/'Thermite-V5'
E=out/'Electronics'
def save(name,value):(E/name).write_text(value,encoding='utf-8')
def uid(s):return str(uuid5(NAMESPACE_URL,'thermite/v5/'+s))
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
B='5V_IN'
V,G,W,T,R='5V_RAD','GND','3V3','RAD_TX','RAD_RX'
nets=[None,V,G,W,T,R,'IO32_RX','IO33_TX',B,'unconnected-(U1-NC-Pad4)']
parts={}
def add(r,k,value,fp,x,y,n,desc,ds=''):parts[r]=(k,value,fp,x,y,n,desc,ds)
add('J1','StickPlus2','StickC-Plus2','K016_P2_Harness',23,15,[B,G,'IO32_RX','IO33_TX'],'K016-P2 module with integral 200 mAh battery, charger, 5 V boost and Wi-Fi. Pin numbers refer to carrier pads.','https://docs.m5stack.com/en/core/StickC-Plus2')
add('J2','Module','Rd-03D_V2','Module_4',3,15,[V,G,T,R],'Sensor harness. Check plug orientation',data)
add('D2','ESD','PESD5V0S1BA','SOD323',22,23,[B,G],'Bidirectional transient suppressor','https://assets.nexperia.com/documents/data-sheet/PESD5V0S1BA.pdf')
add('U1','Reg','AP2112K-3.3','SOT23_5',9.4,30,[V,G,V,nets[9],W],'AP2112K-3.3TRG1 regulator for pull-ups','https://www.diodes.com/assets/Datasheets/AP2112.pdf')
for i,(x,y,n,val) in enumerate([(13,13.75,[T,'IO32_RX'],'47R'),(13,11.25,[R,'IO33_TX'],'47R'),(9,8,[T,W],'10k'),(9,4.7,[R,W],'10k'),(13,18.75,[V,B],'0R')],1):add('R'+str(i),'R',val,'R0805',x,y,n,'0805 chip resistor. R5 is a removable power link.')
for i,(x,y,n,val) in enumerate([(3.7,23,[V,G],'100nF'),(9.6,23,[V,G],'10uF'),(4.3,30.95,[V,G],'1uF'),(14.8,30.95,[W,G],'1uF'),(16.2,23,[B,G],'22uF')],1):add('C'+str(i),'C',val,'C1206' if i in (2,5) else 'C0805',x,y,n,'Ceramic X7R, 10 V minimum')
for i,(x,y) in enumerate([(3.5,42),(22.5,42),(3.5,4),(22.5,4)],1):add('H'+str(i),'Hole','M2','Mount_M2',x,y,[],'Non-plated mounting hole, 2.6 mm')
for i,(x,y,net) in enumerate([(20.95,29,B),(3.35,35.5,V),(13.85,35.5,W),(20.95,35.5,G),(17.5,13.75,'IO32_RX'),(17.5,11.25,'IO33_TX')],1):add('TP'+str(i),'Probe','Probe','Probe_1p4',x,y,[net],'Bare copper test pad. No paste.')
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
 if k=='Probe':
  art=circ(.82)
  pins=pin(1,'~',0,-3,90,length=2.18)
 elif k=='Hole':art=circ(1.85)+circ(.95)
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
 elif k=='R':art=box(2.5,1);pins=pin(2,'~',-5,0,0,length=2.5)+pin(1,'~',5,0,180,length=2.5)
 elif k=='LED':
  art=poly([(-1.5,1.7),(-1.5,-1.7),(1.5,0),(-1.5,1.7)])+poly([(1.5,1.7),(1.5,-1.7)])
  for z in [-.7,.7]:art+=poly([(z,2),(z+1.4,3.4),(z+.7,3.4),(z+1.4,3.4),(z+1.4,2.7)])
  pins=pin(1,'K',4,0,180,length=2.5)+pin(2,'A',-4,0,0,length=2.5)
 elif k=='ESD':
  art=poly([(-1.5,2),(1.5,2),(-1.5,-2),(1.5,-2),(-1.5,2)])+poly([(-2,-.5),(-1.5,0),(1.5,0),(2,.5)])
  pins=pin(1,'~',0,4,270)+pin(2,'~',0,-4,90)
 head='(pin_names (offset 1.016)'+(' hide' if k not in ('StickPlus2','Module','Reg') else '')+') (exclude_from_sim no) (in_bom yes) (on_board yes)'
 sym[k]=head+prop('Reference','TP' if k=='Probe' else r[0],0,12,False)+prop('Value',k,0,9,False)+prop('Footprint','Thermite:'+fp)+prop('Datasheet',ds)+prop('Description',desc)+f'(symbol "{k}_0_1" {art})'+(f'(symbol "{k}_1_1" {pins})' if pins else '')
sym['FeedFlag']='(power) (pin_numbers hide) (pin_names (offset 0) hide) (exclude_from_sim yes) (in_bom no) (on_board no) '+prop('Reference','#FLG')+prop('Value','PWR_FLAG')+prop('Footprint','')+prop('Datasheet','')+f'(symbol "FeedFlag_0_1" {poly([(0,0),(0,1),(-1,1.7),(0,2.4),(1,1.7),(0,1)])})(symbol "FeedFlag_1_1" {pin(1,"pwr",0,0,90,"power_out",length=0)})'
def lib(p):return '\n'.join(f'(symbol "{p}{k}" {body})' for k,body in sym.items())
save('Thermite.kicad_sym','(kicad_symbol_lib (version 20231120) (generator "Thermite")\n'+lib('')+'\n)')
sch=[f'(kicad_sch (version 20231120) (generator "Thermite") (uuid "{rootid}") (paper "A4") (title_block (title "Thermite   /   Battery-powered radar") (date "2026-12-12") (rev "5A") (company "StickC-Plus2  /  Wi-Fi   /   3.3 V UART   /   26 x 46 mm")) (lib_symbols '+lib('Thermite:')+')']
def use(r,x,y,side=0):
 k,val,fp,_,_,n,desc,ds=parts[r]
 yy={'StickPlus2':12,'Module':12,'Reg':12,'C':5,'R':5,'ESD':6,'Hole':5,'Probe':5,'LED':7}[k]
 if side:fields=prop('Reference',r,(x+side)*u,(y-1.7)*u,False)+prop('Value',val,(x+side)*u,(y+1)*u,False)
 else:fields=prop('Reference',r,x*u,(y-yy)*u,False,1.5)+prop('Value',val,x*u,(y-yy+2.35)*u,k=='Probe')
 fields+=prop('Footprint','Thermite:'+fp)+prop('Datasheet',ds)+prop('Description',desc)
 pp=''.join(f'(pin "{i+1}" {iden(r+"pin"+str(i))})' for i in range(len(n)))
 sch.append(f'(symbol (lib_id "Thermite:{k}") (at {S(x,y)} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if k in ("Hole","Probe") else "yes"}) (on_board yes) (dnp no) {iden(r)} {fields} {pp} (instances (project "Thermite" (path "/{rootid}" (reference "{r}") (unit 1)))))')
def flag(x,y):
 fields=prop('Reference','#FLG01',x*u,y*u)+prop('Value','PWR_FLAG',x*u,(y-4.5)*u,False,1.04)+prop('Footprint','')+prop('Datasheet','')
 sch.append(f'(symbol (lib_id "Thermite:FeedFlag") (at {S(x,y)} 0) (unit 1) (exclude_from_sim yes) (in_bom no) (on_board no) (dnp no) {iden("flag")} {fields} (pin "1" {iden("flag1")}) (instances (project "Thermite" (path "/{rootid}" (reference "#FLG01") (unit 1)))))')
def mark():return iden('sch'+str(len(sch)))
def wire(*pts):
 for p,q in zip(pts,pts[1:]):sch.append(f'(wire (pts (xy {S(*p)}) (xy {S(*q)})) (stroke (width 0) (type solid)) {mark()})')
def label(name,x,y,right=False):
 a=180 if right else 0
 sch.append(f'(label "{name}" (at {S(x,y)} {a}) {fx(1.27,False,"right bottom" if right else "left bottom")} {mark()})')
def dot(x,y):sch.append(f'(junction (at {S(x,y)}) (diameter 0) (color 0 0 0 0) {mark()})')
def txt(msg,x,y,h=1.45,b=False):sch.append(f'(text "{msg}" (exclude_from_sim no) (at {S(x,y)} 0) {fx(h,b,"left")} {mark()})')
def line(x,y,x1,y1):sch.append(f'(polyline (pts (xy {S(x,y)}) (xy {S(x1,y1)})) {stroke} (fill (type none)) {mark()})')
txt('THERMITE    /    05',16,14,2.8,True);txt('Rechargeable wireless carrier',91,14,2.05,True);line(16,19,216,19)
txt('01    SERIAL INTERFACE',16,25,1.75,True);txt('3.3 V logic     /     J1 numbers are carrier pads, see wire colors below',87,25)
use('J1',28,47);use('J2',201,47)
for x,dx in [(37,12),(192,-12)]:
 for y,n in [(42,B if x==37 else V),(45,G)]:wire((x,y),(x+dx,y));label(n,x+dx,y,dx<0)
for i,(y,net) in enumerate([(48,T),(61,R)]):
 use(f'R{i+1}',85,y)
 a=48+i*3
 wire((37,a),(60,a))
 if i:wire((60,a),(60,y))
 wire((60,y),(76,y),(80,y));dot(76,y);use("TP"+str(5+i),76,y-3*2);wire((76,y-3),(76,y));label('IO32_RX' if not i else 'IO33_TX',65,y)
 x=111+i*26;wire((90,y),(x,y),(170,y));dot(x,y)
 if i:wire((170,y),(170,a))
 wire((170,a),(192,a));label(net,149,y)
 use(f'R{i+3}',x-5,37);wire((x,37),(x,y));wire((x-10,37),(x-17,37));label(W,x-17,37)
txt('200 mAh  +  Wi-Fi',19,59);txt('Module harness',193,59)
line(16,69,216,69)
txt('02    PULL-UP SUPPLY',16,75,1.75,True);txt('03    INPUT AND BYPASS',126,75,1.75,True)
use('U1',66,97);use('C3',30,102,5.5);use('C4',98,102,5.5)
wire((20,93),(30,93),(47,93),(56,93));label(V,20,93);dot(30,93);dot(47,93);wire((47,93),(47,99),(56,99));wire((30,93),(30,99));wire((76,93),(93,93),(98,93),(109,93));dot(98,93);label(W,109,93,True);dot(93,93);use('TP3',93,87);wire((93,90),(93,93));wire((98,93),(98,99));wire((30,105),(30,112),(66,112),(98,112),(98,105));wire((66,106),(66,112));dot(66,112);label(G,66,112)
sch.append(f'(no_connect (at {S(76,99)}) {mark()})')
use('D2',126,101,8.4);use('C5',149,101,6);use('C1',183,101,6);use('C2',204,101,6)
use('R5',166,91);use('TP1',153,85);use('TP2',179,85);use('TP4',165,106)
flag(204,91)
wire((126,91),(149,91),(153,91),(161,91));dot(149,91);label(B,132,91)
wire((171,91),(179,91),(183,91),(204,91));dot(183,91);label(V,190,91)
for x in [153,179]:wire((x,88),(x,91));dot(x,91)
wire((126,112),(149,112),(165,112),(183,112),(204,112));dot(149,112);dot(165,112);dot(183,112);label(G,190,112)
wire((165,109),(165,112))
for x,pitch in [(126,4),(149,3),(183,3),(204,3)]:wire((x,91),(x,101-pitch));wire((x,101+pitch),(x,112))
line(16,118,216,118);line(117,73,117,116)
txt('04    CONTROLLER    /    K016-P2',16,124,1.75,True)
txt('USB-C charge    /    onboard 5 V boost    /    Wi-Fi AP',16,130)
txt('J1.1  Red    +5 V                 J1.2  Black    Ground',16,136)
txt('J1.3  Yellow    G32 RX      J1.4  White    G33 TX',16,142)
txt('05    M2 MOUNTS',100,124,1.75,True)
for i in range(4):use('H'+str(1+i),106+8*i,138)
txt('Hole pitch    19 x 38 mm',100,145)
txt('Single source only. Unplug HY2.0 before charging.',152,123,1.18)
txt('J2 pins    1   5V      2   GND      3   TX      4   RX',152,128.5,1.18)
sch.append('(sheet_instances (path "/" (page "1"))))')
save('Thermite.kicad_sch','\n'.join(sch))

def pt(x,y):return xy(137+x,128-y)
pcb=[(root/'template.pcb').read_text().split('(net 0')[0].replace('IndicatorLayout','Thermite').replace('5 V power indicator','Thermite interface').replace('LED enclosure   /   40 x 24 mm','Rd-03D V2   /   26 x 46 mm').replace('128 117','137 128').replace('2026-12-11','2026-12-12').replace('rev "A"','rev "5A"')]
def nm(n):return '/'+n if n!=nets[-1] else n
pcb.extend(f'(net {i} "{nm(n) if n else ""}")' for i,n in enumerate(nets))
def pid():return iden('pcb'+str(len(pcb)))
def gr(a,b,w=.15,layer='F.SilkS'):pcb.append(f'(gr_line (start {pt(*a)}) (end {pt(*b)}) (stroke (width {w}) (type solid)) (layer "{layer}") {pid()})')
def arc(a,m,b):pcb.append(f'(gr_arc (start {pt(*a)}) (mid {pt(*m)}) (end {pt(*b)}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") {pid()})')
def silk(t,x,y,h=.82,w=.135,back=False):
 layer='B.SilkS' if back else 'F.SilkS'
 pcb.append(f'(gr_text "{t}" (at {pt(x,y)} 0) (layer "{layer}") {pid()} (effects (font (size {h} {h}) (thickness {w})) '+('(justify mirror)' if back else '')+'))')
for a,b in [((2,46),(24,46)),((2,0),(24,0)),((0,2),(0,44)),((26,2),(26,44))]:gr(a,b,.05,'Edge.Cuts')
for ix in [-1,1]:
 for iy in [-1,1]:
  a,b=13+ix*11,23+iy*21
  arc((a,b+2*iy),(a+ix*math.sqrt(2),b+iy*math.sqrt(2)),(a+2*ix,b))
models={'SOT23_5':'Package_TO_SOT_SMD.3dshapes/SOT-23-5','SOD323':'Diode_SMD.3dshapes/D_SOD-323','C1206':'Capacitor_SMD.3dshapes/C_1206_3216Metric','C0805':'Capacitor_SMD.3dshapes/C_0805_2012Metric','R0805':'Resistor_SMD.3dshapes/R_0805_2012Metric'}
def model(file,x=0,y=0,z=0):return f'(model "{file}.step" (offset (xyz {x} {y} {z})) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'
offsets={'U1':(0,-2.65),'R5':(0,1.65),'J1':(0,-6.1),'J2':(0,-6.1),'R1':(0,1.55),'R2':(0,-1.55),'R3':(3.6,0),'R4':(3.6,0),'TP1':(0,1.68),'TP2':(0,1.68),'TP3':(0,1.68),'TP4':(0,1.68),'TP5':(0,1.48),'TP6':(0,-1.48)}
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
  for propname,propval,layer,hide,where in [('Reference',rd,'F.SilkS',k in ('Hole',),xy(ox,-oy)),('Value',fp if isLib else val,'F.Fab',True,'0 0'),('Description',desc,'F.Fab',True,'0 0'),('Datasheet',ds,'F.Fab',True,'0 0')]:
   ele.append(f'(property "{propname}" "{propval}" (at {where} 0) (layer "{layer}") {ii()} {"(hide yes)" if hide else ""} (effects (font (size 0.82 0.82) (thickness 0.14))))')
  if not isLib:ele.append(f'(path "/{uid(r)}") (sheetname "/") (sheetfile "Thermite.kicad_sch")')
  kind='through_hole' if k in ['LED','StickPlus2','Module'] else ('exclude_from_bom exclude_from_pos_files' if k=='Hole' else 'smd exclude_from_bom exclude_from_pos_files' if k=='Probe' else 'smd')
  ele.append(f'(attr {kind})')
  def ring(radius,layer='F.CrtYd',width=.05):ele.append(f'(fp_circle (center 0 0) (end {radius} 0) (stroke (width {width}) (type solid)) (fill none) (layer "{layer}") {ii()})')
  def rect(a,b,layer='F.CrtYd',width=.05):ele.append(f'(fp_rect (start {xy(-a,-b)}) (end {xy(a,b)}) (stroke (width {width}) (type solid)) (fill none) (layer "{layer}") {ii()})')
  def pad(num,a,b,sx,sy,hole=None,shape='roundrect'):
   kind=('np_thru_hole' if not num else 'thru_hole') if hole else 'smd'
   lay='"*.Cu" "*.Mask"' if hole else '"F.Cu" "F.Paste" "F.Mask"'
   if k=='Probe':lay='"F.Cu" "F.Mask"'
   extra='(drill '+f(hole)+')' if hole else '(roundrect_rratio 0.18)'
   if num and not isLib:
    net=n[num-1];extra+=f' (net {nets.index(net)} "{nm(net)}")';pos[r+str(num)]=(x+a,y+b)
   ele.append(f'(pad "{num or ""}" {kind} {shape} (at {xy(a,-b)}) (size {sx} {sy}) {extra} (layers {lay}) {ii()})')
  if k=='Hole':
   pad(None,0,0,2.6,2.6,2.6,'circle');ring(2.55);ring(2.22,'F.SilkS',.16)
  elif k=='Probe':
   ring(.96);pad(1,0,0,1.4,1.4)
  elif k in ('StickPlus2','Module'):
   rect(1.27,5);rect(1.18,4.93,'F.SilkS',.14)
   for i in range(4):pad(i+1,0,3.75-2.5*i,1.85,1.85,1,'circle' if i else 'rect')
   if k=='StickPlus2':
    ele.append(model('$'+'{KIPRJMOD}/Models/StickC-Plus2',26,8,.805))
    ele.append(model('$'+'{KIPRJMOD}/Models/Controller-lead',-65,-42,-6.995))
   if k=='Module':
    ele.append(model('$'+'{KIPRJMOD}/Models/Rd-03D_V2',-21,10,.405))
    ele.append(model('$'+'{KIPRJMOD}/Models/Sensor-lead',-45,-42,-6.995))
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
# Separate feeds and the 0-ohm current-measurement link
track(V,'J21','R51',width=.8);track(B,'R52','J11',width=.8)
for p in ['C11','C21','C51','D21']:
 x,y=pos[p];rail=V if x<13 else B
 if x<3:track(rail,p,(x,19),(3,18.75),width=.58)
 else:track(rail,p,(x,18.75),width=.58)
track(B,'D21','TP11',width=.48)
for p,x,y in [('D22',23.05,24.4),('C12',4.65,24.4),('C22',11.075,24.5),('C52',17.675,24.5),('C32',5.25,32.25),('C42',15.75,32.25),('U12',9.4,30),('TP41',22.4,35.5)]:ground(p,x,y)
track(V,'C11',(2.75,28.45),(3.35,29.05),'C31','TP21',width=.42)
track(V,'C31',(4.6,29.7),(6.05,29.7),(7.3,30.95),'U11',width=.35)
track(V,'U11',(7.5,30.95),(6.55,30),(7.5,29.05),'U13')
track(W,'U15','C41','TP31',width=.4)
track(W,'C41',(13.85,29.2));via(W,13.85,29.2)
track(W,(13.85,29.2),(15.5,27.55),(15.5,9.45),(14.05,8),(10.98,8),layer='B.Cu',width=.33)
via(W,10.98,8);track(W,(10.98,8),'R32','R42')
track('IO32_RX','J13','TP51','R12');track('IO33_TX','J14','TP61','R22')
track(T,'J23',(8.0875,13.75),'R11');track(R,'J24',(6.7,11.25),'R21')
track(T,(8.0875,13.75),(8.0875,12.5));via(T,8.0875,12.5)
track(T,(8.0875,12.5),(8.0875,9.45),layer='B.Cu');via(T,8.0875,9.45);track(T,(8.0875,9.45),'R31')
track(R,(6.7,11.25),(6.7,6.0875),'R41')
pcb.append(f'(zone (net 2) (net_name "/GND") (layer "B.Cu") {pid()} (hatch edge 0.5) (connect_pads yes (clearance 0.28)) (min_thickness 0.25) (fill yes (thermal_gap 0.35) (thermal_bridge_width 0.4)) (polygon (pts (xy 136 79) (xy 164 79) (xy 164 129) (xy 136 129))))')
for y,s in zip([18.75,16.25,13.75,11.25],['5V','G','RX','TX']):silk(s,20.3,y,.8,.12)
for y,s in zip([18.75,16.25,13.75,11.25],['5V','G','TX','RX']):silk(s,5.7,y,.8,.12)
silk('THERMITE',13,43.2,1.35,.25)
silk('CARRIER   5A',13,40.5,.95,.16)
silk('SENSOR',3.6,7.42,.81,.13)
silk('ESP32',22.4,7.42,.81,.13)
silk('5 OUT',6.9,35.5,.8,.13);silk('3V3',10.93,35.5,.8,.13);silk('G',18.96,35.5,.8,.13);silk('5 IN',17.95,29,.8,.13)
silk('26 x 46   /   V5',13,43.4,1.025,.17,True)
silk('UART   3V3',13,33,1,.16,True);silk('5V ONLY',13,30,1,.16,True)
silk('RD-03D V2',8.8,19,.85,.14,True);silk('STICK C+2',17.2,15.6,.85,.14,True)
for y in [39,26]:gr((1.3,y),(24.7,y),.18)
gr((7.5,2),(18.5,2),.22)
pcb.append(')')
save('Thermite.kicad_pcb','\n'.join(pcb))
