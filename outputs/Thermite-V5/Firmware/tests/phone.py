"""Run with Python + Playwright, a local Chrome install and the compiled decoder test executable or WASI image.
   python tests/phone.py PATH_TO_DECODER_TEST [SCREENSHOT_DIRECTORY]
"""
import json,sys,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
fw=Path(__file__).resolve().parent.parent
decoder=Path(sys.argv[1]).resolve()
screens=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None
if screens:screens.mkdir(parents=True,exist_ok=True)
page=(fw/'src/phone.h').read_text(encoding='utf-8-sig').split('R"THERMITE(')[1].split(')THERMITE"')[0]
assert 'SIMULATED DATA' not in page and 'simulate(' not in page
prefix=['node',str(fw/'tests'/'wasm.mjs')] if decoder.suffix=='.wasm' else []
fx=[json.loads(l) for l in subprocess.check_output(prefix+[str(decoder),'--json']).splitlines()]
assert len(fx)==11
csp="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"
with sync_playwright() as p:
 b=p.chromium.launch(channel="chrome",headless=True)
 t=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2)
 errors=[];external=[];held=[]
 t.on("pageerror",lambda err:errors.append(str(err)))
 t.set_default_timeout(4000)
 state=fx[0].copy()
 seq=100
 def serve(r):
  global seq
  if r.request.url=='http://192.168.4.1/state':
   if state.get('offline'):r.abort()
   elif state.get('hold'):held.append(r)
   elif state.get('broken'):r.fulfill(status=200,content_type='application/json',body='{"ok":')
   else:
    payload=state.copy()
    if not payload.pop('frozen',False):
     seq+=1
     if payload['ok']:payload['seq']=seq
    payload['frame']=payload['seq']
    r.fulfill(status=200,content_type='application/json',body=json.dumps(payload),headers={'Cache-Control':'no-store'})
  elif r.request.url=='http://192.168.4.1/':
   r.fulfill(status=200,content_type='text/html;charset=utf-8',body=page,headers={'Content-Security-Policy':csp})
  else:external.append(r.request.url);r.abort()
 t.route('**/*',serve)
 t.goto('http://192.168.4.1/')
 def title(s):expect(t.locator('#title')).to_have_text(s)
 def none():
  assert t.locator('tbody tr').count()==0 and not t.locator('#dots *').count()
  assert t.locator('#cell').text_content()=='—'
 def layout():
  assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert t.evaluate("Array.from(document.querySelectorAll('td,th,button,select')).every(v=>v.scrollWidth<=v.clientWidth+1)")
 def image(s):
  if screens:t.screenshot(path=str(screens/(s+'.png')),full_page=True)
 title('Waiting for radar');none()
 state=fx[1].copy();title('1 target')
 assert '−0.78' in t.locator('tbody').inner_text() and '1.71' in t.locator('tbody').inner_text()
 assert '−0.16' in t.locator('tbody').inner_text() and '3.89 V' in t.locator('#power').inner_text()
 assert t.locator('#cell').text_content()=='330 mm'
 t.locator('#unit').click()
 assert '−2.57' in t.locator('#rows').inner_text()
 t.locator('#mirror').click()
 assert '−2.57' not in t.locator('#rows').inner_text() and '2.57' in t.locator('#rows').inner_text()
 t.locator('#scale').click()
 assert '6.6 ft radius' in t.locator('#extent').inner_text()
 t.locator('#unit').click();t.locator('#mirror').click();t.locator('#scale').click()
 print('PASS  Exact firmware HTML + compiled decoder + synthetic HTTP. Vendor example, m/ft, X mirror and fit.')
 state=fx[2].copy();title('Report expired');none()
 state=fx[3].copy();title('3 targets')
 assert '0.00' in t.locator('#rows').inner_text() and t.locator('#dots text').count()==3
 image('live')
 t.locator('summary').click()
 for i,titleText in [(4,'No reported targets'),(5,'Check report'),(6,'Frame error'),(7,'Serial error'),(8,'Changing mode')]:
  state=fx[i].copy();title(titleText);none()
  if i==4:image('empty')
 state=fx[9].copy();title('1 target');expect(t.locator('#cmd')).to_have_text('Multi acknowledged')
 state=fx[10].copy();expect(t.locator('#cmd')).to_have_text('Timed out')
 print('PASS  Fresh zero slots, three slots with zero speed, filtering, UART fault, mode pending, ACK and timeout.')
 t.locator('summary').click()
 state=fx[3].copy();title('3 targets')
 for w,h in [(320,568),(360,740),(390,844),(430,932),(844,390),(1280,840)]:
  t.set_viewport_size({'width':w,'height':h});layout()
  state=fx[4].copy();title('No reported targets');layout()
  state=fx[3].copy();title('3 targets')
 t.set_viewport_size({'width':390,'height':844})
 state=dict(fx[3],targets=[[1,0,100,0],[2,0,100,0],[3,1,100,0]])
 expect(t.locator("#rows")).to_contain_text("0.10")
 xy=t.locator('#dots text').evaluate_all("els=>els.map(e=>[+e.getAttribute('x'),+e.getAttribute('y')])")
 assert len(xy)==3 and all((a[0]-b[0])**2+(a[1]-b[1])**2>=27**2 for i,a in enumerate(xy) for b in xy[:i]),xy
 print('PASS  Layout at 320/360/390/430/844/1280 px, portrait + landscape and overlapping near-origin tags.')
 state=dict(fx[1],seq=999999,frozen=True);title('1 target')
 title('Report expired');none();image('stale')
 state=fx[3].copy();title('3 targets')
 state={'hold':True}
 expect(t.locator('#rows tr')).to_have_count(0,timeout=1800);none()
 assert held
 state=fx[1].copy()
 for q in held:
  try:q.abort()
  except Exception:pass
 title('1 target')
 state={'offline':True};title('Device offline');none()
 state={'broken':True};title('Check device');none()
 for v in [dict(fx[1],targets=[[1,0,0,1]]),dict(fx[1],ttl=30000),dict(fx[1],targets=[[1,1,9,0],[1,0,100,1]],cell=[330,330]),dict(fx[1],targets=[['<script>',1,2,3]])]:
  state=fx[1].copy();title('1 target')
  state=v;title('Check device');none()
 state=fx[3].copy();title('3 targets')
 t.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
 title('Connecting');none()
 t.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
 title('3 targets')
 assert not errors and not external,(errors,external)
 print('PASS  Frozen sequence, stalled fetch, disconnect, malformed payloads, history restore and recovery.')
 t.close()
 t=b.new_page(viewport={'width':320,'height':720},is_mobile=True,has_touch=True)
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.route('http://**/*',lambda r:external.append(r.request.url) or r.abort())
 t.goto((fw.parent/'Phone-preview.html').as_uri())
 assert 'SIMULATED DATA' in t.locator('#preview').inner_text()
 for name,v in [('three','3 targets'),('one','1 target'),('zero','No reported targets'),('framing','Frame error'),('range','Check report'),('offline','Device offline'),('stale','Report expired')]:
  t.locator('#scene').select_option(name);title(v);layout()
  if name not in ('one','three'):none()
 assert not errors and not external,(errors,external)
 print('PASS  Seven labelled offline examples, no device traffic, no external assets, no JS exceptions.')
 b.close()
