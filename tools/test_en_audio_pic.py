# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 오프라인 음원(en-audio-pic-easy/mid/hard.js) 검증.

검사 항목
  A. 스프라이트 데이터·음질: 300/300 매핑(easy/mid/hard 100씩 · Kore) · base64 MP3 디코드 ·
     ffprobe 실길이 >= 모든 [start,end] · 클립 300개 길이 0.20~2.20s · 인덱스 겹침/역전 0 ·
     클립 사이 0.30s 무음 갭 · 헤드/테일 여유(무음 패딩) · 발화 RMS 존재(무음 클립 0) ·
     음량 정규화 범위
  B. 앱 연동(정적): pic 모드가 CWQ_EN_AUDIO_PIC 를 최우선 사용 · 0.75x 에서 preservesPitch ·
     tier 진입 시 지연 로딩(en-audio-pic-<tier>.js) · sw.js v5 + ASSETS 등록
  C. 런타임(quickjs mock DOM): easy/mid/hard 3개 tier 판에서 다시 듣기(1.0x)·느리게(0.75x)가
     모두 해당 tier 스프라이트의 정확한 [start,end] 로 재생 · 복습(pic) 경로도 동일
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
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

TIERS = ('easy', 'mid', 'hard')
AUDIO_FILES = {t: 'en-audio-pic-%s.js' % t for t in TIERS}
SR = 24000

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()
body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
INLINE = re.findall(r'<script>(.*?)</script>', HTML, re.S)[0]

PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:500])


# ---- 데이터 로드 (quickjs) ----
DC = quickjs.Context()
DC.eval('var window = globalThis;')
DC.eval(open(os.path.join(APP, 'en-pic-data.js'), encoding='utf-8').read())
for t in TIERS:
    p = os.path.join(APP, AUDIO_FILES[t])
    if os.path.exists(p):
        DC.eval(open(p, encoding='utf-8').read())
PIC = json.loads(DC.eval('JSON.stringify(window.CWQ_EN_PIC)'))
AUDIO = json.loads(DC.eval('JSON.stringify(window.CWQ_EN_AUDIO_PIC || {})'))
TIER_WORDS = {t: [it['w'] for it in PIC['items'] if it['tier'] == t] for t in TIERS}


class Audio:
    pass


def decode_pcm(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1',
                        '-f', 's16le', '-'], stdout=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


TMP = tempfile.mkdtemp(prefix='cwq-en-audio-pic-')

print('\n=== A. SPRITE DATA & AUDIO QUALITY ===')
check('A1 three tier files exist & quickjs loads window.CWQ_EN_AUDIO_PIC.{easy,mid,hard}',
      all(os.path.exists(os.path.join(APP, AUDIO_FILES[t])) for t in TIERS)
      and set(AUDIO.keys()) == set(TIERS),
      list(AUDIO.keys()))

loaded = {}
for t in TIERS:
    A = AUDIO.get(t) or {}
    meta_ok = (A.get('voice') == 'Kore' and A.get('count') == 100 and abs(A.get('gap', 0) - 0.30) < 1e-9
               and A.get('sr') == SR and A.get('kbps') == 48
               and 0.080 <= A.get('headPad', 0) <= 0.120 and 0.150 <= A.get('tailPad', 0) <= 0.200
               and isinstance(A.get('b64'), str) and len(A.get('b64', '')) > 10000)
    check('A2.%s %s meta: voice Kore · count 100 · gap 0.30s · 24kHz mono 48kbps · head/tail pad %.0f/%.0fms' % (
        t, t, (A.get('headPad') or 0) * 1000, (A.get('tailPad') or 0) * 1000), meta_ok,
        {k: A.get(k) for k in ('voice', 'count', 'gap', 'sr', 'kbps', 'headPad', 'tailPad')})

    mp = A.get('map') or {}
    missing = [w for w in TIER_WORDS[t] if w not in mp]
    extra = [w for w in mp if w not in set(TIER_WORDS[t])]
    check('A3.%s %s map == the 100 %s tier words (missing %d · extra %d)' % (t, t, t, len(missing), len(extra)),
          len(mp) == 100 and not missing and not extra, (missing[:5], extra[:5]))

    # base64 → mp3 → ffprobe
    raw_b64 = A.get('b64', '')
    mp3_path = os.path.join(TMP, 'sprite-%s.mp3' % t)
    dec_ok = False
    probe = {}
    try:
        raw = base64.b64decode(raw_b64, validate=True)
        open(mp3_path, 'wb').write(raw)
        pr = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                             'format=duration,bit_rate:stream=codec_name,sample_rate,channels',
                             '-of', 'json', mp3_path], stdout=subprocess.PIPE, check=True)
        probe = json.loads(pr.stdout.decode())
        st = probe['streams'][0]
        fmt = probe['format']
        dec_ok = (st.get('codec_name') == 'mp3' and int(st.get('sample_rate', 0)) == SR
                  and int(st.get('channels', 0)) == 1
                  and 38000 <= int(fmt.get('bit_rate', 0)) <= 58000
                  and abs(float(fmt.get('duration', 0)) - A.get('duration', -1)) < 0.15)
        pcm = decode_pcm(mp3_path)
        dec_dur = len(pcm) / SR
        max_end = max(v[1] for v in mp.values())
        len_ok = dec_dur >= max_end - 1e-6 and dec_dur >= A.get('duration', 0) - 0.05
    except Exception as e:
        dec_ok = False
        pcm = np.zeros(0)
        dec_dur = 0.0
        max_end = 0.0
        len_ok = False
        probe = {'err': str(e)}
    loaded[t] = {'pcm': pcm, 'dur': dec_dur, 'map': mp, 'A': A}
    check('A4.%s %s base64 MP3 decodes · ffprobe mp3/24kHz/mono/~48kbps · real decoded length %.3fs >= last end %.3fs' % (
        t, t, dec_dur, max_end), dec_ok and len_ok,
        (probe.get('format'), probe.get('streams'), probe.get('err')))

# 300개 클립 인덱스·길이·겹침·갭·패딩·발화 검사
all_clips = []
for t in TIERS:
    L = loaded.get(t)
    if not L or len(L['pcm']) == 0:
        continue
    pcm, dur, mp = L['pcm'], L['dur'], L['map']
    for w in TIER_WORDS[t]:
        s, e = mp[w]
        all_clips.append((t, w, float(s), float(e)))
all_clips.sort(key=lambda x: (x[0], x[2]))
bad_dur = [(t, w, round(e - s, 3)) for t, w, s, e in all_clips if not (0.20 <= e - s <= 2.20)]
bad_range = [(t, w, s, e) for t, w, s, e in all_clips if not (0 <= s < e <= loaded[t]['dur'] + 1e-6)]
check('A5 300/300 clips mapped · all clip lengths within 0.20~2.20s (short/long 0) · all inside real decoded length',
      len(all_clips) == 300 and not bad_dur and not bad_range, (len(all_clips), bad_dur[:8], bad_range[:8]))

# tier 별 겹침·갭
overlaps = []
gap_bad = []
for t in TIERS:
    arr = sorted([(float(s), float(e), w) for w, (s, e) in loaded[t]['map'].items()])
    if abs(arr[0][0]) > 0.002:
        gap_bad.append((t, 'first_start', arr[0][0]))
    for i in range(len(arr) - 1):
        gap = arr[i + 1][0] - arr[i][1]
        if gap <= 0:
            overlaps.append((t, arr[i][2], arr[i + 1][2], round(gap, 3)))
        if abs(gap - 0.30) > 0.002:
            gap_bad.append((t, arr[i][2], arr[i + 1][2], round(gap, 3)))
    last_end = arr[-1][1]
    if abs(last_end - loaded[t]['A'].get('duration', last_end)) > 0.01:
        gap_bad.append((t, 'last_end', last_end, loaded[t]['A'].get('duration')))
check('A6 index overlap 0 · every clip gap exactly 0.30s ±2ms · first clip starts at 0 · last end == duration',
      not overlaps and not gap_bad, (overlaps[:5], gap_bad[:5]))

# 클립 내용: 헤드/테일 무음 패딩, 발화 존재, 클립 사이 갭 무음, 음량 정규화
silent_clips = []
pad_bad = []
gap_noise = []
rms_list = []
peak_list = []
head_n = int(0.06 * SR)
tail_n = int(0.10 * SR)
for t in TIERS:
    L = loaded[t]
    pcm = L['pcm']
    for w, (s, e) in L['map'].items():
        seg = pcm[int(s * SR):int(e * SR)]
        head = seg[:head_n]
        tail = seg[-tail_n:]
        if np.sqrt((head ** 2).mean()) > 0.01:
            pad_bad.append((t, w, 'head', round(float(np.sqrt((head ** 2).mean())), 4)))
        if np.sqrt((tail ** 2).mean()) > 0.01:
            pad_bad.append((t, w, 'tail', round(float(np.sqrt((tail ** 2).mean())), 4)))
        body = seg[int(0.10 * SR):len(seg) - int(0.15 * SR)]
        act = body[np.abs(body) > 0.003]
        rms = float(np.sqrt((act ** 2).mean())) if len(act) else 0.0
        pk = float(np.abs(body).max()) if len(body) else 0.0
        rms_list.append(rms)
        peak_list.append(pk)
        if rms < 0.05 or pk < 0.15 or (len(act) / SR) < 0.15:
            silent_clips.append((t, w, round(rms, 4), round(pk, 3), round(len(act) / SR, 3)))
check('A7 300/300 clips have real speech (silent/empty 0) · head 60ms & tail 100ms silent pads intact after MP3 encode',
      len(rms_list) == 300 and not silent_clips and not pad_bad, (silent_clips[:8], pad_bad[:8]))

for t in TIERS:
    L = loaded[t]
    pcm = L['pcm']
    arr = sorted([(float(s), float(e), w) for w, (s, e) in L['map'].items()])
    for i in range(len(arr) - 1):
        a = arr[i][1] + 0.08
        b = arr[i + 1][0] - 0.08
        seg = pcm[int(a * SR):int(b * SR)]
        r = float(np.sqrt((seg ** 2).mean())) if len(seg) else 1.0
        if r > 0.004:
            gap_noise.append((t, arr[i][2], arr[i + 1][2], round(r, 5)))
check('A8 silence gaps between clips are clean (gap RMS > 0.004 dBFS clips = 0)', not gap_noise, gap_noise[:8])

rms_arr = np.array(rms_list)
peak_arr = np.array(peak_list)
all_ok = (len(rms_arr) == 300 and float(rms_arr.min()) >= 0.09 and float(rms_arr.max()) <= 0.145
          and float(peak_arr.max()) <= 0.90 + 0.01 and float(peak_arr.min()) >= 0.15)
print('  loudness: active RMS min/median/max = %.4f/%.4f/%.4f  ·  peak min/max = %.3f/%.3f' % (
    float(rms_arr.min()), float(np.median(rms_arr)), float(rms_arr.max()),
    float(peak_arr.min()), float(peak_arr.max())))
check('A9 loudness normalized: active RMS %.4f~%.4f (target 0.125) · peak <= -1dBFS ceiling 0.891' % (
    float(rms_arr.min()), float(rms_arr.max())), all_ok)

# ============================================================================
# B. index.html · sw.js 정적
# ============================================================================
print('\n=== B. APP INTEGRATION (STATIC) ===')
pic_branch = re.search(r"if \(t === 'pic'\)\{(.*?)\n    \}", INLINE, re.S)
pb = pic_branch.group(1) if pic_branch else ''
i_pic = pb.find('enPlayPicWord')
i_old = pb.find('enPlayWord(q.word')
check('B1 enPlayQuestion pic branch: CWQ_EN_AUDIO_PIC (enPlayPicWord) is tried FIRST, then old E-sprite, then TTS',
      i_pic >= 0 and i_old > i_pic and 'enHasEnVoice()' in pb, pb[:300])
check('B2 enPlayPicWord reads window.CWQ_EN_AUDIO_PIC and tier map[word] → [start,end]',
      'function enPlayPicWord' in INLINE and 'window.CWQ_EN_AUDIO_PIC' in INLINE
      and 'A.map ? A.map[word]' in INLINE and "var rate = slow ? 0.75 : 1" in INLINE)
check('B3 slow 0.75x keeps pitch (preservesPitch = true when supported)',
      'preservesPitch = true' in INLINE and 'enSetPitchKeep(el)' in INLINE)
check('B4 lazy loading: pic audio scripts are NOT in initial markup; en-audio-pic-<tier>.js injected on tier entry',
      '<script src="en-audio-pic-' not in HTML
      and "'en-audio-pic-' + tier + '.js'" in INLINE
      and 'enPicAudioEnsure(tier, go)' in INLINE)
check('B5 sw.js CACHE v9 · ASSETS lists en-audio-pic-easy/mid/hard.js (offline cache)',
      "var CACHE = 'mallang-word-quiz-v12'" in SW
      and all(("'./%s'" % AUDIO_FILES[t]) in SW for t in TIERS))

# ============================================================================
# C. 런타임 (quickjs mock DOM)
# ============================================================================
print('\n=== C. RUNTIME (QUICKJS MOCK DOM) ===')
STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
var __BLOBS__ = []; var __BLOB_SEQ__ = 0;
window.atob = window.atob || function(s){
  var pad = (s.charAt(s.length - 1) === '=') ? ((s.charAt(s.length - 2) === '=') ? 2 : 1) : 0;
  return 'x'.repeat(Math.max(0, Math.floor(s.length * 3 / 4) - pad));
};
window.Blob = window.Blob || function(parts, opts){
  this.parts = parts; this.type = (opts && opts.type) || '';
  this.size = (parts && parts[0]) ? parts[0].length : 0;
};
window.URL = window.URL || {};
window.URL.createObjectURL = function(b){
  var u = 'blob:cwq/' + (++__BLOB_SEQ__);
  __BLOBS__.push({ url: u, size: b.size, type: b.type });
  return u;
};
var __AUDIO2__ = { plays: [] };
(function(){
  var el = document.getElementById('en-audio');
  if (el){
    el.currentTime = 0; el.playbackRate = 1; el.duration = 100;
    el.play = function(){ __AUDIO2__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, 'catch': function(){} }; };
    el.pause = function(){};
    el.canPlayType = function(t){ return t === 'audio/mpeg' ? 'probably' : ''; };
  }
})();
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __SFX__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} } }; };
  __SFX__.created++;
};
'''
HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); if (e.disabled) throw new Error('disabled: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __enQ(){ var s = CWQ_TEST.state(); return (s.enRound && s.enRound.qs[s.enRound.i]) ? s.enRound.qs[s.enRound.i] : null; }
'''

IMG_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                   key=lambda x: int(x.split('-')[1].split('.')[0]))
ALL_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMG_FILES]
ALL_JS += [open(os.path.join(APP, f), encoding='utf-8').read() for f in (
    'math-units.js', 'math-engine.js', 'ko-vocab.js', 'ko-read.js', 'ko-diag.js', 'ko-dict-audio.js',
    'en-audio-e0.js', 'en-audio-e1.js', 'en-audio-e2.js', 'en-audio-e3.js', 'en-audio-e4.js',
    'en-audio-e5.js', 'en-audio-e6.js', 'en-audio-hw.js',
    'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js',
    'en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js',
    'en-imgdata-pic-4.js', 'en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js')]


def new_page():
    ctx = quickjs.Context()
    ctx.eval(MOCKDOM)
    ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
    ctx.eval(STUBS)
    ctx.eval('Date.now = function(){ return 1797837300000; };')
    for js in ALL_JS:
        ctx.eval(js)
    ctx.eval(HELPERS)
    ctx.eval(INLINE)
    return ctx


def jsj(ctx, code):
    return json.loads(ctx.eval('JSON.stringify(' + code + ')'))



ctx = new_page()
ctx.eval("__click('.subject-tab[data-subject=\"en\"]'); CWQ_TEST.path.open('en', 'pic');")
tier_runtime = {}
for t in TIERS:
    ctx.eval("__click('#path-level [data-path-tier=\"%s\"]')" % t)
    r = jsj(ctx, "(function(){ var r=CWQ_TEST.state().enRound; return {mode:r.mode, group:r.group, n:r.qs.length, words:r.qs.map(function(q){return q.word;})}; })()")
    ok_start = (r['mode'] == 'pic' and r['group'] == t and r['n'] == 10 and all(w in loaded[t]['map'] for w in r['words']))
    bad = []
    qcount = 0
    for i in range(10):
        q = jsj(ctx, "__enQ()")
        w = q['word']
        ctx.eval('__AUDIO2__.plays.length = 0')
        ctx.eval("__click('#en-play-word')")
        pl = jsj(ctx, '__AUDIO2__.plays.map(function(p){ return [p.t, p.rate, (p.src || "").slice(0, 30), (p.src || "").length]; })')
        lp = jsj(ctx, 'CWQ_TEST.enLastPlay()')
        ctx.eval("__click('#en-play-slow')")
        pl2 = jsj(ctx, '__AUDIO2__.plays.map(function(p){ return [p.t, p.rate, (p.src || "").slice(0, 30), (p.src || "").length]; })')
        lp2 = jsj(ctx, 'CWQ_TEST.enLastPlay()')
        exp_s, exp_e = loaded[t]['map'][w]
        blob_url = 'blob:cwq/%d' % (TIERS.index(t) + 1)
        if not (pl and abs(pl[-1][0] - exp_s) < 1e-6 and pl[-1][1] == 1
                and pl[-1][2].startswith('blob:cwq/') and len(pl[-1][2]) <= 30
                and lp.get('src') == 'pic' and lp.get('stage') == 'PIC' and lp.get('tier') == t
                and lp.get('word') == w and abs(lp.get('start') - exp_s) < 1e-6 and abs(lp.get('end') - exp_e) < 1e-6):
            bad.append((w, 'normal', pl[-1] if pl else None, lp))
        if not (len(pl2) >= 2 and abs(pl2[-1][0] - exp_s) < 1e-6 and abs(pl2[-1][1] - 0.75) < 1e-9
                and pl2[-1][2].startswith('blob:cwq/')
                and lp2.get('src') == 'pic' and abs(lp2.get('rate') - 0.75) < 1e-9):
            bad.append((w, 'slow', pl2[-1] if pl2 else None, lp2))
        if not pl:
            bad.append((w, 'no-play'))
        qcount += 1
        # 다음 문제로
        ctx.eval("(function(){ var q=__enQ(); var btns=document.querySelectorAll('#en-choices .en-pic-choice'); for (var i=0;i<btns.length;i++){ if (btns[i].textContent === q.word){ btns[i].click(); break; } } if (__byId('btn-next')) __byId('btn-next').click(); })()")
    tier_runtime[t] = bad
    blobs = jsj(ctx, '__BLOBS__.map(function(b){ return [b.url, b.size, b.type]; })')
    exp_size = len(base64.b64decode(loaded[t]['A']['b64']))
    blob_ok = (len(blobs) == TIERS.index(t) + 1 and blobs[-1][0] == 'blob:cwq/%d' % (TIERS.index(t) + 1)
               and blobs[-1][1] == exp_size and blobs[-1][2] == 'audio/mpeg')
    check('C1.%s %s pic round: 10/10 words play CWQ_EN_AUDIO_PIC.%s map[word] at 1.0x & 0.75x (Blob URL = tier sprite %d bytes · src "pic")' % (t, t, t, exp_size),
          ok_start and qcount == 10 and not bad and blob_ok, (r['mode'], r['group'], bad[:4], blobs[-1:] if blobs else None))
    ctx.eval("__click('#en-btn-quit'); CWQ_TEST.path.open('en', 'pic');")

# 복습 경로(pic 카드)도 새 스프라이트 사용
ctx2 = new_page()
ctx2.eval("__click('.subject-tab[data-subject=\"en\"]'); CWQ_TEST.path.open('en', 'pic'); __click('#path-level [data-path-tier=\"easy\"]');")
q0 = jsj(ctx2, '__enQ()')
ctx2.eval("(function(){ var q=__enQ(); var btns=document.querySelectorAll('#en-choices .en-pic-choice'); for (var i=0;i<btns.length;i++){ if (btns[i].textContent !== q.word){ btns[i].click(); break; } } })()")
ctx2.eval("__click('#en-btn-quit'); __click('.dock-btn[data-tab=\"review\"]');")
has_rev = ctx2.eval("!!__byId('btn-en-review-all') && !__byId('btn-en-review-all').disabled")
ctx2.eval("__click('#btn-en-review-all');")
rv = jsj(ctx2, "(function(){ var r=CWQ_TEST.state().enRound; return r ? {mode:r.mode, qs:r.qs.map(function(q){return {type:q.type, word:q.word};})} : null; })()")
rev_ok = False
if rv and has_rev:
    picq = [q for q in rv['qs'] if q['type'] == 'pic']
    if picq:
        w = picq[0]['word']
        # 화면에 뜬 첫 문제가 pic 이 될 때까지 넘기며 확인
        for i in range(len(rv['qs'])):
            q = jsj(ctx2, '__enQ()')
            if q.get('type') == 'pic':
                ctx2.eval('__AUDIO2__.plays.length = 0; __click("#en-play-word");')
                pl = jsj(ctx2, '__AUDIO2__.plays.map(function(p){ return [p.t, p.rate, (p.src || "").slice(0, 24)]; })')
                lp = jsj(ctx2, 'CWQ_TEST.enLastPlay()')
                exp_s = loaded['easy']['map'].get(q['word'], [None])[0]
                rev_ok = bool(pl) and pl[-1][1] == 1 and pl[-1][2].startswith('blob:cwq/') and lp.get('src') == 'pic' and exp_s is not None and abs(pl[-1][0] - exp_s) < 1e-6
                break
            ctx2.eval("(function(){ var q=__enQ(); var btns=document.querySelectorAll('#en-choices .en-pic-choice, #en-choices .en-choice'); for (var i=0;i<btns.length;i++){ var tx=btns[i].textContent||''; if (tx === q.word || tx === q.answer || tx === q.target){ btns[i].click(); break; } } if (__byId('btn-next')) __byId('btn-next').click(); })()")
check('C2 review path (wrong pic card → 영어 복습) also plays via CWQ_EN_AUDIO_PIC (not Web Speech / old sprite)',
      has_rev and rv and rv['mode'] == 'review' and any(q['type'] == 'pic' for q in rv['qs']) and rev_ok, (has_rev, rv and rv['mode'], rv and rv['qs'][:3]))

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL EN-AUDIO-PIC TESTS PASSED')
print('clips: 300 (easy/mid/hard 100 each) · voice Kore · clip secs %.3f~%.3f · rms %.4f~%.4f' % (
    min(c[3] - c[2] for c in all_clips), max(c[3] - c[2] for c in all_clips),
    float(rms_arr.min()), float(rms_arr.max())))
