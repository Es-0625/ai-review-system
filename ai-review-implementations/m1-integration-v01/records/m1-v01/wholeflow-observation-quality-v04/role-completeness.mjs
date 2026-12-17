import assert from 'node:assert/strict';
import {readdirSync} from 'node:fs';
import {dirname,join} from 'node:path';

// The unchanged audit supports incomplete executions. Observation requires every
// role implied by the produced product records, with the original one-request /
// one-dispatch contract. Baseline review is part of its turn, not a separate N05 call.
export function inspectRequiredRoles({conversation:c,audit,tracking}){
 const {read}=tracking,actual=c.execution_mode==='live'?1:0,simulated=c.execution_mode==='simulation'?1:0,expected=[];
 const counts=(value,label)=>{assert.equal(value.actual_model_calls,actual,label+' actual calls');assert.equal(value.simulated_model_calls,simulated,label+' simulated calls');};
 const retries=(value,label)=>assert.equal(value.automatic_retries,0,label+' automatic retries');
 function bridge(ref,label){
  const b=tracking.bridge(ref);assert.equal(b.invocation,1,label+' adapter invocation');assert.equal(b.transport_invoked,true,label+' transport not invoked');
  assert.equal(b.status,'completed');assert.equal(b.receipt_bound,true);assert.equal(b.receipt_error,null);assert.equal(b.observed_dispatches,1);counts(b,label);retries(b,label);
  const events=b.events.map(ref=>{const event=read(ref);assert.equal(event.invocation,1);assert.equal(event.input_sha256,b.input_sha256);return event;});
  assert.ok(events.some(event=>event.event?.type==='turn_started'&&event.event.dispatch_count===1),'Required dispatch event missing');
  return b;
 }
 for(let i=0;i<c.turns.length;i++){
  const entry=c.turns[i],out=read(entry.outcome_ref),monitor=read(entry.monitor_ref),prefix=c.arm==='candidate'?'f01':'baseline';
  expected.push(prefix+'_generation:'+(i+1),prefix+'_meaning:'+(i+1));retries(monitor,'Turn monitor');
  if(c.arm==='candidate'){
   assert.ok(out.artifacts.call,'Produced F01 output requires its actual invocation record');const call=read(out.artifacts.call),input=read(out.artifacts.input);
   assert.equal(call.adapter_invocations,1);retries(call,'F01 call');assert.equal(call.request_id,input.request_id);assert.equal(call.turn_id,input.turn_id);assert.equal(call.purpose,input.event.kind);
   assert.equal(call.input_ref,out.artifacts.input.record_ref);assert.equal(call.runtime_ref,out.artifacts.runtimeBefore.record_ref);
   tracking.path(call.input_ref);tracking.path(call.runtime_ref);assert.equal(out.usage.adapter_invocations,1);assert.equal(out.usage.actual_model_calls,actual);
   bridge(out.artifacts.transport,'F01 generation');assert.equal(monitor.generation_calls,actual);assert.equal(monitor.semantic_calls,actual);
   const meaning=read(monitor.meaning_artifact);counts(meaning,'F01 meaning');retries(meaning,'F01 meaning');bridge(meaning.wire_bridge_ref,'F01 meaning');
  }else{
   assert.equal(out.adapter_invocations,1,'Produced baseline output requires one invocation');counts(out,'Baseline generation');retries(out,'Baseline generation');bridge(out.transport_ref,'Baseline generation');assert.equal(monitor.actual_model_calls,actual);
   assert.equal(out.semantic_review.required,true);counts(out.semantic_review,'Baseline meaning');const meaning=read(out.semantic_review.artifact);counts(meaning,'Baseline meaning');retries(meaning,'Baseline meaning');bridge(meaning.transport_ref,'Baseline meaning');
  }
 }
 for(let i=0;i<c.routes.length;i++){
  expected.push('answer_routing:'+(i+1));const route=read(c.routes[i]);assert.ok(route.request_ref&&route.raw_ref,'Produced routing requires its actual request/raw response');counts(route,'Answer routing');retries(route,'Answer routing');bridge(route.transport_ref,'Answer routing');
 }
 if(c.arm==='candidate')for(let i=0;i<c.reviews.length;i++){
  expected.push('n05_generation:'+(i+1),'n05_meaning:'+(i+1));const link=read(c.reviews[i].artifact),run=read(link.run.artifact);
  assert.equal(link.run.generation_model_calls,actual);assert.equal(link.run.semantic_model_calls,actual);assert.equal(link.run.actual_model_calls,actual*2);assert.equal(link.run.simulated_model_calls,simulated*2);assert.equal(link.run.replay_invocations,0);
  assert.equal(link.meaning_stats.attempts,1);counts(link.meaning_stats,'N05 meaning');
  const response=read(run.semantic_review.ai.response_record),actor=read(response.actor_record);counts(actor,'N05 meaning actor');
  // Match the original audit's exact per-review directory discovery; no tree scan.
  const folder=dirname(link.run.artifact.record_ref),names=readdirSync(folder),starts=names.filter(n=>n.endsWith('-transport-start.json')),receipts=names.filter(n=>n.endsWith('-transport-receipt.json'));
  assert.equal(starts.length,1);assert.equal(receipts.length,1);
  const start=JSON.parse(tracking.path(join(folder,starts[0])).bytes),receipt=JSON.parse(tracking.path(join(folder,receipts[0])).bytes);
  assert.deepEqual(start.request_identity,run.request_identity);assert.deepEqual(start.input,run.provenance.model_input);assert.equal(start.status,'prepared');assert.equal(start.mode,c.execution_mode);assert.equal(start.actual_model_calls,0);
  assert.deepEqual(receipt.request_identity,run.request_identity);assert.equal(receipt.mode,c.execution_mode);assert.deepEqual(receipt.raw_output,run.provenance.raw_model_output);assert.equal(receipt.observed_dispatches,1);counts(receipt,'N05 generation receipt');
 }
 assert.deepEqual(audit.rows.map(r=>r.role),expected,'Required role set differs from the produced conversation');
 for(const row of audit.rows){
  assert.equal(row.status,'verified','Required role is not fully invoked: '+row.role);assert.equal(row.source_status,'completed');counts(row,row.role);
  const wire=read(row.wire);assert.equal(wire.turn_start_dispatch_count,1,row.role+' requires one actual dispatch');counts(wire,row.role+' wire');
 }
 assert.equal(audit.actual_model_calls,expected.length*actual);assert.equal(audit.simulated_model_calls,expected.length*simulated);
 return {status:'passed',required_roles:expected,dispatches_per_role:1,actual_calls_per_role:actual,simulated_calls_per_role:simulated,automatic_retries:0};
}
