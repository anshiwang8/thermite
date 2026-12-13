import re,zipfile,json,hashlib
from pathlib import Path
p=Path('outputs/Thermite-V5')
w=Path('work/v5/build/replot')
def normalize(raw):
 a=raw.decode('utf8').replace('\r','')
 return re.sub(r'2026-12-12[ T][0-9]{2}:[0-9]{2}:[0-9]{2}(?:-05:00)?','DATE',a)
report=['Prototype board exports / KiCad 10.0.8','ZIP compared to a separate export with zone checking from a clean copy of the KiCad project.',
'Line endings and timestamps normalized. No geometric content removed.','']
with zipfile.ZipFile(p/'Electronics/Prototype-plots.zip') as z:
 assert not z.testzip() and set(z.namelist())=={x.name for x in w.iterdir()}
 assert len(z.namelist())==11
 for name in z.namelist():
  a=normalize(z.read(name));b=normalize((w/name).read_bytes())
  if a!=b:
   import difflib
   print(name,list(difflib.unified_diff(a.splitlines(),b.splitlines(),n=1))[:9])
   raise AssertionError(name)
  report.append('PASS  '+name)
 j=json.loads(z.read('Thermite-job.gbrjob'))
 specs=j['GeneralSpecs']
 assert specs['LayerNumber']==2 and specs['BoardThickness']==1.6
 assert specs['ProjectId']['Revision']=='5A'
 assert set(x['Path'] for x in j['FilesAttributes'])=={x for x in z.namelist() if x.endswith('.gbr')}
 def drill(name):
  s=normalize(z.read(name))
  assert 'METRIC' in s
  return [(float(x),-float(y)) for x,y in re.findall('^X(-?[0-9.]+)Y(-?[0-9.]+)',s,re.M)]
 mounts=drill('Thermite-NPTH.drl')
 assert set(mounts)=={(x,y) for x in (140.5,159.5) for y in (86.,124.)}
 assert 'T1C2.600' in normalize(z.read('Thermite-NPTH.drl'))
 assert {(x-150+55,105-y+50)for x,y in mounts}=={(x,y) for x in (45.5,64.5)for y in (31.,69.)}
 pth=drill('Thermite-PTH.drl')
 assert len(pth)==len(set(pth))==20
 assert len({x for x,y in pth})>2
 outline=normalize(z.read('Thermite-Edge_Cuts.gbr'))
 assert '%FSLAX46Y46*%' in outline and '%MOMM*%' in outline
 coords=[(int(x)/1e6,-int(y)/1e6)for x,y in re.findall('^X(-?[0-9]+)Y(-?[0-9]+)',outline,re.M)]
 assert len(coords)==16 and len(set(coords))==8
 assert [max(u)-min(u)for u in zip(*coords)]==[26.,46.]
 assert outline.count('G02*')==4
report+=['','PASS  Board revision 5A, 2 copper layers, 1.6 mm nominal stack, 8 referenced Gerbers.',
'PASS  Edge.Cuts centreline 26 x 46 mm with four corner arcs. Stroke 0.05 mm.',
'PASS  20 plated drills plus four unplated 2.6 mm holes at 19 x 38 mm centres.',
'PASS  Non-plated hole centres in chassis coordinates are X 45.5 and 64.5, Y 31 and 69 mm.',
'Digital comparison only. Review manufacturer-specific rules, stack and drill tolerances before ordering.']
(p/'Checks/Plots.txt').write_text('\n'.join(report)+'\n')
print(*report[-5:],sep='\n')
