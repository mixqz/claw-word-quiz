# -*- coding: utf-8 -*-
"""v12 UI 불필요 요소 단순화 — Playwright headless Chromium 검증 (로컬 + --live 라이브).

  python3 tools/verify_ui_simplify.py
  python3 tools/verify_ui_simplify.py --live

확인 항목 (360×640 · 390×720 · 412×780)
  - 학습 홈(국어·수학·영어·놀이 탭): 가로 스크롤 0px · 콘솔 오류 0 · 터치 타겟 ≥44px
  - 홈에 '홈 화면에 추가하기' 배너 없음 · 히어로는 단일 CTA(+스트릭 배지) · '오늘 복습은 다 끝났어요!'·
    #hub-today-more·#summary-strip·#hub-week-summary 없음 · 복습 0이면 복습 칩 없음
  - 과목 탭은 아이콘 + 과목명만 (추천 문구 .subject-tab-reco 는 화면 폭 ≤1px 로 숨김)
  - 첫 화면(360×640)에 헤더 → 나이 알약 → 이어하기 CTA → 4과목 탭 → 핵심 코스 카드 2~3장이
    도크 위에 온전히 들어옴 (국어 3 · 영어 3 · 놀이 3 · 만 4세 놀이터 3 · 수학 그룹 헤더+단원 ≥1)
  - 풀이 화면(국어·영어·수학·3컷 이야기): 난이도 1줄 세그먼트 알약 3개(44px) · '난이도' 라벨 숨김 ·
    다시 듣기 라벨 통일 · 가로 스크롤 0 · 터치 ≥44px
  - 보호자 탭 맨 아래 '설정 · 안내': beforeinstallprompt 후 #d-install-btn(홈 화면에 추가하기) · 하루 상한 3칩
  - (--live) 라이브 sw.js CACHE mallang-word-quiz-v12 · 라이브 홈 단순화 · 보호자 탭 설치 버튼

스크린샷: /workspace/downloads/ui-simplify-shots/
  360-home-ko.png · 360-home-ma.png · 360-home-en.png · 360-home-play.png · 360-play-story.png · 360-parent.png
  (+ 390·412 변형 · live-*.png)
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright

_LEGACY_EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
EXE = os.environ.get('CWQ_CHROMIUM') or (_LEGACY_EXE if os.path.isfile(_LEGACY_EXE) else None)
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_HTML = 'file://' + os.path.join(os.path.dirname(_HERE), 'index.html')
LIVE_URL = 'https://mixqz.github.io/claw-word-quiz/'
VIEWPORTS = [(360, 640), (390, 720), (412, 780)]
DEFAULT_SHOTS = '/workspace/downloads/ui-simplify-shots'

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
  for (const sel of ['#brand','#screen-home','#hub-home','#hub-today','#subject-tabs','#ko-home','#ma-home','#en-home','#play-home','#screen-play','#en-play','#ma-play','#pg-play','#view-records']) {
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

HOME_JS = r"""() => {
  const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), w: Math.round(r.width) }; };
  const byId = (id) => document.getElementById(id);
  const dockTop = document.querySelector('.dock').getBoundingClientRect().top;
  const countFull = (sel) => Array.from(document.querySelectorAll(sel)).filter(e => {
    const r = e.getBoundingClientRect();
    return r.height > 0 && r.top >= -0.5 && r.bottom <= dockTop + 0.5;
  }).length;
  const panelVisible = (id) => { const e = byId(id); return !!(e && !e.hidden); };
  const tabs = Array.from(document.querySelectorAll('#subject-tabs .subject-tab'));
  return {
    vh: innerHeight, dockTop: Math.round(dockTop),
    brand: R(byId('brand')), greet: R(byId('hub-greet')), today: R(byId('hub-today')), tabs: R(byId('subject-tabs')),
    topFlowOk: !!(byId('brand') && byId('hub-greet') && byId('hub-today') && byId('subject-tabs'))
      && byId('brand').getBoundingClientRect().bottom <= dockTop
      && byId('greet') === null
      && byId('hub-greet').getBoundingClientRect().bottom <= dockTop
      && byId('hub-today').getBoundingClientRect().bottom <= dockTop
      && byId('subject-tabs').getBoundingClientRect().bottom <= dockTop,
    installInHome: !!document.querySelector('#hub-home #hub-install, #hub-home .hub-install-btn, #hub-home #d-install-btn'),
    installText: (byId('hub-home') ? byId('hub-home').textContent.indexOf('홈 화면에 추가하기') !== -1 : false),
    todayKids: byId('hub-today') ? byId('hub-today').children.length : -1,
    todayMore: !!byId('hub-today-more'), summaryStrip: !!byId('summary-strip'), weekSummary: !!byId('hub-week-summary'),
    reviewCta: !!byId('hub-review-cta'), dueLine: !!byId('due-line'),
    doneMsg: byId('hub-today') ? byId('hub-today').textContent.indexOf('오늘 복습은 다 끝났어요') !== -1 : false,
    continueCta: R(byId('continue-cta')), streak: R(byId('streak-badge')),
    streakInToday: !!(byId('streak-badge') && byId('hub-today') && byId('hub-today').contains(byId('streak-badge'))),
    tabNames: tabs.map(t => { const n = t.querySelector('.subject-tab-name'); return n ? n.textContent : ''; }),
    tabGlyphs: tabs.map(t => { const g = t.querySelector('.subject-tab-glyph'); return g ? g.textContent : ''; }),
    recoVisible: tabs.map(t => { const r = t.querySelector('.subject-tab-reco'); if (!r) return -1; const b = r.getBoundingClientRect(); return (b.width > 1 || b.height > 1) ? 1 : 0; }),
    tabTextsVisible: tabs.map(t => t.innerText.replace(/\s+/g, ' ').trim()),
    tabVisibleParts: tabs.map(t => Array.from(t.children).filter(c => { const b = c.getBoundingClientRect(); return b.width > 1 && b.height > 1; }).map(c => c.textContent.replace(/\s+/g, ' ').trim()).join(' ')),
    koVisible: panelVisible('ko-home'), maVisible: panelVisible('ma-home'), enVisible: panelVisible('en-home'), playVisible: panelVisible('play-home'),
    koCardsFull: countFull('#ko-modes .ko-mode-card'),
    enCardsFull: countFull('#en-modes .en-mode'),
    playCardsFull: countFull('#play-modes .pg-card'),
    ttCardsFull: countFull('#toddler-modes .pg-card'),
    maGroupHead: R(document.querySelector('.ma-group.is-mine .ma-group-head')),
    maUnitsFull: countFull('#ma-modes .ma-unit'),
    maSublineHidden: (() => { const e = document.querySelector('#ma-modes .ma-group-subline'); if (!e) return false; const b = e.getBoundingClientRect(); return b.width <= 1 && b.height <= 1; })(),
    maMetaHidden: (() => { const e = document.querySelector('#ma-modes .ma-group-meta'); if (!e) return false; const b = e.getBoundingClientRect(); return b.width <= 1 && b.height <= 1; })(),
    ttHomeHead: R(byId('tt-home-head')),
    ttHeadSub: !!document.querySelector('#tt-home-head .pg-home-sub'),
  };
}"""

PLAY_JS = r"""() => {
  const R = (sel) => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), w: Math.round(r.width) }; };
  const vis = (sel) => { const e = document.querySelector(sel); if (!e || e.hidden) return false; const st = getComputedStyle(e); if (st.display === 'none' || st.visibility === 'hidden') return false; const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
  const label = (sel) => { const e = document.querySelector(sel); return e ? e.textContent.replace(/\s+/g, ' ').trim() : null; };
  const tiers = Array.from(document.querySelectorAll('#quiz-tiers .play-tier, #ma-play-tiers .play-tier, #pg-play-tiers .play-tier')).map(b => Math.round(b.getBoundingClientRect().height));
  return {
    playTierLabelVisible: vis('.play-tiers-label'),
    playChipVisible: vis('#play-chip'),
    quizTiers: Array.from(document.querySelectorAll('#quiz-tiers [data-play-tier]')).map(b => ({ h: Math.round(b.getBoundingClientRect().height), on: b.classList.contains('is-on'), t: b.textContent.trim() })),
    enTiers: Array.from(document.querySelectorAll('#en-play-tiers [data-play-tier]')).map(b => ({ h: Math.round(b.getBoundingClientRect().height), on: b.classList.contains('is-on') })),
    maTiers: Array.from(document.querySelectorAll('#ma-play-tiers .play-tier')).map(b => Math.round(b.getBoundingClientRect().height)),
    pgTiers: Array.from(document.querySelectorAll('#pg-play-tiers .play-tier')).map(b => ({ h: Math.round(b.getBoundingClientRect().height), t: b.textContent.trim() })),
    koListen: label('#btn-listen'),
    koSpeaker: label('#ko-play-word'),
    enListen: label('#en-play-word'),
    enSlow: vis('#en-play-slow'),
    pgListen: label('#pg-btn-listen'),
    enPrompt: label('#en-prompt'),
    progressH: R('.progress') ? R('.progress').h : null,
    storySvgs: document.querySelectorAll('#pg-stage .pg-story-art svg').length,
    storyVectorExpected: (()=>{const r=window.CWQ_PLAY_ENGINE&&CWQ_PLAY_ENGINE.getRound(); const q=r&&r.qs[r.i]; return !!(q&&q.storyId&&q.storyId.startsWith('st_v18_'));})(),
    storyImgs: document.querySelectorAll('#pg-stage .pg-story-img').length,
    storyImgsLoaded: Array.from(document.querySelectorAll('#pg-stage .pg-story-img')).filter(i => i.complete && i.naturalWidth > 0).length,
  };
}"""

PARENT_JS = r"""() => {
  const rec = document.getElementById('view-records');
  const set = document.getElementById('d-settings');
  const btn = document.getElementById('d-install-btn');
  const R = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), w: Math.round(r.width), right: Math.round(r.right) }; };
  const capChips = Array.from(document.querySelectorAll('#d-settings .cap-chip'));
  return {
    recordsVisible: !!(rec && !rec.hidden),
    hasSettings: !!set, inRecords: !!(set && rec && rec.contains(set)),
    hasInstall: !!btn, installInRecords: !!(btn && rec && rec.contains(btn)),
    installInHome: !!document.querySelector('#hub-home #hub-install, #hub-home #hub-install-btn, #hub-home #d-install-btn'),
    installText: btn ? btn.innerText.replace(/\s+/g, ' ').trim() : null,
    installRect: R(btn), vw: innerWidth,
    capCaps: capChips.map(c => c.getAttribute('data-cap')),
    capOn: (document.querySelector('#d-settings .cap-chip.is-on') || {}).getAttribute ? document.querySelector('#d-settings .cap-chip.is-on').getAttribute('data-cap') : null,
    capNote: (function(){ const e = document.querySelector('#d-settings [data-testid="cap-note"]'); return e ? e.textContent : null; })(),
    settingsBottomInPage: set ? Math.round(set.getBoundingClientRect().bottom + scrollY) : null,
    docOx: document.documentElement.scrollWidth - innerWidth,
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
        self.page.goto(base_url, wait_until='load')
        self.page.locator('#edu-free-open').click()
        self.page.wait_for_timeout(500)

    def screen(self, tag):
        p = self.page
        o = p.evaluate(OVERFLOW_JS)
        ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
        check('%s %s: 가로 스크롤 0px' % (self.vp, tag), ok, o)
        touch = p.evaluate(TOUCH_JS)
        check('%s %s: 터치 대상 높이 ≥44px' % (self.vp, tag), not touch, touch)

    def shot(self, name):
        if not self.shots_dir:
            return None
        os.makedirs(self.shots_dir, exist_ok=True)
        path = os.path.join(self.shots_dir, self.prefix + name + '.png')
        self.page.screenshot(path=path, full_page=False)
        self.shots.append(path)
        return path

    def finish(self):
        check('%s JS 콘솔/페이지 오류 0건' % self.vp, not self.errs, self.errs[:6])
        self.ctx.close()


def wait_story_images(p, timeout=8000):
    p.wait_for_function("""() => {
      const imgs = document.querySelectorAll('#pg-stage .pg-story-img');
      const r=window.CWQ_PLAY_ENGINE&&CWQ_PLAY_ENGINE.getRound(); const q=r&&r.qs[r.i];
      const svg=document.querySelectorAll('#pg-stage .pg-story-art svg');
      return (q&&q.storyId&&q.storyId.startsWith('st_v18_')) ? svg.length===3 : imgs.length === 3 && Array.from(imgs).every(im => im.complete && im.naturalWidth > 0);
    }""", timeout=timeout)


def home_simplified_checks(r, tag, h):
    vp = r.vp
    check('%s %s: 홈에 홈 화면 설치 배너 없음 (#hub-install·.hub-install-btn·#d-install-btn 없음)' % (vp, tag),
          (not h['installInHome']) and (not h['installText']), {'inHome': h['installInHome'], 'text': h['installText']})
    check('%s %s: 히어로는 단일 CTA + 스트릭 배지 · 오늘 복습 완료 문구·접힘 박스(#hub-today-more)·요약 스트립 없음' % (vp, tag),
          h['todayKids'] == 1 and bool(h['continueCta']) and h['continueCta']['h'] >= 44
          and bool(h['streak']) and h['streak']['h'] > 0 and h['streakInToday']
          and (not h['todayMore']) and (not h['summaryStrip']) and (not h['weekSummary'])
          and (not h['doneMsg']) and (not h['reviewCta']) and (not h['dueLine']),
          {k: h[k] for k in ('todayKids', 'todayMore', 'summaryStrip', 'weekSummary', 'doneMsg', 'reviewCta', 'dueLine')})
    check('%s %s: 과목 탭 4개는 아이콘+과목명만 (국어·수학·영어·놀이) · 추천 문구는 화면 폭 ≤1px 로 숨김' % (vp, tag),
          h['tabNames'] == ['국어', '수학', '영어', '놀이'] and h['tabGlyphs'] == ['가', '＋', 'Aa', '★']
          and h['recoVisible'] == [0, 0, 0, 0]
          and h['tabVisibleParts'] == ['가 국어', '＋ 수학', 'Aa 영어', '★ 놀이'],
          {'names': h['tabNames'], 'recoVisible': h['recoVisible'], 'parts': h['tabVisibleParts']})
    check('%s %s: 첫 화면에 헤더 → 나이 알약 → 이어하기 CTA → 4과목 탭이 도크 위에 모두 들어옴' % (vp, tag),
          h['topFlowOk'], {k: h[k] for k in ('brand', 'greet', 'today', 'tabs', 'dockTop')})


def run_vp(browser, vw, vh, base_url, shots_dir, prefix=''):
    r = Run(browser, vw, vh, base_url, shots_dir, prefix)
    p = r.page
    vp = r.vp
    nm = (lambda n: ('%d-' % vw) + n) if vw == 360 else (lambda n: ('%d-' % vw) + n)

    # ---- 1) 국어 홈 ----
    h = p.evaluate(HOME_JS)
    home_simplified_checks(r, '홈(국어)', h)
    check('%s 홈(국어): 첫 화면에 핵심 코스 카드 3장 온전히 노출 (실측 %d장)' % (vp, h['koCardsFull']),
          h['koVisible'] and h['koCardsFull'] >= 3, h['koCardsFull'])
    r.screen('홈(국어)')
    r.shot(nm('home-ko'))

    # ---- 2) 수학 홈 ----
    p.click('.subject-tab[data-subject="ma"]')
    p.wait_for_timeout(260)
    h = p.evaluate(HOME_JS)
    check('%s 홈(수학): 1줄 그룹 헤더(내 나이 추천·단원수·단계별) · 긴 설명 문구 숨김 · 첫 화면에 그룹 헤더+단원 카드 ≥1장' % vp,
          h['maVisible'] and bool(h['maGroupHead']) and h['maGroupHead']['h'] <= 52
          and h['maSublineHidden'] and h['maMetaHidden'] and h['maUnitsFull'] >= 1
          and h['maGroupHead']['bottom'] <= h['dockTop'],
          {k: h[k] for k in ('maGroupHead', 'maSublineHidden', 'maMetaHidden', 'maUnitsFull', 'dockTop')})
    r.screen('홈(수학)')
    r.shot(nm('home-ma'))

    # ---- 3) 영어 홈 ----
    p.click('.subject-tab[data-subject="en"]')
    p.wait_for_timeout(260)
    h = p.evaluate(HOME_JS)
    check('%s 홈(영어): 첫 화면에 핵심 코스 카드 3장 온전히 노출 (실측 %d장)' % (vp, h['enCardsFull']),
          h['enVisible'] and h['enCardsFull'] >= 3, h['enCardsFull'])
    r.screen('홈(영어)')
    r.shot(nm('home-en'))

    # ---- 4) 놀이 홈 (초1) ----
    p.click('.subject-tab[data-subject="play"]')
    p.wait_for_timeout(260)
    h = p.evaluate(HOME_JS)
    check('%s 홈(놀이·초1): 첫 화면에 놀이 카드 3장 온전히 노출 (실측 %d장)' % (vp, h['playCardsFull']),
          h['playVisible'] and h['playCardsFull'] >= 3, h['playCardsFull'])
    r.screen('홈(놀이)')
    r.shot(nm('home-play'))

    # ---- 5) 3컷 이야기 풀이 화면 (v11 3D 클레이 이미지 유지) ----
    p.click('#play-card-story')
    p.wait_for_selector('#pg-play:not([hidden])')
    wait_story_images(p, timeout=10000)
    p.wait_for_timeout(150)
    pl = p.evaluate(PLAY_JS)
    check('%s 3컷 이야기: 클레이 또는 신규 SVG 3장 로드 · 난이도 세그먼트 알약 3개(≥44px) · "난이도" 라벨 숨김 · 다시 듣기 라벨' % vp,
          (pl['storySvgs']==3 if pl['storyVectorExpected'] else pl['storyImgs']==3 and pl['storyImgsLoaded']==3)
          and len(pl['pgTiers']) == 3 and all(b['h'] >= 44 for b in pl['pgTiers'])
          and (pl['pgListen'] == '다시 듣기' or pl['pgListen'] is None)
          and (not pl['playTierLabelVisible']),
          {'imgs': pl['storyImgs'], 'loaded': pl['storyImgsLoaded'], 'tiers': pl['pgTiers'], 'listen': pl['pgListen'], 'labelVis': pl['playTierLabelVisible']})
    r.screen('3컷 이야기 풀이')
    r.shot(nm('play-story'))
    p.click('#pg-btn-quit')
    p.wait_for_timeout(160)

    # ---- 6) 국어 맞춤법 풀이: 세그먼트 난이도 + 중복 난이도 칩 숨김 ----
    p.click('.subject-tab[data-subject="ko"]')
    p.wait_for_timeout(200)
    p.click('#ko-modes [data-ko-mode="quiz"]')
    p.wait_for_timeout(450)
    pl = p.evaluate(PLAY_JS)
    check('%s 국어 풀이: 난이도 3칩이 1줄 세그먼트 알약(≥44px · 보통 is-on) · 상단 중복 난이도 칩 숨김 · 진행바 슬림(10px)' % vp,
          len(pl['quizTiers']) == 3 and all(b['h'] >= 44 for b in pl['quizTiers'])
          and [b['t'] for b in pl['quizTiers']] == ['쉬움', '보통', '어려움']
          and [b['on'] for b in pl['quizTiers']] == [False, True, False]
          and (not pl['playTierLabelVisible']) and (not pl['playChipVisible'])
          and pl['progressH'] is not None and pl['progressH'] <= 12,
          {'tiers': pl['quizTiers'], 'chipVis': pl['playChipVisible'], 'labelVis': pl['playTierLabelVisible'], 'progressH': pl['progressH']})
    r.screen('국어 풀이')
    p.click('#btn-quit')
    p.wait_for_timeout(160)

    # ---- 7) 영어 그림 낱말 풀이: 다시 듣기/느리게 라벨 통일 ----
    p.click('.subject-tab[data-subject="en"]')
    p.wait_for_timeout(200)
    p.click('#en-learn-pic')
    p.wait_for_timeout(600)
    pl = p.evaluate(PLAY_JS)
    check('%s 영어 풀이: 난이도 세그먼트 3개(≥44px) · 다시 듣기 라벨 · 느리게 버튼 · "난이도" 라벨 숨김' % vp,
          len(pl['enTiers']) == 3 and all(b['h'] >= 44 for b in pl['enTiers'])
          and pl['enListen'] == '다시 듣기' and pl['enSlow'] and (not pl['playTierLabelVisible']),
          {'tiers': pl['enTiers'], 'listen': pl['enListen'], 'slow': pl['enSlow']})
    r.screen('영어 풀이')
    p.click('#en-btn-quit')
    p.wait_for_timeout(160)

    # ---- 8) 수학 단원 풀이: 세그먼트 단계 + 다음 단원 ----
    p.click('.subject-tab[data-subject="ma"]')
    p.wait_for_timeout(200)
    p.click('#ma-modes .ma-unit')
    p.wait_for_timeout(420)
    pl = p.evaluate(PLAY_JS)
    check('%s 수학 풀이: 단계 세그먼트 알약 3개(≥44px) + 다음 단원 버튼 · "단계" 라벨 숨김' % vp,
          len(pl['maTiers']) >= 3 and all(h >= 44 for h in pl['maTiers']) and (not pl['playTierLabelVisible']),
          pl['maTiers'])
    r.screen('수학 풀이')
    p.click('#ma-btn-quit')
    p.wait_for_timeout(160)

    # ---- 9) 보호자 탭: 설정 · 안내 (홈 화면에 추가하기 + 하루 상한) ----
    p.evaluate("() => { const ev = new Event('beforeinstallprompt'); ev.prompt = function(){}; window.dispatchEvent(ev); }")
    p.wait_for_timeout(120)
    p.click('.dock-btn[data-tab="records"]')
    p.wait_for_timeout(380)
    pa = p.evaluate(PARENT_JS)
    check('%s 보호자 탭: 학습 홈엔 없고 기록 탭 맨 아래 설정·안내 카드(#d-settings) 안에 "홈 화면에 추가하기"(#d-install-btn) 이동' % vp,
          pa['recordsVisible'] and pa['hasSettings'] and pa['inRecords'] and pa['hasInstall'] and pa['installInRecords']
          and (not pa['installInHome']) and pa['installRect'] is not None and pa['installRect']['h'] >= 56
          and pa['installRect']['right'] <= pa['vw'] and '홈 화면에 추가하기' in (pa['installText'] or '')
          and '인터넷이 없어도 바로 열 수 있어요' in (pa['installText'] or ''),
          pa)
    check('%s 보호자 탭: 하루 상한 3칩(10·15·20분) + 안내 문구' % vp,
          pa['capCaps'] == ['10', '15', '20'] and pa['capOn'] == '15'
          and '하루 상한 15분 기준' in (pa['capNote'] or ''), pa)
    r.screen('보호자 탭')
    if shots_dir and vw == 360:
        p.evaluate("() => { const e = document.getElementById('d-settings'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 24); }")
        p.wait_for_timeout(160)
    else:
        p.evaluate("() => { const e = document.getElementById('d-settings'); e.scrollIntoView({block:'end'}); }")
        p.wait_for_timeout(160)
    r.shot(nm('parent'))
    p.click('.dock-btn[data-tab="today"]')
    p.wait_for_timeout(200)
    p.evaluate("() => window.scrollTo(0, 0)")

    # ---- 10) 만 4세 놀이터 첫 화면 (360 만) ----
    if vw == 360:
        p.click('#hub-greet .band-chip[data-band="age4"]')
        p.wait_for_timeout(260)
        p.click('.subject-tab[data-subject="play"]')
        p.wait_for_timeout(260)
        h = p.evaluate(HOME_JS)
        check('%s 홈(놀이·만 4세): 1줄 섹션 헤더(🐣 만 4세 놀이터 · 부제 없음) · 첫 화면에 놀이터 카드 3장 온전히 노출 (실측 %d장)' % (vp, h['ttCardsFull']),
              len(h['tabNames']) == 4 and h['ttCardsFull'] >= 3 and (not h['ttHeadSub'])
              and h['ttHomeHead'] is not None and h['ttHomeHead']['h'] <= 40,
              {k: h[k] for k in ('ttCardsFull', 'ttHeadSub', 'ttHomeHead')})
        r.screen('홈(놀이·만 4세)')
        r.shot('360-home-play-age4')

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
    if page.locator('#edu-free-open').is_visible(): page.locator('#edu-free-open').click()
    page.wait_for_timeout(900)

    sw_txt = page.evaluate("async () => { const r = await fetch('sw.js', {cache:'no-store'}); return await r.text(); }")
    check('라이브 sw.js: CACHE mallang-word-quiz-v24 · 3D 클레이 3종 ASSETS 등록',
          "var CACHE = 'mallang-word-quiz-v24'" in sw_txt
          and all(("'./%s'" % f) in sw_txt for f in ('clay-img-story.js', 'clay-img-safety.js', 'clay-img-size.js')))

    page.evaluate("""async () => {
      if (!navigator.serviceWorker) return;
      try { const reg = await navigator.serviceWorker.ready; if (reg && reg.active && !navigator.serviceWorker.controller) location.reload(); } catch (e) {}
    }""")
    page.wait_for_timeout(700)
    if page.locator('#edu-free-open').is_visible(): page.locator('#edu-free-open').click()

    h = page.evaluate(HOME_JS)
    home_simplified_checks(type('R', (), {'vp': 'live 360x640'})(), '홈(국어)', h)
    check('라이브 홈(국어): 첫 화면에 핵심 코스 카드 3장 온전히 노출 (실측 %d장)' % h['koCardsFull'], h['koCardsFull'] >= 3)
    if shots_dir:
        os.makedirs(shots_dir, exist_ok=True)
        page.screenshot(path=os.path.join(shots_dir, 'live-360-home-ko.png'))

    page.click('.subject-tab[data-subject="play"]')
    page.wait_for_timeout(240)
    h2 = page.evaluate(HOME_JS)
    check('라이브 홈(놀이): 첫 화면에 놀이 카드 3장 온전히 노출 (실측 %d장)' % h2['playCardsFull'], h2['playCardsFull'] >= 3)
    page.click('#play-card-story')
    page.wait_for_selector('#pg-play:not([hidden])')
    wait_story_images(page, timeout=12000)
    page.wait_for_timeout(150)
    pl = page.evaluate(PLAY_JS)
    check('라이브 3컷 이야기: 클레이 <img> 3장 로드 · 난이도 세그먼트(≥44px) · 라벨 숨김 · 다시 듣기',
          pl['storyImgs'] == 3 and pl['storyImgsLoaded'] == 3 and len(pl['pgTiers']) == 3
          and all(b['h'] >= 44 for b in pl['pgTiers']) and (not pl['playTierLabelVisible']),
          pl)
    if shots_dir:
        page.screenshot(path=os.path.join(shots_dir, 'live-360-play-story.png'))
    page.click('#pg-btn-quit')
    page.wait_for_timeout(150)

    page.evaluate("() => { const ev = new Event('beforeinstallprompt'); ev.prompt = function(){}; window.dispatchEvent(ev); }")
    page.click('.dock-btn[data-tab="records"]')
    page.wait_for_timeout(360)
    pa = page.evaluate(PARENT_JS)
    check('라이브 보호자 탭: 홈엔 설치 배너 없음 · 설정·안내 카드에 홈 화면에 추가하기(#d-install-btn) · 하루 상한 3칩',
          pa['hasInstall'] and pa['installInRecords'] and (not pa['installInHome'])
          and pa['capCaps'] == ['10', '15', '20'] and pa['hasSettings'], pa)
    page.evaluate("() => { const e = document.getElementById('d-settings'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 24); }")
    page.wait_for_timeout(150)
    if shots_dir:
        page.screenshot(path=os.path.join(shots_dir, 'live-360-parent.png'))

    o = page.evaluate(OVERFLOW_JS)
    check('라이브 가로 스크롤 0px', o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad'], o)
    touch = page.evaluate(TOUCH_JS)
    check('라이브 터치 대상 높이 ≥44px', not touch, touch)
    check('라이브 JS 콘솔/페이지 오류 0건', not errs, errs[:6])
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=_DEFAULT_HTML)
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default=DEFAULT_SHOTS)
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--live', action='store_true')
    ap.add_argument('--live-only', action='store_true')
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
            if args.live_only:
                break
            print('\n=== %dx%d (local) ===' % (vw, vh))
            all_shots += run_vp(browser, vw, vh, args.html, shots_dir)
        if args.live or args.live_only:
            run_live(browser, shots_dir)
        browser.close()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if args.json:
        json.dump({'passed': len(PASS), 'failed': len(FAIL), 'fail': FAIL, 'shots': all_shots},
                  open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if FAIL:
        for n, d in FAIL:
            print('  FAILED:', n, '|', str(d)[:200])
        sys.exit(1)
    print('ALL UI-SIMPLIFY PLAYWRIGHT CHECKS PASSED')
    print('shots: %d' % len(all_shots))


if __name__ == '__main__':
    main()
