# -*- coding: utf-8 -*-
"""놀이 학습 5종 — Playwright headless Chromium 검증 (360×640 · 390×720 · 412×780).

확인 항목
  - 통합 홈 과목 탭 4개(국어·수학·영어·놀이) 한 줄 정렬 · 가로 스크롤 0px
  - 놀이 탭 5카드(그림자·도형·패턴·3컷·안전) · 각 카드 1탭 → 중간 화면 없이 #pg-play 진입
  - 5종 각각 문제 화면 → 실제 응답 → 피드백 노출 · 다음 버튼 · 정답 누설(alt/aria-label/title/class) 0
  - 상단 난이도 칩 3개(1탭 새 판) · 3컷 번호 배정/해제 + 정답 순서 하이라이트 · 안전 O/X 버튼 높이 ≥64px
  - 한 판 끝 → 결과 화면(별점·맞힌 수·다시 하기·놀이 탭으로) · 이어하기 CTA 놀이 복원
  - 화면마다 가로 스크롤 0px · JS 콘솔/페이지 오류 0 · 보이는 버튼 터치 높이 ≥44px

스크린샷: /workspace/downloads/play-games-shots/
  360-home-play.png · 360-game-shadow.png · 360-game-shape.png · 360-game-pattern.png · 360-game-story.png · 360-game-safety.png (+ 390/412)

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \\
  python3 tools/verify_play_games.py [--html file:///...] [--json out.json] [--shots-dir DIR] [--no-shots]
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
GAME_IDS = ['shadow', 'shape', 'pattern', 'story', 'safety']
GAME_NAMES = {'shadow': '그림자 맞추기', 'shape': '도형 퍼즐', 'pattern': '패턴 이어 붙이기',
              'story': '3컷 순서 배열', 'safety': '생활 안전 O/X'}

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
  for (const sel of ['#screen-home','#screen-play','#screen-result','#path-level','#ko-readlist','#ko-home','#ma-home','#en-home','#play-home','#hub-home','#pg-play','#pg-result','#ko-play','#ma-play','#en-play']) {
    const el = document.querySelector(sel);
    if (!el || el.hidden) continue;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > innerWidth + 0.5) bad.push([sel, Math.round(r.right)]);
  }
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0, bad };
}"""

TABS_JS = r"""() => {
  const els = Array.from(document.querySelectorAll('#subject-tabs .subject-tab'));
  const box = document.getElementById('subject-tabs');
  const br = box.getBoundingClientRect();
  const rects = els.map(e => { const r = e.getBoundingClientRect(); return { sub: e.getAttribute('data-subject'), top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), w: Math.round(r.width) }; });
  const tops = rects.map(r => r.top);
  const sameRow = rects.length > 0 && Math.max(...tops) - Math.min(...tops) <= 1;
  const oneLine = rects.every(r => r.bottom <= br.bottom + 1 && r.right <= innerWidth + 0.5 && r.left >= -0.5);
  const overflowTabs = box.scrollWidth - box.clientWidth;
  return { n: els.length, subs: rects.map(r => r.sub), sameRow, oneLine, overflowTabs, rects, boxH: Math.round(br.height),
           maxScroll: document.documentElement.scrollWidth - innerWidth };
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

LEAK_JS = r"""() => {
  const st = CWQ_TEST.state();
  const rr = st.pgRound;
  if (!rr) return { ans: null, bad: ['no-round'] };
  const q = rr.qs[rr.i];
  const SHAPE_KO = { circle: '원', triangle: '세모', square: '네모', rectangle: '직사각형', diamond: '마름모', pentagon: '오각형', hexagon: '육각형', star: '별', heart: '하트', semicircle: '반원' };
  let ans = '';
  if (rr.game === 'shadow') ans = q.target.ko;
  else if (rr.game === 'shape') ans = SHAPE_KO[q.answer] || '';
  else if (rr.game === 'pattern') ans = q.answerLabel || '';
  const bad = [];
  if (rr.game === 'story') {
    if (document.querySelectorAll('#pg-stage .is-right-order, #pg-stage .is-wrong').length) bad.push('story-marks');
    for (const el of document.querySelectorAll('#pg-stage .pg-story-ans')) if (!el.hidden) bad.push('story-ans-visible');
  }
  if (rr.game === 'safety' && document.querySelectorAll('#pg-choices .is-correct, #pg-choices .is-wrong').length) bad.push('ox-marks');
  if (document.querySelector('#pg-feedback.show')) bad.push('feedback-visible');
  if (ans) {
    const a = ans.toLowerCase();
    for (const el of document.querySelectorAll('[alt],[aria-label],[title]')) {
      const r = el.getBoundingClientRect(); if (!r.width && !r.height) continue;
      const t = ((el.getAttribute('alt') || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '')).toLowerCase();
      const cl = String(el.className || '').toLowerCase();
      if (t.includes(a) || cl.includes(a)) bad.push([el.id || el.tagName, t.trim().slice(0, 60), cl.slice(0, 60)]);
    }
  }
  return { ans, bad: bad.slice(0, 10) };
}"""


class Run:
    def __init__(self, browser, vw, vh, base_url, shots_dir):
        self.vw = vw
        self.vh = vh
        self.vp = '%dx%d' % (vw, vh)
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
        self.page.wait_for_timeout(350)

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

    def finish(self):
        check('%s JS 콘솔/페이지 오류 0건' % self.vp, not self.errs, self.errs[:6])
        self.ctx.close()


def answer_question(p, game, wrong=False):
    """현재 문항을 실제로 클릭해서 답한다 (Playwright 실제 클릭)."""
    info = p.evaluate("""() => {
      const r = CWQ_TEST.state().pgRound; const q = r.qs[r.i];
      return { game: r.game, i: r.i, n: r.qs.length,
               answerIndex: q.answerIndex !== undefined ? q.answerIndex : null,
               answer: q.answer || null,
               choices: q.choices ? q.choices.length : null,
               cuts: q.cuts ? q.cuts.map(c => c.trueOrder) : null };
    }""")
    if game in ('shadow', 'shape', 'pattern'):
        idx = info['answerIndex']
        if wrong:
            idx = (idx + 1) % info['choices']
        p.locator('#pg-choices [data-pg-choice="%d"]' % idx).click()
    elif game == 'safety':
        pick = info['answer']
        if wrong:
            pick = 'X' if pick == 'O' else 'O'
        p.locator('#pg-choices [data-pg-ox="%s"]' % pick).click()
    elif game == 'story':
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
    p.wait_for_timeout(120)
    return info


def run_vp(browser, vw, vh, base_url, shots_dir):
    r = Run(browser, vw, vh, base_url, shots_dir)
    p = r.page
    vp = r.vp

    # 0) 첫 로드 — 통합 학습 홈
    nkeys = p.evaluate('localStorage.length')
    check('%s 첫 로드 localStorage 쓰기 0' % vp, nkeys == 0, nkeys)
    tabs = p.evaluate(TABS_JS)
    check('%s 통합 홈 과목 탭 4개 국어·수학·영어·놀이 · 한 줄 정렬 · 탭 내부 가로 스크롤 0px · 탭 높이 64px 내외' % vp,
          tabs['n'] == 4 and tabs['subs'] == ['ko', 'ma', 'en', 'play']
          and tabs['sameRow'] and tabs['oneLine'] and tabs['overflowTabs'] <= 0 and tabs['maxScroll'] <= 0
          and 56 <= tabs['boxH'] <= 76,
          tabs)
    r.screen('홈 국어')

    # 1) 놀이 탭 1탭 → 5카드
    p.click('.subject-tab[data-subject="play"]')
    p.wait_for_timeout(150)
    cards = p.locator('#play-modes .pg-card[data-play-game]')
    card_subs = [cards.nth(i).get_attribute('data-play-game') for i in range(cards.count())]
    check('%s 놀이 탭 1탭 → #play-home · 코스 카드 5장(그림자·도형·패턴·3컷·안전) · 각 카드 이름 표시' % vp,
          p.is_visible('#play-home') and not p.is_visible('#ko-home') and cards.count() == 5
          and card_subs == GAME_IDS
          and all(GAME_NAMES[g] in p.inner_text('#play-card-' + g) for g in GAME_IDS))
    r.screen('놀이 홈', shot='%d-home-play' % vw)

    # 2) 5종 게임 각각 — 1탭 진입 → 실제 응답 → 피드백
    for gid in GAME_IDS:
        p.click('#play-card-' + gid)
        p.wait_for_timeout(180)
        st = p.evaluate("""() => ({ pgVisible: !document.getElementById('pg-play').hidden,
          pathHidden: document.getElementById('path-level').hidden,
          game: CWQ_TEST.state().pgRound && CWQ_TEST.state().pgRound.game,
          tier: CWQ_TEST.state().pgRound && CWQ_TEST.state().pgRound.tier,
          n: CWQ_TEST.state().pgRound && CWQ_TEST.state().pgRound.qs.length,
          tiers: document.querySelectorAll('#pg-play-tiers [data-pg-tier]').length,
          onTier: document.querySelector('#pg-play-tiers .is-on') && document.querySelector('#pg-play-tiers .is-on').getAttribute('data-pg-tier'),
          recoTier: document.querySelector('#pg-play-tiers .is-reco') && document.querySelector('#pg-play-tiers .is-reco').getAttribute('data-pg-tier'),
          playing: document.body.classList.contains('is-playing') })""")
        check('%s %s: 카드 1탭 → #pg-play 즉시 진입(#path-level 없음) · 게임=%s · 추천 보통 · 상단 난이도 칩 3개'
              % (vp, GAME_NAMES[gid], gid),
              st['pgVisible'] and st['pathHidden'] and st['game'] == gid and st['tier'] == 'mid'
              and st['tiers'] == 3 and st['onTier'] == 'mid' and st['recoTier'] == 'mid' and st['playing'],
              st)
        r.screen('%s 시작 화면' % GAME_NAMES[gid], shot='%d-game-%s' % (vw, gid) if gid != 'story' else '%d-game-%s' % (vw, gid))

        leak = p.evaluate(LEAK_JS)
        check('%s %s: 답하기 전 정답 누설(alt/aria-label/title/class) 0 · 피드백 숨김'
              % (vp, GAME_NAMES[gid]), not leak['bad'], leak)

        if gid == 'story':
            # 탭 번호 배정 → 다시 탭 해제 → 세 장 채워 확인
            checkbtn0 = p.locator('#pg-story-check').is_disabled()
            p.locator('#pg-story-cards [data-pg-cut="0"]').click()
            n1 = p.locator('#pg-story-cards [data-pg-cut="0"] .pg-story-no').inner_text()
            p.locator('#pg-story-cards [data-pg-cut="0"]').click()
            n0 = p.locator('#pg-story-cards [data-pg-cut="0"] .pg-story-no').inner_text()
            check('%s 3컷 순서 배열: 카드 탭 → 번호 1 · 다시 탭 → 해제(·) · 확인 버튼 처음엔 비활성'
                  % vp, checkbtn0 and n1 == '1' and n0 == '·', (checkbtn0, n1, n0))
        if gid == 'safety':
            hs = p.evaluate("() => Array.from(document.querySelectorAll('#pg-choices .pg-ox-btn')).map(e => Math.round(e.getBoundingClientRect().height))")
            check('%s 생활 안전 O/X: O(안전해요)·X(위험해요) 버튼 2개 · 높이 ≥64px'
                  % vp, len(hs) == 2 and all(h >= 64 for h in hs), hs)

        wrong_first = (gid == 'shadow')
        answer_question(p, gid, wrong=wrong_first)
        fb = p.evaluate("""() => {
          const el = document.getElementById('pg-feedback');
          const r = el.getBoundingClientRect();
          const nb = document.getElementById('btn-next');
          const st = CWQ_TEST.state(); const q = st.pgRound.qs[st.pgRound.i];
          const extra = {
            revealed: !!document.querySelector('.pg-shadow-wrap.is-revealed'),
            correctBtn: document.querySelectorAll('#pg-choices .pg-choice.is-correct, #pg-choices .pg-ox-btn.is-correct').length,
            wrongBtn: document.querySelectorAll('#pg-choices .pg-choice.is-wrong, #pg-choices .pg-ox-btn.is-wrong').length,
            storyRight: document.querySelectorAll('#pg-story-cards .pg-story-card.is-right-order').length,
            storyWrong: document.querySelectorAll('#pg-story-cards .pg-story-card.is-wrong').length,
            storyAns: Array.from(document.querySelectorAll('#pg-story-cards .pg-story-ans')).filter(e => !e.hidden).map(e => e.textContent)
          };
          return { className: el.className, visible: r.height > 0 && getComputedStyle(el).display !== 'none',
                   text: el.textContent.slice(0, 160), next: !!nb && nb.getBoundingClientRect().height > 0,
                   extra };
        }""")
        ok_fb = ('feedback show' in fb['className']) and fb['visible'] and bool(fb['text'].strip()) and fb['next']
        if gid == 'story':
            ok_extra = fb['extra']['storyRight'] == 3 and fb['extra']['storyWrong'] == 0 and len(fb['extra']['storyAns']) == 3
        else:
            ok_extra = fb['extra']['correctBtn'] == 1
            if gid == 'shadow':
                ok_extra = ok_extra and fb['extra']['revealed'] and fb['extra']['wrongBtn'] == 1
        check('%s %s: 실제 응답 → 따뜻한 피드백 표시(show) · 다음 버튼 고정 노출 · 정답/오답 표시'
              % (vp, GAME_NAMES[gid]), ok_fb and ok_extra, fb)

        # 난이도 칩 1탭 새 판 (그림자에서만 확인)
        if gid == 'shadow':
            p.locator('#pg-play-tiers [data-pg-tier="hard"]').click()
            p.wait_for_timeout(120)
            st2 = p.evaluate("() => ({ tier: CWQ_TEST.state().pgRound.tier, i: CWQ_TEST.state().pgRound.i, on: document.querySelector('#pg-play-tiers .is-on').getAttribute('data-pg-tier') })")
            check('%s 그림자 맞추기: 상단 난이도 칩 어려움 1탭 → 같은 게임 새 판(hard·첫 문제) · 칩 is-on 이동'
                  % vp, st2['tier'] == 'hard' and st2['i'] == 0 and st2['on'] == 'hard', st2)

        p.click('#pg-btn-quit')
        p.wait_for_timeout(120)
        check('%s %s: 그만두기 → 놀이 탭 복귀(#play-home 보임 · #pg-play 숨김)'
              % (vp, GAME_NAMES[gid]), p.is_visible('#play-home') and not p.is_visible('#pg-play'))

    # 3) 한 판 끝 → 결과 화면(별점·맞힌 수·다시 하기·놀이 탭으로) → 이어하기 CTA
    p.click('#play-card-shape')
    p.wait_for_timeout(150)
    for _ in range(8):
        answer_question(p, 'shape', wrong=False)
        p.locator('#btn-next').click()
        p.wait_for_timeout(60)
    res = p.evaluate("""() => ({
      visible: !document.getElementById('pg-result').hidden,
      stars: document.querySelectorAll('#pg-result .pg-star.is-on').length,
      starAria: document.querySelector('#pg-result .pg-stars') && document.querySelector('#pg-result .pg-stars').getAttribute('aria-label'),
      big: document.querySelector('#pg-result .score-big') && document.querySelector('#pg-result .score-big').textContent,
      total: document.querySelector('#pg-result .score-total') && document.querySelector('#pg-result .score-total').textContent,
      retry: !!document.getElementById('pg-res-retry'),
      home: !!document.getElementById('pg-res-home'),
      sub: document.getElementById('pg-result').textContent.slice(0, 120)
    })""")
    check('%s 한 판 끝 → 결과 화면: 별 3개 · 8 / 8 · 다시 하기 · 놀이 탭으로'
          % vp, res['visible'] and res['stars'] == 3 and res['starAria'] == '별 3개'
          and res['big'] == '8' and res['total'] == '/ 8' and res['retry'] and res['home'], res)
    r.screen('놀이 결과', shot='%d-result-shape' % vw)

    p.click('#pg-res-retry')
    p.wait_for_timeout(150)
    check('%s 결과 "다시 하기" 1탭 → 같은 게임·같은 난이도 새 판'
          % vp, p.is_visible('#pg-play') and not p.is_visible('#pg-result')
          and p.evaluate("CWQ_TEST.state().pgRound.game === 'shape' && CWQ_TEST.state().pgRound.tier === 'mid' && CWQ_TEST.state().pgRound.i === 0"))
    p.click('#pg-btn-quit')
    p.wait_for_timeout(120)
    cont = p.evaluate("() => ({ title: document.getElementById('continue-title').textContent, sub: document.getElementById('continue-sub').textContent })")
    check('%s 놀이 결과 후 통합 홈 이어하기 CTA: "이어하기 · 놀이 · 도형 퍼즐 · 보통 · 8문제"'
          % vp, cont['title'] == '이어하기' and '놀이' in cont['sub'] and '도형 퍼즐' in cont['sub'] and '보통' in cont['sub'], cont)
    p.click('#continue-cta')
    p.wait_for_timeout(150)
    check('%s 이어하기 CTA 1탭 → #path-level 없이 도형 퍼즐(보통) 바로 재개'
          % vp, p.is_visible('#pg-play') and not p.is_visible('#path-level')
          and p.evaluate("CWQ_TEST.state().pgRound && CWQ_TEST.state().pgRound.game === 'shape' && CWQ_TEST.state().pgRound.tier === 'mid'"))
    p.click('#pg-btn-quit')
    p.wait_for_timeout(100)

    # 4) 새로고침 후에도 이어하기가 놀이로 복원(저장된 cwq_history_*)
    p.reload()
    p.wait_for_timeout(350)
    cont2 = p.evaluate("() => ({ title: document.getElementById('continue-title').textContent, sub: document.getElementById('continue-sub').textContent })")
    check('%s 새로고침 후에도 cwq_history_* 로 이어하기 놀이 복원'
          % vp, cont2['title'] == '이어하기' and '놀이' in cont2['sub'] and '도형 퍼즐' in cont2['sub'], cont2)

    r.finish()
    return r.shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=_DEFAULT_HTML)
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default='/workspace/downloads/play-games-shots')
    ap.add_argument('--no-shots', action='store_true')
    args = ap.parse_args()
    shots_dir = None if args.no_shots else args.shots_dir
    all_shots = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=EXE, headless=True,
                                     args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        for vw, vh in VIEWPORTS:
            all_shots += run_vp(browser, vw, vh, args.html, shots_dir)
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
    print('ALL PLAY-GAMES PLAYWRIGHT CHECKS PASSED')


if __name__ == '__main__':
    main()
