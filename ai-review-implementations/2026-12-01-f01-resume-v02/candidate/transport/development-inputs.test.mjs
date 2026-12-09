import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {initialInput,replyInput} from './development-inputs.mjs';
const cases=JSON.parse(readFileSync(new URL('../basis/n01-evaluation-v02/development-cases.json',import.meta.url),'utf8')).cases;
test('model initial input excludes oracle/future answers and contains only original current sources',()=>{
 const c=cases.find(c=>c.case_id==='D02'),i=initialInput(c);
 assert.equal(Object.keys(i).length,9);assert.deepEqual(i.sources,c.initial_sources);
 assert.ok(!JSON.stringify(i).includes(c.answer_ledger[0].text));
 for(const k of ['mandatory_semantics','forbidden_semantics','checkpoints','answer_ledger'])assert.ok(!(k in i));
});
test('ledger reply requires an actually delivered open question, keeps accepted output unchanged',()=>{
 const c=cases.find(c=>c.case_id==='D02'),i=initialInput(c);
 const state={revision:1,effective_status:'waiting_user',accepted_output:{decision:{status:'clarifying'}},question_log:[{id:'Q01',unknown_ids:['N01'],text:'어떤 업무인가요?',delivery:'sent',answer_refs:[]}]};
 const r=replyInput(i,state,c.answer_ledger[0],['Q01']);
 assert.deepEqual(r.previous.accepted_output,state.accepted_output);assert.equal(r.sources.at(-1).lines[0].text,c.answer_ledger[0].text);
 assert.equal(r.question_log[0].answer_refs[0].source_id,r.sources.at(-1).id);assert.deepEqual(state.question_log[0].answer_refs,[]);
 assert.throws(()=>replyInput(i,{...state,question_log:[{...state.question_log[0],delivery:'not_sent'}]},c.answer_ledger[0],['Q01']),/delivered/);
});
