import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {setup,request,context,read,sha256} from './fixtures.mjs';

// Authored local simulation through the original factory and transport. The
// actual AbortSignal changes only inside the specified completion callback.
export async function completionScenario(api,abortAt){
 const abort=new AbortController();let completionCallbacks=0;
 const f=setup(api.createPromptOverlayFactory,{onSync:({ctx})=>{
  if(ctx.phase==='prompt_trace_complete'&&++completionCallbacks===abortAt)abort.abort('authored completion cancellation');
 }});
 const t=await f.controller.factory(context('n05_generation')),req=request();let error=null,response=null;
 try{response=await t.invoke({...req,signal:abort.signal});}catch(cause){error=cause;response=cause.response??null;}
 assert.equal(f.calls(),1);assert.equal(response?.status,'completed');assert.equal(response.actual_model_calls,0);assert.equal(response.simulated_model_calls,1);
 assert.deepEqual(response.outputBytes,Buffer.from('{"local_output":true}'));
 const originalRow=f.controller.records()[0],row=f.controller.traceRecords()[0],checked=api.readPromptTrace({ref:row.trace_ref,roots:f.options.roots,expectedContext:row.context,expectedTransportRef:response.transport_record});
 assert.equal(originalRow.status,'completed');assert.deepEqual(originalRow.transport_record,response.transport_record);assert.equal(originalRow.actual_model_calls,0);assert.equal(originalRow.simulated_model_calls,1);
 const original=f.controller.finish(),originalBytes=readFileSync(original.record_ref),summaryRef=f.controller.finishTrace(original),summary=api.readPromptTraceSummary({ref:summaryRef,roots:f.options.roots,originalFactoryRef:original});
 assert.deepEqual(f.controller.finishTrace(original),summaryRef);assert.deepEqual(readFileSync(original.record_ref),originalBytes);
 writeFileSync(join(f.dir,'completion-observation.json'),JSON.stringify({fixture_kind:'authored_original_factory_simulation',abort_at_completion_callback:abortAt,completion_callbacks:completionCallbacks,signal_aborted:abort.signal.aborted,invoke_rejected:error!==null,error_code:error?.code??null,original_transport_status:response.status,actual_model_calls:response.actual_model_calls,simulated_model_calls:response.simulated_model_calls,original_transport_ref:response.transport_record,original_factory_ref:original,selected_trace_ref:row.trace_ref,selected_trace_status:checked.status,summary_ref:summaryRef,summary_status:summary.status,summary_consumed_refs:summary.consumed_refs},null,2)+'\n',{flag:'wx'});
 if(abortAt!==null){
  assert.ok(error,'Cancellation at the final completion callback must reject instead of returning a successful response');assert.equal(error.code,'CANCELLED');assert.equal(abort.signal.aborted,true);assert.equal(completionCallbacks,abortAt);
  assert.equal(row.status,'failed');assert.equal(checked.status,'failed');assert.equal(checked.trace.verification_error.code,'CANCELLED');assert.equal(summary.status,'failed');assert.equal(summary.summary.entries[0].status,'failed');
 }else{assert.equal(error,null);assert.equal(abort.signal.aborted,false);assert.equal(completionCallbacks,2);assert.equal(checked.status,'passed');assert.equal(summary.status,'passed');}
 assert.deepEqual(summary.summary.entries[0].trace_ref,row.trace_ref);assert.equal(summary.summary.actual_model_calls,0);assert.equal(summary.summary.simulated_model_calls,1);
 assert.ok(summary.consumed_refs.some(ref=>ref.record_ref===original.record_ref));assert.ok(summary.consumed_refs.some(ref=>ref.record_ref===response.transport_record.record_ref));
 for(const raw of Object.values(checked.trace.saved_wire))assert.ok(summary.consumed_refs.some(ref=>ref.record_ref===raw.record_ref&&ref.sha256===raw.sha256));
 if(abortAt===2){
  // The earlier passed stage is retained, while the final summary selects the
  // appended failure. It cannot be substituted as the final role result.
  const path=join(f.dir,'trace','records','000006-prompt-trace.json'),bytes=readFileSync(path),earlier={record_ref:path,sha256:sha256(bytes),bytes:bytes.length};
  assert.equal(read(earlier).status,'passed');assert.notDeepEqual(earlier,row.trace_ref);assert.match(row.trace_ref.record_ref,/prompt-trace-failure\.json$/);
 }
 return {f,error,response,original,summaryRef,summary};
}
