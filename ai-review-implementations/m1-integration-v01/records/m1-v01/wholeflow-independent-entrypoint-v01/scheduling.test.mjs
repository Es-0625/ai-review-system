import test from 'node:test';import assert from 'node:assert/strict';import path from 'node:path';
import {world,here,reportFixture,json,limits} from './test-support.mjs';
async function setup(kind='continue'){
 const w=world(),f=reportFixture(w,'complete'),n=kind==='pause'?2:1;
 for(let i=0;i<156;i++){
  const a=f.rows[i],b=f.reportValue.rows[i],fail=i<n,notRun=kind==='pause'&&i>=n;if(!fail&&!notRun)continue;
  a.status=b.status=b.recorded_status=notRun?'not_run':'unavailable';a.actual_model_calls=b.actual_model_calls=b.recorded_actual_model_calls=notRun?0:1;
  a.observation={observation_status:'unavailable',quality_status:'not_run',product_adoption:'not_run',report_delivery:{status:'not_run'},render_check:{status:'not_run'},next_independent_case:{allowed:false},...limits};
  Object.assign(b,a.observation,{recorded_next_independent_case:a.observation.next_independent_case,observation_execution:notRun?'not_run':'executed',reviews:[],turns:[]});
  if(notRun){b.execution_continuation={recorded:a.observation.next_independent_case,record:a.validation,verification_status:'not_run',current_execution_authority:false};continue;}
  const decision={allowed:i===0,action:i===0?'continue':'pause',reason:i===0?'preserved_recoverable_failure':'consecutive_recoverable_failures',error_class:'provider_capacity',consecutive_failures:i+1,failure_status:'unavailable',same_conversation_continuation:false,failed_slot_retry:false,blocked_output_downstream_use:false,model_switch:false};
  a.wiring_failure=w.record('diagnostic',{authored_fixture_only:true});a.scheduling_decision=decision;
  a.scheduling_record=w.record('scheduling',{schema_version:'M1-INDEPENDENT-FAILURE-DECISION-0.1',slot:f.plan.schedule[i],next_slot:f.plan.schedule[i+1],diagnostic:a.wiring_failure,decision,plan:f.args.planRef,permission:f.args.permissionRef,source_manifest:f.args.sourceManifestRef,policy:f.failurePolicyRef,verified:{status:'verified_recoverable_failure',error_class:'provider_capacity'}});
  b.execution_continuation={recorded:decision,record:a.scheduling_record,verification_status:'verified_historical_decision',current_execution_authority:false};
 }
 const r=f.reportValue;r.counts=Object.fromEntries(['valid','invalid','unavailable','not_run','missing_record'].map(s=>[s,r.rows.filter(x=>x.status===s).length]));
 r.quality_counts=Object.fromEntries(['provisionally_aligned','violation','undetermined','not_run'].map(s=>[s,r.rows.filter(x=>x.quality_status===s).length]));
 r.observation_counts=Object.fromEntries(['valid','invalid','unavailable'].map(s=>[s,r.rows.filter(x=>x.observation_execution!=='not_run'&&x.observation_status===s).length]));
 r.actual_model_calls=r.rows.reduce((n,x)=>n+x.actual_model_calls,0);r.expectation_coverage.compared_conversations=r.counts.valid;r.expectation_coverage.excluded_conversations=156-r.counts.valid;r.expectation_coverage.excluded_by_status=Object.fromEntries(Object.entries(r.counts).filter(([k])=>k!=='valid'));
 for(const g of r.repeat_groups)g.valid_repetitions=r.rows.filter(x=>x.case_id===g.case_id&&x.arm===g.arm&&x.status==='valid').length;
 for(const p of r.review_pairs)if(r.rows.some(x=>x.case_id===p.case_id&&x.repeat===p.repeat&&x.status!=='valid'))Object.assign(p,{comparable_review_rows:false,candidate_correction_rows:null,baseline_correction_rows:null});
 function seal(){f.refresh();const v=JSON.parse(w.read(f.evaluation.artifact));v.status='incomplete';v.actual_model_calls=r.actual_model_calls;f.evaluation.result=w.realm(v);f.evaluation.artifact=w.record('scheduled-evaluation',v);r.evaluation=f.evaluation.artifact;f.report.report=w.realm(r);f.report.json=w.record('scheduled-report',r);}
 seal();const m=await w.load(path.join(here,'final-report.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));return {f,w,seal,check:()=>m.inspectFinalReport({args:f.args,evaluation:f.evaluation,saved:f.report})};
}
test('one unavailable plus155 valid observations remains incomplete and preserves separate scheduling',async()=>{const x=await setup();const r=x.check();assert.equal(r.observations_completed,false);assert.equal(r.counts.unavailable,1);assert.equal(r.counts.valid,155);assert.equal(x.f.reportValue.rows[0].next_independent_case.allowed,false);assert.equal(x.f.reportValue.rows[0].execution_continuation.recorded.allowed,true);assert.equal(r.overall_quality_pass,null);});
test('two independent recoverable failures preserve154 not_run slots',async()=>{const x=await setup('pause');const r=x.check();assert.equal(r.counts.unavailable,2);assert.equal(r.counts.not_run,154);assert.equal(r.observations_completed,false);});
test('missing scheduling receipt cannot justify155 later executions',async()=>{const x=await setup();delete x.f.rows[0].scheduling_record;x.seal();assert.throws(x.check,/without scheduling receipt/);});
test('forged next slot fails the final driver check',async()=>{const x=await setup();const a=x.f.rows[0],v=JSON.parse(x.w.read(a.scheduling_record));v.next_slot=x.f.plan.schedule[2];a.scheduling_record=x.w.record('forged-next',v);x.f.reportValue.rows[0].execution_continuation.record=a.scheduling_record;x.seal();assert.throws(x.check);});
test('recoverable failure cannot be promoted to a valid observation',async()=>{const x=await setup();x.f.rows[0].status='valid';x.seal();assert.throws(x.check,/Failure must remain unavailable/);});
test('historical decision verification unavailable blocks final scheduling acceptance',async()=>{const x=await setup();x.f.reportValue.rows[0].execution_continuation.verification_status='unavailable';x.seal();assert.throws(x.check,/verified_historical_decision/);});
