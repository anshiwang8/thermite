from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 d=Path('outputs/Thermite-V5/Phone-preview.html').resolve()
 t=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 errs=[]
 t.on('pageerror',lambda e:errs.append(str(e)))
 t.goto(d.as_uri())
 t.screenshot(path='work/v5/phone.png',full_page=True)
 print(t.title(),t.locator('#title').inner_text(),errs)
 b.close()
