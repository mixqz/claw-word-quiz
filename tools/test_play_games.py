# -*- coding: utf-8 -*-
"""놀이 학습 5종 (그림자 맞추기·도형 퍼즐·패턴 이어 붙이기·3컷 순서 배열·생활 안전 O/X) 검증.

검사 항목
  S. 정적 구조: play-games-data.js / play-games.js 로드·esprima 파싱 · sw.js v7 ASSETS · index.html 골격
  D1. 그림자 맞추기: 60+ 단어·실루엣 WebP·기존 클레이 그림 참조 유효 · 난이도별 3/4지선다 · hard 반전/회전
  D2. 도형 퍼즐: 24+ 문항 · 3유형(빈칸/특징/합치기) · 빈칸 그림 · 정답 유효성
  D3. 패턴 이어 붙이기: 30+ 규칙 변형 · 시드 생성기 정답·규칙 주기·중간 빈칸 검증
  D4. 3컷 순서 배열: 18개+ · 정답 순열 [0,1,2] · 카드 탭 번호 배정/해제·채점·틀린 컷/정답 순서 하이라이트
  D5. 생활 안전 O/X: 30개+ · 해설/실천 규칙 비어있지 않음 · O/X 큰 버튼·피드백
  I. IA 통합: 놀이 탭 4번째 · 5카드 1탭 즉시 · 나이→난이도 · 난이도 칩 1탭 새 판 · 결과(별점·다시·놀이 탭)
     · cwq_history_* 기록·이어하기 CTA · 정답 누설 0(alt/aria-label/title/class) · 52키 보존
"""
import json
import os
import re
import sys

import esprima
import quickjs

_HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(os.path.dirname(_HERE), 'index.html')):
    APP = os.path.dirname(_HERE)
    TOOLS = _HERE
else:
    _UP = _HERE
    while _UP and not os.path.isdir(os.path.join(_UP, 'mini-apps')):
        _P = os.path.dirname(_UP)
        if _P == _UP:
            break
        _UP = _P
    ROOT = _UP
    APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
    TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')

PINNED_NOW = 1798393000000   # 2026-12-28 02:00 KST 부근

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
PLAY_DATA_JS = open(os.path.join(APP, 'play-games-data.js'), encoding='utf-8').read()
PLAY_ENGINE_JS = open(os.path.join(APP, 'play-games.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
SCRIPT_SRCS = re.findall(r'<script src="([^"]+)"></script>', HTML)

FIX52 = json.load(open(os.path.join(TOOLS, 'fixtures', 'synthetic_legacy_52.json'), encoding='utf-8'))
assert len(FIX52) == 52, len(FIX52)

IMG_FILES = ['imgdata-%d.js' % i for i in range(1, 17)] + [
    'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js',
    'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js'
]
DATA_FILES = [f for f in SCRIPT_SRCS if f.endswith('.js') and f not in ('play-games.js',)]
OTHER_FILES = [f for f in DATA_FILES if not f.startswith('play-games-data')]

STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __SFX__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; };
  __SFX__.created++;
};
'''

HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); if (e.disabled) throw new Error('disabled: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __texts(sel){ return document.querySelectorAll(sel).map(function(e){ return e.textContent; }); }
function __attrs(sel, name){ return document.querySelectorAll(sel).map(function(e){ return e.getAttribute(name); }); }
function __storageRaw(){ return JSON.parse(__snapshotStorage()); }
function __st(){ return CWQ_TEST.state(); }
function __round(){ return CWQ_TEST.state().pgRound; }
function __toggleAnswer(game, correct){
  var r = __round(); if (!r) throw new Error('no play round');
  var q = r.qs[r.i];
  if (game === 'shadow' || game === 'shape' || game === 'pattern'){
    var idx = q.answerIndex;
    if (!correct){ idx = (idx + 1) % q.choices.length; }
    var btns = document.querySelectorAll('#pg-choices [data-pg-choice]');
    if (!btns.length) throw new Error('no choice buttons');
    btns[idx].click(); return q;
  }
  if (game === 'safety'){
    var pick = correct ? q.answer : (q.answer === 'O' ? 'X' : 'O');
    var ox = document.querySelectorAll('#pg-choices [data-pg-ox]');
    for (var i = 0; i < ox.length; i++){ if (ox[i].getAttribute('data-pg-ox') === pick){ ox[i].click(); return q; } }
    throw new Error('ox button missing');
  }
  return q;
}
function __storyPick(orderFn){
  var r = __round(); var q = r.qs[r.i];
  var seq = orderFn(q);
  for (var k = 0; k < seq.length; k++){
    var el = document.querySelector('#pg-story-cards [data-pg-cut="' + seq[k] + '"]');
    if (!el) throw new Error('story card missing ' + seq[k]);
    el.click();
  }
}
function __storyCorrect(q){
  var seq = [];
  for (var ord = 0; ord < 3; ord++) for (var p = 0; p < 3; p++) if (q.cuts[p].trueOrder === ord) seq.push(p);
  return seq;
}
function __storyWrong(q){
  var seq = __storyCorrect(q);
  return [seq[1], seq[0], seq[2]];
}
function __next(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
'''


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS)
        self.ctx.eval('Date.now = function(){ return %d; };' % PINNED_NOW)
        for f in SCRIPT_SRCS:
            if not f.endswith('.js'):
                continue
            p = os.path.join(APP, f)
            if not os.path.exists(p):
                raise SystemExit('missing script: ' + f)
            self.ctx.eval(open(p, encoding='utf-8').read())
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)
        self.ctx.eval("if (!window.CWQ_EN_AUDIO_PIC) window.CWQ_EN_AUDIO_PIC = { easy: { map: {} }, mid: { map: {} }, hard: { map: {} } };")

    def js(self, code):
        return self.ctx.eval(code)

    def jsj(self, code):
        return json.loads(self.js('JSON.stringify(' + code + ')'))

    def open_play(self):
        self.js("__click('.subject-tab[data-subject=\"play\"]')")

    def start_game(self, gid):
        self.js("__click('#play-card-%s')" % gid)

    def finish_current(self, correct=True):
        """현재 게임 한 판을 모두 답하고 결과 화면까지 간다."""
        gid = self.js("__round().game")
        n = self.js("__round().qs.length")
        for i in range(n):
            if gid in ('shadow', 'shape', 'pattern', 'safety'):
                self.js("__toggleAnswer('%s', %s)" % (gid, 'true' if correct else 'false'))
            else:
                self.js("__storyPick(%s); __click('#pg-story-check')" % ('__storyCorrect' if correct else '__storyWrong'))
            self.js("__next()")
        return gid


PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:500])


print('\n=== S. STATIC STRUCTURE ===')
try:
    esprima.parseScript(PLAY_ENGINE_JS)
    parse_ok = True
except Exception as e:
    parse_ok = str(e)
check('S0.1 play-games.js parses (esprima)', parse_ok is True, parse_ok)
try:
    esprima.parseScript(PLAY_DATA_JS)
    data_parse_ok = True
except Exception as e:
    data_parse_ok = str(e)
check('S0.2 play-games-data.js parses (esprima)', data_parse_ok is True, data_parse_ok)

check('S0.3 index.html: play-games-data.js → play-games.js 스크립트가 인라인 스크립트보다 먼저 로드된다',
      ('play-games-data.js' in SCRIPT_SRCS and 'play-games.js' in SCRIPT_SRCS
       and SCRIPT_SRCS.index('play-games-data.js') < SCRIPT_SRCS.index('play-games.js')
       and 'play-games.js' in HTML[:HTML.index('<script>')]))
check('S0.4 index.html DOM 골격: #play-home/#play-modes · #pg-play(#pg-play-tiers,#pg-progress,#pg-stage,#pg-prompt,#pg-choices,#pg-feedback,#pg-btn-quit) · #pg-result',
      all(x in BODY for x in ('id="play-home"', 'id="play-modes"', 'id="pg-play"', 'id="pg-play-tiers"',
                              'id="pg-progress"', 'id="pg-stage"', 'id="pg-prompt"', 'id="pg-choices"',
                              'id="pg-feedback"', 'id="pg-btn-quit"', 'id="pg-result"')))
check('S0.5 sw.js CACHE v9 + ASSETS 에 play-games-data.js · play-games.js · toddler-play-data.js · toddler-play.js 등록',
      "var CACHE = 'mallang-word-quiz-v19'" in SW
      and "'./play-games-data.js'" in SW and "'./play-games.js'" in SW
      and "'./toddler-play-data.js'" in SW and "'./toddler-play.js'" in SW)
check('S0.6 하단 독 4탭 유지 (학습·복습·도감·보호자)',
      all(('>' + d + '<') in BODY for d in ('학습', '복습', '도감', '보호자')))

# ---------------------------------------------------------------------------
# 데이터 단독 컨텍스트 (엔진 buildRound · 데이터 유효성)
# ---------------------------------------------------------------------------
DC = quickjs.Context()
DC.eval('var window = globalThis;')
for f in ['en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js',
          'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js'] + ['imgdata-%d.js' % i for i in range(1, 17)]:
    DC.eval(open(os.path.join(APP, f), encoding='utf-8').read())
DC.eval(PLAY_DATA_JS)
DC.eval(PLAY_ENGINE_JS)
P = json.loads(DC.eval('JSON.stringify(window.CWQ_PLAY)'))
GAMES = P['games']
GAME_IDS = [g['id'] for g in GAMES]
GMAP = {g['id']: g for g in GAMES}

print('\n=== G. 5종 게임 메타 ===')
check('G1 게임 5종 메타: shadow(#33)·shape(#29)·pattern(#30)·story(#13)·safety(#41) — 이름·설명·라운드 수',
      GAME_IDS == ['shadow', 'shape', 'pattern', 'story', 'safety']
      and [g['no'] for g in GAMES] == [33, 29, 30, 13, 41]
      and [g['name'] for g in GAMES] == ['그림자 맞추기', '도형 퍼즐', '패턴 이어 붙이기', '3컷 순서 배열', '생활 안전 O/X']
      and all(g['desc'] and 6 <= g['roundSize'] <= 8 for g in GAMES))
check('G2 엔진 공개 API: buildRound·start·renderHome·init·gameMeta',
      DC.eval("typeof window.CWQ_PLAY_ENGINE.buildRound === 'function' && typeof window.CWQ_PLAY_ENGINE.start === 'function' && typeof window.CWQ_PLAY_ENGINE.renderHome === 'function' && typeof window.CWQ_PLAY_ENGINE.init === 'function'"))

print('\n=== D1. 그림자 맞추기 (#33) ===')
sh = P['shadow']
words = sh['words']
sils = sh['sil']
check('D1.1 단어 60개+ (실제 %d개) · id/한글 이름 고유 · 주제 존재' % len(words),
      len(words) >= 60 and len({w['id'] for w in words}) == len(words) and len({w['ko'] for w in words}) == len(words)
      and all(w.get('topic') and w.get('ko') and w.get('w') for w in words))
sil_bad = [w['id'] for w in words if not w.get('sil') or w['sil'] not in sils or not sils[w['sil']].startswith('data:image/webp;base64,UklGR')]
check('D1.2 모든 단어의 실루엣이 존재하는 WebP data URL (검은 실루엣 · 추가 생성 0)', not sil_bad, sil_bad[:5])
img_bad = []
for w in words:
    src = DC.eval("(window.CWQ_EN_PIC_IMG[%s] || window.CWQ_EN_IMG[%s] || window.CWQ_IMG[%s] || '')"
                  % (json.dumps(w['img']), json.dumps(w['img']), json.dumps(w['img'])))
    if not (isinstance(src, str) and src.startswith('data:image/webp;base64,')):
        img_bad.append(w['id'])
check('D1.3 모든 단어의 클레이 그림(img)이 기존 en-imgdata/imgdata JS 에 실제 존재(WebP base64)', not img_bad, img_bad[:5])
check('D1.4 실루엣 데이터 크기 절약: 1개 평균 < 2000B (2차 생성 0 · 74개 내외)',
      sum(len(v) for v in sils.values()) / max(1, len(sils)) < 2000,
      sum(len(v) for v in sils.values()) / max(1, len(sils)))

shadow_rounds = {}
for tier in ('easy', 'mid', 'hard'):
    shadow_rounds[tier] = [json.loads(DC.eval("JSON.stringify(window.CWQ_PLAY_ENGINE.buildRound('shadow', '%s', %d))" % (tier, s))) for s in range(1, 13)]
r0 = shadow_rounds['easy'][0]
check('D1.5 그림자 라운드: 판당 8문항 · easy 3지선다 / mid·hard 4지선다 · choices 고유 · answerIndex 유효',
      all(len(r['qs']) == 8 for tier in shadow_rounds for r in shadow_rounds[tier])
      and all(len(q['choices']) == (3 if tier == 'easy' else 4) for tier in shadow_rounds for r in shadow_rounds[tier] for q in r['qs'])
      and all(0 <= q['answerIndex'] < len(q['choices']) and q['choices'][q['answerIndex']]['id'] == q['target']['id'] for tier in shadow_rounds for r in shadow_rounds[tier] for q in r['qs'])
      and all(len({c['id'] for c in q['choices']}) == len(q['choices']) for tier in shadow_rounds for r in shadow_rounds[tier] for q in r['qs'])
      and all(len({q['target']['id'] for q in r['qs']}) == 8 for tier in shadow_rounds for r in shadow_rounds[tier]))
check('D1.6 easy: 모든 오답 보기가 정답과 다른 주제(외곽선 뚜렷이 다른 보기) · mid/hard: 같은 주제·비슷한 보기 섞임',
      all(c['topic'] != q['target']['topic'] for r in shadow_rounds['easy'] for q in r['qs'] for i, c in enumerate(q['choices']) if i != q['answerIndex'])
      and sum(1 for r in shadow_rounds['mid'] + shadow_rounds['hard'] for q in r['qs'] for i, c in enumerate(q['choices']) if i != q['answerIndex'] and c['topic'] == q['target']['topic']) > 20)
tr_hard = [q['transform'] for r in shadow_rounds['hard'] for q in r['qs']]
tr_other = [q['transform'] for tier in ('easy', 'mid') for r in shadow_rounds[tier] for q in r['qs']]
check('D1.7 hard: 실루엣 좌우반전 또는 ±15~25° 회전 · easy/mid: 정방향 고정',
      any(t['flip'] or (15 <= abs(t['rot']) <= 25) for t in tr_hard)
      and all(not t['flip'] and t['rot'] == 0 for t in tr_other)
      and all((not t['flip'] and 15 <= abs(t['rot']) <= 25) or (t['flip'] and t['rot'] == 0) for t in tr_hard))
# 60+ 단어가 실제로 출제 풀에 등장하는지
seen_targets = {q['target']['id'] for tier in shadow_rounds for r in shadow_rounds[tier] for q in r['qs']}
check('D1.8 여러 시드 라운드에서 60개+ 서로 다른 단어가 출제된다', len(seen_targets) >= 60, len(seen_targets))

print('\n=== D2. 도형 퍼즐 (#29) ===')
SHAPES = {'circle', 'triangle', 'square', 'rectangle', 'diamond', 'pentagon', 'hexagon', 'star', 'heart', 'semicircle'}
shape = P['shape']
shape_ids = [x['id'] for x in shape]
types = {x['type'] for x in shape}
check('D2.1 문항 24개+ (실제 %d개) · id 고유 · easy/mid/hard 각 8개+ (10/10/10) · 3유형(빈칸/특징/합치기) 모두 포함' % len(shape),
      len(shape) >= 24 and len(set(shape_ids)) == len(shape)
      and all(sum(1 for x in shape if x['tier'] == t) >= 8 for t in ('easy', 'mid', 'hard'))
      and types == {'fill', 'feature', 'combine'}
      and all(any(x['tier'] == t and x['type'] == 'combine' for x in shape) for t in ('mid', 'hard')))
check('D2.2 모든 문항: 선택지 3(easy)/4(mid·hard) · 정답이 선택지에 있음 · 도형 id 유효 · why 비어있지 않음 · 선택지 고유',
      all(len(x['choices']) == (3 if x['tier'] == 'easy' else 4) and x['answer'] in x['choices']
          and len(set(x['choices'])) == len(x['choices']) and set(x['choices']) <= SHAPES and x['why'] and x['prompt']
          for x in shape))
fills = [x for x in shape if x['type'] == 'fill']
check('D2.3 빈칸(fill) 문항 %d개: 그림 SVG 에 빈칸 자리(__BLANK__) 포함 · aria-hidden SVG' % len(fills),
      len(fills) >= 8 and all('__BLANK__' in (x.get('fig') or '') and 'aria-hidden="true"' in x.get('fig', '') for x in fills))
shape_rounds = {}
for tier in ('easy', 'mid', 'hard'):
    shape_rounds[tier] = [json.loads(DC.eval("JSON.stringify(window.CWQ_PLAY_ENGINE.buildRound('shape', '%s', %d))" % (tier, s))) for s in range(1, 9)]
check('D2.4 도형 라운드: 판당 8문항 · 문항 고유 · answerIndex 가 정답 도형을 가리킴 · 선택지 섞임',
      all(len(r['qs']) == 8 and len({q['puzzleId'] for q in r['qs']}) == 8 for tier in shape_rounds for r in shape_rounds[tier])
      and all(q['choices'][q['answerIndex']] == q['answer'] for tier in shape_rounds for r in shape_rounds[tier] for q in r['qs']))
check('D2.5 easy 에는 combine 없음 · mid/hard 에 combine 포함',
      all(q['type'] != 'combine' for r in shape_rounds['easy'] for q in r['qs'])
      and any(q['type'] == 'combine' for r in shape_rounds['mid'] + shape_rounds['hard'] for q in r['qs']))

print('\n=== D3. 패턴 이어 붙이기 (#30) ===')
pat = P['pattern']
variants = pat['variants']
vid = {v['id']: v for v in variants}
v_tiers = {t: [v for v in variants if v['tier'] == t] for t in ('easy', 'mid', 'hard')}
check('D3.1 규칙 변형 30개+ (실제 %d개) · id 고유 · easy/mid/hard 각 8개+' % len(variants),
      len(variants) >= 30 and len(vid) == len(variants) and all(len(v_tiers[t]) >= 8 for t in v_tiers))
check('D3.2 easy 규칙: AB·AAB·ABB 계열(색 또는 모양 1속성) · mid: ABC·AABB·중간 빈칸 포함 · hard: 이중규칙·크기·ABCD·회전',
      all(v['kind'] == 'cycle' and v['attr'] in ('color', 'shape') for v in v_tiers['easy'])
      and any(v['kind'] == 'cycle' and len(set(v['pat'])) == 3 for v in v_tiers['mid'])
      and any(v['kind'] == 'cycle' and v['pat'] == [0, 0, 1, 1] for v in v_tiers['mid'])
      and any(v['blank'] == 'mid' for v in v_tiers['mid'])
      and {'dual', 'size', 'rot', 'cycle'} <= {v['kind'] for v in v_tiers['hard']})


def sig(t):
    return '%s|%s|%d|%d' % (t['shape'], t['color'], round(t['size'] * 100), t['rot'] % 360)


def pattern_rule_ok(v, q):
    full = q['full']
    L = len(full)
    if v['kind'] == 'cycle':
        pl = len(v['pat'])
        if not all(full[i]['shape'] == full[i % pl]['shape'] and full[i]['color'] == full[i % pl]['color'] for i in range(L)):
            return False
        # 빈칸 정답이 규칙으로 계산한 토큰과 같은지
        expect = full[q['blankIndex'] - (q['blankIndex'] % pl)] if q['blankIndex'] % pl == 0 else None
        # 직접 규칙 위치 토큰 구하기
        pat_pos = v['pat'][q['blankIndex'] % pl]
        ref = None
        for j in range(L):
            if j != q['blankIndex'] and v['pat'][j % pl] == pat_pos:
                ref = full[j]; break
        if ref is not None:
            if v['attr'] == 'color' and full[q['blankIndex']]['color'] != ref['color']:
                return False
            if v['attr'] == 'shape' and full[q['blankIndex']]['shape'] != ref['shape']:
                return False
        return True
    if v['kind'] == 'dual':
        ps = max(v['shape_pat']) + 1
        pc = max(v['color_pat']) + 1
        return all(full[i]['shape'] == full[i % ps]['shape'] and full[i]['color'] == full[i % pc]['color'] for i in range(L))
    if v['kind'] == 'size':
        if not all(full[i]['shape'] == full[0]['shape'] and full[i]['color'] == full[0]['color'] for i in range(L)):
            return False
        sizes = [full[i]['size'] for i in range(min(4, L))]
        if len(set(sizes)) < 3:
            return False
        return (sizes[0] < sizes[1] < sizes[2]) if v['size_dir'] == 'up' else (sizes[0] > sizes[1] > sizes[2])
    if v['kind'] == 'rot':
        return all(full[i]['shape'] == full[0]['shape'] and full[i]['color'] == full[0]['color']
                   and full[i]['rot'] == (i * v['step']) % 360 for i in range(L))
    return False


pat_rounds = {t: [] for t in ('easy', 'mid', 'hard')}
for tier in ('easy', 'mid', 'hard'):
    for s in range(1, 26):
        pat_rounds[tier].append(json.loads(DC.eval("JSON.stringify(window.CWQ_PLAY_ENGINE.buildRound('pattern', '%s', %d))" % (tier, s))))
all_pq = [(tier, q) for tier in pat_rounds for r in pat_rounds[tier] for q in r['qs']]
gen_vids = {q['variantId'] for _, q in all_pq}
check('D3.3 시드 75판(각 tier 25판×8문항=600문항): 판당 8문항 · 문항 variantId 고유 · 36개 변형 모두 등장',
      all(len(r['qs']) == 8 and len({q['variantId'] for q in r['qs']}) == 8 for tier in pat_rounds for r in pat_rounds[tier])
      and len(gen_vids) == len(variants) and gen_vids == set(vid))
check('D3.4 모든 생성 문항: 빈칸 위치(끝/가운데) 일치 · 정답 = full[blankIndex] · 선택지 고유 · 3/4지선다',
      all(q['blankIndex'] == (len(q['full']) // 2 if vid[q['variantId']]['blank'] == 'mid' else len(q['full']) - 1) for _, q in all_pq)
      and all(0 <= q['answerIndex'] < len(q['choices']) and sig(q['choices'][q['answerIndex']]) == sig(q['full'][q['blankIndex']]) for _, q in all_pq)
      and all(len({sig(c) for c in q['choices']}) == len(q['choices']) for _, q in all_pq)
      and all(len(q['choices']) == (3 if tier == 'easy' else 4) for tier, q in all_pq))
check('D3.5 모든 생성 문항이 해당 규칙(주기·이중·크기·회전)을 정확히 따르고, 정답 토큰이 규칙과 일치',
      all(pattern_rule_ok(vid[q['variantId']], q) for _, q in all_pq),
      [(q['variantId']) for _, q in all_pq if not pattern_rule_ok(vid[q['variantId']], q)][:5])
check('D3.6 중간 빈칸(mid/hard): 생성 문항에 실제로 등장 · ruleText 비어있지 않음 · answerLabel 존재',
      any(q['blankIndex'] < len(q['full']) - 1 for tier, q in all_pq if tier in ('mid', 'hard'))
      and all(q['ruleText'] and q['answerLabel'] for _, q in all_pq))

print('\n=== D4. 3컷 순서 배열 (#13) ===')
stories = P['story']
st_ids = [s['id'] for s in stories]
st_by_tier = {t: [s for s in stories if s['tier'] == t] for t in ('easy', 'mid', 'hard')}
check('D4.1 이야기 18개+ (실제 %d개) · id 고유 · easy/mid/hard 각 6개+' % len(stories),
      len(stories) >= 18 and len(set(st_ids)) == len(stories) and all(len(st_by_tier[t]) >= 6 for t in st_by_tier))
check('D4.2 이야기마다 3컷: 캡션 비어있지 않고 고유 · SVG 일러스트(aria-hidden) 존재 · 난이도 높을수록 캡션 길어짐',
      all(len(s['cuts']) == 3 and len({c['cap'] for c in s['cuts']}) == 3
          and all(c['cap'] and c['svg'].startswith('<svg') and 'aria-hidden="true"' in c['svg'] for c in s['cuts'])
          for s in stories)
      and (sum(len(c['cap']) for s in st_by_tier['hard'] for c in s['cuts']) / 18.0
           > sum(len(c['cap']) for s in st_by_tier['easy'] for c in s['cuts']) / 18.0))
story_rounds = {}
for tier in ('easy', 'mid', 'hard'):
    story_rounds[tier] = [json.loads(DC.eval("JSON.stringify(window.CWQ_PLAY_ENGINE.buildRound('story', '%s', %d))" % (tier, s))) for s in range(1, 9)]
check('D4.3 순서 배열 라운드: 판당 6문항 · cuts 3장 · trueOrder 가 [0,1,2] 순열 · cap 이 trueOrder 순서와 일치 · 캡션 순서(caps) 정확',
      all(len(r['qs']) == 6 for tier in story_rounds for r in story_rounds[tier])
      and all(len(q['cuts']) == 3 and sorted(c['trueOrder'] for c in q['cuts']) == [0, 1, 2] for tier in story_rounds for r in story_rounds[tier] for q in r['qs'])
      and all(q['cuts'][p]['cap'] == q['caps'][q['cuts'][p]['trueOrder']] for tier in story_rounds for r in story_rounds[tier] for q in r['qs'] for p in range(3)))
shuffle_ok = any([c['trueOrder'] for c in r['qs'][0]['cuts']] != [0, 1, 2] for r in story_rounds['mid'])
check('D4.4 시드에 따라 카드 순서가 섞인다 (정답 순서가 그대로 노출되지 않음)', shuffle_ok)

print('\n=== D5. 생활 안전 O/X (#41) ===')
safety = P['safety']
sf_ids = [s['id'] for s in safety]
sf_tiers = {t: [s for s in safety if s['tier'] == t] for t in ('easy', 'mid', 'hard')}
check('D5.1 문항 30개+ (실제 %d개) · id 고유 · easy/mid/hard 각 10개+ (12/12/12)' % len(safety),
      len(safety) >= 30 and len(set(sf_ids)) == len(safety) and all(len(sf_tiers[t]) >= 10 for t in sf_tiers))
check('D5.2 모든 문항: answer ∈ {O,X} · 각 난이도에 O/X 모두 존재 · why(한 줄 이유)와 rule(실천 규칙) 비어있지 않음 · 상황·SVG 존재',
      all(s['answer'] in ('O', 'X') and s['why'] and s['rule'] and s['situation'] and s['svg'].startswith('<svg') and 'aria-hidden="true"' in s['svg']
          for s in safety)
      and all({s['answer'] for s in sf_tiers[t]} == {'O', 'X'} for t in sf_tiers))
check('D5.3 4개 카테고리 포함: 교통 · 집 안 · 외출·공공장소 · 재난·응급',
      {'교통', '집 안', '외출·공공장소', '재난·응급'} <= {s['cat'] for s in safety})
safety_rounds = {}
for tier in ('easy', 'mid', 'hard'):
    safety_rounds[tier] = [json.loads(DC.eval("JSON.stringify(window.CWQ_PLAY_ENGINE.buildRound('safety', '%s', %d))" % (tier, s))) for s in range(1, 9)]
check('D5.4 안전 라운드: 판당 8문항 · 문항 고유 · answer/why/rule 유지',
      all(len(r['qs']) == 8 and len({q['safetyId'] for q in r['qs']}) == 8 for tier in safety_rounds for r in safety_rounds[tier])
      and all(q['answer'] in ('O', 'X') and q['why'] and q['rule'] for tier in safety_rounds for r in safety_rounds[tier] for q in r['qs']))

# ---------------------------------------------------------------------------
# IA · DOM · 게임 진행 (quickjs mockdom)
# ---------------------------------------------------------------------------
print('\n=== I. 통합 IA · 1탭 진입 ===')
p = Page()
check('I1 과목 탭 4개: 국어·수학·영어·놀이 · 추천 배지 4개(초1·보통) · 기본 국어 패널',
      p.jsj("__attrs('#subject-tabs .subject-tab', 'data-subject')") == ['ko', 'ma', 'en', 'play']
      and p.js("__qa('#subject-tabs .subject-tab[role=\"tab\"]').length") == 4
      and p.js("__q('#subject-tab-play').getAttribute('aria-controls')") == 'play-home'
      and p.js("__q('[data-testid=\"hub-reco-play\"]').getAttribute('data-reco-tier')") == 'mid'
      and '놀이' in p.js("__text('#subject-tab-play')") and '초1 · 보통' in p.js("__text('[data-testid=\"hub-reco-play\"]')")
      and p.js("__byId('play-home').hidden") is True and p.js("__byId('ko-home').hidden") is False)
p.js("__click('.subject-tab[data-subject=\"play\"]')")
check('I2 놀이 탭 1탭 → #play-home 보임 · 다른 과목 패널 숨김 · 클레이 코스 카드 5장(그림자·도형·패턴·3컷·안전) · 각 카드 이름·설명·진행률',
      p.js("__byId('play-home').hidden") is False and p.js("__byId('ko-home').hidden") is True
      and p.jsj("__attrs('#play-modes .pg-card', 'data-play-game')") == ['shadow', 'shape', 'pattern', 'story', 'safety']
      and all(nm in p.js("__text('#play-card-%s')" % gid) for gid, nm in
              [('shadow', '그림자 맞추기'), ('shape', '도형 퍼즐'), ('pattern', '패턴 이어 붙이기'),
               ('story', '3컷 순서 배열'), ('safety', '생활 안전 O/X')])
      and p.js("__qa('#play-modes .pg-card .mini-bar').length") == 5
      and all(('한 판 ' + str(GMAP[gid]['roundSize']) + '문제') in p.js("__text('#play-card-%s')" % gid) for gid in GAME_IDS))

BANDS = [('age5', 'easy', '쉬움'), ('age6', 'easy', '쉬움'), ('age7', 'mid', '보통'),
         ('g1', 'mid', '보통'), ('g2', 'hard', '어려움'), ('g3', 'hard', '어려움')]
band_ok = True
band_detail = []
for band, tier, tname in BANDS:
    pb = Page({'cwq_band': band})
    pb.open_play()
    pb.start_game('shadow')
    ok = (pb.js("__round().game") == 'shadow' and pb.js("__round().tier") == tier
          and pb.js("__byId('pg-play').hidden") is False and pb.js("__byId('screen-home').hidden") is True
          and pb.js("__byId('path-level').hidden") is True
          and pb.js("__q('#pg-play-tiers .is-on[data-pg-tier]').getAttribute('data-pg-tier')") == tier
          and pb.js("__q('#pg-play-tiers .is-reco[data-pg-tier]').getAttribute('data-pg-tier')") == tier
          and tname in pb.js("__text('#pg-play-tiers .is-on')"))
    band_ok = band_ok and ok
    band_detail.append((band, pb.js("__round() ? __round().tier : null")))
check('I3 나이 6단계 → 추천 난이도(easy/mid/hard)로 카드 1탭 즉시 시작 · 중간 게이트(#path-level) 없음 · 상단 난이도 칩 3개(현재=추천)', band_ok, band_detail)

p2 = Page()
p2.open_play()
one_tap = {}
for gid in GAME_IDS:
    p2.js("__click('#play-card-%s')" % gid)
    one_tap[gid] = (p2.js("__byId('pg-play').hidden") is False, p2.js("__byId('path-level').hidden") is True,
                    p2.js("__round() && __round().game") == gid, p2.js("__round() && __round().tier") == 'mid')
    p2.js("__click('#pg-btn-quit')")
check('I4 5종 카드 모두 1탭 → 중간 화면 없이 바로 #pg-play 문제 화면 · 그만두기 → 놀이 탭 복귀',
      all(all(x) for x in one_tap.values()) and p2.js("__byId('play-home').hidden") is False
      and p2.js("__st().pgScreen") is None and p2.js("__st().subject") == 'play', one_tap)

p3 = Page()
p3.open_play()
p3.start_game('shape')
check('I5 풀이 상단 난이도 칩 3개(쉬움/보통/어려움) · data-path-tier·data-play-tier·data-pg-tier 부착 · 1탭 새 판',
      p3.jsj("__attrs('#pg-play-tiers [data-pg-tier]', 'data-pg-tier')") == ['easy', 'mid', 'hard']
      and p3.jsj("__attrs('#pg-play-tiers [data-pg-tier]', 'data-path-tier')") == ['easy', 'mid', 'hard']
      and p3.jsj("__attrs('#pg-play-tiers [data-pg-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p3.js("__qa('#pg-play-tiers .play-tier').length") == 3)
p3.js("__click('#pg-play-tiers [data-pg-tier=\"hard\"]')")
check('I5b 난이도 칩 어려움 1탭 → 같은 게임 새 판(hard) · i=0 · 점수 초기화 · is-on 이동',
      p3.js("__round().game") == 'shape' and p3.js("__round().tier") == 'hard'
      and p3.js("__round().i") == 0 and p3.js("__round().score") == 0
      and p3.js("__q('#pg-play-tiers .is-on').getAttribute('data-pg-tier')") == 'hard')

print('\n=== I6. 게임별 실제 응답 → 피드백 → 결과 (정답 누설 0) ===')
def leak_attrs(page, ko_answer, en_answer=None):
    """보이는 [alt], [aria-label], [title] 속성과 className 에 정답 단어가 새는지 검사."""
    return page.jsj("""
      (function(){
        var bad = [];
        var els = document.querySelectorAll('[alt],[aria-label],[title]');
        for (var i = 0; i < els.length; i++){
          var el = els[i];
          var r = el.getBoundingClientRect();
          if (!r.width && !r.height) continue;
          var s = ((el.getAttribute('alt') || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '')).toLowerCase();
          var cls = String(el.className || '').toLowerCase();
          if (s.indexOf(%s) !== -1 || cls.indexOf(%s) !== -1) bad.push([el.id || el.tagName, s.slice(0, 60), cls.slice(0, 60)]);
        }
        return bad;
      })()
    """ % (json.dumps(ko_answer.lower()), json.dumps(ko_answer.lower())))

for gid in GAME_IDS:
    pg = Page()
    pg.open_play()
    pg.start_game(gid)
    r = pg.js("__round()")
    q = pg.jsj("__round().qs[__round().i]")
    before_fb = pg.js("__byId('pg-feedback').className")
    leak = []
    if gid == 'shadow':
        leak = leak_attrs(pg, q['target']['ko'])
        # 실루엣 alt='그림자' · 보기 이미지에는 이름 없음
        sil_alt_ok = pg.js("__byId('pg-shadow-img').getAttribute('alt')") == '그림자'
        choice_alt_ok = all(a == '' for a in pg.jsj("__attrs('#pg-choices img', 'alt')"))
        img_src_ok = pg.js("__byId('pg-shadow-img').getAttribute('src').indexOf('data:image/webp;base64,') === 0")
        choice_src_ok = all(s.startswith('data:image/webp;base64,') for s in pg.jsj("__attrs('#pg-choices img', 'src')"))
        blank_ok = pg.js("__qa('#pg-choices [data-pg-choice]').length") == len(q['choices'])
    elif gid == 'shape':
        leak = leak_attrs(pg, q['answer'])
        sil_alt_ok = choice_alt_ok = img_src_ok = choice_src_ok = True
        # 빈칸 도형은 점선(__BLANK__ 치환) · 선택지 도형 3/4
        blank_ok = pg.js("__byId('pg-stage').innerHTML.indexOf('pg-blank-shape') !== -1") if q['type'] == 'fill' else True
    elif gid == 'pattern':
        leak = leak_attrs(pg, q['answerLabel'])
        sil_alt_ok = choice_alt_ok = img_src_ok = choice_src_ok = True
        blank_ok = pg.js("__qa('#pg-stage .pg-pat-blank').length") == 1
    elif gid == 'story':
        # 정답 순서 표시(정답 N번·is-right-order)가 답하기 전에 없어야 한다
        leak = (pg.js("(function(){var n=0;var els=__qa('#pg-stage .pg-story-ans');for(var i=0;i<els.length;i++){if(!els[i].hidden)n++;}return n;})()") and ['has-answer-mark']) or []
        sil_alt_ok = choice_alt_ok = img_src_ok = choice_src_ok = True
        blank_ok = pg.js("__qa('#pg-stage .pg-story-card').length") == 3
    else:
        leak = (pg.js("__qa('#pg-choices .is-correct').length + __qa('#pg-choices .is-wrong').length") and ['has-answer-mark']) or []
        sil_alt_ok = choice_alt_ok = img_src_ok = choice_src_ok = True
        blank_ok = pg.js("__qa('#pg-choices .pg-ox-btn').length") == 2
    check('I6.%s 답하기 전: 피드백 숨김 · 정답 누설(alt/aria-label/title/class) 0' % gid,
          (not leak) and before_fb == 'feedback' and sil_alt_ok and choice_alt_ok and img_src_ok and choice_src_ok and blank_ok,
          (leak, before_fb, sil_alt_ok, choice_alt_ok, img_src_ok, choice_src_ok, blank_ok))

    # 첫 문항 정답 처리 → 피드백 노출
    if gid == 'story':
        pg.js("__storyPick(__storyCorrect); __click('#pg-story-check')")
        fb_ok = pg.js("__byId('pg-feedback').className") == 'feedback show ok'
        fb_has = ('올바른 순서' in pg.js("__text('#pg-feedback')") or '가능한 순서' in pg.js("__text('#pg-feedback')"))
        extra_ok = (pg.js("__qa('#pg-stage .pg-story-card.is-right-order').length") == 3
                    and pg.js("__qa('#pg-stage .pg-story-card.is-wrong').length") == 0
                    and pg.js("(function(){var n=0;var els=__qa('#pg-stage .pg-story-ans');for(var i=0;i<els.length;i++){if(!els[i].hidden)n++;}return n;})()") == 3)
    elif gid == 'safety':
        pg.js("__toggleAnswer('safety', false)")
        fb_ok = pg.js("__byId('pg-feedback').className") == 'feedback show no'
        fb_txt = pg.js("__text('#pg-feedback')")
        fb_has = ('가 정답!' in fb_txt and q['why'] in fb_txt and q['rule'] in fb_txt)
        extra_ok = (pg.js("__qa('#pg-choices .pg-ox-btn.is-correct').length") == 1
                    and pg.js("__qa('#pg-choices .pg-ox-btn.is-wrong').length") == 1)
    else:
        pg.js("__toggleAnswer('%s', true)" % gid)
        fb_ok = pg.js("__byId('pg-feedback').className") == 'feedback show ok'
        fb_has = bool(pg.js("__text('#pg-feedback')"))
        if gid == 'shadow':
            extra_ok = pg.js("__byId('pg-shadow-wrap').classList.contains('is-revealed')")
        else:
            extra_ok = pg.js("__qa('#pg-choices .pg-choice.is-correct').length") == 1
    check('I6.%s 답한 뒤: 즉시 따뜻한 피드백(show) · 해설/규칙 노출 · 정답 표시(그림자 컬러 공개 / 정답 도형 / 정답 순서 하이라이트 / O·X 표시) · 다음 버튼' % gid,
          fb_ok and fb_has and bool(extra_ok) and pg.js("!!__byId('btn-next')"),
          (fb_ok, fb_has, extra_ok))

# 그림자 오답 시에도 정답 공개(컬러) + 정답 이름 피드백
ps = Page()
ps.open_play()
ps.start_game('shadow')
qq = ps.jsj("__round().qs[0]")
ps.js("__toggleAnswer('shadow', false)")
check('I6.shadow-wrong: 오답이어도 진짜 클레이 그림 공개(is-revealed) · 정답 이름·해설 피드백',
      ps.js("__byId('pg-shadow-wrap').classList.contains('is-revealed')")
      and qq['target']['ko'] in ps.js("__text('#pg-feedback')")
      and ps.js("__byId('pg-feedback').className") == 'feedback show no')

# 3컷: 탭 다시 누르면 해제 + 틀린 컷 표시 + 올바른 순서 하이라이트
pst = Page()
pst.open_play()
pst.start_game('story')
qst = pst.jsj("__round().qs[0]")
pst.js("__click('#pg-story-cards [data-pg-cut=\"0\"]')")
n1 = pst.js("__text('#pg-story-cards [data-pg-cut=\"0\"] .pg-story-no')")
pst.js("__click('#pg-story-cards [data-pg-cut=\"0\"]')")
n0 = pst.js("__text('#pg-story-cards [data-pg-cut=\"0\"] .pg-story-no')")
check('D4.5 카드 탭 → 번호 1 붙음 · 다시 탭 → 해제(·) · 모두 채우기 전 확인 버튼 비활성',
      n1 == '1' and n0 == '·' and pst.js("__byId('pg-story-check').disabled") is True)
pst.js("__storyPick(__storyWrong)")
full_disabled = pst.js("__byId('pg-story-check').disabled")
pst.js("__click('#pg-story-check')")
check('D4.6 세 장 모두 채우면 확인 버튼 활성 → 채점 · 틀린 컷 .is-wrong · 세 컷 모두 .is-right-order · 정답 1→2→3 번호 하이라이트 · 피드백 no',
      full_disabled is False
      and pst.js("__byId('pg-feedback').className") == 'feedback show no'
      and pst.js("__qa('#pg-story-cards .pg-story-card.is-wrong').length") >= 1
      and pst.js("__qa('#pg-story-cards .pg-story-card.is-right-order').length") == 3
      and pst.jsj("__attrs('#pg-story-cards .pg-story-card .pg-story-no', 'data-pg-no')") == ['0', '1', '2']
      and all(t.startswith('정답 ') and t.endswith('번') for t in pst.jsj("__texts('#pg-story-cards .pg-story-ans')")))

print('\n=== I7. 결과 화면 · 다시 하기 · 놀이 탭으로 ===')
pr = Page()
pr.open_play()
pr.start_game('shadow')
pr.finish_current(correct=True)
check('I7 결과 화면: #pg-result 보임 · 별 3개(aria-label "별 3개") · 8/8 · 정답률 100% · 신기록 배지 · 다시 하기·놀이 탭 버튼',
      pr.js("__byId('pg-result').hidden") is False and pr.js("__byId('pg-play').hidden") is True
      and pr.js("__q('#pg-result .pg-stars').getAttribute('aria-label')") == '별 3개'
      and pr.js("__qa('#pg-result .pg-star.is-on').length") == 3
      and '8' in pr.js("__text('#pg-result .score-big')") and '/ 8' in pr.js("__text('#pg-result .score-total')")
      and '100%' in pr.js("__text('#pg-result .result-sub')")
      and pr.js("!!__byId('pg-new-best')")
      and pr.js("!!__byId('pg-res-retry')") and pr.js("!!__byId('pg-res-home')")
      and pr.js("__st().pgResult.score") == 8 and pr.js("__st().pgResult.total") == 8
      and pr.js("__st().pgResult.stars") == 3)
pr.js("__click('#pg-res-retry')")
check('I7b 다시 하기 1탭 → 같은 게임·같은 난이도 새 판(pg-play·i=0·score=0·pgResult null)',
      pr.js("__byId('pg-play').hidden") is False and pr.js("__byId('pg-result').hidden") is True
      and pr.js("__round().game") == 'shadow' and pr.js("__round().tier") == 'mid'
      and pr.js("__round().i") == 0 and pr.js("__round().score") == 0 and pr.js("__st().pgResult") is None)
pr.js("__click('#pg-btn-quit')")
pr.open_play()
pr.start_game('safety')
pr.finish_current(correct=False)
res_stars = pr.js("__qa('#pg-result .pg-star.is-on').length")
check('I7c 별점은 정답률에 따라: 모두 틀린 판 → 별 1개 · 0/8 · 헷갈린 것 목록 표시',
      res_stars == 1 and pr.js("__q('#pg-result .pg-stars').getAttribute('aria-label')") == '별 1개'
      and pr.js("__st().pgResult.score") == 0 and pr.js("__st().pgResult.stars") == 1
      and pr.js("__qa('#pg-result .pg-res-miss').length") == 8)
pr.js("__click('#pg-res-home')")
check('I7d 놀이 탭으로 → #play-home 보임 · pgScreen null · 카드 진행률(완료 N판·최고) 갱신',
      pr.js("__byId('play-home').hidden") is False and pr.js("__byId('pg-result').hidden") is True
      and pr.js("__st().pgScreen") is None
      and '완료 1판' in pr.js("__text('#play-card-shadow')") and '최고 8/8' in pr.js("__text('#play-card-shadow')")
      and '완료 1판' in pr.js("__text('#play-card-safety')"))

print('\n=== I8. cwq_history_* 기록 · 이어하기 CTA · 재시작 복원 ===')
ph = Page()
ph.open_play()
ph.start_game('pattern')
ph.finish_current(correct=True)
raw = ph.jsj("__storageRaw()")
hkeys = [k for k in raw if k.startswith('cwq_history_')]
h = json.loads(raw[hkeys[0]]) if hkeys else {}
check('I8 게임을 마치면 기존 키 체계 cwq_history_<ts> 에 sub:"play"·mode:"play-pattern"·game·tier·score·total 기록 · cwq_streak 갱신',
      len(hkeys) == 1 and h.get('sub') == 'play' and h.get('mode') == 'play-pattern' and h.get('game') == 'pattern'
      and h.get('tier') == 'mid' and h.get('score') == 8 and h.get('total') == 8
      and 'cwq_streak' in raw and not any(k.startswith('cwq_play') or k.startswith('cwq_pg') for k in raw))
check('I8b 새 저장 키 없음: 기록 키는 cwq_history_* 뿐 (전용 진행률 키·새 접두사 0)',
      all(k.startswith('cwq_history_') or k in ('cwq_streak',) for k in raw))
lh = ph.js("JSON.stringify(CWQ_TEST.lastCourse())")
ph.js("__click('#pg-res-home')")
check('I8c 결과 "놀이 탭으로" → 통합 홈 이어하기 CTA가 "이어하기 · 놀이 · 패턴 이어 붙이기 · 보통 · 8문제" 로 바뀜',
      json.loads(lh) == {'sub': 'play', 'learn': 'pattern', 'tier': 'mid'}
      and ph.js("__text('#continue-title')") == '이어하기'
      and '놀이' in ph.js("__text('#continue-sub')") and '패턴 이어 붙이기' in ph.js("__text('#continue-sub')")
      and '보통' in ph.js("__text('#continue-sub')") and '8문제' in ph.js("__text('#continue-sub')"))
ph.js("__click('#continue-cta')")
check('I8d 이어하기 CTA 1탭 → #path-level 없이 그 놀이(패턴·보통) 바로 재개',
      ph.js("__byId('pg-play').hidden") is False and ph.js("__byId('path-level').hidden") is True
      and ph.js("__round().game") == 'pattern' and ph.js("__round().tier") == 'mid')

# 새로고침(같은 저장소로 새 Page) 후에도 이어하기가 놀이로 복원되는지
ph2 = Page({'cwq_history_1798393000000': json.dumps({'sub': 'play', 'mode': 'play-story', 'game': 'story', 'tier': 'hard', 'score': 6, 'total': 6, 't': 1798393000000}, ensure_ascii=False)})
check('I8e 새로고침 후에도 저장된 cwq_history_* 로 이어하기가 놀이(3컷·어려움)로 복원 · 1탭 재개',
      json.loads(ph2.js("JSON.stringify(CWQ_TEST.lastCourse())")) == {'sub': 'play', 'learn': 'story', 'tier': 'hard'}
      and '3컷 순서 배열' in ph2.js("__text('#continue-sub')") and '어려움' in ph2.js("__text('#continue-sub')")
      and (ph2.js("__click('#continue-cta')") and ph2.js("__round().game") == 'story' and ph2.js("__round().tier") == 'hard'
           and ph2.js("__byId('pg-play').hidden") is False))

print('\n=== I9. localStorage 52키 보존 (로드·탐색 무쓰기 · 한 판 후에도 기존 키 불변) ===')
p52 = Page(dict(FIX52))
raw0 = p52.jsj("__storageRaw()")
check('I9.1 52키 로드: 쓰기 0 · 52키 바이트 동일',
      p52.js("__writeLog()") == '[]' and raw0 == FIX52)
p52.open_play()
p52.js("__click('#play-card-shadow')")
p52.js("__click('#pg-btn-quit')")
p52.open_play()
p52.js("__click('#play-card-story')")
p52.js("__click('#pg-btn-quit')")
raw1 = p52.jsj("__storageRaw()")
check('I9.2 놀이 탭·5카드 탐색·게임 시작/그만두기: 여전히 쓰기 0 · 52키 바이트 동일',
      p52.js("__writeLog()") == '[]' and raw1 == FIX52, p52.js("__writeLog()"))
p52.open_play()
p52.start_game('safety')
p52.finish_current(correct=True)
raw2 = p52.jsj("__storageRaw()")
new_keys = sorted(set(raw2) - set(FIX52))
bad_new = [k for k in new_keys if not k.startswith('cwq_history_')]
changed_stable = [k for k in FIX52 if k != 'cwq_streak' and k not in raw2]
changed_other = [k for k in FIX52 if k in raw2 and raw2[k] != FIX52[k] and k != 'cwq_streak' and not k.startswith('cwq_history_')]
check('I9.3 한 판을 마쳐도 새 키는 cwq_history_* 뿐 · 기존 52키(cwq_band·cwq_card_*·cwen_*·cwma_*·cwq_children 등)는 바이트 동일(cwq_streak 만 갱신)',
      not bad_new and not changed_stable and not changed_other, (new_keys[:6], changed_stable[:4], changed_other[:4]))

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL PLAY GAMES TESTS PASSED')
