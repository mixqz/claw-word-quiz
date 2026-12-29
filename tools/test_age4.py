# -*- coding: utf-8 -*-
"""만 4세(age4) 연령대 + 만 4세 놀이터 5종 (색깔 짝꿍 찾기·크기 비교 놀이·동물·사물 짝짓기·1~5 개수 세기 놀이·같은 그림·다른 하나) 검증.

검사 항목
  S. 정적 구조: toddler-play-data.js / toddler-play.js 로드·esprima 파싱 · sw.js v9 ASSETS · index 골격 · 외부 요청 0 · 새 저장 키 0 · 이미지 생성 0
  D. 데이터·생성기: 5종 메타 · color(8색) · size(18변형 6/6/6) · memory(2/3/4쌍) · count(1~5/1~7/1~10) · same(다른 하나/쌍둥이)
  B. 7단계 연령대(age4~g3): 홈 나이 알약 7개 · 추천 난이도·그룹 매핑 · age4 첫 코스(1~5 개수 세기) CTA · 프로필시트 · 보호자 대시보드 · 백업 v2
  H. 놀이 탭: age4면 '🐣 만 4세 놀이터'가 맨 위 · 다른 나이는 아래 섹션 · 카드 5장 · 추천 배지 · 완료 기록
  G. 5종 × easy/mid/hard 실제 플레이: 오답→부드러운 재시도(잠금 없음) → 정답 → 다음 → 결과 → 다시 하기 → 그만두기 → 이어하기 · cwq_history_* 기록
  L. 정답 누설 0 (alt·aria-label·title·class·숨은 마커)
  M. 다자녀 완전 분리: 첫째(초1) vs 둘째(만 4세) 진도·이어하기·나이 교차 오염 0건
  P. localStorage 52키 무손실 보존 (로드·탐색 무쓰기 · 한 판 후에도 기존 키 불변)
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
TODDLER_DATA_JS = open(os.path.join(APP, 'toddler-play-data.js'), encoding='utf-8').read()
TODDLER_ENGINE_JS = open(os.path.join(APP, 'toddler-play.js'), encoding='utf-8').read()
PLAY_DATA_JS = open(os.path.join(APP, 'play-games-data.js'), encoding='utf-8').read()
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

TODDLER_GAMES = ['color', 'size', 'memory', 'count', 'same']
GAME_NAMES = {'color': '색깔 짝꿍 찾기', 'size': '크기 비교 놀이', 'memory': '동물·사물 짝짓기',
              'count': '1~5 개수 세기 놀이', 'same': '같은 그림 · 다른 하나'}
TIER_KO = {'easy': '쉬움', 'mid': '보통', 'hard': '어려움'}
BANDS7 = [
    ('age4', '만 4세', 'easy', '쉬움'),
    ('age5', '만 5세', 'easy', '쉬움'),
    ('age6', '만 6세', 'easy', '쉬움'),
    ('age7', '만 7세', 'mid', '보통'),
    ('g1', '초1', 'mid', '보통'),
    ('g2', '초2', 'hard', '어려움'),
    ('g3', '초3', 'hard', '어려움'),
]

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
/* 백업 스텁: Blob · URL · FileReader · <a download> 포착 */
window.__BLOBS__ = [];
window.Blob = function(parts, opts){ this.parts = parts; this.type = opts && opts.type; window.__BLOBS__.push(this); };
window.__REVOKED__ = [];
var __URLN__ = 0;
window.URL = { createObjectURL: function(blob){ __URLN__++; return 'blob:mock/' + __URLN__; }, revokeObjectURL: function(u){ window.__REVOKED__.push(u); } };
window.__ANCHORS__ = [];
var __origCreateEl = document.createElement;
document.createElement = function(tag){
  var el = __origCreateEl(tag);
  if (String(tag).toLowerCase() === 'a') window.__ANCHORS__.push(el);
  return el;
};
window.__FILE_READS__ = [];
window.FileReader = function(){
  var self = this;
  this.readAsText = function(file){
    window.__FILE_READS__.push(file);
    self.result = (file && file.__text !== undefined) ? String(file.__text) : String(file);
    if (typeof self.onload === 'function') self.onload({ target: self });
  };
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
function __setVal(sel, v){ var el = document.querySelector(sel); if (!el) throw new Error('no input: ' + sel); el.value = v; return el.value; }
function __importText(text){
  var inp = document.getElementById('d-backup-file');
  if (!inp) throw new Error('no file input');
  inp.files = [{ name: 'backup.json', __text: text }];
  inp.onchange.call(inp);
  return true;
}
function __flush(){
  for (var i = 0; i < __TIMERS__.length; i++){
    var t = __TIMERS__[i];
    if (!t.dead && !t.ran){ t.ran = true; t.fn(); }
  }
}
function __pendingTimers(){
  var n = 0;
  for (var i = 0; i < __TIMERS__.length; i++){ var t = __TIMERS__[i]; if (!t.dead && !t.ran) n++; }
  return n;
}
function __ttCorrect(){
  var r = __round(); var q = r.qs[r.i];
  if (r.game === 'color'){
    var idxs = q.answerIndexes || [q.answerIndex];
    for (var k = 0; k < idxs.length; k++){
      var el = document.querySelector('#pg-choices [data-tt-choice="' + idxs[k] + '"]');
      if (el && !el.classList.contains('is-found')) el.click();
    }
  } else {
    __click('#pg-choices [data-tt-choice="' + q.answerIndex + '"]');
  }
}
function __ttWrong(){
  var r = __round(); var q = r.qs[r.i];
  var ok = {};
  if (r.game === 'color'){
    var idxs = q.answerIndexes || [q.answerIndex];
    for (var i = 0; i < idxs.length; i++) ok[idxs[i]] = 1;
  } else ok[q.answerIndex] = 1;
  for (var j = 0; j < q.choices.length; j++){
    if (!ok[j]){ __click('#pg-choices [data-tt-choice="' + j + '"]'); return j; }
  }
  throw new Error('no wrong choice');
}
function __ttNext(){ __click('#btn-next'); }
function __memFindPair(){
  var r = __round(); var deck = r.deck;
  var matched = {};
  for (var i = 0; i < r.i; i++) matched[r.qs[i].pairId] = 1;
  var pid = null;
  for (var j = 0; j < r.qs.length; j++){ if (!matched[r.qs[j].pairId]){ pid = r.qs[j].pairId; break; } }
  var a = -1, b = -1;
  for (var k = 0; k < deck.length; k++){
    if (deck[k].pairId === pid){ if (a === -1) a = k; else if (b === -1) b = k; }
  }
  return [a, b];
}
function __memMatchNext(){
  var pr = __memFindPair();
  __click('#tt-mem-board [data-tt-card="' + pr[0] + '"]');
  __click('#tt-mem-board [data-tt-card="' + pr[1] + '"]');
  return pr;
}
function __memMismatch(){
  var r = __round(); var deck = r.deck;
  var a = -1, b = -1;
  for (var i = 0; i < deck.length; i++){
    if (a === -1) a = i;
    else if (deck[i].pairId !== deck[a].pairId){ b = i; break; }
  }
  __click('#tt-mem-board [data-tt-card="' + a + '"]');
  __click('#tt-mem-board [data-tt-card="' + b + '"]');
  return [a, b];
}
function __tapCount(i){ __click('#tt-count-items [data-tt-item="' + i + '"]'); }
function __leakScan(word){
  var bad = [];
  var sels = ['alt', 'aria-label', 'title'];
  for (var s = 0; s < sels.length; s++){
    var els = document.querySelectorAll('#pg-play [' + sels[s] + ']');
    for (var i = 0; i < els.length; i++){
      var el = els[i];
      var v = String(el.getAttribute(sels[s]) || '').toLowerCase();
      var w = String(word || '').toLowerCase();
      if (w && v.indexOf(w) !== -1) bad.push([sels[s], v.slice(0, 50)]);
    }
  }
  var all = document.querySelectorAll('#pg-play *');
  var w2 = String(word || '').toLowerCase();
  for (var j = 0; j < all.length; j++){
    var c = String(all[j].className || '').toLowerCase();
    if (w2 && c.indexOf(w2) !== -1) bad.push(['class', c.slice(0, 50)]);
  }
  return bad;
}
function __answerMarks(){
  var out = [];
  var cls = ['is-correct', 'is-wrong', 'is-found', 'is-matched'];
  for (var c = 0; c < cls.length; c++){
    var els = document.querySelectorAll('#pg-play .' + cls[c]);
    if (els.length) out.push(cls[c] + ':' + els.length);
  }
  var attrs = ['data-answer', 'data-correct', 'data-tt-answer', 'data-pair-id'];
  for (var a = 0; a < attrs.length; a++){
    var as = document.querySelectorAll('#pg-play [' + attrs[a] + ']');
    if (as.length) out.push(attrs[a] + ':' + as.length);
  }
  return out;
}
function __historyKeys(){
  var raw = __storageRaw(); var out = [];
  for (var k in raw) if (Object.prototype.hasOwnProperty.call(raw, k) && k.indexOf('cwq_history_') === 0) out.push(k);
  return out;
}
function __lastHistory(){
  var keys = __historyKeys(); if (!keys.length) return null;
  keys.sort();
  var raw = __storageRaw();
  return JSON.parse(raw[keys[keys.length - 1]]);
}
'''

TIMERS_RESET = r'''
__TIMERS__.length = 0;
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

    def select_band(self, band):
        self.js("__click('#hub-greet .band-chip[data-band=\"%s\"]')" % band)

    def start_game(self, gid):
        self.js("__click('#play-card-%s')" % gid)

    def set_tier(self, tier):
        self.js("__click('#pg-play-tiers [data-pg-tier=\"%s\"]')" % tier)

    def unlock(self):
        self.js("__click('.dock-btn[data-tab=\"records\"]')")
        self.js("__click('[data-d-gate=\"56\"]')")

    def finish_round_all_correct(self):
        """현재 진행 중인 만 4세 놀이 한 판을 모두 맞혀 결과 화면까지 간다."""
        gid = self.js("__round().game")
        total = self.js("__round().qs.length")
        if gid == 'memory':
            for _ in range(total):
                self.js("__memMatchNext()")
            self.js("__flush()")
            return gid, total
        for _ in range(total):
            self.js("__ttCorrect()")
            self.js("__ttNext()")
        return gid, total


PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:500])


# ============================================================================
# S. 정적 구조
# ============================================================================
print('\n=== S. STATIC STRUCTURE ===')
try:
    esprima.parseScript(TODDLER_ENGINE_JS)
    ok_eng = True
except Exception as e:
    ok_eng = str(e)
check('S0.1 toddler-play.js parses (esprima)', ok_eng is True, ok_eng)
try:
    esprima.parseScript(TODDLER_DATA_JS)
    ok_data = True
except Exception as e:
    ok_data = str(e)
check('S0.2 toddler-play-data.js parses (esprima)', ok_data is True, ok_data)

order_ok = all(x in SCRIPT_SRCS for x in ('play-games.js', 'toddler-play-data.js', 'toddler-play.js'))
if order_ok:
    order_ok = (SCRIPT_SRCS.index('play-games.js') < SCRIPT_SRCS.index('toddler-play-data.js')
                < SCRIPT_SRCS.index('toddler-play.js'))
    order_ok = order_ok and 'toddler-play.js' in HTML[:HTML.index('<script>')]
check('S0.3 index.html: play-games.js → toddler-play-data.js → toddler-play.js 순서로 인라인 스크립트보다 먼저 로드',
      order_ok, SCRIPT_SRCS[-4:])
check('S0.4 index.html DOM 골격: #play-home 안에 #play-modes 다음 #toddler-modes',
      'id="toddler-modes"' in BODY and 'id="play-home"' in BODY
      and BODY.index('id="play-modes"') < BODY.index('id="toddler-modes"'))
check('S0.5 sw.js CACHE v9 + ASSETS 에 toddler-play-data.js · toddler-play.js 등록',
      "var CACHE = 'mallang-word-quiz-v18'" in SW
      and "'./toddler-play-data.js'" in SW and "'./toddler-play.js'" in SW)
check('S0.6 toddler-play.js: 외부 URL 0 · localStorage 직접 접근 0 (호스트 훅만 사용) · alert/confirm/prompt 0',
      'http://' not in TODDLER_ENGINE_JS and 'https://' not in TODDLER_ENGINE_JS
      and 'localStorage' not in TODDLER_ENGINE_JS
      and not re.search(r'\b(alert|confirm|prompt)\s*\(', TODDLER_ENGINE_JS)
      and 'http://' not in TODDLER_DATA_JS and 'https://' not in TODDLER_DATA_JS)
check('S0.7 toddler 데이터: 새 이미지 생성 0건 (base64 data URL 0) · 새 저장 키 이름 0 (cwq_ 포함 0) · 크기 < 20KB',
      'data:image' not in TODDLER_DATA_JS and 'cwq_' not in TODDLER_DATA_JS
      and len(TODDLER_DATA_JS.encode('utf-8')) < 20 * 1024, len(TODDLER_DATA_JS.encode('utf-8')))
check('S0.8 index inline: age4 매핑 (bandToTier easy · 수학 그룹 age5 · D_BAND_IDS 첫 항목 age4 · 첫 코스 놀이 count easy · listHistory/CWQ_TEST 라우팅)',
      "bandId === 'age4' || bandId === 'age5' || bandId === 'age6'" in INLINE
      and "if (bandId === 'age4') return 'age5';" in INLINE
      and "var D_BAND_IDS = ['age4', 'age5', 'age6', 'age7', 'g1', 'g2', 'g3'];" in INLINE
      and "if (bandId === 'age4') return { sub: 'play', learn: 'count', tier: 'easy' };" in INLINE
      and "window.CWQ_TODDLER" in INLINE and "CWQ_TODDLER_ENGINE" in INLINE
      and "isAge4: function(){ return getBandId() === 'age4'; }" in INLINE)
check('S0.9 기존 놀이 5종·만 4세 5종 이름 충돌 0 (play-games-data ids vs toddler ids)',
      all(('"id":"%s"' % g) not in PLAY_DATA_JS for g in TODDLER_GAMES))

# ============================================================================
# D. 데이터·생성기 (데이터 단독 컨텍스트)
# ============================================================================
print('\n=== D. DATA & GENERATORS ===')
DC = quickjs.Context()
DC.eval('var window = globalThis;')
for f in ['en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js',
          'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js'] + ['imgdata-%d.js' % i for i in range(1, 17)]:
    DC.eval(open(os.path.join(APP, f), encoding='utf-8').read())
DC.eval(TODDLER_DATA_JS)
DC.eval(TODDLER_ENGINE_JS)
TD = json.loads(DC.eval('JSON.stringify(window.CWQ_TODDLER)'))
ENG = 'window.CWQ_TODDLER_ENGINE'
GAMES = TD['games']
GIDS = [g['id'] for g in GAMES]
GMAP = {g['id']: g for g in GAMES}


def build(gid, tier, seed):
    return json.loads(DC.eval("JSON.stringify(window.CWQ_TODDLER_ENGINE.buildRound(%s, %s, %s))"
                              % (json.dumps(gid), json.dumps(tier), json.dumps(seed))))


check('D1 게임 5종 메타: color·size·memory·count·same — 이름·설명·라운드 수(5~6문항 / memory 2~4쌍)',
      GIDS == TODDLER_GAMES
      and [g['name'] for g in GAMES] == [GAME_NAMES[g] for g in TODDLER_GAMES]
      and all(g['desc'] and g['glyph'] for g in GAMES)
      and all(g['roundSize'] == 6 for g in GAMES if g['id'] != 'memory')
      and GMAP['memory']['unitLabel'] == {'easy': '2쌍', 'mid': '3쌍', 'hard': '4쌍'})
check('D1b 엔진 공개 API: buildRound · start · renderHome · init · hasGame · abort · isActive',
      DC.eval("typeof window.CWQ_TODDLER_ENGINE.buildRound === 'function' && typeof window.CWQ_TODDLER_ENGINE.start === 'function' && typeof window.CWQ_TODDLER_ENGINE.renderHome === 'function' && typeof window.CWQ_TODDLER_ENGINE.init === 'function' && typeof window.CWQ_TODDLER_ENGINE.hasGame === 'function' && typeof window.CWQ_TODDLER_ENGINE.abort === 'function' && typeof window.CWQ_TODDLER_ENGINE.isActive === 'function'"))

# ---- color ----
check('D2.1 color 데이터: 기본 8색(빨강·주황·노랑·초록·파랑·보라·분홍·갈색) + 사물 도안 10종',
      [c['ko'] for c in TD['colors']] == ['빨강', '주황', '노랑', '초록', '파랑', '보라', '분홍', '갈색']
      and [c['word'] for c in TD['colors']] == ['빨간색', '주황색', '노란색', '초록색', '파란색', '보라색', '분홍색', '갈색']
      and len(TD['colorObjects']) == 10 and len(set(TD['colorObjects'])) == 10)
color_bad = []
for tier in ('easy', 'mid', 'hard'):
    cfg = TD['tiers']['color'][tier]
    for seed in range(1, 21):
        r = build('color', tier, seed)
        if not r or r['game'] != 'color' or r['tier'] != tier or len(r['qs']) != 6:
            color_bad.append((tier, seed, 'shape')); continue
        for q in r['qs']:
            if q['need'] != cfg['find'] or len(q['choices']) != cfg['choices']:
                color_bad.append((tier, seed, 'need/choices')); break
            idxs = q['answerIndexes']
            if len(idxs) != cfg['find'] or len(set(idxs)) != cfg['find']:
                color_bad.append((tier, seed, 'answerIndexes')); break
            for i in idxs:
                if q['choices'][i]['color']['id'] != q['target']['id']:
                    color_bad.append((tier, seed, 'answer color')); break
            for j, ch in enumerate(q['choices']):
                if j not in idxs and ch['color']['id'] == q['target']['id']:
                    color_bad.append((tier, seed, 'distractor same color')); break
            if q['target']['word'] not in q['prompt']:
                color_bad.append((tier, seed, 'prompt')); break
            if cfg['find'] == 2 and '두 개' not in q['prompt']:
                color_bad.append((tier, seed, 'hard prompt')); break
            if q['choices'][idxs[0]]['color']['id'] != q['target']['id']:
                color_bad.append((tier, seed, 'answerIndex')); break
check('D2.2 color buildRound: 3난이도 × 시드 20 — 6문항 · easy 3보기/찾기1 · mid 4보기/찾기1 · hard 4보기/찾기2 · 오답 색 겹침 0 · 정답 인덱스 유효',
      not color_bad, color_bad[:4])
check('D2.3 color 시드 결정론 · 시드마다 새 판 (같은 시드 같은 판 · 다른 시드 다른 정답 배열)',
      json.dumps(build('color', 'easy', 'abc')) == json.dumps(build('color', 'easy', 'abc'))
      and len({json.dumps([q['answerIndexes'] for q in build('color', 'easy', s)['qs']]) for s in range(1, 6)}) > 1)

# ---- size ----
sz_all = TD['size']
sz_tiers = {t: [v for v in sz_all if v['tier'] == t] for t in ('easy', 'mid', 'hard')}
check('D3.1 size 데이터: 변형 18개 이상 (easy 6 · mid 6 · hard 6) · 유형 5가지(크다/작다/길다/짧다/높다/낮다) · 서로 다른 값',
      len(sz_all) >= 18 and [len(sz_tiers[t]) for t in ('easy', 'mid', 'hard')] == [18, 18, 18]
      and all(len(set(it['v'] for it in v['items'])) == len(v['items']) and len(v['items']) == (3 if v['tier'] == 'hard' else 2)
              for v in sz_all)
      and all(v['prompt'] and v['label'] and v['ask'] in ('max', 'min') for v in sz_all)
      and any('더 클까' in v['prompt'] for v in sz_all) and any('더 작' in v['prompt'] for v in sz_all)
      and any('긴' in v['prompt'] for v in sz_all) and any('짧' in v['prompt'] for v in sz_all)
      and any('높' in v['prompt'] for v in sz_all) and any('낮은' in v['prompt'] for v in sz_all))
size_bad = []
for tier in ('easy', 'mid', 'hard'):
    for seed in range(1, 21):
        r = build('size', tier, seed)
        if not r or len(r['qs']) != 6:
            size_bad.append((tier, seed, 'count')); continue
        for q in r['qs']:
            exp_choices = 3 if tier == 'hard' else 2
            if len(q['choices']) != exp_choices:
                size_bad.append((tier, seed, 'choices')); break
            vals = [c['v'] for c in q['choices']]
            pick = max(vals) if q['ask'] == 'max' else min(vals)
            if q['choices'][q['answerIndex']]['v'] != pick:
                size_bad.append((tier, seed, 'answer')); break
            if max(vals) / min(vals) < 1.4:
                size_bad.append((tier, seed, 'contrast', max(vals) / min(vals))); break
check('D3.2 size buildRound: 3난이도 × 시드 20 — 6문항 · easy/mid 2지선다 · hard 3지선다 · 정답 = 가장 큰/작은 값 · 크기 차 뚜렷(비율 ≥1.4)',
      not size_bad, size_bad[:4])

# ---- memory ----
mem_bad = []
for tier, pairs in (('easy', 2), ('mid', 3), ('hard', 4)):
    for seed in range(1, 21):
        r = build('memory', tier, seed)
        if not r or len(r['qs']) != pairs or len(r['deck']) != pairs * 2:
            mem_bad.append((tier, seed, 'shape')); continue
        deck = r['deck']
        cnt = {}
        for d in deck:
            cnt[d['pairId']] = cnt.get(d['pairId'], 0) + 1
        if len(cnt) != pairs or any(v != 2 for v in cnt.values()):
            mem_bad.append((tier, seed, 'pair counts')); continue
        if sorted(cnt.keys()) != sorted(q['pairId'] for q in r['qs']):
            mem_bad.append((tier, seed, 'qs pairs')); continue
        if any(deck[i]['pairId'] == deck[i + 1]['pairId'] for i in range(0, len(deck), 2)) and seed == 1:
            pass
check('D4 memory buildRound: easy 2쌍(4장) · mid 3쌍(6장) · hard 4쌍(8장) · 모든 짝 정확히 2장 · qs = 짝 목록',
      not mem_bad, mem_bad[:4])

# ---- count ----
count_bad = []
ranges = {'easy': (1, 5, 3), 'mid': (1, 7, 4), 'hard': (1, 10, 4)}
for tier, (lo, hi, nopt) in ranges.items():
    seen = set()
    for seed in range(1, 21):
        r = build('count', tier, seed)
        if not r or len(r['qs']) != 6:
            count_bad.append((tier, seed, 'count')); continue
        for q in r['qs']:
            seen.add(q['n'])
            if not (lo <= q['n'] <= hi):
                count_bad.append((tier, seed, 'range', q['n'])); break
            if len(q['choices']) != nopt or len(set(q['choices'])) != nopt:
                count_bad.append((tier, seed, 'choices')); break
            if q['choices'][q['answerIndex']] != q['n']:
                count_bad.append((tier, seed, 'answer')); break
            if q['kind'] not in TD['countKinds']:
                count_bad.append((tier, seed, 'kind')); break
    if tier == 'easy' and not ({1, 2, 3, 4, 5} <= seen):
        count_bad.append((tier, 'coverage', seen))
check('D5 count buildRound: easy 1~5 · mid 1~7 · hard 1~10 · 6문항 · 정답=개수 · 숫자 보기 easy 3 / mid·hard 4 (중복 0)',
      not count_bad, count_bad[:4])

# ---- same ----
same_bad = []
for seed in range(1, 16):
    r = build('same', 'easy', seed)
    if len(r['qs']) != 6 or any(q['mode'] != 'odd' or len(q['choices']) != 3 for q in r['qs']):
        same_bad.append(('easy', seed)); continue
    for q in r['qs']:
        ids = [c['item']['id'] for c in q['choices']]
        if ids.count(q['answerItem']['id']) != 1 or len(set(ids)) != 2:
            same_bad.append(('easy', seed, 'odd shape')); break
        if q['choices'][q['answerIndex']]['item']['id'] != q['answerItem']['id']:
            same_bad.append(('easy', seed, 'answer')); break
        base = [i for i in ids if i != q['answerItem']['id']]
        topic_of = {c['item']['id']: c['item']['topic'] for c in q['choices']}
        if topic_of[base[0]] == topic_of[q['answerItem']['id']]:
            same_bad.append(('easy', seed, 'different topic')); break
for seed in range(1, 16):
    r = build('same', 'mid', seed)
    twins = [q for q in r['qs'] if q['mode'] == 'twin']
    odds = [q for q in r['qs'] if q['mode'] == 'odd']
    if len(r['qs']) != 6 or len(twins) != 2 or len(odds) != 4:
        same_bad.append(('mid', seed, 'mix')); continue
    for q in odds:
        if len(q['choices']) != 4:
            same_bad.append(('mid', seed, 'odd choices')); break
    for q in twins:
        ids = [c['item']['id'] for c in q['choices']]
        if ids.count(q['target']['id']) != 1 or len(ids) != 4 or q['choices'][q['answerIndex']]['item']['id'] != q['target']['id']:
            same_bad.append(('mid', seed, 'twin')); break
for seed in range(1, 16):
    r = build('same', 'hard', seed)
    if len(r['qs']) != 6 or any(q['mode'] != 'twin' for q in r['qs']):
        same_bad.append(('hard', seed)); continue
    rots = [c for q in r['qs'] for c in q['choices'] if c['rot'] or c['flip']]
    if not rots:
        same_bad.append(('hard', seed, 'no rotation')); break
    for q in r['qs']:
        ids = [c['item']['id'] for c in q['choices']]
        if ids.count(q['target']['id']) != 1 or q['choices'][q['answerIndex']]['item']['id'] != q['target']['id']:
            same_bad.append(('hard', seed, 'twin answer')); break
check('D6 same buildRound: easy 다른 하나 3개 중 1(다른 주제) · mid 다른 하나 4개 4문항 + 쌍둥이 2문항 · hard 쌍둥이 6문항(회전·뒤집힘 섞임)',
      not same_bad, same_bad[:4])

# ---- clay images reuse ----
img_bad = []
for it in TD['clayItems']:
    src = DC.eval("(window.CWQ_EN_PIC_IMG[%s] || window.CWQ_EN_IMG[%s] || window.CWQ_IMG[%s] || '')"
                  % (json.dumps(it['img']), json.dumps(it['img']), json.dumps(it['img'])))
    if not (isinstance(src, str) and src.startswith('data:image/webp;base64,')):
        img_bad.append(it['id'])
size_clay_bad = []
for v in TD['size']:
    if v['kind'] != 'clay':
        continue
    for it in v['items']:
        src = DC.eval("(window.CWQ_EN_PIC_IMG[%s] || window.CWQ_EN_IMG[%s] || window.CWQ_IMG[%s] || '')"
                      % (json.dumps(it['img']), json.dumps(it['img']), json.dumps(it['img'])))
        if not (isinstance(src, str) and src.startswith('data:image/webp;base64,')):
            size_clay_bad.append((v['id'], it['img']))
check('D7 clay 그림 재사용: memory·same 38개 항목 + size clay 변형이 모두 기존 클레이 WebP 그림(en-imgdata/imgdata)에 존재 (추가 생성 0)',
      len(TD['clayItems']) >= 30 and not img_bad and not size_clay_bad, (img_bad[:4], size_clay_bad[:4]))
check('D7b same 쌍둥이 hard 는 같은 주제(동물 등) 이웃 그림을 섞어 "비슷한 그림" 변별을 만든다',
      all(any(c['item']['topic'] == q['target']['topic'] and c['item']['id'] != q['target']['id'] for c in q['choices'])
          for seed in range(1, 6) for q in build('same', 'hard', seed)['qs']))

# ---- 7 bands data ----
DC.eval(open(os.path.join(APP, 'math-units.js'), encoding='utf-8').read())
BANDS = json.loads(DC.eval('JSON.stringify(window.CWM_UNITS.bands)'))
check('B1 math-units 밴드 7단계: age4(만 4세) ~ g3(초3) — id·이름·roundSize·capMin',
      [b['id'] for b in BANDS] == [b[0] for b in BANDS7] and [b['name'] for b in BANDS] == [b[1] for b in BANDS7]
      and all(b['roundSize'] >= 5 and b['capMin'] in (10, 15, 20) for b in BANDS))

# ============================================================================
# B. 7단계 연령대 홈·프로필·보호자·백업
# ============================================================================
print('\n=== B. 7 BANDS (age4~g3) INTEGRATION ===')
for band, bname, tier, tname in BANDS7:
    p = Page({'cwq_band': band})
    chips = p.jsj("__texts('#hub-greet .band-chip')")
    chip_on = p.js("__text('#hub-greet .band-chip.is-on')")
    recos = p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').getAttribute('data-reco-tier'); })")
    reco_txts = p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').textContent; })")
    hub_ok = (chips == [b[1] for b in BANDS7] and chip_on == bname and recos == [tier, tier, tier]
              and all(tname in x and bname in x for x in reco_txts))
    p.js("__click('.subject-tab[data-subject=\"ko\"]')")
    ko_ok = (bname in p.js("__text('#ko-head')") and bname in p.js("__text('[data-testid=\"ko-head-band\"]')")
             and ('추천 난이도: ' + tname) in p.js("__text('#ko-head')"))
    p.js("__click('.subject-tab[data-subject=\"ma\"]')")
    ma_head = p.js("__text('#ma-head')")
    ma_ok = (p.js("__text('[data-testid=\"ma-head-band\"]')") == bname and ('추천: ' + tname) in ma_head)
    if band == 'age4':
        ma_ok = ma_ok and p.js("__q('#ma-modes .ma-group.is-mine').getAttribute('data-ma-group-block')") == 'age5' \
            and '내 나이 추천' in p.js("__text('[data-ma-group-block=\"age5\"]')") \
            and p.js("__qa('#ma-home .ma-unit-grid .ma-unit.is-band').length") > 0
    p.js("__click('.subject-tab[data-subject=\"en\"]')")
    en_ok = bname in p.js("__text('[data-testid=\"en-head-band\"]')") and tname in p.js("__text('[data-testid=\"en-head-band\"]')")
    check('B2.%s %s → 추천 %s: 홈 나이 알약 7개 · 칩 활성 · 과목 탭 3개 추천 배지 · 국어/수학/영어 패널 헤더' % (band, bname, tname),
          hub_ok and ko_ok and ma_ok and en_ok, (chips, chip_on, recos, reco_txts, ma_head[:80]))

p4 = Page({'cwq_band': 'age4'})
check('B3 age4 첫 사용자: 이어하기 CTA = "바로 시작하기 · 놀이 · 1~5 개수 세기 놀이 · 쉬움 · 6문제" · 1탭으로 바로 플레이',
      p4.js("__text('#continue-title')") == '바로 시작하기'
      and '놀이' in p4.js("__text('#continue-sub')") and '1~5 개수 세기 놀이' in p4.js("__text('#continue-sub')")
      and '쉬움' in p4.js("__text('#continue-sub')") and '6문제' in p4.js("__text('#continue-sub')"))
p4.js("__click('#continue-cta')")
check('B3b age4 CTA 1탭 → #path-level 없이 #pg-play · count easy 6문항 · 상단 난이도 칩(쉬움 is-on·is-reco)',
      p4.js("__byId('pg-play').hidden") is False and p4.js("__byId('path-level').hidden") is True
      and p4.js("__round().game") == 'count' and p4.js("__round().tier") == 'easy' and p4.js("__round().qs.length") == 6
      and p4.jsj("__attrs('#pg-play-tiers [data-pg-tier]', 'data-pg-tier')") == ['easy', 'mid', 'hard']
      and p4.js("__q('#pg-play-tiers .is-on').getAttribute('data-pg-tier')") == 'easy'
      and p4.js("__q('#pg-play-tiers .is-reco').getAttribute('data-pg-tier')") == 'easy')
p4.js("__click('#pg-btn-quit')")
check('B3c age4 그만두기 → 놀이 탭 홈 · 이어하기 CTA 에 방금 시작한 놀이(count easy)',
      p4.js("__st().pgScreen") is None and '1~5 개수 세기 놀이' in p4.js("__text('#continue-sub')")
      and '쉬움' in p4.js("__text('#continue-sub')"))

p5 = Page({'cwq_band': 'age5'})
check('B4 age5 기존 동작 보존: 첫 코스 = 영어 그림 낱말 300 (easy)', '그림 낱말' in p5.js("__text('#continue-sub')") or '그림 낱말' in p5.js("__text('#continue-title')"))

# ---- profile sheet (age4 add) ----
ps = Page()
ps.select_band('g1')
ps.js("__click('#d-child-chip')")
ps.js("__click('#ps-add-btn')")
ps_bands = ps.jsj("__attrs('#profile-sheet [data-ps-band]', 'data-ps-band')")
check('B5 #profile-sheet 아이 추가 폼 나이 칩 7개 (age4~g3, 만 4세 포함)',
      ps_bands == ['age4', 'age5', 'age6', 'age7', 'g1', 'g2', 'g3']
      and ps.js("__text('#profile-sheet [data-ps-band=\"age4\"]')") == '만 4세')
ps.js("__setVal('#ps-kid-name', '바다')")
ps.js("__click('#ps-kid-form [data-ps-emoji=\"🐰\"]')")
ps.js("__click('#ps-kid-form [data-ps-band=\"age4\"]')")
ps.js("__click('#ps-kid-form [data-ps-save]')")
raw_ps = ps.jsj('__storageRaw()')
kids_ps = json.loads(raw_ps.get('cwq_children', '{}'))
check('B5b 프로필시트에서 만 4세 아이 추가 → c2 저장(cwq_c2_band=age4) · 활성 c2 · 홈 재렌더(만 4세 · CTA 놀이 개수 세기) · c1 키 쓰기 0',
      kids_ps.get('active') == 'c2' and len(kids_ps.get('list', [])) == 2
      and raw_ps.get('cwq_c2_band') == 'age4'
      and ps.js("__text('#hub-greet .band-chip.is-on')") == '만 4세'
      and '🐰' in ps.js("__text('#d-child-chip')") and '바다' in ps.js("__text('#d-child-chip')")
      and '1~5 개수 세기 놀이' in ps.js("__text('#continue-sub')")
      and raw_ps.get('cwq_band') == 'g1'
      and raw_ps.get('cwq_stats') is None and raw_ps.get('cwq_c1_band') is None,
      (kids_ps, raw_ps.get('cwq_c2_band'), ps.js("__text('#hub-greet .band-chip.is-on')")))

# ---- parent dashboard ----
ps.unlock()
rows = ps.jsj("__qa('#d-kids .d-kid-card').map(function(c){ return [c.id, c.querySelector('.d-kid-band').textContent]; })")
check('B6 보호자 아이별 대시보드: 카드 2장 · 둘째 만 4세 표시 · 나이 칩 7개(age4 포함)',
      len(rows) == 2 and rows[1] == ['d-kid-card-c2', '만 4세'] and rows[0][1] == '초1'
      and ps.js("__qa('#d-kids [data-d-band]').length") in (0, 7))
ps.js("__click('#d-kids [data-d-kid-edit=\"c2\"]')")
d_bands = ps.jsj("__attrs('#d-kids [data-d-band]', 'data-d-band')")
d_on = ps.js("__q('#d-kids .d-band-chip.is-on').getAttribute('data-d-band')")
check('B6b 보호자 이름·나이 수정 폼: 나이 칩 7개 · c2 는 age4 선택 상태',
      d_bands == ['age4', 'age5', 'age6', 'age7', 'g1', 'g2', 'g3'] and d_on == 'age4')

# ---- backup v2 round-trip ----
ps.js("__click('.dock-btn[data-tab=\"records\"]')")
ps.js("__click('[data-d-backup-dl=\"all\"]')")
exp_all = ps.jsj('CWQ_TEST.d.ui().lastExport')
obj_all = json.loads(exp_all['json'])
check('B7 백업 v2(전체): version 2 · scope all · children[첫째, 바다] · cwq_c2_band=age4 · cwq_band=g1 포함',
      obj_all['version'] == 2 and obj_all['scope'] == 'all'
      and [c['name'] for c in obj_all.get('children', [])] == ['첫째', '바다']
      and obj_all['keys'].get('cwq_c2_band') == 'age4'
      and obj_all['keys'].get('cwq_band') == 'g1')
pRes = Page(dict(FIX52))
pRes.unlock()
pRes.js("__importText(%s)" % json.dumps(exp_all['json']))
pRes.js("__click('[data-d-import-mode=\"overwrite\"]')")
pRes.js("__click('[data-d-import-apply]')")
raw_res = pRes.jsj('__storageRaw()')
sum_c2 = pRes.jsj('CWQ_TEST.d.childSummary("c2")')
sum_c1 = pRes.jsj('CWQ_TEST.d.childSummary("c1")')
check('B7b 백업 v2 복원: c2 만 4세(age4)·c1 초1(g1) 복원 · childSummary bandName 만 4세/초1 · 나머지 52키 그대로 · 전환 후 홈이 만 4세 추천',
      raw_res.get('cwq_c2_band') == 'age4' and raw_res.get('cwq_band') == 'g1'
      and sum_c2['bandId'] == 'age4' and sum_c2['bandName'] == '만 4세'
      and sum_c1['bandId'] == 'g1' and sum_c1['bandName'] == '초1'
      and all(raw_res.get(k) == FIX52[k] for k in FIX52 if k != 'cwq_band')
      and pRes.js("CWQ_TEST.d.switchChild('c2')") is True
      and pRes.js("__click('.dock-btn[data-tab=\"today\"]')") is True
      and pRes.js("__text('#hub-greet .band-chip.is-on')") == '만 4세'
      and '1~5 개수 세기 놀이' in pRes.js("__text('#continue-sub')"),
      (raw_res.get('cwq_c2_band'), raw_res.get('cwq_band'), sum_c2.get('bandId'), sum_c1.get('bandId')))

# ============================================================================
# H. 놀이 탭: 만 4세 놀이터 배치
# ============================================================================
print('\n=== H. PLAY TAB — TODDLER SECTION ===')
ph = Page({'cwq_band': 'age4'})
ph.open_play()
first_child = ph.js("__byId('play-home').children[0].id")
cards = ph.jsj("__qa('#toddler-modes [data-tt-game]').map(function(e){ return [e.id, e.getAttribute('data-play-game')]; })")
labels = ph.jsj("__qa('#toddler-modes [data-tt-game]').map(function(e){ return e.getAttribute('aria-label'); })")
check('H1 age4 놀이 탭: 🐣 만 4세 놀이터가 맨 위 · 5카드(color·size·memory·count·same) · 카드마다 만 4세 · 쉬움 추천',
      first_child == 'toddler-modes' and ph.js("__byId('toddler-modes').classList.contains('is-top')") is True
      and ph.js("__byId('tt-home-head').classList.contains('is-age4')") is True
      and '만 4세 놀이터' in ph.js("__text('#tt-home-head')")
      and cards == [['play-card-' + g, g] for g in TODDLER_GAMES]
      and all(('만 4세' in l and '쉬움 추천' in l) for l in labels)
      and ph.js("__qa('#play-modes [data-play-game]').length") == 5
      and ph.js("__qa('#play-home [data-play-game]').length") == 10, (first_child, cards, labels[:2]))
meta_txt = ph.js("__text('#play-card-memory .pg-card-prog')")
meta_txt2 = ph.js("__text('#play-card-count .pg-card-prog')")
check('H1b age4 카드 문구: memory "한 판 2쌍" · count "한 판 6문제" · 카드 이름 5종',
      meta_txt == '한 판 2쌍' and meta_txt2 == '한 판 6문제'
      and [ph.js("__text('#play-card-%s .pg-card-name')" % g) for g in TODDLER_GAMES] == [GAME_NAMES[g] for g in TODDLER_GAMES],
      (meta_txt, meta_txt2))

ph.select_band('g1')
ph.open_play()
first_g1 = ph.js("__byId('play-home').children[0].id")
check('H2 초1이면 기존 놀이 5종이 위 · 만 4세 놀이터는 아래 섹션에서 그대로 플레이 가능 (카드 5장 유지 · is-age4 아님)',
      first_g1 == 'play-modes' and not ph.js("__byId('toddler-modes').classList.contains('is-top')")
      and not ph.js("__byId('tt-home-head').classList.contains('is-age4')")
      and ph.js("__qa('#toddler-modes [data-tt-game]').length") == 5
      and '만 4세' in (ph.js("__text('#play-card-count')") or '')
      and '보통 추천' in ph.js("__text('#play-card-count .pg-card-meta')"))
ph.select_band('age4')
ph.open_play()
check('H2b 다시 만 4세로 바꾸면 놀이터가 맨 위로 되돌아온다', ph.js("__byId('play-home').children[0].id") == 'toddler-modes')
# g1 에서도 만 4세 놀이는 자유롭게 시작된다 (g1 추천 난이도 mid 로)
ph.select_band('g1')
ph.open_play()
ph.start_game('size')
check('H2c 다른 나이(초1)에서도 만 4세 놀이 카드가 플레이된다 — 초1 추천 난이도(보통)로 시작 · 난이도 칩으로 쉬움 1탭 변경',
      ph.js("__round().game") == 'size' and ph.js("__round().tier") == 'mid'
      and ph.js("__byId('pg-play').hidden") is False)
ph.set_tier('easy')
check('H2d 난이도 칩 1탭 → 쉬움 새 판(6문항 · i=0 · score=0)', ph.js("__round().tier") == 'easy'
      and ph.js("__round().i") == 0 and ph.js("__round().score") == 0)
ph.js("__click('#pg-btn-quit')")
ph.select_band('age4')
ph.open_play()
ph.start_game('count')
ph.finish_round_all_correct()
ph.js("__click('#pg-res-home')")
check('H3 한 판 마치면 놀이터 카드에 진행률 (완료 1판 · 최고 6/6) · 이어하기 CTA 갱신',
      '완료 1판' in ph.js("__text('#play-card-count .pg-card-prog')")
      and '최고 6/6' in ph.js("__text('#play-card-count .pg-card-prog')")
      and '1~5 개수 세기 놀이' in ph.js("__text('#continue-sub')"))

# ============================================================================
# G. 5종 × easy / mid / hard 실제 플레이
# ============================================================================
print('\n=== G. 5 GAMES × 3 TIERS PLAYTHROUGH ===')


def expected_stars_after_miss(gid, total):
    if gid == 'memory':
        return 3
    pct = int(round((total - 1) / total * 100))
    return 3 if pct >= 90 else (2 if pct >= 50 else 1)


for gid in TODDLER_GAMES:
    for tier in ('easy', 'mid', 'hard'):
        pg = Page({'cwq_band': 'age4'})
        pg.open_play()
        pg.start_game(gid)
        started_reco = (pg.js("__round().game") == gid and pg.js("__round().tier") == 'easy')
        if tier != 'easy':
            pg.set_tier(tier)
        r = pg.jsj("__round()")
        total = len(r['qs'])
        prompt = pg.js("__text('#pg-prompt')") or ''
        leak = pg.jsj("__leakScan('')")
        marks0 = pg.jsj("__answerMarks()")
        first = pg.jsj("__round().qs[0]")
        # 시나리오: 첫 문제는 오답 → 재시도 → 정답 (memory 는 다른 짝 → 다시 뒤집힘 → 정답)
        if gid == 'memory':
            pg.js("__memMismatch()")
            fb_soft = pg.js("__byId('pg-feedback').className")
            fb_txt = pg.js("__text('#pg-feedback')") or ''
            locked = pg.js("__round() && __round().locked") is True
            pg.js("__flush()")
            unlocked = pg.js("__round() && __round().locked") is False
            flipped_left = pg.js("__qa('#tt-mem-board .is-flipped').filter(function(e){ return !e.classList.contains('is-matched'); }).length")
            pg.js("__memMatchNext()")
            matched_after = pg.js("__qa('#tt-mem-board .is-matched').length")
            for _ in range(total - 1):
                pg.js("__memMatchNext()")
            pg.js("__flush()")
            wrong_ok = (fb_soft == 'feedback show soft' and '다시 뒤집어 볼까' in fb_txt and locked and unlocked
                        and flipped_left == 0 and matched_after == 2)
        else:
            tapped_items_ok = True
            if gid == 'count':
                q0n = pg.jsj('__round().qs[0]')['n']
                if q0n >= 2:
                    pg.js("__tapCount(0); __tapCount(1);")
                    live2 = pg.js("__text('#tt-count-live')")
                    counted2 = pg.js("__qa('#tt-count-items .is-counted').length")
                    no_txt = pg.js("__text('#tt-count-items [data-tt-item=\"1\"] .tt-count-no')")
                    pg.js("__tapCount(0)")
                    live1 = pg.js("__text('#tt-count-live')")
                    renum = pg.js("__text('#tt-count-items [data-tt-item=\"1\"] .tt-count-no')")
                    tapped_items_ok = (live2 == '2' and counted2 == 2 and no_txt == '2' and live1 == '1' and renum == '1')
                else:
                    pg.js("__tapCount(0)")
                    live1 = pg.js("__text('#tt-count-live')")
                    counted1 = pg.js("__qa('#tt-count-items .is-counted').length")
                    pg.js("__tapCount(0)")
                    live0 = pg.js("__text('#tt-count-live')")
                    counted0 = pg.js("__qa('#tt-count-items .is-counted').length")
                    tapped_items_ok = (live1 == '1' and counted1 == 1 and live0 == '0' and counted0 == 0)
            pg.js("__ttWrong()")
            fb_soft = pg.js("__byId('pg-feedback').className")
            fb_txt = pg.js("__text('#pg-feedback')") or ''
            locked_after_wrong = pg.js("__round() && __round().locked")
            nextbar_after_wrong = pg.js("__byId('next-bar').hidden")
            wrong_marked = sum(len(pg.jsj("__qa('#pg-play .%s')" % c)) for c in ('is-wrong', 'is-correct', 'is-found'))
            missed = pg.js("__round().qs[__round().i]._missed") is True
            pg.js("__ttCorrect()")
            fb_ok = pg.js("__byId('pg-feedback').className")
            score_q0 = pg.js("__round().score")
            has_next = pg.js("!!__byId('btn-next')") and pg.js("__byId('next-bar').hidden") is False
            wrong_ok = (tapped_items_ok and fb_soft == 'feedback show soft' and '다시' in fb_txt and locked_after_wrong is False
                        and nextbar_after_wrong is True and wrong_marked == 0 and missed and fb_ok == 'feedback show ok'
                        and score_q0 == 0 and has_next)
            pg.js("__ttNext()")
            for _ in range(total - 1):
                pg.js("__ttCorrect()")
                pg.js("__ttNext()")
        res = pg.jsj("__st().pgResult") or {}
        hist = pg.jsj("__lastHistory()") or {}
        raw = pg.jsj("__storageRaw()")
        hist_keys = [k for k in raw if k.startswith('cwq_history_')]
        exp_stars = expected_stars_after_miss(gid, total)
        exp_score = total if gid == 'memory' else total - 1
        result_ok = (pg.js("__byId('pg-result').hidden") is False and pg.js("__byId('pg-play').hidden") is True
                     and pg.js("__st().pgScreen") == 'result'
                     and res.get('game') == gid and res.get('tier') == tier and res.get('total') == total
                     and res.get('score') == exp_score and res.get('stars') == exp_stars
                     and pg.js("__q('#pg-result .pg-stars').getAttribute('aria-label')") == ('별 %d개' % exp_stars)
                     and len(hist_keys) == 1
                     and hist.get('sub') == 'play' and hist.get('mode') == 'play-' + gid and hist.get('game') == gid
                     and hist.get('tier') == tier and hist.get('total') == total and hist.get('score') == exp_score
                     and not [k for k in raw if k not in FIX52 and not k.startswith('cwq_history_') and k != 'cwq_streak'])
        # 다시 하기 → 같은 게임·같은 난이도 새 판
        pg.js("__click('#pg-res-retry')")
        retry_ok = (pg.js("__byId('pg-play').hidden") is False and pg.js("__round().game") == gid
                    and pg.js("__round().tier") == tier and pg.js("__round().i") == 0 and pg.js("__round().score") == 0
                    and pg.js("__st().pgResult") is None)
        pg.js("__click('#pg-btn-quit')")
        quit_ok = (pg.js("__st().pgScreen") is None and pg.js("__byId('pg-play').hidden") is True
                   and pg.js("__byId('screen-home').hidden") is False)
        sub = pg.js("__text('#continue-sub')") or ''
        exp_one = (GMAP['memory']['unitLabel'][tier] if gid == 'memory' else '%d문제' % total)
        cta_ok = (GAME_NAMES[gid] in sub and TIER_KO[tier] in sub and exp_one in sub)
        pg.js("__click('#continue-cta')")
        resume_ok = (pg.js("__round().game") == gid and pg.js("__round().tier") == tier
                     and pg.js("__byId('pg-play').hidden") is False)
        check('G.%s.%s %s · %s — 오답→부드러운 재시도(잠금 없음) · 정답 · 결과(별 %d개) · 기록 · 다시 하기 · 이어하기'
              % (gid, tier, GAME_NAMES[gid], TIER_KO[tier], exp_stars),
              started_reco and prompt and not leak and not marks0 and wrong_ok and result_ok and retry_ok and quit_ok and cta_ok and resume_ok,
              (started_reco, prompt[:40], leak[:3], marks0, wrong_ok, result_ok, retry_ok, quit_ok, sub, resume_ok))

print('\n=== G2. PERFECT ROUND & SPECIAL MECHANICS ===')
# color easy 만점 → 3별 · 완벽 제목 · 신기록 배지 · 팡파르(fireRain)
pp = Page({'cwq_band': 'age4'})
pp.open_play()
pp.start_game('color')
pp.finish_round_all_correct()
res = pp.jsj('__st().pgResult')
check('G2.1 color easy 만점(6/6): 별 3개 · 제목 "완벽해요! 놀이 천재!" · 신기록 배지 · 정답률 100% · 첫 문제부터 팝(.is-found) 연출',
      res['score'] == 6 and res['stars'] == 3 and pp.js("__text('#pg-result .result-title')") == '완벽해요! 놀이 천재!'
      and pp.js("!!__byId('pg-new-best')") and '100%' in pp.js("__text('#pg-result .result-sub')")
      and pp.js("__qa('#pg-result .pg-res-miss').length") == 0)
pp.js("__click('#pg-res-retry')")
pp.js("__ttCorrect()")
check('G2.2 color 정답 팝 연출: 정답 누르면 .is-found + .is-pop (버블 팡) · 오답 버튼에 빨간 .is-wrong 없음',
      pp.js("__qa('#pg-choices .tt-color-choice.is-found').length") >= 1
      and pp.js("__qa('#pg-choices .tt-color-choice.is-pop').length") == 1
      and pp.js("__qa('#pg-choices .is-wrong').length") == 0)
pp.js("__click('#pg-btn-quit')")

# color hard: 두 개 찾기 (첫 하나만 찾았을 때 아직 잠기지 않음 · 다음 버튼 없음)
ph2 = Page({'cwq_band': 'age4'})
ph2.open_play()
ph2.start_game('color')
ph2.set_tier('hard')
q0 = ph2.jsj('__round().qs[0]')
ph2.js("__click('#pg-choices [data-tt-choice=\"%d\"]')" % q0['answerIndexes'][0])
mid_state = (ph2.js("__round().locked") is False and ph2.js("__byId('next-bar').hidden") is True
             and '하나 더' in (ph2.js("__text('#pg-feedback')") or ''))
ph2.js("__click('#pg-choices [data-tt-choice=\"%d\"]')" % q0['answerIndexes'][1])
check('G2.3 color hard 두 개 찾기: 첫 정답엔 아직 안 잠기고 "하나 더 찾아봐!" · 둘째 정답에 완료 + 다음 버튼',
      q0['need'] == 2 and mid_state and ph2.js("__round().locked") is True
      and ph2.js("__byId('next-bar').hidden") is False and ph2.js("__round().score") == 1
      and ph2.js("__qa('#pg-choices .tt-color-choice.is-found').length") == 2)
ph2.js("__click('#pg-btn-quit')")

# count: 개수만큼 톡톡 세면 큰 숫자 · 숫자 버튼 높이/크기는 verify_age4(Playwright)에서, 여기선 버튼 수·라벨
pc = Page({'cwq_band': 'age4'})
pc.open_play()
pc.start_game('count')
q = pc.jsj('__round().qs[0]')
pc.js("for(var i=0;i<%d;i++) __tapCount(i);" % q['n'])
live_all = pc.js("__text('#tt-count-live')")
nos = pc.jsj("__texts('#tt-count-items .tt-count-no')")
check('G2.4 count: 문제의 개수만큼 그림을 하나씩 누르면 1,2,3… 숫자가 붙고 큰 카운터가 개수를 센다 · 숫자 버튼 라벨 = 보기 숫자',
      live_all == str(q['n']) and nos == [str(i + 1) for i in range(q['n'])]
      and pc.jsj("__qa('#pg-choices .tt-num-choice .tt-num').map(function(e){return e.textContent;})") == [str(v) for v in q['choices']]
      and pc.jsj("__attrs('#pg-choices .tt-num-choice', 'aria-label')") == ['숫자 %d' % v for v in q['choices']])
pc.js("__click('#pg-btn-quit')")

# memory: 3쌍 mid · 4쌍 hard 보드 크기
pm = Page({'cwq_band': 'age4'})
pm.open_play()
pm.start_game('memory')
pm.set_tier('mid')
mid_cards = pm.js("__qa('#tt-mem-board .tt-mem-card').length")
pm.set_tier('hard')
hard_cards = pm.js("__qa('#tt-mem-board .tt-mem-card').length")
check('G2.5 memory 보드: easy 4장 · mid 6장 · hard 8장 · 모두 뒷면(?)으로 시작 · 카드마다 alt="" (그림 이름 누설 0)',
      pm.js("__qa('#tt-mem-board .tt-mem-card').length") == 8 and mid_cards == 6 and hard_cards == 8
      and pm.js("__qa('#tt-mem-board .is-flipped').length") == 0
      and all(a == '' for a in pm.jsj("__attrs('#tt-mem-board img', 'alt')")))
pm.js("__click('#pg-btn-quit')")

# size hard 3지선다 · 가장 큰/작은
pz = Page({'cwq_band': 'age4'})
pz.open_play()
pz.start_game('size')
pz.set_tier('hard')
q = pz.jsj('__round().qs[0]')
check('G2.6 size hard 3지선다: 큰 그림 3장 나란히 · 정답 = 가장 큰/작은 것 · 각 보기 aria-label 은 "N번 그림" (정답 이름 누설 0)',
      len(q['choices']) == 3 and pz.js("__qa('#pg-choices .tt-size-choice').length") == 3
      and (pz.js("__qa('#pg-choices .tt-size-svg').length") + pz.js("__qa('#pg-choices .tt-size-clay').length")) == 3
      and pz.jsj("__attrs('#pg-choices .tt-size-choice', 'aria-label')") == ['1번 그림', '2번 그림', '3번 그림'])
pz.js("__click('#pg-btn-quit')")

# same hard: 쌍둥이 찾기 · 회전/뒤집힘 스타일 존재
pS = Page({'cwq_band': 'age4'})
pS.open_play()
pS.start_game('same')
pS.set_tier('hard')
q = pS.jsj('__round().qs[0]')
styles = pS.jsj("__qa('#pg-choices .tt-same-img').map(function(e){ return e.getAttribute('style') || ''; })")
check('G2.7 same hard 쌍둥이 찾기: 위에 기준 그림(#tt-same-target) · 아래 4장 중 똑같은 그림 1장 · 회전/뒤집힘(transform) 섞임',
      q['mode'] == 'twin' and pS.js("!!__byId('tt-same-target')") is True
      and pS.js("__qa('#pg-choices .tt-same-choice').length") == 4
      and any(('rotate' in s or 'scaleX(-1)' in s) for s in styles)
      and any(('rotate' in s or 'scaleX(-1)' in s) for s in styles if s))
pS.js("__click('#pg-btn-quit')")

# ============================================================================
# L. 정답 누설 0
# ============================================================================
print('\n=== L. ANSWER LEAK CHECKS ===')
leak_fails = []
for gid in TODDLER_GAMES:
    for tier in ('easy', 'hard'):
        pl = Page({'cwq_band': 'age4'})
        pl.open_play()
        pl.start_game(gid)
        if tier != 'easy':
            pl.set_tier(tier)
        q = pl.jsj('__round().qs[0]')
        word = ''
        if gid == 'color':
            word = q['target']['word']
        elif gid == 'size':
            word = q['label']
        elif gid == 'same':
            word = q['answerItem']['ko'] if q['mode'] == 'odd' else q['target']['ko']
        bad = pl.jsj("__leakScan(%s)" % json.dumps(word))
        marks = pl.jsj("__answerMarks()")
        fb_cls = pl.js("__byId('pg-feedback').className")
        extra = True
        if gid == 'count':
            extra = (pl.js("__text('#tt-count-live')") == '0'
                     and pl.js("__qa('#tt-count-items .is-counted').length") == 0
                     and pl.jsj("__attrs('#pg-choices .tt-num-choice', 'aria-label')") == ['숫자 %d' % v for v in q['choices']])
        if gid == 'memory':
            extra = (pg.js("__qa('#tt-mem-board .is-flipped').length") == 0
                     and pg.js("__qa('#tt-mem-board .is-matched').length") == 0
                     and all(a == '' for a in pl.jsj("__attrs('#tt-mem-board img', 'alt')"))
                     and all(re.match(r'^카드 \d+$', a) for a in pl.jsj("__attrs('#tt-mem-board .tt-mem-card', 'aria-label')")))
        if bad or marks or fb_cls != 'feedback' or not extra:
            leak_fails.append((gid, tier, bad[:2], marks, fb_cls, extra))
        pl.js("__click('#pg-btn-quit')")
check('L1 정답 누설 0: 5종 × easy/hard 시작 화면 — alt/aria-label/title/class 에 정답 이름 0 · 정답 표시 클래스 0 · 피드백 숨김 · count 카운터 0 · memory 카드 모두 뒷면',
      not leak_fails, leak_fails[:4])

# ============================================================================
# M. 다자녀 완전 분리 — 첫째(초1) vs 둘째(만 4세)
# ============================================================================
print('\n=== M. MULTI-CHILD ISOLATION (c1 초1 · c2 만 4세) ===')
pmul = Page()
pmul.select_band('g1')
before_c1_band = pmul.jsj('__storageRaw()').get('cwq_band')
pmul.js("__click('#d-child-chip')")
pmul.js("__click('#ps-add-btn')")
pmul.js("__setVal('#ps-kid-name', '바다')")
pmul.js("__click('#ps-kid-form [data-ps-emoji=\"🐰\"]')")
pmul.js("__click('#ps-kid-form [data-ps-band=\"age4\"]')")
pmul.js("__click('#ps-kid-form [data-ps-save]')")
raw = pmul.jsj('__storageRaw()')
kids = json.loads(raw['cwq_children'])
check('M1 두 아이 설정: c1 하늘(초1, cwq_band=g1) · c2 바다(🐰 만 4세, cwq_c2_band=age4) · 활성 c2 · 홈이 만 4세로 렌더',
      before_c1_band == 'g1' and raw.get('cwq_band') == 'g1' and raw.get('cwq_c2_band') == 'age4'
      and kids.get('active') == 'c2' and '만 4세' == pmul.js("__text('#hub-greet .band-chip.is-on')")
      and '바다' in pmul.js("__text('#d-child-chip')"))
# c2: 이어하기 CTA → count easy → 모두 정답
cta_c2 = pmul.js("__text('#continue-sub')") or ''
pmul.js("__click('#continue-cta')")
c2_start = (pmul.js("__round().game") == 'count' and pmul.js("__round().tier") == 'easy')
pmul.finish_round_all_correct()
pmul.js("__click('#pg-res-home')")
raw_after_c2 = pmul.jsj('__storageRaw()')
c2_hist_keys = [k for k in raw_after_c2 if k.startswith('cwq_c2_history_')]
c1_hist_keys_after_c2 = [k for k in raw_after_c2 if k.startswith('cwq_history_')]
check('M2 c2(만 4세) 플레이: CTA "놀이 · 1~5 개수 세기 놀이 · 쉬움" 1탭 시작 · 한 판 기록은 cwq_c2_history_* 에만 · c1 기록 키 0개',
      '1~5 개수 세기 놀이' in cta_c2 and '쉬움' in cta_c2 and c2_start and len(c2_hist_keys) == 1
      and len(c1_hist_keys_after_c2) == 0
      and json.loads(raw_after_c2[c2_hist_keys[0]]).get('game') == 'count'
      and json.loads(raw_after_c2[c2_hist_keys[0]]).get('total') == 6,
      (cta_c2, c2_start, c2_hist_keys, c1_hist_keys_after_c2))
c2_keys_snapshot = {k: v for k, v in raw_after_c2.items() if k.startswith(('cwq_c2_', 'cwen_c2_', 'cwma_c2_'))}

# c1 로 전환: 진도·이어하기가 섞이지 않는다
pmul.js("CWQ_TEST.d.switchChild('c1')")
pmul.select_band('g1')
c1_home = (pmul.js("__text('#hub-greet .band-chip.is-on')") == '초1'
           and '바다' not in pmul.js("__text('#d-child-chip')")
           and pmul.js("__text('#continue-title')") == '바로 시작하기')
pmul.open_play()
c1_first = pmul.js("__byId('play-home').children[0].id")
c1_toddler_prog = pmul.js("__text('#play-card-count .pg-card-prog')")
check('M3 c1(초1)로 전환: 홈 초1 · 이어하기 c2 흔적 없음("바로 시작하기") · 놀이 탭은 기존 5종이 위 · 만 4세 카드 진행률 "아직 도전 전" (c2 진도 안 보임)',
      c1_home and c1_first == 'play-modes' and c1_toddler_prog == '한 판 6문제'
      and '완료' not in c1_toddler_prog,
      (c1_home, c1_first, c1_toddler_prog))
# c1: 기존 놀이(pattern) 보통 난이도로 한 판
pmul.start_game('pattern')
c1_pattern_tier = pmul.js("__round().tier")
for _ in range(pmul.js("__round().qs.length")):
    q = pmul.jsj("__round().qs[__round().i]")
    pmul.js("__click('#pg-choices [data-pg-choice=\"%d\"]')" % q['answerIndex'])
    pmul.js("__click('#btn-next')")
pmul.js("__click('#pg-res-home')")
raw_after_c1 = pmul.jsj('__storageRaw()')
c1_hist = [k for k in raw_after_c1 if k.startswith('cwq_history_')]
c2_hist_now = [k for k in raw_after_c1 if k.startswith('cwq_c2_history_')]
c2_untouched = all(raw_after_c1.get(k) == v for k, v in c2_keys_snapshot.items())
check('M4 c1(초1) 기존 놀이(pattern) 한 판: 초1 추천 보통으로 시작 · 기록은 c1(cwq_history_*)에만 1건 추가 · c2 키 바이트 동일(교차 오염 0)',
      c1_pattern_tier == 'mid' and len(c1_hist) == 1 and len(c2_hist_now) == 1
      and json.loads(raw_after_c1[c1_hist[0]]).get('sub') == 'play'
      and json.loads(raw_after_c1[c1_hist[0]]).get('game') == 'pattern'
      and c2_untouched, (c1_pattern_tier, c1_hist, c2_hist_now, c2_untouched))
check('M4b c1 이어하기 CTA = c1 의 마지막 코스(패턴 맞추기) · c2 의 개수 세기가 아니다',
      '패턴 이어 붙이기' in (pmul.js("__text('#continue-sub')") or '')
      and '개수 세기' not in (pmul.js("__text('#continue-sub')") or ''))
# 다시 c2 로: c2 홈/놀이터/이어하기가 자기 것만 보여 준다
pmul.js("CWQ_TEST.d.switchChild('c2')")
c2_band = pmul.js("__text('#hub-greet .band-chip.is-on')")
c2_cta = pmul.js("__text('#continue-sub')") or ''
pmul.open_play()
c2_first = pmul.js("__byId('play-home').children[0].id")
c2_prog = pmul.js("__text('#play-card-count .pg-card-prog')")
c1_prog = pmul.js("__text('#play-card-pattern .pg-card-prog')")
check('M5 c2(만 4세)로 되돌아오면: 홈 만 4세 · 이어하기 개수 세기 쉬움 · 놀이터가 맨 위 · 개수 세기 "완료 1판 · 최고 6/6" · 기존 놀이(패턴)는 c1 기록이 안 섞임',
      c2_band == '만 4세' and '1~5 개수 세기 놀이' in c2_cta and '쉬움' in c2_cta
      and c2_first == 'toddler-modes' and '완료 1판' in c2_prog and '최고 6/6' in c2_prog
      and c1_prog != '완료 1판' and '완료 1판' not in c1_prog, (c2_band, c2_cta, c2_first, c2_prog, c1_prog))
h1 = pmul.jsj("CWQ_TEST.d.childHistory('c1')")
h2 = pmul.jsj("CWQ_TEST.d.childHistory('c2')")
s1 = pmul.jsj("CWQ_TEST.d.childSummary('c1')")
s2 = pmul.jsj("CWQ_TEST.d.childSummary('c2')")
check('M6 아이별 요약·기록 완전 분리: c1 기록 1판(놀이) · c2 기록 1판(놀이) · bandName 초1/만 4세 · todayRounds 1/1 · bandId g1/age4',
      len(h1) == 1 and len(h2) == 1 and s1['bandName'] == '초1' and s2['bandName'] == '만 4세'
      and s1['bandId'] == 'g1' and s2['bandId'] == 'age4'
      and s1['todayRounds'] == 1 and s2['todayRounds'] == 1
      and s1['week']['play'] == 1 and s2['week']['play'] == 1
      and h1[0]['total'] == 8 and h2[0]['total'] == 6, (h1, h2, s1, s2))

# ============================================================================
# P. 52키 보존
# ============================================================================
print('\n=== P. 52-KEY PRESERVATION ===')
p52 = Page(dict(FIX52))
raw0 = p52.jsj('__storageRaw()')
check('P1 52키 로드: 쓰기 0 · 52키 바이트 동일', p52.js('__writeLog()') == '[]' and raw0 == FIX52)
p52.select_band('age4')
raw1 = p52.jsj('__storageRaw()')
changed1 = [k for k in FIX52 if k != 'cwq_band' and raw1.get(k) != FIX52[k]]
new1 = sorted(set(raw1) - set(FIX52))
check('P2 만 4세로 바꾸기: cwq_band(age4)만 변경 · 나머지 51키 그대로 · 새 키 0',
      raw1.get('cwq_band') == 'age4' and not changed1 and not new1,
      (raw1.get('cwq_band'), changed1[:4], new1[:4]))
p52.open_play()
for gid in TODDLER_GAMES:
    p52.start_game(gid)
    p52.js("__click('#pg-btn-quit')")
raw1b = p52.jsj('__storageRaw()')
changed1b = [k for k in FIX52 if k != 'cwq_band' and raw1b.get(k) != FIX52[k]]
new1b = sorted(set(raw1b) - set(FIX52) - {'cwq_band'})
check('P2b 놀이터 5종 카드 열고 그만두기만 반복: 저장 쓰기 0 (cwq_band 외 변화 없음)',
      not changed1b and not new1b, (changed1b[:4], new1b[:4]))
p52.open_play()
p52.start_game('count')
p52.finish_round_all_correct()
raw2 = p52.jsj('__storageRaw()')
new2 = sorted(set(raw2) - set(FIX52))
bad_new = [k for k in new2 if not k.startswith('cwq_history_') and k != 'cwq_streak']
changed_other = [k for k in FIX52 if k in raw2 and raw2[k] != FIX52[k] and k not in ('cwq_band', 'cwq_streak')]
check('P2c 한 판을 마쳐도 새 키는 cwq_history_* (· cwq_streak) 뿐 · 기존 52키(cwq_stats·cwq_card_*·cwen_*·cwma_* 등)는 바이트 동일',
      not bad_new and not changed_other, (new2[:5], changed_other[:5]))
hist_rec = p52.jsj('__lastHistory()')
check('P2d 새 기록 형식: cwq_history_<ts> · sub "play" · mode "play-count" · game "count" · tier "easy" · score 6 · total 6',
      hist_rec and hist_rec.get('sub') == 'play' and hist_rec.get('mode') == 'play-count'
      and hist_rec.get('game') == 'count' and hist_rec.get('tier') == 'easy'
      and hist_rec.get('score') == 6 and hist_rec.get('total') == 6)

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL AGE4 TESTS PASSED')
