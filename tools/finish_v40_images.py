# -*- coding: utf-8 -*-
"""v4.0 마무리 — 남은 클레이 그림을 채우고 1,000낱말 앱(v4.0)을 다시 빌드·테스트·배포한다.

사용법:
    python3 finish_v40_images.py            # 남은 그림 생성 → 빌드(strict) → 테스트 → 배포
    python3 finish_v40_images.py --build    # 그림 생성 없이 빌드 → 테스트 → 배포 (남은 그림은 문맥 카드로)
    python3 finish_v40_images.py --gen      # 남은 그림만 생성 (배포 없음)

그림 생성은 사용량 크레딧을 쓴다(매일 04:00 KST 리필). 크레딧이 없으면(energy_exhausted)
그 자리에서 멈추고 아무것도 바꾸지 않는다. --build 로 남은 그림을 문맥 카드로 둔 채 먼저
배포해 두었다가, 크레딧이 돌아오면 이 스크립트를 그대로 다시 실행하면 된다.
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
    code, out = run([sys.executable, 'gen_images_v40.py', '--list'])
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
        code, out = run([sys.executable, 'gen_images_v40.py', '0', '12'])
        ok = len(re.findall(r'^OK ', out, re.M))
        made += ok
        if ok == 0:
            return made, out
        print('  generated %d (remaining %d)' % (ok, len(left) - ok))


def latest_seen():
    code, out = run(['mini-app', 'list'], cwd=ROOT)
    m = re.search(r'"seen": "([^"]+)"', out)
    return m.group(1) if m else None


def build_and_deploy(strict):
    args = [sys.executable, 'words_v40.py'] + (['--strict'] if strict else [])
    code, out = run(args)
    print(out.strip()[-800:])
    if code != 0:
        print('BUILD FAILED')
        return 1
    code, out = run([sys.executable, 'build_index.py'])
    print(out.strip())
    if code != 0:
        return 1
    code, out = run([sys.executable, 'test_v40.py'])
    print('\n'.join(out.strip().splitlines()[-6:]))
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


def main():
    gen_only = '--gen' in sys.argv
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
                if gen_only:
                    return 1
                print('Run with --build to deploy the 1,000-word app with the remaining items as context cards.')
                return 1
    if gen_only:
        return 0
    remaining = pending_ids()
    print('images still pending:', len(remaining))
    return build_and_deploy(strict=not remaining)


if __name__ == '__main__':
    sys.exit(main())
