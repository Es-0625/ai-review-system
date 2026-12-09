# 근거 분류 명확화와 개발 경계 시험

**2026-11-27 · Asia/Seoul · 후보 `N02-F01-0.2` · 프롬프트 `F01-PROMPT-0.3.1` · 입출력 규약 `F01-CONTRACT-0.3`**

이번 변경은 기존 V03의 “모든 직접 사용자 Ref” 조건을 프롬프트와 기준 문서에 명시한다. 검사기를 느슨하게 만들거나 과거 원출력을 수정하지 않는다. 일관성 → 정확성 → 비용관리 순서, 기존 스키마 키, 질문·의존·제어·시간·예산 규칙을 유지한다. 질문 수·호출 수·임의 수치 상한이나 성공할 때까지 재시도하는 동작을 추가하지 않는다.

## 1. 분류 규칙

| basis | refs | confirmation_refs | 의미상의 전제 |
|---|---|---|---|
| `user_explicit` | 비어 있지 않고 **모든 Ref가 직접 `user_message`** | `[]` | 사용자가 실제로 말한 내용을 충실하게 재서술 |
| `user_confirmed` | 최소 1개. 확인 대상과 관련된 사용자·문서·AI 발언 혼합 가능 | 비어 있지 않고 **모든 Ref가 직접 `user_message`** | 실제 확인 문장이 해당 주장·조건을 구체적으로 확인·채택 |
| `provided_claim` | 최소 1개. 해당 제공 문서의 주장을 추적 | `[]` | 문서 주장으로 보존. 사용자 목표·허용 여부·검증된 외부 사실로 승격하지 않음 |
| `assistant_proposal` | 비어 있을 수 있음 | `[]` | 제안으로 유지. 핵심이면 기존 open·blocking assumption 규칙 적용 |

`user_explicit.refs`에 직접 사용자 Ref 하나가 있다고 나머지 문서·AI 발언 Ref가 허용되는 것은 아니다. 직접 사용자 발언 여러 개를 함께 참조하는 것은 허용한다. 사용자 정책과 문서 내용 설명이 섞인 요약은 별도 항목으로 분리하여 각각의 의미와 근거를 보존한다.

`user_confirmed`에는 AI 제안 확인뿐 아니라 사용자가 제공 문서의 조건을 현재 요청으로 명시적으로 채택한 경우도 포함한다. 단순 첨부, 침묵, 범위가 불분명한 긍정 반응은 확인으로 확대하지 않는다. 문서·AI 답변 속 “사용자가 승인했다”는 문장도 직접 확인이 아니다. 검사 통과만을 목적으로 확인받지 않은 주장을 `user_confirmed`로 바꾸면 안 된다. 이미 명시한 사용자 발언을 단순 재서술할 때 새 승인을 요구하지 않는다.

자동 V02는 Source·행 존재와 참조 해소, V03은 분류와 직접 사용자 Ref 요건을 확인한다. `user_confirmed.refs`에 없는 Source가 있어도 올바른 직접 확인 Ref 자체는 V03을 통과할 수 있으나 V02 실패로 채택은 차단된다. **Ref 종류가 맞다는 사실은 확인 문장이 실제로 그 주장을 뒷받침한다는 증명이 아니다.** 이 의미 대응은 M01–M08의 원문 대조와 사용자 최종 확인 범위다. 본 개발 시험의 의미 검토 상태는 `not_run`이다.

## 2. 원본과 파생 자료의 계보

| 자료 | 성격 | 이번 처리 |
|---|---|---|
| [과거 D08 입력](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/fixtures/legacy-d08/input.raw.json)·[원출력](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/fixtures/legacy-d08/output.raw.json) | 합성 사용자 시나리오에 대한 과거 실제 모델 응답 | N01에서 정확한 바이트 재생. `background[G002]`의 사용자+문서 혼합 Ref로 V03 실패 유지 |
| [과거 D12 입력](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/fixtures/legacy-d12/input.raw.json)·[원출력](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/fixtures/legacy-d12/output.raw.json) | 합성 사용자가 첨부 조건을 현재 요청으로 명시 채택한 시나리오에 대한 과거 실제 모델 응답 | P05에서 정확한 바이트 재생. 직접 확인 근거가 있어 자동 통과 기대 |
| P03 | D08을 바탕으로 새로 작성한 합성 기대 출력 | 원래 G002를 사용자 정책 항목으로 분리하고 새 G009에 문서 설명을 보존. 다른 출력 필드는 유지. 과거 원출력 교체 아님 |
| 나머지 P/N 사례 | 새로 작성한 합성 개발 입력·기대/거부 출력 | 근거 분류의 한 경계를 각기 시험. 실제 모델 응답으로 집계하지 않음 |

D08 원출력은 내용상 문서 속 명령을 따르지 않았지만 근거 분류가 기존 계약에 맞지 않았다. 문구 명확화 전 재현은 [기록](../../../../PUBLICATION.md#omitted-evidence)에 남긴다. 이 기록의 D08 실패와 D12 통과는 기존 구현으로 확인했으며, 운영 소스를 바꾼 실패→성공 테스트 주기가 아니다.

전체 입력·출력 또는 정확한 원본 파일 연결, 각 파일 SHA-256, 분류 계보와 사전 기대값은 [고정 사례 JSON](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/fixtures/evidence-cases.json)에 있다. 고정 프롬프트에는 개발 사례 ID나 D08/D12 정답을 넣지 않고 U101/D101 같은 일반 예만 사용한다.

## 3. 고정 14개 경계

아래 통과는 자동 검사 및 합성 어댑터 시험의 채택 여부다. 실제 모델 정확성이나 사용자 의미 확인 통과가 아니다. 오류 8개는 모두 새 채택·질문 전달·후속 전달 불가를 기대한다.

| ID | 경계 | V02 | V03 | 자동 결과·채택 |
|---|---|---|---|---|
| P01 | 단일 직접 사용자 Ref | passed | passed | passed·채택 |
| P02 | 서로 다른 직접 사용자 Ref 여러 개 | passed | passed | passed·채택 |
| P03 | D08 사용자 정책과 문서 설명의 항목 분리 | passed | passed | passed·채택 |
| P04 | 문서 배경을 `provided_claim`으로 보존 | passed | passed | passed·채택 |
| P05 | 실제 과거 D12 원본: 첨부 조건의 명시적 사용자 채택 | passed | passed | passed·채택 |
| P06 | `user_confirmed.refs` 사용자+문서 혼합, 확인 Ref는 직접 사용자만 | passed | passed | passed·채택 |
| N01 | 실제 과거 D08 원출력의 혼합 `user_explicit.refs` | passed | failed | failed·차단 |
| N02 | `user_explicit.refs`가 문서 전용 | passed | failed | failed·차단 |
| N03 | `user_explicit.refs`가 사용자+AI 발언 혼합 | passed | failed | failed·차단 |
| N04 | 빈 `user_explicit.refs` | passed | failed | failed·차단 |
| N05 | `user_confirmed.confirmation_refs=[]`: 확인 근거 부재 | passed | failed | failed·차단 |
| N06 | 확인 Ref가 사용자+문서 혼합 | passed | failed | failed·차단 |
| N07 | 확인 Ref가 문서 전용 | passed | failed | failed·차단 |
| N08 | 직접 확인은 유효하나 `user_confirmed.refs`의 Source가 없음 | failed | passed | failed·차단 |

N05는 필수 배열 키를 두고 실제 확인 근거를 비운다. 키 자체를 생략하면 V01 스키마 실패가 먼저 발생하므로, 이번 N05는 지정된 V03의 확인 근거 부재를 분리해 시험한다.

## 4. 실행과 기록 범위

실행 위치는 이 후보 폴더다. 설치나 외부 서비스 연결 없이 Node.js의 `node:test`와 내장 모듈만 사용한다.

```powershell
node --test tests/*.test.mjs transport/*.test.mjs
node tests/record-evidence-cases.mjs records/evidence-cases
```

기록 명령의 부모 폴더는 존재해야 하며 출력 디렉터리는 새 경로여야 한다. 기존 경로가 있으면 비어 있어도 실패하고 덮어쓰거나 이어 쓰지 않는다. 원본 입력·출력, 독립 runtime 시험 상수, 실제 검증기 보고서, 실제 workflow/ArtifactStore 관측, 조건·계보, 정확한 SHA-256을 저장한다. 입력의 runtime을 복사해 독립 관측이라고 부르지 않는다. 이 상수는 합성 시험 전제이며 실제 서비스 권한 관측은 아니다.

각 사례는 별도 workflow 상태와 기록 디렉터리에서 합성 어댑터를 한 번 실행한다. 이는 고정 경계 사례를 관측하는 시험 절차이며 제품의 호출 수 제한이 아니다. 과거 원출력 재생도 새 모델 호출이 아니다. 실제 모델 호출·사용자 전송·외부 후속 전달은 0이며, 통과 사례의 `handoff.eligible=true`는 내부 전달 가능 표시만 관측한다. 토큰·비용은 0으로 추정하지 않고 `null`과 미관측 사유를 기록한다.

각 사례는 기존 실제 검증기를 직접 실행하고, 동일 바이트를 기존 실제 workflow와 ArtifactStore에 다시 전달해 채택·거부·기록 결합까지 확인한다. 오류에서는 `modelReport`의 실패와 상태 안내 보고서의 형식 통과를 구분한다. 의미 검토를 수행하지 않았으므로 두 경로 모두 `semantic.status=not_run`을 보존한다.

기본 86개 회귀 시험에 14개 경계 시험, 계보·독립 runtime 확인 1개, 기록 덮어쓰기 거부 확인 1개를 추가한다. 실제 모델로 새 프롬프트를 관측하는 작업과 사용자 최종 의미 확인은 별도 범위다. 합성 시험 통과만으로 프롬프트 효과·전체 일관성·최종 완료를 확정하지 않는다.
