from pathlib import Path
import sexpdata as sp
out=Path('outputs/Thermite-V5')
def blocks(x,key):
 return [n for n in x if isinstance(n,list) and str(n[0])==key]
def get(x,key): return blocks(x,key)[0][1]
n=sp.loads(Path('work/v5/Thermite.net').read_text(encoding='utf8'))
actual={get(x,'name'):{get(v,'ref')+'.'+get(v,'pin') for v in blocks(x,'node')} for x in blocks(blocks(n,'nets')[0],'net')}
expected={
 '/5V_IN':'J1.1 C5.1 D2.1 R5.2 TP1.1',
 '/5V_RAD':'R5.1 J2.1 C1.1 C2.1 C3.1 U1.1 U1.3 TP2.1',
 '/3V3':'U1.5 C4.1 R3.2 R4.2 TP3.1',
 '/GND':'J1.2 J2.2 C5.2 D2.2 C1.2 C2.2 C3.2 C4.2 U1.2 TP4.1',
 '/RAD_TX':'J2.3 R1.1 R3.1','/RAD_RX':'J2.4 R2.1 R4.1',
 '/IO33_TX':'J1.4 R2.2 TP6.1','/IO32_RX':'J1.3 R1.2 TP5.1',
 'unconnected-(U1-NC-Pad4)':'U1.4'}
assert actual=={k:set(v.split()) for k,v in expected.items()},actual
lines=['KiCad 10 / Thermite 5A / schematic netlist compared with intended wiring','']
lines += [f'{key:30s}  {value}' for key,value in expected.items()]
lines += ['','PASS  Nine nets including U1 NC, 40 terminal assignments.','The schematic and PCB were also checked together by KiCad DRC.','These checks do not establish the pin order of the purchased leads.']
count=sum(map(len,actual.values()))
lines[-3]=lines[-3].replace('40 terminal',str(count)+' terminal')
(out/'Checks'/'Connections.txt').write_text('\n'.join(lines)+'\n')
print('PASS',len(actual),count)
