import test from 'node:test';
import assert from 'node:assert/strict';
import * as api from '../index.mjs';
import {setup,request,context} from './fixtures.mjs';
import {mixedScenario} from './mixed-scenario.mjs';
test('PO-SPEC-001: real mixed unavailable trace/factory failure keeps original raw closure and repeatable summary',()=>mixedScenario(api));
test('factory failure outranks an allocated not-run role in saved summary',async()=>{
 const f=setup(api.createPromptOverlayFactory);await assert.rejects(f.controller.factory({role:'unknown',arm:'candidate'}));await f.controller.factory(context('n05_generation'));
 const original=f.controller.finish(),ref=f.controller.finishTrace(original),result=api.readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original});
 assert.equal(result.status,'failed');assert.equal(result.summary.entries[0].status,'not_run');assert.equal(result.summary.factory_failures.length,1);assert.equal(result.summary.simulated_model_calls,0);assert.equal(f.calls(),0);
});
test('not-run outranks passed while preserving the passed original receipt/count',async()=>{
 const f=setup(api.createPromptOverlayFactory),done=await f.controller.factory(context('n05_generation'));const response=await done.invoke(request());await f.controller.factory(context('n05_meaning'));
 const original=f.controller.finish(),ref=f.controller.finishTrace(original),result=api.readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original});
 assert.equal(result.status,'not_run');assert.deepEqual(result.summary.entries.map(entry=>entry.status),['passed','not_run']);assert.equal(result.summary.simulated_model_calls,1);assert.ok(result.consumed_refs.some(ref=>ref.record_ref===response.transport_record.record_ref));
});
test('empty original factory has a rereadable not-run summary and measured zero calls',()=>{
 const f=setup(api.createPromptOverlayFactory),original=f.controller.finish(),ref=f.controller.finishTrace(original),result=api.readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original});
 assert.equal(result.status,'not_run');assert.deepEqual(result.summary.entries,[]);assert.deepEqual(result.summary.factory_failures,[]);assert.equal(result.summary.actual_model_calls,0);assert.equal(result.summary.simulated_model_calls,0);assert.equal(f.calls(),0);
});
