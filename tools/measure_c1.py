# -*- coding: utf-8 -*-
"""Phase C-1 모바일 배치 검증 (Playwright headless Chromium)
360x640 / 390x720 / 412x780 에서 국어 새 모드 4종 + 국어 홈 모드 카드의 가로 넘침(0px)과
첫 화면 위쪽 여유(gapToDock ≥ 0)를 잰다.

실행: python3 measure_c1.py <file:///.../index.html> <out.json> <shots_dir>
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
HTML = sys.argv[1] if len(sys.argv) > 1 else 'file:///workspace/mini-apps/clay-word-quiz/index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/workspace/.browser-tmp/c1_layout.json'
SHOTS = sys.argv[3] if len(sys.argv) > 3 else ''

VIEWPORTS = [(360, 640), (390, 720), (412, 780)]

BASE_JS = r"""() => {
  window.__R = function(el){
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { top: Math.round(r.top * 10) / 10, bottom: Math.round(r.bottom * 10) / 10, h: Math.round(r.height * 10) / 10,
             left: Math.round(r.left), right: Math.round(r.right), w: Math.round(r.width) };
  };
  window.__base = function(){
    const dock = document.querySelector('.dock');
    const nb = document.getElementById('next-bar');
    const sc = document.scrollingElement;
    return {
      vw: innerWidth, vh: innerHeight, scrollH: sc.scrollHeight, scrollW: sc.scrollWidth,
      ox: sc.scrollWidth - innerWidth,
      dockTop: dock ? Math.round(dock.getBoundingClientRect().top) : null,
      dockHidden: dock ? (dock.hidden || getComputedStyle(dock).display === 'none') : null,
      nextBar: (nb && !nb.hidden) ? window.__R(nb) : null,
      bodyClass: document.body.className
    };
  };
}"""

MEASURE_HOME = r"""() => {
  __BASE_JS__
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const cards = qa('#ko-modes [data-ko-mode]').map(__R);
  const lv = qa('#level-grid .level-card').map(__R);
  return Object.assign(b, { nCards: cards.length, cards,
    modesBox: __R(q('#ko-modes')), modesTitle: __R(q('.ko-modes-title')),
    firstCardTop: cards[0] ? cards[0].top : null, lastCardBottom: cards[cards.length - 1] ? cards[cards.length - 1].bottom : null,
    levelCards: lv.length, firstLevelTop: lv[0] ? lv[0].top : null,
    cardsText: qa('#ko-modes [data-ko-mode]').map(e => e.innerText.replace(/\s+/g, ' ').trim()) });
}"""

MEASURE_DICT = r"""() => {
  __BASE_JS__
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const st = window.CWQ_TEST.state().koRound.qs[window.CWQ_TEST.state().koRound.i];
  const tools = q('#ko-dict-tools') || q('.ko-dict-tools');
  const tray = q('#ko-dict-tray'); const boxes = q('#ko-dict-boxes');
  const choicesBox = q('#ko-choices');
  return Object.assign(b, {
    prompt: __R(q('#ko-prompt')), stage: __R(q('#ko-stage')), sent: __R(q('#ko-stage .ko-dict-sent')),
    audioRow: __R(q('#ko-audio-row')), noaudio: __R(q('#ko-stage .ko-dict-noaudio')),
    boxes: __R(boxes), tray: __R(tray), tools: __R(tools),
    choicesBox: __R(choicesBox),
    choicesBottom: choicesBox ? Math.round(choicesBox.getBoundingClientRect().bottom * 10) / 10 : null,
    gapToDock: (choicesBox && b.dockTop != null ? Math.round((b.dockTop - choicesBox.getBoundingClientRect().bottom) * 10) / 10 : null),
    trayRows: qa('#ko-dict-tray .ko-tile-row').length, tiles: qa('#ko-dict-tray .ko-tile').length,
    sylBoxes: qa('#ko-dict-boxes .ko-syl-box').length,
    audioBtn: __R(q('#ko-play-word')), slowBtn: __R(q('#ko-play-slow')),
    hasAudio: st.hasAudio, answer: st.q.answer, solved: st.dict.solved,
    feedback: __R(q('#ko-feedback')), fbClass: q('#ko-feedback') ? q('#ko-feedback').className : null
  });
}"""

MEASURE_VOCAB = r"""() => {
  __BASE_JS__
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const cb = q('#ko-choices');
  return Object.assign(b, {
    prompt: __R(q('#ko-prompt')), stage: __R(q('#ko-stage')), stem: __R(q('#ko-stage .ko-vocab-stem')),
    choices: qa('#ko-choices .ko-choice').map(__R),
    choicesBottom: cb ? Math.round(cb.getBoundingClientRect().bottom * 10) / 10 : null,
    gapToDock: (cb && b.dockTop != null ? Math.round((b.dockTop - cb.getBoundingClientRect().bottom) * 10) / 10 : null),
    feedback: __R(q('#ko-feedback')), fbClass: q('#ko-feedback') ? q('#ko-feedback').className : null
  });
}"""

MEASURE_READ_LIST = r"""() => {
  __BASE_JS__
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const cards = qa('#ko-readlist .ko-read-card').map(__R);
  return Object.assign(b, { nCards: cards.length, chips: qa('#ko-readlist [data-read-filter]').map(__R),
    summary: __R(q('.ko-readlist-sum')), firstCard: cards[0], secondCard: cards[1],
    chipsCount: qa('#ko-readlist [data-read-filter]').length,
    grid: __R(q('#ko-read-grid')) });
}"""

MEASURE_READ = r"""() => {
  __BASE_JS__
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const cb = q('#ko-choices');
  const done = q('#ko-read-done');
  return Object.assign(b, {
    prompt: __R(q('#ko-prompt')), stage: __R(q('#ko-stage')), article: __R(q('#ko-stage .ko-read-article')),
    sentences: qa('#ko-stage .ko-read-sent').length,
    audioRow: __R(q('#ko-read-audio-row')), doneBtn: __R(done),
    choices: qa('#ko-choices .ko-choice').map(__R),
    choicesBottom: cb ? Math.round(cb.getBoundingClientRect().bottom * 10) / 10 : null,
    gapToDock: (cb && b.dockTop != null ? Math.round((b.dockTop - cb.getBoundingClientRect().bottom) * 10) / 10 : null),
    doneGapToDock: (done && b.dockTop != null ? Math.round((b.dockTop - done.getBoundingClientRect().bottom) * 10) / 10 : null),
    feedback: __R(q('#ko-feedback')), fbClass: q('#ko-feedback') ? q('#ko-feedback').className : null
  });
}"""

MEASURE_RESULT = r"""() => {
  __BASE_JS__
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const card = q('#ko-result .ko-result-card') || q('#ko-result > *');
  return Object.assign(b, { card: __R(card),
    resultVisible: !document.getElementById('ko-result').hidden,
    text: document.getElementById('ko-result') ? document.getElementById('ko-result').innerText.replace(/\s+/g, ' ').slice(0, 120) : '' });
}"""

SOLVE_DICT_JS = r"""() => {
  const st = window.CWQ_TEST.state(); const ko = window.CWQ_TEST.ko;
  let guard = 0;
  while (guard++ < 90) {
    const it = st.koRound.qs[st.koRound.i]; const d = it.dict;
    if (d.solved) break;
    const sy = d.syls[d.active]; const b = d.built[d.active];
    const pos = b.cho === null ? 'cho' : (b.jung === null ? 'jung' : 'jong');
    const val = pos === 'cho' ? ko.CHO[sy.cho] : (pos === 'jung' ? ko.JUNG[sy.jung] : ko.JONG[sy.jong]);
    const btns = [...document.querySelectorAll('#ko-dict-tray .ko-tile[data-pos="' + pos + '"]')];
    const el = btns.find(x => x.getAttribute('data-val') === val);
    if (!el) throw new Error('tile missing ' + pos + ' ' + val);
    el.click();
  }
  return st.koRound.qs[st.koRound.i].dict.solved;
}"""

PICK_CHOICE_JS = r"""(wantRight) => {
  const st = window.CWQ_TEST.state(); const r = st.koRound;
  let ans;
  if (r.p) ans = r.p.question.answer;
  else { const it = r.qs[r.i]; ans = it.item ? it.item.answer : it.p.question.answer; }
  const btns = [...document.querySelectorAll('#ko-choices .ko-choice')];
  for (const b of btns) {
    const v = (b.querySelector('.ko-choice-word') || b).textContent.trim();
    if ((wantRight && v === ans) || (!wantRight && v !== ans)) { b.click(); return v; }
  }
  throw new Error('choice not found ' + ans);
}"""


for _n in ('MEASURE_HOME','MEASURE_DICT','MEASURE_VOCAB','MEASURE_READ_LIST','MEASURE_READ','MEASURE_RESULT'):
    globals()[_n] = globals()[_n].replace('  __BASE_JS__\n', '')


def shot(pg, name, vw, vh):
    if not SHOTS:
        return
    d = os.path.join(SHOTS, f'{vw}x{vh}')
    os.makedirs(d, exist_ok=True)
    pg.screenshot(path=os.path.join(d, name + '.png'), full_page=False)


def run_vp(b, vw, vh, results):
    res = results.setdefault(f'{vw}x{vh}', {})
    errs = results.setdefault('errors', [])
    ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=1)
    pg = ctx.new_page()
    try:
        pg.goto(HTML)
        pg.wait_for_timeout(300)
        pg.evaluate(BASE_JS)

        # ---- Korean home with mode cards ----
        pg.click('[data-subject="ko"]')
        pg.wait_for_timeout(200)
        home = pg.evaluate(MEASURE_HOME)
        shot(pg, 'home_ko', vw, vh)
        res['home'] = home

        # ---- Dictation ----
        pg.click('[data-ko-mode="dict"]')
        pg.wait_for_timeout(200)
        qs = []
        shot_done_nonaudio = False
        for qi in range(8):
            m = pg.evaluate(MEASURE_DICT)
            if qi == 0:
                shot(pg, 'dict_before_q0', vw, vh)
            if not m['hasAudio'] and not shot_done_nonaudio:
                shot(pg, 'dict_before_noaudio', vw, vh)
                shot_done_nonaudio = True
            ok = pg.evaluate(SOLVE_DICT_JS)
            pg.wait_for_timeout(120)
            ma = pg.evaluate(MEASURE_DICT)
            if qi == 0:
                shot(pg, 'dict_after_q0', vw, vh)
            qs.append({'before': m, 'after': ma, 'solved': ok})
            pg.click('#btn-next')
            pg.wait_for_timeout(150 if qi < 7 else 300)
        res['dict'] = {'questions': qs}
        res['dict']['result'] = pg.evaluate(MEASURE_RESULT)
        shot(pg, 'dict_result', vw, vh)

        # ---- Vocab ----
        pg.goto(HTML); pg.wait_for_timeout(300); pg.evaluate(BASE_JS)
        pg.click('[data-subject="ko"]'); pg.wait_for_timeout(150)
        pg.click('[data-ko-mode="vocab"]'); pg.wait_for_timeout(200)
        qs = []
        for qi in range(10):
            m = pg.evaluate(MEASURE_VOCAB)
            if qi == 0:
                shot(pg, 'vocab_before_q0', vw, vh)
            pg.evaluate(PICK_CHOICE_JS, True)
            pg.wait_for_timeout(120)
            ma = pg.evaluate(MEASURE_VOCAB)
            if qi == 0:
                shot(pg, 'vocab_after_q0', vw, vh)
            qs.append({'before': m, 'after': ma})
            pg.click('#btn-next')
            pg.wait_for_timeout(150 if qi < 9 else 300)
        res['vocab'] = {'questions': qs}
        res['vocab']['result'] = pg.evaluate(MEASURE_RESULT)
        shot(pg, 'vocab_result', vw, vh)

        # ---- Reading: list + r01 (L1) + r21 (L3) ----
        pg.goto(HTML); pg.wait_for_timeout(300); pg.evaluate(BASE_JS)
        pg.click('[data-subject="ko"]'); pg.wait_for_timeout(150)
        pg.click('[data-ko-mode="read"]'); pg.wait_for_timeout(200)
        lst = pg.evaluate(MEASURE_READ_LIST)
        shot(pg, 'read_list', vw, vh)
        pg.click('[data-rid="r01"]'); pg.wait_for_timeout(200)
        r1 = pg.evaluate(MEASURE_READ)
        shot(pg, 'read_r01_before', vw, vh)
        pg.click('#ko-read-done'); pg.wait_for_timeout(150)
        r1q = pg.evaluate(MEASURE_READ)
        shot(pg, 'read_r01_q', vw, vh)
        pg.evaluate(PICK_CHOICE_JS, True); pg.wait_for_timeout(150)
        r1a = pg.evaluate(MEASURE_READ)
        shot(pg, 'read_r01_after', vw, vh)
        pg.click('#ko-read-list'); pg.wait_for_timeout(150)
        pg.click('[data-read-filter="L3"]'); pg.wait_for_timeout(100)
        pg.click('[data-rid="r38"]'); pg.wait_for_timeout(200)
        r3 = pg.evaluate(MEASURE_READ)
        shot(pg, 'read_r38_before', vw, vh)
        res['read'] = {'list': lst, 'r01_before': r1, 'r01_q': r1q, 'r01_after': r1a, 'r38_before': r3}

        # ---- Diagnostic ----
        pg.goto(HTML); pg.wait_for_timeout(300); pg.evaluate(BASE_JS)
        pg.click('[data-subject="ko"]'); pg.wait_for_timeout(150)
        pg.click('[data-ko-mode="diag"]'); pg.wait_for_timeout(200)
        qs = []
        for qi in range(12):
            m = pg.evaluate(MEASURE_VOCAB)
            if qi == 0:
                shot(pg, 'diag_before_q0', vw, vh)
            pg.evaluate(PICK_CHOICE_JS, qi % 3 != 0)
            pg.wait_for_timeout(100)
            ma = pg.evaluate(MEASURE_VOCAB)
            if qi == 0:
                shot(pg, 'diag_after_q0', vw, vh)
            qs.append({'before': m, 'after': ma})
            pg.click('#btn-next')
            pg.wait_for_timeout(120 if qi < 11 else 300)
        res['diag'] = {'questions': qs}
        res['diag']['result'] = pg.evaluate(MEASURE_RESULT)
        shot(pg, 'diag_result', vw, vh)
    except Exception as e:
        errs.append(f'{vw}x{vh}: {type(e).__name__}: {e}')
    finally:
        ctx.close()


def summarize(results):
    print('=== SUMMARY ===')
    for vp, modes in results.items():
        if vp == 'errors':
            continue
        vw, vh = map(int, vp.split('x'))
        print('VIEWPORT', vp)
        h = modes.get('home', {})
        print('  home      : nCards=%s scrollW=%d ox=%d scrollH=%d cardsBottom=%s' % (
            h.get('nCards'), h.get('scrollW', 0), h.get('ox', 0), h.get('scrollH', 0), h.get('lastCardBottom')))
        d = modes.get('dict', {})
        qs = d.get('questions', [])
        if qs:
            print('  dict      : n=%d oxMax=%d toolsBottomMax=%.1f gapDockMin=%.1f scrollHMax=%d fbScrollH=%d audioRowMax=%.1f boxesHMax=%.1f' % (
                len(qs), max(q['before']['ox'] for q in qs),
                max(q['before']['choicesBottom'] for q in qs),
                min(q['before']['gapToDock'] for q in qs),
                max(q['before']['scrollH'] for q in qs),
                max(q['after']['scrollH'] for q in qs),
                max((q['before']['audioRow']['h'] if q['before']['audioRow'] else 0) for q in qs),
                max(q['before']['boxes']['h'] for q in qs)))
            print('              result ox=%s visible=%s' % (d.get('result', {}).get('ox'), d.get('result', {}).get('resultVisible')))
        v = modes.get('vocab', {})
        qs = v.get('questions', [])
        if qs:
            print('  vocab     : n=%d oxMax=%d choicesBottomMax=%.1f gapDockMin=%.1f scrollHMax=%d fbScrollHMax=%d' % (
                len(qs), max(q['before']['ox'] for q in qs),
                max(q['before']['choicesBottom'] for q in qs),
                min(q['before']['gapToDock'] for q in qs),
                max(q['before']['scrollH'] for q in qs),
                max(q['after']['scrollH'] for q in qs)))
        r = modes.get('read', {})
        if r:
            lb = r['list']
            print('  read list : nCards=%d ox=%d scrollH=%d' % (lb['nCards'], lb['ox'], lb['scrollH']))
            rb = r['r01_before']
            print('  read r01  : ox=%d scrollH=%d doneBottom=%s doneGapDock=%s sentences=%d articleH=%.1f' % (
                rb['ox'], rb['scrollH'], rb['doneBtn']['bottom'] if rb['doneBtn'] else None, rb['doneGapToDock'], rb['sentences'],
                rb['article']['h'] if rb['article'] else 0))
            ra = r['r01_after']
            print('  read r01q : ox=%d scrollH=%d gapDock(after)=%s fbClass=%s' % (
                r['r01_q']['ox'], r['r01_q']['scrollH'], ra['gapToDock'], ra['fbClass']))
            r3 = r['r38_before']
            print('  read r38  : ox=%d scrollH=%d doneGapDock=%s sentences=%d articleH=%.1f' % (
                r3['ox'], r3['scrollH'], r3['doneGapToDock'], r3['sentences'], r3['article']['h'] if r3['article'] else 0))
        g = modes.get('diag', {})
        qs = g.get('questions', [])
        if qs:
            print('  diag      : n=%d oxMax=%d gapDockMin=%.1f scrollHMax=%d' % (
                len(qs), max(q['before']['ox'] for q in qs),
                min(q['before']['gapToDock'] for q in qs),
                max(q['before']['scrollH'] for q in qs)))
    print('ERRORS', results.get('errors'))


def main():
    results = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE, args=['--no-sandbox'])
        for vw, vh in VIEWPORTS:
            run_vp(b, vw, vh, results)
        b.close()
    json.dump(results, open(OUT, 'w'), ensure_ascii=False, indent=1)
    summarize(results)


if __name__ == '__main__':
    main()
