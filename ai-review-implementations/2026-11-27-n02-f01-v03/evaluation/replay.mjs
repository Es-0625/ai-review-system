import { mkdir, readFile, writeFile, mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { validateInput, validateModelOutput, parseBytes } from '../candidate/src/contract.mjs';
import { runAppServer } from '../candidate/transport/appserver.mjs';
import { compareCheckpoint } from './expectations.mjs';

const writeJson = (file, object) => writeFile(file, JSON.stringify(object, null, 2) + '\n', { flag: 'wx' });
const runtime = () => ({ control: 'none', control_refs: [], authorization: { clarify: true, next_review: true, external_lookup: false, execute_changes: false, new_sessions: false }, budget: { mode: 'record_only', policy_id: null, status: 'not_applicable' }, input_status: 'complete' });
function within(root, relative) {
  if (typeof relative !== 'string' || path.isAbsolute(relative)) throw new Error('Expected a relative artifact path');
  const resolved = path.resolve(root, relative); const rel = path.relative(root, resolved);
  if (!rel || rel.startsWith('..') || path.isAbsolute(rel)) throw new Error('Artifact path leaves root');
  return resolved;
}

/** Development snapshots only. No state adoption, synthetic user reply, delivery or handoff. */
export async function replaySnapshots({ root, runDirectory, plan, instructions, model, verify, concurrency = 3, signal, onProgress = () => {} }) {
  if (typeof model !== 'function' || typeof verify !== 'function') throw new TypeError('Explicit model and integrity verifier are required');
  if (!Number.isInteger(concurrency) || concurrency < 1 || concurrency > 3) throw new Error('Replay concurrency must be 1–3');
  if (!Array.isArray(plan?.schedule) || plan.planned_outputs !== plan.schedule.length || !plan.schedule.length || new Set(plan.schedule.map(s => s.replay_id)).size !== plan.schedule.length || plan.schedule.some(s => !/^DEV-[A-Za-z0-9-]+$/.test(s.replay_id))) throw new Error('Invalid replay schedule');
  await verify();
  await mkdir(runDirectory); // Exclusive: an existing execution is never overwritten or implicitly resumed.
  const started = new Date().toISOString();
  await writeJson(path.join(runDirectory, 'start.json'), { kind: 'f01_development_snapshot_replay', started, planned: plan.planned_outputs, concurrency, instructions_sha256: sha256(instructions), actual_adoptions: 0, actual_deliveries: 0, actual_handoffs: 0, automatic_retries: 0, user_final_semantic: 'not_run' });
  const results = plan.schedule.map(s => ({ replay_id: s.replay_id, input_sha256: s.input_sha256, started: false, observed: false, transport_status: 'not_run', automatic_status: 'not_run', expectation_status: 'not_run', output_sha256: null, user_final_semantic: 'not_run', result_ref: null }));
  let cursor = 0, stopReason = null;
  async function worker() {
    let activeRow = null, activeDirectory = null, activeInput = null, activeOutput = null;
    try {
    while (cursor < results.length && !stopReason && !signal?.aborted) {
      const index = cursor++; const slot = plan.schedule[index]; const row = results[index];
      activeRow = row; activeDirectory = null; activeInput = null; activeOutput = null;
      let slotDir, inputBytes, privateData, snapshot, transport = null, outputBytes = null, usage = null, modelInvoked = false;
      try {
        await verify();
        if (stopReason || signal?.aborted) break;
        inputBytes = await readFile(within(root, slot.input_ref));
        activeInput = inputBytes;
        if (sha256(inputBytes) !== slot.input_sha256) throw new Error('Frozen input SHA mismatch');
        privateData = parseBytes(await readFile(within(root, slot.private_ref)));
        slotDir = path.join(runDirectory, slot.replay_id); await mkdir(slotDir);
        activeDirectory = slotDir;
        const workingDirectory = await mkdtemp(path.join(tmpdir(), 'f01-v03-replay-empty-'));
        const runtimePath = path.join(slotDir, 'runtime.json');
        snapshot = { runtime: runtime(), mandatory_limits: false, record_ref: runtimePath, actual_user_delivery: false, actual_downstream_execution: false, working_directory: workingDirectory, state_origin: 'Frozen prior N03 state used only as a development fixture; not newly adopted or user-approved.', authorization_source: 'Current user requested continued core fixes with review items listed when needed; 12-case new-candidate development plan fixed before execution.' };
        await writeJson(runtimePath, snapshot);
        await writeFile(path.join(slotDir, 'input.raw.json'), inputBytes, { flag: 'wx' });
        const inputReport = validateInput({ inputBytes, runtimeSnapshot: snapshot, state: privateData.state });
        await writeJson(path.join(slotDir, 'input-validation.json'), { automatic: inputReport.automatic, input_sha256: inputReport.input_sha256 });
        if (inputReport.automatic.status !== 'passed') throw new Error('Frozen input/state/runtime validation failed before model call');
        await verify();
        if (stopReason || signal?.aborted) break;
        row.started = true; modelInvoked = true;
        onProgress({ event: 'model_started', replay_id: slot.replay_id });
        const response = await model({ inputBytes, artifactDirectory: path.join(slotDir, 'transport'), workingDirectory, instructions, signal });
        transport = response.transport; usage = response.usage ?? null;
        if (!Buffer.isBuffer(response.outputBytes) || transport?.status !== 'completed') throw new Error('Transport did not return completed exact output bytes');
        outputBytes = response.outputBytes;
      } catch (error) {
        row.error = error.message; transport = error.record ?? transport;
        stopReason ??= `${modelInvoked ? 'transport' : 'integrity_or_input'}: ${error.message}`;
        if (transport?.output_present && slotDir) {
          try { outputBytes = await readFile(path.join(slotDir, 'transport/output.raw.json')); } catch (readError) { row.output_read_error = readError.message; }
        }
      }
      if (slotDir) {
        activeOutput = outputBytes;
        row.transport_status = modelInvoked ? transport?.status === 'completed' && !row.error ? 'completed' : 'failed' : 'not_run';
        let report = null, output = null, expectation = null;
        if (outputBytes !== null) {
          row.observed = true; row.output_sha256 = sha256(outputBytes);
          await writeFile(path.join(slotDir, 'output.raw.json'), outputBytes, { flag: 'wx' });
          report = validateModelOutput({ inputBytes, outputBytes, runtimeSnapshot: snapshot, state: privateData.state });
          try { output = parseBytes(outputBytes); } catch { /* Keep exact malformed output; the real validator records failure. */ }
          expectation = compareCheckpoint({ checkpoint: privateData.checkpoint, output });
          row.automatic_status = report.automatic.status; row.expectation_status = expectation.status;
        }
        const resultPath = path.join(slotDir, 'result.json');
        await writeJson(resultPath, { ...row, result_ref: resultPath, automatic_report: report, expectation_report: expectation, transport, usage, actual_adoptions: 0, actual_deliveries: 0, actual_handoffs: 0 });
        row.result_ref = resultPath;
        onProgress({ event: 'replay_recorded', ...row });
      }
    }
    } catch (error) {
      // A validation, persistence or progress-sink error must stop scheduling too.
      // Existing output files are never overwritten; already-started workers are drained below.
      stopReason ??= `recording_or_validation: ${error.message}`;
      if (activeRow) {
        activeRow.recording_error = error.message;
        if (activeDirectory) {
          const failurePath = path.join(activeDirectory, 'runner-failure.json');
          try {
            await writeJson(failurePath, { kind: 'snapshot_recording_or_validation_failure', ...activeRow, stop_reason: stopReason, input_bytes_base64: activeInput?.toString('base64') ?? null, output_bytes_base64: activeOutput?.toString('base64') ?? null, actual_adoptions: 0, actual_deliveries: 0, actual_handoffs: 0 });
            activeRow.failure_ref = failurePath;
          } catch (fallbackError) { activeRow.failure_record_error = fallbackError.message; }
        }
      }
    }
  }
  const settled = await Promise.allSettled(Array.from({ length: concurrency }, worker));
  for (const outcome of settled) if (outcome.status === 'rejected') stopReason ??= `worker_cleanup: ${outcome.reason?.message ?? String(outcome.reason)}`;
  if (signal?.aborted) stopReason ??= 'operator_interrupted';
  const counts = key => Object.fromEntries(['passed', 'failed', 'unavailable', 'not_run'].map(value => [value, results.filter(r => r[key] === value).length]));
  const summary = { kind: 'f01_development_snapshot_replay_summary', started, ended: new Date().toISOString(), planned: plan.planned_outputs, started_count: results.filter(r => r.started).length, observed: results.filter(r => r.observed).length, not_run: results.filter(r => !r.started).length, transport_failed: results.filter(r => r.transport_status === 'failed').length, recording_failed: results.filter(r => r.recording_error).length, automatic: counts('automatic_status'), expectation: counts('expectation_status'), stop_reason: stopReason, automatic_retries: 0, technical_retries: 0, actual_adoptions: 0, actual_deliveries: 0, actual_handoffs: 0, user_final_semantic: 'not_run', results };
  summary.status = stopReason || summary.automatic.failed || summary.expectation.failed ? 'failed' : 'incomplete';
  try { await writeJson(path.join(runDirectory, 'summary.json'), summary); }
  catch (error) { error.executionSummary = summary; throw error; }
  onProgress({ event: 'replay_complete', observed: summary.observed, not_run: summary.not_run, status: summary.status });
  return summary;
}

export async function verifyFreeze(root, freezePath, expectedHash) {
  const raw = await readFile(freezePath);
  if (sha256(raw) !== expectedHash) throw new Error('Freeze manifest changed');
  const manifest = parseBytes(raw);
  for (const entry of manifest.files) if (sha256(await readFile(within(root, entry.path))) !== entry.sha256) throw new Error(`Frozen artifact changed: ${entry.path}`);
  return manifest;
}

async function main() {
  const root = fileURLToPath(new URL('..', import.meta.url));
  const freezePath = path.join(root, 'records/execution-freeze.json');
  const freezeHash = sha256(await readFile(freezePath));
  const verify = () => verifyFreeze(root, freezePath, freezeHash);
  const freeze = await verify();
  const plan = parseBytes(await readFile(path.join(root, 'data/replay-plan.json')));
  if (plan.kind !== 'f01_v03_development_snapshot_replay_plan' || plan.planned_outputs !== 12 || plan.schedule.some(s => s.attempts !== 1)) throw new Error('Expected the fixed 12-snapshot plan');
  const promptPath = path.join(root, 'candidate/basis/f01-contract-v03/prompts.md');
  const instructions = (await readFile(promptPath, 'utf8')).match(/```text\r?\n([\s\S]*?)\r?\n```/)?.[1];
  if (!instructions) throw new Error('Fixed prompt absent');
  const prerequisites = parseBytes(await readFile(path.join(root, 'records/preflight-acceptance.json')));
  if (prerequisites.status !== 'passed' || prerequisites.prompt_sha256 !== sha256(instructions) || prerequisites.actual_model_calls !== 0) throw new Error('Current preflight missing or not bound to prompt');
  const environment = parseBytes(await readFile(path.join(root, 'records/environment-before-live.json')));
  if (environment.versions.node !== process.version) throw new Error('Node runtime differs from preflight environment');
  for (const f of environment.files) if (sha256(await readFile(f.path)) !== f.sha256) throw new Error(`Runtime environment changed: ${f.path}`);
  for (const required of ['data/replay-plan.json', 'evaluation/replay.mjs', 'evaluation/expectations.mjs', 'candidate/basis/f01-contract-v03/prompts.md', 'candidate/basis/f01-rules-v04.json', 'candidate/src/rules.mjs', 'candidate/src/contract.mjs', 'candidate/src/artifacts.mjs', 'candidate/transport/appserver.mjs', 'candidate/transport/codex.mjs', 'records/preflight-acceptance.json', 'records/environment-before-live.json', ...plan.schedule.flatMap(s => [s.input_ref, s.private_ref])]) if (!freeze.files.some(f => f.path === required)) throw new Error(`Freeze omitted ${required}`);
  const abort = new AbortController();
  const interrupt = () => abort.abort(new Error('Operator interrupted development replay'));
  process.on('SIGINT', interrupt); process.on('SIGTERM', interrupt);
  const commands = readline.createInterface({ input: process.stdin, terminal: false });
  commands.on('line', line => { if (line.trim() === 'stop') interrupt(); });
  try { await replaySnapshots({ root, runDirectory: path.join(root, 'execution'), plan, instructions, model: runAppServer, verify, concurrency: 3, signal: abort.signal, onProgress: event => process.stdout.write(JSON.stringify(event) + '\n') }); }
  finally { commands.close(); process.off('SIGINT', interrupt); process.off('SIGTERM', interrupt); }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main().catch(error => { process.stderr.write(JSON.stringify({ event: 'fatal', error: error.message, unpersisted_summary: error.executionSummary ?? null }) + '\n'); process.exitCode = 1; });
