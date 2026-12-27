# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 — Playwright headless 검증 (360×640 · 390×720 · 412×780).

확인
  - 영어 홈(4 학습 카드: 그림 낱말 퀴즈 300단어) · 그림 낱말 퀴즈 Level 3(나이·추천·3단 난이도·주제)
  - easy/mid/hard 실제 풀이 화면: 클레이 이미지 정상 디코드·로드(data:image/webp), 가로 스크롤 0px,
    콘솔 오류 0건, 터치 버튼 ≥44px, 첫 화면(도크 위)에 이미지+선택지 4개 모두 노출
  - 스크린샷: /workspace/downloads/en-pic300-shots/

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \
  python3 tools/verify_en_pic300.py
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
URL = 'file://' + os.path.join(APP, 'index.html')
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
  const bad = [];
  for (const sel of ['#screen-home','#screen-play','#en-play','#path-level']) {
    const el = document.querySelector(sel);
    if (!el || el.hidden) continue;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > innerWidth + 0.5) bad.push([sel, Math.round(r.right)]);
  }
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0, bad };
}"""

FIRST_SCREEN_JS = r"""() => {
  const vh = innerHeight;
  const dock = document.querySelector('.dock');
  const dr = dock ? dock.getBoundingClientRect() : {top: vh};
  const limit = Math.min(vh, dr.top);
  const img = document.querySelector('#en-pic-img');
  const ir = img ? img.getBoundingClientRect() : null;
  const choices = [...document.querySelectorAll('#en-choices .en-pic-choice')].map(e => e.getBoundingClientRect());
  const prompt = document.querySelector('#en-prompt');
  const pr = prompt ? prompt.getBoundingClientRect() : null;
  const stage = document.querySelector('#en-frame');
  const sr = stage ? stage.getBoundingClientRect() : null;
  const buttons = [];
  for (const e of document.querySelectorAll('#en-choices .en-pic-choice, #en-play-word, #en-play-slow, #en-btn-quit')) {
    const r = e.getBoundingClientRect();
    buttons.push({ id: e.id || e.className, w: Math.round(r.width), h: Math.round(r.height) });
  }
  return {
    vh, dockTop: Math.round(dr.top), limit: Math.round(limit),
    img: ir ? {top: Math.round(ir.top), bottom: Math.round(ir.bottom), w: Math.round(ir.width), h: Math.round(ir.height),
               nw: img.naturalWidth, nh: img.naturalHeight, complete: img.complete,
               src: (img.getAttribute('src') || '').slice(0, 30)} : null,
    prompt: pr ? {top: Math.round(pr.top), bottom: Math.round(pr.bottom)} : null,
    stage: sr ? {top: Math.round(sr.top), bottom: Math.round(sr.bottom)} : null,
    choices: choices.map(r => ({top: Math.round(r.top), bottom: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height)})),
    buttons,
    scrollY: window.scrollY,
  };
}"""


def ox_ok(page, tag):
    o = page.evaluate(OVERFLOW_JS)
    ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
    check('%s no horizontal overflow' % tag, ok, o)
    return o


def solve_to_audio_question(page, max_steps=6):
    """첫 문제가 오디오 스프라이트가 없는 단어일 수 있어, 오디오 있는 문제까지 정답으로 넘겨 본다."""
    for _ in range(max_steps):
        q = page.evaluate("(() => { const s = CWQ_TEST.state(); const r = s.enRound; if (!r) return null; const q = r.qs[r.i]; return {word:q.word, stage:q.stage}; })()")
        if not q:
            return None
        if q.get('stage'):
            return q
        page.evaluate("""() => {
          const s = CWQ_TEST.state(), r = s.enRound, q = r.qs[r.i];
          const btns = [...document.querySelectorAll('#en-choices .en-pic-choice')];
          for (const b of btns) { if (b.textContent === q.word) { b.click(); break; } }
          const nb = document.getElementById('btn-next');
          if (nb) nb.click();
        }""")
        page.wait_for_timeout(120)
    return None


def run_vp(browser, vw, vh):
    vp = '%dx%d' % (vw, vh)
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(URL)
    page.wait_for_timeout(300)

    # 1) hub → English home
    page.click('.subject-card[data-subject="en"]')
    page.wait_for_timeout(150)
    check('%s en-home visible · 4 learning cards (pic/gpc/sent/hw)' % vp,
          page.is_visible('#en-home') and page.locator('#en-modes [data-en-learn]').count() == 4
          and page.locator('#en-modes [data-en-learn]').evaluate_all('els => els.map(e => e.getAttribute("data-en-learn"))') == ['pic', 'gpc', 'sent', 'hw'],
          page.locator('#en-modes [data-en-learn]').count())
    pic_txt = page.locator('#en-learn-pic').inner_text()
    check('%s pic card shows 그림 낱말 퀴즈 + 300단어' % vp, '그림 낱말 퀴즈' in pic_txt and '300단어' in pic_txt, pic_txt[:80])
    ox_ok(page, vp + ' en-home')
    page.screenshot(path=os.path.join(SHOTS, '%s-01-en-home.png' % vw))

    # 2) Level 3
    page.click('#en-learn-pic')
    page.wait_for_timeout(150)
    check('%s pic Level 3 visible: back ← 영어 홈 · crumb · 6 band chips · 3 tiers · reco badge · topic info' % vp,
          page.is_visible('#path-level') and page.locator('#path-back').inner_text().strip() == '← 영어 홈'
          and page.locator('#path-level [data-path-band]').count() == 6
          and page.locator('#path-level [data-path-tier]').count() == 3
          and page.locator('#path-level .is-reco [data-testid="reco-badge"]').count() == 1
          and page.locator('#path-pic-info').count() == 1,
          page.locator('#path-title').inner_text())
    ox_ok(page, vp + ' pic-level3')
    page.screenshot(path=os.path.join(SHOTS, '%s-02-pic-level3.png' % vw), full_page=False)

    # 3) solve each tier: real play screen
    for tier in ('easy', 'mid', 'hard'):
        page.click('#en-learn-pic') if page.is_visible('#en-home') else None
        if not page.is_visible('#path-level'):
            # go back to Level 3 (quit returns to English home after each round)
            page.click('#en-learn-pic')
            page.wait_for_timeout(120)
        page.click('#path-level [data-path-tier="%s"]' % tier)
        page.wait_for_timeout(260)
        check('%s %s play started (en-play visible, 4 pic choices)' % (vp, tier),
              page.is_visible('#en-play') and page.locator('#en-choices .en-pic-choice').count() == 4,
              page.locator('#en-choices .en-pic-choice').count())
        # 首次页面布局测量(첫 문제 그대로)
        fs = page.evaluate(FIRST_SCREEN_JS)
        img_ok = bool(fs['img']) and fs['img']['complete'] and fs['img']['nw'] > 0 and fs['img']['nh'] > 0 and fs['img']['src'].startswith('data:image/webp')
        check('%s %s image decoded (data:image/webp, natural %dx%d)' % (vp, tier, fs['img']['nw'] if fs['img'] else 0, fs['img']['nh'] if fs['img'] else 0),
              img_ok, fs['img'])
        in_first = (fs['img'] is not None and fs['img']['top'] >= 0 and fs['img']['bottom'] <= fs['limit']
                    and all(c['top'] >= 0 and c['bottom'] <= fs['limit'] for c in fs['choices']))
        check('%s %s first screen (no scroll): image + 4 choices within viewport above dock (limit %dpx)' % (vp, tier, fs['limit']),
              in_first, {'img': fs['img'], 'choices': fs['choices'], 'limit': fs['limit'], 'scrollY': fs['scrollY']})
        check('%s %s no page scroll needed (scrollY=0)' % (vp, tier), fs['scrollY'] == 0, fs['scrollY'])
        small = [b for b in fs['buttons'] if b['h'] < 44 or b['w'] < 44]
        check('%s %s touch targets (choices/다시 듣기/느리게/그만두기) all ≥44px' % (vp, tier), len(fs['buttons']) >= 5 and not small, small)
        ox_ok(page, '%s %s play' % (vp, tier))
        # 오디오 있는 문제로 넘겨 스크린샷 (버튼 확인용)
        solve_to_audio_question(page)
        page.wait_for_timeout(200)
        fs2 = page.evaluate(FIRST_SCREEN_JS)
        check('%s %s audio question still fits first screen with 다시 듣기/느리게 buttons' % (vp, tier),
              bool(fs2['img']) and fs2['img']['complete'] and fs2['img']['nw'] > 0
              and all(c['bottom'] <= fs2['limit'] for c in fs2['choices'])
              and page.locator('#en-play-word').count() == 1 and page.locator('#en-play-slow').count() == 1
              and page.locator('#en-play-word').bounding_box()['height'] >= 44,
              {'img': fs2['img'], 'choices': fs2['choices'], 'limit': fs2['limit']})
        page.screenshot(path=os.path.join(SHOTS, '%d-03-pic-play-%s.png' % (vw, tier)))
        # 정답 하나 눌러 피드백 화면 확인(오답 누설 없음 확인은 정적 테스트에서)
        page.locator('#en-choices .en-pic-choice').first.click()
        page.wait_for_timeout(200)
        check('%s %s feedback appears after choosing' % (vp, tier), page.locator('#en-feedback.show').count() == 1)
        ox_ok(page, '%s %s feedback' % (vp, tier))
        page.click('#en-btn-quit')
        page.wait_for_timeout(120)
        check('%s %s quit returns to en-home' % (vp, tier), page.is_visible('#en-home'))

    check('%s console errors 0 (%s)' % (vp, len(errs)), not errs, errs[:4])
    ctx.close()


def main():
    os.makedirs(SHOTS, exist_ok=True)
    env_lib = '/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu'
    if not os.environ.get('LD_LIBRARY_PATH'):
        os.environ['LD_LIBRARY_PATH'] = env_lib
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=EXE, headless=True, args=['--no-sandbox'])
        for vw, vh in VIEWPORTS:
            print('\n=== %dx%d ===' % (vw, vh))
            run_vp(browser, vw, vh)
        browser.close()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if FAIL:
        for n, d in FAIL:
            print('  -', n, str(d)[:300])
        sys.exit(1)
    print('ALL PLAYWRIGHT EN-PIC300 CHECKS PASSED')
    print('shots:', ', '.join(sorted(os.listdir(SHOTS))))


if __name__ == '__main__':
    main()
