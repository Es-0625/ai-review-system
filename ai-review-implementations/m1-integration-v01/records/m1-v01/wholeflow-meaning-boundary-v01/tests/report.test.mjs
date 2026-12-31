import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {syncBuiltinESMExports} from 'node:module';
import {api,prepared,savedBaselineFixture,recordStore,pin,root,qualityFailureRun} from './fixtures.mjs';

test('Task5 collector reaches an eligible P02 field using exact prior execution ownership',async()=>{
 const {buildExpectationSidecar}=await api('observation/expectation-sidecar.mjs'),p=savedBaselineFixture();
 const result=buildExpectationSidecar(p),row=result.checker.subjects.find(r=>r.checkpoint_ids.includes('after-A04'));
 assert.equal(result.checker.applied.eligible_fields,1);assert.equal(row.applied_expectations.field_comparisons.find(f=>f.status!=='not_evaluated').actual,'concrete_proposal');
 assert.equal(result.checker.applied.mismatches,1);assert.ok(row.historical_expectations);
 assert.deepEqual(result.actual_evaluation_plan,p.planRef);assert.deepEqual(result.historical_source_plan,p.sourcePlanRef);assert.notDeepEqual(p.planRef,p.sourcePlanRef);
 const refs=result.consumed_refs.map(r=>r.record_ref);assert.ok(refs.includes(p.fixture.execution_binding.factory_ref.record_ref));
 assert.ok(row.historical_expectations.meaning_evidence_binding.consumed_refs.every(r=>refs.includes(r.record_ref)));
 assert.equal(result.production_report_wired,true);assert.equal(result.checker.production_report_wired,false);assert.equal(result.user_final,'not_run');
});

test('Task5 collector reaches X01 and refuses missing baseline ownership as zero eligible',async()=>{
 const {buildExpectationSidecar}=await api('observation/expectation-sidecar.mjs'),p=savedBaselineFixture('X01');
 const good=buildExpectationSidecar(p);assert.equal(good.checker.applied.eligible_fields,1);
 const bad=structuredClone(p.evaluation);delete bad.rows.find(r=>r.slot_id===p.slot.slot_id).validation;
 const evaluationRef=p.store.append('missing-validation-evaluation',bad),baseReportRef=p.store.append('missing-validation-base',{...p.report,evaluation:evaluationRef});
 const result=buildExpectationSidecar({...p,evaluationRef,baseReportRef});
 assert.equal(result.checker.applied.eligible_fields,0);assert.equal(result.checker.applied.mismatch_rate,null);
 assert.ok(result.collection.exclusions.some(r=>/binding|validation/i.test(r.reason)));
});

test('Task5 missing historical meaning remains explicitly unavailable with its original reason',async()=>{
 const {buildExpectationSidecar}=await api('observation/expectation-sidecar.mjs'),p=savedBaselineFixture();
 // Keep the actual baseline generation pair and ownership intact. Only remove
 // the optional historical context selection in a separate authored envelope.
 const base=structuredClone(p.report);base.rows.find(r=>r.slot_id===p.slot.slot_id).status='unavailable';base.rows.find(r=>r.slot_id===p.slot.slot_id).evidence_error='Saved historical meaning context unavailable';
 const baseReportRef=p.store.append('unavailable-base',base),result=buildExpectationSidecar({...p,baseReportRef});
 assert.equal(result.checker.historical.status,'not_evaluated');assert.equal(result.checker.historical.mismatch_rate,null);
 assert.ok(result.collection.exclusions.some(r=>r.reason==='Saved historical meaning context unavailable'));
});

test('Task7 source and prepared-plan references are independently fixed without execution authority',async()=>{
 const {integrationSources}=await api('source.mjs'),s=integrationSources(),plan=JSON.parse(fs.readFileSync(s.planRef.record_ref));
 assert.equal(s.profile.final_wholeflow_closure,true);assert.equal(s.profile.actual_execution_authority,false);
 assert.equal(plan.schedule.length,156);assert.equal(plan.cases.length,26);assert.deepEqual(plan.attribution_sources,s.sourceRef);
 assert.notEqual(s.planRef.sha256,plan.preparation_source.sha256);assert.deepEqual(plan.historical_source_plan,s.historicalPlanRef);
 assert.ok(s.files.some(r=>r.record_ref===path.join(root,'controller/runner.mjs')));
});

const completed=qualityFailureRun;
test('Task5 main JSON and Markdown link the immutable base report and separate sidecar denominators',async()=>{
 const {p,result:r}=await completed(),side=p.read(r.saved.sidecar),base=p.read(r.saved.base);
 assert.deepEqual(r.evaluation.result.rows.map(row=>row.status),['valid','unavailable','not_run','not_run','not_run','not_run']);assert.ok(side.collection.subject_count>0);
 assert.equal(r.validation.expectation_replay,'passed');assert.deepEqual(side.base_report,r.saved.base);
 assert.deepEqual(r.saved.report.expectation_coverage,base.expectation_coverage);assert.deepEqual(r.saved.report.expectation_sidecar.ref,r.saved.sidecar);
 assert.equal(side.checker.applied.eligible_fields,0);assert.equal(side.checker.applied.mismatch_rate,null);
 assert.equal(r.saved.report.expectation_sidecar.applied.status,'not_evaluated');
 const md=fs.readFileSync(r.saved.markdown.record_ref,'utf8');assert.ok(md.includes(r.saved.sidecar.record_ref));assert.ok(md.includes('not_evaluated'));
 assert.equal(r.saved.report.unique_important_error_causes,null);
});
test('Task5 final replay rejects a freshly pinned but falsely edited sidecar',async()=>{
 const {a,p,result:r}=await completed(),store=recordStore('sidecar-mismatch'),side=p.read(r.saved.sidecar);side.checker.applied.mismatches=0.5;
 const sidecar=store.append('false-sidecar',side),report=structuredClone(r.saved.report);report.expectation_sidecar.ref=sidecar;
 const saved={...r.saved,sidecar,report,json:store.append('false-main',report)};
 await assert.rejects(()=>a.inspectFinalReport({args:p.args,evaluation:r.evaluation,saved}),/sidecar|expectation|differ/i);
});
test('Task5 final replay rejects Markdown changed outside the diagnostic suffix',async()=>{
 const {a,p,result:r}=await completed(),store=recordStore('markdown-mismatch');
 const markdown=store.writeBytes('false-markdown','invented header\n'+fs.readFileSync(r.saved.markdown.record_ref,'utf8'),'md');
 await assert.rejects(()=>a.inspectFinalReport({args:p.args,evaluation:r.evaluation,saved:{...r.saved,markdown}}),/Markdown|markdown/);
});
test('Task5 final boundary rechecks consumed raw references without refreshing pins',async()=>{
 const {a,p,result:r}=await completed(),side=p.read(r.saved.sidecar),target=side.checker.subjects[0].input_ref,originalRead=fs.readFileSync;
 // Inject a changed read without rewriting the preserved fixture or originals.
 fs.readFileSync=function(file,...args){const raw=originalRead.call(this,file,...args);return String(file)===target.record_ref?Buffer.concat([Buffer.from(raw),Buffer.from(' ') ]):raw;};syncBuiltinESMExports();
 try{await assert.rejects(()=>a.inspectFinalReport({args:p.args,evaluation:r.evaluation,saved:r.saved}));}
 finally{fs.readFileSync=originalRead;syncBuiltinESMExports();}
 assert.deepEqual(pin(target.record_ref),target);
});

test('Task5 collector records invalid historical context separately from the intact applied subject',async()=>{
 const {collectExpectationSubjects}=await api('observation/expectation-sidecar.mjs'),p=savedBaselineFixture(),out=JSON.parse(fs.readFileSync(p.fixture.execution_binding.outcome_ref.record_ref)),target=out.semantic_review.artifact;
 const originalRead=fs.readFileSync;fs.readFileSync=function(file,...args){const raw=originalRead.call(this,file,...args);return String(file)===target.record_ref?Buffer.concat([Buffer.from(raw),Buffer.from(' ')]):raw;};syncBuiltinESMExports();
 let collected;
 try{collected=collectExpectationSubjects(p);}finally{fs.readFileSync=originalRead;syncBuiltinESMExports();}
 const index=collected.subjects.findIndex(s=>s.checkpointIds.includes('after-A04'));assert.ok(index>=0);assert.equal(collected.subjects[index].historical,undefined);
 assert.equal(collected.contexts[index].historical_status,'unavailable');assert.match(collected.contexts[index].reason,/SHA-256|byte length/);
 const {buildExpectationReport}=await api('checker/report.mjs'),checked=buildExpectationReport({subjects:[collected.subjects[index]]});
 assert.equal(checked.applied.eligible_fields,1);assert.equal(checked.historical.eligible_fields,0);assert.equal(checked.historical.mismatch_rate,null);
});

test('Task5 wiring rejects substitution of the historical plan for the new fixed prepared plan',async()=>{
 const p=await prepared(),{inspectWiring}=await api('wiring/bindings.mjs');
 assert.throws(()=>inspectWiring(p.args,{...p.plan,meaning_boundary_prepared_plan:p.plan.historical_source_plan}));assert.equal(p.calls.length,0);
});
