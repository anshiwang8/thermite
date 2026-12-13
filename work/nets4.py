import sexpdata as sp, csv
from pathlib import Path
output=Path('outputs/Thermite-V4')
board=output/'Electronics'
def allof(x,key):
 return [n for n in x if type(n)==list and str(n[0])==key]
def get(x,key):return allof(x,key)[0][1]
n=sp.loads(Path('work/Thermite.net').read_text())
actual={get(x,'name'):{get(v,'ref')+'.'+get(v,'pin') for v in allof(x,'node')} for x in allof(allof(n,'nets')[0],'net')}
theory={'/5V':'J1.1 J2.1 C1.1 C2.1 C3.1 D2.1 U1.1 U1.3 C5.1','/GND':'J1.2 J2.2 C5.2 D2.2 C1.2 C2.2 C3.2 C4.2 U1.2','/3V3':'U1.5 C4.1 R3.1 R4.1','/RAD_TX':'J2.3 R1.2 R3.2','/RAD_RX':'J2.4 R2.2 R4.2','/IO33_TX':'J1.4 R2.1','/IO32_RX':'J1.3 R1.1','unconnected-(U1-NC-Pad4)':'U1.4'}
assert actual=={k:set(v.split()) for k,v in theory.items()},actual
report=['Netlist verification against the intended connections','KiCad schematic export, revision 4A','']
report += [f'{key:32s}  {value}' for key,value in theory.items()]
report+=['','PASS. All eight nets, including the unused NC pin, match the intended connections.','This comparison checks connectivity only.']
(output/'Checks'/'Connections.txt').write_text('\n'.join(report))
print('Netlist ok',len(actual))

