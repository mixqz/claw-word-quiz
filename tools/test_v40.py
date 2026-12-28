# -*- coding: utf-8 -*-
"""말랑 낱말 퀴즈 v4.0 (1,000낱말) — 데이터·이미지·문법·mock-DOM 흐름 검증."""
import base64
import datetime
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

_ORIG_WALK = os.walk
def _walk_app(top):
    # 레포(tools/·README)는 배포 번들에 포함되지 않는다 — 배포 파일만 센다.
    for _r, _d, _f in _ORIG_WALK(top):
        _d[:] = [x for x in _d if x not in ('tools', '.git', '__pycache__')]
        yield _r, _d, [x for x in _f if x not in ('README.md', '.gitignore')]

DAY = 86400000
TOTAL = 1000
PENDING_PATH = os.path.join(TOOLS, 'pending-images-v40.json')
PENDING = json.load(open(PENDING_PATH, encoding='utf-8')) if os.path.exists(PENDING_PATH) else []

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
WORDS = json.load(open(os.path.join(APP, 'docs', 'words-v40.json'), encoding='utf-8'))
WORDS_V30 = json.load(open(os.path.join(APP, 'docs', 'words-v30.json'), encoding='utf-8'))
WORDS_BY_ID = {w['id']: w for w in WORDS}
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1
INLINE = inline_scripts[0]
IMGDATA_FILES = sorted(
    (f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js')),
    key=lambda x: int(x.split('-')[1].split('.')[0])
)
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]
# Phase A: 수학 엔진 스크립트(있으면)를 실제 페이지처럼 본문 뒤에 읽어 들인다.
MATH_FILES = [f for f in ('math-units.js', 'math-engine.js', 'en-audio-e1.js') if os.path.exists(os.path.join(APP, f))]
MATHJS = [open(os.path.join(APP, f), encoding='utf-8').read() for f in MATH_FILES]

HELPERS = r'''
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); e.click(); return true; }
function __curQ(){
  var cw = document.querySelectorAll('#choices .choice-word');
  if (cw.length !== 2) return null;
  var a = cw[0].textContent, b = cw[1].textContent;
  for (var i = 0; i < WORDS.length; i++){
    var w = WORDS[i];
    if ((w.answer === a && w.wrong === b) || (w.answer === b && w.wrong === a)) return w;
  }
  return null;
}
function __answer(correct){
  var q = __curQ(); if (!q) throw new Error('no current question');
  var cw = document.querySelectorAll('#choices .choice-word');
  var want = correct ? q.answer : q.wrong;
  for (var i = 0; i < cw.length; i++){
    if (cw[i].textContent === want){ cw[i].parentNode.click(); return q; }
  }
  throw new Error('choice missing');
}
function __answerAndNext(correct){
  var q = __answer(correct);
  var nb = document.getElementById('btn-next');
  if (!nb) throw new Error('no next button');
  nb.click();
  return q;
}
function __storage(){
  var raw = JSON.parse(__snapshotStorage());
  var out = {};
  for (var k in raw){ if (!Object.prototype.hasOwnProperty.call(raw, k)) continue; try { out[k] = JSON.parse(raw[k]); } catch (e) { out[k] = raw[k]; } }
  return out;
}
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __texts(sel){ return document.querySelectorAll(sel).map(function(e){ return e.textContent; }); }
function __type(sel, text){
  var el = document.querySelector(sel);
  if (!el) throw new Error('no element: ' + sel);
  el.value = text;
  var evt = { target: el, currentTarget: el, preventDefault: function(){}, stopPropagation: function(){} };
  if (typeof el.oninput === 'function') el.oninput.call(el, evt);
  var ls = el._listeners && el._listeners['input'];
  if (ls){ for (var i = 0; i < ls.length; i++) ls[i].call(el, evt); }
  return el.value;
}
'''

TTS_STUB = r'''
var __SPOKEN__ = [];
window.SpeechSynthesisUtterance = function(text){ this.text = text; this.lang = ''; this.rate = 1; this.pitch = 1; };
window.speechSynthesis = {
  cancel: function(){ __SPOKEN__.push(['cancel']); },
  speak: function(u){ __SPOKEN__.push(['speak', u.text, u.lang, u.rate]); }
};
'''

PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS', name)
    else:
        FAIL.append((name, detail))
        print('FAIL', name, detail)


class Page:
    def __init__(self, seed=None, do_init=True, tts=False):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        for s in IMGDATA:
            self.ctx.eval(s)
        for s in MATHJS:
            self.ctx.eval(s)
        self.ctx.eval('var WORDS = ' + json.dumps(WORDS, ensure_ascii=False) + ';')
        self.ctx.eval(HELPERS)
        self.inited = False
        if tts:
            self.ctx.eval(TTS_STUB)
        if do_init:
            self.init()

    def init(self):
        self.ctx.eval(INLINE)
        self.inited = True

    def js(self, code):
        return self.ctx.eval(code)


def texts(page, sel):
    return json.loads(page.js('JSON.stringify(__texts(' + json.dumps(sel) + '))'))


def today_key(offset_days=0):
    d = datetime.date.today() + datetime.timedelta(days=offset_days)
    return '%04d-%02d-%02d' % (d.year, d.month, d.day)


def count_by(pred):
    return sum(1 for w in WORDS if pred(w))


# ============================================================================
# 1. 데이터 검증
# ============================================================================
print('\n=== 1. DATA (1000 words) ===')
check('T1.1 1000 items', len(WORDS) == TOTAL, len(WORDS))
ids = [w['id'] for w in WORDS]
answers = [w['answer'] for w in WORDS]
check('T1.2 unique ids', len(set(ids)) == TOTAL)
check('T1.3 unique answers', len(set(answers)) == TOTAL,
      [a for a in answers if answers.count(a) > 1])
check('T1.4 answer != wrong', all(w['answer'] != w['wrong'] for w in WORDS))
bad_fields = []
for w in WORDS:
    if w['cat'] not in ('vowel', 'batchim', 'tense', 'morph', 'sai', 'loan', 'pair'):
        bad_fields.append('cat:' + w['id'])
    if w['level'] not in ('easy', 'medium', 'hard'):
        bad_fields.append('level:' + w['id'])
    for f in ('rule', 'tip', 'sentence', 'cardType', 'level', 'answer', 'wrong'):
        if not w.get(f) or not str(w[f]).strip():
            bad_fields.append(f + ':' + w['id'])
    if '___' not in w['sentence']:
        bad_fields.append('blank:' + w['id'])
    if w['cardType'] not in ('image', 'context'):
        bad_fields.append('cardType:' + w['id'])
    if w['cardType'] == 'image' and w.get('img') != w['id']:
        bad_fields.append('img:' + w['id'])
    if w['cardType'] == 'context' and 'img' in w:
        bad_fields.append('ctximg:' + w['id'])
    if len(w['tip']) > 110:
        bad_fields.append('tiplen:' + w['id'])
    if len(w['sentence']) > 80:
        bad_fields.append('sentlen:' + w['id'])
    if not re.fullmatch(r'[a-z0-9_]+', w['id']):
        bad_fields.append('idpattern:' + w['id'])
check('T1.5 all structured fields valid', not bad_fields, bad_fields[:12])

myths = [w['id'] for w in WORDS if ('밝은' in w['tip'] or '어두운' in w['tip'] or "'ㅐ'를 써요" in w['tip'])]
check('T1.6 no ㅐ/ㅔ sound myth in tips', not myths, myths)
check('T1.7 all 600 v3.0 items preserved unchanged',
      all(WORDS_BY_ID.get(o['id']) == o for o in WORDS_V30),
      [o['id'] for o in WORDS_V30 if WORDS_BY_ID.get(o['id']) != o])
check('T1.8 v3.0 items still first 600 in same order', [w['id'] for w in WORDS[:600]] == [o['id'] for o in WORDS_V30])
from collections import Counter
lv = Counter(w['level'] for w in WORDS)
ct = Counter(w['cat'] for w in WORDS)
cd = Counter(w['cardType'] for w in WORDS)
print('  levels:', dict(lv), 'cats:', dict(ct), 'cards:', dict(cd))
check('T1.9 level counts 334/333/333', lv == {'easy': 334, 'medium': 333, 'hard': 333}, dict(lv))
check('T1.10 category counts 220/200/170/110/90/100/110',
      ct == {'vowel': 220, 'batchim': 200, 'morph': 170, 'tense': 110, 'sai': 90, 'loan': 100, 'pair': 110}, dict(ct))
new_words = WORDS[600:]
check('T1.11 400 new words with 90/75/65/45/35/40/50 split',
      Counter(w['cat'] for w in new_words) == {'vowel': 90, 'batchim': 75, 'morph': 65, 'tense': 45,
                                               'sai': 35, 'loan': 40, 'pair': 50},
      dict(Counter(w['cat'] for w in new_words)))
check('T1.12 new words level split 134/133/133',
      Counter(w['level'] for w in new_words) == {'easy': 134, 'medium': 133, 'hard': 133},
      dict(Counter(w['level'] for w in new_words)))
check('T1.13 no duplicate (answer, wrong) inside new items',
      len({(w['answer'], w['wrong']) for w in new_words}) == 400)
check('T1.14 400 new words do not collide with v3.0 id or answer',
      not ({w['id'] for w in new_words} & {w['id'] for w in WORDS_V30})
      and not ({w['answer'] for w in new_words} & {w['answer'] for w in WORDS_V30}))
if PENDING:
    print('  pending images (rendered as context):', len(PENDING))
    check('T1.15 card mix with pending images', cd['image'] == 451 - len(PENDING) and cd['image'] + cd['context'] == 1000, dict(cd))
else:
    check('T1.15 card mix 451 image / 549 context', cd == {'image': 451, 'context': 549}, dict(cd))
check('T1.16 new words all have a sentence blank and a rule',
      all('___' in w['sentence'] and w['rule'] for w in new_words))
check('T1.17 every category spans all 3 levels in new items',
      all(len({w['level'] for w in new_words if w['cat'] == c}) == 3 for c in ('vowel', 'batchim', 'morph', 'tense', 'sai', 'loan', 'pair')))

# ============================================================================
# 2. 이미지·문법 검증
# ============================================================================
print('\n=== 2. IMAGES & SYNTAX ===')
img_js = '\n'.join(IMGDATA)
urls = dict(re.findall(r'window\.CWQ_IMG\["([a-z_0-9]+)"\]="(data:image/webp;base64,[^"]+)";', img_js))
image_ids = {w['id'] for w in WORDS if w['cardType'] == 'image'}
check('T2.1 embedded images == image items', len(urls) == len(image_ids), (len(urls), len(image_ids)))
check('T2.2 embedded keys == image item ids (no missing/unused)', set(urls) == image_ids,
      set(urls).symmetric_difference(image_ids))
bad_img = []
for iid, u in urls.items():
    try:
        raw = base64.b64decode(u.split(',', 1)[1])
        im = Image.open(io.BytesIO(raw))
        if im.format != 'WEBP' or im.size != (360, 360):
            bad_img.append((iid, im.format, im.size))
    except Exception as e:
        bad_img.append((iid, str(e)))
check('T2.3 all embedded images decode as 360x360 WebP', not bad_img, bad_img[:8])
total_img_kb = sum(len(u) for u in urls.values()) / 1024
print('  embedded image base64 total: %.1f KB' % total_img_kb)
check('T2.4 image bundle < 2600KB base64', total_img_kb < 2600, total_img_kb)
check('T2.5 no external URLs in index.html',
      'http://' not in HTML and 'https://' not in HTML and '//cdn' not in HTML)
check('T2.6 no alert/confirm/prompt calls', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('T2.7 TTS is guarded: only when speechSynthesis exists and never for vowel',
      "HAS_TTS" in INLINE and "q.cat !== 'vowel'" in INLINE and "SpeechSynthesisUtterance" in INLINE)
check('T2.8 safe-area inset + data-wide + Jua/Pretendard kept',
      'env(safe-area-inset-bottom)' in HTML and 'data-wide' in HTML.split('\n')[1]
      and '"Jua"' in HTML and '"Pretendard"' in HTML)
syn_errs = []
try:
    esprima.parseScript(INLINE)
except Exception as e:
    syn_errs.append(('index inline', str(e)))
for f in IMGDATA_FILES:
    try:
        esprima.parseScript(open(os.path.join(APP, f), encoding='utf-8').read())
    except Exception as e:
        syn_errs.append((f, str(e)))
check('T2.9 esprima syntax pass: index inline + all imgdata-*.js', not syn_errs, syn_errs)
check('T2.10 imgdata file count matches 30 per file',
      len(IMGDATA_FILES) == (len(image_ids) + 29) // 30, IMGDATA_FILES)
check('T2.11 index has a script tag per imgdata file',
      len(re.findall(r'<script src="imgdata-\d+\.js"></script>', HTML)) == len(IMGDATA_FILES))

# ============================================================================
# 3. 초기 로드
# ============================================================================
print('\n=== 3. INITIAL LOAD ===')
p = Page()
check('T3.1 zero localStorage writes on initial load', p.js('__writeLog()') == '[]', p.js('__writeLog()'))
check('T3.2 storage still empty', p.js('localStorage.length') == 0)
p.js('CWQ_TEST.path.open("ko", "quiz")')
check('T3.3 3 level cards (맞춤법 학습 Level 3 — 보조 경로)', p.js('__qa("#level-grid .level-card").length') == 3)
check('T3.4 7 category focus cards', p.js('__qa("#cat-grid .cat-card").length') == 7)
check('T3.5 summary strip has 3 tiles', p.js('__qa("#summary-strip .sum-tile").length') == 3)
meta0 = texts(p, '#level-grid .level-meta')
check('T3.6 level card counts show 334/333/333', '낱말 334개' in meta0[0] and '낱말 333개' in meta0[1] and '낱말 333개' in meta0[2], meta0)
p.js('__click("#path-back")')
check('T3.7 levels note shows 1000', '1000개' in p.js('__byId("levels-note").textContent'))
cat_names = texts(p, '#cat-grid .cat-name')
check('T3.8 category names include 7 types',
      cat_names == ['모음 ㅐ·ㅔ', '받침·소리', '된소리', '어법·형태', '사이시옷', '외래어', '헷갈리는 쌍'], cat_names)
cat_counts = texts(p, '#cat-grid .cat-count')
check('T3.9 category card counts match 1000 data',
      '220개 낱말' in cat_counts[0] and '200개 낱말' in cat_counts[1] and '170개 낱말' in cat_counts[3]
      and '90개 낱말' in cat_counts[4] and '100개 낱말' in cat_counts[5] and '110개 낱말' in cat_counts[6], cat_counts)
check('T3.10 listen button exists and is hidden when SpeechSynthesis is missing',
      p.js('!!__byId("btn-listen")') is True and p.js('__byId("btn-listen").hidden') is True)

# ============================================================================
# 4. 한 판 풀기
# ============================================================================
print('\n=== 4. QUIZ FLOW ===')
p.js('__click("#level-grid .level-card[data-level=\\"easy\\"]")')
check('T4.1 play screen opened', p.js('__byId("screen-play").hidden') is False)
check('T4.2 play count 1 / 10', p.js('__byId("play-count").textContent') == '1 / 10')
check('T4.3 two choices', p.js('__qa("#choices .choice").length') == 2)
check('T4.4 stage shows image card with caption or context card',
      p.js('(!!__byId("photo-frame") && !!__q(".q-caption")) || (!!__q(".context-card") && !!__q(".context-sentence"))'))
q1 = json.loads(p.js('JSON.stringify(__answer(false))'))
fb_cls = p.js('__byId("feedback").className')
check('T4.5 wrong feedback shown (no)', 'show' in fb_cls and 'no' in fb_cls, fb_cls)
check('T4.6 wrong feedback has rule label', p.js('__q("#feedback .fb-rule").textContent') == q1['rule'])
check('T4.7 wrong feedback has tip', p.js('__q("#feedback .fb-tip").textContent') == q1['tip'])
check('T4.8 wrong feedback diff highlight present', p.js('__qa("#feedback .fb-compare .ch-diff").length') >= 1)
check('T4.9 wrong feedback has 다음 문제 button', p.js('!!__byId("btn-next")'))
check('T4.10 no auto-skip on wrong (still 1 / 10)', p.js('__byId("play-count").textContent') == '1 / 10')
card1 = json.loads(p.js('JSON.stringify(__storage()["cwq_card_' + q1['id'] + '"])'))
now_js = p.js('Date.now()')
check('T4.11 wrong answer -> box 0, due now, wrongCount 1',
      card1['box'] == 0 and card1['wrongCount'] == 1 and abs(card1['due'] - now_js) < 5000, card1)
p.js('__byId("btn-next").click()')
q2 = json.loads(p.js('JSON.stringify(__answer(true))'))
fb_cls = p.js('__byId("feedback").className')
check('T4.12 right feedback shown with explanation', 'show' in fb_cls and 'ok' in fb_cls
      and p.js('__q("#feedback .fb-rule").textContent') == q2['rule']
      and p.js('__q("#feedback .fb-tip").textContent') == q2['tip'], fb_cls)
check('T4.13 right feedback awaits 다음 문제',
      bool(p.js('!!__byId("btn-next") && __curQ() && __byId("play-count").textContent === "2 / 10"')))
card2 = json.loads(p.js('JSON.stringify(__storage()["cwq_card_' + q2['id'] + '"])'))
now_js = p.js('Date.now()')
check('T4.14 right answer on new word -> box 1, due +1 day',
      card2['box'] == 1 and card2['okCount'] == 1 and abs((card2['due'] - now_js) - 1 * DAY) < 5000, card2)
p.js('__byId("btn-next").click()')
for i in range(8):
    p.js('__answerAndNext(true)')
check('T4.15 result screen shown', p.js('__byId("screen-result").hidden') is False)
st = json.loads(p.js('JSON.stringify(__storage())'))
check('T4.16 stats rounds=1 answered=10 correct=9',
      st['cwq_stats']['rounds'] == 1 and st['cwq_stats']['answered'] == 10 and st['cwq_stats']['correct'] == 9,
      st.get('cwq_stats'))
check('T4.17 stats byCat recorded', sum(v['a'] for v in st['cwq_stats']['byCat'].values()) == 10)
check('T4.18 best easy saved 9/10',
      st['cwq_best_easy']['score'] == 9 and st['cwq_best_easy']['total'] == 10)
hist_keys = [k for k in st if k.startswith('cwq_history_')]
check('T4.19 history 1 entry with mode level', len(hist_keys) == 1 and st[hist_keys[0]]['mode'] == 'level')
check('T4.20 streak 1 day', st['cwq_streak']['count'] == 1 and st['cwq_streak']['lastDate'] == today_key())
check('T4.21 result lists mistake', '이번에 틀린 낱말' in p.js('__byId("screen-result").textContent'))
check('T4.22 result has retry & home buttons', bool(p.js('!!__byId("res-retry") && !!__byId("res-home")')))

print('\n=== 4b. CONTEXT CARD & CATEGORY FOCUS (170 morph) ===')
p.js('__byId("res-home").click()')
p.js('__click(".cat-card[data-cat=\\"morph\\"]"); __click("#path-level [data-path-tier=\\"all\\"]")')
check('T4b.1 category focus chip 어법·형태', p.js('__byId("play-chip").textContent') == '어법·형태')
check('T4b.2 morph round has 10 questions (170 available)', '/ 10' in p.js('__byId("play-count").textContent'))
found_ctx = False
for i in range(10):
    if p.js('!!__q(".context-card")'):
        found_ctx = True
        check('T4b.3 context card shows sentence blank + badge',
              p.js('!!__q(".context-sentence .blank")') and p.js('!!__q(".context-card .context-badge")'))
        p.js('__answer(false)')
        check('T4b.4 context wrong feedback has diff + rule',
              p.js('__qa("#feedback .fb-compare .ch-diff").length') >= 1 and p.js('!!__q("#feedback .fb-rule")'))
        p.js('__byId("btn-next").click()')
    else:
        p.js('__answer(true); var __n=__byId("btn-next"); if(__n) __n.click();')
    if p.js('__byId("screen-result").hidden') is False:
        break
check('T4b.5 context card encountered in morph focus round', found_ctx)
p.js('__byId("res-home") && __byId("res-home").click()')
p.js('__click(".cat-card[data-cat=\\"loan\\"]"); __click("#path-level [data-path-tier=\\"all\\"]")')
found_img = False
for i in range(10):
    if p.js('!!__q(".photo-frame #q-img")'):
        found_img = True
        check('T4b.6 image card renders webp + 문장 caption + listen hidden',
              p.js('__byId("q-img").getAttribute("src").indexOf("data:image/webp;base64,") === 0')
              and p.js('__text("#card-stage .cap-label")') == '문장'
              and p.js('__byId("btn-listen").hidden') is True)
        break
    p.js('__answer(true); var __n2=__byId("btn-next"); if(__n2) __n2.click();')
    if p.js('__byId("screen-result").hidden') is False:
        break
check('T4b.7 image card encountered in loan focus round', found_img)

print('\n=== 4c. QUIT MID-ROUND ===')
p2 = Page()
p2.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"quiz\\"]")')
p2.js('__click("#quiz-tiers [data-play-tier=\\"hard\\"]")')
p2.js('__answer(true)')
p2.js('__byId("btn-quit").click()')
st2 = json.loads(p2.js('JSON.stringify(__storage())'))
check('T4c.1 quit mid-round: card saved but no stats/streak/history',
      any(k.startswith('cwq_card_') for k in st2) and 'cwq_stats' not in st2
      and 'cwq_streak' not in st2 and not any(k.startswith('cwq_history_') for k in st2), list(st2))
check('T4c.2 quit returns home', p2.js('__byId("screen-home").hidden') is False)

print('\n=== 4d. OPTIONAL TTS ===')
pt = Page(tts=True)
pt.js('__click(".cat-card[data-cat=\\"batchim\\"]"); __click("#path-level [data-path-tier=\\"mid\\"]")')
check('T4d.1 TTS supported + non-vowel -> listen button visible',
      pt.js('__byId("btn-listen").hidden') is False)
pt.js('__byId("btn-listen").click()')
spoken = json.loads(pt.js('JSON.stringify(__SPOKEN__)'))
q0 = json.loads(pt.js('JSON.stringify(__curQ())'))
check('T4d.2 listen button speaks sentence with 빈칸 placeholder in ko-KR',
      any(s[0] == 'speak' and s[1] == q0['sentence'].replace('___', '빈칸') and s[2] == 'ko-KR' for s in spoken), spoken)
pt.js('__byId("btn-quit").click()')
pt.js('__click(".cat-card[data-cat=\\"vowel\\"]"); __click("#path-level [data-path-tier=\\"mid\\"]")')
check('T4d.3 vowel category never shows listen button even when TTS exists',
      pt.js('__byId("btn-listen").hidden') is True)
check('T4d.4 vowel question still renders normally under TTS stub',
      pt.js('__qa("#choices .choice").length') == 2 and pt.js('__curQ().cat') == 'vowel')

# ============================================================================
# 5. 라이트너 박스 SRS
# ============================================================================
print('\n=== 5. LEITNER SRS ===')
now_ms = int(datetime.datetime.now().timestamp() * 1000)
seed = {'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0})}
p = Page(seed)
check('T5.1 due badge shows 1', p.js('__byId("review-badge").hidden') is False and p.js('__byId("review-badge").textContent') == '1')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
check('T5.2 review tab shows due group', '지금 복습할 낱말' in p.js('__byId("view-review").textContent'))
check('T5.3 복습 시작하기 enabled', p.js('__byId("btn-review-all").disabled') is False)
intervals = [0, 1, 3, 7, 14, 30]
for box in [1, 2, 3, 4, 5]:
    if box > 1:
        c = json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
        c['due'] = int(datetime.datetime.now().timestamp() * 1000) - 1000
        p.ctx.eval('localStorage.setItem("cwq_card_ant", ' + json.dumps(json.dumps(c)) + ')')
        p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
    p.js('__byId("btn-review-all").click()')
    json.loads(p.js('JSON.stringify(__answer(true))'))
    p.js('__byId("btn-next").click()')
    card = json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
    now_js = p.js('Date.now()')
    ok = card['box'] == box and abs((card['due'] - now_js) - intervals[box] * DAY) < 5000 and card['okCount'] == box
    check('T5.4 correct -> box %d, due +%dd' % (box, intervals[box]), ok, card)
c = json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
c['due'] = int(datetime.datetime.now().timestamp() * 1000) - 1000
p.ctx.eval('localStorage.setItem("cwq_card_ant", ' + json.dumps(json.dumps(c)) + ')')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-review-all").click()')
p.js('__answer(false)')
p.js('__byId("btn-next").click()')
card = json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
now_js = p.js('Date.now()')
check('T5.5 wrong on box 5 -> box 0 due now, wrongCount +1',
      card['box'] == 0 and abs(card['due'] - now_js) < 5000 and card['wrongCount'] == 1, card)
seed = {
    'cwq_card_ant': json.dumps({'box': 2, 'due': now_ms + 3 * DAY, 'wrongCount': 0, 'okCount': 2, 'last': now_ms}),
    'cwq_card_pig': json.dumps({'box': 5, 'due': now_ms + 30 * DAY, 'wrongCount': 1, 'okCount': 5, 'last': now_ms}),
}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
groups = texts(p, '#view-review .srs-head')
check('T5.6 review groups due/learning/master', len(groups) == 3 and '지금 복습할 낱말' in groups[0]
      and '익히는 중 (박스 1~4)' in groups[1] and '마스터 (30일)' in groups[2], groups)
check('T5.7 learning group has ant, master group has pig',
      p.js('__qa("#view-review .srs-group")[1].textContent').find('개미') != -1
      and p.js('__qa("#view-review .srs-group")[2].textContent').find('돼지') != -1)
check('T5.8 no start button enabled when nothing due', p.js('__byId("btn-review-all").disabled') is True)
check('T5.9 review badge hidden when nothing due', p.js('__byId("review-badge").hidden') is True)

# ============================================================================
# 6. 예전 cwq_wrong_* 이관 + 이제 알아요 + 되돌리기
# ============================================================================
print('\n=== 6. LEGACY MIGRATION & 이제 알아요 ===')
seed = {'cwq_wrong_ant': json.dumps({'level': 'easy', 'at': 1730000000000}),
        'cwq_wrong_pig': json.dumps({'level': 'easy', 'at': 1730000000000})}
p = Page(seed)
check('T6.1 load with legacy keys writes nothing', p.js('__writeLog()') == '[]', p.js('__writeLog()'))
check('T6.2 legacy keys treated as due (badge 2)', p.js('__byId("review-badge").textContent') == '2')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
txt = p.js('__byId("view-review").textContent')
check('T6.3 legacy words appear in due group as box 0', '개미' in txt and '돼지' in txt and '박스 0' in txt)
check('T6.4 still no cwq_card_ant written before interaction', p.js('__storage()["cwq_card_ant"] === undefined'))
p.js('__click("[data-master=\\"pig\\"]")')
st = json.loads(p.js('JSON.stringify(__storage())'))
c = st.get('cwq_card_pig')
now_js = p.js('Date.now()')
check('T6.5 이제 알아요 -> box 5 due +30d manual',
      c and c['box'] == 5 and c['manual'] is True and abs((c['due'] - now_js) - 30 * DAY) < 5000, c)
check('T6.6 legacy key removed after write', 'cwq_wrong_pig' not in st)
check('T6.7 undo toast shown with button', p.js('__byId("toast").hidden') is False and p.js('__byId("toast-undo").hidden') is False)
p.js('__byId("toast-undo").click()')
st = json.loads(p.js('JSON.stringify(__storage())'))
check('T6.8 undo restores legacy-only state (card removed, legacy key back)',
      'cwq_card_pig' not in st and 'cwq_wrong_pig' in st, list(st))
seed = {'cwq_card_ant': json.dumps({'box': 2, 'due': now_ms + 3 * DAY, 'wrongCount': 1, 'okCount': 2, 'last': now_ms - DAY})}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
before_raw = p.js('localStorage.getItem("cwq_card_ant")')
p.js('__click("[data-master=\\"ant\\"]")')
c = json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
check('T6.9 manual master existing box2 -> box5 +30d', c['box'] == 5 and abs(c['due'] - p.js('Date.now()') - 30 * DAY) < 5000, c)
p.js('__byId("toast-undo").click()')
after_raw = p.js('localStorage.getItem("cwq_card_ant")')
check('T6.10 undo restores exact previous card', after_raw == before_raw, (before_raw, after_raw))
seed = {'cwq_wrong_ant': json.dumps({'level': 'easy', 'at': 1730000000000})}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-review-all").click()')
p.js('__answer(true)')
p.js('__byId("btn-next").click()')
st = json.loads(p.js('JSON.stringify(__storage())'))
c = st.get('cwq_card_ant')
check('T6.11 answering legacy card writes card box 1 and removes legacy key',
      c and c['box'] == 1 and 'cwq_wrong_ant' not in st, (c, list(st)))

# ============================================================================
# 7. 부모용 요약
# ============================================================================
print('\n=== 7. RECORDS / PARENT SUMMARY ===')
seed = {
    'cwq_stats': json.dumps({'rounds': 3, 'answered': 30, 'correct': 16,
                             'byCat': {'vowel': {'a': 10, 'c': 2}, 'batchim': {'a': 10, 'c': 9}, 'sai': {'a': 10, 'c': 5}}}),
    'cwq_card_pig': json.dumps({'box': 5, 'due': now_ms + 30 * DAY, 'wrongCount': 0, 'okCount': 5, 'last': now_ms}),
    'cwq_best_easy': json.dumps({'score': 8, 'total': 10, 'pct': 80}),
}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"records\\"]")')
weak_names = texts(p, '#view-records .weak-name')
check('T7.1 weak TOP2 = vowel(20%) then sai(50%)',
      len(weak_names) == 2 and '모음 ㅐ·ㅔ' in weak_names[0] and '사이시옷' in weak_names[1], weak_names)
check('T7.2 one-line recommendation mentions top weak type',
      '모음 ㅐ·ㅔ' in p.js('__text("#view-records .rec-line")'))
check('T7.3 7 category bar rows', p.js('__qa("#view-records .prow").length') == 7)
check('T7.4 bar aria-label has accuracy', '정답률 20%' in p.js('__qa("#view-records .pbar.acc")[0].getAttribute("aria-label")'))
check('T7.5 parent summary mentions 1000개 낱말', '1000개 낱말 중' in p.js('__byId("view-records").textContent'))
check('T7.6 totals 3 rounds / 30 answered / 53%',
      texts(p, '#view-records .stat strong') == ['3', '30', '53%'], texts(p, '#view-records .stat strong'))
check('T7.7 best record card shows 8', '8' in p.js('__text("#view-records .best-score")'))
p.js('__click(".weak-go[data-weak=\\"vowel\\"]")')
check('T7.8 weak practice launches vowel focus round',
      p.js('__byId("screen-play").hidden') is False and p.js('__byId("play-chip").textContent') == '모음 ㅐ·ㅔ')
check('T7.9 vowel focus round 10 questions', p.js('__byId("play-count").textContent') == '1 / 10')

# ============================================================================
# 8. 도감 (1,000 items + 검색 + 필터 + 더 보기)
# ============================================================================
print('\n=== 8. DEX (1000 items + search + pagination) ===')
seed = {
    'cwq_card_ant': json.dumps({'box': 1, 'due': now_ms + DAY, 'wrongCount': 0, 'okCount': 1, 'last': now_ms}),
    'cwq_card_pig': json.dumps({'box': 5, 'due': now_ms + 30 * DAY, 'wrongCount': 1, 'okCount': 5, 'last': now_ms}),
    'cwq_card_leaf_tree': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 1, 'okCount': 0, 'last': now_ms}),
    'cwq_wrong_frog': json.dumps({'level': 'medium', 'at': 1730000000000}),
    'cwq_card_shall_we': json.dumps({'box': 1, 'due': now_ms + DAY, 'wrongCount': 0, 'okCount': 1, 'last': now_ms}),
}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T8.0 dex found line shows total 1000', '1000' in p.js('__byId("dex-found").textContent'))
check('T8.1 first paint renders only 120 tiles (DEX_PAGE) of 1000', p.js('__qa("#dex-grid .dex-tile").length') == 120,
      p.js('__qa("#dex-grid .dex-tile").length'))
check('T8.1b 더 보기 button visible with remaining 880', p.js('__byId("dex-more").hidden') is False
      and '880' in p.js('__byId("dex-more").textContent'), p.js('__byId("dex-more").textContent'))
check('T8.2 pig is master with star', p.js('__q("[data-dex=\\"pig\\"]").className').find('is-master') != -1
      and p.js('!!__q("[data-dex=\\"pig\\"] .dex-star")') and p.js('__text("[data-dex=\\"pig\\"] .dex-name")') == '돼지')
check('T8.3 ant is learning box 1', p.js('__q("[data-dex=\\"ant\\"]").className').find('is-learning') != -1
      and p.js('__text("[data-dex=\\"ant\\"] .dex-box")') == '1')
check('T8.4 legacy frog shown as learning 오늘', p.js('__q("[data-dex=\\"frog\\"]").className').find('is-learning') != -1
      and p.js('__text("[data-dex=\\"frog\\"] .dex-box")') == '오늘')
check('T8.5 unvisited is locked with ???', p.js('__q("[data-dex=\\"sun\\"]").className').find('is-new') != -1
      and p.js('__text("[data-dex=\\"sun\\"] .dex-name")') == '???'
      and p.js('!!__q("[data-dex=\\"sun\\"] .dex-pic img")'))
check('T8.6 level filter row has 4 chips', p.js('__qa("#dex-level-row .filter-chip").length') == 4)
p.js('__click("[data-flevel=\\"easy\\"]")')
n_easy = count_by(lambda w: w['level'] == 'easy')
check('T8.7 level easy filter -> 120 of 334 tiles + 더 보기 214', p.js('__qa("#dex-grid .dex-tile").length') == 120
      and '214' in p.js('__byId("dex-more").textContent'), (p.js('__qa("#dex-grid .dex-tile").length'), n_easy))
p.js('__click("[data-flevel=\\"hard\\"]")')
p.js('__click("[data-fcat=\\"vowel\\"]")')
vowel_hard = count_by(lambda w: w['cat'] == 'vowel' and w['level'] == 'hard')
vh_rendered = p.js('__qa("#dex-grid .dex-tile").length')
check('T8.8 vowel + hard -> %d tiles (<=120 or paginated)' % vowel_hard,
      vh_rendered == min(120, vowel_hard), (vh_rendered, vowel_hard))
if vowel_hard <= 120:
    check('T8.8b no 더 보기 when all fit', p.js('__byId("dex-more").hidden') is True)
p.js('__click("[data-flevel=\\"all\\"]")')
p.js('__click("[data-fcat=\\"all\\"]")')
p.js('__click("[data-fstate=\\"master\\"]")')
check('T8.9 state filter master -> 1 tile', p.js('__qa("#dex-grid .dex-tile").length') == 1)
p.js('__click("[data-fcat=\\"vowel\\"]")')
check('T8.10 cat vowel + master -> 1 (pig)', p.js('__qa("#dex-grid .dex-tile").length') == 1)
p.js('__click("[data-fstate=\\"learning\\"]")')
vowel_learning = texts(p, '#dex-grid .dex-tile .dex-name')
check('T8.11 cat vowel + learning -> 2 (개미, 개구리)', len(vowel_learning) == 2
      and '개미' in vowel_learning and '개구리' in vowel_learning, vowel_learning)
p.js('__click("[data-dex=\\"ant\\"]")')
sheet_txt = p.js('__byId("dex-sheet-back").textContent')
check('T8.12 sheet opens for unlocked word with tip & full sentence',
      p.js('__byId("dex-sheet-back").hidden') is False and '개미' in sheet_txt
      and WORDS_BY_ID['ant']['tip'] in sheet_txt)
p.js('__click("#dex-close")')
check('T8.13 sheet closes', p.js('__byId("dex-sheet-back").hidden') is True)
p.js('__click("[data-fstate=\\"new\\"]")')
p.js('__click("[data-fcat=\\"all\\"]")')
p.js('__click("[data-dex=\\"turtle\\"]")')
check('T8.14 new word sheet says locked (no answer leak)',
      '아직 안 만난 낱말이에요' in p.js('__byId("dex-sheet-back").textContent')
      and WORDS_BY_ID['turtle']['tip'] not in p.js('__byId("dex-sheet-back").textContent'))
p.js('__byId("dex-sheet-back").click()')
check('T8.15 backdrop click closes sheet', p.js('__byId("dex-sheet-back").hidden') is True)

# ---- 더 보기 (pagination) ----
print('\n=== 8c. DEX PAGINATION ===')
p2 = Page()
p2.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T8c.1 initial 120 tiles', p2.js('__qa("#dex-grid .dex-tile").length') == 120)
p2.js('__byId("dex-more").click()')
check('T8c.2 더 보기 -> 240 tiles, button shows 760', p2.js('__qa("#dex-grid .dex-tile").length') == 240
      and '760' in p2.js('__byId("dex-more").textContent'))
p2.js('__byId("dex-more").click()')
check('T8c.3 더 보기 -> 360 tiles', p2.js('__qa("#dex-grid .dex-tile").length') == 360)
check('T8c.4 pagination does not write localStorage', p2.js('__writeLog()') == '[]', p2.js('__writeLog()'))
# 필터를 바꾸면 다시 첫 120개부터
p2.js('__click("[data-flevel=\\"medium\\"]")')
check('T8c.5 changing filter resets to first 120 tiles', p2.js('__qa("#dex-grid .dex-tile").length') == 120)
p2.js('__click("[data-flevel=\\"all\\"]")')
# 끝까지 넘기면 1000개 전부 + 10번째 페이지에서 버튼 숨김
for k in range(9):
    if p2.js('__byId("dex-more").hidden') is False:
        p2.js('__byId("dex-more").click()')
check('T8c.6 click through to the end -> all 1000 tiles', p2.js('__qa("#dex-grid .dex-tile").length') == 1000,
      p2.js('__qa("#dex-grid .dex-tile").length'))
check('T8c.7 더 보기 hidden at the end', p2.js('__byId("dex-more").hidden') is True)

# ---- 검색 ----
print('\n=== 8b. DEX SEARCH (across all 1000) ===')
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T8b.1 search input exists in dex', p.js('!!__byId("dex-q")') is True
      and p.js('__byId("dex-q").getAttribute("type")') == 'search')
check('T8b.2 found line shows total 1000', '1000' in p.js('__byId("dex-found").textContent'))
p.js('__type("#dex-q", "개미")')
n_ant = p.js('__qa("#dex-grid .dex-tile").length')
check('T8b.3 typing 개미 filters to its tiles (answer match)',
      1 <= n_ant <= 3 and '개미' in p.js('__byId("dex-grid").textContent'), n_ant)
check('T8b.4 found line counts the matches', '개 찾음' in p.js('__byId("dex-found").textContent')
      and str(n_ant) in p.js('__byId("dex-found").textContent'),
      p.js('__byId("dex-found").textContent'))
check('T8b.5 clear button becomes visible while searching', p.js('__byId("dex-q-clear").hidden') is False)
check('T8b.6 typing does not write localStorage', p.js('__writeLog()') == '[]', p.js('__writeLog()'))
p.js('__type("#dex-q", "사이시옷")')
n_rule = p.js('__qa("#dex-grid .dex-tile").length')
expect_rule = count_by(lambda w: '사이시옷' in (w['rule'] + w['tip'] + w['answer'] + w['wrong']))
check('T8b.7 rule keyword search matches rule text (count in found line)', n_rule == min(120, expect_rule)
      and (str(expect_rule) + '</b>개 찾음') in p.js('__byId("dex-found").innerHTML'), (n_rule, expect_rule))
check('T8b.8 rule search shows many words', expect_rule >= 20, expect_rule)
p.js('__type("#dex-q", "베게")')
n_wrong = p.js('__qa("#dex-grid .dex-tile").length')
check('T8b.9 misspelling search finds the word (wrong match)',
      n_wrong == 1 and p.js('!!__q("[data-dex=\\"pillow\\"]")') is True, n_wrong)
p.js('__type("#dex-q", "잠기다")')
n_last = p.js('__qa("#dex-grid .dex-tile").length')
check('T8b.9b search reaches the very last item beyond first 120 (잠기다)',
      n_last == count_by(lambda w: '잠기다' in (w['rule'] + w['tip'] + w['answer'] + w['wrong']))
      and p.js('!!__q("[data-dex=\\"locked_door_v4\\"]")') is True, n_last)
p.js('__type("#dex-q", "없는낱말zzz")')
check('T8b.10 gibberish shows empty note', p.js('__qa("#dex-grid .dex-tile").length') == 0
      and '에 맞는 낱말이 없어요' in p.js('__byId("dex-grid").textContent'))
p.js('__byId("dex-q-clear").click()')
check('T8b.11 clear button empties the query and restores first page of 1000',
      p.js('__byId("dex-q").getAttribute("value")') == '' and p.js('__qa("#dex-grid .dex-tile").length') == 120
      and '1000' in p.js('__byId("dex-found").textContent'))
p.js('__type("#dex-q", "받침")')
p.js('__click("[data-flevel=\\"hard\\"]")')
n_combo = p.js('__qa("#dex-grid .dex-tile").length')
expect_combo = count_by(lambda w: w['level'] == 'hard' and '받침' in (w['rule'] + w['tip'] + w['answer'] + w['wrong']))
check('T8b.12 search works together with level filter', n_combo == min(120, expect_combo) and expect_combo < 333,
      (n_combo, expect_combo))
check('T8b.13 query survives a filter re-render (input value kept)',
      p.js('__byId("dex-q").getAttribute("value")') == '받침')
p.js('__click("[data-flevel=\\"all\\"]")')
p.js('__click("[data-fcat=\\"sai\\"]")')
n_sai = p.js('__qa("#dex-grid .dex-tile").length')
expect_sai = count_by(lambda w: w['cat'] == 'sai' and '받침' in (w['rule'] + w['tip'] + w['answer'] + w['wrong']))
check('T8b.14 search works together with category filter', n_sai == min(120, expect_sai), (n_sai, expect_sai))
p.js('__click("[data-fstate=\\"new\\"]")')
n_new = p.js('__qa("#dex-grid .dex-tile").length')
check('T8b.15 search works together with mastery filter', n_new == min(120, expect_sai), (n_new, expect_sai))
p.js('__click(".dock-btn[data-tab=\\"today\\"]")')
p.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T8b.16 query still applied after leaving and returning to dex',
      p.js('__byId("dex-q").getAttribute("value")') == '받침'
      and p.js('__qa("#dex-grid .dex-tile").length') == min(120, expect_sai))
p.js('__byId("dex-q-clear").click()')
p.js('__click("[data-fcat=\\"all\\"]")')
p.js('__click("[data-fstate=\\"all\\"]")')
p.js('__click("[data-flevel=\\"all\\"]")')
check('T8b.17 dex back to first page of 1000 after clearing', p.js('__qa("#dex-grid .dex-tile").length') == 120,
      p.js('__qa("#dex-grid .dex-tile").length'))
p.js('__type("#dex-q", "할까")')
p.js('__click("[data-dex=\\"shall_we\\"]")')
sheet2 = p.js('__byId("dex-sheet-back").textContent')
check('T8b.18 v2.0 word (할까) opens its dex sheet via search (index 230 beyond first page)', '할까' in sheet2 and WORDS_BY_ID['shall_we']['tip'] in sheet2)
p.js('__click("#dex-close")')
p.js('__byId("dex-q-clear").click()')

# ============================================================================
# 9. 스트릭·히스토리 상한·기록 호환
# ============================================================================
print('\n=== 9. STREAK / HISTORY / COMPAT ===')
seed = {'cwq_streak': json.dumps({'count': 3, 'lastDate': today_key(-1), 'best': 3}),
        'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0})}
p = Page(seed)
check('T9.1 yesterday streak displayed as 3 on home', texts(p, '#summary-strip .sum-tile strong')[2] == '3')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-review-all").click()')
p.js('__answerAndNext(true)')
st = json.loads(p.js('JSON.stringify(__storage())'))
check('T9.2 finishing round extends streak to 4',
      st['cwq_streak']['count'] == 4 and st['cwq_streak']['lastDate'] == today_key() and st['cwq_streak']['best'] == 4, st['cwq_streak'])
seed = {'cwq_streak': json.dumps({'count': 5, 'lastDate': today_key(-3), 'best': 5}),
        'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0})}
p = Page(seed)
check('T9.3 old streak shows 0 gently (stored value kept)', texts(p, '#summary-strip .sum-tile strong')[2] == '0'
      and json.loads(p.js('JSON.stringify(__storage()["cwq_streak"])'))['count'] == 5)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-review-all").click()')
p.js('__answerAndNext(true)')
st = json.loads(p.js('JSON.stringify(__storage())'))
check('T9.4 new round restarts streak at 1, best kept 5', st['cwq_streak']['count'] == 1 and st['cwq_streak']['best'] == 5, st['cwq_streak'])
seed = {'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0})}
for i in range(62):
    seed['cwq_history_%d' % (1700000000000 + i)] = json.dumps({'t': 1700000000000 + i, 'mode': 'level', 'level': 'easy', 'score': 5, 'total': 10})
seed['cwq_history_legacy'] = json.dumps({'t': 1600000000000, 'mode': 'review', 'level': 'easy', 'score': 3, 'total': 5})
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-review-all").click()')
p.js('__answerAndNext(true)')
st = json.loads(p.js('JSON.stringify(__storage())'))
hkeys = [k for k in st if k.startswith('cwq_history_')]
check('T9.5 history capped at 60 (Phase A: 20 -> 60, 기존 20판 보존)', len(hkeys) == 60, len(hkeys))
p.js('if (__byId("res-home") && __byId("screen-result").hidden === false) __byId("res-home").click();')
p.js('__click(".dock-btn[data-tab=\\"records\\"]")')
check('T9.6 records renders legacy history rows', p.js('__qa("#view-records .hist-row").length') == 20)
p.js('__click(".dock-btn[data-tab=\\"today\\"]")')
check('T9.7 home 오늘 푼 문제 counts today round', texts(p, '#summary-strip .sum-tile strong')[0] == '1')

# ============================================================================
# 10. 정적 검사 · 파일 수
# ============================================================================
print('\n=== 10. STATIC CHECKS & FILES ===')
check('T10.1 old v1.0 wrong-note write calls removed',
      "setItem(KEY_PREFIX_WRONG" not in INLINE and "KEY_PREFIX_WRONG" not in INLINE)
check('T10.2 no remaining 밝은 anywhere in index.html', '밝은' not in HTML)
check('T10.3 CSS keeps dark mode & reduced motion',
      'prefers-color-scheme: dark' in HTML and 'prefers-reduced-motion' in HTML)
check('T10.4 all dock tabs have views', all(('id="view-%s"' % t) in HTML for t in ['today', 'review', 'dex', 'records']))
check('T10.5 four dock buttons', p.js('__qa(".dock-btn").length') == 4)
check('T10.6 search CSS present', '.dex-q' in HTML)
check('T10.6b pagination CSS + DEX_PAGE present', '.dex-more' in HTML and 'var DEX_PAGE = 120' in INLINE)
check('T10.6c no stale 600-item UI copy', '600개의 낱말' not in HTML and '600낱말' not in HTML and '600개 낱말' not in HTML)
app_files = []
for root, dirs, files in _walk_app(APP):
    for f in files:
        app_files.append(os.path.relpath(os.path.join(root, f), APP))
print('  app files:', len(app_files), sorted(app_files))
check('T10.7 mini-app folder at most 82 files (v9 adds toddler-play-data.js · toddler-play.js)', len(app_files) <= 82, len(app_files))
bundle_bytes = sum(os.path.getsize(os.path.join(APP, f)) for f in app_files if f == 'index.html' or f.startswith('imgdata-'))
print('  bundle bytes: %d (%.2f MB)' % (bundle_bytes, bundle_bytes / (1024 * 1024)))
check('T10.8 bundle under 3.3 MB', bundle_bytes < int(3.3 * 1024 * 1024), bundle_bytes)
check('T10.9 every embedded image is referenced by exactly one image item',
      len(urls) == len(image_ids))
check('T10.10 no pending images file when all generated', not PENDING)

# ============================================================================
# 11. v4.1 UX FIXES — 도감 미도전 블러 · 정답/오답 효과음 · 다음 문제 고정
# ============================================================================
print('\n=== 11. v4.1 UX FIXES ===')

SFX_STUB = r'''
var __AUDIO__ = { osc: [], gains: 0, resumed: 0, created: 0 };
window.AudioContext = function(){
  var self = this;
  this.state = 'suspended';
  this.currentTime = 0;
  this.destination = {};
  this.resume = function(){ __AUDIO__.resumed++; self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){
    var o = { type: 'sine', frequency: { value: 0 }, started: 0, stopped: 0,
      connect: function(){}, start: function(t){ this.started = t; }, stop: function(t){ this.stopped = t; } };
    __AUDIO__.osc.push(o);
    return o;
  };
  this.createGain = function(){
    __AUDIO__.gains++;
    return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} };
  };
  __AUDIO__.created++;
};
'''

check('T11.1 locked dex tile uses soft blur silhouette CSS (no solid gray brightness(0))',
      '.dex-tile.is-new .dex-pic img' in HTML and 'blur(9px)' in HTML
      and 'brightness(0)' not in HTML and 'scale(1.14)' in HTML)
check('T11.2 .dex-pic clips the blur with overflow hidden + isolation',
      re.search(r'\.dex-pic\{[^}]*overflow:\s*hidden', HTML) is not None
      and re.search(r'\.dex-pic\{[^}]*isolation:\s*isolate', HTML) is not None)
check('T11.3 dex tile <img> is not lazy (inline data URL already in memory)',
      "dex-pic\"><img src=\"' + qImg(q) + '\" alt=\"\" width=\"360\" height=\"360\"></span>" in INLINE
      and "dex-pic\"><img src=\"' + qImg(q) + '\" alt=\"\" width=\"360\" height=\"360\" loading=\"lazy\">" not in INLINE)
p3 = Page()
p3.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T11.4 locked dex tile still shows an image element (no loading attr, inline webp data)',
      p3.js('__q("[data-dex=\\"sun\\"]").className').find('is-new') != -1
      and p3.js('__q("[data-dex=\\"sun\\"] .dex-pic img").getAttribute("loading")') is None
      and str(p3.js('__q("[data-dex=\\"sun\\"] .dex-pic img").getAttribute("src")')).startswith('data:image/webp'))

check('T11.5 sound helper is guarded Web Audio; two local <audio> tags only: English sprite (preload auto) + lazy Korean sprite (preload none)',
      'window.AudioContext || window.webkitAudioContext' in INLINE
      and 'function playSound(' in INLINE and 'function getAudioCtx(' in INLINE
      and HTML.count('<audio') == 2
      and re.findall(r'<audio[^>]*>', HTML) == ['<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto">', '<audio id="ko-audio" preload="none">']
      and re.findall(r'["\'][^"\']*\.mp3["\']', HTML) == ['"en-sprite-e1.mp3"'])
check('T11.6 sound toggle buttons in header & play bar, default ON, no write on load',
      p3.js('__qa("[data-sfx-toggle]").length') == 2
      and p3.js('!!__byId("sfx-btn")') is True and p3.js('!!__byId("sfx-btn-play")') is True
      and p3.js('__byId("sfx-btn").getAttribute("aria-pressed")') == 'true'
      and p3.js('__byId("sfx-btn-play").getAttribute("aria-pressed")') == 'true'
      and p3.js('__writeLog()') == '[]')

pa = Page(do_init=False)
pa.ctx.eval(SFX_STUB)
pa.init()
check('T11.7 AudioContext is created lazily only when a sound plays',
      pa.js('__AUDIO__.created') == 0 and pa.js('__writeLog()') == '[]')
pa.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"quiz\\"]")')
pa.js('__click("#quiz-tiers [data-play-tier=\\"easy\\"]")')
pa.ctx.eval('__AUDIO__.osc.length = 0')
pa.js('__answer(true)')
freqs = json.loads(pa.js('JSON.stringify(__AUDIO__.osc.map(function(o){ return o.frequency.value; }))'))
check('T11.8 correct answer plays bright ascending C5-E5-G5 chime (ctx created + resumed in gesture)',
      all(f in freqs for f in [523.25, 659.25, 783.99]) and pa.js('__AUDIO__.created') == 1
      and pa.js('__AUDIO__.resumed') >= 1 and pa.js('__AUDIO__.gains') >= 3, freqs)
pa.js('__byId("btn-next").click()')
pa.ctx.eval('__AUDIO__.osc.length = 0')
pa.js('__answer(false)')
freqs = json.loads(pa.js('JSON.stringify(__AUDIO__.osc.map(function(o){ return o.frequency.value; }))'))
check('T11.9 wrong answer plays gentle descending E4-C4 boop (soft warm 2-note, 2 osc)',
      329.63 in freqs and 261.63 in freqs and len(freqs) == 2, freqs)
pa.js('__byId("btn-next").click()')
for _ in range(7):
    pa.js('__answerAndNext(true)')
pa.ctx.eval('__AUDIO__.osc.length = 0')
pa.js('__answer(true)')
pa.ctx.eval('__AUDIO__.osc.length = 0')
pa.js('__byId("btn-next").click()')
freqs = json.loads(pa.js('JSON.stringify(__AUDIO__.osc.map(function(o){ return o.frequency.value; }))'))
check('T11.10 finishing a round plays happy sparkle arpeggio C5-E5-G5-C6',
      pa.js('__byId("screen-result").hidden') is False
      and all(f in freqs for f in [523.25, 659.25, 783.99, 1046.5]), freqs)
pa.ctx.eval('__AUDIO__.osc.length = 0')
pa.js('__byId("sfx-btn").click()')
check('T11.11 toggling off updates both buttons and saves cwq_sfx=0 (no sound)',
      pa.js('__byId("sfx-btn").getAttribute("aria-pressed")') == 'false'
      and pa.js('__byId("sfx-btn-play").getAttribute("aria-pressed")') == 'false'
      and pa.js('localStorage.getItem("cwq_sfx")') == '0'
      and pa.js('__AUDIO__.osc.length') == 0)
pa.js('__byId("res-retry").click()')
pa.ctx.eval('__AUDIO__.osc.length = 0')
pa.js('__answer(true)')
check('T11.12 sfx OFF: answering plays no sound', pa.js('__AUDIO__.osc.length') == 0)
pa.js('__byId("sfx-btn-play").click()')
freqs = json.loads(pa.js('JSON.stringify(__AUDIO__.osc.map(function(o){ return o.frequency.value; }))'))
check('T11.13 toggling ON saves cwq_sfx=1 and plays a subtle confirmation tap',
      pa.js('__byId("sfx-btn").getAttribute("aria-pressed")') == 'true'
      and pa.js('__byId("sfx-btn-play").getAttribute("aria-pressed")') == 'true'
      and pa.js('localStorage.getItem("cwq_sfx")') == '1'
      and 783.99 in freqs, freqs)
pb = Page({'cwq_sfx': '0'})
check('T11.14 saved sfx OFF is restored on load (aria-pressed=false, zero writes on load)',
      pb.js('__byId("sfx-btn").getAttribute("aria-pressed")') == 'false'
      and pb.js('__byId("sfx-btn-play").getAttribute("aria-pressed")') == 'false'
      and pb.js('__writeLog()') == '[]')
pb.js('localStorage.setItem("cwq_stats", JSON.stringify({rounds: 9, answered: 60, correct: 52}))')
check('T11.15 existing user data keys still read normally with cwq_sfx present',
      pb.js('__byId("sfx-btn").getAttribute("aria-pressed")') == 'false')

pc = Page()
check('T11.16 next-bar exists, hidden before answering; CSS pins it fixed above the dock',
      pc.js('!!__byId("next-bar")') is True and pc.js('__byId("next-bar").hidden') is True
      and re.search(r'\.next-bar\{[^}]*position:\s*fixed', HTML) is not None
      and re.search(r'\.next-bar\{[^}]*bottom:\s*calc\(10px \+ var\(--dock-h\)', HTML) is not None
      and 'z-index: 55' in HTML)
pc.js('__click(".subject-tab[data-subject=\\"ko\\"]"); __click("[data-ko-mode=\\"quiz\\"]")')
pc.js('__click("#quiz-tiers [data-play-tier=\\"easy\\"]")')
check('T11.17 during play before answering, next-bar stays hidden', pc.js('__byId("next-bar").hidden') is True)
pc.js('__answer(true)')
check('T11.18 after answering, btn-next is immediately visible in fixed next-bar (not inside feedback)',
      pc.js('__byId("next-bar").hidden') is False
      and pc.js('!!__byId("btn-next")') is True
      and pc.js('__byId("btn-next").parentNode.id') == 'next-bar'
      and pc.js('__q("#feedback #btn-next")') is None
      and pc.js('__byId("btn-next").textContent') == '다음 문제 →')
pc.js('__byId("btn-next").click()')
check('T11.19 next question hides & clears next-bar again',
      pc.js('__byId("next-bar").hidden') is True and pc.js('!!__byId("btn-next")') is False)
pc.js('__answer(false)')
check('T11.20 wrong answer also shows fixed next-bar button',
      pc.js('__byId("next-bar").hidden') is False and pc.js('__q("#next-bar #btn-next")') is not None)
check('T11.21 feedback card is lifted above the pinned next-bar and dock so the tip stays readable',
      '--dock-h' in HTML and '--nextbar-h' in HTML
      and re.search(r'\.next-bar\{[^}]*bottom:\s*calc\(10px \+ var\(--dock-h\) \+ 10px', HTML) is not None)
check('T11.21e revealFeedback helper exists and lifts the feedback card on show',
      'function revealFeedback(' in HTML and 'revealFeedback(fb)' in HTML)
check('T11.21b pinned bar only shows while the play screen is active (body.is-playing)',
      'body:not(.is-playing) .next-bar{ display: none !important; }' in HTML
      and pc.js('document.body.classList.contains("is-playing")') is True)
pc.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T11.21c leaving to another tab removes is-playing so the pinned bar disappears',
      pc.js('document.body.classList.contains("is-playing")') is False)
pc.js('__click(".dock-btn[data-tab=\\"today\\"]")')
check('T11.21d coming back mid-round restores is-playing and the same next button',
      pc.js('document.body.classList.contains("is-playing")') is True
      and pc.js('__byId("next-bar").hidden') is False and pc.js('!!__byId("btn-next")') is True)
pc.js('__byId("btn-quit").click()')
check('T11.22 quitting mid-round hides the pinned next-bar',
      pc.js('__byId("next-bar").hidden') is True and pc.js('!!__byId("btn-next")') is False)
pc.js('__click("[data-ko-mode=\\"quiz\\"]")')
pc.js('__click("#quiz-tiers [data-play-tier=\\"easy\\"]")')
for _ in range(9):
    pc.js('__answerAndNext(true)')
pc.js('__answer(true)')
check('T11.23 last question shows 결과 보기 → in pinned next-bar',
      pc.js('__byId("btn-next").textContent') == '결과 보기 →')
pc.js('__byId("btn-next").click()')
check('T11.24 result screen hides & clears the pinned next-bar',
      pc.js('__byId("screen-result").hidden') is False
      and pc.js('__byId("next-bar").hidden') is True and pc.js('!!__byId("btn-next")') is False)

print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, d)
    sys.exit(1)
print('ALL TESTS PASSED')
