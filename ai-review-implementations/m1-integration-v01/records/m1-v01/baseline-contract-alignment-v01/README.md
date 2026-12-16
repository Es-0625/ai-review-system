# Baseline contract alignment v01

구현 상태: **DONE_WITH_CONCERNS**. 일반 출력 계약을 새 자료로 명시하고 새 baseline v11의 실제 생성 경로에 연결했다. 원본 실패, 검증 규칙, 스키마, 의미 정책은 유지했다. 최종 로컬 검사 26/26, Node 실제 종료 코드 0이다. 실제 모델의 준수율·정확성 및 상위 controller 통합은 아직 검증하지 않았다.

이 폴더와 형제 `wholeflow-baseline-workflow-proposal-v11`만 새로 만들었다. 기존 파일을 고치거나 실제 평가를 재개하지 않았다. 새 모델 호출 0, 자동 재시도 0이며 설치·커밋·게시도 하지 않았다.

| 새 실행 파일 | 변경 내용 |
|---|---|
| `baseline-contract.txt` | B01–B06과 실제 호출되는 공통 검사 관계를 BC01–BC09로 명시. 사례별 답이 아닌 일반 계약이다. |
| `instructions.mjs` | 기존 prompt와 새 자료의 SHA-256를 확인하고 연결. 누락·내용 불일치는 모듈 읽기 단계에서 실패하여 생성에 도달하지 않는다. |
| `../wholeflow-baseline-workflow-proposal-v11/turn.mjs` | v10에서 prompt 원천 한 줄만 새 instructions import로 교체. 입력·스키마·validator·adapter·renderer·control·accounting·meaning provider 경로는 동일하다. |
| `../wholeflow-baseline-workflow-proposal-v11/reply.mjs` | v10 바이트 그대로 복사. 상대 import가 새 v11 turn에 연결된다. |
| `../wholeflow-baseline-workflow-proposal-v11/monitored-turn.mjs` | v10 바이트 그대로 복사. 모니터의 제어·중단·재시도 규칙을 바꾸지 않았다. |

추가 파일은 원본 해시 동결·재현·독립 가상 시험·실행 기록·검토 인계용이다. 정확한 파일별 SHA-256와 목록은 `changed-files.json`, 원본 43개 의존 파일과 입력·출력·지시문·저장된 실제 경계 사례는 `frozen-inputs.json`에 있다. 검사별 연결표는 `traceability.md`를 참조한다.

원본 `D09-R1-baseline`은 변경 없는 `validateBaseline({inputBytes,outputBytes})`로 한 번 재현했고 B01–B03 통과, 다음 세 오류가 원본과 정확히 같았다.

- B04: `SUM-0004: inference/proposal needs reasoning`
- B05: `request_coverage: must cover exactly the required SUM set once each.`
- B06: `next_actions: first kind does not match disposition.`

원응답 SHA-256는 `0f28e184c8ea0f931ef7ebcf5cf71d841e0b6e862f9371703746ecabb3da07e7`, 길이는 16970 bytes다. meaning은 not_run이고 원본 실패를 통과로 바꾸지 않았다. 기존 전체 실행 상태는 valid17 / invalid1 / unavailable0 / not_run138, 모델 호출85에서 그대로 멈춰 있다. driver의 unavailable은 전체 실행 미완료 assertion의 결과로서 이 모델 전송의 unavailable을 뜻하지 않는다.

| 보존된 로컬 실행 | 결과 | 실제 종료 |
|---|---|---:|
| `attempts/freeze-v01` | 원본 43개 의존 파일, 원본7개, 기존 실제 경계4개 해시 동결 | 0 |
| `attempts/reproduce-v01` | 변경 없는 validator 1회로 원본 세 오류 재현 | 0 |
| `attempts/red-v01` | v10 실제 adapter 전달문에 새 계약이 없음을 잡은 의도된 0/1 통과 | 1 |
| `attempts/wiring-v01` | 새 자료 및 v11 파일 생성 | 0 |
| `attempts/green-v01` | 25/26. 테스트가 기존 지시문 마지막 도구 비활성화 문장까지 JSON으로 읽은 파서 오류 | 1 |
| `attempts/green-v02` | 테스트 파서의 읽기 범위만 수정 후 26/26 통과 | 0 |

모든 stdout TAP, stderr, 종료 코드, 실행 시각을 별도 폴더에 남겼다. 실패한 시험 소스도 해당 실패 폴더에 보존했다. 독립 가상 입력·정상 출력·각각 한 오류만 넣은 세 출력과 검사 기록은 원본 실험 자료와 별도다. 기존 실제 생성의 review(D01), clarifying(D02), on_hold(D05), out_of_scope(D06) 출력도 해시 그대로 검증기 통과를 유지했다. 이는 당시 의미 판정이나 사용자 확정을 새로 수행했다는 뜻이 아니다.

시험은 새 `runBaselineTurn`와 기존 receipt-bound adapter를 직접 실행하여 transport에 전달된 system 지시문·스키마·정확한 입력을 캡처했다. 원본 지시문과 새 계약의 연결, 입력·스키마 보존, 거부 후 raw 보존, 의미 호출 전 차단, 의미 절차 미실시/불가 상태 보존, 제어 pause, 전송 실패의 호출 집계 및 자동 재시도0을 확인했다. 신호 조합8개, hold와 needs_evidence의 두 허용 첫 행동, ID·출처·coverage·기준 역참조·과제 순환·분기·추가 승인 필드 경계도 검사했다. 새 instructions의 누락·잘못된 자료·잘못된 원본 prompt는 복제된 독립 로더 환경에서 실패했다.

추가 검증이 필요하면 이 폴더에서 기존 attempt와 겹치지 않는 새 label로 다음 로컬 명령을 사용한다. Node만 사용하며 모델·외부 전송은 없다. `freeze-originals.mjs`, `reproduce-original.mjs`, `create-wiring.mjs`는 이미 생성한 동결 기록을 덮어쓰지 않으므로 다시 실행할 초기화 명령이 아니다.

```powershell
node record-command.mjs review-v01 --test --test-reporter=tap contract.test.mjs
```

미검증 범위는 실제 모델 생성 품질·계약 준수율, v11의 전체 controller/entrypoint 통합, 신규 전체 평가와 의미 결과다. 프롬프트를 명확히 한 것만으로 오류율 개선을 주장하지 않는다. 상위 작업자가 사양 검토와 품질 검토를 마친 뒤 별도 버전에서 통합·실행 여부를 처리한다.

상위 작업자가 알려 준 통합 의존성 조건: 현재 wholeflow `dependencies.py`는 new URL/readText/read의 리터럴 경로만 찾으므로 새 `readBound` 호출의 텍스트 파일을 자동 포함하지 못한다. 다음 통합에서는 `baseline-contract-alignment-v01/baseline-contract.txt`와 `wholeflow-baseline-proposal-v02/baseline-prompt.txt`를 명시적으로 동결 의존성에 포함해야 한다. 이 작업에서는 통합 도구를 수정하지 않았다. 두 해시는 `wiring-manifest.json`과 `result.json`에 있다.

기존 의미·승인 경계는 유지한다. POL05-R1-U01은 이전 D07-R1-candidate의 proposal에 대한 policy0.5 not_explicit 확인으로만 남긴다. 이전 U03 undetermined, 24/27과 추가 불일치3개, historical D11 R3-B undetermined, 전역 user_final=not_run, approval_expanded=false, M1_complete=false를 변경하지 않았다. D02 기대값/원문 의미 확인은 상위 작업의 별도 범위이며 여기서 fixture·expectation·F01·출력을 고치지 않았다.
