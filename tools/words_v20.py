# -*- coding: utf-8 -*-
"""말랑 낱말 퀴즈 v2.0 (300낱말) — 원천 데이터 빌드·검증.

v1.1 100낱말(words_v11.ITEMS)은 그대로 보존하고, v2.0 신규 200낱말을 더한다.
  - 레벨: easy 100 / medium 100 / hard 100
  - 유형: vowel 65 · batchim 65 · morph 50 · tense 30 · sai 30 · loan 30 · pair 30
  - 카드: image 186 / context 114
"""
import base64
import io
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
IMG_ARCHIVE = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images')
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
sys.path.insert(0, TOOLS)

import words_v11
from additions_v20_a import ADD_A
from additions_v20_b import ADD_B

CATS = ['vowel', 'batchim', 'tense', 'morph', 'sai', 'loan', 'pair']
LEVELS = ['easy', 'medium', 'hard']
ITEMS = list(words_v11.ITEMS) + list(ADD_A) + list(ADD_B)


def build_records():
    recs = []
    for (iid, level, cat, answer, wrong, rule, tip, sentence, card) in ITEMS:
        r = {
            'id': iid, 'level': level, 'cat': cat,
            'answer': answer, 'wrong': wrong,
            'rule': rule, 'tip': tip, 'sentence': sentence,
            'cardType': card,
        }
        if card == 'image':
            r['img'] = iid
        recs.append(r)
    return recs


def validate(recs):
    errs = []
    if len(recs) != 300:
        errs.append(f'count={len(recs)}')
    ids = [r['id'] for r in recs]
    if len(set(ids)) != len(ids):
        dups = [k for k, v in Counter(ids).items() if v > 1]
        errs.append(f'duplicate id {dups}')
    ans = [r['answer'] for r in recs]
    if len(set(ans)) != len(ans):
        dups = [k for k, v in Counter(ans).items() if v > 1]
        errs.append(f'duplicate answer {dups}')
    for r in recs:
        if r['answer'] == r['wrong']:
            errs.append('answer==wrong ' + r['id'])
        if r['cat'] not in CATS:
            errs.append('bad cat ' + r['id'])
        if r['level'] not in LEVELS:
            errs.append('bad level ' + r['id'])
        for f in ('rule', 'tip', 'sentence'):
            if not r.get(f) or not str(r[f]).strip():
                errs.append(f'missing {f} ' + r['id'])
        if r['cardType'] not in ('image', 'context'):
            errs.append('bad cardType ' + r['id'])
        if '___' not in r['sentence']:
            errs.append('no blank ' + r['id'])
        if r['cardType'] == 'image' and r.get('img') != r['id']:
            errs.append('bad img ' + r['id'])
        if r['cardType'] == 'context' and 'img' in r:
            errs.append('img on context ' + r['id'])
        if '밝은' in r['tip'] or '어두운' in r['tip'] or "'ㅐ'를 써요" in r['tip']:
            errs.append('sound myth ' + r['id'])
        if len(r['tip']) > 110:
            errs.append(f"tip too long {r['id']} ({len(r['tip'])})")
        if len(r['sentence']) > 80:
            errs.append(f"sentence too long {r['id']} ({len(r['sentence'])})")
    lv = Counter(r['level'] for r in recs)
    ct = Counter(r['cat'] for r in recs)
    cd = Counter(r['cardType'] for r in recs)
    for k in LEVELS:
        if lv[k] != 100:
            errs.append(f'level {k}={lv[k]}')
    if dict(ct) != {'vowel': 65, 'batchim': 65, 'morph': 50, 'tense': 30, 'sai': 30, 'loan': 30, 'pair': 30}:
        errs.append(f'cat counts {dict(ct)}')
    if cd != {'image': 186, 'context': 114}:
        errs.append(f'cardType counts {dict(cd)}')
    # v1.1 100개 id/내용 보존 확인
    v11_recs = build_v11_records()
    cur = {r['id']: r for r in recs}
    for old in v11_recs:
        if cur.get(old['id']) != old:
            errs.append('v1.1 item changed: ' + old['id'])
    if errs:
        print('VALIDATION ERRORS:', *errs, sep='\n  ')
        sys.exit(1)
    print('validation OK: 300 items |', dict(lv), '|', dict(ct), '|', dict(cd))


def build_v11_records():
    out = []
    for (iid, level, cat, answer, wrong, rule, tip, sentence, card) in words_v11.ITEMS:
        r = {'id': iid, 'level': level, 'cat': cat, 'answer': answer, 'wrong': wrong,
             'rule': rule, 'tip': tip, 'sentence': sentence, 'cardType': card}
        if card == 'image':
            r['img'] = iid
        out.append(r)
    return out


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def emit_js(recs):
    lines = []
    for r in recs:
        parts = [
            f"id: {js_str(r['id'])}",
            f"level: {js_str(r['level'])}",
            f"cat: {js_str(r['cat'])}",
            f"answer: {js_str(r['answer'])}",
            f"wrong: {js_str(r['wrong'])}",
            f"rule: {js_str(r['rule'])}",
            f"tip: {js_str(r['tip'])}",
            f"sentence: {js_str(r['sentence'])}",
            f"cardType: {js_str(r['cardType'])}",
        ]
        if r['cardType'] == 'image':
            parts.append(f"img: {js_str(r['img'])}")
        lines.append('    { ' + ', '.join(parts) + ' }')
    return '[\n' + ',\n'.join(lines) + '\n  ]'


def build_imgdata(recs, size=360, quality=72, per_file=30):
    from PIL import Image
    img_ids = [r['img'] for r in recs if r['cardType'] == 'image']
    for fn in os.listdir(APP):
        if fn.startswith('imgdata-') and fn.endswith('.js'):
            os.remove(os.path.join(APP, fn))
    files = []
    total_raw = 0
    total_b64 = 0
    missing = []
    for start in range(0, len(img_ids), per_file):
        chunk = img_ids[start:start + per_file]
        n = start // per_file + 1
        out = ['window.CWQ_IMG=window.CWQ_IMG||{};']
        for iid in chunk:
            src = None
            for ext in ('.jpg', '.png', '.jpeg', '.webp'):
                p = os.path.join(IMG_ARCHIVE, iid + ext)
                if os.path.exists(p):
                    src = p
                    break
            if not src:
                missing.append(iid)
                continue
            im = Image.open(src).convert('RGB').resize((size, size), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format='WEBP', quality=quality, method=6)
            raw = buf.getvalue()
            b64 = base64.b64encode(raw).decode('ascii')
            total_raw += len(raw)
            total_b64 += len(b64)
            out.append(f'window.CWQ_IMG[{json.dumps(iid)}]="data:image/webp;base64,{b64}";')
        path = os.path.join(APP, f'imgdata-{n}.js')
        with open(path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(out) + '\n')
        files.append((f'imgdata-{n}.js', os.path.getsize(path)))
    if missing:
        print('MISSING IMAGES (%d):' % len(missing), ', '.join(missing))
    print(f'imgdata written: {len(img_ids) - len(missing)} images in {len(files)} files, '
          f'raw {total_raw/1024:.1f}KB, base64 {total_b64/1024:.1f}KB')
    for fn, sz in files:
        print('  ', fn, f'{sz/1024:.1f}KB')
    return img_ids, missing


def main():
    recs = build_records()
    validate(recs)
    with open(os.path.join(APP, 'docs', 'words-v20.json'), 'w', encoding='utf-8') as f:
        json.dump(recs, f, ensure_ascii=False, indent=1)
    with open(os.path.join(TOOLS, 'questions_literal.js.txt'), 'w', encoding='utf-8') as f:
        f.write(emit_js(recs))
    if '--no-img' not in sys.argv:
        _, missing = build_imgdata(recs)
        if missing and '--allow-missing' not in sys.argv:
            sys.exit(2)


if __name__ == '__main__':
    main()
