import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const root=fileURLToPath(new URL('.',import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
function run(caseId,mutate,stage='reviews',stem='02-C1'){
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'v06-quality-test-'));
 try{
  fs.cpSync(path.join(root,'development-fixture','case-'+caseId),base,{recursive:true});
  if(mutate){const p=path.join(base,'outputs',stem+'.json'),r=read(p);mutate(r,base);fs.writeFileSync(p,JSON.stringify(r));}
  const moduleURL=new URL('./stage-validator.mjs',import.meta.url).href;
  const child=spawnSync(process.execPath,['--input-type=module','-e',`import {validateRun} from ${JSON.stringify(moduleURL)}; validateRun(${JSON.stringify(base)},${JSON.stringify(stage)});`],{encoding:'utf8'});
  assert.ok(fs.existsSync(path.join(base,'validation-'+stage+'.json')),child.stderr);
  return read(path.join(base,'validation-'+stage+'.json'));
 }finally{
  const resolved=fs.realpathSync(base),tempRoot=fs.realpathSync(os.tmpdir());
  assert.equal(path.dirname(resolved).toLowerCase(),tempRoot.toLowerCase());
  assert.ok(path.basename(resolved).startsWith('v06-quality-test-'));
  fs.rmSync(resolved,{recursive:true,force:true});
 }
}
for(const c of ['a','b'])test('stage accepts migrated normal development case '+c,()=>assert.equal(run(c).pass,true));
for(const [name,mutate] of [
 ['internally consistent 56/72 error',r=>{const q=r.quality_calculations[0];q.numerator=56;q.rate=56/72;q.display='E2-A/current: 56/72 tasks; rate=0.777778 ratio';}],
 ['correct fields with wrong display',r=>{r.quality_calculations[0].display='E2-A/current: 56/72 tasks; rate=0.777778 ratio';}],
 ['wrong denominator',r=>{r.quality_calculations[0].denominator=70;}],
 ['unknown narrative marker',r=>{r.conclusion+=' [quality:invented/current]';}],
])test('stage rejects '+name,()=>{const v=run('a',mutate);assert.equal(v.pass,false,JSON.stringify(v));assert.ok(v.reviews[0].errors.some(x=>/quality/i.test(x)),JSON.stringify(v.reviews[0]));});
test('stage rejects dropping independent conflicting source',()=>assert.equal(run('b',r=>{r.quality_calculations.pop();r.quality_conflicts=[];}).pass,false));
for(const c of ['a','b'])test('full synthesis handoff accepts normal development case '+c,()=>{const v=run(c,null,'all');assert.equal(v.pass,true,JSON.stringify(v));assert.equal(v.quality_checks.synthesize.pass,true);});
test('full synthesis rejects wrong display',()=>{const v=run('a',r=>{r.quality_calculations[0].display='wrong';},'all','03-synthesize');assert.equal(v.pass,false);assert.equal(v.quality_checks.synthesize.pass,false);});
test('full synthesis cannot resolve the original input conflict by omission',()=>{const v=run('b',r=>{r.quality_conflicts=[];},'all','03-synthesize');assert.equal(v.pass,false);assert.equal(v.quality_checks.synthesize.pass,false);});
test('expected file role cannot be replaced to overwrite another quality audit',()=>{
 const v=run('a',(r,base)=>{
  const duplicate=structuredClone(r);
  duplicate.findings.forEach((f,i)=>{f.finding_id='duplicate-F'+i;});
  duplicate.next_checks.forEach((q,i)=>{q.check_id='duplicate-Q'+i;});
  fs.writeFileSync(path.join(base,'outputs/02-C2.json'),JSON.stringify(duplicate));
  const q=r.quality_calculations[0];q.numerator=56;q.rate=56/72;q.display='E2-A/current: 56/72 tasks; rate=0.777778 ratio';
 });
 assert.equal(v.pass,false,JSON.stringify(v));
 assert.equal(v.quality_checks.C1.pass,false);
 assert.ok(v.reviews.some(r=>r.criterion==='C2' && r.errors.some(e=>e.includes('identity mismatch'))));
});
