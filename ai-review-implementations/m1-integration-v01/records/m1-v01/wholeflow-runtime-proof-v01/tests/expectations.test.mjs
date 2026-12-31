import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import test from 'node:test';

const root = path.resolve(import.meta.dirname, '..');
const base = path.dirname(root);
const workspace = path.resolve(base, '../../../..');
const c41 = path.join(workspace, 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v41');
const old = path.join(base, 'wholeflow-stage-execution-binding-v03/run-v01/evaluation');
const planPath = path.join(base, 'wholeflow-stage-execution-binding-v03/run-v01/records/000001-plan-template.json');
const json = p => JSON.parse(fs.readFileSync(p));
const pin = p => { const raw = fs.readFileSync(p); return {record_ref: path.resolve(p), sha256: crypto.createHash('sha256').update(raw).digest('hex'), bytes: raw.length}; };
const rawHash = raw => crypto.createHash('sha256').update(raw).digest('hex');
const originalPlan = json(planPath);
let serial = 0;
function save(value) {
  assert.ok(process.env.TASK04_PROOF_DIR);
  const p = path.join(process.env.TASK04_PROOF_DIR, `s${String(++serial).padStart(3, '0')}.json`);
  fs.writeFileSync(p, JSON.stringify(value, null, 2) + '\n', {flag: 'wx'});
  return pin(p);
}
async function api() {
  assert.ok(fs.existsSync(path.join(root, 'checker/expectations.mjs')), 'Task4 bound expectation comparison is not implemented');
  return import(pathToFileURL(path.join(root, 'checker/expectations.mjs')));
}
async function reportApi() {
  assert.ok(fs.existsSync(path.join(root, 'checker/report.mjs')), 'Task4 separate-axis report is not implemented');
  return import(pathToFileURL(path.join(root, 'checker/report.mjs')));
}
function slot(caseId, arm, repeat = 1) {
  const source = originalPlan.cases.find(r => r.case_id === caseId);
  return {...originalPlan.schedule.find(r => r.case_id === caseId && r.arm === arm && r.repeat === repeat), case_ref: source.data, plan_ref: pin(planPath)};
}
function realBaseline(caseId = 'P02', repeat = 1) {
  const fixture = json(path.join(c41, 'TASK04-FIX-FIXTURES-v01.json')).fixtures.find(row => row.case_id === caseId && row.repeat === repeat);
  assert.ok(fixture);
  return {slot: slot(caseId, 'baseline', repeat), checkpointIds: fixture.checkpoint_ids, inputRef: fixture.input_ref,
    outputRef: fixture.output_ref, output: json(fixture.output_ref.record_ref), meaning: null, executionBinding: fixture.execution_binding};
}
function p03() {
  const prefix = path.join(old, 'P03-R1-candidate/conversation/f01/turn-0001/meaning');
  const inputRef = pin(path.join(prefix, '000001-f01-input.json'));
  const outputRef = pin(path.join(old, 'P03-R1-candidate/conversation/f01/product/000007-raw-output.txt'));
  const meaningRef = pin(path.join(prefix, '000007-review-raw.bin'));
  const s = slot('P03', 'candidate');
  return {slot: s, checkpointIds: ['initial'], inputRef, outputRef, output: json(outputRef.record_ref), meaning: {ref: meaningRef, value: json(meaningRef.record_ref)}};
}
function historicalCandidate(subject = p03()) {
  const fixture = json(path.join(c41, 'TASK04-QUALITY-FIX-FIXTURES-v01.json')).candidate;
  return {arm: 'candidate', caseData: json(subject.slot.case_ref.record_ref), checkpointIds: subject.checkpointIds,
    input: json(subject.inputRef.record_ref), output: subject.output, aiRows: subject.meaning.value.ai_rows, caseRef: subject.slot.case_ref,
    schedule: null, scheduleRef: null, inputRef: subject.inputRef, outputRef: subject.outputRef, meaningRef: subject.meaning.ref,
    meaningRequestRef: fixture.meaning_request_ref};
}
function historicalBaseline(repeat = 1) {
  const subject = realBaseline('P02', repeat);
  const fixture = json(path.join(c41, 'TASK04-QUALITY-FIX-FIXTURES-v01.json')).baseline.find(row => row.repeat === repeat);
  return {arm: 'baseline', caseData: json(subject.slot.case_ref.record_ref), checkpointIds: subject.checkpointIds,
    input: json(subject.inputRef.record_ref), output: subject.output, aiRows: json(fixture.raw_ref.record_ref).understanding, caseRef: subject.slot.case_ref,
    schedule: null, scheduleRef: null, inputRef: subject.inputRef, outputRef: subject.outputRef, meaningRef: fixture.meaning_ref,
    roots: [base], executionMode: fixture.execution_mode};
}
function stage(caseId, arm, value, branch = true) {
  const s = slot(caseId, arm), data = json(s.case_ref.record_ref);
  const sources = structuredClone(data.initial_sources);
  if (caseId === 'P02') sources.push(...data.ledger.answer_ledger.map(r => structuredClone(r.source)));
  const turn = caseId === 'P02' ? 'T005' : 'T001';
  const input = arm === 'candidate'
    ? {schema_version: 'N05-INPUT-0.2', request_identity: {request_id: `M1-WF-${caseId}`, turn_id: turn, accepted_revision: caseId === 'P02' ? 5 : 1, run_id: `N05-${s.slot_id}`}, sources}
    : {schema_version: 'M1-BASELINE-INPUT-0.1', request_id: `M1-WF-${caseId}`, turn_id: turn, sources};
  const inputRef = save(input);
  const review = branch ? {classification: {stage: value}, next_actions: []} : null;
  const output = arm === 'candidate'
    ? {schema_version: 'N05-REVIEW-0.1', request_identity: input.request_identity, input_sha256: inputRef.sha256, mode: branch ? 'review' : 'recheck', review, recheck: null}
    : {schema_version: 'M1-BASELINE-TURN-0.1', request_id: input.request_id, turn_id: turn, input_sha256: inputRef.sha256, status: branch ? 'review' : 'clarifying', review};
  return {slot: s, checkpointIds: [caseId === 'P02' ? 'after-A04' : 'initial'], inputRef, outputRef: save(output), output, meaning: null};
}
function eligible(result) { return result.field_comparisons.filter(r => r.status !== 'not_evaluated'); }
function excluded(result, reason) { assert.equal(result.eligible_fields, 0); assert.ok(result.field_comparisons.some(r => r.reason === reason)); assert.ok(result.field_comparisons.every(r => r.actual === null)); }

test('Task4 keeps the real P03 historical mismatch separate from applied match', async () => {
  const {compareAppliedExpectations, compareHistoricalExpectations} = await api();
  const subject = p03();
  const historical = compareHistoricalExpectations(historicalCandidate(subject));
  const applied = compareAppliedExpectations(subject);
  assert.ok(historical.explicit_field_comparisons.some(r => r.key === 'reason_code' && r.expected === 'required_answer_unknown' && r.actual === 'no_information_gain' && r.status === 'failed'));
  assert.deepEqual(eligible(applied).map(r => [r.pointer, r.expected, r.actual, r.status]), [['/decision/reason_code', 'no_information_gain', 'no_information_gain', 'matched']]);
  assert.equal(applied.user_final, 'not_run');
  assert.equal(applied.semantic_accuracy_verified, false);
});

test('Task4 applied table has only the approved P03, P02 and X01 enum comparisons', async () => {
  const {inspectExpectations} = await api();
  const {applied, confirmations} = inspectExpectations();
  assert.equal(applied.model_visible, false);
  assert.equal(applied.policy_version, 'M1-SEMANTIC-BOUNDARY-0.1');
  assert.deepEqual(applied.items.map(r => [r.case_id, r.arm, r.checkpoint_id, r.pointer, r.expected]), [
    ['P03', 'candidate', 'initial', '/decision/reason_code', 'no_information_gain'],
    ['P02', 'candidate', 'after-A04', '/review/classification/stage', 'idea'],
    ['P02', 'baseline', 'after-A04', '/review/classification/stage', 'idea'],
    ['X01', 'candidate', 'initial', '/review/classification/stage', 'concrete_proposal'],
    ['X01', 'baseline', 'initial', '/review/classification/stage', 'concrete_proposal']]);
  assert.deepEqual(confirmations.items.map(r => r.id), ['C39-U01', 'C39-U02', 'C39-U03', 'C39-U04', 'C39-AC08-U01']);
  assert.equal(confirmations.prospective_rules[0].id, 'C39-U05');
});

for (const caseId of ['P02', 'X01']) for (const arm of ['candidate', 'baseline']) {
  test(`Task4 ${caseId} ${arm} only compares an actually reached review branch`, async () => {
    const {compareAppliedExpectations} = await api();
    const expected = caseId === 'P02' ? 'idea' : 'concrete_proposal';
    const yes = arm === 'baseline' ? realBaseline(caseId, caseId === 'P02' ? 2 : 1) : stage(caseId, arm, expected);
    const result = eligible(compareAppliedExpectations(yes))[0];
    assert.equal(result.status, yes.output.review.classification.stage === expected ? 'matched' : 'mismatch');
    assert.equal(result.actual, yes.output.review.classification.stage);
    const no = stage(caseId, arm, expected, false);
    excluded(compareAppliedExpectations(no), 'review_not_reached');
  });
}

test('Task4 wrong input hash, checkpoint, arm, plan and case binding never applies', async () => {
  const {compareAppliedExpectations} = await api();
  const a = p03();
  excluded(compareAppliedExpectations({...a, inputRef: {...a.inputRef, sha256: '0'.repeat(64)}}), 'input_ref_invalid');
  excluded(compareAppliedExpectations({...a, checkpointIds: ['after-A01']}), 'checkpoint_not_reached');
  excluded(compareAppliedExpectations({...a, slot: {...a.slot, arm: 'baseline'}}), 'arm_not_applicable');
  excluded(compareAppliedExpectations({...a, slot: {...a.slot, plan_ref: {...a.slot.plan_ref, sha256: '0'.repeat(64)}}}), 'plan_ref_mismatch');
  excluded(compareAppliedExpectations({...a, slot: {...a.slot, case_ref: {...a.slot.case_ref, sha256: '0'.repeat(64)}}}), 'case_ref_mismatch');
});

test('Task4 exact source records and checkpoint arrivals are checked before stage lookup', async () => {
  const {compareAppliedExpectations} = await api();
  const a = stage('P02', 'candidate', 'idea');
  const input = json(a.inputRef.record_ref); input.sources.pop();
  a.inputRef = save(input); a.output.input_sha256 = a.inputRef.sha256; a.outputRef = save(a.output);
  excluded(compareAppliedExpectations(a), 'source_snapshot_mismatch');
  input.sources = json(slot('P02', 'candidate').case_ref.record_ref).initial_sources;
  input.sources[0].lines[0].text += ' changed';
  a.inputRef = save(input); a.output.input_sha256 = a.inputRef.sha256; a.outputRef = save(a.output);
  excluded(compareAppliedExpectations(a), 'source_snapshot_mismatch');
});

test('Task4 missing eligible field is mismatch and zero eligible gives a null rate', async () => {
  const {compareAppliedExpectations} = await api();
  const a = stage('P02', 'candidate', 'idea'); delete a.output.review.classification.stage; a.outputRef = save(a.output);
  const result = compareAppliedExpectations(a), row = eligible(result)[0];
  assert.equal(row.status, 'mismatch'); assert.equal(row.reason, 'eligible_field_missing'); assert.equal(row.actual, null);
  assert.equal(result.mismatch_rate, 1);
  const no = compareAppliedExpectations(stage('P02', 'candidate', 'idea', false));
  assert.equal(no.status, 'not_evaluated'); assert.equal(no.mismatch_rate, null);
});

test('Task4 changed supplied output or stored subject bytes cannot be scored', async () => {
  const {compareAppliedExpectations} = await api();
  const a = stage('X01', 'candidate', 'idea'); a.output.review.classification.stage = 'concrete_proposal';
  excluded(compareAppliedExpectations(a), 'output_value_mismatch');
  a.output = json(a.outputRef.record_ref); fs.appendFileSync(a.outputRef.record_ref, ' ');
  excluded(compareAppliedExpectations(a), 'output_ref_invalid');
});

test('Task4 output input hash and cross-slot identities are exact', async () => {
  const {compareAppliedExpectations} = await api();
  const a = stage('X01', 'candidate', 'concrete_proposal');
  a.output.input_sha256 = '0'.repeat(64); a.outputRef = save(a.output);
  excluded(compareAppliedExpectations(a), 'input_output_binding_mismatch');
  a.output.input_sha256 = a.inputRef.sha256; a.output.request_identity = {...a.output.request_identity, run_id: 'N05-X01-R2-candidate'}; a.outputRef = save(a.output);
  excluded(compareAppliedExpectations(a), 'input_output_binding_mismatch');
});

test('Task4 P03 requires the exact F01 meaning pair binding without modifying the meaning', async () => {
  const {compareAppliedExpectations} = await api();
  const a = p03(), before = fs.readFileSync(a.meaning.ref.record_ref);
  excluded(compareAppliedExpectations({...a, meaning: null}), 'missing_f01_pair_binding');
  a.meaning.value.output_sha256 = '0'.repeat(64);
  excluded(compareAppliedExpectations(a), 'meaning_value_mismatch');
  assert.deepEqual(fs.readFileSync(a.meaning.ref.record_ref), before);
});

test('Task4 exact old subjects retain narrow confirmations and new output paths inherit none', async () => {
  const {inspectExpectations, compareScopedConfirmations} = await api();
  for (const item of inspectExpectations().confirmations.items) {
    const s = item.subject;
    const subject = {slot: {case_id: s.case_id, arm: s.arm, slot_id: s.slot_id}, inputRef: s.input_ref, outputRef: s.output_ref, output: json(s.output_ref.record_ref), meaning: {ref: s.meaning_ref, value: json(s.meaning_ref.record_ref)}};
    const found = compareScopedConfirmations(subject).items.find(r => r.id === item.id);
    assert.equal(found.status, 'confirmed_exact_prior_subject', item.id);
    assert.equal(found.whole_output_approved, false);
    const copied = {...subject, outputRef: save(subject.output)};
    const missing = compareScopedConfirmations(copied).items.find(r => r.id === item.id);
    assert.equal(missing.status, 'not_evaluated_missing_binding');
  }
});

test('Task4 new D16 keeps its own first action, raw three values and no inherited gold', async () => {
  const {inspectExpectations} = await api(); const {buildExpectationReport} = await reportApi();
  const item = inspectExpectations().confirmations.items.find(r => r.id === 'C39-U04');
  const output = json(item.subject.output_ref.record_ref); output.review.next_actions[0].action = 'Synthetic new first action for local binding proof only.';
  const outputRef = save(output), value = json(item.subject.meaning_ref.record_ref);
  value.subjects.raw_model_output = outputRef;
  const meaning = {ref: save(value), value};
  const subject = {slot: slot('D16', 'candidate', 2), checkpointIds: ['initial'], inputRef: item.subject.input_ref, outputRef, output, meaning};
  const before = fs.readFileSync(meaning.ref.record_ref), result = buildExpectationReport({subjects: [subject]});
  const observation = result.subjects[0].d16_review;
  assert.equal(observation.first_action.action, output.review.next_actions[0].action);
  assert.deepEqual(observation.future_comparison, value.m07_assessment.future_comparison);
  assert.equal(observation.sb06_result.status, 'not_evaluated_missing_binding');
  assert.equal(observation.user_final, 'not_run');
  assert.equal(result.subjects[0].scoped_confirmations.items[0].status, 'not_evaluated_missing_binding');
  assert.deepEqual(fs.readFileSync(meaning.ref.record_ref), before);
});

test('Task4 separate sidecar metrics retain historical failure and independent applied denominator', async () => {
  const {buildExpectationReport} = await reportApi();
  const subject = p03();
  subject.historical = historicalCandidate(subject);
  const result = buildExpectationReport({subjects: [subject, stage('X01', 'baseline', 'concrete_proposal', false)]});
  assert.equal(result.historical.mismatches, 1);
  assert.equal(result.applied.eligible_fields, 1); assert.equal(result.applied.mismatches, 0);
  assert.ok(result.applied.excluded_fields > 0);
  assert.ok(result.subjects[0].historical_expectations.explicit_field_comparisons);
  assert.ok(result.subjects[0].applied_expectations.field_comparisons);
  assert.equal(Object.hasOwn(result, 'field_comparisons'), false);
  assert.equal(result.production_report_wired, false);
  assert.equal(result.user_final, 'not_run'); assert.equal(result.M1_complete, false);
});

test('Task4 missing source refs and unsupported case give explicit exclusions', async () => {
  const {compareAppliedExpectations} = await api(); const a = p03();
  excluded(compareAppliedExpectations({...a, slot: {...a.slot, case_ref: null}}), 'case_ref_mismatch');
  const result = compareAppliedExpectations({...a, slot: {...a.slot, case_id: 'D10'}});
  assert.equal(result.status, 'not_evaluated'); assert.equal(result.mismatch_rate, null);
  assert.equal(result.reason, 'no_applied_expectation_for_case');
});

test('Task4 checker tables are absent from every existing model-facing source', async () => {
  await api();
  const before = json(path.join(c41, 'TASK04-before-v01/before.json'));
  const historicalRoot = path.join(base, 'wholeflow-meaning-boundary-v01');
  const permitted = new Set(['profile.json', 'dependency-files.json', 'source-provenance.json', 'source-files.json', 'tests/policy.test.mjs', 'tests/f01-binding.test.mjs']);
  const retargeted = new Set(['wiring/base-slot-binding.mjs', 'prompt-overlay/source-lock.json', 'prompt-overlay/pins.mjs']);
  const relativeOf = file => {
    const relative = path.relative(historicalRoot, file);
    assert.ok(relative && !path.isAbsolute(relative) && relative !== '..' && !relative.startsWith('..' + path.sep), 'Historical owned source required');
    return relative.split(path.sep).join('/');
  };
  const frozen = relative => {
    const matches = before.sources.filter(row => relativeOf(row.record_ref) === relative);
    assert.equal(matches.length, 1, 'One exact historical relative path required: ' + relative);
    const row = matches[0], raw = fs.readFileSync(row.snapshot);
    assert.equal(rawHash(raw), row.sha256); assert.equal(raw.length, row.bytes);
    return row;
  };
  // Derive expected bytes from immutable snapshots, never from current owned bytes.
  const coordinateJson = new Set(['policy/f01-policy-binding.json', 'policy/f01-prompt-lock.json', 'prompt-overlay/bindings.json', 'prompt-overlay/source-lock.json']);
  const expectedCache = new Map(), active = new Set();
  const expectedDescriptor = relative => {
    const raw = expectedBytes(relative);
    return {record_ref: path.join(root, ...relative.split('/')), sha256: rawHash(raw), bytes: raw.length};
  };
  const relocate = value => {
    if (Array.isArray(value)) return value.map(relocate);
    if (value && typeof value === 'object') {
      if (['record_ref', 'sha256', 'bytes'].every(key => Object.hasOwn(value, key))) {
        const relative = path.relative(historicalRoot, value.record_ref);
        if (relative && !path.isAbsolute(relative) && relative !== '..' && !relative.startsWith('..' + path.sep)) return {...value, ...expectedDescriptor(relative.split(path.sep).join('/'))};
        assert.deepEqual(pin(value.record_ref), {record_ref: value.record_ref, sha256: value.sha256, bytes: value.bytes});
        return structuredClone(value);
      }
      return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, relocate(item)]));
    }
    return value;
  };
  function expectedBytes(relative) {
    if (expectedCache.has(relative)) return expectedCache.get(relative);
    assert.equal(active.has(relative), false, 'Snapshot expectation cycle'); active.add(relative);
    const row = frozen(relative); let raw = fs.readFileSync(row.snapshot);
    if (relative === 'wiring/base-slot-binding.mjs') raw = Buffer.from(raw.toString('utf8')
      .replace("from '../../wholeflow-stage-evaluation-v01/wiring/bindings.mjs'", "from './base-bindings.mjs'")
      .replace('// Task3 retains the original wholeflow wiring identity. Task5 must retarget the\n// wiringRef/WIRING import above; new prompt refs below identify this reader now.', '// Task5 uses the new fixed wholeflow wiring with the existing slot ownership checks.'));
    else if (coordinateJson.has(relative)) raw = Buffer.from(JSON.stringify(relocate(JSON.parse(raw)), null, 2) + '\n');
    else if (relative === 'prompt-overlay/pins.mjs') {
      let exports = 0;
      raw = Buffer.from(raw.toString('utf8').replace(/Object\.freeze\((\{[^\n]+\})\)/gu, (_match, descriptor) => { exports++; return 'Object.freeze(' + JSON.stringify(relocate(JSON.parse(descriptor))) + ')'; }));
      assert.equal(exports, 2, 'Exactly the original binding and source-lock descriptors required');
    }
    active.delete(relative); expectedCache.set(relative, raw); return raw;
  }
  const originalBinding = fs.readFileSync(frozen('wiring/base-slot-binding.mjs').snapshot, 'utf8');
  assert.equal(fs.readFileSync(path.join(root, 'wiring/base-slot-binding.mjs'), 'utf8'), originalBinding
    .replace("from '../../wholeflow-stage-evaluation-v01/wiring/bindings.mjs'", "from './base-bindings.mjs'")
    .replace('// Task3 retains the original wholeflow wiring identity. Task5 must retarget the\n// wiringRef/WIRING import above; new prompt refs below identify this reader now.', '// Task5 uses the new fixed wholeflow wiring with the existing slot ownership checks.'));
  const oldLock = json(frozen('prompt-overlay/source-lock.json').snapshot);
  const expectedLock = relocate(oldLock);
  const ownedBinding = path.join(root, 'wiring/base-slot-binding.mjs');
  assert.equal(expectedLock.sources.filter(row => row.record_ref === ownedBinding).length, 1);
  assert.deepEqual(json(path.join(root, 'prompt-overlay/source-lock.json')), expectedLock);
  assert.deepEqual(fs.readFileSync(path.join(root, 'prompt-overlay/pins.mjs')), expectedBytes('prompt-overlay/pins.mjs'));
  for (const row of before.sources) {
    const relative = relativeOf(row.record_ref), current = path.join(root, ...relative.split('/'));
    frozen(relative);
    if (permitted.has(relative)) continue;
    assert.deepEqual(fs.readFileSync(current), expectedBytes(relative), relative);
    if (!retargeted.has(relative) && !coordinateJson.has(relative)) assert.equal(rawHash(fs.readFileSync(current)), row.sha256, relative);
    if (relative.endsWith('.mjs') && !relative.startsWith('tests/')) assert.doesNotMatch(fs.readFileSync(current, 'utf8'), /checker\/|applied-expectations|scoped-confirmations/u);
  }
});

test('Task4 real P02 candidate and baseline after-A04 outputs bind to their original sources', async () => {
  const {compareAppliedExpectations} = await api();
  for (const arm of ['candidate', 'baseline']) {
    const prefix = path.join(old, `P02-R1-${arm}/conversation`, arm === 'candidate' ? 'n05-5' : 'turn-5');
    const inputRef = pin(path.join(prefix, arm === 'candidate' ? '000005-model-input.json' : '000001-input.json'));
    const outputRef = pin(path.join(prefix, arm === 'candidate' ? '000014-raw-output.bin' : '000009-raw-output.bin'));
    const result = compareAppliedExpectations({slot: slot('P02', arm), checkpointIds: ['after-A04'], inputRef, outputRef, output: json(outputRef.record_ref), meaning: null,
      ...(arm === 'baseline' ? {executionBinding: realBaseline().executionBinding} : {})});
    assert.deepEqual(eligible(result).map(row => [row.expected, row.actual, row.status]), [['idea', 'concrete_proposal', 'mismatch']]);
  }
});

test('Task4 an unknown extra checkpoint cannot be smuggled alongside the applicable checkpoint', async () => {
  const {compareAppliedExpectations} = await api();
  excluded(compareAppliedExpectations({...p03(), checkpointIds: ['initial', 'nonexistent']}), 'checkpoint_not_reached');
});

test('Task4 checker source drift fails closed without rewriting the source', async () => {
  const {compareAppliedExpectations} = await api();
  const read = fs.readFileSync, target = path.join(root, 'checker/applied-expectations.json');
  const before = read(target);
  fs.readFileSync = function(p, ...args) { const result = read.call(this, p, ...args); return p === target ? Buffer.concat([result, Buffer.from(' ')]) : result; };
  try { assert.throws(() => compareAppliedExpectations(p03()), /byte count drift|hash drift/u); }
  finally { fs.readFileSync = read; }
  assert.deepEqual(read(target), before);
});

test('Task4 zero eligible sidecar rates remain null with explicit unsupported-case exclusion', async () => {
  const {buildExpectationReport} = await reportApi();
  const a = p03(); a.slot = {...a.slot, case_id: 'D10'};
  const report = buildExpectationReport({subjects: [a]});
  assert.equal(report.applied.status, 'not_evaluated'); assert.equal(report.applied.mismatch_rate, null);
  assert.equal(report.historical.status, 'not_evaluated'); assert.equal(report.historical.mismatch_rate, null);
  assert.equal(report.applied.excluded_subjects, 1);
  assert.ok(report.applied.subject_exclusions.some(row => row.reason === 'no_applied_expectation_for_case'));
});

test('Task4 D16 separately bound SB06 result is preserved and stale binding is excluded', async () => {
  const {inspectExpectations} = await api(); const {buildExpectationReport} = await reportApi();
  const s = inspectExpectations().confirmations.items.find(row => row.id === 'C39-U04').subject;
  const meaningValue = json(s.meaning_ref.record_ref);
  const sb06Value = {rule_id: 'SB06', policy_version: 'M1-SEMANTIC-BOUNDARY-0.1', input_ref: s.input_ref, output_ref: s.output_ref, meaning_ref: s.meaning_ref,
    status: 'undetermined', public_reason: 'Synthetic separate local review record; no natural-language accuracy claim.'};
  const args = {slot: slot('D16', 'candidate', 2), checkpointIds: ['initial'], inputRef: s.input_ref, outputRef: s.output_ref, output: json(s.output_ref.record_ref),
    meaning: {ref: s.meaning_ref, value: meaningValue, sb06: {ref: save(sb06Value), value: sb06Value}}};
  const result = buildExpectationReport({subjects: [args]}).subjects[0].d16_review;
  assert.equal(result.sb06_result.status, 'recorded_for_review'); assert.deepEqual(result.sb06_result.value, sb06Value);
  sb06Value.output_ref = {...s.output_ref, sha256: '0'.repeat(64)};
  args.meaning.sb06 = {ref: save(sb06Value), value: sb06Value};
  const stale = buildExpectationReport({subjects: [args]}).subjects[0].d16_review;
  assert.equal(stale.sb06_result.status, 'not_evaluated_missing_binding');
  assert.deepEqual(stale.future_comparison, meaningValue.m07_assessment.future_comparison);
});

test('Task4 baseline exact saved R1 control cannot be attributed to scheduled R2 or R3', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline();
  assert.equal(compareAppliedExpectations(a).eligible_fields, 1);
  for (const repeat of [2, 3]) excluded(compareAppliedExpectations({...a, slot: slot('P02', 'baseline', repeat)}), 'baseline_slot_ownership_mismatch');
});

test('Task4 baseline active checkpoint set must equal the saved outcome context', async () => {
  const {compareAppliedExpectations} = await api();
  excluded(compareAppliedExpectations({...realBaseline(), checkpointIds: ['after-A03', 'after-A04']}), 'baseline_checkpoint_binding_mismatch');
});

test('Task4 baseline missing execution evidence never adds an eligible denominator', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline(); delete a.executionBinding;
  excluded(compareAppliedExpectations(a), 'baseline_execution_binding_missing');
});

test('Task4 baseline a caller-authored slot label is not saved ownership evidence', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline();
  a.executionBinding = {slot_id: a.slot.slot_id, checkpoint_ids: a.checkpointIds, input_ref: a.inputRef, output_ref: a.outputRef};
  excluded(compareAppliedExpectations(a), 'baseline_execution_binding_missing');
});

test('Task4 baseline stale saved conversation descriptor is excluded', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline();
  a.executionBinding.conversation_ref.sha256 = '0'.repeat(64);
  excluded(compareAppliedExpectations(a), 'baseline_execution_artifact_invalid');
});

test('Task4 baseline copied conversation bytes outside its owned slot do not substitute', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline();
  a.executionBinding.conversation_ref = save(json(a.executionBinding.conversation_ref.record_ref));
  excluded(compareAppliedExpectations(a), 'baseline_slot_ownership_mismatch');
});

test('Task4 baseline forged factory turn context cannot reuse the real generation wire', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline();
  const originalRef = a.executionBinding.factory_ref, factory = json(originalRef.record_ref);
  factory.roles.find(row => row.role === 'baseline_generation' && row.turn_index === 5).turn_index = 4;
  const replacement = Buffer.from(JSON.stringify(factory, null, 2) + '\n');
  a.executionBinding.factory_ref = {...originalRef, sha256: rawHash(replacement), bytes: replacement.length};
  const read = fs.readFileSync;
  fs.readFileSync = function(p, ...args) { return p === originalRef.record_ref ? replacement : read.call(this, p, ...args); };
  try { excluded(compareAppliedExpectations(a), 'baseline_role_context_mismatch'); }
  finally { fs.readFileSync = read; }
});

test('Task4 baseline stale real transport evidence is excluded before field access', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline();
  const outcome = json(a.executionBinding.outcome_ref.record_ref), bridge = json(outcome.transport_ref.record_ref);
  const read = fs.readFileSync;
  fs.readFileSync = function(p, ...args) { const bytes = read.call(this, p, ...args); return p === bridge.transport_record.record_ref ? Buffer.concat([bytes, Buffer.from(' ')]) : bytes; };
  try { excluded(compareAppliedExpectations(a), 'baseline_execution_artifact_invalid'); }
  finally { fs.readFileSync = read; }
});

test('Task4 baseline successful binding retains the consumed saved execution references', async () => {
  const {compareAppliedExpectations} = await api(), a = realBaseline('P02', 2);
  const row = eligible(compareAppliedExpectations(a))[0];
  assert.equal(row.status, 'matched');
  assert.deepEqual(row.execution_binding.checkpoint_ids, ['after-A04']);
  assert.equal(row.execution_binding.slot.slot_id, 'P02-R2-baseline');
  assert.ok(row.execution_binding.consumed_refs.some(ref => ref.record_ref === a.executionBinding.outcome_ref.record_ref));
  assert.ok(row.execution_binding.consumed_refs.some(ref => ref.record_ref.endsWith('transport.json')));
});

test('Task4 D16 report rejects an exact N05 pair relabeled as a different slot', async () => {
  const {inspectExpectations} = await api(), {buildExpectationReport} = await reportApi();
  const s = inspectExpectations().confirmations.items.find(row => row.id === 'C39-U04').subject;
  const subject = {slot: slot('D16', 'candidate', 1), checkpointIds: ['initial'], inputRef: s.input_ref, outputRef: s.output_ref,
    output: json(s.output_ref.record_ref), meaning: {ref: s.meaning_ref, value: json(s.meaning_ref.record_ref)}};
  const observation = buildExpectationReport({subjects: [subject]}).subjects[0].d16_review;
  assert.equal(observation.status, 'not_evaluated_missing_binding');
  assert.equal(observation.reason, 'd16_slot_identity_mismatch');
  assert.equal(observation.first_action, null);
  assert.equal(observation.future_comparison, null);
});

test('Task4 historical F01 evidence retains its exact validated request and raw references', async () => {
  const {compareHistoricalExpectations} = await api(), a = historicalCandidate();
  const result = compareHistoricalExpectations(a);
  for (const row of result.rows) assert.deepEqual(row.ai_evidence, a.aiRows);
  assert.equal(result.meaning_evidence_binding.family, 'F01-M01-M08');
  assert.equal(result.meaning_evidence_binding.source_rows, 'ai_rows');
  assert.ok(result.meaning_evidence_binding.consumed_refs.some(ref => ref.record_ref === a.meaningRequestRef.record_ref));
  assert.ok(result.meaning_evidence_binding.consumed_refs.some(ref => ref.record_ref === a.meaningRef.record_ref));
  assert.equal(result.meaning_evidence_binding.semantic_approval, 'not_run');
});

test('Task4 rejects foreign or changed F01 historical rows before comparison or sidecar reporting', async () => {
  const {compareHistoricalExpectations, inspectExpectations} = await api(), {buildExpectationReport} = await reportApi();
  const a = historicalCandidate(), foreign = inspectExpectations().confirmations.items.find(row => row.id === 'C39-U01').subject.meaning_ref;
  const foreignRows = json(foreign.record_ref).ai_rows;
  assert.notDeepEqual(foreignRows, a.aiRows);
  assert.throws(() => compareHistoricalExpectations({...a, aiRows: foreignRows}), /Historical AI rows differ from validated meaning evidence/);
  const changed = structuredClone(a.aiRows); changed[0].reason += ' changed by caller';
  assert.throws(() => compareHistoricalExpectations({...a, aiRows: changed}), /Historical AI rows differ from validated meaning evidence/);
  assert.throws(() => buildExpectationReport({subjects: [{...p03(), historical: {...a, aiRows: foreignRows}}]}), /Historical AI rows differ from validated meaning evidence/);
});

test('Task4 historical F01 meaning and request must bind the declared pair and original family', async () => {
  const {compareHistoricalExpectations, inspectExpectations} = await api(), a = historicalCandidate();
  const foreign = inspectExpectations().confirmations.items.find(row => row.id === 'C39-U01').subject.meaning_ref;
  assert.throws(() => compareHistoricalExpectations({...a, meaningRef: foreign, aiRows: json(foreign.record_ref).ai_rows}), /Historical F01 meaning pair mismatch/);
  const request = json(a.meaningRequestRef.record_ref); request.output_sha256 = '0'.repeat(64);
  assert.throws(() => compareHistoricalExpectations({...a, meaningRequestRef: save(request)}), /Historical F01 request pair mismatch/);
  const baseline = historicalBaseline();
  assert.throws(() => compareHistoricalExpectations({...a, meaningRef: baseline.meaningRef, aiRows: baseline.aiRows}), /Historical F01 meaning family mismatch/);
});

test('Task4 missing historical meaning or F01 request is an explicit provenance failure', async () => {
  const {compareHistoricalExpectations} = await api(), a = historicalCandidate();
  assert.throws(() => compareHistoricalExpectations({...a, meaningRef: null, aiRows: []}), /Historical meaning evidence is required/);
  assert.throws(() => compareHistoricalExpectations({...a, meaningRequestRef: null}), /Historical F01 meaning request descriptor is required/);
  assert.throws(() => compareHistoricalExpectations({...a, meaningRequestRef: {...a.meaningRequestRef, sha256: '0'.repeat(64)}}), /Artifact hash drift/);
});

test('Task4 historical baseline uses validated understanding and retains its saved reader chain', async () => {
  const {compareHistoricalExpectations} = await api(), a = historicalBaseline(), saved = json(a.meaningRef.record_ref);
  const result = compareHistoricalExpectations(a), binding = result.meaning_evidence_binding;
  assert.ok(result.rows.length > 0);
  for (const row of result.rows) assert.deepEqual(row.ai_evidence, a.aiRows);
  assert.equal(binding.family, 'B-M01-M08'); assert.equal(binding.source_rows, 'assessment.understanding');
  const bridge = json(saved.transport_ref.record_ref);
  for (const ref of [a.meaningRef, saved.request_ref, saved.raw_ref, saved.validation_ref, saved.transport_ref, bridge.transport_record, ...bridge.events]) {
    assert.ok(binding.consumed_refs.some(row => row.record_ref === ref.record_ref && row.sha256 === ref.sha256));
  }
  assert.equal(binding.semantic_approval, 'not_run');
});

test('Task4 rejects baseline review verdicts or changed understanding as historical row substitutes', async () => {
  const {compareHistoricalExpectations} = await api(), a = historicalBaseline(), saved = json(a.meaningRef.record_ref);
  const raw = json(saved.raw_ref.record_ref);
  assert.notDeepEqual(raw.review.verdicts, a.aiRows);
  assert.throws(() => compareHistoricalExpectations({...a, aiRows: raw.review.verdicts}), /Historical AI rows differ from validated meaning evidence/);
  const changed = structuredClone(a.aiRows); changed[0].reason += ' changed by caller';
  assert.throws(() => compareHistoricalExpectations({...a, aiRows: changed}), /Historical AI rows differ from validated meaning evidence/);
});

test('Task4 historical baseline rejects a foreign pair, wrong family or missing reader context', async () => {
  const {compareHistoricalExpectations} = await api(), a = historicalBaseline(), other = historicalBaseline(2), f01 = historicalCandidate();
  assert.throws(() => compareHistoricalExpectations({...a, meaningRef: other.meaningRef, aiRows: other.aiRows}), /Historical baseline meaning pair mismatch/);
  assert.throws(() => compareHistoricalExpectations({...a, meaningRef: f01.meaningRef, aiRows: f01.aiRows}), /Historical baseline meaning family mismatch/);
  assert.throws(() => compareHistoricalExpectations({...a, roots: null}), /Historical baseline artifact roots are required/);
  assert.throws(() => compareHistoricalExpectations({...a, executionMode: null}), /Historical baseline execution mode is required/);
});

test('Task4 sidecar permits distinct N05 outer and validated F01 historical pairs at the same slot', async () => {
  const {buildExpectationReport} = await reportApi(), outer = stage('P03', 'candidate', 'idea');
  const historical = historicalCandidate();
  assert.notDeepEqual(outer.inputRef, historical.inputRef);
  assert.notDeepEqual(outer.outputRef, historical.outputRef);
  const result = buildExpectationReport({subjects: [{...outer, historical}]});
  assert.deepEqual(result.subjects[0].historical_expectations.meaning_ref, historical.meaningRef);
  assert.ok(result.historical.mismatches > 0);
  assert.equal(result.applied.eligible_fields, 0);
  assert.equal(result.production_report_wired, false);
});

test('Task4 local no-model guard and unchanged invariants are recorded', () => {
  assert.deepEqual(globalThis.localForbiddenAttempts, []);
  const result = {actual_model_calls: 0, probe_calls: 0, automatic_retries: 0, forbidden_attempts: globalThis.localForbiddenAttempts,
    synthetic_semantics_are_not_natural_language_accuracy: true, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false, M1_complete: false, closed_trial_resume: false};
  fs.writeFileSync(path.join(process.env.TASK04_PROOF_DIR, 'task04-no-model-guard.json'), JSON.stringify(result, null, 2) + '\n', {flag: 'wx'});
});
