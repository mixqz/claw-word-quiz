# -*- coding: utf-8 -*-
"""Phase C-1: 국어 받아쓰기·읽기 음성 스프라이트 빌더.

- speech(ko-kr-assistant-3) 로 6개 배치(25단어 + 6~7지문 = 31~32항목)를 만든다. (캐시: downloads/ko-sprite-c1-b<k>-raw.mp3)
- ffmpeg atempo 1.18 로 속도를 살짝 올린 뒤(아이 읽기 모델로 자연스러운 속도), silencedetect(-45dB / 0.15s, 0.50s 이상 쉼만 경계)로 클립을 나눈다.
- 결과: ko-sprite-dict.mp3 (150단어) · ko-sprite-read.mp3 (지문 40편) — 22.05kHz 모노 32kbps
- 인덱스: mini-apps/clay-word-quiz/ko-dict-audio.js (window.CWQ_KO_AUDIO)

실행:
  python3 mini-apps/clay-word-quiz-tools/build_ko_sprite_c1.py --plan
  python3 mini-apps/clay-word-quiz-tools/build_ko_sprite_c1.py --prefetch [b1 b2 ...]
  python3 mini-apps/clay-word-quiz-tools/build_ko_sprite_c1.py
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c1_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
DL = os.path.join(ROOT, 'downloads')
RAW_DIR = os.path.join(DL, 'ko-sprite-c1')
VOICE = 'ko-kr-assistant-3'
TEMPO = 1.18

SR = 22050
LEAD = 0.10
TAIL = 0.20
GAP_DICT = 0.18
GAP_READ = 0.24
PRE_W, POST_W = 0.05, 0.08
PRE_R, POST_R = 0.06, 0.12
FADE = 0.008
PEAK_DB = -3.0
SIL_DB = -45
SIL_D = 0.15
SIL_MERGE = 0.50
BITRATE = '32k'


def load_words():
    p = os.path.join(APP, 'docs', 'words-v40.json')
    ws = json.load(open(p, encoding='utf-8'))
    return {w['id']: w for w in ws}


def batch_plan():
    """[(batch_name, [('word', id, text), ('read', pid, text), ...])] — 6배치."""
    words = load_words()
    ids = list(C.AUDIO_WORD_IDS)
    assert len(ids) == 150
    pcounts = [7, 7, 7, 7, 6, 6]
    assert sum(pcounts) == 40
    plan = []
    wi = 0
    pi = 0
    for b in range(6):
        items = []
        for _ in range(25):
            wid = ids[wi]
            wi += 1
            items.append(('word', wid, words[wid]['answer']))
        for _ in range(pcounts[b]):
            p = C.PASSAGES[pi]
            pi += 1
            items.append(('read', p['id'], ' '.join(p['sentences'])))
        plan.append(('b%d' % (b + 1), items))
    assert wi == 150 and pi == 40
    return plan


def batch_script_text(items):
    texts = []
    for kind, key, text in items:
        t = text.strip()
        if not t.endswith(('.', '?', '!')):
            t += '.'
        texts.append(t)
    return ' <short pause> '.join(texts) + '.\n'


def raw_path(name):
    os.makedirs(RAW_DIR, exist_ok=True)
    return os.path.join(RAW_DIR, 'ko-sprite-c1-%s-raw.mp3' % name)


def script_path(name):
    return os.path.join(TOOLS, 'ko_sprite_c1_%s_script.txt' % name)


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode('utf-8', 'replace')[:2000])
        raise SystemExit('command failed: ' + ' '.join(cmd[:6]))
    return p


def ffprobe_dur(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', path],
                       stdout=subprocess.PIPE, text=True)
    return float(p.stdout.strip() or 0)


def make_tempo_wav(raw, out_wav):
    run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', 'atempo=%.4f' % TEMPO,
         '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', out_wav])
    return out_wav


def decode_pcm(path):
    p = run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'])
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


def parse_silences(wav_path):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', wav_path,
                        '-af', 'silencedetect=noise=%ddB:d=%s' % (SIL_DB, SIL_D),
                        '-f', 'null', '-'],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    log = p.stderr.decode('utf-8', 'replace')
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', log)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    sil = []
    cur = None
    for ev in re.finditer(r'silence_(start|end): ([\d.]+)', log):
        if ev.group(1) == 'start':
            cur = float(ev.group(2))
        else:
            if cur is not None:
                sil.append((cur, float(ev.group(2))))
            cur = None
    return sil, dur


def detect_regions(wav_path, items):
    """발화 안에도 0.5~0.7초 쉼이 들어가므로, 글자 수로 예상한 경계에 가장 맞는
    쉼 구간 N-1개를 DP 로 고른다(항목 경계의 긴 <short pause> 를 찾아낸다)."""
    N = len(items)
    sil, dur = parse_silences(wav_path)
    cands = []
    for th in (0.28, 0.22, 0.18, 0.15, 0.12):
        cands = [(s, e) for (s, e) in sil if (e - s) >= th]
        if len(cands) >= N - 1:
            break
    if len(cands) < N - 1:
        raise SystemExit('%s: only %d candidate silences for %d items' % (wav_path, len(cands), N))
    weights = []
    for kind, key, text in items:
        ns = len([c for c in text if c not in ' \t\n'])
        # 실측: 항목 하나의 길이 ≈ 0.75초(고정 쉼·머리) + 0.17초×글자수
        weights.append(0.75 + 0.17 * max(1, ns))
    total_w = sum(weights)
    cum = []
    acc = 0
    for w in weights[:-1]:
        acc += w
        cum.append(dur * acc / total_w)
    INF = float('inf')
    S = len(cands)
    mids = [(s + e) / 2.0 for s, e in cands]
    dp = [[INF] * S for _ in range(N - 1)]
    prev = [[-1] * S for _ in range(N - 1)]
    for j in range(S):
        dp[0][j] = abs(mids[j] - cum[0])
    for i in range(1, N - 1):
        best = INF
        bi = -1
        for j in range(S):
            if j - 1 >= 0:
                if dp[i - 1][j - 1] < best:
                    best = dp[i - 1][j - 1]
                    bi = j - 1
            if bi >= 0:
                dp[i][j] = best + abs(mids[j] - cum[i])
                prev[i][j] = bi
    last = min(range(S), key=lambda j: dp[N - 2][j])
    if dp[N - 2][last] == INF:
        raise SystemExit('%s: no valid boundary alignment' % wav_path)
    cuts = []
    j = last
    for i in range(N - 2, -1, -1):
        cuts.append(cands[j])
        j = prev[i][j]
    cuts.reverse()
    regions = []
    cur = 0.0
    for s, e in cuts:
        if s - cur > 0.03:
            regions.append((cur, s))
        cur = e
    if dur - cur > 0.03:
        regions.append((cur, dur))
    if len(regions) != N:
        raise SystemExit('%s: aligned %d regions for %d items' % (wav_path, len(regions), N))
    # 진단: 경계 오차가 2초를 넘으면 알린다
    errs = [round((cuts[i][0] + cuts[i][1]) / 2.0 - cum[i], 2) for i in range(N - 1)]
    if max(abs(x) for x in errs) > 2.0:
        print('  WARN large boundary error:', errs)
    return regions, dur


def make_clip(pcm, s, e, pre, post):
    a = s - pre
    b = min(len(pcm) / SR, e + post)
    if a < 0:
        seg = np.concatenate([np.zeros(int(round(-a * SR))), pcm[0:int(round(b * SR))].copy()])
    else:
        seg = pcm[int(round(a * SR)):int(round(b * SR))].copy()
    n = int(FADE * SR)
    if len(seg) > 2 * n:
        seg[:n] *= np.linspace(0.0, 1.0, n)
        seg[-n:] *= np.linspace(1.0, 0.0, n)
    pk = np.max(np.abs(seg)) or 1.0
    seg *= (10 ** (PEAK_DB / 20.0)) / pk
    return seg


def write_mp3(pcm, mp3_path):
    tmp_wav = mp3_path + '.tmp.wav'
    with wave.open(tmp_wav, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(np.clip(pcm * 32767.0, -32768, 32767).astype('<i2').tobytes())
    run(['ffmpeg', '-y', '-v', 'error', '-i', tmp_wav, '-codec:a', 'libmp3lame',
         '-b:a', BITRATE, '-ar', str(SR), '-ac', '1', '-id3v2_version', '0', mp3_path])
    os.remove(tmp_wav)


def build():
    plan = batch_plan()
    clips = {}
    tmp_dir = RAW_DIR
    os.makedirs(tmp_dir, exist_ok=True)
    for name, items in plan:
        raw = raw_path(name)
        if not (os.path.exists(raw) and os.path.getsize(raw) > 2000):
            raise SystemExit('raw missing for %s — run --prefetch first (%s)' % (name, raw))
        wav = make_tempo_wav(raw, os.path.join(tmp_dir, 'ko-sprite-c1-%s-tempo.wav' % name))
        regions, dur = detect_regions(wav, items)
        pcm = decode_pcm(wav)
        for (kind, key, text), (s, e) in zip(items, regions):
            pre, post = (PRE_R, POST_R) if kind == 'read' else (PRE_W, POST_W)
            clips[key] = (kind, make_clip(pcm, s, e, pre, post), s, e)
        print('  batch %s: %.2fs -> %d clips' % (name, dur, len(items)))

    # ---- 받아쓰기 단어 스프라이트 ----
    words_idx = {}
    out = np.zeros(int(round(LEAD * SR)))
    for wid in C.AUDIO_WORD_IDS:
        kind, seg, ss, se = clips[wid]
        out = np.concatenate([out, seg, np.zeros(int(round(GAP_DICT * SR)))])
        end = (len(out) - int(round(GAP_DICT * SR))) / SR
        start = end - len(seg) / SR
        words_idx[wid] = {'start': round(start, 3), 'end': round(end, 3), 'dur': round(end - start, 3),
                          'speechStart': round(ss, 3), 'speechEnd': round(se, 3)}
    out = np.concatenate([out, np.zeros(int(round(TAIL * SR)))])
    dict_total = len(out) / SR
    dict_mp3 = os.path.join(APP, 'ko-sprite-dict.mp3')
    write_mp3(out, dict_mp3)
    chk = decode_pcm(dict_mp3)
    if abs(len(chk) / SR - dict_total) > 0.01:
        raise SystemExit('dict sprite length mismatch %.3f vs %.3f' % (len(chk) / SR, dict_total))

    # ---- 읽기 지문 스프라이트 ----
    read_idx = {}
    out = np.zeros(int(round(LEAD * SR)))
    for p in C.PASSAGES:
        kind, seg, ss, se = clips[p['id']]
        out = np.concatenate([out, seg, np.zeros(int(round(GAP_READ * SR)))])
        end = (len(out) - int(round(GAP_READ * SR))) / SR
        start = end - len(seg) / SR
        read_idx[p['id']] = {'start': round(start, 3), 'end': round(end, 3), 'dur': round(end - start, 3),
                             'speechStart': round(ss, 3), 'speechEnd': round(se, 3)}
    out = np.concatenate([out, np.zeros(int(round(TAIL * SR)))])
    read_total = len(out) / SR
    read_mp3 = os.path.join(APP, 'ko-sprite-read.mp3')
    write_mp3(out, read_mp3)
    chk = decode_pcm(read_mp3)
    if abs(len(chk) / SR - read_total) > 0.01:
        raise SystemExit('read sprite length mismatch %.3f vs %.3f' % (len(chk) / SR, read_total))

    data = {
        "version": "c1",
        "voice": VOICE,
        "tempo": TEMPO,
        "sampleRate": SR,
        "bitrate": BITRATE,
        "files": {
            "dict": {"src": "ko-sprite-dict.mp3", "duration": round(dict_total, 3),
                     "bytes": os.path.getsize(dict_mp3), "clips": len(words_idx)},
            "read": {"src": "ko-sprite-read.mp3", "duration": round(read_total, 3),
                     "bytes": os.path.getsize(read_mp3), "clips": len(read_idx)},
        },
        "order": {"words": list(C.AUDIO_WORD_IDS), "read": [p['id'] for p in C.PASSAGES]},
        "words": words_idx,
        "read": read_idx,
    }
    header = ("/* 말랑 낱말 퀴즈 Phase C-1 — 국어 음성 스프라이트 인덱스\n"
              "   ko-sprite-dict.mp3 (받아쓰기 150단어) · ko-sprite-read.mp3 (읽기 지문 40편)\n"
              "   voice=%s · tempo=%s · 22.05kHz 모노 32kbps. <audio id=\"ko-audio\"> 하나로 지연 로딩한다. */\n" % (VOICE, TEMPO))
    idx_out = header + 'window.CWQ_KO_AUDIO = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    io_path = os.path.join(APP, 'ko-dict-audio.js')
    open(io_path, 'w', encoding='utf-8').write(idx_out)
    print('ko-sprite-dict.mp3 %d B %.3fs (%d clips)' % (os.path.getsize(dict_mp3), dict_total, len(words_idx)))
    print('ko-sprite-read.mp3 %d B %.3fs (%d clips)' % (os.path.getsize(read_mp3), read_total, len(read_idx)))
    print('ko-dict-audio.js %d B' % len(idx_out.encode('utf-8')))


def prefetch(which=None):
    plan = batch_plan()
    for name, items in plan:
        if which and name not in which:
            continue
        raw = raw_path(name)
        if os.path.exists(raw) and os.path.getsize(raw) > 2000:
            print('cached', name, os.path.getsize(raw))
            continue
        sp = script_path(name)
        open(sp, 'w', encoding='utf-8').write(batch_script_text(items))
        print('speech', name, len(items), 'items...', flush=True)
        p = subprocess.run(['speech', '--file', sp, '--voice', VOICE, '--out', raw],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=420)
        ok = p.returncode == 0 and os.path.exists(raw) and os.path.getsize(raw) > 2000
        print(('OK   ' if ok else 'FAIL '), name, os.path.getsize(raw) if os.path.exists(raw) else 0,
              (p.stdout or '').strip()[:200])
        if not ok:
            raise SystemExit('speech failed: ' + name)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    if arg == '--plan':
        for name, items in batch_plan():
            print(name, len(items), [k for k, _i, _t in items].count('word'), 'words',
                  sum(1 for k, _i, _t in items if k == 'read'), 'reads')
    elif arg == '--prefetch':
        prefetch(sys.argv[2:] or None)
    elif arg == '--prefetch1':
        prefetch(sys.argv[2:])
    else:
        build()
