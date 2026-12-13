# Check a conservative bound on any planar keeper displacement compatible with four ideal circular fits.
from pathlib import Path
exec((Path(__file__).with_name('sweep.py')).read_text().split('for n,r in enumerate(ends):')[0])
centres=[(x,y) for x in (11,37) for y in (37,67)]
from math import hypot
lim=.2001
R=hypot(13,15)
# Opposite registration centres are 2R apart. If their motions are <= lim, then
# ||rotation-I|| <= lim/R. Within their convex hull, affine displacement <= lim.
# Extend to each keeper region via distance to that hull.
hull=sh.box(11,37,37,67)
def bound(poly):
 pts=sh.points(sh.get_coordinates(poly))
 return lim*(1+max(sh.distance(pts,hull))/R)
report=['Keeper registration / nominal dimensions in mm','',
'Four 4.8 diameter x 0.8 tall collars locate in 5.2 diameter x 1.2 deep pockets.',
'Radial play 0.20. Depth allowance 0.40. Screw passage 2.6.',
'Repeat the 475 radar offsets and rotations from Tolerance.txt for each of the four thicknesses.',
'Also allow arbitrary rigid keeper movement consistent with four ideal, fully engaged, circular fits.',
'No part distortion, eccentric bores, print deviation, cable load, tolerance of the components or board warp.',
'',
'At the four axes, displacement is bounded by radial play. The same holds throughout their convex hull.',
'The norm of (rotation minus identity) is bounded by radial play divided by the half-diagonal of the axes.',
'Outside the hull, add that factor times distance to the hull. Intersect the board with eroded contact',
'regions to check that the keeper still bears on the board. Bound component gaps for each keeper region.',
'All checks are planar projections with the corresponding height ranges. Rounding guard of 0.0001 mm.','']
def size_at(shape,z,inner=False):
 sections=shape.slice(z).to_polygons()
 boxes=[np.r_[v.min(0),v.max(0)] for v in sections]
 sizes=[]
 for x,y in centres:
  k=[v[2]-v[0] for v in boxes if abs((v[2]+v[0])/2-x)<.02 and abs((v[3]+v[1])/2-y)<.02]
  assert k
  sizes.append(min(k) if inner else max(k))
 return np.array(sizes)
def checkcircle(region,z,v,inner=False):
 samples=size_at(region,z,inner)
 assert np.abs(samples-v).max()<.017,(z,v,samples)
checkcircle(items['trayR'],8.3,5.2)
checkcircle(items['trayR'],7.79,2.6)
checkcircle(items['trayR'],7.81,5.2)
def zone_distance(b,shapes,names):
 dist=np.inf;where=''
 for sel,poly,shift in shapes:
  if poly.is_empty:continue
  # Bounds-based culling. We only need minima within a few mm.
  for name in names:
   x,y,z,u,v,high=data[name]
   if not sel(z,high):continue
   c=cache[name]
   if sh.distance(poly,sh.box(24+x-1,52+y-1,24+u+1,52+v+1))>dist+shift+1:continue
   g=sh.distance(c,poly).min()-shift
   if g<dist:dist=g;where=name
 return dist,where
allgs=[];bearmin=[];edge=[]
for thickness,file in [(1,'Keeper-1p0'),(1.2,'Radar-keeper'),(1.4,'Keeper-1p4'),(1.6,'Keeper-1p6')]:
 g=load(file).translate([0,0,9])
 checkcircle(g,8.21,4.8)
 checkcircle(g,8.21,2.6,True)
 assert abs(g.bounding_box()[2]-8.2)<1e-5 and abs(g.bounding_box()[5]-11.4)<1e-5
 lower=outline(g,8.27)
 assert len(sh.get_parts(lower))==4
 top=outline(g,10)
 feet=outline(g,7.4+thickness+.025)-lower
 values=[]
 for p in pads:
  a=p.intersection(feet)
  core=a.buffer(-bound(a),quad_segs=32)
  v=sh.area(sh.intersection(pcb,core.intersection(base))).min()
  values.append(float(v))
 assert min(values)>.01,values
 bearmin.append(min(values))
 pieces=[]
 # Only footprints that can touch the keeper plate, its lower steps or a tray wall.
 under=lambda l,h: l<1.6+1.2-thickness-1e-5
 over=lambda l,h: h>1.6+1.2-thickness+1e-5
 pieces.append((under,wall,0.))
 for partset,height in [(top,over),(feet,under)]:
  for box0 in [hull,sh.box(0,0,60,90).difference(hull)]:
   for q in sh.get_parts(partset.intersection(box0)):
    if q.area<1e-7:continue
    pieces.append((height,q,bound(q)))
 if thickness<1.6:
  for foot in sh.get_parts(feet):
   if foot.area>.01:
    edge.append(foot.distance(wall)-bound(foot))
  assert min(edge)>.01,min(edge)
 # The annuli are outside the PCB. Their fit is set by the nominal circle constraint.
 assert lower.distance(sh.box(16,29.5,32,74.5))>2.3
 dist,name=zone_distance(thickness,pieces,[n for n in cache if data[n][2]>=0])
 allgs.append(dist)
 report.append(f'{thickness:.1f} mm   {file}')
 report.append('  Guaranteed projected overlap within these assumptions, upper / left / right, mm2   '+'  '.join(f'{v:.3f}' for v in values))
 report.append(f'  Lower bound on rear gap, mm    {dist:.3f}    {name}')
 print(*report[-3:],sep='\n')
 assert dist>.01,(dist,name)
report+=['',f'PASS  Rear feature clearance lower bound {min(allgs):.3f} mm across all four keepers within the model.',
 f'PASS  At least {min(bearmin):.3f} mm2 projected support per contact within this model.',
 f'PASS  Raised contact steps to tray edge gap lower bound {min(edge):.3f} mm for stepped keepers.',
 'A small positive model gap does not guarantee a real clearance. Fit the two printed parts without the board first.',
 'Then check all contact points with the actual unpowered module. Stop for any rubbing, tilt or pressure on components.']
print(*report[-5:],sep='\n')
Path('outputs/Thermite-V5/Checks/Registration.txt').write_text('\n'.join(report)+'\n',encoding='utf8')
