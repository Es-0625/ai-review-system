import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {prepared} from './fixtures/routing-fixture.mjs';
import {evaluateStageProfile} from '../entrypoint/evaluate.mjs';
test('whole controller connects candidate 0.4 and unchanged baseline through saved reports',async()=>{
 const p=prepared(),result=await evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'whole-report')});
 assert.equal(result.validation.status,'passed');assert.deepEqual(result.evaluation.result.rows.map(r=>r.status),Array(6).fill('valid'));
 assert.equal(result.actual_model_calls,0);assert.equal(result.M1_complete,false);
 const first=p.inputs.find(x=>x.role==='f01_generation');assert.equal(first.value.contract_version,'F01-CONTRACT-0.4');
 const n05=p.inputs.filter(x=>x.role==='n05_generation');assert.equal(n05.length,3);for(const x of n05){assert.equal(x.value.schema_version,'N05-INPUT-0.2');assert.equal(x.value.verification_tasks[0].original.requirement_stage,'later_review');}
 const baseline=p.inputs.filter(x=>x.role==='baseline_generation');assert.equal(baseline.length,6);for(const x of baseline)assert.equal(x.value.schema_version,'M1-BASELINE-INPUT-0.1');
 for(const row of result.evaluation.result.rows.filter(x=>x.arm==='candidate')){const c=p.read(row.conversation),run=p.read(p.read(c.reviews[0].artifact).run.artifact);assert.equal(run.execution_status,'completed');assert.match(fs.readFileSync(run.published_report.record_ref,'utf8'),/requirement\\_stage/);assert.equal(run.semantic_review.user_final.status,'not_run');}
 fs.writeFileSync(path.join(p.f.dir,'test-result.json'),JSON.stringify({status:'passed',validation:result.validation,evaluation:result.evaluation.artifact,report:result.saved.json,actual_model_calls:0},null,2));
});
