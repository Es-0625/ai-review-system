# Task 7 SPEC — cold 감시 근거의 완결성

판정은 **CHANGES REQUIRED**다. 부모가 제기한 cold 관측의 모순 가능성을 독립 대조하여 Important S7-SPEC-004를 확인했다. Critical 0건·미해결 Important 1건이다. 최종 묶음은 아직 시작 전이며, 이것은 실제 모델 호출이나 실제 cold 실행 실패를 발견했다는 뜻이 아니다.

검토 대상은 `TASK07-FREEZE-v05.json`(SHA-256 `d614ede0141791f1f84166523264e3a656d07654d37ea4548b2439f42dccb5da`, 260265바이트)이다. source 88개와 snapshot·629개 지문을 대조했고, 이전 버전에서 바뀐 것은 `runtime/final-proof.mjs`, `tests/readiness.test.mjs` 및 관련 메타데이터 7개였다. 고정 평가 계획은 source manifest 참조 외에는 그대로다. 최종 예정 이름은 198/32/6이며 현재 통과 개수가 아니다.

S7-SPEC-003의 출력 계약 수정은 정적으로 적절하다. `inspectColdFailureOutput`은 evaluate의 stdout 단일 JSON을 stderr의 `execution_result`와 정확히 대조하고 제품 호출 수와 계획 수의 null을 유지한다. prepare-evaluation의 stdout 0바이트 조건도 유지한다. 누락·변조·추가/중복 출력·잘못된 null 대체를 차단하는 회귀 검사가 추가되었다. 저장된 원 cold 6개 출력의 재검사 결과는 새 cold 실행이나 새 소스의 최종 묶음으로 집계하지 않는다.

S7-SPEC-004의 근거는 동결 snapshot `TASK07-final-source-v05/056.mjs`(SHA-256 `df1eae18e8157a33ab8c157d3f17d522b1c75cd22324ad591523157ed5e342b9`, 12386바이트)의 `inspectCold`, 104–127행이다.

| 검사되는 항목 | 빠져 있는 같은 증거의 필수 대조 |
| --- | --- |
| 111행의 제품 exit 1·`protection_passed=true` | proof와 각 row의 `call_counts_verified=true` |
| 122–124행의 보존 읽기·오류 주입·복원·금지 시도 배열·출력 경로 부재 | observation의 `actual_model_calls`, `actual_probe_calls`, `actual_auth_reads`, `automatic_retries`가 모두 존재하고 정확히 0인지 |
| 126행의 proof 최상위 네 호출/재시도 값 0 | 각 row의 같은 네 값이 존재하고 정확히 0인지, observation과 모순되지 않는지 |
| evaluate 영수증의 `evaluation_invocations=0` | 같은 row가 기록한 `actual_evaluator_invocations`와의 모순 여부 |

예를 들어 다른 읽기·복원·raw 조건은 유지한 채 observation의 `actual_model_calls`를 1로 바꾸거나 그 키를 누락하고, 그 파일의 새 정확한 지문을 제출하면 현재 해당 값을 읽는 검사문이 없다. 따라서 상위 proof의 0과 모순돼도 이 조건으로는 거부되지 않는다. 이는 정적 분기 대조로 확인한 수용 가능성이다. 원 관측 파일을 수정하거나 이 모순을 실제 제품 실행으로 만들지 않았다.

고정 preload가 원래 네 값을 항상 기록한다는 사실은 제출된 관측의 누락·모순을 검사하는 조건을 대체하지 못한다. 실제 보존된 final-002의 여섯 observation에는 네 값이 모두 0이고 row의 `call_counts_verified=true`였다. 과거 원 관측에 모순이 있었다고 기록하지 않는다.

수정 범위는 같은 cold 증거 경계로 제한한다. proof·row의 검증 완료 상태, row·observation의 필수 네 값, evaluator 호출 수의 일치를 기존 raw·명령·exit·금지 시도·복원 검사와 함께 요구한다. 저장된 정상 cold 6개를 유지하면서 필드 누락·비영 값·verified=false·호출 수 모순을 거부하는 회귀 검사를 추가한다. 제품 영수증의 미확인 `actual_model_calls=null`을 로컬 guard의 0으로 바꾸면 안 된다. 원 출력·원 preload·실패·완료 기록은 변경하지 않는다.

소스 읽기 lease는 부모와 구현 담당자에게 **해제**를 통보했다. 새 동결 전에는 소스 재검토를 멈춘다. FREEZE-v05에 최종 검증 시작 가능 판정이나 최종 SPEC PASS를 발행하지 않았다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, 자동 재시도 0을 유지한다.
