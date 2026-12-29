# -*- coding: utf-8 -*-
"""영어 그림 낱말 퀴즈 300단어 (pic) 검증.

검사 항목
  0. 정적·데이터: en-pic-data.js 300단어(100/100/100) · 81장 영어 그림 전부 재사용 ·
     모든 활성 문제의 이미지 데이터(base64 webp) 존재·디코드 · sw.js v5 · 스크립트 로드 순서
  1. 영어 홈 재편: 카드 4개(그림 낱말 퀴즈 · 소리·글자 · 짧은 문장 · 하트워드 220) ·
     옛 단어 듣기는 소리·글자 Level 3 안의 보조 모드로 이동
  2. Level 3: 나이(age5~g3) 6단계 → 추천 난이도(easy/mid/hard) 배지·문구 즉시 일치 · 잠금 없음 · 주제 정보
  3. 난이도 필터: tier 카드 클릭 → 해당 tier 단어만 10문제 · 4지선다 정답 포함·중복 없음·혼동쌍 없음
  4. 풀이 화면: 이미지 <img alt="그림"> 정답 누설 0건 (alt·aria-label·힌트·프롬프트) ·
     오답 피드백(정답·한글 뜻·IPA) · SRS 카드 cwen_card_en:p:<word> 기록 · 한 판 결과·기록
  5. 복습 연동: 틀린 그림 카드가 복습 목록에 뜨고 startEnReview 로 같은 형식 문제 재출제
  6. localStorage 기존 52키 보존: 탐색 무쓰기 · 한 판 풀이 뒤에도 기존 키 체계만
"""
import base64
import io
import json
import os
import re
import sys

import esprima
import quickjs
from PIL import Image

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
PIC_FILES = ['en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js',
             'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js']
PIC_JS_TEXT = {f: open(os.path.join(APP, f), encoding='utf-8').read() for f in PIC_FILES}
MATH_EN_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in (
    'math-units.js', 'math-engine.js',
    'en-audio-e0.js', 'en-audio-e1.js', 'en-audio-e2.js', 'en-audio-e3.js',
    'en-audio-e4.js', 'en-audio-e5.js', 'en-audio-e6.js', 'en-audio-hw.js',
    'en-imgdata-e1.js', 'en-imgdata-e23.js', 'en-imgdata-e456.js')] + [PIC_JS_TEXT[f] for f in PIC_FILES] \
    + [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js')]

FIX52 = json.load(open(os.path.join(TOOLS, 'fixtures', 'synthetic_legacy_52.json'), encoding='utf-8'))
assert len(FIX52) == 52, len(FIX52)

# ---- 데이터 (quickjs) ----
DC = quickjs.Context()
DC.eval('var window = globalThis;')
for _js in MATH_EN_JS:
    DC.eval(_js)
for _js in IMGDATA:
    DC.eval(_js)
PIC = json.loads(DC.eval('JSON.stringify(window.CWQ_EN_PIC)'))
PIC_IMG = json.loads(DC.eval('JSON.stringify(window.CWQ_EN_PIC_IMG)'))
EN_IMG_ALL = json.loads(DC.eval('JSON.stringify([...Object.keys(window.CWQ_EN_IMG||{}),...Object.keys(window.CWQ_EN_IMG23||{}),...Object.keys(window.CWQ_EN_IMG456||{})])'))
KO_KEYS = json.loads(DC.eval('JSON.stringify(Object.keys(window.CWQ_IMG))'))
ITEMS = PIC['items']
BY_WORD = {it['w']: it for it in ITEMS}
TIER_WORDS = {t: set(it['w'] for it in ITEMS if it['tier'] == t) for t in ('easy', 'mid', 'hard')}
NEAR = set()
for a, b in PIC.get('near', []):
    NEAR.add((a, b)); NEAR.add((b, a))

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
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} } }; };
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
function __enRound(){ var s = CWQ_TEST.state(); return s.enRound; }
function __enQ(){ var s = CWQ_TEST.state(); return (s.enRound && s.enRound.qs[s.enRound.i]) ? s.enRound.qs[s.enRound.i] : null; }
function __enPickQ(q, correct){
  var ans = q.answer; var want = correct ? ans : null;
  var btns = document.querySelectorAll('#en-choices .en-choice');
  if (!correct){
    for (var i = 0; i < btns.length; i++){
      var t = btns[i].querySelector('.en-choice-word').textContent;
      if (t !== ans){ want = t; break; }
    }
  }
  for (var j = 0; j < btns.length; j++){
    var t2 = btns[j].querySelector('.en-choice-word').textContent;
    if (t2 === want){ btns[j].click(); return q; }
  }
  throw new Error('en choice not found: ' + want);
}
function __enPick(correct){ var q = __enQ(); if (!q) throw new Error('no en question'); return __enPickQ(q, correct); }
function __enNext(){ var nb = document.getElementById('btn-next'); if (!nb) throw new Error('no btn-next'); nb.click(); }
function __audioSrc(){ var el = __byId('en-audio'); return el ? el.getAttribute('src') : null; }
function __plays(){ return __AUDIO2__.plays.map(function(p){ return [p.t, p.rate, p.src]; }); }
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


def open_pic(p):
    # 1~2탭 구조: 메인 카드는 곧장 풀이로 시작한다. 이 테스트는 난이도 선택 화면(보조 경로)의 동작을 검증한다.
    p.js("CWQ_TEST.path.open('en', 'pic')")


# ============================================================================
# 0. 정적 · 데이터
# ============================================================================
print('\n=== 0. DATA / STATIC ===')
try:
    esprima.parseScript(INLINE)
    parse_ok = True
except Exception as e:
    parse_ok = str(e)
check('P0.1 index inline script + en-pic-data.js + en-imgdata-pic-*.js parse (esprima)',
      parse_ok is True and all(
          (esprima.parseScript(PIC_JS_TEXT[f]) is not None) for f in PIC_FILES), parse_ok)

from collections import Counter
tcnt = Counter(it['tier'] for it in ITEMS)
scnt = Counter(it['src'] for it in ITEMS)
check('P0.2 en-pic-data: 300 active words · easy/mid/hard 100 each · pending 0 · unique 300',
      len(ITEMS) == 300 and tcnt == {'easy': 100, 'mid': 100, 'hard': 100}
      and PIC.get('total') == 300 and len(set(it['w'] for it in ITEMS)) == 300
      and PIC.get('pending') == [] and PIC.get('tiers') == {'easy': 100, 'mid': 100, 'hard': 100}, (tcnt, PIC.get('pending')))
used_en = [it['img'] for it in ITEMS if it['src'] == 'en']
check('P0.3 all 81 existing English clay images reused exactly once (en)%s',
      sorted(used_en) == sorted(EN_IMG_ALL) and len(used_en) == 81, (len(used_en), set(EN_IMG_ALL) - set(used_en)))
check('P0.4 breakdown: en 81 · ko(bundled 451) %d · kx(extra archive) %d · new %d = 300' % (scnt['ko'], scnt['kx'], scnt['new']),
      scnt['en'] == 81 and scnt['ko'] == 131 and scnt['kx'] == 7 and scnt['new'] == 81, scnt)

# ---- 모든 활성 문제 이미지 데이터 실제 존재·디코드 ----
new_b64 = {}
for f in PIC_FILES[1:]:
    for m in re.finditer(r'window\.CWQ_EN_PIC_IMG\["([^"]+)"\]="data:image/webp;base64,([^"]+)"', PIC_JS_TEXT[f]):
        new_b64[m.group(1)] = m.group(2)
bad_img = []
decoded = {}
for it in ITEMS:
    img = it['img']
    if it['src'] == 'new' or it['src'] == 'kx':
        b64 = new_b64.get(img)
        if not b64:
            bad_img.append(it['w'] + ':missing-b64'); continue
        try:
            raw = base64.b64decode(b64)
            if raw[:4] != b'RIFF' or raw[8:12] != b'WEBP':
                bad_img.append(it['w'] + ':not-webp'); continue
            im = Image.open(io.BytesIO(raw))
            im.load()
            if im.size != (360, 360):
                bad_img.append(it['w'] + ':size' + str(im.size)); continue
            decoded[img] = len(raw)
        except Exception as e:
            bad_img.append(it['w'] + ':' + str(e)[:40])
    elif it['src'] == 'en':
        if img not in EN_IMG_ALL: bad_img.append(it['w'] + ':en-missing')
    elif it['src'] == 'ko':
        if img not in KO_KEYS: bad_img.append(it['w'] + ':ko-missing')
    else:
        bad_img.append(it['w'] + ':bad-src')
check('P0.5 every active item has real image data (new/kx: base64 WebP 360×360 decode OK · en/ko: key exists)',
      not bad_img and len(decoded) == 81 + 7, bad_img[:8])
extra_bundle = sorted(set(new_b64) - set(it['img'] for it in ITEMS if it['src'] in ('new', 'kx')))
check('P0.6 en-imgdata-pic bundle has exactly the 88 new+extra images (no orphans)', not extra_bundle, extra_bundle)

# 같은 tier 안 중복 그림·뜻·혼동쌍
dup_img = []; dup_ko = []
for t in ('easy', 'mid', 'hard'):
    its = [it for it in ITEMS if it['tier'] == t]
    c1 = Counter(it['img'] for it in its); c2 = Counter(it['ko'] for it in its)
    dup_img += [(t, k) for k, v in c1.items() if v > 1]
    dup_ko += [(t, k) for k, v in c2.items() if v > 1]
bad_near = [pr for pr in PIC.get('near', []) if BY_WORD.get(pr[0], {}).get('tier') != BY_WORD.get(pr[1], {}).get('tier')]
check('P0.7 no duplicate image or Korean meaning inside a tier · every near-pair is same-tier valid',
      not dup_img and not dup_ko and not bad_near, (dup_img, dup_ko, bad_near))
check('P0.8 every item has ko · ipa · topic · one of the 4 sources',
      all(it.get('ko') and it.get('ipa') and it.get('topic') and it['src'] in ('en', 'ko', 'kx', 'new') for it in ITEMS)
      and all(it['w'] in set(it['w'] for it in ITEMS) for it in ITEMS))

# 스크립트 로드 순서 · sw.js v5
pos = [HTML.index('<script src="%s"></script>' % f) for f in PIC_FILES]
check('P0.9 index loads en-pic-data.js + en-imgdata-pic-1..4.js after en-imgdata-e456.js',
      all(p > HTML.index('<script src="en-imgdata-e456.js"></script>') for p in pos) and pos == sorted(pos))
PIC_AUDIO_FILES = ['en-audio-pic-easy.js', 'en-audio-pic-mid.js', 'en-audio-pic-hard.js']
check('P0.10 sw.js CACHE v9 and ASSETS list the 5 pic files + 3 pic audio sprite files',
      "var CACHE = 'mallang-word-quiz-v20'" in SW and all(("'./%s'" % f) in SW for f in PIC_FILES + PIC_AUDIO_FILES))

# ============================================================================
# 1. 영어 홈 재편
# ============================================================================
print('\n=== 1. ENGLISH HOME REORG ===')
p = Page()
open_subject(p, 'en')
modes = p.jsj('__texts("#en-modes .en-mode")')
check('P1.1 English panel 3 core learning cards: 그림 낱말 300 · 소리·글자 · 하트워드 220 (fig pic first hero) + 3 aux cards in 더 보기',
      p.jsj('__attrs("#en-modes [data-en-learn]", "data-en-learn")') == ['pic', 'gpc', 'hw']
      and p.jsj('__attrs("#en-modes .en-mode", "id")') == ['en-learn-piclisten', 'en-learn-pic', 'en-learn-gpc', 'en-learn-hw']
      and '듣고 그림 찾기' in modes[0] and '그림 낱말 300' in modes[1] and '300단어' in modes[1] and 'Kore 오프라인 음원' in modes[1]
      and '소리·글자' in modes[2] and '하트워드 220' in modes[3]
      and p.jsj('__attrs("#en-aux-modes [data-en-learn]", "data-en-learn")') == ['sent', 'word', 'hwlist'], modes)
check('P1.2 단어 듣기(최소대립쌍) is no longer a core card (moved into 더 보기 as aux); general vocab unified into 그림 낱말 300',
      '단어 듣기' not in p.js('__text("#en-modes")') and '최소대립쌍 528쌍' not in p.js('__text("#en-modes")')
      and '단어 듣기' in p.js('__text("#en-aux-modes")'))
p.js("CWQ_TEST.path.open('en', 'gpc')")
check('P1.3 기존 단어 듣기(최소대립쌍) is preserved as an auxiliary mode inside 소리·글자 Level 3',
      p.js("!!__byId('path-en-word-aux')")
      and p.js("__qa('#path-en-word-aux [data-en-word-aux]').length") == 3
      and p.js("__qa('#path-en-word-aux [data-en-word-chip]').length") == 6
      and '단어 듣기' in p.js("__text('#path-en-word-aux')"))
p.js("__click('#path-back')")
p.js("__click('.subject-tab[data-subject=\"en\"]')")
p.js("__click('#en-en')") if False else None

# ============================================================================
# 2. Level 3 · 나이 추천
# ============================================================================
print('\n=== 2. LEVEL 3 & AGE RECOMMENDATION ===')
for band, bname, tier, tname in BANDS:
    pb = Page({'cwq_band': band})
    open_subject(pb, 'en')
    pic_card = pb.js('__text("#en-learn-pic")')
    open_pic(pb)
    reco = pb.js("(__q('#path-level .is-reco[data-path-tier]') || {getAttribute:function(){return null;}}).getAttribute('data-path-tier')")
    badge = pb.js("(__q('#path-level .is-reco [data-testid=\"reco-badge\"]') || {textContent:''}).textContent")
    reco_txt = pb.js("__text('#path-reco')")
    ok = (pb.js("__byId('path-level').hidden") is False
          and pb.js("__text('#path-back')") == '← 영어 홈'
          and '영어' in pb.js("__text('#path-level .path-crumb')") and '그림 낱말 퀴즈' in pb.js("__text('#path-level .path-crumb')")
          and pb.js("__text('#path-title')") == '그림 낱말 퀴즈'
          and pb.js("__qa('#path-level [data-path-band]').length") == 7
          and pb.js("__qa('#path-level [data-path-tier]').length") == 3
          and pb.jsj("__attrs('#path-level [data-path-tier]', 'data-path-tier')") == ['easy', 'mid', 'hard']
          and reco == tier and '내 나이 추천' in badge
          and bname in reco_txt and tname in reco_txt
          and '300단어' in pb.js("__text('#path-pic-info')")
          and '동물' in pb.js("__text('#path-pic-info')") and '음식' in pb.js("__text('#path-pic-info')")
          and tname in pic_card and bname in pic_card)
    check('P2.%s %s → 추천 %s(%s) in English home card + Level 3 reco badge · 3 tiers unlocked · crumb/back/topic info' % (band, bname, tier, tname), ok,
          (reco, reco_txt, badge, pic_card))

# 잠금 없음 + 나이 변경 즉시 갱신
p = Page({'cwq_band': 'g1'})
open_subject(p, 'en'); open_pic(p)
tiers_attr = p.jsj("__qa('#path-level [data-path-tier]').map(function(b){ return [b.getAttribute('data-path-tier'), b.disabled === true, b.getAttribute('aria-disabled')]; })")
check('P2.7 no tier is locked (all three enabled, no aria-disabled)',
      len(tiers_attr) == 3 and all((not a[1]) and a[2] is None for a in tiers_attr), tiers_attr)
p.js("__click('[data-path-band=\"age5\"]')")
w1 = json.loads(p.js('__writeLog()'))
age5_ok = (p.js("(__q('#path-level .is-reco[data-path-tier]') || {getAttribute:function(){return null;}}).getAttribute('data-path-tier')") == 'easy'
           and '만 5세' in p.js("__text('#path-reco')") and '쉬움' in p.js("__text('#path-reco')"))
p.js("__click('[data-path-band=\"g2\"]')")
g2_ok = (p.js("(__q('#path-level .is-reco[data-path-tier]') || {getAttribute:function(){return null;}}).getAttribute('data-path-tier')") == 'hard'
         and '초2' in p.js("__text('#path-reco')") and '어려움' in p.js("__text('#path-reco')"))
check('P2.8 changing age chip on Level 3 updates recommendation immediately (age5→easy · g2→hard) and writes only cwq_band',
      age5_ok and g2_ok and [w[1] for w in w1] == ['cwq_band'] and p.js("localStorage.getItem('cwq_band')") == 'g2', w1)
p.js("__click('#path-back')")

# ============================================================================
# 3. 난이도 필터 · 4지선다 규칙
# ============================================================================
print('\n=== 3. TIER FILTER & CHOICES ===')
seed_words = {}
for tier, tname in (('easy', '쉬움'), ('mid', '보통'), ('hard', '어려움')):
    p = Page({'cwq_band': 'g1'})
    open_subject(p, 'en'); open_pic(p)
    p.js("__click('#path-level [data-path-tier=\"%s\"]')" % tier)
    r = p.jsj("(function(){ var r=__enRound(); return { mode:r.mode, group:r.group, chip:r.chip, stage:r.stage, n:r.qs.length, qs:r.qs.map(function(q){ return { w:q.word, tier:q.tier, type:q.type, img:q.img, choices:q.choices, ko:q.ko, ipa:q.ipa }; }) }; })()")
    bad = []
    for q in r['qs']:
        if q['type'] != 'pic' or q['tier'] != tier: bad.append(q['w'] + ':meta'); continue
        if q['w'] not in TIER_WORDS[tier]: bad.append(q['w'] + ':tier')
        ch = q['choices']
        if len(ch) != 4 or len(set(ch)) != 4 or q['w'] not in ch: bad.append(q['w'] + ':choices')
        if any(c not in TIER_WORDS[tier] for c in ch): bad.append(q['w'] + ':choice-tier')
        if any((q['w'], c) in NEAR for c in ch if c != q['w']): bad.append(q['w'] + ':near')
        if len(set(BY_WORD[c]['img'] for c in ch)) != 4: bad.append(q['w'] + ':dup-img-choice')
    ok = (r['mode'] == 'pic' and r['group'] == tier and r['chip'] == tname + ' 그림 낱말' and r['n'] == 10 and not bad
          and p.js("__byId('en-play').hidden") is False
          and p.js("__byId('en-play-chip').textContent") == tname + ' 그림 낱말'
          and p.js("__byId('en-play-count').textContent") == '1 / 10'
          and p.js("__qa('#en-choices .en-pic-choice').length") == 4)
    seed_words[tier] = r['qs'][0]['w']
    check('P3.%s %s tier → 10 questions all from %s tier · 4 choices incl. answer · distinct images · no near pairs' % (tier, tname, tier), ok, (r['chip'], r['n'], bad[:6]))
    p.js("__click('#en-btn-quit')")

# ============================================================================
# 4. 풀이 화면 — 이미지·정답 누설 0건·피드백·SRS 카드
# ============================================================================
print('\n=== 4. PLAY SCREEN, LEAK CHECK, FEEDBACK, SRS ===')
leaks = []
for tier in ('easy', 'mid', 'hard'):
    for trial in range(4):
        p = Page({'cwq_band': 'g1'})
        open_subject(p, 'en'); open_pic(p)
        p.js("__click('#path-level [data-path-tier=\"%s\"]')" % tier)
        for i in range(10):
            q = p.jsj('__enQ()')
            ans = q['word']
            stage_html = p.js("__byId('en-stage').innerHTML")
            stage_txt = p.js("__text('#en-stage')")
            prompt_txt = p.js("__text('#en-prompt')")
            img = p.jsj("(function(){ var e=__byId('en-pic-img'); return e ? {src:e.getAttribute('src')||'', alt:e.getAttribute('alt'), aria:e.getAttribute('aria-label'), nw:e.width, nh:e.height} : null; })()")
            if not img or not img['src'].startswith('data:image/webp;base64,'): leaks.append((tier, ans, 'no-img-src'))
            if img and img['alt'] != '그림': leaks.append((tier, ans, 'alt=' + str(img['alt'])))
            if img and img['aria']: leaks.append((tier, ans, 'img-aria=' + str(img['aria'])))
            if re.search(r'(?<![A-Za-z])' + re.escape(ans) + r'(?![A-Za-z])', stage_txt or '', re.I):
                leaks.append((tier, ans, 'stage-text'))
            if re.search(r'(?<![A-Za-z])' + re.escape(ans) + r'(?![A-Za-z])', prompt_txt or '', re.I):
                leaks.append((tier, ans, 'prompt-text'))
            if re.search(r'(?i)alt="[^"]*' + re.escape(ans) + r'[^"]*"', stage_html or ''):
                leaks.append((tier, ans, 'html-alt'))
            if re.search(r'(?i)aria-label="[^"]*' + re.escape(ans) + r'[^"]*"', stage_html or ''):
                leaks.append((tier, ans, 'stage-aria'))
            if ans not in q['choices']: leaks.append((tier, ans, 'not-in-choices'))
            # 답 → 다음
            p.js("__enPick(true); __enNext();")
        p.js("__click('#enres-home')")
check('P4.1 answer leak 0: img alt="그림" · no aria-label · answer word never in stage text / prompt / stage html attrs (3 tiers × 4 rounds × 10 q)',
      not leaks, leaks[:8])

# 한 판 풀이: 오답 피드백 + SRS 키 + 결과
p = Page({'cwq_band': 'g1'})
open_subject(p, 'en'); open_pic(p)
p.js("__click('#path-level [data-path-tier=\"easy\"]')")
q0 = p.jsj('__enQ()')
open_subject(p, 'en') if False else None
# 오답
p.js("__enPick(false)")
fb = p.js("__text('#en-feedback')")
fb_cls = p.js("__byId('en-feedback').className")
st1 = p.jsj('__storage()')
card_key = 'cwen_card_en:p:' + q0['word']
check('P4.2 wrong answer → feedback shows answer + Korean meaning + IPA; wrong card saved to cwen_card_en:p:<word> (box 0, wrongCount 1)',
      '아쉬워요' in fb and q0['word'] in fb and q0['ko'] in fb and (q0['ipa'] in fb if q0.get('ipa') else True)
      and 'show' in fb_cls and 'no' in fb_cls
      and card_key in st1 and st1[card_key]['box'] == 0 and st1[card_key]['wrongCount'] == 1,
      (fb[:120], card_key, st1.get(card_key)))
p.js("__enNext()")
q1 = p.jsj('__enQ()')
p.js("__enPick(true)")
fb2 = p.js("__text('#en-feedback')")
st2 = p.jsj('__storage()')
ck2 = 'cwen_card_en:p:' + q1['word']
check('P4.3 correct answer → feedback shows answer + meaning; card saved (box 1, okCount 1)',
      any(x in fb2 for x in ('딩동댕', '우와', '눈이 반짝', '최고야', '척척박사네', '대단해', '정답')) and q1['word'] in fb2 and q1['ko'] in fb2
      and ck2 in st2 and st2[ck2]['box'] == 1 and st2[ck2]['okCount'] == 1, (fb2[:80], st2.get(ck2)))
p.js("__enNext()")
for i in range(8):
    p.js("__enPick(true); __enNext();")
res_txt = p.js("__text('#en-result')") or ''
res_ok = (p.js("__byId('en-result').hidden") is False and '9 / 10' in res_txt and '90%' in res_txt)
stf = p.jsj('__storage()')
hist = [v for k, v in stf.items() if k.startswith('cwq_history_')]
check('P4.4 completing a pic round → result screen · cwen_stats recorded · history mode en-pic · best key group-easy:pic exists',
      res_ok and stf.get('cwen_stats', {}).get('rounds', 0) >= 1
      and any(h.get('mode') == 'en-pic' and h.get('sub') == 'en' for h in hist)
      and any(k.startswith('cwen_best_group-easy:pic') for k in stf), (res_ok, hist[-1] if hist else None, [k for k in stf if 'pic' in k]))
p.js("__click('#enres-home')")
check('P4.5 영어 홈으로 → English home visible, path cleared',
      p.js("__byId('en-home').hidden") is False and p.js("__byId('en-play').hidden") is True and p.js("__st().path") is None)

# 오디오 버튼: 기존 영어 단어(st 있음)는 sprite 클립 재생 · 버튼 44px은 CSS 확인
p = Page({'cwq_band': 'g1'})
open_subject(p, 'en'); open_pic(p)
p.js("__click('#path-level [data-path-tier=\"easy\"]')")
got_audio_q = False
for i in range(10):
    q = p.jsj('__enQ()')
    if q.get('stage'):
        got_audio_q = True
        p.ctx.eval('__AUDIO2__.plays.length = 0')
        p.js("__click('#en-play-word')")
        pl = p.jsj('__plays()')
        p.js("__click('#en-play-slow')")
        pl2 = p.jsj('__plays()')
        break
    p.js("__enPick(true); __enNext();")
check('P4.6 words from E1~E6 play their sprite clip via 다시 듣기 (normal + slow 0.75x); both buttons exist',
      got_audio_q and len(pl) >= 1 and len(pl2) >= 2 and abs(pl2[-1][1] - 0.75) < 1e-9
      and p.js("!!__byId('en-play-word')") and p.js("!!__byId('en-play-slow')"), (pl[:1], pl2[-1:]))

# ============================================================================
# 5. 복습 연동
# ============================================================================
print('\n=== 5. REVIEW INTEGRATION ===')
p = Page({'cwq_band': 'g1'})
open_subject(p, 'en'); open_pic(p)
p.js("__click('#path-level [data-path-tier=\"mid\"]')")
qm = p.jsj('__enQ()')
p.js("__enPick(false)")
p.js("__click('#en-btn-quit')")
p.js("__click('.dock-btn[data-tab=\"review\"]')")
rev_html = p.js("__text('#view-review')") or ''
p.js("__click('.dock-btn[data-tab=\"today\"]')")
open_subject(p, 'en'); open_pic(p)
# 복습 시작 가능 여부: review 탭에서 영어 복습 버튼
p.js("__click('.dock-btn[data-tab=\"review\"]')")
has_btn = p.js("!!__byId('btn-en-review-all') && !__byId('btn-en-review-all').disabled")
p.js("__click('#btn-en-review-all')")
rq = p.jsj("(function(){ var r=__enRound(); return r ? { mode:r.mode, qs:r.qs.map(function(q){ return { type:q.type, word:q.word, choices:q.choices, ko:q.ko }; }) } : null; })()")
check('P5.1 a wrong pic card appears in English review and startEnReview re-issues it as a pic question (same 4-choice format)',
      has_btn and rq and rq['mode'] == 'review' and any(q['type'] == 'pic' and q['word'] == qm['word'] and len(q['choices']) == 4 and q['word'] in q['choices'] for q in rq['qs'])
      and ('그림 낱말' in rev_html), (qm['word'], rq and rq['qs'][:2]))

# ============================================================================
# 6. localStorage 52키 보존
# ============================================================================
print('\n=== 6. LOCALSTORAGE 52-KEY PRESERVATION ===')
p = Page(dict(FIX52))
raw0 = p.jsj('__storageRaw()')
open_subject(p, 'en')
open_pic(p)
p.js("__click('#path-level [data-path-band=\"age5\"]')")
p.js("__click('#path-back')")
raw1 = p.jsj('__storageRaw()')
# age5 칩 클릭 1건(cwq_band) 외 쓰기 없음
wlog = json.loads(p.js('__writeLog()'))
check('P6.1 navigating English home → pic Level 3 writes nothing except the deliberate band chip (cwq_band); 52 keys kept',
      len(wlog) == 1 and wlog[0][1] == 'cwq_band' and all(raw1.get(k) == FIX52[k] for k in FIX52 if k != 'cwq_band'), (wlog[:3], [k for k in FIX52 if raw1.get(k) != FIX52[k]][:5]))

p = Page(dict(FIX52))
open_subject(p, 'en'); open_pic(p)
p.js("__click('#path-level [data-path-tier=\"hard\"]')")
for i in range(10):
    p.js("__enPick(%s); __enNext();" % ("false" if i % 3 == 0 else "true"))
st = p.jsj('__storage()')
new_keys = sorted(set(st) - set(FIX52))
allowed_prefix = ('cwq_history_', 'cwen_card_', 'cwen_best_', 'cwen_stats', 'cwq_streak')
bad_new = [k for k in new_keys if not k.startswith(allowed_prefix)]
stable = [k for k in FIX52 if not (k.startswith('cwq_history_') or k.startswith('cwen_stats') or k in ('cwq_streak', 'cwen_card_'))]
raw2 = p.jsj('__storageRaw()')
changed_stable = [k for k in stable if raw2.get(k) != FIX52[k]]
check('P6.2 after a full pic round: only existing English key families (cwen_card_en:p: · cwen_best_group-hard:pic · cwen_stats · cwq_history_ · cwq_streak); no new key scheme',
      not bad_new and any(k.startswith('cwen_card_en:p:') for k in new_keys)
      and any(k.startswith('cwen_best_group-hard:pic') for k in new_keys)
      and all(not any(x in k.lower() for x in ('path', 'tier', 'pic_data', 'enpic')) or k.startswith('cwen_best_group-') for k in new_keys),
      (bad_new[:8], new_keys[:12]))
check('P6.3 52-key fixture values (cards/settings/children) remain byte-identical after the pic round',
      not changed_stable, changed_stable[:6])

print('\n============================================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:300])
    sys.exit(1)
print('ALL EN-PIC300 TESTS PASSED')
