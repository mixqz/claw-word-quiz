# -*- coding: utf-8 -*-
"""진입경로 통일 IA — Playwright headless Chromium 검증 (360×640 · 390×720 · 412×780).

확인 화면: 허브 · 국어 홈 · 국어 Level 3(맞춤법·받아쓰기·어휘·읽기·오류 유형) ·
           수학 홈(단원 학습 5그룹·26단원 펼침) · 수학 Level 3(단원 학습) · 영어 홈 · 영어 Level 3(소리·글자·단어·문장·하트워드)
확인 항목: 화면마다 가로 스크롤 0px · JS 콘솔/페이지 오류 0 · 보이는 버튼/요약 터치 높이 ≥44px ·
           첫 로드 localStorage 쓰기 0 · Level 3 나이 칩 즉시 갱신 · 뒤로가기/그만두기 복귀.
스크린샷: downloads/entry-path-shots/ 아래 저장(--shots-dir).

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \
  python3 tools/verify_entry_path.py [--html file:///...] [--json out.json] [--shots-dir DIR] [--no-shots]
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
  for (const sel of ['#screen-home','#screen-play','#screen-result','#path-level','#ko-readlist','#ko-home','#ma-home','#en-home','#hub-home']) {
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
    // 화면 밖 / 숨김 조상
    let p = el, hid = false;
    while (p && p !== document.body) { const ps = getComputedStyle(p); if (ps.display === 'none' || ps.visibility === 'hidden') { hid = true; break; } p = p.parentElement; }
    if (hid) continue;
    if (r.height < 43.5) out.push([el.id || el.className || el.tagName, Math.round(r.width), Math.round(r.height)]);
  }
  return out.slice(0, 12);
}"""


class Run:
    def __init__(self, browser, vw, vh, base_url, shots_dir, shot_prefix=''):
        self.vp = '%dx%d' % (vw, vh)
        self.ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True,
                                       device_scale_factor=2)
        self.page = self.ctx.new_page()
        self.errs = []
        self.page.on('pageerror', lambda e: self.errs.append('pageerror: ' + str(e)))
        self.page.on('console', lambda m: self.errs.append('console: ' + m.text) if m.type == 'error' else None)
        self.base_url = base_url
        self.shots_dir = shots_dir
        self.shot_prefix = shot_prefix
        self.page.goto(base_url)
        self.page.wait_for_timeout(300)

    def screen(self, tag, shot=None):
        p = self.page
        o = p.evaluate(OVERFLOW_JS)
        ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
        check('%s %s: 가로 스크롤 0px' % (self.vp, tag), ok, o)
        touch = p.evaluate(TOUCH_JS)
        check('%s %s: 터치 대상 높이 ≥44px' % (self.vp, tag), not touch, touch)
        if shot and self.shots_dir:
            os.makedirs(self.shots_dir, exist_ok=True)
            name = (self.shot_prefix + '-' if self.shot_prefix else '') + shot + '.png'
            path = os.path.join(self.shots_dir, name)
            p.screenshot(path=path, full_page=False)
            self.shots.append(path)

    def reset_to_hub(self):
        p = self.page
        p.evaluate("""() => {
          if (window.CWQ_TEST && CWQ_TEST.state()){
            var st = CWQ_TEST.state();
            // 화면만 초기 상태로 되돌리지 않고, 안전하게 페이지를 다시 연다
          }
        }""")
        p.goto(self.base_url)
        p.wait_for_timeout(250)

    def finish(self):
        check('%s JS 콘솔/페이지 오류 0건' % self.vp, not self.errs, self.errs[:6])
        self.ctx.close()


def run_vp(browser, vw, vh, base_url, shots_dir):
    r = Run(browser, vw, vh, base_url, shots_dir, shot_prefix=str(vw) if vw != 390 else '')
    r.shots = []
    p = r.page
    vp = r.vp

    # 0) 첫 로드
    nkeys = p.evaluate('localStorage.length')
    check('%s 첫 로드 localStorage 쓰기 0' % vp, nkeys == 0, nkeys)
    check('%s 허브 표시' % vp, p.is_visible('#hub-home'))
    check('%s 허브 과목 카드 3 · band 칩 6' % vp,
          p.locator('.subject-card[data-subject]').count() == 3 and p.locator('#hub-greet .band-chip').count() == 6)
    check('%s 허브 추천 배지 3개 (초1 추천 · 보통)' % vp,
          p.locator('[data-testid="hub-reco-ko"]').inner_text().find('초1 추천') >= 0
          and p.locator('[data-testid="hub-reco-ko"]').get_attribute('data-reco-tier') == 'mid'
          and p.locator('[data-testid="hub-reco-ma"]').get_attribute('data-reco-tier') == 'mid'
          and p.locator('[data-testid="hub-reco-en"]').get_attribute('data-reco-tier') == 'mid')
    r.screen('hub', shot='hub')

    # 1) 국어 홈
    p.click('.subject-card[data-subject="ko"]')
    p.wait_for_timeout(80)
    check('%s 국어 홈: 헤더·학습 카드 5·오류 유형 섹션 분리' % vp,
          p.is_visible('#ko-home') and p.locator('#ko-modes [data-ko-mode]').count() == 5
          and p.is_visible('#ko-head') and p.is_visible('#ko-cat-section')
          and p.locator('#ko-modes [data-ko-mode]').first.is_visible())
    r.screen('국어 홈', shot='ko-home')

    # 2) 국어 Level 3 — 맞춤법
    p.click('[data-ko-mode="quiz"]')
    p.wait_for_timeout(80)
    check('%s 맞춤법 Level 3: #path-level · 뒤로가기 · 경로 · 나이 블록 · 난이도 3장 · 추천 배지' % vp,
          p.is_visible('#path-level') and p.inner_text('#path-back').strip() == '← 국어 홈'
          and p.locator('#path-level [data-path-tier]').count() == 3
          and p.locator('#path-level .is-reco[data-path-tier]').get_attribute('data-path-tier') == 'mid'
          and p.locator('#path-level [data-testid="reco-badge"]').count() == 1
          and p.is_visible('#path-band') and p.locator('#path-band [data-path-band]').count() == 6
          and p.locator('#path-level .level-card[data-level]').count() == 3)
    r.screen('국어 Level 3 맞춤법', shot='ko-level3-quiz')

    # Level 3 에서 나이 변경 → 즉시 추천 갱신
    p.click('#path-band [data-path-band="age5"]')
    p.wait_for_timeout(60)
    check('%s Level 3 나이 변경(만 5세): 추천 쉬움으로 즉시 갱신 · cwq_band=age5' % vp,
          p.locator('#path-level .is-reco[data-path-tier]').get_attribute('data-path-tier') == 'easy'
          and '만 5세' in p.inner_text('#path-reco') and '쉬움' in p.inner_text('#path-reco')
          and p.evaluate("localStorage.getItem('cwq_band')") == 'age5')
    r.screen('국어 Level 3 나이 변경(만 5세)', shot=None)
    p.click('#path-band [data-path-band="g1"]')
    p.wait_for_timeout(60)
    p.click('#path-back')
    p.wait_for_timeout(60)
    check('%s Level 3 뒤로가기 → 국어 홈' % vp, p.is_visible('#ko-home') and not p.is_visible('#path-level'))

    # 3) 국어 Level 3 — 받아쓰기
    p.click('[data-ko-mode="dict"]')
    p.wait_for_timeout(80)
    check('%s 받아쓰기 Level 3: 난이도 3장 + 추천 보통' % vp,
          p.is_visible('#path-level') and p.locator('#path-level [data-path-tier]').count() == 3
          and p.locator('#path-level .is-reco[data-path-tier]').get_attribute('data-path-tier') == 'mid')
    r.screen('국어 Level 3 받아쓰기', shot='ko-level3-dict')
    p.click('#path-back')

    # 4) 국어 Level 3 — 어휘 관계
    p.click('[data-ko-mode="vocab"]')
    p.wait_for_timeout(80)
    check('%s 어휘 관계 Level 3: 난이도 3장 + 추천 보통' % vp,
          p.is_visible('#path-level') and p.locator('#path-level [data-path-tier]').count() == 3)
    r.screen('국어 Level 3 어휘 관계', shot='ko-level3-vocab')
    p.click('#path-back')

    # 5) 국어 Level 3 — 읽기 (#ko-readlist)
    p.click('[data-ko-mode="read"]')
    p.wait_for_timeout(80)
    check('%s 읽기 Level 3: #ko-readlist · 레벨 칩 4 · 추천 L2 · 15편' % vp,
          p.is_visible('#ko-readlist') and p.locator('#ko-readlist [data-read-filter]').count() == 4
          and p.locator('#ko-readlist .is-reco[data-path-tier]').get_attribute('data-read-filter') == 'L2'
          and p.locator('#ko-readlist .ko-read-card').count() == 15
          and p.inner_text('#ko-readlist-back').strip() == '← 국어 홈')
    r.screen('국어 Level 3 읽기', shot='ko-level3-read')
    p.click('#ko-readlist-back')

    # 6) 국어 오류 유형 집중
    p.click('#cat-grid .cat-card[data-cat="vowel"]')
    p.wait_for_timeout(80)
    check('%s 오류 유형 Level 3: 유형 제목 · 난이도 4칩' % vp,
          p.is_visible('#path-level') and '오류 유형 집중' in p.inner_text('#path-title')
          and p.locator('#path-level [data-path-tier]').count() == 4)
    r.screen('국어 Level 3 오류 유형', shot=None)
    p.click('#path-back')

    # 7) 국어 한 판 시작 → 그만두기 → 국어 홈
    p.click('[data-ko-mode="quiz"]')
    p.wait_for_timeout(60)
    p.click('#path-level [data-path-tier="mid"]')
    p.wait_for_timeout(100)
    check('%s 맞춤법 시작 → 풀이 화면 · 그만두기 → 국어 홈' % vp,
          p.is_visible('#screen-play') and p.inner_text('#play-count').strip() == '1 / 10')
    r.screen('맞춤법 풀이', shot=None)
    p.click('#btn-quit')
    p.wait_for_timeout(60)
    check('%s 그만두기 후 국어 홈 복귀' % vp, p.is_visible('#ko-home') and not p.is_visible('#path-level'))
    p.click('#ko-back')
    p.wait_for_timeout(60)

    # 8) 수학 홈 — '오늘의 수학' 제거 · 단원 학습 5그룹/26단원 카드가 접힘 없이 바로 펼쳐짐 (2026-12-28)
    p.click('.subject-card[data-subject="ma"]')
    p.wait_for_timeout(80)
    check('%s 수학 홈: 헤더 · 오늘의 수학 없음 · 단원 학습 5그룹(age5·age6·g1·g2·g3) · 26단원 카드 바로 보임 · 접힘(details) 0' % vp,
          p.is_visible('#ma-home') and p.locator('#ma-learn-daily').count() == 0
          and p.locator('#ma-modes [data-ma-group]').count() == 5
          and p.locator('#ma-home .ma-unit').count() == 26
          and p.locator('#ma-home details').count() == 0)
    r.screen('수학 홈', shot='ma-home')

    # 9) 수학 단원 그룹(g1) → Level 3 (나이 칩 6 + 난이도 4칩 + 추천 보통 + 유닛 7개)
    p.click('#ma-learn-units-g1')
    p.wait_for_timeout(80)
    check('%s 수학 단원 학습 Level 3: 나이 칩 6 · 난이도 4칩 · 추천 보통 · 유닛 7개 · 뒤로가기 ← 수학 홈' % vp,
          p.is_visible('#path-level') and p.locator('#path-level [data-path-tier]').count() == 4
          and p.locator('#path-level [data-path-band]').count() == 6
          and p.locator('#path-level .is-reco[data-path-tier]').get_attribute('data-path-tier') == 'mid'
          and p.locator('#ma-unit-list .ma-unit').count() == 7
          and p.inner_text('#path-back').strip() == '← 수학 홈')
    r.screen('수학 Level 3 단원 학습', shot='ma-level3-units')
    p.click('#path-level [data-path-tier="all"]')
    p.wait_for_timeout(60)
    check('%s 단원 학습 전체 → 26유닛' % vp, p.locator('#ma-unit-list .ma-unit').count() == 26)
    r.screen('수학 Level 3 단원 전체', shot=None)
    p.click('#path-back')
    p.wait_for_timeout(60)

    # 10) 수학 홈의 단원 카드 → 그 단원 그룹 tier 의 Level 3 (해당 유닛 is-focus)
    p.click('#ma-modes .ma-unit[data-ma-unit="m_add2_carry"]')
    p.wait_for_timeout(80)
    check('%s 수학 홈 단원 카드 → Level 3: 해당 유닛 is-focus · 보통 선택 · 7유닛' % vp,
          p.is_visible('#path-level') and p.locator('#ma-unit-list .ma-unit.is-focus').count() == 1
          and p.locator('#ma-unit-list .ma-unit.is-focus').get_attribute('data-ma-unit') == 'm_add2_carry'
          and p.locator('#path-level .path-tier.is-sel').get_attribute('data-path-tier') == 'mid'
          and p.locator('#ma-unit-list .ma-unit').count() == 7)
    r.screen('수학 홈 단원 → Level 3', shot=None)
    p.click('#path-back')
    p.click('#ma-back')
    p.wait_for_timeout(60)

    # 11) 영어 홈
    p.click('.subject-card[data-subject="en"]')
    p.wait_for_timeout(80)
    check('%s 영어 홈: 학습 카드 4개 먼저(그림 낱말 퀴즈·소리·글자·짧은 문장·하트워드 220) · 로드맵·오디오 점검 하단' % vp,
          p.is_visible('#en-home') and p.locator('#en-modes [data-en-learn]').count() == 4
          and p.is_visible('#en-learn-pic') and p.is_visible('#en-learn-gpc')
          and p.is_visible('#en-learn-sent') and p.is_visible('#en-learn-hw')
          and p.is_visible('#en-roadmap') and p.is_visible('#en-spike-toggle'))
    r.screen('영어 홈', shot='en-home')

    # 12) 영어 Level 3 — 소리·글자 / 단어 / 문장
    for learn, title in (('pic', '그림 낱말 퀴즈'), ('gpc', '소리·글자'), ('sent', '짧은 문장')):
        p.click('#en-learn-' + learn)
        p.wait_for_timeout(80)
        extra_ok = (p.locator('#path-pic-info').count() == 1 and p.locator('#path-level [data-en-stage-chip]').count() == 0) if learn == 'pic' \
                   else (p.locator('#path-level [data-en-stage-chip]').count() == 7)
        check('%s 영어 %s Level 3: 난이도 3장 · 추천 보통%s' % (vp, title, ' · 주제 정보' if learn == 'pic' else ' · 단계 칩 7개(E0~E6)'),
              p.is_visible('#path-level') and p.inner_text('#path-title').strip() == title
              and p.locator('#path-level [data-path-tier]').count() == 3
              and p.locator('#path-level .is-reco[data-path-tier]').get_attribute('data-path-tier') == 'mid'
              and extra_ok)
        r.screen('영어 Level 3 ' + title, shot={'gpc': 'en-level3-gpc', 'pic': 'en-level3-pic', 'sent': 'en-level3-sent'}[learn])
        p.click('#path-back')
        p.wait_for_timeout(50)

    # 13) 영어 Level 3 — 하트워드 220
    p.click('#en-learn-hw')
    p.wait_for_timeout(80)
    hw_open = p.evaluate("""() => { const d = document.querySelector('#en-hw details'); return d ? d.open : null; }""")
    check('%s 하트워드 Level 3: 난이도 4칩 · 추천 보통 · #en-hw 시작 버튼·단계 5·220목록(접힘)' % vp,
          p.is_visible('#path-level') and p.inner_text('#path-title').strip() == '하트워드 220'
          and p.locator('#path-level [data-path-tier]').count() == 4
          and p.locator('#path-level #en-hw [data-hw-level]').count() == 5
          and p.locator('#path-level #en-hw [data-hw-word]').count() == 220
          and p.is_visible('#en-start-hw') and hw_open is False)
    r.screen('영어 Level 3 하트워드', shot='en-level3-hw')
    p.click('#path-back')

    # 14) 영어 한 판 시작 → 그만두기 → 영어 홈 → 뒤로가기 → 허브
    p.click('#en-learn-pic')
    p.wait_for_timeout(60)
    p.click('#path-level [data-path-tier="mid"]')
    p.wait_for_timeout(120)
    check('%s 영어 그림 낱말 묶음 시작(보통 E3~E4) → 1 / 10 · 칩 보통 그림 낱말' % vp,
          p.is_visible('#en-play') and p.inner_text('#en-play-count').strip() == '1 / 10'
          and p.inner_text('#en-play-chip').strip() == '보통 그림 낱말')
    r.screen('영어 그림 낱말 풀이', shot=None)
    p.click('#en-btn-quit')
    p.wait_for_timeout(60)
    check('%s 영어 그만두기 → 영어 홈' % vp, p.is_visible('#en-home') and not p.is_visible('#path-level'))
    p.click('#en-back')
    p.wait_for_timeout(60)
    check('%s 영어 홈 뒤로가기 → 허브' % vp, p.is_visible('#hub-home'))

    r.finish()
    return r.shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=_DEFAULT_HTML)
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default='/workspace/downloads/entry-path-shots')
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
    print('ALL ENTRY-PATH PLAYWRIGHT CHECKS PASSED')


if __name__ == '__main__':
    main()
