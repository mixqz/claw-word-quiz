# -*- coding: utf-8 -*-
"""Phase B-3: speech 배치를 병렬(동시 4개)로 미리 만들어 downloads/en-sprite-<batch>-raw.mp3 에 캐시한다."""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_en_sprite_b3 as B

TOOLS = B.TOOLS
DL = B.DL


def main():
    stages = sys.argv[1:] or ['E4', 'E5', 'E6', 'HW']
    jobs = []
    for st in stages:
        batches, mapping, alias = B.stage_plan(st)
        for name, items in batches:
            raw = os.path.join(DL, 'en-sprite-%s-raw.mp3' % name)
            if os.path.exists(raw) and os.path.getsize(raw) > 2000:
                print('cached', name, os.path.getsize(raw))
                continue
            script = os.path.join(TOOLS, 'en_sprite_%s_script.txt' % name)
            text = ' <short pause> '.join(t + '.' for _k, t in items) + '.'
            open(script, 'w', encoding='utf-8').write(text + '\n')
            jobs.append((name, script, raw))
    print('pending', len(jobs), [j[0] for j in jobs])
    running = []
    MAX = 4
    failed = []
    while jobs or running:
        while jobs and len(running) < MAX:
            name, script, raw = jobs.pop(0)
            p = subprocess.Popen(['speech', '--file', script, '--voice', 'Aoede', '--out', raw],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            running.append((name, raw, p))
            print('start', name)
        time.sleep(2)
        still = []
        for name, raw, p in running:
            rc = p.poll()
            if rc is None:
                still.append((name, raw, p))
                continue
            out = p.communicate()[0] or ''
            ok = rc == 0 and os.path.exists(raw) and os.path.getsize(raw) > 2000
            print(('OK  ' if ok else 'FAIL') + ' ' + name + ('' if ok else ' rc=%s :: %s' % (rc, out.strip()[:300])))
            if not ok:
                failed.append(name)
        running = still
    print('failed', failed)


if __name__ == '__main__':
    main()
