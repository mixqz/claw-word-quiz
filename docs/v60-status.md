# v6.0 Phase C-1 (국어 확장) — 자모 타일 받아쓰기 · 어휘 관계 300 · 읽기 40편 · 배치 진단 12 상태 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`c1_content.py`, `build_ko_data_c1.py`, `build_ko_sprite_c1.py`, `apply_c1_index.py`, `c1_korean_block.js`, `c1_korean.css`, `measure_c1.py`, `test_phase_c1.py`, `state_before_phase_c1*.json`, `index_before_c1.html`)

## 배포된 것 (v6.0 Phase C-1)

- **기존 자산 100% 유지**: 한국어 1,000낱말 + 클레이 그림 451장(`imgdata-1..16.js` 2,416,611B) · 수학 26유닛(`math-units.js`·`math-engine.js`) · 영어 E0 26 + E1~E6 600단어 + Dolch 220 하트워드 + 스프라이트 8개(`en-sprite-*.mp3`) · `en-imgdata-*`·`en-audio-*` 전부 SHA-256 불변. 42px 컴팩트 오디오 pill·`body.en-playing` CSS·기존 국어·수학·영어 화면 규칙 무수정.
- **Maxi 저장값 보존**: 배포 전 45키(`state_before_phase_c1_values.json`, 값 마커 `voNP69PKlRJuhTSnkCRfcUgEAAAAAAAAAPQ`)의 이름·형식·값이 그대로다. 새 키만 추가된다: `cwq_card_ko:d:<id>` · `cwq_card_ko:v:<id>` · `cwq_ko_dict` · `cwq_ko_vocab` · `cwq_read_stats` · `cwq_read_<rid>` · `cwq_place_ko` · `cwq_history_<ts>`(`sub:'ko'`, mode `ko-dict`/`ko-vocab`/`ko-read`/`ko-diag`) · 공용 `cwq_streak` 갱신.
- **ㅐ/ㅔ 규칙**: 받아쓰기·어휘·읽기·진단 어디서도 ㅐ/ㅔ를 소리만으로 묻지 않는다. 받아쓰기는 항상 빈칸 문맥 문장 + 그림(있으면)과 함께 제시하고(1,000/1,000 문장에 `___`), 어휘·읽기 선택지에는 ㅐ↔ㅔ만 바꾼 짝을 두지 않으며, 진단의 ㅐ/ㅔ 선택지 쌍이 있는 문항은 항상 문맥 문장을 함께 보여 준다.

### 1) 자모 타일 받아쓰기 (`ko-dict`)

- **자동 분해**: 기존 1,000낱말의 한글 음절을 `초성 19 / 중성 21 / 종성 28(빈 받침 포함)` 인덱스로 분해(0xAC00 언패킹) — 전 낱말 분해→조립 왕복 일치(`test_phase_c1.py` B1). 1,000낱말 전부를 문제 풀에 쓸 수 있고(한 판은 1~3음절 낱말 8개 = 음성 6 + 그림/문맥 2), 공백 있는 낱말(예: `안 돼요`)은 빈 칸으로 처리.
- **타일 조립 UI**: 음절 칸(`.ko-syl-box`, 초성/중성/종성 슬롯) + 활성 음절의 세 줄 타일(첫소리·가운데·받침 각 3개: 정답 + 서로 다른 오답 2개, 받침에는 `없음` 타일 포함) + `⌫ 지우기` · `💡 힌트`. 세 슬롯이 채워지면 즉시 검사: 맞으면 다음 음절, 틀리면 틀린 슬롯만 지우고 `왜?` 규칙·팁 표시. 완성하면 단어·규칙·팁·`🔊 다시 듣기`/`🐢 느리게 0.75x` 피드백.
- **한국어 음성 스프라이트 (150단어 + 40편, 2파일)**: 목소리 `ko-kr-assistant-3`, 22050Hz 모노 32kbps, `atempo=1.18`(읽기 속도 ≈ 350자/분).
  - `ko-sprite-dict.mp3` **423,888B · 105.856s** — 자주 쓰는 그림 낱말 **150개**(쉬움 60·보통 50·어려움 40, 1~3음절, 결정적 추첨 seed 20261221) 클립.
  - `ko-sprite-read.mp3` **1,310,589B · 327.530s** — 읽기 40편 지문 클립.
  - 지연 로딩 `<audio id="ko-audio" preload="none">` 하나를 모드에 따라 전환(`src` 는 첫 탭 때 설정). 42px 가로 pill 두 개(44px 높이 42px 고정)로 `🔊 다시 듣기` + `🐢 느리게 0.75x`, 재생은 클립 `start`에서 시작해 `(end-start)/rate` 후 정지.
  - 음성 150단어 밖의 850낱말도 그림+빈칸 문장으로 그대로 받아쓰기 가능(`ko-dict-noaudio` 안내).
- **기록**: SRS 카드 `cwq_card_ko:d:<id>`(틀리면 box 0, 힌트만 쓰고 한 번에 맞히면 box 1), `cwq_ko_dict {rounds, answered, correct}`, `cwq_history_<ts> {mode:'ko-dict', sub:'ko', score, total}`.

### 2) 어휘 관계 300문항 (`ko-vocab`)

- **정확히 300문항** = 반의어 **120**(쉬움 50·보통 45·어려움 25) · 유의어 **90**(15·45·30) · 포함/분류 **90**(그룹→낱말 45 + 낱말→그룹 45; 쉬움 47·보통 30·어려움 13). 중복 id·(stem,answer) 0, 3지선다·정답 포함·수준 혼합(쉬움 112·보통 120·어려움 68).
- 문항 형태: `'크다'의 반대말은?` · `'기쁘다'와 비슷한 말은?` · `'수요일'이 들어가는 갈래는?` — 오답은 같은 풀에서 뽑고 정답 외 등록 낱말은 제외(모호한 2정답 방지). 피드백은 `왜?` 팁(뜻 설명).
- 한 판 10문항 = 반의어 4 · 유의어 3 · 포함·분류 3. SRS 카드 `cwq_card_ko:v:<id>`(라이트너 0→1→3→7→14→30일), `cwq_ko_vocab {rounds, answered, correct, byRel}`.
- **복습 탭**: 어휘 카드가 있으면 `국어 어휘 복습` 섹션(카드 수·익히는 중·마스터·지금 복습 N개·`어휘 복습 시작하기 (N문제)`)이 붙는다. 기존 국어·수학·영어 복습은 그대로.

### 3) 짧은 글 읽기 40편 (`ko-read`)

- **40편**: L1 쉬움 15(r01~r15, 2~3문장) · L2 보통 15(r16~r30, 3문장) · L3 어려움 10(r31~r40, 3~4문장). 원작 어린이용 짧은 글(국어 교과 문학·과학·생활 소재), 제목·2~4문장·확인 문제 1개(3지선다 + 정답 + 설명).
- **읽기 목록** `#ko-readlist`: `읽은 글 N / 40편` · `확인 문제 정답률 P% (c / a)` 요약, 단계 필터(`전체 40편 / 쉬움 15 / 보통 15 / 어려움 10`), 카드 40개(제목·단계 배지·문장 수·`읽음` 표시와 확인 점수).
- **읽는 화면**: 제목·단계·문장 전체 + `🔊 듣기`/`🐢 느리게 0.75x`(지문 클립) + **`읽었어요!`** 버튼 → `cwq_read_stats.reads`·`cwq_read_<rid>.reads` 증가 → 확인 문제 → 정답/오답 시 `다음 글 →`·`목록으로`(360×640에서 하단 독에 가리지 않게 살짝 스크롤 보정).
- **기록**: `cwq_read_stats {reads, answered, correct, byLevel}` · `cwq_read_<rid> {reads, qOk, qTotal, last}` · `cwq_history_<ts> {mode:'ko-read', sub:'ko', score 0/1, total 1}`.

### 4) 국어 배치 진단 12문항 (`ko-diag`)

- **12문항**: 맞춤법 4 · 어휘 4 · 읽기 2 + 받아쓰기 2(합계 읽기·받아쓰기 4), 단계(tier) 1·2·3 각 4문항.
- 각 문항 풀이 후 정답·팁 표시. 끝나면 맞힌 수로 **추천만** 저장: 0~4 → `쉬움 · 만5~6세`(st1) / 5~8 → `보통 · 초1`(st2) / 9~12 → `어려움 · 초2~3`(st3).
- `cwq_place_ko {band, bandId, label, sub, ts, correct, total, perCat:{spell,vocab,read}}`. 결과 화면에 "이건 추천일 뿐이에요. 어떤 활동이든 원하는 대로 골라도 좋아요!" 를 명시하고 **어떤 모드도 잠그지 않는다**(국어 홈 모드 카드 5개는 진단 전후 항상 활성). 국어 홈 `배치 진단` 카드에 `추천: …` 표시.

### 국어 홈 · 내비게이션

- `#ko-home`의 요약 스트립 아래에 **국어 활동** 모드 카드 5개(`#ko-modes`): **맞춤법 퀴즈(1,000낱말, 아래 난이도·유형으로 이동)** · **자모 받아쓰기(1,000낱말 · 소리 150단어)** · **어휘 관계(300문항)** · **읽기 40편(40편)** · **배치 진단(12문항)**. 기존 난이도 3카드·유형 7카드·`1000개` 안내·허브 국어 카드는 그대로(허브 설명만 `맞춤법 1,000 · 받아쓰기 · 어휘 300 · 읽기 40`).
- 화면: `#ko-play`(진행 막대·칩·`#ko-stage`·`#ko-prompt`·`#ko-choices`·`#ko-feedback`) · `#ko-result`(결과·진단 추천 카드) · `#ko-readlist`(읽기 목록). `syncScreens`/`syncChrome`/`showTab`/`renderToday`/`launchRound` 확장(`state.koScreen`, `body.ko-playing`), `listHistory`/`renderRecords` 가 `sub:'ko'` 기록을 `자모 받아쓰기·어휘 관계·읽기·배치 진단` 칩으로 표시.
- 파일 4개 추가: `ko-vocab.js` 87,782B · `ko-read.js` 20,660B · `ko-diag.js` 3,734B · `ko-dict-audio.js` 20,196B + 스프라이트 2개.
- **파일/용량**: `index.html` 698,959B · 런타임 합계 **10,879,797B (10.38MiB)** (11.0MiB 한도, 여유 655KB) · 앱 폴더 **60파일 + 이 문서 = 61파일**(docs 17 포함, 80 한도) · 업로드 44파일 · 외부 URL 0 · `data:audio` 0 · mp3 10개(영어 8 + 국어 2).

## 자산 사용량 (Phase C-1)

- **`speech` 13회 호출** (모두 `ko-kr-assistant-3`, 22050Hz 모노): 목소리 탐색 2회(assistant-3·podcaster-4, podcaster-4는 문장 내부 쉼 0.54s로 탈락) + 소형 확인 2회(`솥·윷·국`, `국자·회오리·부엌·음악…`) + **본편 6배치**(b1~b4 32항목=25단어+7지문, b5~b6 31항목=25단어+6지문) + **재생성 3회**: b2(`윷` TTS 이상 발음 → `국물`로 교체) · b5(`솥`/`회오리` 주변 TTS 일시 이상 1차 → 같은 글로 재생성 → 정상). 최종 산출 190클립.
- **`images` 0회** (기존 클레이 그림 451장 재사용).
- 배치 경계 정렬: 발화 내부 문장 쉼(≤0.67s)과 항목 사이 `<short pause>`(≈0.5~0.9s)가 겹치므로, 글자 수 기반 예상 경계에 가장 맞는 쉼 N-1개를 DP로 고르는 방식(`detect_regions`) — 전 배치에서 클립 길이가 글자 수에 비례함을 확인.

## 검증

- `python3 test_v40.py` — **214 / 214** (`<audio>` 태그 2개 규칙만 갱신)
- `python3 test_phase_a.py` — **120 / 120** (`<audio>` 2개 규칙만 갱신)
- `python3 test_phase_b0.py` — **111 / 111** (`<audio>` 2개 · mp3 목록에 국어 2개 추가)
- `python3 test_phase_b1.py` — **130 / 130** (`<audio>` 2개 · mp3 10개 · 폴더 한도 60→70)
- `python3 test_phase_b2.py` — **203 / 203** (`<audio>` 2개 · mp3 10개)
- `python3 test_phase_b3.py` — **245 / 245** (`<audio>` 2개 · mp3 10개)
- `python3 test_phase_b4.py` — **82 / 82** (`<audio>` 2개 · mp3 10개)
- **`python3 test_phase_c1.py` — 101 / 101 통과** (신규):
  - A: 어휘 300(120/90/90, member 45/group 45) · 중복 0 · 3지선다/정답/수준/팁 · 수준 혼합(관계마다 3수준 ≥5) · 어휘 선택지 ㅐ/ㅔ 함정 0 · 읽기 40(15/15/10, 2~4문장, 고유 제목, 3지선다+설명) · 진단 12(spell 4·vocab 4·read/dict 4, tier 각 4) · 추천 밴드 3종 · 1,000낱말 문맥 문장 100% · 받아쓰기 템플릿이 항상 빈칸 문장을 표시
  - B: **1,000낱말 자모 왕복 일치** · 견본 `개미` → `[ㄱ,ㅐ,없음]+[ㅁ,ㅣ,없음]` · 자모표 19/21/28 정확 · 타일 후보 3개(서로 다름) 200예 · 음성 150단어/읽기 40편 · 스프라이트 22.05kHz 모노 32kbps·길이 일치·비겹침·RMS>0.02·내부 무음 한계(낱말 0.4s/지문 1.1s)·길이 비례
  - C: esprima(인라인 + ko-*.js 4) · 외부 URL 0 · alert/confirm/prompt 0 · `<audio id="ko-audio" preload="none">`(src 없음, 지연) · 스크립트 순서 · `data:audio` 0 · 폴더 60(<80) · 런타임 10.38MiB(<11.0) · 업로드 44(≤50) · 스프라이트만(낱말별 mp3 0)
  - D: Maxi 45키 로드 무쓰기·바이트 동일 · 허브 문구 · 국어 홈 모드 카드 5개·카운트 · 기존 국어 홈(3·3·7·1000개) · 받아쓰기 8문항(음성 6+그림 2) · 칩/카운트/body.ko-playing · 지연 로딩 · 빈칸 문장 표시 · 음절 칸/타일 3×3 · 42px pill 두 개/대체 안내 · `다시 듣기`(정상 속도, `ko-sprite-dict.mp3`, 클립 start) · `느리게 0.75x`(rate 0.75) · 정답 타일 조립·피드백·다음 · 완성 피드백의 오디오 pill · 8/8 결과 · `cwq_card_ko:d:*` box 1 ×8 · `cwq_ko_dict` 1판·8·8 · history ko-dict · 틀린 타일(정확 슬롯만 남기고 틀린 슬롯 비움, 다시 봐요+규칙/팁) · 힌트(다음 빈 슬롯 하이라이트) · 지우기(마지막 채운 슬롯) · 오답 후 완성은 box 0·결과 7/8 · 45키 불변
  - E: 어휘 한 판 10(4/3/3) · 관계 칩/수준/stem/3선택지 · 정답 시 `왜?` 팁·다음 · `cwq_card_ko:v:<id>` box 1 · 10/10 결과·`cwq_ko_vocab`(rounds 1, answered 10, correct 10, byRel 3종)·카드 10장·history · 오답 시 box 0·wrongCount 1·정답+팁·9/10 · 복습 탭 `국어 어휘 복습`(2개 카드 → `(2문제)`) · 복습 2문항·카드 0→1
  - F: 읽기 목록 40카드·필터 4개·요약 · L3 10/L1 15/전체 40 · r01 리더(제목·2문장·`읽었어요!`·칩) · `듣기`(`ko-sprite-read.mp3` 시작점)·`느리게 0.75x` · 읽었어요! → 확인 문제·`cwq_read_stats.reads 1`·`cwq_read_r01.reads 1` · 정답 → 설명·answered 1·correct 1·L1 1/1·`cwq_read_r01 {qOk:1,qTotal:1}`·history 1/1 · `다음 글` → r02 · 오답 → 정답+설명·answered 2/correct 1 · `목록으로` → 읽은 글 2/40·정답률 50%·`is-read`
  - G: 진단 12문항(4/4/4) · 피드백+팁 · 12/12 → `어려움 · 초2~3`·`cwq_place_ko`(band, bandId st3, perCat 4/4·4/4·4/4)·history · 5/12 → `보통 · 초1` · 3/12 → `쉬움 · 만5~6세`·"추천일 뿐"(잠금 없음) · 홈 카드 `추천: 쉬움 · 만5~6세`·5개 카드 모두 활성
  - H: 기존 국어 맞춤법 한 판 정상(1/10·ko-play 숨김·koScreen null·ko-playing 없음) · 수학 26유닛 · 영어 홈 · 도감 120타일 · 기록 탭 새 모드 라벨(자모 받아쓰기·어휘 관계·읽기·배치 진단)+기존 기록 · 기록 읽기 전용 · 4모드 완주 후 예전 키(streak/history 제외) 바이트 동일 · 새 키 허용 목록만 · 예전 history 8건 불변
- **Playwright headless Chromium 모바일 레이아웃** (`measure_c1.py`, 360×640 · 390×720 · 412×780, `c1_layout.json` · 스크린샷 `.browser-tmp/shots_c1/`):
  - **가로 넘침 0px** (모든 모드·뷰포트 `scrollWidth - innerWidth = 0`).
  - 받아쓰기: 타일 도구 아래 ~ 독 위 여유 최소 **44.2px**(360×640) / 120.5px(390×720) / 203.3px(412×780) · 오디오 pill 높이 42px · 음절 칸 최대 38px.
  - 어휘: 선택지 아래 여유 최소 **218.8px**(360×640) · 진단 최소 **141.8px**.
  - 읽기: L1(r01) `읽었어요!` 아래 여유 241.1px, 가장 긴 L3(r38, 4문장·86자)도 `읽었어요!` 아래 **95.3px**(360×640) — 스크롤 없이 첫 화면에 들어온다. 확인 문제 피드백의 `다음 글`/`목록으로` 버튼이 360×640에서 하단 독에 가리지 않도록 `window.scrollBy` 보정.
  - 모드 카드 5개(국어 홈): 가로 넘침 0, 카드 높이 ~100px 단위(스크롤 홈 안의 서술 영역).

## 배포 기록

- 배포 전 스냅숏: `state_before_phase_c1.json` / `values` (45키, 값 마커 `voNP69PKlRJuhTSnkCRfcUgEAAAAAAAAAPQ`), 배포 직전 재확인 `state_pre_deploy_c1.json`.
- `mini-app update` 결과 `seen`: `poNP69PKlRJuhTSnkCRfcUoah4dPkIUS6qcKA9ARUvGk`
- `mini-app pull` SHA-256: `1c7f82ca14e8234cdc75180fe4612542c34255955e93afdf029844c0d3b4d0ca` (= 로컬 `index.html` SHA-256 `1c7f82ca14e8234cdc75180fe4612542c34255955e93afdf029844c0d3b4d0ca`)
- 배포 후 `state get`: 45키 전부 배포 전 값과 바이트 동일 (값 마커 `voNP69PKlRJuhTSnkCRfcUgEAAAAAAAAAPQ`)
- Git 커밋: `2d9784b9f8308c2c27baef9ed681a546f39480df` — `feat: Phase C-1 — Korean dictation tiles, 300 vocab relations, 40 reading passages & placement` → `https://github.com/mixqz/claw-word-quiz` `main`
