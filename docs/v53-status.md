# v5.3 Phase B-2 (영어 파닉스 E0·E2·E3 확장 — 4단계 열림 · 150단어) 상태 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`b2_content.py`, `build_en_sprite_b2.py`, `build_en_data_b2.py`, `gen_en_images_e23.py`, `build_en_imgdata_e23.py`, `b2_english_block.js`, `apply_b2_index.py`, `test_phase_b2.py`)

## 배포된 것 (v5.3 Phase B-2)

- **E0 알파벳 소리·음운 — 26글자(A–Z)**: 글자마다 `/ipa/`·한국어 힌트·설명·첫소리 cue 낱말(apple, ball, cat … box는 끝소리, zebra)과 스프라이트 클립. 활동 2가지 — **알파벳 소리 짝짓기**(cue 낱말을 듣고 `Aa` 카드 4개 중 글자 고르기) · **첫소리 찾기**(큰 글자 카드를 보고 그 소리의 cue 낱말을 3개 중에 고르기). `c`는 /k/(크), `q`는 /kw/, `x`는 /ks/(끝소리)로 안내.
- **E1 그대로 유지**: 30단어 · 최소대립쌍 27쌍 · 음소 8 · 문장 5 · 그림 19 · `en-sprite-e1.mp3`(48.285s · 43클립) · `en-audio-e1.js` · `en-imgdata-e1.js` — 파일 해시 바이트 동일.
- **E2 단모음 u·e + 나머지 자음 — 60단어** (E1과 중복 0): sun·run·cut·nut·bus·mug·rug·tub·gum·bun·fun·pup·bud·mud·hug·jug·cub·hut / red·ten·hen·net·wet·vet·jet·web·leg·peg·egg·yes·men·beg·fed·get·let·met·pet·gem / wig·fig·bin·win·lip·zip·kit·hit·bit·fit·six·fix·mix·quiz·quit / fog·hop·nod·rod·jam·yak·wax.
  - **E1 짝꿍 23단어**(cat, cot, hat, hot, bad, bed, bag, big, pig, mat, pot, fan, cup, pen, pin, sit, set, dog, dig, top, mop, log, fox)을 E2 스프라이트에 함께 녹음해 **최소대립쌍 73쌍**(최소 69 + 대조 4) · **문항 146**. cat/cut · cot/cut · hat/hut · hot/hut · bad/bud · bed/bud · bag/beg · big/beg · pig/peg · mat/met · pot/pet · fan/fun · cup/pup · net/nut · gum/gem · bun/bin · red/rod · fog/fig · leg/log · fox/fix … + egg/peg·yes/yak·jam/yak·wax/web 대조쌍. **60단어 모두 쌍으로 커버**.
  - **음소(GPC) 18개** — u /ʌ/ · e /e/ + 나머지 자음 b g k h r l w j y x qu v z d f n (E1 8음소와 겹침 0). `x`는 box의 끝소리 /ks/.
  - **디코더블 문장 10개** — E2/E1 단어 + 사이트워드(a·the·is·on·in·has·up)만 사용, 빈칸 선택지는 등록된 쌍.
- **E3 이중자음·연속자음 — 60단어** (E1·E2와 중복 0): sh 8(ship shop fish dish wash wish shell brush) · ch 8(chin chop chip chick chest chess lunch bunch) · th 9(thin then this bath path math moth thick + …) · ck 8(duck sock lock rock back pack pick peck) · ng 7(ring king wing sing song long hang) · wh 4(when whip which whisk) · 블렌드 16(frog crab grab drum flag star stop swim desk tent lamp nest hand milk jump gift).
  - **최소대립쌍 35 + 대조쌍 10 = 45쌍 · 문항 90**. ship/chip · ship/shop · ship/whip · shop/chop · chin/thin · thin/this · with/wish · bath/path · sock/lock · ring/wing · sing/song · when/then · thin/then · whip/chip · chick/thick · chest/chess · lunch/bunch · stop/shop · crab/grab + 대조쌍(shell/brush·duck/drum·frog/flag·star/stop·swim/stop·desk/tent·lamp/milk·nest/gift·jump/lamp·which/whisk). **60단어 모두 커버**. 디그래프 쌍은 두 글자 덩어리(`sh`·`ch`·`th`·`wh`)를 보라색 한 덩어리로 강조하고 `digraphGuide`로 /ʃ/·/tʃ/·/θ/·/w/를 설명.
  - **음소(GPC) 12개** — 디그래프 6(sh ch th ck ng wh) + 블렌드 6(st dr fl tr gr sw). `ck`·`ng`는 끝소리 cue(duck·ring).
  - **디코더블 문장 10개** — E3/E2/E1 단어 + 사이트워드.
- **클레이 그림 30장 신규**(E2 15 + E3 15) → `en-imgdata-e23.js` (`window.CWQ_EN_IMG23`, 360×360 WebP q52 base64, 144,143B). 원본 PNG 30장은 `mini-apps/clay-word-quiz-images-e23/`. en_bus 1장은 창문이 글자 O처럼 보여 1회 재생성. **한국어 CWQ_IMG 재사용**: E2 13장(sun·carpet·flower_bud_v4·dirt_pile_v4·sit_hug·red_color_v3·hen·egg·lips_v3·hop_hop_v3·nodding_v3·jam_v4·candle_wax_v4) + E3 16장(sailboat_v3·flower_shop_v4·fish_v3·plate_v3·wash_face_v3·brush_v3·new_chick_v3·school_meal_v3·dirt_road_v4·lock_v3·frog·crab·flag_v4·desk_v4·camping_v3·milk_bottle_v3). 그림 있는 단어 = E2 28 · E3 31 = **59단어**.
- **영어 홈 = 단계 고르기**: `E0 · E1 · E2 · E3` 4장 카드(단계별 마스터 n/N 표시, 누르면 활동이 바뀜, 기본 선택 E1) · `E4 · E5 · E6`는 `다음 단계에서 열려요` 로드맵 칩 3개. 허브 영어 카드 배지 **`E0~E3 열림 · 150단어`**, E0~E3 칩 live.
- **오디오 = 스테이지별 스프라이트 4개, `<audio id="en-audio">` 1개**: 처음 페이지는 E1만 미리 불러 두고, 단계를 고를 때만 `src`를 바꾼다(`en-sprite-e0.mp3` · `e1` · `e2` · `e3`). 모든 스프라이트 22050Hz 모노 **32kbps** Aoede — e0 103,731B·25.829s·26클립 / e1 290,298B·48.285s·43클립 / e2 477,387B·119.239s·111클립(단어 60+짝꿍 23+음소 18+문장 10) / e3 345,521B·86.270s·82클립(단어 60+음소 12+문장 10). 모든 문제에 다시 듣기 + 느리게 0.75x.
- **복습 탭 = 3과목 그대로**: 영어 카드 id 확장 — `cwen_card_en:l:<letter>`(E0 26) · `en:w:<word>` · `en:gpc:<key>` · `en:s:<sid>`(e2-1…·e3-1…). 라이트너 0→1→3→7→14→30일, `이제 알아요`+되돌리기. 복습 묶음에 단계별 카드 수(E0 … · E1 … · E2 … · E3 …) 표시, 섞인 복습은 문제마다 해당 단계 스프라이트로 자동 전환. 도크 배지 = 국어+수학+영어 대기 합계.
- **기록 탭**: `4단계 카드 239개(알파벳 26 · E1 43 · E2 88 · E3 82)` 요약 · 영어 마스터 % 링 · **단계별 마스터 막대 4줄** · 약한 소리·쌍 TOP 2(단계별 skill 라벨 합쳐 표시, 예 `E2:a-u`→`a ↔ u`) · 최근 기록 칩에 단계 표기(`E2 단어 듣기` · `E0 첫소리 찾기` · `E3 짧은 문장`).
- **저장**: `cwen_*` + 공용 `cwq_history_<ts>`(`sub:'en'`, `stage:'E0'|'E1'|'E2'|'E3'|'MIX'`) + `cwq_streak`. **국어 14키·`cwma_*`는 이름·형식·값 불변.**
- **파일/용량**: 새 파일 `en-audio-e0.js` 12,519B · `en-audio-e2.js` 74,576B · `en-audio-e3.js` 53,063B · `en-imgdata-e23.js` 144,143B · `en-sprite-e0.mp3` 103,731B · `en-sprite-e2.mp3` 477,387B · `en-sprite-e3.mp3` 345,521B. `index.html` 605,424B. 런타임 합계 **4,735,339B (4.52MB)**. 폴더 43파일(문서 14 포함, 80 한도). 업로드 파일은 docs 제외.
- 외부 URL 0 · `confirm()` 0 · `data:audio` 0 · mp3 4개(스테이지별 1개).

## 자산 사용량 (Phase B-2)

- **`speech` 8회 호출** (같은 목소리 `Aoede`, 배치당 22~30항목):
  - `e0a`(26 cue) 1회 · `e2a`(단어 30) · `e2b`(단어 30) · `e2c`(E1 짝꿍 23) · `e2d`(음소 18+문장 10) 4회 · `e3a`(단어 30) · `e3b`(단어 30) · `e3c`(음소 12+문장 10) 3회.
- **`images` 30장 + 재생성 1장 = 31회 호출** — 30장 모두 첫 시도에 성공, 콘택트 시트(`clay-word-quiz-tools/sheet_en_e23_1.png`·`sheet_en_e23_2.png`)에서 글자·숫자·워터마크 없음 확인. en_bus는 창문 달걀 모양이 글자 O처럼 보여 1장 재생성(`sheet_en_e23_bus_regen.png`) 후 깨끗함 확인.

## 검증

- `python3 test_v40.py` — 실패 0 (210~214/214; T4b 랜덤 카드 유형에 따라 검사 수 변동, 수정 없음)
- `python3 test_phase_a.py` — **120 / 120 통과** (허브 배지·live 칩 라벨만 갱신)
- `python3 test_phase_b0.py` — **111 / 111 통과** (배지·로드맵·mp3 4개 등 B-2 의도 변경 라벨만 갱신, 핵심 검사 유지)
- `python3 test_phase_b1.py` — **130 / 130 통과** (4단계 라벨·카드 239개·mp3 4개·허브 문구만 갱신, E1 데이터/스프라이트/레슨 검사 그대로)
- `python3 test_phase_b2.py` — **203 / 203 통과**:
  - A 스프라이트: E0 26 · E2 111 · E3 82클립 비겹침·범위·구간별 에너지(RMS>0.02)·간격 무음·디코드 길이·코덱·32kbps·보호 파일 해시 불변
  - B E0: 26글자 A–Z · cue 위치 규칙(x만 끝소리) · IPA/힌트/설명/52 skillLabels
  - C E2: 60단어(중복 0·E1 중복 0·u18 e20 i15 o4 a3) · 짝꿍 23 · 73쌍(최소 69 + 대조 4) 유효 최소대립쌍 · 146문항 · 음소 18 · 문장 10(탈코딩 자동검사) · skillLabels
  - D E3: 60단어(패턴 포함) · 45쌍(최소 35 + 대조 10) · 90문항 · 음소 12 · 문장 10 · skillLabels · 영어 단어 합계 150
  - E 그림: 30장 360×360 WebP 유효(장당 1–12KB) · 새 키 30 모두 한 번씩 사용 · 재사용 13+16 · 59 그림 단어 · 한국어 451장 불변
  - F 정적: esprima · 외부 URL 0 · setInterval 0 · 파일 42(<60) · 번들 4.52MB(<5.0MB) · 4스프라이트 · 스크립트 로드 순서
  - G~K mock-DOM: 단계 고르기 E0~E3 · 로드맵 E4~E6 · 스프라이트 전환(e0→e2→e3→e1) · 오디오 점검 진단 · E0 소리 짝짓기(10문제·Aa 카드·`en:l:` 카드) · E0 첫소리 찾기 · E2 소리·글자/단어/문장 · E3 소리·글자/단어/문장 + 결정적 디그래프(`sh` 덩어리 강조·/ʃ/ /tʃ/)·대조쌍(frog/flag) 피드백
  - L 통합 복습: 4단계 카드 섞인 5문제(문제마다 스프라이트 전환) · 배지 합계 · 이제 알아요+되돌리기
  - M 기록: 4단계 카드 239개 · 링 1% · 단계별 막대 4줄 · 약한 쌍 라벨 병합 · 단계 표기 최근 기록 · 읽기 전용
  - N 보존: Maxi 현재 **23키**(국어·수학 14 + 영어 E1 파일럿 9) — 로드 시 바이트 동일·쓰기 0; 4단계 영어 5판 뒤에도 국어·수학 14키 바이트 동일, 기존 영어 카드는 삭제·손상 없이 라이트너 형태만 유지; 새 키는 `cwen_*`+`cwq_history_(sub:en)`+`cwq_streak`뿐; 국어 한 판·수학 진입 정상

## 배포 기록

- 배포 전 스냅숏: `tools/state_before_phase_b2.json` — **23키** (Maxi 원래 14키 + E1 파일럿에서 생긴 `cwen_card_en:w:` 8개(bed·bug·cap·dog·hat·pig·pin·set) + `cwen_stats` 1판 10/10).
- `mini-app update` → 페이지 `seen` 마커 **`poNP69PKlRJuhTSnkCRfcUq5HEw0TYUPApJ9YhmS86So`**, 폴더 28파일 + 페이지 1 = 29파일 업로드(신규 `en-audio-e0.js`·`en-audio-e2.js`·`en-audio-e3.js`·`en-imgdata-e23.js`·`en-sprite-e0.mp3`·`en-sprite-e2.mp3`·`en-sprite-e3.mp3` 포함, docs 14파일은 형식 제한으로 제외).
- `mini-app pull` SHA-256 **`2c1b4ceb7d86abb0ca5d840b6a31dc71c078a0c2bf2652299205e3d57e2febd9`** = 로컬 `index.html`.
- 배포 후 `mini-app state get`: 23키 전/후 완전 동일(`diff []`, `tools/state_after_phase_b2.json`).
- GitHub 커밋 **`b9c80a5`** (`feat: Phase B-2 — English phonics E0/E2/E3 (letters, CVC u/e, digraphs & blends)`) → `mixqz/claw-word-quiz` main.

## 실기기에서 아직 확인하지 못한 것 (Maxi 10초 체크)

1. 영어 홈에서 단계 카드 `E0`를 눌러 **알파벳 소리 짝짓기**(apple을 듣고 `Aa` 고르기)와 **첫소리 찾기**가 좋게 들리는지.
2. `E2`로 바꿨을 때 첫 소리가 잘 나오는지(스프라이트가 `en-sprite-e2.mp3`로 바뀌며 로드되는지).
3. E2 단어 듣기에서 새 그림(en_bus·en_mug·en_pup·en_fog·en_gem…)이 피드백에 보이는지.
4. E3 단어 듣기에서 디그래프(`sh`·`ch`…)가 보라색 한 덩어리로 강조되는지.
5. `복습` 탭에 단계별 카드 수(E0~E3)가 보이고, `기록` 탭에 4단계 요약(239장 카드·단계별 막대)이 보이는지.

## 모바일 컴팩트 레이아웃 수정 (2026-12-21 · Phase B-2 polish)

Maxi 피드백(2026-12-21, Android): "선택지가 스크롤 없이 첫 화면에 다 보이도록 해줘. 지금은 다시듣기 버튼이 너무 크다"

- **다시 듣기 버튼 축소**: 96px 높이의 세로 큰 스피커 버튼 + 따로 줄바꿈된 `느리게 0.75x` → **가로 알약 한 줄 42px**(`🔊 다시 듣기` + `🐢 느리게 0.75x`). 기기 음성(비교) 버튼도 같은 줄로 이동(목소리 있을 때만). 터치 대상 42px(≥40).
- **영어 풀이 화면만 모바일(≤719px) 컴팩트**: `body.en-playing` + `#en-play`/`#en-stage` 한정. `en-stage` 최소높이 제거·패딩 `clamp(5px,1.25dvh,8px)`, 첫소리 글자 `clamp(36px,11vw,52px)`, 문장 `clamp(18px,5.4vw,25px)`, 힌트 11.5px, 안내문 15px, 진행바 10px, 카드 간격 6px. 선택지 `clamp(54px,10dvh,64px)`(GPC 4지선다 `clamp(58px,10.6dvh,68px)`), 간격 7px. **국어·수학·와이드(≥720px) 화면 불변.**
- **검증(Playwright headless Chromium, 전 모드 × 전 문항)**: 360×640 · 390×720 · 412×780 모두 `scrollHeight == clientHeight`(스크롤 0), 마지막 선택지 bottom이 고정 `#next-bar`(360×640에서 top 492) 위에 20px 여유 + 도크 위 86px 여유.

| 360×640 (마지막 선택지 bottom / 화면 높이) | 이전 | 이후 |
|---|---|---|
| E0 소리 짝짓기 (4지선다) | 715.1 (frame 204.1) | **471.3** (frame 77.5) |
| E0 첫소리 찾기 (3지선다) | 732.2 (frame 339.2) | **464.8** (frame 157.3) |
| E1/E2/E3 단어 듣기 (2지선다) | 511.1 | **314.0** |
| E1/E2/E3 짧은 문장 (2지선다) | 594.4 | **348.3** |
| 페이지 scrollHeight | 827 (스크롤 187px) | **640 = 손가락 높이 (스크롤 0)** |

390×720: gpc 715.1→472.0 · first 738.5→452.6 · sent 568.3→350.4 · scrollHeight 827→720. 412×780: gpc 715.1→472.0 · first 725.0→455.0 · sent 570.5→351.9 · scrollHeight 827→780.
- 기존 테스트 통과: `test_v40.py` 214/214 · `test_phase_a.py` 120/120 · `test_phase_b0.py` 111/111 · `test_phase_b1.py` 130/130 · `test_phase_b2.py` 203/203 (검사 수정 없음).
- 배포: 페이지 `seen` **`poNP69PKlRJuhTSnkCRfcUggH2l9v60But04gAbOoDEU`** · `mini-app pull` SHA-256 **`4f953afadbd87c2cf717426728506527e87dab695e6b4bb63fab9fc77d0bdc81`** = 로컬 `index.html` · 저장값 43키 배포 전후 바이트 동일(`diff []`, `tools/state_before_polish.json`·`state_after_polish.json`).
- GitHub 커밋: **`3e54e3e`** (`fix: compact English audio controls so choices fit above the fold on mobile`) → `mixqz/claw-word-quiz` main.

## 다음 (멈춤 지점)

E4 Magic E · E5 R-controlled · E6 모음팀·이중모음·묵음 + Dolch 220 하트워드(남은 ~450단어 · 그림 ~90장 · speech 6~8회)는 Phase B-3에서.
