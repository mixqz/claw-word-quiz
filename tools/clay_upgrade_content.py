# -*- coding: utf-8 -*-
"""v11 3D 클레이 그림 업그레이드 — 프롬프트 원본 (3컷 이야기 18편·생활 안전 O/X 36장·크기 비교).

생성 순서(01_plan 우선순위):
  1) story: easy 6편(18컷) → mid 6편(18컷) → hard 6편(18컷) — 이야기마다 컷0 생성 후
     같은 이미지를 --edit 기준으로 컷1·컷2를 만들어 캐릭터·배경 일관성을 지킨다.
  2) safety: easy 12장 → mid 12장 → hard 12장 — 밝고 귀여운 상황 일러스트, 글자·숫자·O/X 표시 금지.
  3) size: 클레이 미적용 변형(연필·리본·블록 탑·나무·풍선·공·별·꽃·아이스크림) — 크레딧이 남으면.

모든 프롬프트에 'no text, no letters, no numbers, no speech bubbles' 를 붙여 그림 안 글자를 막는다.
"""

# ---------------------------------------------------------------------------
# 공통 스타일 문구
# ---------------------------------------------------------------------------
STYLE = (
    'handmade clay texture with subtle fingerprints, soft pastel colors, soft rounded studio lighting, '
    'child-friendly, wide landscape composition with the main action centered in the middle band of the frame '
    'and generous empty space at the top and bottom, no text, no letters, no numbers, no speech bubbles, no watermark'
)

SAFETY_STYLE = (
    'cute 3D polymer clay diorama illustration, bright and friendly, handmade clay texture with subtle fingerprints, '
    'soft pastel colors, soft rounded studio lighting, child-friendly, centered wide landscape composition, '
    'no text, no letters, no numbers, no symbols, no red X or green O marks, no speech bubbles, no watermark'
)

EDIT_SUFFIX = (
    'Keep the exact same characters, same background, same props, same lighting and pastel colors and clay style '
    'as the input image. Wide landscape composition, no text, no letters, no numbers, no speech bubbles, no watermark.'
)

SIZE_STYLE = (
    'cute 3D polymer clay object, handmade clay texture with subtle fingerprints, soft pastel studio background, '
    'soft rounded studio lighting, centered square composition, one single object only, '
    'no text, no letters, no numbers, no watermark'
)

CHILD = (
    'a cute clay child about 5 years old with round face, rosy cheeks, short brown hair, '
    'wearing a yellow t-shirt and blue shorts'
)

# ---------------------------------------------------------------------------
# 1순위: 3컷 순서 배열 (18편 × 3컷 = 54컷)
#   cuts[0] = 새로 생성하는 기준 컷, cuts[1]·cuts[2] = cuts[0] 을 --edit 기준으로 수정
# ---------------------------------------------------------------------------
STORY = [
    # ---------------- EASY (만 4~6세 인기 일상·자연) ----------------
    {'id': 'st_seed_flower', 'tier': 'easy', 'title': '씨앗에서 꽃까지', 'cuts': [
        {'cap': '씨앗을 심어요', 'prompt':
            'cute 3D polymer clay diorama scene: a child planting a tiny brown seed into a soft dark soil patch '
            'in a sunny garden, a small hand trowel and a tiny watering can beside the soil, green grass and a '
            'small round tree in the background, soft pastel blue sky studio backdrop, ' + STYLE},
        {'cap': '새싹이 돋아요', 'prompt':
            'Edit this clay diorama: change only the soil patch so a cute little green sprout with two tiny leaves '
            'has just poked out of the soil where the child planted the seed. The child kneels and looks at the '
            'sprout with a happy smile, hands resting near the sprout. ' + EDIT_SUFFIX},
        {'cap': '꽃이 활짝 펴요', 'prompt':
            'Edit this clay diorama: change only the soil patch so a big cheerful daisy-like flower with bright pink '
            'petals and a yellow center, green stem and leaves, is in full bloom where the child planted the seed. '
            'The child kneels beside it and claps happily. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_morning', 'tier': 'easy', 'title': '아침 준비', 'cuts': [
        {'cap': '일어나 양치해요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' standing on a small wooden stool at a pastel bathroom '
            'sink brushing teeth with a blue toothbrush, a little white foam around the mouth, sleepy happy eyes, '
            'soft star-pattern pajamas, a sunny window with warm morning light, a plain cup and a folded towel by '
            'the sink, ' + STYLE},
        {'cap': '옷을 입어요', 'prompt':
            'Edit this clay diorama: the child is now awake and getting dressed in a cozy bedroom, pulling a yellow '
            't-shirt over the head, blue shorts and socks laid out on a small bed with a pastel blanket, a wooden '
            'wardrobe behind, warm morning sunlight through the window. ' + EDIT_SUFFIX},
        {'cap': '가방 메고 학교에 가요', 'prompt':
            'Edit this clay diorama: the child is now outside the house on a sunny garden path wearing a colorful '
            'backpack, waving happily and walking toward a friendly plain school building in the distance '
            '(plain walls with no signs, no letters and no flags), small trees and flowers along the path. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_rainbow', 'tier': 'easy', 'title': '비 온 뒤', 'cuts': [
        {'cap': '구름이 모여요', 'prompt':
            'cute 3D polymer clay diorama scene: fluffy pale gray-blue clay clouds gathering together in the middle '
            'of a soft pastel blue sky above rolling green clay hills, a tiny sun peeking from a corner, small '
            'flowers and a little round tree on the hills, no people, ' + STYLE},
        {'cap': '비가 내려요', 'prompt':
            'Edit this clay diorama: make the clouds darker blue-gray and add gentle clay raindrops falling onto the '
            'same green hills, little puddles forming on the grass, the flowers looking happy, soft blue rainy mood. ' + EDIT_SUFFIX},
        {'cap': '무지개가 떠요', 'prompt':
            'Edit this clay diorama: stop the rain, part the clouds and add a big bright clay rainbow with red, '
            'orange, yellow, green, blue and purple arcs stretching across the sky over the same green hills, the '
            'sun shining warmly, puddles reflecting the rainbow. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_chick', 'tier': 'easy', 'title': '알에서 닭까지', 'cuts': [
        {'cap': '알이 쏙 깨져요', 'prompt':
            'cute 3D polymer clay diorama scene: a big white clay egg with a jagged cracked opening sitting on a '
            'cozy straw nest, a tiny yellow chick beak and head peeking out of the cracked egg, a warm wooden '
            'chicken coop with a gentle mother hen watching beside the nest, straw and a few small feathers, ' + STYLE},
        {'cap': '병아리가 나와요', 'prompt':
            'Edit this clay diorama: the little yellow chick has fully hatched and stands on the straw nest next to '
            'broken white eggshell pieces, flapping its tiny wings happily, the mother hen leans close with a warm '
            'smile. ' + EDIT_SUFFIX},
        {'cap': '닭이 되었어요', 'prompt':
            'Edit this clay diorama: the chick has grown into a plump proud hen with a red comb and warm brown '
            'feathers standing on the straw in the same cozy coop, the broken eggshells are gone. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_wash', 'tier': 'easy', 'title': '손 씻기', 'cuts': [
        {'cap': '손에 비누를 묻혀요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' standing at a pastel bathroom sink rubbing a small '
            'bar of pink soap between the hands with a little lather starting, a shiny faucet with a gentle water '
            'drop, a soap dish and a folded towel beside, a few bubbles floating in the air, ' + STYLE},
        {'cap': '거품으로 문질러요', 'prompt':
            'Edit this clay diorama: the child is rubbing both hands together covered in lots of fluffy white foam '
            'bubbles, smiling eyes, bubbles floating around the sink, a tiny bubble on the child\'s nose. ' + EDIT_SUFFIX},
        {'cap': '수건으로 닦아요', 'prompt':
            'Edit this clay diorama: the child is drying both hands with a soft pastel yellow towel, clean and '
            'smiling brightly, the foam is gone, little water drops on the sink. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_apple', 'tier': 'easy', 'title': '사과 먹기', 'cuts': [
        {'cap': '사과를 씻어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' standing at a kitchen sink washing a shiny red clay '
            'apple under a gentle stream of water, a colander and a small bowl with another apple beside the sink, '
            'a sunny kitchen window, ' + STYLE},
        {'cap': '도마에서 잘라요', 'prompt':
            'Edit this clay diorama: the red apple is now on a round wooden cutting board being cut into neat apple '
            'slices with a small kitchen knife held carefully, the apple slices fan out on the board, a white plate '
            'beside. ' + EDIT_SUFFIX},
        {'cap': '냠냠 먹어요', 'prompt':
            'Edit this clay diorama: the child is sitting at a small table happily eating a red apple slice, holding '
            'it in one hand and chewing with puffed rosy cheeks, a small plate of apple slices on the table. ' + EDIT_SUFFIX},
    ]},

    # ---------------- MID ----------------
    {'id': 'st_cake', 'tier': 'mid', 'title': '케이크 만들기', 'cuts': [
        {'cap': '밀가루와 달걀을 섞어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' in a bright kitchen mixing flour and eggs in a big '
            'pastel mixing bowl with a whisk, a few eggshells and a small bowl of flour on the counter, a little '
            'flour puff on the child\'s cheek, ' + STYLE},
        {'cap': '반죽을 오븐에 넣어요', 'prompt':
            'Edit this clay diorama: the child is putting a round cake pan filled with batter into a warm oven on '
            'the kitchen counter, wearing a colorful oven mitt, the oven glowing warm orange, same kitchen. ' + EDIT_SUFFIX},
        {'cap': '노릇노릇 케이크 완성!', 'prompt':
            'Edit this clay diorama: a golden-brown round sponge cake is now on a white cake stand on the kitchen '
            'table with gentle steam, the child claps happily beside it, oven in the background. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_snowman', 'tier': 'mid', 'title': '눈사람 만들기', 'cuts': [
        {'cap': '눈을 뭉쳐 공을 만들어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' in a red winter coat, red mittens and earmuffs in a '
            'snowy yard rolling a big round white snowball on the snow, small snowflakes falling, pine trees and a '
            'small house in the soft pastel background, ' + STYLE},
        {'cap': '작은 공을 위에 올려요', 'prompt':
            'Edit this clay diorama: the big snowball is now stacked with a smaller snowball in the middle, and the '
            'child lifts one more small snowball onto the top with both hands, same snowy yard. ' + EDIT_SUFFIX},
        {'cap': '눈사람 완성!', 'prompt':
            'Edit this clay diorama: the snowman is complete with three stacked snowballs, a carrot nose, coal eyes, '
            'a red scarf, twig arms and a small bucket hat, the child jumps happily beside it, same snowy yard. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_umbrella', 'tier': 'mid', 'title': '비 오는 날 우산', 'cuts': [
        {'cap': '비가 오는 걸 보고 우산을 꺼내요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' looking out of a window at the rain outside, reaching '
            'for a yellow umbrella with white polka dots in a little umbrella stand beside the front door, rain '
            'streaks on the window, cozy entryway, ' + STYLE},
        {'cap': '우산을 활짝 펴요', 'prompt':
            'Edit this clay diorama: the child is opening the yellow polka-dot umbrella wide inside the entryway, '
            'holding the handle with both hands, smiling, same door and window. ' + EDIT_SUFFIX},
        {'cap': '빗속을 우산 쓰고 걸어요', 'prompt':
            'Edit this clay diorama: the child is walking outside in the gentle rain wearing yellow rain boots and '
            'holding the open yellow polka-dot umbrella over the head, little puddles and raindrops on a soft '
            'pastel street, same umbrella. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_bus', 'tier': 'mid', 'title': '버스 타기', 'cuts': [
        {'cap': '버스 정류장에서 기다려요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' waiting on a small bench at a bus stop, a yellow clay '
            'bus approaching on the road, a bus stop pole with a blank round sign that has no letters or numbers, '
            'trees and a sidewalk, ' + STYLE},
        {'cap': '버스에 올라가요', 'prompt':
            'Edit this clay diorama: the child is stepping up through the open front door of the yellow bus, the '
            'friendly bus driver smiles and welcomes, same bus stop and street. ' + EDIT_SUFFIX},
        {'cap': '자리에 앉아 안전벨트를 매요', 'prompt':
            'Edit this clay diorama: the child is sitting on a bus seat fastening a seatbelt across the chest, '
            'smiling, the bus windows showing green trees passing by. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_laundry', 'tier': 'mid', 'title': '빨래하기', 'cuts': [
        {'cap': '더러운 옷을 모아요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' in a bright laundry room collecting colorful dirty '
            'clothes from the floor into a round laundry basket, a few socks and a striped shirt scattered, ' + STYLE},
        {'cap': '세제를 넣고 빨래해요', 'prompt':
            'Edit this clay diorama: the child is loading the colorful clothes into a white front-loading washing '
            'machine and pouring detergent from a plain bottle into the detergent drawer, soft bubbles around. ' + EDIT_SUFFIX},
        {'cap': '옷을 널어 말려요', 'prompt':
            'Edit this clay diorama: the child is outside on a sunny balcony hanging the clean colorful clothes with '
            'clothespins on a clothesline, the gentle sun shining, a soft breeze. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_letter', 'tier': 'mid', 'title': '할아버지께 편지', 'cuts': [
        {'cap': '종이에 편지를 써요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' sitting at a small wooden table writing a letter on a '
            'sheet of cream paper with a fluffy pencil, the paper shows only simple wavy scribble lines and a small '
            'heart drawing (no readable letters), a plain envelope and crayons beside, ' + STYLE},
        {'cap': '봉투에 넣어요', 'prompt':
            'Edit this clay diorama: the child is sliding the folded letter into a pastel pink envelope and pressing '
            'a small heart sticker to seal it, same table and crayons. ' + EDIT_SUFFIX},
        {'cap': '우체통에 넣어요', 'prompt':
            'Edit this clay diorama: the child stands on tiptoe on a sunny street corner putting the pink envelope '
            'into the slot of a red clay postbox (plain postbox with no letters or numbers). ' + EDIT_SUFFIX},
    ]},

    # ---------------- HARD ----------------
    {'id': 'st_tomato', 'tier': 'hard', 'title': '토마토 키우기', 'cuts': [
        {'cap': '화분에 흙을 담고 씨앗을 심어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' on a sunny balcony filling a terracotta flowerpot with '
            'soft brown soil and dropping tiny seeds into the soil, a small hand trowel and a plain seed pouch with '
            'no text beside, potted plants and blue sky behind, ' + STYLE},
        {'cap': '매일 물을 주며 기다려요', 'prompt':
            'Edit this clay diorama: a small green tomato sprout with two leaves is growing in the terracotta pot, '
            'the child waters it with a small green watering can, warm sunshine, same balcony. ' + EDIT_SUFFIX},
        {'cap': '토마토가 빨갛게 익어요', 'prompt':
            'Edit this clay diorama: the tomato plant is now tall and leafy with several glossy round red tomatoes '
            'hanging on the vine in the same terracotta pot, the child smiles and points at the tomatoes, same '
            'balcony. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_paper_plane', 'tier': 'hard', 'title': '종이비행기', 'cuts': [
        {'cap': '종이를 반으로 접어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' at a wooden table folding a white sheet of paper in '
            'half with both hands, the paper has a neat crease line and no writing, colored pencils and a small '
            'stack of paper beside, ' + STYLE},
        {'cap': '날개를 양쪽으로 접어요', 'prompt':
            'Edit this clay diorama: the child is folding the paper into a paper airplane shape, wings folded on '
            'both sides, the white paper plane taking shape in the child\'s hands, same table. ' + EDIT_SUFFIX},
        {'cap': '위에서 날려 보내요', 'prompt':
            'Edit this clay diorama: the child is standing on a green grassy hill throwing the finished white paper '
            'airplane into the bright blue sky, the plane gliding with a soft white trail, clouds and small '
            'flowers on the hill. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_sunflower', 'tier': 'hard', 'title': '해바라기 키우기', 'cuts': [
        {'cap': '화분에 씨앗을 심어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' in a sunny garden planting a striped sunflower seed '
            'into a big round terracotta pot filled with soil, a small watering can beside, green grass and a wooden '
            'fence behind, ' + STYLE},
        {'cap': '싹에 물을 주고 잡초를 뽑아요', 'prompt':
            'Edit this clay diorama: a tall green sunflower sprout is growing in the pot, the child pours water from '
            'the small watering can with one hand and pulls a tiny green weed with the other hand, same garden and '
            'pot. ' + EDIT_SUFFIX},
        {'cap': '해바라기가 활짝 피어요', 'prompt':
            'Edit this clay diorama: the sunflower is now very tall with a big bright yellow flower head with a brown '
            'center and green leaves in the same pot, the child looks up at it happily, warm sun in the sky. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_school_prep', 'tier': 'hard', 'title': '학교 준비', 'cuts': [
        {'cap': '가방을 열고 책을 꺼내요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' at a tidy desk opening a colorful backpack and taking '
            'out a few books and a notebook, a pencil case and a desk lamp beside, bright study room, ' + STYLE},
        {'cap': '오늘 배운 공책에 숙제를 써요', 'prompt':
            'Edit this clay diorama: the child is sitting at the desk writing in an open notebook with a pencil, the '
            'notebook shows simple lines and a small star and heart doodle (no readable letters), books stacked '
            'beside. ' + EDIT_SUFFIX},
        {'cap': '다 마치고 가방에 챙겨요', 'prompt':
            'Edit this clay diorama: the child is putting the notebook and pencil case back into the colorful '
            'backpack, the desk is tidy, the child smiles with satisfaction. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_brush_teeth', 'tier': 'hard', 'title': '이 닦기', 'cuts': [
        {'cap': '칫솔에 치약을 짜요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' at a pastel bathroom sink squeezing a small pea-sized '
            'dot of toothpaste from a plain tube (no label) onto a colorful toothbrush, a cup and a round mirror '
            'beside, ' + STYLE},
        {'cap': '이를 위아래로 꼼꼼히 닦아요', 'prompt':
            'Edit this clay diorama: the child is brushing teeth with the toothbrush, white foam around the mouth, a '
            'big happy smile, looking in the bathroom mirror, same sink. ' + EDIT_SUFFIX},
        {'cap': '물에 헹구고 냉큼 뱉어요', 'prompt':
            'Edit this clay diorama: the child is rinsing the mouth with a cup of water and spitting the foam into '
            'the sink, then showing clean sparkling teeth with a big smile, same bathroom. ' + EDIT_SUFFIX},
    ]},
    {'id': 'st_birthday', 'tier': 'hard', 'title': '생일 축하', 'cuts': [
        {'cap': '풍선을 불어요', 'prompt':
            'cute 3D polymer clay diorama scene: ' + CHILD + ' in a festive party room blowing up a bright balloon, '
            'colorful balloons floating around, plain paper bunting flags in solid colors (no letters) on the wall, '
            'a table with plates in the background, ' + STYLE},
        {'cap': '케이크에 촛불을 켜요', 'prompt':
            'Edit this clay diorama: the child is lighting the candles on a pretty round birthday cake on the party '
            'table, three small candles with tiny warm flames (no numbers on the cake), colorful balloons behind, '
            'same party room. ' + EDIT_SUFFIX},
        {'cap': '촛불을 끄고 축하해요', 'prompt':
            'Edit this clay diorama: the child is blowing out the three small candles with little curls of smoke, a '
            'smiling adult claps behind, colorful confetti and balloons fill the same party room. ' + EDIT_SUFFIX},
    ]},
]

# ---------------------------------------------------------------------------
# 2순위: 생활 안전 O/X (36장)
#   정답(O/X)이 드러나는 빨간 X · 초록 O · 글자 · 숫자를 그림에 넣지 않는다.
# ---------------------------------------------------------------------------
SAFETY = [
    # ---------------- EASY 12 ----------------
    {'id': 'sf_cross_green', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a cute clay child raises one hand high and walks calmly across a white-striped crosswalk, a traffic light '
        'beside showing a glowing green light, a friendly clay car waiting behind the stop line, sunny street with '
        'trees, ' + SAFETY_STYLE},
    {'id': 'sf_cross_red', 'tier': 'easy', 'answer': 'X', 'prompt':
        'a cute clay child runs quickly onto the crosswalk while the traffic light beside shows a glowing red light, '
        'a clay car stopping close by with a surprised driver, sunny street with trees, ' + SAFETY_STYLE},
    {'id': 'sf_seatbelt', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a cute clay child sits happily on a car seat and clicks a seatbelt buckle, the seatbelt strap across the '
        'chest, soft pastel car interior, window showing green trees, ' + SAFETY_STYLE},
    {'id': 'sf_helmet', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a cute clay child wearing a rounded colorful bicycle helmet and knee pads rides a small clay bicycle along '
        'a sunny park path, trees and flowers beside, ' + SAFETY_STYLE},
    {'id': 'sf_car_hide', 'tier': 'easy', 'answer': 'X', 'prompt':
        'a cute clay child crouches and hides behind a parked clay car in a parking lot, peeking out from the back '
        'bumper, the car is large in the foreground, pastel parking lot, ' + SAFETY_STYLE},
    {'id': 'sf_wet_outlet', 'tier': 'easy', 'answer': 'X', 'prompt':
        'a cute clay child with dripping wet hands reaches to touch a wall electrical outlet in a bathroom, water '
        'droplets falling from the fingers, a sink and a towel behind, ' + SAFETY_STYLE},
    {'id': 'sf_hot_pot', 'tier': 'easy', 'answer': 'X', 'prompt':
        'a cute clay child reaches with bare hands to grab the handle of a steaming hot pot on a kitchen stove, '
        'white steam rising from the pot, soft kitchen background, ' + SAFETY_STYLE},
    {'id': 'sf_wet_floor', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a cute clay child walks slowly and carefully on a wet shiny bathroom floor with arms stretched out for '
        'balance, a small puddle on the tiles, careful gentle face, towel on the rack, ' + SAFETY_STYLE},
    {'id': 'sf_window_lean', 'tier': 'easy', 'answer': 'X', 'prompt':
        'a cute clay child leans far out over the railing of an open high apartment window looking down, the city '
        'far below, curtains beside the window, ' + SAFETY_STYLE},
    {'id': 'sf_medicine', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a friendly clay adult hands one spoonful of medicine to a cute clay child, the child receives it politely '
        'with a small cup of water, a medicine bottle with no label, cozy pastel room, ' + SAFETY_STYLE},
    {'id': 'sf_look_both', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a cute clay child stands at the edge of a crosswalk and looks carefully to the left and right before '
        'crossing, one hand shading the eyes, soft pastel street with a traffic light, ' + SAFETY_STYLE},
    {'id': 'sf_lifeguard', 'tier': 'easy', 'answer': 'O', 'prompt':
        'a cute clay child wearing a colorful swim ring plays in shallow pool water near a smiling lifeguard sitting '
        'on a tall white lifeguard chair holding a whistle, bright sunny pool, ' + SAFETY_STYLE},

    # ---------------- MID 12 ----------------
    {'id': 'sf_elevator_hand', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child sticks a hand between closing elevator doors to hold them, the metal doors half closed, '
        'elevator lobby with a plain button panel (no numbers), ' + SAFETY_STYLE},
    {'id': 'sf_escalator_run', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child runs and jumps down the steps of an escalator, arms out, the handrail beside, shopping '
        'mall background, a few clay shoppers watching, ' + SAFETY_STYLE},
    {'id': 'sf_escalator_hold', 'tier': 'mid', 'answer': 'O', 'prompt':
        'a cute clay child stands still on an escalator step holding the black handrail with both hands, smiling '
        'calmly, shopping mall background, ' + SAFETY_STYLE},
    {'id': 'sf_follow_stranger', 'tier': 'mid', 'answer': 'O', 'prompt':
        'a cute clay child stands close to a friendly kindergarten teacher and points toward a stranger standing far '
        'away in the background who is waving, the child stays safely with the teacher, sunny park or schoolyard, '
        + SAFETY_STYLE},
    {'id': 'sf_stranger_candy', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a stranger\'s hand from the side of the frame holds out a big colorful wrapped candy to a cute clay child, '
        'the child reaches out and is about to put the candy in the mouth, park path, ' + SAFETY_STYLE},
    {'id': 'sf_pool_warmup', 'tier': 'mid', 'answer': 'O', 'prompt':
        'a cute clay child wearing a swimsuit and goggles does stretching warm-up exercises with arms raised beside '
        'a blue swimming pool, poolside tiles and lane rope, ' + SAFETY_STYLE},
    {'id': 'sf_deep_water', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child without a life jacket steps into deep swimming pool water that reaches the chest, the '
        'deep blue pool end, a life jacket hanging on a chair far behind, ' + SAFETY_STYLE},
    {'id': 'sf_dog_rush', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child runs fast with arms stretched out toward an unfamiliar small clay dog, mouth open calling '
        'loudly, the dog looks startled and backs away, park path, ' + SAFETY_STYLE},
    {'id': 'sf_dog_permission', 'tier': 'mid', 'answer': 'O', 'prompt':
        'a cute clay child asks a smiling dog owner holding a leash with hands together politely, a calm friendly '
        'clay dog sits beside the owner waiting, sunny park, ' + SAFETY_STYLE},
    {'id': 'sf_slide_back', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child climbs up the shiny slide chute from the bottom backwards on hands and feet, another '
        'child waits at the top of the playground slide, sunny park, ' + SAFETY_STYLE},
    {'id': 'sf_knife_play', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child in a kitchen holds a kitchen knife and waves it around playfully like a toy, a cutting '
        'board and vegetables on the counter, ' + SAFETY_STYLE},
    {'id': 'sf_stairs_run', 'tier': 'mid', 'answer': 'X', 'prompt':
        'a cute clay child runs down the stairs too fast, one foot in the air and body leaning forward, not holding '
        'the railing, bright home hallway, ' + SAFETY_STYLE},

    # ---------------- HARD 12 ----------------
    {'id': 'sf_fire_low', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child crawls low on the floor covering nose and mouth with a wet cloth towel, soft light gray '
        'smoke drifting near the ceiling and a small gentle flame far in the background of a room, calm brave face, '
        + SAFETY_STYLE},
    {'id': 'sf_fire_elevator', 'tier': 'hard', 'answer': 'X', 'prompt':
        'a cute clay child steps into an open elevator in a building hallway while soft gray smoke gathers at the '
        'ceiling and a small orange flame is far down the hall, no signs or letters, ' + SAFETY_STYLE},
    {'id': 'sf_quake_desk', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child crouches under a sturdy classroom desk and covers the head with both arms, a tilting '
        'pencil cup and a slightly shaky classroom, books on shelves, ' + SAFETY_STYLE},
    {'id': 'sf_quake_window', 'tier': 'hard', 'answer': 'X', 'prompt':
        'a cute clay child climbs onto a windowsill and opens the window to jump out, a classroom desk behind, the '
        'room slightly shaking, sky and trees outside, ' + SAFETY_STYLE},
    {'id': 'sf_119_call', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child with a small bandage on the knee holds a phone to the ear with a hopeful face, a friendly '
        'ambulance with soft flashing light arrives on the street outside the window, the phone screen is blank '
        'with no numbers, ' + SAFETY_STYLE},
    {'id': 'sf_prank_119', 'tier': 'hard', 'answer': 'X', 'prompt':
        'a cute clay child laughs and giggles while holding a phone to the ear as a joke, lying on a cozy sofa, the '
        'phone screen is blank with no numbers, living room, ' + SAFETY_STYLE},
    {'id': 'sf_broken_glass', 'tier': 'hard', 'answer': 'X', 'prompt':
        'a cute clay child picks up sharp broken glass pieces from the floor with bare hands, scattered glass shards '
        'and a broken cup on the kitchen floor, no blood, ' + SAFETY_STYLE},
    {'id': 'sf_gas_switch', 'tier': 'hard', 'answer': 'X', 'prompt':
        'a cute clay child reaches up to flip a light switch on the kitchen wall, a gas stove with a pot behind, a '
        'small pale wisp suggesting a gas smell, no text, ' + SAFETY_STYLE},
    {'id': 'sf_gas_window', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child opens a large kitchen window wide and calls out to an adult standing outside, the gas '
        'stove is behind, a gentle breeze and fresh air, ' + SAFETY_STYLE},
    {'id': 'sf_bathtub_drain', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child after a bath sits on the edge of a small bathtub drying the feet with a soft towel, the '
        'bathtub drain plug is closed and the faucet is off, a few bubbles in the tub, ' + SAFETY_STYLE},
    {'id': 'sf_exit_sign', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child points at and follows a plain green emergency exit sign on a hallway wall that shows only '
        'a simple white running figure pictogram and no letters, an exit door below, ' + SAFETY_STYLE},
    {'id': 'sf_fire_stairs', 'tier': 'hard', 'answer': 'O', 'prompt':
        'a cute clay child walks calmly down a stairwell using the stairs to evacuate, soft light smoke far behind '
        'in the hallway, one hand on the railing, an open stairwell door, ' + SAFETY_STYLE},
]

# ---------------------------------------------------------------------------
# 3순위: 크기 비교 놀이 — 클레이 미적용 변형(색깔별 사물 1장)
#   키: size_<kind>_<hex>  (hex 소문자·# 제거)
# ---------------------------------------------------------------------------
SIZE_COLOR_NAMES = {
    'f28c6b': 'coral orange-red', '8ecae6': 'sky blue', 'f3c21f': 'sunny yellow',
    'f06fa8': 'pink', '8b5cf6': 'purple', 'f08a24': 'orange',
    '3b82d6': 'blue', '3fa65a': 'green',
}

SIZE_SUBJECTS = {
    'balloon': 'a single cute clay balloon with a small knot and a short string',
    'star': 'a single cute plump clay five-pointed star',
    'flower': 'a single cute clay flower with five round petals, a yellow center and a short green stem',
    'icecream': 'a single cute clay ice cream cone with one big round scoop',
    'ball': 'a single cute clay ball with a soft curved stripe',
    'pencil': 'a single cute clay pencil lying horizontally with a sharpened wooden tip on the right and a pink eraser on the left',
    'ribbon': 'a single cute clay ribbon lying horizontally in a gentle wavy curve',
    'tower': 'a single cute clay block tower of three stacked blocks with a small triangle roof on top',
    'tree': 'a single cute clay tree with a round bumpy canopy and a brown trunk',
}

# (kind, hex) — 데이터 toddler-play-data.js 의 색상과 일치
SIZE_ITEMS = [
    ('balloon', 'f28c6b'), ('balloon', '8ecae6'), ('balloon', 'f3c21f'),
    ('star', 'f3c21f'), ('star', 'f06fa8'), ('star', '8b5cf6'),
    ('flower', 'f06fa8'), ('flower', '8b5cf6'),
    ('icecream', 'f08a24'), ('icecream', '3b82d6'),
    ('ball', '3b82d6'), ('ball', '3fa65a'),
    ('pencil', 'f3c21f'), ('pencil', 'f08a24'), ('pencil', '8b5cf6'), ('pencil', '3fa65a'),
    ('ribbon', 'f06fa8'), ('ribbon', '8b5cf6'), ('ribbon', '3b82d6'),
    ('tower', '3b82d6'), ('tower', '3fa65a'), ('tower', 'f08a24'),
    ('tree', '3fa65a'), ('tree', 'f08a24'),
]


def size_key(kind, hexv):
    return 'size_%s_%s' % (kind, hexv.lower().lstrip('#'))


def size_prompt(kind, hexv):
    subj = SIZE_SUBJECTS[kind]
    color = SIZE_COLOR_NAMES.get(hexv.lower().lstrip('#'), hexv)
    return 'cute 3D polymer clay object: %s in %s clay, %s' % (subj, color, SIZE_STYLE)


def size_items():
    return [{'key': size_key(k, h), 'kind': k, 'hex': h, 'prompt': size_prompt(k, h)} for k, h in SIZE_ITEMS]


def story_jobs():
    """생성 순서대로 story 작업 목록을 돌려준다 (easy→mid→hard, 이야기별 cut0→cut1→cut2)."""
    order = {'easy': 0, 'mid': 1, 'hard': 2}
    jobs = []
    for st in sorted(STORY, key=lambda s: order.get(s['tier'], 9)):
        for ci, cut in enumerate(st['cuts']):
            jobs.append({
                'group': 'story', 'tier': st['tier'], 'id': st['id'], 'index': ci,
                'key': '%s_%d' % (st['id'], ci), 'file': '%s_%d.png' % (st['id'], ci),
                'cap': cut['cap'], 'prompt': cut['prompt'],
                'edit_from': ('%s_0.png' % st['id']) if ci > 0 else None,
            })
    return jobs


def safety_jobs():
    order = {'easy': 0, 'mid': 1, 'hard': 2}
    jobs = []
    for s in sorted(SAFETY, key=lambda x: order.get(x['tier'], 9)):
        jobs.append({
            'group': 'safety', 'tier': s['tier'], 'id': s['id'], 'index': 0,
            'key': s['id'], 'file': s['id'] + '.png', 'prompt': s['prompt'],
            'edit_from': None,
        })
    return jobs


def size_jobs():
    return [{
        'group': 'size', 'tier': 'easy', 'id': it['key'], 'index': 0,
        'key': it['key'], 'file': it['key'] + '.png', 'prompt': it['prompt'], 'edit_from': None,
    } for it in size_items()]


if __name__ == '__main__':
    sj = story_jobs()
    sf = safety_jobs()
    sz = size_jobs()
    print('story jobs:', len(sj), 'safety jobs:', len(sf), 'size jobs:', len(sz))
    print('first story job:', sj[0]['key'], '| first safety:', sf[0]['key'], '| first size:', sz[0]['key'])
