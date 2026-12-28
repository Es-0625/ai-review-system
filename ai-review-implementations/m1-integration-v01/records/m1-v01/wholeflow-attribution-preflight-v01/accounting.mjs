import assert from 'node:assert/strict';
export function inspectRoleCalls(mode,response,wire){
 assert.ok(['simulation','live'].includes(mode));
 assert.ok(Number.isSafeInteger(response.actual_model_calls)&&response.actual_model_calls>=0,'Unknown model-call count');
 if(mode==='simulation'){assert.equal(wire.execution_mode,'simulation');assert.equal(response.actual_model_calls,0);return 0;}
 assert.ok(Number.isSafeInteger(wire.turn_start_dispatch_count)&&wire.turn_start_dispatch_count>=0,'Missing actual dispatch count');
 assert.equal(response.actual_model_calls,wire.turn_start_dispatch_count,'Response and saved wire call counts disagree');return response.actual_model_calls;
}
export function sumRoleCalls(entries){return entries.some(e=>!Number.isSafeInteger(e.actual_model_calls)||e.actual_model_calls<0)?null:entries.reduce((n,e)=>n+e.actual_model_calls,0);}
