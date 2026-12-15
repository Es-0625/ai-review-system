import fs from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {ordinaryFile} from '../acceptance-v01/readiness.mjs';
import {createHash} from 'node:crypto';
const hash=b=>createHash('sha256').update(b).digest('hex');
export const POLICY_PATH='candidate/acceptance-v03/execution-policy.json';
export const SCOPES=['local_check','diagnostic','formal_acceptance'];
export function inspectPolicy(policy){
 const errors=[],missing=[];
 if(policy?.schema_version!=='N05-EXECUTION-POLICY-0.6')errors.push('POLICY_VERSION');
 if(policy?.automatic_retry!==false||policy?.automatic_policy_change!==false||policy?.full_job_wall_limit_ms!==null)errors.push('POLICY_AUTOMATION_OR_JOB_SCOPE');
 const x=policy?.formal_execution;
 if(!same(x,{contract_ref:'acceptance-plan-v02/acceptance-contract-v02.json',fixed_file_concurrency:1,full_file_concurrency:1,repetitions:1,automatic_profile_change:false}))errors.push('FORMAL_EXECUTION_PROFILE');
 const d=policy?.diagnostic,g=policy?.formal_guard,r=policy?.performance_requirement;
 if(d?.purpose!=='bounded_observation_only'||d?.native_case_ms!==180000||d?.outer_single_case_ms!==195000||d?.normal_duration_calibrated!==false||d?.formal_reuse_allowed!==false)errors.push('DIAGNOSTIC_SCOPE');
 if(!g||!['pending','declared'].includes(g.status)||g.purpose!=='contain_incomplete_test_execution'||!same(g.applies_to,['T02','T03','T04','T05','T07','T08'])||g.unit!=='ms')errors.push('FORMAL_GUARD_SHAPE');
 else if(g.status==='pending'){
  if(g.native_case_limit!==null||g.basis_ref!==null)errors.push('PENDING_GUARD_HAS_ACTIVE_VALUE');
  missing.push('FORMAL_GUARD_NOT_DECLARED');
 }else if(!Number.isSafeInteger(g.native_case_limit)||g.native_case_limit<=0||typeof g.basis_ref!=='string'||!g.basis_ref.trim())errors.push('FORMAL_GUARD_VALUE_OR_BASIS');
 if(r!==null&&(!r||r.unit!=='ms'||!Number.isFinite(r.limit)||r.limit<=0||r.scope!=='each_native_test_case'||typeof r.source_ref!=='string'||!r.source_ref.trim()))errors.push('PERFORMANCE_REQUIREMENT');
 return {status:errors.length?'failed':missing.length?'unavailable':'passed',errors,missing,tests_started:0,actual_model_calls:0};
}
export function loadPolicy(root){const bytes=fs.readFileSync(ordinaryFile(root,POLICY_PATH));return {path:POLICY_PATH,sha256:hash(bytes),bytes:bytes.length,value:JSON.parse(bytes)};}
export function executionContext(policyDescriptor,scope='formal_acceptance'){
 if(!SCOPES.includes(scope))throw new Error('Unknown execution scope');
 return {scope,policy_sha256:policyDescriptor.sha256,formal_guard:scope==='formal_acceptance'?policyDescriptor.value.formal_guard:null};
}
export function inspectContext(context,policyDescriptor){
 const errors=[];if(!SCOPES.includes(context?.scope))errors.push('EXECUTION_SCOPE');
 if(context?.scope==='formal_acceptance'){
  const p=inspectPolicy(policyDescriptor?.value);
  if(p.status!=='passed')return {...p,errors:[...errors,...p.errors]};
  if(!same(context,executionContext(policyDescriptor)))errors.push('EXECUTION_CONTEXT_BINDING');
 }
 return {status:errors.length?'failed':'passed',errors,tests_started:0,actual_model_calls:0};
}
export function caseGuardMs(context,caseId=null){
 if(caseId!==null&&!['T02','T03','T04','T05','T07','T08'].includes(caseId))throw new Error('No declared guard for requested case');
 if(context?.scope==='formal_acceptance'){
  const g=context.formal_guard;
  if(g?.status!=='declared'||g.unit!=='ms'||!same(g.applies_to,['T02','T03','T04','T05','T07','T08'])||!Number.isSafeInteger(g.native_case_limit)||g.native_case_limit<=0)throw new Error('Formal guard missing; diagnostic fallback forbidden');
  return g.native_case_limit;
 }
 if(context!==null&&context!==undefined&&!['local_check','diagnostic'].includes(context.scope))throw new Error('Invalid execution scope');
 return 180000;
}
