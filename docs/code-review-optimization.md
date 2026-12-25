# 말랑 낱말 퀴즈 — 코드리뷰 & 리소스 최적화 (2026-12-25)

기준: GitHub `mixqz/claw-word-quiz` `main` **`1781e06`** (`fix: neutralize remaining aria-label answer leaks in math diagrams`, 2026-12-22 17:23 KST).
로컬 `mini-apps/clay-word-quiz/` 는 `30d3bf3`(Phase D)에 머물러 있었고, 그 사이 `main` 에는 7개 커밋이 더 있었다.
그 7개 커밋(아래 표)은 이번 작업에서 **하나도 되돌리지 않았고**, 그 위에 최적화·수정만 얹었다.

| 커밋 | 요약 |
|---|---|
| da55f08 | 모바일 UX: 오늘 카드 위치, 국어 활동 카드 아이콘, 영어 헤더 정리, revealFeedback |
| 4a163c5 | 국어 활동 카드 바로 시작 버튼, 다크모드 안전 색 |
| 5b96c9f | 맞춤법 퀴즈 난이도 선택 화면(`#ko-levels`) |
| 8d93b52 | 테마 토큰 통일, 터치 44px, hideNext/setNext/showAnswerFeedback 공통화 |
| cf6b041 | 10가지 UX/학습 개선 — 받아쓰기 SRS·PWA·영어 베스트·틀린 문제 다시풀기·콤보·접근성·주간 공유·**글꼴 번들** |
| a20a87a | 수학 조작물 그림에 정답이 보이던 문제 수정 |
| 1781e06 | 수학 그림 aria-label 에 남은 정답 노출 제거 |

---

## 1. 번들·리소스 지표 (전 → 후)

업로드 대상(미니앱 폴더에서 `docs/` 제외) 기준.

| 구분 | 이전 (main `1781e06`) | 이후 | 변화 |
|---|---:|---:|---:|
| **전체 업로드** | **50파일 · 15,123,924 B · 14.423 MiB** | **48파일 · 10,341,887 B · 9.863 MiB** | **-4,782,037 B (-4.561 MiB, -31.6%)** |
| 11 MiB 한도 여유 | **-3.423 MiB (초과!)** | **+1.137 MiB** | +4.56 MiB |
| 글꼴 `fonts/*.woff2` | 4,133,740 B (3.942 MiB) | 0 (번들 안 함) | -4,133,740 B |
| 오디오 `*.mp3` (10개) | 6,474,702 B (6.175 MiB) | 5,825,910 B (5.556 MiB) | -648,792 B (-10.0%) |
| 　↳ 영어 스프라이트 8개 | 4,740,225 B (4.521 MiB) | 4,091,433 B (3.902 MiB) | -648,792 B (-13.7%) |
| 　↳ 국어 스프라이트 2개 | 1,734,477 B | 1,734,477 B | 그대로 |
| 이미지 `imgdata-*.js` / `en-imgdata-*.js` | 2,831,532 B (2.700 MiB) | 2,831,532 B | 그대로 (이미 360px WebP q52–55, 중복·미사용 0) |
| 기타 JS (`math-*`, `ko-*`, `en-audio-*`) | 877,270 B | 877,149 B | -121 B |
| `index.html` | 794,642 B | 795,258 B | +616 B (글꼴 주석) |
| PWA(manifest·sw·icons) | 12,038 B | 12,038 B | 그대로 |
| 폴더 전체 파일 수(docs 포함) | 68 | 66 | < 80 한도 |

- 이전 배포본(Phase D, 44파일 10.433 MiB)과 비교해도 **-0.570 MiB** — 게다가 그 사이 Maxi 가 추가한 PWA·영어 확장 기능(600단어·문장 91개·하트워드)을 모두 담고 있다.
- 시작 성능(Playwright headless Chromium 360×640, 3회 중앙값): DOMContentLoaded **131.5 → 67.2 ms**, load **146.3 → 68.4 ms** (약 2.1× 빠름). DOM 노드 4,430 동일, JS 힙 5.83 → 5.85 MB(글꼴은 JS 힙을 차지하지 않음).
- `recordAnswer` 1회당 카드 조회(1,000카드 기준, QuickJS): 이전 전체 스캔 ~1.9 ms → 이후 O(1) ~0.0 ms.

---

## 2. 코드리뷰 결과

### Critical / High — 바로 고친 것

1. **[HIGH] 11 MiB 한도 초과 — 지금 push 된 `main` 그대로는 배포 불가**
   - `cf6b041` 이 `fonts/Jua-subset.woff2`(2,076,052 B)와 `fonts/PretendardVariable.woff2`(2,057,688 B)를 추가해 런타임 번들이 14.42 MiB가 됐다. 플랫폼 한도는 11 MiB.
   - Pickle 미니앱은 `"Jua"`·`"Pretendard"` 이름만 쓰면 두 글꼴을 앱이 직접 제공한다(미니앱 글꼴 규칙). 그래서 `@font-face` 와 글꼴 파일을 내려도 Pickle 안에서의 화면은 **그대로**다. `--font-display`/`--font-body` 스택은 유지했고(일반 브라우저에서는 시스템 글꼴로 자연스럽게 대체), 테스트 `test_v40` T2.8 도 그대로 통과한다.
   - **-4,133,740 B (3.942 MiB)**, 업로드 파일 50→48.

2. **[HIGH] 서비스 워커가 바뀐 정적 자산을 영원히 옛 캐시로 돌려주는 문제 + 글꼴 404**
   - `sw.js` 는 정적 자산을 **캐시 우선**으로 돌려주는데 `CACHE = 'mallang-word-quiz-v1'` 그대로였다. 이번에 JS·MP3가 바뀌므로 캐시 이름을 올리지 않으면 업데이트 후에도 옛 MP3·옛 타임스탬프를 계속 쓰게 된다 → `mallang-word-quiz-v2` 로 올림.
   - `ASSETS` 에 글꼴 파일이 있어 글꼴 제거 후 `cache.addAll()` 이 404 로 실패(설치 실패)할 상황이었음 → 목록에서 제거. 이제 `ASSETS` 는 실제 배포 파일(36개 + imgdata16)과 정확히 일치(`test_optimization.py` C2/C3 가 검증).

3. **[HIGH] 오디오 스프라이트 클립 사이 무음 0.40s × 약 1,000곳 낭비**
   - 영어 8개 스프라이트는 클립마다 정확히 0.40s 간격이 들어가 전체 영어 오디오의 35% 가량(≈386초)이 빈틈이었다(E0 25곳, E1 88, E2 156, E3 137, E4 140, E5 127, E6 161, HW 219).
   - **해법**: 말소리 구간은 **한 샘플도 자르지 않고**, 기존 클립 `[start,end]` 를 샘플 단위로 그대로 옮겨 빈틈만 0.25s 로 줄여 다시 인코딩(`tools/optimize_audio_sprites.py`, ffmpeg만 사용 · TTS 크레딧 0). 모든 `start/end`·`duration` 을 정수 ms 로 재계산해 `en-audio-*.js`, `tools/en_sprite_*_index.json`, `tools/en_sprite_*_index_pre_b4.json`, `b4_old_manifest.json` 을 같은 타임라인으로 갱신.
   - **비트레이트는 단계별로 유지**: E1 은 원래 48kbps 그대로. (48→32kbps 로 줄여보니 `/s/` 가 강한 'sip' 클립 파형 상관이 0.82, 4kHz 이상 에너지가 0.245→0.147 로 떨어져 파닉스 1단계 음질을 깎을 수 있어 그대로 두었다. 나머지 7개는 원래 32kbps 유지 → 재인코딩 손실은 미미: 클립별 원본 대비 파형 상관 최소 0.956–0.979, SNR 10.7–13.9 dB.)
   - **-648,792 B (-10.0% 총, 영어 스프라이트 -13.7%)**. 결과: E0 88,833 · E1 535,631 · E2 590,802 · E3 527,899 · E4 527,064 · E5 500,628 · E6 581,921 · HW 738,655 B.
   - 재생 타이머 여유: `enPlaySpan` 은 `(end-start)*1000+70ms` 에 pause. 간격 250ms → 180ms 여유. `enPlayJump` 대기 320ms 도 그대로 안전.

4. **[HIGH] `main` 의 마지막 커밋들이 기존 테스트를 깨뜨린 채 남아 있었음**
   - `a20a87a`·`1781e06` 이 `math-engine.js` 를 바꿨는데 `test_phase_b2/b3/b4` 의 `PROTECTED_SHA['math-engine.js']`(97fd6a…)가 옛 값 → 3개 스위트 실패.
   - `cf6b041` 의 주간 요약 공유가 `navigator.share/clipboard` 를 (가드된 선택 기능으로) 도입해 `test_phase_d` A4(클립보드 의존 금지) 실패; PWA 파일 4개 추가로 A8(업로드 44파일) 실패.
   - → 테스트를 현재 코드에 맞게 갱신(A4 는 네트워크 API·geolocation 금지 + 공유 fallback 가드 확인, A8 은 48파일). 이전부터 옛 값이던 레이아웃 상수(아래)도 새 타임라인으로 갱신.

5. **[검증됨] 백업 JSON 가져오기 XSS**
   - `dValidateBackup` 은 키 화이트리스트(`^(cwq_|cwen_|cwma_)[A-Za-z0-9:_.\-]+$`, ≤120자)와 값 문자열(≤200KB)만 허용하고, 저장된 값은 모두 `esc()` 를 거쳐 렌더된다(아이 이름 `dCleanName` 10자 절단, 이모지 화이트리스트, `byCat/byLevel` 키 화이트리스트, history 의 `stage` 는 `esc(enHistChip)`).
   - Playwright 로 악성 문자열(`<img onerror>`, `<svg onload>`)을 history.stage · ko_vocab.byRel 키 · cwen_stats.bySkill 키 · cwen_best 키 · cwq_children 이름/이모지 · cwq_read_stats.byLevel 키에 주입하고 모든 탭·보호자 화면을 렌더 → 실행 0건·주입 0건 확인(3 뷰포트).

### Medium — 고친 것

6. **`recordAnswer` / `markKnown` 이 매 문제마다 전체 카드 키를 JSON.parse** — `readCards()` 로 수백~1,000개 키를 두 번 훑었다. `readCardOne(id)` O(1) 조회(기존 우선순위 규칙 동일: `cwq_card_<id>` → 없으면 `cwq_wrong_<id>` 레거시를 박스 0으로)로 교체. (index.html 4520–4610)
7. **`sSet()` 이 저장소 예외(용량 초과 등)를 그대로 던짐** — try/catch 로 `false` 반환. 실패 시 키 캐시를 그대로 둠.
8. **수학 그림에 남은 정답 노출 점검** — `1781e06` 의 aria-label 수정은 모두 반영됨. 추가로 확인한 것:
   - `svgOpen` 의 aria-label 중 동적 수치를 담은 것은 모두 문제에 이미 주어진 값(세로셈 a·b, 수직선 max, 점 배열 rows·cols, 수 분해 a·b·c)이고 답은 없다.
   - **남은 논의거리(보류)**: 문장제 테이프 모델(`svgTape`, `m_word2step` tpl 1·2·3·6)이 `parts[].w` 에 정답을 넣어 **막대 길이 비율로 답의 크기가 보인다**(예: 남은 사과 ? 막대 = ans 비율). 그림 자체는 교육용 비례 모델이라, 고칠지(균등 폭으로 바꿀지)는 Maxi 결정이 필요해 손대지 않았다.

### Low / Refactor — 기록만 하고 보류

- `enRecordAnswer`, `startEnRound` 은 호출처가 없지만 `// Phase B-0 이름 호환` 주석이 달린 호환용 별칭(각 1줄) → 유지.
- 죽은 CSS 규칙 ~1.1KB (`.wrong-body/.wrong-card/.wrong-foot/.wrong-pic/.wrong-words`, `.mastered-chip(s)`, `.hard-chip`, `.medium-chip`, `.en-res-msg`, `.subject-meta`) → 절감 대비 위험/노이즈가 커서 유지.
- `enWordInfo/enWordStage/enFindPhoneme` 등은 단계별 낱말을 선형 탐색(≤600개). 호출 빈도가 낮아 보류.
- `updateReviewBadge()` 는 정답 처리·탭 전환마다 Ko/Ma/En/KoDict/KoVocab 5개 SRS를 전부 센다. 카드가 수천 개가 되면 체감될 수 있어 후속 최적화 후보.
- `dShareWeekly()` 는 `navigator.share` 가 비동기로 거부되면 복사 상자로 fallback 하지 않는다. (동의 취소는 정상 흐름)
- `test_phase_b2` N1.4 는 무작위 출제에 따라 간헐적으로 실패(관찰 1회, 재실행 2/2 통과)하는 기존 플레이크. 이번 변경과 무관.
- 이미지·국어 오디오: 중복/미사용 이미지 0(451/451 사용), 모두 360×360 WebP q52–55, 국어 스프라이트 간격은 0.10–0.24s 로 이미 조밀 → 손대지 않음.

---

## 3. 테스트·검증 (전부 통과)

- 기존 9종 + 신규 1종 = **전체 PASS (약 1,325개 검사)**:
  - `test_v40` 213 · `test_phase_a` 120 · `test_phase_b0` 111 · `test_phase_b1` 130 · `test_phase_b2` 203 · `test_phase_b3` 245 · `test_phase_b4` 82 · `test_phase_c1` 101 · `test_phase_d` 73 · **`test_optimization` 47 (신규)**
  - (`test_v40` 은 무작위 출제로 검사 수가 209–213 사이에서 변동)
  - 갱신한 레이아웃 상수: E1 duration 102.632→**89.181** (b2 A9, b3 A11), 클립 간격 하한 0.35→**0.20s** (b1/b2/b3/b4), `PROTECTED_SHA` 의 바뀐 mp3·en-audio·math-engine 해시, `b4_old_manifest.json` (시각만 새 타임라인으로).
- **Playwright headless Chromium 3 뷰포트(360×640·390×720·412×780) 186 / 186 PASS** (`tools/verify_playwright.py`):
  - 전 화면 가로 넘침 0px (허브·국어 홈/맞춤법/받아쓰기/읽기/어휘·수학·영어 홈/E1 단어/E2 문장/피드백·도감·기록/보호자 대시보드).
  - 콘솔/페이지 오류 0, 첫 로드 `localStorage` 쓰기 0.
  - 영어 스프라이트 실제 재생: `en-audio` src `en-sprite-e1.mp3`, `currentTime > 0.05` · `CWQ_TEST.enLastPlay().ok === true`; 국어 읽기 스프라이트도 `ko-sprite-read.mp3` 구간 재생 확인.
  - 도감 1,000타일 · 이미지 451장 모두 `complete && naturalWidth > 0` (깨진 그림 0, 첫 페이지 120 → 더 보기).
  - 보호자 확인 `7×8=56` → 주간 리포트 → 백업 내려받기(`mallang-backup-YYYY-MM-DD.json`) · JSON 복사 상자 · 불러오기(병합으로 새 키 반영).
  - 악성 저장값 6종 주입 후 전체 탭 렌더 → 스크립트 실행 0.
- `measure_d.py` 레이아웃 측정 3 뷰포트: ox=0, 터치 대상 <44px 0.
- 배포 전후 `mini-app state get` 52키 **바이트 동일**(아래 배포 기록).

---

## 4. 변경 파일

- `index.html` — @font-face 제거(이름 스택 유지), `sSet` 예외 보호, `readCardOne` O(1) 조회, 주석.
- `sw.js` — CACHE v2, ASSETS 에서 fonts 제거.
- `fonts/` — 삭제(4.13MB).
- `en-sprite-{e0..e6,hw}.mp3` · `en-audio-{e0..e6,hw}.js` — 간격 0.25s 재배치(비트레이트 유지).
- `tools/en_sprite_*_index.json` · `en_sprite_*_index_pre_b4.json` · `b4_old_manifest.json` — 새 타임라인.
- `tools/optimize_audio_sprites.py`(신규) — 결정론적 스프라이트 최적화·검증 스크립트(`--check`/`--stage`).
- `tools/test_optimization.py`(신규) — 번들·글꼴·SW·오디오·코드 회귀 검사 47개.
- `tools/verify_playwright.py`(신규) — 3 뷰포트 Playwright 종합 검증 186개.
- 테스트 9종 — 해시·길이·간격 상수·A4/A8 갱신.

## 5. Maxi 확인이 필요한 후속 항목

1. 문장제 테이프 모델(`svgTape` w 비율)의 정답 비례 노출 — 교육 설계상 의도인지, 균등 폭으로 바꿀지.
2. (선택) `updateReviewBadge` / `en*` 선형 탐색의 대규모 카드 대비 캐시 — 현재 사용량에선 체감 낮음.
3. (선택) 죽은 CSS ~1.1KB 정리.
