# v5.2 Phase B-1 (영어 파닉스 E1 완성 — 30단어 · 음소 8 · 문장 5) 상태 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`gen_en_images_e1.py`, `build_en_sprite_e1_full.py`, `build_en_data_e1.py`, `build_en_imgdata_e1.py`, `apply_b1_index.py`, `b1_english_block.js`, `test_phase_b1.py`)

## 배포된 것 (v5.2 Phase B-1)

- **E1 스테이지 완성** — B-0 의 19단어·11쌍을 그대로 두고 **신규 11단어**(mat, map, pan, pot, mop, top, box, fox, log, van, fan)를 더해 **30단어 · 최소대립쌍 27쌍 · 문항 54**.
- **음소(GPC) 8개** — `a /æ/`(apple) · `i /ɪ/`(igloo) · `o /ɑ/`(octopus) · `c /k/`(cat) · `t /t/`(top) · `p /p/`(pig) · `m /m/`(map) · `s /s/`(sit). 첫소리 cue 단어를 듣고 4지선다 글자 고르기. `c` 는 글자 이름이 아니라 `/k/` 소리로 안내.
- **디코더블 문장 5개** — E1 단어 + 사이트워드(a, the, is, on, in, has)만 사용, 빈칸 낱말은 최소대립쌍 2지선다.
  1. `The cat is on the mat.` (mat ↔ map)
  2. `The pig is in the box.` (box ↔ fox)
  3. `The pot is hot.` (hot ↔ pot)
  4. `The cop has a cap.` (cap ↔ cop)
  5. `The van is big.` (big ↔ pig)
- **클레이 그림 19단어** — B-0 재사용 4장(`cat→mama_cat_v3`, `bag→school_bag_v4`, `cup→tea_cup_v3`, `pig→pig`) + **신규 클레이 15장** `en-imgdata-e1.js` (`en_mat, en_map, en_pan, en_pot, en_mop, en_top, en_box, en_fox, en_log, en_van, en_fan, en_hat, en_dog, en_cot, en_cap`). 재사용 키가 아닌 11단어는 색 구분 글자 카드(모음 색 강조).
- **오디오 스프라이트 1개 확장** — `en-sprite-e1.mp3` 48.285s · 43클립(단어 30 + 음소 cue 8 + 문장 5), 22050Hz 모노 48kbps · Aoede. 앞 19단어 타임스탬프는 B-0 와 동일(첫 클립 cat 0.120–0.742s). `<audio id="en-audio">` 1개 그대로. 모든 문제에 **다시 듣기(1.0x) + 느리게 0.75x**.
- **영어 홈** — 허브 영어 카드 배지 **`E1 완성 · 30단어`**(E0·E2~E6는 `E1 확인 후 제작 예정` 로드맵). 활동 3버튼: `소리·글자 (음소 8)` · `단어 듣기 (30단어 · 최소대립쌍 27쌍, 10문제)` · `짧은 문장 (5문장)`. **오디오 점검 도구**는 기본 **접힘** 드로어(펼치면 B-0 진단 버튼 4개 + Web Speech 비교 그대로).
- **복습 탭 = 3과목** — 국어 3묶음 + 수학 복습 + **영어 복습**(`cwen_card_en:w:<word>`, `en:gpc:<letter>`, `en:s:<sid>`; 라이트너 0→1→3→7→14→30일; `이제 알아요` + 되돌리기; `영어 복습 시작하기`). 도크 배지 = **국어+수학+영어 대기 합계**.
- **기록 탭(부모 요약) = 3과목** — 영어 요약: E1 마스터 % (43카드), 판·문제·정답률, **가장 많이 헷갈리는 소리·쌍 TOP 2**, 최근 영어 기록(단어 듣기/소리·글자/짧은 문장/영어 복습). 한국어 셀렉터(`.stat`, `.prow`, `.weak-name`, `.hist-row`, `.srs-group`)는 그대로 두고 영어는 별도 블록(`#en-records-block`, `.en-stat`, `.en-hist-row`, `.en-srs-card`)으로 분리.
- **저장** — `cwen_card_*` · `cwen_stats`(bySkill 에 최소대립쌍 skill `a-o`/`c-m`…, `gpc-a`…, `sent`) + 공용 `cwq_history_<ts>`(`sub:'en'`, mode `en-word`/`en-gpc`/`en-sent`/`en-review`, stage E1) · 공용 `cwq_streak`. **국어 14키·`cwma_*` 는 이름·형식·값 불변.**
- **파일/용량** — 새 파일 `en-imgdata-e1.js` 76,705B; `en-audio-e1.js` 24,970B; `en-sprite-e1.mp3` 290,298B; `index.html` 580,289B. 런타임 합계 **3,499,264B (3.34MB)**. 폴더 35파일(문서 13 포함, 80 한도). 업로드 파일 22개.
- 외부 URL 0 · `confirm()` 0 · `data:audio` 0 · 새 mp3 파일 추가 0(스프라이트 1개 확장).

## 자산 사용량 (Phase B-1)

- **`images` 15회 호출** — 15장 모두 1회에 성공, 재생성 0장. 첫 콘택트 시트(`clay-word-quiz-tools/sheet_en_e1.png`)에서 글자·숫자·워터마크·결함 없음 확인(360×360 WebP q55, 원본 PNG는 `mini-apps/clay-word-quiz-images-e1/`).
- **`speech` 2회 호출** (같은 목소리 `Aoede`):
  - `downloads/en-sprite-e1b-raw.mp3` (21.70s) — 신규 11단어 + 음소 cue 8단어
  - `downloads/en-sprite-e1c-raw.mp3` (9.82s) — 문장 5개
  - B-0 원본 `downloads/en-sprite-e1-raw.mp3` (22.31s, 19단어)와 함께 단일 스프라이트로 재조립(`build_en_sprite_e1_full.py`, silencedetect −45dB/0.15s, 0.30s 미만 내부 쉼은 합침).

## 검증

- `python3 test_v40.py` — **212 / 212 통과** (수정 없음)
- `python3 test_phase_a.py` — **120 / 120 통과** (D1.5 허브 배지 문구만 `E1 완성 · 30단어`로 갱신)
- `python3 test_phase_b0.py` — **111 / 111 통과** (B-1 의도 변경에 맞춰 카운트·배지·저장 키·복습/기록 연결 단언만 갱신, 핵심 검사 유지)
- `python3 test_phase_b1.py` — **130 / 130 통과**:
  - A 스프라이트: 43클립 비겹침·범위·구간별 에너지(RMS>0.02)·간격 무음·디코드 길이·코덱·B-0 앞 19단어 순서 보존
  - B 데이터: 30단어(중복 0)·27쌍 유효 최소대립쌍·54문항·음소 8(cue 첫글자 일치)·문장 5(탈코딩 자동검사: E1 단어 + 사이트워드만)·skillLabels
  - C 그림: 15장 360×360 WebP 유효(장당 1–12KB)·재사용 4장·19 그림 단어·한국어 451장 불변
  - D 정적: esprima·외부 URL 0·setInterval 0·폴더 34→35파일·런타임 3.34MB·단일 `<audio>`
  - E~J mock-DOM: 허브↔영어 홈(3활동·접힌 점검 드로어)·소리·글자(8문제·0.75x·gpc 카드)·단어 듣기(10문제·그림 피드백·c→/k/)·짧은 문장(5문제·빈칸·문장 피드백)·복습 3과목(배지 4 = 1+1+2·영어 복습 한 판·이제 알아요/되돌리기)·기록 3과목(마스터 5%·약한 쌍 TOP 2 `a ↔ o`→`c ↔ m`·최근 영어 기록 2줄)
  - K 보존: Maxi 14키 **바이트 동일**(영어 3활동·국어 한 판·수학 진입 뒤에도)·국어/수학/도감 셀렉터 불변

## 배포 기록

- 배포 전 스냅숏: `tools/state_before_phase_b1.json` — **23키** (Maxi 원래 14키 + Maxi 가 B-0 E1 파일럿을 1판 풀어 생긴 `cwen_card_en:w:` 8개( bed·bug·cap·dog·hat·pig·pin·set) + `cwen_stats` 1판 10/10).
- `mini-app update` → 페이지 `seen` 마커 **`poNP69PKlRJuhTSnkCRfcUgPdiRCu40IqtybUvXTCQfc`**, 폴더 22파일 업로드(신규 `en-imgdata-e1.js` · 갱신 `en-audio-e1.js` · `en-sprite-e1.mp3` · `index.html` 포함; docs 12파일은 형식 제한으로 제외).
- `mini-app pull` SHA-256 **`602a88060d5b127ec1721d4ce30cd71ab54a96f06e84dd5bb778744392a93e0a`** = 로컬 `index.html`.
- 배포 후 `mini-app state get`: 23키 전/후 완전 동일(`diff {}`, `tools/state_after_phase_b1.json`).

## 실기기에서 아직 확인하지 못한 것 (Maxi 10초 체크)

1. 영어 홈 → `소리·글자` 첫 문제에서 cue 단어(예: apple)가 또렷하게 나오고, 4개 글자 중 맞는 것을 고를 수 있는지.
2. `단어 듣기` 에서 새 단어 그림(mat·map·box·fox·van…)이 피드백에 잘 보이는지, `느리게 0.75x` 가 음조 이상 없이 들리는지.
3. `짧은 문장` 에서 문장 전체가 한 번에 들리고 빈칸 낱말 고르기가 되는지.
4. `복습` 탭에 국어·수학과 함께 `영어 복습` 묶음(이전 B-0 에서 푼 8단어 카드 포함)이 보이고, 도크 배지 숫자가 세 과목 합계인지.
5. `기록` 탭에서 영어 요약(마스터 % · 약한 소리·쌍 TOP 2 · 최근 영어 기록)이 보이는지.

## 다음 (멈춤 지점)

E0, E2~E6 전체 확장(남은 ~570단어 · 그림 120~180장 · speech 8~12회)은 Maxi 가 E1 을 들어 보고 승인하면 착수한다.
