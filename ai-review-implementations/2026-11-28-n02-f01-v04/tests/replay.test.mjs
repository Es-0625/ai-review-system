import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { bytes, newInput, ready, initialState } from '../candidate/tests/fixtures.mjs';
import { sha256 } from '../candidate/src/artifacts.mjs';
const api = await import('../evaluation/replay.mjs').catch(() => ({}));
async function fixture(count = 2) {
  const root = await mkdtemp(path.join(tmpdir(), 'f01-replay-test-'));
  await mkdir(path.join(root, 'data'));
  const schedule = [];
  for (let n = 0; n < count; n++) {
    const id = `DEV-TEST-${n}`; const input = newInput(id); const raw = bytes(input);
    const input_ref = `data/${id}-input.json`; const private_ref = `data/${id}-private.json`;
    await writeFile(path.join(root, input_ref), raw);
    await writeFile(path.join(root, private_ref), JSON.stringify({ state: initialState(), checkpoint: { scope: 'supported', decision: 'ready_for_review', next_action: 'handoff', all_completion_met: true, must_not_met: [], must_met: ['F01-C01'] } }));
    schedule.push({ replay_id: id, input_ref, private_ref, input_sha256: sha256(raw) });
  }
  return { root, runDirectory: path.join(root, 'run'), plan: { planned_outputs: count, schedule }, instructions: 'synthetic test instructions', verify: async () => {} };
}
function run(options) { assert.equal(typeof api.replaySnapshots, 'function'); return api.replaySnapshots(options); }
const good = async ({ inputBytes }) => ({ outputBytes: bytes(ready(JSON.parse(inputBytes))), transport: { status: 'completed', automatic_retries: 0 }, usage: { total_tokens: 7 } });

test('replay writes exact outputs and separate reports without adoption or user-semantic pass', async () => {
  const options = await fixture(); let calls = 0;
  const result = await run({ ...options, concurrency: 2, model: async args => { calls++; return good(args); } });
  assert.equal(calls, 2); assert.equal(result.observed, 2);
  assert.equal(result.automatic.passed, 2); assert.equal(result.expectation.passed, 2);
  assert.equal(result.user_final_semantic, 'not_run'); assert.equal(result.actual_adoptions, 0);
  assert.equal(result.actual_deliveries, 0); assert.equal(result.actual_handoffs, 0);
  const record = JSON.parse(await readFile(path.join(options.runDirectory, 'DEV-TEST-0', 'result.json'), 'utf8'));
  assert.equal(record.output_sha256, sha256(await readFile(path.join(options.runDirectory, 'DEV-TEST-0', 'output.raw.json'))));
  assert.equal(record.automatic_report.adoption.accepted, false);
});
test('one malformed model output is preserved and never repair-retried', async () => {
  const options = await fixture(); let calls = 0;
  const result = await run({ ...options, concurrency: 1, model: async args => { calls++; return calls === 1 ? { outputBytes: Buffer.from('{broken'), transport: { status: 'completed' } } : good(args); } });
  assert.equal(calls, 2); assert.equal(result.observed, 2);
  assert.equal(result.automatic.failed, 1); assert.equal(result.expectation.unavailable, 1);
  assert.equal(await readFile(path.join(options.runDirectory, 'DEV-TEST-0', 'output.raw.json'), 'utf8'), '{broken');
  assert.equal(result.automatic_retries, 0);
});
test('transport failure stops unscheduled work and does not retry the failed call', async () => {
  const options = await fixture(3); let calls = 0;
  const result = await run({ ...options, concurrency: 1, model: async () => { calls++; throw new Error('synthetic transport failure'); } });
  assert.equal(calls, 1); assert.equal(result.not_run, 2); assert.equal(result.transport_failed, 1);
  assert.match(result.stop_reason, /transport/);
});
test('freeze failure now rejects during whole-schedule preparation and preserves all not-run', async () => {
  const options = await fixture(); let calls = 0, checks = 0;
  await assert.rejects(run({ ...options, concurrency: 1, verify: async () => { if (++checks > 1) throw new Error('freeze mismatch'); }, model: async args => { calls++; return good(args); } }), /preflight/i);
  const result = JSON.parse(await readFile(path.join(options.runDirectory, 'expectation-preflight.json'), 'utf8'));
  assert.equal(calls, 0); assert.equal(result.not_run, 2); assert.equal(result.status, 'failed');
  assert.ok(result.rows.some(row => row.errors.some(error => /freeze mismatch/.test(error))));
});
test('existing run directory cannot be overwritten or resumed implicitly', async () => {
  const options = await fixture(); await mkdir(options.runDirectory); let calls = 0;
  await assert.rejects(run({ ...options, model: async args => { calls++; return good(args); } }), /EEXIST/);
  assert.equal(calls, 0);
});
test('result recording failure stops future calls, drains workers and preserves failure summary', async () => {
  const options = await fixture(5); let calls = 0;
  const model = async args => {
    const current = ++calls;
    if (current === 1) await writeFile(path.join(path.dirname(args.artifactDirectory), 'result.json'), 'preexisting synthetic collision', { flag: 'wx' });
    else await new Promise(resolve => setTimeout(resolve, 60));
    return good(args);
  };
  const result = await run({ ...options, concurrency: 3, model });
  assert.ok(calls <= 3, `pending work must not be started after record failure; got ${calls}`);
  assert.equal(result.started_count, calls);
  assert.equal(result.not_run, 5 - calls);
  assert.equal(result.recording_failed, 1);
  assert.match(result.stop_reason, /recording_or_validation.*EEXIST/);
  assert.equal(result.status, 'failed');
  const failed = result.results.find(r => r.recording_error);
  assert.equal(failed.result_ref, null);
  const fallback = JSON.parse(await readFile(failed.failure_ref, 'utf8'));
  assert.equal(sha256(Buffer.from(fallback.output_bytes_base64, 'base64')), failed.output_sha256);
  assert.equal(JSON.parse(await readFile(path.join(options.runDirectory, 'summary.json'), 'utf8')).recording_failed, 1);
  assert.equal(await readFile(path.join(options.runDirectory, failed.replay_id, 'result.json'), 'utf8'), 'preexisting synthetic collision');
});

test('P01 last-slot invalid checkpoint blocks every earlier model invocation and records all rows', async () => {
  const options = await fixture(4); let calls = 0;
  const last = options.plan.schedule.at(-1);
  const privateData = JSON.parse(await readFile(path.join(options.root, last.private_ref), 'utf8'));
  privateData.checkpoint.completion_results = { 'F01-C03': 'not_met' };
  await writeFile(path.join(options.root, last.private_ref), JSON.stringify(privateData));
  await assert.rejects(run({ ...options, model: async args => { calls++; return good(args); } }), /preflight/i);
  const report = JSON.parse(await readFile(path.join(options.runDirectory, 'expectation-preflight.json'), 'utf8'));
  assert.equal(calls, 0);
  assert.deepEqual({ kind: report.kind, status: report.status, planned_outputs: report.planned_outputs, model_started: report.model_started, observed_outputs: report.observed_outputs, not_run: report.not_run }, { kind: 'f01_checkpoint_definition_preflight', status: 'failed', planned_outputs: 4, model_started: 0, observed_outputs: 0, not_run: 4 });
  assert.equal(report.rows.length, 4); assert.equal(report.rows[0].status, 'passed');
  assert.equal(report.rows.at(-1).replay_id, last.replay_id); assert.equal(report.rows.at(-1).status, 'unavailable');
  assert.ok(report.rows.at(-1).errors.length);
});
for (const mode of ['missing', 'malformed', 'unreadable-directory']) {
  test(`preflight private ${mode} records preparation failure and starts zero models`, async () => {
    const options = await fixture(); let calls = 0; const slot = options.plan.schedule.at(-1);
    if (mode === 'missing') slot.private_ref = 'data/missing.json';
    if (mode === 'malformed') await writeFile(path.join(options.root, slot.private_ref), '{broken');
    if (mode === 'unreadable-directory') slot.private_ref = 'data';
    await assert.rejects(run({ ...options, model: async args => { calls++; return good(args); } }), /preflight/i);
    const report = JSON.parse(await readFile(path.join(options.runDirectory, 'expectation-preflight.json'), 'utf8'));
    assert.equal(calls, 0); assert.equal(report.status, 'failed'); assert.equal(report.not_run, 2);
    assert.equal(report.rows.at(-1).status, 'unavailable'); assert.ok(report.rows.at(-1).errors.length);
  });
}
test('preflight report write collision blocks models without overwriting existing bytes', async () => {
  const options = await fixture(); let calls = 0; let injected = false;
  const reportPath = path.join(options.runDirectory, 'expectation-preflight.json');
  const verify = async () => {
    if (!injected) {
      try { await writeFile(reportPath, 'preexisting preflight record', { flag: 'wx' }); injected = true; }
      catch (error) { if (error.code !== 'ENOENT') throw error; }
    }
  };
  await assert.rejects(run({ ...options, verify, model: async args => { calls++; return good(args); } }), /EEXIST/);
  assert.equal(calls, 0); assert.equal(await readFile(reportPath, 'utf8'), 'preexisting preflight record');
});
test('P02 integrity failure after preflight blocks the next call and retains passed preflight', async () => {
  const options = await fixture(); let calls = 0;
  const verify = async () => {
    let report; try { report = await readFile(path.join(options.runDirectory, 'expectation-preflight.json')); } catch { return; }
    if (report) throw new Error('post-preflight artifact changed');
  };
  const result = await run({ ...options, verify, model: async args => { calls++; return good(args); } });
  assert.equal(calls, 0); assert.equal(result.not_run, 2); assert.match(result.stop_reason, /post-preflight artifact changed/);
  assert.equal(JSON.parse(await readFile(path.join(options.runDirectory, 'expectation-preflight.json'), 'utf8')).status, 'passed');
});
test('normal synthetic replay excludes private expectations from model arguments and records synthetic provenance', async () => {
  const options = await fixture(1); let observed;
  await run({ ...options, model: async args => { observed = args; return good(args); } });
  assert.deepEqual(Object.keys(observed).sort(), ['artifactDirectory', 'inputBytes', 'instructions', 'signal', 'workingDirectory'].sort());
  assert.doesNotMatch(observed.instructions, /completion_results|must_met|must_not_met|checkpoint/);
  assert.match(path.basename(observed.workingDirectory), /^f01-v04-c03-replay-empty-/);
  const runtimeRecord = JSON.parse(await readFile(path.join(options.runDirectory, 'DEV-TEST-0', 'runtime.json'), 'utf8'));
  assert.match(runtimeRecord.state_origin, /synthetic.*first.request/i);
  assert.doesNotMatch(runtimeRecord.state_origin, /Frozen prior N03/);
  assert.match(runtimeRecord.authorization_source, /not.*live.*authorization/i);
});
test('interrupt before scheduling preserves preflight and zero observed outputs', async () => {
  const options = await fixture(); const controller = new AbortController(); controller.abort(); let calls = 0;
  const result = await run({ ...options, signal: controller.signal, model: async args => { calls++; return good(args); } });
  assert.equal(calls, 0); assert.equal(result.not_run, 2); assert.equal(result.observed, 0);
  assert.equal(result.stop_reason, 'operator_interrupted');
});
test('interrupt after one synthetic response prevents new calls and preserves the response', async () => {
  const options = await fixture(3); const controller = new AbortController(); let calls = 0;
  const result = await run({ ...options, concurrency: 1, signal: controller.signal, model: async args => { calls++; const response = await good(args); controller.abort(); return response; } });
  assert.equal(calls, 1); assert.equal(result.observed, 1); assert.equal(result.not_run, 2);
  assert.equal(result.stop_reason, 'operator_interrupted');
});
