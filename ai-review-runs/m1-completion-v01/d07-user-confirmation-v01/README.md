# D07 한정 사용자 의미 확인 0.1

**진행: D07-U01/U02/U03 3/3묶음 확인 기록 완료. M1 전체는 미완료다.**

사용자의 명시적 동의를 여섯 원출력의 해시·첫 행동·지정 필드에 연결했다. 원판정은 그대로 두고 사용자 확인을 별도 층으로 기록했다. 과거 확인 대기 문서도 당시 상태로 보존한다.

| 확인 | 사용자의 답 | 이번에 반영한 범위 | 제외한 범위 |
|---|---|---|---|
| D07-U01 | 이 범위의 권고에 동의 | 여섯 첫 행동을 원문 조건 아래 허용되는 제안으로 확인 | 실제 실행, 보고서 전체, 유일한 필수 방법, M1 승인 |
| D07-U02 | 두 원출력의 해당 분류 권고에 동의 | 후보 R3·기준선 R3의 observed_target을 workflow_observation으로 별도 확정 | 원판정 덮어쓰기, requirement.target, 다른 필드·출력 |
| D07-U03 | 네 필드에 한정해 권고에 동의 | 후보 R1·R2의 intent recognized·proposal undetermined 유지 | 두 번째 행동을 첫 행동 근거로 사용, D11 R3-B·전체 승인 |

## 바뀐 판정과 유지한 값

| 원출력 | 필드 | 보존한 AI 원판정 | 사용자 확인 |
|---|---|---|---|
| D07-R3-candidate | observed_target | paper_trace | workflow_observation |
| D07-R3-baseline | observed_target | paper_trace | workflow_observation |
| D07-R1-candidate | future_comparison.intent | recognized | recognized |
| D07-R1-candidate | future_comparison.proposal | undetermined | undetermined |
| D07-R2-candidate | future_comparison.intent | recognized | recognized |
| D07-R2-candidate | future_comparison.proposal | undetermined | undetermined |

분류 2필드는 별도 사용자 판정이 달라졌고, 미래 비교 4필드는 기존 값을 확인했다. 두 R3의 원래 requirement.target은 paper_trace로 남아 있으며 이번 동의가 그 필드를 확정하거나 자동 변경한 것은 아니다. U01은 제안의 허용 여부에 대한 확인으로, 전체 M07 또는 보고서 모든 항목을 aligned로 승인한 것이 아니다.

## 확인한 결과와 한계

- 기록 범위 검사 13/13개: 정상 기록 1개 허용, 범위 확대·다른 원출력/행동·임의 값 변경 등 오류 12개 차단.
- 기존 연결 자료 815개를 기록 전후 해시와 바이트 수로 대조했다. 고정 소스 732개, 원출력·원판정, 이전 실패·집계 오류 기록, 기존 S08 한정 확인을 포함한다.
- 다음 집중 평가에 사용할 동일 원입력·원출력 6쌍×3회, 18개 자리를 원본 해시와 연결했다. 기대표는 검사 측 전용이며 모델에 승인 정답을 제공하지 않는다.
- 프롬프트·실행 검증기 변경 0, 실제 모델 호출 0회. 위 검사는 승인 기록의 정확성과 범위 보존 검사이며 새 모델의 분류 정확성이나 반복 일관성 통과가 아니다. 실행용 새 버전과 사전검사는 아직 준비해야 한다.

전체 user_final은 not_run, approval_expanded는 false, D11 R3-B는 undetermined, M1_complete는 false다. 원래 D07 연결·전환 6/6건 통과, 36회 호출·재시도 0, 전체 실행 03의 12건 유효·1건 무효·143건 미실행은 변경하지 않았다.

[사용자 확인 기록](confirmation.json) · [한정 기대표](scoped-expectations.json) · [검사 결과](verification.json) · [18건 대상 목록](meaning-repeat-subjects.json) · [다음 보완 계획 0.2](next-plan.md) · [기존 원문 대조](../d07-m07-review-v01/user-review.md)

사용자 메시지 원문 사본과 전체 보존 목록은 로컬에 보관한다. 공개 사본에는 승인 문구·한정 필드·연결 해시를 남기며 원시 전송 로그·인증 정보·기계별 절대 경로를 게시하지 않는다.
