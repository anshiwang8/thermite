from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as xml
import numpy as np, trimesh,sys
p=Path(sys.argv[1] if len(sys.argv)>1 else 'outputs/Thermite-V5')
report=['Independent print comparison / Thermite V5','Reading individual binary STLs and 3MF mesh coordinates from the release files.','All distances are millimetres. Translations only. Bed size 220 × 220 mm.','']
mesh={}
for f in sorted((p/'Print').glob('*/*.stl')):
 m=trimesh.load_mesh(f,process=True)
 assert m.is_winding_consistent and m.is_volume and m.is_watertight and len(m.split(only_watertight=False))==1,f
 assert m.area_faces.min()>1e-8 and abs(m.bounds[0][2])<1e-5
 assert abs(m.volume)>50
 mesh[f.stem]=m
assert len(mesh)==13
seen=set()
ns='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
distances=[]
ids=['01 02 03 00 00A 00B','04 05','06 07']
files=sorted((p/'Print').glob('*.3mf'))
assert len(files)==3
for plate,expected in zip(files,ids):
 with ZipFile(plate) as z:
  assert z.testzip() is None
  r=xml.fromstring(z.read('3D/3dmodel.model'))
 assert r.get('unit')=='millimeter'
 objs={o.get('id'):o for o in r.find(ns+'resources')}
 assert len(objs)==len(expected.split())
 blist=r.find(ns+'build')
 assert len(blist)==len(objs)
 boxes=[]
 report.append(plate.name)
 for b,check in zip(blist,expected.split()):
  obj=objs[b.get('objectid')]
  name=obj.get('name')
  assert name.split('-')[0]==check and name not in seen and name in mesh
  seen.add(name)
  nsmesh=obj.find(ns+'mesh')
  v=np.array([[float(a.get(k)) for k in ('x','y','z')] for a in nsmesh.find(ns+'vertices')])
  f=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in nsmesh.find(ns+'triangles')])
  assert f.min()==0 and f.max()==len(v)-1
  n=trimesh.Trimesh(vertices=v,faces=f,process=False)
  assert n.is_volume and n.is_watertight and n.is_winding_consistent and len(n.split(only_watertight=False))==1
  other=mesh[name]
  assert n.triangles.shape==other.triangles.shape
  delta=np.abs(n.triangles-other.triangles).max()
  assert delta<0.000001,(name,delta)
  assert abs(n.volume-other.volume)<max(.0001,other.volume*1e-5)
  distances.append(delta)
  xf=np.array([float(x) for x in b.get('transform').split()]).reshape(4,3)
  assert np.array_equal(xf[0:3],np.identity(3))
  lower,upper=n.bounds + xf[3]
  assert np.all(lower[0:2]>=4) and np.all(upper[0:2]<=216) and abs(lower[2])<1e-7
  gaps=[max(np.max(lower[:2]-hi[:2]),np.max(lo[:2]-upper[:2])) for lo,hi in boxes]
  assert not gaps or min(gaps)>4.99
  boxes.append((lower,upper))
  report.append(f'  {name:<23s} {len(f):5d} faces   X {lower[0]:6.2f} to {upper[0]:6.2f}   Y {lower[1]:6.2f} to {upper[1]:6.2f}   Height {upper[2]:5.2f}')
 report.append('')
assert len(seen)==10
assert set(mesh)-seen=={'02-Radar-keeper-'+x for x in ['1p0','1p4','1p6']}
report+=['PASS  All 13 STLs and all 10 3MF objects are closed, connected volumes with consistent winding.',
         'PASS  Every triangle matched its STL with the same orientation. Maximum coordinate difference %.9f mm.' % max(distances),
         'PASS  All plates start at Z zero with at least 5 mm between the XY boxes of different objects.',
         'Three alternate keepers are provided individually. Only the 1.2 mm nominal keeper is on plate 1.',
         'Measurements exclude slicer additions such as brims, purge lines, supports and machine-specific margins.']
if len(sys.argv)==1:(p/'Checks/Plates.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
print(*report[-5:],sep='\n')
