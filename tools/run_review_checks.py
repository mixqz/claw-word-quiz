"""Current cross-subject regression suite (fresh clone, synthetic fixtures only).

Setup: pip install esprima quickjs pillow numpy
Requires Node.js >= 20, ffmpeg and ffprobe on PATH.
Use --browser with Playwright installed (see docs/little-maxi-v14-review.md).
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
CURRENT = [
    'test_legacy_math_oracle.py', 'test_content_v16.py', 'test_content_v18.py', 'test_age4.py', 'test_clay_upgrade.py', 'test_en_audio_pic.py', 'test_en_pic300.py',
    'test_entry_path.py', 'test_ko_audio.py', 'test_multiprofile.py',
    'test_optimization.py', 'test_package_quality.py', 'test_play_games.py',
    'test_simple_ux.py', 'test_ui_simplify.py',
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--browser', action='store_true')
    parser.add_argument('--chromium', default=os.environ.get('CWQ_CHROMIUM'))
    args = parser.parse_args()
    env = dict(os.environ, TZ='Asia/Seoul', PYTHONDONTWRITEBYTECODE='1')
    if args.chromium:
        env['CWQ_CHROMIUM'] = args.chromium
    commands = [['node', '--test', 'tools/test_service_worker.cjs', 'tools/test_math_compare.cjs', 'tools/test_directional_choices.cjs', 'tools/test_content_v16.cjs', 'tools/test_curriculum.cjs', 'tools/test_curriculum_v21.cjs', 'tools/test_curriculum_art_v22.cjs', 'tools/test_curriculum_art_v23.cjs','tools/test_curriculum_art_v24.cjs','tools/test_curriculum_migration_v23.cjs','tools/test_curriculum_ten_frame_v23.cjs']]
    commands += [[sys.executable, 'tools/' + name] for name in CURRENT]
    if args.browser:
        commands += [[sys.executable, 'tools/verify_package_v13.py', '--no-shots'],
                     [sys.executable, 'tools/verify_ui_simplify.py', '--no-shots']]
        pwa = [sys.executable, 'tools/verify_pwa_v14.py']
        if args.chromium:
            pwa += ['--chromium', args.chromium]
        commands.append(pwa)
        ui = [sys.executable, 'tools/verify_ui_v15.py']
        if args.chromium: ui += ['--chromium', args.chromium]
        commands.append(ui)
        commands.append([sys.executable, 'tools/verify_content_v18.py'])
        commands.append([sys.executable, 'tools/verify_curriculum_v19.py'])
        commands.append([sys.executable, 'tools/verify_directional_choices.py'])
        commands.append([sys.executable, 'tools/verify_curriculum_routes_v21.py'])
        commands.append([sys.executable, 'tools/verify_curriculum_relearning_v21.py'])
        commands.append([sys.executable, 'tools/verify_curriculum_art_v22.py'])
        commands.append([sys.executable, 'tools/verify_curriculum_v23.py'])
        commands.append([sys.executable, 'tools/verify_curriculum_art_v24.py'])
    failed = []
    for command in commands:
        print('\n>>> ' + ' '.join(command), flush=True)
        rc = subprocess.run(command, cwd=ROOT, env=env).returncode
        if rc:
            failed.append((command[1:], rc))
    print('%d/%d commands passed' % (len(commands)-len(failed), len(commands)))
    for command, rc in failed:
        print('FAIL', ' '.join(command), 'exit', rc)
    return bool(failed)

if __name__ == '__main__':
    sys.exit(main())
