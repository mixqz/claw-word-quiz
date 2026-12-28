# -*- coding: utf-8 -*-
"""v10 한국어 동화 구연 음성(ko-kr-storyteller-9) — Playwright headless 검증 (로컬 + 라이브).

확인
  - 로컬(file://) 360×640 · 390×720 · 412×780:
      · 지연 로딩(첫 로드에 CWQ_KO_AUDIO.v10 없음) · 가로 스크롤 0px · 콘솔 오류 0
      · #pg-btn-listen 다시 듣기 보임(높이 ≥44px) · 누르면 같은 스팬을 다시 재생
      · count: 문제 지시 → 그림 탭마다 "하나!"(count.1) 실제 blob 재생
      · color: 지시문(color.<id>.find) blob 재생
      · safety: 상황 질문(safety.<id>) blob 재생
      · 받아쓰기: 🔊 다시 듣기 → w.<id> blob 재생 · 🐢 느리게 0.75x
      · 읽기: 듣기 → r.<pid>.0 문장 시퀀스 blob 재생
      · sw.js CACHE mallang-word-quiz-v11
  - 라이브(https://mixqz.github.io/claw-word-quiz/) 스모크(--live):
      ko-audio-play/dict/extra.js 200 OK · sw.js v10 · 서비스워커 v10 캐시 · 실제 재생 · 콘솔 오류 0

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \\
  python3 tools/verify_ko_audio.py            # 로컬 3종 화면
  ... python3 tools/verify_ko_audio.py --live # 라이브 스모크 추가
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
LOCAL_URL = 'file://' + os.path.join(APP, 'index.html')
LIVE_URL = 'https://mixqz.github.io/claw-word-quiz/'
SHOTS = '/workspace/downloads/ko-audio-shots'
VIEWPORTS = [(360, 640), (390, 720), (412, 780)]

PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:400])


OVERFLOW_JS = r"""() => {
  const de = document.documentElement, b = document.body, sc = document.scrollingElement;
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0 };
}"""

AUDIO_JS = r"""() => {
  const C = window.CWQ_KO_AUDIO || null;
  const V = C && C.v10 ? C.v10 : null;
  const el = (window.CWQ_TEST && CWQ_TEST.koStory) ? CWQ_TEST.koStory.el() : null;
  return {
    packs: V ? Object.keys(V) : [],
    hasEl: !!el,
    src: el ? (el.getAttribute('src') || '') : '',
    t: el ? el.currentTime : -1,
    paused: el ? el.paused : null,
    rate: el ? el.playbackRate : -1,
    key: (window.CWQ_TEST && CWQ_TEST.koStory) ? CWQ_TEST.koStory.key() : null,
    span: (V && window.CWQ_TEST) ? (function(){ var k = CWQ_TEST.koStory.key(); var f = k ? CWQ_TEST.koStory.find(k) : null; return f ? f.span : null; })() : null,
  };
}"""


def audio_state(page):
    return page.evaluate(AUDIO_JS)


def wait_pack(page, pack, timeout=8000):
    page.wait_for_function("(p) => !!(window.CWQ_KO_AUDIO && CWQ_KO_AUDIO.v10 && CWQ_KO_AUDIO.v10[p])", arg=pack, timeout=timeout)


def in_span(st, span, slack=0.9):
    return bool(span) and st['src'].startswith('blob:') and st['paused'] is False and st['t'] >= span[0] - 0.05 and st['t'] <= span[1] + slack + 0.05


def ox(page, tag):
    o = page.evaluate(OVERFLOW_JS)
    check('%s 가로 스크롤 0px' % tag, o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0, o)


def run_local_vp(browser, vw, vh):
    vp = '%dx%d' % (vw, vh)
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(LOCAL_URL)
    page.wait_for_timeout(300)

    st0 = audio_state(page)
    check('%s 첫 로드: v10 팩 없음(지연 로딩 · 초기 로딩 0)' % vp, st0['packs'] == [], st0['packs'])
    sw_src = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
    check('%s sw.js CACHE mallang-word-quiz-v11 · ko-audio-*.js ASSETS 등록' % vp,
          "var CACHE = 'mallang-word-quiz-v11'" in sw_src and all(("'./%s'" % f) in sw_src for f in ('ko-audio-play.js', 'ko-audio-dict.js', 'ko-audio-extra.js')))

    # ---- 1) count — 지시 + 탭마다 "하나!" ----
    page.click('.subject-tab[data-subject="play"]')
    page.wait_for_timeout(150)
    page.click('#play-card-count')
    page.wait_for_selector('#pg-play:not([hidden])')
    wait_pack(page, 'play')
    page.wait_for_timeout(260)
    st = audio_state(page)
    key = st['key']
    check('%s count 시작: 지시문 키 %s · blob 재생 · 다시 듣기 버튼 보임/≥44px' % (vp, key),
          key == 'play.prompt.count_how' and in_span(st, st['span'])
          and page.is_visible('#pg-btn-listen') and page.locator('#pg-btn-listen').bounding_box()['height'] >= 44, st)
    ox(page, vp + ' count')
    page.screenshot(path=os.path.join(SHOTS, '%d-01-count.png' % vw))

    n_items = page.locator('#tt-count-items .tt-count-item').count()
    page.wait_for_timeout(500)
    sp1 = page.evaluate("() => CWQ_KO_AUDIO.v10.play.map['count.1']")
    page.click('#tt-count-items [data-tt-item="0"]')
    page.wait_for_timeout(140)
    st1 = audio_state(page)
    check('%s count 그림 탭 → "하나!"(count.1) 스팬 %.2f~%.2f blob 재생 (currentTime %.2f)' % (vp, sp1[0], sp1[1], st1['t']),
          in_span(st1, sp1), st1)
    if n_items >= 2:
        sp2 = page.evaluate("() => CWQ_KO_AUDIO.v10.play.map['count.2']")
        page.click('#tt-count-items [data-tt-item="1"]')
        page.wait_for_timeout(140)
        st2 = audio_state(page)
        check('%s count 두 번째 탭 → "둘!"(count.2) 스팬 blob 재생 (currentTime %.2f)' % (vp, st2['t']), in_span(st2, sp2), st2)

    # 다시 듣기 → 지시문 다시
    page.wait_for_timeout(900)
    page.click('#pg-btn-listen')
    page.wait_for_timeout(140)
    st_r = audio_state(page)
    check('%s #pg-btn-listen 다시 듣기 → count 지시문 스팬부터 다시 재생' % vp, in_span(st_r, st_r['span']) and st_r['key'] == 'play.prompt.count_how', st_r)
    page.click('#pg-btn-quit')
    page.wait_for_timeout(200)
    check('%s 그만두기 → 다시 듣기 버튼 숨김' % vp, page.is_hidden('#pg-btn-listen'))

    # ---- 2) color — 지시문 ----
    page.click('#play-card-color')
    page.wait_for_selector('#pg-play:not([hidden])')
    page.wait_for_timeout(260)
    st = audio_state(page)
    ckey = page.evaluate("() => CWQ_TEST.state().pgRound.qs[0].audioKey")
    check('%s color 시작: 지시문 %s blob 재생' % (vp, ckey),
          st['key'] == ckey and ckey.startswith('color.') and in_span(st, st['span']), st)
    ox(page, vp + ' color')
    page.screenshot(path=os.path.join(SHOTS, '%d-02-color.png' % vw))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(150)

    # ---- 3) safety — 상황 질문 ----
    page.click('#play-card-safety')
    page.wait_for_selector('#pg-play:not([hidden])')
    page.wait_for_timeout(280)
    st = audio_state(page)
    sid = page.evaluate("() => CWQ_TEST.state().pgRound.qs[0].safetyId")
    check('%s safety 시작: 상황 질문 safety.%s blob 재생' % (vp, sid),
          st['key'] == 'safety.' + sid and in_span(st, st['span']), st)
    ox(page, vp + ' safety')
    page.screenshot(path=os.path.join(SHOTS, '%d-03-safety.png' % vw))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(150)

    # ---- 4) 받아쓰기 — w.<id> ----
    page.click('.subject-tab[data-subject="ko"]')
    page.wait_for_timeout(120)
    page.click('[data-ko-mode="dict"]')
    page.wait_for_selector('#ko-play:not([hidden])')
    wait_pack(page, 'dict')
    page.wait_for_timeout(200)
    did = page.evaluate("() => CWQ_TEST.state().koRound.qs[CWQ_TEST.state().koRound.i].q.id")
    check('%s 받아쓰기: 🔊 다시 듣기 버튼 있음 · 8문제 모두 hasAudio' % vp,
          page.locator('#ko-play-word').count() == 1
          and page.evaluate("() => CWQ_TEST.state().koRound.qs.every(function(x){ return x.hasAudio; })") is True)
    page.click('#ko-play-word')
    page.wait_for_timeout(140)
    st = audio_state(page)
    wsp = page.evaluate("(id) => CWQ_KO_AUDIO.v10.dict.map['w.' + id]", did)
    check('%s 받아쓰기 다시 듣기 → w.%s (%.2f~%.2f) blob 재생 1.0x' % (vp, did, wsp[0], wsp[1]),
          in_span(st, wsp) and abs(st['rate'] - 1.0) < 1e-6, st)
    page.click('#ko-play-slow')
    page.wait_for_timeout(140)
    st = audio_state(page)
    check('%s 받아쓰기 느리게 0.75x → 같은 스팬 · rate 0.75' % vp, in_span(st, wsp) and abs(st['rate'] - 0.75) < 1e-6, st)
    ox(page, vp + ' dict')
    page.screenshot(path=os.path.join(SHOTS, '%d-04-dict.png' % vw))
    page.click('#ko-btn-quit')
    page.wait_for_timeout(150)

    # ---- 5) 읽기 — 문장 시퀀스 ----
    page.click('.subject-tab[data-subject="ko"]')
    page.wait_for_timeout(120)
    page.click('[data-ko-mode="read"]')
    page.wait_for_selector('#ko-readlist:not([hidden])')
    page.click('#ko-readlist .ko-read-card')
    page.wait_for_selector('#ko-play:not([hidden])')
    wait_pack(page, 'extra')
    page.wait_for_timeout(220)
    pid = page.evaluate("() => CWQ_TEST.state().koRound.p.id")
    page.click('#ko-read-play')
    page.wait_for_timeout(160)
    st = audio_state(page)
    rsp = page.evaluate("(id) => CWQ_KO_AUDIO.v10.extra.map['r.' + id + '.0']", pid)
    check('%s 읽기 듣기 → r.%s.0 문장 blob 재생' % (vp, pid), in_span(st, rsp), st)
    ox(page, vp + ' read')
    page.screenshot(path=os.path.join(SHOTS, '%d-05-read.png' % vw))
    page.click('#ko-btn-quit')
    page.wait_for_timeout(150)

    check('%s 콘솔 오류 0 (%d)' % (vp, len(errs)), not errs, errs[:4])
    ctx.close()


def run_live(browser):
    print('\n=== LIVE %s ===' % LIVE_URL)
    ctx = browser.new_context(viewport={'width': 390, 'height': 720}, has_touch=True, is_mobile=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    resp = {}
    page.on('response', lambda r: resp.__setitem__(r.url.split('/')[-1].split('?')[0], r.status) if ('ko-audio-' in r.url or r.url.endswith('sw.js')) else None)
    page.goto(LIVE_URL, wait_until='load')
    page.wait_for_timeout(600)

    sw_txt = page.evaluate("async () => { const r = await fetch('sw.js', {cache:'no-store'}); return await r.text(); }")
    check('라이브 sw.js: CACHE mallang-word-quiz-v11', "var CACHE = 'mallang-word-quiz-v11'" in sw_txt)

    page.click('.subject-tab[data-subject="play"]')
    page.wait_for_timeout(200)
    page.click('#play-card-count')
    page.wait_for_selector('#pg-play:not([hidden])')
    wait_pack(page, 'play', timeout=15000)
    page.wait_for_timeout(300)
    st = audio_state(page)
    check('라이브 count 시작: 지시문 blob 재생', st['key'] == 'play.prompt.count_how' and in_span(st, st['span']), st)
    page.click('#tt-count-items [data-tt-item="0"]')
    page.wait_for_timeout(160)
    sp1 = page.evaluate("() => CWQ_KO_AUDIO.v10.play.map['count.1']")
    st1 = audio_state(page)
    check('라이브 count 탭 → "하나!" blob 재생', in_span(st1, sp1), st1)
    page.screenshot(path=os.path.join(SHOTS, 'live-01-count.png'))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(200)

    page.click('.subject-tab[data-subject="ko"]')
    page.wait_for_timeout(150)
    page.click('[data-ko-mode="dict"]')
    page.wait_for_selector('#ko-play:not([hidden])')
    wait_pack(page, 'dict', timeout=15000)
    page.wait_for_timeout(250)
    did = page.evaluate("() => CWQ_TEST.state().koRound.qs[CWQ_TEST.state().koRound.i].q.id")
    page.click('#ko-play-word')
    page.wait_for_timeout(160)
    st = audio_state(page)
    wsp = page.evaluate("(id) => CWQ_KO_AUDIO.v10.dict.map['w.' + id]", did)
    check('라이브 받아쓰기 다시 듣기 → w.%s blob 재생' % did, in_span(st, wsp), st)
    page.screenshot(path=os.path.join(SHOTS, 'live-02-dict.png'))

    # 서비스 워커 v10 캐시 (활성화 대기)
    try:
        sw = page.evaluate("""async () => {
          if (!navigator.serviceWorker) return null;
          const reg = await navigator.serviceWorker.ready;
          const names = await caches.keys();
          const v10 = names.find(n => n.indexOf('v11') !== -1);
          let n = 0, hasAudio = 0;
          if (v10){ const c = await caches.open(v10); const ks = await c.keys(); n = ks.length;
            hasAudio = ks.filter(k => k.url.indexOf('ko-audio-') !== -1).length; }
          return { reg: !!reg, names, v10: v10 || null, n, hasAudio };
        }""")
    except Exception as e:
        sw = {'err': str(e)}
    check('라이브 서비스워커: v10 캐시 · ko-audio-*.js 3개 캐시됨', bool(sw) and sw.get('v10') == 'mallang-word-quiz-v11' and sw.get('hasAudio') == 3 and sw.get('n', 0) >= 60, sw)
    st_ok = all(resp.get(f) == 200 for f in ('ko-audio-play.js', 'ko-audio-dict.js'))
    check('라이브 ko-audio-play.js · ko-audio-dict.js 200 OK', st_ok, resp)
    check('라이브 콘솔 오류 0 (%d)' % len(errs), not errs, errs[:4])
    ctx.close()


def main():
    os.makedirs(SHOTS, exist_ok=True)
    env_lib = '/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu'
    if not os.environ.get('LD_LIBRARY_PATH'):
        os.environ['LD_LIBRARY_PATH'] = env_lib
    live = '--live' in sys.argv
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=EXE, headless=True,
                                     args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        for vw, vh in VIEWPORTS:
            print('\n=== %dx%d (local) ===' % (vw, vh))
            run_local_vp(browser, vw, vh)
        if live:
            run_live(browser)
        browser.close()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if FAIL:
        for n, d in FAIL:
            print('  -', n, str(d)[:300])
        sys.exit(1)
    print('ALL KO-AUDIO PLAYWRIGHT CHECKS PASSED')
    print('shots:', ', '.join(sorted(os.listdir(SHOTS))))


if __name__ == '__main__':
    main()
