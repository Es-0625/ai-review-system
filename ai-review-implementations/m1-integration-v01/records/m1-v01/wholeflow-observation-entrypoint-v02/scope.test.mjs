import test from 'node:test';import assert from 'node:assert/strict';import {scopeScenario} from './scope-harness.mjs';
test('unchanged real parent then child scope readers preserve all confirmation limits',async()=>{const r=await scopeScenario('complete');assert.equal(r.error,null);assert.equal(r.value.parent.status,'passed');assert.equal(r.value.M1_complete,false);assert.equal(r.value.approval_expanded,false);});
test('real scope reader rejects missing checker case evidence',async()=>{const r=await scopeScenario('missing-checker');assert.match(r.error.message,/Unbound sealed read/);});
test('real scope reader rejects missing P03 continuity',async()=>{const r=await scopeScenario('missing-continuity');assert.match(r.error.message,/Unbound sealed read/);});
test('real scope reader rejects expanded approval bytes',async()=>{const r=await scopeScenario('expanded-approval');assert.match(r.error.message,/hash changed/);});
test('real scope reader rejects fake fixed plan',async()=>{const r=await scopeScenario('fake-derived-plan');assert.match(r.error.message,/hash changed/);});
test('child cannot bypass a changed original parent P02 continuity',async()=>{const r=await scopeScenario('parent-change');assert.match(r.error.message,/hash changed/);});
