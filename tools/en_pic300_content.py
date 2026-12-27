# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 — 선정·매핑 근거 데이터 (docs/en-pic300-plan.md 생성용).

300단어 = 3밴드 × 100단어
  easy : E1~E2 수준 (만 5~6세 추천)
  mid  : E3~E4 수준 (만 7세·초1 추천)
  hard : E5~E6 수준 (초2~3 추천)

각 항목: (word, img_key, src)
  src = 'en'  기존 영어 클레이 그림 81장 재사용 (en-imgdata-e1/e23/e456.js)
      = 'ko'  기존 국어 클레이 그림 451장(imgdata-1..16.js, cardType=image) 중 1:1 매핑 재사용
      = 'kx'  국어 아카이브(미번들 원본)의 여분 클레이 그림 중 1:1 매핑 재사용 (en-imgdata-pic-*.js 에 함께 번들)
      = 'new' 신규 생성 (pic_<word> — en-imgdata-pic-*.js)

규칙
  - 기존 영어 EN.words(E1~E6 600단어) 중 그림으로 표현 가능한 단어를 최우선 포함한다.
  - 모든 81장 en_* 그림을 빠짐없이 1회씩 쓴다.
  - 한 밴드 안에서 같은 그림·같은 뜻(동의어)이 겹치지 않는다 (NEAR_PAIRS 로 오답 선택지도 금지).
"""

STYLE = ('cute 3D polymer clay {subject}, soft pastel {color} studio background, '
         'handmade clay texture with subtle fingerprints, soft rounded studio lighting, '
         'centered square composition, no text, no letters, no numbers, no watermark')

# ---------------------------------------------------------------------------
# EASY (100) — E1~E2 · 만 5~6세
# ---------------------------------------------------------------------------
EASY = [
    # 기존 영어 81장 중 E1~E2 그림 (47)
    ('cat', 'mama_cat_v3', 'ko'), ('cot', 'en_cot', 'en'), ('cap', 'en_cap', 'en'),
    ('hat', 'en_hat', 'en'), ('bag', 'school_bag_v4', 'ko'), ('cup', 'tea_cup_v3', 'ko'),
    ('dog', 'en_dog', 'en'), ('pig', 'pig', 'ko'), ('mat', 'en_mat', 'en'),
    ('map', 'en_map', 'en'), ('pan', 'en_pan', 'en'), ('pot', 'en_pot', 'en'),
    ('mop', 'en_mop', 'en'), ('top', 'en_top', 'en'), ('box', 'en_box', 'en'),
    ('fox', 'en_fox', 'en'), ('log', 'en_log', 'en'), ('van', 'en_van', 'en'),
    ('fan', 'en_fan', 'en'), ('sun', 'sun', 'ko'), ('bus', 'en_bus', 'en'),
    ('mug', 'en_mug', 'en'), ('rug', 'carpet', 'ko'), ('tub', 'en_tub', 'en'),
    ('pup', 'en_pup', 'en'), ('bud', 'flower_bud_v4', 'ko'), ('mud', 'dirt_pile_v4', 'ko'),
    ('hug', 'sit_hug', 'ko'), ('jug', 'en_jug', 'en'), ('cub', 'en_cub', 'en'),
    ('hut', 'en_hut', 'en'), ('red', 'red_color_v3', 'ko'), ('hen', 'hen', 'ko'),
    ('net', 'en_net', 'en'), ('jet', 'en_jet', 'en'), ('web', 'en_web', 'en'),
    ('egg', 'egg', 'ko'), ('gem', 'en_gem', 'en'), ('wig', 'en_wig', 'en'),
    ('bin', 'en_bin', 'en'), ('lip', 'lips_v3', 'ko'), ('fog', 'en_fog', 'en'),
    ('hop', 'hop_hop_v3', 'ko'), ('nod', 'nodding_v3', 'ko'), ('jam', 'jam_v4', 'ko'),
    ('yak', 'en_yak', 'en'), ('wax', 'candle_wax_v4', 'ko'),
    # 기존 영어 단어 + 국어 그림 1:1 매핑 (7)
    ('pen', 'bolpen_v4', 'ko'), ('nap', 'nap_v3', 'ko'), ('dad', 'dad_v4', 'ko'),
    ('ham', 'ham_v4', 'ko'), ('gum', 'gum_v4', 'ko'), ('cab', 'taxi', 'ko'),
    ('kid', 'little_kid_v4', 'ko'),
    # 기존 영어 단어 + 신규 생성 (18)
    ('bed', 'pic_bed', 'new'), ('bat', 'pic_bat', 'new'), ('bug', 'pic_bug', 'new'),
    ('rat', 'pic_rat', 'new'), ('pin', 'pic_pin', 'new'), ('can', 'pic_can', 'new'),
    ('lid', 'pic_lid', 'new'), ('nut', 'pic_nut', 'new'), ('bun', 'pic_bun', 'new'),
    ('fig', 'pic_fig', 'new'), ('zip', 'pic_zip', 'new'), ('kit', 'pic_kit', 'new'),
    ('peg', 'pic_peg', 'new'), ('leg', 'pic_leg', 'new'), ('pod', 'pic_pod', 'new'),
    ('elf', 'pic_elf', 'new'), ('elk', 'pic_elk', 'new'), ('pug', 'pic_pug', 'new'),
    # 국어 그림 재사용 — 기초 초등 영단어 보충 (21)
    ('turtle', 'turtle', 'ko'), ('rainbow', 'rainbow', 'ko'), ('rabbit', 'rabbit', 'ko'),
    ('flower', 'flower', 'ko'), ('eraser', 'eraser', 'ko'), ('toothbrush', 'toothbrush', 'ko'),
    ('swing', 'swing', 'ko'), ('shrimp', 'shrimp', 'ko'), ('sparrow', 'sparrow', 'ko'),
    ('stairs', 'stairs', 'ko'), ('pillow', 'pillow', 'ko'), ('snail', 'snail', 'ko'),
    ('whale', 'whale', 'ko'), ('juice', 'juice', 'ko'), ('clock', 'clock', 'ko'),
    ('snake', 'snake', 'ko'), ('key', 'key', 'ko'), ('broom', 'broom', 'ko'),
    ('orange', 'orange', 'ko'), ('robot', 'robot', 'ko'), ('ice', 'ice_v3', 'ko'),
    # 국어 아카이브 여분 클레이 그림 (7)
    ('banana', 'kx_banana', 'kx'), ('pizza', 'pizza_v4', 'ko'), ('tiger', 'kx_tiger', 'kx'),
    ('owl', 'kx_owl', 'kx'), ('umbrella', 'kx_umbrella', 'kx'), ('strawberry', 'strawberry_v3', 'ko'),
    ('watermelon', 'kx_watermelon', 'kx'),
]

# ---------------------------------------------------------------------------
# MID (100) — E3~E4 · 만 7세·초1
# ---------------------------------------------------------------------------
MID = [
    # 기존 영어 81장 중 E3~E4 그림 (51)
    ('ship', 'sailboat_v3', 'ko'), ('shop', 'flower_shop_v4', 'ko'), ('fish', 'fish_v3', 'ko'),
    ('dish', 'plate_v3', 'ko'), ('wash', 'wash_face_v3', 'ko'), ('shell', 'en_shell', 'en'),
    ('brush', 'brush_v3', 'ko'), ('chick', 'new_chick_v3', 'ko'), ('lunch', 'school_meal_v3', 'ko'),
    ('path', 'dirt_road_v4', 'ko'), ('moth', 'en_moth', 'en'), ('duck', 'en_duck', 'en'),
    ('sock', 'en_sock', 'en'), ('lock', 'lock_v3', 'ko'), ('rock', 'en_rock', 'en'),
    ('ring', 'en_ring', 'en'), ('king', 'en_king', 'en'), ('wing', 'en_wing', 'en'),
    ('frog', 'frog', 'ko'), ('crab', 'crab', 'ko'), ('drum', 'en_drum', 'en'),
    ('flag', 'flag_v4', 'ko'), ('star', 'en_star', 'en'), ('swim', 'en_swim', 'en'),
    ('desk', 'desk_v4', 'ko'), ('tent', 'camping_v3', 'ko'), ('lamp', 'en_lamp', 'en'),
    ('nest', 'en_nest', 'en'), ('hand', 'en_hand', 'en'), ('milk', 'milk_bottle_v3', 'ko'),
    ('gift', 'en_gift', 'en'), ('cake', 'cake', 'ko'), ('lake', 'lake_shore_v3', 'ko'),
    ('game', 'game', 'ko'), ('gate', 'gate_v4', 'ko'), ('wave', 'en_wave', 'en'),
    ('tape', 'tape_v3', 'ko'), ('cape', 'en_cape', 'en'), ('face', 'en_face', 'en'),
    ('bike', 'en_bike', 'en'), ('hike', 'en_hike', 'en'), ('kite', 'en_kite', 'en'),
    ('pine', 'en_pine', 'en'), ('ride', 'en_ride', 'en'), ('hide', 'en_hide', 'en'),
    ('bone', 'en_bone', 'en'), ('cone', 'en_cone', 'en'), ('rose', 'en_rose', 'en'),
    ('rope', 'en_rope', 'en'), ('cube', 'toy_block', 'ko'), ('flute', 'flute_v4', 'ko'),
    # 기존 영어 단어 + 국어 그림 1:1 매핑 (3)
    ('sand', 'sand', 'ko'), ('clap', 'clap_v3', 'ko'), ('vase', 'vase_v3', 'ko'),
    # 기존 영어 단어 + 신규 생성 (24)
    ('plane', 'pic_plane', 'new'), ('cage', 'pic_cage', 'new'), ('cane', 'pic_cane', 'new'),
    ('mane', 'pic_mane', 'new'), ('mole', 'pic_mole', 'new'), ('pole', 'pic_pole', 'new'),
    ('tube', 'pic_tube', 'new'), ('mule', 'pic_mule', 'new'), ('cave', 'pic_cave', 'new'),
    ('maze', 'pic_maze', 'new'), ('hive', 'pic_hive', 'new'), ('pipe', 'pic_pipe', 'new'),
    ('pile', 'pic_pile', 'new'), ('page', 'pic_page', 'new'), ('stove', 'pic_stove', 'new'),
    ('smoke', 'pic_smoke', 'new'), ('hole', 'pic_hole', 'new'), ('robe', 'pic_robe', 'new'),
    ('clip', 'pic_clip', 'new'), ('chess', 'pic_chess', 'new'), ('neck', 'pic_neck', 'new'),
    ('brick', 'pic_brick', 'new'), ('sled', 'pic_sled', 'new'), ('whisk', 'pic_whisk', 'new'),
    # 국어 그림 재사용 — 보충 (21)
    ('teacher', 'teacher', 'ko'), ('notebook', 'notebook', 'ko'), ('tomato', 'tomato', 'ko'),
    ('crayon', 'crayon', 'ko'), ('rocket', 'rocket', 'ko'), ('cabbage', 'cabbage', 'ko'),
    ('bamboo', 'bamboo', 'ko'), ('fridge', 'fridge', 'ko'), ('curtain', 'curtain', 'ko'),
    ('melon', 'melon', 'ko'), ('jacket', 'jacket', 'ko'), ('ketchup', 'ketchup', 'ko'),
    ('battery', 'battery', 'ko'), ('remote', 'remote', 'ko'), ('television', 'television', 'ko'),
    ('caterpillar', 'caterpillar_v3', 'ko'), ('mushroom', 'mushroom_v3', 'ko'), ('swan', 'swan_v3', 'ko'),
    ('hanger', 'hanger_v3', 'ko'), ('sunflower', 'sunflower', 'ko'), ('zebra', 'zebra', 'ko'),
    # 국어 아카이브 여분 클레이 그림 (1)
    ('squirrel', 'kx_squirrel', 'kx'),
]

# ---------------------------------------------------------------------------
# HARD (100) — E5~E6 · 초2~3
# ---------------------------------------------------------------------------
HARD = [
    # 기존 영어 81장 중 E5~E6 그림 (49)
    ('car', 'en_car', 'en'), ('jar', 'en_jar', 'en'), ('arm', 'left_arm_v4', 'ko'),
    ('park', 'en_park', 'en'), ('barn', 'en_barn', 'en'), ('harp', 'en_harp', 'en'),
    ('shark', 'en_shark', 'en'), ('yard', 'backyard_v4', 'ko'), ('fork', 'en_fork', 'en'),
    ('corn', 'en_corn', 'en'), ('horn', 'en_horn', 'en'), ('storm', 'en_storm', 'en'),
    ('horse', 'en_horse', 'en'), ('shore', 'pic_shore', 'new'), ('bird', 'bird_v4', 'ko'),
    ('dirt', 'pic_dirt', 'new'), ('shirt', 'shirt_v3', 'ko'), ('stir', 'wet_stir_v3', 'ko'),
    ('hurt', 'hurt_past_v4', 'ko'), ('bee', 'en_bee', 'en'), ('tree', 'en_tree', 'en'),
    ('sheep', 'en_sheep', 'en'), ('leaf', 'leaf', 'ko'), ('tea', 'pic_tea', 'new'),
    ('train', 'en_train', 'en'), ('tail', 'tail_v3', 'ko'), ('boat', 'boat_v4', 'ko'),
    ('coat', 'coat_v4', 'ko'), ('road', 'pic_road', 'new'), ('goat', 'en_goat', 'en'),
    ('snow', 'en_snow', 'en'), ('bowl', 'bowl_v3', 'ko'), ('moon', 'en_moon', 'en'),
    ('spoon', 'spoon_v4', 'ko'), ('book', 'book_v4', 'ko'), ('foot', 'left_foot_v4', 'ko'),
    ('house', 'rented_house_v3', 'ko'), ('mouse', 'little_mouse_v3', 'ko'), ('cow', 'en_cow', 'en'),
    ('coin', 'en_coin', 'en'), ('boy', 'en_boy', 'en'), ('paw', 'front_paw_v4', 'ko'),
    ('straw', 'straw_v4', 'ko'), ('light', 'light', 'ko'), ('knee', 'knee', 'ko'),
    ('knife', 'en_knife', 'en'), ('knot', 'knot_v3', 'ko'), ('lamb', 'en_lamb', 'en'),
    ('comb', 'comb', 'ko'),
    # 기존 영어 단어 + 국어 그림 1:1 매핑 (4)
    ('seed', 'seed_v4', 'ko'), ('chain', 'chain_v4', 'ko'), ('toad', 'kx_toad', 'kx'),
    ('crow', 'crow_v4', 'ko'),
    # 기존 영어 단어 + 신규 생성 (27)
    ('farm', 'pic_farm', 'new'), ('card', 'pic_card', 'new'), ('cart', 'pic_cart', 'new'),
    ('port', 'pic_port', 'new'), ('torch', 'pic_torch', 'new'), ('cork', 'pic_cork', 'new'),
    ('girl', 'pic_girl', 'new'), ('skirt', 'pic_skirt', 'new'), ('nurse', 'pic_nurse', 'new'),
    ('purse', 'pic_purse', 'new'), ('dart', 'pic_dart', 'new'), ('stork', 'pic_stork', 'new'),
    ('pork', 'pic_pork', 'new'), ('fort', 'pic_fort', 'new'), ('porch', 'pic_porch', 'new'),
    ('church', 'pic_church', 'new'), ('sea', 'pic_sea', 'new'), ('rain', 'pic_rain', 'new'),
    ('nail', 'pic_nail', 'new'), ('tray', 'pic_tray', 'new'), ('cloud', 'pic_cloud', 'new'),
    ('room', 'pic_room', 'new'), ('toy', 'pic_toy', 'new'), ('saw', 'pic_saw', 'new'),
    ('glue', 'pic_glue', 'new'), ('fruit', 'pic_fruit', 'new'), ('crown', 'pic_crown', 'new'),
    # 국어 그림 재사용 — 보충 (20)
    ('helicopter', 'helicopter', 'ko'), ('escalator', 'escalator', 'ko'), ('tornado', 'tornado_v3', 'ko'),
    ('crosswalk', 'crosswalk_v3', 'ko'), ('waiter', 'waiter_v3', 'ko'), ('pharmacy', 'pharmacy_v4', 'ko'),
    ('computer', 'computer_v3', 'ko'), ('printer', 'printer_v4', 'ko'), ('monitor', 'monitor_v4', 'ko'),
    ('speaker', 'speaker_v4', 'ko'), ('blender', 'blender_v4', 'ko'), ('toaster', 'toaster_v4', 'ko'),
    ('trumpet', 'trumpet_v4', 'ko'), ('recorder', 'recorder_v4', 'ko'), ('sandwich', 'sandwich', 'ko'),
    ('broccoli', 'broccoli_v3', 'ko'), ('helmet', 'helmet_v3', 'ko'), ('towel', 'towel_v3', 'ko'),
    ('pancake', 'pancake_v4', 'ko'), ('croissant', 'croissant_v4', 'ko'),
]

TIERS = [('easy', EASY), ('mid', MID), ('hard', HARD)]

# ---------------------------------------------------------------------------
# 국어 그림에서 보충한 단어 — 뜻(한글)·IPA (en-audio 데이터에 없는 단어만)
# ---------------------------------------------------------------------------
KO_WORDS = {
    # easy
    'turtle': ('거북이', '/ˈtɜːrtl/'), 'rainbow': ('무지개', '/ˈreɪnboʊ/'),
    'rabbit': ('토끼', '/ˈræbɪt/'), 'flower': ('꽃', '/ˈflaʊər/'),
    'eraser': ('지우개', '/ɪˈreɪsər/'), 'toothbrush': ('칫솔', '/ˈtuːθbrʌʃ/'),
    'swing': ('그네', '/swɪŋ/'), 'shrimp': ('새우', '/ʃrɪmp/'),
    'sparrow': ('참새', '/ˈspæroʊ/'), 'stairs': ('계단', '/sterz/'),
    'pillow': ('베개', '/ˈpɪloʊ/'), 'snail': ('달팽이', '/sneɪl/'),
    'whale': ('고래', '/weɪl/'), 'juice': ('주스', '/dʒuːs/'),
    'clock': ('시계', '/klɑːk/'), 'snake': ('뱀', '/sneɪk/'),
    'key': ('열쇠', '/kiː/'), 'broom': ('빗자루', '/bruːm/'),
    'orange': ('오렌지', '/ˈɔːrɪndʒ/'), 'robot': ('로봇', '/ˈroʊbɑːt/'),
    'ice': ('얼음', '/aɪs/'),
    'banana': ('바나나', '/bəˈnænə/'), 'pizza': ('피자', '/ˈpiːtsə/'),
    'strawberry': ('딸기', '/ˈstrɔːberi/'), 'tiger': ('호랑이', '/ˈtaɪɡər/'),
    'owl': ('부엉이', '/aʊl/'), 'umbrella': ('우산', '/ʌmˈbrelə/'),
    'watermelon': ('수박', '/ˈwɔːtərmelən/'),
    # mid
    'teacher': ('선생님', '/ˈtiːtʃər/'), 'notebook': ('공책', '/ˈnoʊtbʊk/'),
    'tomato': ('토마토', '/təˈmeɪtoʊ/'), 'crayon': ('크레용', '/ˈkreɪɑːn/'),
    'rocket': ('로켓', '/ˈrɑːkɪt/'), 'cabbage': ('배추', '/ˈkæbɪdʒ/'),
    'bamboo': ('대나무', '/ˌbæmˈbuː/'), 'fridge': ('냉장고', '/frɪdʒ/'),
    'curtain': ('커튼', '/ˈkɜːrtn/'), 'melon': ('멜론', '/ˈmelən/'),
    'jacket': ('재킷', '/ˈdʒækɪt/'), 'ketchup': ('케첩', '/ˈketʃəp/'),
    'battery': ('배터리', '/ˈbætəri/'), 'remote': ('리모컨', '/rɪˈmoʊt/'),
    'television': ('텔레비전', '/ˈtelɪvɪʒn/'), 'caterpillar': ('애벌레', '/ˈkætərpɪlər/'),
    'mushroom': ('버섯', '/ˈmʌʃrʊm/'), 'swan': ('백조', '/swɑːn/'),
    'hanger': ('옷걸이', '/ˈhæŋər/'), 'sunflower': ('해바라기', '/ˈsʌnflaʊər/'),
    'zebra': ('얼룩말', '/ˈziːbrə/'), 'squirrel': ('다람쥐', '/ˈskwɜːrəl/'),
    # hard
    'helicopter': ('헬리콥터', '/ˈhelɪkɑːptər/'), 'escalator': ('에스컬레이터', '/ˈeskəleɪtər/'),
    'tornado': ('회오리', '/tɔːrˈneɪdoʊ/'), 'crosswalk': ('횡단보도', '/ˈkrɔːswɔːk/'),
    'waiter': ('웨이터', '/ˈweɪtər/'), 'pharmacy': ('약국', '/ˈfɑːrməsi/'),
    'computer': ('컴퓨터', '/kəmˈpjuːtər/'), 'printer': ('프린터', '/ˈprɪntər/'),
    'monitor': ('모니터', '/ˈmɑːnɪtər/'), 'speaker': ('스피커', '/ˈspiːkər/'),
    'blender': ('블렌더', '/ˈblendər/'), 'toaster': ('토스터', '/ˈtoʊstər/'),
    'trumpet': ('트럼펫', '/ˈtrʌmpɪt/'), 'recorder': ('리코더', '/rɪˈkɔːrdər/'),
    'sandwich': ('샌드위치', '/ˈsænwɪtʃ/'), 'broccoli': ('브로콜리', '/ˈbrɑːkəli/'),
    'helmet': ('헬멧', '/ˈhelmɪt/'), 'towel': ('타월', '/ˈtaʊəl/'),
    'pancake': ('팬케이크', '/ˈpænkeɪk/'), 'croissant': ('크루아상', '/krwɑːˈsɑːn/'),
}

# ---------------------------------------------------------------------------
# 신규 생성 프롬프트 — (그림 설명, 배경색)  · 기존 gen_en_images_* 스타일 그대로
# ---------------------------------------------------------------------------
NEW_PROMPTS = {
    # easy (18)
    'bed': ('a cozy little child bed with a soft pillow and a colorful patchwork blanket', 'sky blue'),
    'bat': ('a cute little flying bat with round wings and big friendly eyes', 'lavender'),
    'bug': ('a cute little round green bug with tiny antennae and a smiling face', 'mint green'),
    'rat': ('a cute small gray rat with round ears and a long thin tail', 'peach'),
    'pin': ('a push pin with a round red plastic head and a sharp metal point', 'cream'),
    'can': ('a small shiny silver tin can with a pull tab lid', 'sky blue'),
    'lid': ('a round cooking pot lid with a knob handle', 'cream'),
    'nut': ('a small pile of cute mixed nuts, a walnut, an almond and a hazelnut', 'warm yellow'),
    'bun': ('a soft round golden bread bun with a tiny smile', 'peach'),
    'fig': ('a purple fig fruit cut open showing pink seeds with a green leaf', 'cream'),
    'zip': ('a colorful jacket zipper with a cute zipper pull', 'sky blue'),
    'kit': ('a small open tool kit box with a toy hammer and a screwdriver', 'mint green'),
    'peg': ('a wooden clothespin peg with a metal spring clip', 'lavender'),
    'leg': ('a cute little clay leg wearing a striped sock and a sneaker', 'soft pink'),
    'pod': ('a green pea pod split open showing round green peas', 'cream'),
    'elf': ('a cute tiny elf with pointy ears, a green hat and a little bell', 'lavender'),
    'elk': ('a cute brown elk with big branching antlers standing', 'mint green'),
    'pug': ('a cute small pug puppy with a wrinkled flat face and a curly tail', 'soft pink'),
    # mid (24)
    'plane': ('a cute small toy airplane with rounded wings and a smiling face', 'sky blue'),
    'cage': ('a small golden bird cage with a tiny yellow bird inside', 'cream'),
    'cane': ('a wooden walking cane with a curved handle', 'lavender'),
    'mane': ('a cute brown horse head with a fluffy flowing mane', 'mint green'),
    'mole': ('a cute little mole popping out of a small dirt mound with pink paws', 'warm brown'),
    'pole': ('a tall wooden pole with a round ball on top', 'sky blue'),
    'tube': ('a squishy colorful toothpaste tube with a cap', 'mint green'),
    'mule': ('a cute gray mule with long ears standing', 'peach'),
    'cave': ('a rocky cave opening in a small mountain with a dark entrance', 'lavender'),
    'maze': ('a small green hedge maze made of clay with a tiny flag in the center', 'cream'),
    'hive': ('a golden beehive hanging from a tree branch with bees flying around', 'warm yellow'),
    'pipe': ('a bent blue water pipe with a small valve handle', 'cream'),
    'pile': ('a small pile of colorful toy blocks stacked up', 'sky blue'),
    'page': ('an open book with one page turning', 'cream'),
    'stove': ('a cute kitchen stove with a small pot and a blue flame', 'mint green'),
    'smoke': ('a curly puff of gray smoke rising from a small chimney', 'sky blue'),
    'hole': ('a round hole in the ground with a small mound of dirt around it', 'mint green'),
    'robe': ('a cozy bath robe with a belt hanging on a hanger', 'soft pink'),
    'clip': ('a simple classic silver metal paper clip, plain rounded loop shape', 'cream'),
    'chess': ('a small chessboard with a few cute chess pieces', 'cream'),
    'neck': ('a cute giraffe with a long neck and a little bow tie', 'lavender'),
    'brick': ('a small stack of red clay bricks', 'mint green'),
    'sled': ('a cute red wooden sled with runners', 'sky blue'),
    'whisk': ('a metal kitchen whisk with a wooden handle', 'soft pink'),
    # hard (27)
    'farm': ('a small farm with a red barn, a tiny tractor and a fenced field', 'sky blue'),
    'card': ('a cute greeting card with a heart on the front and a small envelope', 'soft pink'),
    'cart': ('a small wooden hand cart with two wheels and a handle', 'mint green'),
    'port': ('a small harbor port with a ship, a dock and a tiny lighthouse', 'sky blue'),
    'torch': ('a burning wooden torch with a bright flame held upright', 'lavender'),
    'tea': ('a cute ceramic teacup filled with hot amber tea with a tea bag string and a small steam curl', 'cream'),
    'dirt': ('a small mound of brown garden soil with a tiny green sprout and a little trowel', 'mint green'),
    'shore': ('a sandy beach shore with gentle blue waves, a seashell and a starfish', 'sky blue'),
    'road': ('a small gray paved road with a dashed center line winding over a green hill', 'mint green'),
    'cork': ('a brown wine cork stopper plug standing upright', 'mint green'),
    'girl': ('a cute little girl with pigtails wearing a pink dress', 'lavender'),
    'skirt': ('a cute pleated pink skirt on a small hanger', 'cream'),
    'nurse': ('a kind nurse wearing a white cap and uniform with a tiny heart', 'mint green'),
    'purse': ('a cute pink handbag purse with a round clasp', 'lavender'),
    'dart': ('a small dartboard with a red bullseye and one dart stuck in it', 'cream'),
    'stork': ('a tall white stork with long legs and a long orange beak', 'sky blue'),
    'pork': ('a cute slice of cooked pork meat with a bone on a small plate', 'peach'),
    'fort': ('a small sandcastle fort with little towers and a tiny flag', 'sky blue'),
    'porch': ('a cozy house porch with steps, a small roof and a potted plant', 'mint green'),
    'church': ('a small cute church building with a tall steeple and a round window', 'sky blue'),
    'sea': ('a small blue sea with soft rolling waves and a tiny sailboat far away', 'sky blue'),
    'rain': ('a fluffy blue cloud with little raindrops falling down', 'sky blue'),
    'nail': ('a shiny metal nail with a flat head and a pointy tip', 'cream'),
    'tray': ('a wooden serving tray with a small cup of tea on it', 'mint green'),
    'cloud': ('a fluffy white smiling cloud floating in the sky', 'sky blue'),
    'room': ('a cute tidy bedroom with a small bed, a lamp and a window', 'cream'),
    'toy': ('a small pile of colorful toys, a toy ball, a teddy bear and a block', 'soft pink'),
    'saw': ('a hand saw with a wooden handle and a toothed metal blade', 'cream'),
    'glue': ('a small white glue bottle with a blue cap and a drop of glue', 'mint green'),
    'fruit': ('a small basket full of colorful fruits, an apple, an orange, a banana and grapes', 'cream'),
    'crown': ('a shiny golden crown with colorful jewels', 'lavender'),
}

# ---------------------------------------------------------------------------
# 같은 밴드 안에서 서로 오답 선택지로 나오면 안 되는 혼동 쌍 (동의어·비슷한 그림)
#  - 같은 밴드 안에 들어 있는 쌍만 둔다.
# ---------------------------------------------------------------------------
NEAR_PAIRS = [
    # easy
    ('cap', 'hat'), ('cup', 'mug'), ('bed', 'cot'), ('pen', 'pin'), ('pin', 'peg'),
    ('pug', 'pup'), ('pug', 'dog'), ('pup', 'dog'), ('net', 'web'), ('elk', 'yak'),
    # mid
    ('rose', 'sunflower'), ('rock', 'brick'), ('swan', 'duck'), ('chick', 'duck'),
    ('plane', 'kite'), ('mushroom', 'brick'),
    # hard
    ('sheep', 'lamb'), ('sheep', 'goat'), ('goat', 'lamb'),
    ('sea', 'shore'), ('light', 'torch'), ('boy', 'girl'), ('nurse', 'girl'),
    ('room', 'house'), ('porch', 'house'), ('room', 'porch'), ('park', 'yard'),
    ('park', 'farm'), ('farm', 'barn'), ('cloud', 'rain'), ('rain', 'storm'),
    ('snow', 'storm'), ('tornado', 'storm'), ('tornado', 'cloud'),
    ('trumpet', 'recorder'), ('bird', 'crow'), ('stork', 'crow'), ('stork', 'bird'),
    ('fork', 'spoon'), ('shirt', 'coat'), ('shirt', 'skirt'), ('coat', 'skirt'),
    ('car', 'cart'), ('port', 'sea'), ('port', 'shore'), ('monitor', 'computer'),
    ('blender', 'toaster'), ('waiter', 'nurse'), ('saw', 'knife'), ('crosswalk', 'road'),
    ('tray', 'bowl'),
]

# ---------------------------------------------------------------------------
# 주제(topic) — Level 3 카드의 "주제 정보" 표시용
# ---------------------------------------------------------------------------
TOPIC_GROUPS = {
    '동물': ['cat', 'dog', 'pig', 'fox', 'pup', 'cub', 'hen', 'yak', 'bat', 'bug', 'rat', 'pug', 'elk',
             'rabbit', 'zebra', 'snail', 'whale', 'shrimp', 'sparrow', 'turtle', 'tiger', 'owl', 'snake',
             'frog', 'moth', 'duck', 'chick', 'crab', 'shark', 'horse', 'bird', 'mouse', 'cow', 'goat',
             'lamb', 'bee', 'sheep', 'toad', 'crow', 'stork', 'mole', 'mule', 'squirrel', 'caterpillar',
             'swan', 'fish', 'shell', 'wing', 'dust', 'nest'],
    '음식': ['egg', 'jam', 'ham', 'gum', 'nut', 'bun', 'fig', 'juice', 'banana', 'pizza', 'strawberry',
             'watermelon', 'tomato', 'melon', 'ketchup', 'corn', 'cake', 'milk', 'sandwich', 'broccoli',
             'pancake', 'croissant', 'tea', 'pork', 'fruit', 'pod', 'lunch', 'strawberry', 'pizza'],
    '자연': ['sun', 'fog', 'rainbow', 'flower', 'sparrow', 'sand', 'leaf', 'snow', 'moon', 'tree', 'storm',
             'wave', 'star', 'lake', 'dirt', 'shore', 'road', 'cloud', 'rain', 'sea', 'seed', 'mud', 'bud',
             'sunflower', 'smoke', 'hive', 'log', 'rock', 'pine', 'rose', 'tornado', 'nest', 'shore', 'path'],
    '장소': ['hut', 'shop', 'park', 'barn', 'yard', 'farm', 'port', 'fort', 'church', 'porch',
             'cave', 'house', 'room', 'pharmacy', 'crosswalk'],
    '사람': ['dad', 'kid', 'teacher', 'king', 'boy', 'girl', 'nurse', 'waiter', 'cab',
             'elf'],
    '몸': ['lip', 'arm', 'hand', 'foot', 'paw', 'tail', 'knee', 'neck', 'leg', 'mane', 'face', 'bone'],
    '탈것': ['bus', 'van', 'jet', 'bike', 'car', 'train', 'boat', 'ship', 'cart', 'plane', 'helicopter',
             'escalator'],
    '옷': ['hat', 'cap', 'sock', 'coat', 'cape', 'shirt', 'skirt', 'robe', 'jacket', 'helmet'],
    '동작': ['hug', 'hop', 'nod', 'swim', 'wash', 'ride', 'hide', 'hike', 'stir', 'hurt', 'clap', 'game'],
    '색깔': ['red'],
    '도구': ['mop', 'pan', 'pot', 'box', 'map', 'brush', 'lock', 'drum', 'flag', 'lamp', 'rope', 'flute',
             'harp', 'kite', 'gift', 'whisk', 'brick', 'sled', 'stove', 'pipe', 'saw', 'glue', 'tray',
             'nail', 'crown', 'dart', 'torch', 'purse', 'card', 'toy', 'computer', 'printer', 'monitor',
             'speaker', 'blender', 'toaster', 'trumpet', 'recorder', 'towel', 'television', 'remote',
             'battery', 'hanger', 'curtain', 'broom', 'clock', 'key', 'eraser', 'toothbrush', 'pillow',
             'stairs', 'swing', 'banana', 'bag', 'cup', 'mat', 'mug', 'rug', 'tub', 'jug', 'net', 'web',
             'wig', 'gem', 'bin', 'wax', 'pen', 'nap', 'bed', 'pin', 'can', 'lid', 'zip', 'kit',
             'peg', 'rocket', 'ketchup', 'cot', 'top', 'fan', 'dish', 'ring', 'desk', 'tent', 'gate', 'cork',
             'tape', 'cone', 'cube', 'vase', 'cage', 'cane', 'pole', 'tube', 'maze', 'pile', 'page',
             'hole', 'clip', 'chess', 'notebook', 'crayon', 'fridge', 'mushroom', 'jar', 'fork', 'horn',
             'bowl', 'spoon', 'book', 'coin', 'straw', 'light', 'knife', 'knot', 'comb', 'chain',
             'orange', 'robot', 'ice', 'umbrella', 'cabbage', 'bamboo'],
}
