import test from 'node:test';
import assert from 'node:assert/strict';
import {api,context,replaceExpected} from './m07-routing-v05-fixtures.mjs';
test('v05 fixed source hashes independently reject caller plus audit source-ID relabeling',async()=>{
 const m=await api(),c=replaceExpected(await context('D11-R1-B'),{auditChange:a=>a.source_id='D11-R3-B'});c.source_id='D11-R3-B';
 const r=m.inspectExpected(c);assert.equal(r.status,'failed');assert.ok(r.diagnostics.some(d=>d.code==='EXPECTED_BINDING_MISMATCH'&&d.field==='audit.source_id'));
});
test('v05 source-reviewed R3-C rationale preserves effect group versus distinct validation-success limit',async()=>{
 const c=await context('D11-R3-C'),item=id=>c.expected.items.find(i=>i.candidate_ids.includes(id)),reason=id=>c.audit.decisions.find(d=>d.candidate_id===id).reason;
 assert.deepEqual(item('OC-0013').candidate_ids,['OC-0013','OC-0032']);assert.deepEqual(item('OC-0035').candidate_ids,['OC-0035']);
 // This checks this explicitly source-reviewed audit correction, not a general
 // natural-language classifier or a claim that reason semantics are automated.
 assert.doesNotMatch(reason('OC-0013'),/OC-0035/);assert.doesNotMatch(reason('OC-0032'),/OC-0035/);assert.match(reason('OC-0035'),/성공/);assert.match(reason('OC-0035'),/별도/);assert.doesNotMatch(reason('OC-0035'),/기존 묶음/);
});
