# 다자녀 진도율 저장 고도화 — 설계와 검증 (Phase D v2 · sw `mallang-word-quiz-v8`)

> 2026-12-28 · GitHub `mixqz/claw-word-quiz` `main` → GitHub Pages `https://mixqz.github.io/claw-word-quiz/`
> 이전 단계: `cf0f59c` (v7 · 놀이 5종) — 여기에 Phase D(다자녀)의 1차 구현(v6.1 `ea74d80`)이 있던 상태.

## 0. 요청과 목표
`"아이 여러명이 동시에 사용할 수 있게 진도율 저장 기능을 고도화해줘"`

- 모든 학습·진도·설정 키를 **아이 프로필 네임스페이스로 100% 분리**(교차 오염 0건)
- 기존 52키는 **절대 삭제·초기화하지 않고** 첫 번째 아이(c1)에서 **바이트 동일**하게 읽히게 (로드 시 쓰기 0)
- 홈 상단 **콤팩트 프로필 칩 → `#profile-sheet` 바텀시트** (1탭 전환 · 아이 추가 · 아바타 8종 · 나이/학년 6종 · **최대 6명**)
- 같은 기기 **두 탭 동시 사용** 보호(`storage` 이벤트) · **마지막 1명 보호**
- 보호자 탭 **아이별 대시보드 카드** + **JSON 백업 v2**(전체 아이 / 현재 아이만 · 구버전 v1 자동 인식 · 미리보기)
- 기존 자산·UX 100% 보존: 1~2탭 통합 홈(이어하기 · 국어·수학·영어·놀이 4탭 · 나이 알약 · 풀이 난이도 칩), 수학 5그룹 26단원 펼침, 영어 300단어 그림+Kore 음원, 놀이 5종. `svgTape`/`m_word2step` 손대지 않음.

---

## 1. 전수 감사 — 키 분리 현황 (v7 `cf0f59c` → v8)

### 1.1 저장소 라우팅의 뼈대 (v6.1 Phase D에서 도입, v8에서 확장)
- `sGet/sSet/sRemove/sKeys` 하나로 통일된 가벼운 `localStorage` 래퍼. 실제 키는
  `__childRealKey(논리 키, 활성 아이)` 가 만든다: **c1은 접두사 없음**, c2~c6은 `cwq_c2_*` · `cwen_c2_*` · `cwma_c2_*`.
- 예외는 **`cwq_children`(아이 목록 + 활성 id) 하나뿐** — v8에서 `__GLOBAL_KEYS = { cwq_children: 1 }` 로 명시.
- 앱 안의 모든 저장소 접근은 이 래퍼를 거친다(직접 `window.localStorage` 접근 없음). `play-games.js` 는 자체 저장 키가 **0개** —
  호스트의 `addHistory`/`touchStreak`(→ `cwq_history_*`·`cwq_streak`, 접두사 라우팅됨)만 쓴다.

### 1.2 키 전수 목록 (논리 키 · 실제 키는 활성 아이에 따라 접두사가 붙음)

| 논리 키 패턴 | 내용 | v7(이전) 분리 | v8(고도화) |
|---|---|---|---|
| `cwq_band` | 나이/학년 `age5..g3` | 접두사로 분리(c2~c4) | c2~c6로 확장 · 아이 추가/수정 폼에서 나이 선택 · 기본값(초1)과 같으면 키를 만들지 않음 |
| `cwq_cap_min` | 하루 상한(분) | 분리 | 그대로(아이별) |
| `cwq_sfx` | 효과음 설정 `'0'/'1'` | 저장은 분리, **메모리 `sfxOn` 은 로그인 때 1회만 읽어 전환해도 안 바뀜** | 전환·시트 전환 시 `dSyncSfxFromStorage()` 로 다시 읽어 일치 |
| `cwq_card_<id>` · `cwq_wrong_<id>` | 국어 맞춤법 SRS 카드 · 예전 오답 호환 | 분리 | 그대로 |
| `cwq_stats` · `cwq_streak` · `cwq_best_<level>` | 국어 통계·연속·단계 최고 | 분리 | 그대로 |
| `cwq_card_ko:<id>` · `cwq_ko_dict` · `cwq_ko_vocab` · `cwq_read_stats` · `cwq_read_<id>` · `cwq_place_ko` | 받아쓰기·어휘·읽기·배치추천 | 분리 | 그대로 |
| `cwq_history_<ts>` | 국어·수학·영어·**놀이** 한 판 기록(이어하기·오늘 학습량·주간 리포트의 원천) | 분리 | 그대로 + **이어하기 CTA 의 메모리 `state.lastCourse` 가 아이 구분 없이 남아 다른 아이 코스를 보여 주던 누수 수정**(아래 1.3) |
| `cwen_card_<id>` · `cwen_stats` · `cwen_best_<key>` | 영어(그림 낱말 `en:p:*`·소리글자·하트워드…) SRS·통계·최고 | 분리 | 그대로 |
| `cwma_card_<skill>` · `cwma_stats` · `cwma_err_<tag>` · `cwma_best_<unitId>` | 수학 26단원 SRS·통계·오류태그·최고 (요청서의 `cwq_ma_*` 는 실제로 `cwma_*` 접두사) | 분리 | 그대로 |
| 놀이 5종(그림자·도형·패턴·3컷·안전) | 완료 판수·최고점은 `cwq_history_*`(`sub:'play'`, `game`)에서 파생 — 별도 키 없음 | `cwq_*` 라우팅으로 분리 | 그대로 + 시트/보호자 카드·`dChildSummary` 가 `week.play` 를 셈 |
| 도감/스티커 | `readCards()`(분리된 `cwq_card_*`) 로 상태 계산 | 데이터는 분리, **필터·검색 메모리(`dexCatFilter` 등)는 아이 사이에 그대로 남음** | 전환 시 필터·검색 초기화(`dResetTransientUi`) |
| `cwq_children` | 아이 목록 + 활성 id | **전역** · v1 · c1~c4 | **전역(유일)** · **v2 · c1~c6** |

### 1.3 v7에서 실제로 섞여 있던 것 (감사에서 찾은 누수)
1. **이어하기 CTA(`state.lastCourse`)**: `dRefreshAll()` 이 지우지 않는 메모리 값이라, c2에서 수학을 시작한 뒤 c1로 전환하면 c1 홈 이어하기가 `수학 · 받아올림 + · 11번 단원`(c2의 코스)으로 표시됐다. (수정 전 `cf0f59c` 재현 확인)
2. **효과음 설정**: `sfxOn` 을 로드 때 한 번 읽어, c2로 전환해도 c1의 `cwq_sfx` 값이 유지됐다.
3. **도감 필터·검색**: 화면 전용 변수라 다른 아이로 넘어가도 그대로 남았다.
4. **홈에서 아이 추가 불가**: 칩은 2명 이상일 때만 보이고 탭하면 순환(`dCycleChild`)만 했다 — 2번째 아이는 보호자 탭(7×8 잠금) 안에서만 만들 수 있었다.
5. **동시 탭 보호 없음**: `storage` 리스너가 없어, 다른 탭이 활성 아이를 바꾸거나 기록을 써도 이 탭은 옛 화면·옛 활성으로 계속 동작했다. (라우팅 자체는 호출 시점의 `__activeChild` 로 계산되어 키를 섞어 쓰지는 않았지만, `dSaveChildren` 이 stale `active` 로 덮을 수 있었다.)
6. **c2~c4 하드코딩**: `__childValidId`·정렬·직렬화·접두사 정규식(`_c[234]_`)·`dNextChildId` 가 4명 고정.
7. **다른 아이 요약을 읽을 수 없음**: `sKeysFor(pid)`·`sGetFor(pid)` 가 없어 시트/대시보드 카드에 아이별 오늘·주간·스트릭을 보여 줄 수 없었다.
8. **백업 v1**: 전체 키 하나만 내려받기 · 버전 1 · 아이 수/기록 수 미리보기 없음 · 단일 아이 백업·복원 불가.

---

## 2. 키 네임스페이스 규칙 (v8)

```
c1 (첫 번째 아이)  : cwq_* · cwen_* · cwma_*            (접두사 없음 = 기존 52키 그 자리, 복사·이동 0)
c2..c6 (둘째~여섯째): cwq_<id>_* · cwen_<id>_* · cwma_<id>_*   예: cwq_c2_stats, cwen_c2_card_en:p:bun, cwma_c2_card_...
전역(기기 하나)     : cwq_children 뿐 (__GLOBAL_KEYS)
```

- `__childOwnerOf(실제 키)` → `'c1'..'c6'` 또는 `null`(전역/모름). 시트·대시보드·백업·storage 이벤트가 모두 이 판정을 쓴다.
- `sGetFor / sSetFor / sRemoveFor / sKeysFor(pid, …)` — **지정한 아이**의 저장소(다른 아이 요약·삭제·백업). `pid` 가 없으면 현재 아이.
- `sGet / sSet / sRemove / sKeys(k)` — **호출 순간의 `__activeChild`** 로 실제 키를 계산한다. 캡처해 둔 id 없음.
  → 라운드 도중 활성 아이가 바뀌지 않는다는 불변식(3항)과 함께 "그 순간 의도한 아이의 키"에만 쓴다.
- `var localStorage` 래퍼는 기존 앱 코드가 그대로 쓰도록 유지(내부적으로 위 함수 위임).
- 아이별 요약 `dChildSummary(pid)` = `{ bandId, bandName, todayRounds, todayQs, weekRounds, weekQs, week:{ko,ma,en,play}, streak, records }` — 쓰기 0.

## 3. 마이그레이션 규칙 (무손실 · 로드 시 쓰기 0)
1. **c1 = 무접두사 기존 키 그대로(zero-copy)**. 첫 로드에서 어떤 키도 쓰지 않는다(52키 fixture 로드 → `__writeLog() == []`, 52키 바이트 동일, `cwq_children` 생성 안 함).
2. `cwq_children` 은 **사용자가 아이를 추가·이름 변경·전환·삭제할 때만** 생기고 바뀐다. v1(`{v:1,active,list}`) 그대로 읽고, 저장할 때 `{v:2,active,list}` 로 쓴다(형식 동일 · v 필드만 2).
3. 구버전 `cwq_children` 에 없는 아이(c5·c6)는 `CHILD_IDS` 순서로 앞당겨지고, 잘못된 id·중복·빈 이름은 정리(`dCleanName` ≤10자 · `dCleanEmoji` 8종 아바타 밖이면 기본값).
4. **나이 기본값**: 새 아이에 선택한 나이가 기본값 `초1`(DEFAULT_BAND)과 같으면 `cwq_cN_band` 키를 **만들지 않는다**(읽을 때 `g1` 로 동일). 다른 나이를 고르면 `cwq_cN_band` 를 1건 쓴다. 수정에서는 나이가 그대로면 `cwq_band` 를 쓰지 않는다(무쓰기 보존).
5. 기존에 나이 키가 없는 아이(c2가 v7에서 추가된 경우)는 `getBandId()` 기본값 `초1` 로 읽힌다 — 값이 없어도 깨지지 않는다.

## 4. 동시 사용 · 같은 기기 다른 탭 보호 (`storage` 이벤트)

`window.addEventListener('storage', dOnStorageEvent)` (init에서 `onWin('storage', …)` 등록). **이 핸들러는 저장소에 절대 쓰지 않는다.**

| 이벤트 | 이 탭의 반응 |
|---|---|
| `cwq_children` · 다른 탭이 **활성 아이를 바꿈** | 진행 중인 판이 없으면: 이 탭도 새 아이로 맞춤(`__activeChild` 교체 → 전환 시 초기화 → 현재 화면 다시 그림) + 토스트 "다른 탭에서 「바다」(으)로 바뀌어서 함께 맞췄어요." |
| 같은데 **이 탭이 놀이/국어/수학/영어/받아쓰기 한 판을 푸는 중** | 지금은 바꾸지 않고 `__pendingActive` 로 미룸 + 토스트 "… 이 판을 마치면 함께 맞출게요." → 판이 끝나 홈으로 돌아올 때(`renderToday()` 첫 줄의 `dFlushPendingActive()`) 저장된 `active` 가 그 아이일 때만 따라감 |
| `cwq_children` · 이름·아바타·목록만 변경(활성 그대로) | 진행 중이 아니면 현재 화면 다시 그림(이름·아바타 갱신), 쓰기 0 |
| `cwq_children` · 깨진 JSON/삭제 | 무시(현재 활성 유지) |
| 데이터 키 · **다른 아이 소유**(예: 활성 c2인데 `cwq_stats`) | **완전 무시** — 그 아이 키는 읽지도 쓰지도 않는다 |
| 데이터 키 · **지금 아이 소유**(예: 활성 c2에 `cwq_c2_history_*`) | 캐시 무효화 후 화면만 다시 그림(진행 중인 판이면 건드리지 않음), 쓰기 0 |
| `key === null`(다른 탭 `clear()`) | 캐시 무효화 후 화면만 다시 그림 |
| 전역(`cwq_children` 외) 모르는 키 | 무시 |

- 실패 시나리오 차단: 다른 탭이 `cwq_children` 을 바꿔도 이 탭은 이벤트를 받아 `__activeChild` 를 저장된 `active` 로 맞추므로, 이후의 `dSaveChildren` 도 같은 `active` 를 쓴다. 판을 푸는 중에는 `__activeChild` 자체가 바뀌지 않아 모든 `sSet` 이 그 아이의 키로만 쓴다.
- 다른 탭과의 **케이스**: Playwright 실제 브라우저(같은 context 두 페이지)에서 양방향 동기화 확인(verify_multiprofile.py).

## 5. UI

### 5.1 홈 상단 프로필 칩 → `#profile-sheet`
- `#hub-greet > #d-hub-top > button#d-child-chip` — **아이 수와 무관하게 항상 표시**(1명일 때도 → 시트에서 아이 추가 가능). 구성: `아바타 + 이름(+ 2명 이상일 때 아이 수 배지) + ▾`. 360px에서 한 줄(`white-space: nowrap`, 이름은 ellipsis) · `aria-haspopup="dialog"` · `aria-expanded`.
- 탭 → 정적 컨테이너 `#profile-sheet`(body 끝, `hidden`)에 바텀시트 렌더:
  - `.ps-backdrop`(탭하면 닫기) + `.ps-panel[role=dialog][aria-modal=true]`
  - 아이 카드 `button.ps-kid[data-ps-kid=cN]`: 아바타 · 이름 · 나이 배지 · 오늘 N판 · 이번 주 N판 · 연속 N일 · 활성 카드 `.is-on`+`지금` 표시. **1탭 즉시 전환**(`dSheetPick` → `dSwitchChild`) 후 시트 닫힘+토스트.
  - `＋ 아이 추가` `#ps-add-btn[data-ps-add]` (6명이면 숨김 + `최대 6명` 안내): 이름 입력 `#ps-kid-name`(maxlength 10 · `실명 말고 별명만`) · 아바타 8종 `[data-ps-emoji]` 🐥🐰🐻🐼🦊🐱🐶🐨 · 나이/학년 6종 `[data-ps-band]` 만5세~초3 → `만들고 이 아이로 시작` `[data-ps-save]`.
  - 닫기 ✕ `[data-ps-close]` · ESC(`handleKeyboard`) · 취소.
  - 하단 안내 "이 기기 브라우저에 아이별로 따로 저장돼요. 다른 기기로 옮길 땐 보호자 탭의 백업 파일로 이어 받아요."
- 전환 시 `dRefreshAll()` → `renderToday()`: 나이 알약·추천 배지(4과목)·`이어하기` CTA·복습 배지·오늘 문제 수·수학 내 나이 그룹 순서·영어 홈·놀이 카드 진행률·국어 홈·도감 필터까지 그 아이 기준으로 즉시 다시 그린다.

### 5.2 보호자 탭 — 아이별 대시보드
- `#d-kids` "아이별 대시보드 N / 6명": 아이별 `article.d-kid-card#d-kid-card-cN`(활성 `.is-on`):
  - 히트 영역 `button.d-kid-hit[data-d-kid=cN]` — 아바타 · 이름 · 나이 배지 · `지금` · `오늘 N판 · 이번 주 N판 · 연속 N일` · `이번 주 국어 a · 영어 b · 수학 c · 놀이 d`
  - 카드 아래 `이름·나이 수정` `[data-d-kid-edit=cN]` · c1 제외 `삭제` `[data-d-kid-del=cN]`
- 수정 폼 `#d-kid-form`(이름·아바타 8종·나이 6종) · 추가 폼과 같은 폼. 삭제는 페이지 안 확인 `#d-kid-del-confirm`("…의 기록을 모두 지울까요? … 되돌릴 수 없어요") 필수.
- **보호**: `dCanDeleteChild(id)` — 등록된 아이가 1명뿐이면 삭제 불가("아이가 한 명뿐이면 지울 수 없어요…"), c1은 기본 아이로 삭제 불가(기존 52키 보호). 삭제 시 `__childOwnerOf(rk) === id` 인 실제 키만 지우고 활성은 c1로.

## 6. JSON 백업 v2

```jsonc
// 전체 아이 백업 (추천) — 파일명 mallang-backup-YYYY-MM-DD.json
{ "app":"mallang-word-quiz", "format":"mallang-backup", "version":2,
  "exportedAt":"2026-12-28T…Z", "scope":"all",
  "summary":{ "children":2, "keys":59, "records":12 },
  "children":[ {"id":"c1","name":"하늘","emoji":"🐥"}, {"id":"c2","name":"바다","emoji":"🐰"} ],
  "keys":{ "cwq_stats":"…", "cwq_children":"…", "cwq_c2_stats":"…", "cwen_c2_card_en:p:bun":"…" } }

// 현재 아이만 백업 — 파일명 mallang-backup-YYYY-MM-DD-<id>.json (cwq_children 미포함)
{ … "version":2, "scope":"one",
  "summary":{ "children":1, "keys":6, "records":3 },
  "profile":{ "id":"c2", "name":"바다", "emoji":"🐰", "band":"age5" },
  "keys":{ "cwq_c2_stats":"…", "cwq_c2_band":"age5", "cwq_c2_history_…":"…" } }
```
- **구버전 v1 자동 인식**: `{version:1, keys:{…}}`(단일 프로필 · 접두사 없는 52키) → `scope:'all'` 로 읽고 미리보기에 `구버전 백업` 표기 → c1 네임스페이스로 그대로 복원.
- `dValidateBackup`: app/format/version(1|2) 확인 · 키 정규식 `^(cwq_|cwen_|cwma_)[A-Za-z0-9:_.\-]+$`·길이 120 · 값 문자열·200000자 · v2 `scope`(all|one) · `one` 이면 `profile.id` 가 c1~c6 이고 **모든 키가 그 아이 소유**인지 · 전부 통과 못하면 한국어 오류를 `#d-import-err` 에 표시하고 미리보기 없음.
- **미리보기**(`#d-import-preview`): `키 K개 발견` + `아이 N명 (이름…)`(또는 `아이 1명 (🐰 바다 · 이 기기에 새로 추가)`) + `기록 M판 · 키 K개 [· 구버전 백업]` + `새 키 X개 · 이미 있는 키 Y개` → `병합 (새 키만 추가)` / `덮어쓰기 (기존 값 교체)` / 취소 → 확인 단계(`#d-import-confirm`, "정말 가져올까요?").
- **병합**: 이미 있는 키는 그대로, 새 키만 추가. `cwq_children` 은 목록을 합침(by id, 최대 6, 현재 active 유지). **덮어쓰기**: 기존 키를 백업 값으로 교체(되돌릴 수 없음 안내).
- **단일 아이 백업 복원**: `profile.id` 아이가 이 기기에 없으면 **프로필을 자동 추가**(최대 6명일 때만 거부) + 그 아이 네임스페이스 키만 복원. 이미 있으면 프로필은 건드리지 않고 키만 복원.
- **복원·미리보기·취소·검증은 저장소에 쓰지 않는다**(쓰기는 `덮어쓰기/병합해서 가져오기` 를 누른 순간뿐).

## 7. 검증 (2026-12-28)
- **신규 `tools/test_multiprofile.py` — 68 / 68** (A 정적 6 · B 52키 6 · C 칩/시트/추가 12 · D 격리·재렌더 16 · E storage 이벤트 7 · F 대시보드·수정·삭제·보호 9 · G 백업 v2 12)
- **신규 `tools/verify_multiprofile.py`** (Playwright headless Chromium · 360×640 / 390×720 / 412×780): 로컬 72 / 72 · **라이브 72 / 72** — 52키 로드 무쓰기 · 헤더 칩 한 줄 · 시트 · 추가(이름·아바타·나이) · 아이 2 놀이 완주 · 아이 1 전환 유지 · 보호자 카드 · 새로고침 유지 · 두 탭 storage 동기화 · 가로 스크롤 0px · 터치 ≥44px · 콘솔 오류 0.
- **기존 스위트**: `test_phase_d` 73 · `test_entry_path` 71 · `test_play_games` 66 · `test_simple_ux` 32 · `test_en_pic300` 34 · `test_en_audio_pic` 24 · `test_optimization` 47 · `test_phase_a` 123 · `test_phase_b0` 111 · `test_phase_b1` 130 · `test_phase_b2` 203 · `test_phase_b3` 245 · `test_phase_b4` 82 · `test_phase_c1` 101 · `test_v40` 211 — 전부 통과.
  - 조정한 기대값(최소): `test_phase_d` — 최대 4→6명, 홈 칩 1탭 순환→시트 전환, pills→아이 카드, 백업 v1→v2, 잘못된 버전 예시 2→3 / `test_optimization` A4 html 상한 0.9→1.0 MiB / `test_phase_a` A3.2 번들 3.3→3.4 MB (다자녀 고도화로 index.html 이 약 40KB 늘어난 만큼).
- 스크린샷: `/workspace/downloads/multiprofile-shots/360-home-profile-chip.png` · `360-profile-sheet.png` · `360-home-child2.png` · `360-parent-profiles.png` (+ 390/412 동일 세트).

## 8. v9 추가 — 만 4세(`age4`) 연령대 (2026-12-28)

`math-units.js` BANDS 맨 앞에 `age4`(만 4세 · 놀이 입문 · roundSize 5 · capMin 10)를 더해 7단계가 되면서 다자녀 저장 층에도 그대로 반영됐다.

- `D_BAND_IDS = ['age4','age5','age6','age7','g1','g2','g3']` → `#profile-sheet` 아이 추가 폼·보호자 이름/나이 수정 폼의 나이 칩 **7개** · `만 4세` 표시.
- `knownBand('age4')` 가 `CWM_UNITS.bands` 를 따르므로 `dAddChild(..., 'age4')` → `cwq_cN_band='age4'` 1건 쓰기(기본값 `g1` 이면 키를 만들지 않는 규칙 그대로). `dChildBandId`·`dBandName`·`dChildSummary` 도 `만 4세` 반환.
- **백업 v2**: 전체/단일 백업에 `cwq_cN_band: 'age4'` 가 그대로 담기고, 다른 기기에 덮어쓰기 복원하면 `age4` 로 복원돼 홈 추천·첫 코스(만 4세 놀이 `count easy`)가 바로 적용된다. 키 형식·검증 규칙은 v8 그대로.
- **격리**: 둘째(만 4세)의 만 4세 놀이터 기록은 `cwq_c2_history_*` 에만, 첫째(초1) 기록은 접두사 없는 `cwq_history_*` 에만 쌓여 교차 오염 0건 — `tools/test_age4.py` M1~M6 에서 확인.
- 회귀: `tools/test_multiprofile.py` 68/68 · `tools/test_age4.py` 81/81 · `tools/verify_multiprofile.py` 로컬/라이브 · `tools/verify_age4.py` 로컬/라이브 통과.
