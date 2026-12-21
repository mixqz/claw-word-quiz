# -*- coding: utf-8 -*-
"""Phase B-3: E4 · E5 · E6 · HW 데이터(en-audio-e4.js · e5 · e6 · hw) 생성기.

입력: en_sprite_<stage>_index.json + b3_content.py 원장
출력: mini-apps/clay-word-quiz/en-audio-e4.js  — window.CWEN_E4
      en-audio-e5.js — window.CWEN_E5
      en-audio-e6.js — window.CWEN_E6
      en-audio-hw.js — window.CWEN_HW
기존 en-audio-e0.js / e1.js / e2.js / e3.js 는 그대로 둔다.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b3_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')

VOWELS = 'aeiou'

PATTERN_GUIDE = {}
PATTERN_KIND = {}
for _g, _kind in ((C.MAGIC_GUIDE, 'magic'), (C.R_GUIDE, 'r'), (C.TEAM_GUIDE, 'team')):
    for _k, _v in _g.items():
        PATTERN_GUIDE[_k] = _v
        PATTERN_KIND[_k] = 'silent' if _k in ('kn', 'wr', 'mb') else _kind

STAGE_TITLE = {
    'E4': 'E4 매직 E · 장모음 (60단어)',
    'E5': 'E5 R-조절 모음 (55단어)',
    'E6': 'E6 모음팀·이중모음·묵음 (74단어)',
}


def load_index(stage):
    return json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index.json' % stage.lower()), encoding='utf-8'))


def pattern_text(info):
    """표시용 패턴 문자열 (E4 는 a_e, E5/E6 은 ar·ow·oo·igh …)."""
    return info['pattern']


def pos_name(d, a):
    if d == 0:
        return '첫소리'
    if d == len(a) - 1:
        return '끝소리'
    return '가운데 소리'


def stage_data(stage):
    idx = load_index(stage)
    words_src, extras_src, pairs_src, crules, guide, sents_src, sight, phs_src = C._pair_pool(stage)
    wd = C.apply_defaults(stage, words_src)

    words = {}
    for w, info in wd.items():
        seg = idx['words'][w]
        d = dict(info)
        d['vowel'] = w[d['vowelIdx']]
        d['vowelIdx'] = d['vowelIdx']
        d['start'] = seg['start']
        d['end'] = seg['end']
        d.pop('isExtra', None)
        words[w] = d

    extras = {}
    for w, info in extras_src.items():
        seg = idx['extras'][w]
        d = dict(info)
        d['vowelIdx'] = w.find(d['vowel'])
        d['start'] = seg['start']
        d['end'] = seg['end']
        d['extra'] = True
        extras[w] = d

    all_w = {}
    all_w.update(words)
    all_w.update(extras)

    skill_labels = {}
    pairs = []
    questions = []
    for i, (a, b, kind) in enumerate(pairs_src):
        pid = '%sp%02d' % (stage.lower(), i + 1)
        ia, ib = all_w[a], all_w[b]
        if kind == 'magic':
            short_w, magic_w = (b, a) if (a in words) else (a, b)
            im, ish = all_w[magic_w], all_w[short_w]
            pat = im['pattern']
            g = guide[pat]
            vg = C.C2.VOWEL_GUIDE[ish['vowel']]
            diff = -1; focus = 'magic'; focusLen = 0
            skill = '%s:m-%s' % (stage, pat)
            label = '%s 매직 E' % pat
            rule = ('%s의 %s는 짧게 %s(%s), %s의 %s는 길게 %s(%s) — 맨 끝 e는 소리가 없어요.'
                    % (short_w, ish['vowel'], vg['ipa'], vg['hint'], magic_w, pat, g['ipa'], g['hint']))
        elif kind == 'minimal':
            diffs = [k for k in range(len(a)) if a[k] != b[k]]
            diff = diffs[0]
            ca, cb = a[diff], b[diff]
            if ca in VOWELS and cb in VOWELS and ia.get('pattern') and ib.get('pattern'):
                focus = 'magic' if stage == 'E4' else 'pattern'
                focusLen = 1
                ga = PATTERN_GUIDE[ia['pkey']]; gb = PATTERN_GUIDE[ib['pkey']]
                pa, pb = pattern_text(ia), pattern_text(ib)
                skill = '%s:%s-%s' % (stage, ia['pkey'], ib['pkey'])
                label = '%s ↔ %s' % (pa, pb)
                rule = ('%s의 %s는 %s(%s), %s의 %s는 %s(%s) — 모음 소리가 달라요.'
                        % (a, pa, ga['ipa'], ga['hint'], b, pb, gb['ipa'], gb['hint']))
            else:
                focus = 'consonant'; focusLen = 1
                ga = C.C2.CONSONANT_GUIDE[ca]; gb = C.C2.CONSONANT_GUIDE[cb]
                pn = pos_name(diff, a)
                skill = '%s:%s-%s' % (stage, ca, cb)
                label = '%s ↔ %s' % (ca, cb)
                rule = ('%s가 달라요. %s의 %s%s %s(%s), %s의 %s%s %s(%s)예요.'
                        % (pn, a, ca, C.C2.LETTER_JOSA.get(ca, '는'), ga['ipa'], ga['hint'],
                           b, cb, C.C2.LETTER_JOSA.get(cb, '는'), gb['ipa'], gb['hint']))
        else:  # contrast
            diff = -1; focus = 'contrast'; focusLen = 0
            skill = '%s:cx:%s-%s' % (stage, a, b)
            label = '%s ↔ %s' % (a, b)
            rule = crules.get((a, b)) or crules.get((b, a))
            if not rule:
                ga = PATTERN_GUIDE[ia['pkey']]; gb = PATTERN_GUIDE[ib['pkey']]
                rule = ('%s의 %s는 %s(%s), %s의 %s는 %s(%s) — 소리를 비교해 봐요.'
                        % (a, pattern_text(ia), ga['ipa'], ga['hint'], b, pattern_text(ib), gb['ipa'], gb['hint']))
        skill_labels.setdefault(skill, label)
        pair = {'id': pid, 'a': a, 'b': b, 'kind': kind, 'diff': diff, 'focus': focus,
                'focusLen': focusLen, 'skill': skill, 'skillLabel': label, 'rule': rule}
        pairs.append(pair)
        for target, other in ((a, b), (b, a)):
            questions.append({'id': pid + ':' + target, 'pairId': pid, 'target': target, 'other': other,
                              'skill': skill, 'diff': diff, 'focus': focus, 'focusLen': focusLen,
                              'kind': kind})

    phonemes = []
    for ph in phs_src:
        k = ph['letter']
        seg = idx['phonemes'][k]
        ph2 = dict(ph)
        ph2['id'] = k
        ph2['skill'] = '%s:gpc-%s' % (stage, k)
        ph2['label'] = '%s %s · %s' % (k, ph['ipa'], ph['cue'])
        if 'cueStart' not in ph2:
            ph2['cueStart'] = ph2['cue'].find(ph.get('pattern', k))
            ph2['cueLen'] = len(ph.get('pattern', k)) if 'cueLen' not in ph2 else ph2['cueLen']
        if 'cueLen' not in ph2:
            ph2['cueLen'] = 1
        ph2['start'] = seg['start']
        ph2['end'] = seg['end']
        phonemes.append(ph2)
        skill_labels[ph2['skill']] = '%s %s · %s' % (k, ph['ipa'], ph['cue'])

    sentences = []
    for i, s in enumerate(sents_src):
        seg = idx['sentences'][s['id']]
        tokens = s['text'].split(' ')
        assert tokens[s['blankIdx']].rstrip('.') == s['answer'], (s['id'], tokens[s['blankIdx']], s['answer'])
        tail = tokens[s['blankIdx']][len(s['answer']):]
        disp = tokens[:]
        disp[s['blankIdx']] = '___' + tail
        s2 = dict(s)
        s2['display'] = ' '.join(disp)
        s2['no'] = i + 1
        s2['skill'] = stage + ':sent'
        s2['label'] = stage + ' 문장 ' + str(i + 1)
        s2['start'] = seg['start']
        s2['end'] = seg['end']
        sentences.append(s2)
    skill_labels[stage + ':sent'] = stage + ' 짧은 문장'

    data = {
        'id': stage.lower() + '-full', 'stage': stage, 'title': STAGE_TITLE[stage],
        'file': idx['file'], 'voice': idx['voice'], 'sampleRate': idx['sampleRate'],
        'bitrateKbps': idx['bitrateKbps'], 'duration': idx['duration'],
        'roundSize': 10, 'gpcRoundSize': min(10, len(phonemes)), 'sentRoundSize': 10,
        'reviewMax': 10, 'slowRate': 0.75,
        'vowelGuide': C.C2.VOWEL_GUIDE, 'consonantGuide': C.C2.CONSONANT_GUIDE,
        'patternGuide': PATTERN_GUIDE, 'patternKind': PATTERN_KIND,
        'words': words, 'extras': extras, 'pairs': pairs, 'questions': questions,
        'phonemes': phonemes, 'sentences': sentences, 'skillLabels': skill_labels,
    }
    out = ('/* Phase B-3: %s — %d단어 · 짝꿍 %d · %d쌍 · 음소 %d · 문장 %d (tools/build_en_data_b3.py 생성) */\n'
           % (stage, len(words), len(extras), len(pairs), len(phonemes), len(sentences)))
    out += 'window.CWEN_%s = ' % stage + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-%s.js' % stage.lower())
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d words + %d extras, %d pairs [%s], %d questions, %d phonemes, %d sentences, %d pictured)' % (
        path, os.path.getsize(path), len(words), len(extras), len(pairs),
        ','.join('%s %d' % (k, sum(1 for p in pairs if p['kind'] == k)) for k in ('magic', 'minimal', 'contrast') if any(p['kind'] == k for p in pairs)),
        len(questions), len(phonemes), len(sentences),
        sum(1 for w in all_w.values() if w.get('img'))))
    return data


def hw_data():
    idx = load_index('HW')
    levels = [dict(x) for x in C.HW_LEVELS]
    level_name = {x['id']: x['name'] for x in levels}
    words = {}
    order = []
    skill_labels = {}
    for lid, l in [(x['id'], x) for x in levels]:
        skill_labels['HW:' + lid] = l['name'] + ' 하트워드 (' + l['ko'] + ')'
    for w, (level, heart, tip) in C.HW_WORDS.items():
        seg = idx['words'][w]
        item = {
            'word': w, 'level': level, 'levelName': level_name[level],
            'heart': list(heart), 'tip': tip or C.HW_TIP_DEFAULT,
            'skill': 'HW:' + level, 'label': level_name[level] + ' · ' + w,
            'start': seg['start'], 'end': seg['end'],
        }
        words[w] = item
        order.append(w)
    data = {
        'id': 'hw-full', 'stage': 'HW', 'title': '하트워드 Dolch 220 (사이트워드)',
        'file': idx['file'], 'voice': idx['voice'], 'sampleRate': idx['sampleRate'],
        'bitrateKbps': idx['bitrateKbps'], 'duration': idx['duration'],
        'roundSize': 10, 'reviewMax': 10, 'slowRate': 0.75,
        'levels': levels, 'words': words, 'order': order, 'skillLabels': skill_labels,
    }
    out = ('/* Phase B-3: Dolch 220 하트워드 — %d단어 · 오디오 %s (tools/build_en_data_b3.py 생성) */\n'
           % (len(words), idx['file']))
    out += 'window.CWEN_HW = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-hw.js')
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d heart words, %d levels)' % (path, os.path.getsize(path), len(words), len(levels)))
    return data


def main():
    errs = C.validate()
    if errs:
        raise SystemExit('content errors: ' + json.dumps(errs, ensure_ascii=False))
    for st in ('E4', 'E5', 'E6'):
        stage_data(st)
    hw_data()


if __name__ == '__main__':
    main()
