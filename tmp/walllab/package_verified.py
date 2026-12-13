from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,subprocess,hashlib,tempfile,shutil
base=Path('outputs').resolve()
lab=base/'Thermite-WallLab'
tmp=Path('tmp/walllab').resolve()
archive=base/'Thermite-WallLab-Verified.zip'
if (lab/'Firmware/WallLab-K016-P2.bin').exists():
    image=(lab/'Firmware/WallLab-K016-P2.bin').read_bytes()
    assert hashlib.sha256(image).hexdigest().upper() in (lab/'Firmware/Build.txt').read_text()
    assert image[0x10000:]==(tmp/'build/thermite/firmware.bin').read_bytes()
with ZipFile(archive,'w',ZIP_DEFLATED,compresslevel=6) as out:
    out.writestr('OPEN FIRST.txt','Extract this archive and open Thermite-WallLab/Practice.html. See Guide.html for the software report and setup.\r\nThe Thermite-V4 folder is the original reference package. Its firmware and the Lab firmware are alternatives.\r\nNo hardware was flashed or physically tested.\r\n')
    for p in sorted(lab.rglob('*')):
        if p.is_file() and not any(k in p.parts for k in ('__pycache__','.pio')):
            out.write(p,p.relative_to(base).as_posix())
    with ZipFile(base/'Thermite-V4.zip') as old:
        for k in old.namelist():
            assert k.startswith('Thermite-V4/') and '..' not in Path(k).parts
            out.writestr(k,old.read(k))
with tempfile.TemporaryDirectory(dir=tmp) as directory:
    with ZipFile(archive) as z:
        print(archive.name,archive.stat().st_size,len(z.namelist()),'items')
        assert z.testzip() is None
        z.extractall(directory)
    test=Path(directory)/lab.name
    for name,args in [('tests',['-m','unittest','-v']),('demo',['frozen.py']),('qualification',['qualify.py','--data',tmp,'--out','recheck']),('uwb',['replay.py',tmp/'uwb.zip']),('snapshot',['snapshot.py',tmp/'uwb.zip']),('static',['static_replay.py',tmp/'static.zip']),('bench',['bench.py']),('offline',['practice.py',tmp/'uwb.zip']),('rebar',['scan_view.py',tmp/'rebar.zip','Rebar.html'])]:
        run=subprocess.run([sys.executable,'-B',*args],cwd=test,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        print(name,run.returncode,run.stdout[-125:])
        assert run.returncode==0,run.stdout
    for p in [*test.glob('*.csv'),test/'Rebar.html',test/'Practice.html']:
        assert p.read_bytes()==(lab/p.name).read_bytes(),p.name
        print('Reproduced',p.name)
    for f in ['metrics.json','stress.csv']:
        assert (test/'recheck'/f).read_bytes()==(lab/'ResultsV2'/f).read_bytes(),f
        print('Reproduced', f)
    from lxml import html
    for href in [h for filename in ['Guide.html','Practice.html'] for h in html.fromstring((test/filename).read_bytes()).xpath('//a/@href')]:
        if href.startswith(('#','https://')):continue
        assert (test/href.split('#')[0]).exists(),href
    print('All archive links resolve locally.')

print('SHA256',hashlib.sha256(archive.read_bytes()).hexdigest())

