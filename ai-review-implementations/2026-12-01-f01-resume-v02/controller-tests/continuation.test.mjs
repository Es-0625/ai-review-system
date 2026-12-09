import test from 'node:test';
import assert from 'node:assert/strict';
import { ArtifactStore } from '../candidate/src/artifacts.mjs';
import { createWorkflow } from '../candidate/src/workflow.mjs';
import { parseArgs } from '../controller/live.mjs';
import { directory, runtime } from './fixtures.mjs';
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { root, options, bytes, clone, syntheticOutput, aligned } from './fixtures.mjs';
import { runMultiturn } from '../controller/session.mjs';
import { sourceFixture, rewrite } from './continuation-fixtures.mjs';
const api=await import('../controller/continuation.mjs').catch(e=>e.code==='ERR_MODULE_NOT_FOUND'?{}:Promise.reject(e));
const load=async fixture=>{assert.equal(typeof api.loadContinuation,'function','Pinned continuation validation must be connected');return api.loadContinuation({rootDirectory:root,...fixture});};
let shared;const source=()=>shared??=sourceFixture('shared');

test('workflow rejects an arbitrary JSON checkpoint instead of silently ignoring it', async()=>{
  const store=new ArtifactStore(await directory('forged-checkpoint'));
  assert.throws(()=>createWorkflow({store,model:async()=>{throw new Error('must not call');},runtimeProvider:async()=>({runtime:runtime()}),checkpoint:{state:{request_id:'forged',revision:2}}}),/checkpoint|capability/i);
});
test('live command accepts an explicit resume record with the usual execution prerequisites',()=>{
  const args=['--execute','--run-dir','run','--freeze-record','freeze','--preflight-record','preflight','--environment-record','environment','--resume-record','resume'];
  assert.ok(parseArgs(args)['--resume-record'].endsWith('resume'));
  assert.throws(()=>parseArgs([...args,'--resume-record','second']),/duplicate|Invalid/);
});
test('continuation inherits exactly eleven outputs and runs the remaining fixed 55/12 schedule',async()=>{
  const fixture=await source();const before=await readFile(fixture.manifestPath);const calls=[],reviews=[];
  const continuation=await load(fixture);
  const summary=await runMultiturn(await options('resume-all',{selection:null,continuation,model:async args=>{calls.push([args.slot.slot_id,clone(args.input)]);return {outputBytes:await syntheticOutput(args.input,args.slot),transport:{kind:'synthetic_resume',actual_model_calls:0}};},review:async request=>{reviews.push([request.slot_id,request.event_number,request.phase]);return aligned(request);}}));
  assert.equal(summary.totals.conversations,33);assert.equal(summary.checkpoints.model.planned,66);assert.equal(summary.checkpoints.control.planned,12);
  assert.equal(summary.totals.provisionally_aligned,33);assert.equal(calls.length,55);assert.equal(summary.usage.adapter_invocations,55);
  assert.equal(summary.continuation.inherited_model_outputs,11);assert.equal(summary.continuation.original_transport_failures,1);assert.deepEqual(summary.continuation.this_run_planned,{model:55,control:12});
  assert.ok(summary.results.slice(0,4).every(r=>r.provenance==='inherited'&&r.events.every(e=>e.this_run.new_model_calls===0&&e.this_run.new_deliveries===0&&e.new_model_calls===1)));
  const event=summary.results[4].events[2];assert.equal(event.prior_attempts.length,1);assert.equal(event.attempt_id,'A02');assert.equal(event.new_model_calls,1);
  assert.deepEqual(calls[0][1],{...JSON.parse(await readFile(fixture.summary.results[4].events[2].input_ref)),turn_id:'T003-A02'});
  assert.equal(reviews.filter(r=>r[0]==='MT02-R2'&&r[1]===3&&r[2]==='routing').length,0);
  assert.deepEqual(await readFile(fixture.manifestPath),before);
  await assert.rejects(runMultiturn(await options('reuse-continuation',{selection:null,continuation})),/consum|one.use/i);
});
test('a second no-output failure invokes the remaining checkpoint once and retains the rest not_run',async()=>{
  const continuation=await load(await source());let calls=0;
  const summary=await runMultiturn(await options('resume-fails',{selection:null,continuation,model:async()=>{calls++;throw new Error('new local failure');}}));
  assert.equal(calls,1);assert.equal(summary.stop_reason,'transport_failure');assert.equal(summary.checkpoints.model.observed,11);assert.equal(summary.results[5].status,'not_run');
  assert.equal(summary.results[4].events[2].prior_attempts[0].new_model_calls,1);assert.equal(summary.automatic_retries,0);
});
test('restored workflow retains failure and accepted state, permits only exact pending input once',async()=>{
  const continuation=await load(await source());const data=api.consumeContinuation(continuation);
  const store=new ArtifactStore(await directory('checkpoint-direct'));let calls=0;
  const workflow=createWorkflow({store,checkpoint:data.checkpoint,model:async()=>{calls++;throw new Error('local failure');},runtimeProvider:async()=>({runtime:runtime(),mandatory_limits:false,record_ref:'synthetic'})});
  const input=JSON.parse(data.pendingInputBytes);const state=workflow.getState(input.request_id);
  assert.equal(state.revision,2);assert.equal(state.accepted_output.turn_id,'T002');assert.ok(state.used_turn_ids.includes('T003'));
  assert.equal(state.pending_block.kind,'execution_failure');assert.equal(state.source_history.at(-1).id,'U02');assert.equal(state.question_log.at(-1).answer_refs.length,0);
  assert.throws(()=>createWorkflow({store,checkpoint:data.checkpoint,model:async()=>{},runtimeProvider:async()=>({runtime:runtime()})}),/consum|one.use/i);
  const changed={...input,turn_id:'DIFFERENT'};await assert.rejects(workflow.process(bytes(changed)),/input|bound|continuation/i);assert.equal(calls,0);
  const noInput={...input,turn_id:'NO-INPUT',event:{kind:'no_new_input',source_ids:[],reply_to:[]},sources:state.source_history,question_log:state.question_log};
  const held=await workflow.process(bytes(noInput));assert.equal(held.kind,'execution_failure');assert.equal(held.reused_failure,true);assert.equal(calls,0);
  const result=await workflow.process(data.pendingInputBytes);assert.equal(result.kind,'execution_failure');assert.equal(calls,1);
  await assert.rejects(workflow.process(data.pendingInputBytes),/consum|attempt|already/i);assert.equal(calls,1);
});
for(const control of ['pause','revoke'])test(`current runtime ${control} blocks the restored attempt before model`,async()=>{
  const data=api.consumeContinuation(await load(await source()));let calls=0;const input=JSON.parse(data.pendingInputBytes);
  const rt=runtime();const controlSource={id:'CONTROL',kind:'user_message',synthetic:true,locator:'synthetic:control',lines:[{n:1,text:'pause'}]};
  if(control==='pause'){rt.control='pause';rt.control_refs=[{source_id:'CONTROL',line_start:1,line_end:1}];}else rt.authorization.clarify=false;
  const workflow=createWorkflow({store:new ArtifactStore(await directory('gate-'+control)),checkpoint:data.checkpoint,model:async()=>{calls++;},runtimeProvider:async()=>({runtime:rt,mandatory_limits:false,control_sources:[controlSource],record_ref:'local'})});
  const result=await workflow.process(data.pendingInputBytes);assert.equal(calls,0);assert.equal(result.notice.reason_code,control==='pause'?'user_paused':'input_incomplete');assert.ok(result.state.used_turn_ids.includes('T003'));
});
for(const problem of ['manifest-pin','source-hash','duplicate-path','path-escape','review','delivery','plan','paused','cancelled','partial-output','semantic-failed','automatic-failed','orphan-attempt','orphan-failure','orphan-output'])test(`continuation rejects ${problem} without a model invocation`,async()=>{
  const fixture=await sourceFixture(problem,async f=>{
    const failed=f.summary.results[4].events[2],accepted=f.summary.results[4].events[1];
    if(problem==='review')await rewrite(accepted.review_response_ref,r=>r.ai_rows[0].ai_result='undetermined');
    if(problem==='delivery'){const r=JSON.parse(await readFile(accepted.result_ref));await rewrite(r.state.delivery_records.at(-1).record_ref,d=>d.status='not_sent');}
    if(problem==='plan')await rewrite(path.join(f.sourceRoot,'data/multiturn-plan.json'),p=>p.cases[0].answer_ledger[0].source.lines[0].text+='changed');
    if(['paused','cancelled','partial-output'].includes(problem))await rewrite(failed.result_ref,r=>{if(problem==='partial-output')r.executionFailure.raw_output_record_ref=r.artifacts.input.record_ref;else r.state.control=problem==='paused'?'pause':'cancel';});
    if(['semantic-failed','automatic-failed'].includes(problem))await rewrite(accepted.result_ref,r=>{if(problem==='semantic-failed')r.report.semantic.status='failed';else r.report.automatic.status='failed';});
    if(problem.startsWith('orphan-')){const suffix={'orphan-attempt':'model-invocation.json','orphan-failure':'execution-failure.json','orphan-output':'partial-output.txt'}[problem];await writeFile(path.join(path.dirname(failed.result_ref),'events','999999-'+suffix),bytes({synthetic_unreferenced_evidence:true}),{flag:'wx'});}
  });
  if(problem==='manifest-pin')fixture.expectedResumeRecordSha256='0'.repeat(64);
  if(problem==='source-hash')await writeFile(path.join(fixture.sourceRoot,'basis/semantic-review-rules-v05.raw.txt'),'tampered');
  if(['duplicate-path','path-escape'].includes(problem)){
    const manifest=clone(fixture.manifest);manifest.files.push(problem==='duplicate-path'?clone(manifest.files[0]):{path:'../outside',sha256:'0'.repeat(64),bytes:0});
    await writeFile(fixture.manifestPath,bytes(manifest));
    const {sha256}=await import('../candidate/src/artifacts.mjs');fixture.authorization.source_manifest_sha256=sha256(bytes(manifest));await writeFile(fixture.resumeRecordPath,bytes(fixture.authorization));fixture.expectedResumeRecordSha256=sha256(bytes(fixture.authorization));
  }
  await assert.rejects(load(fixture));
});
