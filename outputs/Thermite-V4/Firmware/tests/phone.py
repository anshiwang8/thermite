from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json
d=Path(__file__).resolve().parents[2]
page=(d/'Firmware/src/phone.h').read_text(encoding='utf-8-sig').split('R"THERMITE(')[1].split(')THERMITE"')[0]
with sync_playwright() as p:
 b=p.chromium.launch(channel="chrome",headless=True)
 t=b.new_page(viewport={'width':390,'height':785},is_mobile=True,has_touch=True)
 errors=[]
 t.on("pageerror",lambda err:errors.append(str(err)))
 state={'ok':True,'age':100,'mv':3890,'targets':[[1,-782,1713,-16],[2,1340,3180,3]]}
 def serve(r):
  if r.request.url.endswith('/state'):
   if state.get('offline'):r.abort()
   else:r.fulfill(status=200,content_type='application/json',body=json.dumps(state))
  elif r.request.url=='http://thermite.test/':r.fulfill(status=200,content_type='text/html;charset=utf-8',body=page,headers={'Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'"})
  else:r.abort()
 t.route('http://thermite.test/**',serve)
 t.goto('http://thermite.test/')
 expect(t.locator('#status')).to_contain_text('Live')
 assert t.locator('tbody tr').count()==2 and '-0.78' in t.locator('tbody').inner_text()
 assert '3.89 V' in t.locator('#power').inner_text()
 t.locator('button').click()
 assert '-2.57' in t.locator('tbody').inner_text()
 print("PASS  Simulated live updates, two slots, voltage and unit conversion.")
 state['targets']=[]
 expect(t.locator('#empty')).to_contain_text('No targets')
 state['ok']=False
 expect(t.locator('#status')).to_contain_text('No radar data')
 assert not t.locator('tbody tr').count()
 state.update(ok=True,targets=[[3,492,1240,0]])
 expect(t.locator('#rows')).to_contain_text('T3')
 state['offline']=True
 expect(t.locator('#status')).to_contain_text('Offline')
 assert not t.locator('tbody tr').count() and '3.89' not in t.locator('#power').inner_text()
 print("PASS  Empty, expired, reconnected and network-loss states clear stale positions.")
 t.goto((d/'Phone-preview.html').resolve().as_uri())
 for size in [320,390,430]:
  t.set_viewport_size({'width':size,'height':780})
  t.wait_for_timeout(100)
  assert t.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
  if size==390:t.screenshot(path=str(Path.cwd()/'Thermite-preview-test.png'),full_page=True)
 assert not errors,errors
 print("PASS  Local preview at widths 320, 390 and 430 CSS pixels. No page errors.")
 print("Headless Chromium with simulated requests. No physical controller, radar or phone connected.")
 b.close()


