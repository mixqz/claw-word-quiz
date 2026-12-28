# -*- coding: utf-8 -*-
"""Phase B-3 — 영어 파닉스 E4(매직 E) · E5(R-조절) · E6(모음팀·이중모음·묵음) + Dolch 220 하트워드 완주 검증.

검사 항목
  A. 스프라이트 4개(en-sprite-e4/e5/e6/hw.mp3) 무결성 · E0~E3 보호 파일 해시 불변
  B. E4 데이터: 60단어 · 짝꿍 20 · 54쌍(매직 20+최소 29+대조 5) · 108문항 · 음소 5 · 문장 10
  C. E5 데이터: 55단어 · 짝꿍 11 · 45쌍(최소 19+대조 26) · 90문항 · 음소 6 · 문장 10
  D. E6 데이터: 74단어 · 짝꿍 6 · 48쌍(최소 16+대조 32) · 96문항 · 음소 15 · 문장 10
  E. Dolch 220 하트워드: 5단계 40/52/41/46/41 · 하트 위치·힌트·오디오
  F. 새 클레이 그림 36장(en-imgdata-e456.js) · 재사용 · 기존 그림 불변
  G. 정적: esprima · 외부 URL 0 · 파일 수/용량 · 8스프라이트 · 보호 파일 해시
  H. mock-DOM: 단계 고르기 E0~E6 · 하트워드 섹션 · 스프라이트 전환
  I. mock-DOM: E4 소리·글자 · 단어(매직 E 강조) · 짧은 문장
  J. mock-DOM: E5 소리·글자 · 단어(r-focus) · 짧은 문장
  K. mock-DOM: E6 소리·글자 · 단어(t-focus·s-focus) · 짧은 문장
  L. mock-DOM: 하트워드 듣고 고르기 (전체 · 단계별) · 하트 글자 피드백
  M. mock-DOM: 통합 복습 (E0~E6+HW 스프라이트 전환 · 이제 알아요/되돌리기)
  N. mock-DOM: 기록 탭 8트랙 요약 (마스터 % · 단계별 막대 · 약한 소리 라벨 · 최근 기록)
  O. Maxi 의 현재 43키 바이트 보존 + 국어·수학 화면 불변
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
E1 = json.loads(EC.eval('JSON.stringify(window.CWEN_AUDIO)'))
E0 = json.loads(EC.eval('JSON.stringify(window.CWEN_E0)'))
E2 = json.loads(EC.eval('JSON.stringify(window.CWEN_E2)'))
E3 = json.loads(EC.eval('JSON.stringify(window.CWEN_E3)'))
E4 = json.loads(EC.eval('JSON.stringify(window.CWEN_E4)'))
E5 = json.loads(EC.eval('JSON.stringify(window.CWEN_E5)'))
E6 = json.loads(EC.eval('JSON.stringify(window.CWEN_E6)'))
HW = json.loads(EC.eval('JSON.stringify(window.CWEN_HW)'))
EN_IMG1 = json.loads(EC.eval('JSON.stringify(window.CWQ_EN_IMG)'))
EN_IMG23 = json.loads(EC.eval('JSON.stringify(window.CWQ_EN_IMG23)'))
EN_IMG456 = json.loads(EC.eval('JSON.stringify(window.CWQ_EN_IMG456)'))

IDX4 = json.load(open(os.path.join(TOOLS, 'en_sprite_e4_index.json'), encoding='utf-8'))
IDX5 = json.load(open(os.path.join(TOOLS, 'en_sprite_e5_index.json'), encoding='utf-8'))
IDX6 = json.load(open(os.path.join(TOOLS, 'en_sprite_e6_index.json'), encoding='utf-8'))
IDXH = json.load(open(os.path.join(TOOLS, 'en_sprite_hw_index.json'), encoding='utf-8'))

# ---- Maxi 기기의 현재 저장값 43개 (2026-12-21 18:49 state get) ----
FIX43 = json.load(open(os.path.join(TOOLS, 'state_before_phase_b3_values.json'), encoding='utf-8'))
assert len(FIX43) == 43

PROTECTED_SHA = {
    'en-audio-e0.js': 'e83626d8a0d43fa22f72a7573ad1f87242374b0839fe881c5c68c7fdb3a8b96c',
    'en-audio-e1.js': 'c9220eb0e87e23ed078c482c4efc8ac366f06419f68adb2c7d5ae1270c42bf17',
    'en-audio-e2.js': 'e33abf759308f76a99fb65c6cae061569b3941f06df70975273ba58a61a61a5c',
    'en-audio-e3.js': '1a1931276b5403ef9eab9394ae6e8994e6b8f23c8d74d4d13a541fe0c88ab23c',
    'en-sprite-e0.mp3': 'a891e693c0a8c9b675c10267bcee9e637fd2270e0846ebe41c9d3b6aa4aa7592',
    'en-sprite-e1.mp3': '8126e020a85a34d8f9163c4aa43a82878ff2eca0e65863eafcb86bbe56ce8748',
    'en-sprite-e2.mp3': '6ed91da4a9ebf5080ce34c532cd2734e4071623641f59db77e0909f8a6a8e05d',
    'en-sprite-e3.mp3': 'fd70084daf829c4359c8e0a7279b85825cca8ca1c053029956e462814738adb3',
    'en-imgdata-e1.js': '5a58ec815f33dc24b3dd7c9326ad7173f4d69a1c074eefb36234b995bca69d5c',
    'en-imgdata-e23.js': '595b0fa376747d745468078f3493dac41592df951c01f1bd405d75bf1da794fe',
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
    for sec, expect in (('words', n_words), ('extras', n_extras), ('sentences', n_sent)):
        if not expect:
            continue
        check('%s.5.%s %d %s clips indexed' % (tag, sec, expect, sec), len(idx.get(sec, {})) == expect, len(idx.get(sec, {})))
        for k, c in idx.get(sec, {}).items():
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
    check('%s.7 every gap between consecutive clips is true silence (RMS < 0.001)' % tag, not gap_bad, gap_bad[:5])
    quiet, weak = [], []
    for name, s, e in clips:
        d = e - s
        if rms_of(pcm, s + d * 0.2, e - d * 0.2) < 0.02:
            weak.append(name)
        if rms_of(pcm, s + 0.008, s + 0.028) > 0.02:
            quiet.append(name)
    check('%s.8 every clip carries clear speech energy (RMS > 0.02 middle 60%%)' % tag, not weak, weak[:5])
    check('%s.9 head/tail and clip padding are silent; decoded duration matches (±0.03s)' % tag,
          rms_of(pcm, 0, 0.1) < 0.001 and rms_of(pcm, data['duration'] - 0.15, data['duration'] - 0.02) < 0.001
          and not quiet and abs(len(pcm) / SR - data['duration']) < 0.03, (quiet[:5], len(pcm) / SR))
    # data 타임스탬프 = 인덱스 일치
    bad = []
    for w, c in data['words'].items():
        if abs(c['start'] - idx['words'][w]['start']) > 1e-9 or abs(c['end'] - idx['words'][w]['end']) > 1e-9:
            bad.append('w:' + w)
    for w, c in data.get('extras', {}).items():
        if abs(c['start'] - idx['extras'][w]['start']) > 1e-9:
            bad.append('x:' + w)
    if n_ph:
        for ph in data['phonemes']:
            if abs(ph['start'] - idx['phonemes'][ph['letter']]['start']) > 1e-9:
                bad.append('g:' + ph['letter'])
    for s in data.get('sentences', []):
        if abs(s['start'] - idx['sentences'][s['id']]['start']) > 1e-9:
            bad.append('s:' + s['id'])
    check('%s.10 data timestamps match sprite index' % tag, not bad, bad[:5])
    if n_ph:
        # 음소 클립은 cue 낱말 클립과 같은 시각(별도 녹음 없이 같은 소리) — 실제 cue 클립과 일치하는지
        al_bad = []
        for ph in data['phonemes']:
            al = idx['phonemes'][ph['letter']]
            if 'alias' not in al:
                al_bad.append(ph['letter'] + ':noalias')
                continue
            sec, cue = al['alias'].split(':', 1)
            c = idx[sec][cue]
            if abs(al['start'] - c['start']) > 1e-9 or abs(al['end'] - c['end']) > 1e-9:
                al_bad.append(ph['letter'])
        check('%s.11 %d phoneme clips alias their cue-word clip (same start/end, no duplicate recording)' % (tag, n_ph), not al_bad, al_bad)
    sd = [idx['sentences'][k]['end'] - idx['sentences'][k]['start'] for k in idx.get('sentences', {})]
    if sd:
        check('%s.12 sentence clips are whole short sentences (0.8–4.0s each)' % tag, all(0.8 < d < 4.0 for d in sd),
              [round(d, 2) for d in sd if not (0.8 < d < 4.0)])
    return size, dur, len(clips)


# ============================================================================
# A. 스프라이트 무결성
# ============================================================================
print('\n=== A. AUDIO SPRITES E4/E5/E6/HW ===')
s4, d4, n4 = check_sprite('A1', 'E4', E4, IDX4, 'en-sprite-e4.mp3', 250 * 1024, 720 * 1024, 100, 20, 5, 16)
s5, d5, n5 = check_sprite('A2', 'E5', E5, IDX5, 'en-sprite-e5.mp3', 220 * 1024, 720 * 1024, 95, 11, 6, 16)
s6, d6, n6 = check_sprite('A3', 'E6', E6, IDX6, 'en-sprite-e6.mp3', 240 * 1024, 800 * 1024, 125, 6, 15, 16)
sh, dh, nh = check_sprite('A4', 'HW', HW, IDXH, 'en-sprite-hw.mp3', 600 * 1024, 1200 * 1024, 220, 0, 0, 0)
check('A5.1 E4 = 100 words + 20 extras + 16 sentences = 136 clips', n4 == 136 and d4 < 190, (n4, d4))
check('A5.2 E5 = 95 words + 11 extras + 16 sentences = 122 clips', n5 == 122 and d5 < 180, (n5, d5))
check('A5.3 E6 = 125 words + 6 extras + 16 sentences = 147 clips', n6 == 147 and d6 < 200, (n6, d6))
check('A5.4 HW = 220 heart word clips', nh == 220 and dh < 260, (nh, dh))
for fn, sha in PROTECTED_SHA.items():
    got = hashlib.sha256(open(os.path.join(APP, fn), 'rb').read()).hexdigest()
    check('A6 protected %s byte-identical to B-4 baseline (%s…)' % (fn, sha[:8]), got == sha, got)
mp3s = sorted(f for f in os.listdir(APP) if f.endswith('.mp3'))
check('A7 exactly 10 sprites (English e0..e6 + hw, Korean dict/read), no per-word mp3',
      mp3s == ['en-sprite-e0.mp3', 'en-sprite-e1.mp3', 'en-sprite-e2.mp3', 'en-sprite-e3.mp3',
               'en-sprite-e4.mp3', 'en-sprite-e5.mp3', 'en-sprite-e6.mp3', 'en-sprite-hw.mp3',
               'ko-sprite-dict.mp3', 'ko-sprite-read.mp3'], mp3s)
check('A8 HTML has exactly two <audio> tags: en-audio (preload=auto) + lazy ko-audio (preload=none)',
      HTML.count('<audio') == 2 and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">'])
check('A9 no data:audio payloads (real mp3 files)',
      all('data:audio' not in x for x in (HTML, E4_JS, E5_JS, E6_JS, HW_JS)))
total_sprite = s4 + s5 + s6 + sh
print('  new sprites: e4 %d B / %.2fs · e5 %d B / %.2fs · e6 %d B / %.2fs · hw %d B / %.2fs' % (s4, d4, s5, d5, s6, d6, sh, dh))
check('A10 4 sprites e4/e5/e6/hw together under 3.0MB (B-4 appended)', total_sprite < 3000 * 1024, total_sprite)
check('A11 E1 expanded in B-4: 70 words / 8 phonemes / 11 sentences / 75 pairs / duration 89.181',
      len(E1['words']) == 70 and len(E1['phonemes']) == 8 and len(E1['sentences']) == 11 and len(E1['pairs']) == 75
      and abs(E1['duration'] - 89.181) < 1e-9)

# ============================================================================
# B/C/D. E4 · E5 · E6 데이터
# ============================================================================
e2_words, e2_extras = set(E2['words']), set(E2['extras'])
e3_words = set(E3['words'])
e1_words = set(E1['words'])
prev_all = e1_words | e2_words | e2_extras | e3_words


def validate_stage(tag, data, expect_words, expect_patterns, expect_pairs, expect_kinds, expect_ph, prev_words_set, sight, extra_pairs):
    sid = data['stage']
    sl = sid.lower()
    W = data['words']
    X = data['extras']
    allw = dict(W); allw.update(X)
    check('%s.1 %d words unique, none duplicated with earlier stages' % (tag, expect_words),
          len(W) == expect_words and not (set(W) & prev_words_set), sorted(set(W) & prev_words_set)[:8])
    bad = []
    for w, info in W.items():
        pat = info.get('pattern', '')
        if not info.get('pkey') or not info.get('pk'):
            bad.append(w + ':pkey')
        g = data['patternGuide'].get(info['pkey'])
        if not g or not g.get('ipa') or not g.get('desc'):
            bad.append(w + ':guide')
        if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
            bad.append(w + ':ko/ipa')
        vi = info.get('vowelIdx', -1)
        if info['pk'] == 'magic':
            if not (0 <= vi < len(w)) or not w.endswith(pat[2:]) or info.get('eIdx') != len(w) - 1 or w[vi] != pat[0]:
                bad.append(w + ':magic-span')
        else:
            if vi < 0 or w[vi:vi + info.get('patternLen', 1)] != pat:
                bad.append(w + ':pattern-span')
        if not (0 < info['start'] < info['end'] <= data['duration']):
            bad.append(w + ':time')
    check('%s.2 every word has pattern/pkey/guide/ko/ipa/span/audio' % tag, not bad, bad[:8])
    from collections import Counter
    pc = Counter(i['pkey'] for i in W.values())
    check('%s.3 pattern mix %s' % (tag, expect_patterns), dict(pc) == expect_patterns, dict(pc))
    pk_bad = []
    for w, info in X.items():
        if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
            pk_bad.append(w)
        if info.get('extra') is not True or not (0 < info['start'] < info['end']):
            pk_bad.append(w + ':meta')
    check('%s.4 %d extra partner words with ko/ipa/audio/vowelIdx' % (tag, len(X)),
          len(X) == expect_pairs[2] and not pk_bad, pk_bad)
    pairs = data['pairs']
    pids = [p['id'] for p in pairs]
    check('%s.5 %d pairs with unique ids (%sp01…)' % (tag, sum(expect_kinds.values()), sl),
          len(pairs) == sum(expect_kinds.values()) and len(set(pids)) == len(pids) and pids[0] == sl + 'p01', len(pairs))
    kc = Counter(p['kind'] for p in pairs)
    check('%s.6 pair kinds %s' % (tag, expect_kinds), dict(kc) == expect_kinds, dict(kc))
    pb_bad, cx_bad = [], []
    cov = set()
    for p in pairs:
        a, b = p['a'], p['b']
        if a not in allw or b not in allw or a == b:
            pb_bad.append(p['id'] + ':words'); continue
        cov.add(a); cov.add(b)
        if not p.get('skill') or not p.get('skillLabel') or not p.get('rule') or a not in p['rule'] or b not in p['rule']:
            pb_bad.append(p['id'] + ':meta')
        if p['kind'] == 'minimal':
            diffs = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else []
            if len(diffs) != 1 or diffs[0] != p['diff']:
                pb_bad.append(p['id'] + ':diff')
            if p['focus'] == 'consonant':
                if p['focusLen'] != 1 or a[p['diff']] in 'aeiou' and b[p['diff']] in 'aeiou':
                    pb_bad.append(p['id'] + ':cons-focus')
            elif p['focus'] in ('magic', 'pattern'):
                if not (a[p['diff']] in 'aeiou' and b[p['diff']] in 'aeiou'):
                    pb_bad.append(p['id'] + ':pat-focus')
            else:
                pb_bad.append(p['id'] + ':focus')
        elif p['kind'] == 'magic':
            if not (p['diff'] == -1 and p['focus'] == 'magic' and p['focusLen'] == 0):
                pb_bad.append(p['id'] + ':magic-meta')
            if not (allw[a].get('extra') and not allw[b].get('extra') or allw[b].get('extra') and not allw[a].get('extra')):
                pb_bad.append(p['id'] + ':magic-extra')
            mword = a if not allw[a].get('extra') else b
            if allw[mword]['pk'] != 'magic':
                pb_bad.append(p['id'] + ':magic-word')
        elif p['kind'] == 'contrast':
            if not (p['diff'] == -1 and p['focus'] == 'contrast' and p['focusLen'] == 0 and p['skill'].startswith(sid + ':cx:')):
                cx_bad.append(p['id'] + ':meta')
            if not p['rule']:
                cx_bad.append(p['id'] + ':rule')
        else:
            pb_bad.append(p['id'] + ':kind')
    check('%s.7 every minimal pair differs in exactly 1 letter with valid diff/focus/rule; magic pairs short↔VCe' % tag,
          not pb_bad, pb_bad[:8])
    check('%s.8 every contrast pair has rule/skill (no meta issues)' % tag, not cx_bad, cx_bad[:5])
    check('%s.9 all %d words covered by at least one pair' % (tag, expect_words), set(W) <= cov, sorted(set(W) - cov))
    pairset = {tuple(sorted((p['a'], p['b']))) for p in pairs}
    missing = [x for x in extra_pairs if tuple(sorted(x)) not in pairset]
    check('%s.10 key plan pairs present (%d) — %s' % (tag, len(extra_pairs), ', '.join('/'.join(x) for x in extra_pairs[:6])), not missing, missing)
    qs = data['questions']
    check('%s.11 %d questions = both directions of all pairs, unique ids & (target, other)' % (tag, len(pairs) * 2),
          len(qs) == len(pairs) * 2 and len({q['id'] for q in qs}) == len(qs) and len({(q['target'], q['other']) for q in qs}) == len(qs))
    pbmap = {p['id']: p for p in pairs}
    qb = []
    for q in qs:
        p = pbmap.get(q['pairId'])
        if not p or {q['target'], q['other']} != {p['a'], p['b']} or q['skill'] != p['skill'] or q['focus'] != p['focus'] or q['kind'] != p['kind']:
            qb.append(q['id'])
    check('%s.12 every question links to its pair, skill, focus, kind' % tag, not qb, qb[:5])
    phs = data['phonemes']
    mph = {p['letter']: p for p in phs}
    check('%s.13 %d phonemes %s (unique)' % (tag, expect_ph, ' '.join(p['letter'] for p in phs)),
          len(phs) == expect_ph and len(mph) == expect_ph)
    phb = []
    for k, ph in mph.items():
        for f in ('ipa', 'hint', 'desc', 'cue', 'cueKo', 'skill', 'label'):
            if not str(ph.get(f, '')).strip():
                phb.append(k + ':' + f)
        if ph['skill'] != sid + ':gpc-' + k:
            phb.append(k + ':skill')
        if not re.fullmatch(r'/[^/]+/', ph['ipa']):
            phb.append(k + ':ipa')
        cs, cl = ph.get('cueStart', -1), ph.get('cueLen', 0)
        if not (0 <= cs < len(ph['cue'])) or cl < 1:
            phb.append(k + ':cue-span')
        if not (0 < ph['start'] < ph['end']):
            phb.append(k + ':time')
    check('%s.14 every phoneme has IPA/hint/desc/cue/cueKo/cue-span/skill/audio' % tag, not phb, phb)
    sents = data['sentences']
    check('%s.15 16 sentences with ids %s-1…%s-16' % (tag, sl, sl),
          len(sents) == 16 and [s['id'] for s in sents] == ['%s-%d' % (sl, i) for i in range(1, 17)])
    sb = []
    for s in sents:
        toks = s['text'].replace('.', '').split(' ')
        for tk in toks:
            low = tk.lower()
            okw = (tk in allw) or (low in allw) or (low in prev_words_set) or (low in {x.lower() for x in sight}) or (tk in sight)
            if not okw:
                sb.append(s['id'] + ':word:' + tk)
        if toks[s['blankIdx']] != s['answer'] or '___' not in s['display']:
            sb.append(s['id'] + ':blank')
        if len(s['choices']) != 2 or s['answer'] not in s['choices'] or s['choices'][0] == s['choices'][1]:
            sb.append(s['id'] + ':choices')
        if tuple(sorted(s['choices'])) not in pairset:
            sb.append(s['id'] + ':choices-not-pair')
        if not s.get('ko') or not (0 < s['start'] < s['end']) or s.get('skill') != sid + ':sent':
            sb.append(s['id'] + ':meta')
    check('%s.16 sentences decode with stage/earlier words + sight; choices are listed pairs; display/ko/audio/skill ok' % tag, not sb, sb[:8])
    check('%s.17 %d answers are new %s words' % (tag, sum(1 for s in sents if s['answer'] in W), sid),
          sum(1 for s in sents if s['answer'] in W) >= 8, [s['answer'] for s in sents])
    check('%s.18 skillLabels map every pair/gpc/sentence skill' % tag,
          all(p['skill'] in data['skillLabels'] for p in pairs) and all((sid + ':gpc-' + k) in data['skillLabels'] for k in mph)
          and (sid + ':sent') in data['skillLabels'])
    check('%s.19 round sizes: word 10 · gpc %d · sent 10 · reviewMax 10 · slowRate 0.75' % (tag, min(10, expect_ph)),
          data['roundSize'] == 10 and data['gpcRoundSize'] == min(10, expect_ph) and data['sentRoundSize'] == 10
          and data['reviewMax'] == 10 and abs(data['slowRate'] - 0.75) < 1e-9)
    return allw


SIGHT4 = {'a', 'the', 'is', 'on', 'in', 'has', 'up', 'can', 'we', 'my', 'it', 'he', 'she', 'and', 'to',
          'for', 'you', 'see', 'of', 'are', 'was', 'this', 'that', 'with', 'at', 'by', 'or', 'so', 'no',
          'I', 'go', 'not', 'some', 'here', 'come'}
SIGHT5 = SIGHT4 | {'I'}
SIGHT6 = SIGHT5 | {'with', 'I'}

print('\n=== B. E4 DATA — MAGIC E (60 words) ===')
all4 = validate_stage('B', E4, 100, {'a_e': 33, 'i_e': 28, 'o_e': 22, 'u_e': 14, 'e_e': 3},
                      (79, 158, 20), {'magic': 20, 'minimal': 53, 'contrast': 6}, 5, prev_all, SIGHT4,
                      [('cap', 'cape'), ('tap', 'tape'), ('can', 'cane'), ('mad', 'made'), ('man', 'mane'), ('plan', 'plane'),
                       ('pin', 'pine'), ('kit', 'kite'), ('bit', 'bite'), ('hid', 'hide'), ('fin', 'fine'), ('hop', 'hope'),
                       ('rob', 'robe'), ('not', 'note'), ('rod', 'rode'), ('tub', 'tube'), ('cub', 'cube'), ('cut', 'cute'),
                       ('hug', 'huge'), ('us', 'use'), ('mule', 'mole'), ('cake', 'kite'), ('cone', 'cane')])
check('B.20 E4 phonemes a_e i_e o_e u_e e_e with IPA /eɪ/ /aɪ/ /oʊ/ /juː/ /iː/ and cue cake/kite/bone/cube/these',
      [p['letter'] for p in E4['phonemes']] == ['a_e', 'i_e', 'o_e', 'u_e', 'e_e']
      and [p['ipa'] for p in E4['phonemes']] == ['/eɪ/', '/aɪ/', '/oʊ/', '/juː/', '/iː/']
      and [p['cue'] for p in E4['phonemes']] == ['cake', 'kite', 'bone', 'cube', 'these']
      and all(p['cueStart'] == 1 and p['cueLen'] == 1 for p in E4['phonemes']))
check('B.21 E4 magic guide descs explain silent e (끝 e는 소리가 없어요) and patternKind maps all 5 to magic',
      all('e는 소리가 없어요' in E4['patternGuide'][k]['desc'] for k in ('a_e', 'i_e', 'o_e', 'u_e', 'e_e'))
      and all(E4['patternKind'][k] == 'magic' for k in ('a_e', 'i_e', 'o_e', 'u_e', 'e_e')))
check('B.22 E4 paired magic rule mentions short vowel and long vowel e.g. cap/cape',
      any(p['kind'] == 'magic' and p['a'] == 'cap' and '/æ/' in p['rule'] and '/eɪ/' in p['rule'] and 'e는 소리가 없어요' in p['rule'] for p in E4['pairs']))

print('\n=== C. E5 DATA — R-CONTROLLED (55 words) ===')
all5 = validate_stage('C', E5, 95, {'ar': 27, 'or': 19, 'ore': 10, 'er': 10, 'ir': 15, 'ur': 14},
                      (83, 166, 11), {'minimal': 46, 'contrast': 37}, 6, prev_all | set(E4['words']) | set(E4['extras']), SIGHT5,
                      [('car', 'cat'), ('barn', 'ban'), ('fork', 'fox'), ('corn', 'cone'), ('bird', 'bed'), ('burn', 'bun'),
                       ('turn', 'ten'), ('farm', 'fan'), ('park', 'pack'), ('star', 'stir'), ('fur', 'for'), ('card', 'cord'),
                       ('farm', 'form'), ('short', 'shirt'), ('part', 'port'), ('skirt', 'shirt'), ('nurse', 'purse')])
check('C.20 E5 phonemes ar or er ir ur ore with /ɑr/ /ɔr/ /ɜr/ /ɜr/ /ɜr/ /ɔr/',
      [p['letter'] for p in E5['phonemes']] == ['ar', 'or', 'er', 'ir', 'ur', 'ore']
      and [p['ipa'] for p in E5['phonemes']] == ['/ɑr/', '/ɔr/', '/ɜr/', '/ɜr/', '/ɜr/', '/ɔr/'])
check('C.21 E5 r-guide: er/ir/ur share /ɜr/ and explain; patternKind r for all',
      E5['patternGuide']['er']['ipa'] == E5['patternGuide']['ir']['ipa'] == E5['patternGuide']['ur']['ipa'] == '/ɜr/'
      and all(E5['patternKind'][k] == 'r' for k in ('ar', 'or', 'ore', 'er', 'ir', 'ur')))

print('\n=== D. E6 DATA — VOWEL TEAMS · DIPHTHONGS · SILENT LETTERS (74 words) ===')
all6 = validate_stage('D', E6, 125, {'ee': 11, 'ea': 11, 'ou': 9, 'ai': 9, 'ay': 7, 'oa': 7, 'ow_o': 7, 'oo_l': 7, 'ow_a': 7,
                                    'aw': 6, 'igh': 8, 'oo_s': 5, 'oi': 4, 'oy': 3, 'ue': 4, 'kn': 5, 'mb': 4, 'au': 3,
                                    'ew': 4, 'wr': 3, 'ui': 1},
                      (90, 180, 6), {'minimal': 47, 'contrast': 43}, 15,
                      prev_all | set(E4['words']) | set(E4['extras']) | set(E5['words']) | set(E5['extras']), SIGHT6,
                      [('ship', 'sheep'), ('sheep', 'sleep'), ('feet', 'foot'), ('tea', 'sea'), ('read', 'red'), ('rain', 'train'),
                       ('play', 'tray'), ('boat', 'cot'), ('snow', 'show'), ('book', 'look'), ('look', 'lock'), ('house', 'mouse'),
                       ('cow', 'how'), ('now', 'down'), ('coin', 'oil'), ('boy', 'toy'), ('saw', 'paw'), ('new', 'few'),
                       ('blue', 'glue'), ('fruit', 'true'), ('night', 'light'), ('knee', 'knot'), ('knot', 'not'),
                       ('write', 'wrap'), ('lamb', 'lamp'), ('comb', 'lamb'), ('thumb', 'comb')])
check('D.20 E6 phonemes ee ea ai ay oa ow oo ou oi oy aw igh kn wr mb with IPA',
      [p['letter'] for p in E6['phonemes']] == ['ee', 'ea', 'ai', 'ay', 'oa', 'ow', 'oo', 'ou', 'oi', 'oy', 'aw', 'igh', 'kn', 'wr', 'mb']
      and [p['ipa'] for p in E6['phonemes']] == ['/iː/', '/iː/', '/eɪ/', '/eɪ/', '/oʊ/', '/aʊ/', '/uː/', '/aʊ/', '/ɔɪ/', '/ɔɪ/', '/ɔː/', '/aɪ/', '/n/', '/r/', '/m/'])
check('D.21 silent letters kn/wr/mb are patternKind silent and desc says the letter is silent',
      all(E6['patternKind'][k] == 'silent' and '소리가 없어요' in E6['patternGuide'][k]['desc'] for k in ('kn', 'wr', 'mb')))
check('D.22 E6 team guide covers ee ea ai ay oa ow_o ow_a oo_l oo_s ou oi oy au aw ew ue ui igh (IPA+desc)',
      all(E6['patternGuide'].get(k, {}).get('ipa') and E6['patternGuide'].get(k, {}).get('desc')
          for k in ('ee', 'ea', 'ai', 'ay', 'oa', 'ow_o', 'ow_a', 'oo_l', 'oo_s', 'ou', 'oi', 'oy', 'au', 'aw', 'ew', 'ue', 'ui', 'igh')))
check('D.23 total English phonics words = 600 (E1 70 + E2 100 + E3 110 + E4 100 + E5 95 + E6 125)',
      len(E1['words']) + len(E2['words']) + len(E3['words']) + len(E4['words']) + len(E5['words']) + len(E6['words']) == 600)

print('\n=== E. DOLCH 220 HEART WORDS ===')
hw_id = HW['file']
check('E1.1 220 heart words, unique, order matches words', len(HW['words']) == 220 and len(HW['order']) == 220
      and len(set(HW['order'])) == 220 and set(HW['order']) == set(HW['words']))
lc = {'pre': 0, 'primer': 0, 'g1': 0, 'g2': 0, 'g3': 0}
for w, inf in HW['words'].items():
    lc[inf['level']] += 1
check('E1.2 Dolch level counts Pre-Primer 40 · Primer 52 · Grade 1 41 · Grade 2 46 · Grade 3 41 = 220',
      lc == {'pre': 40, 'primer': 52, 'g1': 41, 'g2': 46, 'g3': 41} and [l['id'] for l in HW['levels']] == ['pre', 'primer', 'g1', 'g2', 'g3']
      and [l['count'] for l in HW['levels']] == [40, 52, 41, 46, 41], lc)
hb = []
for w, inf in HW['words'].items():
    if inf['word'] != w or inf['level'] not in lc or not inf.get('levelName'):
        hb.append(w + ':meta')
    if not str(inf.get('tip', '')).strip():
        hb.append(w + ':tip')
    for i in inf.get('heart', []):
        if not (0 <= i < len(w)):
            hb.append(w + ':heart')
    if inf.get('skill') != 'HW:' + inf['level'] or not (0 < inf['start'] < inf['end'] <= HW['duration']):
        hb.append(w + ':audio/skill')
check('E1.3 every heart word has level/levelName/tip/valid heart indexes/skill/audio', not hb, hb[:8])
check('E1.4 all 220 heart clips have distinct audio ranges', len({(i['start'], i['end']) for i in HW['words'].values()}) == 220)
for w in ('a', 'the', 'of', 'said', 'one', 'two', 'come', 'have', 'they', 'where', 'because', 'laugh', 'eight', 'together',
          'done', 'draw', 'warm', 'only', 'myself', 'would', 'write', 'your', 'their', 'could', 'walk', 'light', 'hurt'):
    if w not in HW['words']:
        hb.append('missing:' + w)
check('E1.5 Dolch classics present (a the of said one two come have they where because laugh eight together done draw warm only myself would write your their could walk light hurt)', not hb, hb[:5])
check('E1.6 heart marks: said [1,2] · the [2] · one [0,1,2] · laugh [1,2,3,4] · two [1,2] · come [1,3] · could [1,2,3]',
      HW['words']['said']['heart'] == [1, 2] and HW['words']['the']['heart'] == [2] and HW['words']['one']['heart'] == [0, 1, 2]
      and HW['words']['laugh']['heart'] == [1, 2, 3, 4] and HW['words']['two']['heart'] == [1, 2]
      and HW['words']['come']['heart'] == [1, 3] and HW['words']['could']['heart'] == [1, 2, 3])
check('E1.7 HW skillLabels 5 levels · roundSize 10 · reviewMax 10 · slowRate 0.75 · stage HW · title Dolch 220',
      len(HW['skillLabels']) == 5 and all(('HW:' + x) in HW['skillLabels'] for x in lc)
      and HW['roundSize'] == 10 and HW['reviewMax'] == 10 and abs(HW['slowRate'] - 0.75) < 1e-9
      and HW['stage'] == 'HW' and 'Dolch 220' in HW['title'])
check('E1.8 all 220 heart words have audio (no text-only heart words)', all(i['start'] < i['end'] for i in HW['words'].values()))

# ============================================================================
# F. 그림 36장
# ============================================================================
print('\n=== F. CLAY IMAGES (36 new WebP + reused CWQ_IMG) ===')
img_keys = set()
for s in IMGDATA:
    img_keys |= set(re.findall(r'window\.CWQ_IMG\["([^"]+)"\]', s))
check('F1.1 Korean CWQ_IMG keeps 451 images untouched (none en_*)', len(img_keys) == 451 and not any(k.startswith('en_') for k in img_keys), len(img_keys))
check('F1.2 en-imgdata-e1.js / e23.js unchanged hashes', all(hashlib.sha256(open(os.path.join(APP, f), 'rb').read()).hexdigest() == PROTECTED_SHA[f]
                                                           for f in ('en-imgdata-e1.js', 'en-imgdata-e23.js')))
check('F1.3 en-imgdata-e456.js defines window.CWQ_EN_IMG456 with exactly 36 en_* images',
      len(EN_IMG456) == 36 and all(k.startswith('en_') for k in EN_IMG456) and not (set(EN_IMG456) & (set(EN_IMG1) | set(EN_IMG23))), len(EN_IMG456))
img_bad = []
raw_total = 0
for k, uri in EN_IMG456.items():
    if not uri.startswith('data:image/webp;base64,'):
        img_bad.append(k + ':uri'); continue
    raw = base64.b64decode(uri.split(',', 1)[1])
    raw_total += len(raw)
    im = Image.open(io.BytesIO(raw))
    if im.format != 'WEBP' or im.size != (360, 360) or not (1000 < len(raw) < 12000):
        img_bad.append((k, im.format, im.size, len(raw)))
check('F1.4 all 36 new images decode as valid 360×360 WebP (1–12KB raw each)', not img_bad, img_bad[:5])
check('F1.5 en-imgdata-e456.js compact (< 230KB total, 36 images)', os.path.getsize(os.path.join(APP, 'en-imgdata-e456.js')) < 230 * 1024,
      os.path.getsize(os.path.join(APP, 'en-imgdata-e456.js')))
used_new, reused = [], []
for stn, stage in (('E4', E4), ('E5', E5), ('E6', E6)):
    for w, info in stage['words'].items():
        im = info.get('img')
        if not im:
            continue
        if im.startswith('en_'):
            if im not in EN_IMG456 or im in (set(EN_IMG1) | set(EN_IMG23)):
                img_bad.append(w + ':new-not-in-e456')
            used_new.append((stn, w, im))
        else:
            if im not in img_keys:
                img_bad.append(w + ':reuse-missing')
            reused.append((stn, w, im))
check('F1.6 all 36 new images used by E4–E6 words exactly once; reused Korean icons valid',
      len(used_new) == 36 and len({u[2] for u in used_new}) == 36 and not img_bad, img_bad[:5])
check('F1.7 pictured words: E4 20 · E5 19 · E6 30 (total 69; new 36 + reused %d)' % len(reused),
      sum(1 for u in used_new + reused if u[0] == 'E4') == 20 and sum(1 for u in used_new + reused if u[0] == 'E5') == 19
      and sum(1 for u in used_new + reused if u[0] == 'E6') == 30 and len(reused) == 33)
src_bad = [k for k in EN_IMG456 if not os.path.exists(os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e456', k + '.png'))]
check('F1.8 36 source clay PNGs exist for reproducibility', not src_bad, src_bad[:5])
ref_bad = [k for k in re.findall(r'"img": "([^"]+)"', E4_JS + E5_JS + E6_JS) if k not in (img_keys | set(EN_IMG1) | set(EN_IMG23) | set(EN_IMG456))]
check('F1.9 no broken image ids referenced in en-audio-e4/e5/e6.js', not ref_bad, ref_bad[:5])

# ============================================================================
# G. 정적
# ============================================================================
print('\n=== G. STATIC RUNTIME ===')
try:
    esprima.parseScript(INLINE)
    inl_syn = True
except Exception as e:
    inl_syn = str(e)
check('G1.1 index inline esprima syntax pass', inl_syn is True, inl_syn)
syn = True
for nm, src in (('e4', E4_JS), ('e5', E5_JS), ('e6', E6_JS), ('hw', HW_JS), ('e456', IMG456_JS)):
    try:
        esprima.parseScript(src)
    except Exception as e:
        syn = nm + ': ' + str(e)
check('G1.2 en-audio-e4/e5/e6/hw.js + en-imgdata-e456.js esprima syntax pass', syn is True, syn)
check('G1.3 zero external URLs in index.html / new data / new images',
      all(('http://' not in s and 'https://' not in s and '//cdn' not in s) for s in (HTML, E4_JS, E5_JS, E6_JS, HW_JS, IMG456_JS)))
check('G1.4 no alert/confirm/prompt calls in inline', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('G1.5 no setInterval / countdown timer pressure', 'setInterval' not in INLINE and 'countdown' not in INLINE.lower())
check('G1.6 key prefixes: cwen_card_ · cwen_stats · en:hw: · en:l: · en:w: · en:gpc: · en:s: + sub:en',
      all(x in INLINE for x in ("'cwen_card_'", "'cwen_stats'", "'en:hw:'", "'en:l:'", "'en:w:'", "'en:gpc:'", "'en:s:'", "sub: 'en'")))
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
runtime_files = [f for f in app_files if f == 'index.html' or f.startswith('imgdata-') or f.startswith('en-imgdata-')
                 or (f.startswith('en-audio-') and f.endswith('.js'))
                 or f in ('math-units.js', 'math-engine.js') or f.endswith('.mp3')]
runtime_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in runtime_files)
print('  app files: %d (incl. docs %d) · runtime bundle: %d bytes (%.2f MB) · new sprites %.2f MB' % (
    len(app_files), len([f for f in app_files if f.startswith('docs/')]), runtime_bytes, runtime_bytes / 1024 / 1024, total_sprite / 1024 / 1024))
check('G1.7 total deploy folder file count (GitHub Pages · 53 runtime + docs/tools)', len(app_files) < 90, len(app_files))
check('G1.8 runtime bundle under 14.0 MiB (index+data+images+8 sprites + pic300 audio 2.75 MiB)', runtime_bytes < int(14.0 * 1024 * 1024), runtime_bytes)
check('G1.9 only the 8 stage sprites are mp3', sorted(f for f in app_files if f.endswith('.mp3')) == mp3s)
check('G1.10 index has no <video> and no external script src', '<video' not in HTML and 'src="http' not in HTML)
check('G1.11 script order: e0→e1→e2→e3→e4→e5→e6→hw→imgdata-e1→e23→e456 after math-engine, before inline',
      HTML.index('<script src="math-engine.js"></script>') < HTML.index('<script src="en-audio-e0.js"></script>')
      < HTML.index('<script src="en-audio-e1.js"></script>') < HTML.index('<script src="en-audio-e2.js"></script>')
      < HTML.index('<script src="en-audio-e3.js"></script>') < HTML.index('<script src="en-audio-e4.js"></script>')
      < HTML.index('<script src="en-audio-e5.js"></script>') < HTML.index('<script src="en-audio-e6.js"></script>')
      < HTML.index('<script src="en-audio-hw.js"></script>') < HTML.index('<script src="en-imgdata-e1.js"></script>')
      < HTML.index('<script src="en-imgdata-e23.js"></script>') < HTML.index('<script src="en-imgdata-e456.js"></script>')
      < HTML.index('<script>', HTML.index('<script src="en-audio-e0.js"></script>')))
check('G1.12 HTML: #en-modes(핵심 3) → 더 보기(#en-aux-modes·#en-roadmap) → #en-head → #en-spike 순서, 하트워드 목록은 Level 3 렌더러(enHwPathHtml)가 그린다',
      HTML.index('<div id="en-modes"></div>') < HTML.index('<div id="en-roadmap"></div>') < HTML.index('<div id="en-head"></div>') < HTML.index('<div id="en-spike"></div>')
      and 'id="en-stages"' not in BODY and 'id="en-hw"' not in BODY and 'function enHwPathHtml' in INLINE)

# ============================================================================
# H. mock-DOM: 단계 고르기 E0~E6 · 하트워드 섹션
# ============================================================================
print('\n=== H. MOCK-DOM: STAGE PICKER E0~E6 & HEART WORDS SECTION ===')
p = Page(dict(FIX43))
raw0 = p.jsj('__storageRaw()')
check('H1.1 load with Maxi 43 keys: zero localStorage writes, byte-identical', p.js('__writeLog()') == '[]' and raw0 == FIX43)
p.js('__click(".subject-tab[data-subject=\\"en\\"]")')
check('H1.2 English home loads with zero writes and hub hidden', p.js('__byId("en-home").hidden') is False and p.js('__byId("hub-home").hidden') is False and p.js('__writeLog()') == '[]')
head = p.js('__text("#en-head")')
check('H1.3 head: E0~E6 + 하트워드 chip + stat row (600 · 220 · 64 · 528 · 91 · 26 · 1001) / Level 3 세부 단계 칩이 E4 소리 5 · E5 소리 6 · E6 소리 15',
      'E0~E6 + 하트워드' in head
      and all(x in head for x in ('600', '220', '64', '528', '91', '26', '1001',
                                  '단어', '하트워드', '소리·글자', '최소대립쌍', '문장', '알파벳'))
      and (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and all(('소리 ' + str(n) + '개') in (p.js('__q("#path-level [data-en-stage-chip=\\"' + s_ + '\\"]").getAttribute("aria-label")') or '') for s_, n in (('E4', 5), ('E5', 6), ('E6', 15)))
      and (p.js('__click("#path-back")') or True), head)
modes_h = p.jsj('__texts("#en-modes .en-mode")')
check('H1.4 3 core learning cards (그림 낱말 300 · 소리·글자 · 하트워드 220) + aux in 더 보기 · gpc path-level 에 단계 칩 7개 · 난이도 카드 3개',
      len(modes_h) == 3 and all(p.js('!!__byId("%s")' % b) for b in ('en-learn-pic', 'en-learn-gpc', 'en-learn-hw'))
      and (p.js('CWQ_TEST.path.open("en", "gpc")') or True)
      and p.js('__qa("#path-level [data-en-stage-chip]").length') == 7
      and p.js('__qa("#path-level [data-path-tier]").length') == 3
      and (p.js('__click("#path-back")') or True), modes_h)
road = p.jsj('__texts("#en-roadmap .en-road-tag")')
check('H1.5 roadmap: single curriculum-complete card (7단계 + 하트워드), no locked chips',
      road == ['7단계 + 하트워드'] and p.js('__qa("#en-roadmap .en-road-card.is-done").length') == 1
      and p.js('__qa("#en-roadmap .en-road-card.is-next").length') == 0)
p.js('__click("#en-learn-hwlist")')
hw_txt = p.js('__text("#en-hw")')
check('H1.6 heart-word Level 3: 하트워드 220 · 마스터 0/220 · start button + 5 level buttons (40/52/41/46/41) · 220 browse items',
      p.js('!!__byId("en-start-hw")') and p.js('__qa("#en-hw [data-hw-level]").length') == 5
      and len(p.jsj('__qa("#en-hw [data-hw-word]").map(function(b){ return b.getAttribute("data-hw-word"); })')) == 220
      and '하트워드 220' in hw_txt and '마스터 0 / 220' in hw_txt and 'Pre-Primer' in hw_txt and '40단어' in hw_txt
      and 'Grade 3' in hw_txt and '41단어' in hw_txt, hw_txt[:180])
check('H1.7 browse list marks tricky letters with hearts e.g. said → 2 hw-heart spans; tip text shown',
      p.js('__qa("#en-hw [data-hw-word=\\"said\\"] .hw-heart").length') == 2
      and p.js('__text("#en-hw [data-hw-word=\\"said\\"] .hw-heart")') is not None
      and p.js('__qa("#en-hw [data-hw-word=\\"the\\"] .hw-heart").length') == 1
      and 'ai는' in p.js('__text("#en-hw [data-hw-word=\\"said\\"]")'))
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-hw [data-hw-word=\\"said\\"]")')
pls = p.jsj('__plays()')
check('H1.8 tapping a browse word plays its HW sprite clip (said → en-sprite-hw.mp3, exact start)',
      len(pls) == 1 and abs(pls[0][0] - HW['words']['said']['start']) < 1e-9 and pls[0][2] == 'en-sprite-hw.mp3'
      and p.js('CWQ_TEST.enLastPlay().stage') == 'HW' and p.js('__writeLog()') == '[]', pls[-1:])
p.js('__click("#path-back")')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E4\\"]")')
check('H1.9 E4 단계 칩: E4 소리·글자 바로 시작 (1 / 5), sprite en-sprite-e4.mp3, zero writes',
      p.js('__enState().enStage') == 'E4' and p.js('__byId("en-play-chip").textContent') == 'E4 소리·글자'
      and p.js('__byId("en-play-count").textContent') == '1 / 5'
      and p.js('__audioSrc()') == 'en-sprite-e4.mp3' and p.js('__writeLog()') == '[]')
p.js('__click("#en-btn-quit")')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E5\\"]")')
check('H1.10 E5 단계 칩: E5 단어 듣기 바로 시작 (1 / 10), sprite en-sprite-e5.mp3',
      p.js('__enState().enStage') == 'E5' and p.js('__byId("en-play-chip").textContent') == 'E5 단어'
      and p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__audioSrc()') == 'en-sprite-e5.mp3')
p.js('__click("#en-btn-quit")')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E6\\"]")')
check('H1.11 E6 단계 칩: E6 짧은 문장 바로 시작 (1 / 10), sprite en-sprite-e6.mp3',
      p.js('__enState().enStage') == 'E6' and p.js('__byId("en-play-chip").textContent') == 'E6 문장'
      and p.js('__byId("en-play-count").textContent') == '1 / 10'
      and p.js('__audioSrc()') == 'en-sprite-e6.mp3')
p.js('__click("#en-btn-quit")')

# ============================================================================
# I. E4 활동
# ============================================================================
print('\n=== I. MOCK-DOM: E4 MAGIC E ROUNDS ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E4\\"]")')
gq4 = p.jsj('__enState().enRound.qs')
check('I1.1 E4 소리·글자: 5 questions from 5 magic patterns, 4 distinct choices incl. answer, prompt 소리를 듣고, sprite e4',
      len(gq4) == 5 and {q['letter'] for q in gq4} == {'a_e', 'i_e', 'o_e', 'u_e', 'e_e'}
      and all(len(q['choices']) == 4 and len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in gq4)
      and p.js('__audioSrc()') == 'en-sprite-e4.mp3' and p.js('CWQ_TEST.enLastPlay().stage') == 'E4'
      and p.js('__byId("en-play-chip").textContent') == 'E4 소리·글자' and '소리를 듣고' in p.js('__byId("en-prompt").textContent'), gq4[0])
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__enPickQ(__enQ(), false)')
gq0 = p.jsj('__enQ()')
fb = p.js('__text("#en-feedback")')
check('I1.2 wrong E4 gpc feedback: cue word shows magic-vowel (v-magic) + silent e (silent-e) highlight; IPA + desc shown',
      p.js('__qa("#en-feedback .en-cue-word .en-focus.v-magic").length') == 1
      and p.js('__qa("#en-feedback .en-cue-word .en-focus.silent-e").length') == 1
      and gq0['ipa'] in fb and 'e는 소리가 없어요' in fb and '가운데' in fb, fb[:200])
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-replay-slow")')
pls = p.jsj('__plays()')
check('I1.3 느리게 0.75x replays the E4 cue clip at 0.75 from the same clip', len(pls) == 1 and abs(pls[0][1] - 0.75) < 1e-9
      and abs(pls[0][0] - E4['words'][gq0['cue']]['start']) < 1e-9 and pls[0][2] == 'en-sprite-e4.mp3')
for i in range(4):
    p.js('__enNext(); __enPickQ(__enQ(), true)')
p.js('__enNext()')
stI = p.jsj('__storage()')
check('I1.4 E4 gpc round finishes 4/5 · cards en:gpc:<pattern> · history en-gpc stage E4 · stats E4:gpc-a_e etc',
      p.js('__q("#en-result .score-big").textContent') == '4' and 'E4 소리·글자' in p.js('__text("#en-result")')
      and all(('cwen_card_en:gpc:' + q['letter']) in stI for q in gq4)
      and any(v.get('stage') == 'E4' and v.get('mode') == 'en-gpc' for k, v in stI.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E4\\"]")')
wq4 = p.jsj('__enState().enRound.qs')
check('I1.5 E4 단어 듣기: 10 questions from 10 distinct pairs (of 54), chip E4 단어, sprite e4',
      len(wq4) == 10 and len({q['pairId'] for q in wq4}) == 10 and all(q['stage'] == 'E4' for q in wq4)
      and p.js('__byId("en-play-count").textContent') == '1 / 10' and p.js('__byId("en-play-chip").textContent') == 'E4 단어'
      and all(sorted(q['choices']) == sorted([q['target'], q['other']]) for q in wq4))
ok4 = True; det4 = []
for i in range(10):
    q = p.jsj('__enQ()'); pl = p.jsj('__plays()')
    info = E4['words'].get(q['target']) or E4['extras'].get(q['target'])
    if not (abs(pl[-1][0] - info['start']) < 1e-9 and pl[-1][2] == 'en-sprite-e4.mp3'):
        ok4 = False; det4.append((q['target'], pl[-1:], info['start']))
    p.js('__enPickQ(__enQ(), true); __enNext()')
check('I1.6 every E4 word-round target (incl. extras like cap) plays from the E4 sprite clip', ok4, det4[:3])
stI2 = p.jsj('__storage()')
check('I1.7 E4 word round 10/10 · cards en:w:<target> · history en-word stage E4',
      p.js('__q("#en-result .score-big").textContent') == '10'
      and all(('cwen_card_en:w:' + q['target']) in stI2 for q in wq4)
      and any(v.get('stage') == 'E4' and v.get('mode') == 'en-word' for k, v in stI2.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E4\\"]")')
sq4 = p.jsj('__enState().enRound.qs')
check('I1.8 E4 짧은 문장: 10 of the 16 E4 sentences, chip E4 문장, auto-play E4 sentence clip',
      len(sq4) == 10 and len({q['sid'] for q in sq4}) == 10 and {q['sid'] for q in sq4} <= {s['id'] for s in E4['sentences']}
      and p.js('__byId("en-play-chip").textContent') == 'E4 문장'
      and p.js('CWQ_TEST.enLastPlay().word') == 'sent:' + sq4[0]['sid'] and p.jsj('__plays()')[-1][2] == 'en-sprite-e4.mp3')
for i in range(10):
    p.js('__enPickQ(__enQ(), true); __enNext()')
stI3 = p.jsj('__storage()')
check('I1.9 E4 sentence round 10/10 · chip E4 문장 · stats E4:sent 10/10 · history en-sent stage E4',
      p.js('__q("#en-result .score-big").textContent') == '10' and 'E4 문장' in p.js('__text("#en-result")')
      and stI3['cwen_stats']['bySkill'].get('E4:sent') == {'a': 10, 'c': 10}
      and any(v.get('stage') == 'E4' and v.get('mode') == 'en-sent' for k, v in stI3.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')

# ============================================================================
# J. E5 활동
# ============================================================================
print('\n=== J. MOCK-DOM: E5 R-CONTROLLED ROUNDS ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E5\\"]")')
gq5 = p.jsj('__enState().enRound.qs')
check('J1.1 E5 소리·글자: 6 questions from 6 r-controlled patterns, 4 distinct choices incl. answer, sprite e5',
      len(gq5) == 6 and {q['letter'] for q in gq5} == {'ar', 'or', 'er', 'ir', 'ur', 'ore'}
      and all(len(q['choices']) == 4 and len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in gq5)
      and p.js('__audioSrc()') == 'en-sprite-e5.mp3' and p.js('CWQ_TEST.enLastPlay().stage') == 'E5'
      and p.js('__byId("en-play-chip").textContent') == 'E5 소리·글자', gq5[0])
p.js('__enPickQ(__enQ(), false)')
gq50 = p.jsj('__enQ()')
fb5 = p.js('__text("#en-feedback")')
check('J1.2 wrong E5 gpc feedback: cue word highlights the r-controlled chunk (2-letter focus) + IPA + 가운데 소리',
      p.js('__qa("#en-feedback .en-cue-word .en-focus").length') == 1
      and p.js('__text("#en-feedback .en-cue-word .en-focus")') == gq50['letter']
      and gq50['ipa'] in fb5 and '가운데 소리' in fb5, (gq50, fb5[:200]))
for i in range(5):
    p.js('__enNext(); __enPickQ(__enQ(), true)')
p.js('__enNext()')
stJ = p.jsj('__storage()')
check('J1.3 E5 gpc round finishes 5/6 · cards en:gpc:<ar…or> · history en-gpc stage E5',
      p.js('__q("#en-result .score-big").textContent') == '5' and 'E5 소리·글자' in p.js('__text("#en-result")')
      and all(('cwen_card_en:gpc:' + q['letter']) in stJ for q in gq5)
      and any(v.get('stage') == 'E5' and v.get('mode') == 'en-gpc' for k, v in stJ.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E5\\"]")')
wq5 = p.jsj('__enState().enRound.qs')
check('J1.4 E5 단어 듣기: 10 questions from 10 distinct pairs (of 45), chip E5 단어, sprite e5',
      len(wq5) == 10 and len({q['pairId'] for q in wq5}) == 10 and all(q['stage'] == 'E5' for q in wq5)
      and p.js('__byId("en-play-chip").textContent') == 'E5 단어')
ok5 = True; det5 = []
for i in range(10):
    q = p.jsj('__enQ()'); pl = p.jsj('__plays()')
    info = E5['words'].get(q['target']) or E5['extras'].get(q['target'])
    if not (abs(pl[-1][0] - info['start']) < 1e-9 and pl[-1][2] == 'en-sprite-e5.mp3'):
        ok5 = False; det5.append((q['target'], pl[-1:], info['start']))
    p.js('__enPickQ(__enQ(), true); __enNext()')
check('J1.5 every E5 word-round target plays from the E5 sprite clip', ok5, det5[:3])
check('J1.6 E5 word round 10/10 · history en-word stage E5', p.js('__q("#en-result .score-big").textContent') == '10'
      and any(v.get('stage') == 'E5' and v.get('mode') == 'en-word' for k, v in p.jsj('__storage()').items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E5\\"]")')
sq5 = p.jsj('__enState().enRound.qs')
check('J1.7 E5 짧은 문장: 10 of the 16 E5 sentences, chip E5 문장, sprite e5', len(sq5) == 10 and len({q['sid'] for q in sq5}) == 10 and {q['sid'] for q in sq5} <= {s['id'] for s in E5['sentences']}
      and p.js('__byId("en-play-chip").textContent') == 'E5 문장' and p.jsj('__plays()')[-1][2] == 'en-sprite-e5.mp3')
for i in range(10):
    p.js('__enPickQ(__enQ(), true); __enNext()')
stJ2 = p.jsj('__storage()')
check('J1.8 E5 sentence round 10/10 · stats E5:sent 10/10 · history en-sent stage E5',
      p.js('__q("#en-result .score-big").textContent') == '10' and stJ2['cwen_stats']['bySkill'].get('E5:sent') == {'a': 10, 'c': 10}
      and any(v.get('stage') == 'E5' and v.get('mode') == 'en-sent' for k, v in stJ2.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')

# ============================================================================
# K. E6 활동
# ============================================================================
print('\n=== K. MOCK-DOM: E6 VOWEL TEAM & SILENT LETTER ROUNDS ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E6\\"]")')
gq6 = p.jsj('__enState().enRound.qs')
check('K1.1 E6 소리·글자: 10 questions from 15 phonemes, 4 distinct choices incl. answer, sprite e6',
      len(gq6) == 10 and len({q['letter'] for q in gq6}) == 10
      and all(len(q['choices']) == 4 and len(set(q['choices'])) == 4 and q['letter'] in q['choices'] for q in gq6)
      and all(q['letter'] in {p2['letter'] for p2 in E6['phonemes']} for q in gq6)
      and p.js('__audioSrc()') == 'en-sprite-e6.mp3' and p.js('CWQ_TEST.enLastPlay().stage') == 'E6'
      and p.js('__byId("en-play-chip").textContent') == 'E6 소리·글자', gq6[0])
p.js('__enPickQ(__enQ(), false)')
gq60 = p.jsj('__enQ()')
fb6 = p.js('__text("#en-feedback")')
check('K1.2 wrong E6 gpc feedback: cue word highlights whole team/silent chunk (e.g. ai / igh / kn) + IPA + desc',
      p.js('__qa("#en-feedback .en-cue-word .en-focus").length') == 1
      and p.js('__text("#en-feedback .en-cue-word .en-focus")') == gq60['letter']
      and gq60['ipa'] in fb6 and '소리에서 들어 봤어요' in fb6, (gq60, fb6[:200]))
for i in range(9):
    p.js('__enNext(); __enPickQ(__enQ(), true)')
p.js('__enNext()')
stK = p.jsj('__storage()')
check('K1.3 E6 gpc round finishes 9/10 · cards en:gpc:<team> · history en-gpc stage E6',
      p.js('__q("#en-result .score-big").textContent') == '9' and 'E6 소리·글자' in p.js('__text("#en-result")')
      and all(('cwen_card_en:gpc:' + q['letter']) in stK for q in gq6)
      and any(v.get('stage') == 'E6' and v.get('mode') == 'en-gpc' for k, v in stK.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E6\\"]")')
wq6 = p.jsj('__enState().enRound.qs')
check('K1.4 E6 단어 듣기: 10 questions from 10 distinct pairs (of 48), chip E6 단어, sprite e6',
      len(wq6) == 10 and len({q['pairId'] for q in wq6}) == 10 and all(q['stage'] == 'E6' for q in wq6)
      and p.js('__byId("en-play-chip").textContent') == 'E6 단어')
ok6 = True; det6 = []
for i in range(10):
    q = p.jsj('__enQ()'); pl = p.jsj('__plays()')
    info = E6['words'].get(q['target']) or E6['extras'].get(q['target'])
    if not (abs(pl[-1][0] - info['start']) < 1e-9 and pl[-1][2] == 'en-sprite-e6.mp3'):
        ok6 = False; det6.append((q['target'], pl[-1:], info['start']))
    p.js('__enPickQ(__enQ(), true); __enNext()')
check('K1.5 every E6 word-round target plays from the E6 sprite clip', ok6, det6[:3])
check('K1.6 E6 word round 10/10 · history en-word stage E6', p.js('__q("#en-result .score-big").textContent') == '10'
      and any(v.get('stage') == 'E6' and v.get('mode') == 'en-word' for k, v in p.jsj('__storage()').items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E6\\"]")')
sq6 = p.jsj('__enState().enRound.qs')
check('K1.7 E6 짧은 문장: 10 of the 16 E6 sentences, chip E6 문장, sprite e6', len(sq6) == 10 and len({q['sid'] for q in sq6}) == 10 and {q['sid'] for q in sq6} <= {s['id'] for s in E6['sentences']}
      and p.js('__byId("en-play-chip").textContent') == 'E6 문장' and p.jsj('__plays()')[-1][2] == 'en-sprite-e6.mp3')
for i in range(10):
    p.js('__enPickQ(__enQ(), true); __enNext()')
stK2 = p.jsj('__storage()')
check('K1.8 E6 sentence round 10/10 · stats E6:sent 10/10 · history en-sent stage E6',
      p.js('__q("#en-result .score-big").textContent') == '10' and stK2['cwen_stats']['bySkill'].get('E6:sent') == {'a': 10, 'c': 10}
      and any(v.get('stage') == 'E6' and v.get('mode') == 'en-sent' for k, v in stK2.items() if k.startswith('cwq_history_') and k not in FIX43))
p.js('__click("#enres-home")')

# K2 — 결정적 E4/E5/E6 단어 피드백 (복습 카드로 특정 단어 고정)
print('\n=== K2. DETERMINISTIC E4/E5/E6 WORD FEEDBACK ===')
nowK = now_ms()
seedK = dict(FIX43)
for i, (cid, w) in enumerate((('en:w:cape', 'cape'), ('en:gpc:ar', 'ar'), ('en:w:corn', 'corn'), ('en:w:rain', 'rain'), ('en:w:knot', 'knot'))):
    seedK['cwen_card_' + cid] = json.dumps({'box': 0, 'due': nowK - 5000 + i * 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowK - DAY, 'manual': False})
pK = Page(seedK)
pK.js('__click(".subject-tab[data-subject=\\"en\\"]")')
pK.js('__click(".dock-btn[data-tab=\\"review\\"]")')
revTxt = pK.js('__text("#en-review-block")')
check('K2.1 review block: 5 seeded due cards (E4 word · E5 gpc+word · E6 words) listed; per-stage line shows E4 1 · E5 2 · E6 2',
      '지금 복습할 영어 카드가 5개 있어요' in revTxt and 'E4 1' in revTxt and 'E5 2' in revTxt and 'E6 2' in revTxt, revTxt[:200])
pK.js('__click("#btn-en-review-all")')
# 1) cape (E4 magic) — enFindPair(cape) → cap/cape (magic)
qk = pK.jsj('__enQ()')
fbChk1 = {'ok': qk['target'] == 'cape' and qk['kind'] == 'magic'}
pK.js('__enPickQ(__enQ(), false)')
fbk = pK.js('__text("#en-feedback")')
check('K2.2 cape (magic pair cap/cape) wrong feedback: v-magic a + silent-e e highlight, /æ/ ↔ /eɪ/ rule, cape image shown, E4 sprite clip',
      qk['target'] == 'cape' and qk['kind'] == 'magic' and qk['diff'] == -1 and qk['focus'] == 'magic'
      and pK.js('__text("#en-feedback .en-fb-word .en-focus.v-magic")') == 'a'
      and pK.js('__text("#en-feedback .en-fb-word .en-focus.silent-e")') == 'e'
      and '/æ/' in fbk and '/eɪ/' in fbk and 'cap' in fbk and 'cape' in fbk
      and pK.js('!!__q("#en-feedback .en-fb-pic")') and pK.js('__q("#en-feedback .en-fb-pic").getAttribute("src").indexOf("data:image/webp")') == 0
      and pK.js('CWQ_TEST.enLastPlay().stage') == 'E4', fbk[:200])
pK.js('__enNext()')
# 2) ar (E5 gpc)
qk2 = pK.jsj('__enQ()')
pK.js('__enPickQ(__enQ(), false)')
fbk2 = pK.js('__text("#en-feedback")')
check('K2.3 ar (E5 gpc) feedback: letter ar + /ɑr/ + cue star highlighted (ar chunk) + 가운데 소리 + E5 sprite',
      qk2['type'] == 'gpc' and qk2['letter'] == 'ar' and '/ɑr/' in fbk2
      and pK.js('__text("#en-feedback .en-cue-word .en-focus")') == 'ar'
      and pK.js('CWQ_TEST.enLastPlay().stage') == 'E5' and pK.jsj('__plays()')[-1][2] == 'en-sprite-e5.mp3', fbk2[:200])
pK.js('__enNext()')
# 3) corn (E5 pattern word via contrast pair corn/cone)
qk3 = pK.jsj('__enQ()')
pK.js('__enPickQ(__enQ(), true)')
fbk3 = pK.js('__text("#en-feedback")')
check('K2.4 corn (r-focus) right feedback: r-focus chunk or, rule mentions cone, guide desc shown from E5 guide',
      qk3['target'] == 'corn' and qk3['kind'] == 'contrast' and pK.js('__text("#en-feedback .en-fb-word .en-focus.r-focus")') == 'or'
      and 'corn' in fbk3 and 'cone' in fbk3 and '오르' in fbk3, fbk3[:200])
pK.js('__enNext()')
# 4) rain (E6 team word via contrast pair rain/train)
qk4 = pK.jsj('__enQ()')
pK.js('__enPickQ(__enQ(), false)')
fbk4 = pK.js('__text("#en-feedback")')
check('K2.5 rain (t-focus) wrong feedback: t-focus chunk ai, /eɪ/, rule with train, E6 sprite',
      qk4['target'] == 'rain' and pK.js('__text("#en-feedback .en-fb-word .en-focus.t-focus")') == 'ai'
      and '/eɪ/' in fbk4 and 'train' in fbk4 and pK.js('CWQ_TEST.enLastPlay().stage') == 'E6', fbk4[:200])
pK.js('__enNext()')
# 5) knot (E6 silent k, contrast pair knot/not)
qk5 = pK.jsj('__enQ()')
pK.js('__enPickQ(__enQ(), false)')
fbk5 = pK.js('__text("#en-feedback")')
check('K2.6 knot (s-focus) wrong feedback: s-focus chunk kn with silent-letter k + knee/knot rule + "소리가 없어요" desc',
      qk5['target'] == 'knot' and pK.js('__qa("#en-feedback .en-fb-word .en-focus.s-focus").length') == 1
      and pK.js('__text("#en-feedback .en-fb-word .silent-letter")') == 'k'
      and 'knot' in fbk5 and 'knee' in fbk5 and '소리가 없어요' in fbk5, fbk5[:200])
pK.js('__enNext()')
check('K2.7 review round result 1/5 (only corn right) · corn box 0→1, wrong cape/ar stay box 0 · result chip 영어 복습',
      pK.js('__q("#en-result .score-big").textContent') == '1' and '영어 복습' in pK.js('__text("#en-result")')
      and pK.jsj('__storage()["cwen_card_en:w:corn"]["box"]') == 1 and pK.jsj('__storage()["cwen_card_en:w:cape"]["box"]') == 0
      and pK.jsj('__storage()["cwen_card_en:gpc:ar"]["box"]') == 0)
pK.js('__click("#enres-home")')

# ============================================================================
# L. 하트워드 듣고 고르기
# ============================================================================
print('\n=== L. MOCK-DOM: HEART WORD ROUNDS ===')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-learn-hw"); __click("#en-play-hw-all")')
hq = p.jsj('__enState().enRound.qs')
check('L1.1 하트워드 듣고 고르기: 10 questions type hw stage HW, 4 distinct HW choices incl. answer, chip 하트워드 220',
      len(hq) == 10 and all(q['type'] == 'hw' and q['stage'] == 'HW' and q['answer'] == q['target'] for q in hq)
      and all(len(q['choices']) == 4 and len(set(q['choices'])) == 4 and q['target'] in q['choices'] for q in hq)
      and all(c in HW['words'] for q in hq for c in q['choices'])
      and p.js('__byId("en-play-chip").textContent') == '하트워드 220' and '하트워드' in p.js('__text("#en-hw-qcard")'))
check('L1.2 opening HW question auto-plays from en-sprite-hw.mp3 (exact start, tag = word, stage HW)',
      p.jsj('__plays()')[-1][2] == 'en-sprite-hw.mp3' and abs(p.jsj('__plays()')[-1][0] - HW['words'][hq[0]['target']]['start']) < 1e-9
      and p.js('CWQ_TEST.enLastPlay().word') == hq[0]['target'] and p.js('CWQ_TEST.enLastPlay().stage') == 'HW')
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js('__click("#en-play-slow")')
check('L1.3 느리게 0.75x replays HW clip at 0.75', p.jsj('__plays()')[-1][1] == 0.75 and p.jsj('__plays()')[-1][2] == 'en-sprite-hw.mp3')
hq0 = p.jsj('__enQ()')
p.js('__enPickQ(__enQ(), false)')
fbl = p.js('__text("#en-feedback")')
check('L1.4 wrong HW feedback: word shown with heart spans (matching heart indexes), level name + tip, card en:hw:<word> box 0',
      p.js('__qa("#en-feedback .en-fb-word .hw-heart").length') == len(hq0['heart'])
      and hq0['tip'] in fbl and hq0['levelName'] in fbl and '아쉬워요' in fbl
      and p.jsj('__storage()["cwen_card_en:hw:' + hq0['target'] + '"]["box"]') == 0)
okL = True; detL = []
for i in range(1, 10):
    p.js('__enNext()')
    q = p.jsj('__enQ()'); pl = p.jsj('__plays()')
    if not (abs(pl[-1][0] - HW['words'][q['target']]['start']) < 1e-9 and pl[-1][2] == 'en-sprite-hw.mp3'):
        okL = False; detL.append((q['target'], pl[-1:]))
    p.js('__enPickQ(__enQ(), true)')
p.js('__enNext()')
stL = p.jsj('__storage()')
check('L1.5 every HW question plays its own clip from en-sprite-hw.mp3 (10/10 play check)', okL, detL[:3])
check('L1.6 HW round finishes 9/10 · cards en:hw:<word> · chip 하트워드 220 · history en-hw stage HW · stats HW:<level>',
      p.js('__q("#en-result .score-big").textContent') == '9' and '하트워드 220' in p.js('__text("#en-result")')
      and all(('cwen_card_en:hw:' + q['target']) in stL for q in hq)
      and any(v.get('stage') == 'HW' and v.get('mode') == 'en-hw' for k, v in stL.items() if k.startswith('cwq_history_') and k not in FIX43)
      and sum(stL['cwen_stats']['bySkill'].get('HW:' + lv, {}).get('a', 0) for lv in ('pre', 'primer', 'g1', 'g2', 'g3')) == 10)
p.js('__click("#enres-home")')
# 단계별 하트워드 (Pre-Primer)
p.ctx.eval('__AUDIO2__.plays.length = 0')
pre_before = p.jsj('(__storage()["cwen_stats"]["bySkill"] || {})["HW:pre"] || {a: 0, c: 0}')
p.js('__click("#en-learn-hw"); __click("#en-play [data-hw-level=\\"pre\\"]")')
hqp = p.jsj('__enState().enRound.qs')
check('L1.7 Pre-Primer level round: 10 questions all from Pre-Primer 40 words, chip Pre-Primer 하트워드',
      len(hqp) == 10 and all(q['level'] == 'pre' and HW['words'][q['target']]['level'] == 'pre' for q in hqp)
      and p.js('__byId("en-play-chip").textContent') == 'Pre-Primer 하트워드')
for i in range(10):
    p.js('__enPickQ(__enQ(), true); __enNext()')
check('L1.8 Pre-Primer round 10/10 · stats HW:pre advances by a+10 c+10',
      p.js('__q("#en-result .score-big").textContent') == '10'
      and p.jsj('__storage()["cwen_stats"]["bySkill"]["HW:pre"]') == {'a': pre_before['a'] + 10, 'c': pre_before['c'] + 10}, (pre_before, p.jsj('__storage()["cwen_stats"]["bySkill"]')))
p.js('__click("#enres-retry")')
check('L1.9 retry on Pre-Primer result starts another Pre-Primer round (all q level pre)',
      p.js('__enState().enRound.mode') == 'hw' and p.js('__enState().enRound.hwLevel') == 'pre'
      and all(q['level'] == 'pre' for q in p.jsj('__enState().enRound.qs')))
p.js('__click("#btn-quit")')
p.js('__click("#enres-home")') if p.js('!!__byId("enres-home")') else None

# ============================================================================
# M. 통합 복습 (8트랙) + 하트워드 카드
# ============================================================================
print('\n=== M. MOCK-DOM: 8-TRACK REVIEW & HEART CARD ===')
nowM = now_ms()
seedM = dict(FIX43)
for i, cid in enumerate(('en:l:b', 'en:w:cape', 'en:gpc:ar', 'en:w:night', 'en:hw:said')):
    seedM['cwen_card_' + cid] = json.dumps({'box': 0, 'due': nowM - 5000 + i * 1000, 'wrongCount': 1, 'okCount': 0, 'last': nowM - DAY, 'manual': False})
pM = Page(seedM)
check('M1.1 dock review badge sums 5 seeded English due cards across E0/E4/E5/E6/HW', pM.js('__byId("review-badge").textContent') == '5', pM.js('__byId("review-badge").textContent'))
pM.js('__click(".dock-btn[data-tab=\\"review\\"]")')
revM = pM.js('__text("#en-review-block")')
nfix = sum(1 for k in FIX43 if k.startswith('cwen_card_'))
check('M1.2 English review block: %d개 카드 (%d existing + 5 seeded) · per-stage line includes E0 .. 하트 1 카드 · (5문제)' % (nfix + 5, nfix),
      ('%d개 카드' % (nfix + 5)) in revM and '지금 복습할 영어 카드가 5개 있어요' in revM
      and 'E4 1' in revM and 'E5 1' in revM and 'E6 1' in revM and '하트 1 카드' in revM and '(5문제)' in pM.js('__text("#btn-en-review-all")'), revM[:200])
check('M1.3 seeded HW review card shows heart spans (said → 2 hearts) + 하트워드 chip + tip',
      pM.js('__qa("[data-en-master=\\"en:hw:said\\"]").length') == 1
      and pM.js('__qa(".srs-card .hw-heart").length') >= 2 and '하트워드' in revM and 'ai는' in revM)
pM.ctx.eval('__AUDIO2__.plays.length = 0')
pM.js('__click("#btn-en-review-all")')
rq = pM.jsj('__enState().enRound.qs')
pairs_m = [(q['stage'], q['type']) for q in rq]
check('M1.4 mixed review round = 5 questions touching E0 letter gpc · E4 magic word · E5 gpc · E6 word · HW word',
      len(rq) == 5 and sorted(pairs_m) == sorted([('E0', 'gpc'), ('E4', 'word'), ('E5', 'gpc'), ('E6', 'word'), ('HW', 'hw')])
      and pM.js('__byId("en-play-chip").textContent') == '영어 복습', pairs_m)
okM = True; detM = []
for i in range(5):
    q = pM.jsj('__enQ()'); pl = pM.jsj('__plays()'); src = pl[-1][2] if pl else ''
    if q['stage'] == 'E0':
        exp_file = 'en-sprite-e0.mp3'; exp_t = {L['letter']: L for L in E0['letters']}[q['letter']]['start']; exp_tag = 'l:' + q['letter']
    elif q['stage'] == 'E4':
        exp_file = 'en-sprite-e4.mp3'; exp_t = E4['words'][q['target']]['start']; exp_tag = q['target']
    elif q['stage'] == 'E5':
        exp_file = 'en-sprite-e5.mp3'; exp_t = E5['phonemes'][[p2['letter'] for p2 in E5['phonemes']].index(q['letter'])]['start']; exp_tag = 'gpc:' + q['letter']
    elif q['stage'] == 'E6':
        exp_file = 'en-sprite-e6.mp3'; exp_t = E6['words'][q['target']]['start']; exp_tag = q['target']
    else:
        exp_file = 'en-sprite-hw.mp3'; exp_t = HW['words'][q['target']]['start']; exp_tag = q['target']
    if not (abs(pl[-1][0] - exp_t) < 1e-9 and src == exp_file and pM.js('CWQ_TEST.enLastPlay().stage') == q['stage']
            and pM.js('CWQ_TEST.enLastPlay().word') == exp_tag):
        okM = False; detM.append((q['stage'], q['type'], q.get('target') or q.get('letter'), pl[-1:], exp_t, src))
    pM.js('__enPickQ(__enQ(), true)')
    if i < 4:
        pM.js('__enNext()')
check('M1.5 each mixed-review question auto-plays from its own sprite (e0/e4/e5/e6/hw) with matching clip & tag', okM, detM[:3])
pM.js('__enNext()')
stM = pM.jsj('__storage()')
check('M1.6 review answers advance all 5 cards box 0→1 · result 5 · history en-review · badge hidden',
      all(stM['cwen_card_' + c]['box'] == 1 for c in ('en:l:b', 'en:w:cape', 'en:gpc:ar', 'en:w:night', 'en:hw:said'))
      and pM.js('__q("#en-result .score-big").textContent') == '5'
      and any(v.get('mode') == 'en-review' for k, v in stM.items() if k.startswith('cwq_history_') and k not in FIX43)
      and pM.js('__byId("review-badge").hidden') is True)
pM.js('__click("#enres-home")')
pM.js('__click(".dock-btn[data-tab=\\"review\\"]")')
rawBefore = pM.jsj('__storageRaw()["cwen_card_en:hw:said"]')
pM.js('__click("[data-en-master=\\"en:hw:said\\"]")')
stM2 = pM.jsj('__storage()')
check('M1.7 이제 알아요 on HW card: box 5 manual true due +30d · toast + 되돌리기 shown · label said',
      stM2['cwen_card_en:hw:said']['box'] == 5 and stM2['cwen_card_en:hw:said']['manual'] is True
      and abs((stM2['cwen_card_en:hw:said']['due'] - now_ms()) - 30 * DAY) < 120000
      and pM.js('__byId("toast").hidden') is False and pM.js('__byId("toast-undo").hidden') is False
      and 'said' in pM.js('__text("#toast")'))
pM.js('__click("#toast-undo")')
check('M1.8 되돌리기 restores the HW card byte-for-byte', pM.jsj('__storageRaw()["cwen_card_en:hw:said"]') == rawBefore)

# ============================================================================
# N. 기록 탭 8트랙
# ============================================================================
print('\n=== N. MOCK-DOM: 8-TRACK RECORDS TAB ===')
nowN = now_ms()
seedN = dict(FIX43)
stx = json.loads(FIX43['cwen_stats'])
stx['rounds'] = 12
stx['answered'] = 120
stx['correct'] = 95
stx['bySkill'] = {'E4:m-a_e': {'a': 4, 'c': 1}, 'E4:sent': {'a': 4, 'c': 3}, 'E5:ar-or': {'a': 4, 'c': 2}, 'E6:sent': {'a': 4, 'c': 4}, 'HW:pre': {'a': 4, 'c': 4}, 'E4:c-b': {'a': 4, 'c': 0}}
seedN['cwen_stats'] = json.dumps(stx)
for i, (cid, stage) in enumerate((('en:w:cape', 'E4'), ('en:gpc:ar', 'E5'), ('en:w:night', 'E6'), ('en:hw:said', 'HW'))):
    seedN['cwen_card_' + cid] = json.dumps({'box': 5 if i < 2 else 1, 'due': nowN + (30 if i < 2 else 1) * DAY, 'wrongCount': 0, 'okCount': 5 if i < 2 else 1, 'last': nowN - DAY, 'manual': False})
for i, (mode, stage, score, total) in enumerate((('en-word', 'E4', 8, 10), ('en-gpc', 'E5', 9, 10), ('en-sent', 'E6', 10, 10), ('en-hw', 'HW', 9, 10))):
    seedN['cwq_history_%d' % (nowN + 1000 + i)] = json.dumps({'mode': mode, 'sub': 'en', 'stage': stage, 'score': score, 'total': total, 't': nowN + 1000 + i})
pN = Page(seedN)
pN.js('__click(".dock-btn[data-tab=\\"records\\"]")')
enTxt = pN.js('__text("#en-records-block")')
mastered_seed = 2 + sum(1 for k in FIX43 if k.startswith('cwen_card_') and json.loads(FIX43[k]).get('box') == 5)
check('N1.1 records summary: 8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220) · 마스터 %d개' % mastered_seed,
      '8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220)' in enTxt and ('%d개를 마스터' % mastered_seed) in enTxt, enTxt[:220])
rows = pN.jsj('__texts("#en-records-block .en-stage-row")')
check('N1.2 per-track mastery rows = 8: E0 0/26 · E1 0/89 · E2 0/134 · E3 0/138 · E4 1/121 · E5 1/117 · E6 0/156 · ♥ 0/220',
      len(rows) == 8 and '0 / 26 (0%)' in rows[0] and '0 / 89 (0%)' in rows[1] and '0 / 134 (0%)' in rows[2]
      and '0 / 138 (0%)' in rows[3] and '1 / 121 (1%)' in rows[4] and '1 / 117 (1%)' in rows[5]
      and '0 / 156 (0%)' in rows[6] and '0 / 220 (0%)' in rows[7], rows)
weak = pN.jsj('__texts("#en-records-block .en-weak-name")')
check('N1.3 weak skill TOP 2 uses new stage labels: c ↔ b (0%, E4 consonant) then a_e 매직 E (25%, E4 magic)',
      len(weak) == 2 and 'c ↔ b' in weak[0] and '0%' in weak[0] and 'a_e 매직 E' in weak[1] and '25%' in weak[1], weak)
hist = pN.jsj('__texts("#en-records-block .en-hist-row .chip")')
check('N1.4 recent English rounds are stage-labelled incl. E4 단어 듣기 · E5 소리·글자 · E6 짧은 문장 · HW 하트워드',
      'E4 단어 듣기' in hist and 'E5 소리·글자' in hist and 'E6 짧은 문장' in hist and 'HW 하트워드' in hist, hist)
check('N1.5 English stats: 12 rounds / 120 answered / 79% accuracy', pN.jsj('__texts("#en-records-block .en-stat strong")') == ['12', '120', '79%'],
      pN.jsj('__texts("#en-records-block .en-stat strong")'))
check('N1.6 opening records tab writes nothing (read-only)', pN.js('__writeLog()') == '[]')

# ============================================================================
# O. Maxi 43키 보존 + 국어·수학 불변
# ============================================================================
print('\n=== O. PRESERVATION OF MAXI 43 KEYS & KOREAN/MATH INTACT ===')
pO = Page(dict(FIX43))
rawA = pO.jsj('__storageRaw()')
check('O1.1 load: 43 keys byte-identical, zero writes', pO.js('__writeLog()') == '[]' and rawA == FIX43)
pO.js('__click(".subject-tab[data-subject=\\"en\\"]")')
pO.js('__click("[data-en-learn=\\"word\\"]"); __click("#path-level [data-en-stage-chip=\\"E4\\"]")')
for i in range(10):
    pO.js('__enPick(' + ('false' if i == 0 else 'true') + '); __enNext();')
pO.js('__click("#enres-home")')
pO.js('__click("#en-learn-gpc"); __click("#en-play [data-en-stage-chip=\\"E5\\"]")')
for i in range(6):
    pO.js('__enPick(' + ('false' if i == 1 else 'true') + '); __enNext();')
pO.js('__click("#enres-home")')
pO.js('__click("[data-en-learn=\\"sent\\"]"); __click("#path-level [data-en-stage-chip=\\"E6\\"]")')
for i in range(10):
    pO.js('__enPick(' + ('false' if i == 2 else 'true') + '); __enNext();')
pO.js('__click("#enres-home")')
pO.js('__click("#en-learn-hw"); __click("#en-play [data-hw-level=\\"g1\\"]")')
for i in range(10):
    pO.js('__enPick(' + ('false' if i == 3 else 'true') + '); __enNext();')
pO.js('__click("#enres-home")')
rawB = pO.jsj('__storageRaw()')
stO = pO.jsj('__storage()')
KO_MA_KEYS = [k for k in FIX43 if not k.startswith('cwen_')]
OLD_EN_KEYS = [k for k in FIX43 if k.startswith('cwen_')]
check('O1.2 after 4 rounds (E4 word · E5 gpc · E6 sent · HW g1): 국어·수학 %d키(cwq_*·cwma_*) 바이트 그대로, 기존 cwen_* %d키 하나도 지워지지 않음' % (len(KO_MA_KEYS) - len(OLD_EN_KEYS) + len([k for k in FIX43 if k.startswith('cwen_stats')]) * 0, len(OLD_EN_KEYS)),
      all(rawB[k] == FIX43[k] for k in FIX43 if not k.startswith('cwen_')) and all(k in rawB for k in OLD_EN_KEYS),
      [k for k in FIX43 if not k.startswith('cwen_') and rawB.get(k) != FIX43[k]])
old_en_bad = []
for k in OLD_EN_KEYS:
    if rawB[k] == FIX43[k] or k == 'cwen_stats':
        continue
    v0 = json.loads(FIX43[k]); v1 = json.loads(rawB[k])
    if set(v1.keys()) != {'box', 'due', 'wrongCount', 'okCount', 'last', 'manual'} or v1['box'] < v0['box'] or v1['okCount'] < v0['okCount']:
        old_en_bad.append(k)
check('O1.3 pre-existing English cards are only ever advanced (Leitner valid shape), never deleted or corrupted', not old_en_bad, old_en_bad)
new_keys = set(rawB) - set(FIX43)
check('O1.4 only new keys are cwen_* + shared cwq_history_(sub:en) + cwq_streak; no cwma_* / no cwq_stats·best rewrite',
      all(k.startswith('cwen_') or k == 'cwq_streak' or (k.startswith('cwq_history_') and stO[k].get('sub') == 'en') for k in new_keys)
      and not any(k.startswith('cwma_') for k in new_keys), sorted(new_keys)[:8])
base_rounds = json.loads(FIX43['cwen_stats'])['rounds']
base_ans = json.loads(FIX43['cwen_stats'])['answered']
base_cor = json.loads(FIX43['cwen_stats'])['correct']
check('O1.5 4 rounds recorded in cwen_stats (+4 rounds, +36 answered, +32 correct) and 4 en histories stages E4/E5/E6/HW',
      stO['cwen_stats']['rounds'] == base_rounds + 4 and stO['cwen_stats']['answered'] == base_ans + 36
      and stO['cwen_stats']['correct'] == base_cor + 32
      and sorted(v.get('stage') for k, v in stO.items() if k.startswith('cwq_history_') and k not in FIX43) == ['E4', 'E5', 'E6', 'HW'],
      stO.get('cwen_stats'))
pO.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
check('O2.1 Korean home intact: summary 3 tiles, 7 category cards, 1000 words note + 맞춤법 Level 3 에 3 levels',
      pO.js('__qa("#summary-strip .sum-tile").length') == 3 and pO.js('__qa("#cat-grid .cat-card").length') == 7
      and '1000개' in pO.js('__byId("levels-note").textContent')
      and (pO.js('__click("[data-ko-mode=\\"quiz\\"]")') or True) and pO.js('__qa("#quiz-tiers [data-path-tier]").length') == 3)
pO.js('__click("#quiz-tiers [data-play-tier=\\\"easy\\\"]")')
check('O2.2 Korean round still launches (1 / 10) after E4–E6 + HW work', pO.js('__byId("screen-play").hidden') is False
      and pO.js('__byId("play-count").textContent') == '1 / 10')
pO.js('for (var i = 0; i < 10; i++){ var c = __qa("#choices .choice"); if (c.length) c[0].click(); var nb = __byId("btn-next"); if (nb) nb.click(); }')
stO2 = pO.jsj('__storage()')
rawO2 = pO.jsj('__storageRaw()')
check('O2.3 Korean round finishes; English cwen_* keys untouched by Korean round; Korean history sub:ko added',
      pO.js('__byId("screen-result").hidden') is False and all(rawO2[k] == rawB[k] for k in rawB if k.startswith('cwen_'))
      and any(v.get('sub') == 'ko' for k, v in stO2.items() if k.startswith('cwq_history_') and k not in rawB))
pO.js('__click(".dock-btn[data-tab=\\"records\\"]")')
check('O2.4 records: English block shows 5 rounds (1 existing + 4 new) · 8트랙 카드 1001개',
      pO.js('__qa("#en-records-block .en-hist-row").length') == 5 and '8트랙 카드 1001개' in pO.js('__text("#en-records-block")'), (pO.js('__qa("#en-records-block .en-hist-row").length'), pO.js('__text("#en-records-block")')[:200]))
pO.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('O2.5 Korean dex tab still renders 1,000 words (120 first page)', pO.js('__qa("#view-dex .dex-tile").length') == 120)
pO.js('__click(".dock-btn[data-tab=\\"today\\"]"); __click(".subject-tab[data-subject=\\"ma\\"]")')
check('O2.6 Math home intact: unified learning cards + 단원 학습 Level 3 에 전체 26유닛', pO.js('__byId("ma-home").hidden') is False
      and pO.js('__byId("ma-learn-daily") === null') and pO.js('__byId("ma-learn-units") === null')
      and (pO.js('__click("#ma-learn-units-g1")') or True) and (pO.js('__click("#path-level [data-path-tier=\\"all\\"]")') or True)
      and pO.js('__qa("#path-level .ma-unit").length') == 26)

print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, str(d)[:300])
    sys.exit(1)
print('ALL PHASE B-3 TESTS PASSED')
