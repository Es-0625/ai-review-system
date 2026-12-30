Task4의 저장 실행 대상 결합 오류를 보완했다. 최종 소스 전체 로컬 검사는 **97/97 통과, 실패·취소·누락 0, 종료 0, stderr 0바이트, 두 guard의 금지 작업 시도 0**이다. 현재 N 소스는 이 실행 이후 바꾸지 않았다. 독립 명세 재검토·품질 검토·부모의 저장 근거 확인은 별도 대기다.

이 문서는 [최초 구현 결과](TASK04-RESULT-v01.md)의 완료 판단을 갱신한다. [첫 명세 검토 NOT PASS](TASK04-SPEC-REVIEW-v01.md), 실패 재현 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-SPEC-REPRO-v01.json`), 최초 87/87·기존 RED/GREEN·모든 원 출력과 승인 기록은 그대로 보존했다. 87개 통과만으로 반복 회차의 정확한 대상 결합이 입증됐다고 볼 수 없었다.

확인된 문제는 정확한 P02 R1 기준선 입력·출력을 R2 또는 R3 slot으로 제시해도 비교 분모에 들어간다는 점이었다. 저장 turn의 활성 checkpoint는 `[after-A04]`인데 `[after-A03, after-A04]`도 허용됐다. 이는 대상 귀속 오류이며, 기존 `concrete_proposal`을 의미상 재판정한 결과가 아니다. 후속 대조에서 D16 R2의 정확한 N05 입력·출력·판정을 R1로 표시해도 보고서 관측으로 기록되는 관련 오류도 재현했다. 과거 한정 승인까지 이어지지는 않았지만 보고 대상 표기가 잘못될 수 있었다.

기준선에만 새 `checker/execution-binding.mjs`를 연결했다. 배치 보완 기록 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-LAYOUT-ADDENDUM-v01.md`)에 따라 Task3의 정확한 slot 소유 관계 확인 방식을 사용하는 작은 checker 어댑터다. 다음 저장 관계를 모두 검사한 뒤에만 실제 stage 필드를 읽는다.

1. 요청한 원 계획 slot의 `execution_directory/slot_id/conversation` 및 `transports` 아래에 실제 대화·factory 파일이 속하는지 확인한다. 실제 파일 경로를 해석하며 다른 위치의 복사본이나 단순 caller slot 주장은 대신 쓰지 않는다.
2. 대화의 ledger 사례와 원 사례의 ledger·schedule을 대조하고, 지정 outcome이 저장 turn 중 정확히 하나에 속하는지 확인한다. 요청 checkpoint 배열은 그 turn의 실제 활성 배열과 같아야 한다.
3. outcome의 정확한 입력·출력 참조와 transport bridge의 두 지문을 확인한다.
4. bridge wire와 일치하는 factory 행이 정확히 하나인지 확인한다. 그 행의 `baseline_generation`, arm, turn/index, 소유 디렉터리와 실제 wire를 대조한다.
5. wire의 입력·출력 및 호출 계수를 앞선 기록과 대조한다. live 기록은 원 하위 transport receipt까지 확인한다. 이는 과거 저장 증거를 읽는 작업이며 새 모델 호출·실행 권한을 만들지 않는다.

missing/stale/wrong-slot/wrong-active-checkpoint 상태는 이유와 함께 `not_evaluated`, `actual=null`, eligible denominator 0으로 남긴다. 잘못된 입력을 정상값으로 고치지 않는다. 검사에 소비한 참조는 `field_comparisons[].execution_binding.consumed_refs`로 반환한다. **과거 prompt를 새 정책으로 replay하지 않으며**, 소유 증거와 의미 승인·현재 실행 권한을 구분한다.

기준선의 실제 과거 양성 대조군도 유지했다. P02 R1의 `concrete_proposal`은 새 `idea`와 mismatch, P02 R2의 `idea`는 matched, X01 R1의 `idea`는 새 `concrete_proposal`과 mismatch다. 기존 합성 기준선의 올바른 분기 예시는 실제 저장된 이 대상들로 바꿔 검사했다. 새로 승인된 출력이나 가상 과거 승인을 만들지 않았다.

D16 보고서는 기존 N05 `request_identity.run_id`가 요청한 candidate slot과 같은지 먼저 확인한다. 다른 slot이면 첫 행동·미래 세 필드를 기록하지 않고 `d16_slot_identity_mismatch`로 제외한다. 정상 결합에서는 실제 첫 행동·M07·SB06 검토 기록과 세 값을 그대로 보존한다. 과거 승인 세 값을 복사하지 않는다.

후보 N05의 기존 run ID 결합과 F01의 meaning slot 결합, 원 comparator와 `explicit_field_comparisons`, 적용 기대 다섯 행, scoped confirmations 원장·정책·schema·원 사례는 변경하지 않았다. 새 enum 비교나 자연어 분류기는 추가하지 않았다. 다른 Task2/3 실행 동작도 그대로다.

| 보존한 보완 실행 | 결과 |
| --- | --- |
| `task04-fix-red-001` | 32개 중 기존 23 통과·새 9 실패, 종료 1. baseline repeat/checkpoint/증거 누락·변조와 consumed refs 회귀 |
| `task04-fix-red-002` | D16 오표기 회귀 추가 후 33개 중 23 통과·10 실패, 종료 1 |
| `task04-fix-green-001` | 좁은 보완 뒤 집중 33/33 통과 |
| `task04-fix-green-002` | 최종 목록·의존성까지 포함한 전체 **97/97** 통과 |

97개는 기존 87개에 새 회귀 10개를 더한 한 번의 전체 실행 수다. 여러 실행의 수를 합산하지 않는다. 명시 파일은 `tests/policy.test.mjs`, `tests/f01-binding.test.mjs`, `tests/prompt-wire.test.mjs`, `tests/expectations.test.mjs` 네 개이며 기존 no-model preload, `--test-isolation=none --test-reporter=tap`를 유지했다. 새로운 timeout·재시도·추가 broad run은 없다.

최종 원자료는 전체 실행 결과 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/local-checks/task04-fix-green-002/result.json`), 자체 검토 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-SELF-REVIEW-v02.json`), 최종 지문 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-PINS-v02.json`)에 연결했다. 두 guard는 같은 실행 data 폴더의 `task04-no-model-guard.json`과 마지막 `no-model-guard.json`이며 결과 JSON에 둘 다 descriptor가 있다.

현재 소스는 manifest 포함 **40개**, 외부 pin **134개**, 직접 외부 import 대상 **49개**다. 최초 Task4 39개에서 checker 어댑터 한 개를 추가했다. 바뀐 기존 파일은 checker 두 개·expectations 테스트·policy 테스트 목록·메타데이터 네 개로 정확히 8개다. policy 테스트에는 새 파일명만 추가했으며 이전 동작 assertion은 바꾸지 않았다. 정확한 diff는 `TASK04-fix-diffs-v01`과 자체 검토 JSON에 있다.

보완 전 소스 39개·외부 pin 102개·최초 인계 및 검토 문서 15개를 `TASK04-fix-before-v01`의 짧은 번호 경로에 보존했다. 실제 과거 기준선 근거 35행은 `TASK04-fix-evidence-001`에 별도 보존했다. 이전 원본 49·보호 4·Task3 원본 68·추가 원본 3 및 이전 snapshot도 재검사했다. 겹치는 그룹을 합산하지 않는다. 보호 네 파일과 applied/scoped JSON은 보완 전 바이트와 동일하다.

아래는 `<WORKSPACE>`에서 이미 실행한 전체 검사 명령이다. 같은 label은 덮어쓰지 않으며, 수정이나 구체적 우려가 없으면 동일 검사를 반복하지 않는다. 두 번째 명령은 저장 근거 보존 확인이다. 원래 부모 예약 `task04-green-004`는 여전히 미사용이다.

```powershell
python -X utf8 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-FIX-CHECK-v01.py' run task04-fix-green-002 all
python -X utf8 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK04-FIX-CHECK-v01.py' preserved
```

Task5에는 기존 API와 함께 **baseline review 대상의 `executionBinding`**을 제공해야 한다.

```javascript
executionBinding: {
  execution_directory,
  conversation_ref,
  factory_ref,
  outcome_ref
}
```

세 `*_ref`는 실제 저장된 파일의 경로·SHA-256·바이트 수 descriptor다. `execution_directory`는 해당 실제 실행의 evaluation root다. `checkpointIds`에는 누적 도착 이력 대신 대상 turn에 저장된 정확한 활성 집합을 전달한다. 단순 meaning 결과나 slot 문자열만으로 이 결합을 대신하지 않는다. Task5 최종 replay에서 반환된 `consumed_refs`까지 재확인해야 한다. 원 `slot.plan_ref`와 새 실제 실행 계획 지문, candidate N05 applied 대상과 과거 F01 historical 대상은 계속 구분한다. production controller/report 연결은 아직 하지 않았다.

저장 근거의 연결과 로컬 회귀 결과는 자연어 정확성·실제 반복 일관성·증거 작성자 인증을 입증하지 않는다. 모델·probe·network·Git·공개·설치·권한·live control 작업은 수행하지 않았다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
