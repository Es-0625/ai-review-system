import {revalidateMdAudit} from './md-audit.mjs';
import {schedule} from './md-config.mjs';
import {issueCellBinding} from './local-evidence.mjs';

export function createSequence(save = () => {}, session = {}) {
  const usedNonces = new Set();
  const usedDirectories = new Set();
  let activeBinding;
  let state = {revision: 0, active: null, blocked: false, cells: schedule.map(cell => ({
    ...cell, status: 'not_run', execution_outcome: 'not_run', can_continue: false,
  }))};
  const snapshot = () => structuredClone(state);
  const publish = next => {
    save(structuredClone(next));
    state = next;
    return snapshot();
  };
  save(snapshot());

  return {
    snapshot,
    begin(cellId, claim) {
      if (state.active) throw new Error('A local M/D slot is already in progress');
      if (state.blocked) throw new Error('Prior local M/D slot blocked continuation');
      const expected = state.cells.find(cell => cell.status === 'not_run');
      if (!expected || cellId !== expected.cell_id) {
        throw new Error('Expected next fixed local M/D slot: ' + (expected?.cell_id ?? 'none'));
      }
      const config = claim?.config;
      if (!config || config.cell?.cell_id !== cellId || config.run_directory !== session.run_directory ||
          config.suite !== session.suite || config.observer_pid !== session.observer_pid ||
          usedNonces.has(config.nonce) || usedDirectories.has(config.directory)) {
        throw new Error('An unused matching local slot claim and run identity are required');
      }
      const binding = issueCellBinding(config, claim);
      publish({
        revision: state.revision + 1, active: cellId, blocked: false,
        cells: state.cells.map(c => c.cell_id === cellId ? {...c, status: 'in_progress'} : c),
      });
      usedNonces.add(config.nonce);
      usedDirectories.add(config.directory);
      activeBinding = binding;
      return binding;
    },
    finish(cellId, audit) {
      if (state.active !== cellId) throw new Error('Only the in-progress local slot can close');
      const cell = state.cells.find(row => row.cell_id === cellId);
      if (audit?.cell_id !== cellId || audit.mode !== cell.mode) {
        throw new Error('An audit bound to the active local slot claim is required to close it');
      }
      const current = revalidateMdAudit(audit, activeBinding);
      if (!current) throw new Error('An audit bound to the active local slot claim is required to close it');
      const can_continue = audit.can_continue && current.can_continue;
      return publish({
        revision: state.revision + 1, active: null, blocked: !can_continue,
        cells: state.cells.map(c => c.cell_id === cellId ? {
          ...c, status: 'closed', execution_outcome: audit.execution_outcome, can_continue,
          initial_assessment: {
            can_continue: audit.can_continue,
            common_evidence_status: audit.common_evidence_status,
            detail_trace_status: audit.detail_trace_status,
            exposure: audit.exposure,
            capture_issues: audit.capture.issues,
          },
          common_evidence_status: current.common_evidence_status,
          detail_trace_status: current.detail_trace_status, exposure: current.exposure,
          closure_can_continue: current.can_continue,
          closure_capture_issues: current.capture.issues,
        } : c),
      });
    },
  };
}
