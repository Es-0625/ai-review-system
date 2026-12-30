# Task 4 완료 기록

**M1 미완료 · 통합 준비 4/7단계 완료**

과거 기대·새 적용 기대·과거 원출력에 한정한 사용자 확인을 분리하는 Task 4를 완료했다. [명세 재검토 v03](TASK04-SPEC-REVIEW-v03.md)와 [품질 재검토 v02](TASK04-QUALITY-REVIEW-v02.md)는 PASS이며, 부모의 [최종 저장 근거 검증 v06](TASK04-PRIMARY-VERIFICATION-v06.json)도 통과했다.

최종 제품 검사는 **105/105, 실패·취소·누락 0, 종료 0, stderr 0, 두 guard의 금지 시도·모델·프로브·재시도 0**이다. 명시된 네 검사 파일의 현재 105개이며 과거 실행 수를 더하지 않았다. 최종 소스 40개·외부 pin 175개와 검사 시점 snapshot이 일치한다. 전체 156개 실행의 전이 소스 결합은 아직 완료하지 않았다.

| 보완 | 결과와 유지한 경계 |
|---|---|
| 과거/새 기대 분리 | P03 reason, P02·X01 stage의 다섯 적용 행만 비교한다. 실제 P03의 과거 불일치와 새 일치를 동시에 보존한다. 적용 불가와 필드 오류, 분모 0과 오류 0을 구분한다. |
| 과거 한정 확인 | 정확한 과거 입력·출력·판정의 경로·해시·바이트에만 연결한다. 새 출력·전체 보고서·R3-B·M1 승인으로 옮기지 않는다. |
| 기준선 실행 회차 | 저장 대화·실제 checkpoint·outcome·factory 역할·transport의 소유 관계를 검사한다. R1 출력의 R2/R3 귀속과 도달하지 않은 checkpoint 혼입을 차단한다. |
| D16 관찰 소속 | 기존 N05 요청 식별자로 실행 회차를 확인한다. 원 first action·M07 값은 그대로 두며 과거 세 필드 해석을 새 출력에 복사하지 않는다. |
| 역사 AI 판단 행 | 실제 의미 판정 파일·입출력 쌍·원래 F01/기준선 검증기를 대조한 뒤 전달 행의 동일성을 요구한다. 다른 사례의 행이나 다른 판정 종류를 조용히 대체하지 않고 거부한다. |

첫 87/87 뒤 발견한 회차 결합 문제, 97/97 뒤 발견한 역사 판단 행의 잘못된 근거 귀속, 각 NOTPASS·재현·RED·GREEN과 기존 원본을 모두 보존했다. 새 로컬 테스트가 자연어 의미 정확성이나 실제 반복 일관성을 입증하는 것은 아니다. 부모 검증 도구의 세 자료 형식 해석 실패와 정정도 [별도 기록](TASK04-PRIMARY-VERIFIER-NOTES-v01.md)에 남겼다. 최종 저장 근거 확인 과정에서 제품 테스트나 모델을 재실행하지 않았다.

Task 5로 전달할 계약은 [구현 결과 v03](TASK04-RESULT-v03.md)과 인계 v03 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-PINS-v03.json`)을 따른다. 기준선 적용 비교에는 정확한 `executionBinding`이 필요하고, 후보 F01 역사 비교에는 `meaningRequestRef`, 기준선 역사 비교에는 `roots`·`executionMode`가 필요하다. `meaning_evidence_binding.consumed_refs`와 실행 결합의 consumed refs를 최종 보고 재검사에 포함한다. 후보 N05 적용 대상과 F01 역사 대상은 올바른 동일 실행 문맥에서 서로 다른 원쌍을 가질 수 있다. 원자료 기준 plan ref와 새 실행 plan ref를 구분한다.

다음은 Task 5의 제어기·관측·보고·최종 재검사 연결이다. 이후 Task 6의 새 156개 실행/제어 복원, Task 7의 최종 소스·계획·로컬 증빙, 실제 전체 흐름 및 사전 기준에 맞는 신규 독립 평가가 남는다. R3-B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
