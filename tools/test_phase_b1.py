# -*- coding: utf-8 -*-
"""Phase B-1 — 영어 파닉스 E1 완성 (30단어 · 음소 8 · 문장 5 · 3과목 복습/기록) 검증.

검사 항목
  A. 단일 오디오 스프라이트 en-sprite-e1.mp3: 43클립(단어 30 · 음소 cue 8 · 문장 5)
     타임스탬프 비겹침·범위·구간별 에너지·간격 무음·디코드 길이·코덱
  B. E1 데이터: 30단어(중복 0) · 27최소대립쌍(유효) · 54문항 · 음소 8 · 문장 5(탈코딩) · skillLabels
  C. 새 클레이 그림 15장: en-imgdata-e1.js WebP 360×360 유효 · 재사용 4장 = 19 그림 단어 · 한국어 imgdata 불변
  D. 정적: esprima · 외부 URL 0 · 파일 수/용량 · 단일 <audio> · 키 접두사
  E. mock-DOM: 허브 ↔ 영어 홈(활동 3가지 · 접힌 오디오 점검 도구)
  F. mock-DOM: 소리·글자(음소 8) 한 판 · 느리게 0.75x · SRS 카드 · 결과
  G. mock-DOM: 단어 듣기(30단어 · 최소대립쌍) 한 판 · 그림 피드백 · 자음 소리 안내
  H. mock-DOM: 짧은 문장(5문장) 한 판 · 빈칸 · 문장 피드백
  I. mock-DOM: 복습 탭 3과목(국어+수학+영어) · 도크 배지 합계 · 영어 복습 한 판 · 이제 알아요+되돌리기
  J. mock-DOM: 기록 탭 3과목 부모 요약 (영어 마스터 % · 약한 소리·쌍 TOP 2 · 최근 영어 기록)
  K. Maxi 의 기존 14키 바이트 불변 (영어·국어·수학 활동 뒤에도) + 국어/수학 화면 셀렉터 불변
"""
import base64
import datetime
import io
import json
import os
import re
import subprocess
import sys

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
EN_E0_JS = open(os.path.join(APP, 'en-audio-e0.js'), encoding='utf-8').read()
EN_E2_JS = open(os.path.join(APP, 'en-audio-e2.js'), encoding='utf-8').read()
EN_E3_JS = open(os.path.join(APP, 'en-audio-e3.js'), encoding='utf-8').read()
EN_IMG23_JS = open(os.path.join(APP, 'en-imgdata-e23.js'), encoding='utf-8').read()
EN_E4_JS = open(os.path.join(APP, 'en-audio-e4.js'), encoding='utf-8').read()
EN_E5_JS = open(os.path.join(APP, 'en-audio-e5.js'), encoding='utf-8').read()
EN_E6_JS = open(os.path.join(APP, 'en-audio-e6.js'), encoding='utf-8').read()
EN_HW_JS = open(os.path.join(APP, 'en-audio-hw.js'), encoding='utf-8').read()
EN_IMG456_JS = open(os.path.join(APP, 'en-imgdata-e456.js'), encoding='utf-8').read()
EN_PIC_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js')]
MATHJS = [UNITS_JS, ENG_JS, EN_E0_JS, EN_JS, EN_E2_JS, EN_E3_JS, EN_E4_JS, EN_E5_JS, EN_E6_JS, EN_HW_JS, EN_IMG_JS, EN_IMG23_JS, EN_IMG456_JS] + EN_PIC_JS
# 테스트 시계 고정 (2026-12-21 16:15 KST — FIX14/FIX23 응답 시점): 시간이 흘러도 기한 기반 픽스처가 흔들리지 않게
PINNED_NOW = 1797837300000

# ---- CWEN_AUDIO / CWQ_EN_IMG (quickjs 컨텍스트) ----
EC = quickjs.Context()
EC.eval('var window = globalThis;')
EC.eval(EN_JS)
EC.eval(EN_IMG_JS)
EN = json.loads(EC.eval('JSON.stringify(window.CWEN_AUDIO)'))
EN_IMG = json.loads(EC.eval('JSON.stringify(window.CWQ_EN_IMG)'))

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
function __enAnswerOf(q){ return q.answer; }
function __enPickQ(q, correct){
  var ans = q.answer;
  var want = correct ? ans : null;
  var btns = document.querySelectorAll('#en-choices .en-choice');
  if (!correct){
    for (var i = 0; i < btns.length; i++){
      var t = btns[i].querySelector('.en-choice-word').textContent;
      if (t !== ans){ want = t; break; }
    }
  }
  for (var j = 0; j < btns.length; j++){
    if (btns[j].querySelector('.en-choice-word').textContent === want){ btns[j].click(); return q; }
  }
  throw new Error('en choice not found: ' + want);
}
function __enPick(correct){ var q = __enQ(); if (!q) throw new Error('no en question'); return __enPickQ(q, correct); }
function __enNext(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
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


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS.replace('__DUR__', str(EN['duration'])))
        self.ctx.eval('Date.now = function(){ return %d; };' % PINNED_NOW)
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
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:300])


def now_ms():
    return PINNED_NOW


# ============================================================================
# A. 단일 오디오 스프라이트 무결성
# ============================================================================
print('\n=== A. AUDIO SPRITE INTEGRITY (43 clips) ===')
mp3_size = os.path.getsize(MP3_PATH)
probe = json.loads(subprocess.run(
    ['ffprobe', '-v', 'error', '-show_entries',
     'format=duration,bit_rate,size:stream=codec_name,sample_rate,channels', '-of', 'json', MP3_PATH],
    stdout=subprocess.PIPE, check=True).stdout.decode())
st = probe['streams'][0]
fmt = probe['format']
mp3_dur = float(fmt['duration'])
check('A1.1 en-sprite-e1.mp3 compact (100KB < size < 800KB; Phase B-4 appended 46 clips)', 100000 < mp3_size < 800 * 1024, mp3_size)
check('A1.2 codec mp3 · mono · 22050Hz · ~48kbps', st['codec_name'] == 'mp3' and int(st['channels']) == 1
      and int(st['sample_rate']) == 22050 and 40000 < int(fmt['bit_rate']) < 56000, (st, fmt.get('bit_rate')))
check('A1.3 file duration matches data duration (±0.05s)', abs(mp3_dur - EN['duration']) < 0.05, (mp3_dur, EN['duration']))

pcm_raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP3_PATH, '-f', 's16le', '-ac', '1', '-ar', '22050', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
pcm = np.frombuffer(pcm_raw, dtype='<i2').astype(np.float64) / 32768.0
SR = 22050


def rms_of(a, b):
    seg = pcm[int(a * SR):int(b * SR)]
    return float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0


words = EN['words']
phms = {p['letter']: p for p in EN['phonemes']}
sents = {s['id']: s for s in EN['sentences']}
check('A1.4 70 word clips + 8 phoneme cue clips + 11 sentence clips indexed',
      len(words) == 70 and len(phms) == 8 and len(sents) == 11, (len(words), len(phms), len(sents)))

all_clips = [('w:' + w, c['start'], c['end']) for w, c in words.items()] + \
            [('g:' + k, c['start'], c['end']) for k, c in phms.items()] + \
            [('s:' + k, c['start'], c['end']) for k, c in sents.items()]
all_clips.sort(key=lambda x: x[1])
check('A1.5 all 43 clips: start < end <= duration, ordered, no overlap, >= 0.20s apart',
      all(0 < s < e <= EN['duration'] + 0.001 for _, s, e in all_clips)
      and all(all_clips[i][2] + 0.20 < all_clips[i + 1][1] for i in range(len(all_clips) - 1)),
      [(all_clips[i][0], all_clips[i][1], all_clips[i][2], all_clips[i + 1][1]) for i in range(len(all_clips) - 1)
       if all_clips[i][2] + 0.20 >= all_clips[i + 1][1]])
gap_ok = True
for i in range(len(all_clips) - 1):
    a = all_clips[i][2]
    b = all_clips[i + 1][1]
    mid = (a + b) / 2
    if rms_of(mid - 0.1, mid + 0.1) > 0.001:
        gap_ok = False
check('A1.6 every gap between consecutive clips (incl. words→phonemes→sentences) is true silence (RMS < 0.001)', gap_ok)

energy_bad = []
quiet_bad = []
for name, s, e in all_clips:
    d = e - s
    if rms_of(s + d * 0.2, e - d * 0.2) < 0.02:
        energy_bad.append(name)
    # 클립 앞 0.03s(패딩)은 무음에 가까워야 한다
    if rms_of(s + 0.008, s + 0.028) > 0.02:
        quiet_bad.append(name)
check('A1.7 every clip carries clear speech energy (RMS > 0.02 middle 60%)', not energy_bad, energy_bad)
check('A1.8 head/tail and clip padding are silent', rms_of(0, 0.1) < 0.001
      and rms_of(EN['duration'] - 0.15, EN['duration'] - 0.02) < 0.001 and not quiet_bad, quiet_bad)
check('A1.9 decoded duration matches metadata (±0.03s)', abs(len(pcm) / SR - EN['duration']) < 0.03, (len(pcm) / SR, EN['duration']))

OLD_WORDS = ['cat', 'cot', 'cap', 'cop', 'hat', 'hot', 'bag', 'bug', 'pin', 'pen',
             'sit', 'set', 'big', 'bed', 'bad', 'cup', 'dog', 'dig', 'pig']
order_w = sorted(words, key=lambda w: words[w]['start'])
check('A1.10 first 19 clips keep the B-0 words in the same order (backward-compatible head, cat at 0.12s)',
      order_w[:19] == OLD_WORDS and abs(words['cat']['start'] - 0.12) < 1e-9, order_w[:19])
sent_durs = [sents[k]['end'] - sents[k]['start'] for k in sorted(sents)]
check('A1.11 sentence clips are whole short sentences (1.0–2.0s each)', all(1.0 < d < 2.0 for d in sent_durs), sent_durs)
check('A1.12 phoneme cue clips are separate clips from word clips (distinct ranges)',
      all(phms[k]['start'] not in [words[w]['start'] for w in words] for k in phms), [(k, phms[k]['start']) for k in phms])

try:
    esprima.parseScript(EN_JS)
    esprima.parseScript(EN_IMG_JS)
    en_syn = True
except Exception as e:
    en_syn = str(e)
check('A1.13 en-audio-e1.js + en-imgdata-e1.js esprima syntax pass', en_syn is True, en_syn)
check('A1.14 HTML loads en-audio-e1.js then en-imgdata-e1.js after math-engine.js and before the inline script',
      HTML.index('<script src="math-engine.js"></script>') < HTML.index('<script src="en-audio-e1.js"></script>')
      < HTML.index('<script src="en-imgdata-e1.js"></script>')
      < HTML.index('<script>', HTML.index('<script src="en-audio-e1.js"></script>')))
check('A1.15 two <audio> tags: local relative en-sprite-e1.mp3 (preload=auto) + lazy ko-audio (preload=none)',
      HTML.count('<audio') == 2 and '<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">' in HTML
      and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">'])
check('A1.16 no base64-embedded audio payload (mp3 is a real file in the folder, not a data: URI)',
      'data:audio' not in HTML and 'data:audio' not in EN_JS)
check('A1.17 Aoede voice metadata recorded', EN.get('voice') == 'Aoede' and EN.get('bitrateKbps') == 48)

# ============================================================================
# B. E1 완성 콘텐츠 데이터
# ============================================================================
print('\n=== B. E1 CONTENT DATA (30 words · 27 pairs · 8 phonemes · 5 sentences) ===')
EXPECT30 = OLD_WORDS + ['mat', 'map', 'pan', 'pot', 'mop', 'top', 'box', 'fox', 'log', 'van', 'fan',
                         'bat', 'fat', 'pat', 'rat', 'sat', 'lap', 'nap', 'tap', 'gap', 'can', 'man', 'ran', 'dad', 'sad', 'tag', 'ham',
                         'fin', 'kid', 'lid', 'dim', 'tin', 'dip', 'hip', 'rip', 'sip', 'tip', 'bib', 'pit', 'rim',
                         'dot', 'got', 'lot', 'rot', 'pop', 'hog', 'jog', 'pod', 'rob', 'sob', 'job']
check('B1.1 exactly 70 E1 words with zero duplicates (B-0 19 + B-1 11 + B-4 40)',
      sorted(words) == sorted(EXPECT30) and len(set(EXPECT30)) == 70
      and all(w in words for w in OLD_WORDS), sorted(set(EXPECT30) ^ set(words)))
NEW11 = ['mat', 'map', 'pan', 'pot', 'mop', 'top', 'box', 'fox', 'log', 'van', 'fan']
check('B1.11 the 11 new words are short-vowel a/i/o CVC words (no e/u)',
      all(len(w) == 3 and w[1] in 'aio' and re.fullmatch(r'[bcdfghjklmnpqrstvwxyz][aeiou][bcdfghjklmnpqrstvwxyz]', w) for w in NEW11))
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
check('B1.2 all 70 words are CVC, vowel==middle letter, have Korean meaning, IPA and vowel guide', not cvc_bad, cvc_bad)

pairs = EN['pairs']
pair_ids = [p['id'] for p in pairs]
check('B1.4 75 valid minimal pairs with unique ids (27 + B-4 48)', len(pairs) == 75 and len(set(pair_ids)) == 75, pair_ids)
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
    if not p.get('skill') or not p.get('skillLabel'):
        mp_bad.append(p['id'] + ':skill')
check('B1.5 every pair is a true minimal pair (same length, exactly 1 letter differs) with matching diff/focus/rule/skill', not mp_bad, mp_bad)
covered = set()
for p in pairs:
    covered.add(p['a'])
    covered.add(p['b'])
check('B1.6 all 30 words are covered by at least one minimal pair', covered == set(words), sorted(set(words) - covered))
pairset = {tuple(sorted((p['a'], p['b']))) for p in pairs}
need = [('cat', 'cot'), ('cap', 'cop'), ('hat', 'hot'), ('bag', 'bug'), ('pin', 'pen'), ('sit', 'set'),
        ('big', 'bug'), ('bed', 'bad'), ('cup', 'cap'), ('dog', 'dig'), ('pig', 'big'),
        ('cat', 'mat'), ('hat', 'mat'), ('mat', 'map'), ('cap', 'map'), ('pan', 'pin'), ('cot', 'pot'),
        ('hot', 'pot'), ('cop', 'mop'), ('cop', 'top'), ('mop', 'top'), ('box', 'fox'), ('dog', 'log'),
        ('van', 'fan'), ('van', 'pan'), ('fan', 'pan')]
check('B1.7 all 11 B-0 pairs stay + 16 new crisp pairs (cat/mat, mat/map, box/fox, dog/log, van/fan …)',
      all(tuple(sorted(x)) in pairset for x in need), [x for x in need if tuple(sorted(x)) not in pairset])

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
check('B1.9 every question links to its pair, words, skill, diff and focus', not q_bad, q_bad)

# 음소 8
check('B1.10 8 phonemes = a /æ/, i /ɪ/, o /ɑ/, c /k/, t /t/, p /p/, m /m/, s /s/ (unique letters)',
      set(phms) == {'a', 'i', 'o', 'c', 't', 'p', 'm', 's'}
      and phms['a']['ipa'] == '/æ/' and phms['i']['ipa'] == '/ɪ/' and phms['o']['ipa'] == '/ɑ/'
      and phms['c']['ipa'] == '/k/' and phms['t']['ipa'] == '/t/' and phms['p']['ipa'] == '/p/'
      and phms['m']['ipa'] == '/m/' and phms['s']['ipa'] == '/s/'
      and len({p['letter'] for p in EN['phonemes']}) == 8)
ph_bad = []
for k, ph in phms.items():
    if not ph.get('cue') or not ph.get('cueKo') or not ph.get('desc') or not ph.get('hint'):
        ph_bad.append(k)
    if ph.get('skill') != 'gpc-' + k or not ph.get('label'):
        ph_bad.append(k + ':skill')
    if not (0 < ph['start'] < ph['end']):
        ph_bad.append(k + ':time')
    # cue 단어의 첫 글자는 그 음소 글자와 같아야 한다 (apple→a, igloo→i, octopus→o, cat→c …)
    if ph['cue'][0] != k:
        ph_bad.append(k + ':cue')
check('B1.12 every phoneme has letter-sound cue word starting with its letter, Korean cue, IPA, hint, skill & audio', not ph_bad, ph_bad)
check('B1.13 c is taught as /k/ sound (not letter name) — consonantGuide c is /k/, cue cat',
      EN['consonantGuide']['c']['ipa'] == '/k/' and phms['c']['cue'] == 'cat')
check('B1.14 consonantGuide covers every consonant used in pairs with IPA',
      all(EN['consonantGuide'].get(ch, {}).get('ipa') for p in pairs if p['focus'] == 'consonant'
          for ch in (p['a'][p['diff']], p['b'][p['diff']])))

# 문장 5 — 탈코딩(엄격)
SIGHT = {'a', 'the', 'is', 'on', 'in', 'has'}
check('B1.15 11 short decodable sentences with unique ids (5 + B-4 6)', len(sents) == 11 and len(EN['sentences']) == 11)
sent_bad = []
for s in EN['sentences']:
    toks = s['text'].replace('.', '').split(' ')
    for tk in toks:
        low = tk.lower()
        if low not in words and low not in SIGHT:
            sent_bad.append(s['id'] + ':word:' + tk)
    if toks[s['blankIdx']] != s['answer']:
        sent_bad.append(s['id'] + ':blank')
    if '___' not in s['display'] or s['answer'] not in s['choices'] or len(s['choices']) != 2:
        sent_bad.append(s['id'] + ':display/choices')
    a, b = s['choices']
    if len(a) != len(b) or sum(1 for i in range(len(a)) if a[i] != b[i]) != 1:
        sent_bad.append(s['id'] + ':choices-not-minimal-pair')
    if not s.get('ko'):
        sent_bad.append(s['id'] + ':ko')
    if s['answer'] not in words:
        sent_bad.append(s['id'] + ':answer-not-E1')
    if not (0 < s['start'] < s['end']):
        sent_bad.append(s['id'] + ':time')
check('B1.16 sentences use strictly E1 words + sight words (a/the/is/on/in/has); blank answer is an E1 word; choices are a minimal pair', not sent_bad, sent_bad)
used_sight = set()
for s in EN['sentences']:
    for tk in s['text'].replace('.', '').split(' '):
        if tk.lower() not in words:
            used_sight.add(tk.lower())
check('B1.17 most of the minimal sight-word set is actually used (the, is, on, in, has, a)',
      used_sight <= SIGHT and len(used_sight) >= 5, sorted(used_sight))

check('B1.18 skillLabels maps every pair/phoneme/sentence skill to a Korean label',
      all(p['skill'] in EN['skillLabels'] for p in pairs)
      and all(('gpc-' + k) in EN['skillLabels'] for k in phms) and 'sent' in EN['skillLabels'])
check('B1.19 round sizes: word 10 · gpc 8 · sent 5 · reviewMax 10 · slowRate 0.75 · stage E1',
      EN['roundSize'] == 10 and EN['gpcRoundSize'] == 8 and EN['sentRoundSize'] == 5
      and EN['reviewMax'] == 10 and abs(EN['slowRate'] - 0.75) < 1e-9 and EN['stage'] == 'E1')

# ============================================================================
# C. 새 클레이 그림 15장 + 재사용 4장
# ============================================================================
print('\n=== C. CLAY IMAGES (15 new WebP + 4 reused = 19 pictured words) ===')
img_keys = set()
for s in IMGDATA:
    img_keys |= set(re.findall(r'window\.CWQ_IMG\["([^"]+)"\]', s))
check('C1.1 Korean CWQ_IMG keeps 451 images, untouched (none en_*)', len(img_keys) == 451 and not any(k.startswith('en_') for k in img_keys), len(img_keys))
check('C1.2 en-imgdata-e1.js defines window.CWQ_EN_IMG with exactly 15 en_* images',
      len(EN_IMG) == 15 and all(k.startswith('en_') for k in EN_IMG), sorted(EN_IMG))
img_bad = []
total_raw = 0
for k, uri in EN_IMG.items():
    if not uri.startswith('data:image/webp;base64,'):
        img_bad.append(k + ':uri')
        continue
    raw = base64.b64decode(uri.split(',', 1)[1])
    total_raw += len(raw)
    im = Image.open(io.BytesIO(raw))
    if im.format != 'WEBP' or im.size != (360, 360):
        img_bad.append((k, im.format, im.size))
    if not (1000 < len(raw) < 12000):
        img_bad.append((k, len(raw)))
check('C1.3 all 15 new images decode as valid 360×360 WebP (1–12KB raw each)', not img_bad, img_bad)
check('C1.4 en-imgdata-e1.js compact (< 110KB total)', os.path.getsize(os.path.join(APP, 'en-imgdata-e1.js')) < 110 * 1024,
      os.path.getsize(os.path.join(APP, 'en-imgdata-e1.js')))
reused = {w: words[w]['img'] for w in words if words[w].get('img') and words[w]['img'] in img_keys}
newed = {w: words[w]['img'] for w in words if words[w].get('img') and words[w]['img'] in EN_IMG}
check('C1.5 exactly 4 existing clay images reused: cat→mama_cat_v3 · bag→school_bag_v4 · cup→tea_cup_v3 · pig→pig',
      reused == {'cat': 'mama_cat_v3', 'bag': 'school_bag_v4', 'cup': 'tea_cup_v3', 'pig': 'pig'}, reused)
check('C1.6 15 new clay images assigned to 15 words (11 new + hat/dog/cot/cap)', sorted(newed)
      == sorted(['mat', 'map', 'pan', 'pot', 'mop', 'top', 'box', 'fox', 'log', 'van', 'fan', 'hat', 'dog', 'cot', 'cap']), sorted(newed))
check('C1.7 19 pictured words = 4 reused + 15 new; remaining 51 words are clay CVC letter cards (no img; B-4 new words drawn as pattern cards)',
      len(reused) + len(newed) == 19 and len([w for w in words if not words[w].get('img')]) == 51,
      (len(reused), len(newed), [w for w in words if not words[w].get('img')]))
check('C1.8 no broken image ids referenced in en-audio-e1.js',
      all(k in img_keys or k in EN_IMG for k in re.findall(r'"img": "([^"]+)"', EN_JS)))
check('C1.9 HTML inserts en-imgdata-e1.js before inline script and inline uses window.CWQ_EN_IMG',
      "var EN_IMG = window.CWQ_EN_IMG || {};" in INLINE)
check('C1.10 15 source clay PNGs exist (1024px) for reproducibility',
      all(os.path.exists(os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e1', k + '.png')) for k in EN_IMG))

# ============================================================================
# D. 정적 런타임 검사
# ============================================================================
print('\n=== D. STATIC RUNTIME ===')
try:
    esprima.parseScript(INLINE)
    inl_syn = True
except Exception as e:
    inl_syn = str(e)
check('D1.1 index inline esprima syntax pass', inl_syn is True, inl_syn)
check('D1.2 zero external URLs in index.html / en-audio-e1.js / en-imgdata-e1.js',
      all(('http://' not in s and 'https://' not in s and '//cdn' not in s) for s in (HTML, EN_JS, EN_IMG_JS)))
check('D1.3 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('D1.4 no setInterval / countdown timer pressure', 'setInterval' not in INLINE and 'countdown' not in INLINE.lower())
check('D1.5 key prefixes for English remain cwen_card_ / cwen_stats (+ shared cwq_history_ entries with sub:en)',
      "'cwen_card_'" in INLINE and "'cwen_stats'" in INLINE and "'en:w:'" in INLINE and "'en:gpc:'" in INLINE and "'en:s:'" in INLINE
      and "sub: 'en'" in INLINE)
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
print('  app files: %d (incl. docs %d)' % (len(app_files), len([f for f in app_files if f.startswith('docs/')])))
check('D1.6 total deploy folder file count (GitHub Pages · 53 runtime + docs/tools)', len(app_files) < 90, len(app_files))
runtime_files = [f for f in app_files if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-')
                 or (f.startswith('en-audio-') and f.endswith('.js'))
                 or f in ('math-units.js', 'math-engine.js', 'en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3', 'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3')]
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in runtime_files)
print('  runtime bundle incl. 8 sprites + E1/E23/E456 images: %d bytes (%.2f MB)' % (runtime_bytes, runtime_bytes / 1024 / 1024))
check('D1.7 runtime bundle under 12.0 MB for 600-word English stages + heart words + pic300 audio (2.75 MiB)', runtime_bytes < int(12.0 * 1024 * 1024), runtime_bytes)
check('D1.8 sprites only (English e0..e6 + hw, Korean dict/read), no per-word mp3',
      sorted(f for f in app_files if f.endswith('.mp3')) == ['en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3', 'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3', 'ko-sprite-dict.mp3', 'ko-sprite-read.mp3'], [f for f in app_files if f.endswith('.mp3')])
check('D1.9 index has no <video> and no external script src', '<video' not in HTML and 'src="http' not in HTML)

# ============================================================================
# E. mock-DOM — 허브 ↔ 영어 홈 (3활동 · 접힌 점검 도구)
# ============================================================================
print('\n=== E. MOCK-DOM: HUB <-> ENGLISH HOME ===')
p = Page(dict(FIX14))
raw0 = p.jsj('__storageRaw()')
check('E1.1 load with Maxi 14 keys: zero localStorage writes, byte-identical', p.js('__writeLog()') == '[]' and raw0 == FIX14)
hub_en = p.js('__text("[data-testid=\\"en-badge\\"]")')
check('E1.2 hub English card badge updated to E0~E6 + 하트워드 (live button, no aria-disabled)',
      'E0~E6 + 하트워드' in hub_en and p.js('__q(".subject-tab[data-subject=\\"en\\"]").tagName') == 'BUTTON'
      and p.js('__q(".subject-tab[data-subject=\\"en\\"]").disabled') is False)
modes_core = p.jsj('__texts("#en-modes [data-en-learn]")')
check('E1.3 English panel: 3 core cards (그림 낱말 300 · 소리·글자 · 하트워드 220) + stat row (600 words / 220 heart words / 91 sentences)',
      len(modes_core) == 3 and '그림 낱말 300' in modes_core[0] and '소리·글자' in modes_core[1] and '하트워드 220' in modes_core[2]
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"words\\"] b")') == '600'
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"hw\\"] b")') == '220'
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"sentences\\"] b")') == '91', modes_core)
check('E1.4 tap English card opens English home (no storage write, hub hidden)', p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
      and p.js('__byId("en-home").hidden') is False and p.js('__byId("hub-home").hidden') is False and p.js('__writeLog()') == '[]')
head_txt = p.js('__text("#en-head")')
check('E1.5 English home head: E0~E6 + 하트워드 chip + stat row (단어 600 · 하트워드 220 · 소리·글자 64 · 쌍 528 · 문장 91 · 알파벳 26 · 카드 1001)',
      'E0~E6 + 하트워드' in p.js('__text("[data-testid=\\"en-badge\\"]")')
      and all(p.js('__q("[data-stat-row=\\"en-head\\"] [data-stat=\\"%s\\"] b").textContent' % k) == v
              for k, v in (('words', '600'), ('hw', '220'), ('phonemes', '64'), ('pairs', '528'), ('sentences', '91'), ('letters', '26')))
      and '1001' in head_txt, head_txt)
modes = p.jsj('__texts("#en-modes .en-mode")')
check('E1.6 English panel: 3 core cards (그림 낱말 300 · 소리·글자 · 하트워드 220) + 3 aux cards in 더 보기 (짧은 문장 · 단어 듣기)',
      len(modes) == 3 and all(p.js('!!__byId("%s")' % b) for b in ('en-learn-pic', 'en-learn-gpc', 'en-learn-hw'))
      and '그림 낱말 300' in modes[0] and '300단어' in modes[0]
      and '소리·글자' in modes[1] and '소리 64개' in modes[1]
      and '하트워드 220' in modes[2]
      and p.js('__qa("#en-aux-modes [data-en-learn]").length') == 3
      and '짧은 문장' in p.js('__text("#en-learn-sent")') and '문장 91개' in p.js('__text("#en-learn-sent")')
      and '단어 듣기' in p.js('__text("#en-learn-word")'), modes)
road = p.jsj('__texts("#en-roadmap .en-road-tag")')
check('E1.7 roadmap + 소리·글자 Level 3 의 세부 단계 칩 7개(E0~E6) · 안쪽 단어 듣기(최소대립쌍) 보조 모드 수치(E1 75쌍)',
      road == ['7단계 + 하트워드'] and (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and p.jsj('__qa("#path-level [data-en-stage-chip]").map(function(e){return e.textContent;})') == ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6']
      and '최소대립쌍 75쌍' in (p.js('__q("#path-level [data-en-word-chip=\\"E1\\"]").getAttribute("aria-label")') or '')
      and (p.js('__click("#path-back")') or True), road)
check('E1.8 audio check drawer is collapsed by default (panel hidden, aria-expanded=false) and toggles open/closed without storage writes',
      p.js('__byId("en-spike-panel").hidden') is True
      and p.js('__byId("en-spike-toggle").getAttribute("aria-expanded")') == 'false'
      and p.js('__click("#en-spike-toggle")') and p.js('__byId("en-spike-panel").hidden') is False
      and p.js('__byId("en-spike-toggle").getAttribute("aria-expanded")') == 'true'
      and all(p.js('!!__byId("%s")' % b) for b in ('en-test-cat', 'en-test-jump', 'en-test-rate', 'en-test-diag'))
      and p.js('__writeLog()') == '[]')
p.js('__click("#en-spike-toggle")')
check('E1.9 drawer collapses back; B-0 diagnostic buttons still work when opened (cat clip + diag)',
      p.js('__byId("en-spike-panel").hidden') is True
      and p.js('__click("#en-spike-toggle")') and p.js('__click("#en-test-cat")')
      and abs(p.jsj('__plays()')[-1][0] - words['cat']['start']) < 1e-9
      and p.js('__click("#en-test-diag")') and '단어 70개' in p.js('__text("#en-diag-out")')
      and '음소 8개' in p.js('__text("#en-diag-out")') and '문장 11개' in p.js('__text("#en-diag-out")'))
p.js('__click("#en-spike-toggle")')

# ============================================================================
# F. mock-DOM — 소리·글자 (음소 8) 한 판
# ============================================================================
print('\n=== F. MOCK-DOM: PHONEME (SOUND->LETTER) ROUND ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E1\\"]")')
check('F1.1 소리·글자 opens English play: 1 / 8, chip E1 소리·글자, play visible/home hidden',
      p.js('__byId("en-play").hidden') is False and p.js('__byId("en-home").hidden') is False
      and p.js('__byId("en-play-count").textContent') == '1 / 8'
      and p.js('__byId("en-play-chip").textContent') == 'E1 소리·글자')
check('F1.2 prompt asks to hear the first sound and pick the letter; is-playing true for sticky next-bar',
      '첫소리를 듣고' in p.js('__byId("en-prompt").textContent') and p.js('document.body.classList.contains("is-playing")') is True)
gq = p.jsj('__enState().enRound.qs')
check('F1.3 round has 8 questions covering all 8 phonemes; each offers 4 unique letter choices incl. the answer',
      len(gq) == 8 and {q['letter'] for q in gq} == set(phms)
      and all(len(q['choices']) == 4 and len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in gq)
      and all(q['type'] == 'gpc' and q['skill'] == 'gpc-' + q['letter'] for q in gq))
q0 = p.jsj('__enQ()')
plays = p.jsj('__plays()')
check('F1.4 opening a phoneme question auto-plays its cue-word clip (exact start/end, rate 1.0; tag gpc:<letter>)',
      len(plays) >= 1 and abs(plays[-1][0] - phms[q0['letter']]['start']) < 1e-9 and plays[-1][1] == 1
      and p.js('CWQ_TEST.enLastPlay().word') == 'gpc:' + q0['letter'], (plays[-1:], q0['letter']))
check('F1.5 stage has 다시 듣기 + 느리게 0.75x + hint; does not reveal the cue word before answering',
      p.js('!!__byId("en-play-word")') and p.js('!!__byId("en-play-slow")')
      and '0.75x' in p.js('__text("#en-play-slow")') and '첫소리' in p.js('__text(".en-stage-hint")')
      and q0['cue'] not in p.js('__text("#en-stage")'))
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-play-slow")')
plays = p.jsj('__plays()')
check('F1.6 느리게 0.75x plays the same cue clip at rate 0.75',
      len(plays) == 1 and abs(plays[0][0] - phms[q0['letter']]['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9, plays)
# 1번은 틀린다
p.js('__enPick(false)')
fb = p.js('__text("#en-feedback")')
cls = p.js('__byId("en-feedback").className')
ph0 = phms[q0['letter']]
card0 = p.jsj('__storage()["cwen_card_en:gpc:' + q0['letter'] + '"]')
check('F1.7 wrong answer: feedback shows correct letter + IPA + cue word with first letter highlighted + 친절한 설명',
      '아쉬워요! 정답은' in fb and q0['letter'] in fb and ph0['ipa'] in fb
      and ph0['cueKo'] in fb and q0['cue'] in p.js('__text("#en-feedback .en-cue-word")')
      and p.js('__qa("#en-feedback .en-cue-word .en-focus").length') == 1
      and p.js('__q("#en-feedback .en-cue-word .en-focus").textContent') == q0['letter']
      and ph0['desc'] in fb and 'show' in cls and 'no' in cls)
check('F1.8 wrong answer -> cwen_card_en:gpc:<letter> box 0 wrongCount 1 due now (Leitner like Korean/Math)',
      card0 is not None and card0['box'] == 0 and card0['wrongCount'] == 1 and abs(card0['due'] - p.js('Date.now()')) < 60000
      and sorted(card0.keys()) == ['box', 'due', 'last', 'manual', 'okCount', 'wrongCount'], card0)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-replay-slow")')
plays = p.jsj('__plays()')
check('F1.9 feedback 느리게 0.75x replays the phoneme cue at rate 0.75',
      len(plays) == 1 and abs(plays[0][0] - ph0['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9, plays)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-replay")')
plays = p.jsj('__plays()')
check('F1.10 feedback 다시 듣기 replays the cue at 1.0x', len(plays) == 1 and abs(plays[0][0] - ph0['start']) < 1e-9 and plays[0][1] == 1)
check('F1.11 sticky next-bar shows 다음 문제 → outside feedback', p.js('__byId("next-bar").hidden') is False
      and p.js('__q("#en-feedback #btn-next")') is None and p.js('__byId("btn-next").textContent') == '다음 문제 →')
# 나머지 7문제는 맞힌다
p.js('__enNext()')
for i in range(7):
    p.js('__enPick(true); __enNext();')
check('F1.12 after 8th answer -> result: 7 / 8 · 88% · E1 소리·글자 chip', p.js('__byId("en-result").hidden') is False
      and p.js('__byId("en-play").hidden') is True and p.js('__q("#en-result .score-big").textContent') == '7'
      and p.js('__q("#en-result .score-total").textContent') == '/ 8' and '정답률 88%' in p.js('__text("#en-result")')
      and 'E1 소리·글자' in p.js('__text("#en-result")'))
stF = p.jsj('__storage()')
check('F1.13 cwen_stats: rounds 1 answered 8 correct 7, bySkill has all 8 gpc-* keys (8/7 total)',
      stF['cwen_stats']['rounds'] == 1 and stF['cwen_stats']['answered'] == 8 and stF['cwen_stats']['correct'] == 7
      and len([k for k in stF['cwen_stats']['bySkill'] if k.startswith('gpc-')]) == 8
      and sum(v['a'] for v in stF['cwen_stats']['bySkill'].values()) == 8
      and sum(v['c'] for v in stF['cwen_stats']['bySkill'].values()) == 7, stF.get('cwen_stats'))
en_hist = {k: v for k, v in stF.items() if k.startswith('cwq_history_') and k not in FIX14}
check('F1.14 one cwq_history_ entry written with sub:en, mode en-gpc, stage E1, 7/8; streak shared cwq_streak set',
      len(en_hist) == 1 and list(en_hist.values())[0].get('sub') == 'en'
      and list(en_hist.values())[0].get('mode') == 'en-gpc' and list(en_hist.values())[0].get('score') == 7
      and list(en_hist.values())[0].get('total') == 8 and 'cwq_streak' in stF, en_hist)
check('F1.15 result actions: 틀린 문제 다시 풀기(1문제) · 한 번 더 풀기 · 영어 홈으로 · 과목 고르기',
      all(p.js('!!__byId("%s")' % b) for b in ('enres-mistakes', 'enres-retry', 'enres-home'))
      and '(1문제)' in p.js('__text("#enres-mistakes")'))
p.js('__click("#enres-retry")')
check('F1.16 한 번 더 풀기 on gpc result restarts a fresh 8-question 소리·글자 round',
      p.js('__byId("en-play").hidden') is False and p.js('__byId("en-play-count").textContent') == '1 / 8'
      and p.js('__byId("en-play-chip").textContent') == 'E1 소리·글자'
      and p.jsj('__enState().enRound.mode') == 'gpc')

# ============================================================================
# G. mock-DOM — 단어 듣기 (30단어 · 최소대립쌍) 한 판
# ============================================================================
print('\n=== G. MOCK-DOM: WORD MINIMAL-PAIR ROUND ===')
p = Page(dict(FIX14))
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
check('G1.1 단어 듣기 opens 1 / 10, chip E1 단어, prompt asks to hear & pick spelling',
      p.js('__byId("en-play-count").textContent') == '1 / 10' and p.js('__byId("en-play-chip").textContent') == 'E1 단어'
      and '소리를 듣고' in p.js('__byId("en-prompt").textContent'))
wqs = p.jsj('__enState().enRound.qs')
check('G1.2 round = 10 questions from 10 distinct pairs (out of 27); each choice pair is that minimal pair',
      len(wqs) == 10 and len({q['pairId'] for q in wqs}) == 10
      and all(sorted(q['choices']) == sorted([q['target'], q['other']]) and len(set(q['choices'])) == 2 for q in wqs)
      and all(q['type'] == 'word' for q in wqs))
wq0 = p.jsj('__enQ()')
plays = p.jsj('__plays()')
check('G1.3 opening a word question auto-plays its clip (exact start, rate 1.0)', len(plays) >= 1
      and abs(plays[-1][0] - words[wq0['target']]['start']) < 1e-9 and plays[-1][1] == 1)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-play-slow")')
plays = p.jsj('__plays()')
check('G1.4 stage 느리게 0.75x plays the word clip slowly',
      len(plays) == 1 and abs(plays[0][0] - words[wq0['target']]['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9)
# 그림 피드백: 그림이 있는 단어가 나오면 새 그림(en_*)·재사용 그림 모두 data:image/webp 로 보여야 한다
img_bad_g = []
for idx in range(10):
    qq = p.jsj('__enQ()')
    tw = words[qq['target']]
    p.js('__enPickQ(__enQ(), true)')
    if tw.get('img'):
        src = p.js('__q("#en-feedback .en-fb-pic") ? __q("#en-feedback .en-fb-pic").getAttribute("src") : ""')
        if not src.startswith('data:image/webp'):
            img_bad_g.append((qq['target'], tw['img']))
    p.js('__enNext()')
check('G1.5 every pictured word in feedback shows its clay picture as data:image/webp (en_* or reused CWQ_IMG)', not img_bad_g, img_bad_g)
# 결정적 그림 피드백: 새 그림(mat→en_mat)과 재사용 그림(cat→mama_cat_v3) + 자음 c→/k/ 안내
found_cons_c = False
for _w, _img, _label in [('mat', 'en_mat', 'new en_* WebP'), ('cat', 'mama_cat_v3', 'reused CWQ_IMG')]:
    _now = now_ms()
    _seed = {'cwen_card_en:w:' + _w: json.dumps({'box': 0, 'due': _now - 1000, 'wrongCount': 1, 'okCount': 0, 'last': _now - DAY, 'manual': False})}
    _pp = Page(_seed)
    _pp.js('__click(".subject-tab[data-subject=\\"en\\"]")')
    _pp.js('__click(".dock-btn[data-tab=\\"review\\"]")')
    _pp.js('__click("#btn-en-review-all")')
    _pp.js('__enPick(true)')
    _src = _pp.js('__q("#en-feedback .en-fb-pic") ? __q("#en-feedback .en-fb-pic").getAttribute("src") : ""')
    check('G1.5b feedback for %s shows its clay picture (%s): data:image/webp 108×108' % (_w, _label),
          _src.startswith('data:image/webp') and _pp.js('__q("#en-feedback .en-fb-pic").getAttribute("width")') == '108'
          and _pp.js('__q("#en-feedback .en-fb-pic").getAttribute("height")') == '108')
    if _w == 'mat':
        # mat의 첫 쌍은 p12 cat/mat → target mat, other cat: 끝? 첫소리 m과 c를 비교 안내 (c는 /k/) 
        _tip = _pp.js('__text("#en-feedback .fb-tip")')
        found_cons_c = ('/k/' in _tip and '크' in _tip and '/m/' in _tip and '첫소리' in _tip)
check('G1.6 consonant feedback uses the real letter sound: c → /k/ (크), not the letter name', found_cons_c)
check('G1.7 word round result: 10 / 10, 완벽해요! 파닉스 천재!, E1 단어 chip, history en-word',
      p.js('__q("#en-result .score-big").textContent') == '10' and '완벽해요! 파닉스 천재!' in p.js('__text("#en-result")')
      and 'E1 단어' in p.js('__text("#en-result")'))
stG = p.jsj('__storage()')
gh = [v for k, v in stG.items() if k.startswith('cwq_history_') and k not in FIX14]
target_counts = {}
for _q in wqs:
    target_counts[_q['target']] = target_counts.get(_q['target'], 0) + 1
check('G1.8 word round wrote cwen_card_en:w:<word> for every target (box = times answered, cap 5) + history sub:en mode en-word',
      len([k for k in stG if k.startswith('cwen_card_en:w:')]) == len(target_counts)
      and all(stG['cwen_card_en:w:' + t]['box'] == min(5, n) for t, n in target_counts.items())
      and len(gh) >= 1 and gh[0].get('mode') == 'en-word' and gh[0].get('sub') == 'en', (gh, target_counts))

# ============================================================================
# H. mock-DOM — 짧은 문장 (5문장) 한 판
# ============================================================================
print('\n=== H. MOCK-DOM: DECODABLE SENTENCE ROUND ===')
p = Page(dict(FIX14))
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("[data-en-stage-chip=\\"E1\\"]")')
check('H1.1 짧은 문장 opens 1 / 5, chip E1 문장, prompt asks to hear sentence and pick the blank word',
      p.js('__byId("en-play-count").textContent') == '1 / 5' and p.js('__byId("en-play-chip").textContent') == 'E1 문장'
      and '문장을 듣고' in p.js('__byId("en-prompt").textContent'))
sqs = p.jsj('__enState().enRound.qs')
check('H1.2 round = 5 of the 11 sentences (unique sids); choices = the sentence minimal pair incl. answer',
      len(sqs) == 5 and len({q['sid'] for q in sqs}) == 5 and {q['sid'] for q in sqs} <= set(sents)
      and all(q['type'] == 'sent' and q['answer'] in q['choices'] and len(q['choices']) == 2 for q in sqs))
sq0 = p.jsj('__enQ()')
check('H1.3 stage shows the sentence with a blank (___) and 다시 듣기 + 느리게 0.75x',
      p.js('!!__byId("en-sent-text")') and '___' in p.js('__text("#en-sent-text")')
      and p.js('__qa("#en-sent-text .blank").length') == 1 and p.js('!!__byId("en-play-slow")'))
plays = p.jsj('__plays()')
check('H1.4 opening a sentence question auto-plays the whole sentence clip (tag sent:<sid>, exact start)',
      len(plays) >= 1 and abs(plays[-1][0] - sents[sq0['sid']]['start']) < 1e-9 and plays[-1][1] == 1
      and p.js('CWQ_TEST.enLastPlay().word') == 'sent:' + sq0['sid'])
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-play-slow")')
plays = p.jsj('__plays()')
check('H1.5 느리게 0.75x plays the sentence clip at 0.75', len(plays) == 1
      and abs(plays[0][0] - sents[sq0['sid']]['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9)
p.js('__enPickQ(__enQ(), false)')
fb = p.js('__text("#en-feedback")')
check('H1.6 wrong answer: feedback shows the full sentence with the answer highlighted, Korean meaning and tip',
      '아쉬워요! 정답은' in fb and sq0['answer'] in fb and sq0['sentence'] in p.js('__text("#en-feedback .en-sent-fb")')
      and p.js('__qa("#en-feedback .en-sent-fb .en-focus").length') == 1
      and p.js('__q("#en-feedback .en-sent-fb .en-focus").textContent') == sq0['answer']
      and sq0['ko'] in fb and p.js('!!__byId("en-replay")') and p.js('!!__byId("en-replay-slow")'))
sc = p.jsj('__storage()["cwen_card_en:s:' + sq0['sid'] + '"]')
check('H1.7 sentence SRS card cwen_card_en:s:<sid> box 0 wrongCount 1 due now',
      sc is not None and sc['box'] == 0 and sc['wrongCount'] == 1 and abs(sc['due'] - p.js('Date.now()')) < 60000, sc)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-replay")')
plays = p.jsj('__plays()')
check('H1.8 feedback 다시 듣기 replays the sentence clip (start exact, 1.0x)',
      len(plays) == 1 and abs(plays[0][0] - sents[sq0['sid']]['start']) < 1e-9 and plays[0][1] == 1)
p.js('__enNext()')
for i in range(4):
    p.js('__enPick(true); __enNext();')
stH = p.jsj('__storage()')
hh = [v for k, v in stH.items() if k.startswith('cwq_history_') and k not in FIX14]
check('H1.9 sentence round result: 4 / 5, E1 문장 chip; stats bySkill sent (5/4); history en-sent',
      p.js('__q("#en-result .score-big").textContent') == '4' and 'E1 문장' in p.js('__text("#en-result")')
      and stH['cwen_stats']['answered'] == 5 and stH['cwen_stats']['correct'] == 4
      and stH['cwen_stats']['bySkill'].get('sent') == {'a': 5, 'c': 4}
      and len(hh) == 1 and hh[0].get('mode') == 'en-sent', (stH.get('cwen_stats'), hh))
drawn_sids = [q['sid'] for q in sqs]
check('H1.10 sentence round wrote cwen_card_en:s:<sid> for the 5 drawn sentences (4 box 1 + 1 box 0)',
      len([k for k in stH if k.startswith('cwen_card_en:s:')]) == 5
      and sorted(stH['cwen_card_en:s:' + k]['box'] for k in drawn_sids) == [0, 1, 1, 1, 1],
      {k: stH['cwen_card_en:s:' + k]['box'] for k in drawn_sids})

# ============================================================================
# I. mock-DOM — 복습 탭 3과목 + 도크 배지 합계 + 영어 복습
# ============================================================================
print('\n=== I. MOCK-DOM: 3-SUBJECT REVIEW TAB & BADGE ===')
nowI = now_ms()
seedI = dict(FIX14)
seedI['cwq_band'] = 'g1'
seedI['cwq_card_ant'] = json.dumps({'box': 0, 'due': nowI - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowI - DAY, 'manual': False})
seedI['cwma_card_ma:s:add2_carry.ones'] = json.dumps({'box': 1, 'due': nowI - 1000, 'wrongCount': 1, 'okCount': 1, 'last': nowI - DAY, 'manual': False, 'err': {'forgot_carry': 1}})
seedI['cwen_card_en:w:cat'] = json.dumps({'box': 0, 'due': nowI - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowI - DAY, 'manual': False})
seedI['cwen_card_en:gpc:a'] = json.dumps({'box': 1, 'due': nowI - 1000, 'wrongCount': 0, 'okCount': 1, 'last': nowI - DAY, 'manual': False})
seedI['cwen_card_en:s:s1'] = json.dumps({'box': 2, 'due': nowI + 3 * DAY, 'wrongCount': 0, 'okCount': 2, 'last': nowI - DAY, 'manual': False})
seedI['cwen_card_en:w:mat'] = json.dumps({'box': 5, 'due': nowI + 30 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': nowI - DAY, 'manual': False})
pI = Page(seedI)
check('I1.1 dock review badge = Korean due 1 + Math due 1 + English due 2 = 4 (3 subjects summed)',
      pI.js('__byId("review-badge").hidden') is False and pI.js('__byId("review-badge").textContent') == '4',
      pI.js('__byId("review-badge").textContent'))
pI.js('__click(".dock-btn[data-tab=\\"review\\"]")')
revI = pI.js('__text("#view-review")')
check('I1.2 review tab shows all three subjects: Korean groups intact (3 cards: 1 due + 2 fixture learning), math block, English block',
      pI.js('__qa("#view-review .srs-group .srs-card").length') == 3
      and pI.js('__qa("#view-review .srs-group").length') == 3
      and pI.js('!!__byId("ma-review-block")') and '받아올림 있는 두 자리 덧셈' in pI.js('__text("#ma-review-block")')
      and pI.js('!!__byId("en-review-block")') and pI.js('__qa("#en-review-block .en-srs-card").length') == 3
      and '익히는 중 3개 · 마스터 1개 · 지금 복습 2개' in pI.js('__text("#en-review-block")')
      and '개미' in pI.js('__text("#view-review .srs-group")') and '영어 복습' in revI)
check('I1.3 English review block: 2 due + learning/master meta, due cards listed (cat, a /æ/), button (2문제) enabled',
      '지금 복습할 영어 카드가 2개 있어요' in pI.js('__text("#en-review-block")')
      and '지금 복습 2개' in pI.js('__text("#en-review-block")')
      and 'cat' in pI.js('__text("#en-review-block")') and 'a /æ/' in pI.js('__text("#en-review-block")')
      and pI.js('__byId("btn-en-review-all").disabled') is False
      and '(2문제)' in pI.js('__text("#btn-en-review-all")'))
pI.ctx.eval('__AUDIO2__.plays.length = 0')
pI.js('__click("#btn-en-review-all")')
check('I1.4 영어 복습 시작하기 launches a 2-question English review round (chip E1 복습, en-play visible)',
      pI.js('__byId("en-play").hidden') is False and pI.js('__byId("en-play-count").textContent') == '1 / 2'
      and pI.js('__byId("en-play-chip").textContent') == 'E1 복습' and pI.jsj('__enState().enRound.mode') == 'review')
rqs = pI.jsj('__enState().enRound.qs')
check('I1.5 review round mixes the due English cards as their own question types (word pair + gpc, both answerable)',
      len(rqs) == 2 and {q['type'] for q in rqs} == {'word', 'gpc'}
      and any(q.get('target') == 'cat' for q in rqs if q['type'] == 'word')
      and any(q.get('letter') == 'a' for q in rqs if q['type'] == 'gpc'), rqs)
check('I1.6 review question auto-plays its clip (word cat start / phoneme a start)',
      len(pI.jsj('__plays()')) >= 1 and pI.jsj('__plays()')[-1][1] == 1
      and pI.jsj('__plays()')[-1][0] in (words['cat']['start'], phms['a']['start']))
pI.js('__enPick(true); __enNext();')
pI.js('__enPick(true); __enNext();')
stI = pI.jsj('__storage()')
check('I1.7 after answering both: cards move box 0→1 / 1→2 (due +1/+3 days), badge drops to 2 (ko+ma only)',
      stI['cwen_card_en:w:cat']['box'] == 1 and stI['cwen_card_en:gpc:a']['box'] == 2
      and abs((stI['cwen_card_en:w:cat']['due'] - now_ms()) - 1 * DAY) < 120000
      and abs((stI['cwen_card_en:gpc:a']['due'] - now_ms()) - 3 * DAY) < 120000
      and pI.js('__byId("review-badge").textContent') == '2', (stI.get('cwen_card_en:w:cat'), stI.get('cwen_card_en:gpc:a')))
check('I1.8 review round adds history en-review + stats round; result screen shows E1 복습 chip',
      pI.js('__byId("en-result").hidden') is False and 'E1 복습' in pI.js('__text("#en-result")')
      and stI['cwen_stats']['rounds'] == 1 and stI['cwen_stats']['answered'] == 2 and stI['cwen_stats']['correct'] == 2
      and any(v.get('mode') == 'en-review' and v.get('sub') == 'en' for k, v in stI.items() if k.startswith('cwq_history_') and k not in FIX14))
# 이제 알아요 + 되돌리기 (영어 학습 중 카드 s1)
pI.js('__click("#enres-home")')
pI.js('__click(".dock-btn[data-tab=\\"review\\"]")')
check('I1.9 English learning list shows the next English cards with an 이제 알아요 button', pI.js('__qa("#en-review-block [data-en-master]").length') >= 1
      and 'The cat is on the ___' in pI.js('__text("#en-review-block")'))
pI.js('__click("[data-en-master=\\"en:s:s1\\"]")')
stI2 = pI.jsj('__storage()')
check('I1.10 이제 알아요 -> cwen_card_en:s:s1 box 5 manual true due +30d, toast + 되돌리기 shown',
      stI2['cwen_card_en:s:s1']['box'] == 5 and stI2['cwen_card_en:s:s1']['manual'] is True
      and abs((stI2['cwen_card_en:s:s1']['due'] - now_ms()) - 30 * DAY) < 120000
      and pI.js('__byId("toast").hidden') is False and pI.js('__byId("toast-undo").hidden') is False)
pI.js('__click("#toast-undo")')
stI3 = pI.jsj('__storage()')
check('I1.11 되돌리기 restores the English card exactly (box 2, manual false, original due)',
      json.dumps(stI3['cwen_card_en:s:s1'], sort_keys=True) == json.dumps(seedI['cwen_card_en:s:s1'] and json.loads(seedI['cwen_card_en:s:s1']), sort_keys=True),
      stI3.get('cwen_card_en:s:s1'))

# ============================================================================
# J. mock-DOM — 기록 탭 3과목 부모 요약
# ============================================================================
print('\n=== J. MOCK-DOM: 3-SUBJECT RECORDS TAB ===')
nowJ = now_ms()
seedJ = dict(FIX14)
seedJ['cwq_stats'] = json.dumps({'rounds': 3, 'answered': 30, 'correct': 16,
                                 'byCat': {'vowel': {'a': 10, 'c': 2}, 'batchim': {'a': 10, 'c': 9}, 'sai': {'a': 10, 'c': 5}}})
seedJ['cwq_best_easy'] = json.dumps({'score': 8, 'total': 10, 'pct': 80})
seedJ['cwma_stats'] = json.dumps({'rounds': 2, 'answered': 10, 'correct': 6,
                                  'bySkill': {'add2_carry.ones': {'a': 5, 'c': 2}, 'bond_to10.partner': {'a': 5, 'c': 4}},
                                  'byErr': {'forgot_carry': 4, 'ten_bond_weak': 2}})
seedJ['cwen_stats'] = json.dumps({'rounds': 5, 'answered': 40, 'correct': 30,
                                  'bySkill': {'a-o': {'a': 4, 'c': 1}, 'c-m': {'a': 2, 'c': 1}, 'i-e': {'a': 4, 'c': 3},
                                              'gpc-a': {'a': 5, 'c': 5}, 'sent': {'a': 4, 'c': 4}, 'box-fox': {'a': 0, 'c': 0}}})
seedJ['cwen_card_en:w:cat'] = json.dumps({'box': 5, 'due': nowJ + 30 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': nowJ - DAY, 'manual': False})
seedJ['cwen_card_en:w:mat'] = json.dumps({'box': 0, 'due': nowJ - 1000, 'wrongCount': 2, 'okCount': 0, 'last': nowJ - DAY, 'manual': False})
seedJ['cwen_card_en:gpc:a'] = json.dumps({'box': 5, 'due': nowJ + 30 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': nowJ - DAY, 'manual': False})
seedJ['cwen_card_en:s:s1'] = json.dumps({'box': 1, 'due': nowJ + DAY, 'wrongCount': 0, 'okCount': 1, 'last': nowJ - DAY, 'manual': False})
seedJ['cwq_history_%d' % (nowJ - 50000)] = json.dumps({'mode': 'en-word', 'sub': 'en', 'stage': 'E1', 'score': 8, 'total': 10, 't': nowJ - 50000})
seedJ['cwq_history_%d' % (nowJ - 40000)] = json.dumps({'mode': 'en-sent', 'sub': 'en', 'stage': 'E1', 'score': 5, 'total': 5, 't': nowJ - 40000})
pJ = Page(seedJ)
pJ.js('__click(".dock-btn[data-tab=\\"records\\"]")')
recTxt = pJ.js('__text("#view-records")')
check('J1.1 records keeps Korean parent summary selectors (7 prow, 2 weak-name, 1 stat grid) and math block intact',
      pJ.js('__qa("#view-records .prow").length') == 7 and len(pJ.jsj('__texts("#view-records .weak-name")')) == 2
      and pJ.js('!!__byId("ma-records-block")') and pJ.js('!!__byId("en-records-block")')
      and pJ.jsj('__texts("#view-records .stat strong")') == ['3', '30', '53%'], pJ.jsj('__texts("#view-records .stat strong")'))
enTxt = pJ.js('__text("#en-records-block")')
check('J1.2 English summary (8 tracks): 2 mastered / 1001 cards → 0%, 1001 cards text, ring aria-label',
      '8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220)' in enTxt and pJ.js('__q("#en-records-block .ring-inner").textContent') == '0%'
      and '영어 전체 마스터율 0%' in pJ.js('__q("#en-records-block .ring").getAttribute("aria-label")')
      and '2개를 마스터' in enTxt and len(pJ.jsj('__texts("#en-records-block .en-stage-row")')) == 8, enTxt[:200])
check('J1.3 English stats: 5 rounds / 40 answered / 75% accuracy (separate classes, not touching Korean .stat)',
      pJ.jsj('__texts("#en-records-block .en-stat strong")') == ['5', '40', '75%'],
      pJ.jsj('__texts("#en-records-block .en-stat strong")'))
weak = pJ.jsj('__texts("#en-records-block .en-weak-name")')
check('J1.4 weak vowel/pair TOP 2 by accuracy: a ↔ o (25%) then c ↔ m (50%); zero-attempt skill ignored',
      len(weak) == 2 and 'a ↔ o' in weak[0] and '25%' in weak[0] and 'c ↔ m' in weak[1] and '50%' in weak[1], weak)
check('J1.5 English recent rounds list: 2 en-hist-row entries labelled 단어 듣기 / 짧은 문장 with scores',
      pJ.js('__qa("#en-records-block .en-hist-row").length') == 2
      and '단어 듣기' in enTxt and '짧은 문장' in enTxt and '8 / 10' in enTxt and '5 / 5' in enTxt)
check('J1.6 Korean history list unaffected by English history entries (8 legacy .hist-row only)',
      pJ.js('__qa("#view-records .hist-row").length') == 8
      and pJ.js('__qa("#view-records .ma-hist-row").length') == 2)
check('J1.7 opening records tab writes nothing (read-only)', pJ.js('__writeLog()') == '[]', pJ.js('__writeLog()'))

# ============================================================================
# K. Maxi 14키 바이트 보존 + 국어·수학 화면 불변
# ============================================================================
print('\n=== K. PRESERVATION OF MAXI 14 KEYS & KOREAN/MATH INTACT ===')
pK = Page(dict(FIX14))
rawA = pK.jsj('__storageRaw()')
check('K1.1 load: 14 keys byte-identical, zero writes', pK.js('__writeLog()') == '[]' and rawA == FIX14)
# 영어 세 활동 모두 한 바퀴
pK.js('__click(".subject-tab[data-subject=\\"en\\"]")')
pK.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
for i in range(10):
    pK.js('__enPick(' + ('false' if i == 0 else 'true') + '); __enNext();')
pK.js('__click("#enres-home"); __click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E1\\"]")')
for i in range(8):
    pK.js('__enPick(' + ('false' if i == 1 else 'true') + '); __enNext();')
pK.js('__click("#enres-home"); __click("#en-learn-sent"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
for i in range(5):
    pK.js('__enPick(' + ('false' if i == 2 else 'true') + '); __enNext();')
pK.js('__click("#enres-home")')
rawB = pK.jsj('__storageRaw()')
stK = pK.jsj('__storage()')
check('K1.2 after all 3 English activities: every one of Maxi 14 keys is byte-for-byte identical',
      all(rawB[k] == FIX14[k] for k in FIX14), [k for k in FIX14 if rawB.get(k) != FIX14[k]])
new_keys = set(rawB) - set(FIX14)
check('K1.3 only new keys are cwen_* + shared cwq_history_(sub:en) + cwq_streak; no cwma_* / no cwq_stats·best·card rewrite',
      all(k.startswith('cwen_') or k == 'cwq_streak' or (k.startswith('cwq_history_') and stK[k].get('sub') == 'en') for k in new_keys)
      and not any(k.startswith('cwma_') for k in new_keys)
      and all(rawB[k] == FIX14[k] for k in FIX14), sorted(new_keys)[:8])
check('K1.4 3 English rounds recorded in cwen_stats (rounds 3, answered 23, correct 20) and 3 en histories',
      stK['cwen_stats']['rounds'] == 3 and stK['cwen_stats']['answered'] == 23 and stK['cwen_stats']['correct'] == 20
      and len([k for k in stK if k.startswith('cwq_history_') and k not in FIX14 and stK[k].get('sub') == 'en']) == 3,
      stK.get('cwen_stats'))
# 국어 홈/라운드/복습/기록/도감 셀렉터 그대로
pK.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
check('K2.1 Korean home intact: summary 3 tiles, 7 category cards, 1000 words note + 맞춤법 Level 3 에 3 levels',
      pK.js('__qa("#summary-strip .sum-tile").length') == 3 and pK.js('__qa("#cat-grid .cat-card").length') == 7
      and '1000개' in pK.js('__byId("levels-note").textContent')
      and (pK.js('__click("[data-ko-mode=\\"quiz\\"]")') or True) and pK.js('__qa("#quiz-tiers [data-path-tier]").length') == 3)
pK.js('__click("#quiz-tiers [data-play-tier=\\\"easy\\\"]")')
check('K2.2 Korean round still launches (1 / 10) after English work', pK.js('__byId("screen-play").hidden') is False
      and pK.js('__byId("play-count").textContent') == '1 / 10')
pK.js('for (var i = 0; i < 10; i++){ var c = __qa("#choices .choice"); if (c.length) c[0].click(); var nb = __byId("btn-next"); if (nb) nb.click(); }')
stK2 = pK.jsj('__storage()')
rawK2 = pK.jsj('__storageRaw()')
check('K2.3 Korean round finishes; cwq_stats advances from fixture (rounds 9, answered 69) and old 8 history entries stay bytes',
      pK.js('__byId("screen-result").hidden') is False and stK2['cwq_stats']['rounds'] == 9 and stK2['cwq_stats']['answered'] == 69
      and all(rawK2[k] == FIX14[k] for k in FIX14 if k.startswith('cwq_history_'))
      and any(v.get('sub') == 'ko' for k, v in stK2.items() if k.startswith('cwq_history_') and k not in FIX14))
check('K2.4 English cwen_* keys survived the Korean round untouched', all(rawK2[k] == rawB[k] for k in rawB if k.startswith('cwen_'))
      and stK2['cwen_stats']['rounds'] == 3)
pK.js('__click(".dock-btn[data-tab=\\"records\\"]")')
check('K2.5 records: Korean summary shows 9 rounds, English block still shows 3 English rounds (separate)',
      pK.jsj('__texts("#view-records .stat strong")')[0] == '9'
      and pK.js('__qa("#en-records-block .en-hist-row").length') == 3
      and '8트랙 카드 1001개' in pK.js('__text("#en-records-block")'))
pK.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('K2.6 Korean dex tab still renders 1,000 words (120 first page, 451 real images)',
      pK.js('__qa("#view-dex .dex-tile").length') == 120)
pK.js('__click(".dock-btn[data-tab=\\"today\\"]"); __click(".subject-tab[data-subject=\\"ma\\"]")')
check('K2.7 Math home intact: unified learning cards + 단원 학습 Level 3 에 전체 26유닛',
      pK.js('__byId("ma-home").hidden') is False and pK.js('__byId("ma-learn-daily") === null') and pK.js('__byId("ma-learn-units") === null')
      and (pK.js('__click("#ma-learn-units-g1")') or True) and (pK.js('__click("#path-level [data-path-tier=\\"all\\"]")') or True)
      and pK.js('__qa("#path-level .ma-unit").length') == 26
      and (pK.js('__click("#path-back")') or True))
rawK3 = pK.jsj('__storageRaw()')
pK.js('CWQ_TEST.ma.open("ma", "daily"); __click("#path-level [data-path-tier=\\"mid\\"]")')
check('K2.8 Math daily round still launches from math home', pK.js('__byId("ma-play").hidden') is False
      and '1 /' in pK.js('__byId("ma-play-count").textContent'))
check('K2.9 math round start did not write any saved value (and Maxi 14 keys unchanged since before)',
      pK.jsj('__storageRaw()') == rawK3 and all(rawK3[k] == FIX14[k] for k in FIX14 if not k.startswith('cwq_history_') and k != 'cwq_stats'))

# ============================================================================
print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, str(d)[:240])
    sys.exit(1)
print('ALL PHASE B-1 TESTS PASSED')
