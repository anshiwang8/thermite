import trimesh as t,numpy as np
from pathlib import Path
out=Path('outputs/Thermite-V3/Print')
for source,target,vol in [('Housing','01-Press-base',14370.21021),('Keeper','05-Keeper-print-two',913.689)]:
 m=t.load('work/mesh/'+source+'.stl');m.apply_translation(-m.bounds[0]);m.export(out/(target+'.stl'));assert abs(m.volume-vol)/vol<.001
for f in out.glob('*stl'):
 m=t.load(f)
 assert m.is_volume and m.is_watertight and np.min(m.vertices)>-.00001
 print(f.name,len(m.faces),m.extents.round(4),m.volume.round(4))
