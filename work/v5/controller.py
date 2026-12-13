from service import *
import shapely as sh
import numpy as np
def project(m):
 # Use exterior and hole loops, including open notches along the boundary.
 shape=sh.GeometryCollection()
 for k in m.project().to_polygons():
  shape=shape.symmetric_difference(sh.make_valid(sh.Polygon(k)))
 assert shape.is_valid and shape.area>.01
 return shape
def trim(m,z):return m.trim_by_plane([0,0,1],z)
guided=project(trim(lcd,7.801))
outer=project(lcd)
rim=project(face)
case=project(trim(body,5.401))
obstacle=case.union(rim)
# Purchased controller nominal 24 x 48. Its entire rectangular prism is conservative.
tight=sh.box(79,26,103,74)
guide_origin=tight.distance(guided)
nominal=outer.distance(obstacle)
print('Nominal guide gap and vertical column',guide_origin,nominal)
window=outer.distance(rim)
post=outer.distance(case)
assert .649<guide_origin<.651 and window>1.39 and post>1.0
# Rigid controller placement relative to the two insert holes.
poses=np.array(list(product(np.linspace(-.15,.15,13),np.linspace(-.15,.15,13),np.linspace(-.4,.4,17))))
theta=np.deg2rad(poses[:,2]);c=np.cos(theta)[:,None];s=np.sin(theta)[:,None]
def xy(points):
 x,y=(np.asarray(points)-[91,35.4]).T
 return np.stack([91+poses[:,0,None]+c*x-s*y,35.4+poses[:,1,None]+s*x+c*y],axis=-1)
holes=np.array([[83,35.4],[99,35.4]])
deviation=np.max(np.linalg.norm(xy(holes)-holes,axis=2))
assert deviation<.3
outline=sh.polygons(xy(list(tight.exterior.coords)))
side=sh.distance(outline,guided);edge=sh.distance(outline,obstacle)
assert side.min()>.12
# Each .30 radial screw movement implies any movement inside the pattern <= .30.
# Beyond the pattern, a rigid rotation contributes at most .30/R per mm of overhang.
H=sh.box(73.5,26,108.5,74);sled_radius=math.hypot(17.5,24)
def extra(poly):
 q=sh.get_coordinates(poly)
 return .3001*(1+np.max(sh.distance(sh.points(q),H))/sled_radius)
outside=extra(outer)
coverR=math.hypot(51,38)
# Give the bezel its own 0.30 mm nominal radial movement. The outermost
# part of the bezel is no more than hypot(8,8) mm beyond its screw pattern.
covershift=.3001*(1+math.hypot(8,8)/coverR)
out=min(post-outside,window-outside-covershift)
actual=sh.union_all(outline)
cpu_clearance=edge.min()-extra(actual)-covershift
print(len(poses),deviation,side.min(),edge.min(),out,cpu_clearance)
assert out>0 and cpu_clearance>0
# Moving USB and HY plug relative to the controller. Hold the faceplate and chassis nominal. Restrict USB sweep to the housing XY extent.
# Test a bounding box including allowed translation of the controller in its sled and
# motion of the sled relative to its own ideal screw axes.
def test_plug(label,coords):
 x0,y0,z0,x1,y1,z1=coords
 poly=sh.box(x0,y0,x1,y1)
 poses_plug=xy(list(poly.exterior.coords))
 bounds=sh.polygons(poses_plug)
 clearance=extra(sh.box(*sh.total_bounds(bounds)))+covershift
 limits=sh.total_bounds(bounds)+np.array([-1,-1,1,1])*clearance
 gauge=box([limits[0],limits[1],z0],[limits[2],limits[3],z1])
 errors=clear([{'swept gauge':gauge},{'bezel':face,'case':body,'other tray':rad}])
 assert not errors,errors
 # Local plug vs the moving sled, using just the relative-to-sled motion.
 b=sh.total_bounds(bounds)
 assert not clear([{'plug':box([b[0],b[1],z0],[b[2],b[3],z1])},{'sled':lcd}])
 return f'PASS  {label}. Enlarged case gauge X {limits[0]:.2f} to {limits[2]:.2f} mm.'
log=['StickC-Plus2 and sled / mm','',
'Assume the reference 24 x 48 x 13.5 controller, round 2.6 mm clearance bores and concentric 2.0 mm bolts.',
'Use a 24 x 48 prism including its square outer corners. The actual back and rounded corners remove material.',
'Controller offsets are relative to the midpoint of the two inserts. These are test cases for careful centring,',
'not manufacturing tolerances. The cover may move within the four 3.6 mm holes on 3.0 mm screws. Leads disconnected.',
'',
f'{len(poses):,} poses. 13 x 13 translations from -0.15 to +0.15 mm and 17 rotations from -0.40 to +0.40 degrees.',
f'PASS  Largest displacement at either insert {deviation:.3f} mm within 0.30 mm radial screw clearance.',
f'PASS  Smallest guide gap {side.min():.3f} mm over the sampled controller placements. Nominal {guide_origin:.3f} mm.',
'',
'Project all chassis features above the mounting plane and the whole installed faceplate into XY.',
'Bound any rigid shift of the sled within its four ideal mounting holes using the same convex-hull',
'argument as the keeper study. Check the vertical removal column continuously by projection.',
f'PASS  Nominal sled clearance to upper corner post {post:.3f} mm, to the service opening {window:.3f} mm.',
f'PASS  Allow {outside:.3f} mm sled motion and {covershift:.3f} mm bezel motion. Calculated removal gap {out:.3f} mm minimum.',
f'PASS  Controller clearance in that column at least {cpu_clearance:.3f} mm, including both modeled shifts.',
test_plug('HY2.0 plug, including a 6 mm withdrawal',[85,13.2,11.02,97,26,15.97]),
test_plug('USB-C 16 x 8 plug, W1 removed',[83,-5,14.575,99,26,22.575]),
'',
'No print shrinkage or error, plug variation, tilt out of plane, cable stiffness, movement of the',
'operator or forces are included. Use the supplied sled and a real plug for an unpowered fit check before assembly.']
(d/'Checks/Controller.txt').write_text('\n'.join(log)+'\n',encoding='utf8')
print(*log[-7:-3],sep='\n')
