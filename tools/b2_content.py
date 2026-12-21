# -*- coding: utf-8 -*-
"""Phase B-2: 영어 파닉스 E0 · E2 · E3 콘텐츠 원장 (단일 진실 원천).

- E0: 26 letters (A–Z) — cue word clip + /ipa/ + 첫소리 찾기
- E2: 60 CVC words (단모음 u·e 중심 + 나머지 자음) + E1 짝꿍 단어 24개(같은 스프라이트에 다시 녹음) + 18 GPC + 문장 10
- E3: 60 단어 (sh·ch·th·ck·ng·wh + 블렌드) + 12 GPC + 문장 10 + 최소대립쌍/대조쌍
- 신규 클레이 그림 30장(E2 15 + E3 15) 프롬프트

이 파일은 빌더(build_en_sprite_*.py, build_en_data_*.py, gen_en_images_e23.py)가 함께 읽는다.
기존 E1(30단어)은 절대 건드리지 않는다.
"""
import re

# ---------------------------------------------------------------------------
# 공용 가이드
# ---------------------------------------------------------------------------
VOWEL_GUIDE = {
    'a': {'ipa': '/æ/', 'hint': '애', 'desc': '입을 크게 벌려 “애”'},
    'e': {'ipa': '/e/', 'hint': '에', 'desc': '입을 살짝 벌려 “에”'},
    'i': {'ipa': '/ɪ/', 'hint': '이', 'desc': '짧게 “이”'},
    'o': {'ipa': '/ɑ/', 'hint': '아', 'desc': '입을 동그랗게 “아”'},
    'u': {'ipa': '/ʌ/', 'hint': '어', 'desc': '짧게 “어”'},
}

CONSONANT_GUIDE = {
    'b': {'ipa': '/b/', 'hint': '브'}, 'c': {'ipa': '/k/', 'hint': '크'}, 'd': {'ipa': '/d/', 'hint': '드'},
    'f': {'ipa': '/f/', 'hint': '프'}, 'g': {'ipa': '/g/', 'hint': '그'}, 'h': {'ipa': '/h/', 'hint': '흐'},
    'j': {'ipa': '/dʒ/', 'hint': '즈'}, 'k': {'ipa': '/k/', 'hint': '크'}, 'l': {'ipa': '/l/', 'hint': '를'},
    'm': {'ipa': '/m/', 'hint': '므'}, 'n': {'ipa': '/n/', 'hint': '느'}, 'p': {'ipa': '/p/', 'hint': '프'},
    'q': {'ipa': '/kw/', 'hint': '쿠'}, 'qu': {'ipa': '/kw/', 'hint': '쿠'},
    'r': {'ipa': '/r/', 'hint': '르'}, 's': {'ipa': '/s/', 'hint': '스'}, 't': {'ipa': '/t/', 'hint': '트'},
    'v': {'ipa': '/v/', 'hint': '브'}, 'w': {'ipa': '/w/', 'hint': '우'}, 'x': {'ipa': '/ks/', 'hint': '크스'},
    'y': {'ipa': '/j/', 'hint': '이'}, 'z': {'ipa': '/z/', 'hint': '즈'},
}

# E3 이중자음(디그래프) · 연속자음(블렌드) 가이드
DIGRAPH_GUIDE = {
    'sh': {'ipa': '/ʃ/', 'hint': '쉬', 'desc': '입술을 동그랗게 오므리고 바람을 내보내는 “쉬” 소리'},
    'ch': {'ipa': '/tʃ/', 'hint': '취', 'desc': '“취” — t와 sh가 합쳐진 소리'},
    'th': {'ipa': '/θ/', 'hint': '쓰', 'desc': '혀끝을 윗니 사이에 살짝 대고 바람을 내는 소리 — this·that에서는 /ð/(드)처럼 부드럽게 나요'},
    'ck': {'ipa': '/k/', 'hint': '크', 'desc': '짧은 모음 뒤에서 나는 /k/(크) 소리 — c와 k가 함께 /k/를 내요'},
    'ng': {'ipa': '/ŋ/', 'hint': '응', 'desc': '목 뒤에서 콧소리로 내는 “응” — 낱말 끝에서 자주 나요'},
    'wh': {'ipa': '/w/', 'hint': '우', 'desc': '입술을 동그랗게 오므려 “우” — h는 소리가 나지 않아요'},
}

BLEND_GUIDE = {
    'bl': {'ipa': '/bl/', 'hint': '블르'}, 'br': {'ipa': '/br/', 'hint': '브르'},
    'cl': {'ipa': '/kl/', 'hint': '클르'}, 'cr': {'ipa': '/kr/', 'hint': '크르'},
    'dr': {'ipa': '/dr/', 'hint': '드르'}, 'fl': {'ipa': '/fl/', 'hint': '플르'},
    'fr': {'ipa': '/fr/', 'hint': '프르'}, 'gl': {'ipa': '/gl/', 'hint': '글르'},
    'gr': {'ipa': '/gr/', 'hint': '그르'}, 'sk': {'ipa': '/sk/', 'hint': '스크'},
    'sl': {'ipa': '/sl/', 'hint': '슬르'}, 'sn': {'ipa': '/sn/', 'hint': '스느'},
    'sp': {'ipa': '/sp/', 'hint': '스프'}, 'st': {'ipa': '/st/', 'hint': '스트'},
    'sw': {'ipa': '/sw/', 'hint': '스우'}, 'tr': {'ipa': '/tr/', 'hint': '트르'},
    'nd': {'ipa': '/nd/', 'hint': '느드'}, 'nt': {'ipa': '/nt/', 'hint': '느트'},
    'mp': {'ipa': '/mp/', 'hint': '므프'}, 'lk': {'ipa': '/lk/', 'hint': '를크'},
    'ft': {'ipa': '/ft/', 'hint': '프트'}, 'nk': {'ipa': '/ŋk/', 'hint': '응크'},
}

LETTER_JOSA = {
    'a': '는', 'b': '는', 'c': '는', 'd': '는', 'e': '는', 'f': '는', 'g': '는', 'h': '는',
    'i': '는', 'j': '는', 'k': '는', 'l': '은', 'm': '은', 'n': '은', 'o': '는', 'p': '는',
    'q': '는', 'r': '은', 's': '는', 't': '는', 'u': '는', 'v': '는', 'w': '는', 'x': '는',
    'y': '는', 'z': '는',
}
# 알파벳 이름을 한국어로 읽을 때의 받침 (a→에이(모음)…는 / l 엘·m 엠·n 엔·r 알 → 은)
LETTER_NAME = {
    'a': '에이', 'b': '비', 'c': '씨', 'd': '디', 'e': '이', 'f': '에프', 'g': '지', 'h': '에이치',
    'i': '아이', 'j': '제이', 'k': '케이', 'l': '엘', 'm': '엠', 'n': '엔', 'o': '오', 'p': '피',
    'q': '큐', 'r': '알', 's': '에스', 't': '티', 'u': '유', 'v': '브이', 'w': '더블유',
    'x': '엑스', 'y': '와이', 'z': '지',
}


def name_josa(ch):
    nm = LETTER_NAME.get(ch, ch)
    code = ord(nm[-1]) - 0xAC00
    return '은' if code % 28 else '는'


# ---------------------------------------------------------------------------
# E0 — 26 letters (A–Z)
# ---------------------------------------------------------------------------
E0_LETTERS = [
    {'letter': 'a', 'ipa': '/æ/', 'hint': '애', 'desc': '입을 크게 벌려 “애”', 'cue': 'apple', 'cueKo': '사과', 'cuePos': 'start'},
    {'letter': 'b', 'ipa': '/b/', 'hint': '브', 'desc': '두 입술을 톡 터뜨리는 소리', 'cue': 'ball', 'cueKo': '공', 'cuePos': 'start'},
    {'letter': 'c', 'ipa': '/k/', 'hint': '크', 'desc': 'c는 글자 이름 “씨”가 아니라 /k/ 소리예요', 'cue': 'cat', 'cueKo': '고양이', 'cuePos': 'start'},
    {'letter': 'd', 'ipa': '/d/', 'hint': '드', 'desc': '혀끝을 윗잇몸에 대고 내는 소리', 'cue': 'dog', 'cueKo': '개', 'cuePos': 'start'},
    {'letter': 'e', 'ipa': '/e/', 'hint': '에', 'desc': '입을 살짝 벌려 “에”', 'cue': 'egg', 'cueKo': '달걀', 'cuePos': 'start'},
    {'letter': 'f', 'ipa': '/f/', 'hint': '프', 'desc': '윗니로 아랫입술을 살짝 물고 바람을 내요', 'cue': 'fish', 'cueKo': '물고기', 'cuePos': 'start'},
    {'letter': 'g', 'ipa': '/g/', 'hint': '그', 'desc': '목 뒤에서 나는 “그” 소리', 'cue': 'goat', 'cueKo': '염소', 'cuePos': 'start'},
    {'letter': 'h', 'ipa': '/h/', 'hint': '흐', 'desc': '숨을 가볍게 내보내는 “흐” 소리', 'cue': 'hat', 'cueKo': '모자', 'cuePos': 'start'},
    {'letter': 'i', 'ipa': '/ɪ/', 'hint': '이', 'desc': '짧게 “이”', 'cue': 'igloo', 'cueKo': '이글루', 'cuePos': 'start'},
    {'letter': 'j', 'ipa': '/dʒ/', 'hint': '즈', 'desc': '“즈”와 “쥬” 사이의 소리', 'cue': 'jam', 'cueKo': '잼', 'cuePos': 'start'},
    {'letter': 'k', 'ipa': '/k/', 'hint': '크', 'desc': 'c와 같은 /k/ 소리예요', 'cue': 'kite', 'cueKo': '연', 'cuePos': 'start'},
    {'letter': 'l', 'ipa': '/l/', 'hint': '를', 'desc': '혀끝을 윗니 뒤에 대고 내는 “를” 소리', 'cue': 'lion', 'cueKo': '사자', 'cuePos': 'start'},
    {'letter': 'm', 'ipa': '/m/', 'hint': '므', 'desc': '입술을 다물고 “음” 하는 소리', 'cue': 'map', 'cueKo': '지도', 'cuePos': 'start'},
    {'letter': 'n', 'ipa': '/n/', 'hint': '느', 'desc': '혀끝을 윗니 뒤에 대고 내는 “느” 소리', 'cue': 'nest', 'cueKo': '둥지', 'cuePos': 'start'},
    {'letter': 'o', 'ipa': '/ɑ/', 'hint': '아', 'desc': '입을 동그랗게 벌려 “아”', 'cue': 'octopus', 'cueKo': '문어', 'cuePos': 'start'},
    {'letter': 'p', 'ipa': '/p/', 'hint': '프', 'desc': '두 입술을 톡 터뜨리는 소리', 'cue': 'pig', 'cueKo': '돼지', 'cuePos': 'start'},
    {'letter': 'q', 'ipa': '/kw/', 'hint': '쿠', 'desc': 'q는 보통 qu로 /kw/(크+우) 소리예요', 'cue': 'queen', 'cueKo': '여왕', 'cuePos': 'start'},
    {'letter': 'r', 'ipa': '/r/', 'hint': '르', 'desc': '혀를 말아 올려 “르”', 'cue': 'rabbit', 'cueKo': '토끼', 'cuePos': 'start'},
    {'letter': 's', 'ipa': '/s/', 'hint': '스', 'desc': '이 사이로 바람을 내보내는 소리', 'cue': 'sun', 'cueKo': '해', 'cuePos': 'start'},
    {'letter': 't', 'ipa': '/t/', 'hint': '트', 'desc': '혀끝을 입천장에 톡 대고 내는 소리', 'cue': 'top', 'cueKo': '팽이', 'cuePos': 'start'},
    {'letter': 'u', 'ipa': '/ʌ/', 'hint': '어', 'desc': '짧게 “어”', 'cue': 'umbrella', 'cueKo': '우산', 'cuePos': 'start'},
    {'letter': 'v', 'ipa': '/v/', 'hint': '브', 'desc': '윗니로 아랫입술을 살짝 물고 “브”', 'cue': 'van', 'cueKo': '밴', 'cuePos': 'start'},
    {'letter': 'w', 'ipa': '/w/', 'hint': '우', 'desc': '입술을 동그랗게 오므려 “우”', 'cue': 'web', 'cueKo': '거미줄', 'cuePos': 'start'},
    {'letter': 'x', 'ipa': '/ks/', 'hint': '크스', 'desc': 'x는 보통 끝소리 /ks/(크스) 소리예요 — box의 마지막 소리', 'cue': 'box', 'cueKo': '상자', 'cuePos': 'end'},
    {'letter': 'y', 'ipa': '/j/', 'hint': '이', 'desc': '“이”에서 시작하는 부드러운 소리', 'cue': 'yak', 'cueKo': '야크', 'cuePos': 'start'},
    {'letter': 'z', 'ipa': '/z/', 'hint': '즈', 'desc': 's의 짝꿍 /z/ — “즈”', 'cue': 'zebra', 'cueKo': '얼룩말', 'cuePos': 'start'},
]

# ---------------------------------------------------------------------------
# E2 — 단모음 u·e + 나머지 자음 (60단어) + E1 짝꿍 24
# ---------------------------------------------------------------------------
E2_WORDS = {
    # u
    'sun': {'ko': '해', 'ipa': '/sʌn/', 'vowel': 'u', 'img': 'sun'},
    'run': {'ko': '달리다', 'ipa': '/rʌn/', 'vowel': 'u'},
    'cut': {'ko': '자르다', 'ipa': '/kʌt/', 'vowel': 'u'},
    'nut': {'ko': '견과류', 'ipa': '/nʌt/', 'vowel': 'u'},
    'bus': {'ko': '버스', 'ipa': '/bʌs/', 'vowel': 'u', 'img': 'en_bus'},
    'mug': {'ko': '머그컵', 'ipa': '/mʌg/', 'vowel': 'u', 'img': 'en_mug'},
    'rug': {'ko': '양탄자', 'ipa': '/rʌg/', 'vowel': 'u', 'img': 'carpet'},
    'tub': {'ko': '욕조', 'ipa': '/tʌb/', 'vowel': 'u', 'img': 'en_tub'},
    'gum': {'ko': '풍선껌', 'ipa': '/gʌm/', 'vowel': 'u'},
    'bun': {'ko': '동그란 빵', 'ipa': '/bʌn/', 'vowel': 'u'},
    'fun': {'ko': '재미', 'ipa': '/fʌn/', 'vowel': 'u'},
    'pup': {'ko': '강아지', 'ipa': '/pʌp/', 'vowel': 'u', 'img': 'en_pup'},
    'bud': {'ko': '꽃봉오리', 'ipa': '/bʌd/', 'vowel': 'u', 'img': 'flower_bud_v4'},
    'mud': {'ko': '진흙', 'ipa': '/mʌd/', 'vowel': 'u', 'img': 'dirt_pile_v4'},
    'hug': {'ko': '안아주기', 'ipa': '/hʌg/', 'vowel': 'u', 'img': 'sit_hug'},
    'jug': {'ko': '주전자', 'ipa': '/dʒʌg/', 'vowel': 'u', 'img': 'en_jug'},
    'cub': {'ko': '새끼 곰', 'ipa': '/kʌb/', 'vowel': 'u', 'img': 'en_cub'},
    'hut': {'ko': '오두막', 'ipa': '/hʌt/', 'vowel': 'u', 'img': 'en_hut'},
    # e
    'red': {'ko': '빨간', 'ipa': '/red/', 'vowel': 'e', 'img': 'red_color_v3'},
    'ten': {'ko': '열', 'ipa': '/ten/', 'vowel': 'e'},
    'hen': {'ko': '암탉', 'ipa': '/hen/', 'vowel': 'e', 'img': 'hen'},
    'net': {'ko': '그물', 'ipa': '/net/', 'vowel': 'e', 'img': 'en_net'},
    'wet': {'ko': '젖은', 'ipa': '/wet/', 'vowel': 'e'},
    'vet': {'ko': '수의사', 'ipa': '/vet/', 'vowel': 'e'},
    'jet': {'ko': '제트기', 'ipa': '/dʒet/', 'vowel': 'e', 'img': 'en_jet'},
    'web': {'ko': '거미줄', 'ipa': '/web/', 'vowel': 'e', 'img': 'en_web'},
    'leg': {'ko': '다리', 'ipa': '/leg/', 'vowel': 'e'},
    'peg': {'ko': '빨래집게', 'ipa': '/peg/', 'vowel': 'e'},
    'egg': {'ko': '달걀', 'ipa': '/eg/', 'vowel': 'e', 'img': 'egg'},
    'yes': {'ko': '응', 'ipa': '/jes/', 'vowel': 'e'},
    'men': {'ko': '남자들', 'ipa': '/men/', 'vowel': 'e'},
    'beg': {'ko': '애원하다', 'ipa': '/beg/', 'vowel': 'e'},
    'fed': {'ko': '먹이를 주다', 'ipa': '/fed/', 'vowel': 'e'},
    'get': {'ko': '얻다', 'ipa': '/get/', 'vowel': 'e'},
    'let': {'ko': '놓아주다', 'ipa': '/let/', 'vowel': 'e'},
    'met': {'ko': '만나다', 'ipa': '/met/', 'vowel': 'e'},
    'pet': {'ko': '애완동물', 'ipa': '/pet/', 'vowel': 'e'},
    'gem': {'ko': '보석', 'ipa': '/dʒem/', 'vowel': 'e', 'img': 'en_gem'},
    # i
    'wig': {'ko': '가발', 'ipa': '/wɪg/', 'vowel': 'i', 'img': 'en_wig'},
    'fig': {'ko': '무화과', 'ipa': '/fɪg/', 'vowel': 'i'},
    'bin': {'ko': '쓰레기통', 'ipa': '/bɪn/', 'vowel': 'i', 'img': 'en_bin'},
    'win': {'ko': '이기다', 'ipa': '/wɪn/', 'vowel': 'i'},
    'lip': {'ko': '입술', 'ipa': '/lɪp/', 'vowel': 'i', 'img': 'lips_v3'},
    'zip': {'ko': '지퍼', 'ipa': '/zɪp/', 'vowel': 'i'},
    'kit': {'ko': '도구 상자', 'ipa': '/kɪt/', 'vowel': 'i'},
    'hit': {'ko': '치다', 'ipa': '/hɪt/', 'vowel': 'i'},
    'bit': {'ko': '작은 조각', 'ipa': '/bɪt/', 'vowel': 'i'},
    'fit': {'ko': '꼭 맞다', 'ipa': '/fɪt/', 'vowel': 'i'},
    'six': {'ko': '여섯', 'ipa': '/sɪks/', 'vowel': 'i'},
    'fix': {'ko': '고치다', 'ipa': '/fɪks/', 'vowel': 'i'},
    'mix': {'ko': '섞다', 'ipa': '/mɪks/', 'vowel': 'i'},
    'quiz': {'ko': '퀴즈', 'ipa': '/kwɪz/', 'vowel': 'i'},
    'quit': {'ko': '그만두다', 'ipa': '/kwɪt/', 'vowel': 'i'},
    # o / a
    'fog': {'ko': '안개', 'ipa': '/fɑg/', 'vowel': 'o', 'img': 'en_fog'},
    'hop': {'ko': '깡충 뛰기', 'ipa': '/hɑp/', 'vowel': 'o', 'img': 'hop_hop_v3'},
    'nod': {'ko': '끄덕이기', 'ipa': '/nɑd/', 'vowel': 'o', 'img': 'nodding_v3'},
    'rod': {'ko': '낚싯대', 'ipa': '/rɑd/', 'vowel': 'o'},
    'jam': {'ko': '잼', 'ipa': '/dʒæm/', 'vowel': 'a', 'img': 'jam_v4'},
    'yak': {'ko': '야크', 'ipa': '/jæk/', 'vowel': 'a', 'img': 'en_yak'},
    'wax': {'ko': '촛농', 'ipa': '/wæks/', 'vowel': 'a', 'img': 'candle_wax_v4'},
}

# E1 단어 중 E2 최소대립쌍 상대로 E2 스프라이트에 함께 녹음하는 짝꿍 24개
E2_EXTRAS = {
    'cat': {'ko': '고양이', 'ipa': '/kæt/', 'vowel': 'a', 'img': 'mama_cat_v3'},
    'cot': {'ko': '아기 침대', 'ipa': '/kɑt/', 'vowel': 'o', 'img': 'en_cot'},
    'hat': {'ko': '챙 넓은 모자', 'ipa': '/hæt/', 'vowel': 'a', 'img': 'en_hat'},
    'hot': {'ko': '뜨거운', 'ipa': '/hɑt/', 'vowel': 'o'},
    'bad': {'ko': '나쁜', 'ipa': '/bæd/', 'vowel': 'a'},
    'bed': {'ko': '침대', 'ipa': '/bed/', 'vowel': 'e'},
    'bag': {'ko': '가방', 'ipa': '/bæg/', 'vowel': 'a', 'img': 'school_bag_v4'},
    'big': {'ko': '큰', 'ipa': '/bɪg/', 'vowel': 'i'},
    'pig': {'ko': '돼지', 'ipa': '/pɪg/', 'vowel': 'i', 'img': 'pig'},
    'mat': {'ko': '매트', 'ipa': '/mæt/', 'vowel': 'a', 'img': 'en_mat'},
    'pot': {'ko': '냄비', 'ipa': '/pɑt/', 'vowel': 'o', 'img': 'en_pot'},
    'fan': {'ko': '선풍기', 'ipa': '/fæn/', 'vowel': 'a', 'img': 'en_fan'},
    'cup': {'ko': '컵', 'ipa': '/kʌp/', 'vowel': 'u', 'img': 'tea_cup_v3'},
    'pen': {'ko': '펜', 'ipa': '/pen/', 'vowel': 'e'},
    'pin': {'ko': '핀', 'ipa': '/pɪn/', 'vowel': 'i'},
    'sit': {'ko': '앉다', 'ipa': '/sɪt/', 'vowel': 'i'},
    'set': {'ko': '놓다', 'ipa': '/set/', 'vowel': 'e'},
    'dog': {'ko': '개', 'ipa': '/dɔg/', 'vowel': 'o', 'img': 'en_dog'},
    'dig': {'ko': '파다', 'ipa': '/dɪg/', 'vowel': 'i'},
    'top': {'ko': '팽이', 'ipa': '/tɑp/', 'vowel': 'o', 'img': 'en_top'},
    'mop': {'ko': '대걸레', 'ipa': '/mɑp/', 'vowel': 'o', 'img': 'en_mop'},
    'log': {'ko': '통나무', 'ipa': '/lɔg/', 'vowel': 'o', 'img': 'en_log'},
    'fox': {'ko': '여우', 'ipa': '/fɑks/', 'vowel': 'o', 'img': 'en_fox'},
}

# E2 쌍: (a, b, kind)  kind 'minimal' = 같은 길이에서 한 글자만 다름 / 'contrast' = 소리 짝 대조
E2_PAIRS = [
    # 모음 대립 (a·e·i·o·u)
    ('cat', 'cut', 'minimal'), ('cot', 'cut', 'minimal'), ('hat', 'hut', 'minimal'),
    ('hot', 'hut', 'minimal'), ('bad', 'bud', 'minimal'), ('bed', 'bud', 'minimal'),
    ('bag', 'beg', 'minimal'), ('big', 'beg', 'minimal'), ('pig', 'peg', 'minimal'),
    ('mat', 'met', 'minimal'), ('pot', 'pet', 'minimal'), ('fan', 'fun', 'minimal'),
    ('cup', 'pup', 'minimal'), ('net', 'nut', 'minimal'), ('gum', 'gem', 'minimal'),
    ('bun', 'bin', 'minimal'), ('red', 'rod', 'minimal'), ('fog', 'fig', 'minimal'),
    ('leg', 'log', 'minimal'), ('fox', 'fix', 'minimal'),
    # 첫·끝소리 대립
    ('sun', 'run', 'minimal'), ('cut', 'nut', 'minimal'), ('nut', 'hut', 'minimal'),
    ('bus', 'bun', 'minimal'), ('mug', 'rug', 'minimal'), ('mug', 'hug', 'minimal'),
    ('rug', 'jug', 'minimal'), ('tub', 'cub', 'minimal'),
    ('bud', 'mud', 'minimal'), ('bun', 'fun', 'minimal'), ('red', 'fed', 'minimal'),
    ('fed', 'bed', 'minimal'), ('ten', 'hen', 'minimal'), ('ten', 'men', 'minimal'),
    ('net', 'wet', 'minimal'), ('net', 'jet', 'minimal'), ('net', 'vet', 'minimal'),
    ('net', 'pet', 'minimal'), ('net', 'let', 'minimal'), ('wet', 'vet', 'minimal'),
    ('jet', 'pet', 'minimal'), ('let', 'get', 'minimal'), ('let', 'pet', 'minimal'),
    ('web', 'wet', 'minimal'), ('leg', 'peg', 'minimal'), ('beg', 'peg', 'minimal'),
    ('wig', 'fig', 'minimal'), ('bin', 'win', 'minimal'), ('lip', 'zip', 'minimal'),
    ('kit', 'hit', 'minimal'), ('kit', 'bit', 'minimal'), ('bit', 'fit', 'minimal'),
    ('six', 'fix', 'minimal'), ('six', 'mix', 'minimal'), ('fix', 'mix', 'minimal'),
    ('quiz', 'quit', 'minimal'), ('nod', 'rod', 'minimal'), ('hop', 'top', 'minimal'),
    ('hop', 'mop', 'minimal'), ('dog', 'fog', 'minimal'), ('log', 'fog', 'minimal'),
    ('cup', 'cub', 'minimal'), ('pen', 'pet', 'minimal'), ('pen', 'peg', 'minimal'),
    ('sit', 'six', 'minimal'), ('set', 'wet', 'minimal'), ('dig', 'fig', 'minimal'),
    ('pin', 'bin', 'minimal'), ('mug', 'jug', 'minimal'),
    # 대조쌍 (최소대립쌍은 아니지만 같은 소리 형태끼리 들어 비교)
    ('egg', 'peg', 'contrast'), ('yes', 'yak', 'contrast'), ('jam', 'yak', 'contrast'),
    ('wax', 'web', 'contrast'),
]

# E2 음소(GPC) 18개 — E1 8개(a i o c t p m s)와 겹치지 않는 나머지 자음 + u·e
E2_PHONEMES = [
    {'letter': 'u', 'ipa': '/ʌ/', 'hint': '어', 'desc': '짧게 “어”', 'cue': 'umbrella', 'cueKo': '우산', 'cuePos': 'start'},
    {'letter': 'e', 'ipa': '/e/', 'hint': '에', 'desc': '입을 살짝 벌려 “에”', 'cue': 'egg', 'cueKo': '달걀', 'cuePos': 'start'},
    {'letter': 'b', 'ipa': '/b/', 'hint': '브', 'desc': '두 입술을 톡 터뜨리는 소리', 'cue': 'ball', 'cueKo': '공', 'cuePos': 'start'},
    {'letter': 'g', 'ipa': '/g/', 'hint': '그', 'desc': '목 뒤에서 나는 “그” 소리', 'cue': 'goat', 'cueKo': '염소', 'cuePos': 'start'},
    {'letter': 'k', 'ipa': '/k/', 'hint': '크', 'desc': 'c와 같은 /k/ 소리예요', 'cue': 'kite', 'cueKo': '연', 'cuePos': 'start'},
    {'letter': 'h', 'ipa': '/h/', 'hint': '흐', 'desc': '숨을 가볍게 내보내는 “흐” 소리', 'cue': 'hat', 'cueKo': '모자', 'cuePos': 'start'},
    {'letter': 'r', 'ipa': '/r/', 'hint': '르', 'desc': '혀를 말아 올려 “르”', 'cue': 'rabbit', 'cueKo': '토끼', 'cuePos': 'start'},
    {'letter': 'l', 'ipa': '/l/', 'hint': '를', 'desc': '혀끝을 윗니 뒤에 대고 내는 “를” 소리', 'cue': 'lion', 'cueKo': '사자', 'cuePos': 'start'},
    {'letter': 'w', 'ipa': '/w/', 'hint': '우', 'desc': '입술을 동그랗게 오므려 “우”', 'cue': 'web', 'cueKo': '거미줄', 'cuePos': 'start'},
    {'letter': 'j', 'ipa': '/dʒ/', 'hint': '즈', 'desc': '“즈”와 “쥬” 사이의 소리', 'cue': 'jam', 'cueKo': '잼', 'cuePos': 'start'},
    {'letter': 'y', 'ipa': '/j/', 'hint': '이', 'desc': '“이”에서 시작하는 부드러운 소리', 'cue': 'yak', 'cueKo': '야크', 'cuePos': 'start'},
    {'letter': 'x', 'ipa': '/ks/', 'hint': '크스', 'desc': 'x는 보통 끝소리 /ks/(크스) 소리예요 — box의 마지막 소리', 'cue': 'box', 'cueKo': '상자', 'cuePos': 'end'},
    {'letter': 'qu', 'ipa': '/kw/', 'hint': '쿠', 'desc': 'qu는 /kw/(크+우) 소리예요', 'cue': 'queen', 'cueKo': '여왕', 'cuePos': 'start'},
    {'letter': 'v', 'ipa': '/v/', 'hint': '브', 'desc': '윗니로 아랫입술을 살짝 물고 “브”', 'cue': 'van', 'cueKo': '밴', 'cuePos': 'start'},
    {'letter': 'z', 'ipa': '/z/', 'hint': '즈', 'desc': 's의 짝꿍 /z/ — “즈”', 'cue': 'zebra', 'cueKo': '얼룩말', 'cuePos': 'start'},
    {'letter': 'd', 'ipa': '/d/', 'hint': '드', 'desc': '혀끝을 윗잇몸에 대고 내는 소리', 'cue': 'dog', 'cueKo': '개', 'cuePos': 'start'},
    {'letter': 'f', 'ipa': '/f/', 'hint': '프', 'desc': '윗니로 아랫입술을 살짝 물고 바람을 내요', 'cue': 'fish', 'cueKo': '물고기', 'cuePos': 'start'},
    {'letter': 'n', 'ipa': '/n/', 'hint': '느', 'desc': '혀끝을 윗니 뒤에 대고 내는 “느” 소리', 'cue': 'nest', 'cueKo': '둥지', 'cuePos': 'start'},
]

E2_SENTENCES = [
    {'id': 'e2-1', 'text': 'The sun is up.', 'answer': 'sun', 'blankIdx': 1,
     'choices': ['sun', 'run'], 'ko': '해가 떴어요.'},
    {'id': 'e2-2', 'text': 'The red hen is in the net.', 'answer': 'net', 'blankIdx': 6,
     'choices': ['net', 'wet'], 'ko': '빨간 암탉이 그물 안에 있어요.'},
    {'id': 'e2-3', 'text': 'The bug is on the rug.', 'answer': 'rug', 'blankIdx': 5,
     'choices': ['rug', 'mug'], 'ko': '벌레가 양탄자 위에 있어요.'},
    {'id': 'e2-4', 'text': 'The pup is in the tub.', 'answer': 'tub', 'blankIdx': 5,
     'choices': ['tub', 'cub'], 'ko': '강아지가 욕조 안에 있어요.'},
    {'id': 'e2-5', 'text': 'The men dig in the mud.', 'answer': 'mud', 'blankIdx': 5,
     'choices': ['mud', 'bud'], 'ko': '남자들이 진흙을 파요.'},
    {'id': 'e2-6', 'text': 'The wet vet has a hat.', 'answer': 'wet', 'blankIdx': 1,
     'choices': ['wet', 'net'], 'ko': '젖은 수의사가 모자를 쓰고 있어요.'},
    {'id': 'e2-7', 'text': 'The gum is in the box.', 'answer': 'gum', 'blankIdx': 1,
     'choices': ['gum', 'gem'], 'ko': '풍선껌이 상자 안에 있어요.'},
    {'id': 'e2-8', 'text': 'The fox is on the log.', 'answer': 'log', 'blankIdx': 5,
     'choices': ['log', 'fog'], 'ko': '여우가 통나무 위에 있어요.'},
    {'id': 'e2-9', 'text': 'The nut is in the cup.', 'answer': 'nut', 'blankIdx': 1,
     'choices': ['nut', 'cut'], 'ko': '견과류가 컵 안에 있어요.'},
    {'id': 'e2-10', 'text': 'Ten men sit on the bus.', 'answer': 'bus', 'blankIdx': 5,
     'choices': ['bus', 'bun'], 'ko': '남자 열 명이 버스에 앉아 있어요.'},
]
E2_SIGHT = {'a', 'the', 'is', 'on', 'in', 'has', 'up'}

# ---------------------------------------------------------------------------
# E3 — 이중자음·연속자음 (60단어)
# ---------------------------------------------------------------------------
E3_WORDS = {
    # sh
    'ship': {'ko': '배', 'ipa': '/ʃɪp/', 'pattern': 'sh', 'img': 'sailboat_v3'},
    'shop': {'ko': '가게', 'ipa': '/ʃɑp/', 'pattern': 'sh', 'img': 'flower_shop_v4'},
    'fish': {'ko': '물고기', 'ipa': '/fɪʃ/', 'pattern': 'sh', 'img': 'fish_v3'},
    'dish': {'ko': '접시', 'ipa': '/dɪʃ/', 'pattern': 'sh', 'img': 'plate_v3'},
    'wash': {'ko': '씻다', 'ipa': '/wɑʃ/', 'pattern': 'sh', 'img': 'wash_face_v3'},
    'wish': {'ko': '소원', 'ipa': '/wɪʃ/', 'pattern': 'sh'},
    'shell': {'ko': '조개껍데기', 'ipa': '/ʃel/', 'pattern': 'sh', 'img': 'en_shell'},
    'brush': {'ko': '솔', 'ipa': '/brʌʃ/', 'pattern': 'sh', 'img': 'brush_v3'},
    # ch
    'chin': {'ko': '턱', 'ipa': '/tʃɪn/', 'pattern': 'ch'},
    'chop': {'ko': '자르다', 'ipa': '/tʃɑp/', 'pattern': 'ch'},
    'chip': {'ko': '얇은 조각', 'ipa': '/tʃɪp/', 'pattern': 'ch'},
    'chick': {'ko': '병아리', 'ipa': '/tʃɪk/', 'pattern': 'ch', 'img': 'new_chick_v3'},
    'chest': {'ko': '가슴', 'ipa': '/tʃest/', 'pattern': 'ch'},
    'chess': {'ko': '체스', 'ipa': '/tʃes/', 'pattern': 'ch'},
    'lunch': {'ko': '점심', 'ipa': '/lʌntʃ/', 'pattern': 'ch', 'img': 'school_meal_v3'},
    'bunch': {'ko': '다발', 'ipa': '/bʌntʃ/', 'pattern': 'ch'},
    # th
    'thin': {'ko': '얇은', 'ipa': '/θɪn/', 'pattern': 'th'},
    'then': {'ko': '그러면', 'ipa': '/ðen/', 'pattern': 'th'},
    'this': {'ko': '이것', 'ipa': '/ðɪs/', 'pattern': 'th'},
    'with': {'ko': '~와 함께', 'ipa': '/wɪð/', 'pattern': 'th'},
    'bath': {'ko': '목욕', 'ipa': '/bæθ/', 'pattern': 'th'},
    'path': {'ko': '오솔길', 'ipa': '/pæθ/', 'pattern': 'th', 'img': 'dirt_road_v4'},
    'math': {'ko': '수학', 'ipa': '/mæθ/', 'pattern': 'th'},
    'moth': {'ko': '나방', 'ipa': '/mɔθ/', 'pattern': 'th', 'img': 'en_moth'},
    'thick': {'ko': '두꺼운', 'ipa': '/θɪk/', 'pattern': 'th'},
    # ck
    'duck': {'ko': '오리', 'ipa': '/dʌk/', 'pattern': 'ck', 'img': 'en_duck'},
    'sock': {'ko': '양말', 'ipa': '/sɑk/', 'pattern': 'ck', 'img': 'en_sock'},
    'lock': {'ko': '자물쇠', 'ipa': '/lɑk/', 'pattern': 'ck', 'img': 'lock_v3'},
    'rock': {'ko': '바위', 'ipa': '/rɑk/', 'pattern': 'ck', 'img': 'en_rock'},
    'back': {'ko': '뒤(등)', 'ipa': '/bæk/', 'pattern': 'ck'},
    'pack': {'ko': '짐을 싸다', 'ipa': '/pæk/', 'pattern': 'ck'},
    'pick': {'ko': '고르다', 'ipa': '/pɪk/', 'pattern': 'ck'},
    'peck': {'ko': '쪼다', 'ipa': '/pek/', 'pattern': 'ck'},
    # ng
    'ring': {'ko': '반지', 'ipa': '/rɪŋ/', 'pattern': 'ng', 'img': 'en_ring'},
    'king': {'ko': '왕', 'ipa': '/kɪŋ/', 'pattern': 'ng', 'img': 'en_king'},
    'wing': {'ko': '날개', 'ipa': '/wɪŋ/', 'pattern': 'ng', 'img': 'en_wing'},
    'sing': {'ko': '노래하다', 'ipa': '/sɪŋ/', 'pattern': 'ng'},
    'song': {'ko': '노래', 'ipa': '/sɔŋ/', 'pattern': 'ng'},
    'long': {'ko': '긴', 'ipa': '/lɔŋ/', 'pattern': 'ng'},
    'hang': {'ko': '매달다', 'ipa': '/hæŋ/', 'pattern': 'ng'},
    # wh
    'when': {'ko': '언제', 'ipa': '/wen/', 'pattern': 'wh'},
    'whip': {'ko': '채찍', 'ipa': '/wɪp/', 'pattern': 'wh'},
    'which': {'ko': '어느 것', 'ipa': '/wɪtʃ/', 'pattern': 'wh'},
    'whisk': {'ko': '거품기', 'ipa': '/wɪsk/', 'pattern': 'wh'},
    # blends
    'frog': {'ko': '개구리', 'ipa': '/frɑg/', 'pattern': 'fr', 'img': 'frog'},
    'crab': {'ko': '게', 'ipa': '/kræb/', 'pattern': 'cr', 'img': 'crab'},
    'grab': {'ko': '움켜잡다', 'ipa': '/græb/', 'pattern': 'gr'},
    'drum': {'ko': '북', 'ipa': '/drʌm/', 'pattern': 'dr', 'img': 'en_drum'},
    'flag': {'ko': '깃발', 'ipa': '/flæg/', 'pattern': 'fl', 'img': 'flag_v4'},
    'star': {'ko': '별', 'ipa': '/stɑr/', 'pattern': 'st', 'img': 'en_star'},
    'stop': {'ko': '멈추다', 'ipa': '/stɑp/', 'pattern': 'st'},
    'swim': {'ko': '수영하다', 'ipa': '/swɪm/', 'pattern': 'sw', 'img': 'en_swim'},
    'desk': {'ko': '책상', 'ipa': '/desk/', 'pattern': 'sk', 'img': 'desk_v4'},
    'tent': {'ko': '텐트', 'ipa': '/tent/', 'pattern': 'nt', 'img': 'camping_v3'},
    'lamp': {'ko': '램프', 'ipa': '/læmp/', 'pattern': 'mp', 'img': 'en_lamp'},
    'nest': {'ko': '둥지', 'ipa': '/nest/', 'pattern': 'st', 'img': 'en_nest'},
    'hand': {'ko': '손', 'ipa': '/hænd/', 'pattern': 'nd', 'img': 'en_hand'},
    'milk': {'ko': '우유', 'ipa': '/mɪlk/', 'pattern': 'lk', 'img': 'milk_bottle_v3'},
    'jump': {'ko': '점프하다', 'ipa': '/dʒʌmp/', 'pattern': 'mp'},
    'gift': {'ko': '선물', 'ipa': '/gɪft/', 'pattern': 'ft', 'img': 'en_gift'},
}

# E3 쌍: (a, b, kind) — minimal 은 같은 길이 · 한 글자만 다름. contrast 는 같은 패턴/비슷한 소리 대조.
E3_PAIRS = [
    ('ship', 'chip', 'minimal'), ('ship', 'shop', 'minimal'), ('ship', 'whip', 'minimal'),
    ('shop', 'chop', 'minimal'), ('chip', 'chop', 'minimal'), ('chip', 'chin', 'minimal'),
    ('chin', 'thin', 'minimal'), ('thin', 'this', 'minimal'), ('with', 'wish', 'minimal'),
    ('fish', 'dish', 'minimal'), ('bath', 'path', 'minimal'), ('bath', 'math', 'minimal'),
    ('math', 'moth', 'minimal'), ('wash', 'wish', 'minimal'),
    ('sock', 'lock', 'minimal'), ('sock', 'rock', 'minimal'), ('lock', 'rock', 'minimal'),
    ('back', 'pack', 'minimal'), ('pick', 'pack', 'minimal'), ('peck', 'pack', 'minimal'),
    ('ring', 'king', 'minimal'), ('ring', 'wing', 'minimal'), ('king', 'wing', 'minimal'),
    ('ring', 'sing', 'minimal'), ('sing', 'song', 'minimal'), ('song', 'long', 'minimal'),
    ('hang', 'hand', 'minimal'), ('when', 'then', 'minimal'), ('thin', 'then', 'minimal'),
    ('whip', 'chip', 'minimal'), ('chick', 'thick', 'minimal'), ('chest', 'chess', 'minimal'),
    ('lunch', 'bunch', 'minimal'), ('stop', 'shop', 'minimal'), ('crab', 'grab', 'minimal'),
    # 대조쌍 — 같은 디그래프/블렌드 패턴으로 한 번 더 귀를 여는 쌍
    ('shell', 'brush', 'contrast'), ('duck', 'drum', 'contrast'), ('frog', 'flag', 'contrast'),
    ('star', 'stop', 'contrast'), ('swim', 'stop', 'contrast'), ('desk', 'tent', 'contrast'),
    ('lamp', 'milk', 'contrast'), ('nest', 'gift', 'contrast'), ('jump', 'lamp', 'contrast'),
    ('which', 'whisk', 'contrast'),
]

# E3 음소(GPC) 12개 — 디그래프 6 + 대표 블렌드 6
E3_PHONEMES = [
    {'letter': 'sh', 'ipa': '/ʃ/', 'hint': '쉬', 'desc': DIGRAPH_GUIDE['sh']['desc'], 'cue': 'ship', 'cueKo': '배', 'cuePos': 'start'},
    {'letter': 'ch', 'ipa': '/tʃ/', 'hint': '취', 'desc': DIGRAPH_GUIDE['ch']['desc'], 'cue': 'chair', 'cueKo': '의자', 'cuePos': 'start'},
    {'letter': 'th', 'ipa': '/θ/', 'hint': '쓰', 'desc': DIGRAPH_GUIDE['th']['desc'], 'cue': 'thumb', 'cueKo': '엄지', 'cuePos': 'start'},
    {'letter': 'ck', 'ipa': '/k/', 'hint': '크', 'desc': DIGRAPH_GUIDE['ck']['desc'], 'cue': 'duck', 'cueKo': '오리', 'cuePos': 'end'},
    {'letter': 'ng', 'ipa': '/ŋ/', 'hint': '응', 'desc': DIGRAPH_GUIDE['ng']['desc'], 'cue': 'ring', 'cueKo': '반지', 'cuePos': 'end'},
    {'letter': 'wh', 'ipa': '/w/', 'hint': '우', 'desc': DIGRAPH_GUIDE['wh']['desc'], 'cue': 'whale', 'cueKo': '고래', 'cuePos': 'start'},
    {'letter': 'st', 'ipa': '/st/', 'hint': '스트', 'desc': 's와 t를 이어 붙여 “스트” — 두 소리가 함께 나요', 'cue': 'star', 'cueKo': '별', 'cuePos': 'start'},
    {'letter': 'dr', 'ipa': '/dr/', 'hint': '드르', 'desc': 'd와 r을 이어 붙여 “드르”', 'cue': 'drum', 'cueKo': '북', 'cuePos': 'start'},
    {'letter': 'fl', 'ipa': '/fl/', 'hint': '플르', 'desc': 'f와 l을 이어 붙여 “플르”', 'cue': 'flag', 'cueKo': '깃발', 'cuePos': 'start'},
    {'letter': 'tr', 'ipa': '/tr/', 'hint': '트르', 'desc': 't와 r을 이어 붙여 “트르”', 'cue': 'train', 'cueKo': '기차', 'cuePos': 'start'},
    {'letter': 'gr', 'ipa': '/gr/', 'hint': '그르', 'desc': 'g와 r을 이어 붙여 “그르”', 'cue': 'grape', 'cueKo': '포도', 'cuePos': 'start'},
    {'letter': 'sw', 'ipa': '/sw/', 'hint': '스우', 'desc': 's와 w를 이어 붙여 “스우”', 'cue': 'swan', 'cueKo': '백조', 'cuePos': 'start'},
]

E3_SENTENCES = [
    {'id': 'e3-1', 'text': 'The ship is big.', 'answer': 'ship', 'blankIdx': 1,
     'choices': ['ship', 'chip'], 'ko': '배가 커요.'},
    {'id': 'e3-2', 'text': 'The fish is in the dish.', 'answer': 'dish', 'blankIdx': 5,
     'choices': ['dish', 'fish'], 'ko': '물고기가 접시 안에 있어요.'},
    {'id': 'e3-3', 'text': 'The sock is on the bed.', 'answer': 'sock', 'blankIdx': 1,
     'choices': ['sock', 'lock'], 'ko': '양말이 침대 위에 있어요.'},
    {'id': 'e3-4', 'text': 'The ring is on the hand.', 'answer': 'hand', 'blankIdx': 5,
     'choices': ['hand', 'hang'], 'ko': '반지가 손에 있어요.'},
    {'id': 'e3-5', 'text': 'The frog is on the log.', 'answer': 'log', 'blankIdx': 5,
     'choices': ['log', 'fog'], 'ko': '개구리가 통나무 위에 있어요.'},
    {'id': 'e3-6', 'text': 'The king has a ring.', 'answer': 'ring', 'blankIdx': 4,
     'choices': ['ring', 'wing'], 'ko': '왕이 반지를 가지고 있어요.'},
    {'id': 'e3-7', 'text': 'The thin moth is on the lamp.', 'answer': 'moth', 'blankIdx': 2,
     'choices': ['moth', 'math'], 'ko': '얇은 나방이 램프 위에 있어요.'},
    {'id': 'e3-8', 'text': 'The bath is hot.', 'answer': 'bath', 'blankIdx': 1,
     'choices': ['bath', 'path'], 'ko': '목욕물이 뜨거워요.'},
    {'id': 'e3-9', 'text': 'The hen has a chick.', 'answer': 'chick', 'blankIdx': 4,
     'choices': ['chick', 'thick'], 'ko': '암탉에게 병아리가 있어요.'},
    {'id': 'e3-10', 'text': 'The crab can grab the fish.', 'answer': 'grab', 'blankIdx': 3,
     'choices': ['grab', 'crab'], 'ko': '게가 물고기를 움켜잡을 수 있어요.'},
]
E3_SIGHT = {'a', 'the', 'is', 'on', 'in', 'has', 'up', 'can', 'we'}

# E1 단어(문장 검사용 — E1 데이터는 index.html이 아니라 en-audio-e1.js 에서 읽는다)
E1_WORDS_FOR_CHECK = {
    'cat', 'cot', 'cap', 'cop', 'hat', 'hot', 'bag', 'bug', 'pin', 'pen', 'sit', 'set',
    'big', 'bed', 'bad', 'cup', 'dog', 'dig', 'pig', 'mat', 'map', 'pan', 'pot', 'mop',
    'top', 'box', 'fox', 'log', 'van', 'fan',
}

# ---------------------------------------------------------------------------
# 신규 클레이 그림 30장 (E2 15 + E3 15) — 기존 '말랑 클레이' 룩 그대로
# ---------------------------------------------------------------------------
IMAGE_STYLE = ('cute 3D polymer clay {subject}, soft pastel {color} studio background, '
               'handmade clay texture with subtle fingerprints, soft rounded studio lighting, '
               'centered square composition, no text, no letters, no numbers, no watermark')

IMAGE_PROMPTS = {
    # E2 (15)
    'en_bus':  ('a cute small yellow school bus with round windows and black wheels', 'sky blue'),
    'en_mug':  ('a cozy round ceramic mug with a handle and a tiny heart on the side', 'cream'),
    'en_tub':  ('a small white bathtub with a soft blue bubble bath and a tiny toy boat floating', 'sky blue'),
    'en_pup':  ('a cute happy puppy sitting with big floppy ears and a wagging tail', 'soft pink'),
    'en_jug':  ('a round ceramic pitcher jug with a curved handle and a pouring spout', 'warm yellow'),
    'en_cub':  ('a cute small fluffy baby bear cub sitting', 'mint green'),
    'en_hut':  ('a tiny round wooden hut with a straw thatched roof', 'sky blue'),
    'en_jet':  ('a cute small toy jet airplane with rounded wings and a round nose', 'lavender'),
    'en_net':  ('a wooden butterfly net with a soft mesh bag', 'mint green'),
    'en_wig':  ('a fluffy curly colorful clown wig resting on a small stand', 'peach'),
    'en_bin':  ('a small round trash bin with a lid and a foot pedal', 'soft pink'),
    'en_fog':  ('soft fluffy white clouds of fog drifting over a tiny green hill', 'sky blue'),
    'en_yak':  ('a cute fluffy furry shaggy yak standing with curved horns', 'lavender'),
    'en_gem':  ('a sparkling cut blue gemstone jewel with small sparkles', 'cream'),
    'en_web':  ('a delicate round spider web with a tiny friendly smiling spider', 'mint green'),
    # E3 (15)
    'en_duck': ('a cute yellow duckling swimming on a tiny gentle wave', 'sky blue'),
    'en_sock': ('a pair of cozy striped knitted socks side by side', 'warm yellow'),
    'en_rock': ('a smooth gray boulder rock with two small pebbles beside it', 'sky blue'),
    'en_ring': ('a shiny gold ring with a sparkling diamond stone', 'soft pink'),
    'en_king': ('a cute friendly king figure wearing a golden crown and a red cape', 'lavender'),
    'en_wing': ('a pair of soft white bird wings spread gently', 'sky blue'),
    'en_shell': ('a pretty pink spiral seashell with soft ridged pattern', 'cream'),
    'en_drum': ('a colorful toy drum with two wooden drumsticks', 'peach'),
    'en_star': ('a bright smiling yellow five-pointed star', 'navy blue'),
    'en_swim': ('a cute kid floating inside a round swimming ring on gentle blue water', 'sky blue'),
    'en_lamp': ('a cozy table lamp with a round glowing warm shade', 'lavender'),
    'en_nest': ('a woven twig bird nest with three little blue eggs', 'mint green'),
    'en_hand': ('an open friendly palm of a hand with five fingers', 'soft pink'),
    'en_moth': ('a soft fuzzy moth with wide patterned wings', 'lavender'),
    'en_gift': ('a wrapped gift box tied with a ribbon bow', 'peach'),
}

# E2·E3 단어에 붙는 새 그림 키 (30개) — 나머지는 CWQ_IMG 재사용 또는 글자 카드
NEW_IMAGE_KEYS = list(IMAGE_PROMPTS.keys())


def pivot(a, b):
    """두 단어의 차이 위치와 종류를 판정한다.
    반환: (kind, diffIdx, focus, detail) — kind: 'vowel' | 'digraph' | 'blend' | 'consonant' | 'contrast'
    """
    if len(a) == len(b):
        diffs = [i for i in range(len(a)) if a[i] != b[i]]
    else:
        diffs = []
    if len(a) == len(b) and len(diffs) == 1:
        d = diffs[0]
        if a[d] in VOWEL_GUIDE and b[d] in VOWEL_GUIDE:
            return ('minimal', d, 'vowel', (a[d], b[d]))
        # 디그래프: d 위치에서 두 글자 덩어리가 다르고 그 둘 다 DIGRAPH_GUIDE (예: sh↔ch, ch↔th, wh↔ch)
        if d + 1 < len(a) and a[d + 1] == b[d + 1]:
            ca, cb = a[d:d + 2], b[d:d + 2]
            if ca in DIGRAPH_GUIDE and cb in DIGRAPH_GUIDE:
                return ('minimal', d, 'digraph', (ca, cb))
        # 블렌드: d 와 d+1 둘 다 다르고 두 글자 덩어리 모두 BLEND_GUIDE
        if d + 1 < len(a) and a[d + 1] != b[d + 1]:
            ca, cb = a[d:d + 2], b[d:d + 2]
            if ca in BLEND_GUIDE and cb in BLEND_GUIDE:
                return ('minimal', d, 'blend', (ca, cb))
        return ('minimal', d, 'consonant', (a[d], b[d]))
    return ('contrast', -1, 'contrast', (a, b))


def validate():
    """콘텐츠 원장 자체 검사 — 빌더가 호출한다."""
    errs = []
    # E0
    if len(E0_LETTERS) != 26 or [x['letter'] for x in E0_LETTERS] != list('abcdefghijklmnopqrstuvwxyz'):
        errs.append('E0 letters')
    for x in E0_LETTERS:
        if x['cuePos'] == 'start' and x['cue'][0] != x['letter']:
            errs.append('E0 cue start ' + x['letter'])
        if x['cuePos'] == 'end' and x['cue'][-1] != x['letter']:
            errs.append('E0 cue end ' + x['letter'])
    # E2
    if len(E2_WORDS) != 60:
        errs.append('E2 words %d' % len(E2_WORDS))
    if set(E2_WORDS) & E1_WORDS_FOR_CHECK:
        errs.append('E2 duplicates E1: ' + str(set(E2_WORDS) & E1_WORDS_FOR_CHECK))
    if set(E2_WORDS) & set(E2_EXTRAS):
        errs.append('E2 extras duplicate words')
    for w in E2_WORDS:
        if not re.fullmatch(r'([a-z]{3}|qu[a-z]{2})', w):
            errs.append('E2 not 3 letters ' + w)
        if w.find(E2_WORDS[w]['vowel']) < 0:
            errs.append('E2 vowel idx ' + w)
    for w in E2_EXTRAS:
        if w not in E1_WORDS_FOR_CHECK:
            errs.append('E2 extra not E1 ' + w)
    all2 = dict(E2_WORDS); all2.update(E2_EXTRAS)
    cov = set()
    for a, b, kind in E2_PAIRS:
        if a not in all2 or b not in all2 or a == b:
            errs.append('E2 pair word ' + a + '/' + b)
            continue
        k, d, focus, det = pivot(a, b)
        if kind == 'minimal' and k != 'minimal':
            errs.append('E2 pair not minimal %s/%s %s' % (a, b, k))
        if kind == 'contrast' and k == 'minimal':
            errs.append('E2 contrast is minimal %s/%s' % (a, b))
        cov.add(a); cov.add(b)
    miss = set(E2_WORDS) - cov
    if miss:
        errs.append('E2 uncovered: ' + str(sorted(miss)))
    # E2 phonemes
    if len(E2_PHONEMES) != 18 or len({p['letter'] for p in E2_PHONEMES}) != 18:
        errs.append('E2 phonemes')
    if set(p['letter'] for p in E2_PHONEMES) & {'a', 'i', 'o', 'c', 't', 'p', 'm', 's'}:
        errs.append('E2 phoneme overlaps E1')
    for p in E2_PHONEMES:
        if p['cuePos'] == 'start' and p['cue'][0] != p['letter'][0]:
            errs.append('E2 cue ' + p['letter'])
        if p['cuePos'] == 'end' and p['cue'][-1] != p['letter'][-1]:
            errs.append('E2 cue end ' + p['letter'])
    # E2 sentences
    for s in E2_SENTENCES:
        toks = s['text'].replace('.', '').split(' ')
        if toks[s['blankIdx']].rstrip('.') != s['answer']:
            errs.append('E2 sent blank ' + s['id'])
        for tk in toks:
            low = tk.lower()
            if low not in E2_WORDS and low not in E1_WORDS_FOR_CHECK and low not in E2_SIGHT:
                errs.append('E2 sent word %s %s' % (s['id'], tk))
        a, b = s['choices']
        if a == b or s['answer'] not in s['choices']:
            errs.append('E2 sent choices ' + s['id'])
    # E3
    if len(E3_WORDS) != 60:
        errs.append('E3 words %d' % len(E3_WORDS))
    if set(E3_WORDS) & E1_WORDS_FOR_CHECK or set(E3_WORDS) & set(E2_WORDS) or set(E3_WORDS) & set(E2_EXTRAS):
        errs.append('E3 duplicates')
    for w, info in E3_WORDS.items():
        if info['pattern'] not in DIGRAPH_GUIDE and info['pattern'] not in BLEND_GUIDE:
            errs.append('E3 pattern ' + w)
        elif info['pattern'] not in w:
            errs.append('E3 pattern not in word ' + w + ' ' + info['pattern'])
    cov3 = set()
    for a, b, kind in E3_PAIRS:
        if a not in E3_WORDS or b not in E3_WORDS or a == b:
            errs.append('E3 pair word ' + a + '/' + b)
            continue
        k, d, focus, det = pivot(a, b)
        if kind == 'minimal' and k != 'minimal':
            errs.append('E3 pair not minimal %s/%s (%s)' % (a, b, k))
        if kind == 'contrast' and (len(a) != len(b)):
            errs.append('E3 contrast length %s/%s' % (a, b))
        cov3.add(a); cov3.add(b)
    miss3 = set(E3_WORDS) - cov3
    if miss3:
        errs.append('E3 uncovered: ' + str(sorted(miss3)))
    if len(E3_PHONEMES) != 12 or len({p['letter'] for p in E3_PHONEMES}) != 12:
        errs.append('E3 phonemes')
    for p in E3_PHONEMES:
        if p['cuePos'] == 'start' and not p['cue'].startswith(p['letter']):
            errs.append('E3 cue ' + p['letter'])
        if p['cuePos'] == 'end' and not p['cue'].endswith(p['letter']):
            errs.append('E3 cue end ' + p['letter'])
    for s in E3_SENTENCES:
        toks = s['text'].replace('.', '').split(' ')
        if toks[s['blankIdx']].rstrip('.') != s['answer']:
            errs.append('E3 sent blank ' + s['id'])
        for tk in toks:
            low = tk.lower()
            if (low not in E3_WORDS and low not in E2_WORDS and low not in E1_WORDS_FOR_CHECK
                    and low not in E3_SIGHT):
                errs.append('E3 sent word %s %s' % (s['id'], tk))
        a, b = s['choices']
        if a == b or s['answer'] not in s['choices']:
            errs.append('E3 sent choices ' + s['id'])
    # images
    if len(IMAGE_PROMPTS) != 30:
        errs.append('images %d' % len(IMAGE_PROMPTS))
    used = set()
    for w, info in list(E2_WORDS.items()) + list(E3_WORDS.items()):
        im = info.get('img')
        if im and im.startswith('en_'):
            if im not in IMAGE_PROMPTS:
                errs.append('missing new image prompt ' + im)
            used.add(im)
    unused = set(IMAGE_PROMPTS) - used
    if unused:
        errs.append('unused image prompts: ' + str(sorted(unused)))
    return errs


if __name__ == '__main__':
    e = validate()
    print('validation errors:', len(e))
    for x in e:
        print('  -', x)
    for name, pairs, words in (('E2', E2_PAIRS, dict(E2_WORDS, **E2_EXTRAS)), ('E3', E3_PAIRS, E3_WORDS)):
        mk = sum(1 for a, b, k in pairs if k == 'minimal')
        ck = sum(1 for a, b, k in pairs if k == 'contrast')
        print('%s: %d words, %d pairs (%d minimal, %d contrast), %d questions' % (
            name, len(words), len(pairs), mk, ck, len(pairs) * 2))
    print('E0: %d letters' % len(E0_LETTERS))
    print('new images: %d' % len(IMAGE_PROMPTS))
