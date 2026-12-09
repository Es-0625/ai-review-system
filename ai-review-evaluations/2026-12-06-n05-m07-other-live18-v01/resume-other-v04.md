# M07 other 0.4 재개 안내

2026-12-06 · Asia/Seoul. 이번 구현·로컬 검사 완료. 실제 모델 재평가·환경/전송 프로브 미실시.

1. [적용 결과](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/m07-other-implementation-report-v01.md)를 읽는다.
2. [평가 기준](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/plan-v04/evaluation-criteria-v04.md)와 [후보 대조](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/plan-v04/catalog-review.md)를 읽는다.
3. [사용자 확인 범위](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/user-review-scope-v04.md)를 유지한다. R3-B의 이미 승인한 미확정을 다시 확정하거나 다른 사례에 승인을 확대하지 않는다.
4. candidate/v04/pins.json의 현재 SHA는 b470c38e3f07d225897806bfbae5b5146582da38f928e435931e6bdb5272a688, candidate 코드 SHA는 0e0501c7ad6abec62a1162e46e4a107c604a3f2b422406ff11759ca9bc0975fa다.
5. 후속 실제 제어기 연결은 새 폴더에서 진행한다. local-only CLI를 실제 평가 실행기로 오인하지 않는다. 새 실행 범위가 정해지기 전 모델을 호출하지 않는다.

## 로컬 확인 명령

실행 위치: <WORKSPACE>/ai-review-implementations/2026-12-05-n05-m07-other-policy-v01. 기존 Node를 사용하며 설치가 필요 없다. 아래 명령은 로컬 검사를 새 로그로 남긴다. 코드 변경 후에는 고정된 local-test-plan의 SHA 차이로 차단되므로, 변경을 검토하고 새 버전 계획을 만든다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' records/other-v04/catalog-authoring-verify-v02.mjs
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' records/other-v04/run-frozen-local.mjs
```

catalog-authoring-verify.mjs는 초기 203개 준비 상태용으로 보존한 감사기다. 현재 204개 자료에는 verify-v02.mjs를 사용한다. author-assets/author-release/rebind 등 자료 작성기는 이미 적용한 이력이며 다시 실행하지 않는다. final-local-examples도 성공을 만들기 위한 재작성·재호출 대상으로 사용하지 않는다.

후속 모델 실행 전에는 provider/control 경로, 실제 전달 본문과 비전송 기대표 분리, failed/unavailable 차단, 원응답·실패 보존, 코드/모델/설정/전송 동일성, 새 6×3 계획을 확인한다. 실제 모델 판단 정확성과 테스트 통과를 별도로 보고한다.
