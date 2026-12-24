import test from 'node:test';import assert from 'node:assert/strict';
import {validateModelOutput} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
import {original,readRef,check} from './support.mjs';
test('desired boundary: a preserved later condition can have no current summary connection',()=>{
 const p=original();p.output=readRef(p.context.prior_example);const r=check(validateModelOutput,p);
 assert.equal(r.automatic.status,'passed',JSON.stringify(r.automatic.checks.filter(c=>c.result==='failed')));
});
