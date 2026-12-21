# v6.1 Phase D (Finale) — 통합 부모 주간 리포트 · 다자녀 프로필(최대 4) · JSON 백업/복원 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`d_phase_prelude.js`, `d_phase_block.js`, `d_phase.css`, `apply_d_index.py`, `measure_d.py`, `test_phase_d.py`, `index_before_d.html`, `state_before_phase_d*.json`, `state_pre_deploy_d*.json`, `state_after_phase_d.json`)

## 배포된 것 (v6.1 Phase D)

- **새 이미지 0 · 새 오디오 0**: Phase D 는 순수 인라인 JS/CSS만 더했다(+59,991B). 기존 파일 44개(업로드) 이름·바이트 그대로. 자산 파일(클레이 그림·음성 스프라이트) 변경 0.
- **Maxi 저장값 보존**: 작업 시작 시 45키(`state_before_phase_d_values.json`)는 물론, 작업 중 맥시가 v6.0 Phase C-1 을 실제로 써서 새로 생긴 7키(`cwq_band=age7` · `cwq_ko_dict` · `cwq_card_ko:d:step_on` · `cwq_card_peel_v3` · `cwq_card_will_go_v4` · `cwq_card_mama_cat_v3` · `cwq_card_clothes_obj_v4`)까지 포함해 배포 직전 52키가 배포 후에도 **바이트 동일**하다. 로드 시 쓰기 0 — `cwq_children` 은 사용자가 둘째를 추가하거나 이름을 바꿀 때만 생긴다.

### 1) 통합 부모 주간 리포트 (`#d-weekly`, 기록 탭 · 보호자 확인 뒤)

- **보호자 확인(잠금)**: 기록 탭 맨 위에 기존 앱 디자인 그대로 `7 × 8 = ?` 4지선다(`54·56·63·48`) 카드. 맞히기 전에는 리포트·아이 프로필·백업이 보이지 않고, 맞힌 상태는 메모리에만 둔다(저장 안 함). 틀리면 "아직이에요. 다시 계산해 볼까요?" · `잠그기` 버튼으로 다시 잠근다. 기존 기록 탭(국어·수학·영어 요약)은 잠금 뒤에도 그대로 보인다.
- **최근 7일 롤링 요약(국어·영어·수학)**: `cwq_history_*` 를 오늘 포함 7일(6일 전 0시~)로 잘라 합산 — **푼 판 · 푼 문제 · 정답률 · 공부한 날 N/7 · 연속 학습 N일**, 과목별 `N판 · N문제 · P%`.
- **7일 미니 막대 스트립**(`#wd-days`, 순수 CSS 7칸): 요일 머리글, 날마다 문제 수 비례 높이(있으면 14% 이상), 공부한 날 강조·오늘 칠하기.
- **약한 영역 TOP 3 (3과목 통합)**: 국어 맞춤법 7유형(`cwq_stats.byCat`) · 자모 받아쓰기(`cwq_ko_dict`) · 어휘 관계(`cwq_ko_vocab.byRel`) · 읽기 단계(`cwq_read_stats.byLevel`) · 영어 스킬(`cwen_stats.bySkill` — `enSkillLabel`) · 수학 유닛(`cwma_stats.bySkill` 유닛 합산 + `byErr` 대표 실수). 후보는 `(1 − 정답률) × 시도/(시도+2)` 로 정렬(정답률 100% 는 제외). 각 항목: 과목 태그 + 이름 + 정답률·문제 수 + 수학이면 `자주 보이는 실수: …` 설명 + **`바로 연습하기`** 버튼.
- **`바로 연습하기` 딥링크**: 국어 유형 → `startCat(cat)` · 자모 받아쓰기 → `koStartDict()` · 어휘 관계 → `koStartVocab()` · 읽기 → 읽기 목록을 그 단계로 미리 거른 채 열기(`state.koReadFilter='L2'`) · 영어 → 스킬 키에서 단계·활동을 읽어 `startEnWordRound` / `startEnGpcRound` / `startEnE0GpcRound` / `startEnE0FirstRound` / `startEnSentRound` / `startEnHwRound(level)` · 수학 → `startMathUnit(unit)`.
- **진행 칩**: `읽은 글 N / 40편`(읽은 지문 수) · `하트워드 마스터 N / 220`(`cwen_card_en:hw:*` box 5) · `배치 추천` 칩(`cwq_place_ko.label`, 없으면 "아직 진단 전").
- **따뜻한 문구 원칙**: 순위·또래 비교·틀린 수 큰 숫자 없음. 비슷한 말투 그대로("꾸준히 이어 가고 있어요", "아직 살펴볼 기록이 없어요").

### 2) 다자녀 프로필 전환 (최대 4명)

- **저장 라우팅**: 맨 위 `d_phase_prelude.js` 가 `sGet/sSet/sRemove/sKeys` 를 정의하고, 기존 코드가 쓰는 `localStorage` 를 같은 헬퍼로 감싼다(이름이 같은 지역 래퍼). 첫째 `c1` 은 **접두사 없는 기존 키 그대로**(`cwq_*`, `cwen_*`, `cwma_*`). 둘째~넷째 `c2~c4` 는 `cwq_c2_*`, `cwen_c2_*`, `cwma_c2_*` 처럼 네임스페이스 뒤에 `_cN` 이 붙는다. `cwq_children` 만 접두사 없는 전역 키. `sKeys()` 결과는 쓰기·아이 전환 때만 비운다(읽기 캐시).
- **`cwq_children`**: `{v:1, active:'c1', list:[{id:'c1',name:'첫째',emoji:'🐥'}, …]}` — 사용자가 아이를 추가하거나 이름을 바꿀 때만 만들어진다(기본 상태는 메모리 가상 목록 = 첫째 🐥).
- **기록 탭 안 UI(잠금 뒤)**: 아이 알약 버튼(이모지+별명, 활성 강조) · `＋ 아이 추가`(별명 ≤10자 + 이모지 8종 고르기, "실명 말고 별명만") · `이름 바꾸기` · `지우기`(둘째부터; **페이지 안 확인 UI**, `confirm()` 없음 — 그 아이의 `cwq_cN_*`·`cwen_cN_*`·`cwma_cN_*` 키만 지움) · `잠그기`. 4명이 되면 추가 버튼 대신 "최대 4명" 안내.
- **전환**: 아이를 바꾸면 `cwq_children.active` 저장 후 화면을 초기화하고 현재 탭을 다시 그린다 — 허브 국어·수학·영어 카드와 배지, 복습 배지(각 아이의 대기 카드), 기록 탭·주간 리포트가 모두 그 아이 기준으로 바뀐다.
- **허브 머리말 아이 칩**: 아이가 2명 이상일 때만 `🐥 첫째 ▾` 칩(`#d-child-chip`)이 허브 제목 위에 생기고, 한 번 누르면 다음 아이로 넘어간다(1탭 전환).
- 별명은 저장 전 공백 정리·10자 제한, 그릴 때 전부 `esc()` 로 이스케이프.

### 3) JSON 백업 & 복원 (`#d-backup`, 잠금 뒤)

- **내려받기**: `⬇ 백업 내려받기` → `mallang-backup-YYYY-MM-DD.json` (`new Blob([json], {type:'application/json'})` + `URL.createObjectURL` + `<a download>` 클릭, 1.5초 뒤 revoke). 내용: `{app:'mallang-word-quiz', format:'mallang-backup', version:1, exportedAt:ISO, keys:{모든 cwq_/cwen_/cwma_ 실키: 문자열}}` — 모든 아이 키·`cwq_children` 포함.
- **Blob 막힘 대체**: `Blob`/`createObjectURL` 이 없거나 던지면 "이 화면에서는 파일 내려받기가 막혀 있어요. 'JSON 복사하기'로…" 안내와 함께 고를 수 있는 JSON 글상자(`#d-backup-text`)가 열린다.
- **`JSON 복사하기`**: 페이지가 그리는 글상자에 전체 JSON 을 보여 주고(선택 가능, `user-select` 막지 않음) `focus/select/setSelectionRange` + `document.execCommand('copy')` 를 한 번 시도. 되면 "백업 JSON을 복사했어요.", 아니면 "아래 JSON 상자를 길게 눌러 전체 선택한 뒤 복사해 주세요." — Pickle 화면(Android/iPhone WebView)에 없는 `navigator.clipboard` 는 쓰지 않는다(배포 경고 0).
- **불러오기**: `<input type="file" id="d-backup-file" accept=".json,application/json">` → `FileReader.readAsText` → 엄격 검증: JSON 객체 · `app/format/version` 일치 · 키는 `^(cwq_|cwen_|cwma_)[A-Za-z0-9:_.\-]+$` (≤120자)만 · 값은 문자열(≤200KB)만 · 빈 keys 거부. 실패 시 이유를 한국어로 표시(`#d-import-err`)하고 아무것도 쓰지 않는다.
- **미리보기·확인(전부 페이지 안 UI)**: `키 N개 발견` + 지금 기기에 없는 새 키 M개 · 이미 있는 키 K개 → `병합 (새 키만 추가)` / `덮어쓰기 (기존 값 교체)` / `취소` → `정말 가져올까요?` 확인 문구(덮어쓰기는 "되돌릴 수 없어요") → `가져오기` / `취소`. 병합은 있는 키를 건드리지 않고 새 키만, 덮어쓰기는 백업 값으로 교체한 뒤 `cwq_children.active` 를 다시 읽어 화면을 갱신한다.

### 4) PWA 내보내기 준비 (경량 보너스)

- 외부 URL 0 · 외부 라이브러리 0 · 100% 상대 경로 · `localStorage` 만 사용 · 정적 HTML/JS/MP3 구조 그대로. 문서만의 경계: Pickle 미니앱 유지가 기본이며, 맥시가 외부 배포를 원하면 이 폴더를 정적 호스팅(GitHub Pages·Vercel 등)에 올리고 서비스 워커·설치 안내·보호자 동의 고지를 얹는 별도 PWA 작업으로 넘어갈 수 있다(공개 저장소·약관·아동 데이터 최소화 검토 필요 — 이번에는 결정하지 않음).

## 검증

- `python3 test_v40.py` — **212 / 212** (변경 없음)
- `python3 test_phase_a.py` — **120 / 120**
- `python3 test_phase_b0.py` — **111 / 111**
- `python3 test_phase_b1.py` — **130 / 130**
- `python3 test_phase_b2.py` — **203 / 203** (기존 검사 N1.4 는 무작위 문제 순서에 따라 '기존 카드면 정답 처리' 가드가 걸려 가끔 46/50 이 되는 이전부터 있던 플레이크 — 재실행 시 통과; Phase D 변경과 무관)
- `python3 test_phase_b3.py` — **245 / 245**
- `python3 test_phase_b4.py` — **82 / 82**
- `python3 test_phase_c1.py` — **101 / 101**
- **`python3 test_phase_d.py` — 73 / 73 통과** (신규):
  - A 정적(10): esprima · 외부 URL 0 · alert/confirm/prompt 0 · fetch/XHR/WebSocket/geolocation/clipboard 0 · `sGet/sSet/sRemove/sKeys`·`cwq_children`·`7 × 8 = ?`·`mallang-backup-`·`data-d-gate` 존재 · 런타임 **10.433 MiB < 10.6 MiB** · 폴더 62(<80) · 업로드 44파일(10 mp3, 새 이미지·오디오 0) · 개인정보(별명 ≤10·실명 금지 문구, tel/email 없음) · 기존 기록 셀렉터 미오염
  - B 로드/게이트(9): Maxi 45키 로드 무쓰기·바이트 동일·`cwq_children` 없음 · 1명일 때 허브 칩 없음 · 기록 탭 잠금 카드(7×8, 4보기) · 오답(54) → 안내·잠금 유지 · 정답(56) → 대시보드 열림·쓰기 0 · 첫째 리포트 9판·69문제·88%·공부한 날 2/7·연속 1일 · 진행 칩 0/40편·0/220·아직 진단 전 · 약한 영역 없음 문구 · 기존 `.prow` 7·`.stat strong` ["8","59","86%"] 불변
  - C 다자녀(24): 기본 1/4명·🐥 첫째·c1 삭제 버튼 없음 · 추가 폼(≤10자·이모지 8종·실명 금지) · 이모지 고르기 중 별명 보존 · 빈 별명 거부(쓰기 0) · 추가 → `cwq_children {active:c2, [🐥 첫째, 🐰 둘째]}`·쓰기 `cwq_children` 1건뿐 · c1 45키 그대로 · 기록 2알약·c2 활성 · 허브 칩 `🐰 둘째 ▾` · c2 한 판(첫 문제 틀림) 뒤 새 키 전부 `cwq_c2_*`(stats/streak/history/card) · c2 stats 1판/10/9·c1 그대로 · c2 복습 배지 1 · c2 리포트 1판·90% · c1 전환 → c1 9판·69문제·88%·c2 키 유지 · 허브 칩 🐥 첫째·배지 c1 대기 수(1) · 이름 바꾸기 폼 프리필 · 콩이 🐱 저장·c1 불변 · 지우기 페이지 안 확인("지울까요?")·아직 쓰기 없음 · 지우기 확인 → `cwq_c2_*`·`cwen_c2_*`·`cwma_c2_*` 전부 삭제·c1 불변·active c1 · 1알약·69문제·삭제 버튼 없음·메시지 · `deleteChild('c1')` 거부 · 최대 4명·5번째 거부·"최대 4명" 안내 · 허브 칩 1탭 순환(c1→c2→c3)과 active 저장 · `<b>x</b>` 별명 이스케이프(원소 0) · 별명 10자 제한
  - D 주간/약한 영역/딥링크(13): 7일 합산 6판·58문제·78%(8일 전 기록 제외) · 과목별 3판/30/73% · 2판/20/90% · 1판/8/63% · 막대 7칸·3일 활성·오늘 강조·높이 100/20/25/0% · 약한 영역 3과목: ① 수학 받아올림 있는 두 자리 덧셈 25% ② 영어 e ↔ o 0% ③ 국어 모음 ㅐ·ㅔ 40% · 행·태그·`바로 연습하기` 토큰 · 읽은 글 2/40편·하트워드 2/220·배치 추천 보통 · 초1 · 순위/또래/틀린 개수 문구 없음 · 수학 유닛 딥링크 `ma-unit m_add2_carry` · 영어 `en-word E2` · 국어 `ko-cat vowel` 플레이 화면 진입(탭 today) · 9종 토큰 전부(dict·vocab·diag·read L2·hw·gpc·sent·E0 gpc·E0 first) 목표 모드/단계로 진입 · 읽기 L2 목록 미리 거르기('보통 15' 선택·15장) · 약한 영역 없을 때도 정상
  - E 백업/복원(14): 내려받기 파일명 `mallang-backup-2026-12-21.json`·app/format/version/exportedAt·키 47개(모든 cwq_/cwen_/cwma_)·값 그대로 · Blob+`<a download>`+blob URL·Blob 타입 application/json·메시지·쓰기 0 · Blob 막힘 대체 글상자(45키 JSON) · `JSON 복사하기` execCommand 성공 시 "복사했어요" · execCommand 없는 화면에선 "길게 눌러…" + 글상자 · 미리보기 `키 48개 발견`·새 3·기존 45·쓰기 0 · 확인 `정말 가져올까요?`(병합)·쓰기 0 · 병합 → 새 키 3개만 set·`cwq_stats` 유지·"병합했어요" · 덮어쓰기 확인("되돌릴 수 없어요") → `cwq_stats` 99판으로 교체·새 키 추가·"덮어썼어요"·무관 키 유지 · 빈 저장소에 덮어쓰기 → 내보낸 키/값과 정확히 동일 · 불러온 뒤 2알약·7일 9판/69문제 렌더 · 깨진 JSON·다른 앱·버전 2·외부 키(`evil_key`·`https://…`)·숫자 값·빈 keys·배열 keys 9종 거부(한국어 오류·미리보기/확인 없음·쓰기 0) · 검증 API · 미리보기 취소
  - F 보존/읽기 전용/잠그기(3): 열기·주간 렌더·복사·내려받기 모두 쓰기 0 · `잠그기` → 잠금 카드 복귀·쓰기 0 · 게이트·추가·전환·이름 바꾸기·삭제 전체 흐름 뒤 Maxi 45키 바이트 동일(새 키는 `cwq_children` 하나)
- **Playwright headless Chromium 모바일 레이아웃** (`measure_d.py`, 360×640 · 390×720 · 412×780, `d_layout.json` · 스크린샷 `.browser-tmp/shots_d/`):
  - 보호자 확인 4보기(높이 ≥52px) · 대시보드 3카드(아이 프로필·주간 리포트·백업) · 추가/편집 폼(입력 46px·이모지 44px) · 삭제 확인 · 복사 글상자 · 불러오기 미리보기(3버튼)/확인(2버튼) · 허브 아이 칩 — 모든 뷰포트에서 **가로 넘침 0px**(`scrollWidth − innerWidth = 0`, bodyOx 0), 요소 최대 right ≤ 뷰포트 폭, **44px 미만 터치 대상 0**.
  - 실제 Chromium Blob 내려받기 성공: `mallang-backup-2026-12-21.json` (6,436B · 키 51개, 측정 시드 기준).
  - 허브 아이 칩 1탭 순환 확인(셋째 → 첫째).

## 배포 기록

- 배포 전 스냅숏: `state_before_phase_d.json` / `_values.json` (45키, 값 마커 `voNP69PKlRJuhTSnkCRfcUgEAAAAAAAAAPQ`) → 작업 도중 맥시의 v6.0 사용으로 7키가 더 생겨, 배포 직전 재확인 `state_pre_deploy_d.json` / `_values.json` (**52키**, 값 마커 `voNP69PKlRJuhTSnkCRfcUgEAAAAAAAAASA`).
- 1차 `mini-app update`(2026-12-21 21:40 KST) 후 `clipboard_blocked` 경고(Android/iPhone WebView 에 없는 `navigator.clipboard` 언급)가 나와, 복사 동작을 글상자+`execCommand('copy')` 시도 방식으로 바꾸고 다시 배포했다.
- 최종 `mini-app update` 결과 `seen`: `poNP69PKlRJuhTSnkCRfcUt8j8D5ndk63t5FxtZcYIys` (경고는 docs 17개 `files_left_out` 뿐 · 업로드 43파일+페이지 = 44파일)
- `mini-app pull` SHA-256: `796c6e7095458b68848277c1ebc9ed8af3811d56bcbaa15e646513f4d3c620d0` (= 로컬 `index.html` 758,950B SHA-256)
- 배포 후 `state get`: 52키 전부 배포 직전 값과 바이트 동일 (값 마커 `voNP69PKlRJuhTSnkCRfcUgEAAAAAAAAASA`)
- **용량**: `index.html` 758,950B · 런타임 합계 **10,939,788B (10.433MiB)** — 11.0MiB 한도 여유 594,548B, 10.6MiB 기준 여유 175,117B · 앱 폴더 62파일(docs 18 포함, 80 한도) · 업로드 44파일 · 외부 URL 0.
- Git 커밋: `ea74d80ef8b3a8fa32ff59409153fdbfff01880d` — `feat: Phase D — parent weekly dashboard, multi-child profiles & JSON backup` → `https://github.com/mixqz/claw-word-quiz` `main`
