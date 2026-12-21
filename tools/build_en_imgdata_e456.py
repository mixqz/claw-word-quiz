# -*- coding: utf-8 -*-
"""Phase B-3: E4·E5·E6 신규 클레이 그림 30장 → en-imgdata-e456.js (360×360 WebP q52 base64).

기존 한국어 imgdata-1..16.js 와 B-1 en-imgdata-e1.js 는 건드리지 않는다.
새 전역 window.CWQ_EN_IMG456 에 담는다(런타임에서 EN_IMG 로 합쳐 쓴다).

실행: python3 mini-apps/clay-word-quiz-tools/build_en_imgdata_e456.py
입력: mini-apps/clay-word-quiz-images-e456/<key>.png (30장)
출력: mini-apps/clay-word-quiz/en-imgdata-e456.js
"""
import base64
import io
import json
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b3_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e456')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')

SIZE = 360
QUALITY = 52


def main():
    out = ['/* Phase B-3: E4·E5·E6 신규 클레이 그림 %d장 (360×360 WebP q%d, tools/build_en_imgdata_e456.py 생성) */' % (
        len(C.NEW_IMAGE_KEYS), QUALITY),
           'window.CWQ_EN_IMG456=window.CWQ_EN_IMG456||{};']
    total_raw = total_b64 = 0
    for iid in C.NEW_IMAGE_KEYS:
        src = os.path.join(SRC, iid + '.png')
        im = Image.open(src).convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format='WEBP', quality=QUALITY, method=6)
        raw = buf.getvalue()
        total_raw += len(raw)
        b64 = base64.b64encode(raw).decode('ascii')
        total_b64 += len(b64)
        out.append('window.CWQ_EN_IMG456[%s]="data:image/webp;base64,%s";' % (json.dumps(iid), b64))
    path = os.path.join(APP, 'en-imgdata-e456.js')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('wrote %s  %d bytes  (%d images, webp raw %.1fKB, base64 %.1fKB)' % (
        path, os.path.getsize(path), len(C.NEW_IMAGE_KEYS), total_raw / 1024, total_b64 / 1024))


if __name__ == '__main__':
    main()
