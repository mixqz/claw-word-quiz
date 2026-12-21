# -*- coding: utf-8 -*-
"""Phase B-3: E4·E5·E6 신규 클레이 그림 30장 생성기.

`images` 명령을 병렬로 실행해 mini-apps/clay-word-quiz-images-e456/en_<word>.png 로 저장한다.
이미 있는 파일은 건너뛴다(재개 가능). 크레딧이 떨어지면(energy_exhausted) 있던 것만 남고 멈춘다.

사용: python3 gen_en_images_e456.py [start] [count]
      python3 gen_en_images_e456.py --list
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b3_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e456')
EXTS = ('.png', '.jpg', '.jpeg', '.webp')


def path_of(iid):
    for ext in EXTS:
        p = os.path.join(IMG, iid + ext)
        if os.path.exists(p) and os.path.getsize(p) > 2000:
            return p
    return None


def main():
    os.makedirs(IMG, exist_ok=True)
    ids = [i for i in C.IMAGE_PROMPTS if path_of(i) is None]
    if '--list' in sys.argv:
        print(len(ids), ' '.join(ids))
        return
    start = int(sys.argv[1]) if len(sys.argv) > 2 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else len(ids)
    batch = ids[start:start + count]
    procs = []
    for iid in batch:
        subject, color = C.IMAGE_PROMPTS[iid]
        prompt = C.IMAGE_STYLE.format(subject=subject, color=color)
        out = os.path.join(IMG, iid + '.png')
        procs.append((iid, subprocess.Popen(['images', prompt, '--out', out],
                                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    for iid, p in procs:
        out, _ = p.communicate()
        ok = p.returncode == 0 and path_of(iid) is not None
        print(('OK   ' if ok else 'FAIL ') + iid + ('' if ok else ' :: ' + out.strip()[:300]))


if __name__ == '__main__':
    main()
