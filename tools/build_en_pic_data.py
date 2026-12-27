# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 — 데이터·그림 번들 빌드.

입력
  - tools/en_pic300_content.py (300단어 매핑·프롬프트·혼동쌍·주제)
  - en-audio-e1..e6.js (기존 영어 단어 뜻·IPA·단계)
  - en-imgdata-e1/e23/e456.js (기존 영어 그림 81장 키)
  - imgdata-1..16.js (기존 국어 그림 451장 키)
  - mini-apps/clay-word-quiz-images/en-pic/pic_<word>.png (신규 69장 원본)
  - mini-apps/clay-word-quiz-images/<kx>.png (국어 아카이브 여분 원본)
출력
  - en-pic-data.js            window.CWQ_EN_PIC — 300단어 목록(활성) + pending(미생성)
  - en-imgdata-pic-1..4.js    window.CWQ_EN_PIC_IMG — 신규·여분 그림 WebP(360×360 q60) base64

실행: python3 tools/build_en_pic_data.py
"""
import base64
import io
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(APP))
sys.path.insert(0, HERE)
import en_pic300_content as C

SRC_IMG = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images')
SRC_NEW = os.path.join(SRC_IMG, 'en-pic')
SIZE = 360
QUALITY = 60
CHUNK = 20  # 그림 20장씩 분할 → en-imgdata-pic-N.js


def load_en_words():
    js = ''
    for f in ('en-audio-e1.js', 'en-audio-e2.js', 'en-audio-e3.js', 'en-audio-e4.js', 'en-audio-e5.js', 'en-audio-e6.js'):
        js += open(os.path.join(APP, f), encoding='utf-8').read() + '\n'
    import quickjs
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    ctx.eval(js)
    out = {}
    for sid in ('CWEN_AUDIO', 'CWEN_E2', 'CWEN_E3', 'CWEN_E4', 'CWEN_E5', 'CWEN_E6'):
        d = json.loads(ctx.eval('JSON.stringify(window.' + sid + ')'))
        for w, inf in d['words'].items():
            out[w] = {'ko': inf.get('ko', ''), 'ipa': inf.get('ipa', ''), 'stage': d['stage']}
    return out


def load_ko_keys():
    js = ''
    for i in range(1, 17):
        js += open(os.path.join(APP, 'imgdata-%d.js' % i), encoding='utf-8').read() + '\n'
    import quickjs
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    ctx.eval(js)
    return set(json.loads(ctx.eval('JSON.stringify(Object.keys(window.CWQ_IMG))')))


def load_en_img_keys():
    js = ''
    for f in ('en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js'):
        js += open(os.path.join(APP, f), encoding='utf-8').read() + '\n'
    import quickjs
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    ctx.eval(js)
    return set(json.loads(ctx.eval('JSON.stringify([...Object.keys(window.CWQ_EN_IMG||{}),...Object.keys(window.CWQ_EN_IMG23||{}),...Object.keys(window.CWQ_EN_IMG456||{})])')))


def topic_of(w):
    for t, arr in C.TOPIC_GROUPS.items():
        if w in arr:
            return t
    return '사물'


def main():
    enw = load_en_words()
    kokeys = load_ko_keys()
    enkeys = load_en_img_keys()
    img_bundle = {}  # key -> absolute path
    items = []
    pending = []
    errs = []
    used_en = set()
    used_ko = set()
    for tier, lst in C.TIERS:
        if len(lst) != 100:
            errs.append('%s count %d' % (tier, len(lst)))
        for w, img, src in lst:
            base = enw.get(w)
            if base:
                ko, ipa, stage = base['ko'], base['ipa'], base['stage']
            else:
                if w not in C.KO_WORDS:
                    errs.append('no meaning for ' + w)
                    continue
                ko, ipa = C.KO_WORDS[w]
                stage = None
            if src == 'en':
                used_en.add(img)
                if img not in enkeys:
                    errs.append('unknown en img ' + img)
            elif src == 'ko':
                used_ko.add(img)
                if img not in kokeys:
                    errs.append('unknown ko img ' + img)
            elif src == 'kx':
                raw = img[3:]
                p = None
                for ext in ('.png', '.jpg', '.jpeg'):
                    c = os.path.join(SRC_IMG, raw + ext)
                    if os.path.exists(c):
                        p = c
                        break
                if not p:
                    errs.append('missing kx raw ' + raw)
                else:
                    img_bundle[img] = p
            elif src == 'new':
                p = os.path.join(SRC_NEW, 'pic_' + w + '.png')
                if os.path.exists(p) and os.path.getsize(p) > 2000:
                    img_bundle[img] = p
                else:
                    pending.append(w)
                    continue  # 미생성 단어는 활성 목록에서 제외한다(정직한 수치)
            else:
                errs.append('bad src ' + src)
            items.append({
                'w': w, 'ko': ko, 'ipa': ipa, 'tier': tier, 'img': img, 'src': src,
                'st': stage, 'topic': topic_of(w),
            })
    if used_en != enkeys:
        errs.append('en images not all used: ' + str(sorted(enkeys - used_en)))
    allw = [it['w'] for it in items]
    if len(set(allw)) != len(allw):
        errs.append('duplicate words')
    if errs:
        print('ERRORS:')
        for e in errs:
            print('  -', e)
        sys.exit(1)

    tiers = {'easy': 0, 'mid': 0, 'hard': 0}
    for it in items:
        tiers[it['tier']] += 1

    # --- en-pic-data.js ---
    lines = ['/* 영어 그림 낱말 퀴즈 300단어 — tools/build_en_pic_data.py 생성 (en_pic300_content.py 원본) */',
             '/* 활성 단어 %d개 (easy %d · mid %d · hard %d) · 신규 그림 %d장 · 미생성 대기 %d개 */' % (
                 len(items), tiers['easy'], tiers['mid'], tiers['hard'],
                 sum(1 for k in img_bundle if k.startswith('pic_')), len(pending)),
             'window.CWQ_EN_PIC = {',
             '  "id": "en-pic300",',
             '  "total": %d,' % len(items),
             '  "tiers": %s,' % json.dumps(tiers),
             '  "pending": %s,' % json.dumps(pending, ensure_ascii=False),
             '  "near": %s,' % json.dumps([[a, b] for a, b in C.NEAR_PAIRS], ensure_ascii=False, separators=(',', ':')),
             '  "items": [']
    for i, it in enumerate(items):
        lines.append('    ' + json.dumps(it, ensure_ascii=False, separators=(',', ':')) + (',' if i < len(items) - 1 else ''))
    lines.append('  ]')
    lines.append('};')
    out, _ = os.path.splitext(os.path.join(APP, 'en-pic-data.js'))[0], None
    with open(out + '.js', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('wrote %s  %d bytes  items=%d pending=%d' % (out + '.js', os.path.getsize(out + '.js'), len(items), len(pending)))

    # --- en-imgdata-pic-N.js ---
    keys = sorted(k for k in img_bundle if k.startswith('pic_')) + sorted(k for k in img_bundle if not k.startswith('pic_'))
    old = [f for f in os.listdir(APP) if f.startswith('en-imgdata-pic-') and f.endswith('.js')]
    for f in old:
        os.remove(os.path.join(APP, f))
    chunks = [keys[i:i + CHUNK] for i in range(0, len(keys), CHUNK)]
    tot_raw = tot_b64 = 0
    for ci, chunk in enumerate(chunks, 1):
        outl = ['/* 영어 그림 낱말 퀴즈 신규·여분 클레이 그림 %d/%d (360×360 WebP q%d, tools/build_en_pic_data.py 생성) */' % (ci, len(chunks), QUALITY),
                'window.CWQ_EN_PIC_IMG = window.CWQ_EN_PIC_IMG || {};']
        for k in chunk:
            im = Image.open(img_bundle[k]).convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format='WEBP', quality=QUALITY, method=6)
            raw = buf.getvalue()
            tot_raw += len(raw)
            b64 = base64.b64encode(raw).decode('ascii')
            tot_b64 += len(b64)
            outl.append('window.CWQ_EN_PIC_IMG[%s]="data:image/webp;base64,%s";' % (json.dumps(k), b64))
        path = os.path.join(APP, 'en-imgdata-pic-%d.js' % ci)
        with open(path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(outl) + '\n')
        print('wrote %s  %d bytes  (%d images)' % (path, os.path.getsize(path), len(chunk)))
    print('images bundled: %d (webp raw %.1fKB, base64 %.1fKB)' % (len(keys), tot_raw / 1024, tot_b64 / 1024))
    # counts report
    from collections import Counter
    cnt = Counter((it['tier'], it['src']) for it in items)
    print('breakdown:')
    for t in ('easy', 'mid', 'hard'):
        print('  %-5s en=%d ko=%d kx=%d new=%d' % (t, cnt[(t, 'en')], cnt[(t, 'ko')], cnt[(t, 'kx')], cnt[(t, 'new')]))
    print('  TOTAL en=%d ko=%d kx=%d new=%d' % tuple(sum(cnt[(t, s)] for t in ('easy', 'mid', 'hard')) for s in ('en', 'ko', 'kx', 'new')))
    print('  ko 451 reuse unique keys: %d' % len(used_ko))


if __name__ == '__main__':
    main()
