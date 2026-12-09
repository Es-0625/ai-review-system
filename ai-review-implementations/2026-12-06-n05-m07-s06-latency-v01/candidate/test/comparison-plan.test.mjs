import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {loadComparisonPlan,meaningPayload,commonMeaningHash} from '../evaluation/comparison-plan.mjs';
import {jsonBytes,sha256} from '../src/artifacts.mjs';
const root=resolve(import.meta.dirname,'../..'),directory=join(root,'comparison-plan');
const read=p=>JSON.parse(fs.readFileSync(p));
function changed(edit){const base=join(root,'records/comparison-plan');fs.mkdirSync(base,{recursive:true});const dir=fs.mkdtempSync(join(base,'case-')),p=read(join(directory,'plan.json'));edit(p);const bytes=jsonBytes(p);fs.writeFileSync(join(dir,'plan.json'),bytes);fs.writeFileSync(join(dir,'bundle-manifest.json'),jsonBytes({schema_version:'N05-COMPARISON-LOCK-0.1',files:[{path:'plan.json',bytes:bytes.length,sha256:sha256(bytes)}]}));return dir;}
test('comparison fixes six original outputs and 36 unique cross-version evaluations',()=>{
 const p=loadComparisonPlan(directory);assert.equal(p.schedule.length,36);assert.equal(p.sources.length,6);assert.equal(new Set(p.schedule.map(s=>s.slot_id)).size,36);
 for(const s of p.sources)for(const v of ['OLD','NEW'])assert.equal(p.schedule.filter(x=>x.source_id===s.source_id&&x.evaluator===v).length,3);
 assert.equal(p.variants.OLD.protocol,'N05-MEANING-0.1');assert.equal(p.variants.NEW.protocol,'N05-MEANING-0.2');
});
test('actual payload omits original verdicts and generated arm/repeat identities; common content stays equal',()=>{
 const p=loadComparisonPlan(directory);for(const source of p.sources){const old=meaningPayload(source.inputValue,source.outputValue,p.variants.OLD.oracle),fresh=meaningPayload(source.inputValue,source.outputValue,p.variants.NEW.oracle);
 assert.equal(commonMeaningHash(old),commonMeaningHash(fresh));assert.ok(!Object.hasOwn(old.n05_input,'request_identity'));assert.ok(!Object.hasOwn(old.actual_response,'input_sha256'));assert.ok(!Object.hasOwn(old.development_expectation,'case_id'));assert.ok(!Object.hasOwn(old,'original_meaning'));assert.equal(old.expectation_is_user_confirmation,false);assert.ok(fresh.development_expectation.m07_requirement);assert.equal(Object.hasOwn(old.development_expectation,'m07_requirement'),false);}
});
for(const [name,edit] of [
 ['duplicate slot',p=>p.schedule[1]=p.schedule[0]],
 ['shrunk schedule',p=>p.schedule.pop()],
 ['changed order',p=>p.schedule.reverse()],
 ['bad version path',p=>p.variants[0].code_directory='candidate'],
 ['source byte mismatch',p=>p.sources[0].output.sha256='0'.repeat(64)],
 ['absent source',p=>p.sources[0].output.path='reference/missing.json'],
 ['source outside bundle',p=>p.sources[0].input.path='../outside.json'],
 ['new old-style response schema pin',p=>p.variants[1].plan_files.find(f=>f.path.endsWith('meaning-output-schema.json')).sha256='0'.repeat(64)],
 ['model setting mismatch',p=>p.model_settings.effort='low'],
 ['user-approved expectation fabrication',p=>p.expectations[0].authority='user_confirmed'],
])test('comparison rejects '+name,()=>assert.throws(()=>loadComparisonPlan(changed(edit),{bundleDirectory:root})));
test('changed common expectation is visible to hash comparison',()=>{const p=loadComparisonPlan(directory),s=p.sources[0],a=meaningPayload(s.inputValue,s.outputValue,p.variants.OLD.oracle),b=structuredClone(a);b.development_expectation.injected='changed';assert.notEqual(commonMeaningHash(a),commonMeaningHash(b));});
test('plan lock bytes are checked independently of JSON shape',()=>{const d=changed(()=>{});fs.appendFileSync(join(d,'plan.json'),' ');assert.throws(()=>loadComparisonPlan(d,{bundleDirectory:root}),/SHA|length|hash/i);});
