import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {inspectEnvironmentBundle} from '../evaluation/environment.mjs';
import {ROOT,loadControllerPlan,requireValue,readJSON} from './plan.mjs';

export function inspectLocalProof(ref,codeHash,roots=[ROOT]){
 requireValue(ref,'Current full local proof missing','unavailable');const proof=readJSON(ref,roots),raw=readJSON(proof.raw_test_record,roots);
 requireValue(proof.schema_version==='N05-LOCAL-CHECK-0.1'&&proof.candidate_sha256===codeHash&&proof.exit_code===0&&proof.failed===0&&proof.actual_model_calls===0&&proof.test_count>=784,'Current full local proof differs');
 requireValue(raw.full_suite===true&&raw.candidate_sha256===codeHash&&raw.candidate_sha256_after===codeHash&&raw.exit_code===0&&raw.failed===0&&raw.actual_model_calls===0&&raw.test_count===proof.test_count,'Raw full local proof differs');return {proof,raw};
}
/** Re-read only the known N05-ENVIRONMENT-0.2 artifact paths. This is a bounded
 * graph: eight observations, control.raw_test_record, probe.request and
 * probe.local_check.raw_test_record. No arbitrary JSON/path traversal or cycles.
 * Pending polls check the exact bytes; gates additionally recompute all semantic
 * environment checks, including the installed executable hash. */
export function inspectCurrentEnvironmentProof(ref,{runDirectory,planHash,codeHash,roots=[ROOT],full=true}){
 requireValue(ref,'Current environment proof missing','unavailable');
 const environment=readJSON(ref,roots),observed={};
 for(const name of ['probe','runtime','transport','thread_params','instructions','sent_messages','diagnostics','control']){
  requireValue(environment.observations?.[name],'Missing environment observation: '+name,'unavailable');
  observed[name]=readArtifact(environment.observations[name],{roots});
 }
 const control=strictParse(observed.control),probe=strictParse(observed.probe);
 requireValue(control.raw_test_record,'Environment control raw proof missing','unavailable');readArtifact(control.raw_test_record,{roots});
 if(probe.local_check!==undefined&&probe.local_check!==null)inspectLocalProof(probe.local_check,codeHash,roots);
 if(probe.request!==undefined&&probe.request!==null)readArtifact(probe.request,{roots});
 const checks=full?inspectEnvironmentBundle({environment,runDirectory,planHash,codeHash,roots}):[];
 if(full)requireValue(checks.length>0&&checks.every(r=>r.status==='passed'),'Current environment is not ready: '+checks.filter(r=>r.status!=='passed').map(r=>r.id+': '+r.reason).join(' | '),'unavailable');
 return {environment,checks};
}
export function inspectControlFile({file,plan,roots=[ROOT],signal}){
 const neutral={schema_version:'N05-M07-CONTROLLER-CONTROL-0.3',action:'none',authorized:true,plan_sha256:plan.plan_sha256,revision:1};
 const value=file?strictParse(readPath(file,{roots}).bytes):neutral;
 requireValue(value?.schema_version===neutral.schema_version&&Object.keys(value).sort().join(',')===Object.keys(neutral).sort().join(',')&&['none','pause','cancel','change'].includes(value.action)&&typeof value.authorized==='boolean'&&value.plan_sha256===plan.plan_sha256&&value.revision===1,'Current controller control malformed/stale','unavailable');
 return signal?.aborted?{...value,action:'cancel'}:value;
}
export function inspectLiveAuthorization({authorizationRef,plan,codeHash,directory,controlFile,roots=[ROOT]}){
 requireValue(authorizationRef,'Current explicit live evaluation authorization missing','unavailable');const a=readJSON(authorizationRef,roots);
 requireValue(a.schema_version==='N05-M07-CONTROLLER-AUTHORIZATION-0.3'&&a.source_kind==='explicit_user_message'&&a.live_evaluation===true&&a.scope==='fixed_output_m07_details_only'&&a.planned===6&&a.generation_calls===0,'Live controller authority/scope differs');
 requireValue(a.plan_sha256===plan.plan_sha256&&a.candidate_sha256===codeHash&&resolve(a.directory??'')===resolve(directory)&&resolve(a.control_file??'')===resolve(controlFile??''),'Live controller authority binding differs');
 requireValue(a.user_message&&a.user_message.sha256!==readPath(join(ROOT,'records/current-user-request.md'),{roots:[ROOT]}).descriptor.sha256,'Current no-evaluation request cannot authorize model evaluation');readArtifact(a.user_message,{roots});return a;
}
export function preflightController(options){
 const directory=resolve(options.directory),roots=[ROOT,directory],store=new ArtifactStore(join(directory,'records')),checks=[];
 const check=(id,fn)=>{try{const v=fn();checks.push({id,status:'passed'});return v;}catch(e){checks.push({id,status:e.status??'failed',reason:e.message});return null;}};
 const plan=check('CONTROLLER_PLAN',()=>loadControllerPlan(options.planDirectory)),snapshot=candidateSnapshot();let environment=null;
 if(options.executionMode==='live'){
  check('LIVE_AUTHORIZATION',()=>{requireValue(plan,'Controller plan unavailable','unavailable');return inspectLiveAuthorization({...options,plan,codeHash:snapshot.sha256,roots});});
  check('FULL_LOCAL_PROOF',()=>inspectLocalProof(options.localCheckRef,snapshot.sha256,roots));
  check('LIVE_ENVIRONMENT',()=>{requireValue(options.environmentEvidenceRef&&plan,'Current environment proof missing','unavailable');environment=readJSON(options.environmentEvidenceRef,roots);const rows=inspectEnvironmentBundle({environment,runDirectory:directory,planHash:plan.plan_sha256,codeHash:snapshot.sha256,roots});checks.push(...rows);requireValue(rows.length>0&&rows.every(r=>r.status==='passed'),'Current environment is not ready','unavailable');});
  check('LIVE_CONTROL',()=>{requireValue(options.controlFile&&plan,'Explicit current control required','unavailable');const c=inspectControlFile({file:options.controlFile,plan,roots,signal:options.signal});requireValue(c.action==='none'&&c.authorized,'Live current control blocks execution','unavailable');});
  check('LIVE_TRANSPORT',()=>requireValue(options.transportFactory===undefined,'Injected live transport factory forbidden'));
 }
 const status=checks.some(x=>x.status==='failed')?'failed':checks.some(x=>x.status!=='passed')?'unavailable':'passed';
 const record={schema_version:'N05-M07-CONTROLLER-PREFLIGHT-0.3',execution_mode:options.executionMode,status,checks,plan_sha256:plan?.plan_sha256??null,candidate_sha256:snapshot.sha256,actual_model_calls:0,readiness_is_execution_authorization:false};
 return {plan,roots,environment,record,artifact:store.append('controller-preflight',record)};
}
