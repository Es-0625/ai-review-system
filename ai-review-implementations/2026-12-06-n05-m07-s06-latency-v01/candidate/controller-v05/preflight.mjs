import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {isDeepStrictEqual as equal} from 'node:util';
import {inspectEnvironmentBundle,REQUIRED_CONTROL_TESTS} from '../evaluation/environment.mjs';
import {ROOT,loadControllerPlan,requireValue,readJSON,instructionsFor,payloadBytes} from './plan.mjs';
import {REQUIRED_V04_TESTS} from '../controller-v04/preflight.mjs';
import {sortDiagnostics,statusOf} from '../v05/diagnostics.mjs';
import {inspectPreparationHelpers} from './preparation-helpers.mjs';
import {inspectObservedProbe} from './observed-probe.mjs';
export const CURRENT_REQUEST_PATH=join(ROOT,'records/routing-preflight-v01/current-user-request.md');
export const REQUIRED_V05_TESTS=Object.freeze([...REQUIRED_V04_TESTS,
 'T09 T17 v05 simulation uses six authored injected transports no actual calls or private leakage',
 'T21 v05 controller mismatch diagnostics persist and halt subsequent five slots',
 'T14 T21 v05 controller catalog gap retains unavailable diagnostics and blocks next five slots',
 'T19 v05 no live authority blocks before transport dispatch and no real environment probe',
 'v05 runtime transport_factory preserves private diagnostics and known failure precedence',
 'v05 runtime raw_preserved preserves private diagnostics and known failure precedence',
 'v05 runtime known_failure_then_unavailable preserves private diagnostics and known failure precedence',
 'v05 runtime before_publication preserves private diagnostics and known failure precedence',
 'v05 local canonical pins EIO keeps correct failed versus unavailable status',
 'v05 local late publication preserves unavailable handoff diagnostics and unadopted record']);

export function inspectLocalProof(ref,codeHash,roots=[ROOT]){
 requireValue(ref,'Current full local proof missing','unavailable');const proof=readJSON(ref,roots),raw=readJSON(proof.raw_test_record,roots);
 requireValue(proof.schema_version==='N05-LOCAL-CHECK-0.1'&&proof.candidate_sha256===codeHash&&proof.exit_code===0&&proof.failed===0&&proof.actual_model_calls===0&&Number.isSafeInteger(proof.test_count)&&proof.test_count>=995,'Current full local proof differs');
 requireValue(raw.full_suite===true&&raw.candidate_sha256===codeHash&&raw.candidate_sha256_after===codeHash&&raw.exit_code===0&&raw.failed===0&&raw.actual_model_calls===0&&raw.test_count===proof.test_count,'Raw full local proof differs');
 requireValue([...REQUIRED_CONTROL_TESTS,...REQUIRED_V05_TESTS].every(name=>(raw.stdout??'').split(/\r?\n/).some(line=>line.startsWith('✔ '+name+' ('))),'Current full proof lacks required passing control/controller tests');return {proof,raw};
}
/** Re-read only the known N05-ENVIRONMENT-0.2 artifact paths. This is a bounded
 * graph: nine observations, control.raw_test_record, probe.request and
 * probe.local_check.raw_test_record. No arbitrary JSON/path traversal or cycles.
 * Pending polls check the exact bytes; gates additionally recompute all semantic
 * environment checks, including the installed executable hash. */
export function inspectCurrentEnvironmentProof(ref,{runDirectory,planHash,codeHash,roots=[ROOT],full=true}){
 requireValue(ref,'Current environment proof missing','unavailable');
 const environment=readJSON(ref,roots),observed={},readProblems=[];
 for(const name of ['probe','runtime','transport','thread_params','instructions','staged_input','sent_messages','diagnostics','control']){
  try{requireValue(environment.observations?.[name],'Missing environment observation: '+name,'unavailable');observed[name]=readArtifact(environment.observations[name],{roots});}catch(error){readProblems.push({name,status:statusOf(error),reason:error.message});}
 }
 const parse=name=>{if(!observed[name])return null;try{const value=strictParse(observed[name]);requireValue(value&&typeof value==='object'&&!Array.isArray(value),'Environment observation must be an object: '+name);return value;}catch(error){readProblems.push({name,status:statusOf(error),reason:error.message});return null;}};
 const control=parse('control'),probe=parse('probe'),transport=parse('transport');
 const facts=inspectObservedProbe({observations:environment.observations,roots,returnedTransport:probe?.accounting_evidence?.returned_transport,returnedRuntime:probe?.accounting_evidence?.returned_runtime,probe});
 const knownFailures=[...readProblems.filter(p=>p.status==='failed').map(p=>p.name+': '+p.reason),...facts.checks.filter(c=>c.status==='failed').map(c=>c.id+': '+c.reason)];requireValue(!knownFailures.length,'Observed probe contradiction: '+knownFailures.join(' | '));requireValue(!readProblems.length&&facts.status==='passed','Observed probe evidence is incomplete: '+readProblems.map(p=>p.name+': '+p.reason).join(' | '),'unavailable');
 requireValue(control.raw_test_record,'Environment control raw proof missing','unavailable');readArtifact(control.raw_test_record,{roots});
 requireValue(probe.plan_sha256===planHash&&environment.live_evaluation_authorized===false,'Current environment plan/readiness scope differs');
 inspectLocalProof(probe.local_check,codeHash,roots);
 inspectPreparationHelpers();
 const counts=[transport.spawn_count,probe.spawn_count,transport.turn_start_dispatch_count,probe.evaluation_model_calls];requireValue(!counts.some((n,i)=>n!=null&&(!Number.isSafeInteger(n)||n<0||(i<2?n>1:n>0))),'Environment probe has invalid or contrary observed accounting');requireValue(counts.every(n=>Number.isSafeInteger(n)&&n>=0),'Environment probe accounting is unavailable','unavailable');requireValue(equal(counts,[1,1,0,0]),'Environment probe requires one observed spawn and zero inference dispatches');
 const currentRequest=readPath(CURRENT_REQUEST_PATH,{roots:[ROOT]});requireValue(probe.request&&equal(probe.request,currentRequest.descriptor),'Environment request is not current preflight-only request');readArtifact(probe.request,{roots});
 const currentPlan=loadControllerPlan();requireValue(currentPlan.plan_sha256===planHash&&observed.instructions.equals(Buffer.from(instructionsFor(currentPlan))),'Environment instructions differ from exact current public prompt/schema');
 requireValue(observed.staged_input.equals(payloadBytes(currentPlan.sources[0])),'Environment staged input differs from exact current public payload; staged bytes do not establish model transmission');
 const checks=full?inspectEnvironmentBundle({environment,runDirectory,planHash,codeHash,roots}):[];
 if(full)requireValue(checks.length>0&&checks.every(r=>r.status==='passed'),'Current environment is not ready: '+checks.filter(r=>r.status!=='passed').map(r=>r.id+': '+r.reason).join(' | '),'unavailable');
 return {environment,checks};
}
export function inspectControlFile({file,plan,roots=[ROOT],signal}){
 const neutral={schema_version:'N05-M07-CONTROLLER-CONTROL-0.5',action:'none',authorized:true,plan_sha256:plan.plan_sha256,revision:1};
 const value=file?strictParse(readPath(file,{roots}).bytes):neutral;
 requireValue(value?.schema_version===neutral.schema_version&&Object.keys(value).sort().join(',')===Object.keys(neutral).sort().join(',')&&['none','pause','cancel','change'].includes(value.action)&&typeof value.authorized==='boolean'&&value.plan_sha256===plan.plan_sha256&&value.revision===1,'Current controller control malformed/stale','unavailable');
 return signal?.aborted?{...value,action:'cancel'}:value;
}
export function inspectLiveAuthorization({authorizationRef,plan,codeHash,directory,controlFile,localCheckRef,environmentEvidenceRef,roots=[ROOT]}){
 requireValue(plan?.manifest?.live_evaluation_authorized===true,'Current frozen v05 plan does not authorize live evaluation','unavailable');
 requireValue(authorizationRef,'Current explicit live evaluation authorization missing','unavailable');const a=readJSON(authorizationRef,roots);
 requireValue(a.schema_version==='N05-M07-CONTROLLER-AUTHORIZATION-0.5'&&a.source_kind==='explicit_user_message'&&a.live_evaluation===true&&a.scope==='fixed_output_m07_details_and_other_only'&&a.planned===6&&a.generation_calls===0,'Live controller authority/scope differs');
 requireValue(a.plan_sha256===plan.plan_sha256&&a.candidate_sha256===codeHash&&resolve(a.directory??'')===resolve(directory)&&resolve(a.control_file??'')===resolve(controlFile??''),'Live controller authority binding differs');
 requireValue(localCheckRef&&environmentEvidenceRef&&equal(a.local_check,localCheckRef)&&equal(a.environment,environmentEvidenceRef),'Live authority current local proof/environment binding differs');
 requireValue(a.user_message&&a.user_message.sha256!==readPath(CURRENT_REQUEST_PATH,{roots:[ROOT]}).descriptor.sha256&&a.user_message.sha256!==readPath(join(ROOT,'records/current-user-request.md'),{roots:[ROOT]}).descriptor.sha256,'Current or historical no-evaluation request cannot authorize model evaluation');readArtifact(a.user_message,{roots});return a;
}
export function preflightController(options){
 const directory=resolve(options.directory),roots=[ROOT,directory],store=new ArtifactStore(join(directory,'records')),checks=[];
 const check=(id,fn)=>{try{const v=fn();checks.push({id,status:'passed'});return v;}catch(e){checks.push({id,status:e.status??'failed',reason:e.message,errors:structuredClone(e.preparation_errors??[e.message]),diagnostics:structuredClone(e.diagnostics??[])});return null;}};
 check('EXPLICIT_PROTOCOL',()=>requireValue(options.protocol==='m07-0.5','Explicit m07-0.5 protocol required'));
 check('EXPLICIT_MODE',()=>requireValue(['simulation','live'].includes(options.executionMode),'Explicit simulation/live execution mode required'));
 const plan=check('CONTROLLER_PLAN',()=>loadControllerPlan(options.planDirectory)),snapshot=candidateSnapshot();let environment=null;
 if(options.executionMode==='live'){
  check('LIVE_AUTHORIZATION',()=>{requireValue(plan,'Controller plan unavailable','unavailable');return inspectLiveAuthorization({...options,plan,codeHash:snapshot.sha256,roots});});
  check('FULL_LOCAL_PROOF',()=>inspectLocalProof(options.localCheckRef,snapshot.sha256,roots));
  check('LIVE_ENVIRONMENT',()=>{requireValue(options.environmentEvidenceRef&&plan,'Current environment proof missing','unavailable');const inspected=inspectCurrentEnvironmentProof(options.environmentEvidenceRef,{runDirectory:directory,planHash:plan.plan_sha256,codeHash:snapshot.sha256,roots});environment=inspected.environment;checks.push(...inspected.checks);});
  check('LIVE_CONTROL',()=>{requireValue(options.controlFile&&plan,'Explicit current control required','unavailable');const c=inspectControlFile({file:options.controlFile,plan,roots,signal:options.signal});requireValue(c.action==='none'&&c.authorized,'Live current control blocks execution','unavailable');});
  check('LIVE_TRANSPORT',()=>requireValue(options.transportFactory===undefined,'Injected live transport factory forbidden'));
 }
 const status=checks.some(x=>x.status==='failed')?'failed':checks.some(x=>x.status!=='passed')?'unavailable':'passed';
 const grouped=ids=>{const rows=checks.filter(c=>ids.includes(c.id));return {status:rows.length===ids.length&&rows.every(c=>c.status==='passed')?'passed':'unavailable',checks:rows.map(c=>c.id)};};
 const connection_readiness=options.executionMode==='live'?grouped(['EXPLICIT_PROTOCOL','EXPLICIT_MODE','CONTROLLER_PLAN','FULL_LOCAL_PROOF','LIVE_ENVIRONMENT','LIVE_TRANSPORT']):{status:'not_run',checks:[],reason:'Local simulation does not observe a live environment'};
 const evaluation_authorization=options.executionMode==='live'?grouped(['LIVE_AUTHORIZATION','LIVE_CONTROL']):{status:'not_run',checks:[],reason:'Local simulation does not authorize model evaluation'};
 const errors=checks.filter(c=>c.status!=='passed').flatMap(c=>c.errors??[c.reason]),diagnostics=sortDiagnostics(checks.flatMap(c=>c.diagnostics??[]));
 const record={schema_version:'N05-M07-CONTROLLER-PREFLIGHT-0.5',protocol:'m07-0.5',execution_mode:options.executionMode,status,checks,errors,diagnostics,connection_readiness,evaluation_authorization,plan_sha256:plan?.plan_sha256??null,candidate_sha256:snapshot.sha256,actual_model_calls:0,readiness_is_execution_authorization:false};
 return {plan,roots,environment,record,artifact:store.append('controller-preflight',record)};
}
