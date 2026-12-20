# -*- coding: utf-8 -*-
"""말랑 낱말 퀴즈 v4.0 (1,000낱말) — 원천 데이터 빌드·검증.

v1.1 100 + v2.0 200 + v3.0 300 낱말은 **그대로 보존**하고, v4.0 신규 400낱말을 더한다.
  - 레벨: easy 334 / medium 333 / hard 333
  - 유형: vowel 220 · batchim 200 · morph 170 · tense 110 · sai 90 · loan 100 · pair 110
  - 카드: 계획 image 451 / context 549 (그림이 아직 없는 낱말은 문맥 카드로 내려 보낸다)

그림 파일이 없는 image 낱말은 빌드할 때 문맥 카드로 대체된다(rendersToday 참고).
그림을 나중에 만들면 같은 빌드가 자동으로 이미지 카드로 되돌린다.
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
from additions_v30_a import ADD_30A
from additions_v30_b import ADD_30B
from additions_v30_c import ADD_30C
from additions_v40_a import ADD_40A
from additions_v40_b import ADD_40B
from additions_v40_c import ADD_40C

CATS = ['vowel', 'batchim', 'tense', 'morph', 'sai', 'loan', 'pair']
LEVELS = ['easy', 'medium', 'hard']
OLD_ITEMS = list(words_v11.ITEMS) + list(ADD_A) + list(ADD_B) + list(ADD_30A) + list(ADD_30B) + list(ADD_30C)
NEW_ITEMS = list(ADD_40A) + list(ADD_40B) + list(ADD_40C)
ITEMS = OLD_ITEMS + NEW_ITEMS

TOTAL = 1000
EXPECT_LEVELS = {'easy': 334, 'medium': 333, 'hard': 333}
EXPECT_CATS = {'vowel': 220, 'batchim': 200, 'morph': 170, 'tense': 110, 'sai': 90, 'loan': 100, 'pair': 110}
EXPECT_NEW_CATS = {'vowel': 90, 'batchim': 75, 'morph': 65, 'tense': 45, 'sai': 35, 'loan': 40, 'pair': 50}
EXPECT_PLANNED_IMAGES = {'old': 336, 'new': 115, 'total': 451}
PENDING_PATH = os.path.join(TOOLS, 'pending-images-v40.json')


def img_path(iid):
    for ext in ('.png', '.jpg', '.jpeg', '.webp'):
        p = os.path.join(IMG_ARCHIVE, iid + ext)
        if os.path.exists(p):
            return p
    return None


def build_records():
    """(id, level, cat, answer, wrong, rule, tip, sentence, cardType) -> dict.

    cardType 이 'image' 인데 그림 파일이 없으면 'context' 로 내려 보낸다.
    """
    recs = []
    pending = []
    for (iid, level, cat, answer, wrong, rule, tip, sentence, card) in ITEMS:
        use_image = (card == 'image')
        if use_image and not img_path(iid):
            use_image = False
            pending.append(iid)
        r = {
            'id': iid, 'level': level, 'cat': cat,
            'answer': answer, 'wrong': wrong,
            'rule': rule, 'tip': tip, 'sentence': sentence,
            'cardType': 'image' if use_image else 'context',
        }
        if use_image:
            r['img'] = iid
        recs.append(r)
    return recs, pending


def base_records(items):
    out = []
    for (iid, level, cat, answer, wrong, rule, tip, sentence, card) in items:
        r = {'id': iid, 'level': level, 'cat': cat, 'answer': answer, 'wrong': wrong,
             'rule': rule, 'tip': tip, 'sentence': sentence, 'cardType': card}
        if card == 'image':
            r['img'] = iid
        out.append(r)
    return out


def validate(recs, pending, strict_cards=False):
    errs = []
    if len(ITEMS) != TOTAL or len(recs) != TOTAL:
        errs.append(f'count items={len(ITEMS)} recs={len(recs)}')
    ids = [r['id'] for r in recs]
    if len(set(ids)) != len(ids):
        errs.append('duplicate id ' + str([k for k, v in Counter(ids).items() if v > 1]))
    ans = [r['answer'] for r in recs]
    if len(set(ans)) != len(ans):
        errs.append('duplicate answer ' + str([k for k, v in Counter(ans).items() if v > 1]))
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
    if dict(lv) != EXPECT_LEVELS:
        errs.append(f'level counts {dict(lv)}')
    if dict(ct) != EXPECT_CATS:
        errs.append(f'cat counts {dict(ct)}')
    new_ct = Counter(r['cat'] for r in recs[600:])
    if dict(new_ct) != EXPECT_NEW_CATS:
        errs.append(f'new cat counts {dict(new_ct)}')
    new_lv = Counter(r['level'] for r in recs[600:])
    if dict(new_lv) != {'easy': 134, 'medium': 133, 'hard': 133}:
        errs.append(f'new level counts {dict(new_lv)}')
    planned_img = sum(1 for r in base_records(ITEMS) if r['cardType'] == 'image')
    if planned_img != EXPECT_PLANNED_IMAGES['total']:
        errs.append(f'planned image count {planned_img}')
    if cd['image'] != planned_img - len(pending):
        errs.append(f"image count {cd['image']} != planned {planned_img} - pending {len(pending)}")
    if cd['context'] + cd['image'] != TOTAL:
        errs.append('card sum broke')
    if strict_cards and pending:
        errs.append(f'pending images ({len(pending)}) in strict mode')
    # v1.1 + v2.0 + v3.0 600낱말 보존 확인 (계획 cardType·id·모든 필드 그대로)
    old = base_records(OLD_ITEMS)
    cur = {r['id']: r for r in recs}
    for o in old:
        c = cur.get(o['id'])
        if c is None:
            errs.append('v3.0 item missing: ' + o['id'])
            continue
        if o['cardType'] == 'image' and o['id'] in pending:
            # 아직 그림이 없을 때만: 계획은 image, 실제는 context
            cc = dict(c)
            if cc.get('cardType') == 'context' and 'img' not in cc:
                cc['cardType'] = 'image'
                cc['img'] = o['id']
                if cc == o:
                    continue
        if c != o:
            errs.append('v3.0 item changed: ' + o['id'])
    if errs:
        print('VALIDATION ERRORS:', *errs, sep='\n  ')
        sys.exit(1)
    print('validation OK: %d items | %s | %s | %s' % (len(recs), dict(lv), dict(ct), dict(cd)))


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


# 451장 기준 base64 총량이 예산 안에 들도록 360px WebP q50 으로 인코딩한다.
def build_imgdata(recs, size=360, quality=50, per_file=30):
    from PIL import Image
    img_ids = [r['img'] for r in recs if r['cardType'] == 'image']
    for fn in os.listdir(APP):
        if fn.startswith('imgdata-') and fn.endswith('.js'):
            os.remove(os.path.join(APP, fn))
    files = []
    total_raw = total_b64 = 0
    missing = []
    for start in range(0, len(img_ids), per_file):
        chunk = img_ids[start:start + per_file]
        n = start // per_file + 1
        out = ['window.CWQ_IMG=window.CWQ_IMG||{};']
        for iid in chunk:
            src = img_path(iid)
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
    recs, pending = build_records()
    strict = '--strict' in sys.argv
    validate(recs, pending, strict_cards=strict)
    if pending:
        print('PENDING IMAGES (rendered as context): %d ->' % len(pending), ', '.join(pending))
        with open(PENDING_PATH, 'w', encoding='utf-8') as f:
            json.dump(pending, f, ensure_ascii=False, indent=1)
    elif os.path.exists(PENDING_PATH):
        os.remove(PENDING_PATH)
    with open(os.path.join(APP, 'docs', 'words-v40.json'), 'w', encoding='utf-8') as f:
        json.dump(recs, f, ensure_ascii=False, indent=1)
    with open(os.path.join(TOOLS, 'questions_literal.js.txt'), 'w', encoding='utf-8') as f:
        f.write(emit_js(recs))
    if '--no-img' not in sys.argv:
        _, missing = build_imgdata(recs)
        if missing:
            sys.exit(2)


if __name__ == '__main__':
    main()
