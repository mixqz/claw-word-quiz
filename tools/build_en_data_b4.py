# -*- coding: utf-8 -*-
"""Phase B-4: 기존 en-audio-e1..e6.js 에 신규 단어·쌍·문항·문장을 덧붙이는 빌더.

- backup_b4/en-audio-e*.js (B-3 원본) 를 입력으로 읽는다 — 여러 번 실행해도 결과가 같다.
- 기존 339단어·쌍·문항·음소·문장·skillLabels 항목은 값·순서 그대로 두고 새 항목만 뒤에 추가한다.
- title·duration 만 새 값으로 바꾼다.
- 스프라이트 인덱스(en_sprite_e*_index.json)의 신규 클립 타임스탬프를 읽는다.

실행: python3 mini-apps/clay-word-quiz-tools/build_en_data_b4.py
출력: mini-apps/clay-word-quiz/en-audio-e1..e6.js
      mini-apps/clay-word-quiz-tools/b4_old_manifest.json (기존 항목 해시 — 불변 검증용)
"""
import hashlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b2_content as C2
import b3_content as C3
import b4_content as B4

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
BACKUP = os.path.join(TOOLS, 'backup_b4')

VOWELS = 'aeiou'
VAR_NAME = {'E1': 'CWEN_AUDIO', 'E2': 'CWEN_E2', 'E3': 'CWEN_E3', 'E4': 'CWEN_E4', 'E5': 'CWEN_E5', 'E6': 'CWEN_E6'}

PATTERN_GUIDE = {}
PATTERN_KIND = {}
for _g, _kind in ((C3.MAGIC_GUIDE, 'magic'), (C3.R_GUIDE, 'r'), (C3.TEAM_GUIDE, 'team')):
    for _k, _v in _g.items():
        PATTERN_GUIDE[_k] = _v
        PATTERN_KIND[_k] = 'silent' if _k in ('kn', 'wr', 'mb') else _kind

LETTER_JOSA = {
    'b': '는', 'c': '는', 'd': '는', 'f': '는', 'g': '는', 'h': '는', 'j': '는', 'k': '는',
    'l': '은', 'm': '은', 'n': '은', 'p': '는', 'r': '은', 's': '는', 't': '는', 'v': '는',
    'w': '는', 'x': '는', 'y': '는', 'z': '는',
}


def canon(o):
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def sha(o):
    return hashlib.sha256(canon(o).encode('utf-8')).hexdigest()


def ensure_backup():
    os.makedirs(BACKUP, exist_ok=True)
    for st in ('e1', 'e2', 'e3', 'e4', 'e5', 'e6'):
        src = os.path.join(APP, 'en-audio-%s.js' % st)
        dst = os.path.join(BACKUP, 'en-audio-%s.js' % st)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)


def load_base(stage):
    st = stage.lower()
    s = open(os.path.join(BACKUP, 'en-audio-%s.js' % st), encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex(';')])


def load_index(stage):
    return json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index.json' % stage.lower()), encoding='utf-8'))


def pos_name(d, a):
    if d == 0:
        return '첫소리'
    if d == len(a) - 1:
        return '끝소리'
    return '가운데 소리'


def make_word_entry(stage, w, info, seg):
    if stage == 'E1':
        d = {'ko': info['ko'], 'ipa': info['ipa'], 'vowel': info['vowel']}
        d['vowelIdx'] = w.find(info['vowel'])
        d['start'] = seg['start']
        d['end'] = seg['end']
        return d
    if stage == 'E2':
        d = {'ko': info['ko'], 'ipa': info['ipa'], 'vowel': info['vowel']}
        if info.get('img'):
            d['img'] = info['img']
        d['vowelIdx'] = w.find(info['vowel'])
        d['start'] = seg['start']
        d['end'] = seg['end']
        return d
    if stage == 'E3':
        vowel = [ch for ch in w if ch in VOWELS][0]
        d = {'ko': info['ko'], 'ipa': info['ipa'], 'pattern': info['pattern']}
        if info.get('img'):
            d['img'] = info['img']
        d['vowel'] = vowel
        d['vowelIdx'] = w.find(vowel)
        d['start'] = seg['start']
        d['end'] = seg['end']
        return d
    # E4/E5/E6 — b3_content.apply_defaults 와 같은 메타
    wd = C3.apply_defaults(stage, {w: dict(info)})
    d = dict(wd[w])
    if stage == 'E4' and 'img' in d:
        pass
    d['vowelIdx'] = d['vowelIdx']
    d["vowel"] = w[d['vowelIdx']]
    d['start'] = seg['start']
    d['end'] = seg['end']
    return d


def build_pairs_e1(data, new_words, idx):
    old_pairs = data['pairs']
    old_q = data['questions']
    base_n = len(old_pairs)
    words = data['words']
    for i, (a, b) in enumerate(B4.E1_PAIRS):
        diffs = [k for k in range(3) if a[k] != b[k]]
        assert len(diffs) == 1, (a, b)
        d = diffs[0]
        focus = 'vowel' if d == 1 else 'consonant'
        if focus == 'vowel':
            va, vb = words[a]['vowel'], words[b]['vowel']
            ga, gb = C2.VOWEL_GUIDE[va], C2.VOWEL_GUIDE[vb]
            skill = va + '-' + vb
            label = va + ' ↔ ' + vb
            rule = ('가운데 모음이 달라요. %s의 %s는 %s(%s), %s의 %s는 %s(%s)예요.' %
                    (a, va, ga['ipa'], ga['hint'], b, vb, gb['ipa'], gb['hint']))
        else:
            ca, cb = a[d], b[d]
            pos = '첫소리' if d == 0 else '끝소리'
            ga, gb = C2.CONSONANT_GUIDE[ca], C2.CONSONANT_GUIDE[cb]
            skill = ca + '-' + cb
            label = ca + ' ↔ ' + cb
            rule = ('%s가 달라요. %s의 %s%s %s(%s), %s의 %s%s %s(%s)예요.' %
                    (pos, a, ca, LETTER_JOSA.get(ca, '는'), ga['ipa'], ga['hint'],
                     b, cb, LETTER_JOSA.get(cb, '는'), gb['ipa'], gb['hint']))
        pid = 'p%02d' % (base_n + i + 1)
        data['skillLabels'].setdefault(skill, label)
        data['pairs'].append({'id': pid, 'a': a, 'b': b, 'diff': d, 'focus': focus,
                              'skill': skill, 'skillLabel': label, 'preview': False, 'rule': rule})
        for target, other in ((a, b), (b, a)):
            data['questions'].append({'id': pid + ':' + target, 'pairId': pid, 'target': target, 'other': other,
                                      'skill': skill, 'diff': d, 'focus': focus})


def build_pairs_e2e3(stage, data, idx):
    crules = B4.STAGES[stage]['crules']
    base_n = len(data['pairs'])
    prefix = 'e2p%02d' if stage == 'E2' else 'e3p%02d'
    allw = dict(data['words'])
    allw.update(data.get('extras', {}))
    for i, (a, b, kind) in enumerate(B4.STAGES[stage]['pairs']):
        pid = prefix % (base_n + i + 1)
        k, d, focus, det = C2.pivot(a, b)
        if kind == 'contrast':
            skill = '%s:cx:%s-%s' % (stage, a, b)
            label = a + ' ↔ ' + b
            rule = crules.get((a, b)) or crules.get((b, a))
            if not rule:
                raise SystemExit('missing contrast rule %s %s/%s' % (stage, a, b))
            focus_len = 0
            diff = -1
        else:
            if k != 'minimal':
                raise SystemExit('%s pair %s/%s not minimal (%s)' % (stage, a, b, k))
            diff = d
            focus_len = 2 if focus == 'digraph' else 1
            if focus == 'vowel':
                va, vb = det
                ga, gb = C2.VOWEL_GUIDE[va], C2.VOWEL_GUIDE[vb]
                skill = '%s:%s-%s' % (stage, va, vb)
                label = va + ' ↔ ' + vb
                rule = ('모음 소리가 달라요. %s의 %s는 %s(%s), %s의 %s는 %s(%s)예요.' %
                        (a, va, ga['ipa'], ga['hint'], b, vb, gb['ipa'], gb['hint']))
            elif focus == 'digraph':
                ga, gb = det
                da, db = C2.DIGRAPH_GUIDE[ga], C2.DIGRAPH_GUIDE[gb]
                skill = '%s:%s-%s' % (stage, ga, gb)
                label = ga + ' ↔ ' + gb
                rule = ('%s소리가 달라요. %s의 %s는 %s(%s), %s의 %s는 %s(%s)예요.' %
                        ('첫' if diff == 0 else '가운데 ', a, ga, da['ipa'], da['hint'],
                         b, gb, db['ipa'], db['hint']))
            else:
                ca, cb = det
                ga, gb = C2.CONSONANT_GUIDE[ca], C2.CONSONANT_GUIDE[cb]
                pos = '첫소리' if diff == 0 else ('끝소리' if diff == len(a) - 1 else '가운데 소리')
                skill = '%s:%s-%s' % (stage, ca, cb)
                label = ca + ' ↔ ' + cb
                rule = ('%s가 달라요. %s의 %s%s %s(%s), %s의 %s%s %s(%s)예요.' %
                        (pos, a, ca, C2.LETTER_JOSA.get(ca, '는'), ga['ipa'], ga['hint'],
                         b, cb, C2.LETTER_JOSA.get(cb, '는'), gb['ipa'], gb['hint']))
        data['skillLabels'].setdefault(skill, label)
        pair = {'id': pid, 'a': a, 'b': b, 'kind': kind, 'diff': diff, 'focus': focus,
                'focusLen': focus_len, 'skill': skill, 'skillLabel': label, 'rule': rule}
        data['pairs'].append(pair)
        for target, other in ((a, b), (b, a)):
            data['questions'].append({'id': pid + ':' + target, 'pairId': pid, 'target': target, 'other': other,
                                      'skill': skill, 'diff': diff, 'focus': focus, 'focusLen': focus_len,
                                      'kind': kind})


def build_pairs_e456(stage, data, idx):
    crules = B4.STAGES[stage]['crules']
    base_n = len(data['pairs'])
    allw = dict(data['words'])
    allw.update(data.get('extras', {}))
    for i, (a, b, kind) in enumerate(B4.STAGES[stage]['pairs']):
        pid = '%sp%02d' % (stage.lower(), base_n + i + 1)
        ia, ib = allw[a], allw[b]
        if kind == 'minimal':
            diffs = [k for k in range(len(a)) if a[k] != b[k]]
            diff = diffs[0]
            ca, cb = a[diff], b[diff]
            if ca in VOWELS and cb in VOWELS and ia.get('pattern') and ib.get('pattern'):
                focus = 'magic' if stage == 'E4' else 'pattern'
                focusLen = 1
                ga = PATTERN_GUIDE[ia['pkey']]; gb = PATTERN_GUIDE[ib['pkey']]
                pa, pb = ia['pattern'], ib['pattern']
                skill = '%s:%s-%s' % (stage, ia['pkey'], ib['pkey'])
                label = '%s ↔ %s' % (pa, pb)
                rule = ('%s의 %s는 %s(%s), %s의 %s는 %s(%s) — 모음 소리가 달라요.' %
                        (a, pa, ga['ipa'], ga['hint'], b, pb, gb['ipa'], gb['hint']))
            else:
                focus = 'consonant'; focusLen = 1
                ga = C2.CONSONANT_GUIDE[ca.lower()]; gb = C2.CONSONANT_GUIDE[cb.lower()]
                pn = pos_name(diff, a)
                skill = '%s:%s-%s' % (stage, ca.lower(), cb.lower())
                label = '%s ↔ %s' % (ca.lower(), cb.lower())
                rule = ('%s가 달라요. %s의 %s%s %s(%s), %s의 %s%s %s(%s)예요.' %
                        (pn, a, ca, C2.LETTER_JOSA.get(ca.lower(), '는'), ga['ipa'], ga['hint'],
                         b, cb, C2.LETTER_JOSA.get(cb.lower(), '는'), gb['ipa'], gb['hint']))
        elif kind == 'contrast':
            diff = -1; focus = 'contrast'; focusLen = 0
            skill = '%s:cx:%s-%s' % (stage, a, b)
            label = '%s ↔ %s' % (a, b)
            rule = crules.get((a, b)) or crules.get((b, a))
            if not rule:
                ga = PATTERN_GUIDE[ia['pkey']]; gb = PATTERN_GUIDE[ib['pkey']]
                rule = ('%s의 %s는 %s(%s), %s의 %s는 %s(%s) — 소리를 비교해 봐요.' %
                        (a, ia['pattern'], ga['ipa'], ga['hint'], b, ib['pattern'], gb['ipa'], gb['hint']))
        else:
            raise SystemExit('unknown kind ' + kind)
        data['skillLabels'].setdefault(skill, label)
        pair = {'id': pid, 'a': a, 'b': b, 'kind': kind, 'diff': diff, 'focus': focus,
                'focusLen': focusLen, 'skill': skill, 'skillLabel': label, 'rule': rule}
        data['pairs'].append(pair)
        for target, other in ((a, b), (b, a)):
            data['questions'].append({'id': pid + ':' + target, 'pairId': pid, 'target': target, 'other': other,
                                      'skill': skill, 'diff': diff, 'focus': focus, 'focusLen': focusLen,
                                      'kind': kind})


def build_sentences(stage, data, idx):
    base_n = len(data['sentences'])
    for i, s in enumerate(B4.STAGES[stage]['sentences']):
        seg = idx['sentences'][s['id']]
        tokens = s['text'].split(' ')
        assert tokens[s['blankIdx']].rstrip('.') == s['answer'], (s['id'], tokens[s['blankIdx']], s['answer'])
        tail = tokens[s['blankIdx']][len(s['answer']):]
        disp = tokens[:]
        disp[s['blankIdx']] = '___' + tail
        s2 = dict(s)
        s2['display'] = ' '.join(disp)
        s2['no'] = base_n + i + 1
        if stage == 'E1':
            s2['skill'] = 'sent'
            s2['label'] = '문장 ' + str(base_n + i + 1)
        else:
            s2['skill'] = stage + ':sent'
            s2['label'] = stage + ' 문장 ' + str(base_n + i + 1)
        s2['start'] = seg['start']
        s2['end'] = seg['end']
        data['sentences'].append(s2)


def build_stage(stage):
    data = load_base(stage)
    idx = load_index(stage)
    new_words = B4.STAGES[stage]['new']
    # 기존 키 순서 보존 + 신규 단어 뒤에 추가
    for w, info in new_words.items():
        data['words'][w] = make_word_entry(stage, w, info, idx['words'][w])
    if stage == 'E1':
        build_pairs_e1(data, new_words, idx)
    elif stage in ('E2', 'E3'):
        build_pairs_e2e3(stage, data, idx)
    else:
        build_pairs_e456(stage, data, idx)
    build_sentences(stage, data, idx)
    data['title'] = B4.STAGES[stage]['title']
    data['duration'] = idx['duration']

    out = ('/* Phase B-4: %s — %d단어 · 짝꿍 %d · %d쌍 · 음소 %d · 문장 %d (tools/build_en_data_b4.py 생성) */\n'
           % (stage, len(data['words']), len(data.get('extras', {})), len(data['pairs']),
              len(data['phonemes']), len(data['sentences'])))
    out += 'window.%s = ' % VAR_NAME[stage] + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-%s.js' % stage.lower())
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d words + %d extras, %d pairs, %d questions, %d phonemes, %d sentences)' % (
        path, os.path.getsize(path), len(data['words']), len(data.get('extras', {})), len(data['pairs']),
        len(data['questions']), len(data['phonemes']), len(data['sentences'])))


def write_manifest():
    man = {}
    for stage in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        base = load_base(stage)
        m = {'words': {}, 'pairs': {}, 'questions': {}, 'phonemes': {}, 'sentences': {}, 'skillLabels': {}}
        for w, v in base['words'].items():
            m['words'][w] = sha(v)
        for p in base['pairs']:
            m['pairs'][p['id']] = sha(p)
        for q in base['questions']:
            m['questions'][q['id']] = sha(q)
        for ph in base['phonemes']:
            m['phonemes'][ph['id']] = sha(ph)
        for s in base['sentences']:
            m['sentences'][s['id']] = sha(s)
        for k, v in base['skillLabels'].items():
            m['skillLabels'][k] = v
        m['extras'] = {w: sha(v) for w, v in base.get('extras', {}).items()}
        man[stage] = m
    path = os.path.join(TOOLS, 'b4_old_manifest.json')
    json.dump(man, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote manifest', path,
          {st: {k: len(man[st][k]) for k in ('words', 'pairs', 'questions', 'sentences')} for st in man})


def main():
    ensure_backup()
    errs = B4.validate()
    if errs:
        raise SystemExit('content errors: ' + json.dumps(errs, ensure_ascii=False))
    write_manifest()
    for st in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        build_stage(st)


if __name__ == '__main__':
    main()
