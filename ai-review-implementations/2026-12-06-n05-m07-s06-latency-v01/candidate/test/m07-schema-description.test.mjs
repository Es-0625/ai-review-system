import test from 'node:test';
import assert from 'node:assert/strict';
import {shapeErrors} from '../src/contracts.mjs';

test('string description annotates the state without relaxing enum validation',()=>{
 const schema={enum:['preparation_only','proposed'],description:'The field is explanatory; not execution evidence.'};
 assert.deepEqual(shapeErrors(schema,'preparation_only'),[]);
 assert.match(shapeErrors(schema,'completed').join('\n'),/outside enum/);
});
for(const description of [null,3,{},[]])test('description must be a string: '+JSON.stringify(description),()=>{
 assert.match(shapeErrors({enum:['preparation_only'],description},'preparation_only').join('\n'),/description: expected string/);
});
test('description annotation does not cause unknown schema keywords to be ignored',()=>{
 assert.match(shapeErrors({enum:['preparation_only'],description:'annotation',unsupported_constraint:true},'preparation_only').join('\n'),/unsupported schema keyword unsupported_constraint/);
});

