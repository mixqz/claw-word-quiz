# -*- coding: utf-8 -*-
"""Phase B-2: E0 · E2 · E3 오디오 스프라이트 빌더 (스테이지별 MP3 1개).

- speech(Aoede) → ffmpeg silencedetect(-45dB / 0.15s, 0.30s 미만 내부 쉼은 합침) → 클립별 앞뒤 여백·8ms 페이드·피크 -3dBFS 정규화
- 22.05kHz 모노 MP3 32kbps (E1 48kbps보다 더 작게 — 4스테이지 합쳐도 가볍게)
- 배치별 원본은 downloads/en-sprite-<stage>-<batch>-raw.mp3 에 캐시한다(이미 있으면 speech 다시 호출 안 함).

실행: python3 mini-apps/clay-word-quiz-tools/build_en_sprite_b2.py [E0|E2|E3|all]
출력: mini-apps/clay-word-quiz/en-sprite-<stage>.mp3
      mini-apps/clay-word-quiz-tools/en_sprite_<stage>_index.json
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b2_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
DL = os.path.join(ROOT, 'downloads')

SR = 22050
LEAD = 0.12
GAP = 0.40
TAIL = 0.25
PRE_PAD = 0.05
POST_PAD = 0.08
SIL_DB = -45
SIL_D = 0.15
SIL_MERGE = 0.30
BITRATE = '32k'


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode('utf-8', 'replace'))
        raise SystemExit('command failed: ' + ' '.join(cmd))
    return p


def speech_call(name, items):
    """items: [(key, spoken_text)]. returns raw mp3 path or None (energy_exhausted 등)."""
    raw = os.path.join(DL, 'en-sprite-%s-raw.mp3' % name)
    script = os.path.join(TOOLS, 'en_sprite_%s_script.txt' % name)
    if os.path.exists(raw) and os.path.getsize(raw) > 2000:
        return raw
    text = ' <short pause> '.join(t + '.' for _k, t in items) + '.'
    open(script, 'w', encoding='utf-8').write(text + '\n')
    p = subprocess.run(['speech', '--file', script, '--voice', 'Aoede', '--out', raw],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=240)
    if p.returncode != 0 or not os.path.exists(raw):
        print('SPEECH FAILED %s :: %s' % (name, (p.stdout or '').strip()[:300]))
        return None
    return raw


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


def stage_plan(stage):
    """반환: (batches, mapping). batches: [(name, [(key, spoken_text)])]
    mapping: {'words': [(key, batchName)], 'extras': ..., 'phonemes': ..., 'sentences': ...}"""
    if stage == 'E0':
        items = [(x['letter'], x['cue']) for x in C.E0_LETTERS]
        return ([('e0a', items)],
                {'phonemes': [(x['letter'], 'e0a') for x in C.E0_LETTERS]})
    if stage == 'E2':
        words = list(C.E2_WORDS.keys())
        extras = list(C.E2_EXTRAS.keys())
        cues = [(x['letter'], x['cue']) for x in C.E2_PHONEMES]
        sents = [(s['id'], s['text']) for s in C.E2_SENTENCES]
        batches = [
            ('e2a', [(w, w) for w in words[:30]]),
            ('e2b', [(w, w) for w in words[30:]]),
            ('e2c', [(w, w) for w in extras]),
            ('e2d', cues + sents),
        ]
        mapping = {
            'words': [(w, 'e2a' if i < 30 else 'e2b') for i, w in enumerate(words)],
            'extras': [(w, 'e2c') for w in extras],
            'phonemes': [(k, 'e2d') for k, _ in cues],
            'sentences': [(k, 'e2d') for k, _ in sents],
        }
        return batches, mapping
    if stage == 'E3':
        words = list(C.E3_WORDS.keys())
        cues = [(x['letter'], x['cue']) for x in C.E3_PHONEMES]
        sents = [(s['id'], s['text']) for s in C.E3_SENTENCES]
        batches = [
            ('e3a', [(w, w) for w in words[:30]]),
            ('e3b', [(w, w) for w in words[30:]]),
            ('e3c', cues + sents),
        ]
        mapping = {
            'words': [(w, 'e3a' if i < 30 else 'e3b') for i, w in enumerate(words)],
            'phonemes': [(k, 'e3c') for k, _ in cues],
            'sentences': [(k, 'e3c') for k, _ in sents],
        }
        return batches, mapping
    raise SystemExit('unknown stage ' + stage)


def build(stage):
    batches, mapping = stage_plan(stage)
    stage_l = stage.lower()
    raw_of = {}
    items_of = {}
    for name, items in batches:
        raw = speech_call(name, items)
        if raw is None:
            return None   # 외부 서비스 실패(크레딧 소진 등) — 호출부가 멈춘다
        raw_of[name] = raw
        items_of[name] = items

    # 배치별 클립 조각
    clips_by_batch = {}
    dur_by_batch = {}
    for name, items in batches:
        regions, dur = detect_regions(raw_of[name], len(items))
        pcm = decode_pcm(raw_of[name])
        dur_by_batch[name] = dur
        segs = []
        for (key, text), (s, e) in zip(items, regions):
            is_sent = key in {x['id'] for x in (C.E2_SENTENCES if stage == 'E2' else C.E3_SENTENCES if stage == 'E3' else [])}
            pre, post = (0.06, 0.10) if is_sent else (PRE_PAD, POST_PAD)
            segs.append((key, make_clip(pcm, s, e, pre, post), s, e, text))
        clips_by_batch[name] = segs
        print('  batch %s: %.2fs, %d clips' % (name, dur, len(segs)))

    # 순서: words → extras → phonemes → sentences
    order_sections = ['words', 'extras', 'phonemes', 'sentences']
    clip_list = []
    for sec in order_sections:
        if sec not in mapping:
            continue
        for key, bname in mapping[sec]:
            seg = None
            for (k, sg, s, e, text) in clips_by_batch[bname]:
                if k == key:
                    seg = (sg, s, e)
                    break
            if seg is None:
                raise SystemExit('clip not found %s %s' % (sec, key))
            clip_list.append((sec, key, seg[0], seg[1], seg[2]))

    out = np.zeros(int(round(LEAD * SR)))
    idx = {s: {} for s in order_sections}
    for i, (sec, key, seg, ss, se) in enumerate(clip_list):
        start = len(out) / SR
        out = np.concatenate([out, seg])
        end = len(out) / SR
        idx[sec][key] = {'start': round(start, 3), 'end': round(end, 3), 'dur': round(end - start, 3),
                         'speechStart': round(ss, 3), 'speechEnd': round(se, 3)}
        if i < len(clip_list) - 1:
            out = np.concatenate([out, np.zeros(int(round(GAP * SR)))])
    out = np.concatenate([out, np.zeros(int(round(TAIL * SR)))])
    total = len(out) / SR

    tmp_wav = os.path.join(DL, 'en-sprite-%s.wav' % stage_l)
    out_mp3 = os.path.join(APP, 'en-sprite-%s.mp3' % stage_l)
    out_json = os.path.join(TOOLS, 'en_sprite_%s_index.json' % stage_l)
    with wave.open(tmp_wav, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(np.clip(out * 32767.0, -32768, 32767).astype('<i2').tobytes())
    run(['ffmpeg', '-y', '-v', 'error', '-i', tmp_wav, '-codec:a', 'libmp3lame',
         '-b:a', BITRATE, '-ar', str(SR), '-ac', '1', '-id3v2_version', '0', out_mp3])

    meta = {
        'file': 'en-sprite-%s.mp3' % stage_l,
        'stage': stage,
        'voice': 'Aoede',
        'sampleRate': SR,
        'channels': 1,
        'bitrateKbps': int(BITRATE.replace('k', '')),
        'duration': round(total, 3),
        'gap': GAP,
        'lead': LEAD,
        'tail': TAIL,
    }
    for s in order_sections:
        if s in mapping:
            meta[s] = idx[s]
            meta.setdefault('order', {})[s] = [k for k, _ in mapping[s]]
    json.dump(meta, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote %s  %d bytes  %.3fs  (%d clips)' % (out_mp3, os.path.getsize(out_mp3), total, len(clip_list)))
    return meta


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    stages = ['E0', 'E2', 'E3'] if arg == 'all' else [arg]
    for st in stages:
        print('== stage', st)
        m = build(st)
        if m is None:
            print('STOP: speech failed for %s — completed earlier stages kept.' % st)
            break


if __name__ == '__main__':
    main()
