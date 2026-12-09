import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {SCHEMA} from '../src/contracts.mjs';
import {MEANING_PROTOCOL,meaningOutputSchema} from '../src/meaning-protocol.mjs';
const root=resolve(import.meta.dirname,'../..'),read=p=>readFileSync(join(root,p),'utf8');
test('active evaluation schema is exactly derived from current contract and plan protocol',()=>{
 assert.deepEqual(JSON.parse(read('plan/prompts/meaning-output-schema.json')),meaningOutputSchema());
 assert.deepEqual(JSON.parse(read('plan/evaluation-manifest.json')).meaning_protocol,MEANING_PROTOCOL);
 assert.equal(SCHEMA.definitions.SemanticRecordV02.properties.rubric_version.const,MEANING_PROTOCOL.rubric);
});
test('first-action common amendment is identical in product, candidate, and shared baseline obligations',()=>{
 const marker='[N05-M07-REVIEW-AMENDMENT-0.1]';
 const values=['candidate/prompts/review.txt','plan/prompts/candidate-review.txt','plan/prompts/shared-mandatory-rules.txt'].map(p=>read(p).split(marker)[1]?.trim());
 assert.ok(values[0]);assert.equal(values[0],values[1]);assert.equal(values[1],values[2]);
});
test('twelve oracle amendments preserve prior classifications, dispositions, action kinds, and user-unconfirmed status',()=>{
 const prep=JSON.parse(read('records/preparation.json'));
 for(let i=1;i<=12;i++){
  const rel='plan/oracles/D'+String(i).padStart(2,'0')+'.expected.json';const old=JSON.parse(readFileSync(join(prep.source,rel))),current=JSON.parse(read(rel));
  for(const key of Object.keys(old))assert.deepEqual(current[key],old[key],rel+' '+key);
  assert.equal(current.m07_requirement.status,'development_proposal_not_user_confirmed');
  assert.ok(current.m07_requirement.source_basis.length);
 }
});
