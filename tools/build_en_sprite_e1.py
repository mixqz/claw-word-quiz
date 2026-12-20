# -*- coding: utf-8 -*-
"""Phase B-0: en-sprite-e1.mp3 스프라이트 빌더.

한 번의 speech 호출로 만든 원본(downloads/en-sprite-e1-raw.mp3, Aoede, 19단어)을
ffmpeg silencedetect 로 단어 경계를 찾고, 단어마다 앞뒤 여백을 붙여 22.05kHz 모노
MP3 48kbps 하나로 이어 붙인다. 각 단어의 정확한 start/end(초)를 JSON 으로 남긴다.

실행: python3 mini-apps/clay-word-quiz-tools/build_en_sprite_e1.py
입력: downloads/en-sprite-e1-raw.mp3
출력: mini-apps/clay-word-quiz/en-sprite-e1.mp3
      mini-apps/clay-word-quiz-tools/en_sprite_e1_index.json
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
RAW = os.path.join(ROOT, 'downloads', 'en-sprite-e1-raw.mp3')
TMP_WAV = os.path.join(ROOT, 'downloads', 'en-sprite-e1-sprite.wav')
OUT_MP3 = os.path.join(APP, 'en-sprite-e1.mp3')
OUT_JSON = os.path.join(TOOLS, 'en_sprite_e1_index.json')

WORDS = ['cat', 'cot', 'cap', 'cop', 'hat', 'hot', 'bag', 'bug', 'pin', 'pen',
         'sit', 'set', 'big', 'bed', 'bad', 'cup', 'dog', 'dig', 'pig']

SR = 22050
LEAD = 0.12     # 파일 맨 앞 무음
GAP = 0.40      # 단어 사이 무음
TAIL = 0.25     # 파일 맨 뒤 무음
PRE_PAD = 0.05  # 단어 시작 앞 여백
POST_PAD = 0.08 # 단어 끝 뒤 여백
SIL_DB = -45
SIL_D = 0.15
BITRATE = '48k'


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode('utf-8', 'replace'))
        raise SystemExit('command failed: ' + ' '.join(cmd))
    return p


def detect_regions(raw_path):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', raw_path,
                        '-af', 'silencedetect=noise=%ddB:d=%s' % (SIL_DB, SIL_D),
                        '-f', 'null', '-'],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    log = p.stderr.decode('utf-8', 'replace')
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', log).group(3)) + \
        60 * float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', log).group(2)) + \
        3600 * float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', log).group(1))
    events = []
    for m in re.finditer(r'silence_(start|end): ([\d.]+)', log):
        events.append((m.group(1), float(m.group(2))))
    # 말소리 구간 = silence_end ~ 다음 silence_start (파일 처음/끝 포함)
    regions = []
    cur_start = 0.0
    for kind, t in events:
        if kind == 'start':
            if t - cur_start > 0.05:
                regions.append((cur_start, t))
            cur_start = None
        else:
            if cur_start is None:
                cur_start = t
    if cur_start is not None and dur - cur_start > 0.05:
        regions.append((cur_start, dur))
    return regions, dur


def main():
    regions, raw_dur = detect_regions(RAW)
    print('raw duration %.3fs, speech regions detected: %d' % (raw_dur, len(regions)))
    assert len(regions) == len(WORDS), ('expected %d word regions, got %d: %s' % (len(WORDS), len(regions), regions))
    # 원본을 22.05kHz 모노 s16le PCM 으로 디코드
    p = run(['ffmpeg', '-v', 'error', '-i', RAW, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'])
    pcm = np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0

    clips = []
    for i, (w, (s, e)) in enumerate(zip(WORDS, regions)):
        a = s - PRE_PAD
        b = min(len(pcm) / SR, e + POST_PAD)
        # 첫 단어(cat)는 원본이 0초에서 바로 시작하므로 앞 여백을 0으로 채워 넣는다
        # (모든 클립이 speech onset 앞에 50ms 여백을 갖게 → 시작 탐색이 조금 늦어도 첫소리가 안 잘린다)
        if a < 0:
            seg = np.concatenate([np.zeros(int(round(-a * SR))), pcm[0:int(round(b * SR))].copy()])
        else:
            seg = pcm[int(round(a * SR)):int(round(b * SR))].copy()
        # 양끝 8ms 페이드(클릭 방지)
        n = int(0.008 * SR)
        if len(seg) > 2 * n:
            seg[:n] *= np.linspace(0.0, 1.0, n)
            seg[-n:] *= np.linspace(1.0, 0.0, n)
        # 각 클립 피크 -3dBFS 로 맞춤(단어마다 크기 균일)
        peak = np.max(np.abs(seg)) or 1.0
        seg *= (10 ** (-3.0 / 20.0)) / peak
        clips.append(seg)

    out = np.zeros(int(round(LEAD * SR)))
    index = {}
    cursor = len(out) / SR
    for i, (w, seg) in enumerate(zip(WORDS, clips)):
        start = cursor
        out = np.concatenate([out, seg])
        end = len(out) / SR
        index[w] = {'start': round(start, 3), 'end': round(end, 3),
                    'dur': round(end - start, 3),
                    'speechStart': round(regions[i][0], 3), 'speechEnd': round(regions[i][1], 3)}
        if i < len(clips) - 1:
            out = np.concatenate([out, np.zeros(int(round(GAP * SR)))])
            cursor = len(out) / SR
    out = np.concatenate([out, np.zeros(int(round(TAIL * SR)))])
    total = len(out) / SR

    # 16-bit WAV 로 저장 후 ffmpeg 로 MP3 인코딩
    import wave
    with wave.open(TMP_WAV, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(np.clip(out * 32767.0, -32768, 32767).astype('<i2').tobytes())
    run(['ffmpeg', '-y', '-v', 'error', '-i', TMP_WAV, '-codec:a', 'libmp3lame',
         '-b:a', BITRATE, '-ar', str(SR), '-ac', '1', '-id3v2_version', '0', OUT_MP3])

    meta = {
        'file': 'en-sprite-e1.mp3',
        'voice': 'Aoede',
        'sampleRate': SR,
        'channels': 1,
        'bitrateKbps': int(BITRATE.replace('k', '')),
        'duration': round(total, 3),
        'gap': GAP,
        'lead': LEAD,
        'tail': TAIL,
        'words': index,
        'order': WORDS,
    }
    json.dump(meta, open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    size = os.path.getsize(OUT_MP3)
    print('wrote %s  %d bytes  %.3fs' % (OUT_MP3, size, total))
    for w in WORDS:
        print('  %-4s %6.3f – %6.3f  (%.3fs)' % (w, index[w]['start'], index[w]['end'], index[w]['dur']))


if __name__ == '__main__':
    main()
