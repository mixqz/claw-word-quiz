  /* ======================================================================
     Phase D — 통합 부모 주간 리포트 · 다자녀 프로필(최대 4) · JSON 백업/복원
     - 기록 탭 안 '보호자 확인'(7×8=?) 뒤에 열린다(확인 상태는 메모리에만, 저장 안 함).
     - 주간 리포트: 최근 7일 국어·영어·수학 기록을 합산(점수 순위·또래 비교·틀린 수 강조 없음).
     - 다자녀: 첫째 c1 은 기존 키 그대로, c2~c4 는 접두사 키. 로드 시 쓰기 없음.
     - 백업: Blob + <a download> JSON 내려받기 / 파일 불러오기(병합·덮어쓰기, 페이지 안 확인 UI).
     ====================================================================== */
  var D_MAX_KIDS = 4;
  var D_DEFAULT_EMOJI = { c1: '🐥', c2: '🐰', c3: '🐻', c4: '🐼' };
  var D_EMOJIS = ['🐥', '🐰', '🐻', '🐼', '🦊', '🐱', '🐶', '🐨'];
  var D_REL_LABEL = { antonym: '반의어', synonym: '유의어', category: '포함·분류' };
  var D_READ_LABEL = { L1: '읽기 쉬움', L2: '읽기 보통', L3: '읽기 어려움' };
  var D_BACKUP_APP = 'mallang-word-quiz';
  var D_BACKUP_FORMAT = 'mallang-backup';
  var D_BACKUP_VERSION = 1;
  var dUi = { gateOpen: false, panel: null, formName: '', formEmoji: '', formErr: '', gateMsg: '', msg: '',
              importErr: '', pending: null, showCopy: false, copyJson: '', lastExport: null };

  /* ---------- 아이 프로필 저장 (cwq_children, 접두사 없음) ---------- */
  function dDefaultName(id){ return id === 'c1' ? '첫째' : (id === 'c2' ? '둘째' : (id === 'c3' ? '셋째' : '넷째')); }
  function dCleanEmoji(em, id){ return (typeof em === 'string' && D_EMOJIS.indexOf(em) !== -1) ? em : (D_DEFAULT_EMOJI[id] || '🐥'); }
  function dCleanName(name){
    var s = String(name === undefined || name === null ? '' : name).replace(/\s+/g, ' ').trim();
    return s.slice(0, 10);
  }
  function dSortKids(list){
    var order = ['c1', 'c2', 'c3', 'c4'], out = [];
    for (var o = 0; o < order.length; o++){
      for (var i = 0; i < list.length; i++) if (list[i] && list[i].id === order[o]) out.push(list[i]);
    }
    return out;
  }
  function dGetChildrenState(){
    var list = [], active = 'c1';
    var v = null;
    try { var raw = __RAW_LS.getItem(KEY_CHILDREN); if (raw) v = JSON.parse(raw); } catch (e) { v = null; }
    if (v && typeof v === 'object' && v.list && v.list.length){
      for (var i = 0; i < v.list.length; i++){
        var c = v.list[i];
        if (!c || !__childValidId(c.id)) continue;
        var dup = false;
        for (var j = 0; j < list.length; j++) if (list[j].id === c.id) dup = true;
        if (dup) continue;
        list.push({ id: c.id, name: dCleanName(c.name) || dDefaultName(c.id), emoji: dCleanEmoji(c.emoji, c.id) });
      }
    }
    if (!list.length) list.push({ id: 'c1', name: '첫째', emoji: '🐥' });
    var hasC1 = false;
    for (var k = 0; k < list.length; k++) if (list[k].id === 'c1') hasC1 = true;
    if (!hasC1) list.push({ id: 'c1', name: '첫째', emoji: '🐥' });
    list = dSortKids(list);
    if (v && __childValidId(v.active)){
      for (var a = 0; a < list.length; a++) if (list[a].id === v.active) active = v.active;
    }
    return { active: active, list: list };
  }
  function dCurChild(cs){
    for (var i = 0; i < cs.list.length; i++) if (cs.list[i].id === cs.active) return cs.list[i];
    return cs.list[0];
  }
  function dSaveChildren(cs){
    var list = dSortKids(cs.list), out = [];
    for (var i = 0; i < list.length && i < D_MAX_KIDS; i++){
      out.push({ id: list[i].id, name: dCleanName(list[i].name) || dDefaultName(list[i].id), emoji: dCleanEmoji(list[i].emoji, list[i].id) });
    }
    var obj = { v: 1, active: __childValidId(cs.active) ? cs.active : 'c1', list: out };
    try { sSet(KEY_CHILDREN, JSON.stringify(obj)); } catch (e) {}
    return obj;
  }
  function dNextChildId(cs){
    var ids = ['c1', 'c2', 'c3', 'c4'];
    for (var i = 0; i < ids.length; i++){
      var used = false;
      for (var j = 0; j < cs.list.length; j++) if (cs.list[j].id === ids[i]) used = true;
      if (!used) return ids[i];
    }
    return null;
  }
  function dAddChild(name, emoji){
    var cs = dGetChildrenState();
    if (cs.list.length >= D_MAX_KIDS) return false;
    var id = dNextChildId(cs);
    if (!id) return false;
    var nm = dCleanName(name);
    if (!nm) return false;
    cs.list.push({ id: id, name: nm, emoji: dCleanEmoji(emoji, id) });
    cs.list = dSortKids(cs.list);
    cs.active = id;
    __activeChild = id;
    sInvalidate();
    dSaveChildren(cs);
    return true;
  }
  function dRenameChild(id, name, emoji){
    if (!__childValidId(id)) return false;
    var cs = dGetChildrenState(), nm = dCleanName(name), found = false;
    if (!nm) return false;
    for (var i = 0; i < cs.list.length; i++){
      if (cs.list[i].id === id){ cs.list[i].name = nm; cs.list[i].emoji = dCleanEmoji(emoji, id); found = true; break; }
    }
    if (!found) return false;
    dSaveChildren(cs);
    return true;
  }
  function dChildRawKeys(id){
    var out = [];
    if (!__childValidId(id) || id === 'c1') return out;
    var p1 = 'cwq_' + id + '_', p2 = 'cwen_' + id + '_', p3 = 'cwma_' + id + '_';
    try {
      for (var i = 0; i < __RAW_LS.length; i++){
        var rk = __RAW_LS.key(i);
        if (!rk) continue;
        if (rk.indexOf(p1) === 0 || rk.indexOf(p2) === 0 || rk.indexOf(p3) === 0) out.push(rk);
      }
    } catch (e) {}
    return out;
  }
  function dDeleteChild(id){
    if (id === 'c1' || !__childValidId(id)) return false;
    var cs = dGetChildrenState(), nlist = [];
    for (var i = 0; i < cs.list.length; i++) if (cs.list[i].id !== id) nlist.push(cs.list[i]);
    var keys = dChildRawKeys(id);
    for (var k = 0; k < keys.length; k++){ try { __RAW_LS.removeItem(keys[k]); } catch (e) {} }
    cs.list = nlist;
    if (cs.active === id) cs.active = 'c1';
    __activeChild = cs.active;
    sInvalidate();
    dSaveChildren(cs);
    return true;
  }
  function dResetTransientUi(){
    dUi.panel = null; dUi.pending = null; dUi.importErr = ''; dUi.formErr = '';
    dUi.formName = ''; dUi.formEmoji = '';
  }
  function dRefreshAll(){
    state.subject = null;
    state.screen = 'home';
    state.maScreen = null;
    state.enScreen = null;
    state.koScreen = null;
    state.round = null;
    state.maRound = null;
    state.koRound = null;
    state.enRound = null;
    state.koReadFilter = null;
    try { hideToast(); } catch (e) {}
    showTab(state.tab || 'today');
  }
  function dSwitchChild(id){
    if (!__childValidId(id)) return false;
    var cs = dGetChildrenState(), found = false;
    for (var i = 0; i < cs.list.length; i++) if (cs.list[i].id === id) found = true;
    if (!found) return false;
    if (__activeChild !== id){
      __activeChild = id;
      cs.active = id;
      sInvalidate();
      dSaveChildren(cs);
    }
    dResetTransientUi();
    dRefreshAll();
    return true;
  }
  function dCycleChild(){
    var cs = dGetChildrenState();
    if (cs.list.length < 2) return false;
    var idx = 0;
    for (var i = 0; i < cs.list.length; i++) if (cs.list[i].id === cs.active) idx = i;
    var next = cs.list[(idx + 1) % cs.list.length];
    return dSwitchChild(next.id);
  }
  function dHubChipHtml(){
    var cs = dGetChildrenState();
    if (cs.list.length < 2) return '';
    var cur = dCurChild(cs);
    return '<button type="button" class="d-child-chip" id="d-child-chip" aria-label="아이 바꾸기: ' + esc(cur.name) + ' · 다음 아이로">' +
      '<span class="d-child-chip-emoji" aria-hidden="true">' + esc(cur.emoji) + '</span>' +
      '<span>' + esc(cur.name) + '</span>' +
      '<span class="d-child-chip-caret" aria-hidden="true">▾</span>' +
    '</button>';
  }
  function dBindHubChip(){
    var btn = $('d-child-chip');
    if (btn) btn.onclick = function(){ dCycleChild(); };
  }

  /* ---------- 최근 7일 집계 (국어·영어·수학) ---------- */
  function dDayStart(ms){
    var d = new Date(ms);
    d.setHours(0, 0, 0, 0);
    return d.getTime();
  }
  function dBuildWeekly(){
    var now = Date.now();
    var today0 = dDayStart(now);
    var dowNames = ['일', '월', '화', '수', '목', '금', '토'];
    var days = [];
    for (var k = 0; k < 7; k++){
      var dt = new Date(today0);
      dt.setDate(dt.getDate() - (6 - k));
      dt.setHours(0, 0, 0, 0);
      days.push({
        start: dt.getTime(), key: dayKey(dt.getTime()),
        short: dowNames[dt.getDay()],
        label: (dt.getMonth() + 1) + '월 ' + dt.getDate() + '일',
        q: 0, rounds: 0
      });
    }
    var winStart = days[0].start;
    var subs = { ko: { rounds: 0, q: 0, c: 0 }, en: { rounds: 0, q: 0, c: 0 }, ma: { rounds: 0, q: 0, c: 0 } };
    var totalRounds = 0, totalQ = 0, totalC = 0;
    var hist = listHistory();
    for (var i = 0; i < hist.length; i++){
      var it = hist[i];
      if (it.t < winStart) continue;
      if (!subs[it.sub]) continue;
      var dk = dayKey(it.t), di = -1;
      for (var d = 0; d < 7; d++){ if (days[d].key === dk){ di = d; break; } }
      if (di < 0) continue;
      subs[it.sub].rounds += 1;
      subs[it.sub].q += it.total;
      subs[it.sub].c += it.score;
      totalRounds += 1; totalQ += it.total; totalC += it.score;
      days[di].q += it.total;
      days[di].rounds += 1;
    }
    var activeDays = 0, maxQ = 0;
    for (var d2 = 0; d2 < 7; d2++){
      if (days[d2].rounds > 0) activeDays++;
      if (days[d2].q > maxQ) maxQ = days[d2].q;
    }
    return {
      days: days, subs: subs, totalRounds: totalRounds, totalQ: totalQ, totalC: totalC,
      activeDays: activeDays, maxQ: maxQ, streak: displayStreak(),
      rangeLabel: days[0].label + ' ~ ' + days[6].label
    };
  }
  function dEnSkillLink(sk){
    if (!sk) return null;
    if (sk.indexOf('HW:') === 0){
      return { token: 'en-hw|' + sk.slice(3), detail: '영어 하트워드' };
    }
    var stage = 'E1', rest = sk;
    if (/^E\d:/.test(sk)){ stage = sk.slice(0, 2); rest = sk.slice(3); }
    if (stage === 'E0'){
      if (rest.indexOf('l-') === 0) return { token: 'en-gpc|E0', detail: '영어 E0 소리·글자' };
      if (rest.indexOf('f-') === 0) return { token: 'en-first|E0', detail: '영어 E0 첫소리' };
    }
    if (rest === 'sent' || rest.indexOf('sent') === 0) return { token: 'en-sent|' + stage, detail: '영어 ' + stage + ' 짧은 문장' };
    if (rest.indexOf('gpc-') === 0) return { token: 'en-gpc|' + stage, detail: '영어 ' + stage + ' 소리·글자' };
    return { token: 'en-word|' + stage, detail: '영어 ' + stage + ' 단어 듣기' };
  }
  function dWeakTop(){
    var cands = [];
    var st = getStats();
    for (var i = 0; i < CAT_ORDER.length; i++){
      var cat = CAT_ORDER[i];
      var b = st.byCat[cat];
      if (b && b.a > 0){
        cands.push({ sub: 'ko', label: CATS[cat].name, acc: b.c / b.a, a: b.a, c: b.c,
                     detail: '국어 맞춤법 · ' + CATS[cat].name, token: 'ko-cat|' + cat });
      }
    }
    var kd = koJsonObj(KEY_KO_DICT_STATS);
    if (+kd.answered > 0){
      cands.push({ sub: 'ko', label: '자모 받아쓰기', acc: (+kd.correct || 0) / (+kd.answered), a: +kd.answered, c: +kd.correct || 0,
                   detail: '국어 · 자모 받아쓰기', token: 'ko-dict|' });
    }
    var kv = koJsonObj(KEY_KO_VOCAB_STATS);
    if (kv.byRel && typeof kv.byRel === 'object'){
      for (var rel in kv.byRel){
        if (!Object.prototype.hasOwnProperty.call(kv.byRel, rel)) continue;
        var vr = kv.byRel[rel];
        if (vr && +vr.a > 0){
          var rl = D_REL_LABEL[rel] || rel;
          cands.push({ sub: 'ko', label: '어휘 관계 · ' + rl, acc: (+vr.c || 0) / (+vr.a), a: +vr.a, c: +vr.c || 0,
                       detail: '국어 어휘 · ' + rl, token: 'ko-vocab|' });
        }
      }
    }
    var rs = koReadStats();
    for (var li = 0; li < 3; li++){
      var lv = ['L1', 'L2', 'L3'][li];
      var rb = rs.byLevel ? rs.byLevel[lv] : null;
      if (rb && +rb.a > 0){
        cands.push({ sub: 'ko', label: D_READ_LABEL[lv], acc: (+rb.c || 0) / (+rb.a), a: +rb.a, c: +rb.c || 0,
                     detail: '국어 ' + D_READ_LABEL[lv], token: 'ko-read|' + lv });
      }
    }
    if (EN){
      var es = enStats();
      for (var sk in es.bySkill){
        if (!Object.prototype.hasOwnProperty.call(es.bySkill, sk)) continue;
        var eb = es.bySkill[sk];
        if (!eb || !eb.a) continue;
        var link = dEnSkillLink(sk);
        if (!link) continue;
        cands.push({ sub: 'en', label: enSkillLabel(sk), acc: eb.c / eb.a, a: eb.a, c: eb.c,
                     detail: link.detail, token: link.token });
      }
    }
    if (MA && MA_META){
      var ms = getMaStats();
      var perUnit = {};
      for (var msk in ms.bySkill){
        if (!Object.prototype.hasOwnProperty.call(ms.bySkill, msk)) continue;
        var mb = ms.bySkill[msk];
        if (!mb || !mb.a) continue;
        var inf = MA.skillByKey(msk);
        if (!inf) continue;
        if (!perUnit[inf.unit]) perUnit[inf.unit] = { a: 0, c: 0 };
        perUnit[inf.unit].a += mb.a;
        perUnit[inf.unit].c += mb.c;
      }
      for (var u = 0; u < MA_META.units.length; u++){
        var unit = MA_META.units[u];
        var pu = perUnit[unit.id];
        if (!pu || !pu.a) continue;
        var topTag = null, topN = 0;
        for (var tg in ms.byErr){
          if (!Object.prototype.hasOwnProperty.call(ms.byErr, tg)) continue;
          var einfo = MA.err ? MA.err[tg] : null;
          if (einfo && einfo.unit === unit.id && ms.byErr[tg] > topN){ topN = ms.byErr[tg]; topTag = tg; }
        }
        var det = '수학 ' + unit.no + '. ' + unit.title;
        if (topTag) det += ' · ' + MA.err[topTag].label;
        cands.push({ sub: 'ma', label: unit.title, acc: pu.c / pu.a, a: pu.a, c: pu.c,
                     detail: det, errDesc: topTag ? MA.err[topTag].desc : '', token: 'ma-unit|' + unit.id });
      }
    }
    var weakOnly = [];
    for (var f = 0; f < cands.length; f++){ if (cands[f].acc < 1) weakOnly.push(cands[f]); }
    cands = weakOnly;
    for (var q = 0; q < cands.length; q++){
      cands[q].weakness = (1 - cands[q].acc) * (cands[q].a / (cands[q].a + 2));
    }
    cands.sort(function(x, y){
      if (y.weakness !== x.weakness) return y.weakness - x.weakness;
      if (y.a !== x.a) return y.a - x.a;
      return x.label < y.label ? -1 : (x.label > y.label ? 1 : 0);
    });
    return cands.slice(0, 3);
  }
  function dReadProgress(){
    var total = (KO_READ && KO_READ.counts && KO_READ.counts.total) ? KO_READ.counts.total : 40;
    var n = 0, ks = sKeys();
    for (var i = 0; i < ks.length; i++){
      var k = ks[i];
      if (k.indexOf('cwq_read_') !== 0 || k === 'cwq_read_stats') continue;
      var v = readJSON(k);
      if (v && +v.reads > 0) n++;
    }
    return { n: n, total: total };
  }
  function dHeartProgress(){
    var total = EN_HW ? enHwCounts().total : 220;
    var cards = EN ? readEnCards() : {};
    var n = 0;
    for (var id in cards){
      if (!Object.prototype.hasOwnProperty.call(cards, id)) continue;
      if (id.indexOf('en:hw:') === 0 && cards[id].box === 5) n++;
    }
    return { n: n, total: total };
  }

  /* ---------- 기록 탭: 보호자 확인 + 대시보드 HTML ---------- */
  function dParentToolsHtml(){
    if (!dUi.gateOpen){
      return '<section class="d-gate clay" id="d-gate" aria-label="보호자 확인">' +
        '<div class="d-gate-top">' +
          '<span class="d-gate-lock" aria-hidden="true">🔒</span>' +
          '<div class="d-gate-info"><strong>보호자 확인</strong><p>주간 리포트 · 아이 프로필 · 백업은 간단한 계산을 맞힌 뒤에 열려요.</p></div>' +
        '</div>' +
        '<p class="d-gate-q" id="d-gate-q">7 × 8 = ?</p>' +
        '<div class="d-gate-opts" role="group" aria-label="보호자 확인 계산">' +
          '<button type="button" class="d-gate-opt" data-d-gate="54">54</button>' +
          '<button type="button" class="d-gate-opt" data-d-gate="56">56</button>' +
          '<button type="button" class="d-gate-opt" data-d-gate="63">63</button>' +
          '<button type="button" class="d-gate-opt" data-d-gate="48">48</button>' +
        '</div>' +
        '<p class="d-gate-msg" id="d-gate-msg" aria-live="polite">' + esc(dUi.gateMsg || '') + '</p>' +
      '</section>';
    }
    return '<section class="d-parent" id="d-parent" aria-label="학부모 도구">' +
      (dUi.msg ? '<p class="d-msg" id="d-msg" role="status" aria-live="polite">' + esc(dUi.msg) + '</p>' : '') +
      dKidsHtml() +
      dWeeklyHtml() +
      dBackupHtml() +
    '</section>';
  }

  function dKidsHtml(){
    var cs = dGetChildrenState();
    var cur = dCurChild(cs);
    var pills = '';
    for (var p = 0; p < cs.list.length; p++){
      var k = cs.list[p];
      var on = k.id === cs.active;
      pills += '<button type="button" class="d-kid-pill' + (on ? ' is-on' : '') + '" data-d-kid="' + k.id + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
        '<span class="d-kid-emoji" aria-hidden="true">' + esc(k.emoji) + '</span>' +
        '<span class="d-kid-name">' + esc(k.name) + '</span>' +
      '</button>';
    }
    var addBtn = cs.list.length < D_MAX_KIDS
      ? '<button type="button" class="d-btn d-btn-add" data-d-kid-add>＋ 아이 추가</button>'
      : '<span class="d-kid-max">아이는 최대 4명까지 만들 수 있어요</span>';

    var form = '';
    if ((dUi.panel === 'add' || dUi.panel === 'edit') && cs.list.length){
      var isEdit = dUi.panel === 'edit';
      var nm = (dUi.formName !== undefined && dUi.formName !== null && dUi.formName !== '')
        ? dUi.formName : (isEdit ? cur.name : '');
      var em = dUi.formEmoji || (isEdit ? cur.emoji : (D_DEFAULT_EMOJI[dNextChildId(cs)] || '🐰'));
      var emBtns = '';
      for (var e = 0; e < D_EMOJIS.length; e++){
        var ej = D_EMOJIS[e];
        emBtns += '<button type="button" class="d-emoji-btn' + (ej === em ? ' is-on' : '') + '" data-d-emoji="' + ej + '" aria-pressed="' + (ej === em ? 'true' : 'false') + '" aria-label="이모지 ' + ej + '">' + ej + '</button>';
      }
      form = '<div class="d-kid-form" id="d-kid-form">' +
        '<label class="d-form-label" for="d-kid-name">' + (isEdit ? '아이 별명 바꾸기' : '새 아이 별명') + '</label>' +
        '<input type="text" class="d-input" id="d-kid-name" maxlength="10" autocomplete="off" placeholder="별명 (예: 둘째)" value="' + esc(nm) + '">' +
        '<p class="d-form-note">실명 말고 별명만 적어 주세요. 이 기기는 아이마다 기록을 따로 담아 둬요.</p>' +
        '<div class="d-emoji-row" role="group" aria-label="아이 이모지 고르기">' + emBtns + '</div>' +
        (dUi.formErr ? '<p class="d-form-err" id="d-kid-form-err" aria-live="polite">' + esc(dUi.formErr) + '</p>' : '') +
        '<div class="d-form-actions">' +
          '<button type="button" class="d-btn d-btn-go" data-d-form-save>' + (isEdit ? '저장' : '추가') + '</button>' +
          '<button type="button" class="d-btn d-btn-quiet" data-d-form-cancel>취소</button>' +
        '</div>' +
      '</div>';
    }
    var delBox = '';
    if (dUi.panel === 'del' && cs.active !== 'c1'){
      delBox = '<div class="d-confirm" id="d-kid-del-confirm">' +
        '<p class="d-confirm-q"><strong>' + esc(cur.emoji) + ' ' + esc(cur.name) + '</strong>의 기록을 모두 지울까요?' +
          '<span>이 아이의 학습 기록·카드가 함께 지워지고, 되돌릴 수 없어요.</span></p>' +
        '<div class="d-form-actions">' +
          '<button type="button" class="d-btn d-btn-danger" data-d-kid-del-yes>지우기</button>' +
          '<button type="button" class="d-btn d-btn-quiet" data-d-form-cancel>취소</button>' +
        '</div>' +
      '</div>';
    }
    var tools = '<div class="d-kid-tools">' +
      '<button type="button" class="d-btn d-btn-quiet" data-d-kid-edit>이름 바꾸기</button>' +
      (cs.active !== 'c1' ? '<button type="button" class="d-btn d-btn-quiet" data-d-kid-del>지우기</button>' : '') +
      '<button type="button" class="d-btn d-btn-quiet" data-d-lock>잠그기</button>' +
    '</div>';

    return '<div class="d-card d-kids clay" id="d-kids">' +
      '<div class="d-card-head"><h3>아이 프로필 <span class="d-card-sub">' + cs.list.length + ' / ' + D_MAX_KIDS + '명</span></h3></div>' +
      '<div class="d-kid-row" role="group" aria-label="아이 고르기">' + pills + '</div>' +
      '<div class="d-kid-actions">' + addBtn + '</div>' +
      form + delBox + tools +
    '</div>';
  }

  function dWeeklyHtml(){
    var w = dBuildWeekly();
    var cs = dGetChildrenState();
    var cur = dCurChild(cs);
    var weak = dWeakTop();
    var rp = dReadProgress();
    var hp = dHeartProgress();
    var place = koJsonObj(KEY_KO_PLACE);
    var placeTxt = (place && place.label) ? String(place.label) : '아직 진단 전';

    var subRow = '';
    var subDefs = [['ko', '국어'], ['en', '영어'], ['ma', '수학']];
    for (var s = 0; s < subDefs.length; s++){
      var ss = w.subs[subDefs[s][0]];
      var spp = ss.q ? Math.round(ss.c / ss.q * 100) : 0;
      subRow += '<div class="wd-sub">' +
        '<span class="wd-sub-name">' + subDefs[s][1] + '</span>' +
        '<strong class="wd-sub-rounds">' + ss.rounds + '판</strong>' +
        '<span class="wd-sub-meta">' + (ss.q ? (ss.q + '문제 · ' + spp + '%') : '이번 주 기록 없음') + '</span>' +
      '</div>';
    }

    var daysHtml = '';
    for (var d = 0; d < 7; d++){
      var dy = w.days[d];
      var hPct = dy.q > 0 ? Math.max(14, Math.round(dy.q / w.maxQ * 100)) : 0;
      daysHtml += '<div class="wd-day' + (dy.q > 0 ? ' is-on' : '') + (d === 6 ? ' is-today' : '') + '" aria-label="' + esc(dy.label + ' · 문제 ' + dy.q + '개') + '">' +
        '<span class="wd-bar-track"><i style="height:' + hPct + '%"></i></span>' +
        '<span class="wd-day-lbl">' + esc(dy.short) + '</span>' +
      '</div>';
    }

    var weakHtml = '';
    if (!weak.length){
      weakHtml = '<p class="wd-weak-none">아직 살펴볼 기록이 없어요. 한 판만 풀어도 아이가 힘들어하는 곳을 찾아 드려요.</p>';
    } else {
      for (var q = 0; q < weak.length; q++){
        var wk = weak[q];
        var subName = wk.sub === 'en' ? '영어' : (wk.sub === 'ma' ? '수학' : '국어');
        weakHtml += '<div class="wd-weak-row">' +
          '<div class="wd-weak-info">' +
            '<span class="wd-weak-name"><span class="wd-subj-tag is-' + wk.sub + '">' + subName + '</span>' + esc(wk.label) + '</span>' +
            '<span class="wd-weak-desc">' + esc(wk.detail) + ' · 정답률 ' + Math.round(wk.acc * 100) + '% · ' + wk.a + '문제</span>' +
            (wk.errDesc ? '<span class="wd-weak-desc">자주 보이는 실수: ' + esc(wk.errDesc) + '</span>' : '') +
          '</div>' +
          '<button type="button" class="wd-go" data-d-link="' + esc(wk.token) + '">바로 연습하기</button>' +
        '</div>';
      }
    }

    var roundPct = w.totalQ ? Math.round(w.totalC / w.totalQ * 100) : 0;
    return '<div class="d-card d-weekly clay" id="d-weekly">' +
      '<div class="d-card-head">' +
        '<h3>지난 7일 통합 리포트 <span class="d-card-sub">' + esc(cur.emoji + ' ' + cur.name) + '</span></h3>' +
        '<span class="d-week-range">' + esc(w.rangeLabel) + '</span>' +
      '</div>' +
      '<div class="wd-stats">' +
        '<div class="wd-stat"><strong id="wd-rounds">' + w.totalRounds + '</strong><span>푼 판</span></div>' +
        '<div class="wd-stat"><strong id="wd-questions">' + w.totalQ + '</strong><span>푼 문제</span></div>' +
        '<div class="wd-stat"><strong id="wd-acc">' + roundPct + '%</strong><span>정답률</span></div>' +
        '<div class="wd-stat"><strong id="wd-days-active">' + w.activeDays + '<i>/7</i></strong><span>공부한 날</span></div>' +
      '</div>' +
      '<div class="wd-days" id="wd-days" role="img" aria-label="지난 7일 학습한 날과 문제 수">' + daysHtml + '</div>' +
      '<p class="wd-streak" id="wd-streak">연속 학습 <strong>' + w.streak + '일</strong>째 · 꾸준히 이어 가고 있어요</p>' +
      '<div class="wd-subs" id="wd-subs">' + subRow + '</div>' +
      '<div class="wd-weak-box" id="wd-weak-box">' +
        '<h4 class="wd-weak-title">약한 영역 TOP 3 <span>국어·영어·수학에서 골고루 찾아요</span></h4>' +
        weakHtml +
      '</div>' +
      '<div class="wd-progress" id="wd-progress">' +
        '<div class="wd-prog-row"><span class="wd-prog-name">읽은 글</span><strong class="wd-prog-val" id="wd-read">' + rp.n + ' / ' + rp.total + '편</strong></div>' +
        '<span class="wd-prog-bar" role="img" aria-label="읽은 글 ' + rp.n + '편 / ' + rp.total + '편"><i style="width:' + (rp.total ? Math.round(rp.n / rp.total * 100) : 0) + '%"></i></span>' +
        '<div class="wd-prog-row"><span class="wd-prog-name">하트워드 마스터</span><strong class="wd-prog-val" id="wd-heart">' + hp.n + ' / ' + hp.total + '</strong></div>' +
        '<span class="wd-prog-bar is-heart" role="img" aria-label="하트워드 마스터 ' + hp.n + ' / ' + hp.total + '"><i style="width:' + (hp.total ? Math.round(hp.n / hp.total * 100) : 0) + '%"></i></span>' +
        '<div class="wd-prog-row wd-place-row"><span class="wd-prog-name">배치 추천</span><span class="wd-place-chip" id="wd-place">' + esc(placeTxt) + '</span></div>' +
      '</div>' +
    '</div>';
  }

  function dBackupHtml(){
    var pend = dUi.pending;
    var err = dUi.importErr ? '<p class="d-err" id="d-import-err" aria-live="polite">' + esc(dUi.importErr) + '</p>' : '';
    var confirmHtml = '';
    if (pend && pend.mode){
      var mode = pend.mode;
      var q = mode === 'merge'
        ? '병합: 지금 있는 키 ' + pend.existing + '개는 그대로 두고, 새 키 ' + pend.fresh + '개만 추가해요.'
        : '덮어쓰기: 지금 있는 키 ' + pend.existing + '개를 백업 값으로 바꿔요. 되돌릴 수 없어요.';
      confirmHtml = '<div class="d-confirm" id="d-import-confirm">' +
        '<p class="d-confirm-q"><strong>정말 가져올까요?</strong><span>' + esc(q) + '</span></p>' +
        '<div class="d-form-actions">' +
          '<button type="button" class="d-btn d-btn-go" data-d-import-apply>' + (mode === 'merge' ? '병합해서 가져오기' : '덮어쓰기로 가져오기') + '</button>' +
          '<button type="button" class="d-btn d-btn-quiet" data-d-import-cancel>취소</button>' +
        '</div>' +
      '</div>';
    } else if (pend && !pend.mode){
      confirmHtml = '<div class="d-confirm d-import-prev" id="d-import-preview">' +
        '<p class="d-confirm-q"><strong>키 ' + pend.count + '개 발견</strong>' +
          '<span>덮어쓰기/병합을 골라 주세요. 지금 기기에 없는 새 키 ' + pend.fresh + '개 · 이미 있는 키 ' + pend.existing + '개</span></p>' +
        '<div class="d-form-actions">' +
          '<button type="button" class="d-btn d-btn-go" data-d-import-mode="merge">병합 (새 키만 추가)</button>' +
          '<button type="button" class="d-btn d-btn-warn" data-d-import-mode="overwrite">덮어쓰기 (기존 값 교체)</button>' +
          '<button type="button" class="d-btn d-btn-quiet" data-d-import-cancel>취소</button>' +
        '</div>' +
      '</div>';
    }
    var copyHtml = '';
    if (dUi.showCopy){
      copyHtml = '<div class="d-copy-box" id="d-copy-box">' +
        '<p class="d-form-note">아래 글을 길게 눌러 전체 선택한 뒤 복사해도 돼요.</p>' +
        '<textarea class="d-copy-text" id="d-backup-text" readonly rows="3">' + esc(dUi.copyJson || dBuildBackupJson()) + '</textarea>' +
      '</div>';
    }
    return '<div class="d-card d-backup clay" id="d-backup">' +
      '<div class="d-card-head"><h3>백업 &amp; 복원 <span class="d-card-sub">JSON 파일 하나로</span></h3></div>' +
      '<p class="d-backup-note">학습 기록 전체(모든 아이 포함)를 JSON 파일로 내려받아 두었다가, 나중에 이 화면에서 그대로 되살릴 수 있어요. 계정·서버는 쓰지 않아요.</p>' +
      '<div class="d-backup-actions">' +
        '<button type="button" class="d-btn d-btn-go" data-d-backup-dl>⬇ 백업 내려받기</button>' +
        '<button type="button" class="d-btn" data-d-backup-copy>JSON 복사하기</button>' +
      '</div>' +
      copyHtml +
      '<div class="d-backup-import" id="d-backup-import">' +
        '<label class="d-form-label" for="d-backup-file">백업 불러오기 (.json)</label>' +
        '<input type="file" id="d-backup-file" class="d-file" accept=".json,application/json">' +
        '<p class="d-form-note">말랑 낱말 퀴즈 백업 파일만 불러올 수 있어요. 가져오기 전에 미리 보여 드려요.</p>' +
        err + confirmHtml +
      '</div>' +
    '</div>';
  }

  /* ---------- JSON 백업 내려받기 · 불러오기 ---------- */
  function dBuildBackupObj(){
    var keys = {};
    try {
      for (var i = 0; i < __RAW_LS.length; i++){
        var k = __RAW_LS.key(i);
        if (!k) continue;
        if (!/^(cwq_|cwen_|cwma_)/.test(k)) continue;
        var v = __RAW_LS.getItem(k);
        if (typeof v === 'string') keys[k] = v;
      }
    } catch (e) {}
    return { app: D_BACKUP_APP, format: D_BACKUP_FORMAT, version: D_BACKUP_VERSION,
             exportedAt: new Date(Date.now()).toISOString(), keys: keys };
  }
  function dBuildBackupJson(){ return JSON.stringify(dBuildBackupObj()); }
  function dExportDownload(){
    var obj = dBuildBackupObj();
    var json = JSON.stringify(obj);
    var name = 'mallang-backup-' + dayKey(Date.now()) + '.json';
    dUi.lastExport = { name: name, json: json, url: '' };
    try {
      if (typeof window.Blob === 'function' && window.URL && typeof window.URL.createObjectURL === 'function'){
        var blob = new window.Blob([json], { type: 'application/json' });
        var url = window.URL.createObjectURL(blob);
        dUi.lastExport.url = url;
        var a = document.createElement('a');
        a.setAttribute('href', url);
        a.setAttribute('download', name);
        a.className = 'd-dl-anchor';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        if (typeof window.URL.revokeObjectURL === 'function'){
          setTimeout(function(){ try { window.URL.revokeObjectURL(url); } catch (e) {} }, 1500);
        }
        dUi.msg = '백업 파일을 준비했어요: ' + name;
        dUi.showCopy = false;
        renderRecords();
        return true;
      }
    } catch (e) {}
    dUi.msg = '이 화면에서는 파일 내려받기가 막혀 있어요. "JSON 복사하기"로 복사해서 메모에 붙여 넣어 두세요.';
    dUi.showCopy = true;
    dUi.copyJson = json;
    renderRecords();
    return false;
  }
  function dCopyBackup(){
    // Pickle 화면(Android·iPhone WebView)에는 시스템 클립보드 API 가 없다.
    // 그래서 JSON 을 고를 수 있는 글상자로 보여 주고, 한 번 선택·복사를 시도한다.
    var json = dBuildBackupJson();
    dUi.copyJson = json;
    dUi.showCopy = true;
    dUi.msg = '아래 JSON 상자를 길게 눌러 전체 선택한 뒤 복사해 주세요.';
    renderRecords();
    var ta = $('d-backup-text');
    if (!ta) return;
    try { if (typeof ta.focus === 'function') ta.focus(); } catch (e0) {}
    try { if (typeof ta.select === 'function') ta.select(); } catch (e1) {}
    try { if (typeof ta.setSelectionRange === 'function') ta.setSelectionRange(0, json.length); } catch (e2) {}
    var ok = false;
    try { ok = (typeof document.execCommand === 'function') && document.execCommand('copy'); } catch (e3) { ok = false; }
    if (ok){
      dUi.msg = '백업 JSON을 복사했어요.';
      renderRecords();
    }
  }
  function dValidateBackup(text){
    var obj;
    try { obj = JSON.parse(String(text === undefined || text === null ? '' : text)); }
    catch (e) { return { ok: false, error: 'JSON 형식이 아니에요.' }; }
    if (!obj || typeof obj !== 'object' || Object.prototype.toString.call(obj) === '[object Array]'){
      return { ok: false, error: '백업 파일 형식이 아니에요.' };
    }
    if (obj.app !== D_BACKUP_APP || obj.format !== D_BACKUP_FORMAT){
      return { ok: false, error: '말랑 낱말 퀴즈 백업 파일이 아니에요.' };
    }
    if (obj.version !== D_BACKUP_VERSION){
      return { ok: false, error: '지원하지 않는 백업 버전이에요.' };
    }
    var keys = obj.keys;
    if (!keys || typeof keys !== 'object' || Object.prototype.toString.call(keys) === '[object Array]'){
      return { ok: false, error: '백업에 저장값이 없어요.' };
    }
    var out = {}, n = 0, badKey = null, badVal = null;
    for (var k in keys){
      if (!Object.prototype.hasOwnProperty.call(keys, k)) continue;
      if (!/^(cwq_|cwen_|cwma_)[A-Za-z0-9:_.\-]+$/.test(k) || k.length > 120){ badKey = k; break; }
      if (typeof keys[k] !== 'string' || keys[k].length > 200000){ badVal = k; break; }
      out[k] = keys[k];
      n++;
    }
    if (badKey !== null) return { ok: false, error: '허용되지 않은 키가 있어요: ' + String(badKey).slice(0, 40) };
    if (badVal !== null) return { ok: false, error: '값 형식이 올바르지 않아요: ' + badVal };
    if (!n) return { ok: false, error: '가져올 저장값이 없어요.' };
    return { ok: true, keys: out, count: n };
  }
  function dImportFinishText(text){
    var res = dValidateBackup(text);
    if (!res.ok){
      dUi.importErr = res.error;
      dUi.pending = null;
      renderRecords();
      return;
    }
    var existing = 0, fresh = 0;
    for (var k in res.keys){
      if (!Object.prototype.hasOwnProperty.call(res.keys, k)) continue;
      var cur = null;
      try { cur = __RAW_LS.getItem(k); } catch (e) {}
      if (cur === null) fresh++; else existing++;
    }
    dUi.importErr = '';
    dUi.pending = { keys: res.keys, count: res.count, existing: existing, fresh: fresh, mode: null };
    renderRecords();
  }
  function dImportReadFile(file){
    if (!file) return;
    try {
      var FR = null;
      try { if (typeof window !== 'undefined' && window.FileReader) FR = window.FileReader; } catch (e1) {}
      if (!FR){ try { if (typeof FileReader !== 'undefined') FR = FileReader; } catch (e2) {} }
      if (FR){
        var fr = new FR();
        fr.onload = function(){ dImportFinishText(String(fr.result === undefined || fr.result === null ? '' : fr.result)); };
        fr.onerror = function(){ dUi.importErr = '파일을 읽지 못했어요.'; dUi.pending = null; renderRecords(); };
        fr.readAsText(file);
        return;
      }
      if (typeof file === 'string'){ dImportFinishText(file); return; }
      if (file && typeof file.text === 'function'){ file.text().then(dImportFinishText); return; }
    } catch (e) {}
    dUi.importErr = '이 화면에서는 파일을 읽지 못했어요.';
    renderRecords();
  }
  function dApplyImport(){
    var pend = dUi.pending;
    if (!pend || !pend.keys) return false;
    var mode = pend.mode || 'merge';
    var added = 0, replaced = 0, skipped = 0;
    for (var k in pend.keys){
      if (!Object.prototype.hasOwnProperty.call(pend.keys, k)) continue;
      var cur = null;
      try { cur = __RAW_LS.getItem(k); } catch (e) {}
      if (mode === 'merge' && cur !== null){ skipped++; continue; }
      try {
        __RAW_LS.setItem(k, pend.keys[k]);
        if (cur === null) added++; else replaced++;
      } catch (e2) {}
    }
    dUi.pending = null;
    dUi.importErr = '';
    dUi.msg = mode === 'merge'
      ? ('백업을 병합했어요. 새 키 ' + added + '개' + (skipped ? ' · 이미 있던 키 ' + skipped + '개는 그대로' : ''))
      : ('백업으로 덮어썼어요. ' + (added + replaced) + '개 키');
    dUi.panel = null;
    __activeChild = dGetChildrenState().active;
    sInvalidate();
    dRefreshAll();
    return true;
  }

  /* ---------- 바로 연습하기 (약한 영역 → 해당 모드·단계·유닛으로 이동) ---------- */
  function dRunDeepLink(token){
    if (!token) return false;
    var p = String(token).split('|');
    var kind = p[0], arg = p[1] || '';
    try {
      if (kind === 'ko-cat'){ if (CATS[arg]) { startCat(arg); return true; } return false; }
      if (kind === 'ko-dict'){ if (KO_DIAG || KO_VOCAB || KO_READ) { koStartDict(); return true; } return false; }
      if (kind === 'ko-vocab'){ if (KO_VOCAB) { koStartVocab(); return true; } return false; }
      if (kind === 'ko-read'){ if (KO_READ) { state.koReadFilter = arg || 'all'; koOpenReadList(); return true; } return false; }
      if (kind === 'en-word'){ startEnWordRound(arg || 'E1'); return true; }
      if (kind === 'en-gpc'){ if (arg === 'E0') startEnE0GpcRound(); else startEnGpcRound(arg || 'E1'); return true; }
      if (kind === 'en-first'){ startEnE0FirstRound(); return true; }
      if (kind === 'en-sent'){ startEnSentRound(arg || 'E1'); return true; }
      if (kind === 'en-hw'){ if (EN_HW) { startEnHwRound(arg || null); return true; } return false; }
      if (kind === 'ma-unit'){ if (MA && MA.unitById(arg)) { startMathUnit(arg); return true; } return false; }
      if (kind === 'ko-diag'){ if (KO_DIAG) { koStartDiag(); return true; } return false; }
    } catch (e) {}
    return false;
  }

  /* ---------- 기록 탭 바인딩 ---------- */
  function dBindParentTools(box){
    if (!box) return;
    var i, arr, el;
    arr = box.querySelectorAll('[data-d-gate]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){
        var v = this.getAttribute('data-d-gate');
        if (v === '56'){ dUi.gateOpen = true; dUi.gateMsg = ''; renderRecords(); }
        else { dUi.gateMsg = '아직이에요. 다시 계산해 볼까요?'; renderRecords(); }
      };
    }
    arr = box.querySelectorAll('[data-d-kid]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){ dSwitchChild(this.getAttribute('data-d-kid')); };
    }
    el = box.querySelector('[data-d-kid-add]');
    if (el) el.onclick = function(){ dUi.panel = 'add'; dUi.formName = ''; dUi.formEmoji = ''; dUi.formErr = ''; dUi.msg = ''; renderRecords(); };
    el = box.querySelector('[data-d-kid-edit]');
    if (el) el.onclick = function(){
      var cs = dGetChildrenState(), cur = dCurChild(cs);
      dUi.panel = 'edit'; dUi.formName = cur.name; dUi.formEmoji = cur.emoji; dUi.formErr = ''; dUi.msg = '';
      renderRecords();
    };
    el = box.querySelector('[data-d-kid-del]');
    if (el) el.onclick = function(){ dUi.panel = 'del'; dUi.formErr = ''; dUi.msg = ''; renderRecords(); };
    el = box.querySelector('[data-d-kid-del-yes]');
    if (el) el.onclick = function(){
      var cs = dGetChildrenState(), cur = dCurChild(cs);
      if (cur.id === 'c1') return;
      var nm = cur.name;
      dDeleteChild(cur.id);
      dUi.panel = null; dUi.formErr = ''; dUi.formName = ''; dUi.formEmoji = '';
      dUi.msg = nm + '의 기록을 지웠어요.';
      dRefreshAll();
    };
    arr = box.querySelectorAll('[data-d-form-cancel]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){ dUi.panel = null; dUi.formErr = ''; renderRecords(); };
    }
    arr = box.querySelectorAll('[data-d-import-cancel]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){ dUi.pending = null; dUi.importErr = ''; renderRecords(); };
    }
    arr = box.querySelectorAll('[data-d-emoji]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){
        var inp = $('d-kid-name');
        if (inp) dUi.formName = (typeof inp.value === 'string') ? inp.value : (inp.getAttribute('value') || '');
        dUi.formEmoji = this.getAttribute('data-d-emoji');
        renderRecords();
      };
    }
    el = box.querySelector('[data-d-form-save]');
    if (el) el.onclick = function(){
      var inp = $('d-kid-name');
      var nm = inp ? ((typeof inp.value === 'string') ? inp.value : (inp.getAttribute('value') || '')) : '';
      var clean = dCleanName(nm);
      if (!clean){ dUi.formErr = '별명을 1~10글자로 적어 주세요.'; dUi.formName = nm; renderRecords(); return; }
      var cs = dGetChildrenState(), cur = dCurChild(cs);
      var em = dUi.formEmoji || (dUi.panel === 'edit' ? cur.emoji : (D_DEFAULT_EMOJI[dNextChildId(cs)] || '🐰'));
      if (dUi.panel === 'edit'){
        var oldName = cur.name;
        dRenameChild(cur.id, clean, em);
        dUi.msg = oldName + ' → ' + clean + ' 이름을 바꿨어요.';
        dUi.panel = null; dUi.formErr = ''; dUi.formName = ''; dUi.formEmoji = '';
        renderRecords();
      } else if (dUi.panel === 'add'){
        if (dAddChild(clean, em)){
          dUi.msg = clean + ' 프로필을 만들었어요. 이제 이 아이 기록으로 볼게요.';
          dUi.panel = null; dUi.formErr = ''; dUi.formName = ''; dUi.formEmoji = '';
          dRefreshAll();
        } else {
          dUi.formErr = '아이는 최대 4명까지 만들 수 있어요.';
          renderRecords();
        }
      }
    };
    el = box.querySelector('[data-d-lock]');
    if (el) el.onclick = function(){
      dUi.gateOpen = false; dUi.gateMsg = '';
      dResetTransientUi(); dUi.msg = ''; dUi.showCopy = false; dUi.copyJson = '';
      renderRecords();
    };
    arr = box.querySelectorAll('[data-d-link]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){ dRunDeepLink(this.getAttribute('data-d-link')); };
    }
    el = box.querySelector('[data-d-backup-dl]');
    if (el) el.onclick = function(){ dExportDownload(); };
    el = box.querySelector('[data-d-backup-copy]');
    if (el) el.onclick = function(){ dCopyBackup(); };
    el = box.querySelector('#d-backup-file');
    if (el) el.onchange = function(){
      var f = (this.files && this.files[0]) ? this.files[0] : null;
      if (!f) return;
      dImportReadFile(f);
    };
    arr = box.querySelectorAll('[data-d-import-mode]');
    for (i = 0; i < arr.length; i++){
      arr[i].onclick = function(){
        if (!dUi.pending) return;
        dUi.pending.mode = (this.getAttribute('data-d-import-mode') === 'overwrite') ? 'overwrite' : 'merge';
        renderRecords();
      };
    }
    el = box.querySelector('[data-d-import-apply]');
    if (el) el.onclick = function(){ dApplyImport(); };
  }

  // 테스트 하네스가 Phase D 기능을 읽기/호출할 수 있게 열어 둔다 (민감정보 없음)
  try {
    if (window.CWQ_TEST){
      window.CWQ_TEST.d = {
        getChildren: dGetChildrenState,
        addChild: dAddChild,
        renameChild: dRenameChild,
        deleteChild: dDeleteChild,
        childRawKeys: dChildRawKeys,
        switchChild: dSwitchChild,
        cycleChild: dCycleChild,
        weekly: dBuildWeekly,
        weakTop: dWeakTop,
        readProgress: dReadProgress,
        heartProgress: dHeartProgress,
        buildBackupObj: dBuildBackupObj,
        buildBackupJson: dBuildBackupJson,
        validateBackup: dValidateBackup,
        exportDownload: dExportDownload,
        copyBackup: dCopyBackup,
        applyImport: dApplyImport,
        runDeepLink: dRunDeepLink,
        enSkillLink: dEnSkillLink,
        ui: function(){ return dUi; },
        activeChild: function(){ return __activeChild; }
      };
    }
  } catch (e) {}
