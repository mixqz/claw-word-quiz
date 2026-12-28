# -*- coding: utf-8 -*-
"""v10 한국어 동화 구연 음성(ko-kr-storyteller-9) — 오프라인 스프라이트 빌더.

파이프라인은 영어 그림 낱말(tools/build_en_audio_pic.py, Kore)에서 검증한 방식을 그대로 쓴다.
  1. 팩(play / dict / extra)의 항목을 정해진 크기의 배치로 묶어
     `speech --file <txt> --voice ko-kr-storyteller-9 --out <mp3>` 로 녹음한다.
     항목 사이는 ` <short pause> `. 항목 안의 문장부호(! ? . , · …)는 경계 검출이 흔들리지
     않도록 공백으로 바꾸고 끝 문장부호만 남긴다(대본이 필요하면 tts_text 로 따로 적는다).
     원본 배치 MP3 는 저장소 밖 /workspace/mini-apps/clay-word-quiz-audio/ko-story/ 에 보관.
  2. ffmpeg 로 24kHz 모노 PCM 을 꺼내 RMS 에너지로 발화 덩어리를 분리하고
     **검출 수 != 배치 항목 수** 면 기준(임계값·병합 간격)을 바꿔 보고, 그래도 안 맞으면
     배치를 절반으로 나눠 다시 녹음한다(추측 매핑 금지).
  3. 클립: 앞 100ms 헤드 패딩 + 뒤 180ms 테일 패딩, 양 끝 페이드,
     활성 RMS -18.1dBFS(0.125) 정규화(피크 상한 -1dBFS 0.891).
  4. 팩 전체를 클립 사이 0.30s 무음 갭으로 이어 MP3 32kbps·24kHz·mono 로 인코딩하고
     base64 로 ko-audio-<pack>.js 에 싣는다.
     window.CWQ_KO_AUDIO.v10.<pack> = { voice, count, gap, sr, kbps, headPad, tailPad, duration, map, b64 }

실행
  python3 tools/build_ko_story_audio.py --plan
  python3 tools/build_ko_story_audio.py --pack play            # 녹음(없는 배치만) + 패킹
  python3 tools/build_ko_story_audio.py --pack dict --batch 100
  python3 tools/build_ko_story_audio.py --pack extra --limit 60 # 앞에서 60항목만 녹음·패킹(부분)
  python3 tools/build_ko_story_audio.py --pack dict --pack-only
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import wave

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

AUDIO_DIR = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-audio', 'ko-story')
BATCH_DIR = os.path.join(AUDIO_DIR, 'batches')
CLIPS_DIR = os.path.join(AUDIO_DIR, 'clips')
META_DIR = os.path.join(AUDIO_DIR, 'meta')
CALL_LOG = os.path.join(AUDIO_DIR, 'speech_calls.log')
MANIFEST = os.path.join(AUDIO_DIR, 'manifest.json')

SR = 24000
VOICE = 'ko-kr-storyteller-9'
GAP_SEC = 0.30
HEAD_PAD_SEC = 0.10     # 100ms
TAIL_PAD_SEC = 0.18     # 180ms
EDGE_FADE_SEC = 0.005
CLIP_FADE_SEC = 0.010
TARGET_RMS = 0.125      # 활성 발화 RMS ≈ -18.1 dBFS
PEAK_CEIL = 0.891       # -1 dBFS
BITRATE = '32k'

PACKS = ('play', 'dict', 'extra')
JS_NAME = {'play': 'ko-audio-play.js', 'dict': 'ko-audio-dict.js', 'extra': 'ko-audio-extra.js'}
DEFAULT_BATCH = {'play': 30, 'dict': 100, 'extra': 40}
CLIP_MIN = {'play': 0.30, 'dict': 0.30, 'extra': 0.30}
CLIP_MAX = {'play': 6.00, 'dict': 2.50, 'extra': 7.00}

SEP = ' <short pause> <short pause> '   # 항목 경계: 내부 쉼(≤0.4s)보다 확실히 긴 0.8~1.4s
MERGE_GAPS = (0.60, 0.55, 0.50, 0.65, 0.45, 0.70, 0.40, 0.75)
THRESHOLDS = (-45, -40, -50, -35, -30, -55)
# 발화 길이 기대값(음절): dur ≈ DUR_A + DUR_B * syllables — 검출이 한 항목을 쪼개고 옆 항목과
# 합쳐도 개수가 우연히 맞을 수 있어(추측 매핑 금지) 비율로 한 번 더 걸러 낸다.
DUR_A = 0.18
DUR_B = 0.150
RATIO_LO = 0.45
RATIO_HI = 1.90
MIN_QUALITY = 1.0    # 경계 간격 / 내부 간격 분리도(같으면 안 됨)


class EnergyExhausted(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# 데이터 불러오기
# ---------------------------------------------------------------------------
def _read(path):
    return open(os.path.join(APP, path), encoding='utf-8').read()


def _js_obj(src, marker='window.'):
    """`window.X = {...};` 형태 JS 데이터에서 JSON 객체만 꺼낸다."""
    i = src.index('{')
    j = src.rindex('}')
    return json.loads(src[i:j + 1])


def load_toddler():
    return _js_obj(_read('toddler-play-data.js'))


def load_play():
    return _js_obj(_read('play-games-data.js'))


def load_read():
    return _js_obj(_read('ko-read.js'))


def load_questions():
    """index.html 의 var QUESTIONS = [...] (1000 낱말 맞춤법/받아쓰기) — quickjs 로 평가."""
    import quickjs
    html = _read('index.html')
    i = html.index('var QUESTIONS = [')
    j = html.index('\n  ];', i)
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    ctx.eval(html[i:j + 5] + ';')
    return json.loads(ctx.eval('JSON.stringify(QUESTIONS)'))


def syl_count(word):
    return sum(1 for ch in str(word) if ch != ' ')


# ---------------------------------------------------------------------------
# 항목 정의: [(canonical_key, display_text, tts_text_or_None, [alias_keys])]
# ---------------------------------------------------------------------------
SIZE_KEYS = {
    '누가 더 클까?': 'size.big',
    '누가 더 작을까?': 'size.small',
    '더 긴 건?': 'size.long',
    '더 짧은 건?': 'size.short',
    '더 높은 건?': 'size.tall',
    '더 낮은 건?': 'size.low',
    '가장 큰 건?': 'size.biggest',
    '가장 작은 건?': 'size.smallest',
    '가장 긴 건?': 'size.longest',
    '가장 짧은 건?': 'size.shortest',
    '가장 높은 건?': 'size.tallest',
    '가장 낮은 건?': 'size.lowest',
}

PLAY_COMMON = [
    ('play.try.again', '다시 찾아볼까?', None, []),
    ('play.try.size', '다시 잘 살펴볼까?', None, []),
    ('play.try.count', '다시 세어 볼까?', None, []),                 # + play.try.count2 로 이어 재생
    ('play.try.count2', '하나씩 짚어 봐!', None, []),
    ('play.try.think', '다시 생각해 볼까?', None, []),
    ('play.try.flip', '다시 뒤집어 볼까?', None, []),
    ('play.praise.great', '참 잘했어요!', None, []),
    ('play.praise.good', '잘했어요!', None, []),
    ('play.praise.ding', '딩동댕!', None, []),
    ('play.praise.pair', '짝! 찾았어요!', None, []),
    ('play.praise.half', '하나 더 찾아봐!', None, ['play.praise.more']),  # "하나 찾았어! 하나 더 찾아봐!"
    ('play.praise.done', '모두 끝났어요!', None, []),
    ('play.praise.finish', '한 판 끝났어요!', None, []),
    ('play.praise.perfect', '완벽해요! 놀이 천재!', None, []),
    ('play.praise.fun', '신나게 놀았어요!', None, []),
    ('play.prompt.count_all', '모두 몇 개일까요?', None, []),
    ('play.prompt.count_how', '몇 개일까?', None, []),                # + count_how2 로 이어 재생
    ('play.prompt.count_how2', '하나씩 톡톡 세어 봐!', None, []),
    ('play.prompt.memory', '같은 그림 두 장을 찾아 톡!', None, []),
    ('play.prompt.memory_alt', '똑같은 그림 두 장을 찾아봐!', None, []),
    ('play.prompt.same_twin', '똑같은 그림을 찾아 톡!', None, []),
    ('play.prompt.same_twin_alt', '위와 똑같은 그림을 찾아 톡!', None, []),
    ('play.prompt.same_odd', '다른 그림 하나를 찾아 톡!', None, []),
]

COUNT_NUM_KO = ['하나', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열']

# 게임 소개 — 내부 쉼이 생기지 않도록 한 호흡짜리 문장으로 적는다
INTRO = [
    ('intro.color', '같은 색깔을 찾아 톡 눌러 봐!', None, []),
    ('intro.size', '누가 더 크고 누가 더 작은지 찾아봐!', None, []),
    ('intro.memory', '카드를 뒤집어 같은 그림 두 장을 찾아봐!', None, []),
    ('intro.count', '하나씩 톡톡 세고 알맞은 숫자를 골라 봐!', None, []),
    ('intro.same', '똑같은 그림도 찾고 다른 그림 하나도 찾아봐!', None, []),
    ('intro.shadow', '까만 그림자를 보고 어떤 물건인지 찾아봐!', None, []),
    ('intro.shape', '빈칸에 맞는 도형을 찾아 이어 붙여 봐!', None, []),
    ('intro.pattern', '알록달록 규칙을 찾아 다음 모양을 이어 붙여!', None, []),
    ('intro.story', '세 장면을 차례로 눌러 이야기 순서를 맞춰!', None, []),
    ('intro.safety', '안전한지 위험한지 오와 엑스로 골라 봐!', None, []),
]

GAME_PROMPTS = [
    ('game.shadow.prompt', '이 그림자는 무엇일까요?', None, []),
    ('game.shape.prompt', '빈칸에 들어갈 것은 무엇일까?', None, ['game.pattern.prompt']),
    ('game.story.prompt', '눌러서 1 → 2 → 3 순서를 맞춰요!', '눌러서 하나 둘 셋 순서를 맞춰요!', []),
    ('game.safety.prompt', '이 행동이 안전할까요?', None, []),
]

SIZE_ALT = [
    ('size.long_alt', '더 긴 건 무엇일까?', None, []),
    ('size.short_alt', '더 짧은 건 무엇일까?', None, []),
    ('size.tall_alt', '더 높은 건 무엇일까?', None, []),
    ('size.low_alt', '더 낮은 건 무엇일까?', None, []),
]


def build_play_items():
    T = load_toddler()
    P = load_play()
    items = list(PLAY_COMMON)
    # 1) 색깔 짝꿍 찾기 — 8색 지시문(+ hard 두 개 찾기)
    for c in T['colors']:
        w = c['word']
        items.append(('color.%s.find' % c['id'], '%s을 찾아 톡!' % w, None, []))
        items.append(('color.%s.two' % c['id'], '%s 두 개를 찾아 톡!' % w, None, []))
    # 2) 개수 세기 숫자 — 하나! ~ 열!
    for i, ko in enumerate(COUNT_NUM_KO, 1):
        items.append(('count.%d' % i, ko + '!', None, []))
    # 3) 크기 비교 — 데이터의 실제 지시문 전부 + '무엇일까?' 변형
    seen = set()
    for v in T['size']:
        pr = v['prompt']
        if pr in seen:
            continue
        seen.add(pr)
        key = SIZE_KEYS.get(pr)
        if not key:
            raise RuntimeError('size prompt unknown: ' + pr)
        items.append((key, pr, None, []))
    items.extend(SIZE_ALT)
    # 4) 게임 소개 10종
    items.extend(INTRO)
    # 5) 기존 놀이 5종 지시문
    items.extend(GAME_PROMPTS)
    # 6) 도형 퍼즐 30문항의 지시문
    for pz in P['shape']:
        items.append(('shape.%s' % pz['id'], pz['prompt'], None, []))
    # 7) 생활 안전 O/X 36문항 상황 질문
    for sf in P['safety']:
        items.append(('safety.%s' % sf['id'], sf['situation'], None, []))
    return items


def build_dict_items():
    qs = load_questions()
    out = []
    for q in qs:
        out.append(('w.%s' % q['id'], q['answer'], None, []))
    return out


def spell_sentence_text(q):
    return str(q['sentence']).replace('___', '빈칸')


def select_spell(qs, n):
    """맞춤법 문장 듣기 대상(비-vowel)을 (난이도 × 유형) 칸에 고루 나눠 고른다 — 원 순서 유지."""
    if n is None or n <= 0:
        return []
    nv = [q for q in qs if q['cat'] != 'vowel']
    cells = {}
    for idx, q in enumerate(nv):
        cells.setdefault((q['level'], q['cat']), []).append(idx)
    picks = []
    keys = sorted(cells.keys())
    k = 0
    while len(picks) < min(n, len(nv)):
        added = False
        for key in keys:
            arr = cells[key]
            if k < len(arr):
                picks.append(nv[arr[k]])
                added = True
                if len(picks) >= n:
                    break
        if not added:
            break
        k += 1
    picks.sort(key=lambda q: nv.index(q))
    return picks


def build_extra_items(limit=None, spell_limit=None):
    """읽기 지문 문장(113) → 읽기 확인 질문(40) → 안내 문구 → 맞춤법 질문 문장(선택)."""
    R = load_read()
    items = []
    # 1) 짧은 글 읽기 — 지문 문장(한 문장 = 한 클립) · 확인 질문
    for p in R['passages']:
        pid = p['id']
        for si, se in enumerate(p['sentences']):
            items.append(('r.%s.%d' % (pid, si), se, None, []))
    for p in R['passages']:
        items.append(('rq.%s' % p['id'], p['question']['q'], None, []))
    # 2) 국어 화면 안내 문구
    items.extend([
        ('p.read', '소리 내어 읽어 보고, 다 읽었으면 버튼을 눌러요.', None, []),
        ('p.readq', '이야기를 잘 읽었나요? 문제를 풀어 볈까요?', None, []),
        ('p.dict', '문장을 읽고, 빈칸 낱말을 자모 타일로 만들어 봐!', None, []),
        ('p.spell_img', '그림에 맞는 낱말은?', None, []),
        ('p.spell_ctx', '빈칸에 알맞은 낱말은?', None, []),
        ('p.vocab', '뜻이 어떤 낱말인지 골라 봐!', None, []),
        ('p.read_done', '읽었어요!', None, []),
    ])
    # 3) 맞춤법 퀴즈 질문(문장 듣기) — ㅐ/ㅔ 소리 변별(vowel) 제외 · 기존 오디오 파일이 없던 문항
    qs = load_questions()
    for q in select_spell(qs, spell_limit):
        items.append(('s.%s' % q['id'], spell_sentence_text(q), None, []))
    if limit is not None and limit > 0:
        items = items[:limit]
    return items


def build_items(pack, limit=None, spell_limit=None):
    if pack == 'play':
        return build_play_items()
    if pack == 'dict':
        return build_dict_items()
    if pack == 'extra':
        return build_extra_items(limit, spell_limit)
    raise RuntimeError('unknown pack ' + pack)


# ---------------------------------------------------------------------------
# 대본 텍스트
# ---------------------------------------------------------------------------
_END_PUNCT = '.?!'
_INNER_PUNCT = re.compile(r"[!?.,·…→]+")


def sanitize_tts(text, tts_text=None):
    """경계 검출용 대본: 문장 안 문장부호는 공백으로, 끝 문장부호 하나만 남긴다."""
    t = (tts_text if tts_text else text).strip()
    if not t:
        return ''
    end = t[-1] if t[-1] in _END_PUNCT else '.'
    body = t[:-1] if t[-1] in _END_PUNCT else t
    body = _INNER_PUNCT.sub(' ', body)
    body = re.sub(r'\s+', ' ', body).strip()
    return body + end


# ---------------------------------------------------------------------------
# 오디오 유틸 (build_en_audio_pic.py 와 동일)
# ---------------------------------------------------------------------------
def decode_pcm(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1',
                        '-f', 's16le', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError('ffmpeg decode failed: ' + p.stderr.decode('utf-8', 'replace')[:400])
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


def encode_mp3(pcm, out_path):
    raw = np.clip(np.round(pcm * 32768.0), -32768, 32767).astype('<i2').tobytes()
    p = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1',
                        '-i', 'pipe:0', '-c:a', 'libmp3lame', '-b:a', BITRATE, '-ar', str(SR),
                        '-ac', '1', out_path], input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError('ffmpeg encode failed: ' + p.stderr.decode('utf-8', 'replace')[:400])


def ffprobe_duration(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'default=nw=1:nk=1', path], stdout=subprocess.PIPE, check=True)
    return float(p.stdout.decode().strip() or 0)


def write_wav(path, pcm):
    raw = np.clip(np.round(pcm * 32768.0), -32768, 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(raw.tobytes())


def read_wav(path):
    with wave.open(path, 'rb') as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0


def log_call(tag, n, status, seconds=None, note=''):
    os.makedirs(AUDIO_DIR, exist_ok=True)
    with open(CALL_LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'tag': tag, 'items': n,
                            'voice': VOICE, 'status': status, 'seconds': seconds,
                            'note': note}, ensure_ascii=False) + '\n')


def _ws(path):
    """speech 명령은 워크스페이스 최상단 기준 상대 경로를 읽는다."""
    return os.path.relpath(path, ROOT).replace(os.sep, '/')


def run_speech(txt_path, out_path, tag, n):
    for attempt in range(4):
        p = subprocess.run(['speech', '--file', _ws(txt_path), '--voice', VOICE, '--out', _ws(out_path)],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=420)
        out = (p.stdout or '').strip()
        res = None
        for line in reversed(out.splitlines()):
            line = line.strip()
            if line.startswith('{'):
                try:
                    res = json.loads(line)
                    break
                except Exception:
                    pass
        if res is None:
            log_call(tag, n, 'bad_output', None, (out + ' | ' + (p.stderr or ''))[:300])
            if attempt < 3:
                time.sleep(5)
                continue
            raise RuntimeError('speech returned no json for %s: %s' % (tag, (out + p.stderr)[:400]))
        code = res.get('code')
        if res.get('ok'):
            sec = (res.get('data') or {}).get('seconds')
            log_call(tag, n, 'ok', sec)
            return res
        if code == 'energy_exhausted':
            log_call(tag, n, 'energy_exhausted', None, res.get('message', ''))
            raise EnergyExhausted(res.get('message', 'energy_exhausted'))
        if code == 'rate_limited':
            data = res.get('data') or {}
            wait = data.get('retry_after') or data.get('retryAfter') or data.get('seconds') or 30
            try:
                wait = float(wait)
            except Exception:
                wait = 30.0
            log_call(tag, n, 'rate_limited', None, 'wait %.0fs' % wait)
            time.sleep(min(max(wait, 2.0), 120.0))
            continue
        log_call(tag, n, 'error:' + str(code), None, res.get('message', '')[:200])
        if attempt >= 2:
            raise RuntimeError('speech error for %s: %s' % (tag, json.dumps(res, ensure_ascii=False)[:400]))
        time.sleep(3)
    raise RuntimeError('speech retries exhausted for ' + tag)


# ---------------------------------------------------------------------------
# 발화 구간 검출
# ---------------------------------------------------------------------------
def envelope(pcm):
    win = int(0.02 * SR)
    hop = int(0.002 * SR)
    n = 1 + (len(pcm) - win) // hop
    if n <= 0:
        return None, None, None, None
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    rms = np.sqrt((pcm[idx] ** 2).mean(axis=1))
    db = 20 * np.log10(np.maximum(rms, 1e-9))
    return db, win, hop, n


def detect_blocks(pcm, expected):
    """RMS 엔벨로프로 발화 덩어리 검출.

    조용한 구간(간격)을 큰 순서로 늘어놓고 가장 큰 expected-1 개를 경계로 삼는다.
    경계로 고른 가장 작은 간격이 나머지 간격의 최대값보다 확실히 커야(max_gap 분리도 quality)
    깔끔한 절단으로 인정한다. 반환: (blocks, thr, mg, quality)
    """
    db, win, hop, n = envelope(pcm)
    if db is None:
        return None, None, None, 0.0
    for thr in THRESHOLDS:
        on = db > thr
        segs = []
        s = None
        for i, v in enumerate(on):
            t = i * hop / SR
            if v and s is None:
                s = t
            elif not v and s is not None:
                if t + win / SR - s >= 0.03:
                    segs.append([s, t + win / SR])
                s = None
        if s is not None:
            segs.append([s, len(pcm) / SR])
        if not segs:
            continue
        if expected == 1:
            return [[segs[0][0], segs[-1][1]]], thr, None, 9.9
        if len(segs) < expected:
            continue
        gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
        order = sorted(range(len(gaps)), key=lambda i: gaps[i], reverse=True)
        cut = set(order[:expected - 1])
        min_b = min(gaps[i] for i in cut)
        rest = [gaps[i] for i in range(len(gaps)) if i not in cut]
        max_i = max(rest) if rest else 0.0
        if min_b <= max_i or min_b < 0.15:
            continue
        blocks = []
        bs = segs[0][0]
        for i in range(len(segs) - 1):
            if i in cut:
                blocks.append([bs, segs[i][1]])
                bs = segs[i + 1][0]
        blocks.append([bs, segs[-1][1]])
        blocks = [b for b in blocks if b[1] - b[0] >= 0.05]
        if len(blocks) != expected:
            continue
        quality = min_b / max(max_i, 1e-3)
        return blocks, thr, round((min_b + max_i) / 2.0, 3), quality
    return None, None, None, 0.0


def slice_batch(pcm, blocks):
    n = len(pcm)
    out = []
    for i, (t0, t1) in enumerate(blocks):
        prev_end = blocks[i - 1][1] if i > 0 else 0.0
        next_start = blocks[i + 1][0] if i + 1 < len(blocks) else n / SR
        lo_lim = (prev_end + t0) / 2.0
        hi_lim = (t1 + next_start) / 2.0
        a = max(0.0, t0 - 0.020, lo_lim)
        b = min(n / SR, t1 + 0.030, hi_lim)
        out.append([a, b])
    return out


def make_clip(pcm, a, b):
    ia = max(0, int(round(a * SR)))
    ib = min(len(pcm), int(round(b * SR)))
    sp = np.array(pcm[ia:ib], dtype=np.float64)
    if len(sp) < int(0.05 * SR):
        raise RuntimeError('speech segment too short: %.3fs' % (len(sp) / SR))
    active = sp[np.abs(sp) > 0.003]
    rms_act = float(np.sqrt((active ** 2).mean())) if len(active) else float(np.sqrt((sp ** 2).mean()))
    peak = float(np.abs(sp).max()) or 1e-6
    gain = TARGET_RMS / max(rms_act, 1e-6)
    if peak * gain > PEAK_CEIL:
        gain = PEAK_CEIL / peak
    sp *= gain
    nf = min(int(EDGE_FADE_SEC * SR), len(sp) // 2)
    if nf > 0:
        r = np.linspace(0.0, 1.0, nf)
        sp[:nf] *= r
        sp[-nf:] *= r[::-1]
    head = np.zeros(int(round(HEAD_PAD_SEC * SR)))
    tail = np.zeros(int(round(TAIL_PAD_SEC * SR)))
    clip = np.concatenate([head, sp, tail])
    nfc = min(int(CLIP_FADE_SEC * SR), len(clip) // 2)
    if nfc > 0:
        r2 = np.linspace(0.0, 1.0, nfc)
        clip[:nfc] *= r2
        clip[-nfc:] *= r2[::-1]
    info = {'a': round(a, 4), 'b': round(b, 4), 'speechSec': round(len(sp) / SR, 4),
            'clipSec': round(len(clip) / SR, 4), 'gain': round(gain, 4),
            'peakAfter': round(float(np.abs(clip).max()), 4),
            'rmsActiveAfter': round(float(np.sqrt((clip[np.abs(clip) > 0.003] ** 2).mean())), 4)}
    return clip, info


def clip_slug(key):
    return re.sub(r'[^0-9A-Za-z_.-]', '_', key)


# ---------------------------------------------------------------------------
# 배치 녹음 → 클립
# ---------------------------------------------------------------------------
def _syllables(text):
    return len(re.sub(r"[\s!?.,·…'\"()~\-]", '', text))


def _speech_segments(pcm, thr):
    db, win, hop, n = envelope(pcm)
    on = db > thr
    segs = []
    s = None
    for i, v in enumerate(on):
        t = i * hop / SR
        if v and s is None:
            s = t
        elif not v and s is not None:
            if t + win / SR - s >= 0.03:
                segs.append([s, t + win / SR])
            s = None
    if s is not None:
        segs.append([s, len(pcm) / SR])
    return segs


def duration_ratio_ok(items, blocks):
    """발화 길이 비율 검사 — 한 항목이 쪼개지고 옆 항목이 합쳐져 개수만 맞는 경우를 걸러 낸다.
    절대 비율(음절 길이 기대값 대비)로 본다 — 팩 안 문장 길이가 고르지 않아도 기준이 흔들리지 않게."""
    if len(items) < 2:
        return True, []
    bad = []
    for it, (a, b) in zip(items, blocks):
        syl = max(1, _syllables(sanitize_tts(it[1], it[2])))
        pred = DUR_A + DUR_B * syl
        r = (b - a) / pred
        if r < RATIO_LO or r > RATIO_HI:
            bad.append((it[0], round(r, 2)))
    return (not bad), bad


def solo_clip(pack, item, tag, manifest, stats):
    """한 항목만 따로 녹음 — 문장 안 쉼이 있어도 통째로 한 클립으로 쓴다."""
    clip_dir = os.path.join(CLIPS_DIR, pack)
    os.makedirs(clip_dir, exist_ok=True)
    os.makedirs(BATCH_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    k = item[0]
    wav = os.path.join(clip_dir, clip_slug(k) + '.wav')
    if os.path.exists(wav):
        return
    mp3_path = os.path.join(BATCH_DIR, tag + '.mp3')
    txt_path = os.path.join(BATCH_DIR, tag + '.txt')
    if not os.path.exists(mp3_path):
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(sanitize_tts(item[1], item[2]) + '\n')
        run_speech(txt_path, mp3_path, tag, 1)
        stats['speech_calls'] += 1
        stats['items_recorded'] += 1
    pcm = decode_pcm(mp3_path)
    db, win, hop, n = envelope(pcm)
    active = np.where(db > -45)[0]
    if len(active) == 0:
        raise RuntimeError('solo %s: no speech detected' % tag)
    a = max(0.0, float(active[0] * hop / SR) - 0.02)
    b = min(len(pcm) / SR, float(active[-1] * hop / SR + win / SR) + 0.03)
    clip, info = make_clip(pcm, a, b)
    write_wav(wav, clip)
    entry = dict(info)
    entry.update({'pack': pack, 'batch': tag, 'thr': -45, 'mergeGap': None, 'solo': True,
                  'text': item[1], 'warnings': []})
    manifest[k] = entry
    for al in item[3]:
        manifest[al] = dict(entry, aliasOf=k)
    with open(os.path.join(META_DIR, tag + '.json'), 'w', encoding='utf-8') as f:
        json.dump({'pack': pack, 'tag': tag, 'keys': [k], 'solo': True, 'spans': [[round(a, 3), round(b, 3)]],
                   'mp3_seconds': round(len(pcm) / SR, 3)}, f, ensure_ascii=False, indent=1)
    print('  %s solo ok: %s (%.2fs)' % (tag, k, len(clip) / SR))


def process_group(pack, items, tag, manifest, stats):
    """items: [(key, text, tts, aliases)] — 한 번의 speech 호출(또는 재귀 분할)."""
    clip_dir = os.path.join(CLIPS_DIR, pack)
    os.makedirs(clip_dir, exist_ok=True)
    os.makedirs(BATCH_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    keys = [it[0] for it in items]
    clip_paths = [os.path.join(clip_dir, clip_slug(k) + '.wav') for k in keys]
    all_cached = all(os.path.exists(p) for p in clip_paths)
    if all_cached:
        for it, p in zip(items, clip_paths):
            k = it[0]
            cs = len(read_wav(p)) / SR
            cur = manifest.get(k) or {}
            manifest[k] = dict(cur, pack=pack, clipSec=round(cs, 4), batch=cur.get('batch', tag),
                               text=it[1], warnings=cur.get('warnings', []))
            for al in it[3]:
                manifest[al] = dict(manifest[k], aliasOf=k)
        return

    txt_path = os.path.join(BATCH_DIR, tag + '.txt')
    mp3_path = os.path.join(BATCH_DIR, tag + '.mp3')
    meta_path = os.path.join(META_DIR, tag + '.json')
    if not os.path.exists(mp3_path):
        script = SEP.join(sanitize_tts(it[1], it[2]) for it in items) + '\n'
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(script)
        run_speech(txt_path, mp3_path, tag, len(items))
        stats['speech_calls'] += 1
        stats['items_recorded'] += len(items)

    pcm = decode_pcm(mp3_path)
    blocks, thr, mg, quality = detect_blocks(pcm, len(items))
    bad_ratio = None
    if blocks is not None and len(items) >= 2:
        spans_try = slice_batch(pcm, blocks)
        ok_ratio, bad_ratio = duration_ratio_ok(items, spans_try)
        if not ok_ratio:
            blocks = None
        elif quality < MIN_QUALITY:
            bad_ratio = [('low_separation', round(quality, 2))]
            blocks = None
    if blocks is None:
        if len(items) <= 1:
            solo_clip(pack, items[0], tag, manifest, stats)
            return
        if len(items) <= 4:
            for j, it in enumerate(items):
                solo_clip(pack, it, tag + '-' + str(j), manifest, stats)
            return
        mid = len(items) // 2
        stats['splits'] += 1
        if bad_ratio:
            print('  ! %s: duration ratio suspicious %s → split %d + %d' % (tag, bad_ratio[:4], mid, len(items) - mid))
        else:
            print('  ! %s: detected != %d blocks → split %d + %d' % (tag, len(items), mid, len(items) - mid))
        process_group(pack, items[:mid], tag + 'a', manifest, stats)
        process_group(pack, items[mid:], tag + 'b', manifest, stats)
        return

    spans = slice_batch(pcm, blocks)
    for it, (a, b) in zip(items, spans):
        k = it[0]
        clip, info = make_clip(pcm, a, b)
        warnings = []
        if info['clipSec'] < CLIP_MIN[pack]:
            warnings.append('clip_short')
        if info['clipSec'] > CLIP_MAX[pack]:
            warnings.append('clip_long')
        write_wav(os.path.join(clip_dir, clip_slug(k) + '.wav'), clip)
        entry = dict(info)
        entry.update({'pack': pack, 'batch': tag, 'thr': thr, 'mergeGap': mg, 'solo': False,
                      'text': it[1], 'warnings': warnings})
        manifest[k] = entry
        for al in it[3]:
            manifest[al] = dict(entry, aliasOf=k)
        if warnings:
            print('  ! %s %s: %s (clip %.3fs, speech %.3fs)' % (tag, k, ','.join(warnings), info['clipSec'], info['speechSec']))
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump({'pack': pack, 'tag': tag, 'keys': keys, 'thr': thr, 'mergeGap': mg, 'quality': round(quality, 3),
                   'spans': spans, 'mp3_seconds': round(len(pcm) / SR, 3)}, f, ensure_ascii=False, indent=1)
    print('  %s ok: %d items (thr %sdB, split %ss, quality %.2f, %.2fs)' % (
        tag, len(items), thr, mg, quality, len(pcm) / SR))


# ---------------------------------------------------------------------------
# 스프라이트 패킹
# ---------------------------------------------------------------------------
def pack_sprite(pack, items, manifest):
    clip_dir = os.path.join(CLIPS_DIR, pack)
    cursor = 0
    gap_n = int(round(GAP_SEC * SR))
    chunks = []
    map_ = {}
    lengths = []
    missing = []
    for it in items:
        k = it[0]
        p = os.path.join(clip_dir, clip_slug(k) + '.wav')
        if not os.path.exists(p):
            missing.append(k)
            continue
    if missing:
        print('  [%s] missing clips: %d (first 5: %s) → 패킹 생략' % (pack, len(missing), missing[:5]))
        return None

    for it in items:
        k = it[0]
        clip = read_wav(os.path.join(clip_dir, clip_slug(k) + '.wav'))
        start = cursor / SR
        end = (cursor + len(clip)) / SR
        map_[k] = [round(start, 3), round(end, 3)]
        for al in it[3]:
            map_[al] = map_[k]
        lengths.append(len(clip) / SR)
        chunks.append(clip)
        if it is not items[-1]:
            chunks.append(np.zeros(gap_n))
        cursor = int(round(end * SR)) + gap_n

    pcm = np.concatenate(chunks)
    dur_in = len(pcm) / SR
    out_mp3 = os.path.join(AUDIO_DIR, 'ko-story-%s.mp3' % pack)
    encode_mp3(pcm, out_mp3)
    b64 = base64.b64encode(open(out_mp3, 'rb').read()).decode('ascii')
    obj = {'pack': pack, 'voice': VOICE, 'count': len(items), 'gap': GAP_SEC, 'sr': SR,
           'kbps': int(BITRATE.rstrip('k')), 'headPad': HEAD_PAD_SEC, 'tailPad': TAIL_PAD_SEC,
           'duration': round(dur_in, 3), 'map': map_, 'b64': b64}
    js = ('/* v10 한국어 동화 구연 음성 — %s 팩 %d클립 — tools/build_ko_story_audio.py 생성\n'
          '   %s · MP3 %dKHz mono %sbps · head %dms/tail %dms · gap %.2fs · 지연 로딩(Blob URL) */\n'
          'window.CWQ_KO_AUDIO = window.CWQ_KO_AUDIO || {};\n'
          'window.CWQ_KO_AUDIO.v10 = window.CWQ_KO_AUDIO.v10 || {};\n'
          'window.CWQ_KO_AUDIO.v10.%s = %s;\n') % (
        pack, len(items), VOICE, SR // 1000, BITRATE, round(HEAD_PAD_SEC * 1000),
        round(TAIL_PAD_SEC * 1000), GAP_SEC, pack,
        json.dumps(obj, ensure_ascii=False, separators=(',', ':')))
    js_path = os.path.join(APP, JS_NAME[pack])
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js)

    # 검증: 디코드한 스프라이트에서 클립/갭 에너지 확인 · 실길이 >= 마지막 end
    dec = decode_pcm(out_mp3)
    real_dur = len(dec) / SR
    last_end = max(v[1] for v in map_.values())
    bad = []
    for k, (s, e) in map_.items():
        seg = dec[int(round(s * SR)):int(round(e * SR))]
        r = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0.0
        if r < 0.01:
            bad.append((k, 'silent', round(r, 4)))
    gap_rms = []
    keys = [it[0] for it in items]
    for i in range(len(keys) - 1):
        e = map_[keys[i]][1]
        s = map_[keys[i + 1]][0]
        mid_a, mid_b = e + 0.05, s - 0.05
        if mid_b > mid_a:
            seg = dec[int(mid_a * SR):int(mid_b * SR)]
            gap_rms.append(float(np.sqrt((seg ** 2).mean())))
    return {
        'pack': pack, 'count': len(items), 'map_keys': len(map_),
        'mp3_bytes': os.path.getsize(out_mp3), 'js_bytes': os.path.getsize(js_path),
        'duration': round(dur_in, 3), 'decoded_duration': round(real_dur, 3),
        'last_end': last_end, 'len_ok': real_dur >= last_end, 'bad_clips': bad,
        'gap_rms_max': round(max(gap_rms), 6) if gap_rms else None,
        'clip_secs': {'min': round(min(lengths), 3), 'median': round(float(np.median(lengths)), 3),
                      'max': round(max(lengths), 3)},
    }


# ---------------------------------------------------------------------------
def load_manifest():
    if os.path.exists(MANIFEST):
        try:
            raw = json.load(open(MANIFEST, encoding='utf-8'))
            return raw if isinstance(raw, dict) else {}
        except Exception:
            pass
    return {}


def save_manifest(m):
    os.makedirs(AUDIO_DIR, exist_ok=True)
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(m, f, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plan', action='store_true', help='항목 수·글자 수만 출력')
    ap.add_argument('--pack', default=None, choices=list(PACKS))
    ap.add_argument('--batch', type=int, default=None, help='배치 항목 수(기본: play 30 · dict 100 · extra 40)')
    ap.add_argument('--limit', type=int, default=None, help='앞에서 N항목만(부분 빌드)')
    ap.add_argument('--spell-limit', type=int, default=None, help='extra 팩에 넣을 맞춤법 문장 듣기 개수(난이도×유형 고루)')
    ap.add_argument('--pack-only', action='store_true', help='녹음 없이 캐시된 클립으로 패킹만')
    ap.add_argument('--only', default=None, help='한 배치만: 예 play-00')
    ap.add_argument('--max-batches', type=int, default=None, help='이번 실행에서 녹음할 배치 수 상한')
    args = ap.parse_args()

    os.makedirs(BATCH_DIR, exist_ok=True)
    os.makedirs(CLIPS_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)

    if args.plan:
        for pack in PACKS:
            lim = args.limit if pack == 'extra' else None
            sl = args.spell_limit if pack == 'extra' else None
            its = build_items(pack, lim, sl)
            chars = sum(len(sanitize_tts(it[1], it[2])) for it in its)
            print('%-6s items=%4d  chars=%6d  aliases=%3d  js=%s' % (
                pack, len(its), chars, sum(len(it[3]) for it in its), JS_NAME[pack]))
        return 0

    if not args.pack:
        print('--pack 을 지정하세요 (play/dict/extra)')
        return 2

    pack = args.pack
    lim = args.limit if pack == 'extra' else None
    sl = args.spell_limit if pack == 'extra' else None
    items = build_items(pack, lim, sl)
    batch = args.batch or DEFAULT_BATCH[pack]
    manifest_all = load_manifest()
    man = {k: v for k, v in manifest_all.items() if v.get('pack') == pack or v.get('aliasOf')}
    stats = {'speech_calls': 0, 'items_recorded': 0, 'splits': 0}

    groups = []
    for bi in range(0, len(items), batch):
        tag = '%s-%02d' % (pack, bi // batch)
        groups.append((tag, items[bi:bi + batch]))

    if not args.pack_only:
        done_this_run = 0
        try:
            for tag, grp in groups:
                if args.only and tag != args.only:
                    continue
                if args.max_batches is not None and done_this_run >= args.max_batches:
                    print('max-batches 도달 — 다음 실행에서 이어 갑니다.')
                    break
                print('batch %s (%d items)' % (tag, len(grp)))
                before = stats['speech_calls']
                process_group(pack, grp, tag, man, stats)
                if stats['speech_calls'] > before:
                    done_this_run += 1
        except EnergyExhausted as e:
            print('\n!! energy_exhausted — 신규 생성을 즉시 중단합니다: %s' % e)
            manifest_all.update(man)
            save_manifest(manifest_all)
            report = pack_sprite(pack, items, man)
            if report:
                manifest_all.setdefault('packs', {})[pack] = report
                save_manifest(manifest_all)
                print('packed partial %s: %d clips' % (pack, report['count']))
            return 42

    if args.only:
        manifest_all.update(man)
        save_manifest(manifest_all)
        print('only %s done; speech_calls=%d' % (args.only, stats['speech_calls']))
        return 0

    manifest_all.update(man)
    report = pack_sprite(pack, items, man)
    if report:
        manifest_all.setdefault('packs', {})[pack] = report
        save_manifest(manifest_all)
        print('packed %s: %d clips · map %d keys · mp3 %d B · js %d B · %.2fs · clips min/med/max %s/%s/%s · len_ok %s · bad %d · gap_rms_max %s' % (
            pack, report['count'], report['map_keys'], report['mp3_bytes'], report['js_bytes'],
            report['duration'], report['clip_secs']['min'], report['clip_secs']['median'],
            report['clip_secs']['max'], report['len_ok'], len(report['bad_clips']), report['gap_rms_max']))
    else:
        save_manifest(manifest_all)
        print('pack %s: 아직 클립이 모자랍니다(패킹 보류).' % pack)
    print('done: speech_calls=%d items_recorded=%d splits=%d' % (stats['speech_calls'], stats['items_recorded'], stats['splits']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
