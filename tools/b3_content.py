# -*- coding: utf-8 -*-
"""Phase B-3: 영어 파닉스 E4(매직 E) · E5(R-조절 모음) · E6(모음팀·이중모음·묵음) + Dolch 220 하트워드 콘텐츠 원장.

- E4(매직 E, VCe): 60단어(a_e·i_e·o_e·u_e·e_e) + 무음 e 짝꿍(CVC) 22 + 매직/최소/대조 쌍 + 음소 5 + 문장 10
- E5(R-조절 모음): 55단어(ar·or·ore·er·ir·ur) + 짝꿍 11 + 쌍 + 음소 6 + 문장 10
- E6(모음팀·이중모음·묵음): 65단어(ee·ea·ai·ay·oa·ow·oo·ou·oy·oi·au·aw·ew·ue·ui·igh·kn·wr·mb) + 짝꿍 6 + 쌍 + 음소 15 + 문장 10
- Dolch 220 하트워드(Pre-Primer 40 · Primer 52 · Grade 1 41 · Grade 2 46 · Grade 3 41) — 심장(하트) 표시한 까다로운 글자 + 짧은 힌트
- 신규 클레이 그림 36장(E4 13 + E5 11 + E6 12) 프롬프트

빌더(build_en_sprite_b3.py, build_en_data_b3.py, gen_en_images_e456.py)가 함께 읽는다.
E0~E3(기존 B-2 데이터)는 절대 건드리지 않는다.
"""
import re

import b2_content as C2

# ---------------------------------------------------------------------------
# 패턴 가이드 (E4 매직 E · E5 R-조절 · E6 모음팀·이중모음·묵음)
# ---------------------------------------------------------------------------
MAGIC_GUIDE = {
    'a_e': {'ipa': '/eɪ/', 'hint': '에이', 'desc': 'a가 자기 이름 소리 “에이”로 길게 나요. 맨 끝의 e는 소리가 없어요.'},
    'i_e': {'ipa': '/aɪ/', 'hint': '아이', 'desc': 'i가 자기 이름 소리 “아이”로 길게 나요. 맨 끝의 e는 소리가 없어요.'},
    'o_e': {'ipa': '/oʊ/', 'hint': '오우', 'desc': 'o가 자기 이름 소리 “오우”로 길게 나요. 맨 끝의 e는 소리가 없어요.'},
    'u_e': {'ipa': '/juː/', 'hint': '유', 'desc': 'u가 “유” 소리로 길게 나요. 맨 끝의 e는 소리가 없어요.'},
    'e_e': {'ipa': '/iː/', 'hint': '이이', 'desc': 'e가 “이” 소리로 길게 나요. 맨 끝의 e는 소리가 없어요.'},
}

R_GUIDE = {
    'ar': {'ipa': '/ɑr/', 'hint': '아르', 'desc': 'a와 r이 만나 “아르” 소리 — 입을 크게 벌려요.'},
    'or': {'ipa': '/ɔr/', 'hint': '오르', 'desc': 'o와 r이 만나 “오르” 소리 — 입술을 동그랗게 해요.'},
    'ore': {'ipa': '/ɔr/', 'hint': '오르', 'desc': 'ore도 “오르” 소리 — 맨 끝의 e는 소리가 없어요.'},
    'er': {'ipa': '/ɜr/', 'hint': '어르', 'desc': 'er은 “어르” 소리 — 입을 살짝 벌리고 혀를 말아요.'},
    'ir': {'ipa': '/ɜr/', 'hint': '어르', 'desc': 'ir도 “어르” 소리 — er·ur와 같은 소리예요.'},
    'ur': {'ipa': '/ɜr/', 'hint': '어르', 'desc': 'ur도 “어르” 소리 — er·ir와 같은 소리예요.'},
}

TEAM_GUIDE = {
    'ee': {'ipa': '/iː/', 'hint': '이이', 'desc': 'ee는 길게 “이” — e 두 개가 함께 “이” 소리를 내요.'},
    'ea': {'ipa': '/iː/', 'hint': '이이', 'desc': 'ea는 길게 “이” — 대부분 “이”로 읽어요 (read·leaf·sea).'},
    'ai': {'ipa': '/eɪ/', 'hint': '에이', 'desc': 'ai는 “에이” — 가운데에서 나요 (rain·train).'},
    'ay': {'ipa': '/eɪ/', 'hint': '에이', 'desc': 'ay는 “에이” — 낱말 끝에서 나요 (day·play).'},
    'oa': {'ipa': '/oʊ/', 'hint': '오우', 'desc': 'oa는 “오우” — boat·coat·road.'},
    'ow_o': {'ipa': '/oʊ/', 'hint': '오우', 'desc': 'ow는 “오우”로도 읽어요 (snow·show). 낱말 끝에서 자주 나요.'},
    'ow_a': {'ipa': '/aʊ/', 'hint': '아우', 'desc': 'ow는 “아우”로도 읽어요 (cow·how·down).'},
    'oo_l': {'ipa': '/uː/', 'hint': '우우', 'desc': 'oo는 길게 “우” (moon·spoon·food).'},
    'oo_s': {'ipa': '/ʊ/', 'hint': '우', 'desc': 'oo는 짧게 “우” (book·look·foot·good).'},
    'ou': {'ipa': '/aʊ/', 'hint': '아우', 'desc': 'ou는 “아우” — cloud·house·mouse·out.'},
    'oi': {'ipa': '/ɔɪ/', 'hint': '오이', 'desc': 'oi는 “오이” — coin·oil·soil.'},
    'oy': {'ipa': '/ɔɪ/', 'hint': '오이', 'desc': 'oy는 “오이” — 낱말 끝에서 나요 (boy·toy·joy).'},
    'au': {'ipa': '/ɔː/', 'hint': '어', 'desc': 'au는 “어” — haul·sauce.'},
    'aw': {'ipa': '/ɔː/', 'hint': '어', 'desc': 'aw는 “어” — saw·paw·draw·straw.'},
    'ew': {'ipa': '/uː/', 'hint': '우', 'desc': 'ew는 “우” — new·few.'},
    'ue': {'ipa': '/uː/', 'hint': '우', 'desc': 'ue는 “우” — blue·glue.'},
    'ui': {'ipa': '/uː/', 'hint': '우', 'desc': 'ui는 “우” — fruit.'},
    'igh': {'ipa': '/aɪ/', 'hint': '아이', 'desc': 'igh는 “아이” — gh는 소리가 없어요 (night·light·right).'},
    'kn': {'ipa': '/n/', 'hint': '느', 'desc': 'kn은 “느” — k는 소리가 없어요 (knee·knife·knot).'},
    'wr': {'ipa': '/r/', 'hint': '르', 'desc': 'wr은 “르” — w는 소리가 없어요 (write·wrap).'},
    'mb': {'ipa': '/m/', 'hint': '므', 'desc': 'mb는 “므” — b는 소리가 없어요 (lamb·comb·thumb).'},
}

# 패턴 → 소리 종류(focus) · 가이드 표
PATTERN_KIND = {}
for _k in MAGIC_GUIDE:
    PATTERN_KIND[_k] = 'magic'
for _k in R_GUIDE:
    PATTERN_KIND[_k] = 'r'
for _k in TEAM_GUIDE:
    PATTERN_KIND[_k] = 'silent' if _k in ('kn', 'wr', 'mb') else 'team'

# ---------------------------------------------------------------------------
# E4 — 매직 E (VCe 장모음) 60단어
#   pattern: 'a_e' 같은 VCe 표기 · pkey: 가이드 키(== pattern) · endE: 끝 무음 e 위치
# ---------------------------------------------------------------------------
E4_WORDS = {
    # a_e (20)
    'cake': {'ko': '케이크', 'ipa': '/keɪk/', 'img': 'cake'},
    'bake': {'ko': '굽다', 'ipa': '/beɪk/'},
    'lake': {'ko': '호수', 'ipa': '/leɪk/', 'img': 'lake_shore_v3'},
    'make': {'ko': '만들다', 'ipa': '/meɪk/'},
    'name': {'ko': '이름', 'ipa': '/neɪm/'},
    'game': {'ko': '놀이', 'ipa': '/geɪm/', 'img': 'game'},
    'gate': {'ko': '대문', 'ipa': '/geɪt/', 'img': 'gate_v4'},
    'late': {'ko': '늦은', 'ipa': '/leɪt/'},
    'wave': {'ko': '파도', 'ipa': '/weɪv/', 'img': 'en_wave'},
    'tape': {'ko': '테이프', 'ipa': '/teɪp/', 'img': 'tape_v3'},
    'cape': {'ko': '망토', 'ipa': '/keɪp/', 'img': 'en_cape'},
    'cane': {'ko': '지팡이', 'ipa': '/keɪn/'},
    'mane': {'ko': '갈기', 'ipa': '/meɪn/'},
    'made': {'ko': '만든', 'ipa': '/meɪd/'},
    'safe': {'ko': '안전한', 'ipa': '/seɪf/'},
    'save': {'ko': '구하다', 'ipa': '/seɪv/'},
    'face': {'ko': '얼굴', 'ipa': '/feɪs/', 'img': 'en_face'},
    'race': {'ko': '경주', 'ipa': '/reɪs/'},
    'cage': {'ko': '새장', 'ipa': '/keɪdʒ/'},
    'page': {'ko': '쪽', 'ipa': '/peɪdʒ/'},
    'plane': {'ko': '비행기', 'ipa': '/pleɪn/'},
    # i_e (16)
    'bike': {'ko': '자전거', 'ipa': '/baɪk/', 'img': 'en_bike'},
    'hike': {'ko': '하이킹', 'ipa': '/haɪk/', 'img': 'en_hike'},
    'like': {'ko': '좋아하다', 'ipa': '/laɪk/'},
    'kite': {'ko': '연', 'ipa': '/kaɪt/', 'img': 'en_kite'},
    'pine': {'ko': '소나무', 'ipa': '/paɪn/', 'img': 'en_pine'},
    'fine': {'ko': '괜찮은', 'ipa': '/faɪn/'},
    'line': {'ko': '줄', 'ipa': '/laɪn/'},
    'nine': {'ko': '아홉', 'ipa': '/naɪn/'},
    'five': {'ko': '다섯', 'ipa': '/faɪv/'},
    'ride': {'ko': '타다', 'ipa': '/raɪd/', 'img': 'en_ride'},
    'side': {'ko': '쪽', 'ipa': '/saɪd/'},
    'time': {'ko': '시간', 'ipa': '/taɪm/'},
    'dime': {'ko': '10센트 동전', 'ipa': '/daɪm/'},
    'bite': {'ko': '물다', 'ipa': '/baɪt/'},
    'hide': {'ko': '숨다', 'ipa': '/haɪd/', 'img': 'en_hide'},
    'wide': {'ko': '넓은', 'ipa': '/waɪd/'},
    # o_e (13)
    'bone': {'ko': '뼈다귀', 'ipa': '/boʊn/', 'img': 'en_bone'},
    'cone': {'ko': '아이스크림 콘', 'ipa': '/koʊn/', 'img': 'en_cone'},
    'home': {'ko': '집', 'ipa': '/hoʊm/'},
    'hope': {'ko': '바라다', 'ipa': '/hoʊp/'},
    'nose': {'ko': '코', 'ipa': '/noʊz/'},
    'rose': {'ko': '장미', 'ipa': '/roʊz/', 'img': 'en_rose'},
    'rope': {'ko': '밧줄', 'ipa': '/roʊp/', 'img': 'en_rope'},
    'note': {'ko': '쪽지', 'ipa': '/noʊt/'},
    'robe': {'ko': '가운', 'ipa': '/roʊb/'},
    'rode': {'ko': '탔다', 'ipa': '/roʊd/'},
    'hole': {'ko': '구멍', 'ipa': '/hoʊl/'},
    'mole': {'ko': '두더지', 'ipa': '/moʊl/'},
    'pole': {'ko': '기둥', 'ipa': '/poʊl/'},
    # u_e (8)
    'tube': {'ko': '관', 'ipa': '/tuːb/'},
    'cube': {'ko': '정육면체', 'ipa': '/kjuːb/', 'img': 'toy_block'},
    'cute': {'ko': '귀여운', 'ipa': '/kjuːt/'},
    'mule': {'ko': '노새', 'ipa': '/mjuːl/'},
    'flute': {'ko': '플루트', 'ipa': '/fluːt/', 'img': 'flute_v4'},
    'tune': {'ko': '곡조', 'ipa': '/tuːn/'},
    'huge': {'ko': '거대한', 'ipa': '/hjuːdʒ/'},
    'use': {'ko': '쓰다', 'ipa': '/juːz/'},
    # e_e (2)
    'these': {'ko': '이것들', 'ipa': '/ðiːz/'},
    'eve': {'ko': '전날 밤', 'ipa': '/iːv/'},
}

# E4 짝꿍(무음 e를 떼면 생기는 짧은 모음 CVC 낱말 — E4 스프라이트에 함께 녹음)
E4_EXTRAS = {
    'cap': {'ko': '챙 달린 모자', 'ipa': '/kæp/', 'vowel': 'a'},
    'tap': {'ko': '톡톡 두드리다', 'ipa': '/tæp/', 'vowel': 'a'},
    'can': {'ko': '할 수 있다', 'ipa': '/kæn/', 'vowel': 'a'},
    'mad': {'ko': '화난', 'ipa': '/mæd/', 'vowel': 'a'},
    'man': {'ko': '남자', 'ipa': '/mæn/', 'vowel': 'a'},
    'plan': {'ko': '계획', 'ipa': '/plæn/', 'vowel': 'a'},
    'pin': {'ko': '핀', 'ipa': '/pɪn/', 'vowel': 'i'},
    'kit': {'ko': '도구 상자', 'ipa': '/kɪt/', 'vowel': 'i'},
    'bit': {'ko': '작은 조각', 'ipa': '/bɪt/', 'vowel': 'i'},
    'hid': {'ko': '숨었다', 'ipa': '/hɪd/', 'vowel': 'i'},
    'fin': {'ko': '지느러미', 'ipa': '/fɪn/', 'vowel': 'i'},
    'hop': {'ko': '깡충 뛰기', 'ipa': '/hɑp/', 'vowel': 'o'},
    'rob': {'ko': '빼앗다', 'ipa': '/rɑb/', 'vowel': 'o'},
    'not': {'ko': '아니다', 'ipa': '/nɑt/', 'vowel': 'o'},
    'rod': {'ko': '낚싯대', 'ipa': '/rɑd/', 'vowel': 'o'},
    'tub': {'ko': '욕조', 'ipa': '/tʌb/', 'vowel': 'u'},
    'cub': {'ko': '새끼 곰', 'ipa': '/kʌb/', 'vowel': 'u'},
    'cut': {'ko': '자르다', 'ipa': '/kʌt/', 'vowel': 'u'},
    'hug': {'ko': '안아주기', 'ipa': '/hʌg/', 'vowel': 'u'},
    'us': {'ko': '우리를', 'ipa': '/ʌs/', 'vowel': 'u'},
}

# E4 쌍: (a, b, kind) — 'magic' = 짧은 모음 ↔ 매직 e(무음 e) · 'minimal' = 같은 길이 한 글자 차이 · 'contrast' = 대조
E4_PAIRS = [
    # 무음 e 짝꿍 (magic) 21
    ('cap', 'cape', 'magic'), ('tap', 'tape', 'magic'), ('can', 'cane', 'magic'),
    ('mad', 'made', 'magic'), ('man', 'mane', 'magic'),
    ('plan', 'plane', 'magic'), ('pin', 'pine', 'magic'), ('kit', 'kite', 'magic'),
    ('bit', 'bite', 'magic'), ('hid', 'hide', 'magic'), ('fin', 'fine', 'magic'),
    ('hop', 'hope', 'magic'), ('rob', 'robe', 'magic'), ('not', 'note', 'magic'),
    ('rod', 'rode', 'magic'), ('tub', 'tube', 'magic'), ('cub', 'cube', 'magic'),
    ('cut', 'cute', 'magic'), ('hug', 'huge', 'magic'), ('us', 'use', 'magic'),
    # 최소대립쌍 (같은 길이 · 한 글자 자음 차이)
    ('cake', 'bake', 'minimal'), ('lake', 'make', 'minimal'), ('bake', 'lake', 'minimal'), ('kite', 'bite', 'minimal'),
    ('name', 'game', 'minimal'), ('gate', 'late', 'minimal'), ('wave', 'save', 'minimal'),
    ('safe', 'save', 'minimal'), ('face', 'race', 'minimal'), ('cage', 'page', 'minimal'),
    ('bike', 'hike', 'minimal'), ('like', 'hike', 'minimal'), ('line', 'nine', 'minimal'),
    ('five', 'fine', 'minimal'), ('ride', 'side', 'minimal'), ('wide', 'hide', 'minimal'),
    ('time', 'dime', 'minimal'), ('bone', 'cone', 'minimal'), ('home', 'hole', 'minimal'),
    ('hole', 'mole', 'minimal'), ('mole', 'pole', 'minimal'), ('nose', 'rose', 'minimal'),
    ('rope', 'hope', 'minimal'), ('nose', 'note', 'minimal'), ('home', 'hope', 'minimal'),
    ('tune', 'tube', 'minimal'), ('cube', 'cute', 'minimal'), ('mule', 'mole', 'minimal'),
    # 대조쌍 (패턴이 달라 소리를 비교)
    ('cake', 'kite', 'contrast'), ('cone', 'cane', 'contrast'), ('time', 'tune', 'contrast'),
    ('these', 'eve', 'contrast'), ('flute', 'cube', 'contrast'), ('side', 'wide', 'minimal'),
]

E4_CONTRAST_RULES = {
    ('these', 'eve'): 'these의 e_e는 길게 /iː/(이이), eve의 e는 첫소리 /iː/(이) — 둘 다 길게 “이”예요. 끝 e는 소리가 없어요.',
    ('flute', 'cube'): 'flute의 u_e는 /uː/(우), cube의 u_e는 /juː/(유) — 같은 u_e라도 소리가 달라요.',
}

E4_PHONEMES = [
    {'letter': 'a_e', 'pattern': 'a_e', 'ipa': '/eɪ/', 'hint': '에이', 'desc': MAGIC_GUIDE['a_e']['desc'],
     'cue': 'cake', 'cueKo': '케이크', 'cuePos': 'mid', 'cueStart': 1, 'cueLen': 1},
    {'letter': 'i_e', 'pattern': 'i_e', 'ipa': '/aɪ/', 'hint': '아이', 'desc': MAGIC_GUIDE['i_e']['desc'],
     'cue': 'kite', 'cueKo': '연', 'cuePos': 'mid', 'cueStart': 1, 'cueLen': 1},
    {'letter': 'o_e', 'pattern': 'o_e', 'ipa': '/oʊ/', 'hint': '오우', 'desc': MAGIC_GUIDE['o_e']['desc'],
     'cue': 'bone', 'cueKo': '뼈다귀', 'cuePos': 'mid', 'cueStart': 1, 'cueLen': 1},
    {'letter': 'u_e', 'pattern': 'u_e', 'ipa': '/juː/', 'hint': '유', 'desc': MAGIC_GUIDE['u_e']['desc'],
     'cue': 'cube', 'cueKo': '정육면체', 'cuePos': 'mid', 'cueStart': 1, 'cueLen': 1},
    {'letter': 'e_e', 'pattern': 'e_e', 'ipa': '/iː/', 'hint': '이이', 'desc': MAGIC_GUIDE['e_e']['desc'],
     'cue': 'these', 'cueKo': '이것들', 'cuePos': 'mid', 'cueStart': 1, 'cueLen': 1},
]

E4_SENTENCES = [
    {'id': 'e4-1', 'text': 'The cake is big.', 'answer': 'cake', 'blankIdx': 1, 'choices': ['cake', 'bake'], 'ko': '케이크가 커요.'},
    {'id': 'e4-2', 'text': 'I make a red kite.', 'answer': 'make', 'blankIdx': 1, 'choices': ['make', 'lake'], 'ko': '나는 빨간 연을 만들어요.'},
    {'id': 'e4-3', 'text': 'The kite is red.', 'answer': 'kite', 'blankIdx': 1, 'choices': ['kite', 'bite'], 'ko': '연이 빨개요.'},
    {'id': 'e4-4', 'text': 'The dog has a bone.', 'answer': 'bone', 'blankIdx': 4, 'choices': ['bone', 'cone'], 'ko': '개가 뼈다귀를 가지고 있어요.'},
    {'id': 'e4-5', 'text': 'I hope you see the rose.', 'answer': 'rose', 'blankIdx': 5, 'choices': ['rose', 'nose'], 'ko': '네가 장미를 보길 바라.'},
    {'id': 'e4-6', 'text': 'The cat is on the bike.', 'answer': 'bike', 'blankIdx': 5, 'choices': ['bike', 'hike'], 'ko': '고양이가 자전거 위에 있어요.'},
    {'id': 'e4-7', 'text': 'We ride to the lake.', 'answer': 'lake', 'blankIdx': 4, 'choices': ['lake', 'make'], 'ko': '우리는 호수까지 달려가요.'},
    {'id': 'e4-8', 'text': 'I see a huge bus.', 'answer': 'huge', 'blankIdx': 3, 'choices': ['huge', 'hug'], 'ko': '나는 거대한 버스를 봐요.'},
    {'id': 'e4-9', 'text': 'The cute pup is in the tub.', 'answer': 'cute', 'blankIdx': 1, 'choices': ['cute', 'cut'], 'ko': '귀여운 강아지가 욕조 안에 있어요.'},
    {'id': 'e4-10', 'text': 'The cube is in the box.', 'answer': 'cube', 'blankIdx': 1, 'choices': ['cube', 'cub'], 'ko': '정육면체가 상자 안에 있어요.'},
]
E4_SIGHT = {'a', 'the', 'is', 'on', 'in', 'has', 'up', 'can', 'we', 'my', 'it', 'he', 'she', 'and', 'to',
            'for', 'you', 'see', 'of', 'are', 'was', 'this', 'that', 'with', 'at', 'by', 'or', 'so', 'no',
            'I', 'go', 'not', 'some', 'here', 'come'}

# ---------------------------------------------------------------------------
# E5 — R-조절 모음 55단어
# ---------------------------------------------------------------------------
E5_WORDS = {
    # ar (18)
    'car': {'ko': '자동차', 'ipa': '/kɑr/', 'pattern': 'ar', 'img': 'en_car'},
    'jar': {'ko': '둥근 유리병', 'ipa': '/dʒɑr/', 'pattern': 'ar', 'img': 'en_jar'},
    'far': {'ko': '먼', 'ipa': '/fɑr/', 'pattern': 'ar'},
    'arm': {'ko': '팔', 'ipa': '/ɑrm/', 'pattern': 'ar', 'img': 'left_arm_v4'},
    'art': {'ko': '미술', 'ipa': '/ɑrt/', 'pattern': 'ar'},
    'farm': {'ko': '농장', 'ipa': '/fɑrm/', 'pattern': 'ar'},
    'park': {'ko': '공원', 'ipa': '/pɑrk/', 'pattern': 'ar', 'img': 'en_park'},
    'barn': {'ko': '헛간', 'ipa': '/bɑrn/', 'pattern': 'ar', 'img': 'en_barn'},
    'card': {'ko': '카드', 'ipa': '/kɑrd/', 'pattern': 'ar'},
    'dark': {'ko': '어두운', 'ipa': '/dɑrk/', 'pattern': 'ar'},
    'harp': {'ko': '하프', 'ipa': '/hɑrp/', 'pattern': 'ar', 'img': 'en_harp'},
    'shark': {'ko': '상어', 'ipa': '/ʃɑrk/', 'pattern': 'ar', 'img': 'en_shark'},
    'hard': {'ko': '단단한', 'ipa': '/hɑrd/', 'pattern': 'ar'},
    'yard': {'ko': '마당', 'ipa': '/jɑrd/', 'pattern': 'ar', 'img': 'backyard_v4'},
    'cart': {'ko': '수레', 'ipa': '/kɑrt/', 'pattern': 'ar'},
    'part': {'ko': '부분', 'ipa': '/pɑrt/', 'pattern': 'ar'},
    'mark': {'ko': '표시', 'ipa': '/mɑrk/', 'pattern': 'ar'},
    'bark': {'ko': '짖다', 'ipa': '/bɑrk/', 'pattern': 'ar'},
    # or (12)
    'fork': {'ko': '포크', 'ipa': '/fɔrk/', 'pattern': 'or', 'img': 'en_fork'},
    'corn': {'ko': '옥수수', 'ipa': '/kɔrn/', 'pattern': 'or', 'img': 'en_corn'},
    'horn': {'ko': '뿔', 'ipa': '/hɔrn/', 'pattern': 'or', 'img': 'en_horn'},
    'storm': {'ko': '폭풍', 'ipa': '/stɔrm/', 'pattern': 'or', 'img': 'en_storm'},
    'horse': {'ko': '말', 'ipa': '/hɔrs/', 'pattern': 'or', 'img': 'en_horse'},
    'short': {'ko': '짧은', 'ipa': '/ʃɔrt/', 'pattern': 'or'},
    'port': {'ko': '항구', 'ipa': '/pɔrt/', 'pattern': 'or'},
    'sport': {'ko': '운동', 'ipa': '/spɔrt/', 'pattern': 'or'},
    'form': {'ko': '모양', 'ipa': '/fɔrm/', 'pattern': 'or'},
    'cord': {'ko': '끈', 'ipa': '/kɔrd/', 'pattern': 'or'},
    'born': {'ko': '태어난', 'ipa': '/bɔrn/', 'pattern': 'or'},
    'torch': {'ko': '횃불', 'ipa': '/tɔrtʃ/', 'pattern': 'or'},
    # ore (4)
    'more': {'ko': '더 많은', 'ipa': '/mɔr/', 'pattern': 'ore'},
    'store': {'ko': '가게', 'ipa': '/stɔr/', 'pattern': 'ore'},
    'score': {'ko': '점수', 'ipa': '/skɔr/', 'pattern': 'ore'},
    'shore': {'ko': '물가', 'ipa': '/ʃɔr/', 'pattern': 'ore', 'img': 'lake_shore_v3'},
    # er (6)
    'her': {'ko': '그녀의', 'ipa': '/hɜr/', 'pattern': 'er'},
    'fern': {'ko': '고사리', 'ipa': '/fɜrn/', 'pattern': 'er'},
    'verb': {'ko': '동사', 'ipa': '/vɜrb/', 'pattern': 'er'},
    'herd': {'ko': '떼', 'ipa': '/hɜrd/', 'pattern': 'er'},
    'germ': {'ko': '세균', 'ipa': '/dʒɜrm/', 'pattern': 'er'},
    'term': {'ko': '기간', 'ipa': '/tɜrm/', 'pattern': 'er'},
    # ir (7)
    'bird': {'ko': '새', 'ipa': '/bɜrd/', 'pattern': 'ir', 'img': 'bird_v4'},
    'girl': {'ko': '여자아이', 'ipa': '/gɜrl/', 'pattern': 'ir'},
    'dirt': {'ko': '흙', 'ipa': '/dɜrt/', 'pattern': 'ir', 'img': 'dirt_pile_v4'},
    'shirt': {'ko': '셔츠', 'ipa': '/ʃɜrt/', 'pattern': 'ir', 'img': 'shirt_v3'},
    'skirt': {'ko': '치마', 'ipa': '/skɜrt/', 'pattern': 'ir'},
    'first': {'ko': '첫째', 'ipa': '/fɜrst/', 'pattern': 'ir'},
    'stir': {'ko': '젓다', 'ipa': '/stɜr/', 'pattern': 'ir', 'img': 'wet_stir_v3'},
    # ur (8)
    'burn': {'ko': '타다', 'ipa': '/bɜrn/', 'pattern': 'ur'},
    'turn': {'ko': '돌다', 'ipa': '/tɜrn/', 'pattern': 'ur'},
    'fur': {'ko': '털', 'ipa': '/fɜr/', 'pattern': 'ur'},
    'hurt': {'ko': '아프다', 'ipa': '/hɜrt/', 'pattern': 'ur', 'img': 'hurt_past_v4'},
    'surf': {'ko': '서핑하다', 'ipa': '/sɜrf/', 'pattern': 'ur'},
    'nurse': {'ko': '간호사', 'ipa': '/nɜrs/', 'pattern': 'ur'},
    'purse': {'ko': '지갑', 'ipa': '/pɜrs/', 'pattern': 'ur'},
    'curl': {'ko': '곱슬곱슬', 'ipa': '/kɜrl/', 'pattern': 'ur'},
}

# E5 짝꿍(짧은 모음·다른 소리 대조용 낱말 — E5 스프라이트에 함께 녹음)
E5_EXTRAS = {
    'cat': {'ko': '고양이', 'ipa': '/kæt/', 'vowel': 'a'},
    'ban': {'ko': '금지하다', 'ipa': '/bæn/', 'vowel': 'a'},
    'fox': {'ko': '여우', 'ipa': '/fɑks/', 'vowel': 'o'},
    'pack': {'ko': '짐을 싸다', 'ipa': '/pæk/', 'vowel': 'a'},
    'bed': {'ko': '침대', 'ipa': '/bed/', 'vowel': 'e'},
    'bun': {'ko': '동그란 빵', 'ipa': '/bʌn/', 'vowel': 'u'},
    'ten': {'ko': '열', 'ipa': '/ten/', 'vowel': 'e'},
    'fan': {'ko': '선풍기', 'ipa': '/fæn/', 'vowel': 'a'},
    'cone': {'ko': '아이스크림 콘', 'ipa': '/koʊn/', 'vowel': 'o'},
    'star': {'ko': '별', 'ipa': '/stɑr/', 'vowel': 'a'},
    'for': {'ko': '~을 위해', 'ipa': '/fɔr/', 'vowel': 'o'},
}

E5_PAIRS = [
    # 짝꿍 최소대립쌍 (ar/or/ir/ur ↔ 짧은 모음)
    ('car', 'cat', 'contrast'), ('barn', 'ban', 'contrast'), ('fork', 'fox', 'contrast'),
    ('corn', 'cone', 'contrast'), ('bird', 'bed', 'contrast'), ('burn', 'bun', 'contrast'),
    ('turn', 'ten', 'contrast'), ('farm', 'fan', 'contrast'), ('park', 'pack', 'contrast'),
    ('star', 'stir', 'contrast'), ('fur', 'for', 'contrast'),
    # 최소대립쌍 (같은 길이 · 한 글자 차이)
    ('car', 'jar', 'minimal'), ('car', 'far', 'minimal'), ('arm', 'art', 'minimal'),
    ('park', 'bark', 'minimal'), ('dark', 'mark', 'minimal'), ('barn', 'bark', 'minimal'),
    ('card', 'hard', 'minimal'), ('hard', 'yard', 'minimal'), ('cart', 'part', 'minimal'),
    ('horn', 'born', 'minimal'), ('store', 'score', 'minimal'), ('score', 'shore', 'minimal'),
    ('germ', 'term', 'minimal'), ('skirt', 'shirt', 'minimal'), ('nurse', 'purse', 'minimal'),
    # r-조절 모음끼리 (같은 자리 · 다른 모음+r)
    ('card', 'cord', 'minimal'), ('farm', 'form', 'minimal'), ('short', 'shirt', 'minimal'),
    ('part', 'port', 'minimal'),
    # 대조쌍
    ('harp', 'shark', 'contrast'), ('storm', 'form', 'contrast'),
    ('horse', 'nurse', 'contrast'), ('port', 'sport', 'contrast'), ('more', 'store', 'contrast'),
    ('her', 'fern', 'contrast'), ('fern', 'herd', 'contrast'), ('verb', 'herd', 'contrast'),
    ('girl', 'bird', 'contrast'), ('dirt', 'shirt', 'contrast'), ('first', 'stir', 'contrast'),
    ('hurt', 'curl', 'contrast'), ('surf', 'curl', 'contrast'), ('curl', 'girl', 'contrast'),
    ('torch', 'port', 'contrast'),
]

E5_CONTRAST_RULES = {
    ('car', 'cat'): 'car의 ar은 /ɑr/(아르), cat의 a는 /æ/(애) — r이 있으면 혀를 말아 “아르”예요.',
    ('barn', 'ban'): 'barn의 ar은 /ɑr/(아르), ban의 a는 /æ/(애) — r이 있으면 혀를 말아요.',
    ('fork', 'fox'): 'fork의 or은 /ɔr/(오르), fox의 o는 /ɑ/(아) — r이 있으면 입술을 동그랗게 “오르”예요.',
    ('corn', 'cone'): 'corn의 or은 /ɔr/(오르), cone의 o_e는 /oʊ/(오우) — r이 있으면 “오르”예요.',
    ('bird', 'bed'): 'bird의 ir은 /ɜr/(어르), bed의 e는 /e/(에) — r이 있으면 “어르”예요.',
    ('burn', 'bun'): 'burn의 ur은 /ɜr/(어르), bun의 u는 /ʌ/(어) — r이 있으면 “어르”예요.',
    ('turn', 'ten'): 'turn의 ur은 /ɜr/(어르), ten의 e는 /e/(에) — r이 있으면 “어르”예요.',
    ('farm', 'fan'): 'farm의 ar은 /ɑr/(아르), fan의 a는 /æ/(애) — r이 있으면 “아르”예요.',
    ('park', 'pack'): 'park의 ar은 /ɑr/(아르), pack의 a는 /æ/(애) — r이 있으면 “아르”예요.',
    ('star', 'stir'): 'star의 ar은 /ɑr/(아르), stir의 ir은 /ɜr/(어르) — 모음+r 소리가 달라요.',
    ('fur', 'for'): 'fur의 ur은 /ɜr/(어르), for의 or은 /ɔr/(오르) — 모음+r 소리가 달라요.',
    ('harp', 'shark'): 'harp의 ar은 /ɑr/(아르), shark의 ar도 /ɑr/(아르) — 둘 다 “아르”로 읽어요.',
    ('storm', 'form'): 'storm의 or은 /ɔr/(오르), form의 or도 /ɔr/(오르) — 둘 다 “오르”로 읽어요.',
    ('horse', 'nurse'): 'horse의 or은 /ɔr/(오르), nurse의 ur은 /ɜr/(어르) — 모음+r 소리가 달라요.',
    ('port', 'sport'): 'port의 or은 /ɔr/(오르), sport의 or도 /ɔr/(오르) — 둘 다 “오르”로 읽어요.',
    ('more', 'store'): 'more의 ore는 /ɔr/(오르), store의 ore도 /ɔr/(오르) — 끝 e는 소리가 없어요.',
    ('her', 'fern'): 'her의 er은 /ɜr/(어르), fern의 er도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('fern', 'herd'): 'fern의 er은 /ɜr/(어르), herd의 er도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('verb', 'herd'): 'verb의 er은 /ɜr/(어르), herd의 er도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('girl', 'bird'): 'girl의 ir은 /ɜr/(어르), bird의 ir도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('dirt', 'shirt'): 'dirt의 ir은 /ɜr/(어르), shirt의 ir도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('first', 'stir'): 'first의 ir은 /ɜr/(어르), stir의 ir도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('hurt', 'curl'): 'hurt의 ur은 /ɜr/(어르), curl의 ur도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('surf', 'curl'): 'surf의 ur은 /ɜr/(어르), curl의 ur도 /ɜr/(어르) — 둘 다 “어르”로 읽어요.',
    ('curl', 'girl'): 'curl의 ur은 /ɜr/(어르), girl의 ir도 /ɜr/(어르) — 같은 “어르” 소리예요.',
    ('torch', 'port'): 'torch의 or은 /ɔr/(오르), port의 or도 /ɔr/(오르) — 둘 다 “오르”로 읽어요.',
}

E5_PHONEMES = [
    {'letter': 'ar', 'pattern': 'ar', 'ipa': '/ɑr/', 'hint': '아르', 'desc': R_GUIDE['ar']['desc'], 'cue': 'star', 'cueKo': '별', 'cuePos': 'mid'},
    {'letter': 'or', 'pattern': 'or', 'ipa': '/ɔr/', 'hint': '오르', 'desc': R_GUIDE['or']['desc'], 'cue': 'fork', 'cueKo': '포크', 'cuePos': 'mid'},
    {'letter': 'er', 'pattern': 'er', 'ipa': '/ɜr/', 'hint': '어르', 'desc': R_GUIDE['er']['desc'], 'cue': 'her', 'cueKo': '그녀의', 'cuePos': 'mid'},
    {'letter': 'ir', 'pattern': 'ir', 'ipa': '/ɜr/', 'hint': '어르', 'desc': R_GUIDE['ir']['desc'], 'cue': 'bird', 'cueKo': '새', 'cuePos': 'mid'},
    {'letter': 'ur', 'pattern': 'ur', 'ipa': '/ɜr/', 'hint': '어르', 'desc': R_GUIDE['ur']['desc'], 'cue': 'nurse', 'cueKo': '간호사', 'cuePos': 'mid'},
    {'letter': 'ore', 'pattern': 'ore', 'ipa': '/ɔr/', 'hint': '오르', 'desc': R_GUIDE['ore']['desc'], 'cue': 'store', 'cueKo': '가게', 'cuePos': 'mid'},
]

E5_SENTENCES = [
    {'id': 'e5-1', 'text': 'The car is in the park.', 'answer': 'car', 'blankIdx': 1, 'choices': ['car', 'cat'], 'ko': '자동차가 공원 안에 있어요.'},
    {'id': 'e5-2', 'text': 'The bird is in the barn.', 'answer': 'bird', 'blankIdx': 1, 'choices': ['bird', 'bed'], 'ko': '새가 헛간 안에 있어요.'},
    {'id': 'e5-3', 'text': 'The girl has a red shirt.', 'answer': 'shirt', 'blankIdx': 5, 'choices': ['shirt', 'short'], 'ko': '여자아이가 빨간 셔츠를 입었어요.'},
    {'id': 'e5-4', 'text': 'The horse is on the farm.', 'answer': 'farm', 'blankIdx': 5, 'choices': ['farm', 'form'], 'ko': '말이 농장에 있어요.'},
    {'id': 'e5-5', 'text': 'The nurse has a purse.', 'answer': 'purse', 'blankIdx': 4, 'choices': ['purse', 'nurse'], 'ko': '간호사가 지갑을 가지고 있어요.'},
    {'id': 'e5-6', 'text': 'The corn is in the pot.', 'answer': 'corn', 'blankIdx': 1, 'choices': ['corn', 'cone'], 'ko': '옥수수가 냄비 안에 있어요.'},
    {'id': 'e5-7', 'text': 'The shark is big.', 'answer': 'shark', 'blankIdx': 1, 'choices': ['shark', 'harp'], 'ko': '상어는 커요.'},
    {'id': 'e5-8', 'text': 'The star is far.', 'answer': 'far', 'blankIdx': 3, 'choices': ['far', 'car'], 'ko': '별이 멀리 있어요.'},
    {'id': 'e5-9', 'text': 'The storm is dark.', 'answer': 'storm', 'blankIdx': 1, 'choices': ['storm', 'form'], 'ko': '폭풍이 어두워요.'},
    {'id': 'e5-10', 'text': 'Her fern is in the pot.', 'answer': 'fern', 'blankIdx': 1, 'choices': ['fern', 'herd'], 'ko': '그녀의 고사리가 화분 안에 있어요.'},
]
E5_SIGHT = E4_SIGHT | {'I'}

# ---------------------------------------------------------------------------
# E6 — 모음팀·이중모음·묵음 65단어
# ---------------------------------------------------------------------------
E6_WORDS = {
    # ee (6)
    'bee': {'ko': '꿀벌', 'ipa': '/biː/', 'pattern': 'ee', 'pkey': 'ee', 'img': 'en_bee'},
    'tree': {'ko': '나무', 'ipa': '/triː/', 'pattern': 'ee', 'pkey': 'ee', 'img': 'en_tree'},
    'feet': {'ko': '발들', 'ipa': '/fiːt/', 'pattern': 'ee', 'pkey': 'ee'},
    'green': {'ko': '초록색', 'ipa': '/griːn/', 'pattern': 'ee', 'pkey': 'ee'},
    'sleep': {'ko': '잠자다', 'ipa': '/sliːp/', 'pattern': 'ee', 'pkey': 'ee'},
    'sheep': {'ko': '양', 'ipa': '/ʃiːp/', 'pattern': 'ee', 'pkey': 'ee', 'img': 'en_sheep'},
    # ea (6)
    'leaf': {'ko': '나뭇잎', 'ipa': '/liːf/', 'pattern': 'ea', 'pkey': 'ea', 'img': 'leaf'},
    'tea': {'ko': '차', 'ipa': '/tiː/', 'pattern': 'ea', 'pkey': 'ea', 'img': 'tea_cup_v3'},
    'sea': {'ko': '바다', 'ipa': '/siː/', 'pattern': 'ea', 'pkey': 'ea'},
    'read': {'ko': '읽다', 'ipa': '/riːd/', 'pattern': 'ea', 'pkey': 'ea'},
    'eat': {'ko': '먹다', 'ipa': '/iːt/', 'pattern': 'ea', 'pkey': 'ea'},
    'seat': {'ko': '자리', 'ipa': '/siːt/', 'pattern': 'ea', 'pkey': 'ea'},
    # ai (4)
    'rain': {'ko': '비', 'ipa': '/reɪn/', 'pattern': 'ai', 'pkey': 'ai'},
    'train': {'ko': '기차', 'ipa': '/treɪn/', 'pattern': 'ai', 'pkey': 'ai', 'img': 'en_train'},
    'tail': {'ko': '꼬리', 'ipa': '/teɪl/', 'pattern': 'ai', 'pkey': 'ai', 'img': 'tail_v3'},
    'nail': {'ko': '못', 'ipa': '/neɪl/', 'pattern': 'ai', 'pkey': 'ai'},
    # ay (4)
    'play': {'ko': '놀다', 'ipa': '/pleɪ/', 'pattern': 'ay', 'pkey': 'ay'},
    'day': {'ko': '날', 'ipa': '/deɪ/', 'pattern': 'ay', 'pkey': 'ay'},
    'tray': {'ko': '쟁반', 'ipa': '/treɪ/', 'pattern': 'ay', 'pkey': 'ay'},
    'way': {'ko': '길', 'ipa': '/weɪ/', 'pattern': 'ay', 'pkey': 'ay'},
    # oa (4)
    'boat': {'ko': '배', 'ipa': '/boʊt/', 'pattern': 'oa', 'pkey': 'oa', 'img': 'boat_v4'},
    'coat': {'ko': '외투', 'ipa': '/koʊt/', 'pattern': 'oa', 'pkey': 'oa', 'img': 'coat_v4'},
    'road': {'ko': '길', 'ipa': '/roʊd/', 'pattern': 'oa', 'pkey': 'oa', 'img': 'dirt_road_v4'},
    'goat': {'ko': '염소', 'ipa': '/goʊt/', 'pattern': 'oa', 'pkey': 'oa', 'img': 'en_goat'},
    # ow → /oʊ/ (4)
    'snow': {'ko': '눈', 'ipa': '/snoʊ/', 'pattern': 'ow', 'pkey': 'ow_o', 'img': 'en_snow'},
    'bowl': {'ko': '그릇', 'ipa': '/boʊl/', 'pattern': 'ow', 'pkey': 'ow_o', 'img': 'bowl_v3'},
    'show': {'ko': '보여주다', 'ipa': '/ʃoʊ/', 'pattern': 'ow', 'pkey': 'ow_o'},
    'slow': {'ko': '느린', 'ipa': '/sloʊ/', 'pattern': 'ow', 'pkey': 'ow_o'},
    # oo → /uː/ (4)
    'moon': {'ko': '달', 'ipa': '/muːn/', 'pattern': 'oo', 'pkey': 'oo_l', 'img': 'en_moon'},
    'spoon': {'ko': '숟가락', 'ipa': '/spuːn/', 'pattern': 'oo', 'pkey': 'oo_l', 'img': 'spoon_v4'},
    'food': {'ko': '음식', 'ipa': '/fuːd/', 'pattern': 'oo', 'pkey': 'oo_l'},
    'room': {'ko': '방', 'ipa': '/ruːm/', 'pattern': 'oo', 'pkey': 'oo_l'},
    # oo → /ʊ/ (3)
    'book': {'ko': '책', 'ipa': '/bʊk/', 'pattern': 'oo', 'pkey': 'oo_s', 'img': 'book_v4'},
    'foot': {'ko': '발', 'ipa': '/fʊt/', 'pattern': 'oo', 'pkey': 'oo_s', 'img': 'left_foot_v4'},
    'look': {'ko': '보다', 'ipa': '/lʊk/', 'pattern': 'oo', 'pkey': 'oo_s'},
    # ou (5)
    'cloud': {'ko': '구름', 'ipa': '/klaʊd/', 'pattern': 'ou', 'pkey': 'ou'},
    'house': {'ko': '집', 'ipa': '/haʊs/', 'pattern': 'ou', 'pkey': 'ou', 'img': 'rented_house_v3'},
    'mouse': {'ko': '생쥐', 'ipa': '/maʊs/', 'pattern': 'ou', 'pkey': 'ou', 'img': 'little_mouse_v3'},
    'out': {'ko': '밖으로', 'ipa': '/aʊt/', 'pattern': 'ou', 'pkey': 'ou'},
    'loud': {'ko': '시끄러운', 'ipa': '/laʊd/', 'pattern': 'ou', 'pkey': 'ou'},
    # ow → /aʊ/ (4)
    'cow': {'ko': '소', 'ipa': '/kaʊ/', 'pattern': 'ow', 'pkey': 'ow_a', 'img': 'en_cow'},
    'how': {'ko': '어떻게', 'ipa': '/haʊ/', 'pattern': 'ow', 'pkey': 'ow_a'},
    'now': {'ko': '지금', 'ipa': '/naʊ/', 'pattern': 'ow', 'pkey': 'ow_a'},
    'down': {'ko': '아래로', 'ipa': '/daʊn/', 'pattern': 'ow', 'pkey': 'ow_a'},
    # oi (3)
    'coin': {'ko': '동전', 'ipa': '/kɔɪn/', 'pattern': 'oi', 'pkey': 'oi', 'img': 'en_coin'},
    'oil': {'ko': '기름', 'ipa': '/ɔɪl/', 'pattern': 'oi', 'pkey': 'oi'},
    'soil': {'ko': '흙', 'ipa': '/sɔɪl/', 'pattern': 'oi', 'pkey': 'oi'},
    # oy (3)
    'boy': {'ko': '남자아이', 'ipa': '/bɔɪ/', 'pattern': 'oy', 'pkey': 'oy', 'img': 'en_boy'},
    'toy': {'ko': '장난감', 'ipa': '/tɔɪ/', 'pattern': 'oy', 'pkey': 'oy'},
    'joy': {'ko': '기쁨', 'ipa': '/dʒɔɪ/', 'pattern': 'oy', 'pkey': 'oy'},
    # au (2)
    'haul': {'ko': '끌어 나르다', 'ipa': '/hɔːl/', 'pattern': 'au', 'pkey': 'au'},
    'sauce': {'ko': '소스', 'ipa': '/sɔːs/', 'pattern': 'au', 'pkey': 'au'},
    # aw (4)
    'saw': {'ko': '톱', 'ipa': '/sɔː/', 'pattern': 'aw', 'pkey': 'aw'},
    'paw': {'ko': '동물의 발바닥', 'ipa': '/pɔː/', 'pattern': 'aw', 'pkey': 'aw', 'img': 'front_paw_v4'},
    'draw': {'ko': '그리다', 'ipa': '/drɔː/', 'pattern': 'aw', 'pkey': 'aw'},
    'straw': {'ko': '빨대', 'ipa': '/strɔː/', 'pattern': 'aw', 'pkey': 'aw', 'img': 'straw_v4'},
    # ew / ue / ui (6)
    'new': {'ko': '새로운', 'ipa': '/nuː/', 'pattern': 'ew', 'pkey': 'ew'},
    'few': {'ko': '몇 개의', 'ipa': '/fjuː/', 'pattern': 'ew', 'pkey': 'ew'},
    'blue': {'ko': '파란색', 'ipa': '/bluː/', 'pattern': 'ue', 'pkey': 'ue'},
    'glue': {'ko': '풀', 'ipa': '/gluː/', 'pattern': 'ue', 'pkey': 'ue'},
    'fruit': {'ko': '과일', 'ipa': '/fruːt/', 'pattern': 'ui', 'pkey': 'ui'},
    'true': {'ko': '참인', 'ipa': '/truː/', 'pattern': 'ue', 'pkey': 'ue'},
    # igh (4)
    'night': {'ko': '밤', 'ipa': '/naɪt/', 'pattern': 'igh', 'pkey': 'igh'},
    'light': {'ko': '빛', 'ipa': '/laɪt/', 'pattern': 'igh', 'pkey': 'igh', 'img': 'light'},
    'right': {'ko': '오른쪽', 'ipa': '/raɪt/', 'pattern': 'igh', 'pkey': 'igh'},
    'high': {'ko': '높은', 'ipa': '/haɪ/', 'pattern': 'igh', 'pkey': 'igh'},
    # kn (3)
    'knee': {'ko': '무릎', 'ipa': '/niː/', 'pattern': 'kn', 'pkey': 'kn', 'img': 'knee'},
    'knife': {'ko': '칼', 'ipa': '/naɪf/', 'pattern': 'kn', 'pkey': 'kn', 'img': 'en_knife'},
    'knot': {'ko': '매듭', 'ipa': '/nɑt/', 'pattern': 'kn', 'pkey': 'kn', 'img': 'knot_v3'},
    # wr (2)
    'write': {'ko': '쓰다', 'ipa': '/raɪt/', 'pattern': 'wr', 'pkey': 'wr'},
    'wrap': {'ko': '싸다', 'ipa': '/ræp/', 'pattern': 'wr', 'pkey': 'wr'},
    # mb (3)
    'lamb': {'ko': '새끼 양', 'ipa': '/læm/', 'pattern': 'mb', 'pkey': 'mb', 'img': 'en_lamb'},
    'comb': {'ko': '빗', 'ipa': '/koʊm/', 'pattern': 'mb', 'pkey': 'mb', 'img': 'comb'},
    'thumb': {'ko': '엄지손가락', 'ipa': '/θʌm/', 'pattern': 'mb', 'pkey': 'mb'},
}

# E6 짝꿍(대조용 — E6 스프라이트에 함께 녹음)
E6_EXTRAS = {
    'ship': {'ko': '배', 'ipa': '/ʃɪp/', 'vowel': 'i'},
    'red': {'ko': '빨간', 'ipa': '/red/', 'vowel': 'e'},
    'cot': {'ko': '아기 침대', 'ipa': '/kɑt/', 'vowel': 'o'},
    'lock': {'ko': '자물쇠', 'ipa': '/lɑk/', 'vowel': 'o'},
    'not': {'ko': '아니다', 'ipa': '/nɑt/', 'vowel': 'o'},
    'lamp': {'ko': '램프', 'ipa': '/læmp/', 'vowel': 'a'},
}

E6_PAIRS = [
    # 최소대립쌍 (같은 길이 · 한 글자 차이)
    ('bee', 'tree', 'contrast'), ('sheep', 'sleep', 'minimal'), ('tea', 'sea', 'minimal'),
    ('fruit', 'true', 'contrast'),
    ('tail', 'nail', 'minimal'), ('day', 'way', 'minimal'), ('coat', 'boat', 'minimal'),
    ('road', 'goat', 'contrast'), ('snow', 'show', 'minimal'), ('moon', 'room', 'contrast'),
    ('book', 'look', 'minimal'), ('house', 'mouse', 'minimal'), ('cow', 'how', 'minimal'),
    ('boy', 'toy', 'minimal'), ('joy', 'boy', 'minimal'), ('saw', 'paw', 'minimal'),
    ('new', 'few', 'minimal'), ('blue', 'glue', 'minimal'), ('night', 'light', 'minimal'),
    ('right', 'night', 'minimal'),
    # 대조쌍 (모음팀·묵음 소리 비교)
    ('feet', 'foot', 'contrast'), ('green', 'sheep', 'contrast'), ('ship', 'sheep', 'contrast'),
    ('leaf', 'tea', 'contrast'), ('read', 'red', 'contrast'), ('eat', 'seat', 'contrast'),
    ('rain', 'train', 'contrast'), ('play', 'tray', 'contrast'), ('boat', 'cot', 'contrast'),
    ('bowl', 'slow', 'contrast'), ('spoon', 'food', 'contrast'), ('cloud', 'mouse', 'contrast'),
    ('out', 'cot', 'contrast'), ('loud', 'out', 'contrast'), ('now', 'down', 'contrast'),
    ('coin', 'oil', 'contrast'), ('soil', 'oil', 'contrast'), ('haul', 'sauce', 'contrast'),
    ('draw', 'straw', 'contrast'), ('high', 'right', 'contrast'), ('knee', 'knot', 'contrast'),
    ('knife', 'knee', 'contrast'), ('knot', 'not', 'contrast'), ('write', 'wrap', 'contrast'),
    ('lamb', 'lamp', 'contrast'), ('comb', 'lamb', 'contrast'), ('thumb', 'comb', 'contrast'),
    ('look', 'lock', 'contrast'),
]

E6_CONTRAST_RULES = {
    ('bee', 'tree'): 'bee의 ee는 /iː/(이이), tree의 ee도 /iː/(이이) — 둘 다 길게 “이”로 읽어요.',
    ('road', 'goat'): 'road의 oa는 /oʊ/(오우), goat의 oa도 /oʊ/(오우) — 둘 다 “오우”로 읽어요.',
    ('moon', 'room'): 'moon의 oo는 /uː/(우우), room의 oo도 /uː/(우우) — 둘 다 길게 “우”로 읽어요.',
    ('feet', 'foot'): 'feet의 ee는 길게 /iː/(이이), foot의 oo는 짧게 /ʊ/(우) — 같은 oo라도 길고 짧게 나요.',
    ('green', 'sheep'): 'green의 ee는 /iː/(이이), sheep의 ee도 /iː/(이이) — 둘 다 길게 “이”로 읽어요.',
    ('ship', 'sheep'): 'ship의 i는 /ɪ/(이), sheep의 ee는 /iː/(이이) — 짧게 “이”와 길게 “이”를 비교해요.',
    ('leaf', 'tea'): 'leaf의 ea는 /iː/(이이), tea의 ea도 /iː/(이이) — 둘 다 길게 “이”로 읽어요.',
    ('read', 'red'): 'read의 ea는 /iː/(이이), red의 e는 /e/(에) — ea가 길게 “이”로 나요.',
    ('eat', 'seat'): 'eat의 ea는 /iː/(이이), seat의 ea도 /iː/(이이) — 둘 다 길게 “이”로 읽어요.',
    ('rain', 'train'): 'rain의 ai는 /eɪ/(에이), train의 ai도 /eɪ/(에이) — 둘 다 “에이”로 읽어요.',
    ('play', 'tray'): 'play의 ay는 /eɪ/(에이), tray의 ay도 /eɪ/(에이) — 둘 다 “에이”로 읽어요.',
    ('boat', 'cot'): 'boat의 oa는 /oʊ/(오우), cot의 o는 /ɑ/(아) — oa가 “오우”로 길게 나요.',
    ('bowl', 'slow'): 'bowl의 ow는 /oʊ/(오우), slow의 ow도 /oʊ/(오우) — 둘 다 “오우”로 읽어요.',
    ('spoon', 'food'): 'spoon의 oo는 /uː/(우우), food의 oo도 /uː/(우우) — 둘 다 길게 “우”로 읽어요.',
    ('cloud', 'mouse'): 'cloud의 ou는 /aʊ/(아우), mouse의 ou도 /aʊ/(아우) — 둘 다 “아우”로 읽어요.',
    ('out', 'cot'): 'out의 ou는 /aʊ/(아우), cot의 o는 /ɑ/(아) — ou가 “아우”로 나요.',
    ('loud', 'out'): 'loud의 ou는 /aʊ/(아우), out의 ou도 /aʊ/(아우) — 둘 다 “아우”로 읽어요.',
    ('now', 'down'): 'now의 ow는 /aʊ/(아우), down의 ow도 /aʊ/(아우) — 둘 다 “아우”로 읽어요.',
    ('coin', 'oil'): 'coin의 oi는 /ɔɪ/(오이), oil의 oi도 /ɔɪ/(오이) — 둘 다 “오이”로 읽어요.',
    ('soil', 'oil'): 'soil의 oi는 /ɔɪ/(오이), oil의 oi도 /ɔɪ/(오이) — 둘 다 “오이”로 읽어요.',
    ('haul', 'sauce'): 'haul의 au는 /ɔː/(어), sauce의 au도 /ɔː/(어) — 둘 다 “어”로 읽어요.',
    ('draw', 'straw'): 'draw의 aw는 /ɔː/(어), straw의 aw도 /ɔː/(어) — 둘 다 “어”로 읽어요.',
    ('high', 'right'): 'high의 igh는 /aɪ/(아이), right의 igh도 /aɪ/(아이) — gh는 소리가 없어요.',
    ('knee', 'knot'): 'knee의 kn은 /n/(느), knot의 kn도 /n/(느) — k는 소리가 없어요.',
    ('knife', 'knee'): 'knife의 kn은 /n/(느), knee의 kn도 /n/(느) — k는 소리가 없어요.',
    ('knot', 'not'): 'knot은 k가 소리 없이 /nɑt/(낫), not도 /nɑt/(낫) — knot은 k를 묵음으로 읽어요.',
    ('write', 'wrap'): 'write의 wr은 /r/(르), wrap의 wr도 /r/(르) — w는 소리가 없어요.',
    ('lamb', 'lamp'): 'lamb의 mb는 /m/(므), lamp의 mp는 /mp/(므프) — lamb은 b가 소리 없어요.',
    ('comb', 'lamb'): 'comb의 mb는 /m/(므), lamb의 mb도 /m/(므) — b는 소리가 없어요.',
    ('thumb', 'comb'): 'thumb의 mb는 /m/(므), comb의 mb도 /m/(므) — b는 소리가 없어요.',
    ('look', 'lock'): 'look의 oo는 짧게 /ʊ/(우), lock의 o는 /ɑ/(아) — oo와 o를 비교해요.',
}

E6_PHONEMES = [
    {'letter': 'ee', 'pkey': 'ee', 'ipa': '/iː/', 'hint': '이이', 'desc': TEAM_GUIDE['ee']['desc'], 'cue': 'tree', 'cueKo': '나무', 'cuePos': 'mid'},
    {'letter': 'ea', 'pkey': 'ea', 'ipa': '/iː/', 'hint': '이이', 'desc': TEAM_GUIDE['ea']['desc'], 'cue': 'leaf', 'cueKo': '나뭇잎', 'cuePos': 'mid'},
    {'letter': 'ai', 'pkey': 'ai', 'ipa': '/eɪ/', 'hint': '에이', 'desc': TEAM_GUIDE['ai']['desc'], 'cue': 'rain', 'cueKo': '비', 'cuePos': 'mid'},
    {'letter': 'ay', 'pkey': 'ay', 'ipa': '/eɪ/', 'hint': '에이', 'desc': TEAM_GUIDE['ay']['desc'], 'cue': 'play', 'cueKo': '놀다', 'cuePos': 'end'},
    {'letter': 'oa', 'pkey': 'oa', 'ipa': '/oʊ/', 'hint': '오우', 'desc': TEAM_GUIDE['oa']['desc'], 'cue': 'boat', 'cueKo': '배', 'cuePos': 'mid'},
    {'letter': 'ow', 'pkey': 'ow_a', 'ipa': '/aʊ/', 'hint': '아우', 'desc': 'ow는 “아우”(cow·how) 또는 “오우”(snow·show)로 읽어요.', 'cue': 'cow', 'cueKo': '소', 'cuePos': 'end'},
    {'letter': 'oo', 'pkey': 'oo_l', 'ipa': '/uː/', 'hint': '우우', 'desc': 'oo는 길게 “우”(moon) 또는 짧게 “우”(book)로 읽어요.', 'cue': 'moon', 'cueKo': '달', 'cuePos': 'mid'},
    {'letter': 'ou', 'pkey': 'ou', 'ipa': '/aʊ/', 'hint': '아우', 'desc': TEAM_GUIDE['ou']['desc'], 'cue': 'cloud', 'cueKo': '구름', 'cuePos': 'mid'},
    {'letter': 'oi', 'pkey': 'oi', 'ipa': '/ɔɪ/', 'hint': '오이', 'desc': TEAM_GUIDE['oi']['desc'], 'cue': 'coin', 'cueKo': '동전', 'cuePos': 'mid'},
    {'letter': 'oy', 'pkey': 'oy', 'ipa': '/ɔɪ/', 'hint': '오이', 'desc': TEAM_GUIDE['oy']['desc'], 'cue': 'boy', 'cueKo': '남자아이', 'cuePos': 'end'},
    {'letter': 'aw', 'pkey': 'aw', 'ipa': '/ɔː/', 'hint': '어', 'desc': TEAM_GUIDE['aw']['desc'], 'cue': 'saw', 'cueKo': '톱', 'cuePos': 'end'},
    {'letter': 'igh', 'pkey': 'igh', 'ipa': '/aɪ/', 'hint': '아이', 'desc': TEAM_GUIDE['igh']['desc'], 'cue': 'night', 'cueKo': '밤', 'cuePos': 'mid'},
    {'letter': 'kn', 'pkey': 'kn', 'ipa': '/n/', 'hint': '느', 'desc': TEAM_GUIDE['kn']['desc'], 'cue': 'knee', 'cueKo': '무릎', 'cuePos': 'start'},
    {'letter': 'wr', 'pkey': 'wr', 'ipa': '/r/', 'hint': '르', 'desc': TEAM_GUIDE['wr']['desc'], 'cue': 'write', 'cueKo': '쓰다', 'cuePos': 'start'},
    {'letter': 'mb', 'pkey': 'mb', 'ipa': '/m/', 'hint': '므', 'desc': TEAM_GUIDE['mb']['desc'], 'cue': 'comb', 'cueKo': '빗', 'cuePos': 'end'},
]

E6_SENTENCES = [
    {'id': 'e6-1', 'text': 'The sheep can sleep.', 'answer': 'sleep', 'blankIdx': 3, 'choices': ['sleep', 'sheep'], 'ko': '양이 잠을 잘 수 있어요.'},
    {'id': 'e6-2', 'text': 'The train is on the road.', 'answer': 'train', 'blankIdx': 1, 'choices': ['train', 'rain'], 'ko': '기차가 길 위에 있어요.'},
    {'id': 'e6-3', 'text': 'The goat is in the boat.', 'answer': 'boat', 'blankIdx': 5, 'choices': ['boat', 'cot'], 'ko': '염소가 배 안에 있어요.'},
    {'id': 'e6-4', 'text': 'The moon is up.', 'answer': 'moon', 'blankIdx': 1, 'choices': ['moon', 'room'], 'ko': '달이 떠 있어요.'},
    {'id': 'e6-5', 'text': 'The cow is big.', 'answer': 'cow', 'blankIdx': 1, 'choices': ['cow', 'how'], 'ko': '소가 커요.'},
    {'id': 'e6-6', 'text': 'The coin is in the box.', 'answer': 'coin', 'blankIdx': 1, 'choices': ['coin', 'oil'], 'ko': '동전이 상자 안에 있어요.'},
    {'id': 'e6-7', 'text': 'I see a toy.', 'answer': 'toy', 'blankIdx': 3, 'choices': ['toy', 'boy'], 'ko': '나는 장난감을 봐요.'},
    {'id': 'e6-8', 'text': 'The light is on.', 'answer': 'light', 'blankIdx': 1, 'choices': ['light', 'night'], 'ko': '불이 켜져 있어요.'},
    {'id': 'e6-9', 'text': 'I write with a pen.', 'answer': 'write', 'blankIdx': 1, 'choices': ['write', 'wrap'], 'ko': '나는 펜으로 써요.'},
    {'id': 'e6-10', 'text': 'The lamb can run.', 'answer': 'lamb', 'blankIdx': 1, 'choices': ['lamb', 'lamp'], 'ko': '새끼 양이 달릴 수 있어요.'},
]
E6_SIGHT = E5_SIGHT | {'with', 'I'}

# ---------------------------------------------------------------------------
# Dolch 220 하트워드 — (level, heart 글자 위치[], 짧은 힌트 or None)
# ---------------------------------------------------------------------------
HW_LEVELS = [
    {'id': 'pre', 'name': 'Pre-Primer', 'ko': '준비 단계', 'count': 40},
    {'id': 'primer', 'name': 'Primer', 'ko': '입문 단계', 'count': 52},
    {'id': 'g1', 'name': 'Grade 1', 'ko': '1학년', 'count': 41},
    {'id': 'g2', 'name': 'Grade 2', 'ko': '2학년', 'count': 46},
    {'id': 'g3', 'name': 'Grade 3', 'ko': '3학년', 'count': 41},
]

_DEFAULT_TIP = '글자 소리대로 차근차근 읽어요.'

HW_WORDS = {
    # ---- Pre-Primer (40) ----
    'a': ('pre', [0], '글자 이름 “에이”가 아니라 약하게 “어”로 읽어요.'),
    'and': ('pre', [], None),
    'away': ('pre', [0, 3], '첫 a는 약하게 “어”, 끝 ay는 “에이”.'),
    'big': ('pre', [], None),
    'blue': ('pre', [2, 3], 'ue는 “우” 소리.'),
    'can': ('pre', [], None),
    'come': ('pre', [1, 3], 'o는 “어”, 끝 e는 소리 없음.'),
    'down': ('pre', [2, 3], 'ow는 “아우”.'),
    'find': ('pre', [1], 'i가 “아이”로 길게.'),
    'for': ('pre', [1], 'or은 “오르”처럼.'),
    'funny': ('pre', [4], 'y는 “이”.'),
    'go': ('pre', [1], 'o는 “오우”.'),
    'help': ('pre', [], None),
    'here': ('pre', [3], '끝 e는 소리 없음, ere는 “이어”.'),
    'I': ('pre', [0], '대문자 I는 “아이”.'),
    'in': ('pre', [], None),
    'is': ('pre', [1], 's는 “즈” 소리.'),
    'it': ('pre', [], None),
    'jump': ('pre', [], None),
    'little': ('pre', [3, 5], 'le는 “을”처럼.'),
    'look': ('pre', [1, 2], 'oo는 짧게 “우”.'),
    'make': ('pre', [1, 3], 'a_e는 “에이”, 끝 e는 소리 없음.'),
    'me': ('pre', [1], 'e는 “이”.'),
    'my': ('pre', [1], 'y는 “아이”.'),
    'not': ('pre', [], None),
    'one': ('pre', [0, 1, 2], 'o는 “워”, 끝 e는 소리 없음.'),
    'play': ('pre', [2, 3], 'ay는 “에이”.'),
    'red': ('pre', [], None),
    'run': ('pre', [], None),
    'said': ('pre', [1, 2], 'ai는 “에”.'),
    'see': ('pre', [1, 2], 'ee는 “이”.'),
    'the': ('pre', [2], 'e는 약하게 “어”.'),
    'three': ('pre', [2, 3], 'th는 “쓰”, ee는 “이”.'),
    'to': ('pre', [1], 'o는 “우”.'),
    'two': ('pre', [1, 2], 'w는 소리 없음, o는 “우”.'),
    'up': ('pre', [], None),
    'we': ('pre', [1], 'e는 “이”.'),
    'where': ('pre', [2, 3, 4], 'wh는 “우”, ere는 “에어”.'),
    'yellow': ('pre', [4, 5], 'ow는 “오우”.'),
    'you': ('pre', [1, 2], 'ou는 “우”.'),
    # ---- Primer (52) ----
    'all': ('primer', [1, 2], 'al은 “올”.'),
    'am': ('primer', [], None),
    'are': ('primer', [1, 2], '끝 e는 소리 없음, are는 “아르”.'),
    'at': ('primer', [], None),
    'ate': ('primer', [0, 2], 'a_e는 “에이”.'),
    'be': ('primer', [1], 'e는 “이”.'),
    'black': ('primer', [3], 'ck는 “크”.'),
    'brown': ('primer', [2, 3], 'ow는 “아우”.'),
    'but': ('primer', [], None),
    'came': ('primer', [1, 3], 'a_e는 “에이”.'),
    'did': ('primer', [], None),
    'do': ('primer', [1], 'o는 “우”.'),
    'eat': ('primer', [1, 2], 'ea는 “이”.'),
    'four': ('primer', [1, 2, 3], 'our은 “오르”.'),
    'get': ('primer', [], None),
    'good': ('primer', [1, 2], 'oo는 짧게 “우”.'),
    'have': ('primer', [1, 3], 'a는 “애”, 끝 e는 소리 없음.'),
    'he': ('primer', [1], 'e는 “이”.'),
    'into': ('primer', [3], 'o는 “우”.'),
    'like': ('primer', [1, 3], 'i_e는 “아이”.'),
    'must': ('primer', [], None),
    'new': ('primer', [1, 2], 'ew는 “우”.'),
    'no': ('primer', [1], 'o는 “오우”.'),
    'now': ('primer', [1, 2], 'ow는 “아우”.'),
    'on': ('primer', [], None),
    'our': ('primer', [1, 2], 'ou는 “아우”처럼.'),
    'out': ('primer', [1, 2], 'ou는 “아우”.'),
    'please': ('primer', [2, 3, 4], 'ea는 “이”, 끝 e는 소리 없음.'),
    'pretty': ('primer', [2, 3, 4], 'e는 “이”, y는 “이”.'),
    'ran': ('primer', [], None),
    'ride': ('primer', [1, 3], 'i_e는 “아이”.'),
    'saw': ('primer', [1, 2], 'aw는 “어”.'),
    'say': ('primer', [1, 2], 'ay는 “에이”.'),
    'she': ('primer', [2], 'e는 “이”.'),
    'so': ('primer', [1], 'o는 “오우”.'),
    'soon': ('primer', [1, 2], 'oo는 “우”.'),
    'that': ('primer', [], None),
    'there': ('primer', [2, 3, 4], 'ere는 “에어”.'),
    'they': ('primer', [2, 3], 'ey는 “에이”.'),
    'this': ('primer', [], None),
    'too': ('primer', [1, 2], 'oo는 “우”.'),
    'under': ('primer', [], None),
    'want': ('primer', [1, 3], 'a는 “아”, n은 약하게.'),
    'was': ('primer', [1, 2], 'a는 “어”, s는 “즈”.'),
    'well': ('primer', [], None),
    'went': ('primer', [], None),
    'what': ('primer', [1, 2], 'wh는 “우”, a는 “아”.'),
    'white': ('primer', [2, 3, 4], 'wh는 “우”, i_e는 “아이”.'),
    'who': ('primer', [1, 2], 'wh는 “후”.'),
    'will': ('primer', [], None),
    'with': ('primer', [], None),
    'yes': ('primer', [], None),
    # ---- Grade 1 (41) ----
    'after': ('g1', [], None),
    'again': ('g1', [2, 3], 'ai는 “에”.'),
    'an': ('g1', [], None),
    'any': ('g1', [1, 2], 'a는 “에”, y는 “이”.'),
    'as': ('g1', [1], 's는 “즈”.'),
    'ask': ('g1', [], None),
    'by': ('g1', [1], 'y는 “아이”.'),
    'could': ('g1', [1, 2, 3], 'ou는 “우”, l은 소리 없음.'),
    'every': ('g1', [2, 4], '가운데 e는 약하게, y는 “이”.'),
    'fly': ('g1', [2], 'y는 “아이”.'),
    'from': ('g1', [], None),
    'give': ('g1', [1, 3], 'i는 “이”, 끝 e는 소리 없음.'),
    'going': ('g1', [0, 1, 2, 3], 'go + ing.'),
    'had': ('g1', [], None),
    'has': ('g1', [1], 's는 “즈”.'),
    'her': ('g1', [1], 'er은 “어르”.'),
    'him': ('g1', [], None),
    'his': ('g1', [2], 's는 “즈”.'),
    'how': ('g1', [1, 2], 'ow는 “아우”.'),
    'just': ('g1', [], None),
    'know': ('g1', [1, 2], 'k는 소리 없음, ow는 “오우”.'),
    'let': ('g1', [], None),
    'live': ('g1', [1, 3], 'i는 “이”, 끝 e는 소리 없음.'),
    'may': ('g1', [1, 2], 'ay는 “에이”.'),
    'of': ('g1', [1], 'f는 “브” 소리.'),
    'old': ('g1', [], None),
    'once': ('g1', [0, 1, 3], 'o는 “워”, c는 “스”.'),
    'open': ('g1', [1], 'o는 “오우”.'),
    'over': ('g1', [1], 'o는 “오우”.'),
    'put': ('g1', [1], 'u는 “우”.'),
    'round': ('g1', [1, 2, 3], 'ou는 “아우”.'),
    'some': ('g1', [1, 3], 'o는 “어”, 끝 e는 소리 없음.'),
    'stop': ('g1', [], None),
    'take': ('g1', [1, 3], 'a_e는 “에이”.'),
    'thank': ('g1', [], None),
    'them': ('g1', [], None),
    'then': ('g1', [], None),
    'think': ('g1', [], None),
    'walk': ('g1', [2], 'l은 소리 없음.'),
    'were': ('g1', [1, 3], 'ere는 “어르”.'),
    'when': ('g1', [1, 2], 'wh는 “우”, e는 “에”.'),
    # ---- Grade 2 (46) ----
    'always': ('g2', [2, 3, 4], 'ay는 “에이”, s는 “즈”.'),
    'around': ('g2', [1, 2, 3], 'ou는 “아우”.'),
    'because': ('g2', [3, 4, 5, 6], 'au는 “어”, 끝 se는 “즈”.'),
    'been': ('g2', [1, 2], 'ee는 “이”.'),
    'before': ('g2', [1, 4, 5], 'e는 “이”, ore는 “오르”.'),
    'best': ('g2', [], None),
    'both': ('g2', [2, 3], 'th는 “쓰”.'),
    'buy': ('g2', [1, 2], 'u는 소리 없음, y는 “아이”.'),
    'call': ('g2', [1, 2], 'a는 “올”.'),
    'cold': ('g2', [1], 'o는 “오우”.'),
    'does': ('g2', [1, 2, 3], 'o는 “어”, s는 “즈”.'),
    "don't": ('g2', [1], 'o는 “오우”.'),
    'fast': ('g2', [], None),
    'first': ('g2', [1, 2], 'ir은 “어르”.'),
    'five': ('g2', [1, 3], 'i_e는 “아이”.'),
    'found': ('g2', [1, 2, 3], 'ou는 “아우”.'),
    'gave': ('g2', [1, 3], 'a_e는 “에이”.'),
    'goes': ('g2', [1, 2], 'o는 “오우”, es는 “즈”.'),
    'green': ('g2', [2, 3], 'ee는 “이”.'),
    'its': ('g2', [], None),
    'made': ('g2', [1, 3], 'a_e는 “에이”.'),
    'many': ('g2', [1, 3], 'a는 “에”, y는 “이”.'),
    'off': ('g2', [], None),
    'or': ('g2', [1], 'or은 “오르”.'),
    'pull': ('g2', [1], 'u는 “우”.'),
    'read': ('g2', [1, 2], 'ea는 “이”.'),
    'right': ('g2', [2, 3, 4], 'igh는 “아이”.'),
    'sing': ('g2', [], None),
    'sit': ('g2', [], None),
    'sleep': ('g2', [2, 3], 'ee는 “이”.'),
    'tell': ('g2', [], None),
    'their': ('g2', [1, 2, 3], 'ei는 “에어”.'),
    'these': ('g2', [1, 3], 'e_e는 “이”.'),
    'those': ('g2', [1, 3], 'o_e는 “오우”.'),
    'upon': ('g2', [], None),
    'us': ('g2', [], None),
    'use': ('g2', [0, 2], 'u_e는 “유”.'),
    'very': ('g2', [], None),
    'wash': ('g2', [], None),
    'which': ('g2', [1, 2], 'wh는 “우”.'),
    'why': ('g2', [1, 2], 'wh는 “와이”.'),
    'wish': ('g2', [], None),
    'work': ('g2', [1, 2], 'or은 “워르”.'),
    'would': ('g2', [1, 2, 3], 'ou는 “우”, l은 소리 없음.'),
    'write': ('g2', [1, 2, 3], 'w는 소리 없음, i_e는 “아이”.'),
    'your': ('g2', [1, 2, 3], 'our은 “오르”.'),
    # ---- Grade 3 (41) ----
    'about': ('g3', [1, 2, 3], 'ou는 “아우”.'),
    'better': ('g3', [], None),
    'bring': ('g3', [], None),
    'carry': ('g3', [2, 4], 'a는 “애”, y는 “이”.'),
    'clean': ('g3', [2, 3], 'ea는 “이”.'),
    'cut': ('g3', [], None),
    'done': ('g3', [1, 3], 'o는 “어”, 끝 e는 소리 없음.'),
    'draw': ('g3', [2, 3], 'aw는 “어”.'),
    'drink': ('g3', [], None),
    'eight': ('g3', [1, 2, 3, 4], 'eigh는 “에이”.'),
    'fall': ('g3', [1], 'a는 “올”.'),
    'far': ('g3', [1], 'ar은 “아르”.'),
    'full': ('g3', [1], 'u는 “우”.'),
    'got': ('g3', [], None),
    'grow': ('g3', [2, 3], 'ow는 “오우”.'),
    'hold': ('g3', [1], 'o는 “오우”.'),
    'hot': ('g3', [], None),
    'hurt': ('g3', [1, 2], 'ur은 “어르”.'),
    'if': ('g3', [], None),
    'keep': ('g3', [1, 2], 'ee는 “이”.'),
    'kind': ('g3', [1], 'i는 “아이”.'),
    'laugh': ('g3', [1, 2, 3, 4], 'au는 “애”, gh는 “프”.'),
    'light': ('g3', [2, 3, 4], 'igh는 “아이”.'),
    'long': ('g3', [], None),
    'much': ('g3', [], None),
    'myself': ('g3', [2], 'y는 “아이”.'),
    'never': ('g3', [], None),
    'only': ('g3', [2], 'y는 “이”.'),
    'own': ('g3', [1, 2], 'ow는 “오우”.'),
    'pick': ('g3', [], None),
    'seven': ('g3', [], None),
    'shall': ('g3', [1], 'a는 “올”.'),
    'show': ('g3', [2, 3], 'ow는 “오우”.'),
    'six': ('g3', [], None),
    'small': ('g3', [1], 'a는 “올”.'),
    'start': ('g3', [1, 2], 'ar은 “아르”.'),
    'ten': ('g3', [], None),
    'today': ('g3', [1, 3], 'o는 “우”, ay는 “에이”.'),
    'together': ('g3', [1, 2, 3, 4], 'to는 “투”, 가운데 e는 약하게.'),
    'try': ('g3', [1], 'y는 “아이”.'),
    'warm': ('g3', [1, 2], 'ar은 “워르”.'),
}
HW_TIP_DEFAULT = _DEFAULT_TIP

# ---------------------------------------------------------------------------
# 신규 클레이 그림 36장 (E4 13 + E5 11 + E6 12)
# ---------------------------------------------------------------------------
IMAGE_STYLE = ('cute 3D polymer clay {subject}, soft pastel {color} studio background, '
               'handmade clay texture with subtle fingerprints, soft rounded studio lighting, '
               'centered square composition, no text, no letters, no numbers, no watermark')

IMAGE_PROMPTS = {
    # E4 (13)
    'en_face':  ('a round smiling child face with rosy cheeks and happy eyes', 'cream'),
    'en_cape':  ('a bright red superhero cape fluttering with a small yellow star shape', 'sky blue'),
    'en_bike':  ('a cute small red bicycle with round wheels and a little bell', 'mint green'),
    'en_hike':  ('a happy kid hiking with a backpack and a walking stick on a little hill', 'sky blue'),
    'en_kite':  ('a colorful diamond-shaped kite with a long ribbon tail flying in the sky', 'sky blue'),
    'en_pine':  ('a tall green pine tree with layered branches', 'cream'),
    'en_ride':  ('a happy child riding a small brown pony', 'warm yellow'),
    'en_hide':  ('a cheeky little kid peeking out from behind a green bush', 'mint green'),
    'en_bone':  ('a cute white dog bone with rounded ends', 'soft pink'),
    'en_cone':  ('an ice cream cone with a scoop of pink and mint ice cream', 'cream'),
    'en_rose':  ('a single red rose flower with green leaves and a soft petal spiral', 'soft pink'),
    'en_rope':  ('a coiled jump rope with wooden handles', 'lavender'),
    'en_wave':  ('a curling turquoise ocean wave with white foam crest', 'sky blue'),
    # E5 (11)
    'en_car':   ('a cute small rounded red car with big friendly headlights', 'sky blue'),
    'en_jar':   ('a clear glass jar with a lid and a tiny cookie inside', 'cream'),
    'en_barn':  ('a red wooden farm barn with a pale roof and a small hayloft door', 'sky blue'),
    'en_park':  ('a cozy little park with a bench, a green tree and a small slide', 'mint green'),
    'en_shark': ('a friendly smiling blue shark with a dorsal fin swimming', 'sky blue'),
    'en_harp':  ('a golden harp with a curved frame and many strings', 'lavender'),
    'en_fork':  ('a shiny silver fork with rounded prongs', 'cream'),
    'en_corn':  ('a bright yellow ear of corn with green husk leaves', 'sky blue'),
    'en_horn':  ('a curved golden horn with a shiny round bell', 'lavender'),
    'en_storm': ('a dark gray storm cloud with a bright lightning bolt and raindrops', 'lavender'),
    'en_horse': ('a cute brown horse standing with a soft mane and tail', 'mint green'),
    # E6 (12)
    'en_bee':   ('a cute fluffy yellow and black striped bumblebee with little wings', 'sky blue'),
    'en_tree':  ('a big leafy green tree with a thick brown trunk', 'sky blue'),
    'en_sheep': ('a fluffy white sheep with a soft round wool coat', 'mint green'),
    'en_train': ('a cute colorful toy train engine with round windows and wheels', 'peach'),
    'en_goat':  ('a cute white goat with small curved horns and a little beard', 'mint green'),
    'en_snow':  ('a happy snowman wearing a scarf and hat with falling snowflakes', 'sky blue'),
    'en_moon':  ('a glowing crescent moon with a soft smiling face and tiny stars', 'navy blue'),
    'en_cow':   ('a cute black and white spotted cow with a pink nose', 'mint green'),
    'en_coin':  ('a shiny golden coin with a star embossed in the center', 'cream'),
    'en_boy':   ('a happy little boy standing and smiling in a blue shirt', 'peach'),
    'en_knife': ('a small kitchen knife with a wooden handle and rounded silver blade', 'cream'),
    'en_lamb':  ('a fluffy baby lamb with soft white wool and tiny hooves', 'mint green'),
}
NEW_IMAGE_KEYS = list(IMAGE_PROMPTS.keys())


# ---------------------------------------------------------------------------
# 도우미
# ---------------------------------------------------------------------------
def apply_defaults(stage, words):
    """E4/E5/E6 단어에 패턴 메타(vowelIdx·pkey·eIdx 등)를 채워 사본을 돌려준다."""
    out = {}
    for w, info in words.items():
        d = dict(info)
        if 'pattern' not in d and stage == 'E4':
            vi0 = [i for i, ch in enumerate(w) if ch in 'aeiou'][0]
            d['pattern'] = w[vi0] + '_e'
        pat = d['pattern']
        if pattern_is_magic(pat):
            vi = w.find(pat[0])
            ei = len(w) - 1 if w.endswith(pat[2]) else -1
            d['vowelIdx'] = vi
            d['eIdx'] = ei
            d['patternLen'] = 1
            d['pkey'] = pat
            d['pk'] = 'magic'
        else:
            vi = w.find(pat)
            d['vowelIdx'] = vi
            d['patternLen'] = len(pat)
            d['pkey'] = info.get('pkey', pat)
            d['pk'] = PATTERN_KIND.get(d['pkey'], 'team')
        out[w] = d
    return out


def pattern_is_magic(pat):
    return len(pat) == 3 and pat[1] == '_' and pat[0] in 'aeiou' and pat[2] == 'e'


def _pair_pool(stage):
    if stage == 'E4':
        return E4_WORDS, E4_EXTRAS, E4_PAIRS, E4_CONTRAST_RULES, MAGIC_GUIDE, E4_SENTENCES, E4_SIGHT, E4_PHONEMES
    if stage == 'E5':
        return E5_WORDS, E5_EXTRAS, E5_PAIRS, E5_CONTRAST_RULES, R_GUIDE, E5_SENTENCES, E5_SIGHT, E5_PHONEMES
    if stage == 'E6':
        return E6_WORDS, E6_EXTRAS, E6_PAIRS, E6_CONTRAST_RULES, TEAM_GUIDE, E6_SENTENCES, E6_SIGHT, E6_PHONEMES
    raise KeyError(stage)


def guide_for(pattern_or_pkey):
    for g in (MAGIC_GUIDE, R_GUIDE, TEAM_GUIDE):
        if pattern_or_pkey in g:
            return g[pattern_or_pkey]
    return None


def validate():
    errs = []
    # ---- 이전 단계 단어 집합 ----
    e1 = set(C2.E1_WORDS_FOR_CHECK)
    e2 = set(C2.E2_WORDS) | set(C2.E2_EXTRAS)
    e3 = set(C2.E3_WORDS)
    e4 = set(E4_WORDS)
    e5 = set(E5_WORDS)
    e6 = set(E6_WORDS)
    if len(e4) != 60:
        errs.append('E4 count %d' % len(e4))
    if len(e5) != 55:
        errs.append('E5 count %d' % len(e5))
    if len(e6) != 74:
        errs.append('E6 count %d' % len(e6))
    for nm, cur, prev in (('E4', e4, e1 | e2 | e3), ('E5', e5, e1 | e2 | e3 | e4), ('E6', e6, e1 | e2 | e3 | e4 | e5)):
        dup = cur & prev
        if dup:
            errs.append('%s duplicates: %s' % (nm, sorted(dup)))
    # ---- 단어 메타 ----
    for stage, words in (('E4', E4_WORDS), ('E5', E5_WORDS), ('E6', E6_WORDS)):
        wd = apply_defaults(stage, words)
        ex = _pair_pool(stage)[1]
        if set(wd) & set(ex):
            errs.append('%s words&extras overlap' % stage)
        for w, info in wd.items():
            if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
                errs.append('%s ko/ipa %s' % (stage, w))
            g = guide_for(info['pkey'])
            if not g or not g.get('ipa') or not g.get('desc'):
                errs.append('%s guide %s %s' % (stage, w, info['pkey']))
            if info['vowelIdx'] < 0:
                errs.append('%s pattern pos %s %s' % (stage, w, info['pattern']))
            if info.get('pk') == 'magic' and info.get('eIdx') != len(w) - 1:
                errs.append('%s silent e %s' % (stage, w))
            im = info.get('img')
            if im and im.startswith('en_') and im not in IMAGE_PROMPTS:
                errs.append('%s missing prompt %s (%s)' % (stage, im, w))
        for w, info in ex.items():
            if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', str(info.get('ipa', ''))):
                errs.append('%s extra ko/ipa %s' % (stage, w))
            if info.get('img') and info['img'].startswith('en_') and info['img'] not in IMAGE_PROMPTS:
                errs.append('%s extra missing prompt %s' % (stage, w))
    # ---- 쌍 ----
    for stage in ('E4', 'E5', 'E6'):
        words, extras, pairs, crules, guide, sents, sight, phs = _pair_pool(stage)
        wd = apply_defaults(stage, words)
        allw = dict(wd)
        for w in extras:
            d = dict(extras[w]); d['isExtra'] = True; allw[w] = d
        cov = set()
        seen_pairs = set()
        for a, b, kind in pairs:
            key = tuple(sorted((a, b)))
            if key in seen_pairs:
                errs.append('%s dup pair %s/%s' % (stage, a, b))
            seen_pairs.add(key)
            if a not in allw or b not in allw or a == b:
                errs.append('%s pair word %s/%s' % (stage, a, b)); continue
            cov.add(a); cov.add(b)
            if kind == 'minimal':
                if len(a) != len(b):
                    errs.append('%s minimal length %s/%s' % (stage, a, b)); continue
                diffs = [i for i in range(len(a)) if a[i] != b[i]]
                if len(diffs) != 1:
                    errs.append('%s minimal diffs %s/%s %s' % (stage, a, b, diffs)); continue
                d = diffs[0]
                # 패턴 안 글자가 다르면(예: mule/mole, card/cord) 패턴 비교로 처리 → ok
                if not (a[d] in 'aeiou' and b[d] in 'aeiou') and not (a[d].isalpha() and b[d].isalpha()):
                    errs.append('%s minimal char %s/%s' % (stage, a, b))
            elif kind == 'magic':
                if stage != 'E4':
                    errs.append('%s magic only E4' % stage)
                ma = wd.get(a); mb = wd.get(b)
                mword = a if ma else (b if mb else None)
                if not mword or not (allw[a].get('isExtra') or allw[b].get('isExtra')):
                    errs.append('%s magic pair needs one E4 word + one extra: %s/%s' % (stage, a, b))
                elif wd[mword].get('pk') != 'magic':
                    errs.append('%s magic word not magic %s' % (stage, mword))
            elif kind == 'contrast':
                auto_ok = (allw[a].get('pkey') and allw[b].get('pkey'))
                if (a, b) not in crules and (b, a) not in crules and not auto_ok:
                    errs.append('%s missing contrast rule %s/%s' % (stage, a, b))
            else:
                errs.append('%s unknown kind %s' % (stage, kind))
        miss = set(wd) - cov
        if miss:
            errs.append('%s uncovered words: %s' % (stage, sorted(miss)))
        # phonemes
        if len(phs) != {'E4': 5, 'E5': 6, 'E6': 15}[stage]:
            errs.append('%s phoneme count %d' % (stage, len(phs)))
        if len({p['letter'] for p in phs}) != len(phs):
            errs.append('%s duplicate phonemes' % stage)
        for p in phs:
            g = guide_for(p.get('pkey', p.get('pattern', p['letter'])))
            if not g:
                errs.append('%s phoneme guide %s' % (stage, p['letter']))
            cue = p['cue']
            if 'cueStart' in p:
                ci, cl = p['cueStart'], p.get('cueLen', len(p['letter']))
                if not (0 <= ci < len(cue)) or cl < 1:
                    errs.append('%s cueStart %s' % (stage, p['letter']))
            else:
                pat = p.get('pattern', p['letter'])
                if pat not in cue:
                    errs.append('%s cue missing pattern %s %s' % (stage, p['letter'], cue))
                else:
                    ci = cue.find(pat)
                    if p['cuePos'] == 'start' and ci != 0:
                        errs.append('%s cue pos start %s' % (stage, p['letter']))
        # sentences
        prior = set()
        if stage in ('E5', 'E6'):
            prior |= e4 | set(E4_EXTRAS)
        if stage == 'E6':
            prior |= e5 | set(E5_EXTRAS)
        for s in sents:
            toks = s['text'].replace('.', '').split(' ')
            if toks[s['blankIdx']].rstrip('.') != s['answer']:
                errs.append('%s sent blank %s' % (stage, s['id']))
            for tk in toks:
                low = tk.lower()
                tl = tk
                okw = (tk in allw) or (low in allw) or (low in e1) or (low in e2) or (low in e3) or (low in prior) or (tk in sight) or (low in {x.lower() for x in sight})
                if not okw:
                    errs.append('%s sent word %s %s' % (stage, s['id'], tk))
            if len(s['choices']) != 2 or s['answer'] not in s['choices'] or s['choices'][0] == s['choices'][1]:
                errs.append('%s sent choices %s' % (stage, s['id']))
            if tuple(sorted(s['choices'])) not in seen_pairs:
                errs.append('%s sent choices not a listed pair %s %s' % (stage, s['id'], s['choices']))
    # ---- 하트워드 ----
    if len(HW_WORDS) != 220:
        errs.append('HW count %d' % len(HW_WORDS))
    lv = {}
    for w, (level, heart, tip) in HW_WORDS.items():
        lv[level] = lv.get(level, 0) + 1
        if level not in {x['id'] for x in HW_LEVELS}:
            errs.append('HW bad level %s' % w)
        for i in heart:
            if not (0 <= i < len(w)):
                errs.append('HW heart idx %s %s' % (w, heart))
        if heart and not tip:
            errs.append('HW heart without tip %s' % w)
        if not re.fullmatch(r"[a-z]+('[a-z]+)?|[IA]", w):
            errs.append('HW shape %s' % w)
    for L in HW_LEVELS:
        if lv.get(L['id'], 0) != L['count']:
            errs.append('HW level %s count %d != %d' % (L['id'], lv.get(L['id'], 0), L['count']))
    # ---- 이미지 ----
    if len(IMAGE_PROMPTS) != 36:
        errs.append('images %d' % len(IMAGE_PROMPTS))
    used = set()
    for words in (E4_WORDS, E5_WORDS, E6_WORDS):
        for w, info in words.items():
            im = info.get('img')
            if im and im.startswith('en_'):
                used.add(im)
    unused = set(IMAGE_PROMPTS) - used
    if unused:
        errs.append('unused prompts: %s' % sorted(unused))
    return errs


if __name__ == '__main__':
    e = validate()
    print('validation errors:', len(e))
    for x in e:
        print('  -', x)
    print('E4: %d words, %d extras, %d pairs' % (len(E4_WORDS), len(E4_EXTRAS), len(E4_PAIRS)))
    print('E5: %d words, %d extras, %d pairs' % (len(E5_WORDS), len(E5_EXTRAS), len(E5_PAIRS)))
    print('E6: %d words, %d extras, %d pairs' % (len(E6_WORDS), len(E6_EXTRAS), len(E6_PAIRS)))
    print('HW: %d words · levels %s' % (len(HW_WORDS), {L['id']: sum(1 for w in HW_WORDS.values() if w[0] == L['id']) for L in HW_LEVELS}))
    print('images: %d' % len(IMAGE_PROMPTS))
