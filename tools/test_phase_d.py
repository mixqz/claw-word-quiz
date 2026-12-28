# -*- coding: utf-8 -*-
"""Phase D — 통합 부모 주간 리포트 · 다자녀 프로필(최대 4) · JSON 백업/복원 검증.

검사 항목
  A. 정적: esprima · 외부 URL 0 · alert/confirm/prompt 0 · 번들 < 10.6 MiB · 파일 수 · 새 이미지/오디오 0 · 개인정보/네트워크 0
  B. 로드 무쓰기 + 보호자 확인(7×8=?) + 주간 리포트 기본 표시(첫째 = 기존 접두사 없는 키)
  C. 다자녀: 추가·격리(cwq_c2_*)·전환(허브/복습 배지/기록 갱신)·이름 바꾸기·삭제(그 아이 키만 정리)·최대 4명·허브 아이 칩
  D. 주간 집계 정확성(7일 국·영·수) · 약한 영역 TOP 3(3과목) · 바로 연습하기 딥링크 · 읽기/하트워드/배치 추천
  E. JSON 백업 내려받기(Blob + <a download>) · 복사 대체 · 불러오기 미리보기/확인 · 병합/덮어쓰기 왕복 · 잘못된 파일 거부
  F. Maxi 45키 바이트 보존 · 기록 탭 읽기 전용 · 기존 기록 DOM 셀렉터 불변
"""
import hashlib
import json
import os
import re
import sys
import time as _time

import esprima
import quickjs

_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = _HERE
while _UP and not os.path.isdir(os.path.join(_UP, 'mini-apps')):
    _P = os.path.dirname(_UP)
    if _P == _UP:
        break
    _UP = _P
ROOT = _UP
if os.path.exists(os.path.join(os.path.dirname(_HERE), 'index.html')):
    APP = os.path.dirname(_HERE)
    TOOLS = _HERE
else:
    APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
    TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')

_ORIG_WALK = os.walk
def _walk_app(top):
    # 레포(tools/·README)는 배포 번들에 포함되지 않는다 — 배포 파일만 센다.
    for _r, _d, _f in _ORIG_WALK(top):
        _d[:] = [x for x in _d if x not in ('tools', '.git', '__pycache__')]
        yield _r, _d, [x for x in _f if x not in ('README.md', '.gitignore')]


# 2026-12-21 18:00 KST (모든 fixture 기록보다 뒤, 같은 날)
PINNED_NOW = 1797843600000

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
VOCAB_JS = open(os.path.join(APP, 'ko-vocab.js'), encoding='utf-8').read()
READ_JS = open(os.path.join(APP, 'ko-read.js'), encoding='utf-8').read()
DIAG_JS = open(os.path.join(APP, 'ko-diag.js'), encoding='utf-8').read()
AUDIO_JS = open(os.path.join(APP, 'ko-dict-audio.js'), encoding='utf-8').read()
UNITS_JS = open(os.path.join(APP, 'math-units.js'), encoding='utf-8').read()
ENG_JS = open(os.path.join(APP, 'math-engine.js'), encoding='utf-8').read()
E0_JS = open(os.path.join(APP, 'en-audio-e0.js'), encoding='utf-8').read()
E1_JS = open(os.path.join(APP, 'en-audio-e1.js'), encoding='utf-8').read()
E2_JS = open(os.path.join(APP, 'en-audio-e2.js'), encoding='utf-8').read()
E3_JS = open(os.path.join(APP, 'en-audio-e3.js'), encoding='utf-8').read()
E4_JS = open(os.path.join(APP, 'en-audio-e4.js'), encoding='utf-8').read()
E5_JS = open(os.path.join(APP, 'en-audio-e5.js'), encoding='utf-8').read()
E6_JS = open(os.path.join(APP, 'en-audio-e6.js'), encoding='utf-8').read()
HW_JS = open(os.path.join(APP, 'en-audio-hw.js'), encoding='utf-8').read()
IMG1_JS = open(os.path.join(APP, 'en-imgdata-e1.js'), encoding='utf-8').read()
IMG23_JS = open(os.path.join(APP, 'en-imgdata-e23.js'), encoding='utf-8').read()
IMG456_JS = open(os.path.join(APP, 'en-imgdata-e456.js'), encoding='utf-8').read()
PIC_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js')]
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()
D_BLOCK_SRC = open(os.path.join(TOOLS, 'd_phase_block.js'), encoding='utf-8').read()
D_CSS_SRC = open(os.path.join(TOOLS, 'd_phase.css'), encoding='utf-8').read()
WORDS = json.load(open(os.path.join(APP, 'docs', 'words-v40.json'), encoding='utf-8'))
FIX45 = json.load(open(os.path.join(TOOLS, 'state_before_phase_d_values.json'), encoding='utf-8'))
assert len(FIX45) == 45

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
IMGDATA_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                       key=lambda x: int(x.split('-')[1].split('.')[0]))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]

APP_JS = [UNITS_JS, ENG_JS, E0_JS, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS, HW_JS, IMG1_JS, IMG23_JS, IMG456_JS] + PIC_JS + [
          VOCAB_JS, READ_JS, DIAG_JS, AUDIO_JS]


def kst_ms(y, mo, d, h, mi, s=0):
    return int(_time.mktime((y, mo, d, h, mi, s, 0, 0, -1)) * 1000)


assert kst_ms(2026, 12, 21, 18, 0, 0) == PINNED_NOW, kst_ms(2026, 12, 21, 18, 0, 0)


def day_ms(day, h, mi=0):
    """2026-12-<day> HH:MM KST → epoch ms."""
    return kst_ms(2026, 12, day, h, mi, 0)


HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __texts(sel){ return document.querySelectorAll(sel).map(function(e){ return e.textContent; }); }
function __storageRaw(){ return JSON.parse(__snapshotStorage()); }
function __storage(){
  var raw = __storageRaw(); var out = {};
  for (var k in raw){ if (!Object.prototype.hasOwnProperty.call(raw, k)) continue; try { out[k] = JSON.parse(raw[k]); } catch (e) { out[k] = raw[k]; } }
  return out;
}
function __dState(){ return CWQ_TEST.state(); }
function __dui(){ return CWQ_TEST.d.ui(); }
function __setVal(sel, v){ var el = document.querySelector(sel); if (!el) throw new Error('no input: ' + sel); el.value = v; return el.value; }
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
  for (var i = 0; i < cw.length; i++){
    if (cw[i].textContent === want){ cw[i].parentNode.click(); return q; }
  }
  throw new Error('choice missing');
}
function __answerNext(correct){
  __answer(correct);
  var nb = document.getElementById('btn-next');
  if (nb) nb.click();
  return true;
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
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; } ;
  __SFX__.created++;
};
/* Phase D 스텁: Blob · URL · FileReader · 클립보드 · <a download> 포착 */
window.__BLOBS__ = [];
window.Blob = function(parts, opts){ this.parts = parts; this.type = opts && opts.type; window.__BLOBS__.push(this); };
window.__REVOKED__ = [];
var __URLN__ = 0;
window.URL = {
  createObjectURL: function(blob){ __URLN__++; return 'blob:mock/' + __URLN__; },
  revokeObjectURL: function(u){ window.__REVOKED__.push(u); }
};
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
window.__CLIP__ = { text: null, calls: 0 };
window.navigator = { clipboard: { writeText: function(t){ window.__CLIP__.text = String(t); window.__CLIP__.calls++; } } };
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
        for s in APP_JS:
            self.ctx.eval(s)
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)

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
    """기록 탭 열고 보호자 확인(7×8 → 56) 통과."""
    p.js('__click(\'.dock-btn[data-tab="records"]\')')
    p.js('__click(\'[data-d-gate="56"]\')')


# ============================================================================
# A. 정적 검사
# ============================================================================
print('\n=== A. STATIC: SYNTAX · SIZE · PRIVACY ===')
try:
    esprima.parseScript(INLINE)
    syn = True
except Exception as e:
    syn = str(e)
check('A1 esprima syntax pass: inline script (Phase D included)', syn is True, syn)
check('A2 zero external URLs in index.html', 'http://' not in HTML and 'https://' not in HTML and '//cdn' not in HTML)
check('A3 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('A4 no network APIs or geolocation in inline (navigator.share/clipboard only as optional guarded share fallback)',
      not re.search(r'\b(fetch|XMLHttpRequest|WebSocket)\s*\(', INLINE) and 'geolocation' not in INLINE
      and INLINE.count('navigator.clipboard') <= 3 and 'navigator.share' in INLINE
      and 'dUi.shareCopy = txt' in INLINE)
check('A5 Phase D markers present: sGet/sSet/sRemove/sKeys · cwq_children · 7 × 8 = ? · mallang-backup- · data-d-gate',
      all(x in INLINE for x in ('function sGet(', 'function sSet(', 'function sRemove(', 'function sKeys(',
                                 'cwq_children', '7 × 8 = ?', 'mallang-backup-', 'data-d-gate', 'accept=".json,application/json"')))
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
uploaded = [f for f in app_files if not f.startswith('docs/')]
rt_files = [f for f in app_files if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-')
            or (f.startswith('en-audio-') and f.endswith('.js')) or f in ('math-units.js', 'math-engine.js')
            or f.endswith('.mp3') or f in ('ko-vocab.js', 'ko-read.js', 'ko-diag.js', 'ko-dict-audio.js')]
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in rt_files)
print('  app files: %d (docs %d, uploaded %d) · runtime: %d bytes (%.3f MiB)' % (
    len(app_files), len(app_files) - len(uploaded), len(uploaded), runtime_bytes, runtime_bytes / 1048576))
check('A6 runtime bundle strictly under 14.0 MiB (pic300 audio sprites 2.75 MiB added)', runtime_bytes < int(14.0 * 1024 * 1024), runtime_bytes)
check('A7 folder file count at most 82 (v9 adds toddler-play-data.js · toddler-play.js)', len(app_files) <= 82, len(app_files))
check('A8 uploaded (non-docs) files: 60 files (58 + toddler-play-data/engine 2) · 10 mp3 · fonts unbundled',
      len(uploaded) == 60 and len([f for f in uploaded if f.endswith('.mp3')]) == 10
      and not any(f.startswith('fonts/') for f in uploaded)
      and len([f for f in uploaded if f.startswith('ko-') or f.startswith('en-') or f.startswith('imgdata-') or f.endswith('.mp3') or f in ('math-units.js', 'math-engine.js')]) > 0, len(uploaded))
check('A9 privacy: Phase D has no tel/email inputs, only nickname(≤10) + file(.json) inputs',
      'type="tel"' not in INLINE and 'type="email"' not in INLINE and 'maxlength="10"' in INLINE
      and '실명 말고 별명만' in INLINE)
check('A10 existing records selectors untouched in Phase D CSS/HTML (no new .stat/.prow/.hist-row/.weak-name/.ring-inner)',
      'class="stat"' not in (D_BLOCK_SRC + D_CSS_SRC)
      and not re.search(r'(?<![a-z-])(weak-name|ring-inner|hist-row|prow|rec-line|pbar|best-score)(?![a-z-])', D_BLOCK_SRC + D_CSS_SRC))

# ============================================================================
# B. 로드 무쓰기 · 보호자 확인 · 첫째(c1) 기본 리포트
# ============================================================================
print('\n=== B. ZERO-WRITE LOAD · PARENT GATE · CHILD #1 (UNPREFIXED KEYS) ===')
p = Page(dict(FIX45))
raw0 = p.jsj('__storageRaw()')
check('B1 load with Maxi 45 keys: zero localStorage writes, byte-identical, no cwq_children created',
      p.js('__writeLog()') == '[]' and raw0 == FIX45 and 'cwq_children' not in raw0, p.js('__writeLog()'))
check('B2 single child (default): hub has compact profile chip (opens #profile-sheet); band pills + 이어하기 CTA intact',
      p.js('!!__byId("d-child-chip")') and p.js('__q("#d-child-chip").getAttribute("aria-haspopup")') == 'dialog'
      and p.js('__byId("profile-sheet").hidden') is True
      and p.js('__qa("#hub-greet .band-chip").length') == 7
      and p.js('!!__byId("continue-cta")') and '이어하기' in (p.js('__text("#hub-today")') or '') or '바로 시작하기' in (p.js('__text("#hub-today")') or ''))
p.js('__click(\'.dock-btn[data-tab="records"]\')')
check('B3 records tab: parent gate shown (7 × 8 = ? with 4 options), dashboard hidden, zero writes',
      p.js('!!__byId("d-gate")') and p.js('__text("#d-gate-q")') == '7 × 8 = ?'
      and p.js('__qa("#d-gate .d-gate-opt").length') == 4
      and not p.js('!!__byId("d-weekly")') and p.js('__writeLog()') == '[]',
      p.js('__writeLog()'))
p.js('__click(\'[data-d-gate="54"]\')')
check('B4 wrong gate answer (54): stays locked with gentle message, zero writes',
      not p.js('!!__byId("d-weekly")') and '다시' in (p.js('__text("#d-gate-msg")') or '') and p.js('__writeLog()') == '[]',
      p.js('__text("#d-gate-msg")'))
p.js('__click(\'[data-d-gate="56"]\')')
check('B5 correct gate answer (56): unlocks dashboard (#d-kids, #d-weekly, #d-backup), still zero writes',
      p.js('!!__byId("d-kids")') and p.js('!!__byId("d-weekly")') and p.js('!!__byId("d-backup")')
      and not p.js('!!__byId("d-gate")') and p.js('__writeLog()') == '[]', p.js('__writeLog()'))
check('B6 child #1 dashboard reads unprefixed keys: 9 rounds · 69 questions · 88% · 2/7 days · streak 1',
      p.js('__text("#wd-rounds")') == '9' and p.js('__text("#wd-questions")') == '69'
      and p.js('__text("#wd-acc")') == '88%' and p.js('__text("#wd-days-active")') == '2/7'
      and '1일' in (p.js('__text("#wd-streak")') or ''),
      [p.js('__text("#wd-rounds")'), p.js('__text("#wd-questions")'), p.js('__text("#wd-acc")'), p.js('__text("#wd-days-active")')])
check('B7 child #1 progress chips: 읽은 글 0 / 40편 · 하트워드 0 / 220 · 배치 추천 아직 진단 전',
      p.js('__text("#wd-read")') == '0 / 40편' and p.js('__text("#wd-heart")') == '0 / 220'
      and p.js('__text("#wd-place")') == '아직 진단 전',
      [p.js('__text("#wd-read")'), p.js('__text("#wd-heart")'), p.js('__text("#wd-place")')])
check('B8 fixture has no below-100% weak area → warm empty message (no fake weak rows)',
      p.js('__qa("#d-weekly .wd-weak-row").length') == 0 and '아직 살펴볼 기록이 없어요' in (p.js('__text("#wd-weak-box")') or ''))
# 기존 기록 탭 셀렉터 유지
check('B9 legacy Korean records DOM intact (7 prow, .stat strong ["8","59","86%"], ring)',
      p.js('__qa("#view-records .prow").length') == 7
      and p.jsj('__texts("#view-records .stat strong")') == ['8', '59', '86%']
      and p.js('__q("#view-records .ring-inner").textContent') == '0%',
      p.jsj('__texts("#view-records .stat strong")'))

# ============================================================================
# C. 다자녀 프로필
# ============================================================================
print('\n=== C. MULTI-CHILD PROFILES: ISOLATION · SWITCH · RENAME · DELETE · MAX 4 ===')
p = Page(dict(FIX45))
unlock(p)
kids0 = p.js('__text("#d-kids")')
check('C1 default profile list: 1 / 6명 · 🐥 첫째 active card (나이 배지) · no delete button for c1',
      '1 / 6명' in kids0 and p.js('__qa("#d-kids .d-kid-card").length') == 1
      and p.js('__text("#d-kid-card-c1 .d-kid-avatar")') == '🐥'
      and p.js('__text("#d-kid-card-c1 .d-kid-name")') == '첫째'
      and p.js('__text("#d-kid-card-c1 .d-kid-band")') == '초1'
      and p.js('__q("#d-kid-card-c1").classList.contains("is-on")')
      and not p.js('!!document.querySelector("[data-d-kid-del]")'), kids0[:120])
p.js('__click(\'[data-d-kid-add]\')')
form_txt = p.js('__text("#d-kid-form")')
check('C2 add form: nickname input (maxlength 10) + 8 emoji choices + 실명 금지 note',
      p.js('!!__byId("d-kid-name")') and p.js('__byId("d-kid-name").getAttribute("maxlength")') == '10'
      and p.js('__qa("#d-kid-form [data-d-emoji]").length') == 8
      and '실명 말고 별명만' in form_txt, form_txt[:120])
p.js('__setVal("#d-kid-name", "둘째")')
p.js('__click(\'[data-d-emoji="🐰"]\')')
check('C3 emoji tap re-renders form keeping typed nickname and selects 🐰',
      p.js('__byId("d-kid-name").getAttribute("value")') == '둘째'
      and p.js('__q(\'[data-d-emoji="🐰"]\').classList.contains("is-on")'))
# 빈 별명 검증
p.js('__click(\'[data-d-form-cancel]\')')
p.js('__click(\'[data-d-kid-add]\')')
p.js('__setVal("#d-kid-name", "   ")')
p.js('__click(\'[data-d-form-save]\')')
check('C4 empty nickname rejected in-app with message; no cwq_children written',
      p.js('!!__byId("d-kid-form-err")') and '별명' in (p.js('__text("#d-kid-form-err")') or '')
      and 'cwq_children' not in p.jsj('__storageRaw()') and p.js('__writeLog()') == '[]',
      p.js('__writeLog()'))
p.js('__setVal("#d-kid-name", "둘째")')
p.js('__click(\'[data-d-emoji="🐰"]\')')
p.js('__click(\'[data-d-form-save]\')')
rawC = p.jsj('__storageRaw()')
kidsJson = json.loads(rawC.get('cwq_children', '{}'))
check('C5 added child #2: cwq_children saved (active c2 · list [🐥 첫째, 🐰 둘째]); only cwq_children written',
      kidsJson.get('active') == 'c2' and len(kidsJson.get('list', [])) == 2
      and kidsJson['list'][0] == {'id': 'c1', 'name': '첫째', 'emoji': '🐥'}
      and kidsJson['list'][1] == {'id': 'c2', 'name': '둘째', 'emoji': '🐰'}
      and json.loads(p.js('__writeLog()')) == [['set', 'cwq_children']]
      and p.js('CWQ_TEST.d.activeChild()') == 'c2',
      (kidsJson, p.js('__writeLog()')))
check('C6 child #1 keys untouched after adding child #2 (all 45 byte-identical, no new unprefixed keys)',
      all(rawC.get(k) == FIX45[k] for k in FIX45)
      and all(k == 'cwq_children' for k in (set(rawC) - set(FIX45))),
      [k for k in (set(rawC) - set(FIX45)) if k != 'cwq_children'][:5])
check('C7 records view now shows 2 child cards with c2 active + 🐰 둘째 on the report',
      p.js('__qa("#d-kids .d-kid-card").length') == 2
      and p.js('__q(\'[data-d-kid="c2"]\').classList.contains("is-on")')
      and p.js('__q("#d-kid-card-c2").classList.contains("is-on")')
      and '🐰 둘째' in (p.js('__text("#d-weekly .d-card-sub")') or ''))
# 둘째로 한 판(첫 문제만 틀림) → c2 접두사 키만 생성
p.js('__click(\'.dock-btn[data-tab="today"]\')')
chip_text = p.js('__text("#d-child-chip")')
check('C8 hub header shows compact child chip (🐰 둘째 ▾) when ≥2 children',
      chip_text is not None and '🐰' in chip_text and '둘째' in chip_text and '▾' in chip_text, chip_text)
p.js('__click(\'.subject-tab[data-subject="ko"]\')')
p.js('__click(\'[data-ko-mode="quiz"]\')')
p.js('__click(\'#quiz-tiers [data-play-tier="easy"]\')')
for i in range(10):
    p.js('__answerNext(%s)' % ('false' if i == 0 else 'true'))
rawRound = p.jsj('__storageRaw()')
newKeys = set(rawRound) - set(FIX45) - {'cwq_children'}
prefixed_ok = all(k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in newKeys)
check('C9 after child #2 round: every new key is cwq_c2_*/cwen_c2_*/cwma_c2_* (c2 isolation)',
      prefixed_ok and 'cwq_c2_stats' in rawRound and 'cwq_c2_streak' in rawRound
      and any(k.startswith('cwq_c2_history_') for k in newKeys)
      and any(k.startswith('cwq_c2_card_') for k in newKeys),
      sorted(newKeys)[:12])
st2 = json.loads(rawRound['cwq_c2_stats'])
check('C10 c2 stats=1 round/10/≤9 correct · c1 stats byte-identical · c1 cards untouched',
      st2['rounds'] == 1 and st2['answered'] == 10 and st2['correct'] == 9
      and rawRound['cwq_stats'] == FIX45['cwq_stats'] and rawRound['cwq_streak'] == FIX45['cwq_streak']
      and all(rawRound.get(k) == FIX45[k] for k in FIX45),
      (st2, rawRound.get('cwq_stats')))
# 복습 배지: c2 는 방금 틀린 카드 1개 대기 (box 0) / c1 은 대기 0
badge2 = p.js('__byId("review-badge").textContent')
hidden2 = p.js('__byId("review-badge").hidden')
check('C11 c2 review badge shows its own due card (1), not c1', badge2 == '1' and hidden2 is False, (badge2, hidden2))
# 기록 탭 → c1 로 전환
p.js('__click(\'.dock-btn[data-tab="records"]\')')
check('C12 c2 records summary reflects its own round (1판/10문제/90%) and weekly 1 round',
      p.js('__text("#wd-rounds")') == '1' and p.js('__text("#wd-questions")') == '10'
      and p.js('__text("#wd-acc")') == '90%', [p.js('__text("#wd-rounds")'), p.js('__text("#wd-acc")')])
p.js('__click(\'[data-d-kid="c1"]\')')
rawC1 = p.jsj('__storageRaw()')
check('C13 switch to c1: active saved c1; records shows c1 fixture again (9판·69문제·88%), c2 keys intact',
      json.loads(rawC1['cwq_children'])['active'] == 'c1' and p.js('CWQ_TEST.d.activeChild()') == 'c1'
      and p.js('__text("#wd-rounds")') == '9' and p.js('__text("#wd-questions")') == '69'
      and p.js('__text("#wd-acc")') == '88%'
      and all(rawC1.get(k) == FIX45[k] for k in FIX45)
      and any(k.startswith('cwq_c2_') for k in rawC1), [p.js('__text("#wd-rounds")'), rawC1.get('cwq_c2_stats')])
# 허브로 돌아가면 c1 이 보이고 복습 배지도 c1(0 → 숨김)
fix_due = sum(1 for k, v in FIX45.items() if (k.startswith('cwq_card_') or k.startswith('cwen_card_')) and json.loads(v).get('due', 0) <= PINNED_NOW)
p.js('__click(\'.dock-btn[data-tab="today"]\')')
check('C14 hub after switching to c1: chip shows 🐥 첫째; review badge switches to c1 own due cards (%d)' % fix_due,
      '🐥' in (p.js('__text("#d-child-chip")') or '') and '첫째' in (p.js('__text("#d-child-chip")') or '')
      and p.js('__byId("review-badge").textContent') == str(fix_due)
      and p.js('__byId("review-badge").hidden') is (fix_due == 0),
      (p.js('__text("#d-child-chip")'), p.js('__byId("review-badge").textContent'), p.js('__byId("review-badge").hidden')))
# 이름 바꾸기 (c2 로 전환 후)
p.js('__click(\'.dock-btn[data-tab="records"]\')')
p.js('__click(\'[data-d-kid="c2"]\')')
p.js('__click(\'[data-d-kid-edit="c2"]\')')
check('C15 rename form prefilled with c2 name/emoji/band', p.js('__byId("d-kid-name").getAttribute("value")') == '둘째'
      and p.js('__q(\'[data-d-emoji="🐰"]\').classList.contains("is-on")')
      and p.js('__q(\'[data-d-band="g1"]\').classList.contains("is-on")'))
p.js('__setVal("#d-kid-name", "콩이")')
p.js('__click(\'[data-d-emoji="🐱"]\')')
p.js('__click(\'[data-d-form-save]\')')
kidsR = json.loads(p.jsj('__storageRaw()')['cwq_children'])
check('C16 rename child #2 → 콩이 🐱 (c1 keys still byte-identical; active stays c2)',
      kidsR['list'][1] == {'id': 'c2', 'name': '콩이', 'emoji': '🐱'} and kidsR['active'] == 'c2'
      and all(p.jsj('__storageRaw()').get(k) == FIX45[k] for k in FIX45)
      and '🐱' in (p.js('__text("#d-weekly .d-card-sub")') or '')
      and '이름을 바꿨어요' in (p.js('__text("#d-msg")') or ''), (kidsR, p.js('__text("#d-msg")')))
# 지우기: 페이지 안 확인 UI
beforeDel = p.js('__writeLog()')
p.js('__click(\'[data-d-kid-del="c2"]\')')
conf = p.js('__text("#d-kid-del-confirm")')
check('C17 delete shows in-app confirm (no window.confirm): "지울까요?" + 지우기/취소, still no writes',
      conf is not None and '지울까요' in conf and '콩이' in conf and p.js('__writeLog()') == beforeDel, conf[:120])
p.js('__click(\'[data-d-kid-del-yes]\')')
rawD = p.jsj('__storageRaw()')
logD = json.loads(p.js('__writeLog()'))
removed = [e[1] for e in logD if e[0] == 'remove']
check('C18 delete c2: all cwq_c2_*/cwen_c2_*/cwma_c2_* keys removed, c1 keys byte-identical, active back to c1',
      not any(k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for k in rawD)
      and all(rawD.get(k) == FIX45[k] for k in FIX45)
      and json.loads(rawD['cwq_children'])['active'] == 'c1'
      and len(json.loads(rawD['cwq_children'])['list']) == 1
      and p.js('CWQ_TEST.d.activeChild()') == 'c1'
      and len(removed) >= 4 and all(r.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_')) for r in removed),
      (sorted(rawD)[:5], removed[:5]))
check('C19 after delete: 1 card (🐥 첫째), weekly back to c1 fixture, no delete button for c1, message shown',
      p.js('__qa("#d-kids .d-kid-card").length') == 1 and p.js('__text("#wd-questions")') == '69'
      and not p.js('!!document.querySelector("[data-d-kid-del]")')
      and '지웠어요' in (p.js('__text("#d-msg")') or ''),
      [p.js('__text("#wd-questions")'), p.js('__text("#d-msg")')])
check('C20 deleteChild("c1") is refused by API', p.js('CWQ_TEST.d.deleteChild("c1")') is False and 'cwq_stats' in p.jsj('__storageRaw()'))

# 최대 6명 + 허브 프로필 칩 → #profile-sheet 1탭 전환
p3 = Page(dict(FIX45))
unlock(p3)
p3.js('CWQ_TEST.d.addChild("둘", "🐰")')
p3.js('CWQ_TEST.d.addChild("셋", "🐻")')
p3.js('CWQ_TEST.d.addChild("넷", "🐼")')
p3.js('CWQ_TEST.d.addChild("다섯", "🦊")')
p3.js('CWQ_TEST.d.addChild("여섯", "🐱")')
p3.js('__click(\'.dock-btn[data-tab="records"]\')')
p3.js('__click(\'[data-d-kid="c1"]\')')
kids6txt = p3.js('__text("#d-kids")')
check('C21 up to 6 children (c1~c6): add button hidden at 6 with max note; 7th refused',
      '6 / 6명' in kids6txt and '최대 6명' in kids6txt and not p3.js('!!document.querySelector("[data-d-kid-add]")')
      and p3.js('CWQ_TEST.d.addChild("일곱", "🐶")') is False
      and len(p3.jsj('CWQ_TEST.d.getChildren()')['list']) == 6,
      (kids6txt[:80], p3.jsj('CWQ_TEST.d.getChildren()')['list']))
p3.js('__click(\'.dock-btn[data-tab="today"]\')')
c0 = p3.js('__text("#d-child-chip")')
p3.js('__click("#d-child-chip")')
sh_txt = p3.js('__text("#profile-sheet")')
p3.js('__click(\'[data-ps-kid="c2"]\')')
c1 = p3.js('__text("#d-child-chip")')
a1 = json.loads(p3.jsj('__storageRaw()')['cwq_children'])['active']
p3.js('__click("#d-child-chip")')
p3.js('__click(\'[data-ps-kid="c3"]\')')
c2 = p3.js('__text("#d-child-chip")')
check('C22 hub profile chip opens #profile-sheet; 1-tap kid card switches (c1 → c2 → c3) and saves active',
      '🐥' in c0 and '🐰' in sh_txt and '🐻' in sh_txt and '🐱' in sh_txt
      and '🐰' in c1 and '🐻' in c2 and a1 == 'c2'
      and p3.js('__byId("profile-sheet").hidden') is True,
      (c0, c1, c2, a1))
# 닉네임 정리/이스케이프
p4 = Page(dict(FIX45))
unlock(p4)
p4.js('CWQ_TEST.d.addChild("<b>x</b>", "🐱")')
p4.js('__click(\'.dock-btn[data-tab="records"]\')')
kidsHtml = p4.js('__byId("d-kids").innerHTML')
kidNames = p4.jsj('__texts("#d-kids .d-kid-name")')
check('C23 nickname sanitized (trim/≤10) and rendered escaped (no raw HTML injection)',
      json.loads(p4.jsj('__storageRaw()')['cwq_children'])['list'][1]['name'] == '<b>x</b>'
      and kidNames == ['첫째', '<b>x</b>']
      and p4.js('__qa("#d-kids .d-kid-name b").length') == 0,
      (kidNames, kidsHtml[:160]))
check('C24 nickname capped at 10 chars', p4.js('CWQ_TEST.d.renameChild("c2", "1234567890ABCDEF", "🐱")') is True
      and json.loads(p4.jsj('__storageRaw()')['cwq_children'])['list'][1]['name'] == '1234567890')

# ============================================================================
# D. 주간 리포트 집계 · 약한 영역 TOP 3 · 딥링크
# ============================================================================
print('\n=== D. WEEKLY AGGREGATION · WEAK TOP 3 · DEEP LINKS ===')
SEED_W = {k: v for k, v in FIX45.items() if not k.startswith('cwq_history_')}
hist_defs = [
    (day_ms(21, 9), {'mode': 'level', 'level': 'easy', 'score': 7, 'total': 10, 't': day_ms(21, 9)}),
    (day_ms(21, 10), {'mode': 'level', 'level': 'medium', 'score': 9, 'total': 10, 't': day_ms(21, 10)}),
    (day_ms(21, 11), {'mode': 'en-word', 'sub': 'en', 'stage': 'E2', 'score': 8, 'total': 10, 't': day_ms(21, 11)}),
    (day_ms(21, 12), {'mode': 'en-word', 'sub': 'en', 'stage': 'E2', 'score': 10, 'total': 10, 't': day_ms(21, 12)}),
    (day_ms(20, 10), {'mode': 'ma-unit', 'sub': 'ma', 'unit': 'm_add2_carry', 'score': 5, 'total': 8, 't': day_ms(20, 10)}),
    (day_ms(18, 10), {'mode': 'ko-dict', 'sub': 'ko', 'score': 6, 'total': 10, 't': day_ms(18, 10)}),
    (day_ms(13, 10), {'mode': 'level', 'level': 'easy', 'score': 2, 'total': 10, 't': day_ms(13, 10)}),  # 창 밖(8일 전)
]
for ts, obj in hist_defs:
    SEED_W['cwq_history_%d' % ts] = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
SEED_W['cwq_stats'] = json.dumps({'rounds': 8, 'answered': 59, 'correct': 51,
                                 'byCat': {'vowel': {'a': 5, 'c': 2}, 'morph': {'a': 4, 'c': 3}, 'batchim': {'a': 5, 'c': 5}}},
                                separators=(',', ':'))
SEED_W['cwq_ko_dict'] = json.dumps({'rounds': 1, 'answered': 5, 'correct': 4}, separators=(',', ':'))
SEED_W['cwq_ko_vocab'] = json.dumps({'rounds': 1, 'answered': 5, 'correct': 3,
                                    'byRel': {'antonym': {'a': 3, 'c': 1}, 'synonym': {'a': 2, 'c': 2}}}, separators=(',', ':'))
SEED_W['cwq_read_stats'] = json.dumps({'reads': 2, 'answered': 2, 'correct': 1,
                                      'byLevel': {'L1': {'a': 1, 'c': 1}, 'L2': {'a': 1, 'c': 0}}}, separators=(',', ':'))
SEED_W['cwq_read_r01'] = json.dumps({'reads': 2, 'qOk': 1, 'qTotal': 1, 'last': day_ms(20, 12)}, separators=(',', ':'))
SEED_W['cwq_read_r05'] = json.dumps({'reads': 1, 'qOk': 0, 'qTotal': 1, 'last': day_ms(21, 8)}, separators=(',', ':'))
SEED_W['cwq_place_ko'] = json.dumps({'band': '보통', 'bandId': 'st2', 'label': '보통 · 초1', 'sub': '초1',
                                    'ts': day_ms(20, 9), 'correct': 7, 'total': 12,
                                    'perCat': {'spell': {'a': 4, 'c': 3}, 'vocab': {'a': 4, 'c': 2}, 'read': {'a': 4, 'c': 2}}},
                                   ensure_ascii=False, separators=(',', ':'))
SEED_W['cwen_stats'] = json.dumps({'rounds': 2, 'answered': 20, 'correct': 18,
                                  'bySkill': {'E2:e-o': {'a': 2, 'c': 0}, 'p-b': {'a': 3, 'c': 1}, 'a-o': {'a': 5, 'c': 5}}},
                                 separators=(',', ':'))
SEED_W['cwma_stats'] = json.dumps({'rounds': 1, 'answered': 8, 'correct': 5,
                                  'bySkill': {'add2_carry.ones': {'a': 4, 'c': 0}, 'add2_carry.to_hundred': {'a': 4, 'c': 2}},
                                  'byErr': {'forgot_carry': 2}}, separators=(',', ':'))
for w in ('the', 'and'):
    SEED_W['cwen_card_en:hw:' + w] = json.dumps({'box': 5, 'due': PINNED_NOW + 86400000, 'wrongCount': 0, 'okCount': 5,
                                               'last': day_ms(20, 9), 'manual': False}, separators=(',', ':'))
SEED_W['cwen_card_en:hw:a'] = json.dumps({'box': 2, 'due': PINNED_NOW + 86400000, 'wrongCount': 0, 'okCount': 2,
                                         'last': day_ms(20, 9), 'manual': False}, separators=(',', ':'))
SEED_W['cwq_streak'] = json.dumps({'count': 5, 'lastDate': '2026-12-21', 'best': 5}, separators=(',', ':'))

pw = Page(dict(SEED_W))
unlock(pw)
wk = pw.jsj('CWQ_TEST.d.weakTop()')
check('D1 7-day totals: 6 rounds · 58 questions · 78% (out-of-window 8-days-ago round excluded)',
      pw.js('__text("#wd-rounds")') == '6' and pw.js('__text("#wd-questions")') == '58'
      and pw.js('__text("#wd-acc")') == '78%' and pw.js('__text("#wd-days-active")') == '3/7'
      and '5일' in pw.js('__text("#wd-streak")'),
      [pw.js('__text("#wd-rounds")'), pw.js('__text("#wd-questions")'), pw.js('__text("#wd-acc")'), pw.js('__text("#wd-days-active")')])
check('D2 per-subject 7-day splits: 국어 3판 30문제 73% · 영어 2판 20문제 90% · 수학 1판 8문제 63%',
      pw.jsj('__texts("#wd-subs .wd-sub-rounds")') == ['3판', '2판', '1판']
      and '30문제 · 73%' in pw.jsj('__texts("#wd-subs .wd-sub-meta")')[0]
      and '20문제 · 90%' in pw.jsj('__texts("#wd-subs .wd-sub-meta")')[1]
      and '8문제 · 63%' in pw.jsj('__texts("#wd-subs .wd-sub-meta")')[2],
      pw.jsj('__texts("#wd-subs .wd-sub-meta")'))
days = pw.jsj('__qa("#wd-days .wd-day").map(function(e){ return {on: e.classList.contains("is-on"), today: e.classList.contains("is-today"), h: e.querySelector("i").style.height, lbl: e.querySelector(".wd-day-lbl").textContent}; })')
check('D3 7-day strip: 7 bars · 3 active days · today highlighted · heights 100%(12-21)/20%(12-20)/25%(12-18)/0% others',
      len(days) == 7 and sum(1 for d in days if d['on']) == 3 and days[6]['today'] is True
      and days[6]['h'] == '100%' and days[5]['h'] == '20%' and days[3]['h'] == '25%'
      and all(d['h'] == '0%' for i, d in enumerate(days) if i not in (3, 5, 6)),
      days)
check('D4 weak TOP 3 spans all 3 subjects: ① 수학 받아올림 있는 두 자리 덧셈 25% ② 영어 e ↔ o 0% ③ 국어 모음 ㅐ·ㅔ 40%',
      len(wk) == 3 and [w['sub'] for w in wk] == ['ma', 'en', 'ko']
      and wk[0]['label'] == '받아올림 있는 두 자리 덧셈' and wk[0]['token'] == 'ma-unit|m_add2_carry'
      and abs(wk[0]['acc'] - 0.25) < 1e-9 and wk[0]['a'] == 8
      and wk[1]['label'] == 'e ↔ o' and wk[1]['token'] == 'en-word|E2' and wk[1]['acc'] == 0 and wk[1]['a'] == 2
      and wk[2]['label'] == '모음 ㅐ·ㅔ' and wk[2]['token'] == 'ko-cat|vowel' and abs(wk[2]['acc'] - 0.4) < 1e-9 and wk[2]['a'] == 5,
      wk)
rows = pw.jsj('__qa("#d-weekly .wd-weak-row").map(function(e){ return e.textContent; })')
links = pw.jsj('__qa("#d-weekly .wd-weak-row .wd-go").map(function(e){ return e.getAttribute("data-d-link"); })')
check('D5 TOP 3 rows rendered with subject tags, accuracy, and 바로 연습하기 deep-link tokens',
      len(rows) == 3 and all('바로 연습하기' in r for r in rows)
      and all('정답률' in r for r in rows)
      and links == ['ma-unit|m_add2_carry', 'en-word|E2', 'ko-cat|vowel']
      and '수학' in rows[0] and '영어' in rows[1] and '국어' in rows[2]
      and '받아올림 누락' in rows[0] and '합이 10을 넘을 때' in rows[0]
      and '약한 영역 TOP 3' in pw.js('__text("#d-weekly")'),
      (rows, links))
check('D6 progress chips: 읽은 글 2 / 40편 · 하트워드 마스터 2 / 220 · 배치 추천 보통 · 초1',
      pw.js('__text("#wd-read")') == '2 / 40편' and pw.js('__text("#wd-heart")') == '2 / 220'
      and pw.js('__text("#wd-place")') == '보통 · 초1',
      [pw.js('__text("#wd-read")'), pw.js('__text("#wd-heart")'), pw.js('__text("#wd-place")')])
check('D7 warm wording: no ranking/peer comparison/timidating wrong-count phrasing',
      all(x not in pw.js('__text("#d-weekly")') for x in ('순위', '꼴찌', '또래', '틀린 개수')))

# 딥링크 1: 수학 유닛 (DOM 클릭)
pw.js('__click(\'#d-weekly .wd-go[data-d-link="ma-unit|m_add2_carry"]\')')
check('D8 deep-link math unit: launches ma-unit m_add2_carry play screen on today tab',
      pw.js('__dState().tab') == 'today' and pw.js('__dState().maScreen') == 'play'
      and pw.js('__dState().maRound.mode') == 'ma-unit' and pw.js('__dState().maRound.unit') == 'm_add2_carry'
      and pw.js('__byId("ma-play").hidden') is False and pw.js('__byId("view-records").hidden') is True,
      [pw.js('__dState().maRound && __dState().maRound.mode'), pw.js('__dState().maRound && __dState().maRound.unit')])

pw2 = Page(dict(SEED_W))
unlock(pw2)
pw2.js('__click(\'#d-weekly .wd-go[data-d-link="en-word|E2"]\')')
check('D9 deep-link English skill (E2 e ↔ o): launches E2 word round',
      pw2.js('__dState().enScreen') == 'play' and pw2.js('__dState().enRound.mode') == 'word'
      and pw2.js('__dState().enRound.stage') == 'E2', [pw2.js('__dState().enRound && __dState().enRound.mode'), pw2.js('__dState().enRound && __dState().enRound.stage')])

pw3 = Page(dict(SEED_W))
unlock(pw3)
pw3.js('__click(\'#d-weekly .wd-go[data-d-link="ko-cat|vowel"]\')')
check('D10 deep-link Korean weak category (모음 ㅐ·ㅔ): launches cat round for vowel',
      pw3.js('__dState().screen') == 'play' and pw3.js('__dState().round.mode') == 'cat'
      and pw3.js('__dState().round.cat') == 'vowel' and pw3.js('__byId("screen-play").hidden') is False,
      [pw3.js('__dState().round && __dState().round.mode'), pw3.js('__dState().round && __dState().round.cat')])

# 딥링크 2: 나머지 토큰 (API 로 각 새 페이지에서)
deep_cases = [
    ('ko-dict|', 'state().koScreen === "play" && state().koRound.mode === "ko-dict"'),
    ('ko-vocab|', 'state().koScreen === "play" && state().koRound.mode === "ko-vocab"'),
    ('ko-diag|', 'state().koScreen === "play" && state().koRound.mode === "ko-diag"'),
    ('ko-read|L2', 'state().path && state().path.subject === "ko" && state().path.learn === "read" && state().koReadFilter === "L2"'),
    ('en-hw|pre', 'state().enRound.mode === "hw" && state().enRound.stage === "HW" && state().enRound.hwLevel === "pre"'),
    ('en-gpc|E2', 'state().enRound.mode === "gpc" && state().enRound.stage === "E2"'),
    ('en-sent|E2', 'state().enRound.mode === "sent" && state().enRound.stage === "E2"'),
    ('en-gpc|E0', 'state().enRound.mode === "gpc" && state().enRound.stage === "E0"'),
    ('en-first|E0', 'state().enRound.mode === "first" && state().enRound.stage === "E0"'),
]
deep_bad = []
for tok, expr in deep_cases:
    pd = Page(dict(SEED_W))
    okr = pd.js('CWQ_TEST.d.runDeepLink(%s)' % json.dumps(tok))
    okc = pd.js('(function(){ var state = CWQ_TEST.state(); return ' + expr.replace('state()', 'state') + '; })()')
    if not (okr is True and okc is True):
        deep_bad.append((tok, okr, okc))
check('D11 every deep-link token family resolves to its exact mode/stage/unit (dict · vocab · diag · read L2 · hw · gpc · sent · E0)', not deep_bad, deep_bad)
pd2 = Page(dict(SEED_W))
unlock(pd2)
pd2.js('__click(\'#d-weekly .wd-go[data-d-link="ko-cat|vowel"]\')')
pd3 = Page(dict(SEED_W))
unlock(pd3)
pd3.js('CWQ_TEST.d.runDeepLink("ko-read|L2")')
on_chip_txt = pd3.js('__text("#ko-readlist .ko-read-chip.is-on")')
check('D12 read L2 deep-link opens read list pre-filtered to 보통 15 (is-on chip)',
      '보통' in (on_chip_txt or '') and '15' in (on_chip_txt or '')
      and pd3.js('__q("#ko-readlist .ko-read-chip.is-on").getAttribute("data-read-filter")') == 'L2'
      and pd3.js('__qa("#ko-readlist .ko-read-card").length') == 15, on_chip_txt)
# 약한 영역 없음 / 1개만 있을 때도 안전
pe = Page(dict(FIX45))
unlock(pe)
check('D13 weak list empty on clean fixture → no crash, message shown', pe.js('__qa("#d-weekly .wd-weak-row").length') == 0)

# ============================================================================
# E. JSON 백업 / 복원
# ============================================================================
print('\n=== E. JSON BACKUP / RESTORE (EXPORT · COPY · MERGE · OVERWRITE · REJECT) ===')
SEED_CH = dict(FIX45)
SEED_CH['cwq_children'] = json.dumps({'v': 1, 'active': 'c1', 'list': [
    {'id': 'c1', 'name': '첫째', 'emoji': '🐥'}, {'id': 'c2', 'name': '둘째', 'emoji': '🐰'}]}, ensure_ascii=False, separators=(',', ':'))
SEED_CH['cwq_c2_stats'] = json.dumps({'rounds': 1, 'answered': 5, 'correct': 4}, separators=(',', ':'))
pE = Page(dict(SEED_CH))
unlock(pE)
pE.js('__click("[data-d-backup-dl]")')
exp = pE.jsj('CWQ_TEST.d.ui().lastExport')
exp_obj = json.loads(exp['json']) if exp else {}
rawE = pE.jsj('__storageRaw()')
raw_ck = [k for k in rawE if re.match(r'^(cwq_|cwen_|cwma_)', k)]
anc = pE.jsj('__anchorInfo()')
check('E1 export v2 (전체 아이): filename mallang-backup-YYYY-MM-DD.json + version/scope/timestamp metadata + every cwq_/cwen_/cwma_ key',
      exp['name'] == 'mallang-backup-2026-12-21.json'
      and exp_obj.get('app') == 'mallang-word-quiz' and exp_obj.get('format') == 'mallang-backup'
      and exp_obj.get('version') == 2 and exp_obj.get('scope') == 'all'
      and re.match(r'^\d{4}-\d{2}-\d{2}T', exp_obj.get('exportedAt', ''))
      and set(exp_obj.get('keys', {})) == set(raw_ck) and len(exp_obj['keys']) == 47
      and exp_obj['keys']['cwq_stats'] == FIX45['cwq_stats']
      and exp_obj['keys']['cwq_c2_stats'] == SEED_CH['cwq_c2_stats']
      and exp_obj['keys']['cwq_children'] == SEED_CH['cwq_children']
      and [c['id'] for c in exp_obj.get('children', [])] == ['c1', 'c2']
      and exp_obj.get('summary', {}).get('children') == 2,
      (exp_obj.keys() if exp_obj else None))
check('E2 export uses Blob + <a download> with blob URL; page shows filename message; no storage writes',
      anc is not None and anc['download'] == 'mallang-backup-2026-12-21.json'
      and anc['href'] == 'blob:mock/1' and pE.js('window.__BLOBS__.length') == 1
      and pE.js('window.__BLOBS__[0].type') == 'application/json'
      and pE.js('window.__BLOBS__[0].parts[0]') == exp['json']
      and 'mallang-backup-2026-12-21.json' in (pE.js('__text("#d-msg")') or '')
      and pE.js('__writeLog()') == '[]',
      (anc, pE.js('__writeLog()')))
# Blob 이 막힌 WebView 폴백 + 복사
pB = Page(dict(FIX45))
unlock(pB)
pB.js('window.URL.createObjectURL = undefined;')
pB.js('__click("[data-d-backup-dl]")')
copy_txt = pB.js('__text("#d-backup-text")')
copy_obj = json.loads(copy_txt) if copy_txt else None
check('E3 Blob blocked fallback: message points to JSON copy + copy box with full backup JSON appears',
      '막혀' in (pB.js('__text("#d-msg")') or '') and 'JSON 복사하기' in (pB.js('__text("#d-msg")') or '')
      and copy_obj is not None and len(copy_obj.get('keys', {})) == 45
      and copy_obj['keys']['cwq_stats'] == FIX45['cwq_stats'],
      pB.js('__text("#d-msg")'))
pB.js('document.execCommand = function(cmd){ window.__EXEC__ = cmd; return cmd === "copy"; };')
pB.js('__click("[data-d-backup-copy]")')
copy_txt2 = pB.js('__text("#d-backup-text")')
check('E4 JSON 복사하기: selectable JSON box + select()/execCommand(copy) attempt + success confirmation',
      pB.js('window.__EXEC__') == 'copy' and copy_txt2 is not None
      and json.loads(copy_txt2)['keys']['cwq_stats'] == FIX45['cwq_stats']
      and '복사했어요' in (pB.js('__text("#d-msg")') or ''),
      (pB.js('window.__EXEC__'), pB.js('__text("#d-msg")')))
pB2 = Page(dict(FIX45))
unlock(pB2)
pB2.js('__click("[data-d-backup-copy]")')
check('E5 copy without execCommand/clipboard (Pickle WebView): shows JSON textarea + long-press copy message',
      pB2.js('!!__byId("d-backup-text")') and '길게 눌러' in (pB2.js('__text("#d-msg")') or '')
      and json.loads(pB2.js('__text("#d-backup-text")'))['keys']['cwq_stats'] == FIX45['cwq_stats'],
      pB2.js('__text("#d-msg")'))

# 백업 내용 준비: cwq_stats 바꿔치기 + 새 키 cwq_read_r09 추가 (병합/덮어쓰기 구분용)
bk = json.loads(exp['json'])
bk['keys']['cwq_stats'] = json.dumps({'rounds': 99, 'answered': 100, 'correct': 50}, separators=(',', ':'))
bk['keys']['cwq_read_r09'] = json.dumps({'reads': 1, 'qOk': 0, 'qTotal': 0, 'last': PINNED_NOW}, separators=(',', ':'))
bk_text = json.dumps(bk, ensure_ascii=False)
bk_n = len(bk['keys'])

pM = Page(dict(FIX45))
unlock(pM)
pM.js('__importText(%s)' % json.dumps(bk_text))
prev = pM.js('__text("#d-import-preview")')
pend = pM.jsj('CWQ_TEST.d.ui().pending')
check('E6 import preview: "키 %d개 발견" with fresh/existing counts (새 3 · 기존 45), merge/overwrite choices — still zero writes'
      % bk_n,
      prev is not None and ('키 %d개 발견' % bk_n) in prev and '새 키 3개' in prev and '이미 있는 키 45개' in prev
      and '덮어쓰기' in prev and '병합' in prev
      and pend and pend['count'] == bk_n and pend['fresh'] == 3 and pend['existing'] == 45 and pend['mode'] is None
      and pM.js('__writeLog()') == '[]',
      (prev, pend and pend.get('fresh'), pM.js('__writeLog()')))
pM.js('__click(\'[data-d-import-mode="merge"]\')')
conf = pM.js('__text("#d-import-confirm")')
check('E7 in-app confirm step (no window.confirm): "정말 가져올까요?" + merge description; still zero writes',
      conf is not None and '정말 가져올까요' in conf and '병합' in conf and '새 키 3개' in conf
      and pM.js('__writeLog()') == '[]', conf)
pM.js('__click(\'[data-d-import-apply]\')')
rawM = pM.jsj('__storageRaw()')
logM = json.loads(pM.js('__writeLog()'))
setsM = sorted(e[1] for e in logM if e[0] == 'set')
check('E8 merge: only the 3 fresh keys added (cwq_children · cwq_c2_stats · cwq_read_r09); existing cwq_stats kept (not overwritten)',
      setsM == ['cwq_c2_stats', 'cwq_children', 'cwq_read_r09']
      and rawM['cwq_stats'] == FIX45['cwq_stats']
      and rawM['cwq_read_r09'] == bk['keys']['cwq_read_r09']
      and rawM['cwq_children'] == bk['keys']['cwq_children']
      and all(rawM.get(k) == FIX45[k] for k in FIX45)
      and '병합했어요' in (pM.js('__text("#d-msg")') or '') and not pM.js('!!__byId("d-import-preview")'),
      (setsM, pM.js('__text("#d-msg")')))

pO = Page(dict(FIX45))
unlock(pO)
pO.js('__importText(%s)' % json.dumps(bk_text))
pO.js('__click(\'[data-d-import-mode="overwrite"]\')')
confO = pO.js('__text("#d-import-confirm")')
pO.js('__click(\'[data-d-import-apply]\')')
rawO = pO.jsj('__storageRaw()')
check('E9 overwrite: confirm warns 되돌릴 수 없어요 → existing keys replaced with backup values (cwq_stats=99판) + new key added',
      confO is not None and '덮어쓰기' in confO and '되돌릴 수 없어요' in confO
      and json.loads(rawO['cwq_stats'])['rounds'] == 99
      and rawO['cwq_read_r09'] == bk['keys']['cwq_read_r09']
      and '덮어썼어요' in (pO.js('__text("#d-msg")') or '')
      and rawO.get('cwq_best_easy') == FIX45['cwq_best_easy'],
      (rawO.get('cwq_stats'), pO.js('__text("#d-msg")')))
# 왕복: 빈 저장소에 백업을 덮어쓰기로 불러오면 내보낸 키/값과 정확히 같아진다
pR = Page({})
unlock(pR)
pR.js('__importText(%s)' % json.dumps(bk_text))
pR.js('__click(\'[data-d-import-mode="overwrite"]\')')
pR.js('__click(\'[data-d-import-apply]\')')
rawR = pR.jsj('__storageRaw()')
check('E10 round-trip: export → import(overwrite) into empty storage reproduces every key/value exactly',
      rawR == bk['keys'], (len(rawR), len(bk['keys']), sorted(set(rawR) ^ set(bk['keys']))[:5]))
check('E11 after import into empty storage, child list + dashboard render from restored keys (2 kids, c1 7-day 9 rounds / 69 questions)',
      pR.js('__qa("#d-kids .d-kid-card").length') == 2 and pR.js('__text("#wd-questions")') == '69'
      and pR.js('__text("#wd-rounds")') == '9',
      [pR.js('__qa("#d-kids .d-kid-card").length'), pR.js('__text("#wd-questions")'), pR.js('__text("#wd-rounds")')])

# 잘못된 파일 거부
bad_cases = [
    ('not json', 'JSON 형식'),
    ('[]', '백업 파일 형식'),
    (json.dumps({'app': 'other-app', 'format': 'mallang-backup', 'version': 1, 'keys': {'cwq_stats': '{}'}}), '말랑 낱말 퀴즈 백업'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 3, 'keys': {'cwq_stats': '{}'}}), '버전'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1,
                 'keys': {'cwq_stats': '{}', 'evil_key': '1'}}), '허용되지 않은 키'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1,
                 'keys': {'https://evil.example/x': '1'}}), '허용되지 않은 키'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1,
                 'keys': {'cwq_stats': 123}}), '값 형식'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1, 'keys': {}}), '가져올 저장값'),
    (json.dumps({'app': 'mallang-word-quiz', 'format': 'mallang-backup', 'version': 1, 'keys': []}), '저장값'),
]
pX = Page(dict(FIX45))
unlock(pX)
bad = []
for text, want in bad_cases:
    pX.js('__importText(%s)' % json.dumps(text))
    er = pX.js('__text("#d-import-err")')
    if not (er and want in er and not pX.js('!!__byId("d-import-preview")') and not pX.js('!!__byId("d-import-confirm")')):
        bad.append((text[:40], er))
check('E12 invalid/foreign backups rejected with clear Korean error and no preview/confirm; zero writes',
      not bad and pX.js('__writeLog()') == '[]' and pX.jsj('__storageRaw()') == FIX45, (bad, pX.js('__writeLog()')))
val_ok = pX.jsj('CWQ_TEST.d.validateBackup(%s)' % json.dumps(bk_text))
val_bad = pX.jsj('CWQ_TEST.d.validateBackup("{\\"app\\":\\"mallang-word-quiz\\",\\"format\\":\\"mallang-backup\\",\\"version\\":1,\\"keys\\":{\\"x\\":\\"1\\"}}")')
check('E13 validation API: valid backup ok (count %d) · foreign key rejected with message' % bk_n,
      val_ok.get('ok') is True and val_ok.get('count') == bk_n
      and val_bad.get('ok') is False and '허용되지 않은 키' in val_bad.get('error', ''), (val_ok and val_ok.get('ok'), val_bad))
# 취소 버튼
pC = Page(dict(FIX45))
unlock(pC)
pC.js('__importText(%s)' % json.dumps(bk_text))
pC.js('__click(\'#d-import-preview [data-d-import-cancel]\')')
check('E14 cancel on preview clears pending, nothing written', pC.js('CWQ_TEST.d.ui().pending') is None
      and not pC.js('!!__byId("d-import-preview")') and pC.js('__writeLog()') == '[]' and pC.jsj('__storageRaw()') == FIX45)

# ============================================================================
# F. 보존 · 읽기 전용 · 잠그기
# ============================================================================
print('\n=== F. PRESERVATION · READ-ONLY · LOCK ===')
pF = Page(dict(FIX45))
unlock(pF)
pF.js('__click("[data-d-backup-copy]")')
pF.js('__click("[data-d-backup-dl]")')
check('F1 unlocking + rendering the weekly report + copy + export writes NOTHING to storage',
      pF.js('__writeLog()') == '[]' and pF.jsj('__storageRaw()') == FIX45, pF.js('__writeLog()'))
pF.js('__click("[data-d-lock]")')
check('F2 잠그기 re-locks the section (gate visible again, dashboard hidden), zero writes',
      pF.js('!!__byId("d-gate")') and not pF.js('!!__byId("d-weekly")') and pF.js('__writeLog()') == '[]')
# 전체 사용 흐름 뒤 45키 보존
pZ = Page(dict(FIX45))
unlock(pZ)
pZ.js('__click(\'[data-d-kid-add]\')')
pZ.js('__setVal("#d-kid-name", "둘째")')
pZ.js('__click(\'[data-d-emoji="🐰"]\')')
pZ.js('__click(\'[data-d-form-save]\')')
pZ.js('__click(\'[data-d-kid="c1"]\')')
pZ.js('__click(\'[data-d-kid="c2"]\')')
pZ.js('__click(\'[data-d-kid="c1"]\')')
pZ.js('__click(\'[data-d-kid-edit="c1"]\')')
pZ.js('__setVal("#d-kid-name", "맥시")')
pZ.js('__click(\'[data-d-form-save]\')')
pZ.js('__click(\'[data-d-kid-edit="c1"]\')')
pZ.js('__setVal("#d-kid-name", "첫째")')
pZ.js('__click(\'[data-d-form-save]\')')
pZ.js('__click(\'[data-d-kid="c2"]\')')
pZ.js('__click(\'[data-d-kid-del="c2"]\')')
pZ.js('__click(\'[data-d-kid-del-yes]\')')
rawZ = pZ.jsj('__storageRaw()')
check('F3 full Phase D UI flow (gate · add · switch · rename · delete) leaves all 45 Maxi keys byte-identical',
      all(rawZ.get(k) == FIX45[k] for k in FIX45)
      and all(k == 'cwq_children' for k in (set(rawZ) - set(FIX45))),
      [k for k in (set(rawZ) - set(FIX45)) if k != 'cwq_children'][:5])

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    seen = set()
    for n, d in FAIL:
        if n in seen:
            continue
        seen.add(n)
        print('  -', n, str(d)[:240])
    sys.exit(1)
print('ALL PHASE D TESTS PASSED')
