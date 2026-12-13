import trimesh as tm,numpy as np,zipfile,io
from pathlib import Path
d=Path('outputs/Thermite-V4')
out=d/'Print'
lid=tm.load('work/mesh/Lid4.stl');lid.apply_transform(np.diag([1,-1,-1,1]));lid.apply_translation(-lid.bounds[0]);lid.export(out/'02-Press-lid.stl')
files=sorted(out.glob('*.stl'))
placements=[(1,9,8),(2,98,8),(3,8,59),(5,102,62),(5,102,78),(4,7,119),(0,105,121)]
report=['Binary STL in mm. 3MF plate has one instance of each piece and a second keeper.','Triangles     Dimensions (mm)         Volume mm3      Part']
xml=['<?xml version="1.0" encoding="UTF-8"?>','<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>']
for i,f in enumerate(files,1):
 m=tm.load(f)
 assert m.is_volume and m.is_watertight and m.is_winding_consistent and np.allclose(m.bounds[0],0,atol=1e-5) and len(m.split(only_watertight=False))==1 and m.area_faces.min()>1e-8
 report.append(f'{len(m.faces):8d}    {m.extents[0]:6.2f} x {m.extents[1]:5.2f} x {m.extents[2]:5.2f}       {m.volume:8.2f}     {f.name}')
 xml.append(f'<object id="{i}" type="model" name="{f.stem}"><mesh><vertices>')
 xml.extend(f'<vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x,y,z in m.vertices)
 xml.append('</vertices><triangles>')
 xml.extend(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.faces)
 xml.append('</triangles></mesh></object>')
xml.append('</resources><build>')
xml.extend(f'<item objectid="{i+1}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>' for i,x,y in placements)
xml.append('</build></model>')
with zipfile.ZipFile(out/'Thermite-plate.3mf','w',compression=zipfile.ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
 z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
 z.writestr('3D/3dmodel.model','\n'.join(xml))
report+=['','PASS for each STL. One connected solid, watertight, positive volume, consistent winding,','no zero-area facets, lowest Z at zero. Slicer output needs review for each printer.']
report='\n'.join(report);print(report);(d/'Checks'/'Print-mesh.txt').write_text(report)

