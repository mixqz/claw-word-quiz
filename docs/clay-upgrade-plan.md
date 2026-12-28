# v11 — 놀이 카드 3D 클레이 그림 업그레이드 (3컷 이야기 · 생활 안전 O/X · 크기 비교)

> 사용자 요청: **"기존 SVG 놀이 카드(3컷 이야기 · 생활 안전 O/X · 크기 비교) 3D 클레이 그림 업그레이드 — 전량 업그레이드 목표로 단계별 진행(크레딧 닿는 만큼 먼저 반영)"**
> 배포: `sw.js` `CACHE = 'mallang-word-quiz-v11'` · GitHub Pages `https://mixqz.github.io/claw-word-quiz/`

## 1. 결과 요약 (목표 vs 생성 완료 vs SVG 폴백 대기)

| 항목 | 목표 | 생성 완료 | SVG 폴백 대기 | 생성 순서 |
|------|-----:|--------:|------------:|----------|
| **#13 3컷 순서 배열 (`story`)** | 18편 × 3컷 = **54컷** | **54컷 (100%)** | 0 | easy 18컷 → mid 18컷 → hard 18컷 |
| **#41 생활 안전 O/X (`safety`)** | **36장** | **36장 (100%)** | 0 | easy 12 → mid 12 → hard 12 |
| **크기 비교 놀이 (`size`, 클레이 미적용 변형)** | 사물 **24종** | **24종 (100%)** | 0 | balloon→…→tree (색별 1장) |
| **합계** | **114장** | **114장 (100%)** | **0** | 크레딧 소진(`energy_exhausted`) 0회 |

- **크레딧 상태**: 구독 한도 내 완료. `energy_exhausted` **0회** · `rate_limited` **0회** · FAIL 0회.
  - `images` 호출 총 **115회** = 최초 생성 114회 + 육안 검수 후 재생성 1회(`st_brush_teeth_2` — 3패널 콜라주로 나와 단일 장면으로 재생성).
  - 다음 이어서 할 번호: **없음** (전량 완료).
- **원본 PNG**: 저장소 밖 `/workspace/mini-apps/clay-word-quiz-images/clay-upgrade/<key>.png` (114장 · 125MB, git 제외).
- **생성 파이프라인**:
  - `tools/clay_upgrade_content.py` — 18편×3컷 · 36장 · 24종 프롬프트 원본 (공통 스타일 문구 · `no text/letters/numbers/speech bubbles`).
  - `tools/gen_clay_upgrade.py` — `images` CLI 순서 생성. 이야기는 컷0을 새로 만들고, 컷1·컷2는 **컷0을 `--edit` 기준**으로 고쳐 캐릭터·배경 일관성을 살린다. 상태 `/workspace/tmp/clay_upgrade_gen_state.json`, 로그 `/workspace/tmp/clay_upgrade_gen.log`.
  - `tools/build_clay_upgrade_data.py` — PNG → WebP base64 번들 JS 3개 생성 (`clay-img-story.js` · `clay-img-safety.js` · `clay-img-size.js`).

## 2. 이미지 규격 · 번들 · 로딩

| 번들 JS | 전역 | 내용 | 이미지 규격 | WebP 용량 | 번들 JS 크기 |
|---------|------|------|-------------|---------:|------------:|
| `clay-img-story.js` | `window.CWQ_CLAY_STORY` | 54컷 (`<storyId>_<0|1|2>`) | 360×270 WebP q60 (1344×756 원본 → 4:3 중앙 크롭 1008×756) | 424.4KB (평균 7.7KB) | 569.6KB |
| `clay-img-safety.js` | `window.CWQ_CLAY_SAFETY` | 36장 (`<safetyId>`) | 400×300 WebP q62 (4:3 중앙 크롭) | 361.8KB (평균 9.8KB) | 485.1KB |
| `clay-img-size.js` | `window.CWQ_CLAY_SIZE` | 24종 (`size_<kind>_<hex>`) | 360×360 WebP q60 (1024×1024 원본) | 50.5KB (평균 2.1KB) | 69.2KB |
| **합계** | | **114장** | | **836.7KB** | **1,124KB (≈1.07MiB)** |

- **지연 로딩 (초기 로딩 무게 증가 0)**: `clay-img-*.js` 는 `index.html` 의 정적 `<script src>` 에 넣지 않았다. 놀이 게임을 실제로 시작할 때(`play-games.js` `start()` — story/safety · `toddler-play.js` `start()` — size) `HOOKS.clayEnsure(kind)` → `clayPlayEnsure()` 가 `<script>` 를 동적으로 1회만 붙인다. 게임별로 따로 불린다(이야기만 하면 safety/size 번들은 여전히 미로드).
- **SVG 무손실 폴백**: 렌더링 시 해당 키가 맵에 없으면 **기존 인라인 SVG 를 그대로** 그린다. 번들이 늦게 도착하면 `refreshClay(kind)` 가 지금 화면의 `.pg-story-art`/`.pg-safety-art`/`.tt-size-art` 만 `<img>` 로 교체한다(3컷 배정 상태 `pick` 등 UI 상태 보존, 이미 답한 화면은 건드리지 않음).
- **문구(정답 누설 0)**:
  - 이야기 컷: `<img class="pg-story-img" alt="이야기 장면">` (컨테이너 `aria-hidden` 해제)
  - 생활 안전: `<img class="pg-safety-img" alt="안전 상황 그림">` (컷 순서·O/X·정답 문구 없음)
  - 크기 비교: `<img class="tt-size-clay tt-size-img" alt="">` · 보기 버튼 `aria-label="N번 그림"` 그대로 (기존 클레이 사물과 동일)
- **CSS**: `.pg-story-art img.pg-story-img{width:100%;height:100%;object-fit:cover}` (92×64 카드에 4:3 이미지를 세로 7% 크롭 — 찌그러짐 0) · `.pg-safety-art img.pg-safety-img{width:100%;height:auto}`.
- **sw.js**: `CACHE = 'mallang-word-quiz-v11'`, `ASSETS` 에 `./clay-img-story.js` · `./clay-img-safety.js` · `./clay-img-size.js` 등록 (설치 때 오프라인 캐시).
- **보존**: v10 한국어 동화 구연 음성 · 영어 300단어 그림+`Kore` · 다자녀 최대 6명 · 7단계 연령대 · 수학 26단원 · `svgTape`/`m_word2step` · 기존 52 저장 키 — 변경 0.

## 3. v11 에 함께 반영한 홈 상단 CSS/레이아웃 정돈 (사용자 폰 스크린샷 2곳)

1. **'홈 화면에 추가하기' 배너 글자 붙음 수정** — `.hub-install-btn span:nth-child(2)` 셀렉터가 실제로는 '추가 →' 스팬을 잡고 있어 제목(`strong`)·부제(`small`)가 인라인으로 붙어 있던 버그.
   - 셀렉터를 `.hub-install-btn > span:first-child{display:flex;flex-direction:column;gap:2px}` 로 고치고 `strong`/`small` 을 `display:block` 으로 세워 **2줄 위계(간격 2px)** 로 분리, '추가 →' 는 `flex:none; margin-left:auto`.
2. **상단 헤더 프로필 칩 1줄 배치** — `#d-hub-top`(프로필 칩 래퍼)을 `#hub-greet` 안에서 `<header class="brand">` 안으로 옮겨 `[가] 말랑 낱말 퀴즈 · [🐰 민소 2 ▾] · [🔊]` **한 줄**로 정돈. 헤더 높이 44px 유지(≥44px 터치 타겟), 잘림 0(360px에서 h1 19px·칩 컴팩트, 380px 초과 21px). `#streak-badge`(🔥 0일)는 히어로 카드의 '오늘 복습' 줄(`.hero-due-row`)로 옮겨 계속 보이게 했다.
   - 홈 상단 16→118px → **세로 54px 절약** (이전 16→172px, 칩이 따로 한 줄을 차지하던 상태).
   - 기존 테스트 기대값 최소 조정: `test_multiprofile.py` C1 셀렉터 `#brand #d-hub-top #d-child-chip` · `test_simple_ux.py` S0.3 정적 목록 `id="d-hub-top"` (동적 `#streak-badge` 검사는 그대로).

## 4. 육안 검수 (컨택트 시트 — `/workspace/tmp/clay-peek/`)

114장 전부를 컨택트 시트(`story_0..2.jpg` · `safety_0..2.jpg` · `size_0.jpg`)로 묶어 직접 눈으로 검수했다.

- **그림 안 글자·숫자·말풍선**: 0건 (모든 프롬프트에 `no text, no letters, no numbers, no speech bubbles` + 편지·공책·약통·버스정류장 표지·포스트박스·전화화면 등 글자가 생기기 쉬운 소품은 'plain/no label/no letters'로 명시).
- **생활 안전 O/X 누설**: 0건 (빨간 X / 초록 O 표시·기호 없음. 교통 신호등과 비상구 픽토그램만 상황 맥락으로 존재 — 비상구 표지판은 글자 없이 흰색 달리는 사람 픽토그램만).
- **부적절·공포 묘사**: 0건 (화재·지진·칼·유리 조각 모두 밝은 클레이 톤, 피·상처 없음).
- **이야기 3컷 일관성**: 18편 모두 같은 캐릭터·배경·조명 유지 (컷1·컷2 = 컷0 `--edit`).
- **발견 · 재생성 1건**: `st_brush_teeth_2` 가 3분할 콜라주(헹굼→뱉기→미소 3패널)로 나옴 → "single unified full-frame scene, NOT a collage" 로 `st_brush_teeth_0.png` 기준 재생성 → 한 장면(컵으로 헹구는 아이)으로 정상. 원본 실패본은 `/workspace/tmp/clay-peek/st_brush_teeth_2_bad.png` 에 보관.
- **스크린샷 육안 확인**: 360/390 홈 상단(헤더 1줄 · 배너 2줄) · 이야기 카드 3장 · 안전 카드 · 크기 비교(easy 2지선다 · hard 3지선다) 모두 깨짐·겹침·가로 스크롤 0.

## 5. 검증 수치

| 검증 | 결과 |
|------|------|
| **`tools/test_clay_upgrade.py`** (신규 · quickjs+PIL) | **34 / 34 PASS** — 번들 3종 esprima · 지연 로딩(정적 `<script>` 0) · sw v11 ASSETS · 114키 WebP 전량 PIL 디코드/해상도(360×270·400×300·360×360)/손상 0 · alt/누설 0 · 클레이 있으면 `<img>`/없으면 `<svg>` 폴백 · refreshClay 상태 보존 · 52키 무손실 |
| **`tools/verify_clay_upgrade.py`** (신규 · Playwright 360×640 · 390×720) | **로컬 60 / 60 + 라이브 8 / 8 = 68 / 68 PASS** (라이브: sw.js v11 · 캐시에 clay-img-*.js 3개 · 홈 한 줄 헤더 · 이야기/안전/크기 이미지 로드 · 가로 스크롤 0 · 콘솔 오류 0) |
| `tools/test_ko_audio.py` | 93 / 93 |
| `tools/test_age4.py` | 81 / 81 |
| `tools/test_play_games.py` | 66 / 66 |
| `tools/test_multiprofile.py` | 68 / 68 |
| `tools/test_simple_ux.py` | 32 / 32 (v11 셀렉터 기대값 1곳 조정 · 간헐 플레이크 1건: 영어 그림 낱말 무작위 문제에 단어 `path` 가 걸리면 S4.3 이 `path` 문자열을 IA 키로 오인 — 재실행 시 통과, 기존 잡음) |
| `tools/test_entry_path.py` | 72 / 72 |
| `tools/test_optimization.py` | 47 / 47 (runtime 파일 수 63→66: clay-img-*.js 3개) |
| `tools/test_en_pic300.py` · `tools/test_en_audio_pic.py` | 35 / 35 · 24 / 24 |

- 구 `mallang-word-quiz-v10` 캐시 버전 기대값은 `test_*.py` · `verify_age4.py` · `verify_ko_audio.py` 에서 **v11 로만** 치환.

## 6. 스크린샷 (`/workspace/downloads/clay-upgrade-shots/`)

- **배포**: 커밋 `927686a` → `origin main` 푸시 → GitHub Pages `status: built` (commit `927686a`, 2026-12-28 07:28Z) · 라이브 `https://mixqz.github.io/claw-word-quiz/` 에서 `mallang-word-quiz-v11` 캐시 + `clay-img-story/safety/size.js` 3개 캐시 확인.

- `360-home-polish.png` · `390-home-polish.png` — 헤더 한 줄 + 배너 2줄 정돈 확인
- `360-story-clay.png` · `390-story-clay.png` — 3컷 이야기 클레이 카드
- `360-safety-clay.png` · `390-safety-clay.png` — 생활 안전 O/X 클레이 카드
- `360-size-clay.png` · `390-size-clay.png` — 크기 비교(easy 2지선다)
- `360-size-clay-hard.png` · `390-size-clay-hard.png` — 크기 비교(hard 3지선다)
- (라이브) `live-01-story-clay.png` · `live-02-safety-clay.png` · `live-03-size-clay.png`

## 7. 미생성 다음 배치 체크리스트

> **미생성 0건 — 목표(114장) 전량 완료.** 크레딧이 남아 다음에 이어서 할 항목은 없다.

추후 새 이야기·새 안전 상황이 추가되거나 그림을 더 다듬을 때의 절차:

- [ ] 새 항목을 `play-games-data.js`(또는 `toddler-play-data.js`)에 추가 — `play-games.js`/`toddler-play.js` 는 **키가 있으면 `<img>`, 없으면 기존 SVG** 이므로 데이터만 넣어도 안전하게 동작한다.
- [ ] `tools/clay_upgrade_content.py` 의 `STORY`/`SAFETY`/`SIZE_ITEMS` 에 같은 id 로 프롬프트 추가 (`STYLE`/`SAFETY_STYLE`/`SIZE_STYLE` · 글자 금지 문구 유지).
- [ ] `python3 tools/gen_clay_upgrade.py --list` 로 남은 키 확인 → `--only story|safety|size --limit N` 로 생성 (`energy_exhausted` 면 즉시 중단).
- [ ] 이야기는 컷0 을 먼저 생성하고 컷1·컷2 는 컷0 `--edit` 로 만든다 (일관성).
- [ ] `python3 tools/build_clay_upgrade_data.py` → 번들 3개 재생성 (없는 키는 번들에 빠지고 자동 SVG 폴백).
- [ ] 컨택트 시트로 육안 검수 (글자·숫자·O/X 누설·부적절 묘사·3분할 콜라주 이상).
- [ ] `python3 tools/test_clay_upgrade.py` · `tools/verify_clay_upgrade.py` (신규 키 수·장수 기대값 갱신) + `sw.js` CACHE 버전 bump 후 배포.
- [ ] (선택 개선 후보) 크기 비교 `pencil`/`ribbon` 은 정사각 프레임 안 가로 사물이라 세로 스케일 시 길이 차이가 덜 도드라질 수 있음(현재도 hard 3단 비율 확인) — 더 또렷한 길이 차이가 필요하면 여유 있게 가로로 꽉 찬 구도로 재생성 고려.

## 8. 생성 완료 전량 목록 (114장)


### 3컷 이야기 — easy (6편 · 18컷)

| # | storyId | 제목 | 컷1 | 컷2 | 컷3 | 상태 |
|---|---------|------|------|------|------|------|
| 1 | `st_seed_flower` | 씨앗에서 꽃까지 | 씨앗을 심어요 | 새싹이 돋아요 | 꽃이 활짝 펴요 | ✅ 3/3 |
| 2 | `st_morning` | 아침 준비 | 일어나 양치해요 | 옷을 입어요 | 가방 메고 학교에 가요 | ✅ 3/3 |
| 3 | `st_rainbow` | 비 온 뒤 | 구름이 모여요 | 비가 내려요 | 무지개가 떠요 | ✅ 3/3 |
| 4 | `st_chick` | 알에서 닭까지 | 알이 쏙 깨져요 | 병아리가 나와요 | 닭이 되었어요 | ✅ 3/3 |
| 5 | `st_wash` | 손 씻기 | 손에 비누를 묻혀요 | 거품으로 문질러요 | 수건으로 닦아요 | ✅ 3/3 |
| 6 | `st_apple` | 사과 먹기 | 사과를 씻어요 | 도마에서 잘라요 | 냠냠 먹어요 | ✅ 3/3 |

### 3컷 이야기 — mid (6편 · 18컷)

| # | storyId | 제목 | 컷1 | 컷2 | 컷3 | 상태 |
|---|---------|------|------|------|------|------|
| 1 | `st_cake` | 케이크 만들기 | 밀가루와 달걀을 섞어요 | 반죽을 오븐에 넣어요 | 노릇노릇 케이크 완성! | ✅ 3/3 |
| 2 | `st_snowman` | 눈사람 만들기 | 눈을 뭉쳐 공을 만들어요 | 작은 공을 위에 올려요 | 눈사람 완성! | ✅ 3/3 |
| 3 | `st_umbrella` | 비 오는 날 우산 | 비가 오는 걸 보고 우산을 꺼내요 | 우산을 활짝 펴요 | 빗속을 우산 쓰고 걸어요 | ✅ 3/3 |
| 4 | `st_bus` | 버스 타기 | 버스 정류장에서 기다려요 | 버스에 올라가요 | 자리에 앉아 안전벨트를 매요 | ✅ 3/3 |
| 5 | `st_laundry` | 빨래하기 | 더러운 옷을 모아요 | 세제를 넣고 빨래해요 | 옷을 널어 말려요 | ✅ 3/3 |
| 6 | `st_letter` | 할아버지께 편지 | 종이에 편지를 써요 | 봉투에 넣어요 | 우체통에 넣어요 | ✅ 3/3 |

### 3컷 이야기 — hard (6편 · 18컷)

| # | storyId | 제목 | 컷1 | 컷2 | 컷3 | 상태 |
|---|---------|------|------|------|------|------|
| 1 | `st_tomato` | 토마토 키우기 | 화분에 흙을 담고 씨앗을 심어요 | 매일 물을 주며 기다려요 | 토마토가 빨갛게 익어요 | ✅ 3/3 |
| 2 | `st_paper_plane` | 종이비행기 | 종이를 반으로 접어요 | 날개를 양쪽으로 접어요 | 위에서 날려 보내요 | ✅ 3/3 |
| 3 | `st_sunflower` | 해바라기 키우기 | 화분에 씨앗을 심어요 | 싹에 물을 주고 잡초를 뽑아요 | 해바라기가 활짝 피어요 | ✅ 3/3 |
| 4 | `st_school_prep` | 학교 준비 | 가방을 열고 책을 꺼내요 | 오늘 배운 공책에 숙제를 써요 | 다 마치고 가방에 챙겨요 | ✅ 3/3 |
| 5 | `st_brush_teeth` | 이 닦기 | 칫솔에 치약을 짜요 | 이를 위아래로 꼼꼼히 닦아요 | 물에 헹구고 냉큼 뱉어요 | ✅ 3/3 |
| 6 | `st_birthday` | 생일 축하 | 풍선을 불어요 | 케이크에 촛불을 켜요 | 촛불을 끄고 축하해요 | ✅ 3/3 |

### 생활 안전 O/X — easy (12장)

| # | safetyId | 분류 | 정답 | 상황 | 상태 |
|---|----------|------|:----:|------|------|
| 1 | `sf_cross_green` | 교통 | O | 초록불에 손을 들고 횡단보도를 건너요 | ✅ |
| 2 | `sf_cross_red` | 교통 | X | 빨간불인데 뛰어서 길을 건너요 | ✅ |
| 3 | `sf_seatbelt` | 교통 | O | 차에 탈 때 안전벨트를 꼭 매요 | ✅ |
| 4 | `sf_helmet` | 교통 | O | 자전거를 탈 때 헬멧을 써요 | ✅ |
| 5 | `sf_car_hide` | 교통 | X | 주차된 차 뒤에서 숨바꼭질을 해요 | ✅ |
| 6 | `sf_wet_outlet` | 집 안 | X | 젖은 손으로 콘센트를 만져요 | ✅ |
| 7 | `sf_hot_pot` | 집 안 | X | 뜨거운 냄비를 맨손으로 잡아요 | ✅ |
| 8 | `sf_wet_floor` | 집 안 | O | 욕실 바닥이 젖어 있으면 미끄러지지 않게 조심해요 | ✅ |
| 9 | `sf_window_lean` | 집 안 | X | 높은 창문 난간에 기대어 밖을 봐요 | ✅ |
| 10 | `sf_medicine` | 집 안 | O | 약은 어른이 주는 것만 먹어요 | ✅ |
| 11 | `sf_look_both` | 교통 | O | 횡단보도에서는 왼쪽 오른쪽을 보고 건너요 | ✅ |
| 12 | `sf_lifeguard` | 외출·공공장소 | O | 물놀이할 때는 안전요원 선생님 가까이에서 놀아요 | ✅ |

### 생활 안전 O/X — mid (12장)

| # | safetyId | 분류 | 정답 | 상황 | 상태 |
|---|----------|------|:----:|------|------|
| 1 | `sf_elevator_hand` | 외출·공공장소 | X | 엘리베이터 문이 닫히려 할 때 손으로 막아요 | ✅ |
| 2 | `sf_escalator_run` | 외출·공공장소 | X | 에스컬레이터에서 뛰어다녀요 | ✅ |
| 3 | `sf_escalator_hold` | 외출·공공장소 | O | 에스컬레이터 손잡이를 잡고 서 있어요 | ✅ |
| 4 | `sf_follow_stranger` | 외출·공공장소 | O | 모르는 사람이 따라와도 따라가지 않고 선생님께 말해요 | ✅ |
| 5 | `sf_stranger_candy` | 외출·공공장소 | X | 모르는 사람이 준 사탕을 바로 먹어요 | ✅ |
| 6 | `sf_pool_warmup` | 외출·공공장소 | O | 수영장에서 물속에 뛰어들기 전에 준비운동을 해요 | ✅ |
| 7 | `sf_deep_water` | 외출·공공장소 | X | 깊은 물에는 구명조끼 없이 들어가요 | ✅ |
| 8 | `sf_dog_rush` | 외출·공공장소 | X | 낯선 개에게 큰 소리로 다가가 쓰다듬어요 | ✅ |
| 9 | `sf_dog_permission` | 외출·공공장소 | O | 반려동물을 만지기 전에 주인에게 허락을 받아요 | ✅ |
| 10 | `sf_slide_back` | 외출·공공장소 | X | 공원에서 미끄럼틀을 거꾸로 올라가요 | ✅ |
| 11 | `sf_knife_play` | 집 안 | X | 주방에서 칼을 가지고 놀아요 | ✅ |
| 12 | `sf_stairs_run` | 집 안 | X | 계단을 뛰어 내려가요 | ✅ |

### 생활 안전 O/X — hard (12장)

| # | safetyId | 분류 | 정답 | 상황 | 상태 |
|---|----------|------|:----:|------|------|
| 1 | `sf_fire_low` | 재난·응급 | O | 불이 나면 몸을 낮추고 젖은 수건으로 코와 입을 막아요 | ✅ |
| 2 | `sf_fire_elevator` | 재난·응급 | X | 불이 나면 엘리베이터를 타고 내려가요 | ✅ |
| 3 | `sf_quake_desk` | 재난·응급 | O | 지진이 나면 책상 아래로 들어가 머리를 감싸요 | ✅ |
| 4 | `sf_quake_window` | 재난·응급 | X | 지진이 나면 창문으로 뛰어내려요 | ✅ |
| 5 | `sf_119_call` | 재난·응급 | O | 다쳤을 때 119에 전화해요 | ✅ |
| 6 | `sf_prank_119` | 재난·응급 | X | 장난으로 119에 전화해요 | ✅ |
| 7 | `sf_broken_glass` | 집 안 | X | 깨진 유리 조각을 맨손으로 치워요 | ✅ |
| 8 | `sf_gas_switch` | 집 안 | X | 가스 냄새가 나면 불을 켜서 환기해요 | ✅ |
| 9 | `sf_gas_window` | 집 안 | O | 가스 냄새가 나면 창문을 열고 밖에서 어른에게 알려요 | ✅ |
| 10 | `sf_bathtub_drain` | 집 안 | O | 목욕 후에는 물을 잠그고 발을 잘 닦아요 | ✅ |
| 11 | `sf_exit_sign` | 재난·응급 | O | 비상구 표지판을 확인하고 대피해요 | ✅ |
| 12 | `sf_fire_stairs` | 재난·응급 | O | 불이 나면 계단으로 안전하게 대피해요 | ✅ |

### 크기 비교 놀이 — 클레이 전환 사물 24종 (easy·mid·hard 변형 공용)

| kind | 색 |
|------|----|
| balloon | #f28c6b, #8ecae6, #f3c21f |
| star | #f3c21f, #f06fa8, #8b5cf6 |
| flower | #f06fa8, #8b5cf6 |
| icecream | #f08a24, #3b82d6 |
| ball | #3b82d6, #3fa65a |
| pencil | #f3c21f, #f08a24, #8b5cf6, #3fa65a |
| ribbon | #f06fa8, #8b5cf6, #3b82d6 |
| tower | #3b82d6, #3fa65a, #f08a24 |
| tree | #3fa65a, #f08a24 |
