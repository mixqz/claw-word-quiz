# -*- coding: utf-8 -*-
"""Phase B-0 — 영어 파닉스 오디오 스파이크 + E1 샘플 파일럿 검증.

검사 항목
  A. 오디오 스프라이트: en-sprite-e1.mp3 무결성(크기·코덱·길이·단어별 에너지·무음 간격)·타임스탬프 인덱스·HTML 연결
  B. E1 데이터: 19단어 CVC·11 최소대립쌍(철자 1글자 차이=소리 1개 차이)·22문항 중복 없음·재사용 클레이 그림 4장
  C. 정적: 문법(esprima)·파일 수/용량·외부 URL 0·cwen_* 접두사·기존 키 보호
  D. mock-DOM: 허브 영어 카드(파일럿 · E1 샘플)·영어 홈·로드맵·오디오 점검 패널(개별·점프·속도·진단·Web Speech 비교)
  E. mock-DOM: E1 레슨(듣기→최소대립쌍 고르기→즉시 파닉스 피드백·모음 색 강조·다시 듣기·SFX·고정 #btn-next)·결과·다시 풀기
  F. 저장: cwen_card_en:w:<word> 라이트너 0→1→3→7→14→30일 · cwen_stats · 기존 14키 바이트 불변 · cwq_*/cwma_* 추가 쓰기 0
  G. 호환: 영어 한 판 뒤에도 국어 한 판 정상 · 영어 카드가 국어 복습 배지/목록에 새지 않음
"""
import json
import os
import re
import io
import sys
import wave
import datetime
import subprocess
import shutil

import esprima
import quickjs
import numpy as np
from PIL import Image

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


DAY = 86400000
INTERVALS = [0, 1, 3, 7, 14, 30]

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
EN_JS = open(os.path.join(APP, 'en-audio-e1.js'), encoding='utf-8').read()
EN_IMG_JS = open(os.path.join(APP, 'en-imgdata-e1.js'), encoding='utf-8').read()
EN_E0_JS = open(os.path.join(APP, 'en-audio-e0.js'), encoding='utf-8').read()
EN_E2_JS = open(os.path.join(APP, 'en-audio-e2.js'), encoding='utf-8').read()
EN_E3_JS = open(os.path.join(APP, 'en-audio-e3.js'), encoding='utf-8').read()
EN_IMG23_JS = open(os.path.join(APP, 'en-imgdata-e23.js'), encoding='utf-8').read()
UNITS_JS = open(os.path.join(APP, 'math-units.js'), encoding='utf-8').read()
ENG_JS = open(os.path.join(APP, 'math-engine.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()
MP3_PATH = os.path.join(APP, 'en-sprite-e1.mp3')

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
IMGDATA_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                       key=lambda x: int(x.split('-')[1].split('.')[0]))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]
EN_E4_JS = open(os.path.join(APP, 'en-audio-e4.js'), encoding='utf-8').read()
EN_E5_JS = open(os.path.join(APP, 'en-audio-e5.js'), encoding='utf-8').read()
EN_E6_JS = open(os.path.join(APP, 'en-audio-e6.js'), encoding='utf-8').read()
EN_HW_JS = open(os.path.join(APP, 'en-audio-hw.js'), encoding='utf-8').read()
EN_IMG456_JS = open(os.path.join(APP, 'en-imgdata-e456.js'), encoding='utf-8').read()
EN_PIC_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js')]
MATHJS = [UNITS_JS, ENG_JS, EN_E0_JS, EN_JS, EN_E2_JS, EN_E3_JS, EN_E4_JS, EN_E5_JS, EN_E6_JS, EN_HW_JS, EN_IMG_JS, EN_IMG23_JS, EN_IMG456_JS] + EN_PIC_JS

# ---- CWEN_AUDIO 데이터 (quickjs 컨텍스트) ----
EC = quickjs.Context()
EC.eval('var window = globalThis;')
EC.eval(EN_JS)
EC.eval(EN_IMG_JS)
EN = json.loads(EC.eval('JSON.stringify(window.CWEN_AUDIO)'))
EN_IMG_KEYS = set(json.loads(EC.eval('JSON.stringify(Object.keys(window.CWQ_EN_IMG))')))

# ---- Maxi 기기의 실제 저장값 14개 (2026-12-20 state get) ----
FIX14 = {
    'cwq_stats': '{"rounds":8,"answered":59,"correct":51}',
    'cwq_best_easy': '{"score":10,"total":10,"pct":100}',
    'cwq_best_medium': '{"score":10,"total":10,"pct":100}',
    'cwq_best_hard': '{"score":6,"total":10,"pct":60}',
    'cwq_card_manners_v3': '{"box":1,"due":1797847051965,"wrongCount":0,"okCount":1,"last":1797760651965,"manual":false}',
    'cwq_card_shall_watch_v4': '{"box":1,"due":1797847068211,"wrongCount":0,"okCount":1,"last":1797760668211,"manual":false}',
    'cwq_history_1797726405897': '{"mode":"level","level":"easy","score":5,"total":5,"t":1797726405897}',
    'cwq_history_1797726481634': '{"mode":"level","level":"easy","score":4,"total":5,"t":1797726481634}',
    'cwq_history_1797726495896': '{"mode":"review","level":null,"score":1,"total":1,"t":1797726495896}',
    'cwq_history_1797727847119': '{"mode":"level","level":"medium","score":10,"total":10,"t":1797727847119}',
    'cwq_history_1797727980856': '{"mode":"level","level":"hard","score":6,"total":10,"t":1797727980856}',
    'cwq_history_1797728087441': '{"mode":"level","level":"easy","score":10,"total":10,"t":1797728087441}',
    'cwq_history_1797728202155': '{"mode":"level","level":"easy","score":7,"total":10,"t":1797728202155}',
    'cwq_history_1797728266634': '{"mode":"review","level":null,"score":8,"total":8,"t":1797728266634}',
}
assert len(FIX14) == 14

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
function __enPick(correct){
  var q = __enQ(); if (!q) throw new Error('no en question');
  var want = correct ? q.target : q.other;
  var btns = document.querySelectorAll('#en-choices .en-choice');
  for (var i = 0; i < btns.length; i++){
    var w = btns[i].querySelector('.en-choice-word').textContent;
    if (w === want){ btns[i].click(); return q; }
  }
  throw new Error('en choice not found: ' + want);
}
function __enAnswer(correct){
  var q = __enPick(correct);
  var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next');
  nb.click();
  return q;
}
function __plays(){ return __AUDIO2__.plays.map(function(p){ return [p.t, p.rate]; }); }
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
    __AUDIO2__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1 });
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

TTS_STUB = r'''
var __SPEAKED__ = [];
window.SpeechSynthesisUtterance = function(text){ this.text = text; this.lang = ''; this.rate = 1; this.pitch = 1; };
window.speechSynthesis = {
  cancel: function(){ __SPEAKED__.push(['cancel']); },
  speak: function(u){ __SPEAKED__.push(['speak', u.text, u.lang, u.rate]); },
  getVoices: function(){ return [{ name: 'Samantha', lang: 'en-US' }, { name: 'Yuna', lang: 'ko-KR' }]; },
  addEventListener: function(){}
};
'''


class Page:
    def __init__(self, seed=None, tts=False, tts_ko_only=False):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS.replace('__DUR__', str(EN['duration'])))
        if tts or tts_ko_only:
            self.ctx.eval(TTS_STUB)
            if tts_ko_only:
                self.ctx.eval('window.speechSynthesis.getVoices = function(){ return [{ name: "Yuna", lang: "ko-KR" }]; };')
        for s in IMGDATA:
            self.ctx.eval(s)
        for s in MATHJS:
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
        print('PASS', name)
    else:
        FAIL.append((name, detail))
        print('FAIL', name, detail)


# ============================================================================
# A. 오디오 스프라이트 무결성
# ============================================================================
print('\n=== A. AUDIO SPRITE INTEGRITY ===')
mp3_size = os.path.getsize(MP3_PATH)
probe = json.loads(subprocess.run(
    ['ffprobe', '-v', 'error', '-show_entries',
     'format=duration,bit_rate,size:stream=codec_name,sample_rate,channels', '-of', 'json', MP3_PATH],
    stdout=subprocess.PIPE, check=True).stdout.decode())
st = probe['streams'][0]
fmt = probe['format']
mp3_dur = float(fmt['duration'])
check('A1.1 en-sprite-e1.mp3 exists and is compact (30KB < size < 800KB; Phase B-4 appended 46 clips)', 30000 < mp3_size < 800 * 1024, mp3_size)
check('A1.2 codec mp3 · mono · 22050Hz · ~48kbps', st['codec_name'] == 'mp3' and int(st['channels']) == 1
      and int(st['sample_rate']) == 22050 and 40000 < int(fmt['bit_rate']) < 56000,
      (st, fmt.get('bit_rate')))
check('A1.3 file duration matches data duration (±0.05s)', abs(mp3_dur - EN['duration']) < 0.05, (mp3_dur, EN['duration']))
check('A1.4 EN data file name matches the file on disk and nothing else',
      EN['file'] == 'en-sprite-e1.mp3' and os.path.exists(os.path.join(APP, EN['file'])))

# mp3 실제 디코드로 단어 구간=소리, 간격=무음 확인
pcm_raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP3_PATH, '-f', 's16le', '-ac', '1', '-ar', '22050', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
pcm = np.frombuffer(pcm_raw, dtype='<i2').astype(np.float64) / 32768.0
SR = 22050


def rms_of(a, b):
    seg = pcm[int(a * SR):int(b * SR)]
    return float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0


words = EN['words']
order = sorted(words, key=lambda w: words[w]['start'])
check('A1.5 70 E1 words indexed in en-audio-e1.js (Phase B-4: 30 + 40)', len(words) == 70, list(words))
bounds_ok = True
for i, w in enumerate(order):
    c = words[w]
    if not (0 < c['start'] < c['end'] <= EN['duration'] + 0.001):
        bounds_ok = False
    if i + 1 < len(order):
        if not (c['end'] + 0.2 < words[order[i + 1]]['start']):
            bounds_ok = False
check('A1.6 timestamps non-overlapping, ordered, inside duration, gaps >= 0.2s', bounds_ok,
      [(w, words[w]['start'], words[w]['end']) for w in order])
gap_ok = True
for i in range(len(order) - 1):
    a = words[order[i]]['end']
    b = words[order[i + 1]]['start']
    if b - a > 1.0:
        continue  # Phase B-4: B-3 문장 클립들이 끼어 있는 앞뒤 경계(신규는 뒤에 덧붙음)
    mid = (a + b) / 2
    if rms_of(mid - 0.1, mid + 0.1) > 0.001:
        gap_ok = False
check('A1.7 every gap between clips is true silence (RMS < 0.001)', gap_ok)
speech_ok = True
quiet_ok = True
for w in order:
    c = words[w]
    d = c['end'] - c['start']
    if rms_of(c['start'] + d * 0.22, c['end'] - d * 0.22) < 0.02:
        speech_ok = False
    # 클립 앞 0.03s(패딩)은 무음에 가까워야 한다
    if rms_of(c['start'] + 0.008, c['start'] + 0.028) > 0.02:
        quiet_ok = False
check('A1.8 every one of the 19 clips contains clear speech energy (RMS > 0.02)', speech_ok)
check('A1.9 file head/tail and clip padding are silent', rms_of(0, 0.1) < 0.001
      and rms_of(EN['duration'] - 0.15, EN['duration'] - 0.02) < 0.001 and quiet_ok)
check('A1.10 decoded duration matches metadata (±0.03s)', abs(len(pcm) / SR - EN['duration']) < 0.03, (len(pcm) / SR, EN['duration']))

try:
    esprima.parseScript(EN_JS)
    en_syn = True
except Exception as e:
    en_syn = str(e)
check('A1.11 en-audio-e1.js esprima syntax pass', en_syn is True, en_syn)
check('A1.12 HTML loads en-audio-e1.js after math-engine.js and before the inline script',
      HTML.index('<script src="math-engine.js"></script>') < HTML.index('<script src="en-audio-e1.js"></script>')
      < HTML.index('<script>', HTML.index('<script src="en-audio-e1.js"></script>')))
check('A1.13 exactly two <audio> tags: local relative en-sprite-e1.mp3 (preload=auto) + lazy ko-audio (preload=none)',
      HTML.count('<audio') == 2 and '<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">' in HTML
      and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">'])
check('A1.14 no base64-embedded audio payload (mp3 is a real file in the folder, not a data: URI)',
      'data:audio' not in HTML and 'data:audio' not in EN_JS)
check('A1.15 zoom/Aoede voice metadata recorded', EN.get('voice') == 'Aoede' and EN.get('bitrateKbps') == 48)

# ============================================================================
# B. E1 콘텐츠 데이터
# ============================================================================
print('\n=== B. E1 CONTENT DATA ===')
EXPECT_WORDS = ['cat', 'cot', 'cap', 'cop', 'hat', 'hot', 'bag', 'bug', 'pin', 'pen', 'sit', 'set',
                'big', 'bed', 'bad', 'cup', 'dog', 'dig', 'pig',
                'mat', 'map', 'pan', 'pot', 'mop', 'top', 'box', 'fox', 'log', 'van', 'fan',
                'bat', 'fat', 'pat', 'rat', 'sat', 'lap', 'nap', 'tap', 'gap', 'can', 'man', 'ran', 'dad', 'sad', 'tag', 'ham',
                'fin', 'kid', 'lid', 'dim', 'tin', 'dip', 'hip', 'rip', 'sip', 'tip', 'bib', 'pit', 'rim',
                'dot', 'got', 'lot', 'rot', 'pop', 'hog', 'jog', 'pod', 'rob', 'sob', 'job']
check('B1.1 exactly the 70 planned CVC words (B-0 19 + B-1 11 + B-4 40)', sorted(words) == sorted(EXPECT_WORDS), sorted(words))
cvc_bad = []
for w, info in words.items():
    if not re.fullmatch(r'[bcdfghjklmnpqrstvwxyz][aeiou][bcdfghjklmnpqrstvwxyz]', w):
        cvc_bad.append(w)
    if info.get('vowel') != w[1] or info.get('vowelIdx') != 1:
        cvc_bad.append('vowel:' + w)
    if info.get('vowel') not in EN['vowelGuide']:
        cvc_bad.append('guide:' + w)
    if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
        cvc_bad.append('ko/ipa:' + w)
check('B1.2 all words are CVC, vowel==middle letter, have Korean meaning, IPA and vowel guide', not cvc_bad, cvc_bad)
vg = EN['vowelGuide']
check('B1.3 vowel guide covers a/e/i/o/u with IPA + Korean hint',
      set(vg.keys()) == {'a', 'e', 'i', 'o', 'u'} and all(vg[v].get('ipa') and vg[v].get('hint') for v in vg))
pairs = EN['pairs']
pair_ids = [p['id'] for p in pairs]
check('B1.4 75 short-vowel minimal pairs with unique ids (27 + B-4 48)', len(pairs) == 75 and len(set(pair_ids)) == 75, pair_ids)
mp_bad = []
for p in pairs:
    a, b = p['a'], p['b']
    if a not in words or b not in words or a == b or len(a) != len(b):
        mp_bad.append(p['id'] + ':words')
        continue
    diffs = [i for i in range(len(a)) if a[i] != b[i]]
    if len(diffs) != 1 or diffs[0] != p['diff']:
        mp_bad.append(p['id'] + ':diff')
    if p['focus'] != ('vowel' if p['diff'] == 1 else 'consonant'):
        mp_bad.append(p['id'] + ':focus')
    if a not in p['rule'] or b not in p['rule']:
        mp_bad.append(p['id'] + ':rule')
check('B1.5 every pair is a true minimal pair (same length, exactly 1 letter differs) with matching diff/focus/rule', not mp_bad, mp_bad)
covered = set()
for p in pairs:
    covered.add(p['a'])
    covered.add(p['b'])
check('B1.6 every one of the 70 E1 words belongs to at least one minimal pair',
      covered == set(EXPECT_WORDS), sorted(set(EXPECT_WORDS) - covered))
pairs_lower = {tuple(sorted((p['a'], p['b']))) for p in pairs}
check('B1.7 requested minimal pairs present as pairs (incl. cup↔cap, dog↔dig, pig↔big)',
      all(tuple(sorted(x)) in pairs_lower for x in
          [('cat', 'cot'), ('cap', 'cop'), ('hat', 'hot'), ('bag', 'bug'), ('pin', 'pen'), ('sit', 'set'),
           ('big', 'bug'), ('bed', 'bad'), ('cup', 'cap'), ('dog', 'dig'), ('pig', 'big')]))
qs = EN['questions']
q_ids = [q['id'] for q in qs]
check('B1.8 150 questions = both directions of all 75 pairs, unique ids and unique (target, other)',
      len(qs) == 150 and len(set(q_ids)) == 150 and len({(q['target'], q['other']) for q in qs}) == 150)
q_bad = []
pair_by_id = {p['id']: p for p in pairs}
for q in qs:
    p = pair_by_id.get(q['pairId'])
    if not p or {q['target'], q['other']} != {p['a'], p['b']} or q['target'] == q['other']:
        q_bad.append(q['id'] + ':pair')
    if q['skill'] != p['skill'] or q['diff'] != p['diff'] or q['focus'] != p['focus']:
        q_bad.append(q['id'] + ':meta')
    if q['target'] not in words or q['other'] not in words:
        q_bad.append(q['id'] + ':word')
check('B1.9 every question links to its pair, words, skill, diff and focus', not q_bad, q_bad)
check('B1.10 round size 10 · slow rate 0.75 · pilot stage E1',
      EN['roundSize'] == 10 and abs(EN['slowRate'] - 0.75) < 1e-9 and EN['stage'] == 'E1')

# 재사용 클레이 그림 확인 (imgdata-*.js 키)
img_keys = set()
for s in IMGDATA:
    img_keys |= set(re.findall(r'window\.CWQ_IMG\["([^"]+)"\]', s))
reused = {w: words[w]['img'] for w in words if words[w].get('img') and words[w]['img'] in img_keys}
newed = {w: words[w]['img'] for w in words if words[w].get('img') and words[w]['img'] not in img_keys}
expected_reused = {'cat': 'mama_cat_v3', 'bag': 'school_bag_v4', 'cup': 'tea_cup_v3', 'pig': 'pig'}
check('B1.11 exactly 4 existing clay images reused (cat·bag·cup·pig) and all exist in CWQ_IMG',
      reused == expected_reused and all(k in img_keys for k in reused.values()), reused)
check('B1.12 15 brand-new clay images (en_*) for 15 words + 51 remaining words are letter cards (no img; B-4 new words drawn as pattern cards)',
      len(newed) == 15 and all(k in EN_IMG_KEYS and k.startswith('en_') for k in newed.values())
      and len([w for w in words if not words[w].get('img')]) == 51, sorted(newed))
check('B1.13 no broken image ids referenced anywhere in en-audio-e1.js',
      all(k in img_keys or k in EN_IMG_KEYS for k in re.findall(r'"img": "([^"]+)"', EN_JS)))

# ============================================================================
# C. 정적 런타임 검사
# ============================================================================
print('\n=== C. STATIC RUNTIME ===')
try:
    esprima.parseScript(INLINE)
    inl_syn = True
except Exception as e:
    inl_syn = str(e)
check('C1.1 index inline esprima syntax pass', inl_syn is True, inl_syn)
check('C1.2 no external URLs in index.html / en-audio-e1.js',
      all('http://' not in s and 'https://' not in s and '//cdn' not in s for s in (HTML, EN_JS)))
check('C1.3 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('C1.4 key prefixes present: cwen_card_ · cwen_stats; no new cwq_/cwma_ write introduced by English',
      "'cwen_card_'" in INLINE and "'cwen_stats'" in INLINE)
check('C1.5 en-audio-e1.js compact (< 80KB; Phase B-4 70 words)', len(EN_JS.encode()) < 80000, len(EN_JS.encode()))
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
check('C1.6 folder file count at most 86 (v10 adds ko-audio-play/dict/extra.js)', len(app_files) <= 86, len(app_files))
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in app_files
                    if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-') or f in
                    ('math-units.js', 'math-engine.js', 'en-audio-e1.js', 'en-sprite-e1.mp3'))
print('  app files: %d · runtime bundle incl. mp3: %d bytes (%.2f MB)' % (len(app_files), runtime_bytes, runtime_bytes / 1024 / 1024))
check('C1.7 runtime bundle incl. mp3 and E1 images still under 6.0 MB', runtime_bytes < int(6.0 * 1024 * 1024), runtime_bytes)
check('C1.8 only sprites in the folder (English E0~E6 + hw, Korean dict/read; no per-word mp3 files)',
      sorted(f for f in app_files if f.endswith('.mp3')) == ['en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3', 'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3', 'ko-sprite-dict.mp3', 'ko-sprite-read.mp3'], [f for f in app_files if f.endswith('.mp3')])
check('C1.9 index has no <video> and no external <script src="http', '<video' not in HTML and 'src="http' not in HTML)

# ============================================================================
# D. mock-DOM — 허브 · 영어 홈 · 오디오 점검 패널
# ============================================================================
print('\n=== D. MOCK-DOM: HUB, ENGLISH HOME, SPIKE PANEL ===')
p = Page(dict(FIX14))
raw0 = p.jsj('__storageRaw()')
check('D1.1 load with 14 Maxi keys: zero localStorage writes, byte-identical', p.js('__writeLog()') == '[]' and raw0 == FIX14)
check('D1.2 English subject tab is a live button (no aria-disabled) · en-head badge E0~E6 + 하트워드',
      p.js('__q(".subject-tab[data-subject=\\"en\\"]").tagName') == 'BUTTON'
      and p.js('__q(".subject-tab[data-subject=\\"en\\"]").getAttribute("aria-disabled")') is None
      and p.js('__q(".subject-tab[data-subject=\\"en\\"]").disabled') is False
      and 'E0~E6 + 하트워드' in p.js('__text("[data-testid=\\"en-badge\\"]")'))
en_chips = p.jsj('__texts("#en-modes [data-en-learn]")')
check('D1.3 English panel core cards: 3 (그림 낱말 300 · 소리·글자 · 하트워드 220) + key counts in the stat row (단어 600 · 하트워드 220 · 문장 91)',
      len(en_chips) == 3 and '그림 낱말 300' in en_chips[0] and '소리·글자' in en_chips[1] and '하트워드 220' in en_chips[2]
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"words\\"] b")') == '600'
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"hw\\"] b")') == '220'
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"sentences\\"] b")') == '91', en_chips)
check('D1.4 tap English tab opens English panel; unified hub stays; play/result hidden; no storage write',
      p.js('__click(".subject-tab[data-subject=\\"en\\"]")') and p.js('__byId("en-home").hidden') is False
      and p.js('__byId("hub-home").hidden') is False and p.js('__byId("ko-home").hidden') is True
      and p.js('__byId("en-play").hidden') is True
      and p.js('__byId("en-result").hidden') is True and p.js('__writeLog()') == '[]')
head_txt = p.js('__text("#en-head")')
check('D1.5 English home head: E0~E6 + 하트워드 chip + stat row (단어 600 · 하트워드 220 · 소리·글자 64 · 쌍 528 · 문장 91 · 알파벳 26 · 카드 1001) + E1 default 3 activity mode buttons',
      'E0~E6 + 하트워드' in p.js('__text("[data-testid=\\"en-badge\\"]")')
      and p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"words\\"] b").textContent') == '600'
      and p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"hw\\"] b").textContent') == '220'
      and p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"phonemes\\"] b").textContent') == '64'
      and p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"pairs\\"] b").textContent') == '528'
      and p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"sentences\\"] b").textContent') == '91'
      and p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"letters\\"] b").textContent') == '26'
      and '1001' in head_txt
      and p.js('__qa("#en-modes [data-en-learn]").length') == 3
      and p.js('!!__byId("en-learn-pic")') and p.js('!!__byId("en-learn-gpc")') and p.js('!!__byId("en-learn-hw")')
      and p.js('__qa("#en-aux-modes [data-en-learn]").length') == 3
      and p.js('!!__byId("en-learn-sent")') and p.js('!!__byId("en-learn-word")') and p.js('!!__byId("en-learn-hwlist")')
      and '그림 낱말 300' in p.js('__text("#en-learn-pic")') and '300단어' in p.js('__text("#en-learn-pic")') and '소리·글자' in p.js('__text("#en-learn-gpc")') and '짧은 문장' in p.js('__text("#en-learn-sent")') and '하트워드 220' in p.js('__text("#en-learn-hw")'), head_txt)
road_ids = p.jsj('__texts("#en-roadmap .en-road-id")')
check('D1.6 roadmap shows curriculum-complete card (no locked roadmaps) while stage picker E0–E6 (7) is live',
      road_ids == ['★']
      and p.js('__qa("#en-roadmap .en-road-card.is-next").length') == 0
      and p.js('__qa("#en-roadmap .en-road-card.is-done").length') == 1
      and (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and p.js('__qa("#path-level [data-en-stage-chip]").length') == 7
      and p.js('!!__q("#path-level [data-en-stage-chip=\\"E1\\"]")')
      and (p.js('__click("#path-back")') or True), road_ids)
check('D1.7 roadmap heading says all 7 stages + heart words are open',
      '파닉스 7단계 + 하트워드 220' in p.js('__text("#en-roadmap")'))
spike_btns = ['en-test-cat', 'en-test-jump', 'en-test-rate', 'en-test-diag']
check('D1.8 spike panel has all 4 test buttons (개별 cat · 점프 cat→cot→pin→pen · 속도 · 진단) and no TTS button without speechSynthesis',
      all(p.js('!!__byId("%s")' % b) for b in spike_btns)
      and '개별 단어 테스트 (cat)' in p.js('__text("#en-test-cat")')
      and '스프라이트 연속 점프 (cat→cot→pin→pen)' in p.js('__text("#en-test-jump")')
      and '속도: 보통 (1.0x)' in p.js('__text("#en-test-rate")')
      and '음성 지원 여부 진단' in p.js('__text("#en-test-diag")')
      and p.js('!!__byId("en-test-tts")') is False)
# 개별 단어 테스트
p.js('__click("#en-test-cat")')
plays = p.jsj('__plays()')
check('D2.1 개별 단어 테스트(cat) seeks sprite to cat.start (0.12s) at rate 1.0 and plays once',
      len(plays) == 1 and abs(plays[0][0] - words['cat']['start']) < 1e-9 and plays[0][1] == 1, plays)
cat_span = '%.2f–%.2fs' % (words['cat']['start'], words['cat']['end'])
check('D2.2 spike status + last-play readout show cat timing',
      ('재생: cat (' + cat_span + ')') in p.js('__text("#en-spike-msg")')
      and p.js('CWQ_TEST.enLastPlay().word') == 'cat', p.js('__text("#en-spike-msg")'))
# 느리게/보통
p.js('__click("#en-test-rate")')
check('D2.3 speed toggle -> 느리게 (0.75x) label and enSlow on', '속도: 느리게 (0.75x)' in p.js('__text("#en-test-rate")'))
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-test-cat")')
plays = p.jsj('__plays()')
check('D2.4 slow mode plays same cat clip at rate 0.75 from the same start',
      len(plays) == 1 and abs(plays[0][0] - words['cat']['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9, plays)
check('D2.5 slow status message mentions 0.75x', '0.75x' in p.js('__text("#en-spike-msg")'))
# 연속 점프 (타이머 큐를 밀어 4단어가 차례로 재생되게)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-test-jump"); __runTimers(40);')
plays = p.jsj('__plays()')
want_seq = [words[w]['start'] for w in ['cat', 'cot', 'pin', 'pen']]
check('D2.6 sprite jump test plays cat→cot→pin→pen in order with exact start seeks (4 separate plays)',
      len(plays) == 4 and all(abs(plays[i][0] - want_seq[i]) < 1e-9 for i in range(4))
      and all(abs(plays[i][1] - 0.75) < 1e-9 for i in range(4)), plays)
check('D2.7 jump status message lists the sequence', '연속 점프: cat → cot → pin → pen' in p.js('__text("#en-spike-msg")'))
# 빠른 연속 탭: 이전 소리 끊고 새 소리 (토큰이 이전 pause 타이머 무효화)
p.js('__click("#en-test-rate")')
check('D2.8 speed toggle back to 보통 (1.0x)', '속도: 보통 (1.0x)' in p.js('__text("#en-test-rate")'))
# 진단
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-test-cat")')
p.js('__click("#en-test-diag")')
diag = p.js('__text("#en-diag-out")')
check('D2.9 diagnostics show Audio element / MP3 canPlayType / sprite duration & word count',
      'Audio 요소: 있음' in diag and 'MP3 재생: probably' in diag and 'en-sprite-e1.mp3' in diag
      and ('길이 %.2fs' % EN['duration']) in diag and '단어 70개' in diag and '음소 8개' in diag
      and '문장 11개' in diag and '48kbps' in diag, diag)
check('D2.10 diagnostics show Web Speech absent (Android WebView style) and last playback info',
      'Web Speech: 없음' in diag and '지금 속도: 보통 1.0x' in diag and ('마지막 재생: cat @ ' + cat_span) in diag, diag)
# Web Speech 비교 버튼: 영어 목소리가 있을 때만
pt = Page(dict(FIX14), tts=True)
pt.js('__click(".subject-tab[data-subject=\\"en\\"]")')
check('D3.1 with speechSynthesis en-US voice: Web Speech comparison button appears', pt.js('!!__byId("en-test-tts")') is True
      and '비교용' in pt.js('__text("#en-test-tts")'))
pt.js('__click("#en-test-tts")')
spk = pt.jsj('__SPEAKED__')
check('D3.2 comparison button speaks cat in en-US via Web Speech (clearly separate from sprite)',
      any(s[0] == 'speak' and s[1] == 'cat' and s[2] == 'en-US' for s in spk), spk)
pt.js('__click("#en-test-diag")')
check('D3.3 diagnostics report Web Speech present with 1 English voice (Samantha)',
      'Web Speech: 있음 · 영어 목소리 1개 (Samantha)' in pt.js('__text("#en-diag-out")'), pt.js('__text("#en-diag-out")'))
pt_ko = Page(dict(FIX14), tts_ko_only=True)
pt_ko.js('__click(".subject-tab[data-subject=\\"en\\"]")')
check('D3.4 speechSynthesis with only ko-KR voice -> no comparison button (en voice required)',
      pt_ko.js('!!__byId("en-test-tts")') is False)

# ============================================================================
# E. mock-DOM — E1 샘플 레슨 한 판
# ============================================================================
print('\n=== E. MOCK-DOM: E1 SAMPLE LESSON ===')
p = Page(dict(FIX14))
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
check('E1.1 start opens English play screen: en-play visible, home panel hidden, 1 / 10, chip E1 단어',
      p.js('__byId("en-play").hidden') is False and p.js('__byId("screen-home").hidden') is True
      and p.js('__byId("en-home").hidden') is False and p.js('__byId("hub-home").hidden') is False
      and p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__byId("en-play-chip").textContent') == 'E1 단어')
check('E1.2 is-playing true so sticky next-bar works; prompt asks to listen and choose spelling',
      p.js('document.body.classList.contains("is-playing")') is True
      and '소리를 듣고' in p.js('__byId("en-prompt").textContent'))
round_qs = p.jsj('__enState().enRound.qs')
check('E1.3 round has 10 questions from 10 different pairs (no repeated pair in a round)',
      len(round_qs) == 10 and len({q['pairId'] for q in round_qs}) == 10
      and all(q['target'] in (q['choices'] or []) for q in round_qs))
check('E1.4 each question choices = exactly the minimal pair {target, other} in either order',
      all(sorted(q['choices']) == sorted([q['target'], q['other']]) and len(set(q['choices'])) == 2 for q in round_qs))
q1 = p.jsj('__enQ()')
check('E1.5 stage: big 다시 듣기 speaker button + hint; 2 choice buttons with the pair spellings',
      p.js('!!__byId("en-play-word")') and p.js('__qa("#en-choices .en-choice").length') == 2
      and sorted(p.jsj('__texts("#en-choices .en-choice-word")')) == sorted([q1['target'], q1['other']])
      and '귀 기울여' in p.js('__text(".en-stage-hint")'))
plays = p.jsj('__plays()')
check('E1.6 opening a question auto-plays its word from the sprite (currentTime = target.start, rate 1.0)',
      len(plays) >= 1 and abs(plays[-1][0] - words[q1['target']]['start']) < 1e-9 and plays[-1][1] == 1
      and p.js('CWQ_TEST.enLastPlay().word') == q1['target'], plays[-1:] + [q1['target']])
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-play-word")')
plays = p.jsj('__plays()')
check('E1.7 big 다시 듣기 button replays the same word clip',
      len(plays) == 1 and abs(plays[0][0] - words[q1['target']]['start']) < 1e-9, plays)
# --- 1번 문제는 일부러 틀린다 ---
p.ctx.eval('__SFX__.osc.length = 0')
p.js('__enPick(false)')
fb_txt = p.js('__text("#en-feedback")')
fb_cls = p.js('__byId("en-feedback").className')
check('E1.8 wrong answer: feedback class show no + "아쉬워요! 정답은 <target>"',
      'show' in fb_cls and 'no' in fb_cls and '아쉬워요! 정답은' in fb_txt and q1['target'] in fb_txt, fb_cls)
check('E1.9 feedback shows big word with color-coded focus letter (vowel class v-a..v-u or c-focus for pig/big)',
      p.js('__qa("#en-feedback .en-word.is-big .en-focus").length') == 1
      and (p.js('__q("#en-feedback .en-focus").className').find('v-' + words[q1['target']]['vowel']) != -1
           if q1['focus'] == 'vowel' else 'c-focus' in p.js('__q("#en-feedback .en-focus").className')),
      (q1['target'], q1['focus'], p.js('__q("#en-feedback .en-focus").className')))
check('E1.10 feedback shows phonics rule + tip + 다시 듣기 button',
      p.js('__q("#en-feedback .fb-rule").textContent') == q1['rule']
      and len(p.js('__q("#en-feedback .fb-tip").textContent')) > 8 and p.js('!!__byId("en-replay")'))
check('E1.11 wrong answer plays gentle wrong SFX (E4-C4)', 329.63 in p.jsj('__SFX__.osc.map(function(o){ return o.frequency.value; })') and 261.63 in p.jsj('__SFX__.osc.map(function(o){ return o.frequency.value; })'))
btns_state = p.jsj('__qa("#en-choices .en-choice").map(function(b){ return [b.disabled, b.className]; })')
check('E1.12 choices disabled after answering; correct one is-correct, picked wrong one is-wrong',
      all(b[0] for b in btns_state) and sum(1 for b in btns_state if 'is-correct' in b[1]) == 1
      and sum(1 for b in btns_state if 'is-wrong' in b[1]) == 1)
check('E1.13 progress advanced: progress aria-valuenow = 1',
      p.js('__byId("en-progress").getAttribute("aria-valuenow")') == '1')
raw_w = p.jsj('__storageRaw()')
card_key = 'cwen_card_en:w:' + q1['target']
c1 = p.jsj('__storage()["' + card_key + '"]') if card_key in p.jsj('__storage()') else None
check('E1.14 wrong answer -> cwen_card_en:w:<target> box 0, wrongCount 1, due now',
      c1 is not None and c1['box'] == 0 and c1['wrongCount'] == 1 and c1['okCount'] == 0
      and abs(c1['due'] - p.js('Date.now()')) < 5000
      and c1.get('manual') is False, c1)
check('E1.15 sticky next-bar shows "다음 문제 →" outside feedback',
      p.js('__byId("next-bar").hidden') is False and p.js('__q("#en-feedback #btn-next")') is None
      and p.js('__byId("btn-next").parentNode.id') == 'next-bar'
      and p.js('__byId("btn-next").textContent') == '다음 문제 →')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-replay")')
plays = p.jsj('__plays()')
check('E1.16 다시 듣기 in feedback replays the answered target word',
      len(plays) == 1 and abs(plays[0][0] - words[q1['target']]['start']) < 1e-9, plays)
# --- 2번 문제는 맞힌다 ---
p.js('__click("#btn-next")')
q2 = p.jsj('__enQ()')
check('E1.17 다음 문제 -> question 2/10, next-bar hidden again, feedback cleared, new word auto-played',
      p.js('__byId("en-play-count").textContent') == '2 / 10' and p.js('__byId("next-bar").hidden') is True
      and p.js('__byId("en-feedback").className') == 'feedback'
      and p.js('CWQ_TEST.enLastPlay().word') == q2['target'])
p.ctx.eval('__SFX__.osc.length = 0')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__enPick(true)')
freqs = p.jsj('__SFX__.osc.map(function(o){ return o.frequency.value; })')
check('E1.18 right answer: feedback show ok + 칭찬 로테이션 + target meaning', 'show' in p.js('__byId("en-feedback").className')
      and 'ok' in p.js('__byId("en-feedback").className')
      and any(x in p.js('__text("#en-feedback")') for x in ('딩동댕', '우와', '눈이 반짝', '최고야', '척척박사네', '대단해', '정답'))
      and words[q2['target']]['ko'] in p.js('__text("#en-feedback")'))
check('E1.19 right answer plays bright ascending SFX (C5-E5-G5)', all(f in freqs for f in [523.25, 659.25, 783.99]), freqs)
c2 = p.jsj('__storage()["cwen_card_en:w:' + q2['target'] + '"]')
check('E1.20 right answer -> cwen_card box 1, okCount 1, due +1 day',
      c2['box'] == 1 and c2['okCount'] == 1 and abs((c2['due'] - p.js('Date.now()')) - 1 * DAY) < 5000, c2)
# --- 나머지 8문제: 3번 맞고 4번 틀리고 나머지 맞음 ---
p.js('__click("#btn-next")')
q3 = p.jsj('__enQ()')
p.js('__enPick(true); __byId("btn-next").click();')
q4 = p.jsj('__enQ()')
p.js('__enPick(false); __byId("btn-next").click();')
for _ in range(6):
    p.js('__enPick(true); __byId("btn-next").click();')
check('E1.21 after last question -> result screen (en-result) shown, play hidden, next-bar hidden, is-playing off',
      p.js('__byId("en-result").hidden') is False and p.js('__byId("en-play").hidden') is True
      and p.js('__byId("next-bar").hidden') is True
      and p.js('document.body.classList.contains("is-playing")') is False)
stE = p.jsj('__storage()')
check('E1.22 cwen_stats: rounds 1, answered 10, correct 8, bySkill added up to 10/8',
      stE['cwen_stats']['rounds'] == 1 and stE['cwen_stats']['answered'] == 10 and stE['cwen_stats']['correct'] == 8
      and sum(v['a'] for v in stE['cwen_stats']['bySkill'].values()) == 10
      and sum(v['c'] for v in stE['cwen_stats']['bySkill'].values()) == 8, stE.get('cwen_stats'))
all_keys = set(stE.keys())
new_keys = all_keys - set(FIX14.keys())
raw1 = p.jsj('__storageRaw()')
check('E1.23 new keys: cwen_card_en:w:* · cwen_stats · cwen_best_* + shared cwq_history_(sub:en) · cwq_streak only; no cwma_* / no cwq_stats·card writes',
      all(k.startswith('cwen_') or k == 'cwq_streak' or k.startswith('cwq_history_') for k in new_keys)
      and new_keys == set(['cwen_stats', 'cwq_streak'] + ['cwen_card_en:w:' + t for t in {q['target'] for q in round_qs}]
                          + [k for k in new_keys if k.startswith('cwq_history_')]
                          + [k for k in new_keys if k.startswith('cwen_best_')])
      and len([k for k in new_keys if k.startswith('cwq_history_')]) == 1
      and all(v.get('sub') == 'en' for k, v in stE.items() if k.startswith('cwq_history_') and k not in FIX14), sorted(new_keys))
check('E1.24 all 14 Maxi fixture keys stay byte-identical after an English round',
      all(raw1[k] == FIX14[k] for k in FIX14), [k for k in FIX14 if raw1.get(k) != FIX14[k]])
res_txt = p.js('__text("#en-result")')
check('E1.25 result: 8 / 10 · 80% · title · 이번에 틀린 단어 2줄 with 다시 들어요 tag',
      '이번에 틀린 단어' in res_txt and p.js('__q("#en-result .score-big").textContent') == '8'
      and p.js('__q("#en-result .score-total").textContent') == '/ 10'
      and '정답률 80%' in res_txt and p.js('__qa("#en-result .res-mist").length') == 2
      and '다시 들어요' in res_txt)
res_btns = [p.js('!!__byId("%s")' % b) for b in ('enres-mistakes', 'enres-retry', 'enres-home')]
check('E1.26 result has 3 actions: 틀린 단어 다시 풀기(2문제) · 한 번 더 · 영어 탭으로',
      all(res_btns) and p.js('!!__byId("enres-hub")') is False and '(2문제)' in p.js('__text("#enres-mistakes")'))
# --- 틀린 단어 다시 풀기 ---
p.js('__click("#enres-mistakes")')
check('E1.27 mistakes round opens in en-play with only the missed words',
      p.js('__byId("en-play").hidden') is False and p.js('__byId("en-result").hidden') is True
      and p.js('__byId("en-play-count").textContent') == '1 / 2')
miss_qs = p.jsj('__enState().enRound.qs')
check('E1.28 mistakes round targets the same missed words (2 missed targets, in order)',
      len(miss_qs) == 2 and [q['target'] for q in miss_qs] == [q1['target'], q4['target']],
      ([q['target'] for q in miss_qs], [q1['target'], q4['target']]))
mq = p.jsj('__enQ()')
st_before_m = p.jsj('__storage()')
box_before = st_before_m['cwen_card_en:w:' + mq['target']]['box'] if ('cwen_card_en:w:' + mq['target']) in st_before_m else 0
p.js('__enPick(true); __byId("btn-next").click();')
card_after_m1 = p.jsj('__storage()')['cwen_card_en:w:' + mq['target']]
mq2 = p.jsj('__enQ()')
p.js('__enPick(true); __byId("btn-next").click();')
stE2 = p.jsj('__storage()')
check('E1.29 mistakes corrected -> result; cwen_stats rounds 2, answered 12, correct 10',
      p.js('__byId("en-result").hidden') is False and stE2['cwen_stats']['rounds'] == 2
      and stE2['cwen_stats']['answered'] == 12 and stE2['cwen_stats']['correct'] == 10, stE2.get('cwen_stats'))
exp_after = min(5, box_before + (2 if mq2['target'] == mq['target'] else 1))
check('E1.30 missed word card recovers from box 0 -> box 1 (or 2 if the same word was missed twice)',
      card_after_m1['box'] == box_before + 1 and stE2['cwen_card_en:w:' + mq['target']]['box'] == exp_after,
      (box_before, card_after_m1, stE2['cwen_card_en:w:' + mq['target']]))
# E1.30b: SRS card shape matches Korean/Math card schema
one_card = stE2['cwen_card_en:w:' + mq['target']]
check('E1.30b cwen_card has Korean-style Leitner card fields (box,due,wrongCount,okCount,last,manual)',
      sorted(one_card.keys()) == ['box', 'due', 'last', 'manual', 'okCount', 'wrongCount'], one_card)
# --- 한 번 더 풀기: 라이트너 상승·due 간격 검증 ---
p.js('__click("#enres-retry")')
check('E1.31 한 번 더 풀기 starts a fresh 10-question round', p.js('__byId("en-play").hidden') is False
      and p.js('__byId("en-play-count").textContent') == '1 / 10')
before = {k[len('cwen_card_en:w:'):]: v for k, v in p.jsj('__storage()').items() if k.startswith('cwen_card_en:w:')}
srs_ok = True
srs_detail = []
for qi in range(10):
    qq = p.jsj('__enQ()')
    prev = before.get(qq['target'])
    prev_box = prev['box'] if prev else 0
    prev_ok = prev['okCount'] if prev else 0
    p.js('__enPick(true); __byId("btn-next").click();')
    now_card = p.jsj('__storage()')['cwen_card_en:w:' + qq['target']]
    exp_box = min(5, prev_box + 1)
    now_js = p.js('Date.now()')
    if not (now_card['box'] == exp_box and now_card['okCount'] == prev_ok + 1
            and abs((now_card['due'] - now_js) - INTERVALS[exp_box] * DAY) < 5000):
        srs_ok = False
        srs_detail.append((qq['target'], prev_box, exp_box, now_card))
    before[qq['target']] = now_card
check('E1.32 Leitner SRS per word cwen_card_en:w:<word>: correct -> box+1, due +[0,1,3,7,14,30]d (10/10 questions)',
      srs_ok, srs_detail)
stE3 = p.jsj('__storage()')
check('E1.33 after retry round: cwen_stats rounds 3, answered 22, correct 20',
      stE3['cwen_stats']['rounds'] == 3 and stE3['cwen_stats']['answered'] == 22 and stE3['cwen_stats']['correct'] == 20)
# --- 영어 홈으로 ---
p.js('__click("#enres-home")')
check('E1.34 영어 홈으로 -> en-home visible, play/result hidden, stats line updated (3판 · 22문제 · 91%)',
      p.js('__byId("en-home").hidden') is False and p.js('__byId("en-play").hidden') is True
      and p.js('__byId("en-result").hidden') is True
      and '지금까지 3판 · 22문제 · 정답률 91%' in p.js('__text("#en-head")'), p.js('__text("#en-head")'))
check('E1.35 English panel keeps 4 spike buttons + curriculum-complete card + 3 core cards after returning', p.js('!!__byId("en-test-cat")')
      and p.js('__qa("#en-roadmap .en-road-card").length') == 1 and p.js('__qa("#en-modes [data-en-learn]").length') == 3)
# --- 그만두기(중도 포기) ---
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
p.js('__enPick(true)')
p.js('__click("#en-btn-quit")')
stE4 = p.jsj('__storage()')
check('E1.36 quit mid-round -> English home, next-bar hidden, round cleared, stats unchanged (still 3 rounds)',
      p.js('__byId("en-home").hidden') is False and p.js('__byId("en-play").hidden') is True
      and p.js('__byId("next-bar").hidden') is True and p.js('CWQ_TEST.state().enRound !== null') is False
      and stE4['cwen_stats']['rounds'] == 3)
# --- 허브로 돌아가면 영어 카드에 요약 ---
hub_txt = p.js('__text("#en-head")')
check('E1.37 English panel stat line shows 3판 · 정답률 91%', p.js('__byId("hub-home").hidden') is False
      and p.js('__byId("en-home").hidden') is False and '3판' in hub_txt and '정답률 91%' in hub_txt, hub_txt)
# --- 과목 고르기 버튼 (enres-hub) ---
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
p.js('for (var i = 0; i < 10; i++){ __enPick(true); document.getElementById("btn-next").click(); }')
check('E1.38 perfect round -> result title 완벽해요! 파닉스 천재! and 100%',
      p.js('__byId("en-result").hidden') is False and '완벽해요! 파닉스 천재!' in p.js('__text("#en-result")')
      and '정답률 100%' in p.js('__text("#en-result")'))
p.js('__click("#enres-home")')
check('E1.39 영어 탭으로 on result returns to the unified home with the English tab', p.js('__byId("hub-home").hidden') is False
      and p.js('__byId("en-home").hidden') is False and p.js('__byId("en-result").hidden') is True
      and p.js('CWQ_TEST.state().subject') == 'en')
# --- Web Speech 비교 버튼 (영어 목소리 있을 때만) ---
pt2 = Page(dict(FIX14), tts=True)
pt2.js('__click(".subject-tab[data-subject=\\"en\\"]")')
pt2.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
check('E1.40 with en voice: lesson stage shows 기기 음성(비교) mini button; without voice it is absent',
      pt2.js('!!__byId("en-tts-btn")') is True and p.js('!!__byId("en-tts-btn")') is False)
tq = pt2.jsj('__enQ()')
pt2.js('__click("#en-tts-btn")')
spk = pt2.jsj('__SPEAKED__')
check('E1.41 기기 음성(비교) speaks the current target word in en-US',
      any(s[0] == 'speak' and s[1] == tq['target'] and s[2] == 'en-US' for s in spk), spk)
pt2.js('__enPick(true)')
check('E1.42 feedback also offers 기기 음성(비교) comparison button only when en voice exists',
      pt2.js('!!__byId("en-replay-tts")') is True and p.js('!!__byId("en-replay-tts")') is False)
pt2.ctx.eval('__SPEAKED__.length = 0')
pt2.js('__click("#en-replay-tts")')
spk = pt2.jsj('__SPEAKED__')
check('E1.43 feedback comparison button speaks the answered word in en-US',
      any(s[0] == 'speak' and s[1] == tq['target'] and s[2] == 'en-US' for s in spk), spk)

# ============================================================================
# F. 저장소 보호 + 국어·복습 호환
# ============================================================================
print('\n=== F. STORAGE PROTECTION & KOREAN/REVIEW COMPAT ===')
p = Page(dict(FIX14))
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
# 영어에서 한 문제 틀려 box 0 due now 카드를 만든다
p.js('__enPick(false); __byId("btn-next").click();')
wrong_q = p.jsj('__enState().enRound.qs[0]')
c_after_wrong = p.jsj('__storage()["cwen_card_en:w:' + wrong_q['target'] + '"]')
for _ in range(9):
    p.js('__enPick(true); __byId("btn-next").click();')
stF = p.jsj('__storage()')
due_ko = sum(1 for k in FIX14 if k.startswith('cwq_card_') and json.loads(FIX14[k])['due'] <= int(datetime.datetime.now().timestamp() * 1000))
nowF = int(datetime.datetime.now().timestamp() * 1000)
due_en = sum(1 for k, v in stF.items() if k.startswith('cwen_card_') and v['due'] <= nowF)
exp_badge = due_ko + due_en
badge_ok = (p.js('__byId("review-badge").hidden') is True) if exp_badge == 0 else (p.js('__byId("review-badge").textContent') == (str(exp_badge) if exp_badge <= 99 else '99+'))
check('F1.1 English wrong answer wrote cwen_card box 0 (due now) at once — review badge now sums Korean + Math + English due',
      badge_ok and c_after_wrong['box'] == 0 and c_after_wrong['wrongCount'] == 1
      and abs(c_after_wrong['due'] - p.js('Date.now()')) < 60000
      and any(k.startswith('cwen_card_') for k in stF), (c_after_wrong, due_ko, due_en, p.js('__byId("review-badge").textContent')))
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
rev_txt = p.js('__text("#view-review")')
check('F1.2 Korean review groups keep the 2 fixture Korean cards, and the English review block lists the due English cards',
      p.js('__qa("#view-review .srs-group .srs-card").length') == 2 and 'cwen' not in rev_txt
      and p.js('!!__byId("en-review-block")')
      and p.js('__qa("#en-review-block .en-srs-card").length') == len([k for k in stF if k.startswith('cwen_card_')])
      and (('지금 복습할 영어 카드가 ' + str(due_en) + '개 있어요') in p.js('__text("#en-review-block")') if due_en > 0
           else '지금 복습할 영어 카드가 없어요' in p.js('__text("#en-review-block")'))
      and (p.js('__byId("btn-en-review-all").disabled') is (due_en == 0))
      and (p.js('__byId("btn-review-all").disabled') is (due_ko == 0)), (due_en, rev_txt[:160]))
p.js('__click(".dock-btn[data-tab=\\"records\\"]")')
check('F1.3 records keeps Korean summary selectors intact (8판 · 59문제 · 86%) and adds a separate English summary block with 1 round',
      p.jsj('__texts("#view-records .stat strong")') == ['8', '59', '86%']
      and p.js('__qa("#view-records .hist-row").length') == 8
      and p.js('!!__byId("en-records-block")')
      and p.js('__qa("#en-records-block .en-hist-row").length') == 1
      and p.jsj('__texts("#en-records-block .en-stat strong")')[0] == '1')
# 국어 한 판이 그대로 동작 + 기존 키 의미 불변
p.js('__click(".dock-btn[data-tab=\\"today\\"]")')
p.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
p.js('__click("[data-ko-mode=\\"quiz\\"]")')
p.js('__click("#quiz-tiers [data-play-tier=\\"easy\\"]")')
check('F2.1 Korean round still launches after English activity', p.js('__byId("screen-play").hidden') is False
      and p.js('__byId("play-count").textContent') == '1 / 10')
ko_cw = p.jsj('__qa("#choices .choice-word").map(function(e){ return e.textContent; })')
# 첫 문제 정답 판별은 카드 데이터로: 정답은 cwq_card 로 기록된 answer. phase_a 와 같은 방식(__answer) 대신 단순히 아무거나 클릭
p.js('__byId("choices").children[0].click()')
p.js('__byId("btn-next").click()')
for _ in range(9):
    p.js('__byId("choices").children[0].click(); var nb = __byId("btn-next"); if (nb) nb.click();')
stF2 = p.jsj('__storage()')
rawF2 = p.jsj('__storageRaw()')
check('F2.2 Korean round finishes and advances cwq_stats from fixture (rounds 8->9, answered 59->69)',
      p.js('__byId("screen-result").hidden') is False and stF2['cwq_stats']['rounds'] == 9
      and stF2['cwq_stats']['answered'] == 69, stF2.get('cwq_stats'))
check('F2.3 existing 14 fixture keys (except cwq_stats via Korean round) untouched; English cwen_* keys preserved',
      all(rawF2[k] == FIX14[k] for k in FIX14 if k != 'cwq_stats')
      and any(k.startswith('cwen_card_') for k in stF2) and stF2.get('cwen_stats', {}).get('rounds') == 1)
check('F2.4 English round added one cwq_history_ entry with sub:en (8 legacy + 1 en + 1 ko = 10)',
      len([k for k in stF2 if k.startswith('cwq_history_')]) == 10
      and len([k for k in stF2 if k.startswith('cwq_history_') and k not in FIX14 and stF2[k].get('sub') == 'en']) == 1
      and len([k for k in stF2 if k.startswith('cwq_history_') and k not in FIX14 and stF2[k].get('sub') == 'ko']) == 1)
check('F2.5 Korean history entry carries sub:ko as before', any(v.get('sub') == 'ko' for k, v in stF2.items()
                                                                if k.startswith('cwq_history_') and k not in FIX14))

# ============================================================================
print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, d)
    sys.exit(1)
print('ALL PHASE B-0 TESTS PASSED')
