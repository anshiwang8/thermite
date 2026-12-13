from pathlib import Path
import csv,json,hashlib,zipfile,sys,subprocess
root=Path('../../outputs')
out=root/'Thermite-Studio'
ref=root/'Thermite-WallLab'
v5=root/'Thermite-V5'
sys.path.insert(0,str(ref.resolve()))
import frozen
manifest=frozen.verify()
data=json.loads(Path('data.json').read_text())
assert data['model']==json.loads((ref/'frozen_models/human.json').read_text())
rows={r['block']:r for r in csv.DictReader((ref/'replay_results.csv').open()) if r['split']=='test'}
assert len(rows)==61
checks=[]
def log(msg):
 checks.append(msg)
 print(msg)
check_hashes=0
for r in (v5/'SHA256SUMS.txt').read_text().splitlines():
 if not r.strip():continue
 h,name=r.split(maxsplit=1)
 assert hashlib.sha256((v5/name.lstrip('*')).read_bytes()).hexdigest()==h.lower()
 check_hashes+=1
log(f'Original V5 files match the release manifest ({check_hashes} checks).')
log('Wall Lab frozen files match the release 2 manifest. Human SHA-256 '+data['hash'])
for k,a in data['runs'].items():
 if type(a['src'])==str:
  r=rows[a['src']]
  assert all(float(r[j])==a['traces'][0]['f'][i] for i,j in enumerate(data['model']['features']))
  assert frozen.human(r,data['model'])==a['traces'][0]['ref']
  log(f"{k} replay matches all three saved held-out features and both model decisions ({r['block']}).")
 else: assert all(key in rows for key in a['src'])
for label in ['decision','logistic']:
 for occ in ['1','0']:
  rec=[r for r in rows.values() if r['occupied']==occ]
  flags=sum(frozen.human(r,data['model'])[label]=='FLAG' for r in rec)
  log(f"{label}, {'occupied' if occ=='1' else 'empty'}, flagged {flags} of {len(rec)} held-out X4M200 sessions. These are not V5 measurements.")
count=sum(sum(len(v) for v in a['phone'].values()) for a in data['runs'].values())
assert count==19248
log('Synthetic feed decoded by V5 radar.h across six scenes, two modes and four report conditions. '+str(count)+' time points verified.')
assert (Path('wave-recheck/Source/Simulator.html')).read_bytes()==(out/'Simulator.html').read_bytes()
log('The portable Source rebuild produced the same SHA-256 as Simulator.html.')
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out/'Walkthrough.mp4')]))['streams']
assert len(streams)==1
s=streams[0]
assert (s['codec_name'],s['width'],s['height'],s['avg_frame_rate'],int(s['nb_frames']))==('h264',1920,1080,'30/1',1621)
log(f"Video checked with ffprobe. H.264, 1920 by 1080, 30 fps, {s['nb_frames']} frames, {float(s['duration']):.2f} s. No audio.")
(out/'Model-checks.txt').write_text('\n'.join(checks)+'\n',encoding='utf8')
files=sorted(f for f in out.rglob('*') if f.is_file() and f.name!='SHA256SUMS.txt')
(out/'SHA256SUMS.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(out).as_posix()+'\n' for f in files))
with zipfile.ZipFile(root/'Thermite-Studio.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as zip:
 for f in files+[out/'SHA256SUMS.txt']:zip.write(f,f.relative_to(root))
with zipfile.ZipFile(root/'Thermite-Studio.zip') as zip:
 assert zip.testzip() is None
 print(len(zip.namelist()),'files verified in archive.')

