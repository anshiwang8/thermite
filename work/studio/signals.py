"""Produce trace data for the offline simulator. Always use the frozen weights."""
from pathlib import Path
import numpy as np, json, sys, subprocess, base64, csv, hashlib
sys.path.insert(0,str(Path('../../outputs/Thermite-WallLab').resolve()))
import frozen, replay
manifest=frozen.verify()
model=json.loads((frozen.ROOT/'human.json').read_text())
cache=np.load('cache.npz')
ranges=cache['ranges']
for k in cache:
 if k!='ranges':
  assert k not in model['train_keys'] and hashlib.sha256(cache[k].tobytes()).hexdigest()[:12]==k

# x is lateral, d is distance along the wall normal, both in metres.
# Smooth acceleration on each outward/return leg, with a pause for turning.
def paths(t):
 p=(t+0.55)%10
 s=np.clip((p%5)/3.7,0,1)
 a=s*s*(3-2*s)
 f=np.where(p<5,a,1-a)
 return [(-1.45+2.90*f,1.64+0.46*f),(-.52+0*t,3.05+0*t),
         (1.44+0*t,3.31+0*t),(-1.29+0*t,.88+0*t)]
# Superimpose measured patches of temporal variation on a held-out empty stream.
# Translate each patch along the range axis following its source's horizontal range.
patches=['e7c3d64cd784','cc9f077aabc3','ae1146ce40d1','92013abc43c5']
empty='53e368d5ce0b'
def mix(pts,scale):
 x=cache[empty].copy()
 for (l,d),key,r0 in zip(pts,patches,[2,3,3,1.5]):
  tissue=cache[key]-cache[key].mean(0)
  taper=np.exp(-((ranges-r0)/.32)**4)
  for i,r in enumerate(np.hypot(l,d)):
   x[i]+=scale*np.interp(ranges-r+r0,ranges,tissue[i]*taper,left=0,right=0)
 return x
def features(x):
 y=x[:,(ranges>=.75)&(ranges<=5.5)]
 t=np.linspace(-1,1,len(y))[:,None]
 y=y-y.mean(0)
 y-=t*(t*y).sum(0)/(t*t).sum()
 # 4-frame RMS, 2-bin groups for display only.
 y=y[:,:92].reshape(170,4,46,2)
 heat=np.sqrt((y*y).mean((1,3)))
 mapped=np.clip((np.log10(heat+1e-8)+6.05)*102,0,255).astype('u1')
 row=replay.scores(ranges,x)
 ref=frozen.human(row,model)
 print('  peak %9.3f | %s | logit %+.3f'%(row['peak'],ref['decision'],ref['margin']))
 return dict(f=[row[k] for k in model['features']],ref=ref,heat=base64.b64encode(mapped.tobytes()).decode())
runs={}; feed=[]; blocks=[]
def run(key,n,src=None):
 print(key)
 p=paths(np.arange(680)/17)[:n]
 if src and n:p=[(np.zeros(680),np.full(680,3 if key=='rest' else 2.5))]
 traces=[features(cache[src])] if src else [features(mix(p,k)) for k in (1,.25,.06,0)]
 table=[np.rint(np.stack(q,1)*1000).astype(int).ravel().tolist() for q in p]
 runs[key]=dict(traces=traces,positions=table,src=src or [empty]+patches[:n],phone={})
 # Slot candidates are hypothetical. The decoder, stale timer, and report checks are V5.
 for mode in ('multi','single'):
  for stress in ('clean','still','gap','zero'):
   name=mode+stress
   blocks.append((key,name))
   for i in range(401):
    t=i/10
    j=min(679,round(t*17))
    candidates=[]
    for idx,(l,d) in enumerate(p[:(3 if mode=='multi' else 1)]):
     if stress=='zero': continue
     if stress=='still' and i>=25 and (idx or src or (t+.55)%5>4): continue
     x,y=l[j],d[j]
     v=(np.hypot(x,y)-np.hypot(l[max(j-1,0)],d[max(j-1,0)]))*17
     # Repeatable display jitter at centimetre scale, not a sensor error measurement.
     candidates+=[round(1000*x+23*np.sin(t*4+idx)),round(1000*y+25*np.cos(t*2.6+idx)),round(100*v)]
    ok=not(stress=='gap' and (70<=i<99 or 190<=i<228 or 368<=i<=400))
    feed.append(' '.join(map(str,[int(ok),i*100,len(candidates)//3,*candidates] if ok else [0,i*100,0])))
run('pair',2)
run('crowd',4)
run('standing',1,'e6a6caeb9fde')
run('rest',1,'cadfc74c5be8')
run('empty',0,empty)
run('false',0,'09418006e72d')
out=subprocess.check_output([str(Path('decode.exe').resolve())],input=('\n'.join(feed)+'\n').encode()).splitlines()
assert len(out)==len(feed)
output=iter(out)
for key,name in blocks:
 a=[]
 for i in range(401):
  f=json.loads(next(output))
  assert len(f['targets'])<=(1 if name.startswith('single') else 3)
  assert f['ok']==(not(name.endswith('gap') and (79<=i<99 or 199<=i<228 or 377<=i<=400)))
  if name.endswith('zero'):assert f['ok'] and f['targets']==[]
  if not f['ok']:assert f['targets']==[] and f['status']=='stale'
  a.append([f['seq'],f['age'],f['targets'] if f['ok'] else None])
 runs[key]['phone'][name]=a
Path('data.json').write_text(json.dumps(dict(runs=runs,model=model,hash=manifest['sha256']['human.json']),separators=(',',':')))
print('Reports verified:',len(feed))



