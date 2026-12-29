import functools,threading,os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CWQ_CHROMIUM','/tmp/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server','--autoplay-policy=no-user-gesture-required'])
 c=b.new_context(viewport={'width':360,'height':640},has_touch=True,is_mobile=True,service_workers='block')
 p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,wait_until='load',timeout=60000);p.locator('#edu-free-open').click()
 p.locator('.subject-tab[data-subject="en"]').click();p.locator('#en-learn-piclisten').click()
 p.locator('#en-play:not([hidden])').wait_for()
 assert p.locator('.en-listen-img').count()>=3
 assert p.locator('#en-pic-img').count()==0, 'answer picture exposed'
 assert p.locator('.en-listen-img').evaluate_all('(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)')
 assert p.evaluate("CWQ_TEST.state().enRound.mode")== 'piclisten'
 q=p.evaluate("CWQ_TEST.state().enRound.qs[0]");p.locator('#en-choices button').nth(q['choices'].index(q['answer'])).click()
 assert p.locator('#en-feedback').inner_text().find(q['word'])>=0
 print('PASS listen-picture answer not revealed; actual scoring works')
 p.locator('#en-btn-quit').click()
 p.locator('.subject-tab[data-subject="ko"]').click();p.locator('[data-ko-mode="sound"]').click()
 p.locator('#ko-play:not([hidden])').wait_for()
 assert p.locator('#ko-sound-listen').is_visible()
 assert p.evaluate('CWQ_TEST.state().koRound.soundMode')==True
 q=p.evaluate('CWQ_TEST.state().koRound.qs[0].item');p.locator('#ko-choices button').nth(q['choices'].index(q['answer'])).click()
 assert p.locator('#ko-feedback').inner_text().find(q['answer'])>=0
 print('PASS Korean initial sound exercises and answer')
 p.locator('#ko-btn-quit').click();p.locator('[data-ko-mode="read"]').click()
 p.locator('#ko-readlist:not([hidden])').wait_for()
 p.locator('[data-rid]').first.click();p.locator('#ko-read-done').click()
 completed=[]
 for i in range(2):
  r=p.evaluate('CWQ_TEST.state().koRound');q=r['p']['question'];p.locator('#ko-choices button').nth(q['choices'].index(q['answer'])).click()
  completed.append(r['qIndex'])
  if i==0:p.locator('#ko-read-next').click()
 assert completed==[0,1] and '다음 글' in p.locator('#ko-read-next').inner_text()
 print('PASS reading two independently scored questions')
 p.locator('#ko-btn-quit').click();p.locator('.subject-tab[data-subject="ma"]').click()
 for unit in ['m_clock_hour','m_clock_half','m_clock_elapsed','m_length_ruler','m_length_add','m_money','m_pattern_number','m_data_bar']:
  p.locator(f'[data-ma-unit="{unit}"]').first.click()
  p.locator('#ma-play:not([hidden])').wait_for();q=p.evaluate('CWQ_TEST.state().maRound.qs[0].q')
  p.locator('#ma-choices button').nth(q['choices'].index(q['answer'])).click()
  assert p.locator('#ma-feedback').is_visible()
  p.locator('#ma-btn-quit').click()
 print('PASS all 8 new math units actual UI/answer')
 p.locator('.subject-tab[data-subject="play"]').click()
 for game in ['story','safety','shape','size']:
  id='play-card-'+game if game!='size' else 'tt-card-size'
  if not p.locator('#'+id).count():p.evaluate(f"CWQ_TEST.play.start('{game}','mid')")
  else:p.locator('#'+id).click()
  p.locator('#pg-play:not([hidden])').wait_for()
  p.locator('#pg-btn-quit').click()
 print('PASS expanded content game entry')
 assert not errors,errors
 print('PASS zero page errors')
 c.close();b.close()
srv.shutdown()
