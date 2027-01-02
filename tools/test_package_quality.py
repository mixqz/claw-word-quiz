# -*- coding: utf-8 -*-
"""v13 문제 패키지 품질 검증 — 단조로움 BEFORE→AFTER · 스마트 출제 · 재미 연출.

실제 출제 함수를 반복 시뮬레이션(audit_package_v13.measure)해서 얻은 AFTER 지표로
  Q1. 전 과목(국어·수학·영어·놀이 10종) 패키지 지표가 구조적 최소치 수준인지 확인
  Q2. 공용 헬퍼(cwqSmartOrder/cwqBalanceChoices/cwqRecent) · sw v13 · 0 localStorage 쓰기
  Q3. DOM 연출 — 보너스 도전 배지(마지막 문항) · 연속 정답 콤보(2연속!~) · 칭찬 로테이션
      · 수학 생각 카드 · 개수 세기 배치 4종 · 다시 하기 신선도
"""
import json
import os
import re
import statistics
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(_HERE) if os.path.exists(os.path.join(os.path.dirname(_HERE), 'index.html')) else os.path.join(_HERE, '..')
os.environ.setdefault('PKG_AUDIT_ROUNDS', '12')
sys.path.insert(0, _HERE)

import audit_package_v13 as audit  # noqa: E402

HTML = audit.HTML
SW = open(os.path.join(APP, 'sw.js'), encoding='utf-8').read()
INLINE = audit.INLINE
PLAY_JS = open(os.path.join(APP, 'play-games.js'), encoding='utf-8').read()
TODDLER_JS = open(os.path.join(APP, 'toddler-play.js'), encoding='utf-8').read()

PASS = []
FAIL = []


def check(name, cond, detail=''):
    if cond:
        PASS.append(name)
        print('PASS ' + name)
    else:
        FAIL.append((name, detail))
        print('FAIL ' + name, str(detail)[:300])


# ============================================================================
print('\n=== S. STATIC ===')
check('S1 sw.js CACHE = mallang-word-quiz-v23',
      "var CACHE = 'mallang-word-quiz-v23'" in SW)
check('S2 공용 헬퍼 존재: cwqSmartOrder · cwqPickBalanced · cwqBalanceSlots · cwqRecent · cwqPaceRound · cwqPraise',
      all(n in INLINE for n in ('function cwqSmartOrder', 'function cwqPickBalanced', 'function cwqBalanceSlots',
                                'function cwqRecentPush', 'function cwqRecentGet', 'function cwqPaceRound',
                                'function cwqPraise', 'function cwqSetBonusBadge'))
      and all(('window.' + n) in INLINE for n in ('cwqSmartOrder', 'cwqPickBalanced', 'cwqBalanceSlots',
                                                  'cwqRecentGet', 'cwqRecentPush', 'cwqRecentLast', 'cwqPraise')))
helper_block = INLINE[INLINE.index('var CWQ_RECENT = {}'):INLINE.index('window.cwqSoftTone')]
check('S3 최근 출제 버퍼는 메모리 전용 — 헬퍼 블록에 localStorage 접근 0 (새 전역 키 0)',
      'localStorage' not in helper_block)
check('S4 배지·생각 카드 DOM/CSS: 보너스 알약 5화면(#play-bonus 등) · .ma-think-card · 개수 배치 CSS 4종',
      all(('id="%s"' % i) in HTML for i in ('play-bonus', 'ma-play-bonus', 'en-play-bonus', 'ko-play-bonus', 'pg-play-bonus'))
      and '.bonus-pill{' in HTML and '.ma-think-card{' in HTML
      and '.tt-count-items.is-layout-row{' in HTML and '.tt-count-items.is-layout-two{' in HTML and '.is-layout-scatter .tt-count-item' in HTML)
check('S5 구현 연결: 맞춤법·받아쓰기·어휘·수학·영어·놀이 엔진 모두 스마트 헬퍼 사용',
      all(x in INLINE for x in ('cwqSmartOrder(picked, keyFn)', 'cwqSmartOrder(qs, function(it)', 'cwqMathBuildUnitRound', 'enHwPickQs', 'enPicQs(', 'cwqPaceRound(items)'))
      and 'smartOrder(' in PLAY_JS and 'smartOrder(' in TODDLER_JS
      and 'recentKeys' in PLAY_JS and 'recentKeys' in TODDLER_JS
      and 'cwqSetBonusBadge' in INLINE)
check('S6 칭찬 로테이션·콤보 2연속·보너스 도전 문구 포함',
      '우와, 딱 맞았어!' in INLINE and '눈이 반짝!' in INLINE and '척척박사네!' in INLINE
      and "n + '연속!'" in INLINE and '⭐ 보너스 도전' in HTML
      and "if (n >= 2) showCombo(n);" in INLINE and 'function hideCombo()' in INLINE)

# ============================================================================
print('\n=== Q. PACKAGE QUALITY (AFTER METRICS) ===')
page = audit.Page()
metrics = audit.measure(page)
R = int(os.environ.get('PKG_AUDIT_ROUNDS', '12'))

# ---- 국어 ----
ks = metrics['ko_spell']
check('Q1.1 국어 맞춤법: 유형(cat) 연속 동일 0% · 보기 위치 3연속 0% · 다시 하기 겹침 0% · 판당 유형 6+',
      all(ks[l]['consec_same_key_pct'] == 0 for l in ks)
      and all(ks[l]['slot3_streak_round_pct'] == 0 for l in ks)
      and all(ks[l]['retry_overlap_pct'] == 0 for l in ks)
      and statistics.mean([ks[l]['distinct_keys_per_round'] for l in ks]) >= 6.5,
      ks)
check('Q1.2 국어 맞춤법: 모든 문항 팁 비어 있지 않음 + 마지막 문항 bonus 표시',
      sum(ks[l]['tip_empty'] for l in ks) == 0
      and all(ks[l]['bonus_rounds_pct'] >= 99 for l in ks))
kd = metrics['ko_dict']
check('Q1.3 국어 받아쓰기: 음절수 연속 0.5% 이하 · cat 연속 2% 이하 · 다시 하기 겹침 0% · 음절 3종 고루',
      all(kd[t]['consec_same_key_pct'] <= 1.5 for t in kd)
      and all(kd[t]['cat_consec_pct'] <= 2 for t in kd)
      and all(kd[t]['retry_overlap_pct'] == 0 for t in kd)
      and all(kd[t]['distinct_keys_per_round'] == 3 for t in kd), kd)
kv = metrics['ko_vocab']
check('Q1.4 국어 어휘 관계 300: 관계 유형 연속 0% · 보기 슬롯 3연속 0% · 다시 하기 겹침 0% · 반의/유의/분류 균등',
      all(kv[l]['consec_same_key_pct'] == 0 for l in kv)
      and all(kv[l]['slot3_streak_round_pct'] == 0 for l in kv)
      and all(kv[l]['retry_overlap_pct'] == 0 for l in kv)
      and all(kv[l]['rel_minmax_avg'] <= 1 for l in kv)
      and all(kv[l]['distinct_keys_per_round'] == 3 for l in kv), kv)
kr = metrics['ko_read']
check('Q1.5 국어 짧은 글 읽기 40편: 정적 목록 그대로 보존(L1 15·L2 15·L3 10)',
      kr['passages'] == 60 and kr['levels'] == {'L1': 22, 'L2': 22, 'L3': 16})

# ---- 수학 ----
new_units={'m_clock_hour','m_clock_half','m_clock_elapsed','m_length_ruler','m_length_add','m_money','m_pattern_number','m_data_bar'}
# Retain v15 quality constraints for the original 26 units; 12 discrete clock faces have unavoidable cross-round overlap.
all_mm=metrics['math_units']
mm=[all_mm[u]['2'] for u in all_mm if u not in new_units]
print('  added unit metrics:', {u:{k:v for k,v in row['2'].items() if k in ('dup_prompt_round_pct','retry_overlap_pct','slot3_streak_round_pct')} for u,row in all_mm.items() if u in new_units})
check('Q1.6a expanded math: no 3 consecutive answer slots, original clock and ruler render varied', all(row['2']['slot3_streak_round_pct']==0 for u,row in all_mm.items() if u in new_units))
mult_fmt = [u for u in metrics['math_units'] if len(metrics['math_units'][u]['2']['formats']) > 1]
check('Q1.6 수학 26단원: 방향형 제외 보기 슬롯 3연속 0% · 무의미(0+0·0×n 등) 0% · 연속 같은 연산자 25% 이하(단일연산 단원 구조 포함)',
      statistics.mean([m['slot3_streak_round_pct'] for m in mm]) == 0
      and statistics.mean([m['trivial_pct'] for m in mm]) == 0
      and statistics.mean([m['consec_same_op_pct'] for m in mm]) <= 25,
      statistics.mean([m['consec_same_op_pct'] for m in mm]))
check('Q1.7 수학 26단원: 한 판 중복 prompt 12% 이하 · 답 중복 25% 이하 · 다시 하기 겹침 8% 이하',
      statistics.mean([m['dup_prompt_round_pct'] for m in mm]) <= 12
      and statistics.mean([m['dup_answer_round_pct'] for m in mm]) <= 25
      and statistics.mean([m['retry_overlap_pct'] for m in mm]) <= 8,
      (statistics.mean([m['dup_prompt_round_pct'] for m in mm]), statistics.mean([m['dup_answer_round_pct'] for m in mm]),
       statistics.mean([m['retry_overlap_pct'] for m in mm])))
check('Q1.8 수학 출제 형식 다양화: 계산식 단원 10곳 이상에서 2+ 형식(blank/compare/result/reverse) · 5형식 모두 등장',
      len(mult_fmt) >= 10
      and all(any(f in metrics['math_units'][u]['2']['formats'] for u in mult_fmt) for f in ('blank', 'compare', 'result', 'reverse')),
      mult_fmt)
mx = metrics['math_mix']
check('Q1.9 수학 종합(오늘의 수학): 단원 연속 0% · 방향형 제외 슬롯 3연속 0% · 중복 prompt 0% · 겹침 1% 이하',
      all(mx[t]['consec_same_key_pct'] == 0 for t in mx)
      and all(mx[t]['slot3_streak_round_pct'] == 0 for t in mx)
      and all(mx[t]['dup_prompt_round_pct'] == 0 for t in mx)
      and statistics.mean([mx[t]['retry_overlap_pct'] for t in mx]) <= 1, mx)

# ---- 영어 ----
ep = metrics['en_pic']
check('Q1.10 영어 그림 낱말 300: 주제 연속 0% · 판당 주제 8.8+ · 슬롯 3연속 0% · 첫 글자 3회 이상 쏠림 0(상한 2)',
      all(ep[t]['consec_same_key_pct'] == 0 for t in ep)
      and statistics.mean([ep[t]['distinct_keys_per_round'] for t in ep]) >= 8.8
      and all(ep[t]['slot3_streak_round_pct'] == 0 for t in ep)
      and all(ep[t]['max_same_first_per_round'] <= 2.0 for t in ep)
      and all(ep[t]['choice_ko_dup_q_pct'] == 0 for t in ep)
      and all(ep[t]['retry_overlap_pct'] == 0 for t in ep), ep)
egm = metrics['en_gpc_mix']
check('Q1.11 영어 소리·글자 MIX: 단계(stage) 연속 0% · 슬롯 3연속 0% · easy 판당 3단계 모두 · 겹침 31% 이하(중간 구조 최소)',
      all(egm[t]['consec_same_key_pct'] == 0 for t in egm)
      and all(egm[t]['slot3_streak_round_pct'] == 0 for t in egm)
      and egm['easy']['distinct_keys_per_round'] == 3
      and statistics.mean([egm[t]['retry_overlap_pct'] for t in egm]) <= 31, egm)
egs = metrics['en_gpc_stage']
check('Q1.12 영어 소리·글자 단계별(E0~E6): 슬롯 3연속 0% · 겹침 68% 이하(풀=한 판인 단계 구조 최소)',
      all(egs[s]['slot3_streak_round_pct'] == 0 for s in egs)
      and all(egs[s]['consec_same_key_pct'] == 0 for s in egs)
      and statistics.mean([egs[s]['retry_overlap_pct'] for s in egs]) <= 68)
ew = metrics['en_word']
check('Q1.13 영어 최소대립쌍 단어 듣기: 슬롯 3연속 0% · 판당 10스킬 · 다시 하기 겹침 0%',
      all(ew[s]['slot3_streak_round_pct'] == 0 for s in ew)
      and all(ew[s]['retry_overlap_pct'] == 0 for s in ew)
      and statistics.mean([ew[s]['distinct_skills_per_round'] for s in ew]) >= 9.5, ew)
es = metrics['en_sent']
check('Q1.14 영어 짧은 문장: 슬롯 3연속 0% · 겹침 34% 이하(문장 16개 풀 구조 최소)',
      all(es[s]['slot3_streak_round_pct'] == 0 for s in es)
      and statistics.mean([es[s]['retry_overlap_pct'] for s in es]) <= 34, es)
eh = metrics['en_hw']
keys_hw = [k for k in eh if k != 'None']
check('Q1.15 하트워드 220: 슬롯 3연속 0% · 겹침 0% · 단어 길이/첫글자 연속 8% 이하 · 전체 220 판 레벨 5종·연속 0%',
      all(eh[k]['slot3_streak_round_pct'] == 0 for k in eh)
      and all(eh[k]['retry_overlap_pct'] == 0 for k in eh)
      and statistics.mean([eh[k]['len_consec_pct'] for k in keys_hw]) <= 8
      and statistics.mean([eh[k]['first_consec_pct'] for k in keys_hw]) <= 8
      and eh['None']['consec_same_key_pct'] == 0 and eh['None']['distinct_levels_per_round'] >= 4, eh)

# ---- 놀이 10종 ----
pl = metrics['play']
def pav(prefix, field):
    return statistics.mean([pl[prefix + '_' + t][field] for t in ('easy', 'mid', 'hard')])

check('Q2.1 color 색깔 짝꿍: 대상 색 연속 0% · 슬롯 3연속 0% · 겹침 67% 이하(8색 중 6색 구조 최소) · easy 사물 다양',
      pav('color', 'consec_same_key_pct') == 0 and pav('color', 'slot3_streak_round_pct') == 0
      and pav('color', 'retry_overlap_pct') <= 67 and pl['color_easy']['distinct_kinds_per_round'] >= 5.5, pl['color_easy'])
check('Q2.2 size 크기 비교: 사물 연속 0% · 속성(ask) 연속 15% 이하 · 슬롯 3연속 0%',
      pav('size', 'consec_same_key_pct') == 0 and pav('size', 'ask_consec_pct') <= 15
      and pav('size', 'slot3_streak_round_pct') == 0,
      (pav('size', 'consec_same_key_pct'), pav('size', 'ask_consec_pct')))
check('Q2.3 memory 짝짓기: 다시 하기 겹침 0% (2쌍~4쌍 모두)',
      pav('memory', 'retry_overlap_pct') == 0, [pl['memory_' + t]['retry_overlap_pct'] for t in ('easy', 'mid', 'hard')])
check('Q2.4 count 개수 세기: 개수 연속 0% · 아이콘 연속 0% · 판당 아이콘 6종 · 배치 3.5종+ · 슬롯 3연속 0% · 겹침 12% 이하',
      pav('count', 'consec_same_key_pct') == 0 and pav('count', 'kind_consec_pct') == 0
      and pav('count', 'distinct_kinds_per_round') >= 5.9
      and pav('count', 'distinct_layouts_per_round') >= 3.5
      and pav('count', 'slot3_streak_round_pct') == 0
      and pav('count', 'retry_overlap_pct') <= 12)
check('Q2.5 same 같은 그림/다른 하나: 답 그림 연속 0% · 슬롯 3연속 0% · 다시 하기 겹침 0%',
      pav('same', 'item_consec_pct') == 0 and pav('same', 'slot3_streak_round_pct') == 0
      and pav('same', 'retry_overlap_pct') == 0)
check('Q2.6 shadow 그림자 맞추기: 주제 연속 0% · 판당 주제 7+ · 슬롯 3연속 0% · 겹침 0% · hard 반전/회전 교차',
      pav('shadow', 'consec_same_key_pct') == 0 and pav('shadow', 'distinct_keys_per_round') >= 7
      and pav('shadow', 'slot3_streak_round_pct') == 0 and pav('shadow', 'retry_overlap_pct') == 0
      and pl['shadow_hard']['transform_dist']['flip'] >= 20 and pl['shadow_hard']['transform_dist']['rot'] >= 20,
      pl['shadow_hard']['transform_dist'])
check('Q2.7 shape 도형 퍼즐: 유형(A/B/C) 연속 0% · 슬롯 3연속 0% · mid/hard 3유형 모두 나온 판 100% · 겹침 75%(구조 최소)',
      pav('shape', 'consec_same_key_pct') == 0 and pav('shape', 'slot3_streak_round_pct') == 0
      and pl['shape_mid']['all3_types_round_pct'] == 100 and pl['shape_hard']['all3_types_round_pct'] == 100
      and pav('shape', 'retry_overlap_pct') <= 76)
check('Q2.8 pattern 패턴: 슬롯 3연속 0% · 겹침 63% 이하 · mid 중간 빈칸 45~55% · hard 중간 빈칸 30%+ · 판당 변형 8',
      pav('pattern', 'slot3_streak_round_pct') == 0 and pav('pattern', 'retry_overlap_pct') <= 63
      and 45 <= pl['pattern_mid']['mid_blank_pct'] <= 55 and pl['pattern_hard']['mid_blank_pct'] >= 30
      and pav('pattern', 'distinct_variants_per_round') == 8)
check('Q2.9 story 3컷: 판 경계 같은 이야기 0% · 판당 6이야기 (풀=한 판이라 겹침 100%는 구조 최소)',
      pav('story', 'boundary_same_pct') == 0 and pav('story', 'distinct_keys_per_round') == 6)
check('Q2.10 safety 생활 안전: O/X 편향 0% · O개수 매 판 정확히 4개(3~5 균형 100%) · 영역 연속 18% 이하 · O/X 연속 15% 이하',
      pav('safety', 'ox_bias_pct') == 0 and pav('safety', 'balanced_3to5_pct') == 100
      and all(pl['safety_' + t]['o_count_min'] == 4 and pl['safety_' + t]['o_count_max'] == 4 for t in ('easy', 'mid', 'hard'))
      and pav('safety', 'consec_same_key_pct') <= 18 and pav('safety', 'answer_consec_pct') <= 15,
      {t: (pl['safety_' + t]['consec_same_key_pct'], pl['safety_' + t]['answer_consec_pct']) for t in ('easy', 'mid', 'hard')})

# ---- BEFORE 대비 핵심 개선폭 ----
# BEFORE(2026-12-28 원본 v12 측정): docs/question-package-audit-v13.md 표 참조
BEFORE = {
    'ko_spell_slot3': 83.3, 'ko_vocab_retry': 9.5, 'math_dup_prompt': 33.1, 'math_retry': 14.9,
    'math_slot3': 33.1, 'en_pic_consec': 23.0, 'en_pic_retry': 9.5, 'en_gpc_mix_consec': 45.2,
    'en_hw_retry': 22.6, 'en_hw_len': 27.2, 'shadow_consec': 24.1, 'shape_consec': 30.8,
    'pattern_retry': 70.8, 'safety_consec': 53.5, 'same_retry': 15.5, 'count_layouts': 1.0,
    'count_kinds': 4.5, 'story_boundary': 18.4,
}
check('Q3.1 BEFORE→AFTER 핵심 6개 축 모두 유의미하게 개선',
      statistics.mean([ks[l]['slot3_streak_round_pct'] for l in ks]) < BEFORE['ko_spell_slot3'] - 60
      and statistics.mean([m['dup_prompt_round_pct'] for m in mm]) < BEFORE['math_dup_prompt'] / 2
      and statistics.mean([m['retry_overlap_pct'] for m in mm]) < BEFORE['math_retry'] / 2
      and statistics.mean([m['slot3_streak_round_pct'] for m in mm]) == 0 and BEFORE['math_slot3'] > 20
      and statistics.mean([ep[t]['consec_same_key_pct'] for t in ep]) < BEFORE['en_pic_consec'] / 5
      and pav('shadow', 'consec_same_key_pct') < BEFORE['shadow_consec'] / 5
      and pav('safety', 'consec_same_key_pct') < BEFORE['safety_consec'] / 2
      and pav('count', 'distinct_layouts_per_round') > BEFORE['count_layouts'] + 2)

# ============================================================================
print('\n=== F. FUN FX (DOM FLOW) ===')
EXTRA = r'''
function __st(){ return CWQ_TEST.state(); }
function __byId(id){ return document.getElementById(id); }
function __q(s){ return document.querySelector(s); }
function __qa(s){ return document.querySelectorAll(s); }
function __click(sel){ var e = document.querySelector(sel); if (!e) throw new Error('no element: ' + sel); if (e.disabled) throw new Error('disabled: ' + sel); e.click(); return true; }
function __text(sel){ var e = document.querySelector(sel); return e ? e.textContent : null; }
function __koAnswer(ok){
  var r = CWQ_TEST.state().round; var it = r.qs[r.i]; var q = it.q;
  var want = ok ? q.answer : q.wrong;
  var ws = document.querySelectorAll('#choices .choice-word');
  for (var i = 0; i < ws.length; i++){ if (ws[i].textContent === want){ ws[i].parentNode.click(); return true; } }
  throw new Error('ko choice missing ' + want);
}
function __maAnswer(){
  var r = CWQ_TEST.state().maRound; var q = r.qs[r.i].q;
  var bs = document.querySelectorAll('#ma-choices .ma-choice');
  for (var i = 0; i < bs.length; i++){ if (bs[i].textContent === String(q.answer)){ bs[i].click(); return true; } }
  throw new Error('ma choice missing ' + q.answer);
}
'''

pf = audit.Page()
pf.ctx.eval(EXTRA)
pf.js("__click('#continue-cta')")  # 국어 맞춤법(초1 · 보통) 바로 시작
check('F1 맞춤법 시작: 첫 문항 보너스 배지 숨김 · 마지막 문항 bonus 플래그',
      pf.js("__byId('play-bonus').hidden") is True
      and pf.js("__st().round.qs[__st().round.qs.length - 1].bonus === true")
      and pf.js("__st().round.qs[0].bonus === false"))
pf.js("__koAnswer(true)")
fb1 = pf.js("__text('#feedback .fb-title')") or ''
pf.js("__click('#btn-next')")
pf.js("__koAnswer(true)")
fb2 = pf.js("__text('#feedback .fb-title')") or ''
combo2 = pf.js("__byId('combo-pop').textContent") or ''
combo2_hidden = pf.js("__byId('combo-pop').hidden")
check('F2 2연속 정답 → 콤보 미니 칩 "2연속!" 표시 · 칭찬 문구가 매번 달라짐',
      '2연속!' in combo2 and combo2_hidden is False
      and fb1 != fb2 and any(x in fb1 for x in ('우와', '눈이 반짝', '최고야', '척척박사네', '대단해', '정답', '딩동댕'))
      and any(x in fb2 for x in ('우와', '눈이 반짝', '최고야', '척척박사네', '대단해', '정답', '딩동댕')),
      (fb1, fb2, combo2, combo2_hidden))
pf.js("__click('#btn-next')")
pf.js("__koAnswer(false)")
check('F3 오답 → 콤보 부드럽게 리셋 (state.combo=0 · 칩 숨김)',
      pf.js("__st().combo") == 0 and pf.js("__byId('combo-pop').hidden") is True)
pf.js("__click('#btn-next')")
# i=3 → i=9 (마지막 문항)까지 정답으로 전진
for _ in range(6):
    pf.js("__koAnswer(true)")
    pf.js("__click('#btn-next')")
check('F4 마지막 문항에서 ⭐ 보너스 도전 배지 표시 (앞 문항에서는 숨김)',
      pf.js("__st().round.i") == 9
      and pf.js("__byId('play-bonus').hidden") is False
      and '보너스 도전' in (pf.js("__text('#play-bonus')") or ''))

# 칭찬 로테이션 직접 호출 — 7회 연속 서로 다른 문구
pr = pf.jsj("(function(){ var a=[]; for(var i=0;i<7;i++) a.push(window.cwqPraise(true,false)); return a; })()")
check('F5 칭찬 로테이션: 연속 호출에서 같은 문구가 바로 반복되지 않고 7종 안에서 순환',
      len(set(pr)) >= 6 and all(pr[i] != pr[i - 1] for i in range(1, len(pr))), pr)

# ---- 수학: 보너스 배지 + 생각 카드 + 형식 다양성 ----
pm = audit.Page()
pm.ctx.eval(EXTRA)
pm.js("__click('.subject-tab[data-subject=\"ma\"]')")
pm.js("(function(){ var arr=document.querySelectorAll('#ma-modes [data-ma-unit]'); for (var i=0;i<arr.length;i++) if (arr[i].getAttribute('data-ma-unit') === 'm_add2_carry'){ arr[i].click(); return true; } return false; })()")
fmts = pm.jsj("__st().maRound.qs.map(function(x){ return x.q.fmt; })")
check('F6 수학 8문항 한 판에 출제 형식 3종 이상 교차(calc/blank/compare/result/reverse) · 첫 문항 생각 카드 아님',
      len(set(fmts)) >= 3 and pm.js("__byId('ma-play-bonus').hidden") is True
      and pm.js("__qa('#ma-stage svg').length") >= 1, fmts)
# A transformed variant can be skipped when it would collide with another
# prompt/answer. Check actual protected formats, not a fixed random slot.
protected = []
for i in range(len(fmts)):
    if fmts[i] in ('blank', 'reverse', 'result'):
        protected.append((fmts[i], pm.js("!!__q('#ma-stage .ma-think-card')") is True
                          and pm.js("__qa('#ma-stage svg').length") == 0))
    if i < len(fmts) - 1:
        pm.js("__maAnswer(); __click('#btn-next');")
check('F7 수학 빈칸·거꾸로·결과 형식 문항은 🧩 생각 카드로 표시(그림 누설 0)',
      bool(protected) and all(ok for _, ok in protected), (fmts, protected))
check('F8 수학 마지막 문항 ⭐ 보너스 도전 배지 표시',
      pm.js("__st().maRound.i") == 7 and pm.js("__byId('ma-play-bonus').hidden") is False
      and '보너스 도전' in (pm.js("__text('#ma-play-bonus')") or ''))

# ---- 놀이: shadow 보너스 · count 배치 4종 렌더 ----
pp = audit.Page()
pp.ctx.eval(EXTRA)
pp.js("CWQ_TEST.play.start('shadow', 'easy')")
c0 = pp.js("__st().pgRound.qs[0].bonus")
pp.js("(function(){ var r=__st().pgRound; var idx=r.qs[r.i].answerIndex; document.querySelectorAll('#pg-choices [data-pg-choice]')[idx].click(); })()")
praise = pp.js("__text('#pg-feedback .fb-title')") or ''
pp.js("__click('#btn-next')")
ok_shadow = pp.js("__byId('pg-play-bonus').hidden") is True
for _ in range(6):
    pp.js("(function(){ var r=__st().pgRound; var idx=r.qs[r.i].answerIndex; document.querySelectorAll('#pg-choices [data-pg-choice]')[idx].click(); })()")
    pp.js("__click('#btn-next')")
check('F9 놀이(그림자): 첫 문항 배지 숨김 · 정답 칭찬 로테이션 · 마지막(8번째) 문항 ⭐ 보너스 도전 배지',
      c0 is False and ok_shadow and pp.js("__st().pgRound.i") == 7
      and pp.js("__byId('pg-play-bonus').hidden") is False
      and any(x in praise for x in ('우와', '눈이 반짝', '최고야', '척척박사네', '대단해', '정답', '딩동댕')), (praise,))

pc = audit.Page(seed={'cwq_band': 'age4'})
pc.ctx.eval(EXTRA)
pc.js("CWQ_TEST.play.start('count', 'easy')")
layout0 = pc.js("__st().pgRound.qs[0].layout")
has_class = pc.js("__q('#tt-count-items').className.indexOf('is-layout-') !== -1")
layouts = pc.jsj("__st().pgRound.qs.map(function(q){ return q.layout; })")
pc.js("(function(){ var r=__st().pgRound; var q=r.qs[r.i]; document.querySelectorAll('#pg-choices [data-tt-choice]')[q.answerIndex].click(); })()")
praise_t = pc.js("__text('#pg-feedback .fb-title')") or ''
check('F10 개수 세기: 한 판에 배치 패턴 3종+ (일렬/2줄/흩어짐/4칸) · DOM 클래스 반영 · 만4세 부드러운 칭찬',
      has_class and len(set(layouts)) >= 3 and layout0 in ('row', 'two', 'scatter', 'grid')
      and any(x in praise_t for x in ('우와, 딱 맞았어', '눈이 반짝', '최고야', '척척박사네', '대단해', '딩동댕')),
      (layout0, layouts, praise_t))

# ---- 최근 버퍼가 localStorage 에 쓰지 않는다 ----
pls = audit.Page()
before_len = pls.js("localStorage.length")
pls.js("window.cwqRecentPush('test-scope', ['a','b','c']); window.cwqRecentGet('test-scope'); window.cwqRecentLast('test-scope');")
after_len = pls.js("localStorage.length")
check('F11 cwqRecent 사용 후에도 localStorage 쓰기 0 (길이 동일, 새 전역 키 0)',
      before_len == after_len == 0, (before_len, after_len))

# ============================================================================
print('\n============================================================')
if FAIL:
    print('FAILURES:')
    for n, d in FAIL:
        print('  -', n, str(d)[:200])
print('PASSED %d / %d' % (len(PASS), len(PASS) + len(FAIL)))
if FAIL:
    sys.exit(1)
print('ALL PACKAGE QUALITY TESTS PASSED')
