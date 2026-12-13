from pathlib import Path
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import trimesh as tm
D=Path('outputs/Thermite-V4')
P=D/'Print'
with ZipFile(P/'Thermite-plate.3mf') as f:
 tree=ET.fromstring(f.read('3D/3dmodel.model'))
 ns='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
 files={o.attrib['id']:o.attrib['name'] for o in tree.iter(ns+'object')}
 items=[]
 for elem in tree.iter(ns+'item'):
  att=elem.attrib
  x,y,z=map(float,att['transform'].split()[-3:])
  mesh=tm.load(P/(files[att['objectid']]+'.stl'))
  w,h,v=mesh.extents
  items.append((files[att['objectid']],x,y,x+w,y+h,v))
 assert len(items)==7
g=Path('work/plate.gcode').read_text()
report=[g.splitlines()[0].strip('; '),'3MF geometry check with 0.4 mm nozzle, 0.20 mm layers and four perimeters,','30% infill, auto supports at 40 degrees, 0.20 mm support contact distance.','First and last layers with deposited part perimeters by instance','']
cnt=[[] for _ in items];kind='';z=0
for line in g.splitlines():
 if line.startswith(';TYPE:'):kind=line[6:]
 elif line.startswith(';Z:'):z=float(line[3:])
 elif kind in ['External perimeter','Perimeter'] and line.startswith('G1 X') and ' E' in line:
  match=re.match(r'G1 X([0-9.]+) Y([0-9.]+) E',line)
  if match:
   x,y=map(float,match.groups())
   for i,(_,a,b,c,d,v) in enumerate(items):
    if a-.1<=x<=c+.1 and b-.1<=y<=d+.1:
     if not cnt[i] or z!=cnt[i][-1]:cnt[i].append(z)
for (name,x,y,xx,yy,v),zs in zip(items,cnt):
 print(name,len(zs),min(zs),max(zs))
 assert abs(max(zs)-v)<.21 and min(zs)==.2 and abs(len(zs)*.2-max(zs))<.01
 report.append(f'{name:25}    {min(zs):4.1f} to {max(zs):5.1f} mm   {len(zs):3} layers')
report+=['','PASS. All seven instances have perimeters through their nominal height to within one layer.','This slice tests geometry only. Choose temperature and machine settings for the actual printer.','Review supports, first layer, bridging and fitted dimensions before assembly.']
(D/'Checks'/'Slicer.txt').write_text('\n'.join(report))

