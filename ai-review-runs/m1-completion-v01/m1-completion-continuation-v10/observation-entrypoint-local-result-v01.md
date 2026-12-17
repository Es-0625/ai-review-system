# 관측 평가 진입점 v02 — 로컬 검사와 독립 검토 결과

**진입점 v02의 고정 로컬 58/58, 독립 명세 PASS, 독립 품질 APPROVED를 확인했다. M1은 미완료이며 실제 환경·156개 모델 비교는 이 결과에 포함하지 않는다.** A안 적용 6단계 중 4단계 완료, 5단계의 실제 준비·실행으로 이어간다.

[명세 검토](observation-entrypoint-spec-review-v02.md) · [품질 검토](observation-entrypoint-quality-review-v01.md) · [root 증거 인증](observation-entrypoint-root-proof-readcheck-v02.json)을 기준으로 한다. [v01의 실패](observation-entrypoint-checkpoint-v01.md)와 [구현 시점 결과](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-entrypoint-v02/RESULT.md)는 수정하지 않았다. 구현 시점 결과의 ‘검토 대기’는 당시 상태이며 이 별도 기록이 이후 검토 결과를 연결한다.

| 항목 | 확인 결과 | 의미와 한계 |
|---|---|---|
| OE-SPEC-001 | 해결, 명세 재검토의 열린 결함 0건 | 불완전한 관측에 없는 과거 필드를 강제하던 조건을 현재 valid 행에만 적용한다. 누락 필드를 false로 채우지 않는다. |
| 실패 재현·수정 | 원본 v01 1/5, v02 좁은 회귀 5/5 | 네 진단 조합의 기존 실패와 정상 행 보호를 보존했다. 가상 자료이며 실제 모델 결과가 아니다. |
| 새 고정 로컬 실행 | 58/58, 실패·취소·생략 0, exit0 | 유지한 53개와 새 회귀 5개를 v02에서 한 번 실행했다. 좁은 회귀나 과거 suite를 더하지 않는다. |
| 독립 검토 | 명세 PASS, 품질 APPROVED, 열린 결함 0 | 실제 코드·검사 증거를 대조했다. 전체 suite 재실행, 실제 환경 입장, 의미 승인과 구분한다. |
| 소스·검사 연결 | 실행 source249, 논리 역할8, 고유 suite8 | 새58 한 번과 과거7개 [53,12,10,6,3,11,9]. 역할 수나 source binding은 문장별 검사율이 아니다. |
| 보존 | 명시한 원본1662개 동일 | 현재 inventory966과 중복934, 합집합1694. snapshot347·참조전용619를 구분한다. 전역 기록 트리 전체 검사 주장이 아니다. |
| 실제 평가 | 이 구성요소 검증에서 모델·auth·환경 probe 0 | runtime/hash/version 확인과 실제 환경 사전검사는 새 실제 준비·실행에서 수행한다. |

생산 동작 변경은 `final-report.mjs`의 조건 한 곳이다. 부분 진단 보고서는 검사 결과와 확인 가능한 호출 수를 유지하지만 현재 unavailable, 다음 진행 false, 비교 null, 관측 미완료로 남는다. valid 행은 두 과거 보호 필드와 제품 채택 차단·전달 제한을 계속 요구한다. prepare/execute는 v02 경로 연결만 변경했고 proof-contract는 byte-identical이다.

새 준비·실행은 원 의미 채택 근거, parent/child scope, formal09, 실제 source·8개 역할 proof, 사용자 실행 권한, 현재 제어, Worker 및 비동기 뒤 재검사를 그대로 사용한다. 최종 품질 오류가 있는 온전한 관측만 다음 독립 사례로 진행할 수 있다. 중간 질문·F01·형식·전송·검사 누락·현재 제어 실패는 여전히 전체 중단한다. 비동기 보고서 저장이 끝난 뒤 반환·저장 결과도 대조한다.

다음은 별도 첫 실제 폴더 `wholeflow-observation-actual-v01`에 26종×3회×2군=156개 계획을 고정하고 verify → prepare → execute를 각각 한 번 실행하는 것이다. 환경·전송 검사를 통과해야 모델 비교를 시작한다. 결과는 새 관측·품질·반복 일관성·기준선 비교로 구분하며 이후 분리된 새 자료와 AC01–AC08 판단이 남는다. 실제 실패가 있으면 원인과 남은 범위를 기록하고, 성공할 때까지 재호출하거나 CLOSED 시험의 성공을 합치지 않는다.

읽기 전용 verifier와 stdout/stderr/exit를 보존하는 once-only capture helper는 운영 보조물이다. 기존 capture wrapper에서 새 실행 폴더 경로만 바꿨으며 생산 로컬 58개나 독립 품질 검토의 대상으로 세지 않는다. 실행 계획에 그 파일 해시를 함께 고정한다. 원 adoption/formal·호스트 관찰의 v01 증거 재사용도 새 v02 실행으로 세지 않는다.

기존 CLOSED 시험의 21 valid·1 invalid·134 not_run·102 calls, D10/D11 한정 확인, 기존 D02·U03·D07과 R3-B를 유지한다. 비용 record_only, 전체 실행 임의 시간 제한 없음, 자동 재시도 0. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
