# v14 안정성·학습 품질 재검수 (Little Maxi)

기준: v13 완료 커밋 `48f48d7` (2026-12-29 KST). 기존 콘텐츠·화면·저장 키·프로필은 유지하고 실제 재현된 결함을 우선 개선했다.

## 수정 사항
- PWA: 동일 버전 HTML과 에셋을 함께 제공하고 활성 퀴즈가 끝나기 전에 업데이트가 제어권을 가져가지 않도록 했다. 새 버전은 모든 기존 앱 탭을 닫고 다시 열면 적용된다.
- 캐시 삭제 범위를 말랑 낱말 퀴즈 버전으로 제한한다. 다른 GitHub Pages 프로젝트의 캐시는 삭제하지 않는다. 알려진 앱 에셋/문서만 처리하고 성공한 HTML 응답만 저장한다. 오프라인에서 index.html 누락 시 루트 캐시를 조회한다. 캐시가 없으면 명시적 오프라인 오류를 제공한다.
- 오프라인 MP3 탐색을 정확한 HTTP 206 바이트 범위 응답으로 지원한다. 부분 응답만 캐시에 넣지 않는다.
- 수학 비교 문항: v13의 600회 고정 시드 재현에서 < 475회, = 125회, > 0회. 음수가 아닌 조건에서 가능한 모든 관계를 고르게 생성한다. 결과가 0인 경우에는 불가능한 > 관계를 생성하지 않는다.
- 저장 검증: 개인 브라우저에서 꺼낸 52키 스냅샷 의존성을 제거하고 공개 데이터와 가상의 학습 기록으로 구성한 합성 fixture 사용. 기존 `state_*.json` 무시 규칙 유지. 'path' 같은 영어 단어 카드 키를 새 경로 설정 키로 잘못 판정하던 테스트와 MP3 컨테이너 패딩을 실제 PCM 길이로 혼동하던 검증을 교정했다(PCM 길이 허용오차 30ms는 그대로).
- 기존 v13 안정화 테스트 목록, Node 단위 테스트와 실제 HTTP 서버 + Chromium PWA 검증 도구를 공개 저장소의 새 복제본에서도 재현할 수 있다.

## 재현 방법
Python 3.10+ / Node.js 20+ / ffmpeg·ffprobe 필요.
```sh
python3 -m pip install esprima quickjs pillow numpy
python3 tools/run_review_checks.py
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tools/run_review_checks.py --browser
# 기존 브라우저 바이너리 사용 시
python3 tools/run_review_checks.py --browser --chromium /path/to/chromium
```

현재 v14 검증은 과목별 12개 Python 스위트, Node 회귀 검사, 360×640·390×720·412×780 실제 로컬 Chromium 검사 및 오프라인 PWA 설치·실행·음원 범위·업데이트 대기 및 활성화 검사를 포함한다. 모든 브라우저 검증은 실제 배포 사이트가 아니라 격리된 로컬 테스트 페이지에서 실행했다. 기존 구버전 Phase B2/B3/B4/C1/D의 역사적 스냅샷은 개인 데이터가 포함될 수 있어 복원하거나 공개하지 않았다. iOS Safari/Android 실기기 검증 및 라이브 v14 배포 검증은 별도다.
