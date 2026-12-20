# v4.0 (1,000낱말) 상태 — 2026-12-20 완료

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
빌드 도구 `mini-apps/clay-word-quiz-tools/` (`words_v40.py`, `additions_v40_{a,b,c}.py`, `gen_images_v40.py`, `finish_v40_images.py`, `test_v40.py`)

## 지금 배포된 것

- **1,000낱말** — v1.1 100 + v2.0 200 + v3.0 300은 **한 글자도 바꾸지 않고** 그대로(id·필드 동일 → 저장된 `cwq_card_*` 유지), v4.0 신규 400낱말 추가
- 레벨 **easy 334 / medium 333 / hard 333** (신규 easy 134 / medium 133 / hard 133)
- 유형 **vowel 220 · batchim 200 · morph 170 · tense 110 · sai 90 · loan 100 · pair 110** (신규 90/75/65/45/35/40/50)
- 카드 **image 451 / context 549** — 신규 클레이 그림 **115장 전부 생성·검수 완료** (pending 0)
  - 신규 115장 = vowel 36 · batchim 18 · morph 3 · tense 15 · sai 16 · loan 27 · pair 0
  - 검수 시트 `sheet_v40_1..5.png` (24타일씩), 재생성 2장(mat, color_paper) 비교 `sheet_v40_regen.png`, 이전본 `*_v1.png`
- 도감 **더 보기 배치**: 첫 화면 120타일(DEX_PAGE=120)만 그리고 '더 보기 (N개 더)'로 120개씩 추가.
  검색·유형/레벨/학습상태 필터는 **항상 전체 1,000개**를 대상으로 하고, 필터·검색어가 바뀌면 첫 120개부터 다시 그린다.
- 번들: index.html 434,733B + imgdata-1..16.js 2,416,611B = **2,851,344B (2.72MB)**, 폴더 25파일(+이 문서)
  - imgdata는 360×360 WebP **q50**(method 6), 30장씩 16파일 (base64 2,335.2KB, raw 1,750.9KB)
  - 이전 v3.0: 2,046,407B (1.95MB), 360낱말 → 600낱말일 때와 같은 화질·해상도 유지
- v4.0 그림은 2026-12-20 낮에 12장씩 병렬 배치 10회로 생성(`energy_exhausted` 없음). 1024px PNG 원본은 `mini-apps/clay-word-quiz-images/`에 보관.
- 배포 후 `seen` 마커 `poNP69PKlRJuhTSnkCRfcUjYC2QoaZknXrUittZrYFW8`, `mini-app pull` SHA-256 일치 확인
  (`4f5f1e3dcd530093e137da085bef20fe249f4321b89c24f8d192a55ac9d5ad9f`).
- 배포 전후 저장값 12개(`cwq_stats`, `cwq_best_*` 3, `cwq_history_*` 8) 해시 동일 — 학습 기록 보존 확인.

## 검증

`python3 test_v40.py` — **187 / 187 통과** (전부 실행됨).
데이터(1,000개·정확 쿼터·중복 0·v3.0 600개 불변)·이미지(451장 360×360 WebP, 누락/미사용 키 0)·
esprima 문법(index 인라인 + imgdata 16개)·mock-DOM 동작(초기 로드 무쓰기, 레벨/유형 한 판, 설명 피드백,
라이트너 상자 0→1→3→7→14→30일 및 예전 `cwq_wrong_*` 이관, **1,000타일 도감 + 검색 + 필터 + 120개씩 더 보기**,
부모 요약 TOP 2, 모음 문제 TTS 숨김, 연속 학습·기록 20개 상한)을 포함한다.
