# v10 — 한국어 동화 구연 음성 전면 보강 (`ko-kr-storyteller-9`)

2026-12-28 · sw.js `mallang-word-quiz-v10` · 단일 목소리 **`ko-kr-storyteller-9`**(부드러운 동화 구연, 여성)

만 4세 놀이터·놀이 5종(10종)과 국어 받아쓰기·맞춤법·짧은 글 읽기에 **오프라인 한국어 음성**을 붙였다.
영어 그림 낱말 300단어(`Kore`)에서 검증한 파이프라인(`tools/build_en_audio_pic.py`)을 한국어에 그대로 적용했다.

## 0. 점검 — 기존 국어 소리는 어떻게 났나

| 모드 | 기존(전) | v10(후) |
|------|----------|---------|
| 만 4세 놀이터 5종 · 놀이 5종 | **소리 없음**(지시문은 글자만) | 문제 지시·칭찬·재시도·개수 숫자·상황 질문 전부 오프라인 음성 + `🔊 다시 듣기` |
| 국어 자모 받아쓰기 | 오프라인 c1 스프라이트 `ko-sprite-dict.mp3` **150단어만**(1~3음절 후보 895 중 17%). 나머지 745는 *소리 없는* 그림·문맥 문제(Web Speech 없음) | v10 `ko-audio-dict.js` **1,000낱말 전량**(받아쓰기 후보 895 + 4음절 이상 105) — 받아쓰기 8문항 모두 소리 있음. c1 스프라이트는 폴백으로 보존 |
| 국어 맞춤법 퀴즈 | `#btn-listen`(문장 듣기)이 **Web Speech 전용**(`speechSynthesis` 없으면 버튼 숨김 · ㅐ/ㅔ vowel 제외 780문항) · 오디오 파일 0 | v10 `ko-audio-extra.js`의 문장 듣기 클립 `s.<id>` **120문항**(비-vowel, 난이도×유형 18칸 고루 6~7개) — `speechSynthesis` 없어도 버튼이 뜨고 재생. 나머지는 기존처럼 Web Speech 폴백. 정답 낱말은 `w.<id>`(dict 팩)로 전량 확보 |
| 국어 짧은 글 읽기 40편 | 오프라인 c1 스프라이트 `ko-sprite-read.mp3`(지문 40편) · **안내·확인 질문 소리 없음** | v10 `extra` 팩: 지문 **문장 113개** (`r.<pid>.<i>`) + 확인 질문 40(`rq.<pid>`) + 안내 7(`p.*`) — 지문 듣기는 문장 클립을 차례로 이어 재생. c1 스프라이트는 폴백으로 보존 |

## 1. 산출물

| 파일 | 내용 | 클립 | 길이 | MP3 | JS(base64) |
|------|------|-----:|-----:|----:|-----------:|
| `ko-audio-play.js` | 놀이 10종 공통(재시도 6 · 칭찬 10 · 안내 8) + 색깔 8색×2 + 개수 숫자 10 + 크기 지시문 16 + 게임 소개 10 + 놀이 5종 지시문 5(별칭 2 포함) + 도형 퍼즐 30 + 생활 안전 36 | **145**(키 147) | 382.20s | 1,529,228B | 2,044,812B |
| `ko-audio-dict.js` | 받아쓰기·맞춤법 정답 낱말 `w.<id>` **1,000낱말 전량** | **1,000** | 1,151.09s | 4,604,780B | 6,172,965B |
| `ko-audio-extra.js` | 읽기 지문 문장 113 + 확인 질문 40 + 안내 7 + 맞춤법 문장 듣기 120(`s.<id>`) | **280** | 1,013.96s | 4,056,332B | 5,416,990B |

- 형식: `window.CWQ_KO_AUDIO = window.CWQ_KO_AUDIO || {}; window.CWQ_KO_AUDIO.v10.<pack> = { pack, voice:'ko-kr-storyteller-9', count, gap:0.30, sr:24000, kbps:32, headPad:0.10, tailPad:0.18, duration, map:{key:[start,end]}, b64 }`
- 기존 c1 인덱스(`CWQ_KO_AUDIO.files/words/read` · `ko-sprite-dict.mp3` · `ko-sprite-read.mp3`)는 **그대로 보존** — v10 키가 없을 때만 쓰는 폴백.
- 원본 배치 MP3·클립 WAV·meta·manifest·speech 로그는 저장소 밖 `/workspace/mini-apps/clay-word-quiz-audio/ko-story/` 에 보관.
- 빌드: `tools/build_ko_story_audio.py` (`--plan` · `--pack play|dict|extra` · `--spell-limit N` · `--limit N` · `--pack-only` · `--max-batches N`).

## 2. 키 목록 (앱이 쓰는 이름)

### play 팩
- 공통 재시도: `play.try.again`(다시 찾아볼까?) · `play.try.size`(다시 잘 살펴볼까?) · `play.try.count`+`play.try.count2`(다시 세어 볼까? 하나씩 짚어 봐!) · `play.try.think`(다시 생각해 볼까?) · `play.try.flip`(다시 뒤집어 볼까?)
- 칭찬: `play.praise.great`(참 잘했어요!) · `good`(잘했어요!) · `ding`(딩동댕!) · `pair`(짝! 찾았어요!) · `half`/`more`(하나 더 찾아봐!) · `done`(모두 끝났어요!) · `finish`(한 판 끝났어요!) · `perfect`(완벽해요! 놀이 천재!) · `fun`(신나게 놀았어요!)
- 안내: `play.prompt.count_all`(모두 몇 개일까요?) · `count_how`+`count_how2`(몇 개일까? 하나씩 톡톡 세어 봐!) · `memory`(같은 그림 두 장을 찾아 톡!) · `memory_alt`(똑같은 그림 두 장을 찾아봐!) · `same_twin`(똑같은 그림을 찾아 톡!) · `same_twin_alt`(위와 똑같은 그림을 찾아 톡!) · `same_odd`(다른 그림 하나를 찾아 톡!)
- 색깔: `color.<red|orange|yellow|green|blue|purple|pink|brown>.find`("…색을 찾아 톡!") · `color.<id>.two`("…색 두 개를 찾아 톡!" — hard)
- 숫자: `count.1`~`count.10` — 하나! 둘! 셋! 넷! 다섯! 여섯! 일곱! 여덟! 아홉! 열!
- 크기: `size.big`·`small`·`long`·`short`·`tall`·`low`·`biggest`·`smallest`·`longest`·`shortest`·`tallest`·`lowest` + `size.long_alt`·`short_alt`·`tall_alt`·`low_alt`("…무엇일까?")
- 게임 소개 10: `intro.color|size|memory|count|same|shadow|shape|pattern|story|safety`
- 놀이 5종 지시: `game.shadow.prompt`(이 그림자는 무엇일까요?) · `game.shape.prompt`/`game.pattern.prompt`(빈칸에 들어갈 것은 무엇일까?) · `game.story.prompt`(눌러서 1 → 2 → 3 순서를 맞춰요! → 대본 "눌러서 하나 둘 셋 순서를 맞춰요!") · `game.safety.prompt`(이 행동이 안전할까요?)
- 도형 퍼즐: `shape.<puzzleId>` 30문항 지시문 · 생활 안전: `safety.<id>` 36문항 상황 질문

### dict 팩
- `w.<question.id>` — QUESTIONS 1,000낱말의 정답 낱말(받아쓰기 후보 1~3음절 895 + 나머지 105). 받아쓰기 `🔊 다시 듣기` · `🐢 느리게 0.75x` 가 이 클립을 쓴다.

### extra 팩
- `r.<passageId>.<문장번호>` 113개(지문 문장) · `rq.<passageId>` 40개(확인 질문) · `p.read`·`p.readq`·`p.dict`·`p.spell_img`·`p.spell_ctx`·`p.vocab`·`p.read_done`(안내 7) · `s.<question.id>` 120개(맞춤법 문장 듣기, 비-vowel 780문항 중 난이도×유형 18칸 고루 6~7개)

## 3. 파이프라인 (`tools/build_ko_story_audio.py`)

1. 배치 녹음: `speech --file <txt> --voice ko-kr-storyteller-9 --out <mp3>`. 항목 사이 ` <short pause> <short pause> `(경계 0.8~1.4s).
   항목 안의 문장부호(! ? . , · … →)는 공백으로 바꿔 한 호흡으로 읽게 한다(경계 검출이 흔들리지 않게). `story` 지시문만 대본을 따로 적었다("눌러서 하나 둘 셋 순서를 맞춰요!").
2. ffmpeg 24kHz 모노 PCM → RMS 엔벨로프(thr −45/−40/−50/−35/−30/−55dB) → 조용한 간격을 큰 순으로 늘어놓고 가장 큰 N−1개를 경계로 삼는다. 고른 경계의 최소 간격이 나머지 간격 최대값보다 커야(분리도 quality > 1.0) 인정.
   **검출 수 != 항목 수이거나** 발화 길이 비율(절대: `0.18 + 0.15×음절` 대비 0.45~1.90)을 벗어나면·분리도가 1.0 이하면 → **배치를 절반으로 나눠 다시 녹음**(추측 매핑 금지), 4항목 이하·단일 항목은 통째로 1클립(solo, 3건: shadow/shape/story 지시문).
3. 클립: 앞 **100ms** 헤드 패딩 + 뒤 **180ms** 테일 패딩 · 발화 양 끝 5ms 페이드 · 클립 양 끝 10ms 페이드 · 활성 RMS 0.125(−18.1dBFS) 정규화(피크 상한 0.891 −1dBFS).
4. 팩: 클립 사이 **0.30s** 무음 갭 → MP3 **32kbps · 24kHz · mono** → base64 로 `ko-audio-<pack>.js`.

### `speech` 호출 (전부 `ko-kr-storyteller-9`)
- 호출 로그 65건: `ok` **62** · `error:timeout_too_short` 3(셸 timeout 여유 부족으로 *발송되지 않음* — 같은 배치 재실행으로 성공) · `energy_exhausted` **0** · `rate_limited` **0**.
  (별도 샘플 4회 — 형식 확인·쉼 길이 측정용 — 포함 총 69회, 모두 이 목소리.)
- 최종 팩에 남은 분배: play 14 · dict 22 · extra 25 = 61회(+초기 형식 1회 폐기: 첫 `play-00` 은 항목 안 문장부호(`!`)의 쉼이 `<short pause>` 경계와 견주어 매핑이 어긋난 것을 길이 비율 검사로 잡아내 폐기하고, 경계를 `<short pause> <short pause>` 로 바꾸어 다시 녹음).
- 배치 분할 재녹음 17회(play 3 · dict 5 · extra 9) + 4항목 이하·단일 항목 solo 3회(play 지시문 3) — **검출 수 != 항목 수 · 길이 비율(0.45~1.90) 이탈 · 분리도 <1.0** 이면 절반으로 나눠 다시 녹음.
- 생성 오디오 합계 `ok` 응답 초 합 4,814s(최종 팩에 담긴 2,547s + 분할 재녹음분). 크레딧 정상 종료 — 추가 결제·리셋 티켓 0.

## 4. 음원 품질 지표

| 팩 | 클립 | 길이 min/med/max | 활성 RMS 중앙 | 피크 범위 | 무음 클립 | 패딩 위반 | 겹침 | 갭 |
|-----|-----:|------------------|---------------|-----------|----------|-----------|------|----|
| play | 145 | 0.590 / 2.268 / 5.104s | 0.1241 | 0.402–0.891 | 0 | 0 | 0 | 0.300s 전부 |
| dict | 1,000 | 0.462 / 0.851 / 1.434s | 0.1245 | 0.289–0.891 | 0 | 0 | 0 | 0.300s 전부 |
| extra | 280 | 1.043 / 3.358 / 5.558s | 0.1239 | 0.405–0.891 | 0 | 0 | 0 | 0.300s 전부 |

- `ffprobe` 실길이 = 디코드 길이 = 마지막 `end` (play 382.20s · dict 1151.09s · extra 1013.96s) · 갭 구간 RMS 0.0.
- 클립 앞 60ms·뒤 100ms 무음 유지(패딩) · `len_ok` True · `bad_clips` 0.

## 5. 앱 연동 (`index.html` · `play-games.js` · `toddler-play.js` · `sw.js`)

- **`cwqPlayKoAudio(key, opts)`** (＋`cwqPlayKoList(keys, opts)` · `koV10Ensure(pack)`): `window.CWQ_KO_AUDIO.v10` 스프라이트를 최우선 재생. base64 → **Blob URL** → 런타임에 만든 오디오 요소(`id='ko-story-audio'`, HTML 태그 아님) 하나로 재생. `opts.slow` → 0.75x(`preservesPitch`), `opts.then/then2` → 이어 재생(연속 문장·"몇 개일까?" + "하나씩 톡톡 세어 봐!").
  - 키가 없으면 `false` → 호출부가 기존 c1 스프라이트 / Web Speech 로 폴백.
  - **`sfxOn === false`**(효과음 끄기 `cwq_sfx='0'`)면 소리를 내지 않고 `true`(처리됨) 반환 — 폴백으로도 소리가 새지 않는다. 효과음 끄기 토글은 재생 중 음성·Web Speech 도 정지.
  - 지연 로딩: `ko-audio-play.js`(놀이 시작) · `ko-audio-dict.js`(받아쓰기 화면) · `ko-audio-extra.js`(읽기·맞춤법 화면)을 그때 동적 `<script>`. 첫 로드 HTML 에는 없다(초기 로딩 0).
- **놀이 10종**: 문제를 그릴 때 지시문 키를 `koPrompt(key)` 로 세팅·재생, 오답 → 부드러운 재시도 음성, 정답 → 칭찬, 한 판 끝 → "모두 끝났어요!". `count` 는 그림을 톡 누를 때마다 `count.1`~`count.10`("하나!"~"열!"). ``#pg-play`` 상단에 **`#pg-btn-listen` (`🔊 다시 듣기`, `ko-speaker-btn`, 44px)** 추가 — 누르면 현재 지시문을 다시 재생(정답 누설 없는 `aria-label="안내 다시 듣기"`).
- **받아쓰기**: `koDictHasAudio(q)` — v10 `w.<id>` 우선(팩 로드 전에도 1~3음절 후보 895 전원 소리 버튼). 8문항 모두 소리 있음(기존 6+2 → 8/8). `koPlayWord` → `cwqPlayKoAudio('w.'+id, {slow})` → 실패 시 c1.
- **읽기**: 지문 듣기 `koPlayRead` → `cwqPlayKoList(['r.<pid>.0', 'r.<pid>.1', …])`(문장 순서대로 이어 재생, 0.75x 지원) → c1 폴백. 여는 순간 안내 `p.read`, "읽었어요!" → 확인 질문 `rq.<pid>` 자동 재생.
- **맞춤법 퀴즈**: `#btn-listen`(문장 듣기)은 `s.<id>` 클립이 있으면 `speechSynthesis` 없이도 보이고 `cwqPlayKoAudio('s.'+id)` 재생, 없으면 기존대로 `HAS_TTS && cat!=='vowel'` → Web Speech.
- **sw.js**: `CACHE = 'mallang-word-quiz-v10'`, ASSETS 에 `ko-audio-play.js` · `ko-audio-dict.js` · `ko-audio-extra.js` 등록. (기존 `<audio>` 태그 2개·`ko-sprite-*.mp3` 그대로.)

## 6. 검증

- **신규 `tools/test_ko_audio.py` — 93/93**: 팩 구조/메타 · base64 MP3 디코드·ffprobe 실길이 ≥ 마지막 end · 겹침 0 · 갭 0.30s · 무음 0 · 패딩 · 정규화 · 커버리지(count 1~10 · color 8×2 · size · 공통 24 · 소개 10 · shape 30 · safety 36 · dict 1,000 · 읽기 113/40/7 · 맞춤법 120 분포) · 지연 로딩 정적 검사 · mock-DOM 런타임(놀이 10종 재생 스팬·칭찬·재시도·count 탭 숫자·`#pg-btn-listen` · 받아쓰기 w.<id> 1.0x/0.75x · 맞춤법 s.<id> · 읽기 시퀀스 · sfxOn=false 무음 · 기존 localStorage 52키 무손실).
- **신규 `tools/verify_ko_audio.py` (Playwright) — 로컬 57/57 + `--live` 7/7 = 64/64** (360×640 · 390×720 · 412×780): 첫 로드 v10 없음(지연) · count 지시→탭마다 `count.1`/`count.2` blob 재생 · `#pg-btn-listen` ≥44px 다시 듣기 · color·safety 지시 blob 재생 · 받아쓰기 `w.<id>` 1.0x/0.75x · 읽기 `r.<pid>.0` · 가로 스크롤 0px · 콘솔 오류 0. 스크린샷 `/workspace/downloads/ko-audio-shots/`: `360/390/412-01-count .. 05-read.png` · `live-01-count.png` · `live-02-dict.png`.
  라이브 스모크(`--live`, 2026-12-28): ko-audio-play/dict.js 200 OK · sw.js `mallang-word-quiz-v10` · 서비스워커 v10 캐시(ko-audio 3개 포함) · count 지시·`count.1`·받아쓰기 `w.<id>` 실제 blob 재생 · 콘솔 오류 0.
- **기존 스위트 전부 통과**: `test_age4` 81/81 · `test_multiprofile` 68/68 · `test_play_games` 66/66 · `test_simple_ux` 32/32 · `test_entry_path` 72/72 · `test_en_pic300` 35/35 · `test_en_audio_pic` 24/24 · `test_optimization` 47/47 · `test_phase_a` 123/123 · `b0` 111/111 · `b1` 130/130 · `b2` 203/203 · `b3` 245/245 · `b4` 82/82 · `c1` 102/102 · `d` 73/73 · `v40` 215/215.
  최소 조정: sw v9→v10 기대값(8개 파일) · 받아쓰기 8문항 hasAudio 8/8(`test_entry_path` D2 · `test_phase_c1` D5/D11/D12) · 파일 수 82→85 · 업로드 60→63 · 번들 상한 14→30 MiB.
- **Playwright 기존 검증**: `verify_age4` 165/165 · `verify_play_games` 144/144.
- **GitHub Pages 배포**: 커밋 `e0d139d` → `origin main` 푸시 → Pages `built` (`e0d139d`, 2026-12-28T06:32:21Z) 확인 → 라이브 `https://mixqz.github.io/claw-word-quiz/` 에서 v10 스모크 64/64 통과.
