"""Real browser: a failed spaced review keeps historical evidence and offers a fresh check."""
import datetime, functools, os, threading
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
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
  c=b.new_context(viewport={'width':360,'height':640},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',service_workers='block')
  p=c.new_page();p.goto(url);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  before=p.evaluate("""()=>{const E=CWQCurriculum,now=E.dayKey(),d=E.dayAdd(now,-14),id='ko-reading';let s=E.empty();
   function finish(s,day){while(s.session){const q=E.current(s);if(q.phase!=='model')s=E.answer(s,q.item.answer,{audioReady:true});s=E.next(s,day);}return s;}
   s=finish(E.start(s,id,d),d);const d2=s.skills[id].due;s=finish(E.start(s,id,d2),d2);localStorage.setItem(E.KEY,JSON.stringify(s));return s.skills[id];
  }""")
  p.reload(wait_until='load')
  def review(correct):
   p.locator('.dock-btn[data-tab="review"]').click()
   p.locator('[data-edu-review="ko-reading"]').click()
   while True:
    q=p.evaluate("CWQCurriculum.current(CWQCurriculum.load(localStorage.getItem(CWQCurriculum.KEY)))")
    if not q:break
    i=q['item'];idx=i['options'].index(i['answer'])
    if not correct:idx=(idx+1)%len(i['options'])
    p.locator('[data-edu-action="choose"][data-val="'+str(idx)+'"]').click()
    p.locator('[data-edu-action="next"]').click()
   return p.evaluate("CWQCurriculum.load(localStorage.getItem(CWQCurriculum.KEY)).skills['ko-reading']")
  failed=review(False)
  assert failed['learned']==before['learned'] and failed['delayed']==before['delayed'] and failed['needsPractice']
  assert '배우는 중' in p.locator('.edu-evidence').inner_text()
  p.locator('[data-edu-action="home"]').last.click()
  p.clock.set_fixed_time(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(days=1));p.reload(wait_until='load')
  recovered=review(True)
  assert recovered['learned']==before['learned'] and recovered['delayed']>before['delayed'] and not recovered['needsPractice']
  assert '간격 복습 확인' in p.locator('.edu-evidence').inner_text()
  assert not errors,errors
  print('PASS failed review preserves previous learned/delayed evidence, fresh next-day review restores current retention')
  c.close();b.close()
finally:srv.shutdown()
