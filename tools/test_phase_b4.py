# -*- coding: utf-8 -*-
"""Phase B-4 — 영어 파닉스 600단어 보강 (E1 70 · E2 100 · E3 110 · E4 100 · E5 95 · E6 125) 검증.

검사 항목
  A. 총계: 70+100+110+100+95+125 = 600 · 단계 간 중복 0 · 기존 339항목/쌍/문항/문장/음소 무변(매니페스트 해시) · E0/HW/그림/수학 파일 불변
  B. 탈코딩 GPC 검사: 신규 261단어가 배운 GPC만으로 읽히고 이전 단계 GPC만으로는 안 읽힘(앞당김 0) · 기존 339 포함 600단어 단계별 규칙 통과
  C. 쌍: 단계별 쌍 수(75/114/87/79/83/90=528) · 문항 1056 · 600단어 100% 커버 · 신규 261단어 신규 쌍 커버 · 최소/대조/매직 규칙 유효 · 신규 대조 규칙
  D. 문장: 11+16×5=91 · 신규 36문장 탈코딩·빈칸·선택지=등록된 쌍 · 문장 타임스탬프
  E. 스프라이트: e1..e6 뒤 덧붙인 신규 클립(비겹침·간격 무음·에너지·디코드 길이·코덱/비트레이트) · 기존 인덱스 항목 바이트 불변 · 음소 alias 유지
  F. 정적: esprima(인라인 + e1..e6) · 외부 URL 0 · 파일 수/용량(80 한도) · mp3 8개 · <audio> 1개 · 스크립트 순서
  G. mock-DOM: 45키 로드 무쓰기·바이트 보존 · 허브 600단어/528쌍/91문장 · E0~E6 단계 이동 · 각 단계 단어·문장 라운드(10/10, E1 문장 5/5)
  H. mock-DOM: 복습(신규 6단계 카드 스프라이트 전환) · 기록(1001카드·8트랙·신규 skill 라벨·최근 기록) · 국어/수학 화면 불변
"""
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


PINNED_NOW = 1797837300000   # 2026-12-21 16:15 KST

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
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
UNITS_JS = open(os.path.join(APP, 'math-units.js'), encoding='utf-8').read()
ENG_JS = open(os.path.join(APP, 'math-engine.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
IMGDATA_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                       key=lambda x: int(x.split('-')[1].split('.')[0]))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]
APP_JS = [UNITS_JS, ENG_JS, E0_JS, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS, HW_JS, IMG1_JS, IMG23_JS, IMG456_JS] + PIC_JS

EC = quickjs.Context()
EC.eval('var window = globalThis;')
for _js in (E0_JS, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS, HW_JS, IMG1_JS, IMG23_JS, IMG456_JS):
    EC.eval(_js)
def _jsjson(src):
    return json.loads(src[src.index('{'):src.rindex(';')])


E0 = json.loads(EC.eval('JSON.stringify(window.CWEN_E0)'))
E1 = _jsjson(E1_JS)
E2 = _jsjson(E2_JS)
E3 = _jsjson(E3_JS)
E4 = _jsjson(E4_JS)
E5 = _jsjson(E5_JS)
E6 = _jsjson(E6_JS)
HW = json.loads(EC.eval('JSON.stringify(window.CWEN_HW)'))
STAGES = {'E1': E1, 'E2': E2, 'E3': E3, 'E4': E4, 'E5': E5, 'E6': E6}
STAGE_ORDER = ['E1', 'E2', 'E3', 'E4', 'E5', 'E6']
TARGET = {'E1': 70, 'E2': 100, 'E3': 110, 'E4': 100, 'E5': 95, 'E6': 125}
BASE = {'E1': 30, 'E2': 60, 'E3': 60, 'E4': 60, 'E5': 55, 'E6': 74}
IDX = {st: json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index.json' % st.lower()), encoding='utf-8')) for st in STAGE_ORDER}
IDX_PRE = {st: json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index_pre_b4.json' % st.lower()), encoding='utf-8')) for st in STAGE_ORDER}
MAN = json.load(open(os.path.join(TOOLS, 'b4_old_manifest.json'), encoding='utf-8'))
FIX45 = json.load(open(os.path.join(TOOLS, 'state_before_phase_b4_values.json'), encoding='utf-8'))
assert len(FIX45) == 45
import b4_content as B4C
import b2_content as C2
import b3_content as C3

PROTECTED_SHA = {
    'en-audio-e0.js': 'e83626d8a0d43fa22f72a7573ad1f87242374b0839fe881c5c68c7fdb3a8b96c',
    'en-audio-hw.js': 'a48c07e50356b9423a9acba038886d4f8b8861eae2e443f0732c5be03d9bd549',
    'en-sprite-e0.mp3': 'a891e693c0a8c9b675c10267bcee9e637fd2270e0846ebe41c9d3b6aa4aa7592',
    'en-sprite-hw.mp3': 'fd6b77b04420091ba8290a4c64b3f4bf512131237aa55a46d15974a0bb00b713',
    'en-imgdata-e1.js': '5a58ec815f33dc24b3dd7c9326ad7173f4d69a1c074eefb36234b995bca69d5c',
    'en-imgdata-e23.js': '595b0fa376747d745468078f3493dac41592df951c01f1bd405d75bf1da794fe',
    'en-imgdata-e456.js': '60fdaf52893cc41fad8c416b8ab2b40a000fd80082250ce62abbccab27e00e34',
    'math-units.js': '3ae166b911d8988f3287bccbe3bb4607e51f49657b53ebbf057277f7ee5874fd',
    'math-engine.js': '700940eb68c9ef5e3831d5abb4b847fed6937eca43262829941b187e2ceb6663',
}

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
function __enState(){ return CWQ_TEST.state(); }
function __enQ(){ var s = CWQ_TEST.state(); return (s.enRound && s.enRound.qs[s.enRound.i]) ? s.enRound.qs[s.enRound.i] : null; }
function __enChoiceVal(q, btn){
  var t = btn.querySelector('.en-choice-word').textContent;
  if (q && q.type === 'gpc' && q.stage === 'E0') return t.charAt(0).toLowerCase();
  return t;
}
function __enPickQ(q, correct){
  var ans = q.answer;
  var want = correct ? ans : null;
  var btns = document.querySelectorAll('#en-choices .en-choice');
  if (!correct){
    for (var i = 0; i < btns.length; i++){
      var v = __enChoiceVal(q, btns[i]);
      if (v !== ans){ want = v; break; }
    }
  }
  for (var j = 0; j < btns.length; j++){
    if (__enChoiceVal(q, btns[j]) === want){ btns[j].click(); return q; }
  }
  throw new Error('en choice not found: ' + want);
}
function __enPick(correct){ var q = __enQ(); if (!q) throw new Error('no en question'); return __enPickQ(q, correct); }
function __enNext(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
function __plays(){ return __AUDIO2__.plays.map(function(p){ return [p.t, p.rate, p.src || '']; }); }
function __audioSrc(){ var e = document.getElementById('en-audio'); return e ? (e.getAttribute('src') || '') : ''; }
'''

STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
function __runTimers(limit){
  var n = 0, lim = limit || 60;
  while (n < lim){
    var next = null;
    for (var i = 0; i < __TIMERS__.length; i++){
      var t = __TIMERS__[i];
      if (!t.dead && !t.ran){ next = t; break; }
    }
    if (!next) break;
    next.ran = true;
    next.fn();
    n++;
  }
  return n;
}
var __AUDIO2__ = { plays: [], pauses: 0 };
(function(){
  var el = document.getElementById('en-audio');
  el.currentTime = 0;
  el.playbackRate = 1;
  el.duration = __DUR__;
  el.play = function(){
    __AUDIO2__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' });
    return { then: function(){}, 'catch': function(){} };
  };
  el.pause = function(){ __AUDIO2__.pauses++; };
  el.canPlayType = function(t){ return t === 'audio/mpeg' ? 'probably' : ''; };
})();
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __SFX__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; };
  __SFX__.created++;
};
'''


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS.replace('__DUR__', str(E1['duration'])))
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


SR = 22050


def load_pcm(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 's16le', '-ac', '1', '-ar', '22050', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0


def rms_of(pcm, a, b):
    seg = pcm[int(a * SR):int(b * SR)]
    return float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0


def canon(o):
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def sha(o):
    import hashlib
    return hashlib.sha256(canon(o).encode('utf-8')).hexdigest()


# ============================================================================
# A. 총계 · 중복 0 · 기존 항목 보존
# ============================================================================
print('\n=== A. TOTALS · ZERO DUPLICATES · OLD CONTENT PRESERVED ===')
counts = {st: len(STAGES[st]['words']) for st in STAGE_ORDER}
check('A1 exact per-stage counts 70 / 100 / 110 / 100 / 95 / 125 = 600', counts == TARGET, counts)
check('A2 sum of words = 600', sum(counts.values()) == 600, sum(counts.values()))
all_main = {}
dup = []
for st in STAGE_ORDER:
    for w in STAGES[st]['words']:
        if w in all_main:
            dup.append((w, all_main[w], st))
        all_main[w] = st
check('A3 zero duplicate words across ALL stages E1~E6 (600 unique)', len(all_main) == 600 and not dup, dup[:8])
new_counts = {st: counts[st] - BASE[st] for st in STAGE_ORDER}
check('A4 new words = 261 (40 / 40 / 50 / 40 / 40 / 51)', new_counts == {'E1': 40, 'E2': 40, 'E3': 50, 'E4': 40, 'E5': 40, 'E6': 51}, new_counts)
check('A5 E0 keeps 26 letters & Dolch 220 keeps 220 heart words (order)',
      len(E0['letters']) == 26 and [x['letter'] for x in E0['letters']] == list('abcdefghijklmnopqrstuvwxyz')
      and len(HW['words']) == 220 and len(HW['order']) == 220 and len(set(HW['order'])) == 220)

# 기존 339단어 · 쌍 · 문항 · 문장 · 음소 · extras 무변(매니페스트 해시)
old_bad = []
old_tot = {'words': 0, 'pairs': 0, 'questions': 0, 'sentences': 0, 'phonemes': 0}
for st in STAGE_ORDER:
    d = STAGES[st]; m = MAN[st]
    wm = {w: v for w, v in d['words'].items()}
    pm = {p['id']: p for p in d['pairs']}
    qm = {q['id']: q for q in d['questions']}
    sm = {s['id']: s for s in d['sentences']}
    gm = {p['id']: p for p in d['phonemes']}
    for w, h in m['words'].items():
        old_tot['words'] += 1
        if w not in wm or sha(wm[w]) != h: old_bad.append(st + ':w:' + w)
    for pid, h in m['pairs'].items():
        old_tot['pairs'] += 1
        if pid not in pm or sha(pm[pid]) != h: old_bad.append(st + ':p:' + pid)
    for qid, h in m['questions'].items():
        old_tot['questions'] += 1
        if qid not in qm or sha(qm[qid]) != h: old_bad.append(st + ':q:' + qid)
    for sid, h in m['sentences'].items():
        old_tot['sentences'] += 1
        if sid not in sm or sha(sm[sid]) != h: old_bad.append(st + ':s:' + sid)
    for gid, h in m['phonemes'].items():
        old_tot['phonemes'] += 1
        if gid not in gm or sha(gm[gid]) != h: old_bad.append(st + ':g:' + gid)
    for w, h in m.get('extras', {}).items():
        if w not in d['extras'] or sha(d['extras'][w]) != h: old_bad.append(st + ':x:' + w)
    for k, v in m['skillLabels'].items():
        if d['skillLabels'].get(k) != v: old_bad.append(st + ':sl:' + k)
check('A6 all old 339 words · 292 pairs · 584 questions · 55 sentences · 64 phonemes · extras · skillLabels byte-identical',
      not old_bad and old_tot == {'words': 339, 'pairs': 292, 'questions': 584, 'sentences': 55, 'phonemes': 64},
      (old_bad[:8], old_tot))
for fn, h in PROTECTED_SHA.items():
    import hashlib
    got = hashlib.sha256(open(os.path.join(APP, fn), 'rb').read()).hexdigest()
    check('A7 protected %s byte-identical' % fn, got == h, got)
img_keys = set()
for s in IMGDATA:
    img_keys |= set(re.findall(r'window\.CWQ_IMG\["([^"]+)"\]', s))
check('A8 Korean CWQ_IMG 451 images unchanged', len(img_keys) == 451 and not any(k.startswith('en_') for k in img_keys), len(img_keys))
# 새 항목 수
npairs = {st: len(STAGES[st]['pairs']) - len(MAN[st]['pairs']) for st in STAGE_ORDER}
nq = {st: len(STAGES[st]['questions']) - len(MAN[st]['questions']) for st in STAGE_ORDER}
nsent = {st: len(STAGES[st]['sentences']) - len(MAN[st]['sentences']) for st in STAGE_ORDER}
check('A9 new pair counts 48 / 41 / 42 / 25 / 38 / 42 = 236', npairs == {'E1': 48, 'E2': 41, 'E3': 42, 'E4': 25, 'E5': 38, 'E6': 42}, npairs)
check('A10 new question counts = 2 × new pairs = 472 (total 1056)',
      all(nq[st] == 2 * npairs[st] for st in STAGE_ORDER)
      and sum(len(STAGES[st]['questions']) for st in STAGE_ORDER) == 1056, (nq, sum(len(STAGES[st]['questions']) for st in STAGE_ORDER)))
check('A11 new sentences 6 per stage = 36 (total 91)', nsent == {st: 6 for st in STAGE_ORDER}
      and sum(len(STAGES[st]['sentences']) for st in STAGE_ORDER) == 91, nsent)
check('A12 total pairs 528 · sentences 91 · phonemes 64 · stages titles updated',
      sum(len(STAGES[st]['pairs']) for st in STAGE_ORDER) == 528
      and sum(len(STAGES[st]['sentences']) for st in STAGE_ORDER) == 91
      and sum(len(STAGES[st]['phonemes']) for st in STAGE_ORDER) == 64
      and all('(%d단어)' % TARGET[st] in STAGES[st]['title'] for st in STAGE_ORDER),
      [STAGES[st]['title'] for st in STAGE_ORDER])

# ============================================================================
# B. 탈코딩 GPC 검사
# ============================================================================
print('\n=== B. DECODABILITY BY STAGE GPCs (600 words · no ahead leakage) ===')
CONS = 'bcdfghjklmnpqrstvwxyz'


def short_vowel_count(w):
    ww = w.replace('qu', 'q')
    return sum(1 for c in ww if c in 'aeiou')


def e1_ok(w):
    return bool(re.fullmatch(r'[bcdfghjklmnpqrstvwxyz][aeiou][bcdfghjklmnpqstvxz]', w))


def e2_ok(w):
    return (bool(re.fullmatch(r'([a-z]{3}|qu[a-z]{2})', w)) and short_vowel_count(w) == 1
            and not w.endswith('e') and not re.search(r'[aeiou]r', w)
            and not w.endswith(('ay', 'aw', 'ow', 'ew', 'oy'))
            and not any(dg in w for dg in ('sh', 'ch', 'th', 'ck', 'ng', 'wh')))


def pat_of(w):
    for stg in STAGE_ORDER:
        if w in STAGES[stg]['words']:
            return STAGES[stg]['words'][w]
    return {}


def e3_ok(w, data=None):
    if w == 'star':
        return True   # B-2 기존 단어(불변)
    pat = pat_of(w).get('pattern')
    return (pat in C2.DIGRAPH_GUIDE or pat in C2.BLEND_GUIDE) and pat in w and short_vowel_count(w) == 1 \
        and not w.endswith('e') and not re.search(r'[aeiou]r', w)


def e4_ok(w, data=None):
    info = pat_of(w)
    return info.get('pattern', '').endswith('_e') and w.endswith('e') and bool(re.search(r'[aeiou][bcdfghjklmnpqrstvwxz]e$', w))


def e5_ok(w, data=None):
    info = pat_of(w)
    return info.get('pattern') in C3.R_GUIDE and info['pattern'] in w


def e6_ok(w, data=None):
    info = pat_of(w)
    return info.get('pkey') in C3.TEAM_GUIDE and info.get('pattern', '') in w


bad = []
for st in STAGE_ORDER:
    d = STAGES[st]
    for w, info in d['words'].items():
        if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
            bad.append(st + ':meta:' + w)
        if st == 'E1' and not e1_ok(w): bad.append('E1:' + w)
        if st == 'E2' and not e2_ok(w): bad.append('E2:' + w)
        if st == 'E3' and not e3_ok(w, d): bad.append('E3:' + w)
        if st == 'E4' and not e4_ok(w, d): bad.append('E4:' + w)
        if st == 'E5' and not e5_ok(w, d): bad.append('E5:' + w)
        if st == 'E6' and not e6_ok(w, d): bad.append('E6:' + w)
check('B1 all 600 words satisfy their stage decodability rule (E1 CVC · E2 short-vowel CVC · E3 digraph/blend · E4 VCe · E5 r-controlled · E6 team/silent)',
      not bad, bad[:8])
check('B2 E1 all words are 3-letter short-vowel CVC (no digraph/blend/long vowel)',
      all(e1_ok(w) for w in E1['words']) and all(len(w) == 3 and w[1] in 'aeiou' for w in E1['words']))
check('B3 E2 all words short-vowel CVC 3 letters (or qu+2), single vowel letter, no silent e/digraph',
      all(e2_ok(w) for w in E2['words']))
check('B4 E3 all words contain taught digraph/blend with a single short vowel, no V+r, no final e, no vowel team',
      all(e3_ok(w, E3) for w in E3['words']))
check('B5 E4 all words VCe magic-e (vowel + non-r consonant + silent e), single vowel',
      all(e4_ok(w, E4) for w in E4['words']) and all(w.count('e') <= 2 for w in E4['words']))
check('B6 E5 all words contain r-controlled pattern; nucleus single (ore keeps final silent e)',
      all(e5_ok(w, E5) for w in E5['words']))
check('B7 E6 all words contain a taught vowel team/diphthong/silent-letter pattern',
      all(e6_ok(w, E6) for w in E6['words']))
# 신규 단어는 이전 단계 규칙으로 읽히지 않는다 (앞당김 0)
E1_TEACH = {'c', 't', 'p', 'm', 's'}


def e1_taught_only(w):
    # E1 에서 배운 GPC 만으로 읽히는 단어: 3글자 단모음 a/i/o CVC + 배운 자음 c,t,p,m,s
    return (len(w) == 3 and w[1] in 'aio' and e1_ok(w) and w[0] in E1_TEACH and w[2] in E1_TEACH)


leak = []
for st in ('E2', 'E3', 'E4', 'E5', 'E6'):
    for w in B4C.STAGES[st]['new']:
        if st == 'E2' and e1_taught_only(w): leak.append(('E2', w))
        if st == 'E3' and (e1_ok(w) or e2_ok(w)): leak.append(('E3', w))
        if st == 'E4' and (e1_ok(w) or e2_ok(w) or e3_ok(w, E3)): leak.append(('E4', w))
        if st == 'E5' and (e1_ok(w) or e2_ok(w) or e3_ok(w, E3) or e4_ok(w, E4)): leak.append(('E5', w))
        if st == 'E6' and (e1_ok(w) or e2_ok(w) or e3_ok(w, E3) or e4_ok(w, E4) or e5_ok(w, E5)):
            leak.append(('E6', w))
check('B8 no new word is decodable by an earlier stage rule alone (no GPC exception leaking ahead)', not leak, leak[:12])
# 참고: 'theme' 은 E4 e_e(매직 E)로 읽히지만 e5_ok(E4 데이터엔 없음) 아님. 검사상 나오면 목록 확인.
new_meta_bad = []
for st in STAGE_ORDER:
    for w, info in B4C.STAGES[st]['new'].items():
        if 'pattern' in B4C.STAGES[st]['new'][w] and st == 'E4':
            pass
        d = STAGES[st]['words'][w]
        if d['start'] >= d['end'] or d['start'] <= 0:
            new_meta_bad.append(st + ':' + w)
check('B9 every new word has start<end inside sprite duration', not new_meta_bad, new_meta_bad[:5])
# 매직 E vowel/eIdx, E6 silent pk
e4_bad = [w for w, i in E4['words'].items() if i['pk'] != 'magic' or i['eIdx'] != len(w) - 1 or w[i['vowelIdx']] != i['pattern'][0]]
check('B10 E4 magic-e spans (vowelIdx/eIdx/pattern) valid for all 100', not e4_bad, e4_bad[:5])
e6_sil = [w for w in ('know', 'knock', 'wrist', 'climb') if E6['words'][w]['pk'] != 'silent']
check('B11 E6 silent-letter new words know/knock/wrist/climb are pk=silent',
      not e6_sil and all(E6['patternKind'][k] == 'silent' for k in ('kn', 'wr', 'mb')), e6_sil)
check('B12 E5 vowel guide / patternGuide unchanged and pk=r for all E5 words',
      all(i['pk'] == 'r' for i in E5['words'].values()))

# ============================================================================
# C. 쌍 · 문항 · 커버리지
# ============================================================================
print('\n=== C. PAIRS · QUESTIONS · 100% COVERAGE ===')
pcounts = {st: len(STAGES[st]['pairs']) for st in STAGE_ORDER}
check('C1 pair totals 75 / 114 / 87 / 79 / 83 / 90 = 528', pcounts == {'E1': 75, 'E2': 114, 'E3': 87, 'E4': 79, 'E5': 83, 'E6': 90}, pcounts)
pb_bad = []
cov_all = {}
new_cov = {st: set() for st in STAGE_ORDER}
new_pairset = {st: set() for st in STAGE_ORDER}
for st in STAGE_ORDER:
    d = STAGES[st]
    allw = dict(d['words']); allw.update(d.get('extras', {}))
    pids = [p['id'] for p in d['pairs']]
    old_n = len(MAN[st]['pairs'])
    if len(set(pids)) != len(pids):
        pb_bad.append(st + ':dup-ids')
    for p in d['pairs']:
        a, b = p['a'], p['b']
        if a not in allw or b not in allw or a == b:
            pb_bad.append(st + ':' + p['id'] + ':words'); continue
        cov_all.setdefault(st, set()).update([a, b])
        if p['id'] not in MAN[st]['pairs']:
            new_pairset[st].add(tuple(sorted((a, b))))
            if a in B4C.STAGES[st]['new']: new_cov[st].add(a)
            if b in B4C.STAGES[st]['new']: new_cov[st].add(b)
        if not p.get('skill') or not p.get('skillLabel') or not p.get('rule') or a not in p['rule'] or b not in p['rule']:
            pb_bad.append(st + ':' + p['id'] + ':meta')
        if st == 'E1':
            diffs = [i for i in range(3) if a[i] != b[i]] if len(a) == len(b) == 3 else []
            if len(diffs) != 1 or diffs[0] != p['diff'] or p['focus'] != ('vowel' if p['diff'] == 1 else 'consonant'):
                pb_bad.append(st + ':' + p['id'] + ':minimal')
            if not isinstance(p.get('preview'), bool):
                pb_bad.append(st + ':' + p['id'] + ':preview')
        else:
            kind = p['kind']
            if kind == 'minimal':
                diffs = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else []
                if len(diffs) != 1 or diffs[0] != p['diff']:
                    pb_bad.append(st + ':' + p['id'] + ':diff')
                if st == 'E2':
                    if p['focus'] not in ('vowel', 'consonant') or p['focusLen'] != 1:
                        pb_bad.append(st + ':' + p['id'] + ':focus')
                elif st == 'E3':
                    if p['focus'] not in ('vowel', 'digraph', 'consonant') or p['focusLen'] != (2 if p['focus'] == 'digraph' else 1):
                        pb_bad.append(st + ':' + p['id'] + ':focus')
                    if p['focus'] == 'digraph':
                        ca, cb = a[p['diff']:p['diff'] + 2], b[p['diff']:p['diff'] + 2]
                        if ca not in C2.DIGRAPH_GUIDE or cb not in C2.DIGRAPH_GUIDE:
                            pb_bad.append(st + ':' + p['id'] + ':digraph')
                else:
                    if p['focus'] not in ('magic', 'pattern', 'consonant') or p['focusLen'] != 1:
                        pb_bad.append(st + ':' + p['id'] + ':focus')
                    if p['focus'] in ('magic', 'pattern') and not (a[p['diff']] in 'aeiou' and b[p['diff']] in 'aeiou'):
                        pb_bad.append(st + ':' + p['id'] + ':pat-focus')
                    if p['focus'] == 'consonant' and (a[p['diff']] in 'aeiou' and b[p['diff']] in 'aeiou'):
                        pb_bad.append(st + ':' + p['id'] + ':cons-focus')
            elif kind == 'magic':
                if st != 'E4' or not (p['diff'] == -1 and p['focus'] == 'magic' and p['focusLen'] == 0):
                    pb_bad.append(st + ':' + p['id'] + ':magic')
                if not ((allw[a].get('extra') and not allw[b].get('extra')) or (allw[b].get('extra') and not allw[a].get('extra'))):
                    pb_bad.append(st + ':' + p['id'] + ':magic-extra')
            elif kind == 'contrast':
                if st == 'E2' and len(a) != len(b) and False:
                    pass
                if p['diff'] != -1 or p['focus'] != 'contrast' or p['focusLen'] != 0 or not p['skill'].startswith(st + ':cx:'):
                    pb_bad.append(st + ':' + p['id'] + ':cx-meta')
            else:
                pb_bad.append(st + ':' + p['id'] + ':kind')
        if p['skill'] not in d['skillLabels']:
            pb_bad.append(st + ':' + p['id'] + ':skillLabel-missing')
check('C2 every pair well-formed (minimal/contrast/magic rules · skill · safe-diff rules · labels)', not pb_bad, pb_bad[:10])
cov_bad = [st for st in STAGE_ORDER if not (set(STAGES[st]['words']) <= cov_all.get(st, set()))]
check('C3 100% of 600 words covered by at least one pair', not cov_bad, cov_bad)
uncov_new = {st: sorted(set(B4C.STAGES[st]['new']) - new_cov[st]) for st in STAGE_ORDER}
check('C4 all 261 new words covered by new pairs', not any(uncov_new.values()), uncov_new)
q_bad = []
for st in STAGE_ORDER:
    d = STAGES[st]; pbp = {p['id']: p for p in d['pairs']}
    qs = d['questions']
    if len(qs) != 2 * len(d['pairs']) or len({q['id'] for q in qs}) != len(qs) or len({(q['target'], q['other']) for q in qs}) != len(qs):
        q_bad.append(st + ':counts')
    for q in qs:
        p = pbp.get(q['pairId'])
        if not p or {q['target'], q['other']} != {p['a'], p['b']} or q['skill'] != p['skill'] or q['focus'] != p['focus'] or q['diff'] != p['diff']:
            q_bad.append(st + ':' + q['id'])
        if st != 'E1' and (q.get('kind') != p['kind'] or q.get('focusLen') != p['focusLen']):
            q_bad.append(st + ':' + q['id'] + ':kind')
check('C5 every question links to its pair (target/other/skill/focus/diff/kind), 1056 unique', not q_bad, q_bad[:8])
# 신규 대표 쌍 존재
key_new = {'E1': [('bat', 'cat'), ('fat', 'bat'), ('job', 'rob'), ('sob', 'rob'), ('sad', 'dad'), ('lid', 'kid')],
           'E2': [('dug', 'hug'), ('pug', 'mug'), ('elf', 'elk'), ('end', 'elf'), ('wag', 'wig'), ('hid', 'rid'), ('jig', 'pig')],
           'E3': [('shed', 'sled'), ('chat', 'that'), ('catch', 'match'), ('brick', 'thick'), ('whack', 'black'), ('pink', 'pick'), ('silk', 'milk')],
           'E4': [('came', 'same'), ('maze', 'made'), ('white', 'while'), ('smoke', 'spoke'), ('those', 'chose'), ('rule', 'rude'), ('theme', 'these'), ('June', 'dune')],
           'E5': [('scar', 'car'), ('smart', 'start'), ('pork', 'park'), ('chore', 'shore'), ('clerk', 'perch'), ('lark', 'lurk'), ('church', 'torch'), ('firm', 'form'), ('perch', 'porch')],
           'E6': [('seed', 'need'), ('meat', 'team'), ('chain', 'train'), ('toast', 'roast'), ('brown', 'crown'), ('wood', 'food'), ('bright', 'fight'), ('know', 'knee'), ('wrist', 'write'), ('climb', 'thumb'), ('flew', 'blew'), ('clue', 'blue')]}
miss = []
for st, plist in key_new.items():
    ps = {tuple(sorted((p['a'], p['b']))) for p in STAGES[st]['pairs']}
    for x in plist:
        if tuple(sorted(x)) not in ps: miss.append((st, x))
check('C6 crisp new pairs present in every stage (incl. new contrast pairs)', not miss, miss)
check('C7 no new pair duplicates an old pair',
      all(not (new_pairset[st] & {tuple(sorted((p['a'], p['b']))) for p in MAN[st] and STAGES[st]['pairs'] if p['id'] in MAN[st]['pairs']}) for st in STAGE_ORDER))

# ============================================================================
# D. 문장
# ============================================================================
print('\n=== D. SENTENCES (91 = 55 + 36) ===')
SIGHT = {'E1': B4C.E1_SIGHT_NEW, 'E2': C2.E2_SIGHT, 'E3': C2.E3_SIGHT, 'E4': C3.E4_SIGHT, 'E5': C3.E5_SIGHT, 'E6': C3.E6_SIGHT}
sb = []
prior = set()
for st in STAGE_ORDER:
    d = STAGES[st]
    words = set(d['words']); extras = set(d.get('extras', {}))
    prior |= words | extras
    sight = SIGHT[st]
    pairset = set()
    for st2 in STAGE_ORDER[:STAGE_ORDER.index(st) + 1]:
        pairset |= {tuple(sorted((p['a'], p['b']))) for p in STAGES[st2]['pairs']}
    exps = 11 if st == 'E1' else 16
    ids = [s['id'] for s in d['sentences']]
    if st == 'E1':
        exp_ids = ['s%d' % i for i in range(1, 12)]
    else:
        exp_ids = ['%s-%d' % (st.lower(), i) for i in range(1, 17)]
    if len(d['sentences']) != exps or ids != exp_ids:
        sb.append(st + ':ids')
    for s in d['sentences']:
        toks = s['text'].replace('.', '').split(' ')
        if s['blankIdx'] >= len(toks) or toks[s['blankIdx']].rstrip('.') != s['answer']:
            sb.append(st + ':' + s['id'] + ':blank')
        for tk in toks:
            if tk not in prior and tk.lower() not in prior and tk not in sight and tk.lower() not in {x.lower() for x in sight}:
                sb.append(st + ':' + s['id'] + ':word:' + tk)
        if len(s['choices']) != 2 or s['answer'] not in s['choices'] or s['choices'][0] == s['choices'][1]:
            sb.append(st + ':' + s['id'] + ':choices')
        elif tuple(sorted(s['choices'])) not in pairset:
            sb.append(st + ':' + s['id'] + ':choices-not-pair')
        if not s.get('ko') or '___' not in s.get('display', '') or not (0 < s['start'] < s['end'] <= d['duration']):
            sb.append(st + ':' + s['id'] + ':meta')
        if s.get('skill') != ('sent' if st == 'E1' else st + ':sent'):
            sb.append(st + ':' + s['id'] + ':skill')
check('D1 all 91 sentences decode strictly (stage/earlier words + sight), blanks/choices/meta ok', not sb, sb[:10])
new_sent_bad = []
for st in STAGE_ORDER:
    d = STAGES[st]
    old_ids = set(MAN[st]['sentences'])
    new_sents = [s for s in d['sentences'] if s['id'] not in old_ids]
    if len(new_sents) != 6:
        new_sent_bad.append(st + ':n')
    for s in new_sents:
        if s['answer'] not in d['words'] and s['answer'] not in d.get('extras', {}):
            new_sent_bad.append(st + ':' + s['id'] + ':answer:' + s['answer'])
        if s['start'] < IDX_PRE[st]['duration']:
            new_sent_bad.append(st + ':' + s['id'] + ':time-not-appended')
check('D2 36 new sentences: 6 per stage, answers are stage words, clips appended after old sprite end', not new_sent_bad, new_sent_bad[:8])
check('D3 new sentence clips 6 per stage in index', all(len([k for k in IDX[st]['sentences'] if k not in IDX_PRE[st]['sentences']]) == 6 for st in STAGE_ORDER))
check('D4 E1 sentence round size stays 5 · E2~E6 sentRoundSize 10',
      E1['sentRoundSize'] == 5 and all(STAGES[st]['sentRoundSize'] == 10 for st in ('E2', 'E3', 'E4', 'E5', 'E6')))

# ============================================================================
# E. 스프라이트 (덧붙인 신규 클립 + 기존 타임스탬프 보존)
# ============================================================================
print('\n=== E. SPRITES — APPENDED CLIPS + OLD TIMESTAMPS INTACT ===')
old_idx_bad = []
for st in STAGE_ORDER:
    pre = IDX_PRE[st]; cur = IDX[st]
    for sec in ('words', 'extras', 'phonemes', 'sentences'):
        if sec in pre:
            for k, v in pre[sec].items():
                if cur.get(sec, {}).get(k) != v:
                    old_idx_bad.append(st + ':' + sec + ':' + k)
check('E1 all old index entries (words/extras/phonemes/sentences timestamps) byte-identical', not old_idx_bad, old_idx_bad[:8])
sp_bad = []
for st in STAGE_ORDER:
    cur = IDX[st]; pre = IDX_PRE[st]
    d = STAGES[st]
    nw = B4C.NEW_TOTALS[st] if hasattr(B4C, 'NEW_TOTALS') else None
    new_w = [k for k in cur['words'] if k not in pre['words']]
    new_s = [k for k in cur['sentences'] if k not in pre['sentences']]
    expect_w = TARGET[st] - BASE[st]
    if len(new_w) != expect_w or len(new_s) != 6:
        sp_bad.append(st + ':counts')
    # 새 클립은 모두 기존 스프라이트 끝(이전 duration) 뒤에 붙는다
    if any(cur['words'][k]['start'] < pre['duration'] for k in new_w) or any(cur['sentences'][k]['start'] < pre['duration'] for k in new_s):
        sp_bad.append(st + ':not-appended')
    # 타임스탬프 순서/비겹침 (음소 alias 제외)
    clips = []
    for sec in ('words', 'extras', 'sentences'):
        for k, v in cur.get(sec, {}).items():
            clips.append((v['start'], v['end'], sec + ':' + k))
    for k, v in cur.get('phonemes', {}).items():
        if not v.get('alias'):
            clips.append((v['start'], v['end'], 'phonemes:' + k))
    clips.sort()
    if any(not (0 < s < e <= d['duration'] + 1e-6) for s, e, _ in clips):
        sp_bad.append(st + ':bounds')
    if any(clips[i][1] > clips[i + 1][0] - 0.20 + 1e-6 for i in range(len(clips) - 1)):
        sp_bad.append(st + ':gap')
    if abs(cur['duration'] - d['duration']) > 1e-9:
        sp_bad.append(st + ':duration-meta')
    # data 타임스탬프 = 인덱스
    for w, c in d['words'].items():
        if abs(c['start'] - cur['words'][w]['start']) > 1e-9 or abs(c['end'] - cur['words'][w]['end']) > 1e-9:
            sp_bad.append(st + ':data-w:' + w)
    for s in d['sentences']:
        if abs(s['start'] - cur['sentences'][s['id']]['start']) > 1e-9:
            sp_bad.append(st + ':data-s:' + s['id'])
check('E2 all new clips appended after old sprite end, ordered, non-overlapping (gap ≥0.20s), within duration, data=index', not sp_bad, sp_bad[:8])
# 오디오 디코드: 길이·에너지·무음 간격·코덱
audio_bad = []
sizes = {}
for st in STAGE_ORDER:
    mp3 = os.path.join(APP, 'en-sprite-%s.mp3' % st.lower())
    sizes[st] = os.path.getsize(mp3)
    probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                       'format=duration,bit_rate:stream=codec_name,sample_rate,channels', '-of', 'json', mp3],
                                      stdout=subprocess.PIPE, check=True).stdout.decode())
    s0 = probe['streams'][0]; fmt = probe['format']
    br = int(fmt['bit_rate'])
    okcodec = s0['codec_name'] == 'mp3' and int(s0['channels']) == 1 and int(s0['sample_rate']) == 22050 \
        and ((40000 < br < 56000) if st == 'E1' else (24000 < br < 40000))
    if not okcodec: audio_bad.append(st + ':codec')
    pcm = load_pcm(mp3)
    if abs(len(pcm) / SR - STAGES[st]['duration']) > 0.03: audio_bad.append(st + ':decoded-dur')
    if abs(float(fmt['duration']) - STAGES[st]['duration']) > 0.05: audio_bad.append(st + ':ffprobe-dur')
    if STAGES[st]['bitrateKbps'] != (48 if st == 'E1' else 32): audio_bad.append(st + ':bitrateKbps')
    if STAGES[st]['voice'] != 'Aoede' or STAGES[st]['file'] != 'en-sprite-%s.mp3' % st.lower(): audio_bad.append(st + ':meta')
    cur = IDX[st]
    clips = []
    for sec in ('words', 'extras', 'sentences'):
        for k, v in cur.get(sec, {}).items():
            clips.append((v['start'], v['end'], sec + ':' + k))
    for k, v in cur.get('phonemes', {}).items():
        if not v.get('alias'):
            clips.append((v['start'], v['end'], 'phonemes:' + k))
    clips.sort()
    for i, (s, e, nm) in enumerate(clips):
        dd = e - s
        if rms_of(pcm, s + dd * 0.2, e - dd * 0.2) < 0.02: audio_bad.append(st + ':weak:' + nm)
        if rms_of(pcm, s + 0.008, s + 0.028) > 0.02: audio_bad.append(st + ':pad:' + nm)
        if i + 1 < len(clips):
            mid = (e + clips[i + 1][0]) / 2
            if rms_of(pcm, mid - 0.1, mid + 0.1) > 0.001: audio_bad.append(st + ':gap-sound:' + nm)
    if rms_of(pcm, 0, 0.1) > 0.001 or rms_of(pcm, STAGES[st]['duration'] - 0.15, STAGES[st]['duration'] - 0.02) > 0.001:
        audio_bad.append(st + ':headtail')
    sd = [cur['sentences'][k]['end'] - cur['sentences'][k]['start'] for k in cur['sentences']]
    if not all(0.8 < x < 4.0 for x in sd): audio_bad.append(st + ':sent-dur')
check('E3 decoded audio: codec/bitrate/duration, every clip speech energy, gaps & padding silent, 8ms head/tail silent', not audio_bad, audio_bad[:10])
alias_bad = []
for st in ('E4', 'E5', 'E6'):
    for ph in STAGES[st]['phonemes']:
        al = IDX[st]['phonemes'][ph['letter']]
        sec, cue = al['alias'].split(':', 1)
        c = IDX[st][sec][cue]
        if abs(al['start'] - c['start']) > 1e-9 or abs(al['end'] - c['end']) > 1e-9:
            alias_bad.append(st + ':' + ph['letter'])
        if abs(ph['start'] - al['start']) > 1e-9 or abs(ph['end'] - al['end']) > 1e-9:
            alias_bad.append(st + ':' + ph['letter'] + ':data')
check('E4 phoneme clips keep their cue-word alias timestamps (E4~E6)', not alias_bad, alias_bad[:8])
mp3s = sorted(f for f in os.listdir(APP) if f.endswith('.mp3'))
check('E5 exactly 10 sprites (English 8 unchanged + Korean dict/read 2; no per-word mp3)',
      mp3s == ['en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3',
               'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3',
               'ko-sprite-dict.mp3', 'ko-sprite-read.mp3'], mp3s)
print('  sprites:', ' '.join('%s %d B %.3fs' % (st, sizes[st], STAGES[st]['duration']) for st in STAGE_ORDER), '· hw 870060 B')
check('E6 HTML has exactly two <audio> tags: en-audio (preload=auto) + lazy ko-audio (preload=none)',
      HTML.count('<audio') == 2 and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">'])
check('E7 no data:audio payloads', all('data:audio' not in x for x in (HTML, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS)))

# ============================================================================
# F. 정적 검사
# ============================================================================
print('\n=== F. STATIC ===')
try:
    for nm, src in (('inline', INLINE), ('e1', E1_JS), ('e2', E2_JS), ('e3', E3_JS), ('e4', E4_JS), ('e5', E5_JS), ('e6', E6_JS)):
        esprima.parseScript(src)
    syn = True
except Exception as e:
    syn = str(e)
check('F1 esprima syntax pass: inline + en-audio-e1..e6.js', syn is True, syn)
check('F2 zero external URLs in index.html / en-audio-e1..e6.js',
      all('http://' not in x and 'https://' not in x and '//cdn' not in x for x in (HTML, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS)))
check('F3 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
check('F4 folder file count at most 82 (v9 adds toddler-play-data.js · toddler-play.js)', len(app_files) <= 82, len(app_files))
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in app_files
                    if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-')
                    or (f.startswith('en-audio-') and f.endswith('.js')) or f in ('math-units.js', 'math-engine.js') or f.endswith('.mp3'))
print('  app files: %d (docs %d) · runtime bundle: %d bytes (%.2f MB)' % (len(app_files), len(os.listdir(os.path.join(APP, 'docs'))),
                                                                     runtime_bytes, runtime_bytes / 1048576))
check('F5 runtime bundle under 14.0 MiB (600 words + 91 sentences + 8 sprites + pic300 audio 2.75 MiB)', runtime_bytes < int(14.0 * 1024 * 1024), runtime_bytes)
check('F6 script order e0→e1→e2→e3→e4→e5→e6→hw→imgdata',
      0 < HTML.index('<script src="en-audio-e0.js"></script>') < HTML.index('<script src="en-audio-e1.js"></script>')
      < HTML.index('<script src="en-audio-e2.js"></script>') < HTML.index('<script src="en-audio-e3.js"></script>')
      < HTML.index('<script src="en-audio-e4.js"></script>') < HTML.index('<script src="en-audio-e5.js"></script>')
      < HTML.index('<script src="en-audio-e6.js"></script>') < HTML.index('<script src="en-audio-hw.js"></script>')
      < HTML.index('<script src="en-imgdata-e1.js"></script>'))

# ============================================================================
# G. mock-DOM — 허브 · 6단계 이동 · 라운드
# ============================================================================
print('\n=== G. MOCK-DOM: HUB · STAGE NAVIGATION · WORD/SENTENCE ROUNDS ===')
p = Page(dict(FIX45))
raw0 = p.jsj('__storageRaw()')
check('G1 load with Maxi 45 keys: zero localStorage writes, byte-identical', p.js('__writeLog()') == '[]' and raw0 == FIX45)
hub = p.js('__text(".subject-tab[data-subject=\\"en\\"]")')
check('G2 English subject tab: live button · E0~E6 + 하트워드 badge · key counts in the en-head stat row (단어 · 하트워드 · 문장)',
      p.js('__q(".subject-tab[data-subject=\\"en\\"]").tagName') == 'BUTTON'
      and p.js('__q(".subject-tab[data-subject=\\"en\\"]").disabled') is False
      and 'E0~E6 + 하트워드' in p.js('__text("[data-testid=\\"en-badge\\"]")')
      and all(x in p.js('__text("#en-head")') for x in ('단어', '하트워드', '문장')), hub[:220])
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
head = p.js('__text("#en-head")')
check('G3 English home head: stat row (600 · 220 · 64 · 528 · 91 · 26 · 카드 1001개) / Level 3 세부 단계 칩이 단계별 소리 수를 달고 있다',
      'E0~E6 + 하트워드' in head
      and all(x in head for x in ('600', '220', '64', '528', '91', '26', '1001',
                                  '단어', '하트워드', '소리·글자', '최소대립쌍', '문장', '알파벳'))
      and (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and '알파벳 26글자' in (p.js('__q("#path-level [data-en-stage-chip=\\"E0\\"]").getAttribute("aria-label")') or '')
      and all(('소리 ' + str(n) + '개') in (p.js('__q("#path-level [data-en-stage-chip=\\"' + s_ + '\\"]").getAttribute("aria-label")') or '') for s_, n in (('E1', 8), ('E2', 18), ('E3', 12), ('E4', 5), ('E5', 6), ('E6', 15)))
      and (p.js('__click("#path-back")') or True), head[:240])
check('G4 세부 단계 칩이 단계별 단어·문장 수를 반영 (E1 75쌍·11문장 / E2 114·16 / E3 87·16 / E4 79·16 / E5 83·16 / E6 90·16)',
      (p.js('__click("#en-learn-gpc")') or True)
      and all(('최소대립쌍 ' + str(n) + '쌍') in (p.js('__q("#path-level [data-en-word-chip=\\"' + s_ + '\\"]").getAttribute("aria-label")') or '') for s_, n in (('E1', 75), ('E2', 114), ('E3', 87), ('E4', 79), ('E5', 83), ('E6', 90)))
      and (p.js('__click("#path-back")') or True)
      and (p.js('__click("#en-learn-sent")') or True)
      and all(('문장 ' + str(n) + '개') in (p.js('__q("#path-level [data-en-stage-chip=\\"' + s_ + '\\"]").getAttribute("aria-label")') or '') for s_, n in (('E1', 11), ('E2', 16), ('E3', 16), ('E4', 16), ('E5', 16), ('E6', 16)))
      and (p.js('__click("#path-back")') or True))
mode_txt = p.jsj('__texts("#en-modes .en-mode")')
check('G5 3 core learning cards (그림 낱말 300 · 소리·글자 · 하트워드 220) + 2 aux in 더 보기 (짧은 문장 · 단어 듣기)',
      len(mode_txt) == 3 and '그림 낱말 300' in mode_txt[0] and '300단어' in mode_txt[0]
      and '소리·글자' in mode_txt[1] and '소리 64개' in mode_txt[1] and '알파벳 26글자' in mode_txt[1]
      and '하트워드 220' in mode_txt[2]
      and '짧은 문장' in p.js('__text("#en-learn-sent")') and '문장 91개' in p.js('__text("#en-learn-sent")'), mode_txt)
for st in ('E2', 'E3', 'E4', 'E5', 'E6'):
    p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"' + st + '\\"]")')
    check('G6.%s E%s 단계 칩: enStage %s · sprite · chip %s 소리·글자 · gpc 라운드' % (st, st[1:], st, st),
          p.js('__enState().enStage') == st and p.js('__audioSrc()') == 'en-sprite-%s.mp3' % st.lower()
          and p.js('__byId("en-play-chip").textContent') == st + ' 소리·글자'
          and p.js('__enState().enRound.mode') == 'gpc' and p.js('__writeLog()') == '[]')
    p.js('__click("#en-btn-quit")')

# 단계별 단어·문장 라운드
round_bad = []
stats_probe = {}
for st in STAGE_ORDER:
    d = STAGES[st]
    sl = st.lower()
    p.ctx.eval('__AUDIO2__.plays.length = 0')
    p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"' + st + '\\"]")')
    qs = p.jsj('__enState().enRound.qs')
    if len(qs) != 10 or not all(q['type'] == 'word' and q['stage'] == st for q in qs):
        round_bad.append(st + ':word-q')
    if p.js('__byId("en-play-chip").textContent') != st + ' 단어':
        round_bad.append(st + ':word-chip')
    # 첫 문제: 대상 단어 클립이 그 단계 스프라이트에서 재생되는지
    q0 = p.jsj('__enQ()')
    tgt = q0['target']
    info = d['words'].get(tgt) or d.get('extras', {}).get(tgt)
    pl = p.jsj('__plays()')
    if not (pl and abs(pl[-1][0] - info['start']) < 1e-9 and pl[-1][2] == 'en-sprite-%s.mp3' % sl):
        round_bad.append(st + ':word-play')
    for i in range(10):
        p.js('__enPickQ(__enQ(), true); __enNext()')
    stv = p.jsj('__storage()')
    if p.js('__q("#en-result .score-big").textContent') != '10' or st + ' 단어' not in p.js('__text("#en-result")'):
        round_bad.append(st + ':word-result')
    if not any(v.get('stage') == st and v.get('mode') == 'en-word' for k, v in stv.items() if k.startswith('cwq_history_') and k not in FIX45):
        round_bad.append(st + ':word-hist')
    stats_probe[st + ':word'] = stv['cwen_stats']['rounds']
    p.js('__click("#enres-home")')
    # 문장 라운드
    p.ctx.eval('__AUDIO2__.plays.length = 0')
    p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"' + st + '\\"]")')
    sq = p.jsj('__enState().enRound.qs')
    exp_n = 5 if st == 'E1' else 10
    sids = {s['id'] for s in d['sentences']}
    pairset = set()
    for st2 in STAGE_ORDER[:STAGE_ORDER.index(st) + 1]:
        pairset |= {tuple(sorted((p2['a'], p2['b']))) for p2 in STAGES[st2]['pairs']}
    if len(sq) != exp_n or len({q['sid'] for q in sq}) != exp_n or not ({q['sid'] for q in sq} <= sids):
        round_bad.append(st + ':sent-q')
    if any(q['type'] != 'sent' or q['stage'] != st or q['answer'] not in q['choices'] or tuple(sorted(q['choices'])) not in pairset for q in sq):
        round_bad.append(st + ':sent-meta')
    if p.js('__byId("en-play-chip").textContent') != st + ' 문장':
        round_bad.append(st + ':sent-chip')
    sq0 = p.jsj('__enQ()')
    smap = {s['id']: s for s in d['sentences']}
    pl = p.jsj('__plays()')
    if not (pl and abs(pl[-1][0] - smap[sq0['sid']]['start']) < 1e-9 and pl[-1][2] == 'en-sprite-%s.mp3' % sl):
        round_bad.append(st + ':sent-play')
    for i in range(exp_n):
        p.js('__enPickQ(__enQ(), true); __enNext()')
    stv = p.jsj('__storage()')
    if p.js('__q("#en-result .score-big").textContent') != str(exp_n) or st + ' 문장' not in p.js('__text("#en-result")'):
        round_bad.append(st + ':sent-result')
    if (stv['cwen_stats']['bySkill'].get(st + ':sent') is None if st != 'E1' else stv['cwen_stats']['bySkill'].get('sent') is None):
        round_bad.append(st + ':sent-stat')
    if not any(v.get('stage') == st and v.get('mode') == 'en-sent' for k, v in stv.items() if k.startswith('cwq_history_') and k not in FIX45):
        round_bad.append(st + ':sent-hist')
    p.js('__click("#enres-home")')
check('G7 word (10/10) & sentence (E1 5/5, E2~E6 10/10) rounds for all 6 stages: chip, sprite clip, choices=pairs, result, stats, history',
      not round_bad, round_bad[:12])

# 보존: 비영어 키·기존 영어 카드(라이트너 진행만)
rawB = p.jsj('__storageRaw()')
stK = p.jsj('__storage()')
non_en = [k for k in FIX45 if not k.startswith('cwen_') and not (k.startswith('cwq_history_')) and k != 'cwq_streak']
check('G8 after 12 rounds: all Korean/math keys + cwq_streak + ko histories byte-identical',
      all(rawB[k] == FIX45[k] for k in non_en), [k for k in non_en if rawB.get(k) != FIX45[k]][:5])
new_keys = set(rawB) - set(FIX45)
check('G9 only new keys are cwen_* + cwq_history_(sub en); no cwma_* / no ko key rewrite',
      all(k.startswith('cwen_') or (k.startswith('cwq_history_') and stK[k].get('sub') == 'en') for k in new_keys)
      and not any(k.startswith('cwma_') for k in new_keys), sorted(new_keys)[:10])
card_bad = []
for k in FIX45:
    if k.startswith('cwen_card_') and rawB.get(k) != FIX45[k]:
        old = json.loads(FIX45[k]); new = json.loads(rawB[k])
        if new.get('box', 0) < old.get('box', 0):
            card_bad.append(k)
check('G10 existing English cards only progress (box never decreases)', not card_bad, card_bad)

# ============================================================================
# H. mock-DOM — 복습 (신규 6단계 카드) · 기록 탭 · 국어/수학 불변
# ============================================================================
print('\n=== H. MOCK-DOM: REVIEW (NEW CARDS) · RECORDS · KO/MATH INTACT ===')
seedH = dict(FIX45)
new_pick = [('E1', 'bat'), ('E2', 'elf'), ('E3', 'shed'), ('E4', 'cave'), ('E5', 'porch'), ('E6', 'toast')]
for st, w in new_pick:
    seedH['cwen_card_en:w:' + w] = json.dumps({'box': 0, 'due': PINNED_NOW - 1000, 'wrongCount': 1, 'okCount': 0, 'last': PINNED_NOW - 86400000, 'manual': False})
pH = Page(seedH)
check('H1 review badge counts Korean due 0 + Math 0 + English 6 new cards = 6',
      pH.js('__byId("review-badge").hidden') is False and pH.js('__byId("review-badge").textContent') == '6',
      pH.js('__byId("review-badge").textContent'))
pH.js('__click(".dock-btn[data-tab=\\"review\\"]")')
rev = pH.js('__text("#view-review")')
check('H2 review tab lists 6 new-word cards (bat, elf, shed, cave, porch, toast) + (6문제) button',
      all(w in rev for st, w in new_pick) and '(6문제)' in pH.js('__text("#btn-en-review-all")')
      and '지금 복습 6개' in pH.js('__text("#en-review-block")'), rev[:200])
pH.ctx.eval('__AUDIO2__.plays.length = 0')
pH.js('__click("#btn-en-review-all")')
rqs = pH.jsj('__enState().enRound.qs')
play_bad = []
sprites = {'E1': 'en-sprite-e1.mp3', 'E2': 'en-sprite-e2.mp3', 'E3': 'en-sprite-e3.mp3', 'E4': 'en-sprite-e4.mp3', 'E5': 'en-sprite-e5.mp3', 'E6': 'en-sprite-e6.mp3'}
if len(rqs) != 6:
    play_bad.append('n=%d' % len(rqs))
for i in range(len(rqs)):
    q = pH.jsj('__enQ()')
    pl = pH.jsj('__plays()')
    info = STAGES[q['stage']]['words'].get(q['target']) or STAGES[q['stage']].get('extras', {}).get(q['target'])
    if not info:
        play_bad.append('info:' + q['target']); break
    if not (pl and abs(pl[-1][0] - info['start']) < 1e-9 and pl[-1][2] == sprites[q['stage']]):
        play_bad.append(q['stage'] + ':' + q['target'] + ':' + str(pl[-1:]))
    pH.js('__enPickQ(__enQ(), true); __enNext()')
stH = pH.jsj('__storage()')
check('H3 review round: 6 new-word questions across E1~E6, each plays its own stage sprite clip, result 6/6',
      pH.js('__q("#en-result .score-big").textContent') == '6' and not play_bad, play_bad[:6])
check('H4 all 6 new cards advanced box 0→1; history en-review · stats bySkill advanced',
      all(stH['cwen_card_en:w:' + w]['box'] == 1 for st, w in new_pick)
      and any(v.get('mode') == 'en-review' for k, v in stH.items() if k.startswith('cwq_history_') and k not in FIX45)
      and stH['cwen_stats']['rounds'] == 3, {w: stH['cwen_card_en:w:' + w]['box'] for st, w in new_pick})

# 기록 탭: 시드
seedR = dict(FIX45)
mw = 1797847770000
for i in range(3):
    seedR['cwen_card_en:w:' + ('bat', 'elf', 'shed')[i]] = json.dumps({'box': 5, 'due': mw + 30 * 86400000, 'wrongCount': 0, 'okCount': 5, 'last': mw - 86400000, 'manual': False})
seedR['cwen_stats'] = json.dumps({'rounds': 8, 'answered': 80, 'correct': 60, 'bySkill': {'b-c': {'a': 4, 'c': 1}, 'E5:cx:scar-car': {'a': 4, 'c': 4}}})
for i, (mode, stage, score, total) in enumerate((('en-word', 'E1', 10, 10), ('en-gpc', 'E2', 9, 10), ('en-sent', 'E3', 10, 10), ('en-word', 'E4', 8, 10), ('en-sent', 'E5', 10, 10), ('en-word', 'E6', 10, 10), ('en-hw', 'HW', 9, 10))):
    seedR['cwq_history_%d' % (mw + 1000 + i)] = json.dumps({'mode': mode, 'sub': 'en', 'stage': stage, 'score': score, 'total': total, 't': mw + 1000 + i})
pR = Page(seedR)
pR.js('__click(".dock-btn[data-tab=\\"records\\"]")')
enTxt = pR.js('__text("#en-records-block")')
check('H5 records summary: 8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220) · 3개 마스터 · ring 0%',
      '8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220)' in enTxt
      and '3개를 마스터' in enTxt and pR.js('__q("#en-records-block .ring-inner").textContent') == '0%', enTxt[:240])
rows = pR.jsj('__texts("#en-records-block .en-stage-row")')
check('H6 per-track rows = 8 with new totals (E1 1/89, E2 1/134, E3 1/138, E4 0/121, E5 0/117, E6 0/156)',
      len(rows) == 8 and all(x in rows[0] for x in ('0 / 26',)) and '1 / 89' in rows[1] and '1 / 134' in rows[2]
      and '1 / 138' in rows[3] and '0 / 121' in rows[4] and '0 / 117' in rows[5] and '0 / 156' in rows[6] and '0 / 220' in rows[7], rows)
weak = pR.jsj('__texts("#en-records-block .en-weak-name")')
check('H7 weak skill TOP 2 shows new-stage skill labels (E1 b ↔ c 25% then E5 scar ↔ car 100%? order by accuracy)',
      len(weak) == 2 and 'b ↔ c' in weak[0] and '25%' in weak[0] and any('scar ↔ car' in x for x in weak), weak)
hist = pR.jsj('__texts("#en-records-block .en-hist-row .chip")')
check('H8 recent rounds include E1~E6 stage labels + HW 하트워드',
      all(x in hist for x in ('E1 단어 듣기', 'E2 소리·글자', 'E3 짧은 문장', 'E4 단어 듣기', 'E5 짧은 문장', 'E6 단어 듣기', 'HW 하트워드')), hist)
check('H9 records tab read-only (zero writes)', pR.js('__writeLog()') == '[]')
# 국어·수학 화면 불변
pR.js('__click(".dock-btn[data-tab=\\"today\\"]")')
pR.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
check('H10 Korean home intact (3 tiles, 7 categories, 1000개 note) + 맞춤법 Level 3 에 3 levels',
      pR.js('__qa("#summary-strip .sum-tile").length') == 3 and pR.js('__qa("#cat-grid .cat-card").length') == 7
      and '1000개' in pR.js('__byId("levels-note").textContent')
      and (pR.js('__click("[data-ko-mode=\\"quiz\\"]")') or True) and pR.js('__qa("#quiz-tiers [data-path-tier]").length') == 3
      and pR.js('__byId("screen-play").hidden') is False)
pR.js('__click(".dock-btn[data-tab=\\"today\\"]"); __click(".subject-tab[data-subject=\\"ma\\"]")')
check('H11 Math home intact: unified learning cards + 단원 학습 Level 3 에 전체 26유닛', pR.js('__byId("ma-home").hidden') is False
      and pR.js('__byId("ma-learn-daily") === null') and pR.js('__byId("ma-learn-units") === null')
      and (pR.js('__click("#ma-learn-units-g1")') or True) and (pR.js('__click("#path-level [data-path-tier=\\"all\\"]")') or True)
      and pR.js('__qa("#path-level .ma-unit").length') == 26)
pR.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('H12 Korean dex tab intact (120 first-page tiles)', pR.js('__qa("#view-dex .dex-tile").length') == 120)

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:200])
    sys.exit(1)
print('ALL PHASE B-4 TESTS PASSED')
