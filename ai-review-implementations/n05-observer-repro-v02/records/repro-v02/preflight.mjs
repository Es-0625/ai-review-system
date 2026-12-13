import fs from 'node:fs';import {join,resolve,relative} from 'node:path';import assert from 'node:assert/strict';import {spawnSync} from 'node:child_process';
import {hash,put} from '../../candidate/acceptance-v02/owned-run.mjs';
import {checkRuntimeDependencies,BOOTSTRAP_FILES} from '../../probe/runtime-dependencies.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),SOURCE=resolve(ROOT,'../n05-dependencies-v01'),load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const copy=load(join(HERE,'copy-manifest.json')),runtime=load(join(HERE,'runtime.json')),comparison=load(join(HERE,'runtime-source-comparison.json'));
assert.equal(process.version,'v24.18.0');assert.equal(process.platform,'win32');assert.equal(process.arch,'x64');assert.equal(runtime.node_version,process.version);assert.equal(comparison.status,'passed');
for(const row of copy.files){assert.equal(hash(fs.readFileSync(join(ROOT,row.path))),row.sha256);assert.equal(hash(fs.readFileSync(join(SOURCE,row.path))),row.sha256);}
const bootstrap=checkRuntimeDependencies(ROOT,copy.files);assert.equal(bootstrap.status,'passed');
const guardBase=join(HERE,'preparation-guard');fs.mkdirSync(guardBase);const controls=[];
for(const condition of ['missing','tampered','unlisted']){
 const dir=join(guardBase,condition);fs.mkdirSync(join(dir,'candidate/acceptance-v02'),{recursive:true});
 for(const name of BOOTSTRAP_FILES){if(condition==='missing'&&name.endsWith('/observe.mjs'))continue;fs.copyFileSync(join(ROOT,name),join(dir,name));}
 if(condition==='tampered')fs.appendFileSync(join(dir,BOOTSTRAP_FILES[0]),'\n');
 const result=checkRuntimeDependencies(dir,condition==='unlisted'?copy.files.filter(r=>r.path!==BOOTSTRAP_FILES[0]):copy.files);assert.equal(result.status,'failed');assert.ok(result.errors.some(r=>r.path===BOOTSTRAP_FILES[0]));controls.push({condition,result});
}
put(join(HERE,'preparation-guard.json'),{status:'passed',valid:bootstrap,negative_controls:controls,actual_test_starts:0});
const files=[];function visit(dir){for(const row of fs.readdirSync(dir,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(dir,row.name);if(row.isDirectory())visit(p);else if(row.isFile()){const b=fs.readFileSync(p);files.push({path:relative(ROOT,p).replaceAll('\\','/'),bytes:b.length,sha256:hash(b)});}}}
for(const folder of ['candidate','probe','fixtures'])visit(join(ROOT,folder));files.sort((a,b)=>a.path.localeCompare(b.path));
for(const row of files.filter(r=>r.path.endsWith('.mjs'))){const file=join(ROOT,row.path),text=fs.readFileSync(file,'utf8');for(const m of text.matchAll(/(?:from\s+|import\s*)['"]([^'"]+)['"]/g)){if(m[1].startsWith('.'))assert.ok(fs.statSync(resolve(file,'..',m[1])).isFile(),'Missing static module: '+row.path+' -> '+m[1]);}}
const syntax=files.filter(f=>f.path.endsWith('.mjs')).map(f=>{const r=spawnSync(process.execPath,['--check',join(ROOT,f.path)],{encoding:'utf8',windowsHide:true});return {path:f.path,exit_code:r.status,stderr:r.stderr,status:r.status===0?'passed':'failed'};});
put(join(HERE,'syntax-check.json'),{status:syntax.every(r=>r.status==='passed')?'passed':'failed',files:syntax});assert.ok(syntax.every(r=>r.status==='passed'));
const definitions=load(join(ROOT,'probe/cases.json'));assert.equal(definitions.cases.length,9);assert.equal(definitions.repetitions,1);assert.equal(definitions.automatic_retries,0);assert.equal(definitions.product_changes,false);
const plan={schema_version:'N05-OBSERVER-REPRO-PLAN-0.1',scope:'diagnostic',cases:definitions.cases,files,diagnostic_bundle_sha256:hash(JSON.stringify(files)),node_version:process.version,node_executable_sha256:hash(fs.readFileSync(process.execPath)),source_candidate_sha256:load(join(SOURCE,'dependency-evidence-summary-v01.json')).candidate_sha256,copy_files:copy.files.length,per_case_repetitions:1,file_concurrency:1,automatic_retries:0,local_containment_ms:null,full_job_wall_limit_ms:null,stop_on_unconfirmed_termination:true,continue_independent_expected_unavailable:true,production_changes:false,full_suite_starts:0,actual_model_calls:0,actual_model_environment_probes:0,R3_B:'undetermined',approval_expanded:false,user_final:'not_run',M1_complete:false};
put(join(HERE,'frozen-plan.json'),plan);put(join(HERE,'preflight.json'),{status:'passed',diagnostic_bundle_sha256:plan.diagnostic_bundle_sha256,node_version:process.version,copied_source_files:copy.files.length,syntax_files:syntax.length,cases:9,source_runtime_agrees_after_crlf_normalization:true,product_code_unchanged:true,full_suite_starts:0,actual_model_calls:0});console.log(JSON.stringify({status:'passed',diagnostic_bundle_sha256:plan.diagnostic_bundle_sha256,copied:copy.files.length,syntax_files:syntax.length,cases:9}));
