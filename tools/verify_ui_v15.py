"""Independent mobile UI regression checks for v15.
Uses isolated test browser, no existing child's data. Requires playwright and Chromium.
"""
import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
PASS=[]; FAIL=[]
def check(name,cond,details=''):
    (PASS if cond else FAIL).append(name)
    print(('PASS ' if cond else 'FAIL ')+name, '' if cond else details, flush=True)
def visible_layout(page, selector):
    return page.evaluate("""s => [...document.querySelectorAll(s)].map(e=>{
        const r=e.getBoundingClientRect(); return {top:r.top,bottom:r.bottom,h:r.height,w:r.width};
    })""",selector)
def choices_fit(page, selector):
    items=visible_layout(page,selector)
    return bool(items) and all(item['h']>=44 and item['top']>=0 and item['bottom']<=page.viewport_size['height']-4 for item in items),items
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--chromium');ap.add_argument('--shots-dir');args=ap.parse_args()
    shots=Path(args.shots_dir) if args.shots_dir else None
    if shots: shots.mkdir(parents=True,exist_ok=True)
    srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/'
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=args.chromium,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server','--autoplay-policy=no-user-gesture-required'])
            for w,h in [(360,640),(320,568),(390,844)]:
                c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,service_workers='block')
                pg=c.new_page(); errors=[]; pg.on('pageerror',lambda e:errors.append(str(e)))
                pg.goto(url,wait_until='load');pg.locator('#edu-free-open').click()
                prefix=f'{w}x{h} '
                def shot(name):
                    if shots: pg.screenshot(path=str(shots/f'{w}-{name}.png'))
                def tab(s):
                    pg.locator(f'.subject-tab[data-subject="{s}"]').click();pg.evaluate('window.scrollTo(0,0)')
                def dock_hidden():
                    return not pg.locator('.dock').is_visible()
                for subject, label in [('ma','수학'),('en','영어'),('play','놀이'),('ko','국어')]:
                    tab(subject)
                    text=pg.locator('#continue-sub').inner_text()
                    check(prefix+subject+' CTA targets selected subject',text.startswith(label+' ·'),text)
                tab('ma')
                titles=pg.evaluate("""()=>[...document.querySelectorAll('#ma-modes .ma-group.is-mine .ma-unit-title')].map(e=>({text:e.textContent,lines:e.getBoundingClientRect().height/parseFloat(getComputedStyle(e).lineHeight),width:e.getBoundingClientRect().width}))""")
                check(prefix+'math unit titles readable within two lines',bool(titles) and all(t['lines']<=2.05 for t in titles),titles)
                shot('math-home')
                # Verify the actual button action, not just label. Use direct unit if old behavior fails.
                pg.locator('#continue-cta').click()
                correct=pg.locator('#ma-play').is_visible()
                check(prefix+'math CTA opens math lesson',correct)
                if not correct:
                    for sel in ('#btn-quit','#ma-btn-quit','#en-btn-quit','#pg-btn-quit','#ko-btn-quit'):
                        if pg.locator(sel).is_visible():pg.locator(sel).click();break
                    tab('ma');pg.locator('#ma-modes .ma-unit').first.click()
                check(prefix+'math lesson focus mode hides dock',dock_hidden())
                fit,items=choices_fit(pg,'#ma-choices button')
                check(prefix+'math choices all fit, >=44px',fit,items)
                shot('math-question')
                pg.locator('#ma-choices button').first.click()
                nextbox=pg.locator('#btn-next').bounding_box()
                check(prefix+'answer next button at bottom, not above unused dock',nextbox is not None and h-(nextbox['y']+nextbox['height'])<=24,nextbox)
                shot('math-feedback')
                pg.locator('#ma-btn-quit').click()
                check(prefix+'dock restored on home',pg.locator('.dock').is_visible())
                tab('en');pg.locator('#en-learn-pic').click()
                pg.wait_for_timeout(250)
                check(prefix+'English lesson focus mode',dock_hidden())
                fit,items=choices_fit(pg,'#en-choices button')
                check(prefix+'English choices all fit, >=44px',fit,items)
                shot('english-question');pg.locator('#en-btn-quit').click()
                tab('ko');pg.locator('[data-ko-mode="quiz"]').click()
                check(prefix+'Korean lesson focus mode',dock_hidden())
                check(prefix+'Korean listen comes before answer choices',pg.evaluate("()=>!!(document.querySelector('#btn-listen').compareDocumentPosition(document.querySelector('#choices'))&Node.DOCUMENT_POSITION_FOLLOWING)"))
                fit,items=choices_fit(pg,'#choices button')
                check(prefix+'Korean choices all fit, >=44px',fit,items)
                shot('korean-question');pg.locator('#btn-quit').click()
                tab('play');pg.locator('#play-card-story').click();pg.wait_for_timeout(300)
                prompt=pg.locator('#pg-prompt').bounding_box()
                card=pg.locator('.pg-story-card').first.bounding_box()
                check(prefix+'story instruction precedes interactive cards',prompt is not None and card is not None and prompt['y']+prompt['height']<=card['y']+1,[prompt,card])
                check(prefix+'play lesson focus mode',dock_hidden())
                shot('story-question');pg.locator('#pg-btn-quit').click()
                pg.locator('.dock-btn[data-tab="dex"]').click()
                drawer=pg.locator('#dex-filters')
                check(prefix+'collection opens with filters collapsed',drawer.count()==1 and drawer.evaluate("e=>e.tagName==='DETAILS'&&!e.open"))
                if drawer.count():
                    drawer.locator('summary').click()
                pg.locator('[data-fstate="learning"]').click()
                check(prefix+'collection filter remains selected and controls available',pg.locator('[data-fstate="learning"]').get_attribute('aria-pressed')=='true' and pg.locator('[data-fstate="learning"]').is_visible())
                pg.locator('[data-fstate="all"]').click()
                shot('collection')
                pg.locator('.dock-btn[data-tab="records"]').click()
                check(prefix+'parent page title matches navigation',pg.locator('#view-records .page-title').inner_text()=='보호자')
                shot('parent')
                check(prefix+'protected parent shortcuts not shown before gate',pg.locator('[data-parent-jump]').count()==0)
                pg.locator('[data-d-gate="56"]').click()
                shortcuts=pg.locator('[data-parent-jump]')
                check(prefix+'parent quick links to kid, weekly, backup, settings',shortcuts.count()==4)
                if shortcuts.count():
                    pg.locator('[data-parent-jump="d-settings"]').click()
                    pg.wait_for_timeout(200)
                    r=pg.locator('#d-settings').bounding_box()
                    check(prefix+'settings jump actually reaches visible controls',r is not None and r['y']>=-1 and r['y']<h-100,r)
                else: check(prefix+'settings jump actually reaches visible controls',False)
                pg.locator('.dock-btn[data-tab="today"]').click();pg.locator('#d-child-chip').click()
                check(prefix+'profile dialog moves keyboard focus inside',pg.evaluate("()=>document.querySelector('.ps-panel').contains(document.activeElement)"))
                for _ in range(12): pg.keyboard.press('Tab')
                check(prefix+'profile dialog contains tab navigation',pg.evaluate("()=>document.querySelector('.ps-panel').contains(document.activeElement)"))
                pg.keyboard.press('Escape')
                check(prefix+'Escape closes profile and returns focus',pg.locator('#profile-sheet').is_hidden() and pg.evaluate("()=>document.activeElement.id==='d-child-chip'"))
                check(prefix+'no horizontal overflow / page errors',pg.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors,errors)
                c.close()
            # Real dark-mode rendering and primary-action contrast.
            c=b.new_context(viewport={'width':360,'height':640},color_scheme='dark',service_workers='block')
            pg=c.new_page();pg.goto(url,wait_until='load');pg.locator('#edu-free-open').click()
            for code in ('ko','ma','en','play'):
                pg.locator(f'.subject-tab[data-subject="{code}"]').click()
                pg.wait_for_timeout(220)
                ratio=pg.evaluate("""()=>{
                    const s=getComputedStyle(document.querySelector('#continue-cta'));
                    const color=x=>x.match(/\d+(?:\.\d+)?/g).slice(0,3).map(Number);
                    const lum=a=>a.map(x=>x/255).map(x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4)).reduce((sum,x,i)=>sum+x*[.2126,.7152,.0722][i],0);
                    const l=[lum(color(s.color)),lum(color(s.backgroundColor))].sort((x,y)=>y-x);
                    return (l[0]+.05)/(l[1]+.05);
                }""")
                check('dark '+code+' primary-action text contrast >=4.5:1',ratio>=4.5,ratio)
            if shots: pg.screenshot(path=str(shots/'dark-play-home.png'))
            c.close();b.close()
    finally:
        srv.shutdown();srv.server_close()
    print(f'{len(PASS)}/{len(PASS)+len(FAIL)} passed')
    if FAIL: raise SystemExit(1)
if __name__=='__main__':main()
