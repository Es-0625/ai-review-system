import {readFileSync, mkdirSync} from 'node:fs';
import {join, resolve, basename} from 'node:path';
import {setImmediate as yieldImmediate} from 'node:timers/promises';
import {prepareMeaningRequest, POLICY_VERSION} from '../d07-meaning-policy-v04/index.mjs';
import {readScopedExpectations, inspectScopeCounts} from '../d07-meaning-policy-v04/checker.mjs';
import {HOME, WORKSPACE, RECORDS, VERSION, AUTHORIZATION_QUOTE, LIMITS, now, sha256, jsonBytes, readJSON, readRef,
  descriptor, writeNew, claim, runPath, exactKeys, need, errorInfo, sourcePins, implementationSnapshot, uniqueRefs, inspectRefs, strictParse} from './core.mjs';
import {inspectLocalProof, inspectPolicyProof} from './checks.mjs';

const approvalRoot = join(WORKSPACE, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01');
const externalRef = ref => ({record_ref: resolve(WORKSPACE, ref.path), sha256: ref.sha256, bytes: ref.bytes});

export async function prepareRun(args = {}) {
  exactKeys(args, ['name', 'executionMode', 'proofDirectory']);
  const {name, executionMode = 'live', proofDirectory} = args;
  need(['live', 'simulation'].includes(executionMode), 'Execution mode must be live or simulation');
  // Claim first: a duplicate run cannot inspect, launch, or write anything into its prior evidence.
  const directory = claim(join(HOME, 'runs'), name);
  try {
    const pins = sourcePins(), implementation = implementationSnapshot();
    const proof = executionMode === 'live' ? inspectLocalProof(proofDirectory) : null;
    const policyProof = inspectPolicyProof();
    const subjects = readJSON(join(approvalRoot, 'meaning-repeat-subjects.json'));
    const scope = readScopedExpectations();
    const expectation_counts = inspectScopeCounts(scope, subjects);
    need(subjects.planned_slots === 18 && subjects.unique_originals === 6 && subjects.repetitions_per_identical_original === 3 && subjects.new_report_generation === false && subjects.automatic_retry === 0, 'Fixed original schedule changed');
    need(subjects.slots.length === 18 && new Set(subjects.slots.map(s => s.slot_id)).size === 18 && scope.rows.length === 6, 'Invalid fixed 18-slot schedule');
    const originals = [], materialRefs = [];
    mkdirSync(join(directory, 'requests'));
    let sharedSystem = null, sharedSchema = null;
    for (const original of scope.rows) {
      const arm = original.slot_id.endsWith('-baseline') ? 'baseline' : 'candidate';
      const input = externalRef(original.source_refs.input), output = externalRef(original.source_refs.output);
      const request = prepareMeaningRequest({arm, inputBytes: readRef(input), outputBytes: readRef(output)});
      const requestRef = writeNew(join(directory, 'requests', original.slot_id + '.json'), request.inputBytes, true);
      if (sharedSystem === null) {
        sharedSystem = writeNew(join(directory, 'system.txt'), request.system, true);
        sharedSchema = writeNew(join(directory, 'output-schema.json'), request.outputSchema);
      }
      need(sha256(Buffer.from(request.system)) === sharedSystem.sha256 && sha256(jsonBytes(request.outputSchema)) === sharedSchema.sha256, 'The shared meaning materials differ across arms');
      need(request.input_sha256 === requestRef.sha256, 'Prepared request hash mismatch');
      materialRefs.push(requestRef);
      originals.push({original_slot_id: original.slot_id, arm, first_action_id: original.first_action_id,
        original_input: input, original_output: output, request: requestRef,
        prior_meaning_record: externalRef(original.source_refs.meaning_record), prior_meaning_raw: externalRef(original.source_refs.meaning_raw)});
    }
    const slots = subjects.slots.map((slot, index) => {
      const original = originals.find(o => o.original_slot_id === slot.original_slot_id);
      need(original && JSON.stringify(externalRef(slot.original_input)) === JSON.stringify(original.original_input) && JSON.stringify(externalRef(slot.original_output)) === JSON.stringify(original.original_output), 'Slot original pair mismatch');
      need(slot.first_action_id === original.first_action_id && [1, 2, 3].includes(slot.repeat), 'Slot identity mismatch');
      return {...slot, arm: original.arm, sequence: index + 1, original_input: original.original_input, original_output: original.original_output, request: original.request};
    });
    for (const original of originals) need(JSON.stringify(slots.filter(s => s.original_slot_id === original.original_slot_id).map(s => s.repeat)) === '[1,2,3]', 'Each identical original must have exactly three scheduled observations');
    const runtimeSelectionRef = descriptor(join(RECORDS, 'd07-runtime-observation-v01/selection.json'));
    const plan = {schema_version: VERSION, run_id: name, execution_mode: executionMode, prepared_at: now(), policy_version: POLICY_VERSION,
      planned_slots: 18, repetitions_per_identical_original: 3, unique_originals: 6, new_report_generation: false,
      time_and_cost_policy: 'record_only', automatic_retry: 0, automatic_resume: false, sequential: true, fresh_thread_per_slot: true,
      meaning_mismatch_stops_repeats: false, invalid_or_unavailable_stops_future_slots: true,
      expected_answers_visible_to_model: false, originals, slots, system: sharedSystem, output_schema: sharedSchema,
      expectation_counts, subjects: descriptor(join(approvalRoot, 'meaning-repeat-subjects.json')),
      approval: descriptor(join(approvalRoot, 'confirmation.json')), expectations: descriptor(join(approvalRoot, 'scoped-expectations.json')),
      runtime_selection: runtimeSelectionRef, ...LIMITS};
    const planRef = writeNew(join(directory, 'plan.json'), plan);
    const permissionRef = writeNew(join(directory, 'permission.json'), {schema_version: 'D07-DRIVER-PERMISSION-0.1', run_id: name,
      current_user_authorization_quote: AUTHORIZATION_QUOTE, source: 'current conversation explicit authorization supplied to root',
      authorized: true, scope: 'fixed_six_original_pairs_times_three_meaning_only', plan_sha256: planRef.sha256,
      execution_mode: executionMode, fresh_environment_probe_authorized: executionMode === 'live',
      full_156_authorized_by_this_record: false, report_generation_authorized_by_this_record: false, ...LIMITS});
    const contractRef = writeNew(join(directory, 'control-contract.json'), {schema_version: 'D07-DRIVER-CONTROL-CONTRACT-0.1', run_id: name,
      plan_sha256: planRef.sha256, permission_sha256: permissionRef.sha256,
      commands: ['none', 'pause', 'cancel'], pause_behavior: 'cancel_owned_call_and_stop_no_automatic_resume',
      authorization_revocation_blocks: true, current_control_check_interval_ms: 50, full_binding_checks: 'async_boundaries',
      runtime_owner: 'wholeflow-dispatch-proposal-v01/runIsolatedAppServer', global_process_kill: false});
    const initialControl = writeNew(join(directory, 'control.json'), {schema_version: 'D07-DRIVER-CONTROL-0.1', run_id: name,
      plan_sha256: planRef.sha256, permission_sha256: permissionRef.sha256, command: 'none', authorization_revoked: false});
    const files = uniqueRefs([...pins.files, ...implementation, ...policyProof.files, ...(proof?.files ?? []), ...materialRefs, sharedSystem, sharedSchema, planRef, permissionRef, contractRef]);
    inspectRefs(files);
    const freeze = {schema_version: 'D07-DRIVER-FREEZE-0.1', frozen_at: now(), run_id: name, execution_mode: executionMode,
      plan: planRef, permission: permissionRef, control_contract: contractRef, initial_control: initialControl,
      control_is_mutable: true, local_proof: proof ? descriptor(join(proof.directory, 'summary.json')) : null,
      simulation_cannot_be_promoted: true, runtime_selection: runtimeSelectionRef,
      policy_proof: descriptor(join(policyProof.directory, 'summary.json')),
      old_full_formal_tests_rerun: false, files, ...LIMITS};
    const freezeRef = writeNew(join(directory, 'freeze.json'), freeze);
    writeNew(join(directory, 'prepared.json'), {status: 'frozen_pending_fresh_preflight', freeze: freezeRef, execution_mode: executionMode, actual_model_calls: 0, ...LIMITS});
    return {name, directory, freeze: freezeRef, execution_mode: executionMode};
  } catch (e) { writeNew(join(directory, 'prepare-failure.json'), {status: 'failed', failure: errorInfo(e), actual_model_calls: 0, ...LIMITS}); throw e; }
}

export function loadFrozen(directory) {
  const dir = runPath(directory), prepared = readJSON(join(dir, 'prepared.json'));
  const freeze = strictParse(readRef(prepared.freeze, dir));
  need(freeze.run_id === basename(dir) && freeze.execution_mode === prepared.execution_mode, 'Frozen run identity changed');
  inspectRefs(freeze.files);
  const plan = strictParse(readRef(freeze.plan, dir));
  need(plan.run_id === freeze.run_id && plan.execution_mode === freeze.execution_mode && plan.slots.length === 18, 'Frozen plan mismatch');
  inspectPlanExpectations(plan);
  return {directory: dir, freeze, freezeRef: prepared.freeze, plan};
}

export function inspectPlanExpectations(plan) {
  const expected = inspectScopeCounts(strictParse(readRef(plan.expectations)), strictParse(readRef(plan.subjects)));
  need(JSON.stringify(plan.expectation_counts) === JSON.stringify(expected), 'Frozen declared comparison count differs from approval scope');
  return expected;
}

/** Cheap current controls are checked during a pending turn. Full immutable
 * verification runs at async boundaries, never in the 50 ms monitor. */
export function createGuards(bound, outerSignal) {
  const controller = new AbortController(); let stopped = null;
  const stop = error => { stopped ??= errorInfo(error); if (!controller.signal.aborted) controller.abort(error); return false; };
  const current = () => {
    try {
      if (controller.signal.aborted) return false;
      if (outerSignal?.aborted) throw Object.assign(new Error('User interruption cancelled this owned transport'), {code: 'CANCELLED'});
      const permission = strictParse(readRef(bound.freeze.permission, bound.directory));
      need(permission.authorized === true && permission.current_user_authorization_quote === AUTHORIZATION_QUOTE && permission.plan_sha256 === bound.freeze.plan.sha256 && permission.execution_mode === bound.freeze.execution_mode, 'Current authorization is unavailable', 'CONTROL_BLOCKED');
      const control = readJSON(join(bound.directory, 'control.json'));
      exactKeys(control, ['schema_version', 'run_id', 'plan_sha256', 'permission_sha256', 'command', 'authorization_revoked']);
      need(control.schema_version === 'D07-DRIVER-CONTROL-0.1' && control.run_id === bound.freeze.run_id && control.plan_sha256 === bound.freeze.plan.sha256 && control.permission_sha256 === bound.freeze.permission.sha256, 'Current control binding changed', 'CONTROL_BLOCKED');
      need(control.command === 'none' && control.authorization_revoked === false, 'Current control paused, cancelled, or revoked authorization', 'CONTROL_BLOCKED');
      return true;
    } catch (e) { e.code = 'CONTROL_BLOCKED'; return stop(e); }
  };
  const full = async () => {
    await yieldImmediate();
    try {
      need(current(), stopped?.message ?? 'Current control blocked', stopped?.code ?? 'CONTROL_BLOCKED');
      readRef(bound.freezeRef, bound.directory); inspectRefs(bound.freeze.files); inspectRefs(bound.extraRefs ?? []);
      need(current(), stopped?.message ?? 'Current control blocked', stopped?.code ?? 'CONTROL_BLOCKED');
      return true;
    } catch (e) { return stop(e); }
  };
  const assertFull = async () => { need(await full(), stopped?.message ?? 'Current guard blocked', stopped?.code ?? 'CONTROL_BLOCKED'); };
  const abort = () => stop(Object.assign(new Error('User interruption cancelled this owned transport'), {code: 'CANCELLED'}));
  outerSignal?.addEventListener('abort', abort, {once: true});
  const timer = setInterval(current, 50); timer.unref();
  return {signal: controller.signal, current, full, assertFull, get stopped() { return stopped; },
    close() { clearInterval(timer); outerSignal?.removeEventListener('abort', abort); }};
}
