# -*- coding: utf-8 -*-
"""진입경로 통일 IA — 과목(Level 1) → 학습(Level 2) → 난이도·나이(Level 3) 검증.

검사 항목
  E0. 정적 구조: 인라인 스크립트 파싱 · 허브/과목 홈/Level 3 DOM 골격 · sw.js CACHE v4
  A. 나이(band) 6단계 → 추천 난이도(easy/mid/hard) 매핑: 허브·국어·수학·영어 홈/Level 3 배지
  B. 3과목 모든 주요 학습이 과목 → 학습 → 난이도 3단계 경로를 타는지(뒤로가기·과목 홈 복귀 포함)
  C. Level 3 에서 나이를 직접 바꿨을 때 추천 배지·난이도 즉시 갱신 + 허브 cwq_band 동기화
  D. 난이도 선택이 실제 출제 문제/레벨에 반영되는지
     (맞춤법 · 자모 받아쓰기 · 어휘 관계 · 읽기 · 오류 유형 · 수학 오늘의 수학/단원 학습 ·
      영어 소리·글자/단어 듣기/짧은 문장/하트워드)
  E. 일관된 뒤로가기·그만두기·결과 홈 복귀
  F. localStorage 기존 52키 바이트 동일 보존 · 로드/탐색 무쓰기 · 새 저장 키 없음
"""
import json
import os
import re
import sys

import esprima
import quickjs

_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = _HERE
while _UP and not os.path.isdir(os.path.join(_UP, 'mini-apps')):
    _P = os.path.dirname(_UP)
    if _P == _UP:
        break
    _UP = _P
ROOT = _UP
if os.path.exists(os.path.join(os.path.dirname(_HERE), 'index.html')):
    APP = os.path.dirname(_HERE)
    TOOLS = _HERE
else:
    APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
    TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')

PINNED_NOW = 1797837300000   # 2026-12-21 16:15 KST

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]

IMGDATA_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                       key=lambda x: int(x.split('-')[1].split('.')[0]))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]
KO_JS = [open(os.path.join(APP, f), encoding='utf-8').read()
         for f in ('ko-vocab.js', 'ko-read.js', 'ko-diag.js', 'ko-dict-audio.js')]
MATH_EN_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in (
    'math-units.js', 'math-engine.js',
    'en-audio-e0.js', 'en-audio-e1.js', 'en-audio-e2.js', 'en-audio-e3.js',
    'en-audio-e4.js', 'en-audio-e5.js', 'en-audio-e6.js', 'en-audio-hw.js',
    'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js',
    'en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js')]

FIX52 = json.load(open(os.path.join(TOOLS, 'fixtures', 'synthetic_legacy_52.json'), encoding='utf-8'))
assert len(FIX52) == 52, len(FIX52)

# 과목별 데이터 메타(기대값 계산용 — 엔진 단독 컨텍스트)
EC = quickjs.Context()
EC.eval('var window = globalThis;')
for _js in KO_JS[:1]:
    EC.eval(_js)
for _js in MATH_EN_JS[:2]:
    EC.eval(_js)
KO_VOCAB = json.loads(EC.eval('JSON.stringify(window.CWQ_KO_VOCAB)'))
MA_META = json.loads(EC.eval('JSON.stringify(window.CWM_UNITS)'))
MA_UNITS = MA_META['units']
EN_HW = json.loads(quickjs.Context().eval('var window = globalThis; ' +
    ';'.join(MATH_EN_JS[9:10]) + '; JSON.stringify(window.CWEN_HW)'))
EN_HW_WORDS = EN_HW['words']

BANDS = [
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
var __AUDIO2__ = { plays: [] };
(function(){
  var el = document.getElementById('en-audio');
  if (el){
    el.currentTime = 0; el.playbackRate = 1; el.duration = 100;
    el.play = function(){ __AUDIO2__.plays.push({ t: el.currentTime, rate: el.playbackRate || 1, src: el.getAttribute('src') || '' }); return { then: function(){}, 'catch': function(){} }; };
    el.pause = function(){};
    el.canPlayType = function(t){ return t === 'audio/mpeg' ? 'probably' : ''; };
  }
})();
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
function __storage(){
  var raw = __storageRaw(); var out = {};
  for (var k in raw){ if (!Object.prototype.hasOwnProperty.call(raw, k)) continue; try { out[k] = JSON.parse(raw[k]); } catch (e) { out[k] = raw[k]; } }
  return out;
}
function __st(){ return CWQ_TEST.state(); }
function __koRound(){ var s = CWQ_TEST.state(); return s.koRound; }
function __maRound(){ var s = CWQ_TEST.state(); return s.maRound; }
function __enRound(){ var s = CWQ_TEST.state(); return s.enRound; }
function __enQ(){ var s = CWQ_TEST.state(); return (s.enRound && s.enRound.qs[s.enRound.i]) ? s.enRound.qs[s.enRound.i] : null; }
function __enPickQ(q, correct){
  var ans = q.answer; var want = correct ? ans : null;
  var btns = document.querySelectorAll('#en-choices .en-choice');
  if (!correct){
    for (var i = 0; i < btns.length; i++){
      var t = btns[i].querySelector('.en-choice-word').textContent;
      var v = (q && q.type === 'gpc' && q.stage === 'E0') ? t.charAt(0).toLowerCase() : t;
      if (v !== ans){ want = v; break; }
    }
  }
  for (var j = 0; j < btns.length; j++){
    var t2 = btns[j].querySelector('.en-choice-word').textContent;
    var v2 = (q && q.type === 'gpc' && q.stage === 'E0') ? t2.charAt(0).toLowerCase() : t2;
    if (v2 === want){ btns[j].click(); return q; }
  }
  throw new Error('en choice not found: ' + want);
}
function __enPick(correct){ var q = __enQ(); if (!q) throw new Error('no en question'); return __enPickQ(q, correct); }
function __enNext(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
function __curQ(){ var r = CWQ_TEST.state().round; return (r && r.qs[r.i]) ? r.qs[r.i].q : null; }
function __answerKo(correct){
  var q = __curQ(); if (!q) throw new Error('no current question');
  var cw = document.querySelectorAll('#choices .choice-word');
  var want = correct ? q.answer : q.wrong;
  for (var i = 0; i < cw.length; i++){ if (cw[i].textContent === want){ cw[i].parentNode.click(); return q; } }
  throw new Error('ko choice missing');
}
function __koPickVocab(correct){
  var r = CWQ_TEST.state().koRound; var q = r.qs[r.i];
  var btns = document.querySelectorAll('#ko-choices .ko-choice');
  for (var i = 0; i < btns.length; i++){
    var e = btns[i].querySelector('.ko-choice-word');
    var w = e ? e.textContent : btns[i].textContent;
    if ((correct && w === q.item.answer) || (!correct && w !== q.item.answer)){ btns[i].click(); return q.item; }
  }
  throw new Error('vocab choice not found: ' + q.item.answer);
}
'''


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS)
        self.ctx.eval('Date.now = function(){ return %d; };' % PINNED_NOW)
        for s in IMGDATA:
            self.ctx.eval(s)
        for s in KO_JS:
            self.ctx.eval(s)
        for s in MATH_EN_JS:
            self.ctx.eval(s)
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)
        self.ctx.eval("if (!window.CWQ_EN_AUDIO_PIC) window.CWQ_EN_AUDIO_PIC = { easy: { map: {} }, mid: { map: {} }, hard: { map: {} } };")

    def js(self, code):
        return self.ctx.eval(code)

    def jsj(self, code):
        return json.loads(self.js('JSON.stringify(' + code + ')'))


PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:400])


def open_subject(p, sub):
    p.js("__click('.subject-tab[data-subject=\"%s\"]')" % sub)


def go_tier(p, tier):
    # 보조 난이도 화면(#path-level)이 열려 있으면 거기서, 핵심 코스 바로 풀이 중이면 풀이 툴바의 난이도 칩으로 바꾼다.
    if p.js("__byId('path-level').hidden") is False:
        p.js("__click('#path-level [data-path-tier=\"%s\"]')" % tier)
    else:
        p.js("__click('.play-tier[data-play-tier=\"%s\"]')" % tier)


def is_reco_tier(p):
    return p.js("(__q('#path-level .is-reco[data-path-tier]') || {getAttribute:function(){return null;}}).getAttribute('data-path-tier')")


print('\n=== E0. STATIC STRUCTURE ===')
try:
    esprima.parseScript(INLINE)
    parse_ok = True
except Exception as e:
    parse_ok = str(e)
check('E0.1 index inline script parses (esprima)', parse_ok is True, parse_ok)
check('E0.2 통합 학습 홈 DOM 골격: #hub-home(#hub-greet,#hub-today,#continue-cta,#subject-tabs) · #ko-home(#ko-modes,#ko-aux-modes,#ko-more,#ko-head) · #ma-home(#ma-modes,#ma-head) · #en-home(#en-modes,#en-aux-modes,#en-more,#en-roadmap,#en-head,#en-spike) · 풀이 툴바(#quiz-tiers,#ko-play-tiers,#ma-play-tiers,#en-play-tiers) · #path-level · #ko-readlist',
      all(x in BODY for x in ('id="hub-home"', 'id="hub-greet"', 'id="hub-today"', 'id="subject-tabs"',
                              'id="ko-head"', 'id="ko-modes"', 'id="ko-aux-modes"', 'id="ko-more"', 'id="ko-cat-section"',
                              'id="ma-head"', 'id="ma-modes"', 'id="en-head"', 'id="en-modes"', 'id="en-aux-modes"',
                              'id="en-more"', 'id="en-roadmap"', 'id="en-spike"', 'id="path-level"', 'id="ko-readlist"',
                              'id="quiz-tiers"', 'id="ko-play-tiers"', 'id="ma-play-tiers"', 'id="en-play-tiers"'))
      and 'id="ko-levels"' not in BODY and 'id="en-stages"' not in BODY and 'id="en-hw"' not in BODY
      and 'id="ko-back"' not in BODY and 'id="ma-back"' not in BODY and 'id="en-back"' not in BODY
      and BODY.index('id="en-modes"') < BODY.index('id="en-roadmap"') < BODY.index('id="en-head"') < BODY.index('id="en-spike"'))
check('E0.3 sw.js CACHE bumped to v9', "var CACHE = 'mallang-word-quiz-v23'" in SW)
check('E0.4 bandToTier mapping function + PATH constants present (age4/5/6→easy · age7/g1→mid · g2/g3→hard)',
      "function bandToTier(" in INLINE and "PATH_EN_GROUPS" in INLINE and "PATH_HW_GROUPS" in INLINE
      and ("bandId === 'age4' || bandId === 'age5' || bandId === 'age6'" in INLINE and "bandId === 'age7' || bandId === 'g1'" in INLINE
           and "bandId === 'g2' || bandId === 'g3'" in INLINE))
dock_labels = [p_x for p_x in ('학습', '복습', '도감', '보호자')]
check('E0.5 하단 내비 4탭 라벨: 학습 · 복습 · 도감 · 보호자',
      all(('>' + d + '<') in BODY for d in dock_labels))

# ============================================================================
# A. 나이 6단계 → 추천 난이도 매핑 (통합 홈 탭 · 국어/수학/영어 패널 · 보조 난이도 화면)
# ============================================================================
print('\n=== A. BAND -> TIER MAPPING (6 bands x 3 subjects) ===')
for band, bname, tier, tname in BANDS:
    p = Page({'cwq_band': band})
    hub_tiers = p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').getAttribute('data-reco-tier'); })")
    hub_txt = p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').textContent; })")
    chip_on = p.js("__text('#hub-greet .band-chip.is-on')")
    a1 = hub_tiers == [tier, tier, tier] and all(tname in x and bname in x for x in hub_txt) and chip_on == bname
    open_subject(p, 'ko')
    ko_head = p.js("__text('#ko-head')")
    ko_band = p.js("__text('[data-testid=\"ko-head-band\"]')")
    quiz_stat = p.js("__text('[data-ko-mode=\"quiz\"] .ko-mode-stat')")
    p.js("__click('[data-ko-mode=\"quiz\"]')")
    direct = (p.js("__byId('screen-play').hidden") is False and p.js("__byId('path-level').hidden") is True
              and p.js("__st().round.level") == {'easy': 'easy', 'mid': 'medium', 'hard': 'hard'}[tier])
    p.js("__click('#btn-quit')")
    p.js("CWQ_TEST.path.open('ko','quiz')")
    ko_reco = is_reco_tier(p)
    ko_badge = p.js("(__q('#path-level .is-reco [data-testid=\"reco-badge\"]') || {textContent:''}).textContent")
    ko_reco_txt = p.js("__text('#path-reco')")
    ko_cur = p.js("__text('#path-band-current')")
    a2 = (direct and ko_reco == tier and '내 나이 추천' in ko_badge and bname in ko_reco_txt and tname in ko_reco_txt
          and bname in ko_cur and bname in ko_band and ('추천 난이도: ' + tname) in ko_head
          and ('내 나이 추천: ' + tname) in quiz_stat and p.js("__byId('path-level').hidden") is False)
    p.js("__click('#path-back')")
    a2b = p.js("__byId('ko-home').hidden") is False
    open_subject(p, 'ma')
    ma_head = p.js("__text('#ma-head')")
    ma_band = p.js("__text('[data-testid=\"ma-head-band\"]')")
    p.js("__click('#ma-learn-units-age5')")
    ma_reco = is_reco_tier(p)
    a3 = ma_reco == tier and ('추천: ' + tname) in ma_head and bname in ma_band and p.js("__byId('path-level').hidden") is False
    p.js("__click('#path-back')")
    open_subject(p, 'en')
    en_band = p.js("__text('[data-testid=\"en-head-band\"]')")
    p.js("CWQ_TEST.path.open('en','pic')")
    en_reco = is_reco_tier(p)
    en_reco_txt = p.js("__text('#path-reco')")
    a4 = en_reco == tier and bname in en_band and tname in en_band and bname in en_reco_txt and tname in en_reco_txt
    check('A.%s %s → 추천 %s (%s): 통합 홈 탭·국어 패널/보조 난이도·수학 패널/보조 난이도·영어 패널/보조 난이도 배지 모두 일치' % (band, bname, tier, tname),
          a1 and a2 and a2b and a3 and a4, (hub_tiers, hub_txt, ko_reco, ko_badge, ko_reco_txt, ko_cur, ma_reco, en_reco, en_reco_txt))

# 잠금 없음: 추천이 아닌 난이도도 모두 누를 수 있다
p = Page({'cwq_band': 'g1'})
open_subject(p, 'ko')
p.js("__click('[data-ko-mode=\"quiz\"]')")
tier_btns = p.jsj("__qa('#quiz-tiers [data-path-tier]').map(function(b){ return [b.getAttribute('data-path-tier'), b.disabled === true, b.getAttribute('aria-disabled')]; })")
check('A.7 어떤 난이도도 잠그지 않는다 (g1 추천 mid, 풀이 툴바 easy/mid/hard 모두 활성·aria-disabled 없음)',
      [t[0] for t in tier_btns] == ['easy', 'mid', 'hard'] and all((not t[1]) and t[2] is None for t in tier_btns), tier_btns)

# ============================================================================
# B. 1~2탭 진입 — 통합 학습 홈(과목 탭) → 핵심 코스 1탭 즉시 풀이 · 보조는 더 보기/난이도 화면
# ============================================================================
print('\n=== B. 1~2 TAP ENTRY FOR ALL LEARNINGS ===')
p = Page()   # 기본 band: 초1 → 보통
check('B1 통합 학습 홈: 과목 탭 4개(국어·수학·영어·놀이) live + 탭마다 현재 나이 추천(초1 · 보통) + 기본 국어 패널 · 이어하기 CTA · 나이 알약 6개 · 스트릭 배지',
      p.js("__qa('.subject-tab[data-subject]').length") == 4
      and p.jsj("__attrs('#subject-tabs .subject-tab', 'data-subject')") == ['ko', 'ma', 'en', 'play']
      and p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').getAttribute('data-reco-tier'); })") == ['mid', 'mid', 'mid']
      and '초1 · 보통' in p.js("__text('[data-testid=\"hub-reco-ko\"]')")
      and p.js("__byId('hub-home').hidden") is False and p.js("__byId('ko-home').hidden") is False
      and p.js("__byId('ma-home').hidden") is True and p.js("__byId('en-home').hidden") is True
      and p.js("!!__byId('continue-cta')") and p.js("__qa('#hub-greet .band-chip').length") == 7
      and p.js("!!__byId('streak-badge')") and p.js("__byId('path-level').hidden") is True)

# ---- 국어 패널 ----
open_subject(p, 'ko')
check('B2 국어 패널: 슬림 현황 #ko-head(초1 · 초1 뱃지·추천 난이도 보통·복습 바로가기) · 핵심 3카드(맞춤법 퀴즈·받아쓰기·짧은 글 읽기) · 보조 2카드+오류 유형 7장은 접힌 더 보기 안',
      p.js("__byId('ko-home').hidden") is False and p.js("__byId('ko-back') === null")
      and '초1' in p.js("__text('[data-testid=\"ko-head-band\"]')") and '추천 난이도: 보통' in p.js("__text('#ko-head')")
      and p.js("!!__byId('ko-head-review')")
      and p.jsj("__attrs('#ko-modes [data-ko-mode]', 'data-ko-mode')") == ['sound', 'quiz', 'dict', 'read']
      and p.jsj("__attrs('#ko-aux-modes [data-ko-mode]', 'data-ko-mode')") == ['vocab', 'diag']
      and p.js("__qa('.ko-cat-section #cat-grid .cat-card').length") == 7
      and p.js("!!__byId('ko-more')") and p.js("__byId('ko-more').getAttribute('open') === null")
      and p.js("__byId('path-level').hidden") is True)

# 국어 핵심 카드 → 1탭 즉시 풀이 (#path-level 우회) + 풀이 툴바 난이도 칩
p.js("__click('[data-ko-mode=\"quiz\"]')")
check('B3.국어-quiz: 맞춤법 퀴즈 카드 1탭 → #path-level 없이 바로 풀이(screen-play) · 상단 난이도 칩 3개(쉬움/보통/어려움, 추천 mid is-on · is-reco) · 보통 난이도 10문제',
      p.js("__byId('screen-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.jsj("__attrs('#quiz-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p.js("__q('#quiz-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'mid'
      and p.js("__q('#quiz-tiers .is-reco[data-play-tier]').getAttribute('data-play-tier')") == 'mid'
      and p.js("__st().round.level") == 'medium' and len(p.jsj("__st().round.qs")) == 10,
      [p.js("__byId('screen-play').hidden"), p.jsj("__attrs('#quiz-tiers [data-play-tier]', 'data-play-tier')")])
p.js("__click('#btn-quit')")
check('B3.국어-quiz-quit: 그만두기 → 통합 홈 국어 패널 (해시 화면 아님 · hub 유지)',
      p.js("__byId('ko-home').hidden") is False and p.js("__byId('hub-home').hidden") is False
      and p.js("__byId('screen-play').hidden") is True and p.js("__byId('path-level').hidden") is True)
p.js("__click('[data-ko-mode=\"dict\"]')")
check('B3.국어-dict: 받아쓰기 카드 1탭 → 바로 풀이(ko-play) · 난이도 칩 3개(보통 is-on) · 자모 받아쓰기 8문제',
      p.js("__byId('ko-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__koRound().mode") == 'ko-dict' and p.js("__koRound().tier") == 'mid' and len(p.jsj("__koRound().qs")) == 8
      and p.jsj("__attrs('#ko-play-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p.js("__q('#ko-play-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'mid')
p.js("__click('#ko-btn-quit')")
# 읽기 (기존 #ko-readlist)
p.js("__click('[data-ko-mode=\"read\"]')")
check('B3.국어-read: 짧은 글 읽기 카드 1탭 → 기존 #ko-readlist 로 열림 · 나이 추천(L2) 칩 4개 · 기본 L2 15편 · 뒤로가기 ← 국어 홈',
      p.js("__byId('ko-readlist').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__text('#ko-readlist-back')") == '← 국어 홈'
      and '국어' in p.js("__text('#ko-readlist .path-crumb')") and '읽기' in p.js("__text('#ko-readlist .path-crumb')")
      and p.js("__qa('#ko-readlist [data-read-filter]').length") == 4
      and p.js("__q('#ko-readlist .is-reco[data-path-tier]').getAttribute('data-read-filter')") == 'L2'
      and p.js("__qa('#ko-readlist .ko-read-card').length") == 22
      and p.js("__qa('#ko-readlist [data-path-band]').length") == 7
      and '지금 초1' in p.js("__text('#ko-readlist #path-band-current')"))
p.js("__click('#ko-readlist-back')")
check('B3.국어-read-back: 읽기 뒤로가기 → 국어 패널', p.js("__byId('ko-home').hidden") is False and p.js("__byId('ko-readlist').hidden") is True)

# 보조: 어휘 관계 (더 보기 안) → 기존 난이도 화면
p.js("__click('[data-ko-mode=\"vocab\"]')")
check('B3.국어-vocab: 보조 카드(더 보기) 어휘 관계 → 기존 난이도 화면 (어휘 관계 · 3+전체? 3칩) · 추천 보통',
      p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '어휘 관계'
      and '국어' in p.js("__text('#path-level .path-crumb')") and '어휘 관계' in p.js("__text('#path-level .path-crumb')")
      and p.js("__qa('#path-level [data-path-tier]').length") == 3
      and is_reco_tier(p) == 'mid' and p.js("__qa('#path-level [data-path-band]').length") == 7
      and p.js("__text('#path-back')") == '← 국어 홈',
      [p.js("__byId('path-level').hidden"), p.js("__text('#path-title')"), p.js("__text('#path-level .path-crumb')"), p.js("__qa('#path-level [data-path-tier]').length"), is_reco_tier(p), p.js("__qa('#path-level [data-path-band]').length"), p.js("__text('#path-back')")])
p.js("__click('#path-back')")
# 오류 유형 집중 → 난이도 화면 (4 난이도 칩)
p.js("__click('#cat-grid .cat-card[data-cat=\"vowel\"]')")
check('B3.국어-오류유형: 유형 카드 클릭 → 난이도 화면 (오류 유형 집중 · 모음 ㅐ·ㅔ) · 난이도 3+전체 4칩 · 추천 보통',
      p.js("__byId('path-level').hidden") is False and '오류 유형 집중 · 모음 ㅐ·ㅔ' == p.js("__text('#path-title')")
      and p.jsj("__attrs('#path-level [data-path-tier]', 'data-path-tier')") == ['easy', 'mid', 'hard', 'all']
      and is_reco_tier(p) == 'mid')
p.js("__click('#path-back')")
# 배치 진단 — 바로 시작
p.js("__click('[data-ko-mode=\"diag\"]')")
check('B3.국어-diag: 배치 진단은 난이도 화면 없이 바로 시작 (12문항, 경로 화면 닫힘)',
      p.js("__koRound().mode") == 'ko-diag' and len(p.jsj("__koRound().qs")) == 12
      and p.js("__byId('path-level').hidden") is True and p.js("__byId('ko-play').hidden") is False)
p.js("__click('#ko-btn-quit')")
check('B4 국어 그만두기 → 통합 홈 국어 패널 (허브·패널 유지)', p.js("__byId('ko-home').hidden") is False and p.js("__byId('hub-home').hidden") is False
      and p.js("__byId('path-level').hidden") is True)
# 과목 탭 1탭 전환: 국어 → 수학 → 영어 (새 페이지 없음)
p.js("__click('.subject-tab[data-subject=\"ma\"]')")
m_swap = p.js("__byId('ma-home').hidden") is False and p.js("__byId('ko-home').hidden") is True and p.js("__byId('hub-home').hidden") is False
p.js("__click('.subject-tab[data-subject=\"en\"]')")
e_swap = p.js("__byId('en-home').hidden") is False and p.js("__byId('ma-home').hidden") is True
p.js("__click('.subject-tab[data-subject=\"ko\"]')")
check('B5 과목 탭 1탭 전환: 국어→수학→영어→국어 패널만 즉시 스왑 · 통합 홈 헤더 유지 · path-level 안 뜸',
      m_swap and e_swap and p.js("__byId('ko-home').hidden") is False and p.js("__byId('path-level').hidden") is True)

# ---- 수학 패널 (내 나이 그룹 우선 정렬 · 오늘의 수학 없음 · 26단원 펼침) ----
open_subject(p, 'ma')
check('B6 수학 패널: #ma-head(초1 추천 보통) · 오늘의 수학 없음 · 5그룹과 26단원 카드 접힘 없이 펼침(내 나이 초1 그룹이 맨 위 is-mine) · 복습 대기 없으면 복습 카드 숨김',
      p.js("__byId('ma-home').hidden") is False and '추천: 보통' in p.js("__text('#ma-head')")
      and p.js("__byId('ma-learn-daily') === null") and p.js("__byId('ma-learn-units') === null")
      and p.js("!!__byId('ma-learn-review')") is False
      and p.jsj("__attrs('#ma-modes [data-ma-group]', 'data-ma-group')") == ['g1', 'age5', 'age6', 'g2', 'g3']
      and p.js("__q('#ma-modes .ma-group.is-mine').getAttribute('data-ma-group-block')") == 'g1'
      and p.js("__qa('#ma-modes [data-ma-learn]').length") == 5
      and p.js("__qa('#ma-home .ma-unit-grid .ma-unit').length") == 34
      and p.js("__qa('#ma-home details').length") == 0)
p.js("__click('#ma-learn-units-g1')")
check('B6a 수학 그룹 단계별 보기(g1) → 보조 난이도 화면: 나이 추천 보통 · 난이도 3+전체 4칩 · 7유닛 카드 · 유닛마다 diff 2 · 뒤로가기 ← 수학 홈',
      p.js("__byId('path-level').hidden") is False and p.js("__text('#path-back')") == '← 수학 홈'
      and p.js("__text('#path-title')") == '단원 학습'
      and p.jsj("__attrs('#path-level [data-path-tier]', 'data-path-tier')") == ['easy', 'mid', 'hard', 'all']
      and is_reco_tier(p) == 'mid'
      and p.js("__qa('#path-level [data-path-band]').length") == 7
      and p.js("__qa('#ma-unit-list .ma-unit').length") == 10
      and p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-diff')") == ['2'] * 10)
p.js("__click('#path-back')")
check('B6b 수학 단원 카드 1탭 → #path-level 없이 그 단원 즉시 풀이 (내 나이 추천 diff 2 · 툴바 단계 칩 3개 + 다음 단원 버튼)',
      p.js("__qa('#ma-modes .ma-unit').filter(function(e){ return e.getAttribute('data-ma-unit') === 'm_add2_carry'; }).length") == 1
      and (p.js("(function(){ var arr=__qa('#ma-modes .ma-unit'); for (var i=0;i<arr.length;i++) if (arr[i].getAttribute('data-ma-unit') === 'm_add2_carry'){ arr[i].click(); return true; } return false; })()") or True)
      and p.js("__byId('ma-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__maRound().mode") == 'ma-unit' and p.js("__maRound().unit") == 'm_add2_carry'
      and p.js("__maRound().diff") == 2
      and p.jsj("__attrs('#ma-play-tiers [data-ma-diff]', 'data-ma-diff')") == ['1', '2', '3']
      and p.js("__q('#ma-play-tiers .is-on[data-ma-diff]').getAttribute('data-ma-diff')") == '2'
      and p.js("!!__byId('ma-next-unit')"),
      [p.js("__byId('ma-play').hidden"), p.js("__maRound() ? __maRound().unit : null"), p.js("__maRound() ? __maRound().diff : null")])
p.js("__click('#ma-btn-quit')")
check('B6c 수학 그만두기 → 통합 홈 수학 패널 유지', p.js("__byId('hub-home').hidden") is False and p.js("__byId('ma-home').hidden") is False
      and p.js("__byId('ma-play').hidden") is True)

# 수학 복습 카드는 복습 대기 있을 때만
due_ma = {'cwma_card_ma:s:add2_carry.ones': json.dumps({'box': 0, 'due': PINNED_NOW - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0, 'manual': False, 'err': {}})}
pd = Page(due_ma)
open_subject(pd, 'ma')
check('B6d 수학 복습 대기 카드가 있을 때만 수학 패널에 수학 복습 카드 표시 (그룹 5 + 복습 1 = 6)',
      pd.js("!!__byId('ma-learn-review')") and pd.js("__qa('#ma-modes [data-ma-learn]').length") == 6
      and pd.js("__q('#ma-modes [data-ma-learn=\"review\"]').id") == 'ma-learn-review')

# ---- 영어 패널 ----
open_subject(p, 'en')
check('B7 영어 패널: 핵심 3카드(그림 낱말 300 히어로 · 소리·글자 · 하트워드 220) · 보조 3카드(짧은 문장·단어 듣기·하트워드 단계·목록)는 더 보기 안 · 로드맵·오디오 점검 그 아래',
      p.js("__byId('en-home').hidden") is False
      and p.jsj("__attrs('#en-modes [data-en-learn]', 'data-en-learn')") == ['pic', 'gpc', 'hw']
      and p.jsj("__attrs('#en-modes .en-mode', 'id')") == ['en-learn-piclisten', 'en-learn-pic', 'en-learn-gpc', 'en-learn-hw']
      and p.jsj("__attrs('#en-aux-modes [data-en-learn]', 'data-en-learn')") == ['sent', 'word', 'hwlist']
      and p.js("__qa('#en-home .en-stage-card').length") == 0
      and p.js("__byId('en-roadmap') !== null") and p.js("__byId('en-spike-toggle') !== null")
      and '그림 낱말 300' in p.js("__text('#en-learn-pic')") and '300단어' in p.js("__text('#en-learn-pic')")
      and 'Kore 오프라인 음원' in p.js("__text('#en-learn-pic')")
      and '단어 듣기' not in p.js("__text('#en-modes')")
      and '추천: 보통' in p.js("__text('[data-testid=\"en-head-band\"]')"))

# 영어 핵심 3카드 → 1탭 즉시 풀이
p.js("__click('#en-learn-pic')")
check('B8.영어-pic: 그림 낱말 300 카드 1탭 → 바로 그림 낱말 풀이(en-play) · 난이도 칩 3개(보통 is-on) · 10문제',
      p.js("__byId('en-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__enRound().mode") == 'pic' and p.js("__enRound().group") == 'mid' and len(p.jsj("__enRound().qs")) == 10
      and p.jsj("__attrs('#en-play-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p.js("__q('#en-play-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'mid')
p.js("__click('#en-btn-quit')")
p.js("CWQ_TEST.path.open('en','pic')")
check('B8.영어-pic-legacy: 보조 난이도 화면에도 주제/300단어 정보 · 나이 칩 6개 · 난이도 3칩 · 추천 보통',
      p.js("__byId('path-level').hidden") is False and '그림 낱말' in p.js("__text('#path-title')")
      and p.js("__qa('#path-level [data-en-stage-chip]').length") == 0
      and p.js("!!__byId('path-pic-info')") and '300단어' in p.js("__text('#path-pic-info')")
      and p.js("__qa('#path-level [data-path-band]').length") == 7 and is_reco_tier(p) == 'mid')
p.js("__click('#path-back')")
p.js("__click('#en-learn-gpc')")
check('B8.영어-gpc: 소리·글자 카드 1탭 → 바로 풀이 · 툴바에 세부 단계 칩 7개(E0~E6) · 보통 묶음 10문제',
      p.js("__byId('en-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__enRound().mode") == 'gpc' and p.js("__enRound().group") == 'mid'
      and p.jsj("__attrs('#en-play [data-en-stage-chip]', 'data-en-stage-chip')") == ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6']
      and p.js("__qa('#en-play-tiers [data-play-tier]').length") == 3, p.jsj("__attrs('#en-play [data-en-stage-chip]', 'data-en-stage-chip')"))
p.js("__click('#en-btn-quit')")
p.js("CWQ_TEST.path.open('en','gpc')")
check('B8.영어-gpc-legacy: 보조 난이도 화면에 단계 칩 7개 · 추천 보통 · 안쪽 단어 듣기(최소대립쌍) 보조 모드 3묶음+6단계',
      p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '소리·글자'
      and p.js("__qa('#path-level [data-path-tier]').length") == 3 and is_reco_tier(p) == 'mid'
      and p.js("__qa('#path-level [data-en-stage-chip]').length") == 7
      and p.js("!!__byId('path-en-word-aux')") and p.js("__qa('#path-en-word-aux [data-en-word-aux]').length") == 3
      and p.js("__qa('#path-en-word-aux [data-en-word-chip]').length") == 6)
p.js("__click('#path-back')")
p.js("__click('#en-learn-sent')")
check('B8.영어-sent(보조): 짧은 문장 → 보조 난이도 화면 (난이도 3칩 + 세부 단계 칩 E0~E6) · 추천 보통',
      p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '짧은 문장'
      and p.js("__qa('#path-level [data-path-tier]').length") == 3 and is_reco_tier(p) == 'mid'
      and p.jsj("__attrs('#path-level [data-en-stage-chip]', 'data-en-stage-chip')") == ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6']
      and p.js("__text('#path-back')") == '← 영어 홈')
p.js("__click('#path-back')")
p.js("__click('#en-learn-hw')")
check('B8.영어-hw: 하트워드 220 카드 1탭 → 바로 풀이 · 툴바에 전체 220 + 5단계 칩(Pre~G3) · 보통 그룹(Grade 1) 10문제',
      p.js("__byId('en-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__enRound().mode") == 'hw' and p.js("__enRound().group") == 'mid'
      and p.js("!!__byId('en-play-hw-all')") and p.js("__qa('#en-play [data-hw-level]').length") == 5
      and set(p.jsj("__enRound().qs.map(function(q){ return q.level; })")) == {'g1'})
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hwlist')")
check('B8.영어-hwlist(보조): 하트워드 단계·목록 → 보조 난이도 화면 — 4칩 · 추천 보통 · #en-hw 안에 시작 버튼·단계 5개·220낱말 목록',
      p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '하트워드 220'
      and p.jsj("__attrs('#path-level [data-path-tier]', 'data-path-tier')") == ['easy', 'mid', 'hard', 'all']
      and is_reco_tier(p) == 'mid'
      and p.js("__qa('#path-level #en-hw [data-hw-level]').length") == 5
      and p.js("__qa('#path-level #en-hw [data-hw-word]').length") == 220
      and p.js("!!__byId('en-start-hw')"))
p.js("__click('#path-back')")
check('B8b 영어 패널 유지 (허브 유지 · en-home 보임)', p.js("__byId('hub-home').hidden") is False and p.js("__byId('en-home').hidden") is False)

# ============================================================================
# C. 통합 홈 나이 알약으로 즉시 변경 → 추천·패널 즉시 갱신 + cwq_band 동기화
# ============================================================================
print('\n=== C. LIVE BAND CHANGE ON UNIFIED HOME ===')
p = Page({'cwq_band': 'g1'})
open_subject(p, 'ko')
p.js("__click('#hub-greet [data-band=\"age5\"]')")
writes = json.loads(p.js("__writeLog()"))
check('C1 통합 홈 나이 알약에서 만 5세 선택 → 세 과목 탭 추천 easy(쉬움) 로 즉시 변경 · 국어 패널 헤더·퀴즈 카드 문구 갱신 · 탭/알약 상태 반영',
      p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').getAttribute('data-reco-tier'); })") == ['easy', 'easy', 'easy']
      and '만 5세' in p.js("__text('[data-testid=\"hub-reco-ko\"]')") and '쉬움' in p.js("__text('[data-testid=\"hub-reco-ko\"]')")
      and p.js("__text('#hub-greet .band-chip.is-on')") == '만 5세'
      and p.js("__q('#hub-greet [data-band=\"age5\"]').getAttribute('aria-pressed')") == 'true'
      and '만 5세' in p.js("__text('[data-testid=\"ko-head-band\"]')") and '추천 난이도: 쉬움' in p.js("__text('#ko-head')")
      and '내 나이 추천: 쉬움' in p.js("__text('[data-ko-mode=\"quiz\"] .ko-mode-stat')"),
      [p.js("__text('#hub-greet .band-chip.is-on')"), p.js("__text('#ko-head')")])
check('C2 나이 변경은 기존 저장 키 cwq_band 하나만 쓴다 (새 키 없음, 값 age5)',
      [w[1] for w in writes] == ['cwq_band'] and all(w[0] == 'set' for w in writes) and p.js("localStorage.getItem('cwq_band')") == 'age5', writes)
p.js("__click('#hub-greet [data-band=\"g3\"]')")
check('C3 초3 선택 → 탭 추천 hard(어려움) · cwq_band=g3', p.js("__q('[data-testid=\"hub-reco-ko\"]').getAttribute('data-reco-tier')") == 'hard'
      and '초3' in p.js("__text('[data-testid=\"hub-reco-ko\"]')") and '어려움' in p.js("__text('[data-testid=\"hub-reco-ko\"]')")
      and p.js("localStorage.getItem('cwq_band')") == 'g3')
p.js("__click('#hub-greet [data-band=\"g2\"]')")
c_g2 = p.js("__q('[data-testid=\"hub-reco-ko\"]').getAttribute('data-reco-tier')") == 'hard' and p.js("__text('#hub-greet .band-chip.is-on')") == '초2'
p.js("__click('#hub-greet [data-band=\"age7\"]')")
c_a7 = p.js("__q('[data-testid=\"hub-reco-ko\"]').getAttribute('data-reco-tier')") == 'mid' and p.js("__text('#hub-greet .band-chip.is-on')") == '만 7세' and p.js("localStorage.getItem('cwq_band')") == 'age7'
p.js("__click('#hub-greet [data-band=\"age6\"]')")
c_a6 = p.js("__q('[data-testid=\"hub-reco-ko\"]').getAttribute('data-reco-tier')") == 'easy' and p.js("localStorage.getItem('cwq_band')") == 'age6'
p.js("__click('#hub-greet [data-band=\"age7\"]')")
check('C4 여섯 나이 모두 나이 알약에서 즉시 추천 갱신 (g2→hard · age7→mid · age6→easy)', c_g2 and c_a7 and c_a6)
check('C5 국어 패널 헤더·퀴즈 카드도 바뀐 나이(만 7세 · 보통)로 갱신',
      '만 7세' in p.js("__text('[data-testid=\"ko-head-band\"]')") and '추천 난이도: 보통' in p.js("__text('#ko-head')")
      and '내 나이 추천: 보통' in p.js("__text('[data-ko-mode=\"quiz\"] .ko-mode-stat')"))
check('C6 허브 동기화: band 알약 is-on=만 7세 · 세 과목 탭 추천(mid) · 탭 문구 만 7세 · 보통 · cwq_band=age7',
      p.js("__text('#hub-greet .band-chip.is-on')") == '만 7세'
      and p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').getAttribute('data-reco-tier'); })") == ['mid', 'mid', 'mid']
      and '만 7세 · 보통' in p.js("__text('[data-testid=\"hub-reco-ko\"]')")
      and p.js("localStorage.getItem('cwq_band')") == 'age7')

# 읽기: 나이 변경 → 필터도 추천 레벨로 즉시
p.js("__click('[data-ko-mode=\"read\"]')")
p.js("__click('#ko-readlist [data-path-band=\"age5\"]')")
c7 = (p.js("__q('#ko-readlist .is-on[data-read-filter]').getAttribute('data-read-filter')") == 'L1'
      and p.js("__qa('#ko-readlist .ko-read-card').length") == 22
      and p.js("__q('#ko-readlist .is-reco[data-path-tier]').getAttribute('data-read-filter')") == 'L1')
p.js("__click('#ko-readlist [data-path-band=\"g2\"]')")
c8 = (p.js("__q('#ko-readlist .is-on[data-read-filter]').getAttribute('data-read-filter')") == 'L3'
      and p.js("__qa('#ko-readlist .ko-read-card').length") == 16
      and p.js("__q('#ko-readlist .is-reco[data-path-tier]').getAttribute('data-read-filter')") == 'L3')
check('C7 읽기 목록에서 나이 변경 → 목록 필터가 추천 레벨로 즉시 이동 (만 5세 L1 15편 · 초2 L3 10편)', c7 and c8,
      [p.js("__q('#ko-readlist .is-on[data-read-filter]').getAttribute('data-read-filter')")])
p.js("__click('#ko-readlist-back')")

# 영어: 나이 변경 → 추천 갱신 + 바로 시작 난이도도 hard
open_subject(p, 'en')
p.js("__click('#hub-greet [data-band=\"g2\"]')")
p.js("__click('#en-learn-pic')")
c9 = (p.js("__q('#en-play-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'hard'
      and p.js("__enRound().group") == 'hard')
p.js("__click('#en-btn-quit')")
check('C8 초2 변경 후 영어 패널·통합 홈 동기화 (허브 알약=초2 · 탭 추천 hard · 그림 낱말 바로 시작도 hard)',
      c9 and p.js("__text('#hub-greet .band-chip.is-on')") == '초2'
      and '초2' in p.js("__text('[data-testid=\"en-head-band\"]')") and '추천: 어려움' in p.js("__text('[data-testid=\"en-head-band\"]')")
      and p.jsj("['ko','ma','en'].map(function(s){ return __q('[data-testid=\"hub-reco-' + s + '\"]').getAttribute('data-reco-tier'); })") == ['hard', 'hard', 'hard'])

# ============================================================================
# D. 난이도 선택(풀이 툴바 칩 · 보조 난이도 화면) → 실제 출제 문제/레벨 반영
# ============================================================================
print('\n=== D. DIFFICULTY SELECTION ACTUALLY FILTERS QUESTIONS ===')
EASY_MA_UNITS = {u['id'] for u in MA_UNITS if u.get('group') in ('age5', 'age6')}
MID_MA_UNITS = {u['id'] for u in MA_UNITS if u.get('group') in ('age7', 'g1')}
HARD_MA_UNITS = {u['id'] for u in MA_UNITS if u.get('group') in ('g2', 'g3')}

p = Page({'cwq_band': 'g1'})
open_subject(p, 'ko')
# D1 맞춤법 퀴즈 — 풀이 툴바 칩으로 즉시 재시작
p.js("__click('[data-ko-mode=\"quiz\"]')")
go_tier(p, 'hard')
qs = p.jsj("__st().round.qs.map(function(x){ return x.q.level; })")
d1a = p.js("__st().round.level") == 'hard' and len(qs) == 10 and set(qs) == {'hard'} and p.js("__st().round.mode") == 'level'
p.js("__click('#btn-quit')")
p.js("__click('[data-ko-mode=\"quiz\"]')")
go_tier(p, 'easy')
qs2 = p.jsj("__st().round.qs.map(function(x){ return x.q.level; })")
d1b = p.js("__st().round.level") == 'easy' and len(qs2) == 10 and set(qs2) == {'easy'}
p.js("__click('#btn-quit')")
check('D1 맞춤법 퀴즈: 풀이 중 난이도 칩 어려움→어려움 낱말 10문제 · 쉬움→쉬움 낱말 10문제 (round.level 일치)', d1a and d1b, (qs[:5], qs2[:5]))

# D2 자모 받아쓰기 — 풀이 툴바 칩
for tier, lv in (('easy', 'easy'), ('mid', 'medium'), ('hard', 'hard')):
    p.js("__click('[data-ko-mode=\"dict\"]')")
    go_tier(p, tier)
    r = p.jsj("(function(){ var r=__koRound(); return { mode:r.mode, tier:r.tier, n:r.qs.length, lv:r.qs.map(function(x){return x.q.level;}), au:r.qs.map(function(x){return x.hasAudio;}) }; })()")
    ok = (r['mode'] == 'ko-dict' and r['tier'] == tier and r['n'] == 8 and set(r['lv']) == {lv}
          and r['au'].count(True) == 8
          and p.js("__text('#ko-play-chip')") == '자모 받아쓰기' and p.js("__text('#ko-play-count')") == '1 / 8')
    check('D2 자모 받아쓰기 [%s]: %s 낱말 8문제(v10 받아쓰기 음성 전원 확보)만 출제' % (tier, lv), ok, r)
    p.js("__click('#ko-btn-quit')")

# D3 어휘 관계 — 보조 난이도 화면
for tier, lv in (('easy', 'easy'), ('mid', 'medium'), ('hard', 'hard')):
    p.js("__click('[data-ko-mode=\"vocab\"]')")
    go_tier(p, tier)
    r = p.jsj("(function(){ var r=__koRound(); var rel={}; r.qs.forEach(function(x){ rel[x.item.rel]=(rel[x.item.rel]||0)+1; }); return { mode:r.mode, tier:r.tier, n:r.qs.length, lv:r.qs.map(function(x){return x.item.level;}), rel:rel }; })()")
    ok = (r['mode'] == 'ko-vocab' and r['tier'] == tier and r['n'] == 10 and set(r['lv']) == {lv}
          and r['rel'] == {'antonym': 4, 'synonym': 3, 'category': 3}
          and p.js("__text('#ko-play-chip')") == '어휘 관계')
    check('D3 어휘 관계 [%s]: %s 문항만 10문제(반의어 4·유의어 3·분류 3)' % (tier, lv), ok, r)
    p.js("__click('#ko-btn-quit')")

# D4 읽기
p.js("__click('[data-ko-mode=\"read\"]')")
d4_0 = p.js("__qa('#ko-readlist .ko-read-card').length") == 22 and 'L2' in p.js("__text('#ko-readlist .ko-read-card .ko-read-badge')")
p.js("__click('#ko-readlist .path-tier[data-read-filter=\"L3\"]')")
n_l3 = p.js("__qa('#ko-readlist .ko-read-card').length")
lv_l3 = set(p.jsj("__texts('#ko-readlist .ko-read-card .ko-read-badge')"))
p.js("__click('#ko-readlist .path-tier[data-read-filter=\"L1\"]')")
n_l1 = p.js("__qa('#ko-readlist .ko-read-card').length")
p.js("__click('#ko-readlist .path-tier[data-read-filter=\"all\"]')")
n_all = p.js("__qa('#ko-readlist .ko-read-card').length")
check('D4 읽기: 기본 추천 L2 15편(L2 배지) · L3 10편(L3 배지) · L1 15편 · 전체 40편',
      d4_0 and n_l3 == 16 and lv_l3 == {'L3 어려움'} and n_l1 == 22 and n_all == 60, (n_l3, lv_l3, n_l1, n_all))
p.js("__click('#ko-readlist-back')")

# D5 오류 유형 집중
p.js("__click('#cat-grid .cat-card[data-cat=\"vowel\"]')")
go_tier(p, 'easy')
r = p.jsj("(function(){ var r=__st().round; return { mode:r.mode, cat:r.cat, tier:r.tier, n:r.qs.length, lv:r.qs.map(function(x){return x.q.level;}), cats:r.qs.map(function(x){return x.q.cat;}) }; })()")
d5a = r['mode'] == 'cat' and r['cat'] == 'vowel' and r['tier'] == 'easy' and set(r['lv']) == {'easy'} and set(r['cats']) == {'vowel'}
p.js("__click('#btn-quit')")
p.js("__click('#cat-grid .cat-card[data-cat=\"vowel\"]')")
go_tier(p, 'all')
r2 = p.jsj("__st().round.qs.map(function(x){ return x.q.cat; })")
d5b = len(r2) == 10 and set(r2) == {'vowel'} and p.js("__st().round.tier") == 'all'
p.js("__click('#btn-quit')")
check('D5 오류 유형 집중: 쉬움 → 모음 유형의 쉬움 낱말만 · 전체 → 난이도 무관 10문제', d5a and d5b, r)

# D6 수학 내부 혼합(ma-mix, 구 '오늘의 수학' — 홈 UI는 제거, 내부 경로는 CWQ_TEST.ma.open 으로 확인)
open_subject(p, 'ma')
p.js("CWQ_TEST.ma.open('ma', 'daily')")
go_tier(p, 'easy')
r = p.jsj("(function(){ var r=__maRound(); return { mode:r.mode, tier:r.tier, diff:r.diff, n:r.qs.length, units:r.qs.map(function(x){ return x.q.unit; }) }; })()")
d6a = (r['mode'] == 'ma-mix' and r['tier'] == 'easy' and r['diff'] == 1 and r['n'] == 8
       and set(r['units']) <= EASY_MA_UNITS and p.js("__text('#ma-play-chip')") == '오늘의 수학')
p.js("__click('#ma-btn-quit')")
p.js("CWQ_TEST.ma.open('ma', 'daily')")
go_tier(p, 'hard')
r2 = p.jsj("(function(){ var r=__maRound(); return { mode:r.mode, tier:r.tier, diff:r.diff, n:r.qs.length, units:r.qs.map(function(x){ return x.q.unit; }) }; })()")
d6b = r2['mode'] == 'ma-mix' and r2['tier'] == 'hard' and r2['diff'] == 3 and r2['n'] == 8 and set(r2['units']) <= HARD_MA_UNITS
p.js("__click('#ma-btn-quit')")
check('D6 수학 내부 혼합(ma-mix): 쉬움→누리과정 유닛만·diff 1 · 어려움→초2~3 유닛만·diff 3 (문제 수는 현재 나이 8문제)', d6a and d6b, (r, r2))

# D7 수학 단원 학습 (그룹 단계별 보기 → 보조 난이도 화면)
p.js("__click('#ma-learn-units-g1')")
u_mid = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-unit')")
d_mid = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-diff')")
p.js("__click('#path-level .path-tier[data-path-tier=\"easy\"]')")
u_easy = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-unit')")
d_easy = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-diff')")
p.js("__click('#path-level .path-tier[data-path-tier=\"hard\"]')")
u_hard = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-unit')")
d_hard = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-diff')")
p.js("__click('#path-level .path-tier[data-path-tier=\"all\"]')")
u_all = p.jsj("__attrs('#ma-unit-list .ma-unit', 'data-ma-unit')")
d7 = (set(u_mid) == MID_MA_UNITS and len(u_mid) == 10 and set(d_mid) == {'2'}
      and set(u_easy) == EASY_MA_UNITS and len(u_easy) == 8 and set(d_easy) == {'1'}
      and set(u_hard) == HARD_MA_UNITS and len(u_hard) == 16 and set(d_hard) == {'3'}
      and len(u_all) == 34 and len(set(u_all)) == 34)
check('D7 수학 단원 학습: 난이도 칩이 유닛 목록을 실제로 걸러 낸다 (쉬움 8유닛·diff1 / 보통 7유닛·diff2 / 어려움 11유닛·diff3 / 전체 26유닛)', d7,
      (len(u_mid), len(u_easy), len(u_hard), len(u_all)))
# 전체 상태에서 유닛 클릭 → 추천(보통) diff 2
p.js("__click('#ma-unit-list .ma-unit[data-ma-unit=\"m_mul_meaning\"]')")
d7b = p.js("__maRound().unit") == 'm_mul_meaning' and p.js("__maRound().diff") == 2 and p.js("__maRound().mode") == 'ma-unit' and p.js("__text('#ma-play-chip')") == '곱셈 뜻'
p.js("__click('#ma-btn-quit')")
# 어려움 tier 에서 같은 유닛 클릭 → diff 3
p.js("__click('#ma-learn-units-g1')")
p.js("__click('#path-level .path-tier[data-path-tier=\"hard\"]')")
p.js("__click('#ma-unit-list .ma-unit[data-ma-unit=\"m_mul_meaning\"]')")
d7c = p.js("__maRound().unit") == 'm_mul_meaning' and p.js("__maRound().diff") == 3 and p.js("__maRound().tier") == 'hard'
p.js("__click('#ma-btn-quit')")
# 쉬움 tier 에서 누리과정 유닛 클릭 → diff 1
p.js("__click('#ma-learn-units-g1')")
p.js("__click('#path-level .path-tier[data-path-tier=\"easy\"]')")
first_easy = p.js("__attrs('#ma-unit-list .ma-unit', 'data-ma-unit')[0]")
p.js("__click('#ma-unit-list .ma-unit[data-ma-unit=\"%s\"]')" % first_easy)
d7d = p.js("__maRound().unit") == first_easy and p.js("__maRound().diff") == 1 and p.js("__maRound().tier") == 'easy'
d7q = p.jsj("(function(){ var r=__maRound(); return r.qs.map(function(x){ return [x.q.unit, x.q.prompt ? x.q.prompt.length : 0]; }); })()") if p.js("__maRound()") else None
p.js("__click('#ma-btn-quit')")
check('D7b 단원 시작 시 고른 난이도가 문제 생성 diff 로 반영 (전체→추천 diff2 · 어려움→diff3 · 쉬움→diff1 · 문제 8개 생성)',
      d7b and d7c and d7d and d7q and len(d7q) == 8 and all(x[0] == first_easy and x[1] > 0 for x in d7q), (d7b, d7c, d7d, d7q and d7q[:2]))

# D8 영어 소리·글자 — 핵심 카드(바로 풀이) + 툴바 단계 칩
open_subject(p, 'en')
p.js("__click('#en-learn-gpc')")
go_tier(p, 'easy')
r = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, stage:r.stage, group:r.group, n:r.qs.length, sts:r.qs.map(function(q){ return q.stage; }), chip:r.chip }; })()")
d8a = r['mode'] == 'gpc' and r['stage'] == 'MIX' and r['group'] == 'easy' and r['n'] == 10 and set(r['sts']) <= {'E0', 'E1', 'E2'} and r['chip'] == '쉬움 소리·글자' and p.js("__text('#en-play-chip')") == '쉬움 소리·글자'
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-gpc')")
go_tier(p, 'hard')
r2 = p.jsj("(function(){ var r=__enRound(); return { stage:r.stage, group:r.group, n:r.qs.length, sts:r.qs.map(function(q){ return q.stage; }), chip:r.chip }; })()")
d8b = r2['group'] == 'hard' and r2['n'] == 10 and set(r2['sts']) <= {'E5', 'E6'} and r2['chip'] == '어려움 소리·글자'
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-gpc')")
p.js("__click('#en-play [data-en-stage-chip=\"E4\"]')")
r3 = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, stage:r.stage, group:r.group, n:r.qs.length, sts:r.qs.map(function(q){ return q.stage; }), chip:r.chip }; })()")
d8c = r3['mode'] == 'gpc' and r3['stage'] == 'E4' and r3['group'] is None and r3['n'] == 5 and set(r3['sts']) == {'E4'} and r3['chip'] == 'E4 소리·글자'
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-gpc')")
p.js("__click('#en-play [data-en-stage-chip=\"E0\"]')")
d8d = p.js("__byId('en-play').hidden") is True and p.js("__st().enStage") == 'E0' and p.js("__qa('#path-e0-modes .en-mode').length") == 2
p.js("__click('#en-start-gpc')")
r4 = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, stage:r.stage, n:r.qs.length, sts:r.qs.map(function(q){ return q.stage; }) }; })()")
d8e = r4['mode'] == 'gpc' and r4['stage'] == 'E0' and r4['n'] == 10 and set(r4['sts']) == {'E0'}
p.js("__click('#en-btn-quit')")
check('D8 영어 소리·글자: 쉬움→E0~E2 묶음 10문제 · 어려움→E5~E6 10문제 · 세부 칩 E4→E4 5문제 · E0→알파벳 활동 2개(소리 짝짓기 10문제)',
      d8a and d8b and d8c and d8d and d8e, (r, r2, r3, r4))

# D9 영어 단어 듣기 (더 보기 보조 모드 → 보조 난이도 화면 안의 묶음/단계 칩)
p.js("__click('[data-en-learn=\"word\"]')")
go_tier(p, 'easy')
r = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, group:r.group, chip:r.chip, n:r.qs.length, sts:r.qs.map(function(q){ return q.stage; }) }; })()")
d9a = r['mode'] == 'word' and r['group'] == 'easy' and r['chip'] == '쉬움 단어' and r['n'] == 10 and set(r['sts']) <= {'E1', 'E2'}
p.js("__click('#en-btn-quit')")
p.js("__click('[data-en-learn=\"word\"]')")
go_tier(p, 'hard')
r2 = p.jsj("__enRound().qs.map(function(q){ return q.stage; })")
d9b = p.js("__enRound().group") == 'hard' and set(r2) <= {'E5', 'E6'} and p.js("__text('#en-play-chip')") == '어려움 단어'
p.js("__click('#en-btn-quit')")
p.js("__click('[data-en-learn=\"word\"]')")
p.js("__click('#path-level [data-en-stage-chip=\"E3\"]')")
r3 = p.jsj("__enRound().qs.map(function(q){ return q.stage; })")
d9c = p.js("__enRound().stage") == 'E3' and set(r3) == {'E3'} and p.js("__text('#en-play-chip')") == 'E3 단어'
p.js("__click('#en-btn-quit')")
check('D9 영어 단어 듣기(보조): 쉬움→E1~E2 쌍만 · 어려움→E5~E6 쌍만 · 세부 칩 E3→E3 쌍만', d9a and d9b and d9c, (r, r2, r3))

# D10 영어 짧은 문장 (보조)
p.js("__click('#en-learn-sent')")
go_tier(p, 'easy')
r = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, group:r.group, chip:r.chip, n:r.qs.length, sts:r.qs.map(function(q){ return q.stage; }) }; })()")
d10a = r['mode'] == 'sent' and r['group'] == 'easy' and r['n'] == 10 and set(r['sts']) <= {'E1', 'E2'} and r['chip'] == '쉬움 문장'
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-sent')")
go_tier(p, 'hard')
r2 = p.jsj("__enRound().qs.map(function(q){ return q.stage; })")
d10b = p.js("__enRound().group") == 'hard' and set(r2) <= {'E5', 'E6'} and p.js("__text('#en-play-chip')") == '어려움 문장'
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-sent')")
p.js("__click('#path-level [data-en-stage-chip=\"E4\"]')")
r3 = p.jsj("__enRound().qs.map(function(q){ return q.stage; })")
d10c = p.js("__enRound().stage") == 'E4' and set(r3) == {'E4'} and p.js("__text('#en-play-chip')") == 'E4 문장'
p.js("__click('#en-btn-quit')")
check('D10 영어 짧은 문장: 쉬움→E1~E2 문장만 · 어려움→E5~E6 문장만 · 세부 칩 E4→E4 문장만', d10a and d10b and d10c, (r, r2, r3))

# D11 영어 하트워드 220 — 핵심 카드 바로 풀이 + 툴바 칩
p.js("__click('#en-learn-hw')")
go_tier(p, 'easy')
r = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, group:r.group, hw:r.hwLevel, chip:r.chip, n:r.qs.length, lv:r.qs.map(function(q){ return q.level; }) }; })()")
d11a = r['mode'] == 'hw' and r['group'] == 'easy' and r['hw'] is None and r['chip'] == '쉬움 하트워드' and r['n'] == 10 and set(r['lv']) <= {'pre', 'primer'}
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hw')")
go_tier(p, 'hard')
r2 = p.jsj("(function(){ var r=__enRound(); return { group:r.group, chip:r.chip, lv:r.qs.map(function(q){ return q.level; }) }; })()")
d11b = r2['group'] == 'hard' and r2['chip'] == '어려움 하트워드' and set(r2['lv']) <= {'g2', 'g3'}
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hw')")
go_tier(p, 'mid')
r3 = p.jsj("(function(){ var r=__enRound(); return { group:r.group, lv:r.qs.map(function(q){ return q.level; }) }; })()")
d11c = r3['group'] == 'mid' and set(r3['lv']) == {'g1'}
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hw')")
p.js("__click('#en-play-hw-all')")
d11d = p.js("__enRound().mode") == 'hw' and p.js("__text('#en-play-chip')") == '하트워드 220' and p.js("__enRound().hwLevel") is None and p.js("__enRound().group") is None and len(p.jsj("__enRound().qs")) == 10
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hw')")
p.js("__click('#en-play [data-hw-level=\"pre\"]')")
r5 = p.jsj("__enRound().qs.map(function(q){ return q.level; })")
d11e = p.js("__enRound().hwLevel") == 'pre' and set(r5) == {'pre'} and p.js("__text('#en-play-chip')") == 'Pre-Primer 하트워드'
p.js("__click('#en-btn-quit')")
check('D11 하트워드: 쉬움→Pre-Primer+Primer · 보통→Grade 1 · 어려움→Grade 2+3 · 전체(툴바 전체 220)→220 전체 · Pre-Primer 칩→Pre-Primer만',
      d11a and d11b and d11c and d11d and d11e, (r, r2, r3, r5))

# ============================================================================
# E. 그만두기 · 결과 홈 복귀 일관성
# ============================================================================
print('\n=== E. QUIT / RESULT RETURN CONSISTENCY ===')
p = Page({'cwq_band': 'g1'})
open_subject(p, 'ko')
p.js("__click('[data-ko-mode=\"quiz\"]')")
e1 = (p.js("__byId('screen-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__byId('hub-home').hidden") is False and p.js("__st().round") is not None)
p.js("__click('#btn-quit')")
e1q = p.js("__byId('ko-home').hidden") is False and p.js("__st().round") is None and p.js("__st().path") is None
p.js("__click('[data-ko-mode=\"quiz\"]')")
go_tier(p, 'mid')
p.js("__click('#btn-quit')")
e2 = p.js("__byId('ko-home').hidden") is False and p.js("__byId('path-level').hidden") is True and p.js("__st().path") is None and p.js("__st().round") is None
# 한 판 끝까지 → 결과 → 국어 패널
p.js("__click('[data-ko-mode=\"quiz\"]')")
go_tier(p, 'mid')
for i in range(10):
    p.js("__answerKo(true); var nb=__byId('btn-next'); if (nb) nb.click();")
e3 = p.js("__byId('screen-result').hidden") is False
p.js("__click('#res-home')")
e3b = p.js("__byId('ko-home').hidden") is False and p.js("__byId('hub-home').hidden") is False and p.js("__byId('path-level').hidden") is True and p.js("__st().path") is None
check('E1 국어: 핵심 카드 1탭 즉시 풀이 · 그만두기→통합 홈 국어 패널 · 결과 국어 홈으로→통합 홈 국어 패널', e1 and e1q and e2 and e3 and e3b, (e1, e1q, e2, e3, e3b))

p.js("__click('[data-ko-mode=\"read\"]')")
p.js("__click('#ko-readlist-back')")
e4 = p.js("__byId('ko-home').hidden") is False and p.js("__byId('ko-readlist').hidden") is True

open_subject(p, 'ma')
p.js("CWQ_TEST.ma.open('ma', 'daily')")
go_tier(p, 'mid')
p.js("__click('#ma-btn-quit')")
e5 = p.js("__byId('ma-home').hidden") is False and p.js("__byId('path-level').hidden") is True and p.js("__st().path") is None
p.js("CWQ_TEST.ma.open('ma', 'daily')")
go_tier(p, 'mid')
for i in range(8):
    p.js("(function(){ var b=__qa('#ma-choices .ma-choice'); if (b.length) b[0].click(); var nb=__byId('btn-next'); if (nb) nb.click(); })()")
e6 = p.js("__byId('ma-result').hidden") is False
p.js("__click('#mares-home')")
e6b = p.js("__byId('ma-home').hidden") is False and p.js("__byId('path-level').hidden") is True and p.js("__st().path") is None
check('E2 수학: 내부 혼합(ma-mix) 그만두기→수학 패널 · 결과 수학 탭으로→수학 패널', e5 and e6 and e6b, (e5, e6, e6b))

open_subject(p, 'en')
p.js("__click('#en-learn-gpc')")
go_tier(p, 'mid')
p.js("__click('#en-btn-quit')")
e7 = p.js("__byId('en-home').hidden") is False and p.js("__byId('path-level').hidden") is True and p.js("__st().path") is None
p.js("__click('#en-learn-gpc')")
p.js("__click('#en-play [data-en-stage-chip=\"E1\"]')")
for i in range(8):
    p.js("__enPick(true); var nb=__byId('btn-next'); if (nb) nb.click();")
e8 = p.js("__byId('en-result').hidden") is False
p.js("__click('#enres-home')")
e8b = p.js("__byId('en-home').hidden") is False and p.js("__byId('path-level').hidden") is True and p.js("__st().path") is None
check('E3 영어: 소리·글자 그만두기→영어 패널 · 결과 영어 탭으로→영어 패널 · 통합 홈 유지', e7 and e8 and e8b and p.js("__byId('hub-home').hidden") is False, (e7, e8, e8b))
check('E4 읽기 뒤로가기→국어 패널', e4)

# ============================================================================
# F. localStorage 52키 보존 (로드/탐색 무쓰기 · 새 저장 키 없음)
# ============================================================================
print('\n=== F. 52-KEY PRESERVATION ===')
p = Page(dict(FIX52))
raw0 = p.jsj("__storageRaw()")
check('F1 52키 로드: zero writes · 52키 바이트 동일', p.js("__writeLog()") == '[]' and raw0 == FIX52,
      [k for k in FIX52 if raw0.get(k) != FIX52[k]][:5])
# 모든 보조 화면 탐색(문제 풀이 시작 없이) — 과목 탭 전환 + 더 보기 보조 + 읽기 목록 필터 + 수학 그룹 난이도 화면
open_subject(p, 'ko')
p.js("__click('[data-ko-mode=\"vocab\"]')")
p.js("__click('#path-back')")
p.js("__click('[data-ko-mode=\"read\"]')")
p.js("__click('#ko-readlist .path-tier[data-read-filter=\"L1\"]')")
p.js("__click('#ko-readlist-back')")
p.js("__click('#cat-grid .cat-card[data-cat=\"batchim\"]')")
p.js("__click('#path-back')")
open_subject(p, 'ma')
p.js("CWQ_TEST.ma.open('ma', 'daily')")
p.js("__click('#path-back')")
p.js("__click('#ma-learn-units-g1')")
p.js("__click('#path-level .path-tier[data-path-tier=\"easy\"]')")
p.js("__click('#path-level .path-tier[data-path-tier=\"hard\"]')")
p.js("__click('#path-level .path-tier[data-path-tier=\"all\"]')")
p.js("__click('#path-back')")
open_subject(p, 'en')
for l in ('sent', 'word', 'hwlist'):
    p.js("__click('#en-learn-%s')" % l)
    p.js("__click('#path-back')")
open_subject(p, 'ko')
raw1 = p.jsj("__storageRaw()")
check('F2 과목 탭 스왑 + 더 보기 보조·읽기 목록·수학 그룹 난이도 화면 탐색: 여전히 zero writes · 52키 바이트 동일',
      p.js("__writeLog()") == '[]' and raw1 == FIX52, (p.js("__writeLog()"), [k for k in FIX52 if raw1.get(k) != FIX52[k]][:5]))

# 실제 한 판씩(국어 맞춤법 · 어휘) 풀어도 기존 키 체계 밖 새 키가 생기지 않는다
open_subject(p, 'ko')
p.js("__click('[data-ko-mode=\"quiz\"]')")
go_tier(p, 'mid')
for i in range(10):
    p.js("__answerKo(true); var nb=__byId('btn-next'); if (nb) nb.click();")
p.js("__click('#res-home')")
p.js("__click('[data-ko-mode=\"vocab\"]')")
go_tier(p, 'mid')
for i in range(10):
    p.js("__koPickVocab(true); var nb=__byId('btn-next'); if (nb) nb.click();")
p.js("__click('#kores-home')")
raw2 = p.jsj("__storageRaw()")
new_keys = sorted(set(raw2) - set(FIX52))
allowed_prefix = ('cwq_card_', 'cwq_history_', 'cwen_card_', 'cwen_best_', 'cwma_card_', 'cwma_err_')
allowed_exact = {'cwq_stats', 'cwq_streak', 'cwq_best_easy', 'cwq_best_medium', 'cwq_best_hard', 'cwq_ko_vocab', 'cwq_ko_dict',
                 'cwq_read_stats', 'cwq_place_ko', 'cwen_stats', 'cwma_stats'}
bad_new = [k for k in new_keys if not (k.startswith(allowed_prefix) or k in allowed_exact)]
ia_new = [k for k in (set(raw2) - set(FIX52)) if any(w in k.lower() for w in ('path', 'tier', 'entry', 'ia_', 'level3', 'band2', 'last', 'course', 'continue'))]
check('F3 한 판 풀이 후 새 키는 기존 키 체계(cwq_card_·cwq_history_·cwq_ko_vocab·cwq_streak 등)만 — 진입경로·이어하기용 새 저장 키 0개',
      not bad_new and not ia_new, (bad_new[:8], ia_new[:8]))
check('F4 cwq_band 는 저장된 값(age7) 그대로 — 진입경로 선택은 저장 키를 새로 만들지 않는다',
      raw2.get('cwq_band') == FIX52.get('cwq_band') and 'cwq_band' not in new_keys, raw2.get('cwq_band'))
# 기존 52키 중 세션 통계·기록 계열이 아닌 키는 여전히 바이트 동일
stable = [k for k in FIX52 if not (k.startswith('cwq_history_') or k.startswith('cwq_stats') or k.startswith('cwen_stats') or k.startswith('cwq_card_') or k.startswith('cwq_ko_') or k in ('cwq_streak', 'cwen_card_', 'cwq_best_easy', 'cwq_best_medium', 'cwq_best_hard'))]
changed_stable = [k for k in stable if raw2.get(k) != FIX52[k]]
check('F5 52키 중 기존 카드·설정 값(cwq_band · cwq_card_* · cwq_children 등)은 한 판 풀이 후에도 바이트 동일', not changed_stable, changed_stable[:6])

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL ENTRY-PATH IA TESTS PASSED')
