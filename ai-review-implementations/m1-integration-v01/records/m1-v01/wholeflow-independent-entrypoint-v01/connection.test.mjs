import test from 'node:test';import assert from 'node:assert/strict';import path from 'node:path';import fs from 'node:fs';
import {prepareScenario} from './prepare-harness.mjs';import {executeScenario} from './orchestration-harness.mjs';
import {R,here,world,reportFixture,json} from './test-support.mjs';
test('new preparation binds failure policy to both plan and permission and fresh target',async()=>{
 const r=await prepareScenario('complete');assert.equal(r.error,null,JSON.stringify(r.error));assert.ok(r.plan.independent_failure_policy);assert.equal(r.coordinates.provenance.independent_failure_policy.sha256,r.plan.independent_failure_policy.sha256);assert.match(r.coordinates.args.directory,/wholeflow-independent-actual-v01/);assert.ok(r.calls.includes('failure-policy'));assert.ok(r.calls.includes('authorization'));
});
test('local-only authorization cannot prepare live execution',async()=>{const r=await prepareScenario('authorization-refusal');assert.match(r.error.message,/authorization/);assert.equal(r.writes.length,0);assert.equal(r.calls.includes('runtime-selection'),false);});
test('failure policy refusal prevents actual prepare coordinates',async()=>{const r=await prepareScenario('failure-policy-refusal');assert.match(r.error.message,/Independent failure policy refused/);assert.equal(r.coordinates,null);});
test('failure policy refusal precedes environment and dispatch',async()=>{const r=await executeScenario('failure-policy-refusal');assert.match(r.error.message,/Independent failure policy refused/);assert.equal(r.calls.includes('environment'),false);assert.equal(r.writes.length,0);});
test('future authorization is reread by execute before environment',async()=>{const r=await executeScenario('authorization-refusal');assert.match(r.error.message,/authorization/);assert.equal(r.calls.includes('environment'),false);assert.equal(r.writes.length,0);});
test('final helper rejects missing independent policy in a complete old report',async()=>{
 const w=world(),f=reportFixture(w,'complete');delete f.reportValue.independent_failure_policy;f.refresh();const m=await w.load(path.join(here,'final-report.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));assert.throws(()=>m.inspectFinalReport({args:f.args,evaluation:f.evaluation,saved:f.report}),/failure policy/i);
});
test('final helper rejects historical scheduling presented as current authority',async()=>{
 const w=world(),f=reportFixture(w,'complete');f.reportValue.rows[0].execution_continuation.current_execution_authority=true;f.refresh();const m=await w.load(path.join(here,'final-report.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));assert.throws(()=>m.inspectFinalReport({args:f.args,evaluation:f.evaluation,saved:f.report}),/authority/i);
});
test('environment stage imports new inspection worker and keeps probe-only runtime boundary',()=>{
 const s=fs.readFileSync(path.join(here,'environment.mjs'),'utf8');assert.match(s,/from '\.\.\/wholeflow-independent-failure-v01\/inspection-worker.mjs'/);assert.match(s,/probeOnly:true/);assert.doesNotMatch(s,/wholeflow-observation-wiring-v02\/inspection-worker/);
});
