# -*- coding: utf-8 -*-
"""만 4세 연령대 + 만 4세 놀이터 5종 — Playwright headless Chromium 검증.

로컬(file://.../index.html) 과 라이브(https://mixqz.github.io/claw-word-quiz/) 둘 다 지원:
  python3 tools/verify_age4.py
  python3 tools/verify_age4.py --url https://mixqz.github.io/claw-word-quiz/

확인 항목 (360×640 · 390×720 · 412×780)
  - 7개 나이 알약(만 4세~초3) 한 줄 · 잘림 0 · 가로 페이지 넘침 0px
  - 만 4세 선택 → 홈 · 이어하기 CTA "놀이 · 1~5 개수 세기 놀이 · 쉬움 · 6문제" · 놀이 탭 맨 위 '🐣 만 4세 놀이터'
  - 놀이터 5종 실제 탭·응답·피드백: color · size · memory · count · same
  - 큰 터치 타겟: 놀이터 카드·선택지·숫자 버튼·메모리 카드·세기 그림 ≥ 64px · 보이는 버튼 ≥ 44px
  - 오답 → 부드러운 재시도(빨간 .is-wrong 0) → 정답 → 다음 → 결과(별점) → 이어하기 복원 · 새로고침 후 이어하기
  - 화면마다 가로 스크롤 0px · JS 콘솔/페이지 오류 0건 · 라이브에서는 sw.js v9 캐시 확인

스크린샷: /workspace/downloads/age4-shots/
  360-home-age4.png · 360-play-age4-top.png · 360-game-color.png · 360-game-size.png ·
  360-game-memory.png · 360-game-count.png · 360-game-same.png (+ 390/412 변형)
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright

EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_HTML = 'file://' + os.path.join(os.path.dirname(_HERE), 'index.html')
VIEWPORTS = [(360, 640), (390, 720), (412, 780)]
TODDLER_GAMES = ['color', 'size', 'memory', 'count', 'same']
GAME_NAMES = {'color': '색깔 짝꿍 찾기', 'size': '크기 비교 놀이', 'memory': '동물·사물 짝짓기',
              'count': '1~5 개수 세기 놀이', 'same': '같은 그림 · 다른 하나'}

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
  for (const sel of ['#screen-home','#ko-home','#ma-home','#en-home','#play-home','#hub-home','#pg-play','#pg-result','#toddler-modes','#play-modes']) {
    const el = document.querySelector(sel);
    if (!el || el.hidden) continue;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > innerWidth + 0.5) bad.push([sel, Math.round(r.right)]);
  }
  for (const sel of ['#toddler-modes .pg-card','#pg-choices .pg-choice','#tt-mem-board','#tt-count-items','#pg-result .result-card']) {
    for (const el of document.querySelectorAll(sel)) {
      const r = el.getBoundingClientRect();
      if (r.width > 0 && (r.right > innerWidth + 0.5 || r.left < -0.5)) bad.push([sel, Math.round(r.left), Math.round(r.right)]);
    }
  }
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0, bad: bad.slice(0, 6) };
}"""

PILLS_JS = r"""() => {
  const chips = Array.from(document.querySelectorAll('#hub-greet .band-chip'));
  const row = document.getElementById('hub-band-row');
  const rr = row.getBoundingClientRect();
  const rects = chips.map(c => { const r = c.getBoundingClientRect(); return { t: c.textContent, l: r.left, r: r.right, top: r.top, h: r.height, cw: c.clientWidth, sw: c.scrollWidth }; });
  return {
    n: chips.length, texts: chips.map(c => c.textContent),
    clipped: rects.filter(r => r.sw > r.cw + 1 || r.r > rr.right + 0.5 || r.l < rr.left - 0.5).map(r => r.t),
    sameRow: rects.every(r => Math.abs(r.top - rects[0].top) < 1.5),
    rowOverflow: row.scrollWidth - row.clientWidth,
    minH: Math.min(...rects.map(r => Math.round(r.h))),
    maxRight: Math.max(...rects.map(r => Math.round(r.r))), vw: innerWidth,
    active: (document.querySelector('#hub-greet .band-chip.is-on') || {}).textContent
  };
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

BIG_TARGET_JS = r"""() => {
  const sels = ['#toddler-modes .pg-card', '#pg-choices .pg-choice', '#tt-mem-board .tt-mem-card', '#tt-count-items .tt-count-item'];
  const out = [];
  for (const sel of sels) {
    for (const el of document.querySelectorAll(sel)) {
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden') continue;
      const r = el.getBoundingClientRect();
      if (r.width < 1 || r.height < 1) continue;
      let p = el, hid = false;
      while (p && p !== document.body) { const ps = getComputedStyle(p); if (ps.display === 'none' || ps.visibility === 'hidden') { hid = true; break; } p = p.parentElement; }
      if (hid) continue;
      if (r.height < 63.5) out.push([sel, el.id || el.className, Math.round(r.width), Math.round(r.height)]);
    }
  }
  return out.slice(0, 12);
}"""

STATE_JS = r"""() => {
  const st = CWQ_TEST.state();
  const r = st.pgRound;
  return {
    pgVisible: !document.getElementById('pg-play').hidden,
    resultVisible: !document.getElementById('pg-result').hidden,
    pgScreen: st.pgScreen,
    game: r ? r.game : null, tier: r ? r.tier : null, i: r ? r.i : null, n: r ? r.qs.length : null,
    score: r ? r.score : null,
    prompt: (document.getElementById('pg-prompt') || {}).textContent || '',
    fbClass: document.getElementById('pg-feedback').className,
    fbText: document.getElementById('pg-feedback').textContent.slice(0, 120),
    nextVisible: !!document.getElementById('btn-next') && !document.getElementById('next-bar').hidden,
    onTier: (document.querySelector('#pg-play-tiers .is-on') || {}).getAttribute ? document.querySelector('#pg-play-tiers .is-on').getAttribute('data-pg-tier') : null,
    isWrongBtns: document.querySelectorAll('#pg-choices .is-wrong').length,
    isTryBtns: document.querySelectorAll('#pg-choices .is-tryagain').length
  };
}"""


class Run:
    def __init__(self, browser, vw, vh, url, shots_dir):
        self.vw = vw
        self.vh = vh
        self.vp = '%dx%d' % (vw, vh)
        self.ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True,
                                       device_scale_factor=2)
        self.page = self.ctx.new_page()
        self.errs = []
        self.page.on('pageerror', lambda e: self.errs.append('pageerror: ' + str(e)))
        self.page.on('console', lambda m: self.errs.append('console: ' + m.text) if m.type == 'error' else None)
        self.url = url
        self.shots_dir = shots_dir
        self.shots = []
        self.page.goto(url, wait_until='load')
        self.page.wait_for_timeout(450)

    def shot_name(self, base):
        return ('%d-%s.png' % (self.vw, base)) if self.vw == 360 else ('%d-%s.png' % (self.vw, base))

    def screen(self, tag, shot=None):
        p = self.page
        o = p.evaluate(OVERFLOW_JS)
        ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
        check('%s %s: 가로 스크롤 0px' % (self.vp, tag), ok, o)
        touch = p.evaluate(TOUCH_JS)
        check('%s %s: 보이는 버튼 터치 높이 ≥44px' % (self.vp, tag), not touch, touch)
        if shot and self.shots_dir:
            os.makedirs(self.shots_dir, exist_ok=True)
            path = os.path.join(self.shots_dir, shot)
            p.screenshot(path=path, full_page=False)
            self.shots.append(path)

    def finish(self):
        check('%s JS 콘솔/페이지 오류 0건' % self.vp, not self.errs, self.errs[:6])
        self.ctx.close()


def answer(p, gid, correct=True):
    """현재 문항을 실제 클릭으로 답한다 (Playwright 실제 클릭)."""
    info = p.evaluate("""() => {
      const r = CWQ_TEST.state().pgRound; const q = r.qs[r.i];
      return { game: r.game, need: q.need || 1, answerIndex: q.answerIndex,
               answerIndexes: q.answerIndexes || null, choices: q.choices ? q.choices.length : 0 };
    }""")
    if gid == 'color':
        idxs = info['answerIndexes'] or [info['answerIndex']]
        if correct:
            for idx in idxs:
                p.locator('#pg-choices [data-tt-choice="%d"]' % idx).click()
                p.wait_for_timeout(60)
        else:
            wrong = [i for i in range(info['choices']) if i not in idxs][0]
            p.locator('#pg-choices [data-tt-choice="%d"]' % wrong).click()
    else:
        idx = info['answerIndex'] if correct else (info['answerIndex'] + 1) % info['choices']
        p.locator('#pg-choices [data-tt-choice="%d"]' % idx).click()
    p.wait_for_timeout(110)
    return info


def run_vp(browser, vw, vh, url, shots_dir, is_live):
    r = Run(browser, vw, vh, url, shots_dir)
    p = r.page
    vp = r.vp

    # 0) 첫 로드 · 7개 나이 알약
    pills = p.evaluate(PILLS_JS)
    check('%s 홈: 나이 알약 7개(만 4세~초3) 한 줄 · 잘림 0 · 줄 넘침 0px · 높이 ≥44px · 기본 초1 활성'
          % vp, pills['n'] == 7 and pills['texts'] == ['만 4세', '만 5세', '만 6세', '만 7세', '초1', '초2', '초3']
          and not pills['clipped'] and pills['sameRow'] and pills['rowOverflow'] <= 0
          and pills['minH'] >= 44 and pills['active'] == '초1' and pills['maxRight'] <= vw, pills)
    check('%s 첫 로드 localStorage 쓰기 0' % vp, p.evaluate('localStorage.length') == 0, p.evaluate('localStorage.length'))
    r.screen('홈 기본(초1)')

    # 1) 만 4세 선택 → 홈 · CTA
    p.locator('#hub-greet .band-chip[data-band="age4"]').click()
    p.wait_for_timeout(180)
    home = p.evaluate("""() => ({
      active: (document.querySelector('#hub-greet .band-chip.is-on') || {}).textContent,
      title: document.getElementById('continue-title').textContent,
      sub: document.getElementById('continue-sub').textContent,
      reco: Array.from(document.querySelectorAll('[data-testid^="hub-reco-"]')).map(e => e.textContent),
      brand: (document.querySelector('[data-testid="hub-reco-ko"]') || {}).getAttribute ? document.querySelector('[data-testid="hub-reco-ko"]').getAttribute('data-reco-tier') : null
    })""")
    check('%s 만 4세 알약 1탭 → 홈 활성 "만 4세" · 과목 추천 4개 "만 4세 · 쉬움" · 이어하기 CTA "바로 시작하기 · 놀이 · 1~5 개수 세기 놀이 · 쉬움 · 6문제"'
          % vp, home['active'] == '만 4세' and home['title'] == '바로 시작하기' and home['reco'] == ['만 4세 · 쉬움'] * 4
          and home['brand'] == 'easy' and '놀이' in home['sub'] and '1~5 개수 세기 놀이' in home['sub']
          and '쉬움' in home['sub'] and '6문제' in home['sub'], home)
    r.screen('홈 만 4세', shot=r.shot_name('home-age4'))

    # 2) 놀이 탭 → 만 4세 놀이터 맨 위
    p.locator('.subject-tab[data-subject="play"]').click()
    p.wait_for_timeout(200)
    play = p.evaluate("""() => {
      const t = document.getElementById('toddler-modes'), m = document.getElementById('play-modes');
      const tr = t.getBoundingClientRect(), mr = m.getBoundingClientRect();
      const cards = Array.from(document.querySelectorAll('#toddler-modes [data-tt-game]'));
      return { playShown: !document.getElementById('play-home').hidden,
        toddlerTop: tr.top, modesTop: mr.top, firstChild: document.getElementById('play-home').children[0].id,
        isAge4: document.getElementById('tt-home-head').classList.contains('is-age4'),
        head: document.getElementById('tt-home-head').textContent,
        ids: cards.map(c => c.getAttribute('data-tt-game')),
        names: cards.map(c => c.querySelector('.pg-card-name').textContent),
        metas: cards.map(c => c.querySelector('.pg-card-meta').textContent),
        cardHeights: cards.map(c => Math.round(c.getBoundingClientRect().height)),
        oldCards: document.querySelectorAll('#play-modes [data-play-game]').length };
    }""")
    check('%s 놀이 탭 1탭 → 🐣 만 4세 놀이터가 맨 위(시각 순서) · 5카드(color·size·memory·count·same) · 카드 높이 ≥64px · 아래 기존 놀이 5종 유지'
          % vp, play['playShown'] and play['firstChild'] == 'toddler-modes' and play['isAge4']
          and '만 4세 놀이터' in play['head'] and play['ids'] == TODDLER_GAMES
          and play['names'] == [GAME_NAMES[g] for g in TODDLER_GAMES]
          and play['toddlerTop'] < play['modesTop']
          and all('만 4세 · 쉬움 추천' in m for m in play['metas'])
          and min(play['cardHeights']) >= 64 and play['oldCards'] == 5, play)
    r.screen('놀이 탭 만 4세 놀이터', shot=r.shot_name('play-age4-top'))
    big = p.evaluate(BIG_TARGET_JS)
    check('%s 만 4세 놀이터 카드 터치 타겟 ≥64px' % vp, not big, big)

    # 3) color — 색깔 짝꿍 찾기
    p.locator('#play-card-color').click()
    p.wait_for_timeout(220)
    st = p.evaluate(STATE_JS)
    check('%s color 1탭 시작: #pg-play · easy · 6문항 · 프롬프트 1줄 · 난이도 칩 쉬움 is-on'
          % vp, st['pgVisible'] and st['game'] == 'color' and st['tier'] == 'easy' and st['n'] == 6
          and st['prompt'].strip() and st['onTier'] == 'easy', st)
    r.screen('깔깔 짝꿍 찾기', shot=r.shot_name('game-color') if vw == 360 else None)
    big = p.evaluate(BIG_TARGET_JS)
    check('%s color 선택지(색깔 버블) 버튼 높이 ≥64px' % vp, not big, big)
    answer(p, 'color', correct=False)
    st = p.evaluate(STATE_JS)
    check('%s color 오답 → 잠금 없음 · 빨간 .is-wrong 0 · 부드러운 흔들림(.is-tryagain) · "다시 찾아볼까?" · 다음 버튼 숨김'
          % vp, st['pgScreen'] == 'play' and st['isWrongBtns'] == 0 and st['isTryBtns'] >= 1
          and st['fbClass'] == 'feedback show soft' and '다시' in st['fbText'] and not st['nextVisible'], st)
    answer(p, 'color', correct=True)
    st = p.evaluate(STATE_JS)
    check('%s color 정답 → 팡(.is-found) 피드백 ok · 다음 버튼 노출 · 첫 시도 오답이므로 점수는 0 유지'
          % vp, st['fbClass'] == 'feedback show ok' and '찾았어요' in st['fbText'] and st['nextVisible']
          and p.evaluate("document.querySelectorAll('#pg-choices .tt-color-choice.is-found').length") >= 1
          and p.evaluate('CWQ_TEST.state().pgRound.score') == 0, st)
    p.locator('#btn-next').click()
    p.wait_for_timeout(150)
    answer(p, 'color', correct=True)
    check('%s color 다음 문제 첫 시도 정답 → 점수 1' % vp,
          p.evaluate('CWQ_TEST.state().pgRound.score') == 1 and p.evaluate('CWQ_TEST.state().pgRound.i') == 1)
    p.locator('#pg-btn-quit').click()
    p.wait_for_timeout(150)

    # 4) size — 크기 비교 놀이
    p.locator('#play-card-size').click()
    p.wait_for_timeout(220)
    st = p.evaluate(STATE_JS)
    size_vis = p.evaluate("""() => {
      const els = Array.from(document.querySelectorAll('#pg-choices .tt-size-choice'));
      return { n: els.length, hs: els.map(e => Math.round(e.getBoundingClientRect().height)),
        art: els.map(e => Math.round(e.querySelector('.tt-size-art').getBoundingClientRect().height)),
        svgs: document.querySelectorAll('#pg-choices .tt-size-svg').length + document.querySelectorAll('#pg-choices .tt-size-clay').length };
    }""")
    check('%s size 1탭 시작: easy · 6문항 · 큰 그림 2장 나란히(#pg-choices 2칸) · 그림 표시 높이 >40px · 버튼 높이 ≥64px'
          % vp, st['pgVisible'] and st['game'] == 'size' and st['tier'] == 'easy' and st['n'] == 6
          and size_vis['n'] == 2 and size_vis['svgs'] == 2 and min(size_vis['art']) > 40
          and min(size_vis['hs']) >= 64, (st, size_vis))
    r.screen('크기 비교 놀이', shot=r.shot_name('game-size') if vw == 360 else None)
    answer(p, 'size', correct=True)
    st = p.evaluate(STATE_JS)
    check('%s size 정답 → 피드백 ok("딩동댕! N번 큰/작은 …") · 다음 버튼' % vp,
          st['fbClass'] == 'feedback show ok' and '번' in st['fbText'] and st['nextVisible'], st)
    # hard 1탭 → 3지선다
    p.locator('#pg-play-tiers [data-pg-tier="hard"]').click()
    p.wait_for_timeout(200)
    hard = p.evaluate("""() => ({ tier: CWQ_TEST.state().pgRound.tier, i: CWQ_TEST.state().pgRound.i,
      choices: document.querySelectorAll('#pg-choices .tt-size-choice').length,
      hs: Array.from(document.querySelectorAll('#pg-choices .tt-size-choice')).map(e => Math.round(e.getBoundingClientRect().height)),
      prompt: document.getElementById('pg-prompt').textContent })""")
    check('%s size 어려움 칩 1탭 → 새 판(hard·i=0) · 3지선다 · "가장 큰/작은/긴/짧은/높은/낮은" 질문 · 버튼 ≥64px'
          % vp, hard['tier'] == 'hard' and hard['i'] == 0 and hard['choices'] == 3
          and min(hard['hs']) >= 64 and ('가장' in hard['prompt']), hard)
    r.screen('크기 비교 놀이 어려움')
    p.locator('#pg-btn-quit').click()
    p.wait_for_timeout(150)

    # 5) memory — 동물·사물 짝짓기
    p.locator('#play-card-memory').click()
    p.wait_for_timeout(220)
    st = p.evaluate(STATE_JS)
    cards = p.evaluate("""() => Array.from(document.querySelectorAll('#tt-mem-board .tt-mem-card')).map(e => ({ w: Math.round(e.getBoundingClientRect().width), h: Math.round(e.getBoundingClientRect().height) }))""")
    check('%s memory 1탭 시작: easy 4장(2쌍) · 모두 뒷면 · 카드 ≥64px'
          % vp, st['pgVisible'] and st['game'] == 'memory' and st['tier'] == 'easy' and st['n'] == 2
          and len(cards) == 4 and min(c['h'] for c in cards) >= 64
          and p.evaluate("document.querySelectorAll('#tt-mem-board .is-flipped').length") == 0, (st, cards))
    r.screen('동물·사물 짝짓기', shot=r.shot_name('game-memory') if vw == 360 else None)
    # 일부러 다른 짝 두 장 → 잠시 뒤 부드럽게 다시 뒤집힘
    mis = p.evaluate("""() => { const d = CWQ_TEST.state().pgRound.deck; let a = -1, b = -1;
      for (let i = 0; i < d.length; i++) { if (a === -1) a = i; else if (d[i].pairId !== d[a].pairId) { b = i; break; } }
      return [a, b]; }""")
    p.locator('#tt-mem-board [data-tt-card="%d"]' % mis[0]).click()
    p.wait_for_timeout(120)
    p.locator('#tt-mem-board [data-tt-card="%d"]' % mis[1]).click()
    p.wait_for_timeout(180)
    mid = p.evaluate(STATE_JS)
    check('%s memory 다른 짝 → "다시 뒤집어 볼까?" 부드러운 안내 · 빨간 표시 0 · 잠시 잠김'
          % vp, mid['fbClass'] == 'feedback show soft' and '다시 뒤집어' in mid['fbText']
          and mid['isWrongBtns'] == 0
          and p.evaluate("document.querySelectorAll('#tt-mem-board .is-flipped').length") == 2, mid)
    p.wait_for_timeout(1050)
    flipped_back = p.evaluate("document.querySelectorAll('#tt-mem-board .is-flipped').length")
    check('%s memory 틀린 짝은 약 0.9초 뒤 부드럽게 다시 뒤집힌다 (뒤집힌 카드 0장)' % vp, flipped_back == 0, flipped_back)
    # 모든 짝 맞춰 완료
    for _ in range(2):
        pr = p.evaluate("""() => { const r = CWQ_TEST.state().pgRound; const d = r.deck;
          const done = {}; for (let i = 0; i < r.i; i++) done[r.qs[i].pairId] = 1;
          let pid = null; for (let j = 0; j < r.qs.length; j++) if (!done[r.qs[j].pairId]) { pid = r.qs[j].pairId; break; }
          const idx = []; for (let k = 0; k < d.length; k++) if (d[k].pairId === pid) idx.push(k);
          return idx; }""")
        p.locator('#tt-mem-board [data-tt-card="%d"]' % pr[0]).click()
        p.wait_for_timeout(120)
        p.locator('#tt-mem-board [data-tt-card="%d"]' % pr[1]).click()
        p.wait_for_timeout(140)
    p.wait_for_timeout(900)
    res = p.evaluate("""() => ({
      visible: !document.getElementById('pg-result').hidden, pgHidden: document.getElementById('pg-play').hidden,
      stars: document.querySelectorAll('#pg-result .pg-star.is-on').length,
      aria: (document.querySelector('#pg-result .pg-stars') || {}).getAttribute ? document.querySelector('#pg-result .pg-stars').getAttribute('aria-label') : null,
      big: (document.querySelector('#pg-result .score-big') || {}).textContent,
      total: (document.querySelector('#pg-result .score-total') || {}).textContent,
      retry: !!document.getElementById('pg-res-retry'), home: !!document.getElementById('pg-res-home'),
      title: (document.querySelector('#pg-result .result-title') || {}).textContent })""")
    check('%s memory 짝 모두 맞추면 결과: 별 3개 팡파르 · 2 / 2 · 다시 하기 · 놀이 탭으로'
          % vp, res['visible'] and res['pgHidden'] and res['stars'] == 3 and res['aria'] == '별 3개'
          and res['big'] == '2' and res['total'] == '/ 2' and res['retry'] and res['home'], res)
    r.screen('짝짓기 결과')
    p.locator('#pg-res-home').click()
    p.wait_for_timeout(180)
    check('%s 결과 "놀이 탭으로" → 놀이 탭 복귀 · 놀이터 카드에 "완료 1판 · 최고 2/2"' % vp,
          p.is_visible('#play-home') and p.is_visible('#toddler-modes')
          and '완료 1판' in p.inner_text('#play-card-memory'))
    # 일단 홈으로 가서 이어하기 확인 위해 play 탭 유지

    # 6) count — 1~5 개수 세기 놀이 (톡톡 세기 → 숫자 버튼 → 결과까지)
    p.locator('#play-card-count').click()
    p.wait_for_timeout(220)
    q = p.evaluate("""() => { const r = CWQ_TEST.state().pgRound; const q = r.qs[r.i];
      return { n: q.n, choices: q.choices, answerIndex: q.answerIndex, kind: q.kind }; }""")
    r.screen('개수 세기 놀이', shot=r.shot_name('game-count') if vw == 360 else None)
    big = p.evaluate(BIG_TARGET_JS)
    check('%s count: 그림 %d개 · 숫자 버튼 %d개 모두 높이 ≥64px · 그림 버튼 ≥64px'
          % (vp, q['n'], len(q['choices'])), not big, big)
    # 그림 두 개(또는 하나) 톡톡 → 카운터 · 번호 배지
    taps = min(2, q['n'])
    for t in range(taps):
        p.locator('#tt-count-items [data-tt-item="%d"]' % t).click()
        p.wait_for_timeout(90)
    live = p.inner_text('#tt-count-live')
    nums = p.evaluate("Array.from(document.querySelectorAll('#tt-count-items .tt-count-no')).map(e => e.textContent).filter(t => t)")
    check('%s count 하나씩 톡톡 → 카운터 "%d" · 번호 배지 %s · 누른 그림 강조(.is-counted)'
          % (vp, taps, str(list(range(1, taps + 1)))), live == str(taps) and nums == [str(i) for i in range(1, taps + 1)]
          and p.evaluate("document.querySelectorAll('#tt-count-items .is-counted').length") == taps, (live, nums))
    wrong_idx = (q['answerIndex'] + 1) % len(q['choices'])
    p.locator('#pg-choices [data-tt-choice="%d"]' % wrong_idx).click()
    p.wait_for_timeout(150)
    st = p.evaluate(STATE_JS)
    check('%s count 틀린 숫자 → 잠금 없음 · "다시 세어 볼까?" · 빨간 X 0' % vp,
          st['pgScreen'] == 'play' and st['fbClass'] == 'feedback show soft' and '다시' in st['fbText']
          and st['isWrongBtns'] == 0, st)
    p.locator('#pg-choices [data-tt-choice="%d"]' % q['answerIndex']).click()
    p.wait_for_timeout(150)
    st = p.evaluate(STATE_JS)
    check('%s count 알맞은 숫자 → "N개예요!" 피드백 ok · 다음 버튼' % vp,
          st['fbClass'] == 'feedback show ok' and '개예요' in st['fbText'] and st['nextVisible'], st)
    # 남은 문제 모두 정답 → 결과
    p.locator('#btn-next').click()
    p.wait_for_timeout(150)
    for _ in range(5):
        answer(p, 'count', correct=True)
        p.locator('#btn-next').click()
        p.wait_for_timeout(120)
    res = p.evaluate("""() => ({ visible: !document.getElementById('pg-result').hidden,
      title: (document.querySelector('#pg-result .result-title') || {}).textContent,
      stars: document.querySelectorAll('#pg-result .pg-star.is-on').length,
      big: (document.querySelector('#pg-result .score-big') || {}).textContent,
      total: (document.querySelector('#pg-result .score-total') || {}).textContent })""")
    check('%s count 한 판 끝 → 결과 화면(별점 · 점수 · 정직한 첫 시도 점수 %s)' % (vp, '5 / 6'),
          res['visible'] and res['stars'] == 2 and res['big'] == '5' and res['total'] == '/ 6', res)
    r.screen('개수 세기 결과')
    p.locator('#pg-res-home').click()
    p.wait_for_timeout(180)
    cont = p.evaluate("() => ({ title: document.getElementById('continue-title').textContent, sub: document.getElementById('continue-sub').textContent })")
    check('%s 결과 후 이어하기 CTA = "이어하기 · 놀이 · 1~5 개수 세기 놀이 · 쉬움 · 6문제" · 카드 "완료 1판"' % vp,
          cont['title'] == '이어하기' and '1~5 개수 세기 놀이' in cont['sub'] and '쉬움' in cont['sub']
          and '완료 1판' in p.inner_text('#play-card-count'), cont)

    # 7) same — 같은 그림 · 다른 하나
    p.locator('#play-card-same').click()
    p.wait_for_timeout(220)
    st = p.evaluate(STATE_JS)
    check('%s same 1탭 시작: easy · 6문항 · "다른 그림 하나를 찾아 톡!"' % vp,
          st['pgVisible'] and st['game'] == 'same' and st['tier'] == 'easy' and st['n'] == 6
          and '다른 그림' in st['prompt'], st)
    r.screen('같은 그림 다른 하나', shot=r.shot_name('game-same') if vw == 360 else None)
    big = p.evaluate(BIG_TARGET_JS)
    check('%s same 선택지 그림 버튼 높이 ≥64px' % vp, not big, big)
    answer(p, 'same', correct=True)
    st = p.evaluate(STATE_JS)
    check('%s same 정답 → 피드백 ok("다른 그림은 …!") · 다음 버튼' % vp,
          st['fbClass'] == 'feedback show ok' and '다른 그림' in st['fbText'] and st['nextVisible'], st)
    # hard 쌍둥이 찾기
    p.locator('#pg-play-tiers [data-pg-tier="hard"]').click()
    p.wait_for_timeout(220)
    tw = p.evaluate("""() => ({
      tier: CWQ_TEST.state().pgRound.tier, i: CWQ_TEST.state().pgRound.i, mode: CWQ_TEST.state().pgRound.qs[0].mode,
      target: !!document.getElementById('tt-same-target'),
      targetImg: document.querySelector('#tt-same-target img') ? Math.round(document.querySelector('#tt-same-target img').getBoundingClientRect().width) : 0,
      choices: document.querySelectorAll('#pg-choices .tt-same-choice').length,
      rotated: Array.from(document.querySelectorAll('#pg-choices .tt-same-img')).filter(e => (e.getAttribute('style') || '').match(/rotate|scaleX/)).length,
      prompt: document.getElementById('pg-prompt').textContent })""")
    check('%s same 어려움 칩 → 쌍둥이 찾기: 위 기준 그림 · 아래 4장 · 회전/뒤집힘 섞임 · "똑같은 그림을 찾아 톡!"'
          % vp, tw['tier'] == 'hard' and tw['i'] == 0 and tw['mode'] == 'twin' and tw['target']
          and tw['targetImg'] > 60 and tw['choices'] == 4 and tw['rotated'] >= 1
          and '똑같은 그림' in tw['prompt'], tw)
    r.screen('같은 그림 쌍둥이 찾기')
    p.locator('#pg-btn-quit').click()
    p.wait_for_timeout(180)
    cont_same = p.evaluate("() => ({ title: document.getElementById('continue-title').textContent, sub: document.getElementById('continue-sub').textContent })")
    check('%s same 어려움 그만두기 → 이어하기 CTA가 "이어하기 · 놀이 · 같은 그림 · 다른 하나 · 어려움 · 6문제"' % vp,
          cont_same['title'] == '이어하기' and '같은 그림' in cont_same['sub'] and '어려움' in cont_same['sub']
          and '6문제' in cont_same['sub'], cont_same)

    # 8) 새로고침 후에도 기록·이어하기 복원 (마지막으로 마친 판 = count easy)
    p.reload(wait_until='load')
    p.wait_for_timeout(450)
    cont2 = p.evaluate("() => ({ title: document.getElementById('continue-title').textContent, sub: document.getElementById('continue-sub').textContent })")
    hist = p.evaluate("Object.keys(localStorage).filter(k => k.indexOf('cwq_history_') === 0).length")
    check('%s 새로고침 후: 기록 %d건 유지 · 이어하기 CTA 가 마지막으로 마친 놀이(1~5 개수 세기 놀이 · 쉬움)로 복원'
          % (vp, 2), hist == 2 and cont2['title'] == '이어하기' and '1~5 개수 세기 놀이' in cont2['sub']
          and '쉬움' in cont2['sub'], (hist, cont2))

    # 9) 라이브면 서비스 워커 v9 · 캐시 확인
    if is_live:
        sw = p.evaluate("""async () => {
          try {
            const keys = (typeof caches !== 'undefined') ? await caches.keys() : [];
            let txt = '';
            try { const res = await fetch('sw.js', { cache: 'no-store' }); txt = await res.text(); } catch (e) {}
            return { keys, hasV9: txt.indexOf("mallang-word-quiz-v10") !== -1, hasToddler: txt.indexOf('toddler-play.js') !== -1 };
          } catch (e) { return { err: String(e) }; }
        }""")
        check('%s 라이브 sw.js: CACHE mallang-word-quiz-v10 · toddler-play.js 등록 · 캐시에 v9 존재'
              % vp, sw.get('hasV9') and sw.get('hasToddler') and any('mallang-word-quiz-v10' in k for k in sw.get('keys', [])), sw)

    r.finish()
    return r.shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default=_DEFAULT_HTML)
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default='/workspace/downloads/age4-shots')
    ap.add_argument('--no-shots', action='store_true')
    args = ap.parse_args()
    shots_dir = None if args.no_shots else args.shots_dir
    is_live = args.url.startswith('http')
    all_shots = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=EXE, headless=True,
                                     args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        for vw, vh in VIEWPORTS:
            all_shots += run_vp(browser, vw, vh, args.url, shots_dir, is_live)
        browser.close()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if args.json:
        json.dump({'passed': len(PASS), 'failed': len(FAIL), 'fail': FAIL, 'shots': all_shots,
                   'url': args.url},
                  open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SHOTS %d: %s' % (len(all_shots), ', '.join(sorted(set(os.path.basename(x) for x in all_shots)))))
    if FAIL:
        print('FAILURES:')
        for n, d in FAIL:
            print('  -', n, str(d)[:400])
        sys.exit(1)
    print('ALL AGE4 PLAYWRIGHT CHECKS PASSED')


if __name__ == '__main__':
    main()
