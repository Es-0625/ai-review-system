# M1 재개 지점 144

**M1 미완료 · 통합 준비 5/7단계 완료 · 다음 Task 6 실행 보호 연결**

[이전 재개 기록 143](START-HERE-v143.md)을 보존한다. Task 5는 [완료 기록](m1-completion-continuation-v41/TASK05-FINAL-v01.md)과 같이 전체 로컬 123/123, 독립 명세·품질 검토, 부모의 저장 근거 확인을 통과했다. 소스 64개·외부 pin 213개·단계 참조 544개를 확인했으며, 이전 원본·실패·중단과 사용자 확인 범위를 보존했다. 준비 단계 수는 M1 전체 백분율이 아니다.

현재 적용본은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`이다. 정확한 Task 5 시점은 PINS v01 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK05-PINS-v01.json`)과 [최종 인계](m1-completion-continuation-v41/TASK05-CLOSURE-v01.json)에 있다. 후속 작업이 시작되면 현재 폴더가 그 시점과 같다고 가정하거나, 과거 검증기를 변경 중인 소스에 다시 실행하지 않는다.

[통합 계획](m1-completion-continuation-v41/PLAN-v01.md)의 남은 순서:

1. **Task 6:** C40의 검증된 예외·복원 보호를 156개 wholeflow 전용 경로에 연결한다. 기존 wholeflow 초기 제어는 `permission=null`, `action=pause`, `authorized=false`이며 원 plan/source 참조를 가진다. C40의 grant/run_id/preparation 형식을 그대로 이식하지 않는다. 별도로 고정된 준비 좌표·초기 제어 descriptor와 실제 복원 대상 경로를 묶고, 준비·실행·부모 프로세스 오류에서 원바이트 복원을 검사한다.
2. **Task 7:** 전체 전이 소스, 고정 계획, 검사 목록, 비활성 새 실행 준비를 확정한다. Task 5의 544개 단계 참조를 최종 전체 목록으로 표시하지 않는다.
3. 새 환경·전송·사용자 권한·현재 제어 검사를 통과하면 **별도 새 156개 개발 평가**를 한 번 실행한다. 닫힌 C39와 이전 156개 실행은 재개하지 않는다. 온전한 최종 품질 실패는 보존해 다음 독립 사례로 진행하되 보고서 채택·전달은 차단한다.
4. 신규 독립 자료·반복·허용 차이·통과 기준을 사전 고정한다. 새 R02 표현 동등성은 사용자 확인 후 평가하며, 실제 의미 대조와 AC01–AC08을 전부 확인해야 M1 완료다.

Task 5의 저장 순서는 원 보고서 → 비교 sidecar → 최종 JSON/MD다. 새 현재 F01 replay와 과거 의미 비교의 근거 종류는 별개다. candidate N05 적용 쌍과 F01 과거 쌍은 같은 실행 문맥에서 서로 다를 수 있다. baseline의 실제 실행 소유 관계, 후보 역사 비교의 meaningRequestRef, 기준선 역사 비교의 roots/executionMode를 유지한다. 분모 0·근거 불가·불완전한 호출 집계는 각각 미평가/null로 남긴다.

사용자가 확인한 범위는 [C39의 다섯 한정 확인과 한 일반 기준](m1-completion-continuation-v39/USER-CONFIRMATIONS-v01.md)을 따른다. R3-B 미확정, 전체 user_final=not_run, 승인 확대 없음, M1_complete=false를 유지한다.

이 문서 작성 시 마지막 공개 완료는 [Task 4 보고서 커밋 654950b](https://github.com/Es-0625/ai-review-system/commit/654950b17a07ee21f2c54c1334cdd48c4a4cc214)다. Task 5 공개는 별도 영수증으로 확인하며, 진행 중인 다음 단계 코드가 공개·완료된 것으로 표시하지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
