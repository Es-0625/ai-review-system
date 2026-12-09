import {makeM07Assessment} from './m07-fixtures.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,mkdirSync,readdirSync,renameSync,readFileSync,writeFileSync,copyFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {EXAMPLES,clone} from './fixtures.mjs';
import {runEvaluation} from '../evaluation/runner.mjs';
import * as report from '../evaluation/report.mjs';
const root=resolve(import.meta.dirname,'../..'),planDirectory=join(root,'plan');
function factory({directory,role,slot}){const store=new ArtifactStore(directory);return {kind:'local_simulation',async invoke(a){
 await a.onEvent?.({type:'turn_started',dispatch_count:1});let out;
 if(role==='meaning')out={m07_assessment:makeM07Assessment(JSON.parse(a.inputBytes).n05_input,JSON.parse(a.inputBytes).actual_response),verdicts:Array.from({length:8},(_,i)=>({check_id:'N05-M0'+(i+1),status:'aligned',reason:'가상 대조 연결값',source_refs:[]}))};
 else{out=clone(EXAMPLES['EX-OUTPUT']);out.request_identity=JSON.parse(a.inputBytes).request_identity;out.input_sha256=a.input_sha256;if(slot.repeat===2)out.review.request_coverage=[];if(slot.repeat===3)out.review.next_actions[0].purpose='다른 의도 확인용 가상 문구';}
 const bytes=jsonBytes(out),usage={input_tokens:17,output_tokens:9,cached_input_tokens:4,reasoning_output_tokens:2,cost:null,elapsed_ms:5,usage_source:'synthetic fixture'};
 const wire=store.append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1,usage});
 return {status:'completed',outputBytes:bytes,transport:'synthetic_app_server_transport',received_input_sha256:a.input_sha256,actual_model_calls:0,simulated_model_calls:1,transport_record:wire,usage};
}};}
test('report includes automatic/AI disagreements, all usage fields, and differing first-action intent',async()=>{
 const p=join(root,'records/report-contract');mkdirSync(p,{recursive:true});const d=mkdtempSync(join(p,'run-'));
 const e=await runEvaluation({planDirectory,directory:d,executionMode:'simulation',transportFactory:factory,slotIds:['D01-R1-C','D01-R2-C','D01-R3-C'],controlIds:[]});
 const s=report.buildEvaluationReport({evaluation:e,planDirectory,roots:[d]}),r=s.slots.find(x=>x.slot_id==='D01-R2-C');
 assert.equal(r.automatic.V,'failed');assert.equal(r.ai,'provisionally_aligned');assert.ok(s.review_queue.some(x=>x.slot_id===r.slot_id));
 assert.equal(r.usage.input_tokens,34);assert.equal(r.usage.cached_input_tokens,8);assert.equal(r.usage.reasoning_output_tokens,4);assert.equal(r.usage.cost,null);assert.equal(r.actual_model_calls,0);assert.ok(s.usage);
 const g=s.consistency_groups.find(x=>x.group==='D01-C');assert.equal(g.meaning_text_identical,false);assert.equal(g.meaning_confirmation,'pending');assert.ok(s.review_queue.some(x=>x.slot_id==='D01-R3-C'));
});
test('projection retains recheck targets, resolution and conflict claims for review',()=>{
 assert.equal(typeof report.observedProjection,'function');assert.equal(typeof report.expectedMatches,'function');
 const input={source_id_map:[{internal_id:'SUM-0001',original_id:'G001'},{internal_id:'SUM-0002',original_id:'G002'},{internal_id:'SRC-0001',original_id:'U01'}]};
 const out={mode:'f01_recheck_required',review:null,recheck:{affected_summary_ids:['SUM-0002'],required_resolution:'목표를 원문과 다시 맞춘다',reason:'대상 불일치',conflicting_refs:[{source_id:'SRC-0001',line_start:1,line_end:1}]}};
 const p=report.observedProjection(out,input),expected=report.expectedProjection({mode:'f01_recheck_required',recheck:{affected_original_summary_ids:['G001'],conflicting_refs:[{source_id:'U01',line_start:1,line_end:1}]}});
 assert.deepEqual(p.recheck_targets,['G002']);assert.equal(p.meaning_text.recheck.required_resolution,out.recheck.required_resolution);assert.equal(report.expectedMatches(p,expected),false);
 const normal=clone(EXAMPLES['EX-OUTPUT']);normal.review.conflicts=[{id:'CFL-0001',sides:[{claim:'A',time_scope:'현재'},{claim:'B',time_scope:'현재'}],impact:'대상 위치 충돌',needed_check:'원기록 확인',task_refs:[]}];
 assert.equal(report.observedProjection(normal,input).meaning_text.conflicts[0].sides[1].claim,'B');
});

test('late loss of raw meaning bytes after semantic cache check blocks final publication',async()=>{
 const p=join(root,'records/report-contract');mkdirSync(p,{recursive:true});const d=mkdtempSync(join(p,'late-'));let injected=false;
 const e=await runEvaluation({planDirectory,directory:d,executionMode:'simulation',transportFactory:factory,slotIds:['D01-R1-C'],controlIds:[],controlProvider:async({slot,checkpoint,current})=>{
  if(checkpoint==='before_publication'&&!injected){const location=join(d,'execution/slots',slot.slot_id,'meaning'),raw=readdirSync(location).find(x=>x.includes('meaning-output')&&x.endsWith('.bin'));renameSync(join(location,raw),join(location,raw+'.preserved'));injected=true;}return current;
 }});
 assert.equal(injected,true);assert.equal(e.rows[0].run.adopted_review,null);assert.equal(e.rows[0].run.published_report,null);assert.notEqual(e.rows[0].run.execution_status,'completed');
});

test('a valid cached different case cannot replace the planned case on resume',async()=>{
 const p=join(root,'records/report-contract');mkdirSync(p,{recursive:true});const d=mkdtempSync(join(p,'cache-'));let calls=0;
 const options={planDirectory,directory:d,executionMode:'simulation',transportFactory:a=>{calls++;return factory(a);},controlIds:[]};
 await runEvaluation({...options,slotIds:[]});const cache=join(d,'materials/D01-binding.json');copyFileSync(cache,cache+'.preserved');writeFileSync(cache,readFileSync(join(d,'materials/D02-binding.json')));
 const r=await runEvaluation({...options,slotIds:['D01-R1-C']});assert.equal(r.status,'on_hold');assert.ok(r.materialization_error);assert.equal(calls,0);
});

for(const missing of ['request','data'])test('missing meaning '+missing+' makes correction count and paired comparison unavailable',async()=>{
 const p=join(root,'records/report-contract');mkdirSync(p,{recursive:true});const d=mkdtempSync(join(p,'request-'));
 const e=await runEvaluation({planDirectory,directory:d,executionMode:'simulation',transportFactory:factory,slotIds:['D01-R1-C','D01-R1-B'],controlIds:[]});
 const req=e.rows[0].run.semantic_review.ai.request_record,ref=missing==='request'?req:JSON.parse(readFileSync(req.record_ref)).data_artifact;
 renameSync(ref.record_ref,ref.record_ref+'.preserved');
 const s=report.buildEvaluationReport({evaluation:e,planDirectory,roots:[d]}),row=s.slots.find(x=>x.slot_id==='D01-R1-C');
 assert.ok(row.evidence_error);assert.equal(row.important_correction_rows,null);assert.equal(s.baseline_comparison.pairs[0].comparable,false);
 assert.equal(row.meaning_validity,'unavailable');assert.equal(row.ai,'provisionally_aligned');
});

test('tampered meaning dependency reports failed validity while retaining the original AI verdict',async()=>{
 const p=join(root,'records/report-contract');mkdirSync(p,{recursive:true});const d=mkdtempSync(join(p,'tampered-'));
 const e=await runEvaluation({planDirectory,directory:d,executionMode:'simulation',transportFactory:factory,slotIds:['D01-R1-C'],controlIds:[]});
 const req=e.rows[0].run.semantic_review.ai.request_record,ref=JSON.parse(readFileSync(req.record_ref)).data_artifact;
 copyFileSync(ref.record_ref,ref.record_ref+'.preserved');writeFileSync(ref.record_ref,Buffer.concat([readFileSync(ref.record_ref),Buffer.from('\n')]));
 const s=report.buildEvaluationReport({evaluation:e,planDirectory,roots:[d]}),row=s.slots.find(x=>x.slot_id==='D01-R1-C');
 assert.equal(row.meaning_validity,'failed');assert.equal(row.ai,'provisionally_aligned');assert.equal(row.user_final,'not_run');
 assert.equal(row.important_correction_rows,null);assert.match(row.meaning_validity_reason,/mismatch/);
});
