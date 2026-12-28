# -*- coding: utf-8 -*-
"""Phase A (v5.0) — 과목 허브 + 수학 연산 26유닛 검증.

검사 항목
  A. 정적: 26유닛 메타·교육과정 범위(초5~6 혼합계산 제외)·문법·외부 URL 0·파일 수/용량
  B. 생성기: 26유닛 × 난이도 3 × 50 = 3,900문항 (독립 검산기 일치·보기 중복 0·SVG XML/범위)
  C. 오류 패턴 12갈래(핵심 15태그)+세부 태그 분류·대표 오답 3개 이상·자릿수 추정 규칙
  D. mock-DOM: 허브·밴드·하루 상한·과목 전환·영어 준비 중·기존 14키 호환
  E. mock-DOM: 수학 풀이·SRS(라이트너 0→1→3→7→14→30일)·오류 태그 키(cwma_err_*)·사실 카드
  F. mock-DOM: 복습(국어+수학)·도감·기록 부모 요약(수학 TOP 2)·효과음 ON/OFF·next-bar 고정
"""
import json
import os
import re
import sys
import math
import datetime
import xml.etree.ElementTree as ET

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

_ORIG_WALK = os.walk
def _walk_app(top):
    # 레포(tools/·README)는 배포 번들에 포함되지 않는다 — 배포 파일만 센다.
    for _r, _d, _f in _ORIG_WALK(top):
        _d[:] = [x for x in _d if x not in ('tools', '.git', '__pycache__')]
        yield _r, _d, [x for x in _f if x not in ('README.md', '.gitignore')]


DAY = 86400000
UNITS_JS = open(os.path.join(APP, 'math-units.js'), encoding='utf-8').read()
ENG_JS = open(os.path.join(APP, 'math-engine.js'), encoding='utf-8').read()
EN_JS = open(os.path.join(APP, 'en-audio-e1.js'), encoding='utf-8').read()
HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()
WORDS = json.load(open(os.path.join(APP, 'docs', 'words-v40.json'), encoding='utf-8'))

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1, 'expected one inline <script>'
INLINE = inline_scripts[0]
IMGDATA_FILES = sorted((f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
                       key=lambda x: int(x.split('-')[1].split('.')[0]))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]
EN_E0_JS = open(os.path.join(APP, 'en-audio-e0.js'), encoding='utf-8').read()
EN_E2_JS = open(os.path.join(APP, 'en-audio-e2.js'), encoding='utf-8').read()
EN_E3_JS = open(os.path.join(APP, 'en-audio-e3.js'), encoding='utf-8').read()
EN_E4_JS = open(os.path.join(APP, 'en-audio-e4.js'), encoding='utf-8').read()
EN_E5_JS = open(os.path.join(APP, 'en-audio-e5.js'), encoding='utf-8').read()
EN_E6_JS = open(os.path.join(APP, 'en-audio-e6.js'), encoding='utf-8').read()
EN_HW_JS = open(os.path.join(APP, 'en-audio-hw.js'), encoding='utf-8').read()
EN_IMG_JS = open(os.path.join(APP, 'en-imgdata-e1.js'), encoding='utf-8').read()
EN_IMG23_JS = open(os.path.join(APP, 'en-imgdata-e23.js'), encoding='utf-8').read()
EN_IMG456_JS = open(os.path.join(APP, 'en-imgdata-e456.js'), encoding='utf-8').read()
EN_PIC_JS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('en-pic-data.js', 'en-imgdata-pic-1.js', 'en-imgdata-pic-2.js', 'en-imgdata-pic-3.js', 'en-imgdata-pic-4.js')]
MATHJS = [UNITS_JS, ENG_JS, EN_E0_JS, EN_JS, EN_E2_JS, EN_E3_JS, EN_E4_JS, EN_E5_JS, EN_E6_JS, EN_HW_JS, EN_IMG_JS, EN_IMG23_JS, EN_IMG456_JS] + EN_PIC_JS
KOJS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in ('ko-vocab.js', 'ko-read.js', 'ko-diag.js', 'ko-dict-audio.js')]

# ---- 엔진 단독 컨텍스트 (생성기·분류기 검증용) ----
EC = quickjs.Context()
EC.eval('var window = globalThis;')
EC.eval(UNITS_JS)
EC.eval(ENG_JS)
META = json.loads(EC.eval('JSON.stringify(window.CWM_UNITS)'))
ERRS = META['err']
UNITS = META['units']
UNIT_BY_ID = {u['id']: u for u in UNITS}

# ---- Maxi 기기의 실제 저장값 14개 (마스터플랜 부록 A / 2026-12-20 state get) ----
FIX14 = {
    'cwq_stats': '{"rounds":8,"answered":59,"correct":51}',
    'cwq_best_easy': '{"score":10,"total":10,"pct":100}',
    'cwq_best_medium': '{"score":10,"total":10,"pct":100}',
    'cwq_best_hard': '{"score":6,"total":10,"pct":60}',
    'cwq_card_manners_v3': '{"box":1,"due":1797847051965,"wrongCount":0,"okCount":1,"last":1797760651965,"manual":false}',
    'cwq_card_shall_watch_v4': '{"box":1,"due":1797847068211,"wrongCount":0,"okCount":1,"last":1797760668211,"manual":false}',
    'cwq_history_1797726405897': '{"mode":"level","level":"easy","score":5,"total":5,"t":1797726405897}',
    'cwq_history_1797726481634': '{"mode":"level","level":"easy","score":4,"total":5,"t":1797726481634}',
    'cwq_history_1797726495896': '{"mode":"review","level":null,"score":1,"total":1,"t":1797726495896}',
    'cwq_history_1797727847119': '{"mode":"level","level":"medium","score":10,"total":10,"t":1797727847119}',
    'cwq_history_1797727980856': '{"mode":"level","level":"hard","score":6,"total":10,"t":1797727980856}',
    'cwq_history_1797728087441': '{"mode":"level","level":"easy","score":10,"total":10,"t":1797728087441}',
    'cwq_history_1797728202155': '{"mode":"level","level":"easy","score":7,"total":10,"t":1797728202155}',
    'cwq_history_1797728266634': '{"mode":"review","level":null,"score":8,"total":8,"t":1797728266634}',
}
assert len(FIX14) == 14

HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __texts(sel){ return document.querySelectorAll(sel).map(function(e){ return e.textContent; }); }
function __storageRaw(){ return JSON.parse(__snapshotStorage()); }
function __storage(){
  var raw = __storageRaw(); var out = {};
  for (var k in raw){ try { out[k] = JSON.parse(raw[k]); } catch (e) { out[k] = raw[k]; } }
  return out;
}
function __maState(){ return CWQ_TEST.state(); }
function __maQ(){ var s = CWQ_TEST.state(); return (s.maRound && s.maRound.qs[s.maRound.i]) ? s.maRound.qs[s.maRound.i].q : null; }
function __pickMa(correct){
  var q = __maQ(); if (!q) throw new Error('no math question');
  var btns = document.querySelectorAll('#ma-choices .ma-choice');
  var want = correct ? String(q.answer) : null;
  if (!correct){
    for (var i = 0; i < q.choices.length; i++){ if (String(q.choices[i]) !== String(q.answer)){ want = String(q.choices[i]); break; } }
  }
  for (var j = 0; j < btns.length; j++){
    if (String(btns[j].textContent) === want){ btns[j].click(); return q; }
  }
  throw new Error('choice not found: ' + want);
}
function __maAnswer(correct){
  var q = __pickMa(correct);
  var nb = document.getElementById('btn-next');
  if (!nb) throw new Error('no btn-next');
  nb.click();
  return q;
}
function __answer(correct){
  var cw = document.querySelectorAll('#choices .choice-word');
  if (cw.length !== 2) throw new Error('no ko question');
  var a = cw[0].textContent, b = cw[1].textContent;
  var w = null;
  for (var i = 0; i < WORDS.length; i++){ var x = WORDS[i]; if ((x.answer === a && x.wrong === b) || (x.answer === b && x.wrong === a)){ w = x; break; } }
  if (!w) throw new Error('word not found');
  var want = correct ? w.answer : w.wrong;
  for (var k = 0; k < cw.length; k++){ if (cw[k].textContent === want){ cw[k].parentNode.click(); return w; } }
  throw new Error('ko choice missing');
}
'''


class Page:
    def __init__(self, seed=None, sfx_stub=False):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        for s in IMGDATA:
            self.ctx.eval(s)
        for s in MATHJS:
            self.ctx.eval(s)
        for s in KOJS:
            self.ctx.eval(s)
        self.ctx.eval('var WORDS = ' + json.dumps(WORDS, ensure_ascii=False) + ';')
        self.ctx.eval(HELPERS)
        if sfx_stub:
            self.ctx.eval(r'''
var __AUDIO__ = { osc: [], created: 0, resumed: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ __AUDIO__.resumed++; self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ var o = { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; __AUDIO__.osc.push(o); return o; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; };
  __AUDIO__.created++;
};
''')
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
        print('PASS', name)
    else:
        FAIL.append((name, detail))
        print('FAIL', name, detail)


# ============================================================================
# A. 정적 검사 — 26유닛 메타 · 교육과정 범위 · 문법 · 파일
# ============================================================================
print('\n=== A. STATIC: 26 UNITS, SCOPE, SYNTAX, FILES ===')
ids = [u['id'] for u in UNITS]
check('A1.1 exactly 26 math units', len(UNITS) == 26 and len(set(ids)) == 26, len(UNITS))
check('A1.2 unit numbers 1..26 in order', [u['no'] for u in UNITS] == list(range(1, 27)), [u['no'] for u in UNITS])
expected_ids = ['m_count20', 'm_compare10', 'm_bond10', 'm_addsub10', 'm_bond_to10', 'm_teens_addsub',
                'm_skip_count', 'm_even_odd', 'm_place100', 'm_add2_nocarry', 'm_add2_carry',
                'm_sub2_noborrow', 'm_sub2_borrow', 'm_three_num', 'm_missing_box', 'm_mul_meaning',
                'm_times_table', 'm_addsub_3d', 'm_mul_2d1d', 'm_div_meaning', 'm_div_1d_rem',
                'm_mul_2d2d', 'm_div_2d', 'm_estimate', 'm_word2step', 'm_frac_intro']
check('A1.3 unit ids match master plan table', ids == expected_ids, ids)
check('A1.4 every unit has non-empty standard (성취기준)', all(str(u.get('standard', '')).strip() for u in UNITS))
check('A1.5 no 초5~6 order-of-operations [6수01-01] in unit standards/prompts/runtime',
      all('6수01' not in (u['standard'] + u['desc']) for u in UNITS)
      and '6수01' not in ENG_JS and '6수01' not in HTML
      and '혼합 계산' not in ENG_JS and '계산 순서' not in ENG_JS)
check('A1.6 every band (age5..g3) has at least one unit',
      all(any(b in u['bands'] for u in UNITS) for b in ['age5', 'age6', 'age7', 'g1', 'g2', 'g3']))
all_skills = []
for u in UNITS:
    prefix = u['id'].replace('m_', '')
    for s in u['skills']:
        all_skills.append(s['key'])
        ok_pref = s['key'].startswith(prefix + '.') or (u['id'] == 'm_times_table' and s['key'].startswith('mul.'))
        assert ok_pref, (u['id'], s['key'])
check('A1.7 micro-skills unique (54) and keyed by unit (times table = mul.N per plan)', len(all_skills) == len(set(all_skills)) and len(all_skills) == 54, len(all_skills))
core = [t for t in ERRS if ERRS[t].get('core')]
check('A1.8 error tags: 26 total, 12-row core group = 15 granular core tags',
      len(ERRS) == 26 and len(core) == 15, (len(ERRS), len(core)))
core_rows = [['off_by_1'], ['ten_bond_weak'], ['forgot_carry'], ['forgot_borrow', 'borrow_no_decrement'],
             ['smaller_from_larger'], ['borrow_across_zero'], ['place_value_confusion'], ['align_error'],
             ['op_confusion'], ['weak_fact', 'adjacent_table'], ['forgot_remainder', 'remainder_too_big'],
             ['partial_missing']]
check('A1.9 the 12 master-plan error rows are all present as core tags',
      len(core_rows) == 12 and all(all(t in ERRS and ERRS[t]['core'] for t in row) for row in core_rows))
check('A1.10 every error tag has label/desc/recommended unit',
      all(ERRS[t].get('label') and ERRS[t].get('desc') and ERRS[t].get('unit') in UNIT_BY_ID for t in ERRS))
check('A1.11 7 English preview stages E0~E6', [e['id'] for e in META['en']] == ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6'])
check('A1.12 7 bands with round size & cap default', [b['id'] for b in META['bands']] == ['age4', 'age5', 'age6', 'age7', 'g1', 'g2', 'g3']
      and all(b['roundSize'] >= 5 and b['capMin'] in (10, 15, 20) for b in META['bands']))

syn_errs = []
for name, src in (('math-units.js', UNITS_JS), ('math-engine.js', ENG_JS), ('index inline', INLINE)):
    try:
        esprima.parseScript(src)
    except Exception as e:
        syn_errs.append((name, str(e)))
check('A2.1 esprima syntax pass: math-units.js, math-engine.js, inline', not syn_errs, syn_errs)
check('A2.2 math scripts have no DOM/localStorage dependency',
      'localStorage' not in ENG_JS and 'document.' not in ENG_JS and 'window.CWM =' in ENG_JS)
check('A2.3 no external URLs in index.html / math files',
      all('http://' not in s and 'https://' not in s for s in (HTML, UNITS_JS, ENG_JS)))
check('A2.4 no alert/confirm/prompt calls in new code',
      not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE) and not re.search(r'\b(alert|confirm|prompt)\s*\(', ENG_JS))
check('A2.5 Phase A math engine has no audio; English sprite + lazy Korean sprite are the only two local <audio> tags',
      '<audio' not in ENG_JS and '.mp3' not in ENG_JS and HTML.count('<audio') == 2
      and 'en-sprite-e1.mp3' in HTML and '<audio id="ko-audio" preload="none">' in HTML)
check('A2.6 old myth word 밝은 absent from index.html', '밝은' not in HTML)
check('A2.7 math script tags load in order units -> engine -> inline',
      HTML.index('<script src="math-units.js"></script>') < HTML.index('<script src="math-engine.js"></script>'))
check('A2.8 inline math wiring uses master-plan key prefixes',
      all(k in INLINE for k in ["'cwma_card_'", "'cwma_stats'", "'cwma_err_'", "'cwma_best_'", "'cwq_band'", "'cwq_cap_min'"]))
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
bundle = sum(os.path.getsize(os.path.join(APP, f)) for f in app_files if f == 'index.html' or f.startswith('imgdata-') or f in ('math-units.js', 'math-engine.js'))
print('  files in mini-app folder: %d, runtime bundle: %d bytes (%.2f MB)' % (len(app_files), bundle, bundle / 1024 / 1024))
check('A3.1 folder file count at most 82 (v9 adds toddler-play-data.js · toddler-play.js)', len(app_files) <= 82, len(app_files))
check('A3.2 runtime bundle under 3.4 MB (v8 다자녀 저장 고도화 adds ~40KB)', bundle < int(3.4 * 1024 * 1024), bundle)
check('A3.3 math engine files are compact (units<40KB, engine<130KB)',
      len(UNITS_JS.encode()) < 40000 and len(ENG_JS.encode()) < 130000, (len(UNITS_JS.encode()), len(ENG_JS.encode())))

# ============================================================================
# B. 생성기 퍼지 — 26유닛 × 3난이도 × 50 = 3,900문항
# ============================================================================
print('\n=== B. GENERATORS: 3,900 SAMPLES + INDEPENDENT CHECKER ===')


def rnd_unit(x, unit):
    return int(math.floor(x / unit + 0.5)) * unit


def expected_from_verify(q):
    v = q['verify']; k = v['kind']; a = v['args']
    if k == 'count': return a[0]
    if k == 'compare':
        x, y, mode = a
        bigger = '왼쪽' if x > y else '오른쪽'
        smaller = '오른쪽' if x > y else '왼쪽'
        return bigger if mode == 'more' else smaller
    if k == 'bond': return a[0] - a[1]
    if k == 'add': return a[0] + a[1]
    if k == 'sub': return a[0] - a[1]
    if k == 'parity': return '짝수' if a[0] % 2 == 0 else '홀수'
    if k == 'placeval':
        n, var = a
        return {'ones': n % 10, 'number': n, 'tens_digit': (n // 10) % 10, 'tens_count': n // 10}[var]
    if k == 'mul': return a[0] * a[1]
    if k == 'div':
        assert a[0] % a[1] == 0
        return a[0] // a[1]
    if k == 'divrem':
        assert 0 < a[0] % a[1] < a[1]
        return '%d … %d' % (a[0] // a[1], a[0] % a[1])
    if k == 'seq':
        x, y, z, o1, o2 = a
        t = x + y if o1 == '+' else x - y
        return t + z if o2 == '+' else t - z
    if k == 'missing':
        t = a[0]
        if t in ('a+b', 'b+a'): return a[2] - a[1]
        if t == 'a-b': return a[1] - a[2]
        if t == 'b-a': return a[2] + a[1]
    if k == 'estimate':
        x, y, op, unit = a
        A, B = rnd_unit(x, unit), rnd_unit(y, unit)
        return A + B if op == '+' else A - B
    if k == 'expr':
        first, second = a
        def apply(op, p, r):
            if op == 'add': return p + r
            if op == 'sub': return p - r
            if op == 'mul': return p * r
            if op == 'div':
                assert p % r == 0
                return p // r
        t = apply(first[0], first[1], first[2])
        l = t if second[1] is None else second[1]
        r = t if second[2] is None else second[2]
        return apply(second[0], l, r)
    if k == 'fracname': return '1/%d' % a[0]
    if k == 'fracpart': return '%d/%d' % (a[1], a[0])
    if k == 'fraccmp': return '1/%d' % min(a[0], a[1])
    raise Exception('unknown verify kind ' + k)


NS_WRAP = '<root xmlns="http://www.w3.org/2000/svg">'
NS_STRIP = '{http://www.w3.org/2000/svg}'


def svg_bounds_issues(svg):
    root = ET.fromstring(NS_WRAP + svg + '</root>')
    bad = []
    for part in list(root):
        vb = part.attrib.get('viewBox') or part.attrib.get('viewbox')
        W_, H_ = map(float, vb.split()[2:4])
        for el in part.iter():
            tag = el.tag.replace(NS_STRIP, '')
            at = el.attrib

            def num(k):
                try:
                    return float(at.get(k))
                except Exception:
                    return None
            if tag == 'rect':
                x, y, w, h = num('x'), num('y'), num('width'), num('height')
                if None not in (x, y, w, h) and (x < -2 or y < -2 or x + w > W_ + 2 or y + h > H_ + 2):
                    bad.append((tag, x, y, w, h))
            elif tag == 'circle':
                cx, cy, r = num('cx'), num('cy'), num('r')
                if None not in (cx, cy, r) and (cx - r < -2 or cy - r < -2 or cx + r > W_ + 2 or cy + r > H_ + 2):
                    bad.append((tag, cx, cy, r))
            elif tag == 'text':
                x, y = num('x'), num('y')
                if None not in (x, y) and (x < 2 or x > W_ - 2 or y < 2 or y > H_ + 2):
                    bad.append((tag, x, y, el.text))
            elif tag == 'line':
                xs = [num('x1'), num('x2')]; ys = [num('y1'), num('y2')]
                if None not in xs + ys and (min(xs) < -2 or max(xs) > W_ + 2 or min(ys) < -2 or max(ys) > H_ + 2):
                    bad.append((tag, xs, ys))
    return bad


B_FAIL = []
B_TAGS = {}
B_COUNT = 0
B_SAMPLES = {}
for u in UNITS:
    uid = u['id']
    skill_keys = {s['key'] for s in u['skills']}
    for d in (1, 2, 3):
        for i in range(50):
            seed = 1000 * d + i * 37 + 11
            q = json.loads(EC.eval('JSON.stringify(CWM.gen(%s,%d,%d))' % (json.dumps(uid), d, seed)))
            svg = EC.eval('CWM.svgFor(CWM.gen(%s,%d,%d))' % (json.dumps(uid), d, seed))
            B_COUNT += 1
            try:
                assert q['unit'] == uid and q['skill'] in skill_keys
                assert isinstance(q['prompt'], str) and q['prompt'].strip()
                assert 'NaN' not in q['prompt'] and 'undefined' not in q['prompt'] and 'null' not in q['prompt']
                ans = q['answer']; ch = q['choices']
                assert isinstance(ans, (int, str)) and not isinstance(ans, bool)
                assert isinstance(ch, list) and 2 <= len(ch) <= 4
                assert ans in ch, ('answer not in choices', q['prompt'], ans, ch)
                assert len(set(map(str, ch))) == len(ch), ('duplicate choices', ch)
                for c in ch:
                    if isinstance(c, (int, float)):
                        assert int(c) == c and c >= 0, ('bad numeric choice', c, q['prompt'])
                    assert 'NaN' not in str(c) and 'None' not in str(c)
                for c in ch:
                    if c != ans:
                        tg = q['errMap'].get(str(c))
                        assert tg in ERRS, ('tag missing/unknown', c, tg, q['prompt'])
                        B_TAGS.setdefault(tg, set()).add(str(c))
                assert set(q['patterns']) == set(q['errMap'].values())
                assert q['explain']['rule'].strip() and len(q['explain']['steps']) >= 1
                assert q['manip'] and q['manip'].get('type')
                exp = expected_from_verify(q)
                assert exp == ans, ('verify mismatch', q['verify'], exp, ans, q['prompt'])
                assert svg.startswith('<svg') and svg.endswith('</svg>')
                assert 'NaN' not in svg and 'undefined' not in svg and 'null' not in svg
                assert len(svg) > 200
                for part in re.findall(r'<svg.*?</svg>', svg, re.S):
                    ET.fromstring(NS_WRAP + part + '</root>')
                bad = svg_bounds_issues(svg)
                assert not bad, ('svg out of viewBox', bad[:3], q['prompt'])
            except AssertionError as e:
                B_FAIL.append((uid, d, seed, str(e)))
                if len(B_FAIL) > 12:
                    break
        if len(B_FAIL) > 12:
            break
    if len(B_FAIL) > 12:
        break

check('B1.1 all 26 units x 3 difficulties x 50 = 3,900 generated questions valid', B_COUNT == 3900 and not B_FAIL, B_FAIL[:6])
check('B1.2 every generated SVG parses as XML and stays inside its viewBox', not B_FAIL, B_FAIL[:3])
check('B1.3 every wrong choice is mapped to a known error tag', all(t in ERRS for t in B_TAGS), [t for t in B_TAGS if t not in ERRS])
check('B1.4 every error tag reachable in generated distractors', set(B_TAGS) == set(ERRS), set(ERRS) - set(B_TAGS))

# 결정성 (같은 시드 → 같은 문제)
qa = EC.eval('JSON.stringify(CWM.gen("m_mul_2d2d", 3, 424242))')
qb = EC.eval('JSON.stringify(CWM.gen("m_mul_2d2d", 3, 424242))')
check('B1.5 deterministic by seed (same seed -> identical question)', qa == qb)

# genSkill 54개 스킬 · genFact
skill_ids = json.loads(EC.eval('JSON.stringify(CWM.allSkillIds())'))
bad_skill = []
for sid in skill_ids:
    key = sid[5:]
    want_unit = json.loads(EC.eval('JSON.stringify(CWM.skillByKey(%s).unit)' % json.dumps(key)))
    for d in (1, 2, 3):
        q = json.loads(EC.eval('JSON.stringify(CWM.genSkill(%s,%d,%d))' % (json.dumps(key), d, 7 + d)))
        if q['skill'] != key or q['answer'] not in q['choices'] or len(set(map(str, q['choices']))) != len(q['choices']) or q['unit'] != want_unit:
            bad_skill.append((key, d, q['skill'], q['unit'], want_unit))
check('B2.1 genSkill works for all 54 micro-skills (skill matches card id)', len(skill_ids) == 54 and not bad_skill, bad_skill[:5])
bad_fact = []
for a in range(0, 10):
    for b in range(1, 10):
        q = json.loads(EC.eval('JSON.stringify(CWM.genFact("%dx%d", 5))' % (a, b)))
        if q['answer'] != a * b or q['answer'] not in q['choices'] or q.get('fact') != '%dx%d' % (a, b):
            bad_fact.append((a, b, q['answer']))
check('B2.2 genFact works for all 0..9 x 1..9 facts', not bad_fact, bad_fact[:5])

# ============================================================================
# C. 오류 패턴 분류
# ============================================================================
print('\n=== C. ERROR-PATTERN CLASSIFICATION ===')
BINARY = {'compare_swap', 'even_odd_swap'}
insufficient = [(t, len(v)) for t, v in B_TAGS.items() if len(v) < (2 if t in BINARY else 3)]
check('C1.1 each tag has >=3 representative wrong answers (binary tags >=2)', not insufficient, insufficient)

# 대표 오답 3개씩 실제 생성 문항에서 골라 classifyError 확인
C_FAIL = []
C_DONE = {}
for u in UNITS:
    uid = u['id']
    for d in (1, 2, 3):
        for i in range(120):
            seed = 50000 * d + i * 131 + 3
            q = json.loads(EC.eval('JSON.stringify(CWM.gen(%s,%d,%d))' % (json.dumps(uid), d, seed)))
            for c in q['choices']:
                if c != q['answer'] and str(c) in q['errMap']:
                    tg = q['errMap'][str(c)]
                    done = C_DONE.setdefault(tg, set())
                    if len(done) < (2 if tg in BINARY else 3) and str(c) not in done:
                        got = EC.eval('CWM.classifyError(%s, %s)' % (json.dumps(q, ensure_ascii=False), json.dumps(c, ensure_ascii=False)))
                        if got != tg:
                            C_FAIL.append((tg, c, got))
                        done.add(str(c))
        if all(len(C_DONE.get(t, set())) >= (2 if t in BINARY else 3) for t in ERRS):
            break
    if all(len(C_DONE.get(t, set())) >= (2 if t in BINARY else 3) for t in ERRS):
        break
check('C1.2 simulated wrong answers classify to the exact expected tag (all 26 tags)',
      not C_FAIL and all(t in C_DONE for t in ERRS), (C_FAIL[:5], set(ERRS) - set(C_DONE)))

# 마스터플랜 대표 예시 (자릿수 오류 규칙)
master_plan_examples = {
    'smaller_from_larger 52-17 -> 45': EC.eval('CWM._helpers.smallerFromLarger3(52,17)') == 45,
    'smaller_from_larger 326-117 -> 211': EC.eval('CWM._helpers.smallerFromLarger3(326,117)') == 211,
    'borrow_no_decrement 62-28 -> 44': EC.eval('CWM._helpers.borrowNoDecrement3(62,28)') == 44,
    'borrow_across_zero 602-437 != 165': EC.eval('CWM._helpers.borrowAcrossZero(602,437)') != 165 and EC.eval('CWM._helpers.borrowAcrossZero(602,437)') == 275,
    'classify 27+15=32 -> forgot_carry': EC.eval('CWM.classifyError({unit:"m_add2_carry",answer:42,errMap:{"32":"forgot_carry"}}, 32)') == 'forgot_carry',
    'digit rule: answer+-1 -> off_by_1 (errMap empty)': EC.eval('CWM.classifyError({unit:"m_add2_carry",answer:42,errMap:{}}, 43)') == 'off_by_1',
    'digit rule: answer-10 on add2_carry -> forgot_carry': EC.eval('CWM.classifyError({unit:"m_add2_carry",answer:42,errMap:{}}, 32)') == 'forgot_carry',
    'unknown far-off number -> null (not stored)': EC.eval('CWM.classifyError({unit:"m_add2_carry",answer:42,errMap:{}}, 99)') is None,
}
check('C2.1 master-plan representative error examples', all(master_plan_examples.values()), {k: v for k, v in master_plan_examples.items() if not v})
check('C2.2 classifyError never maps a correct answer to a tag',
      EC.eval('CWM.classifyError({unit:"m_add2_carry",answer:42,errMap:{"32":"forgot_carry"}}, 42)') is None)

# ============================================================================
# D. mock-DOM — 통합 학습 홈 · 과목 세그먼트 탭 · 이어하기 · 밴드 · 하루 상한 · 기존 14키 호환
# ============================================================================
print('\\n=== D. MOCK-DOM: UNIFIED HOME, SUBJECT TABS, BAND, CAP, 14-KEY BACKWARD COMPAT ===')
p = Page(dict(FIX14))
raw0 = p.jsj('__storageRaw()')
check('D1.1 load with 14 Maxi keys: zero localStorage writes', p.js('__writeLog()') == '[]', p.js('__writeLog()'))
check('D1.2 storage is byte-identical to the 14-key fixture after load', raw0 == FIX14,
      {k: (raw0.get(k), FIX14.get(k)) for k in FIX14 if raw0.get(k) != FIX14.get(k)})
check('D1.3 unified home visible by default with the Korean panel (tab 국어); math/en panels hidden',
      p.js('__byId("hub-home").hidden') is False and p.js('__byId("ko-home").hidden') is False
      and p.js('__byId("ma-home").hidden') is True and p.js('__byId("en-home").hidden') is True)
check('D1.4 4 subject segment tabs (국어/수학/영어/놀이)', p.js('__qa("#subject-tabs .subject-tab").length') == 4
      and p.jsj('__qa("#subject-tabs .subject-tab").map(function(e){ return e.getAttribute("data-subject"); })') == ['ko', 'ma', 'en', 'play'])
check('D1.5 Korean/math/English tabs live (no disabled) · English badge E0~E6 + 하트워드 in en-head',
      p.js('!!__q(".subject-tab[data-subject=\\"ko\\"]") && !!__q(".subject-tab[data-subject=\\"ma\\"]")')
      and p.js('!!__q("button.subject-tab[data-subject=\\"en\\"]")')
      and p.js('__q(".subject-tab[data-subject=\\"en\\"]").getAttribute("aria-disabled")') is None
      and p.js('__q(".subject-tab[data-subject=\\"en\\"]").disabled') is False
      and 'E0~E6 + 하트워드' in p.js('__text("[data-testid=\\"en-badge\\"]")'))
check('D1.6 English panel head has 6 stat chips (단어 600 · 하트워드 220 · 문장 91) · no <a> in home',
      p.js('__qa("#en-head [data-stat-row=\\"en-head\\"] .stat-item").length') == 6
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"words\\"] b")') == '600'
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"hw\\"] b")') == '220'
      and p.js('__text("#en-head [data-stat-row=\\"en-head\\"] [data-stat=\\"sentences\\"] b")') == '91'
      and p.js('__qa("#hub-home a").length') == 0)
check('D1.7 home shows Korean master 0/1000 (quiz card) + math 26 units / 54 skills (ma-head)',
      '마스터 0 / 1000' in p.js('__text("#ko-modes [data-ko-mode=\\"quiz\\"] .ko-mode-stat")')
      and '26단원' in p.js('__text("#ma-head")') and '스킬 54개' in p.js('__text("#ma-head")')
      and '마스터' in p.js('__text("#ko-modes [data-ko-mode=\\"quiz\\"]")'))
band_chips = p.jsj('__texts("#hub-greet .band-chip")')
check('D1.8 band chips: 만 4세 ~ 초3 (7) · default suggested 초1 without writing cwq_band',
      band_chips == ['만 4세', '만 5세', '만 6세', '만 7세', '초1', '초2', '초3'] and p.js('__q("#hub-greet .band-chip.is-on").textContent') == '초1'
      and 'cwq_band' not in raw0, band_chips)
check('D1.9 daily cap indicator shown (g1 default 15분), no countdown timer anywhere',
      p.js('!!__q("#hub-today [data-testid=\\"cap-note\\"]")')
      and '15분 기준' in p.js('__text("#hub-today [data-testid=\\"cap-note\\"]")')
      and '타이머로 재촉하지 않아요' in p.js('__text("#hub-today [data-testid=\\"cap-note\\"]")')
      and 'setInterval' not in INLINE and 'countdown' not in INLINE.lower())
check('D1.10 tapping the English tab switches the panel in place with zero storage writes (hub stays)',
      p.js('__click(".subject-tab[data-subject=\\"en\\"]")') is True
      and p.js('__byId("en-home").hidden') is False and p.js('__byId("ko-home").hidden') is True
      and p.js('__byId("hub-home").hidden') is False
      and p.js('__qa("#en-modes [data-en-learn]").length') == 3 and p.js('__byId("en-learn-pic") !== null')
      and p.js('__storageRaw().cwq_band') is None
      and p.js('__writeLog()') == '[]')

# 과목 전환: 국어 패널 (세그먼트 탭 1탭)
p.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
check('D2.1 Korean tab switches panel in place (ko panel visible, hub header/tabs remain)', p.js('__byId("ko-home").hidden') is False and p.js('__byId("hub-home").hidden') is False and p.js('__byId("en-home").hidden') is True)
check('D2.2 Korean panel: summary strip 3 tiles · 7 categories · 1000 words note · 3 core cards(quiz·dict·read) · aux(vocab·diag) in 더 보기',
      p.js('__qa("#summary-strip .sum-tile").length') == 3 and p.js('__qa("#cat-grid .cat-card").length') == 7
      and '1000개' in p.js('__byId("levels-note").textContent')
      and p.jsj('Array.prototype.map.call(__qa("#ko-modes [data-ko-mode]"), function(e){ return e.getAttribute("data-ko-mode"); })') == ['quiz', 'dict', 'read']
      and p.jsj('Array.prototype.map.call(__qa("#ko-aux-modes [data-ko-mode]"), function(e){ return e.getAttribute("data-ko-mode"); })') == ['vocab', 'diag'])
check('D2.2b tapping 맞춤법 퀴즈 starts play directly (no path-level) — play toolbar shows 3 difficulty chips, mid is-on (초1)',
      p.js('__click("[data-ko-mode=\\"quiz\\"]")') is True
      and p.js('__byId("screen-play").hidden') is False and p.js('__byId("path-level").hidden') is True
      and p.js('__qa("#quiz-tiers [data-path-tier]").length') == 3
      and p.js('__q("#quiz-tiers [data-path-tier=\\"mid\\"]").classList.contains("is-on")')
      and p.js('CWQ_TEST.state().round.mode') == 'level' and p.js('CWQ_TEST.state().round.level') == 'medium')
p.js('__click("#btn-quit")')
check('D2.3 quit returns to the unified home (ko panel visible, play hidden)', p.js('__byId("hub-home").hidden') is False and p.js('__byId("ko-home").hidden') is False and p.js('__byId("screen-play").hidden') is True)

# 밴드 선택 → cwq_band 저장 → 수학 패널 추천·정렬 변화
p.js('__click("#hub-greet .band-chip[data-band=\\"age5\\"]")')
check('D3.1 tapping band saves cwq_band=age5 and reflects on home', p.js('__storageRaw().cwq_band') == 'age5' and p.js('__q("#hub-greet .band-chip.is-on").textContent') == '만 5세')
p.js('__click(".subject-tab[data-subject=\\"ma\\"]")')
check('D3.2 math panel: 오늘의 수학 없음 · 단원 학습 5그룹·26단원 카드가 접힘 없이 바로 보임 + 내 나이 그룹(age5) 맨 위 하이라이트',
      p.js('__byId("ma-home").hidden') is False and p.js('__byId("ma-learn-daily") === null') and p.js('__byId("ma-learn-units") === null')
      and p.jsj('Array.prototype.map.call(__qa("#ma-modes [data-ma-group]"), function(e){ return e.getAttribute("data-ma-group"); })') == ['age5', 'age6', 'g1', 'g2', 'g3']
      and p.js('__qa("#ma-home .ma-unit").length') == 26
      and p.js('__q("#ma-group-age5").classList.contains("is-mine")'))
p.js('__click("#ma-learn-units-age5")')
age5_units = [u['id'] for u in UNITS if 'age5' in u['bands']]
check('D3.2b 단계별 보기 → Level 3 defaults to age5 추천(쉬움) 8유닛 + 전체 칩으로 26유닛',
      p.js('__qa("#path-level [data-ma-unit]").length') == 8
      and p.js('__q("#path-level [data-path-tier=\\"easy\\"]").classList.contains("is-reco")')
      and p.js('__q("#path-level [data-path-tier=\\"mid\\"]") !== null'))
band_units = json.loads(p.js('JSON.stringify(Array.prototype.map.call(__qa("#path-level .ma-unit.is-band"), function(e){ return e.getAttribute("data-ma-unit"); }))'))
check('D3.3 age5 band highlights exactly the 4 누리과정 units', sorted(band_units) == sorted(age5_units) and len(band_units) == 4, band_units)
check('D3.4 math head recommends age5 with 5-question round', '만 5세' in p.js('__text("#ma-head")') and '5문제' in p.js('__text("#ma-head")'))
p.js('__click("#path-back")')
p.js('__click("#hub-greet .band-chip[data-band=\\"g3\\"]")')
g3_units = [u['id'] for u in UNITS if 'g3' in u['bands']]
check('D3.5 switching to 초3 saves cwq_band=g3', p.js('__storageRaw().cwq_band') == 'g3')
check('D3.5b 내 나이 그룹(초3=g3)이 맨 위로 정렬된다',
      p.jsj('Array.prototype.map.call(__qa("#ma-modes [data-ma-group]"), function(e){ return e.getAttribute("data-ma-group"); })') == ['g3', 'age5', 'age6', 'g1', 'g2']
      and p.js('__q("#ma-group-g3").classList.contains("is-mine")'))
p.js('__click("#ma-learn-units-g3")')
p.js('__click("#path-level [data-path-tier=\\"all\\"]")')
check('D3.6 all unit cards carry number, standard code and mastery bar (전체 26유닛)',
      p.js('__qa("#path-level .ma-unit .ma-unit-std").length') == 26 and p.js('__qa("#path-level .ma-unit .mini-bar").length') == 26)
p.js('__click("#path-back")')

# 하루 상한 칩
p.js('__click("#hub-today .cap-chip[data-cap=\\"20\\"]")')
check('D4.1 cap chip saves cwq_cap_min=20', p.js('__storageRaw().cwq_cap_min') == '20' and '20분' in p.js('__q("#hub-today .cap-chip.is-on").textContent'))
# D4.2: 상한 도달 문구는 날짜에 기대지 않도록 오늘 날짜 기록 3판을 넣은 새 페이지에서 확인 (3×4분=12분 ≥ 10분)
now_ms_d4 = int(datetime.datetime.now().timestamp() * 1000)
seed_d4 = {k: v for k, v in FIX14.items() if not k.startswith('cwq_history_')}
for i in range(3):
    seed_d4['cwq_history_%d' % (now_ms_d4 - 60000 - i)] = json.dumps({'mode': 'level', 'level': 'easy', 'score': 5, 'total': 5, 't': now_ms_d4 - 60000 - i})
p_d4 = Page(seed_d4)
p_d4.js('__click("#hub-today .cap-chip[data-cap=\\"10\\"]")')
check('D4.2 rounds reaching the cap show gentle cap-reached note (no penalty)',
      '오늘은 여기까지' in p_d4.js('__text("#hub-today")') and p_d4.js('__storageRaw().cwq_cap_min') == '10')
check('D4.3 existing 14 fixture keys untouched by settings interactions',
      all(p.jsj('__storageRaw()')[k] == FIX14[k] for k in FIX14))

# 국어 흐름이 통합 홈 구조에서도 그대로 + 기존 키 의미 불변
p.js('__click(".subject-tab[data-subject=\\"ko\\"]")')
p.js('__click("[data-ko-mode=\\"quiz\\"]")')
p.js('__click("#quiz-tiers [data-play-tier=\\"easy\\"]")')
check('D5.1 Korean round still launches from Korean panel (difficulty chip restarts easy)',
      p.js('__byId("screen-play").hidden') is False and p.js('__byId("play-count").textContent') == '1 / 10'
      and p.js('CWQ_TEST.state().round.level') == 'easy')
p.js('__answer(false)')
p.js('__byId("btn-next").click()')
for _ in range(9):
    p.js('__answer(true); var nb = __byId("btn-next"); if (nb) nb.click();')
raw1 = p.jsj('__storageRaw()')
st1 = p.jsj('__storage()')
check('D5.2 Korean round finishes with result screen', p.js('__byId("screen-result").hidden') is False)
check('D5.3 Korean stats advanced from fixture (rounds 9, answered 69, correct 60)',
      st1['cwq_stats']['rounds'] == 9 and st1['cwq_stats']['answered'] == 69 and st1['cwq_stats']['correct'] == 60, st1.get('cwq_stats'))
check('D5.4 untouchable fixture keys (best/cards) still byte-identical',
      all(raw1[k] == FIX14[k] for k in FIX14 if k != 'cwq_stats' and not k.startswith('cwq_history_') and k != 'cwq_stats'))
check('D5.5 new Korean history entry carries sub:ko while old 8 entries stay unchanged',
      sum(1 for k in raw1 if k.startswith('cwq_history_')) == 9
      and all(raw1[k] == FIX14[k] for k in FIX14 if k.startswith('cwq_history_'))
      and any(v.get('sub') == 'ko' for k, v in st1.items() if k.startswith('cwq_history_') and k not in FIX14))
check('D5.6 records tab still lists the 8 legacy entries (no sub = Korean) without breaking',
      (p.js('__click(".dock-btn[data-tab=\\"records\\"]")') or True)
      and p.js('__qa("#view-records .hist-row").length') == 9)
check('D5.7 records still shows Korean parent summary from fixture (8 rounds untouched)',
      '59' in p.js('__texts("#view-records .stat strong")[1]') or '69' in p.js('__texts("#view-records .stat strong")[1]'))

# ============================================================================
# E. mock-DOM — 수학 풀이 · SRS · 오류 태그 · 사실 카드
# ============================================================================
print('\n=== E. MOCK-DOM: MATH ROUND, SRS, ERROR TAGS ===')
seed = dict(FIX14)
seed['cwq_band'] = 'g1'
p = Page(seed)
now_ms = int(datetime.datetime.now().timestamp() * 1000)
p.js('__click(".subject-tab[data-subject=\\"ma\\"]")')
p.js('CWQ_TEST.ma.open("ma", "daily")')
p.js('__click("#path-level [data-path-tier=\\"mid\\"]")')
check('E1.1 today\'s math round starts (g1: 8 questions, 4 on screen)',
      p.js('__byId("ma-play").hidden') is False and p.js('__byId("ma-play-count").textContent') == '1 / 8'
      and p.js('__qa("#ma-choices .ma-choice").length') >= 2, p.js('__byId("ma-play-count").textContent'))
check('E1.2 chip says 오늘의 수학, stage holds inline SVG manipulative, prompt & choices filled',
      p.js('__byId("ma-play-chip").textContent') == '오늘의 수학' and p.js('!!__q("#ma-stage svg.ma-svg")')
      and len(p.js('__byId("ma-prompt").textContent')) > 2)
check('E1.3 math separate screen: Korean screen-play/result stay hidden, is-playing true',
      p.js('__byId("screen-play").hidden') is True and p.js('__byId("screen-result").hidden') is True
      and p.js('document.body.classList.contains("is-playing")') is True)
q_first = p.jsj('__maQ()')
check('E1.4 first question carries unit/skill/explain/manip/verify metadata',
      bool(q_first['unit']) and bool(q_first['skill']) and q_first['explain']['rule'] and len(q_first['explain']['steps']) >= 1 and q_first['manip']['type'])
p.js('__pickMa(true)')
q_done = q_first
fb_cls = p.js('__byId("ma-feedback").className')
check('E1.5 correct answer -> ok feedback with rule + step-by-step (+ reveal SVG when the unit has one)',
      'show' in fb_cls and 'ok' in fb_cls and p.js('__q("#ma-feedback .fb-rule").textContent') == q_done['explain']['rule']
      and p.js('__qa("#ma-feedback .ma-fb-steps li").length') >= 1
      and (not q_done.get('reveal') or p.js('!!__q("#ma-feedback .ma-fb-reveal svg.ma-svg")')))
check('E1.6 sticky next-bar shows 다음 문제 after answering (outside feedback)',
      p.js('__byId("next-bar").hidden') is False and p.js('!!__byId("btn-next")') and p.js('__q("#ma-feedback #btn-next")') is None
      and p.js('__byId("btn-next").textContent') == '다음 문제 →')
card_after = p.jsj('__storage()')
skill_id = 'cwma_card_ma:s:' + q_done['skill']
check('E1.7 correct answer -> cwma_card_<skill> box 1, due +1 day, okCount 1',
      skill_id in card_after and card_after[skill_id]['box'] == 1 and card_after[skill_id]['okCount'] == 1
      and abs((card_after[skill_id]['due'] - p.js('Date.now()')) - 1 * DAY) < 5000, card_after.get(skill_id))
# 두 번째 문제는 일부러 틀림
p.js('__byId("btn-next").click()')
q_wrong = p.jsj('__pickMa(false)')
fb_cls = p.js('__byId("ma-feedback").className')
wrong_key = str([c for c in q_wrong['choices'] if str(c) != str(q_wrong['answer'])][0])
exp_tag = q_wrong['errMap'][wrong_key]
check('E1.8 wrong answer -> no feedback with rule, steps and friendly error-tag hint',
      'show' in fb_cls and 'no' in fb_cls and p.js('__q("#ma-feedback .fb-rule").textContent') == q_wrong['explain']['rule']
      and p.js('!!__q("#ma-feedback .ma-fb-tag")') and q_wrong['explain']['steps'][0] in p.js('__text("#ma-feedback")'))
st_after_wrong = p.jsj('__storage()')
err_card = st_after_wrong.get('cwma_card_ma:s:' + q_wrong['skill'])
check('E1.9 wrong answer -> box 0, wrongCount 1, card err[tag]++',
      err_card and err_card['box'] == 0 and err_card['wrongCount'] >= 1 and err_card.get('err', {}).get(exp_tag) == 1, err_card)
check('E1.10 error-pattern keys cwma_err_<tag> and cwma_stats.byErr updated together',
      st_after_wrong.get('cwma_err_' + exp_tag, {}).get('n') == 1
      and st_after_wrong.get('cwma_stats', {}).get('byErr', {}).get(exp_tag) == 1, (st_after_wrong.get('cwma_err_' + exp_tag), exp_tag))
p.js('__byId("btn-next").click()')
# 나머지 6문제는 맞춤
for _ in range(6):
    p.js('__maAnswer(true)')
check('E1.11 math result screen shown after last question (결과 보기 →)',
      p.js('__byId("ma-result").hidden') is False and p.js('__byId("ma-play").hidden') is True
      and p.js('__byId("next-bar").hidden') is True)
st2 = p.jsj('__storage()')
check('E1.12 math round stats: rounds 1, answered 8, correct 7 (accuracy 88%)',
      st2['cwma_stats']['rounds'] == 1 and st2['cwma_stats']['answered'] == 8 and st2['cwma_stats']['correct'] == 7, st2.get('cwma_stats'))
ma_hist = [(k, v) for k, v in st2.items() if k.startswith('cwq_history_') and isinstance(v, dict) and v.get('sub') == 'ma']
check('E1.13 history entry written with sub:ma, mode ma-mix, score 7/8',
      len(ma_hist) == 1 and ma_hist[0][1]['mode'] == 'ma-mix' and ma_hist[0][1]['score'] == 7 and ma_hist[0][1]['total'] == 8, ma_hist)
check('E1.14 streak written (shared across subjects) and existing 14 keys untouched by the math round',
      st2.get('cwq_streak', {}).get('count') == 1
      and all(st2[k] == json.loads(FIX14[k]) for k in FIX14), [k for k in FIX14 if st2.get(k) != json.loads(FIX14[k])])
check('E1.15 result screen lists the missed question with friendly tag label and retry button',
      '이번에 틀린 문제' in p.js('__text("#ma-result")') and p.js('!!__byId("mares-mistakes")')
      and p.js('!!__byId("mares-retry")') and p.js('!!__byId("mares-home")'))
p.js('__click("#mares-mistakes")')
check('E1.16 retry-mistakes launches round with only the missed question',
      p.js('__byId("ma-play").hidden') is False and '/ 1' in p.js('__byId("ma-play-count").textContent'))
p.js('__click("#ma-btn-quit")')
check('E1.17 quit math round returns to math home, hides next-bar, no history added',
      p.js('__byId("ma-home").hidden') is False and p.js('__byId("next-bar").hidden') is True
      and len([k for k in p.jsj('__storage()') if k.startswith('cwq_history_') and k not in FIX14]) == 1)

# 단위 유닛 시작 → 최고 기록 cwma_best_<unit>
p.js('__click("#ma-learn-units-g1")')
p.js('__click("#path-level [data-path-tier=\\"mid\\"]")')
p.js('__click("#path-level [data-ma-unit=\\"m_add2_carry\\"]")')
check('E2.1 unit card launches that unit (chip = unit short name)', p.js('__byId("ma-play-chip").textContent') == '받아올림 +'
      and p.js('__byId("ma-play-count").textContent') == '1 / 8')
p.js('__pickMa(true)')
check('E2.1b carry addition feedback reveals the vertical column with carry mark',
      p.js('!!__q("#ma-feedback .ma-fb-reveal svg.ma-svg")') and '올려요' in p.js('__text("#ma-feedback")'))
p.js('__byId("btn-next").click()')
for _ in range(7):
    p.js('__maAnswer(true)')
st3 = p.jsj('__storage()')
check('E2.2 perfect unit round -> cwma_best_<unit> 8/8 and cwma_stats rounds 2',
      st3.get('cwma_best_m_add2_carry', {}).get('score') == 8 and st3.get('cwma_stats', {}).get('rounds') == 2)
check('E2.3 unit history entry has mode ma-unit + unit id',
      any(isinstance(v, dict) and v.get('mode') == 'ma-unit' and v.get('unit') == 'm_add2_carry' and v.get('sub') == 'ma' for k, v in st3.items() if k.startswith('cwq_history_')))
p.js('__click("#mares-home")')
check('E2.4 수학 홈으로 returns to math home', p.js('__byId("ma-home").hidden') is False and p.js('__byId("ma-result").hidden') is True)

# ---- 라이트너 SRS (수학) 0→1→3→7→14→30일 ----
print('\n--- E3. Leitner SRS progression for math skills ---')
intervals = [0, 1, 3, 7, 14, 30]
seed2 = {'cwma_card_ma:s:add2_carry.ones': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0, 'manual': False, 'err': {}})}
p = Page(seed2)
check('E3.1 review badge counts due math cards', p.js('__byId("review-badge").hidden') is False and p.js('__byId("review-badge").textContent') == '1')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
check('E3.2 review tab shows Korean sections AND math review block',
      p.js('__qa("#view-review .srs-head").length') == 3 and p.js('!!__byId("ma-review-block")')
      and p.js('__qa("#ma-review-block .ma-srs-card").length') == 1 and p.js('__byId("btn-ma-review-all").disabled') is False)
check('E3.3 math review card shows unit title, skill label, box status',
      '받아올림 있는 두 자리 덧셈' in p.js('__text("#ma-review-block .ma-srs-card")')
      and '일의 자리 받아올림' in p.js('__text("#ma-review-block .ma-srs-card")') and '박스 0' in p.js('__text("#ma-review-block .ma-srs-card")'))
for box in [1, 2, 3, 4, 5]:
    if box > 1:
        c = p.jsj('__storage()["cwma_card_ma:s:add2_carry.ones"]')
        c['due'] = now_ms - 1000
        p.ctx.eval('localStorage.setItem("cwma_card_ma:s:add2_carry.ones", ' + json.dumps(json.dumps(c)) + ')')
        p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
    p.js('__byId("btn-ma-review-all").click()')
    q = p.jsj('__maAnswer(true)')
    card = p.jsj('__storage()["cwma_card_ma:s:add2_carry.ones"]')
    now_js = p.js('Date.now()')
    okk = card['box'] == box and abs((card['due'] - now_js) - intervals[box] * DAY) < 5000 and card['okCount'] == box and q['skill'] == 'add2_carry.ones'
    check('E3.4 correct -> box %d, due +%dd (key cwma_card_ma:s:add2_carry.ones)' % (box, intervals[box]), okk, (card, q.get('skill'), q.get('prompt')))
    if p.js('__byId("ma-result").hidden') is False:
        p.js('__click("#mares-home")')
# box 5 wrong → box 0
c = p.jsj('__storage()["cwma_card_ma:s:add2_carry.ones"]')
c['due'] = now_ms - 1000
p.ctx.eval('localStorage.setItem("cwma_card_ma:s:add2_carry.ones", ' + json.dumps(json.dumps(c)) + ')')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-ma-review-all").click()')
qw = p.jsj('__pickMa(false)')
card = p.jsj('__storage()["cwma_card_ma:s:add2_carry.ones"]')
now_js = p.js('Date.now()')
check('E3.5 wrong on box 5 -> box 0 due now, wrongCount 1, err tag stored on card',
      card['box'] == 0 and abs(card['due'] - now_js) < 5000 and card['wrongCount'] == 1
      and card.get('err', {}).get(qw['errMap'][str([cc for cc in qw['choices'] if str(cc) != str(qw['answer'])][0])]) == 1, card)
p.js('__byId("btn-next").click()')
p.js('__click("#mares-home")')

# ---- 이제 알아요 + 되돌리기 (수학) ----
seed3 = {'cwma_card_ma:s:mul.7': json.dumps({'box': 2, 'due': now_ms + 3 * DAY, 'wrongCount': 1, 'okCount': 2, 'last': now_ms - DAY, 'manual': False, 'err': {'weak_fact': 1}})}
p = Page(seed3)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
raw_before = p.js('localStorage.getItem("cwma_card_ma:s:mul.7")')
p.js('__click("[data-ma-master=\\"ma:s:mul.7\\"]")')
c = p.jsj('__storage()["cwma_card_ma:s:mul.7"]')
check('E4.1 이제 알아요 -> box 5, manual true, due +30d, err preserved',
      c['box'] == 5 and c['manual'] is True and abs((c['due'] - p.js('Date.now()')) - 30 * DAY) < 5000 and c.get('err', {}).get('weak_fact') == 1, c)
check('E4.2 undo toast shown', p.js('__byId("toast").hidden') is False and p.js('__byId("toast-undo").hidden') is False)
p.js('__byId("toast-undo").click()')
check('E4.3 undo restores exact previous card', p.js('localStorage.getItem("cwma_card_ma:s:mul.7")') == raw_before)

# ---- 구구단 사실 카드 승격 + 복습 due ----
seed4 = {'cwma_card_ma:s:mul.7': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0, 'manual': False, 'err': {}})}
p = Page(seed4)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-ma-review-all").click()')
q = p.jsj('__pickMa(false)')
fact_id = 'cwma_card_ma:f:' + q['fact']
st = p.jsj('__storage()')
check('E5.1 wrong times-table fact -> individual fact card cwma_card_ma:f:<a>x<b> created box 0',
      fact_id in st and st[fact_id]['box'] == 0 and st[fact_id]['wrongCount'] == 1, (fact_id, q.get('fact'), q.get('prompt')))
check('E5.2 both skill card and fact card are due now -> review badge counts 2', p.js('__byId("review-badge").textContent') == '2')
p.js('__byId("btn-next").click()')
p.js('__click("#mares-home")')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
check('E5.3 review block now lists 2 due math cards (skill + fact)',
      p.js('__qa("#ma-review-block .ma-srs-card").length') == 2 and '구구단' in p.js('__text("#ma-review-block")'))
# 정확히 그 사실 문제가 나오는지
p.js('__byId("btn-ma-review-all").click()')
due_facts = []
for _ in range(2):
    qq = p.jsj('__maQ()')
    due_facts.append(qq.get('fact'))
    p.js('__maAnswer(true)')
p.js('__click("#mares-home")') if p.js('__byId("mares-home")') else None
check('E5.4 due fact card regenerates the exact same fact question', fact_id.split(':')[-1] in due_facts, due_facts)

# ============================================================================
# F. 복습/도감/기록/효과음/next-bar 통합
# ============================================================================
print('\n=== F. REVIEW, DEX, RECORDS, SFX, NEXT-BAR ===')
now_ms = int(datetime.datetime.now().timestamp() * 1000)
seed5 = {
    'cwq_stats': json.dumps({'rounds': 3, 'answered': 30, 'correct': 16,
                             'byCat': {'vowel': {'a': 10, 'c': 2}, 'batchim': {'a': 10, 'c': 9}, 'sai': {'a': 10, 'c': 5}}}),
    'cwma_stats': json.dumps({'rounds': 2, 'answered': 10, 'correct': 6,
                              'bySkill': {'add2_carry.ones': {'a': 5, 'c': 2}, 'bond_to10.partner': {'a': 5, 'c': 4}},
                              'byErr': {'forgot_carry': 4, 'ten_bond_weak': 2, 'op_confusion': 1}}),
    'cwma_err_forgot_carry': json.dumps({'n': 4, 'last': now_ms - 1000}),
    'cwma_err_ten_bond_weak': json.dumps({'n': 2, 'last': now_ms - 1000}),
    'cwma_err_op_confusion': json.dumps({'n': 1, 'last': now_ms - 1000}),
    'cwma_card_ma:s:add2_carry.ones': json.dumps({'box': 1, 'due': now_ms - 1000, 'wrongCount': 2, 'okCount': 1, 'last': now_ms - DAY, 'manual': False, 'err': {'forgot_carry': 2}}),
    'cwma_card_ma:s:bond_to10.partner': json.dumps({'box': 5, 'due': now_ms + 20 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': now_ms - DAY, 'manual': False, 'err': {}}),
    'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 1, 'okCount': 0, 'last': now_ms - DAY, 'manual': False}),
    'cwq_best_easy': json.dumps({'score': 8, 'total': 10, 'pct': 80}),
}
p = Page(seed5)
check('F1.1 review badge = Korean due (1) + math due (1) = 2', p.js('__byId("review-badge").textContent') == '2')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
check('F1.2 review tab shows Korean due word + math due skill together without disturbing Korean groups',
      p.js('__qa("#view-review .srs-group").length') == 3 and p.js('__qa("#view-review .srs-head").length') == 3
      and '개미' in p.js('__text("#view-review .srs-group")') and '받아올림 있는 두 자리 덧셈' in p.js('__text("#ma-review-block")'))
check('F1.3 math review block shows due count, learning/master meta and start button (1 problem)',
      '지금 복습할 수학 스킬이 1개' in p.js('__text("#ma-review-block")') and '익히는 중 1개 · 마스터 1개' in p.js('__text("#ma-review-block")')
      and '(1문제)' in p.js('__text("#btn-ma-review-all")'))

p.js('__click(".dock-btn[data-tab=\\"records\\"]")')
ma_weak = p.jsj('__texts("#ma-records-block .ma-weak-name")')
check('F2.1 records keeps Korean parent summary selectors intact (7 prow, 2 weak-name)',
      p.js('__qa("#view-records .prow").length') == 7 and len(p.jsj('__texts("#view-records .weak-name")')) == 2)
check('F2.2 records adds math summary: 54 skills, 1 mastered', '54개 스킬 중' in p.js('__text("#ma-records-block")') and '1개' in p.js('__text("#ma-records-block")'))
ma_stat = p.jsj('__texts("#ma-records-block .ma-stat strong")')
check('F2.3 math stats block: 2 rounds / 10 answered / 60% accuracy', ma_stat == ['2', '10', '60%'], ma_stat)
check('F2.4 math error TOP 2 sorted by count: 받아올림 누락(4) then 10의 보수 약함(2)',
      len(ma_weak) == 2 and '받아올림 누락' in ma_weak[0] and '10의 보수 약함' in ma_weak[1] and '4번' in ma_weak[0], ma_weak)
check('F2.5 math weak row gives friendly description + recommended unit practice line',
      '올리는 것을' in p.js('__text("#ma-records-block")') and '받아올림 있는 두 자리 덧셈' in p.js('__text("#ma-records-block .ma-rec-line")'))
check('F2.6 math unit bars cover all 26 units', p.js('__qa("#ma-records-block .ma-urow").length') == 26)
check('F2.7 math records also rendered Korean unit stats (add2_carry accuracy 40%)',
      '정답률 40% (2/5)' in p.js('__text("#ma-records-block")'))
p.js('__click("[data-ma-weak=\\"forgot_carry\\"]")')
check('F2.8 TOP-2 연습하기 launches the recommended unit (m_add2_carry)',
      p.js('__byId("ma-play").hidden') is False and p.js('__byId("ma-play-chip").textContent') == '받아올림 +')
p.js('__click("#ma-btn-quit")')

# 도감은 그대로
p.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('F3.1 dex tab unchanged: 120 first page tiles of 1000', p.js('__qa("#dex-grid .dex-tile").length') == 120 and '1000' in p.js('__byId("dex-found").textContent'))

# 효과음: 수학에서도 Web Audio 효과음 + 끄면 무음 + 다음 문제 고정 막대
print('\n--- F4. SFX + sticky next-bar in math ---')
p = Page(sfx_stub=True)
check('F4.1 AudioContext still lazy on load (not created)', p.js('__AUDIO__.created') == 0 and p.js('__writeLog()') == '[]')
p.js('__click(".subject-tab[data-subject=\\"ma\\"]")')
p.js('__click("#ma-learn-units-g1")')
p.js('__click("#path-level [data-path-tier=\\"all\\"]")')
p.js('__click("#path-level [data-ma-unit=\\"m_mul_meaning\\"]")')
p.js('__pickMa(true)')
freqs = p.jsj('__AUDIO__.osc.map(function(o){ return o.frequency.value; })')
check('F4.2 correct math answer plays same ascending C5-E5-G5 chime', all(f in freqs for f in [523.25, 659.25, 783.99]) and p.js('__AUDIO__.created') >= 1, freqs)
p.ctx.eval('__AUDIO__.osc.length = 0')
p.js('__byId("btn-next").click()')
p.js('__pickMa(false)')
freqs = p.jsj('__AUDIO__.osc.map(function(o){ return o.frequency.value; })')
check('F4.3 wrong math answer plays gentle E4-C4 boop', 329.63 in freqs and 261.63 in freqs, freqs)
p.js('__byId("sfx-btn").click()')
check('F4.4 sfx toggle saves cwq_sfx=0 while in math screen', p.js('localStorage.getItem("cwq_sfx")') == '0')
p.js('__byId("btn-next").click()')
p.ctx.eval('__AUDIO__.osc.length = 0')
p.js('__pickMa(true)')
check('F4.5 sfx OFF: answering in math makes no sound', p.js('__AUDIO__.osc.length') == 0)
check('F4.6 math answer shows pinned next-bar with btn-next; leaving tab drops is-playing, returning restores it',
      p.js('__byId("next-bar").hidden') is False and p.js('!!__byId("btn-next")')
      and (p.js('__click(".dock-btn[data-tab=\\"dex\\"]")') or True) and p.js('document.body.classList.contains("is-playing")') is False
      and (p.js('__click(".dock-btn[data-tab=\\"today\\"]")') or True) and p.js('document.body.classList.contains("is-playing")') is True
      and p.js('__byId("next-bar").hidden') is False and p.js('__byId("ma-play").hidden') is False)
p.js('__click("#ma-btn-quit")')
check('F4.7 quit from math hides next-bar and returns to math home', p.js('__byId("next-bar").hidden') is True and p.js('__byId("ma-home").hidden') is False)

# ============================================================================
print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, d)
    sys.exit(1)
print('ALL PHASE A TESTS PASSED')
