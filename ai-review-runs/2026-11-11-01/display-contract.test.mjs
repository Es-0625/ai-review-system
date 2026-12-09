import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {renderQuality,calculateQuality,validateQuality} from './quality-checks.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,''));
const protocol=read('protocol-v08.json'),packet=read('case-a/case-packet.json');
const item={...calculateQuality(packet).calculations[0]};
test('renderer takes both exact templates from the contract, not duplicate literals',()=>{
 const parent=path.resolve(root,'development-tmp');fs.mkdirSync(parent,{recursive:true});
 const dir=fs.mkdtempSync(path.join(parent,'display-'));
 try{
  const custom=structuredClone(protocol);
  custom.quality_metric.display_templates.calculated='CALC[{source_ref}|{arm}|{numerator}|{denominator}|{rate_fixed}]';
  custom.quality_metric.display_templates.not_calculable='MISSING[{source_ref}|{arm}|{reason_code}]';
  fs.writeFileSync(path.join(dir,'protocol-v08.json'),JSON.stringify(custom));
  fs.copyFileSync(path.join(root,'quality-checks.mjs'),path.join(dir,'quality-checks.mjs'));
  const missing={...item,status:'not_calculable',numerator:null,denominator:null,rate:null,reason_code:'missing_mask',reason:'Input missing'};
  const code=`import {renderQuality} from './quality-checks.mjs';console.log(JSON.stringify([renderQuality(${JSON.stringify(item)}),renderQuality(${JSON.stringify(missing)})]));`;
  const r=spawnSync(process.execPath,['--input-type=module','-e',code],{cwd:dir,encoding:'utf8'});
  assert.equal(r.status,0,r.stderr);
  assert.deepEqual(JSON.parse(r.stdout),['CALC[E2-A|current|58|72|0.805556]','MISSING[E2-A|current|missing_mask]']);
 }finally{
  assert.ok(path.resolve(dir).startsWith(parent+path.sep));fs.rmSync(dir,{recursive:true});
 }
});
test('actual plan input contains exact shared templates and no obsolete display_rule instruction',()=>{
 const input=fs.readFileSync(path.join(root,'case-a/inputs/01-plan.md'),'utf8');
 for(const template of Object.values(protocol.quality_metric.display_templates))assert.ok(input.includes(JSON.stringify(template)));
 assert.equal(input.includes('quality_metric.display_rule'),false);
 assert.ok(input.includes('끝 마침표'));
});
test('execution header agrees with the machine contract revision',()=>{
 const input=fs.readFileSync(path.join(root,'case-a/inputs/01-plan.md'),'utf8');
 assert.ok(input.includes(`현재 프롬프트 개정은 ${protocol.prompt_revision},`));
});
test('calculated canonical format has six decimals and no sentence punctuation',()=>assert.equal(renderQuality(item),'E2-A/current: 58/72 tasks; rate=0.805556 ratio'));
for(const suffix of ['.',' ','\n','\r\n'])test(`reject added suffix ${JSON.stringify(suffix)}`,()=>{
 const q=calculateQuality(packet);q.calculations[0].display+=suffix;
 assert.equal(validateQuality({phase:'review',quality_calculations:q.calculations,quality_conflicts:q.conflicts},packet).pass,false);
});
test('unavailable display has no period and an added period is rejected',()=>{
 const p=structuredClone(packet);delete p.evidence.find(e=>e.id==='E2-A').records.success_masks.current;
 const q=calculateQuality(p);
 assert.equal(q.calculations[0].display,'E2-A/current: not_calculable (missing_mask)');
 assert.equal(validateQuality({phase:'review',quality_calculations:q.calculations,quality_conflicts:q.conflicts},p).pass,true);
 q.calculations[0].display+='.';
 assert.equal(validateQuality({phase:'review',quality_calculations:q.calculations,quality_conflicts:q.conflicts},p).pass,false);
});
test('all 14 unmodified legacy review/summary outputs still fail their period mismatch',()=>{
 let count=0;
 for(const c of ['a','b']){
  const p=read(`../2026-11-03-01/case-${c}/case-packet.json`);
  for(const f of [...Array.from({length:6},(_,i)=>`02-C${i+1}`),'03-synthesize']){
   const output=read(`../2026-11-03-01/case-${c}/outputs/${f}.json`),v=validateQuality(output,p);
   assert.equal(v.pass,false);assert.ok(v.errors.length>0&&v.errors.every(e=>e.includes('.display:')));count++;
  }
 }
 assert.equal(count,14);
});
