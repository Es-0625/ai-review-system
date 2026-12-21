import assert from 'node:assert/strict';
import {routingRequest,acceptRouting,questionsSha256} from './reply-ledger.mjs';

export function createF01ReplyBridge({readArtifact,readPath,strictParse}){
 function load({outcomeRef,ledger,supplied_answer_ids,roots}){
  const past=strictParse(readArtifact(outcomeRef,{roots}));
  assert.equal(past.kind,'model_output');assert.equal(past.state.effective_status,'waiting_user');
  assert.equal(past.report.automatic.status,'passed');assert.equal(past.report.adoption.accepted,true);
  for(const [field,key] of [['input','input'],['output','output'],['report','modelReport'],['state','state']]){
   assert.deepEqual(past[field],strictParse(readArtifact(past.artifacts[key],{roots})),'Saved F01 '+field+' differs');
  }
  assert.deepEqual(past.state.accepted_output,past.output);
  const supplied=supplied_answer_ids.map(id=>{const a=ledger.answer_ledger.find(a=>a.answer_id===id);assert.ok(a,'Unknown supplied answer');return a.source;});
  assert.deepEqual(past.input.sources,[...ledger.initial_sources,...supplied],'Different initial request, answer order or unarrived source');
  const receipts=[];
  for(const q of past.output.questions){
   const logs=past.state.question_log.filter(x=>x.id===q.id&&x.delivery==='sent'&&x.answer_refs.length===0);
   assert.equal(logs.length,1);assert.equal(logs[0].text,q.text);
   const rows=past.state.delivery_records.filter(x=>x.question_id===q.id&&x.turn_id===past.input.turn_id&&x.status==='sent');
   assert.equal(rows.length,1);const row=rows[0];
   assert.equal(row.text,q.text);assert.deepEqual(row.options,q.options);assert.equal(row.recommendation,q.recommendation);
   const {record_ref,...content}=row;const raw=readPath(record_ref,{roots});assert.deepEqual(strictParse(raw.bytes),content,'Actual receipt differs from state');
   assert.ok(past.report.delivery.some(x=>x.question_id===q.id&&x.status==='sent'&&x.record_ref===record_ref));receipts.push(raw.descriptor);
  }
  const turn={turn_id:past.input.turn_id,output_sha256:past.artifacts.output.sha256,questions:structuredClone(past.output.questions),
   delivery:{status:'sent',receipt_ref:outcomeRef.record_ref,questions_sha256:questionsSha256(past.output.questions),receipt_artifacts:receipts}};
  return {past,turn};
 }
 function prepare(args){const {turn}=load(args);return routingRequest({ledger:args.ledger,supplied_answer_ids:args.supplied_answer_ids,turn});}
 function connect(args){
  const {past,turn}=load(args);
  const admitted=acceptRouting({ledger:args.ledger,supplied_answer_ids:args.supplied_answer_ids,turn,routing:args.routing,response:args.response});
  if(admitted.action!=='deliver_known_answers')return {delivery:admitted,input:null,new_model_call_allowed:false};
  assert.ok(typeof args.nextTurnId==='string'&&args.nextTurnId.trim()&&!past.state.used_turn_ids.includes(args.nextTurnId));
  assert.ok(args.runtime&&typeof args.runtime==='object','Trusted current runtime is required');
  const refsFor=id=>{
   const row=args.response.assignments.find(a=>a.question_id===id);
   if(row?.relation!=='direct')return [];
   return row.answer_ids.flatMap(id=>args.ledger.answer_ledger.find(a=>a.answer_id===id).source.lines.map(line=>({source_id:args.ledger.answer_ledger.find(a=>a.answer_id===id).source.id,line_start:line.n,line_end:line.n})));
  };
  const input={contract_version:past.input.contract_version,request_id:past.input.request_id,turn_id:args.nextTurnId,base_revision:past.state.revision,
   event:{kind:'user_reply',source_ids:admitted.new_sources.map(s=>s.id),reply_to:[...admitted.reply_to]},
   sources:[...structuredClone(past.input.sources),...structuredClone(admitted.new_sources)],
   previous:{revision:past.state.revision,effective_status:past.state.effective_status,accepted_output:structuredClone(past.state.accepted_output)},
   question_log:past.state.question_log.map(q=>({...structuredClone(q),answer_refs:[...structuredClone(q.answer_refs),...refsFor(q.id)]})),
   runtime:structuredClone(args.runtime)};
  // This is a prepared input only; F01 rechecks current state, permissions and control on process().
  return {delivery:admitted,input,new_model_call_allowed:false,requires_current_f01_gate:true};
 }
 return {prepare,connect};
}
