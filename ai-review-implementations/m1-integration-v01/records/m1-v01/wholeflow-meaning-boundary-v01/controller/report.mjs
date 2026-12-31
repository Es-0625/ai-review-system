import assert from 'node:assert/strict';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectControl} from '../../wholeflow-stage-evaluation-v01/n05/src/intake.mjs';
import {buildWholeflowReport as baseReport,aggregateReportRows} from '../observation/report-base.mjs';
import {observeFinalReview} from '../observation/f01-diagnostics.mjs';
import {renderDiagnosticSection,reportDiagnostic} from '../diagnostic-display.mjs';
import {inspectObservationPolicy} from '../../wholeflow-observation-quality-v04/policy.mjs';
import {createReaderEvidence} from '../../wholeflow-observation-quality-v04/reader-evidence.mjs';
import {inspectWiring,WIRING} from '../wiring/bindings.mjs';
import {inspectSlotBinding} from '../wiring/slot-binding.mjs';
import {inspectFailurePolicy,failureDecision} from '../../wholeflow-stage-evaluation-v01/controller/policy.mjs';
import {inspectFailedSlot} from './failure-evidence.mjs';
import {inspectRoutingHoldPolicy} from './routing-hold-policy.mjs';
import {inspectSavedRoutingHold,inspectRejectedRoutingHold} from '../observation/routing-hold-evidence.mjs';
import {buildExpectationSidecar,expectationSummary,renderExpectationSection} from '../observation/expectation-sidecar.mjs';
const axes=['observation_status','quality_status','product_adoption','report_delivery','render_check'];
const finalizers=new WeakMap();
export function compareObservationRows(a,b){
 const complete=row=>row?.status==='valid'&&row.observation_status==='valid'&&row.quality_status!=='undetermined'&&row.reviews?.length>0&&row.reviews.every(r=>r.quality_status!=='undetermined'&&Number.isSafeInteger(r.important_correction_rows)&&r.important_correction_rows>=0&&!r.meaning_rows.some(m=>m.status==='undetermined')&&!(r.understanding_rows??[]).some(m=>m.status==='undetermined'));
 const match=complete(a)&&complete(b)&&equal(a.reviews.map(r=>r.checkpoint_ids),b.reviews.map(r=>r.checkpoint_ids));
 return {comparable_review_rows:!!match,reason:match?null:'Both complete trustworthy raw final reviews at matching checkpoints are required; undetermined, missing, not_run and normal zero-report holds are not zero errors.',
  candidate_correction_rows:match?a.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,
  baseline_correction_rows:match?b.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,
  unique_important_error_causes:null,user_final:'not_run'};
}
export async function buildWholeflowReport({evaluationRef,roots}){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),evaluation=read(evaluationRef);
 assert.equal(evaluation.schema_version,'M1-WHOLEFLOW-PAIR-RESULT-0.2');
 assert.equal(evaluation.wiring_contract,WIRING,'Trace-less historical results are not fully wired');
 const policyArgs={policyRef:evaluation.policy,planRef:evaluation.plan,permissionRef:evaluation.permission,sourceManifestRef:evaluation.source_manifest,roots,wiringRef:evaluation.wiring,executionMode:evaluation.execution_mode};
 inspectObservationPolicy(policyArgs);
 const dependencies=new Map(),add=(ref,slot=null)=>{if(!ref)return;const key=JSON.stringify(ref);if(!dependencies.has(key))dependencies.set(key,{ref:structuredClone(ref),global:false,slots:new Set()});const item=dependencies.get(key);if(slot===null)item.global=true;else item.slots.add(slot);};
 const policyTracking=createReaderEvidence(roots);policyTracking.policy(policyArgs);for(const ref of policyTracking.evidence)add(ref);add(evaluationRef);
 const planTracking=createReaderEvidence(roots),plan=planTracking.plan(evaluation.plan),cases=new Map(plan.cases.map(c=>[c.case_id,read(c.data)]));
 for(const ref of planTracking.evidence)add(ref);
 const wiring=inspectWiring(policyArgs,plan);for(const ref of wiring.consumed_refs)add(ref);
 const failurePolicy=inspectFailurePolicy(policyArgs);assert.deepEqual(evaluation.independent_failure_policy,failurePolicy.policy_ref);
 for(const ref of failurePolicy.consumed_refs)add(ref);
 const routingPolicy=inspectRoutingHoldPolicy(policyArgs);assert.deepEqual(evaluation.routing_hold_policy,routingPolicy.policy_ref);assert.equal(evaluation.routing_schema,'M1-ROUTING-REVIEW-0.2');
 for(const ref of routingPolicy.consumed_refs)add(ref);
 const scheduling=new Map(),observations=new Map(),validities=new Map(),rejectedSlots=new Set(),schedulingErrors=[];
 let consecutiveFailures=0,counterTrusted=true,counterSources=[];
 const retainObservation=(row,observation)=>{
  observations.set(row.slot_id,observation);validities.set(row.slot_id,{status:observation.observation_status,errors:observation.errors,audit:observation.audit??{actual_model_calls:null,simulated_model_calls:null}});
 };
 async function observeRow(row,slot,heldObservation=null){
  if(row.status==='not_run'||!row.conversation)return null;
  const observation=heldObservation??await observeFinalReview({conversationRef:row.conversation,roots,purpose:'historical_diagnostic'});
  for(const ref of [...observation.evidence,...(observation.failure_diagnostic?.evidence??[])])add(ref,row.slot_id);add(row.validation,row.slot_id);
  try{
   const checked=read(row.validation);assert.deepEqual(checked.slot,slot);assert.deepEqual(checked.conversation,row.conversation);assert.deepEqual(checked.validity.observation,row.observation);
   add(checked.transport_summary,row.slot_id);add(checked.prompt_summary,row.slot_id);add(checked.attribution_summary,row.slot_id);assert.deepEqual(checked.attribution_summary,row.attribution_summary);
   const bound=inspectSlotBinding({slot,conversationRef:row.conversation,originalFactoryRef:checked.transport_summary,promptSummaryRef:checked.prompt_summary,attributionSummaryRef:checked.attribution_summary,expectedAttributionBinding:checked.attribution_wiring,roots,executionDirectory:evaluation.execution_directory,expectedBinding:checked.wiring});
   for(const ref of bound.consumed_refs)add(ref,row.slot_id);
   for(const axis of axes)assert.deepEqual(row.observation[axis],observation[axis],'Saved '+axis+' differs from exact recheck');
   assert.deepEqual(row.observation.reviews,observation.reviews);
   assert.deepEqual(row.observation.failure_diagnostic??null,observation.failure_diagnostic??null);assert.deepEqual(row.observation.secondary_observation_errors??[],observation.secondary_observation_errors??[]);
   if(row.status==='valid'){
    assert.equal(row.observation.next_independent_case.allowed,true);assert.deepEqual(row.observation.policy_ref,evaluation.policy);
    const savedCurrent=row.observation.current_control;
    const controls=createReaderEvidence(roots);controls.control(savedCurrent?.control);for(const ref of controls.evidence)add(ref,row.slot_id);
    const current=inspectControl({manifest:{request_identity:observation.request_identity},control:savedCurrent?.control,roots,executionMode:evaluation.execution_mode});
    for(const ref of current.row.evidence_refs)add(ref,row.slot_id);
    assert.equal(current.row.status,'passed');assert.deepEqual(current,savedCurrent);
   }
   // Close the observer's await boundary before this row may reset the counter.
   for(const item of dependencies.values())if(item.global||item.slots.has(row.slot_id))readArtifact(item.ref,{roots});
  }catch(error){observation.observation_status='unavailable';observation.next_independent_case={allowed:false,reason:error.message};observation.errors.push({code:'REPORT_BINDING',message:error.message});}
  retainObservation(row,observation);return observation;
 }
 const counterFailure=row=>{
  const error={code:'REPORT_COUNTER_DEPENDENCY',slot_id:row.slot_id,dependency_slots:[...counterSources],message:'The preceding failure-counter history contains an unauthenticated reset or transition.'};
  schedulingErrors.push(error);return error;
 };
 for(let i=0;i<evaluation.rows.length;i++){
  const row=evaluation.rows[i],slot=plan.schedule[i],next=plan.schedule[i+1]??null;
  for(const key of ['slot_id','case_id','repeat','arm'])assert.equal(row[key],slot[key]);
  const laterExecuted=evaluation.rows.slice(i+1).some(r=>r.status!=='not_run');
  if(row.routing_hold){
   assert.equal(row.scheduling_record,undefined);assert.equal(row.observation.next_independent_case.allowed,false);
   const h=row.routing_hold,evidence=read(h.evidence_ref);add(h.evidence_ref,row.slot_id);add(h.decision_ref,row.slot_id);
   if(evidence.outcome==='rejected'){
    const checked=inspectRejectedRoutingHold({args:policyArgs,evidenceRef:h.evidence_ref,decisionRef:h.decision_ref,slot,executionDirectory:evaluation.execution_directory});
    assert.deepEqual(h.decision,checked.decision);assert.equal(row.status,checked.evidence.observation_status);assert.equal(laterExecuted,false,'A rejected routing hold cannot have later executions');
    for(const ref of checked.consumed_refs)add(ref,row.slot_id);
    rejectedSlots.add(row.slot_id);
    retainObservation(row,{...structuredClone(row.observation),observation_status:checked.evidence.observation_status,quality_status:'not_run',reviews:[],
     errors:[...(row.observation.errors??[]),{code:'ROUTING_HOLD_REJECTED',message:checked.evidence.error.message}],next_independent_case:{allowed:false,reason:'Rejected routing-hold evidence'},evidence:checked.consumed_refs});
    scheduling.set(row.slot_id,{recorded:checked.decision,record:h.decision_ref,evidence:h.evidence_ref,verification_status:'verified_routing_hold_rejection',counter_dependency_slots:[],current_execution_authority:false});
   }else if(counterTrusted){
    assert.equal(row.status,'unavailable');
    const checked=await inspectSavedRoutingHold({args:policyArgs,evidenceRef:h.evidence_ref,decisionRef:h.decision_ref,slot,consecutiveFailures,executionDirectory:evaluation.execution_directory});
    assert.deepEqual(h.decision,checked.decision);assert.deepEqual(checked.context.conversation,row.conversation);
    for(const ref of [...checked.consumed_refs,...(checked.evidence.verified_dependencies??[])])add(ref,row.slot_id);
    if(checked.decision.action!=='continue')assert.equal(laterExecuted,false,'A routing-hold end cannot have later executions');
    await observeRow(row,slot,checked.observation);
    scheduling.set(row.slot_id,{recorded:checked.decision,record:h.decision_ref,evidence:h.evidence_ref,verification_status:'verified_routing_hold_decision',counter_dependency_slots:[...counterSources],current_execution_authority:false});
   }else{
    // Preserve a historical claim, but do not certify its unauthenticated counter.
    const decision=read(h.decision_ref);assert.deepEqual(decision,h.decision);const error=counterFailure(row);
    for(const ref of evidence.verified_dependencies??[])add(ref,row.slot_id);
    const observation=await observeFinalReview({conversationRef:row.conversation,roots,purpose:'historical_diagnostic',allowRoutingHold:true});
    for(const ref of observation.evidence)add(ref,row.slot_id);
    observation.observation_status='unavailable';observation.quality_status='not_run';observation.errors.push(error);observation.next_independent_case={allowed:false,reason:error.message};retainObservation(row,observation);
    scheduling.set(row.slot_id,{recorded:decision,record:h.decision_ref,evidence:h.evidence_ref,verification_status:'unavailable',counter_dependency_slots:[...counterSources],current_execution_authority:false});
   }
  }else if(row.scheduling_record){
   const saved=read(row.scheduling_record);add(row.scheduling_record,row.slot_id);
   assert.equal(row.status,'unavailable','A preserved failure cannot become a valid observation');
   assert.deepEqual(saved.slot,slot);assert.deepEqual(saved.decision,row.scheduling_decision);assert.deepEqual(saved.diagnostic,row.wiring_failure);
   if(saved.schema_version==='M1-INDEPENDENT-FAILURE-DECISION-0.1'){
    assert.deepEqual(saved.plan,evaluation.plan);assert.deepEqual(saved.permission,evaluation.permission);
    assert.deepEqual(saved.source_manifest,evaluation.source_manifest);assert.deepEqual(saved.policy,failurePolicy.policy_ref);
    assert.deepEqual(saved.next_slot,next,'Decision must name the next planned independent slot');
    const verified=inspectFailedSlot({slot,diagnosticRef:row.wiring_failure,roots,executionDirectory:evaluation.execution_directory});
    assert.deepEqual(saved.verified,verified);for(const ref of verified.consumed_refs)add(ref,row.slot_id);
    const decision=counterTrusted?failureDecision({verified,consecutiveFailures,hasNext:next!==null,policy:failurePolicy.policy}):null;
    if(decision)assert.deepEqual(saved.decision,decision);else counterFailure(row);
    const ctrl=saved.current_control;assert.equal(ctrl.schema_version,'M1-WHOLEFLOW-CONTROL-0.1');assert.equal(ctrl.authorized,true);assert.equal(ctrl.action,'none');
    assert.deepEqual(ctrl.plan,evaluation.plan);assert.deepEqual(ctrl.permission,evaluation.permission);assert.deepEqual(ctrl.source_manifest,evaluation.source_manifest);
    assert.equal(saved.actual_new_model_calls,0);assert.equal(saved.automatic_retries,0);
    assert.equal(saved.user_final,'not_run');assert.equal(saved.approval_expanded,false);assert.equal(saved.R3_B,'undetermined');assert.equal(saved.M1_complete,false);
    if(!saved.decision.allowed)assert.equal(laterExecuted,false,'A recorded stop cannot have later executions');
    scheduling.set(row.slot_id,{recorded:saved.decision,record:row.scheduling_record,verification_status:counterTrusted?'verified_historical_decision':'unavailable',counter_dependency_slots:[...counterSources],current_execution_authority:false});
    consecutiveFailures=decision?.consecutive_failures??consecutiveFailures+1;counterSources.push(row.slot_id);
   }else{
    assert.equal(saved.schema_version,'M1-INDEPENDENT-FAILURE-BLOCKED-0.1');assert.equal(saved.decision.allowed,false);assert.equal(laterExecuted,false);
    scheduling.set(row.slot_id,{recorded:saved.decision,record:row.scheduling_record,verification_status:'verified_block_record',counter_dependency_slots:[],current_execution_authority:false});
   }
   await observeRow(row,slot);
  }else if(row.status==='valid'){
   const observation=await observeRow(row,slot);
   if(observation?.observation_status==='valid'){consecutiveFailures=0;counterTrusted=true;counterSources=[row.slot_id];}
   else{counterTrusted=false;counterSources.push(row.slot_id);}
  }else if(row.status!=='not_run'){
   assert.equal(laterExecuted,false,'No later execution is allowed without a preserved continuation receipt');
   scheduling.set(row.slot_id,{recorded:row.scheduling_decision??null,record:null,verification_status:'unavailable',current_execution_authority:false});
   await observeRow(row,slot);
  }
 }
 // The copied base changes only schema admission and injection of independently
 // rechecked validity. Original comparison, expectation and source checks execute.
 const base=baseReport({evaluationRef,roots,observationBySlot:validities});
 for(const row of base.rows)if(rejectedSlots.has(row.slot_id)){
  const observation=observations.get(row.slot_id);row.status=observation.observation_status;
  row.validity_errors=observation.errors;row.evidence_error=observation.errors.map(e=>e.message).join('; ');
 }
 // Every base reader descriptor is either already scoped to its observed row or
 // becomes a report-wide dependency. Hidden baseline/semantic reads are covered
 // by the original observer's captured dependencies; plan/case/source are above.
 for(const ref of base.evidence)if(!dependencies.has(JSON.stringify(ref)))add(ref);
 function finalize(){
  const failures=[];
  for(const item of dependencies.values())try{readArtifact(item.ref,{roots});}catch(error){failures.push({code:'REPORT_EVIDENCE_INTEGRITY',record:item.ref,scope:item.global?'report':'rows',slots:[...item.slots],message:error.message});}
  for(const row of base.rows){
   const affected=failures.filter(f=>f.scope==='report'||f.slots.includes(row.slot_id));if(!affected.length||row.status==='not_run')continue;
   row.status='unavailable';row.evidence_error='Report integrity: '+affected.map(f=>f.record.record_ref+': '+f.message).join('; ');
   row.validity_errors=[...(row.validity_errors??[]).filter(e=>e?.code!=='REPORT_EVIDENCE_INTEGRITY'),...affected];row.structural_fingerprint=null;row.review_fingerprint=null;row.actual_model_calls=null;row.simulated_model_calls=null;
   const obs=observations.get(row.slot_id);if(obs){obs.observation_status='unavailable';obs.errors=[...obs.errors.filter(e=>e.code!=='REPORT_EVIDENCE_INTEGRITY'),...affected];obs.next_independent_case={allowed:false,reason:row.evidence_error};}
  }
  const schedulingFailures=structuredClone(schedulingErrors),currentScheduling=new Map([...scheduling].map(([id,value])=>[id,structuredClone(value)]));
  const untrustedCounterSources=new Set(base.rows.filter(row=>
   (evaluation.rows.find(r=>r.slot_id===row.slot_id)?.status==='valid'&&row.status!=='valid')||
   failures.some(f=>f.scope==='report'||f.slots.includes(row.slot_id))).map(row=>row.slot_id));
  // A later await can invalidate an earlier authenticated reset. Propagate that
  // loss to every decision whose failure count depended on the reset/transition.
  for(const row of base.rows){
   const decision=currentScheduling.get(row.slot_id);if(!decision)continue;
   const broken=(decision.counter_dependency_slots??[]).filter(id=>untrustedCounterSources.has(id));
   const direct=failures.some(f=>f.scope==='report'||f.slots.includes(row.slot_id));
   if(!direct&&!broken.length&&decision.verification_status!=='unavailable')continue;
   decision.verification_status='unavailable';untrustedCounterSources.add(row.slot_id);
   if(broken.length&&!schedulingFailures.some(e=>e.slot_id===row.slot_id))schedulingFailures.push({code:'REPORT_COUNTER_DEPENDENCY',slot_id:row.slot_id,dependency_slots:broken,message:'Failure-counter scheduling depends on evidence that is no longer authenticated.'});
   const errors=schedulingFailures.filter(e=>e.slot_id===row.slot_id);
   if(errors.length){row.status='unavailable';row.evidence_error=errors.map(e=>e.message).join('; ');row.validity_errors=[...(row.validity_errors??[]).filter(e=>e.code!=='REPORT_COUNTER_DEPENDENCY'),...errors];row.structural_fingerprint=null;row.review_fingerprint=null;}
  }
  // No await or further evidence reads after this report-wide barrier. Aggregate
  // computation is pure; actual recorded later execution/decisions stay visible.
  const fullEvidence=[...dependencies.values()].map(item=>structuredClone(item.ref));
  const report=aggregateReportRows({evaluationRef,evaluation,plan,cases,rows:base.rows,evidence:fullEvidence});
 for(const row of report.rows){
  const obs=observations.get(row.slot_id),recorded=evaluation.rows.find(r=>r.slot_id===row.slot_id);
  row.observation_status=row.status==='unavailable'?'unavailable':obs?.observation_status??(row.status==='valid'?'valid':'unavailable');
  row.observation_execution=row.status==='not_run'?'not_run':'executed';
  row.quality_status=row.status==='valid'?(obs?.quality_status??'not_run'):'not_run';row.recorded_quality_status=recorded?.observation?.quality_status??'not_run';row.product_adoption=obs?.product_adoption??'not_run';
  row.report_delivery=obs?.report_delivery??{status:'not_run',reason:'No final review delivery executed'};
  row.render_check=obs?.render_check??{status:'not_run',reason:'No final review rendering check executed'};
  row.next_independent_case=row.status==='valid'?(recorded?.observation?.next_independent_case??{allowed:false,reason:'No verified execution permission'}):{allowed:false,reason:row.evidence_error??recorded?.reason??'Not executed or unavailable'};
  row.recorded_next_independent_case=recorded?.observation?.next_independent_case??null;row.recorded_validation=recorded?.validation??null;
  row.attribution_summary=recorded?.attribution_summary??null;row.recorded_failure_diagnostic=structuredClone(recorded?.observation?.failure_diagnostic??null);
  row.failure_diagnostic=reportDiagnostic(obs,failures.some(f=>f.scope==='report'||f.slots.includes(row.slot_id)));row.secondary_observation_errors=structuredClone(obs?.secondary_observation_errors??[]);
  const decision=currentScheduling.get(row.slot_id);
  row.execution_continuation=decision?{...decision}:
   {recorded:recorded?.observation?.next_independent_case??null,record:recorded?.validation??null,verification_status:row.status==='valid'?'verified_observation_policy':row.status==='not_run'?'not_run':'unavailable',current_execution_authority:false};
  row.recorded_actual_model_calls=recorded?.actual_model_calls??null;row.recorded_simulated_model_calls=recorded?.simulated_model_calls??null;
  row.product_terminal_state=obs?.product_terminal_state??row.terminal_state;
  row.wrapper_terminal_state=obs?.wrapper_terminal_state??row.terminal_state;
  row.last_product_output_status=obs?.last_product_output_status??null;
  row.review_missing_reason=!row.reviews.length?(row.status==='valid'?'Normal product terminal state has no final review':'No trustworthy final review available'):null;
  row.unique_important_error_causes=null;
  row.reviews=row.reviews.map((review,index)=>({...review,quality_status:row.status==='valid'?(obs?.reviews[index]?.quality_status??'not_run'):'not_run',recorded_quality_status:recorded?.observation?.reviews[index]?.quality_status??'not_run',
   understanding_family:obs?.reviews[index]?.understanding_family??null,understanding_rows:obs?.reviews[index]?.understanding_rows??[],unique_important_error_causes:null}));
 }
 report.quality_counts=Object.fromEntries(['provisionally_aligned','violation','undetermined','not_run'].map(k=>[k,report.rows.filter(r=>r.quality_status===k).length]));
 report.observation_counts=Object.fromEntries(['valid','invalid','unavailable'].map(k=>[k,report.rows.filter(r=>r.observation_status===k&&r.observation_execution!=='not_run').length]));
 report.review_pairs=report.review_pairs.map(pair=>({...pair,...compareObservationRows(...['candidate','baseline'].map(arm=>report.rows.find(r=>r.case_id===pair.case_id&&r.repeat===pair.repeat&&r.arm===arm)))}));
 report.all_review_pairs_comparable=report.review_pairs.every(p=>p.comparable_review_rows);
 report.policy=evaluation.policy;report.schema_version='M1-WHOLEFLOW-OBSERVATION-REPORT-0.1';report.unique_important_error_causes=null;
 report.wiring_contract=WIRING;report.wiring=evaluation.wiring;report.attribution_profile=plan.attribution_profile;report.attribution_sources=plan.attribution_sources;
 report.independent_failure_policy=evaluation.independent_failure_policy;
 report.routing_hold_policy=evaluation.routing_hold_policy;report.routing_schema=evaluation.routing_schema;
 report.important_correction_unit='N05 criterion rows at shared raw FINAL-review checkpoints, not unique important error causes';
 report.observation_is_quality_pass=false;report.original_trial_regraded=false;report.final_review_axes_only=true;
 report.scheduling_integrity={status:schedulingFailures.length||[...currentScheduling.values()].some(d=>d.verification_status==='unavailable')?'unavailable':'passed',failures:schedulingFailures};
 report.report_integrity={status:failures.length?'unavailable':'passed',synchronous:true,evidence_count:dependencies.size,
  dependencies:[...dependencies.values()].map(item=>({ref:structuredClone(item.ref),scope:item.global?'report':'rows',slots:[...item.slots]})),failures};
 finalizers.set(report,finalize);
 return report;
 }
 return finalize();
}
export async function saveWholeflowReport(args){
 const built=await buildWholeflowReport(args);
 // The await above is itself a publication boundary. Recheck synchronously again
 // and recompute purely before either JSON or Markdown is written.
 const baseReport=finalizers.get(built)?.()??built,store=new ArtifactStore(args.directory);
 const base=store.append('observation-base-report',baseReport);
 const sidecarValue=buildExpectationSidecar({evaluationRef:args.evaluationRef,baseReportRef:base,roots:args.roots});
 // No await between replay, final source barrier, and the immutable writes.
 for(const ref of [...baseReport.evidence,...sidecarValue.consumed_refs])readArtifact(ref,{roots:args.roots});
 const sidecar=store.append('expectation-sidecar',sidecarValue),report={...baseReport,expectation_sidecar:expectationSummary(sidecarValue,sidecar)};
 const json=store.append('observation-report',report),markdown=store.writeBytes('observation-report',renderWholeflowReport(report),'md');
 return {report,json,markdown,base,sidecar};
}
export function renderWholeflowReport(report){
 const esc=x=>String(x??'unknown').replaceAll('|','\\|').replaceAll('\n',' ');
 const lines=['# Final-review observation and quality','',
  'Observation validity is evidence integrity. It is not quality success, product adoption or user approval.',
  'The checkpoint is raw_final_review_before_adoption. Report delivery and render status describe only the FINAL review, not a hold notice.','',
  '| Slot | observation_status | quality_status | product_adoption | report_delivery | render_check | observation policy allows next | recorded scheduling | scheduling verification | integrity reason | user_final |',
  '|---|---|---|---|---|---|---|---|---|---|---|',
  ...report.rows.map(r=>'| '+[r.slot_id,r.observation_execution==='not_run'?'unavailable (not_run)':r.observation_status,r.quality_status,r.product_adoption,r.report_delivery?.status,r.render_check?.status,r.next_independent_case?.allowed??false,r.execution_continuation.recorded?.action??r.execution_continuation.recorded?.allowed??null,r.execution_continuation.verification_status,r.evidence_error??null,'not_run'].map(esc).join(' | ')+' |'),'',
  'Counts: '+JSON.stringify(report.counts)+'; quality: '+JSON.stringify(report.quality_counts)+'.','',
  'Comparison counts are N05 criterion rows, not unique important error causes. Unknown, missing, undetermined and normal zero-report holds remain null, never zero errors.',
  'Unavailable observations remain excluded from valid comparisons. A separate verified terminal-failure scheduling receipt may have allowed the next independent slot. Recorded scheduling is history, not current execution authority, quality success, retry or product delivery.',
  'R3_B=undetermined; M1_complete=false; user_final=not_run; approval_expanded=false. Policy approval does not confirm any final report.',''];
 return lines.join('\n')+renderExpectationSection(report)+renderDiagnosticSection(report);
}
