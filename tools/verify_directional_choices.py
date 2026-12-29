"""Actual mobile rendering of directional choices with isolated synthetic profiles."""
import functools, os, threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def main():
    srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=os.environ.get('CWQ_CHROMIUM'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server'])
            for w,h in [(320,568),(360,640),(390,844)]:
                c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,service_workers='block')
                pg=c.new_page(); errors=[]; pg.on('pageerror',lambda e:errors.append(str(e)))
                pg.goto(f'http://127.0.0.1:{srv.server_port}/',wait_until='load')
                pg.locator('#edu-free-open').click()
                pg.locator('.subject-tab[data-subject="ma"]').click()
                unit=pg.locator('[data-ma-unit="m_compare10"]').first
                if not unit.is_visible():
                    pg.locator('#ma-modes [data-ma-group]').first.click()
                unit.click()
                count=0
                while pg.locator('#ma-play').is_visible():
                    snapshot=pg.evaluate("""()=> {
                      const svg=document.querySelector('#ma-stage svg');
                      const mid=svg.querySelector('line').getBoundingClientRect().x;
                      const dots=[...svg.querySelectorAll('circle')];
                      const buttons=[...document.querySelectorAll('#ma-choices button')];
                      return {dots:dots.map(x=>({x:x.getBoundingClientRect().x+x.getBoundingClientRect().width/2,color:x.getAttribute('fill')})),
                        mid, labels:buttons.map(x=>x.querySelector('.ma-choice-text').textContent),
                        centers:buttons.map(x=>x.getBoundingClientRect().x+x.getBoundingClientRect().width/2),
                        prompt:document.querySelector('#ma-prompt').textContent};
                    }""")
                    assert snapshot['labels']==['왼쪽','오른쪽'],snapshot
                    assert snapshot['centers'][0]<snapshot['mid']<snapshot['centers'][1],snapshot
                    assert len(set(x['color'] for x in snapshot['dots']))==1,snapshot
                    left=sum(x['x']<snapshot['mid'] for x in snapshot['dots'])
                    right=len(snapshot['dots'])-left
                    assert left!=right,snapshot
                    correct=0 if (left<right if '적을까' in snapshot['prompt'] else left>right) else 1
                    pick=correct if count%2==0 else 1-correct
                    pg.locator('#ma-choices button').nth(pick).click()
                    assert 'is-correct' in pg.locator('#ma-choices button').nth(correct).get_attribute('class')
                    if pick!=correct: assert 'is-wrong' in pg.locator('#ma-choices button').nth(pick).get_attribute('class')
                    count+=1
                    pg.locator('#btn-next').click()
                    assert count<=20
                assert count>=5 and not errors,(count,errors)
                print(f'PASS {w}x{h}: {count} actual comparison questions; physical sides, neutral dots, correct/wrong feedback',flush=True)
                c.close()
            b.close()
    finally: srv.shutdown()

if __name__=='__main__':main()
