import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';

const validRef = ref => ref && typeof ref.record_ref === 'string' && path.isAbsolute(ref.record_ref) && /^[a-f0-9]{64}$/u.test(ref.sha256) && Number.isSafeInteger(ref.bytes) && ref.bytes >= 0;
const sameRef = (a, b) => validRef(a) && validRef(b) && ['record_ref', 'sha256', 'bytes'].every(key => a[key] === b[key]);
function requireBinding(condition, code) {
  if (!condition) throw Object.assign(new Error(code), {binding_code: code});
}

// Baseline model inputs do not contain a repeat/slot identity. Ownership is
// instead established by saved conversation -> outcome -> bridge -> factory
// role -> real wire references, using the same exact slot directories as the
// Task3 slot reader. Historical prompts are not replayed under a newer policy.
export function inspectBaselineExecutionBinding({slot, checkpointIds, inputRef, outputRef, executionBinding}) {
  try {
    const binding = executionBinding;
    requireBinding(binding && typeof binding.execution_directory === 'string' && path.isAbsolute(binding.execution_directory) &&
      [binding.conversation_ref, binding.factory_ref, binding.outcome_ref].every(validRef), 'baseline_execution_binding_missing');
    const consumed = [];
    const read = ref => {
      requireBinding(validRef(ref), 'baseline_execution_artifact_invalid');
      const raw = fs.readFileSync(ref.record_ref);
      requireBinding(raw.length === ref.bytes && crypto.createHash('sha256').update(raw).digest('hex') === ref.sha256, 'baseline_execution_artifact_invalid');
      consumed.push(structuredClone(ref));
      return JSON.parse(raw);
    };
    const directory = fs.realpathSync(binding.execution_directory);
    const conversationRoot = path.resolve(directory, slot.slot_id, 'conversation');
    const transportRoot = path.resolve(directory, slot.slot_id, 'transports');
    const owned = (ref, owner) => {
      requireBinding(validRef(ref) && fs.realpathSync(ref.record_ref).startsWith(path.resolve(owner) + path.sep), 'baseline_slot_ownership_mismatch');
    };
    const conversation = read(binding.conversation_ref), factory = read(binding.factory_ref);
    // Check ownership before opening caller-selected outcome/role descendants.
    // A relabeled slot cannot change the stored records' actual ownership.
    owned(binding.conversation_ref, conversationRoot); owned(binding.factory_ref, transportRoot);
    requireBinding(conversation.schema_version === 'M1-CONVERSATION-0.2' && conversation.arm === 'baseline' && slot.arm === 'baseline' &&
      factory.schema_version === 'M1-WHOLEFLOW-TRANSPORT-FACTORY-0.1' && factory.execution_mode === conversation.execution_mode,
    'baseline_execution_context_mismatch');
    owned(conversation.ledger_ref, conversationRoot); owned(conversation.schedule_ref, conversationRoot);
    const ledger = read(conversation.ledger_ref), schedule = read(conversation.schedule_ref), caseData = read(slot.case_ref);
    requireBinding(ledger.case_id === slot.case_id && caseData.case_id === slot.case_id && isDeepStrictEqual(ledger, caseData.ledger) &&
      isDeepStrictEqual(schedule, caseData.schedule), 'baseline_case_binding_mismatch');
    requireBinding(Array.isArray(conversation.turns), 'baseline_execution_context_mismatch');
    const turns = conversation.turns.map((turn, index) => ({turn, index})).filter(row => sameRef(row.turn.outcome_ref, binding.outcome_ref));
    requireBinding(turns.length === 1, 'baseline_outcome_not_in_saved_conversation');
    const {turn, index} = turns[0];
    requireBinding(isDeepStrictEqual(turn.checkpoint_ids, checkpointIds), 'baseline_checkpoint_binding_mismatch');
    owned(binding.outcome_ref, conversationRoot); owned(inputRef, conversationRoot); owned(outputRef, conversationRoot);
    const outcome = read(binding.outcome_ref);
    requireBinding(outcome.schema_version === 'M1-BASELINE-OUTCOME-0.3' && outcome.execution_mode === conversation.execution_mode &&
      sameRef(outcome.input_ref, inputRef) && sameRef(outcome.raw_output_ref, outputRef), 'baseline_outcome_subject_mismatch');
    const input = read(inputRef), output = read(outputRef);
    owned(outcome.transport_ref, conversationRoot);
    const bridge = read(outcome.transport_ref);
    requireBinding(bridge.schema_version === 'M1-MODEL-TRANSPORT-BRIDGE-0.1' && bridge.transport_invoked === true && bridge.receipt_bound === true &&
      bridge.status === 'completed' && bridge.input_sha256 === inputRef.sha256 && bridge.output_sha256 === outputRef.sha256,
    'baseline_bridge_subject_mismatch');
    requireBinding(Array.isArray(factory.roles), 'baseline_execution_context_mismatch');
    const roles = factory.roles.filter(role => sameRef(role.transport_record, bridge.transport_record));
    requireBinding(roles.length === 1, 'baseline_factory_wire_ambiguous');
    const role = roles[0];
    requireBinding(role.role === 'baseline_generation' && role.arm === slot.arm && role.invoked === true && role.status === 'completed' &&
      role.turn_index === index + 1 && (role.turn_id === null || role.turn_id === input.turn_id) && Number.isSafeInteger(role.index) && role.index > 0,
    'baseline_role_context_mismatch');
    owned(role.transport_record, transportRoot);
    requireBinding(path.dirname(fs.realpathSync(role.transport_record.record_ref)) === fs.realpathSync(role.directory), 'baseline_role_directory_mismatch');
    const wire = read(role.transport_record);
    requireBinding(wire.schema_version === 'N05-TRANSPORT-0.1' && wire.execution_mode === conversation.execution_mode && wire.status === 'completed' &&
      wire.runner_invoked === true && wire.output_present === true && wire.input_sha256 === inputRef.sha256 && wire.received_input_sha256 === inputRef.sha256 &&
      wire.output_sha256 === outputRef.sha256 && output.input_sha256 === inputRef.sha256, 'baseline_wire_subject_mismatch');
    for (const key of ['actual_model_calls', 'simulated_model_calls']) requireBinding(
      Number.isSafeInteger(wire[key]) && wire[key] >= 0 && [outcome, bridge, role].every(value => value[key] === wire[key]), 'baseline_wire_accounting_mismatch');
    requireBinding(wire.actual_model_calls + wire.simulated_model_calls === 1, 'baseline_wire_accounting_mismatch');
    // Live receipts must retain their original lower-level transport result.
    // Merely claiming a slot or writing a checker label is not this evidence.
    if (wire.execution_mode === 'live') {
      owned(wire.source_transport_record, role.directory);
      const receipt = read(wire.source_transport_record);
      requireBinding(receipt.status === 'completed' && receipt.output_present === true && receipt.output_sha256 === outputRef.sha256 &&
        receipt.turn_start_dispatch_count === wire.actual_model_calls, 'baseline_source_receipt_mismatch');
    }
    return {status: 'bound', binding: {schema_version: 'M1-BASELINE-CHECKER-EXECUTION-BINDING-0.1',
      slot: Object.fromEntries(['slot_id', 'case_id', 'repeat', 'arm'].map(key => [key, slot[key]])),
      checkpoint_ids: structuredClone(turn.checkpoint_ids), turn_index: index + 1, execution_directory: directory,
      conversation_ref: binding.conversation_ref, outcome_ref: binding.outcome_ref, factory_ref: binding.factory_ref,
      transport_ref: role.transport_record, role_index: role.index, consumed_refs: consumed,
      execution_authority: false, semantic_approval: 'not_run', current_policy_replay_performed: false}};
  } catch (error) {
    return {status: 'not_evaluated', reason: error.binding_code ?? 'baseline_execution_artifact_invalid'};
  }
}
