import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync} from 'node:fs';
import {setup,request,context} from './fixtures.mjs';
import {createPromptOverlayFactory,readPromptTraceSummary,readPromptTrace} from '../index.mjs';
test('finish blocks while original factory allocation is awaiting a local runner',async()=>{
 let release;const gate=new Promise(r=>release=r),f=setup(createPromptOverlayFactory,{onFactory:async()=>gate});
 const pending=f.controller.factory(context('n05_generation'));let blocked=false;
 try{f.controller.finish();}catch{blocked=true;}assert.throws(()=>f.controller.finishTrace(null),/pending/);release();await pending;
 assert.equal(blocked,true,'A pending original factory allocation must prevent an incomplete finish');
});
test('finish and finishTrace both reject an in-flight original invocation',async()=>{
 let release,started;const gate=new Promise(r=>release=r),ready=new Promise(r=>started=r),f=setup(createPromptOverlayFactory,{onRun:async()=>{started();await gate;}});
 const t=await f.controller.factory(context('n05_generation')),pending=t.invoke(request());await ready;
 assert.throws(()=>f.controller.finish(),/pending/);assert.throws(()=>f.controller.finishTrace(null),/pending/);release();await pending;
 const original=f.controller.finish();f.controller.finishTrace(original);
});
test('finish closes factory allocation and previously allocated invocation',async()=>{
 const f=setup(createPromptOverlayFactory),t=await f.controller.factory(context('n05_generation'));f.controller.finish();
 await assert.rejects(t.invoke(request()),/finished/);await assert.rejects(f.controller.factory(context('n05_generation')),/finished/);assert.equal(f.calls(),0);
});
test('current synchronous reader returning a Promise cannot authorize dispatch',async()=>{
 const f=setup(options=>createPromptOverlayFactory({...options,readCurrentSync:async()=>({status:'passed'})}));
 await assert.rejects(f.controller.factory(context('n05_generation')),/synchronous/);assert.equal(f.calls(),0);
});
test('second invoke after a pre-dispatch binding error remains blocked',async()=>{
 const f=setup(createPromptOverlayFactory),t=await f.controller.factory(context('n05_generation')),bad=request();bad.system+='changed';
 await assert.rejects(t.invoke(bad));await assert.rejects(t.invoke(request()),/once/);assert.equal(f.calls(),0);
});
test('unavailable original response retains null original counts in trace summary',async()=>{
 const f=setup(createPromptOverlayFactory,{onFactory:async ctx=>mkdirSync(ctx.directory)}),t=await f.controller.factory(context('n05_generation'));
 await assert.rejects(t.invoke(request()));assert.equal(f.controller.records()[0].simulated_model_calls,null);
 const original=f.controller.finish(),ref=f.controller.finishTrace(original),checked=readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original});
 assert.equal(checked.summary.simulated_model_calls,null);assert.notEqual(checked.status,'passed');
});
test('rejected factory attempt remains a failed summary even if no role was allocated',async()=>{
 const f=setup(createPromptOverlayFactory);await assert.rejects(f.controller.factory({role:'unknown',arm:'candidate'}));
 const original=f.controller.finish(),ref=f.controller.finishTrace(original),checked=readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original});assert.equal(checked.status,'failed');
});
test('failed original receipt still returns persisted raw input/output/source dependencies',async()=>{
 const abort=new AbortController(),f=setup(createPromptOverlayFactory,{onRun:async()=>abort.abort()}),t=await f.controller.factory(context('n05_generation'));
 await assert.rejects(t.invoke({...request(),signal:abort.signal}));const row=f.controller.traceRecords()[0],checked=readPromptTrace({ref:row.trace_ref,roots:f.options.roots});
 assert.notEqual(checked.status,'passed');for(const name of ['model-input.raw.json','output.raw.json','instructions.txt','source-transport.json'])assert.ok(checked.consumed_refs.some(ref=>ref.record_ref.endsWith(name)),'Missing persisted failed evidence: '+name);
});
