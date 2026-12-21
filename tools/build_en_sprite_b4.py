# -*- coding: utf-8 -*-
"""Phase B-4: 기존 스테이지 스프라이트(en-sprite-e1..e6.mp3) 뒤에 신규 단어·문장 클립을 덧붙이는 빌더.

- 기존 스프라이트의 PCM 앞부분은 그대로 두고(기존 339단어·55문장 타임스탬프는 바이트 그대로 유효),
  그 끝(TAIL 무음 뒤)에 GAP 0.40s 씩 띄워 신규 클립을 이어 붙인 뒤 같은 설정으로 다시 인코딩한다.
- speech(Aoede) → ffmpeg silencedetect(-45dB / 0.15s, 0.30s 미만 내부 쉼은 합침)
- 22.05kHz 모노 MP3 (E1 은 기존과 같은 48kbps, E2~E6 은 32kbps)
- 배치별 원본은 downloads/en-sprite-<batch>-raw.mp3 에 캐시한다(이미 있으면 speech 다시 호출 안 함).
- 원본 스프라이트·인덱스는 tools/backup_b4/ 에 한 번만 백업한다.

실행: python3 mini-apps/clay-word-quiz-tools/build_en_sprite_b4.py [E1|E2|E3|E4|E5|E6|all]
      python3 mini-apps/clay-word-quiz-tools/build_en_sprite_b4.py --plan
"""
import json
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b4_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
DL = os.path.join(ROOT, 'downloads')
BACKUP = os.path.join(TOOLS, 'backup_b4')

SR = 22050
LEAD = 0.12
GAP = 0.40
TAIL = 0.25
PRE_PAD = 0.05
POST_PAD = 0.08
SIL_DB = -45
SIL_D = 0.15
SIL_MERGE = 0.30
BITRATE = {'E1': '48k', 'E2': '32k', 'E3': '32k', 'E4': '32k', 'E5': '32k', 'E6': '32k'}


def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode('utf-8', 'replace'))
        raise SystemExit('command failed: ' + ' '.join(cmd))
    return p


def decode_pcm(path):
    p = run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'])
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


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
        # 아주 짧은 잡음 구간(<0.25s)이 끼어들면 버리고 다시 센다
        clean = [r for r in regions if r[1] - r[0] >= 0.25]
        if len(clean) == expected:
            print('  dropped short noise regions: %s' % [tuple(round(x, 2) for x in r) for r in regions if r[1] - r[0] < 0.25])
            regions = clean
    if len(regions) != expected:
        raise SystemExit('%s: expected %d regions, got %d: %s' % (raw_path, expected, len(regions), regions))
    return regions, dur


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


def speech_call(name, items):
    raw = os.path.join(DL, 'en-sprite-%s-raw.mp3' % name)
    script = os.path.join(TOOLS, 'en_sprite_%s_script.txt' % name)
    if os.path.exists(raw) and os.path.getsize(raw) > 2000:
        return raw, items
    text = ' <short pause> '.join(t + '.' for _k, t in items) + '.'
    open(script, 'w', encoding='utf-8').write(text + '\n')
    p = subprocess.run(['speech', '--file', script, '--voice', 'Aoede', '--out', raw],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
    if p.returncode != 0 or not os.path.exists(raw):
        print('SPEECH FAILED %s :: %s' % (name, (p.stdout or '').strip()[:300]))
        return None, items
    return raw, items


def backup_once(stage):
    os.makedirs(BACKUP, exist_ok=True)
    st = stage.lower()
    for src, dst in ((os.path.join(APP, 'en-sprite-%s.mp3' % st), os.path.join(BACKUP, 'en-sprite-%s.mp3' % st)),
                     (os.path.join(TOOLS, 'en_sprite_%s_index.json' % st), os.path.join(BACKUP, 'en_sprite_%s_index.json' % st))):
        if not os.path.exists(dst):
            shutil.copy2(src, dst)


def build(stage):
    st = stage.lower()
    backup_once(stage)
    idx_path = os.path.join(TOOLS, 'en_sprite_%s_index.json' % st)
    mp3_path = os.path.join(APP, 'en-sprite-%s.mp3' % st)
    idx = json.load(open(idx_path, encoding='utf-8'))
    old_pcm = decode_pcm(mp3_path)
    old_sec = len(old_pcm) / SR
    if abs(old_sec - idx['duration']) > 0.002:
        raise SystemExit('%s: decoded %.3fs != index duration %.3fs' % (stage, old_sec, idx['duration']))

    new_words = C.STAGES[stage]['new']
    new_sents = C.STAGES[stage]['sentences']
    word_keys = list(new_words.keys())
    sent_ids = {s['id'] for s in new_sents}

    # 1) speech batch raw (캐시 우선)
    plan = C.batch_plan(stage)
    raws = {}
    for name, items in plan:
        raw, _ = speech_call(name, items)
        if raw is None:
            return None
        raws[name] = raw

    # 2) 클립 생성
    clips = {}
    for name, items in plan:
        regions, dur = detect_regions(raws[name], len(items))
        pcm = decode_pcm(raws[name])
        for (key, text), (s, e) in zip(items, regions):
            pre, post = (0.06, 0.10) if key in sent_ids else (PRE_PAD, POST_PAD)
            clips[key] = (make_clip(pcm, s, e, pre, post), s, e)
        print('  batch %s: %.2fs, %d clips' % (name, dur, len(items)))

    # 3) 기존 PCM 뒤에 덧붙이기 (신규 단어 → 신규 문장)
    out = old_pcm.copy()
    new_word_idx = {}
    new_sent_idx = {}
    for key in word_keys + [s['id'] for s in new_sents]:
        seg, ss, se = clips[key]
        out = np.concatenate([out, np.zeros(int(round(GAP * SR))), seg])
        # start = 덧붙인 GAP 이 끝난 지점
        end = len(out) / SR
        start = (len(out) - len(seg)) / SR
        rec = {'start': round(start, 3), 'end': round(end, 3), 'dur': round(end - start, 3),
               'speechStart': round(ss, 3), 'speechEnd': round(se, 3)}
        if key in word_keys:
            new_word_idx[key] = rec
        else:
            new_sent_idx[key] = rec
    out = np.concatenate([out, np.zeros(int(round(TAIL * SR)))])
    total = len(out) / SR

    # 4) WAV → MP3
    tmp_wav = os.path.join(DL, 'en-sprite-%s-b4.wav' % st)
    with wave.open(tmp_wav, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(np.clip(out * 32767.0, -32768, 32767).astype('<i2').tobytes())
    run(['ffmpeg', '-y', '-v', 'error', '-i', tmp_wav, '-codec:a', 'libmp3lame',
         '-b:a', BITRATE[stage], '-ar', str(SR), '-ac', '1', '-id3v2_version', '0', mp3_path])

    # 5) 재디코드 길이 확인
    chk = decode_pcm(mp3_path)
    if abs(len(chk) / SR - total) > 0.002:
        raise SystemExit('%s: encoded %.3fs != pcm %.3fs' % (stage, len(chk) / SR, total))

    # 6) 인덱스: 기존 항목은 손대지 않고 신규만 추가
    idx['duration'] = round(total, 3)
    idx.setdefault('words', {}).update(new_word_idx)
    idx.setdefault('sentences', {}).update(new_sent_idx)
    idx.setdefault('order', {}).setdefault('words', []).extend(word_keys)
    idx.setdefault('order', {}).setdefault('sentences', []).extend([s['id'] for s in new_sents])
    json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote %s  %d bytes  %.3fs  (old %.3fs + new %d clips: %d words, %d sentences)' % (
        mp3_path, os.path.getsize(mp3_path), total, old_sec, len(word_keys) + len(new_sents),
        len(word_keys), len(new_sents)))
    return idx


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if arg == '--plan':
        for st in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
            print(st, [(n, len(it)) for n, it in C.batch_plan(st)])
        return
    stages = ['E1', 'E2', 'E3', 'E4', 'E5', 'E6'] if arg == 'all' else [arg]
    for st in stages:
        print('== stage', st)
        m = build(st)
        if m is None:
            print('STOP: speech failed for %s — completed earlier stages kept.' % st)
            break


if __name__ == '__main__':
    main()
