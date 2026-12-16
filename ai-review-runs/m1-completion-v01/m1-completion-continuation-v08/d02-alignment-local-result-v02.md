# D02 확인 이후의 기대값 정렬 — 적용·검증 결과

**D02 한 필드 확인을 기록했고, 다음 시험의 구조화 기대와 설명문을 정렬한 새 버전은 로컬42개 검사·별도 명세·품질 검토를 통과했다. M1과 실제 새 평가의 완료는 아직 아니다.**

사용자가 확인한 것은 [WHOLE05-D02-U01](../whole05-d02-confirmation-v01/confirmation.json)의 기존 D02-R1-candidate 최초 T001 `/scope/status=unclear` 한 필드다. 원래 supported 기대·불일치·실패한17유효/1무효/138미실행·85호출은 보존했다. 다른 필드·P02 출력·새 출력·R3-B·M1으로 승인을 확대하지 않았다.

| 구분 | 이번 결과 |
|---|---|
| 새 기대 | D02/P02 최초 scope와 같은 STATE 설명 두 곳을 unclear로 일치시킴 |
| 유지 | 원문·답변 원장·질문 선행 순서·이후 supported 기대·다른 의미·26종/156개 일정·runtime132개 |
| P02 연결 | 원래 표현 동등성 확인을 정확한 입력 동일성과 세 검사 측 변경에 연결. 새 사용자 확인이나 출력 승인이 아님 |
| 새 실제 실행 경로 | input-contract-v04 → prepare/execute-baseline-contract-wholeflow-v03 → actual-v03 |
| 로컬 검사 | 고정42/42 통과·실제 exit0·fail/skip/TODO/cancelled0 |
| 별도 검토 | [명세 재검토](d02-alignment-spec-review-v02.md)·[품질 및 전체 변경 검토](d02-alignment-quality-review-v02.md) 통과 |
| 실제 실행 전 확인 |1,074개 파일 고정 뒤 읽기 전용 확인 exit0. 모델 실행 결과와 분리 |

첫 적용본은 로컬40개를 통과했지만, [명세 검토](d02-alignment-spec-review-v01.md)에서 현재 unclear 구조화 값과 과거 supported 설명이 함께 대조 대상으로 나오는 문제를 발견했다. 첫 적용본·40개 검사·실패 재현을 보존한 새 alignment-v02에서 세 표현을 맞췄다. 새 red 검사2개는 그 설명 불일치를 실제 comparator에서 재현했고, 새 green42개에는 일정/대체 경로의 설명과 위치 참조를 검사하는2개를 추가했다.

품질 검토에서는 별도로 root의 실행 준비 기록 코드가 실제 검사 자료의 항목명을 잘못 읽는 문제도 발견해 실행 전에 수정·재검토했다. 이는 실패한 모델 실행이나 로컬 시험으로 집계하지 않는다. 상속된31번 시험 제목에 이전 v03 표기가 남았지만 실제 검사는 고정된 v04를 읽는다. 이미 고정된 시험을 제목 수정만으로 재작성하지 않았다.

원본 보존은 지정362개 파일로 확인했다. 이전65,826개 보존 결과를 다시 검사한 것으로 표시하지 않으며, 변경 없는40/89/26개를 새42개에 더하지 않는다. 실제 비교기와 checker 경계는 실행했지만 환경·모델을 대신한 격리 검사의 합성 의존성을 실제 모델의 정확성 근거로 보지 않는다.

최종 구현 결과는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-d02-expectation-alignment-v02/result.json`이며 SHA-256은 `cb3e9943df97fe48362cbe8f52041787a93c9ffe311d39212c997e396c20805b`다. root의 [실행 전 고정](fixed156-v01/freeze.json)과 `fixed156-v01/verify/exit.json`이 새 실행의 근거를 잇는다. root의 고정·읽기 확인은42개에 추가한 시험이 아니다.

후속 실제 실행은 환경·전송 검사 통과 후156개를1회 진행한다. record_only·자동 재시도0·첫 invalid/unavailable/현재 제어/보존 실패 뒤 not_run을 유지하고 원래17개를 이어 붙이지 않는다. 실제 진행·종료는 `fixed156-v01`의 단계별 기록과 actual-v03의 원기록으로 판단한다. 이 로컬 결과 문서는 실행 완료나 정확성을 미리 선언하지 않는다.

남은 것은 실제 전체 대화의 형식·판단·R01/R02/R03 대조, 필요한 사용자 의미 확인, 중요 수정 원인 비교 및 이후 분리 자료 검증과 AC01–AC08 최종 판정이다. 기존 D11 R3-B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false를 유지한다.
