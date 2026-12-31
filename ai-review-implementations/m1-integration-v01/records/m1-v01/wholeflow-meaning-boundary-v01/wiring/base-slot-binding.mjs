import assert from 'node:assert/strict';
import {resolve,sep,dirname} from 'node:path';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {auditConversation} from '../../wholeflow-conversation-audit-proposal-v03/audit.mjs';
import {readPromptTraceSummary} from '../prompt-overlay/index.mjs';
import {wiringRef,WIRING} from './base-bindings.mjs';
export const SLOT='M1-WHOLEFLOW-WIRED-SLOT-0.1';
// Task5 uses the new fixed wholeflow wiring with the existing slot ownership checks.
const identity=s=>({slot_id:s.slot_id,case_id:s.case_id,repeat:s.repeat,arm:s.arm});
export function inspectSlotBinding({slot,conversationRef,originalFactoryRef,promptSummaryRef,roots,executionDirectory,expectedBinding=null}){
 const consumed=[],read=ref=>{assert.ok(ref,'Required final slot reference missing');const value=JSON.parse(readArtifact(ref,{roots}));consumed.push(ref);return value;};
 const conversation=read(conversationRef),original=read(originalFactoryRef);
 assert.equal(conversation.schema_version,'M1-CONVERSATION-0.2');assert.equal(conversation.arm,slot.arm);assert.equal(original.execution_mode,conversation.execution_mode);
 assert.ok(resolve(conversationRef.record_ref).startsWith(resolve(executionDirectory,slot.slot_id,'conversation')+sep),'Conversation is not owned by this exact planned slot');
 assert.ok(resolve(originalFactoryRef.record_ref).startsWith(resolve(executionDirectory,slot.slot_id,'transports')+sep),'Factory summary belongs to another planned slot');
 assert.ok(resolve(promptSummaryRef?.record_ref??'').startsWith(resolve(executionDirectory,slot.slot_id,'prompt-traces')+sep),'Prompt summary belongs to another planned slot');
 const ledger=read(conversation.ledger_ref);assert.equal(ledger.case_id,slot.case_id);
 const checked=readPromptTraceSummary({ref:promptSummaryRef,roots,originalFactoryRef});consumed.push(...checked.consumed_refs);
 assert.equal(checked.status,'passed','Exact final prompt summary must pass');
 const audit=auditConversation({conversationRef,roots}).result;consumed.push(...audit.evidence);assert.equal(audit.status,'passed');
 const invoked=audit.rows.filter(r=>r.status==='verified'),used=new Set(),links=[];
 for(const row of audit.rows)if(row.status==='not_invoked'){assert.equal(row.wire,null);assert.equal(row.actual_model_calls,0);assert.equal(row.simulated_model_calls,0);}
 for(const row of invoked){
  const role=row.role.replace(/:\d+$/,''),matches=original.roles.filter(r=>r.transport_record&&JSON.stringify(r.transport_record)===JSON.stringify(row.wire));
  assert.equal(matches.length,1,'Audit wire must match one original factory row');const factory=matches[0];
  assert.equal(used.has(factory.index),false,'Duplicate audit wire');used.add(factory.index);
  assert.equal(factory.role,role);assert.equal(factory.arm,slot.arm);assert.equal(factory.invoked,true);
  assert.ok(resolve(factory.directory).startsWith(resolve(executionDirectory,slot.slot_id,'transports')+sep),'Factory belongs to another planned slot');
  assert.equal(dirname(resolve(factory.transport_record.record_ref)),resolve(factory.directory),'Wire receipt belongs to another role directory');
  for(const key of ['actual_model_calls','simulated_model_calls'])assert.equal(factory[key],row[key]);
  const entry=checked.summary.entries.find(e=>e.context.index===factory.index);assert.ok(entry?.trace_ref);assert.equal(entry.status,'passed');
  assert.ok(resolve(entry.trace_ref.record_ref).startsWith(resolve(executionDirectory,slot.slot_id,'prompt-traces')+sep),'Trace belongs to another planned slot');
  // turn_index is genuinely optional for N05 and routing in the original API.
  if(factory.turn_index!==null)assert.equal(factory.turn_index,Number(row.role.split(':').at(-1)));
  const trace=read(entry.trace_ref),input=read(trace.input);
  if(input.slot_id!==undefined)assert.equal(input.slot_id,slot.slot_id);
  if(input.request_id!==undefined)assert.equal(input.request_id,'M1-WF-'+slot.case_id);
  if(input.turn_id!==undefined&&factory.turn_id!==null)assert.equal(input.turn_id,factory.turn_id,'Input belongs to a different turn');
  links.push({audit_role:row.role,context:entry.context,wire:row.wire,final_trace:entry.trace_ref});
 }
 assert.equal(used.size,original.roles.filter(r=>r.invoked).length,'Factory contains missing or extra invoked wires');
 assert.equal(original.roles.length,used.size,'Allocated but uninvoked roles cannot substitute for final traces');
 for(const key of ['actual_model_calls','simulated_model_calls'])assert.equal(audit[key],original[key]);
 const binding={schema_version:SLOT,wiring_contract:WIRING,wiring_ref:wiringRef,prompt_bindings:checked.summary.binding_ref,prompt_source_lock:checked.summary.source_lock_ref,slot:identity(slot),conversation:conversationRef,transport_summary:originalFactoryRef,prompt_summary:promptSummaryRef,execution_mode:conversation.execution_mode,links,actual_model_calls:audit.actual_model_calls,simulated_model_calls:audit.simulated_model_calls};
 if(expectedBinding)assert.deepEqual(expectedBinding,binding,'Saved slot/trace/audit binding differs');
 return {binding,audit,consumed_refs:consumed};
}
