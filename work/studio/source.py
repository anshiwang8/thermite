import numpy as np,zipfile,hashlib,sys,json
from pathlib import Path
L=Path('../../outputs/Thermite-WallLab')
sys.path.insert(0,str(L.resolve()))
import frozen,replay
frozen.verify()
model=json.loads((L/'frozen_models/human.json').read_text())
file=Path('../../tmp/walllab/uwb.zip')
assert hashlib.file_digest(file.open("rb"),'md5').hexdigest()==replay.MD5
keys=['e6a6caeb9fde','cc9f077aabc3','92013abc43c5','121b04','6705d60adbdf','09418006e72d','53e368d5ce0b','cadfc74c5be8','4fc628d7086b','e7c3d64cd784','ae1146ce40d1']
raw={}
with zipfile.ZipFile(file) as z:
 for name in z.namelist():
  if 'Overlapped' in name or not name.endswith('.csv'):continue
  if name.startswith('Lying') and 'Person 6/' not in name:continue
  with z.open(name) as f:a=np.loadtxt(f,delimiter=",",max_rows=766)
  key=hashlib.sha256(a[86:].tobytes()).hexdigest()[:12]
  if key in keys:
   raw[key]=a[86:];ranges=a[0]
   print(key,name,raw[key].shape)
   r=raw[key];v=r.std(0)
   print('top',[(round(ranges[i].item(),2),'%.2e'%v[i]) for i in np.argsort(-v)[:6]],frozen.human(replay.scores(ranges,r),model))
np.savez('cache.npz',ranges=ranges,**raw)
