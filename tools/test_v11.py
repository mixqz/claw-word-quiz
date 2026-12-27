# -*- coding: utf-8 -*-
"""말랑 낱말 퀴즈 v1.1 — 데이터·이미지·mock-DOM 흐름 검증."""
import base64
import datetime
import io
import json
import os
import re
import sys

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
DAY = 86400000

HTML = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
WORDS = json.load(open(os.path.join(APP, 'docs', 'words-v11.json'), encoding='utf-8'))
WORDS_BY_ID = {w['id']: w for w in WORDS}
MOCKDOM = open(os.path.join(TOOLS, 'mockdom.js'), encoding='utf-8').read()

# body markup & inline script
body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1
INLINE = inline_scripts[0]
IMGDATA_FILES = sorted(f for f in os.listdir(APP) if f.startswith('imgdata-') and f.endswith('.js'))
IMGDATA = [open(os.path.join(APP, f), encoding='utf-8').read() for f in IMGDATA_FILES]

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
    def __init__(self, seed=None, do_init=True):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        for s in IMGDATA:
            self.ctx.eval(s)
        self.ctx.eval('var WORDS = ' + json.dumps(WORDS, ensure_ascii=False) + ';')
        self.ctx.eval(HELPERS)
        self.inited = False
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


# ============================================================================
# 1. 데이터 검증
# ============================================================================
print('\n=== 1. DATA ===')
check('T1.1 100 items', len(WORDS) == 100, len(WORDS))
ids = [w['id'] for w in WORDS]
answers = [w['answer'] for w in WORDS]
check('T1.2 unique ids', len(set(ids)) == 100)
check('T1.3 unique answers', len(set(answers)) == 100,
      [a for a in answers if answers.count(a) > 1])
check('T1.4 answer != wrong', all(w['answer'] != w['wrong'] for w in WORDS))
bad_fields = []
for w in WORDS:
    if w['cat'] not in ('vowel', 'batchim', 'tense', 'morph', 'sai', 'loan', 'pair'):
        bad_fields.append('cat:' + w['id'])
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
check('T1.5 all structured fields valid', not bad_fields, bad_fields)

myths = [w['id'] for w in WORDS if ('밝은' in w['tip'] or '어두운' in w['tip'] or "'ㅐ'를 써요" in w['tip'])]
check('T1.6 no ㅐ/ㅔ sound myth in tips', not myths, myths)
check('T1.7 no legacy C ids / weak B ids present',
      not any(i in WORDS_BY_ID for i in ['sweet_potato', 'dog', 'cat', 'chick', 'tiger', 'watermelon',
                                          'strawberry', 'grapes', 'pizza', 'umbrella', 'backpack', 'hat',
                                          'seesaw', 'train', 'airplane', 'ambulance', 'firetruck', 'calf',
                                          'cucumber', 'snack', 'banana', 'peach', 'pencil_case', 'toad',
                                          'owl', 'octopus', 'squirrel', 'crow', 'bicycle']))
check('T1.8 fixed B distractors',
      WORDS_BY_ID['pig']['wrong'] == '되지' and WORDS_BY_ID['frog']['wrong'] == '게구리'
      and WORDS_BY_ID['penguin']['wrong'] == '팽귄')
from collections import Counter
lv = Counter(w['level'] for w in WORDS)
ct = Counter(w['cat'] for w in WORDS)
cd = Counter(w['cardType'] for w in WORDS)
print('  levels:', dict(lv), 'cats:', dict(ct), 'cards:', dict(cd))
check('T1.9 level counts 34/33/33', lv == {'easy': 34, 'medium': 33, 'hard': 33})
check('T1.10 card types 86 image / 14 context', cd == {'image': 86, 'context': 14})
new_img_ids = {'leaf_tree', 'runny_nose', 'lower_teeth', 'sunrise', 'okay', 'good', 'sit_hug', 'eight', 'wide', 'short', 'price', 'done', 'stairs', 'sweater', 'backyard'}
check('T1.11 15 new image cards are the image set',
      all(WORDS_BY_ID[i]['cardType'] == 'image' for i in new_img_ids))
ctx_expected = {'together', 'did', 'went', 'not_do', 'will_do', 'insist', 'dislike', 'many', 'clear', 'read', 'attach', 'times_count', 'focus', 'count'}
check('T1.12 14 context cards are the context set',
      {w['id'] for w in WORDS if w['cardType'] == 'context'} == ctx_expected)

# 규범 팁 13개 중 남아 있는 항목이 고쳐졌는지
tip = lambda i: WORDS_BY_ID[i]['tip']
check('T1.13 fixed legacy tips', all(k not in tip(i) for i, k in [
    ('ant', '밝은'), ('pig', '되어'), ('toothbrush', "'이' 사이"), ('tteokbokki', '겹받침'),
    ('pillow', '베는'), ('oriental_melon', '쓰지 않아요'), ('egg', '게가 아니에요'),
    ('clock', '게가 아니에요'), ('raindrop', '비에 젖은'),
]))

# ============================================================================
# 2. 이미지 검증 (직접 디코드 + 포함 관계)
# ============================================================================
print('\n=== 2. IMAGES ===')
img_js = '\n'.join(IMGDATA)
urls = dict(re.findall(r'window\.CWQ_IMG\["([a-z_0-9]+)"\]="(data:image/webp;base64,[^"]+)";', img_js))
check('T2.1 86 embedded images', len(urls) == 86, len(urls))
image_ids = {w['id'] for w in WORDS if w['cardType'] == 'image'}
check('T2.2 embedded keys == image item ids (no obsolete entries)', set(urls) == image_ids,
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
check('T2.3 all embedded images decode as 360x360 WebP', not bad_img, bad_img)
total_img_kb = sum(len(u) for u in urls.values()) / 1024
print('  embedded image base64 total: %.1f KB' % total_img_kb)
check('T2.4 image bundle < 600KB base64', total_img_kb < 600, total_img_kb)
check('T2.5 no external URLs in index.html',
      'http://' not in HTML and 'https://' not in HTML and '//cdn' not in HTML)
check('T2.6 no alert/confirm/prompt calls', not re.search(r'\b(alert|confirm|prompt)\s*\(', INLINE))
check('T2.7 no speechSynthesis/TTS in v1.1', 'speechSynthesis' not in HTML)
check('T2.8 safe-area inset + data-wide + Jua/Pretendard kept',
      'env(safe-area-inset-bottom)' in HTML and 'data-wide' in HTML.split('\n')[1]
      and '"Jua"' in HTML and '"Pretendard"' in HTML)

# ============================================================================
# 3. 초기 로드: 저장소 무쓰기 + 홈 렌더
# ============================================================================
print('\n=== 3. INITIAL LOAD ===')
p = Page()
check('T3.1 zero localStorage writes on initial load', p.js('__writeLog()') == '[]', p.js('__writeLog()'))
check('T3.2 storage still empty', p.js('localStorage.length') == 0)
check('T3.3 3 level cards', p.js('__qa("#level-grid .level-card").length') == 3)
check('T3.4 7 category focus cards', p.js('__qa("#cat-grid .cat-card").length') == 7)
check('T3.5 summary strip has 3 tiles', p.js('__qa("#summary-strip .sum-tile").length') == 3)
check('T3.6 level card counts shown (쉬움 34)',
      '34개' in texts(p, '#level-grid .level-meta')[0])
cat_names = texts(p, '#cat-grid .cat-name')
check('T3.7 category names include 7 types',
      cat_names == ['모음 ㅐ·ㅔ', '받침·소리', '된소리', '어법·형태', '사이시옷', '외래어', '헷갈리는 쌍'], cat_names)

# ============================================================================
# 4. 한 판 풀기: 설명 피드백(맞음·틀림), SRS 기록, 결과·통계·최고기록·스트릭
# ============================================================================
print('\n=== 4. QUIZ FLOW ===')
p.js('__click(".level-card[data-level=\\"easy\\"]")')
check('T4.1 play screen opened', p.js('__byId("screen-play").hidden') is False)
check('T4.2 play count 1 / 10', p.js('__byId("play-count").textContent') == '1 / 10')
check('T4.3 two choices', p.js('__qa("#choices .choice").length') == 2)
check('T4.4 stage shows image card with caption or context card', p.js('(!!__byId("photo-frame") && !!__q(".q-caption")) || (!!__q(".context-card") && !!__q(".context-sentence"))'))
q1 = json.loads(p.js('JSON.stringify(__answer(false))'))  # first answer wrong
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
q2 = json.loads(p.js('JSON.stringify(__answer(true))'))  # second answer right
fb_cls = p.js('__byId("feedback").className')
check('T4.12 right feedback shown with explanation', 'show' in fb_cls and 'ok' in fb_cls
      and p.js('__q("#feedback .fb-rule").textContent') == q2['rule']
      and p.js('__q("#feedback .fb-tip").textContent') == q2['tip'], fb_cls)
check('T4.13 right feedback awaits 다음 문제 (no auto-skip)', bool(p.js('!!__byId("btn-next") && __curQ() && __byId("play-count").textContent === "2 / 10"')))
card2 = json.loads(p.js('JSON.stringify(__storage()["cwq_card_' + q2['id'] + '"])'))
now_js = p.js('Date.now()')
check('T4.14 right answer on new word -> box 1, due +1 day',
      card2['box'] == 1 and card2['okCount'] == 1 and abs((card2['due'] - now_js) - 1 * DAY) < 5000, card2)
p.js('__byId("btn-next").click()')
# finish remaining 8 correctly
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

# 4b. context card flow (category focus: morph has context items)
print('\n=== 4b. CONTEXT CARD & CATEGORY FOCUS ===')
p.js('__click(".dock-btn[data-tab=\\"today\\"]")')
p.js('__byId("res-home").click()')
p.js('__click(".cat-card[data-cat=\\"morph\\"]")')
check('T4b.1 category focus chip 모음? -> 어법·형태', p.js('__byId("play-chip").textContent') == '어법·형태')
check('T4b.2 morph round has 9 questions (all available)', '/ 9' in p.js('__byId("play-count").textContent'))
# find a context card by answering until one appears (morph has 4 context items)
found_ctx = False
for i in range(9):
    is_ctx = p.js('!!__byId("q-prompt") && __byId("q-prompt").textContent === "빈칸에 알맞은 낱말은?"')
    if p.js('!!__q(".context-card")'):
        found_ctx = True
        qx = json.loads(p.js('JSON.stringify(__curQ())'))
        sent_html_ok = p.js('!!__q(".context-sentence .blank")')
        check('T4b.3 context card shows sentence blank + badge', sent_html_ok and p.js('!!__q(".context-card .context-badge")'))
        p.js('__answer(false)')
        check('T4b.4 context wrong feedback has diff + rule', p.js('__qa("#feedback .fb-compare .ch-diff").length') >= 1 and p.js('!!__q("#feedback .fb-rule")'))
        p.js('__byId("btn-next").click()')
    else:
        p.js('__answer(true); var __n=__byId("btn-next"); if(__n) __n.click();')
    if p.js('__byId("screen-result").hidden') is False:
        break
check('T4b.5 context card encountered in morph focus round', found_ctx)
# deterministic image card check: loan category has only image cards (10)
p.js('__byId("res-home") && __byId("res-home").click()')
p.js('__click(".cat-card[data-cat=\\"loan\\"]")')
check('T4b.6 loan focus round opens with clay image + caption',
      p.js('!!__q(".photo-frame #q-img") && __byId("q-img").getAttribute("src").indexOf("data:image/webp;base64,") === 0 && __text("#card-stage .cap-label") === "문장"')
      and p.js('__qa("#card-stage .photo-frame").length') == 1)

# 4c. quit mid-round: no stats/streak/history writes
p2 = Page()
p2.js('__click(".level-card[data-level=\\"hard\\"]")')
p2.js('__answer(true)')
p2.js('__byId("btn-quit").click()')
st2 = json.loads(p2.js('JSON.stringify(__storage())'))
check('T4c.1 quit mid-round: card saved but no stats/streak/history',
      any(k.startswith('cwq_card_') for k in st2) and 'cwq_stats' not in st2
      and 'cwq_streak' not in st2 and not any(k.startswith('cwq_history_') for k in st2), list(st2))
check('T4c.2 quit returns home', p2.js('__byId("screen-home").hidden') is False)

# ============================================================================
# 5. 라이트너 박스 SRS: 0→1→3→7→14→30, 오답 → 0
# ============================================================================
print('\n=== 5. LEITNER SRS ===')
now_ms = int(datetime.datetime.now().timestamp() * 1000)
seed = {'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0})}
p = Page(seed)
check('T5.1 due badge shows 1', p.js('__byId("review-badge").hidden') is False and p.js('__byId("review-badge").textContent') == '1')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
check('T5.2 review tab shows due group', '지금 복습할 낱말' in p.js('__byId("view-review").textContent'))
check('T5.3 복습 시작하기 enabled', p.js('__byId("btn-review-all").disabled') is False)
expected_boxes = [1, 2, 3, 4, 5]
intervals = [0, 1, 3, 7, 14, 30]
for box in expected_boxes:
    if box > 1:
        # make due again (simulate elapsed time)
        c = p.js('JSON.stringify(__storage()["cwq_card_ant"])') and json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
        c['due'] = int(datetime.datetime.now().timestamp() * 1000) - 1000
        p.ctx.eval('localStorage.setItem("cwq_card_ant", ' + json.dumps(json.dumps(c)) + ')')
        p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
    p.js('__byId("btn-review-all").click()')
    q = json.loads(p.js('JSON.stringify(__answer(true))'))
    p.js('__byId("btn-next").click()')
    card = json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
    now_js = p.js('Date.now()')
    ok = card['box'] == box and abs((card['due'] - now_js) - intervals[box] * DAY) < 5000 and card['okCount'] == box
    check('T5.4 correct -> box %d, due +%dd' % (box, intervals[box]), ok, card)
# wrong resets to 0
c = p.js('JSON.stringify(__storage()["cwq_card_ant"])') and json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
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
# review grouping: learning (future box 2) and master (box 5 future)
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
# 6. 예전 cwq_wrong_* 이관 + '이제 알아요'(30일) + 되돌리기
# ============================================================================
print('\n=== 6. LEGACY MIGRATION & 이제 알아요 ===')
seed = {'cwq_wrong_ant': json.dumps({'level': 'easy', 'at': 1730000000000}), 'cwq_wrong_pig': json.dumps({'level': 'easy', 'at': 1730000000000})}
p = Page(seed)
check('T6.1 load with legacy keys writes nothing', p.js('__writeLog()') == '[]', p.js('__writeLog()'))
check('T6.2 legacy keys treated as due (badge 2)', p.js('__byId("review-badge").textContent') == '2')
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
txt = p.js('__byId("view-review").textContent')
check('T6.3 legacy words appear in due group as box 0', '개미' in txt and '돼지' in txt and '박스 0' in txt)
check('T6.4 still no cwq_card_ant written before interaction', p.js('__storage()["cwq_card_ant"] === undefined'))
# manual master pig (legacy-only) then undo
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
# manual master with existing card + undo
seed = {'cwq_card_ant': json.dumps({'box': 2, 'due': now_ms + 3 * DAY, 'wrongCount': 1, 'okCount': 2, 'last': now_ms - DAY})}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
before_raw = p.js('localStorage.getItem("cwq_card_ant")')
p.js('__click("[data-master=\\"ant\\"]")')
c = p.js('JSON.stringify(__storage()["cwq_card_ant"])') and json.loads(p.js('JSON.stringify(__storage()["cwq_card_ant"])'))
check('T6.9 manual master existing box2 -> box5 +30d', c['box'] == 5 and abs(c['due'] - p.js('Date.now()') - 30 * DAY) < 5000, c)
p.js('__byId("toast-undo").click()')
after_raw = p.js('localStorage.getItem("cwq_card_ant")')
check('T6.10 undo restores exact previous card', after_raw == before_raw, (before_raw, after_raw))
# legacy answering in review migrates automatically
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
# 7. 부모용 요약: 약한 유형 TOP 2 + 막대그래프 + 집중 연습 진입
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
check('T7.5 ring shows master % (1/100=1%)', p.js('__text("#view-records .ring-inner")') == '1%')
check('T7.6 totals 3 rounds / 30 answered / 53%',
      texts(p, '#view-records .stat strong') == ['3', '30', '53%'], texts(p, '#view-records .stat strong'))
check('T7.7 best record card shows 8 / 10', '8' in p.js('__text("#view-records .best-score")'))
p.js('__click(".weak-go[data-weak=\\"vowel\\"]")')
check('T7.8 weak practice launches vowel focus round',
      p.js('__byId("screen-play").hidden') is False and p.js('__byId("play-chip").textContent') == '모음 ㅐ·ㅔ')
check('T7.9 vowel focus round 10 questions', p.js('__byId("play-count").textContent') == '1 / 10')

# ============================================================================
# 8. 도감: 상태·필터·자물쇠 표시·상세 시트
# ============================================================================
print('\n=== 8. DEX ===')
seed = {
    'cwq_card_ant': json.dumps({'box': 1, 'due': now_ms + DAY, 'wrongCount': 0, 'okCount': 1, 'last': now_ms}),
    'cwq_card_pig': json.dumps({'box': 5, 'due': now_ms + 30 * DAY, 'wrongCount': 1, 'okCount': 5, 'last': now_ms}),
    'cwq_card_leaf_tree': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 1, 'okCount': 0, 'last': now_ms}),
    'cwq_wrong_frog': json.dumps({'level': 'medium', 'at': 1730000000000}),
}
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"dex\\"]")')
check('T8.1 dex shows 100 tiles', p.js('__qa("#dex-grid .dex-tile").length') == 100)
check('T8.2 pig is master with star', p.js('__q("[data-dex=\\"pig\\"]").className').find('is-master') != -1
      and p.js('!!__q("[data-dex=\\"pig\\"] .dex-star")') and p.js('__text("[data-dex=\\"pig\\"] .dex-name")') == '돼지')
check('T8.3 ant is learning box 1', p.js('__q("[data-dex=\\"ant\\"]").className').find('is-learning') != -1
      and p.js('__text("[data-dex=\\"ant\\"] .dex-box")') == '1')
check('T8.4 legacy frog shown as learning 오늘', p.js('__q("[data-dex=\\"frog\\"]").className').find('is-learning') != -1
      and p.js('__text("[data-dex=\\"frog\\"] .dex-box")') == '오늘')
check('T8.5 unvisited is locked with ???', p.js('__q("[data-dex=\\"sun\\"]").className').find('is-new') != -1
      and p.js('__text("[data-dex=\\"sun\\"] .dex-name")') == '???'
      and p.js('!!__q("[data-dex=\\"sun\\"] .dex-pic img")'))
# filter master
p.js('__click("[data-fstate=\\"master\\"]")')
check('T8.6 state filter master -> 1 tile', p.js('__qa("#dex-grid .dex-tile").length') == 1)
p.js('__click("[data-fcat=\\"vowel\\"]")')
check('T8.7 cat vowel + master -> 1 (pig)', p.js('__qa("#dex-grid .dex-tile").length') == 1)
p.js('__click("[data-fstate=\\"learning\\"]")')
vowel_learning = texts(p, '#dex-grid .dex-tile .dex-name')
check('T8.8 cat vowel + learning -> 2 (개미, 개구리)', len(vowel_learning) == 2 and '개미' in vowel_learning and '개구리' in vowel_learning, vowel_learning)
# detail sheet unlocked
p.js('__click("[data-dex=\\"ant\\"]")')
sheet_txt = p.js('__byId("dex-sheet-back").textContent')
check('T8.9 sheet opens for unlocked word with tip & full sentence',
      p.js('__byId("dex-sheet-back").hidden') is False and '개미' in sheet_txt
      and WORDS_BY_ID['ant']['tip'] in sheet_txt and '개미' in sheet_txt)
p.js('__click("#dex-close")')
check('T8.10 sheet closes', p.js('__byId("dex-sheet-back").hidden') is True)
# locked sheet
p.js('__click("[data-fstate=\\"new\\"]")')
p.js('__click("[data-fcat=\\"all\\"]")')
p.js('__click("[data-dex=\\"turtle\\"]")')
check('T8.11 new word sheet says locked (no answer leak)',
      '아직 안 만난 낱말이에요' in p.js('__byId("dex-sheet-back").textContent')
      and WORDS_BY_ID['turtle']['tip'] not in p.js('__byId("dex-sheet-back").textContent'))
p.js('__byId("dex-sheet-back").click()')  # click backdrop closes? target is backdrop itself
check('T8.12 backdrop click closes sheet', p.js('__byId("dex-sheet-back").hidden') is True)

# ============================================================================
# 9. 스트릭·히스토리 상한·기존 기록 호환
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
# streak broken (>1 day) resets to 1 gently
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
# history cap 20 + legacy history compat
seed = {
    'cwq_card_ant': json.dumps({'box': 0, 'due': now_ms - 1000, 'wrongCount': 0, 'okCount': 0, 'last': 0}),
}
for i in range(22):
    seed['cwq_history_%d' % (1700000000000 + i)] = json.dumps({'t': 1700000000000 + i, 'mode': 'level', 'level': 'easy', 'score': 5, 'total': 10})
seed['cwq_history_legacy'] = json.dumps({'t': 1600000000000, 'mode': 'review', 'level': 'easy', 'score': 3, 'total': 5})
p = Page(seed)
p.js('__click(".dock-btn[data-tab=\\"review\\"]")')
p.js('__byId("btn-review-all").click()')
p.js('__answerAndNext(true)')
st = json.loads(p.js('JSON.stringify(__storage())'))
hkeys = [k for k in st if k.startswith('cwq_history_')]
check('T9.5 history capped at 20', len(hkeys) == 20, len(hkeys))
p.js('__click(".dock-btn[data-tab=\\"records\\"]")')
check('T9.6 records renders legacy history rows', p.js('__qa("#view-records .hist-row").length') == 20)
# home today count
p.js('__click(".dock-btn[data-tab=\\"today\\"]")')
p.js('__byId("res-home").click()') if p.js('!!__byId("res-home") && __byId("screen-result").hidden === false') else None
p.js('__click(".dock-btn[data-tab=\\"today\\"]")')
check('T9.7 home 오늘 푼 문제 counts today round', texts(p, '#summary-strip .sum-tile strong')[0] == '1')

# ============================================================================
# 10. 전체 재확인: 코드/데이터 정적 검사
# ============================================================================
print('\n=== 10. STATIC CHECKS ===')
check('T10.1 old v1.0 wrong-note write calls removed',
      "setItem(KEY_PREFIX_WRONG" not in INLINE and "KEY_PREFIX_WRONG" not in INLINE)
check('T10.2 no remaining 밝은 ㅐ anywhere in index.html', '밝은' not in HTML)
check('T10.3 CSS keeps dark mode & reduced motion',
      'prefers-color-scheme: dark' in HTML and 'prefers-reduced-motion' in HTML)
check('T10.4 all dock tabs have views', all(('id="view-%s"' % t) in HTML for t in ['today', 'review', 'dex', 'records']))
check('T10.5 four dock buttons', p.js('__qa(".dock-btn").length') == 4)

print('\n============================================')
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print(' -', n, d)
    sys.exit(1)
print('ALL TESTS PASSED')
