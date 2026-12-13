import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {ArtifactStore} from './storage.mjs';
import {inspectOperationalProvenance} from './provenance.mjs';
import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {inspectProbeLocalProof} from '../controller-v05/environment.mjs';
import {CURRENT_REQUEST_PATH as LEGACY_REQUEST} from '../controller-v05/preflight.mjs';
import {ROOT,requireValue,readJSON,loadLive18Plan,inspectPlanBytes,runDirectory,CURRENT_REQUEST_PATH} from './plan.mjs';
import {inspectLive18Environment} from './environment-proof.mjs';
export const REQUIRED_LIVE18_TESTS=Object.freeze([
 'live18 fixed plan binds eighteen slots to unchanged v05 public requests without authority',
 'live18 production refuses local-only request missing authority and injected live dependencies',
 'live18 current full proof rejects old code and missing new regression names',
 'live18 CLI closes configuration and exposes inspect probe and explicit single batch only',
 'live18 normal synthetic orchestration runs eighteen only through three explicit six-slot invocations',
 'live18 first invalid raw halts five and blocks replay and later batches',
 'live18 unknown dispatch stays null and blocks every continuation',
 'live18 predecessor gate independently rereads raw evidence and rejects forged summary',
 'live18 partial completed cache cannot resume unstarted slots',
 ...['pause','cancel','change','revoked','missing','malformed'].map(a=>'live18 pending '+a+' latches halt and preserves late raw without replay'),
 'live18 raw-preserved control change blocks adoption and retains original bytes',
 'live18 control absent before dispatch cannot use neutral defaults',
 'live18 rejects output aliases before any evidence write',
 'live18 orphaned slot bytes without markers block redispatch',
 'live18 environment wrapper has a future path but current request cannot invoke a probe',
 'live18 permission accepts exact captured quote without requiring a fixed language phrase',
 'live18 lost slot markers after a recorded batch attempt remain unknown',
 'live18 late batch publication change latches hold after all raw results are preserved',
 'live18 synthetic production path reaches default transport and binds separate batch probes',
 'live18 pending permission mutation aborts synthetic live dispatch and preserves late raw',
 'live18 pending local_proof mutation aborts synthetic live dispatch and preserves late raw',
 'live18 pending code mutation aborts synthetic live dispatch and preserves late raw',
 'live18 pending environment mutation aborts synthetic live dispatch and preserves late raw',
 'live18 probe unknown accounting stays null and never becomes readiness',
 'live18 late environment publication control change denies readiness',
 'live18 operational entry rejects synthetic authority and proof artifacts',
 'live18 known local and historical requests cannot be relabelled as real authority',
 'live18 orphan batch-completed.json blocks redispatch with unknown accounting',
 'live18 orphan batch-halted.json blocks redispatch with unknown accounting',
 'live18 orphan attempt-start.json blocks redispatch with unknown accounting',
 'live18 probe-only history does not become a model attempt',
 'live18 provenance includes execution directory synthetic-origin.json',
 'live18 provenance includes execution directory synthetic-origin-marker.json',
 'live18 rejects existing descendant write alias records',
 'live18 rejects existing descendant write alias batches/EP01/slots/EP01-D11-R1-B-M07-V05/meaning',
 'live18 rejects existing descendant write alias batches/EP01/slots/EP01-D11-R1-B-M07-V05/transport/app-server',
 'live18 rejects existing probe descendant write alias environment-records',
 'live18 rejects existing probe descendant write alias environment-transport',
 'live18 probe final receipt latches stop at live18-environment.json',
 'live18 probe final receipt latches stop at live18-environment-result.json',
 'live18 probe final receipt latches stop at probe-completed.json',
 'live18 final probe receipt is required and binds exact successful envelope',
 'live18 orphan model result with lost batch identity cannot reset call history',
 'live18 rejects dangling static junction ancestors before output creation',
 'live18 historical unknown survives early lock rejection without false zero rows',
 'live18 historical unknown survives early predecessor rejection without false zero rows',
 'live18 fresh foreign lock preserves known zero and foreign bytes',
 'live18 terminal EIO retains observed first call raw and unknown replay'
]);
export const closed=(value,keys)=>value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join(',')===[...keys].sort().join(',');
function inspectLive18LocalProofPhaseBody(ref,codeHash,roots=[ROOT]){
 const local=inspectProbeLocalProof(ref,codeHash,roots),lines=(local.raw.stdout??'').split(/\r?\n/);
 requireValue(REQUIRED_LIVE18_TESTS.every(name=>lines.some(line=>line.startsWith('✔ '+name+' ('))),'Current full proof lacks required passing live18 tests');return local;
}
export function inspectControl({controlFile,plan,codeHash,directory,requestRef,roots=[ROOT],signal}){
 requireValue(typeof controlFile==='string'&&controlFile.trim(),'Current explicit control file missing','unavailable');
 const loaded=readPath(controlFile,{roots}),control=strictParse(loaded.bytes);
 requireValue(closed(control,['schema_version','action','authorized','revision','plan_sha256','candidate_sha256','directory','request'])&&control.schema_version==='N05-M07-LIVE18-CONTROL-0.6'&&['none','pause','cancel','change'].includes(control.action)&&typeof control.authorized==='boolean'&&control.revision===1&&control.plan_sha256===plan.plan_sha256&&control.candidate_sha256===codeHash&&control.directory===resolve(directory)&&equal(control.request,requestRef),'Current live18 control malformed/stale','unavailable');
 readArtifact(requestRef,{roots});return {control:signal?.aborted?{...control,action:'cancel'}:control,ref:loaded.descriptor};
}
/** This descriptor records a captured user message; it cannot authenticate its
 * human origin by itself. Operators must preserve the actual approved message.
 * Current/local/historical messages and explicitly synthetic material are denied. */
function inspectPermissionPhaseBody({authorizationRef,plan,codeHash,directory,controlFile,requestRef,localCheckRef,environmentEvidenceRef,roots=[ROOT]}){
 inspectOperationalProvenance({directory,authorizationRef,requestRef,localCheckRef,environmentEvidenceRef});
 requireValue(authorizationRef,'Explicit current live18 permission missing','unavailable');const a=readJSON(authorizationRef,roots);
 requireValue(closed(a,['schema_version','source_kind','user_message','authorization_quote','live_evaluation','environment_probe','planned','generation_calls','batch_ids','automatic_next_batch','automatic_retries','scope','plan_sha256','base_plan_sha256','candidate_sha256','directory','control','local_check'])&&a.schema_version==='N05-M07-LIVE18-PERMISSION-0.6'&&a.source_kind==='explicit_user_message'&&a.live_evaluation===true&&a.environment_probe===true&&a.planned===18&&a.generation_calls===0&&a.automatic_next_batch===false&&a.automatic_retries===0&&a.scope===plan.manifest.scope&&equal(a.batch_ids,['EP01','EP02','EP03']),'Explicit live18 permission schema/scope differs');
 requireValue(a.plan_sha256===plan.plan_sha256&&a.base_plan_sha256===plan.base.plan_sha256&&a.candidate_sha256===codeHash&&a.directory===resolve(directory)&&equal(a.user_message,requestRef)&&equal(a.local_check,localCheckRef),'Permission current request/code/plan/directory/proof differs');
 const control=readPath(controlFile,{roots}).descriptor;requireValue(equal(a.control,control),'Permission current control changed','unavailable');
 const bytes=readArtifact(a.user_message,{roots}),message=bytes.toString('utf8');
 for(const file of [CURRENT_REQUEST_PATH,LEGACY_REQUEST,join(ROOT,'records/current-user-request.md')]){const old=readPath(file,{roots:[ROOT]});requireValue(a.user_message.sha256!==old.descriptor.sha256&&resolve(a.user_message.record_ref)!==resolve(file),'Local-only or historical request cannot be real authority');}
 requireValue(typeof a.authorization_quote==='string'&&a.authorization_quote.trim().length>0&&message.includes(a.authorization_quote),'Captured user message lacks the exact explicit live18 authority statement');return a;
}
export function currentBindings(options,plan,codeHash){
 const directory=runDirectory(options.directory),roots=[ROOT],{ref}=inspectControl({...options,plan,codeHash,directory,roots});
 return {schema_version:'N05-M07-LIVE18-BINDING-0.6',directory,execution_mode:options.executionMode,plan_sha256:plan.plan_sha256,base_plan_sha256:plan.base.plan_sha256,candidate_sha256:codeHash,request:options.requestRef,control:ref,permission:options.authorizationRef??null,local_check:options.localCheckRef??null};
}
function checkCurrentPhaseBody(options,plan,codeHash,{full=true,probe=false}={}){
 const directory=runDirectory(options.directory),roots=[ROOT];
 requireValue(candidateSnapshot().sha256===codeHash,'Current candidate code changed','unavailable');
 inspectPlanBytes(plan);
 const control=inspectControl({...options,plan,codeHash,directory,roots}).control;
 requireValue(control.action==='none'&&control.authorized&&!options.signal?.aborted,'Current live18 control stops execution: '+(options.signal?.aborted?'cancel':control.action),'unavailable');
 if(options.executionMode==='live'||probe){
  inspectLive18LocalProof(options.localCheckRef,codeHash,roots);inspectPermission({...options,plan,codeHash,directory,roots});
  if(!probe)return inspectLive18Environment(options.environmentEvidenceRef,{...options,plan,codeHash,directory,roots,full});
 }
 return null;
}
export function inspectLive18(options){
 const directory=runDirectory(options.directory),store=new ArtifactStore(join(directory,'records')),record={schema_version:'N05-M07-LIVE18-PREFLIGHT-0.6',status:'unavailable',actual_model_calls:0,errors:[],readiness_is_authority:false};let plan,binding,environment;
 try{
  requireValue(Object.keys(options).every(k=>['executionMode','directory','batchId','requestRef','controlFile','authorizationRef','localCheckRef','environmentEvidenceRef','transportFactory','signal','onEvent'].includes(k)),'Unknown live18 option; policy/runtime overrides forbidden');
  requireValue(['live','simulation'].includes(options.executionMode),'Explicit live18 execution mode required');
  requireValue(options.executionMode==='simulation'?typeof options.transportFactory==='function':options.transportFactory===undefined&&options.onEvent===undefined,'Injected live transport/observer forbidden; simulation requires explicit local transport');
  plan=loadLive18Plan();requireValue(plan.batches.some(b=>b.batch_id===options.batchId),'Explicit EP01 EP02 or EP03 required');
  const codeHash=candidateSnapshot().sha256;binding=currentBindings(options,plan,codeHash);environment=checkCurrent(options,plan,codeHash);record.status='passed';record.binding=binding;
 }catch(error){record.status=error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';record.errors.push(error.message);}
 return {record,artifact:store.append('live18-preflight',record),plan,binding,environment};
}

export function checkCurrent(...args){return phaseSync('current.inspect',()=>checkCurrentPhaseBody(...args),{});}

export function inspectLive18LocalProof(...args){return phaseSync('proof.inspect',()=>inspectLive18LocalProofPhaseBody(...args),{});}

export function inspectPermission(...args){return phaseSync('permission.inspect',()=>inspectPermissionPhaseBody(...args),{});}
