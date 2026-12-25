# -*- coding: utf-8 -*-
"""릴리스 검증 — Playwright headless Chromium 으로 360×640 · 390×720 · 412×780 에서
허브 · 국어(맞춤법/받아쓰기/읽기/어휘) · 수학 · 영어(단어/문장) · 도감(이미지 451장) ·
기록(보호자 확인 7×8=56 · 주간 리포트 · 백업 내려받기/복사/불러오기) · 오디오 스프라이트 재생 ·
악성 저장값(XSS) 안전성을 모두 확인한다.

실행:
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu \
  python3 mini-apps/clay-word-quiz-tools/verify_playwright.py [--html file:///...] [--json out.json]
"""
import argparse
import json
import os
import sys
import tempfile

from playwright.sync_api import sync_playwright

EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
DEFAULT_HTML = 'file:///workspace/mini-apps/clay-word-quiz/index.html'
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
  for (const sel of ['#screen-home','#screen-play','#screen-result','#ma-play','#en-play','#ko-play','#ko-levels','#ko-readlist','#view-dex','#view-records','#view-review']) {
    const el = document.querySelector(sel);
    if (!el || el.hidden) continue;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > innerWidth + 0.5) bad.push([sel, Math.round(r.right)]);
  }
  return { vw: innerWidth, docOx: de.scrollWidth - innerWidth, bodyOx: b.scrollWidth - innerWidth,
           scrollOx: sc ? sc.scrollWidth - innerWidth : 0, bad };
}"""


def ox_ok(page, tag, res):
    o = page.evaluate(OVERFLOW_JS)
    ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
    check('%s: no horizontal overflow' % tag, ok, o)
    return o


def run_vp(browser, vw, vh, tmpdir, base_url):
    vp = '%dx%d' % (vw, vh)
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True,
                              device_scale_factor=2)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    page.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' else None)
    page.goto(base_url)
    page.wait_for_timeout(250)

    # 0) 첫 로드: 저장소 쓰기 없음
    nkeys = page.evaluate('localStorage.length')
    check('%s boot writes nothing to localStorage' % vp, nkeys == 0, nkeys)
    ox_ok(page, vp + ' hub', None)

    # 1) 국어 — 맞춤법 퀴즈 (난이도 화면 → easy → 문제 → 피드백 → 다음)
    page.click('.subject-card[data-subject="ko"]')
    check('%s ko home visible' % vp, page.is_visible('#ko-home'))
    check('%s 5 activity cards' % vp, page.locator('#ko-modes [data-ko-mode]').count() == 5)
    ox_ok(page, vp + ' ko-home', None)
    page.click('[data-ko-mode="quiz"]')
    check('%s ko-levels visible' % vp, page.is_visible('#ko-levels'))
    page.click('#level-grid .level-card[data-level="easy"]')
    check('%s ko play started' % vp, page.is_visible('#screen-play'))
    check('%s ko play has 2+ choices' % vp, page.locator('#choices .choice').count() >= 2,
          page.locator('#choices .choice').count())
    ox_ok(page, vp + ' ko-play', None)
    page.locator('#choices .choice').first.click()
    check('%s ko feedback shown' % vp, page.locator('#feedback.show').count() == 1)
    check('%s next bar visible with btn-next' % vp, page.is_visible('#next-bar') and page.is_visible('#btn-next'))
    ox_ok(page, vp + ' ko-feedback', None)
    page.click('#btn-next')
    check('%s ko advanced to 2 / 10' % vp, page.locator('#play-count').inner_text().strip() == '2 / 10',
          page.locator('#play-count').inner_text())
    page.click('#btn-quit')
    page.click('.subject-back') if page.locator('.subject-back').count() else None
    page.wait_for_timeout(100)
    if not page.is_visible('#hub-home'):
        page.click('.dock-btn[data-tab="today"]')
        page.evaluate("document.querySelector('#ko-back') && document.querySelector('#ko-back').click()")
    check('%s back to hub after ko quiz quit' % vp, page.is_visible('#hub-home'))

    # 2) 국어 — 자모 받아쓰기: 첫 낱말 조립 완료까지
    page.click('.subject-card[data-subject="ko"]')
    page.click('[data-ko-mode="dict"]')
    page.wait_for_timeout(150)
    check('%s dict play has 3 tile rows' % vp, page.locator('#ko-dict-tray .ko-tile-row').count() == 3,
          page.locator('#ko-dict-tray .ko-tile-row').count())
    ox_ok(page, vp + ' ko-dict', None)
    solved = page.evaluate(r"""() => {
      const ko = CWQ_TEST.ko; const st = () => CWQ_TEST.state();
      let guard = 0;
      while (guard++ < 60) {
        const it = st().koRound && st().koRound.qs[st().koRound.i];
        if (!it) break;
        const d = it.dict;
        if (d.solved) break;
        const sy = d.syls[d.active], b = d.built[d.active];
        const pos = b.cho === null ? 'cho' : (b.jung === null ? 'jung' : 'jong');
        const want = pos === 'cho' ? ko.CHO[sy.cho] : (pos === 'jung' ? ko.JUNG[sy.jung] : ko.JONG[sy.jong]);
        const btns = document.querySelectorAll('#ko-dict-tray .ko-tile[data-pos="' + pos + '"]');
        let hit = false;
        for (const bt of btns) if (bt.getAttribute('data-val') === want) { bt.click(); hit = true; break; }
        if (!hit) return 'no-tile:' + pos;
      }
      const it = st().koRound && st().koRound.qs[st().koRound.i];
      return it && it.dict.solved ? 'solved' : 'not-solved';
    }""")
    check('%s dict word assembled via tiles' % vp, solved == 'solved', solved)
    check('%s dict feedback appears after solve' % vp, page.locator('#ko-feedback.show').count() == 1)
    ox_ok(page, vp + ' ko-dict-solved', None)
    page.click('#ko-btn-quit')
    page.wait_for_timeout(100)
    page.click('.subject-back') if page.locator('.subject-back').count() else None
    page.wait_for_timeout(100)

    # 3) 국어 — 읽기: 목록 40편 → r01 열기 → 듣기 → 읽었어요! → 문제 답 → 피드백
    if not page.is_visible('#ko-home'):
        page.click('.dock-btn[data-tab="today"]')
        page.evaluate("document.querySelector('#ko-back') && document.querySelector('#ko-back').click()")
        page.click('.subject-card[data-subject="ko"]')
    page.click('[data-ko-mode="read"]')
    page.wait_for_timeout(120)
    check('%s read list 40 cards' % vp, page.locator('#ko-readlist .ko-read-card').count() == 40,
          page.locator('#ko-readlist .ko-read-card').count())
    ox_ok(page, vp + ' ko-readlist', None)
    page.click('#ko-readlist .ko-read-card[data-rid="r01"]')
    page.wait_for_timeout(120)
    check('%s read r01 opened' % vp, page.is_visible('#ko-play') and page.locator('#ko-stage .ko-read-title').count() == 1)
    ox_ok(page, vp + ' ko-read', None)
    page.click('#ko-read-play')
    page.wait_for_timeout(200)
    kplay = page.evaluate("""() => { const a = document.getElementById('ko-audio'); return { src: a.getAttribute('src'), t: a.currentTime, paused: a.paused }; }""")
    check('%s read audio sprite src=ko-sprite-read.mp3 and seeks into clip' % vp,
          kplay['src'] == 'ko-sprite-read.mp3' and kplay['t'] > 0.05, kplay)
    page.click('#ko-read-done')
    page.wait_for_timeout(100)
    check('%s read comprehension phase has 3 choices' % vp, page.locator('#ko-choices .ko-choice').count() == 3)
    page.locator('#ko-choices .ko-choice').first.click()
    check('%s read answer feedback shown' % vp, page.locator('#ko-feedback.show').count() == 1)
    page.click('#ko-btn-quit')
    page.wait_for_timeout(100)
    page.click('.subject-back') if page.locator('.subject-back').count() else None
    page.wait_for_timeout(100)

    # 4) 국어 — 어휘 관계
    if not page.is_visible('#ko-home'):
        page.click('.dock-btn[data-tab="today"]')
        page.evaluate("document.querySelector('#ko-back') && document.querySelector('#ko-back').click()")
        page.click('.subject-card[data-subject="ko"]')
    page.click('[data-ko-mode="vocab"]')
    page.wait_for_timeout(120)
    check('%s vocab play has 3 choices' % vp, page.locator('#ko-choices .ko-choice').count() == 3,
          page.locator('#ko-choices .ko-choice').count())
    ox_ok(page, vp + ' ko-vocab', None)
    page.locator('#ko-choices .ko-choice').first.click()
    check('%s vocab feedback shown' % vp, page.locator('#ko-feedback.show').count() == 1)
    page.click('#ko-btn-quit')
    page.wait_for_timeout(100)
    page.click('.subject-back') if page.locator('.subject-back').count() else None
    page.wait_for_timeout(100)

    # 5) 수학 — 단원 하나 풀이
    page.click('.dock-btn[data-tab="today"]')
    if not page.is_visible('#hub-home'):
        page.evaluate("document.querySelector('#ko-back') && document.querySelector('#ko-back').click()")
    page.click('.subject-card[data-subject="ma"]')
    check('%s math home with 26 units' % vp, page.is_visible('#ma-home') and page.locator('#ma-units [data-ma-unit]').count() == 26,
          page.locator('#ma-units [data-ma-unit]').count())
    ox_ok(page, vp + ' ma-home', None)
    page.locator('#ma-units [data-ma-unit]').first.click()
    page.wait_for_timeout(150)
    check('%s math play has 3+ choices and svg manip' % vp, page.is_visible('#ma-play') and
          page.locator('#ma-choices .ma-choice').count() >= 3, page.locator('#ma-choices .ma-choice').count())
    check('%s math manip svg rendered' % vp, page.locator('#ma-stage svg').count() == 1)
    ox_ok(page, vp + ' ma-play', None)
    page.locator('#ma-choices .ma-choice').first.click()
    check('%s math feedback shown' % vp, page.locator('#ma-feedback.show').count() == 1)
    page.click('#btn-next')
    check('%s math advanced to 2 /' % vp, page.locator('#ma-play-count').inner_text().strip().startswith('2 /'),
          page.locator('#ma-play-count').inner_text())
    page.click('#ma-btn-quit')
    page.wait_for_timeout(100)
    if page.locator('#ma-back').count(): page.click('#ma-back')
    page.wait_for_timeout(100)

    # 6) 영어 — E1 단어 (스프라이트 재생 포함)
    page.click('.dock-btn[data-tab="today"]')
    if not page.is_visible('#hub-home'):
        page.evaluate("document.querySelector('#ma-back') && document.querySelector('#ma-back').click()")
    page.click('.subject-card[data-subject="en"]')
    page.wait_for_timeout(150)
    check('%s en home visible with stage cards' % vp, page.is_visible('#en-home') and
          page.locator('#en-stages [data-en-stage]').count() >= 7, page.locator('#en-stages [data-en-stage]').count())
    ox_ok(page, vp + ' en-home', None)
    page.click('#en-stages [data-en-stage="E1"]')
    page.wait_for_timeout(100)
    page.click('#en-start')
    page.wait_for_timeout(250)
    check('%s en E1 word play started' % vp, page.is_visible('#en-play') and
          page.locator('#en-choices .en-choice').count() >= 2, page.locator('#en-choices .en-choice').count())
    ox_ok(page, vp + ' en-play', None)
    page.click('#en-play-word')
    page.wait_for_timeout(250)
    enplay = page.evaluate("""() => { const p = CWQ_TEST.enLastPlay(); const a = document.getElementById('en-audio');
        return { ok: p && p.ok, t: p && p.start, src: a.getAttribute('src'), cur: a.currentTime, paused: a.paused, rate: p && p.rate }; }""")
    check('%s en sprite seek+play (en-sprite-e1.mp3, currentTime>0)' % vp,
          enplay['ok'] is True and enplay['src'] == 'en-sprite-e1.mp3' and enplay['cur'] > 0.05, enplay)
    page.locator('#en-choices .en-choice').first.click()
    page.wait_for_timeout(120)
    check('%s en feedback shown' % vp, page.locator('#en-feedback.show').count() == 1)
    ox_ok(page, vp + ' en-feedback', None)
    page.click('#btn-next')
    page.wait_for_timeout(150)
    check('%s en advanced to 2 /' % vp, page.locator('#en-play-count').inner_text().strip().startswith('2 /'),
          page.locator('#en-play-count').inner_text())
    page.click('#en-btn-quit')
    page.wait_for_timeout(120)
    if page.locator('#en-back').count(): page.click('#en-back')
    page.wait_for_timeout(120)

    # 7) 영어 — E2 문장 모드
    if not page.is_visible('#en-home'):
        page.click('.dock-btn[data-tab="today"]')
        page.click('.subject-card[data-subject="en"]')
        page.wait_for_timeout(120)
    page.click('#en-stages [data-en-stage="E2"]')
    page.wait_for_timeout(100)
    page.click('#en-start-sent')
    page.wait_for_timeout(250)
    check('%s en E2 sentence play started' % vp, page.is_visible('#en-play') and
          page.locator('#en-choices .en-choice').count() == 2)
    ox_ok(page, vp + ' en-sent', None)
    page.locator('#en-choices .en-choice').first.click()
    page.wait_for_timeout(100)
    check('%s en sentence feedback shown' % vp, page.locator('#en-feedback.show').count() == 1)
    page.click('#en-btn-quit')
    page.wait_for_timeout(120)
    if page.locator('#en-back').count(): page.click('#en-back')
    page.wait_for_timeout(120)
    page.click('.dock-btn[data-tab="today"]')
    if not page.is_visible('#hub-home'):
        page.evaluate("document.querySelector('#en-back') && document.querySelector('#en-back').click()")

    # 8) 도감 — 이미지 451장 로드 (120 → 더 보기 반복)
    page.click('.dock-btn[data-tab="dex"]')
    page.wait_for_timeout(300)
    n_tiles0 = page.locator('#view-dex .dex-tile').count()
    check('%s dex first page 120 tiles' % vp, n_tiles0 == 120, n_tiles0)
    for _ in range(10):
        if not page.is_visible('#dex-more'):
            break
        page.click('#dex-more')
        page.wait_for_timeout(80)
    page.wait_for_timeout(600)
    imgstat = page.evaluate(r"""() => {
      const tiles = [...document.querySelectorAll('#view-dex .dex-tile')];
      const imgs = [...document.querySelectorAll('#view-dex img')];
      const bad = imgs.filter(i => !i.complete || i.naturalWidth === 0).length;
      return { tiles: tiles.length, imgs: imgs.length, bad };
    }""")
    check('%s dex shows all 1000 tiles with 451 loaded images, 0 broken' % vp,
          imgstat['tiles'] == 1000 and imgstat['imgs'] == 451 and imgstat['bad'] == 0, imgstat)
    ox_ok(page, vp + ' dex', None)

    # 9) 기록 — 보호자 확인 7×8=56 → 주간 리포트 · 백업 내려받기/복사/불러오기
    page.click('.dock-btn[data-tab="records"]')
    page.wait_for_timeout(150)
    check('%s parent gate shown' % vp, page.is_visible('#d-gate'))
    ox_ok(page, vp + ' records-gate', None)
    page.click('[data-d-gate="56"]')
    page.wait_for_timeout(200)
    check('%s parent dashboard open after 7x8=56' % vp, page.is_visible('#d-parent') and page.is_visible('#d-weekly'))
    check('%s weekly report heading present' % vp, '지난 7일 통합 리포트' in page.locator('#d-weekly').inner_text())
    ox_ok(page, vp + ' records-dashboard', None)
    page.click('[data-d-backup-dl]')
    page.wait_for_timeout(150)
    le = page.evaluate('CWQ_TEST.d.ui().lastExport && CWQ_TEST.d.ui().lastExport.name')
    check('%s backup download prepared (mallang-backup-*.json)' % vp, isinstance(le, str) and le.startswith('mallang-backup-') and le.endswith('.json'), le)
    page.click('[data-d-backup-copy]')
    page.wait_for_timeout(100)
    check('%s backup JSON copy box shown' % vp, page.locator('#d-backup-text').count() == 1)
    # 불러오기(병합): 현재 백업 JSON + 새 키 하나
    bj = page.evaluate('JSON.parse(CWQ_TEST.d.buildBackupJson())')
    bj['keys']['cwq_best_easy'] = json.dumps({'score': 9, 'total': 10, 'pct': 90})
    fp = os.path.join(tmpdir, 'backup_%s.json' % vp)
    json.dump(bj, open(fp, 'w', encoding='utf-8'), ensure_ascii=False)
    page.set_input_files('#d-backup-file', fp)
    page.wait_for_timeout(200)
    check('%s backup import preview shown' % vp, page.is_visible('#d-import-preview'))
    page.click('[data-d-import-mode="merge"]')
    page.wait_for_timeout(100)
    page.click('[data-d-import-apply]')
    page.wait_for_timeout(200)
    got = page.evaluate("localStorage.getItem('cwq_best_easy')")
    check('%s backup merge import applied new key' % vp, got is not None and json.loads(got).get('score') == 9, got)
    ox_ok(page, vp + ' records-after-import', None)

    # 10) 저장값 XSS 안전성 — 악성 문자열을 넣고 화면을 모두 그려 본다
    page.evaluate(r"""() => {
      window.__xss = 0;
      const pay = '<img src=x onerror="window.__xss=1">';
      const pay2 = '<svg onload="window.__xss=2">';
      localStorage.setItem('cwq_history_1700000000000', JSON.stringify({ mode: 'en-word', sub: 'en', stage: pay, score: 1, total: 2, t: 1700000000000 }));
      localStorage.setItem('cwq_ko_vocab', JSON.stringify({ rounds: 1, answered: 5, correct: 2, byRel: { [pay]: { a: 5, c: 2 } } }));
      localStorage.setItem('cwen_stats', JSON.stringify({ rounds: 1, answered: 2, correct: 1, bySkill: { [pay]: { a: 2, c: 1 } } }));
      localStorage.setItem('cwen_best_' + pay, JSON.stringify({ score: 1, total: 2, pct: 50 }));
      localStorage.setItem('cwq_children', JSON.stringify({ v: 1, active: 'c1', list: [ { id: 'c1', name: pay2, emoji: pay2 } ] }));
      localStorage.setItem('cwq_read_stats', JSON.stringify({ reads: 1, answered: 1, correct: 1, byLevel: { [pay]: { a: 1, c: 1 } } }));
    }""")
    page.reload()
    page.wait_for_timeout(300)
    page.click('.dock-btn[data-tab="records"]')
    page.wait_for_timeout(150)
    if page.is_visible('#d-gate'):
        page.click('[data-d-gate="56"]')
        page.wait_for_timeout(200)
    page.click('.dock-btn[data-tab="dex"]')
    page.wait_for_timeout(150)
    page.click('.dock-btn[data-tab="review"]')
    page.wait_for_timeout(150)
    page.click('.dock-btn[data-tab="today"]')
    page.wait_for_timeout(150)
    xss = page.evaluate('window.__xss')
    injected = page.evaluate("document.querySelectorAll('img[src=\"x\"], svg[onload]').length")
    check('%s malicious stored strings never execute (XSS-safe)' % vp, (xss is None or xss == 0) and injected == 0,
          {'xss': xss, 'injected': injected})

    check('%s zero console/page errors' % vp, len(errs) == 0, errs[:5])
    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--html', default=DEFAULT_HTML)
    ap.add_argument('--json', default='/workspace/lcb_tmp/verify_playwright.json')
    args = ap.parse_args()
    tmpdir = tempfile.mkdtemp(prefix='verify_pw_')
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        for vw, vh in VIEWPORTS:
            print('\n=== VIEWPORT %dx%d ===' % (vw, vh))
            run_vp(b, vw, vh, tmpdir, args.html)
        b.close()
    print('\n============================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if FAIL:
        print('FAILURES:')
        for n, d in FAIL:
            print(' -', n, str(d)[:300])
    out = {'passed': len(PASS), 'failed': len(FAIL), 'failures': FAIL}
    json.dump(out, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
