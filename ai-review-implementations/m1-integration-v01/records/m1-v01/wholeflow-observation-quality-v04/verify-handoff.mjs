import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {readArtifact,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export function verifyHandoff(){
 const here=import.meta.dirname,W=resolve(here,'../../../../..'),roots=[W];
 const dependencies=JSON.parse(readFileSync(join(here,'dependency-manifest.json'))),before=JSON.parse(readFileSync(join(here,'preservation-before.json')));
 assert.equal(dependencies.schema_version,'M1-OBSERVATION-DEPENDENCIES-0.1');
 for(const ref of [...dependencies.runtime,...dependencies.test_dependencies,...dependencies.named_test_data,...before.files,...before.frozen_v01,...before.frozen_v02,...before.frozen_v03,...before.conditional_plan_inputs])readArtifact(ref,{roots});
 const old=resolve(here,'../wholeflow-observation-quality-v01'),summary=JSON.parse(readFileSync(join(old,'proof/verify-001/summary.json')));
 assert.equal(summary.source_unchanged,true);assert.equal(summary.exit_code,0);assert.deepEqual(summary.counts,{tests:47,pass:47,fail:0,cancelled:0,skipped:0,todo:0});
 for(const name of ['conversation-fixtures.mjs','controller-fixture.mjs','controller.test.mjs','adversarial.test.mjs','regression.test.mjs','report.test.mjs','dependencies.test.mjs'])assert.deepEqual(readFileSync(join(here,'tests',name)),readFileSync(join(old,'tests',name)));
 for(const name of ['runner.mjs','inspection-worker.mjs','inspection-worker-entry.mjs','policy.mjs','contract.json'])assert.deepEqual(readFileSync(join(here,name)),readFileSync(join(old,name)));
 const v02=resolve(here,'../wholeflow-observation-quality-v02'),second=JSON.parse(readFileSync(join(v02,'proof/verify-001/summary.json')));assert.equal(second.source_unchanged,true);assert.equal(second.exit_code,0);assert.deepEqual(second.counts,{tests:81,pass:81,fail:0,cancelled:0,skipped:0,todo:0});
 assert.deepEqual(readFileSync(join(here,'tests/spec-boundaries.test.mjs')),readFileSync(join(v02,'tests/spec-boundaries.test.mjs')));
 assert.deepEqual(readFileSync(join(here,'conversation-integrity.mjs')),readFileSync(join(v02,'conversation-integrity.mjs')));
 const v03=resolve(here,'../wholeflow-observation-quality-v03'),third=JSON.parse(readFileSync(join(v03,'proof/verify-001/summary.json')));assert.equal(third.source_unchanged,true);assert.equal(third.exit_code,0);assert.deepEqual(third.counts,{tests:117,pass:117,fail:0,cancelled:0,skipped:0,todo:0});
 for(const name of ['conversation-fixtures.mjs','controller-fixture.mjs','controller.test.mjs','adversarial.test.mjs','regression.test.mjs','report.test.mjs','dependencies.test.mjs','spec-boundaries.test.mjs','quality-boundaries.test.mjs'])assert.deepEqual(readFileSync(join(here,'tests',name)),readFileSync(join(v03,'tests',name)));
 for(const name of ['observer.mjs','role-completeness.mjs','conversation-integrity.mjs','runner.mjs','inspection-worker.mjs','inspection-worker-entry.mjs','policy.mjs','report-base.mjs','contract.json'])assert.deepEqual(readFileSync(join(here,name)),readFileSync(join(v03,name)));
 return {status:'passed',runtime_files:dependencies.runtime.length,test_dependencies:dependencies.test_dependencies.length,named_test_data:dependencies.named_test_data.length,preserved_originals:before.files.length,preserved_v01_records:before.frozen_v01.length,preserved_v02_records:before.frozen_v02.length,preserved_v03_records:before.frozen_v03.length,conditional_plan_inputs:before.conditional_plan_inputs.length,count_scope:'Separate overlapping sets; do not sum as unique files',original117_test_sources_unchanged:true,unrelated_runtime_sources_unchanged:true,frozen_v01_final_proof:{source_unchanged:true,exit_code:0,counts:summary.counts,spec_compliance:false},frozen_v02_final_proof:{source_unchanged:true,exit_code:0,counts:second.counts,bounded_spec_review:'PASS',later_quality_findings:2},frozen_v03_final_proof:{source_unchanged:true,exit_code:0,counts:third.counts,subsequent_spec_review:'FAIL: one conditional plan read-set gap'},dependency_manifest:readPath(join(here,'dependency-manifest.json'),{roots}).descriptor,originals_modified:false,v01_modified:false,v02_modified:false,v03_modified:false,actual_model_calls:0,actual_auth_reads:0,actual_probe_calls:0,automatic_retries:0};
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))console.log(JSON.stringify(verifyHandoff()));
