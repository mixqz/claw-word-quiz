# -*- coding: utf-8 -*-
"""다자녀 진도율 저장 고도화 — Playwright headless Chromium 검증 (360×640 · 390×720 · 412×780).

로컬(index.html)과 라이브 GitHub Pages URL 둘 다 같은 시나리오로 검증한다.

확인 항목
  1. 52키 fixture 를 넣고 로드 → 쓰기 0(모든 키 바이트 동일 · 새 키 없음) · 통합 홈 헤더 프로필 칩 한 줄 · 터치 ≥44px · 가로 스크롤 0px
  2. 칩 1탭 → #profile-sheet 바텀시트 (아이 카드 · ＋ 아이 추가) · 시트 안 터치 ≥44px · 가로 스크롤 0px
  3. ＋ 아이 추가 → 이름 '바다' · 아바타 🐰 · 만 5세 → 생성·전환 → 홈 즉시 렌더(칩 🐰 바다 · 나이 알약 만 5세 · 추천 easy · cwq_children active c2)
  4. 아이 2로 놀이(그림자 맞추기) 한 판 실제 클릭 풀이 → 완료 1판 · 이어하기 놀이 복원 · cwq_c2_history_* 저장 · c1 52키 불변
  5. 아이 1로 전환 → 칩 🐥 첫째 · 나이 알약 만 7세 · 이어하기 CTA · 복습 배지 · 놀이 진행률 모두 전환 전과 완전 동일
  6. 보호자 탭(7×8=?) → 아이별 요약 카드 2장(이름·나이·국/영/수/놀이·스트릭) · 전체/현재 아이 백업 버튼 · 가로 스크롤 0px
  7. 새로고침 후에도两个孩子 유지 · 두 번째 탭과 storage 이벤트로 활성 아이 동기화
  8. 콘솔/페이지 오류 0건

스크린샷(360 뷰포트): /workspace/downloads/multiprofile-shots/
  360-home-profile-chip.png · 360-profile-sheet.png · 360-home-child2.png · 360-parent-profiles.png

실행:
  python3 tools/verify_multiprofile.py [--url https://mixqz.github.io/claw-word-quiz/] [--json out.json] [--no-shots]
  LD_LIBRARY_PATH=/workspace/.browser-tmp/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.browser-tmp/sysroot/lib/x86_64-linux-gnu
"""
import argparse
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

EXE = '/workspace/.browser-tmp/chs/chrome-headless-shell-linux64/chrome-headless-shell'
_HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(_HERE)
VIEWPORTS = [(360, 640), (390, 720), (412, 780)]
FIX52 = json.load(open(os.path.join(_HERE, 'state_52keys_values.json'), encoding='utf-8'))
assert len(FIX52) == 52
SEED_JSON = json.dumps(FIX52, ensure_ascii=False)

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
  for (const sel of ['#hub-home','#screen-home','#ko-home','#ma-home','#en-home','#play-home','#view-records','#view-dex','#view-review','#profile-sheet .ps-panel','#pg-play','#pg-result']) {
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

HEADER_JS = r"""() => {
  const chip = document.getElementById('d-child-chip');
  const top = document.getElementById('d-hub-top');
  const band = document.getElementById('hub-band-row');
  const greet = document.getElementById('hub-greet');
  if (!chip || !top || !band) return null;
  const cr = chip.getBoundingClientRect(), tr = top.getBoundingClientRect(), br = band.getBoundingClientRect();
  return { chipText: chip.textContent, chipH: Math.round(cr.height), chipW: Math.round(cr.width), chipL: Math.round(cr.left), chipR: Math.round(cr.right),
           chipOverflow: chip.scrollWidth - chip.clientWidth,
           topH: Math.round(tr.height), topL: Math.round(tr.left), topR: Math.round(tr.right),
           bandTop: Math.round(br.top), bandH: Math.round(br.height),
           bandChips: band.querySelectorAll('.band-chip').length,
           bandOn: (band.querySelector('.band-chip.is-on') || {}).textContent || '',
           oneLine: (cr.top >= tr.top - 1 && cr.bottom <= tr.bottom + 1),
           chipAboveBand: cr.bottom <= br.top + 1,
           sheetHidden: document.getElementById('profile-sheet').hidden };
}"""

STATE_JS = r"""() => {
  const raw = {};
  for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); raw[k] = localStorage.getItem(k); }
  let kids = null; try { kids = JSON.parse(raw['cwq_children'] || 'null'); } catch (e) {}
  return { raw, kids, chip: (document.getElementById('d-child-chip') || {}).textContent || '',
           bandOn: (document.querySelector('#hub-greet .band-chip.is-on') || {}).textContent || '',
           reco: Array.from(document.querySelectorAll('#subject-tabs .subject-tab-reco')).map(e => e.getAttribute('data-reco-tier')),
           cta: (document.getElementById('continue-sub') || {}).textContent || '',
           ctaTitle: (document.getElementById('continue-title') || {}).textContent || '',
           playProg: (document.querySelector('#play-card-shadow .pg-card-prog') || {}).textContent || '',
           badge: (document.getElementById('review-badge') || {}).textContent || '',
           badgeHidden: (document.getElementById('review-badge') || {}).hidden };
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def start_server():
    handler = functools.partial(Quiet, directory=APP)
    srv = socketserver.TCPServer(('127.0.0.1', 0), handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, 'http://127.0.0.1:%d/index.html' % port


def seed_and_reload(page):
    page.evaluate("""(seed) => {
      localStorage.clear();
      for (const k in seed) localStorage.setItem(k, seed[k]);
    }""", FIX52)
    page.reload()
    page.wait_for_timeout(300)


def answer_pg_current(page):
    info = page.evaluate("""() => {
      const r = CWQ_TEST.state().pgRound; const q = r.qs[r.i];
      return { game: r.game, i: r.i, n: r.qs.length, answerIndex: q.answerIndex !== undefined ? q.answerIndex : null,
               choices: q.choices ? q.choices.length : null };
    }""")
    if info['game'] in ('shadow', 'shape', 'pattern'):
        page.locator('#pg-choices [data-pg-choice="%d"]' % info['answerIndex']).click()
    else:
        raise RuntimeError('unexpected play game ' + str(info['game']))
    page.wait_for_timeout(110)
    page.locator('#btn-next').click()
    page.wait_for_timeout(90)
    return info


def run_vp(browser, vw, vh, url, shots_dir, do_two_tab):
    vp = '%dx%d' % (vw, vh)
    ctx = browser.new_context(viewport={'width': vw, 'height': vh}, has_touch=True, is_mobile=True, device_scale_factor=2)
    page = ctx.new_page()
    errs = []

    def watch(pg, tag):
        pg.on('pageerror', lambda e: errs.append('%s pageerror: %s' % (tag, e)))
        pg.on('console', lambda m: errs.append('%s console: %s' % (tag, m.text)) if m.type == 'error' else None)

    watch(page, 'tab1')
    shots = []
    page.goto(url, wait_until='load')
    page.wait_for_timeout(350)
    seed_and_reload(page)

    def screen(tag, shot=None):
        o = page.evaluate(OVERFLOW_JS)
        ok = o['docOx'] <= 0 and o['bodyOx'] <= 0 and o['scrollOx'] <= 0 and not o['bad']
        check('%s %s: 가로 스크롤 0px' % (vp, tag), ok, o)
        touch = page.evaluate(TOUCH_JS)
        check('%s %s: 터치 대상 높이 ≥44px' % (vp, tag), not touch, touch)
        if shot and shots_dir:
            os.makedirs(shots_dir, exist_ok=True)
            path = os.path.join(shots_dir, '%d-%s.png' % (vw, shot))
            page.screenshot(path=path, full_page=False)
            shots.append(path)

    # 1) 52키 fixture 로드 — 쓰기 0 · 헤더 프로필 칩 한 줄
    st0 = page.evaluate(STATE_JS)
    same52 = all(st0['raw'].get(k) == FIX52[k] for k in FIX52) and len(st0['raw']) == 52
    check('%s 52키 로드: 모든 키 바이트 동일 · 새 키 0 (로드 무쓰기)' % vp, same52,
          [k for k in FIX52 if st0['raw'].get(k) != FIX52[k]][:3] or len(st0['raw']))
    hd = page.evaluate(HEADER_JS)
    check('%s 통합 홈 헤더: 콤팩트 프로필 칩(🐥 첫째 ▾)이 한 줄 · 나이 알약 6개는 아래 줄 · 시트 닫힘' % vp,
          hd is not None and '🐥' in hd['chipText'] and '첫째' in hd['chipText'] and '▾' in hd['chipText']
          and hd['oneLine'] and hd['chipAboveBand'] and hd['chipH'] >= 44 and hd['chipH'] <= 56
          and hd['chipW'] <= vw - 8 and hd['chipOverflow'] <= 1 and hd['chipR'] <= vw
          and hd['bandChips'] == 6 and hd['bandOn'] == '만 7세' and hd['sheetHidden'] is True, hd)
    hub1 = {k: st0[k] for k in ('bandOn', 'reco', 'cta', 'ctaTitle', 'playProg', 'badge', 'badgeHidden')}
    check('%s c1(만 7세) 홈 기준값: 이어하기 CTA 표시 · 놀이 진행률은 아직 도전 전 · 추천 mid' % vp,
          hub1['bandOn'] == '만 7세' and hub1['reco'] == ['mid', 'mid', 'mid', 'mid']
          and hub1['ctaTitle'] == '이어하기' and hub1['cta'] != '' and '한 판' in hub1['playProg'], hub1)
    screen('홈(프로필 칩)', 'home-profile-chip' if vw == 360 else 'home-profile-chip')

    # 2) 칩 1탭 → #profile-sheet
    page.locator('#d-child-chip').click()
    page.wait_for_timeout(140)
    sheet_open = page.evaluate("""() => {
      const s = document.getElementById('profile-sheet');
      const panel = s.querySelector('.ps-panel');
      return { hidden: s.hidden, panel: !!panel, role: panel ? panel.getAttribute('role') : null,
               kids: s.querySelectorAll('.ps-kid').length, kidText: s.querySelector('.ps-kid') ? s.querySelector('.ps-kid').textContent : '',
               add: !!document.getElementById('ps-add-btn'), txt: s.textContent,
               expanded: document.getElementById('d-child-chip').getAttribute('aria-expanded') };
    }""")
    check('%s 프로필 칩 1탭 → #profile-sheet 바텀시트(dialog) · 아이 카드 1장(🐥 첫째 · 만 7세 · 오늘/이번 주/연속 학습 수) · ＋ 아이 추가' % vp,
          sheet_open['hidden'] is False and sheet_open['panel'] is True and sheet_open['role'] == 'dialog'
          and sheet_open['kids'] == 1 and '첫째' in sheet_open['kidText'] and '만 7세' in sheet_open['kidText']
          and '오늘 ' in sheet_open['kidText'] and '이번 주 ' in sheet_open['kidText'] and '연속 ' in sheet_open['kidText']
          and sheet_open['add'] is True and sheet_open['expanded'] == 'true', sheet_open)
    screen('프로필 시트', 'profile-sheet')

    # 3) ＋ 아이 추가 → 바다 · 🐰 · 만 5세
    page.locator('#ps-add-btn').click()
    page.wait_for_timeout(120)
    page.locator('#ps-kid-name').fill('바다')
    page.locator('#ps-kid-form [data-ps-emoji="🐰"]').click()
    page.wait_for_timeout(100)
    page.locator('#ps-kid-form [data-ps-band="age5"]').click()
    page.wait_for_timeout(100)
    keep = page.evaluate("""() => ({ val: document.getElementById('ps-kid-name').value,
      emojiOn: !!document.querySelector('#ps-kid-form [data-ps-emoji="🐰"].is-on'),
      bandOn: !!document.querySelector('#ps-kid-form [data-ps-band="age5"].is-on') })""")
    check('%s 추가 폼: 이름 입력 후 아바타·나이 선택해도 입력 유지 (🐰 · 만 5세 선택됨)' % vp,
          keep['val'] == '바다' and keep['emojiOn'] and keep['bandOn'], keep)
    page.locator('#ps-kid-form [data-ps-save]').click()
    page.wait_for_timeout(260)
    st2 = page.evaluate(STATE_JS)
    check('%s 생성·전환: 시트 닫힘 · 칩 🐰 바다 · 나이 알약 만 5세 · 추천 easy×4 · cwq_children active c2 · cwq_c2_band=age5' % vp,
          (st2['kids'] or {}).get('active') == 'c2' and len((st2['kids'] or {}).get('list', [])) == 2
          and st2['raw'].get('cwq_c2_band') == 'age5'
          and '🐰' in st2['chip'] and '바다' in st2['chip'] and st2['bandOn'] == '만 5세'
          and st2['reco'] == ['easy', 'easy', 'easy', 'easy']
          and page.evaluate("document.getElementById('profile-sheet').hidden") is True
          and all(st2['raw'].get(k) == FIX52[k] for k in FIX52), (st2['kids'], st2['bandOn'], st2['reco']))

    # 4) 아이 2로 놀이(그림자 맞추기) 한 판 실제 클릭 풀이
    page.locator('.subject-tab[data-subject="play"]').click()
    page.wait_for_timeout(150)
    page.locator('#play-card-shadow').click()
    page.wait_for_timeout(200)
    n = page.evaluate("CWQ_TEST.state().pgRound.qs.length")
    for _ in range(n):
        answer_pg_current(page)
    page.wait_for_timeout(250)
    res_on = page.evaluate("CWQ_TEST.state().pgScreen === 'result' && !document.getElementById('pg-result').hidden")
    check('%s 아이 2(바다) 놀이 그림자 한 판(%d문제) 실제 클릭 완주 → 결과 화면' % (vp, n), res_on is True, res_on)
    page.locator('#pg-res-home').click()
    page.wait_for_timeout(250)
    st3 = page.evaluate(STATE_JS)
    c2_new = [k for k in st3['raw'] if k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_'))]
    check('%s 놀이 기록은 c2 네임스페이스에만: cwq_c2_history_* · cwq_c2_streak · 완료 1판 · 이어하기 놀이 복원 · c1 52키 불변' % vp,
          any(k.startswith('cwq_c2_history_') for k in c2_new) and 'cwq_c2_streak' in st3['raw']
          and '완료 1판' in st3['playProg'] and '그림자 맞추기' in st3['cta']
          and all(st3['raw'].get(k) == FIX52[k] for k in FIX52)
          and not any(k.startswith(('cwen_c2_', 'cwma_c2_')) for k in c2_new), (c2_new[:6], st3['playProg'], st3['cta']))
    screen('아이2 홈', 'home-child2')

    # 5) 아이 1로 전환 → 완전 유지
    page.locator('#d-child-chip').click()
    page.wait_for_timeout(140)
    page.locator('#profile-sheet [data-ps-kid="c1"]').click()
    page.wait_for_timeout(260)
    st4 = page.evaluate(STATE_JS)
    hub1b = {k: st4[k] for k in ('bandOn', 'reco', 'cta', 'ctaTitle', 'playProg', 'badge', 'badgeHidden')}
    check('%s 아이 1 전환: 칩 🐥 첫째 · 나이 알약·추천 배지·이어하기 CTA·복습 배지·놀이 진행률 전부 전환 전과 완전 동일' % vp,
          '🐥' in st4['chip'] and '첫째' in st4['chip']
          and hub1b == hub1 and (st4['kids'] or {}).get('active') == 'c1'
          and all(st4['raw'].get(k) == FIX52[k] for k in FIX52)
          and any(k.startswith('cwq_c2_history_') for k in st4['raw']), (hub1b, hub1))
    page.locator('.subject-tab[data-subject="play"]').click()
    page.wait_for_timeout(120)
    screen('아이1 놀이 탭 복귀')

    # 6) 보호자 탭 → 아이별 대시보드
    page.locator('.dock-btn[data-tab="records"]').click()
    page.wait_for_timeout(200)
    page.locator('[data-d-gate="56"]').click()
    page.wait_for_timeout(250)
    par = page.evaluate("""() => {
      const cards = Array.from(document.querySelectorAll('#d-kids .d-kid-card'));
      return { n: cards.length, texts: cards.map(c => c.textContent),
               del1: !!document.querySelector('[data-d-kid-del="c1"]'), del2: !!document.querySelector('[data-d-kid-del="c2"]'),
               edit2: !!document.querySelector('[data-d-kid-edit="c2"]'),
               backupAll: !!document.querySelector('[data-d-backup-dl="all"]'),
               backupOne: !!document.querySelector('[data-d-backup-dl="one"]'),
               cloudNote: (document.getElementById('d-backup-cloud-note') || {}).textContent || '',
               weekly: document.getElementById('wd-rounds') ? document.getElementById('wd-rounds').textContent : '' };
    }""")
    check('%s 보호자 탭: 아이별 요약 카드 2장(첫째 만 7세 / 바다 만 5세 · 이번 주 국·영·수·놀이 · 오늘 1판) · 삭제는 c2만 · 백업 전체/현재 아이 · 기기 저장 안내' % vp,
          par['n'] == 2 and '첫째' in par['texts'][0] and '만 7세' in par['texts'][0] and '이번 주 국어' in par['texts'][0]
          and '바다' in par['texts'][1] and '만 5세' in par['texts'][1] and '이번 주 국어 0 · 영어 0 · 수학 0 · 놀이 1' in par['texts'][1]
          and par['del1'] is False and par['del2'] is True and par['edit2'] is True
          and par['backupAll'] and par['backupOne'] and '다른 기기로 옮길 땐 백업 파일로' in par['cloudNote']
          and par['weekly'].isdigit(), (par['n'], par['texts'][1][:80] if par['n'] > 1 else '', par['weekly']))
    screen('보호자 탭 아이별 대시보드', 'parent-profiles')

    # 7) 새로고침 후에도 두 아이 유지 · c2 놀이 기록 유지
    page.reload()
    page.wait_for_timeout(350)
    st5 = page.evaluate(STATE_JS)
    page.locator('#d-child-chip').click()
    page.wait_for_timeout(140)
    sheet2_txt = page.evaluate("document.getElementById('profile-sheet').textContent")
    page.locator('#profile-sheet [data-ps-kid="c2"]').click()
    page.wait_for_timeout(260)
    st6 = page.evaluate(STATE_JS)
    check('%s 새로고침 후: 두 아이 유지 · 시트 카드에 바다(완료한 놀이가 오늘 1판) · c2 로 1탭 전환 → 놀이 완료 1판 복원' % vp,
          len((st5['kids'] or {}).get('list', [])) == 2 and '바다' in sheet2_txt and '오늘 1판' in sheet2_txt
          and (st6['kids'] or {}).get('active') == 'c2' and '완료 1판' in st6['playProg']
          and st6['bandOn'] == '만 5세', (sheet2_txt[:160], st6['playProg']))
    # 다시 c1 로 되돌려 둔다
    page.locator('#d-child-chip').click()
    page.wait_for_timeout(120)
    page.locator('#profile-sheet [data-ps-kid="c1"]').click()
    page.wait_for_timeout(200)

    # 8) 두 번째 탭과 storage 이벤트 동기화
    if do_two_tab:
        page2 = ctx.new_page()
        watch(page2, 'tab2')
        page2.goto(url, wait_until='load')
        page2.wait_for_timeout(350)
        page2.locator('#d-child-chip').click()
        page2.wait_for_timeout(140)
        page2.locator('#profile-sheet [data-ps-kid="c2"]').click()
        page2.wait_for_timeout(250)
        try:
            page.wait_for_function("document.getElementById('d-child-chip').textContent.includes('바다')", timeout=3500)
            synced = True
        except Exception as e:
            synced = False
        st7 = page.evaluate(STATE_JS)
        check('%s 다른 탭에서 아이를 바꾸면 이 탭도 안내와 함께 맞춰진다 (storage 이벤트 → 🐰 바다 · 만 5세)' % vp,
              synced and '🐰' in st7['chip'] and '바다' in st7['chip'] and st7['bandOn'] == '만 5세'
              and '다른 탭' in page.evaluate("document.getElementById('toast-msg').textContent"),
              (synced, st7['chip'], st7['bandOn']))
        # 되돌리기: 이 탭에서 c1 선택 → 두 번째 탭도 따라온다
        page.locator('#d-child-chip').click()
        page.wait_for_timeout(140)
        page.locator('#profile-sheet [data-ps-kid="c1"]').click()
        page.wait_for_timeout(250)
        try:
            page2.wait_for_function("document.getElementById('d-child-chip').textContent.includes('첫째')", timeout=3500)
            synced2 = True
        except Exception:
            synced2 = False
        check('%s 반대 방향도 동기화: 이 탭에서 첫째로 바꾸면 두 번째 탭도 🐥 첫째로 따라온다' % vp,
              synced2 and '첫째' in page2.evaluate("document.getElementById('d-child-chip').textContent"), synced2)
        page2.close()

    check('%s JS 콘솔/페이지 오류 0건' % vp, not errs, errs[:6])
    ctx.close()
    return shots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default=None, help='검증할 URL (없으면 로컬 HTTP 서버로 index.html 서빙)')
    ap.add_argument('--json', default=None)
    ap.add_argument('--shots-dir', default='/workspace/downloads/multiprofile-shots')
    ap.add_argument('--no-shots', action='store_true')
    ap.add_argument('--no-two-tab', action='store_true')
    args = ap.parse_args()
    shots_dir = None if args.no_shots else args.shots_dir
    srv = None
    url = args.url
    if not url:
        srv, url = start_server()
    print('URL:', url)
    all_shots = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=EXE, headless=True,
                                         args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
            for vw, vh in VIEWPORTS:
                all_shots += run_vp(browser, vw, vh, url, shots_dir, not args.no_two_tab)
            browser.close()
    finally:
        if srv:
            srv.shutdown()
    print('\n============================================================')
    print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
    if args.json:
        json.dump({'url': url, 'passed': len(PASS), 'failed': len(FAIL), 'fail': FAIL, 'shots': all_shots},
                  open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SHOTS %d: %s' % (len(all_shots), ', '.join(sorted(set(os.path.basename(x) for x in all_shots)))))
    if FAIL:
        print('FAILURES:')
        for n, d in FAIL:
            print('  -', n, str(d)[:300])
        sys.exit(1)
    print('ALL MULTIPROFILE PLAYWRIGHT CHECKS PASSED')


if __name__ == '__main__':
    main()
