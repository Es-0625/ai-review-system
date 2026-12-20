// Final driver contract: observation completion never grants product/quality approval.
import assert from 'node:assert/strict';
import {readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const states=['valid','invalid','unavailable','not_run','missing_record'];
const qualities=['provisionally_aligned','violation','undetermined','not_run'];
const known=n=>Number.isSafeInteger(n)&&n>=0;
const sum=(rows,key)=>rows.every(r=>known(r[key]))?rows.reduce((n,r)=>n+r[key],0):null;
const counts=(rows,key,values)=>Object.fromEntries(values.map(s=>[s,rows.filter(r=>r[key]===s).length]));
const retained=v=>{assert.equal(v.R3_B,'undetermined');assert.equal(v.user_final,'not_run');assert.equal(v.approval_expanded,false);assert.equal(v.M1_complete,false);};
const completeReview=row=>row.status==='valid'&&row.observation_status==='valid'&&row.quality_status!=='undetermined'&&row.reviews.length>0&&row.reviews.every(r=>r.quality_status!=='undetermined'&&known(r.important_correction_rows)&&!r.meaning_rows.some(m=>m.status==='undetermined')&&!(r.understanding_rows??[]).some(m=>m.status==='undetermined'));
export function inspectFinalReport({args,evaluation,saved}){
 assert.ok(saved?.json&&saved?.markdown&&saved?.report,'Saved JSON and Markdown report required');
 const read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots}));
 const report=read(saved.json),markdown=readArtifact(saved.markdown,{roots:args.roots});assert.ok(markdown.length>0,'Saved Markdown is empty');
 assert.deepEqual(report,saved.report,'Saved and returned reports differ');
 const observed=read(evaluation.artifact);assert.deepEqual(observed,evaluation.result,'Saved and returned evaluations differ');
 const plan=read(args.planRef);const failurePolicy=plan.independent_failure_policy;assert.ok(failurePolicy,'Independent failure policy required');
 assert.deepEqual(read(args.permissionRef).independent_failure_policy,failurePolicy,'Permission failure policy differs');
 assert.deepEqual(observed.independent_failure_policy,failurePolicy,'Evaluation failure policy differs');assert.deepEqual(report.independent_failure_policy,failurePolicy,'Report failure policy differs');
 const failurePolicyValue=read(failurePolicy);assert.equal(failurePolicyValue.schema_version,'M1-INDEPENDENT-FAILURE-POLICY-0.1');assert.equal(plan.schedule.length,156,'Exactly 156 scheduled positions required');assert.equal(plan.cases.length,26);
 assert.equal(observed.schema_version,'M1-WHOLEFLOW-PAIR-RESULT-0.2');assert.equal(report.schema_version,'M1-WHOLEFLOW-OBSERVATION-REPORT-0.1');
 for(const v of [observed,report]){
  retained(v);assert.equal(v.wiring_contract,'M1-WHOLEFLOW-OBSERVATION-WIRING-0.1');assert.deepEqual(v.wiring,args.wiringRef);assert.deepEqual(v.policy,args.policyRef);assert.deepEqual(v.plan,args.planRef);assert.equal(v.execution_mode,'live');
  assert.equal(v.rows.length,156,'Exactly 156 result rows required');assert.equal(new Set(v.rows.map(r=>r.slot_id)).size,156,'Duplicate slot identity');
 }
 assert.deepEqual(observed.permission,args.permissionRef);assert.deepEqual(observed.source_manifest,args.sourceManifestRef);assert.equal(observed.execution_directory,args.directory);assert.equal(observed.automatic_retries,0);assert.equal(observed.whole_execution_deadline_ms,null);
 assert.deepEqual(report.evaluation,evaluation.artifact);assert.equal(report.planned_conversations,156);assert.equal(report.observation_is_quality_pass,false);
 assert.equal(report.overall_nonworsening,null);assert.equal(report.critical_error_count,null);assert.equal(report.overall_accuracy,'pending_user_confirmation');
 let consecutiveFailures=0;
 for(let i=0;i<156;i++){
  const expected=plan.schedule[i],original=observed.rows[i],row=report.rows[i];
  for(const key of ['slot_id','case_id','repeat','arm']){assert.equal(original[key],expected[key],'Evaluation schedule identity mismatch');assert.equal(row[key],expected[key],'Report schedule identity mismatch');}
  const continuation=row.execution_continuation;assert.ok(continuation,'Independent scheduling display required');
  assert.equal(continuation.current_execution_authority,false,'Historical scheduling is not current authority');
  const laterExecuted=observed.rows.slice(i+1).some(r=>r.status!=='not_run');
  if(original.scheduling_record){
   assert.equal(original.status,'unavailable','Failure must remain unavailable');assert.equal(row.status,'unavailable');
   assert.deepEqual(continuation.record,original.scheduling_record);assert.deepEqual(continuation.recorded,original.scheduling_decision);
   const receipt=read(original.scheduling_record);assert.deepEqual(receipt.slot,expected);assert.deepEqual(receipt.diagnostic,original.wiring_failure);assert.deepEqual(receipt.decision,original.scheduling_decision);
   if(receipt.schema_version==='M1-INDEPENDENT-FAILURE-DECISION-0.1'){
    assert.equal(continuation.verification_status,'verified_historical_decision');assert.deepEqual(receipt.next_slot,plan.schedule[i+1]??null);
    assert.deepEqual(receipt.plan,args.planRef);assert.deepEqual(receipt.permission,args.permissionRef);assert.deepEqual(receipt.source_manifest,args.sourceManifestRef);assert.deepEqual(receipt.policy,failurePolicy);
    assert.equal(receipt.verified.status,'verified_recoverable_failure');assert.ok(['provider_capacity','transport_timeout'].includes(receipt.verified.error_class));
    const d=receipt.decision;consecutiveFailures++;assert.equal(d.consecutive_failures,consecutiveFailures);assert.equal(d.error_class,receipt.verified.error_class);
    const pause=consecutiveFailures>=failurePolicyValue.max_consecutive_recoverable_failures,hasNext=i<155;
    assert.equal(d.allowed,hasNext&&!pause);assert.equal(d.action,pause?'pause':hasNext?'continue':'end');
    assert.equal(d.failure_status,'unavailable');for(const key of ['same_conversation_continuation','failed_slot_retry','blocked_output_downstream_use','model_switch'])assert.equal(d[key],false);
   }else{assert.equal(receipt.schema_version,'M1-INDEPENDENT-FAILURE-BLOCKED-0.1');assert.equal(continuation.verification_status,'verified_block_record');}
   if(!receipt.decision.allowed)assert.equal(laterExecuted,false,'Blocked scheduling cannot justify later execution');
  }else if(original.status==='valid'){
   consecutiveFailures=0;assert.deepEqual(continuation.recorded,original.observation?.next_independent_case??null);assert.deepEqual(continuation.record,original.validation??null);
   assert.equal(continuation.verification_status,row.status==='valid'?'verified_observation_policy':'unavailable');
  }else{assert.equal(laterExecuted,false,'Failure without scheduling receipt cannot justify later execution');assert.equal(continuation.verification_status,original.status==='not_run'?'not_run':'unavailable');}
  assert.ok(states.includes(row.status));assert.ok(states.slice(0,4).includes(original.status));
  assert.equal(row.recorded_status,original.status,'Recorded status differs');assert.deepEqual(row.recorded_validation,original.validation??null,'Recorded validation differs');
  assert.deepEqual(row.conversation,original.conversation??null);assert.equal(row.recorded_actual_model_calls,original.actual_model_calls??null,'Recorded call history differs');
  assert.deepEqual(row.recorded_next_independent_case,original.observation?.next_independent_case??null,'Recorded continuation differs');
  assert.ok(row.actual_model_calls===null||known(row.actual_model_calls));assert.ok(original.actual_model_calls===null||known(original.actual_model_calls));
  assert.equal(row.user_final,'not_run');assert.equal(row.approval_expanded,false);assert.ok(qualities.includes(row.quality_status));
  assert.equal(row.observation_execution,original.status==='not_run'?'not_run':'executed');
  if(original.status==='not_run'){assert.equal(row.status,'not_run');assert.equal(row.actual_model_calls,0);}
  if(row.status==='valid'){
   assert.equal(original.status,'valid','No retrospective promotion');assert.equal(row.observation_status,'valid');assert.equal(row.actual_model_calls,original.actual_model_calls);
   assert.equal(row.evidence_error,null);assert.deepEqual(row.validity_errors,[]);
   for(const axis of ['quality_status','product_adoption','report_delivery','render_check'])assert.deepEqual(row[axis],original.observation[axis],'Recorded '+axis+' differs');
   assert.deepEqual(row.next_independent_case,original.observation.next_independent_case);
  }else assert.equal(row.next_independent_case.allowed,false,'Unavailable observation cannot authorize next case');
  if(['violation','undetermined'].includes(row.quality_status)){
   assert.equal(row.product_adoption,'blocked','Final quality must keep product adoption blocked');
   assert.ok(['not_run','blocked'].includes(row.report_delivery.status),'Final quality must keep delivery blocked or unperformed');
   // Only a trustworthy valid observation carries these historical protections.
   // A pre-observation W2 failure legitimately leaves them absent; retain that
   // absence while the current diagnostic row remains unavailable/next=false.
   if(row.status==='valid'){assert.equal(original.observation.same_conversation_continuation,false);assert.equal(original.observation.blocked_output_downstream_use,false);}
  }
 }
 const currentCounts=counts(report.rows,'status',states);assert.deepEqual(report.counts,currentCounts,'Report counts disagree with current rows');
 const qualityCounts=counts(report.rows,'quality_status',qualities);assert.deepEqual(report.quality_counts,qualityCounts,'Quality counts disagree');
 assert.deepEqual(report.observation_counts,counts(report.rows.filter(r=>r.observation_execution!=='not_run'),'observation_status',['valid','invalid','unavailable']));
 assert.equal(observed.actual_model_calls,sum(observed.rows,'actual_model_calls'));assert.equal(report.actual_model_calls,sum(report.rows,'actual_model_calls'));
 const coverage=report.expectation_coverage;assert.equal(coverage.planned_conversations,156);assert.equal(coverage.compared_conversations,currentCounts.valid);assert.equal(coverage.excluded_conversations,156-currentCounts.valid);assert.deepEqual(coverage.excluded_by_status,Object.fromEntries(states.slice(1).map(s=>[s,currentCounts[s]])));
 if(coverage.compared_explicit_fields===0)assert.equal(coverage.explicit_field_mismatches,null,'Unknown comparisons are not zero errors');
 assert.equal(report.repeat_groups.length,52,'Exactly 52 repeat groups required');
 let index=0;for(const c of plan.cases)for(const arm of ['candidate','baseline']){
  const group=report.repeat_groups[index++];assert.equal(group.case_id,c.case_id);assert.equal(group.arm,arm);assert.equal(group.planned_repetitions,3);assert.equal(group.valid_repetitions,report.rows.filter(r=>r.case_id===c.case_id&&r.arm===arm&&r.status==='valid').length);
 }
 assert.equal(report.review_pairs.length,78,'Exactly 78 planned review pairs required');index=0;
 for(const c of plan.cases)for(let repeat=1;repeat<=3;repeat++){
  const pair=report.review_pairs[index++];assert.equal(pair.case_id,c.case_id);assert.equal(pair.repeat,repeat);
  const [a,b]=['candidate','baseline'].map(arm=>report.rows.find(r=>r.case_id===c.case_id&&r.repeat===repeat&&r.arm===arm));
  const comparable=completeReview(a)&&completeReview(b)&&JSON.stringify(a.reviews.map(r=>r.checkpoint_ids))===JSON.stringify(b.reviews.map(r=>r.checkpoint_ids));
  assert.equal(pair.comparable_review_rows,comparable,'Pair comparison availability differs');
  assert.equal(pair.candidate_correction_rows,comparable?a.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,'Unknown comparison must stay null');
  assert.equal(pair.baseline_correction_rows,comparable?b.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,'Unknown comparison must stay null');assert.equal(pair.unique_important_error_causes,null);
 }
 const variants=plan.cases.filter(c=>c.kind!=='development');assert.equal(report.variant_groups.length,variants.length*6,'Every planned R02/R03 variant position required');index=0;
 for(const c of variants){
  const base=read(c.data).provenance.source_case_id;assert.ok(plan.cases.some(p=>p.case_id===base));
  for(const arm of ['candidate','baseline'])for(let repeat=1;repeat<=3;repeat++){
   const group=report.variant_groups[index++];assert.equal(group.kind,c.kind);assert.equal(group.base_case,base);assert.equal(group.variant,c.case_id);assert.equal(group.arm,arm);assert.equal(group.repeat,repeat);
   assert.deepEqual(group.input_equivalence_confirmation,c.kind==='equivalent_expression'?c.equivalence_confirmation:null);assert.equal(group.output_equivalence_approved,false);
   const members=[base,c.case_id].map(id=>report.rows.find(r=>r.case_id===id&&r.arm===arm&&r.repeat===repeat));
   if(members.some(r=>r.status!=='valid'))assert.equal(group.structural_same,null,'Unavailable variant comparison stays unknown');else assert.equal(typeof group.structural_same,'boolean');
  }
 }
 const completed=observed.status==='valid'&&report.report_integrity.status==='passed'&&currentCounts.valid===156&&report.rows.every(r=>r.next_independent_case.allowed===true);
 const quality_status=qualityCounts.violation?'violation':qualityCounts.undetermined?'undetermined':qualityCounts.not_run?'not_run':'provisionally_aligned';
 return {status:'passed',observations_completed:completed,quality_status,overall_quality_pass:qualityCounts.violation?false:null,counts:currentCounts,quality_counts:qualityCounts,actual_model_calls:report.actual_model_calls,recorded_actual_model_calls:observed.actual_model_calls,report:saved.json,markdown:saved.markdown,comparison_denominator:78,repeat_group_denominator:52,...{R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false}};
}
