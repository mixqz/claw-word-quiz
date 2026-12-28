# -*- coding: utf-8 -*-
"""v11 3D 클레이 그림 업그레이드 — 이미지 생성기.

`images` CLI 로 clay_upgrade_content.py 의 작업을 우선순위 순서대로 생성한다.
  1) story  : easy → mid → hard, 이야기마다 cut0(새 생성) → cut1·cut2(--edit cut0)
  2) safety : easy → mid → hard
  3) size   : 클레이 미적용 변형(크레딧이 남았을 때만)

- 원본 PNG: /workspace/mini-apps/clay-word-quiz-images/clay-upgrade/<key>.png
- `energy_exhausted` 가 오면 즉시 신규 생성을 멈추고 상태를 /workspace/tmp/clay_upgrade_gen_state.json 에 남긴다.
- `rate_limited` 면 안내된 시간만큼 쉬고 다시 시도한다.
- 구독 한도 안에서만 생성한다 — 추가 결제·리셋 티켓은 절대 쓰지 않는다.

사용: python3 tools/gen_clay_upgrade.py [--only story|safety|size] [--limit N] [--parallel 2] [--list]
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clay_upgrade_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # /workspace
IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images', 'clay-upgrade')
STATE = os.path.join(ROOT, 'tmp', 'clay_upgrade_gen_state.json')
LOG = os.path.join(ROOT, 'tmp', 'clay_upgrade_gen.log')

CALLS = 0
STOPPED = False


def log(msg):
    line = '[%s] %s' % (time.strftime('%H:%M:%S'), msg)
    print(line, flush=True)
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass


def exists_ok(name):
    p = os.path.join(IMG, name)
    return os.path.exists(p) and os.path.getsize(p) > 2000


def call_images(prompt, out_name, edit_from=None):
    """images CLI 1회 호출. {'ok':bool, 'code':str, 'wait':float, 'raw':str} 반환."""
    global CALLS
    out_path = os.path.join(IMG, out_name)
    cmd = ['images', prompt, '--out', out_path]
    if edit_from:
        cmd += ['--edit', os.path.join(IMG, edit_from)]
    CALLS += 1
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
    except Exception as e:
        return {'ok': False, 'code': 'exception', 'wait': 0, 'raw': repr(e)}
    txt = (p.stdout or '').strip()
    code = ''
    ok = False
    try:
        j = json.loads(txt)
        code = j.get('code') or ''
        ok = bool(j.get('ok'))
    except Exception:
        ok = (p.returncode == 0 and os.path.exists(out_path))
    if ok and os.path.exists(out_path) and os.path.getsize(out_path) > 2000:
        return {'ok': True, 'code': 'ok', 'wait': 0, 'raw': txt}
    wait = 20.0
    if code == 'rate_limited':
        m = re.search(r'(\d+(?:\.\d+)?)\s*(?:s|sec|seconds)', txt)
        if m:
            wait = float(m.group(1))
    return {'ok': False, 'code': code or 'fail', 'wait': wait, 'raw': txt}


def run_batch(batch):
    """batch: list of job dicts. 동시에 Popen 으로 띄우고 결과를 모은다."""
    global STOPPED
    procs = []
    for job in batch:
        if STOPPED:
            break
        if exists_ok(job['file']):
            log('SKIP %s (already exists)' % job['key'])
            continue
        if job['edit_from'] and not exists_ok(job['edit_from']):
            log('WAIT %s (base %s missing)' % (job['key'], job['edit_from']))
            continue
        out_path = os.path.join(IMG, job['file'])
        cmd = ['images', job['prompt'], '--out', out_path]
        if job['edit_from']:
            cmd += ['--edit', os.path.join(IMG, job['edit_from'])]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        procs.append((job, p))
    retry = []
    for job, p in procs:
        global CALLS
        CALLS += 1
        try:
            out, _ = p.communicate(timeout=300)
        except Exception as e:
            out = repr(e)
            try:
                p.kill()
            except Exception:
                pass
        txt = (out or '').strip()
        code = ''
        ok = False
        try:
            j = json.loads(txt)
            code = j.get('code') or ''
            ok = bool(j.get('ok'))
        except Exception:
            ok = (p.returncode == 0 and exists_ok(job['file']))
        out_path = os.path.join(IMG, job['file'])
        if ok and exists_ok(job['file']):
            log('OK   %s' % job['key'])
        elif code == 'energy_exhausted':
            log('ENERGY_EXHAUSTED at %s :: %s' % (job['key'], txt[:200]))
            STOPPED = True
        elif code == 'rate_limited':
            m = re.search(r'(\d+(?:\.\d+)?)\s*(?:s|sec|seconds)', txt)
            wait = float(m.group(1)) if m else 20.0
            log('RATE_LIMITED at %s wait %.0fs' % (job['key'], wait))
            retry.append((job, min(wait, 120.0)))
        else:
            log('FAIL %s :: %s' % (job['key'], txt[:200]))
            retry.append((job, 5.0))
    # rate_limited·일시 실패 재시도 (energy_exhausted 면 하지 않는다)
    for job, wait in retry:
        if STOPPED:
            break
        time.sleep(wait)
        if exists_ok(job['file']):
            continue
        r = call_images(job['prompt'], job['file'], job.get('edit_from'))
        if r['ok']:
            log('OK(retry) %s' % job['key'])
        elif r['code'] == 'energy_exhausted':
            log('ENERGY_EXHAUSTED at retry %s :: %s' % (job['key'], r['raw'][:200]))
            STOPPED = True
        elif r['code'] == 'rate_limited':
            time.sleep(min(r['wait'], 120.0))
            r2 = call_images(job['prompt'], job['file'], job.get('edit_from'))
            if r2['ok']:
                log('OK(retry2) %s' % job['key'])
            elif r2['code'] == 'energy_exhausted':
                log('ENERGY_EXHAUSTED at retry2 %s' % job['key'])
                STOPPED = True
            else:
                log('FAIL(retry2) %s :: %s' % (job['key'], r2['raw'][:200]))
        else:
            log('FAIL(retry) %s :: %s' % (job['key'], r['raw'][:200]))


def all_jobs():
    return C.story_jobs() + C.safety_jobs() + C.size_jobs()


def save_state(extra=None):
    jobs = all_jobs()
    pending = [j['key'] for j in jobs if not exists_ok(j['file'])]
    done = [j['key'] for j in jobs if exists_ok(j['file'])]
    data = {
        'at': time.strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'energy_exhausted' if STOPPED else ('complete' if not pending else 'partial'),
        'calls_this_run': CALLS,
        'done_count': len(done), 'pending_count': len(pending),
        'done': done, 'pending': pending,
    }
    if extra:
        data.update(extra)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return data


def main():
    args = sys.argv[1:]
    only = args[args.index('--only') + 1] if '--only' in args else None
    limit = int(args[args.index('--limit') + 1]) if '--limit' in args else None
    parallel = int(args[args.index('--parallel') + 1]) if '--parallel' in args else 2

    if '--list' in args:
        jobs = all_jobs()
        miss = [j['key'] for j in jobs if not exists_ok(j['file'])]
        print('missing %d / %d' % (len(miss), len(jobs)))
        print(' '.join(miss))
        return

    os.makedirs(IMG, exist_ok=True)
    jobs = all_jobs()
    if only:
        jobs = [j for j in jobs if j['group'] == only]
    jobs = [j for j in jobs if not exists_ok(j['file'])]

    started = time.time()
    log('START only=%s pending=%d parallel=%d' % (only, len(jobs), parallel))
    made = 0
    i = 0
    while i < len(jobs) and not STOPPED:
        job = jobs[i]
        if limit is not None and made >= limit:
            break
        if job['group'] == 'story':
            # cut0 먼저 → cut1·cut2 는 cut0 에 종속
            if job['index'] == 0:
                run_batch([job])
                i += 1
                if job['index'] == 0 and not STOPPED and exists_ok(job['file']):
                    made += 1
                # 같은 이야기의 cut1·cut2 를 묶음으로
                sibs = []
                while i < len(jobs) and jobs[i]['group'] == 'story' and jobs[i]['id'] == job['id']:
                    sibs.append(jobs[i]); i += 1
                if sibs and not STOPPED:
                    run_batch(sibs)
                    made += sum(1 for s in sibs if exists_ok(s['file']))
            else:
                # cut0 이 이미 있던 이야기의 남은 컷
                sibs = [job]; i += 1
                while i < len(jobs) and jobs[i]['group'] == 'story' and jobs[i]['id'] == job['id']:
                    sibs.append(jobs[i]); i += 1
                run_batch(sibs)
                made += sum(1 for s in sibs if exists_ok(s['file']))
        else:
            batch = jobs[i:i + parallel]
            i += len(batch)
            run_batch(batch)
            made += sum(1 for s in batch if exists_ok(s['file']))
    elapsed = int(time.time() - started)
    st = save_state({'elapsed_s': elapsed, 'only': only})
    log('SUMMARY status=%s calls=%d pending=%d elapsed=%ds' % (st['status'], CALLS, st['pending_count'], elapsed))
    if STOPPED:
        print('ENERGY_EXHAUSTED_STOP')


if __name__ == '__main__':
    main()
