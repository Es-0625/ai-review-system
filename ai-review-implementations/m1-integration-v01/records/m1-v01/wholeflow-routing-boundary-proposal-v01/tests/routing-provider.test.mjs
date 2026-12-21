import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {fixture,implementation,tempProof,ArtifactStore,jsonBytes,sha256,readArtifact,versionRoot} from './routing-support.mjs';
const {runRoutingReview}=await implementation('provider.mjs','../../wholeflow-routing-review-proposal-v01/provider.mjs');

function setup(config={}){
 const f=fixture(),dir=tempProof('provider'),store=new ArtifactStore(join(dir,'wire'));let calls=0,current=structuredClone(f.args.routing);
 const options={...f.args,directory:join(dir,'review'),roots:[dir],executionMode:'simulation',currentRouting:()=>current,
  assertCurrent:async ctx=>config.current?config.current(ctx):true,assertCurrentSync:()=>config.final??true,
  transportFactory:async()=>({kind:'local_simulation',async invoke({inputBytes,input_sha256,onEvent}){
   calls++;if(config.unknown)throw new Error('Authored local failure with no bound dispatch evidence');
   assert.deepEqual(JSON.parse(inputBytes),f.args.routing);await onEvent({type:'turn_started',dispatch_count:1});
   const response=structuredClone(f.response);config.mutate?.(response);const outputBytes=config.raw??jsonBytes(response);
   const wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:config.failure?'failed':'completed',received_input_sha256:input_sha256,output_sha256:sha256(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1};
   if(config.badCount)wire.actual_model_calls=1;
   const out={outputBytes,transport:wire.kind,status:wire.status,received_input_sha256:input_sha256,transport_record:store.append('local-wire',wire),actual_model_calls:0,simulated_model_calls:1,usage:null};
   if(config.stale)current.request.turn.output_sha256='2'.repeat(64);
   if(config.sourceMutation)f.args.ledger.answer_ledger[0].source.lines[0].text='Changed after the exact request';
   if(config.failure)throw Object.assign(new Error('Authored late response failure'),{response:out});return out;
  }})};
 return {...f,dir,options,calls:()=>calls,run:()=>runRoutingReview(options)};
}
test('local mock provider persists new schema, exact request, raw bytes, and measured counts without real calls',async()=>{
 const f=setup(),r=await f.run();assert.equal(r.result.status,'passed',JSON.stringify(r.result.error));assert.equal(r.result.schema_version,'M1-ROUTING-REVIEW-RESULT-0.2');assert.equal(r.result.can_connect,true);
 assert.equal(r.result.actual_model_calls,0);assert.equal(r.result.simulated_model_calls,1);assert.equal(f.calls(),1);assert.equal(r.result.uncertainty_kind,'none');
 assert.deepEqual(JSON.parse(readArtifact(r.result.request_ref,{roots:[f.dir]})),f.args.routing);assert.deepEqual(JSON.parse(readArtifact(r.result.raw_ref,{roots:[f.dir]})),f.response);
 assert.equal(r.result.natural_language_truth_verified_automatically,false);assert.ok(r.result.semantic_limitations.length);assert.equal(r.result.automatic_retries,0);
});
test('valid semantic scope uncertainty remains passed and blocked in both state and saved validation',async()=>{
 const f=setup({mutate:r=>Object.assign(r.assignments[0],{relation:'unavailable',answer_ids:[],source_quotes:[],coverage:'uncertain',all_decisions_resolved:false,uncertainty_kind:'semantic_scope',ai_result:'undetermined'})}),r=await f.run();
 assert.equal(r.result.status,'passed',JSON.stringify(r.result.error));assert.equal(r.result.semantic_status,'undetermined');assert.equal(r.result.uncertainty_kind,'semantic_scope');assert.equal(r.result.can_connect,false);assert.equal(r.result.delivery,null);assert.equal(r.result.routing_response,null);
 const validation=JSON.parse(readArtifact(r.result.validation_ref,{roots:[f.dir]}));assert.equal(validation.uncertainty_kind,'semantic_scope');assert.equal(validation.status,'passed');assert.equal(f.calls(),1);
});
test('source mutation and changed delivered question are caught after local invocation',async()=>{
 for(const config of [{sourceMutation:true},{stale:true}]){const f=setup(config),r=await f.run();assert.equal(r.result.can_connect,false);assert.equal(r.result.routing_response,null);assert.ok(r.result.raw_ref);assert.ok(r.result.error);assert.equal(f.calls(),1);}
});
test('before-call, after-receipt and final controls block without reply authority',async()=>{
 const f=setup({current:()=>false}),r=await f.run();assert.equal(f.calls(),0);assert.equal(r.result.actual_model_calls,0);assert.equal(r.result.can_connect,false);
 const g=setup({current:c=>c.phase!=='after_receipt'}),s=await g.run();assert.equal(g.calls(),1);assert.equal(s.result.can_connect,false);assert.ok(s.result.raw_ref);
 const h=setup({final:false}),t=await h.run();assert.equal(h.calls(),1);assert.equal(t.result.can_connect,false);assert.equal(t.result.delivery,null);assert.ok(t.result.raw_ref);
});
test('source changes during an awaited current-control check block before dispatch',async()=>{
 const f=setup();f.options.assertCurrent=async ctx=>{if(ctx.phase==='before_invoke')f.args.ledger.answer_ledger[0].source.lines[0].text='Mutated while current control was checked';return true;};
 const r=await f.run();assert.equal(f.calls(),0);assert.equal(r.result.can_connect,false);assert.equal(r.result.actual_model_calls,0);
});
test('final synchronous control must not leave a stale accepted source or request',async()=>{
 const f=setup();f.options.assertCurrentSync=()=>{f.args.ledger.answer_ledger[0].source.lines[0].text='Mutated at final synchronous control';return true;};
 const r=await f.run();assert.equal(f.calls(),1);assert.equal(r.result.can_connect,false);assert.equal(r.result.delivery,null);assert.ok(r.result.raw_ref);
});
test('invalid old schema, malformed raw bytes and forged counts fail without automatic retry',async()=>{
 for(const config of [{mutate:r=>r.schema_version='M1-ROUTING-REVIEW-0.1'},{raw:Buffer.from('{broken')},{badCount:true}]){const f=setup(config),r=await f.run();assert.notEqual(r.result.status,'passed');assert.equal(r.result.can_connect,false);assert.ok(r.result.raw_ref);assert.equal(f.calls(),1);assert.equal(r.result.automatic_retries,0);}
});
test('late transport failure retains raw and counts; unobserved dispatch is unknown',async()=>{
 const f=setup({failure:true}),r=await f.run();assert.equal(r.result.status,'unavailable');assert.ok(r.result.raw_ref);assert.equal(r.result.simulated_model_calls,1);assert.equal(r.result.can_connect,false);
 const g=setup({unknown:true}),s=await g.run();assert.equal(s.result.actual_model_calls,null);assert.equal(s.result.simulated_model_calls,null);assert.equal(s.result.raw_ref,null);assert.equal(g.calls(),1);
});
test('asynchronous current readers, cancellation and reused directories never authorize a new call',async()=>{
 const f=setup();f.options.currentRouting=async()=>f.args.routing;const r=await f.run();assert.equal(f.calls(),0);assert.equal(r.result.can_connect,false);
 const g=setup();g.options.signal=AbortSignal.abort();const s=await g.run();assert.equal(g.calls(),0);assert.equal(s.result.can_connect,false);
 const h=setup();await h.run();await assert.rejects(h.run(),/EEXIST/);assert.equal(h.calls(),1);
});
test('new prompt describes unit uncertainty and preserved authority without fixture-specific answer injection',()=>{
 const target=resolve(versionRoot,'routing/prompt.txt');const prompt=readFileSync(existsSync(target)?target:resolve(versionRoot,'../wholeflow-routing-review-proposal-v01/prompt.txt'),'utf8');
 for(const term of ['M1-ROUTING-REVIEW-0.2','explicit_unable_now','all_decisions_resolved','blocked_by_undecided_parent','semantic_scope','conflicting_constraints','coverage','source_quotes'])assert.ok(prompt.includes(term),term);
 assert.ok(!/D15|expected_table|expected assignments/i.test(prompt));
});
