# -*- coding: utf-8 -*-
"""Phase C-1 — 국어 확장 (자모 타일 받아쓰기 · 어휘 관계 300 · 읽기 40편 · 배치 진단 12) 검증.

검사 항목
  A. 콘텐츠 원장: 어휘 300(반의어 120·유의어 90·분류 90, 중복 0) · 읽기 40(L1 15·L2 15·L3 10, 2~4문장+3지선다)
     · 진단 12(맞춤법 4·어휘 4·읽기/받아쓰기 4) · 수준 혼합 · ㅐ/ㅔ 소리만으로 묻는 함정 0
  B. 자모 분해: QUESTIONS 1,000낱말 전부 초성/중성/종성 왕복 일치 · 타일 후보 3개(서로 다름)
     · 받아쓰기 음성 150단어 · 읽기 음성 40편 · 스프라이트 타임스탬프/에너지/길이/코덱
  C. 정적: esprima(인라인 + ko-*.js 4) · 외부 URL 0 · 파일 수/용량 · <audio id="ko-audio" preload="none"> · 스크립트 순서
  D. mock-DOM: 45키 로드 무쓰기·바이트 보존 · 국어 홈 모드 카드 5개 · 자모 받아쓰기(소리·느리게·타일·틀림/힌트/지우기·완성·결과)
  E. mock-DOM: 어휘 관계 10문항(반의어 4·유의어 3·분류 3) · 오답 팁 · SRS 카드 cwq_card_ko:v:<id> · 어휘 복습
  F. mock-DOM: 읽기 40편 목록·필터 · 읽었어요! · 확인 문제 · cwq_read_* 기록 · 다음 글
  G. mock-DOM: 배치 진단 12문항 · 추천(쉬움/보통/어려움) · cwq_place_ko · 추천일 뿐(잠금 없음)
  H. mock-DOM: 기존 국어 맞춤법·수학·영어·복습·도감·기록 불변 + 기록 탭 국어 새 모드 라벨 + 키 보존
"""
import hashlib
import json
import os
import re
import subprocess
import sys

import esprima
import quickjs
import numpy as np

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


PINNED_NOW = 1797837300000   # 2026-12-21 16:15 KST (Phase B-4 와 같은 시각)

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
WORDS = json.load(open(os.path.join(APP, 'docs', 'words-v40.json'), encoding='utf-8'))
FIX45 = json.load(open(os.path.join(TOOLS, 'state_before_phase_c1_values.json'), encoding='utf-8'))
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

JC = quickjs.Context()
JC.eval('var window = globalThis;')
for _js in (VOCAB_JS, READ_JS, DIAG_JS, AUDIO_JS):
    JC.eval(_js)
VOCAB = json.loads(JC.eval('JSON.stringify(window.CWQ_KO_VOCAB)'))
READ = json.loads(JC.eval('JSON.stringify(window.CWQ_KO_READ)'))
DIAG = json.loads(JC.eval('JSON.stringify(window.CWQ_KO_DIAG)'))
AUDIO = json.loads(JC.eval('JSON.stringify(window.CWQ_KO_AUDIO)'))
VOCAB_ITEMS = VOCAB['items']
PASSAGES = READ['passages']
DIAG_ITEMS = DIAG['items']

APP_JS = [UNITS_JS, ENG_JS, E0_JS, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS, HW_JS, IMG1_JS, IMG23_JS, IMG456_JS] + PIC_JS + [
          VOCAB_JS, READ_JS, DIAG_JS, AUDIO_JS]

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
function __koState(){ return CWQ_TEST.state(); }
function __ko(){ return CWQ_TEST.ko; }
function __kplays(){ return __KAUDIO__.plays.map(function(p){ return [p.t, p.rate, p.src || '']; }); }
function __k10plays(){ return __KV10__.plays.map(function(p){ return [p.t, p.rate, p.src || '']; }); }
function __k10stub(){
  var el = CWQ_TEST.koStory.el();
  el.readyState = 4;
  el.load = function(){};
  el.play = function(){ __KV10__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, 'catch': function(){} }; };
  el.pause = function(){ __KV10__.pauses++; };
}
function __koAudioSrc(){ var e = document.getElementById('ko-audio'); return e ? (e.getAttribute('src') || '') : ''; }
function __koDictQ(){ var s = CWQ_TEST.state(); return (s.koRound && s.koRound.qs[s.koRound.i]) ? s.koRound.qs[s.koRound.i] : null; }
function __koDictCorrect(pos){
  var it = __koDictQ(); var st = it.dict; var sy = st.syls[st.active]; var ko = CWQ_TEST.ko;
  return pos === 'cho' ? ko.CHO[sy.cho] : (pos === 'jung' ? ko.JUNG[sy.jung] : ko.JONG[sy.jong]);
}
function __koDictPick(pos, correct){
  var ko = CWQ_TEST.ko; var want = __koDictCorrect(pos);
  var btns = document.querySelectorAll('#ko-dict-tray .ko-tile[data-pos="' + pos + '"]');
  for (var i = 0; i < btns.length; i++){
    var v = btns[i].getAttribute('data-val');
    if ((correct && v === want) || (!correct && v !== want)){ btns[i].click(); return v; }
  }
  throw new Error('tile not found: ' + pos + ' ' + (correct ? want : 'wrong'));
}
function __koDictSolveAll(){
  var guard = 0;
  while (guard++ < 90){
    var it = __koDictQ(); var st = it.dict;
    if (st.solved) break;
    var b = st.built[st.active];
    if (b.cho === null) __koDictPick('cho', true);
    else if (b.jung === null) __koDictPick('jung', true);
    else if (b.jong === null) __koDictPick('jong', true);
    else throw new Error('dict stuck');
  }
  if (!__koDictQ().dict.solved) throw new Error('dict not solved');
  return __koDictQ().q.answer;
}
function __koChoiceVal(btn){ var e = btn.querySelector('.ko-choice-word'); return e ? e.textContent : btn.textContent; }
function __koAnswerOf(){
  var s = CWQ_TEST.state(); var r = s.koRound;
  if (r && r.p) return r.p.question.answer;
  var it = r.qs[r.i];
  if (it.item) return it.item.answer;
  if (it.p) return it.p.question.answer;
  return null;
}
function __koPickChoice(correct){
  var ans = __koAnswerOf();
  var btns = document.querySelectorAll('#ko-choices .ko-choice');
  for (var i = 0; i < btns.length; i++){
    var v = __koChoiceVal(btns[i]);
    if ((correct && v === ans) || (!correct && v !== ans)){ btns[i].click(); return v; }
  }
  throw new Error('ko choice not found: ' + ans);
}
function __koNext(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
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
/* v10 한국어 동화 구연 팩(ko-audio-dict.js) 재생 스템 — atob/Blob/URL 부재 시에도 Blob URL 경로를 검사 */
var __KV10__ = { plays: [], pauses: 0 };
window.atob = function(b64){ return '\u0000\u0000'; };
window.Blob = function(parts, opts){ this.parts = parts; this.type = opts && opts.type; };
window.URL = { createObjectURL: function(blob){ return 'blob:v10/mock'; } };
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __SFX__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; } ;
  __SFX__.created++;
};
'''


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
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
        print('FAIL ' + name, str(detail)[:400])


# ============================================================================
# 한글 자모 (파이썬) — ㅐ/ㅔ 함정 검사용
# ============================================================================
CHO = list('ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ')
JUNG = list('ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ')
JONG = [''] + list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')


def dec(ch):
    code = ord(ch) - 0xAC00
    if code < 0 or code > 11171:
        return None
    return (code // 588, (code % 588) // 28, code % 28)


def ae_swap_trap(a, b):
    """두 낱말이 ㅐ↔ㅔ 만 바꾼 것인가 (소리로 구별 불가한 함정)."""
    if len(a) != len(b) or a == b:
        return False
    diff = 0
    for ca, cb in zip(a, b):
        if ca == cb:
            continue
        da, db = dec(ca), dec(cb)
        if not da or not db:
            return False
        if da[0] != db[0] or da[2] != db[2]:
            return False
        if {da[1], db[1]} == {1, 6}:
            diff += 1
        else:
            return False
    return diff == 1


def has_ae_syllable(word):
    for ch in word:
        d = dec(ch)
        if d and d[1] in (1, 6):
            return True
    return False


# ============================================================================
# A. 콘텐츠 원장 — 어휘 300 · 읽기 40 · 진단 12
# ============================================================================
print('\n=== A. CONTENT LEDGER: 300 VOCAB · 40 READING · 12 DIAGNOSTIC ===')
from collections import Counter
rel = Counter(x['rel'] for x in VOCAB_ITEMS)
check('A1 vocab exact totals: 300 = antonym 120 + synonym 90 + category 90',
      len(VOCAB_ITEMS) == 300 and rel == {'antonym': 120, 'synonym': 90, 'category': 90}, (len(VOCAB_ITEMS), rel))
check('A2 category splits into 45 group→member + 45 member→group',
      VOCAB['counts']['member'] == 45 and VOCAB['counts']['group'] == 45
      and Counter(x.get('kind') for x in VOCAB_ITEMS if x['rel'] == 'category') == {'member': 45, 'group': 45})
ids = [x['id'] for x in VOCAB_ITEMS]
check('A3 zero duplicate vocab ids (300 unique)', len(set(ids)) == 300, len(set(ids)))
stems = [(x['stem'], x['answer']) for x in VOCAB_ITEMS]
check('A4 zero duplicate (stem, answer) pairs', len(set(stems)) == 300, 300 - len(set(stems)))
full = [(x['rel'], x['stem'], tuple(x['choices']), x['answer']) for x in VOCAB_ITEMS]
check('A5 zero duplicate (rel, stem, choices, answer) items', len(set(full)) == 300, 300 - len(set(full)))
bad = []
for x in VOCAB_ITEMS:
    ch = x['choices']
    if len(ch) != 3 or len(set(ch)) != 3:
        bad.append((x['id'], 'choices'))
    if x['answer'] not in ch:
        bad.append((x['id'], 'answer'))
    if x['level'] not in ('easy', 'medium', 'hard'):
        bad.append((x['id'], 'level'))
    if not x.get('tip') or len(x['tip']) < 8:
        bad.append((x['id'], 'tip'))
    if not x.get('stem') or "'" not in x['stem']:
        bad.append((x['id'], 'stem'))
    for c in ch:
        if not isinstance(c, str) or not c.strip() or '  ' in c or "''" in c:
            bad.append((x['id'], 'choice-text'))
check('A6 all 300 items valid: 3 distinct choices, answer in choices, level, tip, quoted stem', not bad, bad[:8])
lvc = Counter(x['level'] for x in VOCAB_ITEMS)
check('A7 mixed levels across the 300 (easy ≥ 80 · medium ≥ 80 · hard ≥ 40)',
      lvc['easy'] >= 80 and lvc['medium'] >= 80 and lvc['hard'] >= 40, dict(lvc))
per_rel_lv = {r: Counter(x['level'] for x in VOCAB_ITEMS if x['rel'] == r) for r in ('antonym', 'synonym', 'category')}
check('A8 every relation spans all three levels (mixed 쉬움/보통/어려움)',
      all(all(c[lv] >= 5 for lv in ('easy', 'medium', 'hard')) for c in per_rel_lv.values()), {k: dict(v) for k, v in per_rel_lv.items()})
# ㅐ/ㅔ 소리만으로 구분하는 문항 금지 — 어휘 관계·읽기 확인 문제 선택지에 ㅐ/ㅔ 짝이 없어야 한다
ae_vocab = []
for x in VOCAB_ITEMS:
    for i in range(3):
        for j in range(i + 1, 3):
            if ae_swap_trap(x['choices'][i], x['choices'][j]):
                ae_vocab.append((x['id'], x['choices'][i], x['choices'][j]))
check('A9 NO ㅐ/ㅔ sound-only trap pairs in any vocab choices (all 300 items)', not ae_vocab, ae_vocab[:5])
check('A10 stems/tips use relation meaning (not sound): each tip explains why', all(('왜' not in x['tip']) and len(x['tip']) >= 10 for x in VOCAB_ITEMS))

# ---- 읽기 40편 ----
plv = Counter(p['level'] for p in PASSAGES)
check('A11 reading: 40 passages = L1 15 + L2 15 + L3 10', len(PASSAGES) == 40 and plv == {'L1': 15, 'L2': 15, 'L3': 10}, (len(PASSAGES), plv))
pids = [p['id'] for p in PASSAGES]
check('A12 passage ids unique r01..r40 in level order', len(set(pids)) == 40 and pids == ['r%02d' % i for i in range(1, 41)]
      and [p['level'] for p in PASSAGES] == ['L1'] * 15 + ['L2'] * 15 + ['L3'] * 10)
pbad = []
titles = [p['title'] for p in PASSAGES]
if len(set(titles)) != 40:
    pbad.append('duplicate titles')
for p in PASSAGES:
    ss = p['sentences']
    if not (2 <= len(ss) <= 4):
        pbad.append((p['id'], 'sentences', len(ss)))
    for s in ss:
        if not s or s[-1] not in '.?!':
            pbad.append((p['id'], 'punct', s[-5:]))
    if len(set(ss)) != len(ss):
        pbad.append((p['id'], 'dup sentence'))
    q = p['question']
    if len(q['choices']) != 3 or len(set(q['choices'])) != 3 or q['answer'] not in q['choices']:
        pbad.append((p['id'], 'question choices'))
    if not q.get('q') or not q.get('exp') or len(q['exp']) < 8:
        pbad.append((p['id'], 'q/exp'))
    for i in range(3):
        for j in range(i + 1, 3):
            if ae_swap_trap(q['choices'][i], q['choices'][j]):
                pbad.append((p['id'], 'ae-trap', q['choices'][i], q['choices'][j]))
check('A13 all 40 passages valid: 2~4 sentences w/ end punctuation, unique title, 3-choice Q + answer + explanation, no ㅐ/ㅔ trap', not pbad, pbad[:8])
lens = Counter(len(p['sentences']) for p in PASSAGES)
check('A14 passage lengths mix 2~4 sentences (2문장 이상, 4문장 이하)', set(lens.keys()) <= {2, 3, 4} and lens.get(2, 0) > 0 and lens.get(3, 0) > 0 and lens.get(4, 0) > 0, dict(lens))
check('A15 reading levels metadata present (L1/L2/L3 names)', all(k in READ['levels'] for k in ('L1', 'L2', 'L3')))

# ---- 진단 12문항 ----
dk = Counter(d['kind'] for d in DIAG_ITEMS)
check('A16 diagnostic: exactly 12 items (spell 4 · vocab 4 · read/dict 4)',
      len(DIAG_ITEMS) == 12 and dk['spell'] == 4 and dk['vocab'] == 4 and dk.get('read', 0) + dk.get('dict', 0) == 4, dict(dk))
dt = Counter(d['tier'] for d in DIAG_ITEMS)
check('A17 diagnostic mixed tiers 1/2/3 all present (each ≥ 3)', all(dt.get(t, 0) >= 3 for t in (1, 2, 3)), dict(dt))
dbad = []
for d in DIAG_ITEMS:
    if len(d['choices']) != 3 or len(set(d['choices'])) != 3 or d['answer'] not in d['choices']:
        dbad.append((d['id'], 'choices'))
    if not d.get('tip') or not d.get('stem') or len(d['stem']) < 6:
        dbad.append((d['id'], 'stem/tip'))
    if d['tier'] not in (1, 2, 3):
        dbad.append((d['id'], 'tier'))
    # ㅐ/ㅔ 짝이 선택지에 있으면 문맥 문장이 함께 있어야 한다
    trap = any(ae_swap_trap(d['choices'][i], d['choices'][j]) for i in range(3) for j in range(i + 1, 3))
    if trap and ('___' not in d['stem'] and len(d['stem']) < 25):
        dbad.append((d['id'], 'ae-trap-without-context'))
check('A18 diagnostic 12 valid: 3 distinct choices/answer/tier/tip; any ㅐ/ㅔ choice pair always has context sentence', not dbad, dbad[:8])
check('A19 diagnostic recommendation bands cover 쉬움(만5~6) / 보통(초1) / 어려움(초2~3), recommendation only',
      len(DIAG['bands']) == 3 and any('만5~6' in b['label'] for b in DIAG['bands'])
      and any('초1' in b['label'] for b in DIAG['bands']) and any('초2~3' in b['label'] for b in DIAG['bands'])
      and DIAG['recommend'] == {'0-4': 'st1', '5-8': 'st2', '9-12': 'st3'})

# ---- 1,000낱말 문맥 문장 (받아쓰기는 항상 문장·그림과 함께 — ㅐ/ㅔ 소리만으로 묻지 않는다) ----
check('A20 all 1,000 Korean words carry a context sentence with a blank (never audio-only)',
      all(('___' in w['sentence']) and len(w['sentence']) >= 8 for w in WORDS))
check('A21 Korean word answers are Hangul+space only (decomposable)', all(all(ch == ' ' or dec(ch) for ch in w['answer']) for w in WORDS))
check('A22 inline dictation template always shows the blank context sentence (koBlankSentenceHtml in koDictStageHtml)',
      'koBlankSentenceHtml(q)' in INLINE and "ko-dict-sent" in INLINE and 'ko-dict-noaudio' in INLINE)

# ============================================================================
# B. 자모 분해 왕복 (1,000낱말) · 오디오 스프라이트
# ============================================================================
print('\n=== B. JAMO DECOMPOSITION (ALL 1,000 WORDS) · AUDIO SPRITES ===')
p0 = Page(dict(FIX45))
# quickjs 안의 koDecompose / koComposeChar 로 1,000낱말 왕복
rt_bad = p0.jsj(r'''
(function(){
  var ko = CWQ_TEST.ko; var bad = [];
  var words = ''' + json.dumps([w['answer'] for w in WORDS], ensure_ascii=False) + r''';
  for (var i = 0; i < words.length; i++){
    var w = words[i]; var parts = ko.decompose(w); var out = '';
    for (var k = 0; k < parts.length; k++){
      var pt = parts[k];
      if (pt.space){ out += ' '; continue; }
      if (pt.other || pt.cho === undefined){ bad.push(w + ':bad'); continue; }
      out += ko.compose({ cho: pt.cho, jung: pt.jung, jong: pt.jong });
    }
    if (out !== w) bad.push(w + ' -> ' + out);
  }
  return bad;
})()
''')
check('B1 jamo round-trip on ALL 1,000 Korean words (cho/jung/jong → compose === original)', len(rt_bad) == 0, rt_bad[:5])
sample = p0.jsj("(function(){ var k = CWQ_TEST.ko.decompose('개미'); return k.map(function(s){ return [k.length, s.cho, s.jung, s.jong]; }); })()")
check('B2 sample decomposition 개미 → [ㄱ,ㅐ,없음] + [ㅁ,ㅣ,없음]',
      sample == [[2, 0, 1, 0], [2, 6, 20, 0]], sample)
jamo_sets = p0.jsj(r'''(function(){ var k = CWQ_TEST.ko;
  return [k.CHO.length, k.JUNG.length, k.JONG.length,
    k.CHO.join('') === 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ',
    k.JUNG.join('') === 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ',
    k.JONG.join('|') === '|ㄱ|ㄲ|ㄳ|ㄴ|ㄵ|ㄶ|ㄷ|ㄹ|ㄺ|ㄻ|ㄼ|ㄽ|ㄾ|ㄿ|ㅀ|ㅁ|ㅂ|ㅄ|ㅅ|ㅆ|ㅇ|ㅈ|ㅊ|ㅋ|ㅌ|ㅍ|ㅎ'];
})()''')
check('B3 jamo tables exact: 19 초성 · 21 중성 · 28 종성 (빈 받침 포함)',
      jamo_sets == [19, 21, 28, True, True, True], jamo_sets)
tile_bad = p0.jsj(r'''
(function(){
  var ko = CWQ_TEST.ko; var bad = [];
  for (var t = 0; t < 200; t++){
    var arr = t % 3 === 0 ? ko.CHO : (t % 3 === 1 ? ko.JUNG : ko.JONG);
    var correct = arr[t % arr.length];
    var opts = ko.tileOptions(correct, arr, 'seed:' + t);
    if (opts.length !== 3 || opts.indexOf(correct) < 0 || opts[0] === opts[1] || opts[1] === opts[2] || opts[0] === opts[2]) bad.push([t, opts]);
  }
  return bad;
})()
''')
check('B4 distractor tiles: always 3 distinct options containing the correct jamo (200 cases)', len(tile_bad) == 0, tile_bad[:3])
# 받아쓰기·읽기 오디오 메타
words_meta = AUDIO['words']
read_meta = AUDIO['read']
check('B5 dictation audio subset = 150 words; all exist in QUESTIONS; unique; 1~3 syllables',
      len(words_meta) == 150 and len(set(words_meta.keys())) == 150
      and all(any(w['id'] == wid for w in WORDS) for wid in words_meta)
      and all(1 <= len(next(w['answer'] for w in WORDS if w['id'] == wid).replace(' ', '')) <= 3 for wid in words_meta),
      len(words_meta))
check('B6 reading audio covers all 40 passages (r01..r40)',
      len(read_meta) == 40 and set(read_meta.keys()) == set(pids))
check('B7 audio files declared: ko-sprite-dict.mp3 (150 clips) · ko-sprite-read.mp3 (40 clips), tempo recorded',
      AUDIO['files']['dict']['src'] == 'ko-sprite-dict.mp3' and AUDIO['files']['dict']['clips'] == 150
      and AUDIO['files']['read']['src'] == 'ko-sprite-read.mp3' and AUDIO['files']['read']['clips'] == 40
      and abs(AUDIO['tempo'] - 1.18) < 1e-9 and AUDIO['voice'] == 'ko-kr-assistant-3' and AUDIO['sampleRate'] == 22050)


def ffprobe(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,bit_rate',
                        '-show_entries', 'stream=sample_rate,channels,codec_name', '-of', 'json', path],
                       stdout=subprocess.PIPE, check=True)
    j = json.loads(p.stdout.decode('utf-8'))
    return j


def load_pcm(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 's16le', '-ac', '1', '-ar', '22050', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0


SR = 22050
sp_bad = []
for key, kind in (('words', 'dict'), ('read', 'read')):
    fn = AUDIO['files'][kind]['src']
    path = os.path.join(APP, fn)
    if not os.path.exists(path):
        sp_bad.append(('missing', fn))
        continue
    info = ffprobe(path)
    st = info['streams'][0]
    if st['codec_name'] != 'mp3' or int(st['sample_rate']) != 22050 or int(st['channels']) != 1:
        sp_bad.append((fn, 'codec', st))
    br = int(info['format']['bit_rate'])
    if not (30000 <= br <= 36000):
        sp_bad.append((fn, 'bitrate', br))
    pcm = load_pcm(path)
    dur = len(pcm) / SR
    if abs(dur - AUDIO['files'][kind]['duration']) > 0.05:
        sp_bad.append((fn, 'duration', round(dur, 3), AUDIO['files'][kind]['duration']))
    if os.path.getsize(path) != AUDIO['files'][kind]['bytes']:
        sp_bad.append((fn, 'bytes'))
    arr = sorted(AUDIO[key].items(), key=lambda kv: kv[1]['start'])
    prev_end = 0.0
    for cid, c in arr:
        if c['start'] < prev_end - 1e-6 or c['end'] > dur + 0.02 or c['end'] <= c['start']:
            sp_bad.append((cid, 'order/range'))
        seg = pcm[int(c['start'] * SR):int(c['end'] * SR)]
        rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
        if rms < 0.02:
            sp_bad.append((cid, 'silent', round(rms, 4)))
        # 발화 중간이 비어 있지 않은지(최대 무음 구간 <= 0.45초)
        win = int(0.05 * SR)
        run = 0
        max_run = 0
        for k in range(0, len(seg) - win, win):
            if np.sqrt(np.mean(seg[k:k + win] ** 2)) < 0.005:
                run += 1
                max_run = max(max_run, run)
            else:
                run = 0
        if max_run * 0.05 > (0.4 if kind == 'dict' else 1.1):
            sp_bad.append((cid, 'long-gap', round(max_run * 0.05, 2)))
        prev_end = c['end']
check('B8 both sprites: mp3 22.05kHz mono ~32kbps, duration matches index, clips ordered/non-overlapping/in-range, every clip has energy (RMS>0.02) and no dead gap >0.4s (word) / >1.1s (passage sentence pauses)', not sp_bad, sp_bad[:8])
# 길이 비율 sanity: 낱말 클립은 0.2~2.2초, 지문 클립은 글자수 비례
wlen_bad = []
for wid, c in words_meta.items():
    d = c['dur']
    if not (0.2 <= d <= 2.2):
        wlen_bad.append((wid, round(d, 2)))
rlen_bad = []
for p in PASSAGES:
    c = read_meta[p['id']]
    ns = len(' '.join(p['sentences']).replace(' ', ''))
    if not (3.0 <= c['dur'] <= 20.0) or not (0.08 <= c['dur'] / ns <= 0.26):
        rlen_bad.append((p['id'], round(c['dur'], 2), ns))
check('B9 clip duration sane: word clips 0.2~2.2s; passage clips 3~20s and proportional to length', not wlen_bad and not rlen_bad, (wlen_bad[:5], rlen_bad[:5]))
dict_sz = os.path.getsize(os.path.join(APP, 'ko-sprite-dict.mp3'))
read_sz = os.path.getsize(os.path.join(APP, 'ko-sprite-read.mp3'))
print('  sprites: dict %d B / %.2fs · read %d B / %.2fs' % (dict_sz, AUDIO['files']['dict']['duration'], read_sz, AUDIO['files']['read']['duration']))
check('B10 sprites compact (dict < 0.6MB, read < 1.6MB, total < 2.1MB)', dict_sz < 600 * 1024 and read_sz < 1600 * 1024 and dict_sz + read_sz < 2100 * 1024, dict_sz + read_sz)

# ============================================================================
# C. 정적 검사
# ============================================================================
print('\n=== C. STATIC ===')
try:
    for nm, src in (('inline', INLINE), ('ko-vocab.js', VOCAB_JS), ('ko-read.js', READ_JS), ('ko-diag.js', DIAG_JS), ('ko-dict-audio.js', AUDIO_JS)):
        esprima.parseScript(src)
    syn = True
except Exception as e:
    syn = str(e)
check('C1 esprima syntax pass: inline + ko-vocab.js · ko-read.js · ko-diag.js · ko-dict-audio.js', syn is True, syn)
check('C2 zero external URLs in index.html + ko-*.js',
      all('http://' not in x and 'https://' not in x and '//cdn' not in x for x in (HTML, VOCAB_JS, READ_JS, DIAG_JS, AUDIO_JS)))
check('C3 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('C4 lazy Korean audio element: <audio id="ko-audio" preload="none"> with NO src attribute in HTML; English audio unchanged',
      re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">']
      and HTML.count('<audio') == 2)
check('C5 script order: en-imgdata-e456 → ko-vocab → ko-read → ko-diag → ko-dict-audio → inline',
      0 < HTML.index('<script src="en-imgdata-e456.js"></script>')
      < HTML.index('<script src="ko-vocab.js"></script>')
      < HTML.index('<script src="ko-read.js"></script>')
      < HTML.index('<script src="ko-diag.js"></script>')
      < HTML.index('<script src="ko-dict-audio.js"></script>')
      < HTML.index('<script>', HTML.index('<script src="ko-dict-audio.js"></script>')))
check('C6 no data:audio payloads; mp3 sprites are real files (10 mp3: 8 English + 2 Korean)',
      all('data:audio' not in x for x in (HTML, VOCAB_JS, READ_JS, DIAG_JS, AUDIO_JS))
      and len([f for f in os.listdir(APP) if f.endswith('.mp3')]) == 10)
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
check('C7 folder file count at most 86 (with docs; v10 adds ko-audio-play/dict/extra.js)', len(app_files) <= 86, len(app_files))
rt_files = [f for f in app_files if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-')
            or (f.startswith('en-audio-') and f.endswith('.js')) or f in ('math-units.js', 'math-engine.js')
            or f.endswith('.mp3') or f in ('ko-vocab.js', 'ko-read.js', 'ko-diag.js', 'ko-dict-audio.js',
                                           'ko-audio-play.js', 'ko-audio-dict.js', 'ko-audio-extra.js')]
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in rt_files)
uploaded = [f for f in app_files if not f.startswith('docs/')]
print('  app files: %d (docs %d, uploaded %d) · runtime bundle: %d bytes (%.2f MiB)' % (
    len(app_files), len([f for f in app_files if f.startswith('docs/')]), len(uploaded), runtime_bytes, runtime_bytes / 1048576))
check('C8 runtime bundle under 30.0 MiB (v10 adds Korean storyteller audio sprites)', runtime_bytes < int(30.0 * 1024 * 1024), runtime_bytes)
check('C9 uploaded (non-docs) file count compact (≤ 63, GitHub Pages; + v10 ko-audio play/dict/extra 3)', len(uploaded) <= 63, len(uploaded))
check('C10 no per-word Korean mp3 files (sprites only)',
      sorted(f for f in app_files if f.startswith('ko-sprite-')) == ['ko-sprite-dict.mp3', 'ko-sprite-read.mp3'])
check('C11 HTML has mode-card host #ko-modes in #ko-home and one ko-play/ko-result/ko-readlist screen',
      'id="ko-modes"' in BODY and BODY.count('id="ko-play"') == 1 and BODY.count('id="ko-result"') == 1 and BODY.count('id="ko-readlist"') == 1)

# ============================================================================
# D. mock-DOM — 국어 홈 모드 카드 · 자모 받아쓰기
# ============================================================================
print('\n=== D. MOCK-DOM: KOREAN HOME MODE CARDS · JAMO DICTATION ===')
p = Page(dict(FIX45))
raw0 = p.jsj('__storageRaw()')
check('D1 load with Maxi 45 keys: zero localStorage writes, byte-identical',
      p.js('__writeLog()') == '[]' and raw0 == FIX45)
# v10 받아쓰기 팩(동화 구연 음성)을 미리 실어 두고 전용 오디오 요소를 스템한다
p.ctx.eval(open(os.path.join(APP, 'ko-audio-dict.js'), encoding='utf-8').read())
p.ctx.eval('__k10stub();')
V10 = json.loads(p.js('JSON.stringify(window.CWQ_KO_AUDIO.v10.dict)'))
check('D1b v10 받아쓰기 팩 로드: voice ko-kr-storyteller-9 · 1,000낱말 · 32kbps 24kHz mono · gap 0.30s',
      V10['voice'] == 'ko-kr-storyteller-9' and V10['count'] == 1000 and V10['sr'] == 24000
      and V10['kbps'] == 32 and abs(V10['gap'] - 0.30) < 1e-9 and len(V10['map']) == 1000, V10.get('count'))
hub = p.js('__text("#ko-modes")')
check('D2 Korean panel core cards mention 맞춤법 퀴즈 · 받아쓰기 · 짧은 글 읽기 (1,000낱말)',
      '맞춤법 퀴즈' in hub and '받아쓰기' in hub and '짧은 글 읽기' in hub and '1,000낱말' in hub, hub[:180])
p.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
cards = p.jsj('__texts("#ko-modes [data-ko-mode]")')
aux_cards = p.jsj('__texts("#ko-aux-modes [data-ko-mode]")')
check('D3 Korean panel: 3 core cards (맞춤법 퀴즈 · 받아쓰기 · 짧은 글 읽기) + 2 aux cards in 더 보기 (어휘 관계 300 · 배치 진단 12문항)',
      p.js('__qa("#ko-modes [data-ko-mode]").length') == 3
      and all(x in cards[0] for x in ('맞춤법 퀴즈', '1,000'))
      and all(x in cards[1] for x in ('받아쓰기', '1,000'))
      and all(x in cards[2] for x in ('짧은 글 읽기', '40편'))
      and p.js('__qa("#ko-aux-modes [data-ko-mode]").length') == 2
      and all(x in aux_cards[0] for x in ('어휘 관계', '300'))
      and all(x in aux_cards[1] for x in ('배치 진단', '12문항')), (cards, aux_cards))
check('D4 existing Korean panel intact: 3 tiles, 7 categories, 1000개 note + tapping 맞춤법 퀴즈 starts play directly with 3 difficulty chips (mid is-on)',
      p.js('__qa("#summary-strip .sum-tile").length') == 3 and p.js('__qa("#cat-grid .cat-card").length') == 7
      and '1000개' in p.js('__byId("levels-note").textContent')
      and (p.js('__click("[data-ko-mode=\\"quiz\\"]")') or True) and p.js('__byId("screen-play").hidden') is False
      and p.js('__byId("path-level").hidden') is True
      and p.js('__qa("#quiz-tiers [data-path-tier]").length') == 3
      and p.js('__q("#quiz-tiers [data-path-tier=\\"mid\\"]").classList.contains("is-on")'))
p.js('__click("#btn-quit")')
p.js('__click("[data-ko-mode=\\"dict\\"]")')
qs = p.jsj('__koState().koRound.qs')
check('D5 dictation round: 8 questions — v10 받아쓰기 음성으로 8/8 소리 있음, all 1~3 syllables',
      p.js('__koState().koRound.mode') == 'ko-dict' and len(qs) == 8
      and sum(1 for q in qs if q['hasAudio']) == 8 and sum(1 for q in qs if not q['hasAudio']) == 0
      and all(len(q['q']['answer'].replace(' ', '')) <= 3 for q in qs), [(q['q']['answer'], q['hasAudio']) for q in qs])
check('D6 dictation screen: #ko-play visible, chip 자모 받아쓰기, count 1 / 8, body.ko-playing',
      p.js('__byId("ko-play").hidden') is False and p.js('__text("#ko-play-chip")') == '자모 받아쓰기'
      and p.js('__text("#ko-play-count")') == '1 / 8' and p.js('document.body.classList.contains("ko-playing")') is True)
check('D7 ko audio is lazy: no src before first tap', p.js('__koAudioSrc()') == '')
# 첫 문제 검사: 문장·그린 그림·타일 구조
q0 = p.jsj('__koDictQ()')
st0 = p.jsj('__koDictQ().dict')
n_syl = len([s for s in st0['syls'] if not s['space']])
sent_txt = p.js('__text("#ko-stage .ko-dict-sent")')
check('D8 dictation always shows the blank context sentence (meaning/context shown — no sound-only ㅐ/ㅔ cue)',
      sent_txt and '?' in sent_txt and len(sent_txt) >= 8, sent_txt)
check('D9 syllable boxes = word syllables; tray has 3 rows (cho/jung/jong) × 3 tiles',
      p.js('__qa("#ko-dict-boxes .ko-syl-box").length') == n_syl
      and p.js('__qa("#ko-dict-tray .ko-tile-row").length') == 3
      and p.js('__qa("#ko-dict-tray .ko-tile-row[data-pos=\\"cho\\"] .ko-tile").length') == 3
      and p.js('__qa("#ko-dict-tray .ko-tile-row[data-pos=\\"jung\\"] .ko-tile").length') == 3
      and p.js('__qa("#ko-dict-tray .ko-tile-row[data-pos=\\"jong\\"] .ko-tile").length') == 3
      and all(x['cho'] in range(19) and x['jung'] in range(21) and x['jong'] in range(28) for x in st0['syls'] if not x['space']))
has_audio_q0 = q0['hasAudio']
check('D10 audio row for audio question: 42px-style pills 🔊 다시 듣기 + 🐢 느리게 0.75x; non-audio question falls back to picture+context',
      (p.js('!!__byId("ko-play-word")') and p.js('!!__byId("ko-play-slow")') and '0.75x' in p.js('__text("#ko-play-slow")')) if has_audio_q0
      else (p.js('!__byId("ko-play-word")') and len(p.js('__text("#ko-stage .ko-dict-noaudio")') or '') > 0))
if has_audio_q0:
    p.ctx.eval('__KV10__.plays.length = 0; __KAUDIO__.plays.length = 0;')
    p.js('__click("#ko-play-word")')
    pl = p.jsj('__k10plays()')
    clip = V10['map']['w.' + q0['q']['id']]
    check('D11 🔊 다시 듣기 plays the word clip from ko-audio-dict.js (v10 Blob URL 스프라이트) at normal rate',
          len(pl) == 1 and abs(pl[0][0] - clip[0]) < 1e-9 and pl[0][1] == 1 and pl[0][2] == 'blob:v10/mock', pl)
    p.js('__click("#ko-play-slow")')
    pl2 = p.jsj('__k10plays()')
    check('D12 🐢 느리게 0.75x replays same v10 clip at playbackRate 0.75', len(pl2) == 2 and pl2[1][1] == 0.75
          and abs(pl2[1][0] - clip[0]) < 1e-9, pl2)
# 1번 문제 풀이 → 결과·SRS·통계
ans0 = p.js('__koDictSolveAll()')
check('D13 solving question 1 with correct tiles completes word + feedback ok + next button appears',
      p.js('__koDictQ().dict.solved') is True and 'show' in p.js('__byId("ko-feedback").className')
      and 'ok' in p.js('__byId("ko-feedback").className') and ans0 in p.js('__text("#ko-feedback")')
      and p.js('!!__byId("btn-next")'))
check('D14 audio row present in completed-word feedback (다시 듣기 + 느리게) for audio word', (p.js('!!__byId("ko-fb-replay")') and p.js('!!__byId("ko-fb-slow")')) if has_audio_q0 else True)
p.js('__click("#btn-next")')
check('D15 next button moves to question 2 (count 2 / 8)', p.js('__text("#ko-play-count")') == '2 / 8' and p.js('__koState().koRound.i') == 1)
for i in range(1, 8):
    q = p.jsj('__koDictQ()')
    sent = p.js('__text("#ko-stage .ko-dict-sent")')
    if not (sent and '?' in sent):
        FAIL.append(('D16', 'q%d sentence missing' % (i + 1)))
    p.js('__koDictSolveAll()')
    p.js('__click("#btn-next")')
stD = p.jsj('__storage()')
check('D16 all 8 dictation questions show blank sentence and solve → result 8 / 8, ko-result visible',
      p.js('__byId("ko-result").hidden') is False and p.js('__byId("ko-play").hidden') is True
      and p.js('__text("#ko-result .score-big")') == '8' and '한 판 끝' in p.js('__text("#ko-result")'))
check('D17 dictation SRS cards cwq_card_ko:d:<id> box 1 (8 cards), stats cwq_ko_dict 1판·8문항·8정답, history ko-dict sub ko, streak',
      len([k for k in stD if k.startswith('cwq_card_ko:d:')]) == 8
      and all(stD[k]['box'] == 1 for k in stD if k.startswith('cwq_card_ko:d:'))
      and stD.get('cwq_ko_dict') == {'rounds': 1, 'answered': 8, 'correct': 8}
      and any(v.get('mode') == 'ko-dict' and v.get('sub') == 'ko' and v.get('score') == 8 and v.get('total') == 8 for k, v in stD.items() if k.startswith('cwq_history_') and k not in FIX45)
      and stD['cwq_streak']['count'] >= 1, stD.get('cwq_ko_dict'))
check('D18 existing 45 keys untouched after dictation flow',
      all(p.jsj('__storageRaw()')[k] == FIX45[k] for k in FIX45 if not k.startswith('cwq_history_') and k != 'cwq_streak'))

# ---- 틀림·힌트·지우기 동작 ----
p2 = Page(dict(FIX45))
p2.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"dict\\"]")')
p2.js('__koDictPick("cho", true)')
wrong_jung = p2.js('__koDictPick("jung", false)')
p2.js('__koDictPick("jong", true)')
st19 = p2.jsj('__koDictQ().dict')
check('D19 wrong tile (with all 3 slots filled): wrong jung slot clears, correct slots stay, feedback says 다시 봐요 + rule/tip, wrong count 1',
      st19['wrong'] == 1 and st19['built'][st19['active']]['jung'] is None
      and st19['built'][st19['active']]['cho'] is not None and st19['built'][st19['active']]['jong'] is not None
      and 'no' in p2.js('__byId("ko-feedback").className')
      and '다시' in p2.js('__text("#ko-feedback")')
      and p2.js('__koDictQ().q.rule') in p2.js('__text("#ko-feedback")'), wrong_jung)
p2.js('__click("#ko-dict-hint")')
hint_txt = p2.js('__text("#ko-feedback")')
check('D20 hint highlights the correct tile in the next empty slot (jung → 가운데 소리 hinted)',
      '힌트' in hint_txt and '가운데 소리' in hint_txt
      and p2.js('__qa("#ko-dict-tray .ko-tile.is-hint").length') == 1
      and p2.js('__koDictQ().dict.hint') is True, hint_txt[:80])
p2.js('__click("#ko-dict-back")')
st21 = p2.jsj('__koDictQ().dict')
check('D21 backspace clears the last filled slot (jong), keeping cho',
      st21['built'][st21['active']]['jong'] is None and st21['built'][st21['active']]['cho'] is not None)
p2.js('__koDictSolveAll()')
stW = p2.jsj('__storage()')
q1id = p2.js('__koDictQ().q.id')
check('D22 solved after mistakes: feedback shows word, SRS card for that word is box 0 (not mastered), round continues',
      p2.js('__koDictQ().dict.solved') is True and stW['cwq_card_ko:d:' + q1id]['box'] == 0
      and stW['cwq_card_ko:d:' + q1id]['wrongCount'] == 1)
p2.js('__click("#btn-next")')
for i in range(1, 8):
    p2.js('__koDictSolveAll(); __click("#btn-next")')
check('D23 round with 1 imperfect word scores 7 / 8 on result', p2.js('__text("#ko-result .score-big")') == '7')

# ============================================================================
# E. mock-DOM — 어휘 관계 300 · SRS · 어휘 복습
# ============================================================================
print('\n=== E. MOCK-DOM: VOCAB RELATIONS (300) · SRS · VOCAB REVIEW ===')
p3 = Page(dict(FIX45))
p3.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"vocab\\"]"); __click("#path-level [data-path-tier=\\"mid\\"]")')
vqs = p3.jsj('__koState().koRound.qs')
vrel = Counter(x['item']['rel'] for x in vqs)
check('E1 vocab round: 10 questions = 반의어 4 + 유의어 3 + 포함·분류 3; chip 어휘 관계; count 1 / 10',
      p3.js('__koState().koRound.mode') == 'ko-vocab' and len(vqs) == 10
      and vrel == {'antonym': 4, 'synonym': 3, 'category': 3}
      and p3.js('__text("#ko-play-chip")') == '어휘 관계' and p3.js('__text("#ko-play-count")') == '1 / 10', vrel)
vq0 = p3.jsj('__koState().koRound.qs[0].item')
check('E2 vocab question shows relation chip + level + stem + 3 choices (no context-free ㅐ/ㅔ trap)',
      p3.js('__text("#ko-stage .ko-vocab-stem")') == vq0['stem']
      and p3.js('__qa("#ko-choices .ko-choice").length') == 3
      and p3.js('__text("#ko-stage .ko-vocab-chip")') in ('반의어', '유의어', '포함·분류')
      and p3.js('__text("#ko-stage .ko-vocab-level")') in ('쉬움', '보통', '어려움')
      and not any(ae_swap_trap(vq0['choices'][i], vq0['choices'][j]) for i in range(3) for j in range(i + 1, 3)))
picked = p3.js('__koPickChoice(true)')
check('E3 correct choice → feedback ok with 왜? tip (explanation), next button appears, answer button marked right',
      picked == vq0['answer'] and 'ok' in p3.js('__byId("ko-feedback").className')
      and '왜?' in p3.js('__text("#ko-feedback")') and vq0['tip'] in p3.js('__text("#ko-feedback")')
      and p3.js('!!__byId("btn-next")') and p3.js('__qa("#ko-choices .ko-choice.is-right").length') == 1)
stV1 = p3.jsj('__storage()')
check('E4 vocab SRS card written at cwq_card_ko:v:<id> box 1 after 1 correct', stV1.get('cwq_card_ko:v:' + vq0['id'], {}).get('box') == 1)
p3.js('__click("#btn-next")')
for i in range(1, 10):
    p3.js('__koPickChoice(true); __click("#btn-next")')
stV = p3.jsj('__storage()')
check('E5 completing 10/10 → result 10, stats cwq_ko_vocab (1판 · 10문항 · 10정답 · byRel 3종), 10 cards box 1, history ko-vocab',
      p3.js('__byId("ko-result").hidden') is False and p3.js('__text("#ko-result .score-big")') == '10'
      and stV.get('cwq_ko_vocab', {}).get('rounds') == 1 and stV['cwq_ko_vocab']['answered'] == 10 and stV['cwq_ko_vocab']['correct'] == 10
      and set(stV['cwq_ko_vocab']['byRel'].keys()) == {'antonym', 'synonym', 'category'}
      and len([k for k in stV if k.startswith('cwq_card_ko:v:')]) == 10
      and all(stV[k]['box'] == 1 for k in stV if k.startswith('cwq_card_ko:v:'))
      and any(v.get('mode') == 'ko-vocab' and v.get('sub') == 'ko' and v.get('score') == 10 for k, v in stV.items() if k.startswith('cwq_history_') and k not in FIX45))
# 틀린 답 → 박스 0 · 정답 표시 · 팁
p3b = Page(dict(FIX45))
p3b.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"vocab\\"]"); __click("#path-level [data-path-tier=\\"mid\\"]")')
wq = p3b.jsj('__koState().koRound.qs[0].item')
p3b.js('__koPickChoice(false)')
stWv = p3b.jsj('__storage()')
check('E6 wrong vocab answer → box 0 + wrongCount 1, shows correct answer & 왜? tip; rest correct → 9 / 10',
      stWv.get('cwq_card_ko:v:' + wq['id'], {}).get('box') == 0 and stWv['cwq_card_ko:v:' + wq['id']]['wrongCount'] == 1
      and wq['answer'] in p3b.js('__text("#ko-feedback")') and 'no' in p3b.js('__byId("ko-feedback").className'))
p3b.js('__click("#btn-next")')
for i in range(1, 10):
    p3b.js('__koPickChoice(true); __click("#btn-next")')
check('E7 result 9 / 10 after 1 wrong', p3b.js('__text("#ko-result .score-big")') == '9')
# 어휘 복습: due 카드 2장 → 복습 시작
seedV = dict(FIX45)
for vid in ('ant-001', 'syn-001'):
    seedV['cwq_card_ko:v:' + vid] = json.dumps({'box': 0, 'due': PINNED_NOW - 5000, 'wrongCount': 1, 'okCount': 0, 'last': PINNED_NOW - 86400000, 'manual': False})
p3c = Page(seedV)
p3c.js('__click(".dock-btn[data-tab=\\"review\\"]")')
rev = p3c.js('__text("#view-review")')
check('E8 review tab shows 국어 어휘 복습 block with 2 due cards + (2문제) button',
      p3c.js('!!__byId("ko-vocab-review-block")') and '2개 카드' in rev and '지금 복습 2개' in rev
      and '(2문제)' in p3c.js('__text("#btn-ko-vocab-review")'), rev[:160])
p3c.js('__click("#btn-ko-vocab-review")')
rqs = p3c.jsj('__koState().koRound.qs')
check('E9 vocab review round: 2 questions from due cards (ant-001, syn-001)',
      p3c.js('__koState().koRound.mode') == 'ko-vocab' and len(rqs) == 2
      and set(x['item']['id'] for x in rqs) == {'ant-001', 'syn-001'})
for i in range(2):
    p3c.js('__koPickChoice(true); __click("#btn-next")')
stR = p3c.jsj('__storage()')
check('E10 vocab review advances both cards 0→1 and records ko-vocab history',
      stR['cwq_card_ko:v:ant-001']['box'] == 1 and stR['cwq_card_ko:v:syn-001']['box'] == 1
      and any(v.get('mode') == 'ko-vocab' for k, v in stR.items() if k.startswith('cwq_history_') and k not in FIX45))

# ============================================================================
# F. mock-DOM — 읽기 40편
# ============================================================================
print('\n=== F. MOCK-DOM: READING 40 PASSAGES ===')
p4 = Page(dict(FIX45))
p4.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"read\\"]")')
check('F1 reading Level 3: #ko-readlist visible, 초1 추천 보통(L2) 15편, 4 level filter chips, summary 읽은 글 0 / 40편',
      p4.js('__byId("ko-readlist").hidden') is False and p4.js('__qa("#ko-readlist .ko-read-card").length') == 15
      and p4.js('__qa("#ko-readlist [data-read-filter]").length') == 4
      and p4.js('__q("#ko-readlist .is-reco[data-path-tier]").getAttribute("data-read-filter")') == 'L2'
      and '읽은 글 0 / 40편' in p4.js('__text("#ko-readlist")'))
p4.js('__click("[data-read-filter=\\"L3\\"]")')
n_l3 = p4.js('__qa("#ko-readlist .ko-read-card").length')
p4.js('__click("[data-read-filter=\\"L1\\"]")')
n_l1 = p4.js('__qa("#ko-readlist .ko-read-card").length')
p4.js('__click("[data-read-filter=\\"all\\"]")')
check('F2 level filters: L3 10편 · L1 15편 · 전체 40편', n_l3 == 10 and n_l1 == 15 and p4.js('__qa("#ko-readlist .ko-read-card").length') == 40, (n_l3, n_l1))
p4.js('__click("[data-rid=\\"r01\\"]")')
p1 = PASSAGES[0]
check('F3 reader opens r01: title 우리 집 강아지, 2 sentences, 읽었어요! button, chip 읽기 L1',
      p4.js('__byId("ko-play").hidden') is False and p4.js('__text("#ko-stage .ko-read-title")') == p1['title']
      and p4.js('__qa("#ko-stage .ko-read-sent").length') == len(p1['sentences'])
      and p4.js('__text("#ko-read-done")') == '읽었어요!' and p4.js('__text("#ko-play-chip")') == '읽기 L1')
p4.ctx.eval('__KAUDIO__.plays.length = 0')
p4.js('__click("#ko-read-play")')
plr = p4.jsj('__kplays()')
clip_r = AUDIO['read']['r01']
check('F4 reading 듣기 plays passage clip from ko-sprite-read.mp3 (normal rate), 느리게 0.75x works',
      p4.js('__koAudioSrc()') == 'ko-sprite-read.mp3' and len(plr) == 1 and abs(plr[0][0] - clip_r['start']) < 1e-9 and plr[0][1] == 1 and plr[0][2] == 'ko-sprite-read.mp3', plr)
p4.js('__click("#ko-read-slow")')
plr2 = p4.jsj('__kplays()')
check('F5 reading slow pill rate 0.75', len(plr2) == 2 and plr2[1][1] == 0.75)
p4.js('__click("#ko-read-done")')
stF1 = p4.jsj('__storage()')
check('F6 읽었어요! → comprehension question phase: 3 choices, prompt = question, cwq_read_stats.reads 1, cwq_read_r01.reads 1',
      p4.js('__text("#ko-prompt")') == p1['question']['q'] and p4.js('__qa("#ko-choices .ko-choice").length') == 3
      and stF1.get('cwq_read_stats', {}).get('reads') == 1 and stF1.get('cwq_read_r01', {}).get('reads') == 1)
p4.js('__koPickChoice(true)')
stF2 = p4.jsj('__storage()')
rs = stF2['cwq_read_stats']
check('F7 correct comprehension answer → explanation shown, cwq_read_stats answered 1 correct 1, byLevel L1 1/1, cwq_read_r01 qOk 1/1, history ko-read 1/1',
      p1['question']['exp'] in p4.js('__text("#ko-feedback")') and rs['answered'] == 1 and rs['correct'] == 1
      and rs['byLevel']['L1'] == {'a': 1, 'c': 1} and stF2['cwq_read_r01']['qOk'] == 1 and stF2['cwq_read_r01']['qTotal'] == 1
      and any(v.get('mode') == 'ko-read' and v.get('sub') == 'ko' and v.get('score') == 1 and v.get('total') == 1 for k, v in stF2.items() if k.startswith('cwq_history_') and k not in FIX45)
      and p4.js('!!__byId("ko-read-next")') and p4.js('!!__byId("ko-read-list")'))
p4.js('__click("#ko-read-next")')
check('F8 다음 글 → r02 (비 오는 날), phase back to read with 읽었어요!', p4.js('__text("#ko-stage .ko-read-title")') == PASSAGES[1]['title']
      and p4.js('!!__byId("ko-read-done")') is True)
p4.js('__click("#ko-read-done")')
p4.js('__koPickChoice(false)')
stF3 = p4.jsj('__storage()')
check('F9 wrong comprehension answer → shows correct answer + exp, answered 2 correct 1', stF3['cwq_read_stats']['answered'] == 2
      and stF3['cwq_read_stats']['correct'] == 1 and PASSAGES[1]['question']['answer'] in p4.js('__text("#ko-feedback")'))
p4.js('__click("#ko-read-list")')
check('F10 목록으로 → list again: 읽은 글 2 / 40편, r01·r02 marked is-read, 정답률 50%',
      p4.js('__byId("ko-readlist").hidden') is False and '읽은 글 2 / 40편' in p4.js('__text("#ko-readlist")')
      and '확인 문제 정답률 50%' in p4.js('__text("#ko-readlist")')
      and p4.js('document.querySelector(".ko-read-card[data-rid=\\"r01\\"]").classList.contains("is-read")')
      and p4.js('document.querySelector(".ko-read-card[data-rid=\\"r02\\"]").classList.contains("is-read")'))

# ============================================================================
# G. mock-DOM — 배치 진단 12
# ============================================================================
print('\n=== G. MOCK-DOM: PLACEMENT DIAGNOSTIC 12 ===')
p5 = Page(dict(FIX45))
p5.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"diag\\"]")')
dqs = p5.jsj('__koState().koRound.qs')
dkind = Counter(x['item']['kind'] for x in dqs)
check('G1 diagnostic round: 12 items (spell 4 · vocab 4 · read/dict 4), chip 배치 진단, count 1 / 12',
      p5.js('__koState().koRound.mode') == 'ko-diag' and len(dqs) == 12
      and dkind['spell'] == 4 and dkind['vocab'] == 4 and dkind.get('read', 0) + dkind.get('dict', 0) == 4
      and p5.js('__text("#ko-play-chip")') == '배치 진단' and p5.js('__text("#ko-play-count")') == '1 / 12', dict(dkind))
p5.js('__koPickChoice(true)')
check('G2 diagnostic feedback shows answer + tip and next button (recommendation-only tone)',
      'ok' in p5.js('__byId("ko-feedback").className') and dqs[0]['item']['tip'] in p5.js('__text("#ko-feedback")') and p5.js('!!__byId("btn-next")'))
p5.js('__click("#btn-next")')
for i in range(1, 12):
    p5.js('__koPickChoice(true); __click("#btn-next")')
stG = p5.jsj('__storage()')
place = stG.get('cwq_place_ko', {})
check('G3 all correct → result recommends 어려움 · 초2~3, score 12, cwq_place_ko {band 어려움, correct 12, total 12, perCat 4/4 each}',
      p5.js('__byId("ko-result").hidden') is False and p5.js('__text("#ko-result .score-big")') == '12'
      and '어려움 · 초2~3' in p5.js('__text("#ko-result")')
      and place.get('band') == '어려움' and place.get('bandId') == 'st3' and place.get('correct') == 12 and place.get('total') == 12
      and place.get('perCat', {}).get('spell') == {'a': 4, 'c': 4} and place.get('perCat', {}).get('vocab') == {'a': 4, 'c': 4}
      and place.get('perCat', {}).get('read') == {'a': 4, 'c': 4}
      and any(v.get('mode') == 'ko-diag' and v.get('sub') == 'ko' for k, v in stG.items() if k.startswith('cwq_history_') and k not in FIX45), place)
# 5문항만 맞힘 → 보통(초1)
p5b = Page(dict(FIX45))
p5b.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"diag\\"]")')
for i in range(12):
    p5b.js('__koPickChoice(' + ('true' if i < 5 else 'false') + ')')
    p5b.js('__click("#btn-next")')
stG2 = p5b.jsj('__storage()')
check('G4 5/12 → recommends 보통 · 초1 (cwq_place_ko band 보통)', stG2['cwq_place_ko']['band'] == '보통'
      and '보통 · 초1' in p5b.js('__text("#ko-result")') and stG2['cwq_place_ko']['correct'] == 5, stG2.get('cwq_place_ko'))
# 0~4 → 쉬움(만5~6)
p5c = Page(dict(FIX45))
p5c.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"diag\\"]")')
for i in range(12):
    p5c.js('__koPickChoice(' + ('true' if i < 3 else 'false') + ')')
    p5c.js('__click("#btn-next")')
stG3 = p5c.jsj('__storage()')
check('G5 3/12 → recommends 쉬움 · 만5~6세; result says 추천일 뿐 (no lock)',
      stG3['cwq_place_ko']['band'] == '쉬움' and '쉬움 · 만5~6세' in p5c.js('__text("#ko-result")')
      and '추천일 뿐' in p5c.js('__text("#ko-result")'))
p5c.js('__click("#kores-home")')
cards_g = p5c.jsj('__texts("#ko-aux-modes [data-ko-mode]")')
check('G6 back to Korean panel: aux diag card shows 추천: 쉬움 · 만5~6세 and all 5 mode cards still enabled (no mode locked)',
      p5c.js('__byId("ko-home").hidden') is False and '추천: 쉬움 · 만5~6세' in cards_g[1]
      and all(p5c.js('__qa("#ko-modes [data-ko-mode]")[%d].disabled' % k) is False for k in range(3))
      and all(p5c.js('__qa("#ko-aux-modes [data-ko-mode]")[%d].disabled' % k) is False for k in range(2)), cards_g[1][-40:])

# ============================================================================
# H. mock-DOM — 기존 과목 불변 · 기록 라벨 · 키 보존
# ============================================================================
print('\n=== H. MOCK-DOM: EXISTING SUBJECTS INTACT · RECORDS · KEY PRESERVATION ===')
# H1: 기존 국어 맞춤법 한 판이 새 모드와 안 섞이고 그대로 동작
p6 = Page(dict(FIX45))
p6.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
p6.js('__click("[data-ko-mode=\\"quiz\\"]"); __click("#quiz-tiers [data-play-tier=\\"easy\\"]")')
check('H1 existing Korean spelling round launches after C-1 (screen-play visible, 1 / 10, ko-play hidden, koScreen null)',
      p6.js('__byId("screen-play").hidden') is False and p6.js('__text("#play-count")') == '1 / 10'
      and p6.js('__byId("ko-play").hidden') is True and p6.js('__koState().koScreen') is None
      and p6.js('document.body.classList.contains("ko-playing")') is False)
# H2: 수학·영어 홈 그대로
p6.js('__click("#btn-quit")')
p6.js('__click(".subject-tab[data-subject=\\"ma\\"]")')
check('H2 Math home intact: unified learning cards + 단원 학습 Level 3 에 전체 26유닛', p6.js('__byId("ma-home").hidden') is False
      and p6.js('__byId("ma-learn-daily") === null') and p6.js('__byId("ma-learn-units") === null')
      and (p6.js('__click("#ma-learn-units-g1")') or True) and (p6.js('__click("#path-level [data-path-tier=\\"all\\"]")') or True)
      and p6.js('__qa("#path-level .ma-unit").length') == 26
      and (p6.js('__click("#path-back")') or True))
p6.js('__click(".subject-tab[data-subject=\\"en\\"]")')
check('H3 English panel intact (600 words stat row, 3 core learning cards + gpc play toolbar stage chips 7개)',
      all(x in p6.js('__text("#en-head")') for x in ('600', '단어'))
      and p6.js('__qa("#en-modes [data-en-learn]").length') == 3
      and (p6.js('__click("#en-learn-gpc")') or True) and p6.js('__byId("en-play").hidden') is False
      and p6.js('__qa("#en-play [data-en-stage-chip]").length') == 7
      and (p6.js('__click("#en-btn-quit")') or True))
p6.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('H4 Korean dex tab intact (120 first-page tiles)', p6.js('__qa("#view-dex .dex-tile").length') == 120)
# H5: 기록 탭 — 새 국어 모드 라벨 + 기존 기록 그대로
seedH = dict(FIX45)
mw = PINNED_NOW - 1000
for i, (mode, score, total) in enumerate((('ko-dict', 8, 8), ('ko-vocab', 9, 10), ('ko-read', 1, 1), ('ko-diag', 7, 12))):
    seedH['cwq_history_%d' % (mw + i * 1000)] = json.dumps({'mode': mode, 'sub': 'ko', 'score': score, 'total': total, 't': mw + i * 1000})
pH = Page(seedH)
pH.js('__click(".dock-btn[data-tab=\\"records\\"]")')
rec = pH.js('__text("#view-records")')
check('H5 records tab: Korean new-mode history rows labelled 자모 받아쓰기 · 어휘 관계 · 읽기 · 배치 진단; existing records intact',
      all(x in rec for x in ('자모 받아쓰기', '어휘 관계', '읽기', '배치 진단'))
      and '8 / 8' in rec and '9 / 10' in rec and '7 / 12' in rec
      and '쉬움' in rec and pH.js('__qa("#view-records .hist-row").length') >= 12, rec[:200])
check('H6 records tab read-only (zero localStorage writes)', pH.js('__writeLog()') == '[]')
# H7: 45키 최종 보존 — 모든 새 모드 흐름을 거쳐도 기존 키는 그대로
p7 = Page(dict(FIX45))
p7.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
for mode in ('dict', 'vocab'):
    p7.js('__click("[data-ko-mode=\\"%s\\"]")' % mode)
    if mode == 'vocab':
        p7.js('__click("#path-level [data-path-tier=\\"mid\\"]")')
    if mode == 'dict':
        for i in range(8):
            p7.js('__koDictSolveAll(); __click("#btn-next")')
    else:
        for i in range(10):
            p7.js('__koPickChoice(true); __click("#btn-next")')
    p7.js('__click("#kores-home")')
p7.js('__click("[data-ko-mode=\\"read\\"]"); __click("[data-read-filter=\\"all\\"]"); __click("[data-rid=\\"r05\\"]"); __click("#ko-read-done"); __koPickChoice(true)')
p7.js('__click("#ko-read-list"); __click("#ko-readlist-back")')
p7.js('__click("[data-ko-mode=\\"diag\\"]")')
for i in range(12):
    p7.js('__koPickChoice(true); __click("#btn-next")')
p7.js('__click("#kores-home")')
raw7 = p7.jsj('__storageRaw()')
st7 = p7.jsj('__storage()')
old_same = [k for k in FIX45 if k not in ('cwq_streak',) and not k.startswith('cwq_history_')]
check('H7 after dictation+vocab+reading+diagnostic rounds: every legacy key except streak/history is byte-identical to Maxi fixture',
      all(raw7.get(k) == FIX45[k] for k in old_same), [k for k in old_same if raw7.get(k) != FIX45[k]][:5])
new_keys = set(raw7) - set(FIX45)
allowed = all(k.startswith('cwq_card_ko:') or k in ('cwq_ko_dict', 'cwq_ko_vocab', 'cwq_read_stats', 'cwq_place_ko', 'cwq_streak')
               or k.startswith('cwq_read_') or (k.startswith('cwq_history_') and st7[k].get('sub') == 'ko')
               for k in new_keys)
check('H8 only safe new keys written: cwq_card_ko:* · cwq_ko_dict · cwq_ko_vocab · cwq_read_* · cwq_place_ko · cwq_history_(sub ko) · cwq_streak',
      allowed, sorted(new_keys)[:12])
check('H9 legacy histories (8 old rounds) still present and unchanged; cwq_stats/best/cards untouched',
      all(raw7.get(k) == FIX45[k] for k in FIX45 if k.startswith('cwq_history_178')))

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    seen = set()
    for n, d in FAIL:
        if n in seen:
            continue
        seen.add(n)
        print('  -', n, str(d)[:200])
    sys.exit(1)
print('ALL PHASE C-1 TESTS PASSED')
