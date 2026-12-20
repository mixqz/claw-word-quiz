  /* ======================================================================
     Phase B-1 — 영어 파닉스 E1 완성
     - 소리·글자(음소 8) · 단어 듣기(30단어 · 최소대립쌍 27쌍) · 짧은 문장(5문장)
     - 오디오: en-sprite-e1.mp3 (Aoede, 단일 스프라이트 43클립) + 느리게 0.75x + 다시 듣기
     - 저장: cwen_card_* (en:w:/en:gpc:/en:s:) · cwen_stats · cwq_history_<ts> sub:'en'
       기존 국어·수학 키(cwq_*·cwma_*)의 이름·형식·값은 그대로 둔다.
     - 기기 Web Speech(en-US)는 비교용 버튼으로만 (영어 목소리가 있을 때만)
     ====================================================================== */

  var ICON_SPEAKER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 10v4h3l4 3V7L8 10H5z"/><path d="M15.5 9.2a4 4 0 0 1 0 5.6"/><path d="M17.8 6.9a7.4 7.4 0 0 1 0 10.2"/></svg>';

  var enAudioEl = null;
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

  function enAudio(){ if (!enAudioEl) enAudioEl = $('en-audio'); return enAudioEl; }
  function enClip(word){ return (EN && EN.words && EN.words[word]) || null; }
  function enPhoneme(letter){
    if (!EN || !EN.phonemes) return null;
    for (var i = 0; i < EN.phonemes.length; i++) if (EN.phonemes[i].letter === letter) return EN.phonemes[i];
    return null;
  }
  function enSentence(sid){
    if (!EN || !EN.sentences) return null;
    for (var i = 0; i < EN.sentences.length; i++) if (EN.sentences[i].id === sid) return EN.sentences[i];
    return null;
  }
  function enImgSrc(id){
    if (!id) return null;
    if (EN_IMG[id]) return EN_IMG[id];
    if (CWQ_IMG[id]) return CWQ_IMG[id];
    return null;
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
  function enPlaySpan(start, end, opts, tag){
    opts = opts || {};
    var el = enAudio();
    if (!el || typeof start !== 'number' || typeof end !== 'number') return false;
    var slow = !!opts.slow;
    var rate = slow ? ((EN && EN.slowRate) || 0.75) : 1;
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
    enLastPlay = { word: tag, start: start, end: end, rate: rate, ok: started, t: Date.now() };
    var dur = Math.max(0.2, (end - start) / rate);
    enPlayTimer = setTimeout(function(){
      if (token !== enPlayToken) return;
      try { el.pause(); } catch (e) {}
    }, Math.round(dur * 1000) + 70);
    return started;
  }

  function enPlayWord(word, opts){
    var clip = enClip(word);
    if (!clip) return false;
    return enPlaySpan(clip.start, clip.end, opts, word);
  }
  function enPlayPhoneme(letter, opts){
    var ph = enPhoneme(letter);
    if (!ph) return false;
    return enPlaySpan(ph.start, ph.end, opts, 'gpc:' + letter);
  }
  function enPlaySentence(sid, opts){
    var s = enSentence(sid);
    if (!s) return false;
    return enPlaySpan(s.start, s.end, opts, 'sent:' + sid);
  }

  // 연속 점프 테스트: cat → cot → pin → pen (한 번에 하나씩)
  function enPlayJump(list, opts){
    enStopAll();
    var i = 0;
    function step(){
      if (i >= list.length) return;
      var w = list[i++];
      enPlayWord(w, opts);
      var c = enClip(w);
      var rate = (opts && opts.slow) ? ((EN && EN.slowRate) || 0.75) : 1;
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

  function enDiagText(){
    var el = enAudio();
    var lines = [];
    var mp3 = '확인 불가';
    try { if (el && typeof el.canPlayType === 'function') mp3 = el.canPlayType('audio/mpeg') || '모름'; } catch (e) {}
    lines.push('Audio 요소: ' + (el ? '있음' : '없음') + ' · MP3 재생: ' + mp3);
    var dur = '';
    try { dur = (el && isFinite(el.duration)) ? (' · 길이 ' + Number(el.duration).toFixed(2) + 's') : ''; } catch (e) {}
    var nw = 0, nph = 0, ns = 0;
    if (EN){
      for (var w in EN.words) if (Object.prototype.hasOwnProperty.call(EN.words, w)) nw++;
      nph = EN.phonemes ? EN.phonemes.length : 0;
      ns = EN.sentences ? EN.sentences.length : 0;
    }
    lines.push('스프라이트: ' + (EN ? (EN.file + dur + ' · 단어 ' + nw + '개 · 음소 ' + nph + '개 · 문장 ' + ns + '개 · ' + EN.voice + ' · ' + EN.bitrateKbps + 'kbps') : '없음'));
    if (EN_HAS_TTS){
      var vs = enVoices();
      lines.push('Web Speech: 있음 · 영어 목소리 ' + vs.length + '개' + (vs.length ? (' (' + vs[0].name + ')') : ''));
    } else {
      lines.push('Web Speech: 없음 (이 기기의 WebView는 speechSynthesis를 노출하지 않아요)');
    }
    lines.push('지금 속도: ' + (enSlow ? ('느리게 ' + (EN ? EN.slowRate : 0.75) + 'x') : '보통 1.0x'));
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

  // 영어 SRS 카드 id: en:w:<word> · en:gpc:<letter> · en:s:<sid>
  function enParseCardId(id){
    if (!id) return null;
    if (id.indexOf('en:w:') === 0){
      var w = id.slice(5);
      if (EN && EN.words && EN.words[w]) return { type: 'word', key: w, id: id };
      return null;
    }
    if (id.indexOf('en:gpc:') === 0){
      var l = id.slice(7);
      if (enPhoneme(l)) return { type: 'gpc', key: l, id: id };
      return null;
    }
    if (id.indexOf('en:s:') === 0){
      var sid = id.slice(5);
      if (enSentence(sid)) return { type: 'sent', key: sid, id: id };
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

  /* ---------- 영어 홈 ---------- */
  var EN_ROADMAP = [
    { id: 'E0', name: '알파벳·음운', ex: 'sun · mat · pin' },
    { id: 'E1', name: '단모음 CVC', ex: 'cat · mat · pin · pot' },
    { id: 'E2', name: '단모음 u·e + 나머지 자음', ex: 'sun · bed · pig' },
    { id: 'E3', name: '이중자음·연속자음', ex: 'ship · frog' },
    { id: 'E4', name: 'Magic E (VCe)', ex: 'cake · kite' },
    { id: 'E5', name: 'R-controlled', ex: 'car · bird' },
    { id: 'E6', name: '모음팀·이중모음·묵음', ex: 'rain · night' }
  ];

  function enSetSpike(msg){
    enSpikeMsg = msg || '';
    var el = $('en-spike-msg');
    if (el) el.textContent = enSpikeMsg;
  }

  function renderEnHome(){
    if (!EN || !$('en-head')) return;
    var st = enStats();
    var acc = st.answered ? Math.round(st.correct / st.answered * 100) : 0;
    var nWords = 0;
    for (var w in EN.words) if (Object.prototype.hasOwnProperty.call(EN.words, w)) nWords++;
    var nPairs = EN.pairs.length;
    var nPh = EN.phonemes ? EN.phonemes.length : 0;
    var nSent = EN.sentences ? EN.sentences.length : 0;
    var enCards = readEnCards();
    var totalCards = nWords + nPh + nSent;
    var mastered = 0;
    for (var k in enCards) if (Object.prototype.hasOwnProperty.call(enCards, k) && enCards[k].box === 5) mastered++;
    var dueN = enDueItems(enCards).length;
    var pct = totalCards ? Math.round(mastered / totalCards * 100) : 0;
    var slowLabel = enSlow ? ('느리게 (' + EN.slowRate + 'x)') : '보통 (1.0x)';

    $('en-head').innerHTML =
      '<div class="en-head-card clay">' +
        '<div class="en-head-top">' +
          '<div><h2 class="en-head-title">영어 파닉스 <span class="chip en-pilot-chip">E1 완성 · ' + nWords + '단어</span></h2>' +
          '<p class="en-head-sub">단모음 a·i·o CVC · 소리·글자 ' + nPh + ' · 단어 ' + nWords + ' (최소대립쌍 ' + nPairs + '쌍) · 짧은 문장 ' + nSent + '</p></div>' +
        '</div>' +
        '<p class="en-head-meta">' + (st.answered ? ('지금까지 ' + st.rounds + '판 · ' + st.answered + '문제 · 정답률 ' + acc + '% · E1 마스터 ' + mastered + '/' + totalCards + ' (' + pct + '%)') : ('E1 카드 ' + totalCards + '개 · 아직 시작 전이에요')) + (dueN ? (' · 복습 ' + dueN + '개 대기') : '') + '</p>' +
      '</div>';

    if ($('en-modes')){
      $('en-modes').innerHTML =
        '<h3 class="section-title">E1 활동 고르기 <span class="section-sub">한 판 ' + (EN.roundSize || 10) + '문제 이하 · 3~5분</span></h3>' +
        '<div class="en-mode-grid">' +
          '<button type="button" class="en-mode clay" id="en-start-gpc">' +
            '<span class="en-mode-glyph g-gpc" aria-hidden="true">/a/</span>' +
            '<span class="en-mode-body"><b>소리·글자</b><span>음소 ' + nPh + ' · 첫소리를 듣고 글자 고르기</span></span>' +
            '<span class="en-mode-go" aria-hidden="true">→</span>' +
          '</button>' +
          '<button type="button" class="en-mode clay" id="en-start">' +
            '<span class="en-mode-glyph g-word" aria-hidden="true">cat</span>' +
            '<span class="en-mode-body"><b>단어 듣기</b><span>' + nWords + '단어 · 최소대립쌍 ' + nPairs + '쌍 (' + (EN.roundSize || 10) + '문제)</span></span>' +
            '<span class="en-mode-go" aria-hidden="true">→</span>' +
          '</button>' +
          '<button type="button" class="en-mode clay" id="en-start-sent">' +
            '<span class="en-mode-glyph g-sent" aria-hidden="true">Aa</span>' +
            '<span class="en-mode-body"><b>짧은 문장</b><span>' + nSent + '문장 읽기·듣기 · 빈칸 낱말 고르기</span></span>' +
            '<span class="en-mode-go" aria-hidden="true">→</span>' +
          '</button>' +
        '</div>';
    }

    var rm = '<h3 class="section-title">영어 사다리 E0~E6 <span class="section-sub">E1 완성 · E0·E2~E6는 E1 확인 후 제작 예정</span></h3><div class="en-road-grid">';
    for (var i = 0; i < EN_ROADMAP.length; i++){
      var s = EN_ROADMAP[i];
      var isNow = (s.id === 'E1');
      rm += '<div class="en-road-card ' + (isNow ? 'is-now' : 'is-next') + '"' + (isNow ? '' : ' aria-disabled="true"') + '>' +
        '<span class="en-road-id">' + s.id + '</span>' +
        '<span class="en-road-body"><b>' + esc(s.name) + '</b><span>' + esc(s.ex) + '</span></span>' +
        '<span class="en-road-tag">' + (isNow ? '지금 여기' : 'E1 확인 후 제작 예정') + '</span>' +
      '</div>';
    }
    rm += '</div>';
    $('en-roadmap').innerHTML = rm;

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

    if ($('en-start')) $('en-start').onclick = startEnWordRound;
    if ($('en-start-gpc')) $('en-start-gpc').onclick = startEnGpcRound;
    if ($('en-start-sent')) $('en-start-sent').onclick = startEnSentRound;
    if ($('en-spike-toggle')) $('en-spike-toggle').onclick = function(){
      enSpikeOpen = !enSpikeOpen;
      renderEnHome();
    };
    if ($('en-test-cat')) $('en-test-cat').onclick = function(){
      var okp = enPlayWord('cat', { slow: enSlow });
      var c = enClip('cat');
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

  /* ---------- E1 활동: 문제 만들기 ---------- */
  function launchEnRound(qs, cfg){
    if (!qs || !qs.length) return;
    enStopAll();
    cfg = cfg || {};
    state.enRound = { mode: cfg.mode || 'word', chip: cfg.chip || 'E1', qs: qs, i: 0, score: 0, mistakes: [], results: [], locked: false, done: false };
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

  // 단어 듣기 — 최소대립쌍 27쌍에서 10쌍을 뽑아 양방향 철자 고르기
  function startEnWordRound(){
    if (!EN) return;
    var pairs = EN.pairs.slice();
    shuffle(pairs);
    var n = Math.min(EN.roundSize || 10, pairs.length);
    var qs = [];
    for (var i = 0; i < n; i++){
      var p = pairs[i];
      var target = Math.random() < 0.5 ? p.a : p.b;
      var other = (target === p.a) ? p.b : p.a;
      var choices = Math.random() < 0.5 ? [p.a, p.b] : [p.b, p.a];
      qs.push({ type: 'word', pairId: p.id, target: target, other: other, answer: target, choices: choices, skill: p.skill, skillLabel: p.skillLabel, diff: p.diff, focus: p.focus, rule: p.rule });
    }
    launchEnRound(qs, { mode: 'word', chip: 'E1 단어', prompt: '소리를 듣고, 맞는 철자를 골라 봐!' });
  }
  function startEnRound(){ return startEnWordRound(); }   // Phase B-0 이름 호환

  // 소리·글자 — 음소 8개: 첫소리 cue 단어를 듣고 맞는 글자 고르기 (4지선다)
  function startEnGpcRound(){
    if (!EN || !EN.phonemes) return;
    var phs = EN.phonemes.slice();
    shuffle(phs);
    var letters = [];
    for (var i = 0; i < EN.phonemes.length; i++) letters.push(EN.phonemes[i].letter);
    var qs = [];
    for (var j = 0; j < phs.length; j++){
      var ph = phs[j];
      var others = [];
      for (var k = 0; k < letters.length; k++) if (letters[k] !== ph.letter) others.push(letters[k]);
      shuffle(others);
      var choices = [ph.letter, others[0], others[1], others[2]];
      shuffle(choices);
      qs.push({ type: 'gpc', letter: ph.letter, answer: ph.letter, ipa: ph.ipa, hint: ph.hint, desc: ph.desc, cue: ph.cue, cueKo: ph.cueKo, choices: choices, skill: ph.skill, skillLabel: ph.label });
    }
    launchEnRound(qs, { mode: 'gpc', chip: 'E1 소리·글자', prompt: '첫소리를 듣고, 맞는 글자를 골라 봐!' });
  }

  // 짧은 문장 — 5문장: 문장을 듣고 빈칸에 들어갈 낱말 고르기
  function startEnSentRound(){
    if (!EN || !EN.sentences) return;
    var ss = EN.sentences.slice();
    shuffle(ss);
    var qs = [];
    for (var i = 0; i < ss.length; i++){
      var s = ss[i];
      var choices = Math.random() < 0.5 ? [s.choices[0], s.choices[1]] : [s.choices[1], s.choices[0]];
      qs.push({ type: 'sent', sid: s.id, sentence: s.text, display: s.display, answer: s.answer, choices: choices, ko: s.ko, skill: 'sent', skillLabel: '짧은 문장' });
    }
    launchEnRound(qs, { mode: 'sent', chip: 'E1 문장', prompt: '문장을 듣고, 빈칸에 들어갈 낱말을 골라 봐!' });
  }

  function startEnMistakes(res){
    if (!res || !res.mistakes.length) return;
    var qs = [];
    for (var i = 0; i < res.mistakes.length && i < 10; i++) qs.push(res.mistakes[i]);
    launchEnRound(qs, { mode: res.mode || 'word', chip: res.chip || 'E1', prompt: res.prompt || '틀린 문제를 다시 풀어 봐!' });
  }

  // 복습 카드 하나 → 같은 형식의 문제로
  function enQuestionFromCard(it){
    var info = it.info;
    if (!info) return null;
    if (info.type === 'word'){
      var p = null;
      for (var i = 0; i < EN.pairs.length; i++){
        if (EN.pairs[i].a === info.key || EN.pairs[i].b === info.key){ p = EN.pairs[i]; break; }
      }
      if (!p) return null;
      var other = (p.a === info.key) ? p.b : p.a;
      var choices = Math.random() < 0.5 ? [info.key, other] : [other, info.key];
      return { type: 'word', pairId: p.id, target: info.key, other: other, answer: info.key, choices: choices, skill: p.skill, skillLabel: p.skillLabel, diff: p.diff, focus: p.focus, rule: p.rule };
    }
    if (info.type === 'gpc'){
      var ph = enPhoneme(info.key);
      var letters = [];
      for (var j = 0; j < EN.phonemes.length; j++) letters.push(EN.phonemes[j].letter);
      var others = [];
      for (var k = 0; k < letters.length; k++) if (letters[k] !== ph.letter) others.push(letters[k]);
      shuffle(others);
      var ch = [ph.letter, others[0], others[1], others[2]];
      shuffle(ch);
      return { type: 'gpc', letter: ph.letter, answer: ph.letter, ipa: ph.ipa, hint: ph.hint, desc: ph.desc, cue: ph.cue, cueKo: ph.cueKo, choices: ch, skill: ph.skill, skillLabel: ph.label };
    }
    if (info.type === 'sent'){
      var s = enSentence(info.key);
      var c2 = Math.random() < 0.5 ? [s.choices[0], s.choices[1]] : [s.choices[1], s.choices[0]];
      return { type: 'sent', sid: s.id, sentence: s.text, display: s.display, answer: s.answer, choices: c2, ko: s.ko, skill: 'sent', skillLabel: '짧은 문장' };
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
    launchEnRound(qs, { mode: 'review', chip: 'E1 복습', prompt: '오늘의 영어 복습! 소리와 글자를 다시 만나 봐!' });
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

  /* ---------- E1 풀이 화면 (단어 · 소리·글자 · 문장 공용) ---------- */
  function enQType(q){ return (q && q.type) || 'word'; }
  function enQuestionAnswer(q){
    var t = enQType(q);
    if (t === 'gpc') return q.letter;
    if (t === 'sent') return q.answer;
    return q.target;
  }
  function enPlayQuestion(q, opts){
    if (!q) return false;
    var t = enQType(q);
    if (t === 'gpc') return enPlayPhoneme(q.letter, opts);
    if (t === 'sent') return enPlaySentence(q.sid, opts);
    return enPlayWord(q.target, opts);
  }
  function enQPrompt(q){
    var t = enQType(q);
    if (t === 'gpc') return '첫소리를 듣고, 맞는 글자를 골라 봐!';
    if (t === 'sent') return '문장을 듣고, 빈칸에 들어갈 낱말을 골라 봐!';
    return '소리를 듣고, 맞는 철자를 골라 봐!';
  }

  function renderEnQuestion(){
    var r = state.enRound;
    if (!r) return;
    r.locked = false;
    var item = r.qs[r.i];
    var total = r.qs.length;
    var qt = enQType(item);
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
    var hint = qt === 'gpc' ? '첫소리를 귀 기울여 듣고, 맞는 글자를 골라 보세요' :
               qt === 'sent' ? '문장을 듣고, 빈칸에 들어갈 낱말을 골라 보세요' :
               '소리를 귀 기울여 듣고, 맞는 철자를 골라 보세요';
    $('en-stage').innerHTML =
      '<div class="en-stage clay" id="en-frame">' +
        stageInner +
        '<div class="en-stage-btns">' +
          '<button type="button" class="en-speaker-btn" id="en-play-word" aria-label="소리 다시 듣기">' + ICON_SPEAKER + '<span>다시 듣기</span></button>' +
          '<button type="button" class="en-slow" id="en-play-slow">느리게 ' + (EN.slowRate || 0.75) + 'x</button>' +
        '</div>' +
        '<p class="en-stage-hint">' + hint + '</p>' +
        ttsBtn +
      '</div>';
    $('en-play-word').onclick = function(){ enPlayQuestion(item, { slow: false }); };
    if ($('en-play-slow')) $('en-play-slow').onclick = function(){ enPlayQuestion(item, { slow: true }); };
    if ($('en-tts-btn')) $('en-tts-btn').onclick = function(){
      var tt = qt === 'gpc' ? item.cue : (qt === 'sent' ? item.sentence : item.target);
      enSpeakTTS(tt);
    };

    var box = $('en-choices');
    box.innerHTML = '';
    for (var i = 0; i < item.choices.length; i++){
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'choice en-choice clay' + (qt === 'gpc' ? ' en-gpc-choice' : '');
      var w = document.createElement('span');
      w.className = 'en-choice-word' + (qt === 'gpc' ? ' en-gpc-letter' : '');
      w.textContent = item.choices[i];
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

  // 단어 글자 카드: 서로 다른 글자(diff 자리)만 색으로 강조 — 모음이면 모음 색, 자음이면 회색
  function enWordHtml(word, focusIdx, big){
    var out = '<span class="en-word' + (big ? ' is-big' : '') + '">';
    for (var i = 0; i < word.length; i++){
      var ch = word.charAt(i);
      if (i === focusIdx){
        var vc = EN.vowelGuide[ch] ? ('v-' + ch) : 'c-focus';
        out += '<span class="en-focus ' + vc + '">' + esc(ch) + '</span>';
      } else {
        out += '<span class="en-plain">' + esc(ch) + '</span>';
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
        var v = (EN.words[item.answer] && EN.words[item.answer].vowel) || '';
        out += '<span class="en-focus' + (v ? (' v-' + v) : '') + '">' + esc(bare) + '</span>' + esc(tk.slice(bare.length));
      } else {
        out += esc(tk);
      }
    }
    return out;
  }

  // cue 단어의 첫 글자를 소리 색으로 강조 (apple → a)
  function enCueHtml(cue){
    var ch = String(cue).charAt(0);
    var rest = String(cue).slice(1);
    var isV = !!EN.vowelGuide[ch];
    return '<span class="en-word"><span class="en-focus ' + (isV ? ('v-' + ch) : 'c-focus') + '">' + esc(ch) + '</span><span class="en-plain">' + esc(rest) + '</span></span>';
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
    var cardId = qt === 'gpc' ? ('en:gpc:' + item.letter) : (qt === 'sent' ? ('en:s:' + item.sid) : ('en:w:' + item.target));
    enRecordCard(cardId, ok);
    r.results.push({ type: qt, target: answer, skill: item.skill, ok: ok });
    if (ok){ r.score++; popEn(true); fireBurst(); }
    else { r.mistakes.push(item); popEn(false); }
    showEnFeedback(ok, item, picked);
    updateReviewBadge();
  }

  function enFeedbackActions(item, qt){
    var actions = '<button type="button" class="en-replay" id="en-replay">' + ICON_SPEAKER + '<span>다시 듣기</span></button>' +
      '<button type="button" class="en-slow" id="en-replay-slow">느리게 ' + (EN.slowRate || 0.75) + 'x</button>';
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
      var ph = enPhoneme(item.letter) || {};
      var isV = !!EN.vowelGuide[item.letter];
      var cls = isV ? ('v-' + item.letter) : 'c-focus';
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.letter) + '</strong> — ' + esc(item.ipa) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.letter) + '</strong> — ' + esc(item.ipa) + '</div>';
      html += '<div class="en-fb-word"><span class="en-word is-big"><span class="en-focus ' + cls + '">' + esc(item.letter) + '</span></span>' +
        '<span class="en-fb-ipa">' + esc(item.ipa) + '</span><span class="en-fb-ko">' + esc(item.hint) + ' 소리</span></div>';
      html += '<div class="en-cue-row"><span class="en-cue-word">' + enCueHtml(item.cue) + '</span><span class="en-res-ko">' + esc(item.cueKo) + ' · 첫소리</span></div>';
      html += '<div><span class="fb-rule">' + esc(item.letter) + enJosa(item.letter) + ' ' + esc(item.ipa) + ' 소리예요 — ' + esc(item.cue) + '(' + esc(item.cueKo) + ')의 첫소리에서 들어 봤어요!</span></div>';
      html += '<p class="fb-tip">' + esc(item.desc) + (ok ? '' : (' 고른 ' + esc(picked) + '의 소리와 비교해 보세요.')) + '</p>';
    } else if (qt === 'sent'){
      var tw = EN.words[item.answer] || { ko: '', ipa: '' };
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.answer) + '</strong> — ' + esc(tw.ko) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.answer) + '</strong> — ' + esc(tw.ko) + '</div>';
      html += '<p class="en-sent-fb">' + enSentWithAnswerHtml(item) + '</p>';
      html += '<div class="en-fb-word"><span class="en-fb-ipa">' + esc(tw.ipa) + '</span><span class="en-fb-ko">' + esc(item.ko) + '</span></div>';
      html += '<div><span class="fb-rule">빈칸에는 <strong>' + esc(item.answer) + '</strong> — ' + esc(tw.ko) + ' (' + esc(tw.ipa) + '). 문장을 천천히 다시 들어 봐요!</span></div>';
      html += '<p class="fb-tip">' + (ok ? '문장 속에서 낱말을 잘 찾았어요!' : ('고른 ' + esc(picked) + ' 대신 ' + esc(item.answer) + enJosa(item.answer.slice(-1)) + ' 들어가야 문장이 자연스러워요.')) + '</p>';
    } else {
      var tw2 = (EN.words && EN.words[item.target]) || { ko: '', ipa: '' };
      var vg = EN.vowelGuide || {};
      var fch = item.target.charAt(item.diff);
      var och = item.other.charAt(item.diff);
      if (ok) html += '<div class="fb-title">딩동댕! <strong>' + esc(item.target) + '</strong> — ' + esc(tw2.ko) + '</div>';
      else html += '<div class="fb-title">아쉬워요! 정답은 <strong>' + esc(item.target) + '</strong> — ' + esc(tw2.ko) + '</div>';
      html += '<div class="en-fb-word">' + enWordHtml(item.target, item.diff, true) +
        '<span class="en-fb-ipa">' + esc(tw2.ipa) + '</span>' +
        '<span class="en-fb-ko">' + esc(tw2.ko) + '</span></div>';
      var src = enImgSrc(tw2.img);
      if (src){
        html += '<div class="en-fb-pic-wrap"><img class="en-fb-pic" src="' + src + '" alt="' + esc(tw2.ko) + '" width="108" height="108"></div>';
      }
      html += '<div><span class="fb-rule">' + esc(item.rule) + '</span></div>';
      var guide;
      if (item.focus === 'vowel' && vg[fch]){
        guide = '가운데 ' + fch + '는 ' + vg[fch].ipa + ' (' + vg[fch].hint + ') 소리 · ' + vg[fch].desc + '.';
        if (!ok && vg[och]) guide += ' 고른 ' + picked + '의 ' + och + '는 ' + vg[och].ipa + ' (' + vg[och].hint + ').';
      } else {
        var cg = EN.consonantGuide || {};
        var posName = (item.diff === 0) ? '첫소리' : '끝소리';
        var gf = cg[fch] || { ipa: '/' + fch + '/', hint: '' };
        var go = cg[och] || { ipa: '/' + och + '/', hint: '' };
        guide = posName + ' ' + fch + enJosa(fch) + ' ' + gf.ipa + (gf.hint ? (' (' + gf.hint + ')') : '') + ', ' +
          och + enJosa(och) + ' ' + go.ipa + (go.hint ? (' (' + go.hint + ')') : '') + ' — ' +
          (ok ? '잘 들었어요!' : (picked + '의 ' + posName + picked.charAt(item.diff) + enJosa(picked.charAt(item.diff)) + ' ' + ((cg[picked.charAt(item.diff)] || {}).ipa || '') + '예요.'));
      }
      html += '<p class="fb-tip">' + esc(guide) + '</p>';
    }

    html += '<div class="en-fb-actions">' + enFeedbackActions(item, qt) + '</div>';
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = html;
    if ($('en-replay')) $('en-replay').onclick = function(){ enPlayQuestion(item, { slow: false }); };
    if ($('en-replay-slow')) $('en-replay-slow').onclick = function(){ enPlayQuestion(item, { slow: true }); };
    if ($('en-replay-tts')) $('en-replay-tts').onclick = function(){
      enSpeakTTS(qt === 'gpc' ? item.cue : (qt === 'sent' ? item.sentence : item.target));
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
    addHistory({ mode: 'en-' + r.mode, sub: 'en', stage: 'E1', score: score, total: total });
    touchStreak();
    var res = { mode: r.mode, chip: r.chip, score: score, total: total, mistakes: r.mistakes.slice() };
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
    var missHead = (res.mode === 'gpc') ? '이번에 틀린 소리·글자' : (res.mode === 'sent' ? '이번에 틀린 문장' : '이번에 틀린 단어');
    if (res.mistakes.length){
      var rows = '';
      for (var m = 0; m < res.mistakes.length; m++){
        var it = res.mistakes[m];
        var mt = enQType(it);
        if (mt === 'gpc'){
          var isV2 = !!EN.vowelGuide[it.letter];
          rows += '<div class="res-mist">' +
            '<div class="en-res-word"><span class="en-word"><span class="en-focus ' + (isV2 ? ('v-' + it.letter) : 'c-focus') + '">' + esc(it.letter) + '</span></span>' +
            '<span class="en-res-ko">' + esc(it.ipa) + ' · ' + esc(it.cue) + ' (' + esc(it.cueKo) + ')</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else if (mt === 'sent'){
          var s = enSentence(it.sid) || {};
          rows += '<div class="res-mist">' +
            '<div class="en-res-word"><span class="en-res-ko">' + esc(it.sentence) + '</span>' +
            '<span class="en-res-ko">' + esc(it.answer) + ' — ' + esc(it.ko || (s.ko || '')) + '</span></div>' +
            '<span class="res-mist-tag">다시 들어요</span></div>';
        } else {
          var w = EN.words[it.target] || { ko: '', ipa: '' };
          var srcw = enImgSrc(w.img);
          var pic = srcw ? '<img src="' + srcw + '" alt="" width="44" height="44">' : '';
          rows += '<div class="res-mist">' + pic +
            '<div class="en-res-word">' + enWordHtml(it.target, it.diff, false) +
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
      if (res.mode === 'gpc') startEnGpcRound();
      else if (res.mode === 'sent') startEnSentRound();
      else if (res.mode === 'review'){ if (enDueItems().length) startEnReview(); else startEnWordRound(); }
      else startEnWordRound();
    };
    $('enres-home').onclick = function(){ state.enResult = null; state.enScreen = null; state.subject = 'en'; renderToday(); syncScreens(); scrollTop(); };
    $('enres-hub').onclick = function(){ state.enResult = null; state.enScreen = null; state.subject = null; renderToday(); syncScreens(); scrollTop(); };
  }

  /* ---------- 복습 탭: 영어 SRS 묶음 ---------- */
  function enCardShortLabel(info){
    if (!info) return '영어';
    if (info.type === 'word') return info.key;
    if (info.type === 'gpc'){ var ph = enPhoneme(info.key); return ph ? (ph.letter + ' ' + ph.ipa) : info.key; }
    var s = enSentence(info.key);
    return s ? ('문장 ' + s.no) : info.key;
  }

  function enSrsCardHtml(it, now){
    var info = it.info;
    var title, sub, chipLabel, pic;
    if (info.type === 'word'){
      var w = EN.words[info.key];
      title = info.key;
      sub = w.ko + ' ' + w.ipa;
      chipLabel = '영어 낱말';
      var src = enImgSrc(w.img);
      pic = src ? '<div class="srs-pic"><img src="' + src + '" alt="' + esc(w.ko) + '" width="360" height="360"></div>'
                : '<div class="srs-pic"><span class="srs-ctx en-ctx-tile">' + esc(info.key) + '</span></div>';
    } else if (info.type === 'gpc'){
      var ph = enPhoneme(info.key);
      title = ph.letter + ' ' + ph.ipa;
      sub = ph.cue + '(' + ph.cueKo + ') 첫소리';
      chipLabel = '소리·글자';
      pic = '<div class="srs-pic"><span class="srs-ctx en-ctx-tile">' + esc(ph.letter) + '</span></div>';
    } else {
      var s = enSentence(info.key);
      title = s.display;
      sub = s.ko;
      chipLabel = '영어 문장';
      pic = '<div class="srs-pic"><span class="srs-ctx">Aa</span></div>';
    }
    var statusCls = it.card.due <= now ? ' is-due' : '';
    var masterBtn = (it.card.box === 5 && it.card.manual)
      ? ''
      : '<button type="button" class="master-btn clay" data-en-master="' + esc(it.id) + '">' + ICON_CHECK + ' 이제 알아요</button>';
    return '<article class="srs-card clay en-srs-card">' +
      pic +
      '<div class="srs-body">' +
        '<div class="srs-words"><span class="en-srs-title">' + esc(title) + '</span></div>' +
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
    if (mode === 'en-review') return '영어 복습';
    return '단어 듣기';
  }

  function enRecordsHtml(st, cards, hist, now){
    if (!EN) return '';
    var nW = 0;
    for (var w in EN.words) if (Object.prototype.hasOwnProperty.call(EN.words, w)) nW++;
    var totalCards = nW + (EN.phonemes ? EN.phonemes.length : 0) + (EN.sentences ? EN.sentences.length : 0);
    var mastered = 0, learning = 0, dueN = 0;
    for (var id in cards){
      if (!Object.prototype.hasOwnProperty.call(cards, id)) continue;
      var c = cards[id];
      if (c.box === 5) mastered++; else learning++;
      if (c.due <= now) dueN++;
    }
    var masterPct = totalCards ? Math.round(mastered / totalCards * 100) : 0;
    var accPct = st.answered ? Math.round(st.correct / st.answered * 100) : 0;

    var weakList = [];
    for (var sk in st.bySkill){
      if (!Object.prototype.hasOwnProperty.call(st.bySkill, sk)) continue;
      var b = st.bySkill[sk];
      if (!b || !b.a) continue;
      weakList.push({ skill: sk, a: b.a, c: b.c, acc: b.c / b.a, label: (EN.skillLabels && EN.skillLabels[sk]) || sk });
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
        histHtml += '<li class="ma-hist-row en-hist-row"><div class="ma-hist-when"><span class="hist-time">' + when + '</span><span class="chip en-chip-b0">' + esc(enModeLabel(it.mode)) + '</span></div><div class="hist-score"><strong>' + it.score + ' / ' + it.total + '</strong><span>정답률 ' + hpct + '%</span></div></li>';
      }
    } else {
      histHtml = '<li class="ma-hist-empty">아직 영어 기록이 없어요. 영어 한 판을 풀어 보세요!</li>';
    }

    return '<div class="en-records-block" id="en-records-block">' +
      '<div class="parent-card clay en-parent-card">' +
        '<div class="parent-top">' +
          '<div class="ring en-ring" style="--pct:' + masterPct + '%" role="img" aria-label="E1 영어 마스터율 ' + masterPct + '%"><span class="ring-inner">' + masterPct + '%</span></div>' +
          '<div>' +
            '<strong>영어 파닉스 요약</strong>' +
            '<p>E1 카드 ' + totalCards + '개(단어 ' + nW + ' · 음소 ' + (EN.phonemes ? EN.phonemes.length : 0) + ' · 문장 ' + (EN.sentences ? EN.sentences.length : 0) + ') 중 <b>' + mastered + '개</b>를 마스터했어요. 익히는 중 ' + learning + '개 · 오늘 복습 ' + dueN + '개.</p>' +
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
