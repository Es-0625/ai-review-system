import test from 'node:test';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {prepared} from './fixtures.mjs';
import {runPairSchedule} from '../wholeflow-observation-wiring-v02/runner.mjs';
import {saveWholeflowReport} from '../wholeflow-observation-wiring-v02/report.mjs';
import {jsonBytes,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
for(const state of ['aligned','violation','undetermined'])test('final baseline B-only '+state+' stays separate and permits independent observation',async()=>{
 const p=prepared({candidateQuality:state==='undetermined'?state:undefined,transform:(role,value)=>{if(role==='baseline_meaning'&&value.review)value.understanding[0].status=state;return value;}}),r=await runPairSchedule(p.args);
 assert.equal(r.result.status,'valid');for(const row of r.result.rows.filter(x=>x.arm==='baseline')){assert.equal(row.observation.quality_status,state==='aligned'?'provisionally_aligned':state);assert.equal(row.observation.product_adoption,state==='aligned'?'accepted':'blocked');assert.equal(row.observation.next_independent_case.allowed,true);assert.equal(row.observation.reviews[0].understanding_family,'B-M01-M08');assert.equal(row.observation.reviews[0].understanding_rows[0].status,state);assert.ok(row.observation.reviews[0].meaning_rows.every(x=>x.status==='aligned'));}
 if(state==='undetermined')for(const row of r.result.rows.filter(x=>x.arm==='candidate')){assert.equal(row.observation.quality_status,'undetermined');assert.equal(row.observation.product_adoption,'blocked');assert.equal(row.observation.next_independent_case.allowed,true);}
 const saved=await saveWholeflowReport({evaluationRef:r.artifact,roots:p.roots,directory:join(p.f.dir,'B-report')});assert.equal(saved.report.counts.valid,6);if(state==='undetermined')assert.ok(saved.report.review_pairs.every(p=>p.candidate_correction_rows===null&&p.baseline_correction_rows===null));
});
test('normal authored holds invoke only required roles and have no final zero-error review',async()=>{
 const p=prepared({transform:(role,value)=>{if(role==='baseline_generation')Object.assign(value,{status:'on_hold',questions:[],review:null,resume_conditions:['Provide the missing local decision.']});return value;}});
 const original=p.f.options.transportFactory;
 p.f.options.transportFactory=async ctx=>{const t=await original(ctx);return {...t,async invoke(args){const r=await t.invoke(args);if(ctx.role!=='f01_generation')return r;const out=JSON.parse(r.outputBytes);out.questions=[];out.decision.status='on_hold';out.decision.reason_code='required_answer_unknown';out.next_action.type='hold';out.next_action.target_ids=out.decision.unknown_ids;out.next_action.resume_condition='Provide the missing local decision.';r.outputBytes=jsonBytes(out);return r;}};};
 const r=await runPairSchedule(p.args);assert.equal(r.result.status,'valid',JSON.stringify(r.result.rows.map(x=>({status:x.status,error:x.error,errors:x.observation?.errors}))));
 assert.ok(p.calls.every(x=>['f01_generation','f01_meaning','baseline_generation','baseline_meaning'].includes(x.role)));
 for(const row of r.result.rows){assert.equal(row.observation.quality_status,'not_run');assert.equal(row.observation.product_adoption,'not_run');assert.equal(row.observation.reviews.length,0);const v=p.read(row.validation);assert.equal(v.wiring.links.length,2);}
 const saved=await saveWholeflowReport({evaluationRef:r.artifact,roots:p.roots,directory:join(p.f.dir,'hold-report')});assert.ok(saved.report.review_pairs.every(p=>!p.comparable_review_rows&&p.candidate_correction_rows===null&&p.baseline_correction_rows===null));
});
test('unknown dispatch accounting remains null after runner failure without receipt',async()=>{
 const p=prepared({beforeLocal:()=>{throw new Error('Authored runner failed before observable dispatch/receipt');}}),r=await runPairSchedule(p.args),row=r.result.rows[0];assert.equal(row.status,'unavailable');assert.equal(row.simulated_model_calls,null);const d=p.read(row.wiring_failure);assert.equal(d.original_factory_rows[0].simulated_model_calls,null);assert.equal(d.original_factory_rows[0].actual_model_calls,0);assert.ok(r.result.rows.slice(1).every(x=>x.status==='not_run'));
});
