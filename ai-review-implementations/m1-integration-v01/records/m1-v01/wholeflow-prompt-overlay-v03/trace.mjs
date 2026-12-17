import assert from 'node:assert/strict';
import {join,dirname,resolve} from 'node:path';
import {readArtifact,readPath,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectPromptBindings,uniqueRefs,validateContext,deriveSummaryStatus} from './contract.mjs';
import {fullInstructions,freeze,marker} from './materials.mjs';

const equalRef=(actual,expected)=>assert.deepEqual(actual,expected,'Exact receipt/trace link mismatch');
const count=n=>n===null||Number.isSafeInteger(n)&&n>=0;
const exact=(object,keys)=>assert.deepEqual(Object.keys(object).sort(),[...keys].sort(),'Trace schema fields mismatch');
const contextKeys=['role','arm','index','turn_index','turn_id'];
const traceKeys=['schema_version','context','execution_mode','binding_ref','source_lock_ref','status','overlay_applied','original_system','effective_system','full_instructions','schema','input','transport_ref','actual_model_calls','simulated_model_calls','saved_wire','verification_error','automatic_retries','caller_package_semantics'];
function collector(roots){const refs=[];return {refs,get(ref){const b=readArtifact(ref,{roots});refs.push(ref);return b;},path(path){const {bytes,descriptor}=readPath(path,{roots});refs.push(descriptor);return {bytes,descriptor};}};}
function expectedPackage(trace,c,inspection){
 const system=c.get(trace.original_system).toString('utf8'),effective=c.get(trace.effective_system).toString('utf8'),full=c.get(trace.full_instructions).toString('utf8'),schemaText=c.get(trace.schema).toString('utf8'),input=c.get(trace.input);
 const schema=JSON.parse(schemaText);assert.equal(JSON.stringify(schema,null,2),schemaText);
 const binding=inspection.bindings.roles[trace.context.role];assert.equal(trace.overlay_applied,!!binding);
 assert.equal(effective,binding?system+'\n\n'+inspection.block:system);assert.equal(full,fullInstructions(effective,schema));
 if(binding){assert.equal(sha256(system),binding.original_system_sha256);assert.equal(sha256(schemaText),binding.schema_sha256);assert.equal(sha256(effective),binding.effective_system_sha256);assert.equal(sha256(full),binding.full_instructions_sha256);assert.equal(effective.split(marker).length-1,1);}
 return {input,system,effective,full,schema:schemaText};
}

// Failure artifacts remain evidence even when their content cannot support a
// successful dispatch. Capture their exact present bytes for later rereads.
export function collectFailedTransportEvidence({transportRef,roots}){
 const c=collector(roots),saved={},issues=[];let wire;
 try{wire=JSON.parse(c.get(transportRef));}catch(error){return {saved_wire:saved,issues:[error.message]};}
 const directory=dirname(transportRef.record_ref);
 const save=(key,path)=>{try{saved[key]=c.path(path).descriptor;}catch(error){issues.push(error.message);}};
 if(wire.received_input_sha256)save('input',join(directory,'model-input.raw.json'));
 if(wire.wrapper_input_sha256)save('wrapper',join(directory,'request-wrapper.raw.txt'));
 if(wire.instructions_sha256)save('instructions',join(directory,'instructions.txt'));
 if(wire.output_persisted)save('output',join(directory,'output.raw.json'));
 if(wire.source_transport_record){
  try{c.get(wire.source_transport_record);saved.source=wire.source_transport_record;}catch(error){issues.push(error.message);}
  const app=join(directory,'app-server');
  if(wire.execution_mode==='live'&&['transport.json','transport-cancelled-after-write.json'].some(name=>resolve(wire.source_transport_record.record_ref)===resolve(app,name))){
   for(const [key,name] of [['app_instructions','instructions.txt'],['app_input','input.raw.json'],['app_output','output.raw.json'],['app_invocation','invocation.json'],['app_stdin','stdin.raw.jsonl']])save(key,join(app,name));
  }
 }
 return {saved_wire:saved,issues};
}

/** Read only: exact known files, no directory search or recursive descriptor graph. */
export function readTransportEvidence({transportRef,context,executionMode,expected,roots,response=null}){
 validateContext(context);assert.ok(['simulation','live'].includes(executionMode));
 const c=collector(roots),saved={};
 try{
  const wire=JSON.parse(c.get(transportRef)),directory=dirname(transportRef.record_ref);
  assert.ok(['transport.json','transport-cancelled-after-write.json'].some(n=>resolve(transportRef.record_ref)===resolve(directory,n)),'Unexpected wire receipt filename');
  assert.equal(wire.schema_version,'N05-TRANSPORT-0.1');assert.equal(wire.execution_mode,executionMode);assert.equal(wire.kind,executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport');
  assert.equal(wire.automatic_retries,0);assert.equal(wire.status,'completed');assert.equal(wire.record_persisted,true);assert.equal(wire.output_persisted,true);assert.equal(wire.output_present,true);
  assert.equal(wire.runner_invoked,true);assert.equal(wire.turn_start_dispatch_count,1);assert.equal(wire.turn_start_acknowledged_count,1);assert.equal(wire.start_uncertain,false);
  assert.equal(wire.actual_model_calls,executionMode==='live'?1:0);assert.equal(wire.simulated_model_calls,executionMode==='simulation'?1:0);
  assert.equal(wire.input_sha256,sha256(expected.input));assert.equal(wire.received_input_sha256,sha256(expected.input));assert.equal(wire.instructions_sha256,sha256(expected.full));
  const file=(key,name)=>{const found=c.path(join(directory,name));saved[key]=found.descriptor;return found.bytes;};
  assert.deepEqual(file('input','model-input.raw.json'),expected.input);
  const wrapper=Buffer.concat([Buffer.from('INPUT_SHA256='+sha256(expected.input)+'\n\n'),expected.input]);
  assert.deepEqual(file('wrapper','request-wrapper.raw.txt'),wrapper);assert.equal(wire.wrapper_input_sha256,sha256(wrapper));
  assert.equal(file('instructions','instructions.txt').toString('utf8'),expected.full);
  const output=file('output','output.raw.json');assert.equal(wire.output_sha256,sha256(output));
  const source=JSON.parse(c.get(wire.source_transport_record));saved.source=wire.source_transport_record;
  for(const key of ['status','kind','spawn_count','turn_start_dispatch_count','turn_start_acknowledged_count'])assert.equal(source[key],wire.source_transport_observation?.[key],'Source receipt observation mismatch: '+key);
  assert.equal(source.status,'completed');assert.equal(source.turn_start_dispatch_count,1);assert.equal(source.turn_start_acknowledged_count,1);assert.equal(source.spawn_count,wire.spawn_count);
  if(wire.source_transport_observation?.record_ref)assert.equal(resolve(wire.source_transport_observation.record_ref),resolve(wire.source_transport_record.record_ref));
  else assert.equal(resolve(wire.source_transport_record.record_ref),resolve(directory,'source-transport.json'));
  if(response){assert.equal(response.status,wire.status);assert.equal(response.transport,wire.kind);assert.equal(response.received_input_sha256,wire.received_input_sha256);assert.equal(response.actual_model_calls,wire.actual_model_calls);assert.equal(response.simulated_model_calls,wire.simulated_model_calls);equalRef(response.transport_record,transportRef);assert.deepEqual(Buffer.from(response.outputBytes),output);}
  if(executionMode==='live'){
   assert.equal(resolve(wire.source_transport_record.record_ref),resolve(directory,'app-server','transport.json'),'Live source receipt must be the actual linked app-server receipt');
   assert.equal(source.kind,'codex_app_server_transport');assert.equal(source.automatic_retries,0);assert.equal(source.output_sha256,sha256(output));assert.equal(source.output_persisted,true);assert.equal(source.record_persisted,true);
   assert.equal(source.spawn_count,1);assert.equal(source.start_uncertain,false);
   const app=(key,name)=>{const found=c.path(join(dirname(wire.source_transport_record.record_ref),name));saved[key]=found.descriptor;return found.bytes;};
   assert.equal(app('app_instructions','instructions.txt').toString('utf8'),expected.full);assert.deepEqual(app('app_input','input.raw.json'),wrapper);assert.deepEqual(app('app_output','output.raw.json'),output);
   const invocation=JSON.parse(app('app_invocation','invocation.json'));assert.equal(invocation.instructions_sha256,sha256(expected.full));assert.equal(invocation.input_sha256,sha256(wrapper));assert.equal(invocation.automatic_retries,0);
   const stdin=app('app_stdin','stdin.raw.jsonl').toString('utf8').trim().split(/\r?\n/).map(line=>JSON.parse(line));
   const threads=stdin.filter(r=>r.method==='thread/start'),turns=stdin.filter(r=>r.method==='turn/start');assert.equal(threads.length,1);assert.equal(turns.length,1);
   assert.equal(threads[0].params.baseInstructions,expected.full);assert.deepEqual(turns[0].params.input,[{type:'text',text:wrapper.toString('utf8'),text_elements:[]}]);
   if(source.environment?.requested)assert.equal(source.environment.requested.instructions_sha256,sha256(expected.full));
  }
  return {status:'passed',wire,saved_wire:saved,consumed_refs:uniqueRefs(c.refs)};
 }catch(error){error.consumed_refs=uniqueRefs(c.refs);error.saved_wire=saved;throw error;}
}

export function readPromptTrace({ref,roots,expectedContext=null,expectedTransportRef=undefined}){
 const inspection=inspectPromptBindings(),c=collector(roots),trace=JSON.parse(c.get(ref));exact(trace,traceKeys);exact(trace.context,contextKeys);validateContext(trace.context);
 assert.equal(trace.schema_version,'M1-PROMPT-OVERLAY-TRACE-0.1');assert.ok(['passed','failed','unavailable'].includes(trace.status));assert.ok(['simulation','live'].includes(trace.execution_mode));
 assert.equal(trace.automatic_retries,0);assert.equal(trace.caller_package_semantics,'caller_original_not_effective_wire');equalRef(trace.binding_ref,inspection.bindingRef);equalRef(trace.source_lock_ref,inspection.sourceLockRef);
 if(expectedContext)assert.deepEqual(trace.context,expectedContext);if(expectedTransportRef!==undefined)equalRef(trace.transport_ref,expectedTransportRef);
 assert.ok(count(trace.actual_model_calls)&&count(trace.simulated_model_calls));
 const stageKeys=['original_system','effective_system','full_instructions','schema','input'];let expected=null;
 if(stageKeys.every(k=>trace[k]!==null))expected=expectedPackage(trace,c,inspection);else{assert.ok(stageKeys.every(k=>trace[k]===null));assert.notEqual(trace.status,'passed');}
 let audit=null;
 if(trace.transport_ref){
  const wire=JSON.parse(c.get(trace.transport_ref));assert.equal(wire.actual_model_calls,trace.actual_model_calls);assert.equal(wire.simulated_model_calls,trace.simulated_model_calls);assert.equal(wire.execution_mode,trace.execution_mode);
  if(expected){try{audit=readTransportEvidence({transportRef:trace.transport_ref,context:trace.context,executionMode:trace.execution_mode,expected,roots});c.refs.push(...audit.consumed_refs);}
   catch(error){c.refs.push(...(error.consumed_refs??[]));if(trace.status==='passed')throw error;}}
 }else assert.notEqual(trace.status,'passed');
 if(trace.saved_wire){for(const reference of Object.values(trace.saved_wire))c.get(reference);}
 if(trace.status==='passed'){assert.ok(audit);assert.equal(trace.verification_error,null);assert.deepEqual(trace.saved_wire,audit.saved_wire);}
 else{assert.ok(trace.verification_error&&typeof trace.verification_error.message==='string');assert.ok(['failed','unavailable'].includes(trace.verification_error.status));}
 // Current source recheck and consumed refs are part of the returned barrier closure.
 const final=inspectPromptBindings();assert.deepEqual(final.bindingRef,inspection.bindingRef);
 return freeze({status:trace.status,trace,consumed_refs:uniqueRefs([...inspection.consumed_refs,...c.refs,...final.consumed_refs])});
}

export function readPromptTraceSummary({ref,roots,originalFactoryRef}){
 const inspection=inspectPromptBindings(),c=collector(roots),summary=JSON.parse(c.get(ref));
 exact(summary,['schema_version','binding_ref','source_lock_ref','original_factory_ref','execution_mode','entries','factory_failures','actual_model_calls','simulated_model_calls','status','automatic_retries','integration_complete','user_final','approval_expanded']);
 assert.equal(summary.schema_version,'M1-PROMPT-OVERLAY-SUMMARY-0.1');equalRef(summary.binding_ref,inspection.bindingRef);equalRef(summary.source_lock_ref,inspection.sourceLockRef);equalRef(summary.original_factory_ref,originalFactoryRef);
 assert.equal(summary.automatic_retries,0);assert.equal(summary.integration_complete,false);assert.equal(summary.user_final,'not_run');assert.equal(summary.approval_expanded,false);
 const original=JSON.parse(c.get(originalFactoryRef));assert.equal(original.schema_version,'M1-WHOLEFLOW-TRANSPORT-FACTORY-0.1');assert.equal(original.execution_mode,summary.execution_mode);assert.equal(original.user_final,'not_run');assert.equal(original.approval_expanded,false);
 assert.equal(summary.actual_model_calls,original.actual_model_calls);assert.equal(summary.simulated_model_calls,original.simulated_model_calls);
 assert.ok(Array.isArray(summary.entries)&&Array.isArray(summary.factory_failures));assert.equal(summary.entries.length,original.roles.length);
 const originalRows=[...original.roles].sort((a,b)=>a.index-b.index),seen=new Set(),states=[];
 for(let i=0;i<originalRows.length;i++){
  const row=originalRows[i],entry=summary.entries[i];exact(entry,['context','status','trace_ref']);validateContext(entry.context);assert.equal(seen.has(entry.context.index),false);seen.add(entry.context.index);
  const ctx=Object.fromEntries(contextKeys.map(k=>[k,row[k]]));assert.deepEqual(entry.context,ctx);
  for(const control of row.control_observations){const value=JSON.parse(c.get(control));assert.deepEqual(value.context,ctx);}
  if(row.transport_record)c.get(row.transport_record);
  if(entry.trace_ref){const checked=readPromptTrace({ref:entry.trace_ref,roots,expectedContext:ctx,expectedTransportRef:row.transport_record});c.refs.push(...checked.consumed_refs);assert.equal(checked.trace.actual_model_calls,row.actual_model_calls);assert.equal(checked.trace.simulated_model_calls,row.simulated_model_calls);assert.equal(entry.status,checked.status);if(entry.status==='passed')assert.equal(row.status,'completed');}
  else{assert.equal(entry.status,'not_run');assert.equal(row.invoked,false);assert.equal(row.status,'not_run');assert.equal(row.transport_record,null);}
  states.push(entry.status);
 }
 for(const failure of summary.factory_failures)assert.ok(failure&&typeof failure.message==='string');
 const status=deriveSummaryStatus(states,summary.factory_failures);assert.equal(summary.status,status);
 return freeze({status,summary,consumed_refs:uniqueRefs([...inspection.consumed_refs,...c.refs,...inspectPromptBindings().consumed_refs])});
}
