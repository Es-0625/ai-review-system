import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,writeFileSync,readFileSync,renameSync,existsSync,cpSync,readdirSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ROOT,directory} from './m07-v03-fixtures.mjs';
import {sha256,jsonBytes} from '../src/artifacts.mjs';

const dirs=['candidate','legacy','plan','comparison-plan','plan-v03','controller-plan-v03','reference'];
const seeds=['records/preparation.json','records/current-user-request.md','records/runtime-selection-observation.json','records/spec-review-evidence-1796365177109/contradictory-mandatory-answer.json'];
const read=p=>JSON.parse(readFileSync(p));
const write=(p,x)=>{mkdirSync(resolve(p,'..'),{recursive:true});writeFileSync(p,typeof x==='string'?x:jsonBytes(x));};
const descriptor=p=>{const b=readFileSync(p);return {record_ref:p,bytes:b.length,sha256:sha256(b)};};
function fixture(){
 const home=directory(),root=join(home,'copy'),historical=join(home,'historical');
 for(const d of dirs)mkdirSync(join(root,d),{recursive:true});
 write(join(root,seeds[0]),{source:historical});
 for(const p of seeds.slice(1))write(join(root,p),'authored immutable seed');
 write(join(root,'candidate/copied.mjs'),'export const example=true;');
 const files=[...seeds,'candidate/copied.mjs'].map(path=>{const {bytes,sha256}=descriptor(join(root,path));return {path,bytes,sha256};});
 const oracles=Array.from({length:12},(_,i)=>{
  const relative_path='plan/oracles/D'+String(i+1).padStart(2,'0')+'.expected.json',p=join(historical,relative_path);
  write(p,{case:i+1,origin:'authored local fixture'});return {relative_path,...descriptor(p)};
 });
 const manifest=join(historical,'bundle-manifest.json');write(manifest,{files:oracles.map(o=>({path:o.relative_path,bytes:o.bytes,sha256:o.sha256}))});
 const completion={schema_version:'M07-COPY-COMPLETION-0.1',status:'completed',hash_verification:'passed',source:historical,source_manifest:descriptor(manifest),target:root,directories:dirs,files,seed_files:seeds,completed_at:'2026-12-05T00:00:00Z'};
 const dependencies={schema_version:'M07-PREPARATION-DEPENDENCIES-0.1',historical_preparation:descriptor(join(root,seeds[0])),historical_source:historical,source_manifest:descriptor(manifest),oracles};
 write(join(root,'records/copy-completion.json'),completion);write(join(root,'records/preparation-dependencies.json'),dependencies);
 return {root,historical,completion,dependencies,writeCompletion:()=>write(join(root,'records/copy-completion.json'),completion),writeDependencies:()=>write(join(root,'records/preparation-dependencies.json'),dependencies)};
}
async function check(root){
 const p=join(ROOT,'candidate/preparation/readiness.mjs');assert.ok(existsSync(p),'copy readiness module missing');
 const {inspectPreparation}=await import(pathToFileURL(p));return inspectPreparation(root);
}
test('complete copy with explicit twelve external dependencies passes without claiming independence',async()=>{
 const f=fixture(),r=await check(f.root);assert.equal(r.status,'passed',JSON.stringify(r));assert.equal(r.external_dependency_count,12);assert.equal(r.standalone,false);
});
test('legitimate copied code edit does not invalidate historical copy completion',async()=>{
 const f=fixture();write(join(f.root,'candidate/copied.mjs'),'export const example=false;');
 assert.equal((await check(f.root)).status,'passed');
});
for(const state of ['missing','copying','failed','malformed'])test('copy completion '+state+' cannot launch tests',async()=>{
 const f=fixture(),p=join(f.root,'records/copy-completion.json');
 if(state==='missing')renameSync(p,p+'.preserved');else if(state==='malformed')write(p,'{broken');else if(state==='failed'){f.completion.hash_verification='failed';f.writeCompletion();}else{f.completion.status=state;f.writeCompletion();}
 const r=await check(f.root);assert.notEqual(r.status,'passed');assert.ok(r.errors.some(x=>x.includes('copy-completion')),JSON.stringify(r));
});
for(const path of seeds)test('missing required seed '+path+' is blocked',async()=>{
 const f=fixture(),p=join(f.root,path);renameSync(p,p+'.preserved');const r=await check(f.root);
 assert.notEqual(r.status,'passed');assert.ok(r.errors.some(x=>x.includes(path)),JSON.stringify(r));
});
test('modified historical preparation cannot silently repoint source',async()=>{
 const f=fixture();write(join(f.root,'records/preparation.json'),{source:f.root});const r=await check(f.root);assert.notEqual(r.status,'passed');assert.ok(r.errors.some(x=>x.includes('preparation.json')));
});
test('missing copied product file is detected even when seed files exist',async()=>{
 const f=fixture();renameSync(join(f.root,'candidate/copied.mjs'),join(f.root,'candidate/copied.mjs.preserved'));const r=await check(f.root);assert.notEqual(r.status,'passed');assert.ok(r.errors.some(x=>x.includes('candidate/copied.mjs')));
});
test('completion record must target current copy',async()=>{
 const f=fixture();f.completion.target=f.historical;f.writeCompletion();assert.notEqual((await check(f.root)).status,'passed');
});
test('completion cannot omit required seed declaration',async()=>{
 const f=fixture();f.completion.seed_files=seeds.slice(1);f.writeCompletion();assert.notEqual((await check(f.root)).status,'passed');
});
test('copied relative paths cannot escape the target root',async()=>{
 const f=fixture();f.completion.files.push({path:'../escape.json',bytes:1,sha256:'0'.repeat(64)});f.writeCompletion();const r=await check(f.root);assert.notEqual(r.status,'passed');assert.ok(r.errors.some(x=>x.includes('escape')));
});
for(const kind of ['missing','changed','repointed','omitted'])test('external oracle '+kind+' is detected',async()=>{
 const f=fixture(),o=f.dependencies.oracles[0];
 if(kind==='missing')renameSync(o.record_ref,o.record_ref+'.preserved');
 else if(kind==='changed')write(o.record_ref,{case:'changed'});
 else if(kind==='repointed'){const other=join(f.root,'unrelated.json');write(other,read(o.record_ref));Object.assign(o,descriptor(other));f.writeDependencies();}
 else {f.dependencies.oracles.pop();f.writeDependencies();}
 const r=await check(f.root);assert.notEqual(r.status,'passed');assert.ok(r.errors.some(x=>/oracle|expected\.json/.test(x)),JSON.stringify(r));
});
test('real copied bundle is ready with historical seed and external dependencies intact',async()=>{
 const r=await check(ROOT);assert.equal(r.status,'passed',JSON.stringify(r));assert.equal(r.external_dependency_count,12);
});
for(const scenario of ['missing_seed','incomplete_copy','ready'])test('test runner '+scenario+' gates the child test process and keeps evidence',()=>{
 const f=fixture();cpSync(join(ROOT,'candidate'),join(f.root,'candidate'),{recursive:true});
 const marker=join(f.root,'records/child-test-started.json'),sentinel='candidate/test/readiness-sentinel.test.mjs';
 write(join(f.root,sentinel),'import {writeFileSync} from "node:fs";\nimport test from "node:test";\ntest("sentinel only",()=>writeFileSync('+JSON.stringify(marker)+',"started"));\n');
 if(scenario==='missing_seed')renameSync(join(f.root,seeds[0]),join(f.root,seeds[0]+'.preserved'));
 if(scenario==='incomplete_copy'){f.completion.status='copying';f.writeCompletion();}
 // A deliberately separate test-runner process must not inherit Node's nested-test marker.
 const childEnvironment={...process.env};delete childEnvironment.NODE_TEST_CONTEXT;
 const result=spawnSync(process.execPath,[join(f.root,'candidate/scripts/run-tests.mjs'),'readiness-child-'+scenario,sentinel],{cwd:f.root,env:childEnvironment,encoding:'utf8',windowsHide:true,maxBuffer:1024*1024});
 const checkDir=join(f.root,'records/preparation-checks');assert.ok(existsSync(checkDir),result.stderr);
 const records=readdirSync(checkDir).filter(p=>p.endsWith('.json'));assert.equal(records.length,1);
 const preparation=read(join(checkDir,records[0]));assert.equal(preparation.actual_model_calls,0);
 if(scenario==='ready'){
  assert.equal(result.status,0,result.stderr);assert.equal(preparation.status,'passed');assert.ok(existsSync(marker));
  const testDir=join(f.root,'records/test-runs'),record=read(join(testDir,readdirSync(testDir).find(p=>p.endsWith('.json'))));
  assert.equal(record.test_count,1);assert.equal(record.actual_model_calls,0);assert.equal(record.full_suite,false);
 }else{
  assert.equal(result.status,1,result.stderr);assert.match(result.stderr,/COPY_PREPARATION_BLOCKED/);
  assert.equal(preparation.tests_started,0);assert.ok(!existsSync(marker));
  assert.ok(!existsSync(join(f.root,'records/test-runs')));assert.ok(!existsSync(join(f.root,'records/local-checks')));
 }
});

