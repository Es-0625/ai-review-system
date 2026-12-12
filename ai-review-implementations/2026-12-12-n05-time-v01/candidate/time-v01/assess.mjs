import {isDeepStrictEqual as same} from 'node:util';
import {POLICY} from './policy.mjs';
const OUTCOME_ERRORS=new Set(['PROCESS_FAILURE','KNOWN_NATIVE_FAILURE','NATIVE_TOTALS','CASE_FILE_FAILURE']);
const assertion=e=>!!e&&typeof e==='object'&&(e.code==='ERR_ASSERTION'||e.name==='AssertionError'||assertion(e.cause));
const timeout=e=>!!e&&typeof e==='object'&&(e.failureType==='testTimeoutFailure'||timeout(e.cause));
export function factsFromCollected(c,{rawHashesVerified=false}={}){
 const cases=c?.files?.flatMap(f=>f.cases??[])??[],item=cases[0],counts=c?.counts;
 const validCounts=counts&&['test_count','passed','failed','cancelled','skipped','todo'].every(k=>Number.isInteger(counts[k])&&counts[k]>=0)&&counts.test_count===1&&counts.passed+counts.failed+counts.cancelled+counts.skipped+counts.todo===1&&same(counts,c.tap_counts);
 const foreignErrors=(c?.errors??[]).filter(e=>!OUTCOME_ERRORS.has(e.code));
 const usable=!!rawHashesVerified&&validCounts&&cases.length===1&&foreignErrors.length===0&&c.files.length===1&&typeof c.bindings?.run_id==='string'&&typeof c.bindings?.candidate_sha256==='string';
 return {record_integrity:usable?'passed':'unavailable',counts:counts??null,native_passed:usable&&counts.passed===1&&item.status==='passed',assertion_failed:usable&&assertion(item.details?.error),native_timeout:usable&&timeout(item.details?.error),native_error:item?.details?.error??null,duration_ms:item?.details?.duration_ms??null,job:c?.job??null,foreign_error_codes:foreignErrors.map(e=>e.code)};
}
export function assessTimeAxes(facts,{policy=POLICY,observation={status:'unavailable',reason:'not supplied'}}={}){
 const errors=[];
 if(!Number.isFinite(policy.legacy_comparison_ms)||policy.legacy_comparison_ms<=0)errors.push('invalid legacy comparison');
 const req=policy.performance_requirement;
 if(req!==null&&(!req||req.unit!=='ms'||!Number.isFinite(req.limit)||req.limit<=0||typeof req.source_ref!=='string'||!req.source_ref.trim()))errors.push('explicit performance requirement with ms unit and source is required');
 if(!['passed','unavailable','failed'].includes(facts.record_integrity))errors.push('invalid record integrity');
 if(facts.duration_ms!==null&&(!Number.isFinite(facts.duration_ms)||facts.duration_ms<0))errors.push('invalid duration');
 if(facts.native_passed&&(facts.native_timeout||facts.assertion_failed))errors.push('contradictory native outcome');
 if(!['passed','partial','unavailable','failed'].includes(observation.status))errors.push('invalid observation status');
 const valid=!errors.length&&facts.record_integrity==='passed';
 const job=facts.job,quiescent=job?.quiescent===true&&job.owned_tree_observation_complete===true&&job.active_processes===0;
 const intervention=job?.interventions?.length>0;
 const safety={status:quiescent?(intervention?'forced_stop':'settled'):'unavailable',quiescent:quiescent,interventions:job?.interventions??[],meaning:'Owned resource termination only; no correctness claim'};
 let functional='unverified',reason='insufficient trustworthy result';
 if(valid){
  if(facts.assertion_failed){functional='failed';reason='explicit assertion failure';}
  else if(facts.native_timeout||intervention){functional='not_completed';reason='interrupted by local guard';}
  else if(facts.native_passed){functional='passed';reason='original assertions completed in this diagnostic execution';}
  else {functional='not_completed';reason='native execution did not complete successfully';}
 }
 const performance={status:'not_assessed',requirement:req,observed_duration_ms:valid?facts.duration_ms:null,reason:req===null?'No explicit performance requirement':'A complete valid result is required'};
 if(valid&&req!==null&&functional==='passed'&&Number.isFinite(facts.duration_ms)){
  performance.status=facts.duration_ms<=req.limit?'passed':'failed';performance.reason='Compared with explicit sourced requirement';
 }
 return {schema_version:'N05-TIME-AXES-0.1',record_integrity:valid?'passed':errors.length?'failed':facts.record_integrity,errors,functional:{status:functional,reason},performance,safety,observation,legacy_comparison:{limit_ms:policy.legacy_comparison_ms,observed_over:valid&&Number.isFinite(facts.duration_ms)?facts.duration_ms>policy.legacy_comparison_ms:null,counterfactual_old_run_outcome:'not_inferred'},diagnostic_completed:valid&&functional==='passed'&&performance.status!=='failed'&&safety.status==='settled'&&observation.status==='passed',full_acceptance_proof_issued:false,normal_duration_calibrated:false,actual_model_calls:0};
}
