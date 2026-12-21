import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {currentControl} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

// Only file identities and options cross the Worker boundary. Execution functions
// stay in the parent; the inspection worker can never dispatch model calls.
const KEYS=['roots','executionMode','planRef','sourceManifestRef','controlFile',
 'permissionRef','simulationEvidenceRef','formalCore','localProofRef','environmentRef','runtimeSelection','policyRef','wiringRef'];
export async function inspectExecutionAsync(args,{environmentRequired=true,onObservation,subject=null}={}){
 assert.ok(['simulation','live'].includes(args.executionMode));
 if(args.executionMode==='live'){
  assert.equal(args.localRunnerFactory,undefined);assert.equal(args.simulationEvidenceRef,undefined);
 }else assert.equal(typeof args.localRunnerFactory,'function');
 const start=performance.now(),observations=[];let worker,threadId=null,exitCode=null,exitObserved=false;
 const binding={plan:structuredClone(args.planRef),permission:structuredClone(args.permissionRef),source_manifest:structuredClone(args.sourceManifestRef),execution_mode:args.executionMode,subject:structuredClone(subject)};
 if(subject)readArtifact(subject.conversation,{roots:args.roots});
 let answer=null,failure=null,terminating=false,finished=false,polls=0;
 const record=(event,details={})=>{const value={event,elapsed_ms:performance.now()-start,...details};observations.push(value);onObservation?.(value);};
 const audit=status=>({schema_version:'M1-WHOLEFLOW-INSPECTION-0.1',status,binding,thread_id:threadId,
  exit_observed:exitObserved,exit_code:exitCode,termination_requested:terminating,control_polls:polls,
  cached_result_used:false,inspection_deadline_ms:null,actual_model_calls:0,observations});
 const failEarly=error=>{error.inspection=audit('failed');throw error;};
 if(args.signal?.aborted)return failEarly(new Error('Inspection cancelled before Worker creation',{cause:args.signal.reason}));
 try{const c=currentControl(args.controlFile,args);assert.equal(c.authorized,true);assert.equal(c.action,'none');}
 catch(error){return failEarly(error);}
 const payload=Object.fromEntries(KEYS.filter(k=>args[k]!==undefined).map(k=>[k,args[k]]));
 return new Promise((resolve,reject)=>{
  let timer;
  const stop=error=>{
   failure??=error;
   if(worker&&!exitObserved&&!terminating){terminating=true;record('termination_requested');worker.terminate().catch(e=>{failure??=e;record('termination_error',{message:e.message});});}
  };
  const abort=()=>stop(new Error('Inspection cancelled by current execution control',{cause:args.signal?.reason}));
  const settle=()=>{
   if(finished)return;finished=true;clearInterval(timer);args.signal?.removeEventListener('abort',abort);
   if(!failure&&(!answer||!exitObserved||exitCode!==0))failure=new Error('Inspection Worker exited without a complete successful result');
   if(!failure&&subject)try{readArtifact(subject.conversation,{roots:args.roots});}catch(error){failure=error;}
   const inspection=audit(failure?'failed':'passed');
   if(failure){failure.inspection=inspection;reject(failure);}else resolve({...answer,inspection});
  };
  try{
   worker=new Worker(new URL('./inspection-worker-entry.mjs',import.meta.url),{workerData:{args:payload,environmentRequired},execArgv:[]});
   threadId=worker.threadId;record('worker_created',{thread_id:threadId});
   worker.on('message',message=>{
    try{
     if(message.kind==='ready'){
      record('inspection_ready');
      if(args.signal?.aborted){abort();return;}
      const c=currentControl(args.controlFile,args);assert.equal(c.authorized,true);assert.equal(c.action,'none');
      if(!terminating)worker.postMessage({kind:'inspect'});
     }else if(message.kind==='result'){
      record('inspection_result',{status:message.value.status});if(!terminating)answer=message.value;
     }else if(message.kind==='failure'){
      failure??=Object.assign(new Error(message.error.message),{code:message.error.code});record('inspection_failed',{code:message.error.code??null});
     }else stop(new Error('Unknown inspection Worker message'));
    }catch(error){stop(error);}
   });
   worker.once('error',error=>{failure??=error;record('worker_error',{message:error.message});});
   worker.once('exit',code=>{exitObserved=true;exitCode=code;record('worker_exit',{code});settle();});
   args.signal?.addEventListener('abort',abort,{once:true});
   timer=setInterval(()=>{
    try{polls++;const c=currentControl(args.controlFile,args);if(!c.authorized||c.action!=='none')stop(new Error('Inspection control changed while Worker was running'));}
    catch(error){stop(error);}
   },25);
   if(args.signal?.aborted)abort();
  }catch(error){failure??=error;if(worker)stop(error);else settle();}
 });
}
