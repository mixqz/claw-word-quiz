# -*- coding: utf-8 -*-
"""Phase B-1: E1 완성 데이터(en-audio-e1.js) 생성기.

en_sprite_e1_index.json(단일 스프라이트 43클립 타임스탬프) + 아래 정의를 합쳐
mini-apps/clay-word-quiz/en-audio-e1.js 를 만든다.

- 단어 30개 (B-0 19개 유지 + 신규 11개: mat, map, pan, pot, mop, top, box, fox, log, van, fan)
- 최소대립쌍 27쌍 (B-0 11쌍 유지 + 신규 16쌍) → 문항 54개(쌍마다 양방향)
- 음소(GPC) 8개: a /æ/, i /ɪ/, o /ɑ/, c /k/, t /t/, p /p/, m /m/, s /s/ — 첫소리 cue 단어로 녹음
- 디코더블 문장 5개 (E1 단어 + 사이트워드 a, the, is, on, in, has 만 사용)
- 그림 19단어: 재사용 4(cat, bag, cup, pig — CWQ_IMG) + 신규 15(en_* — CWQ_EN_IMG)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
INDEX = json.load(open(os.path.join(TOOLS, 'en_sprite_e1_index.json'), encoding='utf-8'))

# 단어 뜻·발음기호·모음·그림(CWQ_IMG 재사용 또는 CWQ_EN_IMG 신규 en_*)
WORD_INFO = {
    # --- B-0 기존 19 (뜻·IPA·모음 그대로) + 그림 4장은 그대로 재사용 ---
    'cat': {'ko': '고양이',      'ipa': '/kæt/', 'vowel': 'a', 'img': 'mama_cat_v3'},
    'cot': {'ko': '아기 침대',   'ipa': '/kɑt/', 'vowel': 'o', 'img': 'en_cot'},
    'cap': {'ko': '야구 모자',   'ipa': '/kæp/', 'vowel': 'a', 'img': 'en_cap'},
    'cop': {'ko': '경찰관',      'ipa': '/kɑp/', 'vowel': 'o'},
    'hat': {'ko': '챙 넓은 모자', 'ipa': '/hæt/', 'vowel': 'a', 'img': 'en_hat'},
    'hot': {'ko': '뜨거운',      'ipa': '/hɑt/', 'vowel': 'o'},
    'bag': {'ko': '가방',        'ipa': '/bæg/', 'vowel': 'a', 'img': 'school_bag_v4'},
    'bug': {'ko': '벌레',        'ipa': '/bʌg/', 'vowel': 'u'},
    'pin': {'ko': '핀',          'ipa': '/pɪn/', 'vowel': 'i'},
    'pen': {'ko': '펜',          'ipa': '/pen/', 'vowel': 'e'},
    'sit': {'ko': '앉다',        'ipa': '/sɪt/', 'vowel': 'i'},
    'set': {'ko': '놓다',        'ipa': '/set/', 'vowel': 'e'},
    'big': {'ko': '큰',          'ipa': '/bɪg/', 'vowel': 'i'},
    'bed': {'ko': '침대',        'ipa': '/bed/', 'vowel': 'e'},
    'bad': {'ko': '나쁜',        'ipa': '/bæd/', 'vowel': 'a'},
    'cup': {'ko': '컵',          'ipa': '/kʌp/', 'vowel': 'u', 'img': 'tea_cup_v3'},
    'dog': {'ko': '개',          'ipa': '/dɔg/', 'vowel': 'o', 'img': 'en_dog'},
    'dig': {'ko': '파다',        'ipa': '/dɪg/', 'vowel': 'i'},
    'pig': {'ko': '돼지',        'ipa': '/pɪg/', 'vowel': 'i', 'img': 'pig'},
    # --- B-1 신규 11 (단모음 a·i·o CVC) ---
    'mat': {'ko': '매트',        'ipa': '/mæt/', 'vowel': 'a', 'img': 'en_mat'},
    'map': {'ko': '지도',        'ipa': '/mæp/', 'vowel': 'a', 'img': 'en_map'},
    'pan': {'ko': '프라이팬',    'ipa': '/pæn/', 'vowel': 'a', 'img': 'en_pan'},
    'pot': {'ko': '냄비',        'ipa': '/pɑt/', 'vowel': 'o', 'img': 'en_pot'},
    'mop': {'ko': '대걸레',      'ipa': '/mɑp/', 'vowel': 'o', 'img': 'en_mop'},
    'top': {'ko': '팽이',        'ipa': '/tɑp/', 'vowel': 'o', 'img': 'en_top'},
    'box': {'ko': '상자',        'ipa': '/bɑks/', 'vowel': 'o', 'img': 'en_box'},
    'fox': {'ko': '여우',        'ipa': '/fɑks/', 'vowel': 'o', 'img': 'en_fox'},
    'log': {'ko': '통나무',      'ipa': '/lɔg/', 'vowel': 'o', 'img': 'en_log'},
    'van': {'ko': '밴',          'ipa': '/væn/', 'vowel': 'a', 'img': 'en_van'},
    'fan': {'ko': '선풍기',      'ipa': '/fæn/', 'vowel': 'a', 'img': 'en_fan'},
}

VOWEL_GUIDE = {
    'a': {'ipa': '/æ/', 'hint': '애', 'desc': '입을 크게 벌려 “애”'},
    'e': {'ipa': '/e/', 'hint': '에', 'desc': '입을 살짝 벌려 “에”'},
    'i': {'ipa': '/ɪ/', 'hint': '이', 'desc': '짧게 “이”'},
    'o': {'ipa': '/ɑ/', 'hint': '아', 'desc': '입을 동그랗게 “아”'},
    'u': {'ipa': '/ʌ/', 'hint': '어', 'desc': '짧게 “어”'},
}

# 자음 첫·끝소리 안내 (c는 글자 이름 '씨'가 아니라 /k/ 소리 — 피드백에서 사용)
CONSONANT_GUIDE = {
    'b': {'ipa': '/b/', 'hint': '브'}, 'c': {'ipa': '/k/', 'hint': '크'}, 'd': {'ipa': '/d/', 'hint': '드'},
    'f': {'ipa': '/f/', 'hint': '프'}, 'g': {'ipa': '/g/', 'hint': '그'}, 'h': {'ipa': '/h/', 'hint': '흐'},
    'j': {'ipa': '/dʒ/', 'hint': '즈'}, 'k': {'ipa': '/k/', 'hint': '크'}, 'l': {'ipa': '/l/', 'hint': '를'},
    'm': {'ipa': '/m/', 'hint': '므'}, 'n': {'ipa': '/n/', 'hint': '느'}, 'p': {'ipa': '/p/', 'hint': '프'},
    'r': {'ipa': '/r/', 'hint': '르'}, 's': {'ipa': '/s/', 'hint': '스'}, 't': {'ipa': '/t/', 'hint': '트'},
    'v': {'ipa': '/v/', 'hint': '브'}, 'w': {'ipa': '/w/', 'hint': '우'}, 'x': {'ipa': '/ks/', 'hint': '크스'},
    'y': {'ipa': '/j/', 'hint': '이'}, 'z': {'ipa': '/z/', 'hint': '즈'},
}

# 최소대립쌍 — B-0 11쌍은 id·문구 그대로 유지, B-1 신규 16쌍 추가.
# preview=True 는 E2 모음(e·u) 맛보기 쌍.
PAIRS = [
    # B-0 기존 11쌍
    {'id': 'p01', 'a': 'cat', 'b': 'cot', 'preview': False,
     'rule': '가운데 모음이 달라요. cat의 a는 /æ/(애), cot의 o는 /ɑ/(아) — 귀 기울여 들어 봐요!'},
    {'id': 'p02', 'a': 'cap', 'b': 'cop', 'preview': False,
     'rule': '가운데 모음이 달라요. cap의 a는 /æ/(애), cop의 o는 /ɑ/(아)예요.'},
    {'id': 'p03', 'a': 'hat', 'b': 'hot', 'preview': False,
     'rule': '가운데 모음이 달라요. hat의 a는 /æ/(애), hot의 o는 /ɑ/(아)예요.'},
    {'id': 'p04', 'a': 'bag', 'b': 'bug', 'preview': True,
     'rule': '가운데 모음이 달라요. bag의 a는 /æ/(애), bug의 u는 /ʌ/(어)예요.'},
    {'id': 'p05', 'a': 'pin', 'b': 'pen', 'preview': True,
     'rule': '가운데 모음이 달라요. pin의 i는 /ɪ/(이), pen의 e는 /e/(에) — 짧고 또렷하게 들어요.'},
    {'id': 'p06', 'a': 'sit', 'b': 'set', 'preview': True,
     'rule': '가운데 모음이 달라요. sit의 i는 /ɪ/(이), set의 e는 /e/(에)예요.'},
    {'id': 'p07', 'a': 'big', 'b': 'bug', 'preview': True,
     'rule': '가운데 모음이 달라요. big의 i는 /ɪ/(이), bug의 u는 /ʌ/(어)예요.'},
    {'id': 'p08', 'a': 'bed', 'b': 'bad', 'preview': True,
     'rule': '가운데 모음이 달라요. bed의 e는 /e/(에), bad의 a는 /æ/(애)예요.'},
    {'id': 'p09', 'a': 'cup', 'b': 'cap', 'preview': True,
     'rule': '가운데 모음이 달라요. cup의 u는 /ʌ/(어), cap의 a는 /æ/(애)예요.'},
    {'id': 'p10', 'a': 'dog', 'b': 'dig', 'preview': False,
     'rule': '가운데 모음이 달라요. dog의 o는 /ɑ/(아), dig의 i는 /ɪ/(이)예요.'},
    {'id': 'p11', 'a': 'pig', 'b': 'big', 'preview': True,
     'rule': '첫소리가 달라요. pig는 /p/(퍼), big은 /b/(브) — 가운데 i는 둘 다 /ɪ/(이)예요.'},
    # B-1 신규 16쌍 (단모음 a·i·o CVC)
    {'id': 'p12', 'a': 'cat', 'b': 'mat', 'preview': False, 'rule': None},
    {'id': 'p13', 'a': 'hat', 'b': 'mat', 'preview': False, 'rule': None},
    {'id': 'p14', 'a': 'mat', 'b': 'map', 'preview': False, 'rule': None},
    {'id': 'p15', 'a': 'cap', 'b': 'map', 'preview': False, 'rule': None},
    {'id': 'p16', 'a': 'pan', 'b': 'pin', 'preview': False, 'rule': None},
    {'id': 'p17', 'a': 'pan', 'b': 'pen', 'preview': True, 'rule': None},
    {'id': 'p18', 'a': 'cot', 'b': 'pot', 'preview': False, 'rule': None},
    {'id': 'p19', 'a': 'hot', 'b': 'pot', 'preview': False, 'rule': None},
    {'id': 'p20', 'a': 'cop', 'b': 'mop', 'preview': False, 'rule': None},
    {'id': 'p21', 'a': 'cop', 'b': 'top', 'preview': False, 'rule': None},
    {'id': 'p22', 'a': 'mop', 'b': 'top', 'preview': False, 'rule': None},
    {'id': 'p23', 'a': 'box', 'b': 'fox', 'preview': False, 'rule': None},
    {'id': 'p24', 'a': 'dog', 'b': 'log', 'preview': False, 'rule': None},
    {'id': 'p25', 'a': 'van', 'b': 'fan', 'preview': False, 'rule': None},
    {'id': 'p26', 'a': 'van', 'b': 'pan', 'preview': False, 'rule': None},
    {'id': 'p27', 'a': 'fan', 'b': 'pan', 'preview': False, 'rule': None},
]

# 음소(GPC) 8개 — 스프라이트의 cue 클립(apple/igloo/octopus/cat/top/pig/map/sit)을 쓴다.
PHONEMES = [
    {'letter': 'a', 'ipa': '/æ/', 'hint': '애', 'desc': '입을 크게 벌려 “애”', 'cue': 'apple', 'cueKo': '사과'},
    {'letter': 'i', 'ipa': '/ɪ/', 'hint': '이', 'desc': '짧게 “이”', 'cue': 'igloo', 'cueKo': '이글루'},
    {'letter': 'o', 'ipa': '/ɑ/', 'hint': '아', 'desc': '입을 동그랗게 “아”', 'cue': 'octopus', 'cueKo': '문어'},
    {'letter': 'c', 'ipa': '/k/', 'hint': '크', 'desc': 'c는 글자 이름 “씨”가 아니라 /k/ 소리예요', 'cue': 'cat', 'cueKo': '고양이'},
    {'letter': 't', 'ipa': '/t/', 'hint': '트', 'desc': '혀끝을 입천장에 톡 대고 내는 소리', 'cue': 'top', 'cueKo': '팽이'},
    {'letter': 'p', 'ipa': '/p/', 'hint': '프', 'desc': '두 입술을 톡 터뜨리는 소리', 'cue': 'pig', 'cueKo': '돼지'},
    {'letter': 'm', 'ipa': '/m/', 'hint': '므', 'desc': '입술을 다물고 “음” 하는 소리', 'cue': 'map', 'cueKo': '지도'},
    {'letter': 's', 'ipa': '/s/', 'hint': '스', 'desc': '이 사이로 바람을 내보내는 소리', 'cue': 'sit', 'cueKo': '앉다'},
]

# 디코더블 문장 5개 — E1 단어 + 사이트워드(a, the, is, on, in, has)만 사용
SENTENCES = [
    {'id': 's1', 'text': 'The cat is on the mat.', 'answer': 'mat', 'blankIdx': 5,
     'choices': ['mat', 'map'], 'ko': '고양이가 매트 위에 있어요.'},
    {'id': 's2', 'text': 'The pig is in the box.', 'answer': 'box', 'blankIdx': 5,
     'choices': ['box', 'fox'], 'ko': '돼지가 상자 안에 있어요.'},
    {'id': 's3', 'text': 'The pot is hot.', 'answer': 'hot', 'blankIdx': 3,
     'choices': ['hot', 'pot'], 'ko': '냄비가 뜨거워요.'},
    {'id': 's4', 'text': 'The cop has a cap.', 'answer': 'cap', 'blankIdx': 4,
     'choices': ['cap', 'cop'], 'ko': '경찰관이 모자를 쓰고 있어요.'},
    {'id': 's5', 'text': 'The van is big.', 'answer': 'big', 'blankIdx': 3,
     'choices': ['big', 'pig'], 'ko': '밴이 커요.'},
]
SIGHT_WORDS = {'a', 'the', 'is', 'on', 'in', 'has'}


# 영문 자모를 한국어 이름으로 읽을 때의 조사 (c=씨→는, m=엠→은, l=엘→은 …)
LETTER_JOSA = {
    'b': '는', 'c': '는', 'd': '는', 'f': '는', 'g': '는', 'h': '는', 'j': '는', 'k': '는',
    'l': '은', 'm': '은', 'n': '은', 'p': '는', 'r': '은', 's': '는', 't': '는', 'v': '는',
    'w': '는', 'x': '는', 'y': '는', 'z': '는',
}


def cons_rule(a, b, d):
    ca, cb = a[d], b[d]
    pos = '첫소리' if d == 0 else '끝소리'
    ga, gb = CONSONANT_GUIDE[ca], CONSONANT_GUIDE[cb]
    return ('%s가 달라요. %s의 %s%s %s(%s), %s의 %s%s %s(%s)예요.' %
            (pos, a, ca, LETTER_JOSA.get(ca, '는'), ga['ipa'], ga['hint'],
             b, cb, LETTER_JOSA.get(cb, '는'), gb['ipa'], gb['hint']))


def main():
    words = {}
    for w in INDEX['order']['words']:
        info = dict(WORD_INFO[w])
        info['start'] = INDEX['words'][w]['start']
        info['end'] = INDEX['words'][w]['end']
        info['vowelIdx'] = 1  # 모든 단어가 CVC 3글자 — 가운데가 모음
        words[w] = info
    assert len(words) == 30

    pairs = []
    questions = []
    for p in PAIRS:
        a, b = p['a'], p['b']
        assert len(a) == len(b) == 3
        diffs = [i for i in range(3) if a[i] != b[i]]
        assert len(diffs) == 1, (a, b, diffs)
        d = diffs[0]
        focus = 'vowel' if d == 1 else 'consonant'
        if focus == 'vowel':
            va, vb = words[a]['vowel'], words[b]['vowel']
            skill = va + '-' + vb
            label = va + ' ↔ ' + vb
        else:
            ca, cb = a[d], b[d]
            skill = ca + '-' + cb
            label = ca + ' ↔ ' + cb
        rule = p['rule']
        if rule is None:
            if focus == 'vowel':
                va, vb = words[a]['vowel'], words[b]['vowel']
                ga, gb = VOWEL_GUIDE[va], VOWEL_GUIDE[vb]
                rule = ('가운데 모음이 달라요. %s의 %s는 %s(%s), %s의 %s는 %s(%s)예요.' %
                        (a, va, ga['ipa'], ga['hint'], b, vb, gb['ipa'], gb['hint']))
            else:
                rule = cons_rule(a, b, d)
        pair = {
            'id': p['id'], 'a': a, 'b': b, 'diff': d, 'focus': focus,
            'skill': skill, 'skillLabel': label, 'preview': bool(p['preview']), 'rule': rule,
        }
        pairs.append(pair)
        for target, other in ((a, b), (b, a)):
            questions.append({
                'id': p['id'] + ':' + target, 'pairId': p['id'],
                'target': target, 'other': other,
                'skill': skill, 'diff': d, 'focus': focus,
            })

    phonemes = []
    for ph in PHONEMES:
        k = ph['letter']
        seg = INDEX['phonemes'][k]
        ph2 = dict(ph)
        ph2['id'] = k
        ph2['skill'] = 'gpc-' + k
        ph2['label'] = k + ' ' + ph['ipa']
        ph2['start'] = seg['start']
        ph2['end'] = seg['end']
        phonemes.append(ph2)

    sentences = []
    for i, s in enumerate(SENTENCES):
        seg = INDEX['sentences'][s['id']]
        tokens = s['text'].split(' ')
        assert tokens[s['blankIdx']].rstrip('.') == s['answer'], (s['id'], tokens[s['blankIdx']], s['answer'])
        tail = tokens[s['blankIdx']][len(s['answer']):]
        disp = tokens[:]
        disp[s['blankIdx']] = '___' + tail
        s2 = dict(s)
        s2['display'] = ' '.join(disp)
        s2['no'] = i + 1
        s2['skill'] = 'sent'
        s2['label'] = '문장 ' + str(i + 1)
        s2['start'] = seg['start']
        s2['end'] = seg['end']
        sentences.append(s2)

    skill_labels = {}
    for p in pairs:
        skill_labels[p['skill']] = p['skillLabel']
    for ph in phonemes:
        skill_labels[ph['skill']] = ph['label']
    skill_labels['sent'] = '짧은 문장'

    # 탈코딩 자동 검사(필수): 문장의 모든 낱말은 E1 단어(소문자) 또는 사이트워드
    for s in sentences:
        for tk in s['text'].replace('.', '').split(' '):
            low = tk.lower()
            assert low in words or low in SIGHT_WORDS, (s['id'], tk)

    data = {
        'id': 'e1-full',
        'stage': 'E1',
        'title': 'E1 단모음 CVC 완성 (30단어)',
        'file': INDEX['file'],
        'voice': INDEX['voice'],
        'sampleRate': INDEX['sampleRate'],
        'bitrateKbps': INDEX['bitrateKbps'],
        'duration': INDEX['duration'],
        'roundSize': 10,
        'gpcRoundSize': 8,
        'sentRoundSize': 5,
        'reviewMax': 10,
        'slowRate': 0.75,
        'vowelGuide': VOWEL_GUIDE,
        'consonantGuide': CONSONANT_GUIDE,
        'words': words,
        'pairs': pairs,
        'questions': questions,
        'phonemes': phonemes,
        'sentences': sentences,
        'skillLabels': skill_labels,
    }
    out = '/* Phase B-1: E1 완성 데이터 — 30단어 · 27최소대립쌍 · 음소 8 · 문장 5 (tools/build_en_data_e1.py 생성) */\n'
    out += 'window.CWEN_AUDIO = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-e1.js')
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d words, %d pairs, %d questions, %d phonemes, %d sentences, %d pictured)' % (
        path, os.path.getsize(path), len(words), len(pairs), len(questions), len(phonemes),
        len(sentences), sum(1 for w in words.values() if w.get('img'))))


if __name__ == '__main__':
    main()
