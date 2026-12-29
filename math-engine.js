/* ==========================================================================
   말랑 낱말 퀴즈 · Phase A — 수학 연산 엔진 (순수 로직 + 인라인 SVG 조작물)
   - 이미지 0장 · 크레딧 0. window.CWM 으로 노출한다.
   - window.CWM_UNITS(math-units.js)를 먼저 불러와야 한다.
   - 전부 ES5 문법(esprima 파싱 · quickjs 실행 호환). DOM·브라우저 저장소 접근 없는 순수 로직.
   ========================================================================== */
(function(){
  'use strict';

  var META = window.CWM_UNITS;
  if (!META) throw new Error('CWM_UNITS missing (load math-units.js first)');

  var UNITS = META.units;
  var ERR = META.err;
  var BANDS = META.bands;

  var byUnit = {};
  var bySkill = {};   /* 'add2_carry.ones' → {unit, skill} */
  var byShort = {};   /* 'add2_carry' → unit */
  (function(){
    for (var i = 0; i < UNITS.length; i++){
      var u = UNITS[i];
      byUnit[u.id] = u;
      byShort[u.id.replace(/^m_/, '')] = u;
      for (var j = 0; j < u.skills.length; j++){
        var sk = u.skills[j];
        sk.unit = u.id;
        bySkill[sk.key] = { unit: u.id, key: sk.key, label: sk.label };
      }
    }
  })();

  /* ---------- 시드 난수 (같은 시드 → 같은 문제) ---------- */
  function hashStr(s){
    var h = 2166136261 >>> 0;
    for (var i = 0; i < s.length; i++){
      h ^= s.charCodeAt(i);
      h = (h + ((h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24))) >>> 0;
    }
    return h >>> 0;
  }
  function imul(a, b){
    var ah = (a >>> 16) & 0xffff, al = a & 0xffff;
    var bh = (b >>> 16) & 0xffff, bl = b & 0xffff;
    return ((al * bl) + (((ah * bl + al * bh) << 16) >>> 0)) | 0;
  }
  function mulberry32(a){
    return function(){
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = imul(a ^ (a >>> 15), 1 | a);
      t = (t + imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function makeRng(seed){
    var n = (typeof seed === 'number' && isFinite(seed)) ? (seed >>> 0) : hashStr(String(seed));
    var r = mulberry32(n);
    return {
      next: function(){ return r(); },
      int: function(lo, hi){ if (hi < lo) { var t = lo; lo = hi; hi = t; } return lo + Math.floor(r() * (hi - lo + 1)); },
      pick: function(arr){ return arr[Math.floor(r() * arr.length)]; },
      chance: function(p){ return r() < p; }
    };
  }
  function shuffle(arr, R){
    for (var i = arr.length - 1; i > 0; i--){
      var j = Math.floor(R.next() * (i + 1));
      var tmp = arr[i]; arr[i] = arr[j]; arr[j] = tmp;
    }
    return arr;
  }

  /* ---------- 문제 뼈대 · 오답 다듬기 ---------- */
  function base(unitId, skill){
    return {
      unit: unitId, skill: skill, prompt: '', answer: null, wrongs: [],
      choices: [], errMap: {}, patterns: [],
      manip: null, reveal: null, explain: { rule: '', steps: [] },
      verify: null, fact: null
    };
  }
  function addW(q, v, tag){
    if (v === null || v === undefined) return;
    if (typeof v === 'number' && !isFinite(v)) return;
    if (v === q.answer) return;
    if (typeof v === 'number' && v < 0) return;
    if (typeof v === 'string' && !v.length) return;
    for (var i = 0; i < q.wrongs.length; i++) if (q.wrongs[i].v === v) return;
    q.wrongs.push({ v: v, tag: tag });
  }
  var PAD_OFFSETS = [1, -1, 2, -2, 10, -10, 3, -3, 5, -5, 20, -20, 100, -100, 30, -30];
  function finish(q, R, nChoices){
    var need = (nChoices || 4) - 1;
    /* 답과 같은 오답 후보는 버린다 (생성 중 q.answer 를 나중에 정한 경우까지 안전하게) */
    var clean = [];
    for (var c = 0; c < q.wrongs.length; c++){
      if (q.wrongs[c].v !== q.answer) clean.push(q.wrongs[c]);
    }
    q.wrongs = clean;
    if (typeof q.answer === 'number'){
      for (var k = 0; k < PAD_OFFSETS.length && q.wrongs.length < need; k++){
        var v = q.answer + PAD_OFFSETS[k];
        var tag = (Math.abs(PAD_OFFSETS[k]) === 1) ? 'off_by_1'
          : ((PAD_OFFSETS[k] % 10 === 0) ? 'place_value_confusion' : 'weak_fact');
        addW(q, v, tag);
      }
    }
    if (q.wrongs.length < need) throw new Error('not enough distractors: ' + q.unit + ' (' + q.wrongs.length + '/' + need + ')');
    q.wrongs = q.wrongs.slice(0, need);
    var vals = [q.answer];
    q.errMap = {};
    var pats = [];
    for (var i = 0; i < q.wrongs.length; i++){
      var w = q.wrongs[i];
      vals.push(w.v);
      q.errMap[String(w.v)] = w.tag;
      if (pats.indexOf(w.tag) === -1) pats.push(w.tag);
    }
    q.patterns = pats;
    q.choices = shuffle(vals, R);
    delete q.wrongs;
    return q;
  }
  function skillOf(u, part){ return u.id.replace(/^m_/, '') + '.' + part; }
  function wantPart(opts){ return (opts && opts.skillPart) ? String(opts.skillPart) : null; }
  /* 숫자 뒤 조사 은/는 — 끝자리 수의 받침에 맞춘다 (예: 47은, 42는) */
  function eun(v){
    var d = Math.abs(Number(v)) % 10;
    return (d === 0 || d === 1 || d === 3 || d === 6 || d === 7 || d === 8) ? '은' : '는';
  }
  function iga(v){ return eun(v) === '은' ? '이' : '가'; }
  function eieyo(v){ return eun(v) === '은' ? '이에요' : '예요'; }

  /* ======================================================================
     SVG 조작물 — 따뜻한 클레이 느낌 인라인 SVG (external URL 없음)
     ====================================================================== */
  var C = {
    paper: '#FFF6E4', paperEdge: '#E6CBA0', ink: '#3B2A1D', soft: '#6B5544',
    a: '#E2643A', aEdge: '#9F3C17', b: '#3F8F7A', bEdge: '#255F4F',
    gold: '#F2A93B', goldEdge: '#B47619', blue: '#6FA8DC', blueEdge: '#3D70A0',
    purple: '#B07CC6', purpleEdge: '#7A4C8F', red: '#C9453A', cream: '#FFF8EA',
    cell: '#FFFDF6', cellEdge: '#D9BC8B', track: '#EBD8B6', white: '#FFFFFF'
  };
  function sEsc(s){
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function svgOpen(w, h, label){
    return '<svg class="ma-svg" viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + sEsc(label || '수학 그림') + '" preserveAspectRatio="xMidYMid meet">';
  }
  function paper(w, h){
    return '<rect x="1.5" y="1.5" width="' + (w - 3) + '" height="' + (h - 3) + '" rx="18" fill="' + C.paper + '" stroke="' + C.paperEdge + '" stroke-width="3"/>';
  }
  function dotSvg(x, y, r, color, edge){
    return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + color + '" stroke="' + edge + '" stroke-width="2.5"/>' +
      '<ellipse cx="' + (x - r * 0.28) + '" cy="' + (y - r * 0.34) + '" rx="' + (r * 0.34) + '" ry="' + (r * 0.22) + '" fill="' + C.white + '" opacity=".42"/>';
  }
  function crossSvg(x, y, r){
    return '<path d="M' + (x - r) + ' ' + (y - r) + ' L' + (x + r) + ' ' + (y + r) + ' M' + (x + r) + ' ' + (y - r) + ' L' + (x - r) + ' ' + (y + r) + '" stroke="' + C.red + '" stroke-width="3.5" stroke-linecap="round" fill="none"/>';
  }
  function txt(x, y, s, size, fill, anchor, weight){
    return '<text x="' + x + '" y="' + y + '" font-family="Jua, Pretendard, sans-serif" font-size="' + size + '" font-weight="' + (weight || 400) + '" fill="' + (fill || C.ink) + '" text-anchor="' + (anchor || 'middle') + '">' + sEsc(s) + '</text>';
  }

  /* 십 프레임 — count 만큼 채운 점. opts:{filled, color, cross, ghost, twoFrames, label} */
  function svgTenFrame(m){
    var total = m.count || 0;
    var two = (m.twoFrames || m.mode === 'add' || m.mode === 'sub' || total > 10);
    var W = two ? 344 : 190, H = 92;
    var cell = 27, gap = 4, ox = two ? 10 : 22, oy = 10;
    var s = svgOpen(W, H, m.label || '십 칸 점판');
    s += paper(W, H);
    var frames = two ? 2 : 1;
    var idx = 0;
    var filled = (m.filled !== undefined) ? m.filled : total;
    var a = (m.a !== undefined) ? m.a : total;
    var b = (m.b || 0);
    for (var f = 0; f < frames; f++){
      var fx = ox + f * (5 * cell + 4 * gap + 14);
      for (var k = 0; k < 10; k++){
        var col = k % 5, row = Math.floor(k / 5);
        var cx = fx + col * (cell + gap), cy = oy + row * (cell + gap);
        s += '<rect x="' + cx + '" y="' + cy + '" width="' + cell + '" height="' + cell + '" rx="8" fill="' + C.cell + '" stroke="' + C.cellEdge + '" stroke-width="2"/>';
        var filledHere = idx < filled;
        var isB = idx >= a && idx < a + b;
        var isCross = m.cross && idx >= filled - (m.cross || 0) && idx < filled;
        var isGhost = m.ghost && idx >= filled && idx < filled + m.ghost;
        if (filledHere){
          s += dotSvg(cx + cell / 2, cy + cell / 2, 10, isB ? C.b : C.a, isB ? C.bEdge : C.aEdge);
          if (isCross) s += crossSvg(cx + cell / 2, cy + cell / 2, 8.5);
        } else if (isGhost){
          s += '<circle cx="' + (cx + cell / 2) + '" cy="' + (cy + cell / 2) + '" r="8.5" fill="none" stroke="' + C.goldEdge + '" stroke-width="2.5" stroke-dasharray="4 4"/>';
        }
        idx++;
      }
    }
    if (m.mode === 'make10' || m.ghost){
      /* 빈 칸 개수(=정답)를 적어 두면 아이가 세지 않고 그대로 읽어 버린다.
         문제에서 직접 세도록 유도하는 문구만 남긴다. */
      s += txt(W - 12, H - 8, '빈 칸을 채워 10을 만들어 봐', 12, C.goldEdge, 'end', 700);
    }
    s += '</svg>';
    return s;
  }

  /* 점 무리 비교 — 왼쪽·오른쪽 */
  function svgDots(m){
    var W = 344, H = 150;
    var s = svgOpen(W, H, '점 무리 비교 · 왼쪽과 오른쪽 점을 세어 봐');
    s += paper(W, H);
    s += '<line x1="172" y1="16" x2="172" y2="134" stroke="' + C.paperEdge + '" stroke-width="3" stroke-dasharray="6 6"/>';
    function block(n, x0, color, edge){
      var r = 11, gx = 27, gy = 27, perRow = 4;
      var out = '';
      for (var i = 0; i < n; i++){
        var c = i % perRow, row = Math.floor(i / perRow);
        var rows = Math.ceil(n / perRow);
        var cx = x0 + 10 + c * gx + (gx - 4) * 0.5;
        var cy = 75 - (rows - 1) * gy / 2 + row * gy;
        out += dotSvg(cx, cy, r, color, edge);
      }
      return out;
    }
    s += block(m.left, 8, C.a, C.aEdge);
    s += block(m.right, 182, C.a, C.aEdge);
    s += '</svg>';
    return s;
  }

  /* 수 분해 (체리) */
  function svgBond(m){
    var W = 300, H = 156;
    var s = svgOpen(W, H, '수 분해 그림');
    s += paper(W, H);
    var whole = (m.whole !== null && m.whole !== undefined) ? String(m.whole) : '?';
    var left = (m.left !== null && m.left !== undefined) ? String(m.left) : (m.missingSide === 'left' ? '?' : String(m.part));
    var right = (m.right !== null && m.right !== undefined) ? String(m.right) : (m.missingSide === 'right' ? '?' : String(m.part));
    s += '<path d="M150 62 L88 98 M150 62 L212 98" stroke="' + C.paperEdge + '" stroke-width="4" stroke-linecap="round"/>';
    function node(x, y, v, color, edge, isQ){
      var out = '<circle cx="' + x + '" cy="' + y + '" r="32" fill="' + (isQ ? C.cream : color) + '" stroke="' + edge + '" stroke-width="3.5"' + (isQ ? ' stroke-dasharray="6 5"' : '') + '/>';
      out += '<ellipse cx="' + (x - 9) + '" cy="' + (y - 12) + '" rx="10" ry="5" fill="' + C.white + '" opacity=".35"/>';
      out += txt(x, y + 11, v, isQ ? 30 : 28, isQ ? C.soft : C.white, 'middle', 400);
      return out;
    }
    s += node(150, 40, whole, C.a, C.aEdge, false);
    s += node(78, 112, left, C.b, C.bEdge, left === '?');
    s += node(222, 112, right, C.b, C.bEdge, right === '?');
    s += '</svg>';
    return s;
  }

  /* 수직선 — 뛰어 세기 */
  function svgNumberLine(m){
    var W = 344, H = 112;
    var max = m.max || 20;
    var s = svgOpen(W, H, '수직선 ' + max + '까지');
    s += paper(W, H);
    var x0 = 26, x1 = W - 26, y = 78;
    s += '<line x1="' + x0 + '" y1="' + y + '" x2="' + x1 + '" y2="' + y + '" stroke="' + C.soft + '" stroke-width="3" stroke-linecap="round"/>';
    var step = m.step || 1;
    var n = Math.round(max / step);
    var gap = (x1 - x0) / n;
    function px(v){ return x0 + (v / max) * (x1 - x0); }
    var showLabelEvery = (max <= 20) ? 1 : Math.max(1, Math.round(10 / step));
    for (var i = 0; i <= n; i++){
      var v = i * step;
      var x = x0 + i * gap;
      var big = (Math.abs(v % 10) < 1e-9) || max <= 20;
      s += '<line x1="' + x + '" y1="' + (y - (big ? 7 : 4)) + '" x2="' + x + '" y2="' + (y + (big ? 4 : 2)) + '" stroke="' + C.soft + '" stroke-width="2"/>';
      /* 뛰어 세기 문제에서는 도착 눈금에 수를 적으면 정답이 그대로 보인다. 그 자리만 '?'로 남긴다. */
      var isTarget = (m.prev !== null && m.prev !== undefined && Math.abs(v - (m.prev + step)) < 1e-9);
      if (i % showLabelEvery === 0 && max <= 100 && (max <= 20 || v % 10 === 0) && !isTarget){
        s += txt(x, y + 20, String(v), max <= 20 ? 9 : 10, C.soft, 'middle', 700);
      }
    }
    if (m.prev !== null && m.prev !== undefined){
      var pxp = px(m.prev);
      var jump = m.step || 1;
      var pxn = Math.min(px(m.prev + jump), x1);
      s += '<path d="M' + pxp + ' ' + (y - 4) + ' Q' + ((pxp + pxn) / 2) + ' ' + (y - 46) + ' ' + pxn + ' ' + (y - 4) + '" fill="none" stroke="' + C.a + '" stroke-width="4" stroke-linecap="round"/>';
      s += '<circle cx="' + pxp + '" cy="' + y + '" r="7" fill="' + C.a + '" stroke="' + C.aEdge + '" stroke-width="2"/>';
      s += txt(pxp, y - 34, String(m.prev), 13, C.ink, 'middle', 700);
      s += '<circle cx="' + pxn + '" cy="' + y + '" r="8" fill="' + C.cream + '" stroke="' + C.aEdge + '" stroke-width="3" stroke-dasharray="4 3"/>';
      s += txt(pxn, y - 42, '?', 16, C.aEdge, 'middle', 700);
    }
    s += '</svg>';
    return s;
  }

  /* 둘씩 묶기 — 짝수·홀수 */
  function svgPairs(m){
    var n = m.n || 0;
    var pairs = Math.floor(n / 2);
    var W = 344, H = 138;
    var s = svgOpen(W, H, '점을 둘씩 묶은 그림');
    s += paper(W, H);
    var boxW = 38, gap = 8, perRow = Math.min(pairs || 1, 7);
    var rows = Math.max(1, Math.ceil((pairs + (n % 2 ? 1 : 0)) / perRow));
    var totalCells = pairs + (n % 2 ? 1 : 0);
    for (var i = 0; i < totalCells; i++){
      var col = i % perRow, row = Math.floor(i / perRow);
      var x = 14 + col * (boxW + gap), y = 12 + row * 56;
      if (row >= Math.floor((H - 20) / 56)) break;
      if (i < pairs){
        s += '<rect x="' + x + '" y="' + y + '" width="' + boxW + '" height="46" rx="14" fill="' + C.cream + '" stroke="' + C.bEdge + '" stroke-width="2.5"/>';
        s += dotSvg(x + 11, y + 23, 8, C.b, C.bEdge) + dotSvg(x + 27, y + 23, 8, C.b, C.bEdge);
      } else {
        s += '<rect x="' + x + '" y="' + y + '" width="' + boxW + '" height="46" rx="14" fill="' + C.cream + '" stroke="' + C.goldEdge + '" stroke-width="2.5" stroke-dasharray="5 4"/>';
        s += dotSvg(x + 19, y + 23, 9, C.a, C.aEdge);
        /* '1개 남음'을 적으면 짝수·홀수 답이 그대로 노출된다. 점만 보고 짝을 지어 보게 한다. */
      }
    }
    s += '</svg>';
    return s;
  }

  /* 자릿값 블록 — 십 막대 · 낱개 큐브 (100은 넓적) */
  function svgBaseTen(m){
    var tens = m.tens || 0, ones = m.ones || 0, hundreds = m.hundreds || 0;
    var W = 344, H = 150;
    var s = svgOpen(W, H, '십 막대와 낱개 블록');
    s += paper(W, H);
    var x = 16;
    if (hundreds){
      s += '<rect x="' + x + '" y="20" width="96" height="96" rx="8" fill="' + C.gold + '" stroke="' + C.goldEdge + '" stroke-width="3"/>';
      for (var gx = 0; gx < 4; gx++) for (var gy = 0; gy < 4; gy++){
        s += '<rect x="' + (x + 6 + gx * 22) + '" y="' + (26 + gy * 22) + '" width="18" height="18" rx="3" fill="' + C.cream + '" opacity=".35"/>';
      }
      s += txt(x + 48, 132, '100', 13, C.ink, 'middle', 700);
      x += 112;
    }
    for (var t = 0; t < tens && t < 9; t++){
      var tx = x + t * 21;
      s += '<rect x="' + tx + '" y="22" width="15" height="88" rx="5" fill="' + C.blue + '" stroke="' + C.blueEdge + '" stroke-width="2.5"/>';
      for (var k = 1; k < 10; k++) s += '<line x1="' + (tx + 1) + '" y1="' + (22 + k * 8.8) + '" x2="' + (tx + 14) + '" y2="' + (22 + k * 8.8) + '" stroke="' + C.blueEdge + '" stroke-width="1.2" opacity=".55"/>';
    }
    if (tens) x += Math.min(tens, 9) * 21 + 10;
    /* 십·낱개 개수 글씨는 정답을 그대로 알려 주므로 그리지 않는다. 블록을 세어 보게 한다. */
    var ox = x;
    for (var o = 0; o < ones && o < 9; o++){
      var cx = ox + (o % 5) * 20, cy = 26 + Math.floor(o / 5) * 24;
      s += '<rect x="' + cx + '" y="' + cy + '" width="15" height="15" rx="4" fill="' + C.a + '" stroke="' + C.aEdge + '" stroke-width="2.2"/>';
    }
    if (!tens && !ones && !hundreds) s += txt(W / 2, 80, '0', 28, C.soft, 'middle', 700);
    s += '</svg>';
    return s;
  }

  /* 세로셈 — 받아올림(↑)·받아내림(↖) 표시를 reveal 때 보여 준다 */
  function colCount(a, b, op){
    var cols = Math.max(String(a).length, String(b).length);
    if (op === '+' && a + b >= Math.pow(10, cols)) cols++;
    if (cols < 2) cols = 2;
    return Math.min(cols, 4);
  }
  function colDigits(n, cols){
    var str = String(n);
    var arr = [];
    for (var i = 0; i < cols; i++){
      var idx = str.length - 1 - i;
      arr.push(idx >= 0 ? str.charAt(idx) : '');
    }
    return arr; /* [일, 십, 백] */
  }
  function svgColumn(m){
    var op = m.op || '+';
    var a = m.a, b = m.b;
    var cols = m.cols || colCount(a, b, op);
    var cw = 54, W = Math.max(220, cols * cw + 56), H = 186;
    var s = svgOpen(W, H, '세로셈 ' + a + (op === '+' ? ' 더하기 ' : ' 빼기 ') + b);
    s += paper(W, H);
    var x0 = (W - cols * cw) / 2, yA = 56, yB = 94, yL = 116, yR = 158;
    var heads = cols === 4 ? ['천', '백', '십', '일'] : (cols === 3 ? ['백', '십', '일'] : ['십', '일']);
    for (var c = 0; c < cols; c++){
      var hx = x0 + (cols - 1 - c) * cw + cw / 2;
      s += txt(hx, 26, heads[heads.length - 1 - c] || '', 12, C.soft, 'middle', 700);
    }
    var da = colDigits(a, cols), db = colDigits(b, cols);
    for (var i = 0; i < cols; i++){
      var x = x0 + (cols - 1 - i) * cw + cw / 2;
      if (da[i] !== '') s += txt(x, yA, da[i], 32, C.ink, 'middle', 400);
      if (db[i] !== '') s += txt(x, yB, db[i], 32, C.ink, 'middle', 400);
    }
    s += txt(x0 - 14, yB, op === '+' ? '+' : '−', 28, C.soft, 'middle', 400);
    s += '<line x1="' + (x0 - 6) + '" y1="' + yL + '" x2="' + (x0 + cols * cw + 6) + '" y2="' + yL + '" stroke="' + C.soft + '" stroke-width="3.5" stroke-linecap="round"/>';
    if (m.reveal){
      var res = (op === '+' ? a + b : a - b);
      var dr = colDigits(res, cols);
      for (var r = 0; r < cols; r++){
        var rx = x0 + (cols - 1 - r) * cw + cw / 2;
        if (dr[r] !== '') s += txt(rx, yR, dr[r], 34, op === '+' ? C.b : C.a, 'middle', 400);
      }
      if (m.mark === 'carry'){
        var marks = m.carries || []; /* [{col:1, val:'1'}] col: 0=일,1=십,2=백 */
        for (var q = 0; q < marks.length; q++){
          var mx = x0 + (cols - 1 - marks[q].col) * cw + cw / 2;
          s += '<circle cx="' + mx + '" cy="' + 36 + '" r="11" fill="' + C.gold + '" stroke="' + C.goldEdge + '" stroke-width="2"/>';
          s += txt(mx, 41, String(marks[q].val), 14, C.ink, 'middle', 700);
        }
      } else if (m.mark === 'borrow'){
        var bm = m.borrows || []; /* [{from:2, to:0}] from: 자리, to: 빌려 받는 자리 */
        for (var w = 0; w < bm.length; w++){
          var fx = x0 + (cols - 1 - bm[w].from) * cw + cw / 2;
          var tx = x0 + (cols - 1 - bm[w].to) * cw + cw / 2;
          s += '<path d="M' + fx + ' ' + 62 + ' Q' + ((fx + tx) / 2) + ' ' + 70 + ' ' + tx + ' ' + 64 + '" fill="none" stroke="' + C.red + '" stroke-width="2.5" stroke-dasharray="4 3"/>';
          s += txt(fx + 22, 62, '−1', 12, C.red, 'middle', 700);
          s += txt(tx - 20, 52, '+10', 12, C.red, 'middle', 700);
        }
      }
    } else {
      s += txt(x0 + cols * cw / 2, yR, '?', 34, C.aEdge, 'middle', 700);
    }
    s += '</svg>';
    return s;
  }

  /* 점 배열 — 곱셈 */
  function svgArray(m){
    var rows = m.rows || 0, cols = m.cols || 0;
    var zero = !!m.zero || rows === 0 || cols === 0;
    var big = (rows * cols > 45) || rows > 6 || cols > 6;
    var gap = big ? 19 : 25, r = big ? 6 : 7.5;
    var W = Math.max(190, cols * gap + 44), H = Math.max(74, rows * gap + 40);
    if (W > 340){ gap = Math.floor(296 / Math.max(cols, 1)); W = cols * gap + 44; if (gap < 12) { gap = 12; r = 4.5; } }
    var s = svgOpen(W, H, '점 배열 ' + rows + '줄 ' + cols + '개');
    s += paper(W, H);
    if (zero){
      s += txt(W / 2, H / 2 + 8, '0묶음이면 0개예요', 17, C.soft, 'middle', 700);
      s += '</svg>';
      return s;
    }
    var ox = (W - (cols - 1) * gap) / 2, oy = Math.max(16, (H - (rows - 1) * gap) / 2);
    for (var rw = 0; rw < rows; rw++){
      if (m.groups){
        var gx = ox - gap / 2 - 2, gy = oy + rw * gap;
        s += '<rect x="' + (gx - 2) + '" y="' + (gy - 11) + '" width="' + ((cols - 1) * gap + gap + 4) + '" height="22" rx="11" fill="none" stroke="' + C.paperEdge + '" stroke-width="2"/>';
      }
      for (var cl = 0; cl < cols; cl++){
        s += dotSvg(ox + cl * gap, oy + rw * gap, r, m.color === 'b' ? C.b : C.a, m.color === 'b' ? C.bEdge : C.aEdge);
      }
    }
    s += '</svg>';
    return s;
  }

  /* 묶음 상자 — 나눗셈 (똑같이 나누기 · 묶기 · 몫과 나머지) */
  function svgGroups(m){
    var total = m.total, per = m.per, boxes = m.boxes, extra = m.extra || 0;
    var W = 344;
    var useDots = per <= 6 && total <= 36;
    var wantBoxW = useDots ? (per * 15 + 16) : 96;
    var maxCols = Math.max(1, Math.floor((W - 16) / (wantBoxW + 6)));
    var colsPerRow = Math.max(1, Math.min(useDots ? 4 : 3, boxes + (extra ? 1 : 0), maxCols));
    var boxW = Math.min(wantBoxW, Math.floor((W - 16) / colsPerRow) - 6);
    var totalBoxes = boxes + (extra ? 1 : 0);
    var rows = Math.ceil(totalBoxes / colsPerRow);
    var boxH = useDots ? 42 : 38;
    var H = Math.max(96, rows * (boxH + 12) + 36);
    var y0 = 28;
    var s = svgOpen(W, H, '점 묶음 상자 그림');
    s += paper(W, H);
    s += txt(W - 12, 18, '전체 ' + total + '개', 11, C.soft, 'end', 700);
    var usedCols = Math.min(colsPerRow, totalBoxes);
    var rowW = usedCols * (boxW + 6);
    var startX = (W - rowW) / 2 + 3;
    for (var i = 0; i < boxes; i++){
      var col = i % colsPerRow, row = Math.floor(i / colsPerRow);
      var x = startX + col * (boxW + 6), y = y0 + row * (boxH + 12);
      s += '<rect x="' + x + '" y="' + y + '" width="' + boxW + '" height="' + boxH + '" rx="12" fill="' + C.cream + '" stroke="' + C.bEdge + '" stroke-width="2.5"/>';
      if (useDots){
        var dx = (boxW - 8) / per; var dr = Math.max(3.5, Math.min(6, dx * 0.34));
        for (var d = 0; d < per; d++) s += dotSvg(x + 4 + dx * (d + 0.5), y + boxH / 2, dr, C.b, C.bEdge);
      } else {
        /* 점이 많아 글씨로 대신할 때도 '몇 개씩'은 숨긴다(나눗셈의 답이 될 수 있으므로). */
        s += txt(x + boxW / 2, y + boxH / 2 + 6, '?개씩', 15, C.bEdge, 'middle', 700);
      }
    }
    if (extra){
      var ec = boxes % colsPerRow, er = Math.floor(boxes / colsPerRow);
      var ex = startX + ec * (boxW + 6), ey = y0 + er * (boxH + 12);
      s += '<rect x="' + ex + '" y="' + ey + '" width="' + boxW + '" height="' + boxH + '" rx="12" fill="' + C.cream + '" stroke="' + C.goldEdge + '" stroke-width="2.5" stroke-dasharray="6 4"/>';
      /* 나머지 개수를 적으면 '몫 … 나머지' 답이 그대로 노출된다. 점만 찍어 아이가 세게 한다. */
      if (useDots && extra <= 6){
        var dx2 = (boxW - 8) / extra; var dr2 = Math.max(3.5, Math.min(6, dx2 * 0.34));
        for (var e = 0; e < extra; e++) s += dotSvg(ex + 4 + dx2 * (e + 0.5), ey + boxH / 2, dr2, C.gold, C.goldEdge);
      } else {
        s += txt(ex + boxW / 2, ey + boxH / 2 + 6, '남은 점', 13, C.goldEdge, 'middle', 700);
      }
    }
    s += '</svg>';
    return s;
  }

  /* 부분곱 상자 — (두 자리)×(한 자리/두 자리) */
  function svgPartial(m){
    var a = m.a, b = m.b;
    var W = 276, H = 206;
    var s = svgOpen(W, H, a + ' 곱하기 ' + b);
    s += paper(W, H);
    s += txt(W - 26, 46, String(a), 30, C.ink, 'end', 400);
    s += txt(26, 80, '×', 26, C.soft, 'middle', 400);
    s += txt(W - 26, 80, String(b), 30, C.ink, 'end', 400);
    s += '<line x1="20" y1="94" x2="' + (W - 20) + '" y2="94" stroke="' + C.soft + '" stroke-width="3.5" stroke-linecap="round"/>';
    if (!m.reveal){
      s += txt(W - 28, 142, '?', 34, C.aEdge, 'end', 700);
      s += '</svg>';
      return s;
    }
    var x = Math.floor(a / 10), u = a % 10;
    var y = Math.floor(b / 10), v = b % 10;
    if (m.mode === 'mul22'){
      var p1 = a * v, p2 = a * y * 10;
      s += txt(18, 128, a + '×' + v + ' = ' + p1, 12, C.soft, 'start', 700);
      s += txt(W - 24, 132, String(p1), 24, C.bEdge, 'end', 700);
      s += txt(18, 164, a + '×' + (y * 10) + ' = ' + p2, 12, C.soft, 'start', 700);
      s += txt(W - 24, 168, String(p2), 24, C.aEdge, 'end', 700);
      s += '<line x1="20" y1="180" x2="' + (W - 20) + '" y2="180" stroke="' + C.paperEdge + '" stroke-width="2" stroke-dasharray="5 4"/>';
      s += txt(W - 24, 200, String(a * b), 22, C.ink, 'end', 400);
    } else {
      var q1 = u * b, q2 = x * b * 10;
      s += txt(18, 128, u + '×' + b + ' = ' + q1, 12, C.soft, 'start', 700);
      s += txt(W - 24, 132, String(q1), 24, C.bEdge, 'end', 700);
      s += txt(18, 164, (x * 10) + '×' + b + ' = ' + q2, 12, C.soft, 'start', 700);
      s += txt(W - 24, 168, String(q2), 24, C.aEdge, 'end', 700);
      s += '<line x1="20" y1="180" x2="' + (W - 20) + '" y2="180" stroke="' + C.paperEdge + '" stroke-width="2" stroke-dasharray="5 4"/>';
      s += txt(W - 24, 200, String(a * b), 22, C.ink, 'end', 400);
    }
    s += '</svg>';
    return s;
  }

  /* 세 수 카드 */
  function svgCards(m){
    var W = 344, H = 86;
    var s = svgOpen(W, H, '세 수 ' + m.a + ' ' + m.ops[0] + ' ' + m.b + ' ' + m.ops[1] + ' ' + m.c);
    s += paper(W, H);
    var items = [
      { t: String(m.a), k: 'num' },
      { t: m.ops[0] === '+' ? '+' : '−', k: 'op' },
      { t: String(m.b), k: 'num' },
      { t: m.ops[1] === '+' ? '+' : '−', k: 'op' },
      { t: String(m.c), k: 'num' },
      { t: '=', k: 'op' },
      { t: '?', k: 'q' }
    ];
    var widths = items.map(function(it){ return it.k === 'num' || it.k === 'q' ? 36 : 20; });
    var totalW = 0; for (var w = 0; w < widths.length; w++) totalW += widths[w];
    var x = (W - totalW) / 2 + 4;
    for (var i = 0; i < items.length; i++){
      var it = items[i];
      if (it.k === 'num' || it.k === 'q'){
        var hint = m.reveal && m.hint && ((i === 0 && ((m.ops[0] === '+' && m.a + m.b === 10) || (m.ops[0] === '-'))) || (i === 4 && m.a + m.c === 10));
        var fill = it.k === 'q' ? C.cream : (hint ? C.gold : C.cream);
        var edge = it.k === 'q' ? C.aEdge : (hint ? C.goldEdge : C.paperEdge);
        s += '<rect x="' + x + '" y="22" width="32" height="42" rx="12" fill="' + fill + '" stroke="' + edge + '" stroke-width="2.5"' + (it.k === 'q' ? ' stroke-dasharray="5 4"' : '') + '/>';
        s += txt(x + 16, 51, it.t, 22, it.k === 'q' ? C.aEdge : C.ink, 'middle', 400);
      } else {
        s += txt(x + 10, 50, it.t, 22, C.soft, 'middle', 400);
      }
      x += widths[i];
    }
    if (m.reveal && m.hint) s += txt(W / 2, 78, '10이 되는 두 수를 먼저!', 11, C.goldEdge, 'middle', 700);
    s += '</svg>';
    return s;
  }

  /* 테이프/막대 모델 — □ 찾기 · 문장제 */
  function svgTape(m){
    var W = 344, H = 110;
    var s = svgOpen(W, H, m.label || '막대 모델');
    s += paper(W, H);
    var parts = m.parts || [];
    var sumW = 0; for (var i = 0; i < parts.length; i++) sumW += (parts[i].w || 1);
    var barW = W - 36, x = 18, y = 34, barH = 34;
    var acc = 0;
    for (var p = 0; p < parts.length; p++){
      var pw = barW * ((parts[p].w || 1) / sumW);
      var px = x + acc;
      var isQ = !!parts[p].unknown;
      s += '<rect x="' + px + '" y="' + y + '" width="' + Math.max(4, pw - 3) + '" height="' + barH + '" rx="10" fill="' + (isQ ? C.cream : (p % 2 ? C.b : C.a)) + '" stroke="' + (isQ ? C.goldEdge : (p % 2 ? C.bEdge : C.aEdge)) + '" stroke-width="2.5"' + (isQ ? ' stroke-dasharray="6 4"' : '') + '/>';
      s += txt(px + pw / 2, y + 23, parts[p].label, 17, isQ ? C.goldEdge : C.white, 'middle', 400);
      acc += pw;
    }
    if (m.topLabel){
      s += '<path d="M' + x + ' 22 L' + x + ' 18 L' + (x + barW - 2) + ' 18 L' + (x + barW - 2) + ' 22" fill="none" stroke="' + C.soft + '" stroke-width="2.5"/>';
      s += txt(W / 2, 14, m.topLabel, 12, C.soft, 'middle', 700);
    }
    if (m.note) s += txt(W / 2, 92, m.note, 13, C.soft, 'middle', 700);
    s += '</svg>';
    return s;
  }

  /* 어림 수직선 — 가까운 십/백으로 */
  function svgRoundLine(m){
    var unit = m.unit || 10;
    var W = 344, H = 132;
    var s = svgOpen(W, H, m.a + '과 ' + m.b + '을 ' + unit + ' 단위로 어림');
    s += paper(W, H);
    function one(v, y, color, edge, caption){
      var lo = Math.floor(v / unit) * unit;
      var x0 = 26, x1 = W - 26;
      var start = lo - unit;
      var span = unit * 3;
      function px(val){ return x0 + ((val - start) / span) * (x1 - x0); }
      var out = '<line x1="' + x0 + '" y1="' + y + '" x2="' + x1 + '" y2="' + y + '" stroke="' + C.soft + '" stroke-width="2.5"/>';
      for (var k = 0; k <= 3; k++){
        var tv = start + k * unit;
        var tx = px(tv);
        out += '<line x1="' + tx + '" y1="' + (y - 6) + '" x2="' + tx + '" y2="' + (y + 6) + '" stroke="' + C.soft + '" stroke-width="2"/>';
        if (tv >= 0) out += txt(tx, y + 19, String(tv), 11, C.soft, 'middle', 700);
      }
      var near = Math.round(v / unit) * unit;
      if (near < 0) near = 0;
      out += '<circle cx="' + px(v) + '" cy="' + y + '" r="7" fill="' + color + '" stroke="' + edge + '" stroke-width="2"/>';
      out += txt(px(v), y - 14, String(v), 13, edge, 'middle', 700);
      out += '<path d="M' + px(v) + ' ' + (y - 26) + ' Q' + ((px(v) + px(near)) / 2) + ' ' + (y - 40) + ' ' + px(near) + ' ' + (y - 8) + '" fill="none" stroke="' + C.goldEdge + '" stroke-width="3" stroke-linecap="round"/>';
      out += '<circle cx="' + px(near) + '" cy="' + y + '" r="9" fill="none" stroke="' + C.goldEdge + '" stroke-width="3"/>';
      out += txt(W - 12, y - 22, caption + ' ' + near, 12, C.goldEdge, 'end', 700);
      return out;
    }
    s += one(m.a, 56, C.a, C.aEdge, '약');
    s += one(m.b, 108, C.b, C.bEdge, '약');
    s += '</svg>';
    return s;
  }

  /* 분수 — 막대 · 비교 */
  function svgFraction(m){
    var W = 344, H = m.mode === 'compare' ? 170 : 112;
    var s = svgOpen(W, H, '분수 그림');
    s += paper(W, H);
    function bar(denom, num, y, color, edge, label){
      var x0 = 22, barW = W - 44, segW = barW / denom;
      var out = '';
      for (var i = 0; i < denom; i++){
        var fill = i < num ? color : C.cream;
        out += '<rect x="' + (x0 + i * segW) + '" y="' + y + '" width="' + (segW - 2) + '" height="40" rx="6" fill="' + fill + '" stroke="' + edge + '" stroke-width="2.5"/>';
      }
      if (label) out += txt(x0 + barW / 2, y + 62, label, 16, C.ink, 'middle', 700);
      return out;
    }
    if (m.mode === 'compare'){
      s += bar(m.a, 1, 20, C.a, C.aEdge, '1/' + m.a);
      s += bar(m.b, 1, 86, C.b, C.bEdge, '1/' + m.b);
    } else {
      s += bar(m.denom || 4, m.num || 1, 26, C.a, C.aEdge, '');
      /* 분수 값(=정답)을 그림 아래에 적지 않는다. 칸 수와 색칠한 칸을 세어 보게 한다. */
      s += txt(W / 2, 96, '?', 22, C.aEdge, 'middle', 700);
    }
    s += '</svg>';
    return s;
  }

  function svgOf(manip){
    if (!manip || !manip.type) return '';
    switch (manip.type){
      case 'tenframe': return svgTenFrame(manip);
      case 'tenframe2': return svgTenFrame({
        count: (manip.a || 0) + (manip.b || 0) + (manip.a + manip.b > 10 ? 10 : 0),
        filled: (manip.a || 0) + (manip.b || 0),
        a: (manip.a || 0), b: (manip.b || 0),
        cross: manip.mode === 'sub' ? (manip.b || 0) : 0,
        twoFrames: true,
        label: manip.mode === 'sub' ? '두 십 칸에서 빼기' : '두 십 칸에 더하기'
      });
      case 'dots': return svgDots(manip);
      case 'bond': return svgBond(manip);
      case 'numberline': return svgNumberLine(manip);
      case 'pairs': return svgPairs(manip);
      case 'baseten': return svgBaseTen(manip);
      case 'column': return svgColumn(manip);
      case 'array': return svgArray(manip);
      case 'groups': return svgGroups(manip);
      case 'partial': return svgPartial(manip);
      case 'cards': return svgCards(manip);
      case 'tape': return svgTape(manip);
      case 'roundline': return svgRoundLine(manip);
      case 'fraction': return svgFraction(manip);
      case 'clock': return clockFace(manip);
      case 'ruler': return rulerFace(manip);
      case 'coins': return moneyFace(manip);
      case 'graph': return graphFace(manip);
      default: return '';
    }
  }
  function svgFor(q){
    var a = svgOf(q.manip);
    if (q.reveal) a += svgOf(q.reveal);
    return a;
  }

  /* ======================================================================
     26유닛 문제 생성기 — gen(unitId, difficulty 1..3, seed, opts)
     opts.skillPart: 특정 마이크로 스킬을 강제(복습용)
     ====================================================================== */
  var G = {};

  /* 1. 20까지 세기 */
  G.m_count20 = function(R, d, opts){
    var wp = wantPart(opts);
    var n;
    if (wp === 'ones') n = R.int(2, 10);
    else if (wp === 'teens') n = R.int(11, 20);
    else if (d === 1) n = R.int(2, 10);
    else if (d === 2) n = R.int(6, 15);
    else n = R.int(11, 20);
    var part = n <= 10 ? 'ones' : 'teens';
    var q = base('m_count20', 'count20.' + part);
    q.prompt = '점이 모두 몇 개일까?';
    q.answer = n;
    q.manip = { type: 'tenframe', count: n, mode: 'count', label: '십 칸 점판' };
    q.verify = { kind: 'count', args: [n] };
    addW(q, n + 1, 'off_by_1');
    if (n - 1 >= 1) addW(q, n - 1, 'skip_count');
    if (n > 10) addW(q, n - 10, 'place_value_confusion');
    if (n + 2 <= 20) addW(q, n + 2, 'off_by_1');
    q.explain = {
      rule: '마지막으로 부른 수가 모두 몇 개인지 알려 줘요',
      steps: n > 10
        ? ['10개를 먼저 세고, 남은 ' + (n - 10) + '개를 이어서 세요', '10 + ' + (n - 10) + ' = ' + n]
        : ['하나, 둘, 셋… 하고 하나씩 짚으며 세요', '마지막 수 ' + n + '이 점의 전체 개수예요']
    };
    return finish(q, R, 3);
  };

  /* 2. 많다·적다 비교 */
  G.m_compare10 = function(R, d, opts){
    var hi = d === 1 ? 6 : (d === 2 ? 8 : 10);
    var a = R.int(1, hi), b = R.int(1, hi), guard = 0;
    while (b === a && guard++ < 60) b = R.int(1, hi);
    if (b === a) b = (a % hi) + 1;
    var askLess = R.chance(0.35);
    var leftBig = a > b;
    var ans = askLess ? (leftBig ? '오른쪽' : '왼쪽') : (leftBig ? '왼쪽' : '오른쪽');
    var wrong = ans === '왼쪽' ? '오른쪽' : '왼쪽';
    var q = base('m_compare10', 'compare10.more');
    q.prompt = askLess ? '어느 쪽 점이 더 적을까?' : '어느 쪽 점이 더 많을까?';
    q.answer = ans;
    q.manip = { type: 'dots', left: a, right: b };
    q.verify = { kind: 'compare', args: [a, b, askLess ? 'less' : 'more'] };
    addW(q, wrong, 'compare_swap');
    q.errMap = {};
    q.errMap[wrong] = 'compare_swap';
    q.patterns = ['compare_swap'];
    // Spatial choices correspond to the pictured sides, never to a shuffled slot.
    q.fixedChoiceOrder = true;
    q.choices = ['왼쪽', '오른쪽'];
    q.explain = {
      rule: '하나씩 짝지어 보고, 남는 점이 있는 쪽이 더 많아요',
      steps: ['왼쪽 ' + a + '개, 오른쪽 ' + b + '개를 하나씩 이어 봐요', a + iga(a) + (leftBig ? ' 더 많아요' : ' 더 적어요') + (askLess ? ' 그래서 더 적은 쪽은 ' + ans + '이에요' : ' 그래서 더 많은 쪽은 ' + ans + '이에요')]
    };
    return q;
  };

  /* 3. 10 이하 가르기·모으기 */
  G.m_bond10 = function(R, d, opts){
    var wp = wantPart(opts);
    var max = d === 1 ? 6 : (d === 2 ? 8 : 10);
    var whole = R.int(3, max);
    var part = R.int(1, whole - 1);
    var missing = whole - part;
    var side = (wp === 'make') ? 'right' : (R.chance(0.5) ? 'left' : 'right');
    var q = base('m_bond10', 'bond10.' + (wp === 'make' ? 'make' : 'parts'));
    q.prompt = side === 'left' ? ('? 와 ' + part + '를 모으면 ' + whole) : (whole + ' = ' + part + ' + ?');
    q.answer = missing;
    q.manip = { type: 'bond', whole: whole, part: part, missingSide: side };
    if (side === 'left'){ q.manip.left = null; q.manip.right = part; }
    else { q.manip.left = part; q.manip.right = null; }
    q.verify = { kind: 'bond', args: [whole, part] };
    addW(q, whole, 'bond_missing_part');
    addW(q, part, 'bond_missing_part');
    addW(q, missing + 1, 'off_by_1');
    addW(q, missing - 1, 'off_by_1');
    q.explain = {
      rule: '전체에서 아는 부분을 덜어 내면 모르는 부분이 나와요',
      steps: ['전체 ' + whole + '에서 ' + part + '를 덜어 내요', whole + ' − ' + part + ' = ' + missing]
    };
    return finish(q, R, 3);
  };

  /* 4. 10 이내 더하기·빼기 */
  G.m_addsub10 = function(R, d, opts){
    var wp = wantPart(opts);
    var limit = d === 1 ? 5 : (d === 2 ? 8 : 10);
    var isAdd = wp ? wp === 'add' : R.chance(0.55);
    var q, a, b, ans;
    if (isAdd){
      a = R.int(1, limit - 1); b = R.int(1, limit - a);
      ans = a + b;
      q = base('m_addsub10', 'addsub10.add');
      q.prompt = a + '개에 ' + b + '개를 더하면 모두 몇 개일까?';
      q.manip = { type: 'tenframe', count: ans, filled: ans, a: a, b: b, mode: 'add', label: a + '개에 ' + b + '개 더하기' };
      q.verify = { kind: 'add', args: [a, b] };
      addW(q, Math.abs(a - b), 'op_confusion');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      q.explain = { rule: '더하기는 두 수를 모으는 거예요', steps: ['점 ' + a + '개와 ' + b + '개를 이어서 세요', a + ' + ' + b + ' = ' + ans] };
    } else {
      a = R.int(2, limit); b = R.int(1, a);
      ans = a - b;
      q = base('m_addsub10', 'addsub10.sub');
      q.prompt = a + '개에서 ' + b + '개를 빼면 몇 개 남을까?';
      q.manip = { type: 'tenframe', count: a, filled: a, cross: b, mode: 'sub', label: a + '개에서 ' + b + '개 빼기' };
      q.reveal = { type: 'tenframe', count: a, filled: ans, mode: 'count', label: '남은 점 ' + ans + '개' };
      q.verify = { kind: 'sub', args: [a, b] };
      addW(q, a + b, 'op_confusion');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      q.explain = { rule: '빼기는 덜어 내고 남은 수를 세는 거예요', steps: [a + '개에서 ' + b + '개에 X를 그어요', '남은 점은 ' + ans + '개예요'] };
    }
    q.answer = ans;
    return finish(q, R, 3);
  };

  /* 5. 10의 보수 */
  G.m_bond_to10 = function(R, d, opts){
    var p = R.int(1, 9);
    var ans = 10 - p;
    var q = base('m_bond_to10', 'bond_to10.partner');
    q.prompt = R.chance(0.5) ? ('? + ' + p + ' = 10') : (p + ' + ? = 10');
    q.answer = ans;
    q.manip = { type: 'tenframe', count: p, filled: p, ghost: ans, mode: 'make10', label: p + '에 얼마를 더하면 10일까' };
    q.reveal = { type: 'tenframe', count: 10, filled: 10, mode: 'count', label: '10개가 되었어요' };
    q.verify = { kind: 'sub', args: [10, p] };
    addW(q, p, 'ten_bond_weak');
    addW(q, ans + 1, 'ten_bond_weak');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + 2, 'ten_bond_weak');
    q.explain = {
      rule: '둘을 모아 10이 되는 짝을 찾아요',
      steps: [p + '에서 10까지 몇 칸이 비어 있을까요?', p + ' + ' + ans + ' = 10']
    };
    return finish(q, R, 4);
  };

  /* 6. 10을 넘어 더하고 빼기 */
  G.m_teens_addsub = function(R, d, opts){
    var wp = wantPart(opts);
    var isAdd = wp ? wp === 'add' : R.chance(0.5);
    var q, a, b, ans;
    if (isAdd){
      a = d === 1 ? R.int(8, 9) : R.int(5, 9);
      var need = 10 - a;
      var hiB = d === 1 ? Math.min(9, need + 2) : (d === 2 ? Math.min(9, need + 4) : 9);
      b = R.int(need + 1, hiB);
      ans = a + b;
      q = base('m_teens_addsub', 'teens_addsub.add');
      q.prompt = a + ' + ' + b + ' = ?';
      q.manip = { type: 'tenframe2', a: a, b: b, mode: 'add' };
      q.verify = { kind: 'add', args: [a, b] };
      addW(q, ans - 10, 'forgot_carry');
      addW(q, ans + 1, 'ten_bond_weak');
      addW(q, ans - 1, 'off_by_1');
      addW(q, ans - 2, 'off_by_1');
      q.explain = {
        rule: '먼저 10을 만들고, 남은 수를 더해요',
        steps: [a + '에 ' + need + '를 더하면 10이 돼요', '남은 ' + (b - need) + '를 10에 더하면 ' + ans + '이에요', a + ' + ' + b + ' = ' + ans]
      };
    } else {
      var u = d === 1 ? R.int(1, 5) : R.int(1, 8);
      a = 10 + u;
      var loB = u + 1;
      var hiB2 = d === 1 ? Math.min(9, u + 3) : 9;
      b = R.int(loB, Math.max(loB, hiB2));
      ans = a - b;
      q = base('m_teens_addsub', 'teens_addsub.sub');
      q.prompt = a + ' − ' + b + ' = ?';
      q.manip = { type: 'tenframe2', a: a, b: b, mode: 'sub' };
      q.reveal = { type: 'tenframe', count: a, filled: ans, mode: 'count', label: '남은 점 ' + ans + '개' };
      q.verify = { kind: 'sub', args: [a, b] };
      addW(q, a + b, 'op_confusion');
      addW(q, b - u, 'forgot_borrow');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      q.explain = {
        rule: '10에서 먼저 빼고, 남은 수를 더해요',
        steps: [a + '은 10과 ' + u + '이에요', '10 − ' + b + ' = ' + (10 - b) + ', ' + (10 - b) + ' + ' + u + ' = ' + ans]
      };
    }
    q.answer = ans;
    return finish(q, R, 4);
  };

  /* 7. 뛰어 세기 */
  G.m_skip_count = function(R, d, opts){
    var wp = wantPart(opts);
    var step = wp === 'by2' ? 2 : (wp === 'by5' ? 5 : (wp === 'by10' ? 10 : R.pick(d === 1 ? [5, 10] : [2, 5, 10])));
    var maxReach = d === 1 ? 20 : (d === 2 ? 50 : 100);
    if (step === 10 && maxReach < 20) maxReach = 20;
    var kMax = Math.floor((maxReach - step) / step);
    var k = R.int(1, Math.max(1, kMax));
    var prev = step * k;
    var next = prev + step;
    var q = base('m_skip_count', 'skip_count.by' + step);
    q.prompt = step + '씩 뛰어 세어요. ' + prev + ' 다음 수는?';
    q.answer = next;
    q.manip = { type: 'numberline', max: maxReach, step: step, prev: prev };
    q.verify = { kind: 'add', args: [prev, step] };
    addW(q, prev + 1, 'skip_error');
    addW(q, next + step, 'skip_error');
    addW(q, next - 1, 'off_by_1');
    addW(q, next + 1, 'off_by_1');
    addW(q, prev, 'skip_error');
    q.explain = {
      rule: step + '씩 뛰면 수가 ' + step + '만큼 커져요',
      steps: [prev + '에서 ' + step + '칸 오른쪽으로 뛰어요', prev + ' + ' + step + ' = ' + next]
    };
    return finish(q, R, 4);
  };

  /* 8. 짝수와 홀수 */
  G.m_even_odd = function(R, d, opts){
    var hi = d === 1 ? 10 : 20;
    var n = R.int(1, hi);
    var isEven = (n % 2 === 0);
    var ans = isEven ? '짝수' : '홀수';
    var wrong = isEven ? '홀수' : '짝수';
    var q = base('m_even_odd', 'even_odd.parity');
    q.prompt = n + eun(n) + ' 짝수일까요, 홀수일까요?';
    q.answer = ans;
    q.manip = { type: 'pairs', n: n };
    q.verify = { kind: 'parity', args: [n] };
    q.errMap = {}; q.errMap[wrong] = 'even_odd_swap'; q.patterns = ['even_odd_swap'];
    q.choices = shuffle([ans, wrong], R);
    q.explain = {
      rule: '둘씩 짝지어 남는 점이 없으면 짝수, 하나 남으면 홀수예요',
      steps: ['점을 둘씩 묶으면 ' + Math.floor(n / 2) + '묶음' + (isEven ? '으로 딱 맞아요' : '이 되고 1개가 남아요'), n + eun(n) + ' ' + ans + '예요']
    };
    return q;
  };

  /* 9. 십과 일, 자릿값 */
  G.m_place100 = function(R, d, opts){
    var wp = wantPart(opts);
    var variant = wp || R.pick(d === 1 ? ['tens_ones', 'make'] : ['tens_ones', 'make', 'tens_digit', 'round_tens']);
    var q, t, u, n;
    if (d === 3 && variant === 'round_tens' && R.chance(0.3)){
      q = base('m_place100', 'place100.digits');
      q.prompt = '100은 십이 몇 개일까?';
      q.answer = 10;
      q.manip = { type: 'baseten', hundreds: 1, tens: 0, ones: 0 };
      q.verify = { kind: 'placeval', args: [100, 'tens_count'] };
      addW(q, 1, 'place_value_confusion');
      addW(q, 9, 'off_by_1');
      addW(q, 100, 'place_value_confusion');
      q.explain = { rule: '십이 10개 모이면 100이에요', steps: ['10 + 10 + … 하고 십을 10번 모으면 100이 돼요', '100 = 십 10개'] };
      return finish(q, R, 4);
    }
    if (variant === 'round_tens'){
      t = R.int(2, 9); u = 0; n = t * 10;
      q = base('m_place100', 'place100.digits');
      q.prompt = n + eun(n) + ' 십이 몇 개일까?';
      q.answer = t;
      q.manip = { type: 'baseten', tens: t, ones: 0 };
      q.verify = { kind: 'placeval', args: [n, 'tens_count'] };
      addW(q, t + 1, 'off_by_1');
      addW(q, t - 1, 'off_by_1');
      addW(q, n, 'place_value_confusion');
      q.explain = { rule: '십이 ' + t + '개 모이면 ' + n + '이에요', steps: [n + '은 십 ' + t + '개로 이루어져 있어요', '그래서 답은 ' + t + '이에요'] };
      return finish(q, R, 4);
    }
    t = R.int(1, 9); u = R.int(1, 9);
    if (d === 1) t = R.int(2, 5);
    n = t * 10 + u;
    if (variant === 'tens_ones'){
      q = base('m_place100', 'place100.tens_ones');
      q.prompt = n + eun(n) + ' 십 ' + t + '개와 낱개 몇 개일까?';
      q.answer = u;
      q.manip = { type: 'baseten', tens: t, ones: u };
      q.verify = { kind: 'placeval', args: [n, 'ones'] };
      addW(q, t, 'place_value_confusion');
      addW(q, u + 1, 'off_by_1');
      addW(q, u - 1, 'off_by_1');
      addW(q, n, 'place_value_confusion');
      q.explain = { rule: '십의 자리 숫자는 십의 개수, 일의 자리 숫자는 낱개의 개수예요', steps: [t + '개의 십 막대와 ' + u + '개의 낱개 블록이 있어요', n + ' = ' + (t * 10) + ' + ' + u + ', 낱개는 ' + u + '개'] };
    } else if (variant === 'make'){
      q = base('m_place100', 'place100.tens_ones');
      q.prompt = '십 ' + t + '개와 낱개 ' + u + '개는 모두 얼마일까?';
      q.answer = n;
      q.manip = { type: 'baseten', tens: t, ones: u };
      q.verify = { kind: 'placeval', args: [n, 'number'] };
      addW(q, u * 10 + t, 'place_value_confusion');
      addW(q, n + 10, 'place_value_confusion');
      addW(q, n + 1, 'off_by_1');
      addW(q, n - 10 > 0 ? n - 10 : n - 1, 'place_value_confusion');
      q.explain = { rule: '십이 ' + t + '개면 ' + (t * 10) + ', 낱개가 ' + u + '개면 ' + u + '이에요', steps: [t + ' × 10 = ' + (t * 10), (t * 10) + ' + ' + u + ' = ' + n] };
    } else {
      q = base('m_place100', 'place100.digits');
      q.prompt = n + '에서 십의 자리 숫자는 몇일까?';
      q.answer = t;
      q.manip = { type: 'baseten', tens: t, ones: u };
      q.verify = { kind: 'placeval', args: [n, 'tens_digit'] };
      addW(q, u, 'place_value_confusion');
      addW(q, t + 1, 'off_by_1');
      addW(q, t - 1, 'off_by_1');
      q.explain = { rule: '오른쪽 첫째 자리가 일, 그다음이 십의 자리예요', steps: [n + '에서 십의 자리 숫자는 ' + t + '이에요', '일의 자리 숫자는 ' + u + '이에요'] };
    }
    return finish(q, R, 4);
  };

  /* 10. 받아올림 없는 두 자리 덧셈 */
  G.m_add2_nocarry = function(R, d, opts){
    var x = R.int(1, d === 1 ? 4 : 7);
    var y = R.int(1, Math.min(d === 1 ? 4 : 8, 9 - x));
    var u = R.int(1, 8);
    var v = R.int(1, 9 - u);
    var a = x * 10 + u, b = y * 10 + v;
    var ans = a + b;
    var q = base('m_add2_nocarry', 'add2_nocarry.base');
    q.prompt = a + ' + ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'column', op: '+', a: a, b: b };
    q.reveal = { type: 'column', op: '+', a: a, b: b, reveal: true, mark: 'none' };
    q.verify = { kind: 'add', args: [a, b] };
    addW(q, a + v * 10, 'align_error');
    addW(q, (x + y) * 10, 'place_value_confusion');
    addW(q, ans + 1, 'off_by_1');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + 10, 'place_value_confusion');
    q.explain = {
      rule: '같은 자리끼리 맞추어 더해요',
      steps: ['일의 자리: ' + u + ' + ' + v + ' = ' + (u + v), '십의 자리: ' + x + ' + ' + y + ' = ' + (x + y), '답은 ' + ans + '이에요']
    };
    return finish(q, R, 4);
  };

  /* 11. 받아올림 있는 두 자리 덧셈 */
  G.m_add2_carry = function(R, d, opts){
    var wp = wantPart(opts);
    var x, y, u, v;
    if (wp === 'to_hundred'){
      // The two-digit sum must actually reach the hundreds place.
      x = R.int(1, 8); y = R.int(Math.max(1, 9 - x), 9);
    } else if (wp === 'ones' || d === 1){
      x = R.int(1, d === 1 ? 4 : 7); y = R.int(1, Math.min(d === 1 ? 4 : 8, 8 - x));
    } else {
      x = R.int(1, 8); y = R.int(1, 8);
    }
    u = R.int(1, 9); v = R.int(10 - u, 9);
    var a = x * 10 + u, b = y * 10 + v;
    var onesSum = u + v;
    var carry = onesSum >= 10 ? 1 : 0;
    var ans = a + b;
    var part = (ans >= 100) ? 'to_hundred' : 'ones';
    var q = base('m_add2_carry', 'add2_carry.' + (wp || part));
    q.prompt = a + ' + ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'column', op: '+', a: a, b: b };
    q.reveal = { type: 'column', op: '+', a: a, b: b, reveal: true, mark: 'carry', carries: [{ col: 1, val: carry }] };
    q.verify = { kind: 'add', args: [a, b] };
    addW(q, ans - 10, 'forgot_carry');
    addW(q, ans + 1, 'ten_bond_weak');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + 10, 'ten_bond_weak');
    q.explain = {
      rule: '일의 자리 합이 10 이상이면 십의 자리로 1을 올려요',
      steps: [
        '일의 자리: ' + u + ' + ' + v + ' = ' + onesSum + ' → ' + (onesSum % 10) + '을 쓰고 ' + carry + '을 올려요',
        '십의 자리: ' + x + ' + ' + y + ' + ' + carry + ' = ' + (x + y + carry),
        '답은 ' + ans + '이에요'
      ]
    };
    return finish(q, R, 4);
  };

  /* 12. 받아내림 없는 두 자리 뺄셈 */
  G.m_sub2_noborrow = function(R, d, opts){
    var x = R.int(2, d === 1 ? 5 : 9);
    var y = R.int(1, x - 1);
    var u = R.int(1, 9);
    var v = R.int(1, u);
    var a = x * 10 + u, b = y * 10 + v;
    var ans = a - b;
    var q = base('m_sub2_noborrow', 'sub2_noborrow.base');
    q.prompt = a + ' − ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'column', op: '-', a: a, b: b };
    q.reveal = { type: 'column', op: '-', a: a, b: b, reveal: true, mark: 'none' };
    q.verify = { kind: 'sub', args: [a, b] };
    addW(q, (x - y) * 10, 'place_value_confusion');
    addW(q, a - (v * 10 + y), 'align_error');
    addW(q, ans + 1, 'off_by_1');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + 10, 'place_value_confusion');
    q.explain = {
      rule: '같은 자리끼리 맞추어 빼요',
      steps: ['일의 자리: ' + u + ' − ' + v + ' = ' + (u - v), '십의 자리: ' + x + ' − ' + y + ' = ' + (x - y), '답은 ' + ans + '이에요']
    };
    return finish(q, R, 4);
  };

  /* 13. 받아내림 있는 두 자리 뺄셈 */
  G.m_sub2_borrow = function(R, d, opts){
    var wp = wantPart(opts);
    var x = d === 1 ? R.int(4, 9) : R.int(2, 9);
    var y = R.int(1, x - 1);
    var u = R.int(0, 8);
    var v = R.int(u + 1, 9);
    if (v > 9) v = 9;
    if (d === 1) { x = R.int(5, 9); y = R.int(1, Math.min(3, x - 1)); u = R.int(2, 7); v = R.int(u + 1, 9); }
    var a = x * 10 + u, b = y * 10 + v;
    var ans = a - b;
    var part = (d >= 2 && R.chance(0.4)) ? 'tens' : 'ones';
    var q = base('m_sub2_borrow', 'sub2_borrow.' + (wp || part));
    q.prompt = a + ' − ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'column', op: '-', a: a, b: b };
    if (!wp || wp === 'ones'){
      q.manip.type = 'column'; q.manip.op = '-'; q.manip.a = a; q.manip.b = b;
    }
    q.reveal = { type: 'column', op: '-', a: a, b: b, reveal: true, mark: 'borrow', borrows: [{ from: 1, to: 0 }] };
    q.verify = { kind: 'sub', args: [a, b] };
    addW(q, (x - y) * 10 + (v - u), 'smaller_from_larger');
    addW(q, (x - y) * 10 + ((u + 10) - v), 'borrow_no_decrement');
    if (x - y - 1 >= 0) addW(q, (x - y - 1) * 10 + (v - u), 'forgot_borrow');
    addW(q, ans + 1, 'off_by_1');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + 10, 'borrow_no_decrement');
    q.explain = {
      rule: '일의 자리에서 뺄 수 없으면 십의 자리에서 10을 빌려와요',
      steps: [
        '일의 자리: ' + u + '는 ' + v + '보다 작아요. 10을 빌려와 ' + (u + 10) + ' − ' + v + ' = ' + ((u + 10) - v),
        '십의 자리: ' + x + '에서 1을 빌려줬으니 ' + (x - 1) + ' − ' + y + ' = ' + (x - y - 1),
        '답은 ' + ans + '이에요'
      ]
    };
    return finish(q, R, 4);
  };

  /* 14. 세 수의 덧셈·뺄셈 */
  G.m_three_num = function(R, d, opts){
    var wp = wantPart(opts);
    var limit = d === 1 ? 20 : (d === 2 ? 50 : 100);
    var type = wp === 'add' ? '++' : (wp === 'mixed' ? R.pick(['+-', '-+', '--']) : R.pick(d === 1 ? ['++', '+-'] : ['++', '+-', '-+', '--']));
    var a, b, c, ans, op1, op2, hint = false;
    if (type === '++'){
      a = R.int(2, 8); c = R.int(1, 9);
      if (a + c !== 10 && R.chance(0.6)) c = 10 - a;
      b = R.int(1, Math.max(1, Math.min(9, limit - a - c)));
      op1 = '+'; op2 = '+'; ans = a + b + c; hint = (a + c === 10);
    } else if (type === '+-'){
      a = R.int(3, Math.min(9, limit - 2)); b = R.int(2, Math.min(9, limit - a)); c = R.int(1, a + b);
      op1 = '+'; op2 = '-'; ans = a + b - c;
    } else if (type === '-+'){
      a = R.int(6, Math.min(limit, 20)); b = R.int(1, a - 2); c = R.int(1, Math.min(9, limit - (a - b)));
      op1 = '-'; op2 = '+'; ans = a - b + c;
    } else {
      a = R.int(8, limit); b = R.int(1, a - 2); c = R.int(1, a - b);
      op1 = '-'; op2 = '-'; ans = a - b - c;
    }
    var q = base('m_three_num', 'three_num.' + (type === '++' ? 'add' : 'mixed'));
    q.prompt = a + ' ' + (op1 === '+' ? '+' : '−') + ' ' + b + ' ' + (op2 === '+' ? '+' : '−') + ' ' + c + ' = ?';
    q.answer = ans;
    q.manip = { type: 'cards', a: a, b: b, c: c, ops: [op1, op2], reveal: false };
    q.reveal = { type: 'cards', a: a, b: b, c: c, ops: [op1, op2], reveal: true, hint: hint };
    q.verify = { kind: 'seq', args: [a, b, c, op1, op2] };
    if (type === '++'){
      addW(q, a + b, 'order_error');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      addW(q, a + c, 'order_error');
    } else if (type === '+-'){
      addW(q, a + b + c, 'op_confusion');
      addW(q, a + b, 'order_error');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
    } else if (type === '-+'){
      addW(q, a - (b + c), 'order_error');
      addW(q, a - b - c, 'op_confusion');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
    } else {
      addW(q, a - b + c, 'op_confusion');
      addW(q, a - b, 'order_error');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
    }
    q.explain = {
      rule: '앞에서부터 차례대로 계산해요. 10이 되는 두 수가 보이면 먼저 모아도 좋아요',
      steps: [
        '첫 계산: ' + a + ' ' + (op1 === '+' ? '+' : '−') + ' ' + b + ' = ' + (op1 === '+' ? a + b : a - b),
        '이어서: ' + (op1 === '+' ? a + b : a - b) + ' ' + (op2 === '+' ? '+' : '−') + ' ' + c + ' = ' + ans
      ]
    };
    return finish(q, R, 4);
  };

  /* 15. □ 값 구하기 */
  G.m_missing_box = function(R, d, opts){
    var wp = wantPart(opts);
    var limit = d === 1 ? 20 : (d === 2 ? 50 : 100);
    var type = wp ? (wp === 'add' ? R.pick(['a+b', 'b+a']) : R.pick(['a-b', 'b-a'])) : R.pick(['a+b', 'b+a', 'a-b', 'b-a']);
    var q, box, a, b, c;
    if (type === 'a+b' || type === 'b+a'){
      var known = R.int(2, Math.min(limit - 3, 12));
      box = R.int(1, Math.min(9, limit - known));
      c = known + box;
      a = type === 'a+b' ? known : null;
      b = type === 'b+a' ? known : null;
      q = base('m_missing_box', 'missing_box.add');
      q.prompt = (type === 'a+b') ? (known + ' + □ = ' + c) : ('□ + ' + known + ' = ' + c);
      q.manip = (type === 'a+b')
        ? { type: 'tape', parts: [{ w: known, label: String(known) }, { w: box, label: '?', unknown: true }], topLabel: '전체 ' + c }
        : { type: 'tape', parts: [{ w: box, label: '?', unknown: true }, { w: known, label: String(known) }], topLabel: '전체 ' + c };
      q.answer = box;
      q.verify = { kind: 'missing', args: [type, known, c] };
      addW(q, c + known, 'op_confusion');
      addW(q, box + 1, 'off_by_1');
      addW(q, box - 1, 'off_by_1');
      addW(q, c, 'op_confusion');
      addW(q, known + box + 1, 'off_by_1');
      q.explain = { rule: '전체에서 아는 부분을 덜어 내면 □를 찾아요', steps: ['전체 ' + c + '에서 ' + known + '를 덜어 내요', c + ' − ' + known + ' = ' + box] };
    } else if (type === 'a-b'){
      a = R.int(5, Math.min(limit, 20)); box = R.int(1, a - 1); c = a - box;
      q = base('m_missing_box', 'missing_box.sub');
      q.prompt = a + ' − □ = ' + c;
      q.answer = box;
      q.manip = { type: 'tape', parts: [{ w: c, label: String(c) }, { w: box, label: '?', unknown: true }], topLabel: '전체 ' + a };
      q.verify = { kind: 'missing', args: ['a-b', a, c] };
      addW(q, a + c, 'op_confusion');
      addW(q, box + 1, 'off_by_1');
      addW(q, box - 1, 'off_by_1');
      addW(q, c, 'op_confusion');
      q.explain = { rule: '전체 ' + a + '에서 □를 빼면 ' + c + '이에요. □는 전체에서 ' + c + '를 덜어 내요', steps: [a + ' − ' + c + ' = ' + box] };
    } else {
      b = R.int(2, Math.min(limit - 3, 9));
      box = R.int(b + 1, Math.min(limit, b + 12));
      c = box - b;
      q = base('m_missing_box', 'missing_box.sub');
      q.prompt = '□ − ' + b + ' = ' + c;
      q.answer = box;
      q.manip = { type: 'tape', parts: [{ w: b, label: String(b) }, { w: c, label: String(c) }], topLabel: '전체 □' };
      q.verify = { kind: 'missing', args: ['b-a', b, c] };
      addW(q, c - b, 'wrong_inverse');
      addW(q, box + 1, 'off_by_1');
      addW(q, box - 1, 'off_by_1');
      addW(q, box + b, 'op_confusion');
      addW(q, c, 'op_confusion');
      q.explain = { rule: '□에서 ' + b + '를 빼고 ' + c + '가 남았어요. □는 ' + c + '에 ' + b + '를 다시 더해요', steps: [c + ' + ' + b + ' = ' + box] };
    }
    return finish(q, R, 4);
  };

  /* 16. 곱셈의 뜻 */
  G.m_mul_meaning = function(R, d, opts){
    var wp = wantPart(opts);
    var hi = d === 1 ? 5 : (d === 2 ? 7 : 9);
    var g = R.int(2, hi), p = R.int(2, hi);
    var ans = g * p;
    var isTimes = wp ? wp === 'times' : R.chance(0.35);
    var q = base('m_mul_meaning', 'mul_meaning.' + (isTimes ? 'times' : 'groups'));
    q.prompt = isTimes ? (g + '의 ' + p + '배는 몇일까?') : (p + '개씩 ' + g + '묶음이 있어요. 모두 몇 개일까?');
    q.answer = ans;
    q.manip = { type: 'array', rows: g, cols: p, groups: !isTimes };
    q.verify = { kind: 'mul', args: [g, p] };
    if (g + p !== ans) addW(q, g + p, 'mul_as_add_error');
    addW(q, ans + 1, 'off_by_1');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + p, 'weak_fact');
    addW(q, ans - p, 'weak_fact');
    q.explain = {
      rule: '같은 수가 ' + g + '번 모이면 ' + p + ' × ' + g + '로 써요',
      steps: [p + '개씩 ' + g + '묶음이에요', p + ' × ' + g + ' = ' + ans]
    };
    return finish(q, R, 4);
  };

  /* 17. 구구단 2~9단 */
  G.m_times_table = function(R, d, opts){
    var wp = wantPart(opts);
    var a, b, part;
    if (wp === '01'){ a = R.pick([0, 1]); b = R.int(1, 9); part = '01'; }
    else if (wp){ a = parseInt(wp, 10); b = R.int(1, 9); part = String(a); }
    else if (d === 3 && R.chance(0.1)){ a = R.pick([0, 1]); b = R.int(1, 9); part = '01'; }
    else {
      var tables = d === 1 ? [2, 3, 4, 5] : (d === 2 ? [2, 3, 4, 5, 6, 7] : [2, 3, 4, 5, 6, 7, 8, 9]);
      a = R.pick(tables); b = R.int(1, 9); part = String(a);
    }
    var ans = a * b;
    var q = base('m_times_table', 'mul.' + part);
    q.prompt = a + ' × ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'array', rows: a, cols: a === 0 ? 0 : b, zero: a === 0 || b === 0 };
    q.verify = { kind: 'mul', args: [a, b] };
    if (a >= 2 && b >= 1){ q.fact = a + 'x' + b; }
    addW(q, ans + b, 'adjacent_table');
    addW(q, ans - a, 'adjacent_table');
    addW(q, ans + 1, 'weak_fact');
    addW(q, ans - 1, 'weak_fact');
    addW(q, ans - b, 'adjacent_table');
    addW(q, ans + a, 'adjacent_table');
    q.explain = {
      rule: '모르는 곱은 이웃한 단에서 떠올려요',
      steps: b > 1 && a > 1
        ? [a + ' × ' + (b - 1) + ' = ' + (a * (b - 1)) + '에 ' + a + '를 더하면 ' + ans, a + ' × ' + b + ' = ' + ans]
        : [a === 0 || b === 0 ? '0개씩 묶거나 묶음이 0개이면 모두 0개예요' : '1을 곱하면 처음 수와 같아요', a + ' × ' + b + ' = ' + ans]
    };
    return finish(q, R, 4);
  };

  /* 18. 세 자리 수 덧셈·뺄셈 */
  G.m_addsub_3d = function(R, d, opts){
    var wp = wantPart(opts);
    var isAdd = wp ? wp === 'add' : (wp === 'zero' ? false : R.chance(0.5));
    var q;
    if (isAdd){
      var x = R.int(1, d === 1 ? 4 : 6), y = R.int(1, d === 1 ? 4 : 6);
      var u = R.int(1, 9), v = R.int(1, 9), t1 = R.int(1, 9), t2 = R.int(1, 9);
      if (d === 1){ u = R.int(1, 4); v = R.int(1, 4); t1 = R.int(1, 4); t2 = R.int(1, 4); }
      var a = x * 100 + t1 * 10 + u, b = y * 100 + t2 * 10 + v;
      if (d === 3 && !wp && R.chance(0.45)){ x = R.int(4, 9); y = R.int(10 - x, 9); a = x * 100 + R.int(10, 99); b = y * 100 + R.int(10, 99); }
      if (d === 3 && wp === 'add' && R.chance(0.5)){ x = R.int(4, 9); y = R.int(10 - x, 9); a = x * 100 + R.int(10, 99); b = y * 100 + R.int(10, 99); }
      var ans = a + b;
      q = base('m_addsub_3d', 'addsub_3d.add');
      q.prompt = a + ' + ' + b + ' = ?';
      q.answer = ans;
      q.manip = { type: 'column', op: '+', a: a, b: b };
      q.reveal = { type: 'column', op: '+', a: a, b: b, reveal: true, mark: 'carry', carries: carryMarks(a, b) };
      q.verify = { kind: 'add', args: [a, b] };
      addW(q, ans - 10, 'forgot_carry');
      addW(q, ans - 1, 'off_by_1');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 100, 'forgot_carry');
      addW(q, ans + 10, 'ten_bond_weak');
      q.explain = {
        rule: '백·십·일 자리를 맞추어 일의 자리부터 더해요',
        steps: ['일의 자리부터 같은 자리끼리 더하고, 10을 넘으면 윗자리로 올려요', '답은 ' + ans + '이에요']
      };
      return finish(q, R, 4);
    }
    /* 뺄셈 */
    var zeroCase = (wp === 'zero') || (!wp && d === 3 && R.chance(0.35));
    var A, B, u3, v3, t3, t4, x3, y3;
    if (zeroCase){
      x3 = R.int(3, 9); y3 = R.int(1, x3 - 1);
      u3 = R.int(0, 8); v3 = R.int(u3 + 1, 9);
      t3 = 0; t4 = R.int(1, 9);
      A = x3 * 100 + u3; B = y3 * 100 + t4 * 10 + v3;
      if (B >= A){ B = y3 * 100 + t4 * 10 + 9; v3 = 9; }
    } else if (d === 1){
      x3 = R.int(4, 9); y3 = R.int(1, x3 - 1);
      t3 = R.int(1, 5); t4 = R.int(1, t3);
      u3 = R.int(1, 5); v3 = R.int(1, u3);
      A = x3 * 100 + t3 * 10 + u3; B = y3 * 100 + t4 * 10 + v3;
    } else {
      A = R.int(120, 999); B = R.int(100, A - 20);
      if (B < 100) B = 100;
      u3 = A % 10; v3 = B % 10; t3 = Math.floor(A / 10) % 10; t4 = Math.floor(B / 10) % 10;
      x3 = Math.floor(A / 100); y3 = Math.floor(B / 100);
    }
    var ans3 = A - B;
    q = base('m_addsub_3d', zeroCase ? 'addsub_3d.zero' : 'addsub_3d.sub');
    q.prompt = A + ' − ' + B + ' = ?';
    q.answer = ans3;
    q.manip = { type: 'column', op: '-', a: A, b: B };
    q.reveal = { type: 'column', op: '-', a: A, b: B, reveal: true, mark: (A % 10) < (B % 10) ? 'borrow' : 'none', borrows: borrowMarks(A, B) };
    q.verify = { kind: 'sub', args: [A, B] };
    addW(q, smallerFromLarger3(A, B), 'smaller_from_larger');
    if (zeroCase) addW(q, borrowAcrossZero(A, B), 'borrow_across_zero');
    if (A % 10 < B % 10){
      var bv = borrowNoDecrement3(A, B);
      addW(q, bv, 'borrow_no_decrement');
    }
    addW(q, ans3 - 10, 'forgot_borrow');
    addW(q, ans3 + 1, 'off_by_1');
    addW(q, ans3 - 1, 'off_by_1');
    addW(q, ans3 + 10, 'borrow_no_decrement');
    q.explain = {
      rule: '같은 자리끼리 빼고, 뺄 수 없으면 윗자리에서 10을 빌려와요. 0을 건너 빌릴 때는 한 자리씩 차례로!',
      steps: zeroCase
        ? ['일의 자리에서 뺄 수 없어 십의 자리(0)가 백의 자리에서 10을 빌려옵니다', '십의 자리에서 1을 빌려주고 9가 된 뒤 백의 자리에서도 1을 줄여요', '답은 ' + ans3 + '이에요']
        : ['일의 자리부터 같은 자리끼리 빼요', '답은 ' + ans3 + '이에요']
    };
    return finish(q, R, 4);
  };

  function carryMarks(a, b){
    var marks = [];
    var u = (a % 10) + (b % 10);
    var carry = u >= 10 ? 1 : 0;
    if (carry) marks.push({ col: 1, val: 1 });
    var t = (Math.floor(a / 10) % 10) + (Math.floor(b / 10) % 10) + carry;
    if (t >= 10) marks.push({ col: 2, val: 1 });
    return marks;
  }
  function borrowMarks(a, b){
    var marks = [];
    var ua = a % 10, ub = b % 10;
    if (ua < ub) marks.push({ from: 1, to: 0 });
    var ta = Math.floor(a / 10) % 10, tb = Math.floor(b / 10) % 10;
    if (ta - (ua < ub ? 1 : 0) < tb) marks.push({ from: 2, to: 1 });
    return marks;
  }
  function smallerFromLarger3(a, b){
    var r = 0, m = 1;
    for (var i = 0; i < 3; i++){
      var da = Math.floor(a / m) % 10, db = Math.floor(b / m) % 10;
      r += Math.abs(da - db) * m;
      m *= 10;
    }
    return r;
  }
  function borrowNoDecrement3(a, b){
    /* 빌려 왔는데 윗자리를 줄이지 않음: 십 자리 빌림이면 +10, 백 자리 빌림이면 +100 */
    var ans = a - b;
    var ta = Math.floor(a / 10) % 10, tb = Math.floor(b / 10) % 10;
    var tNeed = (ta - tb - ((a % 10 < b % 10) ? 1 : 0)) < 0;
    return tNeed ? ans + 100 : ans + 10;
  }
  function borrowAcrossZero(a, b){
    var ua = a % 10, ub = b % 10;
    var ta = Math.floor(a / 10) % 10, tb = Math.floor(b / 10) % 10;
    var ha = Math.floor(a / 100) % 10, hb = Math.floor(b / 100) % 10;
    var u = (ua + 10) - ub;
    var t = (ta === 0) ? ((10 - tb) % 10) : ((ta - 1) - tb);
    if (t < 0) t += 10;
    var h = ha - hb; /* 백의 자리에서 빌려준 것을 잊음 */
    if (h < 0) h = 0;
    return h * 100 + t * 10 + u;
  }

  /* 19. (두 자리)×(한 자리) */
  G.m_mul_2d1d = function(R, d, opts){
    var wp = wantPart(opts);
    var x, u, b;
    b = R.int(d === 1 ? 2 : 3, d === 1 ? 3 : (d === 2 ? 7 : 9));
    x = R.int(1, d === 1 ? Math.floor(9 / b) : (d === 2 ? 6 : 9));
    if (wp === 'carry'){
      u = R.int(Math.ceil(10 / b), 9);
    } else if (wp === 'partial' || d === 1){
      u = R.int(1, Math.floor(9 / b));
    } else {
      u = R.int(1, 9);
    }
    var a = x * 10 + u;
    var ans = a * b;
    var q = base('m_mul_2d1d', 'mul_2d1d.' + (wp || (u * b >= 10 ? 'carry' : 'partial')));
    q.prompt = a + ' × ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'partial', mode: 'mul21', a: a, b: b, reveal: false };
    q.reveal = { type: 'partial', mode: 'mul21', a: a, b: b, reveal: true };
    q.verify = { kind: 'mul', args: [a, b] };
    if (u * b >= 10) addW(q, (u * b % 10) + x * b * 10, 'forgot_carry');
    addW(q, u * b + x * b, 'align_error');
    addW(q, ans + b, 'weak_fact');
    addW(q, ans - b, 'weak_fact');
    addW(q, ans + 1, 'off_by_1');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans - 10, 'forgot_carry');
    q.explain = {
      rule: '일의 자리 곱과 십의 자리 곱을 나누어 더해요',
      steps: [
        '일의 자리: ' + u + ' × ' + b + ' = ' + (u * b),
        '십의 자리: ' + (x * 10) + ' × ' + b + ' = ' + (x * b * 10),
        (u * b) + ' + ' + (x * b * 10) + ' = ' + ans
      ]
    };
    return finish(q, R, 4);
  };

  /* 20. 나눗셈의 뜻 */
  G.m_div_meaning = function(R, d, opts){
    var wp = wantPart(opts);
    var hiG = d === 1 ? 4 : 6;
    var hiQ = d === 1 ? 5 : 9;
    var g = R.int(2, hiG), q0 = R.int(2, hiQ);
    var p = g * q0;
    if (d === 1 && p > 20){ g = R.int(2, 4); q0 = R.int(2, 4); p = g * q0; }
    var isShare = wp ? wp === 'share' : R.chance(0.5);
    var q = base('m_div_meaning', 'div_meaning.' + (isShare ? 'share' : 'group'));
    var ans;
    if (isShare){
      ans = q0;
      q.prompt = p + '개를 ' + g + '명이 똑같이 나누면 한 명에 몇 개일까?';
      q.manip = { type: 'groups', total: p, per: q0, boxes: g, extra: 0 };
      q.verify = { kind: 'div', args: [p, g] };
      addW(q, g, 'div_type_confusion');       /* p ÷ q0 = g (포함제로 착각) */
      addW(q, p * g, 'op_confusion');
      addW(q, q0 + 1, 'weak_fact');
      addW(q, q0 - 1, 'weak_fact');
      q.explain = { rule: '똑같이 나누면 한 몫의 크기를 구해요', steps: [p + ' ÷ ' + g + ' = ' + q0, '한 명에 ' + q0 + '개씩이에요'] };
    } else {
      ans = g;
      q.prompt = p + '개를 ' + q0 + '개씩 묶으면 몇 묶음일까?';
      q.manip = { type: 'groups', total: p, per: q0, boxes: g, extra: 0 };
      q.verify = { kind: 'div', args: [p, q0] };
      addW(q, q0, 'div_type_confusion');      /* p ÷ g = q0 */
      addW(q, p * q0, 'op_confusion');
      addW(q, g + 1, 'weak_fact');
      addW(q, g - 1, 'weak_fact');
      q.explain = { rule: '몇 개씩 묶이는지 세면 묶음 수를 구해요', steps: [p + ' ÷ ' + q0 + ' = ' + g, q0 + '개씩 ' + g + '묶음이에요'] };
    }
    q.answer = ans;
    return finish(q, R, 4);
  };

  /* 21. 한 자리 수로 나누기 · 몫과 나머지 */
  G.m_div_1d_rem = function(R, d, opts){
    var wp = wantPart(opts);
    var b, q0, r, a;
    if (d === 1){ b = R.int(2, 5); q0 = R.int(2, 5); r = R.int(1, b - 1); }
    else if (d === 2){ b = R.int(2, 9); q0 = R.int(2, 9); r = R.int(1, b - 1); a = b * q0 + r; if (a > 89){ q0 = Math.max(2, Math.floor(89 / b)); a = b * q0 + r; } }
    else { b = R.int(3, 9); q0 = R.int(3, 9); r = R.int(1, b - 1); a = b * q0 + r; if (a > 89){ q0 = Math.max(2, Math.floor(89 / b)); a = b * q0 + r; } }
    a = b * q0 + r;
    var ans = q0 + ' … ' + r;
    var q = base('m_div_1d_rem', 'div_1d_rem.' + (wp || (R.chance(0.5) ? 'remainder' : 'quotient')));
    q.prompt = a + ' ÷ ' + b + ' = ? … ?  (몫 … 나머지)';
    q.answer = ans;
    q.manip = { type: 'groups', total: a, per: b, boxes: q0, extra: r };
    q.verify = { kind: 'divrem', args: [a, b] };
    addW(q, q0 + ' … 0', 'forgot_remainder');
    if (q0 - 1 >= 1) addW(q, (q0 - 1) + ' … ' + (r + b), 'remainder_too_big');
    addW(q, (q0 + 1) + ' … ' + r, 'weak_fact');
    addW(q, q0 + ' … ' + (r + 1 > b - 1 ? 1 : r + 1), 'weak_fact');
    addW(q, (q0 - 1 >= 1 ? q0 - 1 : q0 + 2) + ' … ' + r, 'weak_fact');
    addW(q, q0 + ' … ' + b, 'remainder_too_big');
    q.explain = {
      rule: '나머지는 언제나 나누는 수(' + b + ')보다 작아야 해요',
      steps: [a + ' 안에 ' + b + iga(b) + ' ' + q0 + '번 들어가고 ' + r + iga(r) + ' 남아요', a + ' = ' + b + ' × ' + q0 + ' + ' + r, '몫은 ' + q0 + ', 나머지는 ' + r + eieyo(r)]
    };
    return finish(q, R, 4);
  };

  /* 22. (두 자리)×(두 자리) */
  G.m_mul_2d2d = function(R, d, opts){
    var wp = wantPart(opts);
    var a, b;
    if (d === 1){ a = R.int(11, 29); b = R.int(11, 15); }
    else if (d === 2){ a = R.int(12, 49); b = R.int(11, 29); }
    else { a = R.int(12, 99); b = R.int(11, 99); }
    var x = Math.floor(a / 10), u = a % 10;
    var y = Math.floor(b / 10), v = b % 10;
    var ans = a * b;
    var p1 = a * v, p2 = a * y * 10;
    var q = base('m_mul_2d2d', 'mul_2d2d.' + (wp || (R.chance(0.5) ? 'partial_ones' : 'partial_tens')));
    q.prompt = a + ' × ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'partial', mode: 'mul22', a: a, b: b, reveal: false };
    q.reveal = { type: 'partial', mode: 'mul22', a: a, b: b, reveal: true };
    q.verify = { kind: 'mul', args: [a, b] };
    addW(q, p1, 'partial_missing');
    addW(q, p2, 'partial_missing');
    addW(q, p1 + a * y, 'align_error');
    addW(q, ans - 10, 'forgot_carry');
    addW(q, ans - 1, 'off_by_1');
    addW(q, ans + 10, 'weak_fact');
    addW(q, ans + 1, 'off_by_1');
    q.explain = {
      rule: '두 부분곱을 자리를 맞추어 더해요',
      steps: [
        a + ' × ' + v + ' = ' + p1,
        a + ' × ' + (y * 10) + ' = ' + p2 + '  (십의 자리 곱은 자리가 한 칸 왼쪽!)',
        p1 + ' + ' + p2 + ' = ' + ans
      ]
    };
    return finish(q, R, 4);
  };

  /* 23. 두 자리 수로 나누기 */
  G.m_div_2d = function(R, d, opts){
    var b, q0, r = 0, a;
    if (d === 1){ b = R.int(11, 19); q0 = R.int(2, 5); r = 0; a = b * q0; if (a > 99){ b = R.int(11, 16); q0 = R.int(2, 5); a = b * q0; if (a > 99){ b = 11; q0 = R.int(2, 9); a = b * q0; } } }
    else if (d === 2){ b = R.int(11, 29); q0 = R.int(2, 4); a = b * q0; if (a > 99){ b = R.int(11, 24); q0 = 2; a = b * 2; } }
    else {
      b = R.int(11, 29); q0 = R.int(2, Math.min(4, Math.floor(99 / b)));
      var maxR = Math.min(b - 1, 99 - b * q0);
      r = maxR >= 1 && R.chance(0.6) ? R.int(1, maxR) : 0;
      a = b * q0 + r;
    }
    var q;
    if (r === 0){
      var ans = q0;
      q = base('m_div_2d', 'div_2d.quotient');
      q.prompt = a + ' ÷ ' + b + ' = ?';
      q.answer = ans;
      q.manip = { type: 'groups', total: a, per: b, boxes: q0, extra: 0 };
      q.verify = { kind: 'div', args: [a, b] };
      addW(q, q0 + 1, 'weak_fact');
      addW(q, q0 - 1, 'weak_fact');
      addW(q, a - b, 'op_confusion');
      addW(q, q0 + 2, 'weak_fact');
      q.explain = { rule: '나누는 수에 몇을 곱하면 ' + a + '에 가까워지는지 어림해 봐요', steps: [b + ' × ' + q0 + ' = ' + a, '그래서 ' + a + ' ÷ ' + b + ' = ' + q0] };
    } else {
      var ansS = q0 + ' … ' + r;
      q = base('m_div_2d', 'div_2d.quotient');
      q.prompt = a + ' ÷ ' + b + ' = ? … ?  (몫 … 나머지)';
      q.answer = ansS;
      q.manip = { type: 'groups', total: a, per: b, boxes: q0, extra: r };
      q.verify = { kind: 'divrem', args: [a, b] };
      addW(q, q0 + ' … 0', 'forgot_remainder');
      addW(q, (q0 + 1) + ' … ' + r, 'weak_fact');
      if (q0 - 1 >= 1) addW(q, (q0 - 1) + ' … ' + (r + b), 'remainder_too_big');
      addW(q, (q0 - 1 >= 1 ? q0 - 1 : q0 + 2) + ' … ' + r, 'weak_fact');
      q.explain = { rule: '나머지는 나누는 수(' + b + ')보다 작아야 해요', steps: [b + ' × ' + q0 + ' = ' + (b * q0), a + ' − ' + (b * q0) + ' = ' + r, '몫은 ' + q0 + ', 나머지는 ' + r + '이에요'] };
    }
    return finish(q, R, 4);
  };

  /* 24. 어림셈 */
  G.m_estimate = function(R, d, opts){
    var wp = wantPart(opts);
    var unit = (wp === 'round100') ? 100 : (wp === 'round10' ? 10 : (d === 3 ? 100 : 10));
    var a, b, op = '+';
    if (unit === 10){ a = 10 * R.int(2, 7) + R.int(1, 9); b = 10 * R.int(2, 7) + R.int(1, 9); if (d >= 2 && R.chance(0.4)) op = '-'; }
    else { a = 100 * R.int(2, 7) + R.int(1, 99); b = 100 * R.int(2, 7) + R.int(1, 99); if (R.chance(0.35)) op = '-'; }
    var A = Math.round(a / unit) * unit;
    var B = Math.round(b / unit) * unit;
    var ans = op === '+' ? A + B : A - B;
    if (ans < 0){ op = '+'; ans = A + B; }
    var q = base('m_estimate', 'estimate.' + (unit === 100 ? 'round100' : 'round10'));
    q.prompt = '각 수를 가까운 ' + (unit === 100 ? '백' : '십') + '으로 어림한 뒤 계산하면? ' + a + (op === '+' ? ' + ' : ' − ') + b;
    q.answer = ans;
    q.manip = { type: 'roundline', a: a, b: b, unit: unit };
    q.verify = { kind: 'estimate', args: [a, b, op, unit] };
    var exact = op === '+' ? a + b : a - b;
    addW(q, exact, 'rounding_error');
    addW(q, ans + unit, 'rounding_error');
    addW(q, ans - unit, 'rounding_error');
    addW(q, ans + unit * 2, 'rounding_error');
    addW(q, op === '+' ? (A - unit) + B : (A + unit) - B, 'rounding_error');
    addW(q, op === '+' ? A + (B + unit) : A - (B + unit), 'rounding_error');
    q.explain = {
      rule: '가까운 ' + (unit === 100 ? '백' : '십') + '으로 반올림한 뒤 계산해요',
      steps: [a + ' ≈ ' + A + ', ' + b + ' ≈ ' + B, A + (op === '+' ? ' + ' : ' − ') + B + ' = ' + ans, '그래서 약 ' + ans + '이에요']
    };
    return finish(q, R, 4);
  };

  /* 25. 두 단계 문장제 */
  G.m_word2step = function(R, d, opts){
    var tpl = R.int(1, 6);
    var q = base('m_word2step', 'word2step.two_step');
    var ans, steps, wrongs = [], a, b, c, g, p, k;
    if (tpl === 1){
      g = R.int(2, 5); p = R.int(2, 6); k = R.int(1, g * p - 1);
      ans = g * p - k;
      q.prompt = '사과가 ' + g + '봉지 있어요. 한 봉지에 ' + p + '개씩 들어 있어요. 그중 ' + k + '개를 먹으면 사과는 모두 몇 개 남을까?';
      q.verify = { kind: 'expr', args: [['mul', g, p], ['sub', null, k]] };
      q.manip = { type: 'tape', parts: [{ w: ans, label: '남은 사과 ?' , unknown: true }, { w: k, label: '먹은 ' + k }], topLabel: g + '봉지 × ' + p + '개' };
      addW(q, g * p + k, 'op_confusion');
      addW(q, g + p - k, 'mul_as_add_error');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      steps = [g + '봉지에 ' + p + '개씩이면 ' + g + ' × ' + p + ' = ' + (g * p) + '개', '먹은 ' + k + '개를 빼요: ' + (g * p) + ' − ' + k + ' = ' + ans];
    } else if (tpl === 2){
      a = R.int(12, 30); b = R.int(2, a - 2); c = R.int(1, 9);
      ans = a - b + c;
      q.prompt = '버스에 ' + a + '명이 타고 있었어요. 첫 정류장에서 ' + b + '명이 내리고 ' + c + '명이 탔어요. 지금 버스에 있는 사람은 모두 몇 명일까?';
      q.verify = { kind: 'expr', args: [['sub', a, b], ['add', null, c]] };
      q.manip = { type: 'tape', parts: [{ w: ans, label: '지금 ?', unknown: true }, { w: b, label: '내린 ' + b }, { w: c, label: '탄 ' + c }], topLabel: '처음 ' + a + '명' };
      addW(q, a - (b + c), 'order_error');
      addW(q, a - b - c, 'op_confusion');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      steps = ['내리고 난 뒤: ' + a + ' − ' + b + ' = ' + (a - b) + '명', '다시 탄 사람을 더해요: ' + (a - b) + ' + ' + c + ' = ' + ans + '명'];
    } else if (tpl === 3){
      a = R.int(8, 20); b = R.int(2, 12); c = R.int(1, a + b - 1);
      ans = a + b - c;
      q.prompt = '색종이가 ' + a + '장 있었어요. 친구가 ' + b + '장을 더 주었어요. 그중 ' + c + '장을 썼어요. 남은 색종이는 몇 장일까?';
      q.verify = { kind: 'expr', args: [['add', a, b], ['sub', null, c]] };
      q.manip = { type: 'tape', parts: [{ w: ans, label: '남은 ?', unknown: true }, { w: c, label: '쓴 ' + c }], topLabel: a + ' + ' + b + '장' };
      addW(q, a + b + c, 'op_confusion');
      addW(q, a - b - c >= 0 ? a - b - c : a + b, 'order_error');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      steps = ['친구가 준 만큼 더해요: ' + a + ' + ' + b + ' = ' + (a + b) + '장', '쓴 만큼 빼요: ' + (a + b) + ' − ' + c + ' = ' + ans + '장'];
    } else if (tpl === 4){
      g = R.int(2, 5); p = R.int(2, 6); k = R.int(1, 12);
      ans = g * p + k;
      q.prompt = '초콜릿이 ' + g + '상자 있어요. 한 상자에 ' + p + '개씩 들어 있어요. 상자 밖에 ' + k + '개가 더 있으면 초콜릿은 모두 몇 개일까?';
      q.verify = { kind: 'expr', args: [['mul', g, p], ['add', null, k]] };
      q.manip = { type: 'tape', parts: [{ w: g * p, label: g + '상자' }, { w: k, label: '밖 ' + k }], topLabel: '모두 ?' };
      addW(q, g * p - k >= 0 ? g * p - k : g * p, 'op_confusion');
      addW(q, g + p + k, 'mul_as_add_error');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      steps = ['상자 안: ' + g + ' × ' + p + ' = ' + (g * p) + '개', '밖의 ' + k + '개를 더해요: ' + (g * p) + ' + ' + k + ' = ' + ans];
    } else if (tpl === 5){
      b = R.int(2, 6); g = R.int(2, 6); a = b * g; c = R.int(1, 9);
      ans = g + c;
      q.prompt = '구슬 ' + a + '개를 ' + b + '명이 똑같이 나누었어요. 한 명이 ' + c + '개를 더 받으면 한 명이 가진 구슬은 모두 몇 개일까?';
      q.verify = { kind: 'expr', args: [['div', a, b], ['add', null, c]] };
      q.manip = { type: 'tape', parts: [{ w: g, label: '나눈 ' + g }, { w: c, label: '더 받은 ' + c }], topLabel: '한 명이 가진 ?' };
      addW(q, g - c >= 0 ? g - c : g + c + 1, 'op_confusion');
      addW(q, a + c, 'div_type_confusion');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      steps = ['똑같이 나누면: ' + a + ' ÷ ' + b + ' = ' + g + '개', '더 받은 ' + c + '개를 더해요: ' + g + ' + ' + c + ' = ' + ans];
    } else {
      b = R.int(2, 5); g = R.int(2, 6); a = b * g + R.int(3, 20);
      ans = a - b * g;
      q.prompt = '지우에게 ' + a + '원이 있었어요. ' + b + '원짜리 공책을 ' + g + '권 샀어요. 남은 돈은 몇 원일까?';
      q.verify = { kind: 'expr', args: [['mul', b, g], ['sub', a, null]] };
      q.manip = { type: 'tape', parts: [{ w: ans, label: '남은 돈 ?', unknown: true }, { w: b * g, label: '공책 ' + g + '권' }], topLabel: '처음 ' + a + '원' };
      addW(q, a - b - g >= 0 ? a - b - g : ans + 1, 'op_confusion');
      addW(q, ans + 1, 'off_by_1');
      addW(q, ans - 1, 'off_by_1');
      addW(q, a + b * g, 'op_confusion');
      steps = ['공책 값: ' + b + ' × ' + g + ' = ' + (b * g) + '원', '남은 돈: ' + a + ' − ' + (b * g) + ' = ' + ans + '원'];
    }
    q.answer = ans;
    for (var i = 0; i < wrongs.length; i++) addW(q, wrongs[i][0], wrongs[i][1]);
    q.explain = { rule: '먼저 구한 수를 이용해 한 번 더 계산해요', steps: steps };
    return finish(q, R, 4);
  };

  /* 26. 분수 맛보기 */
  G.m_frac_intro = function(R, d, opts){
    var wp = wantPart(opts);
    var variant = wp === 'parts' ? R.pick(['name','part']) : (wp || R.pick(d === 1 ? ['name', 'part'] : ['name', 'part', 'compare', 'compare']));
    var q, n, k, a, b;
    if (variant === 'name'){
      n = R.int(2, d === 1 ? 4 : (d === 2 ? 6 : 8));
      q = base('m_frac_intro', 'frac_intro.parts');
      q.prompt = '전체를 똑같이 ' + n + '조각으로 나눈 것 중 1조각은 전체의 얼마일까?';
      q.answer = '1/' + n;
      q.manip = { type: 'fraction', mode: 'name', denom: n, num: 1 };
      q.verify = { kind: 'fracname', args: [n] };
      addW(q, n + '/1', 'denom_num_swap');
      addW(q, '1/' + (n + 1), 'off_by_1');
      addW(q, n <= 2 ? '1/' + (n + 3) : '1/' + (n - 1), 'off_by_1');
      addW(q, '2/' + n, 'off_by_1');
      q.explain = { rule: '똑같이 ' + n + '조각으로 나눈 것 중 1조각은 1/' + n + '이에요', steps: ['분모는 전체 조각 수(' + n + '), 분자는 색칠한 조각 수(1)예요', '그래서 1/' + n + '이에요'] };
    } else if (variant === 'part'){
      n = R.int(2, d === 1 ? 4 : (d === 2 ? 6 : 8));
      k = R.int(1, n - 1);
      q = base('m_frac_intro', 'frac_intro.parts');
      q.prompt = '전체를 똑같이 ' + n + '칸으로 나누고 ' + k + '칸을 색칠했어요. 색칠한 부분은 전체의 얼마일까?';
      q.answer = k + '/' + n;
      q.manip = { type: 'fraction', mode: 'part', denom: n, num: k };
      q.verify = { kind: 'fracpart', args: [n, k] };
      addW(q, n + '/' + k, 'denom_num_swap');
      addW(q, k + '/' + (n - k), 'off_by_1');
      addW(q, (k + 1 <= n ? k + 1 : k - 1) + '/' + n, 'off_by_1');
      addW(q, k + '/' + (n + 1), 'off_by_1');
      q.explain = { rule: '분모는 전체 칸 수, 분자는 색칠한 칸 수예요', steps: ['전체 ' + n + '칸 중 ' + k + '칸을 색칠했어요', '그래서 ' + k + '/' + n + '이에요'] };
    } else {
      /* 단위분수 크기 비교 — 분모가 클수록 조각이 작아요 */
      a = R.int(2, d === 1 ? 4 : 7);
      b = a + R.int(1, 3);
      var bigger = '1/' + a;
      q = base('m_frac_intro', 'frac_intro.compare');
      q.prompt = '1/' + a + '와 1/' + b + ' 중 더 큰 수는?';
      q.answer = bigger;
      q.manip = { type: 'fraction', mode: 'compare', a: a, b: b };
      q.verify = { kind: 'fraccmp', args: [a, b] };
      addW(q, '1/' + b, 'denom_num_swap');
      addW(q, '같아요', 'denom_num_swap');
      q.explain = { rule: '분모가 클수록 똑같이 나눈 조각이 작아져요', steps: ['똑같은 전체를 ' + a + '조각과 ' + b + '조각으로 나누면 ' + a + '조각 쪽이 더 커요', '그래서 ' + bigger + '가 더 커요'] };
      return finish(q, R, 3);
    }
    return finish(q, R, 4);
  };

  /* v18 daily-life math, independently checked. Stable new unit IDs. */
  function clockFace(m){
    var w=180,h=150,cx=90,cy=75,r=60;
    var z=svgOpen(w,h,'아날로그 시계')+paper(w,h)+'<circle cx="90" cy="75" r="60" fill="#fffdf7" stroke="#6c5543" stroke-width="3"/>';
    for(var i=1;i<=12;i++){var ang=i*Math.PI/6;z+=txt(cx+48*Math.sin(ang),cy-48*Math.cos(ang)+4,i,12,C.ink,'middle',700);}
    var ha=(m.hour+m.minute/60)*Math.PI/6,ma=m.minute*Math.PI/30;
    z+='<line x1="90" y1="75" x2="'+(cx+30*Math.sin(ha)).toFixed(2)+'" y2="'+(cy-30*Math.cos(ha)).toFixed(2)+'" stroke="#694e3c" stroke-width="6" stroke-linecap="round"/>';
    z+='<line x1="90" y1="75" x2="'+(cx+43*Math.sin(ma)).toFixed(2)+'" y2="'+(cy-43*Math.cos(ma)).toFixed(2)+'" stroke="#288b95" stroke-width="4" stroke-linecap="round"/><circle cx="90" cy="75" r="4" fill="#694e3c"/>';
    return z+'</svg>';
  }
  function rulerFace(m){
    var w=320,h=110,z=svgOpen(w,h,'눈금 자와 막대')+paper(w,h),start=35,step=22;
    z+='<rect x="30" y="55" width="270" height="32" rx="4" fill="#ffe2a0" stroke="#795744"/>';
    for(var i=0;i<=12;i++){var x=start+step*i;z+='<line x1="'+x+'" y1="55" x2="'+x+'" y2="70" stroke="#795744" stroke-width="1.5"/>'+txt(x,82,i,10,C.ink);}
    z+='<rect x="'+(start+m.start*step)+'" y="30" width="'+((m.end-m.start)*step)+'" height="12" rx="3" fill="#4fa69c"/>';
    return z+'</svg>';
  }
  function moneyFace(m){
    var w=310,h=125,z=svgOpen(w,h,'동전의 종류와 개수')+paper(w,h),cx=18;
    for(var i=0;i<m.coins.length;i++){
      var v=m.coins[i][0],n=m.coins[i][1];
      for(var k=0;k<n;k++){var x=cx+((k%4)*36),y=35+Math.floor(k/4)*40;
        z+='<circle cx="'+(x+19)+'" cy="'+y+'" r="16" fill="'+(v===500?'#d9d9dc':v===100?'#ded9c8':'#e4b57b')+'" stroke="#795744"/>'+txt(x+19,y+4,v,10,C.ink);}
      cx+=n*36+8;
    }return z+'</svg>';
  }
  function graphFace(m){
    var w=310,h=155,z=svgOpen(w,h,'그림그래프 한 칸은 하나')+paper(w,h),names=['사과','배','귤'];
    for(var i=0;i<3;i++){var y=29+i*43;z+=txt(40,y+4,names[i],13,C.ink);for(var k=0;k<m.nums[i];k++)z+='<rect x="'+(75+k*23)+'" y="'+(y-11)+'" width="19" height="20" rx="4" fill="'+['#e77b69','#edc46b','#6fae99'][i]+'" stroke="#795744" stroke-width="1"/>';}
    return z+'</svg>';
  }
  function fmtClock(h,m){return h+'시'+(m?' '+m+'분':'');}
  function readClock(R,d,half){
    var h=R.int(1,12),m=half?30:0,id=half?'m_clock_half':'m_clock_hour',q=base(id,(half?'clock_half':'clock_hour')+'.read');
    q.prompt='시계가 가리키는 시각은?';q.answer=fmtClock(h,m);q.manip={type:'clock',hour:h,minute:m};q.verify={kind:'clockread',args:[h,m]};
    addW(q,fmtClock(h===12?1:h+1,m),'off_by_1');addW(q,fmtClock(h===1?12:h-1,m),'off_by_1');addW(q,fmtClock(h,half?0:30),'weak_fact');
    q.explain={rule:'짧은 바늘은 시, 긴 바늘은 분을 나타내요.',steps:[m===30?'긴 바늘이 6에 있으면 30분이에요.':'긴 바늘이 12에 있으면 정각이에요.',fmtClock(h,m)+'이에요.']};return finish(q,R,4);
  }
  G.m_clock_hour=function(R,d){return readClock(R,d,false);};
  G.m_clock_half=function(R,d){return readClock(R,d,true);};
  G.m_clock_elapsed=function(R,d){
    var h=R.int(1,10),min=R.pick([0,30]),delta=R.pick(d===1?[30,60]:d===2?[15,30,45,60]:[15,30,45,60,75,90]);
    var a=h*60+min,b=a+delta,q=base('m_clock_elapsed','clock_elapsed.minutes');
    function f(t){return fmtClock(Math.floor(t/60)%12||12,t%60);}
    q.prompt='같은 오전 또는 같은 오후에 '+f(a)+'에 시작하고 '+f(b)+'에 끝났어요. 몇 분 걸렸을까?';
    // Avoid confusing AM/PM crossing: generator starts before 11 and duration <=90.
    if (b>=720) q.prompt=f(a)+'에 시작하고 '+f(b)+'에 끝났어요. 몇 분 걸렸을까?';
    q.answer=delta;q.verify={kind:'elapsed',args:[a%720,b%720]};
    addW(q,Math.max(0,delta-15),'off_by_1');addW(q,delta+15,'off_by_1');addW(q,delta+30,'weak_fact');
    q.explain={rule:'시작 시각부터 끝 시각까지 지나간 시간을 세어요.',steps:[f(a)+' → '+f(b),delta+'분 걸렸어요.']};return finish(q,R,4);
  };
  G.m_length_ruler=function(R,d){
    var a=d===1?0:R.int(0,4),len=R.int(2,d===1?7:8),b=a+len,q=base('m_length_ruler','length_ruler.cm');
    q.prompt='막대의 길이는 몇 cm일까?';q.answer=len;q.manip={type:'ruler',start:a,end:b};q.verify={kind:'length',args:[a,b]};
    addW(q,b,'place_value_confusion');addW(q,len+1,'off_by_1');addW(q,len-1,'off_by_1');addW(q,len+2,'off_by_1');
    q.explain={rule:'끝 눈금에서 시작 눈금을 빼면 길이를 알 수 있어요.',steps:[b+' − '+a+' = '+len,len+'cm예요.']};return finish(q,R,4);
  };
  G.m_length_add=function(R,d){
    var a=R.int(2,d===1?15:35),b=R.int(2,d===1?12:25),q=base('m_length_add','length_add.sum');
    q.prompt=a+'cm 리본과 '+b+'cm 리본을 겹치지 않고 이어 붙였어요. 모두 몇 cm일까?';q.answer=a+b;q.verify={kind:'add',args:[a,b]};
    addW(q,Math.abs(a-b),'op_confusion');addW(q,a+b+1,'off_by_1');addW(q,a+b-1,'off_by_1');
    q.explain={rule:'같은 단위의 길이는 더할 수 있어요.',steps:[a+' + '+b+' = '+(a+b),(a+b)+'cm예요.']};return finish(q,R,4);
  };
  G.m_money=function(R,d){
    var v=R.pick([10,50,100,500]),n=R.int(1,d===1?3:4),coins=[[v,n]],q=base('m_money','money.coins');
    if(d>=2){var v2=R.pick([10,50,100,500].filter(function(x){return x!==v;}));coins.push([v2,R.int(1,2)]);}
    var total=0;for(var i=0;i<coins.length;i++)total+=coins[i][0]*coins[i][1];
    q.prompt=coins.map(function(x){return x[0]+'원짜리 '+x[1]+'개';}).join('와 ')+'는 모두 몇 원일까?';q.answer=total;q.manip={type:'coins',coins:coins};q.verify={kind:'money',args:coins};
    addW(q,total+10,'place_value_confusion');addW(q,Math.max(0,total-10),'place_value_confusion');addW(q,total+50,'weak_fact');
    q.explain={rule:'같은 종류의 동전 값을 먼저 세고 모두 더해요.',steps:[coins.map(function(x){return x[0]+'원 × '+x[1];}).join(' + '),total+'원이에요.']};return finish(q,R,4);
  };
  G.m_pattern_number=function(R,d){
    var step=R.pick(d===1?[1,2,5]:[2,3,4,5,10]),start=R.int(1,15),a=[start,start+step,start+2*step,start+3*step],q=base('m_pattern_number','pattern_number.next');
    q.prompt='같은 수씩 늘어나는 규칙이에요. 다음 수는? '+a.join(' · ')+' · ?';q.answer=a[3]+step;q.verify={kind:'patternnext',args:a};
    addW(q,a[3]+1,'off_by_1');addW(q,q.answer+1,'off_by_1');addW(q,q.answer+step,'weak_fact');
    q.explain={rule:'앞 수와 뒤 수의 차이가 언제나 '+step+'이에요.',steps:[a[3]+' + '+step+' = '+q.answer]};return finish(q,R,4);
  };
  G.m_data_bar=function(R,d){
    var nums=[R.int(1,7),R.int(1,7),R.int(1,7)],idx=R.int(0,2),names=['사과','배','귤'],q=base('m_data_bar','data_bar.read');
    q.prompt='그림그래프 한 칸은 과일 한 개예요. '+names[idx]+'는 몇 개일까?';q.answer=nums[idx];q.verify={kind:'chart',args:[nums,idx]};q.manip={type:'graph',nums:nums};
    addW(q,nums[(idx+1)%3],'op_confusion');addW(q,nums[(idx+2)%3],'op_confusion');addW(q,q.answer+1,'off_by_1');addW(q,Math.max(0,q.answer-1),'off_by_1');
    q.explain={rule:'과일 이름이 있는 줄의 칸을 하나씩 세어요.',steps:[names[idx]+' 줄은 '+q.answer+'칸',q.answer+'개예요.']};return finish(q,R,4);
  };

  /* ---------- 공개 API ---------- */
  function lookupUnit(unitId){
    var u = byUnit[unitId];
    if (!u) throw new Error('unknown math unit: ' + unitId);
    return u;
  }
  function gen(unitId, difficulty, seed, opts){
    var u = lookupUnit(unitId);
    var d = parseInt(difficulty, 10);
    if (!isFinite(d) || d < 1) d = u.baseDiff || 1;
    if (d > 3) d = 3;
    var R = makeRng(seed !== undefined && seed !== null ? seed : Math.floor(Math.random() * 2147483647));
    var q = G[unitId](R, d, opts || {});
    q.unit = unitId;
    q.difficulty = d;
    q.title = u.title;
    q.skillLabel = (bySkill[q.skill] ? bySkill[q.skill].label : '');
    if (!bySkill[q.skill] || bySkill[q.skill].unit !== unitId) throw new Error('bad skill for ' + unitId + ': ' + q.skill);
    q.seed = (typeof seed === 'number') ? seed : null;
    return q;
  }
  /* 복습용: 카드 id 'ma:s:<skillKey>' 나 'ma:f:<a>x<b>' 로 그 스킬/사실 문제를 만든다 */
  function genSkill(skillKey, difficulty, seed){
    var sk = bySkill[skillKey];
    if (!sk) throw new Error('unknown skill: ' + skillKey);
    var u = lookupUnit(sk.unit);
    var part = skillKey.slice(skillKey.indexOf('.') + 1);
    var d = parseInt(difficulty, 10);
    if (!isFinite(d) || d < 1) d = u.baseDiff || 2;
    if (d > 3) d = 3;
    var baseSeed = (typeof seed === 'number') ? seed : Math.floor(Math.random() * 2147483647);
    var lastQ = null;
    for (var tries = 0; tries < 16; tries++){
      var R = makeRng(baseSeed + tries * 7919);
      var q;
      try {
        q = G[sk.unit](R, d, { skillPart: part });
      } catch (e) { continue; }
      q.unit = sk.unit; q.difficulty = d; q.title = u.title;
      lastQ = q;
      if (q.skill === skillKey){
        q.skillLabel = sk.label;
        return q;
      }
    }
    /* 어떤 난이도에서는 요청한 스킬이 안 나오면 같은 유닛 문제를 그대로 쓰되 카드는 요청한 스킬에 쌓는다 */
    if (lastQ){
      lastQ.skill = skillKey;
      lastQ.skillLabel = sk.label;
      return lastQ;
    }
    var q2 = gen(sk.unit, d, baseSeed);
    q2.skill = skillKey; q2.skillLabel = sk.label;
    return q2;
  }
  function genFact(factStr, seed){
    var m = /^(\d+)x(\d+)$/.exec(String(factStr));
    if (!m) throw new Error('bad fact: ' + factStr);
    var a = parseInt(m[1], 10), b = parseInt(m[2], 10);
    var R = makeRng(seed !== undefined && seed !== null ? seed : Math.floor(Math.random() * 2147483647));
    var ans = a * b;
    var q = base('m_times_table', 'mul.' + (a <= 1 ? '01' : a));
    q.prompt = a + ' × ' + b + ' = ?';
    q.answer = ans;
    q.manip = { type: 'array', rows: a, cols: a === 0 ? 0 : b, zero: a === 0 || b === 0 };
    q.verify = { kind: 'mul', args: [a, b] };
    q.fact = a + 'x' + b;
    addW(q, ans + b, 'adjacent_table');
    addW(q, ans - b, 'adjacent_table');
    addW(q, ans + 1, 'weak_fact');
    addW(q, ans - 1, 'weak_fact');
    q.explain = { rule: '이웃한 단에서 떠올려요', steps: [a + ' × ' + b + ' = ' + ans] };
    q.unit = 'm_times_table'; q.difficulty = 2; q.title = '구구단 2~9단';
    q.skillLabel = bySkill[q.skill] ? bySkill[q.skill].label : '';
    return finish(q, R, 4);
  }

  /* 잘못 고른 답 → 오류 태그. errMap 에 없으면 자릿수 비교 규칙으로 추정한다. */
  function classifyError(q, wrong){
    if (!q) return null;
    var key = String(wrong);
    if (q.errMap && q.errMap[key] !== undefined) return q.errMap[key];
    var ans = q.answer;
    if (typeof ans === 'number' && typeof wrong === 'number' && isFinite(wrong)){
      var diff = wrong - ans;
      if (Math.abs(diff) === 1) return 'off_by_1';
      if (diff === 10) return (q.unit === 'm_add2_carry' || q.unit === 'm_addsub_3d' || q.unit === 'm_mul_2d1d' || q.unit === 'm_mul_2d2d') ? 'forgot_carry' : 'place_value_confusion';
      if (diff === -10) return (q.unit === 'm_add2_carry' || q.unit === 'm_mul_2d1d' || q.unit === 'm_mul_2d2d') ? 'forgot_carry' : 'forgot_borrow';
      if (diff === 100 || diff === -100) return 'place_value_confusion';
    }
    return null;
  }

  function cardIdForSkill(skillKey){ return 'ma:s:' + skillKey; }
  function factCardId(fact){ return 'ma:f:' + fact; }
  /* 'ma:s:add2_carry.ones' | 'ma:f:7x6' → {type:'skill'|'fact', key, unit} */
  function parseCardId(id){
    if (typeof id !== 'string') return null;
    if (id.indexOf('ma:s:') === 0){
      var k = id.slice(5);
      var sk = bySkill[k];
      if (!sk) return null;
      return { type: 'skill', key: k, unit: sk.unit, label: sk.label, skillId: id };
    }
    if (id.indexOf('ma:f:') === 0){
      var f = id.slice(5);
      if (!/^\d+x\d+$/.test(f)) return null;
      var m = /^(\d+)x(\d+)$/.exec(f);
      return { type: 'fact', key: f, unit: 'm_times_table', label: m[1] + ' × ' + m[2], skillId: id };
    }
    return null;
  }
  function unitsForBand(bandId){
    var out = [];
    for (var i = 0; i < UNITS.length; i++) if (UNITS[i].bands.indexOf(bandId) !== -1) out.push(UNITS[i]);
    return out;
  }
  function bandById(id){
    for (var i = 0; i < BANDS.length; i++) if (BANDS[i].id === id) return BANDS[i];
    return null;
  }
  function allSkillIds(){
    var out = [];
    for (var k in bySkill) if (Object.prototype.hasOwnProperty.call(bySkill, k)) out.push('ma:s:' + k);
    return out;
  }

  window.CWM = {
    version: 'phase-a-1',
    units: UNITS, err: ERR, bands: BANDS, en: META.en,
    unitById: function(id){ return byUnit[id] || null; },
    skillByKey: function(k){ return bySkill[k] || null; },
    gen: gen, genSkill: genSkill, genFact: genFact,
    classifyError: classifyError,
    svgOf: svgOf, svgFor: svgFor,
    cardIdForSkill: cardIdForSkill, factCardId: factCardId, parseCardId: parseCardId,
    unitsForBand: unitsForBand, bandById: bandById, allSkillIds: allSkillIds,
    _makeRng: makeRng,
    _helpers: { smallerFromLarger3: smallerFromLarger3, borrowNoDecrement3: borrowNoDecrement3, borrowAcrossZero: borrowAcrossZero, carryMarks: carryMarks, borrowMarks: borrowMarks }
  };
})();
