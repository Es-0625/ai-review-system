import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import {ROOT, schedule} from '../observer/md-config.mjs';
import {recordAndRethrow} from '../observer/failure-recording.mjs';
import {readJSON} from '../observer/vendor/io.mjs';
import {requireActualAuthority} from './authority.mjs';
import {SESSION_DIRECTORY} from './config.mjs';
import {auditObservation, observationDetails, slotPublicationError} from './publication.mjs';
export const CLAIM_FILENAME = 'session-claim.json';
const completedLinks = new WeakMap();

// A flushed staging file remains available if publication fails. The link makes
// a complete snapshot visible without overwriting any prior state or claim.
export function persistJSON(filename, value) {
  const staging = `${filename}.pending-${randomUUID()}`;
  fs.writeFileSync(staging, JSON.stringify(value, null, 2) + '\n', {flag: 'wx', flush: true});
  fs.linkSync(staging, filename);
  try { fs.unlinkSync(staging); } catch (cause) {
    const error = Object.assign(new Error('JSON was published but staging cleanup failed', {cause}), {code: cause?.code ?? null});
    completedLinks.set(error, {filename, value});
    throw error;
  }
}

export function publishedJSONAt(error, filename) {
  const publication = completedLinks.get(error);
  return publication && publication.filename === filename ? structuredClone(publication.value) : null;
}

function reserve(directory, claim) {
  try { fs.mkdirSync(directory); } catch (error) {
    if (error.code !== 'EEXIST') throw error;
    throw new Error('The one-shot sequence is already reserved', {cause: error});
  }
  try {
    persistJSON(path.join(directory, CLAIM_FILENAME), claim);
  } catch (error) {
    recordAndRethrow(error, () => persistJSON(path.join(directory, 'reservation-failure.json'), errorRecord(error)));
  }
  return claim;
}

export function reserveLocalSequence(directory) {
  if (path.dirname(directory) !== path.join(ROOT, 'records') ||
      !/^connection-local-driver-test-[a-f0-9-]{36}$/.test(path.basename(directory))) {
    throw new Error('A separate local driver reservation path is required');
  }
  return reserve(directory, {kind: 'process_free_local_test', session_id: randomUUID()});
}

export function openActualReservation() {
  return readJSON(path.join(SESSION_DIRECTORY, CLAIM_FILENAME));
}

export function assertActiveSlot(cellId) {
  const existing = fs.readdirSync(SESSION_DIRECTORY).filter(name => /^state-\d{3}\.json$/.test(name)).sort();
  const latest = existing.length ? readJSON(path.join(SESSION_DIRECTORY, existing.at(-1))) : null;
  if (latest?.active !== cellId || latest.blocked || latest.cells.find(cell => cell.cell_id === cellId)?.status !== 'in_progress') {
    throw new Error('An active current actual slot is required');
  }
}

export function reserveActualSequence() {
  if (arguments.length) throw new Error('Fixed actual reservation accepts no arguments');
  const authority = requireActualAuthority();
  if (authority.execution_authorized !== true || !/^[a-f0-9]{64}$/.test(authority.release_sha256)) {
    throw new Error('Explicit approval is required before an actual reservation');
  }
  return reserve(SESSION_DIRECTORY, {
    kind: 'm07-md-actual-one-shot', session_id: randomUUID(), observer_pid: process.pid,
    release_sha256: authority.release_sha256,
  });
}

export function errorRecord(error) {
  if (!(error instanceof Error)) return {message: String(error)};
  const observations = observationDetails(error);
  const publication = completedLinks.get(error);
  return {
    name: error.name, message: error.message, code: error.code ?? null, stack: error.stack ?? null,
    ...(error.code === 'ACTUAL_RUNNER_ABNORMAL_TERMINATION' ? {runner_exit: error.runner_exit, runner_close: error.runner_close} : {}),
    ...(observations ? {observations} : {}),
    ...(publication ? {publication: {stage: 'staging_cleanup', final_name_published: true, path: publication.filename}} : {}),
    ...(error instanceof AggregateError ? {errors: error.errors.map(errorRecord)} : {}),
    ...(error.cause !== undefined ? {cause: errorRecord(error.cause)} : {}),
  };
}

function brief(audit) {
  return {
    common_evidence_status: audit.common_evidence_status, detail_trace_status: audit.detail_trace_status,
    exposure: audit.exposure, can_continue: audit.can_continue === true, capture_issues: audit.capture.issues,
  };
}

export function createSequence(save) {
  let stoppedByWrite = false;
  let state = {revision: 0, active: null, blocked: false, cells: schedule.map(cell => ({
    ...cell, status: 'not_run', execution_outcome: 'not_run', can_continue: false,
  }))};
  const snapshot = () => structuredClone(state);
  const publish = next => {
    const pending = structuredClone(next);
    try { save(pending); } catch (error) {
      if (completedLinks.get(error)?.value === pending) state = next;
      stoppedByWrite = true;
      throw error;
    }
    state = next;
    return snapshot();
  };
  publish(state);

  return {
    snapshot,
    begin(cellId) {
      if (stoppedByWrite || state.blocked) throw new Error('Actual M/D sequence is blocked');
      if (state.active) throw new Error('A slot is already in progress');
      const next = state.cells.find(cell => cell.status === 'not_run');
      if (!next || next.cell_id !== cellId) throw new Error('Expected next fixed slot: ' + (next?.cell_id ?? 'none'));
      publish({...state, revision: state.revision + 1, active: cellId,
        cells: state.cells.map(cell => cell.cell_id === cellId ? {...cell, status: 'in_progress'} : cell)});
    },
    finish(cellId, {initial, revalidate}, observations) {
      if (stoppedByWrite || state.blocked || state.active !== cellId) throw new Error('Only the active slot can close');
      const selected = state.cells.find(cell => cell.cell_id === cellId);
      const current = revalidate();
      for (const audit of [initial, current]) {
        if (audit?.cell_id !== cellId || audit.mode !== selected.mode) throw new Error('Closure requires the active slot and mode');
      }
      const first = brief(initial), latest = brief(current);
      const can_continue = first.can_continue && latest.can_continue && initial.execution_outcome === 'passed';
      if (observations) {
        observations.closure_assessment ??= auditObservation(current);
        observations.stage = 'close_state';
      }
      return publish({...state, revision: state.revision + 1, active: null, blocked: !can_continue,
        cells: state.cells.map(cell => cell.cell_id === cellId ? {
          ...cell, status: 'closed', execution_outcome: initial.execution_outcome, can_continue,
          initial_assessment: first, common_evidence_status: latest.common_evidence_status,
          detail_trace_status: latest.detail_trace_status, exposure: latest.exposure,
          closure_can_continue: latest.can_continue, closure_capture_issues: latest.capture_issues,
        } : cell)});
    },
  };
}

// Process-free orchestration. Physical launch is private to run.mjs and only
// called after an on-disk actual authority and one-shot reservation.
export async function driveSequence(sequence, capture, recordFailure = () => {}) {
  for (const cell of schedule) {
    const observations = {stage: 'begin_state', runner: null, initial_assessment: null, closure_assessment: null};
    try {
      sequence.begin(cell.cell_id);
      observations.stage = 'slot_preparation';
      const result = await capture(cell, observations);
      observations.initial_assessment ??= auditObservation(result.initial);
      if (sequence.finish(cell.cell_id, result, observations).blocked) break;
      observations.stage = 'output_acceptance';
      result.accept?.();
    } catch (error) {
      const failure = slotPublicationError(error, observations);
      recordAndRethrow(failure, () => recordFailure(failure, cell, sequence.snapshot(), observations));
    }
  }
  return sequence.snapshot();
}
