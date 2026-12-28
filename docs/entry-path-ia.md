# Information Architecture: 말랑 낱말 퀴즈 — 진입경로 통일 (과목 → 학습 → 난이도·나이)

> 작성 2026-12-27 · **갱신 2026-12-28 (1~2탭 전면 리뉴얼 — 아래 「0-A」 절이 현재 구조이며, 이후 절은 2026-12-27 3단계 구조의 배경 기록이다)** · 대상 앱: 말랑 낱말 퀴즈 (`index.html` 단일 페이지, 오프라인 PWA + GitHub Pages)
> 관련 문서: `docs/kor-eng-math-master-plan.md` (콘텐츠 기준), `docs/code-review-optimization.md` (번들·성능 기준)
> 설계 기준: `custom-skills/information-architecture` 템플릿 · `custom-skills/ui-ux-pro-max`(44px 터치·대비 4.5:1·모바일 우선) · `skills/mini-app`(localStorage 보존·상대 경로·외부 URL 없음)

## 0-A. 2026-12-28 — 1~2탭 전면 리뉴얼 (현재 구조)

**목표**: 「앱 열자마자 1탭, 원하는 코스도 최대 2탭」 — 상업용 키즈 교육 앱(듀오링고 키즈·칸아카데미 키즈)처럼 첫 화면에서 바로 놀잇감(이어하기)이 보이고, 과목 전환·난이도 변경이 화면 이동 없이 1탭으로 끝나게 했다. 기존 3단계(허브 → 과목 홈 → 난이도 Level 3) 왕복을 없앴다.

### 전/후 진입 경로(탭 수)

| 코스 | 이전(3단계 IA) | 지금(1~2탭 IA) |
|------|------------------|-------------------|
| 이어서 하던 학습 | 허브 → 과목 카드 → 학습 카드 → (Level 3) → 난이도 카드 → 문제 (**4~5탭**) | 통합 홈 「이어하기」 CTA 1탭 → 문제 (**1탭**) |
| 국어 맞춤법 퀴즈 | 허브 → 국어 홈 → 맞춤법 카드 → Level 3 난이도 → 문제 (**3~4탭**) | 통합 홈(국어 기본) → 「맞춤법 퀴즈」 카드 → 문제 (**1탭**) |
| 국어 받아쓰기 · 짧은 글 읽기 | 허브 → 국어 홈 → 카드 → (Level 3) → 문제 (**3~4탭**) | 국어 탭 → 카드 → 문제/읽기 목록 (**1~2탭**) |
| 국어 보조(어휘 관계 · 배치 진단 · 오류 유형 7종) | 국어 홈 카드/유형 카드 → Level 3 → 문제 | 더 보기(보조 학습) 안 → 카드 → (보조 난이도 화면) → 문제 (**2~3탭**) |
| 수학 단원 학습 | 허브 → 수학 홈 → 단원 카드 → Level 3 유닛 → 문제 (**3~4탭**) | 수학 탭(단원 펼침) → 단원 카드 → 문제 (**2탭**, 내 나이 그룹이 맨 위) |
| 영어 그림 낱말 300 | 허브 → 영어 홈 → 카드 → Level 3 난이도 → 문제 (**3~4탭**) | 영어 탭 → 히어로 카드 → 문제 (**2탭**) |
| 영어 소리·글자 · 하트워드 220 | 허브 → 영어 홈 → 카드 → Level 3 → 문제 (**3~4탭**) | 영어 탭 → 카드 → 문제 (**2탭**) |
| 영어 보조(짧은 문장 · 단어 듣기(최소대립쌍) · 하트워드 단계·목록) | 영어 홈 카드/섹션 → Level 3 → 문제 | 더 보기(보조 학습) 안 → 카드 → 보조 난이도 화면 → 문제 (**2~3탭**) |
| 난이도 변경 | 뒤로 가기 → Level 3 → 다른 난이도 → 문제 (**2~3탭**) | 풀이 화면 상단 난이도 칩(쉬움/보통/어려움) **1탭** → 새 판 (수학은 단계 칩 1·2·3 + 「다음 단원 →」) |
| 나이/학년 변경 | 과목 홈 → Level 3 상단 band 칩 | 통합 홈 헤더 나이 알약 6개 **1탭** (또는 보조 난이도 화면·읽기 목록의 band 칩) |

### 통합 `학습` 홈 (하단 내비 4탭: **학습 · 복습 · 도감 · 보호자**)

하단 독의 `data-tab` 값은 기존(`today`·`review`·`dex`·`records`) 그대로 두고 라벨/아이콘만 바꿨다 — 2026-12-28 개편 후 `today` 라벨이 「오늘」에서 「학습」으로, `records` 라벨이 「기록」에서 「보호자」로 바뀌었다.

1. **상단 슬림 헤더** `header.brand` — 앱 이름 + 스트릭 배지 `#streak-badge`(`#streak-num`). (기존 태그라인 `<p>` 제거)
2. **나이 선택 알약** `#hub-greet .band-chip[data-band]` 7개(만 4세·만 5세·만 6세·만 7세·초1·초2·초3 — v9에서 만 4세 추가, 0-C 참고) — 1탭 변경 → `setBand()` → `cwq_band` 1건 쓰기 → 세 과목 탭 추천·패널이 즉시 갱신. 360px에서도 스크롤 없이 7개가 한 줄에 들어간다.
3. **히어로 CTA 1버튼 「이어하기 / 바로 시작하기」** `#hub-today > button#continue-cta` (`data-testid="continue-cta"`, `#continue-title`·`#continue-sub`)
   - 최근 풀던 코스 기억: 메모리 `state.lastCourse`(방금 푼 코스) → 없으면 최신 비복습 `cwq_history_*` 항목의 `mode`/`sub`/`tier` 로 복원 → 첫 사용자는 `defaultFirstCourse()`(만 5·6세·영어 국면=「그림 낱말 300 easy」, 그 외=「맞춤법 퀴즈 내 나이 난이도」).
   - **새 저장 키 없음**: 이어하기용 전용 키를 만들지 않는다.
4. `#hub-today` 나머지: 복습 대기 줄(`#hub-review-cta`/`data-testid=due-line`) + 접힌 `<details id="hub-today-more">` 안에 오늘 기록(3타일 `#summary-strip`)·하루 상한(10/15/20분 `.cap-chip[data-cap]`)·주간 요약(`#hub-week-summary`).
5. **과목 세그먼트 탭** `#subject-tabs .subject-tab.subj-ko|ma|en[role=tab][data-subject]` — `국어 · 수학 · 영어` 1탭 전환.<br>각 탭에 추천 배지 `[data-testid=hub-reco-<subj>][data-reco-tier]`("초1 · 보통"). `openSubject()` 가 `state.subject` 만 바꾸고 아래 패널(`#ko-home`/`#ma-home`/`#en-home`)을 제자리에서 스왑 — **새 화면으로 넘어가지 않는다**.
6. **국어 패널** `#ko-home.subj-panel.subj-ko` — 핵심 3코스만:
   - `#ko-modes [data-ko-mode]`: `맞춤법 퀴즈`(quiz) · `받아쓰기`(dict) · `짧은 글 읽기`(read). 카드마다 큰 아이콘 + 굵은 이름 + 한 줄 설명 + 진행률 `.mini-bar` + 추천 난이도 문구.
   - 접힌 `<details class="more-learning" id="ko-more"><summary>더 보기 (보조 학습)</summary>` 안: `#ko-aux-modes` 2카드(`어휘 관계 300` vocab · `배치 진단 12문항` diag) + 오류 유형 7장 `.ko-cat-section#ko-cat-section` · `#cat-grid .cat-card[data-cat]`.
   - 맨 아래 슬림 현황 카드 `#ko-head` (나이 뱃지 `[data-testid=ko-head-band]` · "추천 난이도: 보통" · 맞춤법 마스터 · 복습 바로가기 `#ko-head-review`).
7. **수학 패널** `#ma-home.subj-panel.subj-ma` — **「오늘의 수학」 UI 없음**(내부 `ma-mix` 경로는 `CWQ_TEST.ma.open` 으로만 유지). 5그룹(`age5`·`age6`·`g1`·`g2`·`g3`)과 26단원 카드 `button.ma-unit[data-ma-unit][data-ma-tier]` 를 접힘 없이 펼친다.
   - **내 나이 그룹 맨 위 + 하이라이트**: `myMaGroup(bandId)`(만 7세→`g1`) 그룹을 `maGroupOrder()` 맨 앞으로 올리고 `section.ma-group.is-mine[data-ma-group-block]`.
   - 단원 카드 탭 → `startMathUnit(id, PATH_TIER_DIFF[추천])` **곧장 문제** (Level 3 없음).
   - 그룹 헤더의 `단계별 보기 ›` `button.ma-group-more#ma-learn-units-<gid>[data-ma-learn=units][data-ma-group][data-ma-group-tier]` → 보조 난이도 화면 `#path-level`(4칩 + 유닛 목록).
   - 복습 대기 있을 때만 `#ma-learn-review` 카드.
8. **영어 패널** `#en-home.subj-panel.subj-en` — 핵심 3코스:
   - `#en-modes [data-en-learn]`: **`그림 낱말 300` 히어로 카드** `#en-learn-pic.en-pic-hero`(대표 클레이 썸네일 + `.en-audio-badge` "Kore 오프라인 음원" + `.en-pic-n-badge` "300단어" + 진행률) · `소리·글자` `#en-learn-gpc` · `하트워드 220` `#en-learn-hw`.
   - 접힌 `<details id="en-more">` 안: `#en-aux-modes [data-en-learn]` 3카드 — `짧은 문장`(sent) · `단어 듣기 (최소대립쌍)`(word) · `하트워드 220 단계·목록`(hwlist → `pathOpen('en','hw')` 로 220 목록·#en-start-hw 유지) + `#en-roadmap` 로드맵.
   - 현황 카드 `#en-head`(나이 뱃지 `[data-testid=en-head-band]` · 통계 행 `[data-stat-row=en-head]` · 복습 바로가기 `#en-head-review`) · 오디오 점검 도구 `#en-spike`(접힘).
9. **풀이 화면 상단 툴바 난이도 칩** — 모든 풀이 화면 `.progress` 위에 `.play-tiers`:
   - `#quiz-tiers`(맞춤법·오류유형) · `#ko-play-tiers`(받아쓰기·어휘) · `#ma-play-tiers`(수학: 단계 `.play-tier[data-ma-diff=1|2|3]` + `#ma-next-unit` "다음 단원 →") · `#en-play-tiers`(그림 낱말·소리·글자·하트워드: 난이도 칩 + 세부 단계 칩 `[data-en-stage-chip]`/`[data-en-word-chip]`/`[data-hw-level]` + `#en-play-hw-all` "전체 220").
   - 칩은 `.play-tier[data-path-tier][data-play-tier]` `.is-on`(현재) / `.is-reco`(내 나이 추천 ★) — 1탭이면 같은 학습을 다른 난이도로 **새 판** 시작.
10. **보조 난이도 화면 `#path-level` / 읽기 `#ko-readlist`** 는 삭제하지 않고 그대로 둔다 — 더 보기 보조 학습·그룹 `단계별 보기`·E0 알파벳 선택·기존 테스트/CWQ_TEST 호환용. **메인 동선(핵심 카드·수학 단원 카드)에서는 0회 노출된다.**
11. **결과 화면**: `#res-home` 「학습 홈으로」 · `#mares-home` 「수학 탭으로」 · `#enres-home` 「영어 탭으로」 — 과목 홈이 곧 통합 홈의 탭 패널이므로 `*-hub`(과목 고르기) 버튼은 제거(`#mares-hub`·`#enres-hub` 없음).
12. **옛 뒤로가기 제거**: `#ko-back`·`#ma-back`·`#en-back` 및 `#subject-grid`/`.subject-card` 없음.
13. **`CWQ_TEST` 확장**: `CWQ_TEST.continueCourse()` · `CWQ_TEST.lastCourse()` · `CWQ_TEST.path.open(subject, learn, opts)`(보조 난이도 화면 열기) · `CWQ_TEST.state().lastCourse`.

### 보존·검증

- 보존: 그림 낱말 300 클레이 그림(`en-imgdata-pic-1..4.js`) + `Kore` 단일 목소리 오프라인 음원(`en-audio-pic-easy/mid/hard.js`) · 문장제 테이프 모델(`svgTape`/`m_word2step`) · 기존 `localStorage` 키 체계(새 저장 키 0, 로드 무쓰기 — 52키 fixture 바이트 동일) · 기존 내부 함수/`CWQ_TEST` 훅.
- `sw.js` `CACHE = 'mallang-word-quiz-v6'`.
- 테스트: 신규 `tools/test_simple_ux.py`(32검사) · `tools/verify_simple_ux.py`(Playwright 360×640·390×720·412×780, 120검사, 스크린샷 `/workspace/downloads/simple-ux-shots/`) · 기존 퀵JS 스위트 전부 통과(아래 표).

| 도구 | 결과 |
|------|------|
| `tools/test_simple_ux.py` (신규) | 32 / 32 |
| `tools/test_entry_path.py` | 71 / 71 (새 1~2탭 구조 기준으로 갱신) |
| `tools/test_phase_a.py` | 123 / 123 |
| `tools/test_phase_b0.py` | 111 / 111 |
| `tools/test_phase_b1.py` | 130 / 130 |
| `tools/test_phase_b2.py` | 203 / 203 |
| `tools/test_phase_b3.py` | 245 / 245 |
| `tools/test_phase_b4.py` | 82 / 82 |
| `tools/test_phase_c1.py` | 101 / 101 |
| `tools/test_phase_d.py` | 73 / 73 |
| `tools/test_v40.py` | 215 / 215 |
| `tools/test_optimization.py` | 47 / 47 |
| `tools/test_en_pic300.py` | 34 / 34 |
| `tools/test_en_audio_pic.py` | 24 / 24 |
| `tools/verify_simple_ux.py` (Playwright) | 120 / 120 |

---

## 0-C. 2026-12-28 — 만 4세 연령대 + 🐣 만 4세 놀이터 5종 (sw.js v9)

**요청**: `"만4세의 학습도 추가해줘. 더 놀이스러운 학습 컨텐츠들로."`

### 7단계 연령대(만 4세~초3)
- `math-units.js` BANDS 맨 앞에 `{ id:'age4', name:'만 4세', sub:'놀이 입문', roundSize:5, capMin:10 }` → 홈 나이 알약 **7개**(`만 4세·만 5세·만 6세·만 7세·초1·초2·초3`). 360px에서도 한 줄 · 잘림 0 · 가로 넘침 0px (`#hub-greet .band-chip` 폰트 12px → ≤380px 11px · gap 3px/2px).
- `bandToTier('age4') → 'easy'`, `myMaGroup('age4') → 'age5'`(수학은 누리 입문 그룹이 맨 위 `is-mine` + `내 나이 추천`, age5 단원 카드에 `내 단계`) — 추천 배지·문구는 `band.name` 을 그대로 써서 "만 4세 · 쉬움"으로 표시.
- `#profile-sheet` 아이 추가/수정 · 보호자 대시보드 · 백업 v2: `D_BAND_IDS` 첫 항목에 `age4` → 나이 칩 7개, `cwq_c2_band='age4'` 저장·복원·표시.
- **첫 사용자 이어하기 CTA**: `defaultFirstCourse()` 가 age4 면 `{ sub:'play', learn:'count', tier:'easy' }` → "바로 시작하기 · 놀이 · 1~5 개수 세기 놀이 · 쉬움 · 6문제" 1탭 즉시 플레이. age5·age6 의 기존 첫 코스(영어 그림 낱말 300)는 그대로.

### 🐣 만 4세 놀이터 5종 (`toddler-play-data.js` · `toddler-play.js`)
- 기존 놀이 5종과 **같은 화면 `#pg-play`·`#pg-result`**, 같은 기록 체계(`cwq_history_*` · `sub:'play'` · `mode:'play-<id>'` · 다자녀 네임스페이스)를 쓴다. 호스트는 `pgStart()` 에서 `CWQ_TODDLER_ENGINE.hasGame()` 으로 라우팅, `listHistory()`·`courseFromHistory()`·`pgGameMeta()` 도 만 4세 게임을 인식. **새 저장 키 0**.
- `#play-home` 에 `#toddler-modes` 추가 — 만 4세면 **맨 위 `🐣 만 4세 놀이터`**(DOM 순서 + `.is-top`)로 5카드 하이라이트, 다른 나이면 기존 놀이 5종 아래 섹션에서 그대로 플레이 가능(내 나이 추천 난이도로 시작).
- 판당 5~6문항(메모리는 1판 = 1보드) · 상단 난이도 칩 `쉬움/보통/어려움`(age4 기본 `쉬움`).
- 만 4세 UX: 짧은 한 줄 지시문 + 시각 힌트 · 큰 터치 타겟(선택지·카드·숫자·그림 ≥64px) · 타이머·빨간 X·실패 벌칙 없음. 틀리면 부드러운 흔들림(`.is-tryagain`, `ttWobble`) + "다시 찾아볼까?"(`.feedback.soft`, hint 색)만 보여 주고 **같은 문제에서 계속 재시도**. 첫 시도 정답만 점수에 더한다. 정답은 팝(`ttPop`) + `celebrateCorrect` + 다음 버튼.
- 리소스: 기존 클레이 그림 재사용(memory·same 38항목 + size clay 변형) + 인라인 SVG · **이미지 생성 0 · 외부 요청 0**.

| 게임 | id | 문항 · 난이도 | 인터랙션 |
|------|----|---------------|----------|
| 색깔 짝꿍 찾기 | `color` | 6문항 · 8색(빨강·주황·노랑·초록·파랑·보라·분홍·갈색) · easy 3보기(같은 모양 버블) / mid 4보기(사물) / hard 4보기 중 **같은 색 두 개** 찾기 | 큰 색 스와치 + "빨간색을 찾아 톡!" → 같은 색 버블·사물을 누르면 팡(`.is-found`·`.is-pop`) |
| 크기 비교 놀이 | `size` | 6문항 · 변형 18개(easy 6 · mid 6 · hard 6) — 크다/작다(공·풍선·별·꽃·아이스크림·클레이 고양이/강아지) · 길다/짧다(연필·리본) · 높다/낮다(블록 탑·나무) | 큰 SVG/클레이 그림 나란히(정규화 비율) · easy/mid 2지선다 · hard 3지선다(가장 큰/작은/긴/짧은/높은/낮은) |
| 동물·사물 짝짓기 | `memory` | easy 2×2(2쌍) · mid 2×3(3쌍) · hard 2×4(4쌍) | 3D 카드 뒤집기(`rotateY`) · 짝 맞으면 빛나며 고정 + 칭찬 · 틀린 짝은 0.9초 뒤 부드럽게 다시 뒤집힘 · 완료 시 별 3개 |
| 1~5 개수 세기 놀이 | `count` | 6문항 · easy 1~5 / mid 1~7 / hard 1~10 · 숫자 보기 easy 3 / mid·hard 4 | 그림(사과·별·오리·하트·풍선·꽃·물고기·쿠키)을 하나씩 톡톡 → 1,2,3… 번호 배지 + 큰 `센 개수` 카운터(다시 누르면 빼고 번호 다시 매김) → 큰 숫자 버튼(≥64px) |
| 같은 그림 · 다른 하나 | `same` | 6문항 · easy 다른 그림 3개 중 1(같은 그림 2) · mid 다른 그림 4개 중 1 4문항 + 쌍둥이 2문항 · hard 쌍둥이 6문항(회전 ±8~16° · 좌우 뒤집힘 섞기) | 기존 클레이 그림 · 다른 하나 찾기 / 위 기준 그림과 똑같은 그림 찾기 |

- **결과 화면**: 별점(100% 3 · ≥50% 2 · else 1 / memory 완료 3) · 점수 · "다시 해 보면 좋을 것"(부드러운 문구) · 다시 하기 · 놀이 탭으로. 새 기록은 기존 `cwq_history_*` 에만.
- **검증**: 신규 `tools/test_age4.py` **81/81** · `tools/verify_age4.py` Playwright **로컬 165/165 · 라이브 168/168** (라이브 sw v9 캐시 확인 3건 포함) — (360×640·390×720·412×780 — 나이 알약 7개 잘림 0·놀이터 맨 위·5종 실제 응답·터치 ≥64px·가로 스크롤 0px·콘솔 오류 0; 스크린샷 `/workspace/downloads/age4-shots/`: `360-home-age4.png`·`360-play-age4-top.png`·`360-game-color.png`·`360-game-size.png`·`360-game-memory.png`·`360-game-count.png`·`360-game-same.png`) · 기존 스위트 전부 통과.
- **새 파일**: `toddler-play-data.js`(8.8KB) · `toddler-play.js` · `tools/build_toddler_data.py` · `tools/test_age4.py` · `tools/verify_age4.py`. **`sw.js` CACHE `mallang-word-quiz-v9`** + ASSETS 등록.

---

## 0-B. 2026-12-28 — 놀이 학습 5종 추가 (`놀이` 4번째 탭 · sw.js v7)

**요청**: `#33 그림자 맞추기`, `#29 도형 퍼즐`, `#30 패턴 이어 붙이기`, `#13 3컷 순서 배열`, `#41 생활 안전 O/X` — "후속작업으로, 너가 지금 언급한 것들 모두 이 앱에 넣도록 해. 충분히 다양한 학습 경험을 할 수 있도록 신경써서."

### IA 변경 — 과목 탭 4개(`국어 · 수학 · 영어 · 놀이`)

- `#subject-tabs` 가 `grid-template-columns: repeat(4, minmax(0, 1fr))` 로 360px 폭에서도 4탭이 **한 줄**에 들어온다(탭 내부 가로 스크롤 0px · 탭 높이 64px).
- 4번째 탭 `#subject-tab-play.subj-play` — 라벨 `놀이`, 시그니처 컬러 앰버(라이트 `#FFF1C9/#7A4E00`, 다크 `#4A3610/#FFE6A8`). 추천 배지 `[data-testid=hub-reco-play][data-reco-tier]` 는 다른 과목과 같은 `나이 · 난이도` 표기.
- `#play-home.subj-panel.subj-play` → `#play-modes` 에 **클레이 코스 카드 5장** `button.pg-card[data-play-game]`:

| 순서 | 게임 | id | 번호 | 한 줄 설명 | 시그니처 |
|------|------|----|------|-----------|---------|
| 1 | 그림자 맞추기 | `shadow` | #33 | 까만 그림자를 보고 어떤 물건일까 찾아봐 | 슬레이트 블루 · 고양이 실루엣 아이콘 |
| 2 | 도형 퍼즐 | `shape` | #29 | 빈칸에 맞는 도형을 찾고, 모양을 이어 붙여요 | 민트 · 기하 도형 아이콘 |
| 3 | 패턴 이어 붙이기 | `pattern` | #30 | 알록달록 규칙을 찾아 다음 모양을 이어 붙여요 | 앰버 · 구슬 아이콘 |
| 4 | 3컷 순서 배열 | `story` | #13 | 세 장면을 차례로 눌러 이야기 순서를 맞춰요 | 라벤더 · 이야기 3컷 아이콘 |
| 5 | 생활 안전 O/X | `safety` | #41 | 안전한지 위험한지 O와 X로 골라요 | 그린 · 체크/안전 아이콘 |

- 카드마다 **대표 아이콘 · 이름 · 번호 · 한 줄 설명 · 추천 난이도(나이 연동) · 진행률**(`.mini-bar`, 최근 기록의 최고 정답률) · 완료 판수/최고 점수. 카드 **1탭 → 중간 화면 없이** `#pg-play` 로 바로 시작.
- **나이 연동**: `bandToTier(getBandId())` — 만 5·6세 → `easy`, 만 7세·초1 → `mid`, 초2·초3 → `hard`. 추천은 잠그지 않는다.
- **이어하기 CTA**: 마지막으로 플레이한 놀이(`state.lastCourse = { sub:'play', learn:<gameId>, tier }`) 또는 최신 `cwq_history_*`( `sub:'play'`, `mode:'play-<gameId>'`, `game`, `tier`)를 복원 → `이어하기 · 놀이 · <게임 이름> · <난이도> · N문제`. **새 저장 키 없음.**
- 하단 고정 4탭(`학습 · 복습 · 도감 · 보호자`) 그대로.

### 놀이 풀이 화면 `#pg-play`

- 구조: `.play-top`(`#pg-btn-quit` · `#pg-play-chip` · `#pg-play-count`) → `#pg-play-tiers`(상단 콤팩트 난이도 칩 3개: `쉬움/보통/어려움` · `.play-tier[data-pg-tier][data-path-tier][data-play-tier]` · 현재 `.is-on` · 추천 `.is-reco ★` · **1탭 새 판**) → `#pg-progress` → `.pg-grid`(`#pg-stage` + `.pg-side` 의 `#pg-prompt` · `#pg-choices` · `#pg-feedback`).
- 피드백은 기존 풀이와 같은 `showAnswerFeedback` · 고정 `#next-bar`(`#btn-next`) 를 공유한다. 결과는 `#pg-result`.

| 게임 | 문제 구성 | 인터랙션 |
|------|-----------|----------|
| `shadow` | 판당 8문항 · 풀 74단어(기존 클레이 그림 재사용 + 사전 추출 실루엣 220px WebP 74개) · easy 3지선다 정방향(다른 주제) · mid 4지선다 정방향(같은 주제·비슷한 모양) · hard 4지선다 + 좌우반전 또는 ±15~25° 회전 | 보기 그림 2×2/3열 탭 → 정답 공개 시 실루엣이 부드럽게 사라지고 **진짜 컬러 클레이 그림**이 짠! (`prefers-reduced-motion` 존중). 실루엣 `alt="그림자"`, 보기 `alt=""`·`aria-label="N번 그림"` |
| `shape` | 30문항(easy 10 · mid 10 · hard 10) · 3유형 혼합: **A 빈칸 조각**(점선 빈칸에 맞는 도형 · easy 5·mid 4·hard 3) · **B 특징 보고 찾기**(변/꼭짓점·힌트 · easy 5·mid 3·hard 3) · **C 합치기/나누기**(세모 2개→마름모, 원 반→반원, 네모 대각선→세모 … mid·hard) · 10가지 SVG 도형(원·세모·네모·직사각형·마름모·오각형·육각형·별·하트·반원) | 도형 카드 탭(3/4지선다) · 정답 도형에 해설(`why`) |
| `pattern` | **36개 규칙 변형**(easy 8 · mid 14 · hard 14) + 시드 생성기로 매 판 새로움(판당 8문항) · easy: AB·AAB·ABB·ABA(색 또는 모양 1속성) · mid: ABC·AABB·**중간 빈칸** · hard: 색+모양 이중 규칙 · 크기 커짐/작아짐 · ABCD · 45°/90° 회전 · 중간 빈칸 | 패턴 줄의 `?` 빈칸에 들어갈 SVG 토큰 탭(3/4지선다) · 규칙 설명 피드백 |
| `story` | **18개 오리지널 3컷 이야기**(easy 6 · mid 6 · hard 6 · 판당 6문항) — 씨앗→꽃 / 아침 준비 / 구름→비→무지개 / 알→병아리→닭 / 손 씻기 / 사과 먹기 / 케이크 / 눈사람 / 우산 / 버스 / 빨래 / 편지 / 토마토 / 종이비행기 / 해바라기 / 학교 준비 / 이 닦기 / 생일 · 각 컷마다 인라인 SVG 일러스트 + 난이도별 짧은 캡션(18컷 SVG × 3 = 54장면) | **드래그 없이 카드 탭으로 1 → 2 → 3 번호 붙이기**(다시 탭하면 해제 `·`) → 세 장 채우면 `#pg-story-check` 활성 → 채점 후 틀린 컷 `.is-wrong` 표시 + 세 컷 모두 `.is-right-order` 와 `정답 N번` 배지로 **올바른 순서 하이라이트** + 올바른 순서 문장 피드백 |
| `safety` | **36개 문항**(easy 12 · mid 12 · hard 12 · 판당 8문항) — 교통·집 안·외출·공공장소·재난·응급 4영역 · 상황마다 인라인 SVG 상황 카드 + 큰 **O(안전해요) / X(위험해요)** 버튼(높이 86px ≥ 64px) | O/X 탭 → 즉시 `"X가 정답! <이유>"` 한 줄 이유 + `실천 규칙` 표시 |

### 저장 · 파일 · 검증

- **새 저장 키 0**: 기록은 기존 `cwq_history_<ts>` 에 `{ sub:'play', mode:'play-<gameId>', game, tier, score, total, t }` 로 남고, `cwq_streak` 만 갱신한다. `listHistory()` 가 `sub:'play'` 를 인식해 `courseFromHistory` → 이어하기로 이어진다. (52키 fixture 바이트 동일 · 로드/탐색 무쓰기 유지.)
- **새 파일**: `play-games-data.js`(321,721B — 5게임 데이터 + 실루엣 74개 WebP 98,226B 인라인) · `play-games.js`(46,734B — 엔진) · `tools/build_play_data.py`(데이터 빌더 · 기존 클레이 그림에서 GrabCut 실루엣 추출) · `tools/test_play_games.py` · `tools/verify_play_games.py`.
- 추가 이미지/오디오 생성 **0** (기존 clay 그림 + 인라인 SVG만).
- **`sw.js` CACHE `mallang-word-quiz-v7`** + ASSETS 에 `play-games-data.js` · `play-games.js` 추가.
- **검증**: `tools/test_play_games.py` 66/66 · `tools/verify_play_games.py` Playwright 144/144 (360×640·390×720·412×780: 4탭 한 줄·가로 스크롤 0px·콘솔 오류 0·터치 ≥44px·정답 누설 0·5종 실제 응답→피드백→결과; 스크린샷 `/workspace/downloads/play-games-shots/`: `360-home-play.png`·`360-game-shadow.png`·`360-game-shape.png`·`360-game-pattern.png`·`360-game-story.png`·`360-game-safety.png`) · 기존 스위트 전부 통과(`test_simple_ux` 32 · `test_entry_path` 71 · `test_phase_a` 123 · `b0` 111 · `b1` 130 · `b2` 203 · `b3` 245 · `b4` 82 · `c1` 101 · `d` 73 · `v40` 211 · `optimization` 47 · `en_pic300` 34 · `en_audio_pic` 24 · `test_play_games` 66).

---

## 0. 왜 바꿨나 (Before → After 요약 — 2026-12-27 3단계 IA 당시 기록)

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
  - 아이 프로필 칩 `#hub-greet #d-hub-top #d-child-chip`(항상 표시 · 1탭 → `#profile-sheet` 바텀시트) + 연령·학년 단계 칩 7개(`#hub-greet [data-band]`: 만 4세·만 5세·만 6세·만 7세·초1·초2·초3)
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
  - 나이 고려 블록 `#path-band`: `#path-band-current`(지금 <나이> · <학년군>) · `#path-reco`(<나이>에는 <난이도>을 추천해요 · 추천은 잠그지 않아요) · 컴팩트 band 칩 7개 `[data-path-band=age4..g3]`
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
- **하단 독 탭** (변경 없음): 오늘(`today`) · 복습(`review`) · 도감(`dex`) · 기록(`records`, 보호자 확인 `7×8=?`·주간 리포트·**아이별 대시보드 카드**·JSON 백업/복원 v2)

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
2. 아이 프로필 칩 `#d-child-chip`(항상 표시 · 1탭 → `#profile-sheet` 시트에서 아이 전환·추가) + 나이 단계 칩 6개 — 나이를 먼저 확인/변경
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


---

## 2026-12-28 다자녀 저장 고도화 — 홈 프로필 칩 · `#profile-sheet` · 보호자 아이별 대시보드 · 백업 v2 (sw v8)

**요청**: "아이 여러명이 동시에 사용할 수 있게 진도율 저장 기능을 고도화해줘". 상세 감사·키 전수표·백업 규격은 `docs/multiprofile-design.md`.

**바뀐 IA (기존 요소 위에 얹음)**

1. **홈 상단 프로필 칩** `#hub-greet > #d-hub-top > button#d-child-chip[data-testid=profile-chip][aria-haspopup=dialog]` — 아이가 1명이어도 **항상 표시**(아바타 + 이름 + 2명 이상일 때 아이 수 배지 + `▾`, 360px 한 줄). 탭하면 `#profile-sheet` 바텀시트(`.ps-panel[role=dialog]`).
2. **`#profile-sheet`** (body 끝 정적 컨테이너 · `hidden` 토글): 아이 카드 `button.ps-kid[data-ps-kid=cN]`(아바타 · 이름 · 나이 배지 · 오늘 N판 · 이번 주 N판 · 연속 N일 · 활성 `지금` 표시 → **1탭 전환**) + `#ps-add-btn[data-ps-add]` "＋ 아이 추가" → `#ps-kid-form`(이름 `#ps-kid-name` maxlength 10 · 아바타 8종 `[data-ps-emoji]` · 나이/학년 6종 `[data-ps-band]` · `[data-ps-save]` "만들고 이 아이로 시작"). **최대 6명**(c1~c6), 6명이면 추가 버튼 숨김 + `최대 6명` 안내. 닫기 `[data-ps-close]`·ESC·백드롭.
3. **전환 즉시 재렌더**: 나이 알약(`#hub-greet [data-band]`) · 과목 탭 추천 배지(`[data-testid=hub-reco-*]`) · `#continue-cta` 이어하기 CTA · 복습 배지 · 오늘 문제 수 · 수학 홈 그룹 순서(`#ma-modes .ma-group`) · 놀이 카드 진행률(`.pg-card-prog`) · 도감 필터까지 그 아이 기준으로 다시 그린다. 이어하기의 메모리 `state.lastCourse` 는 아이별로 분리(다른 아이 코스가 새지 않음).
4. **보호자 탭 `#d-kids` "아이별 대시보드 N / 6명"**: 아이별 `article.d-kid-card#d-kid-card-cN`(활성 `.is-on`) — `button.d-kid-hit[data-d-kid=cN]`(카드 탭 = 전환 · 보호자 탭 유지) · `[data-d-kid-edit=cN]` "이름·나이 수정" · c1 제외 `[data-d-kid-del=cN]` "삭제"(확인 `#d-kid-del-confirm` 필수) · `＋ 아이 추가` `[data-d-kid-add]` · `잠그기` `[data-d-lock]`. 추가/수정 폼 `#d-kid-form` 에 나이/학년 칩 `[data-d-band]` 추가.
5. **백업 카드 `#d-backup`**: `[data-d-backup-dl=all]` "전체 아이 백업 (추천)" · `[data-d-backup-dl=one]` "현재 아이만 백업 (아이)" · `[data-d-backup-copy]` · `#d-backup-cloud-note` "이 기기 브라우저에 아이별로 분리 저장돼요. 다른 기기로 옮길 땐 백업 파일로 이어 받아요." · 미리보기 `#d-import-preview`(아이 N명 · 기록 M판 · 키 K개 · 새 키/이미 있는 키) · `#d-import-confirm` · v1 백업 자동 인식.
6. **동시 탭**: `storage` 이벤트로 활성 아이를 맞춘다(진행 중인 판은 마친 뒤). 다른 아이 키 이벤트는 무시하며 이벤트 핸들러는 저장소에 쓰지 않는다.
7. **검증**: `tools/test_multiprofile.py` 68/68 · `tools/verify_multiprofile.py` 로컬/라이브 각 72/72 · 기존 스위트 전부 통과. `sw.js` CACHE `mallang-word-quiz-v8`.
