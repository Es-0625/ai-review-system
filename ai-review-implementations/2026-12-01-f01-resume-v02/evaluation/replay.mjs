import { mkdir, readFile, writeFile, mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { validateInput, validateModelOutput, parseBytes } from '../candidate/src/contract.mjs';
import { RULES_FILE } from '../candidate/src/rules.mjs';
import { runAppServer } from '../candidate/transport/appserver.mjs';
import { compareCheckpoint, definitionErrors } from './expectations.mjs';

const writeJson = (file, object) => writeFile(file, JSON.stringify(object, null, 2) + '\n', { flag: 'wx' });
const runtime = () => ({ control: 'none', control_refs: [], authorization: { clarify: true, next_review: true, external_lookup: false, execute_changes: false, new_sessions: false }, budget: { mode: 'record_only', policy_id: null, status: 'not_applicable' }, input_status: 'complete' });
function within(root, relative) {
  if (typeof relative !== 'string' || path.isAbsolute(relative)) throw new Error('Expected a relative artifact path');
  const resolved = path.resolve(root, relative); const rel = path.relative(root, resolved);
  if (!rel || rel.startsWith('..') || path.isAbsolute(rel)) throw new Error('Artifact path leaves root');
  return resolved;
}

const nonempty = value => typeof value === 'string' && value.trim().length > 0;
const hash = value => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value);
const c03Cases = Array.from({ length: 12 }, (_, n) => `C03-D${String(n + 1).padStart(2, '0')}`);

/** Fixed C03 development schedule; identical input bytes are reused across three independent runs. */
export function validateC03Plan(plan) {
  const errors = [];
  if (plan?.kind !== 'f01_v05_c03_development_snapshot_plan') errors.push('Expected the v05 C03 development snapshot plan');
  if (!Array.isArray(plan?.case_ids) || plan.case_ids.length !== 12 || c03Cases.some(id => plan.case_ids.filter(value => value === id).length !== 1)) errors.push('Exactly C03-D01 through C03-D12 are required');
  if (plan?.repeats_per_case !== 3) errors.push('repeats_per_case must be 3');
  if (!Array.isArray(plan?.schedule)) { errors.push('schedule must be an array'); return errors; }
  if (plan.planned_outputs !== 36 || plan.schedule.length !== 36 || plan.planned_outputs !== plan.schedule.length) errors.push('Expected 36 planned outputs and schedule slots');
  const seen = new Set(); const bindings = new Map();
  for (const [index, slot] of plan.schedule.entries()) {
    const label = `schedule[${index}]`;
    if (!slot || typeof slot !== 'object' || Array.isArray(slot)) { errors.push(`${label}: slot object required`); continue; }
    if (!c03Cases.includes(slot.case_id) || ![1, 2, 3].includes(slot.repetition)) errors.push(`${label}: invalid case/repetition`);
    const key = `${slot.case_id}/${slot.repetition}`;
    if (seen.has(key)) errors.push(`${label}: duplicate case/repetition`); seen.add(key);
    if (slot.replay_id !== `DEV-${slot.case_id}-R${slot.repetition}-T001`) errors.push(`${label}: replay identity binding mismatch`);
    if (slot.request_id !== `REQ-DEV-${slot.case_id}` || slot.turn_id !== 'T001') errors.push(`${label}: request/turn binding mismatch`);
    if (slot.attempts !== 1) errors.push(`${label}: attempts must be 1`);
    if (!nonempty(slot.input_ref) || !nonempty(slot.private_ref) || !hash(slot.input_sha256)) errors.push(`${label}: input/private path and SHA required`);
    for (const field of ['input_ref', 'private_ref']) {
      try { within(process.cwd(), slot[field]); } catch (error) { errors.push(`${label}.${field}: ${error.message}`); }
    }
    const binding = JSON.stringify([slot.input_ref, slot.private_ref, slot.input_sha256, slot.request_id, slot.turn_id]);
    if (bindings.has(slot.case_id) && bindings.get(slot.case_id) !== binding) errors.push(`${label}: repetitions must use identical input/private binding`);
    bindings.set(slot.case_id, binding);
  }
  for (const id of c03Cases) for (let repetition = 1; repetition <= 3; repetition++) if (!seen.has(`${id}/${repetition}`)) errors.push(`Missing ${id} repetition ${repetition}`);
  return errors;
}

/** Read-only local contract inspection, never a live-runtime observation or execution authorization. */
export async function inspectC03Plan({ root, plan }) {
  const errors = validateC03Plan(plan); const rows = [];
  for (const slot of Array.isArray(plan?.schedule) ? plan.schedule : []) {
    const row = { replay_id: slot?.replay_id ?? null, status: 'unavailable', automatic_status: 'unavailable', errors: [] };
    try {
      const inputBytes = await readFile(within(root, slot.input_ref));
      row.input_sha256 = sha256(inputBytes);
      if (row.input_sha256 !== slot.input_sha256) row.errors.push('Frozen input SHA mismatch');
      const input = parseBytes(inputBytes);
      if (input.request_id !== slot.request_id || input.turn_id !== slot.turn_id) row.errors.push('Input identity does not match slot binding');
      if (input.event?.kind !== 'new_request' || input.previous !== null || input.base_revision !== 0 || !Array.isArray(input.sources) || input.sources.some(source => source.synthetic !== true)) row.errors.push('C03 inputs must be synthetic first-request snapshots');
      const privateData = parseBytes(await readFile(within(root, slot.private_ref)));
      row.errors.push(...definitionErrors(privateData?.checkpoint));
      if (privateData?.checkpoint?.checkpoint_id !== slot.case_id) row.errors.push('Checkpoint identity does not match case');
      const state = privateData?.state;
      if (!state || state.revision !== 0 || state.accepted_output !== null || state.effective_status !== null || state.workflow_state !== null || state.control !== 'none' || ['question_log', 'delivery_records', 'control_refs', 'control_sources', 'used_turn_ids'].some(key => !Array.isArray(state[key]) || state[key].length)) row.errors.push('C03 requires a fresh synthetic initial state with no adopted content or delivery');
      const observation = { runtime: runtime(), mandatory_limits: false, record_ref: 'synthetic:local-c03-preparation', observation_scope: 'Local contract validation, not a live runtime observation.' };
      const result = validateInput({ inputBytes, runtimeSnapshot: observation, state: privateData?.state });
      row.automatic_status = result.automatic.status;
      row.input_checks = result.automatic.checks;
      if (result.automatic.status !== 'passed') row.errors.push(...result.automatic.checks.filter(check => ['failed', 'unavailable'].includes(check.result)).map(check => `${check.id}: ${check.detail}`));
    } catch (error) { row.errors.push(error.message); }
    row.status = row.errors.length ? 'unavailable' : 'passed'; rows.push(row);
  }
  return { kind: 'f01_v05_c03_local_preparation', status: errors.length || rows.some(row => row.status !== 'passed') ? 'failed' : 'passed', scope: 'Local contract validation, not live runtime proof or model evaluation authorization.', planned_outputs: plan?.planned_outputs ?? null, model_started: 0, observed_outputs: 0, not_run: plan?.planned_outputs ?? null, errors, rows };
}

/** Evidence binding is a prerequisite, not proof that a human genuinely authorized execution. */
export function requireAuthorizedEvaluation(plan) {
  const authorization = plan?.execution_authorization;
  if (authorization?.status !== 'authorized') throw new Error('Model evaluation is not authorized for this plan');
  if (authorization.scope !== 'model_evaluation' || !nonempty(authorization.source) || !nonempty(authorization.evidence_ref) || !hash(authorization.schedule_sha256) || !hash(authorization.prompt_sha256)) throw new Error('Model evaluation authorization lacks explicit scope, source, evidence and schedule/prompt binding');
  if (authorization.schedule_sha256 !== sha256(JSON.stringify(plan.schedule))) throw new Error('Model evaluation authorization schedule binding mismatch');
  return authorization;
}

export function authorizationEvidenceErrors({ authorization, instructions, evidence }) {
  const errors = [];
  if (authorization.prompt_sha256 !== sha256(instructions)) errors.push('Model evaluation authorization prompt binding mismatch');
  if (evidence?.kind !== 'f01_model_evaluation_authorization' || evidence.status !== 'authorized' || ['scope', 'source', 'schedule_sha256', 'prompt_sha256'].some(key => evidence[key] !== authorization[key])) errors.push('Model evaluation authorization evidence mismatch');
  return errors;
}

export function requiredFrozenPaths(plan) {
  return [...new Set(['data/replay-plan.json', 'evaluation/replay.mjs', 'evaluation/expectations.mjs', 'candidate/basis/f01-contract-v03/prompts.md', `candidate/basis/${RULES_FILE}`, 'candidate/src/rules.mjs', 'candidate/src/contract.mjs', 'candidate/src/artifacts.mjs', 'candidate/transport/appserver.mjs', 'candidate/transport/codex.mjs', 'docs/semantic-review-rules.md', 'records/preflight-acceptance.json', 'records/environment-before-live.json', ...(plan.execution_authorization?.evidence_ref ? [plan.execution_authorization.evidence_ref] : []), ...plan.schedule.flatMap(slot => [slot.input_ref, slot.private_ref])])];
}

async function preflightCheckpoints({ root, runDirectory, plan, verify }) {
  const rows = [];
  for (const slot of plan.schedule) {
    const row = { replay_id: slot.replay_id, status: 'unavailable', errors: [] };
    try {
      await verify();
      const privateData = parseBytes(await readFile(within(root, slot.private_ref)));
      row.errors.push(...definitionErrors(privateData?.checkpoint));
    } catch (error) { row.errors.push(error.message); }
    row.status = row.errors.length ? 'unavailable' : 'passed'; rows.push(row);
  }
  const report = { kind: 'f01_checkpoint_definition_preflight', status: rows.some(row => row.status !== 'passed') ? 'failed' : 'passed', planned_outputs: plan.planned_outputs, model_started: 0, observed_outputs: 0, not_run: plan.planned_outputs, rows };
  // Failure to persist this exclusive record also blocks every worker.
  try { await writeJson(path.join(runDirectory, 'expectation-preflight.json'), report); }
  catch (error) { error.expectationPreflight = report; throw error; }
  if (report.status !== 'passed') {
    const error = new Error('Checkpoint definition preflight failed; no models started');
    error.expectationPreflight = report; throw error;
  }
  return report;
}

/** Development snapshots only. No state adoption, synthetic user reply, delivery or handoff. */
export async function replaySnapshots({ root, runDirectory, plan, instructions, model, verify, concurrency = 3, signal, onProgress = () => {} }) {
  if (typeof model !== 'function' || typeof verify !== 'function') throw new TypeError('Explicit model and integrity verifier are required');
  if (!Number.isInteger(concurrency) || concurrency < 1 || concurrency > 3) throw new Error('Replay concurrency must be 1–3');
  if (!Array.isArray(plan?.schedule) || plan.planned_outputs !== plan.schedule.length || !plan.schedule.length || new Set(plan.schedule.map(s => s.replay_id)).size !== plan.schedule.length || plan.schedule.some(s => !/^DEV-[A-Za-z0-9-]+$/.test(s.replay_id))) throw new Error('Invalid replay schedule');
  await mkdir(runDirectory); // Exclusive: an existing execution is never overwritten or implicitly resumed.
  const started = new Date().toISOString();
  await writeJson(path.join(runDirectory, 'start.json'), { kind: 'f01_development_snapshot_replay', started, planned: plan.planned_outputs, concurrency, instructions_sha256: sha256(instructions), actual_adoptions: 0, actual_deliveries: 0, actual_handoffs: 0, automatic_retries: 0, user_final_semantic: 'not_run' });
  await preflightCheckpoints({ root, runDirectory, plan, verify });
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
        const checkpointErrors = definitionErrors(privateData?.checkpoint);
        if (checkpointErrors.length) throw new Error(`Checkpoint changed or invalid after preflight: ${checkpointErrors.join('; ')}`);
        slotDir = path.join(runDirectory, slot.replay_id); await mkdir(slotDir);
        activeDirectory = slotDir;
        const workingDirectory = await mkdtemp(path.join(tmpdir(), 'f01-v05-c03-replay-empty-'));
        const runtimePath = path.join(slotDir, 'runtime.json');
        snapshot = { runtime: runtime(), mandatory_limits: false, record_ref: runtimePath, actual_user_delivery: false, actual_downstream_execution: false, working_directory: workingDirectory, state_origin: 'Independent synthetic first-request development snapshot; no prior state adoption or user approval is implied.', authorization_source: 'The runner received an injected model function. This record is not live evaluation authorization; live CLI authorization is checked independently.' };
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
  const plan = parseBytes(await readFile(path.join(root, 'data/replay-plan.json')));
  const args = process.argv.slice(2);
  if (args.length && (args.length !== 1 || args[0] !== '--validate-only')) throw new Error('Only --validate-only is supported as a CLI option');
  if (args[0] === '--validate-only') {
    const report = await inspectC03Plan({ root, plan });
    process.stdout.write(JSON.stringify(report, null, 2) + '\n');
    if (report.status !== 'passed') process.exitCode = 1;
    return;
  }
  // This must run before freeze/environment/service access. Current local-only plans fail here.
  const authorization = requireAuthorizedEvaluation(plan);
  const preparation = await inspectC03Plan({ root, plan });
  if (preparation.status !== 'passed') throw new Error('C03 local preparation failed; model evaluation blocked');
  const freezePath = path.join(root, 'records/execution-freeze.json');
  const freezeHash = sha256(await readFile(freezePath));
  const verify = () => verifyFreeze(root, freezePath, freezeHash);
  const freeze = await verify();
  const promptPath = path.join(root, 'candidate/basis/f01-contract-v03/prompts.md');
  const instructions = (await readFile(promptPath, 'utf8')).match(/```text\r?\n([\s\S]*?)\r?\n```/)?.[1];
  if (!instructions) throw new Error('Fixed prompt absent');
  const evidence = parseBytes(await readFile(within(root, authorization.evidence_ref)));
  const authorizationErrors = authorizationEvidenceErrors({ authorization, instructions, evidence });
  if (authorizationErrors.length) throw new Error(authorizationErrors.join('; '));
  const prerequisites = parseBytes(await readFile(path.join(root, 'records/preflight-acceptance.json')));
  if (prerequisites.status !== 'passed' || prerequisites.prompt_sha256 !== sha256(instructions) || prerequisites.actual_model_calls !== 0) throw new Error('Current preflight missing or not bound to prompt');
  const environment = parseBytes(await readFile(path.join(root, 'records/environment-before-live.json')));
  if (environment.versions.node !== process.version) throw new Error('Node runtime differs from preflight environment');
  for (const f of environment.files) if (sha256(await readFile(f.path)) !== f.sha256) throw new Error(`Runtime environment changed: ${f.path}`);
  for (const required of requiredFrozenPaths(plan)) if (!freeze.files.some(f => f.path === required)) throw new Error(`Freeze omitted ${required}`);
  const abort = new AbortController();
  const interrupt = () => abort.abort(new Error('Operator interrupted development replay'));
  process.on('SIGINT', interrupt); process.on('SIGTERM', interrupt);
  const commands = readline.createInterface({ input: process.stdin, terminal: false });
  commands.on('line', line => { if (line.trim() === 'stop') interrupt(); });
  try { await replaySnapshots({ root, runDirectory: path.join(root, 'execution'), plan, instructions, model: runAppServer, verify, concurrency: 3, signal: abort.signal, onProgress: event => process.stdout.write(JSON.stringify(event) + '\n') }); }
  finally { commands.close(); process.off('SIGINT', interrupt); process.off('SIGTERM', interrupt); }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main().catch(error => { process.stderr.write(JSON.stringify({ event: 'fatal', error: error.message, unpersisted_summary: error.executionSummary ?? null, expectation_preflight: error.expectationPreflight ?? null }) + '\n'); process.exitCode = 1; });
