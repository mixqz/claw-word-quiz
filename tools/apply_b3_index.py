# -*- coding: utf-8 -*-
"""Phase B-3: index.html 에 영어 E4·E5·E6 + 하트워드 220 확장을 적용한다.

한 번만 실행하는 빌드 보조 스크립트. 각 치환은 정확히 1번 일치해야 한다.
실행 전 index.html 사본은 tools/index_before_b3.html 로 남긴다(두 번 실행 금지).
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
HTML = os.path.join(APP, 'index.html')
BLOCK = os.path.join(TOOLS, 'b3_english_block.js')
SNAP = os.path.join(TOOLS, 'index_before_b3.html')

CSS_B3 = r'''
/* ==========================================================================
   Phase B-3 — 매직 E · R-조절 · 모음팀·묵음 패턴 강조 · 하트워드 220
   ========================================================================== */
.en-focus.v-magic{ background: #2E7D8C; color: #FFFFFF; }
.en-focus.silent-e{ background: #C3CAD6; color: #39414F; }
.en-focus.r-focus{ background: #B5651D; color: #FFFFFF; }
.en-focus.t-focus{ background: #A63C7A; color: #FFFFFF; }
.en-focus.s-focus{ background: #5D6470; color: #FFFFFF; }
.silent-letter{ opacity: .45; text-decoration: line-through; }
.hw-word .hw-heart{ color: #D6336C; text-decoration: underline wavy #F08CAE; text-underline-offset: 3px; }
.en-hw-wrap{ padding: 14px; border-radius: 26px; margin-bottom: 16px; display: flex; flex-direction: column; gap: 10px; }
.en-hw-head{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.en-hw-head b{ font-family: var(--font-display); font-weight: 400; font-size: 19px; }
.en-hw-badge{ font-size: 11px; font-weight: 800; color: #B0245A; background: #FFE3EC; border-radius: 999px; padding: 3px 9px; white-space: nowrap; }
.en-hw-meta{ margin: 0; font-size: 12px; font-weight: 700; color: var(--ink-soft); }
.en-hw-levels{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 7px; }
.en-hw-level{ display: flex; align-items: center; gap: 8px; width: 100%; min-height: 50px; padding: 7px 12px; border: none; border-radius: 18px; background: var(--card-2); color: var(--ink); font-family: inherit; text-align: left; box-shadow: 0 3px 0 var(--edge); }
.en-hw-level:active{ transform: translateY(2px); box-shadow: 0 1px 0 var(--edge); }
.en-hw-level b{ font-family: var(--font-display); font-weight: 400; font-size: 16px; white-space: nowrap; }
.en-hw-level span{ flex: 1; min-width: 0; font-size: 11.5px; font-weight: 700; color: var(--ink-soft); }
.en-hw-level .en-hw-level-go{ flex: none; font-weight: 800; color: var(--ink-soft); }
@media (min-width: 720px){ .en-hw-levels{ grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.en-hw-list-wrap{ border-radius: 18px; background: var(--card-2); padding: 8px 11px; }
.en-hw-list-wrap summary{ cursor: pointer; font-size: 13px; font-weight: 800; color: var(--ink); list-style: none; }
.en-hw-list-wrap summary span{ font-size: 11px; font-weight: 700; color: var(--ink-soft); }
.en-hw-list-head{ margin: 12px 0 6px; font-family: var(--font-display); font-weight: 400; font-size: 15px; }
.en-hw-list-head span{ font-family: var(--font-body); font-size: 11px; font-weight: 700; color: var(--ink-soft); }
.en-hw-list{ display: flex; flex-wrap: wrap; gap: 6px; }
.en-hw-item{ display: flex; flex-direction: column; align-items: flex-start; gap: 1px; min-height: 44px; padding: 5px 10px; border: none; border-radius: 14px; background: var(--card); color: var(--ink); font-family: inherit; text-align: left; box-shadow: 0 2px 0 var(--edge); }
.en-hw-item:active{ transform: translateY(1px); box-shadow: 0 1px 0 var(--edge); }
.en-hw-item .en-word{ font-size: 19px; }
.en-hw-tip{ font-size: 10px; font-weight: 700; color: var(--ink-soft); max-width: 190px; line-height: 1.3; }
.en-hw-qcard{ display: flex; flex-direction: column; align-items: center; gap: 2px; margin: 2px 0 4px; }
.en-hw-qbadge{ font-family: var(--font-display); font-size: 22px; color: #B0245A; line-height: 1.15; }
.en-hw-choice .en-choice-word{ font-size: clamp(22px, 6.8vw, 30px); letter-spacing: .3px; }
.en-stage-row-bar.is-hw i{ background: #D6336C; }
.en-road-card.is-done{ box-shadow: 0 4px 0 #35706E, 0 8px 12px var(--shadow), inset 0 2px 0 var(--hi); }
.en-road-card.is-done .en-road-id{ background: #4E9A92; color: #FFFFFF; box-shadow: 0 3px 0 #35706E; }
.hw-ctx{ color: #B0245A; }
@media (max-width: 719px){
  #en-stage .en-hw-qcard{ margin: 0; }
  #en-stage .en-hw-qbadge{ font-size: clamp(18px, 5.6vw, 24px); }
}
'''

html = open(HTML, encoding='utf-8').read()
if not os.path.exists(SNAP):
    shutil.copyfile(HTML, SNAP)
block = open(BLOCK, encoding='utf-8').read().rstrip('\n')
n_before = len(html)


def rep(old, new, n=1):
    global html
    c = html.count(old)
    assert c == n, 'expected %d got %d: %r' % (n, c, old[:100])
    html = html.replace(old, new)


# 1) CSS
rep('\n</style>', '\n' + CSS_B3 + '\n</style>')

# 2) HTML: 하트워드 섹션
rep('''        <div id="en-modes"></div>
        <div id="en-roadmap"></div>''', '''        <div id="en-modes"></div>
        <div id="en-hw"></div>
        <div id="en-roadmap"></div>''')

# 3) 스크립트: E4·E5·E6·HW 데이터 + E4~E6 그림
rep('''<script src="en-audio-e3.js"></script>
<script src="en-imgdata-e1.js"></script>
<script src="en-imgdata-e23.js"></script>''', '''<script src="en-audio-e3.js"></script>
<script src="en-audio-e4.js"></script>
<script src="en-audio-e5.js"></script>
<script src="en-audio-e6.js"></script>
<script src="en-audio-hw.js"></script>
<script src="en-imgdata-e1.js"></script>
<script src="en-imgdata-e23.js"></script>
<script src="en-imgdata-e456.js"></script>''')

# 4) JS 전역
rep('''  var EN_E3 = window.CWEN_E3 || null;      // 영어 E3 이중자음·연속자음 (en-audio-e3.js)
  var EN_IMG23 = window.CWQ_EN_IMG23 || {}; // 영어 E2·E3 신규 클레이 그림 30장 (en-imgdata-e23.js)
  for (var _enik in EN_IMG23) if (Object.prototype.hasOwnProperty.call(EN_IMG23, _enik)) EN_IMG[_enik] = EN_IMG23[_enik];''', '''  var EN_E3 = window.CWEN_E3 || null;      // 영어 E3 이중자음·연속자음 (en-audio-e3.js)
  var EN_E4 = window.CWEN_E4 || null;      // 영어 E4 매직 E (en-audio-e4.js)
  var EN_E5 = window.CWEN_E5 || null;      // 영어 E5 R-조절 모음 (en-audio-e5.js)
  var EN_E6 = window.CWEN_E6 || null;      // 영어 E6 모음팀·이중모음·묵음 (en-audio-e6.js)
  var EN_HW = window.CWEN_HW || null;      // Dolch 220 하트워드 (en-audio-hw.js)
  var EN_IMG23 = window.CWQ_EN_IMG23 || {}; // 영어 E2·E3 신규 클레이 그림 30장 (en-imgdata-e23.js)
  for (var _enik in EN_IMG23) if (Object.prototype.hasOwnProperty.call(EN_IMG23, _enik)) EN_IMG[_enik] = EN_IMG23[_enik];
  var EN_IMG456 = window.CWQ_EN_IMG456 || {}; // 영어 E4·E5·E6 신규 클레이 그림 36장 (en-imgdata-e456.js)
  for (var _enik2 in EN_IMG456) if (Object.prototype.hasOwnProperty.call(EN_IMG456, _enik2)) EN_IMG[_enik2] = EN_IMG456[_enik2];''')

# 5) state 주석
rep("    enStage: 'E1',    // E0 | E1 | E2 | E3 (영어 단계 고르기 · 저장하지 않음)\n",
    "    enStage: 'E1',    // E0 | E1 | E2 | E3 | E4 | E5 | E6 (영어 단계 고르기 · 저장하지 않음)\n")

# 6) listHistory: en-hw 모드 허용
rep("var em = (v.mode === 'en-gpc' || v.mode === 'en-sent' || v.mode === 'en-review' || v.mode === 'en-first') ? v.mode : 'en-word';",
    "var em = (v.mode === 'en-gpc' || v.mode === 'en-sent' || v.mode === 'en-review' || v.mode === 'en-first' || v.mode === 'en-hw') ? v.mode : 'en-word';")

# 7) renderHub: E0~E6 모두 live · 허브 문구
rep("      enHtml += '<span class=\"en-chip' + ((MA.en[e].id === 'E0' || MA.en[e].id === 'E1' || MA.en[e].id === 'E2' || MA.en[e].id === 'E3') ? ' is-live' : '') + '\">' + esc(MA.en[e].id) + ' ' + esc(MA.en[e].name) + '</span>';",
    "      enHtml += '<span class=\"en-chip is-live\">' + esc(MA.en[e].id) + ' ' + esc(MA.en[e].name) + '</span>';")

rep("            '<span class=\"subject-desc\">E0~E3 열림 · 150단어 — 알파벳 · CVC · 이중자음·블렌드</span>' +",
    "            '<span class=\"subject-desc\">E0~E6 + 하트워드 · 339단어 — 파닉스 완주!</span>' +")

rep("            '<span class=\"subject-meta\">단어 ' + (enAllH ? enAllH.words : enWordsN) + '개 · 쌍 ' + (enAllH ? enAllH.pairs : 0) + '개 · 소리·글자 ' + (enAllH ? enAllH.phonemes : 0) + '개 · 알파벳 ' + (enAllH ? enAllH.letters : 0) + '글자 · 문장 ' + (enAllH ? enAllH.sentences : 0) + '개' + (enStatsV && enStatsV.answered ? (' · ' + enStatsV.rounds + '판 ' + Math.round(enStatsV.correct / enStatsV.answered * 100) + '%') : ' · 아직 시작 전') + (enDueH > 0 ? (' · 복습 ' + enDueH + '개') : '') + '</span>' +",
    "            '<span class=\"subject-meta\">단어 ' + (enAllH ? enAllH.words : enWordsN) + '개 · 하트워드 ' + (enAllH ? enAllH.hw : 0) + '개 · 쌍 ' + (enAllH ? enAllH.pairs : 0) + '개 · 소리·글자 ' + (enAllH ? enAllH.phonemes : 0) + '개 · 알파벳 ' + (enAllH ? enAllH.letters : 0) + '글자 · 문장 ' + (enAllH ? enAllH.sentences : 0) + '개' + (enStatsV && enStatsV.answered ? (' · ' + enStatsV.rounds + '판 ' + Math.round(enStatsV.correct / enStatsV.answered * 100) + '%') : ' · 아직 시작 전') + (enDueH > 0 ? (' · 복습 ' + enDueH + '개') : '') + '</span>' +")

# 8) 영어 블록 전체 교체 (B-2 → B-3)
start_marker = '  /* ======================================================================\n     Phase B-2 — 영어 파닉스 E0 · E1 · E2 · E3'
end_marker = '  /* ============ 시작 ============ */'
i0 = html.index(start_marker)
i1 = html.index(end_marker, i0)
html = html[:i0] + block + '\n\n' + html[i1:]

open(HTML, 'w', encoding='utf-8').write(html)
print('index.html updated: %d -> %d bytes (+%d)' % (n_before, len(html.encode('utf-8')), len(html.encode('utf-8')) - n_before))
