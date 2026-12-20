import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareScenario} from '../wholeflow-observation-entrypoint-v02/prepare-harness.mjs';
test('old actual preparation must bind independent failure policy',async()=>{
 const r=await prepareScenario('complete');
 assert.equal(r.error,null);
 assert.ok(r.plan.independent_failure_policy,'Actual preparation lacks the independent-failure policy binding');
});
