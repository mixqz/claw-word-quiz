# -*- coding: utf-8 -*-
"""말랑 낱말 퀴즈 v1.1 — 검증된 100낱말 원장(원천 데이터) 및 빌드 도구.

이 파일을 돌리면:
  1) mini-apps/clay-word-quiz/docs/words-v11.json 에 100개 항목 JSON을 쓴다.
  2) mini-apps/clay-word-quiz-tools/questions_literal.js.txt 에 JS 배열 리터럴을 쓴다.
  3) mini-apps/clay-word-quiz/imgdata-1..3.js 를 360px WebP q72로 다시 만든다.
"""
import io
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
IMG_ARCHIVE = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-images')
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')

# (id, level, cat, answer, wrong, rule, tip, sentence, cardType)
ITEMS = [
    # ================= 쉬움 (34) =================
    ('ant', 'easy', 'vowel', '개미', '게미', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로는 잘 구분이 안 돼요. '개미'는 '개'로 시작하는 낱말 모양을 통째로 기억해요.",
     '땅 위를 부지런히 기어 다니는 ___를 보았어요.', 'image'),
    ('pig', 'easy', 'vowel', '돼지', '되지', '한글 맞춤법 · ㅙ 낱말 모양',
     "돼지의 '돼'는 'ㅙ'를 써요. '왜·쇄·돼'처럼 'ㅙ'가 들어간 낱말 모양으로 기억해요.",
     '꿀꿀! 농장에서 ___가 배부르게 먹고 있어요.', 'image'),
    ('leaf_tree', 'easy', 'sai', '나뭇잎', '나문잎', '한글 맞춤법 제30항 · 사이시옷',
     "'나무'와 '잎' 사이에 'ㅅ'을 넣어 '나뭇잎'이에요. [나문닙]처럼 소리가 나도 글자는 '나무+ㅅ+잎'이에요.",
     '가을이 되니 나무에서 ___이 하나씩 떨어졌어요.', 'image'),
    ('turtle', 'easy', 'batchim', '거북이', '거부기', "받침 밝혀 적기 · '거북+이'",
     "'거북'에 '이'가 붙어 '거북이'예요. [거부기]처럼 들려도 '거북'의 받침 'ㄱ'을 그대로 써요.",
     '느릿느릿 걸어가는 ___를 바라보았어요.', 'image'),
    ('rainbow', 'easy', 'vowel', '무지개', '무지게', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 잘 구분되지 않아요. '무지개'는 '개'로 끝나는 낱말 모양을 통째로 기억해요.",
     '비가 그친 하늘에 일곱 빛깔 ___가 떴어요.', 'image'),
    ('rabbit', 'easy', 'tense', '토끼', '토기', '한글 맞춤법 제5항 · 된소리',
     "'토끼'는 두 모음 사이에서 세게 나는 소리라 된소리 'ㄲ'으로 적어요. '토기'는 다른 뜻의 낱말이에요.",
     '깡충깡충 뛰어가는 ___가 당근을 먹어요.', 'image'),
    ('flower', 'easy', 'batchim', '꽃', '꼳', "받침 밝혀 적기 · 받침 'ㅊ'",
     "'꽃'의 받침은 'ㅊ'이에요. [꼳]처럼 들려도 꽃잎, 꽃병은 언제나 '꽃'으로 적어요.",
     '봄이 오면 화분마다 예쁜 ___이 피어요.', 'image'),
    ('sun', 'easy', 'vowel', '해', '헤', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. 하늘에 뜬 둥근 낱말은 '해'로 기억해요. '헤'는 '헤어지다'에 써요.",
     '아침에 하늘에서 빛나는 ___가 떠올랐어요.', 'image'),
    ('eraser', 'easy', 'vowel', '지우개', '지우게', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'지우다'에 '-개'가 붙어 '지우개'예요. '개'는 도구를 만드는 말이에요.",
     '연필로 잘못 쓴 글씨를 ___로 지웠어요.', 'image'),
    ('toothbrush', 'easy', 'sai', '칫솔', '치솔', '한글 맞춤법 제30항 · 사이시옷',
     "'이(齒)'와 '솔' 사이에 'ㅅ'을 넣어 '칫솔'이에요.",
     '양치할 때 ___에 치약을 묻혀요.', 'image'),
    ('swing', 'easy', 'vowel', '그네', '그내', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. 나무에 매달린 '그네'는 '그+네' 모양으로 기억해요.",
     '공원에서 ___를 앞뒤로 힘껏 흔들었어요.', 'image'),
    ('square_shape', 'easy', 'vowel', '네모', '내모', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'네모'는 '네'로 시작해요. '네모, 세모'를 함께 짝으로 기억해요.",
     '네 각이 반듯한 ___ 모양을 그렸어요.', 'image'),
    ('triangle_shape', 'easy', 'vowel', '세모', '새모', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'세모'는 '세'로 시작해요. '네모, 세모'를 함께 짝으로 기억해요.",
     '뾰족한 ___ 모양 조각을 찾았어요.', 'image'),
    ('shrimp', 'easy', 'vowel', '새우', '세우', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "바다에서 껍질이 딱딱한 '새우'는 '새'로 시작해요. '세우'는 '세우다'의 '세우'예요.",
     '바다 모래 위에서 ___가 꼬리를 살랑였어요.', 'image'),
    ('sparrow', 'easy', 'vowel', '참새', '참세', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'참새'는 '새'로 끝나요. '새'는 하늘을 나는 동물 이름이에요.",
     '울타리 위에 작은 ___가 앉아 지저귀어요.', 'image'),
    ('together', 'easy', 'batchim', '같이', '가치', '한글 맞춤법 제6항 · 구개음화',
     "'같다'에서 온 말이라 '같이'예요. [가치]처럼 들려도 '같'의 받침 'ㅌ'을 그대로 써요.",
     '우리 ___ 학교에 가요.', 'context'),
    ('sunrise', 'easy', 'batchim', '해돋이', '해도지', '한글 맞춤법 제6항 · 구개음화',
     "'해가 돋다'에 '-이'가 붙어 '해돋이'예요. [해도지]처럼 들려도 '돋'의 받침 'ㅌ'을 그대로 써요.",
     '새벽 바다에서 ___를 보려고 일찍 나왔어요.', 'image'),
    ('okay', 'easy', 'batchim', '괜찮아', '괜찬아', '겹받침 ㄶ · ㅎ 받침 밝혀 적기',
     "'괜찮다'의 'ㅎ'은 '아' 앞에서 소리가 안 나도 꼭 써요. [괜차나]처럼 들려도 '괜찮아'예요.",
     "동생이 넘어졌을 때 '___?' 하고 물었어요.", 'image'),
    ('good', 'easy', 'batchim', '좋아', '조아', 'ㅎ 받침 밝혀 적기',
     "'좋다'의 'ㅎ'은 모음 앞에서 소리가 안 나도 꼭 써요. [조아]처럼 들려도 '좋아'예요.",
     "친구가 내 그림을 보고 '정말 ___!' 하고 웃었어요.", 'image'),
    ('sit_hug', 'easy', 'pair', '앉다', '안다', '헷갈리는 쌍 · 앉다/안다',
     "'앉다'는 의자에 엉덩이를 대고 자리 잡는 거예요. '안다'는 팔로 꼭 껴안는 거예요.",
     '의자에 바르게 ___ 고개를 들었어요.', 'image'),
    ('runny_nose', 'easy', 'sai', '콧물', '코물', '한글 맞춤법 제30항 · 사이시옷',
     "'코'와 '물' 사이에 'ㅅ'을 넣어 '콧물'이에요. [콘물]처럼 소리가 나도 글자는 '코+ㅅ+물'이에요.",
     '감기에 걸려 ___이 줄줄 흘러요.', 'image'),
    ('lower_teeth', 'easy', 'sai', '아랫니', '아랜니', '한글 맞춤법 제30항 · 사이시옷',
     "'아래'와 '니' 사이에 'ㅅ'을 넣어 '아랫니'예요. [아랜니]처럼 소리가 나도 '아래+ㅅ+니'예요.",
     '웃을 때 ___가 보여요.', 'image'),
    ('eight', 'easy', 'batchim', '여덟', '여덜', '겹받침 ㄼ · 받침 밝혀 적기',
     "'여덟'은 겹받침 'ㄼ'을 써요. [여덜]처럼 들려도 '여덟'으로 적어요.",
     '숫자 일곱 다음은 ___이에요.', 'image'),
    ('wide', 'easy', 'batchim', '넓다', '널다', '겹받침 ㄼ · 받침 밝혀 적기',
     "'넓다'는 겹받침 'ㄼ'을 써요. [널따]처럼 들려도 '넓다'예요.",
     '우리 교실은 운동장처럼 ___.', 'image'),
    ('short', 'easy', 'batchim', '짧다', '짤다', '겹받침 ㄼ · 받침 밝혀 적기',
     "'짧다'는 겹받침 'ㄼ'을 써요. [짤따]처럼 들려도 '짧다'예요.",
     '토끼의 꼬리는 ___.', 'image'),
    ('price', 'easy', 'batchim', '값', '갑', '겹받침 ㅄ · 받침 밝혀 적기',
     "'값'은 겹받침 'ㅄ'을 써요. [갑]처럼 들려도 물건의 '값'은 '값'으로 적어요.",
     '가게에 붙은 물건의 ___을 확인했어요.', 'image'),
    ('done', 'easy', 'morph', '됐다', '됬다', "어미 '-었-' · '되었'의 준말",
     "'되다'에 '-었다'가 붙으면 '되었다'예요. 그 준말이 '됐다'! '되+었→됐'으로 기억해요.",
     "숙제를 다 끝내니 '___!' 하고 기뻤어요.", 'image'),
    ('did', 'easy', 'morph', '했어요', '햇어요', "과거 어미 '-었-'",
     "지난 일을 말할 때는 '했어요'처럼 'ㅆ' 받침을 써요. '하다+었어요→했어요'예요.",
     '어제 친구와 함께 그림을 ___.', 'context'),
    ('went', 'easy', 'morph', '갔다', '갓다', "과거 어미 '-었-'",
     "지난 일을 말할 때는 '갔다'처럼 'ㅆ' 받침을 써요. '가다+었다→갔다'예요.",
     '주말에 할머니 댁에 ___.', 'context'),
    ('stairs', 'easy', 'vowel', '계단', '게단', '표준어 · ㅖ 낱말 모양',
     "'계단'은 [계단/게단] 둘 다로 읽지만, 글자는 '계'로 적어요.",
     '층층이 놓인 ___을 한 칸씩 올라갔어요.', 'image'),
    ('sweater', 'easy', 'loan', '스웨터', '스웨타', "외래어 표기법 · ㅞ와 어말 '터'",
     "외래어 '스웨터'는 'ㅞ'를 쓰고, 끝을 '타'가 아니라 '터'로 적어요.",
     '추운 날 따뜻한 ___를 입었어요.', 'image'),
    ('backyard', 'easy', 'tense', '뒤뜰', '뒤들', '한글 맞춤법 제5항 · 된소리',
     "'뒤뜰'의 '뜰'은 된소리 'ㄸ'으로 적어요. 마당을 뜻하는 '뜰'을 그대로 살린 '뒤+뜰'이에요.",
     '우리 집 ___에 작은 채소밭이 있어요.', 'image'),
    ('not_do', 'easy', 'morph', '안 돼요', '않 돼요', "한글 맞춤법 · '안'과 '않-'",
     "'안 돼요'는 '하면 안 된다'는 뜻이라 '안'을 써요. '않-'은 '먹지 않다'처럼 '-다'가 붙을 때 써요.",
     '공원에서 꽃을 꺾으면 ___.', 'context'),
    ('will_do', 'easy', 'tense', '할게', '할께', '한글 맞춤법 제5항 · ㄹ 뒤 된소리 안 씀',
     "'할게'는 'ㄹ' 받침 뒤라 세게 나도 된소리로 적지 않아요. '줄게, 갈게'도 모두 '게'예요.",
     '내가 이 상자를 옮겨 ___.', 'context'),

    # ================= 보통 (33) =================
    ('celebrity', 'medium', 'morph', '연예인', '연애인', '한자어 의미 구별 · 예(藝) vs 애(愛)',
     "가수나 배우처럼 재주를 펼치는 사람은 '예(藝)'를 써서 '연예인'이에요. '연애'는 사랑한다는 뜻이에요.",
     '텔레비전에 나오는 ___를 보러 갔어요.', 'image'),
    ('stew', 'medium', 'vowel', '찌개', '찌게', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. '찌개'는 '개'로 끝나는 음식 이름으로 기억해요. 김치찌개, 된장찌개도 모두 '찌개'예요.",
     '점심으로 보글보글 끓는 ___를 먹었어요.', 'image'),
    ('tteokbokki', 'medium', 'tense', '떡볶이', '떡뽁이', "한글 맞춤법 제19항 · '볶-' 밝혀 적기",
     "'볶다'의 '볶'을 그대로 살려 '떡볶이'예요. 받침 'ㄲ'을 'ㅇ'으로 바꾸어 '뽁'이라고 쓰지 않아요.",
     '학교 앞 분식집에서 매콤한 ___를 사 먹었어요.', 'image'),
    ('pillow', 'medium', 'vowel', '베개', '베게', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'베다'(머리를 대다)에 '-개'가 붙어 '베개'예요. '개'는 도구를 만드는 말이에요.",
     '잘 때 머리 밑에 ___를 대고 누워요.', 'image'),
    ('teacher', 'medium', 'vowel', '선생님', '선셍님', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'선생(先生)'의 '생'은 '날 생(生)'이에요. '선생'을 통째로 기억하고 뒤에 '님'을 붙여요.",
     '칠판 앞에서 우리를 가르쳐 주시는 ___께 인사했어요.', 'image'),
    ('frog', 'medium', 'vowel', '개구리', '게구리', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 잘 구분되지 않아요. '개구리'는 '개'로 시작하는 낱말 모양을 통째로 기억해요.",
     '연못가에서 폴짝폴짝 뛰는 ___를 보았어요.', 'image'),
    ('zebra', 'medium', 'batchim', '얼룩말', '얼룽말', "비음화 · 받침 'ㄱ'이 'ㅇ'으로 날 때",
     "'얼룩'의 받침 'ㄱ'이 'ㅁ' 앞에서 [ㅇ]으로 들려도 글자는 '얼룩'이에요. '얼룩얼룩'에서 온 '얼룩말'이에요.",
     '검은 줄무늬가 있는 ___가 풀을 먹어요.', 'image'),
    ('snail', 'medium', 'vowel', '달팽이', '달펭이', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'달팽이'는 '팽'을 통째로 기억해요. '펭'은 '펭귄'에 써요.",
     '비 온 뒤 길가에서 느릿느릿 기어가는 ___를 보았어요.', 'image'),
    ('tadpole', 'medium', 'vowel', '올챙이', '올쳉이', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'올챙이'의 '챙'은 '챙기다'의 '챙'과 같은 글자예요. '올챙이'를 통째로 기억해요.",
     '작은 방울처럼 생긴 ___가 헤엄쳐 다녀요.', 'image'),
    ('cicada', 'medium', 'vowel', '매미', '메미', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. 여름에 맴맴 우는 '매미'는 '매'로 시작하는 낱말 모양으로 기억해요.",
     '여름 저녁 나무에서 ___가 맴맴 울어요.', 'image'),
    ('seagull', 'medium', 'vowel', '갈매기', '갈메기', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'갈매기'는 '매'로 기억해요. '메기'는 물고기 이름이에요.",
     '바닷가를 날아다니는 ___를 바라보았어요.', 'image'),
    ('whale', 'medium', 'vowel', '고래', '고레', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. '고래'는 '래'로 끝나는 낱말 모양으로 통째로 기억해요.",
     '바다에서 물을 뿜어 올리는 ___를 보았어요.', 'image'),
    ('rooster', 'medium', 'batchim', '닭', '닥', '겹받침 ㄺ · 받침 밝혀 적기',
     "'닭'은 겹받침 'ㄺ'을 써요. [닥]처럼 들려도 '닭'이에요. '닭고기'의 '닭'도 그대로예요.",
     '아침마다 울어 대는 ___을 보았어요.', 'image'),
    ('parrot', 'medium', 'vowel', '앵무새', '엥무새', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'앵무새'는 '앵'과 '새' 두 글자로 기억해요. '앵'은 '앵두'의 '앵'과 같은 글자예요.",
     '우리 말을 따라 하는 ___가 어깨에 앉았어요.', 'image'),
    ('oriental_melon', 'medium', 'vowel', '참외', '참웨', '표준어 · ㅚ 낱말 모양',
     "'참외'는 [참외]도 [참웨]도 읽지만, 글자는 '외'로 적어요.",
     '여름 과일 ___를 시원하게 잘라 먹었어요.', 'image'),
    ('cake', 'medium', 'loan', '케이크', '케잌', '외래어 표기법 · 어말 받침 없이',
     "외래어 '케이크'는 받침 없이 '크'로 끝나요. '케잌'처럼 받침을 넣지 않아요.",
     '생일 파티에 초가 꽂힌 ___가 나왔어요.', 'image'),
    ('juice', 'medium', 'loan', '주스', '쥬스', "외래어 표기법 · 'ㅈ+ㅠ' 쓰지 않기",
     "외래어 '주스'는 'ㅈ+ㅜ'예요. '쥬'처럼 'ㅈ' 밑에 'ㅠ'를 쓰지 않아요.",
     '오렌지를 짜서 시원한 ___를 만들었어요.', 'image'),
    ('sausage', 'medium', 'loan', '소시지', '소세지', '외래어 표기법 · 소시지',
     "외래어 '소시지'는 끝을 '지'로 적어요. '세'가 아니라 '시'예요.",
     '빵 사이에 ___를 끼워 먹었어요.', 'image'),
    ('egg', 'medium', 'vowel', '계란', '게란', '표준어 · ㅖ 낱말 모양',
     "'계란'은 [계란/게란]으로 읽지만, 글자는 '계'로 적어요.",
     '후라이팬에 ___을 깨서 부쳤어요.', 'image'),
    ('forsythia', 'medium', 'vowel', '개나리', '게나리', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. '개나리'는 '개'로 시작하는 낱말 모양을 통째로 기억해요.",
     '양지바른 산기슭에 노란 ___가 활짝 피었어요.', 'image'),
    ('sunflower', 'medium', 'vowel', '해바라기', '헤바라기', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'해바라기'는 해를 닮은 꽃이라 '해'를 그대로 써요. '해'는 하늘의 해예요.",
     '키가 큰 ___가 해를 향해 피었어요.', 'image'),
    ('lightning', 'medium', 'vowel', '번개', '번게', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. '번개'는 '개'로 끝나는 낱말 모양으로 기억해요.",
     '하늘에서 반짝! ___가 번쩍였어요.', 'image'),
    ('dandelion', 'medium', 'vowel', '민들레', '민들래', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'민들레'는 '레'로 끝나요. '래'가 아니에요. 하얀 씨앗이 날아가는 꽃으로 기억해요.",
     '바람을 타고 ___의 하얀 씨앗이 날아갔어요.', 'image'),
    ('spoon', 'medium', 'batchim', '숟가락', '숫가락', "한글 맞춤법 제30항 · 사이시옷 'ㄷ' 받침",
     "'술+가락'에서 온 말이라 받침이 'ㅅ'이 아니라 'ㄷ'인 '숟가락'이에요.",
     '국물을 떠 먹을 ___를 하나 꺼내 주세요.', 'image'),
    ('chopsticks', 'medium', 'batchim', '젓가락', '젖가락', '한글 맞춤법 제30항 · 사이시옷',
     "'저(箸)+가락' 사이에 'ㅅ'을 넣어 '젓가락'이에요. 받침 'ㅅ'이에요.",
     '반찬을 집을 때 ___를 사용해요.', 'image'),
    ('clock', 'medium', 'vowel', '시계', '시게', '표준어 · ㅖ 낱말 모양',
     "'시계'는 [시계/시게]로 읽어도 글자는 '계'로 적어요.",
     '벽에 걸린 ___가 째깍째깍 움직여요.', 'image'),
    ('notebook', 'medium', 'vowel', '공책', '공첵', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'공책'의 '책'은 책을 뜻하는 글자예요. '책'으로 끝나는 낱말 모양으로 기억해요.",
     '수업 시간에 배운 것을 ___에 적었어요.', 'image'),
    ('insist', 'medium', 'batchim', '굳이', '구지', '한글 맞춤법 제6항 · 구개음화',
     "'굳다'에서 온 말이라 '굳이'예요. [구지]처럼 들려도 '굳'의 받침 'ㄷ'을 그대로 써요.",
     '날씨가 맑은데 ___ 우산을 챙겼어요.', 'context'),
    ('dislike', 'medium', 'batchim', '싫어', '실어', '겹받침 ㅀ · 받침 밝혀 적기',
     "'싫다'의 겹받침 'ㅀ'은 모음 앞에서 소리가 나지 않아도 꼭 써요. [시러]처럼 들려도 '싫어'예요.",
     '나는 매운 음식을 ___.', 'context'),
    ('many', 'medium', 'batchim', '많아', '마나', 'ㅎ 받침 밝혀 적기',
     "'많다'의 'ㅎ'은 모음 앞에서 소리가 안 나도 꼭 써요. [마나]처럼 들려도 '많아'예요.",
     '운동장에 친구가 ___.', 'context'),
    ('clear', 'medium', 'batchim', '맑다', '막다', '겹받침 ㄺ · 받침 밝혀 적기',
     "'맑다'는 겹받침 'ㄺ'을 써요. [막따]처럼 들려도 '맑다'예요.",
     '오늘 하늘은 구름 한 점 없이 ___.', 'context'),
    ('read', 'medium', 'batchim', '읽다', '익다', '겹받침 ㄺ · 받침 밝혀 적기',
     "'읽다'는 겹받침 'ㄺ'을 써요. [익따]처럼 들려도 '읽다'예요.",
     '도서관에서 재미있는 책을 ___.', 'context'),
    ('attach', 'medium', 'pair', '붙이다', '부치다', '헷갈리는 쌍 · 붙이다/부치다',
     "'붙이다'는 떨어지지 않게 '붙게 하다'예요. '부치다'는 편지를 보내거나 부채질할 때 써요.",
     '봉투에 우표를 ___.', 'context'),

    # ================= 어려움 (33) =================
    ('dishwashing', 'hard', 'morph', '설거지', '설겆이', "표준어 · '설거지'로 적기",
     "'설거지'는 받침 없이 '지'로 적어요. '설겆이'는 옛말이라 쓰지 않아요.",
     '저녁을 먹고 난 뒤 ___를 깔끔하게 했어요.', 'image'),
    ('calendar', 'hard', 'morph', '며칠', '몇일', "한글 맞춤법 · '며칠'이 원형",
     "'며칠'은 '몇+일'로 나누지 않아요. 날짜를 셀 때도 '며칠'이라고 써요.",
     '오늘이 ___인지 달력을 보았어요.', 'image'),
    ('fast_hourglass', 'hard', 'morph', '금세', '금새', "한글 맞춤법 · 준말 '금세'",
     "'금시에'가 줄어든 말이라 '금세'예요. '금새'라고 쓰지 않아요.",
     '약을 먹더니 ___ 나았어요.', 'image'),
    ('developer', 'hard', 'morph', '개발자', '계발자', '한자어 의미 구별 · 개발(開發)',
     "새로운 것을 만들어 내는 사람(앱·프로그램·기술 등)은 '개발자'예요. 재능을 깨울 땐 '계발'을 써요.",
     '새로운 앱을 만드는 ___를 꿈꾸어요.', 'image'),
    ('kkakdugi', 'hard', 'tense', '깍두기', '깍뚜기', '한글 맞춤법 제5항 다만 · 받침 뒤 된소리 안 씀',
     "'ㄱ' 받침 뒤에서는 세게 나도 된소리로 적지 않아요. 국수, 딱지, 갑자기처럼 '깍두기'예요.",
     '국밥에 ___를 넣어 먹었어요.', 'image'),
    ('leaf', 'hard', 'pair', '잎', '입', '헷갈리는 쌍 · 잎/입',
     "나무의 '잎'은 받침 'ㅍ'이에요. [입]처럼 들려도 '입'은 사람의 입이에요.",
     '초록 ___에 이슬방울이 맺혀 있어요.', 'image'),
    ('soil', 'hard', 'batchim', '흙', '흑', '겹받침 ㄺ · 받침 밝혀 적기',
     "'흙'은 겹받침 'ㄺ'을 써요. [흑]처럼 들려도 '흙'이에요.",
     '화분에 ___을 담고 씨앗을 심었어요.', 'image'),
    ('dried_persimmon', 'hard', 'batchim', '곶감', '곳감', "받침 'ㅈ' 밝혀 적기",
     "'곶감'은 받침 'ㅈ'이에요. '곳감'이 아니라 '곶감'으로 적어요.",
     '겨울 간식으로 달콤한 ___을 먹었어요.', 'image'),
    ('iron_pot', 'hard', 'batchim', '솥', '솟', "받침 'ㅌ' 밝혀 적기",
     "밥을 짓는 '솥'의 받침은 'ㅌ'이에요. [솓]처럼 들려도 '솥'이에요.",
     '부엌에서 커다란 ___에 밥을 지었어요.', 'image'),
    ('comb', 'hard', 'pair', '빗', '빛', '헷갈리는 쌍 · 빗/빛',
     "머리를 빗는 도구는 '빗', 반짝이는 것은 '빛'이에요. 받침이 'ㅅ'이면 머리 빗는 '빗'이에요.",
     '머리를 ___으로 가지런히 빗었어요.', 'image'),
    ('kitchen', 'hard', 'batchim', '부엌', '부억', "받침 'ㅋ' 밝혀 적기",
     "'부엌'의 받침은 'ㅋ'이에요. [부억]처럼 들려도 'ㅋ'을 살려 '부엌'으로 적어요.",
     '냄비에서 김이 모락모락 나는 ___으로 갔어요.', 'image'),
    ('grasshopper', 'hard', 'vowel', '메뚜기', '매뚜기', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "ㅐ와 ㅔ는 소리로 구분되지 않아요. '메뚜기'는 '메'로 시작하는 낱말 모양으로 기억해요.",
     '논두렁에서 폴짝 뛰는 ___를 잡았어요.', 'image'),
    ('kangaroo', 'hard', 'vowel', '캥거루', '켕거루', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'캥거루'는 '캥'으로 시작하는 낱말 모양을 통째로 기억해요.",
     '배 주머니에 새끼를 넣은 ___가 폴짝 뛰어요.', 'image'),
    ('penguin', 'hard', 'vowel', '펭귄', '팽귄', '한글 맞춤법 · ㅐ/ㅔ 낱말 모양',
     "'펭귄'은 '펭'으로 시작해요. '팽'은 '달팽이'에 써요.",
     '뒤뚱뒤뚱 걷는 ___가 얼음 위에 서 있어요.', 'image'),
    ('crab', 'hard', 'pair', '게', '개', '헷갈리는 쌍 · 게/개',
     "바다에서 옆으로 걷는 동물은 '게'예요. '개'는 멍멍 짖는 동물이에요.",
     '바닷가 모래 위로 ___가 옆으로 걸어가요.', 'image'),
    ('sand', 'hard', 'pair', '모래', '모레', '헷갈리는 쌍 · 모래/모레',
     "바닷가의 알갱이는 '모래'예요. '모레'는 내일을 뜻하는 말이에요.",
     '해변에 쌓인 고운 ___로 성을 쌓았어요.', 'image'),
    ('beach', 'hard', 'sai', '바닷가', '바다가', '한글 맞춤법 제30항 · 사이시옷',
     "'바다'와 '가' 사이에 'ㅅ'을 넣어 '바닷가'예요.",
     '여름휴가 때 가족과 ___로 놀러 갔어요.', 'image'),
    ('raindrop', 'hard', 'sai', '빗방울', '비방울', '한글 맞춤법 제30항 · 사이시옷',
     "'비'와 '방울' 사이에 'ㅅ'을 넣어 '빗방울'이에요.",
     '창문에 ___이 또르르 맺혔어요.', 'image'),
    ('soap_bubble', 'hard', 'sai', '비눗방울', '비누방울', '한글 맞춤법 제30항 · 사이시옷',
     "'비누'와 '방울' 사이에 'ㅅ'을 넣어 '비눗방울'이에요.",
     '둥실둥실 하늘로 날아가는 ___를 불었어요.', 'image'),
    ('candle_flame', 'hard', 'sai', '촛불', '초불', '한글 맞춤법 제30항 · 사이시옷',
     "'초'와 '불' 사이에 'ㅅ'을 넣어 '촛불'이에요.",
     '생일 케이크 위에 ___이 반짝였어요.', 'image'),
    ('chocolate', 'hard', 'loan', '초콜릿', '초코렛', '외래어 표기법 · 초콜릿',
     "달콤한 '초콜릿'은 끝을 '릿'으로 적어요. '렛'이 아니에요.",
     '간식으로 달콤한 ___을 한 조각 먹었어요.', 'image'),
    ('sandwich', 'hard', 'vowel', '샌드위치', '센드위치', '외래어 표기법 용례 · ㅐ 낱말 모양',
     "외래어 '샌드위치'는 '샌'으로 시작해요. '샌'은 '샌들'의 '샌'과 같은 글자로 기억해요.",
     '도시락으로 ___를 싸 갔어요.', 'image'),
    ('donut', 'hard', 'loan', '도넛', '도너츠', "외래어 표기법 · 받침 'ㅅ'",
     "동그란 '도넛'은 뒤에 '츠'를 붙이지 않아요. '넛'으로 끝나요.",
     '줄을 서서 갓 튀긴 ___을 샀어요.', 'image'),
    ('tomato', 'hard', 'loan', '토마토', '도마도', '표준어 · 토마토',
     "빨간 '토마토'는 첫소리와 가운데 소리를 모두 'ㅌ'으로 적어요. '도마도'는 옛말이에요.",
     '샐러드에 빨간 ___를 큼직하게 썰어 넣었어요.', 'image'),
    ('crayon', 'hard', 'vowel', '크레용', '크래용', '외래어 표기법 용례 · ㅔ 낱말 모양',
     "외래어 '크레용'은 '레'로 적어요. '래'가 아니에요.",
     '종이 위에 ___으로 무지개를 그렸어요.', 'image'),
    ('toy_block', 'hard', 'loan', '블록', '블럭', '외래어 표기법 · 블록',
     "쌓고 노는 '블록'은 '록'이에요. '럭'이 아니에요.",
     '장난감 ___을 높이높이 쌓았어요.', 'image'),
    ('rocket', 'hard', 'loan', '로켓', '로케트', "외래어 표기법 제4항 · '트' 덧붙이지 않기",
     "하늘로 슝 '로켓'은 '켓'으로 끝나요. '케트'처럼 '트'를 덧붙이지 않아요.",
     '우주로 날아가는 ___을 발사했어요.', 'image'),
    ('helicopter', 'hard', 'loan', '헬리콥터', '헬리곱터', "외래어 표기법 · 거센소리 'ㅍ'",
     "'헬리콥터'의 '콥'은 'ㅂ'이 아니라 'ㅍ'으로 적어요.",
     '하늘에서 빙글빙글 도는 ___를 보았어요.', 'image'),
    ('knee', 'hard', 'batchim', '무릎', '무릅', "받침 'ㅍ' 밝혀 적기",
     "'무릎'의 받침은 'ㅍ'이에요. [무릅]처럼 들려도 '무릎'으로 적어요.",
     '달리다 넘어져 ___이 까졌어요.', 'image'),
    ('eyebrow', 'hard', 'batchim', '눈썹', '눈섭', "받침 'ㅍ' 밝혀 적기",
     "'눈썹'의 받침은 'ㅍ'이에요. '눈'과 '썹'을 차례대로 기억해요.",
     '웃을 때 ___이 위로 올라가요.', 'image'),
    ('times_count', 'hard', 'sai', '횟수', '회수', '한글 맞춤법 제30항 ③ · 한자어 예외 사이시옷',
     "'횟수(횟數)'는 한자어여도 사이시옷을 넣는 여섯 낱말 중 하나예요. '회수'는 거두어들이는 뜻이에요.",
     '운동을 한 ___을 세어 보았어요.', 'context'),
    ('focus', 'hard', 'sai', '초점', '촛점', '한글 맞춤법 제30항 · 한자어에는 사이시옷 없음',
     "'초점(焦點)'은 한자어끼리 합친 말이라 사이시옷을 넣지 않아요. '촛점'이 아니에요.",
     '카메라 ___을 꽃에 맞추었어요.', 'context'),
    ('count', 'hard', 'sai', '개수', '갯수', '한글 맞춤법 제30항 · 한자어에는 사이시옷 없음',
     "'개수(個數)'는 한자어끼리 합친 말이라 '갯수'가 아니라 '개수'예요.",
     '사과의 ___를 세어 보았어요.', 'context'),
]

CATS = ['vowel', 'batchim', 'tense', 'morph', 'sai', 'loan', 'pair']


def build_records():
    recs = []
    for (iid, level, cat, answer, wrong, rule, tip, sentence, card) in ITEMS:
        r = {
            'id': iid, 'level': level, 'cat': cat,
            'answer': answer, 'wrong': wrong,
            'rule': rule, 'tip': tip, 'sentence': sentence,
            'cardType': card,
        }
        if card == 'image':
            r['img'] = iid
        recs.append(r)
    return recs


def validate(recs):
    errs = []
    if len(recs) != 100:
        errs.append(f'count={len(recs)}')
    ids = [r['id'] for r in recs]
    if len(set(ids)) != 100: errs.append('duplicate id')
    ans = [r['answer'] for r in recs]
    if len(set(ans)) != 100:
        dups = [k for k, v in Counter(ans).items() if v > 1]
        errs.append(f'duplicate answer {dups}')
    for r in recs:
        if r['answer'] == r['wrong']: errs.append('answer==wrong ' + r['id'])
        if r['cat'] not in CATS: errs.append('bad cat ' + r['id'])
        for f in ('rule', 'tip', 'sentence'):
            if not r.get(f) or not str(r[f]).strip(): errs.append(f'missing {f} ' + r['id'])
        if r['cardType'] not in ('image', 'context'): errs.append('bad cardType ' + r['id'])
        if '___' not in r['sentence']: errs.append('no blank ' + r['id'])
        if r['cardType'] == 'image' and r.get('img') != r['id']: errs.append('bad img ' + r['id'])
        if '밝은' in r['tip'] or '어두운' in r['tip']: errs.append('sound myth ' + r['id'])
        if len(r['tip']) > 110: errs.append(f"tip too long {r['id']} ({len(r['tip'])})")
        if r['cardType'] == 'context' and 'img' in r: errs.append('img on context ' + r['id'])
    if errs:
        print('VALIDATION ERRORS:', *errs, sep='\n  ')
        sys.exit(1)
    print('validation OK: 100 items,',
          dict(Counter(r['level'] for r in recs)),
          dict(Counter(r['cat'] for r in recs)),
          dict(Counter(r['cardType'] for r in recs)))


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def emit_js(recs):
    lines = []
    for r in recs:
        parts = [
            f"id: {js_str(r['id'])}",
            f"level: {js_str(r['level'])}",
            f"cat: {js_str(r['cat'])}",
            f"answer: {js_str(r['answer'])}",
            f"wrong: {js_str(r['wrong'])}",
            f"rule: {js_str(r['rule'])}",
            f"tip: {js_str(r['tip'])}",
            f"sentence: {js_str(r['sentence'])}",
            f"cardType: {js_str(r['cardType'])}",
        ]
        if r['cardType'] == 'image':
            parts.append(f"img: {js_str(r['img'])}")
        lines.append('    { ' + ', '.join(parts) + ' }')
    return '[\n' + ',\n'.join(lines) + '\n  ]'


def build_imgdata(recs, size=360, quality=72, per_file=30):
    from PIL import Image
    img_ids = [r['img'] for r in recs if r['cardType'] == 'image']
    # remove stale imgdata files
    for fn in os.listdir(APP):
        if fn.startswith('imgdata-') and fn.endswith('.js'):
            os.remove(os.path.join(APP, fn))
    files = []
    total_raw = 0
    total_b64 = 0
    for start in range(0, len(img_ids), per_file):
        chunk = img_ids[start:start + per_file]
        n = start // per_file + 1
        out = ['window.CWQ_IMG=window.CWQ_IMG||{};']
        for iid in chunk:
            src = None
            for ext in ('.jpg', '.png'):
                p = os.path.join(IMG_ARCHIVE, iid + ext)
                if os.path.exists(p):
                    src = p
                    break
            if not src:
                raise SystemExit('missing source image: ' + iid)
            im = Image.open(src).convert('RGB').resize((size, size), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format='WEBP', quality=quality, method=6)
            raw = buf.getvalue()
            import base64
            b64 = base64.b64encode(raw).decode('ascii')
            total_raw += len(raw)
            total_b64 += len(b64)
            out.append(f'window.CWQ_IMG[{json.dumps(iid)}]="data:image/webp;base64,{b64}";')
        path = os.path.join(APP, f'imgdata-{n}.js')
        with open(path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(out) + '\n')
        files.append((f'imgdata-{n}.js', os.path.getsize(path)))
    print(f'imgdata written: {len(img_ids)} images in {len(files)} files, raw {total_raw/1024:.1f}KB, base64 {total_b64/1024:.1f}KB')
    for fn, sz in files:
        print('  ', fn, f'{sz/1024:.1f}KB')
    return img_ids


def main():
    recs = build_records()
    validate(recs)
    os.makedirs(TOOLS, exist_ok=True)
    with open(os.path.join(APP, 'docs', 'words-v11.json'), 'w', encoding='utf-8') as f:
        json.dump(recs, f, ensure_ascii=False, indent=1)
    with open(os.path.join(TOOLS, 'questions_literal.js.txt'), 'w', encoding='utf-8') as f:
        f.write(emit_js(recs))
    if '--no-img' not in sys.argv:
        build_imgdata(recs)


if __name__ == '__main__':
    main()
