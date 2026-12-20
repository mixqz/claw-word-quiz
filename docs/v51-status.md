# v5.1 Phase B-0 (영어 파닉스 오디오 스파이크 + E1 샘플 파일럿) 상태 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`build_en_sprite_e1.py`, `build_en_data_e1.py`, `extra_b0.css`, `tail.html`, `test_phase_b0.py`)

## 배포된 것 (v5.1 Phase B-0)

- **영어 카드 활성화** — 과목 허브의 `영어` 카드가 `파일럿 · E1 샘플` 버튼으로 열림(E1 칩 `is-live`, E0~E6 칩 유지).
- **영어 홈** `#en-home` — `E1 샘플 레슨 시작 (10문제)` · E0~E6 로드맵(E1 `지금 여기`, 나머지 `샘플 확인 후 제작 예정`, “샘플 확인 후 전체 600단어 제작 예정”) · **오디오 점검 패널**(개별 단어 cat · 스프라이트 연속 점프 cat→cot→pin→pen · 느리게 0.75x/보통 1.0x · 진단 Audio/MP3/WebSpeech · 영어 목소리가 있을 때만 Web Speech 비교 버튼).
- **E1 샘플 레슨** — 소리 듣기 → 최소대립쌍 철자 2개 중 고르기 → 즉시 파닉스 피드백(다른 글자 색 강조: a #C7442F · e #9A6A0F · i #2F6DB5 · o #237A55 · u #6A45A0 · 자음 #4B5563, 규칙+소리 안내, 재사용 클레이 그림 4장, `다시 듣기`, 선택 시 `기기 음성(비교)` 버튼은 en 목소리가 있을 때만) + Web Audio SFX + 고정 `#btn-next`.
- **오디오** — `en-sprite-e1.mp3` (117,106B · 19.419s · MP3 22050Hz 모노 48kbps · Aoede · 19단어, 단어 사이 0.40s, 앞 50ms 여백) 를 `<audio id="en-audio" preload="auto">` 로 상대 경로 재생. `currentTime = start` → `(end-start)/rate` 뒤 pause. `speech` 호출은 원본 1회(`downloads/en-sprite-e1-raw.mp3`, 179,180B, 22.31s)뿐.
- **데이터** — `en-audio-e1.js` (9,352B): 단어 19개 타임스탬프·뜻·IPA·모음 / 최소대립쌍 11쌍 / 문항 22개(쌍마다 양방향). 재사용 클레이 그림: `cat→mama_cat_v3`, `bag→school_bag_v4`, `cup→tea_cup_v3`, `pig→pig` (신규 이미지 0장). 나머지 15단어는 글자 카드.
- **저장 (엄격히 `cwen_*` 만)** — `cwen_card_en:w:<word>` (라이트너 0→1→3→7→14→30일, 국어·수학과 동일 형식) · `cwen_stats` `{rounds, answered, correct, bySkill}`. 영어 활동은 `cwq_*` · `cwma_*` · `cwq_streak` · `cwq_history_*` 를 **하나도 쓰지 않는다**(영어 카드는 국어 복습 배지·목록에도 새지 않음 — 파일럿 한정, Phase B-1에서 영어 복습 연결).
- **번들** — `index.html` 543,884B + `math-units.js` 19,600B + `math-engine.js` 90,791B + `en-audio-e1.js` 9,352B + `en-sprite-e1.mp3` 117,106B + `imgdata-1..16.js` 2,416,611B = **3,197,344B (3.05MB)**. 폴더 33파일(문서 포함, 80 한도).
- 외부 URL 0 · `confirm()` 0 · `data:audio` 0.

## 검증

- `python3 test_v40.py` — **210 / 210 ~ 212 / 212 통과, 실패 0** (T11.5만 Phase B-0의 로컬 스프라이트 1개를 허용하도록 갱신; 총검사 수 변동은 기존 조건부 T4b.3·4 검사 때문).
- `python3 test_phase_a.py` — **120 / 120 통과** (A2.5·D1.5·D1.6·D1.10 영어 카드 상태 반영, 날짜에 기대던 D1.9·D4.2를 오늘 날짜 기록 시드로 고침).
- `python3 test_phase_b0.py` — **111 / 111 통과**:
  - A 스프라이트: 크기·코덱(22050Hz 모노 mp3 48k)·길이(19.419s)·19구간 비겹침·구간별 음성 에너지(RMS>0.02)·간격 무음(RMS<0.001)·타임스탬프↔실제 디코드 일치
  - B 데이터: 19 CVC 단어·11 최소대립쌍(철자 1글자 차이)·22문항 중복 0·재사용 그림 4장 존재 확인
  - C 정적: esprima·외부 URL 0·파일 수/용량·mp3 1개뿐
  - D mock-DOM: 허브·영어 홈·로드맵·점검 패널(개별/점프 4연속/속도 0.75x/진단/Web Speech 비교 버튼은 en 목소리 있을 때만)
  - E mock-DOM: 레슨 10문제·자동 재생·정답/오답 피드백·색 강조·다시 듣기·SFX·고정 `#btn-next`·결과·틀린 단어 다시 풀기·다시 풀기·SRS box 상승과 due 간격
  - F 저장: 영어 한 판 뒤 기존 14키 바이트 불변, 새 키는 `cwen_*` 뿐, 국어 복습·기록·국어 한 판 정상

## 배포 기록

- 배포 전 스냅숏: `tools/state_before_phase_b0.json` (14키)
- `mini-app update` → 페이지 `seen` 마커 **`poNP69PKlRJuhTSnkCRfcUkZ5ttjY70x-pZkV8-BAvQs`**, 폴더 20파일 업로드(`en-audio-e1.js`, `en-sprite-e1.mp3` 포함, docs 11파일은 형식 제한으로 제외).
- `mini-app pull` SHA-256 `9013f84dc3c6865564aa0ebe557db3bb59f4650785990099aa38d0cf038afde7` = 로컬 `index.html`.
- 배포 후 `mini-app state get`: 14키 전/후 완전 동일(`diff {}`).

## 실기기에서 아직 확인하지 못한 것 (Maxi 10초 체크)

1. 영어 카드 → `오디오 점검 패널` → `개별 단어 테스트 (cat)` : 소리가 바로 나고 앞뒤가 안 잘리는지(무음 스위치 켜진 상태도).
2. `스프라이트 연속 점프 (cat→cot→pin→pen)` : 네 단어가 겹치거나 끊기지 않고 차례로 나는지.
3. `속도: 느리게 (0.75x)` → 다시 `개별 단어 테스트 (cat)` : 느려지고 음조가 이상하지 않은지.
4. `음성 지원 여부 진단` : Audio 있음 / MP3 probably / Web Speech 있음·없음 표시 확인(아이폰은 en 목소리가 있으면 `Web Speech 비교` 버튼도 보임).
5. `E1 샘플 레슨 시작` → 문제를 열 때 소리가 자동으로 나는지, `다시 듣기`·`다음 문제`를 빠르게 눌러도 이전 소리가 즉시 끊기고 새 소리가 나는지, 10문제 결과까지 정상인지.
