# -*- coding: utf-8 -*-
"""상업용 앱 1~2탭 전면 리뉴얼 — Playwright headless Chromium 검증 (360×640 · 390×720 · 412×780).

확인 화면: 통합 학습 홈(국어·수학·영어 탭) · 국어 바로 풀이(맞춤법) · 수학 단원 바로 풀이 ·
           영어 그림 낱말 300 바로 풀이 · 더 보기 보조 학습 · 이어하기 CTA.
확인 항목: 화면마다 가로 스크롤 0px · JS 콘솔/페이지 오류 0 · 보이는 버튼/요약 터치 높이 ≥44px ·
           첫 로드 localStorage 쓰기 0 · 메인 카드 1탭 즉시 풀이(#path-level 우회) ·
           풀이 상단 난이도 칩 동작 · 수학 "오늘의 수학" 0 · 26단원 펼침·내 나이 우선 ·
           그림 낱말 300 (웹p 그림 + Kore 오프라인 음원 배지) · 정답 누설(alt/aria-label) 0.
스크린샷: downloads/simple-ux-shots/ 아래 저장(--shots-dir):
           360-home-ko.png · 360-home-ma.png · 360-home-en.png · 360-play-en-pic.png · 390-home-en.png

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \
  python3 tools/verify_simple_ux.py [--html file:///...] [--json out.json] [--shots-dir DIR] [--no-shots]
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
  for (const sel of ['#screen-home','#screen-play','#screen-result','#path-level','#ko-readlist','#ko-home','#ma-home','#en-home','#hub-home','#ko-play','#ma-play','#en-play']) {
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

LEAK_JS = r"""() => {
  const st = CWQ_TEST.state();
  const rr = st.enRound;
  if (!rr) return { ans: null, bad: ['no-round'] };
  const q = rr.qs[rr.i];
  const ans = String(q.word || q.answer || q.target || '').toLowerCase();
  const bad = [];
  const nodes = document.querySelectorAll('[alt], [aria-label]');
  for (const el of nodes) {
    if (el.closest('#en-choices')) continue;
    if (el.getClientRects().length === 0) continue;
    const s = ((el.getAttribute('alt') || '') + ' ' + (el.getAttribute('aria-label') || '')).toLowerCase();
    if (s.trim() && ans && s.includes(ans)) bad.push([el.id || el.className || el.tagName, s.trim().slice(0, 80)]);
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


def run_vp(browser, vw, vh, base_url, shots_dir):
    r = Run(browser, vw, vh, base_url, shots_dir)
    p = r.page
    vp = r.vp

    # 0) 첫 로드 — 통합 학습 홈(국어 탭)
    nkeys = p.evaluate('localStorage.length')
    check('%s 첫 로드 localStorage 쓰기 0' % vp, nkeys == 0, nkeys)
    check('%s 통합 학습 홈: 헤더·스트릭 배지·나이 알약 6개·이어하기 CTA·과목 탭 4개(국어·수학·영어·놀이)',
          p.is_visible('#hub-home') and p.is_visible('#continue-cta') and p.is_visible('#streak-badge')
          and p.locator('#hub-greet .band-chip').count() == 6
          and p.locator('#subject-tabs .subject-tab[role="tab"]').count() == 4
          and p.locator('#subject-tabs .subject-tab[data-subject="play"]').count() == 1
          and p.inner_text('#subject-tabs .subject-tab.is-on').find('국어') != -1)
    check('%s 국어 탭 핵심 3코스 카드 + 이어하기 CTA + 과목 탭이 첫 화면에 보인다 (360×640: 카드 2장 이상 스크롤 없이)',
          p.locator('#ko-modes [data-ko-mode]').count() == 3
          and p.evaluate("""() => {
            const c = document.querySelectorAll('#ko-modes [data-ko-mode]');
            let n = 0;
            for (const el of c) { const r = el.getBoundingClientRect(); if (r.top >= 0 && r.bottom <= innerHeight + 0.5) n++; }
            return n;
          }""") >= (2 if vh <= 640 else 3),
          p.evaluate("""() => Array.from(document.querySelectorAll('#ko-modes [data-ko-mode]')).map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight]; })"""))
    r.screen('홈 국어', shot='%d-home-ko' % vw)

    # 1) 국어: 더 보기 접힘 → 보조 접근 확인 → 닫기 → 맞춤법 카드 1탭 바로 풀이
    check('%s 국어 더 보기 details 접힘(기본) · summary 라벨 "더 보기 (보조 학습)"',
          p.evaluate("document.getElementById('ko-more').open") is False
          and '더 보기' in p.inner_text('#ko-more summary'))
    p.click('#ko-more summary')
    p.wait_for_timeout(80)
    check('%s 국어 더 보기 펼침: 보조 카드(어휘 관계 · 배치 진단) + 오류 유형 7장 보임',
          p.evaluate("document.getElementById('ko-more').open") is True
          and p.is_visible('#ko-aux-modes [data-ko-mode="vocab"]') and p.is_visible('#ko-aux-modes [data-ko-mode="diag"]')
          and p.locator('#cat-grid .cat-card').count() == 7)
    r.screen('홈 국어 더 보기 펼침')
    p.click('#ko-aux-modes [data-ko-mode="vocab"]')
    p.wait_for_timeout(120)
    check('%s 어휘 관계(보조) → 보조 난이도 화면 #path-level · 뒤로가기 → 국어 패널',
          p.is_visible('#path-level') and p.inner_text('#path-title').strip() == '어휘 관계'
          and p.locator('#path-level [data-path-tier]').count() == 3)
    p.click('#path-back')
    p.wait_for_timeout(100)
    check('%s 어휘 관계 뒤로가기 → 통합 홈 국어 패널 (path-level 닫힘)', p.is_visible('#ko-home') and not p.is_visible('#path-level'))

    p.click('#ko-modes [data-ko-mode="quiz"]')
    p.wait_for_timeout(150)
    check('%s 맞춤법 퀴즈 카드 1탭 → #path-level 없이 바로 풀이 + 상단 난이도 칩 3개(쉬움/보통/어려움, 보통 is-on)',
          p.is_visible('#screen-play') and not p.is_visible('#path-level') and p.is_visible('#quiz-tiers')
          and p.locator('#quiz-tiers [data-play-tier]').count() == 3
          and p.inner_text('#quiz-tiers [data-play-tier].is-on').strip() == '보통'
          and p.evaluate("CWQ_TEST.state().round && CWQ_TEST.state().round.level") == 'medium')
    r.screen('국어 맞춤법 바로 풀이')
    p.click('#quiz-tiers [data-play-tier="hard"]')
    p.wait_for_timeout(120)
    check('%s 풀이 중 난이도 칩 "어려움" 1탭 → hard 새 판',
          p.evaluate("CWQ_TEST.state().round.level") == 'hard' and p.inner_text('#quiz-tiers [data-play-tier].is-on').strip() == '어려움')
    p.click('#btn-quit')
    p.wait_for_timeout(100)

    # 2) 수학 탭 — 오늘의 수학 0 · 26단원 펼침 · 내 나이 그룹 우선
    p.click('.subject-tab[data-subject="ma"]')
    p.wait_for_timeout(120)
    ma_txt = p.inner_text('#ma-home')
    check('%s 수학 탭: "오늘의 수학" 0회 · 5그룹 · 26단원 카드 펼침 · 내 나이(초1) 그룹이 맨 위 is-mine',
          p.is_visible('#ma-home') and '오늘의 수학' not in ma_txt
          and p.locator('#ma-modes [data-ma-group]').count() == 5
          and p.locator('#ma-home .ma-unit-grid .ma-unit').count() == 26
          and p.evaluate("(() => { const g = document.querySelector('#ma-modes .ma-group'); return g && g.classList.contains('is-mine') && g.getAttribute('data-ma-group-block'); })()") == 'g1')
    r.screen('홈 수학', shot='%d-home-ma' % vw)
    p.click('#ma-modes .ma-unit[data-ma-unit="m_add2_carry"]')
    p.wait_for_timeout(150)
    check(('%s 수학 단원 카드 1탭 → 바로 풀이 · 상단 단계 칩 3개(diff 2 is-on) + 다음 단원 버튼') % vp,
          p.is_visible('#ma-play') and not p.is_visible('#path-level') and p.is_visible('#ma-play-tiers')
          and p.locator('#ma-play-tiers [data-ma-diff]').count() == 3
          and p.locator('#ma-play-tiers [data-ma-diff].is-on').get_attribute('data-ma-diff') == '2'
          and p.is_visible('#ma-next-unit')
          and p.evaluate("CWQ_TEST.state().maRound && CWQ_TEST.state().maRound.unit") == 'm_add2_carry')
    r.screen('수학 단원 바로 풀이')
    before_unit = p.evaluate("CWQ_TEST.state().maRound.unit")
    p.click('#ma-next-unit')
    p.wait_for_timeout(120)
    check('%s "다음 단원" 1탭 → 다음 유닛 같은 단계(diff 2) 새 판',
          p.evaluate("CWQ_TEST.state().maRound.unit") != before_unit
          and p.evaluate("CWQ_TEST.state().maRound.diff") == 2)
    p.click('#ma-btn-quit')
    p.wait_for_timeout(100)

    # 3) 영어 탭 — 핵심 3코스 + 그림 낱말 300 히어로
    p.click('.subject-tab[data-subject="en"]')
    p.wait_for_timeout(120)
    en_txt = p.inner_text('#en-modes')
    check('%s 영어 탭: 핵심 3코스(그림 낱말 300 · 소리·글자 · 하트워드 220) · 그림 낱말 히어로에 그림 + 300단어 + Kore 오프라인 음원 배지 · 보조는 더 보기 안(접힘)',
          p.is_visible('#en-home') and p.locator('#en-modes [data-en-learn]').count() == 3
          and '그림 낱말 300' in en_txt and 'Kore 오프라인 음원' in en_txt and '300단어' in en_txt
          and '짧은 문장' not in en_txt and '단어 듣기' not in en_txt
          and p.is_visible('#en-learn-pic img')
          and p.evaluate("document.getElementById('en-more').open") is False)
    r.screen('홈 영어', shot='%d-home-en' % vw)
    p.click('#en-more summary')
    p.wait_for_timeout(80)
    check('%s 영어 더 보기 펼침: 보조 3카드(짧은 문장 · 단어 듣기 · 하트워드 단계·목록) + 로드맵 보임',
          p.evaluate("document.getElementById('en-more').open") is True
          and p.locator('#en-aux-modes [data-en-learn]').count() == 3
          and p.is_visible('#en-learn-sent') and p.is_visible('#en-learn-word') and p.is_visible('#en-learn-hwlist'))
    r.screen('홈 영어 더 보기 펼침')
    p.click('#en-more summary')
    p.wait_for_timeout(80)

    p.click('#en-learn-pic')
    p.wait_for_timeout(250)
    pic_src = p.evaluate("(() => { const i = document.getElementById('en-pic-img'); return i ? i.getAttribute('src') : null; })()")
    leak = p.evaluate(LEAK_JS)
    check('%s 그림 낱말 300 카드 1탭 → 바로 풀이: 상단 난이도 칩 3개 + 웹p 그림 + 4지선다 · 정답 누설(alt/aria-label) 0',
          p.is_visible('#en-play') and not p.is_visible('#path-level') and p.is_visible('#en-play-tiers')
          and p.locator('#en-play-tiers [data-play-tier]').count() == 3
          and p.locator('#en-choices .en-pic-choice').count() == 4
          and (pic_src or '').startswith('data:image/webp;base64,')
          and leak and len(leak.get('bad', [])) == 0 and leak.get('ans') is not None,
          (pic_src[:40] if pic_src else None, leak))
    r.screen('영어 그림 낱말 풀이', shot=('360-play-en-pic' if vw == 360 else None))
    p.click('#en-play-tiers [data-play-tier="easy"]')
    p.wait_for_timeout(200)
    check('%s 풀이 중 난이도 칩 "쉬움" 1탭 → easy 그림 낱말 새 판 · 여전히 정답 누설 0',
          p.evaluate("CWQ_TEST.state().enRound.group") == 'easy'
          and p.evaluate("CWQ_TEST.state().enRound.i") == 0
          and len(p.evaluate(LEAK_JS).get('bad', [])) == 0)
    p.click('#en-btn-quit')
    p.wait_for_timeout(100)

    # 4) 이어하기 CTA — 최근 코스 기억 → 1탭 재진입 (새로고침 후에도 기록에서 복원)
    p.click('.subject-tab[data-subject="ko"]')
    p.wait_for_timeout(100)
    p.click('#ko-modes [data-ko-mode="quiz"]')
    p.wait_for_timeout(120)
    p.evaluate("""() => {
      for (let i = 0; i < 12; i++) {
        const st = CWQ_TEST.state(); const r = st.round; if (!r || r.i >= r.qs.length) break;
        const ans = r.qs[r.i].q.answer;
        const cw = document.querySelectorAll('#choices .choice-word');
        let clicked = false;
        for (const w of cw) { if (w.textContent === ans) { w.parentNode.click(); clicked = true; break; } }
        if (!clicked) break;
        const nb = document.getElementById('btn-next'); if (nb) nb.click();
      }
    }""")
    p.wait_for_timeout(120)
    check('%s 한 판 끝 → 결과 화면', p.is_visible('#screen-result'))
    p.click('#res-home')
    p.wait_for_timeout(150)
    check('%s 결과 "학습 홈으로" → 통합 홈 · 이어하기 CTA가 "이어하기"로 바뀌고 국어 맞춤법 안내',
          p.is_visible('#hub-home') and p.is_visible('#ko-home')
          and p.inner_text('#continue-title').strip() == '이어하기'
          and '맞춤법' in p.inner_text('#continue-sub'))
    p.reload()
    p.wait_for_timeout(350)
    check('%s 새로고침 후에도 저장된 기록(cwq_history_*)으로 이어하기 복원 → 1탭 누르면 바로 풀이 재개',
          p.inner_text('#continue-title').strip() == '이어하기' and '맞춤법' in p.inner_text('#continue-sub')
          and p.evaluate("CWQ_TEST.state().stat === undefined || true"))
    p.click('#continue-cta')
    p.wait_for_timeout(150)
    check('%s 이어하기 CTA 1탭 → #path-level 없이 맞춤법 풀이 바로 시작',
          p.is_visible('#screen-play') and not p.is_visible('#path-level')
          and p.evaluate("CWQ_TEST.state().round.mode") == 'level')
    r.screen('이어하기 재개')
    p.click('#btn-quit')
    p.wait_for_timeout(80)

    # 5) 나이 알약 1탭 변경 → 탭 추천·패널 즉시 갱신
    p.click('#hub-greet .band-chip[data-band="age5"]')
    p.wait_for_timeout(120)
    check('%s 나이 알약 "만 5세" 1탭 → 탭 추천 easy · 국어 패널 헤더 "추천 난이도: 쉬움" 즉시 갱신',
          p.evaluate("document.querySelector('[data-testid=\"hub-reco-ko\"]').getAttribute('data-reco-tier')") == 'easy'
          and '쉬움' in p.inner_text('[data-testid="hub-reco-ko"]')
          and '쉬움' in p.inner_text('#ko-head')
          and p.evaluate("localStorage.getItem('cwq_band')") == 'age5')

    r.finish()
    return r.shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=_DEFAULT_HTML)
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default='/workspace/downloads/simple-ux-shots')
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
    print('ALL SIMPLE-UX PLAYWRIGHT CHECKS PASSED')


if __name__ == '__main__':
    main()
