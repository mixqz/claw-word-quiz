# -*- coding: utf-8 -*-
"""v13 문제 패키지 고도화 — Playwright headless Chromium 검증 (로컬 + --live 라이브).

  python3 tools/verify_package_v13.py
  python3 tools/verify_package_v13.py --live
  python3 tools/verify_package_v13.py --live-only

확인 항목 (360×640 · 390×720)
  - 학습 홈: v12 깔끔한 레이아웃 유지(단일 CTA · 과목 탭 4 · 국어 핵심 코스 3 · 설치 배너 없음) · 가로 스크롤 0 · 콘솔 오류 0
  - 국어 맞춤법: 2연속 정답 → 콤보 미니 칩 "2연속!" 실제 표시 · 칭찬 문구 로테이션 ·
    마지막 문항 ⭐ 보너스 도전 배지 실제 표시 · 터치 ≥44px · 가로 스크롤 0
  - 수학: 출제 형식 교차(빈칸 ? + 3 = 7 등) → 🧩 생각 카드 · 가로 스크롤 0 · 터치 ≥44px
  - 만 4세 개수 세기: 배치 패턴(일렬/2줄/흩어짐/4칸) DOM 클래스 교차 · 가로 스크롤 0
  - (--live) 라이브 GitHub Pages sw.js CACHE mallang-word-quiz-v20 · 라이브 콤보/보너스/생각카드

스크린샷: /workspace/downloads/package-v13-shots/
  360-home-ko.png · 360-combo-ko.png · 360-bonus-ko.png · 360-math-blank.png · 360-count-layout.png
  390-*.png · live-360-*.png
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
VIEWPORTS = [(360, 640), (390, 720)]
DEFAULT_SHOTS = '/workspace/downloads/package-v13-shots'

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
  const byId = (id) => document.getElementById(id);
  const dock = document.querySelector('.dock');
  const dockTop = dock ? dock.getBoundingClientRect().top : innerHeight;
  const vis = (e) => { if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const tabs = Array.from(document.querySelectorAll('#subject-tabs .subject-tab'));
  return {
    dockTop: Math.round(dockTop),
    todayKids: byId('hub-today') ? byId('hub-today').children.length : -1,
    cta: vis(byId('continue-cta')) ? Math.round(byId('continue-cta').getBoundingClientRect().height) : 0,
    tabNames: tabs.map(t => { const n = t.querySelector('.subject-tab-name'); return n ? n.textContent : ''; }),
    installInHome: !!document.querySelector('#hub-home #hub-install, #hub-home .hub-install-btn, #hub-home #d-install-btn'),
    koCore: document.querySelectorAll('#ko-modes [data-ko-mode]').length,
    topOk: !!(byId('hub-greet') && byId('hub-today') && byId('subject-tabs'))
      && byId('hub-greet').getBoundingClientRect().bottom <= dockTop
      && byId('hub-today').getBoundingClientRect().bottom <= dockTop,
  };
}"""


class Run:
    def __init__(self, browser, vw, vh, base_url, shots_dir, prefix='', block_sw=False):
        self.vw = vw
        self.vh = vh
        self.vp = '%s%dx%d' % (prefix, vw, vh)
        self.prefix = prefix
        kw = dict(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True, device_scale_factor=2)
        if block_sw:
            kw['service_workers'] = 'block'
        self.ctx = browser.new_context(**kw)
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
        check('%s %s: 가로 스크롤 0px' % (self.vp, tag),
              o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad'], o)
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


def answer_ko_correct(p):
    ans = p.evaluate("() => { const r = window.CWQ_TEST.state().round; return r.qs[r.i].q.answer; }")
    p.evaluate("""(ans) => {
      const bs = document.querySelectorAll('#choices .choice');
      for (const b of bs) { const w = b.querySelector('.choice-word'); if (w && w.textContent === ans) { b.click(); return true; } }
      throw new Error('ko choice missing ' + ans);
    }""", ans)
    p.wait_for_timeout(120)
    return ans


def answer_ma_correct(p):
    ans = p.evaluate("() => { const r = window.CWQ_TEST.state().maRound; return String(r.qs[r.i].q.answer); }")
    p.evaluate("""(ans) => {
      const bs = document.querySelectorAll('#ma-choices .ma-choice');
      for (const b of bs) { if (b.textContent === ans) { b.click(); return true; } }
      throw new Error('ma choice missing ' + ans);
    }""", ans)
    p.wait_for_timeout(120)
    return ans


def run_vp(browser, vw, vh, base_url, shots_dir, prefix='', block_sw=False, live=False):
    r = Run(browser, vw, vh, base_url, shots_dir, prefix, block_sw=block_sw)
    p = r.page
    vp = r.vp
    nm = lambda n: ('%d-' % vw) + n

    # ---- 1) 홈: v12 깔끔한 레이아웃 유지 ----
    h = p.evaluate(HOME_JS)
    check('%s 홈: v12 레이아웃 유지 — 단일 CTA(≥44px) · 과목 탭 4(국어·수학·영어·놀이) · 국어 핵심 3코스 · 설치 배너 없음 · 도크 위 진입부' % vp,
          h['todayKids'] == 1 and h['cta'] >= 44 and h['tabNames'] == ['국어', '수학', '영어', '놀이']
          and h['koCore'] == 4 and (not h['installInHome']) and h['topOk'], h)
    r.screen('홈')
    r.shot(nm('home-ko'))

    # ---- 2) 국어 맞춤법: 콤보 + 보너스 도전 ----
    p.click('#continue-cta')
    p.wait_for_selector('#screen-play:not([hidden])')
    p.wait_for_timeout(200)
    check('%s 국어 맞춤법 시작: 첫 문항 보너스 배지 숨김' % vp,
          p.evaluate("() => document.getElementById('play-bonus').hidden") is True)
    r.screen('맞춤법 첫 문항')

    fb1 = None
    for i in range(2):
        answer_ko_correct(p)
        fb = p.evaluate("() => { const e = document.querySelector('#feedback .fb-title'); return e ? e.textContent : ''; }")
        if i == 0:
            fb1 = fb
        else:
            fb2 = fb
        if i == 0:
            p.click('#btn-next')
            p.wait_for_timeout(160)
    combo_txt = p.evaluate("() => document.getElementById('combo-pop').textContent")
    combo_hidden = p.evaluate("() => document.getElementById('combo-pop').hidden")
    combo_rect = p.evaluate("() => { const e = document.getElementById('combo-pop'); const b = e.getBoundingClientRect(); return {w: Math.round(b.width), h: Math.round(b.height)}; }")
    check('%s 2연속 정답 → 콤보 미니 칩 "2연속!" 표시 · 칭찬 문구 로테이션(1번째≠2번째)' % vp,
          ('2연속!' in combo_txt) and (combo_hidden is False) and combo_rect['w'] > 30 and combo_rect['h'] > 10
          and fb1 and fb2 and fb1 != fb2, (combo_txt, combo_hidden, combo_rect, fb1, fb2))
    r.screen('콤보 배지')
    r.shot(nm('combo-ko'))

    # 3번째~9번째 문항 정답 → 마지막 문항(10번째)에서 보너스 배지 확인
    p.click('#btn-next')
    p.wait_for_timeout(140)
    for i in range(2, 9):
        answer_ko_correct(p)
        p.click('#btn-next')
        p.wait_for_timeout(140)
    bonus_hidden = p.evaluate("() => document.getElementById('play-bonus').hidden")
    bonus_txt = p.evaluate("() => document.getElementById('play-bonus').textContent")
    qidx = p.evaluate("() => window.CWQ_TEST.state().round ? window.CWQ_TEST.state().round.i : -1")
    check('%s 마지막 문항(i=%s): ⭐ 보너스 도전 미니 알약 표시' % (vp, qidx),
          bonus_hidden is False and '보너스 도전' in bonus_txt, (bonus_hidden, bonus_txt, qidx))
    r.screen('보너스 도전')
    r.shot(nm('bonus-ko'))
    p.click('#btn-quit')
    p.wait_for_timeout(180)

    # ---- 3) 수학: 빈칸 형식(q2) 생각 카드 ----
    p.click('.subject-tab[data-subject="ma"]')
    p.wait_for_timeout(200)
    p.evaluate("""() => {
      const arr = document.querySelectorAll('#ma-modes [data-ma-unit]');
      for (const e of arr) if (e.getAttribute('data-ma-unit') === 'm_add2_carry') { e.click(); return true; }
      throw new Error('unit card missing');
    }""")
    p.wait_for_selector('#ma-play:not([hidden])')
    p.wait_for_timeout(220)
    fmt0 = p.evaluate("() => window.CWQ_TEST.state().maRound.qs[0].q.fmt")
    check('%s 수학 첫 문항: 계산 형식 + 조작물 SVG 표시' % vp,
          fmt0 == 'calc' and p.locator('#ma-stage svg').count() >= 1, fmt0)
    answer_ma_correct(p)
    p.click('#btn-next')
    p.wait_for_timeout(200)
    fmt1 = p.evaluate("() => window.CWQ_TEST.state().maRound.qs[window.CWQ_TEST.state().maRound.i].q.fmt")
    think = p.locator('#ma-stage .ma-think-card').count()
    # 형식이 빈칸이 아니면 생각 카드 형식이 나올 때까지 최대 3문항 더 진행
    steps = 0
    while fmt1 not in ('blank', 'reverse', 'result') and steps < 4:
        answer_ma_correct(p)
        p.click('#btn-next')
        p.wait_for_timeout(180)
        fmt1 = p.evaluate("() => window.CWQ_TEST.state().maRound.qs[window.CWQ_TEST.state().maRound.i].q.fmt")
        think = p.locator('#ma-stage .ma-think-card').count()
        steps += 1
    prompt1 = p.evaluate("() => document.getElementById('ma-prompt').textContent")
    check('%s 수학 형식 교차: %s 문항 → 🧩 생각 카드 표시(그림 누설 0) · prompt 예 "%s"' % (vp, fmt1, prompt1[:28]),
          fmt1 in ('blank', 'reverse', 'result') and think == 1 and p.locator('#ma-stage svg').count() == 0,
          (fmt1, think, prompt1))
    r.screen('수학 빈칸 생각 카드')
    r.shot(nm('math-blank'))
    p.click('#ma-btn-quit')
    p.wait_for_timeout(180)

    # ---- 4) 만 4세 개수 세기: 배치 패턴 교차 ----
    p.click('.dock-btn[data-tab="today"]')
    p.wait_for_timeout(180)
    p.evaluate("() => window.scrollTo(0, 0)")
    p.evaluate("""() => {
      const c = document.querySelector('#hub-greet .band-chip[data-band="age4"]');
      if (c) c.click();
    }""")
    p.wait_for_timeout(260)
    p.click('.subject-tab[data-subject="play"]')
    p.wait_for_timeout(260)
    p.click('#play-card-count')
    p.wait_for_selector('#pg-play:not([hidden])')
    p.wait_for_timeout(260)
    layouts = p.evaluate("() => window.CWQ_TEST.state().pgRound.qs.map(q => q.layout)")
    cls0 = p.evaluate("() => (document.getElementById('tt-count-items') || {}).className || ''")
    check('%s 만 4세 개수 세기: 배치 패턴 3종+ 교차 (%s) · DOM 클래스 반영' % (vp, ','.join(layouts)),
          len(set(layouts)) >= 3 and 'is-layout-' in cls0, (layouts, cls0))
    # 두드러지는 배치(흩어짐/2줄/4칸, 개수 3개+) 문항으로 이동해서 캡처
    qinfo = p.evaluate("() => window.CWQ_TEST.state().pgRound.qs.map(q => ({ layout: q.layout, n: q.n }))")
    target = 0
    for k in range(len(qinfo)):
        if qinfo[k]['layout'] in ('scatter', 'two', 'grid') and qinfo[k]['n'] >= 3:
            target = k
            break

    def answer_tt(pg):
        pg.evaluate("""() => {
          const r = window.CWQ_TEST.state().pgRound; const q = r.qs[r.i];
          const bs = document.querySelectorAll('#pg-choices [data-tt-choice]');
          bs[q.answerIndex].click();
        }""")
        pg.wait_for_timeout(140)

    praise_t = None
    for i in range(target):
        answer_tt(p)
        if i == 0:
            praise_t = p.evaluate("() => { const e = document.querySelector('#pg-feedback .fb-title'); return e ? e.textContent : ''; }")
        p.click('#btn-next')
        p.wait_for_timeout(140)
    cls = p.evaluate("() => (document.getElementById('tt-count-items') || {}).className || ''")
    check('%s 만 4세 개수 세기: 배치 %s·%s개 문항 DOM 클래스(%s) 일치' % (vp, qinfo[target]['layout'], qinfo[target]['n'], cls),
          ('is-layout-' + layouts[target]) in cls, (target, layouts[target], cls))
    r.screen('개수 세기 배치')
    r.shot(nm('count-layout'))

    # 남은 문항을 정답으로 진행해 마지막 문항에서 보너스 배지·부드러운 칭찬 확인
    for i in range(target, len(layouts) - 1):
        answer_tt(p)
        if praise_t is None:
            praise_t = p.evaluate("() => { const e = document.querySelector('#pg-feedback .fb-title'); return e ? e.textContent : ''; }")
        p.click('#btn-next')
        p.wait_for_timeout(140)
    tt_bonus_hidden = p.evaluate("() => document.getElementById('pg-play-bonus').hidden")
    check('%s 만 4세 개수 세기: 부드러운 칭찬("%s") · 마지막 문항 ⭐ 보너스 도전 배지' % (vp, (praise_t or '')[:16]),
          tt_bonus_hidden is False and any(x in (praise_t or '') for x in ('우와', '눈이 반짝', '최고야', '척척박사네', '대단해', '딩동댕')),
          (praise_t, tt_bonus_hidden))

    r.finish()
    return r.shots


def run_live(browser, shots_dir):
    print('\n=== LIVE %s ===' % LIVE_URL)
    r = Run(browser, 360, 640, LIVE_URL, shots_dir, 'live-', block_sw=True)
    p = r.page
    sw_txt = p.evaluate("async () => { const res = await fetch('sw.js', {cache:'no-store'}); return await res.text(); }")
    check('라이브 sw.js: CACHE mallang-word-quiz-v20', "var CACHE = 'mallang-word-quiz-v20'" in sw_txt)
    h = p.evaluate(HOME_JS)
    check('라이브 홈: v12 레이아웃 유지(CTA·과목 탭 4·국어 핵심 3코스·설치 배너 없음)',
          h['todayKids'] == 1 and h['tabNames'] == ['국어', '수학', '영어', '놀이'] and h['koCore'] == 4 and (not h['installInHome']), h)
    r.screen('라이브 홈')
    r.shot('live-360-home-ko')

    # 국어: 2연속 → 콤보, 마지막 → 보너스
    p.click('#continue-cta')
    p.wait_for_selector('#screen-play:not([hidden])')
    p.wait_for_timeout(220)
    for i in range(2):
        answer_ko_correct(p)
        if i == 0:
            p.click('#btn-next'); p.wait_for_timeout(150)
    combo_txt = p.evaluate("() => document.getElementById('combo-pop').textContent")
    combo_hidden = p.evaluate("() => document.getElementById('combo-pop').hidden")
    check('라이브 국어: 2연속 정답 → 콤보 "2연속!" 칩 표시', ('2연속!' in combo_txt) and (combo_hidden is False), (combo_txt, combo_hidden))
    r.screen('라이브 콤보')
    r.shot('live-360-combo-ko')
    p.click('#btn-next'); p.wait_for_timeout(140)
    for i in range(2, 9):
        answer_ko_correct(p); p.click('#btn-next'); p.wait_for_timeout(140)
    bonus_hidden = p.evaluate("() => document.getElementById('play-bonus').hidden")
    bonus_txt = p.evaluate("() => document.getElementById('play-bonus').textContent")
    check('라이브 국어: 마지막 문항 ⭐ 보너스 도전 배지 표시', (bonus_hidden is False) and ('보너스 도전' in bonus_txt), (bonus_hidden, bonus_txt))
    r.screen('라이브 보너스')
    r.shot('live-360-bonus-ko')
    p.click('#btn-quit'); p.wait_for_timeout(160)

    # 수학 빈칸 → 생각 카드
    p.click('.subject-tab[data-subject="ma"]'); p.wait_for_timeout(200)
    p.evaluate("""() => {
      const arr = document.querySelectorAll('#ma-modes [data-ma-unit]');
      for (const e of arr) if (e.getAttribute('data-ma-unit') === 'm_add2_carry') { e.click(); return true; }
      throw new Error('unit card missing');
    }""")
    p.wait_for_selector('#ma-play:not([hidden])'); p.wait_for_timeout(220)
    answer_ma_correct(p); p.click('#btn-next'); p.wait_for_timeout(200)
    fmt1 = p.evaluate("() => window.CWQ_TEST.state().maRound.qs[window.CWQ_TEST.state().maRound.i].q.fmt")
    think = p.locator('#ma-stage .ma-think-card').count()
    steps = 0
    while fmt1 not in ('blank', 'reverse', 'result') and steps < 4:
        answer_ma_correct(p); p.click('#btn-next'); p.wait_for_timeout(180)
        fmt1 = p.evaluate("() => window.CWQ_TEST.state().maRound.qs[window.CWQ_TEST.state().maRound.i].q.fmt")
        think = p.locator('#ma-stage .ma-think-card').count(); steps += 1
    check('라이브 수학: 교차 형식 문항(%s) 🧩 생각 카드 표시' % fmt1, fmt1 in ('blank', 'reverse', 'result') and think == 1, (fmt1, think))
    r.screen('라이브 수학 생각 카드')
    r.shot('live-360-math-blank')

    r.finish()
    return r.shots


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
        if not args.live_only:
            for vw, vh in VIEWPORTS:
                print('\n=== %dx%d (local) ===' % (vw, vh))
                all_shots += run_vp(browser, vw, vh, args.html, shots_dir)
        if args.live or args.live_only:
            all_shots += run_live(browser, shots_dir)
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
    print('ALL PACKAGE-V13 PLAYWRIGHT CHECKS PASSED')
    print('shots: %d' % len(all_shots))


if __name__ == '__main__':
    main()
