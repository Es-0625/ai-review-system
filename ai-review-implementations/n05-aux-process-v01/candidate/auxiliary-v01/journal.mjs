import fs from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {randomUUID} from 'node:crypto';
import {isDeepStrictEqual as same} from 'node:util';
import {observationScope} from '../acceptance-observer-v01/contract.mjs';
import {hash,put,safePath,versions,inspectPlan,environmentShape,sanitizeArgs,requireValue} from './common.mjs';

const handles=new WeakMap(),registrations=new Set();
const errorCode=e=>typeof e?.code==='string'&&/^[A-Z0-9_-]{1,80}$/.test(e.code)?e.code:'UNCLASSIFIED';

// Register in the observed host, never from model output or child declarations.
export function registerAuxiliary(caseId){
 const scope=observationScope();requireValue(scope?.input?.aux_plan,'AUX_SCOPE_REQUIRED');
 const ref=scope.input.aux_plan,bytes=fs.readFileSync(safePath(scope.directory,ref.path));requireValue(hash(bytes)===ref.sha256,'AUX_PLAN_HASH');
 const plan=inspectPlan(JSON.parse(bytes),scope.input),c=plan.cases.find(c=>c.case_id===caseId);requireValue(c,'AUX_UNKNOWN_CASE');
 requireValue(resolve(process.argv[1]??'')===resolve(scope.root,c.owner_source.path)&&scope.input.files.some(p=>resolve(p)===resolve(process.argv[1])),'AUX_CALLER_HOST');
 for(const d of [c.owner_source,c.fixture,c.expectation_ref])requireValue(hash(fs.readFileSync(safePath(scope.root,d.path)))===d.sha256,'AUX_RESOURCE_INTEGRITY');
 const key=scope.directory+'|'+scope.input_sha256+'|'+caseId+'|'+process.pid;requireValue(!registrations.has(key),'AUX_DUPLICATE_REGISTRATION');registrations.add(key);
 const handle=Object.freeze({case_id:caseId});handles.set(handle,{scope,c,plan,plan_sha256:hash(bytes),used:false});return handle;
}

// Captures actual parent events. No process creation occurs in this module.
export function createJournal({directory,intent,clock=()=>performance.now()}){
 fs.mkdirSync(directory);const intentPath=join(directory,'intent.json'),eventPath=join(directory,'events.jsonl');put(intentPath,intent);fs.writeFileSync(eventPath,'',{flag:'wx'});
 const ih=hash(fs.readFileSync(intentPath)),clockId=randomUUID(),errors=[];let seq=0,child=null,spawned=false,closed=false,finished=false,pending=null;
 const append=(event,payload={},beforeSpawn=false)=>{
  const row={schema_version:versions.event,run_id:intent.run_id,shard_id:intent.shard_id,bindings_sha256:intent.bindings_sha256,invocation_id:intent.invocation_id,intent_sha256:ih,owner_pid:intent.owner_pid,owner_clock_id:clockId,owner_monotonic_ms:clock(),seq:seq+1,event,child_pid:child?.pid??null,...payload};
  try{fs.appendFileSync(eventPath,JSON.stringify(row)+'\n');seq++;}catch(e){errors.push({phase:event,code:errorCode(e)});if(beforeSpawn)throw Object.assign(new Error('AUX_INTENT_OR_ATTEMPT_STORAGE'),{code:'AUX_STORAGE'});}
 };
 return Object.freeze({
  attempt(){requireValue(!child&&!finished&&seq===0,'AUX_ATTEMPT_STATE');append('spawn_attempt',{},true);},
  spawnThrow(e){append('spawn_error',{child_pid:null,code:errorCode(e),phase:'spawn_sync'});},
  attach(proc){
   requireValue(!child&&!finished,'AUX_ATTACH_STATE');child=proc;
   proc.once('spawn',()=>{spawned=true;append('spawn_observed',{executable_sha256:intent.executable.sha256});});
   proc.on('error',e=>append(spawned?'process_error':'spawn_error',{child_pid:spawned?proc.pid:null,code:errorCode(e),phase:spawned?'process':'spawn',...(spawned?{control_id:null}:{})}));
   proc.once('exit',(code,signal)=>append('exit_observed',{code,signal}));
   proc.once('close',(code,signal)=>{closed=true;append('close_observed',{child_pid:spawned?proc.pid:null,code,signal});});
  },
  stop(proc,reason,signal='SIGTERM'){
   requireValue(proc===child&&!!child,'AUX_STOP_OWNERSHIP');
   const id=randomUUID();append('control_requested',{control_id:id,reason,signal});
   if(closed){append('control_result',{control_id:id,result:'skipped_already_closed',api_return:null,api_invoked:false});return false;}
   // Preserve this request separately while referring to the pending stop.
   if(pending){append('control_result',{control_id:id,result:'not_sent',api_return:null,api_invoked:false,reused_control_id:pending});return false;}
   try{const result=proc.kill(signal);append('control_result',{control_id:id,result:result?'sent':'not_sent',api_return:result,api_invoked:true});if(result)pending=id;return result;}catch(e){append('control_result',{control_id:id,result:'threw',api_return:null,api_invoked:true,code:errorCode(e)});return false;}
  },
  artifactFailure(e){append('artifact_persistence_failed',{code:errorCode(e)});},
  finish({transport_status=null}={}){
   if(finished)return {already_finalized:true};finished=true;
   let bytes;try{bytes=fs.readFileSync(eventPath);}catch(e){errors.push({phase:'read_final',code:errorCode(e)});return {status:'unavailable',errors:[...errors]};}
   const complete={schema_version:versions.journal,run_id:intent.run_id,shard_id:intent.shard_id,invocation_id:intent.invocation_id,intent_sha256:ih,events_sha256:hash(bytes),events_bytes:bytes.length,last_seq:seq,finalization_count:1,persistence_errors:[...errors],transport_status};
   try{put(join(directory,'journal-complete.json'),complete);return {status:errors.length?'unavailable':'recorded',errors:[...errors]};}catch(e){errors.push({phase:'finalize',code:errorCode(e)});return {status:'unavailable',errors:[...errors]};}
  },
 });
}

export function bindAuxiliary(handle,{executable,args,environment,workingDirectory,artifactDirectory}){
 const state=handles.get(handle);requireValue(state&&!state.used,'AUX_UNREGISTERED_HANDLE');const {scope,c,plan_sha256}=state;
 requireValue(resolve(workingDirectory)===scope.root,'AUX_WORKSPACE');
 requireValue(resolve(executable)===resolve(c.executable.path),'AUX_EXECUTABLE');
 if(c.executable.target_kind==='authored_missing_target')requireValue(!fs.existsSync(executable),'AUX_MISSING_TARGET_EXISTS');
 else requireValue(resolve(executable)===resolve(process.execPath)&&hash(fs.readFileSync(executable))===c.executable.sha256,'AUX_EXECUTABLE_HASH');
 const normalized=sanitizeArgs(args,scope.root,artifactDirectory);requireValue(same(normalized,c.argv_template)&&hash(JSON.stringify(normalized))===c.argv_shape,'AUX_ARGV_SHAPE');
 requireValue(resolve(args[0])===resolve(scope.root,c.fixture.path),'AUX_SCRIPT_TARGET');
 requireValue(resolve(scope.root,c.artifact_rel)===resolve(artifactDirectory),'AUX_ARTIFACT');safePath(scope.root,c.artifact_rel,{missing:true});
 requireValue(same(environmentShape(environment,c.environment.profile),c.environment),'AUX_ENVIRONMENT');
 for(const d of [c.owner_source,c.fixture,c.expectation_ref])requireValue(hash(fs.readFileSync(safePath(scope.root,d.path)))===d.sha256,'AUX_RESOURCE_INTEGRITY');
 const aux=join(scope.directory,'aux');if(!fs.existsSync(aux))fs.mkdirSync(aux);safePath(scope.directory,'aux',{directory:true});
 const id='aux-'+randomUUID();state.used=true;
 const intent={schema_version:versions.intent,run_id:scope.input.bindings.run_id,shard_id:scope.input.shard_id,bindings_sha256:scope.input.bindings_sha256,input_sha256:scope.input_sha256,plan_sha256,scope:scope.input.execution_context.scope,invocation_id:id,case_id:c.case_id,owner_pid:process.pid,role:c.role};
 for(const k of ['owner_source','executable','fixture','environment','argv_shape','artifact_rel','expectation_ref'])intent[k]=c[k];
 return createJournal({directory:join(aux,id),intent});
}
