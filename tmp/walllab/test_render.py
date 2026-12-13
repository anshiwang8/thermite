from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path('outputs/Thermite-WallLab').resolve()
with sync_playwright() as w:
 b=w.chromium.launch(channel="chrome",headless=True)
 p=b.new_page(viewport={'width':1180,'height':800})
 p.on("pageerror", lambda err: print('ERROR',err))
 p.goto((base/'Guide.html').as_uri())
 assert p.locator('#hits').text_content()=='47 / 49'
 assert p.locator('#alerts').text_content()=='2 / 12'
 assert p.locator('#range').text_content()=='50.1%'
 p.screenshot(path='tmp/walllab/guide.png')
 p.locator('#peak').fill('0')
 assert p.locator('#alerts').text_content()=='12 / 12'
 p.locator('#reset').click()
 assert p.locator('#alerts').text_content()=='2 / 12'
 print('guide', p.locator('h2').count(),'sections',p.locator('table').count(),'tables')
 for tag in p.locator("a").all():
  href=tag.get_attribute('href')
  if href.startswith('http'):continue
  file,_,hash_=href.partition('#')
  if not file:
   if not p.locator('[id="'+hash_+'"]').count():print("Missing",href)
  elif not (base/file).is_file():print("Missing file",href)
 p.set_viewport_size({'width':390,'height':840})
 p.goto((base/'Guide.html').as_uri()+'#start')
 p.evaluate("window.scrollTo(0,0)")
 print("mobile",p.evaluate("[document.documentElement.scrollWidth,innerWidth]"))
 p.screenshot(path='tmp/walllab/mobile.png')
 p.set_viewport_size({'width':1110,'height':775})
 p.goto((base/'Rebar.html').as_uri())
 print('panel widths', p.locator("img").evaluate_all("xs=>xs.map(x=>x.naturalWidth)"))
 p.screenshot(path='tmp/walllab/contrast.png')
 b.close()
