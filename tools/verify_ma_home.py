# -*- coding: utf-8 -*-
"""수학 홈(단원 학습 펼침) Playwright 검증 — 360×640 · 390×720 · 412×780.

확인
  - #ma-home 에 '오늘의 수학' 없음 · 단원 학습 5그룹(age5·age6·g1·g2·g3) + 26단원 카드가 접힘 없이 바로 보임
  - 그룹 헤더 탭 → #path-level (나이 칩 6 · 난이도 4칩 · 추천 배지 · 유닛 목록) · 단원 카드 탭 → 해당 유닛 is-focus
  - 가로 스크롤 0px · 콘솔/페이지 오류 0건 · 보이는 버튼 높이 ≥44px
  - 스크린샷: /workspace/downloads/en-pic300-shots/ma-home-flat-<vw>.png

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \
  python3 tools/verify_ma_home.py [--html file:///...]
"""
import argparse
import os
import sys

from playwright.sync_api import sync_playwright

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_HTML = 'file://' + os.path.join(os.path.dirname(_HERE), 'index.html')
EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
SHOTS = '/workspace/downloads/en-pic300-shots'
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
  const el = document.querySelector('#ma-home');
  const bad = [];
  if (el && !el.hidden){
    for (const c of el.querySelectorAll('*')) {
      const r = c.getBoundingClientRect();
      if (r.width > 0 && r.right > innerWidth + 0.5) bad.push([c.className || c.tagName, Math.round(r.right)]);
    }
  }
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0, bad: bad.slice(0, 6),
           docH: de.scrollHeight };
}"""

TOUCH_JS = r"""() => {
  const out = [];
  for (const el of document.querySelectorAll('#ma-home button')) {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    if (r.height < 43.5) out.push([el.id || el.className, Math.round(r.width), Math.round(r.height)]);
  }
  return out.slice(0, 12);
}"""


def run_vp(browser, vw, vh, url):
    vp = '%dx%d' % (vw, vh)
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(url, wait_until='load')
    page.wait_for_timeout(300)
    page.click('.subject-card[data-subject="ma"]')
    page.wait_for_timeout(150)

    home = page.evaluate("""() => ({
      visible: !document.getElementById('ma-home').hidden,
      daily: document.querySelectorAll('#ma-learn-daily, [data-ma-learn="daily"]').length,
      groups: [...document.querySelectorAll('#ma-modes [data-ma-group]')].map(e => e.getAttribute('data-ma-group')),
      groupBlocks: document.querySelectorAll('#ma-modes [data-ma-group-block]').length,
      units: document.querySelectorAll('#ma-home .ma-unit').length,
      details: document.querySelectorAll('#ma-home details').length,
      homeUnitTiers: [...document.querySelectorAll('#ma-home .ma-unit[data-ma-tier]')].map(e => e.getAttribute('data-ma-tier')),
      heading: (document.querySelector('#ma-home .section-title') || {}).textContent || '',
      firstGroupTitle: (document.querySelector('#ma-modes .ma-group-name') || {}).textContent || ''
    })""")
    check('%s 수학 홈: 오늘의 수학 0 · 단원 학습 5그룹(age5·age6·g1·g2·g3) · 26단원 카드 · 접힘(details) 0' % vp,
          home['visible'] and home['daily'] == 0 and home['groups'] == ['age5', 'age6', 'g1', 'g2', 'g3']
          and home['groupBlocks'] == 5 and home['units'] == 26 and home['details'] == 0
          and '단원 학습' in home['heading'], home)
    check('%s 수학 홈: 단원 카드 난이도 tier 배분 easy 8 · mid 7 · hard 11' % vp,
          home['homeUnitTiers'].count('easy') == 8 and home['homeUnitTiers'].count('mid') == 7
          and home['homeUnitTiers'].count('hard') == 11,
          (home['homeUnitTiers'].count('easy'), home['homeUnitTiers'].count('mid'), home['homeUnitTiers'].count('hard')))

    o = page.evaluate(OVERFLOW_JS)
    check('%s 수학 홈: 가로 스크롤 0px' % vp, o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad'], o)
    touch = page.evaluate(TOUCH_JS)
    check('%s 수학 홈: 보이는 버튼 높이 ≥44px' % vp, not touch, touch)

    os.makedirs(SHOTS, exist_ok=True)
    shot = os.path.join(SHOTS, 'ma-home-flat-%d.png' % vw)
    page.screenshot(path=shot, full_page=False)
    check('%s 스크린샷 저장 %s' % (vp, shot), os.path.exists(shot) and os.path.getsize(shot) > 10000, shot)

    # 그룹 헤더 → Level 3
    page.click('#ma-learn-units-age5')
    page.wait_for_timeout(120)
    l3 = page.evaluate("""() => ({
      vis: !document.getElementById('path-level').hidden,
      tiers: [...document.querySelectorAll('#path-level [data-path-tier]')].map(e => e.getAttribute('data-path-tier')),
      bands: document.querySelectorAll('#path-level [data-path-band]').length,
      reco: (document.querySelector('#path-level .is-reco[data-path-tier]') || {getAttribute(){return null;}}).getAttribute('data-path-tier'),
      units: document.querySelectorAll('#ma-unit-list .ma-unit').length,
      back: (document.getElementById('path-back') || {}).textContent || ''
    })""")
    check('%s 그룹(age5) 탭 → Level 3: 나이 칩 6 · 난이도 4칩 · 추천 배지 · 8유닛' % vp,
          l3['vis'] and l3['bands'] == 6 and l3['tiers'] == ['easy', 'mid', 'hard', 'all']
          and l3['reco'] is not None and l3['units'] == 8 and '수학 홈' in l3['back'], l3)
    page.click('#path-back')
    page.wait_for_timeout(100)
    # 단원 카드 → Level 3 (is-focus)
    page.click('#ma-modes .ma-unit[data-ma-unit="m_add2_carry"]')
    page.wait_for_timeout(150)
    f3 = page.evaluate("""() => ({
      vis: !document.getElementById('path-level').hidden,
      focus: (document.querySelector('#ma-unit-list .ma-unit.is-focus') || {getAttribute(){return null;}}).getAttribute('data-ma-unit'),
      sel: (document.querySelector('#path-level .path-tier.is-sel') || {getAttribute(){return null;}}).getAttribute('data-path-tier'),
      units: document.querySelectorAll('#ma-unit-list .ma-unit').length,
      unitsAbove: (() => { const f = document.querySelector('#ma-unit-list .ma-unit.is-focus'); if (!f) return null; const r = f.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()
    })""")
    check('%s 단원 카드(m_add2_carry) 탭 → Level 3: is-focus · 보통 선택 · 7유닛' % vp,
          f3['vis'] and f3['focus'] == 'm_add2_carry' and f3['sel'] == 'mid' and f3['units'] == 7
          and bool(f3['unitsAbove']), f3)
    check('%s 콘솔/페이지 오류 0건 (%d)' % (vp, len(errs)), not errs, errs[:4])
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=_DEFAULT_HTML)
    args = ap.parse_args()
    if not os.environ.get('LD_LIBRARY_PATH'):
        os.environ['LD_LIBRARY_PATH'] = '/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=EXE, headless=True, args=['--no-sandbox'])
        for vw, vh in VIEWPORTS:
            print('\n=== %dx%d ===' % (vw, vh))
            run_vp(browser, vw, vh, args.html)
        browser.close()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if FAIL:
        for n, d in FAIL:
            print('  -', n, str(d)[:300])
        sys.exit(1)
    print('ALL MATH HOME CHECKS PASSED')


if __name__ == '__main__':
    main()
