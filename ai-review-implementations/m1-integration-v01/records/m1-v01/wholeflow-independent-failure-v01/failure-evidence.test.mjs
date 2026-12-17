import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readPath,jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectTerminalFailure,inspectFailedSlot} from './failure-evidence.mjs';
import {failureDecision} from './policy.mjs';
const proof=process.env.M1_OBSERVATION_PROOF;assert.ok(proof);
const local=join(proof,'terminal-fixtures');mkdirSync(local,{recursive:true});
function terminal({mode='simulation',change=()=>{}}={}){
 const dir=mkdtempSync(join(local,'case-')),roots=[dir],store=new ArtifactStore(join(dir,'records'));
 const message='Selected model is at capacity. Please try a different model.';
 const source={kind:mode==='live'?'codex_app_server_transport':'synthetic_app_server_transport',status:'failed',automatic_retries:0,
  spawn_count:mode==='live'?1:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false,
  record_persisted:true,persistence_errors:[],output_present:false,output_persisted:false,output_sha256:null,tool_events:[],
  error:message,terminal_event_observed:true,warnings:[{error:{message,codexErrorInfo:'serverOverloaded'},willRetry:false}],
  ...(mode==='live'?{owned_process:{spawn_observed:true,exit_observed:true,close_observed:true,descendant_tree_verified:false}}:{})};
 const wire={schema_version:'N05-TRANSPORT-0.1',execution_mode:mode,kind:source.kind,status:'failed',runner_invoked:true,
  record_persisted:true,persistence_errors:[],automatic_retries:0,output_present:false,output_persisted:false,output_sha256:null,
  start_uncertain:false,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,actual_model_calls:mode==='live'?1:0,simulated_model_calls:mode==='simulation'?1:0,
  error:{code:'TRANSPORT_ERROR',message},runner_error:{code:'TRANSPORT_ERROR',message},
  owned_process:source.owned_process??null,runtime_observation:{isolation:{cleanup_status:'passed',source_auth_unchanged:true},runtime:{executable:'authored-no-process',version:'fixture',sha256:'0'.repeat(64)}}};
 change({wire,source});
 const app=join(dir,'app-server');mkdirSync(app);const sp=join(app,'transport.json');writeFileSync(sp,jsonBytes(source));
 wire.source_transport_record=readPath(sp,{roots}).descriptor;wire.source_transport_observation=structuredClone(source);
 const wp=join(dir,'transport.json');writeFileSync(wp,jsonBytes(wire));
 return {roots,transportRef:readPath(wp,{roots}).descriptor,sourcePath:sp,wire,source};
}

test('terminal overload record is classified without relabeling it as an observed answer',()=>{
 const f=terminal(),r=inspectTerminalFailure(f);assert.equal(r.error_class,'provider_capacity');assert.equal(f.wire.output_present,false);
 assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,1);
});
test('explicit timeout is recoverable only with the same complete terminal accounting',()=>{
 const f=terminal({change:({wire,source})=>{wire.error.code=wire.runner_error.code='TIMEOUT';source.warnings=[];source.terminal_event_observed=false;}});
 assert.equal(inspectTerminalFailure(f).error_class,'transport_timeout');
});
test('authored live-shape receipt requires closure and isolation without claiming a live execution',()=>{
 const r=inspectTerminalFailure(terminal({mode:'live'}));assert.equal(r.owned_process_closed,true);assert.equal(r.descendant_tree_independently_verified,false);
});
for(const [name,change,mode] of [
 ['unknown transport error',({wire,source})=>{source.warnings=[];},'simulation'],
 ['message only without provider code',({source})=>{source.warnings[0].error.codexErrorInfo='unknown';},'simulation'],
 ['provider retry',({source})=>{source.warnings[0].willRetry=true;},'simulation'],
 ['uncertain dispatch',({wire})=>{wire.start_uncertain=true;},'simulation'],
 ['missing acknowledgement',({wire})=>{wire.turn_start_acknowledged_count=0;},'simulation'],
 ['unknown call count',({wire})=>{wire.simulated_model_calls=null;},'simulation'],
 ['partial output',({wire})=>{wire.output_present=true;},'simulation'],
 ['persistence error',({wire})=>{wire.persistence_errors=[{code:'write_failed'}];},'simulation'],
 ['unpersisted source',({source})=>{source.record_persisted=false;},'simulation'],
 ['tool activity',({source})=>{source.tool_events=[{kind:'tool'}];},'simulation'],
 ['source error mismatch',({source})=>{source.error='unrelated error';},'simulation'],
 ['runner error mismatch',({wire})=>{wire.runner_error={code:'OTHER',message:'other'};},'simulation'],
 ['process still open',({source})=>{source.owned_process.close_observed=false;},'live'],
 ['cleanup failed',({wire})=>{wire.runtime_observation.isolation.cleanup_status='failed';},'live'],
 ['authentication changed',({wire})=>{wire.runtime_observation.isolation.source_auth_unchanged=false;},'live'],
])test(name+' cannot authorize continuation',()=>assert.throws(()=>inspectTerminalFailure(terminal({mode,change}))));
test('changed bound receipt is rejected',()=>{
 const f=terminal();writeFileSync(f.sourcePath,'tampered');assert.throws(()=>inspectTerminalFailure(f));
});
test('policy pauses at the second consecutive failure and end-of-schedule never creates a retry',()=>{
 const policy=JSON.parse(readFileSync(join(import.meta.dirname,'policy.json'))),verified={status:'verified_recoverable_failure',error_class:'provider_capacity'};
 assert.equal(failureDecision({verified,consecutiveFailures:0,hasNext:true,policy}).allowed,true);
 assert.equal(failureDecision({verified,consecutiveFailures:1,hasNext:true,policy}).action,'pause');
 assert.equal(failureDecision({verified,consecutiveFailures:0,hasNext:false,policy}).action,'end');
});
test('original closed D02 failure remains readable; classification does not resume or regrade it',()=>{
 const r=resolve(import.meta.dirname,'..'),executionDirectory=join(r,'wholeflow-observation-actual-v01/execution'),roots=[resolve(r,'../../../..')];
 const path=join(executionDirectory,'records/000162-slot-wiring-failure.json'),before=readFileSync(path),ref=readPath(path,{roots}).descriptor,d=JSON.parse(before);
 const result=inspectFailedSlot({slot:d.slot,diagnosticRef:ref,roots,executionDirectory});
 assert.equal(result.error_class,'provider_capacity');assert.equal(result.actual_model_calls,13);
 assert.deepEqual(readFileSync(path),before);
});
