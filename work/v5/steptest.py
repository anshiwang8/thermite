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
print(len(ss),bounds(a.val()))
for i,q in enumerate(ss):
 b=bounds(q)
 if b[3]-b[0]>18 or b[4]-b[1]>30:print(i,b)

