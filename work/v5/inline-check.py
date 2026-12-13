from pathlib import Path
from playwright.sync_api import sync_playwright
w=Path("work/v5")
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for width,theme in [(736,'light'),(320,'dark'),(736,'dark'),(320,'light')]:
  page=b.new_page(viewport={'width':width,'height':730},color_scheme=theme)
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto((w/'build/inline-frame.html').resolve().as_uri(),wait_until='domcontentloaded')
  t=page.frame_locator('iframe')
  f=t.locator('#thermite-service-5');f.wait_for(timeout=5000)
  for item in ['service','elec','closed','wall','exploded','bottomrad','toprad','open']:
   t.locator('select').select_option(item)
   a=f.locator('img:not([hidden])')
   assert a.count()==1 and a.get_attribute('data-view')==item
   assert a.evaluate("async img=>{await img.decode();return img.naturalWidth>0}")
   assert f.evaluate("el=>el.scrollWidth<=el.clientWidth+1")
   assert f.locator("output").text_content()==a.get_attribute("data-caption")
  page.screenshot(path=str(w/f'iv{width}{theme}.png'))
  print(width,theme,errors)
  page.close()
 b.close()
