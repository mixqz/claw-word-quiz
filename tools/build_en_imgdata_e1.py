# -*- coding: utf-8 -*-
"""Phase B-1: E1 신규 클레이 그림 15장 → en-imgdata-e1.js (360×360 WebP base64).

기존 한국어 imgdata-1..16.js 는 건드리지 않는다. 새 전역 window.CWQ_EN_IMG 에 담는다.

실행: python3 mini-apps/clay-word-quiz-tools/build_en_imgdata_e1.py
입력: mini-apps/clay-word-quiz-images-e1/en_<word>.png (15장)
출력: mini-apps/clay-word-quiz/en-imgdata-e1.js
"""
import base64
import io
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e1')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')

# 그림 키 → 파일 (단어 15개: 신규 단어 11 + 기존 단어 4)
IMAGE_IDS = ['en_mat', 'en_map', 'en_pan', 'en_pot', 'en_mop', 'en_top', 'en_box', 'en_fox',
             'en_log', 'en_van', 'en_fan', 'en_hat', 'en_dog', 'en_cot', 'en_cap']
SIZE = 360
QUALITY = 55


def main():
    out = ['/* Phase B-1: E1 신규 클레이 그림 15장 (360×360 WebP q%d, tools/build_en_imgdata_e1.py 생성) */' % QUALITY,
           'window.CWQ_EN_IMG=window.CWQ_EN_IMG||{};']
    total_raw = total_b64 = 0
    for iid in IMAGE_IDS:
        src = os.path.join(SRC, iid + '.png')
        im = Image.open(src).convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format='WEBP', quality=QUALITY, method=6)
        raw = buf.getvalue()
        total_raw += len(raw)
        b64 = base64.b64encode(raw).decode('ascii')
        total_b64 += len(b64)
        out.append('window.CWQ_EN_IMG[%s]="data:image/webp;base64,%s";' % (json.dumps(iid), b64))
    path = os.path.join(APP, 'en-imgdata-e1.js')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('wrote %s  %d bytes  (%d images, webp raw %.1fKB, base64 %.1fKB)' % (
        path, os.path.getsize(path), len(IMAGE_IDS), total_raw / 1024, total_b64 / 1024))


if __name__ == '__main__':
    main()
