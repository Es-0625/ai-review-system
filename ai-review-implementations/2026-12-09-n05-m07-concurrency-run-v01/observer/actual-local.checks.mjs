// Standalone authored checks only. Never launches any input candidate test.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {root,uniqueDirectory} from './test-support.mjs';
import {writeJSON,readJSON} from './io.mjs';
import {verifyPreparation} from './protection.mjs';
import {inspectProviderSources} from './actual-provider-evidence.mjs';
import {preflightActualComparison} from './actual-preflight.mjs';
import {observeChild} from './legacy/diagnostic-observer.mjs';
if(process.env.NODE_TEST_CONTEXT!==undefined)throw new Error('Invoke authored actual-local.checks standalone; do not clear nested-runner guard');
await test('local source review grounds inferred zero without pretending metadata is an external-call observation',()=>{
 const preparation=verifyPreparation(root);assert.equal(preparation.complete,true,JSON.stringify(preparation.issues));
 const evidence=inspectProviderSources(preparation);assert.equal(evidence.complete,true,JSON.stringify(evidence.issues));assert.equal(evidence.source_files.length,12);assert.equal(evidence.provider_calls_inferred,0);assert.equal(evidence.provider_calls_observed,null);assert.equal(evidence.network_observation_performed,false);
 const directory=uniqueDirectory('authored-provider-source-review');writeJSON(path.join(directory,'result.json'),{status:'passed',evidence_origin:'read_only_source_review',physical_actual_comparison_cells:0,evidence});
});
await test('unreleased local scope blocks actual preflight without consuming the real one-shot reservation',async()=>{
 const claim=path.join(root,'records/actual-comparison-session-v01.claim.json');assert.equal(fs.existsSync(claim),false);
 const result=await preflightActualComparison();assert.equal(result.complete,false);assert.equal(result.clock.complete,false);assert.ok(result.preparation.issues.some(i=>i.code==='ACTUAL_SCOPE_REQUIRED'));assert.equal(fs.existsSync(claim),false);assert.equal(fs.existsSync(path.join(result.directory,'clock-events.jsonl')),false);assert.equal(readJSON(path.join(root,'scope.json')).actual_comparison_authorized,false);
});
await test('two authored local processes compete for exactly one exclusive fixture claim',async()=>{
 const directory=uniqueDirectory('authored-claim-processes'),script=path.join(directory,'claim-child.mjs');
 writeJSON(path.join(directory,'provenance.json'),{evidence_origin:'authored_reservation_fixture',physical_actual_comparison_cells:0,scope:'Only filesystem claim contention; neither child can select or execute product tests.'});
 fs.writeFileSync(script,`import {claimSession} from ${JSON.stringify(pathToFileURL(path.join(root,'observer/comparison-sequence.mjs')).href)};try{console.log(JSON.stringify(claimSession(${JSON.stringify(directory)})));}catch(error){console.error(error.message);process.exitCode=2;}\n`,{flag:'wx'});
 const observations=await Promise.all(['one','two'].map(name=>observeChild({directory:path.join(directory,name),cwd:root,argv:[script]})));
 assert.deepEqual(observations.map(r=>r.exit.code).sort(),[0,2]);const winner=observations.find(r=>r.exit.code===0),claim=readJSON(path.join(directory,'records/actual-comparison-session-v01.claim.json'));assert.equal(claim.observer_pid,winner.child_pid);assert.equal(fs.readdirSync(claim.directory).length,0);assert.equal(fs.existsSync(path.join(root,'records/actual-comparison-session-v01.claim.json')),false);
 writeJSON(path.join(directory,'result.json'),{status:'passed',evidence_origin:'authored_reservation_fixture',physical_actual_comparison_cells:0,observations});
});
