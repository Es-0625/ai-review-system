# Task 7 정적 SPEC 재검토 — FREEZE-v06

**STATIC PASS**다. 이 동결본의 최종 Node 199개·Python 32개·cold CLI 6조건 검증을 진행할 수 있다. 미해결 Critical 0건·Important 0건이다. 최종 SPEC PASS는 실제 완료된 원시 결과·새 정상 비활성 준비와 재검사·최종 self-review/PINS 이후 결정한다.

| 정확한 대상 | SHA-256 | 바이트 |
| --- | --- | --- |
| `TASK07-FREEZE-v06.json` | `d5a553b40b9b1d60208971b899a2082ce575421df9e4e977b38dd7c7f86389f0` | 260571 |
| source manifest | `4e7fb5cc4c3f17ead184fbcf20ad601c26d40fb8e74c8497ff37a3e2fe589612` | 193433 |
| prepared plan | `973ec6f613fc283b11903afc8f4b82a16e3614fe085a5e51977225d8bd036fc8` | 60650 |
| profile | `24d0229be54400fe355b0d0055d58377c17450e950b855ed883c2bb90d8171f2` | 1875 |
| component inventory | `e3b969e91e1b92451726e9edd90097f299ae1ff670388cf6b9ff254507c2cec7` | 14556 |
| 독립 정적 감사 `TASK07-SPEC-static-v03.json` | `cb03d937d536e3dbce2afe5c9135ae40819a9cd5bb3b9b10ff07c8f5462b4a47` | 22404 |
| 판정 연결 `TASK07-SPEC-STATIC-CLEARANCE-v02.json` | `f12d8829003b9b398d1eaeb9e970e9ff6c40612d082b6cc47edc3d70c643246a` | 6541 |

직전 검토 이후 제품 코드 변경은 `runtime/final-proof.mjs`와 `tests/readiness.test.mjs`, 관련 메타데이터에 한정되었다. 다음을 확인했다.

- S7-SPEC-003: evaluate stdout의 단일 JSON은 stderr `execution_result`와 정확히 일치해야 한다. 제품 `actual_model_calls`·`planned_conversations`의 null과 evaluator 호출 0을 유지한다. prepare-evaluation은 stdout 0바이트를 유지한다. 누락·변조·추가·중복 출력과 null의 잘못된 대체를 차단한다.
- S7-SPEC-004: proof와 row의 `call_counts_verified=true`, proof·row·observation의 필수 호출/재시도 네 값 0을 각각 확인한다. evaluator 호출 수 0과 evaluate의 저장 observation·영수증이 일치해야 한다. prepare-evaluation의 observation result는 null이며 영수증에 evaluator 호출 필드를 만들지 않는다. 소유 문맥·기대 exit 1·가상 fixture·새 grant 없음·불변 한계·금지 시도 없음·보호 읽기와 복원도 확인한다.
- cold collector도 완전한 관측과 evaluator 일치를 확인한 뒤에만 0을 기록한다. 미확인 값은 null을 유지한다. 새 이름 `task06-cold-g109-*` 여섯 형식은 보존 preload와 호환된다.
- helper 6개는 새 동결본의 정확한 지문으로 연결되었다. 고정 source/guard 경로와 한정된 새 fixture 디렉터리만 수집하며 원시 출력은 바꾸지 않는다.

독립 감사는 source 88개와 snapshot·629개 지문을 다시 대조했다. manifest 626개, 상대 import 1490개, computed import 16곳, module-relative URL 59곳(Worker 10곳), 선택 보조 코드 5개와 명시된 프로세스 경계 10곳을 확인했다. 모델 입력 생성 graph 69개에는 checker 기대값 import가 없었다. 원 source 80개 before 사본·외부 226개·보호 4개·C40 helper와 원 26개 사례·3회 반복·156개 순서를 유지한다. component의 false와 최종 source closure의 true, 정적 소스와 이후 proof/evidence/coordinates의 순환 없는 연결은 구분된다. 원래 12개 검토 항목의 정적 확인 범위는 `TASK07-SPEC-STATIC-REVIEW-v01.md`를 새 지문과 위 수정으로 갱신한 것이다.

집중 검사 GREEN006은 76/76·exit 0·source unchanged다. 저장된 원 cold 6개 출력은 새 출력/guard 검사에 통과했고 메모리 내 변조 186개를 거부했다. 이 결과는 `TASK07-saved-cold-output-v02/result.json`(SHA-256 `ae0486cb54ff5e22ee0b94b6e801e536e434b6ea859b0de2ec4206e9f4819ffb`, 1115바이트)에 연결된다. 이전 cold 재실행은 0이며, 집중 검사와 저장 출력 재검사를 새 최종 199/32/6에 합산하지 않는다.

기존 실제 비활성 준비 v04의 exit 1, 당시 완료된 final-002 결과, 원 raw, 발견 v01–v05와 이전 정적 판정은 그대로 보존한다. 이번 판정은 새 소스의 최종 검증을 허용한 것이며, 그 검증이나 준비가 완료됐다고 표시한 것이 아니다.

N 읽기 lease는 최종 증거 검토까지 유지한다. 최종 테스트가 의도된 byte drift를 수행하는 동안 live 소스 지문 재검사는 하지 않는다. 검토자는 제품·모델·probe·인증·grant 실행을 하지 않았다. 물리 symlink EPERM의 미검증 한계, `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, 자동 재시도 0은 그대로다.
