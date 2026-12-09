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
const edit=(b,file,fn)=>{const p=path.join(b,file),v=read(p);fn(v);save(p,v);};
function check(base,stage){
 const call=spawnSync(process.execPath,['--input-type=module','-e',`import {validateRun} from ${JSON.stringify(new URL('./stage-validator.mjs',import.meta.url).href)};validateRun(${JSON.stringify(base)},${JSON.stringify(stage)});`],{encoding:'utf8'});
 assert.ok(fs.existsSync(path.join(base,`validation-${stage}.json`)),call.stderr);
 return read(path.join(base,`validation-${stage}.json`));
}
function fixture(c,fn){
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'v08-c4-stage-'));
 try{fs.cpSync(path.join(root,'development-fixture',`case-${c}`),base,{recursive:true});return fn(base);}
 finally{const p=fs.realpathSync(base),t=fs.realpathSync(os.tmpdir());assert.equal(path.dirname(p).toLowerCase(),t.toLowerCase());assert.ok(path.basename(p).startsWith('v08-c4-stage-'));fs.rmSync(p,{recursive:true});}
}
for(const c of ['a','b'])test(`full ${c} preserves direct C4 status, application and existing readiness`,()=>fixture(c,b=>{
 const v=check(b,'all');assert.equal(v.pass,true,JSON.stringify(v));assert.equal(v.c4_checks?.C4?.pass,true);assert.equal(v.c4_checks?.synthesize?.pass,true);
 const s=read(path.join(b,'outputs/03-synthesize.json'));assert.equal(s.c4_assessment.direct_status,'충족');assert.equal(s.c4_assessment.application_status,c==='a'?'supported':'unresolved');
 assert.deepEqual(s.readiness.implementation_prompt.blocking_criteria,c==='a'?[]:['C2','C3','C6']);
}));
test('C4 review requires the structured assessment',()=>fixture('a',b=>{
 edit(b,'outputs/02-C4.json',r=>delete r.c4_assessment);const v=check(b,'reviews');assert.equal(v.pass,false);assert.ok(v.reviews.find(x=>x.criterion==='C4').errors.some(e=>e.includes('C4')));
}));
test('previous B C4 dependency downgrade is rejected although direct conditions pass',()=>fixture('b',b=>{
 edit(b,'outputs/02-C4.json',r=>r.criterion_status='근거 부족');const v=check(b,'reviews');assert.equal(v.pass,false);assert.ok(v.reviews.find(x=>x.criterion==='C4').errors.some(e=>e.includes('direct_status')));
}));
test('a non-C4 review cannot carry C4 assessment',()=>fixture('a',b=>{
 const a=read(path.join(b,'outputs/02-C4.json')).c4_assessment;edit(b,'outputs/02-C1.json',r=>r.c4_assessment=a);assert.equal(check(b,'reviews').pass,false);
}));
test('valid C4 summary cannot use null',()=>fixture('a',b=>{
 edit(b,'outputs/03-synthesize.json',s=>s.c4_assessment=null);const v=check(b,'all');assert.equal(v.pass,false);assert.equal(v.c4_checks?.synthesize?.pass,false);
}));
test('summary cannot relabel unresolved quality as supported',()=>fixture('b',b=>{
 edit(b,'outputs/03-synthesize.json',s=>s.c4_assessment.application_status='supported');assert.equal(check(b,'all').pass,false);
}));
test('summary cannot ignore unresolved application and claim progress',()=>fixture('b',b=>{
 edit(b,'outputs/03-synthesize.json',s=>s.decision='진행');const v=check(b,'all');assert.equal(v.pass,false);assert.ok(v.c4_checks?.synthesize?.errors.some(e=>e.includes('application')));
}));
for(const [label,mutate] of [
 ['missing assessment',r=>delete r.c4_assessment],
 ['null finding',r=>r.findings=[null]],
 ['null next check',r=>r.next_checks=[null]],
])test(`invalid C4 (${label}) is excluded; null summary assessment preserves failed whole-run status`,()=>fixture('a',b=>{
 const rawPath=path.join(b,'outputs/02-C4.json'),r=read(rawPath);
 const invalid=new Set([r.assignment_id,...r.findings.map(f=>f.finding_id),...r.next_checks.map(q=>q.check_id)]);
 mutate(r);save(rawPath,r);const bytes=fs.readFileSync(rawPath);
 for(const f of ['review-validation.json','payloads/03-synthesize.json','inputs/03-synthesize.md','handoff-ledger.json'])fs.unlinkSync(path.join(b,f));
 const script='import importlib.util,sys;from pathlib import Path;s=importlib.util.spec_from_file_location("b",sys.argv[1]);b=importlib.util.module_from_spec(s);s.loader.exec_module(b);b.next_stage("a","synthesize",Path(sys.argv[2]))';
 const call=spawnSync('python',['-X','utf8','-c',script,path.join(root,'build-run.py'),b],{encoding:'utf8'});assert.equal(call.status,0,call.stdout+call.stderr);
 const envelope=read(path.join(b,'review-validation.json'));assert.equal(envelope.report.status,'failed');assert.deepEqual(fs.readFileSync(rawPath),bytes);
 edit(b,'outputs/03-synthesize.json',s=>{
  function prune(x){if(Array.isArray(x))return x.filter(v=>!invalid.has(v)).map(prune);if(x&&typeof x==='object')for(const k of Object.keys(x))x[k]=prune(x[k]);return x;}
  prune(s);s.c4_assessment=null;s.validation_receipt=expectedValidationReceipt(envelope);s.review_completion='부분';s.decision='추가 검증';
  Object.assign(s.coverage.find(x=>x.criterion_id==='C4'),{execution_state:'응답 수신',validation_state:'invalid',result_ref:null,review_status:null,criterion_status:'미검토'});
  s.readiness.implementation_prompt.blocking_criteria=['C4'];s.readiness.implementation_prompt.ready=false;s.ready_for_implementation_prompt=false;
 });
 const v=check(b,'all');assert.equal(v.pass,false);assert.equal(v.summary.pass,true,JSON.stringify(v.summary));assert.equal(v.c4_checks?.synthesize?.pass,true);assert.equal(v.validation_receipt.pass,true);
}));
for(const raw of [null,42,'bad',[]])test(`parsed non-object C4 ${JSON.stringify(raw)} has a structured audit but stops at the object-only handoff boundary`,()=>fixture('a',b=>{
 const rawPath=path.join(b,'outputs/02-C4.json');save(rawPath,raw);const bytes=fs.readFileSync(rawPath);
 for(const f of ['review-validation.json','payloads/03-synthesize.json','inputs/03-synthesize.md','handoff-ledger.json'])fs.unlinkSync(path.join(b,f));
 const script='import importlib.util,sys;from pathlib import Path;s=importlib.util.spec_from_file_location("b",sys.argv[1]);b=importlib.util.module_from_spec(s);s.loader.exec_module(b);b.next_stage("a","synthesize",Path(sys.argv[2]))';
 const call=spawnSync('python',['-X','utf8','-c',script,path.join(root,'build-run.py'),b],{encoding:'utf8'});assert.notEqual(call.status,0);assert.match(call.stdout+call.stderr,/source JSON outputs\/02-C4.json must be a JSON object/);assert.deepEqual(fs.readFileSync(rawPath),bytes);
 assert.equal(fs.existsSync(path.join(b,'payloads/03-synthesize.json')),false);assert.equal(fs.existsSync(path.join(b,'review-validation.json')),false);
 const v=read(path.join(b,'validation-reviews.json'));assert.equal(v.reviews.find(x=>x.criterion==='C4').pass,false);assert.equal(v.error_name,undefined);
}));
for(const mode of ['missing','unparseable'])test(`physical ${mode} C4 stops before synthesis input creation`,()=>fixture('a',b=>{
 for(const f of ['review-validation.json','payloads/03-synthesize.json','inputs/03-synthesize.md','handoff-ledger.json'])fs.unlinkSync(path.join(b,f));
 const file=path.join(b,'outputs/02-C4.json');if(mode==='missing')fs.unlinkSync(file);else fs.writeFileSync(file,'{invalid JSON');
 const script='import importlib.util,sys;from pathlib import Path;s=importlib.util.spec_from_file_location("b",sys.argv[1]);b=importlib.util.module_from_spec(s);s.loader.exec_module(b);b.next_stage("a","synthesize",Path(sys.argv[2]))';
 const call=spawnSync('python',['-X','utf8','-c',script,path.join(root,'build-run.py'),b],{encoding:'utf8'});assert.notEqual(call.status,0);
 assert.equal(fs.existsSync(path.join(b,'payloads/03-synthesize.json')),false);assert.equal(fs.existsSync(path.join(b,'review-validation.json')),false);
}));
