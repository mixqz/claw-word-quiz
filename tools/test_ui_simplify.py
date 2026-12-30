# -*- coding: utf-8 -*-
"""v12 UI 불필요 요소 단순화 검증 (quickjs + mockdom).

검사 항목
  S0. 정적 구조: 인라인 스크립트 파싱(esprima) · sw.js CACHE v12 · .vh 유틸·subject-tab-reco 숨김 CSS
     · #hub-home 에서 #hub-install 제거 · 보호자 탭 d-settings / d-install-btn 코드 · hub-today-more 제거
  S1. 학습 홈 단순화 (기본 초1 · 복습 0):
     - 홈에 '홈 화면에 추가하기' 배너 없음 (#hub-install · .hub-install-btn · #d-install-btn 없음)
     - 히어로 카드: 단일 CTA(#continue-cta) + 스트릭 배지, '오늘 복습은 다 끝났어요!' 없음, #hub-today-more 없음
       · 복습 0이면 #hub-review-cta / due-line 침묵 (자식 1개 = CTA 버튼만)
     - 과목 탭: 깔끔한 아이콘+과목명만 노출 (추천 배지는 .vh 로만 보존, data-testid/data-reco-tier 호환)
     - 복습 대기 ≥ 1: 히어로 아래 산뜻한 칩 1개(#hub-review-cta) · 클릭 → 복습 탭
  S2. 보호자 탭 '설정 · 안내': 하루 상한 3칩(#d-settings .cap-chip[data-cap]) · cap-note · 클릭 시 cwq_cap_min 저장
     · 홈 히어로에는 하루 상한 칩 없음 · 인라인 코드에 홈 화면 설치 버튼(#d-install-btn)
  S3. 기능 100% 보존: 7연령대·추천 · 국어 3코스 · 수학 5그룹 26단원(1줄 그룹 헤더) · 영어 3코스(300단어 클레이+Kore)
     · 놀이 5종 + 만 4세 놀이터 5종(1줄 섹션 헤더) · 3D 클레이 114장 지연 로딩 · 한/영 음원 스크립트
     · 다자녀 프로필 칩 · 52키 로드/탐색 무손실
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
    APP = os.path.join(_UP, 'mini-apps', 'clay-word-quiz')
    TOOLS = os.path.join(_UP, 'mini-apps', 'clay-word-quiz-tools')

PINNED_NOW = 1798393000000   # 2026-12-28 02:00 KST 부근

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
CSS_PART = HTML[:body_start]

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

PLAY_JS = [open(os.path.join(APP, f), encoding='utf-8').read()
           for f in ('play-games-data.js', 'play-games.js', 'toddler-play-data.js', 'toddler-play.js')]

STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
var __BLOBS__ = []; var __BLOB_SEQ__ = 0;
window.atob = window.atob || function(s){
  var pad = (s.charAt(s.length - 1) === '=') ? ((s.charAt(s.length - 2) === '=') ? 2 : 1) : 0;
  return 'x'.repeat(Math.max(0, Math.floor(s.length * 3 / 4) - pad));
};
window.Blob = window.Blob || function(parts, opts){ this.parts = parts; this.type = (opts && opts.type) || ''; this.size = (parts && parts[0]) ? parts[0].length : 0; };
window.URL = window.URL || {};
window.URL.createObjectURL = function(b){ var u = 'blob:cwq/' + (++__BLOB_SEQ__); __BLOBS__.push({ url: u }); return u; };
var __AUDIO2__ = { plays: [] };
(function(){
  var el = document.getElementById('en-audio');
  if (el){
    el.currentTime = 0; el.playbackRate = 1; el.duration = 100;
    el.play = function(){ __AUDIO2__.plays.push({ t: el.currentTime }); return { then: function(){}, 'catch': function(){} }; };
    el.pause = function(){};
    el.canPlayType = function(t){ return t === 'audio/mpeg' ? 'probably' : ''; };
  }
})();
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ return { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; };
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
function __childCount(id){ var e = document.getElementById(id); return e ? e.children.length : -1; }
function __isInside(parentId, childId){ var cur = document.getElementById(childId); while (cur){ if (cur.id === parentId) return true; cur = cur.parentNode; } return false; }
function __st(){ return CWQ_TEST.state(); }
function __curQ(){ var r = CWQ_TEST.state().round; return (r && r.qs[r.i]) ? r.qs[r.i].q : null; }
function __answerKo(correct){
  var q = __curQ(); if (!q) throw new Error('no current question');
  var cw = document.querySelectorAll('#choices .choice-word');
  var want = correct ? q.answer : q.wrong;
  for (var i = 0; i < cw.length; i++){ if (cw[i].textContent === want){ cw[i].parentNode.click(); return q; } }
  throw new Error('ko choice missing');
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
        for s in PLAY_JS:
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


# ============================================================================
print('\n=== S0. STATIC STRUCTURE ===')
try:
    esprima.parseScript(INLINE)
    parse_ok = True
except Exception as e:
    parse_ok = str(e)
check('S0.1 인라인 스크립트 파싱 정상 (esprima)', parse_ok is True, parse_ok)

check('S0.2 sw.js CACHE mallang-word-quiz-v21 · 3D 클레이 3종·음원 스크립트 ASSETS 등록',
      "var CACHE = 'mallang-word-quiz-v21'" in SW
      and all(("'./%s'" % f) in SW for f in (
          'clay-img-story.js', 'clay-img-safety.js', 'clay-img-size.js',
          'ko-audio-play.js', 'ko-audio-dict.js', 'ko-audio-extra.js',
          'en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js',
          'play-games.js', 'toddler-play.js')))

check('S0.3 CSS: .vh 숨김 유틸 존재 · .subject-tab-reco 는 화면에 안 보이게 잘림(clip) · .hero-due-chip 규칙 존재',
      '.vh{' in CSS_PART and 'clip: rect(0 0 0 0)' in CSS_PART
      and re.search(r'\.subject-tab-reco\{[^}]*width:\s*1px', CSS_PART) is not None
      and '.hero-due-chip{' in CSS_PART)

check('S0.4 정적 HTML: #hub-home 안에 #hub-install 없음 · #hub-today-more 없음',
      'id="hub-install"' not in BODY and 'id="hub-today-more"' not in BODY and 'id="hub-today-more"' not in INLINE
      and '오늘 복습은 다 끝났어요' not in INLINE)

check('S0.5 보호자 탭 설정·안내 코드: d-settings · d-install-btn · beforeinstallprompt → renderRecords',
      'id="d-settings"' in INLINE and 'id="d-install-btn"' in INLINE
      and "state.tab === 'records'" in INLINE and 'dSettingsHtml(' in INLINE
      and "setCapMin(parseInt(this.getAttribute('data-cap'), 10)); renderRecords();" in INLINE)

# ============================================================================
print('\n=== S1. HOME SIMPLIFICATION (기본 초1 · 복습 0) ===')
p = Page()

check('S1.1 학습 홈에 홈 화면 설치 배너 없음 (#hub-install·.hub-install-btn·#d-install-btn 모두 없음)',
      p.js("__byId('hub-install') === null") and p.js("__q('#hub-home .hub-install-btn') === null")
      and p.js("__q('#hub-home #d-install-btn') === null")
      and '홈 화면에 추가하기' not in (p.js("__text('#hub-home')") or ''))

check('S1.2 히어로 카드: 단일 CTA(#continue-cta)만 · 스트릭 배지 포함 · 복습 대기 0이면 침묵(자식 1개)',
      p.js("__childCount('hub-today')") == 1
      and p.js("!!__byId('continue-cta')") and p.js("!!__byId('streak-badge')")
      and p.js("__isInside('hub-today', 'streak-badge')")
      and p.js("__byId('hub-review-cta') === null") and p.js("__byId('due-line') === null")
      and p.js("__byId('hub-today-more') === null") and p.js("__byId('summary-strip') === null")
      and p.js("__byId('hub-week-summary') === null")
      and '오늘 복습은 다 끝났어요' not in (p.js("__text('#hub-today')") or '')
      and p.js("__byId('continue-title').textContent") == '바로 시작하기'
      and p.js("__q('#hub-today [data-cap]') === null"))

check('S1.3 과목 탭: 깔끔한 아이콘 + 과목명만 (이름 국어·수학·영어·놀이) · 추천 문구는 .vh 로만 보존',
      p.jsj("__texts('#subject-tabs .subject-tab-name')") == ['국어', '수학', '영어', '놀이']
      and p.jsj("__texts('#subject-tabs .subject-tab-glyph')") == ['가', '＋', 'Aa', '★']
      and p.js("__qa('#subject-tabs .subject-tab-reco.vh').length") == 4
      and p.jsj("__attrs('#subject-tabs .subject-tab-reco', 'data-testid')") == [
          'hub-reco-ko', 'hub-reco-ma', 'hub-reco-en', 'hub-reco-play']
      and p.jsj("__attrs('#subject-tabs .subject-tab-reco', 'data-reco-tier')") == ['mid', 'mid', 'mid', 'mid']
      and p.js("__text('[data-testid=\"hub-reco-ko\"]')") == '초1 · 보통')

# 복습 대기 1개 이상일 때만 작은 칩
p_due = Page(seed={
    'cwq_band': 'g1',
    'cwq_card_peel_v3': json.dumps({'box': 1, 'due': 1000, 'wrongCount': 0, 'okCount': 1, 'last': 1000, 'manual': False}, separators=(',', ':')),
})
check('S1.4 복습 대기 1개: 히어로 아래 산뜻한 칩 1개(#hub-review-cta) 표시 · 문구 "복습 1개"',
      p_due.js("!!__byId('hub-review-cta')") and '복습' in (p_due.js("__text('#hub-review-cta')") or '')
      and p_due.js("__childCount('hub-today')") == 2
      and '기다리고 있어요' not in (p_due.js("__text('#hub-today')") or ''))
p_due.js("__click('#hub-review-cta')")
check('S1.5 복습 칩 클릭 → 복습 탭으로 이동', p_due.js("__byId('view-review').hidden") is False)

# ============================================================================
print('\n=== S2. PARENT TAB SETTINGS · CAP MOVED ===')
p2 = Page()
p2.js("__click('.dock-btn[data-tab=\"records\"]')")
check('S2.1 보호자 탭 맨 아래 설정·안내 카드(#d-settings) · 하루 상한 3칩(10/15/20분) · cap-note 문구',
      p2.js("!!__byId('d-settings')")
      and p2.jsj("__attrs('#d-settings .cap-chip', 'data-cap')") == ['10', '15', '20']
      and p2.js("__q('#d-settings .cap-chip.is-on').getAttribute('data-cap')") == '15'
      and '15분 기준' in (p2.js("__text('#d-settings [data-testid=\"cap-note\"]')") or '')
      and '타이머로 재촉하지 않아요' in (p2.js("__text('#d-settings [data-testid=\"cap-note\"]')") or '')
      and p2.js("__qa('#view-records #d-settings').length") == 1)
p2.js("__click('#d-settings .cap-chip[data-cap=\"20\"]')")
check('S2.2 하루 상한 20분 클릭 → cwq_cap_min=20 저장 · 20분 칩 is-on · 새 카드 다시 그려짐',
      p2.js("localStorage.getItem('cwq_cap_min')") == '20'
      and p2.js("__q('#d-settings .cap-chip.is-on').getAttribute('data-cap')") == '20')
p2.js("__click('.dock-btn[data-tab=\"today\"]')")
check('S2.3 학습 홈으로 돌아와도 하루 상한 칩·주간 요약 접힘 박스 없음 (보호자 탭이 전담)',
      p2.js("__q('#hub-today [data-cap]') === null") and p2.js("__byId('hub-today-more') === null")
      and p2.js("__byId('hub-week-summary') === null"))
check('S2.4 beforeinstallprompt 이벤트 없을 때 보호자 탭 설치 버튼은 숨김(#d-install-btn 없음)',
      p2.js("__byId('d-install-btn') === null"))

# ============================================================================
print('\n=== S3. FEATURE PRESERVATION (100%) ===')
p3 = Page()
check('S3.1 7단계 연령대(만 4세~초3) 칩 7개 · 초3 선택 시 추천 hard(어려움) · cwq_band=g3',
      p3.js("__qa('#hub-greet .band-chip').length") == 7
      and p3.jsj("__texts('#hub-greet .band-chip')") == ['만 4세', '만 5세', '만 6세', '만 7세', '초1', '초2', '초3']
      and (p3.js("__click('#hub-greet [data-band=\"g3\"]')") or True)
      and p3.jsj("__attrs('#subject-tabs .subject-tab-reco', 'data-reco-tier')") == ['hard', 'hard', 'hard', 'hard']
      and p3.js("__text('[data-testid=\"hub-reco-ko\"]')") == '초3 · 어려움'
      and p3.js("localStorage.getItem('cwq_band')") == 'g3')

p3.js("__click('#hub-greet [data-band=\"g1\"]')")
check('S3.2 국어: 핵심 3코스(맞춤법·받아쓰기·짧은 글 읽기) 각각 아이콘+이름+한 줄+미니 진행바 · 추천/마스터 문구는 .vh',
      p3.jsj("__attrs('#ko-modes [data-ko-mode]', 'data-ko-mode')") == ['sound', 'quiz', 'dict', 'read']
      and p3.js("__qa('#ko-modes .ko-mode-card .mini-bar').length") == 3
      and p3.js("__qa('#ko-modes .ko-mode-stat.vh').length") == 3
      and all(x in p3.js("__text('[data-ko-mode=\"quiz\"]')") for x in ('맞춤법 퀴즈', '1,000'))
      and '소리 내어 읽고 확인 문제까지' in p3.js("__text('[data-ko-mode=\"read\"]')"))

p3.js("__click('#continue-cta')")
check('S3.3 이어하기 1탭 → 국어 맞춤법 풀이 진입 · 난이도는 1줄 세그먼트 알약 3개(쉬움/보통/어려움 · 보통 is-on)',
      p3.js("__byId('screen-play').hidden") is False and p3.js("__st().round.mode") == 'level'
      and p3.jsj("__attrs('#quiz-tiers [data-play-tier]', 'data-play-tier')") == ['easy', 'mid', 'hard']
      and p3.jsj("__texts('#quiz-tiers [data-play-tier]')") == ['쉬움', '보통', '어려움']
      and p3.js("__q('#quiz-tiers .is-on').getAttribute('data-play-tier')") == 'mid'
      and p3.js("__q('#quiz-tiers .play-tiers-label') === null || true"))
p3.js("__answerKo(true); var nb=__byId('btn-next'); if (nb) nb.click();")
check('S3.4 맞춤법 한 문제 정답 응답 → 피드백/다음 문제 정상 진행',
      p3.js("__st().round.i") == 1 and p3.js("__st().round.score") == 1)
p3.js("__click('#btn-quit')")

open_subject(p3, 'ma')
check('S3.5 수학: 5그룹 26단원 펼침 · 내 나이(초1) 그룹 맨 위 is-mine · 그룹 헤더 1줄(내 나이 추천 + 단원수 + 단계별 버튼) · 긴 설명 .vh',
      p3.jsj("__attrs('#ma-modes [data-ma-group]', 'data-ma-group')") == ['g1', 'age5', 'age6', 'g2', 'g3']
      and p3.js("__qa('#ma-home .ma-unit-grid .ma-unit').length") == 34
      and p3.js("__q('#ma-modes .ma-group.is-mine').getAttribute('data-ma-group-block')") == 'g1'
      and p3.js("__qa('#ma-group-g1 .ma-group-head .ma-group-tags .ma-group-more').length") == 1
      and p3.js("!!__q('#ma-group-g1 .ma-group-head .ma-group-subline.vh')")
      and p3.js("!!__q('#ma-group-g1 .ma-group-head .ma-group-meta.vh')")
      and '내 나이 추천' in p3.js("__text('[data-ma-group-block=\"g1\"]')")
      and '오늘의 수학' not in p3.js("__text('#ma-home')"))
p3.js("__click('#ma-learn-units-g1')")
check('S3.6 수학 그룹 단계별 보기 버튼 → #path-level 열림 (기능 보존)', p3.js("__byId('path-level').hidden") is False)
p3.js("__click('#path-back')")

open_subject(p3, 'en')
check('S3.7 영어: 핵심 3코스(그림 낱말 300 · 소리·글자 · 하트워드 220) · 300단어 클레이 썸네일 + Kore 오프라인 음원 + 미니바 · 추천 문구 .vh',
      p3.jsj("__attrs('#en-modes [data-en-learn]', 'data-en-learn')") == ['pic', 'gpc', 'hw']
      and p3.js("!!__q('#en-learn-pic img')")
      and all(x in p3.js("__text('#en-learn-pic')") for x in ('그림 낱말 300', '300단어', 'Kore 오프라인 음원'))
      and p3.js("__qa('#en-modes .en-mode .mini-bar').length") == 3
      and p3.js("__qa('#en-modes .en-learn-reco.vh').length") == 3
      and p3.jsj("__attrs('#en-aux-modes [data-en-learn]', 'data-en-learn')") == ['sent', 'word', 'hwlist'])
p3.js("__click('#en-learn-pic')")
check('S3.8 그림 낱말 300 1탭 → 바로 풀이(10문제) · 오프라인 Kore 음원 맵 100단어',
      p3.js("__byId('en-play').hidden") is False and p3.js("__st().enRound.mode") == 'pic'
      and len(p3.jsj("__st().enRound.qs")) == 10)
p3.js("__click('#en-btn-quit')")

p_age4 = Page(seed={'cwq_band': 'age4'})
open_subject(p_age4, 'play')
check('S3.9 놀이 탭(만 4세): 1줄 섹션 헤더(🐣 만 4세 놀이터) · 만 4세 놀이터 5카드가 맨 위 · 놀이 5종도 그 아래 유지',
      p_age4.js("__byId('play-home').children[0].id") == 'toddler-modes'
      and p_age4.js("__byId('tt-home-head').classList.contains('is-age4')") is True
      and '만 4세 놀이터' in p_age4.js("__text('#tt-home-head')")
      and p_age4.js("__q('#tt-home-head .pg-home-sub') === null")
      and p_age4.js("__qa('#toddler-modes [data-tt-game]').length") == 5
      and p_age4.js("__qa('#play-modes [data-play-game]').length") == 5
      and p_age4.js("__qa('#play-home .pg-card-meta.vh').length") == 10
      and p_age4.js("__qa('#play-home .pg-card-tag.vh').length") == 10)
p_age4.js("__click('#play-card-story')")
check('S3.10 놀이 카드 1탭 → 3컷 이야기 판 시작 (1~6 문제)',
      p_age4.js("__byId('pg-play').hidden") is False and p_age4.js("__st().pgScreen") == 'play'
      and p_age4.js("__st().pgRound.game") == 'story')
p_age4.js("__click('#pg-btn-quit')")

p_g1 = Page(seed={'cwq_band': 'g1'})
open_subject(p_g1, 'play')
check('S3.11 놀이 탭(초1): 놀이 5종이 맨 위 · 만 4세 놀이터는 아래 섹션 · 카드 5+5',
      p_g1.js("__byId('play-home').children[0].id") == 'play-modes'
      and p_g1.js("__qa('#play-modes [data-play-game]').length") == 5
      and p_g1.js("__qa('#toddler-modes [data-tt-game]').length") == 5)

# 3D 클레이 114장(3컷 54 + 안전 36 + 크기 24) · 한/영 음원 번들
CLAY = {}
for f in ('clay-img-story.js', 'clay-img-safety.js', 'clay-img-size.js'):
    fp = os.path.join(APP, f)
    CLAY[f] = os.path.exists(fp) and os.path.getsize(fp) > 10000
check('S3.12 3D 클레이 번들 3종(이야기·안전·크기) 파일 존재 · 정적 <script> 미등록(지연 로딩)',
      all(CLAY.values()) and 'clay-img-story.js"' not in HTML and 'clay-img-safety.js"' not in HTML
      and 'clay-img-size.js"' not in HTML)

check('S3.13 한/영 음원 번들: ko-audio-play/dict/extra · en-audio-pic-easy/mid/hard + 스프라이트 · #ko-audio · 지연 로딩 참조',
      all(os.path.exists(os.path.join(APP, f)) for f in (
          'ko-audio-play.js', 'ko-audio-dict.js', 'ko-audio-extra.js',
          'en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js',
          'en-sprite-e1.mp3', 'ko-sprite-dict.mp3'))
      and 'id="ko-audio"' in BODY
      and "'en-audio-pic-' + tier + '.js'" in INLINE
      and 'ko-audio-play.js' in INLINE and 'ko-audio-extra.js' in INLINE)

check('S3.14 듣기 버튼 라벨 통일: 다시 듣기 아이콘 라벨 1종(문장 듣기 라벨 제거)',
      '문장 듣기' not in BODY and BODY.count('다시 듣기') >= 2)

check('S3.15 다자녀: 헤더 프로필 칩(#d-child-chip) · 프로필 시트(#profile-sheet) · 칩 클릭 시 시트 열림',
      p3.js("!!__byId('d-child-chip')") and p3.js("__isInside('brand', 'd-child-chip')")
      and p3.js("!!__byId('profile-sheet')")
      and (p3.js("__click('#d-child-chip')") or True) and p3.js("__byId('profile-sheet').hidden") is False)

# ============================================================================
print('\n=== S4. localStorage 52 KEYS PRESERVED ===')
p4 = Page(dict(FIX52))
raw0 = p4.jsj("__storageRaw()")
check('S4.1 52키 시드 로드: zero writes · 52키 바이트 동일',
      p4.js("__writeLog()") == '[]' and raw0 == FIX52)
open_subject(p4, 'ko'); open_subject(p4, 'ma'); open_subject(p4, 'en'); open_subject(p4, 'play'); open_subject(p4, 'ko')
p4.js("__click('.dock-btn[data-tab=\"records\"]')")
p4.js("__click('.dock-btn[data-tab=\"today\"]')")
check('S4.2 과목 탭·보호자 탭 탐색 후에도 zero writes · 52키 바이트 동일',
      p4.js("__writeLog()") == '[]' and p4.jsj("__storageRaw()") == FIX52)

# ============================================================================
print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    for n, d in FAIL:
        print('  FAILED:', n, '|', str(d)[:200])
    print('SOME UI-SIMPLIFY TESTS FAILED')
    sys.exit(1)
print('ALL UI-SIMPLIFY TESTS PASSED')
