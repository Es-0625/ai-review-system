import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, writeFile, access } from 'node:fs/promises';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { ArtifactStore,sha256 } from '../candidate/src/artifacts.mjs';
import { createWorkflow } from '../candidate/src/workflow.mjs';
import { loadContinuation,consumeContinuation } from '../controller/continuation.mjs';
import { runMultiturn } from '../controller/session.mjs';
import { root,options,bytes,directory,runtime,aligned } from './fixtures.mjs';
import { chainFixture,authorize,syntheticResponse,copyFrozenInputs,pin } from './resume-v02-fixtures.mjs';
const load=f=>loadContinuation({rootDirectory:root,...f});
let shared;const source=()=>shared??=chainFixture('v02-shared');

test('automatic rejection has no AI review and persisted report, display and batch agree',async()=>{
  let reviews=0;
  const summary=await runMultiturn(await options('ai-not-run',{review:async request=>{reviews++;return aligned(request);},model:async({input,slot})=>{
    const out=JSON.parse(await syntheticResponse(input,slot));out.summary.goal[0].basis='_explicit';return {outputBytes:bytes(out)};
  }}));
  const event=summary.results[0].events[0],actual=JSON.parse(await readFile(event.result_ref));
  assert.equal(reviews,0);assert.equal(summary.review_requests,0);assert.equal(event.ai_semantic,'not_run');
  assert.equal((actual.modelReport??actual.report).review_status.ai.status,event.ai_semantic);
  assert.match(actual.display,/AI 잠정 대조: 미실시/);assert.equal(event.user_final_semantic,'not_run');
});
for(const kind of ['undetermined','invalid','missing'])test(`review aggregate uses bound evidence for ${kind} response`,async()=>{
  const summary=await runMultiturn(await options('ai-'+kind,{review:async request=>{
    if(kind==='missing')throw new Error('Synthetic absent response');
    const response=aligned(request);if(kind==='invalid')response.output_sha256='0'.repeat(64);else response.ai_rows[0].ai_result='undetermined';return response;
  }}));
  const event=summary.results[0].events[0],actual=JSON.parse(await readFile(event.result_ref));
  assert.equal(event.ai_semantic,kind==='undetermined'?'undetermined':'unavailable');
  assert.equal((actual.modelReport??actual.report).review_status.ai.status,event.ai_semantic);assert.equal(event.adopted,false);
});
test('two pinned owning roots preserve 39 outputs, two failures and restore revision zero once',async()=>{
  const f=await source(),data=consumeContinuation(await load(f));
  assert.equal(data.metadata.inherited_model_outputs,39);assert.equal(data.metadata.original_adapter_invocations,41);
  assert.equal(data.metadata.original_transport_failures,2);assert.deepEqual(data.metadata.this_run_planned,{model:27,control:12});
  assert.equal(data.metadata.source_lineage.length,2);
  let calls=0;const workflow=createWorkflow({store:new ArtifactStore(await directory('first-request-restored')),checkpoint:data.checkpoint,runtimeProvider:async()=>({runtime:runtime(),mandatory_limits:false,record_ref:'synthetic'}),model:async()=>{calls++;throw new Error('Synthetic failure');}});
  const input=JSON.parse(data.pendingInputBytes),state=workflow.getState(input.request_id);
  assert.equal(state.revision,0);assert.equal(state.accepted_output,null);assert.equal(state.pending_block.kind,'execution_failure');assert.deepEqual(state.used_turn_ids,['T001']);
  const result=await workflow.process(data.pendingInputBytes);assert.equal(result.kind,'execution_failure');assert.equal(calls,1);assert.equal(result.input.event.kind,'new_request');
  await assert.rejects(workflow.process(data.pendingInputBytes),/consum|attempt|already/i);assert.equal(calls,1);
});
test('continuation skips all historical outputs including failed format output and normalizes only new aggregate',async()=>{
  const f=await source(),before=await readFile(f.rejected.result_ref),calls=[];
  const summary=await runMultiturn(await options('v02-finish',{selection:null,continuation:await load(f),model:async({input,slot})=>{
    calls.push([slot.slot_id,input.turn_id]);return {outputBytes:await syntheticResponse(input,slot),transport:{kind:'synthetic',actual_model_calls:0}};
  }}));
  assert.equal(calls.length,27);assert.deepEqual(calls[0],['MT07-R1','T001-A03']);assert.equal(summary.usage.adapter_invocations,27);
  assert.equal(summary.status,'failed');assert.equal(summary.checkpoints.model.observed,66);assert.equal(summary.checkpoints.control.observed,12);
  assert.equal(summary.continuation.combined_adapter_invocations,68);assert.equal(summary.continuation.original_transport_failures,2);
  const slot=summary.results.find(s=>s.slot_id==='MT03-R1'),event=slot.events[1];
  assert.equal(slot.status,'failed');assert.equal(event.adopted,false);assert.equal(event.ai_semantic,'not_run');
  assert.equal(event.legacy_ai_semantic.value,'undetermined');assert.equal(event.legacy_ai_semantic.result_record.record_ref,f.rejected.result_ref);
  assert.equal(event.this_run.new_model_calls,0);assert.equal(summary.user_final_semantic,'not_run');assert.deepEqual(await readFile(f.rejected.result_ref),before);
  assert.equal(summary.results.find(s=>s.slot_id==='MT07-R1').events[0].prior_attempts.length,1);
});
for(const problem of ['missing-parent','extra-source','duplicate-source','duplicate-attempt','used-turn','parent-substitution'])test(`v02 rejects ${problem} without execution`,async()=>{
  const f=await source();let sources=f.sources,patch={};
  if(problem==='missing-parent')sources=[f.latest];
  if(problem==='extra-source')sources=[...f.sources,{...f.sources[0],source_root:path.dirname(f.sources[0].source_root)}];
  if(problem==='duplicate-source')sources=[...f.sources,f.sources[0]];
  if(problem==='duplicate-attempt')patch.attempt_id='A02';
  if(problem==='used-turn')patch.new_turn_id='T001';
  if(problem==='parent-substitution')sources=[{...f.sources[0],source_manifest_sha256:'0'.repeat(64)},f.latest];
  await assert.rejects(load(await authorize(f.latest,sources,patch)));
});
test('a read-only probe authorization cannot create an execution folder or invoke an adapter',async()=>{
  const f=await source(),auth=await authorize(f.latest,f.sources,{usage_scope:'read_only_probe'}),continuation=await load(auth);let calls=0;
  const args=await options('probe-must-not-execute',{selection:null,continuation,model:async()=>{calls++;}});
  await assert.rejects(runMultiturn(args),/probe|read.only|execution/i);assert.equal(calls,0);await assert.rejects(access(args.runDirectory),{code:'ENOENT'});
});
test('failed slot tail remains not_run and is excluded from eligible new-call count',async()=>{
  const f=await chainFixture('v02-tail',{formatSlot:'MT02-R3',formatRevision:1}),data=consumeContinuation(await load(f));
  assert.equal(data.metadata.inherited_model_outputs,38);assert.deepEqual(data.metadata.not_observed,{model:28,control:12});
  assert.deepEqual(data.metadata.inherited_unreached,{model:1,control:0});assert.deepEqual(data.metadata.this_run_planned,{model:27,control:12});
  const summary=await runMultiturn(await options('v02-tail-finish',{selection:null,continuation:await load(f),model:async({input,slot})=>({outputBytes:await syntheticResponse(input,slot),transport:{kind:'synthetic',actual_model_calls:0}})}));
  const failed=summary.results.find(s=>s.slot_id==='MT02-R3');assert.equal(summary.usage.adapter_invocations,27);assert.equal(failed.status,'failed');assert.equal(failed.events[2].observed,false);assert.equal(failed.events[2].result_ref,null);assert.equal(failed.events[2].this_run.new_model_calls,0);
});
test('a third source validates the recorded 0.2 lineage and counts each invocation once',async()=>{
  const f=await source(),sourceRoot=await directory('v02-third');await copyFrozenInputs(sourceRoot);
  const authorization={...f.authorization,source_bundle:f.sources},resumeRecordPath=path.join(sourceRoot,'parent-authorization.json');await writeFile(resumeRecordPath,bytes(authorization));
  const continuation=await load({resumeRecordPath,expectedResumeRecordSha256:sha256(bytes(authorization))});
  const summary=await runMultiturn(await options('v02-third-run',{selection:null,runDirectory:path.join(sourceRoot,'execution'),continuation,model:async({input,slot})=>{
    if(slot.slot_id==='MT08-R1')throw new Error('Synthetic third-run stop');return {outputBytes:await syntheticResponse(input,slot),transport:{kind:'synthetic',actual_model_calls:0}};
  }}));
  assert.equal(summary.checkpoints.model.observed,45);const latest=await pin(sourceRoot),sources=[...f.sources,latest];
  const data=consumeContinuation(await load(await authorize(latest,sources,{slot_id:'MT08-R1',attempt_id:'A04',new_turn_id:'T001-A04'})));
  assert.equal(data.metadata.original_adapter_invocations,48);assert.equal(data.metadata.original_transport_failures,3);assert.equal(data.metadata.source_lineage.length,3);assert.deepEqual(data.metadata.this_run_planned,{model:21,control:12});
});
test('read-only probe CLI reports eligibility and preserves both aggregate and original review value',async()=>{
  const f=await source(),auth=await authorize(f.latest,f.sources,{usage_scope:'read_only_probe'});
  const {stdout,stderr}=await promisify(execFile)(process.execPath,[path.join(root,'scripts/probe-resume-v02.mjs'),'--resume-record',auth.resumeRecordPath,'--sha256',auth.expectedResumeRecordSha256],{cwd:root});
  assert.equal(stderr,'');const report=JSON.parse(stdout);assert.equal(report.status,'eligible');assert.equal(report.actual_model_evaluation,'not_run');assert.equal(report.actual_adapter_invocations,0);assert.equal(report.mode,'read_only_preparation');
  assert.deepEqual(report.continuation.metadata.this_run_planned,{model:27,control:12});assert.equal(report.continuation.inherited_failed_outputs[0].legacy_ai_semantic.value,'undetermined');assert.equal(report.continuation.inherited_failed_outputs[0].ai_semantic,'not_run');
});
