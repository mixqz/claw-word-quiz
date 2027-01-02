"""Actual v24 mobile UI checks with synthetic records; never touch real profiles."""
import functools, os, threading, json
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
def act(p,name,val=None):
 sel=f'#edu-screen [data-edu-action="{name}"]'+(f'[data-val="{val}"]' if val is not None else '')
 p.locator(sel).first.click(timeout=3500)
def state(p):return p.evaluate('CWQCurriculum.load(localStorage.getItem(CWQCurriculum.KEY))')
def current(p):return p.evaluate('CWQCurriculum.current(CWQCurriculum.load(localStorage.getItem(CWQCurriculum.KEY)))')
def begin(p,id,variant=None):
 p.evaluate("""([id,variant])=>{const E=CWQCurriculum,D=CWQCurriculumData,day=E.dayKey();let s=E.start(E.empty(),id,day);
 if(variant){let idx=D.byId[id].variants.findIndex(x=>x.id===variant);if(idx<0)throw Error(variant);
 if(s.session.indices.includes(idx)){const at=s.session.indices.indexOf(idx);[s.session.indices[6],s.session.indices[at]]=[s.session.indices[at],s.session.indices[6]];}else s.session.indices[6]=idx;
 while(s.session.at<6){let q=E.current(s);if(q.phase!=='model')s=E.answer(s,q.item.answer,{audioReady:true});s=E.next(s,day);}
 }
 localStorage.setItem(E.KEY,JSON.stringify(s));}""",[id,variant])
 p.reload(wait_until='load');p.locator('#edu-start').click()
def art(p,sel,n):
 p.wait_for_function("""([s,n])=>{const xs=[...document.querySelectorAll(s)];return xs.length===n&&xs.every(x=>x.complete&&x.naturalWidth===384&&x.closest('.edu-art-ready'))}""",arg=[sel,n],timeout=8000)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CWQ_CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
  for w,h,dark in [(320,568,False),(390,844,True)]:
   c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,service_workers='allow',color_scheme='dark' if dark else 'light')
   p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,wait_until='load')
   begin(p,'play-story','story-4');q=current(p)['item'];art(p,'.edu-tile .edu-art-img',3)
   assert p.locator('.edu-tile img[src$="shoes_wear_fixed.webp"]').count()==1
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   shot=os.environ.get('CWQ_V24_SHOTS')
   if shot:Path(shot).mkdir(parents=True,exist_ok=True);p.screenshot(path=str(Path(shot)/f'story-{w}.png'),full_page=True)
   for a in q['answer']:act(p,'tile',q['options'].index(a))
   act(p,'check');assert current(p)['response']['ok']
   for l,id,asset in [('ko-reading','read-8','read_pencil'),('play-safety','safe-why-10','safety_glass_fixed')]:
    begin(p,l,id);q=current(p)['item'];assert p.locator('.edu-art-img').count()==0;act(p,'choose',q['options'].index(q['answer']));art(p,'.edu-feedback-art .edu-art-img',1)
    illustration=p.locator(f'.edu-feedback-art img[src$="{asset}.webp"]');assert illustration.count()==1
    assert illustration.bounding_box()['width']>=128,asset
    assert current(p)['response']['ok'];assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    if shot:p.screenshot(path=str(Path(shot)/f'{asset}-{w}.png'),full_page=True)
   for l,id in [('en-sentence','sentence-s6'),('en-sentence','sentence-s7'),('en-sentence','sentence-s9'),('en-text-read','en-text-11')]:
    begin(p,l,id);q=current(p)['item'];art(p,'.edu-choice .edu-art-img',3)
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert all(x['height']>=44 for x in [e.bounding_box() for e in p.locator('.edu-choice').all()])
    # Audio-gated sentence cards require the explicit hearing event rather than fake answer state.
    if l=='en-text-read':act(p,'choose',q['options'].index(q['answer']));assert current(p)['response']['ok']
   begin(p,'en-text-read','en-text-11')
   p.evaluate('navigator.serviceWorker.ready');p.reload(wait_until='load');p.locator('#edu-start').click();p.wait_for_function('!!navigator.serviceWorker.controller')
   assert p.evaluate("async()=> (await (await caches.open('mallang-word-quiz-v24')).keys()).filter(r=>r.url.includes('/assets/pickle-v24/')).length")==47
   c.set_offline(True);p.reload(wait_until='load');p.locator('#edu-start').click();art(p,'.edu-choice .edu-art-img',3)
   assert not errors,errors;c.close();print('PASS',w,h,'story, safety and reading correction only, four English groups, offline')
  c=b.new_context(viewport={'width':320,'height':568},service_workers='block');p=c.new_page()
  p.route('**/assets/pickle-v24/shoes_wear_fixed.webp',lambda route:route.abort());p.goto(url,wait_until='load')
  begin(p,'play-story','story-4');q=current(p)['item']
  p.wait_for_function("Array.from(document.querySelectorAll('.edu-tile img')).every(x=>x.complete)")
  assert p.locator('.edu-story-art:not(.edu-art-ready)').count()==1
  assert p.locator('.edu-tile .edu-art-img:visible').count()==0
  assert p.locator('.edu-tile .edu-art-fallback:visible').count()==3
  for a in q['answer']:act(p,'tile',q['options'].index(a))
  act(p,'check');assert current(p)['response']['ok'];c.close();print('PASS complete story fallback when one v24 asset fails')
  b.close()
finally:srv.shutdown()
