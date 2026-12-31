import assert from 'node:assert/strict';
import path from 'node:path';
import {protectControl,failureError,failureRecords} from '../../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/control-restoration.mjs';
import {captureEvaluationControl,restoreEvaluationControl,recordWriter,saveStart,saveCompletionControl,read,readPinned,descriptor,writeResult} from './control-records.mjs';
import {localOnly,limits,safePath,inspectPaths} from './paths.mjs';

function inspectRecordedResult(report,bound){
 if(!report)return {report_status:null,evaluation:null,actual_model_calls:null};
 const ref=report.evaluation?.artifact;
 assert.equal(path.dirname(safePath(ref?.record_ref)),path.join(bound.args.directory,'records'),'Receipt must belong to this new evaluation');
 const result=JSON.parse(readPinned(ref));assert.deepEqual(result,report.evaluation.result,'Returned result differs from recorded receipt');
 assert.deepEqual(result.plan,bound.args.planRef);assert.deepEqual(result.source_manifest,bound.args.sourceManifestRef);
 assert.equal(result.schema_version,'M1-WHOLEFLOW-PAIR-RESULT-0.2');assert.ok(Array.isArray(result.rows));
 const known=result.rows.every(row=>Number.isSafeInteger(row.actual_model_calls)&&row.actual_model_calls>=0);
 const calls=known?result.rows.reduce((sum,row)=>sum+row.actual_model_calls,0):null;
 assert.deepEqual(result.actual_model_calls,calls,'Recorded receipt aggregate differs from rows');
 return {report_status:result.status,evaluation:ref,actual_model_calls:calls};
}

/** Exactly one evaluateBound invocation. Restoration and final publication share the exception boundary. */
export async function runSafeEvaluation({recordDirectory,signal},overrides={}){
 const deps={restoreControl:restoreEvaluationControl,publishResult:writeResult,...localOnly(overrides)};
 const snapshot=captureEvaluationControl(recordDirectory,{fixtureRoot:deps.fixtureRoot});
 const failures=[],listeners=[];let save,abort,combined,report=null,bound=null,planned=null,result,restored=false,phase='record-writer-initialization',invocations=0;
 const stop=()=>abort?.abort(new Error('Evaluation cancelled by signal'));
 const cleanupListeners=()=>{for(const event of listeners.splice(0)){try{process.off(event,stop);}catch(error){failures.push({phase:'signal-listener-cleanup',error});}}};
 const context={runDirectory:snapshot.runDirectory,preparationRef:snapshot.preparationRef};
 try{
  await protectControl({
   operation:async()=>{
    try{
     save=recordWriter(snapshot);
     phase='signal-initialization';abort=new AbortController();combined=signal?AbortSignal.any([abort.signal,signal]):abort.signal;
     phase='signal-listeners';for(const event of ['SIGINT','SIGTERM']){process.once(event,stop);listeners.push(event);}
     phase='source-binding';combined.throwIfAborted();inspectPaths(snapshot.paths,snapshot.runDirectory,{fixtureRoot:deps.fixtureRoot});readPinned(snapshot.coordinates.plan);readPinned(snapshot.coordinates.source_manifest);
     phase='readiness';const ready=read(path.join(snapshot.recordDirectory,'readiness-result-v01.json'));
     assert.equal(ready.status,'passed_live_evaluation_readiness');assert.deepEqual(ready.preparation,snapshot.preparationRef);assert.equal(ready.planned_conversations,156);
     // Cold source/module failures must be caught after minimal restoration capture.
     const inspectReady=deps.inspectReady??(await import('../preparation.mjs')).inspectPrepared;await inspectReady(context);
     phase='options';const options=read(path.join(snapshot.recordDirectory,'evaluation-options-v01.json'));
     assert.deepEqual({runDirectory:options.runDirectory,preparationRef:options.preparationRef},context,'Options preparation binding changed');
     phase='authorization';const inspectBound=deps.inspectBound??(await import('../evaluation-binding.mjs')).inspectBound;bound=await inspectBound(context);assert.deepEqual(options.bound,bound,'Bound options changed');
     assert.equal(bound.args.controlFile,snapshot.controlFile,'Bound target differs from restoration target');
     const plan=JSON.parse(readPinned(bound.args.planRef));planned=plan.schedule.length;assert.equal(planned,156);assert.equal(plan.cases.length,26);
     phase='current-control';const control=read(snapshot.controlFile);assert.equal(control.action,'none');assert.equal(control.authorized,true);assert.deepEqual(control.plan,bound.args.planRef);assert.deepEqual(control.source_manifest,bound.args.sourceManifestRef);
     combined.throwIfAborted();phase='start';saveStart(snapshot,{preparation:snapshot.preparationRef,options:descriptor(path.join(snapshot.recordDirectory,'evaluation-options-v01.json')),planned_conversations:planned,automatic_retries:0,...limits});
     phase='evaluation';const evaluateBound=deps.evaluateBound??(await import('../evaluation-binding.mjs')).evaluateBound;
     invocations++;report=await evaluateBound({...context,signal:combined});combined.throwIfAborted();return report;
    }catch(error){failures.push({phase,error});throw error;}
   },
   completion:()=>{try{saveCompletionControl(snapshot);}catch(error){failures.push({phase:'completion',error});throw error;}},
   restore:async()=>{
    let restorationError;
    try{await deps.restoreControl(snapshot);restored=true;}catch(error){failures.push({phase:'restoration',error});restorationError=error;}
    cleanupListeners();
    // These steps run after restoration, still inside protectControl. Each failure
    // is retained; a publication error cannot replace an earlier operation error.
    let details={report_status:null,evaluation:null,actual_model_calls:null};
    try{details=inspectRecordedResult(report,bound);}catch(error){failures.push({phase:'result-inspection',error});}
    const makeResult=()=>({status:failures.length?'failed_execution_wrapper':'completed_bound_evaluation',...details,planned_conversations:planned,errors:failureRecords(failures),evaluation_authorized:restored?false:null,evaluation_control_restored:restored,restoration_attempted:true,evaluation_invocations:invocations,automatic_retries:0,...limits});
    result=makeResult();
    // Each record is attempted once. A failed initial writer must not prevent
    // restoration; the separate result-record phase can obtain its own writer.
    try{(save??recordWriter(snapshot))('execution-result-v01.json',result);}catch(error){failures.push({phase:'execution-result',error});result=makeResult();}
    try{await deps.publishResult(result);}catch(error){failures.push({phase:'result-publication',error});result=makeResult();}
    if(restorationError)throw restorationError;
   }
  });
 }finally{cleanupListeners();}
 if(failures.length){if(result)result={...result,status:'failed_execution_wrapper',errors:failureRecords(failures)};throw failureError(failures,result);}
 return result;
}
