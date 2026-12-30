Task 4의 기대값 분리와 과거 승인 대상 한정 연결을 구현했다. 같은 현재 소스로 실행한 전체 로컬 검사는 **87/87 통과, 실패·취소·누락 0, 종료 0, stderr 0바이트, 금지 작업 시도 0**이다. 구현자 자체 검토까지 완료했으며 독립 명세 검토·품질 검토·부모 작업자의 최종 저장 근거 재검증은 아직 대기다. Task 5와 M1 전체 완료를 뜻하지 않는다.

검증 원자료는 전체 실행 결과 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/local-checks/task04-green-003/result.json`), 자체 검토 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-SELF-REVIEW-v01.json`), 인계 지문 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-PINS-v01.json`)에 연결했다. 실제 작업 폴더 기준 N은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`이다.

| 새 비교 | 적용 조건 | 기대값 |
| --- | --- | --- |
| P03 | 지정된 scope-expectation-alignment 원자료·candidate·initial·정확한 F01 입력/출력/판정 결합 | `/decision/reason_code = no_information_gain` |
| P02 | 지정된 d02-expectation-alignment-v02 원자료·candidate 또는 baseline·after-A04·실제 review 도달 | `/review/classification/stage = idea` |
| X01 | 지정된 wholeflow-materials 원자료·candidate 또는 baseline·initial·실제 review 도달 | `/review/classification/stage = concrete_proposal` |

`checker/applied-expectations.json`의 다섯 행은 원 계획·사례·정책·승인 근거의 정확한 지문을 가진다. 모델 입력·스키마·모델용 import에는 연결하지 않았다. 원 사례 바이트와 `provenance.original_checkpoints`는 변경하지 않았다. P03의 상태·질문·scope 등 다른 기대는 과거 비교에 그대로 남는다.

원 `wholeflow-report-proposal-v04/expectations.mjs`의 `compareCheckpointExpectations`를 수정 없이 호출한다. 그 결과의 `explicit_field_comparisons`와 새 `field_comparisons`는 다른 속성과 집계로 보존한다. 실제 P03 출력의 `no_information_gain`은 과거 `required_answer_unknown`과 **불일치**, 새 기대와 **일치**로 동시에 남았다. 실제 과거 P02 R1 후보·기준선의 `concrete_proposal`은 새 `idea`와 불일치로 남겼다.

적용 전 원 계획·사례·slot·arm·checkpoint, 실제 도착 원문, 출력 분기, 저장 입력/출력 지문과 인메모리 값의 대응을 검사한다. 적용 불가 행은 `expected`를 보존하고 `actual=null`, `status=not_evaluated`와 이유를 반환한다. 적용 가능한 필드가 없으면 비율은 `null`이며 통과로 표시하지 않는다. 적용 가능하지만 값이 빠진 필드는 mismatch다. 고정 checker/정책/원자료 지문 변조는 비교 전 예외로 차단하고, 요청된 대상 참조의 누락·불일치는 명시적인 제외 사유로 남긴다. 일반 자연어 분류기·유사 문자열 대응·느슨한 해시 대체는 없다.

`checker/scoped-confirmations.json`은 C39의 과거 한정 승인 다섯 건을 실제 과거 입력·출력·판정의 **경로·해시·바이트 수 모두**에 연결한다. D03의 작성자 추가/M06, X04 FND-0004의 supports 역할, P03 reason_code, D16 R2 평가자의 미래 대조 세 필드, C36 AC08-R2의 해당 M06 대응만 포함한다. U05는 별도 prospective rule로 남긴다. 같은 바이트를 다른 경로에 복사해도 과거 대상 승인을 물려받지 않는다. 결합이 없으면 `not_evaluated_missing_binding`이며 사례 ID로 대신 승인하지 않는다. 사용자 확인 원문 파일은 읽거나 모델에 넣지 않았고 원장 지문과 승인 범위만 사용했다.

D16은 새 출력의 첫 행동과 실제 `m07_assessment` 및 미래 대조 세 필드를 원래 값으로 보존한다. 과거 `optional / not_recognized / not_explicit` 해석을 새 값으로 복사하지 않는다. 별도로 저장되고 같은 입력·출력·판정에 결합된 SB06 검토가 전달되면 그 결과를 검토용으로 보존한다. SB06 기록이 없거나 결합이 낡았으면 미평가로 남긴다. 이는 checker sidecar이며 기존 모델 스키마의 확장이 아니다.

| 불변 실행 기록 | 결과 |
| --- | --- |
| `task04-red-001` | 18개 중 1 통과·17 실패, 종료 1. 구현 전 기능 부재 확인 |
| `task04-green-001` | 최초 구현 18/18 통과 |
| `task04-red-002` | 23개 중 20 통과·3 실패. 존재하지 않는 추가 checkpoint, 미지원 사례의 제외 집계, 별도 SB06 기록 보존 누락 확인 |
| `task04-green-002` | 세 보완 후 Task4 집중 23/23 통과 |
| `task04-green-003` | 현재 소스 전체 87/87 통과. 기존 64 + 새 23이며 실행 간 중복 합산 아님 |

전체 실행은 명시된 네 파일 `tests/policy.test.mjs`, `tests/f01-binding.test.mjs`, `tests/prompt-wire.test.mjs`, `tests/expectations.test.mjs`만 사용했다. 기존 no-model preload, `--test-isolation=none --test-reporter=tap`를 유지했다. Node는 파일명 순서로 Task4 검사를 먼저 실행했으므로 Task4 guard와 마지막 prompt-wire guard **두 개 모두** 자체 검토 JSON에 고정했다. 둘 다 금지 작업 시도 0이다. 새로운 timeout·자동 재시도는 없다.

기존 34개 중 변경한 파일은 `profile.json`, `dependency-files.json`, `source-provenance.json`, `source-files.json`과 단계별 목록·미래 산출물 부재 검사용 `tests/policy.test.mjs` 다섯 개뿐이다. 새 파일은 checker 네 개와 expectations 테스트 한 개다. 현재 파일은 manifest 포함 **39개**, 외부 pin은 **102개**, 직접 외부 import 대상은 **49개**다. 전체 156 실행의 전이 의존성 폐쇄를 완료했다는 수치는 아니다.

`TASK04-before-v01`에 이전 소스 34개와 외부 pin 64개를 짧은 번호 경로로 복사했다. 이전 원본 49개·보호 4개·Task3 원본 68개·추가 원본 3개와 읽은 Task4 근거 45행도 대조했다. 그룹 간 겹침은 독립 파일 수로 더하지 않는다. 보호 네 파일, 원 역사 비교기, 원 사례, Task2·Task3 실행 코드·테스트 동작은 보존했다. 기존 policy 테스트의 정확한 목록 차이는 `TASK04-diffs-v01`과 자체 검토 JSON에 남겼다.

부모 작업자의 예약 실행 label은 **task04-green-004**이며 구현자가 사용하지 않았다. 독립 검토 후 소스가 그대로면 부모는 원 TAP·stderr·종료·두 guard·명시 파일 목록·지문·보존 근거를 새로 대조하며 같은 87개를 불필요하게 반복하지 않는다. 검토 수정이나 구체적 미해결 우려로 재실행이 필요해지면 아래 첫 명령을 `<WORKSPACE>`에서 사용한다. 실행 시 새 폴더에 원 stdout/stderr/종료/guard/소스 snapshot을 남긴다.

```powershell
python -X utf8 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-CHECK-v01.py' run task04-green-004 all
python -X utf8 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-CHECK-v01.py' preserved
```

Task5 연결 조건은 `slot`에 기존 계획의 slot 필드와 정확한 `case_ref`, 원 계획을 가리키는 `plan_ref`를 제공하는 것이다. 새 실제 실행 계획과 이 과거 원자료 기준을 구분해야 한다. `meaning`은 `{ref,value}`이며 F01에는 저장된 정확한 pair binding이 필요하다. 후보 N05의 applied 대상과 과거 F01 checkpoint 비교 대상은 별도로 전달한다. `buildExpectationReport({subjects})`는 독립 sidecar만 반환하며 production controller/pipeline에는 아직 연결하지 않았다. 이 경계는 인계 API 계약에 명시했다.

실제 모델·probe·network·Git·공개·설치·실행 권한·live control 작업은 수행하지 않았다. C39의 새 실행 출력·고정 정답·현재 승인으로 Task4 기대를 늘리지 않았다. 자연어 의미 정확성·실제 반복 일관성은 이 로컬 검사의 결론이 아니다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
