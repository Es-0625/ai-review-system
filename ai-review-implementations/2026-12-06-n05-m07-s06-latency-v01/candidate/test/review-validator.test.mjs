import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { validateReview } from '../src/review-validator.mjs';

const fixtures = JSON.parse(readFileSync(new URL('../fixtures/p1-examples.json', import.meta.url), 'utf8'));
const encode = (v) => Buffer.from(JSON.stringify(v) + '\n');
const hash = (b) => createHash('sha256').update(b).digest('hex');
const trusted = { status: 'passed', reason: 'Trusted inspector: no supplied current N05 semantic evidence; not_run remains not_run.', evidence_refs: [] };
function scenario(mutate = () => {}, options = {}) {
  const input = structuredClone(fixtures['EX-INPUT']);
  const output = structuredClone(fixtures['EX-OUTPUT']);
  mutate(input, output);
  const inputBytes = encode(input);
  output.input_sha256 = hash(inputBytes);
  return { input, output, inputBytes, outputBytes: encode(output), semanticCheck: trusted, ...options };
}
const run = (mutate, options) => validateReview(scenario(mutate, options));
const row = (result, n) => result.rows.find((r) => r.check_id === `N05-V${String(n).padStart(2, '0')}`);
const fails = (n, mutate, options) => assert.equal(row(run(mutate, options), n)?.status, 'failed');
const ref = (source = 'SRC-0002', start = 2, end = start) => ({ source_id: source, line_start: start, line_end: end });
function newTask(id, dependencies = []) {
  return {
    id, origin: 'new', inherited_task_id: null,
    new_task: { kind: 'fact_check', description: 'Synthetic local test task.', source_refs: [ref()], depends_on: dependencies },
    task_assessment: { blocks_next_validation: false, impact: 'Local test impact.', method: 'Local test method.', nonblocking_reason: 'Can be checked during validation.' },
    resolution_proposal: null,
  };
}
function conflict() {
  return { id: 'CFL-0001', sides: [
    { claim: 'Provided record claims A.', source_refs: [ref('SRC-0002', 2)], time_scope: 'Same provided record scope.' },
    { claim: 'Provided record claims B.', source_refs: [ref('SRC-0002', 3)], time_scope: 'Same provided record scope.' },
  ], impact: 'Synthetic conflict shape.', needed_check: 'Compare records.', task_refs: ['TSK-0001'] };
}
function recheck(_input, output) {
  output.mode = 'f01_recheck_required'; output.review = null;
  output.recheck = { reason: 'Synthetic local recheck.', affected_summary_ids: ['SUM-0001'], supporting_refs: [], conflicting_refs: [ref('SRC-0001', 1)], required_resolution: 'Reconcile original scope.' };
}

test('valid fixture yields exactly thirteen required passed rows without mutating inputs', () => {
  const args = scenario(); const original = structuredClone(args.input);
  const result = validateReview(args);
  assert.deepEqual(result.output, args.output);
  assert.deepEqual(result.rows.map((r) => r.check_id), Array.from({ length: 13 }, (_, i) => `N05-V${String(i + 1).padStart(2, '0')}`));
  for (const r of result.rows) {
    assert.deepEqual(Object.keys(r).sort(), ['check_id', 'status', 'required', 'reason', 'evidence_refs'].sort());
    assert.equal(r.status, 'passed', JSON.stringify(r)); assert.equal(r.required, true);
    assert.ok(r.reason.trim()); assert.ok(Array.isArray(r.evidence_refs));
  }
  assert.deepEqual(args.input, original);
});

test('V01 rejects duplicate output keys and keeps output null', () => {
  const args = scenario(); args.outputBytes = Buffer.from('{"mode":"review","mode":"review"}');
  const result = validateReview(args);
  assert.equal(result.output, null); assert.equal(row(result, 1).status, 'failed');
  assert.equal(result.rows.length, 13);
  assert.ok(result.rows.slice(1, 12).every((r) => r.status === 'not_run'));
});

test('V01 rejects model-issued check and approval fields', () => fails(1, (_i, o) => { o.automatic = 'passed'; }));
test('V01 rejects nested self-approval fields', () => fails(1, (_i, o) => { o.review.user_confirmed = true; }));
test('V01 rejects changed fixed input catalog', () => fails(1, (i) => { i.review_catalog[0].selection_rule = 'optional'; }));
test('V02 binds exact input bytes rather than reserialization', () => {
  const args = scenario(); args.inputBytes = Buffer.concat([args.inputBytes, Buffer.from(' ')]);
  assert.equal(row(validateReview(args), 2).status, 'failed');
});
test('V02 rejects every request identity mismatch', () => {
  for (const k of ['request_id', 'turn_id', 'run_id', 'accepted_revision']) {
    fails(2, (_i, o) => { o.request_identity[k] = k === 'accepted_revision' ? 2 : 'another'; });
  }
});
test('V02 rejects in-memory input differing from its exact transmitted bytes', () => {
  const args = scenario(); args.input.sources[0].lines[0].text += ' changed';
  assert.equal(row(validateReview(args), 2).status, 'failed');
});

for (const [name, mutate] of [
  ['zero internal ID', (_i, o) => { o.review.findings[0].id = 'FND-0000'; }],
  ['non-ASCII internal ID', (_i, o) => { o.review.findings[0].id = 'FND-０００１'; }],
  ['duplicate finding ID', (_i, o) => { o.review.findings[1].id = 'FND-0001'; }],
  ['skipped sequence', (_i, o) => { o.review.findings[3].id = 'FND-0005'; }],
  ['incorrect leading zero representation', (_i, o) => { o.review.findings[0].id = 'FND-00001'; }],
  ['nonexistent source', (_i, o) => { o.review.findings[0].supports[0].source_id = 'SRC-9999'; }],
  ['line past source end', (_i, o) => { o.review.findings[0].supports[0].line_end = 5; }],
  ['reversed lines', (_i, o) => { o.review.findings[0].supports[0] = ref('SRC-0001', 2, 1); }],
  ['missing intermediate line', (i) => { i.sources[0].lines.splice(1, 1); }],
  ['duplicate source line', (i) => { i.sources[0].lines[1].n = 1; }],
  ['wrong map revision', (i) => { i.source_id_map[0].origin_revision = 2; }],
  ['wrong map field', (i) => { i.source_id_map[2].origin_field = 'background'; }],
  ['missing map entry', (i) => { i.source_id_map.splice(0, 1); }],
  ['duplicate original source identity', (i) => { i.sources[1].id = i.sources[0].id; }],
  ['renamed Cyrillic summary identity', (i) => { i.source_id_map.find((m) => m.origin_field === 'use_context').original_id = 'UC001'; }],
  ['missing source metadata', (i) => { i.source_metadata.pop(); }],
  ['unknown finding reference', (_i, o) => { o.review.criteria[0].finding_refs = ['FND-0099']; }],
]) test(`V03 rejects ${name}`, () => fails(3, mutate));

test('V04 checks fixed purpose', () => fails(4, (_i, o) => { o.review.classification.purpose = 'Run implementation.'; }));

for (const [name, mutate] of [
  ['duplicate criterion', (_i, o) => { o.review.criteria[3] = structuredClone(o.review.criteria[0]); }],
  ['mandatory criterion exclusion', (_i, o) => { o.review.criteria[0].applicability = 'not_applicable'; o.review.criteria[0].finding_refs = []; }],
  ['technical criterion excluded for mixed target', (_i, o) => { o.review.classification.type = 'mixed'; o.review.criteria[2].applicability = 'not_applicable'; o.review.criteria[2].finding_refs = []; }],
  ['criterion without a finding', (_i, o) => { o.review.criteria[0].finding_refs = []; }],
  ['wrong bidirectional finding link', (_i, o) => { o.review.criteria[0].finding_refs = ['FND-0002']; }],
  ['orphan finding not linked from its criterion', (_i, o) => { const f = structuredClone(o.review.findings[0]); f.id = 'FND-0005'; o.review.findings.push(f); }],
]) test(`V05 rejects ${name}`, () => fails(5, mutate));

test('V05 allows NR03 exclusion for personal workflow with no NR03 findings', () => {
  const result = run((_i, o) => {
    o.review.criteria[2].applicability = 'not_applicable'; o.review.criteria[2].finding_refs = [];
    o.review.findings[2].criterion_id = 'NR04'; o.review.criteria[3].finding_refs.unshift('FND-0003');
  });
  assert.equal(row(result, 5).status, 'passed');
});

for (const kind of ['user_statement', 'provided_claim', 'inference'])
  test(`V06 requires support for ${kind}`, () => fails(6, (_i, o) => { o.review.findings[0].kind = kind; o.review.findings[0].supports = []; }));
for (const kind of ['inference', 'proposal'])
  test(`V06 requires reasoning for ${kind}`, () => fails(6, (_i, o) => { o.review.findings[0].kind = kind; o.review.findings[0].reasoning = null; }));

test('V07 accepts structurally distinct conflict sides and an actual task', () => assert.equal(row(run((_i, o) => { o.review.conflicts = [conflict()]; }), 7).status, 'passed'));
test('V07 rejects duplicated conflict sides', () => fails(7, (_i, o) => { const c = conflict(); c.sides[1] = structuredClone(c.sides[0]); o.review.conflicts = [c]; }));
test('V07 rejects duplicate sides hidden by repeated identical Ref tuples and preserves raw arrays', () => {
  const args = scenario((_i, o) => {
    const c = conflict(); c.sides[1] = structuredClone(c.sides[0]);
    c.sides[1].source_refs.push(structuredClone(c.sides[1].source_refs[0]));
    o.review.conflicts = [c];
  });
  const originalBytes = Buffer.from(args.outputBytes);
  const result = validateReview(args);
  assert.equal(row(result, 7).status, 'failed');
  assert.deepEqual(result.output.review.conflicts, args.output.review.conflicts);
  assert.equal(result.output.review.conflicts[0].sides[1].source_refs.length, 2);
  assert.deepEqual(args.outputBytes, originalBytes);
});
test('V07 side-signature normalization does not remove repeated Ref tuples from a distinct side', () => {
  const args = scenario((_i, o) => {
    const c = conflict(); c.sides[0].source_refs.push(structuredClone(c.sides[0].source_refs[0]));
    o.review.conflicts = [c];
  });
  const result = validateReview(args);
  assert.equal(row(result, 7).status, 'passed');
  assert.deepEqual(result.output.review.conflicts, args.output.review.conflicts);
});
test('V07 rejects nonexistent conflict task', () => fails(7, (_i, o) => { const c = conflict(); c.task_refs = ['TSK-0099']; o.review.conflicts = [c]; }));

for (const [name, mutate] of [
  ['missing required coverage', (_i, o) => { o.review.request_coverage.pop(); }],
  ['duplicate coverage', (_i, o) => { o.review.request_coverage.push(structuredClone(o.review.request_coverage[0])); }],
  ['extra nonrequired coverage', (_i, o) => { const c = structuredClone(o.review.request_coverage[0]); c.summary_id = 'SUM-0002'; o.review.request_coverage.push(c); }],
  ['addressed without links', (_i, o) => { const c = o.review.request_coverage[0]; c.finding_refs = []; c.action_refs = []; }],
  ['addressed with unmet reason', (_i, o) => { o.review.request_coverage[0].unmet_reason = 'Unmet'; }],
  ['unmet without reason', (_i, o) => { o.review.request_coverage[0].status = 'unmet'; }],
]) test(`V08 rejects ${name}`, () => fails(8, mutate));

for (const [name, mutate] of [
  ['missing inherited task', (_i, o) => { o.review.verification_tasks = []; }],
  ['inherited task identity mismatch', (_i, o) => { o.review.verification_tasks[0].inherited_task_id = 'TSK-0002'; }],
  ['inherited task rewritten as new', (_i, o) => { o.review.verification_tasks[0] = newTask('TSK-0001'); }],
  ['inherited original content differs from accepted source', (i) => { i.verification_tasks[0].original.status = 'resolved'; }],
  ['new number skips inherited sequence', (_i, o) => { o.review.verification_tasks.push(newTask('TSK-0003')); }],
  ['new task depends on nonexistent task', (_i, o) => { o.review.verification_tasks.push(newTask('TSK-0002', ['TSK-0099'])); }],
  ['cyclic new task dependencies', (_i, o) => { o.review.verification_tasks.push(newTask('TSK-0002', ['TSK-0003']), newTask('TSK-0003', ['TSK-0002'])); }],
  ['nonblocking task without reason', (_i, o) => { o.review.verification_tasks[0].task_assessment.nonblocking_reason = null; }],
  ['blocking task retaining nonblocking reason', (_i, o) => { o.review.verification_tasks[0].task_assessment.blocks_next_validation = true; }],
  ['resolution proposal without real refs', (_i, o) => { o.review.verification_tasks[0].resolution_proposal = { claim: 'Found evidence.', source_refs: [ref('SRC-9999')] }; }],
]) test(`V09 rejects ${name}`, () => fails(9, mutate));

test('V09 accepts a new task after all inherited tasks and preserves original dependency vocabulary', () => {
  const result = run((_i, o) => { o.review.verification_tasks.push(newTask('TSK-0002', ['TSK-0001'])); });
  assert.equal(row(result, 9).status, 'passed');
});

test('V10 enforces highest active signal', () => fails(10, (_i, o) => { o.review.proposed_disposition.signals.no_permitted_next_validation = true; }));
test('V10 requires named lower active signal reasons', () => fails(10, (_i, o) => {
  const d = o.review.proposed_disposition; d.value = 'hold'; d.signals.no_permitted_next_validation = true; d.signals.known_constraint_mismatch = true;
  d.other_reasons = ['There is also another reason.'];
}));
test('V10 accepts all active signals when named lower reasons are preserved', () => {
  const result = run((_i, o) => {
    const d = o.review.proposed_disposition; d.value = 'hold'; Object.keys(d.signals).forEach((k) => { d.signals[k] = true; });
    d.other_reasons = ['known_constraint_mismatch: Supplied constraint.', 'decision_changing_evidence_gap: Supplied gap.'];
    o.review.next_actions[0].kind = 'clarify_condition';
  });
  assert.equal(row(result, 10).status, 'passed');
});
test('V10 blocks proceed when a task blocks validation', () => fails(10, (_i, o) => { const a = o.review.verification_tasks[0].task_assessment; a.blocks_next_validation = true; a.nonblocking_reason = null; }));

test('V11 rejects disposition-incompatible first action', () => fails(11, (_i, o) => { o.review.next_actions[0].kind = 'obtain_evidence'; }));
test('V11 rejects missing first order', () => fails(11, (_i, o) => { o.review.next_actions[0].order = 2; }));
test('V11 rejects future action dependency', () => fails(11, (_i, o) => {
  const a = structuredClone(o.review.next_actions[0]); a.id = 'ACT-0002'; a.order = 2;
  o.review.next_actions[0].depends_on = ['ACT-0002']; o.review.next_actions.push(a);
}));
test('V11 accepts sequential action depending only on an earlier action', () => {
  const result = run((_i, o) => { const a = structuredClone(o.review.next_actions[0]); a.id = 'ACT-0002'; a.order = 2; a.depends_on = ['ACT-0001']; o.review.next_actions.push(a); });
  assert.equal(row(result, 11).status, 'passed');
});

test('recheck allows empty supporting refs and marks exactly V04–V11 inapplicable', () => {
  const result = run(recheck);
  for (let n = 1; n <= 13; n++) {
    const r = row(result, n); const applicable = n < 4 || n > 11;
    assert.equal(r.required, applicable); assert.equal(r.status, applicable ? 'passed' : 'not_run');
  }
});
test('V12 rejects missing actual conflicting ref', () => fails(12, (i, o) => { recheck(i, o); o.recheck.conflicting_refs = []; }));
test('V12 rejects nonexistent affected summary', () => fails(12, (i, o) => { recheck(i, o); o.recheck.affected_summary_ids = ['SUM-9999']; }));
test('V12 rejects review and recheck together', () => fails(12, (_i, o) => { o.recheck = { reason: 'Invalid branch.' }; }));
test('V12 rejects model-issued approval', () => fails(12, (_i, o) => { o.approved = true; }));

for (const status of ['passed', 'failed', 'unavailable'])
  test(`V13 preserves trusted ${status} result and evidence`, () => {
    const evidence = [{ record_ref: 'local-test:semantic', sha256: 'b'.repeat(64), bytes: 23 }];
    const result = run(undefined, { semanticCheck: { status, reason: `Actual trusted inspector ${status}.`, evidence_refs: evidence } });
    assert.equal(row(result, 13).status, status); assert.deepEqual(row(result, 13).evidence_refs, evidence);
  });
test('V13 converts required semantic not_run result to unavailable', () => assert.equal(row(run(undefined, { semanticCheck: { status: 'not_run', reason: 'Inspector did not run.', evidence_refs: [] } }), 13).status, 'unavailable'));
test('V13 omission permits explicit absent evidence without claiming semantic alignment', () => {
  const args = scenario(); delete args.semanticCheck; const r = row(validateReview(args), 13);
  assert.equal(r.status, 'passed'); assert.match(r.reason, /not_run/);
});
test('V13 omission does not silently pass supplied or known non-not_run evidence', () => {
  const args = scenario((i) => { i.upstream_review.ai.status = 'undetermined'; }); delete args.semanticCheck;
  assert.equal(row(validateReview(args), 13).status, 'unavailable');
});
test('V13 rejects malformed trusted checker output', () => assert.equal(row(run(undefined, { semanticCheck: { status: 'passed', reason: '', evidence_refs: [] } }), 13).status, 'unavailable'));

test('malformed nested source, summary, and output collections fail closed without throwing', () => {
  for (const mutate of [
    (i) => { i.sources = [null]; },
    (i) => { i.accepted_request.summary.goal = [null]; },
    (_i, o) => { o.review.findings = [null]; },
    (_i, o) => { o.review.verification_tasks = [null]; },
    (_i, o) => { o.review.next_actions = [null]; },
  ]) {
    const result = run(mutate);
    assert.equal(result.rows.length, 13);
    assert.equal(row(result, 1).status, 'failed');
  }
});

test('missing raw output bytes are unavailable and do not invent a parsed output', () => {
  const result = run(undefined, { outputBytes: undefined });
  assert.equal(result.output, null); assert.equal(row(result, 1).status, 'unavailable');
  assert.equal(result.rows.length, 13);
});

test('missing exact input bytes makes V02 unavailable', () => {
  assert.equal(row(run(undefined, { inputBytes: undefined }), 2).status, 'unavailable');
});

test('transmitted duplicate input keys fail V02 even when a parsed in-memory object exists', () => {
  const args = scenario(); args.inputBytes = Buffer.from('{"x":1,"\\u0078":2}');
  assert.equal(row(validateReview(args), 2).status, 'failed');
});

test('source ref validation rejects attacker-sized end ranges without enumerating them', () => {
  fails(3, (_i, o) => { o.review.findings[0].supports[0].line_end = Number.MAX_SAFE_INTEGER; });
});

test('V03 checks inherited task references against the real input task set', () => {
  fails(3, (_i, o) => { o.review.verification_tasks[0].inherited_task_id = 'TSK-0099'; });
});

test('known trusted semantic failure is retained even when raw output bytes are unavailable', () => {
  const result = run(undefined, { outputBytes: undefined, semanticCheck: { status: 'failed', reason: 'Known trusted semantic violation.', evidence_refs: [] } });
  assert.equal(row(result, 13).status, 'failed');
});

test('V01 rejects fractional revision tokens that would otherwise round to the exact input identity', () => {
  for (const token of ['1.0000000000000001', '1.00000000000000001', '10000000000000001e-16', '0.99999999999999999']) {
    const args = scenario();
    args.outputBytes = Buffer.from(args.outputBytes.toString('utf8').replace('"accepted_revision":1', `"accepted_revision":${token}`));
    const result = validateReview(args);
    assert.equal(row(result, 1).status, 'failed', token);
    assert.equal(result.output, null, token);
  }
});

test('unsafe adjacent revision tokens cannot collapse into an all-passed review', () => {
  const args = scenario((i, o) => {
    i.request_identity.accepted_revision = 9007199254740992;
    for (const mapping of i.source_id_map) mapping.origin_revision = 9007199254740992;
    o.request_identity.accepted_revision = 9007199254740992;
  });
  args.outputBytes = Buffer.from(args.outputBytes.toString('utf8').replace('"accepted_revision":9007199254740992', '"accepted_revision":9007199254740993'));
  const result = validateReview(args);
  assert.equal(row(result, 1).status, 'failed');
  assert.equal(result.output, null);
});

test('V07 rejects identical cited-line sets represented by split or overlapping ranges without rewriting refs', () => {
  for (const secondRefs of [
    [ref('SRC-0002', 2, 2), ref('SRC-0002', 3, 3)],
    [ref('SRC-0002', 2, 3), ref('SRC-0002', 3, 3)],
  ]) {
    const args = scenario((_i, o) => {
      const c = conflict();
      c.sides[0].source_refs = [ref('SRC-0002', 2, 3)];
      c.sides[1] = structuredClone(c.sides[0]); c.sides[1].source_refs = secondRefs;
      o.review.conflicts = [c];
    });
    const originalBytes = Buffer.from(args.outputBytes);
    const result = validateReview(args);
    assert.equal(row(result, 7).status, 'failed');
    assert.deepEqual(result.output.review.conflicts, args.output.review.conflicts);
    assert.deepEqual(args.outputBytes, originalBytes);
  }
});

test('V07 allows identical claim text when the actual cited-line sets differ', () => {
  const result = run((_i, o) => {
    const c = conflict(); c.sides[1].claim = c.sides[0].claim; c.sides[1].time_scope = c.sides[0].time_scope;
    c.sides[0].source_refs = [ref('SRC-0002', 2, 2)]; c.sides[1].source_refs = [ref('SRC-0002', 2, 3)];
    o.review.conflicts = [c];
  });
  assert.equal(row(result, 7).status, 'passed');
});

test('V07 bounds cited-line comparison to actual source lines for attacker-sized ranges', () => {
  fails(7, (_i, o) => { const c = conflict(); c.sides[0].source_refs = [ref('SRC-0002', 2, Number.MAX_SAFE_INTEGER)]; o.review.conflicts = [c]; });
});
