import {readFileSync, readdirSync} from 'node:fs';
import {join, resolve, basename} from 'node:path';
import {createN05Transport} from '../general-m07-candidate-proposal-v02/candidate/transport/n05.mjs';
import {runIsolatedAppServer} from '../wholeflow-dispatch-proposal-v01/runtime.mjs';
import {inspectEnvironmentEvidence} from '../wholeflow-environment-proposal-v07/evidence.mjs';
import {prepareMeaningRequest, validateMeaningResponse} from '../d07-meaning-policy-v05/index.mjs';
import {checkScopedExpectations, inspectScopeCounts} from '../d07-meaning-policy-v05/checker.mjs';
import {HOME, WORKSPACE, VERSION, LIMITS, now, sha256, jsonBytes, readJSON, readRef, descriptor, writeNew, claim, runPath, exactKeys, need, errorInfo, strictParse, inspectRefs} from './core.mjs';
import {loadFrozen, createGuards, inspectPlanExpectations} from './prepare.mjs';
import {accounting, inspectReceipt} from './receipts.mjs';
import {createSimulationRunner} from './simulation.mjs';

function artifactTree(dir) {
  const result = [];
  for (const entry of readdirSync(dir, {withFileTypes: true})) {
    need(!entry.isSymbolicLink(), 'Artifact tree contains an alias');
    const file = join(dir, entry.name);
    if (entry.isDirectory()) result.push(...artifactTree(file)); else if (entry.isFile()) result.push(descriptor(file));
  }
  return result;
}
const fullInstructions = (system, schema) => system + '\n\nOUTPUT_SCHEMA\n' + JSON.stringify(schema, null, 2) + '\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';

export async function preflightRun(args = {}) {
  exactKeys(args, ['runDirectory', 'signal']);
  const directory = runPath(args.runDirectory), probeDirectory = claim(directory, 'preflight');
  let bound, guards, response = null, runtimeInvoked = false, result;
  try {
    bound = loadFrozen(directory); guards = createGuards(bound, args.signal); await guards.assertFull();
    const binding = {freeze: bound.freezeRef, plan_sha256: bound.freeze.plan.sha256, permission_sha256: bound.freeze.permission.sha256,
      runtime_selection: bound.freeze.runtime_selection, system_sha256: bound.plan.system.sha256, output_schema_sha256: bound.plan.output_schema.sha256};
    writeNew(join(probeDirectory, 'binding.json'), binding);
    if (bound.freeze.execution_mode === 'simulation') {
      result = {schema_version: VERSION, status: 'simulation_only', execution_mode: 'simulation', binding,
        observed_environment: false, actual_model_calls: 0, simulated_model_calls: 0, ...LIMITS};
    } else {
      need(bound.freeze.local_proof, 'Live probe requires a frozen completed driver local proof');
      runtimeInvoked = true;
      response = await runIsolatedAppServer({probeOnly: true, inputBytes: Buffer.from('{}'),
        artifactDirectory: join(probeDirectory, 'app-server'), workingDirectory: HOME,
        instructions: fullInstructions(readRef(bound.plan.system).toString('utf8'), strictParse(readRef(bound.plan.output_schema))),
        runtimeSelection: strictParse(readRef(bound.freeze.runtime_selection)), signal: guards.signal,
        beforeDispatch: guards.full, finalCheck: guards.current});
      const transportRef = descriptor(response.transport.record_ref), runtimeRef = descriptor(response.runtimeObservation.record_ref);
      const inspection = inspectEnvironmentEvidence({transportRef, runtimeRef,
        runtimeSelection: strictParse(readRef(bound.freeze.runtime_selection)), roots: [probeDirectory]});
      await guards.assertFull();
      result = {schema_version: VERSION, status: 'passed', execution_mode: 'live', checked_at: now(), binding,
        observed_environment: true, actual_model_calls: inspection.actual_model_calls, simulated_model_calls: 0,
        transport: transportRef, runtime: runtimeRef, effective: inspection.transport.environment.effective,
        owned_process_closed: true, cleanup_passed: true, ...LIMITS};
    }
    await guards.assertFull();
  } catch (error) {
    response ??= error.response ?? null;
    const calls = response?.transport?.turn_start_dispatch_count ?? error.record?.turn_start_dispatch_count ?? (runtimeInvoked ? null : 0);
    result = {schema_version: VERSION, status: 'failed', execution_mode: bound?.freeze.execution_mode ?? null,
      binding: bound ? {freeze: bound.freezeRef} : null, actual_model_calls: calls,
      failure: guards?.stopped ?? errorInfo(error), response_usage: response?.usage ?? null,
      low_level_transport: response?.transport ?? error.record ?? null, runtime_observation: response?.runtimeObservation ?? error.runtimeObservation ?? null, ...LIMITS};
  } finally { guards?.close(); }
  const artifacts = artifactTree(probeDirectory);
  const resultRef = writeNew(join(probeDirectory, 'result.json'), {...result, artifacts});
  writeNew(join(probeDirectory, 'seal.json'), {result: resultRef, files: artifacts});
  return {...result, result: resultRef};
}

function boundPreflight(bound) {
  const file = join(bound.directory, 'preflight', 'seal.json'), seal = readJSON(file);
  const result = strictParse(readRef(seal.result, bound.directory)); inspectRefs(seal.files);
  need(result.binding?.freeze.sha256 === bound.freezeRef.sha256 && result.binding.freeze.record_ref === bound.freezeRef.record_ref && result.execution_mode === bound.freeze.execution_mode, 'Fresh preflight is not bound to this freeze');
  need(result.actual_model_calls === 0, 'Environment probe must confirm zero model calls');
  if (bound.freeze.execution_mode === 'live') {
    need(result.status === 'passed' && result.observed_environment === true && result.owned_process_closed === true && result.cleanup_passed === true, 'Live preflight did not pass');
    inspectEnvironmentEvidence({transportRef: result.transport, runtimeRef: result.runtime,
      runtimeSelection: strictParse(readRef(bound.freeze.runtime_selection)), roots: [join(bound.directory, 'preflight')]});
  } else need(result.status === 'simulation_only', 'Simulation cannot consume live preflight evidence');
  return {result, files: [descriptor(file), seal.result, ...seal.files]};
}

function fingerprints(response) {
  if (!response) return null;
  const m = response.m07_assessment;
  const parts = {requirement: {status: m.requirement.status, target: m.requirement.target, basis: m.requirement.basis},
    observed: {target: m.observed_target}, future: {necessity_for_first_action: m.future_comparison.necessity_for_first_action,
      intent: m.future_comparison.intent, proposal: m.future_comparison.proposal}, verdicts: response.verdicts.map(v => ({check_id: v.check_id, status: v.status}))};
  return Object.fromEntries(Object.entries(parts).map(([key, value]) => [key, {values: value, sha256: sha256(jsonBytes(value))}]));
}
function emptyRow(slot) {
  return {slot_id: slot.slot_id, original_slot_id: slot.original_slot_id, repeat: slot.repeat, sequence: slot.sequence, arm: slot.arm,
    first_action_id: slot.first_action_id, original_input: slot.original_input, original_output: slot.original_output,
    attempted: false, status: 'not_run', actual_model_calls: 0, simulated_model_calls: 0, raw_output: null, transport_record: null,
    response: null, structural_validation: null, scoped_comparison: null, receipt_validation: null, usage: null,
    fingerprints: null, failure: null, thread_id: null, turn_id: null, evidence: [], ...LIMITS};
}

// Failure recording does not depend on a still-parseable run plan. The original
// fixed schedule has its independent pinned source receipt and remains read-only.
function fixedOriginalSchedule() {
  const file = join(WORKSPACE, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01/meaning-repeat-subjects.json');
  const ref = readJSON(join(HOME, 'source-pins.json')).files.find(r => r.record_ref === file);
  const source = strictParse(readRef(ref));
  const expectationFile = join(WORKSPACE, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01/scoped-expectations.json');
  const expectationRef = readJSON(join(HOME, 'source-pins.json')).files.find(r => r.record_ref === expectationFile);
  const expectationCounts = inspectScopeCounts(strictParse(readRef(expectationRef)), source);
  const external = r => ({record_ref: resolve(WORKSPACE, r.path), sha256: r.sha256, bytes: r.bytes});
  need(source.slots.length === 18, 'Fixed original schedule is unavailable');
  return {receipt: ref, expectationRef, expectationCounts, slots: source.slots.map((s, i) => ({...s, sequence: i + 1, arm: s.original_slot_id.endsWith('-baseline') ? 'baseline' : 'candidate',
    original_input: external(s.original_input), original_output: external(s.original_output)}))};
}

async function runSlot(bound, slot, slotDirectory, guards, simulation, knownThreads) {
  const row = emptyRow(slot); row.started_at = now(); let response = null, callError = null;
  try {
    await guards.assertFull();
    const inputBytes = readRef(slot.original_input), outputBytes = readRef(slot.original_output);
    const request = prepareMeaningRequest({arm: slot.arm, inputBytes, outputBytes});
    need(request.input_sha256 === slot.request.sha256 && request.inputBytes.equals(readRef(slot.request)), 'Prepared request differs from the frozen original pair');
    need(sha256(Buffer.from(request.system)) === bound.plan.system.sha256 && sha256(jsonBytes(request.outputSchema)) === bound.plan.output_schema.sha256, 'Prompt/schema source binding changed');
    row.evidence.push(writeNew(join(slotDirectory, 'attempt.json'), {slot_id: slot.slot_id, execution_mode: bound.freeze.execution_mode,
      original_slot_id: slot.original_slot_id, repeat: slot.repeat, original_input: slot.original_input, original_output: slot.original_output,
      request: slot.request, started_at: row.started_at, automatic_retry: 0, ...LIMITS}));
    const runner = bound.freeze.execution_mode === 'live'
      ? options => runIsolatedAppServer({...options, beforeDispatch: guards.full, finalCheck: guards.current})
      : async options => { await guards.assertFull(); return createSimulationRunner({bound, slot, slotDirectory, options: simulation})(options); };
    const transport = createN05Transport({executionMode: bound.freeze.execution_mode, artifactDirectory: join(slotDirectory, 'transport'),
      workingDirectory: HOME, liveAuthorized: bound.freeze.execution_mode === 'live', runner,
      runtimeSelection: strictParse(readRef(bound.freeze.runtime_selection))});
    let eventCount = 0;
    row.attempted = true;
    try {
      response = await transport.invoke({...request, signal: guards.signal,
        onEvent: async event => { row.evidence.push(writeNew(join(slotDirectory, `event-${String(++eventCount).padStart(3, '0')}.json`), event)); await guards.assertFull(); }});
    } catch (error) { callError = error; response = error.response ?? null; }
    Object.assign(row, accounting(response, bound.freeze.execution_mode, true));
    row.usage = response?.usage ?? null; row.transport_record = response?.transport_record ?? null;
    if (response?.outputBytes instanceof Uint8Array) row.raw_output = writeNew(join(slotDirectory, 'raw-output.bin'), response.outputBytes, true);
    row.evidence.push(writeNew(join(slotDirectory, 'usage.json'), {usage: row.usage, actual_model_calls: row.actual_model_calls,
      simulated_model_calls: row.simulated_model_calls, measurement: 'observed_turn_start_dispatch_not_planned_calls', execution_mode: bound.freeze.execution_mode}));
    row.evidence.push(writeNew(join(slotDirectory, 'transport-response.json'), {status: response?.status ?? null,
      received_input_sha256: response?.received_input_sha256 ?? null, transport_record: row.transport_record,
      actual_model_calls: row.actual_model_calls, simulated_model_calls: row.simulated_model_calls, raw_output: row.raw_output,
      usage: row.usage, error: callError ? errorInfo(callError) : null}));
    if (callError) { row.status = 'unavailable'; throw callError; }
    await guards.assertFull();
    row.receipt_validation = inspectReceipt({response, request, mode: bound.freeze.execution_mode, slotDirectory,
      runtimeSelection: strictParse(readRef(bound.freeze.runtime_selection))});
    row.thread_id = row.receipt_validation.thread_id; row.turn_id = row.receipt_validation.turn_id;
    need(!knownThreads.has(row.thread_id), 'A fresh independent thread is required for every repeated observation', 'RECEIPT_INVALID');
    knownThreads.add(row.thread_id);
    row.response = strictParse(response.outputBytes); // Exact bytes only; no markdown stripping or JSON repair.
    row.structural_validation = validateMeaningResponse({arm: slot.arm, inputBytes, outputBytes, response: row.response});
    row.scoped_comparison = checkScopedExpectations({slot_id: slot.original_slot_id, arm: slot.arm, inputBytes, outputBytes, response: row.response});
    need(row.structural_validation.status === 'passed', 'Meaning response structure or source/output references are invalid', 'STRUCTURAL_INVALID');
    need(row.scoped_comparison.binding.status === 'matched', 'Scoped checker cannot bind the exact original pair', 'BINDING_INVALID');
    row.fingerprints = fingerprints(row.response);
    await guards.assertFull(); row.status = 'valid';
  } catch (error) {
    if (!row.attempted) row.status = 'not_run';
    else if (row.status !== 'unavailable') row.status = guards.stopped ? 'unavailable' : 'invalid';
    row.failure = guards.stopped ?? errorInfo(error);
  }
  row.ended_at = now();
  // Even failure receipts/partial raw protocol evidence are hashed independently of adoption.
  const persisted = artifactTree(slotDirectory);
  row.evidence = persisted;
  return row;
}

function summaryOf({mode, slots, stopReason, finalAdoption, preflight, freeze, scheduleMetadata, initializationFailures}) {
  const knownSchedule = scheduleMetadata.status === 'known';
  const counts = {planned: knownSchedule ? 18 : null, attempted: slots.filter(s => s.attempted).length, valid: slots.filter(s => s.status === 'valid').length,
    invalid: slots.filter(s => s.status === 'invalid').length, unavailable: slots.filter(s => s.status === 'unavailable').length,
    not_run: knownSchedule ? slots.filter(s => s.status === 'not_run').length : null};
  if (knownSchedule) need(counts.valid + counts.invalid + counts.unavailable + counts.not_run === 18, 'All 18 scheduled slots need a final disposition');
  else need(slots.length === 0 && finalAdoption === false && mode === null && freeze === null, 'Unknown schedule failure cannot invent slots, mode, or a trusted freeze');
  const total = key => slots.every(s => Number.isSafeInteger(s[key]) && s[key] >= 0) ? slots.reduce((n, s) => n + s[key], 0) : null;
  const known = key => slots.reduce((n, s) => n + (Number.isSafeInteger(s[key]) ? s[key] : 0), 0);
  const fieldChecks = slots.flatMap(s => (s.scoped_comparison?.field_checks ?? []).map(c => ({slot_id: s.slot_id, original_slot_id: s.original_slot_id,
    repeat: s.repeat, arm: s.arm, first_action_id: s.first_action_id, input_sha256: s.original_input.sha256, output_sha256: s.original_output.sha256, ...c})));
  const permissionEvidence = slots.filter(s => s.scoped_comparison?.permission_analysis).map(s => ({slot_id: s.slot_id,
    original_slot_id: s.original_slot_id, repeat: s.repeat, arm: s.arm, ...s.scoped_comparison.permission_analysis}));
  const expectedFieldComparisons = scheduleMetadata.expectation_counts?.expected_field_comparisons ?? null;
  const fieldComparisonCounts = {expected: expectedFieldComparisons, observed: fieldChecks.length,
    matched: fieldChecks.filter(f => f.status === 'matched').length, mismatched: fieldChecks.filter(f => f.status === 'mismatch').length,
    not_evaluated: fieldChecks.filter(f => !['matched', 'mismatch'].includes(f.status)).length};
  const repeatStability = [...new Set(slots.map(s => s.original_slot_id))].map(id => {
    const group = slots.filter(s => s.original_slot_id === id), valid = group.filter(s => s.status === 'valid');
    const stable = key => valid.length === 3 ? new Set(valid.map(s => s.fingerprints[key].sha256)).size === 1 : null;
    return {original_slot_id: id, slot_ids: group.map(s => s.slot_id), input_sha256: group[0].original_input.sha256,
      output_sha256: group[0].original_output.sha256, valid_repeats: valid.length, requirement_stable: stable('requirement'), observed_stable: stable('observed'),
      future_stable: stable('future'), verdicts_stable: stable('verdicts'), comparison_basis: 'three_valid_observations_of_this_identical_original_only'};
  });
  const usageKeys = ['input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens', 'total_tokens', 'cost'];
  const attempted = slots.filter(s => s.attempted);
  const usage = Object.fromEntries(usageKeys.map(key => [key, attempted.length && attempted.every(s => typeof s.usage?.[key] === 'number' && Number.isFinite(s.usage[key])) ? attempted.reduce((n, s) => n + s.usage[key], 0) : null]));
  const blockers = ['U01_root_reason_review_pending', 'new_judgments_AI_provisional', 'full156_not_authorized_by_this_driver'];
  if (mode === 'simulation') blockers.push('simulation_not_actual_evidence');
  if (mode === null) blockers.push('execution_mode_unknown');
  if (!knownSchedule) blockers.push('trusted_schedule_unavailable');
  if (!finalAdoption) blockers.push('final_binding_or_control_not_adopted');
  if (counts.valid !== 18) blockers.push('incomplete_valid18');
  if (fieldChecks.some(f => f.status === 'mismatch')) blockers.push('scoped_field_mismatch');
  if (expectedFieldComparisons === null || fieldChecks.length !== expectedFieldComparisons) blockers.push('incomplete_scoped_field_comparisons');
  if (repeatStability.some(r => [r.requirement_stable, r.observed_stable, r.future_stable, r.verdicts_stable].some(v => v !== true))) blockers.push('repeat_stability_incomplete_or_changed');
  return {schema_version: VERSION, execution_mode: mode, status: counts.valid === 18 && finalAdoption ? 'completed_observations_pending_root_review' : 'stopped',
    freeze, schedule_metadata: scheduleMetadata, initialization_failures: initializationFailures,
    counts, actual_model_calls: total('actual_model_calls'), known_actual_model_calls: known('actual_model_calls'),
    simulated_model_calls: total('simulated_model_calls'), known_simulated_model_calls: known('simulated_model_calls'),
    unknown_actual_call_slots: slots.filter(s => s.actual_model_calls === null).map(s => s.slot_id),
    unknown_simulated_call_slots: slots.filter(s => s.simulated_model_calls === null).map(s => s.slot_id),
    environment_probe_model_calls: preflight?.actual_model_calls ?? (preflight ? null : 0),
    unique_threads: new Set(slots.map(s => s.thread_id).filter(Boolean)).size, usage, time_and_cost_policy: 'record_only',
    automatic_retry: 0, automatic_resume: false, final_adoption: finalAdoption, stop_reason: stopReason,
    structural_valid18: counts.valid === 18, field_comparison_counts: fieldComparisonCounts,
    exact_approved_field_match: counts.valid === 18 && expectedFieldComparisons !== null && fieldChecks.length === expectedFieldComparisons && fieldChecks.every(f => f.status === 'matched'),
    U01_root_reason_review: 'pending', next_stage_ready: false, next_stage_blockers: blockers,
    field_checks: fieldChecks, permission_evidence: permissionEvidence, repeat_stability: repeatStability,
    natural_language_truth_verified_automatically: false, slots, ...LIMITS};
}

export async function executeRun(args = {}) {
  exactKeys(args, ['runDirectory', 'signal', 'simulation']);
  const directory = runPath(args.runDirectory), executionDirectory = claim(directory, 'execution');
  let bound = null, guards = null, preflight = null, stopReason = null, finalAdoption = false;
  const slots = [], checkpoints = [], threads = new Set(), initializationFailures = [];
  let initialPlan = null, scheduledSlots = [], mode = null, freezeRef = null;
  let scheduleMetadata = {status: 'unknown', source: null, receipt: null, planned_slots: null,
    subjects_receipt: null, expectations_receipt: null, expectation_counts: null};
  // Each initialization source has an independent failure boundary. A verified
  // frozen plan can still supply the ledger when a current dependency changed;
  // without preparation, the independently pinned original schedule can do so.
  // Neither ledger permits a dispatch after any initialization failure.
  try {
    const prepared = readJSON(join(directory, 'prepared.json'));
    const frozen = strictParse(readRef(prepared.freeze, directory));
    const plan = strictParse(readRef(frozen.plan, directory));
    need(prepared.status === 'frozen_pending_fresh_preflight' && frozen.run_id === basename(directory)
      && frozen.execution_mode === prepared.execution_mode && plan.run_id === frozen.run_id
      && plan.execution_mode === frozen.execution_mode && ['live', 'simulation'].includes(plan.execution_mode)
      && plan.slots?.length === 18, 'Preparation ledger identity or schedule is invalid');
    const expectation_counts = inspectPlanExpectations(plan);
    initialPlan = plan; scheduledSlots = plan.slots; mode = plan.execution_mode; freezeRef = prepared.freeze;
    scheduleMetadata = {status: 'known', source: 'hash_bound_frozen_plan', receipt: frozen.plan, planned_slots: 18,
      subjects_receipt: plan.subjects, expectations_receipt: plan.expectations, expectation_counts};
  } catch (error) { initializationFailures.push({stage: 'preparation_metadata', error: errorInfo(error)}); }
  try {
    const original = fixedOriginalSchedule();
    if (scheduleMetadata.status === 'unknown') {
      scheduledSlots = original.slots;
      scheduleMetadata = {status: 'known', source: 'independently_pinned_original_schedule', receipt: original.receipt, planned_slots: 18,
        subjects_receipt: original.receipt, expectations_receipt: original.expectationRef, expectation_counts: original.expectationCounts};
    }
  } catch (error) { initializationFailures.push({stage: 'original_schedule', error: errorInfo(error)}); }
  try {
    need(initializationFailures.length === 0, initializationFailures.map(f => f.error.message).join('; '), 'INITIALIZATION_FAILED');
    bound = loadFrozen(directory);
    initialPlan = bound.plan; scheduledSlots = initialPlan.slots;
    need(mode === 'simulation' || args.simulation === undefined, 'Simulation options cannot be supplied to live execution');
    preflight = boundPreflight(bound); bound.extraRefs = preflight.files;
    guards = createGuards(bound, args.signal); await guards.assertFull();
  } catch (error) {
    stopReason = errorInfo(error);
    if (initializationFailures.length === 0) initializationFailures.push({stage: 'execution_preflight', error: stopReason});
  }
  const initializationRef = initializationFailures.length ? writeNew(join(executionDirectory, 'initialization-failure.json'), {
    schema_version: VERSION, status: 'failed_before_dispatch', failures: initializationFailures,
    schedule_metadata: scheduleMetadata, execution_mode: mode, freeze: freezeRef,
    actual_model_calls: 0, simulated_model_calls: 0, call_count_basis: 'no transport invocation reached', ...LIMITS}) : null;
  try {
    for (const slot of scheduledSlots) {
      const slotDirectory = claim(join(executionDirectory, 'slots'), String(slot.sequence).padStart(2, '0'));
      let row;
      if (stopReason) row = {...emptyRow(slot), failure: {code: 'NOT_RUN_AFTER_STOP', message: stopReason.message}};
      else {
        row = await runSlot(bound, slot, slotDirectory, guards, args.simulation ?? {}, threads);
        if (row.status !== 'valid') stopReason = row.failure ?? {code: 'SLOT_INVALID', message: 'Slot did not complete validly'};
      }
      const checkpoint = writeNew(join(slotDirectory, 'checkpoint.json'), row);
      checkpoints.push(checkpoint); slots.push({...row, checkpoint});
    }
    if (guards && !stopReason) {
      try { await guards.assertFull(); finalAdoption = true; } catch (error) { stopReason = errorInfo(error); }
    }
  } finally { guards?.close(); }
  const index = {schema_version: VERSION, execution_mode: mode, freeze: freezeRef,
    schedule_metadata: scheduleMetadata, initialization_failures: initializationFailures, initialization_record: initializationRef,
    checkpoints, preflight: preflight?.result ?? null, stop_reason: stopReason, final_adoption: finalAdoption, ...LIMITS};
  const indexRef = writeNew(join(executionDirectory, 'result-index.json'), index);
  const summary = summaryOf({mode, slots, stopReason, finalAdoption, preflight: preflight?.result, freeze: index.freeze,
    scheduleMetadata, initializationFailures});
  const summaryRef = writeNew(join(executionDirectory, 'summary.json'), summary);
  const permissionRef = writeNew(join(executionDirectory, 'U01-root-review.json'), {status: 'root_reason_review_pending',
    scope: 'existing_exact_original_first_action_permissions_only', repeat_user_confirmation_required: false,
    evidence: summary.permission_evidence, source_approval: initialPlan?.approval ?? null, ...LIMITS});
  writeNew(join(executionDirectory, 'completion.json'), {index: indexRef, summary: summaryRef, permission_evidence: permissionRef});
  return summary;
}

/** Read-only reconstruction from hash-bound checkpoints and exact raw judgments.
 * Saved summaries cannot replace their underlying receipts or raw responses. */
export async function collectRun(args = {}) {
  exactKeys(args, ['runDirectory']);
  const directory = runPath(args.runDirectory), completion = readJSON(join(directory, 'execution', 'completion.json'));
  const index = strictParse(readRef(completion.index, directory)); readRef(completion.summary, directory); readRef(completion.permission_evidence, directory);
  if (index.freeze) readRef(index.freeze, directory);
  if (index.initialization_record) readRef(index.initialization_record, directory);
  if (index.schedule_metadata.receipt) readRef(index.schedule_metadata.receipt);
  if (index.schedule_metadata.status === 'known') {
    const counts = inspectScopeCounts(strictParse(readRef(index.schedule_metadata.expectations_receipt)), strictParse(readRef(index.schedule_metadata.subjects_receipt)));
    need(JSON.stringify(counts) === JSON.stringify(index.schedule_metadata.expectation_counts), 'Saved comparison denominator differs from frozen scope');
  }
  const slots = [];
  for (const checkpoint of index.checkpoints) {
    const row = strictParse(readRef(checkpoint, directory)); inspectRefs(row.evidence);
    if (row.raw_output) readRef(row.raw_output, directory);
    if (row.transport_record) readRef(row.transport_record, directory);
    if (row.status === 'valid') {
      inspectRefs(row.receipt_validation.files);
      const response = strictParse(readRef(row.raw_output, directory));
      need(JSON.stringify(response) === JSON.stringify(row.response), 'Checkpoint response differs from exact raw judgment');
      const inputBytes = readRef(row.original_input), outputBytes = readRef(row.original_output);
      need(validateMeaningResponse({arm: row.arm, inputBytes, outputBytes, response}).status === 'passed', 'Saved valid response is no longer structurally valid');
      const scoped = checkScopedExpectations({slot_id: row.original_slot_id, arm: row.arm, inputBytes, outputBytes, response});
      need(JSON.stringify(scoped) === JSON.stringify(row.scoped_comparison), 'Saved scoped comparison differs from original-pair checking');
      need(JSON.stringify(fingerprints(response)) === JSON.stringify(row.fingerprints), 'Saved verdict fingerprints differ');
    }
    slots.push({...row, checkpoint});
  }
  const reconstructed = summaryOf({mode: index.execution_mode, slots, stopReason: index.stop_reason,
    finalAdoption: index.final_adoption, preflight: index.preflight, freeze: index.freeze,
    scheduleMetadata: index.schedule_metadata, initializationFailures: index.initialization_failures});
  need(JSON.stringify(reconstructed) === JSON.stringify(strictParse(readRef(completion.summary, directory))), 'Saved summary differs from the complete checkpoint reconstruction');
  return reconstructed;
}
