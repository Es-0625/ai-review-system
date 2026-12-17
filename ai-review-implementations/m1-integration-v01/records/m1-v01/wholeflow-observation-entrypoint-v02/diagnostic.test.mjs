import test from 'node:test';import assert from 'node:assert/strict';import path from 'node:path';import fs from 'node:fs';
import {R,here,world,reportFixture,descriptor,json} from './test-support.mjs';import {diagnosticFixture} from './diagnostic-fixture.mjs';import {executeScenario} from './orchestration-harness.mjs';
const version=process.env.M1_DIAGNOSTIC_HELPER_VERSION??'v02';assert.ok(['v01','v02'].includes(version));
const helper=path.join(R,'wholeflow-observation-entrypoint-'+version,'final-report.mjs');
const counts={valid:0,invalid:0,unavailable:1,not_run:155,missing_record:0};
async function diagnostic(quality,calls){
 const w=world(),f=diagnosticFixture(w,reportFixture(w,'partial'),quality,calls),original=w.read(f.evaluation.artifact),saved=w.read(f.report.json);
 const actual=await w.load(helper,new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));
 let result,error;try{result=actual.inspectFinalReport({args:f.args,evaluation:f.evaluation,saved:f.report});}catch(e){error={name:e.name,code:e.code,message:e.message};}
 const history=JSON.parse(w.read(f.evaluation.artifact)).rows[0];
 assert.equal(Object.hasOwn(history,'validation'),false);assert.equal(Object.hasOwn(history.observation,'same_conversation_continuation'),false);assert.equal(Object.hasOwn(history.observation,'blocked_output_downstream_use'),false);
 assert.ok(w.read(f.evaluation.artifact).equals(original));assert.ok(w.read(f.report.json).equals(saved));
 const record={quality,authored_calls:calls,helper:descriptor(helper),error:error??null,result:result??null,history_fields_absent:true,evaluation_bytes_unchanged:true,report_bytes_unchanged:true,actual_model_calls:0};
 if(process.env.M1_ENTRYPOINT_SEALED_OUTPUT)fs.writeFileSync(path.join(process.env.M1_ENTRYPOINT_SEALED_OUTPUT,'diagnostic-'+quality+'-'+(calls===null?'unknown':'known')+'.json'),json(record),{flag:'wx'});
 assert.equal(error,undefined,JSON.stringify(error));assert.equal(result.status,'passed');assert.equal(result.observations_completed,false);assert.deepEqual(JSON.parse(JSON.stringify(result.counts)),counts);assert.equal(result.quality_status,quality);assert.equal(result.actual_model_calls,calls);assert.equal(result.recorded_actual_model_calls,calls);
 assert.ok(f.report.report.review_pairs.every(p=>!p.comparable_review_rows&&p.candidate_correction_rows===null&&p.baseline_correction_rows===null));assert.equal(f.report.report.rows[0].next_independent_case.allowed,false);assert.equal(f.report.report.rows[0].report_delivery.status,'not_run');
 const driver=await executeScenario('diagnostic-'+quality+'-'+(calls===null?'unknown':'known'));
 assert.equal(driver.error,null);assert.equal(driver.exit_code,1);assert.equal(driver.summary.observations_completed,false);assert.equal(driver.summary.failure,null);assert.equal(driver.summary.report_validation.status,'passed');assert.deepEqual(driver.summary.counts,counts);assert.equal(driver.summary.quality_counts[quality],1);assert.equal(driver.summary.quality_status,quality);assert.equal(driver.summary.actual_model_calls,calls);assert.equal(driver.summary.recorded_actual_model_calls,calls);
 assert.equal(Object.hasOwn(driver.diagnostic_history.observation,'same_conversation_continuation'),false);assert.equal(Object.hasOwn(driver.diagnostic_history.observation,'blocked_output_downstream_use'),false);
}
test('unavailable final violation with known calls preserves absent history and partial driver counts',async()=>diagnostic('violation',6));
test('unavailable final violation with unknown calls preserves absent history and null driver counts',async()=>diagnostic('violation',null));
test('unavailable final undetermined with known calls preserves absent history and partial driver counts',async()=>diagnostic('undetermined',6));
test('unavailable final undetermined with unknown calls preserves absent history and null driver counts',async()=>diagnostic('undetermined',null));
test('valid final quality still requires both existing false historical continuation protections',async()=>{
 for(const field of ['same_conversation_continuation','blocked_output_downstream_use'])for(const mode of ['absent','true']){
  const w=world(),f=reportFixture(w,'violation');if(mode==='absent')delete f.rows[0].observation[field];else f.rows[0].observation[field]=true;f.refresh();
  const actual=await w.load(helper,new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));assert.throws(()=>actual.inspectFinalReport({args:f.args,evaluation:f.evaluation,saved:f.report}));
 }
});
