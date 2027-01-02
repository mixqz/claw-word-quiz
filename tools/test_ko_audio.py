# -*- coding: utf-8 -*-
"""v10 한국어 동화 구연 음성(ko-kr-storyteller-9) — 오프라인 스프라이트 검증.

검사 항목
  A. 정적: ko-audio-play.js · ko-audio-dict.js · ko-audio-extra.js — window.CWQ_KO_AUDIO.v10.<pack>
     (voice · sr 24000 · 32kbps · gap 0.30 · headPad 0.10 · tailPad 0.18 · count · map · b64)
  B. 품질: base64 MP3 → ffprobe/base64 디코드 실길이 ≥ 모든 [start,end] · 클립 겹침 0 ·
     갭 0.30s±15ms · 무음 클립 0 · 클립 앞 60ms/뒤 100ms 무음(패딩) · 활성 RMS 정규화 범위
  C. 커버리지: count 1~10 · color 8색(찾기/두 개) · 크기 지시문 · 공통 칭찬/재시도 · 소개 10 ·
     놀이 5종 지시문 + 도형 퍼즐 30 + 생활 안전 36 + 받아쓰기 1,000낱말 전량 + 읽기 문장 113·질문 40·안내 7
     + 맞춤법 문장 듣기 120(비-vowel, 난이도×유형 고루)
  D. 정적 연동: 지연 로딩(HTML <script src=ko-audio-…> 0) · sw.js v10 + ASSETS · <audio> 태그 2개 유지 ·
     cwqPlayKoAudio/koV10Ensure · dict/read/quiz 경로가 v10 우선 · sfxOn 존중
  E. mock-DOM 런타임: 놀이 10종 문제 지시 재생(키·시작 시각·속도) · 개수 세기 탭 "하나!"~ · 칭찬/재시도 ·
     #pg-btn-listen 다시 듣기 · 받아쓰기 v10 낱말 · 맞춤법 문장 듣기 · 읽기 문장 시퀀스 · sfxOn=false 무음 ·
     기존 localStorage 52키 무손실 보존
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile

import esprima
import numpy as np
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

PINNED_NOW = 1798437600000   # 2026-12-28 14:00 KST 부근

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()
TODDLER_DATA = open(os.path.join(APP, 'toddler-play-data.js'), encoding='utf-8').read()
PLAY_DATA = open(os.path.join(APP, 'play-games-data.js'), encoding='utf-8').read()
READ_JS = open(os.path.join(APP, 'ko-read.js'), encoding='utf-8').read()
DICT_AUDIO_JS = open(os.path.join(APP, 'ko-dict-audio.js'), encoding='utf-8').read()
PACK_FILES = {'play': 'ko-audio-play.js', 'dict': 'ko-audio-dict.js', 'extra': 'ko-audio-extra.js'}
PACK_SRC = {k: open(os.path.join(APP, v), encoding='utf-8').read() for k, v in PACK_FILES.items()}

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
SCRIPT_SRCS = re.findall(r'<script src="([^"]+)"></script>', HTML)

FIX52 = json.load(open(os.path.join(TOOLS, 'fixtures', 'synthetic_legacy_52.json'), encoding='utf-8'))
assert len(FIX52) == 52

PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:400])


def load_js_obj(src):
    return json.loads(src[src.index('{'):src.rindex('}') + 1])


TODDLER = load_js_obj(TODDLER_DATA)
PLAYD = load_js_obj(PLAY_DATA)
KO_READ = load_js_obj(READ_JS)

# QUESTIONS (index.html 인라인)
_ctx = quickjs.Context()
_ctx.eval('var window = globalThis;')
_i = HTML.index('var QUESTIONS = [')
_j = HTML.index('\n  ];', _i)
_ctx.eval(HTML[_i:_j + 5] + ';')
QUESTIONS = json.loads(_ctx.eval('JSON.stringify(QUESTIONS)'))
QIDS = set(q['id'] for q in QUESTIONS)

# ============================================================================
# A. 정적 — 팩 구조/메타
# ============================================================================
print('\n=== A. 팩 구조 · 메타 ===')
PACKS = {}
for name, src in PACK_SRC.items():
    syn = True
    try:
        esprima.parseScript(src)
    except Exception as e:
        syn = False
        syn = str(e)
    check('A1 %s esprima 파싱 · window.CWQ_KO_AUDIO.v10.%s 등록' % (PACK_FILES[name], name),
          syn is True and ('window.CWQ_KO_AUDIO.v10.%s =' % name) in src, syn)
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    ctx.eval(DICT_AUDIO_JS)   # 기존 c1 인덱스가 먼저 있는 상태 그대로
    ctx.eval(src)
    obj = json.loads(ctx.eval('JSON.stringify(window.CWQ_KO_AUDIO.v10.%s)' % name))
    PACKS[name] = obj

for name, p in PACKS.items():
    check('A2 %s 메타: voice ko-kr-storyteller-9 · 24kHz · 32kbps · gap 0.30 · head 0.10s · tail 0.18s' % name,
          p['voice'] == 'ko-kr-storyteller-9' and p['sr'] == 24000 and p['kbps'] == 32
          and abs(p['gap'] - 0.30) < 1e-9 and abs(p['headPad'] - 0.10) < 1e-9 and abs(p['tailPad'] - 0.18) < 1e-9,
          {k: p[k] for k in ('voice', 'sr', 'kbps', 'gap', 'headPad', 'tailPad')})
    uniq_n = len(set(tuple(v) for v in p['map'].values()))
    check('A3 %s 팩 이름/클립 수/맵 키 수(별칭 포함) 일치' % name,
          p['pack'] == name and p['count'] == uniq_n and len(p['map']) >= uniq_n,
          (p.get('pack'), p['count'], uniq_n, len(p['map'])))

# 기존 c1 인덱스 보존
_c2 = quickjs.Context()
_c2.eval('var window = globalThis;')
_c2.eval(DICT_AUDIO_JS)
C1 = json.loads(_c2.eval('JSON.stringify(window.CWQ_KO_AUDIO)'))
check('A4 기존 c1 인덱스 보존: ko-sprite-dict.mp3 150 · ko-sprite-read.mp3 40 · v10 없음',
      C1['files']['dict']['clips'] == 150 and C1['files']['read']['clips'] == 40 and 'v10' not in C1)

# ============================================================================
# B. 품질 — 디코드 · 길이 · 겹침 · 갭 · 무음 · 패딩 · 정규화
# ============================================================================
print('\n=== B. 오디오 품질 ===')


def decode_mp3(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', '24000', '-ac', '1', '-f', 's16le', '-'],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode('utf-8', 'replace')[:200])
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


def ffprobe(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=sample_rate,channels,bit_rate',
                        '-of', 'default=nw=1', path], stdout=subprocess.PIPE, check=True)
    out = {}
    for line in p.stdout.decode().splitlines():
        if '=' in line:
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip()
    return out


TMP = tempfile.mkdtemp(prefix='ko_audio_test_')
for name, p in PACKS.items():
    mp3 = os.path.join(TMP, '%s.mp3' % name)
    raw = base64.b64decode(p['b64'])
    open(mp3, 'wb').write(raw)
    pr = ffprobe(mp3)
    real = float(pr.get('duration', 0))
    ends = sorted(v[1] for v in p['map'].values())
    check('B1 %s MP3 디코드: 24000Hz mono · 실길이 %.2fs ≥ 마지막 end %.2fs' % (name, real, ends[-1]),
          pr.get('sample_rate') == '24000' and pr.get('channels') == '1' and real >= ends[-1] - 1e-6, pr)
    pcm = decode_mp3(mp3)
    dec_dur = len(pcm) / 24000.0
    check('B2 %s ffmpeg 디코드 실길이 %.2fs ≥ 마지막 end' % (name, dec_dur), dec_dur >= ends[-1] - 1e-6)

    # 고유 클립(alias 제외 — 같은 [start,end] 는 하나로)
    uniq = {}
    for k, sp in p['map'].items():
        uniq.setdefault((sp[0], sp[1]), k)
    spans = sorted(uniq.keys())
    overlap = sum(1 for i in range(len(spans) - 1) if spans[i][1] > spans[i + 1][0] + 1e-6)
    gaps = [spans[i + 1][0] - spans[i][1] for i in range(len(spans) - 1)]
    bad_gap = [g for g in gaps if abs(g - 0.30) > 0.015]
    check('B3 %s 클립 %d개 겹침 0 · 갭 0.30s±15ms (min %.3f / max %.3f)' % (name, len(spans), min(gaps), max(gaps)),
          overlap == 0 and not bad_gap, (overlap, bad_gap[:5]))
    lens = [b - a for a, b in spans]
    check('B4 %s 클립 길이 min %.2fs / med %.2fs / max %.2fs (0.30s 미만·7s 초과 0)'
          % (name, min(lens), sorted(lens)[len(lens) // 2], max(lens)),
          min(lens) >= 0.30 and max(lens) <= 7.0, (min(lens), max(lens)))

    silent = []
    no_pad = []
    quiet = []
    rms_vals = []
    for a, b in spans:
        seg = pcm[int(round(a * 24000)):int(round(b * 24000))]
        r = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0.0
        if r < 0.01:
            silent.append((a, b, round(r, 4)))
        head = seg[:int(0.06 * 24000)]
        tail = seg[-int(0.10 * 24000):]
        if len(head) and float(np.abs(head).max()) > 0.05:
            no_pad.append((a, round(float(np.abs(head).max()), 3)))
        if len(tail) and float(np.abs(tail).max()) > 0.05:
            no_pad.append((a, round(float(np.abs(tail).max()), 3)))
        act = seg[np.abs(seg) > 0.003]
        if len(act):
            ra = float(np.sqrt((act ** 2).mean()))
            rms_vals.append(ra)
            if ra < 0.05 or ra > 0.30:
                quiet.append((a, round(ra, 3)))
    check('B5 %s 무음 클립 0' % name, not silent, silent[:5])
    check('B6 %s 앞 60ms · 뒤 100ms 패딩 무음 유지 (위반 0)' % name, not no_pad, no_pad[:5])
    check('B7 %s 활성 RMS 정규화 (0.05~0.30, 중앙 %.3f)' % (name, sorted(rms_vals)[len(rms_vals) // 2]),
          not quiet, quiet[:5])

# ============================================================================
# C. 커버리지
# ============================================================================
print('\n=== C. 커버리지 ===')
pl_map = PACKS['play']['map']
dc_map = PACKS['dict']['map']
ex_map = PACKS['extra']['map']

# 개수 세기 숫자 1~10
check('C1 count 1~10 (하나!~열!) 10개 모두 있음',
      all(('count.%d' % i) in pl_map for i in range(1, 11)) and 'count.11' not in pl_map)
# 색깔 8색 지시문 (찾기 + 두 개)
color_ok = all(('color.%s.find' % c['id']) in pl_map and ('color.%s.two' % c['id']) in pl_map for c in TODDLER['colors'])
check('C2 color 8색 × (find·two) 16개 지시문', color_ok and len(TODDLER['colors']) == 8)
# 크기 비교 지시문
size_prompts = sorted(set(v['prompt'] for v in TODDLER['size']))
SIZE_KEYS = {'누가 더 클까?': 'size.big', '누가 더 작을까?': 'size.small', '더 긴 건?': 'size.long', '더 짧은 건?': 'size.short',
             '더 높은 건?': 'size.tall', '더 낮은 건?': 'size.low', '가장 큰 건?': 'size.biggest', '가장 작은 건?': 'size.smallest',
             '가장 긴 건?': 'size.longest', '가장 짧은 건?': 'size.shortest', '가장 높은 건?': 'size.tallest', '가장 낮은 건?': 'size.lowest'}
check('C3 크기 비교 지시문 전부(데이터의 모든 prompt) + 무엇일까 변형 4개',
      all(SIZE_KEYS[p] in pl_map for p in size_prompts)
      and all(k in pl_map for k in ('size.long_alt', 'size.short_alt', 'size.tall_alt', 'size.low_alt')))
# 공통 칭찬/재시도/안내
common = ['play.try.again', 'play.try.size', 'play.try.count', 'play.try.count2', 'play.try.think', 'play.try.flip',
          'play.praise.great', 'play.praise.good', 'play.praise.ding', 'play.praise.pair', 'play.praise.half',
          'play.praise.more', 'play.praise.done', 'play.praise.finish', 'play.praise.perfect', 'play.praise.fun',
          'play.prompt.count_all', 'play.prompt.count_how', 'play.prompt.count_how2', 'play.prompt.memory',
          'play.prompt.memory_alt', 'play.prompt.same_twin', 'play.prompt.same_twin_alt', 'play.prompt.same_odd']
check('C4 공통(재시도 6 · 칭찬 10 · 안내 8) 24키 전부', all(k in pl_map for k in common) and len(common) == 24,
      [k for k in common if k not in pl_map])
check('C5 게임 소개 10종(intro.*) + 놀이 5종 지시문 5키(별칭 포함)',
      all(('intro.' + g['id']) in pl_map for g in TODDLER['games'] + PLAYD['games'])
      and all(k in pl_map for k in ('game.shadow.prompt', 'game.shape.prompt', 'game.pattern.prompt', 'game.story.prompt', 'game.safety.prompt')))
check('C6 도형 퍼즐 30문항 지시문 shape.<id> 30/30', all(('shape.%s' % p['id']) in pl_map for p in PLAYD['shape'] if p['id'].startswith('sh_') and not p['id'].startswith('sh_v18_')))
check('C7 생활 안전 O/X 36문항 상황 질문 safety.<id> 36/36', all(('safety.%s' % x['id']) in pl_map for x in PLAYD['safety'] if not x['id'].startswith('sf_v18_'))
      and len(PLAYD['safety']) == 60)
check('C8 play 팩 클립 수 145 핵심 키 완비', PACKS['play']['count'] == 145 and len(pl_map) == 147)

# 받아쓰기 1,000낱말 전량
need_w = set('w.' + q['id'] for q in QUESTIONS)
check('C9 받아쓰기·맞춤법 정답 낱말 w.<id> 1,000/1,000 (누락 %d)' % len(need_w - set(dc_map)),
      need_w == set(dc_map) and PACKS['dict']['count'] == 1000)
elig = [q for q in QUESTIONS if sum(1 for ch in q['answer'] if ch != ' ') <= 3]
DICT_IDS = set(k[2:] for k in dc_map)
check('C10 받아쓰기 후보(1~3음절) 895낱말 전량 v10(dict)에 존재', len(elig) == 895 and all(q['id'] in DICT_IDS for q in elig))

# 읽기: 문장 113 · 질문 40 · 안내 7
n_sent = sum(len(p['sentences']) for p in KO_READ['passages'] if int(p['id'][1:]) <= 40)
read_keys = [k for k in ex_map if k.startswith('r.')]
rq_keys = [k for k in ex_map if k.startswith('rq.')]
check('C11 읽기 지문 문장 %d/%d · 확인 질문 %d/40' % (len(read_keys), n_sent, len(rq_keys)),
      len(read_keys) == n_sent and len(rq_keys) == 40
      and all(('r.%s.%d' % (p['id'], i)) in ex_map for p in KO_READ['passages'] if int(p['id'][1:]) <= 40 for i in range(len(p['sentences'])))
      and all(('rq.%s' % p['id']) in ex_map for p in KO_READ['passages'] if int(p['id'][1:]) <= 40))
prompts = ['p.read', 'p.readq', 'p.dict', 'p.spell_img', 'p.spell_ctx', 'p.vocab', 'p.read_done']
check('C12 국어 안내 문구 7/7', all(k in ex_map for k in prompts))
spell_keys = [k for k in ex_map if k.startswith('s.')]
spell_ids = [k[2:] for k in spell_keys]
qbyid = {q['id']: q for q in QUESTIONS}
check('C13 맞춤법 문장 듣기 %d개 — 모두 QUESTIONS 비-vowel 문항 · (난이도×유형) 고루' % len(spell_keys),
      len(spell_keys) == 120 and all(i in qbyid and qbyid[i]['cat'] != 'vowel' for i in spell_ids)
      and len(set(spell_ids)) == 120,
      (len(spell_keys), [i for i in spell_ids if i not in qbyid][:5]))
from collections import Counter
cc = Counter((qbyid[i]['level'], qbyid[i]['cat']) for i in spell_ids)
check('C14 맞춤법 문장 듣기 120개 분포: 3난이도 × 6유형(18칸) 모두 6~7개', len(cc) == 18 and min(cc.values()) >= 6 and max(cc.values()) <= 7,
      sorted(cc.items())[:6])
check('C15 extra 팩 클립 수 280 (읽기 160 + 맞춤법 120)', PACKS['extra']['count'] == 280 and len(ex_map) == 280)

# ============================================================================
# D. 정적 연동 — 지연 로딩 · sw · audio 태그 · 헬퍼
# ============================================================================
print('\n=== D. 정적 연동 ===')
check('D1 지연 로딩: HTML 에 ko-audio-*.js <script src> 없음 (초기 로딩 무게 0)',
      all(f not in SCRIPT_SRCS for f in PACK_FILES.values()) and '<script src="ko-audio-' not in HTML)
check('D2 sw.js CACHE mallang-word-quiz-v24 + ko-audio-play/dict/extra.js ASSETS 등록',
      "var CACHE = 'mallang-word-quiz-v24'" in SW and all(("'./%s'" % f) in SW for f in PACK_FILES.values()))
check('D3 <audio> 태그는 기존 2개 그대로(en-audio · ko-audio) — v10 오디오는 런타임 생성',
      HTML.count('<audio') == 2 and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">'])
check('D4 cwqPlayKoAudio · cwqPlayKoList · koV10Ensure · CWQ_KO_AUDIO.v10 사용',
      all(s in INLINE for s in ('function cwqPlayKoAudio', 'function cwqPlayKoList', 'function koV10Ensure',
                                'window.CWQ_KO_AUDIO', 'KO_V10_FILES = { play: \'ko-audio-play.js\', dict: \'ko-audio-dict.js\', extra: \'ko-audio-extra.js\' }')))
check('D5 받아쓰기 v10 우선(koPlayWord → w.<id>) + c1 폴백, 읽기 시퀀스(r.<pid>.<i>)',
      "cwqPlayKoAudio('w.' + item.q.id" in INLINE and "keys.push('r.' + p.id + '.' + i)" in INLINE and 'koPlayClip(\'dict\'' in INLINE)
check('D6 동화 구연 팩 로드 트리거: pgStart/엔진 start → ensure(play) · 받아쓰기 dict · 읽기/맞춤법 extra',
      "koV10Ensure('play')" in INLINE and "koV10Ensure('dict')" in INLINE and "koV10Ensure('extra')" in INLINE
      and "koEnsure('play')" in open(os.path.join(APP, 'toddler-play.js'), encoding='utf-8').read()
      and "koEnsure('play')" in open(os.path.join(APP, 'play-games.js'), encoding='utf-8').read())
check('D7 #pg-btn-listen 다시 듣기 버튼 ≥44px(ko-speaker-btn) · 정답 누설 없는 aria-label',
      'id="pg-btn-listen"' in BODY and 'aria-label="안내 다시 듣기"' in BODY and '.pg-listen-btn[hidden]' in HTML
      and 'ko-speaker-btn pg-listen-btn' in BODY)
check('D8 count 탭 → 숫자 음성(count.N) · 개수 세기 지시(연속 재생) 코드',
      "koSay('count.' + q._order.length)" in open(os.path.join(APP, 'toddler-play.js'), encoding='utf-8').read()
      and "then: 'play.prompt.count_how2'" in open(os.path.join(APP, 'toddler-play.js'), encoding='utf-8').read())
check('D9 sfxOn === false → cwqPlayKoList 가 소리를 내지 않고 처리(true) · toggleSfx 끄면 정지',
      'if (!sfxOn) return true;' in INLINE and 'else { cwqKoStopAudio(); stopSpeech(); }' in INLINE and 'if (!sfxOn) return;' in INLINE)

# ============================================================================
# E. mock-DOM 런타임
# ============================================================================
print('\n=== E. mock-DOM 런타임 ===')

HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __storageRaw(){ return JSON.parse(__snapshotStorage()); }
function __k10last(){ return __KV10__.plays.length ? __KV10__.plays[__KV10__.plays.length - 1] : null; }
function __runOneTimer(){
  for (var i = 0; i < __TIMERS__.length; i++){
    var t = __TIMERS__[i];
    if (!t.dead && !t.ran){ t.ran = true; try { t.fn(); } catch (e) {} return true; }
  }
  return false;
}
function __flushTimers(max){
  var guard = 0;
  while (guard++ < (max || 40)){
    var ran = 0;
    for (var i = 0; i < __TIMERS__.length; i++){
      var t = __TIMERS__[i];
      if (!t.dead && !t.ran){ t.ran = true; ran++; try { t.fn(); } catch (e) {} }
    }
    __TIMERS__ = [];
    if (!ran) break;
  }
}
'''

STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
var __KV10__ = { plays: [], pauses: 0 };
__V10N__ = 0;
window.atob = function(b64){ return '\u0000\u0000'; };
window.Blob = function(parts, opts){ this.parts = parts; this.type = opts && opts.type; };
window.URL = { createObjectURL: function(){ __V10N__++; return 'blob:v10/mock/' + __V10N__; }, revokeObjectURL: function(){} };
function __k10stub(){
  var el = CWQ_TEST.koStory.el();
  el.readyState = 4;
  el.load = function(){};
  el.play = function(){ __KV10__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, catch: function(){} }; };
  el.pause = function(){ __KV10__.pauses++; };
}
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __SFX__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; } ;
  __SFX__.created++;
};
var __AUDIO2__ = { plays: [], pauses: 0 };
(function(){
  var el = document.getElementById('en-audio');
  el.currentTime = 0; el.playbackRate = 1; el.duration = 300;
  el.play = function(){ __AUDIO2__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, catch: function(){} }; };
  el.pause = function(){ __AUDIO2__.pauses++; };
  el.canPlayType = function(){ return 'probably'; };
})();
var __KAUDIO__ = { plays: [], pauses: 0, loads: 0 };
(function(){
  var el = document.getElementById('ko-audio');
  el.currentTime = 0; el.playbackRate = 1;
  el.load = function(){ __KAUDIO__.loads++; };
  el.play = function(){ __KAUDIO__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, catch: function(){} }; };
  el.pause = function(){ __KAUDIO__.pauses++; };
})();
'''

SCRIPTS = re.findall(r'<script src="([^"]+)"></script>', HTML)


class Page:
    def __init__(self, seed=None, packs=()):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS)
        self.ctx.eval('Date.now = function(){ return %d; };' % PINNED_NOW)
        for f in SCRIPTS:
            if not f.endswith('.js'):
                continue
            p = os.path.join(APP, f)
            if not os.path.exists(p):
                raise SystemExit('missing script: ' + f)
            self.ctx.eval(open(p, encoding='utf-8').read())
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)
        self.ctx.eval("if (!window.CWQ_EN_AUDIO_PIC) window.CWQ_EN_AUDIO_PIC = { easy: { map: {} }, mid: { map: {} }, hard: { map: {} } };")
        for pk in packs:
            self.ctx.eval(PACK_SRC[pk])
        self.ctx.eval('__k10stub();')

    def js(self, code):
        return self.ctx.eval(code)

    def jsj(self, code):
        return json.loads(self.js('JSON.stringify(' + code + ')'))


# ---- E1. 놀이 10종 — 문제 지시·칭찬·재시도·개수 세기 ----
p1 = Page(dict(FIX52))
raw_before = p1.jsj('__storageRaw()')
check('E1.1 로드만: localStorage 쓰기 0 · 기존 52키 바이트 동일',
      p1.js('__writeLog()') == '[]' and raw_before == FIX52)
p1.ctx.eval(PACK_SRC['play'])
p1.js('__k10stub();')

p1.js('__click(\'.subject-tab[data-subject="play"]\')')
check('E1.2 놀이 탭: 만 4세 놀이터 5종 + 놀이 5종 카드', p1.js('__qa("#tt-cards .tt-card").length') == 5 and p1.js('__qa("#play-modes .pg-card").length') == 5)

# color
p1.js('__KV10__.plays.length = 0;')
p1.js('__click("#play-card-color")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
key_col = p1.js('CWQ_TEST.koStory.key()')
span = pl_map.get(key_col)
last = p1.jsj('__k10last()')
check('E1.3 color 시작: 지시문 키 %s · blob 스프라이트 스팬 처음부터 1.0x 재생 · #pg-btn-listen 보임' % key_col,
      key_col == q['audioKey'] and key_col.startswith('color.') and span is not None
      and p1.js('__KV10__.plays.length') >= 1 and abs(last['t'] - span[0]) < 1e-9 and last['rate'] == 1
      and last['src'].startswith('blob:v10/mock/') and p1.js('__byId("pg-btn-listen").hidden') is False, (key_col, last))
p1.js('__KV10__.plays.length = 0')
# #pg-btn-listen 다시 듣기
p1.js('__flushTimers(); __KV10__.plays.length = 0;')
p1.js('__click("#pg-btn-listen")')
last = p1.jsj('__k10last()')
check('E1.4 #pg-btn-listen 다시 듣기 → 같은 지시문 스팬 다시 재생', last and abs(last['t'] - span[0]) < 1e-9)
# 오답 → 부드러운 재시도 음성
p1.js('__KV10__.plays.length = 0;')
p1.js('(function(){ var r = CWQ_TEST.state().pgRound, q = r.qs[r.i]; var btns = __qa("#pg-choices [data-tt-choice]"); for (var i = 0; i < btns.length; i++){ if (i !== q.answerIndex) { btns[i].click(); return; } } })()')
last = p1.jsj('__k10last()')
check('E1.5 color 오답 → "다시 찾아볼까?" 재생 + 부드러운 피드백',
      last and abs(last['t'] - pl_map['play.try.again'][0]) < 1e-9 and '다시 찾아볼까' in (p1.js('__text("#pg-feedback")') or ''), last)
# 정답 → 칭찬
p1.js('__KV10__.plays.length = 0;')
p1.js('(function(){ var r = CWQ_TEST.state().pgRound, q = r.qs[r.i]; __qa("#pg-choices [data-tt-choice]")[q.answerIndex].click(); })()')
last = p1.jsj('__k10last()')
check('E1.6 color 정답 → "참 잘했어요!" 재생', last and abs(last['t'] - pl_map['play.praise.great'][0]) < 1e-9, last)
# hard 두 개 찾기 — partial → "하나 더 찾아봐!"
p1.js('__click("#pg-btn-quit")')
p1.js('__flushTimers();')
check('E1.7 그만두기 → 다시 듣기 버튼 숨김', p1.js('__byId("pg-btn-listen").hidden') is True)

p1.js('__click("#play-card-color")')
p1.js('__click(\'#pg-play-tiers [data-pg-tier="hard"]\')')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
check('E1.8 color hard: "빨간색 두 개를 찾아 톡!" 키(color.<id>.two) 재생',
      q['audioKey'].endswith('.two') and pl_map.get(q['audioKey']) is not None
      and p1.js('CWQ_TEST.koStory.key()') == q['audioKey'])
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

# size
p1.js('__click("#play-card-size")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
check('E1.9 size 시작: 지시문 키(%s) 재생 · 데이터 prompt 와 1:1' % q['audioKey'],
      q['audioKey'] in SIZE_KEYS.values() and pl_map.get(q['audioKey']) is not None
      and p1.js('CWQ_TEST.koStory.key()') == q['audioKey']
      and abs(p1.jsj('__k10last()')['t'] - pl_map[q['audioKey']][0]) < 1e-9)
p1.js('__KV10__.plays.length = 0')
p1.js('(function(){ var r = CWQ_TEST.state().pgRound, q = r.qs[r.i]; var btns = __qa("#pg-choices [data-tt-choice]"); for (var i = 0; i < btns.length; i++){ if (i !== q.answerIndex) { btns[i].click(); return; } } })()')
last = p1.jsj('__k10last()')
check('E1.10 size 오답 → "다시 잘 살펴볼까?" 재생', last and abs(last['t'] - pl_map['play.try.size'][0]) < 1e-9, last)
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

# memory
p1.js('__click("#play-card-memory")')
check('E1.11 memory 시작: "같은 그림 두 장을 찾아 톡!" 재생',
      p1.js('CWQ_TEST.koStory.key()') == 'play.prompt.memory'
      and abs(p1.jsj('__k10last()')['t'] - pl_map['play.prompt.memory'][0]) < 1e-9)
deck = p1.jsj('CWQ_TEST.state().pgRound.deck')
p1.js('__KV10__.plays.length = 0')
# 다른 짝 두 장
a = 0
b = next(i for i in range(1, len(deck)) if deck[i]['pairId'] != deck[0]['pairId'])
p1.js('__click(\'#tt-mem-board [data-tt-card="%d"]\'); __click(\'#tt-mem-board [data-tt-card="%d"]\')' % (a, b))
last = p1.jsj('__k10last()')
check('E1.12 memory 다른 짝 → "다시 뒤집어 볼까?" 재생', last and abs(last['t'] - pl_map['play.try.flip'][0]) < 1e-9, last)
p1.js('__flushTimers(); __KV10__.plays.length = 0;')
same = next(i for i in range(len(deck)) if i not in (a, b) and deck[i]['pairId'] == deck[b]['pairId'])
p1.js('__click(\'#tt-mem-board [data-tt-card="%d"]\'); __click(\'#tt-mem-board [data-tt-card="%d"]\')' % (b, same))
last = p1.jsj('__k10last()')
check('E1.13 memory 짝 찾음 → "짝! 찾았어요!" 재생', last and abs(last['t'] - pl_map['play.praise.pair'][0]) < 1e-9, last)
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

# same
p1.js('__click("#play-card-same")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
check('E1.14 same 시작: 같은 그림(twin)/다른 하나(odd) 지시문 재생',
      q['audioKey'] in ('play.prompt.same_twin', 'play.prompt.same_odd')
      and p1.js('CWQ_TEST.koStory.key()') == q['audioKey']
      and abs(p1.jsj('__k10last()')['t'] - pl_map[q['audioKey']][0]) < 1e-9, q['audioKey'])
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

# count — 지시(연속 재생) + 탭할 때마다 하나! 둘!
p1.js('__KV10__.plays.length = 0;')
p1.js('__click("#play-card-count")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
first = p1.jsj('__k10last()')
p1.js('__flushTimers();')
second = p1.jsj('__k10last()')
check('E1.15 count 시작: "몇 개일까?" → (이어서) "하나씩 톡톡 세어 봐!" 연속 재생',
      q['audioKey'] == 'play.prompt.count_how' and first and abs(first['t'] - pl_map['play.prompt.count_how'][0]) < 1e-9
      and second and abs(second['t'] - pl_map['play.prompt.count_how2'][0]) < 1e-9, (first, second))
check('E1.16 count 탭 0번: 지시문은 다시 듣기 키로 유지', p1.js('CWQ_TEST.koStory.key()') == 'play.prompt.count_how')
n_items = p1.js('__qa("#tt-count-items [data-tt-item]").length')
p1.js('__KV10__.plays.length = 0;')
tap_plays = []
for ti in range(min(n_items, 3)):
    p1.js('__click(\'#tt-count-items [data-tt-item="%d"]\')' % ti)
    tap_plays.append(p1.jsj('__k10last()'))
check('E1.17 count 그림 탭(%d개) → "하나!" · "둘!" · "셋!" 실제 음성 재생(count.1~3)' % n_items,
      len(tap_plays) >= 1 and all(abs(tp['t'] - pl_map['count.%d' % (i + 1)][0]) < 1e-9 for i, tp in enumerate(tap_plays)),
      tap_plays)
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

# 기존 놀이 5종
p1.js('__click("#play-card-shadow")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
check('E1.18 shadow 시작: "이 그림자는 무엇일까요?" 재생', p1.js('CWQ_TEST.koStory.key()') == 'game.shadow.prompt'
      and abs(p1.jsj('__k10last()')['t'] - pl_map['game.shadow.prompt'][0]) < 1e-9)
p1.js('__KV10__.plays.length = 0')
p1.js('(function(){ var r = CWQ_TEST.state().pgRound, q = r.qs[r.i]; var btns = __qa("#pg-choices [data-pg-choice]"); for (var i = 0; i < btns.length; i++){ if (i !== q.answerIndex) { btns[i].click(); return; } } })()')
last = p1.jsj('__k10last()')
check('E1.19 shadow 오답 → "다시 생각해 볼까?" 재생', last and abs(last['t'] - pl_map['play.try.think'][0]) < 1e-9, last)
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

p1.js('__click("#play-card-shape")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
check('E1.20 shape 시작: 문항 지시문 키(shape.<puzzleId>) 재생', p1.js('CWQ_TEST.koStory.key()') == 'shape.' + q['puzzleId']
      and (pl_map.get('shape.'+q['puzzleId']) is not None or q['puzzleId'].startswith('sh_v18_')))
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

p1.js('__click("#play-card-pattern")')
check('E1.21 pattern 시작: "빈칸에 들어갈 것은 무엇일까?" 재생',
      p1.js('CWQ_TEST.koStory.key()') == 'game.pattern.prompt'
      and abs(p1.jsj('__k10last()')['t'] - pl_map['game.pattern.prompt'][0]) < 1e-9)
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

p1.js('__click("#play-card-story")')
check('E1.22 story 시작: "눌러서 하나 둘 셋 순서를 맞춰요!" 재생', p1.js('CWQ_TEST.koStory.key()') == 'game.story.prompt')
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

p1.js('__KV10__.plays.length = 0;')
p1.js('__click("#play-card-safety")')
q = p1.jsj('CWQ_TEST.state().pgRound.qs[0]')
last = p1.jsj('__k10last()')
check('E1.23 safety 시작: 상황 질문(safety.<id>) 실제 재생 — 36문항 모두 키 있음',
      p1.js('CWQ_TEST.koStory.key()') == 'safety.' + q['safetyId']
      and ((not last) if next(x for x in PLAYD['safety'] if x['id']==q['safetyId']).get('contentRev') else
           bool(last and abs(last['t']-pl_map['safety.'+q['safetyId']][0])<1e-9))
      and all(('safety.%s' % x['id']) in pl_map for x in PLAYD['safety'] if not x['id'].startswith('sf_v18_')), (q.get('safetyId'), last))
p1.js('__KV10__.plays.length = 0')
p1.js('(function(){ var r = CWQ_TEST.state().pgRound, q = r.qs[r.i]; var btns = __qa("#pg-choices [data-pg-ox]"); for (var i = 0; i < btns.length; i++){ if (btns[i].getAttribute("data-pg-ox") !== q.answer) { btns[i].click(); return; } } })()')
last = p1.jsj('__k10last()')
check('E1.24 safety 오답 → "다시 생각해 볼까?" 재생', last and abs(last['t'] - pl_map['play.try.think'][0]) < 1e-9, last)
p1.js('__click("#pg-btn-quit")'); p1.js('__flushTimers();')

# 라운드 끝 → "모두 끝났어요!"
p1.js('__click("#play-card-safety")')
p1.js('(function(){ for (var guard = 0; guard < 20; guard++){ var s = CWQ_TEST.state(); if (!s.pgRound) break; var q = s.pgRound.qs[s.pgRound.i]; if (!q) break; var btns = __qa("#pg-choices [data-pg-ox]"); for (var i = 0; i < btns.length; i++){ if (btns[i].getAttribute("data-pg-ox") === q.answer) { btns[i].click(); break; } } var nb = __byId("btn-next"); if (nb) nb.click(); } })()')
p1.js('__flushTimers();')
check('E1.25 한 판 끝 → 결과 화면 + "모두 끝났어요!" 재생 · 다시 듣기 키 해제',
      p1.js('__byId("pg-result").hidden') is False and p1.js('CWQ_TEST.koStory.key()') is None
      and p1.js('__byId("pg-btn-listen").hidden') is True
      and abs(p1.jsj('__k10last()')['t'] - pl_map['play.praise.done'][0]) < 1e-9, p1.jsj('__k10last()'))
check('E1.26 놀이 활동 후에도 기존 52키 보존 (새 키는 cwq_history_* 뿐)',
      all(p1.jsj('__storageRaw()').get(k) == v for k, v in FIX52.items() if k != 'cwq_streak'),
      [k for k, v in FIX52.items() if p1.jsj('__storageRaw()').get(k) != v][:5])

# ---- E2. sfxOn === false — 무음 존중 ----
p2 = Page({'cwq_sfx': '0'})
p2.ctx.eval(PACK_SRC['play'])
p2.js('__k10stub();')
p2.js('__click(\'.subject-tab[data-subject="play"]\')')
p2.js('__click("#play-card-color")')
check('E2.1 sfxOn=false: 놀이 시작해도 v10 음성 재생 0회 (조용히 처리)',
      p2.js('__KV10__.plays.length') == 0 and p2.js('CWQ_TEST.koStory.key()') is not None)
check('E2.2 sfxOn=false: cwqPlayKoAudio 는 true(처리됨) 반환 · 재생 0회', p2.js('CWQ_TEST.koStory.play("play.praise.great")') is True
      and p2.js('__KV10__.plays.length') == 0)
p2.js('__click("#pg-btn-quit")')
p2.js('__click(\'[data-sfx-toggle]\')')
p2.js('__click("#play-card-color")')
check('E2.3 효과음 다시 켜면 → 음성 재생 재개', p2.js('__KV10__.plays.length') >= 1 and p2.js('localStorage.getItem("cwq_sfx")') == '1')

# ---- E3. 국어 — 받아쓰기 · 맞춤법 문장 듣기 · 읽기 ----
p3 = Page(dict(FIX52), packs=('dict', 'extra'))
p3.js('__click(\'.subject-tab[data-subject="ko"]\')')
p3.js('__click(\'[data-ko-mode="dict"]\')')
q0 = p3.jsj('CWQ_TEST.state().koRound.qs[0]')
check('E3.1 받아쓰기 8문제 전원 소리 있음(hasAudio 8/8) · 팩 로드 후',
      all(x['hasAudio'] for x in p3.jsj('CWQ_TEST.state().koRound.qs')) and p3.js('__byId("ko-play-word").hidden') is False)
p3.js('__KV10__.plays.length = 0')
p3.js('__click("#ko-play-word")')
last = p3.jsj('__k10last()')
span_w = dc_map['w.' + q0['q']['id']]
check('E3.2 받아쓰기 🔊 다시 듣기 → v10 동화 구연 팩(w.<id>) 그 스팬을 1.0x 로 재생',
      last and abs(last['t'] - span_w[0]) < 1e-9 and last['rate'] == 1 and last['src'].startswith('blob:v10/mock/'), last)
p3.js('__click("#ko-play-slow")')
last = p3.jsj('__k10last()')
check('E3.3 🐢 느리게 0.75x → 같은 스팬 · rate 0.75',
      last and abs(last['t'] - span_w[0]) < 1e-9 and last['rate'] == 0.75, last)
check('E3.4 받아쓰기 화면 진입만으로는 기존 52키 변화 0 (쓰기 없음)', all(p3.jsj('__storageRaw()').get(k) == v for k, v in FIX52.items()))
p3.js('__click("#ko-btn-quit")')

# 맞춤법 퀴즈 — 문장 듣기 버튼이 v10 extra(s.<id>) 를 타는지
p3.js('__click(\'.subject-tab[data-subject="ko"]\')')
p3.js('__click(\'[data-ko-mode="quiz"]\')')
found = False
r = None
step = 0
for attempt in range(5):
    if found:
        break
    if attempt > 0 and p3.js("!!__byId('res-retry')"):
        p3.js("__click('#res-retry')")
    for step in range(12):
        r = p3.jsj('(function(){ var r = CWQ_TEST.state().round; if (!r) return null; var q = r.qs[r.i].q || r.qs[r.i]; return { id: q.id, cat: q.cat }; })()')
        if not r:
            break
        if ('s.' + r['id']) in ex_map:
            found = True
            break
        p3.js('(function(){ var btns = __qa("#choices .choice"); if (btns.length) btns[0].click(); var nb = __byId("btn-next"); for (var g = 0; g < 3 && !nb; g++){ var b = __qa("#choices .choice"); if (b.length) b[0].click(); nb = __byId("btn-next"); } if (nb) nb.click(); })()')
check('E3.5 맞춤법 퀴즈: v10 문장 듣기 클립이 있는 문항(#%d) 발견 · #btn-listen 보임 (TTS 없어도)' % step, found,
      r)
if found:
    p3.js('__KV10__.plays.length = 0')
    p3.js('__click("#btn-listen")')
    last = p3.jsj('__k10last()')
    check('E3.6 맞춤법 문장 듣기 → v10 extra(s.%s) 스팬 재생' % r['id'],
          last and abs(last['t'] - ex_map['s.' + r['id']][0]) < 1e-9, (last, ex_map.get('s.' + r['id'])))

# 읽기 — 문장 시퀀스 · 안내 · 확인 질문
p3.js('__click("#btn-quit")')
p3.js('__click(\'.subject-tab[data-subject="ko"]\')')
p3.js('__click(\'[data-ko-mode="read"]\')')
p3.js('__flushTimers(); __KV10__.plays.length = 0;')
p3.js('__click("#ko-readlist .ko-read-card")')
pid = p3.js('CWQ_TEST.state().koRound.p.id')
check('E3.7 읽기 열기: 안내 음성(p.read) 재생', p3.js('__KV10__.plays.length') >= 1
      and abs(p3.jsj('__KV10__.plays[0]')['t'] - ex_map['p.read'][0]) < 1e-9, p3.jsj('__KV10__.plays[0]'))
p3.js('__flushTimers(); __KV10__.plays.length = 0;')
p3.js('__click("#ko-read-play")')
first = p3.jsj('__k10last()')
p3.js('__runOneTimer();')
second = p3.jsj('__k10last()')
nsent = len(p3.jsj('CWQ_TEST.state().koRound.p.sentences'))
check('E3.8 읽기 듣기 → v10 문장 시퀀스(r.%s.0 → r.%s.1 …) 순서대로 재생' % (pid, pid),
      abs(first['t'] - ex_map['r.%s.0' % pid][0]) < 1e-9
      and (nsent < 2 or abs(second['t'] - ex_map['r.%s.1' % pid][0]) < 1e-9), (first, second, nsent))
p3.js('__click("#ko-read-done")')
last = p3.jsj('__k10last()')
check('E3.9 "읽었어요!" → 확인 질문(rq.%s) 음성 재생' % pid,
      abs(last['t'] - ex_map['rq.%s' % pid][0]) < 1e-9, last)
p3.js('__click("#ko-btn-quit")'); p3.js('__flushTimers();')

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL KO-AUDIO TESTS PASSED')
