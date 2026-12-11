import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createTiming} from '../latency-v01/timing.mjs';
import {requireLiveScope} from './scope.mjs';
export {INSTALLED_RUNTIME} from './runtime-operations.mjs';
import {verifyRuntimeSelection,withIsolatedHome} from './runtime-operations.mjs';
import {runAppServer} from './appserver.mjs';
export async function runIsolatedAppServer(options){
 options={...options,...requireLiveScope(options)};
 const timing=options.timing??createTiming();let isolationStage;
 let response,runtime,isolation,invoked=false;
 try{
  if(await options.beforeDispatch()!==true||options.finalCheck()!==true)throw new Error('Current operational gate blocked before runtime access');
  runtime=await verifyRuntimeSelection(options.runtimeSelection,timing);
  isolationStage=timing.start('isolation_prepare');
  const run=await withIsolatedHome({authSource:options.authSource},async context=>{
   isolationStage.end();
   invoked=true;
   response=await runAppServer({...options,timing,executable:runtime.executable,prefixArgs:runtime.prefixArgs??[],provider:{},workingDirectory:context.workingDirectory,environment:context.environment,secrets:context.secrets,verifyEnvironment:true});
   return response;
  });
  isolation=run.isolation;
  const record={kind:'isolated_runtime_observation',runtime,isolation,probe_only:options.probeOnly===true,transport_record:response.transport.record_ref,evaluation_model_calls:response.transport.turn_start_dispatch_count};
  const file=join(options.artifactDirectory,'runtime-observation.json');await writeFile(file,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
  response.runtimeObservation={...record,record_ref:file};response.timing=timing.snapshot();return response;
 }catch(error){
  isolationStage?.end('failed');error.timing=timing.snapshot();if(error.response)error.response.timing=error.timing;
  isolation=error.isolation??isolation??null;
  // Keep low-level bytes/accounting if cleanup or authentication verification failed.
  if(response&&!error.response){error.response=response;error.record=response.transport;error.outputBytes=response.outputBytes;}
  if(!invoked&&!error.record){error.record={kind:'codex_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,start_uncertain:false,preparation_failed:true};error.response={outputBytes:null,transport:error.record,usage:null};}
  error.runtimeObservation={runtime:runtime??null,isolation};if(error.response)error.response.timing=error.timing;throw error;
 }
}
