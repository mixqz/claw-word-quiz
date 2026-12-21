# -*- coding: utf-8 -*-
"""Phase B-4: 영어 파닉스 339 → 600단어 보강 (+261 신규 단어 · +36 신규 문장) 콘텐츠 원장.

- E1 단모음 a·i·o CVC: 30 → 70 (+40)
- E2 단모음 u·e + 나머지 자음 CVC: 60 → 100 (+40)
- E3 이중자음·블렌드: 60 → 110 (+50)
- E4 매직 E (VCe): 60 → 100 (+40)
- E5 R-조절 모음: 55 → 95 (+40)
- E6 모음팀·이중모음·묵음: 74 → 125 (+51)
합계 70 + 100 + 110 + 100 + 95 + 125 = 600 (기존 339 유지 + 신규 261)
문장: E1 5 → 11 (+6) · E2~E6 10 → 16 (+6 each) = 55 → 91 (+36)

기존 339단어 · 쌍 · 문장 · 음소 · E0 26글자 · Dolch 220 · 기존 en-audio-e*.js 값은 건드리지 않고
새 단어·쌍·문장만 뒤에 덧붙인다(build_en_data_b4.py).
모든 신규 단어는 단계까지 배운 GPC만으로 탈코딩되고, 모든 600단어가 최소 1개 쌍으로 덮인다.
"""
import re

import b2_content as C2
import b3_content as C3

# ---------------------------------------------------------------------------
# E1 신규 40 — 단모음 a·i·o 3글자 CVC
# ---------------------------------------------------------------------------
E1_NEW = {
    # a (16)
    'bat': {'ko': '박쥐', 'ipa': '/bæt/', 'vowel': 'a'},
    'fat': {'ko': '뚱뚱한', 'ipa': '/fæt/', 'vowel': 'a'},
    'pat': {'ko': '토닥이다', 'ipa': '/pæt/', 'vowel': 'a'},
    'rat': {'ko': '쥐', 'ipa': '/ræt/', 'vowel': 'a'},
    'sat': {'ko': '앉았다', 'ipa': '/sæt/', 'vowel': 'a'},
    'lap': {'ko': '무릎', 'ipa': '/læp/', 'vowel': 'a'},
    'nap': {'ko': '낮잠', 'ipa': '/næp/', 'vowel': 'a'},
    'tap': {'ko': '톡톡 두드리다', 'ipa': '/tæp/', 'vowel': 'a'},
    'gap': {'ko': '틈새', 'ipa': '/gæp/', 'vowel': 'a'},
    'can': {'ko': '캔', 'ipa': '/kæn/', 'vowel': 'a'},
    'man': {'ko': '남자', 'ipa': '/mæn/', 'vowel': 'a'},
    'ran': {'ko': '달렸다', 'ipa': '/ræn/', 'vowel': 'a'},
    'dad': {'ko': '아빠', 'ipa': '/dæd/', 'vowel': 'a'},
    'sad': {'ko': '슬픈', 'ipa': '/sæd/', 'vowel': 'a'},
    'tag': {'ko': '꼬리표', 'ipa': '/tæg/', 'vowel': 'a'},
    'ham': {'ko': '햄', 'ipa': '/hæm/', 'vowel': 'a'},
    # i (13)
    'fin': {'ko': '지느러미', 'ipa': '/fɪn/', 'vowel': 'i'},
    'kid': {'ko': '아이', 'ipa': '/kɪd/', 'vowel': 'i'},
    'lid': {'ko': '뚜껑', 'ipa': '/lɪd/', 'vowel': 'i'},
    'dim': {'ko': '어둑한', 'ipa': '/dɪm/', 'vowel': 'i'},
    'tin': {'ko': '양철 통', 'ipa': '/tɪn/', 'vowel': 'i'},
    'dip': {'ko': '살짝 담그다', 'ipa': '/dɪp/', 'vowel': 'i'},
    'hip': {'ko': '엉덩이', 'ipa': '/hɪp/', 'vowel': 'i'},
    'rip': {'ko': '찢다', 'ipa': '/rɪp/', 'vowel': 'i'},
    'sip': {'ko': '홀짝 마시다', 'ipa': '/sɪp/', 'vowel': 'i'},
    'tip': {'ko': '끝', 'ipa': '/tɪp/', 'vowel': 'i'},
    'bib': {'ko': '턱받이', 'ipa': '/bɪb/', 'vowel': 'i'},
    'pit': {'ko': '구덩이', 'ipa': '/pɪt/', 'vowel': 'i'},
    'rim': {'ko': '테두리', 'ipa': '/rɪm/', 'vowel': 'i'},
    # o (11)
    'dot': {'ko': '점', 'ipa': '/dɑt/', 'vowel': 'o'},
    'got': {'ko': '받았다', 'ipa': '/gɑt/', 'vowel': 'o'},
    'lot': {'ko': '많은', 'ipa': '/lɑt/', 'vowel': 'o'},
    'rot': {'ko': '썩다', 'ipa': '/rɑt/', 'vowel': 'o'},
    'pop': {'ko': '펑 터지다', 'ipa': '/pɑp/', 'vowel': 'o'},
    'hog': {'ko': '큰 돼지', 'ipa': '/hɔg/', 'vowel': 'o'},
    'jog': {'ko': '조깅하다', 'ipa': '/dʒɑg/', 'vowel': 'o'},
    'pod': {'ko': '꼬투리', 'ipa': '/pɑd/', 'vowel': 'o'},
    'rob': {'ko': '빼앗다', 'ipa': '/rɑb/', 'vowel': 'o'},
    'sob': {'ko': '흐느끼다', 'ipa': '/sɑb/', 'vowel': 'o'},
    'job': {'ko': '일자리', 'ipa': '/dʒɑb/', 'vowel': 'o'},
}

# E1 신규 최소대립쌍 49 — 신규 40단어 전부 포함(나머지 짝은 기존 E1 단어)
E1_PAIRS = [
    ('bat', 'cat'), ('fat', 'bat'), ('pat', 'cat'), ('pat', 'pot'), ('rat', 'cat'), ('rat', 'rot'),
    ('sat', 'sit'), ('lap', 'map'), ('lap', 'tap'), ('nap', 'map'), ('gap', 'map'),
    ('can', 'cat'), ('can', 'pan'), ('man', 'map'), ('man', 'fan'), ('ran', 'pan'),
    ('sad', 'dad'), ('tag', 'bag'), ('ham', 'hat'),
    ('fin', 'fan'), ('fin', 'pin'), ('kid', 'lid'), ('dim', 'dig'), ('dim', 'rim'),
    ('tin', 'pin'), ('dip', 'tip'), ('hip', 'tip'), ('rip', 'tip'), ('sip', 'tip'), ('sip', 'sit'),
    ('tip', 'tap'), ('bib', 'big'), ('pit', 'pig'), ('pit', 'pat'),
    ('dot', 'dog'), ('dot', 'hot'), ('got', 'dot'), ('lot', 'dot'), ('lot', 'log'), ('rot', 'dot'),
    ('pop', 'mop'), ('pop', 'top'), ('hog', 'dog'), ('jog', 'dog'), ('pod', 'pot'),
    ('job', 'rob'), ('sob', 'rob'), ('job', 'jog'),
]

# E1 신규 문장 6 (s6~s11) — E1 단어 + 사이트워드(a, the, is, on, in, has)만 사용
E1_SENTENCES = [
    {'id': 's6', 'text': 'The rat sat on the mat.', 'answer': 'sat', 'blankIdx': 2,
     'choices': ['sat', 'sit'], 'ko': '쥐가 매트 위에 앉았어요.'},
    {'id': 's7', 'text': 'Dad has a fat pig.', 'answer': 'fat', 'blankIdx': 3,
     'choices': ['fat', 'bat'], 'ko': '아빠에게 뚱뚱한 돼지가 있어요.'},
    {'id': 's8', 'text': 'The kid can pat the dog.', 'answer': 'pat', 'blankIdx': 3,
     'choices': ['pat', 'pot'], 'ko': '아이가 강아지를 토닥일 수 있어요.'},
    {'id': 's9', 'text': 'The man has a tin cup.', 'answer': 'tin', 'blankIdx': 4,
     'choices': ['tin', 'pin'], 'ko': '남자에게 양철 컵이 있어요.'},
    {'id': 's10', 'text': 'The big lid is on the pot.', 'answer': 'lid', 'blankIdx': 2,
     'choices': ['lid', 'kid'], 'ko': '큰 뚜껑이 냄비 위에 있어요.'},
    {'id': 's11', 'text': 'The sad rat is in the box.', 'answer': 'sad', 'blankIdx': 1,
     'choices': ['sad', 'dad'], 'ko': '슬픈 쥐가 상자 안에 있어요.'},
]
E1_SIGHT_NEW = {'a', 'the', 'is', 'on', 'in', 'has'}

# ---------------------------------------------------------------------------
# E2 신규 40 — 단모음 u·e + 나머지 자음 3글자 CVC
# ---------------------------------------------------------------------------
E2_NEW = {
    # u (10)
    'dug': {'ko': '팠다', 'ipa': '/dʌg/', 'vowel': 'u'},
    'tug': {'ko': '잡아당기다', 'ipa': '/tʌg/', 'vowel': 'u'},
    'gun': {'ko': '총', 'ipa': '/gʌn/', 'vowel': 'u'},
    'gut': {'ko': '용기', 'ipa': '/gʌt/', 'vowel': 'u'},
    'jut': {'ko': '튀어나오다', 'ipa': '/dʒʌt/', 'vowel': 'u'},
    'hub': {'ko': '중심', 'ipa': '/hʌb/', 'vowel': 'u'},
    'rub': {'ko': '문지르다', 'ipa': '/rʌb/', 'vowel': 'u'},
    'sum': {'ko': '합', 'ipa': '/sʌm/', 'vowel': 'u'},
    'hum': {'ko': '콧노래', 'ipa': '/hʌm/', 'vowel': 'u'},
    'pug': {'ko': '퍼그', 'ipa': '/pʌg/', 'vowel': 'u'},
    # e (9)
    'den': {'ko': '굴', 'ipa': '/den/', 'vowel': 'e'},
    'bet': {'ko': '내기하다', 'ipa': '/bet/', 'vowel': 'e'},
    'led': {'ko': '이끌었다', 'ipa': '/led/', 'vowel': 'e'},
    'wed': {'ko': '결혼하다', 'ipa': '/wed/', 'vowel': 'e'},
    'keg': {'ko': '작은 통', 'ipa': '/keg/', 'vowel': 'e'},
    'hem': {'ko': '밑단', 'ipa': '/hem/', 'vowel': 'e'},
    'elf': {'ko': '요정', 'ipa': '/elf/', 'vowel': 'e'},
    'elk': {'ko': '사슴', 'ipa': '/elk/', 'vowel': 'e'},
    'end': {'ko': '끝', 'ipa': '/end/', 'vowel': 'e'},
    # i (8)
    'did': {'ko': '했다', 'ipa': '/dɪd/', 'vowel': 'i'},
    'rid': {'ko': '없애다', 'ipa': '/rɪd/', 'vowel': 'i'},
    'jig': {'ko': '지그춤', 'ipa': '/dʒɪg/', 'vowel': 'i'},
    'rig': {'ko': '장비', 'ipa': '/rɪg/', 'vowel': 'i'},
    'him': {'ko': '그를', 'ipa': '/hɪm/', 'vowel': 'i'},
    'rib': {'ko': '갈비뼈', 'ipa': '/rɪb/', 'vowel': 'i'},
    'lit': {'ko': '불을 켰다', 'ipa': '/lɪt/', 'vowel': 'i'},
    'hid': {'ko': '숨었다', 'ipa': '/hɪd/', 'vowel': 'i'},
    # o (5)
    'bob': {'ko': '살짝 흔들다', 'ipa': '/bɑb/', 'vowel': 'o'},
    'cob': {'ko': '옥수수 속대', 'ipa': '/kɑb/', 'vowel': 'o'},
    'mob': {'ko': '군중', 'ipa': '/mɑb/', 'vowel': 'o'},
    'cod': {'ko': '대구', 'ipa': '/kɑd/', 'vowel': 'o'},
    'bog': {'ko': '늪', 'ipa': '/bɑg/', 'vowel': 'o'},
    # a (8)
    'lab': {'ko': '실험실', 'ipa': '/læb/', 'vowel': 'a'},
    'cab': {'ko': '택시', 'ipa': '/kæb/', 'vowel': 'a'},
    'pad': {'ko': '패드', 'ipa': '/pæd/', 'vowel': 'a'},
    'lad': {'ko': '소년', 'ipa': '/læd/', 'vowel': 'a'},
    'had': {'ko': '가졌다', 'ipa': '/hæd/', 'vowel': 'a'},
    'nag': {'ko': '잔소리하다', 'ipa': '/næg/', 'vowel': 'a'},
    'rag': {'ko': '걸레', 'ipa': '/ræg/', 'vowel': 'a'},
    'wag': {'ko': '꼬리 치다', 'ipa': '/wæg/', 'vowel': 'a'},
}

E2_PAIRS = [
    ('dug', 'hug', 'minimal'), ('tug', 'rug', 'minimal'), ('gun', 'sun', 'minimal'),
    ('gut', 'nut', 'minimal'), ('jut', 'hut', 'minimal'), ('hub', 'tub', 'minimal'),
    ('hub', 'rub', 'minimal'), ('rub', 'tub', 'minimal'), ('sum', 'gum', 'minimal'),
    ('hum', 'gum', 'minimal'), ('hum', 'sum', 'minimal'), ('pug', 'mug', 'minimal'),
    ('den', 'hen', 'minimal'), ('bet', 'get', 'minimal'), ('led', 'red', 'minimal'),
    ('wed', 'web', 'minimal'), ('keg', 'leg', 'minimal'), ('hem', 'hen', 'minimal'),
    ('elf', 'elk', 'minimal'), ('end', 'elf', 'contrast'),
    ('did', 'dig', 'minimal'), ('rid', 'red', 'minimal'), ('jig', 'pig', 'minimal'),
    ('rig', 'wig', 'minimal'), ('him', 'hem', 'minimal'), ('rib', 'rid', 'minimal'),
    ('lit', 'sit', 'minimal'), ('hid', 'rid', 'minimal'),
    ('bob', 'cob', 'minimal'), ('cob', 'cod', 'minimal'), ('mob', 'mop', 'minimal'),
    ('cod', 'nod', 'minimal'), ('bog', 'dog', 'minimal'),
    ('lab', 'cab', 'minimal'), ('cab', 'cat', 'minimal'), ('pad', 'bad', 'minimal'),
    ('lad', 'lab', 'minimal'), ('had', 'bad', 'minimal'), ('nag', 'bag', 'minimal'),
    ('rag', 'rug', 'minimal'), ('wag', 'wig', 'minimal'),
]
E2_CONTRAST_RULES = {
    ('end', 'elf'): 'end의 e는 /e/(에)로 시작하고 끝은 d /d/(드), elf의 e는 /e/(에)로 시작하고 끝은 f /f/(프) — 가운데와 끝소리가 달라요.',
}

# E2 신규 문장 6 (e2-11~e2-16)
E2_SENTENCES = [
    {'id': 'e2-11', 'text': 'The pup can tug the rug.', 'answer': 'tug', 'blankIdx': 3,
     'choices': ['tug', 'rug'], 'ko': '강아지가 양탄자를 잡아당길 수 있어요.'},
    {'id': 'e2-12', 'text': 'The elf has a red hat.', 'answer': 'elf', 'blankIdx': 1,
     'choices': ['elf', 'elk'], 'ko': '요정에게 빨간 모자가 있어요.'},
    {'id': 'e2-13', 'text': 'Dad can dig in the mud.', 'answer': 'dig', 'blankIdx': 2,
     'choices': ['did', 'dig'], 'ko': '아빠가 진흙을 팔 수 있어요.'},
    {'id': 'e2-14', 'text': 'The bug is on the big rug.', 'answer': 'rug', 'blankIdx': 6,
     'choices': ['rag', 'rug'], 'ko': '벌레가 큰 양탄자 위에 있어요.'},
    {'id': 'e2-15', 'text': 'The pup can hug the mug.', 'answer': 'hug', 'blankIdx': 3,
     'choices': ['hug', 'mug'], 'ko': '강아지가 머그컵을 안을 수 있어요.'},
    {'id': 'e2-16', 'text': 'The kid hid in the box.', 'answer': 'hid', 'blankIdx': 2,
     'choices': ['hid', 'rid'], 'ko': '아이가 상자 안에 숨었어요.'},
]

# ---------------------------------------------------------------------------
# E3 신규 50 — 이중자음(sh·ch·th·ck·ng·wh) + 첫·끝 블렌드
# ---------------------------------------------------------------------------
E3_NEW = {
    # sh (6)
    'shed': {'ko': '오두막 창고', 'ipa': '/ʃed/', 'pattern': 'sh'},
    'shot': {'ko': '슛', 'ipa': '/ʃɑt/', 'pattern': 'sh'},
    'shut': {'ko': '닫다', 'ipa': '/ʃʌt/', 'pattern': 'sh'},
    'cash': {'ko': '현금', 'ipa': '/kæʃ/', 'pattern': 'sh'},
    'rush': {'ko': '서두르다', 'ipa': '/rʌʃ/', 'pattern': 'sh'},
    'hush': {'ko': '조용히 하다', 'ipa': '/hʌʃ/', 'pattern': 'sh'},
    # ch (6)
    'chat': {'ko': '수다 떨다', 'ipa': '/tʃæt/', 'pattern': 'ch'},
    'much': {'ko': '많은', 'ipa': '/mʌtʃ/', 'pattern': 'ch'},
    'such': {'ko': '그런', 'ipa': '/sʌtʃ/', 'pattern': 'ch'},
    'rich': {'ko': '부유한', 'ipa': '/rɪtʃ/', 'pattern': 'ch'},
    'catch': {'ko': '잡다', 'ipa': '/kætʃ/', 'pattern': 'ch'},
    'match': {'ko': '시합', 'ipa': '/mætʃ/', 'pattern': 'ch'},
    # th (4)
    'than': {'ko': '~보다', 'ipa': '/ðæn/', 'pattern': 'th'},
    'that': {'ko': '저것', 'ipa': '/ðæt/', 'pattern': 'th'},
    'them': {'ko': '그들을', 'ipa': '/ðem/', 'pattern': 'th'},
    'thing': {'ko': '물건', 'ipa': '/θɪŋ/', 'pattern': 'th'},
    # ck (4)
    'kick': {'ko': '차다', 'ipa': '/kɪk/', 'pattern': 'ck'},
    'neck': {'ko': '목', 'ipa': '/nek/', 'pattern': 'ck'},
    'deck': {'ko': '갑판', 'ipa': '/dek/', 'pattern': 'ck'},
    'luck': {'ko': '운', 'ipa': '/lʌk/', 'pattern': 'ck'},
    # ng (2)
    'bang': {'ko': '쾅', 'ipa': '/bæŋ/', 'pattern': 'ng'},
    'fang': {'ko': '송곳니', 'ipa': '/fæŋ/', 'pattern': 'ng'},
    # wh (1)
    'whack': {'ko': '세게 치다', 'ipa': '/wæk/', 'pattern': 'wh'},
    # bl (2)
    'black': {'ko': '검은', 'ipa': '/blæk/', 'pattern': 'bl'},
    'block': {'ko': '블록', 'ipa': '/blɑk/', 'pattern': 'bl'},
    # br (1)
    'brick': {'ko': '벽돌', 'ipa': '/brɪk/', 'pattern': 'br'},
    # cl (2)
    'clap': {'ko': '박수 치다', 'ipa': '/klæp/', 'pattern': 'cl'},
    'clip': {'ko': '클립', 'ipa': '/klɪp/', 'pattern': 'cl'},
    # cr (1)
    'crib': {'ko': '아기 침대', 'ipa': '/krɪb/', 'pattern': 'cr'},
    # dr (2)
    'drop': {'ko': '떨어뜨리다', 'ipa': '/drɑp/', 'pattern': 'dr'},
    'drip': {'ko': '뚝뚝 떨어지다', 'ipa': '/drɪp/', 'pattern': 'dr'},
    # fl (2)
    'flat': {'ko': '평평한', 'ipa': '/flæt/', 'pattern': 'fl'},
    'flip': {'ko': '뒤집다', 'ipa': '/flɪp/', 'pattern': 'fl'},
    # fr (1)
    'fresh': {'ko': '신선한', 'ipa': '/freʃ/', 'pattern': 'fr'},
    # gr (2)
    'grin': {'ko': '활짝 웃다', 'ipa': '/grɪn/', 'pattern': 'gr'},
    'grip': {'ko': '꽉 잡다', 'ipa': '/grɪp/', 'pattern': 'gr'},
    # sk (1)
    'skip': {'ko': '건너뛰다', 'ipa': '/skɪp/', 'pattern': 'sk'},
    # sl (2)
    'slip': {'ko': '미끄러지다', 'ipa': '/slɪp/', 'pattern': 'sl'},
    'sled': {'ko': '썰매', 'ipa': '/sled/', 'pattern': 'sl'},
    # sn (1)
    'snap': {'ko': '찰칵', 'ipa': '/snæp/', 'pattern': 'sn'},
    # sp (1)
    'spin': {'ko': '빙글빙글 돌다', 'ipa': '/spɪn/', 'pattern': 'sp'},
    # st (1)
    'step': {'ko': '한 걸음', 'ipa': '/step/', 'pattern': 'st'},
    # tr (1)
    'trip': {'ko': '여행', 'ipa': '/trɪp/', 'pattern': 'tr'},
    # nd (2)
    'sand': {'ko': '모래', 'ipa': '/sænd/', 'pattern': 'nd'},
    'send': {'ko': '보내다', 'ipa': '/send/', 'pattern': 'nd'},
    # nt (1)
    'sent': {'ko': '보냈다', 'ipa': '/sent/', 'pattern': 'nt'},
    # mp (1)
    'bump': {'ko': '부딪히다', 'ipa': '/bʌmp/', 'pattern': 'mp'},
    # lk (1)
    'silk': {'ko': '비단', 'ipa': '/sɪlk/', 'pattern': 'lk'},
    # ft (1)
    'lift': {'ko': '들어 올리다', 'ipa': '/lɪft/', 'pattern': 'ft'},
    # nk (1)
    'pink': {'ko': '분홍색', 'ipa': '/pɪŋk/', 'pattern': 'nk'},
}

E3_PAIRS = [
    ('shed', 'sled', 'minimal'), ('shot', 'shop', 'minimal'), ('shot', 'shut', 'minimal'),
    ('cash', 'wash', 'minimal'), ('rush', 'hush', 'minimal'),
    ('chat', 'that', 'minimal'), ('much', 'such', 'minimal'), ('rich', 'dish', 'contrast'),
    ('catch', 'match', 'minimal'),
    ('than', 'that', 'minimal'), ('than', 'them', 'contrast'), ('thing', 'thick', 'contrast'),
    ('kick', 'pick', 'minimal'), ('neck', 'deck', 'minimal'), ('deck', 'duck', 'minimal'),
    ('luck', 'lock', 'minimal'), ('luck', 'duck', 'minimal'),
    ('bang', 'fang', 'minimal'), ('bang', 'hang', 'minimal'),
    ('whack', 'black', 'contrast'),
    ('black', 'block', 'minimal'), ('brick', 'thick', 'contrast'),
    ('clap', 'clip', 'minimal'), ('crib', 'crab', 'minimal'),
    ('drop', 'drip', 'minimal'),
    ('flat', 'flag', 'minimal'), ('flip', 'slip', 'minimal'), ('fresh', 'brush', 'contrast'),
    ('grin', 'grip', 'minimal'), ('grip', 'drip', 'minimal'),
    ('skip', 'ship', 'minimal'), ('snap', 'spin', 'contrast'),
    ('step', 'stop', 'minimal'), ('trip', 'drip', 'minimal'),
    ('sand', 'hand', 'minimal'), ('sand', 'send', 'minimal'), ('send', 'sent', 'minimal'),
    ('sent', 'tent', 'minimal'), ('bump', 'jump', 'minimal'),
    ('silk', 'milk', 'minimal'), ('lift', 'gift', 'minimal'), ('pink', 'pick', 'minimal'),
]
E3_CONTRAST_RULES = {
    ('rich', 'dish'): 'rich의 ch는 /tʃ/(취), dish의 sh는 /ʃ/(쉬) — 끝소리가 달라요.',
    ('than', 'them'): '둘 다 th /ð/(드)로 부드럽게 시작해요. than의 a는 /æ/(애), them의 e는 /e/(에)예요.',
    ('thing', 'thick'): '둘 다 th /θ/(쓰)로 시작해요. thing은 끝에 ng /ŋ/(응), thick은 끝에 ck /k/(크)예요.',
    ('whack', 'black'): 'whack은 wh /w/(우)로 시작하고, black은 bl /bl/(블르)로 시작해요 — 가운데 a는 둘 다 /æ/(애), 끝은 ck /k/(크)예요.',
    ('brick', 'thick'): 'brick은 br /br/(브르), thick은 th /θ/(쓰)로 시작해요 — 뒤의 ick은 둘 다 같아요.',
    ('fresh', 'brush'): 'fresh의 e는 /e/(에), brush의 u는 /ʌ/(어) — 둘 다 끝은 sh /ʃ/(쉬)예요.',
    ('snap', 'spin'): 'snap의 a는 /æ/(애), spin의 i는 /ɪ/(이) — snap은 n이, spin은 p가 가운데에 있어요.',
}

# E3 신규 문장 6 (e3-11~e3-16)
E3_SENTENCES = [
    {'id': 'e3-11', 'text': 'The red sled is in the shed.', 'answer': 'shed', 'blankIdx': 6,
     'choices': ['shed', 'sled'], 'ko': '빨간 썰매가 오두막 창고 안에 있어요.'},
    {'id': 'e3-12', 'text': 'The pink pig can sit on the rug.', 'answer': 'pink', 'blankIdx': 1,
     'choices': ['pink', 'pick'], 'ko': '분홍 돼지가 양탄자 위에 앉을 수 있어요.'},
    {'id': 'e3-13', 'text': 'The kid can chat with the cat.', 'answer': 'chat', 'blankIdx': 3,
     'choices': ['chat', 'that'], 'ko': '아이가 고양이와 수다를 떨 수 있어요.'},
    {'id': 'e3-14', 'text': 'The frog can jump on the big bump.', 'answer': 'bump', 'blankIdx': 7,
     'choices': ['bump', 'jump'], 'ko': '개구리가 큰 돌기 위로 뛰어오를 수 있어요.'},
    {'id': 'e3-15', 'text': 'The sand is on the hand.', 'answer': 'sand', 'blankIdx': 1,
     'choices': ['sand', 'send'], 'ko': '손 위에 모래가 있어요.'},
    {'id': 'e3-16', 'text': 'The milk is on the rug.', 'answer': 'milk', 'blankIdx': 1,
     'choices': ['milk', 'silk'], 'ko': '양탄자 위에 우유가 있어요.'},
]

# ---------------------------------------------------------------------------
# E4 신규 40 — 매직 E (VCe) 4~5글자
# ---------------------------------------------------------------------------
E4_NEW = {
    # a_e (12)
    'came': {'ko': '왔다', 'ipa': '/keɪm/'},
    'same': {'ko': '같은', 'ipa': '/seɪm/'},
    'fame': {'ko': '명성', 'ipa': '/feɪm/'},
    'tame': {'ko': '길든', 'ipa': '/teɪm/'},
    'date': {'ko': '날짜', 'ipa': '/deɪt/'},
    'hate': {'ko': '미워하다', 'ipa': '/heɪt/'},
    'mate': {'ko': '친구', 'ipa': '/meɪt/'},
    'gave': {'ko': '주었다', 'ipa': '/geɪv/'},
    'cave': {'ko': '동굴', 'ipa': '/keɪv/'},
    'case': {'ko': '상자', 'ipa': '/keɪs/'},
    'vase': {'ko': '꽃병', 'ipa': '/veɪs/'},
    'maze': {'ko': '미로', 'ipa': '/meɪz/'},
    # i_e (12)
    'dive': {'ko': '잠수하다', 'ipa': '/daɪv/'},
    'hive': {'ko': '벌집', 'ipa': '/haɪv/'},
    'mine': {'ko': '내 것', 'ipa': '/maɪn/'},
    'ripe': {'ko': '익은', 'ipa': '/raɪp/'},
    'pipe': {'ko': '파이프', 'ipa': '/paɪp/'},
    'wipe': {'ko': '닦다', 'ipa': '/waɪp/'},
    'pile': {'ko': '더미', 'ipa': '/paɪl/'},
    'mile': {'ko': '마일', 'ipa': '/maɪl/'},
    'mice': {'ko': '쥐들', 'ipa': '/maɪs/'},
    'nice': {'ko': '착한', 'ipa': '/naɪs/'},
    'white': {'ko': '하얀', 'ipa': '/waɪt/'},
    'while': {'ko': '~하는 동안', 'ipa': '/waɪl/'},
    # o_e (9)
    'joke': {'ko': '농담', 'ipa': '/dʒoʊk/'},
    'woke': {'ko': '깼다', 'ipa': '/woʊk/'},
    'poke': {'ko': '찌르다', 'ipa': '/poʊk/'},
    'stone': {'ko': '돌', 'ipa': '/stoʊn/'},
    'stove': {'ko': '난로', 'ipa': '/stoʊv/'},
    'smoke': {'ko': '연기', 'ipa': '/smoʊk/'},
    'spoke': {'ko': '말했다', 'ipa': '/spoʊk/'},
    'those': {'ko': '저것들', 'ipa': '/ðoʊz/'},
    'chose': {'ko': '골랐다', 'ipa': '/tʃoʊz/'},
    # u_e (6)
    'June': {'ko': '유월', 'ipa': '/dʒuːn/'},
    'dune': {'ko': '모래언덕', 'ipa': '/duːn/'},
    'fume': {'ko': '자욱한 연기', 'ipa': '/fjuːm/'},
    'rule': {'ko': '규칙', 'ipa': '/ruːl/'},
    'rude': {'ko': '무례한', 'ipa': '/ruːd/'},
    'fuse': {'ko': '퓨즈', 'ipa': '/fjuːz/'},
    # e_e (1)
    'theme': {'ko': '주제', 'ipa': '/θiːm/'},
}

E4_PAIRS = [
    ('came', 'same', 'minimal'), ('same', 'fame', 'minimal'), ('fame', 'tame', 'minimal'),
    ('date', 'hate', 'minimal'), ('hate', 'mate', 'minimal'), ('gave', 'cave', 'minimal'),
    ('cave', 'wave', 'minimal'), ('case', 'vase', 'minimal'), ('maze', 'made', 'minimal'),
    ('dive', 'hive', 'minimal'), ('mine', 'nine', 'minimal'), ('ripe', 'pipe', 'minimal'),
    ('ripe', 'wipe', 'minimal'), ('pile', 'mile', 'minimal'), ('mice', 'nice', 'minimal'),
    ('white', 'while', 'minimal'),
    ('joke', 'woke', 'minimal'), ('joke', 'poke', 'minimal'), ('stone', 'stove', 'minimal'),
    ('smoke', 'spoke', 'minimal'), ('those', 'chose', 'contrast'),
    ('June', 'dune', 'minimal'), ('fume', 'fuse', 'minimal'), ('rule', 'rude', 'minimal'),
    ('theme', 'these', 'minimal'),
]
E4_CONTRAST_RULES = {
    ('those', 'chose'): 'those는 th /ð/(드)로 부드럽게 시작하고, chose는 ch /tʃ/(취)로 시작해요 — 둘 다 o_e /oʊ/(오우)예요.',
}

# E4 신규 문장 6 (e4-11~e4-16)
E4_SENTENCES = [
    {'id': 'e4-11', 'text': 'The cat is in the cave.', 'answer': 'cave', 'blankIdx': 5,
     'choices': ['cave', 'gave'], 'ko': '고양이가 동굴 안에 있어요.'},
    {'id': 'e4-12', 'text': 'I came to the game.', 'answer': 'came', 'blankIdx': 1,
     'choices': ['came', 'same'], 'ko': '나는 경기에 왔어요.'},
    {'id': 'e4-13', 'text': 'The mice like the nice cake.', 'answer': 'mice', 'blankIdx': 1,
     'choices': ['mice', 'nice'], 'ko': '쥐들이 착한 케이크를 좋아해요.'},
    {'id': 'e4-14', 'text': 'The white cat can hide.', 'answer': 'white', 'blankIdx': 1,
     'choices': ['white', 'while'], 'ko': '하얀 고양이가 숨을 수 있어요.'},
    {'id': 'e4-15', 'text': 'The stone is hot.', 'answer': 'stone', 'blankIdx': 1,
     'choices': ['stone', 'stove'], 'ko': '돌이 뜨거워요.'},
    {'id': 'e4-16', 'text': 'The dune is hot.', 'answer': 'dune', 'blankIdx': 1,
     'choices': ['June', 'dune'], 'ko': '모래언덕이 뜨거워요.'},
]

# ---------------------------------------------------------------------------
# E5 신규 40 — R-조절 모음 (ar·or·ore·er·ir·ur)
# ---------------------------------------------------------------------------
E5_NEW = {
    # ar (9)
    'bar': {'ko': '막대', 'ipa': '/bɑr/', 'pattern': 'ar'},
    'scar': {'ko': '흉터', 'ipa': '/skɑr/', 'pattern': 'ar'},
    'smart': {'ko': '똑똑한', 'ipa': '/smɑrt/', 'pattern': 'ar'},
    'start': {'ko': '시작', 'ipa': '/stɑrt/', 'pattern': 'ar'},
    'chart': {'ko': '도표', 'ipa': '/tʃɑrt/', 'pattern': 'ar'},
    'dart': {'ko': '다트', 'ipa': '/dɑrt/', 'pattern': 'ar'},
    'harm': {'ko': '해침', 'ipa': '/hɑrm/', 'pattern': 'ar'},
    'march': {'ko': '행진', 'ipa': '/mɑrtʃ/', 'pattern': 'ar'},
    'lark': {'ko': '종달새', 'ipa': '/lɑrk/', 'pattern': 'ar'},
    # or (7)
    'cork': {'ko': '코르크', 'ipa': '/kɔrk/', 'pattern': 'or'},
    'stork': {'ko': '황새', 'ipa': '/stɔrk/', 'pattern': 'or'},
    'pork': {'ko': '돼지고기', 'ipa': '/pɔrk/', 'pattern': 'or'},
    'fort': {'ko': '요새', 'ipa': '/fɔrt/', 'pattern': 'or'},
    'torn': {'ko': '찢어진', 'ipa': '/tɔrn/', 'pattern': 'or'},
    'north': {'ko': '북쪽', 'ipa': '/nɔrθ/', 'pattern': 'or'},
    'porch': {'ko': '현관', 'ipa': '/pɔrtʃ/', 'pattern': 'or'},
    # ore (6)
    'sore': {'ko': '아픈', 'ipa': '/sɔr/', 'pattern': 'ore'},
    'core': {'ko': '중심', 'ipa': '/kɔr/', 'pattern': 'ore'},
    'bore': {'ko': '지루하게 하다', 'ipa': '/bɔr/', 'pattern': 'ore'},
    'chore': {'ko': '집안일', 'ipa': '/tʃɔr/', 'pattern': 'ore'},
    'snore': {'ko': '코골이', 'ipa': '/snɔr/', 'pattern': 'ore'},
    'wore': {'ko': '입었다', 'ipa': '/wɔr/', 'pattern': 'ore'},
    # er (4)
    'clerk': {'ko': '점원', 'ipa': '/klɜrk/', 'pattern': 'er'},
    'stern': {'ko': '엄격한', 'ipa': '/stɜrn/', 'pattern': 'er'},
    'herb': {'ko': '허브', 'ipa': '/hɜrb/', 'pattern': 'er'},
    'perch': {'ko': '횃대', 'ipa': '/pɜrtʃ/', 'pattern': 'er'},
    # ir (8)
    'fir': {'ko': '전나무', 'ipa': '/fɜr/', 'pattern': 'ir'},
    'sir': {'ko': '선생님', 'ipa': '/sɜr/', 'pattern': 'ir'},
    'chirp': {'ko': '짹짹', 'ipa': '/tʃɜrp/', 'pattern': 'ir'},
    'third': {'ko': '셋째', 'ipa': '/θɜrd/', 'pattern': 'ir'},
    'twirl': {'ko': '빙글빙글 돌다', 'ipa': '/twɜrl/', 'pattern': 'ir'},
    'swirl': {'ko': '소용돌이', 'ipa': '/swɜrl/', 'pattern': 'ir'},
    'birth': {'ko': '탄생', 'ipa': '/bɜrθ/', 'pattern': 'ir'},
    'firm': {'ko': '회사', 'ipa': '/fɜrm/', 'pattern': 'ir'},
    # ur (6)
    'burp': {'ko': '트림', 'ipa': '/bɜrp/', 'pattern': 'ur'},
    'turf': {'ko': '잔디', 'ipa': '/tɜrf/', 'pattern': 'ur'},
    'hurl': {'ko': '내던지다', 'ipa': '/hɜrl/', 'pattern': 'ur'},
    'curb': {'ko': '연석', 'ipa': '/kɜrb/', 'pattern': 'ur'},
    'lurk': {'ko': '숨다', 'ipa': '/lɜrk/', 'pattern': 'ur'},
    'church': {'ko': '교회', 'ipa': '/tʃɜrtʃ/', 'pattern': 'ur'},
}

E5_PAIRS = [
    ('bar', 'car', 'minimal'), ('scar', 'car', 'contrast'), ('smart', 'start', 'minimal'),
    ('chart', 'short', 'contrast'), ('dart', 'part', 'minimal'), ('harm', 'farm', 'minimal'),
    ('march', 'torch', 'contrast'), ('lark', 'park', 'minimal'), ('lark', 'lurk', 'minimal'),
    ('cork', 'fork', 'minimal'), ('stork', 'storm', 'minimal'), ('pork', 'fork', 'minimal'),
    ('pork', 'park', 'minimal'), ('fort', 'port', 'minimal'), ('torn', 'horn', 'minimal'),
    ('north', 'torch', 'contrast'), ('porch', 'torch', 'minimal'),
    ('sore', 'more', 'minimal'), ('core', 'sore', 'minimal'), ('bore', 'wore', 'minimal'),
    ('chore', 'shore', 'contrast'), ('snore', 'store', 'minimal'),
    ('clerk', 'perch', 'contrast'), ('stern', 'storm', 'contrast'), ('herb', 'verb', 'minimal'),
    ('perch', 'porch', 'minimal'),
    ('fir', 'fur', 'minimal'), ('fir', 'sir', 'minimal'), ('chirp', 'shirt', 'contrast'),
    ('third', 'chirp', 'contrast'), ('twirl', 'swirl', 'minimal'), ('birth', 'first', 'contrast'),
    ('firm', 'form', 'minimal'),
    ('burp', 'burn', 'minimal'), ('turf', 'turn', 'minimal'), ('hurl', 'hurt', 'minimal'),
    ('curb', 'curl', 'minimal'), ('church', 'torch', 'contrast'),
]
E5_CONTRAST_RULES = {
    ('scar', 'car'): 'scar는 s /s/(스)로 시작하는 4글자, car는 c /k/(크)로 시작하는 3글자 — 둘 다 ar /ɑr/(아르)예요.',
    ('chart', 'short'): 'chart의 ar은 /ɑr/(아르), short의 or은 /ɔr/(오르) — 가운데 소리가 달라요.',
    ('march', 'torch'): 'march의 ar은 /ɑr/(아르), torch의 or은 /ɔr/(오르) — 가운데 소리가 달라요.',
    ('north', 'torch'): 'north와 torch는 둘 다 or /ɔr/(오르)예요. north는 th /θ/(쓰)로 끝나고, torch는 ch /tʃ/(취)로 끝나요.',
    ('chore', 'shore'): 'chore의 ch는 /tʃ/(취), shore의 sh는 /ʃ/(쉬) — 나머지 ore는 둘 다 /ɔr/(오르)예요.',
    ('clerk', 'perch'): 'clerk와 perch는 둘 다 er /ɜr/(어르)예요. clerk은 cl /kl/(클르)로, perch는 p /p/(프)로 시작해요.',
    ('stern', 'storm'): 'stern의 er은 /ɜr/(어르), storm의 or은 /ɔr/(오르) — 가운데 소리가 달라요.',
    ('chirp', 'shirt'): 'chirp와 shirt는 둘 다 ir /ɜr/(어르)예요. chirp은 ch /tʃ/(취)로 시작하고, shirt는 sh /ʃ/(쉬)로 시작해요.',
    ('third', 'chirp'): 'third와 chirp는 둘 다 ir /ɜr/(어르)예요. third는 th /θ/(쓰)로 시작하고, chirp은 ch /tʃ/(취)로 시작해요.',
    ('birth', 'first'): 'birth와 first는 둘 다 ir /ɜr/(어르)예요. birth는 th /θ/(쓰)로 끝나고, first는 st /st/(스트)로 끝나요.',
    ('church', 'torch'): 'church의 ur은 /ɜr/(어르), torch의 or은 /ɔr/(오르) — church는 ch /tʃ/(취)로 시작하고 끝나요.',
}

# E5 신규 문장 6 (e5-11~e5-16)
E5_SENTENCES = [
    {'id': 'e5-11', 'text': 'The stork is on the porch.', 'answer': 'porch', 'blankIdx': 5,
     'choices': ['porch', 'torch'], 'ko': '황새가 현관 위에 있어요.'},
    {'id': 'e5-12', 'text': 'The smart pup can start the game.', 'answer': 'start', 'blankIdx': 4,
     'choices': ['start', 'smart'], 'ko': '똑똑한 강아지가 경기를 시작할 수 있어요.'},
    {'id': 'e5-13', 'text': 'The bird is on the perch.', 'answer': 'perch', 'blankIdx': 5,
     'choices': ['perch', 'porch'], 'ko': '새가 횃대 위에 있어요.'},
    {'id': 'e5-14', 'text': 'Her herb is in a pot.', 'answer': 'herb', 'blankIdx': 1,
     'choices': ['herb', 'verb'], 'ko': '그녀의 허브가 화분 안에 있어요.'},
    {'id': 'e5-15', 'text': 'The girl can twirl on the rug.', 'answer': 'twirl', 'blankIdx': 3,
     'choices': ['twirl', 'swirl'], 'ko': '여자아이가 양탄자 위에서 빙글빙글 돌 수 있어요.'},
    {'id': 'e5-16', 'text': 'The church is big.', 'answer': 'church', 'blankIdx': 1,
     'choices': ['church', 'torch'], 'ko': '교회가 커요.'},
]

# ---------------------------------------------------------------------------
# E6 신규 51 — 모음팀·이중모음·묵음
# ---------------------------------------------------------------------------
E6_NEW = {
    # ee (5)
    'seed': {'ko': '씨앗', 'ipa': '/siːd/', 'pattern': 'ee'},
    'need': {'ko': '필요', 'ipa': '/niːd/', 'pattern': 'ee'},
    'keep': {'ko': '지키다', 'ipa': '/kiːp/', 'pattern': 'ee'},
    'deep': {'ko': '깊은', 'ipa': '/diːp/', 'pattern': 'ee'},
    'sweep': {'ko': '쓸다', 'ipa': '/swiːp/', 'pattern': 'ee'},
    # ea (5)
    'meat': {'ko': '고기', 'ipa': '/miːt/', 'pattern': 'ea'},
    'team': {'ko': '팀', 'ipa': '/tiːm/', 'pattern': 'ea'},
    'dream': {'ko': '꿈', 'ipa': '/driːm/', 'pattern': 'ea'},
    'cream': {'ko': '크림', 'ipa': '/kriːm/', 'pattern': 'ea'},
    'heat': {'ko': '열기', 'ipa': '/hiːt/', 'pattern': 'ea'},
    # ai (5)
    'main': {'ko': '주요한', 'ipa': '/meɪn/', 'pattern': 'ai'},
    'pain': {'ko': '아픔', 'ipa': '/peɪn/', 'pattern': 'ai'},
    'brain': {'ko': '뇌', 'ipa': '/breɪn/', 'pattern': 'ai'},
    'chain': {'ko': '사슬', 'ipa': '/tʃeɪn/', 'pattern': 'ai'},
    'sail': {'ko': '돛', 'ipa': '/seɪl/', 'pattern': 'ai'},
    # ay (3)
    'may': {'ko': '~할 수 있다', 'ipa': '/meɪ/', 'pattern': 'ay'},
    'hay': {'ko': '건초', 'ipa': '/heɪ/', 'pattern': 'ay'},
    'stay': {'ko': '머물다', 'ipa': '/steɪ/', 'pattern': 'ay'},
    # oa (3)
    'toad': {'ko': '두꺼비', 'ipa': '/toʊd/', 'pattern': 'oa'},
    'toast': {'ko': '토스트', 'ipa': '/toʊst/', 'pattern': 'oa'},
    'roast': {'ko': '굽다', 'ipa': '/roʊst/', 'pattern': 'oa'},
    # ow (/oʊ/, 3)
    'grow': {'ko': '자라다', 'ipa': '/groʊ/', 'pattern': 'ow', 'pkey': 'ow_o'},
    'crow': {'ko': '까마귀', 'ipa': '/kroʊ/', 'pattern': 'ow', 'pkey': 'ow_o'},
    'blow': {'ko': '불다', 'ipa': '/bloʊ/', 'pattern': 'ow', 'pkey': 'ow_o'},
    # ow (/aʊ/, 3)
    'town': {'ko': '마을', 'ipa': '/taʊn/', 'pattern': 'ow', 'pkey': 'ow_a'},
    'brown': {'ko': '갈색', 'ipa': '/braʊn/', 'pattern': 'ow', 'pkey': 'ow_a'},
    'crown': {'ko': '왕관', 'ipa': '/kraʊn/', 'pattern': 'ow', 'pkey': 'ow_a'},
    # oo (/uː/, 3)
    'soon': {'ko': '곧', 'ipa': '/suːn/', 'pattern': 'oo', 'pkey': 'oo_l'},
    'pool': {'ko': '수영장', 'ipa': '/puːl/', 'pattern': 'oo', 'pkey': 'oo_l'},
    'tool': {'ko': '도구', 'ipa': '/tuːl/', 'pattern': 'oo', 'pkey': 'oo_l'},
    # oo (/ʊ/, 2)
    'cook': {'ko': '요리사', 'ipa': '/kʊk/', 'pattern': 'oo', 'pkey': 'oo_s'},
    'wood': {'ko': '나무', 'ipa': '/wʊd/', 'pattern': 'oo', 'pkey': 'oo_s'},
    # ou (4)
    'mouth': {'ko': '입', 'ipa': '/maʊθ/', 'pattern': 'ou'},
    'shout': {'ko': '외치다', 'ipa': '/ʃaʊt/', 'pattern': 'ou'},
    'round': {'ko': '둥근', 'ipa': '/raʊnd/', 'pattern': 'ou'},
    'sound': {'ko': '소리', 'ipa': '/saʊnd/', 'pattern': 'ou'},
    # oi (1)
    'join': {'ko': '합류하다', 'ipa': '/dʒɔɪn/', 'pattern': 'oi'},
    # au (1)
    'fault': {'ko': '잘못', 'ipa': '/fɔːlt/', 'pattern': 'au'},
    # aw (2)
    'jaw': {'ko': '턱', 'ipa': '/dʒɔː/', 'pattern': 'aw'},
    'law': {'ko': '법', 'ipa': '/lɔː/', 'pattern': 'aw'},
    # ew (2)
    'flew': {'ko': '날았다', 'ipa': '/fluː/', 'pattern': 'ew'},
    'blew': {'ko': '불었다', 'ipa': '/bluː/', 'pattern': 'ew'},
    # ue (1)
    'clue': {'ko': '단서', 'ipa': '/kluː/', 'pattern': 'ue'},
    # igh (4)
    'sight': {'ko': '시야', 'ipa': '/saɪt/', 'pattern': 'igh'},
    'might': {'ko': '~할지도 모른다', 'ipa': '/maɪt/', 'pattern': 'igh'},
    'fight': {'ko': '싸우다', 'ipa': '/faɪt/', 'pattern': 'igh'},
    'bright': {'ko': '밝은', 'ipa': '/braɪt/', 'pattern': 'igh'},
    # kn (2)
    'know': {'ko': '알다', 'ipa': '/noʊ/', 'pattern': 'kn'},
    'knock': {'ko': '노크하다', 'ipa': '/nɑk/', 'pattern': 'kn'},
    # wr (1)
    'wrist': {'ko': '손목', 'ipa': '/rɪst/', 'pattern': 'wr'},
    # mb (1)
    'climb': {'ko': '오르다', 'ipa': '/klaɪm/', 'pattern': 'mb'},
}

E6_PAIRS = [
    ('seed', 'need', 'minimal'), ('keep', 'deep', 'minimal'), ('sweep', 'sleep', 'minimal'),
    ('meat', 'heat', 'minimal'), ('meat', 'seat', 'minimal'), ('meat', 'team', 'contrast'),
    ('dream', 'cream', 'minimal'),
    ('main', 'rain', 'minimal'), ('main', 'pain', 'minimal'), ('brain', 'train', 'minimal'),
    ('chain', 'train', 'contrast'), ('sail', 'tail', 'minimal'),
    ('may', 'day', 'minimal'), ('hay', 'may', 'minimal'), ('stay', 'play', 'contrast'),
    ('toad', 'road', 'minimal'), ('toast', 'roast', 'minimal'),
    ('grow', 'crow', 'minimal'), ('blow', 'slow', 'minimal'),
    ('town', 'down', 'minimal'), ('brown', 'crown', 'minimal'),
    ('soon', 'moon', 'minimal'), ('pool', 'tool', 'minimal'),
    ('cook', 'book', 'minimal'), ('wood', 'food', 'minimal'),
    ('mouth', 'mouse', 'contrast'), ('shout', 'cloud', 'contrast'), ('round', 'sound', 'minimal'),
    ('join', 'coin', 'minimal'),
    ('fault', 'sauce', 'contrast'),
    ('jaw', 'paw', 'minimal'), ('law', 'saw', 'minimal'),
    ('flew', 'blew', 'minimal'),
    ('clue', 'blue', 'minimal'),
    ('sight', 'night', 'minimal'), ('might', 'sight', 'minimal'), ('fight', 'light', 'minimal'),
    ('bright', 'fight', 'contrast'),
    ('know', 'knee', 'contrast'), ('knock', 'knee', 'contrast'),
    ('wrist', 'write', 'contrast'), ('climb', 'thumb', 'contrast'),
]
E6_CONTRAST_RULES = {
    ('meat', 'team'): 'meat와 team은 둘 다 ea /iː/(이이)예요 — meat는 m /m/(므)로 시작하고, team은 t /t/(트)로 시작해요.',
    ('chain', 'train'): 'chain은 ch /tʃ/(취)로 시작하고, train은 tr /tr/(트르)로 시작해요 — 둘 다 ai /eɪ/(에이)예요.',
    ('stay', 'play'): 'stay는 st /st/(스트)로 시작하고, play는 p /p/(프)로 시작해요 — 둘 다 ay /eɪ/(에이)예요.',
    ('mouth', 'mouse'): 'mouth는 끝에 th /θ/(쓰), mouse는 끝에 se /s/(스) — 둘 다 ou /aʊ/(아우)예요.',
    ('shout', 'cloud'): 'shout은 sh /ʃ/(쉬)로 시작하고, cloud는 cl /kl/(클르)로 시작해요 — 둘 다 ou /aʊ/(아우)예요.',
    ('fault', 'sauce'): 'fault는 끝에 lt /lt/(를트), sauce는 끝에 ce /s/(스) — 둘 다 au /ɔː/(어)예요.',
    ('bright', 'fight'): 'bright는 br /br/(브르)로 시작하는 6글자, fight는 f /f/(프)로 시작하는 5글자 — 둘 다 igh /aɪ/(아이)예요.',
    ('know', 'knee'): 'know의 k는 소리가 없어요 — know의 ow는 /oʊ/(오우), knee의 ee는 /iː/(이이)예요.',
    ('knock', 'knee'): 'knock의 k는 소리가 없어요 — knock의 o는 /ɑ/(아), knee의 ee는 /iː/(이이)예요.',
    ('wrist', 'write'): 'wrist와 write는 둘 다 w가 소리가 없어요 — wrist의 i는 /ɪ/(이), write의 i_e는 /aɪ/(아이)예요.',
    ('climb', 'thumb'): 'climb와 thumb는 둘 다 b가 소리가 없어요 — climb의 i는 /aɪ/(아이), thumb의 u는 /ʌ/(어)예요.',
}

# E6 신규 문장 6 (e6-11~e6-16)
E6_SENTENCES = [
    {'id': 'e6-11', 'text': 'The brown cow is in the town.', 'answer': 'town', 'blankIdx': 6,
     'choices': ['town', 'down'], 'ko': '갈색 소가 마을 안에 있어요.'},
    {'id': 'e6-12', 'text': 'The cook has a big book.', 'answer': 'cook', 'blankIdx': 1,
     'choices': ['cook', 'book'], 'ko': '요리사에게 큰 책이 있어요.'},
    {'id': 'e6-13', 'text': 'The crow can sit on the snow.', 'answer': 'crow', 'blankIdx': 1,
     'choices': ['crow', 'grow'], 'ko': '까마귀가 눈 위에 앉을 수 있어요.'},
    {'id': 'e6-14', 'text': 'The toast is hot.', 'answer': 'toast', 'blankIdx': 1,
     'choices': ['toast', 'roast'], 'ko': '토스트가 뜨거워요.'},
    {'id': 'e6-15', 'text': 'My seed can grow in the soil.', 'answer': 'seed', 'blankIdx': 1,
     'choices': ['seed', 'need'], 'ko': '내 씨앗이 흙에서 자랄 수 있어요.'},
    {'id': 'e6-16', 'text': 'The crown is on the king.', 'answer': 'crown', 'blankIdx': 1,
     'choices': ['crown', 'brown'], 'ko': '왕관이 왕 위에 있어요.'},
]

# ---------------------------------------------------------------------------
# 스테이지별 묶음
# ---------------------------------------------------------------------------
STAGES = {
    'E1': {'new': E1_NEW, 'pairs': E1_PAIRS, 'crules': {}, 'sentences': E1_SENTENCES,
           'title': 'E1 단모음 CVC 완성 (70단어)', 'target': 70},
    'E2': {'new': E2_NEW, 'pairs': E2_PAIRS, 'crules': E2_CONTRAST_RULES, 'sentences': E2_SENTENCES,
           'title': 'E2 단모음 u·e + 나머지 자음 (100단어)', 'target': 100},
    'E3': {'new': E3_NEW, 'pairs': E3_PAIRS, 'crules': E3_CONTRAST_RULES, 'sentences': E3_SENTENCES,
           'title': 'E3 이중자음·연속자음 (110단어)', 'target': 110},
    'E4': {'new': E4_NEW, 'pairs': E4_PAIRS, 'crules': E4_CONTRAST_RULES, 'sentences': E4_SENTENCES,
           'title': 'E4 매직 E · 장모음 (100단어)', 'target': 100},
    'E5': {'new': E5_NEW, 'pairs': E5_PAIRS, 'crules': E5_CONTRAST_RULES, 'sentences': E5_SENTENCES,
           'title': 'E5 R-조절 모음 (95단어)', 'target': 95},
    'E6': {'new': E6_NEW, 'pairs': E6_PAIRS, 'crules': E6_CONTRAST_RULES, 'sentences': E6_SENTENCES,
           'title': 'E6 모음팀·이중모음·묵음 (125단어)', 'target': 125},
}
NEW_TOTALS = {'E1': 40, 'E2': 40, 'E3': 50, 'E4': 40, 'E5': 40, 'E6': 51}
SENT_TOTALS = {'E1': 6, 'E2': 6, 'E3': 6, 'E4': 6, 'E5': 6, 'E6': 6}

# speech 배치 (10회): 스테이지별 신규 단어(+문장)를 30~46항목씩
BATCHES = {
    'E1': [('e1x1', 23), ('e1x2', 23)],        # 40단어 + 6문장 = 46 (23 + 23)
    'E2': [('e2x1', 23), ('e2x2', 23)],        # 40 + 6 = 46
    'E3': [('e3x1', 26), ('e3x2', 30)],        # 50 + 6 = 56
    'E4': [('e4x1', 46)],                       # 40 + 6 = 46
    'E5': [('e5x1', 46)],                       # 40 + 6 = 46
    'E6': [('e6x1', 28), ('e6x2', 29)],        # 51 + 6 = 57
}


def stage_items(stage):
    """(key, spoken_text) 목록 — 신규 단어 순서대로, 그다음 신규 문장."""
    st = STAGES[stage]
    items = [(w, w) for w in st['new'].keys()]
    items += [(s['id'], s['text']) for s in st['sentences']]
    return items


def batch_plan(stage):
    items = stage_items(stage)
    plan = []
    i = 0
    for name, n in BATCHES[stage]:
        plan.append((name, items[i:i + n]))
        i += n
    assert i == len(items), (stage, i, len(items))
    return plan


def load_current_audio():
    """현재 배포된 en-audio-e1..e6.js 를 JSON 으로 읽는다."""
    import json
    import os
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    app = os.path.join(root, 'mini-apps', 'clay-word-quiz')
    out = {}
    for st in ('e1', 'e2', 'e3', 'e4', 'e5', 'e6'):
        bak = os.path.join(root, 'mini-apps', 'clay-word-quiz-tools', 'backup_b4', 'en-audio-%s.js' % st)
        src = bak if os.path.exists(bak) else os.path.join(app, 'en-audio-%s.js' % st)
        s = open(src, encoding='utf-8').read()
        out[st.upper()] = json.loads(s[s.index('{'):s.rindex(';')])
    return out


def validate():
    """B-4 신규 콘텐츠 자체 검사 — 기존 배포 데이터와 합쳐 600단어 조건을 확인한다."""
    errs = []
    cur = load_current_audio()
    VOWELS = 'aeiou'
    # 1) 기존 데이터가 B-3 상태(339)인지 — 이미 B-4 로 빌드된 뒤라면 신규만 검사
    base_counts = {}
    for st in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        base_counts[st] = len(cur[st]['words'])

    # 2) 신규 단어 수
    for st in STAGES:
        nw = STAGES[st]['new']
        if len(nw) != NEW_TOTALS[st]:
            errs.append('%s new count %d != %d' % (st, len(nw), NEW_TOTALS[st]))
        if len(STAGES[st]['sentences']) != SENT_TOTALS[st]:
            errs.append('%s new sentence count %d' % (st, len(STAGES[st]['sentences'])))

    # 3) 단계별 단어 형식 · 탈코딩 범위
    for w, info in E1_NEW.items():
        if not re.fullmatch(r'[a-z]{3}', w):
            errs.append('E1 shape %s' % w)
        if w[1] not in 'aio' or w[1] not in VOWELS or w[0] in VOWELS or w[2] in VOWELS:
            errs.append('E1 not short a/i/o CVC %s' % w)
        if info.get('vowel') != w[1] or not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', info.get('ipa', '')):
            errs.append('E1 meta %s' % w)
    for w, info in E2_NEW.items():
        if not re.fullmatch(r'([a-z]{3}|qu[a-z]{2})', w):
            errs.append('E2 shape %s' % w)
        v = info.get('vowel')
        if v not in VOWELS or w.find(v) < 0 or not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', info.get('ipa', '')):
            errs.append('E2 meta %s' % w)
        # 단모음 CVC: 모음 글자 하나만 (short vowel), 끝 e 없음
        if sum(1 for ch in w if ch in VOWELS) != 1 or w.endswith('e'):
            errs.append('E2 not short-vowel CVC %s' % w)
    for w, info in E3_NEW.items():
        pat = info.get('pattern', '')
        if pat not in C2.DIGRAPH_GUIDE and pat not in C2.BLEND_GUIDE:
            errs.append('E3 pattern %s %s' % (w, pat))
        if pat not in w:
            errs.append('E3 pattern not in word %s %s' % (w, pat))
        if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', info.get('ipa', '')):
            errs.append('E3 meta %s' % w)
        if w.endswith('e') or sum(1 for ch in w if ch in VOWELS) != 1:
            errs.append('E3 not single short vowel %s' % w)
    for st in ('E4', 'E5', 'E6'):
        for w, info in STAGES[st]['new'].items():
            pat = info.get('pattern')
            if not pat and st == 'E4':
                vi0 = [i for i, ch in enumerate(w) if ch in VOWELS][0]
                pat = w[vi0] + '_e'
            if not str(info.get('ko', '')).strip() or not re.fullmatch(r'/[^/]+/', info.get('ipa', '')):
                errs.append('%s meta %s' % (st, w))
            if st == 'E4':
                if not (len(pat) == 3 and pat[1] == '_' and pat[0] in VOWELS and pat[2] == 'e'):
                    errs.append('E4 not magic %s' % w)
                if not w.endswith('e') or w.find(pat[0]) < 0:
                    errs.append('E4 magic shape %s' % w)
            else:
                if pat not in C3.R_GUIDE if st == 'E5' else False:
                    errs.append('E5 pattern %s %s' % (w, pat))
                if st == 'E5' and pat not in w:
                    errs.append('E5 pattern not in word %s %s' % (w, pat))
                if st == 'E6':
                    pkey = info.get('pkey', pat)
                    if pkey not in C3.TEAM_GUIDE:
                        errs.append('E6 pkey %s %s' % (w, pkey))
                    if pat not in w:
                        errs.append('E6 pattern not in word %s %s' % (w, pat))
    # 4) 중복 0 (신규끼리, 기존 main 과)
    existing_main = set()
    for st in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        existing_main |= set(cur[st]['words'])
    # 신규 단어가 이미 기존 main 에 있으면 오류 (단, 기존 extras 는 허용)
    for st in STAGES:
        dup = set(STAGES[st]['new']) & existing_main
        if dup:
            errs.append('%s new duplicates existing main: %s' % (st, sorted(dup)))
    # B-4 빌드 후 재검증용: 600 main 중복 확인은 빌더/테스트에서
    # 5) 쌍 구조
    for st in ('E2', 'E3', 'E4', 'E5', 'E6'):
        words = set(STAGES[st]['new'])
        allw = set(cur[st]['words']) | words | set(cur[st].get('extras', {}))
        seen = set()
        cov = set()
        for a, b, kind in STAGES[st]['pairs']:
            key = tuple(sorted((a, b)))
            if key in seen:
                errs.append('%s dup new pair %s/%s' % (st, a, b))
            seen.add(key)
            if a not in allw or b not in allw or a == b:
                errs.append('%s pair word %s/%s' % (st, a, b))
                continue
            cov.add(a); cov.add(b)
            if kind == 'minimal':
                if len(a) != len(b):
                    errs.append('%s minimal length %s/%s' % (st, a, b)); continue
                diffs = [i for i in range(len(a)) if a[i] != b[i]]
                if len(diffs) != 1:
                    errs.append('%s minimal diffs %s/%s' % (st, a, b))
            elif kind == 'contrast':
                rule = STAGES[st]['crules'].get((a, b)) or STAGES[st]['crules'].get((b, a))
                if not rule or a not in rule or b not in rule:
                    errs.append('%s contrast rule missing/bad %s/%s' % (st, a, b))
            else:
                errs.append('%s unknown kind %s' % (st, kind))
        miss = words - cov
        if miss:
            errs.append('%s new words uncovered: %s' % (st, sorted(miss)))
        # 기존 쌍과의 중복 금지
        old = {tuple(sorted((p['a'], p['b']))) for p in cur[st]['pairs']}
        dup_old = seen & old
        if dup_old:
            errs.append('%s new pairs duplicate old: %s' % (st, sorted(dup_old)))
    # E1 pairs
    e1_all = set(cur['E1']['words']) | set(E1_NEW) | set(cur['E1'].get('extras', {}))
    e1_old = {tuple(sorted((p['a'], p['b']))) for p in cur['E1']['pairs']}
    seen = set(); cov = set()
    for a, b in E1_PAIRS:
        key = tuple(sorted((a, b)))
        if key in seen:
            errs.append('E1 dup new pair %s/%s' % (a, b))
        if key in e1_old:
            errs.append('E1 new pair duplicates old %s/%s' % (a, b))
        seen.add(key)
        if a not in e1_all or b not in e1_all or a == b or len(a) != 3 or len(b) != 3:
            errs.append('E1 pair word %s/%s' % (a, b)); continue
        diffs = [i for i in range(3) if a[i] != b[i]]
        if len(diffs) != 1:
            errs.append('E1 pair not minimal %s/%s' % (a, b)); continue
        cov.add(a); cov.add(b)
    if set(E1_NEW) - cov:
        errs.append('E1 new uncovered: %s' % sorted(set(E1_NEW) - cov))

    # 6) 문장 — 탈코딩(단계 이하 단어+사이트워드) · 빈칸 · 선택지=등록된 쌍
    prior = set()
    for st in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        cur_words = set(cur[st]['words']) | set(STAGES[st]['new'])
        cur_extras = set(cur[st].get('extras', {}))
        prior |= cur_words | cur_extras
        pairset = {tuple(sorted((p['a'], p['b']))) for p in cur[st]['pairs']}
        for pr in STAGES[st]['pairs']:
            pairset.add(tuple(sorted((pr[0], pr[1]))))
        # 사이트워드: 단계별 정의 (문장은 이전 단계 단어도 사용 가능)
        if st == 'E1':
            sight = E1_SIGHT_NEW
            allowed = cur_words | sight
        else:
            sight = {'E1': E1_SIGHT_NEW, 'E2': C2.E2_SIGHT, 'E3': C2.E3_SIGHT, 'E4': C3.E4_SIGHT,
                     'E5': C3.E5_SIGHT, 'E6': C3.E6_SIGHT}[st]
            allowed = prior | sight | {x.lower() for x in sight}
        for s in STAGES[st]['sentences']:
            toks = s['text'].replace('.', '').split(' ')
            if s['blankIdx'] >= len(toks) or toks[s['blankIdx']].rstrip('.') != s['answer']:
                errs.append('%s sent blank %s (%s vs %s)' % (st, s['id'], (toks[s['blankIdx']] if s['blankIdx'] < len(toks) else None), s['answer']))
            for tk in toks:
                if tk not in allowed and tk.lower() not in allowed:
                    errs.append('%s sent word %s: %s' % (st, s['id'], tk))
            if len(s['choices']) != 2 or s['answer'] not in s['choices'] or s['choices'][0] == s['choices'][1]:
                errs.append('%s sent choices %s' % (st, s['id']))
            elif tuple(sorted(s['choices'])) not in pairset:
                errs.append('%s sent choices not a pair %s %s' % (st, s['id'], s['choices']))
            if not str(s.get('ko', '')).strip():
                errs.append('%s sent ko %s' % (st, s['id']))
    return errs


if __name__ == '__main__':
    e = validate()
    print('validation errors:', len(e))
    for x in e:
        print('  -', x)
    for st in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        print(st, 'new words', len(STAGES[st]['new']), 'new pairs', len(STAGES[st]['pairs']),
              'new sentences', len(STAGES[st]['sentences']),
              'batches', [(n, len(it)) for n, it in batch_plan(st)])
