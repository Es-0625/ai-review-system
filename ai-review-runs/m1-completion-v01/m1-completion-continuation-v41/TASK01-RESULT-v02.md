**DONE — 보강된 Task 1 구현 및 자체 검증 완료. 독립 명세·품질 검토 전 상태다.**

이 파일은 `TASK01-RESULT-v01.md` 이후 확인된 역할별 J 공유 범위를 반영한 현재 결과다. v01과 이전 검사·실패 기록은 그대로 보존했다.

새 적용본은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`이며 실제 소스는 다음 8개다. 향후 Task 2–7의 파일이나 빈 스텁은 만들지 않았다.

| 파일 | 실제 범위 |
|---|---|
| `policy/boundaries.json` | SB01–SB06 단일 정의와 여섯 역할 배치 |
| `policy/meaning-judgment-policy.json` | v03 J01–J09 JSON 원본의 정확한 바이트 복사 |
| `policy/materials.mjs` | 역할별 SB/J 렌더링·결합, 출처 검사, F01 envelope 및 binding 검사 |
| `profile.json` | Task 1 범위, 불변 상태, 결합 지문·역할 선택의 고정 방법, 검증 한계 |
| `base-pins.json` | attribution 원 정책·prompt-lock 구성원, J 정책, schema/stage/D07 출처, 승인 원장, 최종 C40 도우미 등을 포함한 비공개 원본 32개 지문 |
| `dependency-files.json` | 실제 Task 1 외부 import/preload 3개 지문 |
| `source-files.json` | 현재 Task 1의 정확한 파일 목록. 자기 지문은 import 시점과 별도 검증 기록에서 고정 |
| `tests/policy.test.mjs` | 모델 없는 로컬 검사 13개 |

공개 API는 `roles`, `BOUNDARY_POLICY_VERSION`, `renderBoundaryPolicy(role)`, `renderJudgmentPolicy(role)`, `renderRolePolicy(role)`, `f01MeaningEnvelope()`, `validatePolicySources(...)`, `inspectPolicy()`, `validateF01MeaningEnvelope(...)`이다.

| 역할 | SB 규칙 | J 규칙 |
|---|---|---|
| `f01_generation` | SB01·SB02·SB05 | 없음 |
| `f01_meaning` | SB01·SB02·SB05 | J01–J09 전체 |
| `n05_generation` | SB01–SB04 | 없음 |
| `n05_meaning` | SB01–SB04·SB06 | J01–J05·J08–J09 |
| `baseline_generation` | SB01–SB05 | 없음 |
| `baseline_meaning` | SB01–SB06 | J01–J05·J08–J09 |

역할 목록은 고정 배열이다. `renderBoundaryPolicy`와 `renderRolePolicy`는 미등록 역할을 거부하고 `renderJudgmentPolicy`는 생성 역할도 거부한다. 결합 렌더러는 의미 역할에만 J 블록을 정확히 한 번 추가한다. F01 J 렌더링은 원본 렌더러와 동일한 표식·scope·9개 규칙을 쓴다. N05·baseline의 공통 J 본문은 같은 JSON에서 선택하며 별도 문구로 다시 작성하지 않는다. `inspectPolicy()`는 선택된 ID 목록과 선택 코드를 담은 renderer descriptor를 함께 반환하여 후속 binding에 사용할 수 있게 한다.

F01 envelope는 기존 `{version, sha256, text}` 모양을 유지하며 `text=renderRolePolicy('f01_meaning')`이다. 지문은 구분자 없이 원 바이트를 경계 JSON, J JSON 순으로 결합한 `Buffer.concat([boundaryRaw, judgmentRaw])`에 대한 SHA-256이다. 결합 지문은 `4fcdd64f95b047c2046a1c9df0b809e183c27cbe0836940ceb84a78f08d54d2c`, J 복사본 지문은 `4b0afdf3e62436bf3433957840556c2c2a60ef977c8b6781a95dc7312cc322a8`이다. 새 API로 역할 선택을 보강해도 F01 envelope의 정책 원바이트와 본문은 변경되지 않았다.

승인 원장은 비공개 출처다. 과거 한정 판단 5개와 장래 규칙 1개를 전체 승인으로 바꾸지 않았다. 사례 ID·승인 답·인용 원문을 새 SB에 넣지 않았으며, 원장의 긴 문자열이 역할별 모델용 정책으로 복사되지 않았음을 비공개 비교로 확인했다. J JSON의 기존 미확정 범위 문구는 원본 그대로다.

| 보존된 로컬 기록 | 실제 결과 |
|---|---|
| `local-checks/red-001/` | 종료 1. 구현 전 필수 파일/API 부재 assertion. 기능 또는 의미 정확성 회귀 증거가 아니다. 당시 별도 소스 스냅샷은 없다. |
| `local-checks/green-001/` | 종료 0, 11/11 통과. 당시 소스 스냅샷 보존. |
| `local-checks/green-002/` | 종료 0, 11/11 통과. 승인 원장 문자열 대조를 추가한 당시 소스 스냅샷 보존. |
| `local-checks/red-002/` | 종료 1, 10/13 통과·3개 실패. 역할별 선택 시험이 N05/baseline에 불필요한 J06/J07이 포함됨을 확인했고 결합 renderer 부재도 확인했다. 실패 당시 소스 스냅샷 보존. |
| `local-checks/green-003/` | **최종 종료 0, 13/13 통과.** 역할별 J 선택·결합·출처 고정까지 확인한 소스 스냅샷 보존. |

각 폴더에는 stdout·stderr·명령/종료 결과가 있다. 검사 범위는 역할/규칙 배치, 원본 J 바이트·렌더링 일치, 공통 J 선택과 renderer 출처, envelope 원바이트·본문 일치, 중복 블록·형식 오류·중복/누락 규칙·미등록 역할·출처 변경 거부, import의 주요 파일 쓰기 API 차단, 원본 schema/stage 보존, 정책 누출 대조, 실제 현재 inventory 및 불변 상태다. 원본 파일을 변조하지 않고 읽기 경계의 바이트 변화만 모의해 출처 변경 거부를 검사했다. 모델·프로세스·네트워크·인증 파일 접근은 기존 no-model preload로 차단했고 금지 작업 시도는 없었다.

작업 폴더에서 재현하는 명령이다. 다음 실행 로그도 새로운 기록 폴더에 보존해야 한다.

```powershell
node --import 'file:///<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/policy.test.mjs'
```

처음 원본 31개는 `TASK01-ORIGINAL-PINS-v01.json`, 역할 공유 보강 때 확인한 원 baselineInstructions 출처는 `TASK01-ADDITIONAL-ORIGINAL-PINS-v01.json`에 기록했다. 최종 `TASK01-ORIGINAL-VERIFICATION-v02.json`에서 32개 모두 바이트 수와 SHA-256 일치를 확인했다. 변경 금지인 `PLAN-v01.md`, `SOURCE-MAP-v01.json`, `PLAN-REVIEW-v01.md` 및 최종 C40 도우미도 동일하다. 현재 source manifest 지문은 `8a345ebd24c3dc83b2801ba4a5df7b37a067211597dba610d9441da35a8caee5`이다.

**baseline 통합 한계:** 기존 `d07-meaning-policy-v05/materials.mjs`의 `baselineInstructions`가 실제 기준이다. baseline의 understanding 판단과 review 내부의 N05 M01–M08 판단은 구분된다. 최종 반환은 전체 `M1-BASELINE-MEANING-0.1`이고 N05 verdicts·m07_assessment는 review 내부에만 있다. 이번 공통 J scope를 baseline 전체 반환을 8행으로 제한하는 뜻으로 사용하면 안 된다. Task 1은 원 payload/schema를 바꾸지 않았으며, Task 3에서 원 baselineInstructions 및 실제 schema/요청과 결합할 때 이 분리가 유지되는지 별도 통합 검증해야 한다. 현재 검사 통과는 그 실제 연결이나 모델의 해석까지 검증한 결과가 아니다.

C39의 raw 응답·gold·제어·runtime은 읽거나 수정하지 않았다. 허용된 승인 원장만 지문 처리 및 테스트 내부 비공개 비교에 사용했다. 현재 실행에는 개입하지 않았다.

미실시 범위는 F01→N05 실제 연결, 전송·요청 payload의 통합 검사, 자연어 의미 정확성·반복 일관성 검증, 새 평가, 사용자 최종 확인이다. 모델 출력·자동 자연어 분류기·수용 기준 완화는 만들지 않았다. 출력 필드·enum·schema와 F01 `requirement_stage`는 원본 그대로다. 모델 호출 0, probe 0, 자동 재시도 0이며 `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다. inventory/provenance는 Task 1만 다루며 최종 wholeflow 의존 폐쇄나 M1 완료를 주장하지 않는다.
