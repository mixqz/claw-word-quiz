"""Real Chromium, synthetic child records only. Test actual local UI and PWA."""
import functools, json, os, threading, datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
SHOTS=os.environ.get('CWQ_EDU_SHOTS')
class H(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
KEY='cwq_curriculum_v1'
def state(p, key=KEY):
    return p.evaluate('(key)=>CWQCurriculum.load(localStorage.getItem(key))',key)
def current(p,key=KEY):
    return p.evaluate('(key)=>CWQCurriculum.current(CWQCurriculum.load(localStorage.getItem(key)))',key)
def act(p,name,val=None):
    sel='#edu-screen [data-edu-action="'+name+'"]'+('' if val is None else '[data-val="'+str(val)+'"]')
    p.locator(sel).first.click(timeout=5000)
def begin(p,id):
    p.locator('#edu-map-open').click()
    sub=p.evaluate('(id)=>CWQCurriculumData.byId[id].subject',id)
    p.locator('[data-edu-action="map-subject"][data-val="'+sub+'"]').click()
    p.locator('#edu-screen [data-edu-start="'+id+'"]').click(timeout=5000)
    assert p.locator('#edu-screen').is_visible() and not p.locator('.dock').is_visible()
def shot(p,name):
    if SHOTS:
        Path(SHOTS).mkdir(parents=True,exist_ok=True);p.screenshot(path=str(Path(SHOTS)/name),full_page=True)
def no_overflow(p):
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
def solve(p,*,key=KEY,helped=False,missing=False,full=True):
    q=current(p,key)
    if q['phase']=='model':
        act(p,'next');return
    if helped:
        act(p,'hint')
    i=q['item'];kind=i['kind']
    if i.get('audio') and not helped:
        if missing:
            act(p,'audio-help')
        else:
            act(p,'listen')
            p.locator('#edu-audio-state').get_by_text('들었어요. 이제 답을 골라요.').wait_for(timeout=22000)
    if kind=='choice':
        act(p,'choose',i['options'].index(i['answer']))
    elif kind=='tiles':
        for a in i['answer']:act(p,'tile',i['options'].index(a))
        act(p,'check')
    elif kind=='split':
        d=state(p,key)['session']['draft']
        for k in range(i['total']):
            dest='left' if k<i['answer'][0] else 'right'
            if k<len(d) and d[k]==dest:continue
            act(p,'counter',k);act(p,'tray',dest)
        act(p,'check')
    elif kind=='count':
        d=state(p,key)['session']['draft']
        for k in range(len(i['objects'])):
            if str(k) not in d:act(p,'mark',k)
        act(p,'count-num',i['answer']);act(p,'check')
    elif kind=='tenframe':
        d=state(p,key)['session']['draft']
        for _ in range(i['answer'][0]-int(d[0] if d else '0')):act(p,'ten-move',0)
        act(p,'ten-digit-t',i['answer'][1]);act(p,'ten-digit-o',i['answer'][2]);act(p,'check')
    elif kind=='clock':
        act(p,'hour',i['answer']);act(p,'check')
    else:raise AssertionError(kind)
    q2=current(p,key)
    assert q2['response'] and q2['response']['ok'], (i['id'],q2)
    if helped or missing:assert not q2['response']['independent']
    act(p,'next')
def finish(p,id,key=KEY,helped=False,missing=False):
    while current(p,key):solve(p,key=key,helped=helped,missing=missing)
    assert p.locator('.edu-result').is_visible()
    r=state(p,key)['skills'][id]
    assert r['last']['correct']==(0 if helped or missing else 3 if r['last']['mode']=='review' else 5),r
    act(p,'home')
    return r
def page(ctx):
    p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url,wait_until='load',timeout=60000)
    return p,errors
def context(browser,w=360,h=640,sw='block',dark=False):
    return browser.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,
        timezone_id='Asia/Seoul',service_workers=sw,color_scheme='dark' if dark else 'light',accept_downloads=True)
def unlock(p):
    p.locator('.dock-btn[data-tab="records"]').click()
    gate=p.locator('[data-d-gate="56"]')
    if gate.is_visible():gate.click()
    assert p.locator('#edu-parent').is_visible()
def restore(browser,data,expect):
    c=context(browser);p,errors=page(c);unlock(p)
    p.locator('#d-backup-file').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':data.encode()})
    p.locator('[data-d-import-mode="merge"]').click()
    p.locator('[data-d-import-apply]').click()
    got=p.evaluate('Object.fromEntries(Object.entries(localStorage))')
    for k,v in expect.items():assert got.get(k)==v,(k,got.get(k))
    assert not errors,errors
    c.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CWQ_CHROMIUM','/tmp/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--no-proxy-server','--autoplay-policy=no-user-gesture-required'])
    ctx=context(browser,320,568,'allow');p,errors=page(ctx)
    assert p.locator('#edu-start').is_visible()
    assert p.evaluate('localStorage.length')==0, 'opening writes to storage'
    assert p.locator('#edu-free-open').is_visible()
    assert not p.locator('#continue-cta').is_visible()
    assert p.locator('#edu-free-open').bounding_box()['y']+p.locator('#edu-free-open').bounding_box()['height'] <= p.locator('.dock').bounding_box()['y']
    p.locator('#edu-free-open').click()
    assert p.locator('#continue-cta').is_visible() and not p.locator('#edu-start').is_visible()
    p.locator('#edu-home-return').click()
    assert p.locator('#edu-start').is_visible()
    p.locator('[data-edu-subject="ma"]').click()
    assert '수학' in p.locator('#edu-start').inner_text()
    p.locator('#edu-free-open').click();assert '수학' in p.locator('#continue-sub').inner_text();p.locator('#edu-home-return').click()
    assert p.evaluate('localStorage.length')==0
    no_overflow(p);shot(p,'v19-home-320.png')
    # Partial manipulation survives refresh and is marked assisted if requested.
    begin(p,'ma-bond')
    act(p,'next');act(p,'counter',0)
    assert p.locator('.edu-tray-controls [data-edu-action="tray"]').evaluate_all("els=>els.map(el=>el.dataset.val)")==['left','pool','right']
    act(p,'tray','left')
    p.reload(wait_until='load')
    assert '이어' in p.locator('#edu-start').inner_text()
    p.locator('#edu-start').click()
    assert p.locator('[data-edu-action="counter"][data-tray="left"]').count()==1
    no_overflow(p);shot(p,'v19-bond-320.png')
    r=finish(p,'ma-bond',helped=True)
    assert not r['learned']
    print('PASS resume with actual counter placement; no dock, opening read-only, assisted excluded',flush=True)
    # Independent actual run for each of the other 15 lessons, including offline audio.
    ids=p.evaluate('CWQCurriculumData.skills.map(x=>x.id)')
    p.evaluate('navigator.serviceWorker.ready')
    p.reload(wait_until='load');p.wait_for_function('!!navigator.serviceWorker.controller')
    cache_count=p.evaluate("async()=> (await (await caches.open('mallang-word-quiz-v23')).keys()).length")
    assert cache_count==152,cache_count
    ctx.set_offline(True)
    p.reload(wait_until='load')
    assert p.locator('#edu-start').is_visible()
    for id in ids:
        if id=='ma-bond':continue
        begin(p,id)
        no_overflow(p)
        if id=='ma-multiply':assert p.locator('.edu-dot-group').count()==2
        if id=='play-data':assert p.locator('.edu-observation tbody tr').count()==3
        if id in ['ko-cv','ma-place','en-cvc','play-story','ko-reading']:shot(p,'v19-'+id+'-320.png')
        r=finish(p,id)
        assert r['learned'],(id,r)
        print('PASS offline actual full lesson',id,flush=True)
    assert len(state(p)['skills'])==len(ids)
    assert not errors,errors
    print('PASS all curriculum lessons completed in actual UI, offline learning and audio reached evidence condition',flush=True)
    # Use actual approved multi-profile controls/adapter; synthetic v18 history key
    # remains byte identical throughout upgrade and cross-profile operations.
    ctx.set_offline(False)
    p.evaluate("localStorage.setItem('cwq_sfx','0'); localStorage.setItem('cwq_test_legacy','legacy-v18-sentinel')")
    first=p.evaluate("localStorage.getItem('cwq_curriculum_v1')")
    assert p.evaluate("CWQ_TEST.d.addChild('둘째 테스트','🐻','age5')")
    p.evaluate("CWQ_TEST.d.switchChild('c2')")
    assert not p.evaluate("localStorage.getItem('cwq_c2_curriculum_v1')")
    assert p.evaluate("localStorage.getItem('cwq_curriculum_v1')")==first
    # Real initial lesson under a simulated previous day, then a fresh delayed
    # lesson on today; no manipulation of evidence to manufacture mastery.
    now=datetime.datetime.now(datetime.timezone.utc)
    p.clock.set_fixed_time(now-datetime.timedelta(days=1))
    p.reload(wait_until='load')
    begin(p,'ma-bond')
    initial=finish(p,'ma-bond','cwq_c2_curriculum_v1')
    assert initial['learned']
    p.clock.set_fixed_time(now)
    p.reload(wait_until='load')
    p.locator('.dock-btn[data-tab="review"]').click()
    p.locator('[data-edu-review="ma-bond"]').click()
    assert current(p,'cwq_c2_curriculum_v1')['phase']=='review'
    r=finish(p,'ma-bond','cwq_c2_curriculum_v1')
    assert r['delayed'] and r['learned']<r['delayed']
    assert p.evaluate("localStorage.getItem('cwq_curriculum_v1')")==first
    assert p.evaluate("localStorage.getItem('cwq_test_legacy')")=='legacy-v18-sentinel'
    unlock(p);shot(p,'v19-parent-320.png')
    assert '간격 복습 확인' in p.locator('#edu-parent').inner_text()
    p.locator('[data-edu-entry="ko"]').select_option('D')
    assert state(p,'cwq_c2_curriculum_v1')['entry']['ko']=='D'
    all_backup=p.evaluate("CWQ_TEST.d.buildBackupJson('all')")
    one_backup=p.evaluate("CWQ_TEST.d.buildBackupJson('one')")
    original=p.evaluate('Object.fromEntries(Object.entries(localStorage))')
    a=json.loads(all_backup);o=json.loads(one_backup)
    assert a['keys'][KEY]==first and a['keys']['cwq_c2_curriculum_v1']==original['cwq_c2_curriculum_v1']
    assert KEY not in o['keys'] and o['keys']['cwq_c2_curriculum_v1']==original['cwq_c2_curriculum_v1']
    restore(browser,all_backup,{KEY:first,'cwq_c2_curriculum_v1':original['cwq_c2_curriculum_v1'],'cwq_test_legacy':'legacy-v18-sentinel'})
    restore(browser,one_backup,{'cwq_c2_curriculum_v1':original['cwq_c2_curriculum_v1']})
    assert not errors,errors
    ctx.close()
    print('PASS child isolation, v18 bytes unchanged, delayed assessment, parent gate, both backups restored in fresh contexts',flush=True)
    # Explicit media failure: no independence, no wrong-answer penalty attributed to media.
    c=context(browser,360,640);p,err=page(c)
    p.route('**/en-sprite-e1.mp3',lambda route:route.abort())
    begin(p,'en-listen');act(p,'next');act(p,'listen')
    p.locator('#edu-audio-state').get_by_text('소리를 재생하지 못했어요.',exact=False).wait_for(timeout=22000)
    r=finish(p,'en-listen',missing=True)
    assert r['last']['total']==0 and r['last']['missing']==5 and not r['learned']
    assert not err,err;c.close();print('PASS actual failed audio fallback excluded from mastery',flush=True)
    # Missing audio without revealing answer: simulate next-day due review,
    # recover on the same day after the browser can play again.
    c=context(browser,360,640);p,err=page(c)
    now=datetime.datetime.now(datetime.timezone.utc)
    p.clock.set_fixed_time(now-datetime.timedelta(days=1));p.reload(wait_until='load')
    begin(p,'en-listen');initial=finish(p,'en-listen')
    p.clock.set_fixed_time(now);p.reload(wait_until='load')
    p.route('**/en-sprite-e1.mp3',lambda route:route.abort())
    p.locator('.dock-btn[data-tab="review"]').click();p.locator('[data-edu-review="en-listen"]').click()
    while current(p):
        q=current(p);act(p,'listen')
        p.locator('#edu-audio-state').get_by_text('소리를 재생하지 못했어요.',exact=False).wait_for(timeout=22000)
        act(p,'audio-defer')
        assert q['item']['feedback'] not in p.locator('.edu-feedback').inner_text()
        assert not current(p)['response']['exposed']
        act(p,'next')
    r=state(p)['skills']['en-listen'];assert r['due']==initial['due'] and r['learned']==initial['learned'] and not r['seen']
    p.unroute('**/en-sprite-e1.mp3')
    act(p,'start-again','en-listen')
    r=finish(p,'en-listen');assert r['delayed']
    assert not err,err;c.close();print('PASS missing audio same-day recovery without exposed answers',flush=True)
    c=context(browser,360,640);p,err=page(c)
    begin(p,'ma-addsub')
    while current(p):solve(p)
    old=p.evaluate("localStorage.getItem('cwq_curriculum_v1')")
    act(p,'related','ma-addsub')
    assert p.locator('#ma-play').is_visible()
    assert '더하기' in p.locator('#ma-play-chip').inner_text()
    assert p.evaluate("localStorage.getItem('cwq_curriculum_v1')")==old
    assert not err,err;c.close();print('PASS related legacy practice launches actual math unit without awarding curriculum evidence',flush=True)
    c=context(browser,320,568);p,err=page(c)
    begin(p,'ma-multiply');act(p,'next');solve(p);assert current(p)['phase']=='independent'
    act(p,'strategy');assert p.locator('.edu-strategy').is_visible()
    q=current(p);act(p,'choose',q['item']['options'].index(q['item']['answer']))
    assert not current(p)['response']['independent']
    no_overflow(p);assert not err,err;c.close()
    print('PASS strategy hint distinct from answer, excluded from evidence',flush=True)
    # Same-child multi-tab conflict and future-version data protection.
    c=context(browser);p,err=page(c)
    begin(p,'ma-count')
    other,_=page(c)
    other.evaluate("(key)=>{let s=JSON.parse(localStorage.getItem(key));s.entry.ma='E';localStorage.setItem(key,JSON.stringify(s));}",KEY)
    act(p,'next')
    assert '다른 화면에서 기록이 바뀌었어요' in p.locator('#edu-screen').inner_text()
    assert state(p)['session']['at']==0 and state(p)['entry']['ma']=='E'
    act(p,'next');assert state(p)['session']['at']==1
    future='{"v":2,"skills":{"future":{"x":1}}}'
    p.evaluate("([key,v])=>localStorage.setItem(key,v)",[KEY,future])
    p.reload(wait_until='load');p.locator('#edu-start').click()
    assert p.evaluate("(key)=>localStorage.getItem(key)",KEY)==future
    assert '기록을 보존했어요' in p.locator('#edu-home').inner_text()
    assert not err,err;c.close()
    print('PASS concurrent-tab stale state and future schema are preserved',flush=True)
    # Small, normal and dark screens + keyboard use through genuine controls.
    for w,h,dark in [(360,640,False),(390,844,True)]:
        c=context(browser,w,h,dark=dark);p,err=page(c)
        no_overflow(p);shot(p,'v19-home-'+str(w)+'.png')
        p.locator('#edu-map-open').focus();p.keyboard.press('Enter')
        assert p.locator('#edu-heading').inner_text()=='내 배움길'
        p.locator('[data-edu-action="map-subject"][data-val="ma"]').click()
        p.locator('#edu-screen [data-edu-start="ma-place"]').click()
        no_overflow(p);shot(p,'v19-place-'+str(w)+'.png')
        targets=p.locator('#edu-screen button:visible').evaluate_all('bs=>bs.map(b=>[b.getBoundingClientRect().width,b.getBoundingClientRect().height])')
        assert all(x>=44 and y>=44 for x,y in targets),targets
        assert not err,err;c.close()
    print('PASS 320 / 360 / 390 mobile layout, dark mode and keyboard entry',flush=True)
    browser.close()
srv.shutdown()
