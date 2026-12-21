  /* ======================================================================
     Phase C-1 — 국어 확장: 자모 타일 받아쓰기 · 어휘 관계 300 · 읽기 40편 · 배치 진단 12
     - 자모 받아쓰기: 기존 1,000낱말의 한글 음절을 초성/중성/종성으로 자동 분해해 타일로 조립
       (ko-sprite-dict.mp3 음성 150단어 + 그림/문맥 문장. ㅐ/ㅔ 소리만으로 묻지 않는다 — 항상 뜻·문맥을 함께)
     - 어휘 관계 300문항 (반의어 120 · 유의어 90 · 포함·분류 90) — SRS 카드 cwq_card_ko:v:<id>
     - 읽기 40편 (L1 15 · L2 15 · L3 10) — '읽었어요!' 확인 + 확인 문제 1개, cwq_read_* 에 기록
     - 배치 진단 12문항 — 추천만 저장(cwq_place_ko), 어떤 모드도 잠그지 않는다
     - 새 키: cwq_card_ko:* · cwq_ko_dict · cwq_ko_vocab · cwq_read_stats · cwq_read_<id> · cwq_place_ko
       기존 국어·수학·영어 키의 이름·형식·값은 그대로 둔다.
     ====================================================================== */

  var KO_VOCAB = window.CWQ_KO_VOCAB || null;
  var KO_READ = window.CWQ_KO_READ || null;
  var KO_DIAG = window.CWQ_KO_DIAG || null;
  var KO_AUDIO = window.CWQ_KO_AUDIO || null;
  var KO_CHO = ['ㄱ', 'ㄲ', 'ㄴ', 'ㄷ', 'ㄸ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅃ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅉ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ'];
  var KO_JUNG = ['ㅏ', 'ㅐ', 'ㅑ', 'ㅒ', 'ㅓ', 'ㅔ', 'ㅕ', 'ㅖ', 'ㅗ', 'ㅘ', 'ㅙ', 'ㅚ', 'ㅛ', 'ㅜ', 'ㅝ', 'ㅞ', 'ㅟ', 'ㅠ', 'ㅡ', 'ㅢ', 'ㅣ'];
  var KO_JONG = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ'];
  var KO_DICT_ROUND = 8;
  var KO_VOCAB_ROUND = 10;
  var KEY_KO_PLACE = 'cwq_place_ko';
  var KEY_KO_DICT_STATS = 'cwq_ko_dict';
  var KEY_KO_VOCAB_STATS = 'cwq_ko_vocab';
  var KEY_KO_READ_STATS = 'cwq_read_stats';
  var KEY_KO_CARD = 'cwq_card_ko:';
  var KO_READ_PREFIX = 'cwq_read_';
  var koPlayTimer = null;
  var koPlayToken = 0;

  /* ---------- 한글 음절 분해/조립 (초성·중성·종성) ---------- */
  function koDecomposeChar(ch){
    var code = ch.charCodeAt(0) - 0xAC00;
    if (code < 0 || code > 11171) return null;
    return { cho: Math.floor(code / 588), jung: Math.floor((code % 588) / 28), jong: code % 28 };
  }

  function koComposeChar(p){
    return String.fromCharCode(0xAC00 + p.cho * 588 + p.jung * 28 + p.jong);
  }

  function koDecompose(word){
    var out = [];
    var w = String(word || '');
    for (var i = 0; i < w.length; i++){
      var ch = w.charAt(i);
      if (ch === ' '){
        out.push({ space: true, ch: ch });
        continue;
      }
      var d = koDecomposeChar(ch);
      if (d){
        out.push({ space: false, ch: ch, cho: d.cho, jung: d.jung, jong: d.jong });
      } else {
        out.push({ space: false, ch: ch, other: true });
      }
    }
    return out;
  }

  function koSyllableCount(word){
    var n = 0;
    var w = String(word || '');
    for (var i = 0; i < w.length; i++) if (w.charAt(i) !== ' ') n++;
    return n;
  }

  function koHash(str){
    var h = 2166136261;
    var s = String(str);
    for (var i = 0; i < s.length; i++){
      h ^= s.charCodeAt(i);
      h = (h * 16777619) >>> 0;
    }
    return h >>> 0;
  }

  function koTileOptions(correct, all, seed){
    var pool = [];
    for (var i = 0; i < all.length; i++){
      if (all[i] !== correct && pool.indexOf(all[i]) === -1) pool.push(all[i]);
    }
    var h = koHash(seed);
    var picked = [];
    var guard = 0;
    while (picked.length < 2 && pool.length && guard < 300){
      h = (h * 1103515245 + 12345) >>> 0;
      var idx = (h >>> 8) % pool.length;
      var v = pool.splice(idx, 1)[0];
      if (picked.indexOf(v) === -1) picked.push(v);
      guard++;
    }
    var opts = [correct].concat(picked);
    var hh = koHash(seed + '#');
    for (var k = opts.length - 1; k > 0; k--){
      hh = (hh * 1103515245 + 12345) >>> 0;
      var j = (hh >>> 8) % (k + 1);
      var tmp = opts[k];
      opts[k] = opts[j];
      opts[j] = tmp;
    }
    return opts;
  }

  /* ---------- 작은 도우미 ---------- */
  function koJsonObj(key){
    var v = readJSON(key);
    return (v && typeof v === 'object') ? v : {};
  }

  function koDictAudioOn(){
    return !!(KO_AUDIO && KO_AUDIO.words && KO_AUDIO.files);
  }

  function koAudioEl(){ return $('ko-audio'); }

  function koStopAudio(){
    koPlayToken++;
    if (koPlayTimer){ clearTimeout(koPlayTimer); koPlayTimer = null; }
    try {
      var a = koAudioEl();
      if (a && a.pause) a.pause();
    } catch (e) {}
  }

  function koEnsureAudioFile(kind){
    var a = koAudioEl();
    if (!a || !KO_AUDIO || !KO_AUDIO.files) return a;
    var f = KO_AUDIO.files[kind];
    if (!f) return a;
    try {
      if (a.getAttribute('src') !== f.src){
        a.setAttribute('src', f.src);
        if (typeof a.load === 'function') a.load();
      }
    } catch (e) {}
    return a;
  }

  function koPlayClip(kind, clip, slow){
    if (!clip || !KO_AUDIO) return;
    var a = koEnsureAudioFile(kind);
    if (!a) return;
    koStopAudio();
    var my = ++koPlayToken;
    var rate = slow ? 0.75 : 1;
    try {
      a.currentTime = clip.start;
      try { a.playbackRate = rate; } catch (e2) {}
      var dur = Math.max(80, (clip.end - clip.start) * 1000 / rate + 80);
      koPlayTimer = setTimeout(function(){
        if (my === koPlayToken){
          try { a.pause(); } catch (e3) {}
        }
      }, dur);
      var pr = a.play();
      if (pr && pr.catch) pr.catch(function(){});
    } catch (e) {}
  }

  function koProgress(i, total){
    var p = $('ko-progress');
    if (p){
      p.setAttribute('aria-valuemax', String(total));
      p.setAttribute('aria-valuenow', String(i));
    }
    if ($('ko-progress-fill')){
      $('ko-progress-fill').style.width = (total ? Math.round(i / total * 100) : 0) + '%';
    }
  }

  function koSetNext(label, fn){
    var nb = $('next-bar');
    if (!nb) return;
    nb.innerHTML = '<button type="button" class="btn-primary fb-next" id="btn-next">' + label + ' →</button>';
    nb.hidden = false;
    var btn = $('btn-next');
    if (btn) btn.addEventListener('click', fn);
  }

  function koHideNext(){
    var nb = $('next-bar');
    if (nb){ nb.hidden = true; nb.innerHTML = ''; }
  }

  /* ---------- SRS 카드 · 통계 (새 키만) ---------- */
  function koSrsWrite(suffix, ok){
    var key = KEY_KO_CARD + suffix;
    var cur = normalizeCard(readJSON(key)) || { box: 0, due: 0, wrongCount: 0, okCount: 0, last: 0, manual: false };
    var now = Date.now();
    var next = {
      box: cur.box, due: cur.due, wrongCount: cur.wrongCount || 0,
      okCount: cur.okCount || 0, last: now, manual: false
    };
    if (ok){
      next.box = Math.min(5, cur.box + 1);
      next.okCount = (next.okCount || 0) + 1;
    } else {
      next.box = 0;
      next.wrongCount = (next.wrongCount || 0) + 1;
    }
    next.due = now + INTERVALS[next.box] * DAY_MS;
    try { localStorage.setItem(key, JSON.stringify(next)); } catch (e) {}
    return next;
  }

  function koDictStatsAdd(ok){
    var s = koJsonObj(KEY_KO_DICT_STATS);
    s.rounds = +(s.rounds || 0);
    s.answered = +(s.answered || 0) + 1;
    s.correct = +(s.correct || 0) + (ok ? 1 : 0);
    try { localStorage.setItem(KEY_KO_DICT_STATS, JSON.stringify(s)); } catch (e) {}
  }

  function koDictStatsRoundDone(){
    var s = koJsonObj(KEY_KO_DICT_STATS);
    s.rounds = +(s.rounds || 0) + 1;
    s.answered = +(s.answered || 0);
    s.correct = +(s.correct || 0);
    try { localStorage.setItem(KEY_KO_DICT_STATS, JSON.stringify(s)); } catch (e) {}
  }

  function koVocabStatsAdd(v, ok){
    var s = koJsonObj(KEY_KO_VOCAB_STATS);
    s.rounds = +(s.rounds || 0);
    s.answered = +(s.answered || 0) + 1;
    s.correct = +(s.correct || 0) + (ok ? 1 : 0);
    if (!s.byRel) s.byRel = {};
    var br = s.byRel[v.rel] || { a: 0, c: 0 };
    br.a = (+br.a || 0) + 1;
    br.c = (+br.c || 0) + (ok ? 1 : 0);
    s.byRel[v.rel] = br;
    try { localStorage.setItem(KEY_KO_VOCAB_STATS, JSON.stringify(s)); } catch (e) {}
  }

  function koVocabStatsRoundDone(){
    var s = koJsonObj(KEY_KO_VOCAB_STATS);
    s.rounds = +(s.rounds || 0) + 1;
    s.answered = +(s.answered || 0);
    s.correct = +(s.correct || 0);
    try { localStorage.setItem(KEY_KO_VOCAB_STATS, JSON.stringify(s)); } catch (e) {}
  }

  function koReadStats(){
    var v = koJsonObj(KEY_KO_READ_STATS);
    return {
      reads: +(v.reads || 0),
      answered: +(v.answered || 0),
      correct: +(v.correct || 0),
      byLevel: (v.byLevel && typeof v.byLevel === 'object') ? v.byLevel : {}
    };
  }

  function koReadRecordRead(p){
    var s = koReadStats();
    s.reads += 1;
    try { localStorage.setItem(KEY_KO_READ_STATS, JSON.stringify(s)); } catch (e) {}
    var card = koJsonObj(KO_READ_PREFIX + p.id);
    card.reads = (+card.reads || 0) + 1;
    card.qOk = +card.qOk || 0;
    card.qTotal = +card.qTotal || 0;
    card.last = Date.now();
    try { localStorage.setItem(KO_READ_PREFIX + p.id, JSON.stringify(card)); } catch (e2) {}
  }

  function koReadRecordAnswer(p, ok){
    var s = koReadStats();
    s.answered += 1;
    s.correct += ok ? 1 : 0;
    var lv = s.byLevel[p.level] || { a: 0, c: 0 };
    lv.a = (+lv.a || 0) + 1;
    lv.c = (+lv.c || 0) + (ok ? 1 : 0);
    s.byLevel[p.level] = lv;
    try { localStorage.setItem(KEY_KO_READ_STATS, JSON.stringify(s)); } catch (e) {}
    var card = koJsonObj(KO_READ_PREFIX + p.id);
    card.reads = +card.reads || 0;
    card.qTotal = (+card.qTotal || 0) + 1;
    card.qOk = (+card.qOk || 0) + (ok ? 1 : 0);
    card.last = Date.now();
    try { localStorage.setItem(KO_READ_PREFIX + p.id, JSON.stringify(card)); } catch (e2) {}
  }

  /* ---------- 국어 홈: 모드 카드 ---------- */
  function koRenderModes(){
    var box = $('ko-modes');
    if (!box) return;
    if (!KO_VOCAB && !KO_READ && !KO_DIAG){
      box.innerHTML = '';
      box.hidden = true;
      return;
    }
    box.hidden = false;
    var dictStats = koJsonObj(KEY_KO_DICT_STATS);
    var vocabStats = koJsonObj(KEY_KO_VOCAB_STATS);
    var rs = koReadStats();
    var place = koJsonObj(KEY_KO_PLACE);
    var audioN = koDictAudioOn() ? (KO_AUDIO.order && KO_AUDIO.order.words ? KO_AUDIO.order.words.length : 0) : 0;
    var vocabN = KO_VOCAB ? KO_VOCAB.counts.total : 0;
    var readN = KO_READ ? KO_READ.counts.total : 0;
    var diagN = KO_DIAG ? KO_DIAG.counts.total : 12;
    var html = '';
    html += '<button type="button" class="ko-mode-card clay is-quiz" data-ko-mode="quiz">' +
      '<span class="ko-mode-top"><b>맞춤법 퀴즈</b><span class="ko-mode-n">1,000낱말</span></span>' +
      '<span class="ko-mode-sub">그림·문장을 보고 바른 낱말 고르기 · 한 판 10문제</span>' +
      '<span class="ko-mode-stat">아래 난이도·유형에서 골라요</span>' +
    '</button>';
    html += '<button type="button" class="ko-mode-card clay" data-ko-mode="dict">' +
      '<span class="ko-mode-top"><b>자모 받아쓰기</b><span class="ko-mode-n">1,000낱말</span></span>' +
      '<span class="ko-mode-sub">초성·중성·종성 타일 조립' + (audioN ? ' · 소리 ' + audioN + '단어' : ' · 그림과 문장으로') + '</span>' +
      '<span class="ko-mode-stat">' + (dictStats.answered ? ('정답률 ' + Math.round((dictStats.correct || 0) / (dictStats.answered || 1) * 100) + '% · ' + (dictStats.answered || 0) + '낱말') : '아직 시작 전') + '</span>' +
    '</button>';
    html += '<button type="button" class="ko-mode-card clay" data-ko-mode="vocab">' +
      '<span class="ko-mode-top"><b>어휘 관계</b><span class="ko-mode-n">' + vocabN + '문항</span></span>' +
      '<span class="ko-mode-sub">반의어 120 · 유의어 90 · 포함·분류 90</span>' +
      '<span class="ko-mode-stat">' + (vocabStats.answered ? ('정답률 ' + Math.round((vocabStats.correct || 0) / (vocabStats.answered || 1) * 100) + '% · ' + (vocabStats.answered || 0) + '문항') : '아직 시작 전') + '</span>' +
    '</button>';
    html += '<button type="button" class="ko-mode-card clay" data-ko-mode="read">' +
      '<span class="ko-mode-top"><b>읽기 40편</b><span class="ko-mode-n">' + readN + '편</span></span>' +
      '<span class="ko-mode-sub">쉬움 15 · 보통 15 · 어려움 10 · 확인 문제 1개</span>' +
      '<span class="ko-mode-stat">' + (rs.reads ? ('읽은 횟수 ' + rs.reads + '번' + (rs.answered ? ' · 정답률 ' + Math.round(rs.correct / rs.answered * 100) + '%' : '')) : '아직 시작 전') + '</span>' +
    '</button>';
    html += '<button type="button" class="ko-mode-card clay" data-ko-mode="diag">' +
      '<span class="ko-mode-top"><b>배치 진단</b><span class="ko-mode-n">' + diagN + '문항</span></span>' +
      '<span class="ko-mode-sub">맞춤법 4 · 어휘 4 · 읽기·받아쓰기 4 · 추천만 해요</span>' +
      '<span class="ko-mode-stat">' + (place && place.label ? ('추천: ' + esc(place.label)) : '아직 진단 전') + '</span>' +
    '</button>';
    box.innerHTML = html;
    var btns = box.querySelectorAll('[data-ko-mode]');
    for (var i = 0; i < btns.length; i++){
      btns[i].onclick = function(){ koModeTap(this.getAttribute('data-ko-mode')); };
    }
  }

  function koModeTap(mode){
    if (mode === 'quiz'){
      var lg = $('level-grid');
      if (lg && lg.scrollIntoView){
        try { lg.scrollIntoView({ behavior: reduceMotion() ? 'auto' : 'smooth', block: 'start' }); } catch (e) {}
      } else {
        scrollTop();
      }
      return;
    }
    if (mode === 'dict'){ koStartDict(); return; }
    if (mode === 'vocab'){ koStartVocab(); return; }
    if (mode === 'read'){ koOpenReadList(); return; }
    if (mode === 'diag'){ koStartDiag(); return; }
  }

  /* ======================================================================
     1) 자모 타일 받아쓰기
     ====================================================================== */
  function koDictPickRound(){
    var audio = [], extra = [];
    var haveAudio = koDictAudioOn();
    for (var i = 0; i < QUESTIONS.length; i++){
      var q = QUESTIONS[i];
      if (koSyllableCount(q.answer) > 3) continue;
      if (haveAudio && KO_AUDIO.words[q.id]) audio.push(q);
      else if (q.cardType === 'image') extra.push(q);
    }
    var list = [];
    shuffle(audio);
    shuffle(extra);
    if (audio.length && extra.length){
      var wantA = Math.min(6, audio.length);
      var wantE = Math.min(KO_DICT_ROUND - wantA, extra.length);
      for (i = 0; i < wantA; i++) list.push({ kind: 'dict', q: audio[i], hasAudio: true });
      for (i = 0; i < wantE; i++) list.push({ kind: 'dict', q: extra[i], hasAudio: false });
    } else {
      var all = audio.length ? audio : extra;
      var n = Math.min(KO_DICT_ROUND, all.length);
      for (i = 0; i < n; i++) list.push({ kind: 'dict', q: all[i], hasAudio: haveAudio && !!(KO_AUDIO.words[all[i].id]) });
    }
    shuffle(list);
    return list;
  }

  function koDictNewState(item){
    var q = item.q;
    var syls = koDecompose(q.answer);
    var built = [];
    for (var i = 0; i < syls.length; i++){
      if (syls[i].space) built.push({ space: true });
      else built.push({ cho: null, jung: null, jong: null });
    }
    var st = { syls: syls, built: built, active: -1, done: false, wrong: 0, hint: false, hintPos: null, hintVal: null, solved: false, doneSyls: {}, flash: null };
    for (var k = 0; k < syls.length; k++){
      if (!syls[k].space){ st.active = k; break; }
    }
    item.dict = st;
    return st;
  }

  function koDictNextIndex(st, from){
    for (var i = from + 1; i < st.syls.length; i++) if (!st.syls[i].space) return i;
    return -1;
  }

  function koBlankSentenceHtml(q){
    var s = esc(String(q.sentence || ''));
    return s.replace(/___/g, '<span class="ko-blank">?</span>');
  }

  function koDictStageHtml(item){
    var q = item.q;
    var img = qImg(q);
    var html = '';
    if (img){
      html += '<div class="ko-dict-pic clay"><img src="' + img + '" alt="" width="120" height="120"></div>';
    }
    html += '<p class="ko-dict-sent">' + koBlankSentenceHtml(q) + '</p>';
    if (item.hasAudio && koDictAudioOn()){
      html += '<div class="ko-audio-row" id="ko-audio-row">' +
        '<button type="button" class="ko-speaker-btn" id="ko-play-word">' + ICON_SPEAKER + '<span>다시 듣기</span></button>' +
        '<button type="button" class="ko-slow-btn" id="ko-play-slow">🐢 느리게 0.75x</button>' +
      '</div>';
    } else {
      html += '<p class="ko-dict-noaudio">' + (img ? '그림과 문장을 보고 빈칸 낱말을 만들어 봐요.' : '문장을 보고 빈칸 낱말을 만들어 봐요.') + '</p>';
    }
    return html;
  }

  function koDictHtml(item){
    var q = item.q;
    var st = item.dict;
    var boxes = '';
    for (var i = 0; i < st.syls.length; i++){
      var sy = st.syls[i];
      if (sy.space){ boxes += '<span class="ko-syl-space" aria-hidden="true"></span>'; continue; }
      var cls = 'ko-syl-box';
      if (st.doneSyls[i]) cls += ' is-done';
      if (i === st.active) cls += ' is-active';
      var b = st.built[i];
      var fl = st.flash && i === st.active ? st.flash : null;
      var choTxt = b.cho === null ? '·' : b.cho;
      var jungTxt = b.jung === null ? '·' : b.jung;
      var jongTxt = b.jong === null ? '·' : (b.jong === '' ? '없음' : b.jong);
      boxes += '<span class="' + cls + '" data-syl="' + i + '">' +
        '<span class="ko-jamo-slot slot-cho' + (fl && fl.cho ? ' is-wrong' : '') + '">' + esc(choTxt) + '</span>' +
        '<span class="ko-jamo-slot slot-jung' + (fl && fl.jung ? ' is-wrong' : '') + '">' + esc(jungTxt) + '</span>' +
        '<span class="ko-jamo-slot slot-jong' + (fl && fl.jong ? ' is-wrong' : '') + '">' + esc(jongTxt) + '</span>' +
      '</span>';
    }
    var tray = '';
    var cur = st.syls[st.active];
    if (cur && !st.doneSyls[st.active]){
      var seedBase = q.id + ':' + st.active;
      var rows = [
        { pos: 'cho', label: '첫소리', ans: KO_CHO[cur.cho], all: KO_CHO, opts: koTileOptions(KO_CHO[cur.cho], KO_CHO, seedBase + ':cho') },
        { pos: 'jung', label: '가운데', ans: KO_JUNG[cur.jung], all: KO_JUNG, opts: koTileOptions(KO_JUNG[cur.jung], KO_JUNG, seedBase + ':jung') },
        { pos: 'jong', label: '받침', ans: KO_JONG[cur.jong], all: KO_JONG, opts: koTileOptions(KO_JONG[cur.jong], KO_JONG, seedBase + ':jong') }
      ];
      for (var r = 0; r < rows.length; r++){
        var row = rows[r];
        tray += '<div class="ko-tile-row" data-pos="' + row.pos + '"><span class="ko-tile-label">' + row.label + '</span>';
        for (var t = 0; t < row.opts.length; t++){
          var val = row.opts[t];
          var txt = val === '' ? '없음' : val;
          var extraCls = '';
          if (val === '') extraCls += ' is-none';
          if (st.hintPos === row.pos && st.hintVal === val) extraCls += ' is-hint';
          tray += '<button type="button" class="ko-tile' + extraCls + '" data-pos="' + row.pos + '" data-val="' + esc(val) + '">' + esc(txt) + '</button>';
        }
        tray += '</div>';
      }
    }
    return '<div id="ko-dict-boxes" class="ko-syl-boxes" aria-label="낱말 칸">' + boxes + '</div>' +
      '<div id="ko-dict-tray" class="ko-tile-tray">' + tray + '</div>' +
      '<div class="ko-dict-tools">' +
        '<button type="button" class="ko-tool-btn" id="ko-dict-back">⌫ 지우기</button>' +
        '<button type="button" class="ko-tool-btn" id="ko-dict-hint">💡 힌트</button>' +
      '</div>';
  }

  function koDictBind(item){
    var box = $('ko-choices');
    if (!box) return;
    var tiles = box.querySelectorAll('.ko-tile');
    for (var i = 0; i < tiles.length; i++){
      tiles[i].onclick = function(){ koDictTap(this.getAttribute('data-pos'), this.getAttribute('data-val')); };
    }
    if ($('ko-dict-back')) $('ko-dict-back').onclick = koDictBack;
    if ($('ko-dict-hint')) $('ko-dict-hint').onclick = koDictHint;
  }

  function koDictRender(item, fbKind){
    var box = $('ko-choices');
    if (!box) return;
    box.innerHTML = koDictHtml(item);
    koDictBind(item);
    if (fbKind === 'retry'){
      var st = item.dict;
      var which = [];
      if (st.flash && st.flash.cho) which.push('첫소리');
      if (st.flash && st.flash.jung) which.push('가운데 소리');
      if (st.flash && st.flash.jong) which.push('받침');
      var q = item.q;
      var fb = $('ko-feedback');
      fb.className = 'feedback show no';
      fb.innerHTML = '<div class="fb-title">아쉬워요! ' + esc(which.join('·')) + '를 다시 봐요.</div>' +
        '<div><span class="fb-rule">' + esc(q.rule) + '</span></div>' +
        '<p class="fb-tip">' + esc(q.tip) + '</p>';
    } else if (fbKind === 'hint'){
      var st2 = item.dict;
      var label = st2.hintPos === 'cho' ? '첫소리' : (st2.hintPos === 'jung' ? '가운데 소리' : '받침');
      var txt = st2.hintVal === '' ? '받침은 없어요.' : (label + '는 \'' + st2.hintVal + '\'예요.');
      var fb2 = $('ko-feedback');
      fb2.className = 'feedback show';
      fb2.innerHTML = '<div class="fb-title">힌트: ' + esc(txt) + '</div><p class="fb-tip">반짝이는 타일을 눌러 봐요.</p>';
    } else if (fbKind === 'good'){
      var fb3 = $('ko-feedback');
      fb3.className = 'feedback show ok';
      fb3.innerHTML = '<div class="fb-title">한 글자 완성!</div><p class="fb-tip">다음 글자도 만들어 봐요.</p>';
    }
  }

  function koDictTap(pos, val){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-dict') return;
    var item = r.qs[r.i];
    var st = item.dict;
    if (!st || st.solved) return;
    var sy = st.syls[st.active];
    if (!sy || st.doneSyls[st.active]) return;
    var b = st.built[st.active];
    if (b[pos] === val) return;
    b[pos] = val;
    st.hintPos = null;
    st.flash = null;
    if (b.cho !== null && b.jung !== null && b.jong !== null){
      var okSyl = (b.cho === KO_CHO[sy.cho] && b.jung === KO_JUNG[sy.jung] && b.jong === KO_JONG[sy.jong]);
      if (okSyl){
        st.doneSyls[st.active] = true;
        var nx = koDictNextIndex(st, st.active);
        if (nx === -1){
          st.solved = true;
          koDictFinish(item, st);
          return;
        }
        st.active = nx;
        koDictRender(item, 'good');
        return;
      }
      st.wrong += 1;
      var bad = {};
      if (b.cho !== KO_CHO[sy.cho]){ bad.cho = true; b.cho = null; }
      if (b.jung !== KO_JUNG[sy.jung]){ bad.jung = true; b.jung = null; }
      if (b.jong !== KO_JONG[sy.jong]){ bad.jong = true; b.jong = null; }
      st.flash = bad;
      koDictRender(item, 'retry');
      return;
    }
    koDictRender(item, null);
  }

  function koDictBack(){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-dict') return;
    var item = r.qs[r.i];
    var st = item.dict;
    if (!st || st.solved) return;
    var b = st.built[st.active];
    if (!b) return;
    if (b.jong !== null) b.jong = null;
    else if (b.jung !== null) b.jung = null;
    else if (b.cho !== null) b.cho = null;
    else {
      var prev = -1;
      for (var i = st.active - 1; i >= 0; i--){
        if (!st.syls[i].space){ prev = i; break; }
      }
      if (prev >= 0){
        st.doneSyls[prev] = false;
        st.built[prev] = { cho: null, jung: null, jong: null };
        st.active = prev;
      }
    }
    st.flash = null;
    st.hintPos = null;
    koDictRender(item, null);
  }

  function koDictHint(){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-dict') return;
    var item = r.qs[r.i];
    var st = item.dict;
    if (!st || st.solved) return;
    var sy = st.syls[st.active];
    if (!sy) return;
    var b = st.built[st.active];
    var pos = b.cho === null ? 'cho' : (b.jung === null ? 'jung' : 'jong');
    var val = pos === 'cho' ? KO_CHO[sy.cho] : (pos === 'jung' ? KO_JUNG[sy.jung] : KO_JONG[sy.jong]);
    st.hint = true;
    st.hintPos = pos;
    st.hintVal = val;
    st.flash = null;
    koDictRender(item, 'hint');
  }

  function koDictFinish(item, st){
    var r = state.koRound;
    var ok = st.wrong === 0;
    r.results.push({ id: item.q.id, ok: ok });
    if (ok) r.score++;
    else r.mistakes.push({ q: item.q });
    koSrsWrite('d:' + item.q.id, ok);
    koDictStatsAdd(ok);
    var q = item.q;
    var fb = $('ko-feedback');
    fb.className = 'feedback show ok';
    fb.innerHTML = '<div class="fb-title">' + (ok ? '딩동댕! <strong>' + esc(q.answer) + '</strong>' : '완성! <strong>' + esc(q.answer) + '</strong>') + '</div>' +
      '<div><span class="fb-rule">' + esc(q.rule) + '</span></div>' +
      '<p class="fb-tip">' + esc(q.tip) + '</p>' +
      (item.hasAudio && koDictAudioOn()
        ? '<div class="ko-fb-audio"><button type="button" class="ko-speaker-btn" id="ko-fb-replay">' + ICON_SPEAKER + '<span>다시 듣기</span></button><button type="button" class="ko-slow-btn" id="ko-fb-slow">🐢 느리게 0.75x</button></div>'
        : '');
    if ($('ko-fb-replay')) $('ko-fb-replay').onclick = function(){ koPlayWord(item, false); };
    if ($('ko-fb-slow')) $('ko-fb-slow').onclick = function(){ koPlayWord(item, true); };
    koDictRender(item, null);
    if (ok){ popEn(true); fireBurst(); } else { popEn(false); }
    var last = (r.i === r.qs.length - 1);
    koSetNext(last ? '결과 보기' : '다음 문제', koNextQuestion);
  }

  function koPlayWord(item, slow){
    if (!item.hasAudio || !koDictAudioOn()) return;
    var clip = KO_AUDIO.words[item.q.id];
    if (!clip) return;
    koPlayClip('dict', clip, slow);
  }

  function koRenderDictQuestion(){
    var r = state.koRound;
    var item = r.qs[r.i];
    if (!item.dict) koDictNewState(item);
    $('ko-play-chip').textContent = '자모 받아쓰기';
    $('ko-play-count').textContent = (r.i + 1) + ' / ' + r.qs.length;
    koProgress(r.i, r.qs.length);
    $('ko-prompt').textContent = '문장을 읽고, 빈칸 낱말을 자모 타일로 만들어 봐!';
    $('ko-stage').innerHTML = '<div class="ko-dict-card clay">' + koDictStageHtml(item) + '</div>';
    if ($('ko-play-word')) $('ko-play-word').onclick = function(){ koPlayWord(item, false); };
    if ($('ko-play-slow')) $('ko-play-slow').onclick = function(){ koPlayWord(item, true); };
    var fb = $('ko-feedback');
    fb.className = 'feedback';
    fb.innerHTML = '';
    koDictRender(item, null);
    koHideNext();
  }

  function koStartDict(){
    hideToast();
    state.subject = 'ko';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = 'play';
    state.koRound = { mode: 'ko-dict', qs: koDictPickRound(), i: 0, score: 0, mistakes: [], results: [], locked: false };
    if (!state.koRound.qs.length){ state.koScreen = null; renderToday(); return; }
    showTab('today');
    koRenderDictQuestion();
    syncScreens();
    scrollTop();
  }

  /* ======================================================================
     2) 어휘 관계 300문항
     ====================================================================== */
  function koVocabPickRound(list){
    var items = (list && list.length) ? list : (KO_VOCAB ? KO_VOCAB.items : []);
    var byRel = { antonym: [], synonym: [], category: [] };
    for (var i = 0; i < items.length; i++){
      if (byRel[items[i].rel]) byRel[items[i].rel].push(items[i]);
    }
    shuffle(byRel.antonym);
    shuffle(byRel.synonym);
    shuffle(byRel.category);
    var qs = [];
    if (list && list.length){
      var n = Math.min(KO_VOCAB_ROUND, items.length);
      for (var m = 0; m < n; m++) qs.push({ kind: 'vocab', item: items[m], answered: false });
      return qs;
    }
    var want = { antonym: 4, synonym: 3, category: 3 };
    var keys = ['antonym', 'synonym', 'category'];
    for (var k = 0; k < keys.length; k++){
      var key = keys[k];
      for (var j = 0; j < want[key] && j < byRel[key].length; j++){
        qs.push({ kind: 'vocab', item: byRel[key][j], answered: false });
      }
    }
    shuffle(qs);
    return qs;
  }

  function koVocabRenderChoices(v){
    var html = '<div class="ko-vocab-choices">';
    for (var c = 0; c < v.choices.length; c++){
      html += '<button type="button" class="ko-choice clay" data-ko-i="' + c + '"><span class="ko-choice-word">' + esc(v.choices[c]) + '</span></button>';
    }
    html += '</div>';
    return html;
  }

  function koRenderVocabQuestion(){
    var r = state.koRound;
    var it = r.qs[r.i];
    var v = it.item;
    $('ko-play-chip').textContent = '어휘 관계';
    $('ko-play-count').textContent = (r.i + 1) + ' / ' + r.qs.length;
    koProgress(r.i, r.qs.length);
    var relName = (KO_VOCAB && KO_VOCAB.relNames && KO_VOCAB.relNames[v.rel]) || '어휘';
    var lvName = (KO_VOCAB && KO_VOCAB.levels && KO_VOCAB.levels[v.level]) || v.level;
    $('ko-prompt').textContent = '뜻이 어떤 낱말인지 골라 봐!';
    $('ko-stage').innerHTML =
      '<div class="ko-vocab-card clay">' +
        '<div class="ko-vocab-chips"><span class="ko-vocab-chip">' + esc(relName) + '</span><span class="ko-vocab-level">' + esc(lvName) + '</span></div>' +
        '<p class="ko-vocab-stem">' + esc(v.stem) + '</p>' +
      '</div>';
    $('ko-choices').innerHTML = koVocabRenderChoices(v);
    var fb = $('ko-feedback');
    fb.className = 'feedback';
    fb.innerHTML = '';
    var btns = $('ko-choices').querySelectorAll('.ko-choice');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = function(){ koVocabAnswer(parseInt(this.getAttribute('data-ko-i'), 10)); };
    }
    koHideNext();
  }

  function koVocabAnswer(idx){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-vocab') return;
    var it = r.qs[r.i];
    if (it.answered) return;
    it.answered = true;
    var v = it.item;
    var picked = v.choices[idx];
    var ok = (picked === v.answer);
    var btns = $('ko-choices').querySelectorAll('.ko-choice');
    for (var i = 0; i < btns.length; i++){
      var val = v.choices[parseInt(btns[i].getAttribute('data-ko-i'), 10)];
      btns[i].disabled = true;
      if (val === v.answer) btns[i].classList.add('is-right');
      else if (val === picked) btns[i].classList.add('is-wrong');
    }
    if (ok){ r.score++; popEn(true); fireBurst(); } else { r.mistakes.push(v); popEn(false); }
    r.results.push({ id: v.id, rel: v.rel, ok: ok });
    koSrsWrite('v:' + v.id, ok);
    koVocabStatsAdd(v, ok);
    var fb = $('ko-feedback');
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = '<div class="fb-title">' + (ok ? '딩동댕!' : '아쉬워요! 정답은 <strong>' + esc(v.answer) + '</strong>') + '</div>' +
      '<p class="fb-tip"><strong>왜?</strong> ' + esc(v.tip) + '</p>';
    var last = (r.i === r.qs.length - 1);
    koSetNext(last ? '결과 보기' : '다음 문제', koNextQuestion);
  }

  function koStartVocab(){
    if (!KO_VOCAB) return;
    hideToast();
    state.subject = 'ko';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = 'play';
    state.koRound = { mode: 'ko-vocab', qs: koVocabPickRound(), i: 0, score: 0, mistakes: [], results: [] };
    if (!state.koRound.qs.length){ state.koScreen = null; renderToday(); return; }
    showTab('today');
    koRenderVocabQuestion();
    syncScreens();
    scrollTop();
  }

  /* ---------- 어휘 SRS 복습(복습 탭) ---------- */
  function koVocabCardMap(){
    var out = {};
    if (!KO_VOCAB) return out;
    var byIdV = {};
    for (var i = 0; i < KO_VOCAB.items.length; i++) byIdV[KO_VOCAB.items[i].id] = KO_VOCAB.items[i];
    try {
      for (var j = 0; j < localStorage.length; j++){
        var k = localStorage.key(j);
        if (!k || k.indexOf(KEY_KO_CARD + 'v:') !== 0) continue;
        var id = k.slice((KEY_KO_CARD + 'v:').length);
        if (!byIdV[id]) continue;
        var c = normalizeCard(readJSON(k));
        if (c) out[id] = { card: c, item: byIdV[id] };
      }
    } catch (e) {}
    return out;
  }

  function koVocabReviewItems(now){
    var map = koVocabCardMap();
    var due = [];
    for (var id in map){
      if (!map.hasOwnProperty(id)) continue;
      if (map[id].card.due <= now) due.push(map[id]);
    }
    due.sort(function(a, b){ return (a.card.box - b.card.box) || (a.card.due - b.card.due); });
    return due;
  }

  function koVocabReviewHtml(now){
    if (!KO_VOCAB) return '';
    var map = koVocabCardMap();
    var ids = Object.keys(map);
    if (!ids.length) return '';
    var due = koVocabReviewItems(now);
    var learning = 0, master = 0;
    for (var i = 0; i < ids.length; i++){
      if (map[ids[i]].card.box === 5) master++; else learning++;
    }
    return '<section class="ma-srs-group ko-vocab-srs" id="ko-vocab-review-block">' +
      '<div class="ma-srs-head"><h2 class="page-title">국어 어휘 복습</h2><span class="count-pill ma-count">' + ids.length + '개 카드</span></div>' +
      '<p class="ma-srs-meta">익히는 중 ' + learning + '개 · 마스터 ' + master + '개 · 지금 복습 ' + due.length + '개</p>' +
      '<div class="review-cta clay">' +
        '<div class="review-cta-text"><strong>' + (due.length ? '지금 복습할 어휘 카드가 ' + due.length + '개 있어요' : '지금 복습할 어휘 카드가 없어요') + '</strong><span>어휘 관계에서 틀린 문항은 오늘 다시, 맞힌 문항은 점점 멀리 다시 만나요.</span></div>' +
        '<button type="button" class="btn-primary" id="btn-ko-vocab-review"' + (due.length === 0 ? ' disabled' : '') + '>어휘 복습 시작하기' + (due.length ? ' (' + Math.min(KO_VOCAB_ROUND, due.length) + '문제)' : '') + '</button>' +
      '</div>' +
    '</section>';
  }

  function koStartVocabReview(){
    if (!KO_VOCAB) return;
    var due = koVocabReviewItems(Date.now());
    if (!due.length) return;
    var n = Math.min(KO_VOCAB_ROUND, due.length);
    var list = [];
    for (var i = 0; i < n; i++) list.push(due[i].item);
    hideToast();
    state.subject = 'ko';
    state.tab = 'today';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = 'play';
    state.koRound = { mode: 'ko-vocab', qs: koVocabPickRound(list), i: 0, score: 0, mistakes: [], results: [], review: true };
    showTab('today');
    koRenderVocabQuestion();
    syncScreens();
    scrollTop();
  }

  function bindKoReview(box){
    var btn = $('btn-ko-vocab-review');
    if (btn) btn.onclick = koStartVocabReview;
  }

  /* ======================================================================
     3) 짧은 글 읽기 40편
     ====================================================================== */
  function koReadPassageById(rid){
    if (!KO_READ) return null;
    for (var i = 0; i < KO_READ.passages.length; i++) if (KO_READ.passages[i].id === rid) return KO_READ.passages[i];
    return null;
  }

  function koReadNextId(rid){
    if (!KO_READ) return rid;
    var list = KO_READ.passages;
    for (var i = 0; i < list.length; i++) if (list[i].id === rid) return list[(i + 1) % list.length].id;
    return list.length ? list[0].id : rid;
  }

  function koPlayRead(p, slow){
    if (!KO_AUDIO || !KO_AUDIO.read) return;
    var clip = KO_AUDIO.read[p.id];
    if (!clip) return;
    koPlayClip('read', clip, slow);
  }

  function koRenderRead(){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-read') return;
    var p = r.p;
    var lv = (KO_READ && KO_READ.levels && KO_READ.levels[p.level]) || { name: p.level };
    $('ko-play-chip').textContent = '읽기 ' + p.level;
    $('ko-play-count').textContent = (r.phase === 'read' ? '읽는 중' : '확인 문제');
    koProgress(r.phase === 'read' ? 0 : 1, 2);
    var hasAud = !!(KO_AUDIO && KO_AUDIO.read && KO_AUDIO.read[p.id]);
    var sents = '';
    for (var i = 0; i < p.sentences.length; i++){
      sents += '<p class="ko-read-sent">' + esc(p.sentences[i]) + '</p>';
    }
    $('ko-stage').innerHTML =
      '<article class="ko-read-article clay">' +
        '<div class="ko-read-head"><span class="ko-read-level">' + esc(p.level + ' ' + (lv.name || '')) + '</span><h3 class="ko-read-title">' + esc(p.title) + '</h3></div>' +
        sents +
        (hasAud
          ? '<div class="ko-audio-row" id="ko-read-audio-row"><button type="button" class="ko-speaker-btn" id="ko-read-play">' + ICON_SPEAKER + '<span>듣기</span></button><button type="button" class="ko-slow-btn" id="ko-read-slow">🐢 느리게 0.75x</button></div>'
          : '') +
      '</article>';
    if ($('ko-read-play')) $('ko-read-play').onclick = function(){ koPlayRead(p, false); };
    if ($('ko-read-slow')) $('ko-read-slow').onclick = function(){ koPlayRead(p, true); };
    var fb = $('ko-feedback');
    fb.className = 'feedback';
    fb.innerHTML = '';
    if (r.phase === 'read'){
      $('ko-prompt').textContent = '소리 내어 읽어 보고, 다 읽었으면 버튼을 눌러요.';
      $('ko-choices').innerHTML = '<button type="button" class="ko-read-done clay" id="ko-read-done">읽었어요!</button>';
      if ($('ko-read-done')) $('ko-read-done').onclick = koReadDone;
    } else {
      $('ko-prompt').textContent = p.question.q;
      $('ko-choices').innerHTML = koVocabRenderChoices(p.question);
      var btns = $('ko-choices').querySelectorAll('.ko-choice');
      for (var b = 0; b < btns.length; b++){
        btns[b].onclick = function(){ koReadAnswer(parseInt(this.getAttribute('data-ko-i'), 10)); };
      }
    }
    koHideNext();
  }

  function koOpenRead(rid){
    var p = koReadPassageById(rid);
    if (!p) return;
    koStopAudio();
    state.subject = 'ko';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = 'play';
    state.koRound = { mode: 'ko-read', p: p, rid: p.id, phase: 'read', answered: false, ok: false };
    showTab('today');
    koRenderRead();
    syncScreens();
    scrollTop();
  }

  function koReadDone(){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-read' || r.phase !== 'read') return;
    r.phase = 'q';
    koReadRecordRead(r.p);
    koRenderRead();
    scrollTop();
  }

  function koReadAnswer(idx){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-read' || r.answered) return;
    r.answered = true;
    var p = r.p;
    var q = p.question;
    var picked = q.choices[idx];
    var ok = (picked === q.answer);
    r.ok = ok;
    var btns = $('ko-choices').querySelectorAll('.ko-choice');
    for (var i = 0; i < btns.length; i++){
      var v = q.choices[parseInt(btns[i].getAttribute('data-ko-i'), 10)];
      btns[i].disabled = true;
      if (v === q.answer) btns[i].classList.add('is-right');
      else if (v === picked) btns[i].classList.add('is-wrong');
    }
    if (ok){ popEn(true); fireBurst(); } else { popEn(false); }
    koReadRecordAnswer(p, ok);
    addHistory({ mode: 'ko-read', sub: 'ko', score: ok ? 1 : 0, total: 1 });
    touchStreak();
    var fb = $('ko-feedback');
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = '<div class="fb-title">' + (ok ? '딩동댕!' : '아쉬워요! 정답은 <strong>' + esc(q.answer) + '</strong>') + '</div>' +
      '<p class="fb-tip">' + esc(q.exp) + '</p>' +
      '<div class="ko-read-actions">' +
        '<button type="button" class="btn-primary" id="ko-read-next">다음 글 →</button>' +
        '<button type="button" class="btn-2" id="ko-read-list">목록으로</button>' +
      '</div>';
    if ($('ko-read-next')) $('ko-read-next').onclick = function(){ koOpenRead(koReadNextId(p.id)); };
    if ($('ko-read-list')) $('ko-read-list').onclick = function(){ koOpenReadList(); };
    // 피드백의 다음 글/목록 버튼이 하단 독에 가리지 않게 살짝 올려 준다 (360×640)
    try {
      if (fb.getBoundingClientRect && document.querySelector && window.scrollBy){
        var dkEl = document.querySelector('.dock');
        if (dkEl && dkEl.getBoundingClientRect){
          var fr = fb.getBoundingClientRect();
          var dr = dkEl.getBoundingClientRect();
          if (fr.bottom > dr.top - 6) window.scrollBy(0, fr.bottom - dr.top + 10);
        }
      }
    } catch (e) {}
  }

  function koOpenReadList(){
    koStopAudio();
    state.subject = 'ko';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = 'readlist';
    state.koRound = null;
    hideToast();
    koHideNext();
    showTab('today');
    koRenderReadList();
    syncScreens();
    scrollTop();
  }

  function koRenderReadList(){
    if (!KO_READ) return;
    var box = $('ko-readlist');
    if (!box) return;
    var st = koReadStats();
    var pct = st.answered ? Math.round(st.correct / st.answered * 100) : 0;
    var filter = state.koReadFilter || 'all';
    var readN = 0;
    var opts = [['all', '전체 40편'], ['L1', '쉬움 15'], ['L2', '보통 15'], ['L3', '어려움 10']];
    var chips = '';
    for (var o = 0; o < opts.length; o++){
      chips += '<button type="button" class="ko-read-chip' + (filter === opts[o][0] ? ' is-on' : '') + '" data-read-filter="' + opts[o][0] + '">' + opts[o][1] + '</button>';
    }
    var cards = '';
    for (var i = 0; i < KO_READ.passages.length; i++){
      var p = KO_READ.passages[i];
      var rec = koJsonObj(KO_READ_PREFIX + p.id);
      var read = (+rec.reads || 0) > 0;
      if (read) readN++;
      if (filter !== 'all' && p.level !== filter) continue;
      var lv = (KO_READ.levels && KO_READ.levels[p.level]) || { name: p.level };
      var qok = rec.qTotal ? (rec.qOk || 0) + '/' + rec.qTotal : '';
      cards += '<button type="button" class="ko-read-card clay' + (read ? ' is-read' : '') + '" data-rid="' + p.id + '">' +
        '<span class="ko-read-card-top"><span class="ko-read-card-title">' + esc(p.title) + '</span><span class="ko-read-badge lv-' + p.level + '">' + esc(p.level + ' ' + (lv.name || '')) + '</span></span>' +
        '<span class="ko-read-card-meta">' + p.sentences.length + '문장' + (read ? (' · 읽음' + (qok ? ' · 확인 ' + qok : '')) : '') + '</span>' +
      '</button>';
    }
    box.innerHTML =
      '<div class="ko-readlist-top">' +
        '<button type="button" class="subject-back" id="ko-readlist-back">← 국어 홈</button>' +
        '<div class="page-head"><h2 class="page-title">짧은 글 읽기</h2><span class="count-pill">40편</span></div>' +
      '</div>' +
      '<div class="ko-readlist-sum clay">' +
        '<strong>읽은 글 ' + readN + ' / ' + KO_READ.passages.length + '편</strong>' +
        '<span>' + (st.answered ? ('확인 문제 정답률 ' + pct + '% (' + st.correct + ' / ' + st.answered + ')') : '글을 다 읽고 확인 문제를 풀어 봐요') + '</span>' +
      '</div>' +
      '<div class="ko-read-filters" role="group" aria-label="읽기 단계">' + chips + '</div>' +
      '<div class="ko-read-grid" id="ko-read-grid">' + cards + '</div>';
    var fbtns = box.querySelectorAll('[data-read-filter]');
    for (var f = 0; f < fbtns.length; f++){
      fbtns[f].onclick = function(){ state.koReadFilter = this.getAttribute('data-read-filter'); koRenderReadList(); };
    }
    var rbtns = box.querySelectorAll('[data-rid]');
    for (var r = 0; r < rbtns.length; r++){
      rbtns[r].onclick = function(){ koOpenRead(this.getAttribute('data-rid')); };
    }
    if ($('ko-readlist-back')) $('ko-readlist-back').onclick = koQuit;
  }

  /* ======================================================================
     4) 배치 진단 12문항
     ====================================================================== */
  function koDiagPickRound(){
    var out = [];
    if (!KO_DIAG) return out;
    for (var i = 0; i < KO_DIAG.items.length; i++) out.push({ kind: 'diag', item: KO_DIAG.items[i], answered: false });
    return out;
  }

  function koRenderDiagQuestion(){
    var r = state.koRound;
    var it = r.qs[r.i];
    var d = it.item;
    $('ko-play-chip').textContent = '배치 진단';
    $('ko-play-count').textContent = (r.i + 1) + ' / ' + r.qs.length;
    koProgress(r.i, r.qs.length);
    var kindName = d.kind === 'spell' ? '맞춤법' : (d.kind === 'vocab' ? '어휘' : (d.kind === 'dict' ? '받아쓰기' : '읽기'));
    $('ko-prompt').textContent = '알고 있는 대로 골라 봐! 틀려도 괜찮아요.';
    $('ko-stage').innerHTML =
      '<div class="ko-vocab-card clay">' +
        '<div class="ko-vocab-chips"><span class="ko-vocab-chip">' + kindName + '</span><span class="ko-vocab-level">' + (d.tier === 1 ? '1단계' : (d.tier === 2 ? '2단계' : '3단계')) + '</span></div>' +
        '<p class="ko-vocab-stem">' + esc(d.stem) + '</p>' +
      '</div>';
    $('ko-choices').innerHTML = koVocabRenderChoices(d);
    var fb = $('ko-feedback');
    fb.className = 'feedback';
    fb.innerHTML = '';
    var btns = $('ko-choices').querySelectorAll('.ko-choice');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = function(){ koDiagAnswer(parseInt(this.getAttribute('data-ko-i'), 10)); };
    }
    koHideNext();
  }

  function koDiagAnswer(idx){
    var r = state.koRound;
    if (!r || r.mode !== 'ko-diag') return;
    var it = r.qs[r.i];
    if (it.answered) return;
    it.answered = true;
    var d = it.item;
    var picked = d.choices[idx];
    var ok = (picked === d.answer);
    var btns = $('ko-choices').querySelectorAll('.ko-choice');
    for (var i = 0; i < btns.length; i++){
      var v = d.choices[parseInt(btns[i].getAttribute('data-ko-i'), 10)];
      btns[i].disabled = true;
      if (v === d.answer) btns[i].classList.add('is-right');
      else if (v === picked) btns[i].classList.add('is-wrong');
    }
    if (ok){ r.score++; popEn(true); } else { popEn(false); }
    r.results.push({ id: d.id, kind: d.kind, ok: ok });
    var fb = $('ko-feedback');
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = '<div class="fb-title">' + (ok ? '맞았어요!' : '아쉬워요! 정답은 <strong>' + esc(d.answer) + '</strong>') + '</div>' +
      '<p class="fb-tip">' + esc(d.tip) + '</p>';
    var last = (r.i === r.qs.length - 1);
    koSetNext(last ? '결과 보기' : '다음 문제', koNextQuestion);
  }

  function koStartDiag(){
    if (!KO_DIAG) return;
    hideToast();
    state.subject = 'ko';
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = 'play';
    state.koRound = { mode: 'ko-diag', qs: koDiagPickRound(), i: 0, score: 0, mistakes: [], results: [] };
    if (!state.koRound.qs.length){ state.koScreen = null; renderToday(); return; }
    showTab('today');
    koRenderDiagQuestion();
    syncScreens();
    scrollTop();
  }

  function koDiagBand(correct, total){
    var bandId = correct >= 9 ? 'st3' : (correct >= 5 ? 'st2' : 'st1');
    var bands = (KO_DIAG && KO_DIAG.bands) || [];
    for (var i = 0; i < bands.length; i++) if (bands[i].id === bandId) return bands[i];
    return { id: bandId, band: bandId === 'st3' ? '어려움' : (bandId === 'st2' ? '보통' : '쉬움'), label: bandId === 'st3' ? '어려움 · 초2~3' : (bandId === 'st2' ? '보통 · 초1' : '쉬움 · 만5~6세'), sub: '' };
  }

  function koFinishDiag(r){
    var correct = r.score, total = r.qs.length;
    var b = koDiagBand(correct, total);
    var perCat = { spell: { a: 0, c: 0 }, vocab: { a: 0, c: 0 }, read: { a: 0, c: 0 } };
    for (var i = 0; i < r.results.length; i++){
      var res = r.results[i];
      var k = res.kind === 'spell' ? 'spell' : (res.kind === 'vocab' ? 'vocab' : 'read');
      perCat[k].a++;
      if (res.ok) perCat[k].c++;
    }
    var rec = {
      band: b.band, bandId: b.id, label: b.label || b.band, sub: b.sub || '',
      ts: Date.now(), correct: correct, total: total, perCat: perCat
    };
    try { localStorage.setItem(KEY_KO_PLACE, JSON.stringify(rec)); } catch (e) {}
    addHistory({ mode: 'ko-diag', sub: 'ko', score: correct, total: total });
    touchStreak();
    state.koScreen = 'result';
    koHideNext();
    syncScreens();
    var html = '<div class="result-card clay ko-result-card" id="ko-diag-result">' +
      '<span class="chip ko-result-chip">배치 진단</span>' +
      '<h2 class="ko-result-title">추천 단계: ' + esc(b.label || b.band) + '</h2>' +
      '<div class="ko-result-score"><span class="score-big">' + correct + '</span><span class="score-total"> / ' + total + '</span></div>' +
      '<p class="ko-result-msg">' + esc(b.sub || '') + '</p>' +
      '<p class="ko-result-note">맞춤법 ' + perCat.spell.c + '/' + perCat.spell.a + ' · 어휘 ' + perCat.vocab.c + '/' + perCat.vocab.a + ' · 읽기·받아쓰기 ' + perCat.read.c + '/' + perCat.read.a + '</p>' +
      '<p class="ko-result-note">이건 추천일 뿐이에요. 어떤 활동이든 원하는 대로 골라도 좋아요!</p>' +
      '<div class="ko-result-actions">' +
        '<button type="button" class="btn-primary" id="kores-home">국어 홈으로</button>' +
        '<button type="button" class="btn-2" id="kores-again">다시 진단</button>' +
      '</div>' +
    '</div>';
    $('ko-result').innerHTML = html;
    if ($('kores-home')) $('kores-home').onclick = koQuit;
    if ($('kores-again')) $('kores-again').onclick = koStartDiag;
    scrollTop();
  }

  /* ======================================================================
     공통: 다음 문제 · 결과 · 나가기
     ====================================================================== */
  function koNextQuestion(){
    var r = state.koRound;
    if (!r) return;
    r.i++;
    if (r.i >= r.qs.length){ koFinishRound(); return; }
    if (r.mode === 'ko-dict') koRenderDictQuestion();
    else if (r.mode === 'ko-vocab') koRenderVocabQuestion();
    else if (r.mode === 'ko-diag') koRenderDiagQuestion();
    scrollTop();
  }

  function koShowRoundResult(label, r){
    state.koScreen = 'result';
    koHideNext();
    syncScreens();
    var total = r.qs.length;
    var score = r.score;
    var pct = total ? Math.round(score / total * 100) : 0;
    var msg = pct >= 100 ? '모두 맞혔어요! 정말 잘했어요.' : (pct >= 70 ? '잘했어요! 조금만 더 하면 완벽해요.' : '한 문제씩 천천히 다시 해 봐요.');
    var html = '<div class="result-card clay ko-result-card">' +
      '<span class="chip ko-result-chip">' + esc(label) + '</span>' +
      '<h2 class="ko-result-title">한 판 끝!</h2>' +
      '<div class="ko-result-score"><span class="score-big">' + score + '</span><span class="score-total"> / ' + total + '</span></div>' +
      '<p class="ko-result-msg">' + esc(msg) + '</p>' +
      '<div class="ko-result-actions">' +
        '<button type="button" class="btn-primary" id="kores-home">국어 홈으로</button>' +
        '<button type="button" class="btn-2" id="kores-again">한 번 더</button>' +
      '</div>' +
    '</div>';
    $('ko-result').innerHTML = html;
    if ($('kores-home')) $('kores-home').onclick = koQuit;
    if ($('kores-again')) $('kores-again').onclick = function(){
      if (r.mode === 'ko-dict') koStartDict();
      else if (r.mode === 'ko-vocab') koStartVocab();
      else if (r.mode === 'ko-diag') koStartDiag();
    };
    scrollTop();
  }

  function koFinishRound(){
    var r = state.koRound;
    if (!r) return;
    koStopAudio();
    if (r.mode === 'ko-dict'){
      koDictStatsRoundDone();
      addHistory({ mode: 'ko-dict', sub: 'ko', score: r.score, total: r.qs.length });
      touchStreak();
      koShowRoundResult('자모 받아쓰기', r);
    } else if (r.mode === 'ko-vocab'){
      koVocabStatsRoundDone();
      addHistory({ mode: 'ko-vocab', sub: 'ko', score: r.score, total: r.qs.length });
      touchStreak();
      koShowRoundResult('어휘 관계', r);
    } else if (r.mode === 'ko-diag'){
      koFinishDiag(r);
    }
  }

  function koQuit(){
    koStopAudio();
    koHideNext();
    state.koRound = null;
    state.koScreen = null;
    renderToday();
    scrollTop();
  }

  function koInitBindings(){
    var qb = $('ko-btn-quit');
    if (qb) qb.addEventListener('click', koQuit);
  }

  // 테스트 하네스가 자모 분해·데이터를 읽을 수 있게 열어 둔다 (읽기 전용, 민감정보 없음)
  try {
    if (window.CWQ_TEST){
      window.CWQ_TEST.ko = {
        decompose: koDecompose,
        compose: koComposeChar,
        CHO: KO_CHO, JUNG: KO_JUNG, JONG: KO_JONG,
        tileOptions: koTileOptions,
        vocab: KO_VOCAB, read: KO_READ, diag: KO_DIAG, audio: KO_AUDIO
      };
    }
  } catch (e) {}
