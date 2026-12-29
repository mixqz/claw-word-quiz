/* 말랑 놀이학습 — 만 4세 놀이터 5종 엔진
   색깔 짝꿍 찾기(color) · 크기 비교 놀이(size) · 동물·사물 짝짓기(memory) · 1~5 개수 세기 놀이(count) · 같은 그림 · 다른 하나(same)
   데이터: toddler-play-data.js (window.CWQ_TODDLER)
   기존 놀이 5종(play-games.js)과 같은 화면(#pg-play · #pg-result) · 같은 기록 체계(cwq_history_* · sub:'play' · mode:'play-<id>')를
   함께 쓴다. 새 저장 키 없음 · 외부 요청 없음 · 이미지 추가 생성 0건(기존 클레이 그림 + 인라인 SVG).
   만 4세 UX: 짧은 한 줄 지시문, 큰 터치 타겟, 실패 벌칙·타이머·빨간 X 없음.
   틀리면 부드럽게 흔들리고 "다시 찾아볼까?"만 보여 준다 — 같은 문제에서 얼마든지 다시 시도할 수 있다. */
(function(){
  'use strict';

  var DATA = window.CWQ_TODDLER || null;
  var HOOKS = null;
  var cur = null;          // 진행 중인 라운드(호스트 state.pgRound 와 같은 객체)
  var mem = null;          // 메모리(짝짓기) 보드 상태 { first: -1, lock: false }
  var timers = [];

  var TIERS = ['easy', 'mid', 'hard'];
  var TIER_KO = { easy: '쉬움', mid: '보통', hard: '어려움' };

  /* v10 한국어 동화 구연 음성 키 (크기 비교 지시문 → 팩 키) */
  var SIZE_AUDIO_KEY = {
    '누가 더 클까?': 'size.big', '누가 더 작을까?': 'size.small',
    '더 긴 건?': 'size.long', '더 짧은 건?': 'size.short',
    '더 높은 건?': 'size.tall', '더 낮은 건?': 'size.low',
    '가장 큰 건?': 'size.biggest', '가장 작은 건?': 'size.smallest',
    '가장 긴 건?': 'size.longest', '가장 짧은 건?': 'size.shortest',
    '가장 높은 건?': 'size.tallest', '가장 낮은 건?': 'size.lowest'
  };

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

  function $(id){ return document.getElementById(id); }
  function escText(s){
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function metaOf(id){
    if (!DATA || !DATA.games) return null;
    for (var i = 0; i < DATA.games.length; i++) if (DATA.games[i].id === id) return DATA.games[i];
    return null;
  }
  function hasGame(id){ return !!metaOf(id); }
  function recoTier(){
    if (HOOKS && typeof HOOKS.pathRecoTier === 'function'){
      var t = HOOKS.pathRecoTier();
      if (TIERS.indexOf(t) !== -1) return t;
    }
    return 'easy';
  }
  function tierName(t){
    if (HOOKS && typeof HOOKS.pathTierName === 'function') return HOOKS.pathTierName(t);
    return TIER_KO[t] || t;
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

  function addTimer(fn, ms){
    var id = setTimeout(function(){
      try { fn(); } catch (e) {}
    }, ms);
    timers.push(id);
    return id;
  }
  function clearTimers(){
    for (var i = 0; i < timers.length; i++){ try { clearTimeout(timers[i]); } catch (e) {} }
    timers = [];
  }

  /* ======================================================================
     SVG 그림 (인라인 · 이미지 생성 0건)
     ====================================================================== */

  /* 색깔 사물 — currentColor 로 칠해 어떤 색깔 버블에도 쓴다 */
  function colorObjectInner(kind){
    switch (kind){
      case 'balloon':
        return '<ellipse cx="50" cy="42" rx="27" ry="32" fill="currentColor"/>' +
          '<path d="M50 74 l-6 8 h12 z" fill="#4B3B2E"/>' +
          '<path d="M50 82 q-4 10 0 18" fill="none" stroke="#4B3B2E" stroke-width="3" stroke-linecap="round"/>' +
          '<ellipse cx="40" cy="32" rx="6" ry="9" fill="rgba(255,255,255,.48)"/>';
      case 'ball':
        return '<circle cx="50" cy="50" r="36" fill="currentColor"/>' +
          '<path d="M16 44 q34 -20 68 0" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="6" stroke-linecap="round"/>' +
          '<path d="M16 58 q34 20 68 0" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="6" stroke-linecap="round"/>' +
          '<circle cx="35" cy="28" r="5" fill="rgba(255,255,255,.6)"/>';
      case 'apple':
        return '<path d="M50 28 C38 17 14 23 14 49 C14 72 34 88 50 88 C66 88 86 72 86 49 C86 23 62 17 50 28 Z" fill="currentColor"/>' +
          '<path d="M50 28 q2 -10 10 -14" fill="none" stroke="#6B4A2B" stroke-width="4" stroke-linecap="round"/>' +
          '<ellipse cx="63" cy="13" rx="9" ry="5" fill="#3FA65A" transform="rotate(20 63 13)"/>' +
          '<ellipse cx="36" cy="44" rx="6" ry="9" fill="rgba(255,255,255,.42)"/>';
      case 'star':
        return '<polygon points="50,8 62,38 94,40 69,60 78,92 50,74 22,92 31,60 6,40 38,38" fill="currentColor"/>';
      case 'heart':
        return '<path d="M50 88 C20 68 8 50 8 34 C8 18 20 10 32 10 C40 10 47 15 50 22 C53 15 60 10 68 10 C80 10 92 18 92 34 C92 50 80 68 50 88 Z" fill="currentColor"/>';
      case 'flower':
        return '<g fill="currentColor"><circle cx="50" cy="20" r="15"/><circle cx="78" cy="42" r="15"/><circle cx="68" cy="74" r="15"/>' +
          '<circle cx="32" cy="74" r="15"/><circle cx="22" cy="42" r="15"/></g>' +
          '<circle cx="50" cy="49" r="13" fill="#FFE7A0"/>';
      case 'umbrella':
        return '<path d="M10 52 C10 26 30 10 50 10 C70 10 90 26 90 52 Z" fill="currentColor"/>' +
          '<path d="M50 52 V78 q0 10 -10 10 q-8 0 -8 -8" fill="none" stroke="#4B3B2E" stroke-width="5" stroke-linecap="round"/>' +
          '<path d="M50 10 V4" fill="none" stroke="#4B3B2E" stroke-width="4" stroke-linecap="round"/>';
      case 'gift':
        return '<rect x="16" y="40" width="68" height="48" rx="7" fill="currentColor"/>' +
          '<rect x="10" y="26" width="80" height="20" rx="7" fill="currentColor"/>' +
          '<rect x="44" y="26" width="12" height="62" fill="#FFF8EA" opacity=".9"/>' +
          '<path d="M50 26 q-18 -18 -24 -6 q-4 10 24 6 q28 4 24 -6 q-6 -12 -24 6" fill="none" stroke="#FFF8EA" stroke-width="5" stroke-linejoin="round"/>';
      case 'car':
        return '<path d="M12 62 q0 -14 14 -16 l10 -16 q4 -6 12 -6 h16 q8 0 12 6 l10 16 q14 2 14 16 v10 h-12 a12 12 0 0 0 -24 0 h-24 a12 12 0 0 0 -24 0 h-4 z" fill="currentColor"/>' +
          '<circle cx="30" cy="72" r="10" fill="#4B3B2E"/><circle cx="30" cy="72" r="4" fill="#FFF8EA"/>' +
          '<circle cx="70" cy="72" r="10" fill="#4B3B2E"/><circle cx="70" cy="72" r="4" fill="#FFF8EA"/>' +
          '<rect x="40" y="34" width="14" height="12" rx="3" fill="rgba(255,255,255,.55)"/>';
      case 'cookie':
        return '<circle cx="50" cy="50" r="36" fill="currentColor"/>' +
          '<circle cx="36" cy="36" r="6" fill="#6B4423"/><circle cx="62" cy="32" r="5" fill="#6B4423"/>' +
          '<circle cx="58" cy="58" r="6" fill="#6B4423"/><circle cx="34" cy="62" r="4.5" fill="#6B4423"/>' +
          '<circle cx="72" cy="52" r="3.5" fill="#6B4423"/>';
      default: // fish
        return '<path d="M10 50 q22 -26 50 -26 q22 0 30 26 q-8 26 -30 26 q-28 0 -50 -26 z" fill="currentColor"/>' +
          '<polygon points="88,50 98,30 98,70" fill="currentColor"/>' +
          '<circle cx="34" cy="44" r="4" fill="#4B3B2E"/>';
    }
  }
  function colorObjectSvg(kind, cls){
    return '<svg class="' + (cls || 'tt-color-obj') + '" viewBox="0 0 100 100" aria-hidden="true" focusable="false">' +
      colorObjectInner(kind) + '</svg>';
  }

  var COUNT_TINT = { apple: '#E5484D', star: '#F3C21F', heart: '#F06FA8', balloon: '#8B5CF6', flower: '#F06FA8', fish: '#3B82D6' };
  function countItemSvg(kind){
    if (kind === 'duck'){
      return '<svg class="tt-count-svg" viewBox="0 0 100 100" aria-hidden="true" focusable="false">' +
        '<ellipse cx="48" cy="62" rx="32" ry="24" fill="#FFD34E"/>' +
        '<circle cx="66" cy="36" r="17" fill="#FFD34E"/>' +
        '<path d="M80 38 q14 -4 14 4 q0 6 -14 2 z" fill="#F08A24"/>' +
        '<circle cx="70" cy="33" r="3" fill="#4B3B2E"/>' +
        '<path d="M22 62 q-10 -8 -12 -18 q14 4 18 14 z" fill="#F4B93A"/>' +
        '<path d="M40 86 l-6 8 h12 z M58 86 l-6 8 h12 z" fill="#F08A24"/>' +
        '</svg>';
    }
    if (kind === 'cookie'){
      return '<svg class="tt-count-svg" viewBox="0 0 100 100" style="color:#C98F55" aria-hidden="true" focusable="false">' + colorObjectInner('cookie') + '</svg>';
    }
    var tint = COUNT_TINT[kind] || '#E5484D';
    return '<svg class="tt-count-svg" viewBox="0 0 100 100" style="color:' + tint + '" aria-hidden="true" focusable="false">' +
      colorObjectInner(kind) + '</svg>';
  }

  /* 크기 비교 — item.v 를 가장 큰 항목(maxV) 기준 비율(s)로 그린다 */
  function sizeClayKey(kind, item){
    if (!kind || !item || !item.c) return '';
    return 'size_' + kind + '_' + String(item.c).replace('#', '').toLowerCase();
  }
  function sizeClaySrc(kind, item){
    if (!HOOKS || typeof HOOKS.clayPlayImg !== 'function') return '';
    var key = sizeClayKey(kind, item);
    if (!key) return '';
    try { return HOOKS.clayPlayImg('size', key) || ''; } catch (e) { return ''; }
  }
  function sizeSvgWrap(inner){
    return '<svg class="tt-size-svg" viewBox="0 0 120 150" aria-hidden="true" focusable="false">' + inner + '</svg>';
  }
  function sizeShapeHtml(item, kind, maxV, artH){
    var s = (maxV > 0) ? Math.max(0.28, item.v / maxV) : 1;
    var col = item.c || '#8ECAE6';
    if (kind === 'clay'){
      var src = (HOOKS && HOOKS.clayImg) ? HOOKS.clayImg(item) : '';
      var hpx = Math.max(46, Math.round(132 * s));
      return '<img class="tt-size-clay" src="' + src + '" alt="" style="height:' + hpx + 'px" draggable="false">';
    }
    /* v11 3D 클레이 사물 그림(clay-img-size.js 지연 로딩) — 없으면 기존 인라인 SVG 그대로 */
    var csrc = sizeClaySrc(kind, item);
    if (csrc){
      var baseH = artH || 124;
      var chpx = Math.max(44, Math.round(baseH * s));
      return '<img class="tt-size-clay tt-size-img" src="' + csrc + '" alt="" style="height:' + chpx + 'px" draggable="false">';
    }
    if (kind === 'pencil' || kind === 'ribbon'){
      var bar = '';
      if (kind === 'pencil'){
        bar = '<g transform="translate(6 22) scale(' + s.toFixed(3) + ' 1) translate(-6 -22)">' +
          '<rect x="6" y="10" width="98" height="24" rx="5" fill="' + col + '" stroke="#4B3B2E" stroke-width="3.5"/>' +
          '<rect x="6" y="10" width="12" height="24" rx="5" fill="#F06FA8" stroke="#4B3B2E" stroke-width="3.5"/>' +
          '<polygon points="104,10 122,22 104,34" fill="#F2D2A9" stroke="#4B3B2E" stroke-width="3.5" stroke-linejoin="round"/>' +
          '<polygon points="115,18 122,22 115,26" fill="#4B3B2E"/>' +
          '</g>';
      } else {
        bar = '<g transform="translate(6 22) scale(' + s.toFixed(3) + ' 1) translate(-6 -22)">' +
          '<path d="M12 22 Q20 6 32 22 T52 22 T72 22 T92 22 T112 22" fill="none" stroke="' + col + '" stroke-width="13" stroke-linecap="round"/>' +
          '<path d="M12 22 Q20 6 32 22 T52 22 T72 22 T92 22 T112 22" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="4" stroke-linecap="round"/>' +
          '</g>';
      }
      return '<svg class="tt-size-svg tt-size-bar" viewBox="0 0 124 44" aria-hidden="true" focusable="false">' + bar + '</svg>';
    }
    var inner = '';
    if (kind === 'balloon'){
      inner = '<ellipse cx="60" cy="50" rx="34" ry="40" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>' +
        '<path d="M60 90 l-7 9 h14 z" fill="#4B3B2E"/>' +
        '<path d="M60 99 q-4 12 0 28" fill="none" stroke="#4B3B2E" stroke-width="3.5" stroke-linecap="round"/>' +
        '<ellipse cx="47" cy="37" rx="8" ry="12" fill="rgba(255,255,255,.45)"/>';
    } else if (kind === 'star'){
      inner = '<polygon points="60,8 73,44 111,46 81,69 91,106 60,86 29,106 39,69 9,46 47,44" fill="' + col + '" stroke="#4B3B2E" stroke-width="4" stroke-linejoin="round"/>';
    } else if (kind === 'flower'){
      inner = '<path d="M60 84 V132" fill="none" stroke="#3FA65A" stroke-width="7" stroke-linecap="round"/>' +
        '<ellipse cx="78" cy="112" rx="16" ry="8" fill="#3FA65A" transform="rotate(-24 78 112)"/>' +
        '<g fill="' + col + '" stroke="#4B3B2E" stroke-width="3.5">' +
        '<circle cx="60" cy="26" r="21"/><circle cx="92" cy="50" r="21"/><circle cx="80" cy="82" r="21"/>' +
        '<circle cx="40" cy="82" r="21"/><circle cx="28" cy="50" r="21"/></g>' +
        '<circle cx="60" cy="55" r="16" fill="#FFE7A0" stroke="#4B3B2E" stroke-width="3.5"/>';
    } else if (kind === 'icecream'){
      inner = '<polygon points="32,72 88,72 60,136" fill="#E2A45C" stroke="#4B3B2E" stroke-width="4" stroke-linejoin="round"/>' +
        '<circle cx="60" cy="46" r="34" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>' +
        '<path d="M40 54 q10 12 22 4 q10 10 20 -2" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="5" stroke-linecap="round"/>' +
        '<circle cx="48" cy="34" r="7" fill="rgba(255,255,255,.5)"/>';
    } else if (kind === 'ball'){
      inner = '<circle cx="60" cy="70" r="46" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>' +
        '<path d="M18 62 q42 -24 84 0" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="7" stroke-linecap="round"/>' +
        '<path d="M18 78 q42 24 84 0" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="7" stroke-linecap="round"/>' +
        '<circle cx="43" cy="42" r="6" fill="rgba(255,255,255,.6)"/>';
    } else if (kind === 'tree'){
      inner = '<rect x="52" y="90" width="16" height="50" rx="5" fill="#9A6B3F" stroke="#4B3B2E" stroke-width="3.5"/>' +
        '<circle cx="60" cy="66" r="30" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>' +
        '<circle cx="40" cy="82" r="22" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>' +
        '<circle cx="80" cy="82" r="22" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>' +
        '<circle cx="60" cy="42" r="22" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>';
    } else if (kind === 'tower'){
      // 탑은 높이만 바꾼다 (너비는 같게)
      var h = 126 * s;
      var bh = h / 3;
      var y0 = 140;
      var y1 = y0 - bh, y2 = y0 - 2 * bh, y3 = y0 - 3 * bh;
      inner = '<rect x="38" y="' + y3.toFixed(1) + '" width="44" height="' + bh.toFixed(1) + '" rx="5" fill="' + col + '" stroke="#4B3B2E" stroke-width="3.5"/>' +
        '<rect x="30" y="' + y2.toFixed(1) + '" width="60" height="' + bh.toFixed(1) + '" rx="5" fill="' + col + '" stroke="#4B3B2E" stroke-width="3.5"/>' +
        '<rect x="24" y="' + y1.toFixed(1) + '" width="72" height="' + bh.toFixed(1) + '" rx="5" fill="' + col + '" stroke="#4B3B2E" stroke-width="3.5"/>' +
        '<polygon points="60,' + (y3 - 16).toFixed(1) + ' 76,' + y3.toFixed(1) + ' 44,' + y3.toFixed(1) + '" fill="#F3C21F" stroke="#4B3B2E" stroke-width="3.5" stroke-linejoin="round"/>';
      return sizeSvgWrap(inner);
    } else {
      inner = '<circle cx="60" cy="72" r="40" fill="' + col + '" stroke="#4B3B2E" stroke-width="4"/>';
    }
    return sizeSvgWrap('<g transform="translate(60 140) scale(' + s.toFixed(3) + ') translate(-60 -140)">' + inner + '</g>');
  }

  /* 홈 카드 대표 아이콘 */
  function ttIconSvg(kind){
    if (kind === 'color'){
      return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
        '<circle cx="17" cy="17" r="10" fill="#E5484D"/><circle cx="31" cy="17" r="10" fill="#F3C21F"/>' +
        '<circle cx="17" cy="31" r="10" fill="#3B82D6"/><circle cx="31" cy="31" r="10" fill="#3FA65A"/></svg>';
    }
    if (kind === 'size'){
      return '<svg viewBox="0 0 48 48" fill="currentColor" aria-hidden="true" focusable="false">' +
        '<rect x="4" y="22" width="15" height="22" rx="5"/><rect x="27" y="4" width="17" height="40" rx="6"/></svg>';
    }
    if (kind === 'memory'){
      return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
        '<rect x="5" y="10" width="24" height="30" rx="6" fill="currentColor" opacity=".4"/>' +
        '<rect x="19" y="8" width="24" height="30" rx="6" fill="currentColor"/>' +
        '<path d="M31 15l2.5 5.4 5.9.7-4.4 4.1 1.2 5.8-5.2-2.9-5.2 2.9 1.2-5.8-4.4-4.1 5.9-.7z" fill="#FFF8EA"/></svg>';
    }
    if (kind === 'count'){
      return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
        '<circle cx="10" cy="24" r="6.5" fill="currentColor"/><circle cx="24" cy="24" r="6.5" fill="currentColor" opacity=".68"/>' +
        '<circle cx="38" cy="24" r="6.5" fill="currentColor" opacity=".42"/></svg>';
    }
    return '<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
      '<circle cx="14" cy="17" r="9" fill="currentColor"/><circle cx="34" cy="17" r="9" fill="currentColor"/>' +
      '<rect x="16" y="29" width="16" height="15" rx="4" fill="currentColor" opacity=".55"/></svg>';
  }

  /* ======================================================================
     라운드 빌드 (순수 함수 · 시드 지정 가능)
     ====================================================================== */

  /* 1. color — 색깔 짝꿍 찾기 */
  function buildColorQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var meta = metaOf('color');
    var cfg = DATA.tiers.color[tier];
    var n = meta.roundSize;
    var colors = DATA.colors;
    var objs = DATA.colorObjects;
    var fr = [], old = [];
    for (var c0 = 0; c0 < colors.length; c0++){
      if (recent['col:' + colors[c0].id]) old.push(colors[c0]); else fr.push(colors[c0]);
    }
    shuffle(fr, rng); shuffle(old, rng);
    var order = fr.concat(old);
    var easyKinds = pickN(objs, Math.min(objs.length, n), rng);
    var qs = [];
    for (var i = 0; i < n; i++){
      var target = order[i % order.length];
      var otherCols = shuffle(colors.filter(function(c){ return c.id !== target.id; }), rng);
      var specs = [];
      if (tier === 'easy'){
        // 같은 모양 3개 — 색에 집중 (문항마다 사물을 바꿔 지겹지 않게)
        var k0 = easyKinds[i % easyKinds.length];
        for (var e = 0; e < cfg.choices; e++) specs.push({ kind: k0, color: e === 0 ? target : otherCols[e - 1] });
      } else {
        var kinds = pickN(objs, cfg.choices, rng);
        for (var a = 0; a < cfg.find; a++) specs.push({ kind: kinds[a], color: target });
        for (var b = 0; b < cfg.choices - cfg.find; b++) specs.push({ kind: kinds[cfg.find + b], color: otherCols[b] });
      }
      shuffle(specs, rng);
      var idxs = [];
      for (var s = 0; s < specs.length; s++) if (specs[s].color.id === target.id) idxs.push(s);
      qs.push({
        type: 'color', target: target, need: cfg.find, found: 0,
        prompt: cfg.find === 1 ? (target.word + '을 찾아 톡!') : (target.word + ' 두 개를 찾아 톡!'),
        audioKey: 'color.' + target.id + (cfg.find > 1 ? '.two' : '.find'),
        choices: specs, answerIndex: idxs[0], answerIndexes: idxs
      });
    }
    balanceSlots(qs, rng);
    paceRound(qs);
    return qs;
  }

  /* 2. size — 크기 비교 놀이 */
  function buildSizeQs(tier, rng, opts){
    opts = opts || {};
    var prevAsk = null;
    var pm = opts.prevLast ? String(opts.prevLast) : '';
    if (pm.indexOf('__ord:') === 0){
      var parts = pm.slice(6).split('|');
      prevAsk = (parts.length > 1) ? parts[1] : parts[0];
    }
    var meta = metaOf('size');
    var pool = DATA.size.filter(function(v){ return v.tier === tier; });
    var desired = Math.min(meta.roundSize, pool.length);
    var recent = (opts && opts.recent) || {};
    var fresh = pool.filter(function(v){ return !recent['sz:'+v.id]; });
    // Pick balanced max/min and prefer fresh variants and different objects.
    var picked = [], used = {}, kinds = {}, lastKind = null, lastAsk = prevAsk;
    for (var k0=0;k0<desired;k0++){
      var candidates = pool.filter(function(v){return !used[v.id];});
      var best = null, bestScore=-1;
      candidates.forEach(function(v){
        var score=(v.ask!==lastAsk?100:0)+(v.kind!==lastKind?80:0)+(!recent['sz:'+v.id]?20:0)+(!kinds[v.kind]?10:0)+rng();
        if(score>bestScore){best=v;bestScore=score;}
      });
      if(!best)break;
      picked.push(best);used[best.id]=true;kinds[best.kind]=true;lastKind=best.kind;lastAsk=best.ask;
    }
    var qs = [];
    for (var k = 0; k < picked.length; k++){
      var v = picked[k];
      var items = [];
      for (var i = 0; i < v.items.length; i++){
        var it = v.items[i];
        items.push({ v: it.v, c: it.c || null, w: it.w || null, img: it.img || null, orig: i });
      }
      shuffle(items, rng);
      var maxV = 0;
      for (var m = 0; m < items.length; m++) if (items[m].v > maxV) maxV = items[m].v;
      var best = 0;
      for (var j = 1; j < items.length; j++){
        if (v.ask === 'max' ? items[j].v > items[best].v : items[j].v < items[best].v) best = j;
      }
      qs.push({
        type: 'size', variantId: v.id, kind: v.kind, prompt: v.prompt, ask: v.ask, label: v.label,
        audioKey: SIZE_AUDIO_KEY[v.prompt] || null,
        maxV: maxV, choices: items, answerIndex: best
      });
    }
    balanceSlots(qs, rng);
    paceRound(qs);
    return qs;
  }

  /* 3. memory — 동물·사물 짝짓기 */
  function buildMemory(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var pairs = DATA.memory.pairs[tier];
    var topicKey = function(it){ return it.topic || ''; };
    var freshItems = [];
    for (var f0 = 0; f0 < DATA.clayItems.length; f0++){
      if (!recent['mem:' + DATA.clayItems[f0].id]) freshItems.push(DATA.clayItems[f0]);
    }
    var srcItems = (freshItems.length >= pairs) ? freshItems : DATA.clayItems;
    var picked;
    if (window.cwqPickBalanced){
      picked = window.cwqPickBalanced(srcItems, pairs, topicKey, { rng: rng });
    } else {
      picked = pickBalanced(srcItems, pairs, topicKey, rng);
    }
    picked = smartOrder(picked, topicKey, rng);
    var deck = [];
    for (var p0 = 0; p0 < picked.length; p0++){
      deck.push({ pairId: picked[p0].id, item: picked[p0] });
      deck.push({ pairId: picked[p0].id, item: picked[p0] });
    }
    shuffle(deck, rng);
    var qs = [];
    for (var q0 = 0; q0 < picked.length; q0++) qs.push({ type: 'memory', pairId: picked[q0].id, item: picked[q0] });
    paceRound(qs);
    return { qs: qs, deck: deck };
  }

  /* 4. count — 1~5 개수 세기 놀이 */
  function buildCountQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var meta = metaOf('count');
    var cfg = DATA.tiers.count[tier];
    var n = meta.roundSize;
    var range = [];
    for (var x = cfg.min; x <= cfg.max; x++) range.push(x);
    var freshN = [], oldN = [];
    for (var r0 = 0; r0 < range.length; r0++){
      if (recent['cn:' + range[r0]]) oldN.push(range[r0]); else freshN.push(range[r0]);
    }
    shuffle(freshN, rng); shuffle(oldN, rng);
    var orderedRange = freshN.concat(oldN);
    var countSeq = [];
    while (countSeq.length < n && orderedRange.length){
      for (var ci = 0; ci < orderedRange.length && countSeq.length < n; ci++) countSeq.push(orderedRange[ci]);
      if (countSeq.length < n) shuffle(orderedRange, rng);
    }
    countSeq = smartOrder(countSeq, function(v){ return String(v); }, rng);
    // 아이콘은 8종 중 서로 다른 종류 n개를 고르고, 최근 아이콘은 뒤로
    var allKinds = DATA.countKinds.slice();
    var fk = [], ok = [];
    for (var k0 = 0; k0 < allKinds.length; k0++){
      if (recent['ck:' + allKinds[k0]]) ok.push(allKinds[k0]); else fk.push(allKinds[k0]);
    }
    shuffle(fk, rng); shuffle(ok, rng);
    var kindOrder = fk.concat(ok);
    // 배치 4종(일렬·2줄·흩어짐·4칸)을 가능한 범위에서 골고루 교치
    var layouts = shuffle(['row', 'two', 'scatter', 'grid'], rng);
    var layoutCount = {}, lastLayout = null;
    function nextLayout(c){
      var av = [];
      for (var q = 0; q < layouts.length; q++){
        var l = layouts[q];
        if (l === 'row' && c > 5) continue;
        if (l === 'two' && c < 4) continue;
        av.push(l);
      }
      if (!av.length) av.push('grid');
      var best = av[0], bestScore = 1e9;
      for (var z = 0; z < av.length; z++){
        var ly = av[z];
        var sc = (layoutCount[ly] || 0) * 2 + (ly === lastLayout ? 100 : 0);
        if (sc < bestScore){ bestScore = sc; best = ly; }
      }
      layoutCount[best] = (layoutCount[best] || 0) + 1;
      lastLayout = best;
      return best;
    }
    var qs = [];
    for (var i = 0; i < n; i++){
      var c = countSeq[i];
      var kind = kindOrder[i % kindOrder.length];
      var cands = shuffle(range.filter(function(v){ return v !== c; }), rng);
      var near = [];
      for (var k = 0; k < cfg.choices - 1 && cands.length; k++){
        var bi = 0, bd = 999;
        for (var j = 0; j < cands.length; j++){
          var d = Math.abs(cands[j] - c);
          if (d < bd){ bd = d; bi = j; }
        }
        near.push(cands[bi]);
        cands.splice(bi, 1);
      }
      var optsN = shuffle([c].concat(near), rng);
      qs.push({
        type: 'count', n: c, kind: kind, name: DATA.countNames[kind] || '그림',
        layout: nextLayout(c),
        prompt: '몇 개일까? 하나씩 톡톡 세어 봐!', audioKey: 'play.prompt.count_how',
        choices: optsN, answerIndex: optsN.indexOf(c)
      });
    }
    balanceSlots(qs, rng);
    paceRound(qs);
    return qs;
  }

  /* 5. same — 같은 그림 · 다른 하나 찾기 */
  function pickFreshSame(pool, used, rng, recent){
    var cand = null;
    for (var t = 0; t < 32; t++){
      var p = pickOne(pool, rng);
      if (!used[p.id] && !(recent && recent['sm:' + p.id])){ cand = p; break; }
    }
    if (!cand){
      for (var t2 = 0; t2 < 32; t2++){
        var p2 = pickOne(pool, rng);
        if (!used[p2.id]){ cand = p2; break; }
      }
    }
    if (!cand){ used = {}; cand = pickOne(pool, rng); }
    used[cand.id] = 1;
    return cand;
  }
  function buildSameQs(tier, rng, opts){
    opts = opts || {};
    var recent = opts.recent || {};
    var meta = metaOf('same');
    var cfg = DATA.tiers.same[tier];
    var n = meta.roundSize;
    var pool = DATA.clayItems;
    var types = [];
    for (var t = 0; t < (cfg.twins || 0); t++) types.push('twin');
    while (types.length < n) types.push('odd');
    types = smartOrder(types, function(x){ return x; }, rng);
    var used = {};
    var qs = [];
    for (var i = 0; i < n; i++){
      if (types[i] === 'twin'){
        var target = pickFreshSame(pool, used, rng, recent);
        var sameTopic = pool.filter(function(p){ return p.id !== target.id && p.topic === target.topic; });
        var distract = pickN(sameTopic, 3, rng);
        if (distract.length < 3){
          var rest = pool.filter(function(p){ return p.id !== target.id && distract.indexOf(p) === -1; });
          distract = distract.concat(pickN(rest, 3 - distract.length, rng));
        }
        var choices = [{ item: target, rot: 0, flip: false }];
        for (var d = 0; d < distract.length; d++) choices.push({ item: distract[d], rot: 0, flip: false });
        shuffle(choices, rng);
        var ans = -1;
        for (var c = 0; c < choices.length; c++) if (choices[c].item.id === target.id) ans = c;
        if (tier === 'hard'){
          var rots = [-16, -8, 8, 16];
          for (var r = 0; r < choices.length; r++){
            choices[r].rot = rots[(Math.floor(rng() * rots.length) + r) % rots.length];
            choices[r].flip = (rng() < 0.35);
          }
        }
        qs.push({
          type: 'same', mode: 'twin', prompt: '똑같은 그림을 찾아 톡!', target: target, audioKey: 'play.prompt.same_twin',
          choices: choices, answerIndex: ans
        });
      } else {
        var base = pickFreshSame(pool, used, rng, recent);
        var diffPool = pool.filter(function(p){ return p.id !== base.id && p.topic !== base.topic && !used[p.id]; });
        if (!diffPool.length) diffPool = pool.filter(function(p){ return p.id !== base.id && p.topic !== base.topic; });
        var freshDiff = diffPool.filter(function(p){ return !recent['sm:' + p.id]; });
        var diff = pickOne(freshDiff.length ? freshDiff : diffPool, rng);
        used[diff.id] = 1;
        var list = [];
        for (var o = 0; o < cfg.oddCount - 1; o++) list.push({ item: base, rot: 0, flip: false });
        list.push({ item: diff, rot: 0, flip: false });
        shuffle(list, rng);
        var ai = -1;
        for (var q2 = 0; q2 < list.length; q2++) if (list[q2].item.id === diff.id) ai = q2;
        qs.push({
          type: 'same', mode: 'odd', prompt: '다른 그림 하나를 찾아 톡!', answerItem: diff, audioKey: 'play.prompt.same_odd',
          choices: list, answerIndex: ai
        });
      }
    }
    balanceSlots(qs, rng);
    paceRound(qs);
    return qs;
  }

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
    var qs = null, deck = null;
    if (gameId === 'color') qs = buildColorQs(tier, rng, opts);
    else if (gameId === 'size') qs = buildSizeQs(tier, rng, opts);
    else if (gameId === 'memory'){ var m = buildMemory(tier, rng, opts); qs = m.qs; deck = m.deck; }
    else if (gameId === 'count') qs = buildCountQs(tier, rng, opts);
    else if (gameId === 'same') qs = buildSameQs(tier, rng, opts);
    if (!qs || !qs.length) return null;
    var round = { game: gameId, tier: tier, seed: seedNum, qs: qs, i: 0, score: 0, mistakes: [], locked: false, done: false };
    if (gameId === 'memory'){ round.deck = deck; round.pairs = qs.length; }
    return round;
  }

  function recentKeys(gameId, round){
    if (!round || !round.qs) return [];
    var qs = round.qs, out = [], i;
    if (gameId === 'color') for (i = 0; i < qs.length; i++) out.push('col:' + qs[i].target.id);
    else if (gameId === 'size'){
      for (i = 0; i < qs.length; i++) out.push('sz:' + qs[i].variantId);
      if (qs.length){ var lq = qs[qs.length - 1]; out.push('__ord:' + lq.kind + '|' + lq.ask); }
    }
    else if (gameId === 'memory') for (i = 0; i < qs.length; i++) out.push('mem:' + qs[i].pairId);
    else if (gameId === 'count') for (i = 0; i < qs.length; i++){ out.push('cn:' + qs[i].n); out.push('ck:' + qs[i].kind); }
    else if (gameId === 'same'){
      for (i = 0; i < qs.length; i++){
        if (qs[i].mode === 'twin') out.push('sm:' + qs[i].target.id);
        else out.push('sm:' + qs[i].answerItem.id);
      }
    }
    return out;
  }

  /* ======================================================================
     홈: 놀이 탭 — '🐣 만 4세 놀이터' 5카드
     ====================================================================== */
  function renderHome(){
    var box = $('toddler-modes');
    if (!box || !DATA) return;
    var age4 = !!(HOOKS && HOOKS.isAge4 && HOOKS.isAge4());
    var reco = recoTier();
    var recoName = tierName(reco);
    var bandName = (HOOKS && HOOKS.bandName) ? (HOOKS.bandName() || '') : '';
    var hist = [];
    try { hist = (HOOKS && HOOKS.listHistory) ? (HOOKS.listHistory() || []) : []; } catch (e) { hist = []; }

    var html = '<section class="pg-home-head tt-home-head' + (age4 ? ' is-age4' : '') + '" id="tt-home-head">' +
      '<h2 class="pg-home-title">🐣 만 4세 놀이터 <span class="pg-home-count">' + DATA.games.length + '개</span></h2>' +
      '</section><div class="pg-cards tt-cards' + (age4 ? ' is-age4' : '') + '" id="tt-cards">';
    for (var i = 0; i < DATA.games.length; i++){
      var g = DATA.games[i];
      var rounds = 0, bestPct = 0, bestTxt = '아직 도전 전';
      for (var h = 0; h < hist.length; h++){
        var it = hist[h];
        if (it.sub !== 'play' || it.game !== g.id) continue;
        rounds++;
        var pct = it.total ? Math.round(it.score / it.total * 100) : 0;
        if (it.total && pct >= bestPct){ bestPct = pct; bestTxt = '최고 ' + it.score + '/' + it.total; }
      }
      var one = g.unitLabel ? g.unitLabel[reco] : (g.roundSize + '문제');
      var progTxt = rounds ? ('완료 ' + rounds + '판 · ' + bestTxt) : ('한 판 ' + one);
      html += '<button type="button" class="pg-card tt-card clay pg-card-' + g.id + (age4 ? ' is-age4' : '') + '" id="play-card-' + g.id +
        '" data-play-game="' + g.id + '" data-tt-game="' + g.id + '" aria-label="' + escText(g.name + ': ' + g.desc + ' · ' + (bandName ? bandName + ' · ' : '') + recoName + ' 추천') + '">' +
          '<span class="pg-card-icon" aria-hidden="true">' + ttIconSvg(g.glyph) + '</span>' +
          '<span class="pg-card-body">' +
            '<span class="pg-card-top"><b class="pg-card-name">' + escText(g.name) + '</b><span class="pg-card-tag vh">만 4세 ♥</span><span class="pg-card-prog">' + escText(progTxt) + '</span></span>' +
            '<span class="pg-card-desc">' + escText(g.desc) + '</span>' +
            '<span class="pg-card-meta vh"><span class="pg-card-tier">' + escText((bandName ? bandName + ' · ' : '') + recoName) + ' 추천</span></span>' +
            '<span class="mini-bar" aria-hidden="true"><i style="width:' + bestPct + '%"></i></span>' +
          '</span>' +
          '<span class="pg-card-go" aria-hidden="true">▶</span>' +
        '</button>';
    }
    html += '</div>';
    box.innerHTML = html;
    var cards = box.querySelectorAll('[data-tt-game]');
    for (var c = 0; c < cards.length; c++){
      cards[c].onclick = function(){
        start(this.getAttribute('data-tt-game'));
      };
    }
    // 만 4세면 놀이 탭 맨 위, 다른 나이는 놀이 5종 아래에 놓는다 (DOM 순서 + CSS order)
    box.classList.toggle('is-top', age4);
    var host = $('play-home'), modes = $('play-modes');
    if (host && modes && modes.parentNode === host && box.parentNode === host){
      var kids = host.children;
      var first = (kids && kids.length) ? kids[0] : null;
      if (age4 && first !== box){
        host.removeChild(box); host.appendChild(box);
        host.removeChild(modes); host.appendChild(modes);
      } else if (!age4 && first === box){
        host.removeChild(box); host.appendChild(box);
      }
    }
  }

  /* ======================================================================
     라운드 시작 · 종료
     ====================================================================== */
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
    var keep = (gameId === 'memory' || gameId === 'same') ? 2 : 1;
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
    clearTimers();
    if (window.CWQ_PLAY_ENGINE && typeof window.CWQ_PLAY_ENGINE.abort === 'function') window.CWQ_PLAY_ENGINE.abort();
    cur = round;
    mem = (gameId === 'memory') ? { first: -1, lock: false } : null;
    koStop();
    if (HOOKS && typeof HOOKS.koEnsure === 'function'){ try { HOOKS.koEnsure('play'); } catch (e) {} }
    if (gameId === 'size' && HOOKS && typeof HOOKS.clayEnsure === 'function'){ try { HOOKS.clayEnsure('size'); } catch (e) {} }
    setHostPlayState(gameId, t, round);
    if (HOOKS.hideNext) HOOKS.hideNext();
    if (HOOKS.showTab) HOOKS.showTab('today');
    if (HOOKS.syncScreens) HOOKS.syncScreens();
    renderPlayTiers();
    renderQuestion();
    if (HOOKS.scrollTop) HOOKS.scrollTop();
    return true;
  }

  function quit(){
    if (cur) cur.done = true;
    clearTimers();
    cur = null; mem = null;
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

  // 다른 엔진으로 갈아탈 때 조용히 비운다 (호스트 상태는 새 엔진이 바로 덮어쓴다)
  function abort(){
    clearTimers();
    cur = null; mem = null;
    koStop();
  }
  function isActive(){ return !!cur; }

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
        escText(tierName(t)) + '</button>';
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

  /* ---------- 문제 공통 ---------- */
  function beginQuestionDom(){
    var r = cur;
    var total = r.qs.length;
    var chip = $('pg-play-chip');
    var meta = metaOf(r.game);
    if (chip){ chip.textContent = meta.name; chip.className = 'chip pg-chip pg-chip-' + r.game; }
    if ($('pg-play-count')) $('pg-play-count').textContent = (r.i + 1) + ' / ' + total;
    updateProgress(r);
    hideNextSafe();
    var fb = $('pg-feedback');
    if (fb){ fb.className = 'feedback'; fb.innerHTML = ''; }
    r.locked = false;
  }
  function hideNextSafe(){ if (HOOKS && HOOKS.hideNext) HOOKS.hideNext(); }
  function updateProgress(r){
    var total = r.qs.length;
    var doneN = (r.game === 'memory') ? r.i : (r.i + 1);
    if ($('pg-progress-fill')) $('pg-progress-fill').style.width = (Math.min(1, doneN / total) * 100) + '%';
    var bar = $('pg-progress');
    if (bar){ bar.setAttribute('aria-valuemax', String(total)); bar.setAttribute('aria-valuenow', String(doneN)); }
  }
  function choiceBtn(idx){
    var box = $('pg-choices');
    if (!box) return null;
    return box.querySelector('[data-tt-choice="' + idx + '"]');
  }

  function renderQuestion(){
    if (!cur) return;
    var r = cur;
    if ($('pg-play-bonus')) $('pg-play-bonus').hidden = !(r.qs.length > 1 && r.i === r.qs.length - 1);
    if (r.game === 'memory'){ renderMemory(); return; }
    var q = r.qs[r.i];
    if (!q) return;
    beginQuestionDom();
    if (r.game === 'color') renderColorQ(q);
    else if (r.game === 'size') renderSizeQ(q);
    else if (r.game === 'count') renderCountQ(q);
    else if (r.game === 'same') renderSameQ(q);
    if (r.game === 'count') koPrompt(q.audioKey || null, { then: 'play.prompt.count_how2' });
    else koPrompt(q.audioKey || null);
  }

  /* ---- 1. 색깔 짝꿍 찾기 ---- */
  function renderColorQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = q.prompt;
    $('pg-stage').innerHTML =
      '<div class="pg-visual"><div class="tt-color-hint clay">' +
        '<span class="tt-color-dot" style="background:' + q.target.hex + '" aria-hidden="true"></span>' +
        '<span class="tt-color-name">' + escText(q.target.word) + '</span>' +
      '</div></div>';
    var box = $('pg-choices');
    box.className = 'pg-choices tt-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var i = 0; i < q.choices.length; i++){
      var ch = q.choices[i];
      html += '<button type="button" class="pg-choice tt-color-choice" data-tt-choice="' + i + '" aria-label="색깔 ' + (i + 1) + '">' +
        '<span class="tt-bubble" style="background:' + ch.color.hex + '24">' +
          '<span class="tt-bubble-obj" style="color:' + ch.color.hex + '">' + colorObjectSvg(ch.kind, 'tt-color-obj') + '</span>' +
        '</span>' +
        '<span class="tt-choice-dot" aria-hidden="true">' + (i + 1) + '</span>' +
      '</button>';
    }
    box.innerHTML = html;
    bindChoices();
  }

  /* ---- 2. 크기 비교 놀이 ---- */
  function renderSizeQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = q.prompt;
    $('pg-stage').innerHTML = '';
    var box = $('pg-choices');
    box.className = 'pg-choices tt-choices tt-size-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var i = 0; i < q.choices.length; i++){
      html += '<button type="button" class="pg-choice tt-size-choice" data-tt-choice="' + i + '" aria-label="' + (i + 1) + '번 그림">' +
        '<span class="tt-size-art">' + sizeShapeHtml(q.choices[i], q.kind, q.maxV, q.choices.length === 3 ? 104 : 124) + '</span>' +
        '<span class="tt-choice-dot" aria-hidden="true">' + (i + 1) + '</span>' +
      '</button>';
    }
    box.innerHTML = html;
    bindChoices();
  }

  /* ---- 3. 동물·사물 짝짓기 (메모리) ---- */
  function renderMemory(){
    var r = cur;
    var chip = $('pg-play-chip');
    var meta = metaOf('memory');
    if (chip){ chip.textContent = meta.name; chip.className = 'chip pg-chip pg-chip-memory'; }
    var fb = $('pg-feedback');
    if (fb){ fb.className = 'feedback'; fb.innerHTML = ''; }
    hideNextSafe();
    r.locked = false;
    if ($('pg-prompt')) $('pg-prompt').textContent = '같은 그림 두 장을 찾아 톡!';
    if ($('pg-play-count')) $('pg-play-count').textContent = '짝 ' + r.i + ' / ' + r.qs.length;
    if ($('pg-play-bonus')) $('pg-play-bonus').hidden = !(r.qs.length > 1 && r.i === r.qs.length - 1);
    updateProgress(r);
    var html = '<div class="tt-mem-board" id="tt-mem-board" data-pairs="' + r.qs.length + '">';
    for (var i = 0; i < r.deck.length; i++){
      var d = r.deck[i];
      var src = (HOOKS && HOOKS.clayImg) ? HOOKS.clayImg(d.item) : '';
      html += '<button type="button" class="tt-mem-card" data-tt-card="' + i + '" aria-label="카드 ' + (i + 1) + '" aria-pressed="false">' +
        '<span class="tt-mem-inner">' +
          '<span class="tt-mem-face tt-mem-back" aria-hidden="true"><span class="tt-mem-q">?</span></span>' +
          '<span class="tt-mem-face tt-mem-front" aria-hidden="true"><img src="' + src + '" alt="" draggable="false"></span>' +
        '</span>' +
      '</button>';
    }
    html += '</div>';
    $('pg-stage').innerHTML = html;
    var box = $('pg-choices');
    box.className = 'pg-choices tt-choices';
    box.innerHTML = '';
    var cards = $('pg-stage').querySelectorAll('[data-tt-card]');
    for (var c = 0; c < cards.length; c++){
      cards[c].onclick = (function(idx){ return function(){ tapMemory(idx); }; })(c);
    }
    koPrompt('play.prompt.memory');
  }

  function tapMemory(idx){
    if (!cur || cur.game !== 'memory' || !mem || mem.lock || cur.done) return;
    var board = $('tt-mem-board');
    if (!board) return;
    var card = board.querySelector('[data-tt-card="' + idx + '"]');
    if (!card) return;
    if (card.classList.contains('is-matched') || card.classList.contains('is-flipped')) return;
    card.classList.add('is-flipped');
    card.setAttribute('aria-pressed', 'true');
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('tap');
    if (mem.first === -1){ mem.first = idx; return; }

    var a = mem.first, b = idx;
    mem.first = -1;
    var d = cur.deck;
    var same = d[a].pairId === d[b].pairId;
    var ca = board.querySelector('[data-tt-card="' + a + '"]');
    var cb = card;
    if (same){
      mem.lock = false;
      if (ca) ca.classList.add('is-matched');
      cb.classList.add('is-matched');
      cur.i++;
      cur.score++;
      updateProgress(cur);
      if ($('pg-play-count')) $('pg-play-count').textContent = '짝 ' + cur.i + ' / ' + cur.qs.length;
      if (HOOKS && HOOKS.celebrateCorrect) HOOKS.celebrateCorrect();
      if (HOOKS && HOOKS.playSound) HOOKS.playSound('correct');
      koSay('play.praise.pair');
      var fbOk = $('pg-feedback');
      if (fbOk){ fbOk.className = 'feedback show ok'; fbOk.innerHTML = '<div class="fb-title">짝! 찾았어요! 🎉</div>'; }
      if (cur.i >= cur.qs.length){
        mem.lock = true;
        cur.locked = true;
        var rRef = cur;
        addTimer(function(){ if (cur === rRef) finishRound(); }, 650);
      }
    } else {
      mem.lock = true;
      cur.locked = true;
      var fbNo = $('pg-feedback');
      if (fbNo){ fbNo.className = 'feedback show soft'; fbNo.innerHTML = '<div class="fb-title">다시 뒤집어 볼까?</div>'; }
      koSay('play.try.flip');
      var rRef2 = cur;
      addTimer(function(){
        if (cur !== rRef2 || !mem) return;
        var b2 = $('tt-mem-board');
        if (!b2) return;
        var ea = b2.querySelector('[data-tt-card="' + a + '"]');
        var eb = b2.querySelector('[data-tt-card="' + b + '"]');
        if (ea && !ea.classList.contains('is-matched')){ ea.classList.remove('is-flipped'); ea.setAttribute('aria-pressed', 'false'); }
        if (eb && !eb.classList.contains('is-matched')){ eb.classList.remove('is-flipped'); eb.setAttribute('aria-pressed', 'false'); }
        if (mem) mem.lock = false;
        if (cur === rRef2 && cur) cur.locked = false;
      }, 900);
    }
  }

  /* ---- 4. 1~5 개수 세기 놀이 ---- */
  function renderCountQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = q.prompt;
    q._order = [];
    var items = '';
    for (var i = 0; i < q.n; i++){
      items += '<button type="button" class="tt-count-item" data-tt-item="' + i + '" aria-label="세어 볼 그림 ' + (i + 1) + '" aria-pressed="false">' +
        countItemSvg(q.kind) + '<span class="tt-count-no" aria-hidden="true"></span>' +
      '</button>';
    }
    var layout = q.layout || 'grid';
    var wrapStyle = (layout === 'two') ? (' style="grid-template-columns:repeat(' + Math.ceil(q.n / 2) + ',minmax(0,1fr))"') : '';
    $('pg-stage').innerHTML =
      '<div class="tt-count-stage">' +
        '<div class="tt-count-live-wrap"><span class="tt-count-live-label">센 개수</span><span class="tt-count-live" id="tt-count-live" aria-live="polite">0</span></div>' +
        '<div class="tt-count-items is-layout-' + layout + '" id="tt-count-items" data-layout="' + layout + '"' + wrapStyle + '>' + items + '</div>' +
      '</div>';
    var ib = $('tt-count-items').querySelectorAll('[data-tt-item]');
    for (var k = 0; k < ib.length; k++){
      ib[k].onclick = (function(idx){ return function(){ tapCountItem(idx); }; })(k);
    }
    var box = $('pg-choices');
    box.className = 'pg-choices tt-choices tt-num-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var c = 0; c < q.choices.length; c++){
      var num = q.choices[c];
      html += '<button type="button" class="pg-choice tt-num-choice" data-tt-choice="' + c + '" aria-label="숫자 ' + num + '">' +
        '<b class="tt-num">' + num + '</b></button>';
    }
    box.innerHTML = html;
    bindChoices();
  }

  function tapCountItem(idx){
    if (!cur || cur.locked || cur.game !== 'count') return;
    var q = cur.qs[cur.i];
    if (!q || q.type !== 'count') return;
    if (!q._order) q._order = [];
    var pos = q._order.indexOf(idx);
    if (pos === -1) q._order.push(idx); else q._order.splice(pos, 1);
    var wrap = $('tt-count-items');
    if (!wrap) return;
    var els = wrap.querySelectorAll('[data-tt-item]');
    for (var i = 0; i < els.length; i++){
      var n = els[i].getAttribute('data-tt-item');
      var p = q._order.indexOf(parseInt(n, 10));
      var no = els[i].querySelector('.tt-count-no');
      if (p !== -1){
        if (no) no.textContent = String(p + 1);
        els[i].classList.add('is-counted');
        els[i].setAttribute('aria-pressed', 'true');
      } else {
        if (no) no.textContent = '';
        els[i].classList.remove('is-counted');
        els[i].setAttribute('aria-pressed', 'false');
      }
    }
    // 방금 누른 그림 반짝임
    var tapped = wrap.querySelector('[data-tt-item="' + idx + '"]');
    if (tapped && pos === -1){
      tapped.classList.remove('is-pulse');
      void tapped.offsetWidth;
      tapped.classList.add('is-pulse');
    }
    var live = $('tt-count-live');
    if (live) live.textContent = String(q._order.length);
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('tap');
    if (pos === -1 && q._order.length >= 1 && q._order.length <= 10) koSay('count.' + q._order.length);
  }

  /* ---- 5. 같은 그림 · 다른 하나 ---- */
  function renderSameQ(q){
    if ($('pg-prompt')) $('pg-prompt').textContent = q.prompt;
    if (q.mode === 'twin'){
      var tsrc = (HOOKS && HOOKS.clayImg) ? HOOKS.clayImg(q.target) : '';
      $('pg-stage').innerHTML =
        '<div class="pg-visual"><div class="tt-same-target clay" id="tt-same-target">' +
          '<img class="tt-same-target-img" src="' + tsrc + '" alt="" draggable="false">' +
          '<span class="tt-same-target-tag" aria-hidden="true">이 그림!</span>' +
        '</div></div>';
    } else {
      $('pg-stage').innerHTML = '';
    }
    var box = $('pg-choices');
    box.className = 'pg-choices tt-choices tt-same-choices' + (q.choices.length === 3 ? ' is-3' : '');
    var html = '';
    for (var i = 0; i < q.choices.length; i++){
      var ch = q.choices[i];
      var src = (HOOKS && HOOKS.clayImg) ? HOOKS.clayImg(ch.item) : '';
      var tr = [];
      if (ch.rot) tr.push('rotate(' + ch.rot + 'deg)');
      if (ch.flip) tr.push('scaleX(-1)');
      var style = tr.length ? (' style="transform:' + tr.join(' ') + '"') : '';
      html += '<button type="button" class="pg-choice tt-same-choice" data-tt-choice="' + i + '" aria-label="' + (i + 1) + '번 그림">' +
        '<img class="tt-same-img" src="' + src + '" alt="" draggable="false"' + style + '>' +
        '<span class="tt-choice-dot" aria-hidden="true">' + (i + 1) + '</span>' +
      '</button>';
    }
    box.innerHTML = html;
    bindChoices();
  }

  function bindChoices(){
    var btns = $('pg-choices').querySelectorAll('[data-tt-choice]');
    for (var i = 0; i < btns.length; i++){
      btns[i].onclick = (function(idx){ return function(){ answerChoice(idx); }; })(i);
    }
  }

  /* ======================================================================
     정답 처리 — 틀려도 멈추지 않는다. 부드러운 흔들림 + "다시 찾아볼까?" 후 재시도.
     ====================================================================== */
  function recordMistake(q){
    if (!cur || q._missed) return;
    q._missed = true;
    var g = cur.game;
    if (g === 'color') cur.mistakes.push({ label: q.target.word + ' 찾기', detail: q.target.word + '을 다시 찾아보기' });
    else if (g === 'size') cur.mistakes.push({ label: q.prompt, detail: q.label + ' 다시 찾아보기' });
    else if (g === 'count') cur.mistakes.push({ label: '개수 세기', detail: q.n + '개 세어 보기' });
    else if (g === 'same') cur.mistakes.push({ label: q.mode === 'odd' ? '다른 그림 찾기' : '똑같은 그림 찾기', detail: (q.mode === 'odd' ? q.answerItem.ko : q.target.ko) + ' 다시 찾아보기' });
  }

  function softPrompt(game){
    if (game === 'color') return '다시 찾아볼까?';
    if (game === 'size') return '다시 잘 살펴볼까?';
    if (game === 'count') return '다시 세어 볼까? 하나씩 짚어 봐!';
    return '다시 찾아볼까?';
  }

  function wrongAttempt(idx){
    var r = cur, q = r.qs[r.i];
    recordMistake(q);
    var btn = choiceBtn(idx);
    if (btn){
      btn.classList.remove('is-tryagain');
      void btn.offsetWidth;
      btn.classList.add('is-tryagain');
      addTimer(function(){ if (btn && btn.classList) btn.classList.remove('is-tryagain'); }, 520);
    }
    var fb = $('pg-feedback');
    if (fb){ fb.className = 'feedback show soft'; fb.innerHTML = '<div class="fb-title">' + softPrompt(r.game) + '</div>'; }
    if (HOOKS && HOOKS.celebrateWrong) HOOKS.celebrateWrong();
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('tap');
    if (r.game === 'count') koSay('play.try.count', { then: 'play.try.count2' });
    else if (r.game === 'size') koSay('play.try.size');
    else koSay('play.try.again');
  }

  function feedbackHtml(game, q){
    var pr = praiseText(true, true);
    if (game === 'color') return '<div class="fb-title">' + pr + ' <strong>' + escText(q.target.word) + '</strong>을 찾았어요!</div>';
    if (game === 'size') return '<div class="fb-title">' + pr + ' ' + (q.answerIndex + 1) + '번 <strong>' + escText(q.label) + '</strong>!</div>';
    if (game === 'count') return '<div class="fb-title">' + pr + ' <strong>' + q.n + '개</strong>예요!</div>';
    if (game === 'same'){
      if (q.mode === 'odd') return '<div class="fb-title">' + pr + ' 다른 그림은 <strong>' + escText(q.answerItem.ko) + '</strong>!</div>';
      return '<div class="fb-title">' + pr + ' 똑같은 <strong>' + escText(q.target.ko) + '</strong>!</div>';
    }
    return '<div class="fb-title">' + pr + '</div>';
  }

  function completeQuestion(answeredIdx){
    if (!cur || cur.locked) return;
    var r = cur, q = r.qs[r.i];
    r.locked = true;
    if (!q._missed) r.score++;
    if (r.game === 'color'){
      // 색깔 보기는 색을 살려 두고 팝! 연출만 더한다
      var all = q.answerIndexes || [q.answerIndex];
      for (var i = 0; i < all.length; i++){
        var b = choiceBtn(all[i]);
        if (b){ b.classList.remove('is-tryagain'); b.classList.add('is-found'); b.setAttribute('aria-pressed', 'true'); }
      }
      if (answeredIdx !== undefined){
        var b2 = choiceBtn(answeredIdx);
        if (b2){ b2.classList.remove('is-pop'); void b2.offsetWidth; b2.classList.add('is-pop'); }
      }
    } else {
      var cb = choiceBtn(q.answerIndex);
      if (cb){ cb.classList.remove('is-tryagain'); cb.classList.add('is-correct'); }
    }
    if (HOOKS && HOOKS.celebrateCorrect) HOOKS.celebrateCorrect();
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('correct');
    koSay('play.praise.great');
    updateProgress(r);
    var total = r.qs.length;
    if (HOOKS && HOOKS.showFeedback){
      HOOKS.showFeedback($('pg-feedback'), true, feedbackHtml(r.game, q), (r.i === total - 1) ? '결과 보기' : '다음 문제', nextQuestion);
    }
  }

  function answerChoice(idx){
    if (!cur || cur.locked) return;
    var r = cur, q = r.qs[r.i];
    if (!q) return;
    if (r.game === 'color' && q.need > 1){
      if (q.answerIndexes.indexOf(idx) === -1){ wrongAttempt(idx); return; }
      var b = choiceBtn(idx);
      if (b && b.classList.contains('is-found')) return;
      q.found = (q.found || 0) + 1;
      if (q.found >= q.need){
        completeQuestion(idx);
      } else {
        if (b){ b.classList.remove('is-tryagain'); b.classList.add('is-found'); b.setAttribute('aria-pressed', 'true'); }
        if (HOOKS && HOOKS.playSound) HOOKS.playSound('correct');
        var fb = $('pg-feedback');
        if (fb){ fb.className = 'feedback show ok'; fb.innerHTML = '<div class="fb-title">하나 찾았어! 하나 더 찾아봐!</div>'; }
        koSay('play.praise.half');
      }
      return;
    }
    if (idx === q.answerIndex) completeQuestion(idx);
    else wrongAttempt(idx);
  }

  function nextQuestion(){
    if (!cur) return;
    cur.i++;
    if (cur.i >= cur.qs.length){ finishRound(); return; }
    renderQuestion();
    if (HOOKS && HOOKS.scrollTop) HOOKS.scrollTop();
  }

  /* ======================================================================
     한 판 끝 · 결과
     ====================================================================== */
  function finishRound(){
    var r = cur;
    if (!r || r.done) return;
    r.done = true;
    clearTimers();
    var total = r.qs.length;
    var score = r.score;
    var pct = total ? Math.round(score / total * 100) : 100;
    var stars = (r.game === 'memory') ? 3 : (pct >= 90 ? 3 : (pct >= 50 ? 2 : 1));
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
    cur = null; mem = null;
    if (HOOKS && HOOKS.hideNext) HOOKS.hideNext();
    if (HOOKS && HOOKS.playSound) HOOKS.playSound('finish');
    koPrompt(null);
    koSay('play.praise.done');
    renderResult(res);
    if (HOOKS && HOOKS.syncScreens) HOOKS.syncScreens();
    if (HOOKS && HOOKS.scrollTop) HOOKS.scrollTop();
    if (HOOKS && HOOKS.fireRain) HOOKS.fireRain((r.game === 'memory' || isNewBest) ? 42 : 26);
  }

  function renderResult(res){
    var box = $('pg-result');
    if (!box) return;
    var meta = metaOf(res.game) || { name: '놀이' };
    var pct = res.pct;
    var title;
    if (res.total > 0 && res.score === res.total) title = (res.game === 'memory') ? '짝을 모두 찾았어요!' : '완벽해요! 놀이 천재!';
    else if (pct >= 70) title = '정말 잘했어요!';
    else title = '신나게 놀았어요!';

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
      detail = '<div class="res-box"><h3>다시 해 보면 좋을 것</h3>' + rows + '</div>';
    } else {
      detail = '<p class="res-perfect">' + (res.game === 'memory' ? '모든 짝을 찾았어요!' : '틀린 문제가 하나도 없어요!') + '</p>';
    }

    box.innerHTML =
      '<div class="result-wrap">' +
        '<div class="result-card clay">' +
          '<span class="chip pg-chip pg-chip-' + res.game + '">' + escText(meta.name) + ' · ' + escText(tierName(res.tier)) + '</span>' +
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

  /* v11 클레이 번들(clay-img-size.js)이 지연 로딩으로 막 도착했을 때, 지금 크기 비교 화면의 SVG 를 <img> 로 바로 바꿔 끼운다. */
  function refreshClay(kind){
    if (kind !== 'size' || !cur || cur.game !== 'size' || cur.locked) return 0;
    var q = cur.qs[cur.i];
    if (!q) return 0;
    var btns = document.querySelectorAll('#pg-choices [data-tt-choice]');
    var n = 0;
    for (var i = 0; i < btns.length && i < q.choices.length; i++){
      var art = btns[i].querySelector('.tt-size-art');
      if (!art || art.querySelector('img.tt-size-img')) continue;
      var html = sizeShapeHtml(q.choices[i], q.kind, q.maxV, q.choices.length === 3 ? 104 : 124);
      if (html.indexOf('tt-size-img') !== -1){ art.innerHTML = html; n++; }
    }
    return n;
  }

  /* ---------- 초기화 & 공개 ---------- */
  function init(hooks){
    HOOKS = hooks || {};
  }

  window.CWQ_TODDLER_ENGINE = {
    init: init,
    renderHome: renderHome,
    start: start,
    quit: quit,
    abort: abort,
    isActive: isActive,
    hasGame: hasGame,
    buildRound: buildRound,
    recentKeys: recentKeys,
    refreshClay: refreshClay,
    gameMeta: metaOf,
    getRound: function(){ return cur; },
    getData: function(){ return DATA; },
    colorObjectSvg: colorObjectSvg,
    countItemSvg: countItemSvg,
    sizeShapeHtml: sizeShapeHtml
  };
})();
