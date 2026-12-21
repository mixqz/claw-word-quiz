# -*- coding: utf-8 -*-
"""Phase B-2: E0 · E2 · E3 데이터(en-audio-e0.js · en-audio-e2.js · en-audio-e3.js) 생성기.

입력: en_sprite_<stage>_index.json (스테이지별 스프라이트 타임스탬프) + b2_content.py 원장
출력: mini-apps/clay-word-quiz/en-audio-<stage>.js  — window.CWEN_E0 / CWEN_E2 / CWEN_E3
기존 en-audio-e1.js (window.CWEN_AUDIO) 는 그대로 둔다.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b2_content as C

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')

VOWELS = 'aeiou'

# 대조쌍 전용 설명 (최소대립쌍은 자동 문장 생성)
CONTRAST_RULES = {
    ('egg', 'peg'): 'egg는 e /e/(에)로 시작하고, peg는 p /p/(프)로 시작해요. 가운데 모음은 둘 다 /e/(에)예요.',
    ('yes', 'yak'): 'yes와 yak은 둘 다 y /j/(이)로 시작해요. yes의 e는 /e/(에), yak의 a는 /æ/(애)예요.',
    ('jam', 'yak'): 'jam은 j /dʒ/(즈), yak은 y /j/(이)로 시작해요. 가운데 모음은 둘 다 /æ/(애)예요.',
    ('wax', 'web'): 'wax와 web은 둘 다 w /w/(우)로 시작해요. wax의 a는 /æ/(애), web의 e는 /e/(에)예요.',
    ('shell', 'brush'): 'shell은 sh로 시작하고, brush는 sh로 끝나요 — 둘 다 sh /ʃ/(쉬) 소리를 들어 봐요.',
    ('duck', 'drum'): 'duck과 drum은 둘 다 d /d/(드)로 시작해요. duck은 끝에 ck /k/(크), drum은 dr(드르) 블렌드예요.',
    ('frog', 'flag'): 'frog의 fr은 /fr/(프르), flag의 fl은 /fl/(플르) — 두 소리를 이어 붙인 블렌드가 달라요.',
    ('star', 'stop'): 'star와 stop은 둘 다 st /st/(스트) 블렌드로 시작해요. 가운데 모음이 a /æ/(애)와 o /ɑ/(아)로 달라요.',
    ('swim', 'stop'): 'swim의 sw는 /sw/(스우), stop의 st는 /st/(스트) — 첫 블렌드가 달라요.',
    ('desk', 'tent'): 'desk는 끝에 sk /sk/(스크), tent는 끝에 nt /nt/(느트) — 끝 블렌드가 달라요.',
    ('lamp', 'milk'): 'lamp는 끝에 mp /mp/(므프), milk는 끝에 lk /lk/(를크) — 끝 블렌드가 달라요.',
    ('nest', 'gift'): 'nest는 st /st/(스트), gift는 ft /ft/(프트) — 끝 블렌드가 달라요.',
    ('jump', 'lamp'): 'jump와 lamp는 둘 다 끝에 mp /mp/(므프) 블렌드예요. 가운데 모음이 u /ʌ/(어)와 a /æ/(애)로 달라요.',
    ('which', 'whisk'): 'which와 whisk는 둘 다 wh /w/(우)로 시작해요. which는 ch /tʃ/(취)로 끝나요.',
}


def load_index(stage):
    return json.load(open(os.path.join(TOOLS, 'en_sprite_%s_index.json' % stage.lower()), encoding='utf-8'))


def vowel_of(word):
    for ch in word:
        if ch in VOWELS:
            return ch
    return ''


def build_e0():
    idx = load_index('E0')
    letters = []
    skill_labels = {}
    for x in C.E0_LETTERS:
        k = x['letter']
        seg = idx['phonemes'][k]
        up = k.upper()
        item = {
            'letter': k, 'upper': up, 'ipa': x['ipa'], 'hint': x['hint'], 'desc': x['desc'],
            'cue': x['cue'], 'cueKo': x['cueKo'], 'cuePos': x['cuePos'],
            'skill': 'E0:l-' + k, 'label': up + ' ' + k + ' ' + x['ipa'] + ' · ' + x['cue'],
            'firstSkill': 'E0:f-' + k, 'firstLabel': k + ' 첫소리 · ' + x['cue'],
            'start': seg['start'], 'end': seg['end'],
        }
        letters.append(item)
        skill_labels[item['skill']] = up + ' ' + k + ' ' + x['ipa']
        skill_labels[item['firstSkill']] = k + ' 첫소리'
    data = {
        'id': 'e0-full', 'stage': 'E0', 'title': 'E0 알파벳 소리·음운 (26글자)',
        'file': idx['file'], 'voice': idx['voice'], 'sampleRate': idx['sampleRate'],
        'bitrateKbps': idx['bitrateKbps'], 'duration': idx['duration'],
        'roundSize': 10, 'gpcRoundSize': 10, 'firstRoundSize': 10, 'reviewMax': 10, 'slowRate': 0.75,
        'vowelGuide': C.VOWEL_GUIDE, 'consonantGuide': C.CONSONANT_GUIDE,
        'letters': letters, 'skillLabels': skill_labels,
    }
    out = '/* Phase B-2: E0 알파벳 소리·음운 — 26글자 cue · 첫소리 찾기 (tools/build_en_data_b2.py 생성) */\n'
    out += 'window.CWEN_E0 = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-e0.js')
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d letters)' % (path, os.path.getsize(path), len(letters)))
    return data


def stage_data(stage):
    idx = load_index(stage)
    if stage == 'E2':
        words_src, extras_src, pairs_src = C.E2_WORDS, C.E2_EXTRAS, C.E2_PAIRS
        ph_src, sent_src = C.E2_PHONEMES, C.E2_SENTENCES
        gpc_round, sent_round = 10, 10
        title = 'E2 단모음 u·e + 나머지 자음 (60단어)'
    else:
        words_src, extras_src, pairs_src = C.E3_WORDS, {}, C.E3_PAIRS
        ph_src, sent_src = C.E3_PHONEMES, C.E3_SENTENCES
        gpc_round, sent_round = 12, 10
        title = 'E3 이중자음·연속자음 (60단어)'

    words = {}
    for w, info in words_src.items():
        seg = idx['words'][w]
        info2 = dict(info)
        info2['vowel'] = info.get('vowel') or vowel_of(w)
        info2['vowelIdx'] = w.find(info2['vowel'])
        info2['start'] = seg['start']
        info2['end'] = seg['end']
        words[w] = info2

    extras = {}
    for w, info in extras_src.items():
        seg = idx['extras'][w]
        info2 = dict(info)
        info2['vowelIdx'] = w.find(info2['vowel'])
        info2['start'] = seg['start']
        info2['end'] = seg['end']
        info2['from'] = 'E1'
        extras[w] = info2
    all_w = dict(words)
    all_w.update(extras)

    skill_labels = {}
    pairs = []
    questions = []
    for i, (a, b, kind) in enumerate(pairs_src):
        pid = 'e2p%02d' % (i + 1) if stage == 'E2' else 'e3p%02d' % (i + 1)
        k, d, focus, det = C.pivot(a, b)
        if kind == 'contrast':
            skill = ('E2:cx:' if stage == 'E2' else 'E3:cx:') + a + '-' + b
            label = a + ' ↔ ' + b
            rule = CONTRAST_RULES.get((a, b))
            if not rule:
                raise SystemExit('missing contrast rule ' + a + '/' + b)
            focus_len = 0
            diff = -1
        else:
            diff = d
            focus_len = 2 if focus == 'digraph' else 1
            if focus == 'vowel':
                va, vb = det
                ga, gb = C.VOWEL_GUIDE[va], C.VOWEL_GUIDE[vb]
                skill = '%s:%s-%s' % (stage, va, vb)
                label = va + ' ↔ ' + vb
                rule = ('모음 소리가 달라요. %s의 %s는 %s(%s), %s의 %s는 %s(%s)예요.' %
                        (a, va, ga['ipa'], ga['hint'], b, vb, gb['ipa'], gb['hint']))
            elif focus == 'digraph':
                ga, gb = det
                da, db = C.DIGRAPH_GUIDE[ga], C.DIGRAPH_GUIDE[gb]
                skill = '%s:%s-%s' % (stage, ga, gb)
                label = ga + ' ↔ ' + gb
                rule = ('%s소리가 달라요. %s의 %s는 %s(%s), %s의 %s는 %s(%s)예요.' %
                        ('첫' if diff == 0 else '가운데 ', a, ga, da['ipa'], da['hint'],
                         b, gb, db['ipa'], db['hint']))
            else:
                ca, cb = det
                ga, gb = C.CONSONANT_GUIDE[ca], C.CONSONANT_GUIDE[cb]
                pos = '첫소리' if diff == 0 else ('끝소리' if diff == len(a) - 1 else '가운데 소리')
                skill = '%s:%s-%s' % (stage, ca, cb)
                label = ca + ' ↔ ' + cb
                rule = ('%s가 달라요. %s의 %s%s %s(%s), %s의 %s%s %s(%s)예요.' %
                        (pos, a, ca, C.LETTER_JOSA.get(ca, '는'), ga['ipa'], ga['hint'],
                         b, cb, C.LETTER_JOSA.get(cb, '는'), gb['ipa'], gb['hint']))
        skill_labels[skill] = label
        pair = {'id': pid, 'a': a, 'b': b, 'kind': kind, 'diff': diff, 'focus': focus,
                'focusLen': focus_len, 'skill': skill, 'skillLabel': label, 'rule': rule}
        pairs.append(pair)
        for target, other in ((a, b), (b, a)):
            questions.append({'id': pid + ':' + target, 'pairId': pid, 'target': target, 'other': other,
                              'skill': skill, 'diff': diff, 'focus': focus, 'focusLen': focus_len,
                              'kind': kind})

    phonemes = []
    for ph in ph_src:
        k = ph['letter']
        seg = idx['phonemes'][k]
        ph2 = dict(ph)
        ph2['id'] = k
        ph2['skill'] = '%s:gpc-%s' % (stage, k)
        ph2['label'] = k + ' ' + ph['ipa'] + ' · ' + ph['cue']
        ph2['start'] = seg['start']
        ph2['end'] = seg['end']
        phonemes.append(ph2)
        skill_labels[ph2['skill']] = k + ' ' + ph['ipa']

    sentences = []
    for i, s in enumerate(sent_src):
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
        'id': stage.lower() + '-full', 'stage': stage, 'title': title,
        'file': idx['file'], 'voice': idx['voice'], 'sampleRate': idx['sampleRate'],
        'bitrateKbps': idx['bitrateKbps'], 'duration': idx['duration'],
        'roundSize': 10, 'gpcRoundSize': gpc_round, 'sentRoundSize': sent_round,
        'reviewMax': 10, 'slowRate': 0.75,
        'vowelGuide': C.VOWEL_GUIDE, 'consonantGuide': C.CONSONANT_GUIDE,
        'digraphGuide': C.DIGRAPH_GUIDE, 'blendGuide': C.BLEND_GUIDE,
        'words': words, 'extras': extras, 'pairs': pairs, 'questions': questions,
        'phonemes': phonemes, 'sentences': sentences, 'skillLabels': skill_labels,
    }
    out = ('/* Phase B-2: %s %s — %d단어 · %d쌍 · 음소 %d · 문장 %d (tools/build_en_data_b2.py 생성) */\n'
           % (stage, 'E2 단모음 u·e + 나머지 자음' if stage == 'E2' else 'E3 이중자음·연속자음',
              len(words), len(pairs), len(phonemes), len(sentences)))
    out += 'window.CWEN_%s = ' % stage + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-%s.js' % stage.lower())
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d words + %d extras, %d pairs, %d questions, %d phonemes, %d sentences, %d pictured)' % (
        path, os.path.getsize(path), len(words), len(extras), len(pairs), len(questions),
        len(phonemes), len(sentences),
        sum(1 for w in all_w.values() if w.get('img'))))
    return data


def main():
    errs = C.validate()
    if errs:
        raise SystemExit('content errors: ' + json.dumps(errs, ensure_ascii=False))
    build_e0()
    stage_data('E2')
    stage_data('E3')


if __name__ == '__main__':
    main()
