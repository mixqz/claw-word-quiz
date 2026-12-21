# -*- coding: utf-8 -*-
"""b2_english_block.js → b3_english_block.js (Phase B-3: E4·E5·E6 + 하트워드 220)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'b2_english_block.js'), encoding='utf-8').read()

def rep(s, old, new, n=1):
    c = s.count(old)
    assert c == n, 'expected %d got %d for: %r' % (n, c, old[:90])
    return s.replace(old, new)

# ---------------------------------------------------------------------------
# 1) 헤더 주석
# ---------------------------------------------------------------------------
i0 = src.index('  /* ======================================================================')
i1 = src.index('  var ICON_SPEAKER', i0)
HEADER = '''  /* ======================================================================
     Phase B-3 — 영어 파닉스 E0~E6 + Dolch 220 하트워드 (완주)
     - E0 알파벳 26글자 · E1 CVC 30단어 · E2 u·e 60단어 · E3 이중자음 60단어 · E4 매직 E 60단어 · E5 R-조절 55단어 · E6 모음팀·묵음 74단어
     - 하트워드(Dolch 220 사이트워드): Pre-Primer 40 · Primer 52 · Grade 1 41 · Grade 2 46 · Grade 3 41 (모두 오디오 en-sprite-hw.mp3)
     - 오디오: 스테이지별 스프라이트 1개 (en-sprite-e0/e1/e2/e3/e4/e5/e6/hw.mp3)
       오디오 요소 1개 — 단계를 고를 때만 src 를 바꾼다(처음엔 E1만 미리 불러 둔다).
     - 저장: cwen_card_* (en:l:<letter> · en:w:<word> · en:gpc:<key> · en:s:<sid> · en:hw:<word>)
       cwen_stats · cwq_history_<ts> sub:'en' stage:'E0~E6'|'HW'
       기존 국어·수학 키(cwq_*·cwma_*)의 이름·형식·값은 그대로 둔다.
     - 기기 Web Speech(en-US)는 비교용 버튼으로만 (영어 목소리가 있을 때만)
     ====================================================================== */

'''
s = src[:i0] + HEADER + src[i1:]

# ---------------------------------------------------------------------------
# 2) 단계 상수
# ---------------------------------------------------------------------------
s = rep(s, '''  var EN_STAGES = { E0: EN_E0, E1: EN, E2: EN_E2, E3: EN_E3 };
  var EN_STAGE_ORDER = ['E0', 'E1', 'E2', 'E3'];
  var EN_STAGE_CARDS = [
    { id: 'E0', name: '알파벳 소리·음운', sub: 'A–Z 26글자 · 소리 짝짓기 · 첫소리' },
    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 30단어 · 음소 8 · 문장 5' },
    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 60단어 · 음소 18 · 문장 10' },
    { id: 'E3', name: '이중자음·연속자음', sub: '60단어 · 음소 12 · 문장 10' }
  ];
  var EN_LOCKED = [
    { id: 'E4', name: 'Magic E (VCe)', ex: 'cake · kite' },
    { id: 'E5', name: 'R-controlled', ex: 'car · bird' },
    { id: 'E6', name: '모음팀·이중모음·묵음', ex: 'rain · night' }
  ];''', '''  var EN_STAGES = { E0: EN_E0, E1: EN, E2: EN_E2, E3: EN_E3, E4: EN_E4, E5: EN_E5, E6: EN_E6 };
  var EN_STAGE_ORDER = ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6'];
  var EN_GROUP_ORDER = ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'HW'];
  var EN_STAGE_CARDS = [
    { id: 'E0', name: '알파벳 소리·음운', sub: 'A–Z 26글자 · 소리 짝짓기 · 첫소리' },
    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 30단어 · 음소 8 · 문장 5' },
    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 60단어 · 음소 18 · 문장 10' },
    { id: 'E3', name: '이중자음·연속자음', sub: '60단어 · 음소 12 · 문장 10' },
    { id: 'E4', name: '매직 E (무음 e)', sub: 'VCe 60단어 · 짝꿍 20 · 음소 5 · 문장 10' },
    { id: 'E5', name: 'R-조절 모음', sub: 'ar·or·er·ir·ur 55단어 · 음소 6 · 문장 10' },
    { id: 'E6', name: '모음팀·이중모음·묵음', sub: 'ee·ea·ai·oa·oo·igh·kn·wr·mb 74단어 · 음소 15 · 문장 10' }
  ];''')

# ---------------------------------------------------------------------------
# 3) enStageData: HW 포함 · 새 도우미들
# ---------------------------------------------------------------------------
s = rep(s, "  function enStageData(stageId){ return (EN_STAGES && EN_STAGES[stageId]) || null; }",
'''  function enStageData(stageId){
    if (stageId === 'HW') return EN_HW || null;
    return (EN_STAGES && EN_STAGES[stageId]) || null;
  }''')

s = rep(s, '''  function enImgSrc(id){
    if (!id) return null;
    if (EN_IMG[id]) return EN_IMG[id];
    if (CWQ_IMG[id]) return CWQ_IMG[id];
    return null;
  }''', '''  function enImgSrc(id){
    if (!id) return null;
    if (EN_IMG[id]) return EN_IMG[id];
    if (CWQ_IMG[id]) return CWQ_IMG[id];
    return null;
  }
  function enHwInfo(word){
    if (EN_HW && EN_HW.words && EN_HW.words[word]) return EN_HW.words[word];
    return null;
  }
  function enPatternGuide(pkey){
    var st = enCurStage();
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st2 = EN_STAGES[EN_STAGE_ORDER[i]];
      if (st2 && st2.patternGuide && st2.patternGuide[pkey]) return st2.patternGuide[pkey];
    }
    return null;
  }
  // 하트워드: 하트로 표시한 까다로운 글자 강조
  function enHeartHtml(word, heart, big){
    var out = '<span class="en-word hw-word' + (big ? ' is-big' : '') + '">';
    for (var i = 0; i < word.length; i++){
      var ch = word.charAt(i);
      if (heart && heart.indexOf(i) >= 0) out += '<span class="hw-heart">' + esc(ch) + '</span>';
      else out += '<span class="en-plain">' + esc(ch) + '</span>';
    }
    return out + '</span>';
  }
  // E4(매직 E)·E5(R-조절)·E6(모음팀·묵음) 패턴 글자 강조
  function enPatternWordHtml(word, wi, big){
    var out = '<span class="en-word' + (big ? ' is-big' : '') + '">';
    var vi = wi.vowelIdx;
    var pl = wi.patternLen || 1;
    var i = 0;
    while (i < word.length){
      if (i === vi){
        if (wi.pk === 'magic'){
          out += '<span class="en-focus v-magic">' + esc(word.charAt(i)) + '</span>';
          i += 1;
        } else {
          var chunk = word.slice(vi, vi + pl);
          var cls = wi.pk === 'r' ? 'r-focus' : (wi.pk === 'silent' ? 's-focus' : 't-focus');
          var inner = '';
          for (var k = 0; k < chunk.length; k++){
            var sil = (wi.pkey === 'kn' || wi.pkey === 'wr') ? (k === 0) : (wi.pkey === 'mb' ? (k === 1) : false);
            inner += sil ? ('<span class="silent-letter">' + esc(chunk.charAt(k)) + '</span>') : esc(chunk.charAt(k));
          }
          out += '<span class="en-focus ' + cls + '">' + inner + '</span>';
          i = vi + pl;
        }
      } else if (wi.pk === 'magic' && i === wi.eIdx){
        out += '<span class="en-focus silent-e">' + esc(word.charAt(i)) + '</span>';
        i += 1;
      } else {
        out += '<span class="en-plain">' + esc(word.charAt(i)) + '</span>';
        i += 1;
      }
    }
    return out + '</span>';
  }
  // 낱말 카드 표시: 패턴 단어(E4~E6)는 패턴 강조, 그 외는 이전 방식(diff/focus)
  function enWordCard(word, focusKind, diff, focusLen, big){
    var wi = enWordInfo(word) || {};
    if (wi.pkey && wi.pk && (focusKind === 'magic' || focusKind === 'pattern' || focusKind === 'contrast')){
      return enPatternWordHtml(word, wi, big);
    }
    if (focusKind === 'magic' || focusKind === 'pattern'){
      var vi = (wi.vowelIdx !== undefined && wi.vowelIdx >= 0) ? wi.vowelIdx : String(word).search(/[aeiou]/);
      if (vi >= 0) return enWordHtml(word, vi, big, 'vowel', 1);
      return enWordHtml(word, -1, big, '', 0);
    }
    if (diff >= 0) return enWordHtml(word, diff, big, focusKind, focusLen);
    return enWordHtml(word, -1, big, '', 0);
  }''')

s = rep(s, '''  function enSkillLabel(sk){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (st && st.skillLabels && st.skillLabels[sk]) return st.skillLabels[sk];
    }
    return sk;
  }''', '''  function enSkillLabel(sk){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (st && st.skillLabels && st.skillLabels[sk]) return st.skillLabels[sk];
    }
    if (EN_HW && EN_HW.skillLabels && EN_HW.skillLabels[sk]) return EN_HW.skillLabels[sk];
    return sk;
  }''')

# ---------------------------------------------------------------------------
# 4) enStageCounts / enAllCounts
# ---------------------------------------------------------------------------
s = rep(s, '''  function enAllCounts(){
    var out = { total: 0, words: 0, phonemes: 0, sentences: 0, letters: 0, pairs: 0, stages: {} };
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var id = EN_STAGE_ORDER[i];
      var c = enStageCounts(id);
      out.stages[id] = c;
      out.total += c.total; out.words += c.words; out.phonemes += c.phonemes;
      out.sentences += c.sentences; out.letters += c.letters; out.pairs += c.pairs;
    }
    return out;
  }''', '''  function enHwCounts(){
    if (!EN_HW || !EN_HW.words) return { total: 0, words: 0 };
    var n = 0;
    for (var w in EN_HW.words) if (Object.prototype.hasOwnProperty.call(EN_HW.words, w)) n++;
    return { total: n, words: n };
  }
  function enGroupTotal(id){
    if (id === 'HW') return enHwCounts().total;
    var c = enStageCounts(id);
    return c.total;
  }
  function enAllCounts(){
    var out = { total: 0, words: 0, phonemes: 0, sentences: 0, letters: 0, pairs: 0, hw: 0, stages: {} };
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var id = EN_STAGE_ORDER[i];
      var c = enStageCounts(id);
      out.stages[id] = c;
      out.total += c.total; out.words += c.words; out.phonemes += c.phonemes;
      out.sentences += c.sentences; out.letters += c.letters; out.pairs += c.pairs;
    }
    var hc = enHwCounts();
    out.hw = hc.total;
    out.total += hc.total;
    return out;
  }''')

# ---------------------------------------------------------------------------
# 5) enDiagText 문구
# ---------------------------------------------------------------------------
s = rep(s, "    lines.push('전체 4단계: E0 알파벳 ' + all.letters + '글자 · 단어 ' + all.words + '개 · 소리·글자 ' + all.phonemes + '개 · 문장 ' + all.sentences + '개 · 최소대립쌍 ' + all.pairs + '쌍');",
"    lines.push('전체 7단계: E0 알파벳 ' + all.letters + '글자 · 단어 ' + all.words + '개 · 소리·글자 ' + all.phonemes + '개 · 문장 ' + all.sentences + '개 · 최소대립쌍 ' + all.pairs + '쌍');\n    lines.push('하트워드: ' + (EN_HW ? ('Dolch 220 · ' + EN_HW.file + ' · ' + all.hw + '단어') : '없음'));")

# ---------------------------------------------------------------------------
# 6) enParseCardId: en:hw:
# ---------------------------------------------------------------------------
s = rep(s, '''    if (id.indexOf('en:s:') === 0){
      var sid = id.slice(5);
      var sf = enFindSentence(sid);
      if (sf) return { type: 'sent', key: sid, id: id, stage: sf.stage };
      return null;
    }
    return null;
  }''', '''    if (id.indexOf('en:s:') === 0){
      var sid = id.slice(5);
      var sf = enFindSentence(sid);
      if (sf) return { type: 'sent', key: sid, id: id, stage: sf.stage };
      return null;
    }
    if (id.indexOf('en:hw:') === 0){
      var hw = id.slice(6);
      if (enHwInfo(hw)) return { type: 'hw', key: hw, id: id, stage: 'HW' };
      return null;
    }
    return null;
  }''')
s = rep(s, "    if (id.indexOf('en:s:') === 0){\n      var sid = id.slice(5);", "    if (id.indexOf('en:s:') === 0){\n      var sid = id.slice(5);")

# ---------------------------------------------------------------------------
# 7) renderEnHome 전체 교체
# ---------------------------------------------------------------------------
r0 = s.index('  function renderEnHome(){')
r1 = s.index('  /* ---------- 영어 활동: 문제 만들기 ---------- */', r0)
NEW_HOME = r'''  function enHwSectionHtml(enCards){
    if (!EN_HW) return '';
    var mastered = 0, due = 0;
    var total = EN_HW.order ? EN_HW.order.length : 0;
    var perLevel = {};
    for (var lv = 0; lv < EN_HW.levels.length; lv++) perLevel[EN_HW.levels[lv].id] = { m: 0, t: 0 };
    for (var id in enCards){
      if (!Object.prototype.hasOwnProperty.call(enCards, id)) continue;
      if (id.indexOf('en:hw:') !== 0) continue;
      var ci = enParseCardId(id);
      if (!ci || ci.type !== 'hw') continue;
      var inf = enHwInfo(ci.key);
      if (!inf) continue;
      if (enCards[id].box === 5) mastered++;
      if (enCards[id].due <= Date.now()) due++;
    }
    for (var w in EN_HW.words){
      if (!Object.prototype.hasOwnProperty.call(EN_HW.words, w)) continue;
      var wi = EN_HW.words[w];
      if (!perLevel[wi.level]) perLevel[wi.level] = { m: 0, t: 0 };
      perLevel[wi.level].t++;
      var c = enCards['en:hw:' + w];
      if (c && c.box === 5) perLevel[wi.level].m++;
    }
    var h = '<h3 class="section-title">하트워드 <span class="section-sub">Dolch 220 사이트워드 · 자주 나오는 낱말을 통째로 익혀요</span></h3>' +
      '<div class="en-hw-wrap clay" id="en-hw-card">' +
        '<div class="en-hw-head"><b>하트워드 220</b><span class="en-hw-badge">♥ = 까다로운 글자</span></div>' +
        '<p class="en-hw-meta">마스터 ' + mastered + ' / ' + total + ' · 오늘 복습 ' + due + '개 · 오디오 ' + total + '단어</p>' +
        '<div class="en-mode-grid">' +
          '<button type="button" class="en-mode clay" id="en-start-hw">' +
            '<span class="en-mode-glyph g-hw" aria-hidden="true">♥</span>' +
            '<span class="en-mode-body"><b>하트워드 듣고 고르기</b><span>' + total + '단어 전체 섞기 · ' + (EN_HW.roundSize || 10) + '문제</span></span>' +
            '<span class="en-mode-go" aria-hidden="true">→</span>' +
          '</button>' +
        '</div>' +
        '<div class="en-hw-levels">';
    for (var li = 0; li < EN_HW.levels.length; li++){
      var L = EN_HW.levels[li];
      var pl = perLevel[L.id] || { m: 0, t: 0 };
      h += '<button type="button" class="en-hw-level clay" data-hw-level="' + L.id + '">' +
        '<b>' + esc(L.name) + '</b><span>' + esc(L.ko) + ' · ' + pl.t + '단어 · 마스터 ' + pl.m + '/' + pl.t + '</span>' +
        '<span class="en-hw-level-go" aria-hidden="true">→</span></button>';
    }
    h += '</div>' +
      '<details class="en-hw-list-wrap" id="en-hw-list-wrap">' +
        '<summary>220단어 전체 목록 보기 <span>(낱말을 누르면 소리가 나요)</span></summary>';
    for (var lj = 0; lj < EN_HW.levels.length; lj++){
      var L2 = EN_HW.levels[lj];
      h += '<h4 class="en-hw-list-head">' + esc(L2.name) + ' <span>' + esc(L2.ko) + ' · ' + L2.count + '단어</span></h4><div class="en-hw-list">';
      for (var oi = 0; oi < EN_HW.order.length; oi++){
        var w2 = EN_HW.order[oi];
        var wf = EN_HW.words[w2];
        if (wf.level !== L2.id) continue;
        h += '<button type="button" class="en-hw-item" data-hw-word="' + esc(w2) + '" aria-label="' + esc(w2) + ' 소리 듣기">' +
          enHeartHtml(w2, wf.heart, false) + '<span class="en-hw-tip">' + esc(wf.tip) + '</span></button>';
      }
      h += '</div>';
    }
    h += '</details></div>';
    return h;
  }


  function renderEnHome(){
    if (!EN || !$('en-head')) return;
    var st = enStats();
    var acc = st.answered ? Math.round(st.correct / st.answered * 100) : 0;
    var counts = enAllCounts();
    var curStage = enCurStageId();
    var cur = enStageData(curStage);
    var enCards = readEnCards();
    var mastered = 0;
    for (var k in enCards) if (Object.prototype.hasOwnProperty.call(enCards, k) && enCards[k].box === 5) mastered++;
    var dueN = enDueItems(enCards).length;
    var pct = counts.total ? Math.round(mastered / counts.total * 100) : 0;
    var slowLabel = enSlow ? ('느리게 (' + (cur ? cur.slowRate : 0.75) + 'x)') : '보통 (1.0x)';
    var w4 = counts.stages.E4 ? counts.stages.E4.words : 0;
    var w5 = counts.stages.E5 ? counts.stages.E5.words : 0;
    var w6 = counts.stages.E6 ? counts.stages.E6.words : 0;

    $('en-head').innerHTML =
      '<div class="en-head-card clay">' +
        '<div class="en-head-top">' +
          '<div><h2 class="en-head-title">영어 파닉스 <span class="chip en-pilot-chip">E0~E6 + 하트워드 · ' + counts.words + '단어</span></h2>' +
          '<p class="en-head-sub">E0 알파벳 ' + counts.letters + ' · E1 30 · E2 60 · E3 60 · E4 ' + w4 + ' · E5 ' + w5 + ' · E6 ' + w6 + '단어 · 하트워드 ' + counts.hw + ' · 소리·글자 ' + counts.phonemes + ' · 최소대립쌍 ' + counts.pairs + '쌍 · 문장 ' + counts.sentences + '</p></div>' +
        '</div>' +
        '<p class="en-head-meta">' + (st.answered ? ('지금까지 ' + st.rounds + '판 · ' + st.answered + '문제 · 정답률 ' + acc + '% · 영어 마스터 ' + mastered + '/' + counts.total + ' (' + pct + '%)') : ('영어 카드 ' + counts.total + '개(파닉스 ' + (counts.total - counts.hw) + ' · 하트워드 ' + counts.hw + ') · 아직 시작 전이에요')) + (dueN ? (' · 복습 ' + dueN + '개 대기') : '') + '</p>' +
      '</div>';

    if ($('en-stages')){
      var sh = '<h3 class="section-title">단계 고르기 <span class="section-sub">E0~E6 7단계 열림 · 누르면 활동이 바뀌어요</span></h3><div class="en-stage-grid">';
      for (var si = 0; si < EN_STAGE_CARDS.length; si++){
        var sc = EN_STAGE_CARDS[si];
        if (!EN_STAGES[sc.id]) continue;
        var cc = counts.stages[sc.id];
        var isSel = (sc.id === curStage);
        var scTotal = cc.total, scMastered = 0;
        for (var ck in enCards){
          if (!Object.prototype.hasOwnProperty.call(enCards, ck)) continue;
          if (enCards[ck].box !== 5) continue;
          var ci = enParseCardId(ck);
          if (ci && ci.stage === sc.id) scMastered++;
        }
        sh += '<button type="button" class="en-stage-card clay' + (isSel ? ' is-sel' : '') + '" data-en-stage="' + sc.id + '" aria-pressed="' + (isSel ? 'true' : 'false') + '">' +
          '<span class="en-stage-id">' + sc.id + '</span>' +
          '<span class="en-stage-body"><b>' + esc(sc.name) + '</b><span>' + esc(sc.sub) + '</span>' +
          '<span class="en-stage-prog">' + (scTotal ? ('마스터 ' + scMastered + '/' + scTotal) : '') + '</span></span>' +
          '<span class="en-stage-tag">' + (isSel ? '선택됨' : '고르기') + '</span>' +
        '</button>';
      }
      sh += '</div>';
      $('en-stages').innerHTML = sh;
      var stBtns = $('en-stages').querySelectorAll('[data-en-stage]');
      for (var sb = 0; sb < stBtns.length; sb++){
        stBtns[sb].onclick = function(){ enSelectStage(this.getAttribute('data-en-stage')); };
      }
    }

    if ($('en-modes')){
      if (curStage === 'E0'){
        $('en-modes').innerHTML =
          '<h3 class="section-title">E0 활동 고르기 <span class="section-sub">한 판 10문제 이하 · 3~5분</span></h3>' +
          '<div class="en-mode-grid">' +
            '<button type="button" class="en-mode clay" id="en-start-gpc">' +
              '<span class="en-mode-glyph g-gpc" aria-hidden="true">Aa</span>' +
              '<span class="en-mode-body"><b>알파벳 소리 짝짓기</b><span>26글자 · 첫소리를 듣고 글자 고르기</span></span>' +
              '<span class="en-mode-go" aria-hidden="true">→</span>' +
            '</button>' +
            '<button type="button" class="en-mode clay" id="en-start-first">' +
              '<span class="en-mode-glyph g-word" aria-hidden="true">A?</span>' +
              '<span class="en-mode-body"><b>첫소리 찾기</b><span>26글자 · 글자 소리에 맞는 낱말 고르기</span></span>' +
              '<span class="en-mode-go" aria-hidden="true">→</span>' +
            '</button>' +
          '</div>';
      } else {
        var cs = counts.stages[curStage];
        var nPh = cur.phonemes ? cur.phonemes.length : 0;
        $('en-modes').innerHTML =
          '<h3 class="section-title">' + curStage + ' 활동 고르기 <span class="section-sub">한 판 ' + (cur.roundSize || 10) + '문제 이하 · 3~5분</span></h3>' +
          '<div class="en-mode-grid">' +
            '<button type="button" class="en-mode clay" id="en-start-gpc">' +
              '<span class="en-mode-glyph g-gpc" aria-hidden="true">/a/</span>' +
              '<span class="en-mode-body"><b>소리·글자</b><span>음소 ' + nPh + ' · 소리를 듣고 글자 고르기</span></span>' +
              '<span class="en-mode-go" aria-hidden="true">→</span>' +
            '</button>' +
            '<button type="button" class="en-mode clay" id="en-start">' +
              '<span class="en-mode-glyph g-word" aria-hidden="true">' + esc((cur.words ? Object.keys(cur.words)[0] : 'cat')) + '</span>' +
              '<span class="en-mode-body"><b>단어 듣기</b><span>' + cs.words + '단어 · 최소대립쌍 ' + cs.pairs + '쌍 (' + (cur.roundSize || 10) + '문제)</span></span>' +
              '<span class="en-mode-go" aria-hidden="true">→</span>' +
            '</button>' +
            '<button type="button" class="en-mode clay" id="en-start-sent">' +
              '<span class="en-mode-glyph g-sent" aria-hidden="true">Aa</span>' +
              '<span class="en-mode-body"><b>짧은 문장</b><span>' + cs.sentences + '문장 읽기·듣기 · 빈칸 낱말 고르기</span></span>' +
              '<span class="en-mode-go" aria-hidden="true">→</span>' +
            '</button>' +
          '</div>';
      }
    }

    if ($('en-hw')) $('en-hw').innerHTML = enHwSectionHtml(enCards);

    if ($('en-roadmap')){
      $('en-roadmap').innerHTML =
        '<h3 class="section-title">영어 커리큘럼 <span class="section-sub">파닉스 7단계 + 하트워드 220 — 모두 열렸어요</span></h3>' +
        '<div class="en-road-grid">' +
          '<div class="en-road-card is-done" id="en-road-done">' +
            '<span class="en-road-id">★</span>' +
            '<span class="en-road-body"><b>파닉스 사다리 완성!</b><span>E0 알파벳 → E1~E3 CVC·이중자음 → E4 매직 E → E5 R-조절 → E6 모음팀·묵음 + 하트워드 220</span></span>' +
            '<span class="en-road-tag">7단계 + 하트워드</span>' +
          '</div>' +
        '</div>';
    }

    var ttsBtn = enHasEnVoice() ? '<button type="button" class="en-spike-btn" id="en-test-tts">Web Speech 비교 (en-US · 비교용)</button>' : '';
    $('en-spike').innerHTML =
      '<div class="en-spike-toggle-wrap">' +
        '<button type="button" class="en-spike-toggle clay" id="en-spike-toggle" aria-expanded="' + (enSpikeOpen ? 'true' : 'false') + '">오디오 점검 도구 <span>' + (enSpikeOpen ? '접기 ▴' : '펼치기 ▾') + '</span></button>' +
      '</div>' +
      '<div class="en-spike clay" id="en-spike-panel"' + (enSpikeOpen ? '' : ' hidden') + '>' +
        '<h3 class="en-spike-title">오디오 점검 도구 <span>스파이크 테스트 · 10초면 돼요</span></h3>' +
        '<div class="en-spike-grid">' +
          '<button type="button" class="en-spike-btn" id="en-test-cat">개별 단어 테스트 (cat)</button>' +
          '<button type="button" class="en-spike-btn" id="en-test-jump">스프라이트 연속 점프 (cat→cot→pin→pen)</button>' +
          '<button type="button" class="en-spike-btn" id="en-test-rate">속도: ' + slowLabel + '</button>' +
          '<button type="button" class="en-spike-btn" id="en-test-diag">음성 지원 여부 진단 (Audio/MP3/WebSpeech)</button>' +
          ttsBtn +
        '</div>' +
        '<p class="en-spike-msg" id="en-spike-msg" aria-live="polite">' + esc(enSpikeMsg || '버튼을 누르면 스프라이트의 그 부분만 재생돼요.') + '</p>' +
        '<div class="en-diag-out" id="en-diag-out">' + esc(enDiagMsg || '진단 버튼을 누르면 Audio · MP3 · Web Speech 상태를 보여 줘요.') + '</div>' +
      '</div>';

    if ($('en-start')) $('en-start').onclick = function(){ startEnWordRound(curStage); };
    if ($('en-start-gpc')) $('en-start-gpc').onclick = function(){ if (curStage === 'E0') startEnE0GpcRound(); else startEnGpcRound(curStage); };
    if ($('en-start-first')) $('en-start-first').onclick = startEnE0FirstRound;
    if ($('en-start-sent')) $('en-start-sent').onclick = function(){ startEnSentRound(curStage); };
    if ($('en-start-hw')) $('en-start-hw').onclick = function(){ startEnHwRound(null); };
    var hwLv = $('en-hw') ? $('en-hw').querySelectorAll('[data-hw-level]') : [];
    for (var hl = 0; hl < hwLv.length; hl++){
      hwLv[hl].onclick = function(){ startEnHwRound(this.getAttribute('data-hw-level')); };
    }
    var hwItems = $('en-hw') ? $('en-hw').querySelectorAll('[data-hw-word]') : [];
    for (var hi = 0; hi < hwItems.length; hi++){
      hwItems[hi].onclick = function(){ enPlayWord(this.getAttribute('data-hw-word'), { slow: enSlow }, 'HW'); };
    }
    if ($('en-spike-toggle')) $('en-spike-toggle').onclick = function(){
      enSpikeOpen = !enSpikeOpen;
      renderEnHome();
    };
    if ($('en-test-cat')) $('en-test-cat').onclick = function(){
      var okp = enPlayWord('cat', { slow: enSlow }, 'E1');
      var c = enStageClip('cat', 'E1');
      enSetSpike(okp ? ('재생: cat (' + c.start.toFixed(2) + '–' + c.end.toFixed(2) + 's' + (enSlow ? ', ' + EN.slowRate + 'x' : '') + ')') : '재생을 시작하지 못했어요. 레슨 화면의 다시 듣기를 눌러 보세요.');
    };
    if ($('en-test-jump')) $('en-test-jump').onclick = function(){
      enPlayJump(['cat', 'cot', 'pin', 'pen'], { slow: enSlow });
      enSetSpike('연속 점프: cat → cot → pin → pen' + (enSlow ? (' (' + EN.slowRate + 'x)') : ''));
    };
    if ($('en-test-rate')) $('en-test-rate').onclick = function(){
      enSlow = !enSlow;
      enStopAll();
      renderEnHome();
      enSetSpike('속도를 바꿨어요: ' + (enSlow ? ('느리게 ' + EN.slowRate + 'x') : '보통 1.0x'));
    };
    if ($('en-test-diag')) $('en-test-diag').onclick = function(){
      enDiagMsg = enDiagText();
      var out = $('en-diag-out');
      if (out) out.textContent = enDiagMsg;
    };
    if ($('en-test-tts')) $('en-test-tts').onclick = function(){
      enSpeakTTS('cat');
      enSetSpike('기기 음성(en-US)으로 cat 을 읽었어요 — 스프라이트와 비교해 보세요');
    };
  }

'''
s = s[:r0] + NEW_HOME + s[r1:]

# ---------------------------------------------------------------------------
# 8) startEnGpcRound: 새 필드
# ---------------------------------------------------------------------------
s = rep(s, "      qs.push({ type: 'gpc', stage: stageId, letter: ph.letter, answer: ph.letter, ipa: ph.ipa, hint: ph.hint, desc: ph.desc, cue: ph.cue, cueKo: ph.cueKo, cuePos: ph.cuePos || 'start', choices: choices, skill: ph.skill, skillLabel: ph.label });",
"      qs.push({ type: 'gpc', stage: stageId, letter: ph.letter, answer: ph.letter, ipa: ph.ipa, hint: ph.hint, desc: ph.desc, cue: ph.cue, cueKo: ph.cueKo, cuePos: ph.cuePos || 'start', cueStart: ph.cueStart, cueLen: ph.cueLen, pkey: ph.pkey, choices: choices, skill: ph.skill, skillLabel: ph.label });")

# ---------------------------------------------------------------------------
# 9) startEnHwRound + enMakeHwQuestion (startEnSentRound 뒤에 삽입)
# ---------------------------------------------------------------------------
anchor = "  function startEnMistakes(res){"
NEW_HW_FN = r'''  // 하트워드(Dolch 220) — 소리를 듣고 맞는 철자 고르기 (같은 단계·비슷한 길이 3개 오답)
  function enMakeHwQuestion(word, info){
    var pool = [];
    if (EN_HW && EN_HW.order){
      for (var i = 0; i < EN_HW.order.length; i++){
        var w = EN_HW.order[i];
        if (w === word) continue;
        var inf = EN_HW.words[w];
        if (!inf) continue;
        pool.push({ w: w, score: (inf.level === info.level ? 0 : 4) + Math.abs(w.length - word.length) });
      }
    }
    pool.sort(function(a, b){ return a.score - b.score; });
    var near = pool.slice(0, Math.max(8, Math.min(pool.length, 14)));
    shuffle(near);
    var choices = [word];
    for (var k = 0; k < near.length && choices.length < 4; k++) choices.push(near[k].w);
    shuffle(choices);
    return { type: 'hw', stage: 'HW', target: word, answer: word, choices: choices,
             heart: info.heart || [], tip: info.tip || '', level: info.level, levelName: info.levelName,
             skill: info.skill, skillLabel: info.levelName + ' 하트워드' };
  }

  function startEnHwRound(levelId){
    if (!EN_HW || !EN_HW.order) return;
    var pool = [];
    for (var i = 0; i < EN_HW.order.length; i++){
      var w = EN_HW.order[i];
      var inf = EN_HW.words[w];
      if (!levelId || inf.level === levelId) pool.push(w);
    }
    if (!pool.length) return;
    shuffle(pool);
    var n = Math.min(EN_HW.roundSize || 10, pool.length);
    var qs = [];
    for (var j = 0; j < n; j++) qs.push(enMakeHwQuestion(pool[j], EN_HW.words[pool[j]]));
    var chip = levelId ? (EN_HW.words[pool[0]].levelName + ' 하트워드') : '하트워드 220';
    launchEnRound(qs, { mode: 'hw', stage: 'HW', hwLevel: levelId || null, chip: chip, prompt: '소리를 듣고, 맞는 낱말을 골라 봐!' });
  }

'''
s = rep(s, anchor, NEW_HW_FN + anchor)

# ---------------------------------------------------------------------------
# 10) launchEnRound: hwLevel 저장
# ---------------------------------------------------------------------------
s = rep(s, "    state.enRound = { mode: cfg.mode || 'word', chip: cfg.chip || 'E1', stage: cfg.stage || 'E1', qs: qs, i: 0, score: 0, mistakes: [], results: [], locked: false, done: false };",
"    state.enRound = { mode: cfg.mode || 'word', chip: cfg.chip || 'E1', stage: cfg.stage || 'E1', hwLevel: cfg.hwLevel || null, qs: qs, i: 0, score: 0, mistakes: [], results: [], locked: false, done: false };")

# ---------------------------------------------------------------------------
# 11) enQuestionFromCard: gpc 필드 + hw
# ---------------------------------------------------------------------------
s = rep(s, "      return { type: 'gpc', stage: f.stage, letter: f.ph.letter, answer: f.ph.letter, ipa: f.ph.ipa, hint: f.ph.hint, desc: f.ph.desc, cue: f.ph.cue, cueKo: f.ph.cueKo, cuePos: f.ph.cuePos || 'start', choices: ch, skill: f.ph.skill, skillLabel: f.ph.label };",
"      return { type: 'gpc', stage: f.stage, letter: f.ph.letter, answer: f.ph.letter, ipa: f.ph.ipa, hint: f.ph.hint, desc: f.ph.desc, cue: f.ph.cue, cueKo: f.ph.cueKo, cuePos: f.ph.cuePos || 'start', cueStart: f.ph.cueStart, cueLen: f.ph.cueLen, pkey: f.ph.pkey, choices: ch, skill: f.ph.skill, skillLabel: f.ph.label };")
s = rep(s, '''    if (info.type === 'sent'){
      var sf = enFindSentence(info.key);
      if (!sf) return null;
      var s = sf.s;
      var c2 = Math.random() < 0.5 ? [s.choices[0], s.choices[1]] : [s.choices[1], s.choices[0]];
      var st2 = enStageData(sf.stage);
      return { type: 'sent', stage: sf.stage, sid: s.id, sentence: s.text, display: s.display, answer: s.answer, choices: c2, ko: s.ko, skill: s.skill, skillLabel: (st2.skillLabels && st2.skillLabels[s.skill]) || '짧은 문장' };
    }
    return null;
  }''', '''    if (info.type === 'sent'){
      var sf = enFindSentence(info.key);
      if (!sf) return null;
      var s = sf.s;
      var c2 = Math.random() < 0.5 ? [s.choices[0], s.choices[1]] : [s.choices[1], s.choices[0]];
      var st2 = enStageData(sf.stage);
      return { type: 'sent', stage: sf.stage, sid: s.id, sentence: s.text, display: s.display, answer: s.answer, choices: c2, ko: s.ko, skill: s.skill, skillLabel: (st2.skillLabels && st2.skillLabels[s.skill]) || '짧은 문장' };
    }
    if (info.type === 'hw'){
      var hwi = enHwInfo(info.key);
      if (!hwi) return null;
      return enMakeHwQuestion(info.key, hwi);
    }
    return null;
  }''')

# ---------------------------------------------------------------------------
# 12) enQuestionAnswer / enPlayQuestion / enQPrompt
# ---------------------------------------------------------------------------
s = rep(s, '''  function enQuestionAnswer(q){
    var t = enQType(q);
    if (t === 'gpc') return q.letter;
    if (t === 'first') return q.cue;
    if (t === 'sent') return q.answer;
    return q.target;
  }''', '''  function enQuestionAnswer(q){
    var t = enQType(q);
    if (t === 'gpc') return q.letter;
    if (t === 'first') return q.cue;
    if (t === 'sent') return q.answer;
    if (t === 'hw') return q.target;
    return q.target;
  }''')
s = rep(s, '''    if (t === 'first') return enPlayLetter(q.letter, opts);
    if (t === 'sent') return enPlaySentence(q.sid, opts, q.stage);
    return enPlayWord(q.target, opts, q.stage);
  }''', '''    if (t === 'first') return enPlayLetter(q.letter, opts);
    if (t === 'sent') return enPlaySentence(q.sid, opts, q.stage);
    if (t === 'hw') return enPlayWord(q.target, opts, 'HW');
    return enPlayWord(q.target, opts, q.stage);
  }''')
s = rep(s, '''  function enQPrompt(q){
    var t = enQType(q);
    if (t === 'gpc') return '첫소리를 듣고, 맞는 글자를 골라 봐!';
    if (t === 'first') return '글자의 소리를 듣고, 맞는 낱말을 골라 봐!';
    if (t === 'sent') return '문장을 듣고, 빈칸에 들어갈 낱말을 골라 봐!';
    return '소리를 듣고, 맞는 철자를 골라 봐!';
  }''', '''  function enQPrompt(q){
    var t = enQType(q);
    if (t === 'gpc') return (q && (q.stage === 'E4' || q.stage === 'E5' || q.stage === 'E6')) ? '소리를 듣고, 맞는 글자를 골라 봐!' : '첫소리를 듣고, 맞는 글자를 골라 봐!';
    if (t === 'first') return '글자의 소리를 듣고, 맞는 낱말을 골라 봐!';
    if (t === 'sent') return '문장을 듣고, 빈칸에 들어갈 낱말을 골라 봐!';
    if (t === 'hw') return '소리를 듣고, 맞는 낱말의 철자를 골라 봐!';
    return '소리를 듣고, 맞는 철자를 골라 봐!';
  }''')

# ---------------------------------------------------------------------------
# 13) renderEnQuestion: hw 카드·힌트·선택지 클래스
# ---------------------------------------------------------------------------
s = rep(s, "    if (qt === 'first') stageInner += '<div class=\"en-first-card\" id=\"en-first-card\"><span class=\"en-first-letter\">' + esc(String(item.letter).toUpperCase() + ' ' + item.letter) + '</span><span class=\"en-first-note\">이 글자로 시작하는 낱말은?</span></div>';",
"    if (qt === 'first') stageInner += '<div class=\"en-first-card\" id=\"en-first-card\"><span class=\"en-first-letter\">' + esc(String(item.letter).toUpperCase() + ' ' + item.letter) + '</span><span class=\"en-first-note\">이 글자로 시작하는 낱말은?</span></div>';\n    if (qt === 'hw') stageInner += '<div class=\"en-hw-qcard\" id=\"en-hw-qcard\"><span class=\"en-hw-qbadge\">♥ ' + esc(item.levelName || '하트워드') + ' 하트워드</span><span class=\"en-first-note\">들은 낱말의 철자를 골라 봐요</span></div>';")
s = rep(s, '''    var hint = qt === 'gpc' ? '첫소리를 귀 기울여 듣고, 맞는 글자를 골라 보세요' :
               qt === 'first' ? '글자를 보고, 그 소리를 귀 기울여 들어서 맞는 낱말을 골라 보세요' :
               qt === 'sent' ? '문장을 듣고, 빈칸에 들어갈 낱말을 골라 보세요' :
               '소리를 귀 기울여 듣고, 맞는 철자를 골라 보세요';''', '''    var hint = qt === 'gpc' ? ((item.stage === 'E4' || item.stage === 'E5' || item.stage === 'E6') ? '가운데 소리를 귀 기울여 듣고, 맞는 글자를 골라 보세요' : '첫소리를 귀 기울여 듣고, 맞는 글자를 골라 보세요') :
               qt === 'first' ? '글자를 보고, 그 소리를 귀 기울여 들어서 맞는 낱말을 골라 보세요' :
               qt === 'sent' ? '문장을 듣고, 빈칸에 들어갈 낱말을 골라 보세요' :
               qt === 'hw' ? '하트워드 소리를 듣고, 맞는 철자를 골라 보세요' :
               '소리를 귀 기울여 듣고, 맞는 철자를 골라 보세요';''')
s = rep(s, "      b.className = 'choice en-choice clay' + (qt === 'gpc' ? ' en-gpc-choice' : '') + (qt === 'first' ? ' en-first-choice' : '');",
"      b.className = 'choice en-choice clay' + (qt === 'gpc' ? ' en-gpc-choice' : '') + (qt === 'first' ? ' en-first-choice' : '') + (qt === 'hw' ? ' en-hw-choice' : '');")

# ---------------------------------------------------------------------------
# 14) enCueHtml 교체
# ---------------------------------------------------------------------------
c0 = s.index('  // cue 단어에서 해당 글자')
c1 = s.index('  function chooseEnAnswer(index){', c0)
NEW_CUE = r'''  // cue 단어에서 해당 글자(패턴 조각)를 소리 색으로 강조 — E4 매직 E는 모음 + 무음 e
  function enCueHtml(cue, pos, chunk){
    var s = String(cue);
    chunk = chunk ? String(chunk) : '';
    if (chunk && chunk.indexOf('_') > 0){
      var v = chunk.charAt(0);
      var vi = s.indexOf(v);
      var ei = (s.charAt(s.length - 1) === 'e' && vi >= 0) ? s.length - 1 : -1;
      var mid = (ei > vi) ? s.slice(vi + 1, ei) : s.slice(vi + 1);
      return '<span class="en-word">' +
        (vi > 0 ? '<span class="en-plain">' + esc(s.slice(0, vi)) + '</span>' : '') +
        '<span class="en-focus v-magic">' + esc(v) + '</span>' +
        (mid ? '<span class="en-plain">' + esc(mid) + '</span>' : '') +
        (ei > vi ? '<span class="en-focus silent-e">' + esc(s.charAt(ei)) + '</span>' : '') +
      '</span>';
    }
    var idx = -1, len = 1;
    if (chunk && s.indexOf(chunk) >= 0){ idx = s.indexOf(chunk); len = chunk.length; }
    if (idx < 0){ idx = (pos === 'end') ? s.length - 1 : 0; len = 1; }
    var seg = s.slice(idx, idx + len);
    var isV = seg.length === 1 && !!EN.vowelGuide[seg];
    var before = s.slice(0, idx), after = s.slice(idx + len);
    return '<span class="en-word">' +
      (before ? '<span class="en-plain">' + esc(before) + '</span>' : '') +
      '<span class="en-focus ' + (seg.length > 1 ? 'd-focus' : (isV ? ('v-' + seg) : 'c-focus')) + '">' + esc(seg) + '</span>' +
      (after ? '<span class="en-plain">' + esc(after) + '</span>' : '') +
    '</span>';
  }

'''
s = s[:c0] + NEW_CUE + s[c1:]

# ---------------------------------------------------------------------------
# 15) chooseEnAnswer: cardId hw
# ---------------------------------------------------------------------------
s = rep(s, '''    if (qt === 'gpc') cardId = (item.stage === 'E0') ? ('en:l:' + item.letter) : ('en:gpc:' + item.letter);
    else if (qt === 'first') cardId = 'en:l:' + item.letter;
    else if (qt === 'sent') cardId = 'en:s:' + item.sid;
    else cardId = 'en:w:' + item.target;''', '''    if (qt === 'gpc') cardId = (item.stage === 'E0') ? ('en:l:' + item.letter) : ('en:gpc:' + item.letter);
    else if (qt === 'first') cardId = 'en:l:' + item.letter;
    else if (qt === 'sent') cardId = 'en:s:' + item.sid;
    else if (qt === 'hw') cardId = 'en:hw:' + item.target;
    else cardId = 'en:w:' + item.target;''')

# ---------------------------------------------------------------------------
# 16) showEnFeedback
# ---------------------------------------------------------------------------
# 16a) gpc cue 호출에 letter 전달
s = rep(s, "      html += '<div class=\"en-cue-row\"><span class=\"en-cue-word\">' + enCueHtml(item.cue, item.cuePos) + '</span><span class=\"en-res-ko\">' + esc(item.cueKo) + ' · ' + (item.cuePos === 'end' ? '끝소리' : '첫소리') + '</span></div>';",
"      html += '<div class=\"en-cue-row\"><span class=\"en-cue-word\">' + enCueHtml(item.cue, item.cuePos, item.letter) + '</span><span class=\"en-res-ko\">' + esc(item.cueKo) + ' · ' + (item.cuePos === 'end' ? '끝소리' : (item.cuePos === 'mid' ? '가운데 소리' : '첫소리')) + '</span></div>';")
s = rep(s, "      html += '<div><span class=\"fb-rule\">' + esc(letterDisp) + enJosa(item.letter) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 ' + (item.cuePos === 'end' ? '마지막' : '첫') + '소리에서 들어 봤어요!</span></div>';",
"      html += '<div><span class=\"fb-rule\">' + esc(letterDisp) + enJosa(item.letter) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 ' + (item.cuePos === 'end' ? '마지막' : (item.cuePos === 'mid' ? '가운데' : '첫')) + '소리에서 들어 봤어요!</span></div>';")
s = rep(s, "      html += '<div class=\"en-fb-word\"><span class=\"en-cue-word\">' + enCueHtml(item.cue, item.cuePos) + '</span>' +\n        '<span class=\"en-fb-ipa\">' + esc(item.ipa) + '</span><span class=\"en-fb-ko\">' + esc(item.hint) + ' 소리</span></div>';\n      html += '<div><span class=\"fb-rule\">' + esc(up) + enJosa(L) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 ' + (item.cuePos === 'end' ? '마지막' : '첫') + '소리에서 들어 봤어요!</span></div>';",
"      html += '<div class=\"en-fb-word\"><span class=\"en-cue-word\">' + enCueHtml(item.cue, item.cuePos, item.letter) + '</span>' +\n        '<span class=\"en-fb-ipa\">' + esc(item.ipa) + '</span><span class=\"en-fb-ko\">' + esc(item.hint) + ' 소리</span></div>';\n      html += '<div><span class=\"fb-rule\">' + esc(up) + enJosa(L) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 ' + (item.cuePos === 'end' ? '마지막' : '첫') + '소리에서 들어 봤어요!</span></div>';")

# 16b) hw 피드백 분기 (sent 분기 뒤, word else 앞에 삽입)
s = rep(s, '''    } else {
      var tw2 = enWordInfo(item.target) || { ko: '', ipa: '' };
      var vg = EN.vowelGuide || {};
      var fch = item.target.charAt(item.diff);
      var och = item.other.charAt(item.diff);
      var focusKind = item.focus || '';
      var focusLen = item.focusLen || (focusKind === 'digraph' ? 2 : 1);
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.target) + '</strong> — ' + esc(tw2.ko) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.target) + '</strong> — ' + esc(tw2.ko) + '</div>';
      html += '<div class="en-fb-word">' + enWordHtml(item.target, item.diff, true, focusKind, focusLen) +
        '<span class="en-fb-ipa">' + esc(tw2.ipa) + '</span>' +
        '<span class="en-fb-ko">' + esc(tw2.ko) + '</span></div>';''', '''    } else if (qt === 'hw') {
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.target) + '</strong></div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.target) + '</strong></div>';
      html += '<div class="en-fb-word">' + enHeartHtml(item.target, item.heart, true) +
        '<span class="en-fb-ko">' + esc(item.levelName || '하트워드') + ' 하트워드</span></div>';
      html += '<div><span class="fb-rule">' + esc(item.tip) + '</span></div>';
      html += '<p class="fb-tip">' + (ok ? '하트로 표시한 글자를 잘 기억했어요!' : ('고른 ' + esc(picked) + ' 대신 ' + esc(item.target) + '의 철자를 다시 들어 봐요.')) + '</p>';
    } else {
      var tw2 = enWordInfo(item.target) || { ko: '', ipa: '' };
      var vg = EN.vowelGuide || {};
      var fch = item.target.charAt(item.diff);
      var och = item.other.charAt(item.diff);
      var focusKind = item.focus || '';
      var focusLen = item.focusLen || (focusKind === 'digraph' ? 2 : 1);
      var wiPat = !!(tw2.pkey && tw2.pk && (focusKind === 'magic' || focusKind === 'pattern' || focusKind === 'contrast'));
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.target) + '</strong> — ' + esc(tw2.ko) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.target) + '</strong> — ' + esc(tw2.ko) + '</div>';
      html += '<div class="en-fb-word">' + enWordCard(item.target, focusKind, item.diff, focusLen, true) +
        '<span class="en-fb-ipa">' + esc(tw2.ipa) + '</span>' +
        '<span class="en-fb-ko">' + esc(tw2.ko) + '</span></div>';''')

s = rep(s, '''      html += '<div><span class="fb-rule">' + esc(item.rule) + '</span></div>';
      var guide;
      if (item.kind === 'contrast' || focusKind === 'contrast'){''', '''      html += '<div><span class="fb-rule">' + esc(item.rule) + '</span></div>';
      var guide;
      if (wiPat){
        var pg = enPatternGuide(tw2.pkey);
        guide = (pg && pg.desc) ? pg.desc : '소리를 한 번 더 들어 보며 패턴을 기억해 봐요.';
        if (!ok && tw2.ko) guide += ' ' + tw2.ko + ' — ' + item.target + '.';
      } else if (item.kind === 'contrast' || focusKind === 'contrast'){''')

# ---------------------------------------------------------------------------
# 17) finishEnRound: res.hwLevel
# ---------------------------------------------------------------------------
s = rep(s, "    var res = { mode: r.mode, chip: r.chip, stage: r.stage || 'E1', score: score, total: total, mistakes: r.mistakes.slice() };",
"    var res = { mode: r.mode, chip: r.chip, stage: r.stage || 'E1', hwLevel: r.hwLevel || null, score: score, total: total, mistakes: r.mistakes.slice() };")

# ---------------------------------------------------------------------------
# 18) renderEnResult
# ---------------------------------------------------------------------------
s = rep(s, "    var missHead = (res.mode === 'gpc') ? '이번에 틀린 소리·글자' : (res.mode === 'sent' ? '이번에 틀린 문장' : (res.mode === 'first' ? '이번에 틀린 낱말' : '이번에 틀린 단어'));",
"    var missHead = (res.mode === 'gpc') ? '이번에 틀린 소리·글자' : (res.mode === 'sent' ? '이번에 틀린 문장' : (res.mode === 'first' ? '이번에 틀린 낱말' : (res.mode === 'hw' ? '이번에 틀린 하트워드' : '이번에 틀린 단어')));")
s = rep(s, '''        } else if (mt === 'sent'){
          rows += '<div class="res-mist">' +
            '<div class="en-res-word"><span class="en-res-ko">' + esc(it.sentence) + '</span>' +
            '<span class="en-res-ko">' + esc(it.answer) + ' — ' + esc(it.ko || '') + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else {
          var w = enWordInfo(it.target) || { ko: '', ipa: '' };
          var srcw = enImgSrc(w.img);
          var pic = srcw ? '<img src="' + srcw + '" alt="" width="44" height="44">' : '';
          rows += '<div class="res-mist">' + pic +
            '<div class="en-res-word">' + enWordHtml(it.target, it.diff, false, it.focus, it.focusLen) +
            '<span class="en-res-ko">' + esc(w.ko) + ' ' + esc(w.ipa || '') + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        }''', '''        } else if (mt === 'sent'){
          rows += '<div class="res-mist">' +
            '<div class="en-res-word"><span class="en-res-ko">' + esc(it.sentence) + '</span>' +
            '<span class="en-res-ko">' + esc(it.answer) + ' — ' + esc(it.ko || '') + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else if (mt === 'hw'){
          rows += '<div class="res-mist">' +
            '<div class="en-res-word">' + enHeartHtml(it.target, it.heart, false) +
            '<span class="en-res-ko">' + esc(it.tip || '') + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else {
          var w = enWordInfo(it.target) || { ko: '', ipa: '' };
          var srcw = enImgSrc(w.img);
          var pic = srcw ? '<img src="' + srcw + '" alt="" width="44" height="44">' : '';
          rows += '<div class="res-mist">' + pic +
            '<div class="en-res-word">' + enWordCard(it.target, it.focus, it.diff, it.focusLen, false) +
            '<span class="en-res-ko">' + esc(w.ko) + ' ' + esc(w.ipa || '') + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        }''')
s = rep(s, '''      else if (res.mode === 'sent') startEnSentRound(stg);
      else if (res.mode === 'review'){ if (enDueItems().length) startEnReview(); else startEnWordRound(stg === 'MIX' ? 'E1' : stg); }
      else startEnWordRound(stg);''', '''      else if (res.mode === 'sent') startEnSentRound(stg);
      else if (res.mode === 'hw') startEnHwRound(res.hwLevel || null);
      else if (res.mode === 'review'){ if (enDueItems().length) startEnReview(); else startEnWordRound((stg === 'MIX' || stg === 'HW') ? 'E1' : stg); }
      else startEnWordRound(stg);''')

# ---------------------------------------------------------------------------
# 19) 복습 탭: enCardShortLabel · enSrsCardHtml · enReviewHtml
# ---------------------------------------------------------------------------
s = rep(s, '''  function enCardShortLabel(info){
    if (!info) return '영어';
    if (info.type === 'letter'){ var L = enFindLetter(info.key); return L ? (String(info.key).toUpperCase() + ' ' + info.key) : info.key; }
    if (info.type === 'word') return info.key;
    if (info.type === 'gpc'){ var ph = enFindPhoneme(info.key); return ph ? (ph.ph.letter + ' ' + ph.ph.ipa) : info.key; }
    var sf = enFindSentence(info.key);
    return sf ? ('문장 ' + sf.s.no) : info.key;
  }''', '''  function enCardShortLabel(info){
    if (!info) return '영어';
    if (info.type === 'letter'){ var L = enFindLetter(info.key); return L ? (String(info.key).toUpperCase() + ' ' + info.key) : info.key; }
    if (info.type === 'word') return info.key;
    if (info.type === 'hw') return info.key;
    if (info.type === 'gpc'){ var ph = enFindPhoneme(info.key); return ph ? (ph.ph.letter + ' ' + ph.ph.ipa) : info.key; }
    var sf = enFindSentence(info.key);
    return sf ? ('문장 ' + sf.s.no) : info.key;
  }''')

s = rep(s, '''  function enSrsCardHtml(it, now){
    var info = it.info;
    var title, sub, chipLabel, pic;''', '''  function enSrsCardHtml(it, now){
    var info = it.info;
    var title, sub, chipLabel, pic, titleRaw = null;''')
s = rep(s, '''    } else {
      var sf = enFindSentence(info.key);
      var s = sf.s;
      title = s.display;
      sub = s.ko;
      chipLabel = (sf.stage || 'E1') + ' 문장';
      pic = '<div class="srs-pic"><span class="srs-ctx">Aa</span></div>';
    }''', '''    } else if (info.type === 'hw'){
      var hwi = enHwInfo(info.key) || { heart: [], tip: '' };
      title = info.key;
      titleRaw = enHeartHtml(info.key, hwi.heart, false);
      sub = (hwi.levelName || '하트워드') + ' · ' + (hwi.tip || '');
      chipLabel = '하트워드';
      pic = '<div class="srs-pic"><span class="srs-ctx en-ctx-tile hw-ctx">♥</span></div>';
    } else {
      var sf = enFindSentence(info.key);
      var s = sf.s;
      title = s.display;
      sub = s.ko;
      chipLabel = (sf.stage || 'E1') + ' 문장';
      pic = '<div class="srs-pic"><span class="srs-ctx">Aa</span></div>';
    }''')
s = rep(s, "        '<div class=\"srs-words\"><span class=\"en-srs-title\">' + esc(title) + '</span></div>' +",
"        '<div class=\"srs-words\"><span class=\"en-srs-title\">' + (titleRaw !== null ? titleRaw : esc(title)) + '</span></div>' +")

s = rep(s, "    var perStage = { E0: 0, E1: 0, E2: 0, E3: 0 };\n    for (var i = 0; i < ids.length; i++){",
"    var perStage = { E0: 0, E1: 0, E2: 0, E3: 0, E4: 0, E5: 0, E6: 0, HW: 0 };\n    for (var i = 0; i < ids.length; i++){")
s = rep(s, "      '<p class=\"ma-srs-meta en-srs-stages\">E0 ' + perStage.E0 + ' · E1 ' + perStage.E1 + ' · E2 ' + perStage.E2 + ' · E3 ' + perStage.E3 + ' 카드</p>' +",
"      '<p class=\"ma-srs-meta en-srs-stages\">E0 ' + perStage.E0 + ' · E1 ' + perStage.E1 + ' · E2 ' + perStage.E2 + ' · E3 ' + perStage.E3 + ' · E4 ' + perStage.E4 + ' · E5 ' + perStage.E5 + ' · E6 ' + perStage.E6 + ' · 하트 ' + perStage.HW + ' 카드</p>' +")

# ---------------------------------------------------------------------------
# 20) 기록 탭
# ---------------------------------------------------------------------------
s = rep(s, "  function enModeLabel(mode){\n    if (mode === 'en-gpc') return '소리·글자';\n    if (mode === 'en-sent') return '짧은 문장';\n    if (mode === 'en-first') return '첫소리 찾기';\n    if (mode === 'en-review') return '영어 복습';\n    return '단어 듣기';\n  }",
"  function enModeLabel(mode){\n    if (mode === 'en-gpc') return '소리·글자';\n    if (mode === 'en-sent') return '짧은 문장';\n    if (mode === 'en-first') return '첫소리 찾기';\n    if (mode === 'en-review') return '영어 복습';\n    if (mode === 'en-hw') return '하트워드';\n    return '단어 듣기';\n  }")

s = rep(s, '''    var perStage = { E0: { m: 0, t: 0 }, E1: { m: 0, t: 0 }, E2: { m: 0, t: 0 }, E3: { m: 0, t: 0 } };
    for (var sid in perStage) perStage[sid].t = counts.stages[sid] ? counts.stages[sid].total : 0;''', '''    var perStage = {};
    for (var gi = 0; gi < EN_GROUP_ORDER.length; gi++){
      var gid = EN_GROUP_ORDER[gi];
      perStage[gid] = { m: 0, t: enGroupTotal(gid) };
    }''')
s = rep(s, '''    var stageRows = '';
    for (var sri = 0; sri < EN_STAGE_ORDER.length; sri++){
      var sc = EN_STAGE_ORDER[sri];
      var ps = perStage[sc];
      var sp = ps.t ? Math.round(ps.m / ps.t * 100) : 0;
      stageRows += '<div class="en-stage-row"><span class="en-stage-row-id">' + sc + '</span>' +
        '<span class="en-stage-row-bar"><i style="width:' + sp + '%"></i></span>' +
        '<span class="en-stage-row-n">' + ps.m + ' / ' + ps.t + ' (' + sp + '%)</span></div>';
    }''', '''    var stageRows = '';
    for (var sri = 0; sri < EN_GROUP_ORDER.length; sri++){
      var sc = EN_GROUP_ORDER[sri];
      var ps = perStage[sc];
      var sp = ps.t ? Math.round(ps.m / ps.t * 100) : 0;
      stageRows += '<div class="en-stage-row"><span class="en-stage-row-id">' + (sc === 'HW' ? '♥' : sc) + '</span>' +
        '<span class="en-stage-row-bar' + (sc === 'HW' ? ' is-hw' : '') + '"><i style="width:' + sp + '%"></i></span>' +
        '<span class="en-stage-row-n">' + ps.m + ' / ' + ps.t + ' (' + sp + '%)</span></div>';
    }''')
s = rep(s, '''          '<div class="ring en-ring" style="--pct:' + masterPct + '%" role="img" aria-label="영어 4단계 마스터율 ' + masterPct + '%"><span class="ring-inner">' + masterPct + '%</span></div>' +
          '<div>' +
            '<strong>영어 파닉스 요약</strong>' +
            '<p>4단계 카드 ' + totalCards + '개(알파벳 ' + counts.letters + ' · E1 ' + (counts.stages.E1 ? counts.stages.E1.total : 0) + ' · E2 ' + (counts.stages.E2 ? counts.stages.E2.total : 0) + ' · E3 ' + (counts.stages.E3 ? counts.stages.E3.total : 0) + ') 중 <b>' + mastered + '개</b>를 마스터했어요. 익히는 중 ' + learning + '개 · 오늘 복습 ' + dueN + '개.</p>' +''', '''          '<div class="ring en-ring" style="--pct:' + masterPct + '%" role="img" aria-label="영어 전체 마스터율 ' + masterPct + '%"><span class="ring-inner">' + masterPct + '%</span></div>' +
          '<div>' +
            '<strong>영어 파닉스 요약</strong>' +
            '<p>8트랙 카드 ' + totalCards + '개(알파벳 ' + counts.letters + ' · E1 ' + (counts.stages.E1 ? counts.stages.E1.total : 0) + ' · E2 ' + (counts.stages.E2 ? counts.stages.E2.total : 0) + ' · E3 ' + (counts.stages.E3 ? counts.stages.E3.total : 0) + ' · E4 ' + (counts.stages.E4 ? counts.stages.E4.total : 0) + ' · E5 ' + (counts.stages.E5 ? counts.stages.E5.total : 0) + ' · E6 ' + (counts.stages.E6 ? counts.stages.E6.total : 0) + ' · 하트 ' + counts.hw + ') 중 <b>' + mastered + '개</b>를 마스터했어요. 익히는 중 ' + learning + '개 · 오늘 복습 ' + dueN + '개.</p>' +''')

open(os.path.join(HERE, 'b3_english_block.js'), 'w', encoding='utf-8').write(s)
print('wrote b3_english_block.js  %d bytes  %d lines' % (len(s.encode('utf-8')), s.count('\n')))
