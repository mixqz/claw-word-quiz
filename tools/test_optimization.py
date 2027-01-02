# -*- coding: utf-8 -*-
"""리소스 최적화 회귀 검사 — 번들 용량 · 글꼴 · 서비스 워커 · 오디오 스프라이트 타임라인.

검사 항목
  A. 번들: 업로드 파일 48개 · 런타임 < 10.0 MiB(11 MiB 대비 여유) · 폴더 전체 < 80파일
  B. 글꼴: fonts/ 번들 없음 · @font-face 없음 · Jua/Pretendard 이름은 유지
  C. PWA: sw.js CACHE 버전 v4 · ASSETS 가 실제 파일과 일치 · fonts 경로 없음
  D. 오디오: 영어 8개 스프라이트 gap 0.25s · 디코드 길이/비트레이트/무음 · data↔index↔pre_b4 일치
  E. 코드: sSet 예외 보호 · readCardOne O(1) 카드 조회
  F. 레이아웃 도구: optimize_audio_sprites.py --check 가 이미 최적화된 파일을 거부
"""
import hashlib
import json
import os
import re
import subprocess
import sys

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


PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:300])


HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
MANIFEST = json.load(open(os.path.join(APP, 'manifest.webmanifest'), encoding='utf-8'))

app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
uploaded = sorted(f for f in app_files if not f.startswith('docs/') and f not in ('README.md', '.gitignore'))

# ============================================================================
# A. 번들
# ============================================================================
print('\n=== A. BUNDLE ===')
total = sum(os.path.getsize(os.path.join(APP, f)) for f in uploaded)
mib = total / 1048576.0
print('  uploaded: %d files · %d bytes · %.3f MiB (headroom to 11 MiB: %.3f MiB)' % (
    len(uploaded), total, mib, 11.0 - mib))
check('A1 runtime file count = 199 (70 baseline + 128 illustrations + registry; deploy files incl docs = %d)' % len(app_files),
      len(uploaded) == 199, (len(uploaded), len(app_files)))
check('A2 runtime bundle < 30.0 MiB (v10 adds Korean storyteller audio sprites play 2.0 + dict 5.9 + extra 5.2 MiB; GitHub Pages has no such limit)', total < int(30.0 * 1024 * 1024), total)
check('A3 no bundled font files (fonts/ removed)', not any(f.startswith('fonts/') for f in uploaded),
      [f for f in uploaded if f.startswith('fonts/')])
check('A4 per-category caps: mp3 < 5.8 MiB · imgdata < 3.3 MiB · html < 1.05 MiB (v18 learning modes; total cap unchanged)',
      sum(os.path.getsize(os.path.join(APP, f)) for f in uploaded if f.endswith('.mp3')) < int(5.8 * 1048576)
      and sum(os.path.getsize(os.path.join(APP, f)) for f in uploaded if f.startswith(('imgdata-', 'en-imgdata-'))) < int(3.3 * 1048576)
      and os.path.getsize(os.path.join(APP, 'index.html')) < int(1.05 * 1048576))

# ============================================================================
# B. 글꼴
# ============================================================================
print('\n=== B. FONTS ===')
check('B1 no @font-face rule in index.html', '@font-face' not in HTML)
check('B2 no fonts/ path referenced in index.html / sw.js / manifest',
      'fonts/' not in HTML and 'fonts/' not in SW and 'fonts/' not in json.dumps(MANIFEST))
check('B3 Jua/Pretendard kept as named font stacks (host provides them)',
      '"Jua"' in HTML and '"Pretendard"' in HTML and '--font-display' in HTML and '--font-body' in HTML)
check('B4 no woff2/ttf/otf files in the bundle', not any(f.lower().endswith(('.woff2', '.woff', '.ttf', '.otf')) for f in uploaded))

# ============================================================================
# C. 서비스 워커
# ============================================================================
print('\n=== C. SERVICE WORKER ===')
cache_ver = re.search(r"var CACHE = '([^']+)'", SW)
check('C1 sw cache name bumped (v9)', bool(cache_ver) and cache_ver.group(1) == 'mallang-word-quiz-v24', cache_ver and cache_ver.group(1))
listed = re.findall(r"'\./([^']*)'", SW)
assets = set(x for x in listed if x and x != '' and x != 'imgdata-')
for i in range(1, 17):
    assets.add('imgdata-%d.js' % i)
expected = set(f for f in uploaded if f.endswith(('.js', '.mp3', '.png', '.css', '.webp')) or f in ('index.html', 'manifest.webmanifest')) - {'sw.js'}
missing = sorted(a for a in assets if a and not os.path.exists(os.path.join(APP, a)))
uncovered = sorted(expected - assets)
check('C2 sw ASSETS all exist on disk (no 404 install failures)', not missing, missing)
check('C3 sw ASSETS covers every runtime JS/CSS/MP3/icon/WebP/manifest', not uncovered, uncovered)

# ============================================================================
# D. 오디오 스프라이트
# ============================================================================
print('\n=== D. AUDIO SPRITES (gap 0.25s) ===')
SR = 22050


def load_pcm(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0


def rms(pcm, a, b):
    seg = pcm[int(a * SR):int(b * SR)]
    return float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0


sizes = {}
for st in ['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'hw']:
    idx = json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index.json' % st), encoding='utf-8'))
    js = open(os.path.join(APP, 'en-audio-%s.js' % st), encoding='utf-8').read()
    data = json.loads(js[js.index('{'):js.rindex('};') + 1]) if '};' in js else json.loads(js[js.index('{'):js.rindex('}') + 1])
    say = 'ABCDEFGH'[['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'hw'].index(st)]
    mp3 = os.path.join(APP, 'en-sprite-%s.mp3' % st)
    sizes[st] = os.path.getsize(mp3)
    probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                       'format=duration,bit_rate:stream=codec_name,sample_rate,channels',
                                       '-of', 'json', mp3], stdout=subprocess.PIPE, check=True).stdout.decode())
    fmt = probe['format']
    br = int(fmt['bit_rate'])
    want_br = 48 if st == 'e1' else 32
    check('D-%s.1 gap=0.25 · bitrate=%dk · data duration == index' % (say, want_br),
          abs(idx['gap'] - 0.25) < 1e-9 and idx['bitrateKbps'] == want_br and data['duration'] == idx['duration']
          # Container duration includes MP3 encoder delay/padding and may vary
          # across ffprobe releases. D.2 separately verifies decoded PCM within 30 ms.
          and -0.03 < float(fmt['duration']) - idx['duration'] < 0.12
          and ((40000 < br < 56000) if st == 'e1' else (24000 < br < 40000)),
          (idx['gap'], idx['bitrateKbps'], fmt['duration'], idx['duration'], br))
    clips = []
    for sec in ('words', 'extras', 'phonemes', 'sentences'):
        for k, v in idx.get(sec, {}).items():
            if v.get('alias'):
                continue
            clips.append((v['start'], v['end'], sec + ':' + k))
    clips.sort()
    bounds = all(0 < s < e <= idx['duration'] + 1e-6 for s, e, _ in clips)
    gaps = all(clips[i][1] + 0.20 < clips[i + 1][0] for i in range(len(clips) - 1))
    pcm = load_pcm(mp3)
    dur_ok = abs(len(pcm) / SR - idx['duration']) < 0.03
    gap_sil = all(rms(pcm, (clips[i][1] + clips[i + 1][0]) / 2 - 0.08, (clips[i][1] + clips[i + 1][0]) / 2 + 0.08) < 0.001
                  for i in range(len(clips) - 1))
    speech = all(rms(pcm, s + (e - s) * 0.2, e - (e - s) * 0.2) > 0.02 for s, e, _ in clips)
    pad = all(rms(pcm, s + 0.008, s + 0.028) < 0.02 for s, e, _ in clips)
    headtail = rms(pcm, 0, 0.1) < 0.001 and rms(pcm, idx['duration'] - 0.15, idx['duration'] - 0.02) < 0.001
    check('D-%s.2 %d clips: bounds · gap≥0.20s · decoded dur · gaps silent · speech · pad · head/tail'
          % (say, len(clips)), bounds and gaps and dur_ok and gap_sil and speech and pad and headtail,
          (bounds, gaps, dur_ok, gap_sil, speech, pad, headtail))
    # data ↔ index (words/extras/sentences/phonemes/letters)
    bad = []
    if 'words' in data:
        for w, c in data['words'].items():
            if abs(c['start'] - idx['words'][w]['start']) > 1e-9 or abs(c['end'] - idx['words'][w]['end']) > 1e-9:
                bad.append('w:' + w)
    for w, c in data.get('extras', {}).items():
        if abs(c['start'] - idx['extras'][w]['start']) > 1e-9 or abs(c['end'] - idx['extras'][w]['end']) > 1e-9:
            bad.append('x:' + w)
    for s in data.get('sentences', []):
        if abs(s['start'] - idx['sentences'][s['id']]['start']) > 1e-9 or abs(s['end'] - idx['sentences'][s['id']]['end']) > 1e-9:
            bad.append('s:' + s['id'])
    if 'phonemes' in data:
        if st == 'e0':
            for L in data['letters']:
                if abs(L['start'] - idx['phonemes'][L['letter']]['start']) > 1e-9 or abs(L['end'] - idx['phonemes'][L['letter']]['end']) > 1e-9:
                    bad.append('l:' + L['letter'])
        else:
            for ph in data['phonemes']:
                if abs(ph['start'] - idx['phonemes'][ph['letter']]['start']) > 1e-9 or abs(ph['end'] - idx['phonemes'][ph['letter']]['end']) > 1e-9:
                    bad.append('g:' + ph['letter'])
    check('D-%s.3 data timestamps == index timestamps' % say, not bad, bad[:5])
    pre_path = os.path.join(TOOLS, 'en_sprite_%s_index_pre_b4.json' % st)
    if os.path.exists(pre_path):
        pre = json.load(open(pre_path, encoding='utf-8'))
        pbad = []
        for sec in ('words', 'extras', 'phonemes', 'sentences'):
            for k, v in pre.get(sec, {}).items():
                if idx.get(sec, {}).get(k) != v:
                    pbad.append(sec + ':' + k)
        new_ws = [idx['words'][k]['start'] for k in idx['words'] if k not in pre['words']]
        new_ss = [idx['sentences'][k]['start'] for k in idx['sentences'] if k not in pre['sentences']]
        ok_pre = not pbad and all(s >= pre['duration'] - 1e-9 for s in new_ws + new_ss) and pre['gap'] == 0.25
        check('D-%s.4 pre_b4 index entries retimed with data · new clips at/after pre duration' % say, ok_pre,
              (pbad[:3], pre['duration'], (new_ws + new_ss)[:3]))
print('  sprite bytes:', {k: sizes[k] for k in ['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'hw']},
      'total', sum(sizes.values()))
check('D5 total English sprite bytes < 4.4 MiB (was 4.527 MiB before gap trim)', sum(sizes.values()) < int(4.4 * 1048576),
      sum(sizes.values()))

# ============================================================================
# E. 코드 수준 최적화
# ============================================================================
print('\n=== E. CODE ===')
check('E1 sSet guards storage exceptions (try/catch → false)',
      re.search(r'function sSet\(k, v\)\{\s*try \{ __RAW_LS\.setItem', HTML) is not None
      and 'catch (e) { return false; }' in HTML)
check('E2 readCardOne O(1) lookup exists; recordAnswer/markKnown no longer scan all cards',
      'function readCardOne(' in HTML and 'var cur = readCardOne(q.id)' in HTML
      and 'var cur = readCardOne(id)' in HTML)
ra = HTML[HTML.index('function recordAnswer(q, ok){'):HTML.index('function recordAnswer(q, ok){') + 400]
mk = HTML[HTML.index('function markKnown(id){'):HTML.index('function markKnown(id){') + 500]
check('E3 recordAnswer & markKnown do not call readCards()', 'readCards()' not in ra and 'readCards()' not in mk)

# ============================================================================
# F. 도구
# ============================================================================
print('\n=== F. TOOLING ===')
p = subprocess.run([sys.executable, os.path.join(TOOLS, 'optimize_audio_sprites.py'), '--check'],
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
check('F1 optimizer refuses to re-run on already-optimized sprites (gap 0.25)',
      p.returncode != 0 and b'already optimized' in p.stderr, p.stderr.decode()[:120])
check('F2 optimizer script shipped in tools', os.path.exists(os.path.join(TOOLS, 'optimize_audio_sprites.py')))

print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:200])
    sys.exit(1)
print('ALL OPTIMIZATION TESTS PASSED')
