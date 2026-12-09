import test from 'node:test';import assert from 'node:assert/strict';
import {loadSubject,readJSON,pathDescriptor} from '../v04/contracts.mjs';
import {validateAssessment} from '../v04/validator.mjs';
const ids=['D11-R1-C','D11-R3-B'];
for(const id of ids)test('OT07 canonical derived copy retains raw order but sorts decisions/items/dimensions '+id,()=>{
 const s=loadSubject(id),a=readJSON(pathDescriptor('plan-v04/samples/'+id+'.meaning.json'));
 a.other_review.decisions.reverse();a.uncertainties.reverse();
 const other=a.uncertainties.find(x=>x.dimension==='other');other.items.reverse();other.evidence.reverse();
 for(const item of other.items){item.candidate_ids.reverse();item.evidence.reverse();}
 // Summary retains the original order: same set, merely differently ordered.
 const before=structuredClone(a),r=validateAssessment({...s,assessment:a});
 assert.equal(r.status,'passed',JSON.stringify(r.errors));assert.deepEqual(a,before);
 const normalized=r.assessment;
 assert.deepEqual(normalized.other_review.decisions.map(d=>d.candidate_id),[...a.other_review.decisions.map(d=>d.candidate_id)].sort());
 assert.deepEqual(normalized.uncertainties.map(x=>x.dimension),id.endsWith('-B')?['explicit_future_comparison_proposal','physical_identity','other']:['physical_identity','other']);
 assert.deepEqual(normalized.provisional_summary.uncertainty_dimensions,normalized.uncertainties.map(x=>x.dimension));
 const items=normalized.uncertainties.find(x=>x.dimension==='other').items;
 assert.deepEqual(items.map(i=>i.candidate_ids),items.map(i=>[...i.candidate_ids].sort()).sort((x,y)=>JSON.stringify(x)<JSON.stringify(y)?-1:JSON.stringify(x)>JSON.stringify(y)?1:0));
 const ekeys=normalized.uncertainties.find(x=>x.dimension==='other').evidence.map(e=>JSON.stringify([e.document,e.pointer,e.quote]));
 assert.deepEqual(ekeys,[...ekeys].sort());
 const dupe=structuredClone(a);dupe.provisional_summary.uncertainty_dimensions.push('other');assert.equal(validateAssessment({...s,assessment:dupe}).status,'failed');
 const missing=structuredClone(a);missing.provisional_summary.uncertainty_dimensions=missing.provisional_summary.uncertainty_dimensions.filter(x=>x!=='other');assert.equal(validateAssessment({...s,assessment:missing}).status,'failed');
});
