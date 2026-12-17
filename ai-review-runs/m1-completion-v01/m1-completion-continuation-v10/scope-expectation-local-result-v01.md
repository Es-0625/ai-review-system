# Scope 검사 기대 정합성 보완 결과 0.1

**M1 미완료. 이번 A안 적용 6단계 중 3단계 완료이며, 4단계의 검사 기대 보완을 마쳤다. 로컬 36/36, 명세 PASS, 품질 APPROVED다. 같은 단계의 공통 근거 지침 연결은 진행 중이고 새 실제 모델 평가는 아직 시작하지 않았다.** 이 단계 수는 M1 전체 완료율이 아니다.

대상 업무·행위가 정해지지 않은 D10·D13·P03의 초기 scope 검사 기대를 현행 F01 규칙에 맞게 supported에서 unclear로 바꿨다. 원문이나 모델에 전달할 답을 바꾼 작업이 아니다. [새 검사 자료와 경계 구현](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-scope-expectation-alignment-v01/README.md), [고정 구현 결과](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-scope-expectation-alignment-v01/result.json), [명세 검토](scope-expectation-spec-review-v02.md), [품질 검토](scope-expectation-quality-review-v01.md)가 근거다. 고정 구현 결과에 남은 pending independent reviews는 당시 상태이며, 후속 검토 결과는 이 새 문서와 각 검토 문서에서 연결한다. 원 결과를 덮어쓰지 않았다.

| 항목 | 변경·보존 범위 |
|---|---|
| 각 사례의 변경 3곳 | provenance 초기 scope, scheduled STATE 설명, fallback STATE 설명만 변경 |
| 원문과 상태 | SOURCE·최초 원문·ledger·답변·events·나머지 의미 기대는 보존 |
| 보류 이유·질문 수 | D10/P03: on_hold·required_answer_unknown·질문 0. D13: on_hold·no_information_gain·질문 0 유지 |
| 계획 | v04에서 v05로 파생. 세 사례 data 참조와 P03 확인 연속성 참조만 변경. 나머지 23개 사례·26종 순서·156개 slot 유지 |
| 기존 D02/P02 보완 | 기존 검사 함수를 먼저 호출하고 부모 계획·summary·파생 이력을 그대로 연결 |
| P03 표현 동등성 확인 | “네 쌍의 표현 동등성만 확인”이라는 원확인·사용자 메시지·기존 제한 보존. 새/원 자료 해시와 변경 3곳만 연결 |
| 이번 D10 의미 확인 | 과거 D10-R1-candidate T001의 /scope/status 한 필드에만 적용. 다른 출력·보류 판단·D13/P03·R3-B·M1 승인으로 확대하지 않음 |

새 계획은 [wholeflow-input-contract-v05](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-input-contract-v05/records/000002-input-contract-candidate.json)이며 SHA-256은 `a390b432b1659434ed4d23338bafc1c11202469b4ecd2c53961d5f88388e613e`다. 원 v04에 없던 M1_complete 필드를 계획에 새로 넣지 않았다. 별도 metadata·summary·result에는 M1_complete=false가 유지된다.

실제 현재 F01 세션이 쓰는 makeRequest 함수로 이전·새 자료를 비교했다. 세 사례의 scheduled/fallback 총 6쌍에서 모델 요청 직렬화가 정확히 같았다. 검사 기대는 모델 요청에서 제거되고 mandatory_semantics는 빈 배열, expected_item_ids의 maxItems는 0이다. 실제 원문과 생성 지침도 바뀌지 않았다. 이는 기대값을 모델에 알려주지 않는 연결 검사이며 모델 의미 정확성의 증명은 아니다.

실제 비교기는 옛 supported 기대에 대해 3건 모두 scope 불일치를 검출했고, 새 unclear 기대에서는 3건 모두 해당 필드가 통과했다. D10은 보존된 과거 원출력을 격리해서 사용했다. D13/P03은 같은 바이트를 재사용한 **로컬 반사실 시험 자료**이며 실제 두 사례의 실행이 아니다. D13의 다른 reason_code 불일치도 그대로 남겼다. scope 필드 통과를 전체 출력 통과로 표시하지 않았다.

| 검사·보존 증거 | 결과와 한계 |
|---|---|
| 최종 고정 로컬 검사 | 36/36, 정상 종료 0, stderr 0 bytes, 실패·취소·생략·todo 0 |
| 원본·의존 파일 | 명시된 114개(정적 모듈 47개) 변경 없음 |
| 최종 실행 전후 | 145개 파일의 전후·현재 해시 일치. 전체 작업 폴더 감사가 아님 |
| 독립 명세 검토 | PASS, 필수 수정 0. 실제 게이트·inspectPlan·요청 6쌍·비교기·메모리 반례 8개 대조 |
| 독립 품질 검토 | APPROVED, 필수 수정 0. 메모리 반례 16개를 모두 차단하고 저장 증거 인증 |
| 재실행 구분 | 검토자가 최종 36개 suite를 반복 실행하지 않음. 독립 읽기 전용 검사와 반례는 별도 기록 |

실패 이력도 보존했다. 첫 빌더가 원 계획에 없는 M1_complete를 false로 요구해 실패한 기록, 당시 소스, 이미 만들어진 부분 산출물 7개를 남겼다. 수정된 빌더는 기존 바이트를 확인하고 없는 계획·검사·summary·metadata 4개만 생성했다. 원 실패 기록은 도구 응답 전사이며 원시 프로세스 캡처라고 주장하지 않는다. 초기 green-001은 파생 자료 고정 범위가 부족했다. 이 기록을 유지한 채 검사 기록기를 보완했고, green-002와 최종 verify-001은 파생 자료까지 포함했다. 실제 모델 실패나 재시도는 아니다.

| 고정 증거 | SHA-256 |
|---|---|
| 구현 result.json | d6630bb3e1ba12aa5ff6da232ce17cec174db31aa145d24d893ac7b11c14ae0e |
| alignment-metadata.json | 242af315f5085f44dc43fe60f60785c954db35e032e339c459e362e1795ab2fe |
| alignment-boundary.mjs | 3eddadfc02df00955346664e4b0399c5e832aa8675c16098f9fffe1cd157b843 |
| 최종 검사 summary | 3e12232a5d61c5967b56bdda124197fbc105032f8d807c3737111404b7b15bc0 |
| 최종 stdout.tap | 0ed863bff60ddf8078f4c896f059679250c6c42845343a39c066eee451814b3b |

다음은 [공통 근거 지침](evidence-direction-plan-v01.md)을 후보·기준선의 생성·의미 검토 네 역할에 동일하게 연결하고, [실제 전송 자료](prompt-transport-boundary-notes-v01.md)가 해당 지침을 포함했는지 검증하는 작업이다. 이후 검토된 관측 경로 v04·이번 검사 경계·새 지침을 새 실행 제어기에 통합한다. 계획에 필드를 추가하는 것만으로 검증됐다고 간주하지 않고 준비·실행·보고서의 실제 읽기 경계에 연결한다. 고정 26종×3회×2비교군의 156개 새 평가와 사전검사, 의미·일관성 대조가 남는다.

M1 완료 기준 중 AC01·AC02의 원문·분류 정합성을 위한 검사 자료는 보완했지만 실제 새 출력의 정확성은 미검증이다. AC03의 근거 방향, AC04–AC06의 새 실행 경로 통합, AC07–AC08의 반복·비교·독립 자료 검증은 남아 있다. [이전 관측 구성요소 결과](observation-local-result-v01.md)와 [재개 조건](next-evaluation-conditions-v01.md)을 함께 적용한다.

기존 실제 시험은 CLOSED이며 156 계획·유효 21·무효 1·미실행 134·호출 102·자동 재시도 0 그대로다. 과거 기대 불일치와 실패를 재채점하거나 성공 결과를 새 시험에 합치지 않는다. 이번 작업의 실제 모델·인증·전송·probe·prepare·execute 호출은 0이다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false를 유지한다.

공개 사본은 코드·자료·요약 보고서를 포함하되 원시 실행·인증 로그와 중복 시험 사본을 제외한다. 로컬 실행 권한과 보존 증거를 공개 사본으로 대체하지 않는다. 공개 완료는 별도 publication receipt의 실제 커밋·파일 대조로 확인한다.
