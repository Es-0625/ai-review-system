import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {ArtifactStore,guardOutputTree,mkdirOutput as mkdirSync,writeOutput as writeFileSync,unlinkOutput as unlinkSync} from '../controller-v06/storage.mjs';
import {reserveFinalization,commitFinalization} from './finalization.mjs';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
import {createN05Transport} from '../transport-latency-v01/n05.mjs';
import {evaluateControllerSource} from './provider.mjs';
import {subjectsOf} from '../controller-v05/plan.mjs';
import {ROOT,requireValue,runDirectory} from '../controller-v06/plan.mjs';
import {inspectLive18} from './conditions.mjs';
import {emptyRow,readBatch,callTotal,untouched,inspectScope,hasModelHistory} from './evidence.mjs';
const batchEvidenceStatus=checked=>checked.finalization?.status==='failed'||checked.errors.some(error=>error.status==='failed')||checked.rows.some(row=>row.validity==='failed')?'failed':'unavailable';
/** Exactly one explicit batch. No automatic retry or next-batch transition. */
async function runLive18BatchPhaseBody(options){
 const directory=runDirectory(options.directory),store=new ArtifactStore(join(directory,'records'));
 const result={schema_version:'N05-M07-LIVE18-RUN-0.6',batch_id:options.batchId,execution_mode:options.executionMode,source_kind:options.executionMode==='live'?'model_transport':'authored_synthetic_simulation',status:'on_hold',validity:'unavailable',rows:[],...untouched,actual_model_calls:0,simulated_model_calls:0,generation_model_calls:0,automatic_retry:false,automatic_next_batch:false,semantic_accuracy:options.executionMode==='live'?'not_established_by_automatic_checks':'not_evaluated_simulation_only',errors:[],artifact:null,cache_reverified:false};
 if(['EP01','EP02','EP03'].includes(options.batchId)&&hasModelHistory(directory,options.batchId))result[options.executionMode==='live'?'actual_model_calls':'simulated_model_calls']=null;
 let monitor,locked=false,cleanupAttempted=false,lockReleased=false,transaction=null,expectedCompletion=null,dispatched=false,selectedBatchRechecked=false;const currentSlots=new Set();const lock=join(directory,'.live18.lock');
 try{
  const pre=await inspectLive18(options);monitor=pre.monitor;result.preflight=pre.artifact;
  const plan=pre.plan,batch=plan?.batches.find(b=>b.batch_id===options.batchId);if(batch)result.rows=batch.schedule.map(emptyRow);
  if(pre.record.status!=='passed'){
   result.validity=pre.record.status;result.errors.push(...pre.record.errors);
   // A readiness failure after an earlier attempt cannot erase that attempt's
   // potentially unknown accounting by publishing zero.
   if(batch&&hasModelHistory(directory,batch.batch_id))result[options.executionMode==='live'?'actual_model_calls':'simulated_model_calls']=null;
   return persist();
  }
  const {binding}=pre;result.binding=binding;
  writeFileSync(lock,jsonBytes({binding,batch_id:batch.batch_id}),{flag:'wx'});locked=true;
  await monitor.gate('before_predecessor_check');
  // All prior batches are independently reread. Simulation provenance cannot
  // satisfy a live binding, even when every authored answer looks valid.
  for(const prior of plan.batches.slice(0,plan.batches.indexOf(batch))){
   const checked=readBatch({directory,batch:prior,plan,binding,executionMode:options.executionMode});
   // Retain an observed failure even if writing its diagnostic record fails
   // before the admission assertion can run.
   if(!checked.complete&&batchEvidenceStatus(checked)==='failed')result.validity='failed';
   store.append('live18-predecessor-check',{batch_id:prior.batch_id,...checked});requireValue(checked.complete,'Predecessor '+prior.batch_id+' missing/failed/partial/unknown: '+checked.errors.map(x=>x.error).join(' | '),batchEvidenceStatus(checked));
  }
  const cached=readBatch({directory,batch,plan,binding,executionMode:options.executionMode});result.rows=cached.rows;selectedBatchRechecked=true;expectedCompletion=cached.finalization?.completion??null;
  if(cached.attempted){
   requireValue(cached.complete,'Existing failed/unknown/partial batch forbids replay: '+cached.errors.map(x=>x.error).join(' | '),batchEvidenceStatus(cached));result.cache_reverified=true;
  }else{
   const batchDirectory=join(directory,'batches',batch.batch_id);mkdirSync(batchDirectory,{recursive:true});
   const conditions=store.append('live18-batch-conditions',{binding,batch_id:batch.batch_id,environment:options.environmentEvidenceRef??null});
   writeFileSync(join(batchDirectory,'attempt-start.json'),jsonBytes({schema_version:'N05-M07-LIVE18-ATTEMPT-0.6',binding,batch_id:batch.batch_id,conditions}),{flag:'wx'});
   let halted=false;
   for(const [index,slot] of batch.schedule.entries()){
    if(halted)continue;
    const slotDirectory=join(directory,'batches',batch.batch_id,'slots',slot.slot_id),source=plan.base.sources.find(s=>s.source_id===slot.source_id);
    let row={...emptyRow(slot),status:'failed',validity:'unavailable',protocol:'m07-0.5',source_kind:options.executionMode==='live'?'model_transport':'local_transport',subjects:subjectsOf(source)},startedRef=null;
    try{
     await monitor.gate('before_slot');guardOutputTree(slotDirectory);mkdirSync(slotDirectory,{recursive:true});const started=join(slotDirectory,'started.json');writeFileSync(started,jsonBytes({slot,binding,conditions}),{flag:'wx'});startedRef=readPath(started,{roots:[ROOT]}).descriptor;
     const transport=options.executionMode==='simulation'?options.transportFactory({slot,directory:join(slotDirectory,'transport'),executionMode:'simulation'}):createN05Transport({executionMode:'live',artifactDirectory:join(slotDirectory,'transport'),workingDirectory:directory,runtimeSelection:pre.environment.environment.runtime_selection,liveAuthorized:true});
     dispatched=true;Object.assign(row,await evaluateControllerSource({source,plan:plan.base,executionMode:options.executionMode,transport,directory:join(slotDirectory,'meaning'),roots:[ROOT],monitor,onEvent:event=>options.onEvent?.({...event,slot})}));
     if(row.status==='completed')inspectScope(row,source,plan);
     await monitor.gate('before_slot_publication');
    }catch(error){row.error=error.message;row.errors=[...(row.errors??[]),error.message];row.status=monitor.interrupted?monitor.terminal():'failed';row.validity=row.validity==='failed'?'failed':error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';row.assessment=null;row.scoped_decisions=null;row.halt_remaining=true;}
    if(row.status!=='completed'||row.validity!=='passed'){halted=true;row.halt_remaining=true;row.halt_reason='First failed unknown or interrupted slot; no continuation';}
    result.rows[index]=row;currentSlots.add(slot.slot_id);
    if(startedRef){const slotStore=new ArtifactStore(slotDirectory),resultRef=slotStore.append('live18-slot-result',row);writeFileSync(join(slotDirectory,'finished.json'),jsonBytes({start_sha256:startedRef.sha256,result:resultRef}),{flag:'wx'});}
   }
   // Full current evidence verification precedes a batch-level passing result.
   if(result.rows.every(r=>r.status==='completed')){
    const checked=readBatch({directory,batch,plan,binding,executionMode:options.executionMode,requireCompleted:false});result.rows=checked.rows;requireValue(checked.complete,'Fresh batch evidence recomputation failed: '+checked.errors.map(x=>x.error).join(' | '));
   }
  }
  await monitor.gate('before_batch_publication');
  result.status=result.rows.every(r=>r.status==='completed'&&r.validity==='passed')?'finished':'on_hold';result.validity=result.status==='finished'?'passed':result.rows.some(r=>r.validity==='failed')?'failed':'unavailable';
 }catch(error){result.errors.push(error.message);result.status=monitor?.interrupted?monitor.terminal():'on_hold';result.validity=result.validity==='failed'||result.rows.some(r=>r.validity==='failed')?'failed':error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';}
 finally{/* The lock and monitor remain held through immutable publication. */}
 return persist();
 async function persist(){
  const active=options.executionMode==='live'?'actual_model_calls':'simulated_model_calls';
  result.accounting_scope='selected_batch_history_and_current_attempt';
  if(!selectedBatchRechecked&&['EP01','EP02','EP03'].includes(options.batchId)&&hasModelHistory(directory,options.batchId)){
   // A lock/predecessor/preflight refusal observes zero dispatches in this
   // invocation, but cannot verify the selected batch's earlier execution.
   result[active]=null;result.accounting_status='history_not_rechecked';
   result.rows=result.rows.map(row=>({...row,status:'unknown',validity:'unavailable',[active]:null,accounting_status:'history_not_rechecked',halt_remaining:true,reason:'Prior selected-batch execution history has not been independently rechecked; no new dispatch in this invocation'}));
  }else{
   if(result.rows.length)result[active]=callTotal(result.rows,options.executionMode);
   result.accounting_status=result[active]===null?'unknown':selectedBatchRechecked?'observed_from_rows':'known_no_attempt';
  }
  result.current_invocation={actual_model_calls:0,simulated_model_calls:0};
  // These counters reuse the provider/wire observations retained on rows from
  // this invocation. They never substitute for historical batch accounting.
  result.current_invocation[active]=callTotal(result.rows.filter(row=>currentSlots.has(row.slot_id)),options.executionMode);
  function releaseLock(){
   if(!locked)return;cleanupAttempted=true;
   try{unlinkSync(lock);locked=false;lockReleased=true;}
   catch(cause){throw Object.assign(new Error('Lock cleanup failed: '+cause.message),{status:'unavailable',code:cause.code,phase:'lock_cleanup',cause});}
  }
  function publicationFailure(error){
   if(error.finalization_observation)preserveCommitObservation(error.finalization_observation);
   result.prior_artifact=result.artifact??result.prior_artifact??null;result.artifact=null;
   result.persistence_error=error.message;result.errors.push(error.message);result.status=monitor?.interrupted?monitor.terminal():'on_hold';result.validity=result.validity==='failed'||error.status==='failed'?'failed':'unavailable';
   // Failure markers are best-effort. The reserved uncommitted transaction is
   // the default-deny evidence when every failure publication is unavailable.
   try{const batchDir=join(directory,'batches',result.batch_id);if(existsSync(batchDir)&&!existsSync(join(batchDir,'batch-halted.json')))writeFileSync(join(batchDir,'batch-halted.json'),jsonBytes({schema_version:'N05-M07-LIVE18-HALT-0.6',binding:result.binding??null,error:error.message,prior_result:result.prior_artifact,finalization_start:transaction?.start??null}),{flag:'wx'});}
   catch(storageError){result.halt_persistence_error=storageError.message;}
   try{result.artifact=store.append(error.phase==='lock_cleanup'?'live18-batch-cleanup-failure':'live18-batch-publication-failure',result);}
   catch(storageError){result.secondary_persistence_error=storageError.message;if(error.phase==='lock_cleanup')result.cleanup_persistence_error=storageError.message;}
  }
  function preserveCommitObservation(observation){
   result.finalization_commit_observation=observation;result.finalization_commit_observation_artifact=null;
   // Diagnostic persistence is separate from commit authority. If even this
   // write is unavailable, the observation remains only on the returned value.
   try{result.finalization_commit_observation_artifact=store.append('live18-finalization-write-observation',observation);}
   catch(error){result.finalization_commit_observation_persistence_error={message:error.message,code:error.code??null};}
  }
  try{
   if(result.status==='finished'){
    transaction=reserveFinalization({directory,batchId:result.batch_id,binding:result.binding,cacheReverified:result.cache_reverified,expectedCompletion});
    result.finalization_start=transaction.start;
   }
   result.latency_monitor_audit=monitor?.audit()??null;
   result.artifact=store.append('live18-batch-result',{...result,transport_attempted:dispatched});
   if(result.status==='finished'){
    await monitor.gate('after_batch_result_publication');
    // No legacy completion is created until cleanup succeeded. During the
    // unlocked interval every reserved transaction still lacks its receipt.
    releaseLock();await monitor.gate('before_batch_completion_publication');
    const batchDir=join(directory,'batches',result.batch_id),completed=join(batchDir,'batch-completed.json');
    if(!existsSync(completed)){
     const bytes=jsonBytes({schema_version:'N05-M07-LIVE18-COMPLETION-0.6',binding:result.binding,batch_id:result.batch_id,result:result.artifact,slot_terminals:result.rows.map(r=>readPath(join(batchDir,'slots',r.slot_id,'finished.json'),{roots:[ROOT]}).descriptor)});
     expectedCompletion={record_ref:completed,sha256:sha256(bytes),bytes:bytes.length};writeFileSync(completed,bytes,{flag:'wx'});
    }
    await monitor.gate('after_batch_completion_publication');monitor.quickCheck();
    // This is the last required publication. A prior receipt cannot satisfy
    // this newly reserved invocation, including a cached recheck. Optional
    // diagnostic writes cannot reverse an exactly confirmed durable commit.
    const committed=commitFinalization({transaction,directory,batchId:result.batch_id,binding:result.binding,resultRef:result.artifact,lockReleased,expectedCompletion});
    result.finalization_receipt=committed.receipt;if(committed.observation)preserveCommitObservation(committed.observation);
   }
  }catch(error){publicationFailure(error);}
  finally{
   if(locked&&!cleanupAttempted)try{releaseLock();}catch(error){publicationFailure(error);}
   await monitor?.dispose();
  }
  return result;
 }
}

export async function runLive18Batch(...args){return phaseAsync('runner.batch',()=>runLive18BatchPhaseBody(...args),{});}
