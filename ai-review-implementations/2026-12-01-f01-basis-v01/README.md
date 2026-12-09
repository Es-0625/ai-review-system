# F01 basis 형식 보완 0.1

2026-12-01 Asia/Seoul. **로컬 454/454 통과. 새 실제 MT03 3회 평가 결과는 별도로 기록했다.** 이전 원본·모델 실패·로컬 실패를 보존했다.

- [보완·검증 결과](results.md)
- [설계·실행 범위](plan.md)
- [프롬프트·검증기의 공통 정의](basis-change.md)
- [현재 세션 구현 검토](code-review.md)
- [로컬 실패 기록과 원인](local-failure-notes.md)
- [새 실제 평가 3대화·6출력](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/README.md)
- [과거 원본 보존 재검사](../../PUBLICATION.md#omitted-evidence)

기본 F01-RESUME-0.2 / F01-PROMPT-0.7 / F01-RULES-0.7 / CONTRACT-0.3을 유지하고 F01-BASIS-0.1을 추가했다. 새 모듈은 candidate/src/summary-basis.mjs다. 제품 자료 146개는 records/basis-implementation-acceptance.json에 고정했다.

복사해 온 docs 및 다른 시험 스크립트에는 과거 버전 설명이 남아 있다. 현재 범위·결과는 위 새 문서를 우선 읽는다. 복사 당시 README는 records/copied-original-readme.md와 보존된 원래 구현 폴더에 남겼다. 과거 실행용 스크립트를 이 새 폴더에서 임의로 재실행하지 않는다.

실제 모델 출력의 허용값 검사는 의미 정확성의 최종 승인이 아니다. 이번 결과를 일반화하거나 기존 65/66 실패 기록을 66/66으로 바꾸지 않는다. 사용자 의미 확인·독립 새 자료 검증·M1 전체 보고서 구현은 별도 남은 작업이다.
