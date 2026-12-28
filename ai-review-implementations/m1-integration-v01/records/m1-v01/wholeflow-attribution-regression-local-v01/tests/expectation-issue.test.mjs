import test from 'node:test';import assert from 'node:assert/strict';
import {runRegression} from '../index.mjs';import {options,syntheticFactory,bytes,wire,assessment,read,MATERIALS} from './fixtures.mjs';import path from 'node:path';
test('expectation concern preserves original mismatch and fixed expectation and holds',async()=>{
 const before=read(path.join(MATERIALS,'checker-expectations.json'));let assessments=0;
 const transportFactory=syntheticFactory({mutateResponse:(c,q,r)=>{const v=JSON.parse(r.rawBytes);v.ai_rows.find(r=>r.criterion_id==='M06').ai_result='provisionally_aligned';r.rawBytes=bytes(v);r.wire=wire(c.identity,r.rawBytes);return r;}});
 const r=await runRegression(options('expectation-issue',{transportFactory,assess:q=>{assessments++;const a=assessment(q);a.expectation_issue_pending={status:'pending',public_reason:'Synthetic concern only: preserve the original criterion for later review.',source_refs:[{source_id:'U101',line_start:1,line_end:1}],output_refs:['/summary/background/0/text']};return a;}}));
 assert.equal(assessments,1);assert.equal(r.status,'held');assert.equal(r.rows[0].comparison.expected_M06,'violation');assert.equal(r.rows[0].comparison.label_match,false);assert.equal(r.rows[0].raw_meaning_rows.find(x=>x.criterion_id==='M06').ai_result,'provisionally_aligned');assert.equal(r.rows[0].expectation_issue_pending.status,'pending');assert.equal(r.stop.code,'EXPECTATION_ISSUE_PENDING');assert.equal(r.accounting.simulated_dispatch_count,1);assert.deepEqual(read(path.join(MATERIALS,'checker-expectations.json')),before);
});
