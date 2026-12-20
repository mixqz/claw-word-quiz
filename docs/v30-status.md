# v3.0 (600낱말) 상태 — 2026-12-20 완료

mini-app `a0d3faf4-f2a5-449b-a14d-29e40917dc52` 「말랑 낱말 퀴즈」 · 폴더 `mini-apps/clay-word-quiz/`
빌드 도구 `mini-apps/clay-word-quiz-tools/` (`words_v30.py`, `additions_v30_{a,b,c}.py`, `gen_images_v30.py`, `finish_v30_images.py`, `test_v30.py`)

## 지금 배포된 것

- 600낱말, 기존 v1.1 100 + v2.0 200은 **한 글자도 바꾸지 않고** 그대로 (id·필드 동일 → 저장된 `cwq_card_*` 유지)
- 레벨 easy 200 / medium 200 / hard 200
- 유형 vowel 130 · batchim 125 · morph 105 · tense 65 · sai 55 · loan 60 · pair 60
- 카드 **image 336 / context 264** — 계획대로 완료. 신규 클레이 그림 150장(v3.0) 전부 생성·검수 완료
- 도감에 **검색창** 추가: 정답·오답·규칙·팁 네 곳에서 찾고, 유형·레벨·학습상태 필터와 함께 동작. 검색어는 저장하지 않는다.
- 번들 index.html 307,107B + imgdata-1..12.js 1,739,300B = **2,046,407B (1.95MB)**, 폴더 20파일
- imgdata 는 360×360 WebP **q50**(method 6)으로 다시 인코딩해 2.0MB 예산을 맞췄다 (q72면 base64 2,173KB > 2,000KB). 360px 원본 크기에서 육안 차이는 거의 없다(비교 시트 `q_compare.png`).
- `pending-images-v30.json` 은 114장 완료 후 삭제됨.
- 신규 114장 검수: `sheet_new_1..5.png` (24타일씩), 경계 사례 확대 `sheet_zoom1.png`, 기존 36장 `contact_v30_1.png`.

## v3.0 그림 생성 이력

- 2026-12-20 04:00 KST 크레딧 리필 후 남은 114장 생성(12장씩 병렬 배치 10회). `energy_exhausted` 없이 완료.
- 2026-12-20 배포 후 `seen` 마커 `poNP69PKlRJuhTSnkCRfcUt7rJD9tuUe_lrOOzwVMpQU`, `mini-app pull` SHA-256 일치 확인.
- 배포 전후 저장값 12개(`cwq_best_*` 3, `cwq_history_*` 7, `cwq_stats`) 해시 동일 — 학습 기록 보존 확인.

## 검증

`python3 test_v30.py` — **169 / 169 통과** (전부 실행됨).
데이터·이미지(360×360 WebP 336장)·esprima 문법·mock-DOM 동작(초기 로드 무쓰기, 레벨/유형 한 판, 설명 피드백,
라이트너 상자 0→1→3→7→14→30일 및 예전 `cwq_wrong_*` 이관, 600타일 도감 + 검색 + 필터, 부모 요약 TOP2,
모음 문제 TTS 숨김, 연속 학습·기록 20개 상한)을 포함한다.
