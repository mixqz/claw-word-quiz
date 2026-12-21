# -*- coding: utf-8 -*-
"""Phase C-1: index.html 에 국어 확장(자모 받아쓰기·어휘 관계 300·읽기 40편·배치 진단 12)을 넣는다.

index_before_c1.html 스냅숏(최초 1회)에서 시작해 매번 같은 결과를 만든다(멱등).
"""
import io
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
HTML = os.path.join(APP, 'index.html')
SNAP = os.path.join(TOOLS, 'index_before_c1.html')
BLOCK = os.path.join(TOOLS, 'c1_korean_block.js')
CSS_FILE = os.path.join(TOOLS, 'c1_korean.css')


def rep(html, old, new, n=1):
    c = html.count(old)
    assert c == n, 'expected %d got %d: %r' % (n, c, old[:120])
    return html.replace(old, new)


def transform(html, css, block):
    # ---------- CSS ----------
    html = rep(html, '\n</style>\n</head>', '\n' + css + '\n</style>\n</head>')

    # ---------- HTML: 국어 홈 모드 카드 ----------
    html = rep(html,
               '        <div class="summary-strip" id="summary-strip"></div>\n',
               '        <div class="summary-strip" id="summary-strip"></div>\n'
               '\n'
               '        <h3 class="section-title ko-modes-title">국어 활동 <span class="section-sub">받아쓰기 · 어휘 · 읽기 · 진단</span></h3>\n'
               '        <div class="ko-modes" id="ko-modes"></div>\n')

    # ---------- HTML: 국어 활동 화면 (풀이 · 결과 · 읽기 목록) ----------
    ko_play = '''    <div id="ko-play" hidden>
      <div class="play-top">
        <button type="button" class="ghost-btn" id="ko-btn-quit">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 6l-6 6 6 6"/></svg>
          그만두기
        </button>
        <div class="play-meta">
          <span class="chip ko-chip" id="ko-play-chip">국어 활동</span>
          <span class="play-count" id="ko-play-count">1 / 8</span>
        </div>
      </div>
      <div class="progress" id="ko-progress" role="progressbar" aria-label="국어 활동 진행률" aria-valuemin="0" aria-valuemax="8" aria-valuenow="0">
        <div class="progress-fill" id="ko-progress-fill"></div>
      </div>
      <div class="quiz-grid">
        <div id="ko-stage"></div>
        <div class="quiz-side">
          <p class="q-prompt" id="ko-prompt">국어 활동</p>
          <div class="choices ko-choices" id="ko-choices"></div>
          <div class="feedback" id="ko-feedback" aria-live="polite"></div>
        </div>
      </div>
    </div>

    <div id="ko-result" hidden></div>

    <div id="ko-readlist" hidden></div>
'''
    html = rep(html,
               '    <div id="en-result" hidden></div>\n  </section>',
               '    <div id="en-result" hidden></div>\n\n' + ko_play + '  </section>')

    # ---------- HTML: 국어 오디오 요소 (지연 로딩) ----------
    html = rep(html,
               '<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto"></audio>\n',
               '<audio id="en-audio" src="en-sprite-e1.mp3" preload="auto"></audio>\n'
               '<audio id="ko-audio" preload="none"></audio>\n')

    # ---------- HTML: 데이터 스크립트 ----------
    html = rep(html,
               '<script src="en-imgdata-e456.js"></script>\n',
               '<script src="en-imgdata-e456.js"></script>\n'
               '<script src="ko-vocab.js"></script>\n'
               '<script src="ko-read.js"></script>\n'
               '<script src="ko-diag.js"></script>\n'
               '<script src="ko-dict-audio.js"></script>\n')

    # ---------- JS: 화면 클래스 ----------
    html = rep(html,
               "    document.body.classList.toggle('is-playing', state.tab === 'today' && (state.screen === 'play' || state.maScreen === 'play' || state.enScreen === 'play'));\n"
               "    document.body.classList.toggle('en-playing', state.tab === 'today' && state.enScreen === 'play');\n",
               "    document.body.classList.toggle('is-playing', state.tab === 'today' && (state.screen === 'play' || state.maScreen === 'play' || state.enScreen === 'play' || state.koScreen === 'play'));\n"
               "    document.body.classList.toggle('en-playing', state.tab === 'today' && state.enScreen === 'play');\n"
               "    document.body.classList.toggle('ko-playing', state.tab === 'today' && state.koScreen === 'play');\n")

    html = rep(html,
               '    var homeShown = (state.screen === \'home\' && !state.maScreen && !state.enScreen);\n',
               '    var homeShown = (state.screen === \'home\' && !state.maScreen && !state.enScreen && !state.koScreen);\n')
    html = rep(html,
               '    if ($(\'en-result\')) $(\'en-result\').hidden = (state.enScreen !== \'result\');\n',
               '    if ($(\'en-result\')) $(\'en-result\').hidden = (state.enScreen !== \'result\');\n'
               '    if ($(\'ko-play\')) $(\'ko-play\').hidden = (state.koScreen !== \'play\');\n'
               '    if ($(\'ko-result\')) $(\'ko-result\').hidden = (state.koScreen !== \'result\');\n'
               '    if ($(\'ko-readlist\')) $(\'ko-readlist\').hidden = (state.koScreen !== \'readlist\');\n')

    html = rep(html,
               "      if (state.screen === 'home' && !state.maScreen && !state.enScreen) renderToday();\n",
               "      if (state.screen === 'home' && !state.maScreen && !state.enScreen && !state.koScreen) renderToday();\n")

    html = rep(html,
               '    if (name === \'play\') state.maScreen = null;\n',
               '    if (name === \'play\'){ state.maScreen = null; state.koScreen = null; }\n')
    html = rep(html,
               '    state.maScreen = null;\n    hideToast();\n    showTab(\'today\');\n    showQuizScreen(\'play\');\n',
               '    state.maScreen = null;\n    state.koScreen = null;\n    hideToast();\n    showTab(\'today\');\n    showQuizScreen(\'play\');\n')

    # ---------- JS: 국어 홈 모드 카드 렌더 ----------
    html = rep(html,
               '    cg.innerHTML = ch;\n    renderHubPanels();\n    syncScreens();\n',
               '    cg.innerHTML = ch;\n    koRenderModes();\n    renderHubPanels();\n    syncScreens();\n')

    # ---------- JS: 허브 국어 카드 문구 ----------
    html = rep(html,
               '          \'<span class="subject-desc">말랑 낱말 퀴즈 · 1,000낱말</span>\' +\n',
               '          \'<span class="subject-desc">맞춤법 1,000 · 받아쓰기 · 어휘 300 · 읽기 40</span>\' +\n')

    # ---------- JS: 복습 탭에 어휘 SRS 섹션 ----------
    html = rep(html,
               "    var enTotal = Object.keys(enCards).length;\n    updateReviewBadge();\n\n    if (!ids.length && !maTotal && !enTotal){\n",
               "    var enTotal = Object.keys(enCards).length;\n    var koVMap = KO_VOCAB ? koVocabCardMap() : {};\n    var koVTotal = Object.keys(koVMap).length;\n    updateReviewBadge();\n\n    if (!ids.length && !maTotal && !enTotal && !koVTotal){\n")
    html = rep(html,
               "'<div class=\"page-head\"><h2 class=\"page-title\">복습</h2><span class=\"count-pill\">' + ids.length + '개 낱말' + (maTotal ? ' · 수학 ' + maTotal + '개 스킬' : '') + (enTotal ? ' · 영어 ' + enTotal + '개 카드' : '') + '</span></div>' +",
               "'<div class=\"page-head\"><h2 class=\"page-title\">복습</h2><span class=\"count-pill\">' + ids.length + '개 낱말' + (maTotal ? ' · 수학 ' + maTotal + '개 스킬' : '') + (enTotal ? ' · 영어 ' + enTotal + '개 카드' : '') + (koVTotal ? ' · 국어 어휘 ' + koVTotal + '개 카드' : '') + '</span></div>' +")
    html = rep(html,
               "      (EN ? enReviewHtml(enCards, enDue, now) : '');\n",
               "      (EN ? enReviewHtml(enCards, enDue, now) : '') +\n      (KO_VOCAB ? koVocabReviewHtml(now) : '');\n")
    html = rep(html,
               "    if (EN) bindEnReview(box);\n",
               "    if (EN) bindEnReview(box);\n    if (KO_VOCAB) bindKoReview(box);\n")

    # ---------- JS: 기록 — 국어 새 모드(sub:'ko' mode:'ko-*') ----------
    html = rep(html,
               "        var mode = (v.mode === 'review' || v.mode === 'cat') ? v.mode : 'level';\n",
               "        if (v.sub === 'ko' && typeof v.mode === 'string' && v.mode.indexOf('ko-') === 0){\n"
               "          arr.push({\n"
               "            key: k, t: +v.t || 0, sub: 'ko', mode: v.mode, level: null, cat: null,\n"
               "            score: Math.max(0, +v.score || 0), total: Math.max(0, +v.total || 0)\n"
               "          });\n"
               "          continue;\n"
               "        }\n"
               "        var mode = (v.mode === 'review' || v.mode === 'cat') ? v.mode : 'level';\n")
    html = rep(html,
               "        if (it.mode === 'review'){ label = '복습'; chipClass = 'review-chip'; }\n",
               "        if (it.mode === 'ko-dict'){ label = '자모 받아쓰기'; chipClass = 'ko-dict-chip'; }\n"
               "        else if (it.mode === 'ko-vocab'){ label = '어휘 관계'; chipClass = 'ko-vocab-chip2'; }\n"
               "        else if (it.mode === 'ko-read'){ label = '읽기'; chipClass = 'ko-read-chip2'; }\n"
               "        else if (it.mode === 'ko-diag'){ label = '배치 진단'; chipClass = 'ko-diag-chip'; }\n"
               "        else if (it.mode === 'review'){ label = '복습'; chipClass = 'review-chip'; }\n")

    # ---------- JS: init 훅 ----------
    html = rep(html,
               "    if ($('en-btn-quit')) $('en-btn-quit').addEventListener('click', quitEnRound);\n",
               "    if ($('en-btn-quit')) $('en-btn-quit').addEventListener('click', quitEnRound);\n"
               "    koInitBindings();\n")

    # ---------- JS: Phase C-1 블록 ----------
    html = rep(html, '  function init(){\n', block + '\n  function init(){\n')
    return html


def main():
    if not os.path.exists(SNAP):
        shutil.copyfile(HTML, SNAP)
    src = io.open(SNAP, encoding='utf-8').read()
    css = io.open(CSS_FILE, encoding='utf-8').read().rstrip('\n')
    block = io.open(BLOCK, encoding='utf-8').read().rstrip('\n')
    out = transform(src, css, block)
    io.open(HTML, 'w', encoding='utf-8').write(out)
    print('index.html updated: %d -> %d bytes' % (len(src.encode('utf-8')), len(out.encode('utf-8'))))


if __name__ == '__main__':
    main()
