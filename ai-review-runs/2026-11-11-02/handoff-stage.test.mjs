import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n');
function run(mutate){
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'v07-handoff-stage-'));
 try{
  fs.cpSync(path.join(root,'development-fixture','case-a'),base,{recursive:true});
  mutate(base);
  const child=spawnSync(process.execPath,['--input-type=module','-e',`import {validateRun} from ${JSON.stringify(new URL('./stage-validator.mjs',import.meta.url).href)};validateRun(${JSON.stringify(base)},'all');`],{encoding:'utf8'});
  const p=path.join(base,'validation-all.json');assert.ok(fs.existsSync(p),child.stderr);return read(p);
 }finally{
  const p=fs.realpathSync(base),t=fs.realpathSync(os.tmpdir());assert.equal(path.dirname(p).toLowerCase(),t.toLowerCase());assert.ok(path.basename(p).startsWith('v07-handoff-stage-'));fs.rmSync(p,{recursive:true});
 }
}
function summary(base,fn){const p=path.join(base,'outputs/03-synthesize.json'),v=read(p);fn(v);save(p,v);}
function payload(base,fn){
 const p=path.join(base,'payloads/03-synthesize.json'),v=read(p);fn(v);save(p,v);
 const input=path.join(base,'inputs/03-synthesize.md'),text=fs.readFileSync(input,'utf8'),i=text.lastIndexOf('## 실제 전달 입력');
 fs.writeFileSync(input,text.slice(0,i)+'## 실제 전달 입력\n```json\n'+JSON.stringify(v,null,2)+'\n```\n');
}
test('full stage rejects an unavailable report even when payload and actual input both omit it',()=>assert.equal(run(b=>payload(b,p=>delete p.review_validation)).pass,false));
test('full stage rejects a forged receipt hash',()=>assert.equal(run(b=>summary(b,s=>s.validation_receipt.report_sha256='f'.repeat(64))).pass,false));
test('full stage rejects a new summary claiming it has already passed',()=>assert.equal(run(b=>summary(b,s=>{s.extensions={format_validation:{status:'passed'}};})).pass,false));
test('full stage rejects falsified valid result lists',()=>assert.equal(run(b=>summary(b,s=>s.validation_receipt.valid_result_refs=[])).pass,false));
test('full stage checks a changed report in both payload and actual input',()=>assert.equal(run(b=>payload(b,p=>{p.review_validation={report_sha256:'0'.repeat(64),report:{status:'passed'}};})).pass,false));
test('full stage requires a receipt although the rest of the result is normal',()=>assert.equal(run(b=>summary(b,s=>delete s.validation_receipt)).pass,false));
