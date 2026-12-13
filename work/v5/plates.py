from checkfit import *
import zipfile,xml.etree.ElementTree as et,json
d=Path('outputs/Thermite-V5')
out=d/'Print'
std=out/'Parts';std.mkdir(exist_ok=True)
itemsOut={}
def save(n,m,flip=False,output=std):
 if flip:m.apply_transform(np.diag([1,-1,-1,1]))
 m.apply_translation(-m.bounds[0])
 f=output/(n+'.stl')
 m.export(f);itemsOut[n]=f
 if flip:
  assert abs(m.bounds[0][2])<.001
def crop(x):
 a=x.to_mesh()
 return t.Trimesh(a.vert_properties[:,:3],a.tri_verts)
save('00-Pin-fit-test',t.load_mesh(w.parent.parent/'outputs/Thermite-V4/Print/00-Pin-fit-test.stl'))
# Matching 32 mm slice from the actual hook and receiver.
save('00A-Tab',crop(items['dock']^box((-5,30,-3.5),(13,62,25))))
save('00B-Receiver',crop(items['body']^box((-1,30,-3.5),(13,62,25))))
for i,p in enumerate(['Radar-tray','Radar-keeper','Compute-sled','Chassis','Faceplate','Snap-dock','Bench-tray'],1):
 save(f'{i:02d}-'+p,t.load(w/'mesh'/(p+'.stl')),p in ('Faceplate','Radar-keeper'))
for gap in ['1p0','1p4','1p6']:
 save('02-Radar-keeper-'+gap,t.load(w/'mesh'/('Keeper-'+gap+'.stl')),True,out/'Thickness-options')
report=['Thermite V5 / millimetres / binary STL','Positive volume and one watertight component per STL. Outward winding and first layer at zero.','Triangles    Dimensions in mm          Volume mm3    Bed area mm2      Item']
ms={}
for name,f in itemsOut.items():
 m=t.load_mesh(f);ms[name.split('-')[0] if 'options' not in str(f) else name[-3:]]=m
 assert m.is_volume and m.is_watertight and m.is_winding_consistent and np.allclose(m.bounds[0],0,atol=1e-4) and len(m.split(only_watertight=False))==1 and m.area_faces.min()>1e-8,f
 area=m.area_faces[(m.triangles[:,:,2].max(axis=1)<.0001)&(m.face_normals[:,2]<-.995)].sum()
 assert area>90,area
 m.metadata['name']=name
 report.append(f'{len(m.faces):8d}   {m.extents[0]:6.2f} x {m.extents[1]:6.2f} x {m.extents[2]:5.2f}    {m.volume:10.2f}     {area:9.2f}       {name}')
print(*report,sep='\n')
(d/'Checks'/'Print-solids.txt').write_text('\n'.join(report))
sets={
'1-Fit-first':[('01',14,11),('02',56,14),('03',97,9),('00',147,48),('00A',148,9),('00B',172,9)],
'2-Housing':[('04',11,10),('05',11,110)],
'3-Dock-and-tray':[('06',14,6),('07',11,110)]}
def plate(path,placements):
 obj=list(dict.fromkeys(p[0] for p in placements))
 xml=['<?xml version="1.0" encoding="UTF-8"?>','<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>']
 for i,k in enumerate(obj,1):
  m=ms[k]
  name=m.metadata["name"]
  xml.append(f'<object id="{i}" type="model" name="{name}"><mesh><vertices>')
  xml.extend(f'<vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x,y,z in m.vertices)
  xml.append('</vertices><triangles>')
  xml.extend(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in m.faces)
  xml.append('</triangles></mesh></object>')
 xml.append('</resources><build>')
 xml.extend(f'<item objectid="{obj.index(k)+1}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>' for k,x,y in placements)
 xml.append('</build></model>')
 placements2={str(i):[*p,*np.round(ms[p[0]].extents,4)] for i,p in enumerate(placements)}
 for i,(k,x,y,dx,dy,dz) in placements2.items():
  assert x>4 and y>4 and y+dy<215 and x+dx<215
  for j,(q,xx,yy,sx,sy,sz) in placements2.items():
   if i!=j:assert x>=xx+sx+5 or xx>=x+dx+5 or y>=yy+sy+5 or yy>=y+dy+5
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" /></Relationships>')
  z.writestr('3D/3dmodel.model','\n'.join(xml))
 return placements2
coords={name:plate(out/(name+'.3mf'),ps) for name,ps in sets.items()}
coords['4-Keeper-options']=plate(w/'build'/'4-Keeper-options.3mf',[('1p0',10,10),('1p4',56,10),('1p6',102,10)])
(w/'build/plates.json').write_text(json.dumps(coords,indent=1))
