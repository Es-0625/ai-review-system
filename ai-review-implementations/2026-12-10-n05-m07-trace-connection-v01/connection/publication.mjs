const observedDetails = new WeakMap();

function observedError(code, message, observations) {
  const error = Object.assign(new Error(message), {code});
  observedDetails.set(error, observations);
  return error;
}

export function observationDetails(error) {
  return observedDetails.get(error);
}

function publicationError(primary, error) {
  return primary ? new AggregateError([primary, error], 'An observed failure was followed by a publication failure', {cause: primary}) : error;
}

function publish(primary, write) {
  try { return write(); } catch (error) { throw publicationError(primary, error); }
}

export function noteRunnerObservation(observations, outer) {
  observations.runner = {child_pid: outer.child_pid ?? null, exit: outer.exit ?? null, close: outer.close ?? null,
    spawn_error: outer.spawn_error ?? null};
}

export function auditObservation(audit) {
  const issues = {};
  for (const name of ['tap', 'lifecycle', 'common', 'detail', 'clock', 'exposure_audit', 'preservation', 'native_reports', 'capture']) {
    if (audit[name]?.issues?.length) issues[name] = audit[name].issues;
  }
  const failedTaps = audit.tap?.terminals?.filter(row => !row.ok && !row.directive).map(row => row.name) ?? [];
  if (failedTaps.length) issues.tap = [...(issues.tap ?? []), {code: 'FAILED_TAP_TERMINALS', names: failedTaps}];
  return {cell_id: audit.cell_id, mode: audit.mode, execution_outcome: audit.execution_outcome,
    common_evidence_status: audit.common_evidence_status, detail_trace_status: audit.detail_trace_status,
    exposure: audit.exposure, can_continue: audit.can_continue === true, issues};
}

export function stageCellObservation({outer, journal, saveReports, readAudit, saveAudit}, observations) {
  noteRunnerObservation(observations, outer);
  observations.stage = 'protection_after';
  journal.storeAfter();
  observations.stage = 'native_reports';
  saveReports();
  observations.stage = 'capture_seal';
  journal.seal(outer);
  observations.stage = 'initial_assessment';
  const initial = readAudit();
  observations.initial_assessment = auditObservation(initial);
  observations.stage = 'initial_audit';
  saveAudit('initial', initial);
  return {initial, revalidate() {
    observations.stage = 'closure_assessment';
    const latest = readAudit();
    observations.closure_assessment = auditObservation(latest);
    observations.stage = 'closure_audit';
    saveAudit('latest', latest);
    return latest;
  }};
}

export function slotPublicationError(error, observations) {
  // Raw runner publication already preserves its own operation error.
  if (observations.stage === 'runner_observation') return error;
  const {runner, initial_assessment, closure_assessment} = observations;
  const abnormalTerminal = terminal => terminal && (terminal.signal || Number.isInteger(terminal.code) && terminal.code !== 0);
  const blocked = audit => audit && (!audit.can_continue || audit.execution_outcome !== 'passed');
  const observedFailure = runner?.spawn_error || abnormalTerminal(runner?.exit) || abnormalTerminal(runner?.close) ||
    blocked(initial_assessment) || blocked(closure_assessment);
  const primary = observedFailure ? observedError('ACTUAL_SLOT_OBSERVED_FAILURE',
    'Abnormal runner termination or a blocked actual slot audit was already observed', observations) : null;
  return publicationError(primary, error);
}

export function preflightFailure(result) {
  return observedError('ACTUAL_PREFLIGHT_BLOCKED', 'Actual preparation preflight blocked', {
    preflight: {complete: result.complete, issues: result.issues,
      ...(typeof result.execution_authorized === 'boolean' ? {execution_authorized: result.execution_authorized} : {})},
  });
}

export function publishPreflightResult(result, save) {
  return publish(result.complete ? null : preflightFailure(result), () => save(result));
}

export function finalProtectionObservation(final) {
  return {final_protection: {complete: final.complete, issues: final.issues}};
}

export function publishFinalRecords(final, saveInventory, saveResult) {
  const primary = final.complete ? null : observedError('ACTUAL_FINAL_PROTECTION_FAILED',
    'The final actual protection check found a mismatch', finalProtectionObservation(final));
  return publish(primary, () => {
    saveInventory(final);
    return saveResult();
  });
}
