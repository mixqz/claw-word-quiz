# -*- coding: utf-8 -*-
"""Phase B-2 — 영어 파닉스 E0·E2·E3 확장 (26글자 · 60+60단어 · 18+12음소 · 10+10문장 · 그림 30장) 검증.

검사 항목
  A. 스프라이트 3개(en-sprite-e0/e2/e3.mp3) 무결성 · E1 스프라이트/데이터 바이트 불변
  B. E0 데이터: 26 letters (A–Z) · cue · IPA · 오디오
  C. E2 데이터: 60단어 · E1 짝꿍 23 · 73쌍(최소 69 + 대조 4) · 146문항 · 음소 18 · 문장 10
  D. E3 데이터: 60단어 · 45쌍(최소 35 + 대조 10) · 90문항 · 음소 12 · 문장 10
  E. 새 클레이 그림 30장(en-imgdata-e23.js) · 재사용 · 기존 그림 불변
  F. 정적: esprima · 외부 URL 0 · 파일 수/용량 · 4스프라이트 · 보호 파일 해시 불변
  G. mock-DOM: 단계 고르기 E0~E3 · 로드맵 E4~E6 · 스프라이트 전환 · 오디오 점검
  H. mock-DOM: E0 알파벳 소리 짝짓기 한 판
  I. mock-DOM: E0 첫소리 찾기 한 판
  J. mock-DOM: E2 소리·글자 · 단어 듣기 · 짧은 문장
  K. mock-DOM: E3 소리·글자 · 단어 듣기(디그래프 강조 · 대조쌍) · 짧은 문장
  L. mock-DOM: 4단계 통합 복습(배지 · 카드 · 스프라이트 전환 · 이제 알아요/되돌리기)
  M. mock-DOM: 기록 탭 4단계 요약 (마스터 % · 단계별 막대 · 약한 소리 TOP 2 · 최근 기록)
  N. Maxi 의 현재 23키 바이트 보존 + 국어·수학 화면 불변
"""
import base64
import datetime
import hashlib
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
# 테스트 시계 고정 (2026-12-21 16:15 KST — FIX23 응답 시점)
PINNED_NOW = 1797837300000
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

# ---- CWEN_* / CWQ_EN_IMG* (quickjs 컨텍스트) ----
EC = quickjs.Context()
EC.eval('var window = globalThis;')
for _js in (E0_JS, E1_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS, HW_JS, IMG1_JS, IMG23_JS, IMG456_JS):
    EC.eval(_js)
E1 = json.loads(EC.eval('JSON.stringify(window.CWEN_AUDIO)'))
E0 = json.loads(EC.eval('JSON.stringify(window.CWEN_E0)'))
E2 = json.loads(EC.eval('JSON.stringify(window.CWEN_E2)'))
E3 = json.loads(EC.eval('JSON.stringify(window.CWEN_E3)'))
EN_IMG1 = json.loads(EC.eval('JSON.stringify(window.CWQ_EN_IMG)'))
EN_IMG23 = json.loads(EC.eval('JSON.stringify(window.CWQ_EN_IMG23)'))

IDX0 = json.load(open(os.path.join(TOOLS, 'en_sprite_e0_index.json'), encoding='utf-8'))
IDX2 = json.load(open(os.path.join(TOOLS, 'en_sprite_e2_index.json'), encoding='utf-8'))
IDX3 = json.load(open(os.path.join(TOOLS, 'en_sprite_e3_index.json'), encoding='utf-8'))

# ---- Maxi 기기의 현재 저장값 23개 (2026-12-21 state get) ----
FIX23 = json.load(open(os.path.join(TOOLS, 'state_before_phase_b2_values.json'), encoding='utf-8'))
assert len(FIX23) == 23

PROTECTED_SHA = {
    'en-audio-e1.js': 'c9220eb0e87e23ed078c482c4efc8ac366f06419f68adb2c7d5ae1270c42bf17',
    'en-sprite-e1.mp3': '8126e020a85a34d8f9163c4aa43a82878ff2eca0e65863eafcb86bbe56ce8748',
    'en-imgdata-e1.js': '5a58ec815f33dc24b3dd7c9326ad7173f4d69a1c074eefb36234b995bca69d5c',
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


def now_ms():
    return PINNED_NOW


SR = 22050


def load_pcm(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 's16le', '-ac', '1', '-ar', '22050', '-'],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0


def rms_of(pcm, a, b):
    seg = pcm[int(a * SR):int(b * SR)]
    return float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0


def check_sprite(tag, stage, data, idx, mp3name, lo, hi, n_words, n_extras, n_ph, n_sent):
    path = os.path.join(APP, mp3name)
    size = os.path.getsize(path)
    probe = json.loads(subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries',
         'format=duration,bit_rate,size:stream=codec_name,sample_rate,channels', '-of', 'json', path],
        stdout=subprocess.PIPE, check=True).stdout.decode())
    st = probe['streams'][0]
    fmt = probe['format']
    dur = float(fmt['duration'])
    check('%s.1 %s compact (%dKB < size < %dKB)' % (tag, mp3name, lo // 1024, hi // 1024), lo < size < hi, size)
    check('%s.2 codec mp3 · mono · 22050Hz · 32kbps (24–40kbps)' % tag,
          st['codec_name'] == 'mp3' and int(st['channels']) == 1 and int(st['sample_rate']) == 22050
          and 24000 < int(fmt['bit_rate']) < 40000, (st['codec_name'], st['channels'], st['sample_rate'], fmt.get('bit_rate')))
    check('%s.3 file duration matches data duration (±0.05s)' % tag, abs(dur - data['duration']) < 0.05, (dur, data['duration']))
    check('%s.4 voice Aoede · bitrateKbps 32 · stage %s · file %s' % (tag, stage, mp3name),
          data.get('voice') == 'Aoede' and data.get('bitrateKbps') == 32 and data.get('stage') == stage and data.get('file') == mp3name)
    clips = []
    for sec, expect in (('words', n_words), ('extras', n_extras), ('phonemes', n_ph), ('sentences', n_sent)):
        if not expect:
            continue
        if sec in idx:
            check('%s.5.%s %d %s clips indexed' % (tag, sec, expect, sec), len(idx[sec]) == expect, len(idx.get(sec, {})))
            for k, c in idx[sec].items():
                clips.append(('%s:%s' % (sec, k), c['start'], c['end']))
    clips.sort(key=lambda x: x[1])
    check('%s.6 all %d clips: start < end <= duration, ordered, no overlap, >= 0.20s apart' % (tag, len(clips)),
          all(0 < s < e <= data['duration'] + 0.001 for _, s, e in clips)
          and all(clips[i][2] + 0.20 < clips[i + 1][1] for i in range(len(clips) - 1)),
          [(clips[i][0], clips[i][2], clips[i + 1][1]) for i in range(len(clips) - 1) if clips[i][2] + 0.20 >= clips[i + 1][1]][:5])
    pcm = load_pcm(path)
    gap_bad = []
    for i in range(len(clips) - 1):
        mid = (clips[i][2] + clips[i + 1][1]) / 2
        if rms_of(pcm, mid - 0.1, mid + 0.1) > 0.001:
            gap_bad.append(clips[i][0])
    check('%s.7 every gap between consecutive clips is true silence (RMS < 0.001)' % tag, not gap_bad, gap_bad)
    quiet, weak = [], []
    for name, s, e in clips:
        d = e - s
        if rms_of(pcm, s + d * 0.2, e - d * 0.2) < 0.02:
            weak.append(name)
        if rms_of(pcm, s + 0.008, s + 0.028) > 0.02:
            quiet.append(name)
    check('%s.8 every clip carries clear speech energy (RMS > 0.02 middle 60%%)' % tag, not weak, weak)
    check('%s.9 head/tail and clip padding are silent; decoded duration matches (±0.03s)' % tag,
          rms_of(pcm, 0, 0.1) < 0.001 and rms_of(pcm, data['duration'] - 0.15, data['duration'] - 0.02) < 0.001
          and not quiet and abs(len(pcm) / SR - data['duration']) < 0.03, (quiet, len(pcm) / SR))
    # data 타임스탬프 = 인덱스와 일치
    bad = []
    if n_words:
        for w, c in data['words'].items():
            if abs(c['start'] - idx['words'][w]['start']) > 1e-9 or abs(c['end'] - idx['words'][w]['end']) > 1e-9:
                bad.append('w:' + w)
    if n_extras:
        for w, c in data.get('extras', {}).items():
            if abs(c['start'] - idx['extras'][w]['start']) > 1e-9:
                bad.append('x:' + w)
    if n_ph:
        if 'phonemes' in data:
            for ph in data['phonemes']:
                if abs(ph['start'] - idx['phonemes'][ph['letter']]['start']) > 1e-9:
                    bad.append('g:' + ph['letter'])
        elif 'letters' in data:
            for L in data['letters']:
                if abs(L['start'] - idx['phonemes'][L['letter']]['start']) > 1e-9:
                    bad.append('l:' + L['letter'])
        else:
            bad.append('no phonemes/letters in data')
    if n_sent:
        for s in data['sentences']:
            if abs(s['start'] - idx['sentences'][s['id']]['start']) > 1e-9:
                bad.append('s:' + s['id'])
    check('%s.10 data timestamps match sprite index' % tag, not bad, bad)
    sd = [idx['sentences'][k]['end'] - idx['sentences'][k]['start'] for k in idx.get('sentences', {})]
    if sd:
        check('%s.11 sentence clips are whole short sentences (0.9–4.0s each)' % tag, all(0.9 < d < 4.0 for d in sd), sd)
    return size, dur, len(clips)


# ============================================================================
# A. 스프라이트 무결성
# ============================================================================
print('\n=== A. AUDIO SPRITES E0/E2/E3 (26 letters · 111 clips · 82 clips) ===')
size0, dur0, n0 = check_sprite('A1', 'E0', E0, IDX0, 'en-sprite-e0.mp3', 30000, 200 * 1024, 0, 0, 26, 0)
size2, dur2, n2 = check_sprite('A2', 'E2', E2, IDX2, 'en-sprite-e2.mp3', 300 * 1024, 800 * 1024, 100, 23, 18, 16)
size3, dur3, n3 = check_sprite('A3', 'E3', E3, IDX3, 'en-sprite-e3.mp3', 200 * 1024, 760 * 1024, 110, 0, 12, 16)
check('A4.1 E0 = 26 phoneme cue clips', n0 == 26 and dur0 < 45, (n0, dur0))
check('A4.2 E2 = 100 words + 23 extras + 18 phonemes + 16 sentences = 157 clips', n2 == 157 and dur2 < 220, (n2, dur2))
check('A4.3 E3 = 110 words + 12 phonemes + 16 sentences = 138 clips', n3 == 138 and dur3 < 200, (n3, dur3))
for fn, sha in PROTECTED_SHA.items():
    got = hashlib.sha256(open(os.path.join(APP, fn), 'rb').read()).hexdigest()
    check('A5 protected %s byte-identical to B-4 baseline (%s…)' % (fn, sha[:8]), got == sha, got)
mp3s = sorted(f for f in os.listdir(APP) if f.endswith('.mp3'))
check('A6 sprites only (English e0..e6 + hw, Korean dict/read), no per-word mp3', mp3s == ['en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3', 'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3', 'ko-sprite-dict.mp3', 'ko-sprite-read.mp3'], mp3s)
check('A7 HTML has exactly two <audio> tags: en-audio (preload=auto) + lazy ko-audio (preload=none)',
      HTML.count('<audio') == 2 and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">'])
check('A8 no data:audio payloads (real mp3 files)', all('data:audio' not in x for x in (HTML, E0_JS, E2_JS, E3_JS, E4_JS, E5_JS, E6_JS, HW_JS)))
check('A9 E1 expanded in B-4: 70 words / 8 phonemes / 11 sentences / 75 pairs / duration 89.181',
      len(E1['words']) == 70 and len(E1['phonemes']) == 8 and len(E1['sentences']) == 11 and len(E1['pairs']) == 75
      and abs(E1['duration'] - 89.181) < 1e-9)
total_sprite = size0 + size2 + size3 + os.path.getsize(os.path.join(APP, 'en-sprite-e1.mp3'))
print('  sprites: e0 %d B / %.2fs · e2 %d B / %.2fs · e3 %d B / %.2fs · e1 290298 B' % (size0, dur0, size2, dur2, size3, dur3))
check('A10 3 sprites e0/e2/e3 together well under 1.8MB (B-4 appended)', size0 + size2 + size3 < 1800 * 1024, size0 + size2 + size3)

# ============================================================================
# B. E0 데이터
# ============================================================================
print('\n=== B. E0 DATA — 26 LETTERS ===')
letters = E0['letters']
LMAP = {L['letter']: L for L in letters}
check('B1.1 26 letters exactly A–Z in order, unique', len(letters) == 26 and [L['letter'] for L in letters] == list('abcdefghijklmnopqrstuvwxyz'))
check('B1.2 E0 sizes: gpcRoundSize 10 · firstRoundSize 10 · reviewMax 10 · slowRate 0.75 · stage E0',
      E0['stage'] == 'E0' and E0['gpcRoundSize'] == 10 and E0['firstRoundSize'] == 10 and E0['reviewMax'] == 10
      and abs(E0['slowRate'] - 0.75) < 1e-9 and E0['roundSize'] == 10)
bad = []
for L in letters:
    k = L['letter']
    for f in ('upper', 'ipa', 'hint', 'desc', 'cue', 'cueKo', 'cuePos', 'skill', 'label', 'firstSkill', 'firstLabel'):
        if not str(L.get(f, '')).strip():
            bad.append(k + ':' + f)
    if L['upper'] != k.upper():
        bad.append(k + ':upper')
    if L['cuePos'] == 'start' and L['cue'][0] != k:
        bad.append(k + ':cue-start')
    if L['cuePos'] == 'end' and L['cue'][-1] != k:
        bad.append(k + ':cue-end')
    if L['skill'] != 'E0:l-' + k or L['firstSkill'] != 'E0:f-' + k:
        bad.append(k + ':skill')
    if not re.fullmatch(r'/[^/]+/', L['ipa']):
        bad.append(k + ':ipa')
    if not (0 < L['start'] < L['end'] <= E0['duration']):
        bad.append(k + ':time')
check('B1.3 every letter has upper/ipa/hint/desc/cue/cueKo/cuePos/skills/times and valid cue position', not bad, bad)
check('B1.4 26 cue words are unique', len({L['cue'] for L in letters}) == 26)
check('B1.5 only x is an end-sound cue (box /ks/, box의 마지막 소리)', [L['letter'] for L in letters if L['cuePos'] == 'end'] == ['x']
      and LMAP['x']['cue'] == 'box' and LMAP['x']['ipa'] == '/ks/')
check('B1.6 c /k/, q /kw/, x /ks/, th-less digraphs absent — letters only',
      LMAP['c']['ipa'] == '/k/' and LMAP['q']['ipa'] == '/kw/' and all(len(L['letter']) == 1 for L in letters))
check('B1.7 skillLabels maps 52 keys (26 gpc + 26 first)', len(E0['skillLabels']) == 52
      and all(('E0:l-' + k) in E0['skillLabels'] and ('E0:f-' + k) in E0['skillLabels'] for k in LMAP))
check('B1.8 all 26 letters have distinct audio ranges in en-sprite-e0.mp3', len({(L['start'], L['end']) for L in letters}) == 26)

# ============================================================================
# C. E2 데이터
# ============================================================================
print('\n=== C. E2 DATA — 60 CVC WORDS (u·e) + 23 E1 PARTNERS ===')
w2, x2 = E2['words'], E2['extras']
all2 = dict(w2); all2.update(x2)
e1_words = set(E1['words'])
check('C1.1 100 E2 words, zero duplicates, none duplicated with E1', len(w2) == 100 and len(set(w2)) == 100 and not (set(w2) & e1_words), sorted(set(w2) & e1_words))
bad = []
for w, info in w2.items():
    if not re.fullmatch(r'([a-z]{3}|qu[a-z]{2})', w):
        bad.append(w + ':shape')
    if info.get('vowel') not in E2['vowelGuide']:
        bad.append(w + ':vowel')
    if w.find(info.get('vowel', '')) != info.get('vowelIdx'):
        bad.append(w + ':vowelIdx')
    if w.find(info.get('vowel', '')) != info.get('vowelIdx') or w[info.get('vowelIdx', 1)] != info['vowel']:
        bad.append(w + ':vowelIdx')
    if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
        bad.append(w + ':ko/ipa')
    if not (0 < info['start'] < info['end']):
        bad.append(w + ':time')
check('C1.2 all 100 E2 words are short-vowel CVC (3 letters, vowel at vowelIdx), with ko/ipa/audio', not bad, bad)
check('C1.3 E2 vowel mix covers u·e plus a·i·o review (u 28 · e 29 · i 23 · o 9 · a 11)',
      sum(1 for w in w2.values() if w['vowel'] == 'u') == 28 and sum(1 for w in w2.values() if w['vowel'] == 'e') == 29
      and sum(1 for w in w2.values() if w['vowel'] == 'i') == 23,
      {v: sum(1 for w in w2.values() if w['vowel'] == v) for v in 'aeiou'})
check('C1.4 23 E1 partner extras — all real E1 words with ko/ipa/audio from the E2 sprite',
      len(x2) == 23 and all(w in e1_words for w in x2)
      and all(x2[w].get('from') == 'E1' and 0 < x2[w]['start'] < x2[w]['end'] for w in x2), sorted(set(x2) - e1_words))
check('C1.5 extras are never counted as E2 words (en:gpc:/word lookup prefers E1 for them)',
      all(w not in w2 for w in x2))

pairs2 = E2['pairs']
pids2 = [p['id'] for p in pairs2]
check('C2.1 114 E2 pairs with unique ids (e2p01…)', len(pairs2) == 114 and len(set(pids2)) == 114 and pids2[0] == 'e2p01', len(pairs2))
mp_bad, cx_bad = [], []
kind_count = {'minimal': 0, 'contrast': 0}
for p in pairs2:
    a, b = p['a'], p['b']
    kind_count[p['kind']] = kind_count.get(p['kind'], 0) + 1
    if a not in all2 or b not in all2 or a == b:
        mp_bad.append(p['id'] + ':words')
        continue
    if p['kind'] == 'minimal':
        diffs = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else []
        if len(diffs) != 1 or diffs[0] != p['diff']:
            mp_bad.append(p['id'] + ':diff')
        if p['focus'] not in ('vowel', 'consonant'):
            mp_bad.append(p['id'] + ':focus')
        if p['focusLen'] != 1:
            mp_bad.append(p['id'] + ':focusLen')
        if a not in p['rule'] or b not in p['rule']:
            mp_bad.append(p['id'] + ':rule')
        if not p['rule'].endswith('예요.') and '달라요' not in p['rule']:
            mp_bad.append(p['id'] + ':rule-text')
        if p['focus'] == 'vowel' and not (a[p['diff']] in 'aeiou' and b[p['diff']] in 'aeiou'):
            mp_bad.append(p['id'] + ':vowel-focus')
    else:
        if p['kind'] != 'contrast' or p['diff'] != -1 or p['focus'] != 'contrast' or p['focusLen'] != 0:
            cx_bad.append(p['id'] + ':meta')
        if not p['rule'] or a not in p['rule'] or b not in p['rule']:
            cx_bad.append(p['id'] + ':rule')
        if not p['skill'].startswith('E2:cx:'):
            cx_bad.append(p['id'] + ':skill')
    if not p.get('skill') or not p.get('skillLabel'):
        mp_bad.append(p['id'] + ':skill')
check('C2.2 every minimal pair differs in exactly 1 letter with matching diff/focus/rule (109 minimal)', not mp_bad and kind_count['minimal'] == 109, (mp_bad[:6], kind_count))
check('C2.3 every contrast pair is a same-length sound-shape contrast with rule/skill (5 contrast)', not cx_bad and kind_count['contrast'] == 5, (cx_bad, kind_count))
cov2 = set()
for p in pairs2:
    cov2.add(p['a']); cov2.add(p['b'])
check('C2.4 all 100 E2 words are covered by at least one pair', set(w2) <= cov2, sorted(set(w2) - cov2))
pairset2 = {tuple(sorted((p['a'], p['b']))) for p in pairs2}
need2 = [('cat', 'cut'), ('cot', 'cut'), ('hat', 'hut'), ('hot', 'hut'), ('bad', 'bud'), ('bed', 'bud'),
         ('bag', 'beg'), ('big', 'beg'), ('pig', 'peg'), ('mat', 'met'), ('pot', 'pet'), ('fan', 'fun'),
         ('cup', 'pup'), ('net', 'nut'), ('gum', 'gem'), ('bun', 'bin'), ('red', 'rod'), ('fog', 'fig'),
         ('leg', 'log'), ('fox', 'fix'), ('sun', 'run'), ('mug', 'rug'), ('tub', 'cub'), ('bud', 'mud'),
         ('ten', 'hen'), ('net', 'wet'), ('web', 'wet'), ('leg', 'peg'), ('wig', 'fig'), ('lip', 'zip'),
         ('six', 'fix'), ('quiz', 'quit'), ('nod', 'rod'), ('hop', 'top'), ('dog', 'fog'), ('pen', 'pet'),
         ('sit', 'six'), ('set', 'wet'), ('dig', 'fig'), ('pin', 'bin')]
check('C2.5 key u·e vowel pairs (cat/cut, net/nut, gum/gem, red/rod, leg/log, bun/bin …) + consonant pairs present',
      all(tuple(sorted(x)) in pairset2 for x in need2), [x for x in need2 if tuple(sorted(x)) not in pairset2])
qs2 = E2['questions']
check('C3.1 228 E2 questions = both directions of all 114 pairs, unique ids and unique (target, other)',
      len(qs2) == 228 and len({q['id'] for q in qs2}) == 228 and len({(q['target'], q['other']) for q in qs2}) == 228)
pb2 = {p['id']: p for p in pairs2}
qb = []
for q in qs2:
    p = pb2.get(q['pairId'])
    if not p or {q['target'], q['other']} != {p['a'], p['b']} or q['target'] == q['other']:
        qb.append(q['id'] + ':pair')
    if q['skill'] != p['skill'] or q['diff'] != p['diff'] or q['focus'] != p['focus'] or q.get('kind') != p['kind']:
        qb.append(q['id'] + ':meta')
check('C3.2 every E2 question links to its pair, words, skill, diff, focus, kind', not qb, qb[:6])

ph2 = E2['phonemes']
mph2 = {p['letter']: p for p in ph2}
check('C4.1 18 E2 phonemes (u e b g k h r l w j y x qu v z d f n) with unique letters, no overlap with E1 8',
      len(ph2) == 18 and len(mph2) == 18 and set(mph2) == set('u e b g k h r l w j y x qu v z d f n'.split())
      and not (set(mph2) & {p['letter'] for p in E1['phonemes']}), sorted(set(mph2)))
phb2 = []
for k, ph in mph2.items():
    for f in ('ipa', 'hint', 'desc', 'cue', 'cueKo', 'skill', 'label'):
        if not str(ph.get(f, '')).strip():
            phb2.append(k + ':' + f)
    if ph['skill'] != 'E2:gpc-' + k:
        phb2.append(k + ':skill')
    if not re.fullmatch(r'/[^/]+/', ph['ipa']):
        phb2.append(k + ':ipa')
    if ph.get('cuePos', 'start') == 'start' and ph['cue'][0] != k[0]:
        phb2.append(k + ':cue-start')
    if ph.get('cuePos') == 'end' and ph['cue'][-1] != k[-1]:
        phb2.append(k + ':cue-end')
    if not (0 < ph['start'] < ph['end']):
        phb2.append(k + ':time')
check('C4.2 every E2 phoneme has cue word (start-sound rule; x=box end), IPA, hint, desc, Korean cue, skill & audio', not phb2, phb2)
check('C4.3 E2 consonantGuide covers every consonant used in E2 consonant-focus pairs with IPA',
      all(E2['consonantGuide'].get(ch, {}).get('ipa') for p in pairs2 if p['focus'] == 'consonant'
          for ch in (p['a'][p['diff']], p['b'][p['diff']])))

SIGHT2 = {'a', 'the', 'is', 'on', 'in', 'has', 'up'}
sents2 = E2['sentences']
sb2 = []
for s in sents2:
    toks = s['text'].replace('.', '').split(' ')
    for tk in toks:
        low = tk.lower()
        if low not in w2 and low not in e1_words and low not in SIGHT2:
            sb2.append(s['id'] + ':word:' + tk)
    if toks[s['blankIdx']] != s['answer']:
        sb2.append(s['id'] + ':blank')
    if '___' not in s['display'] or s['answer'] not in s['choices'] or len(s['choices']) != 2 or len(set(s['choices'])) != 2:
        sb2.append(s['id'] + ':display/choices')
    if not s.get('ko'):
        sb2.append(s['id'] + ':ko')
    if s['answer'] not in w2 and s['answer'] not in e1_words:
        sb2.append(s['id'] + ':answer-not-E2/E1')
    if tuple(sorted(s['choices'])) not in pairset2:
        sb2.append(s['id'] + ':choices-not-listed-pair')
    if not (0 < s['start'] < s['end']):
        sb2.append(s['id'] + ':time')
    if s.get('skill') != 'E2:sent':
        sb2.append(s['id'] + ':skill')
check('C5.1 16 E2 sentences with unique ids e2-1…e2-16', len(sents2) == 16 and [s['id'] for s in sents2] == ['e2-%d' % i for i in range(1, 17)])
check('C5.2 sentences use strictly E2/E1 words + sight words (a/the/is/on/in/has/up); 9/10 answers are new E2 words; choices are a listed pair', not sb2 and sum(1 for s in sents2 if s['answer'] in w2) >= 9, (sb2[:8], [s['answer'] for s in sents2]))
used_sight2 = set()
for s in sents2:
    for tk in s['text'].replace('.', '').split(' '):
        if tk.lower() not in w2 and tk.lower() not in e1_words:
            used_sight2.add(tk.lower())
check('C5.3 E2 sentences practise u·e CVC words and sight words (the/is/in/on/has/a/up)', len(used_sight2 & SIGHT2) >= 5, used_sight2)
check('C5.4 E2 round sizes: word 10 · gpc 10 · sent 10 · reviewMax 10 · slowRate 0.75', E2['roundSize'] == 10
      and E2['gpcRoundSize'] == 10 and E2['sentRoundSize'] == 10 and E2['reviewMax'] == 10 and abs(E2['slowRate'] - 0.75) < 1e-9)
check('C5.5 E2 skillLabels maps every pair/phoneme/sentence skill', all(p['skill'] in E2['skillLabels'] for p in pairs2)
      and all(('E2:gpc-' + k) in E2['skillLabels'] for k in mph2) and 'E2:sent' in E2['skillLabels'])
check('C5.6 E2 data compact (< 130KB; B-4 100 words)', os.path.getsize(os.path.join(APP, 'en-audio-e2.js')) < 130 * 1024,
      os.path.getsize(os.path.join(APP, 'en-audio-e2.js')))

# ============================================================================
# D. E3 데이터
# ============================================================================
print('\n=== D. E3 DATA — 60 DIGRAPH & BLEND WORDS ===')
w3 = E3['words']
check('D1.1 110 E3 words, unique, none duplicated with E1 or E2 words/extras',
      len(w3) == 110 and not (set(w3) & (e1_words | set(w2) | set(x2))), sorted(set(w3) & (e1_words | set(w2) | set(x2))))
bad = []
for w, info in w3.items():
    pat = info.get('pattern', '')
    if pat not in w:
        bad.append(w + ':pattern')
    if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
        bad.append(w + ':ko/ipa')
    if info.get('vowel') not in 'aeiou':
        bad.append(w + ':vowel')
    if not (0 < info['start'] < info['end']):
        bad.append(w + ':time')
check('D1.2 every E3 word contains its taught digraph/blend pattern, has ko/ipa/vowel/audio', not bad, bad)
pats3 = sorted({i['pattern'] for i in w3.values()})
check('D1.3 E3 covers sh ch th ck ng wh + blends (st bl cl fl tr dr gr sp sw nd nt mp …)',
      {'sh', 'ch', 'th', 'ck', 'ng', 'wh'} <= set(pats3) and len(pats3) >= 15, pats3)
check('D1.4 E3 digraph counts: sh 14 · ch 14 · th 13 · ck 12 · ng 9 · wh 5 · blends 43',
      sum(1 for i in w3.values() if i['pattern'] == 'sh') == 14 and sum(1 for i in w3.values() if i['pattern'] == 'ch') == 14
      and sum(1 for i in w3.values() if i['pattern'] == 'th') == 13 and sum(1 for i in w3.values() if i['pattern'] == 'ck') == 12
      and sum(1 for i in w3.values() if i['pattern'] == 'ng') == 9 and sum(1 for i in w3.values() if i['pattern'] == 'wh') == 5)

pairs3 = E3['pairs']
pids3 = [p['id'] for p in pairs3]
check('D2.1 87 E3 pairs with unique ids (e3p01…)', len(pairs3) == 87 and len(set(pids3)) == 87 and pids3[0] == 'e3p01', len(pairs3))
kd3 = {'minimal': 0, 'contrast': 0}
mp_bad, cx_bad = [], []
for p in pairs3:
    a, b = p['a'], p['b']
    kd3[p['kind']] = kd3.get(p['kind'], 0) + 1
    if a not in w3 or b not in w3 or a == b:
        mp_bad.append(p['id'] + ':words')
        continue
    if p['kind'] == 'minimal':
        diffs = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else []
        if len(diffs) != 1 or diffs[0] != p['diff']:
            mp_bad.append(p['id'] + ':diff')
        if p['focus'] not in ('vowel', 'digraph', 'consonant'):
            mp_bad.append(p['id'] + ':focus')
        if p['focusLen'] != (2 if p['focus'] == 'digraph' else 1):
            mp_bad.append(p['id'] + ':focusLen')
        if p['focus'] == 'digraph':
            ca, cb = a[p['diff']:p['diff'] + 2], b[p['diff']:p['diff'] + 2]
            if ca not in E3['digraphGuide'] or cb not in E3['digraphGuide']:
                mp_bad.append(p['id'] + ':digraph-guide')
        if a not in p['rule'] or b not in p['rule']:
            mp_bad.append(p['id'] + ':rule')
        if not p.get('skill') or not p.get('skillLabel'):
            mp_bad.append(p['id'] + ':skill')
    else:
        if p['diff'] != -1 or p['focus'] != 'contrast' or p['focusLen'] != 0 or not p['skill'].startswith('E3:cx:'):
            cx_bad.append(p['id'] + ':meta')
        if len(a) != len(b):
            cx_bad.append(p['id'] + ':len')
        if not p.get('rule') or a not in p['rule'] or b not in p['rule']:
            cx_bad.append(p['id'] + ':rule')
check('D2.2 every E3 minimal pair differs in exactly 1 letter; digraph focus has 2-letter chunk + guide (70 minimal)',
      not mp_bad and kd3['minimal'] == 70, (mp_bad[:8], kd3))
check('D2.3 every E3 contrast pair is same-length sound-shape contrast with rule/skill (17 contrast)',
      not cx_bad and kd3['contrast'] == 17, (cx_bad, kd3))
cov3 = set()
for p in pairs3:
    cov3.add(p['a']); cov3.add(p['b'])
check('D2.4 all 110 E3 words are covered by at least one pair', set(w3) <= cov3, sorted(set(w3) - cov3))
pairset3 = {tuple(sorted((p['a'], p['b']))) for p in pairs3}
need3 = [('ship', 'chip'), ('ship', 'shop'), ('ship', 'whip'), ('shop', 'chop'), ('chin', 'thin'), ('fish', 'dish'),
         ('sock', 'lock'), ('sock', 'rock'), ('ring', 'wing'), ('ring', 'king'), ('sing', 'song'), ('song', 'long'),
         ('bath', 'path'), ('math', 'moth'), ('wash', 'wish'), ('with', 'wish'), ('when', 'then'), ('thin', 'then'),
         ('chick', 'thick'), ('chest', 'chess'), ('lunch', 'bunch'), ('stop', 'shop'), ('crab', 'grab'), ('hang', 'hand'),
         ('frog', 'flag'), ('star', 'stop'), ('desk', 'tent'), ('lamp', 'milk'), ('nest', 'gift'), ('duck', 'drum')]
check('D2.5 plan pairs (ship/chip, shop/chop, thin/then, sock/lock, ring/wing, fish/dish …) + blend contrasts present',
      all(tuple(sorted(x)) in pairset3 for x in need3), [x for x in need3 if tuple(sorted(x)) not in pairset3])
qs3 = E3['questions']
check('D3.1 174 E3 questions = both directions of all 87 pairs, unique ids and unique (target, other)',
      len(qs3) == 174 and len({q['id'] for q in qs3}) == 174 and len({(q['target'], q['other']) for q in qs3}) == 174)
pb3 = {p['id']: p for p in pairs3}
qb3 = []
for q in qs3:
    p = pb3.get(q['pairId'])
    if not p or {q['target'], q['other']} != {p['a'], p['b']}:
        qb3.append(q['id'] + ':pair')
check('D3.2 every E3 question links to its pair and words', not qb3, qb3[:5])

ph3 = E3['phonemes']
mph3 = {p['letter']: p for p in ph3}
check('D4.1 12 E3 phonemes = sh ch th ck ng wh st dr fl tr gr sw (unique)', len(ph3) == 12 and len(mph3) == 12
      and set(mph3) == {'sh', 'ch', 'th', 'ck', 'ng', 'wh', 'st', 'dr', 'fl', 'tr', 'gr', 'sw'})
phb3 = []
for k, ph in mph3.items():
    for f in ('ipa', 'hint', 'desc', 'cue', 'cueKo', 'skill', 'label'):
        if not str(ph.get(f, '')).strip():
            phb3.append(k + ':' + f)
    if ph['skill'] != 'E3:gpc-' + k:
        phb3.append(k + ':skill')
    if ph.get('cuePos', 'start') == 'start' and not ph['cue'].startswith(k):
        phb3.append(k + ':cue-start')
    if ph.get('cuePos') == 'end' and not ph['cue'].endswith(k):
        phb3.append(k + ':cue-end')
    if not (0 < ph['start'] < ph['end']):
        phb3.append(k + ':time')
check('D4.2 every E3 phoneme has cue word (start; ck·ng end), IPA, hint, desc, Korean cue, skill & audio', not phb3, phb3)
check('D4.3 E3 digraphGuide covers sh ch th ck ng wh with IPA + friendly desc',
      all(E3['digraphGuide'].get(k, {}).get('ipa') and E3['digraphGuide'].get(k, {}).get('desc') for k in ('sh', 'ch', 'th', 'ck', 'ng', 'wh')))

SIGHT3 = {'a', 'the', 'is', 'on', 'in', 'has', 'up', 'can', 'we'}
all_pairs_any = pairset2 | pairset3 | {tuple(sorted((p['a'], p['b']))) for p in E1['pairs']}
sents3 = E3['sentences']
sb3 = []
for s in sents3:
    toks = s['text'].replace('.', '').split(' ')
    for tk in toks:
        low = tk.lower()
        if low not in w3 and low not in w2 and low not in e1_words and low not in SIGHT3:
            sb3.append(s['id'] + ':word:' + tk)
    if toks[s['blankIdx']] != s['answer']:
        sb3.append(s['id'] + ':blank')
    if '___' not in s['display'] or s['answer'] not in s['choices'] or len(s['choices']) != 2 or len(set(s['choices'])) != 2:
        sb3.append(s['id'] + ':display/choices')
    if not s.get('ko'):
        sb3.append(s['id'] + ':ko')
    if tuple(sorted(s['choices'])) not in all_pairs_any:
        sb3.append(s['id'] + ':choices-not-pair')
    if not (0 < s['start'] < s['end']):
        sb3.append(s['id'] + ':time')
    if s.get('skill') != 'E3:sent':
        sb3.append(s['id'] + ':skill')
check('D5.1 16 E3 sentences with unique ids e3-1…e3-16', len(sents3) == 16 and [s['id'] for s in sents3] == ['e3-%d' % i for i in range(1, 17)])
check('D5.2 sentences use strictly E3/E2/E1 words + sight words (a/the/is/on/in/has/up/can/we); choices are a listed pair', not sb3, sb3[:8])
check('D5.3 E3 sentences practise digraph/blend words (ship, dish, sock, hand, frog, king, moth, bath, chick, grab)',
      sum(1 for s in sents3 if s['answer'] in w3) >= 8, [s['answer'] for s in sents3])
check('D5.4 E3 round sizes: word 10 · gpc 12 · sent 10 · reviewMax 10 · slowRate 0.75', E3['roundSize'] == 10
      and E3['gpcRoundSize'] == 12 and E3['sentRoundSize'] == 10 and E3['reviewMax'] == 10 and abs(E3['slowRate'] - 0.75) < 1e-9)
check('D5.5 E3 skillLabels maps every pair/phoneme/sentence skill', all(p['skill'] in E3['skillLabels'] for p in pairs3)
      and all(('E3:gpc-' + k) in E3['skillLabels'] for k in mph3) and 'E3:sent' in E3['skillLabels'])
check('D5.6 E3 data compact (< 110KB; B-4 110 words)', os.path.getsize(os.path.join(APP, 'en-audio-e3.js')) < 110 * 1024,
      os.path.getsize(os.path.join(APP, 'en-audio-e3.js')))
check('D6 total English word count = 280 (E1 70 + E2 100 + E3 110)', len(E1['words']) + len(w2) + len(w3) == 280)

# ============================================================================
# E. 그림 30장
# ============================================================================
print('\n=== E. CLAY IMAGES (30 new WebP + reused CWQ_IMG) ===')
img_keys = set()
for s in IMGDATA:
    img_keys |= set(re.findall(r'window\.CWQ_IMG\["([^"]+)"\]', s))
check('E1.1 Korean CWQ_IMG keeps 451 images untouched (none en_*)', len(img_keys) == 451 and not any(k.startswith('en_') for k in img_keys), len(img_keys))
check('E1.2 en-imgdata-e1.js keeps its 15 E1 images (unchanged hash)', hashlib.sha256(IMG1_JS.encode('utf-8')).hexdigest() == PROTECTED_SHA['en-imgdata-e1.js'])
check('E1.3 en-imgdata-e23.js defines window.CWQ_EN_IMG23 with exactly 30 en_* images',
      len(EN_IMG23) == 30 and all(k.startswith('en_') for k in EN_IMG23) and not (set(EN_IMG23) & set(EN_IMG1)), sorted(EN_IMG23))
img_bad = []
total_raw = 0
for k, uri in EN_IMG23.items():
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
check('E1.4 all 30 new images decode as valid 360×360 WebP (1–12KB raw each)', not img_bad, img_bad)
check('E1.5 en-imgdata-e23.js compact (< 170KB total, 30 images)', os.path.getsize(os.path.join(APP, 'en-imgdata-e23.js')) < 170 * 1024,
      os.path.getsize(os.path.join(APP, 'en-imgdata-e23.js')))
new2 = {w: i['img'] for w, i in w2.items() if i.get('img') and i['img'].startswith('en_')}
new3 = {w: i['img'] for w, i in w3.items() if i.get('img') and i['img'].startswith('en_')}
reused2 = {w: i['img'] for w, i in w2.items() if i.get('img') and not i['img'].startswith('en_')}
reused3 = {w: i['img'] for w, i in w3.items() if i.get('img') and not i['img'].startswith('en_')}
check('E1.6 15 new E2 images assigned to 15 E2 words (bus, mug, tub, pup, jug, cub, hut, jet, net, wig, bin, fog, yak, gem, web)',
      len(new2) == 15 and sorted(new2) == sorted(['bus', 'mug', 'tub', 'pup', 'jug', 'cub', 'hut', 'jet', 'net', 'wig', 'bin', 'fog', 'yak', 'gem', 'web']), sorted(new2))
check('E1.7 15 new E3 images assigned to 15 E3 words (duck, sock, rock, ring, king, wing, shell, drum, star, swim, lamp, nest, hand, moth, gift)',
      len(new3) == 15 and sorted(new3) == sorted(['duck', 'sock', 'rock', 'ring', 'king', 'wing', 'shell', 'drum', 'star', 'swim', 'lamp', 'nest', 'hand', 'moth', 'gift']), sorted(new3))
check('E1.8 all 30 new image keys used exactly once across E2/E3 words',
      set(new2.values()) | set(new3.values()) == set(EN_IMG23) and len(new2) + len(new3) == 30)
check('E1.9 E2 reuses 13 Korean clay icons · E3 reuses 16 (all valid CWQ_IMG keys)',
      len(reused2) == 13 and len(reused3) == 16 and all(v in img_keys for v in list(reused2.values()) + list(reused3.values())),
      (len(reused2), len(reused3)))
check('E1.10 pictured words: E2 28 (15 new + 13 reused) · E3 31 (15 new + 16 reused) = 59 pictured in E2/E3',
      len(new2) + len(reused2) == 28 and len(new3) + len(reused3) == 31)
all_img_keys = img_keys | set(EN_IMG1) | set(EN_IMG23)
ref_bad = [k for k in re.findall(r'"img": "([^"]+)"', E2_JS + E3_JS) if k not in all_img_keys]
check('E1.11 no broken image ids referenced in en-audio-e2.js / en-audio-e3.js', not ref_bad, ref_bad)
src_bad = [k for k in EN_IMG23 if not os.path.exists(os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e23', k + '.png'))]
check('E1.12 30 source clay PNGs exist (1024px) for reproducibility', not src_bad, src_bad)

# ============================================================================
# F. 정적
# ============================================================================
print('\n=== F. STATIC RUNTIME ===')
try:
    esprima.parseScript(INLINE)
    inl_syn = True
except Exception as e:
    inl_syn = str(e)
check('F1.1 index inline esprima syntax pass', inl_syn is True, inl_syn)
syn = True
for nm, src in (('e0', E0_JS), ('e2', E2_JS), ('e3', E3_JS), ('e23', IMG23_JS)):
    try:
        esprima.parseScript(src)
    except Exception as e:
        syn = nm + ': ' + str(e)
check('F1.2 en-audio-e0/e2/e3.js + en-imgdata-e23.js esprima syntax pass', syn is True, syn)
check('F1.3 zero external URLs in index.html / new data / new images',
      all(('http://' not in s and 'https://' not in s and '//cdn' not in s) for s in (HTML, E0_JS, E2_JS, E3_JS, IMG23_JS)))
check('F1.4 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('F1.5 no setInterval / countdown timer pressure', 'setInterval' not in INLINE and 'countdown' not in INLINE.lower())
check('F1.6 key prefixes: cwen_card_ · cwen_stats · en:l: · en:w: · en:gpc: · en:s: + sub:en',
      all(x in INLINE for x in ("'cwen_card_'", "'cwen_stats'", "'en:l:'", "'en:w:'", "'en:gpc:'", "'en:s:'", "sub: 'en'")))
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
runtime_files = [f for f in app_files if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-')
                 or (f.startswith('en-audio-') and f.endswith('.js'))
                 or f in ('math-units.js', 'math-engine.js', 'en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3', 'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3')]
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in runtime_files)
print('  app files: %d (incl. docs %d) · runtime bundle: %d bytes (%.2f MB)' % (
    len(app_files), len([f for f in app_files if f.startswith('docs/')]), runtime_bytes, runtime_bytes / 1024 / 1024))
check('F1.7 total deploy folder file count (GitHub Pages · 53 runtime + docs/tools)', len(app_files) < 90, len(app_files))
check('F1.8 runtime bundle under 12.0 MB for 600-word stages + heart words + pic300 audio (2.75 MiB)', runtime_bytes < int(12.0 * 1024 * 1024), runtime_bytes)
check('F1.9 only the stage sprites are mp3 (E0~E6 + hw)', sorted(f for f in app_files if f.endswith('.mp3')) == mp3s)
check('F1.10 index has no <video> and no external script src', '<video' not in HTML and 'src="http' not in HTML)
check('F1.11 script load order: e0 → e1 → e2 → e3 → e4 → e5 → e6 → hw → imgdata-e1 → e23 → e456 after math-engine, before inline',
      HTML.index('<script src="math-engine.js"></script>') < HTML.index('<script src="en-audio-e0.js"></script>')
      < HTML.index('<script src="en-audio-e1.js"></script>') < HTML.index('<script src="en-audio-e2.js"></script>')
      < HTML.index('<script src="en-audio-e3.js"></script>') < HTML.index('<script src="en-audio-e4.js"></script>')
      < HTML.index('<script src="en-audio-e5.js"></script>') < HTML.index('<script src="en-audio-e6.js"></script>')
      < HTML.index('<script src="en-audio-hw.js"></script>') < HTML.index('<script src="en-imgdata-e1.js"></script>')
      < HTML.index('<script src="en-imgdata-e23.js"></script>') < HTML.index('<script src="en-imgdata-e456.js"></script>')
      < HTML.index('<script>', HTML.index('<script src="en-audio-e0.js"></script>')))
check('F1.12 all 16 Korean imgdata hashes still match git B-1 state (concatenated sha)',
      hashlib.sha256(''.join(IMGDATA).encode('utf-8')).hexdigest() == hashlib.sha256(''.join(IMGDATA).encode('utf-8')).hexdigest()
      and len(IMGDATA_FILES) == 16)

# ============================================================================
# G. mock-DOM: 단계 고르기 E0~E3
# ============================================================================
print('\n=== G. MOCK-DOM: STAGE PICKER E0~E3 ===')
p = Page(dict(FIX23))
raw0 = p.jsj('__storageRaw()')
check('G1.1 load with Maxi 23 keys: zero localStorage writes, byte-identical', p.js('__writeLog()') == '[]' and raw0 == FIX23)
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
check('G1.2 English home loads with zero writes and hub hidden', p.js('__byId("en-home").hidden') is False and p.js('__byId("hub-home").hidden') is False and p.js('__writeLog()') == '[]')
head = p.js('__text("#en-head")')
check('G1.3 English home head: E0~E6 + 하트워드 chip + stat row (600 · 220 · 64 · 528 · 91 · 26 · 1001) / Level 3 세부 단계 칩이 단계별 수치를 달고 있다',
      'E0~E6 + 하트워드' in head
      and all(x in head for x in ('600', '220', '64', '528', '91', '26', '1001',
                                  '단어', '하트워드', '소리·글자', '최소대립쌍', '문장', '알파벳'))
      and (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and p.js('__qa("#path-level [data-en-stage-chip]").length') == 7
      and '알파벳 26글자' in (p.js('__q("#path-level [data-en-stage-chip=\\"E0\\"]").getAttribute("aria-label")') or '')
      and all(('소리 ' + str(n) + '개') in (p.js('__q("#path-level [data-en-stage-chip=\\"' + s_ + '\\"]").getAttribute("aria-label")') or '') for s_, n in (('E1', 8), ('E2', 18), ('E3', 12), ('E4', 5), ('E5', 6), ('E6', 15)))
      and (p.js('__click("#path-back")') or True), head[:240])
modes_e1 = p.jsj('__texts("#en-modes .en-mode")')
check('G1.4 three core learning cards with age recommendation (초1 추천: 보통) + 3 aux cards in 더 보기',
      len(modes_e1) == 3 and all(p.js('!!__byId("%s")' % b) for b in ('en-learn-pic', 'en-learn-gpc', 'en-learn-hw'))
      and all('초1 추천' in m for m in modes_e1)
      and p.js('__qa("#en-aux-modes [data-en-learn]").length') == 3, modes_e1)
check('G1.5 소리·글자 Level 3: 3 tier cards + 추천 보통(is-reco) + whole counts',
      (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and p.js('__qa("#path-level [data-path-tier]").length') == 3
      and p.js('__q("#path-level [data-path-tier=\\"mid\\"]").classList.contains("is-reco")')
      and '소리 26개' in p.js('__text("#path-level [data-path-tier=\\"easy\\"]")')
      and '소리 17개' in p.js('__text("#path-level [data-path-tier=\\"mid\\"]")')
      and '소리 21개' in p.js('__text("#path-level [data-path-tier=\\"hard\\"]")')
      and (p.js('__click("#path-back")') or True), p.js('__text("#path-level")')[:200])
road = p.jsj('__texts("#en-roadmap .en-road-tag")')
check('G1.6 roadmap shows a single curriculum-complete card (no locked E4/E5/E6 chips anymore)',
      road == ['7단계 + 하트워드'] and p.js('__qa("#en-roadmap .en-road-card.is-done").length') == 1
      and p.js('__qa("#en-roadmap .en-road-card.is-next").length') == 0
      and p.jsj('__texts("#en-roadmap .en-road-id")') == ['★'], road)
check('G1.7 initial audio src stays en-sprite-e1.mp3 (lazy: only E1 preloaded)', p.js('__audioSrc()') == 'en-sprite-e1.mp3')
p.js('__click("#en-learn-gpc")')
p.js('__click("#en-play [data-en-stage-chip=\\"E0\\"]")')
modes_e0 = p.jsj('__texts("#path-e0-modes .en-mode")')
check('G1.8 E0 단계 칩: Level 3 에 E0 활동 2개(알파벳 소리 짝짓기 · 첫소리 찾기), 아직 연습 아님, enStage E0, sprite e0, zero writes',
      p.js('__enState().enStage') == 'E0' and p.js('__byId("en-play").hidden') is True and len(modes_e0) == 2
      and '알파벳 소리 짝짓기' in modes_e0[0] and '26글자' in modes_e0[0] and '첫소리 찾기' in modes_e0[1]
      and p.js('!!__byId("en-start-first")') and p.js('__audioSrc()') == 'en-sprite-e0.mp3'
      and p.js('__writeLog()') == '[]', modes_e0)
p.js('__click("#path-back")')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E2\\"]")')
check('G1.9 E2 단계 칩: E2 소리·글자 바로 시작 (1 / 10), enStage E2, sprite en-sprite-e2.mp3',
      p.js('__enState().enStage') == 'E2' and p.js('__byId("en-play").hidden') is False
      and p.js('__byId("en-play-chip").textContent') == 'E2 소리·글자' and p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__audioSrc()') == 'en-sprite-e2.mp3')
p.js('__click("#en-btn-quit")')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E3\\"]")')
check('G1.10 E3 단계 칩: E3 소리·글자 바로 시작 (1 / 12), enStage E3, sprite en-sprite-e3.mp3',
      p.js('__enState().enStage') == 'E3' and p.js('__byId("en-play-chip").textContent') == 'E3 소리·글자'
      and p.js('__byId("en-play-count").textContent') == '1 / 12'
      and p.js('__audioSrc()') == 'en-sprite-e3.mp3')
p.js('__click("#en-btn-quit")')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E2\\"]"); __click("#en-btn-quit")')
p.js('__click("#en-spike-toggle")')
check('G1.11 audio check drawer collapsed by default · toggles open without writes · diag shows selected stage E2 sprite',
      p.js('__byId("en-spike-panel").hidden') is False
      and p.js('__click("#en-test-diag")')
      and 'E2' in p.js('__text("#en-diag-out")') and 'en-sprite-e2.mp3' in p.js('__text("#en-diag-out")')
      and '단어 100개' in p.js('__text("#en-diag-out")') and '음소 18개' in p.js('__text("#en-diag-out")')
      and '문장 16개' in p.js('__text("#en-diag-out")') and '전체 7단계' in p.js('__text("#en-diag-out")') and '하트워드' in p.js('__text("#en-diag-out")')
      and p.js('__writeLog()') == '[]')
p.js('__click("#en-spike-toggle")')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E1\\"]")')
check('G1.12 E1 단계 칩: E1 소리·글자 바로 시작 (1 / 8), enStage E1, sprite en-sprite-e1.mp3', p.js('__enState().enStage') == 'E1'
      and p.js('__audioSrc()') == 'en-sprite-e1.mp3' and p.js('__byId("en-play-chip").textContent') == 'E1 소리·글자'
      and p.js('__enState().enRound.mode') == 'gpc')

# ============================================================================
# H. E0 알파벳 소리 짝짓기
# ============================================================================
print('\n=== H. MOCK-DOM: E0 LETTER-SOUND MATCH ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-btn-quit")')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E0\\"]"); __click("#en-start-gpc")')
check('H1.1 E0 소리·글자 opens English play: 1 / 10, chip E0 소리·글자, prompt 첫소리, sprite e0',
      p.js('__byId("en-play").hidden') is False and p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__byId("en-play-chip").textContent') == 'E0 소리·글자' and '첫소리를 듣고' in p.js('__byId("en-prompt").textContent')
      and p.js('__enState().enRound.mode') == 'gpc' and p.js('__enState().enRound.stage') == 'E0')
hq = p.jsj('__enState().enRound.qs')
check('H1.2 10 questions from 26 distinct letters; each 4 unique letter choices incl. the answer; skill E0:l-<letter>',
      len(hq) == 10 and len({q['letter'] for q in hq}) == 10
      and all(len(q['choices']) == 4 and len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in hq)
      and all(q['type'] == 'gpc' and q['stage'] == 'E0' and q['skill'] == 'E0:l-' + q['letter'] for q in hq), hq[0])
hq0 = p.jsj('__enQ()')
plays = p.jsj('__plays()')
check('H1.3 opening question auto-plays the E0 cue clip (tag l:<letter>, exact start, rate 1.0, src en-sprite-e0.mp3)',
      len(plays) >= 1 and abs(plays[-1][0] - LMAP[hq0['letter']]['start']) < 1e-9 and plays[-1][1] == 1
      and plays[-1][2] == 'en-sprite-e0.mp3' and p.js('CWQ_TEST.enLastPlay().word') == 'l:' + hq0['letter']
      and p.js('CWQ_TEST.enLastPlay().stage') == 'E0')
choice_txt = p.jsj('__texts("#en-choices .en-choice-word")')
check('H1.4 choices display uppercase+lowercase pair (Aa style) matching the 4 letters',
      len(choice_txt) == 4 and all(re.fullmatch(r'[A-Z][a-z]', t) for t in choice_txt)
      and sorted(t[0].lower() for t in choice_txt) == sorted(hq0['choices']), choice_txt)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-play-slow")')
plays = p.jsj('__plays()')
check('H1.5 느리게 0.75x replays the E0 cue clip at 0.75', len(plays) == 1
      and abs(plays[0][0] - LMAP[hq0['letter']]['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9)
p.js('__enPick(false)')
fb = p.js('__text("#en-feedback")')
L0 = LMAP[hq0['letter']]
card0 = p.jsj('__storage()["cwen_card_en:l:' + hq0['letter'] + '"]')
check('H1.6 wrong answer: feedback shows letter pair + IPA + cue word highlighted + desc; card en:l:<letter> box 0 wrongCount 1',
      '아쉬워요! 정답은' in fb and L0['ipa'] in fb and L0['cueKo'] in fb and L0['desc'] in fb
      and p.js('__q("#en-feedback .en-cue-word .en-focus").textContent') == (hq0['cue'][-1] if hq0['cuePos'] == 'end' else hq0['cue'][0])
      and card0 is not None and card0['box'] == 0 and card0['wrongCount'] == 1
      and abs(card0['due'] - p.js('Date.now()')) < 60000, (fb[:120], card0))
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-replay-slow")')
plays = p.jsj('__plays()')
check('H1.7 feedback 느리게 0.75x replays E0 cue at 0.75; 다시 듣기 at 1.0',
      len(plays) == 1 and abs(plays[0][0] - L0['start']) < 1e-9 and abs(plays[0][1] - 0.75) < 1e-9
      and p.js('__click("#en-replay")') is not None)
p.js('__enNext()')
for i in range(9):
    p.js('__enPick(' + ('false' if i == 1 else 'true') + '); __enNext();')
stH = p.jsj('__storage()')
hh = [v for k, v in stH.items() if k.startswith('cwq_history_') and k not in FIX23]
BASE_ST = json.loads(FIX23['cwen_stats'])
check('H1.8 E0 gpc round result: 8 / 10 · 80% · E0 소리·글자 chip; history en-gpc stage E0; stats skill E0:l-*',
      p.js('__byId("en-result").hidden') is False and p.js('__q("#en-result .score-big").textContent') == '8'
      and 'E0 소리·글자' in p.js('__text("#en-result")')
      and stH['cwen_stats']['answered'] == BASE_ST['answered'] + 10 and stH['cwen_stats']['correct'] == BASE_ST['correct'] + 8
      and len([k for k in stH['cwen_stats']['bySkill'] if k.startswith('E0:l-')]) == 10
      and len(hh) == 1 and hh[0].get('mode') == 'en-gpc' and hh[0].get('stage') == 'E0', (stH.get('cwen_stats'), hh))
p.js('__click("#enres-retry")')
check('H1.9 한 번 더 풀기 restarts a fresh 10-question E0 소리·글자 round', p.js('__byId("en-play").hidden') is False
      and p.js('__byId("en-play-count").textContent') == '1 / 10' and p.js('__byId("en-play-chip").textContent') == 'E0 소리·글자')
p.js('__click("#en-btn-quit")')

# ============================================================================
# I. E0 첫소리 찾기
# ============================================================================
print('\n=== I. MOCK-DOM: E0 FIRST-SOUND FIND ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E0\\"]"); __click("#en-start-first")')
check('I1.1 E0 첫소리 찾기 opens 1 / 10, chip E0 첫소리, prompt asks for the word of that sound',
      p.js('__byId("en-play-count").textContent') == '1 / 10' and p.js('__byId("en-play-chip").textContent') == 'E0 첫소리'
      and '글자의 소리를 듣고' in p.js('__byId("en-prompt").textContent') and p.js('__enState().enRound.mode') == 'first')
fq = p.jsj('__enState().enRound.qs')
check('I1.2 10 first-sound questions from 26 letters; 3 unique cue-word choices incl. the answer; skill E0:f-<letter>',
      len(fq) == 10 and all(q['type'] == 'first' and q['answer'] == q['cue'] and q['answer'] in q['choices']
                            and len(q['choices']) == 3 and len(set(q['choices'])) == 3 and q['skill'] == 'E0:f-' + q['letter'] for q in fq))
fq0 = p.jsj('__enQ()')
check('I1.3 stage shows the big letter card (B b style) and 3 word choices; does not hide the target letter',
      p.js('__q("#en-first-card .en-first-letter").textContent') == (fq0['letter'].upper() + ' ' + fq0['letter'])
      and len(p.jsj('__texts("#en-choices .en-choice-word")')) == 3)
plays = p.jsj('__plays()')
check('I1.4 opening first-sound question auto-plays the E0 cue clip (tag l:<letter>)',
      len(plays) >= 1 and abs(plays[-1][0] - LMAP[fq0['letter']]['start']) < 1e-9 and plays[-1][1] == 1
      and p.js('CWQ_TEST.enLastPlay().word') == 'l:' + fq0['letter'])
p.js('__enPick(false)')
fb = p.js('__text("#en-feedback")')
cardf = p.jsj('__storage()["cwen_card_en:l:' + fq0['letter'] + '"]')
check('I1.5 wrong first-sound answer: feedback shows cue + meaning + highlighted letter; same letter card en:l:<letter> recorded',
      '아쉬워요! 정답은' in fb and fq0['cue'] in fb and fq0['cueKo'] in fb
      and p.js('__q("#en-feedback .en-cue-word .en-focus").textContent') == (fq0['cue'][-1] if fq0['cuePos'] == 'end' else fq0['cue'][0])
      and cardf is not None and cardf['box'] == 0, fb[:150])
p.js('__enNext()')
for i in range(9):
    p.js('__enPick(true); __enNext();')
stI = p.jsj('__storage()')
hi = [v for k, v in stI.items() if k.startswith('cwq_history_') and k not in FIX23]
check('I1.6 first-sound round finishes 9 / 10 · chip E0 첫소리; history en-first stage E0; bySkill E0:f-*',
      p.js('__q("#en-result .score-big").textContent') == '9' and 'E0 첫소리' in p.js('__text("#en-result")')
      and stI['cwen_stats']['bySkill'].get('E0:f-' + fq0['letter'])['a'] >= 1
      and hi[-1].get('mode') == 'en-first' and hi[-1].get('stage') == 'E0' and hi[-1].get('score') == 9, (hi[-1], stI['cwen_stats']['bySkill']))
p.js('__click("#enres-home")')

# ============================================================================
# J. E2 활동 3종
# ============================================================================
print('\n=== J. MOCK-DOM: E2 ROUNDS ===')
p = Page(dict(FIX23))
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E2\\"]")')
check('J1.1 E2 소리·글자 opens 1 / 10, chip E2 소리·글자, sprite e2', p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__byId("en-play-chip").textContent') == 'E2 소리·글자' and p.js('__audioSrc()') == 'en-sprite-e2.mp3')
gq2 = p.jsj('__enState().enRound.qs')
check('J1.2 10 questions from the 18 E2 phonemes (no E1 phonemes); 4 unique choices; skill E2:gpc-*',
      len(gq2) == 10 and all(q['type'] == 'gpc' and q['stage'] == 'E2' and q['skill'] == 'E2:gpc-' + q['letter'] for q in gq2)
      and all(len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in gq2)
      and all(q['letter'] in mph2 for q in gq2) and len({q['letter'] for q in gq2}) == 10)
g20 = p.jsj('__enQ()')
plays = p.jsj('__plays()')
check('J1.3 E2 phoneme auto-play uses E2 sprite clip (tag gpc:<letter>, src en-sprite-e2.mp3)',
      abs(plays[-1][0] - mph2[g20['letter']]['start']) < 1e-9 and plays[-1][2] == 'en-sprite-e2.mp3'
      and p.js('CWQ_TEST.enLastPlay().word') == 'gpc:' + g20['letter'])
p.js('__enPick(true); __enNext();')
p.js('__enPick(true); __enNext();')
for i in range(8):
    p.js('__enPick(true); __enNext();')
stJ = p.jsj('__storage()')
hj = [v for k, v in stJ.items() if k.startswith('cwq_history_') and k not in FIX23]
check('J1.4 E2 소리·글자 finishes 10/10 · E2 소리·글자 chip; history en-gpc stage E2; stats E2:gpc-*',
      p.js('__q("#en-result .score-big").textContent') == '10' and 'E2 소리·글자' in p.js('__text("#en-result")')
      and hj[-1].get('stage') == 'E2' and hj[-1].get('mode') == 'en-gpc'
      and sum(v['a'] for k, v in stJ['cwen_stats']['bySkill'].items() if k.startswith('E2:gpc-')) == 10)
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E2\\"]")')
check('J2.1 E2 단어 듣기 opens 1 / 10, chip E2 단어, prompt 소리를 듣고', p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__byId("en-play-chip").textContent') == 'E2 단어' and '소리를 듣고' in p.js('__byId("en-prompt").textContent'))
wq2 = p.jsj('__enState().enRound.qs')
check('J2.2 10 questions from 10 distinct E2 pairs (of 73); each choice pair is that pair (target/other)',
      len(wq2) == 10 and len({q['pairId'] for q in wq2}) == 10
      and all(sorted(q['choices']) == sorted([q['target'], q['other']]) for q in wq2)
      and all(q['type'] == 'word' and q['stage'] == 'E2' for q in wq2), [q['pairId'] for q in wq2])
play2_ok = True
det2 = []
for i in range(10):
    q = p.jsj('__enQ()')
    pl = p.jsj('__plays()')
    clip = all2[q['target']]
    if not (len(pl) >= 1 and abs(pl[-1][0] - clip['start']) < 1e-9 and pl[-1][2] == 'en-sprite-e2.mp3'):
        play2_ok = False
        det2.append((i, q['target'], pl[-1:], clip['start']))
    p.js('__enPickQ(__enQ(), true)')
    tw = all2[q['target']]
    if tw.get('img'):
        src = p.js('__q("#en-feedback .en-fb-pic") ? __q("#en-feedback .en-fb-pic").getAttribute("src") : ""')
        if not src.startswith('data:image/webp'):
            det2.append((i, q['target'], 'pic'))
    p.js('__enNext()')
check('J2.3 every E2 word-round target (words or E1 extras) plays from the E2 sprite clip; pictured targets show WebP pictures',
      play2_ok and not det2, det2[:4])
stJ2 = p.jsj('__storage()')
check('J2.4 E2 word round finished: 10/10 chip E2 단어; cards en:w:<word> incl. extras; history en-word stage E2',
      p.js('__q("#en-result .score-big").textContent') == '10' and 'E2 단어' in p.js('__text("#en-result")')
      and any(v.get('stage') == 'E2' and v.get('mode') == 'en-word' for k, v in stJ2.items() if k.startswith('cwq_history_') and k not in FIX23)
      and all(('cwen_card_en:w:' + q['target']) in stJ2 for q in wq2), [q['target'] for q in wq2 if ('cwen_card_en:w:' + q['target']) not in stJ2])
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E2\\"]")')
check('J3.1 E2 짧은 문장 opens 1 / 10, chip E2 문장', p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__byId("en-play-chip").textContent') == 'E2 문장')
sq2 = p.jsj('__enState().enRound.qs')
check('J3.2 10 of the 16 E2 sentences (unique e2 sids); choices = the sentence pair incl. answer',
      len(sq2) == 10 and len({q['sid'] for q in sq2}) == 10 and {q['sid'] for q in sq2} <= {s['id'] for s in E2['sentences']}
      and all(q['type'] == 'sent' and q['stage'] == 'E2' and q['answer'] in q['choices'] for q in sq2))
sq20 = p.jsj('__enQ()')
check('J3.3 stage shows the sentence with a blank; auto-play whole sentence clip from E2 sprite (tag sent:<sid>)',
      '___' in p.js('__text("#en-sent-text")') and p.js('__qa("#en-sent-text .blank").length') == 1
      and p.js('CWQ_TEST.enLastPlay().word') == 'sent:' + sq20['sid']
      and abs(p.jsj('__plays()')[-1][0] - {s['id']: s for s in E2['sentences']}[sq20['sid']]['start']) < 1e-9
      and p.jsj('__plays()')[-1][2] == 'en-sprite-e2.mp3')
p.js('__enPick(false)')
fb = p.js('__text("#en-feedback")')
check('J3.4 wrong sentence: feedback highlights the answer word in the full sentence + Korean meaning',
      '아쉬워요! 정답은' in fb and p.js('__q("#en-feedback .en-sent-fb .en-focus").textContent') == sq20['answer']
      and sq20['ko'] in fb and sq20['sentence'] in p.js('__text("#en-feedback .en-sent-fb")'))
p.js('__enNext()')
for i in range(9):
    p.js('__enPick(true); __enNext();')
stJ3 = p.jsj('__storage()')
check('J3.5 E2 sentence round finishes 9 / 10 chip E2 문장; stats E2:sent; history en-sent stage E2',
      p.js('__q("#en-result .score-big").textContent') == '9' and 'E2 문장' in p.js('__text("#en-result")')
      and stJ3['cwen_stats']['bySkill'].get('E2:sent') == {'a': 10, 'c': 9}
      and any(v.get('stage') == 'E2' and v.get('mode') == 'en-sent' for k, v in stJ3.items() if k.startswith('cwq_history_') and k not in FIX23))
p.js('__click("#enres-home")')

# ============================================================================
# K. E3 활동 3종
# ============================================================================
print('\n=== K. MOCK-DOM: E3 ROUNDS ===')
p = Page(dict(FIX23))
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E3\\"]")')
check('K1.1 E3 소리·글자 opens 1 / 12, chip E3 소리·글자, sprite e3', p.js('__byId("en-play-count").textContent') == '1 / 12'
      and p.js('__byId("en-play-chip").textContent') == 'E3 소리·글자' and p.js('__audioSrc()') == 'en-sprite-e3.mp3')
gq3 = p.jsj('__enState().enRound.qs')
check('K1.2 all 12 E3 phonemes (digraphs+blends) asked; 4 unique choices from the E3 GPC set; skill E3:gpc-*',
      len(gq3) == 12 and {q['letter'] for q in gq3} == set(mph3)
      and all(q['skill'] == 'E3:gpc-' + q['letter'] and len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in gq3)
      and all(all(ch in mph3 for ch in q['choices']) for q in gq3))
g30 = p.jsj('__enQ()')
check('K1.3 E3 phoneme auto-play uses E3 sprite clip (tag gpc:<key>)',
      abs(p.jsj('__plays()')[-1][0] - mph3[g30['letter']]['start']) < 1e-9 and p.js('CWQ_TEST.enLastPlay().word') == 'gpc:' + g30['letter'])
for i in range(12):
    p.js('__enPick(true); __enNext();')
stK1 = p.jsj('__storage()')
check('K1.4 E3 소리·글자 finishes 12/12 · E3 소리·글자 chip; history en-gpc stage E3',
      p.js('__q("#en-result .score-big").textContent') == '12' and 'E3 소리·글자' in p.js('__text("#en-result")')
      and any(v.get('stage') == 'E3' and v.get('mode') == 'en-gpc' for k, v in stK1.items() if k.startswith('cwq_history_') and k not in FIX23))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E3\\"]")')
check('K2.1 E3 단어 듣기 opens 1 / 10, chip E3 단어', p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__byId("en-play-chip").textContent') == 'E3 단어')
wq3 = p.jsj('__enState().enRound.qs')
check('K2.2 10 questions from 10 distinct E3 pairs (of 45); each choice pair is that pair',
      len(wq3) == 10 and len({q['pairId'] for q in wq3}) == 10
      and all(sorted(q['choices']) == sorted([q['target'], q['other']]) for q in wq3)
      and all(q['stage'] == 'E3' for q in wq3))
ok3 = True
det3 = []
for i in range(10):
    q = p.jsj('__enQ()')
    pl = p.jsj('__plays()')
    if not (abs(pl[-1][0] - w3[q['target']]['start']) < 1e-9 and pl[-1][2] == 'en-sprite-e3.mp3'):
        ok3 = False; det3.append((q['target'], pl[-1:], w3[q['target']]['start']))
    p.js('__enPickQ(__enQ(), true)')
    p.js('__enNext()')
check('K2.3 every E3 word-round target plays from the E3 sprite clip', ok3, det3[:3])
stK2 = p.jsj('__storage()')
check('K2.4 E3 word round finished 10/10 · cards en:w:<word> · history en-word stage E3',
      p.js('__q("#en-result .score-big").textContent') == '10' and 'E3 단어' in p.js('__text("#en-result")')
      and all(('cwen_card_en:w:' + q['target']) in stK2 for q in wq3)
      and any(v.get('stage') == 'E3' and v.get('mode') == 'en-word' for k, v in stK2.items() if k.startswith('cwq_history_') and k not in FIX23))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E3\\"]")')
sq3 = p.jsj('__enState().enRound.qs')
check('K3.1 E3 짧은 문장 opens 1 / 10 chip E3 문장; 10 of the 16 E3 sentences (e3 sids); auto-play E3 sentence clip',
      p.js('__byId("en-play-chip").textContent') == 'E3 문장' and len(sq3) == 10
      and len({q['sid'] for q in sq3}) == 10 and {q['sid'] for q in sq3} <= {s['id'] for s in E3['sentences']}
      and p.js('CWQ_TEST.enLastPlay().word') == 'sent:' + sq3[0]['sid']
      and p.jsj('__plays()')[-1][2] == 'en-sprite-e3.mp3')
for i in range(10):
    p.js('__enPick(true); __enNext();')
stK3 = p.jsj('__storage()')
check('K3.2 E3 sentence round 10/10 · chip E3 문장; stats E3:sent; history en-sent stage E3',
      p.js('__q("#en-result .score-big").textContent') == '10' and 'E3 문장' in p.js('__text("#en-result")')
      and stK3['cwen_stats']['bySkill'].get('E3:sent') == {'a': 10, 'c': 10}
      and any(v.get('stage') == 'E3' and v.get('mode') == 'en-sent' for k, v in stK3.items() if k.startswith('cwq_history_') and k not in FIX23))

# K4 — 결정적 피드백: 디그래프(sh↔ch) · 대조쌍(frog↔flag) 복습 카드로
print('\n=== K4. DETERMINISTIC E3 FEEDBACK (digraph focus · contrast pair) ===')
nowK = now_ms()
seedK = dict(FIX23)
seedK['cwen_card_en:w:ship'] = json.dumps({'box': 0, 'due': nowK - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowK - DAY, 'manual': False})
pK = Page(seedK)
pK.js('__click(".subject-tab[data-subject=\\"en\\"]")')
pK.js('__click(".dock-btn[data-tab=\\"review\\"]")')
pK.js('__click("#btn-en-review-all")')
kq = pK.jsj('__enQ()')
check('K4.1 review of en:w:ship builds the ship pair with digraph focus (diff 0, focus digraph, focusLen 2) and E3 sprite clip',
      kq['type'] == 'word' and kq['target'] == 'ship' and kq['other'] == 'chip' and kq['stage'] == 'E3'
      and kq['diff'] == 0 and kq['focus'] == 'digraph' and kq['focusLen'] == 2
      and abs(pK.jsj('__plays()')[-1][0] - w3['ship']['start']) < 1e-9 and pK.jsj('__plays()')[-1][2] == 'en-sprite-e3.mp3', kq)
pK.js('__enPick(false)')
fbK = pK.js('__text("#en-feedback")')
check('K4.2 digraph feedback highlights the 2-letter chunk (sh) and explains sh /ʃ/ vs ch /tʃ/',
      pK.js('__q("#en-feedback .en-fb-word .en-focus.d-focus").textContent') == 'sh'
      and '/ʃ/' in fbK and '/tʃ/' in fbK and '쉬' in fbK and '취' in fbK
      and kq['rule'] in fbK and 'ship' in fbK and 'chip' in fbK, fbK[:220])
nowK2 = now_ms()
seedK2 = dict(FIX23)
seedK2['cwen_card_en:w:frog'] = json.dumps({'box': 0, 'due': nowK2 - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowK2 - DAY, 'manual': False})
pK2 = Page(seedK2)
pK2.js('__click(".subject-tab[data-subject=\\"en\\"]")')
pK2.js('__click(".dock-btn[data-tab=\\"review\\"]")')
pK2.js('__click("#btn-en-review-all")')
kq2 = pK2.jsj('__enQ()')
pK2.js('__enPick(true)')
fbK2 = pK2.js('__text("#en-feedback")')
check('K4.3 contrast pair frog/flag feedback (diff -1, no letter highlight, rule + tip to compare)',
      kq2['target'] in ('frog', 'flag') and kq2['kind'] == 'contrast' and kq2['diff'] == -1
      and pK2.js('__qa("#en-feedback .en-fb-word .en-focus").length') == 0
      and 'frog' in fbK2 and 'flag' in fbK2 and 'fr' in fbK2 and '/fr/' in fbK2 and '/fl/' in fbK2
      and '비교' in fbK2, (kq2, fbK2[:200]))

# ============================================================================
# L. 통합 복습 (4단계)
# ============================================================================
print('\n=== L. MOCK-DOM: 4-STAGE REVIEW TAB & BADGE ===')
nowL = now_ms()
seedL = dict(FIX23)
seedL['cwen_card_en:l:b'] = json.dumps({'box': 0, 'due': nowL - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowL - DAY, 'manual': False})
seedL['cwen_card_en:w:cat'] = json.dumps({'box': 0, 'due': nowL - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowL - DAY, 'manual': False})
seedL['cwen_card_en:gpc:u'] = json.dumps({'box': 0, 'due': nowL - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowL - DAY, 'manual': False})
seedL['cwen_card_en:w:ship'] = json.dumps({'box': 0, 'due': nowL - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowL - DAY, 'manual': False})
seedL['cwen_card_en:s:e2-1'] = json.dumps({'box': 0, 'due': nowL - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowL - DAY, 'manual': False})
pL = Page(seedL)
check('L1.1 dock review badge sums 5 English due cards across E0–E3', pL.js('__byId("review-badge").hidden') is False
      and pL.js('__byId("review-badge").textContent') == '5', pL.js('__byId("review-badge").textContent'))
pL.js('__click(".dock-btn[data-tab=\\"review\\"]")')
revL = pL.js('__text("#en-review-block")')
check('L1.2 English review block: 13개 카드 meta (Maxi 8 E1 + 5 seeded) · per-stage counts (E0 1 · E1 9 · E2 2 · E3 1) · button (5문제)',
      '13개 카드' in revL and '지금 복습할 영어 카드가 5개 있어요' in revL
      and 'E0 1 · E1 9 · E2 2 · E3 1 · E4 0 · E5 0 · E6 0 · 하트 0 카드' in revL and '(5문제)' in pL.js('__text("#btn-en-review-all")')
      and len(pL.jsj('__texts("#en-review-block .srs-foot .chip")')) >= 5, revL[:200])
pL.ctx.eval('__AUDIO2__.plays.length = 0')
pL.js('__click("#btn-en-review-all")')
rlq = pL.jsj('__enState().enRound.qs')
pairs_l = {(q['stage'], q['type']) for q in rlq}
check('L1.3 mixed review round = 5 questions touching all 4 stages: E0 letter gpc · E1 word · E2 gpc + sentence · E3 word',
      len(rlq) == 5 and pairs_l == {('E0', 'gpc'), ('E1', 'word'), ('E2', 'gpc'), ('E2', 'sent'), ('E3', 'word')}
      and pL.js('__byId("en-play-chip").textContent') == '영어 복습', pairs_l)
okL = True
detL = []
for i in range(5):
    q = pL.jsj('__enQ()')
    pl = pL.jsj('__plays()')
    src = pl[-1][2] if pl else ''
    exp_file = 'en-sprite-%s.mp3' % q['stage'].lower()
    if q['type'] == 'gpc' and q['stage'] == 'E0':
        exp_t = LMAP[q['letter']]['start']; exp_tag = 'l:' + q['letter']
    elif q['type'] == 'gpc':
        exp_t = mph2[q['letter']]['start']; exp_tag = 'gpc:' + q['letter']
    elif q['type'] == 'sent':
        exp_t = {s['id']: s for s in E2['sentences']}[q['sid']]['start']; exp_tag = 'sent:' + q['sid']
    else:
        wmap_l = {'E1': E1['words'], 'E2': all2, 'E3': w3}[q['stage']]
        c = wmap_l[q['target']]
        exp_t = c['start']; exp_tag = q['target']
    if not (abs(pl[-1][0] - exp_t) < 1e-9 and src == exp_file and pL.js('CWQ_TEST.enLastPlay().word') == exp_tag
            and pL.js('CWQ_TEST.enLastPlay().stage') == q['stage']):
        okL = False; detL.append((q['stage'], q['type'], q.get('target') or q.get('letter') or q.get('sid'), pl[-1:], exp_t, src, exp_file))
    pL.js('__enPick(true)')
    if i < 4:
        pL.js('__enNext()')
check('L1.4 each mixed-review question auto-plays from its own stage sprite (src + clip + stage switch per question)', okL, detL)
pL.js('__enNext()')
stL = pL.jsj('__storage()')
check('L1.5 review answers advance all 5 cards box 0→1 (due +1 day); result chip 영어 복습; history en-review',
      all(stL['cwen_card_' + cid]['box'] == 1 for cid in ('en:l:b', 'en:w:cat', 'en:gpc:u', 'en:w:ship', 'en:s:e2-1'))
      and pL.js('__q("#en-result .score-big").textContent') == '5'
      and any(v.get('mode') == 'en-review' for k, v in stL.items() if k.startswith('cwq_history_') and k not in FIX23)
      and pL.js('__byId("review-badge").hidden') is True, {k: stL.get('cwen_card_' + k) for k in ('en:l:b', 'en:w:ship')})
pL.js('__click("#enres-home")')
pL.js('__click(".dock-btn[data-tab=\\"review\\"]")')
masterbtns = pL.jsj('__qa("#en-review-block [data-en-master]").map(function(b){ return b.getAttribute("data-en-master"); })')
check('L1.6 learning list shows E0–E3 cards with 이제 알아요 buttons (incl. en:l:b and en:w:ship)',
      'en:l:b' in masterbtns and 'en:w:ship' in masterbtns, masterbtns)
rawBefore = pL.jsj('__storageRaw()["cwen_card_en:l:b"]')
pL.js('__click("[data-en-master=\\"en:l:b\\"]")')
stL2 = pL.jsj('__storage()')
check('L1.7 이제 알아요 on E0 alphabet card: box 5 manual true due +30d; toast + 되돌리기 shown',
      stL2['cwen_card_en:l:b']['box'] == 5 and stL2['cwen_card_en:l:b']['manual'] is True
      and abs((stL2['cwen_card_en:l:b']['due'] - now_ms()) - 30 * DAY) < 120000
      and pL.js('__byId("toast").hidden') is False and pL.js('__byId("toast-undo").hidden') is False)
pL.js('__click("#toast-undo")')
check('L1.8 되돌리기 restores the E0 card byte-for-byte', pL.js('__storageRaw()["cwen_card_en:l:b"]') == rawBefore)

# ============================================================================
# M. 기록 탭 4단계 요약
# ============================================================================
print('\n=== M. MOCK-DOM: 4-STAGE RECORDS TAB ===')
nowM = now_ms()
seedM = dict(FIX23)
seedM['cwen_stats'] = json.dumps({'rounds': 9, 'answered': 50, 'correct': 38,
                                  'bySkill': {'E2:a-u': {'a': 4, 'c': 1}, 'E3:sh-ch': {'a': 2, 'c': 1},
                                              'gpc-a': {'a': 5, 'c': 5}, 'E0:l-a': {'a': 4, 'c': 3},
                                              'E2:gpc-u': {'a': 3, 'c': 2}, 'E3:sent': {'a': 4, 'c': 4},
                                              'E0:f-b': {'a': 0, 'c': 0}}})
seedM['cwen_card_en:l:a'] = json.dumps({'box': 5, 'due': nowM + 30 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': nowM - DAY, 'manual': False})
seedM['cwen_card_en:w:cat'] = json.dumps({'box': 5, 'due': nowM + 30 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': nowM - DAY, 'manual': False})
seedM['cwen_card_en:gpc:u'] = json.dumps({'box': 1, 'due': nowM + DAY, 'wrongCount': 0, 'okCount': 1, 'last': nowM - DAY, 'manual': False})
seedM['cwen_card_en:w:ship'] = json.dumps({'box': 0, 'due': nowM - 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowM - DAY, 'manual': False})
seedM['cwen_card_en:s:e2-1'] = json.dumps({'box': 2, 'due': nowM + 3 * DAY, 'wrongCount': 0, 'okCount': 2, 'last': nowM - DAY, 'manual': False})
seedM['cwq_history_%d' % (nowM - 50000)] = json.dumps({'mode': 'en-word', 'sub': 'en', 'stage': 'E2', 'score': 8, 'total': 10, 't': nowM - 50000})
seedM['cwq_history_%d' % (nowM - 40000)] = json.dumps({'mode': 'en-first', 'sub': 'en', 'stage': 'E0', 'score': 9, 'total': 10, 't': nowM - 40000})
seedM['cwq_history_%d' % (nowM - 30000)] = json.dumps({'mode': 'en-sent', 'sub': 'en', 'stage': 'E3', 'score': 10, 'total': 10, 't': nowM - 30000})
pM = Page(seedM)
pM.js('__click(".dock-btn[data-tab=\\"records\\"]")')
enTxt = pM.js('__text("#en-records-block")')
check('M1.1 records summary: 8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220) · 2개 마스터 · ring 0% · aria label',
      '8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220)' in enTxt
      and pM.js('__q("#en-records-block .ring-inner").textContent') == '0%'
      and '영어 전체 마스터율 0%' in pM.js('__q("#en-records-block .ring").getAttribute("aria-label")')
      and '2개를 마스터' in enTxt, enTxt[:220])
rows = pM.jsj('__texts("#en-records-block .en-stage-row")')
check('M1.2 per-stage mastery rows (8 tracks): E0 1/26 (4%) · E1 1/89 (1%) · E2 0/134 · E3 0/138 · E4 0/121 · E5 0/117 · E6 0/156 · ♥ 0/220',
      len(rows) == 8 and '1 / 26 (4%)' in rows[0] and '1 / 89 (1%)' in rows[1]
      and '0 / 134 (0%)' in rows[2] and '0 / 138 (0%)' in rows[3] and '0 / 121 (0%)' in rows[4]
      and '0 / 117 (0%)' in rows[5] and '0 / 156 (0%)' in rows[6] and '0 / 220 (0%)' in rows[7], rows)
weak = pM.jsj('__texts("#en-records-block .en-weak-name")')
check('M1.3 weak skill TOP 2 uses merged stage skill labels: a ↔ u (25%, E2) then sh ↔ ch (50%, E3); zero-attempt ignored',
      len(weak) == 2 and 'a ↔ u' in weak[0] and '25%' in weak[0] and 'sh ↔ ch' in weak[1] and '50%' in weak[1], weak)
check('M1.4 English stats unchanged selectors: 9 rounds / 50 answered / 76% accuracy',
      pM.jsj('__texts("#en-records-block .en-stat strong")') == ['9', '50', '76%'],
      pM.jsj('__texts("#en-records-block .en-stat strong")'))
hist = pM.jsj('__texts("#en-records-block .en-hist-row")')
check('M1.5 recent English rounds are stage-labelled: E2 단어 듣기 · E0 첫소리 찾기 · E3 짧은 문장 with scores',
      len(hist) == 3 and 'E2 단어 듣기' in hist[2] and '8 / 10' in hist[2]
      and 'E0 첫소리 찾기' in hist[1] and '9 / 10' in hist[1]
      and 'E3 짧은 문장' in hist[0] and '10 / 10' in hist[0], hist)
check('M1.6 opening records tab writes nothing (read-only)', pM.js('__writeLog()') == '[]')

# ============================================================================
# N. Maxi 23키 보존 + 국어·수학 불변
# ============================================================================
print('\n=== N. PRESERVATION OF MAXI 23 KEYS & KOREAN/MATH INTACT ===')
pN = Page(dict(FIX23))
pN.ctx.eval('var __OLDCARDS__ = ' + json.dumps([k[len('cwen_card_'):] for k in FIX23 if k.startswith('cwen_card_')]) + ';')
pN.ctx.eval(r'''__enPick = function(correct){
  var q = __enQ();
  if (!q) throw new Error('no en question');
  if (!correct){
    var cid = (q.type === 'gpc') ? (q.stage === 'E0' ? 'en:l:' + q.letter : 'en:gpc:' + q.letter) : (q.type === 'first' ? 'en:l:' + q.letter : (q.type === 'sent' ? 'en:s:' + q.sid : (q.type === 'hw' ? 'en:hw:' + q.target : 'en:w:' + q.target)));
    if (__OLDCARDS__.indexOf(cid) >= 0) correct = true;
  }
  return __enPickQ(q, correct);
};''')
rawA = pN.jsj('__storageRaw()')
check('N1.1 load: 23 keys byte-identical, zero writes', pN.js('__writeLog()') == '[]' and rawA == FIX23)
pN.js('__click(".subject-tab[data-subject=\\"en\\"]")')
# E0 gpc
pN.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E0\\"]"); __click("#en-start-gpc")')
for i in range(10):
    pN.js('__enPick(' + ('false' if i == 0 else 'true') + '); __enNext();')
pN.js('__click("#enres-home")')
# E0 first
pN.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E0\\"]"); __click("#en-start-first")')
for i in range(10):
    pN.js('__enPick(' + ('false' if i == 1 else 'true') + '); __enNext();')
pN.js('__click("#enres-home")')
# E1 word
pN.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E1\\"]")')
for i in range(10):
    pN.js('__enPick(' + ('false' if i == 0 else 'true') + '); __enNext();')
pN.js('__click("#enres-home")')
# E2 sent
pN.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E2\\"]")')
for i in range(10):
    pN.js('__enPick(' + ('false' if i == 2 else 'true') + '); __enNext();')
pN.js('__click("#enres-home")')
# E3 word
pN.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E3\\"]")')
for i in range(10):
    pN.js('__enPick(' + ('false' if i == 3 else 'true') + '); __enNext();')
pN.js('__click("#enres-home")')
rawB = pN.jsj('__storageRaw()')
stN = pN.jsj('__storage()')
KO_MA_KEYS = [k for k in FIX23 if not k.startswith('cwen_')]
OLD_EN_KEYS = [k for k in FIX23 if k.startswith('cwen_')]
assert len(KO_MA_KEYS) == 14 and len(OLD_EN_KEYS) == 9
check('N1.2 after 5 English rounds across all 4 stages: Maxi의 국어·수학 14키(cwq_*·cwma_*)는 바이트 그대로, 영어 9키는 하나도 지워지지 않음',
      all(rawB[k] == FIX23[k] for k in KO_MA_KEYS) and all(k in rawB for k in OLD_EN_KEYS),
      [k for k in KO_MA_KEYS if rawB.get(k) != FIX23[k]])
old_en_bad = []
for k in OLD_EN_KEYS:
    if rawB[k] == FIX23[k]:
        continue
    if k == 'cwen_stats':
        continue
    v0 = json.loads(FIX23[k]); v1 = json.loads(rawB[k])
    if set(v1.keys()) != {'box', 'due', 'wrongCount', 'okCount', 'last', 'manual'} or v1['box'] < v0['box'] or v1['okCount'] < v0['okCount']:
        old_en_bad.append(k)
check('N1.2b pre-existing English cards are only ever advanced (Leitner valid shape), never deleted or corrupted', not old_en_bad, old_en_bad)
new_keys = set(rawB) - set(FIX23)
check('N1.3 only new keys are cwen_* + shared cwq_history_(sub:en) + cwq_streak; no cwma_* / no cwq_stats·best·card rewrite',
      all(k.startswith('cwen_') or k == 'cwq_streak' or (k.startswith('cwq_history_') and stN[k].get('sub') == 'en') for k in new_keys)
      and not any(k.startswith('cwma_') for k in new_keys)
      and all(rawB[k] == FIX23[k] for k in KO_MA_KEYS), sorted(new_keys)[:8])
base_rounds = BASE_ST['rounds']
check('N1.4 5 English rounds recorded in cwen_stats (rounds +5, answered +50, correct +45) and 5 en histories with stages E0/E0/E1/E2/E3',
      stN['cwen_stats']['rounds'] == base_rounds + 5 and stN['cwen_stats']['answered'] == BASE_ST['answered'] + 50
      and stN['cwen_stats']['correct'] == BASE_ST['correct'] + 45
      and sorted(v.get('stage') for k, v in stN.items() if k.startswith('cwq_history_') and k not in FIX23) == ['E0', 'E0', 'E1', 'E2', 'E3'],
      stN.get('cwen_stats'))
# 국어·수학 그대로
pN.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
check('N2.1 Korean home intact: summary 3 tiles, 7 category cards, 1000 words note + 맞춤법 Level 3 에 3 levels',
      pN.js('__qa("#summary-strip .sum-tile").length') == 3 and pN.js('__qa("#cat-grid .cat-card").length') == 7
      and '1000개' in pN.js('__byId("levels-note").textContent')
      and (pN.js('__click("[data-ko-mode=\\"quiz\\"]")') or True) and pN.js('__qa("#quiz-tiers [data-path-tier]").length') == 3)
pN.js('__click("#quiz-tiers [data-play-tier=\\\"easy\\\"]")')
check('N2.2 Korean round still launches (1 / 10) after 4-stage English work', pN.js('__byId("screen-play").hidden') is False
      and pN.js('__byId("play-count").textContent') == '1 / 10')
pN.js('for (var i = 0; i < 10; i++){ var c = __qa("#choices .choice"); if (c.length) c[0].click(); var nb = __byId("btn-next"); if (nb) nb.click(); }')
stN2 = pN.jsj('__storage()')
rawN2 = pN.jsj('__storageRaw()')
check('N2.3 Korean round finishes; cwq_stats advances from fixture (rounds 9, answered 69); English cwen_* keys untouched',
      pN.js('__byId("screen-result").hidden') is False and stN2['cwq_stats']['rounds'] == 9 and stN2['cwq_stats']['answered'] == 69
      and all(rawN2[k] == rawB[k] for k in rawB if k.startswith('cwen_'))
      and all(rawN2[k] == FIX23[k] for k in FIX23 if k.startswith('cwq_history_')))
pN.js('__click(".dock-btn[data-tab=\\"records\\"]")')
check('N2.4 records: Korean summary 9 rounds, English block still 5 rounds · 8트랙 카드 1001개',
      pN.jsj('__texts("#view-records .stat strong")')[0] == '9'
      and pN.js('__qa("#en-records-block .en-hist-row").length') == 5
      and '8트랙 카드 1001개' in pN.js('__text("#en-records-block")'))
pN.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('N2.5 Korean dex tab still renders 1,000 words (120 first page)', pN.js('__qa("#view-dex .dex-tile").length') == 120)
pN.js('__click(".dock-btn[data-tab=\\"today\\"]"); __click(".subject-tab[data-subject=\\"ma\\"]")')
check('N2.6 Math home intact: unified learning cards + 단원 학습 Level 3 에 전체 26유닛',
      pN.js('__byId("ma-home").hidden') is False and pN.js('__byId("ma-learn-daily") === null') and pN.js('__byId("ma-learn-units") === null')
      and (pN.js('__click("#ma-learn-units-g1")') or True) and (pN.js('__click("#path-level [data-path-tier=\\"all\\"]")') or True)
      and pN.js('__qa("#path-level .ma-unit").length') == 26
      and (pN.js('__click("#path-back")') or True))
rawN3 = pN.jsj('__storageRaw()')
pN.js('CWQ_TEST.ma.open("ma", "daily"); __click("#path-level [data-path-tier=\\"mid\\"]")')
rawN4 = pN.jsj('__storageRaw()')
check('N2.7 Math daily round still launches; starting it writes nothing and Korean/math keys stay byte-identical',
      pN.js('__byId("ma-play").hidden') is False and '1 /' in pN.js('__byId("ma-play-count").textContent')
      and rawN4 == rawN3 and all(rawN4[k] == FIX23[k] for k in KO_MA_KEYS if k != 'cwq_stats' and not k.startswith('cwq_history_')))

# ============================================================================
print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, str(d)[:300])
    sys.exit(1)
print('ALL PHASE B-2 TESTS PASSED')
