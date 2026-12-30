# M1 재개 지점 143

**M1 미완료 · 통합 준비 4/7단계 완료 · 다음 Task 5 전체 제어기·보고 연결**

[이전 진행 중 기록 142](START-HERE-v142.md)을 보존한다. Task 4는 [완료 기록](m1-completion-continuation-v41/TASK04-FINAL-v01.md)과 같이 명세·품질 검토 및 부모의 저장 근거 확인을 통과했다. 최종 105개 로컬 검사, 소스 40개·외부 pin 175개를 확인했고 기존 실패·사용자 확인 범위는 유지했다. 이 준비 단계 수는 M1 전체 백분율이 아니다.

고정 속성 평가 C39는 [57/57 유효 관측으로 종료](m1-completion-continuation-v39/FINAL-RESULT-v01.md)했다. 실제 전송 84회·재시도 0, 저장 근거 검사 20/20이며 AC10의 추가 진단 불일치와 표현 차이는 남는다. 좁은 속성 시험과 로컬 구조 검사를 M1 전체 품질 통과로 확대하지 않는다. 닫힌 C39·과거 156개 실행은 재개하지 않는다.

[통합 계획](m1-completion-continuation-v41/PLAN-v01.md)의 다음 작업은 다음과 같다.

1. **Task 5:** 새 F01/검토 지침과 두 기대 축을 실제 제어기·보고서·최종 재검사에 연결한다. 현재 F01 판정은 새 `validateBoundReview`로 재검사하고, 역사 비교는 원래 판정 종류와 근거 결합을 유지한다. 실제 검사 실패·미검증·최종 품질 실패와 채택·전달·다음 독립 사례 진행을 구분한다.
2. **Task 6:** 새 156개 전용 준비·실행에 C40의 검증된 복원 보호를 연결한다. wholeflow의 `permission=null` 비활성 원 제어와 바이트 복원, 실패 기록·재시도 0을 유지한다.
3. **Task 7:** 전체 전이 소스·새 고정 계획·기대·로컬 증빙을 확정한다. 현재의 175개 pin을 최종 전체 소스 묶음이라고 표시하지 않는다.
4. 새 환경·전송·실행 권한·현재 제어 사전검사를 통과하면 별도 새 156개 평가를 한 번 실행한다. 온전한 최종 품질 실패는 보존해 다음 독립 사례로 진행하되 잘못된 보고서 채택·전달은 차단한다.
5. 개발 비교 뒤 신규 독립 자료와 반복·허용 차이·통과 조건을 사전 고정한다. 새 R02 표현 동등성은 실행 전 사용자 확인이 필요하다. 최종적으로 AC01–AC08을 실제 증거와 대조한다.

현재 구현 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`이다. Task 4의 정확한 시점은 인계 v03 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-PINS-v03.json`)과 [부모 확인 v06](m1-completion-continuation-v41/TASK04-PRIMARY-VERIFICATION-v06.json)의 snapshot으로 보존한다. 후속 작업이 시작되면 현재 폴더가 그 과거 시점과 같다고 가정하거나 과거 검증 도구를 변경 중인 폴더에 다시 실행하지 않는다.

기준선 적용 비교는 저장 대화·factory·outcome의 `executionBinding`을 전달해야 한다. 후보 역사 비교는 명시적 `meaningRequestRef`, 기준선 역사 비교는 `roots`·`executionMode`가 필요하다. 역사/적용 대상은 서로 다른 원쌍일 수 있으나 같은 실행 문맥과 각 원쌍의 실제 근거를 따로 확인해야 한다. 누락·불일치는 공개된 미평가 사유이며 성공 분모에 넣지 않는다.

사용자의 최신 여섯 확인은 [C39 확인 기록](m1-completion-continuation-v39/USER-CONFIRMATIONS-v01.md)의 범위만 유지한다. R3-B=undetermined, 전체 user_final=not_run, 승인 확대 없음, M1_complete=false를 유지한다. 부모의 증빙 도구 오류 세 건은 [정정 기록](m1-completion-continuation-v41/TASK04-PRIMARY-VERIFIER-NOTES-v01.md)에 별도로 남겼으며 제품·모델 평가 실패와 혼동하지 않는다.

이 재개 문서를 쓴 시점의 마지막 공개 완료 묶음은 [1d305cc](https://github.com/Es-0625/ai-review-system/commit/1d305cc3fb78527086a2e901759f33b6c7f4f435)이다. 새 Task 4 보고서 공개 반영은 별도 영수증으로 확인하며, 현재 확장 중인 구현 코드를 완료된 공개 적용본이라고 표시하지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
