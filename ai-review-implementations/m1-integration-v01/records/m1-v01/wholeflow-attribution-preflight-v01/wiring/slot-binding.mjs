import assert from 'node:assert/strict';
import {inspectRoleCalls,sumRoleCalls} from '../accounting.mjs';import path from 'node:path';
import {inspectSlotBinding as prior} from '../../wholeflow-stage-evaluation-v01/wiring/slot-binding.mjs';
import {preparePrompt,inspectAttributionPolicy} from '../../wholeflow-f01-attribution-diagnostics-v01/prompt.mjs';
import {readArtifact,sha256} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {fullInstructions} from '../../wholeflow-stage-evaluation-v01/prompt-overlay/materials.mjs';
export function inspectSlotBinding(args){
 const checked=prior(args),refs=[...checked.consumed_refs];
 const bytes=ref=>{assert.ok(ref,'Required attribution evidence missing');const b=readArtifact(ref,{roots:args.roots});refs.push(ref);return b;},read=ref=>JSON.parse(bytes(ref));
 const root=path.resolve(args.executionDirectory,args.slot.slot_id,'attribution')+path.sep;
 assert.ok(path.resolve(args.attributionSummaryRef?.record_ref??'').startsWith(root),'Attribution summary belongs to another slot');
 const s=read(args.attributionSummaryRef),original=read(args.originalFactoryRef),traces=read(args.promptSummaryRef),raw=read(s.raw_summary),policy=inspectAttributionPolicy();
 refs.push(policy.policy_ref,policy.lock_ref,...policy.consumed_refs);
 assert.equal(s.schema_version,'F01-ATTRIBUTION-INTEGRATED-SUMMARY-0.1');assert.equal(s.status,'passed');
 assert.deepEqual(s.original_factory,args.originalFactoryRef);assert.deepEqual(s.prompt_summary,args.promptSummaryRef);assert.deepEqual(s.entries,raw.entries);
 for(const value of [s,raw]){assert.equal(value.actual_model_calls,sumRoleCalls(raw.entries));assert.equal(value.actual_execution_authority,false);assert.equal(value.user_final,'not_run');assert.equal(value.approval_expanded,false);assert.equal(value.R3_B,'undetermined');assert.equal(value.M1_complete,false);}
 assert.equal(raw.schema_version,'F01-ATTRIBUTION-SUMMARY-0.1');assert.equal(raw.live_wiring_installed,true);assert.deepEqual(raw.policy,policy.policy_ref);assert.deepEqual(raw.prompt_lock,policy.lock_ref);
 const roles=original.roles.filter(r=>r.invoked&&r.role.startsWith('f01_'));assert.equal(roles.length,s.entries.length);
 assert.equal(raw.status,roles.length?'passed':'unavailable');const links=[];
 for(let i=0;i<roles.length;i++){
  const role=roles[i],e=s.entries[i];assert.equal(e.status,'passed');assert.equal(e.role,role.role);assert.equal(e.turn_id,role.turn_id);assert.equal(e.error,null);assert.deepEqual(e.transport,role.transport_record);
  for(const ref of [e.record,e.prepared])assert.ok(path.resolve(ref.record_ref).startsWith(root));
  const record=read(e.record),{record:ignored,...entry}=e;assert.deepEqual(record,{...entry,user_final:'not_run',approval_expanded:false});
  const prepared=read(e.prepared),wire=read(e.transport),traceEntry=traces.entries.find(x=>x.context.index===role.index);assert.ok(traceEntry?.trace_ref);
  assert.equal(e.actual_model_calls,inspectRoleCalls(original.execution_mode,{actual_model_calls:role.actual_model_calls},wire));
  const trace=read(traceEntry.trace_ref);assert.deepEqual(trace.transport_ref,e.transport);assert.equal(trace.context.role,e.role);assert.equal(trace.status,'passed');
  assert.deepEqual(prepared.policy,policy.policy_ref);assert.deepEqual(prepared.prompt_lock,policy.lock_ref);assert.equal(prepared.role,e.role);assert.equal(prepared.actual_execution_authority,false);
  const input=bytes(trace.input),schema=read(trace.schema),system=bytes(prepared.original_system).toString('utf8');
  const replay=preparePrompt({role:e.role,request:{inputBytes:input,input_sha256:sha256(input),system,outputSchema:schema}});
  assert.equal(bytes(prepared.effective_system).toString('utf8'),replay.request.system);
  assert.equal(bytes(trace.original_system).toString('utf8'),replay.request.system);assert.equal(bytes(trace.effective_system).toString('utf8'),replay.request.system);
  const full=fullInstructions(replay.request.system,schema);assert.equal(bytes(trace.full_instructions).toString('utf8'),full);
  assert.equal(prepared.full_instructions_sha256,sha256(full));assert.equal(wire.instructions_sha256,sha256(full));
  assert.equal(prepared.input_sha256,sha256(input));assert.equal(wire.received_input_sha256,sha256(input));assert.equal(prepared.schema_sha256,sha256(JSON.stringify(schema,null,2)));
  links.push({role:role.role,turn_id:role.turn_id,original_index:role.index,prepared:e.prepared,transport:e.transport,trace:traceEntry.trace_ref});
 }
 const binding={schema_version:'F01-ATTRIBUTION-SLOT-BINDING-0.1',slot:checked.binding.slot,summary:args.attributionSummaryRef,policy:policy.policy_ref,prompt_lock:policy.lock_ref,links,actual_model_calls:sumRoleCalls(raw.entries),actual_execution_authority:false};
 if(args.expectedAttributionBinding)assert.deepEqual(args.expectedAttributionBinding,binding);
 const unique=new Map();for(const ref of refs){if(unique.has(ref.record_ref))assert.deepEqual(unique.get(ref.record_ref),ref);unique.set(ref.record_ref,ref);}
 return {...checked,attribution_binding:binding,consumed_refs:[...unique.values()]};
}
