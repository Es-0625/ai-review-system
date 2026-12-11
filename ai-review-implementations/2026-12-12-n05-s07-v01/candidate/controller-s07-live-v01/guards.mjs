import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {inspectOperationalProvenance} from '../controller-v06/provenance.mjs';
import {CURRENT_REQUEST_PATH as LEGACY_REQUEST} from '../controller-v05/preflight.mjs';
import {ROOT,requireValue,readJSON,inspectPlanBytes,runDirectory,CURRENT_REQUEST_PATH} from './plan.mjs';
import {inspectLive18Environment} from './environment-proof.mjs';
import {inspectLive18LocalProof} from './local-proof.mjs';
export const closed=(value,keys)=>value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join(',')===[...keys].sort().join(',');
export function inspectControl({controlFile,plan,codeHash,directory,requestRef,roots=[ROOT],signal}){
 requireValue(typeof controlFile==='string'&&controlFile.trim(),'Current explicit control file missing','unavailable');
 const loaded=readPath(controlFile,{roots}),control=strictParse(loaded.bytes);
 requireValue(closed(control,['schema_version','action','authorized','revision','plan_sha256','candidate_sha256','directory','request'])&&control.schema_version==='N05-M07-LIVE18-CONTROL-0.6'&&['none','pause','cancel','change'].includes(control.action)&&typeof control.authorized==='boolean'&&control.revision===1&&control.plan_sha256===plan.plan_sha256&&control.candidate_sha256===codeHash&&control.directory===resolve(directory)&&equal(control.request,requestRef),'Current live18 control malformed/stale','unavailable');
 readArtifact(requestRef,{roots});return {control:signal?.aborted?{...control,action:'cancel'}:control,ref:loaded.descriptor};
}
/** This descriptor records a captured user message; it cannot authenticate its
 * human origin by itself. Operators must preserve the actual approved message.
 * Current/local/historical messages and explicitly synthetic material are denied. */
export function inspectPermission({authorizationRef,plan,codeHash,directory,controlFile,requestRef,localCheckRef,environmentEvidenceRef,roots=[ROOT]}){
 inspectOperationalProvenance({directory,authorizationRef,requestRef,localCheckRef,environmentEvidenceRef});
 requireValue(authorizationRef,'Explicit current live18 permission missing','unavailable');const a=readJSON(authorizationRef,roots);
 requireValue(closed(a,['schema_version','source_kind','user_message','authorization_quote','live_evaluation','environment_probe','planned','generation_calls','batch_ids','automatic_next_batch','automatic_retries','scope','plan_sha256','base_plan_sha256','candidate_sha256','directory','control','local_check'])&&a.schema_version==='N05-M07-LIVE18-PERMISSION-0.6'&&a.source_kind==='explicit_user_message'&&a.live_evaluation===true&&a.environment_probe===true&&a.planned===18&&a.generation_calls===0&&a.automatic_next_batch===false&&a.automatic_retries===0&&a.scope===plan.manifest.scope&&equal(a.batch_ids,['EP01','EP02','EP03']),'Explicit live18 permission schema/scope differs');
 requireValue(a.plan_sha256===plan.plan_sha256&&a.base_plan_sha256===plan.base.plan_sha256&&a.candidate_sha256===codeHash&&a.directory===resolve(directory)&&equal(a.user_message,requestRef)&&equal(a.local_check,localCheckRef),'Permission current request/code/plan/directory/proof differs');
 const control=readPath(controlFile,{roots}).descriptor;requireValue(equal(a.control,control),'Permission current control changed','unavailable');
 const bytes=readArtifact(a.user_message,{roots}),message=bytes.toString('utf8');
 for(const file of [CURRENT_REQUEST_PATH,LEGACY_REQUEST,join(ROOT,'records/current-user-request.md'),join(ROOT,'records/live-connection-v01/current-user-request.md'),join(ROOT,'records/connection-v01/current-user-request.md')]){const old=readPath(file,{roots:[ROOT]});requireValue(a.user_message.sha256!==old.descriptor.sha256&&resolve(a.user_message.record_ref)!==resolve(file),'Local-only or historical request cannot be real authority');}
 requireValue(typeof a.authorization_quote==='string'&&a.authorization_quote.trim().length>0&&message.includes(a.authorization_quote),'Captured user message lacks the exact explicit live18 authority statement');return a;
}
export function currentBindings(options,plan,codeHash){
 const directory=runDirectory(options.directory),roots=[ROOT],{ref}=inspectControl({...options,plan,codeHash,directory,roots});
 return {schema_version:'N05-M07-LIVE18-BINDING-0.6',directory,execution_mode:options.executionMode,plan_sha256:plan.plan_sha256,base_plan_sha256:plan.base.plan_sha256,candidate_sha256:codeHash,request:options.requestRef,control:ref,permission:options.authorizationRef??null,local_check:options.localCheckRef??null};
}
export function checkCurrent(options,plan,codeHash,{full=true,probe=false}={}){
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
