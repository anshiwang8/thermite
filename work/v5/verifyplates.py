from pathlib import Path
import re,json
w=Path("work/v5/build")
d=Path("outputs/Thermite-V5")
lines=['PrusaSlicer 2.9.6 / 0.40 mm nozzle / 0.20 mm layer including first / 1.75 mm feedstock', '4 perimeters, 30% infill, 40 degree automatic supports, 0.20 mm contact gap, no skirt.','Plate geometry checked on a 220 x 220 mm bed. Machine-specific output omitted.','Measurements below are from generated extrusion paths, without a physical print.']
data=json.loads((w/'plates.json').read_text())
probs=[]
for name,locs in data.items():
 logs=(w/(name+'.log')).read_text()
 assert 'result exported' in logs
 gcode=(w/(name+'.gcode')).read_text()
 warnings=[l for l in logs.splitlines() if any(t in l.lower() for t in ['error','repaired','warn','fail'])]
 assert not warnings,warnings
 lines+=['',name,'Part        Z min    Z max   Layers    Nominal height     Support layers']
 pieces=list(locs.values())
 hits=[set() for p in pieces];supports=[set() for p in pieces];partial=0
 kind='';z=0;bounds=[1e6,1e6,-1e6,-1e6]
 for s in gcode.splitlines():
  if s.startswith(';Z:'):z=float(s[3:])
  elif s.startswith(';TYPE:'):kind=s[6:]
  elif s.startswith('G1 X') and ' E' in s:
   m=re.match('G1 X(-?[0-9.]+) Y(-?[0-9.]+) E',s)
   if not m:continue
   x,y=map(float,m.groups())
   bounds=[min(bounds[0],x),min(bounds[1],y),max(bounds[2],x),max(bounds[3],y)]
   for i,(k,a,b,wid,h,t) in enumerate(pieces):
    if a-.05<=x<=a+wid+.05 and b-.05<=y<=b+h+.05:
     if kind in ['External perimeter','Perimeter']: hits[i].add(z)
     elif 'Support material' in kind:supports[i].add(z)
 assert min(bounds[:2])>.30 and max(bounds[2:])<219.7,bounds
 for i,(k,a,b,wid,h,t) in enumerate(pieces):
  zz=sorted(hits[i])
  if not zz or abs(max(zz)-t)>.11 or abs(len(zz)*.2-max(zz))>.001 or min(zz)!=.2:probs.append((k,zz[-5:],t))
  lines.append(f'{k:6}   {min(zz):6.2f}   {max(zz):6.2f}     {len(zz):4d}       {t:7.2f}               {len(supports[i]):3d}')
 lines+=['Extrusion XY limits, mm    '+str(bounds)]
 lines+=[i[2:] for i in gcode.splitlines() if i.startswith('; filament used [cm3]')]
print('\n'.join(lines))
assert not probs,probs
lines+=['','PASS. Deposited perimeters were found on every layer to nominal height for all parts,','including the nominal keeper, all three variants and the two mating snap samples.','Check the preview with your own material and printer profile before printing.']
(d/'Checks'/'Slicing.txt').write_text('\n'.join(lines))
