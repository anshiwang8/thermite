import json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,'outputs/Thermite-WallLab')
import walllab
w=Path('work/v5/build')
out=Path('outputs/Thermite-V5/Checks/Compatibility.txt')
logs=['Software integration with the local WallLab radar reader. No device or scene captures.']
def check(arg,label,frozen=False):
 r=[json.loads(l) for l in subprocess.check_output(['node','outputs/Thermite-V5/Firmware/tests/wasm.mjs',str(w/'decoder.wasm'),arg]).splitlines()]
 assert len(r)==200 and all(x['seq']==x['frame']==i//2+1 for i,x in enumerate(r))
 rows=[(i*.05,r[0] if frozen else x) for i,x in enumerate(r)]
 dest=w/(label+'.json')
 if dest.exists():dest.unlink()
 if frozen:
  try:walllab.radar(rows,10,dest,500,4000)
  except ValueError as exc:
   assert 'Insufficient fresh data' in str(exc)
   logs.append('PASS  A single repeated report fails the minimum independent-frame check.')
  else:raise RuntimeError('duplicate stream passed')
 else:
  result=walllab.radar(rows,10,dest,500,4000)
  assert result['status']==label,result
  logs.append(f'PASS  {arg}   200 polls, 100 unique frames. Reader returned {label}.')
check('--stream','TRACK')
check('--empty-stream','NO_EVIDENCE')
check('--stream','FROZEN',True)
logs.append('Test vector uses zero velocity for the occupied slot. This tests parsing only, not sensitivity.')
out.write_text('\n'.join(logs)+'\n')
print(*logs,sep='\n')
