from checkfit import *
import math,json
import shapely as sh
from shapely.geometry import Polygon
data=json.loads((w/'build/radar.json').read_text())
def outline(s,z):
 o=sh.GeometryCollection()
 for p in s.slice(z).to_polygons():o=o.symmetric_difference(Polygon(p))
 return sh.make_valid(o)
# The actual underside supports fixed in the tray, plus the top locating wall.
base=outline(items['trayR'],6.5)
wall=outline(items['trayR'],8.2)
# Declared min 14.8 x 43.8 outline within 16 x 45 pocket. Include legal centre
# translations with the analytic rotated outer radius 2.0 mm envelope.
poses=[(float(x),float(y),0.) for x in np.linspace(-.6,.6,13) for y in np.linspace(-.6,.6,13)]
for angle in np.arange(.1,2,.1):
 q=np.deg2rad(angle)
 dx=8-2-5.4*np.cos(q)-19.9*np.sin(q)
 dy=22.5-2-19.9*np.cos(q)-5.4*np.sin(q)
 if min(dx,dy)<0:continue
 for a in (-q,q):
  for x in [-dx,0,dx]:
   for y in [-dy,0,dy]:poses.append((x,y,a))
poses=np.array(poses)
def sweep(points):
 v=np.zeros((len(poses),len(points),2))
 c,s=np.cos(poses[:,2]),np.sin(poses[:,2]);x,y=np.array(points).T
 v[:,:,0]=24+poses[:,0,None]+x*c[:,None]-y*s[:,None]
 v[:,:,1]=52+poses[:,1,None]+y*c[:,None]+x*s[:,None]
 return sh.polygons(v)
board=sh.box(-5.4,-19.9,5.4,19.9).buffer(2,quad_segs=32)
board=board.difference(sh.Point(6.62,-21.12).buffer(1.1)).difference(sh.Point(-6.62,21.12).buffer(1.1))
pcb=sweep(np.array(board.exterior.coords))
assert np.max(sh.area(sh.intersection(pcb,wall)))<.00001
pads=[sh.box(19.8,72.65,28.2,74.1),sh.box(16.2,37.76,17.87,39.09),sh.box(30.13,37.76,31.8,39.09)]
ends=[sh.box(16,29.5,32,32.5),sh.box(16,72.45,32,74.5)]
report=['Thermite V5 / Radar cassette / geometric sampling in mm','',
 'Source outline 44 x 15, tolerance +/-0.2. Minimum board 43.8 x 14.8 in a 45 x 16 seat.',
 'Centre sweep 13 x 13 = 169 points at 0 degrees. Additional angles in 0.1 degree increments,',
 'with edge, centre and corner translations bounded by the rotating R2 outline.',
 f'Sampled positions per keeper {len(poses)}. Maximum tested angle {np.rad2deg(poses[:,2].max()):.1f} degrees.',
 'Conservative XY bounding rectangles for all 142 external reference features. Each rear feature',
 'is shifted vertically with PCB thickness. Printable supports and keeper silhouettes are sectioned',
 'from the current exported CAD meshes. No applied force, PCB warp, print error or shrinkage assumed.','']
cache={}
for name,b in data.items():
 if name=='Module PCB':continue
 x,y,z,u,v,wz=b;cache[name]=sweep([(x,y),(x,v),(u,v),(u,y)])
for n,r in enumerate(ends):
 a=sh.area(sh.intersection(pcb,r.intersection(base)))
 assert a.min()>1,a.min()
 report.append('Minimum board overlap at '+('connector end' if n==0 else 'opposite end')+f'  {a.min():.2f} mm2')
for thickness,file in [(1,'Keeper-1p0'),(1.2,'Radar-keeper'),(1.4,'Keeper-1p4'),(1.6,'Keeper-1p6')]:
 g=load(file).translate([0,0,9])
 top=outline(g,10)
 toe=outline(g,7.4+thickness+.02)
 report.append('')
 report.append(f'{thickness:.1f} mm   {file}')
 minima=[np.min(sh.area(sh.intersection(pcb,z.intersection(toe).intersection(base)))) for z in pads]
 report.append('  Min projected bearing at upper, left and right keeper lands   '+'  '.join(f'{v:.2f}' for v in minima)+' mm2')
 assert min(minima)>.15
 gaps=[];errs=[]
 for name,r in cache.items():
  b=data[name];front=b[2]<0
  if front:keep=base
  else:
   low,high=b[2]-1.2+thickness+7.4,b[5]-1.2+thickness+7.4
   keep=toe
   if low<9-1e-5:keep=keep.union(wall)
   if high>9+1e-5:keep=keep.union(top)
  a=sh.distance(r,keep)
  if a.min()<=1e-6:
   ar=sh.area(sh.intersection(r,keep))
   if ar.max()>1e-6:errs.append((name,round(float(ar.max()),4),poses[np.argmax(ar)].round(4).tolist()))
  gaps.append((a.min(),name,front))
 if thickness==1.2:print([(round(float(x),3),k) for x,k,f in sorted(gaps) if x<.5][:17])
 for side in [True,False]:
  v,k,_=min(a for a in gaps if a[2]==side)
  report.append('  Smallest '+('front' if side else 'rear')+f' projected gap   {v:.3f} mm   {k}')
 if errs:print('Conflicts',errs[:10])
 assert not errs
report+=['','PASS   Positive support at both ends and all three bearing regions throughout the sampled poses.',
 'PASS   No modeled feature-to-carrier intersections in these samples.',
 'The reference component locations are estimates. Confirm actual faces, seats, thickness, lead exit and',
 'component heights with the fit plate before mounting. These results do not guarantee fit or RF performance.']
print('\n'.join(report))
Path('outputs/Thermite-V5/Checks/Tolerance.txt').write_text('\n'.join(report)+'\n')
