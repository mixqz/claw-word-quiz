"""Exercise every curriculum -> legacy practice route in a real isolated browser.
Synthetic engine checkpoints are used only for navigation testing, never real records.
"""
import functools,os,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CWQ_CHROMIUM','/tmp/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
  c=b.new_context(viewport={'width':360,'height':640},has_touch=True,is_mobile=True,service_workers='block')
  p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(url,wait_until='load')
  routes=p.evaluate('CWQCurriculumData.skills.map(x=>({id:x.id,route:x.practice}))')
  for item in routes:
   id,route=item['id'],item['route']
   p.evaluate("""id=>{
    localStorage.clear();const E=CWQCurriculum,day=E.dayKey();let s=E.start(E.empty(),id,day);
    while(s.session){const q=E.current(s);if(q.phase!=='model')s=E.answer(s,q.item.answer,{audioReady:true});if(q.at===q.length-1)break;s=E.next(s,day);}
    localStorage.setItem(E.KEY,JSON.stringify(s));
   }""",id)
   p.reload(wait_until='load');p.locator('#edu-start').click()
   p.locator('[data-edu-action="next"]').click()
   p.locator('.edu-result').wait_for(state='visible')
   saved=p.evaluate("localStorage.getItem('cwq_curriculum_v1')")
   p.locator('[data-edu-action="related"]').click()
   if route['sub']=='ma':target='#ma-play'
   elif route['sub']=='en':target='#en-play'
   elif route['sub']=='play':target='#pg-play'
   else:target='#ko-readlist' if route['learn']=='read' else '#screen-play' if route['learn']=='level' else '#ko-play'
   p.locator(target).wait_for(state='visible',timeout=15000)
   state=p.evaluate("(()=>{const s=CWQ_TEST.state();return {subject:s.subject,ma:s.maRound&&s.maRound.unit,en:s.enRound&&s.enRound.mode,stage:s.enRound&&s.enRound.stage,path:s.path,last:s.lastCourse};})()")
   assert state['subject']==route['sub'],(id,state,route)
   if route['sub']=='ma':assert state['ma']==route['unit'],(id,state)
   if route['sub']=='en':assert state['en']==route['learn'],(id,state)
   if route['sub']=='ko' and route['learn']=='read':assert state['path']['tier']==route['tier'],(id,state)
   if route['sub']=='play':assert state['last']['learn']==route['learn'],(id,state)
   assert p.evaluate("localStorage.getItem('cwq_curriculum_v1')")==saved,id
   print('PASS',id,route['label'],flush=True)
  assert not errors,errors
  print('PASS all',len(routes),'real related practice routes; curriculum evidence unchanged',flush=True)
  c.close();b.close()
finally:srv.shutdown()
