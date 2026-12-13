from pathlib import Path
import json,math,sys,re
from collections import defaultdict
w=Path('work/v5/build'); out=Path('outputs/Thermite-V5/Checks')
placements=json.loads((w/'plates.json').read_text())
report=['Radar fit plate / critical extrusion coordinates','PrusaSlicer 2.9.6, using the same tool paths as Slicing.txt.',
'Positions in mm. The test inspects XY extrusion centre lines for the four locating collars,',
'three contact pads (stepped keepers), four tray recesses and four screw clearance passages.','']
def points(name):
 paths=defaultdict(list)
 for s in (w/(name+'.gcode')).read_text().splitlines():
  if s.startswith(';Z:'):z=round(float(s[3:])*10)
  elif s.startswith('G1 X') and ' E' in s:
   m=re.match(r'G1 X(-?[0-9.]+) Y(-?[0-9.]+) E',s)
   if m:paths[z].append(tuple(map(float,m.groups())))
 return paths
def ring(path,x,y,lo,hi):
 rs=[];angles=set()
 for a,b in path:
  r=math.hypot(a-x,b-y)
  if r>hi:continue
  assert r>=lo,(x,y,r,lo)
  rs.append(r)
  angles.add(int((math.atan2(b-y,a-x)+math.pi)*8/math.pi)%16)
 assert len(angles)>=13,(x,y,len(angles))
 return min(rs),max(rs)
for name in ['1-Fit-first','4-Keeper-options']:
 p=points(name)
 for code,x0,y0,*_ in placements[name].values():
  if code=='01':
   for xx in [11,37]:
    for yy in [37,67]:
     for z in range(2,37,2):
      low=1.3 if z<=24 else 2.6
      touch,_=ring(p[z],x0+xx-7,y0+yy-25,low-.03,low+.81)
      assert touch<low+.36 or z==2,(touch,z)
   report.append('PASS  Tray. Four clearance holes through 12 layers, opening to pockets for the final six layers.')
  if code not in ['02','1p0','1p4','1p6']:continue
  thickness={'02':1.2,'1p0':1.0,'1p4':1.4,'1p6':1.6}[code]
  n=int(round((1.6-thickness)*5))
  for xx in [11,37]:
   for yy in [37,67]:
    for z in range(26,33,2):
     smallest,biggest=ring(p[z],x0+xx-7.55,y0+76.9-yy,1.28,2.6)
     assert smallest<1.83 and 1.95<biggest<2.43,(smallest,biggest)
  for z in range(26,33,2):
   for a,b,c,d in [(16.42,37.8,17.8,39),(30.2,37.8,31.58,39),(19.8,72.72,28.2,74.01)]:
    samples=[(x,y) for x,y in p[z] if a-.01<x-x0+7.55<c+.01 and b-.01<y0+76.9-y<d+.01]
    assert (len(samples)>=3 if z<=24+2*n else not samples),(code,z,a,len(samples))
  note=f'all three contact lands rise {n} layer'+('s' if n>1 else '') if n else 'flat lands on the 1.6 mm version'
  report.append(f'PASS  {thickness:.1f} mm keeper. Four rings on all four upper layers, '+note+'.')
report+=['','All five slices retain the modeled step sequence at 0.20 mm.','Check actual printed fit. Extrusion width, shrinkage, seam buildup and printer calibration affect clearances.']
print(*report,sep='\n')
(out/'Critical-paths.txt').write_text('\n'.join(report)+'\n',encoding='utf-8')
