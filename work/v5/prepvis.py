import sys,vtkmodules
sys.modules['vtk']=vtkmodules
import cadquery as cq
from pathlib import Path
w=Path("work/v5")
shape=cq.importers.importStep(str(w/'imp'/'Interface.step'))
ss=shape.solids().vals()
print(len(ss))
assert len(ss)==110
for name,ids in (('Cap',[1,4,6,9,12]),('Chip',[2,3,5,7,8,10,11]),('Copper',range(13,110)),('Laminate',[110])):
 q=cq.Compound.makeCompound([ss[i-1] for i in ids]); b=q.BoundingBox()
 print(name,*(round(v,2) for v in [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]))
 q.exportStl(str(w/'mesh'/('Interface-'+name+'.stl')),tolerance=.016,angularTolerance=.12,relative=False)
