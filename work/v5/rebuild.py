import hashlib,struct,re
from pathlib import Path
d=Path('outputs/Thermite-V5')
dirs=[d/'Firmware',Path('work/v5/build/standalone/Firmware')]
for name in ['platformio.ini','normalize_build.py']+['src/'+p.name for p in (dirs[0]/'src').glob('*')]:
 assert (dirs[0]/name).read_bytes()==(dirs[1]/name).read_bytes()
dirs=[p/'.pio/build/thermite'for p in dirs]
report=['Two builds from the same sources in separate project directories, same compiler and OS.','']
for name in ['bootloader.bin','partitions.bin','firmware.bin']:
 a,b=[(p/name).read_bytes() for p in dirs]
 diff=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
 assert len(a)==len(b)
 print(name,len(a),'bytes, differing bytes',len(diff),'framework absolute paths',len(re.findall(rb'[A-Za-z]:[\\/]+Users[\\/]',a)))
 assert not re.search(rb'[A-Za-z]:[\\/]+Users[\\/]',a)
 report.append(name+'   '+str(len(a))+' bytes')
 if not diff:report.append('  Identical SHA-256  '+hashlib.sha256(a).hexdigest())
 else:
  assert name=='firmware.bin'
  for path,image in zip(dirs,[a,b]):
   assert image[176:208]==hashlib.sha256((path/'firmware.elf').read_bytes()).digest()
   assert image[-32:]==hashlib.sha256(image[:-32]).digest()
  assert set(diff).issubset(set(range(176,208))|set(range(len(a)-33,len(a)))),(len(diff),diff[:4],diff[-8:])
  report.append('  The only differences are in the verified ELF hash, checksum and trailing image hash.')
  report.append('  All application code and all other data bytes matched.')
report+=['','PASS  Pinned environment compiled from two folders. No Windows user profile paths detected in the firmware images.',
'The merged file in this package is validated separately in Image.txt.']
(d/'Checks/Rebuild.txt').write_text('\n'.join(report)+'\n')
print('\n'.join(report[-5:]))
