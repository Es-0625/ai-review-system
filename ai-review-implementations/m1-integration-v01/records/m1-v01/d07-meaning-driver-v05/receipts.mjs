import assert from 'node:assert/strict';
import {join, dirname} from 'node:path';
import {readFileSync} from 'node:fs';
import {need, readRef, descriptor, sha256, strictParse, uniqueRefs} from './core.mjs';

const count = n => Number.isSafeInteger(n) && n >= 0 ? n : null;
export function accounting(response, mode, attempted) {
  if (!attempted) return {actual_model_calls: 0, simulated_model_calls: 0};
  return {actual_model_calls: mode === 'live' ? count(response?.actual_model_calls) : 0,
    simulated_model_calls: mode === 'simulation' ? count(response?.simulated_model_calls) : 0};
}

/** Receipts are inspected before a response can become valid. Unknown dispatch
 * counts remain null and are never replaced by a planned or spawned count. */
export function inspectReceipt({response, request, mode, slotDirectory, runtimeSelection}) {
  need(response?.transport_record, 'Missing transport receipt', 'RECEIPT_INVALID');
  const outer = strictParse(readRef(response.transport_record, slotDirectory));
  need(outer.schema_version === 'N05-TRANSPORT-0.1' && outer.execution_mode === mode && outer.kind === (mode === 'live' ? 'codex_app_server_transport' : 'synthetic_app_server_transport'), 'Receipt mode or transport identity mismatch', 'RECEIPT_INVALID');
  need(outer.status === 'completed' && response.status === 'completed' && outer.record_persisted === true && outer.output_persisted === true && outer.persistence_errors.length === 0, 'Receipt has incomplete transport or persistence', 'RECEIPT_INVALID');
  need(outer.input_sha256 === request.input_sha256 && outer.received_input_sha256 === request.input_sha256 && response.received_input_sha256 === request.input_sha256, 'Receipt input hash binding mismatch', 'RECEIPT_INVALID');
  need(response.outputBytes instanceof Uint8Array && outer.output_present === true && outer.output_sha256 === sha256(response.outputBytes), 'Receipt output hash mismatch', 'RECEIPT_INVALID');
  need(outer.automatic_retries === 0 && outer.spawn_count === 1 && outer.turn_start_dispatch_count === 1 && outer.turn_start_acknowledged_count === 1 && outer.start_uncertain === false, 'Unknown or invalid model call dispatch receipt', 'RECEIPT_INVALID');
  need(outer.actual_model_calls === (mode === 'live' ? 1 : 0) && response.actual_model_calls === outer.actual_model_calls && outer.simulated_model_calls === (mode === 'simulation' ? 1 : 0) && response.simulated_model_calls === outer.simulated_model_calls, 'Receipt call counts disagree', 'RECEIPT_INVALID');
  const source = strictParse(readRef(outer.source_transport_record, slotDirectory));
  const observation = {...outer.source_transport_observation}; delete observation.record_ref;
  assert.deepEqual(source, observation, 'Source transport observation differs from its exact receipt');
  need(source.status === 'completed' && source.probe_only === false && source.spawn_count === 1 && source.turn_start_dispatch_count === 1 && source.turn_start_acknowledged_count === 1 && source.automatic_retries === 0 && source.start_uncertain === false && source.terminal_event_observed === true, 'Source dispatch or completion receipt is invalid', 'RECEIPT_INVALID');
  need(source.output_sha256 === outer.output_sha256 && source.output_present === true, 'Source output hash receipt mismatch', 'RECEIPT_INVALID');
  need(typeof source.thread_id === 'string' && source.thread_id.length > 0 && typeof source.turn_id === 'string' && source.turn_id.length > 0, 'Fresh thread and turn receipts are required', 'RECEIPT_INVALID');
  need(source.effective_model === 'gpt-6.2-astra' && source.effective_effort === 'xhigh' && source.effective_service_tier === 'default', 'Effective model settings differ', 'RECEIPT_INVALID');
  need(source.tool_events?.length === 0, 'Unexpected tool use', 'RECEIPT_INVALID');
  const transportDir = dirname(response.transport_record.record_ref), rawFiles = [];
  for (const f of ['model-input.raw.json', 'request-wrapper.raw.txt', 'instructions.txt', 'output.raw.json']) rawFiles.push(descriptor(join(transportDir, f)));
  need(sha256(readFileSync(join(transportDir, 'model-input.raw.json'))) === request.input_sha256, 'Saved request hash mismatch', 'RECEIPT_INVALID');
  need(sha256(readFileSync(join(transportDir, 'request-wrapper.raw.txt'))) === outer.wrapper_input_sha256 && sha256(readFileSync(join(transportDir, 'instructions.txt'))) === outer.instructions_sha256, 'Saved instructions or wrapper hash mismatch', 'RECEIPT_INVALID');
  need(readFileSync(join(transportDir, 'output.raw.json')).equals(Buffer.from(response.outputBytes)), 'Raw output receipt mismatch', 'RECEIPT_INVALID');
  let runtimeRef = null;
  if (mode === 'live') {
    need(source.kind === 'codex_app_server_transport', 'Live source is not the owned runtime', 'RECEIPT_INVALID');
    const e = source.environment;
    need(e?.authentication?.account_present === true && e.authentication.refresh_requested === false && e.metadata_warning === false, 'Runtime environment unavailable', 'RECEIPT_INVALID');
    assert.deepEqual(e.effective, {model: 'gpt-6.2-astra', effort: 'xhigh', service_tier: 'default', provider: 'n02_openai'});
    for (const v of [e.instruction_sources, e.requested.environments, e.requested.dynamic_tools, e.requested.capability_roots]) assert.deepEqual(v, []);
    need(e.catalog.matching.some(m => (m.id === 'gpt-6.2-astra' || m.model === 'gpt-6.2-astra') && m.supported_reasoning_efforts?.some(v => v.reasoningEffort === 'xhigh')), 'Model capability receipt missing', 'RECEIPT_INVALID');
    need(e.mcp_inventory.next_cursor === null && Array.isArray(e.mcp_inventory.servers) && e.mcp_inventory.servers.every(s => s.explicitly_disabled && s.tool_count === 0 && s.resource_count === 0 && s.resource_template_count === 0), 'Runtime capabilities not isolated', 'RECEIPT_INVALID');
    need(source.owned_process?.spawn_observed === true && source.owned_process.exit_observed === true && source.owned_process.close_observed === true && Number.isSafeInteger(source.owned_process.child_pid) && source.owned_process.child_pid > 0, 'Owned process completion is unverified', 'RECEIPT_INVALID');
    need(typeof outer.runtime_observation?.record_ref === 'string', 'Missing isolated runtime receipt', 'RECEIPT_INVALID');
    runtimeRef = descriptor(outer.runtime_observation.record_ref);
    const runtime = strictParse(readRef(runtimeRef, slotDirectory)), observed = {...outer.runtime_observation}; delete observed.record_ref;
    assert.deepEqual(runtime, observed); assert.deepEqual(runtime.runtime, runtimeSelection);
    need(runtime.kind === 'isolated_runtime_observation' && runtime.probe_only === false && runtime.evaluation_model_calls === 1 && runtime.transport_record === outer.source_transport_record.record_ref, 'Runtime record is not bound to this turn', 'RECEIPT_INVALID');
    const i = runtime.isolation;
    need(i?.cleanup_status === 'passed' && i.source_auth_unchanged === true && i.refresh_credential_copied === false && i.config_copied === false && i.access_expiry_checked === true && i.permissions?.status === 'passed', 'Runtime cleanup or authentication isolation failed', 'RECEIPT_INVALID');
    const sourceDir = dirname(outer.source_transport_record.record_ref);
    for (const f of ['input.raw.json', 'instructions.txt', 'output.raw.json', 'stdin.raw.jsonl', 'stdout.raw.jsonl', 'stderr.raw.txt', 'invocation.json']) rawFiles.push(descriptor(join(sourceDir, f)));
    need(sha256(readFileSync(join(sourceDir, 'input.raw.json'))) === outer.wrapper_input_sha256 && sha256(readFileSync(join(sourceDir, 'instructions.txt'))) === outer.instructions_sha256 && sha256(readFileSync(join(sourceDir, 'output.raw.json'))) === outer.output_sha256, 'Low-level raw input/output binding mismatch', 'RECEIPT_INVALID');
    const requests = readFileSync(join(sourceDir, 'stdin.raw.jsonl'), 'utf8').split('\n').filter(Boolean).map(x => strictParse(Buffer.from(x)));
    const turns = requests.filter(r => r.method === 'turn/start'), threads = requests.filter(r => r.method === 'thread/start');
    need(turns.length === 1 && threads.length === 1 && turns[0].params.threadId === source.thread_id && threads[0].params.ephemeral === true, 'Raw dispatch does not confirm one fresh thread/turn', 'RECEIPT_INVALID');
    need(turns[0].params.input.length === 1 && turns[0].params.input[0].text === readFileSync(join(transportDir, 'request-wrapper.raw.txt'), 'utf8'), 'Raw turn input differs from frozen wrapper', 'RECEIPT_INVALID');
  } else need(source.kind === 'synthetic_app_server_fixture' && source.simulation_only === true, 'Simulation source must be explicitly synthetic', 'RECEIPT_INVALID');
  assert.deepEqual(outer.usage, response.usage, 'Usage observation differs from persisted transport');
  return {status: 'passed', thread_id: source.thread_id, turn_id: source.turn_id, outer, source,
    files: uniqueRefs([response.transport_record, outer.source_transport_record, ...(runtimeRef ? [runtimeRef] : []), ...rawFiles])};
}
