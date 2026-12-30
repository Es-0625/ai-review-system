**DONE — Task 1 구현 및 자체 검증 완료. 독립 명세·품질 검토는 아직 수행하지 않았다.**

새 적용본은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01`에만 만들었다. 아래 8개 파일이 현재 Task 1 소스 전부다. 향후 통합 파일이나 빈 스텁은 만들지 않았다.

| 파일 | 실제 구현 범위 |
|---|---|
| `policy/boundaries.json` | SB01–SB06 단일 정의 및 여섯 역할별 배치 |
| `policy/meaning-judgment-policy.json` | v03 J01–J09 JSON의 바이트 단위 원본 복사 |
| `policy/materials.mjs` | 고정 역할 목록, SB/J 렌더링, 원본 지문 검사, F01 envelope 생성·검사 |
| `profile.json` | Task 1 범위·불변 상태·결합 지문 규칙·검증 한계 |
| `base-pins.json` | 기존 attribution 정책·prompt-lock 및 구성원, J 정책, 스키마·stage·D07 출처, 승인 원장, 최종 C40 순수 도우미 등 31개 원본 지문 |
| `dependency-files.json` | 실제 사용하는 외부 원시 도우미, 원본 J 렌더러 비교, no-model preload의 3개 의존 지문 |
| `source-files.json` | 현재 Task 1 파일 목록과 지문. 자기 자신은 재귀 지문을 피하기 위해 목록에서 제외하고 import 시점 및 별도 검증 기록에서 고정 |
| `tests/policy.test.mjs` | 모델 없는 11개 로컬 검사 |

공개 API는 `roles`, `BOUNDARY_POLICY_VERSION`, `renderBoundaryPolicy`, `renderJudgmentPolicy`, `f01MeaningEnvelope`, `validatePolicySources`, `inspectPolicy`, `validateF01MeaningEnvelope`이다. `roles`는 고정 배열이며 알 수 없는 역할은 거부한다. 각 SB 렌더링에는 정확히 한 개의 경계 블록만 들어간다. J 렌더링은 기존 렌더러의 표식·scope·규칙과 일치한다.

F01 envelope는 기존 `{version, sha256, text}` 모양을 유지한다. 버전은 `M1-SEMANTIC-BOUNDARY-0.1`이며 지문 입력은 구분자를 추가하지 않은 `Buffer.concat([boundaryRaw, judgmentRaw])`이다. 본문은 F01 meaning용 SB 블록, 두 개의 줄바꿈, 원본 J 블록 순서다. 결합 SHA-256은 `4fcdd64f95b047c2046a1c9df0b809e183c27cbe0836940ceb84a78f08d54d2c`이다. J 복사본 SHA-256은 `4b0afdf3e62436bf3433957840556c2c2a60ef977c8b6781a95dc7312cc322a8`이다.

승인 원장은 비공개 출처로만 고정했다. 승인 범위는 과거 한정 판단 5개와 장래 규칙 1개이며 전체 승인으로 바꾸지 않았다. 모델용 SB에는 사례별 기대값·승인 답·인용 원문을 넣지 않았다. 원장의 긴 문자열을 모델용 정책과 비공개로 대조하는 검사도 통과했다. J 원문의 기존 미확정 범위 문장은 원본 그대로 보존했다.

로컬 기록은 모두 새 폴더로 보존했다. 원본 파일을 변조하지 않고 읽기 경계에서 바이트 변화만 모의하여 출처 변경 거부를 검사했다.

| 기록 | 실제 결과와 한계 |
|---|---|
| `local-checks/red-001/` | 종료 1. 구현 전 필수 파일/API 부재를 assertion으로 확인. 기능 회귀나 의미 정확성 실패의 증거는 아니다. stdout·stderr·실행 명령/결과를 보존했으며 당시 소스 별도 스냅샷은 없다. |
| `local-checks/green-001/` | 종료 0, 11/11 통과. 검사한 소스 스냅샷과 로그 보존. |
| `local-checks/green-002/` | 승인 원장 문자열 누출 대조를 추가한 최종 소스로 종료 0, 11/11 통과. 검사한 소스 스냅샷과 로그 보존. |

검사 범위는 역할·규칙 배치, 원본 J 바이트/렌더링 일치, 결합 지문과 본문 일치, 중복 블록·형식 오류·중복/누락 규칙·미등록 역할·출처 변화 거부, import 시 쓰기/모델/네트워크/프로세스 실행 부재, 기존 스키마·stage 출처 보존, 현재 파일 목록과 범위 불변 상태다. import 쓰기 검사는 주요 파일 변경 API를 차단했고 모델·프로세스·네트워크·인증 파일 접근은 기존 no-model preload로 차단했다. 자연어 분류기나 모델 출력 생성은 구현하지 않았다.

작업 폴더에서 재현하는 명령은 다음과 같다. 새 검사를 실행할 때에는 새 기록 폴더에 로그를 저장한다.

```powershell
node --import 'file:///<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs' 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/tests/policy.test.mjs'
```

원본 지문은 `TASK01-ORIGINAL-PINS-v01.json`, 최종 대조는 `TASK01-ORIGINAL-VERIFICATION-v01.json`에 기록했다. 31개 원본 모두 바이트 수와 SHA-256이 일치했다. 여기에는 변경 금지인 `PLAN-v01.md`, `SOURCE-MAP-v01.json`, `PLAN-REVIEW-v01.md`와 최종 C40 도우미가 포함된다. C39의 raw 응답·gold·제어·runtime은 읽거나 수정하지 않았다. C39에서는 허용된 승인 원장만 지문 처리하고 테스트 내부에서 비공개 대조했다.

이 결과는 Task 1의 구조·출처·제어 검사다. F01→N05 실행 경로 연결, 실제 전송, 요청 payload 보존의 통합 검사, 의미 정확성·반복 일관성 검증, 새 평가, 사용자 최종 확인은 아직 하지 않았다. 출력 필드·enum·스키마와 F01 `requirement_stage`를 변경하지 않았고 수용 기준을 완화하지 않았다. 실제 모델 호출 0, probe 0, 자동 재시도 0이며 `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다. 현재 inventory/provenance는 최종 wholeflow 의존 폐쇄를 주장하지 않는다.
