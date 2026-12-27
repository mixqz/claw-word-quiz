# -*- coding: utf-8 -*-
"""놀이 학습 5종(그림자 맞추기·도형 퍼즐·패턴 이어 붙이기·3컷 순서 배열·생활 안전 O/X) 데이터 빌더.

기존 자산 재사용(추가 이미지 생성 0):
  - 그림자 맞추기: 기존 클레이 그림(en-imgdata-*.js / imgdata-*.js)에서 cv2 GrabCut 로 실루엣을 미리 뽑아
    220×220 WebP(투명 배경 · 검은 실루엣)로 인라인 저장. 정답 공개 그림은 기존 클레이 그림 원본을 그대로 쓴다.
  - 도형 퍼즐·패턴: 인라인 SVG(도형은 play-games.js 가 그린다).
  - 3컷 순서 배열·생활 안전: 인라인 SVG 장면(이 파일에서 생성).

실행: python3 tools/build_play_data.py
출력: play-games-data.js (window.CWQ_PLAY)
"""
import base64
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)

# ---------------------------------------------------------------------------
# SVG helpers (모두 aria-hidden 장식용 · 텍스트 없음)
# ---------------------------------------------------------------------------
P = {
    'bg': '#FFF7E8', 'ink': '#4B3B2E', 'white': '#FFFDF7', 'coral': '#F28C6B',
    'sun': '#FFD166', 'sky': '#8ECAE6', 'mint': '#9BE3C8', 'lav': '#C7B8F5',
    'pink': '#F7B5CA', 'wood': '#D9A066', 'brown': '#8B5E3C', 'leaf': '#6FBF73',
    'red': '#EE6B6B', 'blue': '#5B9BD5', 'gray': '#CBD5E1', 'orange': '#F4A261',
    'skin': '#F6D2B0', 'dark': '#3D3A4B', 'soil': '#B98A5E', 'sand': '#F3D9A4',
    'water': '#7CC6E8', 'yellow': '#FFE07A', 'night': '#4C5B8A',
}


def C(cx, cy, r, fill, stroke=None, sw=3, extra=''):
    st = P['ink'] if stroke is None else stroke
    s = f' stroke="{st}" stroke-width="{sw}"' if st != 'none' else ''
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{s} {extra}/>'


def R(x, y, w, h, fill, rx=6, stroke=None, sw=3, extra=''):
    st = P['ink'] if stroke is None else stroke
    s = f' stroke="{st}" stroke-width="{sw}"' if st != 'none' else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s} {extra}/>'


def EL(cx, cy, rx, ry, fill, stroke=None, sw=3, extra=''):
    st = P['ink'] if stroke is None else stroke
    s = f' stroke="{st}" stroke-width="{sw}"' if st != 'none' else ''
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{s} {extra}/>'


def PA(d, fill='none', stroke=None, sw=3, extra=''):
    st = P['ink'] if stroke is None else stroke
    s = f' stroke="{st}" stroke-width="{sw}"' if st != 'none' else ''
    return f'<path d="{d}" fill="{fill}"{s} stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def LN(x1, y1, x2, y2, stroke=None, sw=3, extra=''):
    st = P['ink'] if stroke is None else stroke
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{st}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def PG(points, fill, stroke=None, sw=3, extra=''):
    st = P['ink'] if stroke is None else stroke
    s = f' stroke="{st}" stroke-width="{sw}"' if st != 'none' else ''
    return f'<polygon points="{points}" fill="{fill}"{s} stroke-linejoin="round" {extra}/>'


def svg(inner, bg=None, vb='0 0 200 140', w='200', h='140'):
    bgc = P['bg'] if bg is None else bg
    bgr = f'<rect x="0" y="0" width="{w}" height="{h}" rx="20" fill="{bgc}"/>' if bgc != 'none' else ''
    return (f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
            f'{bgr}{inner}</svg>')


# 작은 얼굴/표정 헬퍼
def face(cx, cy, r=10, mood='happy'):
    s = C(cx - r * 0.35, cy - r * 0.15, max(1.4, r * 0.13), P['ink'], 'none')
    s += C(cx + r * 0.35, cy - r * 0.15, max(1.4, r * 0.13), P['ink'], 'none')
    if mood == 'happy':
        s += PA(f'M{cx - r * 0.45:.1f} {cy + r * 0.25:.1f} Q{cx:.1f} {cy + r * 0.75:.1f} {cx + r * 0.45:.1f} {cy + r * 0.25:.1f}', 'none', P['ink'], max(1.6, r * 0.14))
    elif mood == 'worry':
        s += PA(f'M{cx - r * 0.4:.1f} {cy + r * 0.55:.1f} Q{cx:.1f} {cy + r * 0.2:.1f} {cx + r * 0.4:.1f} {cy + r * 0.55:.1f}', 'none', P['ink'], max(1.6, r * 0.14))
    else:
        s += LN(cx - r * 0.35, cy + r * 0.35, cx + r * 0.35, cy + r * 0.35, P['ink'], max(1.6, r * 0.14))
    return s


def raindrop(x, y, s=1.0, color=None):
    col = P['water'] if color is None else color
    return PA(f'M{x} {y} q{-5 * s} {8 * s} 0 {13 * s} q{5 * s} {-5 * s} 0 {-13 * s} z', col, P['blue'], 2)


def sparkle(x, y, s=1.0, color=None):
    col = P['yellow'] if color is None else color
    return PG(f'{x},{y - 7 * s} {x + 2.2 * s},{y - 2.2 * s} {x + 7 * s},{y} {x + 2.2 * s},{y + 2.2 * s} '
              f'{x},{y + 7 * s} {x - 2.2 * s},{y + 2.2 * s} {x - 7 * s},{y} {x - 2.2 * s},{y - 2.2 * s}', col, 'none', 0)


def bubble_row(x, y, n=5, r=6, spread=12):
    out = ''
    for i in range(n):
        out += C(x + i * spread, y + (i % 2) * 6, r + (i % 3) * 2, P['white'], P['sky'], 2, 'opacity="0.85"')
    return out


def sun(x=168, y=28, r=16):
    out = ''
    for i in range(8):
        import math
        a = i * math.pi / 4
        out += LN(x + math.cos(a) * (r + 4), y + math.sin(a) * (r + 4), x + math.cos(a) * (r + 10), y + math.sin(a) * (r + 10), P['orange'], 3)
    out += C(x, y, r, P['sun'])
    return out


def cloud(x, y, s=1.0, fill=None, stroke=None):
    col = P['white'] if fill is None else fill
    st = P['ink'] if stroke is None else stroke
    return (C(x - 18 * s, y + 4 * s, 12 * s, col, st, 2.5) + C(x, y - 4 * s, 16 * s, col, st, 2.5)
            + C(x + 19 * s, y + 4 * s, 13 * s, col, st, 2.5) + R(x - 20 * s, y + 4 * s, 42 * s, 13 * s, col, 6, st, 2.5))


def rainbow(x=100, y=96, r=68):
    cols = [P['red'], P['orange'], P['sun'], P['leaf'], P['sky'], P['lav']]
    out = ''
    for i, c in enumerate(cols):
        rr = r - i * 7
        out += PA(f'M{x - rr} {y} A{rr} {rr} 0 0 1 {x + rr} {y}', 'none', c, 7)
    return out


def leaf_shape(x, y, s=1.0, rot=0, fill=None):
    col = P['leaf'] if fill is None else fill
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">' + PA('M0 0 Q14 -14 28 0 Q14 14 0 0 Z', col, P['ink'], 2.5) + '</g>'


# ---------------------------------------------------------------------------
# 1) 그림자 맞추기 (#33) — 기존 클레이 그림 재사용 + 실루엣 사전 생성
# ---------------------------------------------------------------------------
SHADOW_WORDS = [
    # 동물
    ('cat', '고양이', '동물'), ('dog', '개', '동물'), ('pig', '돼지', '동물'), ('fox', '여우', '동물'),
    ('hen', '암탉', '동물'), ('bat', '박쥐', '동물'), ('rat', '쥐', '동물'), ('elk', '사슴', '동물'),
    ('pug', '퍼그', '동물'), ('turtle', '거북이', '동물'), ('rabbit', '토끼', '동물'), ('sparrow', '참새', '동물'),
    ('tiger', '호랑이', '동물'), ('chick', '병아리', '동물'), ('frog', '개구리', '동물'), ('crab', '게', '동물'),
    ('snail', '달팽이', '동물'), ('owl', '부엉이', '동물'), ('whale', '고래', '동물'), ('fish', '물고기', '동물'),
    ('swan', '백조', '동물'), ('zebra', '얼룩말', '동물'), ('squirrel', '다람쥐', '동물'), ('bird', '새', '동물'),
    ('mouse', '생쥐', '동물'), ('crow', '까마귀', '동물'), ('stork', '황새', '동물'), ('caterpillar', '애벌레', '동물'),
    ('mule', '노새', '동물'), ('bug', '벌레', '동물'), ('shrimp', '새우', '동물'),
    # 음식
    ('bun', '동그란 빵', '음식'), ('pizza', '피자', '음식'), ('strawberry', '딸기', '음식'), ('watermelon', '수박', '음식'),
    ('banana', '바나나', '음식'), ('mushroom', '버섯', '음식'), ('tomato', '토마토', '음식'), ('sandwich', '샌드위치', '음식'),
    ('broccoli', '브로콜리', '음식'), ('melon', '멜론', '음식'),
    # 탈것
    ('van', '밴', '탈것'), ('ship', '배', '탈것'), ('plane', '비행기', '탈것'), ('helicopter', '헬리콥터', '탈것'),
    # 사물·옷·자연·장소·사람
    ('cap', '야구 모자', '옷'), ('hat', '챙 넓은 모자', '옷'), ('helmet', '헬멧', '옷'), ('skirt', '치마', '옷'),
    ('cup', '컵', '도구'), ('pan', '프라이팬', '도구'), ('pot', '냄비', '도구'), ('mop', '대걸레', '도구'),
    ('top', '팽이', '도구'), ('fan', '선풍기', '도구'), ('toothbrush', '칫솔', '도구'), ('clock', '시계', '도구'),
    ('broom', '빗자루', '도구'), ('umbrella', '우산', '도구'), ('brush', '솔', '도구'), ('flag', '깃발', '도구'),
    ('cube', '정육면체', '도구'), ('vase', '꽃병', '도구'), ('cane', '지팡이', '도구'), ('pipe', '파이프', '도구'),
    ('stove', '난로', '도구'), ('rocket', '로켓', '도구'), ('television', '텔레비전', '도구'), ('crown', '왕관', '도구'),
    ('trumpet', '트럼펫', '도구'), ('key', '열쇠', '도구'), ('lock', '자물쇠', '도구'), ('tent', '텐트', '도구'),
    ('desk', '책상', '도구'), ('sled', '썰매', '도구'), ('robot', '로봇', '도구'), ('book', '책', '도구'),
    ('crayon', '크레용', '도구'), ('whisk', '거품기', '도구'), ('hanger', '옷걸이', '도구'), ('torch', '횃불', '도구'),
    ('log', '통나무', '자연'), ('sun', '해', '자연'), ('rainbow', '무지개', '자연'), ('flower', '꽃', '자연'),
    ('sunflower', '해바라기', '자연'), ('cloud', '구름', '자연'),
    ('house', '집', '장소'), ('church', '교회', '장소'),
    ('lip', '입술', '몸'), ('elf', '요정', '사람'), ('teacher', '선생님', '사람'), ('girl', '여자아이', '사람'),
]

# 실루엣 추출 제외(외곽선이 흐리거나 장면이 복잡해 오인 위험 · 최종 육안 검수로 제외) — 63개 단어 유지.
SHADOW_SKIP = {'rabbit', 'turtle', 'frog', 'snail', 'whale', 'shrimp', 'pizza', 'banana', 'sandwich',
               'melon', 'van', 'plane', 'clock', 'cube', 'crayon', 'hanger', 'torch', 'sun', 'rainbow'}


def _load_en_pic():
    """en-pic-data.js + 기존 그림 JS 전체를 quickjs 로 읽어 단어/그림 매핑을 돌려준다."""
    import quickjs
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    files = ['en-pic-data.js',
             'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js',
             'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js']
    files += sorted((f for f in os.listdir(APP) if re.match(r'imgdata-\d+\.js$', f)),
                    key=lambda x: int(x.split('-')[1].split('.')[0]))
    for f in files:
        with open(os.path.join(APP, f), encoding='utf-8') as fh:
            ctx.eval(fh.read())
    data = json.loads(ctx.eval('''JSON.stringify((function(){
      var out = {};
      var its = window.CWQ_EN_PIC.items;
      for (var i = 0; i < its.length; i++){
        var it = its[i];
        var src = window.CWQ_EN_PIC_IMG[it.img] || window.CWQ_EN_IMG[it.img] || window.CWQ_IMG[it.img] || null;
        var silKey = null;
        out[it.w] = { w: it.w, ko: it.ko, img: it.img, topic: it.topic, nearKey: it.w, tier: it.tier, hasImg: !!src };
      }
      var near = window.CWQ_EN_PIC.near || [];
      return { words: out, near: near };
    })())'''))
    return data


def _extract_silhouette(png_bytes, size=220):
    """기존 클레이 그림(360×360 RGB WebP) → 검은 실루엣(투명 배경) WebP data URL."""
    import cv2
    import numpy as np
    from PIL import Image
    im = Image.open(io.BytesIO(png_bytes)).convert('RGB').resize((size, size), Image.LANCZOS)
    a = np.asarray(im)
    h, w, _ = a.shape
    m = max(6, int(round(size * 0.05)))
    mask = np.zeros((h, w), np.uint8)
    mask[m:h - m, m:w - m] = 3
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(a, mask, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    if n > 1:
        k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        fg = np.where(lab == k, 255, 0).astype(np.uint8)
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fg2 = np.zeros_like(fg)
    if cnts:
        cv2.drawContours(fg2, cnts, -1, 255, -1)
    alpha = cv2.GaussianBlur(fg2, (3, 3), 0)
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 0] = 30
    rgba[..., 1] = 32
    rgba[..., 2] = 48
    rgba[..., 3] = alpha
    buf = io.BytesIO()
    Image.fromarray(rgba, 'RGBA').save(buf, 'WEBP', quality=80, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode('ascii')
    frac = float((fg2 > 0).mean())
    return 'data:image/webp;base64,' + b64, frac


def build_shadow():
    en = _load_en_pic()
    words = []
    sil = {}
    missing = []
    for w, ko, topic in SHADOW_WORDS:
        if w in SHADOW_SKIP:
            continue
        it = en['words'].get(w)
        if not it or not it['hasImg']:
            missing.append(w)
            continue
        # 그림 원본 추출(quickjs 로 base64 꺼내기)
        words.append({'id': w, 'w': w, 'ko': ko, 'img': it['img'], 'topic': topic})
    if missing:
        raise SystemExit('missing images: %s' % missing)

    # 그림 base64 꺼내 실루엣 생성
    import quickjs
    ctx = quickjs.Context()
    ctx.eval('var window = globalThis;')
    files = ['en-pic-data.js',
             'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js',
             'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js']
    files += sorted((f for f in os.listdir(APP) if re.match(r'imgdata-\d+\.js$', f)),
                    key=lambda x: int(x.split('-')[1].split('.')[0]))
    for f in files:
        with open(os.path.join(APP, f), encoding='utf-8') as fh:
            ctx.eval(fh.read())
    out_words = []
    for it in words:
        src = ctx.eval("(window.CWQ_EN_PIC_IMG[%s] || window.CWQ_EN_IMG[%s] || window.CWQ_IMG[%s] || '')"
                       % (json.dumps(it['img']), json.dumps(it['img']), json.dumps(it['img'])))
        if not src or ';base64,' not in src:
            raise SystemExit('no image data for %s (%s)' % (it['id'], it['img']))
        raw = base64.b64decode(src.split(';base64,', 1)[1])
        data_url, frac = _extract_silhouette(raw)
        if frac < 0.05 or frac > 0.75:
            print('  [skip low-quality silhouette] %s frac=%.2f' % (it['id'], frac))
            continue
        sil['shadow_' + it['id']] = data_url
        it2 = dict(it)
        it2['sil'] = 'shadow_' + it['id']
        out_words.append(it2)
    return {'words': out_words, 'sil': sil, 'near': en['near']}


# ---------------------------------------------------------------------------
# 2) 도형 퍼즐 (#29)
# ---------------------------------------------------------------------------
SHAPES = ['circle', 'triangle', 'square', 'rectangle', 'diamond', 'pentagon', 'hexagon', 'star', 'heart', 'semicircle']
SHAPE_NAMES = {'circle': '원', 'triangle': '세모', 'square': '네모', 'rectangle': '직사각형', 'diamond': '마름모',
               'pentagon': '오각형', 'hexagon': '육각형', 'star': '별', 'heart': '하트', 'semicircle': '반원'}


def blank_slot(x, y, scale):
    """그림 안 빈칸 자리(100×100 좌표계 도형 자리). play-games.js 가 __BLANK__ 를 점선 도형 SVG 로 바꾼다."""
    return f'<g transform="translate({x} {y}) scale({scale})" data-pg-blank="1">__BLANK__</g>'


def fig_rocket_nose():
    inner = (
        PA('M100 26 C86 44 78 68 78 96 L122 96 C122 68 114 44 100 26 Z', P['white'])
        + blank_slot(74, 8, 0.52)
        + R(78, 96, 44, 46, P['coral'], 10)
        + PG('66,124 50,146 78,140', P['sun']) + PG('134,124 150,146 122,140', P['sun'])
        + C(100, 114, 11, P['sky']) + C(100, 114, 5, P['white'], 'none')
        + PA('M100 146 C92 156 88 164 88 168 M100 146 C108 156 112 164 112 168', 'none', P['orange'], 5)
    )
    return svg(inner, P['lav'], vb='0 0 200 180', w='200', h='180')


def fig_rocket_window():
    inner = (
        PA('M100 22 C84 42 76 68 76 98 L124 98 C124 68 116 42 100 22 Z', P['white'])
        + R(76, 98, 48, 44, P['coral'], 10)
        + PG('62,128 46,150 76,144', P['sun']) + PG('138,128 154,150 124,144', P['sun'])
        + blank_slot(78, 52, 0.44)
        + PA('M100 142 C92 152 88 162 88 168 M100 142 C108 152 112 162 112 168', 'none', P['orange'], 5)
    )
    return svg(inner, P['lav'], vb='0 0 200 180', w='200', h='180')


def fig_house_roof():
    inner = (
        R(60, 86, 80, 62, P['white'], 8) + blank_slot(44, 14, 1.12)
        + R(92, 112, 20, 36, P['wood'], 5) + C(107, 131, 2, P['ink'], 'none')
        + R(70, 100, 16, 16, P['sky'], 4) + R(116, 100, 16, 16, P['sky'], 4)
        + R(120, 34, 10, 26, P['brown'], 2)
    )
    return svg(inner, P['mint'], vb='0 0 200 180', w='200', h='180')


def fig_car_window():
    inner = (
        R(28, 92, 144, 42, P['blue'], 14) + R(54, 62, 92, 40, P['white'], 12) + blank_slot(74, 66, 0.5)
        + C(62, 138, 16, P['dark']) + C(62, 138, 7, P['gray']) + C(142, 138, 16, P['dark']) + C(142, 138, 7, P['gray'])
        + R(30, 108, 14, 10, P['sun'], 4) + R(158, 108, 12, 10, P['sun'], 4)
    )
    return svg(inner, P['sand'], vb='0 0 200 180', w='200', h='180')


def fig_snowman_head():
    inner = (
        C(100, 122, 44, P['white']) + C(100, 122, 44, P['white'])
        + C(86, 112, 4, P['ink'], 'none') + C(114, 112, 4, P['ink'], 'none')
        + PG('100,122 110,130 96,130', P['orange'])
        + C(100, 84, 26, P['white'], 'none') + blank_slot(74, 34, 0.52)
        + PG('84,72 60,82 84,90', P['brown']) + PG('116,72 140,82 116,90', P['brown'])
        + C(88, 108, 5, P['pink'], 'none') + C(112, 108, 5, P['pink'], 'none')
    )
    return svg(inner, P['sky'], vb='0 0 200 180', w='200', h='180')


def fig_fish_tail():
    inner = (
        EL(112, 94, 46, 30, P['orange'])
        + blank_slot(16, 66, 0.56)
        + C(128, 86, 6, P['white']) + C(130, 86, 3, P['ink'], 'none')
        + PA('M112 70 Q124 58 136 70', 'none', P['ink'], 3)
        + PA('M96 108 Q110 122 128 108', 'none', P['ink'], 3)
        + C(72, 88, 6, P['sun'], 'none') + C(84, 112, 4, P['sun'], 'none')
    )
    return svg(inner, P['sky'], vb='0 0 200 180', w='200', h='180')


def fig_robot_head():
    inner = (
        R(70, 82, 60, 46, P['gray'], 10) + blank_slot(48, 88, 0.64)
        + R(44, 52, 112, 40, P['sky'], 12)
        + R(58, 20, 6, 28, P['ink'], 2) + C(61, 16, 8, P['red'])
        + C(84, 70, 7, P['white']) + C(116, 70, 7, P['white'])
        + C(84, 70, 3, P['ink'], 'none') + C(116, 70, 3, P['ink'], 'none')
        + R(84, 80, 32, 6, P['ink'], 3)
        + R(52, 132, 22, 26, P['white'], 6) + R(126, 132, 22, 26, P['white'], 6)
    )
    return svg(inner, P['pink'], vb='0 0 200 180', w='200', h='180')


def fig_sailboat():
    inner = (
        PA('M40 128 L160 128 L140 154 L60 154 Z', P['wood'])
        + LN(100, 28, 100, 128, P['brown'], 4)
        + blank_slot(104, 34, 0.72)
        + PG('92,70 52,124 92,124', P['white'])
        + PA('M44 128 Q56 140 68 128 M132 128 Q144 140 156 128', 'none', P['sky'], 4)
        + C(160, 36, 14, P['sun'])
    )
    return svg(inner, P['sky'], vb='0 0 200 180', w='200', h='180')


def fig_kite():
    inner = (
        blank_slot(50, 26, 0.96)
        + PA('M100 126 Q98 142 112 150 Q122 156 116 168', 'none', P['brown'], 3)
        + PA('M100 74 L100 126', 'none', P['brown'], 2)
        + C(70, 36, 7, P['white'])
    )
    return svg(inner, P['lav'], vb='0 0 200 180', w='200', h='180')


def fig_flower_center():
    petals = ''
    import math
    for i in range(6):
        a = i * math.pi / 3
        petals += C(100 + math.cos(a) * 26, 62 + math.sin(a) * 26, 16, P['pink'])
    inner = (
        petals + blank_slot(78, 40, 0.44)
        + LN(100, 92, 100, 154, P['leaf'], 6)
        + leaf_shape(100, 126, 0.8, 10, P['leaf']) + leaf_shape(100, 140, 0.8, 170, P['leaf'])
    )
    return svg(inner, P['mint'], vb='0 0 200 180', w='200', h='180')


def fig_castle_door():
    inner = (
        R(56, 74, 36, 74, P['white'], 6) + R(108, 54, 40, 94, P['white'], 6) + R(148, 86, 30, 62, P['white'], 6)
        + PG('50,74 56,50 72,74 88,50 98,74', P['coral'])
        + PG('102,54 116,26 128,54 140,26 152,54', P['coral'])
        + R(118, 28, 5, 22, P['ink'], 2) + PG('123,28 140,34 123,40', P['red'])
        + R(68, 90, 12, 14, P['sky'], 3) + R(124, 74, 12, 14, P['sky'], 3)
        + blank_slot(52, 92, 0.56)
    )
    return svg(inner, P['sand'], vb='0 0 200 180', w='200', h='180')


def fig_truck_cargo():
    inner = (
        R(24, 86, 84, 48, P['sun'], 8) + R(112, 64, 46, 42, P['coral'], 10) + R(122, 74, 20, 16, P['sky'], 4)
        + blank_slot(34, 90, 0.64)
        + C(58, 140, 16, P['dark']) + C(58, 140, 7, P['gray']) + C(136, 140, 16, P['dark']) + C(136, 140, 7, P['gray'])
        + R(112, 104, 8, 6, P['white'], 2)
    )
    return svg(inner, P['sky'], vb='0 0 200 180', w='200', h='180')


def fig_shape_house():
    inner = (
        blank_slot(40, 62, 1.2)
        + R(40, 110, 74, 58, P['white'], 8)
        + R(64, 132, 22, 36, P['wood'], 4) + C(81, 150, 2, P['ink'], 'none')
        + R(48, 120, 12, 12, P['sky'], 3)
    )
    return svg(inner, P['mint'], vb='0 0 200 180', w='200', h='180')


SHAPE_PUZZLES = [
    # ---- easy (10) ----
    {'id': 'sh_e_rocket_nose', 'tier': 'easy', 'type': 'fill', 'prompt': '로켓의 빈칸에 들어갈 도형은?',
     'fig': fig_rocket_nose(), 'choices': ['triangle', 'circle', 'square'], 'answer': 'triangle',
     'why': '로켓의 뾰족한 머리는 세모 모양이에요.'},
    {'id': 'sh_e_house_roof', 'tier': 'easy', 'type': 'fill', 'prompt': '집 지붕의 빈칸에 들어갈 도형은?',
     'fig': fig_house_roof(), 'choices': ['triangle', 'rectangle', 'circle'], 'answer': 'triangle',
     'why': '지붕은 위로 뾰족한 세모 모양이에요.'},
    {'id': 'sh_e_car_window', 'tier': 'easy', 'type': 'fill', 'prompt': '자동차 창문의 빈칸에 들어갈 도형은?',
     'fig': fig_car_window(), 'choices': ['square', 'triangle', 'heart'], 'answer': 'square',
     'why': '자동차 창문은 반듯한 네모 모양이에요.'},
    {'id': 'sh_e_snowman_head', 'tier': 'easy', 'type': 'fill', 'prompt': '눈사람 머리의 빈칸에 들어갈 도형은?',
     'fig': fig_snowman_head(), 'choices': ['circle', 'square', 'star'], 'answer': 'circle',
     'why': '눈사람의 머리는 동그란 원 모양이에요.'},
    {'id': 'sh_e_fish_tail', 'tier': 'easy', 'type': 'fill', 'prompt': '물고기 꼬리의 빈칸에 들어갈 도형은?',
     'fig': fig_fish_tail(), 'choices': ['triangle', 'circle', 'hexagon'], 'answer': 'triangle',
     'why': '물고기 꼬리는 세모처럼 뾰족해요.'},
    {'id': 'sh_e_feat_3', 'tier': 'easy', 'type': 'feature', 'prompt': '꼭짓점이 3개인 도형은?',
     'choices': ['triangle', 'square', 'circle'], 'answer': 'triangle',
     'why': '세모는 뾰족한 꼭짓점이 3개예요.'},
    {'id': 'sh_e_feat_roll', 'tier': 'easy', 'type': 'feature', 'prompt': '둥글어서 데굴데굴 굴러가는 도형은?',
     'choices': ['circle', 'square', 'triangle'], 'answer': 'circle',
     'why': '원은 빙글빙글 둥글어서 잘 굴러가요.'},
    {'id': 'sh_e_feat_square', 'tier': 'easy', 'type': 'feature', 'prompt': '네 각이 모두 반듯한 네모 모양 도형은?',
     'choices': ['square', 'triangle', 'circle'], 'answer': 'square',
     'why': '네모는 네 각이 모두 반듯해요.'},
    {'id': 'sh_e_feat_star', 'tier': 'easy', 'type': 'feature', 'prompt': '뾰족뾰족 다섯 갈래로 빛나는 도형은?',
     'choices': ['star', 'circle', 'square'], 'answer': 'star',
     'why': '별은 뾰족한 꼭짓점이 다섯 개예요.'},
    {'id': 'sh_e_feat_semi', 'tier': 'easy', 'type': 'feature', 'prompt': '동그랗게 반만 남은 도형은?',
     'choices': ['semicircle', 'circle', 'triangle'], 'answer': 'semicircle',
     'why': '반원은 원을 반으로 자른 모양이에요.'},
    # ---- mid (10) ----
    {'id': 'sh_m_robot_head', 'tier': 'mid', 'type': 'fill', 'prompt': '로봇 얼굴의 빈칸에 들어갈 도형은?',
     'fig': fig_robot_head(), 'choices': ['square', 'circle', 'diamond', 'heart'], 'answer': 'square',
     'why': '로봇 얼굴은 반듯한 네모 모양이에요.'},
    {'id': 'sh_m_sailboat', 'tier': 'mid', 'type': 'fill', 'prompt': '돛단배 돛의 빈칸에 들어갈 도형은?',
     'fig': fig_sailboat(), 'choices': ['triangle', 'rectangle', 'pentagon', 'star'], 'answer': 'triangle',
     'why': '돛은 위로 뾰족한 세모 모양이에요.'},
    {'id': 'sh_m_kite', 'tier': 'mid', 'type': 'fill', 'prompt': '연의 빈칸에 들어갈 도형은?',
     'fig': fig_kite(), 'choices': ['diamond', 'square', 'triangle', 'circle'], 'answer': 'diamond',
     'why': '연은 네 변이 같은 마름모 모양이에요.'},
    {'id': 'sh_m_flower', 'tier': 'mid', 'type': 'fill', 'prompt': '꽃 한가운데 빈칸에 들어갈 도형은?',
     'fig': fig_flower_center(), 'choices': ['circle', 'hexagon', 'square', 'heart'], 'answer': 'circle',
     'why': '꽃 한가운데는 동그란 원 모양이에요.'},
    {'id': 'sh_m_feat_5', 'tier': 'mid', 'type': 'feature', 'prompt': '꼭짓점이 5개인 도형은?',
     'choices': ['pentagon', 'hexagon', 'square', 'triangle'], 'answer': 'pentagon',
     'why': '오각형은 꼭짓점과 변이 5개예요.'},
    {'id': 'sh_m_feat_6', 'tier': 'mid', 'type': 'feature', 'prompt': '꼭짓점이 6개인 도형은?',
     'choices': ['hexagon', 'pentagon', 'star', 'rectangle'], 'answer': 'hexagon',
     'why': '육각형은 꼭짓점과 변이 6개예요.'},
    {'id': 'sh_m_feat_rect', 'tier': 'mid', 'type': 'feature', 'prompt': '길쭉하게 마주 보는 두 변이 긴 네모 모양 도형은?',
     'choices': ['rectangle', 'square', 'diamond', 'triangle'], 'answer': 'rectangle',
     'why': '직사각형은 마주 보는 변이 길고 네 각이 반듯해요.'},
    {'id': 'sh_m_comb_diamond', 'tier': 'mid', 'type': 'combine', 'prompt': '똑같은 세모 2개를 마주 붙이면 어떤 모양이 될까요?',
     'choices': ['diamond', 'circle', 'star', 'pentagon'], 'answer': 'diamond',
     'why': '세모 두 개를 마주 붙이면 네 변이 같은 마름모가 돼요.'},
    {'id': 'sh_m_comb_semi', 'tier': 'mid', 'type': 'combine', 'prompt': '원을 반듯하게 반으로 자르면 어떤 모양이 될까요?',
     'choices': ['semicircle', 'triangle', 'square', 'star'], 'answer': 'semicircle',
     'why': '원을 반으로 자르면 반원이 돼요.'},
    {'id': 'sh_m_comb_rect', 'tier': 'mid', 'type': 'combine', 'prompt': '네모 2개를 나란히 이어 붙이면 어떤 모양이 될까요?',
     'choices': ['rectangle', 'square', 'circle', 'heart'], 'answer': 'rectangle',
     'why': '네모 두 개를 나란히 붙이면 길쭉한 직사각형이 돼요.'},
    # ---- hard (10) ----
    {'id': 'sh_h_castle_door', 'tier': 'hard', 'type': 'fill', 'prompt': '성 대문의 빈칸에 들어갈 도형은?',
     'fig': fig_castle_door(), 'choices': ['semicircle', 'triangle', 'rectangle', 'heart'], 'answer': 'semicircle',
     'why': '아치 모양 대문은 반원 모양이에요.'},
    {'id': 'sh_h_truck', 'tier': 'hard', 'type': 'fill', 'prompt': '트럭 짐칸의 빈칸에 들어갈 도형은?',
     'fig': fig_truck_cargo(), 'choices': ['rectangle', 'square', 'triangle', 'star'], 'answer': 'rectangle',
     'why': '트럭 짐칸은 길쭉한 직사각형 모양이에요.'},
    {'id': 'sh_h_rocket_window', 'tier': 'hard', 'type': 'fill', 'prompt': '로켓 창문의 빈칸에 들어갈 도형은?',
     'fig': fig_rocket_window(), 'choices': ['hexagon', 'circle', 'pentagon', 'square'], 'answer': 'hexagon',
     'why': '로켓 창문은 변이 6개인 육각형 모양이에요.'},
    {'id': 'sh_h_feat_most', 'tier': 'hard', 'type': 'feature', 'prompt': '변의 개수가 가장 많은 도형은?',
     'choices': ['hexagon', 'pentagon', 'square', 'triangle'], 'answer': 'hexagon',
     'why': '육각형은 변이 6개로 가장 많아요.'},
    {'id': 'sh_h_feat_rhombus', 'tier': 'hard', 'type': 'feature', 'prompt': '네 변의 길이가 모두 같지만 네 각이 반듯하지 않은 도형은?',
     'choices': ['diamond', 'square', 'rectangle', 'triangle'], 'answer': 'diamond',
     'why': '마름모는 네 변이 같지만 각이 반듯하지 않아요.'},
    {'id': 'sh_h_feat_arc', 'tier': 'hard', 'type': 'feature', 'prompt': '굽은 선 1개와 곧은 선 1개로 둘러싸인 도형은?',
     'choices': ['semicircle', 'circle', 'triangle', 'star'], 'answer': 'semicircle',
     'why': '반원은 굽은 선과 곧은 선 하나씩으로 둘러싸여요.'},
    {'id': 'sh_h_comb_square', 'tier': 'hard', 'type': 'combine', 'prompt': '똑같은 세모 2개를 가장 긴 변끼리 붙이면 어떤 모양이 될까요?',
     'choices': ['square', 'diamond', 'rectangle', 'pentagon'], 'answer': 'square',
     'why': '세모 두 개를 가장 긴 변끼리 붙이면 네모가 돼요.'},
    {'id': 'sh_h_comb_tri', 'tier': 'hard', 'type': 'combine', 'prompt': '네모 종이를 대각선으로 반 접으면 어떤 모양이 될까요?',
     'choices': ['triangle', 'rectangle', 'semicircle', 'diamond'], 'answer': 'triangle',
     'why': '네모를 대각선으로 반 접으면 세모가 돼요.'},
    {'id': 'sh_h_comb_circle', 'tier': 'hard', 'type': 'combine', 'prompt': '반원 2개를 곧은 선끼리 마주 붙이면 어떤 모양이 될까요?',
     'choices': ['circle', 'heart', 'diamond', 'triangle'], 'answer': 'circle',
     'why': '반원 두 개를 붙이면 동그란 원이 돼요.'},
    {'id': 'sh_h_comb_sq2', 'tier': 'hard', 'type': 'combine', 'prompt': '길쭉한 직사각형을 반으로 자르면 두 개의 어떤 모양이 될까요?',
     'choices': ['square', 'triangle', 'circle', 'diamond'], 'answer': 'square',
     'why': '길쭉한 직사각형을 반으로 자르면 네모 두 개가 돼요.'},
]


# ---------------------------------------------------------------------------
# 3) 패턴 이어 붙이기 (#30) — 36개 규칙 변형(시드 생성기는 play-games.js)
# ---------------------------------------------------------------------------
PATTERN_SHAPES = ['circle', 'triangle', 'square', 'diamond', 'star', 'heart', 'hexagon', 'semicircle']
PATTERN_COLORS = ['coral', 'sky', 'sun', 'leaf', 'grape', 'mint', 'pink', 'amber']


def _pat_variants():
    v = []

    def add(vid, tier, kind, length, blank='end', **kw):
        d = {'id': vid, 'tier': tier, 'kind': kind, 'length': length, 'blank': blank}
        d.update(kw)
        v.append(d)

    # easy 8
    add('ab-color', 'easy', 'cycle', 6, attr='color', pat=[0, 1])
    add('ab-shape', 'easy', 'cycle', 6, attr='shape', pat=[0, 1])
    add('aab-color', 'easy', 'cycle', 7, attr='color', pat=[0, 0, 1])
    add('aab-shape', 'easy', 'cycle', 7, attr='shape', pat=[0, 0, 1])
    add('abb-color', 'easy', 'cycle', 7, attr='color', pat=[0, 1, 1])
    add('abb-shape', 'easy', 'cycle', 7, attr='shape', pat=[0, 1, 1])
    add('aba-color', 'easy', 'cycle', 7, attr='color', pat=[0, 1, 0])
    add('aba-shape', 'easy', 'cycle', 7, attr='shape', pat=[0, 1, 0])
    # mid 14
    add('abc-color', 'mid', 'cycle', 7, attr='color', pat=[0, 1, 2])
    add('abc-shape', 'mid', 'cycle', 7, attr='shape', pat=[0, 1, 2])
    add('aabb-color', 'mid', 'cycle', 8, attr='color', pat=[0, 0, 1, 1])
    add('aabb-shape', 'mid', 'cycle', 8, attr='shape', pat=[0, 0, 1, 1])
    add('ab-mid-color', 'mid', 'cycle', 7, blank='mid', attr='color', pat=[0, 1])
    add('ab-mid-shape', 'mid', 'cycle', 7, blank='mid', attr='shape', pat=[0, 1])
    add('aab-mid-color', 'mid', 'cycle', 7, blank='mid', attr='color', pat=[0, 0, 1])
    add('aab-mid-shape', 'mid', 'cycle', 7, blank='mid', attr='shape', pat=[0, 0, 1])
    add('abb-mid-color', 'mid', 'cycle', 7, blank='mid', attr='color', pat=[0, 1, 1])
    add('abb-mid-shape', 'mid', 'cycle', 7, blank='mid', attr='shape', pat=[0, 1, 1])
    add('abc-mid-color', 'mid', 'cycle', 7, blank='mid', attr='color', pat=[0, 1, 2])
    add('abc-mid-shape', 'mid', 'cycle', 7, blank='mid', attr='shape', pat=[0, 1, 2])
    add('aabb-mid-color', 'mid', 'cycle', 8, blank='mid', attr='color', pat=[0, 0, 1, 1])
    add('aabb-mid-shape', 'mid', 'cycle', 8, blank='mid', attr='shape', pat=[0, 0, 1, 1])
    # hard 14
    add('dual-s2-c3', 'hard', 'dual', 8, shape_pat=[0, 1], color_pat=[0, 1, 2])
    add('dual-s3-c2', 'hard', 'dual', 8, shape_pat=[0, 1, 2], color_pat=[0, 1])
    add('dual-s2-c2', 'hard', 'dual', 7, shape_pat=[0, 1], color_pat=[0, 1])
    add('dual-s3-c3', 'hard', 'dual', 8, shape_pat=[0, 1, 2], color_pat=[0, 1, 2])
    add('dual-s2-c3-mid', 'hard', 'dual', 8, blank='mid', shape_pat=[0, 1], color_pat=[0, 1, 2])
    add('size-up', 'hard', 'size', 6, size_dir='up')
    add('size-down', 'hard', 'size', 6, size_dir='down')
    add('size-up-7', 'hard', 'size', 7, size_dir='up')
    add('abcd-color', 'hard', 'cycle', 8, attr='color', pat=[0, 1, 2, 3])
    add('abcd-shape', 'hard', 'cycle', 8, attr='shape', pat=[0, 1, 2, 3])
    add('abcd-mid-color', 'hard', 'cycle', 8, blank='mid', attr='color', pat=[0, 1, 2, 3])
    add('rot-45', 'hard', 'rot', 6, step=45)
    add('rot-90', 'hard', 'rot', 6, step=90)
    add('rot-45-mid', 'hard', 'rot', 7, blank='mid', step=45)
    return v


PATTERN_VARIANTS = _pat_variants()

GAMES_META = [
    {'id': 'shadow', 'no': 33, 'name': '그림자 맞추기', 'desc': '까만 그림자를 보고 어떤 물건일까 찾아봐',
     'glyph': 'shadow', 'roundSize': 8, 'accent': '#5B6C8F', 'soft': '#E3E8F5', 'edge': '#AEB9D6'},
    {'id': 'shape', 'no': 29, 'name': '도형 퍼즐', 'desc': '빈칸에 맞는 도형을 찾고, 모양을 이어 붙여요',
     'glyph': 'shape', 'roundSize': 8, 'accent': '#16776F', 'soft': '#D6F0EC', 'edge': '#8CCBC5'},
    {'id': 'pattern', 'no': 30, 'name': '패턴 이어 붙이기', 'desc': '알록달록 규칙을 찾아 다음 모양을 이어 붙여요',
     'glyph': 'pattern', 'roundSize': 8, 'accent': '#B0541A', 'soft': '#FFE6CF', 'edge': '#E8B48B'},
    {'id': 'story', 'no': 13, 'name': '3컷 순서 배열', 'desc': '세 장면을 차례로 눌러 이야기 순서를 맞춰요',
     'glyph': 'story', 'roundSize': 6, 'accent': '#7A4AA8', 'soft': '#EBDFF9', 'edge': '#BFA3E3'},
    {'id': 'safety', 'no': 41, 'name': '생활 안전 O/X', 'desc': '안전한지 위험한지 O와 X로 골라요',
     'glyph': 'safety', 'roundSize': 8, 'accent': '#2F8F5B', 'soft': '#D8F2E1', 'edge': '#9AD3B0'},
]


# ---------------------------------------------------------------------------
# 4) 3컷 순서 배열 (#13) — 18개 오리지널 이야기(easy 6 · mid 6 · hard 6)
# ---------------------------------------------------------------------------

def _kid(cx=100, cy=74, shirt=None, hair=None, mood='happy'):
    sh = P['coral'] if shirt is None else shirt
    hr = P['brown'] if hair is None else hair
    s = ''
    s += R(cx - 13, cy + 10, 26, 30, sh, 10)
    s += C(cx, cy - 4, 17, P['skin'])
    s += PA(f'M{cx - 17} {cy - 6} A17 17 0 0 1 {cx + 17} {cy - 6} Q{cx} {cy - 22} {cx - 17} {cy - 6} Z', hr)
    s += face(cx, cy - 2, 12, mood)
    s += LN(cx - 14, cy + 22, cx - 24, cy + 36, P['skin'], 5)
    s += LN(cx + 14, cy + 22, cx + 24, cy + 36, P['skin'], 5)
    s += LN(cx - 7, cy + 40, cx - 12, cy + 56, P['dark'], 6)
    s += LN(cx + 7, cy + 40, cx + 12, cy + 56, P['dark'], 6)
    return s


def _toothbrush(cx=70, cy=60, rot=-20):
    return (f'<g transform="translate({cx} {cy}) rotate({rot})">'
            + R(-5, -26, 10, 48, P['sky'], 4) + R(-7, -34, 14, 14, P['white'], 4)
            + LN(-2, -32, -2, -24, P['mint'], 2) + LN(3, -32, 3, -24, P['mint'], 2) + '</g>')


def _cake(cx=100, cy=90, candles=0, lit=False):
    s = EL(cx, cy + 26, 52, 10, P['white'], P['gray'], 2)
    s += R(cx - 42, cy - 6, 84, 30, P['pink'], 10) + R(cx - 42, cy - 18, 84, 16, P['white'], 8)
    s += PA(f'M{cx - 38} {cy - 6} q10 10 20 0 q10 10 20 0 q10 10 20 0 q10 10 18 0', 'none', P['red'], 3)
    for i in range(candles):
        x = cx - (candles - 1) * 9 + i * 18
        s += R(x - 3, cy - 40, 6, 24, [P['sky'], P['sun'], P['leaf'], P['lav']][i % 4], 2)
        if lit:
            s += PA(f'M{x} {cy - 52} q-6 6 0 10 q6 -4 0 -10 z', P['orange'], P['red'], 2)
    return s


def _backpack(cx=100, cy=74, open_=False):
    s = R(cx - 30, cy - 24, 60, 54, P['sky'], 14)
    s += R(cx - 20, cy - 2, 40, 24, P['white'], 10) + R(cx - 20, cy - 40, 40, 18, P['lav'], 10)
    s += PA(f'M{cx - 10} {cy - 46} q10 -12 20 0', 'none', P['ink'], 3)
    if open_:
        s += R(cx - 26, cy - 52, 18, 24, P['sun'], 3) + R(cx - 6, cy - 54, 18, 24, P['coral'], 3)
    return s


def _bus(cx=100, cy=80):
    s = R(cx - 62, cy - 32, 124, 56, P['sun'], 14)
    s += R(cx - 52, cy - 24, 38, 22, P['sky'], 6) + R(cx - 6, cy - 24, 38, 22, P['sky'], 6)
    s += R(cx + 40, cy - 24, 10, 46, P['white'], 4)
    s += C(cx - 36, cy + 28, 13, P['dark']) + C(cx - 36, cy + 28, 5, P['gray'])
    s += C(cx + 36, cy + 28, 13, P['dark']) + C(cx + 36, cy + 28, 5, P['gray'])
    return s


def _umbrella(cx=100, cy=66, r=50, open_=True, color=None):
    col = P['red'] if color is None else color
    if not open_:
        return f'<g transform="translate({cx} {cy}) rotate(32)">' + R(-6, -34, 12, 66, col, 6) + PA('M0 32 q0 12 -12 12', 'none', P['ink'], 4) + '</g>'
    s = PA(f'M{cx - r} {cy + 14} A{r} {r} 0 0 1 {cx + r} {cy + 14}', col, P['ink'], 3)
    s += PA(f'M{cx - r} {cy + 14} q{r * 0.4} 12 {r * 0.66} 0 q{r * 0.34} 12 {r * 0.66} 0 q{r * 0.34} 12 {r * 0.68} 0', P['white'], P['ink'], 3)
    s += LN(cx, cy - r + 6, cx, cy + 46, P['ink'], 4) + PA(f'M{cx} {cy + 46} q0 12 -12 12', 'none', P['ink'], 4)
    return s


# ---- 이야기 장면 54컷 ----
def st_seed_plant():
    return svg(R(0, 100, 200, 40, P['soil'], 0, 'none') + PA('M0 100 Q50 88 100 100 Q150 112 200 100 L200 140 L0 140 Z', P['soil'], 'none')
               + EL(100, 106, 12, 8, P['brown']) + C(100, 104, 3, P['sand'], 'none')
               + PA('M126 78 L146 106 L160 100', 'none', P['ink'], 5) + PG('118,84 136,76 128,100', P['gray']),
               P['sky'])


def st_sprout():
    return svg(PA('M0 106 Q50 94 100 106 Q150 118 200 106 L200 140 L0 140 Z', P['soil'], 'none')
               + PA('M100 106 Q98 86 102 68', 'none', P['leaf'], 5)
               + leaf_shape(102, 78, 0.72, -32, P['leaf']) + leaf_shape(100, 88, 0.72, 205, P['leaf'])
               + sun(166, 30, 14), P['sky'])


def st_flower():
    s = PA('M100 118 Q98 88 100 62', 'none', P['leaf'], 6)
    for a in range(5):
        import math
        ang = a * 2 * math.pi / 5 - math.pi / 2
        s += C(100 + math.cos(ang) * 22, 48 + math.sin(ang) * 22, 14, P['pink'])
    s += C(100, 48, 12, P['sun']) + face(100, 48, 8, 'happy')
    s += leaf_shape(100, 88, 0.8, 20, P['leaf']) + leaf_shape(100, 102, 0.8, 160, P['leaf'])
    s += PA('M0 124 Q100 112 200 124 L200 140 L0 140 Z', P['leaf'], 'none')
    return svg(s, P['sky'])


def st_wake():
    return svg(R(22, 20, 74, 62, P['white'], 12) + R(28, 26, 62, 50, P['sky'], 8)
               + sun(70, 50, 12) + LN(59, 20, 59, 82, P['ink'], 4) + LN(22, 51, 96, 51, P['ink'], 4)
               + C(146, 88, 26, P['white']) + C(146, 88, 18, P['mint'], 'none') + _toothbrush(146, 76, -25)
               + R(168, 66, 16, 42, P['lav'], 6), P['sand'])


def st_dress():
    s = PA('M100 24 L100 44', 'none', P['ink'], 4)
    s += PA('M100 40 Q78 34 76 46 Q88 50 100 44 Q112 50 124 46 Q122 34 100 40 Z', 'none', P['ink'], 4)
    s += PA('M74 58 L126 58 L146 92 L128 98 L122 82 L122 124 L78 124 L78 82 L72 98 L54 92 Z', P['coral'])
    s += PA('M86 58 Q100 72 114 58', 'none', P['white'], 4)
    s += sparkle(44, 40, 0.8) + sparkle(158, 54, 0.8)
    return svg(s, P['lav'])


def st_school():
    s = R(98, 46, 78, 72, P['white'], 8) + PG('88,48 137,16 186,48', P['coral'])
    s += R(128, 84, 18, 34, P['wood'], 4) + R(108, 60, 14, 14, P['sky'], 3) + R(154, 60, 14, 14, P['sky'], 3)
    s += C(137, 42, 10, P['sun']) + LN(137, 28, 137, 40, P['ink'], 2)
    s += _backpack(46, 86) + sun(26, 30, 12)
    return svg(s, P['sky'])


def st_clouds():
    return svg(sun(164, 28, 15) + cloud(64, 44, 1.0) + cloud(120, 60, 0.85, P['gray']) + cloud(48, 88, 0.7, P['gray']), P['sky'])


def st_rain():
    s = cloud(100, 38, 1.25, P['gray'], P['ink'])
    for i, (x, y) in enumerate([(62, 70), (86, 80), (112, 70), (136, 80), (74, 96), (100, 108), (124, 96)]):
        s += raindrop(x, y, 1.1)
    s += EL(100, 128, 46, 8, P['water'], P['blue'], 2)
    return svg(s, '#DCE9F5')


def st_rainbow():
    return svg(rainbow(100, 112, 68) + cloud(40, 100, 0.8) + cloud(160, 100, 0.8) + sun(166, 28, 13), P['sky'])


def st_egg_crack():
    s = EL(100, 104, 48, 14, P['white'], P['gray'], 2)
    s += PA('M100 30 C76 30 66 66 66 88 C66 108 80 116 100 116 C120 116 134 108 134 88 C134 66 124 30 100 30 Z', P['white'])
    s += PA('M78 64 L88 74 L98 62 L108 76 L118 64 L128 74', 'none', P['ink'], 3)
    s += sparkle(56, 46, 0.9) + sparkle(146, 58, 0.8)
    return svg(s, P['sun'])


def st_chick():
    s = EL(100, 120, 54, 10, P['white'], P['gray'], 2)
    s += PG('72,112 60,100 84,102', P['white']) + PG('128,112 140,100 116,102', P['white'])
    s += C(100, 80, 28, P['sun']) + C(100, 66, 22, P['sun'])
    s += C(92, 62, 3, P['ink'], 'none') + C(108, 62, 3, P['ink'], 'none')
    s += PG('100,68 112,73 100,78', P['orange'])
    s += PA('M88 96 Q100 104 112 96', 'none', P['ink'], 2.5)
    s += sparkle(52, 42, 0.8) + sparkle(150, 50, 0.8)
    return svg(s, P['sky'])


def st_hen():
    s = EL(100, 122, 56, 10, P['white'], P['gray'], 2)
    s += PA('M70 104 Q54 96 58 82 Q72 86 78 94', P['brown'])
    s += EL(100, 88, 42, 30, P['coral']) + C(128, 62, 20, P['coral'])
    s += PA('M122 42 q6 -12 12 -4 q6 -10 10 2 q8 -2 4 10 z', P['red'])
    s += C(136, 58, 3, P['ink'], 'none') + PG('146,62 160,68 146,72', P['sun'])
    s += PA('M118 76 q6 10 0 18', 'none', P['red'], 4) + LN(88, 116, 88, 126, P['orange'], 4) + LN(110, 116, 110, 126, P['orange'], 4)
    return svg(s, P['mint'])


def st_soap():
    s = R(18, 92, 164, 34, P['water'], 10, 'none')
    s += PA('M146 22 L146 56 Q146 68 132 68', 'none', P['gray'], 8)
    s += LN(146, 40, 168, 40, P['gray'], 5)
    s += PA('M70 74 q14 -18 28 0 q14 14 28 0 l0 30 q-28 16 -56 0 z', P['skin'])
    s += R(122, 78, 26, 18, P['pink'], 8) + bubble_row(84, 66, 4, 5)
    return svg(s, P['sky'])


def st_bubbles():
    s = PA('M60 84 q14 -20 28 0 q14 14 28 0 l0 32 q-28 16 -56 0 z', P['skin'])
    s += PA('M112 84 q14 -20 28 0 q14 14 28 0 l0 32 q-28 16 -56 0 z', P['skin'])
    s += bubble_row(48, 44, 7, 8, 16) + bubble_row(58, 76, 6, 6, 18) + sparkle(160, 36, 0.8)
    return svg(s, P['sky'])


def st_towel():
    s = PA('M66 78 q14 -18 28 0 q14 14 28 0 l0 30 q-28 16 -56 0 z', P['skin'])
    s += R(108, 52, 58, 68, P['pink'], 10) + LN(116, 78, 158, 78, P['white'], 4) + LN(116, 96, 158, 96, P['white'], 4)
    s += sparkle(48, 44, 0.8) + sparkle(168, 36, 0.7)
    return svg(s, P['mint'])


def st_wash_apple():
    s = R(24, 98, 152, 28, P['water'], 10, 'none')
    s += PA('M142 16 L142 56 Q142 68 128 68', 'none', P['gray'], 8) + LN(142, 36, 166, 36, P['gray'], 5)
    s += C(94, 78, 28, P['red']) + PA('M94 50 q6 -8 12 -2', 'none', P['ink'], 3) + leaf_shape(98, 50, 0.6, -20, P['leaf'])
    s += raindrop(124, 54, 0.9) + raindrop(128, 74, 0.8) + bubble_row(64, 58, 3, 4, 10)
    return svg(s, P['sky'])


def st_cut_apple():
    s = R(36, 86, 128, 26, P['wood'], 10)
    s += C(72, 72, 22, P['red']) + C(72, 72, 16, P['white'], 'none') + C(72, 72, 5, P['brown'], 'none')
    s += C(118, 76, 22, P['red']) + C(118, 76, 16, P['white'], 'none') + C(118, 76, 5, P['brown'], 'none')
    s += PA('M146 30 L170 74 L154 84 L132 40 Z', P['gray']) + PA('M146 30 L170 74', 'none', P['white'], 2)
    return svg(s, P['sand'])


def st_eat_apple():
    s = EL(112, 118, 60, 12, P['white'], P['gray'], 2)
    s += C(90, 102, 15, P['red']) + C(90, 102, 10, P['white'], 'none')
    s += PG('116,94 132,94 124,110', P['red']) + C(146, 102, 13, P['red']) + C(146, 102, 8, P['white'], 'none')
    s += _kid(54, 74, P['sun']) + PA('M42 84 q10 8 20 0', 'none', P['ink'], 3)
    return svg(s, P['mint'])


def st_mix_bowl():
    s = PA('M44 74 h112 q-6 46 -56 46 q-50 0 -56 -46 z', P['sky'])
    s += EL(100, 74, 56, 12, P['white'], P['ink'], 3) + C(84, 70, 10, P['sun'], 'none') + C(110, 68, 8, P['white'], 'none')
    s += R(20, 40, 34, 48, P['white'], 6) + PA('M28 40 q10 -12 18 0', 'none', P['wood'], 3)
    s += EL(154, 62, 14, 18, P['white']) + C(164, 62, 6, P['sun'], 'none')
    s += PA('M160 22 L146 70', 'none', P['ink'], 3) + PA('M146 70 q-10 8 -14 0 q6 -8 14 -8 q10 -2 12 8', 'none', P['ink'], 2.5)
    return svg(s, P['pink'])


def st_oven():
    s = R(40, 28, 120, 98, P['gray'], 12) + R(54, 56, 92, 54, P['dark'], 8)
    s += R(60, 62, 80, 42, P['sun'], 6) + EL(100, 84, 26, 12, P['brown']) + EL(100, 78, 24, 12, P['pink'])
    s += C(56, 44, 5, P['coral'], 'none') + C(74, 44, 5, P['sun'], 'none') + C(92, 44, 5, P['leaf'], 'none')
    s += LN(52, 70, 52, 92, P['ink'], 3) + PA('M62 36 q38 -10 76 0', 'none', P['white'], 2)
    return svg(s, P['lav'])


def st_cake():
    return svg(_cake(100, 80, 1, True) + sparkle(40, 40, 0.9) + sparkle(160, 44, 0.9) + sparkle(52, 100, 0.7), P['sky'])


def st_snowball():
    s = ''
    for x, y in [(36, 26), (72, 44), (142, 28), (168, 62), (58, 70), (128, 74)]:
        s += C(x, y, 4, P['white'], P['sky'], 2)
    s += C(100, 96, 30, P['white']) + C(84, 84, 8, P['skin']) + C(118, 84, 8, P['skin'])
    s += PA('M84 84 q10 -14 34 0', 'none', P['ink'], 3) + sparkle(160, 106, 0.7, P['sky'])
    return svg(s, '#DCE9F5')


def st_stack_snow():
    s = C(100, 106, 32, P['white']) + C(104, 68, 22, P['white'])
    s += C(96, 64, 3, P['ink'], 'none') + C(112, 64, 3, P['ink'], 'none') + PG('104,70 116,74 104,78', P['orange'])
    s += _kid(38, 66, P['coral']) + sun(168, 26, 12)
    return svg(s, '#DCE9F5')


def st_snowman():
    s = C(100, 112, 34, P['white']) + C(100, 68, 24, P['white']) + C(100, 68, 24, P['white'])
    s += C(92, 64, 3, P['ink'], 'none') + C(108, 64, 3, P['ink'], 'none') + PG('100,70 114,76 100,80', P['orange'])
    s += PA('M84 62 q-14 -10 -20 -20 M116 62 q14 -10 20 -20', 'none', P['brown'], 4)
    s += R(78, 34, 44, 14, P['dark'], 6) + R(88, 22, 24, 16, P['dark'], 4)
    s += PA('M76 84 q24 14 48 0', 'none', P['red'], 8) + PA('M104 90 q4 18 -8 28', 'none', P['red'], 6)
    s += C(92, 112, 4, P['ink'], 'none') + C(108, 112, 4, P['ink'], 'none')
    return svg(s, '#DCE9F5')


def st_umbrella_get():
    s = R(20, 18, 82, 58, P['white'], 12) + R(26, 24, 70, 46, P['sky'], 8) + LN(61, 18, 61, 76, P['ink'], 4)
    for x, y in [(40, 36), (72, 44), (52, 58)]:
        s += raindrop(x, y, 0.8)
    s += _umbrella(140, 72, 32, False, P['red']) + EL(140, 120, 28, 6, P['water'], P['blue'], 2)
    return svg(s, P['sand'])


def st_umbrella_open():
    return svg(_umbrella(100, 68, 54, True, P['coral']) + sun(170, 26, 12) + bubble_row(34, 100, 4, 4, 10), P['sky'])


def st_rain_walk():
    s = _kid(94, 70, P['sun']) + _umbrella(100, 56, 46, True, P['sky'])
    for x, y in [(36, 28), (52, 46), (158, 34), (172, 62), (40, 78)]:
        s += raindrop(x, y, 0.9)
    s += EL(150, 124, 26, 6, P['water'], P['blue'], 2) + EL(56, 126, 18, 5, P['water'], P['blue'], 2)
    return svg(s, '#DCE9F5')


def st_bus_wait():
    s = LN(44, 30, 44, 116, P['ink'], 5) + C(44, 28, 12, P['blue']) + R(28, 28, 32, 20, P['blue'], 5)
    s += R(96, 100, 74, 10, P['wood'], 4) + _kid(118, 62, P['mint'])
    s += LN(150, 110, 150, 126, P['ink'], 4)
    return svg(s, P['sky'])


def st_bus_board():
    s = _bus(92, 74) + R(134, 62, 20, 46, P['white'], 4) + _kid(166, 66, P['sun'])
    s += LN(160, 118, 160, 128, P['ink'], 4) + LN(176, 118, 176, 128, P['ink'], 4)
    return svg(s, P['sand'])


def st_bus_seat():
    s = R(48, 38, 44, 66, P['lav'], 16) + R(48, 96, 74, 18, P['lav'], 8)
    s += _kid(84, 64, P['sun']) + PA('M52 78 Q84 100 118 86', 'none', P['red'], 7)
    s += R(112, 80, 14, 10, P['gray'], 3) + C(50, 122, 6, P['dark']) + C(114, 122, 6, P['dark'])
    return svg(s, P['mint'])


def st_laundry_basket():
    s = PA('M48 78 L152 78 L140 124 L60 124 Z', P['wood'])
    s += PA('M58 78 Q70 54 90 76 Q104 50 122 76 Q136 58 146 78', P['sky'])
    s += C(74, 62, 12, P['coral']) + C(112, 58, 13, P['sun']) + C(136, 68, 10, P['pink'])
    s += LN(70, 92, 130, 92, P['brown'], 3) + LN(68, 106, 132, 106, P['brown'], 3)
    return svg(s, P['lav'])


def st_washer():
    s = R(46, 26, 108, 100, P['white'], 16) + C(100, 78, 34, P['sky']) + C(100, 78, 24, P['water'], P['blue'], 2)
    s += bubble_row(84, 70, 4, 5, 10) + C(78, 90, 6, P['white'], P['sky'], 2) + C(112, 86, 7, P['white'], P['sky'], 2)
    s += R(56, 34, 14, 8, P['mint'], 3) + C(138, 40, 5, P['sun'], 'none')
    s += R(150, 82, 20, 36, P['pink'], 6) + PA('M154 82 q6 -8 12 0', 'none', P['ink'], 2.5)
    return svg(s, P['mint'])


def st_clothesline():
    s = LN(18, 40, 182, 40, P['brown'], 3) + LN(24, 34, 24, 124, P['ink'], 4) + LN(176, 34, 176, 124, P['ink'], 4)
    s += PA('M48 42 L78 42 L88 68 L78 72 L74 60 L74 98 L52 98 L52 60 L48 72 L38 68 Z', P['sky'])
    s += R(104, 44, 10, 8, P['wood'], 2) + R(104, 54, 30, 34, P['pink'], 5)
    s += R(146, 44, 10, 8, P['wood'], 2) + EL(156, 72, 12, 18, P['sun'])
    s += sun(170, 116, 0) + sun(28, 114, 0)
    return svg(s, P['sky'])


def st_letter_write():
    s = R(46, 30, 104, 76, P['white'], 6) + LN(58, 48, 102, 48, P['gray'], 3) + LN(58, 62, 92, 62, P['gray'], 3)
    s += PA('M104 46 q8 -8 16 0 q-8 12 -16 0 z', P['pink'], P['red'], 2)
    s += PG('130,34 156,106 142,112 116,42', P['sun']) + PG('130,34 136,26 162,98 156,106', P['orange'])
    return svg(s, P['sand'])


def st_letter_envelope():
    s = R(40, 50, 120, 68, P['white'], 8) + PA('M40 50 L100 96 L160 50', 'none', P['ink'], 3)
    s += PA('M40 118 L82 82 M160 118 L118 82', 'none', P['ink'], 3)
    s += R(70, 22, 60, 44, P['sun'], 4) + LN(80, 38, 114, 38, P['ink'], 2) + LN(80, 48, 104, 48, P['ink'], 2)
    return svg(s, P['mint'])


def st_mailbox():
    s = LN(100, 88, 100, 126, P['ink'], 6) + R(64, 44, 72, 46, P['red'], 16) + R(84, 56, 32, 8, P['dark'], 4)
    s += R(120, 28, 6, 24, P['sun'], 2) + R(112, 62, 44, 28, P['white'], 4) + PA('M112 62 L134 80 L156 62', 'none', P['ink'], 2.5)
    s += sun(38, 30, 12)
    return svg(s, P['sky'])


def st_pot_seed():
    s = PA('M62 78 L138 78 L128 126 L72 126 Z', P['coral']) + R(56, 70, 88, 12, P['coral'], 6)
    s += EL(100, 76, 34, 8, P['soil'], P['ink'], 3) + C(100, 72, 4, P['brown'], 'none')
    s += PA('M138 54 L158 78 L168 72', 'none', P['ink'], 4) + PG('132,58 146,52 140,72', P['gray'])
    return svg(s, P['sky'])


def st_water_sprout():
    s = PA('M84 118 L116 118 L110 96 L90 96 Z', P['coral']) + PA('M100 96 Q98 80 100 66', 'none', P['leaf'], 5)
    s += leaf_shape(100, 76, 0.6, -30, P['leaf']) + leaf_shape(100, 84, 0.6, 200, P['leaf'])
    s += PA('M30 52 L72 40 L88 56 L78 64 L36 72 Z', P['sky']) + PA('M88 56 L104 46 L102 58 Z', P['sky'])
    s += LN(42, 64, 68, 56, P['ink'], 4) + raindrop(80, 72, 0.8) + raindrop(92, 78, 0.8) + raindrop(70, 84, 0.8)
    s += sun(166, 30, 13)
    return svg(s, P['sky'])


def st_tomato():
    s = LN(100, 122, 100, 44, P['leaf'], 6) + LN(100, 80, 72, 64, P['leaf'], 4) + LN(100, 92, 130, 74, P['leaf'], 4)
    s += C(72, 60, 16, P['red']) + C(130, 70, 16, P['red']) + C(100, 44, 17, P['red']) + C(100, 66, 13, P['red'])
    s += leaf_shape(100, 38, 0.5, -90, P['leaf']) + leaf_shape(62, 56, 0.5, -120, P['leaf'])
    s += PA('M48 122 L152 122 L140 134 L60 134 Z', P['wood'], P['ink'], 3) + sun(166, 28, 13)
    return svg(s, P['sky'])


def st_fold_paper():
    s = R(44, 30, 112, 80, P['white'], 4) + PA('M100 30 L100 110', 'none', P['gray'], 3, 'stroke-dasharray="6 5"')
    s += PA('M60 50 L84 44 M60 64 L84 58', 'none', P['gray'], 2)
    s += sparkle(160, 40, 0.8) + sparkle(40, 96, 0.7)
    return svg(s, P['lav'])


def st_fold_wings():
    s = PG('40,92 160,44 104,98', P['white']) + PA('M40 92 L104 98 L160 44', 'none', P['ink'], 3)
    s += PA('M104 98 L112 114 L118 96', P['white'], P['ink'], 3)
    s += PA('M52 118 q22 -10 40 0 M138 116 q-18 8 -34 2', 'none', P['sky'], 3)
    return svg(s, P['lav'])


def st_fly_plane():
    s = '<g transform="translate(100 70) rotate(-14)">' + PG('0,0 74,-26 22,10', P['white']) + PG('22,10 74,-26 16,28', P['sky']) + PG('16,28 22,10 8,34', P['white']) + '</g>'
    s += cloud(44, 106, 0.9) + cloud(160, 36, 0.8) + PA('M26 76 q-12 4 -16 14 M34 92 q-12 4 -14 14', 'none', P['sky'], 3)
    s += sun(170, 104, 11)
    return svg(s, P['sky'])


def st_sunflower_seed():
    s = PA('M62 78 L138 78 L128 126 L72 126 Z', P['mint']) + R(56, 70, 88, 12, P['mint'], 6)
    s += EL(100, 76, 34, 8, P['soil'], P['ink'], 3) + C(96, 72, 4, P['dark'], 'none') + C(106, 74, 4, P['dark'], 'none')
    return svg(s, P['sun'])


def st_sunflower_water():
    s = PA('M50 122 L80 122 L75 102 L55 102 Z', P['mint']) + PA('M64 102 Q62 86 66 74', 'none', P['leaf'], 4)
    s += leaf_shape(66, 86, 0.5, -30, P['leaf']) + leaf_shape(64, 94, 0.5, 205, P['leaf'])
    s += PA('M100 62 L134 54 L146 68 L138 74 L106 78 Z', P['sky']) + PA('M146 68 L160 60 L158 70 Z', P['sky'])
    s += raindrop(140, 82, 0.8) + raindrop(152, 90, 0.7) + sun(170, 28, 12)
    s += PA('M160 110 q8 -12 16 0 q-8 4 -16 0 z', P['brown'], P['leaf'], 2)
    return svg(s, P['sky'])


def st_sunflower_bloom():
    s = PA('M100 126 Q98 92 100 52', 'none', P['leaf'], 7)
    import math
    for i in range(12):
        a = i * math.pi / 6
        s += C(100 + math.cos(a) * 26, 46 + math.sin(a) * 26, 11, P['sun'])
    s += C(100, 46, 16, P['brown']) + face(100, 46, 9, 'happy')
    s += leaf_shape(100, 86, 1.0, 15, P['leaf']) + leaf_shape(100, 104, 1.0, 165, P['leaf'])
    s += sun(166, 28, 13)
    return svg(s, P['sky'])


def st_open_bag():
    s = _backpack(100, 82, True) + C(60, 116, 4, P['sun'], 'none') + C(140, 34, 4, P['pink'], 'none')
    return svg(s, P['mint'])


def st_homework():
    s = R(42, 34, 116, 76, P['white'], 8) + LN(56, 54, 144, 54, P['gray'], 2) + LN(56, 70, 144, 70, P['gray'], 2) + LN(56, 86, 120, 86, P['gray'], 2)
    s += PA('M66 62 q4 -6 8 0 q4 -6 8 0 M84 78 q4 -6 8 0 q4 -6 8 0', 'none', P['ink'], 2)
    s += PG('146,30 168,98 158,102 136,38', P['coral']) + PG('146,30 150,24 172,92 168,98', P['sun'])
    return svg(s, P['lav'])


def st_pack_bag():
    s = _backpack(86, 76, False) + R(126, 54, 44, 36, P['sun'], 4) + LN(132, 66, 164, 66, P['ink'], 2)
    s += R(148, 96, 30, 12, P['pink'], 5) + C(50, 112, 4, P['sky'], 'none') + sparkle(160, 36, 0.8)
    return svg(s, P['mint'])


def st_toothpaste():
    s = _toothbrush(72, 68, -18) + R(110, 56, 64, 26, P['sky'], 10) + PG('174,62 188,69 174,76', P['white'])
    s += PA('M110 69 q-12 2 -16 0', 'none', P['mint'], 5) + sparkle(52, 34, 0.8) + bubble_row(112, 100, 4, 4, 10)
    return svg(s, P['pink'])


def st_brush_teeth():
    s = PA('M64 70 Q60 40 88 34 Q92 20 108 26 Q132 34 136 60 Q138 82 118 94 Q96 104 78 90 Q64 84 64 70 Z', P['white'])
    s += PA('M84 44 Q104 38 118 52 M82 60 Q104 54 122 68', 'none', P['sky'], 3)
    s += _toothbrush(148, 68, 28) + sparkle(40, 40, 0.9) + sparkle(160, 36, 0.8)
    return svg(s, P['mint'])


def st_rinse():
    s = R(64, 60, 72, 56, P['sky'], 14) + C(100, 72, 26, P['water'], P['blue'], 2) + bubble_row(84, 66, 4, 4, 9)
    s += PA('M50 34 L50 58 Q50 68 64 68', 'none', P['gray'], 7) + LN(64, 76, 136, 76, P['gray'], 5) + raindrop(112, 88, 0.7)
    return svg(s, P['mint'])


def st_balloons():
    s = ''
    cols = [P['red'], P['sky'], P['sun'], P['pink'], P['lav']]
    for i, c in enumerate(cols):
        x = 36 + i * 32
        y = 44 + (i % 2) * 14
        s += EL(x, y, 15, 19, c) + PA(f'M{x} {y + 18} q0 18 {6 - i * 3} 36', 'none', P['ink'], 2) + PA(f'M{x} {y + 18} l-4 4 l8 0 z', c, P['ink'], 1.5)
    s += _kid(100, 98, P['mint'])
    return svg(s, P['sky'])


def st_candles():
    return svg(_cake(100, 82, 3, True) + sparkle(40, 42, 0.9) + sparkle(162, 46, 0.8), P['lav'])


def st_party():
    s = _cake(112, 88, 3, False) + _kid(48, 74, P['sun']) + _kid(160, 78, P['sky'])
    s += sparkle(30, 34, 0.9) + sparkle(100, 28, 0.8) + sparkle(176, 30, 0.9)
    s += C(76, 40, 4, P['coral'], 'none') + C(132, 44, 4, P['mint'], 'none') + C(104, 54, 3, P['sun'], 'none')
    return svg(s, P['pink'])


STORY_ITEMS = [
    {'id': 'st_seed_flower', 'tier': 'easy', 'title': '씨앗에서 꽃까지', 'cuts': [
        ('씨앗을 심어요', st_seed_plant), ('새싹이 돋아요', st_sprout), ('꽃이 활짝 펴요', st_flower)]},
    {'id': 'st_morning', 'tier': 'easy', 'title': '아침 준비', 'cuts': [
        ('일어나 양치해요', st_wake), ('옷을 입어요', st_dress), ('가방 메고 학교에 가요', st_school)]},
    {'id': 'st_rainbow', 'tier': 'easy', 'title': '비 온 뒤', 'cuts': [
        ('구름이 모여요', st_clouds), ('비가 내려요', st_rain), ('무지개가 떠요', st_rainbow)]},
    {'id': 'st_chick', 'tier': 'easy', 'title': '알에서 닭까지', 'cuts': [
        ('알이 쏙 깨져요', st_egg_crack), ('병아리가 나와요', st_chick), ('닭이 되었어요', st_hen)]},
    {'id': 'st_wash', 'tier': 'easy', 'title': '손 씻기', 'cuts': [
        ('손에 비누를 묻혀요', st_soap), ('거품으로 문질러요', st_bubbles), ('수건으로 닦아요', st_towel)]},
    {'id': 'st_apple', 'tier': 'easy', 'title': '사과 먹기', 'cuts': [
        ('사과를 씻어요', st_wash_apple), ('도마에서 잘라요', st_cut_apple), ('냠냠 먹어요', st_eat_apple)]},
    {'id': 'st_cake', 'tier': 'mid', 'title': '케이크 만들기', 'cuts': [
        ('밀가루와 달걀을 섞어요', st_mix_bowl), ('반죽을 오븐에 넣어요', st_oven), ('노릇노릇 케이크 완성!', st_cake)]},
    {'id': 'st_snowman', 'tier': 'mid', 'title': '눈사람 만들기', 'cuts': [
        ('눈을 뭉쳐 공을 만들어요', st_snowball), ('작은 공을 위에 올려요', st_stack_snow), ('눈사람 완성!', st_snowman)]},
    {'id': 'st_umbrella', 'tier': 'mid', 'title': '비 오는 날 우산', 'cuts': [
        ('비가 오는 걸 보고 우산을 꺼내요', st_umbrella_get), ('우산을 활짝 펴요', st_umbrella_open), ('빗속을 우산 쓰고 걸어요', st_rain_walk)]},
    {'id': 'st_bus', 'tier': 'mid', 'title': '버스 타기', 'cuts': [
        ('버스 정류장에서 기다려요', st_bus_wait), ('버스에 올라가요', st_bus_board), ('자리에 앉아 안전벨트를 매요', st_bus_seat)]},
    {'id': 'st_laundry', 'tier': 'mid', 'title': '빨래하기', 'cuts': [
        ('더러운 옷을 모아요', st_laundry_basket), ('세제를 넣고 빨래해요', st_washer), ('옷을 널어 말려요', st_clothesline)]},
    {'id': 'st_letter', 'tier': 'mid', 'title': '할아버지께 편지', 'cuts': [
        ('종이에 편지를 써요', st_letter_write), ('봉투에 넣어요', st_letter_envelope), ('우체통에 넣어요', st_mailbox)]},
    {'id': 'st_tomato', 'tier': 'hard', 'title': '토마토 키우기', 'cuts': [
        ('화분에 흙을 담고 씨앗을 심어요', st_pot_seed), ('매일 물을 주며 기다려요', st_water_sprout), ('토마토가 빨갛게 익어요', st_tomato)]},
    {'id': 'st_paper_plane', 'tier': 'hard', 'title': '종이비행기', 'cuts': [
        ('종이를 반으로 접어요', st_fold_paper), ('날개를 양쪽으로 접어요', st_fold_wings), ('위에서 날려 보내요', st_fly_plane)]},
    {'id': 'st_sunflower', 'tier': 'hard', 'title': '해바라기 키우기', 'cuts': [
        ('화분에 씨앗을 심어요', st_sunflower_seed), ('싹에 물을 주고 잡초를 뽑아요', st_sunflower_water), ('해바라기가 활짝 피어요', st_sunflower_bloom)]},
    {'id': 'st_school_prep', 'tier': 'hard', 'title': '학교 준비', 'cuts': [
        ('가방을 열고 책을 꺼내요', st_open_bag), ('오늘 배운 공책에 숙제를 써요', st_homework), ('다 마치고 가방에 챙겨요', st_pack_bag)]},
    {'id': 'st_brush_teeth', 'tier': 'hard', 'title': '이 닦기', 'cuts': [
        ('칫솔에 치약을 짜요', st_toothpaste), ('이를 위아래로 꼼꼼히 닦아요', st_brush_teeth), ('물에 헹구고 냉큼 뱉어요', st_rinse)]},
    {'id': 'st_birthday', 'tier': 'hard', 'title': '생일 축하', 'cuts': [
        ('풍선을 불어요', st_balloons), ('케이크에 촛불을 켜요', st_candles), ('촛불을 끄고 축하해요', st_party)]},
]


def build_stories():
    out = []
    for s in STORY_ITEMS:
        cuts = [{'cap': cap, 'svg': fn()} for cap, fn in s['cuts']]
        out.append({'id': s['id'], 'tier': s['tier'], 'title': s['title'], 'cuts': cuts})
    return out


# ---------------------------------------------------------------------------
# 5) 생활 안전 O/X (#41) — 36문항(easy 12 · mid 12 · hard 12)
# ---------------------------------------------------------------------------

def _traffic_light(active='red', x=160, y=26):
    s = R(x - 12, y, 24, 58, P['dark'], 8) + LN(x, y + 58, x, y + 86, P['ink'], 5)
    cols = [('red', P['red']), ('sun', P['sun']), ('leaf', P['leaf'])]
    for i, (nm, col) in enumerate(cols):
        on = (nm == active)
        s += C(x, y + 14 + i * 16, 6.5, col if on else P['gray'], P['ink'], 2)
        if on and nm == 'red':
            s += sparkle(x - 15, y + 10, 0.5, P['red']) + sparkle(x + 15, y + 18, 0.5, P['red'])
    return s


def _zebra(x=20, y=104, w=160):
    s = R(x, y, w, 26, P['gray'], 4, 'none')
    for i in range(6):
        s += PG(f'{x + 8 + i * 26},{y} {x + 22 + i * 26},{y} {x + 16 + i * 26},{y + 26} {x + 2 + i * 26},{y + 26}', P['white'], 'none')
    return s


def _outlet(x=100, y=60, spark=False):
    s = R(x - 22, y - 22, 44, 44, P['white'], 8) + C(x - 7, y - 2, 3, P['ink'], 'none') + C(x + 7, y - 2, 3, P['ink'], 'none')
    s += PG(f'{x - 2},{y + 6} {x + 2},{y + 6} {x + 4},{y + 14} {x - 4},{y + 14}', P['dark'], 'none')
    if spark:
        s += PG(f'{x - 30},{y - 30} {x - 22},{y - 24} {x - 30},{y - 22} {x - 20},{y - 14}', P['sun'], P['orange'], 2)
        s += PG(f'{x + 30},{y - 30} {x + 22},{y - 24} {x + 30},{y - 22} {x + 20},{y - 14}', P['sun'], P['orange'], 2)
    return s


def _elevator(x=60, y=28, w=80, h=92, open_=False):
    if open_:
        return R(x, y, w, h, P['gray'], 8) + R(x + 6, y + 6, w - 12, h - 10, P['dark'], 6) + PG(f'{x + w - 16},{y + 22} {x + w - 8},{y + 22} {x + w - 16},{y + 34}', P['sun'], 'none')
    return R(x, y, w, h, P['gray'], 8) + LN(x + w // 2, y + 4, x + w // 2, y + h - 4, P['ink'], 3) + R(x + w // 2 + 6, y + 40, 4, 14, P['ink'], 2)


def _escalator(x1=24, y1=110, x2=176, y2=40):
    s = LN(x1, y1, x2, y2, P['ink'], 7) + LN(x1 + 6, y1 + 10, x2 + 6, y2 + 10, P['gray'], 6)
    for i in range(1, 7):
        t = i / 7.0
        px = x1 + (x2 - x1) * t
        py = y1 + (y2 - y1) * t
        s += LN(px, py - 4, px + 6, py + 8, P['ink'], 2)
    s += LN(x2 - 4, y2 + 4, x2 - 4, y2 + 16, P['gray'], 5)
    return s


def _dog(x=130, y=84, loud=False):
    s = EL(x, y, 28, 20, P['wood']) + C(x + 22, y - 18, 16, P['wood'])
    s += PG(f'{x + 10},{y - 30} {x + 16},{y - 44} {x + 24},{y - 32}', P['brown']) + PG(f'{x + 28},{y - 32} {x + 40},{y - 42} {x + 38},{y - 26}', P['brown'])
    s += C(x + 28, y - 20, 2.5, P['ink'], 'none') + C(x + 38, y - 18, 3, P['ink'], 'none')
    s += PA(f'M{x + 40} {y - 10} q6 4 0 8', 'none', P['ink'], 2.5)
    s += LN(x - 14, y + 16, x - 14, y + 30, P['brown'], 4) + LN(x + 12, y + 16, x + 12, y + 30, P['brown'], 4)
    s += PA(f'M{x - 28} {y - 8} q-12 -12 2 -18', 'none', P['brown'], 5)
    if loud:
        for i in range(3):
            s += PA(f'M{x - 14 - i * 8} {y - 36} q-8 {6 + i * 2} 0 {12 + i * 4}', 'none', P['red'], 2)
    return s


def _phone119(x=100, y=66):
    s = R(x - 26, y - 34, 52, 76, P['dark'], 12) + R(x - 20, y - 24, 40, 56, P['white'], 6)
    s += '<text x="%d" y="%d" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" font-size="20" fill="%s">119</text>' % (x, y + 6, P['red'])
    s += C(x, y + 36, 4, P['gray'], 'none')
    return s


def _smoke(pts):
    s = ''
    for x, y, sc in pts:
        s += C(x, y, 14 * sc, P['gray'], P['ink'], 2, 'opacity="0.75"') + C(x - 10 * sc, y + 6 * sc, 10 * sc, P['gray'], 'none', 0, 'opacity="0.7"')
    return s


def _flame(x=100, y=78, s=1.0):
    return (PA(f'M{x} {y - 26 * s} Q{x + 16 * s} {y - 6 * s} {x + 8 * s} {y + 14 * s} Q{x} {y + 22 * s} {x - 8 * s} {y + 14 * s} Q{x - 16 * s} {y - 6 * s} {x} {y - 26 * s} Z', P['orange'], P['red'], 3)
            + PA(f'M{x} {y - 10 * s} Q{x + 8 * s} {y + 2 * s} {x} {y + 12 * s} Q{x - 8 * s} {y + 2 * s} {x} {y - 10 * s} Z', P['sun'], 'none'))


# ---- 안전 장면 ----
def sf_cross_green():
    s = _zebra(18, 106, 150) + _traffic_light('green', 168, 20)
    s += _kid(84, 56, P['sun']) + LN(70, 58, 56, 46, P['skin'], 5)
    return svg(s, P['sky'])


def sf_cross_red():
    s = _zebra(18, 106, 150) + _traffic_light('red', 168, 20)
    s += _kid(72, 58, P['coral'], mood='worry') + LN(58, 64, 42, 70, P['skin'], 5) + PA('M42 70 l-10 -4 M42 70 l-10 4', 'none', P['red'], 2.5)
    s += PA('M84 118 l10 -6 M100 118 l10 -6', 'none', P['ink'], 3)
    return svg(s, P['sky'])


def sf_seatbelt():
    s = R(50, 38, 44, 68, P['lav'], 16) + R(48, 98, 76, 18, P['lav'], 8)
    s += _kid(86, 66, P['sky']) + PA('M54 80 Q86 102 120 88', 'none', P['red'], 8) + R(114, 82, 14, 10, P['gray'], 3)
    s += C(52, 124, 6, P['dark']) + C(116, 124, 6, P['dark']) + sparkle(160, 40, 0.8)
    return svg(s, P['mint'])


def sf_helmet():
    s = C(70, 84, 26, P['sun']) + PA('M44 84 Q44 48 70 48 Q96 48 96 84 Z', P['sun'])
    s += PA('M52 74 q16 -8 32 0', 'none', P['white'], 3)
    s += C(132, 108, 22, P['dark']) + C(132, 108, 8, P['gray']) + LN(112, 108, 100, 96, P['red'], 4)
    s += LN(132, 108, 154, 108, P['red'], 4) + LN(154, 108, 154, 70, P['red'], 4) + LN(154, 70, 146, 70, P['ink'], 4)
    s += sparkle(162, 40, 0.8)
    return svg(s, P['sky'])


def sf_car_hide():
    s = R(52, 46, 120, 52, P['coral'], 14) + R(72, 30, 76, 28, P['white'], 10)
    s += C(76, 106, 14, P['dark']) + C(76, 106, 5, P['gray']) + C(150, 106, 14, P['dark']) + C(150, 106, 5, P['gray'])
    s += _kid(44, 78, P['lav'], mood='worry') + PA('M30 56 q10 -8 20 0', 'none', P['red'], 3)
    return svg(s, P['sand'])


def sf_wet_outlet():
    s = _outlet(118, 68, True) + PA('M42 84 q14 -18 28 0 q14 14 28 0 l0 24 q-28 14 -56 0 z', P['skin'])
    s += raindrop(54, 48, 1.0) + raindrop(70, 40, 0.9) + PA('M88 58 l12 -8 M88 66 l12 4', 'none', P['blue'], 3)
    return svg(s, '#DCE9F5')


def sf_hot_pot():
    s = R(44, 72, 76, 40, P['gray'], 10) + R(38, 64, 88, 12, P['ink'], 6) + LN(30, 82, 44, 82, P['ink'], 4) + LN(120, 82, 134, 82, P['ink'], 4)
    s += PA('M60 56 q-8 -10 0 -20 M82 56 q-8 -10 0 -20 M104 56 q-8 -10 0 -20', 'none', P['white'], 4)
    s += PA('M144 78 q14 -18 28 0 l0 24 q-24 12 -48 0 l0 -12 q8 -4 20 -12 z', P['skin'])
    s += PA('M160 62 q8 -8 16 0', 'none', P['red'], 3)
    return svg(s, P['pink'])


def sf_wet_floor():
    s = EL(100, 108, 66, 12, P['water'], P['blue'], 2) + PG('82,22 118,22 137,104 63,104', P['sun']) + LN(100, 40, 100, 70, P['ink'], 5)
    s += C(100, 82, 5, P['ink'], 'none') + raindrop(50, 36, 0.9) + raindrop(152, 42, 0.9)
    return svg(s, P['sky'])


def sf_window_lean():
    s = R(54, 20, 92, 78, P['white'], 10) + R(60, 26, 80, 66, P['sky'], 6) + LN(100, 20, 100, 98, P['ink'], 4) + LN(54, 59, 146, 59, P['ink'], 4)
    s += _kid(100, 88, P['coral'], mood='worry') + PA('M74 104 q26 14 52 0', 'none', P['ink'], 4) + cloud(74, 44, 0.5)
    s += PA('M128 34 l10 -8 M140 44 l12 -4', 'none', P['red'], 2.5)
    return svg(s, P['lav'])


def sf_medicine():
    s = R(84, 50, 70, 64, P['white'], 12) + R(76, 40, 86, 16, P['sky'], 6) + R(100, 74, 38, 24, P['white'], 4)
    s += LN(104, 86, 134, 86, P['red'], 4) + LN(119, 74, 119, 98, P['red'], 4)
    s += _kid(38, 74, P['sun']) + PA('M56 70 l20 -8', 'none', P['skin'], 6)
    s += C(46, 40, 16, P['skin']) + sparkle(162, 38, 0.8)
    return svg(s, P['mint'])


def sf_look_both():
    s = _zebra(18, 108, 164) + _kid(100, 60, P['sky']) + PG('70,30 54,34 70,40', P['sun']) + PG('130,30 146,34 130,40', P['sun'])
    s += C(80, 156, 0, P['ink'], 'none') if False else ''
    return svg(s, P['sky'])


def sf_lifeguard():
    s = R(24, 86, 152, 34, P['water'], 12, 'none') + R(112, 34, 64, 42, P['white'], 8) + PG('106,36 144,14 182,36', P['red'])
    s += C(144, 52, 10, P['skin']) + R(134, 62, 20, 18, P['red'], 6) + LN(160, 34, 160, 12, P['ink'], 3) + PG('160,12 176,16 160,22', P['red'])
    s += _kid(58, 62, P['sky']) + EL(58, 102, 26, 6, P['water'], P['blue'], 2)
    return svg(s, P['sky'])


def sf_elevator_hand():
    s = _elevator(64, 24, 84, 100) + PA('M102 70 q14 -18 36 0 l0 22 q-36 14 -72 0 l0 -10 q18 -6 36 -12 z', P['skin'])
    s += PA('M118 52 q10 -8 20 0', 'none', P['red'], 3) + sparkle(162, 38, 0.8, P['red'])
    return svg(s, P['sand'])


def sf_escalator_run():
    s = _escalator(22, 114, 178, 40) + _kid(92, 46, P['coral'], mood='worry') + PA('M112 62 l14 -8 M112 70 l14 4', 'none', P['red'], 2.5)
    return svg(s, P['sky'])


def sf_escalator_hold():
    s = _escalator(22, 114, 178, 40) + LN(104, 48, 104, 30, P['ink'], 4) + _kid(96, 40, P['sun']) + PA('M112 56 q14 -8 20 -14', 'none', P['skin'], 5)
    s += sparkle(162, 24, 0.8)
    return svg(s, P['sky'])


def sf_follow_stranger():
    s = _kid(46, 72, P['sky'], mood='worry') + R(120, 44, 34, 46, P['dark'], 10) + C(137, 34, 16, P['skin']) + PG('127,22 137,10 147,22', P['dark'])
    s += LN(126, 62, 108, 72, P['skin'], 5) + PA('M154 68 q12 6 18 14', 'none', P['red'], 3)
    s += R(84, 54, 26, 34, P['white'], 4) + LN(88, 64, 106, 64, P['gray'], 2) + LN(88, 74, 100, 74, P['gray'], 2)
    return svg(s, P['lav'])


def sf_stranger_candy():
    s = _kid(58, 72, P['sun'], mood='worry') + PA('M108 68 q20 -6 40 0', 'none', P['skin'], 8) + C(140, 68, 9, P['pink'])
    s += PG('148,68 160,60 160,76', P['pink']) + PG('132,68 120,60 120,76', P['pink'])
    s += R(120, 34, 34, 46, P['dark'], 10) + C(137, 26, 15, P['skin']) + PA('M126 16 q10 -10 22 0', 'none', P['ink'], 3)
    return svg(s, P['sand'])


def sf_pool_warmup():
    s = R(0, 100, 200, 40, P['water'], 0, 'none') + _kid(100, 48, P['sky']) + LN(80, 46, 46, 32, P['skin'], 6) + LN(120, 46, 154, 32, P['skin'], 6)
    s += LN(96, 66, 82, 92, P['dark'], 6) + LN(104, 66, 118, 92, P['dark'], 6) + sparkle(44, 22, 0.7) + sparkle(160, 22, 0.7)
    return svg(s, P['sky'])


def sf_deep_water():
    s = R(0, 84, 200, 56, P['blue'], 0, 'none') + PA('M0 84 q25 -8 50 0 q25 8 50 0 q25 -8 50 0 q25 8 50 0', 'none', P['water'], 5)
    s += _kid(100, 54, P['coral'], mood='worry') + LN(84, 74, 66, 92, P['skin'], 5) + LN(116, 74, 136, 92, P['skin'], 5)
    s += PA('M138 26 l14 -10 M152 42 l14 -6', 'none', P['red'], 3)
    return svg(s, '#B9DDF3')


def sf_dog_rush():
    s = _dog(126, 86, True) + _kid(48, 66, P['coral'], mood='worry') + PA('M62 52 q-10 -6 -18 0', 'none', P['red'], 3)
    return svg(s, P['mint'])


def sf_dog_permission():
    s = _dog(140, 88) + _kid(54, 66, P['sun']) + R(84, 36, 32, 52, P['sky'], 10) + C(100, 28, 13, P['skin'])
    s += LN(92, 70, 86, 84, P['skin'], 5) + sparkle(52, 28, 0.8)
    return svg(s, P['mint'])


def sf_slide_back():
    s = PG('38,116 52,112 118,44 106,34', P['sky']) + LN(106, 34, 116, 20, P['ink'], 5) + LN(58, 114, 58, 128, P['ink'], 5) + LN(46, 128, 76, 128, P['ink'], 5)
    s += _kid(112, 82, P['coral'], mood='worry') + PA('M132 66 l10 -8 M140 78 l12 -2', 'none', P['red'], 2.5)
    return svg(s, P['sand'])


def sf_knife_play():
    s = R(40, 96, 120, 16, P['wood'], 6) + PG('64,32 124,90 110,102 50,44', P['gray']) + PG('64,32 72,22 132,80 124,90', P['white'])
    s += R(122, 74, 34, 14, P['coral'], 5) + _kid(160, 70, P['sky'], mood='worry')
    s += PA('M58 60 l-10 -6 M54 70 l-12 2', 'none', P['red'], 3)
    return svg(s, P['pink'])


def sf_stairs_run():
    s = ''
    for i in range(5):
        s += R(24 + i * 30, 116 - i * 20, 34, 20 + i * 20, P['gray'], 2)
    s += _kid(118, 40, P['coral'], mood='worry') + PA('M136 74 l12 -6 M140 86 l14 2', 'none', P['red'], 2.5)
    return svg(s, P['sky'])


def sf_fire_low():
    s = _flame(154, 80, 0.8) + _smoke([(60, 26, 1.1), (88, 40, 1.3), (120, 26, 1.0)])
    s += _kid(70, 92, P['sky'], mood='worry') + R(62, 90, 42, 18, P['white'], 8) + PA('M56 74 q14 6 18 14', 'none', P['skin'], 5)
    s += PA('M28 84 l12 4 M28 104 l12 -4', 'none', P['leaf'], 3)
    return svg(s, '#DCE9F5')


def sf_fire_elevator():
    s = _elevator(56, 24, 88, 102) + _flame(158, 80, 0.7) + PA('M54 70 q-10 -8 -18 0 M46 86 q-10 -6 -18 2', 'none', P['red'], 3)
    return svg(s, P['lav'])


def sf_quake_desk():
    s = R(40, 56, 120, 16, P['wood'], 6) + LN(52, 72, 52, 118, P['ink'], 6) + LN(148, 72, 148, 118, P['ink'], 6)
    s += _kid(100, 70, P['sun'], mood='worry') + PA('M74 88 q26 -16 52 0', 'none', P['sky'], 6) + PA('M64 34 l-10 6 M140 34 l10 6', 'none', P['orange'], 3)
    return svg(s, P['sand'])


def sf_quake_window():
    s = R(72, 16, 64, 72, P['white'], 8) + R(78, 22, 52, 60, P['sky'], 5) + LN(104, 16, 104, 88, P['ink'], 4)
    s += _kid(128, 78, P['coral'], mood='worry') + PA('M154 56 l12 -8 M165 70 l12 -4', 'none', P['red'], 3)
    return svg(s, P['lav'])


def sf_119_call():
    s = _phone119(100, 66) + PA('M40 40 q8 -8 16 0 M48 40 q8 -8 16 0', 'none', P['leaf'], 3) + PA('M146 40 q8 -8 16 0 M154 40 q8 -8 16 0', 'none', P['leaf'], 3)
    s += C(36, 100, 14, P['red']) + LN(36, 86, 36, 100, P['white'], 4) + LN(36, 100, 44, 108, P['white'], 4)
    return svg(s, P['mint'])


def sf_prank_119():
    s = _phone119(100, 66) + _kid(42, 72, P['sun'], mood='worry') + PA('M56 44 q8 -8 16 0 M64 44 q8 -8 16 0', 'none', P['gray'], 3)
    s += PA('M146 36 l24 24 M170 36 l-24 24', 'none', P['red'], 5)
    return svg(s, P['pink'])


def sf_broken_glass():
    s = EL(100, 108, 66, 10, P['white'], P['gray'], 2) + PG('62,92 84,44 96,86', P['sky']) + PG('96,90 120,50 136,92', P['sky'])
    s += PG('46,96 62,68 68,98', P['white']) + PG('136,96 154,74 158,100', P['white']) + PA('M100 54 l8 10 l-6 12 l10 8', 'none', P['red'], 2.5)
    s += PA('M156 46 q14 -18 28 0 l0 24 q-24 12 -48 0 l0 -12 q8 -4 20 -12 z', P['skin']) + PA('M172 30 q8 -8 16 0', 'none', P['red'], 3)
    return svg(s, P['sand'])


def sf_gas_switch():
    s = R(40, 62, 74, 50, P['gray'], 10) + C(58, 74, 7, P['dark'], 'none') + C(86, 74, 7, P['dark'], 'none') + R(40, 96, 74, 16, P['dark'], 4)
    s += PA('M58 46 q-8 -12 0 -24 M86 46 q-8 -12 0 -24', 'none', P['gray'], 4)
    s += R(128, 44, 40, 30, P['white'], 3) + LN(148, 44, 148, 74, P['ink'], 3) + PG('118 30 l-10 8 l12 2 l-8 10', P['sun'], P['orange'], 2)
    return svg(s, P['pink'])


def sf_gas_window():
    s = R(46, 20, 82, 76, P['white'], 10) + PG('52,26 122,26 122,90 82,26 52,90', P['sky'], P['ink'], 3)
    s += LN(126, 30, 160, 22, P['ink'], 4)
    s += _kid(150, 78, P['sun']) + PA('M160 54 q12 -10 18 -2', 'none', P['leaf'], 4) + sparkle(160, 30, 0.7)
    return svg(s, P['mint'])


def sf_bathtub_drain():
    s = PA('M28 80 h144 v22 q0 18 -24 18 h-96 q-24 0 -24 -18 z', P['white']) + R(24, 74, 152, 12, P['gray'], 6)
    s += PA('M152 30 L152 62 Q152 72 140 72', 'none', P['gray'], 7) + LN(152, 50, 168, 50, P['gray'], 4)
    s += bubble_row(46, 80, 3, 5, 12) + C(172, 70, 4, P['sky'], 'none')
    s += PA('M40 122 q14 -12 28 0 q14 12 28 0', 'none', P['pink'], 8) + sparkle(162, 104, 0.7)
    return svg(s, P['sky'])


def sf_exit_sign():
    s = R(52, 18, 92, 30, P['leaf'], 6) + PG('72,26 72,40 84,40', P['white'], 'none') + PA('M72 33 l-8 -7 M72 33 l-8 7', 'none', P['leaf'], 3)
    s += R(14, 62, 172, 68, P['white'], 6) + _kid(128, 70, P['coral']) + LN(84, 74, 68, 64, P['skin'], 5)
    s += PA('M34 106 l14 -8 M34 106 l14 8', 'none', P['leaf'], 3)
    return svg(s, P['sky'])


def sf_fire_stairs():
    s = ''
    for i in range(5):
        s += R(24 + i * 30, 116 - i * 20, 34, 20 + i * 20, P['gray'], 2)
    s += _kid(120, 46, P['sun']) + _flame(168, 70, 0.6) + PA('M44 94 l14 -8 M44 94 l14 8', 'none', P['leaf'], 3)
    return svg(s, P['lav'])


SAFETY_ITEMS = [
    # ---- easy 12 ----
    {'id': 'sf_cross_green', 'tier': 'easy', 'cat': '교통', 'situation': '초록불에 손을 들고 횡단보도를 건너요', 'answer': 'O',
     'why': '초록불일 때 손을 들고 건너면 운전자에게 잘 보여요.', 'rule': '초록불이 켜지면 왼쪽·오른쪽을 보고 손을 들어 건너요.', 'svg': sf_cross_green()},
    {'id': 'sf_cross_red', 'tier': 'easy', 'cat': '교통', 'situation': '빨간불인데 뛰어서 길을 건너요', 'answer': 'X',
     'why': '빨간불에 뛰어나오면 차가 멈추기 어려워요.', 'rule': '빨간불에서는 멈춰 서서 초록불을 기다려요.', 'svg': sf_cross_red()},
    {'id': 'sf_seatbelt', 'tier': 'easy', 'cat': '교통', 'situation': '차에 탈 때 안전벨트를 꼭 매요', 'answer': 'O',
     'why': '안전벨트를 매면 차가 갑자기 멈춰도 몸을 지켜 줘요.', 'rule': '차에 타면 출발하기 전에 꼭 안전벨트를 매요.', 'svg': sf_seatbelt()},
    {'id': 'sf_helmet', 'tier': 'easy', 'cat': '교통', 'situation': '자전거를 탈 때 헬멧을 써요', 'answer': 'O',
     'why': '헬멧은 넘어졌을 때 머리를 안전하게 지켜 줘요.', 'rule': '자전거·킥보드를 탈 때는 꼭 헬멧을 쓰고 끈을 조여요.', 'svg': sf_helmet()},
    {'id': 'sf_car_hide', 'tier': 'easy', 'cat': '교통', 'situation': '주차된 차 뒤에서 숨바꼭질을 해요', 'answer': 'X',
     'why': '차 뒤는 운전자가 보지 못해 위험해요.', 'rule': '주차장과 차 주변에서는 숨바꼭질하지 않아요.', 'svg': sf_car_hide()},
    {'id': 'sf_wet_outlet', 'tier': 'easy', 'cat': '집 안', 'situation': '젖은 손으로 콘센트를 만져요', 'answer': 'X',
     'why': '젖은 손으로 콘센트를 만지면 감전될 수 있어요.', 'rule': '콘센트는 마른 손으로 만지고, 물기가 있으면 어른에게 말해요.', 'svg': sf_wet_outlet()},
    {'id': 'sf_hot_pot', 'tier': 'easy', 'cat': '집 안', 'situation': '뜨거운 냄비를 맨손으로 잡아요', 'answer': 'X',
     'why': '뜨거운 냄비는 손에 화상을 입힐 수 있어요.', 'rule': '뜨거운 냄비는 행주나 장갑을 끼고 어른과 함께 옮겨요.', 'svg': sf_hot_pot()},
    {'id': 'sf_wet_floor', 'tier': 'easy', 'cat': '집 안', 'situation': '욕실 바닥이 젖어 있으면 미끄러지지 않게 조심해요', 'answer': 'O',
     'why': '젖은 바닥은 미끄러워서 천천히 걸어야 안전해요.', 'rule': '욕실 바닥이 젖으면 조심조심 걷고 어른에게 미끄럼 표시를 부탁해요.', 'svg': sf_wet_floor()},
    {'id': 'sf_window_lean', 'tier': 'easy', 'cat': '집 안', 'situation': '높은 창문 난간에 기대어 밖을 봐요', 'answer': 'X',
     'why': '난간에 기대면 밖으로 떨어질 수 있어요.', 'rule': '높은 창문이나 베란다에서는 몸을 내밀지 않아요.', 'svg': sf_window_lean()},
    {'id': 'sf_medicine', 'tier': 'easy', 'cat': '집 안', 'situation': '약은 어른이 주는 것만 먹어요', 'answer': 'O',
     'why': '약은 정해진 양을 어른과 함께 먹어야 안전해요.', 'rule': '약은 혼자 먹지 않고 어른이 주는 것만 먹어요.', 'svg': sf_medicine()},
    {'id': 'sf_look_both', 'tier': 'easy', 'cat': '교통', 'situation': '횡단보도에서는 왼쪽 오른쪽을 보고 건너요', 'answer': 'O',
     'why': '양쪽을 살피면 다가오는 차를 먼저 볼 수 있어요.', 'rule': '횡단보도에 서서 왼쪽·오른쪽·다시 왼쪽을 확인해요.', 'svg': sf_look_both()},
    {'id': 'sf_lifeguard', 'tier': 'easy', 'cat': '외출·공공장소', 'situation': '물놀이할 때는 안전요원 선생님 가까이에서 놀아요', 'answer': 'O',
     'why': '안전요원 가까이에 있으면 위험할 때 바로 도움을 받아요.', 'rule': '물놀이는 안전요원이 있는 곳에서 어른과 함께해요.', 'svg': sf_lifeguard()},
    # ---- mid 12 ----
    {'id': 'sf_elevator_hand', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '엘리베이터 문이 닫히려 할 때 손으로 막아요', 'answer': 'X',
     'why': '닫히는 문에 손을 넣으면 다칠 수 있어요.', 'rule': '문이 닫히려 하면 기다렸다가 다음 엘리베이터를 타요.', 'svg': sf_elevator_hand()},
    {'id': 'sf_escalator_run', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '에스컬레이터에서 뛰어다녀요', 'answer': 'X',
     'why': '에스컬레이터에서 뛰면 넘어져 크게 다칠 수 있어요.', 'rule': '에스컬레이터에서는 걷지 말고 가만히 서 있어요.', 'svg': sf_escalator_run()},
    {'id': 'sf_escalator_hold', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '에스컬레이터 손잡이를 잡고 서 있어요', 'answer': 'O',
     'why': '손잡이를 잡으면 넘어지지 않고 안전해요.', 'rule': '에스컬레이터에서는 손잡이를 잡고 노란 선 안에 서요.', 'svg': sf_escalator_hold()},
    {'id': 'sf_follow_stranger', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '모르는 사람이 따라와도 따라가지 않고 선생님께 말해요', 'answer': 'O',
     'why': '모르는 사람을 따라가지 않고 어른에게 말하면 안전해요.', 'rule': '모르는 사람이 부르면 가지 말고 바로 믿는 어른에게 알려요.', 'svg': sf_follow_stranger()},
    {'id': 'sf_stranger_candy', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '모르는 사람이 준 사탕을 바로 먹어요', 'answer': 'X',
     'why': '모르는 사람이 준 음식은 무엇이 들어 있는지 알 수 없어요.', 'rule': '모르는 사람이 주는 음식과 물건은 받지 않아요.', 'svg': sf_stranger_candy()},
    {'id': 'sf_pool_warmup', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '수영장에서 물속에 뛰어들기 전에 준비운동을 해요', 'answer': 'O',
     'why': '준비운동을 하면 물속에서 다리에 쥐가 나는 걸 막아 줘요.', 'rule': '물에 들어가기 전에 팔·다리 준비운동을 꼼꼼히 해요.', 'svg': sf_pool_warmup()},
    {'id': 'sf_deep_water', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '깊은 물에는 구명조끼 없이 들어가요', 'answer': 'X',
     'why': '깊은 물에서 구명조끼가 없으면 가라앉을 수 있어요.', 'rule': '깊은 물에서는 구명조끼를 꼭 입고 어른과 함께해요.', 'svg': sf_deep_water()},
    {'id': 'sf_dog_rush', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '낯선 개에게 큰 소리로 다가가 쓰다듬어요', 'answer': 'X',
     'why': '낯선 개는 놀라서 물거나 짖을 수 있어요.', 'rule': '낯선 개에게는 큰 소리를 내지 말고 천천히 멀리 돌아가요.', 'svg': sf_dog_rush()},
    {'id': 'sf_dog_permission', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '반려동물을 만지기 전에 주인에게 허락을 받아요', 'answer': 'O',
     'why': '주인에게 허락을 받으면 개도 안심하고 만질 수 있어요.', 'rule': '반려동물은 주인에게 “만져도 될까요?” 하고 허락을 받아요.', 'svg': sf_dog_permission()},
    {'id': 'sf_slide_back', 'tier': 'mid', 'cat': '외출·공공장소', 'situation': '공원에서 미끄럼틀을 거꾸로 올라가요', 'answer': 'X',
     'why': '미끄럼틀을 거꾸로 올라가면 내려오는 친구와 부딪혀요.', 'rule': '미끄럼틀은 계단으로 올라가서 앉아서 내려와요.', 'svg': sf_slide_back()},
    {'id': 'sf_knife_play', 'tier': 'mid', 'cat': '집 안', 'situation': '주방에서 칼을 가지고 놀아요', 'answer': 'X',
     'why': '칼은 날카로워서 가지고 놀면 크게 다칠 수 있어요.', 'rule': '칼은 장난감이 아니에요. 주방 도구는 어른만 사용해요.', 'svg': sf_knife_play()},
    {'id': 'sf_stairs_run', 'tier': 'mid', 'cat': '집 안', 'situation': '계단을 뛰어 내려가요', 'answer': 'X',
     'why': '계단을 뛰면 발을 헛디뎌 굴러떨어질 수 있어요.', 'rule': '계단은 한 칸씩 손잡이를 잡고 천천히 걸어요.', 'svg': sf_stairs_run()},
    # ---- hard 12 ----
    {'id': 'sf_fire_low', 'tier': 'hard', 'cat': '재난·응급', 'situation': '불이 나면 몸을 낮추고 젖은 수건으로 코와 입을 막아요', 'answer': 'O',
     'why': '연기는 위로 떠서 몸을 낮추고 수건으로 막으면 숨쉬기 쉬워요.', 'rule': '불이 나면 “불이야!” 외치고 몸을 낮춰 비상구로 대피해요.', 'svg': sf_fire_low()},
    {'id': 'sf_fire_elevator', 'tier': 'hard', 'cat': '재난·응급', 'situation': '불이 나면 엘리베이터를 타고 내려가요', 'answer': 'X',
     'why': '화재 때 엘리베이터는 멈춰서 갇힐 수 있어요.', 'rule': '불이 나면 엘리베이터 대신 계단으로 대피해요.', 'svg': sf_fire_elevator()},
    {'id': 'sf_quake_desk', 'tier': 'hard', 'cat': '재난·응급', 'situation': '지진이 나면 책상 아래로 들어가 머리를 감싸요', 'answer': 'O',
     'why': '튼튼한 책상 아래에서 머리를 감싸면 떨어지는 물건을 피할 수 있어요.', 'rule': '지진이 흔들릴 때는 책상 아래로 들어가 머리를 감싸요.', 'svg': sf_quake_desk()},
    {'id': 'sf_quake_window', 'tier': 'hard', 'cat': '재난·응급', 'situation': '지진이 나면 창문으로 뛰어내려요', 'answer': 'X',
     'why': '지진 때 창문으로 뛰어내리면 크게 다칠 수 있어요.', 'rule': '지진이 멈추면 어른과 함께 계단으로 밖에 나가요.', 'svg': sf_quake_window()},
    {'id': 'sf_119_call', 'tier': 'hard', 'cat': '재난·응급', 'situation': '다쳤을 때 119에 전화해요', 'answer': 'O',
     'why': '119에 전화하면 구급대원이 빨리 도와주러 와요.', 'rule': '불이 나거나 크게 다치면 119에 전화하고 어른에게 알려요.', 'svg': sf_119_call()},
    {'id': 'sf_prank_119', 'tier': 'hard', 'cat': '재난·응급', 'situation': '장난으로 119에 전화해요', 'answer': 'X',
     'why': '장난전화는 정말 도움이 필요한 사람을 늦게 해요.', 'rule': '119는 정말 위험할 때만 전화해요.', 'svg': sf_prank_119()},
    {'id': 'sf_broken_glass', 'tier': 'hard', 'cat': '집 안', 'situation': '깨진 유리 조각을 맨손으로 치워요', 'answer': 'X',
     'why': '깨진 유리는 날카로워 손을 크게 베일 수 있어요.', 'rule': '깨진 유리는 만지지 말고 빗자루와 어른에게 부탁해요.', 'svg': sf_broken_glass()},
    {'id': 'sf_gas_switch', 'tier': 'hard', 'cat': '집 안', 'situation': '가스 냄새가 나면 불을 켜서 환기해요', 'answer': 'X',
     'why': '가스 냄새가 있을 때 스위치를 켜면 불꽃이 튀어 위험해요.', 'rule': '가스 냄새가 나면 스위치를 만지지 말고 창문을 열어요.', 'svg': sf_gas_switch()},
    {'id': 'sf_gas_window', 'tier': 'hard', 'cat': '집 안', 'situation': '가스 냄새가 나면 창문을 열고 밖에서 어른에게 알려요', 'answer': 'O',
     'why': '창문을 열고 밖에서 알리면 가스가 퍼지는 걸 막아요.', 'rule': '가스 냄새가 나면 창문을 열고 밖으로 나가 어른에게 알려요.', 'svg': sf_gas_window()},
    {'id': 'sf_bathtub_drain', 'tier': 'hard', 'cat': '집 안', 'situation': '목욕 후에는 물을 잠그고 발을 잘 닦아요', 'answer': 'O',
     'why': '물을 잠그고 발을 닦으면 미끄러져 넘어지는 일을 막아요.', 'rule': '목욕 후에는 물을 잠그고 수건으로 발을 꼼꼼히 닦아요.', 'svg': sf_bathtub_drain()},
    {'id': 'sf_exit_sign', 'tier': 'hard', 'cat': '재난·응급', 'situation': '비상구 표지판을 확인하고 대피해요', 'answer': 'O',
     'why': '초록 비상구 표지판을 따라가면 빠르게 밖으로 나갈 수 있어요.', 'rule': '큰 건물에 가면 비상구 위치를 먼저 확인해요.', 'svg': sf_exit_sign()},
    {'id': 'sf_fire_stairs', 'tier': 'hard', 'cat': '재난·응급', 'situation': '불이 나면 계단으로 안전하게 대피해요', 'answer': 'O',
     'why': '계단으로 대피하면 엘리베이터에 갇히지 않고 밖으로 나갈 수 있어요.', 'rule': '불이 나면 젖은 수건으로 입을 막고 계단으로 대피해요.', 'svg': sf_fire_stairs()},
]


# ---------------------------------------------------------------------------
# 빌드 & 출력
# ---------------------------------------------------------------------------
def main():
    print('building shadow silhouettes...')
    shadow = build_shadow()
    print('  shadow words: %d, silhouettes: %d' % (len(shadow['words']), len(shadow['sil'])))
    stories = build_stories()
    print('  stories: %d (%d cuts)' % (len(stories), sum(len(s['cuts']) for s in stories)))
    print('  shape puzzles: %d, pattern variants: %d, safety: %d'
          % (len(SHAPE_PUZZLES), len(PATTERN_VARIANTS), len(SAFETY_ITEMS)))

    data = {
        'version': 1,
        'games': GAMES_META,
        'shadow': {'words': shadow['words'], 'sil': shadow['sil'], 'near': shadow['near']},
        'shape': SHAPE_PUZZLES,
        'pattern': {'shapes': PATTERN_SHAPES, 'colors': PATTERN_COLORS, 'variants': PATTERN_VARIANTS},
        'story': stories,
        'safety': SAFETY_ITEMS,
    }
    js = ('/* 말랑 놀이학습 5종 데이터 — tools/build_play_data.py 생성 (직접 고치지 말고 빌더를 고치세요) */\n'
          'window.CWQ_PLAY = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    out = os.path.join(APP, 'play-games-data.js')
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(js)
    print('wrote %s (%d bytes)' % (out, len(js.encode('utf-8'))))


if __name__ == '__main__':
    main()

