# -*- coding: utf-8 -*-
"""Phase B-1: E1 전체 오디오 스프라이트 빌더 (단일 en-sprite-e1.mp3).

원본 3개(speech 호출 3회분 — B-0 1회 + B-1 2회, 모두 Aoede):
  downloads/en-sprite-e1-raw.mp3   — B-0 기존 19단어
  downloads/en-sprite-e1b-raw.mp3  — B-1 신규 11단어 + 음소 cue 단어 8개
  downloads/en-sprite-e1c-raw.mp3  — B-1 디코더블 문장 5개

ffmpeg silencedetect 로 말소리 구간을 찾아(0.15s 미만·0.30s 미만 내부 쉼은 합침)
클립마다 앞뒤 여백·8ms 페이드·피크 -3dBFS 정규화를 붙여 22.05kHz 모노 MP3 48kbps
스프라이트 하나로 잇는다. 클립마다 정확한 start/end(초)를 JSON 으로 남긴다.

실행: python3 mini-apps/clay-word-quiz-tools/build_en_sprite_e1_full.py
출력: mini-apps/clay-word-quiz/en-sprite-e1.mp3
      mini-apps/clay-word-quiz-tools/en_sprite_e1_index.json
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
RAW_OLD = os.path.join(ROOT, 'downloads', 'en-sprite-e1-raw.mp3')
RAW_B = os.path.join(ROOT, 'downloads', 'en-sprite-e1b-raw.mp3')
RAW_C = os.path.join(ROOT, 'downloads', 'en-sprite-e1c-raw.mp3')
TMP_WAV = os.path.join(ROOT, 'downloads', 'en-sprite-e1-full.wav')
OUT_MP3 = os.path.join(APP, 'en-sprite-e1.mp3')
OUT_JSON = os.path.join(TOOLS, 'en_sprite_e1_index.json')

OLD_WORDS = ['cat', 'cot', 'cap', 'cop', 'hat', 'hot', 'bag', 'bug', 'pin', 'pen',
             'sit', 'set', 'big', 'bed', 'bad', 'cup', 'dog', 'dig', 'pig']
NEW_WORDS = ['mat', 'map', 'pan', 'pot', 'mop', 'top', 'box', 'fox', 'log', 'van', 'fan']
# 음소(첫소리) cue 단어 8개 — a→apple, i→igloo, o→octopus, c→cat, t→top, p→pig, m→map, s→sit
PHONEME_CUES = ['apple', 'igloo', 'octopus', 'cat', 'top', 'pig', 'map', 'sit']
PHONEME_KEYS = ['a', 'i', 'o', 'c', 't', 'p', 'm', 's']
SENTENCES = ['The cat is on the mat.', 'The pig is in the box.', 'The pot is hot.',
             'The cop has a cap.', 'The van is big.']
SENT_KEYS = ['s1', 's2', 's3', 's4', 's5']

SR = 22050
LEAD = 0.12
GAP = 0.40
TAIL = 0.25
PRE_PAD = 0.05
POST_PAD = 0.08
SIL_DB = -45
SIL_D = 0.15
SIL_MERGE = 0.30   # 이보다 짧은 무음은 단어 안의 쉼으로 보고 합친다
BITRATE = '48k'


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode('utf-8', 'replace'))
        raise SystemExit('command failed: ' + ' '.join(cmd))
    return p


def detect_regions(raw_path, expected):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', raw_path,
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
                sil.append((cur, float(ev.group(2)) - cur))
            cur = None
    # 0.30s 이상의 무음만 클립 경계로 본다
    regions = []
    cur = 0.0
    for s, d in sil:
        if d < SIL_MERGE:
            continue
        if s - cur > 0.05:
            regions.append((cur, s))
        cur = s + d
    if dur - cur > 0.05:
        regions.append((cur, dur))
    if len(regions) != expected:
        raise SystemExit('%s: expected %d regions, got %d: %s' % (raw_path, expected, len(regions), regions))
    return regions, dur


def decode_pcm(raw_path):
    p = run(['ffmpeg', '-v', 'error', '-i', raw_path, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'])
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


def make_clip(pcm, s, e, pre, post, fade=0.008, peak_db=-3.0):
    a = s - pre
    b = min(len(pcm) / SR, e + post)
    if a < 0:
        seg = np.concatenate([np.zeros(int(round(-a * SR))), pcm[0:int(round(b * SR))].copy()])
    else:
        seg = pcm[int(round(a * SR)):int(round(b * SR))].copy()
    n = int(fade * SR)
    if len(seg) > 2 * n:
        seg[:n] *= np.linspace(0.0, 1.0, n)
        seg[-n:] *= np.linspace(1.0, 0.0, n)
    pk = np.max(np.abs(seg)) or 1.0
    seg *= (10 ** (peak_db / 20.0)) / pk
    return seg


def main():
    reg_old, dur_old = detect_regions(RAW_OLD, len(OLD_WORDS))
    reg_b, dur_b = detect_regions(RAW_B, len(NEW_WORDS) + len(PHONEME_CUES))
    reg_c, dur_c = detect_regions(RAW_C, len(SENTENCES))
    print('raw durations: old %.3fs (%d), b %.3fs (%d), c %.3fs (%d)' % (
        dur_old, len(reg_old), dur_b, len(reg_b), dur_c, len(reg_c)))

    pcm_old = decode_pcm(RAW_OLD)
    pcm_b = decode_pcm(RAW_B)
    pcm_c = decode_pcm(RAW_C)

    clips = []   # (section, key, seg, speechStart, speechEnd)
    for w, (s, e) in zip(OLD_WORDS, reg_old):
        clips.append(('words', w, make_clip(pcm_old, s, e, PRE_PAD, POST_PAD), s, e))
    for w, (s, e) in zip(NEW_WORDS, reg_b[:len(NEW_WORDS)]):
        clips.append(('words', w, make_clip(pcm_b, s, e, PRE_PAD, POST_PAD), s, e))
    for k, (s, e) in zip(PHONEME_KEYS, reg_b[len(NEW_WORDS):]):
        clips.append(('phonemes', k, make_clip(pcm_b, s, e, PRE_PAD, POST_PAD), s, e))
    for k, (s, e) in zip(SENT_KEYS, reg_c):
        clips.append(('sentences', k, make_clip(pcm_c, s, e, 0.06, 0.10), s, e))

    out = np.zeros(int(round(LEAD * SR)))
    idx = {'words': {}, 'phonemes': {}, 'sentences': {}}
    for i, (sec, key, seg, ss, se) in enumerate(clips):
        start = len(out) / SR
        out = np.concatenate([out, seg])
        end = len(out) / SR
        idx[sec][key] = {
            'start': round(start, 3), 'end': round(end, 3),
            'dur': round(end - start, 3),
            'speechStart': round(ss, 3), 'speechEnd': round(se, 3),
        }
        if i < len(clips) - 1:
            out = np.concatenate([out, np.zeros(int(round(GAP * SR)))])
    out = np.concatenate([out, np.zeros(int(round(TAIL * SR)))])
    total = len(out) / SR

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
        'words': idx['words'],
        'phonemes': idx['phonemes'],
        'sentences': idx['sentences'],
        'order': {'words': OLD_WORDS + NEW_WORDS, 'phonemes': PHONEME_KEYS, 'sentences': SENT_KEYS},
    }
    json.dump(meta, open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote %s  %d bytes  %.3fs  (%d clips: %d words + %d phoneme cues + %d sentences)' % (
        OUT_MP3, os.path.getsize(OUT_MP3), total, len(clips),
        len(idx['words']), len(idx['phonemes']), len(idx['sentences'])))
    for sec in ('words', 'phonemes', 'sentences'):
        for k, v in idx[sec].items():
            print('  %-6s %-8s %7.3f – %7.3f  (%.3fs)' % (sec[:-1], k, v['start'], v['end'], v['dur']))


if __name__ == '__main__':
    main()
