  /* ======================================================================
     Phase D — 다자녀 저장소 라우팅 (맨 위에서 먼저 켠다)
     - 첫째(c1): 기존 키(cwq_*, cwen_*, cwma_*)를 접두사 없이 그대로 쓴다.
     - 둘째~넷째(c2~c4): cwq_c2_* · cwen_c2_* · cwma_c2_* 처럼 접두사가 붙는다.
     - 프로필 목록 cwq_children 은 접두사 없이 하나만 둔다(사용자가 추가/이름변경 할 때만 생김).
     - 모든 읽기/쓰기/삭제/열거는 sGet · sSet · sRemove · sKeys 하나를 거친다.
     - 페이지를 여는 것만으로는 어떤 키도 쓰지 않는다.
     ====================================================================== */
  var KEY_CHILDREN = 'cwq_children';
  var __RAW_LS = null;
  try { __RAW_LS = window.localStorage; } catch (e0) {}
  if (!__RAW_LS){
    __RAW_LS = (function(){
      var mem = {};
      return {
        get length(){ var n = 0; for (var k in mem) if (Object.prototype.hasOwnProperty.call(mem, k)) n++; return n; },
        key: function(i){ var ks = []; for (var k in mem) if (Object.prototype.hasOwnProperty.call(mem, k)) ks.push(k); return (i >= 0 && i < ks.length) ? ks[i] : null; },
        getItem: function(k){ return Object.prototype.hasOwnProperty.call(mem, k) ? mem[k] : null; },
        setItem: function(k, v){ mem[k] = String(v); },
        removeItem: function(k){ delete mem[k]; }
      };
    })();
  }
  var __activeChild = 'c1';
  function __childValidId(id){ return id === 'c1' || id === 'c2' || id === 'c3' || id === 'c4'; }
  function __childRealKey(k, id){
    if (!k || !id || id === 'c1' || k === KEY_CHILDREN) return k;
    if (k.indexOf('cwq_') === 0) return 'cwq_' + id + '_' + k.slice(4);
    if (k.indexOf('cwen_') === 0) return 'cwen_' + id + '_' + k.slice(5);
    if (k.indexOf('cwma_') === 0) return 'cwma_' + id + '_' + k.slice(5);
    return k;
  }
  function __childLogicalFrom(rk, id){
    if (!rk) return null;
    if (id === 'c1' || rk === KEY_CHILDREN) return rk;
    var p1 = 'cwq_' + id + '_', p2 = 'cwen_' + id + '_', p3 = 'cwma_' + id + '_';
    if (rk.indexOf(p1) === 0) return 'cwq_' + rk.slice(p1.length);
    if (rk.indexOf(p2) === 0) return 'cwen_' + rk.slice(p2.length);
    if (rk.indexOf(p3) === 0) return 'cwma_' + rk.slice(p3.length);
    return null;
  }
  var __sKeysCache = null;
  function sInvalidate(){ __sKeysCache = null; }
  function sGet(k){
    try { return __RAW_LS.getItem(__childRealKey(k, __activeChild)); } catch (e) { return null; }
  }
  function sSet(k, v){
    __RAW_LS.setItem(__childRealKey(k, __activeChild), String(v));
    __sKeysCache = null;
    return true;
  }
  function sRemove(k){
    try { __RAW_LS.removeItem(__childRealKey(k, __activeChild)); } catch (e) {}
    __sKeysCache = null;
  }
  function sKeys(){
    if (__sKeysCache) return __sKeysCache;
    var out = [];
    try {
      for (var i = 0; i < __RAW_LS.length; i++){
        var rk = __RAW_LS.key(i);
        if (!rk || rk === KEY_CHILDREN) continue;
        if (__activeChild === 'c1'){
          if (/^(?:cwq|cwen|cwma)_c[234]_/.test(rk)) continue;
          out.push(rk);
        } else {
          var lk = __childLogicalFrom(rk, __activeChild);
          if (lk !== null) out.push(lk);
        }
      }
    } catch (e) {}
    __sKeysCache = out;
    return out;
  }
  // 기존 코드와 Phase D 코드 모두 이 가벼운 래퍼를 통해 '지금 아이'의 저장소를 본다.
  var localStorage = {
    get length(){ return sKeys().length; },
    key: function(i){ var ks = sKeys(); return (i >= 0 && i < ks.length) ? ks[i] : null; },
    getItem: function(k){ return sGet(k); },
    setItem: function(k, v){ sSet(k, v); },
    removeItem: function(k){ sRemove(k); },
    clear: function(){ var ks = sKeys().slice(); for (var ci = 0; ci < ks.length; ci++) sRemove(ks[ci]); }
  };
  (function(){
    try {
      var raw = __RAW_LS.getItem(KEY_CHILDREN);
      var v = raw ? JSON.parse(raw) : null;
      if (v && typeof v === 'object' && __childValidId(v.active)) __activeChild = v.active;
    } catch (e) {}
  })();
