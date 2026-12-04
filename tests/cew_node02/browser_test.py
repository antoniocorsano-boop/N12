from pathlib import Path
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='/mnt/data'))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/CEW_NODE02_VISUAL_REVIEW.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
 page.set_content(Path('/mnt/data/CEW_NODE02_VISUAL_REVIEW.html').read_text(encoding='utf-8'),wait_until='load')
 assert page.locator('#selection').inner_text()=='Pilastro 32'
 assert page.locator('[data-edge]').count()==2
 assert '6,25 m' in page.locator('#relations').inner_text()
 assert '4,95 m' in page.locator('#relations').inner_text()
 assert page.locator('[data-node="32"]').get_attribute('aria-pressed')=='true'
 page.locator('[data-node="31"]').click()
 assert page.locator('#selection').inner_text()=='Pilastro 31'
 assert page.locator('[data-edge]').count()==1
 assert page.locator('[data-edge="SG-T02-02"]').count()==1
 page.locator('[data-node="33"]').click()
 assert page.locator('#selection').inner_text()=='Pilastro 33'
 assert page.locator('[data-edge]').count()==1
 assert page.locator('[data-edge="SG-T02-01"]').count()==1
 page.locator('#reset').click()
 assert page.locator('#selection').inner_text()=='Pilastro 32'
 assert page.locator('[data-edge]').count()==2
 assert page.locator('img').evaluate('(img)=>img.complete && img.naturalWidth>0')
 assert not page.locator('body').evaluate('(el)=>el.scrollWidth>window.innerWidth+2')
 page.screenshot(path='/mnt/data/CEW_NODE02_MOBILE_PROOF.png',full_page=True)
 print('MOBILE_BROWER_PASS: 31 -> 33 -> 32; original derivative loaded, no horizontal overflow')
 desktop=browser.new_page(viewport={'width':1200,'height':810})
 desktop.set_content(Path('/mnt/data/CEW_NODE02_VISUAL_REVIEW.html').read_text(encoding='utf-8'),wait_until='load')
 assert desktop.locator('[data-edge]').count()==2
 desktop.screenshot(path='/mnt/data/CEW_NODE02_DESKTOP_PROOF.png',full_page=True)
 print('DESKTOP_BROWSER_PASS: initial two relations')
 browser.close()
server.shutdown()