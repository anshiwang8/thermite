"""Optional QA with Playwright and Chrome. All requests are local or simulated."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright, expect

base=Path(__file__).resolve().parent
phone=(base/'Firmware/src/phone.h').read_text(encoding='utf-8-sig').split('R"THERMITE(')[1].split(')THERMITE"')[0]
with sync_playwright() as playwright:
    browser=playwright.chromium.launch(channel="chrome",headless=True)
    t=browser.new_page(viewport={'width':390,'height':810})
    errors=[]
    t.on("pageerror",lambda err:errors.append(str(err)))
    state=dict(ok=True, frame=2450, age=100, mv=3910, targets=[[1,-782,1713,-16],[2,1300,3200,0]])
    def serve(route):
        if route.request.url.endswith('/state'):
            if state.get('offline'):
                route.abort()
            else:
                route.fulfill(status=200,content_type='application/json',body=json.dumps(state))
        elif route.request.url=='http://thermite.test/':
            route.fulfill(status=200,content_type='text/html;charset=utf-8',body=phone)
        else:
            route.abort()
    t.route('http://thermite.test/**',serve)
    t.goto('http://thermite.test/')
    expect(t.locator('#status')).to_contain_text('Live')
    assert t.locator('tbody tr').count()==2 and '-0.78' in t.locator('tbody').inner_text()
    assert '3.91 V' in t.locator('#power').inner_text()
    t.locator('button').click()
    assert '-2.57' in t.locator('tbody').inner_text()
    state.update(targets=[])
    expect(t.locator('#empty')).to_contain_text('No targets')
    state.update(ok=False)
    expect(t.locator('#status')).to_contain_text('No radar data')
    assert not t.locator('tbody tr').count()
    state.update(ok=True,targets=[[3,492,1240,0]])
    expect(t.locator('#rows')).to_contain_text('T3')
    state['offline']=True
    expect(t.locator('#status')).to_contain_text('Offline')
    assert not t.locator('tbody tr').count() and '3.91' not in t.locator('#power').inner_text()
    print("PASS Lab phone page in Chrome with mock device, two slots, units, power, blank, offline and recovery.")
    t.goto((base/'Practice.html').as_uri())
    for width in (320,390,850,1280):
        t.set_viewport_size({'width':width,'height':840})
        assert t.evaluate("document.documentElement.scrollWidth <= innerWidth"),width
    if __import__('os').getenv("LAB_SCREEN"):
        t.screenshot(path=__import__('os').environ["LAB_SCREEN"],full_page=True)
    for key,hits,alerts in [('40',47,2),('20',44,0),('vote',42,0),('30',44,1),('60',48,3)]:
        t.locator('[data-d="'+key+'"]').click()
        assert t.locator('#hit').text_content()==f'{hits} / 49'
        assert t.locator('#false').text_content()==f'{alerts} / 12'
    t.locator('#cut').fill('0')
    assert t.locator('#false').text_content()=='12 / 12'
    t.locator('#reset').click()
    t.locator('#dev').check()
    assert t.locator('#hit').text_content()=='63 / 70'
    assert t.locator('#object').text_content()=='16 / 25'
    t.locator('#joint').uncheck()
    assert t.locator('#object').text_content()=='19 / 25'
    for key,record in json.loads((base/'ResultsV2/metrics.json').read_text())["synthetic"].items():
        t.select_option("#condition",key)
        values=[int(t.locator('#'+elem).text_content()) for elem in ('change','abstain','quiet')]
        assert sum(values)==500 and values[0]==record["change"]
    assert not errors,errors
    print("PASS offline layout at 320, 390, 850 and 1280 pixels, five time rules, both Wi-Fi models and all 16 simulations.")
    browser.close()
