import test from 'node:test';import assert from 'node:assert/strict';import path from 'node:path';import fs from 'node:fs';
import {attempts} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-execution-binding-v02/tests/support.mjs';
import {prepared} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-evaluation-v01/tests/fixtures/routing-fixture.mjs';
import {evaluateStageProfile} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-execution-binding-v02/pipeline/evaluate.mjs';
test('new Worker controller and report chain preserve failed quality and continue six independent authored conversations',async()=>{
 const p=prepared({candidateQuality:'violation',baselineQuality:'undetermined'}),r=await evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'new-whole-report')});
 assert.equal(r.validation.status,'passed');assert.equal(r.actual_model_calls,0);assert.equal(r.evaluation.result.rows.length,6);
 for(const row of r.evaluation.result.rows){assert.equal(row.status,'valid');assert.equal(row.observation.product_adoption,'blocked');assert.equal(row.observation.quality_status,row.arm==='candidate'?'violation':'undetermined');}
 assert.equal(r.M1_complete,false);assert.equal(r.R3_B,'undetermined');assert.equal(r.user_final,'not_run');assert.equal(r.approval_expanded,false);assert.deepEqual(attempts,[]);
 fs.writeFileSync(path.join(process.env.M1_OBSERVATION_PROOF,'integration-observation.json'),JSON.stringify({status:'passed',authored_conversations:6,actual_model_calls:0,product_adoption:'blocked_all_six',worker_controller_report:'passed',evaluation:r.evaluation.artifact,report:r.saved.json,validation:r.validation,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false},null,2)+'\n',{flag:'wx'});
});
