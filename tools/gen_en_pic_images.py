# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 — 신규 클레이 그림 생성기.

`images` CLI 로 en_pic300_content.NEW_PROMPTS 중 아직 없는 것만 생성한다.
- 원본 PNG: mini-apps/clay-word-quiz-images/en-pic/pic_<word>.png
- 난이도 균형을 위해 easy → mid → hard 라운드로빈 순서로 생성한다.
- `energy_exhausted` 가 오면 즉시 멈추고 남은 목록을 /workspace/tmp/en_pic_gen_state.json 에 기록한다.
- `rate_limited` 면 안내된 시간(없으면 20초)만큼 쉬고 다시 시도한다.

사용: python3 tools/gen_en_pic_images.py [--limit N] [--parallel 3] [--list]
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import en_pic300_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # /workspace
IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images', 'en-pic')
STATE = os.path.join(ROOT, 'tmp', 'en_pic_gen_state.json')


def queue():
    out = []
    lists = [list(lst) for _, lst in C.TIERS]
    i = 0
    while True:
        added = False
        for lst in lists:
            if i < len(lst):
                w, img, src = lst[i]
                if src == 'new':
                    out.append(w)
                added = True
        if not added:
            break
        i += 1
    return out


def path_of(w):
    return os.path.join(IMG, 'pic_' + w + '.png')


def missing():
    return [w for w in queue() if not (os.path.exists(path_of(w)) and os.path.getsize(path_of(w)) > 2000)]


def prompt_of(w):
    subject, color = C.NEW_PROMPTS[w]
    return C.STYLE.format(subject=subject, color=color)


def save_state(pending, status):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump({'status': status, 'at': time.strftime('%Y-%m-%d %H:%M:%S'),
                   'done': [w for w in queue() if w not in pending], 'pending': pending}, f,
                  ensure_ascii=False, indent=1)


def main():
    os.makedirs(IMG, exist_ok=True)
    args = sys.argv[1:]
    if '--list' in args:
        print(len(missing()), ' '.join(missing()))
        return
    limit = None
    parallel = 2
    if '--limit' in args:
        limit = int(args[args.index('--limit') + 1])
    if '--parallel' in args:
        parallel = int(args[args.index('--parallel') + 1])
    todo = missing()
    if limit is not None:
        todo = todo[:limit]
    stopped = False
    done, failed = [], []
    idx = 0
    while idx < len(todo) and not stopped:
        batch = todo[idx:idx + parallel]
        idx += len(batch)
        procs = []
        for w in batch:
            p = subprocess.Popen(['images', prompt_of(w), '--out', path_of(w)],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            procs.append((w, p))
        retry = []
        for w, p in procs:
            out, _ = p.communicate()
            txt = (out or '').strip()
            code = ''
            try:
                j = json.loads(txt)
                code = j.get('code') or ''
                ok = bool(j.get('ok'))
            except Exception:
                ok = p.returncode == 0 and os.path.exists(path_of(w))
            if ok and os.path.exists(path_of(w)) and os.path.getsize(path_of(w)) > 2000:
                done.append(w)
                print('OK   ' + w, flush=True)
            elif code == 'energy_exhausted':
                print('ENERGY_EXHAUSTED at ' + w + ' :: ' + txt[:200], flush=True)
                stopped = True
            elif code == 'rate_limited':
                m = re.search(r'(\d+(?:\.\d+)?)\s*(?:s|sec|seconds)', txt)
                wait = float(m.group(1)) if m else 20.0
                print('RATE_LIMITED at ' + w + ' wait ' + str(wait) + 's', flush=True)
                time.sleep(min(wait, 90.0))
                retry.append(w)
            else:
                failed.append((w, txt[:200]))
                print('FAIL ' + w + ' :: ' + txt[:200], flush=True)
        if retry and not stopped:
            for w in retry:
                p = subprocess.Popen(['images', prompt_of(w), '--out', path_of(w)],
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                out, _ = p.communicate()
                txt = (out or '').strip()
                if os.path.exists(path_of(w)) and os.path.getsize(path_of(w)) > 2000:
                    done.append(w)
                    print('OK(retry) ' + w, flush=True)
                else:
                    print('FAIL(retry) ' + w + ' :: ' + txt[:200], flush=True)
                    try:
                        if json.loads(txt).get('code') == 'energy_exhausted':
                            stopped = True
                    except Exception:
                        pass
    left = missing()
    save_state(left, 'energy_exhausted' if stopped else ('partial' if left else 'complete'))
    print('SUMMARY done=%d failed=%d left=%d stopped=%s' % (len(done), len(failed), len(left), stopped))


if __name__ == '__main__':
    main()
