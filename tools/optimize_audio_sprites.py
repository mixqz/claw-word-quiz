# -*- coding: utf-8 -*-
"""영어 음성 스프라이트 리소스 최적화 (오프라인 · TTS 호출 0 · ffmpeg 만 사용).

하는 일
  - en-sprite-e0..e6 · hw 스프라이트의 클립 사이 빈틈(0.40s)을 0.25s 로 줄여
    같은 내용을 더 작은 파일로 다시 그린다. 말소리 구간은 한 샘플도 자르지 않고
    기존 클립 [start,end] 구간을 그대로 옮겨 놓기만 한다.
  - E1 스프라이트도 다른 단계와 같은 32kbps 로 맞춘다(48kbps → 32kbps).
  - 모든 start/end 타임스탬프를 새 타임라인에 맞춰(정수 ms 계산)
      · 미니앱 데이터(en-audio-*.js)
      · tools/en_sprite_*_index.json (빌드 인덱스)
      · tools/en_sprite_*_index_pre_b4.json (B-4 이전 구간 — 같은 변환을 적용)
    세 곳을 똑같이 갱신한다.
  - 결과 검증: 디코드 길이, 클립별 원본 파형과의 상관계수/SNR, 간격 무음 RMS.

실행(미니앱 폴더 기준, 다른 빌드 스크립트와 같은 루트 규칙):
  python3 mini-apps/clay-word-quiz-tools/optimize_audio_sprites.py --check
  python3 mini-apps/clay-word-quiz-tools/optimize_audio_sprites.py
  python3 mini-apps/clay-word-quiz-tools/optimize_audio_sprites.py --stage e1

이미 최적화된 스프라이트(gap 0.25)에서 다시 돌리면 거부한다(--force 로만 재실행).
"""
import argparse
import io
import json
import os
import re
import shutil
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

SR = 22050
SRC_GAP_MS = 400
NEW_GAP_MS = 250
TAIL_MS = 250
BITRATE = '32k'

STAGES = ['e0', 'e1', 'e2', 'e3', 'e4', 'e5', 'e6', 'hw']
JS_VAR = {'e0': 'CWEN_E0', 'e1': 'CWEN_AUDIO', 'e2': 'CWEN_E2', 'e3': 'CWEN_E3',
          'e4': 'CWEN_E4', 'e5': 'CWEN_E5', 'e6': 'CWEN_E6', 'hw': 'CWEN_HW'}
SECTIONS = ('words', 'extras', 'phonemes', 'sentences')


def run(cmd, inp=None):
    p = subprocess.run(cmd, input=inp, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode('utf-8', 'replace')[:2000])
        raise SystemExit('command failed: ' + ' '.join(cmd[:8]))
    return p


def decode_pcm(path):
    p = run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'])
    return np.frombuffer(p.stdout, dtype='<i2').astype(np.float64) / 32768.0


def encode_mp3(pcm, out_path, bitrate=BITRATE):
    raw = np.clip(np.round(pcm * 32768.0), -32768, 32767).astype('<i2').tobytes()
    run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0',
         '-c:a', 'libmp3lame', '-b:a', bitrate, '-ar', str(SR), '-ac', '1', out_path], inp=raw)


def ffprobe_duration(path):
    p = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', path])
    return float(p.stdout.decode().strip() or 0)


def ms_of(v):
    return int(round(float(v) * 1000.0))


def fmt_sec(ms):
    return json.dumps(ms / 1000.0)


def load_index(st):
    return json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index.json' % st), encoding='utf-8'))


def save_json(path, obj, indent=None):
    with open(path, 'w', encoding='utf-8') as f:
        if indent is None:
            json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        else:
            json.dump(obj, f, ensure_ascii=False, indent=indent)
        f.write('\n')


def iter_clips(idx):
    """(section, key, clipdict) — 별칭(alias) 포함 모든 클립."""
    for sec in SECTIONS:
        if sec not in idx:
            continue
        for k, v in idx[sec].items():
            if isinstance(v, dict) and 'start' in v and 'end' in v:
                yield sec, k, v


def build_layout(idx, st):
    """고유 구간을 정렬해 새 타임라인을 만든다(샘플 단위로 계산 → ms 로 반올림).
    반환: (mapping_ms, new_duration_ms, intervals_ms, sample_spans)."""
    uniq = {}
    for sec, k, v in iter_clips(idx):
        s, e = ms_of(v['start']), ms_of(v['end'])
        if not (0 < s < e):
            raise SystemExit('%s: bad clip %s:%s (%s,%s)' % (st, sec, k, v['start'], v['end']))
        uniq.setdefault((s, e), []).append(sec + ':' + k)
    iv = sorted(uniq.keys())
    for i in range(len(iv) - 1):
        if iv[i][1] > iv[i + 1][0]:
            raise SystemExit('%s: overlapping clips %s %s' % (st, iv[i], iv[i + 1]))
        if iv[i + 1][0] - iv[i][1] < 300:
            raise SystemExit('%s: expected >=0.30s gaps, got %dms at %s' % (st, iv[i + 1][0] - iv[i][1], iv[i]))
    lead = ms_of(idx.get('lead', 0.12))
    if iv[0][0] != lead:
        raise SystemExit('%s: first clip start %d != lead %d' % (st, iv[0][0], lead))
    gap_s = int(round(NEW_GAP_MS * SR / 1000.0))
    tail_s = int(round(TAIL_MS * SR / 1000.0))
    lead_s = int(round(lead * SR / 1000.0))
    mapping = {}
    spans = []
    cur = lead_s
    for i, (s, e) in enumerate(iv):
        a_s = int(round(s * SR / 1000.0))
        b_s = int(round(e * SR / 1000.0))
        n = b_s - a_s
        ns_s, ne_s = cur, cur + n
        mapping[(s, e)] = (int(round(ns_s * 1000.0 / SR)), int(round(ne_s * 1000.0 / SR)))
        spans.append((a_s, b_s, ns_s, ne_s))
        cur = ne_s + (tail_s if i == len(iv) - 1 else gap_s)
    new_dur_ms = int(round(cur * 1000.0 / SR))
    return mapping, new_dur_ms, iv, spans


def rewrite_data_js(path, mapping, old_dur_ms, new_dur_ms, new_gap_ms, new_br):
    src = open(path, encoding='utf-8').read()
    pat = re.compile(r'("start":\s*)([0-9.]+)(,\s*\n\s*"end":\s*)([0-9.]+)')
    cnt = [0]

    def rep(m):
        old = (ms_of(m.group(2)), ms_of(m.group(4)))
        if old not in mapping:
            raise SystemExit('%s: pair %s not in index' % (os.path.basename(path), old))
        ns, ne = mapping[old]
        cnt[0] += 1
        return m.group(1) + fmt_sec(ns) + m.group(3) + fmt_sec(ne)

    out = pat.sub(rep, src)
    out, n1 = re.subn(r'("duration":\s*)([0-9.]+)', lambda m: m.group(1) + fmt_sec(new_dur_ms), out, count=1)
    out, n2 = re.subn(r'("bitrateKbps":\s*)([0-9]+)', lambda m: m.group(1) + str(new_br), out, count=1)
    out, n3 = re.subn(r'("gap":\s*)([0-9.]+)', lambda m: m.group(1) + fmt_sec(new_gap_ms), out, count=1)
    if n1 != 1 or n2 != 1:
        raise SystemExit('%s: duration/bitrateKbps field missing' % os.path.basename(path))
    return out, cnt[0], n3


def rewrite_index(idx, mapping, new_dur_ms, new_gap_ms, new_br):
    out = json.loads(json.dumps(idx))
    for sec, k, v in iter_clips(out):
        old = (ms_of(v['start']), ms_of(v['end']))
        ns, ne = mapping[old]
        v['start'] = ns / 1000.0
        v['end'] = ne / 1000.0
    out['duration'] = new_dur_ms / 1000.0
    out['gap'] = new_gap_ms / 1000.0
    out['bitrateKbps'] = new_br
    return out


def rewrite_pre_b4(pre, mapping, target_br):
    out = json.loads(json.dumps(pre))
    last_end = 0
    for sec, k, v in iter_clips(out):
        old = (ms_of(v['start']), ms_of(v['end']))
        if old not in mapping:
            raise SystemExit('pre_b4 clip %s:%s %s not in index' % (sec, k, old))
        ns, ne = mapping[old]
        v['start'] = ns / 1000.0
        v['end'] = ne / 1000.0
        last_end = max(last_end, ne)
    out['duration'] = (last_end + TAIL_MS) / 1000.0
    out['gap'] = NEW_GAP_MS / 1000.0
    out['bitrateKbps'] = target_br
    return out


def verify_stage(st, old_pcm, new_path, mapping, spans, new_dur_ms):
    new_pcm = decode_pcm(new_path)
    exp = new_dur_ms * SR / 1000.0
    if abs(len(new_pcm) - exp) > SR * 0.03:
        raise SystemExit('%s: decoded sample length %.3fs != expected %.3fs' % (st, len(new_pcm) / SR, exp / SR))
    ff = ffprobe_duration(new_path)
    if abs(ff - new_dur_ms / 1000.0) > 0.05:
        raise SystemExit('%s: ffprobe dur %.3f != %.3f' % (st, ff, new_dur_ms / 1000.0))
    corr_min, snr_min = 1.0, 999.0
    worst = None
    gap_max_rms = 0.0
    for idx_i, (a_s, b_s, ns_s, ne_s) in enumerate(spans):
        x = old_pcm[a_s:b_s]
        y = new_pcm[ns_s:ne_s]
        n = min(len(x), len(y))
        x, y = x[:n], y[:n]
        # 인코더 지연으로 ±80 샘플 어긋날 수 있어 최적 정렬을 찾는다.
        best, best_lag = -1.0, 0

        def corr_at(lag):
            if lag >= 0:
                xx, yy = x[:n - lag], y[lag:n]
            else:
                xx, yy = x[-lag:n], y[:n + lag]
            if len(xx) < 100:
                return -1.0
            d = np.linalg.norm(xx) * np.linalg.norm(yy)
            return float(np.dot(xx, yy) / d) if d > 0 else 0.0

        for lag in range(-80, 81, 8):
            c = corr_at(lag)
            if c > best:
                best, best_lag = c, lag
        for lag in range(best_lag - 8, best_lag + 9):
            c = corr_at(lag)
            if c > best:
                best, best_lag = c, lag
        if best_lag >= 0:
            xx, yy = x[:n - best_lag], y[best_lag:n]
        else:
            xx, yy = x[-best_lag:n], y[:n + best_lag]
        err = xx - yy
        snr = 10.0 * np.log10((np.mean(xx * xx) + 1e-12) / (np.mean(err * err) + 1e-12))
        if best < corr_min:
            corr_min, worst = best, (a_s, b_s)
        snr_min = min(snr_min, snr)
        # 클립 뒤 간격 가운데가 조용한지
        if ne_s < len(new_pcm) - int(SR * 0.03):
            g0 = ne_s + int(SR * 0.06)
            g1 = ne_s + int(SR * 0.19)
            seg = new_pcm[g0:g1]
            gap_max_rms = max(gap_max_rms, float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0)
    if corr_min < 0.93:
        raise SystemExit('%s: waveform correlation too low %.3f at %s' % (st, corr_min, worst))
    if snr_min < 8.0:
        raise SystemExit('%s: per-clip SNR too low %.1f dB' % (st, snr_min))
    if gap_max_rms > 0.001:
        raise SystemExit('%s: gap not silent (rms %.4f)' % (st, gap_max_rms))
    return len(new_pcm), ff, corr_min, snr_min, gap_max_rms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--stage', default='')
    args = ap.parse_args()
    stages = [args.stage] if args.stage else STAGES
    for st in stages:
        if st not in STAGES:
            raise SystemExit('unknown stage ' + st)

    for st in stages:
        idx = load_index(st)
        if abs(float(idx.get('gap', 0.4)) - NEW_GAP_MS / 1000.0) < 1e-9 and not args.force:
            raise SystemExit('%s already optimized (gap=%.2f). Use --force to redo.' % (st, idx.get('gap')))
        old_br = int(idx.get('bitrateKbps', 32))
        mapping, new_dur_ms, iv, spans = build_layout(idx, st)
        mp3_name = 'en-sprite-%s.mp3' % st
        js_name = 'en-audio-%s.js' % st
        mp3_path = os.path.join(APP, mp3_name)
        js_path = os.path.join(APP, js_name)
        old_size = os.path.getsize(mp3_path)
        trimmed_ms = sum(1 for _ in range(len(iv) - 1)) * (SRC_GAP_MS - NEW_GAP_MS)
        if args.check:
            print('%s: clips=%d old_dur=%.3fs new_dur=%.3fs (gap %.2f->%.2f, bitrate %d kept)  %s'
                  % (st, len(iv), idx['duration'], new_dur_ms / 1000.0, idx.get('gap', 0.4),
                     NEW_GAP_MS / 1000.0, old_br, mp3_name))
            continue
        # 비트레이트는 단계마다 원래 값 유지 (E1=48k는 sibilance 보존을 위해 그대로 둔다)
        old_pcm = decode_pcm(mp3_path)
        if abs(len(old_pcm) / SR - float(idx['duration'])) > 0.05:
            raise SystemExit('%s: old decoded duration mismatch' % st)
        # 새 PCM 조립 (샘플 오프셋 그대로)
        tail_s = int(round(TAIL_MS * SR / 1000.0))
        total_s = spans[-1][3] + tail_s
        new_pcm = np.zeros(total_s)
        for i, (a_s, b_s, ns_s, ne_s) in enumerate(spans):
            new_pcm[ns_s:ne_s] = old_pcm[a_s:b_s]
        if abs(len(new_pcm) * 1000.0 / SR - new_dur_ms) > 1.0:
            raise SystemExit('%s: assembled length mismatch' % st)
        tmp = mp3_path + '.tmp.mp3'
        encode_mp3(new_pcm, tmp, '%dk' % old_br)
        nlen, ff, corr, snr, gaprms = verify_stage(st, old_pcm, tmp, mapping, spans, new_dur_ms)
        new_size = os.path.getsize(tmp)
        # 파일 쓰기
        shutil.move(tmp, mp3_path)
        js_out, njs, _ = rewrite_data_js(js_path, mapping, ms_of(idx['duration']), new_dur_ms, NEW_GAP_MS, old_br)
        open(js_path, 'w', encoding='utf-8').write(js_out)
        new_idx = rewrite_index(idx, mapping, new_dur_ms, NEW_GAP_MS, old_br)
        save_json(os.path.join(TOOLS, 'en_sprite_%s_index.json' % st), new_idx, indent=1)
        pre_path = os.path.join(TOOLS, 'en_sprite_%s_index_pre_b4.json' % st)
        if os.path.exists(pre_path):
            pre = json.load(open(pre_path, encoding='utf-8'))
            save_json(pre_path, rewrite_pre_b4(pre, mapping, old_br), indent=1)
        print('%s: %d clips · %.3fs -> %.3fs · %d -> %d B (-%d B, -%.1f%%) · js pairs=%d · corr_min=%.4f · SNR_min=%.1f dB · gap_rms=%.5f'
              % (st, len(iv), idx['duration'], new_dur_ms / 1000.0, old_size, new_size,
                 old_size - new_size, 100.0 * (old_size - new_size) / old_size, njs, corr, snr, gaprms))


if __name__ == '__main__':
    main()
