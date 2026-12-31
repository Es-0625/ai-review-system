import assert from 'node:assert/strict';
import fs from 'node:fs';
import {protectControl,failureError} from '../../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/control-restoration.mjs';
import {captureEvaluationControl,restoreEvaluationControl,recordWriter,readPinned,writeResult} from './control-records.mjs';
import {localOnly,limits,inspectPaths} from './paths.mjs';

/** The CLI has no dependency argument. Overrides require the guarded local test process. */
export async function prepareSafeEvaluation({recordDirectory,signal},overrides={}){
 const deps={publishResult:writeResult,restoreControl:restoreEvaluationControl,...localOnly(overrides)};
 const snapshot=captureEvaluationControl(recordDirectory,{fixtureRoot:deps.fixtureRoot});
 const context={runDirectory:snapshot.runDirectory,preparationRef:snapshot.preparationRef};let save,ready,phase='record-writer-initialization',operationPhase;
 const outcome=await protectControl({retainOnSuccess:true,
  operation:async()=>{
   try{
   save=recordWriter(snapshot);
   phase='source-binding';signal?.throwIfAborted();inspectPaths(snapshot.paths,snapshot.runDirectory,{fixtureRoot:deps.fixtureRoot});readPinned(snapshot.coordinates.plan);readPinned(snapshot.coordinates.source_manifest);
   // Load downstream modules only after trustworthy capture and inside protection.
   phase='readiness';const inspectReady=deps.inspectReady??(await import('../preparation.mjs')).inspectPrepared;
   await inspectReady(context);
   assert.deepEqual(fs.readFileSync(snapshot.controlFile),snapshot.originalBytes,'Control changed before activation');
   phase='activation';const bindPrepared=deps.bindPrepared??(await import('../evaluation-binding.mjs')).bindPrepared;await bindPrepared(context);
   phase='bound-inspection';const inspectBound=deps.inspectBound??(await import('../evaluation-binding.mjs')).inspectBound;const bound=await inspectBound(context);
   assert.equal(bound.args.controlFile,snapshot.controlFile,'Bound control target differs');
   const plan=JSON.parse(readPinned(bound.args.planRef));assert.equal(plan.schedule.length,156);assert.equal(plan.cases.length,26);
   phase='options';save('evaluation-options-v01.json',{...context,bound});
   const value={status:'passed_live_evaluation_readiness',preparation:snapshot.preparationRef,planned_conversations:plan.schedule.length,evaluation_authorized:true,restoration_attempted:false,evaluation_control_restored:false,actual_model_calls:0,automatic_retries:0,...limits};
   phase='readiness-write';save('readiness-result-v01.json',value);signal?.throwIfAborted();ready=value;return ready;
   }catch(error){operationPhase=phase;throw error;}
  },
  completion:async()=>{if(ready!==undefined){phase='result-publication';await deps.publishResult(ready);signal?.throwIfAborted();}},
  restore:()=>deps.restoreControl(snapshot)
 });
 const failures=outcome.failures.map(f=>({...f,phase:f.phase==='operation'?operationPhase:f.phase==='completion'?'result-publication':f.phase}));
 if(failures.length)throw failureError(failures,{status:'failed_preparation_wrapper',evaluation_authorized:outcome.restored?false:null,evaluation_control_restored:outcome.restored,restoration_attempted:outcome.restorationAttempted,automatic_retries:0,...limits});
 return outcome.value;
}
