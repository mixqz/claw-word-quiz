"""Actual mobile UI checks with synthetic records; never touch real profiles."""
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
  for w,h,dark in [(320,568,False),(360,640,False),(390,844,True)]:
   c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,service_workers='allow',color_scheme='dark' if dark else 'light')
   p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,wait_until='load')
   begin(p,'ma-ten');assert p.locator('.edu-ten-cell').count()==10;act(p,'next')
   q=current(p)['item']; assert q['kind']=='tenframe'
   act(p,'ten-move');assert state(p)['session']['draft'][0]=='1'
   act(p,'ten-return');assert state(p)['session']['draft'][0]=='0'
   act(p,'ten-move');p.reload(wait_until='load');p.locator('#edu-start').click();assert state(p)['session']['draft'][0]=='1'
   for _ in range(q['answer'][0]-1):act(p,'ten-move')
   assert p.locator('[data-edu-action="ten-move"]:not([disabled])').count()==0
   act(p,'ten-digit-t',1);act(p,'ten-digit-o',q['answer'][2]);act(p,'check');assert current(p)['response']['ok']
   begin(p,'ma-ten','ten-v23-8-2');q=current(p)['item']
   for _ in range(2):act(p,'ten-move')
   act(p,'ten-digit-t',1);act(p,'ten-digit-o',0)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   shot=os.environ.get('CWQ_V23_SHOTS')
   if shot:Path(shot).mkdir(parents=True,exist_ok=True);p.screenshot(path=str(Path(shot)/f'ten-{w}.png'),full_page=True)
   act(p,'check');assert current(p)['response']['ok'] and current(p)['response']['independent'];act(p,'next')
   assert state(p)['skills']['ma-ten']['last']['passed']
   begin(p,'play-story');art(p,'.edu-story-model .edu-art-img',3);act(p,'next');art(p,'.edu-tile .edu-art-img',3);q=current(p)['item']
   if shot:p.screenshot(path=str(Path(shot)/f'story-{w}.png'),full_page=True)
   for a in q['answer']:act(p,'tile',q['options'].index(a))
   act(p,'check');assert current(p)['response']['ok']
   begin(p,'ko-evidence','evidence-v23-hall');assert p.locator('.edu-art-img').count()==0;q=current(p)['item'];act(p,'choose',q['options'].index(q['answer']));art(p,'.edu-feedback-art .edu-art-img',1)
   p.evaluate('navigator.serviceWorker.ready');p.reload(wait_until='load');p.locator('#edu-start').click();p.wait_for_function('!!navigator.serviceWorker.controller');c.set_offline(True);p.reload(wait_until='load');p.locator('#edu-start').click();art(p,'.edu-feedback-art .edu-art-img',1)
   assert not errors,errors;c.close();print('PASS',w,h,'ten-frame, resume, exact-10, story, feedback-only, offline')
  # Upgrade two real synthetic profile keys through the normal first write.
  fixture=json.loads((ROOT/'tools/fixtures/curriculum-v22-synthetic-v23.json').read_text())
  c=b.new_context(viewport={'width':360,'height':640},service_workers='block',has_touch=True,is_mobile=True)
  p=c.new_page();p.goto(url,wait_until='load')
  assert p.evaluate("CWQ_TEST.d.addChild('둘째 테스트','🐻','age5')")
  p.evaluate("CWQ_TEST.d.switchChild('c1')")
  p.evaluate("f=>{localStorage.setItem('cwq_curriculum_v1',JSON.stringify(f.a));localStorage.setItem('cwq_c2_curriculum_v1',JSON.stringify(f.b));}",fixture)
  p.reload(wait_until='load')
  before=p.evaluate("localStorage.getItem('cwq_c2_curriculum_v1')")
  assert p.evaluate("JSON.parse(localStorage.getItem('cwq_curriculum_v1')).v")==1
  p.locator('#edu-map-open').click();p.locator('[data-edu-action="map-subject"][data-val="ma"]').click();p.locator('#edu-screen [data-edu-start="ma-ten"]').click()
  s=state(p);assert s['v']==2 and s['history']['skills']['ma-ten']==fixture['a']['skills']['ma-ten']
  assert s['history']['session']==fixture['a']['session']
  assert p.evaluate("localStorage.getItem('cwq_c2_curriculum_v1')")==before
  a_raw=p.evaluate("localStorage.getItem('cwq_curriculum_v1')")
  act(p,'pause');p.evaluate("CWQ_TEST.d.switchChild('c2')");p.reload(wait_until='load')
  p.locator('#edu-start').click()
  q=p.evaluate("CWQCurriculum.current(CWQCurriculum.load(localStorage.getItem('cwq_c2_curriculum_v1')))")
  assert q['item']['id']==fixture['bQuestion']
  act(p,'tile',0)
  assert p.evaluate("JSON.parse(localStorage.getItem('cwq_c2_curriculum_v1')).v")==2
  assert p.evaluate("localStorage.getItem('cwq_curriculum_v1')")==a_raw
  b_raw=p.evaluate("localStorage.getItem('cwq_c2_curriculum_v1')")
  backup=p.evaluate("CWQ_TEST.d.buildBackupJson('all')")
  assert json.loads(backup)['keys']['cwq_curriculum_v1']==a_raw
  assert json.loads(backup)['keys']['cwq_c2_curriculum_v1']==b_raw
  c.close()
  c=b.new_context(viewport={'width':360,'height':640},service_workers='block');p=c.new_page();p.goto(url,wait_until='load')
  p.locator('.dock-btn[data-tab="records"]').click(); gate=p.locator('[data-d-gate="56"]')
  if gate.is_visible():gate.click()
  p.locator('#d-backup-file').set_input_files({'name':'v23-backup.json','mimeType':'application/json','buffer':backup.encode()})
  p.locator('[data-d-import-mode="merge"]').click();p.locator('[data-d-import-apply]').click()
  assert p.evaluate("localStorage.getItem('cwq_curriculum_v1')")==a_raw
  assert p.evaluate("localStorage.getItem('cwq_c2_curriculum_v1')")==b_raw
  c.close();print('PASS v22→v23 normal save, isolated second profile, retained history, full backup restore')
  # Missing a single story card falls back coherently to text for all choices.
  c=b.new_context(viewport={'width':320,'height':568},service_workers='block');p=c.new_page()
  p.route('**/assets/pickle-v23/story_letter_post.webp',lambda route:route.abort());p.goto(url,wait_until='load')
  begin(p,'play-story');act(p,'next');q=current(p)['item']
  p.wait_for_function("Array.from(document.querySelectorAll('.edu-tile img')).every(x=>x.complete)")
  assert p.locator('.edu-story-art:not(.edu-art-ready)').count()==1
  assert p.locator('.edu-tile .edu-art-img:visible').count()==0
  assert p.locator('.edu-tile .edu-art-fallback:visible').count()==3
  for a in q['answer']:act(p,'tile',q['options'].index(a))
  act(p,'check');assert current(p)['response']['ok']
  c.close();print('PASS complete story text fallback when one image fails')
  b.close()
finally:srv.shutdown()
