**FAIL — 독립 명세 검토에서 종료 요약의 상태 불일치 1건(P2)을 확인했다.** 저장된 최종 69/69 통과 증거는 유효하지만 이 조합을 다루지 않는다. 검토 대상은 고정된 standalone prompt overlay이며, 후속 controller·environment·plan·permission·report 통합의 부재를 현재 결함으로 계산하지 않았다.

경로 약어: A = <WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01; R = A의 상위 폴더; C10 = 이 문서의 폴더. 아래 파일:줄은 해당 고정 소스 기준이다.

**PO-SPEC-001 — factory 실패와 unavailable trace가 함께 있으면 자기 요약을 거절한다 (P2, 수정 필요).**

- 위치: A/factory.mjs:88 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/factory.mjs:88`)은 factory_failures가 있으면 failed를 먼저 선택한다. A/trace.mjs:123–124 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v01/trace.mjs:124`)은 같은 실패를 상태 목록에 추가한 뒤 unavailable을 먼저 선택한다. A/factory.mjs:89–90은 그 요약을 저장·캐시한 후 reader를 호출하므로, 불일치가 생기면 finishTrace()가 descriptor와 consumed_refs를 반환하지 못한다. 이후 재호출도 A/factory.mjs:85에서 같은 요약을 다시 거절한다.
- 도달 가능한 조합의 정적 근거: 잘못된 역할의 factory 요청은 A/factory.mjs:34에 실패를 남긴다. 별도의 정상 역할 전송 뒤 completion current-control reader가 status=unavailable 오류를 내면 A/factory.mjs:52–61,68–72는 원 response/receipt/counts를 유지한 unavailable trace를 만들 수 있다. 이 전송 경로 자체는 이번 검토에서 재실행하지 않았다.
- 좁은 반례: final/local-call-journal.jsonl의 세 번째 행이 지칭하는 case-UKFtLx의 성공 trace와 원 factory/raw 의존성을 그대로 읽었다. 메모리에서만 trace의 status와 verification_error를 unavailable로 만들고 factory_failures 1건을 더했다. 실제 readPromptTrace()는 unavailable, consumed_refs 60개를 반환했다. writer의 정확한 상태식으로 만든 failed 요약은 실제 readPromptTraceSummary()에서 ERR_ASSERTION(actual=failed, expected=unavailable)로 거절됐다. 같은 메모리 요약의 status만 unavailable로 바꾸면 unavailable, consumed_refs 66개, 원 계수 actual=0/simulated=1로 읽혔다. 실행 도구 증거: chunk e5c6dd. 파일 쓰기·factory invoke·transport 호출은 각각 0회다.
- 영향: 실패와 미확인을 성공으로 바꾸는 우회는 아니다. 진행 차단과 원 응답·영수증·계수는 유지된다. 다만 자료가 온전히 읽히는 실패 조합에서도 standalone 종료 API가 재검증 가능한 요약과 참조 전체를 반환하지 못한다. 이는 SPEC.md:17–19, README.md:27–29의 실패/종료 기록 계약과 어긋난다.
- 수정 요구: writer와 reader가 동일한 상태 우선순위를 사용하게 하고, 혼합 factory 실패 + 저장 가능한 unavailable trace를 포함하는 좁은 회귀 검사를 추가한다. 원 finish descriptor·원 counts·raw 참조 전체·반복 finishTrace()의 일관성을 함께 확인해야 한다. 고정 final 증거를 덮어쓰지 않고 새 소스/증거 버전으로 검증한다.

**필수 명세 대조**

| 항목 | 결과와 근거 |
|---|---|
| 일반 근거 설명·네 역할·원 정책 | PASS. evidence-direction.txt:1–8은 정확한 claim/명시 부분, 부분지지 한계, 같은 대상·조건·시점, 제안·유보·거부·수정의 경과, 현재 충돌과 변화, 미확인을 구분한다. 사례 ID·기존 출력·기대표·신규 승인 문구가 없다. materials.mjs:3–6,16–27은 원 schema/정책0.5/materials를 사용한다. 저장된 네 대상 wire의 블록 횟수는 각각 1, F01 생성·의미·answer_routing은 각각 0이며 overlay_applied=false다. |
| 원 factory·고정 binding·전달 보존 | PASS. factory.mjs:4,16–27은 원 factory 직접 import와 고정 옵션만 허용한다. contract.mjs:37–45는 첫 await 전 input/schema 사본과 원 system/schema/effective/full hash를 고정한다. factory.mjs:24–25,38,46–52,67–68은 await/current-control/event 뒤 source를 다시 검사한다. 원 live runner 금지·signal/onEvent/runtime·retry0 경계는 유지된다. |
| 세 단계 계보·caller 보존·호출 식별 | PASS. factory.mjs:35–38은 await 전에 index와 nullable turn 문맥을 할당하고 원 callback 문맥과 대조한다. :47은 original/effective/full을 별도 자료로 쓴다. :56과 trace.mjs:87,116–119는 원 receipt와 결합한다. 원 caller prompt-package 작성은 R/wholeflow-n05-policy-runtime-proposal-v03/workflow.mjs:167–169에 그대로 있다. 저장된 package 보존 검사는 authored fixture이며 실제 N05 workflow 실행으로 주장하지 않는다. |
| 전송 완료 전 확인·실패 원문 보존 | PASS. trace.mjs:44–80은 saved instructions, input/wrapper/output, 원 wire/source receipt와 성공 시 app-server invocation 및 실제 saved thread/start·turn/start 요청 내용을 비교한다. live-shaped는 합성 fixture다. factory.mjs:54–76은 후처리 오류에도 원 response를 유지하며, 원 baseline adapter v03/v06의 :40–76도 원 bytes/receipt/usage/counts를 보존한다. 미관측 계수는 null이다. |
| finish/reader/참조 전체 | FAIL — PO-SPEC-001. 그 외 factory.mjs:33,41,82–87의 pending/closed 보호와 원 finish descriptor 보존, trace.mjs:83–125의 단계·원 factory/control·raw·fixed source/material 재읽기를 확인했다. 실제 저장된 취소 trace의 raw input/wrapper/instructions/output/source 모두 consumed_refs에 포함됐다. 누락 descriptor는 EVIDENCE_INVALID로 거절됐다. |
| 증거 인증·보존·승인 경계 | PASS(한정 인증). 아래 고정 증거와 39개 원본 의존 파일을 직접 재대조했다. 실제 모델 의미 정확성, 통합 완료 또는 새 실행 승인으로 확대하지 않는다. |

명세 원문은 C10/evidence-direction-plan-v01.md:3–15, prompt-transport-boundary-notes-v01.md:9–29, wiring-context-audit-v02.md:33–53,102를 대조했다.

**직접 확인한 증거와 확인 한계**

전체 suite를 재실행하지 않았다. 저장된 stdout의 TAP 69개 ok와 trailer를 독립 파싱하여 result.json의 69/69, fail/cancelled/skipped/todo=0과 일치함을 확인했다. exit=0, stderr=0 bytes, 명시 local-runner journal=32행, 실제 모델 호출=0이라는 기록은 고정 테스트 소스/합성 origin 표기와 일치한다. overlay 47 + lifecycle 8 + live-shaped 14이며 역사적 통과 수를 더하지 않았다.

최종 plan의 55개 source와 result.after가 같고, 현재 55개 파일 및 55개 source byte snapshot이 모두 해당 SHA-256/길이와 일치한다. original-sources의 39개 원본과 source-lock의 45개 파일도 모두 일치한다. 초기 red-original stdout은 human reporter이며 .tap 확장자를 TAP 통과로 해석하지 않았다. red-original, red-binding, green-attempt-01, red-lifecycle, red-lifecycle-02, green-lifecycle-live, red-failed-dependencies, green-failed-dependencies, final의 plan/result/stdout/stderr를 명시 경로로 확인했고 출력 descriptor가 일치했다. 소스 byte 사본은 red-failed-dependencies부터이며 이전은 hash snapshot이다. 최종 suite의 owned material 두 건은 의도적 negative mutation 후 finally에서 복원되므로 pre/post 일치가 실행 도중 무변경을 뜻하지 않는다.

실제 inspectPromptBindings()는 passed/48 consumed refs였다. 저장된 7역할 성공 summary는 각각 passed/66 refs, 실패·null-count·후처리 mismatch 6개 summary는 failed와 원 계수로 재검증됐다. 취소 trace는 failed/60 refs였고 원 wire.status=cancelled, actual=0/simulated=1을 유지했다. 직접 reader 실행 증거는 chunk 43c5fb와 a931cf, 고정 증거 인증은 3e6d5b다. 이 도구 결과는 이번 검토 관찰이며 아래 고정 파일 자체와 구분한다.

| 고정 자료 | 직접 확인한 SHA-256 |
|---|---|
| A/proof/final/result.json | 8a34d5b9bb9458b3834c22a51ee9a445b8d5febeb8a8c69ff56620194a45de3f |
| A/bindings.json | fad1003927f99db20d4759b93a62d80915a1fb5a971794eeb5cddb3a57874012 |
| A/source-lock.json | 824e4592d2b69d3a880425032d26352f1c5fc6bdc31490ca0f7c1365805366cc |
| A/proof/final/plan.json | 2c1ae9069870e1c571ab755bad9c4ae62651c424f6951a5fbfb3e9312974cd2b |
| A/proof/final/stdout.tap | 3510a18a58f2b03ab89e9676d8f16ff3f4ede0c2925893aa12ef9f309eb2eb62 |
| A/factory.mjs | 7f688aecbf8779239974220609274d7a294aae0a330a08bcb40fab52a076a547 |
| A/trace.mjs | e6732f61b403b3eb576bd9141ef8a70224fbfdb8aa79f7e435257fae9457fb32 |

외부 source manifest가 pins.mjs를 포함한 전체 component를 process 간 고정해야 하는 한계는 README.md:45–47에 명시돼 있다. 후속 controller 슬롯·plan·permission·source/proof·environment·report 연결, 별도 품질 검토, 실제 live receipt와 모델의 자연어 판단/오류 감소 효과는 미완료·미검증이다. 이 검토에서는 구현·원본·고정 증거를 수정하거나 전체 기록 트리를 탐색하지 않았다. 인증·probe·실제 prepare/execute·모델/transport 실행·공개·하위 에이전트 생성도 하지 않았다.

R/wholeflow-baseline-contract-actual-v03/driver-summary.json의 해시는 76c844bca78a0f520502230733dd49a9ecbeb39ad61b3029f17103a99150c3bc로 원 감사값과 같다. 해당 요약의 156 planned / 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries를 확인했으며 재채점·재개하지 않았다. 전체 과거 trial 하위 자료를 다시 해시했다는 뜻은 아니다. R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
