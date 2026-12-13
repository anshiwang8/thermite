from pathlib import Path
import base64,gzip,json,io,sys
from PIL import Image
from view import grouped,mat,part,root
import numpy as np
w=Path('work/v5');o=Path('outputs/Thermite-V5')
geo=bytearray();catalog={};nodes=[]
def packmesh(label):
 xyz,f,n=part(label)
 pts=xyz[f].reshape(-1,3)
 data=np.zeros((len(pts),10),np.uint8)
 assert np.abs(pts).max()<160
 data[:,:6]=np.round(pts*200).astype('<i2').view('u1').reshape((-1,6))
 data[:,6:9]=np.round(np.clip(n.reshape(-1,3),-1,1)*127).astype('i1').view('u1')
 return data.tobytes(),[round(float(q),4) for q in list(xyz.min(0))+list(xyz.max(0))]
def webp(n,sz):
 im=Image.open(w/(n+'.png'))
 im.thumbnail((sz,sz),Image.Resampling.LANCZOS)
 b=io.BytesIO()
 im.save(b,format='WEBP',quality=91)
 return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
if len(sys.argv)>1 and sys.argv[1]=='--mesh':
 for group in grouped:
  for c,name,center,explode in grouped[group]:
   if name not in catalog:
    m,b=packmesh(name)
    catalog[name]={'first':len(geo)//10,'count':len(m)//10,'box':b}
    geo.extend(m)
   nodes.append(dict(group=group,color=mat[c],position=center,explode=explode,mesh=name))
 (w/'build/format.json').write_text(json.dumps(dict(instances=nodes,parts=catalog),separators=(',',':')))
 (w/'build/mesh.bin').write_bytes(geo)
 print(len(catalog),'meshes',len(geo)//30,'unique triangles',sum(catalog[i['mesh']]['count'] for i in nodes)//3,'rendered triangles',len(nodes),'draw calls')
print('building')
s=(w/'explorer.html').read_text(encoding='utf-8-sig')
s=s.replace('@CATALOG@',(w/'build/format.json').read_text()).replace('@MESH@',base64.b64encode((w/'build/mesh.bin').read_bytes()).decode('ascii'))
for n in ['open','closed','service','exrad','ctrl','elec','dock','exploded','bottomrad']:
 if '@'+n+'@' in s:s=s.replace('@'+n+'@',webp(n,900))
(o/'Explore.html').write_text(s,encoding='utf8')
print(len(s),'characters')

