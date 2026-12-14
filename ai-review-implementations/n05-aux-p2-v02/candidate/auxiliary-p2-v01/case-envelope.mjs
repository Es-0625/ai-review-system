import fs from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {hash,put,safePath,environmentShape} from '../auxiliary-v01/common.mjs';
import {inspectEnvironment} from './environment-contract.mjs';

const need=(ok,code)=>{if(!ok)throw Object.assign(new Error(code),{code});};
// The production caller supplies observationScope(). Tests substitute only the body.
// A missing trusted directory cannot be recovered from untrusted environment data.
export async function withCaseReport({id,scope,environment,fixtureEnvironment,ownerPid=process.pid},body){
 need(scope?.directory&&scope?.root,'P2_SCOPE_UNAVAILABLE');
 const report={schema_version:'N05-AUX-P2-CASE-0.2',evidence_origin:'actual_local_process_execution',
  case_id:id,run_id:scope.input?.bindings?.run_id??null,shard_id:scope.input?.shard_id??null,
  owner_pid:ownerPid,phase:'scope_validation',host_assertions:'not_run',blocking:true,actual_model_calls:0};
 try{
  need(scope.input?.p2_case?.case_id===id&&scope.input.execution_context?.scope==='diagnostic','P2_SCOPE_BINDING');
  report.phase='plan_loading';
  const ref=scope.input.p2_case,bytes=fs.readFileSync(safePath(scope.root,ref.plan_path));
  need(hash(bytes)===ref.plan_sha256,'P2_PLAN_BINDING');
  const plan=JSON.parse(bytes),row=plan.cases?.find(c=>c.id===id);
  need(row&&plan.actual_model_execution_allowed===false,'P2_PLAN_SCOPE');
  report.phase='environment_validation';
  const identity={run_id:report.run_id,shard_id:report.shard_id,plan_sha256:ref.plan_sha256};
  const trace=inspectEnvironment('host',environment,plan.environment_contract,identity);
  put(join(scope.directory,'environment-host.json'),trace);
  report.environment_trace={path:'environment-host.json',sha256:hash(fs.readFileSync(join(scope.directory,'environment-host.json')))};
  need(trace.status==='passed','P2_ENVIRONMENT_BINDING');
  need(same(environmentShape(typeof fixtureEnvironment==='function'?fixtureEnvironment():fixtureEnvironment,row.environment.profile),row.environment),'P2_FIXTURE_ENVIRONMENT_BINDING');
  report.environment=row.environment;report.phase='case_execution';report.blocking=false;
  await body(row,report);
  report.host_assertions='passed';report.phase='complete';
 }catch(e){
  report.host_assertions='failed';report.blocking=report.phase!=='case_execution'||/BINDING|SCOPE|IDENTITY|RESOURCE|ROLE/.test(e.code??'');
  report.error={name:e.name,code:e.code??'P2_CASE_ASSERTION',message:e.message};
  throw e;
 }finally{
  // If persistence itself fails, the batch writes an unavailable outer report and stops.
  put(join(scope.directory,'case-result.json'),report);
 }
 return report;
}
