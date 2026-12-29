# -*- coding: utf-8 -*-
"""다자녀 진도율 저장 고도화 (Phase D v2) — 상업용 키즈 앱 수준 멀티프로필 검증.

검사 항목
  A. 정적: esprima · 마커(네임스페이스 라우터 · #profile-sheet · 백업 v2 · storage 이벤트) · sw.js v8 · 외부 URL 0 · 개인정보 0
  B. 52키 무손실: 로드 무쓰기 · c1=접두사 없는 기존 키 그대로 · owner 판정 · 요약 일치
  C. 홈 프로필 칩(항상 표시 → 1탭 시트) · #profile-sheet 아이 카드 · 아이 추가(이름·아바타 8종·나이 6종) · 최대 6명 · 이스케이프
  D. 완전 분리(하늘 초1 / 바다 만 5세): 국어·수학·영어 그림 낱말·놀이 각각 기록 → 교차 오염 0건 · 전환 즉시 재렌더
     (나이 알약 · 추천 배지 · 이어하기 CTA · 복습 배지 · 수학 그룹 순서 · 놀이 카드 진행률 · 도감)
  E. storage 이벤트: 다른 탭 활성 아이 변경 → 안내/재로드 · 진행 중 판은 마친 뒤 맞춤 · 타 프로필 키 절대 불변 · 깨진 값 무시
  F. 보호자 탭 아이별 대시보드 카드(아바타·이름·나이·주간 국/영/수/놀이·스트릭) · 이름/나이 수정 · 삭제 확인 · 마지막 1명/c1 보호
  G. JSON 백업 v2: 전체/현재 아이만 · 미리보기(아이 수·기록 수) · 병합/덮어쓰기 · 구버전 v1 자동 인식 · 단일 백업 새 기기 복원 · 방어
"""
import json
import os
import re
import sys
import time as _time

import esprima
import quickjs

_HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(os.path.dirname(_HERE), 'index.html')):
    APP = os.path.dirname(_HERE)
    TOOLS = _HERE
else:
    _UP = _HERE
    while _UP and not os.path.isdir(os.path.join(_UP, 'mini-apps')):
        _P = os.path.dirname(_UP)
        if _P == _UP:
            break
        _UP = _P
    ROOT = _UP
    APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
    TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')

# 2026-12-21 18:00 KST — 52키 fixture 의 마지막 기록(17:28) 뒤, 같은 날
PINNED_NOW = 1797843600000

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
KO_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('ko-vocab.js', 'ko-read.js', 'ko-diag.js', 'ko-dict-audio.js')]
MATH_EN_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in (
    'math-units.js', 'math-engine.js',
    'en-audio-e0.js', 'en-audio-e1.js', 'en-audio-e2.js', 'en-audio-e3.js',
    'en-audio-e4.js', 'en-audio-e5.js', 'en-audio-e6.js', 'en-audio-hw.js',
    'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js',
    'en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js')]
PLAY_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('play-games-data.js', 'play-games.js')]
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()
WORDS = json.load(open(os.path.join(APP, 'docs', 'words-v40.json'), encoding='utf-8'))
FIX52 = json.load(open(os.path.join(TOOLS, 'fixtures', 'synthetic_legacy_52.json'), encoding='utf-8'))
assert len(FIX52) == 52, len(FIX52)

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
SCRIPT_SRCS = re.findall(r'<script src="([^"]+)"></script>', HTML)
IMGDATA_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                       key=lambda x: int(x.split('-')[1].split('.')[0]))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]

BANDS = {'age5': '만 5세', 'age6': '만 6세', 'age7': '만 7세', 'g1': '초1', 'g2': '초2', 'g3': '초3'}
DEFAULT_BAND = 'g1'


def kst_ms(y, mo, d, h, mi, s=0):
    return int(_time.mktime((y, mo, d, h, mi, s, 0, 0, -1)) * 1000)


assert kst_ms(2026, 12, 21, 18, 0, 0) == PINNED_NOW, (kst_ms(2026, 12, 21, 18, 0, 0), PINNED_NOW)


def day_start(ms):
    lt = _time.localtime(ms / 1000.0)
    return kst_ms(lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0)


def day_key(ms):
    lt = _time.localtime(ms / 1000.0)
    return '%04d-%02d-%02d' % (lt.tm_year, lt.tm_mon, lt.tm_mday)


HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); if (e.disabled) throw new Error('disabled: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __texts(sel){ return document.querySelectorAll(sel).map(function(e){ return e.textContent; }); }
function __attrs(sel, name){ return document.querySelectorAll(sel).map(function(e){ return e.getAttribute(name); }); }
function __storageRaw(){ return JSON.parse(__snapshotStorage()); }
function __writes(){ return JSON.parse(__writeLog()); }
function __setVal(sel, v){ var el = document.querySelector(sel); if (!el) throw new Error('no input: ' + sel); el.value = v; return el.value; }
function __st(){ return CWQ_TEST.state(); }
function __curQ(){
  var cw = document.querySelectorAll('#choices .choice-word');
  if (cw.length !== 2) return null;
  var a = cw[0].textContent, b = cw[1].textContent;
  for (var i = 0; i < WORDS.length; i++){
    var w = WORDS[i];
    if ((w.answer === a && w.wrong === b) || (w.answer === b && w.wrong === a)) return w;
  }
  return null;
}
function __answer(correct){
  var q = __curQ(); if (!q) throw new Error('no current question');
  var cw = document.querySelectorAll('#choices .choice-word');
  var want = correct ? q.answer : q.wrong;
  for (var i = 0; i < cw.length; i++) if (cw[i].textContent === want){ cw[i].parentNode.click(); return q; }
  throw new Error('choice missing');
}
function __answerNext(correct){ __answer(correct); var nb = document.getElementById('btn-next'); if (nb) nb.click(); return true; }
function __koQuizAll(firstWrong){
  var n = CWQ_TEST.state().round.qs.length;
  for (var i = 0; i < n; i++) __answerNext(!(firstWrong && i === 0));
  return n;
}
function __enQ(){ var s = CWQ_TEST.state(); return (s.enRound && s.enRound.qs[s.enRound.i]) ? s.enRound.qs[s.enRound.i] : null; }
function __enPick(correct){
  var q = __enQ(); if (!q) throw new Error('no en question');
  var ans = q.answer;
  var btns = document.querySelectorAll('#en-choices .en-choice');
  for (var j = 0; j < btns.length; j++){
    var t = btns[j].querySelector('.en-choice-word').textContent;
    if (!correct ? t !== ans : t === ans){ btns[j].click(); return q; }
  }
  throw new Error('en choice missing');
}
function __enPlayAll(){
  var r = CWQ_TEST.state().enRound; if (!r) throw new Error('no en round');
  var n = r.qs.length;
  for (var i = 0; i < n; i++){ __enPick(true); var nb = __byId('btn-next'); if (nb) nb.click(); }
  return n;
}
function __maPlayAll(){
  var r = CWQ_TEST.state().maRound; if (!r) throw new Error('no ma round');
  var n = r.qs.length;
  for (var i = 0; i < n; i++){ var b = __qa('#ma-choices .ma-choice'); if (!b.length) throw new Error('no ma choices at ' + i); b[0].click(); var nb = __byId('btn-next'); if (nb) nb.click(); }
  return n;
}
function __pgPlayAll(correct){
  var hs = CWQ_TEST.state(); if (!hs.pgRound) throw new Error('no play round');
  var n = hs.pgRound.qs.length;
  for (var i = 0; i < n; i++){
    var r = CWQ_TEST.state().pgRound; var q = r.qs[r.i];
    var idx = q.answerIndex; if (!correct) idx = (idx + 1) % q.choices.length;
    var btns = document.querySelectorAll('#pg-choices [data-pg-choice]');
    btns[idx].click();
    var nb = __byId('btn-next'); nb.click();
  }
  return n;
}
function __importText(text){
  var inp = document.getElementById('d-backup-file');
  if (!inp) throw new Error('no file input');
  inp.files = [{ name: 'backup.json', __text: text }];
  inp.onchange.call(inp);
  return true;
}
function __anchorInfo(){
  if (!window.__ANCHORS__ || !window.__ANCHORS__.length) return null;
  var a = window.__ANCHORS__[window.__ANCHORS__.length - 1];
  return { download: a.getAttribute('download'), href: a.getAttribute('href'), cls: a.className };
}
function __fireStorage(key, newValue){
  return CWQ_TEST.d.onStorageEvent({ key: key, newValue: newValue, oldValue: null, storageArea: null });
}
function __owner(k){ return CWQ_TEST.d.ownerOf(k); }
function __realKey(k, pid){ return CWQ_TEST.d.realKey(k, pid); }
function __sum(pid){ return CWQ_TEST.d.childSummary(pid); }
'''

STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
var __AUDIO2__ = { plays: [], pauses: 0 };
(function(){
  var el = document.getElementById('en-audio');
  el.currentTime = 0; el.playbackRate = 1; el.duration = 300;
  el.play = function(){ __AUDIO2__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, 'catch': function(){} }; };
  el.pause = function(){ __AUDIO2__.pauses++; };
  el.canPlayType = function(t){ return t === 'audio/mpeg' ? 'probably' : ''; };
})();
var __KAUDIO__ = { plays: [], pauses: 0, loads: 0 };
(function(){
  var el = document.getElementById('ko-audio');
  el.currentTime = 0; el.playbackRate = 1;
  el.load = function(){ __KAUDIO__.loads++; };
  el.play = function(){ __KAUDIO__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, 'catch': function(){} }; };
  el.pause = function(){ __KAUDIO__.pauses++; };
})();
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __SFX__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; };
  __SFX__.created++;
};
/* 백업 스텁: Blob · URL · FileReader · <a download> 포착 */
window.__BLOBS__ = [];
window.Blob = function(parts, opts){ this.parts = parts; this.type = opts && opts.type; window.__BLOBS__.push(this); };
window.__REVOKED__ = [];
var __URLN__ = 0;
window.URL = { createObjectURL: function(blob){ __URLN__++; return 'blob:mock/' + __URLN__; }, revokeObjectURL: function(u){ window.__REVOKED__.push(u); } };
window.__ANCHORS__ = [];
var __origCreateEl = document.createElement;
document.createElement = function(tag){
  var el = __origCreateEl(tag);
  if (String(tag).toLowerCase() === 'a') window.__ANCHORS__.push(el);
  return el;
};
window.__FILE_READS__ = [];
window.FileReader = function(){
  var self = this;
  this.readAsText = function(file){
    window.__FILE_READS__.push(file);
    self.result = (file && file.__text !== undefined) ? String(file.__text) : String(file);
    if (typeof self.onload === 'function') self.onload({ target: self });
  };
};
'''


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval('var WORDS = ' + json.dumps(WORDS, ensure_ascii=False) + ';')
        self.ctx.eval(STUBS)
        self.ctx.eval('Date.now = function(){ return %d; };' % PINNED_NOW)
        for s in IMGDATA:
            self.ctx.eval(s)
        for s in PLAY_JS:
            self.ctx.eval(s)
        for s in MATH_EN_JS:
            self.ctx.eval(s)
        for s in KO_JS:
            self.ctx.eval(s)
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)
        # 그림 낱말 300 음원 스프라이트는 페이지 밖에서 지연 로드된다 — 테스트에서는 즉시 준비된 것으로 둔다
        self.ctx.eval("if (!window.CWQ_EN_AUDIO_PIC) window.CWQ_EN_AUDIO_PIC = { easy: { map: {} }, mid: { map: {} }, hard: { map: {} } };")

    def js(self, code):
        return self.ctx.eval(code)

    def jsj(self, code):
        return json.loads(self.js('JSON.stringify(' + code + ')'))


PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:500])


def unlock(p):
    """기록(보호자) 탭 열고 보호자 확인(7×8 → 56) 통과."""
    p.js('__click(\'.dock-btn[data-tab="records"]\')')
    p.js('__click(\'[data-d-gate="56"]\')')


def expected_summary(fixture, pid):
    """fixture 만으로 계산한 기대 요약 (dChildSummary 와 같은 규칙)."""
    hist = []
    for k, v in fixture.items():
        if pid == 'c1':
            if k == 'cwq_children' or re.match(r'^(?:cwq|cwen|cwma)_c[2-6]_', k):
                continue
            if not re.match(r'^(?:cwq|cwen|cwma)_', k):
                continue
            lk = k
        else:
            pref = 'cwq_%s_' % pid
            if not k.startswith(pref):
                continue
            lk = 'cwq_' + k[len(pref):]
        if not lk.startswith('cwq_history_'):
            continue
        try:
            e = json.loads(v)
        except Exception:
            continue
        if e.get('sub') == 'play':
            sub = 'play'
        elif e.get('sub') == 'en':
            sub = 'en'
        elif e.get('sub') == 'ma' or str(e.get('mode', '')).startswith('ma-'):
            sub = 'ma'
        else:
            sub = 'ko'
        hist.append({'t': int(e.get('t') or 0), 'sub': sub, 'total': max(0, int(e.get('total') or 0))})
    today0 = day_start(PINNED_NOW)
    win0 = day_start(PINNED_NOW) - 6 * 86400000
    out = {'todayRounds': 0, 'todayQs': 0, 'weekRounds': 0, 'weekQs': 0,
           'week': {'ko': 0, 'ma': 0, 'en': 0, 'play': 0}, 'streak': 0}
    for h in hist:
        if h['t'] >= today0:
            out['todayRounds'] += 1
            out['todayQs'] += h['total']
        if h['t'] >= win0:
            out['weekRounds'] += 1
            out['weekQs'] += h['total']
            out['week'][h['sub']] += 1
    sk = fixture.get('cwq_streak' if pid == 'c1' else 'cwq_%s_streak' % pid)
    if sk:
        try:
            s = json.loads(sk)
            if s.get('lastDate') in (day_key(PINNED_NOW), day_key(PINNED_NOW - 86400000)):
                out['streak'] = max(0, int(s.get('count') or 0))
        except Exception:
            pass
    out['band'] = fixture.get('cwq_band' if pid == 'c1' else 'cwq_%s_band' % pid, DEFAULT_BAND)
    if out['band'] not in BANDS:
        out['band'] = DEFAULT_BAND
    return out


# ============================================================================
# A. 정적 검사
# ============================================================================
print('\n=== A. STATIC ===')
try:
    esprima.parseScript(INLINE)
    syn = True
except Exception as e:
    syn = str(e)
check('A1 esprima syntax pass: inline script (multiprofile v2 included)', syn is True, syn)
check('A2 namespace router markers: sGetFor/sSetFor/sRemoveFor/sKeysFor · __childOwnerOf · __GLOBAL_KEYS · CHILD_MAX=6',
      all(x in INLINE for x in ('function sGetFor(', 'function sSetFor(', 'function sRemoveFor(', 'function sKeysFor(',
                                'function __childOwnerOf(', '__GLOBAL_KEYS', 'var CHILD_MAX = 6;',
                                'function sGet(', 'function sSet(', 'function sRemove(', 'function sKeys(')))
check('A3 profile sheet markers: #profile-sheet · ps-kid · data-ps-add · data-ps-emoji(8) · data-ps-band(7) · data-ps-kid',
      'id="profile-sheet"' in BODY and 'data-ps-kid=' in INLINE and 'data-ps-add' in INLINE
      and '__childOwnerOf(rk)' in INLINE and 'function dOpenSheet(' in INLINE and 'function dCloseSheet(' in INLINE
      and "D_EMOJIS = ['🐥', '🐰', '🐻', '🐼', '🦊', '🐱', '🐶', '🐨']" in INLINE
      and "D_BAND_IDS = ['age4', 'age5', 'age6', 'age7', 'g1', 'g2', 'g3']" in INLINE)
check('A4 backup v2 + storage sync markers: D_BACKUP_VERSION = 2 · scope one/all · data-d-backup-dl="all"/"one" · onWin(\'storage\')',
      'var D_BACKUP_VERSION = 2;' in INLINE and 'data-d-backup-dl="all"' in INLINE and 'data-d-backup-dl="one"' in INLINE
      and "onWin('storage', dOnStorageEvent)" in INLINE and 'function dOnStorageEvent(' in INLINE
      and 'function dMergeChildrenRaw(' in INLINE)
check('A5 sw.js cache version bumped to mallang-word-quiz-v20',
      re.search(r"var CACHE = 'mallang-word-quiz-v20'", SW) is not None)
check('A6 zero external URLs · no alert/confirm/prompt in inline · no legal-name/phone/email inputs',
      'http://' not in HTML and 'https://' not in HTML
      and not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE)
      and 'type="tel"' not in INLINE and 'type="email"' not in INLINE and '실명 말고 별명만' in INLINE)

# ============================================================================
# B. 52키 무손실 · c1(첫 아이) = 기존 키 그대로
# ============================================================================
print('\n=== B. 52-KEY PRESERVATION · c1 MIGRATION ===')
p = Page(dict(FIX52))
raw0 = p.jsj('__storageRaw()')
check('B1 load with 52 Maxi keys: zero localStorage writes, byte-identical, no cwq_children created',
      p.js('__writeLog()') == '[]' and raw0 == FIX52 and 'cwq_children' not in raw0, p.js('__writeLog()'))
check('B2 owner map: unprefixed cwq_/cwen_/cwma_ → c1 · cwq_c2_* → c2 · cwq_children → null (only global key)',
      p.js('__owner("cwq_stats")') == 'c1' and p.js('__owner("cwen_card_en:w:dog")') == 'c1'
      and p.js('__owner("cwma_card_x")') == 'c1' and p.js('__owner("cwq_c2_stats")') == 'c2'
      and p.js('__owner("cwen_c3_card_a")') == 'c3' and p.js('__owner("cwq_children")') is None
      and p.js('__owner("cwq_c1_stats")') == 'c1' and p.js('__owner("not_ours")') is None)
check('B3 real-key mapping: logical→real for c1(identity)·c2(prefix) and back',
      p.js('__realKey("cwq_card_x", "c1")') == 'cwq_card_x'
      and p.js('__realKey("cwq_card_x", "c2")') == 'cwq_c2_card_x'
      and p.js('__realKey("cwen_card_en:w:dog", "c3")') == 'cwen_c3_card_en:w:dog'
      and p.js('__realKey("cwma_card_ma:s:1", "c6")') == 'cwma_c6_card_ma:s:1'
      and p.js('__realKey("cwq_children", "c2")') == 'cwq_children')
s1 = p.jsj('__sum("c1")')
e1 = expected_summary(FIX52, 'c1')
check('B4 c1 summary reads the legacy 52 keys byte-for-byte (today %d판/%d문제 · week %d판 · streak %d · band 만 7세)'
      % (e1['todayRounds'], e1['todayQs'], e1['weekRounds'], e1['streak']),
      s1['todayRounds'] == e1['todayRounds'] and s1['todayQs'] == e1['todayQs']
      and s1['weekRounds'] == e1['weekRounds'] and s1['weekQs'] == e1['weekQs']
      and s1['week'] == e1['week'] and s1['streak'] == e1['streak']
      and s1['bandId'] == 'age7' and s1['bandName'] == '만 7세', (s1, e1))
check('B5 hub still reads c1 band/man 7세 from unprefixed cwq_band + chip shown with c1 name',
      p.js('__text("#hub-greet .band-chip.is-on")') == '만 7세'
      and '🐥' in (p.js('__text("#d-child-chip")') or '') and '첫째' in (p.js('__text("#d-child-chip")') or '')
      and p.js('__qa("#hub-greet .band-chip").length') == 7)
check('B6 loading & opening records tab writes nothing (52 keys untouched)', p.js('__writeLog()') == '[]')

# ============================================================================
# C. 홈 프로필 칩 · #profile-sheet · 아이 추가
# ============================================================================
print('\n=== C. HOME PROFILE CHIP · BOTTOM SHEET · ADD CHILD ===')
p = Page(dict(FIX52))
chip = p.js('__text("#d-child-chip")')
check('C1 single child: compact profile chip (아바타+이름+▾) sits in hub header, aria-haspopup=dialog, sheet hidden',
      chip is not None and '🐥' in chip and '첫째' in chip and '▾' in chip
      and p.js('__q("#brand #d-hub-top #d-child-chip")') is not None
      and p.js('__q("#d-child-chip").getAttribute("aria-haspopup")') == 'dialog'
      and p.js('__q("#d-child-chip").getAttribute("aria-expanded")') == 'false'
      and p.js('__byId("profile-sheet").hidden') is True, chip)
p.js('__click("#d-child-chip")')
sheet_txt = p.js('__text("#profile-sheet")')
check('C2 chip 1-tap opens #profile-sheet (dialog): kid card with avatar·name·band·today/week/streak + active mark + ＋ 아이 추가',
      p.js('__byId("profile-sheet").hidden') is False
      and p.js('__qa("#profile-sheet .ps-kid").length') == 1
      and p.js('__q("#profile-sheet .ps-kid[data-ps-kid=\\"c1\\"]").classList.contains("is-on")')
      and '🐥' in sheet_txt and '첫째' in sheet_txt and '만 7세' in sheet_txt
      and ('오늘 %d판' % e1['todayRounds']) in sheet_txt and ('이번 주 %d판' % e1['weekRounds']) in sheet_txt
      and ('연속 %d일' % e1['streak']) in sheet_txt
      and '＋ 아이 추가' in sheet_txt and p.js('!!__byId("ps-add-btn")')
      and p.js('__q("#profile-sheet .ps-panel").getAttribute("role")') == 'dialog'
      and p.js('__writeLog()') == '[]', sheet_txt[:200])
p.js('__click("#ps-add-btn")')
ftxt = p.js('__text("#ps-kid-form")')
check('C3 ＋ 아이 추가 → form: name input(maxlength 10) · 8 avatar choices · 7 band chips · 실명 금지 note · zero writes',
      p.js('!!__byId("ps-kid-name")') and p.js('__byId("ps-kid-name").getAttribute("maxlength")') == '10'
      and p.js('__qa("#ps-kid-form [data-ps-emoji]").length') == 8
      and p.js('__qa("#ps-kid-form [data-ps-band]").length') == 7
      and '실명 말고 별명만' in ftxt and p.js('__writeLog()') == '[]', ftxt[:160])
p.js('__setVal("#ps-kid-name", "바다")')
p.js('__click(\'[data-ps-emoji="🐰"]\')')
p.js('__click(\'[data-ps-band="age5"]\')')
check('C4 tapping avatar/band re-renders form keeping typed name (🐰 · 만 5세 selected); still zero writes',
      p.js('__byId("ps-kid-name").getAttribute("value")') == '바다'
      and p.js('__q(\'[data-ps-emoji="🐰"]\').classList.contains("is-on")')
      and p.js('__q(\'[data-ps-band="age5"]\').classList.contains("is-on")')
      and p.js('__writeLog()') == '[]')
p.js('__click("[data-ps-save]")')
rawC = p.jsj('__storageRaw()')
ch = json.loads(rawC.get('cwq_children', '{}'))
logC = p.jsj('__writes()')
check('C5 save → cwq_children v2 {active c2, list [🐥 첫째, 🐰 바다]} + cwq_c2_band=age5; sheet closes; only those 2 writes',
      ch.get('v') == 2 and ch.get('active') == 'c2'
      and ch.get('list') == [{'id': 'c1', 'name': '첫째', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다', 'emoji': '🐰'}]
      and rawC.get('cwq_c2_band') == 'age5'
      and sorted(tuple(x) for x in logC) == [('set', 'cwq_c2_band'), ('set', 'cwq_children')]
      and p.js('__byId("profile-sheet").hidden') is True
      and p.js('CWQ_TEST.d.activeChild()') == 'c2', (ch, logC))
check('C6 c1 legacy keys untouched after adding child #2 (all 52 byte-identical, no new unprefixed keys)',
      all(rawC.get(k) == FIX52[k] for k in FIX52)
      and all(k == 'cwq_children' or k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in (set(rawC) - set(FIX52))),
      [k for k in (set(rawC) - set(FIX52)) if not k.startswith(('cwq_c2_',))][:5])
check('C7 hub re-renders instantly for c2: chip 🐰 바다(2) · band pill 만 5세 · all 4 subject reco badges easy · 이어하기→영어 그림 낱말 300',
      '🐰' in (p.js('__text("#d-child-chip")') or '') and '바다' in (p.js('__text("#d-child-chip")') or '')
      and p.js('__text("#hub-greet .band-chip.is-on")') == '만 5세'
      and p.jsj('__attrs("#subject-tabs .subject-tab-reco", "data-reco-tier")') == ['easy', 'easy', 'easy', 'easy']
      and p.js('__text("#continue-title")') == '바로 시작하기'
      and '영어' in (p.js('__text("#continue-sub")') or '') and '그림 낱말 300' in (p.js('__text("#continue-sub")') or ''),
      [p.js('__text("#d-child-chip")'), p.js('__text("#hub-greet .band-chip.is-on")'), p.js('__text("#continue-sub")')])
wC = p.js('__writeLog()')
p.js('__click("#d-child-chip")')
p.js('__click("#ps-add-btn")')
p.js('__setVal("#ps-kid-name", "   ")')
p.js('__click("[data-ps-save]")')
check('C8 empty nickname rejected in-app with message; still 2 children; zero writes',
      '이름' in (p.js('__text("#ps-kid-err")') or '') and len(p.jsj('CWQ_TEST.d.getChildren()')['list']) == 2
      and p.js('__writeLog()') == wC, p.js('__text("#ps-kid-err")'))
p.js('__click("[data-ps-cancel]")')
p.js('__click(\'[data-ps-close]\')')
check('C9 cancel/backdrop close: sheet hidden, chip aria-expanded false, no writes on close',
      p.js('__byId("profile-sheet").hidden') is True
      and p.js('__q("#d-child-chip").getAttribute("aria-expanded")') == 'false'
      and p.js('__writeLog()') == wC)

# 최대 6명
pm = Page(dict(FIX52))
for i, (nm, em) in enumerate([('둘', '🐰'), ('셋', '🐻'), ('넷', '🐼'), ('다섯', '🦊'), ('여섯', '🐱')]):
    ok_add = pm.js('CWQ_TEST.d.addChild(%s, %s)' % (json.dumps(nm), json.dumps(em)))
    if not ok_add:
        break
else:
    ok_add = True
pm.js('CWQ_TEST.d.openSheet()')
max_note = pm.js('__text("#profile-sheet")')
kids_n = pm.js('__qa("#profile-sheet .ps-kid").length')
add_btn = pm.js('!!__byId("ps-add-btn")')
pm.js('CWQ_TEST.d.closeSheet()')
check('C10 up to 6 children (c2~c6): 6 added ok · 7th refused · sheet hides ＋ 아이 추가 and shows 최대 6명 note',
      ok_add is True and len(pm.jsj('CWQ_TEST.d.getChildren()')['list']) == 6
      and pm.js('CWQ_TEST.d.addChild("일곱", "🐶")') is False
      and '최대 6명' in (max_note or '') and add_btn is False and kids_n == 6,
      (max_note or '')[-120:])
check('C11 default emojis per child id: c1🐥 c2🐰 c3🐻 c4🐼 c5🦊 c6🐱',
      [k['emoji'] for k in pm.jsj('CWQ_TEST.d.getChildren()')['list']] == ['🐥', '🐰', '🐻', '🐼', '🦊', '🐱'])
p4 = Page(dict(FIX52))
p4.js('CWQ_TEST.d.renameChild("c1", "<b>x</b>", "🐥")')
p4.js('CWQ_TEST.d.addChild("1234567890ABCDEF", "🐱")')
p4.js('__click(\'#d-child-chip\')')
kid_names = p4.jsj('__texts("#profile-sheet .ps-kid-name")')
check('C12 nickname sanitized (≤10 chars) and rendered escaped in sheet (no raw HTML injection)',
      kid_names == ['<b>x</b>', '1234567890'] and p4.js('__qa("#profile-sheet .ps-kid-name b").length') == 0,
      kid_names)

# ============================================================================
# D. 완전 분리 (하늘 초1 / 바다 만 5세) · 교차 오염 0건
# ============================================================================
print('\n=== D. FULL PER-CHILD ISOLATION · INSTANT RE-RENDER ===')
SEED2 = dict(FIX52)
SEED2['cwq_band'] = 'g1'          # c1 = 초1 (fixture 의 cwq_band 를 초1 로 둔 변형 seed)
p = Page(dict(SEED2))
p.js('CWQ_TEST.d.renameChild("c1", "하늘", "🐥")')
p.js('CWQ_TEST.d.addChild("바다", "🐰", "age5")')
check('D1 two children created: 하늘(초1, c1 legacy keys) · 바다(만 5세, c2) — c1 52키 그대로, active c2',
      p.js('CWQ_TEST.d.activeChild()') == 'c2'
      and json.loads(p.jsj('__storageRaw()')['cwq_children'])['list'] == [
          {'id': 'c1', 'name': '하늘', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다', 'emoji': '🐰'}]
      and p.js('__storageRaw()["cwq_band"]') == SEED2['cwq_band']
      and p.js('__storageRaw()["cwq_c2_band"]') == 'age5')
c1_before = {k: p.js('__storageRaw()[%s]' % json.dumps(k)) for k in SEED2}

# c2: 국어(맞춤법) 한 판 — 첫 문제 틀림
p.js('__click(\'.subject-tab[data-subject="ko"]\')')
p.js('__click(\'[data-ko-mode="quiz"]\')')
p.js('__koQuizAll(true)')
p.js('__click("#res-home")')
rawD = p.jsj('__storageRaw()')
newD = set(rawD) - set(SEED2)
check('D2 c2 국어 한 판: every new key is cwq_c2_* (stats·streak·history·card·best) — no unprefixed leak',
      'cwq_c2_stats' in rawD and 'cwq_c2_streak' in rawD
      and any(k.startswith('cwq_c2_history_') for k in newD) and any(k.startswith('cwq_c2_card_') for k in newD)
      and all(k == 'cwq_children' or k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in newD)
      and json.loads(rawD['cwq_c2_stats'])['rounds'] == 1
      and all(rawD.get(k) == c1_before[k] for k in SEED2), sorted(newD)[:12])
# c2: 수학 한 단원
p.js('__click(\'.subject-tab[data-subject="ma"]\')')
check('D3 c2 math home: 내 나이(만 5세) 그룹이 맨 위 · band chip 만 5세 · 26단원 펼침 유지',
      p.js('__q("#ma-home .ma-group").getAttribute("data-ma-group-block")') == 'age5'
      and p.js('__qa("#ma-home .ma-group").length') == 5
      and p.js('__qa("#ma-modes [data-ma-unit]").length') == 34
      and p.js('__text("#ma-head [data-testid=\\"ma-head-band\\"]")') == '만 5세'
      and '만 5세' in (p.js('__text("#ma-head")') or ''))
p.js('__click(\'#ma-modes [data-ma-unit="m_add2_carry"]\')')
nma = p.js('__maPlayAll()')
p.js('__click("#mares-home")')
rawD = p.jsj('__storageRaw()')
newDma = set(rawD) - set(SEED2)
check('D4 c2 수학 단원 한 판(%d문제): every new key is cwma_c2_* · c1 cwma_* byte-identical' % nma,
      nma >= 4 and 'cwma_c2_stats' in rawD and json.loads(rawD['cwma_c2_stats'])['rounds'] == 1
      and any(k.startswith('cwma_c2_card_') for k in newDma)
      and all(k == 'cwq_children' or k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in newDma)
      and all(rawD.get(k) == c1_before[k] for k in SEED2), sorted(newDma)[:12])
# c2: 영어 그림 낱말 300
p.js('__click(\'.subject-tab[data-subject="en"]\')')
p.js('__click("#en-learn-pic")')
nen = p.js('__enPlayAll()')
p.js('__click("#enres-home")')
rawD = p.jsj('__storageRaw()')
newDen = set(rawD) - set(SEED2)
check('D5 c2 영어 그림 낱말 한 판(%d문제): every new key is cwen_c2_* (card en:p:* · stats · best) · c1 cwen_* byte-identical' % nen,
      nen >= 4 and 'cwen_c2_stats' in rawD and json.loads(rawD['cwen_c2_stats'])['rounds'] == 1
      and any(k.startswith('cwen_c2_card_en:p:') for k in newDen)
      and any(k.startswith('cwen_c2_best_') for k in newDen)
      and all(k == 'cwq_children' or k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in newDen)
      and all(rawD.get(k) == c1_before[k] for k in SEED2), sorted(newDen)[:12])
# c2: 놀이 (그림자 맞추기)
p.js('__click(\'.subject-tab[data-subject="play"]\')')
p.js('__click("#play-card-shadow")')
npg = p.js('__pgPlayAll(true)')
rawD = p.jsj('__storageRaw()')
newDpg = set(rawD) - set(SEED2)
check('D6 c2 놀이 한 판(%d문제): history cwq_c2_history_* · streak cwq_c2_streak only · no c1 key touched' % npg,
      npg >= 4 and any(k.startswith('cwq_c2_history_') for k in newDpg)
      and all(k == 'cwq_children' or k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in newDpg)
      and all(rawD.get(k) == c1_before[k] for k in SEED2), sorted(newDpg)[:12])
sc2 = p.jsj('__sum("c2")')
check('D7 c2 summary after 4 subject rounds: 주간 국1·수1·영1·놀이1 · today 4판 · streak 1 · band 만 5세',
      sc2['week'] == {'ko': 1, 'ma': 1, 'en': 1, 'play': 1} and sc2['todayRounds'] == 4
      and sc2['streak'] == 1 and sc2['bandId'] == 'age5', sc2)
sc1 = p.jsj('__sum("c1")')
exp1 = expected_summary(SEED2, 'c1')
check('D8 c1 summary unchanged by c2 work (cross-contamination 0): same as fixture expectation',
      sc1['week'] == exp1['week'] and sc1['todayRounds'] == exp1['todayRounds']
      and sc1['todayQs'] == exp1['todayQs'] and sc1['streak'] == exp1['streak'], (sc1, exp1))
# 놀이 카드 진행률 · 이어하기 CTA · 복습 배지 (c2 상태)
p.js('__click(\'.subject-tab[data-subject="play"]\')')
prog_c2 = p.js('__text("#play-card-shadow .pg-card-prog")')
badge_c2 = p.js('__byId("review-badge").textContent')
badge_hidden_c2 = p.js('__byId("review-badge").hidden')
cta_c2 = p.js('__text("#continue-sub")')
check('D9 c2 play card shows own progress (완료 1판 · 최고 N/N); 이어하기 CTA = 놀이 그림자 맞추기; review badge = c2 due',
      prog_c2 is not None and '완료 1판' in prog_c2
      and '그림자 맞추기' in (p.js('__text("#continue-sub")') or '')
      and (badge_hidden_c2 is False and int(badge_c2) >= 1),
      (prog_c2, cta_c2, badge_c2, badge_hidden_c2))
# 도감 (c2 = 방금 푼 10낱말 익히는 중)
p.js('__click(\'.dock-btn[data-tab="dex"]\')')
p.js('__click(\'#view-dex [data-fstate="learning"]\')')
dex_c2_learning = p.js('__qa("#view-dex .dex-tile.is-learning").length')
p.js('__click(\'.dock-btn[data-tab="today"]\')')
# 시트로 c1 전환
p.js('__click("#d-child-chip")')
p.js('__click(\'[data-ps-kid="c1"]\')')
rawS = p.jsj('__storageRaw()')
check('D10 sheet 1-tap switch to c1: active saved · sheet closed · c2 keys intact · c1 52키 byte-identical',
      p.js('__byId("profile-sheet").hidden') is True
      and json.loads(rawS['cwq_children'])['active'] == 'c1' and p.js('CWQ_TEST.d.activeChild()') == 'c1'
      and all(rawS.get(k) == c1_before[k] for k in SEED2)
      and any(k.startswith('cwq_c2_') for k in rawS), rawS.get('cwq_children'))
hub_c1 = {
    'chip': p.js('__text("#d-child-chip")'),
    'band': p.js('__text("#hub-greet .band-chip.is-on")'),
    'reco': p.jsj('__attrs("#subject-tabs .subject-tab-reco", "data-reco-tier")'),
    'cta': p.js('__text("#continue-sub")'),
    'badge': p.js('__byId("review-badge").textContent'),
    'badgeHidden': p.js('__byId("review-badge").hidden'),
}
check('D11 c1 hub instantly re-rendered: chip 🐥 하늘 · band 초1 · reco mid/mid/mid/mid · CTA is c1 own course (not c2 놀이)',
      '🐥' in hub_c1['chip'] and '하늘' in hub_c1['chip']
      and hub_c1['band'] == '초1'
      and hub_c1['reco'] == ['mid', 'mid', 'mid', 'mid']
      and '그림자 맞추기' not in (hub_c1['cta'] or '') and hub_c1['cta'] is not None
      and hub_c1['badge'] == str(p.js('__byId("review-badge").textContent'))
      and (hub_c1['badgeHidden'] is False) == (int(hub_c1['badge'] or 0) > 0), hub_c1)
wD11 = p.js('__writeLog()')
p.js('__click("#d-child-chip")')
p.js('__click(\'[data-ps-kid="c1"]\')')
check('D12 tapping the already-active card just closes the sheet (no active rewrite, zero writes)',
      p.js('__byId("profile-sheet").hidden') is True and p.js('__writeLog()') == wD11
      and p.js('CWQ_TEST.d.activeChild()') == 'c1')
# c1 수학 홈: age7 → g1 그룹이 맨 위
p.js('__click(\'.subject-tab[data-subject="ma"]\')')
check('D13 c1 math home group order follows c1 band (초1 → g1 top), unlike c2 (age5 top)',
      p.js('__q("#ma-home .ma-group").getAttribute("data-ma-group-block")') == 'g1'
      and p.js('__text("#ma-head [data-testid=\\"ma-head-band\\"]")') == '초1')
p.js('__click(\'.subject-tab[data-subject="play"]\')')
prog_c1 = p.js('__text("#play-card-shadow .pg-card-prog")')
check('D14 c1 play card progress is its own (아직 도전 전 → 한 판 8문제), not c2 완료 1판',
      prog_c1 is not None and '완료' not in prog_c1 and '한 판' in prog_c1, prog_c1)
p.js('__click(\'.dock-btn[data-tab="dex"]\')')
p.js('__click(\'#view-dex [data-fstate="learning"]\')')
dex_c1_learning = p.js('__qa("#view-dex .dex-tile.is-learning").length')
FIX_CARD_N = len([k for k in FIX52 if k.startswith('cwq_card_') and k[len('cwq_card_'):] in set(w['id'] for w in WORDS)])
check('D15 dex (도감) follows the active child: c2 has %d learning tiles (10 cards from its 국어 round) · c1 has %d (fixture word cards)' % (dex_c2_learning, dex_c1_learning),
      dex_c2_learning == 10 and dex_c1_learning == FIX_CARD_N and dex_c1_learning != dex_c2_learning, (dex_c2_learning, dex_c1_learning, FIX_CARD_N))
check('D16 all c1 keys still byte-identical to the 52-key fixture variant after the whole switch dance',
      all(p.jsj('__storageRaw()').get(k) == SEED2[k] for k in SEED2))

# ============================================================================
# E. storage 이벤트 (같은 기기 다른 탭)
# ============================================================================
print('\n=== E. STORAGE EVENT SYNC (SAME DEVICE, OTHER TAB) ===')
CH2_SEED = dict(SEED2)
CH2_SEED['cwq_children'] = json.dumps({'v': 2, 'active': 'c1', 'list': [
    {'id': 'c1', 'name': '하늘', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다', 'emoji': '🐰'}]}, ensure_ascii=False, separators=(',', ':'))
CH2_SEED['cwq_c2_band'] = 'age5'
CH2_SEED['cwq_c2_stats'] = json.dumps({'rounds': 3, 'answered': 30, 'correct': 27}, separators=(',', ':'))
CH2_SEED['cwq_c2_history_1797840000000'] = json.dumps({'mode': 'level', 'level': 'easy', 'score': 9, 'total': 10, 't': 1797840000000}, separators=(',', ':'))
p = Page(dict(CH2_SEED))
p1_write0 = p.js('__writeLog()')
# 다른 탭이 cwq_children active=c2 로 바꿈
new_children = json.dumps({'v': 2, 'active': 'c2', 'list': [
    {'id': 'c1', 'name': '하늘', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다', 'emoji': '🐰'}]}, ensure_ascii=False, separators=(',', ':'))
# 저장소도 다른 탭이 쓴 것처럼 맞춘다
p.js('STORAGE["cwq_children"] = %s;' % json.dumps(new_children))
fired = p.js('__fireStorage("cwq_children", %s)' % json.dumps(new_children))
check('E1 other tab switched active (cwq_children) → this tab adopts c2, re-renders (chip 바다 · 만 5세), notifies via toast, zero writes',
      fired is True and p.js('CWQ_TEST.d.activeChild()') == 'c2'
      and '바다' in (p.js('__text("#d-child-chip")') or '')
      and p.js('__text("#hub-greet .band-chip.is-on")') == '만 5세'
      and '다른 탭' in (p.js('__text("#toast-msg")') or '')
      and p.js('__writeLog()') == p1_write0, (fired, p.js('__text("#d-child-chip")'), p.js('__text("#toast-msg")')))
# 다른 아이 데이터 키 이벤트: 지금 활성 c2 인데 c1 키가 바뀐 것처럼 — 절대 건드리지 않는다
snap_before = p.jsj('__storageRaw()')
p.js('STORAGE["cwq_stats"] = JSON.stringify({rounds: 999, answered: 999, correct: 1});')
r_other = p.js('__fireStorage("cwq_stats", %s)' % json.dumps(json.dumps({'rounds': 999, 'answered': 999, 'correct': 1})))
snap_after = p.jsj('__storageRaw()')
check('E2 data key of ANOTHER child (cwq_stats while active c2): ignored — no render side effect, no write, c1 keys preserved',
      r_other is False and p.js('CWQ_TEST.d.activeChild()') == 'c2'
      and p.js('__writeLog()') == p1_write0
      and snap_after.get('cwq_c2_stats') == CH2_SEED['cwq_c2_stats']
      and snap_after.get('cwq_c2_band') == 'age5'
      and snap_after.get('cwq_children') == new_children)
# 다른 탭이 c2 키를 추가로 씀 (활성 아이와 같은 주인) → 화면만 다시 그린다(쓰기 0)
new_hist = json.dumps({'mode': 'level', 'level': 'easy', 'score': 10, 'total': 10, 't': 1797843000000}, separators=(',', ':'))
p.js('STORAGE["cwq_c2_history_1797843000000"] = %s;' % json.dumps(new_hist))
p.js('__click(\'.dock-btn[data-tab="today"]\')')
p.js('STORAGE["cwq_stats"] = %s;' % json.dumps(CH2_SEED['cwq_stats']))   # E2 의 가짜 타 탭 쓰기를 원복
r_same = p.js('__fireStorage("cwq_c2_history_1797843000000", %s)' % json.dumps(new_hist))
lbl = p.js('__text("#d-child-chip")')
check('E3 data key of ACTIVE child (cwq_c2_history_…) from other tab → view re-renders from storage, zero writes, c1 untouched',
      r_same is True and p.js('__writeLog()') == p1_write0
      and json.loads(p.jsj('__storageRaw()')['cwq_c2_stats'])['rounds'] == 3
      and all(p.jsj('__storageRaw()').get(k) == CH2_SEED[k] for k in SEED2)
      and '바다' in (lbl or ''), (r_same, p.js('__writeLog()')))
# 깨진 cwq_children / null 키 → 무시, 크래시 없음
r_bad = p.js('__fireStorage("cwq_children", "{not json")')
check('E4 malformed cwq_children event ignored safely (active stays c2, zero writes)',
      r_bad is False and p.js('CWQ_TEST.d.activeChild()') == 'c2' and p.js('__writeLog()') == p1_write0)
# 진행 중인 판이 있으면 활성 아이를 바로 바꾸지 않고 미룬다
p2 = Page(dict(CH2_SEED))   # active c1
p2.js('__click(\'.subject-tab[data-subject="ko"]\')')
p2.js('__click(\'[data-ko-mode="quiz"]\')')
p2.js('__answerNext(true)')
mid = p2.js('CWQ_TEST.state().screen === "play" && !!CWQ_TEST.state().round')
p2.js('STORAGE["cwq_children"] = %s;' % json.dumps(new_children))
wlog_before_evt = p2.js('__writeLog()')
r_def = p2.js('__fireStorage("cwq_children", %s)' % json.dumps(new_children))
wlog2 = p2.jsj('__writes()')
check('E5 mid-round: other tab active change is deferred — active stays c1, notice shown (이 판을 마치면), no write to c2 namespace',
      mid is True and r_def is False and p2.js('CWQ_TEST.d.activeChild()') == 'c1'
      and '이 판을 마치면' in (p2.js('__text("#toast-msg")') or '')
      and not any(str(w[1]).startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for w in wlog2),
      (r_def, p2.js('__text("#toast-msg")'), wlog2))
p2.js('__click("#btn-quit")')
check('E6 after the round ends (그만두기 → home): deferred active c2 is adopted and hub re-renders (chip 바다)',
      p2.js('CWQ_TEST.d.activeChild()') == 'c2' and '바다' in (p2.js('__text("#d-child-chip")') or '')
      and p2.js('__text("#hub-greet .band-chip.is-on")') == '만 5세'
      and all(p2.jsj('__storageRaw()').get(k) == CH2_SEED[k] for k in SEED2), p2.js('__text("#d-child-chip")'))
# 이름·목록 변경만 있는 cwq_children 이벤트 (active 그대로)
renamed = json.dumps({'v': 2, 'active': 'c2', 'list': [
    {'id': 'c1', 'name': '하늘', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다2', 'emoji': '🦊'}]}, ensure_ascii=False, separators=(',', ':'))
p2.js('STORAGE["cwq_children"] = %s;' % json.dumps(renamed))
w_before = p2.js('__writeLog()')
r_ren = p2.js('__fireStorage("cwq_children", %s)' % json.dumps(renamed))
check('E7 cwq_children rename-only event (same active): chip name/emoji refresh from storage, zero writes',
      r_ren is True and '바다2' in (p2.js('__text("#d-child-chip")') or '') and '🦊' in (p2.js('__text("#d-child-chip")') or '')
      and p2.js('__writeLog()') == w_before)

# ============================================================================
# F. 보호자 탭 — 아이별 대시보드 · 수정 · 삭제 · 보호
# ============================================================================
print('\n=== F. PARENT DASHBOARD CARDS · EDIT · DELETE · PROTECTION ===')
SEED_D = dict(SEED2)
SEED_D['cwq_children'] = json.dumps({'v': 2, 'active': 'c1', 'list': [
    {'id': 'c1', 'name': '하늘', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다', 'emoji': '🐰'}]}, ensure_ascii=False, separators=(',', ':'))
SEED_D['cwq_c2_band'] = 'age5'
SEED_D['cwq_c2_stats'] = json.dumps({'rounds': 2, 'answered': 20, 'correct': 18}, separators=(',', ':'))
SEED_D['cwq_c2_streak'] = json.dumps({'count': 3, 'lastDate': '2026-12-21', 'best': 3}, separators=(',', ':'))
SEED_D['cwq_c2_history_1797840000000'] = json.dumps({'mode': 'level', 'level': 'easy', 'score': 9, 'total': 10, 't': 1797840000000}, separators=(',', ':'))
SEED_D['cwq_c2_history_1797841000000'] = json.dumps({'sub': 'play', 'mode': 'play-shadow', 'game': 'shadow', 'tier': 'easy', 'score': 8, 'total': 8, 't': 1797841000000}, separators=(',', ':'))
SEED_D['cwq_c2_history_1797841100000'] = json.dumps({'sub': 'en', 'mode': 'en-pic', 'stage': 'PIC', 'score': 10, 'total': 10, 't': 1797841100000}, separators=(',', ':'))
pF = Page(dict(SEED_D))
unlock(pF)
cards = pF.js('__qa("#d-kids .d-kid-card").length')
check('F1 parent dashboard: 2 child summary cards with avatar·name·band·weekly 국/영/수/놀이 counts·streak; active card marked 지금',
      cards == 2 and pF.js('__text("#d-kid-card-c1 .d-kid-avatar")') == '🐥'
      and pF.js('__text("#d-kid-card-c1 .d-kid-name")') == '하늘' and pF.js('__text("#d-kid-card-c1 .d-kid-band")') == '초1'
      and pF.js('__text("#d-kid-card-c2 .d-kid-avatar")') == '🐰' and pF.js('__text("#d-kid-card-c2 .d-kid-name")') == '바다'
      and pF.js('__text("#d-kid-card-c2 .d-kid-band")') == '만 5세'
      and pF.js('__text("#d-kid-card-c2 .d-kid-week")') == '이번 주 국어 1 · 영어 1 · 수학 0 · 놀이 1'
      and pF.js('__text("#d-kid-card-c2 .d-kid-stats")') == '오늘 3판 · 이번 주 3판 · 연속 3일'
      and pF.js('__q("#d-kid-card-c1").classList.contains("is-on")')
      and pF.js('__text("#d-kid-card-c1 .d-kid-now")') == '지금'
      and not pF.js('!!__q("#d-kid-card-c2 .d-kid-now")'), pF.js('__text("#d-kids")')[:200])
check('F2 c1 card has no delete button (legacy keys protected); c2 card has 수정·삭제 buttons; c2 has no delete for c1',
      not pF.js('!!__q(\'[data-d-kid-del="c1"]\')') and pF.js('!!__q(\'[data-d-kid-edit="c2"]\')')
      and pF.js('!!__q(\'[data-d-kid-del="c2"]\')') and pF.js('!!__q(\'[data-d-kid-edit="c1"]\')'))
# 카드 탭으로 전환 (보호자 탭 유지 · 이 아이 리포트로 갱신)
pF.js('__click(\'[data-d-kid="c2"]\')')
check('F3 tapping c2 card switches child, stays in 보호자 tab, weekly report re-renders for c2 (국+영 2판/20문제 · 놀이는 카드에), c1 keys intact',
      pF.js('CWQ_TEST.d.activeChild()') == 'c2'
      and pF.js('__text("#wd-rounds")') == '2' and pF.js('__text("#wd-questions")') == '20'
      and '🐰 바다' in (pF.js('__text("#d-weekly .d-card-sub")') or '')
      and all(pF.jsj('__storageRaw()').get(k) == SEED_D[k] for k in SEED2))
# 이름 · 나이 수정 (c2: 콩이 · 고양이 · 만 6세)
pF.js('__click(\'[data-d-kid-edit="c2"]\')')
edform = pF.js('__text("#d-kid-form")')
prefilled_ok = (pF.js('__byId("d-kid-name").getAttribute("value")') == '바다'
                and pF.js('__q(\'[data-d-emoji="🐰"]\').classList.contains("is-on")')
                and pF.js('__q(\'[data-d-band="age5"]\').classList.contains("is-on")'))
pF.js('__setVal("#d-kid-name", "콩이")')
pF.js('__click(\'[data-d-emoji="🐱"]\')')
pF.js('__click(\'[data-d-band="age6"]\')')
pF.js('__click("[data-d-form-save]")')
rawF = pF.jsj('__storageRaw()')
check('F4 edit name·avatar·band: prefilled form (바다·🐰·만 5세) → saved c2 = 콩이 🐱 · cwq_c2_band=age6 only (c1 band untouched)',
      edform is not None and prefilled_ok
      and json.loads(rawF['cwq_children'])['list'][1] == {'id': 'c2', 'name': '콩이', 'emoji': '🐱'}
      and rawF['cwq_c2_band'] == 'age6' and rawF['cwq_band'] == SEED2['cwq_band']
      and pF.js('__text("#d-kid-card-c2 .d-kid-band")') == '만 6세'
      and '이름을 바꿨어요' in (pF.js('__text("#d-msg")') or ''))
# 삭제: 확인 단계 필수 (아직 쓰기 0)
beforeDel = pF.js('__writeLog()')
pF.js('__click(\'[data-d-kid-del="c2"]\')')
conf = pF.js('__text("#d-kid-del-confirm")')
check('F5 delete requires in-app confirm (지울까요? + 이름 + 지우기/취소), nothing written yet',
      conf is not None and '지울까요' in conf and '콩이' in conf and '되돌릴 수 없어요' in conf
      and pF.js('__writeLog()') == beforeDel, (conf or '')[:120])
pF.js('__click(\'[data-d-form-cancel]\')')
check('F6 cancel delete: confirm box gone, c2 still exists, zero writes', not pF.js('!!__byId("d-kid-del-confirm")')
      and len(pF.jsj('CWQ_TEST.d.getChildren()')['list']) == 2 and pF.js('__writeLog()') == beforeDel)
pF.js('__click(\'[data-d-kid-del="c2"]\')')
pF.js('__click("[data-d-kid-del-yes]")')
rawDel = pF.jsj('__storageRaw()')
wlog = pF.jsj('__writes()')
removed = [e[1] for e in wlog if e[0] == 'remove']
check('F7 delete c2: removes only cwq_c2_*/cwen_c2_*/cwma_c2_* keys, c1 52키 byte-identical, active → c1, list 1',
      not any(k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in rawDel)
      and all(rawDel.get(k) == SEED2[k] for k in SEED2)
      and json.loads(rawDel['cwq_children'])['active'] == 'c1'
      and len(json.loads(rawDel['cwq_children'])['list']) == 1
      and pF.js('CWQ_TEST.d.activeChild()') == 'c1'
      and len(removed) >= 5 and all(r.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for r in removed)
      and '지웠어요' in (pF.js('__text("#d-msg")') or ''), removed[:8])
guard1 = pF.jsj('CWQ_TEST.d.canDeleteChild("c1")')
check('F8 deleteChild("c1") refused · last remaining child guard returns safety message (한 명뿐) · 52키 intact',
      pF.js('CWQ_TEST.d.deleteChild("c1")') is False
      and guard1['ok'] is False and '한 명뿐' in guard1['msg']
      and 'cwq_stats' in pF.jsj('__storageRaw()')
      and all(pF.jsj('__storageRaw()').get(k) == SEED2[k] for k in SEED2), guard1)
pG1 = Page(dict(SEED_D))
guard2 = pG1.jsj('CWQ_TEST.d.canDeleteChild("c1")')
guard3 = pG1.jsj('CWQ_TEST.d.canDeleteChild("c2")')
check('F9 with 2 children: c1 still protected as 기본 아이 (legacy keys) · c2 deletable',
      guard2['ok'] is False and '기본 아이' in guard2['msg']
      and guard3['ok'] is True and pG1.js('CWQ_TEST.d.deleteChild("c1")') is False
      and pG1.js('__storageRaw()["cwq_stats"]') is not None, (guard2, guard3))

# ============================================================================
# G. JSON 백업 v2 (전체/단일) · 구버전 v1 호환 · 방어
# ============================================================================
print('\n=== G. BACKUP v2 (ALL / ONE CHILD) · LEGACY v1 · PREVIEW · MERGE/OVERWRITE ===')
pG = Page(dict(SEED_D))
unlock(pG)
pG.js('__click(\'[data-d-backup-dl="all"]\')')
exp_all = pG.jsj('CWQ_TEST.d.ui().lastExport')
obj_all = json.loads(exp_all['json'])
rawG = pG.jsj('__storageRaw()')
raw_ck = sorted(k for k in rawG if re.match(r'^(cwq_|cwen_|cwma_)', k))
check('G1 전체 아이 백업: filename mallang-backup-YYYY-MM-DD.json · version 2 · scope all · children[하늘,바다] · summary · every key',
      exp_all['name'] == 'mallang-backup-2026-12-21.json' and obj_all['version'] == 2 and obj_all['scope'] == 'all'
      and [c['name'] for c in obj_all.get('children', [])] == ['하늘', '바다']
      and obj_all['summary'] == {'children': 2, 'keys': len(raw_ck), 'records': len([k for k in raw_ck if 'history_' in k])}
      and sorted(obj_all['keys']) == raw_ck
      and obj_all['keys']['cwq_c2_band'] == 'age5' and obj_all['keys']['cwq_stats'] == SEED2['cwq_stats']
      and obj_all['keys']['cwq_children'] == SEED_D['cwq_children'], (exp_all['name'], obj_all.get('summary')))
# 현재 아이만 백업 (active c1 → c1)
pG.js('__click(\'[data-d-backup-dl="one"]\')')
exp_one1 = pG.jsj('CWQ_TEST.d.ui().lastExport')
obj_one1 = json.loads(exp_one1['json'])
check('G2 현재 아이만 백업(c1): scope one · profile c1 하늘 · only c1 unprefixed keys (no c2 keys, no cwq_children)',
      exp_one1['name'] == 'mallang-backup-2026-12-21-c1.json' and obj_one1['scope'] == 'one'
      and obj_one1['profile']['id'] == 'c1' and obj_one1['profile']['name'] == '하늘'
      and 'cwq_children' not in obj_one1['keys']
      and all(not k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in obj_one1['keys'])
      and len(obj_one1['keys']) == len(raw_ck) - 1 - 6, len(obj_one1['keys']))
# c2 로 전환해 c2 단일 백업
pG.js('CWQ_TEST.d.switchChild("c2")')
pG.js('__click(\'.dock-btn[data-tab="records"]\')')
pG.js('__click(\'[data-d-backup-dl="one"]\')')
exp_one2 = pG.jsj('CWQ_TEST.d.ui().lastExport')
obj_one2 = json.loads(exp_one2['json'])
check('G3 현재 아이만 백업(c2): filename -c2.json · profile 바다 🐰 만 5세 · only c2 prefixed keys',
      exp_one2['name'] == 'mallang-backup-2026-12-21-c2.json' and obj_one2['scope'] == 'one'
      and obj_one2['profile'] == {'id': 'c2', 'name': '바다', 'emoji': '🐰', 'band': 'age5'}
      and all(k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in obj_one2['keys'])
      and 'cwq_c2_stats' in obj_one2['keys'] and 'cwq_c2_band' in obj_one2['keys']
      and len(obj_one2['keys']) == 6, sorted(obj_one2['keys']))
# 단일 백업을 '다른 기기'(c2 가 없는 52키 기기)로 복원
pN = Page(dict(FIX52))
unlock(pN)
pN.js('__importText(%s)' % json.dumps(exp_one2['json']))
prev_one = pN.js('__text("#d-import-preview")')
pend_one = pN.jsj('CWQ_TEST.d.ui().pending')
check('G4 single-child backup onto a device without c2: preview shows 아이 1명 (🐰 바다 · 이 기기에 새로 추가) · 기록 3판 · 키 6개; zero writes',
      prev_one is not None and '아이 1명' in prev_one and '바다' in prev_one and '새로 추가' in prev_one
      and '기록 3판' in prev_one and '키 6개 발견' in prev_one
      and pend_one['scope'] == 'one' and pend_one['addChild'] is True and pend_one['fresh'] == 6 and pend_one['existing'] == 0
      and pN.js('__writeLog()') == '[]', prev_one)
pN.js('__click(\'[data-d-import-mode="overwrite"]\')')
pN.js('__click(\'[data-d-import-apply]\')')
rawN = pN.jsj('__storageRaw()')
chN = json.loads(rawN.get('cwq_children', '{}'))
check('G5 apply → c2 profile auto-added (바다 🐰) + c2 keys restored · all 52 c1 keys byte-identical · dashboard shows 2 cards',
      chN.get('active') == 'c1' and chN.get('list') == [{'id': 'c1', 'name': '첫째', 'emoji': '🐥'}, {'id': 'c2', 'name': '바다', 'emoji': '🐰'}]
      and rawN.get('cwq_c2_stats') == SEED_D['cwq_c2_stats'] and rawN.get('cwq_c2_band') == 'age5'
      and rawN.get('cwq_c2_history_1797841000000') == SEED_D['cwq_c2_history_1797841000000']
      and all(rawN.get(k) == FIX52[k] for k in FIX52)
      and pN.js('__qa("#d-kids .d-kid-card").length') == 2
      and pN.js('__text("#d-kid-card-c2 .d-kid-week")') == '이번 주 국어 1 · 영어 1 · 수학 0 · 놀이 1', (chN, pN.js('__text("#d-msg")')))
# 구버전 v1 백업 (cwq_children 없음 · 접두사 없는 키) → 자동 인식
v1_keys = {k: v for k, v in FIX52.items()}
v1_obj = {'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1,
          'exportedAt': '2026-12-20T00:00:00.000Z', 'keys': v1_keys}
v1_json = json.dumps(v1_obj, ensure_ascii=False)
pV = Page({})
unlock(pV)
pV.js('__importText(%s)' % json.dumps(v1_json))
prev_v1 = pV.js('__text("#d-import-preview")')
pend_v1 = pV.jsj('CWQ_TEST.d.ui().pending')
check('G6 legacy v1 backup auto-detected: preview 아이 1명 (🐥 첫째) · 구버전 백업 · 키 52개 · 기록 N판 · merge/overwrite offered',
      prev_v1 is not None and '키 52개 발견' in prev_v1 and '구버전 백업' in prev_v1
      and '아이 1명' in prev_v1 and '기록' in prev_v1
      and pend_v1['version'] == 1 and pend_v1['scope'] == 'all' and pend_v1['count'] == 52
      and pend_v1['fresh'] == 52 and pV.js('__writeLog()') == '[]', prev_v1)
pV.js('__click(\'[data-d-import-mode="overwrite"]\')')
pV.js('__click(\'[data-d-import-apply]\')')
rawV = pV.jsj('__storageRaw()')
check('G7 legacy v1 restore (overwrite) → all 52 keys restored exactly into c1, dashboard renders fixture (9판·69문제)',
      rawV == FIX52 and pV.js('__text("#wd-rounds")') == '9' and pV.js('__text("#wd-questions")') == '69'
      and pV.jsj('__qa("#d-kids .d-kid-card").length') == 1 and '구버전' not in (pV.js('__text("#d-parent")') or ''))
# 전체 백업 왕복: 2아이 → 빈 기기로 overwrite → 저장소 동일
pR = Page({})
unlock(pR)
pR.js('__importText(%s)' % json.dumps(exp_all['json']))
prev_all = pR.js('__text("#d-import-preview")')
pR.js('__click(\'[data-d-import-mode="overwrite"]\')')
pR.js('__click(\'[data-d-import-apply]\')')
rawR = pR.jsj('__storageRaw()')
check('G8 full v2 round-trip: preview 아이 2명 (하늘 · 바다) · 기록 12판 · overwrite into empty → every key/value identical',
      prev_all is not None and '아이 2명' in prev_all and '하늘' in prev_all and '바다' in prev_all
      and '기록 12판' in prev_all and rawR == obj_all['keys'], (prev_all[:80] if prev_all else None, len(rawR)))
check('G9 after full restore the dashboard shows 2 child cards and c2 summary (오늘 3판 · 이번 주 3판 · 연속 3일)',
      pR.js('__qa("#d-kids .d-kid-card").length') == 2
      and pR.js('__text("#d-kid-card-c2 .d-kid-stats")') == '오늘 3판 · 이번 주 3판 · 연속 3일')
# 병합: 기존 52키 + c1 만 있는 기기에 전체(v2, 2아이) 병합 → 새 키만 들어오고 c1 기존 값 보존
pM = Page(dict(FIX52))
unlock(pM)
bk_all = json.loads(exp_all['json'])
bk_all['keys']['cwq_band'] = 'g3'   # 기존 값(cwq_band=age7)을 덮지 않아야 한다
pM.js('__importText(%s)' % json.dumps(json.dumps(bk_all, ensure_ascii=False)))
pM.js('__click(\'[data-d-import-mode="merge"]\')')
pM.js('__click(\'[data-d-import-apply]\')')
rawM = pM.jsj('__storageRaw()')
chM = json.loads(rawM['cwq_children'])
check('G10 merge: existing cwq_band kept (age7, not g3) · c2 keys added · children from backup [하늘, 바다] active c1',
      rawM['cwq_band'] == FIX52['cwq_band']
      and rawM.get('cwq_c2_stats') == SEED_D['cwq_c2_stats']
      and [c['id'] for c in chM['list']] == ['c1', 'c2'] and chM['list'][0]['name'] == '하늘'
      and chM['list'][1]['name'] == '바다' and chM['active'] == 'c1'
      and all(rawM.get(k) == FIX52[k] for k in FIX52)
      and '병합했어요' in (pM.js('__text("#d-msg")') or ''), chM)
# 잘못된 파일 방어
bad_cases = [
    ('not json', 'JSON 형식'),
    ('[]', '백업 파일 형식'),
    (json.dumps({'app': 'other-app', 'format': 'mallang-backup', 'version': 2, 'scope': 'all', 'keys': {'cwq_stats': '{}'}}), '말랑 낱말 퀴즈 백업'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 4, 'keys': {'cwq_stats': '{}'}}), '버전'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'weird', 'keys': {'cwq_stats': '{}'}}), '범위'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'one', 'keys': {'cwq_stats': '{}'}}), '어느 아이'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'one',
                 'profile': {'id': 'c2', 'name': '바다', 'emoji': '🐰'}, 'keys': {'cwq_c2_stats': '{}', 'cwq_stats': '{}'}}), '다른 아이'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'all',
                 'keys': {'cwq_stats': '{}', 'evil_key': '1'}}), '허용되지 않은 키'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'all',
                 'keys': {'cwq_stats': 123}}), '값 형식'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'all', 'keys': {}}), '가져올 저장값'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'all', 'keys': []}), '저장값'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'one',
                 'profile': {'id': 'c9', 'name': 'x'}, 'keys': {'cwq_stats': '{}'}}), '어느 아이'),
]
pX = Page(dict(FIX52))
unlock(pX)
bad = []
for text, want in bad_cases:
    pX.js('__importText(%s)' % json.dumps(text))
    er = pX.js('__text("#d-import-err")')
    if not (er and want in er and not pX.js('!!__byId("d-import-preview")') and not pX.js('!!__byId("d-import-confirm")')):
        bad.append((text[:50], er))
check('G11 malformed/foreign/mixed backups rejected with clear Korean error, no preview/confirm, zero writes',
      not bad and pX.js('__writeLog()') == '[]' and pX.jsj('__storageRaw()') == FIX52, (bad, pX.js('__writeLog()')))
# 6명 꽉 찬 기기에 이미 있는 아이(c2)의 단일 백업 → 프로필은 그대로, c2 키만 복원
full6 = {k: v for k, v in FIX52.items()}
full6['cwq_children'] = json.dumps({'v': 2, 'active': 'c1', 'list': [
    {'id': 'c1', 'name': '하늘', 'emoji': '🐥'}, {'id': 'c2', 'name': '둘', 'emoji': '🐰'}, {'id': 'c3', 'name': '셋', 'emoji': '🐻'},
    {'id': 'c4', 'name': '넷', 'emoji': '🐼'}, {'id': 'c5', 'name': '다섯', 'emoji': '🦊'}, {'id': 'c6', 'name': '여섯', 'emoji': '🐱'}]},
    ensure_ascii=False, separators=(',', ':'))
full6['cwq_c2_stats'] = json.dumps({'rounds': 7, 'answered': 70, 'correct': 60}, separators=(',', ':'))
pFull = Page(full6)
unlock(pFull)
one_backup = json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 2, 'scope': 'one',
                         'profile': {'id': 'c2', 'name': '바다', 'emoji': '🐰'},
                         'keys': {'cwq_c2_stats': '{"rounds":1,"answered":10,"correct":9}', 'cwq_c2_band': 'age5'}})
pFull.js('__importText(%s)' % json.dumps(one_backup))
prev_full = pFull.js('__text("#d-import-preview")')
pFull.js('__click(\'[data-d-import-mode="overwrite"]\')')
pFull.js('__click(\'[data-d-import-apply]\')')
rawFull = pFull.jsj('__storageRaw()')
check('G12 single-child backup for an existing child on a 6-child device: no new profile added, only c2 keys overwritten, 6 children kept',
      prev_full is not None and '아이 1명' in prev_full and '바다' in prev_full and '새로 추가' not in prev_full
      and json.loads(rawFull['cwq_c2_stats'])['rounds'] == 1 and rawFull['cwq_c2_band'] == 'age5'
      and len(json.loads(rawFull['cwq_children'])['list']) == 6
      and json.loads(rawFull['cwq_children'])['list'][1]['name'] == '둘'
      and all(rawFull.get(k) == FIX52[k] for k in FIX52), prev_full)

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    seen = set()
    for n, d in FAIL:
        if n in seen:
            continue
        seen.add(n)
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL MULTIPROFILE TESTS PASSED')
