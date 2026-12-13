import sys,vtkmodules
sys.modules['vtk']=vtkmodules
from pathlib import Path
import cadquery as q
root=Path('work/mesh')
for fname in ['Board','Sensor','LeadSet']:
 a=q.importers.importStep('work/imp/'+fname+'.step')
 ss=a.solids().vals()
 print(fname,len(ss),flush=True)
 def stl(name,indices):
  if not indices:return
  q.Compound.makeCompound([ss[k-1] for k in indices]).exportStl(str(root/(name+'.stl')),tolerance=.012,angularTolerance=.19,relative=False,parallel=True)
 if fname=='Board':
  stl('vPCB',[len(ss)])
  stl('vCap',[1,2,3,11]);stl('vIC',[5,10]);stl('vRes',[4,6,12,13,14]);stl('vLED',[7])
  stl('vCu',[i for i,s in enumerate(ss,1) if i>14 and s.BoundingBox().zmax<1.56 and i<len(ss)])
  stl('vPads',[8,9]+[i for i,s in enumerate(ss,1) if i>14 and s.BoundingBox().zmax>=1.56])
 elif fname=='Sensor':
  stl('vSenPCB',[1]);stl('vSenGold',list(range(2,21)));stl('vSenChip',[i for i in range(21,129) if ss[i-1].BoundingBox().zlen>.1]);stl('vSenTin',[i for i in range(21,130) if ss[i-1].BoundingBox().zlen<=.1])
  stl('vSenSocket',list(range(130,136)))
 else:
  for i in range(4):stl('Loom%d'%i,[i*4+1,i*4+3])
  stl('Jack',[17]);stl('vCore',[i*2 for i in range(1,9)])
m=q.importers.importStep('work/imp/Board.step')
print('done')
