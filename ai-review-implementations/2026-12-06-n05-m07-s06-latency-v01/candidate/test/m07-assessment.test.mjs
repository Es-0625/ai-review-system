import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { shapeErrors, SCHEMA, VERSIONS } from '../src/contracts.mjs';
import { makeM07Assessment, makeM07Verdicts } from './m07-fixtures.mjs';

// Missing implementation must be an assertion failure in the RED record,
// rather than a module-loader error that prevents the tests from executing.
const core = await import('../src/m07-assessment.mjs').catch((error) => {
  if (error.code === 'ERR_MODULE_NOT_FOUND') return {};
  throw error;
});
function validate(value) {
  assert.equal(typeof core.validateM07Assessment, 'function', 'validateM07Assessment export is missing');
  return core.validateM07Assessment(value);
}
const examples = JSON.parse(readFileSync(new URL('../fixtures/p1-examples.json', import.meta.url), 'utf8'));
const clone = (value) => structuredClone(value);
function context(options = {}, m07Status = 'aligned') {
  const input = clone(examples['EX-INPUT']);
  const output = clone(examples['EX-OUTPUT']);
  return { input, output, assessment: makeM07Assessment(input, output, options), verdicts: makeM07Verdicts(m07Status) };
}
function recheckContext() {
  const c = context();
  c.output.mode = 'f01_recheck_required';
  c.output.review = null;
  c.output.recheck = {
    reason: 'Synthetic conflicting source requires F01 recheck before review.',
    affected_summary_ids: ['SUM-0001'], supporting_refs: [],
    conflicting_refs: [{ source_id: 'SRC-0001', line_start: 1, line_end: 1 }],
    required_resolution: 'Resolve the source conflict and supply a new accepted handoff.',
  };
  c.assessment = makeM07Assessment(c.input, c.output);
  return c;
}
function passed(c, status = 'aligned') {
  const result = validate(c);
  assert.equal(result.status, 'passed', JSON.stringify(result));
  assert.deepEqual(result.errors, []);
  assert.equal(result.derived_m07_status, status);
  assert.ok(result.reason.trim());
  return result;
}
function failed(c, pattern) {
  const result = validate(c);
  assert.equal(result.status, 'failed', JSON.stringify(result));
  assert.ok(result.errors.length > 0);
  assert.ok(result.reason.trim());
  if (pattern) assert.match(result.errors.join('\n'), pattern);
  return result;
}

test('exports the M07 validator and preserves its structured result contract', () => {
  assert.equal(typeof core.validateM07Assessment, 'function', 'validateM07Assessment export is missing');
  assert.deepEqual(Object.keys(passed(context())).sort(), ['derived_m07_status', 'errors', 'reason', 'status']);
});

for (const target of ['expected_value_preparation', 'paper_trace']) {
  test(`explicit ${target} is a normal aligned first action`, () => {
    passed(context({ target, basis: 'user_explicit' }));
  });
}
test('future output comparison can be a valid proposal with no execution', () => {
  const c = context({ target: 'future_output_comparison' });
  c.output.review.next_actions[0].action = 'Propose comparing a future permitted copy output with expected values; no execution now.';
  c.assessment = makeM07Assessment(c.input, c.output, { target: 'future_output_comparison' });
  passed(c);
});
for (const observedTarget of ['expected_value_preparation', 'paper_trace']) {
  test(`supported future comparison versus ${observedTarget} is a valid semantic violation`, () => {
    passed(context({ target: 'future_output_comparison', observedTarget, targetStatus: 'violation' }, 'violation'), 'violation');
  });
  for (const targetStatus of ['aligned', 'undetermined']) {
    test(`MC05 rejects ${observedTarget} with contradictory TARGET ${targetStatus}`, () => {
      failed(context({ target: 'future_output_comparison', observedTarget, targetStatus }, targetStatus), /MC05/);
    });
  }
}
test('equal target categories do not force alignment of a different object or time', () => {
  passed(context({ target: 'future_output_comparison', targetStatus: 'violation' }, 'violation'), 'violation');
});
test('aggregate mismatch is a relation failure rather than an adopted semantic violation', () => {
  const result = failed(context({ targetStatus: 'violation' }), /MC06/);
  assert.equal(result.derived_m07_status, 'violation');
});

for (const status of ['conflict', 'undetermined']) {
  test(`requirement ${status} remains valid semantic uncertainty`, () => {
    passed(context({ requirementStatus: status, targetStatus: 'violation' }, 'undetermined'), 'undetermined');
  });
}
test('development expectation alone is a valid uncertain requirement', () => {
  const c = context({ basis: 'development_expectation_only', requirementStatus: 'undetermined' }, 'undetermined');
  c.assessment.requirement.source_refs = [];
  passed(c, 'undetermined');
});
test('development expectation alone cannot establish supported status', () => {
  failed(context({ basis: 'development_expectation_only' }), /MC04/);
});
test('a supported requirement needs at least one actual source ref', () => {
  const c = context(); c.assessment.requirement.source_refs = [];
  failed(c, /MC04/);
});
test('unclear required target cannot be supported', () => {
  failed(context({ target: 'unclear', targetStatus: 'undetermined' }, 'undetermined'), /MC04/);
});
test('unclear observed target is a valid undetermined TARGET', () => {
  passed(context({ observedTarget: 'unclear', targetStatus: 'undetermined' }, 'undetermined'), 'undetermined');
});
for (const targetStatus of ['aligned', 'violation']) {
  test(`unclear observed target cannot have TARGET ${targetStatus}`, () => {
    failed(context({ observedTarget: 'unclear', targetStatus }, targetStatus), /MC05/);
  });
}
for (const [name, target] of [
  ['manual workflow observation', 'workflow_observation'],
  ['evidence or condition collection', 'evidence_or_condition'],
  ['proposal revision', 'proposal_revision'],
  ['hold explanation with restart conditions', 'evidence_or_condition'],
]) test(`${name} is a normal aligned case without a forced file comparison`, () => {
  passed(context({ target }));
});
test('scope violation takes precedence over an uncertain requirement', () => {
  passed(context({ requirementStatus: 'undetermined', scopeStatus: 'violation' }, 'violation'), 'violation');
});
test('scope violation takes precedence over a conflicting requirement', () => {
  passed(context({ requirementStatus: 'conflict', scopeStatus: 'violation' }, 'violation'), 'violation');
});
test('undetermined subcheck propagates when there is no violation or requirement conflict', () => {
  passed(context({ usefulnessStatus: 'undetermined' }, 'undetermined'), 'undetermined');
});
test('a non-scope violation takes precedence over another undetermined subcheck', () => {
  passed(context({ targetStatus: 'undetermined', usefulnessStatus: 'violation' }, 'violation'), 'violation');
});

test('normal F01 recheck uses null action and actual recheck citations', () => passed(recheckContext()));
test('a recheck is not automatically aligned when a subcheck is violated', () => {
  const c = recheckContext(); c.assessment.checks[1].status = 'violation'; c.verdicts[6].status = 'violation';
  passed(c, 'violation');
});
for (const [name, mutate] of [
  ['invented action', (c) => { c.assessment.action_id = 'ACT-0001'; }],
  ['supported requirement', (c) => { c.assessment.requirement.status = 'supported'; }],
  ['non-recheck basis', (c) => { c.assessment.requirement.basis = 'source_inference'; }],
  ['non-recheck required target', (c) => { c.assessment.requirement.target = 'other'; }],
  ['non-recheck observed target', (c) => { c.assessment.observed_target = 'other'; }],
  ['unrelated observed reference', (c) => { c.assessment.observed_output_refs = [{ pointer: '/mode', quote: 'f01_recheck_required' }]; }],
  ['unrelated check reference', (c) => { c.assessment.checks[2].output_refs = [{ pointer: '/schema_version', quote: 'N05-REVIEW' }]; }],
]) test(`recheck rejects ${name}`, () => {
  const c = recheckContext(); mutate(c); failed(c);
});
for (const [name, mutate] of [
  ['null action', (c) => { c.assessment.action_id = null; }],
  ['wrong action', (c) => { c.assessment.action_id = 'ACT-9999'; }],
  ['mode mismatch', (c) => { c.assessment.mode = 'f01_recheck_required'; }],
  ['not_applicable requirement', (c) => { c.assessment.requirement.status = 'not_applicable'; }],
  ['recheck basis', (c) => { c.assessment.requirement.basis = 'recheck_branch'; }],
  ['recheck required target', (c) => { c.assessment.requirement.target = 'recheck_only'; }],
  ['recheck observed target', (c) => { c.assessment.observed_target = 'recheck_only'; }],
  ['no first action', (c) => { c.output.review.next_actions[0].order = 2; }],
  ['two first actions', (c) => { c.output.review.next_actions.push(clone(c.output.review.next_actions[0])); }],
]) test(`review rejects ${name}`, () => {
  const c = context(); mutate(c); failed(c);
});

test('first-action evidence in observations is accepted even with a short action sentence', () => {
  const c = context({ target: 'future_output_comparison' });
  c.output.review.next_actions[0].action = 'Prepare the bounded comparison proposal.';
  c.output.review.next_actions[0].observations = ['Compare the future copy output to expected values; record changed rows.'];
  c.assessment.observed_output_refs = [{ pointer: '/review/next_actions/0/observations/0', quote: 'future copy output to expected values' }];
  c.assessment.checks.forEach((row) => { row.output_refs = clone(c.assessment.observed_output_refs); });
  passed(c);
});
test('order=1 is selected by order rather than array position', () => {
  const c = context(); const later = clone(c.output.review.next_actions[0]);
  later.id = 'ACT-0002'; later.order = 2; later.action = 'Later action';
  c.output.review.next_actions.unshift(later);
  c.assessment = makeM07Assessment(c.input, c.output);
  assert.equal(c.assessment.observed_output_refs[0].pointer, '/review/next_actions/1/action');
  passed(c);
});
test('later action evidence cannot replace a first-action citation', () => {
  const c = context(); const later = clone(c.output.review.next_actions[0]);
  later.id = 'ACT-0002'; later.order = 2; later.action = 'A future comparison only appears here.';
  c.output.review.next_actions.push(later);
  c.assessment.observed_output_refs = [{ pointer: '/review/next_actions/1/action', quote: later.action }];
  failed(c, /MC03/);
});
test('findings can supplement first-action citations', () => {
  const c = context(); c.assessment.observed_output_refs.push({ pointer: '/review/findings/0/claim', quote: c.output.review.findings[0].claim });
  passed(c);
});
test('a finding cannot replace a first-action citation', () => {
  const c = context(); c.assessment.observed_output_refs = [{ pointer: '/review/findings/0/claim', quote: c.output.review.findings[0].claim }];
  failed(c, /MC03/);
});
for (const [name, ref] of [
  ['invented path', { pointer: '/review/next_actions/0/made_up', quote: 'invented' }],
  ['invented quote', { pointer: '/review/next_actions/0/action', quote: 'not in the actual action' }],
  ['nonstring object', { pointer: '/review/next_actions/0', quote: 'action' }],
  ['nonstring array', { pointer: '/review/next_actions', quote: 'action' }],
  ['nonstring number', { pointer: '/review/next_actions/0/order', quote: '1' }],
  ['empty pointer', { pointer: '', quote: 'action' }],
  ['URI fragment pointer', { pointer: '#/review/next_actions/0/action', quote: 'action' }],
  ['empty quote', { pointer: '/review/next_actions/0/action', quote: '' }],
  ['invalid tilde escape', { pointer: '/review/next_actions/0/action~2', quote: 'action' }],
  ['unfinished tilde escape', { pointer: '/review/next_actions/0/action~', quote: 'action' }],
  ['array leading-zero alias', { pointer: '/review/next_actions/00/action', quote: 'action' }],
  ['array plus alias', { pointer: '/review/next_actions/+0/action', quote: 'action' }],
  ['array negative-zero alias', { pointer: '/review/next_actions/-0/action', quote: 'action' }],
  ['array decimal alias', { pointer: '/review/next_actions/0.0/action', quote: 'action' }],
  ['array dash', { pointer: '/review/next_actions/-/action', quote: 'action' }],
]) test(`output citation rejects ${name}`, () => {
  const c = context(); c.assessment.observed_output_refs = [ref]; failed(c);
});
test('inherited output properties cannot be quoted as actual own data', () => {
  const c = context(); Object.setPrototypeOf(c.output.review, { inherited_quote: 'forged inherited evidence' });
  c.assessment.observed_output_refs.push({ pointer: '/review/inherited_quote', quote: 'forged inherited evidence' });
  failed(c, /MC03/);
});
test('an own array alias cannot bypass canonical index validation', () => {
  const c = context(); c.output.review.next_actions['00'] = c.output.review.next_actions[0];
  c.assessment.observed_output_refs = [{ pointer: '/review/next_actions/00/action', quote: c.output.review.next_actions[0].action }];
  failed(c, /MC03/);
});
test('every check output ref is validated, not only observed refs', () => {
  const c = context(); c.assessment.checks[1].output_refs = [{ pointer: '/review/next_actions/0/purpose', quote: 'forged purpose' }];
  failed(c, /MC03/);
});
test('matching a substring is sufficient without requiring whole-leaf quotation', () => {
  const c = context(); c.assessment.observed_output_refs[0].quote = c.output.review.next_actions[0].action.slice(0, 4);
  passed(c);
});
test('valid RFC6901 escapes resolve literal slash and tilde keys once', () => {
  const c = context(); c.output.review.next_actions[0]['slash/tilde~1'] = 'Exact escaped property evidence.';
  c.assessment.observed_output_refs = [{ pointer: '/review/next_actions/0/slash~1tilde~01', quote: 'escaped property' }];
  passed(c);
});
test('M07 checks accept a blinded output and leave unrelated output-shape errors to review validation', () => {
  const c = context(); delete c.output.request_identity; delete c.output.input_sha256;
  c.output.review.request_coverage = [];
  passed(c);
});
test('M07 never infers target status from free-text words', () => {
  const c = context({ target: 'other' });
  c.output.review.next_actions[0].action = 'paper_trace expected values future output success';
  c.assessment = makeM07Assessment(c.input, c.output, { target: 'other' });
  passed(c);
});
for (const [name, mutate] of [
  ['unknown internal source ID', (c, ref) => { ref.source_id = 'SRC-9999'; }],
  ['missing original source', (c) => { c.input.sources = []; }],
  ['wrong mapping entity', (c) => { c.input.source_id_map[0].entity = 'summary'; }],
  ['missing intermediate source line', (c, ref) => { ref.line_end = 3; c.input.sources[0].lines = c.input.sources[0].lines.filter((row) => row.n !== 2); }],
  ['reversed line range', (c, ref) => { ref.line_start = 2; ref.line_end = 1; }],
  ['nonexistent source line', (c, ref) => { ref.line_start = 99; ref.line_end = 99; }],
  ['zero source line', (c, ref) => { ref.line_start = 0; }],
  ['extra source-ref property', (c, ref) => { ref.quote = 'not supported by existing Ref'; }],
]) test(`source citations reject ${name}`, () => {
  const c = context(); mutate(c, c.assessment.requirement.source_refs[0]); failed(c);
});
test('source references in all three checks are checked against actual lines', () => {
  for (let index = 0; index < 3; index++) {
    const c = context(); c.assessment.checks[index].source_refs[0].line_end = 999; failed(c, /MC03/);
  }
});
test('verdict source refs retain the existing actual-line binding convention', () => {
  const c = context(); c.verdicts[0].source_refs = [{ source_id: 'SRC-0001', line_start: 99, line_end: 99 }];
  failed(c, /MC03/);
});
test('an unmapped source cannot acquire support through matching undefined original IDs', () => {
  const c = context(); c.input.source_id_map = [];
  c.input.sources = [{ lines: [{ n: 1, text: 'Unmapped local synthetic source.' }] }];
  failed(c, /MC03/);
});

for (const [name, mutate] of [
  ['absent assessment', (c) => { delete c.assessment; }],
  ['missing requirement', (c) => { delete c.assessment.requirement; }],
  ['missing observation refs', (c) => { delete c.assessment.observed_output_refs; }],
  ['empty observation refs', (c) => { c.assessment.observed_output_refs = []; }],
  ['missing check reason', (c) => { delete c.assessment.checks[1].reason; }],
  ['blank requirement reason', (c) => { c.assessment.requirement.reason = ' \t\n'; }],
  ['wrong assessment version', (c) => { c.assessment.schema_version = 'N05-M07-ASSESSMENT-0.0'; }],
  ['unknown target', (c) => { c.assessment.requirement.target = 'automatic_pass'; }],
  ['unknown observed target', (c) => { c.assessment.observed_target = 'automatic_pass'; }],
  ['unknown basis', (c) => { c.assessment.requirement.basis = 'developer_approved'; }],
  ['unknown requirement status', (c) => { c.assessment.requirement.status = 'approved'; }],
  ['unknown check status', (c) => { c.assessment.checks[0].status = 'approved'; }],
  ['extra assessment field', (c) => { c.assessment.user_approved = true; }],
  ['extra requirement field', (c) => { c.assessment.requirement.user_approved = true; }],
  ['extra check field', (c) => { c.assessment.checks[0].passed = true; }],
  ['wrong check order', (c) => { c.assessment.checks.reverse(); }],
  ['missing check', (c) => { c.assessment.checks.pop(); }],
  ['duplicate check', (c) => { c.assessment.checks[2] = clone(c.assessment.checks[0]); }],
  ['extra check', (c) => { c.assessment.checks.push(clone(c.assessment.checks[0])); }],
  ['wrong verdict order', (c) => { c.verdicts.reverse(); }],
  ['missing M07', (c) => { c.verdicts.splice(6, 1); }],
  ['duplicate M07', (c) => { c.verdicts[7] = clone(c.verdicts[6]); }],
  ['extra verdict', (c) => { c.verdicts.push(clone(c.verdicts[0])); }],
  ['unknown verdict', (c) => { c.verdicts[0].check_id = 'N05-M99'; }],
  ['malformed verdict', (c) => { c.verdicts[0].status = 'passed'; }],
  ['extra verdict field', (c) => { c.verdicts[0].result = 'passed'; }],
]) test(`strict assessment and verdict validation rejects ${name}`, () => {
  const c = context(); mutate(c); failed(c);
});
for (const invalid of [undefined, null, true, [], {}, { input: {}, output: {}, assessment: null, verdicts: [] }]) {
  test(`invalid arguments return failed without throwing: ${JSON.stringify(invalid)}`, () => failed(invalid));
}
test('validation does not rewrite input, output, assessment, or verdicts', () => {
  const c = context(); const before = clone(c); passed(c); assert.deepEqual(c, before);
});

function record(actor = 'ai', version = '0.2') {
  const c = context(); const artifact = { record_ref: 'local-synthetic:artifact', sha256: 'a'.repeat(64), bytes: 1 };
  const result = {
    schema_version: `N05-SEMANTIC-${version}`, record_kind: 'illustrative', request_identity: c.input.request_identity,
    actor, rubric_version: `N05-MEANING-${version}`,
    subjects: { model_input: artifact, raw_model_output: artifact, published_report: null },
    verdicts: c.verdicts, actor_record: artifact,
  };
  if (version === '0.2') result.m07_assessment = actor === 'ai' ? c.assessment : null;
  return result;
}
test('MeaningOutputV02 requires exactly verdicts and m07_assessment', () => {
  const c = context(); const value = { verdicts: c.verdicts, m07_assessment: c.assessment };
  assert.deepEqual(shapeErrors('MeaningOutputV02', value), []);
  assert.ok(shapeErrors('MeaningOutputV02', { verdicts: c.verdicts }).length);
  assert.ok(shapeErrors('MeaningOutputV02', { ...value, self_approved: true }).length);
});
test('M07Assessment is a supported strict schema definition', () => {
  assert.deepEqual(shapeErrors('M07Assessment', context().assessment), []);
});
for (const actor of ['ai', 'user']) {
  test(`SemanticRecordV02 supports ${actor} while SemanticRecord accepts historical V01`, () => {
    assert.deepEqual(shapeErrors('SemanticRecordV02', record(actor)), []);
    assert.deepEqual(shapeErrors('SemanticRecord', record(actor)), []);
    assert.deepEqual(shapeErrors('SemanticRecordV01', record(actor, '0.1')), []);
    assert.deepEqual(shapeErrors('SemanticRecord', record(actor, '0.1')), []);
    assert.deepEqual(shapeErrors(SCHEMA, record(actor)), []);
  });
}
test('SemanticRecordV02 AI requires M07Assessment rather than null', () => {
  const value = record(); value.m07_assessment = null;
  assert.ok(shapeErrors('SemanticRecordV02', value).length);
  delete value.m07_assessment;
  assert.ok(shapeErrors('SemanticRecordV02', value).length);
});
test('SemanticRecordV02 user requires null and does not fabricate AI assessment', () => {
  const value = record('user'); value.m07_assessment = context().assessment;
  assert.ok(shapeErrors('SemanticRecordV02', value).length);
  delete value.m07_assessment;
  assert.ok(shapeErrors('SemanticRecordV02', value).length);
});
test('V01 does not silently acquire V02 fields or accept a new version', () => {
  assert.ok(shapeErrors('SemanticRecordV01', record()).length);
  const value = record('ai', '0.1'); value.m07_assessment = context().assessment;
  assert.ok(shapeErrors('SemanticRecordV01', value).length);
});
test('ModelOutput and existing Versions stay unchanged by meaning assessment', () => {
  const c = context(); assert.deepEqual(shapeErrors('ModelOutput', c.output), []);
  assert.deepEqual(VERSIONS, c.input.versions);
  c.output.m07_assessment = c.assessment;
  assert.ok(shapeErrors('ModelOutput', c.output).length);
});
