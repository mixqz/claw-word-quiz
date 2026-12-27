# Information Architecture: 말랑 낱말 퀴즈 — 진입경로 통일 (과목 → 학습 → 난이도·나이)

> 작성 2026-12-27 · 대상 앱: 말랑 낱말 퀴즈 (`index.html` 단일 페이지, 오프라인 PWA + GitHub Pages)
> 관련 문서: `docs/kor-eng-math-master-plan.md` (콘텐츠 기준), `docs/code-review-optimization.md` (번들·성능 기준)
> 설계 기준: `custom-skills/information-architecture` 템플릿 · `custom-skills/ui-ux-pro-max`(44px 터치·대비 4.5:1·모바일 우선) · `skills/mini-app`(localStorage 보존·상대 경로·외부 URL 없음)

## 0. 왜 바꿨나 (Before → After 요약)

기존 진입경로는 과목마다 깊이와 순서가 달랐다. 국어는 과목 홈에 난이도 카드 3장과 7개 유형 카드가 한 화면에 통째로 쏟아졌고, 수학은 홈이 26유닛 목록 그 자체였으며, 영어는 반대로 "단계(E0~E6) 고르기 → 활동 고르기" 순서로 학습보다 단계가 먼저였다. 아이가 '무엇을 배울지' 고르기 전에 난이도·단계·유닛을 마주하는 구조였다.

이번 개편으로 3과목 모두 **① 과목(허브) → ② 학습(과목 홈) → ③ 난이도·나이(Level 3)** 3단계로 통일했다. 나이(연령·학년 band)는 Level 3 상단에서 추천 난이도로만 안내하고(잠금 없음), Level 3 안에서 바로 바꿀 수 있게 했다.

| 과목 | 학습 | 변경 전 진입경로 | 변경 후 진입경로 (Level 1 → 2 → 3) |
|------|------|------------------|-----------------------------------|
| 국어 | 맞춤법 퀴즈 | 국어 홈에 난이도 카드 3장이 바로 노출 → 클릭 시 시작 | 허브 → 국어 홈 `맞춤법 퀴즈` → Level 3 난이도 3장(쉬움 334·보통 333·어려움 333) → 클릭 시 시작 |
| 국어 | 자모 받아쓰기 | 국어 홈 모드 카드 → **난이도 선택 없이** 전체 1,000에서 8문제 | 허브 → 국어 홈 `자모 받아쓰기` → Level 3(쉬움·보통·어려움) → 해당 난이도 낱말 8문제(소리 6+그림 2) |
| 국어 | 어휘 관계 | 국어 홈 모드 카드 → 난이도 없이 300문항 전체에서 10문제 | 허브 → 국어 홈 `어휘 관계` → Level 3(쉬움 112·보통 120·어려움 68) → 해당 난이도 10문제(반의어 4·유의어 3·분류 3) |
| 국어 | 읽기 | 국어 홈 모드 카드 → `#ko-readlist` 40편 목록 + 레벨 필터 칩 | 허브 → 국어 홈 `읽기` → Level 3(`#ko-readlist`): 나이 추천 레벨 강조 + 3+전체 칩(쉬움 L1 15 · 보통 L2 15 · 어려움 L3 10 · 전체 40) → 해당 레벨 글 목록 |
| 국어 | 배치 진단 | 국어 홈 모드 카드 → 바로 시작 | 허브 → 국어 홈 `배치 진단`(추천 진단은 예외적으로 바로 시작, 12문항) |
| 국어 | 오류 유형 집중 (7종) | 국어 홈 하단 유형 카드 → 유형 전체에서 시작 | 허브 → 국어 홈 하단 분리 섹션(오류 유형 집중 7장) → Level 3(오류 유형 집중 · 유형명 + 난이도 3+전체) → 클릭 시 시작 |
| 수학 | 오늘의 수학 | 수학 홈 상단 버튼 → 현재 나이의 적응형 혼합 | 허브 → 수학 홈 `오늘의 수학` → Level 3(쉬움=누리과정 8유닛·보통=7유닛·어려움=11유닛) → 고른 난이도 그룹 유닛에서 한 판(현재 나이 문제 수 유지) |
| 수학 | 단원 학습 | 수학 홈 = 26유닛 목록 그 자체(바로 노출) | 허브 → 수학 홈 `단원 학습` → Level 3: 난이도 칩 3+전체(기본값=나이 추천) → 해당 난이도 유닛만 목록 → 유닛 클릭 시 고른 난이도 `diff` 1/2/3으로 `MA.genSkill` |
| 수학 | 수학 복습 | 수학 홈 하단 버튼(복습 대기 있을 때만) | 수학 홈 `수학 복습` 카드(복습 대기 있을 때만 표시) → 바로 시작 |
| 영어 | 소리·글자 (파닉스) | 영어 홈 → 단계 E0~E6 고르기 → 홈에서 활동(소리·글자) 고르기 | 허브 → 영어 홈 `소리·글자` → Level 3: 난이도 3장(쉬움 E0~E2 · 보통 E3~E4 · 어려움 E5~E6) + 세부 단계 칩 E0~E6 → 묶음/단계로 바로 시작 |
| 영어 | 단어 듣기 | 영어 홈 → 단계 고르기 → 활동(단어 듣기) 고르기 | 허브 → 영어 홈 `단어 듣기` → Level 3(난이도 3장 + 단계 칩; E0 비활성) → 시작 |
| 영어 | 짧은 문장 | 영어 홈 → 단계 고르기 → 활동(짧은 문장) 고르기 | 허브 → 영어 홈 `짧은 문장` → Level 3(난이도 3장 + 단계 칩; E0 비활성) → 시작 |
| 영어 | 하트워드 220 | 영어 홈에 하트워드 섹션(전체 시작 + 5단계 버튼 + 220목록) 통째로 노출 | 허브 → 영어 홈 `하트워드 220` → Level 3: 난이도 3+전체(쉬움 Pre-Primer+Primer · 보통 Grade 1 · 어려움 Grade 2+3) + `#en-hw`(전체 시작 버튼·5단계·220목록) |
| 영어 | 오디오 점검 도구 | 영어 홈 하단 접힘 `<details>` | 영어 홈 하단 접힘 유지 (변경 없음) |

---

## Site Map

단일 HTML 뷰(스크린) 전환이며 URL 경로는 없다. 아래는 뷰 id · 상태 키 기준 지도다.

- **허브** `#hub-home` (기본 상태: `state.subject = null`)
  - 오늘의 학습/복습 요약 `#hub-today`
  - 아이 프로필 칩 + 연령·학년 단계 칩 6개(`#hub-greet [data-band]`: 만 5세·만 6세·만 7세·초1·초2·초3)
  - 과목 카드 3개(`.subject-card[data-subject=ko|ma|en]`) — 각 카드에 `나이 추천 · 난이도` 배지(`[data-testid=hub-reco-*]`)
- **국어 홈** `#ko-home` — Level 2 (학습 고르기)
  - 과목 헤더 `#ko-head` (나이 뱃지 `[data-testid=ko-head-band]` · 추천 난이도 · 맞춤법 마스터/정답률 · 복습 바로가기 `#ko-head-review`)
  - 학습 카드 5개 `#ko-modes [data-ko-mode]`: `맞춤법 퀴즈` · `자모 받아쓰기` · `어휘 관계` · `읽기` · `배치 진단`
  - 오류 유형 집중 섹션 `.ko-cat-section#ko-cat-section` (유형 카드 7개 `#cat-grid .cat-card[data-cat]`)
  - `#ko-back` → 허브
- **수학 홈** `#ma-home` — Level 2 (단원 학습 펼침, 2026-12-28 개편)
  - 과목 헤더 `#ma-head` (나이 뱃지 `[data-testid=ma-head-band]` · `<나이> 추천: <난이도> · 한 판 N문제 · 26유닛` · 복습 바로가기 `#ma-head-review`)
  - `#ma-modes` = 단원 학습 5그룹 `section.ma-group[data-ma-group-block]`(실제 `unit.group` 값: `age5`·`age6`·`g1`·`g2`·`g3`)을 **접힘 없이** 나열. 그룹 헤더 `button.ma-group-head[data-ma-learn="units"][data-ma-group][data-ma-group-tier]`(`#ma-learn-units-<group>`, 추천 tier 그룹엔 `[data-testid=reco-badge]`) + 그룹 아래 26단원 카드 `button.ma-unit[data-ma-unit][data-ma-tier]`(번호·제목·짧은 이름·스킬 수·복습/내 단계 배지)
  - 그룹 헤더 탭 → `pathOpen('ma','units',{tier: bandToTier(group), group})` → Level 3(나이 칩 6 · 난이도 4칩 · 추천 배지 · 유닛 목록). 단원 카드 탭 → `pathOpen('ma','units',{tier: maUnitTier(unit), unit})` → 같은 Level 3에서 해당 유닛 `.is-focus`(#ma-unit-…, `aria-current`) 강조 + `scrollIntoView`
  - (복습 대기 있을 때만) 맨 아래 `수학 복습` 카드 `#ma-learn-review[data-ma-learn="review"]` 유지
  - **'오늘의 수학' 카드 제거**: `#ma-learn-daily`·`[data-ma-learn="daily"]` UI 없음. 내부 혼합 경로 `startMathDaily(tier)` / `pathOpen('ma','daily')` 는 지우지 않고 `CWQ_TEST.ma.{open,startDaily,startUnit}` 로만 열어 둠(테스트 호환)
  - `#ma-back` → 허브
- **영어 홈** `#en-home` — Level 2 (학습 고르기)
  - 과목 헤더 `#en-head` (기존 통계 행 유지 + 나이 뱃지 `[data-testid=en-head-band]` · 복습 바로가기 `#en-head-review`)
  - 학습 카드 4개 `#en-modes [data-en-learn]`: `소리·글자` `#en-learn-gpc` · `단어 듣기` `#en-learn-word` · `짧은 문장` `#en-learn-sent` · `하트워드 220` `#en-learn-hw`
  - 로드맵 `#en-roadmap` (기존 그대로 — 단계 고르기에서 로드맵 카드로 역할 축소)
  - 오디오 점검 도구 `#en-spike` (접힘 유지)
  - `#en-back` → 허브
- **Level 3 · 공통 난이도 화면** `#path-level` (공통 렌더러 `pathRender()` → `pathLevelHtml()`)
  - 상단: `#path-back` (`← <과목> 홈`) · 경로표시 `.path-crumb`(`<과목> › <학습>`) · `#path-title` · `#path-title-sub`
  - 나이 고려 블록 `#path-band`: `#path-band-current`(지금 <나이> · <학년군>) · `#path-reco`(<나이>에는 <난이도>을 추천해요 · 추천은 잠그지 않아요) · 컴팩트 band 칩 6개 `[data-path-band=age5..g3]`
  - 난이도 카드 `#path-tiers [data-path-tier]` (3장: `쉬움`·`보통`·`어려움`; `cat`·`units`·`hw` 는 `전체` 포함 4장). 추천 카드에 `.is-reco` + `내 나이 추천` 배지(`[data-testid=reco-badge]`)
  - 학습별 추가 블록:
    - 맞춤법 퀴즈: 기존 난이도 그림 카드 `.level-card[data-level]`(=`data-path-tier`) `#level-grid` 재사용
    - 단원 학습: `#ma-unit-list .ma-unit[data-ma-unit][data-ma-diff]` + `#ma-unit-heading`
    - 소리·글자/단어 듣기/짧은 문장: 세부 단계 칩 `#path-en-stages [data-en-stage-chip=E0..E6]` (+ gpc E0 선택 시 `#path-e0-modes`: `#en-start-gpc` · `#en-start-first`)
    - 하트워드: `#en-hw` (`#en-start-hw` · `[data-hw-level]` 5단계 · `[data-hw-word]` 220목록 `<details>`)
- **Level 3 · 읽기** `#ko-readlist` (기존 요소 호스트 유지)
  - `#ko-readlist-back` (`← 국어 홈`) · `.path-crumb` · `#path-band`(동일 band 칩·추천)
  - `.ko-readlist-sum` (읽은 글 N / 40편 · 확인 문제 정답률)
  - `#path-read-tiers` `[data-read-filter=L1|L2|L3|all]` (추천 칩 `.is-reco` · 선택 칩 `.is-on.is-sel`)
  - `#ko-read-grid .ko-read-card[data-rid]` — 선택 레벨 글 목록
- **풀이 화면** (변경 없음): `#screen-play`/`#screen-result`(국어 맞춤법·오류유형·복습), `#ko-play`/`#ko-result`(받아쓰기·어휘·읽기·진단), `#ma-play`/`#ma-result`, `#en-play`/`#en-result`
- **하단 독 탭** (변경 없음): 오늘(`today`) · 복습(`review`) · 도감(`dex`) · 기록(`records`, 보호자 확인 `7×8=?`·주간 리포트·다자녀·JSON 백업/복원)

## Navigation Model

- **Primary navigation (최상위)**: 허브(오늘 탭)의 과목 카드 3개. 항상 3개 이하.
- **Secondary navigation (과목 안)**: 과목 홈의 학습 카드(국어 5개 · 수학 2~3개 · 영어 4개). 과목 홈 상단의 `←` 뒤로가기(`#ko-back`/`#ma-back`/`#en-back`)로 허브 복귀. 하단 독 탭은 전역 유틸 내비게이션.
- **Contextual navigation (Level 3)**: `#path-back`/`#ko-readlist-back`(`← <과목> 홈`), 경로표시(과목 › 학습), 같은 화면 안의 band 칩(나이 바꾸기)과 난이도 칩.
- **Utility navigation**: 복습 바로가기(과목 헤더 `#*-head-review` → 복습 탭), 오디오 점검 도구(영어 홈 접힘), 기록 탭 보호자 확인, 설치 배너.
- **Mobile navigation**: 하단 독 탭(오늘·복습·도감·기록) 4개 고정 + 각 화면 상단 뒤로가기. 햄버거 없음. 모든 터치 대상 ≥44px.
- **뒤로가기 원칙**: Level 3 → 직전 과목 홈. 풀이 중 `그만두기` / 결과의 `○○ 홈으로` → 그 과목 홈(`state.path = null`, `state.subject = <과목>`). 허브로 가려면 과목 홈에서 한 번 더 `←`. 결과의 `과목 고르기`(허브) 버튼은 기존대로 유지.
- **딥링크**(변경 없음): `#d=` 토큰(`ko-cat|vowel`, `ko-read|L2` 등)은 해당 학습을 바로 시작/필터한다. `ko-read|L2` 는 이제 읽기 Level 3 화면을 L2 필터로 연다.

## Content Hierarchy

### 허브 `#hub-home`
1. 오늘의 학습/복습 요약 카드 `#hub-today` — 오늘 상태를 한 줄로
2. 아이 프로필 칩 + 나이 단계 칩 6개 — 나이를 먼저 확인/변경
3. 과목 카드 3개(국어·수학·영어) — 각 카드에 현재 나이 추천 배지
4. (아래) 주간 요약·설치 배너

### 과목 홈 (국어·수학·영어 공통 레이아웃)
1. `←` 뒤로가기 + 과목 헤더(제목·나이 뱃지·추천 난이도·진도/통계·복습 바로가기)
2. **학습 카드 목록** — 무엇을 배울지 먼저 고른다 (통일 패턴: 아이콘 + 이름 + 수치/한 줄 설명 + 추천 안내)
3. 보조 섹션 — 국어: 오류 유형 집중(분리된 섹션), 영어: 로드맵·오디오 점검 도구(접힘)

### Level 3 `#path-level` / `#ko-readlist`
1. `← <과목> 홈` + 경로표시(과목 › 학습) + 학습 제목·한 줄 설명
2. **나이 고려 블록**: 지금 나이 · 추천 난이도 문구 · 나이 칩 6개(즉시 변경)
3. **난이도 카드**(추천 강조 배지) — 클릭 시 바로 시작(읽기·단원 학습은 목록 선택)
4. 학습별 세부 블록(단원 목록·단계 칩·하트워드 목록) / 안내 문구 `#path-note`

## 나이(band) → 난이도(tier) 매핑

`bandToTier(bandId)`:

| band id | 표시 이름 | 추천 tier | 표시 난이도 | 초1 기본값(저장값 없을 때 `g1`) |
|---------|-----------|-----------|-------------|-------------------------------|
| `age5` | 만 5세 | `easy` | 쉬움 | |
| `age6` | 만 6세 | `easy` | 쉬움 | |
| `age7` | 만 7세 | `mid` | 보통 | |
| `g1` | 초1 | `mid` | 보통 | ✔ (`DEFAULT_BAND = 'g1'`) |
| `g2` | 초2 | `hard` | 어려움 | |
| `g3` | 초3 | `hard` | 어려움 | |

- 추천은 **배지와 문구로만** 알려 준다. 어떤 난이도도 잠그지 않는다(`disabled`·`aria-disabled` 없음).
- 나이 선택은 기존 저장 키 `cwq_band`를 그대로 사용한다. Level 3 에서 band 칩을 누르면 `setBand()` → `cwq_band` 저장(쓰기 1건) → `applyRecoTierToPath()`(추천 tier·읽기 필터·영어 stage 선택 초기화) → `pathRender()` 로 **같은 화면에서 즉시** 추천 배지·문구·목록이 갱신되고, 뒤로가기 시 과목 헤더·허브 과목 카드 배지도 같은 `getBandId()` 로 다시 그려진다.

### 학습별 난이도 → 실제 출제 매핑 (근거 포함)

| 과목·학습 | 쉬움(easy) | 보통(mid) | 어려움(hard) | 저장 데이터 근거 · 실제 반영 |
|-----------|------------|-----------|--------------|------------------------------|
| 맞춤법 퀴즈 | `QUESTIONS.level = 'easy'` (334낱말) | `'medium'` (333) | `'hard'` (333) | 기존 3단계 그대로. `startLevel(level)` 풀을 `QUESTIONS` level 로 필터, `state.round.level` 기록 |
| 자모 받아쓰기 | `'easy'` | `'medium'` | `'hard'` | `koDictPickRound(tier)`: `QUESTIONS.level` 필터 + ≤3음절. 소리 단어 6개(`KO_AUDIO.words`) + 같은 난이도 그림 보충 2개 = 8문제. `state.koRound.tier` |
| 어휘 관계 | `KO_VOCAB.items.level='easy'` (112문항) | `'medium'` (120) | `'hard'` (68) | `ko-vocab.js` 각 문항의 `level` 필드로 필터(난이도별 반의어·유의어·분류 셀이 모두 ≥13문항이라 4/3/3 구성 가능). `state.koRound.tier` |
| 읽기 | L1 15편 | L2 15편 | L3 10편 | `ko-read.js` 각 글의 `level`. 기본 필터 = `bandToTier` 추천 레벨(L1/L2/L3), 전체 보기 40편 토글 |
| 오류 유형 집중 | 선택 유형의 `easy` 낱말 | `medium` | `hard` | `startCat(cat, tier)`: `QUESTIONS.cat` + `level` 동시 필터, `state.round.tier` · 전체 선택 시 난이도 무관 |
| 오늘의 수학 | 누리과정 유닛 8개(`group`: age5·age6) · diff 1 | 만 7세·초1 유닛 7개(g1) · diff 2 | 초2~3 유닛 11개(g2·g3) · diff 3 | `startMathDaily(tier)`: `pathMaUnitsForTier(tier)` 유닛만 풀 구성, due 카드도 같은 유닛만, `MA.genSkill(key, diff)` 그대로. 문제 수는 현재 나이 `band.roundSize` 유지 |
| 단원 학습 | 유닛 8개 표시·`data-ma-diff=1` | 유닛 7개·`diff 2` | 유닛 11개·`diff 3` | `pathMaUnitsForTier` — 유닛 `group` 기준(age5·age6→easy, age7·g1→mid, g2·g3→hard). 유닛 클릭 시 `startMathUnit(id, diff)` 가 `MA.genSkill(key, diff)` 에 그대로 전달(`state.maRound.diff`, `tier`). `전체` tier 에서는 추천 diff 사용 |
| 영어 소리·글자 | E0~E2 묶음 | E3~E4 묶음 | E5~E6 묶음 | `PATH_EN_GROUPS`. 묶음 카드 → `startEnPathRound('gpc', tier)` (단계별 `enGpcQs` 풀을 섞어 10문제, `stage:'MIX'`, `group:tier`). 단계 칩 `E0~E6` → 기존 단계 라운드(`E0` 는 알파벳 활동 2개) |
| 영어 단어 듣기 | E1~E2 (E0 는 쌍 없음) | E3~E4 | E5~E6 | `enWordQs(stage)` 풀 묶음 → 10문제. 세부 단계 칩으로 단일 단계 시작 가능 |
| 영어 짧은 문장 | E1~E2 | E3~E4 | E5~E6 | `enSentQs(stage)` 풀 묶음 → 10문제. 세부 단계 칩으로 단일 단계 시작 가능 |
| 하트워드 220 | `pre` 40 + `primer` 52 | `g1` 41 | `g2` 46 + `g3` 41 | `en-audio-hw.js` `words[].level`(Pre-Primer·Primer·Grade 1~3) 기준 `PATH_HW_GROUPS`. `startEnHwGroup(tier)` → 10문제. `전체` tier·`#en-start-hw` 는 220 전체, `[data-hw-level]` 칩은 기존 단계 라운드 |

- 영어 묶음 라운드 결과는 `enBestKey` 에서 `group-<tier>:<mode>` / `hw:group-<tier>`, 기록 칩은 `쉬움 단어`·`어려움 하트워드` 등 묶음 이름으로 저장된다. 묶음 라운드의 문항 `stage` 는 각 문항의 실제 단계를 그대로 가지므로 스프라이트·카드 키(`cwen_card_en:...`) 생성은 기존과 동일하다.

## User Flows

### 1. 허브에서 한 판 시작 (기본 흐름)
1. 앱 실행 → 허브 `#hub-home` (오늘 요약 + 나이 칩 + 과목 카드 3)
2. 과목 카드 탭 (예: 국어) → 국어 홈 `#ko-home` (헤더 + 학습 카드 5 + 오류 유형 섹션)
3. 학습 카드 탭 (예: 맞춤법 퀴즈) → Level 3 `#path-level`
   - 추천 난이도가 `.is-reco` + `내 나이 추천` 배지로 표시
4. 난이도 카드 탭 → 바로 풀이 시작 (문제 수·difficulty 반영)
5. 결과 화면 → `국어 홈으로` → 국어 홈 (또는 `과목 고르기` → 허브)

### 2. Level 3 에서 나이 바꾸기
1. Level 3 상단 `#path-band` 의 나이 칩(만 5세~초3) 탭
2. `cwq_band` 저장(1건) → 같은 화면에서 추천 배지·문구·읽기 필터·영어 stage 선택이 즉시 갱신
3. `← <과목> 홈` → 과목 헤더의 나이 뱃지·추천 문구 갱신
4. `←` → 허브의 나이 칩 `.is-on`·과목 카드 추천 배지 갱신

### 3. 읽기 Level 3
1. 영어와 같은 3단계: 국어 홈 → `읽기` → `#ko-readlist`
2. 기본 선택 = 추천 레벨 (보통 L2 15편). L1 15 · L3 10 · 전체 40 칩으로 전환
3. 글 탭 → 읽기 → `읽었어요!` → 확인 문제 → 다음 글 / `목록으로`(같은 필터 유지)
4. `#ko-readlist-back` → 국어 홈

### 4. 영어 단계 콕 집어 시작
1. 영어 홈 → `단어 듣기` → Level 3
2. 난이도 묶음 카드(예: 보통 E3~E4) → 묶음 혼합 10문제
3. 또는 세부 단계 칩 `E3` → E3 단계 라운드 (`state.enStage = E3`, 스프라이트 전환)
4. gpc 에서 `E0` 칩 → 라운드 대신 알파벳 활동 2개(소리 짝짓기·첫소리 찾기) 표시

### 5. 수학 단원 학습
1. 수학 홈 → `단원 학습` → Level 3 (기본 = 추천 난이도)
2. 난이도 칩 `쉬움/보통/어려움/전체` → 유닛 목록이 그 난이도 군으로 필터
3. 유닛 탭 → 그 난이도 `diff`(1/2/3)로 문제 생성 시작 (`전체` 는 추천 diff)

### 6. 중단·복귀
- 풀이 중 `그만두기` → 그 과목 홈 (`state.path` null)
- 결과 `○○ 홈으로` → 그 과목 홈 / `과목 고르기` → 허브
- Level 3 `← <과목> 홈` → 과목 홈 / 과목 홈 `←` → 허브

## Naming Conventions

| Concept | Label in UI | Notes |
|---------|-------------|-------|
| 최상위 화면 | (허브 · 별도 제목 없음) | 과목 카드 3개가 첫 화면 |
| 1단계 | `과목 고르기` | 결과 화면의 허브 복귀 버튼 라벨(기존 유지) |
| 2단계 | `국어 홈` · `수학 홈` · `영어 홈` | 뒤로가기 `← 국어 홈` 등 |
| 3단계 | `난이도` (읽기는 `레벨`) | `쉬움`·`보통`·`어려움`·`전체` |
| 연령·학년 단계 | `만 5세` · `만 6세` · `만 7세` · `초1` · `초2` · `초3` | 저장 키 `cwq_band` 값 `age5`·`age6`·`age7`·`g1`·`g2`·`g3` |
| 추천 표시 | `내 나이 추천` (배지) · `<나이>에는 <난이도>을 추천해요` | 잠금 아님 문구 동반 |
| 국어 학습 | `맞춤법 퀴즈` · `자모 받아쓰기` · `어휘 관계` · `읽기` · `배치 진단` · `오류 유형 집중` | 기존 이름 유지 |
| 수학 학습 | `오늘의 수학` · `단원 학습` · `수학 복습` | `단원 학습`은 기존 26유닛 목록의 새 진입 이름 |
| 영어 학습 | `소리·글자` · `단어 듣기` · `짧은 문장` · `하트워드 220` | `소리·글자` = 기존 파닉스(gpc) |
| 영어 단계 | `E0`~`E6` + `세부 단계로 바로 시작` | 단계 이름(E0 알파벳 소리 등)은 `EN_STAGE_CARDS` 유지 |
| 하트워드 단계 | `Pre-Primer` · `Primer` · `Grade 1` · `Grade 2` · `Grade 3` | Dolch 단계명 유지 |
| 오류 유형 | `모음 ㅐ·ㅔ` · `받침·소리` · `된소리` · `어법·형태` · `사이시옷` · `외래어` · `헷갈리는 쌍` | 기존 유지 |

## Component Reuse Map

| Component | Used on | Behavior differences |
|-----------|---------|----------------------|
| `.subject-back` (`#path-back` · `#ko-readlist-back` · `#ko-back`·`#ma-back`·`#en-back`) | 과목 홈, Level 3, 읽기 목록 | 과목 홈에서는 허브로, Level 3 에서는 과목 홈으로 |
| `.path-band` (`pathBandHtml()`) | 모든 Level 3 (`#path-level`, `#ko-readlist`) | 칩 클릭 → `setBand` + `applyRecoTierToPath` + `pathRender` (읽기는 필터도 추천 레벨로) |
| `.path-tier` (`pathTierCardHtml()`) / `.level-card`(맞춤법) | Level 3 난이도 카드 | 추천 `.is-reco` + 배지. `units` 는 클릭 시 목록 필터(`is-sel`), 나머지는 시작. `cat`·`units`·`hw` 는 `전체` 포함 4장 |
| `.subject-head` (`#ko-head`,`#ma-head`,`#en-head`) | 과목 홈 | 나이 뱃지·추천 문구·통계·복습 바로가기 패턴 통일(내용은 과목별) |
| `.ko-mode-card` / `.en-mode` 학습 카드 | 국어 홈(`#ko-modes`), 수학 홈(`#ma-modes`), 영어 홈(`#en-modes`) | 같은 카드 시각 언어(아이콘+이름+수치+추천 안내) |
| band 칩 `.band-chip` | 허브(`#hub-greet`), Level 3(`#path-band-row`) | 허브는 `data-band`, Level 3 은 `data-path-band` (같은 `setBand`) |
| 세부 단계 칩 `.en-stage-chip` | 영어 gpc·word·sent Level 3 | `pathStageChipTap()` — gpc E0 만 하위 활동 표시, 나머지는 라운드 시작 |
| `#en-hw` (`enHwPathHtml()`) | 영어 하트워드 Level 3 | 기존 마크업 그대로 Level 3 안으로 이동 |
| `#level-grid` `.level-card` | 국어 맞춤법 Level 3 | 기존 그림 카드·최고 기록 표시 유지 + 추천 배지 |
| `#ma-unit-list` `.ma-unit` | 수학 단원 학습 Level 3 | 기존 유닛 카드(번호·제목·교육과정 코드·마스터 바·최고 기록) 재사용 + `data-ma-diff` |
| `.ko-read-card` · `[data-read-filter]` | 읽기 Level 3 | 기존 카드·필터 칩을 난이도 카드 스타일로 통일 |
| 풀이/결과 화면 (`#screen-play`, `#ko-play`, `#ma-play`, `#en-play`, 결과 버튼 `res-home`·`kores-home`·`mares-home`·`enres-home`) | 전 학습 | `○○ 홈으로` 는 과목 홈, `과목 고르기` 는 허브 |

## 2026-12-28 수학 홈 변경 — '오늘의 수학' 제거 · 단원 학습 펼침

**요청**: "“오늘의 수학” 없애고, 단원학습 내용을 풀어해쳐서 학습목록 보여주도록".

**변경 전**: `#ma-home` → `#ma-modes` 에 학습 카드 3장(`오늘의 수학` `#ma-learn-daily` · `단원 학습` `#ma-learn-units` · (복습 대기 시) `수학 복습` `#ma-learn-review`). 26유닛은 `단원 학습` Level 3 의 난이도 칩(쉬움/보통/어려움/전체) 뒤에만 보였고, 홈에는 유닛 카드가 0장이었다.

**변경 후**:
1. **오늘의 수학 UI 완전 제거** — `#ma-learn-daily`·`data-ma-learn="daily"` 카드 삭제. 내부 함수 `startMathDaily`·`pathOpen('ma','daily')` 와 풀이 화면 라벨(`ma-mix`)은 기존 테스트 호환을 위해 남기고 `CWQ_TEST.ma = { open, startDaily, startUnit }` 로만 접근한다.
2. **단원 학습을 홈에 펼침** — `#ma-modes` 가 단원의 실제 `group` 값(`age5`·`age6`·`g1`·`g2`·`g3`, `math-units.js`)으로 묶인 5개 그룹 섹션 `section.ma-group[data-ma-group-block]`을 접힘 없이 곧바로 나열한다. 각 그룹 헤더 `button.ma-group-head#ma-learn-units-<group>[data-ma-group][data-ma-group-tier][data-ma-learn="units"]` 에는 밴드 이름(`만 5세 누리과정`·`만 6세 초1 직전`·`초1`·`초2`·`초3`), 추천 tier 그룹의 `내 나이 추천` 배지, `N단원 · 난이도`, 단원 short 이름 나열, `단원 a~b · 스킬 N개` 가 보이고, 그 아래에 26개 단원 카드 `button.ma-unit[data-ma-unit][data-ma-tier]`(번호·제목·short·스킬 수, 현재 밴드 단원 `.is-band`+`내 단계`, 복습 대기 `.ma-due-dot`)가 모두 펼쳐져 있다.
3. **탭 연결** — 그룹 헤더 → 기존 통일 Level 3 `pathOpen('ma','units',{tier: bandToTier(group), group})`(나이 칩 6 · 난이도 4칩 · 추천 배지 · 그 tier 유닛 목록). 단원 카드 → `pathOpen('ma','units',{tier: maUnitTier(unit), unit})` → 같은 Level 3 에서 해당 유닛이 `.is-focus`(`#ma-unit-<id>`, `aria-current="true"`)로 강조되고 화면 가운데로 스크롤된다. Level 3 에서 난이도 칩을 바꾼 뒤 유닛을 누르면 기존처럼 `startMathUnit(unit, diff)`.
4. **복습 카드 유지** — 복습 대기 카드가 있을 때만 맨 아래 `#ma-learn-review`(수학 복습) 표시(기존 규칙 그대로). `#ma-head-review` 도 유지.
5. **검증** — `tools/test_entry_path.py` 66/66 · `tools/test_phase_a.py` 121/121 · `tools/test_phase_b1..c1`/`d`/`b0`/`optimization`/`en_pic300`/`en_audio_pic`/`v40` 전부 통과 · `tools/verify_entry_path.py` Playwright 195/195 · 신규 `tools/verify_ma_home.py` 24/24(360×640·390×720·412×780: 가로 스크롤 0px · 콘솔 오류 0 · 버튼 ≥44px · 스크린샷 `/workspace/downloads/en-pic300-shots/ma-home-flat-360.png`·`-390.png`·`-412.png`). `sw.js` 캐시는 이 배포에서도 `mallang-word-quiz-v5` 그대로(index.html 은 network-first).

---

## Content Growth Plan

- 콘텐츠는 과목별 데이터 파일로만 늘어난다(`imgdata-*.js` 국어 맞춤법 1,000+, `ko-vocab.js` 300, `ko-read.js` 40, `math-units.js` 26유닛·54스킬, `en-audio-e0..e6/hw.js` 단어 600·하트워드 220).
- 난이도 카드의 수치는 `pathKoLevelCount`·`pathVocabLevelCount`·`pathDictTierCounts`·`pathReadFilterCount`·`pathMaSkillCount`·`pathEnTierStats` 로 데이터에서 즉석 계산하므로 문항이 늘어도 레이아웃 변경 없이 반영된다.
- Level 3 목록(읽기 40편·단원 26유닛·하트워드 220단어)은 기존처럼 한 화면에 그리며, 하트워드는 220목록을 `<details>` 로 접어 둔다. 증가 시 접힘/페이지 분할 패턴을 그대로 확장한다.
- 국어 문제 수가 크게 늘어도 Level 2 학습 카드는 고정 5장 + 유형 7장, 수학은 2~3장, 영어는 4장으로 Level 2 가 불어나지 않는다.

## URL Strategy

- URL 라우팅 없음 — 단일 `index.html` 의 뷰 상태 전환(`state.subject`, `state.path`, `state.koScreen` 등).
- GitHub Pages 호환: 모든 `<script src>`·`<img>`·`<audio>`·`manifest`·`sw.js` 자산 경로가 상대 경로(`./` 또는 파일명)라 하위 경로(`https://mixqz.github.io/claw-word-quiz/`)에서도 동작한다.
- 딥링크: `#d=<type>|<arg>` 해시 토큰(`ko-dict|`, `ko-vocab|`, `ko-read|L2`, `ko-cat|vowel`, `ma-unit|…`, `en-word|E2` 등)은 기존대로 해당 학습을 바로 연다.
- 저장: `localStorage` 키 접두사(`cwq_`·`cwma_`·`cwen_`)와 기존 52키를 바이트 동일하게 보존한다. 이번 개편으로 새 저장 키는 없다(`cwq_band` 재사용).
- 서비스 워커 캐시: `sw.js` `CACHE = 'mallang-word-quiz-v5'` (2026-12-28 영어 300단어 음원 스프라이트 배포에서 v4→v5).
