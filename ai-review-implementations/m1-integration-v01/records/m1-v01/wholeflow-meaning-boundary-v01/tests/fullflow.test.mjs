import test,{after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {api,prepared,root,recordStore,blockingNext,qualityFailureRun} from './fixtures.mjs';

let currentFailure;
test('Task5 current F01 M06 violation blocks N05 and leaves every later slot not_run',async()=>{
 const a=await api(),p=await prepared({transform:(role,value)=>{if(role==='f01_meaning')value.ai_rows.find(r=>r.criterion_id==='M06').ai_result='violation';return value;}});
 const r=await a.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')}),row=r.saved.report.rows[0];
 assert.equal(r.validation.status,'passed');assert.equal(row.status,'invalid');assert.equal(row.failure_diagnostic.primary_cause.code,'F01_SEMANTIC_VIOLATION');
 assert.deepEqual(row.failure_diagnostic.primary_cause.criteria,['M06']);assert.equal(row.next_independent_case.allowed,false);
 assert.ok(r.evaluation.result.rows.slice(1).every(x=>x.status==='not_run'));assert.equal(p.calls.some(x=>x.role==='n05_generation'),false);
 const c=p.read(row.conversation),monitor=p.read(c.turns[0].monitor_ref),meaning=p.read(monitor.meaning_artifact),request=p.read(meaning.request_ref);
 assert.equal(request.meaning_judgment_policy.version,'M1-SEMANTIC-BOUNDARY-0.1');assert.equal(row.failure_diagnostic.unique_important_error_causes,null);assert.equal(row.failure_diagnostic.criterion_row_count,1);
 assert.equal(r.actual_model_calls,0);currentFailure={p,r};
});
test('Task5 saved F01 diagnostic refuses an omitted current policy envelope',async()=>{
 assert.ok(currentFailure);const {p,r}=currentFailure,{inspectF01Failure}=await api('observation/f01-diagnostics.mjs'),store=recordStore('missing-current-policy');
 const c=p.read(r.evaluation.result.rows[0].conversation),turn=c.turns[0],monitor=p.read(turn.monitor_ref),meaning=p.read(monitor.meaning_artifact),request=p.read(meaning.request_ref);
 delete request.meaning_judgment_policy;meaning.request_ref=store.append('request-without-policy',request);monitor.meaning_artifact=store.append('meaning-without-policy',meaning);
 c.turns[0].monitor_ref=store.append('monitor-without-policy',monitor);const conversationRef=store.append('conversation-without-policy',c);
 const diagnostic=await inspectF01Failure({conversationRef,roots:p.roots});assert.equal(diagnostic.status,'unavailable');assert.equal(diagnostic.primary_cause,null);
 assert.equal(diagnostic.error.code,'SEMANTIC_BOUNDARY_ENVELOPE_INVALID');assert.equal(diagnostic.next_independent_case_allowed,false);
});
test('Task5 trustworthy final N05 quality failure preserves raw report, blocks adoption and advances independent slots',async()=>{
 const {p,result:r}=await qualityFailureRun();
 assert.equal(r.validation.status,'passed');assert.deepEqual(r.evaluation.result.rows.map(x=>x.status),['valid','unavailable','not_run','not_run','not_run','not_run']);
 assert.equal(p.failureCalls.length,1);assert.equal(p.failureCalls[0].slot_id,'LOCAL-R1-baseline');assert.equal(r.evaluation.result.rows[1].simulated_model_calls,1);
 for(const row of r.saved.report.rows.filter(r=>r.arm==='candidate'&&r.status==='valid')){
  assert.equal(row.quality_status,'violation');assert.equal(row.product_adoption,'blocked');assert.ok(['not_run','blocked'].includes(row.report_delivery.status));
  assert.equal(row.next_independent_case.allowed,true);assert.ok(row.reviews.length>0);assert.ok(row.reviews.every(v=>v.raw_output&&v.meaning_record));
 }
 assert.equal(r.evaluation.result.automatic_retries,0);assert.equal(r.validation.overall_quality_pass,false);assert.equal(r.saved.report.M1_complete,false);
});
test('Task5 current pause and simulation credentials cannot authorize live dispatch',async()=>{
 const a=await api(),p=await prepared();await assert.rejects(()=>a.runPairSchedule({...p.args,executionMode:'live'}));
 p.control.action='pause';p.control.authorized=false;p.saveControl();await assert.rejects(()=>a.runPairSchedule(p.args));assert.equal(p.calls.length,0);
});
test('Task5 inspection worker retains data-only arguments and imports the new runner',async()=>{
 await api();const worker=fs.readFileSync(path.join(root,'controller/inspection-worker.mjs'),'utf8'),entry=fs.readFileSync(path.join(root,'controller/inspection-worker-entry.mjs'),'utf8');
 const keys=worker.match(/const KEYS=([\s\S]*?);/)[1];assert.equal(keys.includes('localRunnerFactory'),false);assert.equal(keys.includes('transportFactory'),false);
 assert.ok(entry.includes("from './runner.mjs'"));assert.ok(entry.includes('Inspection cannot execute a simulation'));
});


test('Task5 preserved terminal capacity receipt permits next slot while uncertain receipt remains blocked',async()=>{
 const a=await api(),p=await prepared({failure:ctx=>ctx.slot.slot_id==='LOCAL-R1-candidate'&&ctx.role==='f01_generation'?{}:blockingNext(ctx)});
 const r=await a.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')}),row=r.evaluation.result.rows[0];
 assert.equal(row.status,'unavailable');assert.equal(row.scheduling_decision.action,'continue');assert.equal(row.scheduling_decision.failed_slot_retry,false);
 assert.equal(r.evaluation.result.rows[1].status,'unavailable');assert.equal(r.evaluation.result.rows[1].scheduling_decision.action,'stop');
 assert.ok(r.evaluation.result.rows.slice(2).every(x=>x.status==='not_run'));assert.equal(p.failureCalls.length,2);assert.equal(r.validation.status,'passed');
 const d=p.read(r.evaluation.result.rows[1].wiring_failure),factory=p.read(d.transport_summary),wire=p.read(factory.roles.at(-1).transport_record);
 assert.equal(p.read(wire.source_transport_record).start_uncertain,true);assert.equal(wire.start_uncertain,true);
 const {inspectTerminalFailure}=await api('controller/failure-evidence.mjs');assert.throws(()=>inspectTerminalFailure({transportRef:factory.roles.at(-1).transport_record,roots:p.roots}));
});
test('Task5 generic format failure stays blocked and is never reused',async()=>{
 const a=await api(),p=await prepared({badFormat:'f01_generation'}),r=await a.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')});
 assert.ok(['invalid','unavailable'].includes(r.evaluation.result.rows[0].status));assert.ok(r.evaluation.result.rows.slice(1).every(x=>x.status==='not_run'));
 assert.equal(p.calls.some(x=>x.role==='n05_generation'),false);assert.equal(r.evaluation.result.automatic_retries,0);
});
test('Task5 verified routing hold preserves its separate continuation receipt',async()=>{
 const a=await api(),p=await prepared({hold:slot=>slot.slot_id==='LOCAL-R1-candidate',failure:blockingNext}),r=await a.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')});
 const row=r.evaluation.result.rows[0];assert.equal(row.status,'unavailable');assert.equal(row.routing_hold.decision.action,'continue');
 assert.equal(row.observation.next_independent_case.allowed,false);assert.equal(r.evaluation.result.rows[1].simulated_model_calls,1);assert.equal(r.evaluation.result.rows[1].scheduling_decision.action,'stop');assert.ok(r.evaluation.result.rows.slice(2).every(x=>x.status==='not_run'));
 assert.equal(r.saved.report.rows[0].execution_continuation.verification_status,'verified_routing_hold_decision');
});

after(()=>{
 assert.deepEqual(globalThis.localForbiddenAttempts,[]);
 fs.writeFileSync(path.join(process.env.TASK05_PROOF_DIR,'task05-no-model-guard.json'),JSON.stringify({forbidden_attempts:globalThis.localForbiddenAttempts,actual_model_calls:0,probe_calls:0,automatic_retries:0,semantic_accuracy_verified:false})+'\n',{flag:'wx'});
});
