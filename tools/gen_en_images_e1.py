# -*- coding: utf-8 -*-
"""Phase B-1: E1 신규 클레이 그림 15장 생성기.

`images` 명령을 병렬로 실행해 mini-apps/clay-word-quiz-images-e1/en_<word>.png 로 저장한다.
크레딧이 떨어지면(energy_exhausted) 그 자리에서 멈추고 무엇이 됐는지만 보고한다.

사용: python3 gen_en_images_e1.py [start] [count]
      python3 gen_en_images_e1.py --list
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images-e1')

STYLE = ('cute 3D polymer clay {subject}, soft pastel {color} studio background, '
         'handmade clay texture with subtle fingerprints, soft rounded studio lighting, '
         'centered square composition, no text, no letters, no numbers, no watermark')

# 단어 → (그림 설명, 배경색) — 기존 CWQ_IMG 스타일과 같은 '말랑 클레이' 룩.
PROMPTS = {
    'en_mat':  ('a small rectangular woven doormat with rounded corners and a soft striped border', 'oatmeal beige'),
    'en_map':  ('a folded paper map with a winding dotted trail, a little green island and a red location pin', 'sky blue'),
    'en_pan':  ('a frying pan with a sunny side up fried egg inside', 'warm yellow'),
    'en_pot':  ('a cooking pot with two side handles and a round lid', 'coral orange'),
    'en_mop':  ('a round mop with a long wooden handle and a small bucket of soapy water beside it', 'sky blue'),
    'en_top':  ('a classic wooden spinning top toy with colorful stripes and a short handle', 'lavender'),
    'en_box':  ('an open cardboard box with four flaps', 'warm brown'),
    'en_fox':  ('a cute friendly orange fox sitting with a fluffy white-tipped tail', 'peach'),
    'en_log':  ('a small brown wooden log with visible tree rings on the cut end', 'mint green'),
    'en_van':  ('a cute small family van with round headlights and a curved roof', 'sky blue'),
    'en_fan':  ('a cute round electric fan with a soft grill and a small stand', 'cream'),
    'en_hat':  ('a wide-brim straw sun hat with a ribbon band', 'warm yellow'),
    'en_dog':  ('a cute friendly puppy dog sitting with floppy ears', 'soft pink'),
    'en_cot':  ('a small baby crib with a tiny pillow and a soft blanket', 'cream'),
    'en_cap':  ('a baseball cap with a curved brim and a small button on top', 'navy blue'),
}


def path_of(iid):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        p = os.path.join(IMG, iid + ext)
        if os.path.exists(p):
            return p
    return None


def main():
    os.makedirs(IMG, exist_ok=True)
    ids = [i for i in PROMPTS if path_of(i) is None]
    if '--list' in sys.argv:
        print(len(ids), ' '.join(ids))
        return
    start = int(sys.argv[1]) if len(sys.argv) > 2 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else len(ids)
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
        print(('OK   ' if ok else 'FAIL ') + iid + ('' if ok else ' :: ' + out.strip()[:300]))


if __name__ == '__main__':
    main()
