import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {loadComparisonPlan} from '../evaluation/comparison-plan.mjs';
import {readHistoricalComparisonBundle,loadHistoricalEvaluator} from '../evaluation/comparison-bundle.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {jsonBytes,sha256} from '../src/artifacts.mjs';
const root=resolve(import.meta.dirname,'../..'),planDirectory=join(root,'comparison-plan'),archive=join(root,'historical/comparison-v01'),base=join(root,'records/dependency-historical-tests');
fs.mkdirSync(base,{recursive:true});const read=p=>JSON.parse(fs.readFileSync(p));
function fixture(){
 const directory=fs.mkdtempSync(join(base,'case-'));fs.mkdirSync(join(directory,'candidate/evaluation'),{recursive:true});
 fs.cpSync(archive,join(directory,'historical/comparison-v01'),{recursive:true});fs.cpSync(planDirectory,join(directory,'comparison-plan'),{recursive:true});
 fs.copyFileSync(join(root,'candidate/evaluation/comparison-bundle-lock.json'),join(directory,'candidate/evaluation/comparison-bundle-lock.json'));
 return {directory,archive:join(directory,'historical/comparison-v01'),plan:join(directory,'comparison-plan'),binding:join(directory,'candidate/evaluation/comparison-bundle-lock.json')};
}

test('historical package retains all 275 original pins and distinct current preflight bytes',()=>{
 const p=loadComparisonPlan(planDirectory),manifest=read(join(planDirectory,'plan.json'));let count=0;
 for(const variant of manifest.variants)for(const pin of [...variant.code_files,...variant.plan_files]){const b=fs.readFileSync(join(p.historicalBundleDirectory,pin.path));assert.equal(b.length,pin.bytes);assert.equal(sha256(b),pin.sha256);count++;}
 assert.equal(count,275);assert.equal(readHistoricalComparisonBundle(root).files.length,295);
 const pin=manifest.variants.find(v=>v.id==='NEW').code_files.find(f=>f.path==='candidate/evaluation/preflight.mjs');
 assert.equal(pin.sha256,'323a52826b12442428182496cab5fc98cbb313026fb1a4db3b215787c01304fd');
 assert.notEqual(sha256(fs.readFileSync(join(root,pin.path))),pin.sha256);assert.equal(p.bundleDirectory,root);
 assert.equal(p.manifest.user_final,'not_run');assert.ok(p.expectations.every(x=>x.authority==='ai_development_recommendation_not_user_confirmed'));
});
test('both providers and evidence inspectors come from verified historical module URLs',async()=>{
 const p=loadComparisonPlan(planDirectory);
 for(const id of ['OLD','NEW']){
  const actual=await loadHistoricalEvaluator(p.variants[id]),prefix=id==='OLD'?'legacy/candidate':'candidate';
  const provider=await import(pathToFileURL(join(archive,prefix,'evaluation/meaning.mjs')).href),inspector=await import(pathToFileURL(join(archive,prefix,'src/semantic.mjs')).href);
  assert.equal(actual.createMeaningProvider,provider.createMeaningProvider);assert.equal(actual.inspectSemantic,inspector.inspectSemantic);
 }
 const current=await import('../evaluation/meaning.mjs');assert.notEqual((await loadHistoricalEvaluator(p.variants.NEW)).createMeaningProvider,current.createMeaningProvider);
});
test('a caller cannot forge a historical variant by copying its visible fields',async()=>{
 const p=loadComparisonPlan(planDirectory);await assert.rejects(loadHistoricalEvaluator({...p.variants.NEW}),/verified historical plan/);
});
test('missing historical member blocks without using the current candidate as fallback',()=>{
 const f=fixture(),target=join(f.archive,'candidate/evaluation/preflight.mjs');fs.renameSync(target,join(f.directory,'preserved-preflight.mjs'));
 assert.throws(()=>loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),/inventory|artifact|read/i);
});
test('historical byte corruption blocks before evaluator import',()=>{
 const f=fixture();fs.appendFileSync(join(f.archive,'candidate/evaluation/meaning.mjs'),'\n');
 assert.throws(()=>loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),/SHA|length/i);
});
test('unlisted historical code is rejected even when every expected pin is intact',()=>{
 const f=fixture();fs.writeFileSync(join(f.archive,'candidate/evaluation/unlisted.mjs'),'throw new Error("must never import");',{flag:'wx'});
 assert.throws(()=>loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),/inventory/i);
});
test('changed archive binding digest is rejected independently of the plan lock',()=>{
 const f=fixture(),b=read(f.binding);b.manifest.sha256='0'.repeat(64);fs.writeFileSync(f.binding,jsonBytes(b));
 assert.throws(()=>loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),/SHA|length/i);
});
test('archive path cannot be replaced with a current or external directory',()=>{
 const f=fixture(),b=read(f.binding);b.relative_bundle='../n05-formal-v01';fs.writeFileSync(f.binding,jsonBytes(b));
 assert.throws(()=>loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),/binding/i);
});
test('rehashing an archive manifest cannot rewrite the original comparison pins',()=>{
 const f=fixture(),member='candidate/evaluation/preflight.mjs',value=fs.readFileSync(join(root,member)),mp=join(f.archive,'archive-manifest.json'),m=read(mp);
 fs.writeFileSync(join(f.archive,member),value);Object.assign(m.files.find(x=>x.path===member),{bytes:value.length,sha256:sha256(value)});const bytes=jsonBytes(m);fs.writeFileSync(mp,bytes);
 const b=read(f.binding);Object.assign(b.manifest,{bytes:bytes.length,sha256:sha256(bytes)});fs.writeFileSync(f.binding,jsonBytes(b));
 assert.throws(()=>loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),/SHA|length/i);
});
test('current code identity and historical package identity remain separate',()=>{
 const f=fixture(),first=loadComparisonPlan(f.plan,{bundleDirectory:f.directory}),before=candidateSnapshot(join(f.directory,'candidate')).sha256;
 fs.writeFileSync(join(f.directory,'candidate/evaluation/current-only.mjs'),'export const currentOnly=true;',{flag:'wx'});
 const after=candidateSnapshot(join(f.directory,'candidate')).sha256,second=loadComparisonPlan(f.plan,{bundleDirectory:f.directory});
 assert.notEqual(before,after);assert.equal(first.historical_bundle_sha256,second.historical_bundle_sha256);assert.equal(first.plan_sha256,second.plan_sha256);
});
test('archive changes after plan validation block before reusing an imported provider',async()=>{
 const f=fixture(),p=loadComparisonPlan(f.plan,{bundleDirectory:f.directory});await loadHistoricalEvaluator(p.variants.NEW);
 fs.appendFileSync(join(f.archive,'candidate/src/semantic.mjs'),'\n');await assert.rejects(loadHistoricalEvaluator(p.variants.NEW),/SHA|length/i);
});
