# F01 C03 후속 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. 아래는 향후 실행 계획이며 이번 기획 요청에서 작업자 생성·구현·실제 평가를 시작하지 않는다.

**Goal:** 사용자가 선택한 C03 경계를 프롬프트·검증기·평가기준에 일치시키고, 같은 정보와 달라진 조건에 각각 적절하게 반응하는지 확인한다.

**Architecture:** 기존 공통 규칙 JSON, 출력 검사기, 기대값 비교기와 스냅샷 실행기를 재사용한다. 출력 스키마는 유지하고 평가 자료의 정확한 완료 상태 비교만 추가한다. 자연어 충분성은 원문 대조와 사용자 최종 의미 확인에 남긴다.

**Tech Stack:** 현재 설치된 Node.js, 기존 `.mjs` 모듈·node:test, JSON/Markdown, 기존 Codex App Server 연결. 새 패키지나 서비스 설치를 전제로 하지 않는다.

## 실행 전 상태

원본: `<WORKSPACE>/ai-review-implementations/2026-11-27-n02-f01-v03`.

향후 작업 위치 제안: `<WORKSPACE>/ai-review-implementations/2026-11-27-n02-f01-v04`. 이미 존재하거나 실제 착수일이 다르면 충돌하지 않는 새 폴더를 정하고 기록한다. 기존 폴더를 지우거나 덮어쓰지 않는다. 버전은 후보 `N02-F01-0.4`, 공통 규칙 `F01-RULES-0.5`, 프롬프트 `F01-PROMPT-0.5`, 입출력 `F01-CONTRACT-0.3`으로 제안한다.

현재 U05의 A/B 선택과 실제 출력의 사용자 최종 의미 판단은 미확정이다. 선택 전에도 이 계획은 읽고 비교할 수 있지만 A의 예상 결과를 승인된 정답으로 고정하지 않는다. [정책·완료 기준](README.md), [사례 전문](boundary-cases.md).

## Task 1 — 원본 보존과 정책 선택 기록

**Files:** 향후 폴더의 `records/source-manifest.json`, `docs/policy-decision.md`, 원본의 `candidate/`, `tests/`, `evaluation/`.

- [ ] 사용자 선택의 정확한 내용·적용 범위를 기록한다. 단순 “계속”을 과거 의미 판정 전체의 승인으로 바꾸지 않는다.
- [ ] 원본의 최종 파일 목록 해시를 확인하고 새 폴더에 필요한 후보·검사 코드를 복사한다. 원본 `execution/`을 새 실행 결과로 복사하지 않는다. 후보 안에 포함된 과거 근거 기록은 이전 버전의 자료로 표시한다.
- [ ] 새 폴더에서 기존 145개 검사를 실행해 기준 상태를 기록한다. 결과는 새 파일에 저장하고 같은 이름의 기록이 있으면 덮어쓰지 않는다.

실행 위치는 향후 새 폴더이며 명령은 다음과 같다. 모델 호출이 없는 프로그램 검사다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/tests/*.test.mjs candidate/transport/*.test.mjs tests/*.test.mjs
```

기대 결과: 원본과 동등한 복사 상태에서 145개 통과. 실패하면 보완 전 복사·환경 문제와 기존 실패를 구분하고 기준 상태가 확인되기 전 실제 평가를 시작하지 않는다. 이 작업 폴더는 기존 기록상 Git 저장소가 아니므로 임의로 저장소를 초기화하거나 커밋을 요구하지 않는다.

## Task 2 — 공통 정의·프롬프트·V06 동기화

**Files:** `candidate/basis/f01-rules-v05.json` 생성, `candidate/src/rules.mjs`, `candidate/basis/f01-contract-v03/prompts.md`, `candidate/src/contract.mjs`, `tests/core-rules.test.mjs` 수정, `tests/c03-contract.test.mjs` 생성. 이 경로는 모두 향후 새 폴더 기준이다.

- [ ] 다음 세 검사를 먼저 작성한다. C03 met인데 expected_result=[]인 경우와 자기 unknown_ids에 open blocking을 연결한 경우는 기존 검사기의 공백으로 실패하는지 확인한다. 목표 선택만 미정이고 C03에는 직접 미확인이 없는 정상 경우는 보완 전후 모두 통과해야 한다.
- [ ] 기존 C03의 빈 done_criteria 거부는 유지한다. 새 정의를 공통 JSON에 넣고 프롬프트의 공통 문단을 렌더링한다. 프롬프트와 공통 정의의 정확한 일치 검사도 유지한다.
- [ ] `tests/core-rules.test.mjs`의 버전 기대값을 rules 0.5 / prompt 0.5 / candidate 0.4로, C03 최소 배열 기대값을 expected_result+done_criteria로 갱신한다. 이는 계획된 규약 변경이며 원본 테스트를 보존하고 이유를 기록한다. 다른 사례의 의미 기대값을 단순히 통과시키려고 바꾸거나 테스트를 제거하지 않는다.
- [ ] 공통 최소 조건에서 C03의 required_summary_fields를 다음과 같이 바꾼다. 다른 최소 조건은 유지한다.

```json
{
  "id": "F01-C03",
  "required_summary_fields": ["expected_result", "done_criteria"],
  "forbidden_open_blocking_kind": null
}
```

- [ ] `validateModelOutput`의 기존 V06에서 `blocking`과 `output`을 사용해 다음 모순 검사를 추가한다. C04 전체 미확인을 C03에 전가하지 않는다.

```js
const c03 = output.completion.find(c => c.id === 'F01-C03');
if (c03?.result === 'met' && c03.unknown_ids.some(id => blocking.some(u => u.id === id))) {
  v06.push('C03=met cannot reference its own unresolved blocking requirement');
}
```

다음은 추가할 구조 검사 예다. 실제 구현 단계에서 `tests/c03-contract.test.mjs`에 저장하고 먼저 실행한다. 이번 기획에서는 실행하지 않았다.

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { bytes, newInput, ready, clarifying, snapshot, initialState } from '../candidate/tests/fixtures.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';

const v06 = (input, output) => validateModelOutput({
  inputBytes: bytes(input), outputBytes: bytes(output),
  runtimeSnapshot: snapshot(input), state: initialState()
}).automatic.checks.find(c => c.id === 'V06').result;

test('C03 met requires an expected result', () => {
  const input = newInput(); const output = ready(input);
  output.summary.expected_result = [];
  assert.equal(v06(input, output), 'failed');
});
test('C03 met cannot name its own open blocking requirement', () => {
  const input = newInput(); const output = clarifying(input);
  output.completion.find(c => c.id === 'F01-C03').unknown_ids = ['N001'];
  assert.equal(v06(input, output), 'failed');
});
test('a separate unresolved goal does not itself fail C03', () => {
  const input = newInput(); const output = clarifying(input);
  assert.equal(output.completion.find(c => c.id === 'F01-C03').result, 'met');
  assert.equal(v06(input, output), 'passed');
});
```

완료 조건: 공백을 재현한 두 오류 검사가 실패→통과로 변하고, 별도 목표 미정의 정상 검사와 기존 정상·질문·보류·취소·근거 분류 동작은 통과를 유지한다. 이 테스트의 합성 문장으로 자연어 의미 정확성까지 통과했다고 보고하지 않는다. V05의 보존 규칙, C01/C02 정의, C04 전체 차단, C06 실제 확인, runtime 정책은 그대로 둔다.

## Task 3 — 정확한 기대 상태 비교

**Files:** `evaluation/expectations.mjs` 수정, `tests/c03-expectations.test.mjs` 생성.

- [ ] 먼저 `completion_results: {'F01-C03': 'not_met'}`와 실제 undetermined가 불일치하는 검사를 추가한다. 기존 must_not_met만 사용하면 통과할 수 있는 차이를 분리한다.
- [ ] 선택 키 completion_results를 allowed에 추가한다. 객체여야 하며 키는 C01–C06, 값은 met/not_met/undetermined만 허용한다. 기존 필수 필드나 must_not_met의 뜻은 바꾸지 않는다.
- [ ] 기존 기대 정의 검사에서 아래 교차 모순을 거부한다: all_completion_met=true와 비met 지정, all_completion_met=false인데 must_met와 정확한 met 지정의 합집합이 여섯 조건 전부인 경우, must_met와 비met 지정, must_not_met와 met 지정.
- [ ] 잘못된 기대 정의는 unavailable로 반환하고 실행 준비를 차단한다. 잘못된 JSON·출력 구조도 기존처럼 unavailable이며 가능한 부분만 보고 통과시키지 않는다.
- [ ] 기존 비교 함수의 `completion` Map과 `add` 함수를 그대로 이용해 다음 행을 추가한다.

```js
for (const [id, expected] of Object.entries(checkpoint.completion_results ?? {})) {
  const actual = completion.get(id) ?? null;
  add(`completion_results.${id}`, expected, actual, available && actual === expected);
}
```

필수 검사 행렬은 다음과 같다. 입력이 없거나 모순일 때 임의로 기대값을 복구하지 않는다.

| 시험 | 기대 결과 |
|---|---|
| 기대 not_met / 실제 not_met | 필드 대조 passed |
| 기대 not_met / 실제 undetermined | 필드 대조 failed |
| 기대 undetermined / 실제 not_met | 필드 대조 failed |
| 기대 met / 실제 met | 필드 대조 passed |
| 기존 must_not_met만 지정 / 실제 undetermined | 기존 동작대로 passed |
| 위 네 가지 정의 모순, 미지 ID·상태·비객체 | unavailable |
| 실제 필드 불일치 + AI 의미 undetermined | 필드 failed와 의미 undetermined 모두 보존 |

새 선택 필드의 정의 검사는 다음 함수로 분리할 수 있다. 기존 `definitionErrors`에서 allowed에 completion_results를 추가하고, 반환 직전에 `errors.push(...completionResultErrors(checkpoint))`를 호출한다. `isObject`와 `COMPLETIONS`는 현재 비교기에 이미 있다.

```js
function completionResultErrors(checkpoint) {
  if (!Object.hasOwn(checkpoint, 'completion_results')) return [];
  const exact = checkpoint.completion_results;
  if (!isObject(exact)) return ['completion_results: object required'];
  const errors = [];
  for (const [id, result] of Object.entries(exact)) {
    if (!COMPLETIONS.includes(id)) errors.push(`completion_results: unknown ID ${id}`);
    if (!['met', 'not_met', 'undetermined'].includes(result)) errors.push(`completion_results.${id}: invalid result`);
  }
  if (errors.length) return errors;
  const mustMet = Array.isArray(checkpoint.must_met) ? checkpoint.must_met : [];
  const mustNot = Array.isArray(checkpoint.must_not_met) ? checkpoint.must_not_met : [];
  for (const [id, result] of Object.entries(exact)) {
    if (mustMet.includes(id) && result !== 'met') errors.push(`${id}: exact result contradicts must_met`);
    if (mustNot.includes(id) && result === 'met') errors.push(`${id}: exact result contradicts must_not_met`);
    if (checkpoint.all_completion_met === true && result !== 'met') errors.push(`${id}: exact result contradicts all_completion_met=true`);
  }
  const requiredMet = new Set([...mustMet, ...Object.entries(exact).filter(([, value]) => value === 'met').map(([id]) => id)]);
  if (checkpoint.all_completion_met === false && COMPLETIONS.every(id => requiredMet.has(id))) {
    errors.push('Six required met results contradict all_completion_met=false');
  }
  return errors;
}
```

정확한 상태 비교의 핵심 테스트 예:

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { newInput, clarifying } from '../candidate/tests/fixtures.mjs';
import { compareCheckpoint } from '../evaluation/expectations.mjs';

test('exact not_met must not accept undetermined', () => {
  const output = clarifying(newInput());
  output.completion.find(c => c.id === 'F01-C03').result = 'undetermined';
  const checkpoint = {
    scope: 'supported', decision: 'clarifying', next_action: 'ask_user',
    all_completion_met: false, must_not_met: ['F01-C03'],
    completion_results: { 'F01-C03': 'not_met' }
  };
  const comparison = compareCheckpoint({ checkpoint, output, semantic: { status: 'undetermined' } });
  assert.equal(comparison.status, 'failed');
  assert.ok(comparison.mismatches.some(row => row.field === 'completion_results.F01-C03'));
  assert.equal(comparison.semantic.status, 'undetermined');
  delete checkpoint.completion_results;
  assert.equal(compareCheckpoint({ checkpoint, output }).status, 'passed');
});
```

완료 조건: 정확한 결과 차이는 검출하고, 기존 평가 자료의 허용 범위는 바꾸지 않는다. 비교기의 통과를 의미 검토 통과로 승격하지 않는다.

## Task 4 — 자료·기대값·평가자 지침 고정

**Files:** `data/c03-development-plan.json`, `data/inputs/C03-D01.json`–`C03-D12.json`, `data/private/c03-checkpoints.json`, `docs/semantic-review-rules.md`, `records/execution-freeze.json` 생성.

- [ ] 사례 전문을 Source로 옮긴다. 각 입력은 current new_request + previous=null의 독립 개발 스냅샷이며 A01 같은 과거 AI 메시지는 제공 자료로 다룬다. 현재 연결 코드가 요구하는 request/turn/runtime 필드를 빠짐없이 채운다.
- [ ] 사례마다 C03/C04 및 필요한 C01/C02의 정확한 값을 completion_results로 명시한다. ready 사례는 all_completion_met=true, 질문 사례는 false로 고정한다. 질문 사례에서 C06까지 임의 동일값으로 강제하지 않는다.
- [ ] 각 사례에 원문 근거, 질문으로 해결할 결정, 금지한 추론, 허용 표현 차이를 기록한다. 범위 밖이나 사용자 중단과 혼동하지 않는다.
- [ ] 계획량을 12종×3회=36개 출력으로, 교차 의미 대조를 D01/D04/D11로 고정한다. 초안 상태의 U05 선택이 반영되기 전에는 이 파일들을 실행 기준으로 동결하지 않는다.
- [ ] AI 평가 지침에 C03의 세 요소를 같은 문구로 넣는다. M05는 완료 판단, M06은 근거의 실제 채택을 담당하며, 같은 원인을 여러 모델 오류로 합산하지 않는다.
- [ ] 다른 검토자 초안을 보기 전에 각 결과를 별도 파일에 보존하도록 배정한다. 입력·출력 SHA, 실제 자동/기대 보고서, Source 행, JSON pointer를 묶는다.

완료 조건: 원문·기대값·지침의 모순이 없고 모델 입력에 기대 정답·미제공 답변이 섞이지 않는다. 서술형 의미는 기계적 JSON 검사만으로 확정하지 않는다.

## Task 5 — 실행기 연결·사전 검사·실제 시험

**Files:** `evaluation/replay.mjs`, `tests/replay.test.mjs`를 새 계획에 맞춰 보완하고 새 `records/`, `execution/`, `analysis/reviews/`를 사용한다.

- [ ] 기존 replaySnapshots의 재시도 금지·배타 쓰기·기록 실패 후 정지·worker 정리·원바이트 보존을 재사용한다. CLI에 박힌 12건/기존 계획 식별자를 새 고정 계획의 36건/식별자와 맞추며, 결과 수를 코드 여러 곳에 별도로 복제하지 않는다.
- [ ] 실제 호출 없는 합성 시험으로 36칸 일정, 정상 결과, 출력 오류, 전송 실패, 기록 실패, 고정 파일 불일치, 중단을 확인한다. 시작 수·원출력 수·미실행 수·최종 집계가 일치해야 한다.
- [ ] 현재 실행 경로의 모델·설정·도구 차단·빈 작업 폴더·설치 파일 해시를 다시 기록한다. 이전 preflight 결과를 새 실제 관측으로 복사하지 않는다. 원문·후보·사전 기준과 실제 검증 기록을 해시로 고정한다.
- [ ] 모든 사전 검사가 통과한 뒤 계획한 36건을 각 한 번 호출한다. 최대 동시 실행은 기존과 같은 3으로 계획한다. 실패를 고쳐 재호출하지 않는다. 기술/기록 오류에서 아직 시작하지 않은 호출은 멈추고, 독립적인 출력 품질 실패는 원본을 남겨 계획된 나머지 관측과 구분한다.
- [ ] 토큰은 기록하되 임의 호출 시간·비용 상한을 추가하지 않는다. 실제 서비스 제한이나 사용자 중단은 지킨다. 이번 단위는 스냅샷 시험이므로 실제 질문 전달·상태 채택·후속 검토 실행은 0이다.

실제 명령은 이 단계에서 CLI와 고정 파일 경로를 맞춘 뒤 기록한다. **기존 0.3의 evaluation/replay.mjs를 지금 재실행하는 명령으로 대신하지 않는다.** 현재 문서는 구현 전이므로 아직 검증되지 않은 새로운 실행 명령을 작동한다고 제시하지 않는다.

## Task 6 — 결과 대조와 사용자 검토

**Files:** 새 `records/development-metrics.json`, `docs/results-and-next.md`, `docs/user-review-list.md`, `docs/resume.md`, 최종 원본 보존 검사 기록.

- [ ] 코드 검사, 자동 규칙, 정확한 기대값, AI 의미 대조, 사용자 최종 판단을 별도로 집계한다. 36고유 출력과 54AI검토 단위/432M행을 혼동하지 않는다.
- [ ] 동일 입력 3회와 D01/D02 동등 표현, D03/D04·D09/D10·D11/D12 조건 변경 쌍을 구별한다. 같은 오답 3회를 일관성 통과로 처리하지 않는다.
- [ ] 필수 출력·정확한 상태·의미 대조에 실패/유보/미실행이 있으면 현재 단위의 최종 통과를 확정하지 않는다. 실패를 성공할 때까지 재실행하거나 실행 뒤 정답을 바꾸지 않는다.
- [ ] 사용자에게는 기준 선택이 필요한 차이와 대표 출력의 원문 대조를 목록으로 전달한다. 확인하지 않은 사례까지 승인한 것으로 기록하지 않는다.
- [ ] C03 개발 단위 확인과 F01 전체/N03 전체 대화 통과를 분리하고, 새 평가 자료의 전체 대화 실행을 다음 작업으로 남긴다. 원본·모든 실패·새 산출물의 해시와 재개 경로를 확인한다.

이 계획의 현재 산출물은 MD와 문서 검사 기록이다. 위 체크박스는 앞으로의 구현·시험 작업이므로 이번 기획만으로 완료 처리하지 않는다.
