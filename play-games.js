/* 말랑 놀이학습 5종 엔진 — 그림자 맞추기 · 도형 퍼즐 · 패턴 이어 붙이기 · 3컷 순서 배열 · 생활 안전 O/X
   데이터: play-games-data.js (window.CWQ_PLAY)
   index.html 인라인 스크립트가 init(hooks) 로 화면·상태·기록을 연결한다.
   외부 요청·이미지 추가 없음. 저장 키는 호스트의 기존 체계(cwq_history_* · cwq_streak · cwq_band)만 쓴다. */
(function(){
  'use strict';

  var DATA = window.CWQ_PLAY || null;
  var HOOKS = null;
  var cur = null;       // 진행 중인 라운드(호스트 state.pgRound 와 같은 객체)
  var pick = {};        // 3컷 순서 배열 임시 배정 { pos: 1|2|3 }

  var TIERS = ['easy', 'mid', 'hard'];
  var TIER_KO = { easy: '쉬움', mid: '보통', hard: '어려움' };

  function koSay(key, opts){
    if (!key || !HOOKS || typeof HOOKS.koSay !== 'function') return false;
    try { return !!HOOKS.koSay(key, opts); } catch (e) { return false; }
  }
  function koPrompt(key, opts){
    if (HOOKS && typeof HOOKS.koSetKey === 'function'){ try { HOOKS.koSetKey(key || null); } catch (e) {} }
    return koSay(key, opts);
  }
  function koStop(){
    if (HOOKS && typeof HOOKS.koStop === 'function'){ try { HOOKS.koStop(); } catch (e) {} }
  }
  function questionAudioKey(r, q){
    if (!r || !q) return null;
    if (r.game === 'shadow') return 'game.shadow.prompt';
    if (r.game === 'shape') return 'shape.' + q.puzzleId;
    if (r.game === 'pattern') return 'game.pattern.prompt';
    if (r.game === 'story') return 'game.story.prompt';
    if (r.game === 'safety') return 'safety.' + (q.safetyId || q.id);
    return null;
  }

  var SHAPE_KO = {
    circle: '원', triangle: '세모', square: '네모', rectangle: '직사각형', diamond: '마름모',
    pentagon: '오각형', hexagon: '육각형', star: '별', heart: '하트', semicircle: '반원'
  };
  var PAT_SHAPE_KO = {
    circle: '동그라미', triangle: '세모', square: '네모', diamond: '마름모',
    star: '별', heart: '하트', hexagon: '육각형', semicircle: '반원'
  };
  var COLOR_KO = {
    coral: '빨강', sky: '파랑', sun: '노랑', leaf: '초록',
    grape: '보라', mint: '민트', pink: '분홍', amber: '주황'
  };
  var COLOR_HEX = {
    coral: '#F28C6B', sky: '#8ECAE6', sun: '#FFD166', leaf: '#6FBF73',
    grape: '#B39DDB', mint: '#9BE3C8', pink: '#F7B5CA', amber: '#F4A261'
  };
  var CHOICE_TINTS = ['#8ECAE6', '#FFD166', '#F28C6B', '#9BE3C8', '#C7B8F5', '#F7B5CA'];

  function $(id){ return document.getElementById(id); }
  function escText(s){
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  /* v11 3D 클레이 그림 (clay-img-story.js · clay-img-safety.js 지연 로딩) — 없으면 기존 인라인 SVG 그대로 */
  function clayPlaySrc(kind, key){
    if (!key || !HOOKS || typeof HOOKS.clayPlayImg !== 'function') return '';
    try { return HOOKS.clayPlayImg(kind, key) || ''; } catch (e) { return ''; }
  }
  function storyArtHtml(storyId, cut){
    var src = clayPlaySrc('story', storyId + '_' + cut.trueOrder);
    if (src) return '<span class="pg-story-art"><img class="pg-story-img" src="' + src + '" alt="이야기 장면" draggable="false"></span>';
    return '<span class="pg-story-art" aria-hidden="true">' + cut.svg + '</span>';
  }
  function safetyArtHtml(q){
    var src = clayPlaySrc('safety', q.safetyId || q.id);
    if (src) return '<div class="pg-safety-art"><img class="pg-safety-img" src="' + src + '" alt="안전 상황 그림" draggable="false"></div>';
    return '<div class="pg-safety-art" aria-hidden="true">' + q.svg + '</div>';
  }
  function metaOf(id){
    if (!DATA || !DATA.games) return null;
    for (var i = 0; i < DATA.games.length; i++) if (DATA.games[i].id === id) return DATA.games[i];
    return null;
  }
  function recoTier(){
    if (HOOKS && typeof HOOKS.pathRecoTier === 'function'){
      var t = HOOKS.pathRecoTier();
      if (TIERS.indexOf(t) !== -1) return t;
    }
    return 'mid';
  }

  /* ---------- seeded RNG (테스트 결정론 · 매 판 새로움) ---------- */
  function hashSeed(str){
    var h = 2166136261;
    str = String(str);
    for (var i = 0; i < str.length; i++){ h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function mulberry32(a){
    return function(){
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function shuffle(arr, rng){
    for (var i = arr.length - 1; i > 0; i--){
      var j = Math.floor(rng() * (i + 1));
      var t = arr[i]; arr[i] = arr[j]; arr[j] = t;
    }
    return arr;
  }
  function pickN(arr, n, rng){
    var a = arr.slice();
    shuffle(a, rng);
    return a.slice(0, Math.min(n, a.length));
  }
  function pickOne(arr, rng){ return arr[Math.floor(rng() * arr.length) % arr.length]; }

  /* ---------- v13 스마트 출제 헬퍼 (호스트 공용 도우미 · 없으면 기본 동작) ---------- */
  function smartOrder(items, keyFn, rng, prevKeys){
    if (window.cwqSmartOrder) return window.cwqSmartOrder(items, keyFn, { rng: rng, prevKeys: prevKeys || null });
    var a = items.slice(); shuffle(a, rng); return a;
  }
  function pickBalanced(pool, n, keyFn, rng){
    if (!pool || !pool.length || n <= 0) return [];
    if (window.cwqPickBalanced) return window.cwqPickBalanced(pool, n, keyFn, { rng: rng });
    var a = pool.slice(); shuffle(a, rng); return a.slice(0, Math.min(n, a.length));
  }
  function balanceSlots(qs, rng){
    if (window.cwqBalanceSlots) return window.cwqBalanceSlots(qs, { rng: rng });
    return qs;
  }
  function paceRound(qs){
    if (window.cwqPaceRound) return window.cwqPaceRound(qs);
    for (var i = 0; i < qs.length; i++){ if (qs[i]) qs[i].bonus = (i === qs.length - 1); }
    return qs;
  }
  function prevFromMarker(marker){
    if (!marker) return null;
    var s = String(marker);
    if (s.indexOf('__ord:') !== 0) return null;
    return s.slice(6).split('|');
  }
  function praiseText(ok, soft){
    if (window.cwqPraise) return window.cwqPraise(ok, soft);
    return ok ? '딩동댕!' : '아쉬워요!';
  }

  /* ---------- 도형 SVG (인라인 · 100×100 좌표계) ---------- */
  function shapeInner(name){
    switch (name){
      case 'circle': return '<circle cx="50" cy="50" r="40"/>';
      case 'triangle': return '<polygon points="50,8 92,88 8,88"/>';
      case 'square': return '<rect x="12" y="12" width="76" height="76" rx="8"/>';
      case 'rectangle': return '<rect x="4" y="24" width="92" height="52" rx="8"/>';
      case 'diamond': return '<polygon points="50,4 96,50 50,96 4,50"/>';
      case 'pentagon': return '<polygon points="50,6 93,37 77,90 23,90 7,37"/>';
      case 'hexagon': return '<polygon points="25,10 75,10 95,50 75,90 25,90 5,50"/>';
      case 'star': return '<polygon points="50,5 61,35 94,37 68,57 77,90 50,72 23,90 32,57 6,37 39,35"/>';
      case 'heart': return '<path d="M50 88 C20 68 8 50 8 34 C8 18 20 10 32 10 C40 10 47 15 50 22 C53 15 60 10 68 10 C80 10 92 18 92 34 C92 50 80 68 50 88 Z"/>';
      case 'semicircle': return '<path d="M8 74 A42 42 0 0 1 92 74 Z"/>';
    }
    return '<circle cx="50" cy="50" r="30"/>';
  }
  function shapeSvg(name, color, cls){
    var col = color || CHOICE_TINTS[0];
    return '<svg class="' + (cls || 'pg-shape-svg') + '" viewBox="0 0 100 100" aria-hidden="true" focusable="false">' +
      '<g fill="' + col + '" stroke="#4B3B2E" stroke-width="4" stroke-linejoin="round">' + shapeInner(name) + '</g></svg>';
  }
  function blankSvg(answerName){
    return '<g class="pg-blank-shape" fill="rgba(255,255,255,0.55)" stroke="#4B3B2E" stroke-width="4" stroke-linejoin="round" stroke-dasharray="9 7">' +
      shapeInner(answerName) + '</g>';
  }
  function tokenSvg(t){
    var col = COLOR_HEX[t.color] || '#8ECAE6';
    var sc = (t.size || 1) * 0.78;
    var rot = t.rot || 0;
    return '<svg class="pg-token-svg" viewBox="0 0 100 100" aria-hidden="true" focusable="false">' +
      '<g transform="translate(50 50) rotate(' + rot + ') scale(' + sc + ') translate(-50 -50)" fill="' + col +
      '" stroke="#4B3B2E" stroke-width="4" stroke-linejoin="round">' + shapeInner(t.shape) + '</g></svg>';
  }
  function shapeHeroSvg(){
    return '<svg class="pg-shape-herosvg" viewBox="0 0 220 120" aria-hidden="true" focusable="false">' +
      '<g stroke="#4B3B2E" stroke-width="4" stroke-linejoin="round">' +
      '<circle cx="42" cy="60" r="26" fill="#8ECAE6"/>' +
      '<polygon points="110,26 140,88 80,88" fill="#FFD166"/>' +
      '<rect x="156" y="34" width="52" height="52" rx="8" fill="#F28C6B"/>' +
      '</g>' +
      '<circle cx="34" cy="54" r="3.4" fill="#4B3B2E"/><circle cx="50" cy="54" r="3.4" fill="#4B3B2E"/>' +
      '<path d="M34 68 q8 7 16 0" fill="none" stroke="#4B3B2E" stroke-width="3" stroke-linecap="round"/>' +
      '<circle cx="102" cy="68" r="3.2" fill="#4B3B2E"/><circle cx="118" cy="68" r="3.2" fill="#4B3B2E"/>' +
      '<path d="M102 78 q8 5 16 0" fill="none" stroke="#4B3B2E" stroke-width="3" stroke-linecap="round"/>' +
      '<circle cx="172" cy="54" r="3.4" fill="#4B3B2E"/><circle cx="190" cy="54" r="3.4" fill="#4B3B2E"/>' +
      '<path d="M172 70 q10 7 20 0" fill="none" stroke="#4B3B2E" stroke-width="3" stroke-linecap="round"/>' +
      '</svg>';
  }

  /* ---------- 홈 카드 대표 아이콘 ---------- */
  function gameIconSvg(kind){
    if (kind === 'shadow'){
      return '<svg viewBox="0 0 48 48" fill="currentColor" aria-hidden="true" focusable="false">' +
        '<path d="M24 8c-7.5 0-13 5-13 11 0 2.5 1 4.5 2.5 6-2.4 2-4.5 5.5-4.5 10 0 2 1.5 3.5 3.5 3.5h23c2 0 3.5-1.5 3.5-3.5 0-4.5-2.1-8-4.5-10 1.5-1.5 2.5-3.5 2.5-6 0-6-5.5-11-13-11z"/>' +
        '<path d="M11 13l-2-8 8 5M37 13l2-8-8 5" fill="currentColor"/>' +
        '<circle cx="19" cy="22" r="1.8" fill="#FFF7E8"/><circle cx="29" cy="22" r="1.8" fill="#FFF7E8"/></svg>';
    }
    if (kind === 'shape'){
      return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
        '<circle cx="18" cy="18" r="11" fill="currentColor" opacity=".9"/>' +
        '<polygon points="33,10 43,30 23,30" fill="currentColor" opacity=".65"/>' +
        '<rect x="11" y="27" width="24" height="14" rx="4" fill="currentColor" opacity=".45"/></svg>';
    }
    if (kind === 'pattern'){
      return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
        '<circle cx="10" cy="24" r="6" fill="currentColor"/><circle cx="23" cy="24" r="6" fill="currentColor" opacity=".55"/>' +
        '<circle cx="36" cy="24" r="6" fill="currentColor"/><circle cx="23" cy="24" r="2" fill="#FFF7E8"/></svg>';
    }
    if (kind === 'story'){
      return '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
        '<rect x="5" y="13" width="11" height="22" rx="3"/><rect x="18.5" y="8" width="11" height="32" rx="3"/><rect x="32" y="13" width="11" height="22" rx="3"/></svg>';
    }
    return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
      '<circle cx="24" cy="24" r="19" fill="currentColor" opacity=".25"/>' +
      '<path d="M14 24l7 7 13-14" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  }

  /* ---------- 라운드 빌드: 그림자 ---------- */
  function nearKeyOf(wordWord){ return wordWord; }
  function nearSet(){
    var m = {};
    var np = (DATA && DATA.shadow && DATA.shadow.near) ? DATA.shadow.near : [];
    for (var i = 0; i < np.length; i++){
      if (!np[i] || np[i].length < 2) continue;
      m[np[i][0] + '|' + np[i][1]] = 1;
      m[np[i][1] + '|' + np[i][0]] = 1;
    }
    return m;
  }
  function shadowDistractors(target, need, tier, rng, near){
    var words = DATA.shadow.words;
    var cands = [];
    for (var i = 0; i < words.length; i++){
      var w = words[i];
      if (w.id === target.id) continue;
      var score = 0;
      var sameTopic = (w.topic === target.topic);
      var isNear = !!near[nearKeyOf(target.w) + '|' + w.w];
      if (tier === 'easy'){
        if (sameTopic || isNear) continue;      // 외곽선이 뚜렷이 다른 보기
        score = 1 + rng();
      } else {
        score = (sameTopic ? 3 : 1) + (isNear ? 4 : 0) + rng() * 2;
      }
      cands.push({ w: w, s: score });
    }
    if (tier === 'easy' && cands.length < need){
      for (var j = 0; j < words.length; j++){
        if (words[j].id === target.id) continue;
        if (cands.some ? cands.some(function(c){ return c.w.id === words[j].id; }) : false) continue;
      }
    }
    cands.sort(function(a, b){ return b.s - a.s; });
    var out = [];
    for (var k = 0; k < cands.length && out.length < need; k++){
      if (tier === 'easy' || k < need + 2) out.push(cands[k].w);
    }
    if (out.length < need){
      for (var m = 0; m < words.length && out.length < need; m++){
        var ww = words[m];
        if (ww.id === target.id) continue;
        var dup = false;
        for (var q = 0; q < out.length; q++) if (out[q].id === ww.id) dup = true;
        if (!dup) out.push(ww);
      }
    }
    return out.slice(0, need);
  }
  function buildShadowQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var meta = metaOf('shadow');
    var words = DATA.shadow.words;
    var n = Math.min(meta.roundSize, words.length);
    var topicKey = function(w){ return w.topic || ''; };
    var freshWords = [];
    for (var f0 = 0; f0 < words.length; f0++){ if (!recent['sh:' + words[f0].id]) freshWords.push(words[f0]); }
    var srcWords = (freshWords.length >= n) ? freshWords : words;
    var picked;
    if (window.cwqPickBalanced){
      picked = window.cwqPickBalanced(srcWords, n, topicKey, { rng: rng });
    } else {
      picked = pickBalanced(srcWords, n, topicKey, rng);
    }
    picked = smartOrder(picked, topicKey, rng);
    var near = nearSet();
    var out = [];
    for (var i = 0; i < picked.length; i++){
      var t = picked[i];
      var cc = (tier === 'easy') ? 3 : 4;
      var distract = shadowDistractors(t, cc - 1, tier, rng, near);
      var choices = shuffle([t].concat(distract), rng);
      var ai = choices.indexOf(t);
      var tr = { flip: false, rot: 0 };
      if (tier === 'hard'){
        // hard: 반전과 회전을 번갈아(첫 문항의 시작 종류만 무작위) → 연속으로 같은 변형이 나오지 않음
        var kind = (i % 2 === 0) ? 'rot' : 'flip';
        if (i === 0 && rng() < 0.5) kind = (kind === 'flip') ? 'rot' : 'flip';
        if (kind === 'flip') tr.flip = true;
        else { var sign = rng() < 0.5 ? -1 : 1; tr.rot = sign * (15 + Math.floor(rng() * 11)); }
      }
      out.push({ type: 'shadow', target: t, choices: choices, answerIndex: ai, transform: tr });
    }
    balanceSlots(out, rng);
    paceRound(out);
    return out;
  }

  /* ---------- 라운드 빌드: 도형 퍼즐 ---------- */
  function buildShapeQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var pool = [];
    for (var i = 0; i < DATA.shape.length; i++) if (DATA.shape[i].tier === tier) pool.push(DATA.shape[i]);
    var meta = metaOf('shape');
    var n = Math.min(meta.roundSize, pool.length);
    var typeKey = function(p){ return p.type || ''; };
    var picked = pickBalanced(pool, n, typeKey, rng);
    if (window.cwqPickBalanced){
      picked = window.cwqPickBalanced(pool, n, typeKey, { rng: rng, recent: recent, recentKeyFn: function(p){ return 'sp:' + p.id; } });
    }
    picked = smartOrder(picked, typeKey, rng);
    var out = [];
    for (var k = 0; k < picked.length; k++){
      var p = picked[k];
      var choices = shuffle(p.choices.slice(), rng);
      out.push({
        type: p.type, puzzleId: p.id, prompt: p.prompt, fig: p.fig || null,
        choices: choices, answerIndex: choices.indexOf(p.answer), answer: p.answer, why: p.why
      });
    }
    balanceSlots(out, rng);
    paceRound(out);
    return out;
  }

  /* ---------- 라운드 빌드: 패턴 이어 붙이기 ---------- */
  function cloneToken(t){ return { shape: t.shape, color: t.color, size: t.size || 1, rot: t.rot || 0 }; }
  function tokenSig(t){
    return t.shape + '|' + t.color + '|' + Math.round((t.size || 1) * 100) + '|' + (((t.rot || 0) % 360 + 360) % 360);
  }
  function patternTokenLabel(t, variant){
    var s = (COLOR_KO[t.color] || t.color) + ' ' + (PAT_SHAPE_KO[t.shape] || t.shape);
    if (variant && variant.kind === 'size'){
      if ((t.size || 1) > 1.05) s = '큰 ' + s;
      else if ((t.size || 1) < 0.9) s = '작은 ' + s;
    }
    return s;
  }
  function makePatternDistractors(variant, full, blankIndex, correct, need, rng){
    var out = [];
    var seen = {};
    seen[tokenSig(correct)] = 1;
    function tryAdd(t){
      var sig = tokenSig(t);
      if (seen[sig]) return false;
      seen[sig] = 1;
      out.push(t);
      return true;
    }
    // 1) 같은 줄에 나온 다른 토큰(그럴듯한 오답)
    var idxs = [];
    for (var i = 0; i < full.length; i++) if (i !== blankIndex) idxs.push(i);
    shuffle(idxs, rng);
    for (var k = 0; k < idxs.length && out.length < need; k++){
      tryAdd(cloneToken(full[idxs[k]]));
    }
    // 2) 속성 변형 오답
    var allShapes = DATA.pattern.shapes, allColors = DATA.pattern.colors;
    var guard = 0;
    while (out.length < need && guard++ < 60){
      var t = cloneToken(correct);
      if (variant.kind === 'size'){
        var sizes = [0.62, 0.82, 1.02, 1.22];
        var pickS = sizes[Math.floor(rng() * sizes.length)];
        t.size = pickS;
      } else if (variant.kind === 'rot'){
        t.rot = ((t.rot || 0) + variant.step * (1 + Math.floor(rng() * 3))) % 360;
      } else if (variant.kind === 'dual'){
        if (rng() < 0.5) t.shape = pickOne(allShapes, rng);
        else t.color = pickOne(allColors, rng);
      } else if (variant.attr === 'color'){
        t.color = pickOne(allColors, rng);
      } else {
        t.shape = pickOne(allShapes, rng);
      }
      tryAdd(t);
    }
    return out.slice(0, need);
  }
  function genPatternQuestion(variant, rng){
    var shapes = DATA.pattern.shapes, colors = DATA.pattern.colors;
    var pat = variant.pat || null;
    var L = variant.length;
    var full = [];
    var ruleText = '';
    var cs = null, ss = null, base = null;
    if (variant.kind === 'cycle'){
      var distinct = 2;
      for (var d = 0; d < pat.length; d++) if (pat[d] + 1 > distinct) distinct = pat[d] + 1;
      if (variant.attr === 'color'){
        base = { shape: pickOne(shapes, rng) };
        cs = pickN(colors, distinct, rng);
        for (var i = 0; i < L; i++){
          full.push({ shape: base.shape, color: cs[pat[i % pat.length]], size: 1, rot: 0 });
        }
        ruleText = '색깔이 ' + cs.map(function(c){ return COLOR_KO[c] || c; }).join(' · ') + ' 순서로 되풀이돼요.';
      } else {
        base = { color: pickOne(colors, rng) };
        ss = pickN(shapes, distinct, rng);
        for (var j = 0; j < L; j++){
          full.push({ shape: ss[pat[j % pat.length]], color: base.color, size: 1, rot: 0 });
        }
        ruleText = '모양이 ' + ss.map(function(s){ return PAT_SHAPE_KO[s] || s; }).join(' · ') + ' 순서로 되풀이돼요.';
      }
    } else if (variant.kind === 'dual'){
      var sn = 0, cn = 0;
      for (var a = 0; a < variant.shape_pat.length; a++) if (variant.shape_pat[a] + 1 > sn) sn = variant.shape_pat[a] + 1;
      for (var b = 0; b < variant.color_pat.length; b++) if (variant.color_pat[b] + 1 > cn) cn = variant.color_pat[b] + 1;
      ss = pickN(shapes, sn, rng); cs = pickN(colors, cn, rng);
      for (var m = 0; m < L; m++){
        full.push({
          shape: ss[variant.shape_pat[m % variant.shape_pat.length]],
          color: cs[variant.color_pat[m % variant.color_pat.length]],
          size: 1, rot: 0
        });
      }
      ruleText = '모양은 ' + ss.map(function(s){ return PAT_SHAPE_KO[s] || s; }).join(' · ') + ', 색은 ' +
        cs.map(function(c){ return COLOR_KO[c] || c; }).join(' · ') + ' 순서로 함께 움직여요.';
    } else if (variant.kind === 'size'){
      var baseShape = pickOne(shapes, rng), baseColor = pickOne(colors, rng);
      var sizes = [0.62, 0.82, 1.02, 1.22];
      for (var u = 0; u < L; u++){
        var idx = u % sizes.length;
        if (variant.size_dir === 'down') idx = sizes.length - 1 - idx;
        full.push({ shape: baseShape, color: baseColor, size: sizes[idx], rot: 0 });
      }
      ruleText = (variant.size_dir === 'down') ? '한 칸씩 갈수록 점점 작아져요.' : '한 칸씩 갈수록 점점 커져요.';
    } else {   // rot
      var rShape = pickOne(shapes, rng), rColor = pickOne(colors, rng);
      for (var v = 0; v < L; v++){
        full.push({ shape: rShape, color: rColor, size: 1, rot: (v * variant.step) % 360 });
      }
      ruleText = '한 칸마다 ' + variant.step + '도씩 천천히 돌아가요.';
    }
    var blankIndex = (variant.blank === 'mid') ? Math.floor(L / 2) : (L - 1);
    var correct = cloneToken(full[blankIndex]);
    var cc = (variant.tier === 'easy') ? 3 : 4;
    var distract = makePatternDistractors(variant, full, blankIndex, correct, cc - 1, rng);
    var choices = shuffle([correct].concat(distract), rng);
    var answerIndex = -1;
    for (var c = 0; c < choices.length; c++){
      if (tokenSig(choices[c]) === tokenSig(correct)){ answerIndex = c; break; }
    }
    return {
      type: 'pattern', variantId: variant.id, variantKind: variant.kind,
      full: full, blankIndex: blankIndex, choices: choices, answerIndex: answerIndex,
      ruleText: ruleText, answerLabel: patternTokenLabel(correct, variant)
    };
  }
  function patternFamily(v){
    if (!v) return '';
    if (v.kind === 'cycle') return 'cycle:' + (v.attr || '') + ':' + ((v.pat || []).join(''));
    if (v.kind === 'dual') return 'dual:' + ((v.shape_pat || []).join('')) + '/' + ((v.color_pat || []).join(''));
    if (v.kind === 'size') return 'size:' + (v.size_dir || '');
    if (v.kind === 'rot') return 'rot:' + (v.step || '');
    return String(v.kind || '');
  }
  function buildPatternQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var vars = [];
    for (var i = 0; i < DATA.pattern.variants.length; i++) if (DATA.pattern.variants[i].tier === tier) vars.push(DATA.pattern.variants[i]);
    var meta = metaOf('pattern');
    var n = Math.min(meta.roundSize, vars.length);
    var blankKey = function(v){ return v.blank || 'end'; };
    var picked;
    if (window.cwqPickBalanced){
      picked = window.cwqPickBalanced(vars, n, blankKey, { rng: rng, recent: recent, recentKeyFn: function(v){ return 'pt:' + v.id; } });
    } else {
      picked = pickBalanced(vars, n, blankKey, rng);
    }
    picked = smartOrder(picked, function(v){ return [v.kind || '', patternFamily(v)]; }, rng);
    var out = [];
    for (var k = 0; k < picked.length; k++) out.push(genPatternQuestion(picked[k], rng));
    balanceSlots(out, rng);
    paceRound(out);
    return out;
  }

  /* ---------- 라운드 빌드: 3컷 순서 배열 ---------- */
  var STORY_THEME = { st_seed_flower: '성장', st_morning: '생활', st_rainbow: '날씨', st_chick: '성장', st_wash: '생활', st_apple: '음식', st_cake: '음식', st_snowman: '날씨', st_umbrella: '날씨', st_bus: '탈것', st_laundry: '집안일', st_letter: '마음', st_tomato: '성장', st_paper_plane: '놀이', st_sunflower: '성장', st_school_prep: '생활', st_brush_teeth: '생활', st_birthday: '축하' };
  function buildStoryQs(tier, rng, opts){
    opts = opts || {};
    var prevLast = null;
    var pm = opts.prevLast ? String(opts.prevLast) : '';
    if (pm.indexOf('__ord:') === 0) prevLast = pm.slice(6);
    var pool = [];
    for (var i = 0; i < DATA.story.length; i++) if (DATA.story[i].tier === tier) pool.push(DATA.story[i]);
    var meta = metaOf('story');
    var n = Math.min(meta.roundSize, pool.length);
    var recent = opts.recent || {};
    var fresh = pool.filter(function(st){ return !recent['st:' + st.id]; });
    var picked = pickN(fresh.length >= n ? fresh : pool, n, rng);
    picked = smartOrder(picked, function(st){ return STORY_THEME[st.id] || st.theme || ''; }, rng);
    if (picked.length > 1 && prevLast && picked[0].id === prevLast){
      var sw = picked[0]; picked[0] = picked[1]; picked[1] = sw;
    }
    var out = [];
    for (var k = 0; k < picked.length; k++){
      var st = picked[k];
      var order = shuffle([0, 1, 2], rng);
      var cuts = [];
      for (var p = 0; p < 3; p++){
        var trueOrder = order[p];
        cuts.push({ pos: p, trueOrder: trueOrder, cap: st.cuts[trueOrder].cap, svg: st.cuts[trueOrder].svg });
      }
      out.push({
        type: 'story', storyId: st.id, title: st.title, cuts: cuts,
        caps: [st.cuts[0].cap, st.cuts[1].cap, st.cuts[2].cap], allowOrders: st.allowOrders || [[0, 1, 2]], afterRule: st.afterRule || ''
      });
    }
    paceRound(out);
    return out;
  }

  /* ---------- 라운드 빌드: 생활 안전 O/X ---------- */
  function buildSafetyQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var pool = [];
    for (var i = 0; i < DATA.safety.length; i++) if (DATA.safety[i].tier === tier) pool.push(DATA.safety[i]);
    var meta = metaOf('safety');
    var n = Math.min(meta.roundSize, pool.length);
    var wantO = Math.round(n / 2), wantX = n - wantO;
    function pickSide(side, k){
      var sidePool = pool.filter(function(x){ return x.answer === side; });
      var catKey = function(x){ return x.cat || ''; };
      if (window.cwqPickBalanced){
        return window.cwqPickBalanced(sidePool, k, catKey, { rng: rng, recent: recent, recentKeyFn: function(x){ return 'sf:' + x.id; } });
      }
      return pickBalanced(sidePool, k, catKey, rng);
    }
    var picked = pickSide('O', wantO).concat(pickSide('X', wantX));
    if (picked.length < n){
      var rest = pool.filter(function(x){ return picked.indexOf(x) < 0; });
      shuffle(rest, rng);
      while (picked.length < n && rest.length) picked.push(rest.shift());
    }
    picked = smartOrder(picked, function(x){ return [x.cat || '', x.answer || '']; }, rng);
    var out = [];
    for (var k = 0; k < picked.length; k++){
      var s = picked[k];
      out.push({
        type: 'safety', safetyId: s.id, cat: s.cat, situation: s.situation,
        answer: s.answer, why: s.why, rule: s.rule, svg: s.svg, feedbackImg: s.feedbackImg || ''
      });
    }
    paceRound(out);
    return out;
  }

  /* 최근 출제 키 (다음 판 신선도용 · start() 가 window.cwqRecentPush 로 저장) */
  function recentKeys(gameId, round){
    if (!round || !round.qs) return [];
    var qs = round.qs, out = [], i;
    if (gameId === 'shadow') for (i = 0; i < qs.length; i++) out.push('sh:' + qs[i].target.id);
    else if (gameId === 'shape') for (i = 0; i < qs.length; i++) out.push('sp:' + qs[i].puzzleId);
    else if (gameId === 'pattern') for (i = 0; i < qs.length; i++) out.push('pt:' + qs[i].variantId);
    else if (gameId === 'story'){
      for (i = 0; i < qs.length; i++) out.push('st:' + qs[i].storyId);
      if (qs.length) out.push('__ord:' + qs[qs.length - 1].storyId);
    } else if (gameId === 'safety') for (i = 0; i < qs.length; i++) out.push('sf:' + qs[i].safetyId);
    return out;
  }

  /* ---------- buildRound (순수 함수 · 테스트에서 시드 지정 가능 · opts.recent 는 start() 만 전달) ---------- */
  function buildRound(gameId, tier, seed, opts){
    if (!DATA) return null;
    var meta = metaOf(gameId);
    if (!meta) return null;
    if (TIERS.indexOf(tier) === -1) tier = 'easy';
    var seedNum;
    if (seed === undefined || seed === null) seedNum = ((Date.now() ^ Math.floor(Math.random() * 0x7fffffff)) >>> 0);
    else if (typeof seed === 'number') seedNum = seed >>> 0;
    else seedNum = hashSeed(seed);
    var rng = mulberry32(seedNum);
    var qs = null;
    if (gameId === 'shadow') qs = buildShadowQs(tier, rng, opts);
    else if (gameId === 'shape') qs = buildShapeQs(tier, rng, opts);
    else if (gameId === 'pattern') qs = buildPatternQs(tier, rng, opts);
    else if (gameId === 'story') qs = buildStoryQs(tier, rng, opts);
    else if (gameId === 'safety') qs = buildSafetyQs(tier, rng, opts);
    if (!qs || !qs.length) return null;
    return {
      game: gameId, tier: tier, seed: seedNum, qs: qs, i: 0, score: 0,
      mistakes: [], locked: false, done: false
    };
  }

  /* ---------- 홈: 놀이 탭 카드 5장 ---------- */
  function renderHome(){
    var box = $('play-modes');
    if (!box || !DATA) return;
    var reco = recoTier();
    var recoName = (HOOKS && HOOKS.pathTierName) ? HOOKS.pathTierName(reco) : TIER_KO[reco];
    var bandName = (HOOKS && HOOKS.bandName) ? HOOKS.bandName() : '';
    var hist = [];
    try { hist = (HOOKS && HOOKS.listHistory) ? (HOOKS.listHistory() || []) : []; } catch (e) { hist = []; }

    var html = '<section class="pg-home-head">' +
      '<h2 class="pg-home-title">놀이 학습 <span class="pg-home-count">' + DATA.games.length + '개</span></h2>' +
      '</section><div class="pg-cards">';
    for (var i = 0; i < DATA.games.length; i++){
      var g = DATA.games[i];
      var rounds = 0, bestPct = 0, bestTxt = '아직 도전 전';
      for (var h = 0; h < hist.length; h++){
        var it = hist[h];
        if (it.sub !== 'play' || it.game !== g.id) continue;
        rounds++;
        var pct = it.total ? Math.round(it.score / it.total * 100) : 0;
        if (it.total && pct >= bestPct){
          bestPct = pct;
          bestTxt = '최고 ' + it.score + '/' + it.total;
        }
      }
      var progTxt = rounds ? ('완료 ' + rounds + '판 · ' + bestTxt) : ('한 판 ' + g.roundSize + '문제');
      html += '<button type="button" class="pg-card clay pg-card-' + g.id + '" id="play-card-' + g.id + '" data-play-game="' + g.id +
        '" aria-label="' + escText(g.name + ': ' + g.desc + ' · 추천 ' + recoName) + '">' +
          '<span class="pg-card-icon" aria-hidden="true">' + gameIconSvg(g.glyph) + '</span>' +
          '<span class="pg-card-body">' +
            '<span class="pg-card-top"><b class="pg-card-name">' + escText(g.name) + '</b><span class="pg-card-tag vh">#' + g.no + '</span><span class="pg-card-prog">' + escText(progTxt) + '</span></span>' +
            '<span class="pg-card-desc">' + escText(g.desc) + '</span>' +
            '<span class="pg-card-meta vh"><span class="pg-card-tier">' + escText((bandName ? bandName + ' · ' : '') + recoName) + ' 추천</span></span>' +
            '<span class="mini-bar" aria-hidden="true"><i style="width:' + bestPct + '%"></i></span>' +
          '</span>' +
          '<span class="pg-card-go" aria-hidden="true">▶</span>' +
        '</button>';
    }
    html += '</div>';
    box.innerHTML = html;
    var cards = box.querySelectorAll('[data-play-game]');
    for (var c = 0; c < cards.length; c++){
      cards[c].onclick = function(){
        var gid = this.getAttribute('data-play-game');
        start(gid);
      };
    }
  }

  /* ---------- 라운드 시작 ---------- */
  function setHostPlayState(gameId, tier, round){
    var hs = HOOKS && HOOKS.state;
    if (!hs) return;
    hs.subject = 'play';
    hs.path = null;
    hs.screen = 'home';
    hs.maScreen = null;
    hs.enScreen = null;
    hs.koScreen = null;
    hs.pgScreen = 'play';
    hs.pgRound = round;
    hs.pgResult = null;
    hs.lastCourse = { sub: 'play', learn: gameId, tier: tier };
  }

  function start(gameId, tier, opts){
    if (!DATA || !HOOKS) return false;
    var meta = metaOf(gameId);
    if (!meta) return false;
    var t = (TIERS.indexOf(tier) !== -1) ? tier : recoTier();
    var scope = 'play-' + gameId + '-' + t;
    var keep = (gameId === 'shadow') ? 2 : 1;
    var bopts = {};
    try {
      if (window.cwqRecentGet) bopts.recent = window.cwqRecentGet(scope, keep);
      if (window.cwqRecentLast) bopts.prevLast = window.cwqRecentLast(scope);
    } catch (e0) {}
    var round = buildRound(gameId, t, opts && opts.seed, bopts);
    if (!round) return false;
    try {
      if (window.cwqRecentPush){
        var rk = recentKeys(gameId, round);
        if (rk && rk.length) window.cwqRecentPush(scope, rk);
      }
    } catch (e1) {}
    // 만 4세 놀이터(toddler-play.js)로 갈아탈 때 진행 중인 판을 조용히 비운다
    if (window.CWQ_TODDLER_ENGINE && typeof window.CWQ_TODDLER_ENGINE.abort === 'function') window.CWQ_TODDLER_ENGINE.abort();
    cur = round;
    pick = {};
    koStop();
    if (HOOKS && typeof HOOKS.koEnsure === 'function'){ try { HOOKS.koEnsure('play'); } catch (e) {} }
    if ((gameId === 'story' || gameId === 'safety') && HOOKS && typeof HOOKS.clayEnsure === 'function'){ try { HOOKS.clayEnsure(gameId); } catch (e) {} }
    setHostPlayState(gameId, t, round);
    if (HOOKS.hideNext) HOOKS.hideNext();
    if (HOOKS.showTab) HOOKS.showTab('today');
    if (HOOKS.syncScreens) HOOKS.syncScreens();
    renderPlayTiers();
    renderQuestion();
    if (HOOKS.scrollTop) HOOKS.scrollTop();
    return true;
  }

  function abort(){ cur = null; pick = {}; koStop(); }

  function quit(){
    if (cur) cur.done = true;
    cur = null;
    koStop();
    koPrompt(null);
    var hs = HOOKS && HOOKS.state;
    if (hs){
      hs.pgScreen = null; hs.pgRound = null; hs.pgResult = null;
      hs.subject = 'play'; hs.screen = 'home'; hs.path = null;
    }
    if (HOOKS && HOOKS.hideNext) HOOKS.hideNext();
    if (HOOKS && HOOKS.showTab) HOOKS.showTab('today');
    if (HOOKS && HOOKS.scrollTop) HOOKS.scrollTop();
  }

  function renderPlayTiers(){
    var box = $('pg-play-tiers');
    if (!box || !cur) return;
    var reco = recoTier();
    var html = '<div class="play-tiers-row"><span class="play-tiers-label">난이도</span>';
    for (var i = 0; i < TIERS.length; i++){
      var t = TIERS[i];
      var on = (t === cur.tier);
      html += '<button type="button" class="play-tier t-' + t + (on ? ' is-on' : '') + (t === reco ? ' is-reco' : '') +
        '" data-pg-tier="' + t + '" data-path-tier="' + t + '" data-play-tier="' + t + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
        (HOOKS.pathTierName ? escText(HOOKS.pathTierName(t)) : TIER_KO[t]) + '</button>';
    }
    html += '</div>';
    box.innerHTML = html;
    box.hidden = false;
    var btns = box.querySelectorAll('[data-pg-tier]');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = function(){
        if (!cur) return;
        start(cur.game, this.getAttribute('data-pg-tier'));
      };
    }
  }

  /* ---------- 문제 렌더 공통 ---------- */
  function beginQuestionDom(q){
    var r = cur;
    var total = r.qs.length;
    var chip = $('pg-play-chip');
    var meta = metaOf(r.game);
    if (chip){ chip.textContent = meta.name; chip.className = 'chip pg-chip pg-chip-' + r.game; }
    if ($('pg-play-count')) $('pg-play-count').textContent = (r.i + 1) + ' / ' + total;
    if ($('pg-progress-fill')) $('pg-progress-fill').style.width = (r.i / total * 100) + '%';
    var bar = $('pg-progress');
    if (bar){ bar.setAttribute('aria-valuemax', String(total)); bar.setAttribute('aria-valuenow', String(r.i)); }
    var fb = $('pg-feedback');
    if (fb){ fb.className = 'feedback'; fb.innerHTML = ''; }
    if (HOOKS.hideNext) HOOKS.hideNext();
    r.locked = false;
  }

  function renderQuestion(){
    if (!cur) return;
    var r = cur;
    var q = r.qs[r.i];
    if (!q) return;
    beginQuestionDom(q);
    if ($('pg-play-bonus')) $('pg-play-bonus').hidden = !(r.qs.length > 1 && r.i === r.qs.length - 1);
    if (r.game === 'shadow') renderShadowQ(q);
    else if (r.game === 'shape') renderShapeQ(q);
    else if (r.game === 'pattern') renderPatternQ(q);
    else if (r.game === 'story') renderStoryQ(q);
    else if (r.game === 'safety') renderSafetyQ(q);
    koPrompt(questionAudioKey(r, q));
  }

  /* ---- 그림자 맞추기 ---- */
  function renderShadowQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = '이 그림자는 무엇일까요?';
    var sil = (DATA.shadow.sil && DATA.shadow.sil[q.target.sil]) ? DATA.shadow.sil[q.target.sil] : '';
    var colorSrc = (HOOKS.clayImg ? HOOKS.clayImg(q.target) : '') || '';
    var trs = [];
    if (q.transform && q.transform.flip) trs.push('scaleX(-1)');
    if (q.transform && q.transform.rot) trs.push('rotate(' + q.transform.rot + 'deg)');
    var style = trs.length ? (' style="transform:' + trs.join(' ') + '"') : '';
    $('pg-stage').innerHTML =
      '<div class="pg-visual"><div class="pg-shadow-wrap" id="pg-shadow-wrap">' +
        '<img class="pg-shadow-img" id="pg-shadow-img" src="' + sil + '" alt="그림자" width="220" height="220" draggable="false"' + style + '>' +
        '<img class="pg-shadow-color" id="pg-shadow-color" src="' + colorSrc + '" alt="" width="360" height="360" draggable="false">' +
      '</div></div>';
    var box = $('pg-choices');
    box.className = 'pg-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var i = 0; i < q.choices.length; i++){
      var src = HOOKS.clayImg ? HOOKS.clayImg(q.choices[i]) : '';
      html += '<button type="button" class="pg-choice pg-shadow-choice" data-pg-choice="' + i + '" aria-label="' + (i + 1) + '번 그림">' +
        '<img src="' + src + '" alt="" width="360" height="360" loading="lazy" draggable="false">' +
        '<span class="pg-choice-no" aria-hidden="true">' + (i + 1) + '</span>' +
      '</button>';
    }
    box.innerHTML = html;
    var btns = box.querySelectorAll('[data-pg-choice]');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = (function(idx){ return function(){ answerChoice(idx); }; })(b);
    }
  }

  /* ---- 도형 퍼즐 ---- */
  function renderShapeQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = q.prompt;
    var stageHtml;
    if (q.fig){
      var fig = String(q.fig).replace('__BLANK__', blankSvg(q.answer));
      stageHtml = '<div class="pg-visual"><div class="pg-shape-card clay" id="pg-shape-card">' + fig + '</div></div>';
    } else {
      stageHtml = '<div class="pg-visual"><div class="pg-shape-card clay pg-shape-think" id="pg-shape-card">' + shapeHeroSvg() + '</div></div>';
    }
    $('pg-stage').innerHTML = stageHtml;
    var box = $('pg-choices');
    box.className = 'pg-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var i = 0; i < q.choices.length; i++){
      html += '<button type="button" class="pg-choice pg-shape-choice" data-pg-choice="' + i + '" aria-label="' + (i + 1) + '번 도형">' +
        shapeSvg(q.choices[i], CHOICE_TINTS[i % CHOICE_TINTS.length], 'pg-shape-svg') +
        '<span class="pg-choice-no" aria-hidden="true">' + (i + 1) + '</span>' +
      '</button>';
    }
    box.innerHTML = html;
    var btns = box.querySelectorAll('[data-pg-choice]');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = (function(idx){ return function(){ answerChoice(idx); }; })(b);
    }
  }

  /* ---- 패턴 이어 붙이기 ---- */
  function renderPatternQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = '빈칸에 들어갈 것은 무엇일까?';
    var cells = '';
    for (var i = 0; i < q.full.length; i++){
      if (i === q.blankIndex){
        cells += '<span class="pg-pat-cell pg-pat-blank" aria-label="빈칸">?</span>';
      } else {
        cells += '<span class="pg-pat-cell">' + tokenSvg(q.full[i]) + '</span>';
      }
    }
    $('pg-stage').innerHTML =
      '<div class="pg-visual"><div class="pg-pattern-card clay" id="pg-pattern-card">' +
        '<div class="pg-pattern-row" role="img" aria-label="패턴 줄">' + cells + '</div>' +
      '</div></div>';
    var box = $('pg-choices');
    box.className = 'pg-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var j = 0; j < q.choices.length; j++){
      html += '<button type="button" class="pg-choice pg-pat-choice" data-pg-choice="' + j + '" aria-label="' + (j + 1) + '번">' +
        '<span class="pg-pat-token">' + tokenSvg(q.choices[j]) + '</span>' +
        '<span class="pg-choice-no" aria-hidden="true">' + (j + 1) + '</span>' +
      '</button>';
    }
    box.innerHTML = html;
    var btns = box.querySelectorAll('[data-pg-choice]');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = (function(idx){ return function(){ answerChoice(idx); }; })(b);
    }
  }

  /* ---- 3컷 순서 배열 ---- */
  function renderStoryQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = '눌러서 1 → 2 → 3 순서를 맞춰요!';
    pick = {};
    var html = '<div class="pg-story-cards" id="pg-story-cards">';
    for (var p = 0; p < q.cuts.length; p++){
      var c = q.cuts[p];
      html += '<button type="button" class="pg-story-card clay" data-pg-cut="' + p + '" aria-pressed="false">' +
        '<span class="pg-story-no" data-pg-no="' + p + '" aria-hidden="true">·</span>' +
        storyArtHtml(q.storyId, c) +
        '<span class="pg-story-cap">' + escText(c.cap) + '</span>' +
        '<span class="pg-story-ans" data-pg-ans="' + p + '" hidden></span>' +
      '</button>';
    }
    html += '</div>';
    $('pg-stage').innerHTML = html;
    var box = $('pg-choices');
    box.className = 'pg-choices is-story';
    box.innerHTML = '<button type="button" class="btn-primary pg-story-check" id="pg-story-check" disabled>순서 확인하기</button>';
    var cards = $('pg-story-cards').querySelectorAll('[data-pg-cut]');
    for (var i = 0; i < cards.length; i++){
      cards[i].onclick = (function(pos){ return function(){ tapStoryCard(pos); }; })(i);
    }
    if ($('pg-story-check')) $('pg-story-check').onclick = gradeStory;
  }

  function storyUsedCount(){
    var n = 0;
    for (var k in pick) if (Object.prototype.hasOwnProperty.call(pick, k)) n++;
    return n;
  }
  function tapStoryCard(pos){
    if (!cur || cur.locked) return;
    var key = String(pos);
    if (pick[key]){
      delete pick[key];
    } else {
      if (storyUsedCount() >= 3) return;
      var used = {};
      for (var k in pick) if (Object.prototype.hasOwnProperty.call(pick, k)) used[pick[k]] = 1;
      var next = 0;
      for (var n = 1; n <= 3; n++){ if (!used[n]){ next = n; break; } }
      if (!next) return;
      pick[key] = next;
    }
    var cardsBox = $('pg-story-cards');
    for (var p = 0; p < 3; p++){
      var el = cardsBox.querySelector('[data-pg-cut="' + p + '"]');
      if (!el) continue;
      var num = pick[String(p)];
      var no = el.querySelector('.pg-story-no');
      if (num){
        el.classList.add('is-picked');
        el.setAttribute('aria-pressed', 'true');
        if (no) no.textContent = String(num);
      } else {
        el.classList.remove('is-picked');
        el.setAttribute('aria-pressed', 'false');
        if (no) no.textContent = '·';
      }
    }
    if ($('pg-story-check')) $('pg-story-check').disabled = (storyUsedCount() !== 3);
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('tap');
  }

  function gradeStory(){
    if (!cur || cur.locked) return;
    var q = cur.qs[cur.i];
    if (storyUsedCount() !== 3) return;
    cur.locked = true;
    var assignedOrder = [0, 0, 0];
    for (var p = 0; p < 3; p++) assignedOrder[pick[String(p)] - 1] = q.cuts[p].trueOrder;
    var allowed = q.allowOrders || [[0, 1, 2]];
    var accepted = allowed.filter(function(order){ return order.join(',') === assignedOrder.join(','); });
    var ok = accepted.length > 0;
    var correctOrder = ok ? accepted[0] : allowed[0];
    var cardsBox = $('pg-story-cards');
    for (var i = 0; i < 3; i++){
      var el = cardsBox.querySelector('[data-pg-cut="' + i + '"]');
      if (!el) continue;
      el.disabled = true;
      var truth = correctOrder.indexOf(q.cuts[i].trueOrder) + 1;
      var assigned = pick[String(i)] || 0;
      if (assigned === truth) el.classList.add('is-ok'); else el.classList.add('is-wrong');
      el.classList.add('is-right-order');
      var no = el.querySelector('.pg-story-no');
      if (no) no.textContent = String(truth);
      var ansBadge = el.querySelector('[data-pg-ans="' + i + '"]');
      if (ansBadge){ ansBadge.hidden = false; ansBadge.textContent = '정답 ' + truth + '번'; }
      el.setAttribute('aria-pressed', 'false');
    }
    if (ok){
      cur.score++;
      if (HOOKS.celebrateCorrect) HOOKS.celebrateCorrect();
    } else {
      cur.mistakes.push({ label: q.title, detail: q.caps.join(' → ') });
      if (HOOKS.celebrateWrong) HOOKS.celebrateWrong();
    }
    if (HOOKS.playSound) HOOKS.playSound(ok ? 'correct' : 'wrong');
    koSay(ok ? 'play.praise.great' : 'play.try.think');
    var total = cur.qs.length;
    if ($('pg-progress-fill')) $('pg-progress-fill').style.width = ((cur.i + 1) / total * 100) + '%';
    if ($('pg-progress')) $('pg-progress').setAttribute('aria-valuenow', String(cur.i + 1));

    var title = ok ? (praiseText(true, false) + ' 이야기 순서 완성!') : '아쉬워요! 맞는 순서를 함께 볼까요?';
    var seq = correctOrder.map(function(idx){ return q.caps[idx]; }).join(' → ');
    var tip = (allowed.length>1?'가능한 순서는 〈':'올바른 순서는 〈') + escText(seq) + '〉예요.' + (allowed.length > 1 ? ' 준비는 순서가 바뀌어도 괜찮아요.' : '') + (q.afterRule ? ' ' + escText(q.afterRule) : '');
    var html = '<div class="fb-title">' + title + '</div>' +
      '<p class="fb-tip">' + tip + '</p>';
    if (HOOKS.showFeedback){
      HOOKS.showFeedback($('pg-feedback'), ok, html, (cur.i === total - 1) ? '결과 보기' : '다음 문제', nextQuestion);
    }
  }

  /* ---- 생활 안전 O/X ---- */
  function renderSafetyQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = '이 행동이 안전할까요?';
    $('pg-stage').innerHTML =
      '<div class="pg-visual"><div class="pg-safety-card clay" id="pg-safety-card">' +
        safetyArtHtml(q) +
        '<p class="pg-safety-text">' + escText(q.situation) + '</p>' +
      '</div></div>';
    var box = $('pg-choices');
    box.className = 'pg-choices is-ox';
    box.innerHTML =
      '<button type="button" class="pg-ox-btn is-o" data-pg-ox="O" aria-label="O 안전해요"><b aria-hidden="true">O</b><span>안전해요</span></button>' +
      '<button type="button" class="pg-ox-btn is-x" data-pg-ox="X" aria-label="X 위험해요"><b aria-hidden="true">X</b><span>위험해요</span></button>';
    var btns = box.querySelectorAll('[data-pg-ox]');
    for (var b = 0; b < btns.length; b++){
      btns[b].onclick = (function(){ return function(){ answerSafety(this.getAttribute('data-pg-ox')); }; })();
    }
  }

  function answerSafety(pickVal){
    if (!cur || cur.locked) return;
    var q = cur.qs[cur.i];
    var ok = (pickVal === q.answer);
    cur.locked = true;
    var btns = $('pg-choices').querySelectorAll('[data-pg-ox]');
    for (var j = 0; j < btns.length; j++){
      btns[j].disabled = true;
      var v = btns[j].getAttribute('data-pg-ox');
      if (v === q.answer) btns[j].classList.add('is-correct');
      if (v === pickVal && !ok) btns[j].classList.add('is-wrong');
    }
    if (ok){ cur.score++; if (HOOKS.celebrateCorrect) HOOKS.celebrateCorrect(); }
    else {
      cur.mistakes.push({ label: q.situation, detail: q.answer + '가 정답 · ' + q.rule });
      if (HOOKS.celebrateWrong) HOOKS.celebrateWrong();
    }
    if (HOOKS.playSound) HOOKS.playSound(ok ? 'correct' : 'wrong');
    koSay(ok ? 'play.praise.great' : 'play.try.think');
    var total = cur.qs.length;
    if ($('pg-progress-fill')) $('pg-progress-fill').style.width = ((cur.i + 1) / total * 100) + '%';
    if ($('pg-progress')) $('pg-progress').setAttribute('aria-valuenow', String(cur.i + 1));

    var html = '<div class="fb-title">' + (ok ? (praiseText(true, false) + ' ') : '아쉬워요! ') + '<strong>' + q.answer + '</strong>가 정답! ' + escText(q.why) + '</div>' +
      '<p class="fb-tip"><b>실천 규칙</b> · ' + escText(q.rule) + '</p>';
    var safeSrc = q.feedbackImg && clayPlaySrc('safety', q.feedbackImg);
    if (safeSrc) html += '<img class="pg-safety-img" src="' + safeSrc + '" alt="안전하게 행동하는 방법" style="max-width:160px;margin:8px auto">';
    if (HOOKS.showFeedback){
      HOOKS.showFeedback($('pg-feedback'), ok, html, (cur.i === total - 1) ? '결과 보기' : '다음 문제', nextQuestion);
    }
  }

  /* ---- 선택형(그림자·도형·패턴) 공통 ---- */
  function answerChoice(idx){
    if (!cur || cur.locked) return;
    var r = cur;
    var q = r.qs[r.i];
    if (!q) return;
    r.locked = true;
    var ok = (idx === q.answerIndex);
    var btns = $('pg-choices').querySelectorAll('[data-pg-choice]');
    for (var j = 0; j < btns.length; j++){
      btns[j].disabled = true;
      if (j === q.answerIndex) btns[j].classList.add('is-correct');
      if (j === idx && !ok) btns[j].classList.add('is-wrong');
    }
    if (r.game === 'shadow'){
      var wrap = $('pg-shadow-wrap');
      if (wrap) wrap.classList.add('is-revealed');
    }
    if (ok){ r.score++; if (HOOKS.celebrateCorrect) HOOKS.celebrateCorrect(); }
    else {
      r.mistakes.push(choiceMistake(r.game, q));
      if (HOOKS.celebrateWrong) HOOKS.celebrateWrong();
    }
    if (HOOKS.playSound) HOOKS.playSound(ok ? 'correct' : 'wrong');
    koSay(ok ? 'play.praise.good' : 'play.try.think');
    var total = r.qs.length;
    if ($('pg-progress-fill')) $('pg-progress-fill').style.width = ((r.i + 1) / total * 100) + '%';
    if ($('pg-progress')) $('pg-progress').setAttribute('aria-valuenow', String(r.i + 1));

    var html = '';
    if (r.game === 'shadow'){
      html = '<div class="fb-title">' + (ok ? praiseText(true, false) + ' <strong>' + escText(q.target.ko) + '</strong>' : '아쉬워요! 정답은 <strong>' + escText(q.target.ko) + '</strong>') + '</div>' +
        '<p class="fb-tip">까만 그림자를 보고 ' + escText(q.target.ko) + '을 찾았어요! 그림자 모양을 기억해 두면 더 빨리 찾을 수 있어요.</p>';
    } else if (r.game === 'shape'){
      html = '<div class="fb-title">' + (ok ? praiseText(true, false) + ' <strong>' + SHAPE_KO[q.answer] + '</strong>!' : '아쉬워요! 정답은 <strong>' + SHAPE_KO[q.answer] + '</strong>') + '</div>' +
        '<p class="fb-tip">' + escText(q.why) + '</p>';
    } else if (r.game === 'pattern'){
      html = '<div class="fb-title">' + (ok ? praiseText(true, false) + ' 규칙에 딱 맞아요!' : '아쉬워요! 정답은 <strong>' + escText(q.answerLabel) + '</strong>') + '</div>' +
        '<p class="fb-tip">규칙: ' + escText(q.ruleText) + '</p>';
    }
    if (HOOKS.showFeedback){
      HOOKS.showFeedback($('pg-feedback'), ok, html, (r.i === total - 1) ? '결과 보기' : '다음 문제', nextQuestion);
    }
  }

  function choiceMistake(game, q){
    if (game === 'shadow') return { label: q.target.ko, detail: '그림자 맞추기' };
    if (game === 'shape') return { label: q.prompt, detail: '정답: ' + SHAPE_KO[q.answer] };
    if (game === 'pattern') return { label: q.answerLabel, detail: q.ruleText };
    return { label: '', detail: '' };
  }

  function nextQuestion(){
    if (!cur) return;
    cur.i++;
    if (cur.i >= cur.qs.length){ finishRound(); return; }
    renderQuestion();
    if (HOOKS && HOOKS.scrollTop) HOOKS.scrollTop();
  }

  /* ---------- 한 판 끝 · 결과 ---------- */
  function finishRound(){
    var r = cur;
    if (!r || r.done) return;
    r.done = true;
    var total = r.qs.length;
    var score = r.score;
    var pct = total ? Math.round(score / total * 100) : 0;
    var stars = pct >= 90 ? 3 : (pct >= 60 ? 2 : 1);
    var bestBefore = 0;
    try {
      var hist = (HOOKS && HOOKS.listHistory) ? (HOOKS.listHistory() || []) : [];
      for (var h = 0; h < hist.length; h++){
        var it = hist[h];
        if (it.sub === 'play' && it.game === r.game && it.tier === r.tier && it.total){
          var ratio = it.score / it.total;
          if (ratio > bestBefore) bestBefore = ratio;
        }
      }
    } catch (e) {}
    var isNewBest = (total > 0) && (score / total > bestBefore);

    if (HOOKS && HOOKS.addHistory){
      HOOKS.addHistory({ sub: 'play', mode: 'play-' + r.game, game: r.game, tier: r.tier, score: score, total: total });
    }
    if (HOOKS && HOOKS.touchStreak) HOOKS.touchStreak();

    var res = {
      game: r.game, tier: r.tier, score: score, total: total, pct: pct,
      stars: stars, mistakes: r.mistakes.slice(), isNewBest: isNewBest
    };
    var hs = HOOKS && HOOKS.state;
    if (hs){ hs.pgResult = res; hs.pgRound = null; hs.pgScreen = 'result'; }
    cur = null;
    if (HOOKS && HOOKS.hideNext) HOOKS.hideNext();
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('finish');
    koPrompt(null);
    koSay('play.praise.done');
    renderResult(res);
    if (HOOKS && HOOKS.syncScreens) HOOKS.syncScreens();
    if (HOOKS && HOOKS.scrollTop) HOOKS.scrollTop();
    if (HOOKS && HOOKS.fireRain) HOOKS.fireRain(isNewBest ? 42 : 26);
  }

  function renderResult(res){
    var box = $('pg-result');
    if (!box) return;
    var meta = metaOf(res.game) || { name: '놀이', no: 0 };
    var pct = res.pct;
    var title;
    if (res.total > 0 && res.score === res.total) title = '완벽해요! 놀이 천재!';
    else if (pct >= 80) title = '정말 잘했어요!';
    else if (pct >= 60) title = '잘 풀었어요!';
    else title = '한 번 더 해 볼까요?';

    var pips = '';
    for (var i = 0; i < res.total; i++) pips += '<span class="pip' + (i < res.score ? ' is-on' : '') + '"></span>';
    var starsHtml = '<div class="pg-stars" role="img" aria-label="별 ' + res.stars + '개">';
    for (var s = 1; s <= 3; s++) starsHtml += '<span class="pg-star' + (s <= res.stars ? ' is-on' : '') + '" aria-hidden="true">★</span>';
    starsHtml += '</div>';

    var detail = '';
    if (res.mistakes.length){
      var rows = '';
      for (var m = 0; m < res.mistakes.length; m++){
        var mk = res.mistakes[m];
        rows += '<div class="pg-res-miss"><b>' + escText(mk.label) + '</b><span>' + escText(mk.detail) + '</span></div>';
      }
      detail = '<div class="res-box"><h3>이번에 헷갈린 것</h3>' + rows + '</div>';
    } else {
      detail = '<p class="res-perfect">틀린 문제가 하나도 없어요!</p>';
    }

    box.innerHTML =
      '<div class="result-wrap">' +
        '<div class="result-card clay">' +
          '<span class="chip pg-chip pg-chip-' + res.game + '">' + escText(meta.name) + ' · ' +
            escText(HOOKS.pathTierName ? HOOKS.pathTierName(res.tier) : TIER_KO[res.tier]) + '</span>' +
          (res.isNewBest ? '<span class="new-best-badge" id="pg-new-best" data-testid="pg-new-best">✨ 신기록!</span>' : '') +
          starsHtml +
          '<div class="score-medal" aria-label="' + res.total + '문제 중 ' + res.score + '문제 정답"><span class="score-big">' + res.score + '</span><span class="score-total">/ ' + res.total + '</span></div>' +
          '<div class="pips" aria-hidden="true">' + pips + '</div>' +
          '<h2 class="result-title">' + title + '</h2>' +
          '<p class="result-sub">정답률 ' + pct + '% · 별 ' + res.stars + '개</p>' +
          detail +
        '</div>' +
        '<div class="result-actions">' +
          '<button type="button" class="btn-primary" id="pg-res-retry">같은 난이도로 다시 하기</button>' +
          '<button type="button" class="btn-2" id="pg-res-home">놀이 탭으로</button>' +
        '</div>' +
      '</div>';

    if ($('pg-res-retry')) $('pg-res-retry').onclick = function(){ if (res) start(res.game, res.tier); };
    if ($('pg-res-home')) $('pg-res-home').onclick = function(){
      var hs = HOOKS && HOOKS.state;
      if (hs){ hs.pgScreen = null; hs.pgRound = null; hs.pgResult = null; hs.subject = 'play'; hs.path = null; hs.screen = 'home'; }
      if (HOOKS && HOOKS.showTab) HOOKS.showTab('today');
      if (HOOKS && HOOKS.scrollTop) HOOKS.scrollTop();
    };
  }

  /* v11 클레이 번들(clay-img-*.js)이 지연 로딩으로 막 도착했을 때, 지금 화면의 SVG 를 <img> 로 바로 바꿔 끼운다.
     (이미 답했거나 다른 화면이면 아무 것도 하지 않는다 — pick 등 상태 보존) */
  function refreshClay(kind){
    if (!cur) return 0;
    var n = 0;
    if (kind === 'story' && cur.game === 'story' && !cur.locked){
      var q = cur.qs[cur.i];
      var cards = document.querySelectorAll('#pg-story-cards [data-pg-cut]');
      for (var i = 0; i < cards.length && q; i++){
        var p = parseInt(cards[i].getAttribute('data-pg-cut'), 10);
        if (isNaN(p)) p = i;
        var c = q.cuts[p];
        if (!c) continue;
        var src = clayPlaySrc('story', q.storyId + '_' + c.trueOrder);
        if (!src) continue;
        var art = cards[i].querySelector('.pg-story-art');
        if (art && !art.querySelector('img.pg-story-img')){
          art.removeAttribute('aria-hidden');
          art.innerHTML = '<img class="pg-story-img" src="' + src + '" alt="이야기 장면" draggable="false">';
          n++;
        }
      }
    } else if (kind === 'safety' && cur.game === 'safety' && !cur.locked){
      var qs = cur.qs[cur.i];
      var srcF = qs ? clayPlaySrc('safety', qs.safetyId || qs.id) : '';
      var artF = document.querySelector('#pg-safety-card .pg-safety-art');
      if (artF && srcF && !artF.querySelector('img.pg-safety-img')){
        artF.removeAttribute('aria-hidden');
        artF.innerHTML = '<img class="pg-safety-img" src="' + srcF + '" alt="안전 상황 그림" draggable="false">';
        n++;
      }
    }
    return n;
  }

  /* ---------- 초기화 & 공개 ---------- */
  function init(hooks){
    HOOKS = hooks || {};
    var quitBtn = $('pg-btn-quit');
    if (quitBtn) quitBtn.onclick = function(){
      if (window.CWQ_TODDLER_ENGINE && window.CWQ_TODDLER_ENGINE.isActive && window.CWQ_TODDLER_ENGINE.isActive()){
        window.CWQ_TODDLER_ENGINE.quit();
        return;
      }
      quit();
    };
    if (HOOKS && HOOKS.state && !HOOKS.state.pgScreen){
      HOOKS.state.pgScreen = null;
      HOOKS.state.pgRound = null;
      HOOKS.state.pgResult = null;
    }
  }

  window.CWQ_PLAY_ENGINE = {
    init: init,
    renderHome: renderHome,
    start: start,
    quit: quit,
    abort: abort,
    buildRound: buildRound,
    recentKeys: recentKeys,
    genPatternQuestion: genPatternQuestion,
    refreshClay: refreshClay,
    getRound: function(){ return cur; },
    gameMeta: metaOf,
    shapeSvg: shapeSvg,
    tokenSvg: tokenSvg,
    getData: function(){ return DATA; }
  };
})();
