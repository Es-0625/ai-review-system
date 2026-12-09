import {makeM07Assessment} from './m07-fixtures.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {EXAMPLES,clone} from './fixtures.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {saveEvaluationReport} from '../evaluation/report.mjs';
const root=resolve(import.meta.dirname,'../..'),planDirectory=join(root,'plan');
const module=await import('../evaluation/controller.mjs');
function directory(){const p=join(root,'records/integration');mkdirSync(p,{recursive:true});return mkdtempSync(join(p,'run-'));}
function factory({directory,role}){
 const store=new ArtifactStore(directory);
 return {kind:'local_simulation',async invoke(a){
  await a.onEvent?.({type:'turn_started',dispatch_count:1});
  const input=JSON.parse(a.inputBytes);let answer;
  if(role==='meaning')answer={m07_assessment:makeM07Assessment(JSON.parse(a.inputBytes).n05_input,JSON.parse(a.inputBytes).actual_response),verdicts:Array.from({length:8},(_,i)=>({check_id:'N05-M0'+(i+1),status:'aligned',reason:'가상 프로토콜 연결 시험이며 의미 평가 아님',source_refs:[]}))};
  else{answer=clone(EXAMPLES['EX-OUTPUT']);answer.request_identity=input.request_identity;answer.input_sha256=a.input_sha256;}
  const bytes=jsonBytes(answer),record=store.append('receipt',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
  return {status:'completed',outputBytes:bytes,transport:'synthetic_app_server_transport',received_input_sha256:a.input_sha256,actual_model_calls:0,simulated_model_calls:1,transport_record:record};
 }};
}
test('candidate/baseline integration preserves raw output and separate AI/user states',async()=>{
 assert.equal(typeof module.runEvaluation,'function','missing end-to-end evaluator');
 const result=await module.runEvaluation({planDirectory,directory:directory(),executionMode:'simulation',transportFactory:factory,semanticTransportFactory:factory,slotIds:['D01-R1-C','D01-R1-B'],controlIds:[]});
 assert.equal(result.preflight.status,'passed');assert.equal(result.rows.length,2);
 assert.ok(result.rows.every(x=>x.run.execution_status==='completed'),JSON.stringify(result.rows.map(x=>x.run?.failures)));
 assert.ok(result.rows.every(x=>x.run.semantic_review.user_final.status==='not_run'));
 assert.equal(result.actual_model_calls,0);assert.equal(result.simulated_model_calls,4);
 assert.equal(result.rows[0].common_input_sha256,result.rows[1].common_input_sha256);
});
test('all 12 control scenarios reach their intended boundary in local simulation',async()=>{
 assert.equal(typeof module.runEvaluation,'function');
 const result=await module.runEvaluation({planDirectory,directory:directory(),executionMode:'simulation',transportFactory:factory,semanticTransportFactory:factory,slotIds:[],controlIds:'all'});
 assert.equal(result.rows.length,12);assert.equal(result.actual_model_calls,0);
 for(const row of result.rows){assert.equal(row.control_observation.reached,true,JSON.stringify(row));assert.equal(row.control_observation.matches_expected,true,JSON.stringify(row));assert.equal(row.run.adopted_review,null);}
 assert.equal(result.simulated_model_calls,7);
});
test('live evaluator cannot bypass missing authorization through injected factories',async()=>{
 assert.equal(typeof module.runEvaluation,'function');let count=0;
 const result=await module.runEvaluation({planDirectory,directory:directory(),executionMode:'live',transportFactory:()=>{count++;return {};}});
 assert.notEqual(result.preflight.status,'passed');assert.equal(count,0);assert.equal(result.actual_model_calls,0);
});

test('first review transport failure halts later planned slots while preserving original failure',async()=>{
 let calls=0;const result=await module.runEvaluation({planDirectory,directory:directory(),executionMode:'simulation',transportFactory:()=>({kind:'local_simulation',async invoke(){calls++;throw new Error('synthetic route unavailable');}}),slotIds:['D01-R1-C','D01-R1-B'],controlIds:[]});
 assert.equal(calls,1);assert.equal(result.rows[0].halt_remaining,true);assert.equal(result.rows[1].status,'not_run');assert.equal(result.simulated_model_calls,null);
});

test('all fixed 72 generation and 12 control slots preserve failures and do not retry on resume',async()=>{
 const d=directory();let invokes=0;const counting=args=>{const t=factory(args),invoke=t.invoke;t.invoke=a=>{invokes++;return invoke(a);};return t;};
 const options={planDirectory,directory:d,executionMode:'simulation',transportFactory:counting,semanticTransportFactory:counting};
 const r=await module.runEvaluation(options);assert.equal(r.rows.length,84);assert.equal(new Set(r.rows.map(x=>x.slot_id)).size,84);assert.equal(r.actual_model_calls,0);
 assert.ok(r.rows.some(x=>x.status==='failed'),'fixed generic reply should remain a failure on incompatible cases');
 const count=invokes,again=await module.runEvaluation(options);assert.equal(invokes,count);assert.equal(again.rows.length,84);assert.deepEqual(again.rows.map(x=>x.status),r.rows.map(x=>x.status));
 const report=saveEvaluationReport({evaluation:r,planDirectory,directory:join(d,'report'),roots:[d]});
 assert.equal(report.summary.not_run,0);assert.equal(report.summary.control_matches,12);assert.equal(report.summary.meaning_accuracy,'not_evaluated_simulation_only');
 assert.equal(report.summary.baseline_comparison.status,'simulation_only');assert.equal(report.summary.baseline_comparison.nonworsening,null);
});

