import {ArtifactStore,guardOutputTree,mkdirOutput as mkdirSync,writeOutput as writeFileSync,unlinkOutput as unlinkSync} from './storage.mjs';
import {hasModelHistory} from './lifecycle.mjs';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {jsonBytes,readPath} from '../src/artifacts.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {evaluateControllerSource} from '../controller-v05/provider.mjs';
import {subjectsOf} from '../controller-v05/plan.mjs';
import {ROOT,requireValue,runDirectory,loadLive18Plan} from './plan.mjs';
import {inspectLive18} from './conditions.mjs';
import {monitorFor} from './monitor.mjs';
import {emptyRow,readBatch,callTotal,untouched,inspectScope} from './evidence.mjs';
/** Exactly one explicit batch. No automatic retry or next-batch transition. */
export async function runLive18Batch(options){
 const directory=runDirectory(options.directory),store=new ArtifactStore(join(directory,'records'));
 const result={schema_version:'N05-M07-LIVE18-RUN-0.6',batch_id:options.batchId,execution_mode:options.executionMode,source_kind:options.executionMode==='live'?'model_transport':'authored_synthetic_simulation',status:'on_hold',validity:'unavailable',rows:[],...untouched,actual_model_calls:0,simulated_model_calls:0,generation_model_calls:0,automatic_retry:false,automatic_next_batch:false,semantic_accuracy:options.executionMode==='live'?'not_established_by_automatic_checks':'not_evaluated_simulation_only',errors:[],artifact:null,cache_reverified:false};
 if(['EP01','EP02','EP03'].includes(options.batchId)&&hasModelHistory(directory,options.batchId))result[options.executionMode==='live'?'actual_model_calls':'simulated_model_calls']=null;
 let monitor,locked=false,dispatched=false,selectedBatchRechecked=false;const currentSlots=new Set();const lock=join(directory,'.live18.lock');
 try{
  const pre=inspectLive18(options);result.preflight=pre.artifact;
  const plan=pre.plan??loadLive18Plan(),batch=plan.batches.find(b=>b.batch_id===options.batchId);if(batch)result.rows=batch.schedule.map(emptyRow);
  if(pre.record.status!=='passed'){
   result.validity=pre.record.status;result.errors.push(...pre.record.errors);
   // A readiness failure after an earlier attempt cannot erase that attempt's
   // potentially unknown accounting by publishing zero.
   if(batch&&hasModelHistory(directory,batch.batch_id))result[options.executionMode==='live'?'actual_model_calls':'simulated_model_calls']=null;
   return persist();
  }
  const {binding}=pre;result.binding=binding;
  writeFileSync(lock,jsonBytes({binding,batch_id:batch.batch_id}),{flag:'wx'});locked=true;
  monitor=monitorFor({options,plan,binding,store});monitor.gate('before_predecessor_check');
  // All prior batches are independently reread. Simulation provenance cannot
  // satisfy a live binding, even when every authored answer looks valid.
  for(const prior of plan.batches.slice(0,plan.batches.indexOf(batch))){
   const checked=readBatch({directory,batch:prior,plan,binding,executionMode:options.executionMode});
   store.append('live18-predecessor-check',{batch_id:prior.batch_id,...checked});requireValue(checked.complete,'Predecessor '+prior.batch_id+' missing/failed/partial/unknown: '+checked.errors.map(x=>x.error).join(' | '),'unavailable');
  }
  const cached=readBatch({directory,batch,plan,binding,executionMode:options.executionMode});result.rows=cached.rows;selectedBatchRechecked=true;
  if(cached.attempted){
   requireValue(cached.complete,'Existing failed/unknown/partial batch forbids replay: '+cached.errors.map(x=>x.error).join(' | '),'unavailable');result.cache_reverified=true;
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
     monitor.gate('before_slot');guardOutputTree(slotDirectory);mkdirSync(slotDirectory,{recursive:true});const started=join(slotDirectory,'started.json');writeFileSync(started,jsonBytes({slot,binding,conditions}),{flag:'wx'});startedRef=readPath(started,{roots:[ROOT]}).descriptor;
     const transport=options.executionMode==='simulation'?options.transportFactory({slot,directory:join(slotDirectory,'transport'),executionMode:'simulation'}):createN05Transport({executionMode:'live',artifactDirectory:join(slotDirectory,'transport'),workingDirectory:directory,runtimeSelection:pre.environment.environment.runtime_selection,liveAuthorized:true});
     dispatched=true;Object.assign(row,await evaluateControllerSource({source,plan:plan.base,executionMode:options.executionMode,transport,directory:join(slotDirectory,'meaning'),roots:[ROOT],monitor,onEvent:event=>options.onEvent?.({...event,slot})}));
     if(row.status==='completed')inspectScope(row,source,plan);
     monitor.gate('before_slot_publication');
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
  monitor.gate('before_batch_publication');
  result.status=result.rows.every(r=>r.status==='completed'&&r.validity==='passed')?'finished':'on_hold';result.validity=result.status==='finished'?'passed':result.rows.some(r=>r.validity==='failed')?'failed':'unavailable';
 }catch(error){result.errors.push(error.message);result.status=monitor?.interrupted?monitor.terminal():'on_hold';result.validity=result.rows.some(r=>r.validity==='failed')?'failed':error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';}
 finally{/* The lock and monitor remain held through immutable publication. */}
 return persist();
 function persist(){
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
  try{
   result.artifact=store.append('live18-batch-result',{...result,transport_attempted:dispatched});
   if(result.status==='finished'){
    monitor.gate('after_batch_result_publication');
    const batchDir=join(directory,'batches',result.batch_id),completed=join(batchDir,'batch-completed.json');
    if(!existsSync(completed))writeFileSync(completed,jsonBytes({schema_version:'N05-M07-LIVE18-COMPLETION-0.6',binding:result.binding,batch_id:result.batch_id,result:result.artifact,slot_terminals:result.rows.map(r=>readPath(join(batchDir,'slots',r.slot_id,'finished.json'),{roots:[ROOT]}).descriptor)}),{flag:'wx'});
    monitor.gate('after_batch_completion_publication');
   }
  }catch(error){
   result.persistence_error=error.message;result.errors.push(error.message);result.status=monitor?.interrupted?monitor.terminal():'on_hold';result.validity=result.validity==='failed'?'failed':'unavailable';
   try{const batchDir=join(directory,'batches',result.batch_id);if(existsSync(batchDir)&&!existsSync(join(batchDir,'batch-halted.json')))writeFileSync(join(batchDir,'batch-halted.json'),jsonBytes({schema_version:'N05-M07-LIVE18-HALT-0.6',binding:result.binding??null,error:error.message,prior_result:result.artifact}),{flag:'wx'});result.artifact=store.append('live18-batch-publication-failure',result);}catch(storageError){result.secondary_persistence_error=storageError.message;}
  }finally{monitor?.dispose();if(locked)try{unlinkSync(lock);locked=false;}catch(error){result.errors.push('Lock cleanup failed: '+error.message);result.status='on_hold';result.validity='unavailable';}}return result;
 }
}
