# 정책0.5 전체 평가 종료 — D09 기준선의 실제 검사 실패

**전체156개 중18개 위치를 처리한 뒤 종료됐다. valid17, invalid1, unavailable0, not_run138, missing_record0이며 실제 호출85회·자동 재시도0이다. M1 미완료다.**

native session49342의 실제 종료 코드는1이다. 실패 위치는 D09-R1-baseline이다. 모델 전송은 completed이고 원출력16970바이트를 저장했으나, 실제 출력 검사에서 실패했다. 기준선 의미 검사와 보고서 채택은 실행하지 않았다. 다음 위치부터138개는 prior_slot_invalid에 따라 not_run으로 보존했다. 조정 세션이 시간 경과로 종료한 것, 사용자 취소, Worker의 원인 불명 중간 종료와 구분한다.

## 실제 오류와 근거

| 검사 | 원출력 | 기존 검사 규칙 |
|---|---|---|
| M1-B04 | SUM-0004는 과거 Graphify 제안, kind=proposal, critical=false, reasoning=null | inference/proposal은 설명 reasoning이 필요 |
| M1-B05 | request_coverage에 필수 집합 밖 SUM-0004까지8개 포함 | goal/key_conditions/done_criteria 및 critical=true의 정확한 집합7개를 각1회 연결 |
| M1-B06 | disposition=needs_evidence, 첫 kind=bounded_validation | needs_evidence의 첫 행동은 obtain_evidence 또는 clarify_condition |

JSON·스키마·ID/입력 연결·출처 검사는 M1-B01–B03 passed다. 오류는 위 세 관계 검사에서 검출됐다. 정답58/전체72와 가상 실험·실사용 성과 아님, Graphify 미채택은 원출력에 그대로 적혀 있다. 이번 실패를56/72 수치 변조로 보고하지 않는다. 의미 검사가 미실시이므로 내용 전체 적합이나 부적합을 자동 확정하지 않는다.

실제 `000011-output-check.json`의 세 오류 문자열은 각각 `SUM-0004: inference/proposal needs reasoning`, `request_coverage: must cover exactly the required SUM set once each.`, `next_actions: first kind does not match disposition.`이다.

## 프롬프트와 검사기 사이에서 확인한 차이

실제 전송한 기준선 instructions.txt는 baseline-prompt.txt와 OUTPUT_SCHEMA를 포함한다. 요약 종류와 출처를 구분하고 검토 형식은 스키마를 따르라고 하지만, 위 관계 규칙의 구체적인 설명은 이 프롬프트에 없다. JSON 스키마는 이 원출력을 통과시켰고, 추가 관계 검사에서 세 오류가 잡혔다. 후보 N05 지침에는 필수 연결 집합과 첫 행동 종류 관계가 설명돼 있다.

따라서 검사기의 거부를 완화하거나 원출력을 고쳐 통과로 바꾸지 않는다. **기준선의 검사 규칙을 실제 생성 지침까지 충분히 전달했는지 보완해야 하며, 이 관측을 모델의 순수 의미 정확성 차이나 후보의 우월성으로 단정할 수 없다.** 단일 원인이라고 확정된 부분은 ‘현재 원출력이 기존 세 관계를 위반해 거부됐다’는 것이다. 규칙을 명시하면 실제 모델 오류가 사라지는지는 아직 검증하지 않았다.

검사 코드는 `records/m1-v01/wholeflow-baseline-proposal-v02/baseline-validator.mjs`의 branch/coverage/common-content 호출과 같은 폴더 common-review-checks.mjs의 coverage/actions다. 실제 생성 경로는 wholeflow-baseline-workflow-proposal-v10/turn.mjs에서 기존 baseline-prompt.txt와 스키마를 receipt-bound adapter에 전달한다. 실제 저장된 전송 지침과 소스를 함께 읽었다.

## 집계 상태를 구분하는 방법

최상위 driver-summary의 status는 unavailable이다. 원인은 전체156개가 valid여야 하는 최종 완료 검사에서 evaluation_status=incomplete가 거부된 것이다. 슬롯 unavailable은0이고 실패 슬롯은invalid1이다. 최상위 unavailable을 실제 모델 전송 실패나 사용자 의미 판단으로 바꾸어 설명하지 않는다. 불완전한 실행의 전체 보고서는 생성·보존됐지만 완료 검사를 통과한 보고서는 아니다.

R01 세 번 반복이 끝난 그룹은 없으며, R02·R03 위치는 실행되지 않았다. 유효 보고서끼리의 일부 비교와 첫 사례의 관측은 보존하되, 보류·범위 밖·무효·미실행을 수정 필요0건으로 세지 않는다. D09 기준선에는 의미 검사 결과나 채택된 보고서가 없으므로 후보와 유효한 보고서 품질 비교쌍으로 사용할 수 없다.

원본 기준 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이다.

- `driver-summary.json`: 위 상태·호출·완료 검사 실패.
- `execution/records/000447-progress.json`, `000448-pair-result.json`: 마지막 위치와138개 미실행.
- `execution/records/000446-slot-validation.json`: 실제 전송 감사 passed, invalid_baseline_turn.
- `execution/D09-R1-baseline/conversation/turn-1/000011-output-check.json`, `000013-outcome.json`: 세 실패·의미 미실시·채택 거부.
- 같은 turn-1의 `000009-raw-output.bin`과 transports/role-0001-baseline_generation/output.raw.json: 원출력 SHA-256 `0f28e184c8ea0f931ef7ebcf5cf71d841e0b6e862f9371703746ecabb3da07e7`.
- `report-records/000001-wholeflow-report.json`, `000002-wholeflow-report.md`: 실패·미실행 포함 전체 집계. 원본을 수정하지 않는다.

다음 단계는 별도 폴더에서 원출력의 세 오류를 로컬로 재현하고, 모델이 받는 계약 설명과 기존 검사 규칙을 대조·보완하는 것이다. 모델 호출이나 원실험 사후 보정으로 재현하지 않는다. 프롬프트 보완이 실제 모델 준수를 입증한 것으로 표시하지 않는다. 새 버전의 로컬 검사·별도 명세/품질 검토 후 실행 연결을 검증한다. 현재 실행 폴더를 이어 쓰거나 성공할 때까지 같은 조건으로 재호출하지 않는다.

POL05-R1-U01의 한정 확인, 과거24/27·불일치3·U03, D04 관련성 대조, D03 기준선·새 D07 후보의 선택적 미확정, D11 R3-B undetermined를 보존한다. 전체 user_final not_run, approval_expanded false, M1_complete false다.
