import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,writeFileSync} from 'node:fs';
import {prepared} from './controller-fixture.mjs';
const {runPairSchedule}=await import(existsSync(new URL('../runner.mjs',import.meta.url))?'../runner.mjs':'../../wholeflow-controller-proposal-v14/runner.mjs');
for(const arm of ['candidate','baseline'])test(arm+' final violation remains blocked while all independent slots run',async()=>{
 const p=prepared({[arm+'Quality']:'violation'}),r=await runPairSchedule(p.args);
 assert.equal(r.result.rows.length,6);assert.ok(r.result.rows.every(row=>row.status==='valid'),JSON.stringify(r.result.rows));
 const failed=r.result.rows.filter(row=>row.arm===arm);
 assert.ok(failed.every(row=>row.observation.quality_status==='violation'&&row.observation.product_adoption==='blocked'));
 assert.ok(failed.every(row=>row.observation.render_check.status==='not_run'&&row.observation.report_delivery.status==='not_run'));
 assert.equal(p.calls.length,36);
 for(const slot of p.plan.schedule){const initial=p.inputs.find(x=>x.slot_id===slot.slot_id&&['f01_generation','baseline_generation'].includes(x.role)).value;
  assert.equal(initial.prior_turns?.length??initial.base_revision,0);assert.equal(initial.sources.length,p.f.options.ledger.initial_sources.length);}
 assert.equal(r.result.automatic_retries,0);assert.equal(r.result.user_final,'not_run');assert.equal(r.result.M1_complete,false);
});
test('undetermined is retained and is not a zero-error review',async()=>{
 const p=prepared({candidateQuality:'undetermined',baselineQuality:'undetermined'}),r=await runPairSchedule(p.args);
 assert.ok(r.result.rows.every(row=>row.status==='valid'),JSON.stringify(r.result.rows));
 assert.ok(r.result.rows.every(row=>row.observation.quality_status==='undetermined'&&row.observation.reviews[0].important_correction_rows===null));
});
test('absent narrow policy keeps legacy first-quality-failure stop',async()=>{
 const p=prepared({candidateQuality:'violation',disablePolicy:true}),r=await runPairSchedule(p.args);
 assert.equal(r.result.rows[0].status,'invalid');assert.ok(r.result.rows.slice(1).every(row=>row.status==='not_run'));assert.equal(p.calls.length,7);
});
for(const arm of ['candidate','baseline'])test(arm+' intermediate meaning failure never consumes an answer',async()=>{
 const p=prepared({[arm==='candidate'?'intermediateCandidate':'intermediateBaseline']:true}),r=await runPairSchedule(p.args);
 const row=r.result.rows.find(row=>row.arm===arm);assert.notEqual(row.status,'valid');
 const events=p.calls.filter(x=>x.slot_id===row.slot_id);assert.deepEqual(events.map(x=>x.role),arm==='candidate'?['f01_generation','f01_meaning']:['baseline_generation','baseline_meaning']);
 const c=p.read(row.conversation);assert.deepEqual(c.supplied_answer_ids,[]);assert.deepEqual(c.routes,[]);
});
for(const badFormat of ['n05_generation','baseline_generation','n05_meaning','baseline_meaning'])test('malformed '+badFormat+' stops all later independent cases',async()=>{
 const p=prepared({badFormat}),r=await runPairSchedule(p.args);const index=r.result.rows.findIndex(row=>row.status!=='valid');assert.ok(index>=0);
 assert.ok(r.result.rows.slice(index+1).every(row=>row.status==='not_run'));assert.equal(r.result.rows[index].observation?.next_independent_case.allowed??false,false);
});
for(const change of ['cancel','permission','source'])test('post-generation '+change+' remains blocking even when final meaning could be valid',async()=>{
 const p=prepared({afterRole:({context,control,saveControl,code})=>{if(context.role==='n05_generation'){if(change==='source')writeFileSync(code.record_ref,'changed');else{if(change==='cancel')control.action='cancel';else control.authorized=false;saveControl();}}}});
 const r=await runPairSchedule(p.args);assert.notEqual(r.result.rows[0].status,'valid');assert.ok(r.result.rows.slice(1).every(row=>row.status==='not_run'));
 for(const row of r.result.rows){assert.ok(row.observation,'Every planned row retains distinct observation axes');for(const field of ['observation_status','quality_status','product_adoption','report_delivery','render_check','next_independent_case','user_final'])assert.ok(field in row.observation,field);}
});
test('tampered explicit policy binding fails before any invocation',async()=>{
 const p=prepared();p.args.policyRef={...p.args.policyRef,sha256:'0'.repeat(64)};await assert.rejects(runPairSchedule(p.args));assert.equal(p.calls.length,0);
});
for(const badTransport of ['n05_generation','baseline_generation'])test(badTransport+' transport failure remains fail-closed',async()=>{
 const p=prepared({badTransport}),r=await runPairSchedule(p.args);const i=r.result.rows.findIndex(row=>row.status!=='valid');assert.ok(i>=0);assert.ok(r.result.rows.slice(i+1).every(row=>row.status==='not_run'));
});
