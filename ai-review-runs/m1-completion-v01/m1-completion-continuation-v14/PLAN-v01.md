# 복합 질문 답변 연결·독립 평가 계속 조건 기획 0.1

**M1 미완료 · 기존 실제 평가 30/156건 시도(유효29·무효1·관측 불가0·미실행126). 이번 산출물은 기획이며 구현·모델 재평가는 하지 않았다.**

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task when implementation is requested. Steps use checkbox (`- [ ]`) syntax for tracking. This document does not authorize implementation or live evaluation.

**Goal:** 복합 질문에 대한 부분 답변과 결정 불가 응답을 정확히 연결하고, 연결 미확정으로 해당 대화를 보류한 경우에도 근거가 온전한 다음 독립 평가를 허용할 좁은 조건을 정한다.

**Architecture:** 실제 질문·고정 답변 원장 → 결정 항목별 AI 대조 → 구조·출처 검사 → 원문 답변 전달 또는 해당 대화 보류 → 독립적인 관측·일정 검사 → 다음 고정 항목 또는 전체 중단. 제품 준비 판정과 평가 일정 권한을 분리한다.

**Tech Stack:** 기존 Node.js ESM 평가 경로와 JSON 근거 기록을 재사용한다. 이번에는 Markdown 규약·검사 계획과 Python 문서 정합성/원본 보존 확인만 작성한다.

## 확인한 문제와 권고

같은 가상 A01 답변에 대해 후보 질문의 연결은 잠정 적합, 기준선 복합 질문의 연결은 미확정이었다. 기준선에서는 원답변을 전달하지 않았고, 대화 재생 검사가 정상 종결 조건을 만족하지 못해 `prior_slot_invalid`로 전체 평가를 중단했다. 138회 전송은 모두 완료됐으며 전송 실패나 시간제한이 이번 중단 원인은 아니다. [종료 분석](../m1-completion-continuation-v13/terminal-analysis-v01.md), [D15 원문·출력 근거](../m1-completion-continuation-v13/d15-routing-evidence-v01.json).

현행 원장 연결기는 이미 알려진 답변의 단일 전달, 미응답 질문, 선행 답변 조건을 처리한다. 현행 프롬프트도 ‘확인할 방법이 없다’는 답을 direct로 허용한다. 따라서 전부 새로 만드는 대신 **한 질문 안의 응답 범위**를 추가한다. 동시에 `semantic_status=undetermined`를 `provisionally_aligned`로 바꿔 진행시키는 방식은 사용하지 않는다.

| 선택 | 이점 | 단점·위험 | 권고 |
|---|---|---|---|
| 현재 질문 전체 단위 판정 유지 | 출력과 검사가 작음 | 한 부분에 대한 명시적 결정 불가도 전체 무응답으로 취급될 수 있음 | 단일 질문 정상 경계는 유지 |
| 결정 항목별 응답·해결 여부 분리 | 부분 답변을 보존하고 남은 조건을 드러냄 | 항목 분해 자체의 의미 오류, 출력 증가 가능 | 채택할 보완안 |
| 미확정이어도 모든 답변 전달·모든 다음 평가 허용 | 중단 감소 | 답변 왜곡·미승인 조건 변경·통제 실패 은폐 | 제외 |

기준 우선순위는 일관성 → 정확성 → 비용관리다. 일관되게 틀린 연결을 통과시키지 않으며 비용을 줄이기 위한 질문 수·호출 수 고정 제한은 추가하지 않는다.

## 제안 규칙

### R01 실제 질문에 있는 결정 항목만 분리

전달된 질문 전문·순서·선택지를 그대로 보존하고, 그 안에서 답해야 할 항목을 `units`로 나눈다. 항목마다 원질문의 정확한 구절을 남긴다. 같은 질문 안의 예시 목록을 각각 필수 선택으로 만들지 않는다. 후보·기준선에 같은 기준을 적용하며 D15 ID나 특정 문구를 예외 조건으로 넣지 않는다. 항목 분해의 의미 완전성은 AI 잠정 대조 대상이며 문자열 검사만으로 증명되지 않는다.

### R02 ‘답했음’과 ‘결정됐음’을 분리

`provided_value`는 값을 제시한 응답, `explicit_unable_now`는 해당 항목을 지금 결정할 수 없다는 명시적 응답이다. 둘 다 응답 근거가 될 수 있지만 후자는 결정 완료가 아니다. 침묵은 `not_addressed`, 대상 연결 자체가 불명확하면 `scope_uncertain`, 서로 양립할 수 없는 근거는 `conflicting`으로 남긴다. ‘결정 불가’를 거절·허용·승인으로 바꾸지 않는다.

### R03 확인된 부분 답변은 보존하고 누락은 표시

실제 질문에 근거 있는 새 응답이 하나 이상 있고, 모든 연결 주장과 미응답 범위를 잠정 대조할 수 있으면 `direct`와 `coverage=partial`을 함께 허용한다. 선택한 답변의 원문 전체를 한 번 전달한다. 덜 답한 부분은 미응답으로 남긴다. 항목 분해·연결 자체가 미확정이면 기존처럼 전체 연결을 막는다. 부분 응답 전달이 준비 완료를 뜻하지 않으며 제품의 준비 검사를 우회하지 않는다.

### R04 조건부 질문과 기존 제약을 유지

‘기기 밖 전달도 검토하고 싶다면’처럼 명시적 전제가 있는 후속 항목은 선행 결정을 모르면 `blocked_by_undecided_parent`다. 이를 충족 또는 영구적인 해당 없음으로 바꾸지 않는다. 명시적으로 전제가 거짓임이 확인된 경우에만 `not_applicable`이다. 무조건 묻는 자료 종류·전달 방식은 누락 상태로 남긴다. 기존 ‘외부 전송 금지’는 명시적인 변경 근거 없이 철회되지 않는다.

### R05 원장·출처·전달 순서를 유지

현재 `eligible_answers`와 이미 도착한 자료만 검토한다. 질문 인용·자료 ID·행·인용문, 전달 영수증, 질문 지문과 원장 지문을 대조한다. 같은 A01이 여러 항목을 뒷받침해도 원장 순서로 한 번만 전달한다. 미래 답변 선행 제공, 원문 재작성, 누락 자료 추측, 이미 전달한 답 재전송을 금지한다.

### R06 자동 검사와 의미 판단의 한계를 표시

자동 검사는 형식·집계·출처 존재·정확한 인용·중복·선행 조건·현재 제어를 확인한다. 자연어의 정확한 항목 분해, 응답 범위, 사용자의 의도까지 자동으로 입증했다고 쓰지 않는다. `user_final=not_run`, `approval_expanded=false`를 유지한다. D15 새 적용 예시는 기획자의 제안이며 과거 두 연결 판단의 사용자 승인이나 재판정이 아니다.

### R07 연결 미확정의 독립 평가 예외를 제한

원 응답과 검사가 모두 있고, 형식·출처·전송은 통과했으나 **답변 범위의 의미 연결만 미확정**인 경우, 해당 대화를 연결 없이 닫고 별도 증거 검사를 통과하면 다음 고정 독립 항목을 허용한다. `scope_uncertain`에 해당하는 `semantic_scope`만 대상이다. 모호한 순번 선택, 제약 충돌, 위반 판정은 이 예외에 포함하지 않는다. 상세 조건은 [계속 조건](CONTRACT-v01.md#독립-평가-계속-조건)을 따른다.

### R08 전체 중단 조건을 유지

누락/변조된 원출력·검사·출처·권한·현재 제어, 잘못된 형식, 전달 여부 불일치, 의미 위반, 정리 확인 실패, 처리되지 않은 필수 예정 이벤트는 전체 중단이다. 실제 사용자의 중지·취소는 시험용 가상 답변과 구별해 우선 적용한다. 일반 assertion 실패나 ‘on_hold’ 문자열만으로 계속 예외를 허용하지 않는다.

### R09 관측과 일정 허용을 별도 기록

새 정책의 인증된 연결 보류는 `observation_status=unavailable`, `quality_status=not_run`으로 남긴다. 관측의 `next_independent_case.allowed=false`를 유지하면서 별도 `execution_continuation`만 다음 항목을 허용할 수 있다. 모든 항목을 시도해도 unavailable이 있으면 전체 관측 완료는 false다. 기존 D15 invalid 기록은 그대로 보존한다.

### R10 기존 실패 연속 횟수와 제어 유지

기존 입증된 전송 실패의 연속 2건 일시 중지 기준을 유지한다. 새 연결 보류는 이 횟수를 증가시키지도 초기화하지도 않는다. 정상 유효 관측을 얻었을 때만 기존 정상 경로로 초기화한다. 따라서 ‘전송 실패 → 연결 보류 → 전송 실패’는 일시 중지한다. 연결 보류 자체의 새 횟수/시간 제한은 도입하지 않으며 매 다음 항목 직전에 권한·제어·정리를 재확인한다. 자동 재시도0, 모델 전환 없음, 비용 record_only, 전체 실행 기한 null을 유지한다.

### R11 새 버전·새 시험으로 분리

닫힌 `wholeflow-independent-actual-v01`을 재개하거나 126건을 같은 시험에 덧붙이지 않는다. 원자료·원출력·기대값·실패·이미 제한적으로 승인된 필드를 유지한다. 새 정책 적용은 별도 폴더와 새 결합 소스 목록에서 한다. 이번 문서는 실행 승인이 아니며 기존156 시험 승인에 정책 변경을 소급 적용하지 않는다. 후속 실행의 대상·순서·반복·정책을 실행 전에 고정한다.

### R12 결과 보고의 분모와 미확정을 유지

형식 통과, 답변 연결, 대화 유효성, 보고서 품질, 반복 일관성, 사용자 의미 확인을 별도 집계한다. `unavailable`을 정확성 통과/불일치/오류0으로 바꾸지 않는다. 새·구 시험 결과를 합쳐 완성된 156건으로 표시하지 않는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false를 유지한다.

## 다음 구현의 파일별 책임과 순서

아래 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/` 기준이다. 기존 파일을 수정하지 않고 새 `wholeflow-routing-boundary-proposal-v01/` 아래 `routing/`, `conversation/`, `observation/`, `controller/`, `entrypoint/`, `tests/`로 필요한 파일을 복사한다. 변경 없는 의존 파일은 그대로 참조하되 읽는 파일 목록과 해시로 고정한다. 공개 사본은 로컬 실행 권한이 아니다.

| 순서 | 읽을 기존 파일 | 새 파일·책임 |
|---|---|---|
| 1 | `wholeflow-routing-review-proposal-v01/prompt.txt`, `contract.mjs`, `provider.mjs` | `routing/prompt.txt`, `contract.mjs`, `provider.mjs`: 항목별 범위, 엄격한 스키마, 실제 검사 결과 결합 |
| 2 | `wholeflow-proposal-v01/reply-ledger.mjs`; `wholeflow-chain-proposal-v01/reply-bridge.mjs`; `wholeflow-baseline-workflow-proposal-v11/reply.mjs` | `routing/reply-ledger.mjs`, `f01-reply.mjs`, `baseline-reply.mjs`: 부분 범위 보존, 단일 전달, 두 방식 동일 연결 경로 |
| 3 | `wholeflow-conversation-proposal-v08/conversations.mjs` | `conversation/conversations.mjs`: 제품 종결과 평가 연결 보류의 구분, 연결 보류 후 추가 역할 호출0 |
| 4 | `wholeflow-observation-quality-v04/conversation-integrity.mjs`, `observer.mjs` | `observation/conversation-integrity.mjs`, `observer.mjs`, `routing-hold-evidence.mjs`: 정상 재생과 인증된 보류 재생 분리, 범용 검사 우회 금지 |
| 5 | `wholeflow-independent-failure-v01/policy.json`, `policy.mjs`, `runner.mjs`, `report.mjs`, `inspection-worker.mjs`, `inspection-worker-entry.mjs` | `controller/` 동명 파일: 새 정책 결합, 다음 순서 영수증, 별도 일정 권한, 보고서 재검사 |
| 6 | `wholeflow-independent-entrypoint-v01/authorization.mjs`, `environment.mjs`, `final-report.mjs`; C13 `prepare-independent-wholeflow-v01.mjs`, `execute-independent-wholeflow-v01.mjs` | `entrypoint/` 동명 파일과 `source-manifest.json`: 새 정책·Worker·프롬프트의 실제 경로 결합. 과거 실행 승인의 재사용 차단 |
| 7 | 기존 라우팅·관측·제어기·진입점 검사 | `tests/`와 `run-checks.py`: 명시한 검사 파일이 없으면 즉시 실패; 로컬 모의 검사만 실행 |

기존 `observer.mjs`가 별도 controller의 `inspectConversationValidity`도 가져오는 점을 반영한다. 새 observer는 새 검사와 새 routing contract만 사용해야 한다. 기존 validator를 잡아서 예외 처리하거나 이전 스키마를 묵시적으로 허용하는 이중 경로를 만들지 않는다. 후보·기준선 adapter, Worker, final-report까지 실제 import 경로를 검사한다.

- [ ] **단계 1 — 규약 고정:** [출력·계속 조건](CONTRACT-v01.md), [검사표](CHECKS-v01.md)의 필드·집계·예외 범위를 새 사본의 프롬프트와 스키마에 같은 버전으로 넣는다.
- [ ] **단계 2 — 연결과 보류:** 부분 전달·정상 종료·미확정 보류를 분리하고, 원장·순번·출처·현재 제어 검사를 유지한다.
- [ ] **단계 3 — 제어기 결합:** 좁은 보류 증거 검사, 다음 고정 항목 결정, 연속 실패 횟수, 최종 보고서 재검사를 연결한다.
- [ ] **단계 4 — 로컬 검사:** CHECKS의 각 검사를 실제 호출 경로에서 실행하고 실패도 보존한다. 기존 정상 경계·중지/취소·최종 품질 실패 계속·일시 전송 실패 계속을 회귀 검사한다.
- [ ] **단계 5 — 결과 보고:** 실제 구현 파일 목록, 검사 통과/실패, 자동 검사 한계, 미승인 의미 항목을 새 MD에 남긴다. 실제 모델 평가는 포함하지 않는다.

위 단계의 완료 기준은 ‘모든 명시 검사 존재 및 통과, 두 방식의 실제 경로 결합 확인, 원본 변경0, 범위 확대0’이다. 구현 후 실제 모델 평가에서 같은 판단이 반복되는지까지 확인해야 일관성 문제가 해결됐다고 말할 수 있다.

## M1 완료 기준과 연결

| M1 기준 | 이번 보완의 역할 | 이번에 완료로 바뀌는가 |
|---|---|---|
| AC01 | 답변 원문·조건 유지, 결정 불가를 승인으로 바꾸지 않음 | 아니오: 기획만 완료 |
| AC02 | 부분 응답의 미결정과 준비 차단 유지 | 아니오 |
| AC03 | 항목별 원문 근거·충돌·미확정 구분 | 아니오 |
| AC04 | 불완전 결과 채택 차단과 일정 예외 분리 | 아니오 |
| AC05 | 원출력·실제 검사·MD 집계 일치, 사후 수정 금지 | 아니오 |
| AC06 | 적응형 대화·현재 제어·선행 순서·보류 재생 | 아니오 |
| AC07 | 새 버전의 반복·표현 변형·조건 변경을 별도 평가할 토대 | 아니오: 반복 관측0/52그룹 유지 |
| AC08 | 동일 조건 비교의 분모 유지, 미관측을 성능 개선으로 표시하지 않음 | 아니오 |

## 남은 판단과 다음 작업

우선 별도 사본에 **이 규약을 적용하고 로컬 검사까지만** 진행하는 것을 권고한다. D15는 개발용 회귀 근거이며 독립 평가 자료의 정확성 증거가 아니다. 실제 재평가 범위는 로컬 결과를 보고 새로 고정하고, 준비·전송 사전검사 이후 실행한다.

최종 의미 확인이 필요해지면 ‘새 항목 분해·부분 연결이 실제 원문을 보존하는가’와 ‘실제 보류 응답이 적절한가’를 대표 출력·근거와 함께 제시한다. 이번 기획 요청을 이 필드의 사용자 승인으로 기록하지 않는다. R3-B·기존 U03 등 별도 확인 범위와 M1 전체 승인은 확대하지 않는다.
