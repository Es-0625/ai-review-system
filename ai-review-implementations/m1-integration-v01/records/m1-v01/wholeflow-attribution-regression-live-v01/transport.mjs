import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {createN05Transport} from '../wholeflow-dispatch-proposal-v01/n05.mjs';
import {readTransportEvidence} from '../wholeflow-stage-evaluation-v01/prompt-overlay/trace.mjs';
import {bytes,descriptor,hash,read,verifyPin} from './core.mjs';

export function collectWireFiles(directory){
 const found=[];if(!fs.existsSync(directory))return found;
 function visit(p){assert.equal(fs.lstatSync(p).isSymbolicLink(),false,'Linked wire evidence forbidden');if(fs.statSync(p).isDirectory()){for(const n of fs.readdirSync(p))visit(path.join(p,n));}else found.push(descriptor(p));}visit(directory);return found;
}
export function verifyRuntimeReceipt({wire,transportRef,runtimeSelection,threads}){
 verifyPin(wire.source_transport_record);const source=read(wire.source_transport_record.record_ref),owned=source.owned_process;
 assert.deepEqual(wire.owned_process,owned,'Outer and source process ownership differ');assert.equal(owned?.owner_pid,process.pid,'Transport process owner differs from this controller process');
 for(const key of ['spawn_observed','exit_observed','close_observed'])assert.equal(owned?.[key],true,'Owned process lifecycle unavailable');
 assert.ok(Number.isSafeInteger(owned.child_pid)&&owned.child_pid>0);assert.equal(source.spawn_count,1);assert.equal(source.probe_only,false);
 assert.ok(typeof source.thread_id==='string'&&source.thread_id.length);assert.ok(typeof source.turn_id==='string'&&source.turn_id.length);
 if(threads){assert.equal(threads.has(source.thread_id),false,'Context thread reused');threads.add(source.thread_id);}
 const ref=descriptor(path.join(path.dirname(transportRef.record_ref),'app-server','runtime-observation.json')),runtime=read(ref.record_ref);
 assert.equal(runtime.kind,'isolated_runtime_observation');assert.equal(runtime.probe_only,false);assert.equal(runtime.evaluation_model_calls,1);assert.equal(path.resolve(runtime.transport_record),path.resolve(wire.source_transport_record.record_ref));assert.deepEqual(runtime.runtime,runtimeSelection);
 assert.equal(runtime.isolation?.cleanup_status,'passed');assert.equal(runtime.isolation.source_auth_unchanged,true);assert.equal(runtime.isolation.refresh_credential_copied,false);assert.equal(runtime.isolation.config_copied,false);assert.equal(runtime.isolation.access_expiry_checked,true);assert.equal(runtime.isolation.permissions?.status,'passed');
 const observed=wire.runtime_observation;assert.ok(observed);const {record_ref,...body}=observed;assert.equal(path.resolve(record_ref),ref.record_ref);assert.deepEqual(body,runtime);
 return ref;
}
/** Direct generic app-server transport, with the already augmented frozen prompt. */
export function createAdapter({executionMode,runDirectory,identity,runner,runtimeSelection,gate,finalCheck,register,threads,signal}){
 const live=executionMode==='live',mode=live?'live':'simulation';
 assert.ok(live?runner===undefined:typeof runner==='function','Live runner injection forbidden; replay needs an explicit synthetic runner');
 const directory=path.join(runDirectory,'wire',identity.dispatch_id);
 const low=createN05Transport({executionMode:mode,artifactDirectory:directory,workingDirectory:runDirectory,...(!live?{runner}:{}),runtimeSelection,liveAuthorized:live,beforeDispatch:async()=>{await gate('before_dispatch',identity);return true;},finalCheck});
 return {kind:live?'live_model':'trusted_synthetic',async invoke(request){
  let response=null,failure=null,wire=null,raw=null;
  try{response=await low.invoke({...request,input_sha256:identity.input_sha256,signal,onEvent:async()=>gate('transport_event',identity)});}catch(e){response=e.response??null;failure=e;}
  // Persisted low-level original bytes/receipts are registered before any validity decision.
  const refs=[];
  if(response?.outputBytes instanceof Uint8Array)raw=Buffer.from(response.outputBytes);
  wire={schema_version:'F01-REGRESSION-WIRE-BINDING-0.1',execution_mode:executionMode,evidence_origin:live?'live_app_server':'explicit_synthetic_runner',identity:structuredClone(identity),transport_ref:response?.transport_record??null,output_sha256:raw?hash(raw):null,output_bytes:raw?.length??null,complete:false,counts:null,external_refs:refs};
  const wrapped={rawBytes:raw,wire};
  try{
   refs.push(...collectWireFiles(directory));for(const ref of refs)register(ref,identity.observation_id);
   if(failure)throw failure;assert.ok(response?.transport_record,'Transport receipt missing');verifyPin(response.transport_record);
   const expected={input:request.inputBytes,full:request.system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(request.outputSchema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n'};
   assert.equal(hash(expected.input),identity.input_sha256);assert.equal(hash(request.system),identity.system_sha256);assert.equal(hash(bytes(request.outputSchema)),identity.schema_sha256);assert.equal(hash(expected.full),identity.full_instructions_sha256);
   const audit=readTransportEvidence({transportRef:response.transport_record,context:{role:identity.role,arm:'candidate',index:1,turn_index:0,turn_id:identity.context_id},executionMode:mode,expected,roots:[runDirectory],response});
   for(const ref of audit.consumed_refs)register(ref,identity.observation_id);
   if(live)register(verifyRuntimeReceipt({wire:audit.wire,transportRef:response.transport_record,runtimeSelection,threads}),identity.observation_id);
   wire.complete=true;wire.counts={actual_model_calls:live?1:0,actual_probe_calls:0,actual_turn_start_count:live?1:0,simulated_turn_start_count:live?0:1};return wrapped;
  }catch(e){e.response=wrapped;throw e;}
 }};
}
