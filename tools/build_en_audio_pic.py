# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 — 단일 목소리(Kore) TTS 재녹음 → 오프라인 스프라이트 3개 빌드.

하는 일
  1. en-pic-data.js 의 300단어(easy/mid/hard 100씩)를 20단어씩 배치로 `speech --voice Kore` 로 녹음.
     각 단어는 `word. <short pause> word. ...` 형태 — 배치 MP3 는 저장소 밖
     (/workspace/mini-apps/clay-word-quiz-audio/en-pic/)에 보관한다.
  2. ffmpeg 로 24kHz 모노 PCM 을 꺼내 RMS 에너지로 단어별 발화 구간을 분리하고,
     **검출 구간 수 != 단어 수** 면 기준(임계값·병합 간격)을 바꿔 보고, 그래도 안 맞으면
     배치를 절반으로 나눠 다시 녹음한다(추측 매핑 금지).
  3. 각 단어 클립: 앞 100ms 헤드 패딩 + 뒤 180ms 테일 패딩, 양 끝 5ms 페이드,
     활성 RMS -18dBFS 수준으로 정규화(피크 상한 -1dBFS).
  4. tier 별로 클립 사이 0.30s 무음 갭을 넣어 MP3 48kbps·24kHz·mono 로 인코딩하고
     base64 로 en-audio-pic-<tier>.js 에 싣는다.

실행
  python3 tools/build_en_audio_pic.py                 # 녹음(없는 배치만) + 패킹
  python3 tools/build_en_audio_pic.py --only easy-00  # 한 배치만 확인용
  python3 tools/build_en_audio_pic.py --pack          # 녹음 없이 캐시된 클립으로 패킹만
"""
import argparse
import base64
import io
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

AUDIO_DIR = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-audio', 'en-pic')
BATCH_DIR = os.path.join(AUDIO_DIR, 'batches')
CLIPS_DIR = os.path.join(AUDIO_DIR, 'clips')
META_DIR = os.path.join(AUDIO_DIR, 'meta')
CALL_LOG = os.path.join(AUDIO_DIR, 'speech_calls.log')
MANIFEST = os.path.join(AUDIO_DIR, 'manifest.json')

SR = 24000
VOICE = 'Kore'
TIERS = ('easy', 'mid', 'hard')
BATCH_SIZE = 20
GAP_SEC = 0.30
HEAD_PAD_SEC = 0.10    # 80~120ms
TAIL_PAD_SEC = 0.18    # 150~200ms
EDGE_FADE_SEC = 0.005
CLIP_FADE_SEC = 0.010
TARGET_RMS = 0.125     # 활성 발화 RMS ≈ -18.1 dBFS
PEAK_CEIL = 0.891      # -1 dBFS
BITRATE = '48k'

CLIP_MIN_SEC = 0.20
CLIP_MAX_SEC = 2.20


class EnergyExhausted(RuntimeError):
    pass


def load_pic_items():
    js = open(os.path.join(APP, 'en-pic-data.js'), encoding='utf-8').read()
    data = json.loads(js[js.index('{'):js.rindex('}') + 1])
    tiers = {t: [] for t in TIERS}
    for it in data['items']:
        tiers[it['tier']].append(it['w'])
    for t in TIERS:
        assert len(tiers[t]) == 100, (t, len(tiers[t]))
    return tiers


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


def log_call(tag, nwords, status, seconds=None, note=''):
    os.makedirs(AUDIO_DIR, exist_ok=True)
    with open(CALL_LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'tag': tag, 'words': nwords,
                            'status': status, 'seconds': seconds, 'note': note}, ensure_ascii=False) + '\n')


def run_speech(txt_path, out_path, tag, nwords):
    """speech --file <txt> --voice Kore --out <mp3>. 반환: parsed json."""
    for attempt in range(4):
        p = subprocess.run(['speech', '--file', txt_path, '--voice', VOICE, '--out', out_path],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=320)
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
            log_call(tag, nwords, 'bad_output', None, (out + ' | ' + (p.stderr or ''))[:300])
            if attempt < 3:
                time.sleep(5)
                continue
            raise RuntimeError('speech returned no json for %s: %s' % (tag, (out + p.stderr)[:400]))
        code = res.get('code')
        if res.get('ok'):
            sec = (res.get('data') or {}).get('seconds')
            log_call(tag, nwords, 'ok', sec)
            return res
        if code == 'energy_exhausted':
            log_call(tag, nwords, 'energy_exhausted', None, res.get('message', ''))
            raise EnergyExhausted(res.get('message', 'energy_exhausted'))
        if code == 'rate_limited':
            data = res.get('data') or {}
            wait = data.get('retry_after') or data.get('retryAfter') or data.get('seconds') or 30
            try:
                wait = float(wait)
            except Exception:
                wait = 30.0
            log_call(tag, nwords, 'rate_limited', None, 'wait %.0fs' % wait)
            time.sleep(min(max(wait, 2.0), 120.0))
            continue
        # 기타 오류: 한 번 더
        log_call(tag, nwords, 'error:' + str(code), None, res.get('message', '')[:200])
        if attempt >= 2:
            raise RuntimeError('speech error for %s: %s' % (tag, json.dumps(res, ensure_ascii=False)[:400]))
        time.sleep(3)
    raise RuntimeError('speech retries exhausted for ' + tag)


def detect_blocks(pcm, expected):
    """RMS 엔벨로프로 발화 덩어리 검출. 정확히 expected 개일 때만 (blocks, thr, merge_gap) 반환."""
    win = int(0.02 * SR)
    hop = int(0.002 * SR)
    n = 1 + (len(pcm) - win) // hop
    if n <= 0:
        return None, None, None
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    rms = np.sqrt((pcm[idx] ** 2).mean(axis=1))
    db = 20 * np.log10(np.maximum(rms, 1e-9))
    for thr in (-45, -40, -50, -35, -30, -55):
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
        for mg in (0.25, 0.30, 0.20, 0.35, 0.40, 0.18, 0.45):
            merged = []
            for a, b in segs:
                if merged and a - merged[-1][1] < mg:
                    merged[-1][1] = max(merged[-1][1], b)
                else:
                    merged.append([a, b])
            merged = [m for m in merged if m[1] - m[0] >= 0.10]
            if len(merged) == expected:
                return merged, thr, mg
    return None, None, None


def slice_batch(pcm, blocks, words):
    """blocks(검출 발화 구간) → 단어별 [speech 시작, 끝] 정밀화(앞 20ms·뒤 30ms 여유, 이웃 침범 금지)."""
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
    """[a,b] 발화 구간 → 정규화 + 페이드 + 헤드/테일 패딩 클립."""
    ia = max(0, int(round(a * SR)))
    ib = min(len(pcm), int(round(b * SR)))
    sp = np.array(pcm[ia:ib], dtype=np.float64)
    if len(sp) < int(0.05 * SR):
        raise RuntimeError('speech segment too short: %.3fs' % (len(sp) / SR))
    # 활성 발화 RMS 기준 정규화(피크 상한 -1dBFS)
    active = sp[np.abs(sp) > 0.003]
    rms_act = float(np.sqrt((active ** 2).mean())) if len(active) else float(np.sqrt((sp ** 2).mean()))
    peak = float(np.abs(sp).max()) or 1e-6
    gain = TARGET_RMS / max(rms_act, 1e-6)
    if peak * gain > PEAK_CEIL:
        gain = PEAK_CEIL / peak
    sp *= gain
    # 발화 양 끝 5ms 페이드
    nf = min(int(EDGE_FADE_SEC * SR), len(sp) // 2)
    if nf > 0:
        r = np.linspace(0.0, 1.0, nf)
        sp[:nf] *= r
        sp[-nf:] *= r[::-1]
    head = np.zeros(int(round(HEAD_PAD_SEC * SR)))
    tail = np.zeros(int(round(TAIL_PAD_SEC * SR)))
    clip = np.concatenate([head, sp, tail])
    # 클립 양 끝 10ms 페이드(무음 구간이라 사실상 무변화, 클릭 방지)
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


def process_group(tier, items, tag, manifest, stats):
    """items: [(idx, word)] — 한 번의 speech 호출(또는 재귀 분할)로 단어별 클립 확보."""
    clip_dir = os.path.join(CLIPS_DIR, tier)
    os.makedirs(clip_dir, exist_ok=True)
    os.makedirs(BATCH_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    words = [w for _, w in items]
    clip_paths = [os.path.join(clip_dir, '%03d_%s.wav' % (idx, w)) for idx, w in items]
    if all(os.path.exists(p) for p in clip_paths):
        for (idx, w) in items:
            if w not in manifest or 'speechSec' not in manifest.get(w, {}):
                cs = len(read_wav(os.path.join(clip_dir, '%03d_%s.wav' % (idx, w)))) / SR
                manifest[w] = dict(manifest.get(w) or {}, tier=tier, idx=idx, clipSec=round(cs, 4),
                                   warnings=manifest.get(w, {}).get('warnings', []))
        return

    txt_path = os.path.join(BATCH_DIR, tag + '.txt')
    mp3_path = os.path.join(BATCH_DIR, tag + '.mp3')
    meta_path = os.path.join(META_DIR, tag + '.json')
    if not os.path.exists(mp3_path):
        script = ' <short pause> '.join(w + '.' for w in words) + '\n'
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(script)
        run_speech(txt_path, mp3_path, tag, len(words))
        stats['speech_calls'] += 1
        stats['words_recorded'] += len(words)

    pcm = decode_pcm(mp3_path)
    blocks, thr, mg = detect_blocks(pcm, len(words))
    if blocks is None:
        if len(words) <= 1:
            raise RuntimeError('batch %s: cannot detect single word block' % tag)
        if len(words) <= 5:
            raise RuntimeError('batch %s (%d words): block count mismatch; give up splitting: %s' % (tag, len(words), words))
        # 절반으로 나눠 다시 녹음 — 추측 매핑 금지
        mid = len(words) // 2
        stats['splits'] += 1
        print('  ! %s: detected != %d blocks → split %d + %d' % (tag, len(words), mid, len(words) - mid))
        process_group(tier, items[:mid], tag + 'a', manifest, stats)
        process_group(tier, items[mid:], tag + 'b', manifest, stats)
        return

    spans = slice_batch(pcm, blocks, words)
    for (idx, w), (a, b) in zip(items, spans):
        clip, info = make_clip(pcm, a, b)
        warnings = []
        if info['clipSec'] < CLIP_MIN_SEC:
            warnings.append('clip_short')
        if info['clipSec'] > CLIP_MAX_SEC:
            warnings.append('clip_long')
        write_wav(os.path.join(clip_dir, '%03d_%s.wav' % (idx, w)), clip)
        entry = dict(info)
        entry.update({'tier': tier, 'idx': idx, 'batch': tag, 'thr': thr, 'mergeGap': mg,
                      'warnings': warnings})
        manifest[w] = entry
        if warnings:
            print('  ! %s %s: %s (clip %.3fs, speech %.3fs)' % (tag, w, ','.join(warnings), info['clipSec'], info['speechSec']))
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump({'tier': tier, 'tag': tag, 'words': words, 'thr': thr, 'mergeGap': mg,
                   'spans': spans, 'mp3_seconds': round(len(pcm) / SR, 3)}, f, ensure_ascii=False, indent=1)
    print('  %s ok: %d words (thr %sdB, merge %.2fs, %.2fs)' % (tag, len(words), thr, mg, len(pcm) / SR))


def pack_tier(tier, words, manifest):
    cursor = 0
    gap_n = int(round(GAP_SEC * SR))
    chunks = []
    map_ = {}
    lengths = []
    for i, w in enumerate(words):
        clip = read_wav(os.path.join(CLIPS_DIR, tier, '%03d_%s.wav' % (i, w)))
        start = cursor / SR
        end = (cursor + len(clip)) / SR
        map_[w] = [round(start, 3), round(end, 3)]
        lengths.append(len(clip) / SR)
        chunks.append(clip)
        if i < len(words) - 1:
            chunks.append(np.zeros(gap_n))
        cursor += len(clip) + gap_n
    pcm = np.concatenate(chunks)
    dur_in = len(pcm) / SR
    out_mp3 = os.path.join(AUDIO_DIR, 'en-pic-%s.mp3' % tier)
    encode_mp3(pcm, out_mp3)
    b64 = base64.b64encode(open(out_mp3, 'rb').read()).decode('ascii')
    obj = {'voice': VOICE, 'count': len(words), 'gap': GAP_SEC, 'sr': SR, 'kbps': 48,
           'bits': 16, 'headPad': HEAD_PAD_SEC, 'tailPad': TAIL_PAD_SEC,
           'duration': round(dur_in, 3), 'map': map_, 'b64': b64}
    js = ('/* 영어 그림 낱말 퀴즈 %s %d단어 음원 스프라이트 — tools/build_en_audio_pic.py 생성 '
          '(Kore · MP3 24kHz mono 48kbps · head %dms/tail %dms · gap %.2fs) */\n'
          'window.CWQ_EN_AUDIO_PIC = window.CWQ_EN_AUDIO_PIC || {};\n'
          'window.CWQ_EN_AUDIO_PIC.%s = %s;\n') % (
        tier, len(words), round(HEAD_PAD_SEC * 1000), round(TAIL_PAD_SEC * 1000), GAP_SEC,
        tier, json.dumps(obj, ensure_ascii=False, separators=(',', ':')))
    js_path = os.path.join(APP, 'en-audio-pic-%s.js' % tier)
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js)

    # 검증: 디코드한 스프라이트에서 클립/갭 구간 에너지 확인 · 실길이 >= 마지막 end
    dec = decode_pcm(out_mp3)
    real_dur = len(dec) / SR
    last_end = max(v[1] for v in map_.values())
    bad = []
    for w in words:
        s, e = map_[w]
        seg = dec[int(s * SR):int(e * SR)]
        r = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0.0
        if r < 0.01:
            bad.append((w, 'silent', round(r, 4)))
    gap_rms = []
    for i in range(len(words) - 1):
        e = map_[words[i]][1]
        s = map_[words[i + 1]][0]
        mid_a, mid_b = e + 0.05, s - 0.05
        if mid_b > mid_a:
            seg = dec[int(mid_a * SR):int(mid_b * SR)]
            gap_rms.append(float(np.sqrt((seg ** 2).mean())))
    return {
        'tier': tier, 'count': len(words), 'mp3_bytes': os.path.getsize(out_mp3),
        'js_bytes': os.path.getsize(js_path), 'duration': round(dur_in, 3),
        'decoded_duration': round(real_dur, 3), 'last_end': last_end,
        'len_ok': real_dur >= last_end, 'bad_clips': bad,
        'gap_rms_max': round(max(gap_rms), 6) if gap_rms else None,
        'clip_secs': {'min': round(min(lengths), 3), 'median': round(float(np.median(lengths)), 3),
                      'max': round(max(lengths), 3)},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pack', action='store_true', help='녹음 없이 캐시된 클립으로 패킹만')
    ap.add_argument('--only', default=None, help='예: easy-00 (해당 배치만 녹음)')
    ap.add_argument('--tier', default=None, choices=list(TIERS))
    args = ap.parse_args()

    os.makedirs(BATCH_DIR, exist_ok=True)
    os.makedirs(CLIPS_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    tiers = load_pic_items()

    manifest = {}
    if os.path.exists(MANIFEST):
        try:
            raw = json.load(open(MANIFEST, encoding='utf-8'))
            m = raw.get('words', {}) if isinstance(raw, dict) else {}
            manifest = {k: v for k, v in m.items() if isinstance(v, dict) and 'clipSec' in v}
        except Exception:
            manifest = {}
    # 캐시 클립은 있는데 manifest 항목이 부족하면 meta/*.json + wav 로 복원한다
    want = set(w for t in TIERS for w in tiers[t])
    if args.pack and (not want.issubset(manifest) or any('speechSec' not in manifest[w] for w in want & set(manifest))):
        manifest = rebuild_manifest(tiers)
    stats = {'speech_calls': 0, 'words_recorded': 0, 'splits': 0}

    if not args.pack:
        try:
            for tier in TIERS:
                if args.tier and tier != args.tier:
                    continue
                words = tiers[tier]
                for bi in range(0, len(words), BATCH_SIZE):
                    tag = '%s-%02d' % (tier, bi // BATCH_SIZE)
                    if args.only and tag != args.only:
                        continue
                    items = [(bi + k, w) for k, w in enumerate(words[bi:bi + BATCH_SIZE])]
                    print('batch %s (%d words)' % (tag, len(items)))
                    process_group(tier, items, tag, manifest, stats)
        except EnergyExhausted as e:
            print('\n!! energy_exhausted — 신규 생성을 즉시 중단합니다: %s' % e)
            save_manifest(manifest, tiers)
            return 42

    if args.only:
        # 단일 배치 확인 실행은 패킹하지 않는다
        save_manifest(manifest, tiers)
        print('only %s done; speech_calls=%d' % (args.only, stats['speech_calls']))
        return 0

    # 패킹 전 300단어 클립 존재 확인
    missing = []
    for tier in TIERS:
        for i, w in enumerate(tiers[tier]):
            p = os.path.join(CLIPS_DIR, tier, '%03d_%s.wav' % (i, w))
            if not os.path.exists(p):
                missing.append((tier, i, w))
    if missing:
        print('missing clips: %d (first 10: %s) → 패킹 생략' % (len(missing), missing[:10]))
        save_manifest(manifest, tiers)
        return 1

    report = {'tiers': {}, 'bundle': 'en-audio-pic'}
    for tier in TIERS:
        r = pack_tier(tier, tiers[tier], manifest)
        report['tiers'][tier] = r
        print('packed %s: %d words · mp3 %d B · js %d B · %.2fs · clips min/med/max %s/%s/%s · gaps ok %s · bad %d' % (
            tier, r['count'], r['mp3_bytes'], r['js_bytes'], r['duration'],
            r['clip_secs']['min'], r['clip_secs']['median'], r['clip_secs']['max'],
            r['len_ok'], len(r['bad_clips'])))
    save_manifest(manifest, tiers, report)
    print('done: speech_calls=%d words_recorded=%d splits=%d' % (stats['speech_calls'], stats['words_recorded'], stats['splits']))
    return 0


def rebuild_manifest(tiers):
    """meta/*.json(배치별 단어·구간) + clips/*.wav 로 manifest 단어 항목을 다시 만든다."""
    manifest = {}
    idx_of = {t: {w: i for i, w in enumerate(tiers[t])} for t in TIERS}
    n_head = int(round(HEAD_PAD_SEC * SR))
    n_tail = int(round(TAIL_PAD_SEC * SR))
    if not os.path.isdir(META_DIR):
        return manifest
    for fn in sorted(os.listdir(META_DIR)):
        if not fn.endswith('.json'):
            continue
        meta = json.load(open(os.path.join(META_DIR, fn), encoding='utf-8'))
        tier = meta['tier']
        for w, (a, b) in zip(meta['words'], meta['spans']):
            idx = idx_of[tier].get(w)
            if idx is None or w in manifest:
                continue
            wav = os.path.join(CLIPS_DIR, tier, '%03d_%s.wav' % (idx, w))
            if not os.path.exists(wav):
                continue
            pcm = read_wav(wav)
            sp = pcm[n_head:len(pcm) - n_tail] if len(pcm) > n_head + n_tail else pcm
            active = sp[np.abs(sp) > 0.003]
            rms_act = float(np.sqrt((active ** 2).mean())) if len(active) else 0.0
            cs = len(pcm) / SR
            warn = []
            if cs < CLIP_MIN_SEC:
                warn.append('clip_short')
            if cs > CLIP_MAX_SEC:
                warn.append('clip_long')
            manifest[w] = {'a': round(a, 4), 'b': round(b, 4), 'speechSec': round(len(sp) / SR, 4),
                           'clipSec': round(cs, 4), 'peakAfter': round(float(np.abs(sp).max()), 4),
                           'rmsActiveAfter': round(rms_act, 4), 'tier': tier, 'idx': idx,
                           'batch': meta['tag'], 'thr': meta['thr'], 'mergeGap': meta['mergeGap'],
                           'warnings': warn}
    return manifest


def save_manifest(manifest, tiers, report=None):
    out = {'voice': VOICE, 'sr': SR, 'kbps': 48, 'gap': GAP_SEC,
           'headPad': HEAD_PAD_SEC, 'tailPad': TAIL_PAD_SEC,
           'targetRms': TARGET_RMS, 'peakCeil': PEAK_CEIL,
           'tiers': {t: len(tiers[t]) for t in TIERS},
           'words': manifest, 'pack': report}
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.exit(main())
