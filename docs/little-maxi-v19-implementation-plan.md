# 말랑 2.0 / v19 구현 계획
승인: 2026-12-29. Live v18(b106c3a)은 별도 유지. 코드를 새 브랜치에만 배치.
## 1. Engine
- [x] RED: node tests for per-skill graph, first attempt / assisted / later-day distinction, safe serialization, due dates, no writes on load.
- [x] GREEN: pure curriculum engine + data independent of legacy records; fixed-size schema; explicit day inputs; distinct semantic variant IDs; revision reset.
## 2. Curriculum
- [x] RED: at least 3 lessons each subject, graph and answer validation, worked/guided/5 independent/3 delayed, observable objectives, source/revision, no audio answer revealed.
- [x] GREEN: 16 complete authored lessons with concrete interaction, transfer and feedback, no unsupported mastery claims. Scope A–E partially authored, F and remaining scope roadmap only. Audio uses verified existing sprites; no microphone.
## 3. Child and parent experience
- [x] RED: browser exercises for new home, lesson flow, no dock, refresh, multi-child, backup v2, offline, small/dark view.
- [x] GREEN: layer UI via existing profile/backup adapters; no data mutation on load; secondary free quiz. Parent gate retained, cap advisory including curriculum minutes, optional subject entry preference. Existing return/child switch safely checkpoints.
## 4. Verification
- [x] Run all existing review commands + new engine/UI test. Test audio unavailable, skipped/incomplete, duplicate/revision, profile isolation, legacy preservation. Review changed files, create PR after verification; no merge until approved.
