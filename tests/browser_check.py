import os,sys,tempfile,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from playwright.sync_api import sync_playwright
def relay(route,port):
 import urllib.request,urllib.error
 r=route.request; req=urllib.request.Request(r.url.replace('http://sentinel.test','http://127.0.0.1:'+str(port)),data=r.post_data_buffer,method=r.method,headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req) as res: route.fulfill(status=res.status,content_type=res.headers['Content-Type'],body=res.read())
 except urllib.error.HTTPError as e: route.fulfill(status=e.code,content_type='application/json',body=e.read())
with tempfile.TemporaryDirectory() as d:
 server.DB=Path(d)/'browser.db';server.init();h=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=h.serve_forever,daemon=True).start()
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.route('http://sentinel.test/**', lambda route: relay(route,h.server_port));page.goto('http://sentinel.test/');page.get_by_text('Load demo (replaces data)').click();page.get_by_text('Demo loaded').wait_for();page.screenshot(path=str(server.ROOT/'docs/dashboard.png'),full_page=True);page.get_by_role('button',name='Submit complaint',exact=True).click();page.locator('[name=building]').fill('Shanti');page.locator('[name=unit]').fill('101');page.locator('[name=text]').fill('door lock broken');page.get_by_role('button',name='Submit report').click();page.get_by_text('Report saved').wait_for();page.get_by_role('button',name='Incident queue').click();page.locator('[data-save]').first.click();page.get_by_text('Decision saved').wait_for();page.get_by_role('button',name='Evidence',exact=True).click();page.get_by_text('Matched evidence graph').wait_for();page.get_by_role('button',name='Evaluation',exact=True).click();page.get_by_text('Offline evaluation').wait_for();page.get_by_role('button',name='AI assistant').click();page.locator('#aitext').fill('water issue');page.get_by_text('Generate investigation brief').click();page.get_by_text('offline ·',exact=False).wait_for();assert not errors,errors;browser.close()
 h.shutdown();h.server_close()
print('Browser smoke test passed: demo, complaint, decision, evidence, evaluation, offline AI; no JS errors.')
