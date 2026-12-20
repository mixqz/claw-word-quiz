# -*- coding: utf-8 -*-
"""Phase B-0: E1 파일럿 데이터(en-audio-e1.js) 생성기.

en_sprite_e1_index.json(스프라이트 단어 타임스탬프) + 아래 단어·최소대립쌍 정의를 합쳐
mini-app/clay-word-quiz/en-audio-e1.js 를 만든다.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
INDEX = json.load(open(os.path.join(TOOLS, 'en_sprite_e1_index.json'), encoding='utf-8'))

# 단어 뜻·발음기호·모음·재사용 클레이 그림(CWQ_IMG 키, 없으면 SVG 글자 카드)
WORD_INFO = {
    'cat': {'ko': '고양이',     'ipa': '/kæt/', 'vowel': 'a', 'img': 'mama_cat_v3'},
    'cot': {'ko': '아기 침대',  'ipa': '/kɑt/', 'vowel': 'o'},
    'cap': {'ko': '야구 모자',  'ipa': '/kæp/', 'vowel': 'a'},
    'cop': {'ko': '경찰관',     'ipa': '/kɑp/', 'vowel': 'o'},
    'hat': {'ko': '챙 넓은 모자', 'ipa': '/hæt/', 'vowel': 'a'},
    'hot': {'ko': '뜨거운',     'ipa': '/hɑt/', 'vowel': 'o'},
    'bag': {'ko': '가방',       'ipa': '/bæg/', 'vowel': 'a', 'img': 'school_bag_v4'},
    'bug': {'ko': '벌레',       'ipa': '/bʌg/', 'vowel': 'u'},
    'pin': {'ko': '핀',         'ipa': '/pɪn/', 'vowel': 'i'},
    'pen': {'ko': '펜',         'ipa': '/pen/', 'vowel': 'e'},
    'sit': {'ko': '앉다',       'ipa': '/sɪt/', 'vowel': 'i'},
    'set': {'ko': '놓다',       'ipa': '/set/', 'vowel': 'e'},
    'big': {'ko': '큰',         'ipa': '/bɪg/', 'vowel': 'i'},
    'bed': {'ko': '침대',       'ipa': '/bed/', 'vowel': 'e'},
    'bad': {'ko': '나쁜',       'ipa': '/bæd/', 'vowel': 'a'},
    'cup': {'ko': '컵',         'ipa': '/kʌp/', 'vowel': 'u', 'img': 'tea_cup_v3'},
    'dog': {'ko': '개',         'ipa': '/dɔg/', 'vowel': 'o'},
    'dig': {'ko': '파다',       'ipa': '/dɪg/', 'vowel': 'i'},
    'pig': {'ko': '돼지',       'ipa': '/pɪg/', 'vowel': 'i', 'img': 'pig'},
}

VOWEL_GUIDE = {
    'a': {'ipa': '/æ/', 'hint': '애', 'desc': '입을 크게 벌려 “애”'},
    'e': {'ipa': '/e/', 'hint': '에', 'desc': '입을 살짝 벌려 “에”'},
    'i': {'ipa': '/ɪ/', 'hint': '이', 'desc': '짧게 “이”'},
    'o': {'ipa': '/ɑ/', 'hint': '아', 'desc': '입을 동그랗게 “아”'},
    'u': {'ipa': '/ʌ/', 'hint': '어', 'desc': '짧게 “어”'},
}

# 최소대립쌍 11개 — 각 쌍은 철자 1글자(소리 1개)만 다르다.
# brief 의 예시(cat/cot, cap/cop, hat/hot, bag/bug, pin/pen, sit/set, big/bug, bed/bad, cup, dog, pig)를
# 모두 덮도록 cup/cap · dog/dig · pig/big 를 더했다. preview=True 는 E2 모음(e·u) 맛보기.
PAIRS = [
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
]


def main():
    words = {}
    for w in INDEX['order']:
        info = dict(WORD_INFO[w])
        info['start'] = INDEX['words'][w]['start']
        info['end'] = INDEX['words'][w]['end']
        info['vowelIdx'] = 1  # 모든 단어가 CVC 3글자 — 가운데가 모음
        words[w] = info

    pairs = []
    questions = []
    for p in PAIRS:
        a, b = p['a'], p['b']
        assert len(a) == len(b) == 3
        diffs = [i for i in range(3) if a[i] != b[i]]
        assert len(diffs) == 1, (a, b, diffs)
        d = diffs[0]
        focus = 'vowel' if d == 1 else 'consonant'
        vowels = sorted({words[a]['vowel'], words[b]['vowel']})
        skill = (words[a]['vowel'] + '-' + words[b]['vowel']) if focus == 'vowel' else 'p-b'
        label = ((words[a]['vowel'] + ' ↔ ' + words[b]['vowel']) if focus == 'vowel' else 'p ↔ b')
        pair = {
            'id': p['id'], 'a': a, 'b': b, 'diff': d, 'focus': focus,
            'skill': skill, 'skillLabel': label, 'preview': bool(p['preview']),
            'rule': p['rule'],
        }
        pairs.append(pair)
        for target, other in ((a, b), (b, a)):
            questions.append({
                'id': p['id'] + ':' + target, 'pairId': p['id'],
                'target': target, 'other': other,
                'skill': skill, 'diff': d, 'focus': focus,
            })

    data = {
        'id': 'e1-pilot',
        'stage': 'E1',
        'title': 'E1 단모음 CVC 샘플',
        'file': INDEX['file'],
        'voice': INDEX['voice'],
        'sampleRate': INDEX['sampleRate'],
        'bitrateKbps': INDEX['bitrateKbps'],
        'duration': INDEX['duration'],
        'roundSize': 10,
        'slowRate': 0.75,
        'vowelGuide': VOWEL_GUIDE,
        'words': words,
        'pairs': pairs,
        'questions': questions,
    }
    out = '/* Phase B-0: E1 파일럿 오디오 스프라이트 인덱스 + 최소대립쌍 데이터 (tools/build_en_data_e1.py 생성) */\n'
    out += 'window.CWEN_AUDIO = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    path = os.path.join(APP, 'en-audio-e1.js')
    open(path, 'w', encoding='utf-8').write(out)
    print('wrote %s  %d bytes  (%d words, %d pairs, %d questions)' % (path, os.path.getsize(path), len(words), len(pairs), len(questions)))


if __name__ == '__main__':
    main()
