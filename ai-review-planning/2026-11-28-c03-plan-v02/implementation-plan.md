# F01 C03 A안 후속 구현 계획 0.2

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans or superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox syntax. **이번 요청은 기획만이다. 아래 작업을 실행하거나 새 작업자를 생성하지 않는다.**

**Goal:** 사용자가 선택한 C03 A안을 공통 정의·대상 프롬프트·자동 검사·평가 기준에 일치시키고, 부족·충돌·충분한 요청에 대한 판단을 구분한다.

**Architecture:** 공통 규칙 JSON과 기존 렌더러를 재사용한다. V06은 필요한 구조 조건을 검사하고, checkpoint는 정확한 상태를 비교하며, 의미 충분성은 원문 대조와 사용자 최종 판단으로 확인한다. 기대값은 호출 전에 검사하고 대상 모델 입력과 분리한다.

**Tech Stack:** 현재 Node.js의 `.mjs`/node:test, JSON/Markdown, 기존 Codex App Server 연결. 신규 설치를 전제로 하지 않는다.

## 작업 위치와 변경 지도

보존할 원본은 `<WORKSPACE>/ai-review-implementations/2026-11-27-n02-f01-v03`이다. 향후 새 후보 위치는 `<WORKSPACE>/ai-review-implementations/2026-11-28-n02-f01-v04`로 제안한다. 실제 착수일이나 기존 폴더 존재 여부에 따라 덮어쓰지 않는 새 경로를 선택하고 기록한다. 아래 상대 경로는 모두 그 새 후보 기준이다.

| 파일 | 앞으로 할 변경 |
|---|---|
| candidate/basis/f01-rules-v05.json | 기존 0.4에서 C03 정의·보조 문구·최소 구조·버전만 개정 |
| candidate/src/rules.mjs | 로딩 경로를 v05로 연결. 기존 renderSharedRules 유지 |
| candidate/basis/f01-contract-v03/prompts.md | 버전·링크·공통 블록 교체 |
| candidate/docs/core-rules-v05.md | 실제 변경·기존 규칙 유지·자동 검사 한계 기록 |
| candidate/src/contract.mjs | V06 최소 조건 루프에 자기 open blocking 검사 연결 |
| evaluation/expectations.mjs | completion_results 정의·비교, definitionErrors 공개 |
| evaluation/replay.mjs | 전체 checkpoint 사전 검사, 새 계획·기록 문구·고정 파일 연결 |
| tests/core-rules.test.mjs | 버전/최소 조건 기대값과 대상·평가 지침의 문구 일치 검사 |
| tests/c03-contract.test.mjs | C03 새 오류·정상 구조 검사 |
| tests/c03-expectations.test.mjs | 정확한 상태와 모순 정의 검사 |
| tests/replay.test.mjs | 마지막 checkpoint 오류에서도 모델 0회, 기존 기록 실패·중단·보존 검사 |
| docs/semantic-review-rules.md | 공통 규칙과 C03 평가 지침을 포함하는 0.3 작성 |
| data/replay-plan.json | 12종×3회 고정 일정. 실제 데이터 동결은 향후 단계 |
| data/inputs/, data/private/ | 새 Source 전문·최초 입력과 분리한 state/checkpoint |
| records/, execution/, analysis/reviews/, docs/ | 새 작업·사전 검사·실제 실행·대조·사용자 확인 이력. 과거 결과와 분리 |

## Task 1 — 선택 기록과 별도 후보 준비

- [ ] 새 기록에 `U05=A, source=2026-11-28 current user request`를 남긴다. A/B를 다시 묻지 않는다. 과거 U01–U04·출력 승인과 구현/실제 실행 요청은 별개로 기록한다.
- [ ] 보존 원본과 이 기획의 해시를 기록한다. 후보·검사·평가 모듈과 검사에 필요한 원본 basis 자료를 새 폴더로 복사한다. 과거 execution/analysis를 새 실행 결과로 복사하지 않는다. 기존 data/docs를 참고할 때는 이전 버전 자료임을 표시한다.
- [ ] 원본과 동등한 복사 상태에서 아래 기준 검사를 먼저 실행하고 원 로그를 새 records에 저장한다. 현재 기록의 기준은 145개 통과이며, 실패 시 복사 누락·환경 문제와 기존 실패를 구분한다.

실행 위치는 **향후 새 후보 폴더**다. 명령은 모델 호출 없는 코드 검사이며 이번 기획에서는 실행하지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/tests/*.test.mjs candidate/transport/*.test.mjs tests/*.test.mjs
```

이 작업 폴더는 기존 기록상 Git 저장소가 아니다. 기획을 수행하기 위해 저장소를 초기화하거나 원본을 이동·삭제하지 않는다.

## Task 2 — 공통 정의와 프롬프트 동기화

- [ ] [적용 명세의 C03-R01–R09](c03-application-spec.md)를 새 공통 JSON의 기존 completion/ completion_rules 위치에 반영한다. C03 최소 조건은 같은 명세의 JSON을 사용한다.
- [ ] `candidate/src/rules.mjs`의 `new URL('../basis/f01-rules-v04.json', import.meta.url)`을 v05 경로로 바꾼다. 렌더러를 복제하지 않는다.
- [ ] 후보/규칙/프롬프트 버전은 N02-F01-0.4/F01-RULES-0.5/F01-PROMPT-0.5로 바꾸고 F01-CONTRACT-0.3은 유지한다.
- [ ] `renderSharedRules()` 결과를 대상 프롬프트와 새 의미 대조 지침의 공통 블록에 넣는다. 두 문서의 고정 문구가 같은지 검사한다. 옛 버전 문서 자체는 보존한다.
- [ ] 기존 `tests/core-rules.test.mjs`의 버전·C03 최소 조건 기대값만 계획에 맞게 개정한다. C01/C02·V05 등 관련 없는 기대값을 느슨하게 바꾸지 않는다.

기존 테스트에 추가할 연결 검사 핵심은 다음과 같다. `rulesApi`, `readFileSync`, `assert`는 기존 파일의 변수를 사용한다.

```js
const shared = rulesApi.renderSharedRules();
const targetPrompt = readFileSync(new URL('../candidate/basis/f01-contract-v03/prompts.md', import.meta.url), 'utf8');
const reviewerPrompt = readFileSync(new URL('../docs/semantic-review-rules.md', import.meta.url), 'utf8');
assert.ok(targetPrompt.includes(shared));
assert.ok(reviewerPrompt.includes(shared));
assert.equal(rulesApi.RULES.contract_version, 'F01-CONTRACT-0.3');
assert.deepEqual(rulesApi.RULES.completion_minimums.find(r => r.id === 'F01-C03'), {
  id: 'F01-C03',
  required_summary_fields: ['expected_result', 'done_criteria'],
  forbidden_open_blocking_kind: null,
  forbid_own_open_blocking: true
});
```

이 검사는 기존 고정 text 블록 안에 렌더 결과가 실제 포함됐는지 확인하는 검사를 대체하지 않는다. 문서의 설명 부분에만 문구를 붙여 통과시키지 않는다. 의미 대조 지침의 블록도 실제 평가자에게 전달되는 본문에 포함되는지 연결 지점에서 확인한다.

## Task 3 — V06의 두 공백과 정상 경로

- [ ] 아래 테스트를 새 tests/c03-contract.test.mjs에 작성한다. 새 두 오류 검사는 기존 후보에서 실패해야 하고, 정상 경로 검사는 기존 후보에서도 통과해야 한다.
- [ ] 적용 명세의 V06 루프를 사용해 공통 JSON의 최소 조건과 forbid_own_open_blocking을 읽는다. C03을 별도 하드코딩한 중복 규칙으로 만들지 않는다.
- [ ] [검사 행렬 S01–S10](evaluation-plan.md)의 남은 정상·오류 조건을 확인한다. 출처·이전 보존·전체 준비 검사도 기존 담당 검사로 유지한다.

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { bytes, newInput, ready, clarifying, snapshot, initialState } from '../candidate/tests/fixtures.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';

function v06(input, output) {
  const result = validateModelOutput({
    inputBytes: bytes(input), outputBytes: bytes(output),
    runtimeSnapshot: snapshot(input), state: initialState()
  });
  return result.automatic.checks.find(c => c.id === 'V06').result;
}
test('C03 met requires expected_result', () => {
  const input = newInput(); const output = ready(input);
  output.summary.expected_result = [];
  assert.equal(v06(input, output), 'failed');
});
test('C03 met cannot reference its own open blocking unknown', () => {
  const input = newInput(); const output = clarifying(input);
  output.completion.find(c => c.id === 'F01-C03').unknown_ids = ['N001'];
  assert.equal(v06(input, output), 'failed');
});
test('unresolved goal alone does not invalidate a clear C03', () => {
  const input = newInput(); const output = clarifying(input);
  assert.equal(output.completion.find(c => c.id === 'F01-C03').result, 'met');
  assert.equal(output.completion.find(c => c.id === 'F01-C04').result, 'not_met');
  assert.equal(v06(input, output), 'passed');
});
```

위 합성 출력은 검사기 제어를 확인하는 자료다. C03 문장이 실제 사용자 뜻에 맞는지는 이 단위 테스트로 판정하지 않는다.

## Task 4 — 정확한 기대값과 사전 정의 검사

- [ ] 기존 `definitionErrors(checkpoint)`를 export해 출력 없이도 기대 정의를 검사할 수 있게 한다. 기존 필수 필드와 오류 반환 방식은 유지한다.
- [ ] allowed에 `completion_results`를 추가하고 아래 보조 검사를 호출한다. 호출 위치는 definitionErrors의 객체 확인 이후, 반환 전이다.
- [ ] 기존 비교 함수의 completion Map 생성 이후 정확한 필드 행을 추가한다. definition_errors가 있으면 이전처럼 unavailable로 반환한다.
- [ ] E01–E08의 모든 정상·불일치·정의 모순을 tests/c03-expectations.test.mjs에 기록한다. 특히 기존 must_not_met의 두 상태 허용을 유지한다.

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

definitionErrors에 추가할 호출은 `errors.push(...completionResultErrors(checkpoint))`이다. `isObject`와 `COMPLETIONS`는 현재 모듈의 것을 사용한다. compareCheckpoint의 정확한 비교 행은 다음과 같다.

```js
for (const [id, expected] of Object.entries(checkpoint.completion_results ?? {})) {
  const actual = completion.get(id) ?? null;
  add(`completion_results.${id}`, expected, actual, available && actual === expected);
}
```

핵심 회귀 테스트의 실행 가능한 예시는 다음과 같다. 나머지 행렬은 각 변형을 별도 테스트로 추가하고 실패 원인을 구분해 기록한다.

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import { newInput, clarifying } from '../candidate/tests/fixtures.mjs';
import * as expectations from '../evaluation/expectations.mjs';

const { compareCheckpoint } = expectations;

test('checkpoint definitions can be validated without a model output', () => {
  assert.equal(typeof expectations.definitionErrors, 'function');
  assert.deepEqual(expectations.definitionErrors({
    scope: 'supported', decision: 'clarifying', next_action: 'ask_user',
    all_completion_met: false, must_not_met: ['F01-C03'],
    completion_results: { 'F01-C03': 'not_met' }
  }), []);
});

test('exact not_met rejects undetermined without changing legacy behavior', () => {
  const output = clarifying(newInput());
  output.completion.find(c => c.id === 'F01-C03').result = 'undetermined';
  const checkpoint = {
    scope: 'supported', decision: 'clarifying', next_action: 'ask_user',
    all_completion_met: false, must_not_met: ['F01-C03'],
    completion_results: { 'F01-C03': 'not_met' }
  };
  const compared = compareCheckpoint({ checkpoint, output, semantic: { status: 'undetermined' } });
  assert.equal(compared.status, 'failed');
  assert.ok(compared.mismatches.some(r => r.field === 'completion_results.F01-C03'));
  assert.equal(compared.semantic.status, 'undetermined');
  delete checkpoint.completion_results;
  assert.equal(compareCheckpoint({ checkpoint, output }).status, 'passed');
});
```

## Task 5 — 실행 전에 전체 기대 정의 검사

현재 실행기는 모델 출력 이후에 compareCheckpoint를 호출한다. 새로운 private checkpoint를 검사하지 않고 그대로 이 경로로 보내면 정의 오류를 늦게 알게 된다.

- [ ] replay 모듈의 import에 definitionErrors를 포함한다. worker를 시작하기 전 전체 일정의 checkpoint를 검사하고 준비 보고서를 기록한다.
- [ ] 하나라도 읽기·고정 파일·정의 오류가 있으면 보고서를 남긴 뒤 모델 0회 상태로 종료한다. 실제 출력의 failed로 집계하지 않는다. 준비 보고서 저장 실패도 호출을 차단한다.
- [ ] tests/replay.test.mjs의 기존 fixture 구성을 사용해 마지막 일정에만 모순 정의를 넣고, 앞 일정까지 포함해 모델 함수 호출 수가 0인지 확인한다. 준비 기록에는 계획 수·not_run·정의 오류가 남아야 한다.

삽입 위치는 replaySnapshots의 `results` 생성 다음, 어떤 worker도 시작하기 전이다. 기존의 writeJson/readFile/within/parseBytes/verify를 사용한다. 코드의 throw는 준비 실패이므로 이 경로에서 execution/summary.json이 없더라도 준비 보고서로 관측을 끝냈음을 명시한다.

```js
const definitionRows = [];
for (const slot of plan.schedule) {
  try {
    await verify();
    const privateData = parseBytes(await readFile(within(root, slot.private_ref)));
    const errors = definitionErrors(privateData.checkpoint);
    definitionRows.push({ replay_id: slot.replay_id, status: errors.length ? 'unavailable' : 'passed', errors });
  } catch (error) {
    definitionRows.push({ replay_id: slot.replay_id, status: 'unavailable', errors: [error.message] });
  }
}
const definitionReport = {
  kind: 'f01_checkpoint_definition_preflight',
  status: definitionRows.every(row => row.status === 'passed') ? 'passed' : 'failed',
  planned_outputs: plan.planned_outputs,
  model_started: 0,
  observed_outputs: 0,
  not_run: plan.planned_outputs,
  rows: definitionRows
};
await writeJson(path.join(runDirectory, 'expectation-preflight.json'), definitionReport);
if (definitionReport.status !== 'passed') {
  throw new Error('Checkpoint preparation failed; no model was started. See expectation-preflight.json');
}
```

이 스니펫은 **기대 정의**를 검사한다. 전체 입력 Source/런타임/state의 완전성 검사는 자료 동결 전 별도 사전 검사로 모든 일정에 수행하고, 각 호출 직전 기존 validateInput과 hash 검증을 유지한다. 위 사전 보고서가 passed라고 실제 출력이 관측됐다고 집계하지 않는다.

## Task 6 — 자료·실행 연결·보고 기준 고정

- [ ] [평가 기획](evaluation-plan.md)의 Source 전문과 정확한 기대값을 입력·private 파일로 분리한다. 각 입력은 최초 상태이며 state는 기존 initialState 형식, accepted_output=null이다.
- [ ] case_id는 C03-D01–C03-D12, replay_id는 DEV-C03-D01-R1-T001 형식으로 만들고 12종별 3회·attempts=1을 검사한다. 입력의 request/turn 식별자는 일정과 실제 파일에 일치시킨다.
- [ ] data/replay-plan.json의 새 kind를 `f01_v04_c03_development_snapshot_plan`으로 둔다. planned_outputs는 12종×3회의 schedule 길이와 같아야 하며 중복·누락을 거부한다. CLI의 기존 v03/12건 조건과 필수 freeze 파일 목록을 새 plan/규칙 v05에 맞춘다.
- [ ] runtime 기록의 state_origin을 “synthetic first-request snapshots; no prior output adopted”에 해당하는 실제 내용으로 바꾼다. authorization_source에는 **향후 실제 실행 요청의 근거**를 기록한다. 현재의 기획 전용 요청을 실제 실행 승인으로 쓰지 않는다. 임시 폴더 이름 등 버전 표식도 새 후보와 맞춘다.
- [ ] 입력·private 기대값·공통 정의·대상/평가 프롬프트·코드·환경 관측을 고정 목록에 포함한다. 모델에 넘기는 값은 instructions와 실제 inputBytes뿐이며 private checkpoint를 섞지 않는다.
- [ ] 전체 로컬 검사를 실행해 새 총수와 실패 원본을 기록한다. 테스트의 상태를 맞추려 원출력이나 관측 후 기대값을 수정하지 않는다.
- [ ] 실제 평가가 요청된 단계에서 고정 36칸을 한 번씩 실행한다. 36개 출력/54개 AI 검토 단위/432개 M행·사용자 확인을 각각 보고한다. 실패·미실행·판단 유보를 분리한다.
- [ ] 결과·검토 목록·재개 기록과 보존 해시를 새 폴더에 남긴다. 기존 0.3과 과거 N03 결과는 그대로 둔다.

국소 확인 명령은 향후 새 후보 폴더에서 다음과 같다. 실제 테스트 파일을 구현한 이후 실행한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test tests/c03-contract.test.mjs tests/c03-expectations.test.mjs tests/core-rules.test.mjs tests/replay.test.mjs
```

예상 결과는 새 오류 검사와 기존 정상 검사가 모두 통과하는 것이다. 이후 Task 1의 전체 명령으로 회귀를 확인한다. 실제 모델 실행 명령은 새 CLI·권한 근거·고정 파일 검사가 구현된 단계에서 기록한다. 지금 옛 replay 명령을 새 계획의 실행 명령처럼 제공하지 않는다.

## 완료와 현재 상태

이번에 완료할 것은 선택 기록과 문구·구조 검사·정확 비교·평가 준비·관측/의미 완료 조건의 기획이다. 위 구현 체크박스는 모두 미래 작업으로 남긴다. 문서 검사 결과와 실제 제품 코드 검사·모델 관측을 혼동하지 않는다.

현재 추가 선택 질문은 없다. 다음 구현 요청을 받으면 U05를 다시 확인하지 않고 이 계획을 이어가며, 실제 평가와 최종 의미 판단은 해당 단계의 요청·근거에 따라 처리한다.
