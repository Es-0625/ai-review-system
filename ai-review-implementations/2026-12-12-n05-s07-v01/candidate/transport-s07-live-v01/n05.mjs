import {requireLiveScope} from './scope.mjs';
const operationalTransports=new WeakSet();
export const isOperationalTransport=transport=>operationalTransports.has(transport);
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {runAppServer} from './appserver.mjs';
import {runIsolatedAppServer} from './runtime.mjs';
import {sha256,TransportError,redactDiagnosticText} from '../transport/codex.mjs';

const jsonBytes=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
const count=value=>Number.isInteger(value)&&value>=0?value:null;
const descriptor=(record_ref,bytes)=>({record_ref,sha256:sha256(bytes),bytes:bytes.length});
const transportName=mode=>mode==='live'?'codex_app_server_transport':'synthetic_app_server_transport';
function coded(message,code){const error=new Error(message);error.code=code;return error;}

/**
 * A network-capable transport is inert until invoke receives the factory's explicit
 * liveAuthorized:true. The workflow must also verify its current authorization.
 * Simulation has no default runner: callers must supply a local fixture runner.
 */
export function createN05Transport({executionMode,artifactDirectory,workingDirectory,runner,liveAuthorized,runtimeSelection,operationalCapability}={}){
 if(executionMode==='live'&&runner!==undefined)throw new TypeError('Injected operational runtime runner forbidden');
 if(executionMode==='live'){
  requireLiveScope({liveAuthorized,operationalCapability,probeOnly:false});
 }
 if(!['live','simulation'].includes(executionMode))throw new TypeError('executionMode must be live or simulation');
 if(executionMode==='simulation'&&(typeof runner!=='function'||runner===runAppServer||runner===runIsolatedAppServer))throw new TypeError('Simulation requires an explicit local runner; the live runner is not allowed');
 if(runner!==undefined&&typeof runner!=='function')throw new TypeError('runner must be a function');
 if(typeof artifactDirectory!=='string'||typeof workingDirectory!=='string')throw new TypeError('artifactDirectory and workingDirectory are required');
 if(executionMode==='live'&&runner===undefined&&!runtimeSelection)throw new TypeError('Explicit runtime selection required for default live transport');
 const execute=runner??runIsolatedAppServer;
 const directory=path.resolve(artifactDirectory);

 const transport={kind:executionMode==='live'?'live_model':'local_simulation',async invoke({inputBytes,input_sha256,system,outputSchema,signal,onEvent,beforeDispatch,finalCheck}={}){
  const started=performance.now();
  let modelInput=null,wrapperInput=null,instructions=null,outputBytes=null,runnerResponse=null,source=null,sourceRef=null,error=null,observedUsage=null;
  let runnerInvoked=false,acceptEvents=false,observedDispatch=0;
  const events=[],hooks=[];
  const record={schema_version:'N05-TRANSPORT-0.1',kind:transportName(executionMode),execution_mode:executionMode,status:'failed',started_at:new Date().toISOString(),ended_at:null,elapsed_ms:null,input_sha256:input_sha256??null,received_input_sha256:null,wrapper_input_sha256:null,instructions_sha256:null,output_present:false,output_sha256:null,automatic_retries:0,runner_invoked:false,spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,start_uncertain:false,actual_model_calls:0,simulated_model_calls:0,model_call_count_source:'turn/start dispatch; backend execution is not independently confirmed',source_transport_record:null,source_transport_observation:null,events,error:null};
  await mkdir(path.dirname(directory),{recursive:true});
  await mkdir(directory); // A run directory is single use. Existing evidence is never overwritten.
  const save=async(name,bytes)=>{const record_ref=path.join(directory,name);await writeFile(record_ref,bytes,{flag:'wx'});return descriptor(record_ref,bytes);};
  const forwardEvent=event=>{
   if(!acceptEvents)return Promise.resolve();
   if(event?.type==='turn_started'){
    observedDispatch=Math.max(observedDispatch+1,count(event.dispatch_count)??0);
    events.push({type:'turn_started',method:event.method??'turn/start',dispatch_count:observedDispatch,acknowledged:event.acknowledged===true,dispatched_at:event.dispatched_at??null});
   }
   // The runner awaits this outside its raw stream listener. Also track the promise
   // so an injected runner cannot finish while an already-started barrier is pending.
   const hook=Promise.resolve().then(()=>onEvent?.(event));
   hooks.push(hook);hook.catch(()=>{});return hook;
  };

  try{
   if(!(inputBytes instanceof Uint8Array))throw coded('inputBytes must be exact supplied JSON bytes','INVALID_INPUT_BYTES');
   modelInput=Buffer.from(inputBytes);
   record.received_input_sha256=sha256(modelInput);
   await save('model-input.raw.json',modelInput);
   if(record.received_input_sha256!==input_sha256)throw coded('input_sha256 differs from exact supplied ModelInput bytes','INPUT_HASH_MISMATCH');
   if(executionMode==='live'&&liveAuthorized!==true)throw coded('Live model transport requires current explicit authorization','LIVE_AUTHORIZATION_REQUIRED');
   if(signal?.aborted)throw coded('Cancelled before runner invocation','CANCELLED');
   if(typeof system!=='string'||!outputSchema||typeof outputSchema!=='object')throw coded('system and outputSchema are required','INVALID_PROMPT_PACKAGE');
   // Reject invalid UTF-8 rather than silently changing it when JSONL encodes text.
   JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(modelInput));
   wrapperInput=Buffer.concat([Buffer.from(`INPUT_SHA256=${record.received_input_sha256}\n\n`),modelInput]);
   instructions=system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(outputSchema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
   record.wrapper_input_sha256=sha256(wrapperInput);record.instructions_sha256=sha256(instructions);
   await save('request-wrapper.raw.txt',wrapperInput);
   await save('instructions.txt',Buffer.from(instructions));
   if(executionMode==='live')({signal,beforeDispatch,finalCheck}=requireLiveScope({liveAuthorized,operationalCapability,probeOnly:false}));
   runnerInvoked=true;acceptEvents=true;
   try{
    runnerResponse=await execute({inputBytes:wrapperInput,model_input_sha256:record.received_input_sha256,artifactDirectory:path.join(directory,'app-server'),workingDirectory,instructions,signal,onEvent:forwardEvent,runtimeSelection,beforeDispatch,finalCheck,liveAuthorized,operationalCapability});
   }catch(cause){
    error=cause;runnerResponse=cause.response??null;
    record.runtime_observation=cause.runtimeObservation??null;
    record.timing=cause.timing??runnerResponse?.timing??null;
    observedUsage=runnerResponse?.usage??cause.usage??null;
    record.runner_error={code:cause.code??'TRANSPORT_ERROR',message:redactDiagnosticText(cause.message??String(cause))};
    source=runnerResponse?.transport??cause.record??cause.transport??null;
    outputBytes=runnerResponse?.outputBytes??cause.outputBytes??null;
   }finally{acceptEvents=false;}
   for(const result of await Promise.allSettled(hooks))if(result.status==='rejected')error??=result.reason;
   record.runtime_observation??=runnerResponse?.runtimeObservation??null;
   record.timing??=runnerResponse?.timing??null;
   source??=runnerResponse?.transport??null;
   observedUsage??=runnerResponse?.usage??null;
   outputBytes??=runnerResponse?.outputBytes??null;
   if(outputBytes!==null){
    if(!(outputBytes instanceof Uint8Array))throw coded('Runner outputBytes must preserve raw bytes','INVALID_OUTPUT_BYTES');
    outputBytes=Buffer.from(outputBytes);
   }
   if(!error&&source?.status&&source.status!=='completed')error=coded('Runner reported a non-completed transport status','TRANSPORT_NOT_COMPLETED');
   if(!error&&outputBytes===null)error=coded('Runner completed without raw output bytes','MISSING_RAW_OUTPUT');
  }catch(cause){error??=cause;}
  finally{acceptEvents=false;}

  if(signal?.aborted)error=coded('Cancelled by caller','CANCELLED');
  record.runner_invoked=runnerInvoked;
  record.usage=observedUsage;
  record.spawn_count=runnerInvoked?count(source?.spawn_count):0;
  const dispatched=runnerInvoked?(count(source?.turn_start_dispatch_count)??(observedDispatch||null)):0;
  const acknowledged=runnerInvoked?count(source?.turn_start_acknowledged_count):0;
  record.turn_start_dispatch_count=dispatched;record.turn_start_acknowledged_count=acknowledged;
  record.start_uncertain=source?.start_uncertain===true||dispatched===null||(dispatched>0&&(acknowledged===null||acknowledged<dispatched));
  record.actual_model_calls=executionMode==='live'?dispatched:0;
  record.simulated_model_calls=executionMode==='simulation'?dispatched:0;
  record.status=signal?.aborted||source?.status==='cancelled'?'cancelled':error?'failed':'completed';
  record.error=error?{code:error.code??'TRANSPORT_ERROR',message:redactDiagnosticText(error.message??String(error))}:null;
  record.output_present=outputBytes!==null;record.output_sha256=outputBytes===null?null:sha256(outputBytes);
  record.output_persisted=false;record.persistence_errors=[];record.record_persisted=false;
  const persistenceFailure=(name,cause)=>{
   const message=redactDiagnosticText(cause.message??String(cause));
   record.persistence_errors.push({artifact:name,code:cause.code??null,message});
   record.status=record.status==='cancelled'||signal?.aborted?'cancelled':'failed';
   error??=coded(`Failed to persist transport artifact: ${name}`,'ARTIFACT_PERSISTENCE_ERROR');
   record.error??={code:error.code??'ARTIFACT_PERSISTENCE_ERROR',message:redactDiagnosticText(error.message??String(error))};
  };
  const persist=async(name,bytes)=>{try{return await save(name,bytes);}catch(cause){persistenceFailure(name,cause);return null;}};
  if(outputBytes!==null)record.output_persisted=(await persist('output.raw.json',outputBytes))!==null;
  if(source&&typeof source==='object'){
   // Keep the runner's immutable source record, rather than substituting a parsed copy.
   if(typeof source.record_ref==='string'){
    try{const sourceBytes=await readFile(source.record_ref);sourceRef=descriptor(path.resolve(source.record_ref),sourceBytes);}
    catch(cause){persistenceFailure('source_transport_record',cause);}
   }else sourceRef=await persist('source-transport.json',jsonBytes(source));
   record.source_transport_observation=source;
  }
  record.source_transport_record=sourceRef;
  record.ended_at=new Date().toISOString();record.elapsed_ms=performance.now()-started;
  record.record_persisted=true;
  let recordRef=await persist('transport.json',jsonBytes(record));
  record.record_persisted=recordRef!==null;
  // A cancellation arriving during persistence must not turn into a successful receipt.
  if(signal?.aborted&&record.status!=='cancelled'){
   error=coded('Cancelled during artifact persistence','CANCELLED');record.status='cancelled';record.error={code:error.code,message:error.message};record.prior_transport_record=recordRef;
   record.record_persisted=true;
   recordRef=await persist('transport-cancelled-after-write.json',jsonBytes(record));
   record.record_persisted=recordRef!==null;
  }
  const response={outputBytes,received_input_sha256:record.received_input_sha256,transport:record.kind,actual_model_calls:record.actual_model_calls,simulated_model_calls:record.simulated_model_calls,usage:observedUsage,transport_record:recordRef,timing:record.timing??null,status:record.status};
  if(record.status!=='completed'){
   const failure=new TransportError(record.error?.message??'N05 transport failed',{...record,record_ref:recordRef?.record_ref??null},response);
   failure.code=record.error?.code??'TRANSPORT_ERROR';failure.cause=error;throw failure;
  }
  return response;
 }};
 if(executionMode==='live'){operationalTransports.add(transport);Object.freeze(transport);}
 return transport;
}
