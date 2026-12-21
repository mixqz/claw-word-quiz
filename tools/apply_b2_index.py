# -*- coding: utf-8 -*-
"""Phase B-2: index.html 에 영어 4단계(E0·E1·E2·E3) 확장을 적용한다.

한 번만 실행하는 빌드 보조 스크립트. 각 치환은 정확히 1번 일치해야 한다.
실행 전 index.html 사본은 tools/index_before_b2.html 로 남긴다(두 번 실행 금지).
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
HTML = os.path.join(APP, 'index.html')
BLOCK = os.path.join(TOOLS, 'b2_english_block.js')
SNAP = os.path.join(TOOLS, 'index_before_b2.html')

CSS_B2 = r'''
/* ==========================================================================
   Phase B-2 — E0~E3 단계 고르기 · 첫소리 찾기 · 디그래프 강조 · 단계별 기록
   ========================================================================== */
.en-stage-grid{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; margin-bottom: 16px; }
.en-stage-card{
  display: flex; align-items: center; gap: 10px; width: 100%;
  min-height: 62px; padding: 9px 11px; border: none; border-radius: 22px;
  background: var(--card); color: var(--ink); font-family: inherit; text-align: left;
  box-shadow: 0 4px 0 var(--edge), 0 8px 12px var(--shadow), inset 0 2px 0 var(--hi);
}
.en-stage-card:active{ transform: translateY(2px); box-shadow: 0 2px 0 var(--edge); }
.en-stage-card.is-sel{ box-shadow: 0 4px 0 #44548A, 0 8px 12px var(--shadow), inset 0 2px 0 var(--hi); }
.en-stage-id{
  flex: none; width: 44px; height: 44px; display: grid; place-items: center;
  border-radius: 14px; background: var(--card-2); color: var(--ink-soft);
  font-family: var(--font-display); font-size: 18px; box-shadow: 0 3px 0 var(--edge);
}
.en-stage-card.is-sel .en-stage-id{ background: #6C7FC0; color: #FFFFFF; box-shadow: 0 3px 0 #44548A; }
.en-stage-body{ flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.en-stage-body b{ font-family: var(--font-display); font-weight: 400; font-size: 17px; line-height: 1.2; }
.en-stage-body span{ font-size: 11px; font-weight: 700; color: var(--ink-soft); line-height: 1.35; }
.en-stage-prog{ font-variant-numeric: tabular-nums; }
.en-stage-tag{
  flex: none; padding: 2px 8px; border-radius: 999px;
  background: var(--card-2); color: var(--ink-soft);
  font-size: 10.5px; font-weight: 800; white-space: nowrap;
}
.en-stage-card.is-sel .en-stage-tag{ background: #E1E6FB; color: #33427F; }
@media (prefers-color-scheme: dark){
  .en-stage-card.is-sel .en-stage-tag{ background: #2A3358; color: #C9D4FF; }
}
@media (min-width: 720px){ .en-stage-grid{ grid-template-columns: repeat(2, minmax(0, 1fr)); } }

/* 첫소리 찾기: 큰 글자 카드 */
.en-first-card{ display: flex; flex-direction: column; align-items: center; gap: 4px; margin: 4px 0 6px; }
.en-first-letter{ font-family: var(--font-display); font-weight: 400; font-size: clamp(64px, 20vw, 96px); line-height: 1.05; color: var(--ink); letter-spacing: 2px; }
.en-first-note{ font-size: 12px; font-weight: 800; color: var(--ink-soft); }
.en-first-choice{ min-height: 76px; }
.en-first-choice .en-choice-word{ font-family: var(--font-display); font-size: clamp(26px, 8vw, 34px); }

/* 디그래프/블렌드 초점 (두 글자 한 덩어리) */
.en-focus.d-focus{ background: #6A45A0; color: #FFFFFF; }

/* 기록 탭: 단계별 마스터 막대 */
.en-stage-rows{ display: flex; flex-direction: column; gap: 6px; margin-top: 8px; }
.en-stage-row{ display: flex; align-items: center; gap: 8px; font-size: 11.5px; font-weight: 800; color: var(--ink-soft); }
.en-stage-row-id{ flex: none; width: 26px; font-family: var(--font-display); font-size: 14px; color: var(--ink); }
.en-stage-row-bar{ flex: 1; height: 8px; border-radius: 999px; background: var(--track); overflow: hidden; }
.en-stage-row-bar i{ display: block; height: 100%; border-radius: 999px; background: #6C7FC0; }
.en-stage-row-n{ flex: none; font-variant-numeric: tabular-nums; }
.en-srs-stages{ margin-top: -4px; }
'''

html = open(HTML, encoding='utf-8').read()
if not os.path.exists(SNAP):
    shutil.copyfile(HTML, SNAP)
block = open(BLOCK, encoding='utf-8').read().rstrip('\n')
n_before = len(html)

# 1) CSS
assert html.count('\n</style>') == 1
html = html.replace('\n</style>', '\n' + CSS_B2 + '\n</style>')

# 2) HTML: 단계 고르기 자리
old = '''        <div id="en-head"></div>
        <div id="en-modes"></div>'''
new = '''        <div id="en-head"></div>
        <div id="en-stages"></div>
        <div id="en-modes"></div>'''
assert html.count(old) == 1
html = html.replace(old, new)

# 3) HTML: E0·E2·E3 데이터 + E2·E3 그림 로드
old = '''<script src="en-audio-e1.js"></script>
<script src="en-imgdata-e1.js"></script>
<script>'''
new = '''<script src="en-audio-e0.js"></script>
<script src="en-audio-e1.js"></script>
<script src="en-audio-e2.js"></script>
<script src="en-audio-e3.js"></script>
<script src="en-imgdata-e1.js"></script>
<script src="en-imgdata-e23.js"></script>
<script>'''
assert html.count(old) == 1
html = html.replace(old, new)

# 4) JS 전역: E0·E2·E3 데이터 · E2·E3 그림
old = "  var EN_IMG = window.CWQ_EN_IMG || {};    // 영어 E1 신규 클레이 그림 15장 (en-imgdata-e1.js)"
new = ("  var EN_IMG = window.CWQ_EN_IMG || {};    // 영어 E1 신규 클레이 그림 15장 (en-imgdata-e1.js)\n"
       "  var EN_E0 = window.CWEN_E0 || null;      // 영어 E0 알파벳 26글자 (en-audio-e0.js)\n"
       "  var EN_E2 = window.CWEN_E2 || null;      // 영어 E2 단모음 u·e + 나머지 자음 (en-audio-e2.js)\n"
       "  var EN_E3 = window.CWEN_E3 || null;      // 영어 E3 이중자음·연속자음 (en-audio-e3.js)\n"
       "  var EN_IMG23 = window.CWQ_EN_IMG23 || {}; // 영어 E2·E3 신규 클레이 그림 30장 (en-imgdata-e23.js)\n"
       "  for (var _enik in EN_IMG23) if (Object.prototype.hasOwnProperty.call(EN_IMG23, _enik)) EN_IMG[_enik] = EN_IMG23[_enik];")
assert html.count(old) == 1
html = html.replace(old, new)

# 5) state: 고른 영어 단계 (저장하지 않음)
old = "    enScreen: null,   // null | 'play' | 'result' (영어 E1 파일럿)\n"
new = "    enScreen: null,   // null | 'play' | 'result' (영어)\n    enStage: 'E1',    // E0 | E1 | E2 | E3 (영어 단계 고르기 · 저장하지 않음)\n"
assert html.count(old) == 1
html = html.replace(old, new)

# 6) 영어 블록 전체 교체 (B-1 → B-2)
start_marker = '  /* ======================================================================\n     Phase B-1 — 영어 파닉스 E1 완성'
end_marker = '  /* ============ 시작 ============ */'
i0 = html.index(start_marker)
i1 = html.index(end_marker, i0)
html = html[:i0] + block + '\n\n' + html[i1:]

# 7) listHistory: en-first 모드 허용
old = "var em = (v.mode === 'en-gpc' || v.mode === 'en-sent' || v.mode === 'en-review') ? v.mode : 'en-word';"
new = "var em = (v.mode === 'en-gpc' || v.mode === 'en-sent' || v.mode === 'en-review' || v.mode === 'en-first') ? v.mode : 'en-word';"
assert html.count(old) == 1
html = html.replace(old, new)

# 8) renderHub: E0~E3 네 단계 모두 live 칩
old = "      enHtml += '<span class=\"en-chip' + (MA.en[e].id === 'E1' ? ' is-live' : '') + '\">' + esc(MA.en[e].id) + ' ' + esc(MA.en[e].name) + '</span>';"
new = "      enHtml += '<span class=\"en-chip' + ((MA.en[e].id === 'E0' || MA.en[e].id === 'E1' || MA.en[e].id === 'E2' || MA.en[e].id === 'E3') ? ' is-live' : '') + '\">' + esc(MA.en[e].id) + ' ' + esc(MA.en[e].name) + '</span>';"
assert html.count(old) == 1
html = html.replace(old, new)

old = '''    var enWordsN = 0, enDoneN = 0;
    var enStatsV = EN ? enStats() : null;
    if (EN){
      for (var ew in EN.words){'''
new = '''    var enWordsN = 0, enDoneN = 0, enAllH = null;
    var enStatsV = EN ? enStats() : null;
    if (EN){
      enAllH = enAllCounts();
      for (var ew in EN.words){'''
assert html.count(old) == 1
html = html.replace(old, new)

old = "            '<span class=\"subject-desc\">E1 완성 · 30단어 — 소리·글자 · 단어 · 짧은 문장</span>' +"
new = "            '<span class=\"subject-desc\">E0~E3 열림 · 150단어 — 알파벳 · CVC · 이중자음·블렌드</span>' +"
assert html.count(old) == 1
html = html.replace(old, new)

old = "            '<span class=\"subject-meta\">단어 ' + enWordsN + '개 · 쌍 ' + EN.pairs.length + '개 · 음소 ' + (EN.phonemes ? EN.phonemes.length : 0) + '개 · 문장 ' + (EN.sentences ? EN.sentences.length : 0) + '개' + (enStatsV && enStatsV.answered ? (' · ' + enStatsV.rounds + '판 ' + Math.round(enStatsV.correct / enStatsV.answered * 100) + '%') : ' · 아직 시작 전') + (enDueH > 0 ? (' · 복습 ' + enDueH + '개') : '') + '</span>' +"
new = "            '<span class=\"subject-meta\">단어 ' + (enAllH ? enAllH.words : enWordsN) + '개 · 쌍 ' + (enAllH ? enAllH.pairs : 0) + '개 · 소리·글자 ' + (enAllH ? enAllH.phonemes : 0) + '개 · 알파벳 ' + (enAllH ? enAllH.letters : 0) + '글자 · 문장 ' + (enAllH ? enAllH.sentences : 0) + '개' + (enStatsV && enStatsV.answered ? (' · ' + enStatsV.rounds + '판 ' + Math.round(enStatsV.correct / enStatsV.answered * 100) + '%') : ' · 아직 시작 전') + (enDueH > 0 ? (' · 복습 ' + enDueH + '개') : '') + '</span>' +"
assert html.count(old) == 1
html = html.replace(old, new)

open(HTML, 'w', encoding='utf-8').write(html)
print('index.html updated: %d -> %d bytes (+%d)' % (n_before, len(html.encode('utf-8')), len(html.encode('utf-8')) - n_before))
