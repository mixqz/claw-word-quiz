# -*- coding: utf-8 -*-
"""전 과목 문제 패키지(한 판) 출제 로직 정량 감사 — v13 BEFORE / AFTER 공용.

개별 문항이 아니라 각 과목·놀이의 '한 판'을 실제 출제 함수로 반복 생성해
단조로움 지표를 측정한다. 같은 스크립트를 v13 변경 전(BEFORE)·후(AFTER)에
그대로 실행해 `--out` JSON 으로 저장하고 docs/question-package-audit-v13.md 의
표를 만든다. (테스트용 주입: 인라인 스크립트 끝에 감사용 함수 노출만 붙인다)

실행:
  python3 tools/audit_package_v13.py --out /tmp/pkg_before.json --label before
  python3 tools/audit_package_v13.py --out /tmp/pkg_after.json  --label after
"""
import argparse
import json
import os
import re
import statistics
import sys

import quickjs

_HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(_HERE) if os.path.exists(os.path.join(os.path.dirname(_HERE), 'index.html')) else os.path.join(_HERE, '..')

PINNED_NOW = 1798393000000   # 2026-12-28 02:00 KST 부근
ROUNDS = int(os.environ.get('PKG_AUDIT_ROUNDS', '30'))


def _read(name):
    return open(os.path.join(APP, name), encoding='utf-8').read()


HTML = _read('index.html')
MOCKDOM = _read('tools/mockdom.js') if os.path.exists(os.path.join(APP, 'tools', 'mockdom.js')) else _read('mockdom.js')

body_start = HTML.index('<body>') + len('<body>')
body_end = HTML.index('<script', body_start)
BODY = HTML[body_start:body_end]
inline_scripts = re.findall(r'<script>(.*?)</script>', HTML, re.S)
assert len(inline_scripts) == 1
INLINE = inline_scripts[0]
SCRIPT_SRCS = re.findall(r'<script src="([^"]+)"></script>', HTML)

AUDIT_EXPORT = r'''
  try {
    window.__CWQ_AUDIT__ = {
      state: state,
      startLevel: startLevel,
      startCat: startCat,
      startMathUnit: startMathUnit,
      startMathDaily: startMathDaily,
      startEnPathRound: startEnPathRound,
      startEnHwRound: startEnHwRound,
      startEnHwGroup: startEnHwGroup,
      startEnPicPath: startEnPicPath,
      startEnGpcRound: startEnGpcRound,
      startEnWordRound: startEnWordRound,
      startEnSentRound: startEnSentRound,
      koDictPickRound: koDictPickRound,
      koVocabPickRound: koVocabPickRound,
      enPicQs: enPicQs,
      enGpcQs: enGpcQs,
      enWordQs: enWordQs,
      enSentQs: enSentQs,
      enMakeHwQuestion: enMakeHwQuestion,
      koSyllableCount: koSyllableCount,
      cwqMathVariant: (typeof cwqMathVariant !== 'undefined') ? cwqMathVariant : null,
      cwqMathFmtPlan: (typeof cwqMathFmtPlan !== 'undefined') ? cwqMathFmtPlan : null,
      cwqMathCalc: (typeof cwqMathCalc !== 'undefined') ? cwqMathCalc : null,
      KO_READ: (typeof KO_READ !== 'undefined') ? KO_READ : null,
      KO_VOCAB: (typeof KO_VOCAB !== 'undefined') ? KO_VOCAB : null,
      EN_PIC: (typeof EN_PIC !== 'undefined') ? EN_PIC : null,
      resetRecent: function(){ if (window.cwqRecentReset) window.cwqRecentReset(); }
    };
  } catch (e) {}
'''
INLINE_AUDIT = INLINE.rstrip()
assert INLINE_AUDIT.endswith('})();')
INLINE_AUDIT = INLINE_AUDIT[:-len('})();')] + AUDIT_EXPORT + '\n})();'

STUBS = r'''
var __TIMERS__ = [];
setTimeout = function(fn, ms){ __TIMERS__.push({ fn: fn, ms: ms, dead: false, ran: false }); return __TIMERS__.length; };
clearTimeout = function(id){ if (id && __TIMERS__[id - 1]) __TIMERS__[id - 1].dead = true; };
var __SFX__ = { osc: [], created: 0 };
window.AudioContext = function(){
  var self = this; this.state = 'suspended'; this.currentTime = 0; this.destination = {};
  this.resume = function(){ self.state = 'running'; return { then: function(){} }; };
  this.createOscillator = function(){ return { type: 'sine', frequency: { value: 0 }, connect: function(){}, start: function(){}, stop: function(){} }; };
  this.createGain = function(){ return { gain: { value: 1, setValueAtTime: function(){}, linearRampToValueAtTime: function(){}, exponentialRampToValueAtTime: function(){} }, connect: function(){} }; };
  __SFX__.created++;
};
'''


def load_data_scripts():
    out = []
    for f in SCRIPT_SRCS:
        # 데이터 스크립트만 미리 실행한다(엔진 2종은 인라인보다 먼저 — 테스트 하네스와 동일 순서)
        out.append(_read(f))
    return out


class Page:
    def __init__(self, seed=None):
        self.ctx = quickjs.Context()
        self.ctx.eval('var __SEED__ = ' + json.dumps(seed or {}, ensure_ascii=False) + ';')
        self.ctx.eval(MOCKDOM)
        self.ctx.eval('__loadBody(' + json.dumps(BODY) + ');')
        self.ctx.eval(STUBS)
        self.ctx.eval('Date.now = function(){ return %d; };' % PINNED_NOW)
        for s in load_data_scripts():
            self.ctx.eval(s)
        self.ctx.eval(INLINE_AUDIT)
        self.ctx.eval("if (!window.CWQ_EN_AUDIO_PIC) window.CWQ_EN_AUDIO_PIC = { easy: { map: {} }, mid: { map: {} }, hard: { map: {} } };")
        self.ctx.eval(JS_HELPERS)

    def js(self, code):
        return self.ctx.eval(code)

    def jsj(self, code):
        return json.loads(self.js('JSON.stringify(' + code + ')'))


JS_HELPERS = r'''
function __seedRandom(seed){
  var a = seed >>> 0;
  Math.random = function(){
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    var t = Math.imul ? Math.imul(a ^ (a >>> 15), 1 | a) : ((a ^ (a >>> 15)) * (1 | a));
    t = (t + (Math.imul ? Math.imul(t ^ (t >>> 7), 61 | t) : ((t ^ (t >>> 7)) * (61 | t)))) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function __A(){ return window.__CWQ_AUDIT__; }
var __SEED_N = 1;
function __nextSeed(){ __SEED_N = (__SEED_N * 1103515245 + 12345) >>> 0; return __SEED_N % 2147483647; }
function __resetRecent(){ try { if (window.cwqRecentReset) window.cwqRecentReset(); } catch(e){} }

/* ---------- 국어 맞춤법 ---------- */
function __simKoSpell(level, rounds){
  __seedRandom(4242 + level.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    A.state.round = null;
    A.startLevel(level);
    var qs = A.state.round.qs;
    out.push(qs.map(function(it){
      var q = it.q;
      return { id: q.id, cat: q.cat, answer: q.answer, wrong: q.wrong, slot: it.choices.indexOf(q.answer),
               cardType: q.cardType, rule: q.rule, tip: q.tip, bonus: !!it.bonus };
    }));
  }
  A.state.round = null;
  return out;
}

/* ---------- 국어 받아쓰기 ---------- */
function __simKoDict(tier, rounds){
  __seedRandom(5151 + tier.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    var list = A.koDictPickRound(tier);
    out.push(list.map(function(it){
      var q = it.q;
      var ans = String(q.answer || '');
      var syl = 0;
      for (var i = 0; i < ans.length; i++) if (ans.charCodeAt(i) >= 0xAC00 && ans.charCodeAt(i) <= 0xD7A3) syl++;
      return { id: q.id, cat: q.cat, answer: ans, syl: syl, hasAudio: !!it.hasAudio, cardType: q.cardType, bonus: !!it.bonus };
    }));
  }
  return out;
}

/* ---------- 국어 어휘 관계 ---------- */
function __simKoVocab(tier, rounds){
  __seedRandom(6262 + tier.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    var qs = A.koVocabPickRound(null, tier);
    out.push(qs.map(function(it){
      var v = it.item;
      return { id: v.id, rel: v.rel, level: v.level, answer: v.answer, slot: v.choices.indexOf(v.answer),
               nChoices: v.choices.length, bonus: !!it.bonus };
    }));
  }
  return out;
}

function __simKoRead(){
  var A = __A(), R = A.KO_READ;
  var rows = [];
  for (var i = 0; i < R.passages.length; i++){
    var p = R.passages[i];
    rows.push({ id: p.id, level: p.level, title: p.title, nSent: p.sentences.length,
                qSlot: p.question.choices.indexOf(p.question.answer), nChoices: p.question.choices.length });
  }
  return rows;
}

/* ---------- 수학 ---------- */
function __simMathUnit(unitId, diff, rounds){
  __seedRandom(7373 + unitId.length + diff);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    A.state.maRound = null;
    A.startMathUnit(unitId, diff);
    var qs = A.state.maRound.qs;
    out.push(qs.map(function(it){
      var q = it.q;
      var slot = -1;
      for (var i = 0; i < q.choices.length; i++) if (String(q.choices[i]) === String(q.answer)) { slot = i; break; }
      return { unit: q.unit, skill: q.skill, prompt: q.prompt, answer: q.answer, choices: q.choices.map(String),
               slot: slot, visual: q.manip && ['clock','ruler','graph'].indexOf(q.manip.type)>=0 ? JSON.stringify(q.manip) : '', manipType: (q.manip && q.manip.type) ? q.manip.type : null,
               fmt: (q.fmt || 'calc'), seed: q.seed };
    }));
  }
  A.state.maRound = null;
  return out;
}
function __simMathMix(tier, rounds){
  __seedRandom(7474 + tier.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    A.state.maRound = null;
    A.startMathDaily(tier);
    var qs = A.state.maRound.qs;
    out.push(qs.map(function(it){
      var q = it.q;
      var slot = -1;
      for (var i = 0; i < q.choices.length; i++) if (String(q.choices[i]) === String(q.answer)) { slot = i; break; }
      return { unit: q.unit, skill: q.skill, prompt: q.prompt, answer: q.answer, choices: q.choices.map(String),
               slot: slot, visual: q.manip && ['clock','ruler','graph'].indexOf(q.manip.type)>=0 ? JSON.stringify(q.manip) : '', manipType: (q.manip && q.manip.type) ? q.manip.type : null, fmt: (q.fmt || 'calc') };
    }));
  }
  A.state.maRound = null;
  return out;
}

/* ---------- 영어 그림 낱말 300 ---------- */
function __simEnPic(tier, rounds){
  __seedRandom(8383 + tier.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    var qs = A.enPicQs(tier);
    out.push(qs.map(function(q){
      var koomap = {};
      for (var i = 0; i < q.choices.length; i++){ /* ko 는 아래에서 따로 붙인다 */ }
      return { word: q.word, ko: q.ko, topic: q.topic || '', first: String(q.word).charAt(0),
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), answer: q.answer, tier: q.tier, bonus: !!q.bonus };
    }));
  }
  return out;
}
function __simEnGpc(stageId, rounds){
  __seedRandom(8484 + stageId.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    var qs = A.enGpcQs(stageId);
    out.push(qs.map(function(q){
      return { stage: q.stage, letter: q.letter, skill: q.skill, pkey: q.pkey || '', answer: q.answer,
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), bonus: !!q.bonus };
    }));
  }
  return out;
}
function __simEnGpcMix(tier, rounds){
  __seedRandom(8585 + tier.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    A.state.enRound = null;
    A.startEnPathRound('gpc', tier);
    var qs = A.state.enRound.qs;
    out.push(qs.map(function(q){
      return { stage: q.stage, letter: q.letter, skill: q.skill, pkey: q.pkey || '', answer: q.answer,
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), bonus: !!q.bonus };
    }));
  }
  A.state.enRound = null;
  return out;
}
function __simEnWord(stageId, rounds){
  __seedRandom(8686 + stageId.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    var qs = A.enWordQs(stageId);
    out.push(qs.map(function(q){
      return { stage: q.stage, pairId: q.pairId, skill: q.skill, answer: q.answer,
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), bonus: !!q.bonus };
    }));
  }
  return out;
}
function __simEnSent(stageId, rounds){
  __seedRandom(8787 + stageId.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    var qs = A.enSentQs(stageId);
    out.push(qs.map(function(q){
      return { stage: q.stage, sid: q.sid, skill: q.skill, answer: q.answer,
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), bonus: !!q.bonus };
    }));
  }
  return out;
}
function __simEnHw(levelId, rounds){
  __seedRandom(8888 + String(levelId).length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    A.state.enRound = null;
    A.startEnHwRound(levelId);
    var qs = A.state.enRound.qs;
    out.push(qs.map(function(q){
      return { target: q.target, level: q.level, answer: q.answer,
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), bonus: !!q.bonus };
    }));
  }
  A.state.enRound = null;
  return out;
}
function __simEnHwGroup(tier, rounds){
  __seedRandom(8989 + tier.length);
  __resetRecent();
  var A = __A(), out = [];
  for (var r = 0; r < rounds; r++){
    A.state.enRound = null;
    A.startEnHwGroup(tier);
    var qs = A.state.enRound.qs;
    out.push(qs.map(function(q){
      return { target: q.target, level: q.level, answer: q.answer,
               choices: q.choices.slice(), slot: q.choices.indexOf(q.answer), bonus: !!q.bonus };
    }));
  }
  A.state.enRound = null;
  return out;
}

/* ---------- 놀이 10종 (시드 고정, start 경로로 최근 버퍼까지 반영) ---------- */
var __PLAY_RECENT_KEEP = { shadow: 2, shape: 1, pattern: 1, story: 1, safety: 1, color: 1, size: 1, memory: 2, count: 1, same: 2 };
function __simPlay(gameId, tier, rounds){
  __seedRandom(9090 + gameId.length + tier.length);
  __resetRecent();
  var T = window.CWQ_TODDLER_ENGINE, P = window.CWQ_PLAY_ENGINE;
  var isToddler = !!(T && T.hasGame && T.hasGame(gameId));
  var eng = isToddler ? T : P;
  var scope = 'play-' + gameId + '-' + tier;
  var keep = __PLAY_RECENT_KEEP[gameId] || 1;
  var out = [];
  for (var r = 0; r < rounds; r++){
    var seed = (1000003 + r * 7919 + gameId.charCodeAt(0) * 31 + tier.length * 17) >>> 0;
    var opts = { };
    try {
      if (window.cwqRecentGet) opts.recent = window.cwqRecentGet(scope, keep);
      if (window.cwqRecentLast) opts.prevLast = window.cwqRecentLast(scope);
    } catch (e) {}
    var round = null;
    try {
      round = eng.buildRound(gameId, tier, seed, opts);
    } catch (e) { round = null; }
    if (!round){ try { round = eng.buildRound(gameId, tier, seed); } catch (e2) { round = null; } }
    if (!round) { out.push([]); continue; }
    var qs = round.qs;
    if (gameId === 'color'){
      out.push(qs.map(function(q){ return { target: q.target.id, kind: (q.choices[0] && q.choices[0].kind) || '', answerIndex: q.answerIndex, answerIndexes: q.answerIndexes.slice(), layout: q.layout || '' }; }));
    } else if (gameId === 'size'){
      out.push(qs.map(function(q){ return { variantId: q.variantId, kind: q.kind, prompt: q.prompt, ask: q.ask, answerIndex: q.answerIndex }; }));
    } else if (gameId === 'memory'){
      out.push(qs.map(function(q){ return { pairId: q.pairId, topic: q.item.topic }; }));
    } else if (gameId === 'count'){
      out.push(qs.map(function(q){ return { n: q.n, kind: q.kind, answerIndex: q.answerIndex, layout: q.layout || 'grid' }; }));
    } else if (gameId === 'same'){
      out.push(qs.map(function(q){ return { mode: q.mode, item: (q.mode === 'twin' ? q.target.id : q.answerItem.id), topic: (q.mode === 'twin' ? q.target.topic : q.answerItem.topic), answerIndex: q.answerIndex }; }));
    } else if (gameId === 'shadow'){
      out.push(qs.map(function(q){ return { id: q.target.id, topic: q.target.topic, answerIndex: q.answerIndex, transform: q.transform ? (q.transform.flip ? 'flip' : (q.transform.rot ? 'rot' : 'none')) : 'none' }; }));
    } else if (gameId === 'shape'){
      out.push(qs.map(function(q){ return { id: q.puzzleId, type: q.type, answerIndex: q.answerIndex, choices: (q.choices ? q.choices.length : 0) }; }));
    } else if (gameId === 'pattern'){
      out.push(qs.map(function(q){ return { variantId: q.variantId, kind: q.variantKind, answerIndex: q.answerIndex, blankIndex: q.blankIndex, len: (q.full ? q.full.length : 0) }; }));
    } else if (gameId === 'story'){
      out.push(qs.map(function(q){ return { id: q.storyId, title: q.title, order: q.cuts.map(function(c){ return c.trueOrder; }) }; }));
    } else if (gameId === 'safety'){
      out.push(qs.map(function(q){ return { id: q.safetyId, cat: q.cat, answer: q.answer }; }));
    } else {
      out.push([]);
    }
    // 다음 판(retry)을 위해 최근 목록 갱신 — start() 와 같은 키 규칙(engine.recentKeys)
    try {
      var keys = (eng.recentKeys ? eng.recentKeys(gameId, round) : []);
      if (window.cwqRecentPush && keys && keys.length) window.cwqRecentPush(scope, keys);
    } catch (e3) {}
  }
  return out;
}
'''


def _pct(x):
    return round(x * 100.0, 1)


def _meta_of_round(rounds, key_fn, slot_fn=None, retry_id_fn=None, slot_filter=None):
    """rounds: list of list of dicts. Returns generic metrics."""
    total_q = 0
    adj_total = 0
    adj_same = 0
    distinct_total = 0
    for r in rounds:
        total_q += len(r)
        keys = [key_fn(q) for q in r]
        distinct_total += len(set(keys))
        for i in range(1, len(keys)):
            adj_total += 1
            if keys[i] == keys[i - 1]:
                adj_same += 1
    # slot 3-streak rounds
    slot_bad = 0
    slot_adj_total = 0
    slot_adj_same = 0
    if slot_fn:
        for r in rounds:
            slots = [slot_fn(q) for q in r if slot_filter is None or slot_filter(q)]
            run = 1
            bad = False
            for i in range(1, len(slots)):
                slot_adj_total += 1
                if slots[i] == slots[i - 1]:
                    slot_adj_same += 1
                    run += 1
                    if run >= 3:
                        bad = True
                else:
                    run = 1
            if bad:
                slot_bad += 1
    # retry overlap consecutive rounds
    retry_num = 0
    retry_den = 0
    if retry_id_fn:
        for i in range(1, len(rounds)):
            prev = [retry_id_fn(q) for q in rounds[i - 1]]
            cur = [retry_id_fn(q) for q in rounds[i]]
            prevset = set(prev)
            retry_num += sum(1 for x in cur if x in prevset)
            retry_den += len(cur)
    nr = len(rounds) or 1
    return {
        'rounds': len(rounds),
        'questions': total_q,
        'consec_same_key_pct': _pct(adj_same / adj_total) if adj_total else 0.0,
        'distinct_keys_per_round': round(distinct_total / nr, 2),
        'slot3_streak_round_pct': _pct(slot_bad / nr),
        'slot_adjacent_same_pct': _pct(slot_adj_same / slot_adj_total) if slot_adj_total else 0.0,
        'retry_overlap_pct': _pct(retry_num / retry_den) if retry_den else 0.0,
    }


def measure(page):
    """전 도메인 시뮬레이션 → BEFORE/AFTER 같은 구조의 지표 dict."""
    p = page
    out = {}

    # ---------- 국어 ----------
    ko_spell = {}
    for lv in ('easy', 'medium', 'hard'):
        rounds = p.jsj('__simKoSpell(%s, %d)' % (json.dumps(lv), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['cat'], lambda q: q['slot'], lambda q: q['id'])
        # extra: 받침/어미 분포 — answer/wrong ending char changed?
        ends = {}
        for r in rounds:
            for q in r:
                key = q['answer'][-1:]
                ends[key] = ends.get(key, 0) + 1
        m['top_answer_endings'] = sorted(ends.items(), key=lambda kv: -kv[1])[:5]
        m['tip_empty'] = sum(1 for r in rounds for q in r if not (q.get('tip') or '').strip())
        m['bonus_rounds_pct'] = _pct(sum(1 for r in rounds if r and r[-1].get('bonus')) / max(1, len(rounds)))
        ko_spell[lv] = m
    out['ko_spell'] = ko_spell

    ko_dict = {}
    for tier in ('easy', 'mid', 'hard'):
        rounds = p.jsj('__simKoDict(%s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: str(q['syl']), lambda q: 0, lambda q: q['id'])
        m['distinct-cat'] = round(sum(len(set(q['cat'] for q in r)) for r in rounds) / max(1, len(rounds)), 2)
        m['cat_consec_pct'] = _pct(sum(1 for r in rounds for i in range(1, len(r)) if r[i]['cat'] == r[i-1]['cat']) / max(1, sum(max(0, len(r) - 1) for r in rounds)))
        m['audioless_pct'] = _pct(sum(1 for r in rounds for q in r if not q['hasAudio']) / max(1, sum(len(r) for r in rounds)))
        ko_dict[tier] = m
    out['ko_dict'] = ko_dict

    ko_vocab = {}
    for tier in ('easy', 'medium', 'hard'):
        rounds = p.jsj('__simKoVocab(%s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['rel'], lambda q: q['slot'], lambda q: q['id'])
        # rel counts per round spread
        m['rel_minmax_avg'] = round(statistics.mean([max(sum(1 for q in r if q['rel'] == k) for k in ('antonym', 'synonym', 'category')) - min(sum(1 for q in r if q['rel'] == k) for k in ('antonym', 'synonym', 'category')) for r in rounds]), 2)
        ko_vocab[tier] = m
    out['ko_vocab'] = ko_vocab

    read_rows = p.jsj('__simKoRead()')
    lv_counts = {}
    for row in read_rows:
        lv_counts[row['level']] = lv_counts.get(row['level'], 0) + 1
    adj_same_lv = sum(1 for i in range(1, len(read_rows)) if read_rows[i]['level'] == read_rows[i-1]['level'])
    out['ko_read'] = {
        'passages': len(read_rows),
        'levels': lv_counts,
        'static_order': True,
        'adjacent_same_level_pct': _pct(adj_same_lv / max(1, len(read_rows) - 1)),
        'slot_dist': _slot_dist([r['qSlot'] for r in read_rows], 3),
    }

    # ---------- 수학 ----------
    units = p.jsj('(window.CWM_UNITS.units || []).map(function(u){ return {id:u.id, title:u.title, skills:u.skills.length, bands:u.bands}; })')
    math_units = {}
    all_math_rounds = []
    for u in units:
        uid = u['id']
        by_diff = {}
        for d in (1, 2, 3):
            # 26단원 × 3난이도 × 30판 = 부담이 커서 단원당 난이도 10판(기본 측정) — PKG_AUDIT_ROUNDS 로 조절
            nr = max(6, ROUNDS // 3) if ROUNDS >= 30 else ROUNDS
            rounds = p.jsj('__simMathUnit(%s, %d, %d)' % (json.dumps(uid), d, nr))
            m = _meta_of_round(rounds, lambda q: q['skill'], lambda q: q['slot'],
                               lambda q: re.sub(r'\s+', '', str(q['prompt'])) + '=>' + str(q['answer']) + q.get('visual',''),
                               slot_filter=lambda q: q['unit'] != 'm_compare10')
            for r in rounds:
                for q in r:
                    if q['unit'] == 'm_compare10':
                        assert q['choices'] == ['왼쪽','오른쪽'], q
            # duplicate prompts in same round
            dup_prompt_rounds = 0
            dup_answer_rounds = 0
            consec_same_op = 0
            consec_same_op_den = 0
            trivial = 0
            fmt_counts = {}
            expr_round_dup = 0
            for r in rounds:
                prompts = [re.sub(r'\s+', '', str(q['prompt']))+q.get('visual','') for q in r]
                if len(prompts) != len(set(prompts)):
                    dup_prompt_rounds += 1
                ans = [str(q['answer']) for q in r]
                if len(ans) != len(set(ans)):
                    dup_answer_rounds += 1
                # operator & operand pair
                ops = []
                pairs = []
                for q in r:
                    op = _extract_op(q['prompt'])
                    ops.append(op)
                    pairs.append(_extract_operands(q['prompt']))
                    if _is_trivial(q['prompt']) and q.get('skill')!='mul.01':
                        trivial += 1
                    f = _fmt_of(q)
                    fmt_counts[f] = fmt_counts.get(f, 0) + 1
                for i in range(1, len(ops)):
                    consec_same_op_den += 1
                    if ops[i] == ops[i-1] and ops[i] is not None:
                        consec_same_op += 1
                # same operand pair repeated within round (including swapped? keep exact)
                seen = {}
                rep = False
                for pr in pairs:
                    if pr is None: continue
                    if pr in seen:
                        rep = True
                    seen[pr] = 1
                if rep:
                    expr_round_dup += 1
            nr2 = len(rounds) or 1
            m['dup_prompt_round_pct'] = _pct(dup_prompt_rounds / nr2)
            m['dup_answer_round_pct'] = _pct(dup_answer_rounds / nr2)
            m['dup_operand_pair_round_pct'] = _pct(expr_round_dup / nr2)
            m['consec_same_op_pct'] = _pct(consec_same_op / consec_same_op_den) if consec_same_op_den else 0.0
            m['trivial_pct'] = _pct(trivial / max(1, sum(len(r) for r in rounds)))
            m['formats'] = {k: _pct(v / max(1, sum(fmt_counts.values()))) for k, v in sorted(fmt_counts.items(), key=lambda kv: -kv[1])}
            m['manip_types'] = sorted(set(str(q['manipType']) for r in rounds for q in r))
            by_diff[str(d)] = m
            all_math_rounds.append(rounds)
        math_units[uid] = by_diff
    # aggregate across all units (diff 2)
    agg_rounds = []
    for uid in math_units:
        pass
    out['math_units'] = math_units

    math_mix = {}
    for tier in ('easy', 'mid', 'hard'):
        rounds = p.jsj('__simMathMix(%s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['unit'], lambda q: q['slot'],
                           lambda q: re.sub(r'\s+', '', str(q['prompt'])) + '=>' + str(q['answer']) + q.get('visual',''),
                               slot_filter=lambda q: q['unit'] != 'm_compare10')
        for r in rounds:
            for q in r:
                if q['unit'] == 'm_compare10':
                    assert q['choices'] == ['왼쪽','오른쪽'], q
        m['dup_prompt_round_pct'] = _pct(sum(1 for r in rounds if len(set(re.sub(r'\s+','',str(q['prompt']))+q.get('visual','') for q in r)) != len(r)) / max(1, len(rounds)))
        fm = {}
        for r in rounds:
            for q in r:
                f = _fmt_of(q); fm[f] = fm.get(f, 0) + 1
        tot = sum(fm.values()) or 1
        m['formats'] = {k: _pct(v / tot) for k, v in sorted(fm.items(), key=lambda kv: -kv[1])}
        math_mix[tier] = m
    out['math_mix'] = math_mix

    # ---------- 영어 ----------
    en_pic = {}
    # ko map for choices
    pic_items = p.jsj('(window.CWQ_EN_PIC.items || []).map(function(x){ return {w:x.w, ko:x.ko, topic:x.topic}; })')
    ko_by_w = {x['w']: x['ko'] for x in pic_items}
    topic_by_w = {x['w']: x['topic'] for x in pic_items}
    for tier in ('easy', 'mid', 'hard'):
        rounds = p.jsj('__simEnPic(%s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['topic'], lambda q: q['slot'], lambda q: q['word'])
        # primary topic balanced (distinct topics per round)
        # first letter concentration within round
        fl = [len(set(q['first'] for q in r)) for r in rounds]
        m['distinct_first_letters_per_round'] = round(statistics.mean(fl), 2) if fl else 0
        m['max_same_first_per_round'] = round(statistics.mean([max(sum(1 for q in r if q['first'] == c) for c in set(q['first'] for q in r)) for r in rounds]), 2)
        # duplicate Korean meaning among choices/target in same question
        ko_dup_q = 0
        ko_dup_round = 0
        for r in rounds:
            allko = []
            for q in r:
                kos = [ko_by_w.get(w, '') for w in q['choices']]
                if len(kos) != len(set(kos)):
                    ko_dup_q += 1
                allko.extend(kos)
            if len(allko) != len(set(allko)):
                ko_dup_round += 1
        m['choice_ko_dup_q_pct'] = _pct(ko_dup_q / max(1, sum(len(r) for r in rounds)))
        m['round_ko_dup_pct'] = _pct(ko_dup_round / max(1, len(rounds)))
        en_pic[tier] = m
    out['en_pic'] = en_pic

    en_gpc_stage = {}
    for sid in ('E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        rounds = p.jsj('__simEnGpc(%s, %d)' % (json.dumps(sid), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['skill'], lambda q: q['slot'], lambda q: q['letter'])
        m['round_size'] = statistics.mean([len(r) for r in rounds]) if rounds else 0
        en_gpc_stage[sid] = m
    out['en_gpc_stage'] = en_gpc_stage

    en_gpc_mix = {}
    for tier in ('easy', 'mid', 'hard'):
        rounds = p.jsj('__simEnGpcMix(%s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['stage'], lambda q: q['slot'],
                           lambda q: str(q['stage']) + ':' + str(q['letter']))
        m['distinct_skills_per_round'] = round(statistics.mean([len(set(q['skill'] for q in r)) for r in rounds]), 2) if rounds else 0
        en_gpc_mix[tier] = m
    out['en_gpc_mix'] = en_gpc_mix

    en_word = {}
    for sid in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        rounds = p.jsj('__simEnWord(%s, %d)' % (json.dumps(sid), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['skill'], lambda q: q['slot'], lambda q: q['pairId'])
        m['round_size'] = statistics.mean([len(r) for r in rounds]) if rounds else 0
        m['distinct_skills_per_round'] = round(statistics.mean([len(set(q['skill'] for q in r)) for r in rounds]), 2) if rounds else 0
        en_word[sid] = m
    out['en_word'] = en_word

    en_sent = {}
    for sid in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6'):
        rounds = p.jsj('__simEnSent(%s, %d)' % (json.dumps(sid), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['skill'], lambda q: q['slot'], lambda q: q['sid'])
        m['round_size'] = statistics.mean([len(r) for r in rounds]) if rounds else 0
        en_sent[sid] = m
    out['en_sent'] = en_sent

    en_hw = {}
    for lv in (None, 'pre', 'primer', 'g1', 'g2', 'g3'):
        rounds = p.jsj('__simEnHw(%s, %d)' % (json.dumps(lv), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['level'], lambda q: q['slot'], lambda q: q['target'])
        m['distinct_levels_per_round'] = round(statistics.mean([len(set(q['level'] for q in r)) for r in rounds]), 2) if rounds else 0
        m['len_consec_pct'] = _meta_of_round(rounds, lambda q: str(len(str(q['target']))), None, None)['consec_same_key_pct']
        m['first_consec_pct'] = _meta_of_round(rounds, lambda q: str(q['target'])[:1], None, None)['consec_same_key_pct']
        m['distinct_lens_per_round'] = round(statistics.mean([len(set(len(str(q['target'])) for q in r)) for r in rounds]), 2) if rounds else 0
        en_hw[str(lv)] = m
    out['en_hw'] = en_hw

    # ---------- 놀이 10종 ----------
    play = {}
    for tier in ('easy', 'mid', 'hard'):
        rounds = p.jsj('__simPlay("color", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['target'], lambda q: q['answerIndex'], lambda q: q['target'])
        m['distinct_kinds_per_round'] = round(statistics.mean([len(set(q['kind'] for q in r)) for r in rounds]), 2) if rounds else 0
        play['color_' + tier] = m

        rounds = p.jsj('__simPlay("size", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['kind'], lambda q: q['answerIndex'], lambda q: q['variantId'])
        m['ask_consec_pct'] = _pct(sum(1 for r in rounds for i in range(1, len(r)) if r[i]['ask'] == r[i-1]['ask']) / max(1, sum(max(0, len(r) - 1) for r in rounds)))
        m['distinct_asks_per_round'] = round(statistics.mean([len(set(q['ask'] for q in r)) for r in rounds]), 2) if rounds else 0
        play['size_' + tier] = m

        rounds = p.jsj('__simPlay("memory", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['topic'], None, lambda q: q['pairId'])
        m['consec_same_key_pct'] = 0.0  # memory is a board, not a sequence
        play['memory_' + tier] = m

        rounds = p.jsj('__simPlay("count", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: str(q['n']), lambda q: q['answerIndex'], lambda q: str(q['n']) + ':' + q['kind'])
        m['kind_consec_pct'] = _pct(sum(1 for r in rounds for i in range(1, len(r)) if r[i]['kind'] == r[i-1]['kind']) / max(1, sum(max(0, len(r) - 1) for r in rounds)))
        m['distinct_kinds_per_round'] = round(statistics.mean([len(set(q['kind'] for q in r)) for r in rounds]), 2) if rounds else 0
        m['distinct_layouts_per_round'] = round(statistics.mean([len(set(q['layout'] for q in r)) for r in rounds]), 2) if rounds else 0
        play['count_' + tier] = m

        rounds = p.jsj('__simPlay("same", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['mode'], lambda q: q['answerIndex'], lambda q: q['mode'] + ':' + q['item'])
        m['item_consec_pct'] = _pct(sum(1 for r in rounds for i in range(1, len(r)) if r[i]['item'] == r[i-1]['item']) / max(1, sum(max(0, len(r) - 1) for r in rounds)))
        play['same_' + tier] = m

        rounds = p.jsj('__simPlay("shadow", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['topic'], lambda q: q['answerIndex'], lambda q: q['id'])
        m['distinct_topics_per_round'] = round(statistics.mean([len(set(q['topic'] for q in r)) for r in rounds]), 2) if rounds else 0
        tr = [q['transform'] for r in rounds for q in r]
        m['transform_dist'] = {k: _pct(tr.count(k) / max(1, len(tr))) for k in ('none', 'flip', 'rot')}
        play['shadow_' + tier] = m

        rounds = p.jsj('__simPlay("shape", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['type'], lambda q: q['answerIndex'], lambda q: q['id'])
        m['all3_types_round_pct'] = _pct(sum(1 for r in rounds if len(set(q['type'] for q in r)) >= 3) / max(1, len(rounds)))
        m['distinct_types_per_round'] = round(statistics.mean([len(set(q['type'] for q in r)) for r in rounds]), 2) if rounds else 0
        play['shape_' + tier] = m

        rounds = p.jsj('__simPlay("pattern", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['kind'], lambda q: q['answerIndex'], lambda q: q['variantId'])
        m['distinct_variants_per_round'] = round(statistics.mean([len(set(q['variantId'] for q in r)) for r in rounds]), 2) if rounds else 0
        m['mid_blank_pct'] = _pct(sum(1 for r in rounds for q in r if q['blankIndex'] < q['len'] - 1) / max(1, sum(len(r) for r in rounds)))
        play['pattern_' + tier] = m

        rounds = p.jsj('__simPlay("story", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['id'], None, lambda q: q['id'])
        # first story same as previous last story?
        m['boundary_same_pct'] = _pct(sum(1 for i in range(1, len(rounds)) if rounds[i] and rounds[i-1] and rounds[i][0]['id'] == rounds[i-1][-1]['id']) / max(1, len(rounds) - 1))
        play['story_' + tier] = m

        rounds = p.jsj('__simPlay("safety", %s, %d)' % (json.dumps(tier), ROUNDS))
        m = _meta_of_round(rounds, lambda q: q['cat'], None, lambda q: q['id'])
        biased = 0
        ocounts = []
        for r in rounds:
            oc = sum(1 for q in r if q['answer'] == 'O')
            ocounts.append(oc)
            if oc == 0 or oc >= 7:
                biased += 1
        m['ox_bias_pct'] = _pct(biased / max(1, len(rounds)))
        m['o_count_avg'] = round(statistics.mean(ocounts), 2) if ocounts else 0
        m['o_count_min'] = min(ocounts) if ocounts else 0
        m['o_count_max'] = max(ocounts) if ocounts else 0
        m['balanced_3to5_pct'] = _pct(sum(1 for oc in ocounts if 3 <= oc <= 5) / max(1, len(ocounts)))
        m['distinct_cats_per_round'] = round(statistics.mean([len(set(q['cat'] for q in r)) for r in rounds]), 2) if rounds else 0
        play['safety_' + tier] = m
        play['safety_' + tier]['answer_consec_pct'] = _meta_of_round(rounds, lambda q: q['answer'], None, None)['consec_same_key_pct']

    out['play'] = play
    return out


def _slot_dist(slots, n):
    d = {}
    for s in slots:
        d[str(s)] = d.get(str(s), 0) + 1
    return d


def _extract_op(prompt):
    p = str(prompt)
    for op in ('+', '−', '-', '×', '÷', '='):
        if op in p and op not in ('=',):
            return 'x' if op == '×' else ('/' if op == '÷' else ('+' if op == '+' else '-'))
    return None


def _extract_operands(prompt):
    p = str(prompt)
    m = re.search(r'(\d+)\s*([+−\-×÷])\s*(\d+)', p)
    if not m:
        return None
    return (int(m.group(1)), m.group(2), int(m.group(3)))


def _is_trivial(prompt):
    p = str(prompt)
    m = re.match(r'^\s*0\s*([+×])\s*(0|\d+)\s*=\s*\?', p)
    if m:
        return True
    m = re.match(r'^\s*(\d+)\s*([+×])\s*0\s*=\s*\?', p)
    if m:
        return True
    return False


def _fmt_of(q):
    f = q.get('fmt')
    if f and f != 'calc':
        return f
    return 'calc'


def summary_rows(metrics):
    """docs 표에 바로 쓸 핵심 행 요약."""
    rows = []
    def add(domain, label, m, extra=None):
        rows.append({
            'domain': domain, 'label': label,
            'consec': m.get('consec_same_key_pct'),
            'distinct': m.get('distinct_keys_per_round'),
            'slot3': m.get('slot3_streak_round_pct'),
            'retry': m.get('retry_overlap_pct'),
            'extra': extra or '',
        })
    ks = metrics['ko_spell']
    add('국어', '맞춤법 (3난이도 평균)', {
        'consec_same_key_pct': round(statistics.mean([ks[l]['consec_same_key_pct'] for l in ks]), 1),
        'distinct_keys_per_round': round(statistics.mean([ks[l]['distinct_keys_per_round'] for l in ks]), 2),
        'slot3_streak_round_pct': round(statistics.mean([ks[l]['slot3_streak_round_pct'] for l in ks]), 1),
        'retry_overlap_pct': round(statistics.mean([ks[l]['retry_overlap_pct'] for l in ks]), 1),
    })
    kd = metrics['ko_dict']
    add('국어', '받아쓰기 (3난이도 평균)', {
        'consec_same_key_pct': round(statistics.mean([kd[l]['consec_same_key_pct'] for l in kd]), 1),
        'distinct_keys_per_round': round(statistics.mean([kd[l]['distinct_keys_per_round'] for l in kd]), 2),
        'slot3_streak_round_pct': 0.0,
        'retry_overlap_pct': round(statistics.mean([kd[l]['retry_overlap_pct'] for l in kd]), 1),
    }, '음절수 기준, cat 연속 %.1f%%' % round(statistics.mean([kd[l]['cat_consec_pct'] for l in kd]), 1))
    kv = metrics['ko_vocab']
    add('국어', '어휘 관계 300 (3난이도 평균)', {
        'consec_same_key_pct': round(statistics.mean([kv[l]['consec_same_key_pct'] for l in kv]), 1),
        'distinct_keys_per_round': round(statistics.mean([kv[l]['distinct_keys_per_round'] for l in kv]), 2),
        'slot3_streak_round_pct': round(statistics.mean([kv[l]['slot3_streak_round_pct'] for l in kv]), 1),
        'retry_overlap_pct': round(statistics.mean([kv[l]['retry_overlap_pct'] for l in kv]), 1),
    })
    kr = metrics['ko_read']
    rows.append({'domain': '국어', 'label': '짧은 글 읽기 40편 (정적 목록)', 'consec': kr['adjacent_same_level_pct'],
                 'distinct': '-', 'slot3': '-', 'retry': '-',
                 'extra': 'L1 %d·L2 %d·L3 %d · 정적 순서' % (kr['levels'].get('L1', 0), kr['levels'].get('L2', 0), kr['levels'].get('L3', 0))})

    # math aggregated (diff 2 across 26 units)
    mm = [metrics['math_units'][u]['2'] for u in metrics['math_units']]
    rows.append({
        'domain': '수학', 'label': '26단원 (난이도 보통 평균)',
        'consec': round(statistics.mean([m['consec_same_op_pct'] for m in mm]), 1),
        'distinct': round(statistics.mean([m['distinct_keys_per_round'] for m in mm]), 2),
        'slot3': round(statistics.mean([m['slot3_streak_round_pct'] for m in mm]), 1),
        'retry': round(statistics.mean([m['retry_overlap_pct'] for m in mm]), 1),
        'extra': '연속 같은 연산자 · 중복 prompt 판 %.1f%% · 답 중복 판 %.1f%% · trivial %.1f%% · fmt %s' % (
            round(statistics.mean([m['dup_prompt_round_pct'] for m in mm]), 1),
            round(statistics.mean([m['dup_answer_round_pct'] for m in mm]), 1),
            round(statistics.mean([m['trivial_pct'] for m in mm]), 1),
            ','.join(sorted(set(k for m in mm for k in m['formats'])))),
    })
    mx = metrics['math_mix']
    rows.append({
        'domain': '수학', 'label': '종합(오늘의 수학) 3난이도 평균',
        'consec': round(statistics.mean([mx[t]['consec_same_key_pct'] for t in mx]), 1),
        'distinct': round(statistics.mean([mx[t]['distinct_keys_per_round'] for t in mx]), 2),
        'slot3': round(statistics.mean([mx[t]['slot3_streak_round_pct'] for t in mx]), 1),
        'retry': round(statistics.mean([mx[t]['retry_overlap_pct'] for t in mx]), 1),
        'extra': '중복 prompt 판 %.1f%%' % round(statistics.mean([mx[t]['dup_prompt_round_pct'] for t in mx]), 1),
    })

    ep = metrics['en_pic']
    add('영어', '그림 낱말 300 (3난이도 평균)', {
        'consec_same_key_pct': round(statistics.mean([ep[t]['consec_same_key_pct'] for t in ep]), 1),
        'distinct_keys_per_round': round(statistics.mean([ep[t]['distinct_keys_per_round'] for t in ep]), 2),
        'slot3_streak_round_pct': round(statistics.mean([ep[t]['slot3_streak_round_pct'] for t in ep]), 1),
        'retry_overlap_pct': round(statistics.mean([ep[t]['retry_overlap_pct'] for t in ep]), 1),
    }, '주제 기준 · 첫글자/판 %.1f · 같은 뜻 중복 문항 %.1f%%' % (
        round(statistics.mean([ep[t]['distinct_first_letters_per_round'] for t in ep]), 1),
        round(statistics.mean([ep[t]['choice_ko_dup_q_pct'] for t in ep]), 1)))

    eg = metrics['en_gpc_mix']
    add('영어', '소리·글자 MIX (3난이도 평균)', {
        'consec_same_key_pct': round(statistics.mean([eg[t]['consec_same_key_pct'] for t in eg]), 1),
        'distinct_keys_per_round': round(statistics.mean([eg[t]['distinct_keys_per_round'] for t in eg]), 2),
        'slot3_streak_round_pct': round(statistics.mean([eg[t]['slot3_streak_round_pct'] for t in eg]), 1),
        'retry_overlap_pct': round(statistics.mean([eg[t]['retry_overlap_pct'] for t in eg]), 1),
    }, '단계(stage) 기준')
    egs = metrics['en_gpc_stage']
    rows.append({'domain': '영어', 'label': '소리·글자 단계별 E0~E6 평균', 'consec': round(statistics.mean([egs[s]['consec_same_key_pct'] for s in egs]), 1),
                 'distinct': round(statistics.mean([egs[s]['distinct_keys_per_round'] for s in egs]), 2),
                 'slot3': round(statistics.mean([egs[s]['slot3_streak_round_pct'] for s in egs]), 1),
                 'retry': round(statistics.mean([egs[s]['retry_overlap_pct'] for s in egs]), 1),
                 'extra': '스킬 기준'})
    ew = metrics['en_word']
    rows.append({'domain': '영어', 'label': '최소대립쌍 단어 듣기 E1~E6 평균', 'consec': round(statistics.mean([ew[s]['consec_same_key_pct'] for s in ew]), 1),
                 'distinct': round(statistics.mean([ew[s]['distinct_keys_per_round'] for s in ew]), 2),
                 'slot3': round(statistics.mean([ew[s]['slot3_streak_round_pct'] for s in ew]), 1),
                 'retry': round(statistics.mean([ew[s]['retry_overlap_pct'] for s in ew]), 1),
                 'extra': '스킬 기준 · 판당 스킬 %.1f' % round(statistics.mean([ew[s]['distinct_skills_per_round'] for s in ew]), 1)})
    es = metrics['en_sent']
    rows.append({'domain': '영어', 'label': '짧은 문장 E1~E6 평균', 'consec': round(statistics.mean([es[s]['consec_same_key_pct'] for s in es]), 1),
                 'distinct': round(statistics.mean([es[s]['distinct_keys_per_round'] for s in es]), 2),
                 'slot3': round(statistics.mean([es[s]['slot3_streak_round_pct'] for s in es]), 1),
                 'retry': round(statistics.mean([es[s]['retry_overlap_pct'] for s in es]), 1)})
    eh = metrics['en_hw']
    keys = [k for k in eh if k != 'None']
    rows.append({'domain': '영어', 'label': '하트워드 220 (5레벨 평균)',
                 'consec': round(statistics.mean([eh[k]['consec_same_key_pct'] for k in keys]), 1),
                 'distinct': round(statistics.mean([eh[k]['distinct_keys_per_round'] for k in keys]), 2),
                 'slot3': round(statistics.mean([eh[k]['slot3_streak_round_pct'] for k in keys]), 1),
                 'retry': round(statistics.mean([eh[k]['retry_overlap_pct'] for k in keys]), 1),
                 'extra': '길이 연속 %.1f%% · 첫글자 연속 %.1f%% · 전체(220) 레벨 연속 %.1f%%' % (
                     statistics.mean([eh[k]['len_consec_pct'] for k in keys]),
                     statistics.mean([eh[k]['first_consec_pct'] for k in keys]),
                     eh['None']['consec_same_key_pct'])})
    es_keys = list(es.keys())
    rows[-2] = dict(rows[-2]); rows[-2]['extra'] = '판당 문항 %.1f · 판당 스킬 %.1f' % (
        statistics.mean([es[s]['round_size'] for s in es_keys]),
        statistics.mean([es[s]['distinct_keys_per_round'] for s in es_keys]))

    pl = metrics['play']
    def p_avg(prefix, field):
        vals = [pl[prefix + '_' + t][field] for t in ('easy', 'mid', 'hard')]
        return round(statistics.mean(vals), 1)
    def p_avg2(prefix, field):
        vals = [pl[prefix + '_' + t][field] for t in ('easy', 'mid', 'hard')]
        return round(statistics.mean(vals), 2)

    rows.append({'domain': '놀이', 'label': 'color 색깔 짝꿍 (만4세)', 'consec': p_avg('color', 'consec_same_key_pct'),
                 'distinct': p_avg2('color', 'distinct_keys_per_round'), 'slot3': p_avg('color', 'slot3_streak_round_pct'),
                 'retry': p_avg('color', 'retry_overlap_pct'), 'extra': '대상 색 까지'})
    rows.append({'domain': '놀이', 'label': 'size 크기 비교 (만4세)', 'consec': p_avg('size', 'consec_same_key_pct'),
                 'distinct': p_avg2('size', 'distinct_keys_per_round'), 'slot3': p_avg('size', 'slot3_streak_round_pct'),
                 'retry': p_avg('size', 'retry_overlap_pct'), 'extra': '사물 기준 · ask 연속 %.1f%%' % statistics.mean([pl['size_'+t]['ask_consec_pct'] for t in ('easy','mid','hard')])})
    rows.append({'domain': '놀이', 'label': 'memory 짝짓기 (만4세)', 'consec': 0.0,
                 'distinct': p_avg2('memory', 'distinct_keys_per_round'), 'slot3': 0.0,
                 'retry': p_avg('memory', 'retry_overlap_pct'), 'extra': '판 위 카드 배치'})
    rows.append({'domain': '놀이', 'label': 'count 개수 세기 (만4세)', 'consec': p_avg('count', 'consec_same_key_pct'),
                 'distinct': p_avg2('count', 'distinct_keys_per_round'), 'slot3': p_avg('count', 'slot3_streak_round_pct'),
                 'retry': p_avg('count', 'retry_overlap_pct'),
                 'extra': '아이콘 연속 %.1f%% · 판당 아이콘 %.1f · 배치 %.1f종' % (
                     statistics.mean([pl['count_'+t]['kind_consec_pct'] for t in ('easy','mid','hard')]),
                     statistics.mean([pl['count_'+t]['distinct_kinds_per_round'] for t in ('easy','mid','hard')]),
                     statistics.mean([pl['count_'+t]['distinct_layouts_per_round'] for t in ('easy','mid','hard')]))})
    rows.append({'domain': '놀이', 'label': 'same 같은 그림/다른 하나 (만4세)', 'consec': p_avg('same', 'item_consec_pct'),
                 'distinct': p_avg2('same', 'distinct_keys_per_round'), 'slot3': p_avg('same', 'slot3_streak_round_pct'),
                 'retry': p_avg('same', 'retry_overlap_pct'),
                 'extra': '답 그림 연속 · 모드 연속 %.1f%% (easy·hard는 한 모드만)' % p_avg('same', 'consec_same_key_pct')})
    rows.append({'domain': '놀이', 'label': 'shadow 그림자 맞추기', 'consec': p_avg('shadow', 'consec_same_key_pct'),
                 'distinct': p_avg2('shadow', 'distinct_keys_per_round'), 'slot3': p_avg('shadow', 'slot3_streak_round_pct'),
                 'retry': p_avg('shadow', 'retry_overlap_pct'), 'extra': '주제 기준'})
    rows.append({'domain': '놀이', 'label': 'shape 도형 퍼즐', 'consec': p_avg('shape', 'consec_same_key_pct'),
                 'distinct': p_avg2('shape', 'distinct_keys_per_round'), 'slot3': p_avg('shape', 'slot3_streak_round_pct'),
                 'retry': p_avg('shape', 'retry_overlap_pct'),
                 'extra': 'A/B/C 3유형 모두 나온 판 %.1f%%' % statistics.mean([pl['shape_'+t]['all3_types_round_pct'] for t in ('easy','mid','hard')])})
    rows.append({'domain': '놀이', 'label': 'pattern 패턴 이어 붙이기', 'consec': p_avg('pattern', 'consec_same_key_pct'),
                 'distinct': p_avg2('pattern', 'distinct_keys_per_round'), 'slot3': p_avg('pattern', 'slot3_streak_round_pct'),
                 'retry': p_avg('pattern', 'retry_overlap_pct'),
                 'extra': '규칙군 기준 · 판당 변형 %.1f · 중간빈칸 easy %.1f%% / mid %.1f%% / hard %.1f%%' % (
                     statistics.mean([pl['pattern_'+t]['distinct_variants_per_round'] for t in ('easy','mid','hard')]),
                     pl['pattern_easy']['mid_blank_pct'], pl['pattern_mid']['mid_blank_pct'], pl['pattern_hard']['mid_blank_pct'])})
    rows.append({'domain': '놀이', 'label': 'story 3컷 순서 배열', 'consec': p_avg('story', 'consec_same_key_pct'),
                 'distinct': p_avg2('story', 'distinct_keys_per_round'), 'slot3': 0.0,
                 'retry': p_avg('story', 'retry_overlap_pct'),
                 'extra': '판 경계 같은 이야기 %.1f%%' % statistics.mean([pl['story_'+t]['boundary_same_pct'] for t in ('easy','mid','hard')])})
    rows.append({'domain': '놀이', 'label': 'safety 생활 안전 O/X', 'consec': p_avg('safety', 'consec_same_key_pct'),
                 'distinct': p_avg2('safety', 'distinct_keys_per_round'), 'slot3': 0.0,
                 'retry': p_avg('safety', 'retry_overlap_pct'),
                 'extra': 'O/X 편향 판 %.1f%% · O개수 %s~%s (평균 %.1f) · 3~5 균형 %.1f%% · O/X 연속 %.1f%%' % (
                     statistics.mean([pl['safety_'+t]['ox_bias_pct'] for t in ('easy','mid','hard')]),
                     min(pl['safety_'+t]['o_count_min'] for t in ('easy','mid','hard')),
                     max(pl['safety_'+t]['o_count_max'] for t in ('easy','mid','hard')),
                     statistics.mean([pl['safety_'+t]['o_count_avg'] for t in ('easy','mid','hard')]),
                     statistics.mean([pl['safety_'+t]['balanced_3to5_pct'] for t in ('easy','mid','hard')]),
                     statistics.mean([pl['safety_'+t]['answer_consec_pct'] for t in ('easy','mid','hard')]))})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='')
    ap.add_argument('--label', default='')
    ap.add_argument('--summary', action='store_true')
    args = ap.parse_args()
    page = Page()
    metrics = measure(page)
    metrics['_label'] = args.label
    metrics['_rounds'] = ROUNDS
    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, ensure_ascii=False, indent=1)
    if args.summary:
        for r in summary_rows(metrics):
            print('%-4s | %-30s | consec %5s | distinct %4s | slot3 %5s | retry %5s | %s' % (
                r['domain'], r['label'], r['consec'], r['distinct'], r['slot3'], r['retry'], r.get('extra', '')))
    print('done', args.label, args.out, flush=True)


if __name__ == '__main__':
    main()
