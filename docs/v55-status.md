# v5.5 Phase B-4 (영어 파닉스 339 → 600단어 보강 · +261 신규 단어 · +36 신규 문장) 상태 — 2026-12-21

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
도구 `mini-apps/clay-word-quiz-tools/` (`b4_content.py`, `prefetch_speech_b4.py`, `build_en_sprite_b4.py`, `build_en_data_b4.py`, `apply_b4_index.py`, `b4_english_block.js`, `test_phase_b4.py`, `b4_old_manifest.json`, `en_sprite_e*_index_pre_b4.json`)

## 배포된 것 (v5.5 Phase B-4)

- **기존 339단어·쌍·문항·문장·음소·E0 26글자·Dolch 220 하트워드·한국어 1,000낱말·수학 26유닛 100% 유지**: `b4_old_manifest.json` 해시로 339단어 · 292쌍 · 584문항 · 55문장 · 64음소 · extras · skillLabels 전 항목이 바이트 동일함을 확인. `en-audio-e0.js`·`en-audio-hw.js`·`en-sprite-e0/hw.mp3`·`en-imgdata-e1/e23/e456.js`·`math-*`·한국어 `imgdata-1..16.js`(451장) SHA-256 불변.
- **정확히 600단어 (단계 간 중복 0, 600 고유)** — `70 + 100 + 110 + 100 + 95 + 125 = 600`:
  - **E1 단모음 a·i·o CVC — 30 → 70 (+40)**: 새 a 16(bat·fat·pat·rat·sat·lap·nap·tap·gap·can·man·ran·dad·sad·tag·ham) · i 13(fin·kid·lid·dim·tin·dip·hip·rip·sip·tip·bib·pit·rim) · o 11(dot·got·lot·rot·pop·hog·jog·pod·rob·sob·job). 3글자 단모음 CVC만. 쌍 **75**(+48 최소대립쌍) · 문항 150 · 문장 **11**(+6) · 음소 8(불변).
  - **E2 단모음 u·e + 나머지 자음 CVC — 60 → 100 (+40)**: u 10(dug·tug·gun·gut·jut·hub·rub·sum·hum·pug) · e 9(den·bet·led·wed·keg·hem·elf·elk·end) · i 8(did·rid·jig·rig·him·rib·lit·hid) · o 5(bob·cob·mob·cod·bog) · a 8(lab·cab·pad·lad·had·nag·rag·wag). 짝꿍 23(불변). 쌍 **114**(+41: 최소 109 + 대조 5) · 문항 228 · 문장 **16**(+6) · 음소 18(불변).
  - **E3 이중자음·블렌드 — 60 → 110 (+50)**: sh 6(shed·shot·shut·cash·rush·hush) · ch 6(chat·much·such·rich·catch·match) · th 4(than·that·them·thing) · ck 4(kick·neck·deck·luck) · ng 2(bang·fang) · wh 1(whack) · 블렌드 27(black·block·brick·clap·clip·crib·drop·drip·flat·flip·fresh·grin·grip·skip·slip·sled·snap·spin·step·trip·sand·send·sent·bump·silk·lift·pink) — 110단어 전체 단모음 1개·V+r 없음·끝 e 없음. 쌍 **87**(+42: 최소 70 + 대조 17) · 문항 174 · 문장 **16**(+6) · 음소 12(불변).
  - **E4 매직 E (VCe) — 60 → 100 (+40)**: a_e 12(came·same·fame·tame·date·hate·mate·gave·cave·case·vase·maze) · i_e 12(dive·hive·mine·ripe·pipe·wipe·pile·mile·mice·nice·white·while) · o_e 9(joke·woke·poke·stone·stove·smoke·spoke·those·chose) · u_e 6(June·dune·fume·rule·rude·fuse) · e_e 1(theme). 짝꿍 20(불변, 새 매직 쌍은 추가하지 않음). 쌍 **79**(+25: 최소 53 + 매직 20 + 대조 6) · 문항 158 · 문장 **16**(+6) · 음소 5(불변, alias 유지).
  - **E5 R-조절 모음 — 55 → 95 (+40)**: ar 9(bar·scar·smart·start·chart·dart·harm·march·lark) · or 7(cork·stork·pork·fort·torn·north·porch) · ore 6(sore·core·bore·chore·snore·wore) · er 4(clerk·stern·herb·perch) · ir 8(fir·sir·chirp·third·twirl·swirl·birth·firm) · ur 6(burp·turf·hurl·curb·lurk·church). 짝꿍 11(불변). 쌍 **83**(+38: 최소 46 + 대조 37) · 문항 166 · 문장 **16**(+6) · 음소 6(불변).
  - **E6 모음팀·이중모음·묵음 — 74 → 125 (+51)**: ee 5(seed·need·keep·deep·sweep) · ea 5(meat·team·dream·cream·heat) · ai 5(main·pain·brain·chain·sail) · ay 3(may·hay·stay) · oa 3(toad·toast·roast) · ow(/oʊ/) 3(grow·crow·blow) · ow(/aʊ/) 3(town·brown·crown) · oo(/uː/) 3(soon·pool·tool) · oo(/ʊ/) 2(cook·wood) · ou 4(mouth·shout·round·sound) · oi 1(join) · au 1(fault) · aw 2(jaw·law) · ew 2(flew·blew) · ue 1(clue) · igh 4(sight·might·fight·bright) · kn 2(know·knock) · wr 1(wrist) · mb 1(climb). 짝꿍 6(불변). 쌍 **90**(+42: 최소 47 + 대조 43) · 문항 180 · 문장 **16**(+6) · 음소 15(불변, alias 유지).
- **합계(영어)**: 단어 **600** · 쌍 **528**(+236) · 문항 **1056**(+472) · 문장 **91**(+36) · 음소 64(불변) · E0 26글자 · 하트워드 220(불변).
- **모든 600단어가 최소 1개 쌍으로 커버**(자동 검증). 신규 261단어 전부가 신규 쌍으로 커버되고, 신규 단어는 이전 단계 GPC 규칙만으로 읽히지 않음(앞당김 0; `test_phase_b4.py` B8).
- **신규 디코더블 문장 36개 (단계별 6개)** — 단계·이전 단계 단어 + 사이트워드만 사용, 선택지는 등록된 쌍:
  - E1 `s6~s11`(The rat sat on the mat. / Dad has a fat pig. / The kid can pat the dog. / The man has a tin cup. / The big lid is on the pot. / The sad rat is in the box.)
  - E2 `e2-11~16` / E3 `e3-11~16` / E4 `e4-11~16` / E5 `e5-11~16` / E6 `e6-11~16` — 전부 탈코딩·선택지 쌍 검사 통과.
- **오디오 = 기존 스프라이트 8개 그대로(파일 수 8개 유지), 이어 붙임** — e1..e6 MP3 끝(기존 55문장·339단어 클립 뒤)에 신규 클립을 GAP 0.40s로 덧붙여 같은 설정으로 재인코딩. **기존 인덱스 항목(타임스탬프)은 한 글자도 바뀌지 않았고**, `<audio id="en-audio">` 1개 유지:
  - `e1` **616,306B · 102.632s**(구 48.285s) +46클립(단어 40+문장 6), 48kbps
  - `e2` **685,322B · 171.232s**(구 119.239s) +46클립, 32kbps
  - `e3` **611,134B · 152.662s**(구 86.270s) +56클립, 32kbps
  - `e4` **609,044B · 152.159s**(구 99.895s) +46클립, 32kbps
  - `e5` **574,144B · 143.428s**(구 86.903s) +46클립, 32kbps
  - `e6` **670,484B · 167.512s**(구 97.233s) +57클립, 32kbps
  - (e0 103,731B · hw 870,060B 불변. E1~E6 합 3,766,434B · 8스프라이트 합 4,740,225B)
  - 새 음소는 없음(기존 64음소 그대로, E4~E6 alias 타임스탬프 일치).
- **영어 홈·허브·기록 탭 라벨 갱신**: 허브 `E0~E6 + 하트워드 · 600단어` · 메타 `단어 600개 · 하트워드 220개 · 쌍 528개 · 소리·글자 64개 · 알파벳 26글자 · 문장 91개` · 영어 홈 헤드 `E0 알파벳 26 · E1 70 · E2 100 · E3 110 · E4 100 · E5 95 · E6 125단어 · 하트워드 220 · 소리·글자 64 · 최소대립쌍 528쌍 · 문장 91` · 단계 카드 sub(E1 CVC 70단어·문장 11 … E6 125단어·문장 16) · 기록 탭 **`8트랙 카드 1001개(알파벳 26 · E1 89 · E2 134 · E3 138 · E4 121 · E5 117 · E6 156 · 하트 220)`**. `body.en-playing` 42px 오디오 pill CSS·레이아웃은 손대지 않음.
- **파일/용량**: `index.html` 628,245B · `en-audio-e1` 58,657B · `e2` 109,597B · `e3` 92,377B · `e4` 94,995B · `e5` 96,306B · `e6` 110,503B(구 대비 +) · 런타임 합계 **8,942,234B (8.53MB)** · 앱 폴더 **53파일**(docs 15 포함, 80 한도) · 업로드 38파일(페이지 1 + 폴더 37). 외부 URL 0 · `data:audio` 0 · mp3 8개.
- **그림**: 신규 클레이 그림 **0장**(크레딧 보존 — 선택 사항이었음). 기존 클레이 그림 451장(국어)+66장(영어) 그대로 재사용 가능하며, 사진 없는 신규 단어는 앱의 글자/패턴 카드로 표시(기존과 동일 동작).

## 자산 사용량 (Phase B-4)

- **`speech` 10회 호출** (같은 목소리 `Aoede`, 전부 1회 성공, 2개 병렬 4): `e1x1`(23) · `e1x2`(23) · `e2x1`(23) · `e2x2`(23) · `e3x1`(26) · `e3x2`(30) · `e4x1`(46) · `e5x1`(46) · `e6x1`(28) · `e6x2`(29) = **신규 297항목**(단어 261 + 문장 36; e1x1/e1x2/e2x1/e2x2 각 23 · e3x1 26 · e3x2 30[단어 24+문장 6] · e4x1 46[40+6] · e5x1 46[40+6] · e6x1 28 · e6x2 29[23+6]).
- **`images` 0회** (신규 그림 없음).
- e6x2 배치에서 0.2초대 잡음 구간 2개가 silencedetect에 잡혀 <0.25s 필터로 제거 후 29클립 정확히 분리(빌더에 기록).

## 검증

- `python3 test_v40.py` — **214 / 214 통과** (무수정)
- `python3 test_phase_a.py` — **120 / 120** (허브 600단어 라벨만 갱신)
- `python3 test_phase_b0.py` — **111 / 111** (E1 70단어·75쌍·150문항·문장 11 등 의도 라벨/한도 갱신)
- `python3 test_phase_b1.py` — **130 / 130** (같은 갱신, 8트랙 1001카드)
- `python3 test_phase_b2.py` — **203 / 203** (E2 100·E3 110 라벨·해시·한도 갱신)
- `python3 test_phase_b3.py` — **245 / 245** (E4 100·E5 95·E6 125 라벨·해시·한도 갱신)
- **`python3 test_phase_b4.py` — 82 / 82 통과** (신규):
  - A: 70+100+110+100+95+125=600 · 600 고유(중복 0) · 신규 261(40/40/50/40/40/51) · 기존 339단어·292쌍·584문항·55문장·64음소·extras·skillLabels 해시 불변 · E0/HW/그림/수학 파일 불변 · 신규 쌍 236·문항 472·문장 36
  - B: 600단어 단계별 탈코딩 규칙(E1 CVC·E2 단모음 CVC·E3 이중자음/블렌드·E4 VCe·E5 r-조절·E6 모음팀/묵음) + 신규 단어 이전 단계 규칙 누수 0
  - C: 단계별 쌍 75/114/87/79/83/90=528 · 모든 쌍 규칙(최소/대조/매직) 유효 · 600단어 100% 커버 · 신규 261단어 신규 쌍 커버 · 문항 1056 쌍 연결 · 신규 대표 쌍
  - D: 91문장 탈코딩·빈칸·선택지=등록 쌍·신규 36문장 답이 단계 단어 · 타임스탬프
  - E: 기존 인덱스 항목 바이트 불변 · 신규 클립 뒤 덧붙임·비겹침·간격 ≥0.35s · 디코드 길이·코덱·비트레이트 · 모든 클립 RMS>0.02 · 간격·패딩·머리/꼬리 무음 · 음소 alias · mp3 8개 · `<audio>` 1개
  - F: esprima(인라인+e1..e6) · 외부 URL 0 · alert/confirm/prompt 0 · 폴더 53파일(<80) · 런타임 8.53MB(<11MB) · 스크립트 순서
  - G: Maxi 45키 로드 무쓰기·바이트 동일 · 허브 600단어/528쌍/91문장 · 영어 홈 카운트 · 단계 카드 sub · E1~E6 이동(스프라이트 전환) · **6단계 단어 라운드 10/10 + 문장 라운드(E1 5/5·E2~E6 10/10)** 칩·클립·선택지·결과·통계·기록 · 비영어 키 보존 · 기존 영어 카드 box 비감소
  - H: 신규 6단계 단어(bat/elf/shed/cave/porch/toast) 복습 카드 6장 → 각 단계 스프라이트 전환·6/6·box 0→1 · 기록 탭 1001카드/8트랙/신규 skill 라벨/최근 기록 · 읽기 전용 · 국어·수학·도감 화면 불변
- **Playwright headless Chromium 모바일 레이아웃** (`measure_b4.py`, 360×640 · 390×720 · 412×780): E1~E6 × (소리·글자/단어 듣기/짧은 문장) + 하트워드(전체·Pre-Primer) 전 모드 모든 문제 `scrollHeight == clientHeight`(640/720/780 = **0px 스크롤**) · 선택지 아래 여백 최소 **86.7px**(360×640 소리·글자) / 209.7px(문장) / 244px(단어). 결과 `.browser-tmp/b4_layout_360/390/412.json`, 스크린샷 `.browser-tmp/shots_b4/`.

## 배포 기록

- 배포 전 스냅숏: `tools/state_before_phase_b4.json` · `state_before_phase_b4_values.json` — **45키**(B-3 43키 + Maxi 가 19:33경 하트워드 `they`·`have` 학습해 생긴 `cwen_card_en:hw:they`·`have` 2키), 배포 직전 재확인 동일(`state_before_phase_b4_deploy.json`).
- `mini-app update` → 페이지 `seen` 마커 **`poNP69PKlRJuhTSnkCRfcUiFG5AqGiE-aqxFiMva_pL8`**, 업로드 38파일(페이지 1 + 폴더 37, docs 15파일 제외).
- `mini-app pull` SHA-256 **`6be51a92c368f46fde2590539d1683466aa787904af04824fefdb87527683a5b`** = 로컬 `index.html`.
- 배포 후 `mini-app state get`: **45키 전/후 완전 동일(`diff []`)**, `tools/state_after_phase_b4.json`.
- GitHub 커밋 `__COMMIT__` (`feat: Phase B-4 — expand English phonics to 600 decodable words`) → `mixqz/claw-word-quiz` main.

## 실기기에서 아직 확인하지 못한 것 (Maxi 10초 체크)

1. 영어 홈 헤드에 `E0~E6 + 하트워드 · 600단어` 와 `E1 70 · E2 100 · E3 110 … 문장 91` 이 보이는지.
2. E1 단어 듣기에서 새 단어(`bat`·`hop` 등) 소리와 `E1 CVC 70단어 · 문장 11` 카드 문구가 보이는지 · E1 짧은 문장에서 새 문장 6개(`s6~s11`)가 나오는지.
3. E2~E6 각 단계에서 새 단어(예: E3 `shed`·E5 `porch`·E6 `climb`)의 소리·패턴 강조가 잘 나오고, 새 문장 6개가 자연스럽게 들리는지.
4. 기록 탭에 `8트랙 카드 1001개(… E1 89 … E6 156 …)`이 표시되는지.
