# -*- coding: utf-8 -*-
"""Phase B-1: index.html 에 E1 완성(3활동 · 3과목 복습/기록) 변경을 적용한다.

한 번만 실행하는 빌드 보조 스크립트. 각 치환은 정확히 1번 일치해야 한다.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz-tools')
APP = os.path.join(ROOT, 'mini-apps', 'clay-word-quiz')
HTML = os.path.join(APP, 'index.html')
BLOCK = os.path.join(TOOLS, 'b1_english_block.js')

CSS_B1 = r'''
/* ==========================================================================
   Phase B-1 — E1 완성 (30단어 · 음소 8 · 문장 5 · 3과목 복습/기록)
   ========================================================================== */

/* ---------- 영어 홈: 활동 3가지 ---------- */
.en-mode-grid{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 9px; margin-bottom: 16px; }
.en-mode{
  display: flex; align-items: center; gap: 11px; width: 100%;
  min-height: 66px; padding: 11px 12px; border: none; border-radius: 24px;
  background: var(--card); color: var(--ink); font-family: inherit; text-align: left;
  box-shadow: 0 4px 0 var(--edge), 0 8px 12px var(--shadow), inset 0 2px 0 var(--hi);
}
.en-mode:active{ transform: translateY(2px); box-shadow: 0 2px 0 var(--edge); }
.en-mode-glyph{
  flex: none; width: 46px; height: 46px; display: grid; place-items: center;
  border-radius: 15px; background: var(--card-2); color: #FFFFFF;
  font-family: var(--font-display); font-size: 16px; line-height: 1;
  box-shadow: 0 3px 0 var(--edge), inset 0 -3px 0 rgba(0,0,0,.14);
}
.en-mode-glyph.g-gpc{ background: #C7442F; }
.en-mode-glyph.g-word{ background: #2F6DB5; }
.en-mode-glyph.g-sent{ background: #237A55; }
.en-mode-body{ flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.en-mode-body b{ font-family: var(--font-display); font-weight: 400; font-size: 19px; line-height: 1.2; }
.en-mode-body span{ font-size: 11.5px; font-weight: 700; color: var(--ink-soft); line-height: 1.35; }
.en-mode-go{ flex: none; font-weight: 900; font-size: 18px; color: var(--ink-soft); }
@media (min-width: 720px){ .en-mode-grid{ grid-template-columns: repeat(3, minmax(0, 1fr)); } }

/* ---------- 오디오 점검 도구 (접힘) ---------- */
.en-spike-toggle-wrap{ margin-bottom: 8px; }
.en-spike-toggle{
  width: 100%; min-height: 44px; padding: 8px 14px; border: none; border-radius: 18px;
  display: flex; align-items: center; justify-content: space-between;
  background: var(--card); color: var(--ink); font-family: inherit; font-weight: 800; font-size: 13px;
  box-shadow: 0 3px 0 var(--edge);
}
.en-spike-toggle span{ font-size: 11.5px; color: var(--ink-soft); }
.en-spike-toggle:active{ transform: translateY(2px); box-shadow: 0 1px 0 var(--edge); }
.en-spike[hidden]{ display: none; }

/* ---------- 풀이 화면: 느리게 0.75x · 음소 글자 · 문장 ---------- */
.en-stage-btns{ display: flex; flex-direction: column; align-items: center; gap: 8px; }
.en-slow{
  min-height: 40px; padding: 6px 14px; border: none; border-radius: 999px;
  background: var(--card-2); color: var(--ink-soft); font-family: inherit; font-weight: 800; font-size: 12px;
  box-shadow: 0 2px 0 var(--edge);
}
.en-slow:active{ transform: translateY(2px); box-shadow: 0 1px 0 var(--edge); }
.en-gpc-choice{ min-height: 84px; }
.en-gpc-letter{ font-size: clamp(40px, 12vw, 52px); }
.en-sent-text{
  margin: 0 0 4px; font-family: var(--font-display); font-weight: 400;
  font-size: clamp(23px, 7vw, 32px); line-height: 1.4; text-align: center; color: var(--ink);
  word-break: keep-all; overflow-wrap: anywhere;
}
.en-sent-text .blank{ min-width: 2.3em; padding: 0 8px 1px; border-radius: 10px; vertical-align: baseline; }
.en-sent-fb{
  margin: 8px 0 6px; font-family: var(--font-display); font-weight: 400;
  font-size: clamp(21px, 6.4vw, 28px); line-height: 1.4; color: var(--ink); word-break: keep-all;
}
.en-cue-row{ display: flex; align-items: baseline; flex-wrap: wrap; gap: 8px; margin: 2px 0 4px; }
.en-cue-word{ font-family: var(--font-display); font-size: 24px; }
.en-fb-actions .en-slow{ min-height: 46px; padding: 8px 14px; font-size: 13px; }

/* ---------- 영어 복습 묶음 ---------- */
.en-srs-group .srs-card{ margin-bottom: 2px; }
.en-count{ background: #E1E6FB; color: #33427F; }
.en-srs-card .en-srs-title{ font-family: var(--font-display); font-weight: 400; font-size: 20px; line-height: 1.2; color: var(--ink); }
.en-srs-card .srs-rule{ font-size: 12.5px; font-weight: 800; color: var(--ink-soft); }
.en-ctx-tile{ font-family: var(--font-display); font-size: 22px; color: #33427F; }
@media (prefers-color-scheme: dark){ .en-ctx-tile{ color: #C9D4FF; } }

/* ---------- 영어 기록(부모 요약) ---------- */
.en-records-block{ margin-top: 18px; padding-top: 16px; border-top: 3px dashed var(--edge); }
.en-parent-card{ margin-bottom: 4px; }
.en-ring{ background: conic-gradient(#6C7FC0 var(--pct, 0%), var(--track) 0); }
.en-weak-box{ padding: 12px 13px; border-radius: 20px; background: var(--card-2); }
.en-weak-box h3{ margin: 0 0 6px; font-family: var(--font-display); font-weight: 400; font-size: 17px; }
.en-weak-name{ font-weight: 800; font-size: 14px; }
.en-weak-desc{ font-size: 12px; font-weight: 700; color: var(--ink-soft); line-height: 1.45; }
.en-rec-line{ margin: 8px 0 0; font-size: 12.5px; font-weight: 800; color: var(--ink-soft); line-height: 1.45; }
.en-hist-row .chip{ flex: none; }
'''

# ---------------------------------------------------------------------------
html = open(HTML, encoding='utf-8').read()
block = open(BLOCK, encoding='utf-8').read().rstrip('\n')

n_before = len(html)

# 1) CSS
assert html.count('\n</style>') == 1
html = html.replace('\n</style>', '\n' + CSS_B1 + '\n</style>')

# 2) HTML: en-home 에 활동 모드 자리 추가
old = '''        <div id="en-head"></div>
        <div id="en-roadmap"></div>
        <div id="en-spike"></div>'''
new = '''        <div id="en-head"></div>
        <div id="en-modes"></div>
        <div id="en-roadmap"></div>
        <div id="en-spike"></div>'''
assert html.count(old) == 1
html = html.replace(old, new)

# 3) HTML: en-play 칩 초기 문구
old = '<span class="chip en-chip-b0" id="en-play-chip">E1 샘플</span>'
new = '<span class="chip en-chip-b0" id="en-play-chip">E1</span>'
assert html.count(old) == 1
html = html.replace(old, new)

# 4) HTML: en-imgdata-e1.js 로드 (en-audio-e1.js 뒤)
old = '<script src="en-audio-e1.js"></script>\n<script>\n(function(){'
new = '<script src="en-audio-e1.js"></script>\n<script src="en-imgdata-e1.js"></script>\n<script>\n(function(){'
assert html.count(old) == 1
html = html.replace(old, new)

# 5) JS: EN_IMG 전역
old = "  var EN = window.CWEN_AUDIO || null;      // 영어 E1 파일럿 데이터 (en-audio-e1.js)"
new = "  var EN = window.CWEN_AUDIO || null;      // 영어 E1 완성 데이터 (en-audio-e1.js)\n  var EN_IMG = window.CWQ_EN_IMG || {};    // 영어 E1 신규 클레이 그림 15장 (en-imgdata-e1.js)"
assert html.count(old) == 1
html = html.replace(old, new)

# 6) JS: 영어 블록 전체 교체 (B-0 블록 → B-1 블록)
start_marker = '  /* ======================================================================\n     Phase B-0 — 영어 파닉스 오디오 스파이크 + E1 단모음 CVC 샘플 파일럿'
end_marker = '  /* ============ 시작 ============ */'
i0 = html.index(start_marker)
i1 = html.index(end_marker, i0)
html = html[:i0] + block + '\n\n' + html[i1:]

# 7) listHistory: sub:'en' 항목 읽기
old = '''        var mode = (v.mode === 'review' || v.mode === 'cat') ? v.mode : 'level';
        arr.push({
          key: k,
          t: +v.t || 0,
          sub: 'ko','''
new = '''        if (v.sub === 'en'){
          var em = (v.mode === 'en-gpc' || v.mode === 'en-sent' || v.mode === 'en-review') ? v.mode : 'en-word';
          arr.push({
            key: k,
            t: +v.t || 0,
            sub: 'en',
            mode: em,
            stage: v.stage || 'E1',
            unit: null,
            level: null,
            cat: null,
            score: Math.max(0, +v.score || 0),
            total: Math.max(0, +v.total || 0)
          });
          continue;
        }
        var mode = (v.mode === 'review' || v.mode === 'cat') ? v.mode : 'level';
        arr.push({
          key: k,
          t: +v.t || 0,
          sub: 'ko','''
assert html.count(old) == 1
html = html.replace(old, new)

# 8) updateReviewBadge: 국어+수학+영어
old = "    var n = dueItems().length + (MA ? maDueItems().length : 0);"
new = "    var n = dueItems().length + (MA ? maDueItems().length : 0) + (EN ? enDueItems().length : 0);"
assert html.count(old) == 1
html = html.replace(old, new)

# 9) renderReview: 영어 묶음 연결
old = '''    var maCards = MA ? readMaCards() : {};
    var maDue = MA ? maDueItems(maCards, now) : [];
    var maTotal = Object.keys(maCards).length;
    updateReviewBadge();

    if (!ids.length && !maTotal){'''
new = '''    var maCards = MA ? readMaCards() : {};
    var maDue = MA ? maDueItems(maCards, now) : [];
    var maTotal = Object.keys(maCards).length;
    var enCards = EN ? readEnCards() : {};
    var enDue = EN ? enDueItems(enCards, now) : [];
    var enTotal = Object.keys(enCards).length;
    updateReviewBadge();

    if (!ids.length && !maTotal && !enTotal){'''
assert html.count(old) == 1
html = html.replace(old, new)

old = "'<div class=\"page-head\"><h2 class=\"page-title\">복습</h2><span class=\"count-pill\">' + ids.length + '개 낱말' + (maTotal ? ' · 수학 ' + maTotal + '개 스킬' : '') + '</span></div>' +"
new = "'<div class=\"page-head\"><h2 class=\"page-title\">복습</h2><span class=\"count-pill\">' + ids.length + '개 낱말' + (maTotal ? ' · 수학 ' + maTotal + '개 스킬' : '') + (enTotal ? ' · 영어 ' + enTotal + '개 카드' : '') + '</span></div>' +"
assert html.count(old) == 1
html = html.replace(old, new)

old = '''      (MA ? maReviewHtml(maCards, maDue, now) : '');

    $('btn-review-all').onclick = startReview;
    var mbs = box.querySelectorAll('[data-master]');
    for (var m = 0; m < mbs.length; m++){
      mbs[m].onclick = function(){ masterWord(this.getAttribute('data-master')); };
    }
    if (MA) bindMaReview(box);
  }'''
new = '''      (MA ? maReviewHtml(maCards, maDue, now) : '') +
      (EN ? enReviewHtml(enCards, enDue, now) : '');

    $('btn-review-all').onclick = startReview;
    var mbs = box.querySelectorAll('[data-master]');
    for (var m = 0; m < mbs.length; m++){
      mbs[m].onclick = function(){ masterWord(this.getAttribute('data-master')); };
    }
    if (MA) bindMaReview(box);
    if (EN) bindEnReview(box);
  }'''
assert html.count(old) == 1
html = html.replace(old, new)

# 10) renderHub: 영어 카드 · 복습 안내 줄
old = '''    var koCards = readCards();
    var koDue = dueItems(koCards).length;
    var maCards = readMaCards();
    var maDue = maDueItems(maCards).length;'''
new = '''    var koCards = readCards();
    var koDue = dueItems(koCards).length;
    var maCards = readMaCards();
    var maDue = maDueItems(maCards).length;
    var enCardsH = EN ? readEnCards() : {};
    var enDueH = EN ? enDueItems(enCardsH).length : 0;'''
assert html.count(old) == 1
html = html.replace(old, new)

old = '''            '<span class="subject-desc">파일럿 · E1 샘플 — 단모음 CVC 최소대립쌍 듣기</span>' +
            '<span class="en-row">' + enHtml + '</span>' +
            '<span class="subject-meta">단어 ' + enWordsN + '개 · 쌍 ' + EN.pairs.length + '개 · 스프라이트 1개' + (enStatsV && enStatsV.answered ? (' · ' + enStatsV.rounds + '판 ' + Math.round(enStatsV.correct / enStatsV.answered * 100) + '%') : ' · 샘플 확인 후 전체 600단어 예정') + '</span>' +'''
new = '''            '<span class="subject-desc">E1 완성 · 30단어 — 소리·글자 · 단어 · 짧은 문장</span>' +
            '<span class="en-row">' + enHtml + '</span>' +
            '<span class="subject-meta">단어 ' + enWordsN + '개 · 쌍 ' + EN.pairs.length + '개 · 음소 ' + (EN.phonemes ? EN.phonemes.length : 0) + '개 · 문장 ' + (EN.sentences ? EN.sentences.length : 0) + '개' + (enStatsV && enStatsV.answered ? (' · ' + enStatsV.rounds + '판 ' + Math.round(enStatsV.correct / enStatsV.answered * 100) + '%') : ' · 아직 시작 전') + (enDueH > 0 ? (' · 복습 ' + enDueH + '개') : '') + '</span>' +'''
assert html.count(old) == 1
html = html.replace(old, new)

old = "'<p class=\"hub-due-line\">' + ((koDue + maDue) > 0 ? ('복습할 문제가 ' + (koDue + maDue) + '개 있어요 (국어 ' + koDue + ' · 수학 ' + maDue + ')') : '오늘 복습할 문제는 다 끝났어요. 좋아요!') + '</p>' +"
new = "'<p class=\"hub-due-line\">' + ((koDue + maDue + enDueH) > 0 ? ('복습할 문제가 ' + (koDue + maDue + enDueH) + '개 있어요 (국어 ' + koDue + ' · 수학 ' + maDue + ' · 영어 ' + enDueH + ')') : '오늘 복습할 문제는 다 끝났어요. 좋아요!') + '</p>' +"
assert html.count(old) == 1
html = html.replace(old, new)

# 11) renderRecords: koHist 는 국어만, 영어 요약 블록 추가
old = "    for (var hi = 0; hi < hist.length; hi++) if (hist[hi].sub !== 'ma') koHist.push(hist[hi]);"
new = "    for (var hi = 0; hi < hist.length; hi++) if (hist[hi].sub === 'ko') koHist.push(hist[hi]);"
assert html.count(old) == 1
html = html.replace(old, new)

old = '''    var maStats = MA ? getMaStats() : null;
    var maCards = MA ? readMaCards() : {};'''
new = '''    var maStats = MA ? getMaStats() : null;
    var maCards = MA ? readMaCards() : {};
    var enStatsV2 = EN ? enStats() : null;
    var enCardsV2 = EN ? readEnCards() : {};'''
assert html.count(old) == 1
html = html.replace(old, new)

old = "      (MA ? maRecordsHtml(maStats, maCards, hist, now) : '') +\n      '<h3 class=\"section-title\">유형별 정답률 · 마스터"
new = "      (MA ? maRecordsHtml(maStats, maCards, hist, now) : '') +\n      (EN ? enRecordsHtml(enStatsV2, enCardsV2, hist, now) : '') +\n      '<h3 class=\"section-title\">유형별 정답률 · 마스터"
assert html.count(old) == 1
html = html.replace(old, new)

# 12) openSubject 폴백 문구
old = "showToast('영어 파일럿 데이터를 찾지 못했어요. 지금은 국어와 수학을 해 볼까요?');"
new = "showToast('영어 데이터를 찾지 못했어요. 지금은 국어와 수학을 해 볼까요?');"
assert html.count(old) == 1
html = html.replace(old, new)

open(HTML, 'w', encoding='utf-8').write(html)
print('index.html updated: %d -> %d bytes (+%d)' % (n_before, len(html.encode('utf-8')), len(html.encode('utf-8')) - n_before))
