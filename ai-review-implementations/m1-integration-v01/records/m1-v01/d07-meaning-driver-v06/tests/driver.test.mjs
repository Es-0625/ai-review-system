import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, readdirSync, mkdirSync, existsSync, renameSync} from 'node:fs';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {join, resolve} from 'node:path';
import {randomUUID} from 'node:crypto';

const home = fileURLToPath(new URL('../', import.meta.url));
const api = await import('../driver.mjs').catch(() => ({}));
const fixtures = await import('../simulation.mjs').catch(() => ({}));
const json = p => JSON.parse(readFileSync(p, 'utf8'));
const unique = label => `test-${label}-${randomUUID()}`;
function requireAPI() { assert.equal(typeof api.prepareRun, 'function', 'Focused meaning driver is not implemented yet'); }
async function prepared(label = 'run') {
  requireAPI();
  return api.prepareRun({name: unique(label), executionMode: 'simulation'});
}
async function execute(options = {}) {
  const run = await prepared();
  await api.preflightRun({runDirectory: run.directory});
  const summary = await api.executeRun({runDirectory: run.directory, simulation: options});
  return {run, summary};
}

test('prepare predeclares exact six originals three times with no report generation', async () => {
  const run = await prepared('plan');
  const plan = json(join(run.directory, 'plan.json'));
  assert.equal(plan.slots.length, 18);
  assert.equal(new Set(plan.slots.map(s => s.original_slot_id)).size, 6);
  for (const original of plan.originals) {
    const slots = plan.slots.filter(s => s.original_slot_id === original.original_slot_id);
    assert.deepEqual(slots.map(s => s.repeat), [1, 2, 3]);
    assert.ok(slots.every(s => s.original_input.sha256 === original.original_input.sha256 && s.original_output.sha256 === original.original_output.sha256));
  }
  assert.equal(plan.new_report_generation, false);
  assert.equal(plan.time_and_cost_policy, 'record_only');
  assert.equal(plan.automatic_retry, 0);
});

test('all 18 synthetic receipts complete as simulation with separate call accounting', async () => {
  const {run, summary} = await execute();
  assert.deepEqual(summary.counts, {planned: 18, attempted: 18, valid: 18, invalid: 0, unavailable: 0, not_run: 0});
  assert.equal(summary.execution_mode, 'simulation');
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.simulated_model_calls, 18);
  assert.equal(summary.unique_threads, 18);
  assert.equal(summary.environment_probe_model_calls, 0);
  assert.ok(summary.repeat_stability.every(r => r.valid_repeats === 3 && r.verdicts_stable === true));
  assert.equal(summary.repeat_stability.length, 6);
  assert.equal(summary.M1_complete, false);
  assert.equal(summary.user_final, 'not_run');
  assert.equal(summary.approval_expanded, false);
  assert.equal(summary.R3_B, 'undetermined');
  assert.equal(summary.automatic_full_156_start, false);
  assert.ok(summary.permission_evidence.length === 18 && summary.permission_evidence.every(e => e.root_review_needed && e.automated_permission_match === null));
  assert.deepEqual((await api.collectRun({runDirectory: run.directory})).counts, summary.counts);
});

test('semantic mismatches continue the fixed 18 observations and block next stage', async () => {
  const {summary} = await execute({faultAt: 5, fault: 'semantic_observed'});
  assert.equal(summary.counts.valid, 18);
  assert.ok(summary.field_checks.some(f => f.status === 'mismatch'));
  assert.equal(summary.next_stage_ready, false);
  assert.equal(summary.next_stage_blockers.includes('scoped_field_mismatch'), true);
  assert.equal(summary.new_judge_output_is_user_confirmed, false);
});

test('structural invalidity preserves raw output and stops future slots', async () => {
  const {run, summary} = await execute({faultAt: 2, fault: 'structural'});
  assert.deepEqual(summary.counts, {planned: 18, attempted: 2, valid: 1, invalid: 1, unavailable: 0, not_run: 16});
  const row = summary.slots[1];
  assert.equal(readFileSync(row.raw_output.record_ref, 'utf8'), '{"not_a_meaning_response":true}\n');
  assert.equal(json(row.checkpoint.record_ref).status, 'invalid');
  assert.equal(json(join(run.directory, 'execution', 'summary.json')).counts.not_run, 16);
});

test('transport unavailable preserves partial raw failure and stops without retries', async () => {
  const {summary} = await execute({faultAt: 1, fault: 'unavailable'});
  assert.deepEqual(summary.counts, {planned: 18, attempted: 1, valid: 0, invalid: 0, unavailable: 1, not_run: 17});
  assert.equal(summary.slots[0].failure.code, 'SIMULATED_UNAVAILABLE');
  assert.ok(summary.slots[0].transport_record);
  assert.equal(summary.slots[0].actual_model_calls, 0);
  assert.equal(summary.slots[0].simulated_model_calls, 0);
  assert.equal(summary.automatic_retry, 0);
});

test('duplicate destinations are refused before any existing artifact write', async () => {
  const run = await prepared('duplicate');
  const before = readFileSync(join(run.directory, 'freeze.json'));
  const names = readdirSync(run.directory).sort();
  await assert.rejects(api.prepareRun({name: run.name, executionMode: 'simulation'}), /already exists/);
  assert.deepEqual(readFileSync(join(run.directory, 'freeze.json')), before);
  assert.deepEqual(readdirSync(run.directory).sort(), names);
});

test('single-use preflight and execution refuse retry or resume', async () => {
  const {run} = await execute({faultAt: 1, fault: 'unavailable'});
  const before = readFileSync(join(run.directory, 'execution', 'summary.json'));
  await assert.rejects(api.executeRun({runDirectory: run.directory}), /already exists/);
  await assert.rejects(api.preflightRun({runDirectory: run.directory}), /already exists/);
  assert.deepEqual(readFileSync(join(run.directory, 'execution', 'summary.json')), before);
});

test('source binding change blocks dispatch and records all 18 as not run', async () => {
  const run = await prepared('changed-source');
  await api.preflightRun({runDirectory: run.directory});
  const plan = json(join(run.directory, 'plan.json'));
  writeFileSync(plan.originals[0].request.record_ref, '\n', {flag: 'a'});
  const result = await api.executeRun({runDirectory: run.directory});
  assert.equal(result.counts.attempted, 0);
  assert.equal(result.counts.not_run, 18);
  assert.match(result.stop_reason.message, /binding|hash/i);
});

test('permission mutation blocks dispatch without adding calls', async () => {
  const run = await prepared('permission');
  await api.preflightRun({runDirectory: run.directory});
  writeFileSync(join(run.directory, 'permission.json'), '{}\n');
  const result = await api.executeRun({runDirectory: run.directory});
  assert.equal(result.counts.attempted, 0);
  assert.equal(result.actual_model_calls, 0);
  assert.equal(result.counts.not_run, 18);
});

test('pause cancel and authorization revocation all fail current control', async () => {
  for (const patch of [{command: 'pause'}, {command: 'cancel'}, {authorization_revoked: true}]) {
    const run = await prepared('control');
    await api.preflightRun({runDirectory: run.directory});
    const path = join(run.directory, 'control.json');
    writeFileSync(path, JSON.stringify({...json(path), ...patch}));
    const result = await api.executeRun({runDirectory: run.directory});
    assert.equal(result.counts.attempted, 0);
    assert.equal(result.counts.not_run, 18);
  }
});

test('current control monitor aborts the owned synthetic transport while waiting', async () => {
  const run = await prepared('monitor');
  await api.preflightRun({runDirectory: run.directory});
  const path = join(run.directory, 'control.json');
  const running = api.executeRun({runDirectory: run.directory, simulation: {faultAt: 1, fault: 'wait_for_abort'}});
  const interval = setInterval(() => {
    if (existsSync(join(run.directory, 'execution', 'slots', '01', 'fixture-waiting.json'))) {
      writeFileSync(path, JSON.stringify({...json(path), command: 'cancel'})); clearInterval(interval);
    }
  }, 10);
  try {
    const result = await running;
    assert.equal(result.counts.attempted, 1);
    assert.equal(result.counts.not_run, 17);
    assert.equal(result.slots[0].status, 'unavailable');
    assert.equal(result.slots[0].simulated_model_calls, 1);
    assert.equal(result.slots[0].failure.code, 'CONTROL_BLOCKED');
  } finally { clearInterval(interval); }
});

test('invalid receipt hashes reject output while retaining its raw bytes', async () => {
  const {summary} = await execute({faultAt: 1, fault: 'receipt_hash'});
  assert.equal(summary.counts.invalid, 1);
  assert.equal(summary.counts.not_run, 17);
  assert.ok(summary.slots[0].raw_output);
  assert.match(summary.slots[0].failure.message, /hash|receipt/i);
});

test('unknown dispatch count stays null and cannot be adopted as valid', async () => {
  const {summary} = await execute({faultAt: 1, fault: 'unknown_calls'});
  assert.equal(summary.counts.invalid, 1);
  assert.equal(summary.simulated_model_calls, null);
  assert.equal(summary.slots[0].simulated_model_calls, null);
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.known_simulated_model_calls, 0);
});

test('duplicate keys and markdown wrappers are not repaired into JSON', async () => {
  for (const fault of ['duplicate_json', 'markdown_json']) {
    const {summary} = await execute({faultAt: 1, fault});
    assert.equal(summary.counts.invalid, 1);
    assert.equal(summary.counts.not_run, 17);
    assert.equal(summary.slots[0].response, null);
    assert.ok(summary.slots[0].raw_output);
  }
});

test('prepared payload contains no approved answer or expectation keys', async () => {
  const run = await prepared('payload');
  const forbidden = /^(?:oracle|development_expectations|developmentExpectations|approved_field_expectations|confirmed_value|source_permission|confirmation_id|checker_side_only)$/;
  function inspect(value) {
    if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) { assert.equal(forbidden.test(k), false, k); inspect(v); }
  }
  for (const original of json(join(run.directory, 'plan.json')).originals) inspect(json(original.request.record_ref));
});

test('simulation cannot satisfy live proof or accept an arbitrary runner', async () => {
  requireAPI();
  await assert.rejects(api.prepareRun({name: unique('live'), executionMode: 'live'}), /proof/i);
  const run = await prepared('runner');
  await api.preflightRun({runDirectory: run.directory});
  await assert.rejects(api.executeRun({runDirectory: run.directory, runner: async () => { throw new Error('must not run'); }}), /unexpected|runner/i);
});

test('collector detects a changed checkpoint and does not silently bless saved summary', async () => {
  const {run, summary} = await execute({faultAt: 1, fault: 'unavailable'});
  writeFileSync(summary.slots[0].checkpoint.record_ref, '\n', {flag: 'a'});
  await assert.rejects(api.collectRun({runDirectory: run.directory}), /hash|binding/i);
});

test('requirement observed future and verdict fingerprints are separate per original', async () => {
  const {summary} = await execute();
  for (const r of summary.repeat_stability) {
    assert.equal(r.slot_ids.length, 3);
    assert.equal(r.requirement_stable, true);
    assert.equal(r.observed_stable, true);
    assert.equal(r.future_stable, true);
    assert.equal(r.verdicts_stable, true);
  }
  assert.equal(summary.field_checks.filter(r => r.confirmation_id === 'D07-U02').length, 6);
  assert.equal(summary.field_checks.filter(r => r.confirmation_id === 'D07-U03').length, 12);
  assert.equal(summary.field_checks.filter(r => r.confirmation_id === 'D07-U04').length, 9);
  assert.ok(summary.field_checks.every(r => !r.field.includes('requirement.target')));
});

test('strict fixed suite gate rejects skips missing counts and partial suites', () => {
  requireAPI();
  assert.equal(typeof api.inspectTap, 'function');
  for (const raw of ['# fail 0\n', 'TAP version 13\nok 1 - one\n1..1\n# tests 1\n# pass 1\n# fail 0\n']) assert.equal(api.inspectTap(raw).status, 'failed');
  const n = api.EXPECTED_TEST_COUNT;
  const valid = ['TAP version 13', ...Array.from({length: n}, (_, i) => `ok ${i+1} - case ${i+1}`), `1..${n}`, `# tests ${n}`, '# suites 0', `# pass ${n}`, '# fail 0', '# cancelled 0', '# skipped 0', '# todo 0', '# duration_ms 1'].join('\n');
  assert.equal(api.inspectTap(valid).status, 'passed');
  assert.equal(api.inspectTap(valid.replace('ok 1 - case 1', 'ok 1 - case 1 # SKIP')).status, 'failed');
  assert.equal(api.inspectTap(valid.replace('# tests '+n, '# tests '+n+'\n# tests '+n)).status, 'failed');
});

test('all preparation artifacts are owned by the isolated driver folder', async () => {
  const run = await prepared('boundary');
  assert.equal(resolve(run.directory).startsWith(resolve(home) + '\\'), process.platform === 'win32');
  assert.ok(json(join(run.directory, 'freeze.json')).files.every(f => typeof f.sha256 === 'string'));
  assert.equal(typeof fixtures.createSimulationRunner, 'function');
});

test('malformed frozen plan still yields all 18 original not-run checkpoints', async () => {
  const run = await prepared('broken-plan');
  await api.preflightRun({runDirectory: run.directory});
  writeFileSync(join(run.directory, 'plan.json'), '{malformed');
  const result = await api.executeRun({runDirectory: run.directory});
  assert.equal(result.counts.attempted, 0);
  assert.equal(result.counts.not_run, 18);
  assert.equal(new Set(result.slots.map(r => r.slot_id)).size, 18);
  assert.equal(result.slots[0].slot_id, 'MEANING-R1-D07-R1-candidate');
  assert.ok(existsSync(join(run.directory, 'execution', 'summary.json')));
});

test('absent fresh preflight blocks execution and preserves a complete not-run summary', async () => {
  const run = await prepared('no-preflight');
  const result = await api.executeRun({runDirectory: run.directory});
  assert.equal(result.counts.not_run, 18);
  assert.equal(result.counts.attempted, 0);
  assert.equal(result.actual_model_calls, 0);
});

test('a repeated thread ID invalidates the second slot and stops the remaining schedule', async () => {
  const {summary} = await execute({faultAt: 2, fault: 'reused_thread'});
  assert.equal(summary.counts.valid, 1);
  assert.equal(summary.counts.invalid, 1);
  assert.equal(summary.counts.not_run, 16);
  assert.match(summary.slots[1].failure.message, /fresh independent thread/);
});

test('source changes during a call prevent final adoption while preserving received raw bytes', async () => {
  const {summary} = await execute({faultAt: 1, fault: 'source_change'});
  assert.equal(summary.counts.unavailable, 1);
  assert.equal(summary.counts.not_run, 17);
  assert.equal(summary.slots[0].simulated_model_calls, 1);
  assert.ok(summary.slots[0].raw_output);
  assert.equal(summary.final_adoption, false);
});

test('collector rejects changed raw failure output even when the checkpoint is intact', async () => {
  const {run, summary} = await execute({faultAt: 1, fault: 'unavailable'});
  writeFileSync(summary.slots[0].raw_output.record_ref, 'changed');
  await assert.rejects(api.collectRun({runDirectory: run.directory}), /hash|binding/i);
});

// Copy only the execution module and its independently pinned schedule fixture.
// All ordinary imports still address this v05 implementation. Only the fallback
// source reader is redirected to the owned copy; no external source is mutated.
async function changedScheduleModule(run) {
  const owned = join(run.directory, 'owned-initialization-fixture'); mkdirSync(owned);
  const pins = json(join(home, 'source-pins.json'));
  const original = pins.files.find(r => r.record_ref.endsWith('meaning-repeat-subjects.json'));
  const schedule = join(owned, 'meaning-repeat-subjects.json'), pinFile = join(owned, 'source-pins.json');
  writeFileSync(schedule, readFileSync(original.record_ref));
  writeFileSync(pinFile, JSON.stringify({files: [...pins.files.filter(r => r.record_ref !== original.record_ref), {...original, record_ref: schedule}]}));
  let code = readFileSync(join(home, 'execution.mjs'), 'utf8');
  code = code.replace(/from '([^']+)'/g, (whole, spec) => spec.startsWith('.') ? `from ${JSON.stringify(pathToFileURL(resolve(home, spec)).href)}` : whole);
  code = code.replace("join(WORKSPACE, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01/meaning-repeat-subjects.json')", JSON.stringify(schedule));
  code = code.replace("join(HOME, 'source-pins.json')", JSON.stringify(pinFile));
  const moduleFile = join(owned, 'execution-owned-copy.mjs'); writeFileSync(moduleFile, code);
  writeFileSync(schedule, '\n', {flag: 'a'}); // Exact-byte binding must now fail.
  const module = await import(pathToFileURL(moduleFile).href);
  return {module, original, schedule};
}

test('missing prepared metadata retains a trusted source schedule and durable 18 not-run rows', async () => {
  const run = await prepared('missing-prepared');
  renameSync(join(run.directory, 'prepared.json'), join(run.directory, 'prepared.original.json'));
  const summary = await api.executeRun({runDirectory: run.directory});
  assert.deepEqual(summary.counts, {planned: 18, attempted: 0, valid: 0, invalid: 0, unavailable: 0, not_run: 18});
  assert.equal(summary.execution_mode, null);
  assert.equal(summary.freeze, null);
  assert.equal(summary.schedule_metadata.status, 'known');
  assert.equal(summary.schedule_metadata.source, 'independently_pinned_original_schedule');
  assert.equal(summary.actual_model_calls, 0);
  assert.ok(existsSync(join(run.directory, 'execution', 'initialization-failure.json')));
  assert.deepEqual((await api.collectRun({runDirectory: run.directory})).counts, summary.counts);
});

test('malformed prepared metadata records failure without inventing mode or freeze receipt', async () => {
  const run = await prepared('malformed-prepared');
  writeFileSync(join(run.directory, 'prepared.json'), '{malformed');
  const summary = await api.executeRun({runDirectory: run.directory});
  assert.equal(summary.counts.not_run, 18);
  assert.equal(summary.execution_mode, null);
  assert.equal(summary.freeze, null);
  assert.equal(summary.actual_model_calls, 0);
  assert.ok(summary.initialization_failures.some(r => r.stage === 'preparation_metadata'));
  assert.equal((await api.collectRun({runDirectory: run.directory})).counts.not_run, 18);
});

test('changed owned schedule blocks dispatch but a separately hash-bound plan records 18 not-run', async () => {
  const run = await prepared('changed-schedule-copy');
  const fixture = await changedScheduleModule(run);
  const summary = await fixture.module.executeRun({runDirectory: run.directory});
  assert.equal(summary.counts.not_run, 18);
  assert.equal(summary.counts.attempted, 0);
  assert.equal(summary.execution_mode, 'simulation');
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.schedule_metadata.source, 'hash_bound_frozen_plan');
  assert.ok(summary.initialization_failures.some(r => r.stage === 'original_schedule'));
  assert.equal((await fixture.module.collectRun({runDirectory: run.directory})).counts.not_run, 18);
});

test('untrusted schedule and unavailable preparation retain explicit unknown metadata with zero dispatch', async () => {
  const run = await prepared('unknown-schedule');
  const fixture = await changedScheduleModule(run);
  renameSync(join(run.directory, 'prepared.json'), join(run.directory, 'prepared.original.json'));
  const summary = await fixture.module.executeRun({runDirectory: run.directory});
  assert.deepEqual(summary.counts, {planned: null, attempted: 0, valid: 0, invalid: 0, unavailable: 0, not_run: null});
  assert.equal(summary.schedule_metadata.status, 'unknown');
  assert.equal(summary.schedule_metadata.source, null);
  assert.equal(summary.execution_mode, null);
  assert.equal(summary.freeze, null);
  assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.simulated_model_calls, 0);
  assert.deepEqual(summary.slots, []);
  assert.equal(summary.final_adoption, false);
  assert.equal(summary.structural_valid18, false);
  assert.equal(summary.next_stage_ready, false);
  assert.ok(existsSync(join(run.directory, 'execution', 'initialization-failure.json')));
  const collected = await fixture.module.collectRun({runDirectory: run.directory});
  assert.deepEqual(collected.counts, summary.counts);
  assert.equal(collected.schedule_metadata.status, 'unknown');
});
