**CHANGES_REQUESTED — 최종 완료 확인 직후의 취소를 놓치는 Important finding 1건을 재현했다.** Critical 0 / Important 1 / Minor 0. `ready_for_component_integration=false`다. 고정 standalone v02의 기존 품질 판정을 그대로 옮긴 문서이며, 기존 [명세 PASS](prompt-overlay-spec-review-v02.md)와 PO-SPEC-001 수정 사실은 유지한다.

이 파일은 **문서 인코딩 복구본**이다. 새 재검토·재실험·재테스트가 아니다. 원 MD는 UTF-8로 읽히지만 한글이 물음표 1,059개로 바뀌어 있었고, 영문 JSON은 온전했다. 의도한 기존 검토 문안과 온전한 JSON을 대조하여 아래 한글을 복구했다. 두 원본의 바이트와 해시는 보존했다.

| 보존한 원본 | SHA-256 |
|---|---|
| 한글이 손상된 원 MD (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/prompt-overlay-quality-review-v01.md`) | f30416a4a705c0e2fe4632557d9d3d29cbcecc4bde8bcedc39510e705aa57a00 |
| [온전한 원 JSON](prompt-overlay-quality-review-v01.json) | 37a42c624f072364b522213de4ca22cd267e01cbe4d295da5a7553c4792535b4 |

A = <WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v02. 아래 검토·증거·관찰은 기존 품질 검토에서 수행한 내용이다. 이번 복구에서는 제품 코드·테스트·기존 증거를 변경하거나 제품 검증을 추가하지 않았다. 원 검토도 전체 suite를 재실행하지 않았고, 실제 모델/auth/probe/runtime/prepare/execute/공개 및 추가 에이전트 작업을 하지 않았다.

**PO-QUALITY-001 — 마지막 completion callback에서 취소되어도 성공으로 반환한다 (Important / P2).**

위치: factory.mjs:68 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v02/factory.mjs:68`), 반환 지점 factory.mjs:75 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v02/factory.mjs:75`). 첫 `currentAfter(ctx)` 뒤에는 52행 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v02/factory.mjs:52`)의 signal 검사가 있지만, 저장된 trace를 재검증한 뒤 수행하는 두 번째 `currentAfter(ctx)` 뒤에는 검사가 없다. 따라서 정상 제어 값을 반환하는 동기 callback 안에서 별도의 AbortSignal이 취소되면 마지막 반환 경계가 이를 놓친다. 변경분 대조상 v01에서 유지된 경로이며, 공유 상태 helper가 새로 만든 결함은 아니다.

정확한 재현은 원 `createPromptOverlayFactory`와 원 factory/n05를 정적 import하고, 새로운 합성 namespace의 파일 API만 메모리 저장소로 연결했다. source reads는 실제 고정 파일을 사용했고 base factory나 생산 소스는 대체하지 않았다. `readCurrent`와 `readCurrentSync`는 정상 제어 값을 반환하며, `n05_generation` 요청에 같은 `abort.signal`을 전달했다. 동기 callback의 추가 동작은 다음뿐이다.

```javascript
if (ctx.phase === 'prompt_trace_complete' && ++completions === 2) {
  abort.abort('quality-memory-cancel');
}
```

원 로컬 전송을 한 번 완료한 뒤 `finish()`, `finishTrace()`, 실제 `readPromptTraceSummary()`까지 호출했다. 비교 실행은 위 조건의 2만 1로 바꿨다. 기존 도구 관찰: `a15243`. 두 실행 모두 디스크 쓰기 0, 실제 모델 호출 0이며, 합성 local runner는 각각 1회다. 이번 문서 복구에서는 이 실행을 반복하지 않았다.

| 취소 위치 | invoke 결과 | trace / summary | 원 response / 계수 |
|---|---|---|---|
| 첫 completion callback | CANCELLED로 거절 | failed / failed | completed, actual 0 / simulated 1 |
| 두 번째 completion callback | **성공 반환**, signal.aborted=true | **passed / passed** | completed, actual 0 / simulated 1 |

양쪽 모두 원 raw output·receipt와 66개 consumed refs를 유지했다. 이 문제는 이미 완료한 전송을 취소 전 전송으로 다시 쓰거나 계수를 지우는 문제가 아니다. **component의 마지막 반환 시점에 이미 관측 가능한 취소가 passed 결과로 빠지는 문제**다. 후속 observation/controller 통합이 이 결과를 실제로 채택하는지는 실행하지 않았으며, 전체 시스템의 채택 우회를 입증했다고 주장하지 않는다.

필수 수정은 이 경계로 한정한다. 두 번째 completion callback 이후, 성공을 반환하기 전에 최신 signal을 다시 검사하고 기존 실패 저장 경로로 차단한다. 원 completed response/raw/receipt/usage/counts를 그대로 보존해야 한다. 기존 fixture의 `onSync`에서 두 번째 completion에 abort하는 회귀를 추가하여 invoke 거절, non-passed trace/summary, 원 계수·raw 참조, 반복 finishTrace의 일관성을 확인한다. 고정 v02를 덮어쓰지 않고 새 버전과 증거에 반영한다. 현재 취소 검사 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v02/tests/overlay.test.mjs:78`)는 runner 안의 취소를 다루며 이 마지막 callback 경계를 다루지 않는다.

**기존 검토 근거와 한계**

- 실제 생산 모듈, 원 factory/n05/runtime/appserver, 테스트·helper·freeze/proof runner를 읽었다. 원 factory 직접 결합, 첫 await 전 input/schema snapshot, 현재 source/material/permission 검사, pending/closed guard, 별도 immutable summary, 실패·unknown-count 보존 및 성공 live-shaped의 저장된 invocation/thread/turn 내용 검사를 확인했다. 이 finding 외에 요구할 구체적 수정은 찾지 못했다. 공유 `deriveSummaryStatus`는 writer/reader 중복을 없애고 기존 PO-SPEC-001을 바로잡는다.
- final TAP의 73개 결과와 trailer를 독립 파싱했다: **73/73**, fail/cancelled/skipped/todo=0, exit=0, stderr=0 bytes. 기존 69개가 v02에서 실행됐고 새 4개가 추가됐다. local journal 34행과 합성 origin을 확인했다. 과거 통과 수를 합산하지 않았다.
- final source 57개의 before/after/current bytes 및 57개 snapshot을 인증했다. red-v01-mixed 0/1과 green-mixed-summary 4/4의 plan/result/stdout/stderr/journal/source snapshots도 인증했다. v01 source snapshot 21개, 역사 proof 참조 38개, 이전 final source 55개, original39 및 기존 검토 2개는 명시 descriptor와 일치한다. records 전체 탐색은 하지 않았다. pre/post 일치는 negative test 중 변경 후 복원이 없었다는 뜻이 아니며, 역사적 초기 hash-only·human-reporter 한계도 유지한다.
- 네 역할 original-system/schema/effective/full hash는 v01과 같고 binding은 owned overlay 경로만 바뀌었다. 공통 블록·세 비대상 역할·원 정책0.5는 유지된다. production delta는 contract helper와 writer/reader import·호출뿐이다.
- process 간 전체 component/pins 고정, 정확한 plan/slot 참조 결합, 모든 consumed refs의 최종 barrier 연결은 README에 명시된 후속 통합 요건이다. 해당 통합의 부재를 별도 결함으로 세지 않았다. 실제 live receipt와 자연어 의미 정확성·오류 감소 효과는 미검증이다.

| 기존 검토가 인증한 고정 자료 | SHA-256 |
|---|---|
| A/factory.mjs | 5b15534af4a5322d7464d6967a9e50c45fb0f97de11a212215caab77ae0e0857 |
| A/proof/final/result.json | 5aaf056d698cdb4e799e647e44ca42d673643ff6ed77ad552dd883e0c18171c6 |
| A/bindings.json | bf1f36b14eaad715b776310889398f07e5d526d38dd8864f2f547e6bd66b7c2c |
| A/source-lock.json | 53dc27933b940d9b7561ebb5110e775321d200819047101a2b93759cb7e7eab4 |

상세 descriptor와 원 검토 범위는 [온전한 원 JSON](prompt-overlay-quality-review-v01.json)에 그대로 남아 있다. 이번 복구의 참조와 해시는 [문서 복구 기록](prompt-overlay-quality-review-v01-utf8-correction.json)에만 추가한다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다. 기존 trial의 CLOSED 및 156 planned / 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries는 재채점·재개하지 않았다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
