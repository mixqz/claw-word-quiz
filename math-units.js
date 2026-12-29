/* ==========================================================================
   말랑 낱말 퀴즈 · Phase A — 수학 연산 26유닛 메타데이터
   - window.CWM_UNITS = { bands, units, err, en }
   - 교육과정: 2019 누리과정(만5) → 2022 개정 수학 [2수01-01~11] (초1~2)
     → [4수01-03~11] (초3). 초3 범위에는 사칙 혼합 '계산 순서'([6수01-01], 초5~6) 없음.
   - 저장 키(cwma_*)는 main 앱이 관리한다. 이 파일은 순수 데이터다.
   ========================================================================== */
(function(){
  'use strict';

  /* 연령·학년 밴드 7종 — 한 판 문제 수(roundSize)와 하루 상한 기본값(분, capMin)
     age4(만 4세) 은 수학 단원 추천 그룹이 age5(누리 입문) 이고, 추천 난이도는 easy(쉬움) 다. */
  var BANDS = [
    { id: 'age4', name: '만 4세', sub: '놀이 입문',  roundSize: 5,  capMin: 10 },
    { id: 'age5', name: '만 5세', sub: '누리과정',  roundSize: 5,  capMin: 10 },
    { id: 'age6', name: '만 6세', sub: '초1 직전',  roundSize: 6,  capMin: 10 },
    { id: 'age7', name: '만 7세', sub: '초1 연령',  roundSize: 8,  capMin: 15 },
    { id: 'g1',   name: '초1',    sub: '1~2학년군', roundSize: 8,  capMin: 15 },
    { id: 'g2',   name: '초2',    sub: '1~2학년군', roundSize: 10, capMin: 20 },
    { id: 'g3',   name: '초3',    sub: '3~4학년군', roundSize: 10, capMin: 20 }
  ];

  /* 수학 연산 26유닛 (마스터플랜 §5.2 표 그대로)
     - skills[].key 는 유닛 id 에서 'm_' 를 뺀 짧은 이름 + '.' + 부분이름.
       SRS 카드 키는 'cwma_card_ma:s:<key>' (예: cwma_card_ma:s:add2_carry.ones)
     - baseDiff: 1~3, 처음 만나는 문제의 난이도 기준 */
  var UNITS = [
    { id: 'm_count20', no: 1, title: '20까지 세어요', short: '세기',
      bands: ['age5'], group: 'age5', baseDiff: 1, manip: 'tenframe',
      standard: '누리과정: 물체를 세어 수량을 알아본다',
      desc: '점을 하나씩 짝지어 세고, 마지막 수가 전체 수예요.',
      skills: [
        { key: 'count20.ones',  label: '10까지 세기' },
        { key: 'count20.teens', label: '20까지 세기' }
      ] },

    { id: 'm_compare10', no: 2, title: '많다·적다 비교', short: '비교',
      bands: ['age5'], group: 'age5', baseDiff: 1, manip: 'dots',
      standard: '누리과정: 두 수의 크기를 비교한다',
      desc: '하나씩 짝지어 보고 남는 쪽이 더 많은 쪽이에요.',
      skills: [
        { key: 'compare10.more', label: '더 많은 쪽 찾기' }
      ] },

    { id: 'm_bond10', no: 3, title: '10 이하 가르기·모으기', short: '가르기',
      bands: ['age5', 'age6'], group: 'age5', baseDiff: 1, manip: 'bond',
      standard: '[2수01-04] 수를 분해하고 합성한다',
      desc: '전체를 두 부분으로 가르면 두 부분을 모으면 다시 전체가 돼요.',
      skills: [
        { key: 'bond10.parts', label: '가르기 (부분 구하기)' },
        { key: 'bond10.make',  label: '모으기 (전체 구하기)' }
      ] },

    { id: 'm_addsub10', no: 4, title: '10 이내 더하기·빼기', short: '더하기·빼기',
      bands: ['age5', 'age6'], group: 'age5', baseDiff: 1, manip: 'tenframe',
      standard: '[2수01-05] 덧셈과 뺄셈의 의미를 안다',
      desc: '더하기는 모으기, 빼기는 덜어 내기예요.',
      skills: [
        { key: 'addsub10.add', label: '10 이내 더하기' },
        { key: 'addsub10.sub', label: '10 이내 빼기' }
      ] },

    { id: 'm_bond_to10', no: 5, title: '10의 보수 (짝꿍)', short: '10 짝꿍',
      bands: ['age6'], group: 'age6', baseDiff: 1, manip: 'tenframe',
      standard: '[2수01-04] 수를 분해하고 합성한다',
      desc: '둘을 모아 10이 되는 짝을 찾아요. 6과 4, 7과 3!',
      skills: [
        { key: 'bond_to10.partner', label: '10의 보수 찾기' }
      ] },

    { id: 'm_teens_addsub', no: 6, title: '10을 넘어 더하고 빼기', short: '10 넘기',
      bands: ['age6', 'age7'], group: 'age6', baseDiff: 1, manip: 'tenframe2',
      standard: '[2수01-06] 두 자리 수 범위의 덧셈과 뺄셈을 한다',
      desc: '먼저 10을 만들고, 남은 수를 더해요.',
      skills: [
        { key: 'teens_addsub.add', label: '10 만들기 덧셈' },
        { key: 'teens_addsub.sub', label: '10을 넘는 뺄셈' }
      ] },

    { id: 'm_skip_count', no: 7, title: '뛰어 세기 (2·5·10)', short: '뛰어 세기',
      bands: ['age6', 'age7', 'g1'], group: 'age6', baseDiff: 1, manip: 'numberline',
      standard: '누리과정·[2수01-01] 100까지의 수를 세고 읽는다',
      desc: '2씩, 5씩, 10씩 규칙적으로 뛰어 세어요.',
      skills: [
        { key: 'skip_count.by2',  label: '2씩 뛰어 세기' },
        { key: 'skip_count.by5',  label: '5씩 뛰어 세기' },
        { key: 'skip_count.by10', label: '10씩 뛰어 세기' }
      ] },

    { id: 'm_even_odd', no: 8, title: '짝수와 홀수', short: '짝수·홀수',
      bands: ['age6', 'age7', 'g1'], group: 'age6', baseDiff: 1, manip: 'pairs',
      standard: '[2수01-01] 100까지의 수를 세고 읽는다',
      desc: '둘씩 짝지어 남는 점이 없으면 짝수, 하나가 남으면 홀수예요.',
      skills: [
        { key: 'even_odd.parity', label: '짝수·홀수 알아보기' }
      ] },

    { id: 'm_place100', no: 9, title: '십과 일, 자릿값', short: '자릿값',
      bands: ['g1'], group: 'g1', baseDiff: 2, manip: 'baseten',
      standard: '[2수01-01][2수01-02] 자릿값을 이해한다',
      desc: '십이 몇 개, 낱개가 몇 개인지 묶어서 세어요.',
      skills: [
        { key: 'place100.tens_ones', label: '십과 낱개로 나타내기' },
        { key: 'place100.digits',    label: '자리 숫자 찾기' }
      ] },

    { id: 'm_add2_nocarry', no: 10, title: '받아올림 없는 두 자리 덧셈', short: '두 자리 +',
      bands: ['g1'], group: 'g1', baseDiff: 2, manip: 'column',
      standard: '[2수01-06] 두 자리 수 범위의 덧셈과 뺄셈을 한다',
      desc: '같은 자리끼리 맞추어 더해요. 일은 일끼리, 십은 십끼리!',
      skills: [
        { key: 'add2_nocarry.base', label: '받아올림 없는 두 자리 덧셈' }
      ] },

    { id: 'm_add2_carry', no: 11, title: '받아올림 있는 두 자리 덧셈', short: '받아올림 +',
      bands: ['g1', 'g2'], group: 'g1', baseDiff: 2, manip: 'column',
      standard: '[2수01-06] 두 자리 수 범위의 덧셈과 뺄셈을 한다 (합이 세 자리 수인 경우 포함)',
      desc: '일의 자리 합이 10 이상이면 십의 자리로 1을 올려요.',
      skills: [
        { key: 'add2_carry.ones',       label: '일의 자리 받아올림' },
        { key: 'add2_carry.to_hundred', label: '백의 자리까지 받아올림' }
      ] },

    { id: 'm_sub2_noborrow', no: 12, title: '받아내림 없는 두 자리 뺄셈', short: '두 자리 −',
      bands: ['g1'], group: 'g1', baseDiff: 2, manip: 'column',
      standard: '[2수01-06] 두 자리 수 범위의 덧셈과 뺄셈을 한다',
      desc: '같은 자리끼리 맞추어 빼요. 일은 일에서, 십은 십에서!',
      skills: [
        { key: 'sub2_noborrow.base', label: '받아내림 없는 두 자리 뺄셈' }
      ] },

    { id: 'm_sub2_borrow', no: 13, title: '받아내림 있는 두 자리 뺄셈', short: '받아내림 −',
      bands: ['g1', 'g2'], group: 'g1', baseDiff: 2, manip: 'column',
      standard: '[2수01-06] 두 자리 수 범위의 뺄셈을 한다',
      desc: '일의 자리에서 뺄 수 없으면 십의 자리에서 10을 빌려와요.',
      skills: [
        { key: 'sub2_borrow.ones', label: '일의 자리 받아내림' },
        { key: 'sub2_borrow.tens', label: '십의 자리 받아내림' }
      ] },

    { id: 'm_three_num', no: 14, title: '세 수의 덧셈·뺄셈', short: '세 수',
      bands: ['g1', 'g2'], group: 'g1', baseDiff: 2, manip: 'cards',
      standard: '[2수01-08] 세 수의 덧셈과 뺄셈을 한다',
      desc: '10이 되는 두 수를 먼저 모으면 계산이 쉬워요.',
      skills: [
        { key: 'three_num.add',   label: '세 수의 덧셈' },
        { key: 'three_num.mixed', label: '더하고 빼는 세 수' }
      ] },

    { id: 'm_missing_box', no: 15, title: '□ 값 구하기', short: '□ 찾기',
      bands: ['g1', 'g2'], group: 'g1', baseDiff: 2, manip: 'bond',
      standard: '[2수01-09][2수01-07] □가 쓰인 식과 덧셈·뺄셈의 관계',
      desc: '모르는 수는 전체에서 아는 부분을 덜어 내거나, 거꾸로 계산해 찾아요.',
      skills: [
        { key: 'missing_box.add', label: '덧셈식에서 □ 찾기' },
        { key: 'missing_box.sub', label: '뺄셈식에서 □ 찾기' }
      ] },

    { id: 'm_mul_meaning', no: 16, title: '곱셈의 뜻 (묶어 세기)', short: '곱셈 뜻',
      bands: ['g2'], group: 'g2', baseDiff: 1, manip: 'array',
      standard: '[2수01-10] 곱셈의 의미를 이해한다',
      desc: '같은 수가 여러 번 모이면 곱셈으로 간단히 나타내요.',
      skills: [
        { key: 'mul_meaning.groups', label: '묶음으로 세어 보기' },
        { key: 'mul_meaning.times',  label: '몇 배 알아보기' }
      ] },

    { id: 'm_times_table', no: 17, title: '구구단 2~9단', short: '구구단',
      bands: ['g2'], group: 'g2', baseDiff: 2, manip: 'array',
      standard: '[2수01-11] 곱셈구구를 이해하고 계산한다',
      desc: '이웃한 단을 떠올리면 모르는 곱도 쉽게 구할 수 있어요. 예: 7×6 = 7×5 + 7',
      skills: [
        { key: 'mul.2',  label: '2단' }, { key: 'mul.3',  label: '3단' },
        { key: 'mul.4',  label: '4단' }, { key: 'mul.5',  label: '5단' },
        { key: 'mul.6',  label: '6단' }, { key: 'mul.7',  label: '7단' },
        { key: 'mul.8',  label: '8단' }, { key: 'mul.9',  label: '9단' },
        { key: 'mul.01', label: '0과 1의 곱' }
      ] },

    { id: 'm_addsub_3d', no: 18, title: '세 자리 수 덧셈·뺄셈', short: '세 자리 ±',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'column',
      standard: '[4수01-03] 세 자리 수 범위의 덧셈과 뺄셈을 한다 (합이 네 자리 수인 경우 포함)',
      desc: '백·십·일 자리를 맞추어 계산하고, 0을 건너 빌릴 때는 조심해요.',
      skills: [
        { key: 'addsub_3d.add',  label: '세 자리 수 덧셈' },
        { key: 'addsub_3d.sub',  label: '세 자리 수 뺄셈' },
        { key: 'addsub_3d.zero', label: '0이 있는 뺄셈' }
      ] },

    { id: 'm_mul_2d1d', no: 19, title: '(두 자리)×(한 자리)', short: '두 자리 × 한 자리',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'partial',
      standard: '[4수01-04] 두 자리 수와 한 자리 수의 곱셈을 한다',
      desc: '일의 자리 곱과 십의 자리 곱을 나누어 계산해요.',
      skills: [
        { key: 'mul_2d1d.partial', label: '부분곱으로 계산하기' },
        { key: 'mul_2d1d.carry',   label: '올림이 있는 곱셈' }
      ] },

    { id: 'm_div_meaning', no: 20, title: '나눗셈의 뜻', short: '나눗셈 뜻',
      bands: ['g3'], group: 'g3', baseDiff: 1, manip: 'groups',
      standard: '[4수01-05] 나눗셈의 의미와 곱셈과의 관계를 이해한다',
      desc: '똑같이 나누기와 몇 묶음씩 묶기, 둘 다 나눗셈이에요.',
      skills: [
        { key: 'div_meaning.share', label: '똑같이 나누기 (등분제)' },
        { key: 'div_meaning.group', label: '몇 묶음씩 묶기 (포함제)' }
      ] },

    { id: 'm_div_1d_rem', no: 21, title: '한 자리 수로 나누기 · 몫과 나머지', short: '몫과 나머지',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'groups',
      standard: '[4수01-06] 한 자리 수로 나눈 몫과 나머지를 구한다',
      desc: '남는 수(나머지)는 나누는 수보다 언제나 작아야 해요.',
      skills: [
        { key: 'div_1d_rem.quotient',  label: '몫 구하기' },
        { key: 'div_1d_rem.remainder', label: '나머지 구하기' }
      ] },

    { id: 'm_mul_2d2d', no: 22, title: '(두 자리)×(두 자리)', short: '두 자리 × 두 자리',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'partial',
      standard: '[4수01-04] 두 자리 수의 곱셈을 한다',
      desc: '두 부분곱을 자리를 맞추어 더해요.',
      skills: [
        { key: 'mul_2d2d.partial_ones', label: '일의 자리 부분곱' },
        { key: 'mul_2d2d.partial_tens', label: '십의 자리 부분곱' }
      ] },

    { id: 'm_div_2d', no: 23, title: '두 자리 수로 나누기', short: '두 자리 수 나눗셈',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'groups',
      standard: '[4수01-07] 두 자리 수로 나누는 방법을 이해한다',
      desc: '나누는 수에 몇을 곱하면 가까워지는지 어림해 봐요.',
      skills: [
        { key: 'div_2d.quotient', label: '두 자리 수로 나누기' }
      ] },

    { id: 'm_estimate', no: 24, title: '어림셈 (약 얼마)', short: '어림하기',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'roundline',
      standard: '[4수01-08] 어림셈을 한다',
      desc: '가까운 십이나 백으로 반올림해서 약 얼마인지 구해요.',
      skills: [
        { key: 'estimate.round10',  label: '십의 자리로 어림하기' },
        { key: 'estimate.round100', label: '백의 자리로 어림하기' }
      ] },

    { id: 'm_word2step', no: 25, title: '두 단계 문장제', short: '문장제',
      bands: ['g2', 'g3'], group: 'g2', baseDiff: 2, manip: 'tape',
      standard: '[2수01-05][2수01-08][4수01-04] 두 단계로 해결하는 문장제',
      desc: '먼저 구한 수를 이용해 한 번 더 계산해요.',
      skills: [
        { key: 'word2step.two_step', label: '두 단계 문장제' }
      ] },

    { id: 'm_frac_intro', no: 26, title: '분수 맛보기 (등분할)', short: '분수',
      bands: ['g3'], group: 'g3', baseDiff: 2, manip: 'fraction',
      standard: '[4수01-09~11] 등분할과 단위분수를 이해한다',
      desc: '똑같이 나눈 조각 하나가 단위분수예요. 분모가 클수록 조각은 작아져요.',
      skills: [
        { key: 'frac_intro.parts',   label: '분수로 나타내기' },
        { key: 'frac_intro.compare', label: '단위분수 크기 비교' }
      ] },
    { id:'m_clock_hour',no:27,title:'시계 정각 읽기',short:'정각',bands:['g1'],group:'g1',baseDiff:1,manip:'clock',standard:'[2수03] 시각 읽기',desc:'긴 바늘이 12이면 정각이에요.',skills:[{key:'clock_hour.read',label:'정각 읽기'}]},
    { id:'m_clock_half',no:28,title:'시계 30분 읽기',short:'30분',bands:['g1'],group:'g1',baseDiff:1,manip:'clock',standard:'[2수03] 시각 읽기',desc:'긴 바늘이 6이면 30분이에요.',skills:[{key:'clock_half.read',label:'30분 읽기'}]},
    { id:'m_clock_elapsed',no:29,title:'시간의 길이 (분)',short:'지나간 시간',bands:['g2','g3'],group:'g2',baseDiff:2,manip:'clock',standard:'[2수03][4수03] 시간의 단위와 계산',desc:'시작부터 끝까지 지나간 시간을 구해요.',skills:[{key:'clock_elapsed.minutes',label:'경과 시간 구하기'}]},
    { id:'m_length_ruler',no:30,title:'자로 길이 재기 (cm)',short:'길이 재기',bands:['g2'],group:'g2',baseDiff:1,manip:'ruler',standard:'[2수03] 길이 측정',desc:'끝 눈금에서 시작 눈금을 빼요.',skills:[{key:'length_ruler.cm',label:'길이의 눈금 읽기'}]},
    { id:'m_length_add',no:31,title:'길이 더하기 (cm)',short:'길이 합',bands:['g2','g3'],group:'g2',baseDiff:2,manip:null,standard:'[2수03] 길이의 계산',desc:'같은 단위의 길이를 합쳐요.',skills:[{key:'length_add.sum',label:'같은 단위 길이 더하기'}]},
    { id:'m_money',no:32,title:'동전의 값 세기',short:'동전 세기',bands:['g1','g2'],group:'g2',baseDiff:1,manip:'coins',standard:'실생활 수 감각·덧셈 보조',desc:'동전의 값과 개수를 함께 세어요.',skills:[{key:'money.coins',label:'동전 합계'}]},
    { id:'m_pattern_number',no:33,title:'수의 규칙 찾기',short:'수 규칙',bands:['g1','g2'],group:'g1',baseDiff:1,manip:null,standard:'[2수02] 규칙 찾기',desc:'앞뒤 수 사이의 일정한 차이를 찾아요.',skills:[{key:'pattern_number.next',label:'일정하게 늘어나는 수'}]},
    { id:'m_data_bar',no:34,title:'그림그래프 읽기',short:'자료 읽기',bands:['g2','g3'],group:'g2',baseDiff:1,manip:'graph',standard:'[2수04][4수04] 자료 해석',desc:'그림의 칸 수로 자료를 읽어요.',skills:[{key:'data_bar.read',label:'그림그래프의 값 읽기'}]}
  ];

  /* 오류 패턴 태그 — 마스터플랜 §5.4의 12갈래(핵심 15태그) + 유닛별 세부 태그.
     core:true 는 §5.4 표의 12갈래에서 바로 나온 핵심 태그. */
  var ERR = {
    off_by_1:             { core: true,  label: '하나 더/덜 세기', desc: '하나 더하거나 덜 세는 실수가 잦아요.', unit: 'm_addsub10' },
    ten_bond_weak:        { core: true,  label: '10의 보수 약함', desc: '10을 만드는 짝(6+4, 7+3)이 아직 낯설어요.', unit: 'm_bond_to10' },
    forgot_carry:         { core: true,  label: '받아올림 누락', desc: '합이 10을 넘을 때 윗자리로 올리는 것을 자주 잊어요.', unit: 'm_add2_carry' },
    forgot_borrow:        { core: true,  label: '받아내림 누락', desc: '윗자리에서 10을 빌려오는 것을 잊거나 거꾸로 빼요.', unit: 'm_sub2_borrow' },
    borrow_no_decrement:  { core: true,  label: '빌리고 윗자리 그대로', desc: '10을 빌려 왔는데 윗자리 수를 하나 줄이지 않았어요.', unit: 'm_sub2_borrow' },
    smaller_from_larger:  { core: true,  label: '큰 수에서 작은 수 빼기', desc: '받아내림 대신 각 자리에서 큰 수에서 작은 수를 빼요.', unit: 'm_sub2_borrow' },
    borrow_across_zero:   { core: true,  label: '0을 건너 빌리기', desc: '가운데 0이 있는 수에서 빌려올 때 자리를 조정하기 어려워해요.', unit: 'm_addsub_3d' },
    place_value_confusion:{ core: true,  label: '자릿값 혼동', desc: '십과 일, 자리 위치를 바꾸어 생각해요.', unit: 'm_place100' },
    align_error:          { core: true,  label: '자리 어긋남', desc: '세로셈에서 같은 자리끼리 맞추지 못해요.', unit: 'm_add2_nocarry' },
    op_confusion:         { core: true,  label: '연산 혼동', desc: '더해야 할 곳에서 빼거나, 빼야 할 곳에서 더해요.', unit: 'm_missing_box' },
    weak_fact:            { core: true,  label: '기본 사실 기억 오류', desc: '구구단 같은 기본 계산 사실이 아직 자동으로 나오지 않아요.', unit: 'm_times_table' },
    adjacent_table:       { core: true,  label: '이웃한 단과 헷갈림', desc: '이웃한 단의 곱과 헷갈려요. 예: 7×6을 8×6과.', unit: 'm_times_table' },
    forgot_remainder:     { core: true,  label: '나머지 빠뜨림', desc: '나누어떨어지지 않는 나눗셈에서 나머지를 적지 않았어요.', unit: 'm_div_1d_rem' },
    remainder_too_big:    { core: true,  label: '나머지가 너무 큼', desc: '나머지는 나누는 수보다 작아야 해요.', unit: 'm_div_1d_rem' },
    partial_missing:      { core: true,  label: '부분곱 하나 빠뜨림', desc: '두 자리 수 곱셈에서 부분곱 한 줄을 빼먹었어요.', unit: 'm_mul_2d2d' },

    skip_count:           { core: false, label: '건너뛰어 세기', desc: '세다가 하나를 건너뛰었어요.', unit: 'm_count20' },
    compare_swap:         { core: false, label: '많다·적다 바뀜', desc: '더 많은 쪽과 더 적은 쪽을 바꾸어 골랐어요.', unit: 'm_compare10' },
    bond_missing_part:    { core: false, label: '부분 대신 전체', desc: '가르기의 부분이 아니라 전체 수를 골랐어요.', unit: 'm_bond10' },
    skip_error:           { core: false, label: '뛰어 세기 규칙 오류', desc: '규칙만큼 뛰지 않고 다른 수만큼 움직였어요.', unit: 'm_skip_count' },
    even_odd_swap:        { core: false, label: '짝수·홀수 바뀜', desc: '짝수와 홀수를 바꾸어 골랐어요.', unit: 'm_even_odd' },
    order_error:          { core: false, label: '계산 차례 헷갈림', desc: '세 수를 계산할 때 차례를 잘못 잡았어요.', unit: 'm_three_num' },
    wrong_inverse:        { core: false, label: '거꾸로 계산', desc: '□를 찾을 때 반대 방향으로 계산했어요.', unit: 'm_missing_box' },
    mul_as_add_error:     { core: false, label: '곱셈을 덧셈으로', desc: '묶음 수와 한 묶음의 수를 그냥 더했어요.', unit: 'm_mul_meaning' },
    div_type_confusion:   { core: false, label: '나눗셈 뜻 혼동', desc: '등분제와 포함제를 바꾸어 생각했어요.', unit: 'm_div_meaning' },
    rounding_error:       { core: false, label: '어림 오류', desc: '가까운 십·백으로 반올림하지 않고 어림했어요.', unit: 'm_estimate' },
    denom_num_swap:       { core: false, label: '분모·분자 바뀜', desc: '분모와 분자의 자리를 바꾸거나 분모가 크면 더 크다고 생각해요.', unit: 'm_frac_intro' }
  };

  /* 영어 파닉스 미리보기 (Phase B에서 열림 — 지금은 안내만) */
  var EN = [
    { id: 'E0', name: '알파벳·음운', ex: 's a t i p n' },
    { id: 'E1', name: '단모음 a·i·o', ex: 'cat · pin · dot' },
    { id: 'E2', name: '단모음 u·e', ex: 'sun · bed · pig' },
    { id: 'E3', name: '이중자음·블렌드', ex: 'ship · frog' },
    { id: 'E4', name: 'Magic E', ex: 'cake · kite' },
    { id: 'E5', name: 'R-controlled', ex: 'car · bird' },
    { id: 'E6', name: '모음팀·묵음', ex: 'rain · night' }
  ];

  window.CWM_UNITS = { bands: BANDS, units: UNITS, err: ERR, en: EN };
})();
