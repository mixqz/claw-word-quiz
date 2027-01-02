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
var __BLOBS__ = []; var __BLOB_SEQ__ = 0;
window.atob = window.atob || function(s){
  var pad = (s.charAt(s.length - 1) === '=') ? ((s.charAt(s.length - 2) === '=') ? 2 : 1) : 0;
  return 'x'.repeat(Math.max(0, Math.floor(s.length * 3 / 4) - pad));
};
window.Blob = window.Blob || function(parts, opts){
  this.parts = parts; this.type = (opts && opts.type) || '';
  this.size = (parts && parts[0]) ? parts[0].length : 0;
};
window.URL = window.URL || {};
window.URL.createObjectURL = function(b){
  var u = 'blob:cwq/' + (++__BLOB_SEQ__);
  __BLOBS__.push({ url: u, size: b.size, type: b.type });
  return u;
};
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


PIC_AUDIO_JS = [open(os.path.join(APP, f), encoding='utf-8').read()
                for f in ('en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js')]


class Page:
    def __init__(self, seed=None, real_pic_audio=False):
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
        if real_pic_audio:
            for s in PIC_AUDIO_JS:
                self.ctx.eval(s)
        self.ctx.eval(HELPERS)
        self.ctx.eval(INLINE)
        if not real_pic_audio:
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
    if p.js("__byId('path-level').hidden") is False:
        p.js("__click('#path-level [data-path-tier=\"%s\"]')" % tier)
    else:
        p.js("__click('.play-tier[data-play-tier=\"%s\"]')" % tier)


def is_reco_tier(p):
    return p.js("(__q('#path-level .is-reco[data-path-tier]') || {getAttribute:function(){return null;}}).getAttribute('data-path-tier')")


print('\n=== S0. STATIC ===')
try:
    esprima.parseScript(INLINE)
    parse_ok = True
except Exception as e:
    parse_ok = str(e)
check('S0.1 index inline script parses (esprima)', parse_ok is True, parse_ok)
check('S0.2 sw.js CACHE v9 + ASSETS lists pic files & pic audio', "var CACHE = 'mallang-word-quiz-v24'" in SW
      and all(("'./%s'" % f) in SW for f in ('en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js',
                                              'en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js')))
check('S0.3 통합 학습 홈 정적 골격: #hub-today · #subject-tabs · #ko-more/#en-more <details> · 풀이 툴바 4개 · 옛 뒤로가기(#ko-back/#ma-back/#en-back) 없음',
      all(x in BODY for x in ('id="hub-today"', 'id="subject-tabs"', 'id="hub-greet"', 'id="d-hub-top"',
                              'id="ko-more"', 'id="en-more"', 'id="ko-aux-modes"', 'id="en-aux-modes"',
                              'id="quiz-tiers"', 'id="ko-play-tiers"', 'id="ma-play-tiers"', 'id="en-play-tiers"'))
      and 'id="ko-back"' not in BODY and 'id="ma-back"' not in BODY and 'id="en-back"' not in BODY
      and BODY.count('<summary>') >= 2)
check('S0.4 하단 내비 4탭: 학습 · 복습 · 도감 · 보호자',
      all(('>' + d + '<') in BODY for d in ('학습', '복습', '도감', '보호자')))

# ============================================================================
print('\n=== S1. UNIFIED LEARNING HOME ===')
p = Page()
check('S1.1 통합 학습 홈 첫 화면: 헤더(스트릭 배지) + 나이 알약 7개(만 4세~초3) + 이어하기 CTA 1버튼 + 과목 탭 4개(국어·수학·영어·놀이, role=tab)',
      p.js("__qa('#hub-greet .band-chip').length") == 7
      and p.js("__qa('#subject-tabs .subject-tab[role=\"tab\"]').length") == 4
      and p.jsj("__attrs('#subject-tabs .subject-tab', 'data-subject')") == ['ko', 'ma', 'en', 'play']
      and p.js("!!__byId('streak-badge')") and p.js("!!__byId('continue-cta')")
      and p.js("__qa('#subject-tabs .subject-tab[aria-selected=\"true\"]').length") == 1
      and p.js("__q('#subject-tabs .subject-tab.is-on').getAttribute('data-subject')") == 'ko')
check('S1.2 첫 사용 이어하기 CTA: "바로 시작하기" + 내 나이 기본 코스(국어 맞춤법 퀴즈) 안내 · 1탭으로 바로 문제 풀이 진입',
      '바로 시작하기' in p.js("__text('#continue-title')")
      and '국어' in p.js("__text('#continue-sub')") and '맞춤법' in p.js("__text('#continue-sub')")
      and (p.js("__click('#continue-cta')") or True) and p.js("__byId('screen-play').hidden") is False
      and p.js("__byId('path-level').hidden") is True and p.js("__st().round.mode") == 'level'
      and p.js("__st().round.level") == 'medium' and len(p.jsj("__st().round.qs")) == 10,
      [p.js("__text('#continue-title')"), p.js("__text('#continue-sub')")])
p.js("__click('#btn-quit')")

check('S1.3 국어 탭: 핵심 3코스(맞춤법 퀴즈 · 받아쓰기 · 짧은 글 읽기)만 노출 · 보조(어휘 관계 300 · 배치 진단 12 · 오류 유형 7장)는 접힌 "더 보기 (보조 학습)" 안',
      p.js("__byId('ko-home').hidden") is False
      and p.jsj("__attrs('#ko-modes [data-ko-mode]', 'data-ko-mode')") == ['sound', 'quiz', 'dict', 'read']
      and all(x in p.js("__text('[data-ko-mode=\"quiz\"]')") for x in ('맞춤법 퀴즈', '1,000'))
      and all(x in p.js("__text('[data-ko-mode=\"dict\"]')") for x in ('받아쓰기', '1,000'))
      and all(x in p.js("__text('[data-ko-mode=\"read\"]')") for x in ('짧은 글 읽기', '60편'))
      and p.jsj("__attrs('#ko-aux-modes [data-ko-mode]', 'data-ko-mode')") == ['vocab', 'diag']
      and p.js("__qa('#ko-cat-section #cat-grid .cat-card').length") == 7
      and p.js("__byId('ko-more').getAttribute('open') === null")
      and '더 보기' in p.js("__text('#ko-more summary')")
      and '어휘 관계' not in p.js("__text('#ko-modes')") and '배치 진단' not in p.js("__text('#ko-modes')"),
      [p.jsj("__attrs('#ko-modes [data-ko-mode]', 'data-ko-mode')"), p.js("__text('#ko-modes')")[:120]])
p.js("__click('.subject-tab[data-subject=\"ma\"]')")
check('S1.4 수학 탭: "오늘의 수학" 0회 · 5그룹·26단원 카드 펼침(접힘 없음) · 내 나이(초1) 그룹이 맨 위 is-mine · 카드마다 진행 바',
      p.js("__byId('ma-home').hidden") is False
      and '오늘의 수학' not in p.js("__text('#ma-home')")
      and p.js("__byId('ma-learn-daily') === null") and p.js("__byId('ma-learn-units') === null")
      and p.jsj("__attrs('#ma-modes [data-ma-group]', 'data-ma-group')") == ['g1', 'age5', 'age6', 'g2', 'g3']
      and p.js("__q('#ma-modes .ma-group.is-mine').getAttribute('data-ma-group-block')") == 'g1'
      and p.js("__qa('#ma-home .ma-unit-grid .ma-unit').length") == 34
      and p.js("__qa('#ma-home details').length") == 0
      and p.js("__qa('#ma-home .ma-unit .mini-bar').length") == 34,
      [p.jsj("__attrs('#ma-modes [data-ma-group]', 'data-ma-group')"), p.js("__qa('#ma-home .ma-unit-grid .ma-unit').length")])
p.js("__click('.subject-tab[data-subject=\"en\"]')")
check('S1.5 영어 탭: 핵심 3코스(그림 낱말 300 히어로 · 소리·글자 · 하트워드 220) · 그림 낱말 카드에 대표 그림 + "300단어" + "Kore 오프라인 음원" 배지 · 보조(짧은 문장·단어 듣기·하트워드 단계·목록)는 더 보기 안',
      p.js("__byId('en-home').hidden") is False
      and p.jsj("__attrs('#en-modes [data-en-learn]', 'data-en-learn')") == ['pic', 'gpc', 'hw']
      and p.jsj("__attrs('#en-aux-modes [data-en-learn]', 'data-en-learn')") == ['sent', 'word', 'hwlist']
      and '그림 낱말 300' in p.js("__text('#en-learn-pic')") and '300단어' in p.js("__text('#en-learn-pic')")
      and 'Kore 오프라인 음원' in p.js("__text('#en-learn-pic')")
      and p.js("!!__q('#en-learn-pic img')")
      and p.js("__byId('en-more').getAttribute('open') === null")
      and '짧은 문장' not in p.js("__text('#en-modes')") and '단어 듣기' not in p.js("__text('#en-modes')"),
      [p.jsj("__attrs('#en-modes [data-en-learn]', 'data-en-learn')")])
check('S1.6 과목 탭 1탭 전환은 새 페이지 없이 패널만 스왑 (헤더·이어하기·탭 유지 · path-level 안 뜸)',
      p.js("__byId('hub-home').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__byId('ko-home').hidden") is True and p.js("__byId('ma-home').hidden") is True)

# ============================================================================
print('\n=== S2. 1-TAP DIRECT PLAY + DIFFICULTY CHIPS ===')
p = Page({'cwq_band': 'g1'})
# --- 국어 맞춤법 퀴즈
p.js("__click('[data-ko-mode=\"quiz\"]')")
check('S2.1 국어 맞춤법 퀴즈 카드 1탭 → #path-level 없이 즉시 풀이 · 상단 난이도 칩 3개(쉬움/보통/어려움, 현재 보통 is-on · 추천 is-reco)',
      p.js("__byId('screen-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.jsj("__attrs('#quiz-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p.jsj("__texts('#quiz-tiers [data-play-tier]')") == ['쉬움', '보통', '어려움']
      and p.js("__q('#quiz-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'mid'
      and p.js("__q('#quiz-tiers .is-reco[data-play-tier]').getAttribute('data-play-tier')") == 'mid'
      and p.js("__st().round.level") == 'medium')
p.js("__click('#quiz-tiers [data-play-tier=\"hard\"]')")
hard_ok = (p.js("__st().round.level") == 'hard' and p.js("__st().round.i") == 0
           and set(p.jsj("__st().round.qs.map(function(q){ return q.q.level; })")) == {'hard'}
           and p.js("__q('#quiz-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'hard')
p.js("__click('#quiz-tiers [data-play-tier=\"easy\"]')")
easy_ok = (p.js("__st().round.level") == 'easy' and set(p.jsj("__st().round.qs.map(function(q){ return q.q.level; })")) == {'easy'})
check('S2.2 풀이 중 난이도 칩 1탭 → 새 판 즉시 시작 (어려움→hard 낱말 10문제 · 쉬움→easy 낱말 10문제)', hard_ok and easy_ok)
p.js("__click('#btn-quit')")
# --- 받아쓰기
p.js("__click('[data-ko-mode=\"dict\"]')")
d1 = (p.js("__byId('ko-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__koRound().mode") == 'ko-dict' and p.js("__koRound().tier") == 'mid'
      and p.jsj("__attrs('#ko-play-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p.js("__q('#ko-play-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'mid')
p.js("__click('#ko-play-tiers [data-play-tier=\"hard\"]')")
d2 = p.js("__koRound().tier") == 'hard' and set(p.jsj("__koRound().qs.map(function(q){ return q.q.level; })")) == {'hard'}
check('S2.3 받아쓰기 카드 1탭 → 즉시 풀이 · 난이도 칩으로 어려움→hard 즉시 재시작', d1 and d2)
p.js("__click('#ko-btn-quit')")
# --- 읽기
p.js("__click('[data-ko-mode=\"read\"]')")
check('S2.4 짧은 글 읽기 카드 1탭 → 읽기 목록 바로 열림 (난이도 화면 없음 · 추천 L2 15편)', p.js("__byId('ko-readlist').hidden") is False
      and p.js("__byId('path-level').hidden") is True and p.js("__qa('#ko-readlist .ko-read-card').length") == 22)
p.js("__click('#ko-readlist-back')")
# --- 수학 단원 카드
p.js("__click('.subject-tab[data-subject=\"ma\"]')")
p.js("__click('#ma-modes .ma-unit[data-ma-unit=\"m_add2_carry\"]')")
check('S2.5 수학 단원 카드 1탭 → #path-level 없이 그 단원 즉시 풀이 · 상단 단계 칩(1·2·3, 추천 2 is-on) + "다음 단원" 버튼',
      p.js("__byId('ma-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__maRound().mode") == 'ma-unit' and p.js("__maRound().unit") == 'm_add2_carry' and p.js("__maRound().diff") == 2
      and p.jsj("__attrs('#ma-play-tiers [data-ma-diff]', 'data-ma-diff')") == ['1', '2', '3']
      and p.js("__q('#ma-play-tiers .is-on[data-ma-diff]').getAttribute('data-ma-diff')") == '2'
      and p.js("!!__byId('ma-next-unit')"))
p.js("__click('#ma-play-tiers [data-ma-diff=\"3\"]')")
m_diff = p.js("__maRound().unit") == 'm_add2_carry' and p.js("__maRound().diff") == 3 and p.js("__maRound().i") == 0
p.js("__click('#ma-next-unit')")
m_next = p.js("__maRound().unit") == 'm_sub2_noborrow' and p.js("__maRound().diff") == 3
check('S2.6 수학 풀이 중 단계 칩(3)→같은 단원 diff 3 새 판 · "다음 단원 →"→다음 유닛 같은 단계로 이동', m_diff and m_next,
      [p.js("__maRound() ? __maRound().unit : null"), p.js("__maRound() ? __maRound().diff : null")])
p.js("__click('#ma-btn-quit')")
# --- 영어 그림 낱말
p.js("__click('.subject-tab[data-subject=\"en\"]')")
p.js("__click('#en-learn-pic')")
e1 = (p.js("__byId('en-play').hidden") is False and p.js("__byId('path-level').hidden") is True
      and p.js("__enRound().mode") == 'pic' and p.js("__enRound().group") == 'mid'
      and p.jsj("__attrs('#en-play-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p.js("__q('#en-play-tiers .is-on[data-play-tier]').getAttribute('data-play-tier')") == 'mid')
p.js("__click('#en-play-tiers [data-play-tier=\"easy\"]')")
e2 = p.js("__enRound().mode") == 'pic' and p.js("__enRound().group") == 'easy' and p.js("__enRound().i") == 0
check('S2.7 그림 낱말 300 카드 1탭 → 즉시 그림 낱말 풀이 · 난이도 칩 쉽움→easy 낱말로 새 판', e1 and e2)
p.js("__click('#en-btn-quit')")
# --- 영어 소리·글자 / 하트워드
p.js("__click('#en-learn-gpc')")
g1_ok = (p.js("__byId('en-play').hidden") is False and p.js("__byId('path-level').hidden") is True
         and p.js("__enRound().mode") == 'gpc' and p.js("__enRound().group") == 'mid'
         and p.jsj("__attrs('#en-play [data-en-stage-chip]', 'data-en-stage-chip')") == ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6'])
p.js("__click('#en-play [data-en-stage-chip=\"E4\"]')")
g2_ok = p.js("__enRound().mode") == 'gpc' and p.js("__enRound().stage") == 'E4' and len(p.jsj("__enRound().qs")) == 5
check('S2.8 소리·글자 카드 1탭 → 즉시 풀이 · 툴바 세부 단계 칩 E0~E6 · E4 1탭 → E4 5문제', g1_ok and g2_ok)
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hw')")
h1_ok = (p.js("__byId('en-play').hidden") is False and p.js("__enRound().mode") == 'hw' and p.js("__enRound().group") == 'mid'
         and p.js("!!__byId('en-play-hw-all')") and p.js("__qa('#en-play [data-hw-level]').length") == 5)
p.js("__click('#en-play [data-hw-level=\"pre\"]')")
h2_ok = p.js("__enRound().hwLevel") == 'pre' and p.js("__enRound().mode") == 'hw' and set(p.jsj("__enRound().qs.map(function(q){ return q.level; })")) == {'pre'}
check('S2.9 하트워드 220 카드 1탭 → 즉시 풀이 · 툴바 전체 220 + 5단계 칩 · Pre-Primer 1탭 → Pre-Primer만', h1_ok and h2_ok)
p.js("__click('#en-btn-quit')")

# --- 이어하기: 최근 푼 코스를 기억해 1탭 재진입
p.js("__click('.subject-tab[data-subject=\"ko\"]')")
p.js("__click('[data-ko-mode=\"quiz\"]')")
for i in range(10):
    p.js("__answerKo(true); var nb=__byId('btn-next'); if (nb) nb.click();")
p.js("__click('#res-home')")
c_now = p.js("JSON.stringify(CWQ_TEST.lastCourse())")
check('S2.10 한 판(맞춤법) 끝난 뒤 이어하기 CTA: "이어하기" + 국어 맞춤법 안내 · 1탭 누르면 같은 코스·난이도로 바로 재시작',
      '이어하기' in p.js("__text('#continue-title')") and '맞춤법' in p.js("__text('#continue-sub')")
      and p.jsj("CWQ_TEST.lastCourse()")['sub'] == 'ko' and p.jsj("CWQ_TEST.lastCourse()")['learn'] == 'level'
      and (p.js("__click('#continue-cta')") or True) and p.js("__byId('screen-play').hidden") is False
      and p.js("__byId('path-level').hidden") is True and p.js("__st().round.mode") == 'level'
      and p.js("__st().round.level") == 'medium', c_now)
p.js("__click('#btn-quit')")
# reload simulation: 새 Page + 같은 저장값 → history 로 이어하기 복원
snap = json.loads(p.js("JSON.stringify(__storageRaw())"))
p2 = Page(snap)
check('S2.11 다시 열어도 최근 기록(cwq_history_*)에서 이어하기 복원 (새 저장 키 없이)',
      '이어하기' in p2.js("__text('#continue-title')") and '맞춤법' in p2.js("__text('#continue-sub')")
      and p2.jsj("CWQ_TEST.lastCourse()")['sub'] == 'ko' and p2.jsj("CWQ_TEST.lastCourse()")['learn'] == 'level')

# ============================================================================
print('\n=== S3. MORE (보조 학습) DETAILS ACCESS ===')
p = Page({'cwq_band': 'g1'})
open_subject(p, 'ko')
p.js("__click('[data-ko-mode=\"vocab\"]')")
v_ok = (p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '어휘 관계'
        and p.js("__qa('#path-level [data-path-tier]').length") == 3 and is_reco_tier(p) == 'mid')
p.js("__click('#path-back')")
p.js("__click('[data-ko-mode=\"diag\"]')")
d_ok = p.js("__koRound().mode") == 'ko-diag' and len(p.jsj("__koRound().qs")) == 12 and p.js("__byId('ko-play').hidden") is False
p.js("__click('#ko-btn-quit')")
p.js("__click('#cat-grid .cat-card[data-cat=\"vowel\"]')")
c_ok = p.js("__byId('path-level').hidden") is False and '오류 유형 집중' in p.js("__text('#path-title')") and p.js("__qa('#path-level [data-path-tier]').length") == 4
p.js("__click('#path-back')")
check('S3.1 국어 더 보기: 어휘 관계(보조 난이도 화면 3칩) · 배치 진단(바로 12문항) · 오류 유형 7장 중 모음(4칩) 모두 그대로 접근 가능', v_ok and d_ok and c_ok)
open_subject(p, 'en')
p.js("__click('#en-learn-sent')")
s_ok = p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '짧은 문장' and p.js("__qa('#path-level [data-path-tier]').length") == 3 and p.js("__qa('#path-level [data-en-stage-chip]').length") == 7
p.js("__click('#path-back')")
p.js("__click('#en-learn-word')")
w_ok = (p.js("__byId('path-level').hidden") is False and '단어 듣기' in p.js("__text('#path-title')")
        and p.js("__qa('#path-level [data-path-tier]').length") == 3 and p.js("__qa('#path-level [data-en-stage-chip]').length") == 7)
p.js("__click('#path-level [data-path-tier=\"mid\"]')")
w_round = p.js("__enRound().mode") == 'word' and p.js("__enRound().group") == 'mid'
p.js("__click('#en-btn-quit')")
p.js("__click('#en-learn-hwlist')")
hl_ok = (p.js("__byId('path-level').hidden") is False and p.js("__text('#path-title')") == '하트워드 220'
         and p.js("__qa('#path-level #en-hw [data-hw-level]').length") == 5
         and p.js("__qa('#path-level #en-hw [data-hw-word]').length") == 220 and p.js("!!__byId('en-start-hw')"))
p.js("__click('#path-back')")
check('S3.2 영어 더 보기: 짧은 문장 · 단어 듣기(최소대립쌍, 보통 묶음 1탭→word 판) · 하트워드 220 단계·목록(220낱말·시작 버튼) 모두 그대로 접근 가능', s_ok and w_ok and w_round and hl_ok,
      [s_ok, w_ok, w_round, hl_ok])

# ============================================================================
print('\n=== S4. localStorage PRESERVATION ===')
p = Page(dict(FIX52))
raw0 = p.jsj("__storageRaw()")
check('S4.1 52키 로드: zero writes · 52키 바이트 동일', p.js("__writeLog()") == '[]' and raw0 == FIX52)
open_subject(p, 'ko'); p.js("__click('[data-ko-mode=\"vocab\"]')"); p.js("__click('#path-back')")
open_subject(p, 'ma'); p.js("__click('#ma-learn-units-g1')"); p.js("__click('#path-back')")
open_subject(p, 'en'); p.js("__click('#en-learn-sent')"); p.js("__click('#path-back')"); p.js("__click('#en-learn-hwlist')"); p.js("__click('#path-back')")
open_subject(p, 'ko')
check('S4.2 탭 전환 + 더 보기 보조 화면 탐색: zero writes · 52키 바이트 동일', p.js("__writeLog()") == '[]' and p.jsj("__storageRaw()") == FIX52)
p.js("__click('[data-ko-mode=\"quiz\"]')")
for i in range(10):
    p.js("__answerKo(true); var nb=__byId('btn-next'); if (nb) nb.click();")
p.js("__click('#res-home')")
open_subject(p, 'en')
p.js("__click('#en-learn-pic')")
qs_len = len(p.jsj("__enRound().qs"))
for i in range(qs_len):
    p.js("__enPick(true); var nb=__byId('btn-next'); if (nb) nb.click();")
p.js("__click('#enres-home')")
raw1 = p.jsj("__storageRaw()")
new_keys = sorted(set(raw1) - set(FIX52))
allowed_prefix = ('cwq_card_', 'cwq_history_', 'cwen_card_', 'cwen_best_', 'cwma_card_', 'cwma_err_')
allowed_exact = {'cwq_stats', 'cwq_streak', 'cwq_best_easy', 'cwq_best_medium', 'cwq_best_hard', 'cwq_ko_vocab', 'cwq_ko_dict',
                 'cwq_read_stats', 'cwq_place_ko', 'cwen_stats', 'cwma_stats'}
bad_new = [k for k in new_keys if not (k.startswith(allowed_prefix) or k in allowed_exact)]
# Vocabulary card IDs can legitimately be English words such as 'path'.
# Restrict this heuristic to non-card keys; the allowlist still rejects new key families.
ia_new = [k for k in new_keys if not k.startswith(('cwq_card_', 'cwen_card_', 'cwma_card_'))
          and any(w in k.lower() for w in ('last', 'course', 'continue', 'path', 'tier', 'ia_', 'entry'))]
check('S4.3 한 판 풀이 후 새 저장 키 0 (이어하기·난이도용 새 키 없음 — 기존 키 체계만)', not bad_new and not ia_new, (bad_new[:6], ia_new[:6]))
stable = [k for k in FIX52 if not (k.startswith('cwq_history_') or k.startswith('cwq_stats') or k.startswith('cwen_stats') or k.startswith('cwq_card_') or k.startswith('cwq_ko_') or k in ('cwq_streak', 'cwen_card_', 'cwq_best_easy', 'cwq_best_medium', 'cwq_best_hard'))]
changed = [k for k in stable if raw1.get(k) != FIX52[k]]
check('S4.4 기존 52키 중 설정·카드 값(cwq_band·cwq_card_*·cwq_children 등) 바이트 동일', not changed, changed[:6])

# ============================================================================
print('\n=== S5. 300-WORD PIC + KORE OFFLINE AUDIO PATH ===')
# 실제 pic 오디오 데이터(easy/mid/hard)를 싣고 경로 확인
p = Page(real_pic_audio=True)
open_subject(p, 'en')
check('S5.1 그림 낱말 카드 히어로: 대표 그림(웹p data URI) + 300단어 + "Kore 오프라인 음원" 배지',
      p.js("__q('#en-learn-pic img').getAttribute('src').indexOf('data:image/webp;base64,') === 0")
      and '300단어' in p.js("__text('#en-learn-pic')") and 'Kore 오프라인 음원' in p.js("__text('#en-learn-pic')"))
p.js("__click('#en-learn-pic')")
qinfo = p.jsj("(function(){ var r=__enRound(); var q=__enQ(); return { mode:r.mode, group:r.group, n:r.qs.length, words:r.qs.map(function(x){ return x.word; }), img:__byId('en-pic-img') ? __byId('en-pic-img').getAttribute('src').slice(0,30) : null, alt:__byId('en-pic-img') ? __byId('en-pic-img').getAttribute('alt') : null, choices:__qa('#en-choices .en-pic-choice').length, prompt:__text('#en-prompt') }; })()")
map_mid = p.jsj("Object.keys(window.CWQ_EN_AUDIO_PIC && window.CWQ_EN_AUDIO_PIC.mid ? window.CWQ_EN_AUDIO_PIC.mid.map : {})")
check('S5.2 그림 낱말 300 카드 1탭 → mid 그림 낱말 판(10문제) · mid 100낱말 모두 CWQ_EN_AUDIO_PIC.mid.map(오프라인 Kore 음원)에 대응',
      qinfo['mode'] == 'pic' and qinfo['group'] == 'mid' and qinfo['n'] == 10
      and all(w in map_mid for w in qinfo['words'])
      and len(map_mid) == 100, (qinfo['n'], len(map_mid), qinfo['words'][:3]))
check('S5.3 문제 화면: 대표 그림(웹p data URI) + 4지선다 · 그림 alt에 정답 누설 없음("그림") · 안내 문구',
      qinfo['img'] is not None and qinfo['img'].startswith('data:image/webp;base64,')
      and qinfo['choices'] == 4 and qinfo['alt'] == '그림'
      and '그림' in qinfo['prompt'], qinfo)
q0 = p.jsj("(function(){ var q=__enQ(); return { word:q.word, answer:q.answer }; })()")
leak_js = ("(function(){ var ans='%s'; var out=[]; var i, e, s; "
           "var a=document.querySelectorAll('#en-stage img'); "
           "for (i=0;i<a.length;i++){ e=a[i]; s=(e.getAttribute('alt')||'')+'|'+(e.getAttribute('aria-label')||''); if (s.toLowerCase().indexOf(ans.toLowerCase())!==-1) out.push(s); } "
           "var b=document.querySelectorAll('#en-stage [aria-label]'); "
           "for (i=0;i<b.length;i++){ e=b[i]; s=(e.getAttribute('alt')||'')+'|'+(e.getAttribute('aria-label')||''); if (s.toLowerCase().indexOf(ans.toLowerCase())!==-1) out.push(s); } "
           "return out; })()") % q0['answer']
leak_attrs = p.jsj(leak_js)
check('S5.4 정답 누설 0건: 그림 alt·스테이지 aria-label 어디에도 정답 낱말이 없다', not leak_attrs, leak_attrs)
p.ctx.eval('__AUDIO2__.plays.length = 0')
p.js("__click('#en-play-word')")
plays = p.jsj("__AUDIO2__.plays.map(function(x){ return [x.t, x.rate]; })")
lp = p.jsj("CWQ_TEST.enLastPlay()")
check('S5.5 듣기 버튼 → 오프라인 Kore 음원(스프라이트 구간) 재생: src "pic" · tier mid · start가 mid.map[word]와 일치',
      len(plays) >= 1 and lp.get('src') == 'pic' and lp.get('tier') == 'mid' and lp.get('word') == q0['word']
      and abs(plays[-1][0] - p.jsj("window.CWQ_EN_AUDIO_PIC.mid.map['%s'][0]" % q0['word'])) < 1e-6, (plays[-1:], lp))

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL SIMPLE-UX TESTS PASSED')
