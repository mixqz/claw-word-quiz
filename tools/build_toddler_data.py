# -*- coding: utf-8 -*-
"""만 4세 놀이터 5종 데이터 빌더 → ../toddler-play-data.js (window.CWQ_TODDLER)

- 이미지 생성 0건: memory · same 은 기존 클레이 그림(play-games-data.js 의 shadow.words 중
  검증된 항목)만 재사용한다. color · size · count 는 엔진이 인라인 SVG 로 그린다.
- 직접 고치지 말고 이 빌더를 고치세요. 실행: python3 tools/build_toddler_data.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)


def load_shadow_words():
    raw = open(os.path.join(APP, 'play-games-data.js'), encoding='utf-8').read()
    raw = raw[raw.index('{'):raw.rindex('}') + 1]
    data = json.loads(raw)
    return {w['id']: w for w in data['shadow']['words']}


COLORS = [
    {'id': 'red',    'ko': '빨강', 'word': '빨간색', 'hex': '#E5484D', 'dark': '#A9282D'},
    {'id': 'orange', 'ko': '주황', 'word': '주황색', 'hex': '#F08A24', 'dark': '#B85C08'},
    {'id': 'yellow', 'ko': '노랑', 'word': '노란색', 'hex': '#F3C21F', 'dark': '#B08400'},
    {'id': 'green',  'ko': '초록', 'word': '초록색', 'hex': '#3FA65A', 'dark': '#1F7439'},
    {'id': 'blue',   'ko': '파랑', 'word': '파란색', 'hex': '#3B82D6', 'dark': '#1F54A0'},
    {'id': 'purple', 'ko': '보라', 'word': '보라색', 'hex': '#8B5CF6', 'dark': '#5B32B8'},
    {'id': 'pink',   'ko': '분홍', 'word': '분홍색', 'hex': '#F06FA8', 'dark': '#BE3C77'},
    {'id': 'brown',  'ko': '갈색', 'word': '갈색',   'hex': '#9A6B3F', 'dark': '#6A4522'},
]

COLOR_OBJECTS = ['balloon', 'ball', 'apple', 'star', 'heart', 'flower', 'umbrella', 'gift', 'car', 'fish']

CLAY_IDS = [
    # 동물 (20)
    'cat', 'dog', 'pig', 'fox', 'hen', 'bat', 'rat', 'elk', 'tiger', 'chick',
    'crab', 'owl', 'fish', 'swan', 'zebra', 'squirrel', 'bird', 'mouse', 'crow', 'bug',
    # 음식 (6)
    'bun', 'strawberry', 'watermelon', 'mushroom', 'tomato', 'broccoli',
    # 사물·자연 (12)
    'cap', 'hat', 'helmet', 'cup', 'umbrella', 'rocket', 'robot', 'key', 'crown', 'book', 'flower', 'cloud',
]

COUNT_KINDS = ['apple', 'star', 'duck', 'heart', 'balloon', 'flower', 'fish', 'cookie']
COUNT_NAMES = {'apple': '사과', 'star': '별', 'duck': '오리', 'heart': '하트',
               'balloon': '풍선', 'flower': '꽃', 'fish': '물고기', 'cookie': '쿠키'}


def item(v, c=None, w=None, img=None):
    d = {'v': v}
    if c:
        d['c'] = c
    if w:
        d['w'] = w
        d['img'] = img
    return d


SIZE = [
    # ---- easy (6) : 2지선다 · 확실히 다른 크기 ----
    {'id': 'sz_e_balloon', 'tier': 'easy', 'kind': 'balloon', 'prompt': '누가 더 클까?', 'ask': 'max',
     'label': '큰 풍선', 'items': [item(1.0, '#F28C6B'), item(0.5, '#8ECAE6')]},
    {'id': 'sz_e_star', 'tier': 'easy', 'kind': 'star', 'prompt': '누가 더 작을까?', 'ask': 'min',
     'label': '작은 별', 'items': [item(0.95, '#F3C21F'), item(0.45, '#F06FA8')]},
    {'id': 'sz_e_flower', 'tier': 'easy', 'kind': 'flower', 'prompt': '누가 더 클까?', 'ask': 'max',
     'label': '큰 꽃', 'items': [item(0.95, '#F06FA8'), item(0.5, '#8B5CF6')]},
    {'id': 'sz_e_icecream', 'tier': 'easy', 'kind': 'icecream', 'prompt': '누가 더 작을까?', 'ask': 'min',
     'label': '작은 아이스크림', 'items': [item(0.95, '#F08A24'), item(0.5, '#3B82D6')]},
    {'id': 'sz_e_ball', 'tier': 'easy', 'kind': 'ball', 'prompt': '누가 더 클까?', 'ask': 'max',
     'label': '큰 공', 'items': [item(1.0, '#3B82D6'), item(0.5, '#3FA65A')]},
    {'id': 'sz_e_clay', 'tier': 'easy', 'kind': 'clay', 'prompt': '누가 더 클까?', 'ask': 'max',
     'label': '큰 고양이',
     'items': [item(0.95, w='cat', img='mama_cat_v3'), item(0.52, w='cat', img='mama_cat_v3')]},
    # ---- mid (6) : 2지선다 · 길다/짧다/높다/낮다 + 클레이 ----
    {'id': 'sz_m_pencil_long', 'tier': 'mid', 'kind': 'pencil', 'prompt': '더 긴 건?', 'ask': 'max',
     'label': '긴 연필', 'items': [item(1.0, '#F3C21F'), item(0.5, '#F08A24')]},
    {'id': 'sz_m_ribbon_short', 'tier': 'mid', 'kind': 'ribbon', 'prompt': '더 짧은 건?', 'ask': 'min',
     'label': '짧은 리본', 'items': [item(0.95, '#F06FA8'), item(0.45, '#8B5CF6')]},
    {'id': 'sz_m_tower_tall', 'tier': 'mid', 'kind': 'tower', 'prompt': '더 높은 건?', 'ask': 'max',
     'label': '높은 블록 탑', 'items': [item(0.95, '#3B82D6'), item(0.5, '#3FA65A')]},
    {'id': 'sz_m_tree_low', 'tier': 'mid', 'kind': 'tree', 'prompt': '더 낮은 건?', 'ask': 'min',
     'label': '낮은 나무', 'items': [item(0.95, '#3FA65A'), item(0.45, '#3FA65A')]},
    {'id': 'sz_m_clay_small', 'tier': 'mid', 'kind': 'clay', 'prompt': '누가 더 작을까?', 'ask': 'min',
     'label': '작은 강아지',
     'items': [item(0.95, w='dog', img='en_dog'), item(0.5, w='dog', img='en_dog')]},
    {'id': 'sz_m_pencil_short', 'tier': 'mid', 'kind': 'pencil', 'prompt': '더 짧은 건?', 'ask': 'min',
     'label': '짧은 연필', 'items': [item(0.95, '#8B5CF6'), item(0.5, '#3FA65A')]},
    # ---- hard (6) : 3지선다 · 가장 큰/작은/긴/짧은/높은/낮은 ----
    {'id': 'sz_h_balloon', 'tier': 'hard', 'kind': 'balloon', 'prompt': '가장 큰 건?', 'ask': 'max',
     'label': '가장 큰 풍선', 'items': [item(1.0, '#F28C6B'), item(0.72, '#8ECAE6'), item(0.45, '#F3C21F')]},
    {'id': 'sz_h_star', 'tier': 'hard', 'kind': 'star', 'prompt': '가장 작은 건?', 'ask': 'min',
     'label': '가장 작은 별', 'items': [item(0.95, '#F3C21F'), item(0.68, '#F06FA8'), item(0.42, '#8B5CF6')]},
    {'id': 'sz_h_pencil', 'tier': 'hard', 'kind': 'pencil', 'prompt': '가장 긴 건?', 'ask': 'max',
     'label': '가장 긴 연필', 'items': [item(1.0, '#F3C21F'), item(0.72, '#F08A24'), item(0.45, '#3FA65A')]},
    {'id': 'sz_h_ribbon', 'tier': 'hard', 'kind': 'ribbon', 'prompt': '가장 짧은 건?', 'ask': 'min',
     'label': '가장 짧은 리본', 'items': [item(0.95, '#F06FA8'), item(0.68, '#8B5CF6'), item(0.42, '#3B82D6')]},
    {'id': 'sz_h_tower', 'tier': 'hard', 'kind': 'tower', 'prompt': '가장 높은 건?', 'ask': 'max',
     'label': '가장 높은 블록 탑', 'items': [item(1.0, '#3B82D6'), item(0.7, '#3FA65A'), item(0.45, '#F08A24')]},
    {'id': 'sz_h_tree', 'tier': 'hard', 'kind': 'tree', 'prompt': '가장 낮은 건?', 'ask': 'min',
     'label': '가장 낮은 나무', 'items': [item(0.95, '#3FA65A'), item(0.68, '#F08A24'), item(0.42, '#3FA65A')]},
]

GAMES = [
    {'id': 'color', 'no': 1, 'name': '색깔 짝꿍 찾기', 'short': '색깔',
     'desc': '빨강·파랑… 같은 색깔 버블·사물을 찾아 톡!', 'glyph': 'color', 'roundSize': 6},
    {'id': 'size', 'no': 2, 'name': '크기 비교 놀이', 'short': '크기',
     'desc': '크다·작다·길다·높다를 한눈에 찾아요', 'glyph': 'size', 'roundSize': 6},
    {'id': 'memory', 'no': 3, 'name': '동물·사물 짝짓기', 'short': '짝짓기',
     'desc': '카드를 뒤집어 같은 그림 두 장을 찾아요', 'glyph': 'memory', 'roundSize': 2,
     'unitLabel': {'easy': '2쌍', 'mid': '3쌍', 'hard': '4쌍'}},
    {'id': 'count', 'no': 4, 'name': '1~5 개수 세기 놀이', 'short': '세기',
     'desc': '하나씩 톡톡 세고 알맞은 숫자를 골라요', 'glyph': 'count', 'roundSize': 6},
    {'id': 'same', 'no': 5, 'name': '같은 그림 · 다른 하나', 'short': '같은 그림',
     'desc': '같은 그림을 찾고 다른 하나도 찾아요', 'glyph': 'same', 'roundSize': 6},
]


def main():
    shadow = load_shadow_words()
    clay_items = []
    for cid in CLAY_IDS:
        w = shadow[cid]
        clay_items.append({'id': w['id'], 'w': w['w'], 'ko': w['ko'], 'img': w['img'], 'topic': w['topic']})

    data = {
        'version': 1,
        'games': GAMES,
        'colors': COLORS,
        'colorObjects': COLOR_OBJECTS,
        'size': SIZE,
        'clayItems': clay_items,
        'countKinds': COUNT_KINDS,
        'countNames': COUNT_NAMES,
        'memory': {'cols': 2, 'pairs': {'easy': 2, 'mid': 3, 'hard': 4}},
        'tiers': {
            'color': {'easy': {'choices': 3, 'find': 1}, 'mid': {'choices': 4, 'find': 1}, 'hard': {'choices': 4, 'find': 2}},
            'size': {'easy': {'choices': 2}, 'mid': {'choices': 2}, 'hard': {'choices': 3}},
            'count': {'easy': {'min': 1, 'max': 5, 'choices': 3}, 'mid': {'min': 1, 'max': 7, 'choices': 4}, 'hard': {'min': 1, 'max': 10, 'choices': 4}},
            'same': {'easy': {'oddCount': 3, 'twins': 0}, 'mid': {'oddCount': 4, 'twins': 2}, 'hard': {'oddCount': 4, 'twins': 6}},
        },
    }
    out = ('/* 말랑 놀이학습 — 만 4세 놀이터 5종 데이터 — tools/build_toddler_data.py 생성 (직접 고치지 말고 빌더를 고치세요) */\n'
           'window.CWQ_TODDLER = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    dst = os.path.join(APP, 'toddler-play-data.js')
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(out)
    print('wrote %s (%d bytes) — games=%d colors=%d size=%d clayItems=%d' % (
        dst, len(out.encode('utf-8')), len(GAMES), len(COLORS), len(SIZE), len(clay_items)))


if __name__ == '__main__':
    main()
