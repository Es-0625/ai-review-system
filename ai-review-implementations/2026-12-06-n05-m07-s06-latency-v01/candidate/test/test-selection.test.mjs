import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawnSync} from 'node:child_process';
import {sha256,jsonBytes} from '../src/artifacts.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),read=p=>JSON.parse(fs.readFileSync(p));
const write=(p,v)=>{fs.mkdirSync(resolve(p,'..'),{recursive:true});fs.writeFileSync(p,typeof v==='string'?v:jsonBytes(v));};
const ref=p=>{const b=fs.readFileSync(p);return {record_ref:p,bytes:b.length,sha256:sha256(b)};};
const dirs=['candidate','legacy','plan','comparison-plan','plan-v03','controller-plan-v03','reference'];
const seeds=['records/preparation.json','records/current-user-request.md','records/runtime-selection-observation.json','records/spec-review-evidence-1796365177109/contradictory-mandatory-answer.json'];
function fixture({empty=false}={}){
 const base=join(ROOT,'records/test-selection-cases');fs.mkdirSync(base,{recursive:true});
 const home=fs.mkdtempSync(join(base,'case-')),root=join(home,'copy'),historical=join(home,'historical');
 for(const d of dirs)fs.mkdirSync(join(root,d),{recursive:true});
 fs.cpSync(join(ROOT,'candidate'),join(root,'candidate'),{recursive:true,filter:p=>p!==join(ROOT,'candidate/test')});
 fs.mkdirSync(join(root,'candidate/test'),{recursive:true});
 const first='candidate/test/first.test.mjs',second='candidate/test/한글 space.test.mjs',markers=[join(root,'records/first.started'),join(root,'records/second.started')];
 if(!empty)for(const [i,file] of [first,second].entries())write(join(root,file),'import test from "node:test";\nimport {writeFileSync} from "node:fs";\ntest("sentinel '+i+'",()=>writeFileSync('+JSON.stringify(markers[i])+',"started"));\n');
 write(join(root,seeds[0]),{source:historical});
 for(const p of seeds.slice(1))write(join(root,p),'authored immutable seed');
 const files=seeds.map(path=>({path,...(({bytes,sha256})=>({bytes,sha256}))(ref(join(root,path)))}));
 const oracles=Array.from({length:12},(_,i)=>{const relative_path='plan/oracles/D'+String(i+1).padStart(2,'0')+'.expected.json',p=join(historical,relative_path);write(p,{case:i+1});return {relative_path,...ref(p)};});
 const manifest=join(historical,'bundle-manifest.json');write(manifest,{files:oracles.map(o=>({path:o.relative_path,bytes:o.bytes,sha256:o.sha256}))});
 write(join(root,'records/copy-completion.json'),{schema_version:'M07-COPY-COMPLETION-0.1',status:'completed',hash_verification:'passed',source:historical,source_manifest:ref(manifest),target:root,directories:dirs,files,seed_files:seeds,completed_at:'2026-12-05T00:00:00Z'});
 write(join(root,'records/preparation-dependencies.json'),{schema_version:'M07-PREPARATION-DEPENDENCIES-0.1',historical_preparation:ref(join(root,seeds[0])),historical_source:historical,source_manifest:ref(manifest),oracles});
 return {root,first,second,markers,missing:'candidate/test/comparison-recovery.test.mjs'};
}
function invoke(f,args,{tag='selection',cwd=f.root}={}){
 const env={...process.env};delete env.NODE_TEST_CONTEXT;
 const r=spawnSync(process.execPath,[join(f.root,'candidate/scripts/run-tests.mjs'),tag,...args],{cwd,env,encoding:'utf8',windowsHide:true,maxBuffer:2*1024*1024});
 const path=join(f.root,'records/outer-'+tag+'-'+Date.now()+'.json');write(path,{requested:args,exit_code:r.status,stdout:r.stdout,stderr:r.stderr,error:r.error?.message??null,actual_model_calls:0});return r;
}
function records(f,dir){
 const p=join(f.root,'records',dir);return fs.existsSync(p)?fs.readdirSync(p).filter(p=>p.endsWith('.json')).map(n=>({file:join(p,n),value:read(join(p,n))})):[];
}
function blocked(f,r,{code,arg}={}){
 assert.equal(r.status,1,r.stdout+r.stderr);
 assert.ok(f.markers.every(p=>!fs.existsSync(p)),'No valid sibling test may start after any selection error');
 assert.match(r.stderr,/TEST_SELECTION_BLOCKED/);
 const checks=records(f,'test-selection-checks');assert.ok(checks.length>0,'Selection failure record required');
 const current=checks.at(-1).value;assert.equal(current.status,'failed');assert.equal(current.tests_started,0);assert.equal(current.actual_model_calls,0);
 assert.deepEqual(current.paths,[]);
 if(code)assert.ok(current.errors.some(e=>e.code===code&&(!arg||e.argument===arg)),JSON.stringify(current.errors));
 assert.equal(records(f,'test-runs').length,0);assert.equal(records(f,'local-checks').length,0);
 return current;
}
test('original bug: existing test plus nonexistent comparison-recovery file is blocked before either executes',()=>{
 const f=fixture(),r=invoke(f,[f.first,f.missing]);const c=blocked(f,r,{code:'TEST_FILE_NOT_FOUND',arg:f.missing});
 assert.deepEqual(c.requested,[f.first,f.missing]);assert.equal(c.entries.length,2);
 const e=c.errors.find(e=>e.argument===f.missing);assert.equal(e.index,1);assert.equal(e.path,resolve(f.root,f.missing));assert.match(e.message,/ENOENT|not found|does not exist/i);
 assert.ok(r.stderr.includes(resolve(f.root,f.missing)));
});
test('missing first argument also blocks a valid later file',()=>{
 const f=fixture();blocked(f,invoke(f,[f.missing,f.first]),{code:'TEST_FILE_NOT_FOUND',arg:f.missing});
});
test('one missing file cannot silently run zero tests and exit successfully',()=>{
 const f=fixture();blocked(f,invoke(f,[f.missing]),{code:'TEST_FILE_NOT_FOUND',arg:f.missing});
});
test('every missing argument is reported together with its original index',()=>{
 const f=fixture(),second='candidate/test/another-missing.test.mjs',c=blocked(f,invoke(f,[f.missing,f.first,second]));
 assert.deepEqual(c.errors.map(e=>[e.index,e.argument]),[[0,f.missing],[2,second]]);
 assert.deepEqual(c.entries.map(e=>e.status),['failed','passed','failed']);
});
test('directory is not an explicitly requested test file',()=>{
 const f=fixture();blocked(f,invoke(f,['candidate/test']),{code:'TEST_PATH_NOT_FILE',arg:'candidate/test'});
});
for(const argument of ['', '   '])test('blank explicit path is blocked: '+JSON.stringify(argument),()=>{
 const f=fixture();const c=blocked(f,invoke(f,[argument]),{code:'TEST_PATH_INVALID'});assert.equal(c.errors[0].argument,argument);assert.equal(c.errors[0].path,null);
});
test('a file used as a parent directory is a missing test path',()=>{
 const f=fixture(),argument=f.first+'/nested.test.mjs';blocked(f,invoke(f,[argument]),{code:'TEST_FILE_NOT_FOUND',arg:argument});
});
test('an unmatched absolute file path is diagnosed without partial execution',()=>{
 const f=fixture(),argument=join(f.root,'candidate/test/absolute-missing.test.mjs');blocked(f,invoke(f,[f.first,argument]),{code:'TEST_FILE_NOT_FOUND',arg:argument});
});
test('explicit wildcard is not silently expanded into a different test selection',()=>{
 const f=fixture(),argument='candidate/test/*.test.mjs';blocked(f,invoke(f,[argument]),{code:'TEST_FILE_NOT_FOUND',arg:argument});
});
test('valid relative file runs exactly that file and links its selection record',()=>{
 const f=fixture(),r=invoke(f,[f.first],{cwd:join(f.root,'reference')});assert.equal(r.status,0,r.stderr);
 assert.ok(fs.existsSync(f.markers[0]));assert.ok(!fs.existsSync(f.markers[1]));
 const run=records(f,'test-runs')[0].value;assert.equal(run.test_count,1);assert.equal(run.passed,1);assert.equal(run.full_suite,false);
 assert.equal(typeof run.selection_check,'string','Successful run must link its selection record');
 const selection=read(run.selection_check);assert.equal(selection.status,'passed');assert.deepEqual(selection.paths,[resolve(f.root,f.first)]);assert.deepEqual(selection.requested,[f.first]);
 assert.equal(records(f,'local-checks').length,0);assert.equal(run.actual_model_calls,0);
});
test('valid absolute file path is still supported',()=>{
 const f=fixture(),argument=join(f.root,f.first),r=invoke(f,[argument]);assert.equal(r.status,0,r.stderr);assert.ok(fs.existsSync(f.markers[0]));assert.ok(!fs.existsSync(f.markers[1]));
 const checks=records(f,'test-selection-checks');assert.equal(checks.length,1,'Successful absolute selection must be recorded');
 const c=checks[0].value;assert.deepEqual(c.requested,[argument]);assert.deepEqual(c.paths,[argument]);assert.equal(c.status,'passed');
});
test('two exact files including Unicode and spaces both execute',()=>{
 const f=fixture(),r=invoke(f,[f.first,f.second]);assert.equal(r.status,0,r.stderr);assert.ok(f.markers.every(p=>fs.existsSync(p)));
 const run=records(f,'test-runs')[0].value;assert.equal(run.test_count,2);assert.equal(run.passed,2);
 assert.equal(typeof run.selection_check,'string','Successful multi-file run must link its selection record');
 const c=read(run.selection_check);assert.equal(c.entries.length,2);assert.deepEqual(c.paths,[resolve(f.root,f.first),resolve(f.root,f.second)]);
});
test('omitting explicit paths retains complete automatic discovery and local proof',()=>{
 const f=fixture(),r=invoke(f,[]);assert.equal(r.status,0,r.stderr);assert.ok(f.markers.every(p=>fs.existsSync(p)));
 const run=records(f,'test-runs')[0].value;assert.equal(run.test_count,2);assert.equal(run.full_suite,true);
 assert.equal(typeof run.selection_check,'string','Full discovery must link its selected files');
 const c=read(run.selection_check);assert.equal(c.full_suite,true);assert.deepEqual(c.requested,[]);assert.equal(c.entries.length,2);
 const proof=records(f,'local-checks')[0].value;assert.equal(proof.test_count,2);assert.equal(proof.actual_model_calls,0);
});
test('empty automatic discovery blocks instead of invoking implicit broader Node discovery',()=>{
 const f=fixture({empty:true});blocked(f,invoke(f,[]),{code:'NO_TEST_FILES'});
});
test('repeated invalid requests preserve distinct evidence without any test attempt',()=>{
 const f=fixture();blocked(f,invoke(f,[f.first,f.missing],{tag:'first'}));blocked(f,invoke(f,[f.first,f.missing],{tag:'second'}));
 const checks=records(f,'test-selection-checks');assert.equal(checks.length,2);assert.notEqual(checks[0].file,checks[1].file);assert.ok(checks.every(x=>x.value.tests_started===0));
});

