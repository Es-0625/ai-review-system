import fs from 'node:fs';import {join,resolve,dirname} from 'node:path';import assert from 'node:assert/strict';import {spawnSync} from 'node:child_process';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {readHistoricalComparisonBundle} from '../../candidate/evaluation/comparison-bundle.mjs';
import {put,hash} from '../../candidate/acceptance-v02/owned-run.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),SOURCE=resolve(ROOT,'../n05-formal-v01'),load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const copied=load(join(HERE,'copied-before.json')),applied=load(join(HERE,'application-changes.json'));
const allowed=new Set([...applied.changes.map(r=>r.path),'candidate/acceptance-v01/dependency-pins.json','records/copy-completion.json','records/preparation-dependencies.json']);
const changes=[],preservedMeaning=[],preservedTests=[];
for(const row of copied.files){
 const current=hash(fs.readFileSync(join(ROOT,row.path)));
 if(current!==row.sha256){assert.ok(allowed.has(row.path),row.path);changes.push(row.path);}
 if(row.path.startsWith('candidate/v08/')||row.path.startsWith('plan-v08/')){assert.equal(current,row.sha256,row.path);preservedMeaning.push(row.path);}
 if(row.path.startsWith('candidate/test/')&&row.path.endsWith('.test.mjs')){assert.equal(current,row.sha256,row.path);preservedTests.push(row.path);}
}
assert.deepEqual(new Set(changes),allowed);assert.equal(preservedMeaning.length,50);assert.equal(preservedTests.length,128);
assert.equal(hash(fs.readFileSync(join(ROOT,'candidate/observability/phase-observer.mjs'))),hash(fs.readFileSync(join(SOURCE,'candidate/test/support/phase-observer.mjs'))));
for(const path of ['comparison-plan/plan.json','comparison-plan/bundle-manifest.json','candidate/acceptance-v03/execution-policy.json'])assert.equal(hash(fs.readFileSync(join(ROOT,path))),hash(fs.readFileSync(join(SOURCE,path))));
const source=candidateSnapshot(join(SOURCE,'candidate'));assert.equal(source.sha256,'77cb114e6c307e377a6bd6326bc601a313f22e7119b5c0c4e358e6ffaf816bf0');
const candidate=candidateSnapshot(join(ROOT,'candidate')),archive=readHistoricalComparisonBundle(ROOT),newFiles=candidate.files.filter(r=>!copied.files.some(c=>c.path==='candidate/'+r.path)).map(r=>'candidate/'+r.path);
const syntax=[...changes,...newFiles].filter(n=>n.startsWith('candidate/')&&n.endsWith('.mjs')).map(path=>{const r=spawnSync(process.execPath,['--check',join(ROOT,path)],{encoding:'utf8',windowsHide:true});return {path,status:r.status===0?'passed':'failed',exit_code:r.status,stderr:r.stderr};});
put(join(HERE,'syntax-check.json'),{status:syntax.every(r=>r.status==='passed')?'passed':'failed',checks:syntax});assert.ok(syntax.every(r=>r.status==='passed'));
const listed=new Set(archive.files.map(f=>f.path)),visited=new Set();
function visit(relative){
 if(visited.has(relative))return;assert.ok(listed.has(relative),'Unpinned runtime dependency: '+relative);visited.add(relative);
 const code=fs.readFileSync(join(archive.directory,relative),'utf8');
 const imports=[...code.matchAll(/(?:from\s*|import\s*\(\s*|import\s*)['"]([^'"]+)['"]/g)].map(m=>m[1]);
 for(const specifier of imports){if(specifier.startsWith('node:'))continue;assert.ok(specifier.startsWith('.'),'Unexpected package dependency: '+specifier);const file=resolve(archive.directory,dirname(relative),specifier);const next=file.slice(archive.directory.length+1).replaceAll('\\','/');assert.ok(!next.startsWith('..'));visit(next);}
}
for(const prefix of ['candidate','legacy/candidate'])for(const member of ['evaluation/meaning.mjs','src/semantic.mjs'])visit(prefix+'/'+member);
const files=['comparison-plan.test.mjs','comparison-runner.test.mjs','comparison-review-boundaries.test.mjs','comparison-report.test.mjs','comparison-cli.test.mjs','comparison-binding.test.mjs','test-selection.test.mjs','dependency-observer.test.mjs','dependency-historical.test.mjs'].map(n=>'candidate/test/'+n);
for(const f of files)assert.ok(fs.statSync(join(ROOT,f)).isFile());
const scope={schema_version:'N05-DEPENDENCY-LOCAL-PLAN-0.1',scope:'historical comparison compatibility and observer module dependency only',files,concurrency:1,repetitions:1,automatic_retries:0,full_suite:false,full_proof_issued:false,actual_model_calls:0,actual_environment_or_transport_probes:0,candidate_sha256:candidate.sha256,historical_bundle_sha256:archive.sha256,original_comparison_plan_sha256:hash(fs.readFileSync(join(ROOT,'comparison-plan/plan.json'))),existing_policy_unchanged:true,R3_B:'undetermined',approval_expanded:false,user_final:'not_run',M1_complete:false};
put(join(HERE,'frozen-local-plan.json'),scope);put(join(HERE,'candidate-before.json'),candidate);
const report={status:'passed',source_candidate_sha256:source.sha256,candidate_sha256:candidate.sha256,changed_existing:changes,new_candidate_files:newFiles,all_original_test_files_unchanged:preservedTests.length,meaning_policy_files_unchanged:preservedMeaning.length,historical_archive_files:archive.files.length,historical_runtime_module_closure:[...visited].sort(),historical_bundle_sha256:archive.sha256,original_comparison_plan_unchanged:true,observer_body_unchanged:true,local_selected_files:files.length,actual_model_calls:0,R3_B:'undetermined',approval_expanded:false};
put(join(HERE,'application-audit.json'),report);console.log(JSON.stringify(report));
