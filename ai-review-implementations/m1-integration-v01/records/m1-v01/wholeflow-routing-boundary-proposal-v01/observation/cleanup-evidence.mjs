import assert from 'node:assert/strict';
import {resolve,join} from 'node:path';
import {readArtifact,readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

// Checks recorded owned-process/isolation observations, not an unobserved
// descendant process tree. Authored local tests do not prove live cleanup.
export function inspectOwnedCleanup({role,executionMode,roots,runtimeSelection}){
 const refs=[],read=ref=>{const value=JSON.parse(readArtifact(ref,{roots}));refs.push(ref);return value;};
 const wire=read(role.transport_record);
 assert.equal(wire.status,'completed');assert.equal(wire.execution_mode,executionMode);assert.equal(wire.automatic_retries,0);
 if(executionMode==='simulation'){
  assert.equal(wire.spawn_count,0);assert.equal(wire.actual_model_calls,0);
  return {status:'passed',scope:'simulation_no_model_process',consumed_refs:refs};
 }
 assert.equal(executionMode,'live');assert.equal(wire.spawn_count,1);
 const sourceRef=wire.source_transport_record,source=read(sourceRef);
 assert.equal(resolve(sourceRef.record_ref),resolve(role.directory,'app-server','transport.json'));
 assert.deepEqual(wire.source_transport_observation,{...source,record_ref:sourceRef.record_ref},'Wrapper/source transport receipt differs');
 assert.deepEqual(wire.owned_process,source.owned_process,'Owned process observation differs from source');
 assert.equal(source.status,'completed');assert.equal(source.spawn_count,1);assert.equal(source.automatic_retries,0);
 for(const key of ['spawn_observed','exit_observed','close_observed'])assert.equal(source.owned_process?.[key],true);
 const saved=wire.runtime_observation;assert.ok(saved?.record_ref,'Original isolated runtime observation is required');
 assert.equal(resolve(saved.record_ref),resolve(role.directory,'app-server','runtime-observation.json'));
 const runtimeRef=readPath(saved.record_ref,{roots}).descriptor,runtime=read(runtimeRef);
 assert.deepEqual(saved,{...runtime,record_ref:runtimeRef.record_ref},'Runtime cleanup original differs from wrapper');
 assert.equal(runtime.kind,'isolated_runtime_observation');assert.equal(runtime.probe_only,false);
 assert.equal(resolve(runtime.transport_record),resolve(sourceRef.record_ref));
 assert.equal(runtime.evaluation_model_calls,source.turn_start_dispatch_count);
 assert.equal(runtime.isolation?.cleanup_status,'passed');assert.equal(runtime.isolation?.source_auth_unchanged,true);
 if(runtimeSelection)assert.deepEqual(runtime.runtime,runtimeSelection);
 for(const ref of refs)readArtifact(ref,{roots});
 return {status:'passed',scope:'owned_process_and_isolated_home_only',descendant_tree_verified:source.owned_process.descendant_tree_verified===true,consumed_refs:refs};
}

export function inspectOwnedInspection({inspection,context}){
 assert.equal(inspection.schema_version,'M1-WHOLEFLOW-INSPECTION-0.1');assert.equal(inspection.status,'passed');
 assert.deepEqual(inspection.binding,{plan:context.plan,permission:context.permission,source_manifest:context.source_manifest,execution_mode:context.execution_mode,subject:{slot:context.slot,conversation:context.conversation}});
 assert.equal(inspection.exit_observed,true);assert.equal(inspection.exit_code,0);assert.equal(inspection.termination_requested,false);
 assert.equal(inspection.actual_model_calls,0);assert.equal(inspection.cached_result_used,false);
 assert.ok(Number.isSafeInteger(inspection.thread_id)&&inspection.thread_id>0);
 assert.deepEqual(inspection.observations.map(o=>o.event),['worker_created','inspection_ready','inspection_result','worker_exit']);
 assert.equal(inspection.observations[0].thread_id,inspection.thread_id);assert.equal(inspection.observations[2].status,'passed');assert.equal(inspection.observations[3].code,0);
 for(let i=0;i<inspection.observations.length;i++){const v=inspection.observations[i].elapsed_ms;assert.ok(Number.isFinite(v)&&v>=0);if(i)assert.ok(v>=inspection.observations[i-1].elapsed_ms);}
 return {status:'passed',scope:'owned_inspection_worker'};
}

export function inspectChronologicalRoles({factory,binding,expected}){
 assert.deepEqual(factory.roles.map(r=>r.index),Array.from({length:factory.roles.length},(_,i)=>i+1),'Original factory order must be consecutive');
 assert.deepEqual(binding.links.toSorted((a,b)=>a.context.index-b.context.index).map(x=>x.audit_role),expected,'Actual transport order must match conversation replay');
}
