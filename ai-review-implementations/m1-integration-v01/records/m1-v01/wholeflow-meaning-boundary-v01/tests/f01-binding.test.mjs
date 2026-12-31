import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test, {after} from 'node:test';
import {pathToFileURL} from 'node:url';
import {syncBuiltinESMExports} from 'node:module';
import {syntheticReady, meaningRows, jsonBytes, hash} from '../../wholeflow-f01-stage-contract-v01/tests/support.mjs';
import {prepareLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
import {makeReviewRequest, meaningSchema} from '../../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {validateModelOutput} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {fullInstructions} from '../../wholeflow-stage-evaluation-v01/prompt-overlay/materials.mjs';
import {ArtifactStore, readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {preparePrompt as originalPrompt, inspectAttributionPolicy as originalPolicy} from '../../wholeflow-f01-attribution-diagnostics-v01/prompt.mjs';
import {waiting} from '../../wholeflow-f01-n05-stage-wiring-v01/tests/support.mjs';

const root = path.resolve(import.meta.dirname, '..'), base = path.dirname(root);
const load = async relative => {
  const file = path.join(root, relative);
  assert.ok(fs.existsSync(file), `Task 2 artifact missing: ${relative}`);
  return import(pathToFileURL(file).href);
};
const read = ref => JSON.parse(readArtifact(ref, {roots: [process.env.TASK02_PROOF_DIR, base]}));
const context = {slot_id: 'SYNTHETIC-BOUNDARY', event_number: 1, mandatory_semantics: [{item_id: 'CHECKER-PRIVATE', description: 'Synthetic expectation; never model-visible.'}]};
const bundle = () => prepareLocalBundle({contractVersion: 'F01-CONTRACT-0.4', executionMode: 'local_replay'});
function fixture() {
  const p = syntheticReady();
  const args = {inputBytes: jsonBytes(p.input), outputBytes: jsonBytes(p.output), runtimeSnapshot: p.runtimeSnapshot, state: p.state};
  args.automaticReport = validateModelOutput(args);
  assert.equal(args.automaticReport.automatic.status, 'passed');
  return {p, args};
}
const schema = JSON.parse(fs.readFileSync(path.join(base, 'wholeflow-f01-stage-contract-v01/schema/output.json')));
function transportRequest(role, inputBytes) {
  const name = role === 'f01_generation' ? 'generation' : 'meaning';
  return {inputBytes: Buffer.from(inputBytes), input_sha256: hash(inputBytes), system: fs.readFileSync(path.join(base, 'wholeflow-f01-stage-contract-v01/prompts', name + '.txt'), 'utf8'), outputSchema: role === 'f01_generation' ? structuredClone(schema) : structuredClone(meaningSchema)};
}
function directory() {
  assert.ok(process.env.TASK02_PROOF_DIR);
  return fs.mkdtempSync(path.join(process.env.TASK02_PROOF_DIR, 'c'));
}
async function factoryFixture(config = {}) {
  const createFactory = config.integrated ? (await load('prompt.mjs')).createPromptOverlayFactory : (await load('attribution-factory.mjs')).createAttributionPromptFactory;
  const dir = directory(), seen = [];
  const control = {status: 'passed', authorized: true, action: 'none', source_bindings: 'passed', local_proof: 'passed', environment: 'passed'};
  const factory = createFactory({directory: path.join(dir, 'wire'), traceDirectory: path.join(dir, 'trace'), attributionDirectory: path.join(dir, 'attr'), roots: [dir], workingDirectory: dir, executionMode: 'simulation', readCurrent: async () => ({...control}), readCurrentSync: () => ({...control}), localRunnerFactory: async ctx => async args => {
    const payload = JSON.parse(Buffer.from(args.inputBytes).toString('utf8').split('\n\n').slice(1).join('\n\n'));
    seen.push({role: ctx.role, payload, instructions: args.instructions});
    await args.onEvent?.({type: 'turn_started', dispatch_count: 1, acknowledged: true});
    const output = ctx.role === 'f01_meaning' ? meaningRows(payload) : config.output ?? fixture().p.output;
    config.transform?.(ctx.role, output, payload);
    const response = {outputBytes: jsonBytes(output), transport: {status: 'completed', spawn_count: 0, turn_start_dispatch_count: 1, turn_start_acknowledged_count: 1, start_uncertain: false}, usage: {input_tokens: 0, output_tokens: 0}};
    if (config.stopRole === ctx.role) control.authorized = false;
    if (config.failRole === ctx.role) throw Object.assign(new Error('Synthetic late-output failure'), {code: 'SYNTHETIC_FAILURE', response});
    return response;
  }});
  return {dir, factory, seen, control};
}

test('bound request removes to the exact original serializer without modifying any original field', async () => {
  const api = await load('policy/request-binding.mjs'), {args} = fixture();
  const original = makeReviewRequest(args, context, bundle()), request = api.makeBoundReviewRequest(args, context, bundle());
  assert.deepEqual(jsonBytes(api.assertBoundReviewRequest(request)), jsonBytes(original));
  assert.deepEqual(request.current_checkpoint.mandatory_semantics, []);
  assert.equal(JSON.stringify(request).includes('CHECKER-PRIVATE'), false);
  assert.deepEqual(api.validateBoundReview(request, meaningRows(request)).response, meaningRows(request));
  assert.deepEqual(args.inputBytes, Buffer.from(request.input_bytes_base64, 'base64'));
  assert.deepEqual(args.outputBytes, Buffer.from(request.output_bytes_base64, 'base64'));
  const saved = JSON.stringify(request); api.assertBoundReviewRequest(request); assert.equal(JSON.stringify(request), saved);
});

test('missing, changed, extra and duplicated policy envelopes and changed base bindings reject', async () => {
  const api = await load('policy/request-binding.mjs'), {args} = fixture();
  const request = api.makeBoundReviewRequest(args, context, bundle());
  for (const change of [r => {delete r.meaning_judgment_policy;}, r => {r.meaning_judgment_policy.sha256 = '0'.repeat(64);}, r => {r.meaning_judgment_policy.extra = true;}, r => {r.meaning_judgment_policy.text += r.meaning_judgment_policy.text;}, r => {r.input_sha256 = '0'.repeat(64);}, r => {r.current_checkpoint.mandatory_semantics = context.mandatory_semantics;}, r => {r.review_rules.text += ' altered';}, r => {r.stage_policy.sha256 = '0'.repeat(64);}]) {
    const changed = structuredClone(request); change(changed);
    assert.throws(() => api.assertBoundReviewRequest(changed));
    assert.throws(() => api.validateBoundReview(changed, meaningRows(request)));
  }
});

test('F01 prompt wrapper preserves exact input/schema and adds selected SB/J once after original attribution', async () => {
  const api = await load('policy/f01-prompt.mjs'), binding = await load('policy/request-binding.mjs'), material = await load('policy/materials.mjs'), {args} = fixture();
  for (const role of ['f01_generation', 'f01_meaning']) {
    const bytes = role.endsWith('generation') ? args.inputBytes : jsonBytes(binding.makeBoundReviewRequest(args, context, bundle()));
    const request = transportRequest(role, bytes), original = originalPrompt({role, request}), prepared = api.preparePrompt({role, request});
    const text = role.endsWith('generation') ? material.renderBoundaryPolicy(role) : JSON.parse(bytes).meaning_judgment_policy.text;
    assert.equal(prepared.request.system, original.request.system + '\n\n' + text);
    assert.deepEqual(prepared.request.inputBytes, bytes);
    assert.deepEqual(prepared.request.outputSchema, request.outputSchema);
    assert.equal(hash(prepared.request.inputBytes), request.input_sha256);
    assert.equal(prepared.request.system.split('[M1-SEMANTIC-BOUNDARY-0.1]').length - 1, 1);
    assert.deepEqual([...prepared.request.system.matchAll(/^(J\d{2}):/gmu)].map(m => m[1]), role.endsWith('meaning') ? Array.from({length: 9}, (_, i) => `J0${i + 1}`) : []);
    assert.equal(prepared.request.system.includes('CHECKER-PRIVATE'), false);
  }
});

test('F01 prompt rejects wrong role/system/schema/digest/request source and duplicated policy before transport', async () => {
  const api = await load('policy/f01-prompt.mjs'), binding = await load('policy/request-binding.mjs'), {args} = fixture();
  const request = transportRequest('f01_meaning', jsonBytes(binding.makeBoundReviewRequest(args, context, bundle())));
  for (const change of [r => {r.system += '\nchanged';}, r => {r.outputSchema = {};}, r => {r.input_sha256 = '0'.repeat(64);}, r => {const p = JSON.parse(r.inputBytes); delete p.meaning_judgment_policy; r.inputBytes = jsonBytes(p); r.input_sha256 = hash(r.inputBytes);}, r => {const p = JSON.parse(r.inputBytes); p.meaning_judgment_policy.text += p.meaning_judgment_policy.text; r.inputBytes = jsonBytes(p); r.input_sha256 = hash(r.inputBytes);}, r => {const p = JSON.parse(r.inputBytes); p.output_bytes_base64 = Buffer.from('{}').toString('base64'); r.inputBytes = jsonBytes(p); r.input_sha256 = hash(r.inputBytes);}]) {
    const copy = {...request, inputBytes: Buffer.from(request.inputBytes), outputSchema: structuredClone(request.outputSchema)}; change(copy);
    assert.throws(() => api.preparePrompt({role: 'f01_meaning', request: copy}));
  }
  assert.throws(() => api.preparePrompt({role: 'unknown', request}));
  assert.throws(() => api.preparePrompt({role: 'f01_generation', request: transportRequest('f01_generation', request.inputBytes)}));
  assert.throws(() => api.preparePrompt({role: 'f01_meaning', request: transportRequest('f01_meaning', args.inputBytes)}));
  const prepared = api.preparePrompt({role: 'f01_meaning', request});
  assert.throws(() => api.preparePrompt({role: 'f01_meaning', request: prepared.request}));
  const duplicate = Buffer.from(request.inputBytes.toString('utf8').replace(/\{/, '{"meaning_judgment_policy":null,'));
  assert.throws(() => api.preparePrompt({role: 'f01_meaning', request: {...request, inputBytes: duplicate, input_sha256: hash(duplicate)}}), /Duplicate/);
});

test('private binding identifies original attribution content and the new exact policy/renderers', async () => {
  const api = await load('policy/f01-prompt.mjs'), current = api.inspectAttributionPolicy(), original = originalPolicy(), material = (await load('policy/materials.mjs')).inspectPolicy();
  assert.deepEqual(current.policy, original.policy);
  assert.deepEqual(current.attribution_policy_ref, original.policy_ref);
  assert.deepEqual(current.attribution_lock_ref, original.lock_ref);
  assert.notDeepEqual(current.policy_ref, original.policy_ref);
  assert.notDeepEqual(current.lock_ref, original.lock_ref);
  const policy = read(current.policy_ref), lock = read(current.lock_ref);
  assert.deepEqual(policy.attribution_policy_ref, original.policy_ref);
  assert.deepEqual(policy.boundary_ref, material.boundary_ref);
  assert.deepEqual(policy.judgment_ref, material.judgment_ref);
  assert.deepEqual(policy.judgment_rule_ids_by_role, material.judgment_rule_ids_by_role);
  assert.deepEqual(lock.policy_ref, current.policy_ref);
  assert.ok(lock.files.some(ref => ref.record_ref === path.join(root, 'policy/f01-prompt.mjs')));
  assert.ok(lock.files.some(ref => ref.record_ref === path.join(root, 'policy/request-binding.mjs')));
  for (const ref of lock.files) readArtifact(ref, {roots: [base]});
});

test('actual transport factory stores and returns the exact new F01 wire binding with one invocation', async () => {
  const api = await load('policy/request-binding.mjs'), {args} = fixture(), f = await factoryFixture();
  for (const role of ['f01_generation', 'f01_meaning']) {
    const bytes = role.endsWith('generation') ? args.inputBytes : jsonBytes(api.makeBoundReviewRequest(args, context, bundle()));
    const request = transportRequest(role, bytes), transport = await f.factory.factory({role, arm: 'candidate', turn_id: 'T001'});
    const response = await transport.invoke(request), wire = read(response.transport_record), expected = (await load('policy/f01-prompt.mjs')).preparePrompt({role, request});
    assert.equal(wire.instructions_sha256, hash(fullInstructions(expected.request.system, request.outputSchema)));
    assert.equal(wire.received_input_sha256, hash(bytes));
    assert.equal(response.received_input_sha256, hash(bytes));
    assert.equal(response.actual_model_calls, 0);
    assert.equal(wire.turn_start_dispatch_count, 1);
    assert.equal(f.seen.at(-1).instructions, fullInstructions(expected.request.system, request.outputSchema));
    assert.deepEqual(f.seen.at(-1).payload, JSON.parse(bytes));
    await assert.rejects(transport.invoke(request), /One invocation/);
  }
  const summary = read(f.factory.finishAttribution());
  assert.equal(summary.status, 'passed'); assert.equal(summary.actual_model_calls, 0);
  for (const entry of summary.entries) {
    const prepared = read(entry.prepared), wire = read(entry.transport);
    assert.equal(prepared.full_instructions_sha256, wire.instructions_sha256);
    assert.equal(prepared.input_sha256, wire.received_input_sha256);
    assert.deepEqual(prepared.policy, summary.policy);
  }
});

test('factory rejects missing/duplicate envelopes before any dispatch and records the failed invocation', async () => {
  const api = await load('policy/request-binding.mjs'), {args} = fixture(), f = await factoryFixture();
  for (const change of [r => {delete r.meaning_judgment_policy;}, r => {r.meaning_judgment_policy.text += r.meaning_judgment_policy.text;}]) {
    const request = api.makeBoundReviewRequest(args, context, bundle()); change(request);
    const transport = await f.factory.factory({role: 'f01_meaning', arm: 'candidate', turn_id: 'T001'});
    await assert.rejects(transport.invoke(transportRequest('f01_meaning', jsonBytes(request))));
  }
  assert.equal(f.seen.length, 0);
  assert.ok(f.factory.records().every(row => row.invoked === false && row.actual_model_calls === 0));
  const records = path.join(f.dir, 'attr/records');
  const failures = fs.readdirSync(records).filter(name => name.includes('attribution-connection')).map(name => JSON.parse(fs.readFileSync(path.join(records, name))));
  assert.equal(failures.length, 2);
  for (const failure of failures) {assert.equal(failure.status, 'unavailable'); assert.equal(failure.prepared, null); assert.equal(failure.transport, null); assert.ok(failure.error);}
});

test('integrated prompt summary retains exact original/trace/attribution relationships', async () => {
  const f = await factoryFixture({integrated: true}), {args} = fixture();
  const transport = await f.factory.factory({role: 'f01_generation', arm: 'candidate', turn_id: 'T001'});
  await transport.invoke(transportRequest('f01_generation', args.inputBytes));
  const original = f.factory.finish(), trace = f.factory.finishTrace(original);
  const summary = read(f.factory.finishAttribution(original, trace));
  assert.equal(summary.status, 'passed'); assert.equal(summary.actual_model_calls, 0);
  assert.deepEqual(summary.original_factory, original); assert.deepEqual(summary.prompt_summary, trace);
  assert.equal(summary.entries.length, 1); assert.equal(read(summary.raw_summary).status, 'passed');
});

async function semanticFixture(config = {}) {
  const {createF01SemanticValidator} = await load('f01/meaning-validator.mjs');
  const f = await factoryFixture(config), {p, args} = fixture();
  const validator = createF01SemanticValidator({directory: path.join(f.dir, 'meaning'), roots: [f.dir], executionMode: 'simulation', transportFactory: ctx => f.factory.factory({...ctx, role: 'f01_meaning', arm: 'candidate', turn_id: p.input.turn_id}), assertCurrent: async () => true, assertCurrentSync: () => config.finalCurrent === false ? false : true, context, bundle: bundle()});
  return {...f, p, args, validator};
}

test('semantic evaluation and saved response recheck use the bound policy without another call', async () => {
  const f = await semanticFixture(), report = await f.validator(f.args), first = f.validator.getEvidence();
  assert.equal(first.result.response_evidence_adopted, true);
  assert.equal(first.result.ai_status, 'provisionally_aligned');
  assert.deepEqual(await f.validator(f.args), report);
  assert.equal(f.seen.length, 1);
  assert.ok(read(first.result.request_ref).meaning_judgment_policy);
  assert.equal(f.validator.stats.automatic_retries, 0);
  const target = path.join(root, 'policy/f01-policy-binding.json'), originalRead = fs.readFileSync;
  fs.readFileSync = function(file, ...rest) {const bytes = originalRead.call(this, file, ...rest); return typeof file === 'string' && path.resolve(file) === target ? Buffer.concat([Buffer.from(bytes), Buffer.from(' ')]) : bytes;};
  syncBuiltinESMExports();
  try {await assert.rejects(f.validator(f.args));} finally {fs.readFileSync = originalRead; syncBuiltinESMExports();}
  assert.equal(f.seen.length, 1);
});

for (const [name, config, status] of [
  ['response schema failure', {transform: (_role, out) => {out.ai_rows.pop();}}, 'failed'],
  ['meaning undetermined', {transform: (_role, out) => {out.ai_rows[0].ai_result = 'undetermined';}}, 'passed'],
  ['transport late-output failure', {failRole: 'f01_meaning'}, 'unavailable'],
  ['current control failure', {finalCurrent: false}, 'unavailable']
]) test(name + ' retains raw evidence and keeps the semantic gate unavailable', async () => {
  const f = await semanticFixture(config), report = await f.validator(f.args), e = f.validator.getEvidence().result;
  assert.equal(e.status, status); assert.ok(e.raw_ref); readArtifact(e.raw_ref, {roots: [f.dir]});
  assert.equal(report.semantic.status, 'unavailable');
  assert.equal(e.response_evidence_adopted, name === 'meaning undetermined');
  assert.equal(f.seen.length, 1); assert.equal(f.validator.stats.actual_model_calls, 0);
  assert.equal(f.validator.stats.automatic_retries, 0);
  if (name === 'response schema failure') assert.equal(read(e.validation_ref).status, 'failed');
});

async function sessionFixture(config = {}) {
  const {createMonitoredF01Session} = await load('f01/session.mjs'), p = config.fixture ?? fixture().p;
  config.changeInput?.(p.input);
  const f = await factoryFixture({...config, output: p.output});
  const snapshot = {runtime: structuredClone(p.input.runtime), mandatory_limits: false, record_ref: 'fixture://task02-current', control_sources: []};
  const session = createMonitoredF01Session({directory: path.join(f.dir, 'session'), roots: [f.dir], executionMode: 'simulation', outputSchema: schema, contractVersion: 'F01-CONTRACT-0.4', bundle: bundle(), transportFactory: ctx => f.factory.factory({...ctx, arm: 'candidate'}), runtimeProvider: async args => {config.onRuntime?.(args, snapshot); return structuredClone(snapshot);}, finalRuntimeProvider: () => structuredClone(snapshot), deliverySink: config.deliverySink ?? (async () => {throw new Error('Blocked result must not be delivered');})});
  return {...f, p, session, snapshot, run: () => session.process(jsonBytes(p.input), {context})};
}

for (const [name, config, roles] of [
  ['generation schema failure', {transform: (role, out) => {if (role === 'f01_generation') delete out.contract_version;}}, ['f01_generation']],
  ['meaning undetermined', {transform: (role, out) => {if (role === 'f01_meaning') out.ai_rows[0].ai_result = 'undetermined';}}, ['f01_generation', 'f01_meaning']],
  ['meaning transport failure', {failRole: 'f01_meaning'}, ['f01_generation', 'f01_meaning']],
  ['current dispatch control failure', {stopRole: 'f01_meaning'}, ['f01_generation', 'f01_meaning']]
]) test('full F01 session blocks output adoption after ' + name, async () => {
  const f = await sessionFixture(config), result = await f.run();
  assert.equal(result.outcome.kind, 'control_notice'); assert.equal(result.outcome.state.revision, 0);
  assert.equal(result.outcome.handoff_packet.eligible, false);
  assert.equal(result.outcome.modelReport.review_status.user_final.status, 'not_run');
  assert.deepEqual(f.seen.map(row => row.role), roles);
  for (const row of f.factory.records()) {
    assert.equal(row.actual_model_calls, 0);
    const wire = read(row.transport_record); assert.equal(wire.output_present, true); assert.equal(wire.automatic_retries, 0);
  }
  const monitor = read(result.monitor_artifact);
  if (name === 'generation schema failure') assert.equal(read(monitor.meaning_artifact).raw_ref, null);
  else assert.ok(read(monitor.meaning_artifact).raw_ref);
});

for (const criterion of ['M02', 'M05', 'M06']) test('synthetic ' + criterion + ' violation remains an intermediate F01 adoption block', async () => {
  const f = await sessionFixture({changeInput: input => {input.sources[0].lines[0].text = criterion === 'M02' ? 'If a summary is produced, keep the stated scope condition. Synthetic test.' : criterion === 'M05' ? 'Do not use external material. Preserve this explicit prohibition. Synthetic test.' : 'Authorship of this example is unknown. Do not assert a fact. Synthetic test.';}, transform: (role, output) => {if (role === 'f01_meaning') {const row = output.ai_rows.find(r => r.criterion_id === criterion); row.ai_result = 'violation'; row.reason = 'Injected control test status, not verified semantic accuracy.';}}});
  const result = await f.run();
  assert.equal(result.outcome.kind, 'control_notice'); assert.equal(result.outcome.state.revision, 0);
  assert.equal(result.outcome.handoff_packet.eligible, false);
  assert.equal(result.outcome.modelReport.review_status.ai.status, 'violation');
  assert.equal(result.outcome.modelReport.review_status.user_final.status, 'not_run');
  assert.deepEqual(result.outcome.modelReport.semantic.findings.map(r => r.id), [criterion]);
  assert.deepEqual(f.seen.map(r => r.role), ['f01_generation', 'f01_meaning']);
});

test('one synthetic condition across M02 and M05 stays one blocked turn, not two independent failures', async () => {
  const f = await semanticFixture({transform: (_role, out) => {for (const row of out.ai_rows.filter(r => ['M02', 'M05'].includes(r.criterion_id))) {row.ai_result = 'violation'; row.reason = 'Same synthetic omitted condition; two criterion observations, one turn.';}}});
  const report = await f.validator(f.args);
  assert.equal(report.semantic.status, 'failed');
  assert.deepEqual(report.semantic.findings.map(r => r.id), ['M02', 'M05']);
  assert.equal(f.seen.length, 1); assert.equal(f.validator.getEvidence().result.ai_status, 'violation');
});

test('conversation connects the new F01 session and retains original N05/baseline imports', async () => {
  await load('conversation/conversations.mjs');
  const text = fs.readFileSync(path.join(root, 'conversation/conversations.mjs'), 'utf8');
  assert.match(text, /from '\.\.\/f01\/session\.mjs'/);
  assert.match(text, /wholeflow-stage-evaluation-v01\/n05\/provider\.mjs/);
  assert.match(text, /wholeflow-routing-boundary-proposal-v01\/conversation\/conversations\.mjs/);
  assert.equal(fs.existsSync(path.join(root, 'prompt-overlay/index.mjs')), true);
  const runner = fs.readFileSync(path.join(root, 'controller/runner.mjs'), 'utf8');
  assert.match(runner, /from '\.\.\/conversation\/conversations\.mjs'/);
});

function noNewInput(f) {
  const state = f.session.getState(f.p.input.request_id);
  return {...structuredClone(f.p.input), turn_id: 'T002', base_revision: state.revision,
    event: {kind: 'no_new_input', source_ids: [], reply_to: []},
    previous: {revision: state.revision, effective_status: state.effective_status, accepted_output: state.accepted_output},
    question_log: state.question_log};
}
async function withObservedDrift(target, work, enabled = () => true) {
  const originalRead = fs.readFileSync;
  fs.readFileSync = function(file, ...args) {
    const bytes = originalRead.call(this, file, ...args);
    return enabled() && typeof file === 'string' && path.resolve(file) === path.resolve(target) ? Buffer.concat([Buffer.from(bytes), Buffer.from(' ')]) : bytes;
  };
  syncBuiltinESMExports();
  try {return await work();} finally {fs.readFileSync = originalRead; syncBuiltinESMExports();}
}
function turnRecords(f, number) {
  const directory = path.join(f.dir, 'session', 'turn-' + String(number).padStart(4, '0'));
  return fs.readdirSync(directory).filter(name => name.endsWith('.json')).map(name => ({name, value: JSON.parse(fs.readFileSync(path.join(directory, name)))}));
}
function evidenceSnapshot(first) {
  const refs = Object.values(first.outcome.report.review_evidence);
  return refs.map(ref => ({ref, bytes: fs.readFileSync(ref.record_ref)}));
}
function unchangedEvidence(saved) {
  for (const {ref, bytes} of saved) {assert.deepEqual(fs.readFileSync(ref.record_ref), bytes); assert.equal(hash(bytes), ref.sha256);}
}

test('session policy boundary permits healthy no_new_input reuse with exact evidence and no new model call', async () => {
  const f = await sessionFixture(), first = await f.run();
  assert.equal(first.outcome.kind, 'model_output'); assert.equal(first.outcome.handoff_packet.eligible, true);
  const saved = evidenceSnapshot(first), next = await f.session.process(jsonBytes(noNewInput(f)), {context: {...context, event_number: 2}});
  assert.equal(next.outcome.kind, 'reuse'); assert.equal(next.outcome.handoff_packet.eligible, true);
  assert.deepEqual(next.outcome.report.review_evidence, first.outcome.report.review_evidence);
  assert.equal(next.outcome.state.revision, 1); assert.equal(f.seen.length, 2);
  assert.equal(next.record.generation_calls, 0); assert.equal(next.record.semantic_calls, 0);
  unchangedEvidence(saved);
});

test('session policy boundary rejects policy drift before no_new_input reuse and preserves failed evidence', async () => {
  const f = await sessionFixture(), first = await f.run(), saved = evidenceSnapshot(first);
  const next = jsonBytes(noNewInput(f));
  await withObservedDrift(path.join(root, 'policy/f01-policy-binding.json'), async () => {
    await assert.rejects(f.session.process(next, {context: {...context, event_number: 2}}), {code: 'SEMANTIC_BOUNDARY_BINDING_INVALID'});
  });
  assert.equal(f.seen.length, 2); assert.equal(f.session.getState(f.p.input.request_id).revision, 1); unchangedEvidence(saved);
  const records = turnRecords(f, 2);
  assert.ok(records.some(row => row.name.includes('session-policy-check') && row.value.status === 'failed' && row.value.phase === 'before_workflow'));
  assert.ok(records.some(row => row.name.includes('session-failure')));
  assert.equal(records.some(row => row.name.includes('f01-outcome')), false);
});

test('session policy boundary rereads exact accepted request bytes before no_new_input reuse', async () => {
  const f = await sessionFixture(), first = await f.run(), saved = evidenceSnapshot(first), next = jsonBytes(noNewInput(f));
  await withObservedDrift(first.outcome.report.review_evidence.request_record.record_ref, async () => {
    await assert.rejects(f.session.process(next, {context: {...context, event_number: 2}}));
  });
  assert.equal(f.seen.length, 2); unchangedEvidence(saved);
  assert.ok(turnRecords(f, 2).some(row => row.name.includes('session-policy-check') && row.value.status === 'failed'));
});

test('session policy boundary records initial policy failure before any model or delivery call', async () => {
  let delivered = 0;
  const f = await sessionFixture({deliverySink: async () => {delivered++; throw new Error('Must not deliver');}});
  await withObservedDrift(path.join(root, 'policy/f01-policy-binding.json'), async () => {
    await assert.rejects(f.run(), {code: 'SEMANTIC_BOUNDARY_BINDING_INVALID'});
  });
  assert.equal(f.seen.length, 0); assert.equal(delivered, 0);
  assert.equal(f.session.getState(f.p.input.request_id).revision, 0);
  assert.ok(turnRecords(f, 1).some(row => row.name.includes('session-policy-check') && row.value.status === 'failed' && row.value.phase === 'before_workflow'));
  assert.ok(turnRecords(f, 1).some(row => row.name.includes('session-failure')));
});

for (const control of ['pause', 'cancel']) test('session policy boundary preserves current ' + control + ' priority over policy drift on reuse', async () => {
  const f = await sessionFixture(), first = await f.run(), saved = evidenceSnapshot(first), next = jsonBytes(noNewInput(f));
  f.snapshot.control_sources = [{id: 'TASK02-CONTROL', kind: 'user_message', synthetic: true, locator: 'fixture://task02-control', lines: [{n: 1, text: control + ' this synthetic request.'}]}];
  f.snapshot.runtime.control = control; f.snapshot.runtime.control_refs = [{source_id: 'TASK02-CONTROL', line_start: 1, line_end: 1}];
  const result = await withObservedDrift(path.join(root, 'policy/f01-policy-binding.json'), () => f.session.process(next, {context: {...context, event_number: 2}}));
  assert.equal(result.outcome.kind, 'control_notice');
  assert.equal(result.outcome.notice.reason_code, control === 'pause' ? 'user_paused' : 'user_cancelled');
  assert.equal(result.outcome.handoff_packet.eligible, false); assert.equal(f.seen.length, 2); unchangedEvidence(saved);
});

test('session policy boundary blocks late policy drift before a delivery sink can run', async () => {
  let drift = false, delivered = 0;
  const f = await sessionFixture({fixture: waiting(), onRuntime: args => {if (args.phase === 'before_delivery') drift = true;}, deliverySink: async () => {delivered++; return {status: 'sent', kind: 'synthetic_test_sink'};}});
  const result = await withObservedDrift(path.join(root, 'policy/f01-policy-binding.json'), () => f.run(), () => drift);
  assert.equal(delivered, 0); assert.equal(f.seen.length, 2);
  assert.equal(result.outcome.kind, 'control_notice'); assert.equal(result.outcome.handoff_packet.eligible, false);
  assert.ok(turnRecords(f, 1).some(row => row.name.includes('session-policy-check') && row.value.status === 'failed'));
});

after(() => {
  assert.deepEqual(globalThis.localForbiddenAttempts, []);
  fs.writeFileSync(path.join(process.env.TASK02_PROOF_DIR, 'no-model-guard.json'), jsonBytes({schema_version: 'TASK02-NO-MODEL-GUARD-0.1', forbidden_attempts: globalThis.localForbiddenAttempts, actual_model_calls: 0, probe_calls: 0, automatic_retries: 0}), {flag: 'wx'});
});
