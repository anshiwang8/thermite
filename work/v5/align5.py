import sys,vtkmodules
sys.modules['vtk']=vtkmodules
import cadquery as cq
from pathlib import Path
out=Path('outputs/Thermite-V5')
e=out/'Electronics';w=Path('work/v5')
def bounds(s):
 b=s.BoundingBox();return tuple(round(x,4) for x in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
a=cq.importers.importStep(str(e/'Electronics.step'))
ss=a.solids().vals()
from collections import Counter
real=[q for q in ss]
def get_bodies(p):
 return cq.importers.importStep(str(p)).solids().vals()
def boxf(s):
 b=s.BoundingBox()
 return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def delta(a,b):
 return max(abs(x-y) for x,y in zip(a,b))
check=['Thermite V5   /   KiCad to Inventor registration','',
 'Compare the complete KiCad STEP in carrier-centred axes against the source STEP',
 'bodies used for the purchased modules, populated carrier and both Inventor leads.',
 'Each body must have an unmatched counterpart in the other file. Millimetres.',
 'Datum = (55, 50, 5.4) in the assembled housing. Compare transformed bounding boxes.',
 '','Reference                    Bodies    Largest coordinate delta']
mapping=[
 ('Radar','Rd-03D_V2',(-31,2,2)),
 ('Controller','StickC-Plus2',(36,0,2.4)),
 ('Grove harness','Controller-lead',(-55,-50,-5.4)),
 ('Sensor harness','Sensor-lead',(-55,-50,-5.4)),
 ('Carrier','Interface',(0,0,0))]
records=[(boxf(a),a.Volume()) for a in real]
for desc,model,offset in mapping:
 entries=get_bodies((e/'Models' if desc!='Carrier' else w/'imp')/(model+'.step'))
 maxdev=0
 for one in entries:
  ref=tuple(x+dx for x,dx in zip(boxf(one),offset+offset))
  idx=min(range(len(records)),key=lambda i:delta(records[i][0],ref))
  found,vol=records[idx]
  err=delta(found,ref)
  maxdev=max(maxdev,err)
  assert err<.002,(desc,ref,found,err)
  assert abs(vol-one.Volume())<max(.002,abs(vol)*.00001),(desc,vol,one.Volume())
  del records[idx]
 check.append(f'{desc:28s} {len(entries):6d}          {maxdev:.6f} mm')
assert not records,len(records)
check+=['',f'PASS   All {len(ss)} solids registered within 0.002 mm. Volumes matched within 0.002 mm3 or 0.001%.','This checks model placement only. Connector and component dimensions need confirmation on hardware.']
print('\n'.join(check))
(out/'Checks/KiCad-placement.txt').write_text('\n'.join(check)+'\n')
