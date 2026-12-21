# v5.4 Phase B-3 (영어 파닉스 E4·E5·E6 + Dolch 220 하트워드 — 커리큘럼 완주) 상태 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`b3_content.py`, `prefetch_speech_b3.py`, `build_en_sprite_b3.py`, `build_en_data_b3.py`, `gen_en_images_e456.py`, `build_en_imgdata_e456.py`, `make_b3_block.py`, `b3_english_block.js`, `apply_b3_index.py`, `test_phase_b3.py`)

## 배포된 것 (v5.4 Phase B-3)

- **E0~E3 100% 유지**: E0 26글자 · E1 30단어 · E2 60단어(+E1 짝꿍 23) · E3 60단어 — `en-audio-e0/e1/e2/e3.js` · `en-sprite-e0/e1/e2/e3.mp3` · `en-imgdata-e1/e23.js` · `math-units.js` · `math-engine.js` · 한국어 `imgdata-1..16.js`(451장) 모두 SHA-256 바이트 동일.
- **E4 매직 E (무음 e, VCe) — 60단어**: a_e 21(cake·bake·lake·make·name·game·gate·late·wave·tape·cape·cane·mane·made·safe·save·face·race·cage·page·plane) · i_e 16(bike·hike·like·kite·pine·fine·line·nine·five·ride·side·time·dime·bite·hide·wide) · o_e 13(bone·cone·home·hope·nose·rose·rope·note·robe·rode·hole·mole·pole) · u_e 8(tube·cube·cute·mule·flute·tune·huge·use) · e_e 2(these·eve).
  - **짝꿍 20**(무음 e를 떼면 생기는 짧은 모음 CVC): cap·tap·can·mad·man·plan·pin·kit·bit·hid·fin·hop·rob·not·rod·tub·cub·cut·hug·us.
  - **쌍 54 = 매직(무음 e) 20 + 최소대립쌍 29 + 대조쌍 5** · 문항 108. cap/cape · tap/tape · can/cane · mad/made · man/mane · plan/plane · pin/pine · kit/kite · bit/bite · hid/hide · fin/fine · hop/hope · rob/robe · not/note · rod/rode · tub/tube · cub/cube · cut/cute · hug/huge · us/use + mule/mole · cake/kite · cone/cane · time/tune · these/eve · flute/cube. 60단어 모두 쌍으로 커버.
  - **음소(GPC) 5** — `a_e` /eɪ/ · `i_e` /aɪ/ · `o_e` /oʊ/ · `u_e` /juː/ · `e_e` /iː/ (cue: cake·kite·bone·cube·these, 모음 위치 강조 + 무음 e 표시).
  - **디코더블 문장 10**(e4-1…e4-10) — E4/E1~E3 단어 + 사이트워드.
  - 강조: 모음은 **v-magic**(청록), 끝 e는 **silent-e**(회색) · 피드백에 “끝 e는 소리가 없어요” 설명.
- **E5 R-조절 모음 — 55단어**: ar 18(car·jar·far·arm·art·farm·park·barn·card·dark·harp·shark·hard·yard·cart·part·mark·bark) · or 12(fork·corn·horn·storm·horse·short·port·sport·form·cord·born·torch) · ore 4(more·store·score·shore) · er 6(her·fern·verb·herd·germ·term) · ir 7(bird·girl·dirt·shirt·skirt·first·stir) · ur 8(burn·turn·fur·hurt·surf·nurse·purse·curl).
  - **짝꿍 11**(cat·ban·fox·pack·bed·bun·ten·fan·cone·star·for) · **쌍 45 = 최소 19 + 대조 26** · 문항 90. car/cat · barn/ban · fork/fox · corn/cone · bird/bed · burn/bun · turn/ten · farm/fan · park/pack · star/stir · fur/for · card/cord · farm/form · short/shirt · part/port · skirt/shirt · nurse/purse 등. 55단어 모두 커버.
  - **음소(GPC) 6** — ar /ɑr/ · or /ɔr/ · er /ɜr/ · ir /ɜr/ · ur /ɜr/ · ore /ɔr/ (cue: star·fork·her·bird·nurse·store). er·ir·ur 같은 소리 안내.
  - **문장 10**(e5-1…e5-10). 강조: 패턴 덩어리 **r-focus**(호박색).
- **E6 모음팀·이중모음·묵음 — 74단어**: ee 6(bee·tree·feet·green·sleep·sheep) · ea 6(leaf·tea·sea·read·eat·seat) · ai 4(rain·train·tail·nail) · ay 4(play·day·tray·way) · oa 4(boat·coat·road·goat) · ow(/oʊ/) 4(snow·bowl·show·slow) · oo(/uː/) 4(moon·spoon·food·room) · oo(/ʊ/) 3(book·foot·look) · ou 5(cloud·house·mouse·out·loud) · ow(/aʊ/) 4(cow·how·now·down) · oi 3(coin·oil·soil) · oy 3(boy·toy·joy) · au 2(haul·sauce) · aw 4(saw·paw·draw·straw) · ew 2(new·few) · ue 3(blue·glue·true) · ui 1(fruit) · igh 4(night·light·right·high) · kn 3(knee·knife·knot) · wr 2(write·wrap) · mb 3(lamb·comb·thumb).
  - **짝꿍 6**(ship·red·cot·lock·not·lamp) · **쌍 48 = 최소 16 + 대조 32** · 문항 96. ship/sheep · sheep/sleep · feet/foot · tea/sea · read/red · rain/train · play/tray · boat/cot · snow/show · book/look · look/lock · house/mouse · cow/how · now/down · coin/oil · boy/toy · saw/paw · new/few · blue/glue · fruit/true · night/light · knee/knot · knot/not · write/wrap · lamb/lamp · comb/lamb · thumb/comb 등. 74단어 모두 커버.
  - **음소(GPC) 15** — ee ea ai ay oa ow oo ou oi oy aw igh kn wr mb (cue: tree·leaf·rain·play·boat·cow·moon·cloud·coin·boy·saw·night·knee·write·comb).
  - **문장 10**(e6-1…e6-10). 강조: 모음팀 **t-focus**(자주색) · 묵음 **s-focus**(회색) + 묵음 글자(`<span class="silent-letter">` 취소선·흐림).
- **Dolch 220 하트워드(사이트워드) — 220단어 전부 오디오**:
  - **Pre-Primer 40 · Primer 52 · Grade 1 41 · Grade 2 46 · Grade 3 41 = 220** (Dolch 220 전량).
  - 단어마다 **하트 표시(heart 글자 위치)** + 짧은 한국어 팁(예: said → ai [1,2] “ai는 ‘에’”, the → e [2] “약하게 ‘어’”, one [0,1,2], laugh [1,2,3,4], two [1,2] w는 소리 없음, could [1,2,3] l은 소리 없음 …).
  - 영어 홈 `#en-hw` 섹션: **하트워드 듣고 고르기**(220 전체 섞기 · 10문제) + **단계별 5버튼**(Pre-Primer/Primer/Grade 1/Grade 2/Grade 3, 마스터 n/N 표시) + **220단어 전체 목록**(단계별 그룹, 하트 글자 표시·팁, 누르면 그 단어 소리 재생).
  - 문항: 소리를 듣고 같은 단계·비슷한 길이 3개 오답 중 맞는 철자 고르기(4지선다) · 카드 `cwen_card_en:hw:<word>` · skill `HW:<level>` · 상태 문구는 전부 오디오(텍스트 전용 하트워드 0개).
- **영어 홈 = 7단계 + 하트워드**: 단계 카드 **E0~E6 7장**(기본 E1, 마스터 n/N) · `#en-hw` 하트워드 섹션 · `#en-roadmap` 은 **“파닉스 사다리 완성!” 완료 카드 1장**(잠긴 로드맵 칩 없음). 허브 영어 카드 배지 **`E0~E6 + 하트워드 · 339단어`**, 칩 E0~E6 모두 live.
- **오디오 = 스테이지별 스프라이트 8개, `<audio id="en-audio">` 1개**: e0·e1·e2·e3(불변) + **e4 400,064B·99.895s·90클립 · e5 348,029B·86.903s·76클립 · e6 389,406B·97.233s·90클립 · hw 870,060B·217.395s·220클립** (22050Hz 모노 32kbps Aoede). E4~E6 음소(GPC) 클립은 cue 낱말이 이미 그 단계 words/extras에 있어 **별도 녹음 없이 같은 클립 시각을 가리킨다**(alias).
- **복습 탭 = 8트랙**: `cwen_card_en:hw:<word>` 추가 · 복습 묶음에 `E0 … · E6 … · 하트 N 카드` 표시 · 섞인 복습은 문제마다 해당 스프라이트(e0~e6·hw)로 자동 전환 · 하트워드 SRS 카드는 하트 글자 강조 + 팁 + `하트워드` 칩 · `이제 알아요`+되돌리기.
- **기록 탭**: **`8트랙 카드 704개(알파벳 26 · E1 43 · E2 88 · E3 82 · E4 75 · E5 71 · E6 99 · 하트 220)`** · 영어 전체 마스터 % 링(`영어 전체 마스터율`) · **트랙별 마스터 막대 8줄**(♥ 행은 분홍) · 약한 소리·쌍 TOP 2(새 skill 라벨 예 `a_e 매직 E` `c ↔ b` `ar ↔ or`) · 최근 기록 칩(`E4 단어 듣기` · `E5 소리·글자` · `E6 짧은 문장` · `HW 하트워드`).
- **저장**: `cwen_*` + 공용 `cwq_history_<ts>`(`sub:'en'`, `stage:'E0'~'E6'|'HW'`) + `cwq_streak`. **국어 14키·`cwma_*`·기존 `cwen_*`는 이름·형식·값 불변**(기존 카드는 라이트너 진행만).
- **파일/용량**: 새 파일 `en-audio-e4.js` 66,680B · `en-audio-e5.js` 58,534B · `en-audio-e6.js` 67,856B · `en-audio-hw.js` 56,887B · `en-imgdata-e456.js` 194,073B · `en-sprite-e4.mp3` 400,064B · `en-sprite-e5.mp3` 348,029B · `en-sprite-e6.mp3` 389,406B · `en-sprite-hw.mp3` 870,060B. `index.html` 627,976B. 런타임 합계 **7,209,480B (6.88MB)**, 폴더 **53파일**(문서 15 포함, 80 한도). 업로드 파일은 docs 제외(페이지 1 + 폴더 37).
- 외부 URL 0 · `confirm()` 0 · `data:audio` 0 · mp3 8개(스테이지별 1개).

## 자산 사용량 (Phase B-3)

- **`speech` 16회 호출** (같은 목소리 `Aoede`, 배치당 16~37항목, 전부 1회 성공):
  - E4 `e4a`(단어 30) · `e4b`(단어 30) · `e4c`(짝꿍 20+문장 10) 3회
  - E5 `e5a`(28) · `e5b`(27) · `e5c`(짝꿍 11+문장 10) 3회
  - E6 `e6a`(37) · `e6b`(37) · `e6c`(짝꿍 6+문장 10) 3회
  - HW `hw1..hw6`(32씩) · `hw7`(28) 7회
  - (음소 cue 5+6+15=26클립은 각 단계 words/extras 클립에 alias — 추가 호출 0)
- **`images` 36장 = 36회 호출, 재생성 0회** — E4 13 · E5 11 · E6 12. 콘택트 시트 `clay-word-quiz-tools/sheet_en_e456_1.png`·`_2`·`_3`(12장씩)에서 글자·숫자·워터마크 없음 확인. 원본 PNG 36장은 `mini-apps/clay-word-quiz-images-e456/`.
- **한국어 CWQ_IMG 재사용 33단어**: E4 7(cake·lake_shore_v3·game·gate_v4·tape_v3·toy_block·flute_v4) · E5 8(left_arm_v4·backyard_v4·lake_shore_v3·bird_v4·dirt_pile_v4·shirt_v3·wet_stir_v3·hurt_past_v4) · E6 18(leaf·tea_cup_v3·tail_v3·boat_v4·coat_v4·dirt_road_v4·bowl_v3·spoon_v4·book_v4·left_foot_v4·rented_house_v3·little_mouse_v3·front_paw_v4·straw_v4·light·knee·knot_v3·comb). 그림 있는 단어 = E4 20 · E5 19 · E6 30 = **69단어**(신규 36 + 재사용 33).

## 검증

- `python3 test_v40.py` — 실패 0 (212~214/214; T4b 랜덤 카드 유형에 따라 검사 수 변동, 수정 없음)
- `python3 test_phase_a.py` — **120 / 120 통과** (허브 배지·E0~E6 live 칩 라벨만 갱신, 새 JS 로드 추가)
- `python3 test_phase_b0.py` — **111 / 111 통과** (헤드·로드맵·mp3 8개 등 의도 변경 라벨만 갱신)
- `python3 test_phase_b1.py` — **130 / 130 통과** (8트랙 라벨·mp3 8개·허브 문구 갱신. 테스트 시계를 2026-12-21 16:15 KST로 고정해 시간이 흘러도 기한 픽스처가 흔들리지 않게 함)
- `python3 test_phase_b2.py` — **203 / 203 통과** (mp3 8개·스크립트 순서·번들 예산 8MB·8트랙 라벨 갱신, 같은 시계 고정. N 섹션의 무작위 오답이 기존 카드를 되돌리지 않도록 __enPick 래퍼 추가)
- **`python3 test_phase_b3.py` — 245 / 245 통과** (신규):
  - A 스프라이트 4개: E4 90클립(단어 60+짝꿍 20+문장 10) · E5 76클립(55+11+10) · E6 90클립(74+6+10) · HW 220클립 — 비겹침·순서·간격 ≥0.35s·간격 무음(RMS<0.001)·구간 에너지(RMS>0.02)·머리/꼬리 무음·디코드 길이·코덱·32kbps·데이터=인덱스 타임스탬프·**음소 alias(같은 cue 클립과 start/end 일치)**·문장 길이(0.8~4.0s)·보호 파일 12개 SHA 불변·스프라이트 정확히 8개·`<audio>` 1개 유지
  - B E4: 60단어(중복 0 · a_e21 i_e16 o_e13 u_e8 e_e2) · 패턴/가이드/span · 짝꿍 20 · 쌍 54(매직 20+최소 29+대조 5) · 문항 108 · 핵심 plan 쌍 23 · 음소 5(cueSpan 1,1) · 문장 10(탈코딩 검사·등록 쌍 선택지) · skillLabels
  - C E5: 55단어(ar18 or12 ore4 er6 ir7 ur8) · 짝꿍 11 · 쌍 45(최소19+대조26) · 문항 90 · 음소 6 · 문장 10
  - D E6: 74단어(패턴 21종) · 짝꿍 6 · 쌍 48(최소16+대조32) · 문항 96 · 음소 15 · 문장 10 · 묵음 가이드(kn/wr/mb “소리가 없어요”) · 영어 단어 합계 **339**
  - E 하트워드: 220 고유 · 40/52/41/46/41 · heart 인덱스 범위·팁·오디오 220개 서로 다른 구간 · Dolch 대표 단어 존재 · said/the/one/laugh/two/come/could 하트 위치 · skillLabels 5 · roundSize 10 · 텍스트 전용 0
  - F 그림: 한국어 451장 불변 · e1/e23 해시 불변 · `CWQ_EN_IMG456` 36장 360×360 WebP(1–12KB) · 36장 모두 E4~E6 단어에 한 번씩 · 재사용 33 유효 · 그림 단어 20/19/30=69 · 원본 PNG 36장
  - G 정적: esprima(인라인+e4/e5/e6/hw+e456) · 외부 URL 0 · alert/confirm/prompt 0 · setInterval 0 · 키 접두 `en:hw:` · 폴더 52파일(<70) · 번들 6.88MB(<8MB) · mp3 8개 · 스크립트 순서 e0→…→hw→imgdata-e1→e23→e456 · `#en-hw` 위치
  - H mock-DOM: 43키 로드 무쓰기·바이트 동일 · 헤드 counts · 단계 7장(E1 기본) · 완료 로드맵 · 하트워드 섹션(마스터 0/220·5단계 버튼·220 목록·said 하트 2개·탭 재생 hw 스프라이트) · E4/E5/E6 선택 시 모드 3개·스프라이트 전환(e4/e5/e6)
  - I E4: 소리·글자 5문항(매직 5패턴·4지선다) · 오답 피드백 v-magic+silent-e 강조·IPA/desc/가운데 소리 · 느리게 0.75x · 완주 4/5·카드 `en:gpc:<a_e…>` · 단어 10문항(E4 스프라이트 클립·짝꿍 포함)·10/10·카드 `en:w:` · 문장 10문항·10/10
  - J E5: 소리·글자 6문항 · 피드백 2글자 r-focus 덩어리·`가운데 소리` · 5/6 · 단어 10/10 · 문장 10/10
  - K E6: 소리·글자 10문항(15음소) · 피드백 팀/묵음 덩어리 강조 · 9/10 · 단어 10/10 · 문장 10/10
  - K2 결정적 피드백(복습 카드 고정): cape(매직 — v-magic a + silent-e e · /æ/↔/eɪ/ · en_cape WebP 그림) · ar(E5 gpc — cue star의 ar 덩어리) · corn(r-focus or · cone 규칙·오르 desc) · rain(t-focus ai) · knot(s-focus kn + silent-letter k) · 결과 1/5·corn box 0→1·오답은 box 0 유지
  - L 하트워드: 전체 10문항(hw·HW·4지선다·HW 220 칩·`♥ Pre-Primer 하트워드` 배지·hw 스프라이트 자동 재생) · 느리게 0.75x · 오답 피드백 하트 span 수=heart 수·팁·단계명·카드 en:hw box 0 · 10문항 모두 클립 일치 · 9/10 결과·카드 en:hw·history en-hw stage HW · Pre-Primer 단계 라운드 10/10·`HW:pre` 통계 증가·결과 ‘한 번 더 풀기’가 단계 유지
  - M 통합 복습: 배지 5(E0·E4·E5·E6·HW) · 블록 카드 수=기존+5·`E4 1`·`E5 1`·`E6 1`·`하트 1 카드`·(5문제) · SRS 카드 said 하트 2개·하트워드 칩·팁 · 복습 5문항이 E0 letter gpc/E4 word/E5 gpc/E6 word/HW hw · 문제마다 e0/e4/e5/e6/hw 스프라이트·클립·태그 일치 · 5장 box 0→1·결과 5·배지 숨김 · `이제 알아요` box 5 manual due+30d·토스트 ‘said’·되돌리기 바이트 복원
  - N 기록: `8트랙 카드 704개(… · 하트 220)`·마스터 n · 막대 8줄(1/75·1/71 포함) · 약한 skill 라벨 `c ↔ b`·`a_e 매직 E` · 최근 기록 `E4 단어 듣기`·`E5 소리·글자`·`E6 짧은 문장`·`HW 하트워드` · 통계 12/120/79% · 읽기 전용
  - O 보존: Maxi 현재 **43키** — 로드 바이트 동일·쓰기 0; E4 단어·E5 gpc·E6 문장·HW g1 4판 뒤 국어·수학·기존 cwen_* 전부 보존(기존 영어 카드는 라이트너 진행만), 새 키는 `cwen_*`+`cwq_history_(sub:en)`+`cwq_streak`뿐 · 통계 +4판/+36문제/+32정답 · 한국어 한 판·도감 1,000·수학 26유닛 정상
- **Playwright headless Chromium 모바일 레이아웃** (`measure_b3.py`, 360×640 · 390×720 · 412×780):
  - E4/E5/E6 × (소리·글자/단어 듣기/짧은 문장) + 하트워드(전체·Pre-Primer) 전 모드 모든 문제: `scrollHeight == clientHeight`(640/720/780) · 선택지 아래 여백 ≥ 86.7px(E4~E6)·≥ 56.1px(HW 360×640) 확보 — 도크·다음 버튼에 걸리지 않음. 스크린샷 `.browser-tmp/shots_b3/`.

## 배포 기록

- 배포 전 스냅숏: `tools/state_before_phase_b3.json` — **43키**(국어·수학 14 + 이전 영어 카드 26 + `cwen_stats` + 공용 기록 9 … 2026-12-21 18:49 state get). 배포 직전 재확인도 43키 완전 동일.
- `mini-app update` → 페이지 `seen` 마커 **`poNP69PKlRJuhTSnkCRfcUifISuVrZ0avl3tgt9PZWlk`**, 업로드 38파일(페이지 1 + 폴더 37: 신규 `en-audio-e4/e5/e6/hw.js`·`en-imgdata-e456.js`·`en-sprite-e4/e5/e6/hw.mp3` 포함, docs 14파일은 형식 제한으로 제외).
- `mini-app pull` SHA-256 **`ef62d63394e9ab0e501d54ab17a9d915c278055a68f9f7e8359e21b311294d7e`** = 로컬 `index.html`.
- 배포 후 `mini-app state get`: 43키 전/후 완전 동일(`diff []`, `tools/state_after_phase_b3.json`).
- GitHub 커밋 `__COMMIT__` (`feat: Phase B-3 — complete English phonics E4/E5/E6 + Dolch 220 heart words`) → `mixqz/claw-word-quiz` main.

## 실기기에서 아직 확인하지 못한 것 (Maxi 10초 체크)

1. 영어 홈에서 `E4`를 눌러 **매직 E 단어 듣기**에서 `a`가 청록, 끝 `e`가 회색으로 보이고 소리가 잘 나오는지.
2. `E5` 단어 듣기에서 `ar/or/er/ir/ur` 덩어리가 호박색으로 강조되는지 · `E6`에서 `ee·ea·ai…` 자주색과 `kn·wr·mb`의 묵음 글자(취소선)가 보이는지.
3. **하트워드** 섹션에서 `하트워드 듣고 고르기`와 단계 버튼(Pre-Primer 등), `220단어 전체 목록 보기`에서 `said`의 하트 두 글자와 소리가 좋은지.
4. `복습` 탭에 `하트 N 카드`가 보이고, 하트워드 복습 카드를 풀면 `en-sprite-hw.mp3`로 소리가 바뀌는지.
5. `기록` 탭에 `8트랙 카드 704개` 요약과 8줄 막대(♥ 포함)가 보이는지.
