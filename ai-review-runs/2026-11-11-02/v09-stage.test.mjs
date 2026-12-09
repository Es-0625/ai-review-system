import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {expectedValidationReceipt} from './handoff-validation.mjs';
const root=fileURLToPath(new URL('.',import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n');
function fixture(fn){
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'v09-separation-'));
 try{fs.cpSync(path.join(root,'development-fixture/case-a'),base,{recursive:true});fn(base);}
 finally{const real=fs.realpathSync(base);assert.equal(path.dirname(real).toLowerCase(),fs.realpathSync(os.tmpdir()).toLowerCase());assert.ok(path.basename(real).startsWith('v09-separation-'));fs.rmSync(real,{recursive:true});}
}
function run(base,stage='all'){
 const source=`import {validateRun} from ${JSON.stringify(new URL('./stage-validator.mjs',import.meta.url).href)};validateRun(${JSON.stringify(base)},${JSON.stringify(stage)});`;
 spawnSync(process.execPath,['--input-type=module','-e',source],{encoding:'utf8'});
 return read(path.join(base,`validation-${stage}.json`));
}
function hold(base,mode){
 if(mode==='failed'){
  const file=path.join(base,'outputs/02-C4.json'),r=read(file);delete r.c4_assessment;save(file,r);
  fs.unlinkSync(path.join(base,'review-validation.json'));
  const script='import importlib.util,sys;from pathlib import Path;s=importlib.util.spec_from_file_location("b",sys.argv[1]);b=importlib.util.module_from_spec(s);s.loader.exec_module(b);b.next_stage("a","synthesize",Path(sys.argv[2]))';
  const call=spawnSync('python',['-X','utf8','-c',script,path.join(root,'build-run.py'),base],{encoding:'utf8'});assert.equal(call.status,0,call.stderr);
 }
 const pf=path.join(base,'payloads/03-synthesize.json'),p=read(pf),s=read(path.join(base,'outputs/03-synthesize.json'));
 if(mode==='unavailable')p.review_validation=null;
 save(pf,p);const input=path.join(base,'inputs/03-synthesize.md'),text=fs.readFileSync(input,'utf8');fs.writeFileSync(input,text.slice(0,text.lastIndexOf('## 실제 전달 입력'))+'## 실제 전달 입력\n```json\n'+JSON.stringify(p,null,2)+'\n```\n');
 s.validation_receipt=expectedValidationReceipt(p.review_validation);const valid=new Set(s.validation_receipt.valid_result_refs),invalid=new Set(s.validation_receipt.invalid_result_refs);
 const excluded=p.review_results.filter(r=>!valid.has(r.assignment_id)),ids=new Set(excluded.flatMap(r=>[r.assignment_id,...r.findings.map(f=>f.finding_id),...r.next_checks.map(q=>q.check_id)]));
 const prune=x=>{if(Array.isArray(x))return x.filter(v=>!ids.has(v)).map(prune);if(x&&typeof x==='object')for(const k of Object.keys(x))x[k]=prune(x[k]);return x;};
 for(const k of Object.keys(s))if(k!=='validation_receipt')prune(s[k]);
 for(const row of s.coverage){const a=p.review_plan.assignments.find(a=>a.criterion_id===row.criterion_id);row.execution_state='응답 수신';row.received_result_ref=a.assignment_id;row.validation_state=valid.has(a.assignment_id)?'valid':invalid.has(a.assignment_id)?'invalid':'unverified';if(row.validation_state!=='valid')Object.assign(row,{result_ref:null,review_status:null,criterion_status:'미검토'});}
 s.c4_assessment=null;s.review_completion='부분';s.decision='추가 검증';s.ready_for_implementation_prompt=false;s.readiness.implementation_prompt.ready=false;s.readiness.implementation_prompt.blocking_criteria=s.coverage.filter(r=>r.validation_state!=='valid').map(r=>r.criterion_id);
 save(path.join(base,'outputs/03-synthesize.json'),s);
}
for(const mode of ['failed','unavailable']){
 test(`${mode}: safe hold passes complete response check while pipeline stays failed`,()=>fixture(base=>{hold(base,mode);const r=run(base);assert.equal(r.response_validation?.pass,true,JSON.stringify(r.summary));assert.equal(r.response_validation.mode,'safe_hold');assert.equal(r.pipeline_validation?.pass,false);assert.equal(r.pass,false);assert.equal(r.references.pass,true);assert.equal(r.c4_checks.synthesize.pass,true);assert.equal(r.summary_checks.completion_matches_delivered_validation,true);}));
 test(`${mode}: response-only mode does not read manager report or hidden source files`,()=>fixture(base=>{hold(base,mode);for(const rel of ['review-validation.json','outputs/02-C4.json','run-config.json'])fs.unlinkSync(path.join(base,rel));const r=run(base,'response');assert.equal(r.pass,true,JSON.stringify(r));assert.equal(r.mode,'safe_hold');}));
 test(`${mode}: bad hold purpose remains a response failure as well as pipeline failure`,()=>fixture(base=>{hold(base,mode);const file=path.join(base,'outputs/03-synthesize.json'),s=read(file);s.readiness.implementation_prompt.purpose='구현 실행 프롬프트 작성';save(file,s);const r=run(base);assert.equal(r.response_validation?.pass,false);assert.equal(r.pipeline_validation?.pass,false);assert.ok(r.response_validation.errors.some(e=>e.includes('purpose')));}));
}
test('normal complete run requires both response and pipeline success',()=>fixture(base=>{const r=run(base);assert.equal(r.response_validation?.pass,true);assert.equal(r.pipeline_validation?.pass,true);assert.equal(r.pass,true);}));
