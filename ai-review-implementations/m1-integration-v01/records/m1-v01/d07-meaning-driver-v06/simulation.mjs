// This fixture has no network path and is selectable only for a frozen simulation.
import {mkdirSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {readRef, readJSON, strictParse, sha256, writeNew, need, now, inside} from './core.mjs';

const FAULTS = ['structural', 'unavailable', 'wait_for_abort', 'receipt_hash', 'unknown_calls', 'duplicate_json', 'markdown_json', 'reused_thread', 'source_change', 'semantic_observed', 'semantic_u04'];
export function createSimulationRunner({bound, slot, slotDirectory, options = {}}) {
  need(bound.freeze.execution_mode === 'simulation', 'Synthetic runner can never be used for live execution');
  need(Object.keys(options).every(k => ['faultAt', 'fault'].includes(k)), 'Unknown simulation option');
  need(options.fault === undefined || (FAULTS.includes(options.fault) && Number.isInteger(options.faultAt) && options.faultAt >= 1 && options.faultAt <= 18), 'Invalid synthetic fault');
  const original = bound.plan.originals.find(o => o.original_slot_id === slot.original_slot_id);
  return async args => {
    const fault = options.faultAt === slot.sequence ? options.fault : null;
    mkdirSync(args.artifactDirectory);
    let raw = strictParse(readRef(original.prior_meaning_raw)); raw = raw.review ?? raw;
    // Synthetic-only success fixture follows exact approved fields. This module
    // never supplies an expectation or prior assessment to a live model request.
    const scoped = strictParse(readRef(bound.plan.expectations)).rows.find(row => row.slot_id === slot.original_slot_id);
    for (const expectation of scoped.approved_field_expectations) {
      const keys = expectation.field.split('.'), key = keys.pop();
      let value = raw; for (const part of keys) value = value[part]; value[key] = expectation.confirmed_value;
    }
    if (fault === 'semantic_observed') raw.m07_assessment.observed_target = raw.m07_assessment.observed_target === 'workflow_observation' ? 'paper_trace' : 'workflow_observation';
    if (fault === 'semantic_u04') {
      need(scoped.approved_field_expectations.some(row => row.confirmation_id === 'D07-U04'), 'U04 synthetic fault requires its exact scoped original');
      Object.assign(raw.m07_assessment.future_comparison, {necessity_for_first_action: 'optional', intent: 'not_recognized', proposal: 'not_explicit'});
    }
    let outputBytes = Buffer.from(JSON.stringify(raw) + '\n');
    if (fault === 'structural') outputBytes = Buffer.from('{"not_a_meaning_response":true}\n');
    if (fault === 'duplicate_json') outputBytes = Buffer.from('{"a":1,"a":2}');
    if (fault === 'markdown_json') outputBytes = Buffer.from('```json\n' + JSON.stringify(raw) + '\n```');
    const source = {kind: 'synthetic_app_server_fixture', simulation_only: true, status: 'completed',
      probe_only: false, spawn_count: 1, turn_start_dispatch_count: fault === 'unknown_calls' ? null : fault === 'unavailable' ? 0 : 1,
      turn_start_acknowledged_count: fault === 'unknown_calls' ? null : fault === 'unavailable' ? 0 : 1,
      start_uncertain: fault === 'unknown_calls', automatic_retries: 0, terminal_event_observed: true,
      thread_id: 'synthetic-thread-' + randomUUID(), turn_id: 'synthetic-turn-' + randomUUID(),
      effective_model: 'gpt-6.2-astra', effective_effort: 'xhigh', effective_service_tier: 'default',
      tool_events: [], output_present: true, output_sha256: sha256(outputBytes)};
    const usage = {input_tokens: null, cached_input_tokens: null, output_tokens: null, reasoning_output_tokens: null, total_tokens: null,
      cost: null, cost_unavailable_reason: 'Simulation has no measured cost', elapsed_ms: 0, usage_unavailable_reason: 'Synthetic transport fixture', simulation_only: true};
    if (fault === 'reused_thread') source.thread_id = readJSON(join(bound.directory, 'execution', 'slots', '01', 'checkpoint.json')).thread_id;
    if (source.turn_start_dispatch_count === 1) await args.onEvent?.({type: 'turn_started', method: 'turn/start', dispatch_count: 1, acknowledged: false, dispatched_at: now(), thread_id: source.thread_id});
    if (fault === 'source_change') {
      need(inside(slot.request.record_ref, bound.directory), 'Synthetic mutation must remain in its own newly prepared run');
      writeFileSync(slot.request.record_ref, '\n', {flag: 'a'});
    }
    let failure = null;
    if (fault === 'wait_for_abort') {
      writeNew(join(slotDirectory, 'fixture-waiting.json'), {simulation_only: true});
      await new Promise(resolve => { if (args.signal.aborted) resolve(); else args.signal.addEventListener('abort', resolve, {once: true}); });
      source.status = 'cancelled'; source.turn_start_acknowledged_count = 0; source.start_uncertain = true;
      source.terminal_event_observed = false; source.output_present = false; source.output_sha256 = null; outputBytes = null;
      failure = Object.assign(new Error('Owned synthetic transport was cancelled'), {code: 'CANCELLED'});
    }
    if (fault === 'unavailable') {
      outputBytes = Buffer.from('partial unavailable fixture output\n'); source.output_sha256 = sha256(outputBytes);
      source.status = 'failed'; source.terminal_event_observed = false;
      failure = Object.assign(new Error('Synthetic runtime unavailable before turn dispatch'), {code: 'SIMULATED_UNAVAILABLE'});
    }
    if (fault === 'receipt_hash') source.output_sha256 = '0'.repeat(64);
    const ref = writeNew(join(args.artifactDirectory, 'transport.json'), source);
    const response = {outputBytes, transport: {...source, record_ref: ref.record_ref}, usage};
    if (failure) { failure.response = response; failure.record = response.transport; failure.outputBytes = outputBytes; throw failure; }
    return response;
  };
}
