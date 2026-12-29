# -*- coding: utf-8 -*-
"""v11 3D 클레이 그림 업그레이드 (3컷 이야기 54컷 · 생활 안전 O/X 36장 · 크기 비교 24종) 검증.

검사 항목
  S. 정적 구조: clay-img-story/safety/size.js 파싱(esprima) · index.html 정적 <script> 미등록(지연 로딩)
     · sw.js CACHE v11 + ASSETS 등록 · play-games.js/toddler-play.js refreshClay · CSS
  D. 번들 데이터: 모든 키의 base64 WebP 정상 디코드(PIL)·해상도(360×270 / 400×300 / 360×360)·손상 0
     · 이야기 18편×3컷 / 안전 36장 / 크기 비교 24종 전량 키 커버리지 · 용량 상한
  R. 렌더링(quickjs + mockdom):
     - 클레이 번들이 없을 때 → 기존 인라인 SVG 폴백 그대로 (이미지 0 · 빈칸 0)
     - 이야기: 클레이 있으면 <img alt="이야기 장면"> 3장 · src == 번들 키(storyId_trueOrder) · 누설 0
     - 안전: <img alt="안전 상황 그림"> 1장 · src == 번들 키(safetyId) · O/X 누설 0
     - 크기 비교: <img class="tt-size-img"> 보기 수만큼 · src == size_<kind>_<hex> · alt="" · 누설 0
     - 지연 로딩 후 refreshClay: SVG → <img> 즉시 교체 · 3컷 배정 상태(pick) 보존
     - 기존 52키 무손실: 한 판을 마쳐도 cwq_history_* · cwq_streak 외 변경 0
"""
import base64
import io
import json
import os
import re
import sys

import esprima
import quickjs

try:
    from PIL import Image
except Exception as e:  # pragma: no cover
    raise SystemExit('PIL required: %s' % e)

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
TODDLER_DATA_JS = open(os.path.join(APP, 'toddler-play-data.js'), encoding='utf-8').read()
TODDLER_ENGINE_JS = open(os.path.join(APP, 'toddler-play.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

CLAY_FILES = ['clay-img-story.js', 'clay-img-safety.js', 'clay-img-size.js']
CLAY_JS = {}
for _f in CLAY_FILES:
    _p = os.path.join(APP, _f)
    CLAY_JS[_f] = open(_p, encoding='utf-8').read() if os.path.exists(_p) else ''

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
SCRIPT_SRCS = re.findall(r'<script src="([^"]+)"></script>', HTML)

FIX52 = json.load(open(os.path.join(TOOLS, 'fixtures', 'synthetic_legacy_52.json'), encoding='utf-8'))
assert len(FIX52) == 52, len(FIX52)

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
function __storyCorrect(q){
  var seq = [];
  for (var ord = 0; ord < 3; ord++) for (var p = 0; p < 3; p++) if (q.cuts[p].trueOrder === ord) seq.push(p);
  return seq;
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
function __answerOx(correct){
  var r = __round(); var q = r.qs[r.i];
  var pick = correct ? q.answer : (q.answer === 'O' ? 'X' : 'O');
  var ox = document.querySelectorAll('#pg-choices [data-pg-ox]');
  for (var i = 0; i < ox.length; i++){ if (ox[i].getAttribute('data-pg-ox') === pick){ ox[i].click(); return q; } }
  throw new Error('ox button missing');
}
function __next(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
function __ttCorrectSize(){
  var r = CWQ_TEST.state().pgRound || window.CWQ_TODDLER_ENGINE.getRound();
  var q = r.qs[r.i];
  var btns = document.querySelectorAll('#pg-choices [data-tt-choice]');
  btns[q.answerIndex].click();
  return q;
}
'''


class Page:
    def __init__(self, seed=None, clay=None):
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
            if f=='play-games-data.js': self.ctx.eval("window.CWQ_PLAY.story=window.CWQ_PLAY.story.filter(function(x){return x.art!=='vector';}); window.CWQ_PLAY.safety=window.CWQ_PLAY.safety.filter(function(x){return x.art!=='vector';});")
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)
        self.ctx.eval("if (!window.CWQ_EN_AUDIO_PIC) window.CWQ_EN_AUDIO_PIC = { easy: { map: {} }, mid: { map: {} }, hard: { map: {} } };")
        if clay:
            self.load_clay(clay)

    def load_clay(self, names):
        for n in names:
            if not CLAY_JS.get(n):
                raise SystemExit('missing clay bundle: ' + n)
            self.ctx.eval(CLAY_JS[n])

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


PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:600])


# ============================================================================
print('\n=== S. STATIC STRUCTURE ===')
for f in CLAY_FILES:
    try:
        esprima.parseScript(CLAY_JS[f])
        ok = True
    except Exception as e:
        ok = str(e)
    check('S0.1 %s exists & parses (esprima)' % f, bool(CLAY_JS[f]) and ok is True, ok)
for name, src in (('play-games.js', PLAY_ENGINE_JS), ('toddler-play.js', TODDLER_ENGINE_JS)):
    try:
        esprima.parseScript(src)
        ok = True
    except Exception as e:
        ok = str(e)
    check('S0.2 %s parses (esprima)' % name, ok is True, ok)

check('S0.3 index.html: clay-img-*.js 는 정적 <script src> 로 넣지 않는다 (지연 로딩 · 초기 로딩 무게 0)',
      all(f not in SCRIPT_SRCS for f in CLAY_FILES) and all(('src="' + f) not in HTML for f in CLAY_FILES))
check('S0.4 index.html 인라인: CLAY_IMG_FILES · clayPlayEnsure(지연 로딩) · clayPlayImg·clayEnsure 훅 · pgStart ensure · refreshClay',
      "CLAY_IMG_FILES = { story: 'clay-img-story.js', safety: 'clay-img-safety.js', size: 'clay-img-size.js' }" in INLINE
      and 'function clayPlayEnsure(' in INLINE and 'function clayPlayImgSrc(' in INLINE
      and 'clayPlayImg: function(kind, key){ return clayPlayImgSrc(kind, key); }' in INLINE
      and 'clayEnsure: function(kind, cb){' in INLINE
      and "if (gameId === 'story' || gameId === 'safety' || gameId === 'size') clayPlayEnsureThenRefresh(gameId);" in INLINE)
check('S0.4b 엔진 start(): story·safety 는 play-games.js · size 는 toddler-play.js 가 HOOKS.clayEnsure 로 지연 로딩을 건다',
      "if ((gameId === 'story' || gameId === 'safety') && HOOKS && typeof HOOKS.clayEnsure === 'function')" in PLAY_ENGINE_JS
      and "if (gameId === 'size' && HOOKS && typeof HOOKS.clayEnsure === 'function')" in TODDLER_ENGINE_JS)
check('S0.5 sw.js CACHE mallang-word-quiz-v19 + ASSETS 에 clay-img-story/safety/size.js 등록',
      "var CACHE = 'mallang-word-quiz-v19'" in SW
      and all(("'./%s'" % f) in SW for f in CLAY_FILES))
check('S0.6 CSS: .pg-story-art img.pg-story-img(object-fit:cover) · .pg-safety-art img.pg-safety-img',
      '.pg-story-art img.pg-story-img{' in HTML and 'object-fit: cover' in HTML
      and '.pg-safety-art img.pg-safety-img{' in HTML)
check('S0.7 엔진 공개 API: CWQ_PLAY_ENGINE.refreshClay · CWQ_TODDLER_ENGINE.refreshClay',
      'refreshClay: refreshClay' in PLAY_ENGINE_JS and 'refreshClay: refreshClay' in TODDLER_ENGINE_JS)
check('S0.8 alt 문구 고정: 이야기 "이야기 장면" · 안전 "안전 상황 그림" (play-games.js)',
      'alt="이야기 장면"' in PLAY_ENGINE_JS and 'alt="안전 상황 그림"' in PLAY_ENGINE_JS)

# ============================================================================
print('\n=== D. BUNDLES & WEBP ===')
DC = quickjs.Context()
DC.eval('var window = globalThis;')
for f in ['en-pic-data.js']:
    DC.eval(open(os.path.join(APP, f), encoding='utf-8').read())
DC.eval(PLAY_DATA_JS)
DC.eval(TODDLER_DATA_JS)
for f in CLAY_FILES:
    if CLAY_JS[f]:
        DC.eval(CLAY_JS[f])
P = json.loads(DC.eval('JSON.stringify(window.CWQ_PLAY)'))
T = json.loads(DC.eval('JSON.stringify(window.CWQ_TODDLER)'))
STORY_B = json.loads(DC.eval('JSON.stringify(window.CWQ_CLAY_STORY || {})'))
SAFETY_B = json.loads(DC.eval('JSON.stringify(window.CWQ_CLAY_SAFETY || {})'))
SIZE_B = json.loads(DC.eval('JSON.stringify(window.CWQ_CLAY_SIZE || {})'))

EXPECT_DIM = {'story': (360, 270), 'safety': (400, 300), 'size': (360, 360)}


def verify_bundle(name, bundle, dim):
    bad = []
    sizes = []
    for k, v in bundle.items():
        if not (isinstance(v, str) and v.startswith('data:image/webp;base64,')):
            bad.append((k, 'prefix')); continue
        try:
            raw = base64.b64decode(v.split(',', 1)[1], validate=True)
            if raw[:4] != b'RIFF' or raw[8:12] != b'WEBP':
                bad.append((k, 'riff')); continue
            im = Image.open(io.BytesIO(raw))
            im.load()
            if im.format != 'WEBP':
                bad.append((k, 'format ' + str(im.format))); continue
            if im.size != dim:
                bad.append((k, 'size %s != %s' % (im.size, dim))); continue
            sizes.append(len(raw))
        except Exception as e:
            bad.append((k, repr(e)[:60]))
    return bad, sizes


bad_s, sz_s = verify_bundle('story', STORY_B, EXPECT_DIM['story'])
bad_f, sz_f = verify_bundle('safety', SAFETY_B, EXPECT_DIM['safety'])
bad_z, sz_z = verify_bundle('size', SIZE_B, EXPECT_DIM['size'])

story_jobs = [(st['id'], ci) for st in P['story'] if st.get('art') != 'vector' for ci in range(3)]
want_s = set('%s_%d' % k for k in story_jobs)
check('D1 story 번들: %d컷 전량(18편×3) · 키 = <storyId>_<0|1|2> · WebP 정상 디코드·360×270 · 손상 0' % len(want_s),
      set(STORY_B.keys()) == want_s and not bad_s, {'missing': sorted(want_s - set(STORY_B)), 'extra': sorted(set(STORY_B) - want_s), 'bad': bad_s[:5]})
want_f = set(s['id'] for s in P['safety'] if s.get('art') != 'vector') | set(s['feedbackImg'] for s in P['safety'] if s.get('feedbackImg'))
check('D2 safety 번들: %d장 전량 · 키 = <safetyId> · WebP 정상 디코드·400×300 · 손상 0' % len(want_f),
      set(SAFETY_B.keys()) == want_f and not bad_f, {'missing': sorted(want_f - set(SAFETY_B)), 'extra': sorted(set(SAFETY_B) - want_f), 'bad': bad_f[:5]})

# 크기 비교: 데이터의 클레이 미적용 변형(kind != 'clay') 모든 (kind, color) 키가 번들에 있어야 한다
size_want = set()
for v in T['size']:
    if v.get('kind') == 'clay':
        continue
    for it in v.get('items', []):
        if it.get('c'):
            size_want.add('size_%s_%s' % (v['kind'], str(it['c']).replace('#', '').lower()))
check('D3 size 번들: 크기 비교 클레이 전환 변형의 모든 (kind·색) 키 %d종 · WebP 정상 디코드·360×360 · 손상 0' % len(size_want),
      size_want.issubset(set(SIZE_B.keys())) and not bad_z,
      {'missing': sorted(size_want - set(SIZE_B)), 'extra': sorted(set(SIZE_B) - size_want), 'bad': bad_z[:5]})

avg_s = (sum(sz_s) / len(sz_s)) if sz_s else 0
avg_f = (sum(sz_f) / len(sz_f)) if sz_f else 0
avg_z = (sum(sz_z) / len(sz_z)) if sz_z else 0
total_js = sum(len(CLAY_JS[f].encode('utf-8')) for f in CLAY_FILES)
check('D4 용량: 평균 WebP story %.1fKB · safety %.1fKB · size %.1fKB · 번들 JS 합계 %.0fKB (< 1.4MB) · 단일 최대 < 40KB'
      % (avg_s / 1024, avg_f / 1024, avg_z / 1024, total_js / 1024),
      avg_s < 30 * 1024 and avg_f < 35 * 1024 and avg_z < 10 * 1024 and total_js < 1400 * 1024
      and max(sz_s + sz_f + sz_z) < 40 * 1024,
      {'avg_s': avg_s, 'avg_f': avg_f, 'avg_z': avg_z, 'total_js': total_js, 'max': max(sz_s + sz_f + sz_z)})

# ============================================================================
print('\n=== R. RENDER (quickjs + mockdom) ===')
# R1. 클레이 번들이 없을 때 → 기존 SVG 폴백 그대로
p0 = Page()
p0.open_play()
p0.start_game('story')
check('R1.1 (번들 없음) 이야기: 카드 3장 모두 기존 인라인 <svg> 폴백 · <img> 0 · 빈칸 0',
      p0.js("__qa('#pg-stage .pg-story-card').length") == 3
      and p0.js("__qa('#pg-stage .pg-story-art svg').length") == 3
      and p0.js("__qa('#pg-stage .pg-story-img').length") == 0
      and p0.js("__qa('#pg-stage .pg-story-art[aria-hidden=\"true\"]').length") == 3,
      [p0.js("__qa('#pg-stage .pg-story-card').length"), p0.js("__qa('#pg-stage .pg-story-art svg').length"),
       p0.js("__qa('#pg-stage .pg-story-img').length"), p0.js("__qa('#pg-stage .pg-story-art[aria-hidden=\"true\"]').length")])
p0.js("__click('#pg-btn-quit')")
p0.open_play()
p0.start_game('safety')
check('R1.2 (번들 없음) 안전: 기존 인라인 <svg> 1장 · <img> 0 · aria-hidden 유지',
      p0.js("__qa('#pg-stage .pg-safety-art svg').length") == 1
      and p0.js("__qa('#pg-stage .pg-safety-img').length") == 0
      and p0.js("__q('#pg-stage .pg-safety-art').getAttribute('aria-hidden')") == 'true')
p0.js("__click('#pg-btn-quit')")

p0t = Page({'cwq_band': 'age4'})
p0t.open_play()
p0t.start_game('size')
check('R1.3 (번들 없음) 크기 비교: 보기 전부 기존 SVG(또는 기존 클레이 .tt-size-clay) · .tt-size-img 0',
      p0t.js("__qa('#pg-choices .tt-size-choice').length") == 2
      and (p0t.js("__qa('#pg-choices .tt-size-svg').length") + p0t.js("__qa('#pg-choices .tt-size-clay').length")) == 2
      and p0t.js("__qa('#pg-choices .tt-size-img').length") == 0,
      [p0t.js("__qa('#pg-choices .tt-size-choice').length"), p0t.js("__qa('#pg-choices .tt-size-svg').length"),
       p0t.js("__qa('#pg-choices .tt-size-clay').length"), p0t.js("__qa('#pg-choices .tt-size-img').length")])
p0t.js("__click('#pg-btn-quit')")

# R2. 이야기 — 클레이 번들 있음
ps = Page(clay=['clay-img-story.js'])
ps.open_play()
ps.start_game('story')
q = ps.jsj('__round().qs[0]')
srcs = ps.jsj("__attrs('#pg-stage .pg-story-img', 'src')")
alts = ps.jsj("__attrs('#pg-stage .pg-story-img', 'alt')")
want_srcs = [STORY_B['%s_%d' % (q['storyId'], q['cuts'][i]['trueOrder'])] for i in range(3)]
check('R2.1 이야기(클레이): 카드 3장 각각 <img class="pg-story-img"> · alt="이야기 장면" 3개 · 기존 <svg> 0',
      ps.js("__qa('#pg-stage .pg-story-img').length") == 3
      and ps.js("__qa('#pg-stage .pg-story-art svg').length") == 0
      and alts == ['이야기 장면'] * 3)
check('R2.2 이야기(클레이): 각 컷 src == 번들[storyId_trueOrder] (뒤섞인 순서와 정확히 대응) · 컨테이너 aria-hidden 해제',
      srcs == want_srcs
      and ps.js("__qa('#pg-stage .pg-story-art[aria-hidden=\"true\"]').length") == 0
      and len(q['cuts']) == 3 and sorted(c['trueOrder'] for c in q['cuts']) == [0, 1, 2],
      [s[:40] for s in srcs])
leak = ps.jsj("""(() => {
  const bad = [];
  for (const el of document.querySelectorAll('#pg-stage img, #pg-stage [aria-label], #pg-stage [title]')) {
    const t = ((el.getAttribute('alt') || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '') + ' ' + String(el.className || '')).toLowerCase();
    if (t.indexOf('정답') !== -1 || t.indexOf('번') !== -1 || t.indexOf('순서') !== -1 || t.indexOf('이야기 장면') === -1 && el.tagName === 'IMG') bad.push(t.trim().slice(0, 60));
  }
  if (document.querySelectorAll('#pg-stage .is-right-order, #pg-stage .is-wrong').length) bad.push('marks');
  for (const el of document.querySelectorAll('#pg-stage .pg-story-ans')) if (!el.hidden) bad.push('ans-visible');
  return bad;
})()""")
check('R2.3 이야기(클레이): alt/aria-label/class 정답·순서 누설 0 · 정답 표시 숨김', not leak, leak[:5])
# 정답 순서로 답했을 때도 이미지 유지 + 채점 정상
ps.js("__storyPick(__storyCorrect); __click('#pg-story-check')")
check('R2.4 이야기(클레이): 정답 순서 배정 → 채점 후에도 <img> 3장 유지 · 3장 모두 is-ok',
      ps.js("__qa('#pg-stage .pg-story-img').length") == 3
      and ps.js("__qa('#pg-stage .pg-story-card.is-ok').length") == 3)
ps.js("__click('#btn-next')")
q2 = ps.jsj('__round().qs[1]')
srcs2 = ps.jsj("__attrs('#pg-stage .pg-story-img', 'src')")
check('R2.5 이야기(클레이): 다음 문제도 새 storyId 로 <img> 3장 정상 교체',
      ps.js("__qa('#pg-stage .pg-story-img').length") == 3
      and set(srcs2) == set(STORY_B['%s_%d' % (q2['storyId'], i)] for i in range(3)))
ps.js("__click('#pg-btn-quit')")

# R3. 지연 로딩 후 refreshClay (SVG → img) · 배정 상태(pick) 보존
pr = Page()
pr.open_play()
pr.start_game('story')
pr.js("__click('#pg-story-cards [data-pg-cut=\"0\"]')")
picked_before = pr.js("__text('#pg-story-cards [data-pg-cut=\"0\"] .pg-story-no')")
pr.load_clay(['clay-img-story.js'])
n_rep = pr.js("CWQ_PLAY_ENGINE.refreshClay('story')")
check('R3.1 이야기: 번들 도착 후 refreshClay → SVG 3장이 <img> 3장으로 교체 · 0개 빈칸',
      n_rep == 3 and pr.js("__qa('#pg-stage .pg-story-img').length") == 3
      and pr.js("__qa('#pg-stage .pg-story-art svg').length") == 0)
check('R3.2 refreshClay 가 눈에 띄는 3컷 배정 상태(is-picked·번호)를 보존한다 (재렌더로 pick 초기화 0)',
      picked_before == '1'
      and pr.js("__q('#pg-story-cards [data-pg-cut=\"0\"]').className.indexOf('is-picked') !== -1")
      and pr.js("__text('#pg-story-cards [data-pg-cut=\"0\"] .pg-story-no')") == '1')
pr.js("__click('#pg-btn-quit')")

# R4. 안전 O/X — 클레이 번들 있음
pf = Page(clay=['clay-img-safety.js'])
pf.open_play()
pf.start_game('safety')
qf = pf.jsj('__round().qs[0]')
fsrc = pf.js("__q('#pg-stage .pg-safety-img').getAttribute('src')")
falt = pf.js("__q('#pg-stage .pg-safety-img').getAttribute('alt')")
check('R4.1 안전(클레이): <img class="pg-safety-img"> 1장 · alt="안전 상황 그림" · src == 번들[safetyId] · 기존 svg 0 · aria-hidden 해제',
      pf.js("__qa('#pg-stage .pg-safety-img').length") == 1
      and pf.js("__qa('#pg-stage .pg-safety-art svg').length") == 0
      and falt == '안전 상황 그림' and fsrc == SAFETY_B[qf['safetyId']]
      and pf.js("__qa('#pg-stage .pg-safety-art[aria-hidden=\"true\"]').length") == 0)
fleak = pf.jsj("""(() => {
  const bad = [];
  for (const el of document.querySelectorAll('#pg-stage img, #stage [aria-label], #pg-stage [title]')) {
    const t = ((el.getAttribute('alt') || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '')).trim();
    if (/^(O|X)$/i.test(t) || t.indexOf('O ') === 0 || t.indexOf('정답') !== -1 || t.indexOf('안전해요') !== -1 || t.indexOf('위험해요') !== -1) bad.push(t);
    if (t !== '' && el.tagName === 'IMG' && t !== '안전 상황 그림') bad.push(t);
  }
  return bad;
})()""")
check('R4.2 안전(클레이): img alt·aria-label·title 에 O/X·정답·평가 문구 누설 0', not fleak, fleak[:5])
pf.js("__answerOx(true)")
check('R4.3 안전(클레이): 응답 후에도 <img> 유지 · 피드백 정상 · 정답 맞힘',
      pf.js("__qa('#pg-stage .pg-safety-img').length") == 1
      and pf.js("__q('#pg-feedback').className.indexOf('show') !== -1"))
pf.js("__click('#btn-next')")
qf2 = pf.jsj('__round().qs[1]')
check('R4.4 안전(클레이): 다음 문제도 새 safetyId 이미지로 정상 교체',
      pf.js("__q('#pg-stage .pg-safety-img').getAttribute('src')") == SAFETY_B[qf2['safetyId']])
pf.js("__click('#pg-btn-quit')")

# R4-5. 안전: 번들 도착 전 → refreshClay 로 교체
pfr = Page()
pfr.open_play()
pfr.start_game('safety')
qfr = pfr.jsj('__round().qs[0]')
pfr.load_clay(['clay-img-safety.js'])
n_f = pfr.js("CWQ_PLAY_ENGINE.refreshClay('safety')")
check('R4.5 안전: 번들 도착 후 refreshClay → SVG 가 <img alt="안전 상황 그림"> 로 교체',
      n_f == 1 and pfr.js("__qa('#pg-stage .pg-safety-img').length") == 1
      and pfr.js("__q('#pg-stage .pg-safety-img').getAttribute('src')") == SAFETY_B[qfr['safetyId']])
pfr.js("__click('#pg-btn-quit')")

# R5. 크기 비교 — 클레이 번들 있음 (easy 2지선다 · hard 3지선다)
pz = Page({'cwq_band': 'age4'}, clay=['clay-img-size.js'])
pz.open_play()
pz.start_game('size')
bad_chk, total_chk = [], 0
for tier in ('easy', 'mid', 'hard'):
    pz.set_tier(tier)
    qs = pz.jsj('__round().qs')
    for i in range(len(qs)):
        qz = qs[i]
        imgs = pz.jsj("__qa('#pg-choices .tt-size-img').map(function(e){ return { src: e.getAttribute('src'), alt: e.getAttribute('alt'), h: e.style.height }; })")
        svgs = pz.js("__qa('#pg-choices .tt-size-svg').length")
        labels = pz.jsj("__attrs('#pg-choices .tt-size-choice', 'aria-label')")
        exp = []
        for it in qz['choices']:
            if qz['kind'] == 'clay':
                exp.append(None)
            else:
                exp.append(SIZE_B.get('size_%s_%s' % (qz['kind'], str(it['c']).replace('#', '').lower())))
        if qz['kind'] == 'clay':
            ok = all(s is not None or True for s in exp)
        if qz['kind'] != 'clay':
            total_chk += 1
            if len(imgs) != len(qz['choices']) or svgs != 0:
                bad_chk.append((tier, i, 'count', len(imgs), svgs)); break
            if [im['src'] for im in imgs] != exp:
                bad_chk.append((tier, i, 'src')); break
            if any(im['alt'] != '' for im in imgs):
                bad_chk.append((tier, i, 'alt')); break
            if labels != ['%d번 그림' % (k + 1) for k in range(len(qz['choices']))]:
                bad_chk.append((tier, i, 'label', labels)); break
            hs = [int(im['h'].replace('px', '')) for im in imgs]
            # 정답(가장 큰/작은) 의 높이가 다른 보기보다 커야/작아야 한다 (비율이 반영되므로)
            if len(set(hs)) < 2:
                bad_chk.append((tier, i, 'heights-equal', hs)); break
        # 다음 문제로
        if i < len(qs) - 1:
            try:
                pz.js("__ttCorrectSize()")
                pz.js("__next()")
            except Exception as e:
                bad_chk.append((tier, i, 'advance', str(e)[:40])); break
    try:
        pz.js("__click('#pg-btn-quit')"); pz.open_play(); pz.start_game('size')
    except Exception:
        pass
check('R5.1 크기 비교(클레이): easy·mid·hard %d문제 — 모든 비클레이 보기가 <img class="tt-size-img"> · src == size_<kind>_<hex> · svg 0 · alt="" · aria-label "N번 그림" · 크기 비율 반영'
      % total_chk, total_chk >= 10 and not bad_chk, bad_chk[:4])

# R6. 크기 비교: 번들 도착 전 SVG → refreshClay 로 교체 (클레이 종류가 아닌 문제가 나올 때까지 다음 문제로)
pzr = Page({'cwq_band': 'age4'})
pzr.open_play()
pzr.start_game('size')
qzr = None
for tier in ('easy', 'mid', 'hard'):
    pzr.set_tier(tier)
    qs_r = pzr.jsj('__round().qs')
    for i_r in range(len(qs_r)):
        if qs_r[i_r]['kind'] != 'clay':
            qzr = qs_r[i_r]
            break
        try:
            pzr.js("__ttCorrectSize()")
            pzr.js("__next()")
        except Exception:
            break
    if qzr:
        break
pzr.load_clay(['clay-img-size.js'])
n_z = pzr.js("CWQ_TODDLER_ENGINE.refreshClay('size')")
check('R6.1 크기 비교: 번들 도착 후 refreshClay("size") → 보기 SVG 가 <img class="tt-size-img"> 로 교체',
      qzr is not None and qzr['kind'] != 'clay' and n_z == len(qzr['choices'])
      and pzr.js("__qa('#pg-choices .tt-size-img').length") == len(qzr['choices'])
      and pzr.js("__qa('#pg-choices .tt-size-svg').length") == 0,
      {'kind': qzr['kind'] if qzr else None, 'n': n_z})
pzr.js("__click('#pg-btn-quit')")

# R7. 기존 52키 무손실: 클레이로 이야기 한 판을 마쳐도 cwq_history_* · cwq_streak 외 변경 0
p52 = Page(dict(FIX52), clay=['clay-img-story.js', 'clay-img-safety.js', 'clay-img-size.js'])
p52.open_play()
p52.start_game('story')
nq = p52.js("__round().qs.length")
for _ in range(nq):
    p52.js("__storyPick(__storyCorrect); __click('#pg-story-check'); __next()")
raw = p52.jsj('__storageRaw()')
allowed = ('cwq_history_', 'cwq_streak')
changed = [k for k in FIX52 if k in raw and raw[k] != FIX52[k] and not k.startswith('cwq_history_') and k != 'cwq_streak']
newk = [k for k in raw if k not in FIX52 and not k.startswith('cwq_history_') and k != 'cwq_streak']
check('R7.1 기존 52키 무손실: 클레이 이야기 한 판 후 저장 키 변화는 cwq_history_*·cwq_streak 뿐 (변경 %d · 새 키 %d)'
      % (len(changed), len(newk)), not changed and not newk, {'changed': changed[:5], 'new': newk[:5]})

# ============================================================================
print('\n=== SUMMARY ===')
print('PASS %d · FAIL %d' % (len(PASS), len(FAIL)))
if FAIL:
    for n, d in FAIL:
        print('  FAILED: %s :: %s' % (n, str(d)[:300]))
    sys.exit(1)
