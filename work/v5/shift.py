from checkfit import *
import json
fset=[p.stem for p in Path(w/'mesh').glob('Radar-*.stl') if not p.stem.endswith('tray')]
comps={}
for name in fset:
 if name.endswith('0e232a'): continue
 if name.endswith('d3a032'):
  for i in range(7):comps['pad'+str(i)]=mf.Manifold.cylinder(.035,.65,quality=48).translate([5.99,18.7-2.54*i,1.2])
  comps['patches']=box((-5.2,-16,-.035),(6,15,0))
 else:comps[name]=load(name)
# Extreme outline limits are handled analytically. Shift all component envelopes by +/- 0.60 mm and check for contact.
moves=np.arange(-.6,.6001,.1);bad={}
for name,base in comps.items():
 for fixed in ['trayR','L','R']:
  stat=items[fixed];u=stat.bounding_box();b=base.translate([24,52,7.4]).bounding_box()
  if any(u[k]>=b[k+3]+(.6 if k<2 else -1e-5) or b[k]>=u[k+3]+(.6 if k<2 else -1e-5) for k in range(3)):continue
  for dx in moves:
   for dy in moves:
    z=base.translate([24+dx,52+dy,7.4])
    v=(z^stat).volume()
    if v>1e-6:
     bad.setdefault((name,fixed),[]).append([round(float(dx),3),round(float(dy),3),round(float(v),6)])
for (n,f),v in bad.items():print('INTERSECTION',n,f,len(v),'sample',v[-1])
print('Translation combinations per envelope',len(moves)**2,'colliding pairs',len(bad))

