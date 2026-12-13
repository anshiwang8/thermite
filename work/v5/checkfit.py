from pathlib import Path
import sys
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w/'mathlibs'))
import manifold3d as mf,trimesh as t,numpy as np,itertools
def load(name):
 m=t.load_mesh(w/'mesh'/(name+'.stl')); assert m.is_volume,name
 return mf.Manifold(mf.Mesh(np.array(m.vertices,np.float32),np.array(m.faces,np.uint32)))
def box(l,r):
 return mf.Manifold.cube(np.subtract(r,l)).translate(l)
items={'dock':load('Snap-dock'),'tray':load('Bench-tray').translate([0,0,-13.2]),'body':load('Chassis'),'face':load('Faceplate').translate([0,0,22.4]),'cpu':load('Compute-sled').translate([0,0,5.4]),'trayR':load('Radar-tray').translate([0,0,5.4]),'keeper':load('Radar-keeper').translate([0,0,9])}
for x in [8,110]:
 for y in [8,84]:items['head%d%d'%(x,y)]=load('M3x8').translate([x,y,25.1])
for x in [11,37]:
 for y in [37,67]:items['ret%d%d'%(x,y)]=load('Nylon-M2x10').translate([x,y,11.4])
def clashes(data):
 for (n,x),(m,y) in itertools.combinations(data.items(),2):
  a=x.bounding_box();b=y.bounding_box()
  if any(a[k]>=b[k+3]-1e-5 or b[k]>=a[k+3]-1e-5 for k in range(3)):continue
  joint=x^y
  if joint.volume()>.0002:print(n,m,round(joint.volume(),5),np.round(joint.bounding_box(),2))
if __name__=='__main__':
 clashes(items)
 panel=items['face']
 for level in [22.5,23.1,23.9,24.2,24.8,25.5]:
  holes=panel.slice(level).to_polygons();print('section',level,[(float(np.min(p[:,0])),float(np.max(p[:,0]))) for p in holes if (np.max(p[:,0])<15 and np.max(p[:,1])<15)])
 for z in [0,1,5,13,16,21,23]:
  a=items['cpu'].translate([0,0,z])
  print(z,'CPU lift',round((a^items['body']).volume(),3),round((a^items['face']).volume(),3))
