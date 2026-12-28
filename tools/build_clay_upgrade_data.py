# -*- coding: utf-8 -*-
"""v11 3D 클레이 그림 업그레이드 — 원본 PNG → 배포용 WebP base64 번들 JS 생성기.

원본 PNG: /workspace/mini-apps/clay-word-quiz-images/clay-upgrade/<key>.png (git 제외)
출력 (저장소 루트):
  clay-img-story.js   window.CWQ_CLAY_STORY  — 3컷 이야기, 360×270 WebP q60 (4:3 중앙 크롭)
  clay-img-safety.js  window.CWQ_CLAY_SAFETY — 생활 안전 O/X, 400×300 WebP q62 (4:3 중앙 크롭)
  clay-img-size.js    window.CWQ_CLAY_SIZE   — 크기 비교(생성된 만큼), 360×360 WebP q60

없는 키는 번들에 넣지 않는다 → 앱은 그 키를 기존 인라인 SVG 로 폴백한다.
"""
import base64
import io
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clay_upgrade_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # /workspace
APP = os.path.dirname(HERE)
IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images', 'clay-upgrade')
MANIFEST = os.path.join(ROOT, 'tmp', 'clay_upgrade_build_manifest.json')


def crop_ratio(im, num, den):
    w, h = im.size
    tw = int(round(h * num / den))
    if tw <= w:
        x0 = (w - tw) // 2
        return im.crop((x0, 0, x0 + tw, h))
    th = int(round(w * den / num))
    y0 = (h - th) // 2
    return im.crop((0, y0, w, y0 + th))


def to_webp_b64(path, size, quality, crop=None):
    im = Image.open(path).convert('RGB')
    if crop:
        im = crop_ratio(im, crop[0], crop[1])
    src_size = im.size
    im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=quality, method=6)
    raw = buf.getvalue()
    return base64.b64encode(raw).decode('ascii'), len(raw), src_size


def write_bundle(name, varname, entries, comment):
    out = os.path.join(APP, name)
    lines = ['/* %s */' % comment, 'window.%s=window.%s||{};' % (varname, varname)]
    for k, b64 in entries:
        lines.append('window.%s[%s]="data:image/webp;base64,%s";' % (varname, json.dumps(k), b64))
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    return os.path.getsize(out)


def build_group(jobs, size, quality, crop, label):
    entries, made, missing, bytes_sum, src_set = [], [], [], 0, set()
    for job in jobs:
        p = os.path.join(IMG, job['file'])
        if not (os.path.exists(p) and os.path.getsize(p) > 2000):
            missing.append(job['key'])
            continue
        b64, n, src_size = to_webp_b64(p, size, quality, crop)
        entries.append((job['key'], b64))
        made.append(job['key'])
        bytes_sum += n
        src_set.add(src_size)
    return entries, made, missing, bytes_sum, sorted(src_set), label


def main():
    jobs_story = C.story_jobs()
    jobs_safety = C.safety_jobs()
    jobs_size = C.size_jobs()

    es, ms, xs, bs, ss, _ = build_group(jobs_story, (360, 270), 60, (4, 3), 'story')
    sz_s = write_bundle('clay-img-story.js', 'CWQ_CLAY_STORY', es,
                        'v11: 3컷 순서 배열 3D 클레이 그림 %d컷 (360×270 WebP q60, tools/build_clay_upgrade_data.py 생성)' % len(es)) if es else 0

    ef, mf, xf, bf, sf, _ = build_group(jobs_safety, (400, 300), 62, (4, 3), 'safety')
    sz_f = write_bundle('clay-img-safety.js', 'CWQ_CLAY_SAFETY', ef,
                        'v11: 생활 안전 O/X 3D 클레이 그림 %d장 (400×300 WebP q62, tools/build_clay_upgrade_data.py 생성)' % len(ef)) if ef else 0

    ez, mz, xz, bz, sz_src, _ = build_group(jobs_size, (360, 360), 60, (1, 1), 'size')
    sz_z = write_bundle('clay-img-size.js', 'CWQ_CLAY_SIZE', ez,
                        'v11: 크기 비교 놀이 3D 클레이 사물 %d개 (360×360 WebP q60, tools/build_clay_upgrade_data.py 생성)' % len(ez)) if ez else 0

    manifest = {
        'story': {'target': len(jobs_story), 'built': len(ms), 'missing': xs, 'webp_bytes': bs, 'js_bytes': sz_s, 'src_sizes': ss},
        'safety': {'target': len(jobs_safety), 'built': len(mf), 'missing': xf, 'webp_bytes': bf, 'js_bytes': sz_f, 'src_sizes': sf},
        'size': {'target': len(jobs_size), 'built': len(mz), 'missing': xz, 'webp_bytes': bz, 'js_bytes': sz_z, 'src_sizes': sz_src},
    }
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    for k in ('story', 'safety', 'size'):
        v = manifest[k]
        print('%-7s built %d/%d  missing %d  webp %.1fKB  js %.1fKB' % (
            k, v['built'], v['target'], len(v['missing']), v['webp_bytes'] / 1024.0, v['js_bytes'] / 1024.0))
    print('manifest:', MANIFEST)


if __name__ == '__main__':
    main()
