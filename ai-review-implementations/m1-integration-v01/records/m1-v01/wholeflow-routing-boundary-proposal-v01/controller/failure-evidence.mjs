import assert from 'node:assert/strict';
import {join,resolve,sep,dirname} from 'node:path';
import {readArtifact,readPath,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {readPromptTraceSummary} from '../../wholeflow-prompt-overlay-v03/index.mjs';
import {auditConversation} from '../../wholeflow-conversation-audit-proposal-v03/audit.mjs';

// Only explicit provider overload and a terminal transport timeout are recoverable.
// Unknown transport errors, partial output, uncertain dispatch and cleanup failures
// remain blocking. This reader grants no authority and never changes the old trial.
export function inspectTerminalFailure({transportRef,trace,roots,runtimeSelection}){
 const refs=[],read=ref=>{const value=JSON.parse(readArtifact(ref,{roots}));refs.push(ref);return value;};
 const wire=read(transportRef),source=read(wire.source_transport_record),mode=wire.execution_mode;
 assert.ok(['live','simulation'].includes(mode));assert.equal(wire.schema_version,'N05-TRANSPORT-0.1');
 assert.equal(wire.kind,mode==='live'?'codex_app_server_transport':'synthetic_app_server_transport');
 assert.equal(wire.status,'failed');assert.equal(wire.runner_invoked,true);assert.equal(wire.record_persisted,true);
 assert.deepEqual(wire.persistence_errors,[]);assert.equal(wire.automatic_retries,0);
 assert.equal(wire.output_present,false);assert.equal(wire.output_persisted,false);assert.equal(wire.output_sha256,null);
 assert.equal(wire.start_uncertain,false);assert.equal(wire.turn_start_dispatch_count,1);assert.equal(wire.turn_start_acknowledged_count,1);
 assert.equal(wire.actual_model_calls,mode==='live'?1:0);assert.equal(wire.simulated_model_calls,mode==='simulation'?1:0);
 assert.equal(source.kind,wire.kind);assert.equal(source.status,'failed');assert.equal(source.automatic_retries,0);
 assert.equal(source.start_uncertain,false);assert.equal(source.turn_start_dispatch_count,1);assert.equal(source.turn_start_acknowledged_count,1);
 assert.equal(source.record_persisted,true);assert.deepEqual(source.persistence_errors,[]);
 assert.equal(source.output_present,false);assert.equal(source.output_persisted,false);assert.equal(source.output_sha256,null);
 assert.deepEqual(source.tool_events,[],'Tool side effects are outside independent failure recovery');
 for(const key of ['status','kind','spawn_count','turn_start_dispatch_count','turn_start_acknowledged_count','error','owned_process'])assert.deepEqual(source[key],wire.source_transport_observation?.[key]);
 assert.equal(source.error,wire.error?.message,'Error must be bound to the original provider receipt');
 assert.deepEqual(wire.runner_error,wire.error,'Only the original terminal runner failure is recoverable');
 let errorClass;
 if(wire.error.code==='TRANSPORT_ERROR'&&source.warnings?.some(w=>w.error?.codexErrorInfo==='serverOverloaded'&&w.error.message===source.error&&w.willRetry===false)){
  assert.equal(source.terminal_event_observed,true);errorClass='provider_capacity';
 }else if(wire.error.code==='TIMEOUT')errorClass='transport_timeout';
 else throw new Error('Unrecognized terminal transport failure');
 if(mode==='live'){
  assert.equal(source.spawn_count,1);
  for(const key of ['spawn_observed','exit_observed','close_observed'])assert.equal(source.owned_process?.[key],true,'Owned process not closed: '+key);
  assert.deepEqual(wire.owned_process,source.owned_process);
  assert.equal(wire.runtime_observation?.isolation?.cleanup_status,'passed');assert.equal(wire.runtime_observation?.isolation?.source_auth_unchanged,true);
  if(runtimeSelection)assert.deepEqual(wire.runtime_observation.runtime,runtimeSelection);
  assert.equal(resolve(wire.source_transport_record.record_ref),resolve(dirname(transportRef.record_ref),'app-server','transport.json'));
 }else assert.equal(source.spawn_count,0,'Local fixture must not spawn a model runtime');
 if(trace){
  const bytes=ref=>{refs.push(ref);return readArtifact(ref,{roots});},input=bytes(trace.input),instructions=bytes(trace.full_instructions);
  assert.equal(wire.input_sha256,sha256(input));assert.equal(wire.received_input_sha256,sha256(input));assert.equal(wire.instructions_sha256,sha256(instructions));
  const wrapper=Buffer.concat([Buffer.from('INPUT_SHA256='+sha256(input)+'\n\n'),input]);assert.equal(wire.wrapper_input_sha256,sha256(wrapper));
  const exactFile=(path,expected)=>{const found=readPath(path,{roots});refs.push(found.descriptor);assert.deepEqual(found.bytes,expected);};
  exactFile(join(dirname(transportRef.record_ref),'model-input.raw.json'),input);
  exactFile(join(dirname(transportRef.record_ref),'instructions.txt'),instructions);
  exactFile(join(dirname(transportRef.record_ref),'request-wrapper.raw.txt'),wrapper);
  if(mode==='live'){
   const app=dirname(wire.source_transport_record.record_ref);
   exactFile(join(app,'instructions.txt'),instructions);exactFile(join(app,'input.raw.json'),wrapper);
   const invocation=readPath(join(app,'invocation.json'),{roots});refs.push(invocation.descriptor);const inv=JSON.parse(invocation.bytes);
   assert.equal(inv.instructions_sha256,sha256(instructions));assert.equal(inv.input_sha256,sha256(wrapper));assert.equal(inv.automatic_retries,0);
   const stdin=readPath(join(app,'stdin.raw.jsonl'),{roots});refs.push(stdin.descriptor);
   const events=stdin.bytes.toString('utf8').trim().split(/\r?\n/).map(JSON.parse),turns=events.filter(e=>e.method==='turn/start'),threads=events.filter(e=>e.method==='thread/start');
   assert.equal(turns.length,1);assert.equal(threads.length,1);assert.equal(threads[0].params.baseInstructions,instructions.toString('utf8'));
   assert.deepEqual(turns[0].params.input,[{type:'text',text:wrapper.toString('utf8'),text_elements:[]}]);
  }
 }
 for(const ref of refs)readArtifact(ref,{roots});
 return {status:'verified_recoverable_failure',error_class:errorClass,transport:transportRef,
  actual_model_calls:wire.actual_model_calls,simulated_model_calls:wire.simulated_model_calls,
  owned_process_closed:mode==='live'?true:'not_applicable_local_fixture',descendant_tree_independently_verified:false,consumed_refs:refs};
}

export function inspectFailedSlot({slot,diagnosticRef,roots,executionDirectory,runtimeSelection}){
 const consumed=[],read=ref=>{assert.ok(ref,'Required failure evidence missing');const value=JSON.parse(readArtifact(ref,{roots}));consumed.push(ref);return value;};
 const d=read(diagnosticRef);assert.deepEqual(d.slot,{slot_id:slot.slot_id,case_id:slot.case_id,repeat:slot.repeat,arm:slot.arm});
 assert.ok(resolve(diagnosticRef.record_ref).startsWith(resolve(executionDirectory,'records')+sep));
 const c=read(d.conversation),factory=read(d.transport_summary);
 assert.equal(c.schema_version,'M1-CONVERSATION-0.2');assert.equal(c.arm,slot.arm);assert.equal(c.protocol_error,null);
 assert.equal(c.automatic_retries,0);assert.equal(c.user_final,'not_run');assert.equal(c.approval_expanded,false);
 assert.ok(resolve(d.conversation.record_ref).startsWith(resolve(executionDirectory,slot.slot_id,'conversation')+sep));
 assert.equal(read(c.ledger_ref).case_id,slot.case_id);assert.equal(factory.execution_mode,c.execution_mode);
 assert.deepEqual(d.original_factory_rows,factory.roles);
 const summary=readPromptTraceSummary({ref:d.prompt_summary,roots,originalFactoryRef:d.transport_summary});consumed.push(...summary.consumed_refs);
 assert.notEqual(summary.status,'passed');assert.deepEqual(summary.summary.factory_failures,[]);
 assert.ok(factory.roles.length>0);assert.ok(factory.roles.every(r=>r.invoked===true));
 const failed=factory.roles.filter(r=>r.status!=='completed');assert.equal(failed.length,1);assert.equal(failed[0].index,factory.roles.at(-1).index,'Only a terminal role failure can be isolated');
 const audit=auditConversation({conversationRef:d.conversation,roots}).result;consumed.push(...audit.evidence);
 assert.equal(audit.status,'passed','Every attempted role and call must remain independently accountable');
 const used=new Set();let recovered;
 for(const row of audit.rows){
  if(row.status==='not_invoked'){assert.equal(row.actual_model_calls,0);assert.equal(row.simulated_model_calls,0);continue;}
  assert.equal(row.status,'verified');const matches=factory.roles.filter(r=>JSON.stringify(r.transport_record)===JSON.stringify(row.wire));assert.equal(matches.length,1);
  const role=matches[0];assert.equal(used.has(role.index),false);used.add(role.index);
  assert.equal(role.role,row.role.replace(/:\d+$/,''));assert.equal(role.arm,slot.arm);
  assert.equal(resolve(role.directory),resolve(executionDirectory,slot.slot_id,'transports','role-'+String(role.index).padStart(4,'0')+'-'+role.role));
  for(const key of ['actual_model_calls','simulated_model_calls'])assert.equal(role[key],row[key]);
  const entry=summary.summary.entries.find(e=>e.context.index===role.index);assert.ok(entry?.trace_ref);const trace=read(entry.trace_ref),input=read(trace.input);
  if(input.slot_id!==undefined)assert.equal(input.slot_id,slot.slot_id);
  if(input.request_id!==undefined)assert.equal(input.request_id,'M1-WF-'+slot.case_id);
  for(const ref of role.control_observations){const ctrl=read(ref).value;assert.equal(ctrl.status,'passed');assert.equal(ctrl.authorized,true);assert.equal(ctrl.action,'none');}
  if(role.index===failed[0].index){assert.notEqual(entry.status,'passed');recovered=inspectTerminalFailure({transportRef:row.wire,trace,roots,runtimeSelection});consumed.push(...recovered.consumed_refs);}
  else assert.equal(entry.status,'passed','All earlier roles must have complete trustworthy traces');
 }
 assert.equal(used.size,factory.roles.length);
 for(const key of ['actual_model_calls','simulated_model_calls']){assert.equal(audit[key],factory[key]);assert.equal(d[key],factory[key]);}
 for(const ref of consumed)readArtifact(ref,{roots});
 return {...recovered,slot:structuredClone(d.slot),diagnostic:diagnosticRef,conversation:d.conversation,
  actual_model_calls:audit.actual_model_calls,simulated_model_calls:audit.simulated_model_calls,consumed_refs:consumed};
}
