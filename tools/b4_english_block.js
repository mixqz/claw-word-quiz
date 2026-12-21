  /* ======================================================================
     Phase B-4 — 영어 파닉스 E0~E6 · 600단어 + Dolch 220 하트워드 (보강 완료)
     - E0 알파벳 26글자 · E1 CVC 70단어 · E2 u·e 100단어 · E3 이중자음·블렌드 110단어 · E4 매직 E 100단어 · E5 R-조절 95단어 · E6 모음팀·묵음 125단어 = 600단어 · 문장 91
     - 하트워드(Dolch 220 사이트워드): Pre-Primer 40 · Primer 52 · Grade 1 41 · Grade 2 46 · Grade 3 41 (모두 오디오 en-sprite-hw.mp3)
     - 오디오: 스테이지별 스프라이트 1개 (en-sprite-e0/e1/e2/e3/e4/e5/e6/hw.mp3)
       오디오 요소 1개 — 단계를 고를 때만 src 를 바꾼다(처음엔 E1만 미리 불러 둔다).
     - 저장: cwen_card_* (en:l:<letter> · en:w:<word> · en:gpc:<key> · en:s:<sid> · en:hw:<word>)
       cwen_stats · cwq_history_<ts> sub:'en' stage:'E0~E6'|'HW'
       기존 국어·수학 키(cwq_*·cwma_*)의 이름·형식·값은 그대로 둔다.
     - 기기 Web Speech(en-US)는 비교용 버튼으로만 (영어 목소리가 있을 때만)
     ====================================================================== */

  var ICON_SPEAKER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 10v4h3l4 3V7L8 10H5z"/><path d="M15.5 9.2a4 4 0 0 1 0 5.6"/><path d="M17.8 6.9a7.4 7.4 0 0 1 0 10.2"/></svg>';

  var EN_STAGES = { E0: EN_E0, E1: EN, E2: EN_E2, E3: EN_E3, E4: EN_E4, E5: EN_E5, E6: EN_E6 };
  var EN_STAGE_ORDER = ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6'];
  var EN_GROUP_ORDER = ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'HW'];
  var EN_STAGE_CARDS = [
    { id: 'E0', name: '알파벳 소리·음운', sub: 'A–Z 26글자 · 소리 짝짓기 · 첫소리' },
    { id: 'E1', name: '단모음 a·i·o', sub: 'CVC 70단어 · 음소 8 · 문장 11' },
    { id: 'E2', name: '단모음 u·e + 자음', sub: 'CVC 100단어 · 음소 18 · 문장 16' },
    { id: 'E3', name: '이중자음·연속자음', sub: '110단어 · 음소 12 · 문장 16' },
    { id: 'E4', name: '매직 E (무음 e)', sub: 'VCe 100단어 · 짝꿍 20 · 음소 5 · 문장 16' },
    { id: 'E5', name: 'R-조절 모음', sub: 'ar·or·er·ir·ur 95단어 · 음소 6 · 문장 16' },
    { id: 'E6', name: '모음팀·이중모음·묵음', sub: 'ee·ea·ai·oa·oo·igh·kn·wr·mb 125단어 · 음소 15 · 문장 16' }
  ];

  var enAudioEl = null;
  var enAudioFile = null;  // 지금 오디오 요소에 물린 스프라이트 파일명
  var enPlayToken = 0;
  var enPlayTimer = null;
  var enJumpTimers = [];
  var enSlow = false;      // 점검 패널의 느리게/보통 (저장하지 않음)
  var enLastPlay = null;   // 마지막 재생 정보 (진단·테스트용)
  var enSpikeMsg = '';
  var enDiagMsg = '';
  var enSpikeOpen = false; // 오디오 점검 도구 접힘/펼침 (저장하지 않음)
  // 영문 자모를 한국어 이름으로 읽을 때의 조사 (l=엘→은, m=엠→은, n=엔→은, r=알→은, 나머지는 는)
  var EN_JOSA = { l: '은', m: '은', n: '은', r: '은' };
  function enJosa(ch){ return EN_JOSA[String(ch || '').toLowerCase()] || '는'; }

  function enStageData(stageId){
    if (stageId === 'HW') return EN_HW || null;
    return (EN_STAGES && EN_STAGES[stageId]) || null;
  }
  function enCurStageId(){ return (state.enStage && enStageData(state.enStage)) ? state.enStage : 'E1'; }
  function enCurStage(){ return enStageData(enCurStageId()) || EN; }
  function enAudio(){ if (!enAudioEl) enAudioEl = $('en-audio'); return enAudioEl; }

  // 단계를 고를 때만 스프라이트를 바꿔 단다 (처음에는 마크업의 en-sprite-e1.mp3 그대로).
  function enEnsureSprite(stageId){
    var st = enStageData(stageId);
    var el = enAudio();
    if (!el || !st) return null;
    if (enAudioFile === null){
      var cur = '';
      try { cur = (el.getAttribute && el.getAttribute('src')) || ''; } catch (e) { cur = ''; }
      enAudioFile = cur || (EN ? EN.file : st.file);
    }
    if (enAudioFile !== st.file){
      enAudioFile = st.file;
      try { if (el.setAttribute) el.setAttribute('src', st.file); else el.src = st.file; } catch (e) {}
      try { if (typeof el.load === 'function') el.load(); } catch (e) {}
    }
    return el;
  }

  function enStageClip(word, stageId){
    var st = enStageData(stageId);
    if (!st) return null;
    if (st.words && st.words[word]) return st.words[word];
    if (st.extras && st.extras[word]) return st.extras[word];
    return null;
  }
  function enWordInfo(word){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (!st) continue;
      if (st.words && st.words[word]) return st.words[word];
      if (st.extras && st.extras[word]) return st.extras[word];
    }
    return null;
  }
  function enWordStage(word){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (!st) continue;
      if (st.words && st.words[word]) return st.stage;
    }
    for (var j = 0; j < EN_STAGE_ORDER.length; j++){
      var st2 = EN_STAGES[EN_STAGE_ORDER[j]];
      if (st2 && st2.extras && st2.extras[word]) return st2.stage;
    }
    return null;
  }
  function enFindLetter(letter){
    if (EN_E0 && EN_E0.letters){
      for (var i = 0; i < EN_E0.letters.length; i++) if (EN_E0.letters[i].letter === letter) return EN_E0.letters[i];
    }
    return null;
  }
  function enStagePhoneme(stageId, key){
    var st = enStageData(stageId);
    if (!st || !st.phonemes) return null;
    for (var i = 0; i < st.phonemes.length; i++) if (st.phonemes[i].letter === key) return st.phonemes[i];
    return null;
  }
  function enFindPhoneme(key){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (!st || !st.phonemes) continue;
      for (var j = 0; j < st.phonemes.length; j++){
        if (st.phonemes[j].letter === key) return { stage: st.stage, ph: st.phonemes[j] };
      }
    }
    return null;
  }
  function enStageSentence(stageId, sid){
    var st = enStageData(stageId);
    if (!st || !st.sentences) return null;
    for (var i = 0; i < st.sentences.length; i++) if (st.sentences[i].id === sid) return st.sentences[i];
    return null;
  }
  function enFindSentence(sid){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (!st || !st.sentences) continue;
      for (var j = 0; j < st.sentences.length; j++){
        if (st.sentences[j].id === sid) return { stage: st.stage, s: st.sentences[j] };
      }
    }
    return null;
  }
  function enFindPair(word, stageId){
    var st = enStageData(stageId);
    if (st && st.pairs){
      for (var j = 0; j < st.pairs.length; j++){
        if (st.pairs[j].a === word || st.pairs[j].b === word) return { stage: st.stage, p: st.pairs[j] };
      }
    }
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st2 = EN_STAGES[EN_STAGE_ORDER[i]];
      if (!st2 || !st2.pairs) continue;
      for (var k = 0; k < st2.pairs.length; k++){
        if (st2.pairs[k].a === word || st2.pairs[k].b === word) return { stage: st2.stage, p: st2.pairs[k] };
      }
    }
    return null;
  }
  function enImgSrc(id){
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
  }
  function enDigraphGuide(key){
    if (EN_E3 && EN_E3.digraphGuide && EN_E3.digraphGuide[key]) return EN_E3.digraphGuide[key];
    return null;
  }
  function enSkillLabel(sk){
    for (var i = 0; i < EN_STAGE_ORDER.length; i++){
      var st = EN_STAGES[EN_STAGE_ORDER[i]];
      if (st && st.skillLabels && st.skillLabels[sk]) return st.skillLabels[sk];
    }
    if (EN_HW && EN_HW.skillLabels && EN_HW.skillLabels[sk]) return EN_HW.skillLabels[sk];
    return sk;
  }

  function enStopAll(){
    enPlayToken++;
    if (enPlayTimer){ clearTimeout(enPlayTimer); enPlayTimer = null; }
    for (var i = 0; i < enJumpTimers.length; i++){ clearTimeout(enJumpTimers[i]); }
    enJumpTimers = [];
    try {
      var el = enAudio();
      if (el && typeof el.pause === 'function') el.pause();
    } catch (e) {}
  }

  // 스프라이트에서 한 구간만 재생: currentTime = start → (end-start)/rate 뒤 pause.
  // 모든 재생은 아이의 탭(시작·다음 문제·다시 듣기) 안에서 시작된다.
  function enPlaySpan(stageId, start, end, opts, tag){
    opts = opts || {};
    var el = enEnsureSprite(stageId);
    if (!el || typeof start !== 'number' || typeof end !== 'number') return false;
    var st = enStageData(stageId) || EN || {};
    var slow = !!opts.slow;
    var rate = slow ? (st.slowRate || 0.75) : 1;
    try { if (typeof el.pause === 'function') el.pause(); } catch (e) {}
    enPlayToken++;
    var token = enPlayToken;
    if (enPlayTimer){ clearTimeout(enPlayTimer); enPlayTimer = null; }
    try { el.currentTime = start; } catch (e) {}
    try { el.playbackRate = rate; } catch (e) {}
    var started = true;
    try {
      if (typeof el.play === 'function'){
        var pr = el.play();
        if (pr && typeof pr.catch === 'function') pr.catch(function(){});
      } else {
        started = false;
      }
    } catch (e) { started = false; }
    enLastPlay = { word: tag, stage: stageId, start: start, end: end, rate: rate, ok: started, t: Date.now() };
    var dur = Math.max(0.2, (end - start) / rate);
    enPlayTimer = setTimeout(function(){
      if (token !== enPlayToken) return;
      try { el.pause(); } catch (e) {}
    }, Math.round(dur * 1000) + 70);
    return started;
  }

  function enPlayWord(word, opts, stageId){
    var sid = stageId || enWordStage(word);
    var clip = enStageClip(word, sid);
    if (!clip) return false;
    return enPlaySpan(sid, clip.start, clip.end, opts, word);
  }
  function enPlayPhoneme(letter, opts, stageId){
    var f = stageId ? { stage: stageId, ph: enStagePhoneme(stageId, letter) } : enFindPhoneme(letter);
    if (!f || !f.ph) return false;
    return enPlaySpan(f.stage, f.ph.start, f.ph.end, opts, 'gpc:' + letter);
  }
  function enPlayLetter(letter, opts){
    var L = enFindLetter(letter);
    if (!L) return false;
    return enPlaySpan('E0', L.start, L.end, opts, 'l:' + letter);
  }
  function enPlaySentence(sid, opts, stageId){
    var f = stageId ? { stage: stageId, s: enStageSentence(stageId, sid) } : enFindSentence(sid);
    if (!f || !f.s) return false;
    return enPlaySpan(f.stage, f.s.start, f.s.end, opts, 'sent:' + sid);
  }

  // 연속 점프 테스트: cat → cot → pin → pen (한 번에 하나씩)
  function enPlayJump(list, opts){
    enStopAll();
    var i = 0;
    function step(){
      if (i >= list.length) return;
      var w = list[i++];
      enPlayWord(w, opts);
      var sid = enWordStage(w);
      var c = enStageClip(w, sid);
      var st = enStageData(sid);
      var rate = (opts && opts.slow) ? ((st && st.slowRate) || 0.75) : 1;
      var wait = Math.round(((c ? (c.end - c.start) : 0.6) / rate) * 1000) + 320;
      enJumpTimers.push(setTimeout(step, wait));
    }
    step();
  }

  var EN_HAS_TTS = false;
  try {
    EN_HAS_TTS = (typeof window !== 'undefined') && ('speechSynthesis' in window) && (typeof window.SpeechSynthesisUtterance === 'function');
  } catch (e) { EN_HAS_TTS = false; }

  function enVoices(){
    var out = [];
    try {
      if (!EN_HAS_TTS || typeof window.speechSynthesis.getVoices !== 'function') return out;
      var vs = window.speechSynthesis.getVoices() || [];
      for (var i = 0; i < vs.length; i++){
        var lg = String(vs[i].lang || '').toLowerCase();
        if (lg.indexOf('en') === 0) out.push(vs[i]);
      }
    } catch (e) {}
    return out;
  }
  function enHasEnVoice(){ return enVoices().length > 0; }

  function enSpeakTTS(text){
    if (!EN_HAS_TTS) return false;
    try {
      window.speechSynthesis.cancel();
      var u = new window.SpeechSynthesisUtterance(String(text));
      u.lang = 'en-US';
      u.rate = 0.85;
      u.pitch = 1;
      window.speechSynthesis.speak(u);
      return true;
    } catch (e) { return false; }
  }

  function enStageCounts(stageId){
    var st = enStageData(stageId);
    if (!st) return { total: 0, words: 0, phonemes: 0, sentences: 0, letters: 0, pairs: 0 };
    if (stageId === 'E0'){
      var n = (st.letters ? st.letters.length : 0);
      return { total: n, words: 0, phonemes: 0, sentences: 0, letters: n, pairs: 0 };
    }
    var nw = 0;
    if (st.words){ for (var w in st.words) if (Object.prototype.hasOwnProperty.call(st.words, w)) nw++; }
    var np = st.phonemes ? st.phonemes.length : 0;
    var ns = st.sentences ? st.sentences.length : 0;
    return { total: nw + np + ns, words: nw, phonemes: np, sentences: ns, letters: 0,
             pairs: (st.pairs ? st.pairs.length : 0) };
  }
  function enHwCounts(){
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
  }

  function enDiagText(){
    var el = enAudio();
    var lines = [];
    var mp3 = '확인 불가';
    try { if (el && typeof el.canPlayType === 'function') mp3 = el.canPlayType('audio/mpeg') || '모름'; } catch (e) {}
    lines.push('Audio 요소: ' + (el ? '있음' : '없음') + ' · MP3 재생: ' + mp3);
    var dur = '';
    try { dur = (el && isFinite(el.duration)) ? (' · 길이 ' + Number(el.duration).toFixed(2) + 's') : ''; } catch (e) {}
    var st = enCurStage();
    var nw = 0, nph = 0, ns = 0;
    if (st && st.stage === 'E0'){
      nph = st.letters ? st.letters.length : 0;
    } else if (st){
      for (var w in st.words) if (Object.prototype.hasOwnProperty.call(st.words, w)) nw++;
      nph = st.phonemes ? st.phonemes.length : 0;
      ns = st.sentences ? st.sentences.length : 0;
    }
    lines.push('스프라이트: ' + (st ? (st.stage + ' · ' + st.file + dur + ' · 단어 ' + nw + '개 · 음소 ' + nph + '개 · 문장 ' + ns + '개 · ' + st.voice + ' · ' + st.bitrateKbps + 'kbps') : '없음'));
    var all = enAllCounts();
    lines.push('전체 7단계: E0 알파벳 ' + all.letters + '글자 · 단어 ' + all.words + '개 · 소리·글자 ' + all.phonemes + '개 · 문장 ' + all.sentences + '개 · 최소대립쌍 ' + all.pairs + '쌍');
    lines.push('하트워드: ' + (EN_HW ? ('Dolch 220 · ' + EN_HW.file + ' · ' + all.hw + '단어') : '없음'));
    if (EN_HAS_TTS){
      var vs = enVoices();
      lines.push('Web Speech: 있음 · 영어 목소리 ' + vs.length + '개' + (vs.length ? (' (' + vs[0].name + ')') : ''));
    } else {
      lines.push('Web Speech: 없음 (이 기기의 WebView는 speechSynthesis를 노출하지 않아요)');
    }
    lines.push('지금 속도: ' + (enSlow ? ('느리게 ' + (st ? st.slowRate : 0.75) + 'x') : '보통 1.0x'));
    lines.push('마지막 재생: ' + (enLastPlay ? (enLastPlay.word + ' @ ' + Number(enLastPlay.start).toFixed(2) + '–' + Number(enLastPlay.end).toFixed(2) + 's · ' + enLastPlay.rate + 'x' + (enLastPlay.ok ? '' : ' (재생 실패)')) : '아직 없음'));
    return lines.join('\n');
  }

  /* ---------- 영어 저장소 (cwen_*) — 기존 키는 건드리지 않는다 ---------- */
  function enStats(){
    var v = readJSON(KEY_EN_STATS);
    var out = { rounds: 0, answered: 0, correct: 0, bySkill: {} };
    if (v && typeof v === 'object'){
      out.rounds = Math.max(0, +v.rounds || 0);
      out.answered = Math.max(0, +v.answered || 0);
      out.correct = Math.max(0, +v.correct || 0);
      if (v.bySkill && typeof v.bySkill === 'object'){
        for (var k in v.bySkill){
          if (!Object.prototype.hasOwnProperty.call(v.bySkill, k)) continue;
          var b = v.bySkill[k];
          if (b && typeof b === 'object') out.bySkill[k] = { a: Math.max(0, +b.a || 0), c: Math.max(0, +b.c || 0) };
        }
      }
    }
    return out;
  }
  function saveEnStats(s){
    try { localStorage.setItem(KEY_EN_STATS, JSON.stringify(s)); } catch (e) {}
  }

  // 영어 SRS 카드 id: en:l:<letter>(E0) · en:w:<word> · en:gpc:<key> · en:s:<sid>
  function enParseCardId(id){
    if (!id) return null;
    if (id.indexOf('en:l:') === 0){
      var le = id.slice(5);
      if (enFindLetter(le)) return { type: 'letter', key: le, id: id, stage: 'E0' };
      return null;
    }
    if (id.indexOf('en:w:') === 0){
      var w = id.slice(5);
      var stg = enWordStage(w);
      if (stg) return { type: 'word', key: w, id: id, stage: stg };
      return null;
    }
    if (id.indexOf('en:gpc:') === 0){
      var l = id.slice(7);
      var f = enFindPhoneme(l);
      if (f) return { type: 'gpc', key: l, id: id, stage: f.stage };
      return null;
    }
    if (id.indexOf('en:s:') === 0){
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
  }

  function readEnCards(){
    var map = {};
    try {
      for (var i = 0; i < localStorage.length; i++){
        var k = localStorage.key(i);
        if (!k || k.indexOf(KEY_EN_CARD) !== 0) continue;
        var id = k.slice(KEY_EN_CARD.length);
        if (!enParseCardId(id)) continue;
        var c = normalizeCard(readJSON(k));
        if (c) map[id] = c;
      }
    } catch (e) {}
    return map;
  }

  // 카드 갱신: cwen_card_<id> — 라이트너 박스 0→1→3→7→14→30일 (국어·수학과 동일)
  function enRecordCard(id, ok){
    var now = Date.now();
    var key = KEY_EN_CARD + id;
    var cur = normalizeCard(readJSON(key)) || { box: 0, due: 0, wrongCount: 0, okCount: 0, last: 0, manual: false };
    var next = { box: cur.box, due: cur.due, wrongCount: cur.wrongCount || 0, okCount: cur.okCount || 0, last: now, manual: false };
    if (ok){
      next.box = Math.min(5, cur.box + 1);
      next.okCount = (cur.okCount || 0) + 1;
    } else {
      next.box = 0;
      next.wrongCount = (cur.wrongCount || 0) + 1;
    }
    next.due = now + INTERVALS[next.box] * DAY_MS;
    try {
      localStorage.setItem(key, JSON.stringify({ box: next.box, due: next.due, wrongCount: next.wrongCount, okCount: next.okCount, last: next.last, manual: false }));
    } catch (e) {}
    return next;
  }
  function enRecordAnswer(word, ok){ return enRecordCard('en:w:' + word, ok); }

  function enDueItems(cards, now){
    now = now || Date.now();
    cards = cards || readEnCards();
    var out = [];
    for (var id in cards){
      if (!Object.prototype.hasOwnProperty.call(cards, id)) continue;
      var c = cards[id];
      if (c.due <= now){
        var info = enParseCardId(id);
        if (info) out.push({ id: id, card: c, info: info });
      }
    }
    out.sort(function(a, b){ return (a.card.box - b.card.box) || (a.card.due - b.card.due); });
    return out;
  }

  function enCardStatusText(card, now){
    if (card.box === 0) return '박스 0 · 지금 다시 볼 카드';
    if (card.box === 5) return card.due <= now ? '마스터 확인 때가 됐어요' : (card.manual ? '이제 알아요 · 30일 뒤 다시 확인' : '마스터 · 30일 뒤 다시 확인');
    var rem = card.due - now;
    if (rem <= 0) return '박스 ' + card.box + ' · 지금 복습할 때예요';
    var days = Math.max(1, Math.round(rem / DAY_MS));
    return '박스 ' + card.box + ' · ' + (days <= 1 ? '내일' : days + '일 뒤') + ' 다시 봐요';
  }

  function enSaveRoundStats(r){
    var s = enStats();
    s.rounds += 1;
    s.answered += r.qs.length;
    s.correct += r.score;
    for (var i = 0; i < r.results.length; i++){
      var res = r.results[i];
      if (!res || !res.skill) continue;
      if (!s.bySkill[res.skill]) s.bySkill[res.skill] = { a: 0, c: 0 };
      s.bySkill[res.skill].a += 1;
      if (res.ok) s.bySkill[res.skill].c += 1;
    }
    saveEnStats(s);
  }

  /* ---------- 영어 홈 (단계 고르기 E0~E3 + 활동) ---------- */
  function enSetSpike(msg){
    enSpikeMsg = msg || '';
    var el = $('en-spike-msg');
    if (el) el.textContent = enSpikeMsg;
  }

  function enSelectStage(id){
    if (!enStageData(id)) return;
    state.enStage = id;
    enStopAll();
    enEnsureSprite(id);
    renderEnHome();
  }

  function enHwSectionHtml(enCards){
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
    var w1 = counts.stages.E1 ? counts.stages.E1.words : 0;
    var w2 = counts.stages.E2 ? counts.stages.E2.words : 0;
    var w3 = counts.stages.E3 ? counts.stages.E3.words : 0;
    var w4 = counts.stages.E4 ? counts.stages.E4.words : 0;
    var w5 = counts.stages.E5 ? counts.stages.E5.words : 0;
    var w6 = counts.stages.E6 ? counts.stages.E6.words : 0;

    $('en-head').innerHTML =
      '<div class="en-head-card clay">' +
        '<div class="en-head-top">' +
          '<div><h2 class="en-head-title">영어 파닉스 <span class="chip en-pilot-chip">E0~E6 + 하트워드 · ' + counts.words + '단어</span></h2>' +
          '<p class="en-head-sub">E0 알파벳 ' + counts.letters + ' · E1 ' + w1 + ' · E2 ' + w2 + ' · E3 ' + w3 + ' · E4 ' + w4 + ' · E5 ' + w5 + ' · E6 ' + w6 + '단어 · 하트워드 ' + counts.hw + ' · 소리·글자 ' + counts.phonemes + ' · 최소대립쌍 ' + counts.pairs + '쌍 · 문장 ' + counts.sentences + '</p></div>' +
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

  /* ---------- 영어 활동: 문제 만들기 ---------- */
  function launchEnRound(qs, cfg){
    if (!qs || !qs.length) return;
    enStopAll();
    cfg = cfg || {};
    state.enRound = { mode: cfg.mode || 'word', chip: cfg.chip || 'E1', stage: cfg.stage || 'E1', hwLevel: cfg.hwLevel || null, qs: qs, i: 0, score: 0, mistakes: [], results: [], locked: false, done: false };
    state.subject = 'en';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = 'play';
    hideToast();
    showTab('today');
    syncScreens();
    renderEnQuestion();
    scrollTop();
  }

  // 단어 듣기 — 최소대립쌍(대조쌍 포함)에서 10쌍을 뽑아 양방향 철자 고르기
  function startEnWordRound(stageId){
    stageId = stageId || enCurStageId();
    var st = enStageData(stageId);
    if (!st || !st.pairs || !st.pairs.length) return;
    var pairs = st.pairs.slice();
    shuffle(pairs);
    var n = Math.min(st.roundSize || 10, pairs.length);
    var qs = [];
    for (var i = 0; i < n; i++){
      var p = pairs[i];
      var target = Math.random() < 0.5 ? p.a : p.b;
      var other = (target === p.a) ? p.b : p.a;
      var choices = Math.random() < 0.5 ? [p.a, p.b] : [p.b, p.a];
      qs.push({ type: 'word', stage: stageId, pairId: p.id, target: target, other: other, answer: target, choices: choices, skill: p.skill, skillLabel: p.skillLabel, diff: p.diff, focus: p.focus, focusLen: p.focusLen, kind: p.kind, rule: p.rule });
    }
    launchEnRound(qs, { mode: 'word', stage: stageId, chip: stageId + ' 단어', prompt: '소리를 듣고, 맞는 철자를 골라 봐!' });
  }
  function startEnRound(){ return startEnWordRound('E1'); }   // Phase B-0 이름 호환

  // 소리·글자 — 음소(첫소리 cue 단어)를 듣고 맞는 글자 고르기 (4지선다)
  function startEnGpcRound(stageId){
    stageId = stageId || enCurStageId();
    var st = enStageData(stageId);
    if (!st || !st.phonemes || !st.phonemes.length) return;
    var phs = st.phonemes.slice();
    shuffle(phs);
    var letters = [];
    for (var i = 0; i < st.phonemes.length; i++) letters.push(st.phonemes[i].letter);
    var n = Math.min(st.gpcRoundSize || phs.length, phs.length);
    var qs = [];
    for (var j = 0; j < n; j++){
      var ph = phs[j];
      var others = [];
      for (var k = 0; k < letters.length; k++) if (letters[k] !== ph.letter) others.push(letters[k]);
      shuffle(others);
      var choices = [ph.letter, others[0], others[1], others[2]];
      shuffle(choices);
      qs.push({ type: 'gpc', stage: stageId, letter: ph.letter, answer: ph.letter, ipa: ph.ipa, hint: ph.hint, desc: ph.desc, cue: ph.cue, cueKo: ph.cueKo, cuePos: ph.cuePos || 'start', cueStart: ph.cueStart, cueLen: ph.cueLen, pkey: ph.pkey, choices: choices, skill: ph.skill, skillLabel: ph.label });
    }
    launchEnRound(qs, { mode: 'gpc', stage: stageId, chip: stageId + ' 소리·글자', prompt: '첫소리를 듣고, 맞는 글자를 골라 봐!' });
  }

  // E0 알파벳 소리 짝짓기 — 첫소리 cue 단어를 듣고 맞는 글자(Aa) 고르기
  function startEnE0GpcRound(){
    var st = EN_E0;
    if (!st || !st.letters) return;
    var ls = st.letters.slice();
    shuffle(ls);
    var all = [];
    for (var i = 0; i < st.letters.length; i++) all.push(st.letters[i].letter);
    var n = Math.min(st.gpcRoundSize || 10, ls.length);
    var qs = [];
    for (var j = 0; j < n; j++){
      var L = ls[j];
      var others = [];
      for (var k = 0; k < all.length; k++) if (all[k] !== L.letter) others.push(all[k]);
      shuffle(others);
      var choices = [L.letter, others[0], others[1], others[2]];
      shuffle(choices);
      qs.push({ type: 'gpc', stage: 'E0', letter: L.letter, answer: L.letter, ipa: L.ipa, hint: L.hint, desc: L.desc, cue: L.cue, cueKo: L.cueKo, cuePos: L.cuePos, choices: choices, skill: L.skill, skillLabel: L.label });
    }
    launchEnRound(qs, { mode: 'gpc', stage: 'E0', chip: 'E0 소리·글자', prompt: '첫소리를 듣고, 맞는 글자를 골라 봐!' });
  }

  // E0 첫소리 찾기 — 글자를 보고 그 소리의 cue 낱말을 3개 중에서 고르기
  function startEnE0FirstRound(){
    var st = EN_E0;
    if (!st || !st.letters) return;
    var ls = st.letters.slice();
    shuffle(ls);
    var n = Math.min(st.firstRoundSize || 10, ls.length);
    var qs = [];
    for (var i = 0; i < n; i++){
      var L = ls[i];
      var others = [];
      for (var k = 0; k < st.letters.length; k++) if (st.letters[k].letter !== L.letter) others.push(st.letters[k]);
      shuffle(others);
      var choices = [L.cue, others[0].cue, others[1].cue];
      shuffle(choices);
      qs.push({ type: 'first', stage: 'E0', letter: L.letter, upper: L.upper, cue: L.cue, cueKo: L.cueKo, cuePos: L.cuePos, ipa: L.ipa, hint: L.hint, desc: L.desc, answer: L.cue, choices: choices, skill: L.firstSkill, skillLabel: L.firstLabel });
    }
    launchEnRound(qs, { mode: 'first', stage: 'E0', chip: 'E0 첫소리', prompt: '글자의 소리를 듣고, 맞는 낱말을 골라 봐!' });
  }

  // 짧은 문장 — 문장을 듣고 빈칸에 들어갈 낱말 고르기
  function startEnSentRound(stageId){
    stageId = stageId || enCurStageId();
    var st = enStageData(stageId);
    if (!st || !st.sentences) return;
    var ss = st.sentences.slice();
    shuffle(ss);
    var n = Math.min(st.sentRoundSize || ss.length, ss.length);
    var qs = [];
    for (var i = 0; i < n; i++){
      var s = ss[i];
      var choices = Math.random() < 0.5 ? [s.choices[0], s.choices[1]] : [s.choices[1], s.choices[0]];
      qs.push({ type: 'sent', stage: stageId, sid: s.id, sentence: s.text, display: s.display, answer: s.answer, choices: choices, ko: s.ko, skill: s.skill, skillLabel: (st.skillLabels && st.skillLabels[s.skill]) || '짧은 문장' });
    }
    launchEnRound(qs, { mode: 'sent', stage: stageId, chip: stageId + ' 문장', prompt: '문장을 듣고, 빈칸에 들어갈 낱말을 골라 봐!' });
  }

  // 하트워드(Dolch 220) — 소리를 듣고 맞는 철자 고르기 (같은 단계·비슷한 길이 3개 오답)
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

  function startEnMistakes(res){
    if (!res || !res.mistakes.length) return;
    var qs = [];
    for (var i = 0; i < res.mistakes.length && i < 10; i++) qs.push(res.mistakes[i]);
    launchEnRound(qs, { mode: res.mode || 'word', stage: res.stage || 'E1', chip: res.chip || 'E1', prompt: res.prompt || '틀린 문제를 다시 풀어 봐!' });
  }

  // 복습 카드 하나 → 같은 형식의 문제로
  function enQuestionFromCard(it){
    var info = it.info;
    if (!info) return null;
    var stageId = info.stage;
    var st = enStageData(stageId);
    if (!st) return null;
    if (info.type === 'letter'){
      var L = enFindLetter(info.key);
      if (!L) return null;
      var all = [];
      for (var li = 0; li < EN_E0.letters.length; li++) all.push(EN_E0.letters[li].letter);
      var oth = [];
      for (var lk = 0; lk < all.length; lk++) if (all[lk] !== L.letter) oth.push(all[lk]);
      shuffle(oth);
      var lchoices = [L.letter, oth[0], oth[1], oth[2]];
      shuffle(lchoices);
      return { type: 'gpc', stage: 'E0', letter: L.letter, answer: L.letter, ipa: L.ipa, hint: L.hint, desc: L.desc, cue: L.cue, cueKo: L.cueKo, cuePos: L.cuePos, choices: lchoices, skill: L.skill, skillLabel: L.label };
    }
    if (info.type === 'word'){
      var fp = enFindPair(info.key, stageId);
      if (!fp) return null;
      var p = fp.p;
      var other = (p.a === info.key) ? p.b : p.a;
      var choices = Math.random() < 0.5 ? [info.key, other] : [other, info.key];
      return { type: 'word', stage: fp.stage, pairId: p.id, target: info.key, other: other, answer: info.key, choices: choices, skill: p.skill, skillLabel: p.skillLabel, diff: p.diff, focus: p.focus, focusLen: p.focusLen, kind: p.kind, rule: p.rule };
    }
    if (info.type === 'gpc'){
      var f = enFindPhoneme(info.key);
      if (!f) return null;
      var stg = enStageData(f.stage);
      var letters = [];
      for (var j = 0; j < stg.phonemes.length; j++) letters.push(stg.phonemes[j].letter);
      var others = [];
      for (var k = 0; k < letters.length; k++) if (letters[k] !== f.ph.letter) others.push(letters[k]);
      shuffle(others);
      var ch = [f.ph.letter, others[0], others[1], others[2]];
      shuffle(ch);
      return { type: 'gpc', stage: f.stage, letter: f.ph.letter, answer: f.ph.letter, ipa: f.ph.ipa, hint: f.ph.hint, desc: f.ph.desc, cue: f.ph.cue, cueKo: f.ph.cueKo, cuePos: f.ph.cuePos || 'start', cueStart: f.ph.cueStart, cueLen: f.ph.cueLen, pkey: f.ph.pkey, choices: ch, skill: f.ph.skill, skillLabel: f.ph.label };
    }
    if (info.type === 'sent'){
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
  }

  function startEnReview(){
    if (!EN) return;
    var due = enDueItems();
    if (!due.length) return;
    var n = Math.min(EN.reviewMax || 10, due.length);
    var qs = [];
    for (var i = 0; i < n; i++){
      var q = enQuestionFromCard(due[i]);
      if (q) qs.push(q);
    }
    if (!qs.length) return;
    var stageSet = {};
    for (var j = 0; j < qs.length; j++) stageSet[qs[j].stage || 'E1'] = 1;
    var keys = Object.keys(stageSet);
    var chip = (keys.length === 1 ? keys[0] + ' 복습' : '영어 복습');
    launchEnRound(qs, { mode: 'review', stage: (keys.length === 1 ? keys[0] : 'MIX'), chip: chip, prompt: '오늘의 영어 복습! 소리와 글자를 다시 만나 봐!' });
  }

  function quitEnRound(){
    enStopAll();
    state.enRound = null;
    state.enScreen = null;
    var nb = $('next-bar');
    if (nb){ nb.hidden = true; nb.innerHTML = ''; }
    renderToday();
    updateReviewBadge();
    scrollTop();
  }

  /* ---------- 영어 풀이 화면 (단어 · 소리·글자 · 첫소리 · 문장 공용) ---------- */
  function enQType(q){ return (q && q.type) || 'word'; }
  function enQuestionAnswer(q){
    var t = enQType(q);
    if (t === 'gpc') return q.letter;
    if (t === 'first') return q.cue;
    if (t === 'sent') return q.answer;
    if (t === 'hw') return q.target;
    return q.target;
  }
  function enPlayQuestion(q, opts){
    if (!q) return false;
    var t = enQType(q);
    if (t === 'gpc'){
      if (q.stage === 'E0') return enPlayLetter(q.letter, opts);
      return enPlayPhoneme(q.letter, opts, q.stage);
    }
    if (t === 'first') return enPlayLetter(q.letter, opts);
    if (t === 'sent') return enPlaySentence(q.sid, opts, q.stage);
    if (t === 'hw') return enPlayWord(q.target, opts, 'HW');
    return enPlayWord(q.target, opts, q.stage);
  }
  function enQPrompt(q){
    var t = enQType(q);
    if (t === 'gpc') return (q && (q.stage === 'E4' || q.stage === 'E5' || q.stage === 'E6')) ? '소리를 듣고, 맞는 글자를 골라 봐!' : '첫소리를 듣고, 맞는 글자를 골라 봐!';
    if (t === 'first') return '글자의 소리를 듣고, 맞는 낱말을 골라 봐!';
    if (t === 'sent') return '문장을 듣고, 빈칸에 들어갈 낱말을 골라 봐!';
    if (t === 'hw') return '소리를 듣고, 맞는 낱말의 철자를 골라 봐!';
    return '소리를 듣고, 맞는 철자를 골라 봐!';
  }
  function enGpcChoiceText(q, ch){
    if (q && q.stage === 'E0') return String(ch).toUpperCase() + String(ch);
    return ch;
  }

  function renderEnQuestion(){
    var r = state.enRound;
    if (!r) return;
    r.locked = false;
    var item = r.qs[r.i];
    var total = r.qs.length;
    var qt = enQType(item);
    var st = enStageData(item.stage) || EN || { slowRate: 0.75 };
    $('en-play-count').textContent = (r.i + 1) + ' / ' + total;
    if ($('en-play-chip')) $('en-play-chip').textContent = r.chip || 'E1';
    $('en-progress-fill').style.width = (r.i / total * 100) + '%';
    var bar = $('en-progress');
    bar.setAttribute('aria-valuemax', String(total));
    bar.setAttribute('aria-valuenow', String(r.i));
    if ($('en-prompt')) $('en-prompt').textContent = enQPrompt(item);

    var ttsBtn = enHasEnVoice() ? '<button type="button" class="en-tts-mini" id="en-tts-btn">기기 음성(비교)</button>' : '';
    var stageInner = '';
    if (qt === 'sent') stageInner += '<p class="en-sent-text" id="en-sent-text">' + sentenceHtml(item.display) + '</p>';
    if (qt === 'first') stageInner += '<div class="en-first-card" id="en-first-card"><span class="en-first-letter">' + esc(String(item.letter).toUpperCase() + ' ' + item.letter) + '</span><span class="en-first-note">이 글자로 시작하는 낱말은?</span></div>';
    if (qt === 'hw') stageInner += '<div class="en-hw-qcard" id="en-hw-qcard"><span class="en-hw-qbadge">♥ ' + esc(item.levelName || '하트워드') + ' 하트워드</span><span class="en-first-note">들은 낱말의 철자를 골라 봐요</span></div>';
    var hint = qt === 'gpc' ? ((item.stage === 'E4' || item.stage === 'E5' || item.stage === 'E6') ? '가운데 소리를 귀 기울여 듣고, 맞는 글자를 골라 보세요' : '첫소리를 귀 기울여 듣고, 맞는 글자를 골라 보세요') :
               qt === 'first' ? '글자를 보고, 그 소리를 귀 기울여 들어서 맞는 낱말을 골라 보세요' :
               qt === 'sent' ? '문장을 듣고, 빈칸에 들어갈 낱말을 골라 보세요' :
               qt === 'hw' ? '하트워드 소리를 듣고, 맞는 철자를 골라 보세요' :
               '소리를 귀 기울여 듣고, 맞는 철자를 골라 보세요';
    $('en-stage').innerHTML =
      '<div class="en-stage clay" id="en-frame">' +
        stageInner +
        '<div class="en-stage-btns">' +
          '<button type="button" class="en-speaker-btn" id="en-play-word" aria-label="소리 다시 듣기">' + ICON_SPEAKER + '<span>다시 듣기</span></button>' +
          '<button type="button" class="en-slow" id="en-play-slow">느리게 ' + (st.slowRate || 0.75) + 'x</button>' +
        '</div>' +
        '<p class="en-stage-hint">' + hint + '</p>' +
        ttsBtn +
      '</div>';
    $('en-play-word').onclick = function(){ enPlayQuestion(item, { slow: false }); };
    if ($('en-play-slow')) $('en-play-slow').onclick = function(){ enPlayQuestion(item, { slow: true }); };
    if ($('en-tts-btn')) $('en-tts-btn').onclick = function(){
      var tt = qt === 'gpc' || qt === 'first' ? item.cue : (qt === 'sent' ? item.sentence : item.target);
      enSpeakTTS(tt);
    };

    var box = $('en-choices');
    box.innerHTML = '';
    for (var i = 0; i < item.choices.length; i++){
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'choice en-choice clay' + (qt === 'gpc' ? ' en-gpc-choice' : '') + (qt === 'first' ? ' en-first-choice' : '') + (qt === 'hw' ? ' en-hw-choice' : '');
      var w = document.createElement('span');
      w.className = 'en-choice-word' + (qt === 'gpc' ? ' en-gpc-letter' : '');
      w.textContent = qt === 'gpc' ? enGpcChoiceText(item, item.choices[i]) : item.choices[i];
      var ic = document.createElement('span');
      ic.className = 'choice-icon';
      ic.setAttribute('aria-hidden', 'true');
      b.appendChild(w);
      b.appendChild(ic);
      (function(idx){
        b.addEventListener('click', function(){ chooseEnAnswer(idx); });
      })(i);
      box.appendChild(b);
    }

    var fb = $('en-feedback');
    fb.className = 'feedback';
    fb.innerHTML = '';
    var nb = $('next-bar');
    if (nb){ nb.hidden = true; nb.innerHTML = ''; }

    // 문제를 열자마자 한 번 들려준다 (직전 탭이 사용자 제스처라 iPhone에서도 재생 가능).
    enPlayQuestion(item, { slow: false });
  }

  function popEn(ok){
    var pf = $('en-frame');
    if (!pf) return;
    pf.classList.remove('pop', 'wobble');
    void pf.offsetWidth;
    pf.classList.add(ok ? 'pop' : 'wobble');
  }

  // 단어 글자 카드: 초점 글자(모음·자음·디그래프)만 색으로 강조 — 모음이면 모음 색, 디그래프면 보라, 자음이면 회색
  function enWordHtml(word, focusIdx, big, focusKind, focusLen){
    focusLen = focusLen || (focusKind === 'digraph' ? 2 : 1);
    if (focusIdx < 0 || focusKind === 'contrast'){ focusIdx = -1; }
    var out = '<span class="en-word' + (big ? ' is-big' : '') + '">';
    var i = 0;
    while (i < word.length){
      var ch = word.charAt(i);
      if (focusIdx >= 0 && i >= focusIdx && i < focusIdx + focusLen){
        var chunk = word.slice(i, focusIdx + focusLen);
        var cls;
        if (focusKind === 'vowel' && EN.vowelGuide && EN.vowelGuide[ch]) cls = 'v-' + ch;
        else if (focusKind === 'digraph') cls = 'd-focus';
        else cls = 'c-focus';
        out += '<span class="en-focus ' + cls + '">' + esc(chunk) + '</span>';
        i = focusIdx + focusLen;
      } else {
        out += '<span class="en-plain">' + esc(ch) + '</span>';
        i += 1;
      }
    }
    return out + '</span>';
  }

  // 문장 전체에서 정답 낱말만 색으로 강조 (문장 피드백용)
  function enSentWithAnswerHtml(item){
    var toks = String(item.sentence).split(' ');
    var out = '';
    for (var i = 0; i < toks.length; i++){
      if (i) out += ' ';
      var tk = toks[i];
      var bare = tk.replace(/[.]/g, '');
      if (bare === item.answer){
        var wi = enWordInfo(item.answer) || {};
        var v = wi.vowel || '';
        out += '<span class="en-focus' + (v ? (' v-' + v) : '') + '">' + esc(bare) + '</span>' + esc(tk.slice(bare.length));
      } else {
        out += esc(tk);
      }
    }
    return out;
  }

  // cue 단어에서 해당 글자(패턴 조각)를 소리 색으로 강조 — E4 매직 E는 모음 + 무음 e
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

  function chooseEnAnswer(index){
    var r = state.enRound;
    if (!r || r.locked) return;
    var item = r.qs[r.i];
    if (index < 0 || index >= item.choices.length) return;
    r.locked = true;
    var qt = enQType(item);
    var picked = item.choices[index];
    var answer = enQuestionAnswer(item);
    var ok = (picked === answer);
    playSound(ok ? 'correct' : 'wrong');
    var btns = $('en-choices').children;
    for (var i = 0; i < btns.length; i++){
      var b = btns[i];
      b.disabled = true;
      var w = item.choices[i];
      var icon = b.querySelector('.choice-icon');
      if (w === answer){ b.classList.add('is-correct'); if (icon) icon.innerHTML = ICON_CHECK; }
      if (i === index && !ok){ b.classList.add('is-wrong'); if (icon) icon.innerHTML = ICON_CROSS; }
    }
    var total = r.qs.length;
    $('en-progress-fill').style.width = ((r.i + 1) / total * 100) + '%';
    $('en-progress').setAttribute('aria-valuenow', String(r.i + 1));
    var cardId;
    if (qt === 'gpc') cardId = (item.stage === 'E0') ? ('en:l:' + item.letter) : ('en:gpc:' + item.letter);
    else if (qt === 'first') cardId = 'en:l:' + item.letter;
    else if (qt === 'sent') cardId = 'en:s:' + item.sid;
    else if (qt === 'hw') cardId = 'en:hw:' + item.target;
    else cardId = 'en:w:' + item.target;
    enRecordCard(cardId, ok);
    r.results.push({ type: qt, target: answer, skill: item.skill, ok: ok });
    if (ok){ r.score++; popEn(true); fireBurst(); }
    else { r.mistakes.push(item); popEn(false); }
    showEnFeedback(ok, item, picked);
    updateReviewBadge();
  }

  function enFeedbackActions(item, qt){
    var st = enStageData(item.stage) || EN || { slowRate: 0.75 };
    var actions = '<button type="button" class="en-replay" id="en-replay">' + ICON_SPEAKER + '<span>다시 듣기</span></button>' +
      '<button type="button" class="en-slow" id="en-replay-slow">느리게 ' + (st.slowRate || 0.75) + 'x</button>';
    if (enHasEnVoice()) actions += '<button type="button" class="en-replay-tts" id="en-replay-tts">기기 음성(비교)</button>';
    return actions;
  }

  function showEnFeedback(ok, item, picked){
    var fb = $('en-feedback');
    var r = state.enRound;
    var last = (r.i === r.qs.length - 1);
    var nextLabel = last ? '결과 보기' : '다음 문제';
    var qt = enQType(item);
    var answer = enQuestionAnswer(item);
    var html = '';

    if (qt === 'gpc'){
      var isV = !!EN.vowelGuide[item.letter];
      var isE0 = (item.stage === 'E0');
      var letterDisp = isE0 ? (String(item.letter).toUpperCase() + ' ' + item.letter) : item.letter;
      var cls = isE0 ? (isV ? ('v-' + item.letter) : 'c-focus') : (isV ? ('v-' + item.letter) : 'c-focus');
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(letterDisp) + '</strong> — ' + esc(item.ipa) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(letterDisp) + '</strong> — ' + esc(item.ipa) + '</div>';
      html += '<div class="en-fb-word"><span class="en-word is-big"><span class="en-focus ' + cls + '">' + esc(letterDisp) + '</span></span>' +
        '<span class="en-fb-ipa">' + esc(item.ipa) + '</span><span class="en-fb-ko">' + esc(item.hint) + ' 소리</span></div>';
      html += '<div class="en-cue-row"><span class="en-cue-word">' + enCueHtml(item.cue, item.cuePos, item.letter) + '</span><span class="en-res-ko">' + esc(item.cueKo) + ' · ' + (item.cuePos === 'end' ? '끝소리' : (item.cuePos === 'mid' ? '가운데 소리' : '첫소리')) + '</span></div>';
      html += '<div><span class="fb-rule">' + esc(letterDisp) + enJosa(item.letter) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 ' + (item.cuePos === 'end' ? '마지막' : (item.cuePos === 'mid' ? '가운데' : '첫')) + '소리에서 들어 봤어요!</span></div>';
      html += '<p class="fb-tip">' + esc(item.desc) + (ok ? '' : (' 고른 ' + esc(isE0 ? (String(picked).toUpperCase() + ' ' + picked) : picked) + '의 소리와 비교해 보세요.')) + '</p>';
    } else if (qt === 'first'){
      var L = item.letter;
      var up = String(L).toUpperCase() + ' ' + L;
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.cue) + '</strong> — ' + esc(item.cueKo) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.cue) + '</strong> — ' + esc(item.cueKo) + '</div>';
      html += '<div class="en-fb-word"><span class="en-cue-word">' + enCueHtml(item.cue, item.cuePos, item.letter) + '</span>' +
        '<span class="en-fb-ipa">' + esc(item.ipa) + '</span><span class="en-fb-ko">' + esc(item.hint) + ' 소리</span></div>';
      html += '<div><span class="fb-rule">' + esc(up) + enJosa(L) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 ' + (item.cuePos === 'end' ? '마지막' : '첫') + '소리에서 들어 봤어요!</span></div>';
      html += '<p class="fb-tip">' + esc(item.desc) + (ok ? '' : (' 고른 ' + esc(picked) + '과 소리를 비교해 보세요.')) + '</p>';
    } else if (qt === 'sent'){
      var tw = enWordInfo(item.answer) || { ko: '', ipa: '' };
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.answer) + '</strong> — ' + esc(tw.ko) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.answer) + '</strong> — ' + esc(tw.ko) + '</div>';
      html += '<p class="en-sent-fb">' + enSentWithAnswerHtml(item) + '</p>';
      html += '<div class="en-fb-word"><span class="en-fb-ipa">' + esc(tw.ipa) + '</span><span class="en-fb-ko">' + esc(item.ko) + '</span></div>';
      html += '<div><span class="fb-rule">빈칸에는 <strong>' + esc(item.answer) + '</strong> — ' + esc(tw.ko) + ' (' + esc(tw.ipa) + '). 문장을 천천히 다시 들어 봐요!</span></div>';
      html += '<p class="fb-tip">' + (ok ? '문장 속에서 낱말을 잘 찾았어요!' : ('고른 ' + esc(picked) + ' 대신 ' + esc(item.answer) + enJosa(item.answer.slice(-1)) + ' 들어가야 문장이 자연스러워요.')) + '</p>';
    } else if (qt === 'hw') {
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
        '<span class="en-fb-ko">' + esc(tw2.ko) + '</span></div>';
      var src = enImgSrc(tw2.img);
      if (src){
        html += '<div class="en-fb-pic-wrap"><img class="en-fb-pic" src="' + src + '" alt="' + esc(tw2.ko) + '" width="108" height="108"></div>';
      }
      html += '<div><span class="fb-rule">' + esc(item.rule) + '</span></div>';
      var guide;
      if (wiPat){
        var pg = enPatternGuide(tw2.pkey);
        guide = (pg && pg.desc) ? pg.desc : '소리를 한 번 더 들어 보며 패턴을 기억해 봐요.';
        if (!ok && tw2.ko) guide += ' ' + tw2.ko + ' — ' + item.target + '.';
      } else if (item.kind === 'contrast' || focusKind === 'contrast'){
        guide = '두 낱말을 한 번 더 들어 보며 소리의 차이를 비교해 봐요.';
      } else if (focusKind === 'digraph'){
        var da = enDigraphGuide(item.target.substr(item.diff, focusLen)) || { ipa: '', hint: '' };
        var db = enDigraphGuide(item.other.substr(item.diff, focusLen)) || { ipa: '', hint: '' };
        var posName = (item.diff === 0) ? '첫소리' : '가운데 소리';
        var pickedChunk = picked.substr(item.diff, focusLen);
        var dp = enDigraphGuide(pickedChunk) || { ipa: '', hint: '' };
        guide = posName + ' ' + item.target.substr(item.diff, focusLen) + '는 ' + da.ipa + ' (' + da.hint + '), ' +
          item.other.substr(item.diff, focusLen) + '는 ' + db.ipa + ' (' + db.hint + ') — ' +
          (ok ? '잘 들었어요!' : (picked + '의 ' + posName + ' ' + pickedChunk + '는 ' + dp.ipa + '예요.'));
      } else if (focusKind === 'vowel' && vg[fch]){
        guide = '가운데 ' + fch + '는 ' + vg[fch].ipa + ' (' + vg[fch].hint + ') 소리 · ' + vg[fch].desc + '.';
        if (!ok && vg[och]) guide += ' 고른 ' + picked + '의 ' + och + '는 ' + vg[och].ipa + ' (' + vg[och].hint + ').';
      } else {
        var cg = EN.consonantGuide || {};
        var posName2 = (item.diff === 0) ? '첫소리' : '끝소리';
        var gf = cg[fch] || { ipa: '/' + fch + '/', hint: '' };
        var go = cg[och] || { ipa: '/' + och + '/', hint: '' };
        guide = posName2 + ' ' + fch + enJosa(fch) + ' ' + gf.ipa + (gf.hint ? (' (' + gf.hint + ')') : '') + ', ' +
          och + enJosa(och) + ' ' + go.ipa + (go.hint ? (' (' + go.hint + ')') : '') + ' — ' +
          (ok ? '잘 들었어요!' : (picked + '의 ' + posName2 + picked.charAt(item.diff) + enJosa(picked.charAt(item.diff)) + ' ' + ((cg[picked.charAt(item.diff)] || {}).ipa || '') + '예요.'));
      }
      html += '<p class="fb-tip">' + esc(guide) + '</p>';
    }

    html += '<div class="en-fb-actions">' + enFeedbackActions(item, qt) + '</div>';
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = html;
    if ($('en-replay')) $('en-replay').onclick = function(){ enPlayQuestion(item, { slow: false }); };
    if ($('en-replay-slow')) $('en-replay-slow').onclick = function(){ enPlayQuestion(item, { slow: true }); };
    if ($('en-replay-tts')) $('en-replay-tts').onclick = function(){
      enSpeakTTS(qt === 'gpc' || qt === 'first' ? item.cue : (qt === 'sent' ? item.sentence : item.target));
    };
    var nb = $('next-bar');
    if (nb){
      nb.innerHTML = '<button type="button" class="btn-primary fb-next" id="btn-next">' + nextLabel + ' →</button>';
      nb.hidden = false;
      $('btn-next').addEventListener('click', enNextQuestion);
    }
  }

  function enNextQuestion(){
    var r = state.enRound;
    if (!r) return;
    r.i++;
    if (r.i >= r.qs.length){ finishEnRound(); return; }
    renderEnQuestion();
    scrollTop();
  }

  function finishEnRound(){
    var r = state.enRound;
    if (!r || r.done) return;
    r.done = true;
    var total = r.qs.length;
    var score = r.score;
    enSaveRoundStats(r);
    addHistory({ mode: 'en-' + r.mode, sub: 'en', stage: r.stage || 'E1', score: score, total: total });
    touchStreak();
    var res = { mode: r.mode, chip: r.chip, stage: r.stage || 'E1', hwLevel: r.hwLevel || null, score: score, total: total, mistakes: r.mistakes.slice() };
    state.enResult = res;
    state.enRound = null;
    enStopAll();
    updateReviewBadge();
    playSound('finish');
    renderEnResult();
    showEnScreen('result');
    scrollTop();
    fireRain();
  }

  function renderEnResult(){
    var res = state.enResult;
    var box = $('en-result');
    if (!res) return;
    var pct = res.total ? Math.round(res.score / res.total * 100) : 0;
    var title;
    if (res.total > 0 && res.score === res.total) title = '완벽해요! 파닉스 천재!';
    else if (pct >= 80) title = '정말 잘했어요!';
    else if (pct >= 60) title = '잘 들었어요!';
    else title = '한 번 더 들어 볼까요?';
    var pips = '';
    for (var i = 0; i < res.total; i++) pips += '<span class="pip' + (i < res.score ? ' is-on' : '') + '"></span>';
    var detail = '';
    var missHead = (res.mode === 'gpc') ? '이번에 틀린 소리·글자' : (res.mode === 'sent' ? '이번에 틀린 문장' : (res.mode === 'first' ? '이번에 틀린 낱말' : (res.mode === 'hw' ? '이번에 틀린 하트워드' : '이번에 틀린 단어')));
    if (res.mistakes.length){
      var rows = '';
      for (var m = 0; m < res.mistakes.length; m++){
        var it = res.mistakes[m];
        var mt = enQType(it);
        if (mt === 'gpc'){
          var isE0 = (it.stage === 'E0');
          var isV2 = !!EN.vowelGuide[it.letter];
          var ld = isE0 ? (String(it.letter).toUpperCase() + ' ' + it.letter) : it.letter;
          rows += '<div class="res-mist">' +
            '<div class="en-res-word"><span class="en-word"><span class="en-focus ' + (isV2 ? ('v-' + it.letter) : 'c-focus') + '">' + esc(ld) + '</span></span>' +
            '<span class="en-res-ko">' + esc(it.ipa) + ' · ' + esc(it.cue) + ' (' + esc(it.cueKo) + ')</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else if (mt === 'first'){
          rows += '<div class="res-mist">' +
            '<div class="en-res-word">' + enCueHtml(it.cue, it.cuePos) +
            '<span class="en-res-ko">' + esc(it.ipa) + ' · ' + esc(it.cueKo) + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else if (mt === 'sent'){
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
        }
      }
      detail = '<div class="res-box"><h3>' + missHead + '</h3>' + rows + '</div>';
    } else {
      detail = '<p class="res-perfect">틀린 문제가 하나도 없어요!</p>';
    }
    var actions = '';
    if (res.mistakes.length) actions += '<button type="button" class="btn-primary" id="enres-mistakes">틀린 문제 다시 풀기 (' + Math.min(10, res.mistakes.length) + '문제)</button>';
    actions += '<button type="button" class="btn-2" id="enres-retry">한 번 더 풀기</button>';
    actions += '<button type="button" class="btn-2" id="enres-home">영어 홈으로</button>';
    actions += '<button type="button" class="btn-2" id="enres-hub">과목 고르기</button>';
    box.innerHTML =
      '<div class="result-wrap">' +
        '<div class="result-card clay">' +
          '<span class="chip en-chip-b0">' + esc(res.chip || 'E1') + '</span>' +
          '<div class="score-medal" aria-label="' + res.total + '문제 중 ' + res.score + '문제 정답"><span class="score-big">' + res.score + '</span><span class="score-total">/ ' + res.total + '</span></div>' +
          '<div class="pips" aria-hidden="true">' + pips + '</div>' +
          '<h2 class="result-title">' + title + '</h2>' +
          '<p class="result-sub">정답률 ' + pct + '%</p>' +
          detail +
        '</div>' +
        '<div class="result-actions">' + actions + '</div>' +
      '</div>';
    if ($('enres-mistakes')) $('enres-mistakes').onclick = function(){ startEnMistakes(res); };
    $('enres-retry').onclick = function(){
      var stg = res.stage || 'E1';
      if (res.mode === 'gpc'){ if (stg === 'E0') startEnE0GpcRound(); else startEnGpcRound(stg); }
      else if (res.mode === 'first') startEnE0FirstRound();
      else if (res.mode === 'sent') startEnSentRound(stg);
      else if (res.mode === 'hw') startEnHwRound(res.hwLevel || null);
      else if (res.mode === 'review'){ if (enDueItems().length) startEnReview(); else startEnWordRound((stg === 'MIX' || stg === 'HW') ? 'E1' : stg); }
      else startEnWordRound(stg);
    };
    $('enres-home').onclick = function(){ state.enResult = null; state.enScreen = null; state.subject = 'en'; renderToday(); syncScreens(); scrollTop(); };
    $('enres-hub').onclick = function(){ state.enResult = null; state.enScreen = null; state.subject = null; renderToday(); syncScreens(); scrollTop(); };
  }

  /* ---------- 복습 탭: 영어 SRS 묶음 ---------- */
  function enCardShortLabel(info){
    if (!info) return '영어';
    if (info.type === 'letter'){ var L = enFindLetter(info.key); return L ? (String(info.key).toUpperCase() + ' ' + info.key) : info.key; }
    if (info.type === 'word') return info.key;
    if (info.type === 'hw') return info.key;
    if (info.type === 'gpc'){ var ph = enFindPhoneme(info.key); return ph ? (ph.ph.letter + ' ' + ph.ph.ipa) : info.key; }
    var sf = enFindSentence(info.key);
    return sf ? ('문장 ' + sf.s.no) : info.key;
  }

  function enSrsCardHtml(it, now){
    var info = it.info;
    var title, sub, chipLabel, pic, titleRaw = null;
    if (info.type === 'letter'){
      var L = enFindLetter(info.key);
      var up = String(info.key).toUpperCase();
      title = up + ' ' + info.key;
      sub = L.ipa + ' · ' + L.cue + '(' + L.cueKo + ') ' + (L.cuePos === 'end' ? '끝소리' : '첫소리');
      chipLabel = '알파벳';
      pic = '<div class="srs-pic"><span class="srs-ctx en-ctx-tile">' + esc(up + info.key) + '</span></div>';
    } else if (info.type === 'word'){
      var w = enWordInfo(info.key) || {};
      title = info.key;
      sub = w.ko + ' ' + w.ipa;
      chipLabel = (info.stage || 'E1') + ' 낱말';
      var src = enImgSrc(w.img);
      pic = src ? '<div class="srs-pic"><img src="' + src + '" alt="' + esc(w.ko) + '" width="360" height="360"></div>'
                : '<div class="srs-pic"><span class="srs-ctx en-ctx-tile">' + esc(info.key) + '</span></div>';
    } else if (info.type === 'gpc'){
      var f = enFindPhoneme(info.key);
      var ph = f.ph;
      title = ph.letter + ' ' + ph.ipa;
      sub = ph.cue + '(' + ph.cueKo + ') ' + (ph.cuePos === 'end' ? '끝소리' : '첫소리');
      chipLabel = (f.stage || 'E1') + ' 소리·글자';
      pic = '<div class="srs-pic"><span class="srs-ctx en-ctx-tile">' + esc(ph.letter) + '</span></div>';
    } else if (info.type === 'hw'){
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
    }
    var statusCls = it.card.due <= now ? ' is-due' : '';
    var masterBtn = (it.card.box === 5 && it.card.manual)
      ? ''
      : '<button type="button" class="master-btn clay" data-en-master="' + esc(it.id) + '">' + ICON_CHECK + ' 이제 알아요</button>';
    return '<article class="srs-card clay en-srs-card">' +
      pic +
      '<div class="srs-body">' +
        '<div class="srs-words"><span class="en-srs-title">' + (titleRaw !== null ? titleRaw : esc(title)) + '</span></div>' +
        '<span class="srs-rule">' + esc(sub) + '</span>' +
        '<p class="srs-status' + statusCls + '">' + esc(enCardStatusText(it.card, now)) + '</p>' +
      '</div>' +
      '<div class="srs-foot">' +
        '<span class="chip en-chip-b0">' + chipLabel + '</span>' +
        masterBtn +
      '</div>' +
    '</article>';
  }

  function enReviewHtml(enCards, enDue, now){
    if (!EN) return '';
    var ids = Object.keys(enCards);
    var learning = 0, master = 0, learnList = [];
    var perStage = { E0: 0, E1: 0, E2: 0, E3: 0, E4: 0, E5: 0, E6: 0, HW: 0 };
    for (var i = 0; i < ids.length; i++){
      var c = enCards[ids[i]];
      if (c.box === 5) master++;
      else {
        learning++;
        if (c.due > now){
          var info = enParseCardId(ids[i]);
          if (info) learnList.push({ id: ids[i], card: c, info: info });
        }
      }
      var pi = enParseCardId(ids[i]);
      if (pi && perStage[pi.stage] !== undefined) perStage[pi.stage]++;
    }
    learnList.sort(function(a, b){ return a.card.due - b.card.due; });
    var dueN = enDue.length;
    var roundN = Math.min(EN.reviewMax || 10, dueN);
    var dueHTML = dueN
      ? enDue.slice(0, 40).map(function(it){ return enSrsCardHtml(it, now); }).join('')
      : '<p class="srs-empty-note">영어 복습할 카드는 아직 없어요. 영어를 풀면 낱말·소리·문장마다 복습 상자가 생겨요.</p>';
    var learnHTML = learnList.length
      ? '<div class="srs-grid">' + learnList.slice(0, 40).map(function(it){ return enSrsCardHtml(it, now); }).join('') + '</div>'
      : '';
    var sub = dueN > 0
      ? '맞히면 다음 복습 날짜가 점점 멀어져요 (1일 → 3일 → 7일 → 14일 → 30일). 틀리면 오늘 다시 만나요.'
      : '영어는 지금 복습할 카드가 없어요. 새 낱말은 오늘 화면의 영어에서 골라 보세요.';
    return '<section class="ma-srs-group en-srs-group" id="en-review-block">' +
      '<div class="ma-srs-head"><h2 class="page-title">영어 복습</h2><span class="count-pill ma-count en-count">' + ids.length + '개 카드</span></div>' +
      '<p class="ma-srs-meta">익히는 중 ' + learning + '개 · 마스터 ' + master + '개 · 지금 복습 ' + dueN + '개</p>' +
      '<p class="ma-srs-meta en-srs-stages">E0 ' + perStage.E0 + ' · E1 ' + perStage.E1 + ' · E2 ' + perStage.E2 + ' · E3 ' + perStage.E3 + ' · E4 ' + perStage.E4 + ' · E5 ' + perStage.E5 + ' · E6 ' + perStage.E6 + ' · 하트 ' + perStage.HW + ' 카드</p>' +
      '<div class="review-cta clay">' +
        '<div class="review-cta-text"><strong>' + (dueN > 0 ? '지금 복습할 영어 카드가 ' + dueN + '개 있어요' : '지금 복습할 영어 카드가 없어요') + '</strong><span>' + sub + '</span></div>' +
        '<button type="button" class="btn-primary" id="btn-en-review-all"' + (dueN === 0 ? ' disabled' : '') + '>영어 복습 시작하기' + (dueN > 0 ? ' (' + roundN + '문제)' : '') + '</button>' +
      '</div>' +
      '<div class="srs-grid">' + dueHTML + '</div>' +
      (learnHTML ? ('<h4 class="ma-srs-sub">익히는 중 (곧 다시 봐요) <span class="srs-n">' + learnList.length + '개</span></h4>' + learnHTML) : '') +
    '</section>';
  }

  function bindEnReview(box){
    var btn = $('btn-en-review-all');
    if (btn) btn.onclick = startEnReview;
    var mbs = box.querySelectorAll('[data-en-master]');
    for (var i = 0; i < mbs.length; i++){
      mbs[i].onclick = function(){ enMasterCard(this.getAttribute('data-en-master')); };
    }
  }

  function enMasterCard(cardId){
    if (!EN) return;
    var info = enParseCardId(cardId);
    if (!info) return;
    var rawBefore = null;
    try { rawBefore = localStorage.getItem(KEY_EN_CARD + cardId); } catch (e) {}
    var cur = normalizeCard(readJSON(KEY_EN_CARD + cardId)) || { box: 0, due: 0, wrongCount: 0, okCount: 0, last: 0, manual: false };
    var now = Date.now();
    try {
      localStorage.setItem(KEY_EN_CARD + cardId, JSON.stringify({ box: 5, due: now + INTERVALS[5] * DAY_MS, wrongCount: cur.wrongCount || 0, okCount: cur.okCount || 0, last: now, manual: true }));
    } catch (e) {}
    updateReviewBadge();
    renderReview();
    showToast("'" + enCardShortLabel(info) + "'를 「이제 알아요」로 옮겼어요 · 30일 뒤 다시 봐요", function(){
      try {
        if (rawBefore === null) localStorage.removeItem(KEY_EN_CARD + cardId);
        else localStorage.setItem(KEY_EN_CARD + cardId, rawBefore);
      } catch (e) {}
      updateReviewBadge();
      if (state.tab === 'review') renderReview();
      else if (state.tab === 'records') renderRecords();
      else if (state.tab === 'today' && state.screen === 'home') renderToday();
    });
  }

  /* ---------- 기록 탭: 영어 부모 요약 ---------- */
  function enModeLabel(mode){
    if (mode === 'en-gpc') return '소리·글자';
    if (mode === 'en-sent') return '짧은 문장';
    if (mode === 'en-first') return '첫소리 찾기';
    if (mode === 'en-review') return '영어 복습';
    if (mode === 'en-hw') return '하트워드';
    return '단어 듣기';
  }
  function enHistChip(it){
    var stg = (it.stage && it.stage !== 'MIX') ? (it.stage + ' ') : '';
    return stg + enModeLabel(it.mode);
  }

  function enRecordsHtml(st, cards, hist, now){
    if (!EN) return '';
    var counts = enAllCounts();
    var totalCards = counts.total;
    var mastered = 0, learning = 0, dueN = 0;
    var perStage = {};
    for (var gi = 0; gi < EN_GROUP_ORDER.length; gi++){
      var gid = EN_GROUP_ORDER[gi];
      perStage[gid] = { m: 0, t: enGroupTotal(gid) };
    }
    for (var id in cards){
      if (!Object.prototype.hasOwnProperty.call(cards, id)) continue;
      var c = cards[id];
      var ci = enParseCardId(id);
      if (c.box === 5){ mastered++; if (ci && perStage[ci.stage]) perStage[ci.stage].m++; }
      else learning++;
      if (c.due <= now) dueN++;
    }
    var masterPct = totalCards ? Math.round(mastered / totalCards * 100) : 0;
    var accPct = st.answered ? Math.round(st.correct / st.answered * 100) : 0;

    var weakList = [];
    for (var sk in st.bySkill){
      if (!Object.prototype.hasOwnProperty.call(st.bySkill, sk)) continue;
      var b = st.bySkill[sk];
      if (!b || !b.a) continue;
      weakList.push({ skill: sk, a: b.a, c: b.c, acc: b.c / b.a, label: enSkillLabel(sk) });
    }
    weakList.sort(function(x, y){ return (x.acc - y.acc) || (y.a - x.a); });
    var weakHtml = '';
    if (!weakList.length){
      weakHtml = '<p class="ma-weak-none">아직 영어 기록이 없어요. 영어 한 판을 풀고 나면 아이가 많이 헷갈리는 소리·쌍을 알려 드려요.</p>';
    } else {
      for (var wi = 0; wi < Math.min(2, weakList.length); wi++){
        var x = weakList[wi];
        var xp = Math.round(x.acc * 100);
        weakHtml += '<div class="ma-weak-row en-weak-row">' +
          '<div class="ma-weak-info"><span class="en-weak-name">' + (wi + 1) + '. ' + esc(x.label) + ' <span class="ma-err-count">정답률 ' + xp + '%</span></span>' +
          '<span class="en-weak-desc">정답률 ' + xp + '% (' + x.c + '/' + x.a + ') · 이 소리·쌍을 귀로 다시 비교해 봐요</span></div>' +
        '</div>';
      }
      weakHtml += '<p class="ma-rec-line en-rec-line">추천: ‘' + esc(weakList[0].label) + '’ 활동을 한 판 더 들어 보세요.</p>';
    }

    var stageRows = '';
    for (var sri = 0; sri < EN_GROUP_ORDER.length; sri++){
      var sc = EN_GROUP_ORDER[sri];
      var ps = perStage[sc];
      var sp = ps.t ? Math.round(ps.m / ps.t * 100) : 0;
      stageRows += '<div class="en-stage-row"><span class="en-stage-row-id">' + (sc === 'HW' ? '♥' : sc) + '</span>' +
        '<span class="en-stage-row-bar' + (sc === 'HW' ? ' is-hw' : '') + '"><i style="width:' + sp + '%"></i></span>' +
        '<span class="en-stage-row-n">' + ps.m + ' / ' + ps.t + ' (' + sp + '%)</span></div>';
    }

    var enHist = [];
    for (var h = 0; h < hist.length; h++) if (hist[h].sub === 'en') enHist.push(hist[h]);
    enHist = enHist.slice(0, HISTORY_SHOW);
    var histHtml = '';
    if (enHist.length){
      for (var q = 0; q < enHist.length; q++){
        var it = enHist[q];
        var d = new Date(it.t);
        var when = (d.getMonth() + 1) + '월 ' + d.getDate() + '일 ' + pad2(d.getHours()) + ':' + pad2(d.getMinutes());
        var hpct = it.total ? Math.round(it.score / it.total * 100) : 0;
        histHtml += '<li class="ma-hist-row en-hist-row"><div class="ma-hist-when"><span class="hist-time">' + when + '</span><span class="chip en-chip-b0">' + esc(enHistChip(it)) + '</span></div><div class="hist-score"><strong>' + it.score + ' / ' + it.total + '</strong><span>정답률 ' + hpct + '%</span></div></li>';
      }
    } else {
      histHtml = '<li class="ma-hist-empty">아직 영어 기록이 없어요. 영어 한 판을 풀어 보세요!</li>';
    }

    return '<div class="en-records-block" id="en-records-block">' +
      '<div class="parent-card clay en-parent-card">' +
        '<div class="parent-top">' +
          '<div class="ring en-ring" style="--pct:' + masterPct + '%" role="img" aria-label="영어 전체 마스터율 ' + masterPct + '%"><span class="ring-inner">' + masterPct + '%</span></div>' +
          '<div>' +
            '<strong>영어 파닉스 요약</strong>' +
            '<p>8트랙 카드 ' + totalCards + '개(알파벳 ' + counts.letters + ' · E1 ' + (counts.stages.E1 ? counts.stages.E1.total : 0) + ' · E2 ' + (counts.stages.E2 ? counts.stages.E2.total : 0) + ' · E3 ' + (counts.stages.E3 ? counts.stages.E3.total : 0) + ' · E4 ' + (counts.stages.E4 ? counts.stages.E4.total : 0) + ' · E5 ' + (counts.stages.E5 ? counts.stages.E5.total : 0) + ' · E6 ' + (counts.stages.E6 ? counts.stages.E6.total : 0) + ' · 하트 ' + counts.hw + ') 중 <b>' + mastered + '개</b>를 마스터했어요. 익히는 중 ' + learning + '개 · 오늘 복습 ' + dueN + '개.</p>' +
            '<div class="en-stage-rows">' + stageRows + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="ma-weak-box en-weak-box">' +
          '<h3>가장 많이 헷갈리는 영어 소리·쌍 TOP 2</h3>' +
          weakHtml +
        '</div>' +
      '</div>' +
      '<h3 class="section-title">영어 전체 학습</h3>' +
      '<div class="summary-card clay">' +
        '<div class="ma-stat-grid">' +
          '<div class="ma-stat en-stat"><strong>' + st.rounds + '</strong><span>푼 판</span></div>' +
          '<div class="ma-stat en-stat"><strong>' + st.answered + '</strong><span>푼 문제</span></div>' +
          '<div class="ma-stat en-stat"><strong>' + accPct + '%</strong><span>정답률</span></div>' +
        '</div>' +
      '</div>' +
      '<h3 class="section-title" style="margin-top:18px">영어 최근 기록 <span class="section-sub">최근 ' + HISTORY_SHOW + '판</span></h3>' +
      '<ul class="hist-list ma-hist-list en-hist-list">' + histHtml + '</ul>' +
    '</div>';
  }
