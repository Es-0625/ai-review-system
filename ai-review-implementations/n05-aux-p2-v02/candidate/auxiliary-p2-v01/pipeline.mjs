import fs from 'node:fs';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {ownedRun} from '../acceptance-v02/owned-run.mjs';
import {collectShard} from '../acceptance-v02/collect.mjs';
import {hash,put,safePath} from '../auxiliary-v01/common.mjs';
import {inspectReadiness,inspectAuthorization,caseOptions} from './plan.mjs';
import {assessCase} from './assessment.mjs';
import {readCaseEvidence} from './case-evidence.mjs';

export function sourceIntegrity(root,plan,{planRef,authorizationRef}={}){
 const errors=[];for(const r of plan.required_files){try{if(hash(fs.readFileSync(safePath(root,r.path)))!==r.sha256)errors.push(r.path);}catch{errors.push(r.path);}}
 for(const [name,r] of [['execution_plan',planRef],['execution_authorization',authorizationRef]])if(r){try{if(hash(fs.readFileSync(safePath(root,r.path)))!==r.sha256)errors.push(name);}catch{errors.push(name);}}
 for(const [name,r] of [['node_runtime',plan.node],['python_runtime',plan.python],['support_image',plan.support_image]]){try{if(hash(fs.readFileSync(r.path))!==r.sha256)errors.push(name);}catch{errors.push(name);}}
 return {status:errors.length?'failed':'passed',changed_files:errors};
}
export function freshEnvironmentProbe(root,plan,directory){
 const r=spawnSync(plan.python.path,[join(root,'candidate/auxiliary-p2-v01/environment-probe.py'),directory],{cwd:root,windowsHide:true,encoding:'utf8',shell:false});
 put(join(directory,'..','environment-preflight-driver.json'),{exit_code:r.status,signal:r.signal,error:r.error?.code??null,stdout:r.stdout??'',stderr:r.stderr??''});
 if(r.status!==0||r.error)throw new Error('P2_FRESH_ENVIRONMENT_FAILED');
 const p=JSON.parse(fs.readFileSync(join(directory,'environment.json')));
 if(p.status!=='passed'||!p.empty_job_probe||!p.journal_fault_probe||p.python_sha256!==plan.python.sha256||p.fixture_processes_started!==0||p.model_calls!==0)throw new Error('P2_FRESH_ENVIRONMENT_FAILED');
 return p;
}
export async function executeBatch({root,plan,planRef,authorizationRef,signal},dependencies={}){
 const readiness=(dependencies.inspectReadiness??inspectReadiness)(root,plan);
 if(readiness.status!=='passed')return {...readiness,status:'not_started',P2:'not_run'};
 const simulated=typeof dependencies.ownedRun==='function';
 const authorization=simulated&&dependencies.simulatedAuthorization?dependencies.simulatedAuthorization():inspectAuthorization(root,authorizationRef??{},planRef);
 if(authorization.status!=='passed')return {...authorization,status:'not_started',P2:'not_run',actual_model_calls:0};
 if(signal?.aborted)return {status:'not_started',reason:'user_cancel',P2:'not_run',actual_reproduction_cases_started:0,actual_model_calls:0};
 const directory=join(root,plan.output_rel);fs.mkdirSync(directory);
 const run=dependencies.ownedRun??ownedRun,collect=dependencies.collectShard??collectShard,probe=dependencies.environmentProbe??freshEnvironmentProbe;
 const outcomes=[],results=[],boundaryFailures=[];let stopReason=null,requested=0,confirmedStarts=0,unconfirmedStarts=0;
 put(join(directory,'execution-intent.json'),{schema_version:'N05-AUX-P2-EXECUTION-0.1',plan:planRef,authorization:authorizationRef,case_ids:plan.case_ids,concurrency:1,repeats_per_case:1,actual_model_execution_allowed:false,evidence_origin:simulated?'authored_simulator_not_os_processes':'actual_local_process_execution'});
 try{
  probe(root,plan,join(directory,'environment-preflight'));
  for(const c of plan.cases){
   if(signal?.aborted){stopReason='user_cancel';break;}
   const before=sourceIntegrity(root,plan,{planRef,authorizationRef});if(before.status!=='passed'){boundaryFailures.push({case_id:c.id,stage:'before_case',...before});stopReason='source_or_original_preservation_failure';break;}
   const options={...caseOptions(root,plan,planRef,c),signal};
   let execution,collected,assessment,caseResult,caseHash=null;
   try{
    requested++;execution=await run(options);if(execution?.tests_started===1)confirmedStarts++;
    collected=collect(options.directory,{expectedBindings:options.bindings,expectedFiles:options.files,expectedConcurrency:1});
    put(join(options.directory,'collected.json'),collected);
    const expected=JSON.parse(fs.readFileSync(safePath(root,c.expectation_ref.path)));
    let bytes;
    try{bytes=fs.readFileSync(join(options.directory,'case-result.json'));caseResult=JSON.parse(bytes);if(!caseResult||typeof caseResult!=='object'||Array.isArray(caseResult))throw new Error('Case result must be an object');caseHash=hash(bytes);}
    catch(e){throw Object.assign(new Error('Case result unavailable: '+e.message),{code:e.code==='ENOENT'?'P2_CASE_RESULT_MISSING':'P2_CASE_RESULT_INVALID',cause:e});}
    assessment=assessCase(c,expected,collected,caseResult,readCaseEvidence(options.directory,plan,c,collected,caseResult));
   }catch(e){if(!execution)unconfirmedStarts++;assessment={case_id:c.id,status:'failed',outer_expectation:'unverified',error:{code:e.code??'P2_EXECUTION_EXCEPTION',message:e.message},source_failure:caseResult?.error??execution?.job?.failure??null,requires_stop:true,safety:execution?.job?.owned_tree_observation_complete&&execution.job.quiescent&&execution.job.active_processes===0?'settled':'unverified',actual_model_calls:0};}
   try{fs.mkdirSync(options.directory,{recursive:true});put(join(options.directory,'outer-assessment.json'),{...assessment,case_result_sha256:caseHash});}
   catch(e){assessment={...assessment,status:'failed',requires_stop:true,persistence_failure:{code:'P2_OUTER_RESULT_PERSISTENCE',cause:e.code??null}};}
   const after=sourceIntegrity(root,plan,{planRef,authorizationRef});outcomes.push(assessment);results.push({case_id:c.id,actual_status:assessment.status});
   if(after.status!=='passed'){boundaryFailures.push({case_id:c.id,stage:'after_case',...after});stopReason='source_or_original_preservation_failure';break;}
   if(assessment.safety!=='settled'){stopReason='unsettled_owned_job';break;}
   if(assessment.requires_stop||collected?.errors?.some(e=>/BINDING|IDENTITY|AUX_SCOPE|ROLE|RESOURCE|DECLARED/.test(e.code))){stopReason='preflight_or_binding_failure';break;}
  }
 }catch(e){stopReason=e.code??e.message;}
 for(const c of plan.cases)if(!results.some(r=>r.case_id===c.id))results.push({case_id:c.id,actual_status:'not_run',reason:stopReason??'not_started'});
 const status=!stopReason&&outcomes.length===8&&outcomes.every(x=>x.status==='passed')?'passed':'failed';
 const summary={schema_version:'N05-AUX-P2-BATCH-0.1',status,plan:planRef,results,outcomes,stop_reason:stopReason,boundary_failures:boundaryFailures,
  evidence_origin:simulated?'authored_simulator_not_os_processes':'actual_local_process_execution',actual_reproduction_cases_requested:simulated?0:requested,actual_reproduction_cases_started:simulated?0:confirmedStarts,unconfirmed_case_starts:simulated?0:unconfirmedStarts,simulated_case_requests:simulated?requested:0,actual_model_calls:0,automatic_retries:0,P3:'not_run',P4:'not_run',R3_B:'undetermined',approval_ids_only:['DEC01','DEC02','DEC03'],approval_expanded:false,user_final_semantic_review:'not_run',full_proof_issued:false,M1:'incomplete'};
 put(join(directory,'summary.json'),summary);return summary;
}
