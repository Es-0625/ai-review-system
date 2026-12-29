import test from 'node:test';
import assert from 'node:assert/strict';
import {loadMaterials} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/materials.mjs';
import {HOST_INSTRUCTIONS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/host-assessment.mjs';
const material=await loadMaterials();
const frozen=JSON.parse(material.readBytes(material.schedule.dispatches.find(d=>d.dispatch_id==='AC08-R1-meaning').request_path));
test('baseline retains exact AC08 uncertainty in source and output',()=>{
 assert.match(frozen.input.sources.find(s=>s.id==='U101').lines[0].text,/같은 자료/);
 assert.match(frozen.output.summary.background[0].text,/확정할 수 없다/);
});
test('baseline meaning request lacks explicit shared judgment scope policy',()=>{
 assert.equal(frozen.meaning_judgment_policy?.version,'F01-MEANING-JUDGMENT-SCOPE-0.1');
});
test('baseline host lacks shared fact versus evaluator scope rule',()=>{
 assert.ok(HOST_INSTRUCTIONS.includes('F01-MEANING-JUDGMENT-SCOPE-0.1'));
});
test.after(()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
