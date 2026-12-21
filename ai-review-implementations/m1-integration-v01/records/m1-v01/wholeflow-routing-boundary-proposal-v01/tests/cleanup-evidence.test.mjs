import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,writeFileSync,renameSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,jsonBytes,readPath,readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectOwnedCleanup,inspectOwnedInspection,inspectChronologicalRoles} from '../observation/cleanup-evidence.mjs';

let sequence=0;
function fixture(){
 const dir=join(process.env.M1_ROUTING_PROOF??resolve(import.meta.dirname,'../proof'),'authored-cleanup-'+(++sequence)),store=new ArtifactStore(dir),roots=[dir];
 const role={directory:join(dir,'role-0001-answer_routing')};mkdirSync(join(role.directory,'app-server'),{recursive:true});
 const sourceFile=join(role.directory,'app-server','transport.json'),runtimeFile=join(role.directory,'app-server','runtime-observation.json');
 const owned={owner_pid:1,child_pid:2,spawn_observed:true,exit_observed:true,close_observed:true,exit_code:0,exit_signal:null,descendant_tree_verified:false};
 const source={status:'completed',spawn_count:1,automatic_retries:0,turn_start_dispatch_count:1,owned_process:owned};writeFileSync(sourceFile,jsonBytes(source),{flag:'wx'});
 const sourceRef=readPath(sourceFile,{roots}).descriptor;
 const runtime={kind:'isolated_runtime_observation',probe_only:false,transport_record:sourceFile,evaluation_model_calls:1,runtime:{synthetic:true},isolation:{cleanup_status:'passed',source_auth_unchanged:true}};writeFileSync(runtimeFile,jsonBytes(runtime),{flag:'wx'});
 const wire={status:'completed',execution_mode:'live',automatic_retries:0,spawn_count:1,owned_process:owned,source_transport_record:sourceRef,source_transport_observation:{...source,record_ref:sourceFile},runtime_observation:{...runtime,record_ref:runtimeFile}};
 const inspect=()=>{role.transport_record=store.append('authored-wire',wire);return inspectOwnedCleanup({role,executionMode:'live',roots,runtimeSelection:{synthetic:true}});};
 return {dir,store,roots,sourceFile,runtimeFile,source,runtime,wire,inspect};
}

test('T19 live-shaped authored cleanup binds original source process and runtime files without real dispatch',()=>{
 const f=fixture(),r=f.inspect();assert.equal(r.status,'passed');assert.equal(r.descendant_tree_verified,false);assert.equal(r.consumed_refs.length,3);
 writeFileSync(f.runtimeFile,jsonBytes({...f.runtime,isolation:{cleanup_status:'failed',source_auth_unchanged:true}}));
 assert.throws(()=>r.consumed_refs.forEach(ref=>readArtifact(ref,{roots:f.roots})),/mismatch/);assert.throws(f.inspect,/differs/);
});
for(const name of ['missing original','source exit differs','source ownership differs','runtime copied from another role'])test('T19 authored cleanup rejects '+name,()=>{
 const f=fixture();
 if(name==='missing original')renameSync(f.runtimeFile,f.runtimeFile+'.preserved');
 if(name==='source exit differs')f.wire.owned_process={...f.wire.owned_process,exit_observed:false};
 if(name==='source ownership differs')f.wire.owned_process={...f.wire.owned_process,child_pid:999};
 if(name==='runtime copied from another role')f.wire.runtime_observation.record_ref=f.store.append('other-runtime',f.runtime).record_ref;
 assert.throws(f.inspect);
});
test('T19 Worker record is bound to inspected plan/source/slot and owned event sequence',()=>{
 const context={plan:{id:1},permission:{id:2},source_manifest:{id:3},execution_mode:'simulation',slot:{slot_id:'LOCAL'},conversation:{id:4}},binding={plan:context.plan,permission:context.permission,source_manifest:context.source_manifest,execution_mode:'simulation',subject:{slot:context.slot,conversation:context.conversation}};
 const inspection={schema_version:'M1-WHOLEFLOW-INSPECTION-0.1',status:'passed',binding,thread_id:1,exit_observed:true,exit_code:0,termination_requested:false,actual_model_calls:0,cached_result_used:false,
  observations:[{event:'worker_created',thread_id:1,elapsed_ms:0},{event:'inspection_ready',elapsed_ms:1},{event:'inspection_result',status:'passed',elapsed_ms:2},{event:'worker_exit',code:0,elapsed_ms:3}]};
 assert.equal(inspectOwnedInspection({inspection,context}).status,'passed');
 for(const change of [v=>v.binding.subject.conversation={id:9},v=>v.binding.source_manifest={id:9},v=>v.observations.reverse(),v=>v.observations.pop(),v=>v.thread_id=2]){const altered=structuredClone(inspection);change(altered);assert.throws(()=>inspectOwnedInspection({inspection:altered,context}));}
});

test('T18 T19 actual call order cannot reorder product/meaning/routing while preserving cardinality',()=>{
 const expected=['f01_generation:1','f01_meaning:1','answer_routing:1','f01_generation:2','f01_meaning:2','answer_routing:2'],factory={roles:expected.map((r,i)=>({index:i+1}))},binding={links:expected.map((r,i)=>({context:{index:i+1},audit_role:r}))};
 inspectChronologicalRoles({factory,binding,expected});
 const altered=structuredClone(binding);[altered.links[0].context.index,altered.links[3].context.index]=[4,1];
 assert.throws(()=>inspectChronologicalRoles({factory,binding:altered,expected}),/transport order/);
 const reordered=structuredClone(factory);[reordered.roles[0],reordered.roles[3]]=[reordered.roles[3],reordered.roles[0]];
 assert.throws(()=>inspectChronologicalRoles({factory:reordered,binding,expected}),/factory order/);
});
