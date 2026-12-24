import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {prepareLocalBundle,createLocalWorkflow} from '../index.mjs';
import {makeReviewRequest,validateReviewResponse,meaningSchema} from '../meaning.mjs';
import {validateModelOutput} from '../vendor/f01/contract.mjs';
import {ArtifactStore} from '../vendor/f01/artifacts.mjs';
import {renderDisplay} from '../vendor/f01/display.mjs';
import {buildHandoffPacket} from '../vendor/f01/handoff.mjs';
import {validatePresentation} from '../vendor/f01/presentation.mjs';
import {development,syntheticReady,jsonBytes,meaningRows,check,hash} from './support.mjs';
const context={slot_id:'LOCAL-STAGE-R1',event_number:1};
const bundle=()=>prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});
function requestFor(p){return makeReviewRequest({inputBytes:jsonBytes(p.input),outputBytes:jsonBytes(p.output),automaticReport:check(validateModelOutput,p),state:p.state},context,bundle());}
const proof=()=>{const root=process.env.F01_STAGE_PROOF_DIR;assert.ok(root,'Explicit retained proof directory required');fs.mkdirSync(root,{recursive:true});return fs.mkdtempSync(path.join(root,'case-'));};
async function run(p,{violation=null,missingMeaning=false,mutateRequest=null}={}){
 const directory=proof(),store=new ArtifactStore(path.join(directory,'product')),records=new ArtifactStore(path.join(directory,'meaning'));
 let fixtureCalls=0,captured=null;
 const workflow=createLocalWorkflow({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay',bundle:bundle(),store,
  model:async args=>{captured=args;fixtureCalls++;return {outputBytes:jsonBytes(p.output),transport:{kind:'local_scripted_fixture',actual_model_calls:0},usage:{input_tokens:0,output_tokens:0,cached_input_tokens:0,total_tokens:0,cost_usd:0}};},
  runtimeProvider:async()=>({runtime:structuredClone(p.input.runtime),mandatory_limits:false,record_ref:'fixture://retained-local-runtime'}),
  deliverySink:async()=>{throw new Error('These local fixtures must not send a question.');},
  validator:async args=>{
   const report=validateModelOutput(args);if(report.automatic.status!=='passed')return report;
   const request=makeReviewRequest({...args,automaticReport:report},context,bundle());if(mutateRequest)mutateRequest(request);
   const requestRef=records.append('request',request),response=meaningRows(request,violation);
   report.review_evidence={request_record:requestRef,response_record:missingMeaning?null:records.append('response',response)};
   if(violation)report.semantic={status:'failed',reviewer:'Synthetic local check, not actual AI',findings:[{id:violation,result:'failed',refs:response.ai_rows[0].source_refs,detail:'Authored stage mismatch for block test.'}]};
   return report;
  }});
 const outcome=await workflow.process(jsonBytes(p.input));
 const receipt={execution_mode:'local_replay',synthetic_model_and_meaning_responses:true,actual_model_calls:0,fixture_adapter_invocations:fixtureCalls,
  original_trial_modified:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,kind:outcome.kind,decision:outcome.state?.effective_status,artifacts:outcome.artifacts};
 fs.writeFileSync(path.join(directory,'local-receipt.json'),JSON.stringify(receipt,null,2)+'\n',{flag:'wx'});return {outcome,workflow,directory,fixtureCalls,captured};
}
test('meaning request uses exact new bytes and shared policy without exposing checker expectations',()=>{
 const p=development(),r=requestFor(p);assert.equal(r.input.contract_version,'F01-CONTRACT-0.4');assert.equal(r.output.unknowns[1].requirement_stage,'later_review');
 assert.equal(r.input_sha256,hash(jsonBytes(p.input)));assert.equal(r.output_sha256,hash(jsonBytes(p.output)));assert.deepEqual(r.current_checkpoint.mandatory_semantics,[]);
 assert.match(r.review_rules.text,/requirement_stage/);assert.match(r.review_rules.text,/M03/);assert.match(r.review_rules.text,/M05/);assert.equal(r.user_final_status,'not_run');
 const response=meaningRows(r);assert.equal(validateReviewResponse(r,response).ai_result,'provisionally_aligned');assert.equal(meaningSchema.properties.ai_rows.items.properties.user_final_status.const,'not_run');
});
test('meaning response points to new stage and reports a mismatch without granting approval',()=>{const r=requestFor(development()),out=meaningRows(r,'M03');const checked=validateReviewResponse(r,out);assert.equal(checked.ai_result,'violation');assert.equal(checked.response.ai_rows[2].output_refs[0],'/unknowns/0/requirement_stage');assert.equal(checked.response.ai_rows[2].user_final_status,'not_run');});
for(const [name,mutate]of [
 ['expanded user approval',r=>{r.ai_rows[0].user_final_status='confirmed';}],
 ['missing stage output pointer',r=>{r.ai_rows[2].output_refs=['/unknowns/999/requirement_stage'];}],
 ['wrong output hash',r=>{r.output_sha256='0'.repeat(64);}],
 ['unknown ninth criterion',r=>{r.ai_rows[0].criterion_id='M09';}],
 ['case-specific expected answer leakage',r=>{r.ai_rows[0].expected_item_ids=['D13-APPROVED'];}],
])test('meaning rejects '+name,()=>{const q=requestFor(development()),r=meaningRows(q);mutate(r);assert.throws(()=>validateReviewResponse(q,r));});
for(const [name,mutate]of [
 ['stale policy',q=>{q.stage_policy.sha256='0'.repeat(64);}],
 ['changed stage object without changed bytes',q=>{q.output.unknowns[0].requirement_stage='later_review';}],
 ['old request version',q=>{q.schema_version='F01-MULTITURN-CONTROLLER-0.1';}],
 ['rewritten rules',q=>{q.review_rules.text+=' weakened rule';}],
 ['visible checker expectations',q=>{q.current_checkpoint.mandatory_semantics=[{item_id:'SECRET-GOLD'}];}],
])test('meaning rejects request with '+name,()=>{const q=requestFor(development());mutate(q);assert.throws(()=>validateReviewResponse(q,meaningRows(q)));});
test('meaning request refuses structurally failed output',()=>{const p=development();p.output.completion[2].unknown_ids=['N002'];assert.throws(()=>requestFor(p),/automatic|structur/i);});
test('local pipeline retains D13-like hold and displays current/later blockers distinctly',async()=>{
 const p=development(),{outcome:o}=await run(p);assert.equal(o.kind,'model_output');assert.equal(o.state.effective_status,'on_hold');assert.equal(o.handoff_packet.eligible,false);
 assert.deepEqual(o.state.accepted_output.unknowns,p.output.unknowns);assert.equal(o.state.accepted_output.completion[2].result,'not_met');assert.equal(o.report.review_status.user_final.status,'not_run');
 assert.match(o.display,/현재 결과 조건/);assert.match(o.display,/후속 검토 준비 조건/);assert.match(o.display,/사용자 최종 확인: 미실시/);assert.equal(o.usage.actual_model_calls,0);
});
test('ready pipeline preserves the later nonblocking task in display and versioned handoff',async()=>{
 const p=syntheticReady(),{outcome:o}=await run(p);assert.equal(o.kind,'model_output');assert.equal(o.state.effective_status,'ready_for_review');assert.equal(o.handoff_packet.eligible,true);
 assert.equal(o.handoff_packet.schema_version,'F01-HANDOFF-0.2');assert.equal(o.handoff_packet.contract_version,'F01-CONTRACT-0.4');assert.deepEqual(o.handoff_packet.verification_tasks,p.output.unknowns);
 assert.match(o.display,/후속 검토 준비 조건/);assert.equal(o.handoff_packet.actual_downstream_execution,false);assert.equal(o.handoff_packet.review_status.user_final.status,'not_run');assert.equal(o.usage.actual_model_calls,0);
});
test('C04 or ready bypass is blocked by real workflow with no adoption or handoff',async()=>{const p=syntheticReady();p.output.unknowns[0].blocking=true;p.output.completion[4].unknown_ids=[];const {outcome:o}=await run(p);assert.equal(o.kind,'control_notice');assert.equal(o.notice.reason_code,'validation_failed');assert.equal(o.state.revision,0);assert.equal(o.handoff_packet.eligible,false);});
test('a stage semantic violation is retained as blocked control notice',async()=>{const {outcome:o}=await run(development(),{violation:'M03'});assert.equal(o.kind,'control_notice');assert.equal(o.notice.reason_code,'validation_failed');assert.equal(o.state.revision,0);assert.equal(o.handoff_packet.eligible,false);});
test('missing meaning evidence cannot authorize ready',async()=>{const {outcome:o}=await run(syntheticReady(),{missingMeaning:true});assert.equal(o.kind,'control_notice');assert.equal(o.state.revision,0);assert.equal(o.handoff_packet.eligible,false);assert.equal(o.modelReport.review_status.ai.status,'unavailable');});
test('workflow cannot accept a valid-looking response bound to stale stage policy',async()=>{const {outcome:o}=await run(syntheticReady(),{mutateRequest:q=>{q.stage_policy.sha256='0'.repeat(64);}});assert.equal(o.kind,'control_notice');assert.equal(o.state.revision,0);assert.equal(o.handoff_packet.eligible,false);});
test('presentation checker rejects a removed stage and old handoff version',async()=>{const {outcome:o}=await run(syntheticReady());const c={state:o.state,report:o.report};const packet=buildHandoffPacket(c);delete packet.verification_tasks[0].requirement_stage;assert.equal(validatePresentation({...c,display:renderDisplay(c),handoffPacket:packet}).status,'failed');const old=buildHandoffPacket(c);old.schema_version='F01-HANDOFF-0.1';assert.equal(validatePresentation({...c,display:renderDisplay(c),handoffPacket:old}).status,'failed');});
test('user pause still prevents any fixture generation in the local workflow',async()=>{const p=syntheticReady();p.input.runtime.control='pause';p.input.runtime.control_refs=[{source_id:'TEST-U01',line_start:1,line_end:1}];const {outcome:o,fixtureCalls}=await run(p);assert.equal(fixtureCalls,0);assert.equal(o.kind,'control_notice');assert.equal(o.notice.reason_code,'user_paused');assert.equal(o.handoff_packet.eligible,false);});
test('local model callback receives the prepared instructions and exact versioned schema',async()=>{
 const p=development(),{captured}=await run(p);assert.equal(typeof captured.instructions,'string','Prepared generation instructions must reach the model capability');
 assert.match(captured.instructions,/F01-REQUIREMENT-STAGE-0.1/);assert.equal(captured.outputSchema.title,'F01-CONTRACT-0.4 output');
 assert.deepEqual(captured.inputBytes,jsonBytes(p.input));assert.equal(captured.generationRequest.live_execution_authority,false);
});
