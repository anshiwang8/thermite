import sexpdata as sp, csv
from pathlib import Path
output=Path('outputs/Thermite-V3')
board=output/'Electronics'
def allof(x,key):
 return [n for n in x if type(n)==list and str(n[0])==key]
def get(x,key):return allof(x,key)[0][1]
n=sp.loads(Path('work/Thermite.net').read_text())
actual={get(x,'name'):{get(v,'ref')+'.'+get(v,'pin') for v in allof(x,'node')} for x in allof(allof(n,'nets')[0],'net')}
theory={'/5V':'J1.1 J2.1 C1.1 C2.1 C3.1 D2.1 U1.1 U1.3 R5.1','/GND':'J1.2 J2.2 D1.1 D2.2 C1.2 C2.2 C3.2 C4.2 U1.2','/3V3':'U1.5 C4.1 R3.1 R4.1','/RAD_TX':'J2.3 R1.2 R3.2','/RAD_RX':'J2.4 R2.2 R4.2','/HOST_TX':'J1.4 R2.1','/HOST_RX':'J1.3 R1.1','/LED_A':'R5.2 D1.2','unconnected-(U1-NC-Pad4)':'U1.4'}
assert actual=={k:set(v.split()) for k,v in theory.items()},actual
report=['Netlist verification against the intended connections','KiCad schematic export, revision 3A','']
report += [f'{key:32s}  {value}' for key,value in theory.items()]
report+=['','PASS. All nine nets, including the unused NC pin, match the intended connections.','This comparison checks connectivity only.']
(output/'Checks'/'Connections.txt').write_text('\n'.join(report))
print('Netlist ok',len(actual))
bom=[('PCB',1,'Carrier 3A','38 x 30 mm','2 copper layers, nominal 1.6 mm FR-4, 4 x 2.4 mm NPTH'),
('J2',1,'Ai-Thinker Rd-03D_V2','44 x 15 mm module','Include vendor cable. J2 is a solder landing for its four wires. Verify socket and pinout on sample.'),
('J1',1,'4-conductor pigtail','Cable OD 3.74 mm nominal','Regulated 5 V plus ground and 3.3 V UART. Solder stripped wires to carrier. Provide strain relief.'),
('U1',1,'Diodes AP2112K-3.3TRG1','SOT-25','3.3 V supply for pull-ups only'),
('D2',1,'Nexperia PESD5V0S1BA','SOD323','Bidirectional ESD protection on 5 V input'),
('D1',1,'Red LED, diffused','5 mm round, pitch 2.54 mm','Target 8.6 mm above pad, shoulder OD 5.8 mm, cathode at pad 1. Check actual height.'),
('C1',1,'100 nF','0805','X7R, 10 V or higher'),('C2',1,'10 uF','1206','X7R, 10 V or higher, check DC bias derating'),('C3 C4',2,'1 uF','0805','X7R, 10 V or higher, LDO input and output'),
('R1 R2',2,'47 ohm','0805','1%, 0.125 W or higher, UART series'),
('R3 R4',2,'10 kohm','0805','1%, 0.125 W or higher, 3.3 V pull-ups'),
('R5',1,'1 kohm','0805','1%, 0.125 W or higher, LED current limit'),
('H1 H2 H3 H4',4,'M2 x 5 mm screws','0.4 mm thread pitch','Head up to 4 mm across and 1.5 mm high. For board retention.'),
('Retainers',2,'Printed Keeper','05-Keeper-print-two.stl','Rotate the upper bar 180 degrees about the board normal'),
('Bench',1,'External host with 3.3 V UART','256000 baud capable','Use a common ground with the regulated supply. Keep 5 V off RX and TX.'),
('Bench',1,'Regulated 5 V supply','At least 0.5 A available','One supply only. Verify the loaded voltage and ripple.')]
with (board/'Parts.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Reference','Quantity','Item','Size or package','Notes']);w.writerows(bom)
print('bom ok')
