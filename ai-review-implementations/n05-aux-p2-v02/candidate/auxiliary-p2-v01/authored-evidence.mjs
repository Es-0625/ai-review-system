// Local-test data only. No operating-system process is started by this module.
import fs from 'node:fs';
import {join} from 'node:path';
import {hash,put} from '../auxiliary-v01/common.mjs';
import {inspectEnvironment} from './environment-contract.mjs';

export function authoredCollected(root,c,options){
 const expected=JSON.parse(fs.readFileSync(join(root,c.expectation_ref.path))),pid=1000+Number(c.id.slice(1));
 const identity={run_id:options.bindings.run_id,shard_id:c.id},events=[];
 const emit=(event,fields={})=>{const e={...identity,seq:events.length+1,event,t_ms:events.length+1,...fields};events.push(e);return e;};
 emit('root_suspended',{pid:10});emit('root_assigned',{pid:10,breakaway_allowed:false,kill_on_close:true});emit('root_resumed',{pid:10});
 const want=expected.expected_job_roles,specs=[{pid:10,pin:c.process_images.node},{pid:11,pin:c.process_images.node},...(want.auxiliary?[{pid,pin:c.process_images.node}]:[]),
  ...Array.from({length:want.support_max},(_,i)=>({pid:2000+i,pin:c.process_images.console_host}))];
 const processes=specs.map(({pid,pin})=>{
  const fields={pid,image:pin.path,image_identity:{status:'verified',source:'process_handle_and_file_sha256',canonical_path:pin.path,sha256:pin.sha256},in_owned_job:true,creation_filetime:String(123456000+pid)};
  const e=emit('process_created',fields);return {...fields,created_ms:e.t_ms,exit_ms:null,exit_code:0};
 });
 for(const p of processes){const e=emit('process_exited',{pid:p.pid,creation_filetime:p.creation_filetime});p.exit_ms=e.t_ms;p.exit_observation='completion_notification';}
 const zero=emit('kernel_active_zero_verified',{total:processes.length});for(const p of processes)p.exit_upper_bound_ms=zero.t_ms;
 const aux=c.registered?[{case_id:c.id,eligible_pid:['R05','R07'].includes(c.id)?null:pid,evidence_status:expected.expected_collection_status,fixture_expectation:c.id==='R07'?'unverified':'matched',functional:{status:c.id==='R07'?'unverified':'passed'}}]:[];
 const collected={evidence_origin:'authored_simulator_not_os_processes',status:expected.expected_collection_status,bindings:options.bindings,shard_id:c.id,counts:expected.expected_native,files:[{host_pid:11}],
  job:{...identity,root_pid:10,assigned_before_resume:true,kill_on_close:true,breakaway_allowed:false,owned_tree_observation_complete:true,quiescent:true,active_processes:0,root_exit_code:0,interventions:[],total_processes:processes.length,processes,errors:[]},errors:expected.required_collection_errors.map(code=>({code,status:'unavailable'})),auxiliary_evidence:aux};
 const report={schema_version:'N05-AUX-P2-CASE-0.2',evidence_origin:'authored_simulator_not_os_processes',case_id:c.id,...identity,owner_pid:11,host_assertions:'passed',phase:'complete',blocking:false,child_pid:want.auxiliary?pid:null,spawn_error:c.id==='R05'?'ENOENT':null,actual_model_calls:0};
 if(expected.expected_fake_dispatches!==undefined)report.transport={turn_start_dispatch_count:expected.expected_fake_dispatches,status:expected.expected_transport_status};
 if(c.id==='R04')report.fake_dispatch_receipt={pid,dispatches:1,actual_model_calls:0};
 const traces={};
 for(const [stage,shape] of Object.entries(options.p2EnvironmentContract.stages))traces[stage]=inspectEnvironment(stage,Object.fromEntries(shape.keys.map(k=>[k,'authored-not-real-value'])),options.p2EnvironmentContract,{...identity,plan_sha256:options.p2Case.plan_sha256});
 return {collected,report,expected,evidence:{jobEvents:events,environment:{status:'passed',traces},errors:[],raw:[]}};
}
export function writeAuthoredEvidence(directory,f){
 for(const [stage,trace] of Object.entries(f.evidence.environment.traces)){
  if(f.omitEnvironment===stage)continue;
  const name='environment-'+stage+'.json';put(join(directory,name),trace);
  if(stage==='host')f.report.environment_trace={path:name,sha256:hash(fs.readFileSync(join(directory,name)))};
 }
 fs.writeFileSync(join(directory,'job-events.jsonl'),f.evidence.jobEvents.map(e=>JSON.stringify(e)).join('\n')+'\n',{flag:'wx'});
 if(!f.omitReport){
  if(f.invalidReport)fs.writeFileSync(join(directory,'case-result.json'),'{invalid json',{flag:'wx'});
  else put(join(directory,'case-result.json'),f.report);
 }
}
