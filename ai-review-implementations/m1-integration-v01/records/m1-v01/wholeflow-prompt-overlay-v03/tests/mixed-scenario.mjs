import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {setup,request,context,read} from './fixtures.mjs';

// Genuine original-factory local simulation. No receipt or trace is relabeled.
// The unavailable state is produced by a completion-control error after the
// original transport has saved a completed response with one observed dispatch.
export async function mixedScenario(api){
 const f=setup(api.createPromptOverlayFactory,{onSync:({ctx})=>{
  if(ctx.phase==='prompt_trace_complete')throw Object.assign(new Error('Authored local completion control is unavailable'),{status:'unavailable',code:'LOCAL_COMPLETION_UNAVAILABLE'});
 }});
 await assert.rejects(f.controller.factory({role:'unknown',arm:'candidate'}),/Unknown/);
 const transport=await f.controller.factory(context('n05_generation')),req=request();let response;
 await assert.rejects(transport.invoke(req),error=>{response=error.response;return error.status==='unavailable'&&response?.actual_model_calls===0&&response.simulated_model_calls===1;});
 assert.equal(f.calls(),1);assert.equal(response.status,'completed');assert.deepEqual(response.outputBytes,Buffer.from('{"local_output":true}'));
 const row=f.controller.traceRecords()[0];assert.equal(row.status,'unavailable');
 const checked=api.readPromptTrace({ref:row.trace_ref,roots:f.options.roots,expectedContext:row.context,expectedTransportRef:response.transport_record});
 assert.equal(checked.status,'unavailable');assert.equal(checked.trace.verification_error.code,'LOCAL_COMPLETION_UNAVAILABLE');
 for(const name of ['model-input.raw.json','request-wrapper.raw.txt','instructions.txt','output.raw.json','source-transport.json'])assert.ok(checked.consumed_refs.some(ref=>ref.record_ref.endsWith(name)),'Missing raw dependency: '+name);
 const original=f.controller.finish(),originalBytes=readFileSync(original.record_ref);let ref;
 assert.doesNotThrow(()=>{ref=f.controller.finishTrace(original);},'Writer must save an unavailable mixed summary that its real reader accepts');
 assert.deepEqual(f.controller.finishTrace(original),ref,'Repeated finishTrace must return the same immutable summary');assert.deepEqual(f.controller.finish(),original);
 assert.deepEqual(readFileSync(original.record_ref),originalBytes);assert.deepEqual(read(ref).original_factory_ref,original);
 const result=api.readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original});assert.equal(result.status,'unavailable');assert.equal(result.summary.factory_failures.length,1);
 assert.match(result.summary.factory_failures[0].message,/Unknown/);assert.equal(result.summary.actual_model_calls,0);assert.equal(result.summary.simulated_model_calls,1);
 assert.equal(result.summary.entries[0].status,'unavailable');assert.deepEqual(result.summary.entries[0].trace_ref,row.trace_ref);
 assert.ok(result.consumed_refs.some(ref=>ref.record_ref===original.record_ref));assert.ok(result.consumed_refs.some(ref=>ref.record_ref===response.transport_record.record_ref));
 for(const raw of Object.values(checked.trace.saved_wire))assert.ok(result.consumed_refs.some(ref=>ref.record_ref===raw.record_ref&&ref.sha256===raw.sha256));
 return {f,original,ref,result};
}
