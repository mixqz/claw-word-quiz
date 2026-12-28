# -*- coding: utf-8 -*-
"""v11 3D 클레이 그림 업그레이드 — Playwright headless Chromium 검증 (로컬 + --live 라이브).

로컬(file://.../index.html) 과 라이브(https://mixqz.github.io/claw-word-quiz/) 둘 다 지원:
  python3 tools/verify_clay_upgrade.py
  python3 tools/verify_clay_upgrade.py --live

확인 항목 (360×640 · 390×720)
  - 홈 상단 정돈(360-home-polish.png): 헤더 한 줄에 프로필 칩(🐰 민소 등) · 터치 ≥44px · 잘림 0 · 가로 스크롤 0px
    · '홈 화면에 추가하기' 배너 제목/부제 2줄 위계(간격 ≥1px) · 겹침 0
  - 첫 로드: clay-img-*.js 는 아직 로드 전(지연 로딩 · 초기 로딩 무게 0) · 콘솔 오류 0
  - 3컷 이야기: 1탭 진입 → <img class="pg-story-img"> 3장 · naturalWidth 360×270 > 0 · alt="이야기 장면" · SVG 0 · 누설 0
    · 정답 순서 응답 → 피드백 → 다음 문제도 이미지 정상 로드
  - 생활 안전 O/X: <img class="pg-safety-img"> 1장 · naturalWidth 400×300 > 0 · alt="안전 상황 그림" · SVG 0 · O/X 누설 0
    · 응답 → 피드백 → 다음 문제 이미지 정상 로드
  - 크기 비교 놀이: 보기 <img class="tt-size-img"> · naturalWidth 360×360 > 0 · SVG 0 · easy 2지선다 · hard 3지선다
  - 폴백: 번들 키를 비우면 같은 게임이 기존 인라인 SVG 로 그려진다 (깨진 이미지·빈칸 0)
  - 화면마다 가로 스크롤 0px · 보이는 버튼 터치 높이 ≥44px · JS 콘솔/페이지 오류 0
  - (--live) 라이브 sw.js CACHE mallang-word-quiz-v12 · clay-img-*.js 캐시 등록 · 라이브 게임 이미지 로드

스크린샷: /workspace/downloads/clay-upgrade-shots/
  360-home-polish.png · 360-story-clay.png · 360-safety-clay.png · 360-size-clay.png · 360-size-clay-hard.png
  (+ 390 변형 · live-*.png)
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright

EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_HTML = 'file://' + os.path.join(os.path.dirname(_HERE), 'index.html')
LIVE_URL = 'https://mixqz.github.io/claw-word-quiz/'
VIEWPORTS = [(360, 640), (390, 720)]

PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:500])


OVERFLOW_JS = r"""() => {
  const de = document.documentElement, b = document.body, sc = document.scrollingElement;
  const bad = [];
  for (const sel of ['#brand','#screen-home','#play-home','#pg-play','#pg-stage','#pg-choices','#hub-home','#hub-today','#subject-tabs']) {
    const el = document.querySelector(sel);
    if (!el || el.hidden) continue;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > innerWidth + 0.5) bad.push([sel, Math.round(r.right)]);
  }
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0, bad };
}"""

TOUCH_JS = r"""() => {
  const out = [];
  const els = document.querySelectorAll('button, a, summary, [role="button"], input[type="checkbox"], input[type="radio"]');
  for (const el of els) {
    if (el.disabled) continue;
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    let p = el, hid = false;
    while (p && p !== document.body) { const ps = getComputedStyle(p); if (ps.display === 'none' || ps.visibility === 'hidden') { hid = true; break; } p = p.parentElement; }
    if (hid) continue;
    if (r.height < 43.5) out.push([el.id || el.className || el.tagName, Math.round(r.width), Math.round(r.height)]);
  }
  return out.slice(0, 12);
}"""

HEADER_JS = r"""() => {
  const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height), top: r.top, bottom: r.bottom, left: r.left, right: r.right }; };
  const brand = document.getElementById('brand');
  const chip = document.getElementById('d-child-chip');
  const sfx = document.getElementById('sfx-btn');
  const h1 = document.querySelector('#brand h1');
  const mark = document.querySelector('.brand-mark');
  const streak = document.getElementById('streak-badge');
  const br = R(brand), cr = R(chip), sr = R(sfx), mr = R(mark), hr = R(h1);
  return {
    docOx: document.documentElement.scrollWidth - innerWidth,
    brand: br, chip: cr, sfx: sr, mark: mr, h1: hr,
    h1Cut: h1 ? h1.scrollWidth - h1.clientWidth : null,
    h1Text: h1 ? h1.textContent : null,
    chipText: chip ? chip.textContent : null,
    chipInBrand: !!(brand && chip && brand.contains(chip)),
    chipParent: chip ? (chip.parentElement && chip.parentElement.id) : null,
    chipSameRow: !!(br && cr && cr.top >= br.top - 1 && cr.bottom <= br.bottom + 1),
    chipH: cr ? Math.round(cr.h) : null,
    chipRightOk: !!(cr && sr && cr.right <= sr.left + 0.5),
    brandH: br ? Math.round(br.h) : null,
    streakInToday: !!(streak && document.getElementById('hub-today') && document.getElementById('hub-today').contains(streak)),
    streakVisible: !!(streak && streak.getBoundingClientRect().height > 0),
    streakText: streak ? streak.textContent : null,
    bandRow: R(document.getElementById('hub-band-row')),
    hubToday: R(document.getElementById('hub-today')),
    bandChips: document.querySelectorAll('#hub-greet .band-chip').length,
    bandRowOverflow: (() => { const b = document.getElementById('hub-band-row'); return b ? b.scrollWidth - b.clientWidth : null; })(),
  };
}"""

BANNER_JS = r"""() => {
  const btn = document.getElementById('d-install-btn');
  if (!btn) return null;
  const st = btn.querySelector('strong'), sm = btn.querySelector('small');
  const last = btn.querySelector('span:last-child');
  const first = btn.querySelector('span:first-child');
  const rs = st.getBoundingClientRect(), rm = sm.getBoundingClientRect(), rb = btn.getBoundingClientRect();
  const rf = first.getBoundingClientRect(), rl = last.getBoundingClientRect();
  return {
    strongText: st.textContent, smallText: sm.textContent,
    strongDisp: getComputedStyle(st).display, smallDisp: getComputedStyle(sm).display,
    strongBottom: Math.round(rs.bottom), smallTop: Math.round(rm.top),
    gap: Math.round(rm.top - rs.bottom), stacked: rm.top >= rs.bottom + 1,
    firstRight: Math.round(rf.right), lastLeft: Math.round(rl.left),
    firstH: Math.round(rf.height), lastRight: Math.round(rl.right),
    btnH: Math.round(rb.height), btnRight: Math.round(rb.right), vw: innerWidth,
    docOx: document.documentElement.scrollWidth - innerWidth,
    innerText: btn.innerText,
  };
}"""

STORY_JS = r"""() => {
  const r = CWQ_TEST.state().pgRound;
  const q = r && r.qs ? r.qs[r.i] : null;
  const imgs = Array.from(document.querySelectorAll('#pg-stage .pg-story-img'));
  return {
    game: r ? r.game : null, storyId: q ? q.storyId : null,
    n: imgs.length, svgs: document.querySelectorAll('#pg-stage .pg-story-art svg').length,
    ariaHidden: document.querySelectorAll('#pg-stage .pg-story-art[aria-hidden="true"]').length,
    imgs: imgs.map(im => ({ nw: im.naturalWidth, nh: im.naturalHeight, complete: im.complete, alt: im.getAttribute('alt'), cls: im.className })),
    cards: document.querySelectorAll('#pg-stage .pg-story-card').length,
    cuts: q ? q.cuts.map(c => ({ trueOrder: c.trueOrder, cap: c.cap })) : null,
    hasMap: typeof window.CWQ_CLAY_STORY !== 'undefined',
    mapCount: window.CWQ_CLAY_STORY ? Object.keys(window.CWQ_CLAY_STORY).length : 0,
    safetyMapType: typeof window.CWQ_CLAY_SAFETY,
    sizeMapType: typeof window.CWQ_CLAY_SIZE,
    badAttr: Array.from(document.querySelectorAll('#pg-stage [alt], #pg-stage [aria-label], #pg-stage [title]')).map(e => ((e.getAttribute('alt') || '') + ' ' + (e.getAttribute('aria-label') || '') + ' ' + (e.getAttribute('title') || '')).trim()).filter(t => t && t !== '이야기 장면'),
    marks: document.querySelectorAll('#pg-stage .is-right-order, #pg-stage .is-wrong').length,
    ansShown: Array.from(document.querySelectorAll('#pg-stage .pg-story-ans')).filter(e => !e.hidden).length,
  };
}"""

SAFETY_JS = r"""() => {
  const r = CWQ_TEST.state().pgRound;
  const q = r && r.qs ? r.qs[r.i] : null;
  const imgs = Array.from(document.querySelectorAll('#pg-stage .pg-safety-img'));
  return {
    game: r ? r.game : null, safetyId: q ? q.safetyId : null, answer: q ? q.answer : null,
    n: imgs.length, svgs: document.querySelectorAll('#pg-stage .pg-safety-art svg').length,
    ariaHidden: document.querySelectorAll('#pg-stage .pg-safety-art[aria-hidden="true"]').length,
    imgs: imgs.map(im => ({ nw: im.naturalWidth, nh: im.naturalHeight, complete: im.complete, alt: im.getAttribute('alt'), cls: im.className })),
    hasSafetyMap: typeof window.CWQ_CLAY_SAFETY !== 'undefined',
    safetyMapCount: window.CWQ_CLAY_SAFETY ? Object.keys(window.CWQ_CLAY_SAFETY).length : 0,
    sizeMapType: typeof window.CWQ_CLAY_SIZE,
    badAttr: Array.from(document.querySelectorAll('#pg-stage [alt], #pg-stage [aria-label], #pg-stage [title]')).map(e => ((e.getAttribute('alt') || '') + ' ' + (e.getAttribute('aria-label') || '') + ' ' + (e.getAttribute('title') || '')).trim()).filter(t => t && t !== '안전 상황 그림'),
    oxBtns: Array.from(document.querySelectorAll('#pg-choices .pg-ox-btn')).map(e => ({ h: Math.round(e.getBoundingClientRect().height), v: e.getAttribute('data-pg-ox') })),
    fbShown: document.querySelector('#pg-feedback') ? document.querySelector('#pg-feedback').className.indexOf('show') !== -1 : false,
  };
}"""

SIZE_JS = r"""() => {
  const r = CWQ_TEST.state().pgRound || (window.CWQ_TODDLER_ENGINE && CWQ_TODDLER_ENGINE.getRound());
  const q = r && r.qs ? r.qs[r.i] : null;
  const imgs = Array.from(document.querySelectorAll('#pg-choices .tt-size-img'));
  return {
    game: r ? r.game : null, i: r ? r.i : null, n: r && r.qs ? r.qs.length : null,
    kind: q ? q.kind : null, choices: q ? q.choices.map(c => ({ v: c.v, c: c.c })) : null,
    imgN: imgs.length,
    imgs: imgs.map(im => ({ nw: im.naturalWidth, nh: im.naturalHeight, complete: im.complete, alt: im.getAttribute('alt'), h: Math.round(im.getBoundingClientRect().height) })),
    svgs: document.querySelectorAll('#pg-choices .tt-size-svg').length,
    clayOld: document.querySelectorAll('#pg-choices .tt-size-clay:not(.tt-size-img)').length,
    labels: Array.from(document.querySelectorAll('#pg-choices .tt-size-choice')).map(e => e.getAttribute('aria-label')),
    hasSizeMap: typeof window.CWQ_CLAY_SIZE !== 'undefined',
    sizeMapCount: window.CWQ_CLAY_SIZE ? Object.keys(window.CWQ_CLAY_SIZE).length : 0,
  };
}"""


class Run:
    def __init__(self, browser, vw, vh, base_url, shots_dir, prefix=''):
        self.vw = vw
        self.vh = vh
        self.vp = '%s%dx%d' % (prefix, vw, vh)
        self.prefix = prefix
        self.ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True,
                                       device_scale_factor=2)
        self.page = self.ctx.new_page()
        self.errs = []
        self.page.on('pageerror', lambda e: self.errs.append('pageerror: ' + str(e)))
        self.page.on('console', lambda m: self.errs.append('console: ' + m.text) if m.type == 'error' else None)
        self.base_url = base_url
        self.shots_dir = shots_dir
        self.shots = []
        self.page.goto(base_url)
        self.page.wait_for_timeout(450)

    def screen(self, tag, shot=None):
        p = self.page
        o = p.evaluate(OVERFLOW_JS)
        ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
        check('%s %s: 가로 스크롤 0px' % (self.vp, tag), ok, o)
        touch = p.evaluate(TOUCH_JS)
        check('%s %s: 터치 대상 높이 ≥44px' % (self.vp, tag), not touch, touch)
        if shot and self.shots_dir:
            os.makedirs(self.shots_dir, exist_ok=True)
            path = os.path.join(self.shots_dir, shot + '.png')
            p.screenshot(path=path, full_page=False)
            self.shots.append(path)

    def shot(self, name):
        if not self.shots_dir:
            return
        os.makedirs(self.shots_dir, exist_ok=True)
        path = os.path.join(self.shots_dir, name + '.png')
        self.page.screenshot(path=path, full_page=False)
        self.shots.append(path)

    def finish(self):
        check('%s JS 콘솔/페이지 오류 0건' % self.vp, not self.errs, self.errs[:6])
        self.ctx.close()


def wait_story_images(p, timeout=6000):
    p.wait_for_function("""() => {
      const imgs = document.querySelectorAll('#pg-stage .pg-story-img');
      return imgs.length === 3 && Array.from(imgs).every(im => im.complete && im.naturalWidth > 0);
    }""", timeout=timeout)


def wait_safety_image(p, timeout=6000):
    p.wait_for_function("""() => {
      const imgs = document.querySelectorAll('#pg-stage .pg-safety-img');
      return imgs.length === 1 && imgs[0].complete && imgs[0].naturalWidth > 0;
    }""", timeout=timeout)


def wait_size_images(p, timeout=6000):
    p.wait_for_function("""() => {
      const imgs = document.querySelectorAll('#pg-choices .tt-size-img');
      return imgs.length > 0 && Array.from(imgs).every(im => im.complete && im.naturalWidth > 0);
    }""", timeout=timeout)


def answer_story(p, wrong=False):
    info = p.evaluate("""() => {
      const r = CWQ_TEST.state().pgRound; const q = r.qs[r.i];
      return { cuts: q.cuts.map(c => c.trueOrder) };
    }""")
    cuts = info['cuts']
    seq = []
    for ordv in range(3):
        for pos, t in enumerate(cuts):
            if t == ordv:
                seq.append(pos)
    if wrong:
        seq = [seq[1], seq[0], seq[2]]
    for pos in seq:
        p.locator('#pg-story-cards [data-pg-cut="%d"]' % pos).click()
    p.locator('#pg-story-check').click()
    p.wait_for_timeout(150)


def answer_safety(p, correct=True):
    ans = p.evaluate("() => { const r = CWQ_TEST.state().pgRound; return r.qs[r.i].answer; }")
    pick = ans if correct else ('X' if ans == 'O' else 'O')
    p.locator('#pg-choices [data-pg-ox="%s"]' % pick).click()
    p.wait_for_timeout(150)


def answer_size(p, correct=True):
    idx = p.evaluate("""() => { const r = CWQ_TEST.state().pgRound || CWQ_TODDLER_ENGINE.getRound(); const q = r.qs[r.i]; return q.answerIndex; }""")
    p.locator('#pg-choices [data-tt-choice="%d"]' % (idx if correct else (idx + 1) % 2)).click()
    p.wait_for_timeout(150)


def check_home_header(r, tag):
    p = r.page
    h = p.evaluate(HEADER_JS)
    check('%s %s: 프로필 칩이 헤더 한 줄(#brand) 안에 배치 · 한 줄 정렬 · 높이 ≥44px · 잘림 0' % (r.vp, tag),
          h['chipInBrand'] and h['chipSameRow'] and h['chipH'] >= 44 and h['chipRightOk']
          and h['h1Cut'] <= 0 and h['brandH'] <= 50 and h['docOx'] <= 0
          and '▾' in (h['chipText'] or '') and h['h1Text'] == '말랑 낱말 퀴즈',
          h)
    check('%s %s: 스트릭 배지(🔥·일)는 히어로 카드 안에 계속 보이고 나이 알약 7개 한 줄 유지' % (r.vp, tag),
          h['streakVisible'] and h['streakInToday'] and h['bandChips'] == 7
          and (h['bandRowOverflow'] or 0) <= 0,
          {k: h[k] for k in ('streakVisible', 'streakInToday', 'bandChips', 'bandRowOverflow')})
    # v12: '홈 화면에 추가하기'는 학습 홈이 아니라 보호자 탭 맨 아래 '설정 · 안내' 카드에 있다
    p.evaluate("() => { const ev = new Event('beforeinstallprompt'); ev.prompt = function(){}; window.dispatchEvent(ev); }")
    p.wait_for_timeout(180)
    home_banner = p.evaluate("() => !!document.querySelector('#hub-home #d-install-btn, #hub-home #hub-install, #hub-home #hub-install-btn')")
    p.click('.dock-btn[data-tab="records"]')
    p.wait_for_timeout(220)
    b = p.evaluate(BANNER_JS)
    in_records = p.evaluate("() => { const b = document.getElementById('d-install-btn'); return !!(b && document.getElementById('view-records') && document.getElementById('view-records').contains(b)); }")
    check("%s %s: 학습 홈에는 '홈 화면에 추가하기' 배너 없음 · 보호자 탭 맨 아래 설정·안내 카드로 이동" % (r.vp, tag),
          (not home_banner) and in_records, {'homeBanner': home_banner, 'inRecords': in_records})
    check("%s %s: '홈 화면에 추가하기' 배너 제목·부제 2줄 위계 (간격 %s px · 겹침 0 · 버튼 안 넘침)"
          % (r.vp, tag, b['gap'] if b else None),
          bool(b) and b['stacked'] and 1 <= b['gap'] <= 8 and b['strongText'] == '홈 화면에 추가하기'
          and b['smallText'] == '인터넷이 없어도 바로 열 수 있어요'
          and b['strongDisp'] == 'block' and b['smallDisp'] == 'block'
          and b['firstRight'] <= b['lastLeft'] and b['lastRight'] <= b['btnRight'] <= b['vw']
          and b['btnH'] >= 56 and b['docOx'] <= 0 and '\n' in b['innerText'],
          b)
    p.click('.dock-btn[data-tab="today"]')
    p.wait_for_timeout(220)


def run_vp(browser, vw, vh, base_url, shots_dir):
    r = Run(browser, vw, vh, base_url, shots_dir)
    p = r.page
    vp = r.vp

    # 0) 첫 로드 — 지연 로딩(클레이 번들 없음) · 홈 상단 정돈
    laz = p.evaluate("""() => ({ story: typeof window.CWQ_CLAY_STORY, safety: typeof window.CWQ_CLAY_SAFETY,
      size: typeof window.CWQ_CLAY_SIZE, scripts: Array.from(document.scripts).map(s => s.getAttribute('src') || '').filter(s => s.indexOf('clay-img-') !== -1) })""")
    check('%s 첫 로드: clay-img-*.js 번들은 아직 로드 전 (지연 로딩 · 초기 로딩 무게 0)' % vp,
          laz['story'] == 'undefined' and laz['safety'] == 'undefined' and laz['size'] == 'undefined' and not laz['scripts'], laz)
    check_home_header(r, '홈 상단')
    r.screen('홈 상단', shot='%d-home-polish' % vw)

    # 1) 놀이 탭 → 3컷 순서 배열 (클레이 지연 로딩 · 이미지 로드)
    p.click('.subject-tab[data-subject="play"]')
    p.wait_for_timeout(200)
    laz2 = p.evaluate("() => typeof window.CWQ_CLAY_STORY")
    check('%s 놀이 탭 진입만으로는 클레이 번들 로드 0' % vp, laz2 == 'undefined', laz2)
    p.click('#play-card-story')
    p.wait_for_selector('#pg-play:not([hidden])')
    wait_story_images(p)
    p.wait_for_timeout(150)
    s = p.evaluate(STORY_JS)
    check('%s 3컷 순서 배열: <img class="pg-story-img"> 3장 · 360×270 로드(naturalWidth>0) · 기존 <svg> 0 · aria-hidden 해제'
          % vp,
          s['game'] == 'story' and s['n'] == 3 and s['svgs'] == 0 and s['ariaHidden'] == 0 and s['cards'] == 3
          and all(im['nw'] == 360 and im['nh'] == 270 and im['complete'] for im in s['imgs']),
          s['imgs'])
    check('%s 3컷 순서 배열: alt="이야기 장면" 3개 · 정답/순서 누설 0 · 정답 표시 숨김' % vp,
          all(im['alt'] == '이야기 장면' for im in s['imgs']) and not s['badAttr']
          and s['marks'] == 0 and s['ansShown'] == 0, (s['badAttr'], s['marks'], s['ansShown']))
    check('%s 3컷 순서 배열: CWQ_CLAY_STORY 54컷 로드 · 안전/크기 번들은 아직 미로드(게임별 지연)' % vp,
          s['hasMap'] and s['mapCount'] == 54 and s['safetyMapType'] == 'undefined' and s['sizeMapType'] == 'undefined',
          {k: s[k] for k in ('hasMap', 'mapCount', 'safetyMapType', 'sizeMapType')})
    r.screen('3컷 이야기(클레이)', shot='%d-story-clay' % vw)

    # 실제 응답 → 피드백 → 다음 문제도 이미지 정상 로드
    answer_story(p, wrong=False)
    fb = p.evaluate("""() => { const el = document.getElementById('pg-feedback'); const st = CWQ_TEST.state();
      return { shown: el.className.indexOf('show') !== -1, text: el.textContent.slice(0, 120),
               ok: document.querySelectorAll('#pg-story-cards .is-ok').length,
               imgs: document.querySelectorAll('#pg-stage .pg-story-img').length,
               nw: Array.from(document.querySelectorAll('#pg-stage .pg-story-img')).map(i => i.naturalWidth) }; }""")
    check('%s 3컷 이야기: 정답 순서 응답 → 피드백 표시 · is-ok 3장 · 피드백 중에도 이미지 유지' % vp,
          fb['shown'] and fb['ok'] == 3 and fb['imgs'] == 3 and all(n > 0 for n in fb['nw']) and '딱 맞아요' in fb['text'], fb)
    p.locator('#btn-next').click()
    p.wait_for_timeout(120)
    wait_story_images(p)
    s2 = p.evaluate(STORY_JS)
    check('%s 3컷 이야기: 다음 문제도 새 storyId 이미지 3장 정상 로드' % vp,
          s2['n'] == 3 and s2['svgs'] == 0 and all(im['nw'] == 360 for im in s2['imgs']), s2['imgs'])
    p.click('#pg-btn-quit')
    p.wait_for_timeout(150)

    # 2) 생활 안전 O/X
    p.click('#play-card-safety')
    p.wait_for_selector('#pg-play:not([hidden])')
    wait_safety_image(p)
    p.wait_for_timeout(120)
    f = p.evaluate(SAFETY_JS)
    check('%s 생활 안전 O/X: <img class="pg-safety-img"> 1장 · 400×300 로드(naturalWidth>0) · 기존 <svg> 0 · aria-hidden 해제'
          % vp,
          f['game'] == 'safety' and f['n'] == 1 and f['svgs'] == 0 and f['ariaHidden'] == 0
          and f['imgs'][0]['nw'] == 400 and f['imgs'][0]['nh'] == 300 and f['imgs'][0]['complete'],
          f['imgs'])
    check('%s 생활 안전 O/X: alt="안전 상황 그림" · O/X·정답 누설 0 · O/X 버튼 2개 높이 ≥64px' % vp,
          f['imgs'][0]['alt'] == '안전 상황 그림' and not f['badAttr']
          and len(f['oxBtns']) == 2 and all(b['h'] >= 64 for b in f['oxBtns']),
          (f['imgs'][0]['alt'], f['badAttr'], f['oxBtns']))
    check('%s 생활 안전 O/X: CWQ_CLAY_SAFETY 36장 로드 · 크기 번들은 아직 미로드(게임별 지연)' % vp,
          f['hasSafetyMap'] and f['safetyMapCount'] == 36 and f['sizeMapType'] == 'undefined',
          {k: f[k] for k in ('hasSafetyMap', 'safetyMapCount', 'sizeMapType')})
    r.screen('생활 안전 O/X(클레이)', shot='%d-safety-clay' % vw)

    answer_safety(p, correct=True)
    fb2 = p.evaluate("""() => { const el = document.getElementById('pg-feedback');
      return { shown: el.className.indexOf('show') !== -1, text: el.textContent.slice(0, 100),
               imgs: document.querySelectorAll('#pg-stage .pg-safety-img').length,
               nw: Array.from(document.querySelectorAll('#pg-stage .pg-safety-img')).map(i => i.naturalWidth) }; }""")
    check('%s 생활 안전 O/X: 응답 → 피드백 표시 · 이미지 유지 · 정답 표시' % vp,
          fb2['shown'] and fb2['imgs'] == 1 and fb2['nw'][0] == 400 and fb2['text'].strip() != '', fb2)
    p.locator('#btn-next').click()
    p.wait_for_timeout(120)
    wait_safety_image(p)
    f2 = p.evaluate(SAFETY_JS)
    check('%s 생활 안전 O/X: 다음 문제도 새 safetyId 이미지 정상 로드' % vp,
          f2['n'] == 1 and f2['svgs'] == 0 and f2['imgs'][0]['nw'] == 400 and f2['safetyId'] != f['safetyId'],
          {'before': f['safetyId'], 'after': f2['safetyId']})
    p.click('#pg-btn-quit')
    p.wait_for_timeout(150)

    # 3) 크기 비교 놀이 (만 4세 놀이터) — easy 2지선다
    p.locator('#hub-greet .band-chip[data-band="age4"]').click()
    p.wait_for_timeout(180)
    p.click('.subject-tab[data-subject="play"]')
    p.wait_for_timeout(180)
    p.click('#play-card-size')
    p.wait_for_selector('#pg-play:not([hidden])')
    p.wait_for_timeout(150)
    zinfo = None
    for _ in range(6):
        p.wait_for_timeout(250)
        z = p.evaluate(SIZE_JS)
        if z['kind'] and z['kind'] != 'clay':
            wait_size_images(p)
            p.wait_for_timeout(80)
            z = p.evaluate(SIZE_JS)
            zinfo = z
            break
        # 클레이 종류(기존 이미지) 문제는 다음으로
        answer_size(p, correct=True)
        p.locator('#btn-next').click()
        p.wait_for_timeout(120)
    ok_z = (zinfo is not None and zinfo['imgN'] == len(zinfo['choices']) and zinfo['svgs'] == 0 and zinfo['clayOld'] == 0
            and all(im['nw'] == 360 and im['nh'] == 360 and im['complete'] for im in zinfo['imgs'])
            and all(im['alt'] == '' for im in zinfo['imgs'])
            and zinfo['labels'] == ['%d번 그림' % (i + 1) for i in range(len(zinfo['choices']))]
            and len({im['h'] for im in zinfo['imgs']}) >= 2
            and zinfo['hasSizeMap'] and zinfo['sizeMapCount'] == 24)
    check('%s 크기 비교 놀이(easy 2지선다): 보기 <img class="tt-size-img"> 360×360 로드 · svg 0 · alt="" · "N번 그림" · 높이 비율 반영 · CWQ_CLAY_SIZE 24종'
          % vp, ok_z, zinfo)
    # 하드 3지선다
    r.screen('크기 비교(클레이)', shot='%d-size-clay' % vw if ok_z else None)

    p.locator('#pg-play-tiers [data-pg-tier="hard"]').click()
    p.wait_for_timeout(200)
    wait_size_images(p)
    p.wait_for_timeout(100)
    z3 = p.evaluate(SIZE_JS)
    check('%s 크기 비교 놀이(hard 3지선다): 보기 3장 모두 <img class="tt-size-img"> 360×360 로드 · svg 0 · 높이 3단 비율'
          % vp,
          z3['kind'] and z3['kind'] != 'clay' and z3['imgN'] == 3 and z3['svgs'] == 0
          and all(im['nw'] == 360 and im['complete'] for im in z3['imgs'])
          and len({im['h'] for im in z3['imgs']}) == 3,
          z3)
    p.wait_for_timeout(80)
    r.screen('크기 비교(hard 3지선다)', shot='%d-size-clay-hard' % vw)

    # 4) 폴백: 번들 키를 비우면 같은 게임이 기존 인라인 SVG 로 그려진다
    answer_size(p, correct=True)
    p.click('#pg-btn-quit')
    p.wait_for_timeout(150)
    p.evaluate("""() => { if (window.CWQ_CLAY_SIZE) for (const k in window.CWQ_CLAY_SIZE) delete window.CWQ_CLAY_SIZE[k];
                           if (window.CWQ_CLAY_STORY) for (const k in window.CWQ_CLAY_STORY) delete window.CWQ_CLAY_STORY[k];
                           if (window.CWQ_CLAY_SAFETY) for (const k in window.CWQ_CLAY_SAFETY) delete window.CWQ_CLAY_SAFETY[k]; }""")
    p.wait_for_timeout(120)
    p.click('.subject-tab[data-subject="play"]')
    p.wait_for_timeout(180)
    p.click('#play-card-story')
    p.wait_for_selector('#pg-play:not([hidden])')
    p.wait_for_timeout(220)
    s3 = p.evaluate(STORY_JS)
    check('%s 폴백: 클레이 키가 없으면 이야기가 기존 인라인 <svg> 3장으로 그려진다 (깨진 이미지·빈칸 0)'
          % vp,
          s3['n'] == 0 and s3['svgs'] == 3 and s3['cards'] == 3 and s3['ariaHidden'] == 3
          and s3['imgs'] == [], s3)
    p.click('#pg-btn-quit')
    p.wait_for_timeout(120)
    p.click('#play-card-safety')
    p.wait_for_selector('#pg-play:not([hidden])')
    p.wait_for_timeout(200)
    f3 = p.evaluate(SAFETY_JS)
    check('%s 폴백: 안전도 클레이 키가 없으면 기존 인라인 <svg> 1장 그대로' % vp,
          f3['n'] == 0 and f3['svgs'] == 1 and f3['ariaHidden'] == 1, f3)
    p.click('#pg-btn-quit')
    p.wait_for_timeout(120)

    r.finish()
    return r.shots


def run_live(browser, shots_dir):
    print('\n=== LIVE %s ===' % LIVE_URL)
    ctx = browser.new_context(viewport={'width': 360, 'height': 640}, has_touch=True, is_mobile=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(LIVE_URL, wait_until='load')
    page.wait_for_timeout(900)

    sw_txt = page.evaluate("async () => { const r = await fetch('sw.js', {cache:'no-store'}); return await r.text(); }")
    check('라이브 sw.js: CACHE mallang-word-quiz-v12 · clay-img-story/safety/size.js ASSETS 등록',
          "var CACHE = 'mallang-word-quiz-v12'" in sw_txt
          and all(("'./%s'" % f) in sw_txt for f in ('clay-img-story.js', 'clay-img-safety.js', 'clay-img-size.js')))

    page.evaluate("""async () => {
      if (!navigator.serviceWorker) return;
      try { const reg = await navigator.serviceWorker.ready; if (reg && reg.active && !navigator.serviceWorker.controller) location.reload(); } catch (e) {}
    }""")
    page.wait_for_timeout(800)
    sw = page.evaluate("""async () => {
      if (!navigator.serviceWorker) return null;
      const names = await caches.keys();
      const v = names.find(n => n.indexOf('v12') !== -1) || null;
      let n = 0, clay = [];
      if (v) { const c = await caches.open(v); const ks = await c.keys(); n = ks.length;
        clay = ks.map(k => k.url.split('/').pop()).filter(u => u.indexOf('clay-img-') === 0).sort(); }
      return { names, v11: v, n, clay };
    }""")
    check('라이브 서비스워커: mallang-word-quiz-v12 캐시 · clay-img-*.js 3개 캐시됨 · 자산 60개+',
          bool(sw) and sw.get('v11') == 'mallang-word-quiz-v12'
          and sw.get('clay') == ['clay-img-safety.js', 'clay-img-size.js', 'clay-img-story.js']
          and sw.get('n', 0) >= 60, sw)

    # 홈 상단(라이브)
    h = page.evaluate(HEADER_JS)
    check('라이브 홈 상단: 프로필 칩 헤더 한 줄 배치 · 잘림 0 · 가로 스크롤 0px',
          h['chipInBrand'] and h['chipSameRow'] and h['chipH'] >= 44 and h['h1Cut'] <= 0 and h['docOx'] <= 0, h)

    # 이야기 (라이브)
    page.click('.subject-tab[data-subject="play"]')
    page.wait_for_timeout(200)
    page.click('#play-card-story')
    page.wait_for_selector('#pg-play:not([hidden])')
    wait_story_images(page, timeout=10000)
    page.wait_for_timeout(150)
    s = page.evaluate(STORY_JS)
    check('라이브 3컷 이야기: <img class="pg-story-img"> 3장 · 360×270 로드 · alt="이야기 장면" · SVG 0 · 누설 0',
          s['n'] == 3 and s['svgs'] == 0 and all(im['nw'] == 360 and im['nh'] == 270 and im['complete'] and im['alt'] == '이야기 장면' for im in s['imgs'])
          and not s['badAttr'] and s['mapCount'] == 54, s['imgs'])
    if shots_dir:
        os.makedirs(shots_dir, exist_ok=True)
        page.screenshot(path=os.path.join(shots_dir, 'live-01-story-clay.png'))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(150)

    # 안전 (라이브)
    page.click('#play-card-safety')
    page.wait_for_selector('#pg-play:not([hidden])')
    wait_safety_image(page, timeout=10000)
    page.wait_for_timeout(120)
    f = page.evaluate(SAFETY_JS)
    check('라이브 생활 안전 O/X: <img class="pg-safety-img"> 1장 · 400×300 로드 · alt="안전 상황 그림" · SVG 0 · 누설 0',
          f['n'] == 1 and f['svgs'] == 0 and f['imgs'][0]['nw'] == 400 and f['imgs'][0]['nh'] == 300
          and f['imgs'][0]['alt'] == '안전 상황 그림' and not f['badAttr'] and f['safetyMapCount'] == 36, f['imgs'])
    if shots_dir:
        page.screenshot(path=os.path.join(shots_dir, 'live-02-safety-clay.png'))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(150)

    # 크기 비교 (라이브 · 만 4세)
    page.locator('#hub-greet .band-chip[data-band="age4"]').click()
    page.wait_for_timeout(200)
    page.click('.subject-tab[data-subject="play"]')
    page.wait_for_timeout(180)
    page.click('#play-card-size')
    page.wait_for_selector('#pg-play:not([hidden])')
    page.wait_for_timeout(300)
    zok = False
    for _ in range(6):
        page.wait_for_timeout(250)
        z = page.evaluate(SIZE_JS)
        if z['kind'] and z['kind'] != 'clay':
            wait_size_images(page, timeout=10000)
            z = page.evaluate(SIZE_JS)
            zok = (z['imgN'] == len(z['choices']) and z['svgs'] == 0
                   and all(im['nw'] == 360 and im['complete'] for im in z['imgs']) and z['sizeMapCount'] == 24)
            break
        answer_size(page, correct=True)
        page.locator('#btn-next').click()
        page.wait_for_timeout(120)
    check('라이브 크기 비교 놀이: 보기 <img class="tt-size-img"> 360×360 로드 · SVG 0 · CWQ_CLAY_SIZE 24종', zok)
    if shots_dir:
        page.screenshot(path=os.path.join(shots_dir, 'live-03-size-clay.png'))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(120)

    o = page.evaluate(OVERFLOW_JS)
    check('라이브 가로 스크롤 0px', o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad'], o)
    check('라이브 JS 콘솔/페이지 오류 0건', not errs, errs[:6])
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=_DEFAULT_HTML)
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default='/workspace/downloads/clay-upgrade-shots')
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--live', action='store_true')
    args = ap.parse_args()
    shots_dir = None if args.no_shots else args.shots_dir
    env_lib = '/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu'
    if not os.environ.get('LD_LIBRARY_PATH'):
        os.environ['LD_LIBRARY_PATH'] = env_lib
    all_shots = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=EXE, headless=True,
                                     args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        for vw, vh in VIEWPORTS:
            print('\n=== %dx%d (local) ===' % (vw, vh))
            all_shots += run_vp(browser, vw, vh, args.html, shots_dir)
        if args.live:
            run_live(browser, shots_dir)
        browser.close()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if args.json:
        json.dump({'passed': len(PASS), 'failed': len(FAIL), 'fail': FAIL, 'shots': all_shots},
                  open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SHOTS %d: %s' % (len(all_shots), ', '.join(sorted(set(os.path.basename(x) for x in all_shots)))))
    if FAIL:
        print('FAILURES:')
        for n, d in FAIL:
            print('  -', n, str(d)[:300])
        sys.exit(1)
    print('ALL CLAY-UPGRADE PLAYWRIGHT CHECKS PASSED')


if __name__ == '__main__':
    main()
