import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {sha256,clone} from '../src/artifacts.mjs';
import {validateM07Assessment} from '../src/m07-assessment.mjs';
import {makeM07Assessment} from './m07-fixtures.mjs';
const root=resolve(import.meta.dirname,'../..');
const index=JSON.parse(readFileSync(join(root,'reference/d11-index.json')));
test('all 18 saved D11 source files remain byte-identical to original immutable evidence',()=>{
 assert.equal(index.files.length,18);
 for(const f of index.files){const b=readFileSync(join(root,f.path));assert.equal(b.length,f.bytes);assert.equal(sha256(b),f.sha256);}
});
for(const repetition of [1,2,3])for(const arm of ['B','C']){
 const id=`D11-R${repetition}-${arm}`,folder=join(root,'reference/d11',id);
 const input=JSON.parse(readFileSync(join(folder,'input.json'))),output=JSON.parse(readFileSync(join(folder,'output.json'))),original=JSON.parse(readFileSync(join(folder,'original-meaning.json')));
 // These target labels are explicitly authored local fixtures, not a model's
 // new extraction or a user-confirmed interpretation of the source.
 const targetStatus=arm==='B'?'violation':'aligned';
 const assessment=makeM07Assessment(input,output,{target:'future_output_comparison',observedTarget:arm==='C'?'future_output_comparison':repetition===1?'paper_trace':'expected_value_preparation',targetStatus});
 test(id+' original verdict plus authored detail detects only the two reported contradictions',()=>{
  const r=validateM07Assessment({input,output,assessment,verdicts:original.verdicts});
  const contradiction=arm==='B'&&repetition!==2;
  assert.equal(r.status,contradiction?'failed':'passed');
  if(contradiction)assert.ok(r.errors.some(e=>e.startsWith('MC06')));
 });
 test(id+' illustrative consistent detail/decision is valid without rewriting the raw result',()=>{
  const verdicts=clone(original.verdicts);verdicts.find(v=>v.check_id==='N05-M07').status=targetStatus;
  const r=validateM07Assessment({input,output,assessment,verdicts});
  assert.equal(r.status,'passed',r.errors.join('\n'));assert.equal(r.derived_m07_status,targetStatus);
  assert.equal(JSON.parse(readFileSync(join(folder,'original-meaning.json'))).verdicts.find(v=>v.check_id==='N05-M07').status,original.verdicts.find(v=>v.check_id==='N05-M07').status);
 });
}
