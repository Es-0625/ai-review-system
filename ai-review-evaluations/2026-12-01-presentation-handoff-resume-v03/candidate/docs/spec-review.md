# D08 근거 분류 명확화 명세 검토

**판정: PASS — 검토 범위에서 차단할 명세 불일치 없음.**

2026-11-27 · Asia/Seoul. 후보 `N02-F01-0.2`, 프롬프트 `F01-PROMPT-0.3.1`, 입출력 규약 `F01-CONTRACT-0.3`. 비교 기준은 보존한 `../2026-11-26-n02-f01-v01`이며 Git 작업 없이 파일 내용·SHA-256·검사 결과를 대조했다. 이 보고서는 프롬프트·기준 문서·개발 경계 시험의 명세 적합성 검토다. 새 프롬프트의 실제 모델 성능이나 전체 사용자 작업 완료를 판정하지 않는다.

## 명세 대응

| 요구사항 | 확인한 구현·문서 | 판정 |
|---|---|---|
| 후보·프롬프트를 개정하고 wire 규약 유지 | [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 4–5, 24행; [evidence-cases.json](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/fixtures/evidence-cases.json)의 버전 필드. `src/contract.mjs`는 이전 파일과 바이트 동일 | PASS |
| `user_explicit.refs` 최소 1개이며 모두 직접 사용자 발언 | [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 81행; [README.md](../../../../PUBLICATION.md#omitted-evidence) 177행; `src/contract.mjs:82`, `:206`, `:207`. 사용자 Ref가 하나 있어도 문서·AI 발언 혼합을 허용하지 않으며 여러 직접 사용자 Ref는 허용 | PASS |
| 사용자 정책과 문서 설명을 별도 항목으로 보존 | [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 82행; [examples.md](../../../../PUBLICATION.md#omitted-evidence) 2037행 이후; P03의 G002는 직접 사용자 정책, G009는 문서 설명인 `provided_claim`. 이전 출력에서 그 배경 항목 외 필드를 유지 | PASS |
| `user_confirmed.refs`는 관련 출처 혼합 가능, 직접 확인 근거는 모두 유효한 사용자 확인 | [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 83–86행; [evidence-basis-rules.md](evidence-basis-rules.md) 12, 18행; P05의 첨부 조건 채택 발언과 P06의 특정 목표 채택 발언을 직접 읽음. `confirmation_refs`의 비어 있음·출처 혼합을 N05–N07에서 거부 | PASS |
| 확인을 만들거나 단순 사용자 재서술에 재확인을 강요하지 않음 | [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 84–85행은 단순 첨부·침묵·불명확한 반응의 확대 및 검사 통과용 재분류를 금지하고 사용자 재서술의 새 확인을 요구하지 않음 | PASS |
| `provided_claim`은 사용자 목표·승인·실행 권한을 확정하지 않음 | [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 87행; [evidence-basis-rules.md](evidence-basis-rules.md) 13, 16–20행. P04는 문서 배경만 추가하고 사용자 목표·권한은 직접 사용자 근거에 둠 | PASS |
| V02의 참조 존재와 V03의 근거 분류를 구분 | [README.md](../../../../PUBLICATION.md#omitted-evidence) 301–302, 321행; `src/contract.mjs:192`, `:205`. N08은 V02만 실패하고 V03은 통과하며 채택은 차단 | PASS |
| 자동 구조 통과와 의미 검토를 구분 | [evidence-basis-rules.md](evidence-basis-rules.md) 20, 37, 69–73행; 모든 직접 검증 및 저장된 workflow 모델 보고서의 `semantic.status=not_run` | PASS |
| 고정 프롬프트에 개발 사례 정답·기존 출력·답변 원장 없음 | 고정 `text` 블록을 따로 추출해 확인. D08/D12 식별자·정답·답변 원장이 없고 일반 U101/D101·U102/D102 예만 있음. 버전 문장과 근거 설명 부분만 되돌리면 이전 고정 본문과 정확히 일치 | PASS |
| 나머지 품질·질문·의존·제어·시간·예산 규칙 및 실행 소스 보존 | 이전 `src` 4개, `transport` 8개, 기존 `tests` 4개 총 16개 모두 바이트 동일. 고정 프롬프트의 나머지 부분 동일. 문서의 부수 변경은 개정 상태 설명과 실제 위치에 맞춘 링크 | PASS |

## 경계 사례의 독립 확인

검토자가 파일 쓰기 없이 기존 `validateModelOutput`을 14개 입력·출력에 직접 실행했다. 각 사례의 전체 자동 결과, 실패 검사 ID, V02, V03, 의미 상태를 기대값과 비교하여 **14/14 일치**했다. 동일 사례의 저장된 workflow 모델 보고서, 원본 해시, 채택 기록 유무, 전달·사용량 기록도 별도로 읽어 확인했다.

| 사례 | 실제 검사 대상 | V02 | V03 | 저장된 채택·후속 전달 가능 여부 |
|---|---|---|---|---|
| P01 | 직접 사용자 Ref 하나 | passed | passed | 채택, 내부 전달 가능 |
| P02 | 서로 다른 직접 사용자 Ref 여러 개 | passed | passed | 채택, 내부 전달 가능 |
| P03 | 과거 D08의 사용자 정책·문서 설명을 분리한 새 파생 출력 | passed | passed | 채택, 내부 전달 가능 |
| P04 | 문서 배경의 `provided_claim` | passed | passed | 채택, 내부 전달 가능 |
| P05 | 과거 실제 D12 입력·출력의 정확한 바이트 | passed | passed | 채택, 내부 전달 가능 |
| P06 | 사용자·문서 혼합 refs와 직접 사용자 확인 | passed | passed | 채택, 내부 전달 가능 |
| N01 | 과거 실제 D08 혼합 `user_explicit.refs` 원출력 | passed | failed | 미채택, 전달 불가 |
| N02 | 문서 전용 `user_explicit.refs` | passed | failed | 미채택, 전달 불가 |
| N03 | 사용자·AI 발언 혼합 `user_explicit.refs` | passed | failed | 미채택, 전달 불가 |
| N04 | 빈 `user_explicit.refs` | passed | failed | 미채택, 전달 불가 |
| N05 | 빈 `user_confirmed.confirmation_refs` 배열 | passed | failed | 미채택, 전달 불가 |
| N06 | 사용자·문서 혼합 확인 Ref | passed | failed | 미채택, 전달 불가 |
| N07 | 문서 전용 확인 Ref | passed | failed | 미채택, 전달 불가 |
| N08 | refs의 Source 없음, 직접 사용자 확인 Ref 유효 | failed | passed | 미채택, 전달 불가 |

N01–N07의 실패 ID는 V03 하나, N08은 V02 하나다. N05는 필수 키를 생략하지 않고 빈 배열로 두므로 V01 대신 요청된 V03 경계를 시험한다. 정상 사례의 내부 `handoff.eligible=true`는 실제 후속 전달을 뜻하지 않는다. 14개 모두 질문 전달 기록이 비어 있으며 실제 모델 호출·실제 사용자 전달·실제 후속 전달은 0이다. 토큰·비용은 미관측 `null`로 유지한다.

## 실행·기록 증거

- [evidence-fixtures.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-fixtures.mjs) 42–94행은 실제 검증기, `createWorkflow`, `ArtifactStore`를 사용한다. 어댑터만 고정 응답을 반환하며 외부 호출 경로를 사용하지 않는다. 독립 runtime 상수의 출처는 `evidence-cases.json.runtime_fixture`다.
- 같은 파일 97–139행은 직접 검증 결과와 workflow 결과를 함께 검사한다. 오류에서는 안내용 보고서와 실패한 `modelReport`를 구분하고 채택 기록 부재·이전 채택 없음·전달 차단을 확인한다.
- [저장된 경계 기록](../../../../PUBLICATION.md#omitted-evidence)의 289개 기록 파일에 대해 검토자가 바이트 수와 SHA-256을 다시 계산했다. 불일치 0개. 14개 모델 보고서의 입력·출력 해시, 채택 및 전달 가능 여부, 빈 전달 목록, 의미 상태와 사용량도 일치했다.
- [전체 회귀 TAP](../../../../PUBLICATION.md#omitted-evidence)은 기존 86개와 추가 16개, 총 102개 통과·실패 0을 기록한다. 검토자는 이 회귀 묶음을 다시 실행하지 않았으며 이를 새 회귀 실행 결과라고 표시하지 않는다. 검토 중 새로 실행한 범위는 쓰기 없는 14개 직접 검증이다.
- 덮어쓰기 방지는 [evidence-fixtures.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-fixtures.mjs) 151–155행에서 기존 경로에 대한 배타적 `mkdirSync`를 기록 시작 전에 수행한다. [evidence-basis.test.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-basis.test.mjs) 58–65행 및 해당 TAP은 기존 디렉터리에서 `EEXIST`, 기존 바이트와 파일 목록 보존을 확인한다. 검토자는 별도 기록 디렉터리를 만들지 않았다.
- [원본 보존 목록](../../../../PUBLICATION.md#omitted-evidence)의 1,064개 파일을 실제 경로에서 다시 해시하여 전부 일치했다. 새 legacy fixture 4개는 이전 실행의 `transport-T001/{input,output}.raw.json`과 해시가 일치한다. P03은 별도 파생 기대값이며 과거 D08 원출력을 수정하지 않았다.

## 검토한 파일 지문

| 파일 | SHA-256 |
|---|---|
| `basis/f01-contract-v03/README.md` | `4d220445612829850d4444d300ed619816359ea4900479000494759c25ef11ca` |
| `basis/f01-contract-v03/prompts.md` | `a5195b2e80e81008d2f032643a0088303eeea2220f4af94f3aab443199ad5651` |
| `basis/f01-contract-v03/examples.md` | `9355aad7bb7a1bd43feaf1260d7fe0c54b3a1882d61608c2823845f1d9790671` |
| `docs/evidence-basis-rules.md` | `28990af93be67176377402692331cfe097191b5df600596e0955cd788f4c3401` |
| `fixtures/evidence-cases.json` | `58fc14ad9bdaadc769ac03eca782016f341a0718b07043c186149e84e84bc050` |
| `tests/evidence-basis.test.mjs` | `67e0bf0cfebdeb34c93a095f99bd12fb6c05573ec068411045a7d3e08bcf6f67` |
| `tests/evidence-fixtures.mjs` | `381be74ee53b82120b3ef76fc4f2574dea5cee7ed65bbecddaf7bf2e52a8a760` |
| `tests/record-evidence-cases.mjs` | `e7e1b2ab32d373ca258a357575e10004c918ddcb49af24d107b6ed8c16dca934` |

## 문제와 남은 범위

Critical·Important 명세 불일치를 발견하지 않았다. 검토 범위에 별도 수정을 요구하는 Minor 항목도 없다.

실제 D08/D12 각 1회 관측, 후보 동결, 최종 결과·의미 대조·잔여 작업 문서는 담당 에이전트의 다음 단계이며 이 검토에서 아직 수행하지 않았다. 검토 시점에 해당 결과 파일이 없는 것은 이 단계의 결함으로 처리하지 않는다. 합성 경계 통과는 새 프롬프트의 모델 준수, 반복 일관성 또는 사용자 최종 의미 확인을 입증하지 않는다. 새 의미 판별기·자동 복구·재시도·스키마 변경은 이번 요청 범위에 추가하지 않는다.

검토자는 이 보고서 외 파일을 변경하지 않았고 설치·Git 작업·실제 모델 호출을 하지 않았다.
