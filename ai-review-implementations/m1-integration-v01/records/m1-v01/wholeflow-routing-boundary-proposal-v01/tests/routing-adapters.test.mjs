import test from 'node:test';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {fixture,implementation,tempProof,ArtifactStore,jsonBytes,readArtifact,readPath,strictParse,check,question,unit,quote} from './routing-support.mjs';
const {createF01ReplyBridge}=await implementation('f01-reply.mjs','../../wholeflow-chain-proposal-v01/reply-bridge.mjs');
const {prepareBaselineReply,connectBaselineReply}=await implementation('baseline-reply.mjs','../../wholeflow-baseline-workflow-proposal-v11/reply.mjs');

// Only immutable authored local receipts/states are used. No model or product workflow is executed.
function savedF01(compound=false){
 const f=fixture(compound?{questions:[question('Q1','누구와 공유하고 어떤 자료를 전달하나요?')]}:{}),dir=tempProof('f01-adapter'),store=new ArtifactStore(join(dir,'artifacts'));
 const input={contract_version:'F01-LOCAL-FIXTURE',request_id:'LOCAL-REQ',turn_id:'LOCAL-T1',sources:structuredClone(f.args.ledger.initial_sources)};
 const output={questions:structuredClone(f.args.turn.questions)};
 const receipts=output.questions.map(q=>{const row={question_id:q.id,turn_id:input.turn_id,status:'sent',text:q.text,options:q.options,recommendation:q.recommendation};return {...row,record_ref:store.append('local-delivery',row).record_ref};});
 const state={effective_status:'waiting_user',accepted_output:output,revision:1,used_turn_ids:[input.turn_id],question_log:output.questions.map(q=>({id:q.id,text:q.text,delivery:'sent',answer_refs:[]})),delivery_records:receipts};
 const report={automatic:{status:'passed'},adoption:{accepted:true},delivery:receipts.map(r=>({question_id:r.question_id,status:r.status,record_ref:r.record_ref}))};
 const artifacts={input:store.append('local-input',input),output:store.append('local-output',output),state:store.append('local-state',state),modelReport:store.append('local-report',report)};
 const outcomeRef=store.append('local-outcome',{kind:'model_output',input,output,state,report,artifacts});
 const args={outcomeRef,ledger:f.args.ledger,supplied_answer_ids:[],roots:[dir]},bridge=createF01ReplyBridge({readArtifact,readPath,strictParse});
 const routing=bridge.prepare(args);f.args.routing=routing;f.args.turn=routing.request.turn;f.response.request_sha256=routing.request_sha256;
 const response=check(f).routing_response;
 return {f,args,bridge,routing,response,dir,store,state,connect:extra=>bridge.connect({...args,routing,response,nextTurnId:'LOCAL-T2',runtime:{local_fixture:true},...extra})};
}
function savedBaseline(compound=false){
 const f=fixture(compound?{questions:[question('Q1','누구와 공유하고 어떤 자료를 전달하나요?')]}:{}),dir=tempProof('baseline-adapter'),store=new ArtifactStore(join(dir,'artifacts'));
 const input={schema_version:'M1-BASELINE-INPUT-0.1',request_id:'LOCAL-REQ',turn_id:'LOCAL-T1',sources:structuredClone(f.args.ledger.initial_sources),operating_context:{budget_mode:'record_only'}};
 const output={status:'clarifying',questions:structuredClone(f.args.turn.questions)};
 const input_ref=store.append('local-input',input),raw_output_ref=store.append('local-output',output);
 const check_ref=store.append('local-check',{status:'passed',input_sha256:input_ref.sha256,output_sha256:raw_output_ref.sha256,output,rows:Array.from({length:6},(_,i)=>({check_id:'M1-B0'+(i+1),status:'passed'}))});
 const delivery_ref=store.append('local-delivery',{kind:'evaluation_question_delivery',status:'sent',request_id:input.request_id,turn_id:input.turn_id,input_sha256:input_ref.sha256,output_sha256:raw_output_ref.sha256,questions:output.questions,actual_user_delivery:false});
 const value={schema_version:'M1-BASELINE-OUTCOME-0.3',accepted:true,history_refs:[],input_ref,raw_output_ref,check_ref,report_ref:store.append('local-report',{authored_local:true}),render_check_ref:store.append('local-render-check',{status:'passed'}),transport_ref:store.append('local-transport',{actual_model_calls:0,authored_local:true}),control_refs:[],user_final:'not_run',semantic_accuracy:'not_evaluated',execution_mode:'simulation',semantic_review:{required:false,ai_status:'not_run',artifact:null},delivery_ref,delivered_question_ids:output.questions.map(q=>q.id),state:'waiting_user'};
 const outcomeRef=store.append('local-outcome',value),args={outcomeRef,historyRefs:[outcomeRef],ledger:f.args.ledger,supplied_answer_ids:[],roots:[dir]};
 const routing=prepareBaselineReply(args);f.args.routing=routing;f.args.turn=routing.request.turn;f.response.request_sha256=routing.request_sha256;
 const response=check(f).routing_response;
 return {f,args,routing,response,dir,store,delivery_ref,connect:extra=>connectBaselineReply({...args,routing,response,nextTurnId:'LOCAL-T2',store,...extra})};
}
for(const [label,setup] of [['F01',savedF01],['baseline',savedBaseline]]){
 test(label+' new adapter connects unchanged source once and leaves product readiness to the original gate',()=>{
  const f=setup(),r=f.connect();assert.deepEqual(r.input.sources,[...f.args.ledger.initial_sources,f.args.ledger.answer_ledger[0].source]);assert.deepEqual(r.delivery.new_answer_ids,['A1']);assert.equal(r.delivery.schema_version,'M1-ANSWER-DELIVERY-0.2');assert.equal(r.delivery.product_state_override,null);assert.equal(r.new_model_call_allowed,false);
  assert.equal(label==='F01'?r.requires_current_f01_gate:r.requires_current_gate,true);assert.ok(!JSON.stringify(r.input.sources).includes('response_status'));
 });
 test(label+' adapter rejects old schema, altered source, and undecided review before connection',()=>{
  const f=setup();assert.throws(()=>f.connect({response:{...f.response,schema_version:'M1-ANSWER-ROUTING-RESPONSE-0.1'}}));
  const g=setup();g.response.assignments[0].ai_result='undetermined';assert.throws(()=>g.connect());
  const h=setup();h.args.ledger.answer_ledger[0].source.lines[0].text='Altered source';assert.throws(()=>h.connect());
 });
 test(label+' adapter preserves unresolved inability without creating ready state or new answer text',()=>{
  const f=setup();f.f.response.assignments[0].units[0].response_status='explicit_unable_now';f.f.response.assignments[0].all_decisions_resolved=false;
  const response=check(f.f).routing_response,r=f.connect({response});assert.deepEqual(r.delivery.unresolved_unit_ids,['Q1/U01']);assert.deepEqual(r.input.sources.at(-1),f.args.ledger.answer_ledger[0].source);assert.equal(r.delivery.product_state_override,null);
 });
 test(label+' adapter rejects actual delivery receipt mutation',()=>{
  const f=setup(),path=label==='F01'?f.state.delivery_records[0].record_ref:f.delivery_ref.record_ref;writeFileSync(path,jsonBytes({status:'sent',questions:[]}));assert.throws(()=>f.connect());
 });
 test(label+' T03 partial response adapter delivers original once and retains unresolved/unanswered units',()=>{
  const f=setup(true),q=f.f.args.turn.questions[0],row=f.f.row;
  row.units=[unit(q,1,'누구와 공유하고','explicit_unable_now',{evidence_quotes:row.source_quotes}),unit(q,2,'어떤 자료를 전달하나요?','not_addressed')];row.coverage='partial';row.all_decisions_resolved=false;
  const response=check(f.f).routing_response,r=f.connect({response});assert.deepEqual(r.delivery.new_answer_ids,['A1']);assert.deepEqual(r.delivery.unanswered_unit_ids,['Q1/U02']);assert.deepEqual(r.delivery.unresolved_unit_ids,['Q1/U01','Q1/U02']);
  assert.deepEqual(r.input.sources.at(-1),f.args.ledger.answer_ledger[0].source);assert.equal(r.delivery.product_state_override,null);
 });
 test(label+' unavailable response stops without a synthesized user event',()=>{
  const f=setup(),row=f.f.row;Object.assign(row,{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'none',all_decisions_resolved:false});Object.assign(row.units[0],{response_status:'not_addressed',evidence_quotes:[]});
  const r=f.connect({response:check(f.f).routing_response});assert.equal(r.input,null);assert.equal(r.new_model_call_allowed,false);assert.deepEqual(r.delivery.new_sources,[]);
 });
}
