# -*- coding: utf-8 -*-
"""Phase D 모바일 배치 검증 (Playwright headless Chromium)
360x640 / 390x720 / 412x780 에서 기록 탭의 보호자 확인 · 주간 대시보드 · 아이 프로필 · 백업 컨트롤의
가로 넘침(0px) · 터치 크기(≥44px) · 버튼/입력 폭을 잰다.

실행: python3 measure_d.py [<file:///.../index.html>] [<out.json>] [<shots_dir>]
"""
import json
import os
import sys
import tempfile

from playwright.sync_api import sync_playwright

EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
HTML = sys.argv[1] if len(sys.argv) > 1 else 'file:///workspace/mini-apps/clay-word-quiz/index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/workspace/.browser-tmp/d_layout.json'
SHOTS = sys.argv[3] if len(sys.argv) > 3 else '/workspace/.browser-tmp/shots_d'
TOOLS = '/workspace/mini-apps/clay-word-quiz-tools'

VIEWPORTS = [(360, 640), (390, 720), (412, 780)]
PINNED = 1797843600000
FIX45 = json.load(open(os.path.join(TOOLS, 'state_before_phase_d_values.json'), encoding='utf-8'))


def day_ms(day, h, mi=0):
    # KST(로컬 TZ) 기준 2026-12-<day> HH:MM
    import time
    return int(time.mktime((2026, 12, day, h, mi, 0, 0, 0, -1)) * 1000)


def build_seed():
    seed = {k: v for k, v in FIX45.items() if not k.startswith('cwq_history_')}
    hist = [
        (day_ms(21, 9), {'mode': 'level', 'level': 'easy', 'score': 7, 'total': 10, 't': day_ms(21, 9)}),
        (day_ms(21, 10), {'mode': 'ko-dict', 'sub': 'ko', 'score': 9, 'total': 10, 't': day_ms(21, 10)}),
        (day_ms(21, 11), {'mode': 'en-word', 'sub': 'en', 'stage': 'E2', 'score': 8, 'total': 10, 't': day_ms(21, 11)}),
        (day_ms(20, 10), {'mode': 'ma-unit', 'sub': 'ma', 'unit': 'm_add2_carry', 'score': 5, 'total': 8, 't': day_ms(20, 10)}),
        (day_ms(18, 10), {'mode': 'ko-vocab', 'sub': 'ko', 'score': 6, 'total': 10, 't': day_ms(18, 10)}),
    ]
    for ts, obj in hist:
        seed['cwq_history_%d' % ts] = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    seed['cwq_stats'] = json.dumps({'rounds': 8, 'answered': 59, 'correct': 51,
                                    'byCat': {'vowel': {'a': 5, 'c': 2}, 'morph': {'a': 4, 'c': 3}}}, separators=(',', ':'))
    seed['cwq_ko_dict'] = json.dumps({'rounds': 1, 'answered': 5, 'correct': 4}, separators=(',', ':'))
    seed['cwq_ko_vocab'] = json.dumps({'rounds': 1, 'answered': 5, 'correct': 3,
                                       'byRel': {'antonym': {'a': 3, 'c': 1}, 'synonym': {'a': 2, 'c': 2}}}, separators=(',', ':'))
    seed['cwq_read_stats'] = json.dumps({'reads': 2, 'answered': 2, 'correct': 1,
                                         'byLevel': {'L1': {'a': 1, 'c': 1}, 'L2': {'a': 1, 'c': 0}}}, separators=(',', ':'))
    seed['cwq_read_r01'] = json.dumps({'reads': 2, 'qOk': 1, 'qTotal': 1, 'last': day_ms(20, 12)}, separators=(',', ':'))
    seed['cwq_place_ko'] = json.dumps({'band': '보통', 'bandId': 'st2', 'label': '보통 · 초1', 'sub': '초1',
                                       'ts': day_ms(20, 9), 'correct': 7, 'total': 12,
                                       'perCat': {'spell': {'a': 4, 'c': 3}, 'vocab': {'a': 4, 'c': 2}, 'read': {'a': 4, 'c': 2}}},
                                      ensure_ascii=False, separators=(',', ':'))
    seed['cwen_stats'] = json.dumps({'rounds': 2, 'answered': 20, 'correct': 18,
                                     'bySkill': {'E2:e-o': {'a': 2, 'c': 0}, 'p-b': {'a': 3, 'c': 1}}}, separators=(',', ':'))
    seed['cwma_stats'] = json.dumps({'rounds': 1, 'answered': 8, 'correct': 5,
                                     'bySkill': {'add2_carry.ones': {'a': 4, 'c': 0}, 'add2_carry.to_hundred': {'a': 4, 'c': 2}},
                                     'byErr': {'forgot_carry': 2}}, separators=(',', ':'))
    for w in ('the', 'and'):
        seed['cwen_card_en:hw:' + w] = json.dumps({'box': 5, 'due': PINNED + 86400000, 'wrongCount': 0, 'okCount': 5,
                                                   'last': day_ms(20, 9), 'manual': False}, separators=(',', ':'))
    seed['cwq_streak'] = json.dumps({'count': 5, 'lastDate': '2026-12-21', 'best': 5}, separators=(',', ':'))
    seed['cwq_children'] = json.dumps({'v': 1, 'active': 'c1', 'list': [
        {'id': 'c1', 'name': '첫째', 'emoji': '🐥'}, {'id': 'c2', 'name': '둘째', 'emoji': '🐰'}]},
        ensure_ascii=False, separators=(',', ':'))
    seed['cwq_c2_stats'] = json.dumps({'rounds': 1, 'answered': 10, 'correct': 9}, separators=(',', ':'))
    return seed


SEED = build_seed()

BASE_JS = r"""() => {
  window.__R = function(el){
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { top: Math.round(r.top * 10) / 10, bottom: Math.round(r.bottom * 10) / 10, h: Math.round(r.height * 10) / 10,
             left: Math.round(r.left * 10) / 10, right: Math.round(r.right * 10) / 10, w: Math.round(r.width * 10) / 10 };
  };
  window.__base = function(){
    const dock = document.querySelector('.dock');
    const sc = document.scrollingElement;
    return {
      vw: innerWidth, vh: innerHeight, scrollH: sc.scrollHeight, scrollW: sc.scrollWidth,
      ox: sc.scrollWidth - innerWidth, bodyOx: document.body.scrollWidth - innerWidth,
      dockTop: dock ? Math.round(dock.getBoundingClientRect().top) : null,
      bodyClass: document.body.className
    };
  };
  window.__maxRight = function(sels){
    let mx = 0, bad = [];
    for (const s of sels){
      document.querySelectorAll(s).forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) return;
        if (r.right > mx) mx = r.right;
        if (r.right > innerWidth + 0.5 || r.left < -0.5) bad.push([s, Math.round(r.left), Math.round(r.right)]);
      });
    }
    return { maxRight: Math.round(mx * 10) / 10, bad };
  };
  window.__smallTargets = function(sels){
    let bad = [];
    for (const s of sels){
      document.querySelectorAll(s).forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width === 0 && r.height === 0) return;
        if (r.height < 43.5) bad.push([s, el.textContent.trim().slice(0, 12), Math.round(r.height * 10) / 10, Math.round(r.width)]);
      });
    }
    return bad;
  };
  window.__seedLS = function(seed){
    localStorage.clear();
    for (const k of Object.keys(seed)) localStorage.setItem(k, seed[k]);
    return Object.keys(seed).length;
  };
}"""

MEASURE_GATE = r"""() => {
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const opts = qa('#d-gate .d-gate-opt').map(__R);
  const gate = __R(q('#d-gate'));
  return Object.assign(b, {
    gate, opts, optCount: opts.length, gateText: q('#d-gate') ? q('#d-gate').innerText.replace(/\s+/g, ' ').trim() : '',
    maxRight: __maxRight(['#d-gate', '.d-gate-opt', '.d-gate-q', '.d-gate-info']),
    small: __smallTargets(['.d-gate-opt'])
  });
}"""

MEASURE_DASH = r"""() => {
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  const cards = qa('#d-parent .d-card').map(__R);
  const pills = qa('.d-kid-pill').map(__R);
  const weakRows = qa('.wd-weak-row').map(__R);
  const goBtns = qa('.wd-go').map(__R);
  const subs = qa('.wd-sub').map(__R);
  const days = qa('.wd-day').map(__R);
  const btns = qa('#d-backup .d-btn').map(__R);
  return Object.assign(b, {
    cards, pills, weakRows, goBtns, subs, days, btns,
    nPills: pills.length, nWeak: weakRows.length, nDays: days.length,
    header: __R(q('#view-records .page-head')),
    kids: __R(q('#d-kids')), weekly: __R(q('#d-weekly')), backup: __R(q('#d-backup')),
    maxRight: __maxRight(['#d-parent', '.d-card', '.d-kid-row', '.d-kid-pill', '.wd-stats', '.wd-days', '.wd-subs',
                          '.wd-weak-row', '.wd-go', '.wd-weak-desc', '.wd-prog-row', '.d-backup-actions', '.d-btn', '.d-msg']),
    small: __smallTargets(['.d-kid-pill', '.d-btn', '.wd-go', '.d-emoji-btn', '.d-gate-opt']),
    text: q('#d-weekly') ? q('#d-weekly').innerText.replace(/\s+/g, ' ').trim().slice(0, 260) : ''
  });
}"""

MEASURE_FORM = r"""() => {
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  return Object.assign(b, {
    form: __R(q('#d-kid-form')), input: __R(q('#d-kid-name')),
    emojis: qa('#d-kid-form .d-emoji-btn').map(__R),
    actions: qa('#d-kid-form .d-btn').map(__R),
    confirm: __R(q('#d-kid-del-confirm')),
    maxRight: __maxRight(['#d-kid-form', '.d-kid-form', '.d-input', '.d-emoji-row', '.d-emoji-btn', '.d-form-actions',
                          '.d-btn', '.d-confirm', '.d-confirm-q']),
    small: __smallTargets(['.d-emoji-btn', '.d-btn']),
    text: q('#d-kid-form') ? q('#d-kid-form').innerText.replace(/\s+/g, ' ').trim().slice(0, 160) : ''
  });
}"""

MEASURE_BACKUP = r"""() => {
  const q = s => document.querySelector(s); const qa = s => [...document.querySelectorAll(s)];
  const b = __base();
  return Object.assign(b, {
    backup: __R(q('#d-backup')), copyBox: __R(q('#d-copy-box')), textarea: __R(q('#d-backup-text')),
    file: __R(q('#d-backup-file')),
    preview: __R(q('#d-import-preview')), confirm: __R(q('#d-import-confirm')),
    importBtns: qa('#d-backup-import .d-btn').map(__R),
    maxRight: __maxRight(['#d-backup', '.d-copy-text', '.d-file', '.d-backup-import', '#d-import-preview',
                          '#d-import-confirm', '.d-confirm-q', '.d-form-actions', '.d-btn']),
    small: __smallTargets(['#d-backup .d-btn', '#d-backup-import .d-btn']),
    text: q('#d-backup') ? q('#d-backup').innerText.replace(/\s+/g, ' ').trim().slice(0, 260) : ''
  });
}"""

MEASURE_HUB = r"""() => {
  const q = s => document.querySelector(s);
  const b = __base();
  return Object.assign(b, {
    chip: __R(q('#d-child-chip')),
    chipText: q('#d-child-chip') ? q('#d-child-chip').innerText.replace(/\s+/g, ' ').trim() : '',
    hub: __R(q('#hub-greet')),
    maxRight: __maxRight(['#hub-greet', '#d-child-chip', '.hub-head', '.hub-title', '.band-row', '#subject-grid', '.subject-card']),
    small: __smallTargets(['#d-child-chip'])
  });
}"""


def shot(pg, name, vw, vh):
    if not SHOTS:
        return
    d = os.path.join(SHOTS, f'{vw}x{vh}')
    os.makedirs(d, exist_ok=True)
    pg.screenshot(path=os.path.join(d, name + '.png'), full_page=False)


def run_vp(browser, vw, vh, results, tmpfile):
    res = results.setdefault(f'{vw}x{vh}', {})
    errs = results.setdefault('errors', [])
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=1, accept_downloads=True)
    pg = ctx.new_page()
    try:
        pg.goto(HTML)
        pg.wait_for_timeout(250)
        pg.evaluate(BASE_JS)
        n = pg.evaluate('(seed) => window.__seedLS(seed)', SEED)
        res['seeded'] = n
        pg.reload()
        pg.wait_for_timeout(250)
        pg.evaluate(BASE_JS)

        # --- 허브 아이 칩 ---
        hub = pg.evaluate(MEASURE_HUB)
        res['hub'] = hub
        shot(pg, 'hub_chip', vw, vh)

        # --- 기록 탭 (잠금 상태) ---
        pg.click('.dock-btn[data-tab="records"]')
        pg.wait_for_timeout(220)
        gate = pg.evaluate(MEASURE_GATE)
        res['gate'] = gate
        shot(pg, 'records_gate', vw, vh)
        # 오답 → 안내 문구
        pg.click('[data-d-gate="54"]')
        pg.wait_for_timeout(150)
        res['gate_wrong'] = pg.evaluate(MEASURE_GATE)
        shot(pg, 'records_gate_wrong', vw, vh)

        # --- 정답 → 대시보드 ---
        pg.click('[data-d-gate="56"]')
        pg.wait_for_timeout(250)
        dash = pg.evaluate(MEASURE_DASH)
        res['dash'] = dash
        shot(pg, 'dashboard_top', vw, vh)
        pg.evaluate('() => window.scrollTo(0, 0)')

        # --- 아이 추가 폼 ---
        pg.click('[data-d-kid-add]')
        pg.wait_for_timeout(200)
        res['form_add'] = pg.evaluate(MEASURE_FORM)
        shot(pg, 'kid_add_form', vw, vh)
        pg.fill('#d-kid-name', '셋째')
        pg.click('[data-d-emoji="🐻"]')
        pg.wait_for_timeout(150)
        res['form_emoji'] = pg.evaluate(MEASURE_FORM)
        pg.click('[data-d-form-save]')
        pg.wait_for_timeout(300)
        res['after_add'] = pg.evaluate(MEASURE_DASH)
        shot(pg, 'after_add_child', vw, vh)

        # --- 이름 바꾸기 폼 → 취소 ---
        pg.click('[data-d-kid-edit]')
        pg.wait_for_timeout(180)
        res['form_edit'] = pg.evaluate(MEASURE_FORM)
        shot(pg, 'kid_edit_form', vw, vh)
        pg.click('#d-kid-form [data-d-form-cancel]')
        pg.wait_for_timeout(180)

        # --- 지우기 확인 UI (활성 아이가 c3 이므로 가능) → 취소 ---
        pg.click('[data-d-kid-del]')
        pg.wait_for_timeout(180)
        res['del_confirm'] = pg.evaluate(MEASURE_FORM)
        shot(pg, 'kid_delete_confirm', vw, vh)
        pg.click('#d-kid-del-confirm [data-d-form-cancel]')
        pg.wait_for_timeout(180)

        # --- 백업: 내려받기 (실제 Chromium Blob download) ---
        dl_info = None
        try:
            with pg.expect_download(timeout=5000) as dl:
                pg.click('[data-d-backup-dl]')
            d = dl.value
            dl_info = {'name': d.suggested_filename}
            path = os.path.join(os.path.dirname(tmpfile), 'dl_' + f'{vw}x{vh}.json')
            d.save_as(path)
            dl_info['bytes'] = os.path.getsize(path)
            with open(path, encoding='utf-8') as f:
                obj = json.load(f)
            dl_info['keys'] = len(obj.get('keys', {}))
        except Exception as e:
            dl_info = {'error': f'{type(e).__name__}: {e}'}
        res['download'] = dl_info
        pg.wait_for_timeout(150)

        # --- 백업: JSON 복사(대체 상자) ---
        pg.click('[data-d-backup-copy]')
        pg.wait_for_timeout(250)
        res['backup_copy'] = pg.evaluate(MEASURE_BACKUP)
        shot(pg, 'backup_copy', vw, vh)
        pg.click('[data-d-backup-copy]')

        # --- 백업 불러오기: 파일 선택 → 미리보기 → 확인 → 취소 ---
        with open(tmpfile, encoding='utf-8') as f:
            bk = json.load(f)
        bk['keys']['cwq_read_r09'] = json.dumps({'reads': 1, 'qOk': 0, 'qTotal': 0, 'last': PINNED}, separators=(',', ':'))
        upload = os.path.join(os.path.dirname(tmpfile), 'upload_preview.json')
        with open(upload, 'w', encoding='utf-8') as f:
            json.dump(bk, f, ensure_ascii=False)
        pg.set_input_files('#d-backup-file', upload)
        pg.wait_for_timeout(300)
        res['import_preview'] = pg.evaluate(MEASURE_BACKUP)
        shot(pg, 'import_preview', vw, vh)
        pg.click('#d-import-preview [data-d-import-mode="merge"]')
        pg.wait_for_timeout(220)
        res['import_confirm'] = pg.evaluate(MEASURE_BACKUP)
        shot(pg, 'import_confirm', vw, vh)
        pg.click('[data-d-import-cancel]')
        pg.wait_for_timeout(200)

        # --- 허브로 돌아가 칩 1탭 전환 ---
        pg.click('.dock-btn[data-tab="today"]')
        pg.wait_for_timeout(220)
        res['hub_after'] = pg.evaluate(MEASURE_HUB)
        shot(pg, 'hub_chip_after_add', vw, vh)
        pg.click('#d-child-chip')
        pg.wait_for_timeout(250)
        res['hub_cycled'] = pg.evaluate(MEASURE_HUB)
        shot(pg, 'hub_chip_cycled', vw, vh)
    except Exception as e:
        errs.append(f'{vw}x{vh}: {type(e).__name__}: {e}')
    finally:
        ctx.close()


def summarize(results):
    print('=== SUMMARY ===')
    for vp, m in results.items():
        if vp == 'errors':
            continue
        print('VIEWPORT', vp)
        g = m.get('gate', {})
        print('  gate      : ox=%s bodyOx=%s opts=%s maxRight=%s(<=%s) small=%s text=%r' % (
            g.get('ox'), g.get('bodyOx'), len(g.get('opts', [])), g.get('maxRight', {}).get('maxRight'), g.get('vw'),
            g.get('small'), g.get('gateText', '')[:60]))
        d = m.get('dash', {})
        print('  dashboard : ox=%s bodyOx=%s cards=%s pills=%s weak=%s days=%s maxRight=%s small=%s scrollH=%s' % (
            d.get('ox'), d.get('bodyOx'), len(d.get('cards', [])), d.get('nPills'), d.get('nWeak'), d.get('nDays'),
            d.get('maxRight', {}).get('maxRight'), d.get('small'), d.get('scrollH')))
        print('              text=%r' % d.get('text', '')[:110])
        f = m.get('form_add', {})
        print('  add form  : ox=%s input=%s emojiN=%s small=%s maxRight=%s' % (
            f.get('ox'), f.get('input'), len(f.get('emojis', [])), f.get('small'),
            f.get('maxRight', {}).get('maxRight')))
        a = m.get('after_add', {})
        print('  after add : ox=%s pills=%s texts=%s' % (a.get('ox'), a.get('nPills'), a.get('maxRight', {}).get('bad')))
        dc = m.get('del_confirm', {})
        print('  del conf  : ox=%s confirm=%s small=%s bad=%s' % (
            dc.get('ox'), bool(dc.get('confirm')), dc.get('small'), dc.get('maxRight', {}).get('bad')))
        bc = m.get('backup_copy', {})
        print('  backup    : ox=%s textarea=%s file=%s small=%s bad=%s' % (
            bc.get('ox'), bc.get('textarea'), bc.get('file'), bc.get('small'), bc.get('maxRight', {}).get('bad')))
        ip = m.get('import_preview', {})
        ic = m.get('import_confirm', {})
        print('  import    : preview ox=%s btns=%s | confirm ox=%s btns=%s small=%s bad=%s' % (
            ip.get('ox'), len(ip.get('importBtns', [])), ic.get('ox'), len(ic.get('importBtns', [])),
            (ip.get('small') or []) + (ic.get('small') or []),
            (ip.get('maxRight', {}) or {}).get('bad', []) + (ic.get('maxRight', {}) or {}).get('bad', [])))
        print('  download  :', m.get('download'))
        h = m.get('hub', {})
        print('  hub       : ox=%s chip=%s small=%s text=%r' % (h.get('ox'), bool(h.get('chip')), h.get('small'), h.get('chipText')))
        ha = m.get('hub_after', {})
        hc = m.get('hub_cycled', {})
        print('  hub cycle : after=%r → cycled=%r ox=%s/%s' % (ha.get('chipText'), hc.get('chipText'), ha.get('ox'), hc.get('ox')))
    print('ERRORS', results.get('errors'))


def main():
    tmpdir = tempfile.mkdtemp(prefix='d_measure_')
    tmpfile = os.path.join(tmpdir, 'backup.json')
    # 브라우저에서 실제로 내려받은 백업 파일을 다음 뷰포트 업로드에 쓰도록 비워 두고, 없으면 시드로 만든다.
    seed_backup = {
        'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1,
        'exportedAt': '2026-12-21T09:00:00.000Z', 'keys': dict(SEED)
    }
    json.dump(seed_backup, open(tmpfile, 'w', encoding='utf-8'), ensure_ascii=False)
    results = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=EXE, args=['--no-sandbox'])
        for vw, vh in VIEWPORTS:
            run_vp(b, vw, vh, results, tmpfile)
        b.close()
    json.dump(results, open(OUT, 'w'), ensure_ascii=False, indent=1)
    summarize(results)


if __name__ == '__main__':
    main()
