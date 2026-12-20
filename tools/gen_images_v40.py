# -*- coding: utf-8 -*-
"""v4.0 신규 클레이 그림 생성 — 프롬프트 dict 를 읽어 배치로 images 명령을 병렬 실행한다.

사용: python3 gen_images_v40.py 0 12     (남은 것의 0번째부터 12개)
      python3 gen_images_v40.py --list  (남은 id 목록)
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from additions_v40_a import PROMPTS_40A
from additions_v40_b import PROMPTS_40B
from additions_v40_c import PROMPTS_40C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images')
STYLE = ('cute 3D polymer clay {subject}, soft pastel {color} studio background, '
         'handmade clay texture with subtle fingerprints, soft rounded studio lighting, '
         'centered square composition, no text, no letters, no numbers, no watermark')

PROMPTS = {}
for p in (PROMPTS_40A, PROMPTS_40B, PROMPTS_40C):
    PROMPTS.update(p)


def path_of(iid):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        p = os.path.join(IMG, iid + ext)
        if os.path.exists(p):
            return p
    return None


def main():
    ids = [i for i in PROMPTS if path_of(i) is None]
    if '--list' in sys.argv:
        print(len(ids), ' '.join(ids))
        return
    start = int(sys.argv[1]); count = int(sys.argv[2])
    batch = ids[start:start + count]
    procs = []
    for iid in batch:
        subject, color = PROMPTS[iid]
        prompt = STYLE.format(subject=subject, color=color)
        out = os.path.join(IMG, iid + '.png')
        procs.append((iid, subprocess.Popen(
            ['images', prompt, '--out', out],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    for iid, p in procs:
        out, _ = p.communicate()
        ok = p.returncode == 0 and os.path.exists(os.path.join(IMG, iid + '.png'))
        print(('OK   ' if ok else 'FAIL ') + iid + ('' if ok else ' :: ' + out.strip()[:200]))


if __name__ == '__main__':
    main()
