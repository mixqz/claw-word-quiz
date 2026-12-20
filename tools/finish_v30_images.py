# -*- coding: utf-8 -*-
"""v3.0 마무리 — 남은 클레이 그림을 채우고 600낱말 앱을 336 이미지/264 문맥으로 다시 배포한다.

사용법:
    python3 finish_v30_images.py            # 그림 생성 → 빌드 → 테스트 → 배포
    python3 finish_v30_images.py --build    # 그림 생성 없이 빌드·테스트·배포만

그림 생성은 사용량 크레딧을 쓴다(매일 04:00 KST 리필). 크레딧이 없으면
아무것도 바꾸지 않고 그 사실만 알려 준다.
"""
import json
import os
import re
import subprocess
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TOOLS))
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
MINI_APP_ID = 'a0d3faf4-f2a5-449b-a14d-29e40917dc52'


def run(cmd, cwd=TOOLS):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def pending_ids():
    code, out = run([sys.executable, 'gen_images_v30.py', '--list'])
    ids = out.strip().split()
    if not ids:
        return []
    return ids[1:] if ids[0].isdigit() else ids


def generate():
    """남은 그림을 12장씩 생성한다. 크레딧이 떨어지면 그 자리에서 멈춘다."""
    made = 0
    while True:
        left = pending_ids()
        if not left:
            return made, None
        code, out = run([sys.executable, 'gen_images_v30.py', '0', '12'])
        ok = len(re.findall(r'^OK ', out, re.M))
        made += ok
        if ok == 0:
            return made, out
        print('  generated %d (remaining %d)' % (ok, len(left) - ok))


def latest_seen():
    code, out = run(['mini-app', 'list'], cwd=ROOT)
    m = re.search(r'"seen": "([^"]+)"', out)
    return m.group(1) if m else None


def main():
    build_only = '--build' in sys.argv
    if not build_only:
        left = pending_ids()
        print('pending images:', len(left))
        if left:
            made, err = generate()
            print('generated this run:', made)
            if err:
                print('STOPPED: image generation unavailable ->')
                print(err.strip()[:400])
                print('Nothing was rebuilt or deployed. Re-run after the daily credit refill (04:00 KST).')
                return 1
    code, out = run([sys.executable, 'words_v30.py', '--strict'])
    print(out.strip()[-800:])
    if code != 0:
        print('BUILD FAILED (strict) — images still missing?')
        return 1
    code, out = run([sys.executable, 'build_index.py'])
    print(out.strip())
    if code != 0:
        return 1
    code, out = run([sys.executable, 'test_v30.py'])
    print(out.strip().splitlines()[-3:])
    if code != 0:
        print('TESTS FAILED — not deploying.')
        return 1
    seen = latest_seen()
    if not seen:
        print('Could not read the seen marker; run mini-app list manually.')
        return 1
    code, out = run(['mini-app', 'update', MINI_APP_ID,
                     '--file', os.path.join(APP, 'index.html'), '--seen', seen], cwd=ROOT)
    print(out.strip()[-600:])
    return code


if __name__ == '__main__':
    sys.exit(main())
