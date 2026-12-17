import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join} from 'node:path';
import {syncBuiltinESMExports} from 'node:module';
import {prepared} from './fixtures.mjs';
import {runPairSchedule} from '../wholeflow-observation-wiring-v02/runner.mjs';
import {readPromptTraceSummary} from '../wholeflow-prompt-overlay-v03/index.mjs';
const stops=r=>{const i=r.result.rows.findIndex(row=>row.status!=='valid');assert.ok(i>=0);assert.ok(r.result.rows.slice(i+1).every(x=>x.status==='not_run'));return r.result.rows[i];};
for(const [name,config] of [
 ['F01 intermediate',{intermediateCandidate:true}],['baseline intermediate',{intermediateBaseline:true}],
 ['missing final check',{badFormat:'n05_meaning'}],['bad final schema',{badFormat:'n05_generation'}],
 ['transport error',{badTransport:'n05_generation'}],
 ['source after dispatch',{afterLocal:({p,ctx})=>{if(ctx.role==='f01_generation')fs.writeFileSync(p.code.record_ref,'changed own local source');}}],
 ['current control after dispatch',{afterLocal:({p,ctx})=>{if(ctx.role==='f01_generation'){p.control.authorized=false;p.saveControl();}}}],
 ['saved wire after dispatch',{afterLocal:({ctx})=>{if(ctx.role==='f01_generation')fs.writeFileSync(join(ctx.directory,'instructions.txt'),'tampered own wire instructions');}}],
])test(name+' stops independent cases with completed call counts preserved',async()=>{
 const p=prepared(config),r=await runPairSchedule(p.args),row=stops(r);assert.equal(row.observation.next_independent_case.allowed,false);
 assert.equal(row.actual_model_calls,0);assert.ok(Number.isSafeInteger(row.simulated_model_calls));assert.equal(row.simulated_model_calls,p.calls.filter(x=>x.slot_id===row.slot_id).length);
 if(name.endsWith('intermediate')){const c=p.read(row.conversation);assert.deepEqual(c.supplied_answer_ids,[]);assert.deepEqual(c.routes,[]);}
 if(name.includes('after dispatch')){const failure=p.read(row.wiring_failure);assert.ok(failure.original_factory_rows.some(x=>x.transport_record));const wire=p.read(failure.original_factory_rows[0].transport_record);assert.equal(wire.output_present,true);assert.equal(wire.actual_model_calls,0);assert.equal(wire.simulated_model_calls,1);}
});
test('trace summary persistence failure retains diagnostic original rows and raw counts',async()=>{
 const p=prepared(),write=fs.writeFileSync;let injected=false;
 fs.writeFileSync=function(path,...args){if(String(path).endsWith('-prompt-trace-summary.json')){injected=true;throw new Error('Authored local summary persistence failure');}return write.call(fs,path,...args);};syncBuiltinESMExports();
 let r;try{r=await runPairSchedule(p.args);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 const row=stops(r),d=p.read(row.wiring_failure);assert.equal(injected,true);assert.equal(d.prompt_summary,null);assert.ok(d.transport_summary);assert.ok(d.selected_trace_rows.every(x=>x.trace_ref));assert.equal(row.simulated_model_calls,p.calls.length);assert.equal(row.actual_model_calls,0);
});
test('late cancellation preserves earlier passed trace but selected final summary fails',async()=>{
 const p=prepared(),write=fs.writeFileSync,a=new AbortController();p.args.signal=a.signal;let earlier=null;
 fs.writeFileSync=function(path,...args){const result=write.call(fs,path,...args);if(!earlier&&String(path).endsWith('-prompt-trace.json')){earlier=String(path);a.abort(new Error('Authored cancellation after passed-stage persistence'));}return result;};syncBuiltinESMExports();
 let r;try{r=await runPairSchedule(p.args);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 const row=stops(r),d=p.read(row.wiring_failure);assert.equal(JSON.parse(fs.readFileSync(earlier)).status,'passed');assert.ok(d.prompt_summary);const summary=readPromptTraceSummary({ref:d.prompt_summary,originalFactoryRef:d.transport_summary,roots:p.roots});assert.equal(summary.status,'failed');assert.notEqual(summary.summary.entries[0].trace_ref.record_ref,earlier);assert.equal(row.simulated_model_calls,1);assert.equal(row.actual_model_calls,0);assert.ok(p.read(d.original_factory_rows[0].transport_record).output_present);
});
