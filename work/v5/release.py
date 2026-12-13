from pathlib import Path
from collections import Counter
import zipfile, json, hashlib, re, csv, subprocess,sys
import pypdf, pymupdf
from PIL import Image
from urllib.parse import unquote
top=Path('outputs/Thermite-V5').resolve()
known=Path('work/v5/build').resolve()
manifest='SHA256SUMS.txt'
archive=top.with_suffix('.zip')
def sha(data):return hashlib.sha256(data).hexdigest()
def paths(root):
 return {f.relative_to(root).as_posix():f for f in sorted(root.rglob('*')) if f.is_file()}
def check(root,generate=False):
 files=paths(root)
 assert len(files)>100
 assert len(files)==len(set(k.lower() for k in files))
 assert all(not f.is_symlink() for f in files.values())
 assert not any(any(t in k.lower() for t in ['~','__pycache__','.pyc','oldversions','lock','.pio','.kicad_prl','.bak','thumbs.db','desktop.ini','gcode','.exe','.pdb','.wasm']) for k in files)
 assert all(f.stat().st_size>0 for f in files.values())
 sizes=Counter(f.suffix for f in files.values())
 for typ,num in {'stl':13,'3mf':3,'step':6,'iam':1,'ipt':21,'kicad_mod':9,'pdf':2,'png':5,'bin':1,'csv':3,'html':2}.items():assert sizes['.'+typ]==num
 def read(name):return files[name].read_text(encoding='utf-8-sig')
 nlinks=0
 for k,f in files.items():
  if f.suffix=='.md':
   for a in re.findall(r'\]\(([^\)]+)\)',read(k)):
    if a.startswith(('https://','http://')):continue
    path=(f.parent/unquote(a.split('#')[0])).resolve()
    assert root in path.parents and (path.exists() or path==root/manifest and generate),(k,a)
    nlinks+=1
  if f.suffix not in {'.iam','.ipt'}:assert not re.search(rb'[a-z]:[\\/]+Users[\\/]',f.read_bytes(),re.I),k
  if f.suffix=='.png':
   with Image.open(f) as im:
    assert min(im.size)>=620
    im.verify()
  if f.suffix in {'.zip','.3mf'}:
   with zipfile.ZipFile(f) as z:
    assert len(z.namelist())==len(set(z.namelist()))
    assert z.testzip() is None
    assert all(not Path(g).is_absolute() and '..' not in Path(g).parts for g in z.namelist())
  if f.suffix=='.step':
   raw=f.read_bytes()
   assert b'ISO-10303-21;' in raw[:64] and b'END-ISO-10303-21;' in raw[-256:]
  if f.suffix=='.html':
   page=read(k)
   assert page.lower().count('</html>')==1 and not re.search(r'(?:href|src)="https?://',page)
   assert not any(marker in page for marker in ['@CATALOG@','@MESH@','@@open@@'])
  if f.suffix=='.py':compile(read(k),k,'exec')
 assert 'SIMULATED DATA' in read('Phone-preview.html') and 'SIMULATED DATA' not in read('Firmware/src/phone.h')
 for k,nrow,ncol in [('Electronics/Parts.csv',31,5),('Electronics/Harness-reference.csv',9,5),('Engineering/Bench-record.csv',28,6)]:
  with files[k].open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
  assert len(rows)==nrow and all(len(r)==ncol for r in rows),k
  if 'record' in k:assert all(a[3:]==['','Untested',''] for a in rows[1:])
  elif 'Parts.csv' in k:
   qty={r[0]:int(r[1]) for r in rows[1:]}
   assert sum(qty[x] for x in ['H1 H2 H3 H4','Sled screws','Controller bolts','Keeper screws','Faceplate screws'])==18
   assert qty['Wall pins']==4
   assert all(qty['Print 0'+str(i)]==1 for i in range(1,7))
  else:
   assert len(set(r[0] for r in rows[1:]))==8
   assert all(float(r[-1])>=3 for r in rows[1:])
 e=root/'Electronics'
 for k in ['Thermite.kicad_pro']:json.loads(read('Electronics/'+k))
 for lib in ['fp-lib-table','sym-lib-table']:
  x=re.findall(r'"\$\{KIPRJMOD\}/([^"]+)"',read('Electronics/'+lib))
  assert x and all((e/a).exists() for a in x)
 models=set(re.findall(r'\(model "([^"]+)"',read('Electronics/Thermite.kicad_pcb')))
 assert len(models)==9
 deps=Path('C:/Program Files/KiCad/10.0/share/kicad/3dmodels')
 for m in models:
  assert Path(m.replace('${KIPRJMOD}',str(e)).replace('${KICAD10_3DMODEL_DIR}',str(deps))).is_file(),m
 for k,keys in [('Electronics/Schematic.pdf',['THERMITE','AP2112','K016-P2']),('Print/Full-size-fit.pdf',['100 mm','9.4','Rd-03D_V2'])]:
  r=pypdf.PdfReader(files[k]);assert not r.is_encrypted and len(r.pages)==1
  with pymupdf.open(files[k]) as pdf:
   txt=pdf[0].get_text()
   assert all(v in txt for v in keys),(k,[v for v in keys if v not in txt])
   pix=pdf[0].get_pixmap(matrix=pymupdf.Matrix(.5,.5))
   assert len(set(pix.samples))>8
 checks=read('Checks/README.md')
 for name in files:
  if name.startswith('Checks/') and not name.endswith('README.md'):assert '('+name[7:]+')' in checks,name
 for k,s in [('Assembly.txt','constraints 99 bad 0'),('STEP-roundtrip.txt','Bodies 330 open 0'),('Controller.txt','2,873 poses'),('Service.txt','Controller + sled'),('Board.rpt','Found 0 DRC violations'),('Electrical.rpt','Errors 0  Warnings 0'),('Registration.txt','0.202 mm'),('Slicing.txt','15.49'),('Compatibility.txt','NO_EVIDENCE'),('Display.txt','40/40'),('Viewer.txt','26 mm'),('Desktop-open.txt','outside references 0')]:
  assert s in read('Checks/'+k),k
 image=sha(files['Firmware/Thermite-V5-K016-P2.bin'].read_bytes())
 assert image in read('Checks/Image.txt') and image.upper() in read('Checks/Firmware.txt')
 for script,args in [('tests/image.py',[]),('bench.py',['--self-test'])]:
  run=subprocess.run([sys.executable,'-B',str(root/'Firmware'/script)]+args,capture_output=True,check=True)
  assert b'PASS' in run.stdout
 print('PASS  Documents, plots, tests, assemblies, assets and hardware inventory.',nlinks,'local links.',len(models),'KiCad model paths.')
 inventory=''.join(sha(files[k].read_bytes())+'  '+k+'\n' for k in sorted(files) if k!=manifest)
 if generate:(root/manifest).write_bytes(inventory.encode())
 assert (root/manifest).read_bytes()==inventory.encode()
 subprocess.run([sys.executable,'-B',root/'Checks/verify.py'],check=True)
 return {k:sha(f.read_bytes())for k,f in paths(root).items()}
if __name__=='__main__':
 inv=check(top,True)
 if '--package' not in sys.argv:sys.exit(0)
 assert not archive.exists(),archive
 stage=known/'extracted'
 stage.mkdir(exist_ok=False)
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=7,allowZip64=False) as z:
  for k in sorted(inv):z.write(top/k,top.name+'/'+k)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  assert z.namelist()==[top.name+'/'+k for k in sorted(inv)]
  for k,h in inv.items():assert sha(z.read(top.name+'/'+k))==h,k
  z.extractall(stage)
 assert check(stage/top.name)==inv
 print('Verified archive',len(inv),'files',archive.stat().st_size,'bytes')
 print('SHA-256',sha(archive.read_bytes()))
