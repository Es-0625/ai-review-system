import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test, {after} from 'node:test';
import {pathToFileURL} from 'node:url';
import {syncBuiltinESMExports} from 'node:module';
import {originals as priorOriginals, fullInstructions, targetRoles, unchangedRoles} from '../../wholeflow-stage-evaluation-v01/prompt-overlay/materials.mjs';
import {ArtifactStore, readArtifact, sha256, jsonBytes} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {syntheticReady, meaningRows} from '../../wholeflow-f01-stage-contract-v01/tests/support.mjs';
import {prepareLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
import {validateModelOutput} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {meaningSchema} from '../../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {fixture as baselineFixture} from '../../wholeflow-baseline-workflow-proposal-v06/fixtures.mjs';
import {meaningRequest, validateBaselineMeaning, reviewProjection, IDS} from '../../d07-meaning-policy-v05/baseline-contract.mjs';
import {makeM07Verdicts} from '../../general-m07-candidate-proposal-v02/candidate/test/m07-fixtures.mjs';
import {makeM07AssessmentV03} from '../../general-m07-candidate-proposal-v02/candidate/test/m07-general-fixtures.mjs';
import {validateMeaningResponse} from '../../d07-meaning-policy-v05/index.mjs';

const root = path.resolve(import.meta.dirname, '..'), base = path.dirname(root);
const load = async relative => {
  const file = path.join(root, relative);
  assert.ok(fs.existsSync(file), `Task 3 artifact missing: ${relative}`);
  return import(pathToFileURL(file).href);
};
const read = ref => JSON.parse(readArtifact(ref, {roots: [base, process.env.TASK03_PROOF_DIR]}));
const bytes = ref => readArtifact(ref, {roots: [base, process.env.TASK03_PROOF_DIR]});
const known = priorOriginals();
const marker = '[EVIDENCE-DIRECTION-0.1]', boundaryMarker = '[M1-SEMANTIC-BOUNDARY-0.1]';
function directory() {
  assert.ok(process.env.TASK03_PROOF_DIR);
  return fs.mkdtempSync(path.join(process.env.TASK03_PROOF_DIR, 'c'));
}
function request(role, payload = {sources: [{id: 'SYNTHETIC', lines: [{n: 1, text: 'Authored transport fixture only.'}]}], source_id_map: []}) {
  const inputBytes = jsonBytes(payload);
  return {...structuredClone(known[role]), inputBytes, input_sha256: sha256(inputBytes)};
}
async function f01Request(role, requestId = null) {
  const fixture = syntheticReady();
  if (requestId) fixture.input.request_id = fixture.output.request_id = fixture.state.request_id = requestId;
  const args = {inputBytes: jsonBytes(fixture.input), outputBytes: jsonBytes(fixture.output), runtimeSnapshot: fixture.runtimeSnapshot, state: fixture.state};
  args.automaticReport = validateModelOutput(args);
  const {makeBoundReviewRequest} = await load('policy/request-binding.mjs');
  const inputBytes = role === 'f01_generation' ? args.inputBytes : jsonBytes(makeBoundReviewRequest(args, {slot_id: 'SYNTHETIC-SLOT', event_number: 1, mandatory_semantics: []}, prepareLocalBundle({contractVersion: 'F01-CONTRACT-0.4', executionMode: 'local_replay'})));
  return {inputBytes, input_sha256: sha256(inputBytes), system: fs.readFileSync(path.join(base, 'wholeflow-f01-stage-contract-v01/prompts', role === 'f01_generation' ? 'generation.txt' : 'meaning.txt'), 'utf8'), outputSchema: role === 'f01_generation' ? JSON.parse(fs.readFileSync(path.join(base, 'wholeflow-f01-stage-contract-v01/schema/output.json'))) : structuredClone(meaningSchema)};
}
async function fixture(config = {}) {
  const {createPromptOverlayFactory} = await load(config.integrated ? 'prompt.mjs' : 'prompt-overlay/index.mjs');
  const dir = config.dir ?? directory(), seen = [], control = {status: 'passed', authorized: true, action: 'none', source_bindings: 'passed', local_proof: 'passed', environment: 'passed'};
  const factory = createPromptOverlayFactory({directory: path.join(dir, 'transports'), traceDirectory: path.join(dir, 'prompt-traces'), ...(config.integrated ? {attributionDirectory: path.join(dir, 'attribution')} : {}), roots: [dir], workingDirectory: dir, executionMode: 'simulation', readCurrent: async () => ({...control}), readCurrentSync: () => ({...control}), localRunnerFactory: async context => async args => {
    const input = Buffer.from(args.inputBytes), payload = JSON.parse(input.toString('utf8').split('\n\n').slice(1).join('\n\n'));
    seen.push({context, input, payload, instructions: args.instructions});
    await args.onEvent?.({type: 'turn_started', dispatch_count: 1, acknowledged: true});
    const output = config.output?.(context.role, payload) ?? {synthetic: true, role: context.role};
    const response = {outputBytes: jsonBytes(output), transport: {status: 'completed', spawn_count: 0, turn_start_dispatch_count: 1, turn_start_acknowledged_count: 1, start_uncertain: false}, usage: {input_tokens: 0, output_tokens: 0}};
    if (config.stop) control.authorized = false;
    if (config.fail) throw Object.assign(new Error('Authored late output failure'), {code: 'SYNTHETIC_FAILURE', response});
    return response;
  }});
  return {dir, seen, control, factory, store: new ArtifactStore(path.join(dir, 'external'))};
}
async function invoke(f, role, req = request(role), context = {}) {
  const ctx = {role, arm: role.startsWith('baseline_') ? 'baseline' : 'candidate', ...context};
  const transport = await f.factory.factory(ctx), response = await transport.invoke(req);
  return {req, response, transport, trace: read(f.factory.traceRecords().at(-1).trace_ref), traceRef: f.factory.traceRecords().at(-1).trace_ref};
}
function finish(f) {
  const originalFactoryRef = f.factory.finish(), promptSummaryRef = f.factory.finishTrace(originalFactoryRef);
  const attributionSummaryRef = f.factory.finishAttribution?.(originalFactoryRef, promptSummaryRef);
  return {originalFactoryRef, promptSummaryRef, attributionSummaryRef};
}
function altered(f, ref, transform) {
  const value = read(ref); transform(value);
  return f.store.append('authored-mutated-record', value);
}

test('four role blocks use exact shared policy and original evidence direction with unchanged source schemas', async () => {
  const material = await load('prompt-overlay/materials.mjs'), contract = await load('prompt-overlay/contract.mjs'), policy = await load('policy/materials.mjs');
  const inspected = contract.inspectPromptBindings(), original = material.originals();
  assert.deepEqual(material.targetRoles, targetRoles); assert.deepEqual(material.unchangedRoles, unchangedRoles);
  assert.deepEqual(Object.keys(inspected.blocks), targetRoles); assert.equal(Object.hasOwn(inspected, 'block'), false);
  assert.equal(Object.isFrozen(inspected.blocks), true);
  assert.deepEqual(original, known);
  const evidence = fs.readFileSync(path.join(base, 'wholeflow-prompt-overlay-v03/evidence-direction.txt'), 'utf8');
  for (const role of targetRoles) {
    const block = inspected.blocks[role], binding = inspected.bindings.roles[role];
    assert.equal(block, material.roleBlock(role)); assert.ok(block.startsWith(evidence + '\n\n'));
    assert.ok(block.endsWith(policy.renderRolePolicy(role))); assert.equal(block.split(marker).length - 1, 1);
    assert.equal(block.split(boundaryMarker).length - 1, 1); assert.equal(bytes(binding.text_ref).toString('utf8'), block);
    assert.equal(binding.overlay_sha256, sha256(block)); assert.equal(binding.schema_sha256, sha256(JSON.stringify(known[role].outputSchema, null, 2)));
    assert.deepEqual([...block.matchAll(/^(J\d{2}):/gmu)].map(m => m[1]), role.endsWith('_meaning') ? ['J01', 'J02', 'J03', 'J04', 'J05', 'J08', 'J09'] : []);
    assert.equal(/^SB06:/mu.test(block), role.endsWith('_meaning'));
  }
  assert.match(inspected.blocks.baseline_meaning, /J08.*review/);
  assert.ok(original.baseline_meaning.system.includes('최종 반환은 제공된 M1-BASELINE-MEANING-0.1 전체 스키마다.'));
  assert.ok(original.baseline_meaning.system.includes('없는 F01 결과를 만들지 않는다.'));
});

for (const role of targetRoles) test(`${role}: actual synthetic wire, snapshot, stored trace and replay bind exact package and payload`, async () => {
  const f = await fixture(), req = request(role), before = Buffer.from(req.inputBytes), result = await invoke(f, role, req, {turn_id: 'T001', turn_index: 1});
  const {inspectPromptBindings, readPromptTrace, readPromptTraceSummary} = await load('prompt-overlay/index.mjs'), inspection = inspectPromptBindings(), binding = inspection.bindings.roles[role];
  const full = fullInstructions(known[role].system + '\n\n' + inspection.blocks[role], known[role].outputSchema);
  assert.deepEqual(result.req.inputBytes, before); assert.deepEqual(result.req.outputSchema, known[role].outputSchema);
  assert.equal(result.trace.overlay_applied, true); assert.equal(bytes(result.trace.original_system).toString('utf8'), known[role].system);
  assert.equal(bytes(result.trace.effective_system).toString('utf8'), known[role].system + '\n\n' + inspection.blocks[role]);
  assert.equal(bytes(result.trace.full_instructions).toString('utf8'), full); assert.equal(f.seen[0].instructions, full);
  assert.equal(result.trace.original_system.sha256, binding.original_system_sha256); assert.equal(result.trace.schema.sha256, binding.schema_sha256);
  assert.equal(result.trace.full_instructions.sha256, binding.full_instructions_sha256); assert.equal(result.trace.effective_system.sha256, binding.effective_system_sha256);
  assert.deepEqual(bytes(result.trace.input), before); assert.deepEqual(f.seen[0].payload, JSON.parse(before));
  assert.equal(Object.hasOwn(f.seen[0].payload, 'meaning_judgment_policy'), false);
  assert.deepEqual(bytes(result.trace.saved_wire.output), Buffer.from(result.response.outputBytes));
  assert.equal(readPromptTrace({ref: result.traceRef, roots: [f.dir], expectedContext: {role, arm: role.startsWith('baseline_') ? 'baseline' : 'candidate', index: 1, turn_index: 1, turn_id: 'T001'}, expectedTransportRef: result.response.transport_record}).status, 'passed');
  const refs = finish(f), summary = readPromptTraceSummary({ref: refs.promptSummaryRef, roots: [f.dir], originalFactoryRef: refs.originalFactoryRef});
  assert.equal(summary.status, 'passed'); assert.equal(summary.summary.actual_model_calls, 0); assert.equal(summary.summary.simulated_model_calls, 1);
  assert.equal(f.seen.length, 1); assert.equal(result.trace.automatic_retries, 0); assert.ok(read(refs.originalFactoryRef).roles[0].control_observations.length > 0);
  await assert.rejects(result.transport.invoke(req));
});

for (const branch of ['clarifying', 'review']) test(`baseline ${branch}: full understanding schema and review-only eight-criterion contract survive unchanged`, async () => {
  const data = baselineFixture();
  if (branch === 'clarifying') Object.assign(data.output, {status: 'clarifying', review: null, questions: [{id: 'Q1', text: 'Authored required scope?', options: [], recommendation: null, needed_decision: 'Authored scope'}], blockers: [{item: 'scope', reason: 'Authored missing scope', source_refs: [data.ref]}]});
  const inputBytes = jsonBytes(data.input), outputBytes = jsonBytes(data.output), payload = meaningRequest({inputBytes, outputBytes});
  const projected = branch === 'review' ? reviewProjection(data.input, data.output) : null;
  const response = {schema_version: 'M1-BASELINE-MEANING-0.1', input_sha256: sha256(inputBytes), output_sha256: sha256(outputBytes), understanding: IDS.map(check_id => ({check_id, status: 'aligned', reason: 'Authored structural fixture only.', source_quotes: [{source_id: 'SRC-0001', line: data.input.sources[0].lines[0].n, quote: data.input.sources[0].lines[0].text}], output_quotes: [{pointer: '/reason', quote: data.output.reason}]})), review: projected ? {verdicts: makeM07Verdicts(), m07_assessment: makeM07AssessmentV03(projected.input, projected.output)} : null, user_final: 'not_run', approval_expanded: false};
  validateBaselineMeaning({inputBytes, outputBytes, response});
  const f = await fixture({output: () => response}), result = await invoke(f, 'baseline_meaning', request('baseline_meaning', payload));
  assert.deepEqual(JSON.parse(result.response.outputBytes), response); assert.deepEqual(f.seen[0].payload, payload);
  assert.deepEqual(read(result.trace.schema), known.baseline_meaning.outputSchema);
  assert.equal(known.baseline_meaning.outputSchema.properties.schema_version.const, 'M1-BASELINE-MEANING-0.1');
  assert.ok(known.baseline_meaning.outputSchema.properties.understanding); assert.ok(known.baseline_meaning.outputSchema.properties.review);
  assert.equal(response.understanding.length, 8); assert.equal(response.review?.verdicts.length ?? 0, branch === 'review' ? 8 : 0);
  assert.equal(Object.hasOwn(payload, 'meaning_judgment_policy'), false); finish(f);
});

for (const role of ['n05_meaning', 'baseline_meaning']) test(`row-status adapter: ${role} maps common J02 terminology to actual model row enums`, async () => {
  const material = await load('prompt-overlay/materials.mjs'), policy = await load('policy/materials.mjs');
  const inspection = (await load('prompt-overlay/index.mjs')).inspectPromptBindings();
  const enums = ['aligned', 'violation', 'undetermined'];
  assert.deepEqual(known.n05_meaning.outputSchema.properties.verdicts.items.properties.status.enum, enums);
  assert.deepEqual(known.baseline_meaning.outputSchema.properties.understanding.items.properties.status.enum, enums);
  assert.deepEqual(known.baseline_meaning.outputSchema.definitions.MeaningOutputV03.properties.verdicts.items.properties.status.enum, enums);
  const scope = (role === 'n05_meaning' ? material.n05MeaningScope : material.baselineMeaningScope) ?? '';
  assert.match(scope, role === 'n05_meaning' ? /J02[^\n]*provisionally_aligned[^\n]*verdicts\[\]\.status=aligned/u : /J02[^\n]*provisionally_aligned[^\n]*understanding\[\]\.status=aligned[^\n]*review\.verdicts\[\]\.status=aligned/u);
  assert.match(scope, /violation[^\n]*undetermined/u);
  assert.match(scope, /호스트[^\n]*provisionally_aligned/u);
  assert.ok(inspection.blocks[role].includes(scope));
  assert.ok(inspection.blocks[role].endsWith(policy.renderRolePolicy(role)));
  assert.equal(bytes(inspection.bindings.roles[role].text_ref).toString('utf8'), inspection.blocks[role]);
  if (role === 'baseline_meaning') {
    assert.match(scope, /review=null/u);
    assert.ok(policy.renderRolePolicy('f01_meaning').includes('J02:'));
    const request = JSON.parse((await f01Request('f01_meaning')).inputBytes), response = meaningRows(request);
    assert.ok(response.ai_rows.every(row => row.ai_result === 'provisionally_aligned'));
    assert.equal((await load('policy/request-binding.mjs')).validateBoundReview(request, response).response.ai_rows[0].ai_result, 'provisionally_aligned');
  }
});

test('row-status adapter: original candidate validator rejects provisionally_aligned in a fully bound verdict row', () => {
  const examples = JSON.parse(fs.readFileSync(path.join(base, 'general-m07-candidate-proposal-v02/candidate/fixtures/p1-examples.json')));
  const input = structuredClone(examples['EX-INPUT']), output = structuredClone(examples['EX-OUTPUT']);
  const inputBytes = jsonBytes(input); output.input_sha256 = sha256(inputBytes);
  const outputBytes = jsonBytes(output), response = {verdicts: makeM07Verdicts(), m07_assessment: makeM07AssessmentV03(input, output)};
  const args = {arm: 'candidate', inputBytes, outputBytes, response};
  assert.equal(validateMeaningResponse(args).status, 'passed', 'The complete original source/output/meaning fixture must be valid first');
  const bad = structuredClone(response); bad.verdicts[0].status = 'provisionally_aligned';
  const rejected = validateMeaningResponse({...args, response: bad});
  assert.equal(rejected.status, 'failed'); assert.ok(rejected.errors.some(error => /verdicts|enum|status/u.test(String(error))));
  assert.equal(response.verdicts[0].status, 'aligned');
});

for (const branch of ['clarifying', 'review']) test(`row-status adapter: baseline ${branch} retains meaningful full response and rejects row enum substitution`, () => {
  const data = baselineFixture();
  if (branch === 'clarifying') Object.assign(data.output, {status: 'clarifying', review: null, questions: [{id: 'Q1', text: 'Authored required scope?', options: [], recommendation: null, needed_decision: 'Authored scope'}], blockers: [{item: 'scope', reason: 'Authored missing scope', source_refs: [data.ref]}]});
  const inputBytes = jsonBytes(data.input), outputBytes = jsonBytes(data.output), projected = branch === 'review' ? reviewProjection(data.input, data.output) : null;
  const response = {schema_version: 'M1-BASELINE-MEANING-0.1', input_sha256: sha256(inputBytes), output_sha256: sha256(outputBytes), understanding: IDS.map(check_id => ({check_id, status: 'aligned', reason: 'Authored exact source/response structural regression.', source_quotes: [{source_id: 'SRC-0001', line: data.input.sources[0].lines[0].n, quote: data.input.sources[0].lines[0].text}], output_quotes: [{pointer: '/reason', quote: data.output.reason}]})), review: projected ? {verdicts: makeM07Verdicts(), m07_assessment: makeM07AssessmentV03(projected.input, projected.output)} : null, user_final: 'not_run', approval_expanded: false};
  const args = {inputBytes, outputBytes, response};
  const valid = validateBaselineMeaning(args);
  assert.equal(valid.status, 'passed'); assert.equal(valid.semantic_status, 'provisionally_aligned', 'Original host aggregate status remains distinct from model row status');
  for (const status of ['aligned', 'violation', 'undetermined']) {
    const allowed = structuredClone(response); allowed.understanding[0].status = status;
    assert.equal(validateBaselineMeaning({...args, response: allowed}).status, 'passed');
  }
  const badUnderstanding = structuredClone(response); badUnderstanding.understanding[0].status = 'provisionally_aligned';
  assert.throws(() => validateBaselineMeaning({...args, response: badUnderstanding}), /aligned|status|false/u);
  if (branch === 'review') {
    const badReview = structuredClone(response); badReview.review.verdicts[0].status = 'provisionally_aligned';
    assert.throws(() => validateBaselineMeaning({...args, response: badReview}), /verdicts|enum|status|Expected/u);
    assert.equal(response.review.verdicts[0].status, 'aligned');
  } else assert.equal(response.review, null);
  assert.equal(response.understanding[0].status, 'aligned');
});

test('main factory composes Task2 F01 wrapper and Task3 inner overlay without duplicate policy', async () => {
  const f = await fixture({integrated: true});
  for (const role of ['f01_generation', 'f01_meaning', 'n05_generation', 'n05_meaning']) {
    const isF01 = role.startsWith('f01_'), req = isF01 ? await f01Request(role) : request(role), result = await invoke(f, role, req, {turn_id: 'T001'});
    const effective = bytes(result.trace.effective_system).toString('utf8');
    assert.equal(effective.split(boundaryMarker).length - 1, 1); assert.equal(effective.split(marker).length - 1, isF01 ? 0 : 1);
    assert.equal(result.trace.overlay_applied, !isF01); assert.deepEqual(bytes(result.trace.input), req.inputBytes);
    if (isF01) {
      const prepared = (await load('policy/f01-prompt.mjs')).preparePrompt({role, request: req});
      assert.equal(effective, prepared.request.system); assert.equal(bytes(result.trace.original_system).toString('utf8'), effective);
      assert.deepEqual([...effective.matchAll(/^(J\d{2}):/gmu)].map(m => m[1]), role === 'f01_meaning' ? Array.from({length: 9}, (_, i) => 'J0' + (i + 1)) : []);
    }
  }
  const refs = finish(f); assert.equal(read(refs.attributionSummaryRef).status, 'passed');
  assert.deepEqual(read(refs.promptSummaryRef).binding_ref, (await load('prompt-overlay/index.mjs')).inspectPromptBindings().bindingRef);
  assert.equal(f.seen.length, 4);
});

test('F01 and answer routing reject misplaced four-role overlay; normal routing stays byte-identical', async () => {
  const api = await load('prompt-overlay/contract.mjs'), inspection = api.inspectPromptBindings();
  for (const role of unchangedRoles) {
    let req = role.startsWith('f01_') ? (await load('policy/f01-prompt.mjs')).preparePrompt({role, request: await f01Request(role)}).request : {inputBytes: Buffer.from('{}'), input_sha256: sha256('{}'), system: 'Authored routing instructions.', outputSchema: {type: 'object'}};
    const good = api.snapshotRequest(req, role, inspection);
    assert.equal(good.effective, req.system); assert.equal(good.overlay_applied, false);
    assert.throws(() => api.snapshotRequest({...req, system: req.system + '\n\n' + inspection.blocks.n05_generation}, role, inspection));
  }
  const f = await fixture(), req = {inputBytes: Buffer.from('{}'), input_sha256: sha256('{}'), system: 'Authored routing instructions.', outputSchema: {type: 'object'}};
  const result = await invoke(f, 'answer_routing', req); assert.equal(result.trace.overlay_applied, false); assert.equal(bytes(result.trace.effective_system).toString('utf8'), req.system); finish(f);
  assert.throws(() => api.snapshotRequest({...req, system: req.system + (inspection.blocks.n05_generation.split(marker).at(-1))}, 'answer_routing', inspection));
});

test('wrong system, role, schema, input digest and duplicated policy reject before synthetic dispatch', async () => {
  const api = await load('prompt-overlay/contract.mjs'), inspection = api.inspectPromptBindings();
  for (const role of targetRoles) {
    for (const change of [r => {r.system += ' mutated';}, r => {r.outputSchema = {};}, r => {r.input_sha256 = '0'.repeat(64);}, r => {r.system += '\n\n' + inspection.blocks[role];}]) {
      const f = await fixture(), req = request(role); change(req);
      const transport = await f.factory.factory({role, arm: role.startsWith('baseline_') ? 'baseline' : 'candidate'});
      await assert.rejects(transport.invoke(req)); assert.equal(f.seen.length, 0);
      assert.notEqual(read(f.factory.traceRecords()[0].trace_ref).status, 'passed');
    }
  }
  assert.throws(() => api.snapshotRequest(request('n05_generation'), 'missing-role', inspection));
  assert.throws(() => api.snapshotRequest(request('n05_generation'), 'n05_meaning', inspection));
});

test('missing and wrong allocation context reject while original optional N05 turn context remains supported', async () => {
  const f = await fixture();
  for (const context of [{}, {role: 'n05_generation'}, {role: 'n05_generation', arm: 'baseline'}, {role: 'unknown', arm: 'candidate'}, {role: 'n05_generation', arm: 'candidate', turn_index: -1}, {role: 'n05_generation', arm: 'candidate', turn_id: 4}]) await assert.rejects(f.factory.factory(context));
  assert.equal(f.seen.length, 0);
  const result = await invoke(f, 'n05_generation'); assert.equal(result.trace.context.turn_id, null); assert.equal(result.trace.context.turn_index, null);
});

test('stored context wrong role, turn, index, missing and duplicate entries cannot substitute for final traces', async () => {
  const f = await fixture(); await invoke(f, 'n05_generation', undefined, {turn_id: 'T001', turn_index: 1}); await invoke(f, 'n05_meaning', undefined, {turn_id: 'T001', turn_index: 1});
  const refs = finish(f), api = await load('prompt-overlay/index.mjs'), original = read(refs.promptSummaryRef);
  for (const transform of [s => {s.entries[0].context.role = 'baseline_generation';}, s => {s.entries[0].context.turn_id = 'OTHER';}, s => {s.entries[0].context.index = 2;}, s => {delete s.entries[0].context.arm;}, s => {s.entries.pop();}, s => {s.entries[1] = structuredClone(s.entries[0]);}]) {
    const ref = altered(f, refs.promptSummaryRef, transform);
    assert.throws(() => api.readPromptTraceSummary({ref, roots: [f.dir], originalFactoryRef: refs.originalFactoryRef}));
  }
  const trace = original.entries[0];
  for (const transform of [t => {t.context.turn_id = 'OTHER';}, t => {delete t.context.turn_index;}, t => {t.context.role = 'n05_meaning';}]) assert.throws(() => api.readPromptTrace({ref: altered(f, trace.trace_ref, transform), roots: [f.dir], expectedContext: trace.context}));
});

test('saved effective instructions, raw input, raw output and raw receipt mutation reject replay', async () => {
  const api = await load('prompt-overlay/index.mjs');
  for (const key of ['effective_system', 'full_instructions', 'input', 'schema', 'wire_instructions', 'wire_output', 'wire_receipt']) {
    const f = await fixture(), result = await invoke(f, 'n05_generation'), refs = finish(f);
    const ref = key === 'wire_instructions' ? result.trace.saved_wire.instructions : key === 'wire_output' ? result.trace.saved_wire.output : key === 'wire_receipt' ? result.trace.transport_ref : result.trace[key];
    fs.appendFileSync(ref.record_ref, '\nmutated authored evidence');
    assert.throws(() => api.readPromptTraceSummary({ref: refs.promptSummaryRef, roots: [f.dir], originalFactoryRef: refs.originalFactoryRef}));
    assert.equal(f.seen.length, 1);
  }
});

test('current policy and role-text drift block both inspection and pre-dispatch without rewriting protected sources', async () => {
  const api = await load('prompt-overlay/index.mjs'), inspection = api.inspectPromptBindings();
  for (const target of [path.join(root, 'policy/boundaries.json'), path.join(root, 'policy/materials.mjs'), path.join(root, 'prompt-overlay/materials.mjs'), path.join(root, 'source-files.json'), inspection.bindings.roles.n05_generation.text_ref.record_ref]) {
    const f = await fixture(), transport = await f.factory.factory({role: 'n05_generation', arm: 'candidate'}), originalRead = fs.readFileSync;
    fs.readFileSync = function(file, ...args) {const value = originalRead.call(this, file, ...args); if (path.resolve(String(file)) !== path.resolve(target)) return value; return typeof value === 'string' ? value + ' changed' : Buffer.concat([value, Buffer.from(' changed')]);}; syncBuiltinESMExports();
    try {assert.throws(() => api.inspectPromptBindings()); await assert.rejects(transport.invoke(request('n05_generation'))); assert.equal(f.seen.length, 0);}
    finally {fs.readFileSync = originalRead; syncBuiltinESMExports();}
  }
});

test('original current-control cancellation and late transport failure retain receipts with zero retry', async () => {
  const blocked = await fixture(); blocked.control.action = 'pause'; await assert.rejects(blocked.factory.factory({role: 'n05_generation', arm: 'candidate'})); assert.equal(blocked.seen.length, 0);
  for (const option of ['stop', 'fail']) {
    const f = await fixture({[option]: true}), transport = await f.factory.factory({role: 'n05_generation', arm: 'candidate'});
    await assert.rejects(transport.invoke(request('n05_generation')));
    const trace = read(f.factory.traceRecords()[0].trace_ref), row = f.factory.records()[0];
    assert.notEqual(trace.status, 'passed'); assert.ok(trace.transport_ref); assert.ok(trace.saved_wire.output); assert.ok(trace.saved_wire.input);
    assert.equal(trace.actual_model_calls, 0); assert.equal(trace.simulated_model_calls, 1); assert.equal(trace.automatic_retries, 0);
    assert.deepEqual(trace.transport_ref, row.transport_record); assert.ok(row.control_observations.length > 0); assert.equal(f.seen.length, 1);
    const refs = finish(f); assert.notEqual(read(refs.promptSummaryRef).status, 'passed');
  }
});

// Finite authored adapters preserve the original audit's exact links. They do
// not run the Task5 controller or claim semantic correctness of the responses.
async function slotFixture(arm) {
  const executionDirectory = directory(), slot = {slot_id: 'SYNTHETIC-SLOT', case_id: 'SYNTHETIC', repeat: 1, arm}, dir = path.join(executionDirectory, slot.slot_id);
  fs.mkdirSync(dir); const f = await fixture({dir, integrated: true}), store = new ArtifactStore(path.join(dir, 'conversation'));
  const rows = {};
  for (const role of arm === 'candidate' ? ['f01_generation', 'f01_meaning', 'n05_generation', 'n05_meaning'] : ['baseline_generation', 'baseline_meaning']) {
    const req = role.startsWith('f01_') ? await f01Request(role, 'M1-WF-' + slot.case_id) : request(role);
    rows[role] = await invoke(f, role, req, {turn_id: 'T001', turn_index: 1});
  }
  const bridge = result => {
    const event = store.append('transport-event', {event: {type: 'turn_started', dispatch_count: 1}});
    return store.append('bridge', {input_sha256: result.trace.input.sha256, events: [event], observed_dispatches: 1, transport_invoked: true, receipt_bound: true, transport_record: result.response.transport_record, actual_model_calls: 0, simulated_model_calls: 1});
  };
  const gen = rows[arm === 'candidate' ? 'f01_generation' : 'baseline_generation'], mean = rows[arm === 'candidate' ? 'f01_meaning' : 'baseline_meaning'];
  const meaning = store.append('semantic', {input_ref: gen.trace.input, output_ref: gen.trace.saved_wire.output, request_ref: mean.trace.input, raw_ref: mean.trace.saved_wire.output, [arm === 'candidate' ? 'wire_bridge_ref' : 'transport_ref']: bridge(mean), user_final: 'not_run', approval_expanded: false, actual_model_calls: 0, simulated_model_calls: 1});
  const outcome = arm === 'candidate' ? {artifacts: {call: store.append('call', {}), input: gen.trace.input, output: gen.trace.saved_wire.output, transport: bridge(gen)}, usage: {actual_model_calls: 0}} : {adapter_invocations: 1, transport_ref: bridge(gen), input_ref: gen.trace.input, raw_output_ref: gen.trace.saved_wire.output, actual_model_calls: 0, semantic_review: {artifact: meaning, actual_model_calls: 0}};
  const outcomeRef = store.append('outcome', outcome), monitorRef = store.append('monitor', arm === 'candidate' ? {outcome_ref: outcomeRef, generation_calls: 0, semantic_calls: 0, meaning_artifact: meaning} : {outcome: outcomeRef});
  const reviews = [];
  if (arm === 'candidate') {
    const generation = rows.n05_generation, semantic = rows.n05_meaning, reviewStore = new ArtifactStore(path.join(dir, 'review'));
    const subject = {model_input: generation.trace.input, raw_model_output: generation.trace.saved_wire.output}, identity = {request_id: 'M1-WF-SYNTHETIC'};
    const requestRef = reviewStore.append('meaning-request', {subjects: subject, data_artifact: semantic.trace.input});
    const actor = reviewStore.append('actor', {request_sha256: requestRef.sha256, assessment_validation: reviewStore.append('validation', {}), transport_record: semantic.response.transport_record, raw_response: semantic.trace.saved_wire.output, actual_model_calls: 0, simulated_model_calls: 1});
    const responseRef = reviewStore.append('meaning-response', {actor_record: actor});
    const result = {request_identity: identity, provenance: subject, semantic_review: {ai: {request_record: requestRef, response_record: responseRef}}};
    const artifact = reviewStore.append('run-result', result);
    reviewStore.append('transport-start', {}); reviewStore.append('transport-event', {event: {type: 'turn_started', dispatch_count: 1}});
    reviewStore.append('transport-receipt', {request_identity: identity, received_input_sha256: generation.trace.input.sha256, observed_dispatches: 1, transport_record: generation.response.transport_record, actual_model_calls: 0});
    reviews.push({artifact: store.append('review-connection', {run: {artifact, result, generation_model_calls: 0, semantic_model_calls: 0}, meaning_stats: {attempts: 1, actual_model_calls: 0}})});
  }
  const conversationRef = store.append('conversation', {schema_version: 'M1-CONVERSATION-0.2', arm, execution_mode: 'simulation', user_final: 'not_run', approval_expanded: false, ledger_ref: store.append('ledger', {case_id: slot.case_id}), turns: [{outcome_ref: outcomeRef, monitor_ref: monitorRef}], routes: [], reviews, schedule_ref: store.append('schedule', {}), scripted_events: [], final_review: reviews.at(-1)?.artifact ?? null});
  return {...f, rows, args: {slot, executionDirectory, conversationRef, ...finish(f), roots: [executionDirectory]}};
}

for (const arm of ['candidate', 'baseline']) test(`${arm}: base and outer slot readers bind exact new prompt/F01 traces and reject substituted slot evidence`, async () => {
  const f = await slotFixture(arm), baseReader = await load('wiring/base-slot-binding.mjs'), outer = await load('wiring/slot-binding.mjs'), inspection = (await load('prompt-overlay/index.mjs')).inspectPromptBindings();
  const checked = baseReader.inspectSlotBinding(f.args), integrated = outer.inspectSlotBinding(f.args);
  assert.equal(checked.audit.status, 'passed'); assert.equal(integrated.audit.status, 'passed');
  assert.deepEqual(checked.binding.prompt_bindings, inspection.bindingRef); assert.deepEqual(checked.binding.prompt_source_lock, inspection.sourceLockRef);
  assert.equal(integrated.attribution_binding.links.length, arm === 'candidate' ? 2 : 0);
  assert.equal(checked.binding.links.length, arm === 'candidate' ? 4 : 2);
  assert.deepEqual(outer.inspectSlotBinding({...f.args, expectedBinding: checked.binding, expectedAttributionBinding: integrated.attribution_binding}), integrated);
  assert.throws(() => outer.inspectSlotBinding({...f.args, slot: {...f.args.slot, slot_id: 'OTHER'}}));
  assert.throws(() => outer.inspectSlotBinding({...f.args, slot: {...f.args.slot, arm: arm === 'candidate' ? 'baseline' : 'candidate'}}));
  assert.throws(() => outer.inspectSlotBinding({...f.args, promptSummaryRef: null}));
  const changedSummary = altered(f, f.args.promptSummaryRef, s => {s.entries[1] = structuredClone(s.entries[0]);});
  assert.throws(() => outer.inspectSlotBinding({...f.args, promptSummaryRef: changedSummary}));
  if (arm === 'candidate') {
    const prepared = read(read(f.args.attributionSummaryRef).entries[0].prepared); fs.appendFileSync(prepared.effective_system.record_ref, '\nchanged authored F01 evidence');
    assert.throws(() => outer.inspectSlotBinding(f.args));
  }
});

after(() => {
  assert.deepEqual(globalThis.localForbiddenAttempts, []);
  fs.writeFileSync(path.join(process.env.TASK03_PROOF_DIR, 'no-model-guard.json'), jsonBytes({actual_model_calls: 0, probe_calls: 0, automatic_retries: 0, forbidden_attempts: globalThis.localForbiddenAttempts, synthetic_semantics_are_not_natural_language_accuracy: true}), {flag: 'wx'});
});
