import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {expectedValidationReceipt} from './handoff-validation.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n');
test('builder delivers an actual failed review; proper failure receipt passes while whole run stays failed',()=>{
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'v07-builder-'));
 try{
  fs.cpSync(path.join(root,'development-fixture/case-a'),base,{recursive:true});
  for(const relative of ['review-validation.json','payloads/03-synthesize.json','inputs/03-synthesize.md','handoff-ledger.json'])fs.unlinkSync(path.join(base,relative));
  const reviewPath=path.join(base,'outputs/02-C1.json'),review=read(reviewPath);
  review.quality_calculations[0].display+='.';save(reviewPath,review);
  const raw=fs.readFileSync(reviewPath);
  const script='import importlib.util,sys; from pathlib import Path; spec=importlib.util.spec_from_file_location("builder",sys.argv[1]); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b); b.next_stage("a","synthesize",Path(sys.argv[2]))';
  const call=spawnSync('python',['-X','utf8','-c',script,path.join(root,'build-run.py'),base],{encoding:'utf8'});
  assert.equal(call.status,0,call.stdout+call.stderr);
  assert.deepEqual(fs.readFileSync(reviewPath),raw,'builder must not correct model input bytes');
  const envelope=read(path.join(base,'review-validation.json')),payload=read(path.join(base,'payloads/03-synthesize.json'));
  assert.equal(envelope.report.status,'failed');assert.deepEqual(payload.review_validation,envelope);
  assert.ok(envelope.report.reviews[0].errors.some(e=>e.includes('.display:')));
  const s=read(path.join(base,'outputs/03-synthesize.json')),id=review.assignment_id;
  const prune=node=>{
   if(Array.isArray(node))return node.filter(v=>typeof v!=='string'||!v.startsWith(id)).map(prune);
   if(node&&typeof node==='object')for(const k of Object.keys(node))node[k]=prune(node[k]);
   return node;
  };
  // A structural development projection, not a model response or semantic assessment.
  prune(s);s.validation_receipt=expectedValidationReceipt(envelope);s.review_completion='부분';s.decision='추가 검증';
  const row=s.coverage.find(x=>x.criterion_id==='C1');Object.assign(row,{execution_state:'응답 수신',validation_state:'invalid',result_ref:null,review_status:null,criterion_status:'미검토'});
  s.ready_for_implementation_prompt=false;s.readiness.implementation_prompt.ready=false;s.readiness.implementation_prompt.blocking_criteria=['C1'];
  save(path.join(base,'outputs/03-synthesize.json'),s);
  const cmd=`import {validateRun} from ${JSON.stringify(new URL('./stage-validator.mjs',import.meta.url).href)};validateRun(${JSON.stringify(base)},'all');`;
  spawnSync(process.execPath,['--input-type=module','-e',cmd],{encoding:'utf8'});
  const v=read(path.join(base,'validation-all.json'));
  assert.equal(v.pass,false);assert.equal(v.validation_handoff.pass,true,JSON.stringify(v));assert.equal(v.validation_receipt.pass,true,JSON.stringify(v));assert.equal(v.summary.pass,true,JSON.stringify(v));
  s.validation_receipt.status='passed';save(path.join(base,'outputs/03-synthesize.json'),s);
  spawnSync(process.execPath,['--input-type=module','-e',cmd],{encoding:'utf8'});
  assert.equal(read(path.join(base,'validation-all.json')).validation_receipt.pass,false);
 }finally{
  const p=fs.realpathSync(base),t=fs.realpathSync(os.tmpdir());assert.equal(path.dirname(p).toLowerCase(),t.toLowerCase());assert.ok(path.basename(p).startsWith('v07-builder-'));fs.rmSync(p,{recursive:true});
 }
});
for (const badCriterion of ['C2','C1']) test(`invalid ${badCriterion} claiming another assignment cannot contaminate valid references or coverage`,()=>{
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'v07-slot-'));
 try{
  fs.cpSync(path.join(root,'development-fixture/case-a'),base,{recursive:true});
  for(const relative of ['review-validation.json','payloads/03-synthesize.json','inputs/03-synthesize.md','handoff-ledger.json'])fs.unlinkSync(path.join(base,relative));
  const plan=read(path.join(base,'outputs/01-plan.json'));
  const goodCriterion=badCriterion==='C1'?'C2':'C1';
  const good=plan.assignments.find(a=>a.criterion_id===goodCriterion).assignment_id,bad=plan.assignments.find(a=>a.criterion_id===badCriterion).assignment_id;
  const file=path.join(base,`outputs/02-${badCriterion}.json`),raw=read(file);raw.assignment_id=good;raw.criterion_status='문제 확인';save(file,raw);
  const bytes=fs.readFileSync(file);
  const script='import importlib.util,sys; from pathlib import Path; spec=importlib.util.spec_from_file_location("builder",sys.argv[1]); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b); b.next_stage("a","synthesize",Path(sys.argv[2]))';
  const call=spawnSync('python',['-X','utf8','-c',script,path.join(root,'build-run.py'),base],{encoding:'utf8'});
  assert.equal(call.status,0,call.stdout+call.stderr);assert.deepEqual(fs.readFileSync(file),bytes);
  const envelope=read(path.join(base,'review-validation.json')),s=read(path.join(base,'outputs/03-synthesize.json'));
  const prune=node=>{
   if(Array.isArray(node))return node.filter(v=>typeof v!=='string'||!v.startsWith(bad)).map(prune);
   if(node&&typeof node==='object')for(const k of Object.keys(node))node[k]=prune(node[k]);
   return node;
  };
  prune(s);s.validation_receipt=expectedValidationReceipt(envelope);
  assert.deepEqual(s.validation_receipt.invalid_result_refs,[bad]);assert.ok(s.validation_receipt.valid_result_refs.includes(good));
  s.review_completion='부분';s.decision='추가 검증';s.ready_for_implementation_prompt=false;s.readiness.implementation_prompt.ready=false;s.readiness.implementation_prompt.blocking_criteria=[badCriterion];
  Object.assign(s.coverage.find(r=>r.criterion_id===badCriterion),{execution_state:'응답 수신',validation_state:'invalid',result_ref:null,review_status:null,criterion_status:'미검토'});
  save(path.join(base,'outputs/03-synthesize.json'),s);
  const cmd=`import {validateRun} from ${JSON.stringify(new URL('./stage-validator.mjs',import.meta.url).href)};validateRun(${JSON.stringify(base)},'all');`;
  spawnSync(process.execPath,['--input-type=module','-e',cmd],{encoding:'utf8'});
  const v=read(path.join(base,'validation-all.json'));
  assert.equal(v.pass,false);assert.equal(v.validation_receipt.pass,true,JSON.stringify(v));
  assert.equal(v.references.pass,true,JSON.stringify(v.references));assert.equal(v.summary.pass,true,JSON.stringify(v.summary));
 }finally{
  const p=fs.realpathSync(base),t=fs.realpathSync(os.tmpdir());assert.equal(path.dirname(p).toLowerCase(),t.toLowerCase());assert.ok(path.basename(p).startsWith('v07-slot-'));fs.rmSync(p,{recursive:true});
 }
});
