from playwright.sync_api import sync_playwright,expect
import json,sys
from pathlib import Path
o=Path('outputs/Thermite-V5');w=Path('work/v5')
url=(o/'Explore.html').resolve().as_uri()
def run(headless=True):
 with sync_playwright() as p:
  b=p.chromium.launch(channel="chrome",headless=True,args=['--enable-unsafe-swiftshader'])
  warnings=[];errors=[];requests=[]
  def setup(t):
   t.set_default_timeout(8000)
   t.on('pageerror',lambda e:errors.append(str(e)))
   t.on('console',lambda m:warnings.append(m.text[:160]) if m.type in ['warning','error'] else None)
   t.on('request',lambda r:requests.append(r.url[:32]) if r.url.startswith('http') else None)
  def draw(t):
   t.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))')
   assert not t.evaluate("document.documentElement.scrollWidth>innerWidth+1")
   assert t.evaluate('engine') and t.evaluate('gl.getError()')==0,(warnings,errors)
   return t.evaluate("objects().length")
  t=b.new_page(viewport={'width':1360,'height':920})
  setup(t);t.goto(url)
  try:
   print('warm-up',draw(t),warnings,errors)
   t.screenshot(path=str(w/'explore.png'),full_page=True)
   if '--initial' in sys.argv:return
   def colors():
    return t.evaluate('''()=>{const a=new Uint8Array(canvas.width*canvas.height*4);gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,a);let n=0,sum=0;for(let i=3;i<a.length;i+=388)if(a[i]){n++;sum+=a[i-1]+a[i-2]+a[i-3]}return [n,sum]}''')
   pix=[]
   for i in range(8):
    t.locator('#select button').nth(i).click()
    n=draw(t);v=colors();assert v[0]>150 and v[1]>5000,(v,i)
    pix.append(v[1]);print(i,n,v)
    if i==4:t.screenshot(path=str(w/'lift.png'),full_page=True)
    if i==2:
     t.locator('[data-dir=wall]').click();draw(t);t.screenshot(path=str(w/'flip.png'),full_page=True)
    if i not in (5,6):
     t.locator('#split').fill("100");draw(t)
     if i==4:assert t.evaluate("objects().find(i=>i.group==='cpu').t[2]")==33.8
     t.locator('#split').fill("0");draw(t)
   assert len(set(pix))==8
   t.locator('#select button').nth(0).click();draw(t)
   before=colors();t.locator('#cover').check();draw(t);assert colors()!=before
   t.locator('#cables').uncheck();t.locator('#screws').uncheck();draw(t)
   assert not t.evaluate("objects().some(i=>hardware.has(i.group)||i.group.startsWith('wire'))")
   t.locator('canvas').focus()
   t.keyboard.press('ArrowDown');t.keyboard.press('+');draw(t)
   assert t.evaluate("mag>1&&dir==='orbit'")
   t.keyboard.press('Shift+ArrowLeft');draw(t);assert t.evaluate("panX<0")
   t.keyboard.press('0');draw(t);assert t.evaluate("mag===1&&dir==='iso'&&panX===0")
   t.locator('canvas').hover(position={'x':170,'y':203})
   t.mouse.wheel(0,-153);draw(t);assert t.evaluate("mag>1&&panX>0")
   t.locator('#fit').click();draw(t);assert t.evaluate("mag===1&&panX===0&&panY===0")
   for ww in [320,390,740,850,1100]:
    t.set_viewport_size({'width':ww,'height':824});draw(t)
    if ww<830:
     t.locator('#mobile').select_option('2');draw(t)
    if ww==390:t.screenshot(path=str(w/'mobile-exp.png'),full_page=True)
   assert not errors and not requests,(errors,requests)
   print('GPU views, geometry, 26 mm lift, angles, controls, layouts PASS')
   t.close()
   f=b.new_page(viewport={'width':365,'height':778})
   setup(f)
   f.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null")
   f.goto(url)
   for i in range(8):
    f.locator('#mobile').select_option(str(i))
    assert f.locator('#alt').evaluate("async e=>{await e.decode();return e.naturalWidth>0}") and f.locator('canvas').is_hidden()
    assert f.locator('#split').is_hidden()
   print('Static fallback PASS')
   assert not errors and not requests,(errors,requests)
   (o/'Checks/Viewer.txt').write_text('PASS  Eight local 3D views in headless Chrome with WebGL 2 software rendering.\nPASS  Nonempty distinct renderings, camera, zoom, panning, component filters, slider and 26 mm service lift.\nPASS  Layouts at 320, 390, 740, 850, 1100 and 1360 px. All eight static fallbacks loaded with WebGL disabled.\nPASS  No external HTTP requests. Desktop simulation only.\n')
  finally:
   print('logs',warnings[:6],errors[:3]);b.close()
run()
