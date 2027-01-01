"""Isolated actual browser verification of Pickle art, no real learner data."""
import functools, os, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
KEY='cwq_curriculum_v1'
def act(p,a,val=None):
 sel=f'#edu-screen [data-edu-action="{a}"]'+(f'[data-val="{val}"]' if val is not None else '')
 p.locator(sel).first.click()
def current(p): return p.evaluate('CWQCurriculum.current(CWQCurriculum.load(localStorage.getItem(CWQCurriculum.KEY)))')
def begin(p,id):
 p.evaluate('''id=>{localStorage.removeItem(CWQCurriculum.KEY);const E=CWQCurriculum,s=E.start(E.empty(),id,E.dayKey()); localStorage.setItem(E.KEY,JSON.stringify(s));}''',id)
 p.reload(wait_until='load');p.locator('#edu-start').click();act(p,'next')
def art(p,selector,count):
 p.wait_for_function('''([s,n])=>{const a=[...document.querySelectorAll(s)];return a.length===n&&a.every(x=>x.complete&&x.naturalWidth===384&&x.naturalHeight===384&&x.closest('.edu-art-ready'))}''',arg=[selector,count],timeout=8000)
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CWQ_CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
  for w,h,dark in [(320,568,False),(360,640,False),(390,844,True)]:
   c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,service_workers='allow',color_scheme='dark' if dark else 'light')
   p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,wait_until='load')
   begin(p,'play-sort');q=current(p)['item'];art(p,'.edu-choice .edu-art-img',len(q['options']));
   assert p.locator('.edu-choice').count()==len(q['options']);assert all(x.split(' ',1)[1] in t for x,t in zip(q['options'],p.locator('.edu-choice').all_text_contents()));
   assert all(x['height']>=44 for x in [e.bounding_box() for e in p.locator('.edu-choice').all()]);act(p,'choose',q['options'].index(q['answer']));assert current(p)['response']['ok'];
   begin(p,'ma-count');q=current(p)['item'];art(p,'.edu-object .edu-art-img',len(q['objects']));
   for k in range(len(q['objects'])):act(p,'mark',k)
   act(p,'count-num',q['answer']);act(p,'check');assert current(p)['response']['ok'];
   begin(p,'ma-bond');q=current(p)['item'];art(p,'.edu-object .edu-art-img',q['total']);act(p,'counter',0); act(p,'tray','left');
   p.reload(wait_until='load');p.locator('#edu-start').click();art(p,'.edu-object .edu-art-img',q['total']);assert p.locator('[data-edu-action="counter"][data-tray="left"]').count()==1;
   begin(p,'ko-reading');q=current(p)['item'];assert p.locator('.edu-art-img').count()==0;act(p,'choose',q['options'].index(q['answer']));art(p,'.edu-feedback-art .edu-art-img',2);assert current(p)['response']['ok'];
   begin(p,'en-word-read');q=current(p)['item'];art(p,'.edu-choice .edu-art-img',len(q['options']));
   p.evaluate('navigator.serviceWorker.ready');p.reload(wait_until='load');p.locator('#edu-start').click();
   p.wait_for_function('!!navigator.serviceWorker.controller');c.set_offline(True);p.reload(wait_until='load');p.locator('#edu-start').click();art(p,'.edu-choice .edu-art-img',len(q['options']));assert not errors,errors
   shot=os.environ.get('CWQ_ART_SHOTS');
   if shot:Path(shot).mkdir(parents=True,exist_ok=True);p.screenshot(path=str(Path(shot)/f'word-read-{w}.png'),full_page=True)
   c.close();print(f'PASS {w}x{h} choices, counter semantics, paused state, feedback-only scenes, offline, accessibility')
  # Simulate one missing image on first online load; every option stays text-only.
  c=b.new_context(viewport={'width':320,'height':568},service_workers='block',has_touch=True,is_mobile=True)
  p=c.new_page();p.route('**/assets/pickle-v22/sort_transport_bus.webp',lambda route:route.abort());p.goto(url,wait_until='load')
  begin(p,'play-sort');q=current(p)['item'];p.wait_for_function("Array.from(document.querySelectorAll('.edu-choice img')).every(x=>x.complete)")
  assert p.locator('.edu-options-art:not(.edu-art-ready)').count()==1
  assert p.locator('.edu-choice .edu-art-img:visible').count()==0
  assert p.locator('.edu-choice .edu-art-fallback:visible').count()==len(q['options'])
  act(p,'choose',q['options'].index(q['answer']));assert current(p)['response']['ok']
  c.close();print('PASS missing image leaves all options text-only without scoring change')
  b.close()
finally:srv.shutdown()
