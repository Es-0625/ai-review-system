import assert from 'node:assert/strict';
import {mkdirSync,existsSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {runBaselineTurn} from './turn.mjs';
import {createControlMonitor} from '../general-m07-candidate-proposal-v02/candidate/evaluation/control-monitor.mjs';
import {inspectControl} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {ArtifactStore,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {strictParse} from '../wholeflow-baseline-proposal-v02/contracts.mjs';

// Reuses the existing monitor cadence. No execution deadline, budget cap or retry is added.
export async function runMonitoredBaselineTurn(options){
 const directory=resolve(options.directory),monitorDirectory=directory+'.control';
 assert.ok(!existsSync(directory)&&!existsSync(monitorDirectory),'Each monitored turn must use a fresh directory');
 mkdirSync(dirname(monitorDirectory),{recursive:true});mkdirSync(monitorDirectory);
 const store=new ArtifactStore(monitorDirectory),roots=[...options.roots,monitorDirectory];
 let input=null;try{input=strictParse(options.inputBytes);}catch{/* The inner runner records the exact malformed input. */}
 const manifest={request_identity:{request_id:input?.request_id,accepted_revision:options.revision??1}};
 const inspect=control=>inspectControl({manifest,control,roots,executionMode:options.executionMode});
 const observations=[];let current=null,latch=null,lastKey=null,currentArgs={input,revision:options.revision??1},syncPhase='external_control_sync';
 function remember(value,channel){
  const checked=inspect(value),key=JSON.stringify({control:value?Object.fromEntries(Object.entries(value).filter(([k])=>k!=='observed_at')):null,status:checked.row.status,reason:checked.reason_code});
  if(key!==lastKey){lastKey=key;observations.push(store.append('control-observation',{input_sha256:sha256(options.inputBytes),channel,control:structuredClone(value),check:checked}));}
  if(checked.row.status!=='passed'&&(latch===null||value?.control==='cancel'&&latch.value?.control!=='cancel'))latch={value:structuredClone(value)};
 }
 function cancellationSnapshot(){
  const value=current?structuredClone(current):{revision:options.revision??1,control:'none',pending_change:false,pending_block:true,next_review_authorized:false,authorization_ref:null,
   observed_at:new Date().toISOString(),input_status:'missing',budget:input?.operating_context?.budget_mode==='enforced'?{mode:'enforced',status:'unconfigured',policy_ref:null}:{mode:'record_only',status:'not_applicable',policy_ref:null}};
  value.control='cancel';return value;
 }
 function readExternal(){
  if(options.signal?.aborted){current=cancellationSnapshot();remember(current,'explicit_source_signal');return structuredClone(current);}
  if(current!==null)remember(current,'previous_async_observation');
  const update=options.finalCurrentProvider({...currentArgs,phase:syncPhase});
  if(update?.then){Promise.resolve(update).catch(()=>{});throw new Error('Final control provider must be synchronous');}
  current=structuredClone(update??null);remember(current,'synchronous_current_source');
  return structuredClone(latch?latch.value:current);
 }
 const monitor=createControlMonitor({signal:options.signal,enabled:true,readCurrent:readExternal,readPriority:readExternal,
  updateCurrent:checkpoint=>options.currentProvider({...currentArgs,phase:checkpoint}),
  applyUpdate:update=>{current=structuredClone(update??null);remember(current,'asynchronous_current_source');},inspect});
 const failedObservation=error=>{observations.push(store.append('control-observation-error',{input_sha256:sha256(options.inputBytes),message:error.message}));return options.signal?.aborted?cancellationSnapshot():null;};
 try{
  const semanticProvider=typeof options.semanticProvider==='function'?Object.assign(args=>monitor.track(()=>options.semanticProvider({...args,signal:monitor.signal})),{stats:options.semanticProvider.stats}):options.semanticProvider;
  const outcome=await runBaselineTurn({...options,roots,signal:monitor.signal,semanticProvider,
   currentProvider:async args=>{currentArgs=args;syncPhase='sync_'+args.phase;try{return await monitor.observe(args.phase);}catch(error){return failedObservation(error);}},
   finalCurrentProvider:args=>{currentArgs=args;syncPhase=args.phase;try{return monitor.snapshot();}catch(error){return failedObservation(error);}},
   transportFactory:async args=>{const transport=await options.transportFactory(args);return {...transport,invoke:request=>monitor.track(()=>transport.invoke(request))};}});
  monitor.dispose();
  const ref=store.append('monitor-result',{schema_version:'M1-BASELINE-MONITOR-0.1',source:'existing_createControlMonitor_unchanged',
   input_sha256:sha256(options.inputBytes),outcome:outcome.artifact,observations,disposed:true,interrupted:monitor.interrupted,
   actual_model_calls:outcome.result.actual_model_calls,whole_execution_deadline_ms:null,automatic_retries:0,user_final:'not_run',approval_expanded:false});
  return {...outcome,monitor_artifact:ref};
 }catch(error){
  store.append('monitor-wrapper-failure',{message:error.message,actual_model_calls:null,observations,automatic_retries:0});throw error;
 }finally{monitor.dispose();}
}
