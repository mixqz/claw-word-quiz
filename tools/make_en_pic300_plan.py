# -*- coding: utf-8 -*-
"""docs/en-pic300-plan.md — 영어 그림 낱말 퀴즈 300단어 전체 매핑 근거 문서 생성.

실행: python3 tools/make_en_pic300_plan.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import en_pic300_content as C

import quickjs

ctx = quickjs.Context()
ctx.eval('var window = globalThis;')
ctx.eval(open(os.path.join(APP, 'en-pic-data.js'), encoding='utf-8').read())
PIC = json.loads(ctx.eval('JSON.stringify(window.CWQ_EN_PIC)'))
ITEMS = PIC['items']
BY_TIER = {t: [it for it in ITEMS if it['tier'] == t] for t in ('easy', 'mid', 'hard')}
SRC_NAME = {'en': '기존 영어 81장', 'ko': '국어 그림 451 재사용', 'kx': '국어 아카이브 여분 재사용', 'new': '신규 생성'}
TIER_KO = {'easy': '쉬움 (E1~E2 · 만 5~6세 추천)', 'mid': '보통 (E3~E4 · 만 7세·초1 추천)', 'hard': '어려움 (E5~E6 · 초2~3 추천)'}


def cnt(tier, src):
    return sum(1 for it in BY_TIER[tier] if it['src'] == src)


def tot(src):
    return sum(1 for it in ITEMS if it['src'] == src)


lines = []
w = lines.append
w('# 영어 그림 낱말 퀴즈 300단어 — 매핑 설계·근거 문서')
w('')
w('> 작성 2026-12-27 · 대상: 말랑 낱말 퀴즈 (`repos/clay-word-quiz/`, GitHub `mixqz/claw-word-quiz` `main` → GitHub Pages)')
w('> 원본 데이터: `tools/en_pic300_content.py` · 빌드: `tools/build_en_pic_data.py` → `en-pic-data.js`, `en-imgdata-pic-1..4.js`')
w('')
w('## 1. 목표 vs 실제')
w('')
w('| 난이도 | 목표 | 활성 단어 | 기존 영어 81장 | 국어 그림 451 재사용 | 국어 아카이브 여분(kx) | 신규 생성 | 미생성 대기 |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
for t, label in (('easy', '쉬움 easy'), ('mid', '보통 mid'), ('hard', '어려움 hard')):
    w('| %s | 100 | %d | %d | %d | %d | %d | 0 |' % (label, len(BY_TIER[t]), cnt(t, 'en'), cnt(t, 'ko'), cnt(t, 'kx'), cnt(t, 'new')))
w('| **합계** | **300** | **%d** | **%d** | **%d** | **%d** | **%d** | **0** |' % (len(ITEMS), tot('en'), tot('ko'), tot('kx'), tot('new')))
w('')
w('- **활성 300단어 · pending 0** (`en-pic-data.js` `"pending": []`) — 목표 300단어를 모두 이미지와 함께 확보했다.')
w('- 이미지 재사용 우선: 기존 영어 그림 **81장 전부**(1회씩) + 기존 국어 그림 451장 중 **1:1 매핑 139장**(139단어) + 국어 원본 아카이브의 여분 클레이 그림 7장(7단어) + 신규 생성 **73장**(73단어) = 300.')
w('- 신규 생성은 구독 한도 안에서 완료됐고 `energy_exhausted`·유료 결제·리셋 티켓은 없었다. `pic_clip`만 결과가 부적절해 1회 재생성(총 74회 호출, 73장 활성).')
w('- 같은 난이도 안에서 그림·한글 뜻·혼동쌍이 겹치지 않는다. 같은 그림이 두 단어에 쓰인 경우도 없다(교차 난이도 포함 0건).')
w('')
w('## 2. 선정 원칙')
w('')
w('1. **눈으로 딱 보고 알 수 있는 것만** — 동물·음식·사물·자연·장소·사람·몸·옷·탈것·동작·색깔·도구를 골랐고, 추상어(예: fun, job, luck, idea)는 넣지 않았다.')
n_en = sum(1 for it in ITEMS if it.get('st')); w('2. **기존 영어 EN.words(600단어) 최우선** — 그림으로 표현 가능한 기존 영어 단어를 먼저 포함했다. 300단어 중 **%d단어(%d%%)**가 기존 영어 단어다.' % (n_en, round(n_en / 3)))
w('   - 기존 영어 81장 그림(en_*)이 붙어 있던 81단어는 전부 재사용.')
w('   - 그림이 없던 기존 영어 단어 %d개는 국어 그림 재사용(일부) 또는 신규 생성으로 그림을 채웠다.' % (n_en - 81))
w('3. **난이도 = 파닉스 단계 밴드** — `easy` E1~E2 · `mid` E3~E4 · `hard` E5~E6. 각 100단어로 균등 배분.')
w('4. **국어 그림 재사용은 뜻이 1:1로 명확한 것만** — 451장 중 영단어와 정확히 같은 것만 매핑하고(139장), 맞춤법 비교용 특수 연출/추상어(예: 괜찮아, 됐다, 며칠, 금세, 없다, 깊다, 넓다, 짧다, 싹둑, 잔뜩, 시끌벅적)는 제외했다. 후보 80여 장은 눈으로 1장씩 확인했다.')
w('5. **4지선다가 혼동 없이** — 같은 난이도 안에서 첫 글자가 겹치지 않는 3개 오답을 우선 고르고, 동의어·거의 같은 그림 쌍(`near`, %d쌍)은 오답으로도 금지했다.' % len(C.NEAR_PAIRS))
w('6. **소리**: 기존 영어 E1~E6 단어는 스프라이트 클립이 있어 문제를 열면 자동 재생 + `다시 듣기`/`느리게 0.75x`가 동작한다. 국어 그림에서 온 보충 단어는 기존 클립이 없고, 버튼을 누르면 기기에 영어 Web Speech 목소리가 있을 때만 읽어 준다.')
w('')
w('## 3. 재사용 매핑 근거')
w('')
w('### 3.1 기존 영어 클레이 그림 81장 — 전부 1회씩 사용')
en_items = [it for it in ITEMS if it['src'] == 'en']
w('| # | 그림 키 | 단어 | 뜻 | 난이도 |')
w('|---:|---|---|---|---|')
for i, it in enumerate(en_items, 1):
    w('| %d | `%s` | %s | %s | %s |' % (i, it['img'], it['w'], it['ko'], it['tier']))
w('')
w('### 3.2 기존 국어 클레이 그림 451장 재사용 (139장 = 139단어)')
w('| 그림 키 | 영단어 | 뜻 | 난이도 | 기존 영어 단어였나 |')
w('|---|---|---|---|---|')
for it in ITEMS:
    if it['src'] == 'ko':
        w('| `%s` | %s | %s | %s | %s |' % (it['img'], it['w'], it['ko'], it['tier'], '예(뜻·그림 그대로)' if it.get('st') else '보충'))
w('')
w('### 3.3 국어 아카이브 여분 클레이 그림 (kx_*) — 7장')
w('| 그림 키 | 원본 파일 | 영단어 | 뜻 | 난이도 |')
w('|---|---|---|---|---|')
for it in ITEMS:
    if it['src'] == 'kx':
        w('| `%s` | `%s.png` | %s | %s | %s |' % (it['img'], it['img'][3:], it['w'], it['ko'], it['tier']))
w('')
w('### 3.4 신규 생성 73장 — 프롬프트')
w('| 단어 | 난이도 | 그림 프롬프트 (subject) | 배경 |')
w('|---|---|---|---|')
for it in ITEMS:
    if it['src'] == 'new':
        subj, color = C.NEW_PROMPTS[it['w']]
        w('| %s | %s | %s | %s |' % (it['w'], it['tier'], subj, color))
w('')
w('공통 스타일: `' + C.STYLE + '`')
w('')
w('원본 PNG는 저장소 밖 `mini-apps/clay-word-quiz-images/en-pic/pic_<word>.png`에 보관하고, 배포 번들에는 360×360 WebP q60 base64(`en-imgdata-pic-1..4.js`, 20장씩 4분할)만 담았다.')
w('')
w('## 4. 300단어 전체 표')
for t in ('easy', 'mid', 'hard'):
    w('')
    w('### %s — %d단어' % (TIER_KO[t], len(BY_TIER[t])))
    w('| # | 단어 | 뜻 | IPA | 주제 | 그림 | 출처 |')
    w('|---:|---|---|---|---|---|---|')
    for i, it in enumerate(BY_TIER[t], 1):
        w('| %d | **%s** | %s | %s | %s | `%s` | %s |' % (i, it['w'], it['ko'], it['ipa'], it['topic'], it['img'], SRC_NAME[it['src']]))
w('')
w('## 5. 오답 금지 혼동쌍 (`near`)')
w('')
w(', '.join('%s↔%s' % (a, b) for a, b in C.NEAR_PAIRS))
w('')
w('## 6. UI/UX 재편 — 단어 듣기와의 중복 해소')
w('')
w('- **영어 홈 `#en-modes`**: 4 학습 카드 — ① `그림 낱말 퀴즈`(300단어, 신규 메인 어휘) · ② `소리·글자`(파닉스) · ③ `짧은 문장` · ④ `하트워드 220`.')
w('- 기존 `단어 듣기`(최소대립쌍 소리 구분) 카드는 홈에서 내렸다. 기능은 지우지 않고 **`소리·글자` Level 3 안의 보조 블록 `#path-en-word-aux`**로 옮겼다 (묶음 3버튼 + 단계 칩 E1~E6).')
w('- **Level 3 `#path-level`** (그림 낱말 퀴즈): `← 영어 홈` · `영어 › 그림 낱말 퀴즈` · 나이 칩 6개 + 추천 문구 · 3단 난이도 카드(추천 배지, 잠금 없음) · `#path-pic-info`(단계별 100단어 · 주제 목록 · 4지선다 안내).')
w("- **풀이 `#en-play` (mode `pic`)**: 큰 클레이 이미지(`alt='그림'` — 정답 단어 미노출) + 컴팩트 `다시 듣기` / `느리게 0.75x` 알약(44px) + 2×2 4지선다. 첫 화면(360×640, 도크 위)에 이미지·선택지 4개가 스크롤 0으로 들어온다.")
w('- **피드백**: 정답/오답 즉시 `단어 — 뜻 (IPA)` 표시, 오답이면 정답·뜻 안내. SRS 카드는 기존 체계 그대로 `cwen_card_en:p:<word>`.')
w('- **복습·기록**: `enParseCardId`에 `en:p:` 추가 → 복습 탭 영어 묶음에 그림 카드가 뜨고 `startEnReview`가 같은 4지선다로 재출제. 기록 탭 최근 영어 기록 라벨 `그림 낱말`(mode `en-pic`).')
w("- **저장 키**: 새 저장 키 없음. `cwen_card_en:p:<word>` · `cwen_best_group-<tier>:pic` · `cwen_stats.bySkill['en-pic:<tier>']` · 공용 `cwq_history_<ts>`(`mode:'en-pic'`, `sub:'en'`) · `cwq_streak`만 쓴다.")
w('- **sw.js**: `CACHE = mallang-word-quiz-v4`, ASSETS에 `en-pic-data.js` · `en-imgdata-pic-1..4.js` 추가.')
w('')
w('## 7. 검증 요약')
w('')
w('- 정적·mock-DOM: `tools/test_en_pic300.py` **34/34** (300단어·이미지 디코드·정답 누설 0·난이도/나이·52키 보존)')
w('- 기존 스위트 11종 전부 통과: `test_v40.py` 215 · `test_phase_a.py` 121 · `test_phase_b0.py` 111 · `test_phase_b1.py` 130 · `test_phase_b2.py` 203 · `test_phase_b3.py` 245 · `test_phase_b4.py` 82 · `test_phase_c1.py` 99 · `test_phase_d.py` 73 · `test_entry_path.py` 66 · `test_optimization.py` 47')
w('- Playwright headless: `tools/verify_en_pic300.py` **108/108** (360×640 · 390×720 · 412×780) + `tools/verify_entry_path.py` **195/195**')
w('- 스크린샷: `/workspace/downloads/en-pic300-shots/` (영어 홈 · Level 3 · easy/mid/hard 풀이 화면 × 3 뷰포트)')
w('')

out = os.path.join(APP, 'docs', 'en-pic300-plan.md')
with open(out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print('wrote', out, os.path.getsize(out), 'bytes')
