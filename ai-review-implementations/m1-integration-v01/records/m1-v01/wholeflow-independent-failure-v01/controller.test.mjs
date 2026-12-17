import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {prepared,tamper} from './fixture.mjs';
const target=process.env.M1_FAILURE_OLD==='1'?'../wholeflow-observation-wiring-v02/runner.mjs':'./runner.mjs';
const {runPairSchedule}=await import(target);
const first=ctx=>ctx.slot.slot_id==='LOCAL-R1-candidate'&&ctx.role==='f01_generation'?{}:null;

test('one capacity failure is preserved; next independent slot and remaining schedule execute without retry',async()=>{
 const p=prepared({failure:first}),r=await runPairSchedule(p.args);
 assert.equal(r.result.rows[0].status,'unavailable');
 assert.equal(r.result.rows[1].status,'valid','Independent baseline must execute after a preserved capacity failure');
 assert.equal(r.result.rows.filter(x=>x.status==='valid').length,5);
 assert.equal(p.failureCalls.length,1);assert.equal(r.result.automatic_retries,0);
 assert.ok(p.calls.every(c=>c.slot_id!=='LOCAL-R1-candidate'));
 const nextInput=p.inputs.find(x=>x.slot_id==='LOCAL-R1-baseline'&&x.role==='baseline_generation').value;
 assert.deepEqual(nextInput.prior_turns,[]);
 assert.equal(r.result.actual_model_calls,0);assert.equal(r.result.status,'incomplete');
 assert.equal(r.result.rows[0].observation.quality_status,'not_run');
 assert.equal(r.result.rows[0].observation.next_independent_case.allowed,false);
 assert.equal(r.result.rows[0].scheduling_decision.allowed,true);
 assert.ok(r.result.rows[0].wiring_failure);assert.ok(r.result.rows[0].scheduling_record);
 assert.equal(r.result.R3_B,'undetermined');assert.equal(r.result.user_final,'not_run');assert.equal(r.result.approval_expanded,false);
});

test('second consecutive recoverable failure pauses; no failed slot is retried',async()=>{
 const p=prepared({failure:ctx=>ctx.slot.repeat===1&&ctx.role.endsWith('_generation')?{}:null}),r=await runPairSchedule(p.args);
 assert.deepEqual(r.result.rows.map(x=>x.status),['unavailable','unavailable','not_run','not_run','not_run','not_run']);
 assert.equal(r.result.rows[0].scheduling_decision.allowed,true);
 assert.equal(r.result.rows[1].scheduling_decision.allowed,false);
 assert.equal(r.result.stop_reason,'consecutive_recoverable_failures');assert.equal(p.failureCalls.length,2);
});

test('healthy observations reset consecutive failures and all fresh slots remain independent',async()=>{
 const p=prepared({failure:ctx=>['LOCAL-R1-candidate','LOCAL-R2-baseline'].includes(ctx.slot.slot_id)&&ctx.role.endsWith('_generation')?{}:null}),r=await runPairSchedule(p.args);
 assert.deepEqual(r.result.rows.map(x=>x.status),['unavailable','valid','unavailable','valid','valid','valid']);
 assert.equal(r.result.rows[2].scheduling_decision.consecutive_failures,1);
 assert.equal(p.failureCalls.length,2);assert.equal(r.result.stop_reason,null);
});

test('normal quality failures still continue under A; adoption remains blocked',async()=>{
 const p=prepared({candidateQuality:'violation',baselineQuality:'undetermined'}),r=await runPairSchedule(p.args);
 assert.ok(r.result.rows.every(x=>x.status==='valid'));
 assert.ok(r.result.rows.every(x=>x.observation.product_adoption==='blocked'));
 assert.ok(r.result.rows.every(x=>x.observation.report_delivery.status==='not_run'));
 assert.equal(r.result.M1_complete,false);
});

for(const [name,config] of [
 ['unknown error',{failure:ctx=>first(ctx)&&{message:'Unknown failure',serverCode:'unknown'}}],
 ['uncertain dispatch',{failure:ctx=>first(ctx)&&{source:{start_uncertain:true}}}],
 ['partial output',{failure:ctx=>first(ctx)&&{raw:'{"partial":true}'}}],
 ['user pause',{failure:first,onFailure:({p})=>{p.control.action='pause';p.saveControl();}}],
 ['user cancel',{failure:first,onFailure:({p})=>{p.control.action='cancel';p.saveControl();}}],
 ['authorization revoked',{failure:first,onFailure:({p})=>{p.control.authorized=false;p.saveControl();}}],
 ['mixed input bytes',{failure:first,onFailure:({ctx})=>writeFileSync(join(ctx.directory,'model-input.raw.json'),'{}')}],
 ['receipt persistence failure',{failure:first,onFailure:({ctx})=>writeFileSync(join(ctx.directory,'transport.json'),'occupied before exclusive write')}],
 ['changed bound source',{failure:first,onFailure:({p})=>tamper(p.code)}],
 ['malformed response',{badFormat:'f01_generation'}],
 ['intermediate semantic violation',{intermediateCandidate:true}],
])test(name+' still blocks all later slots',async()=>{
 const p=prepared(config),r=await runPairSchedule(p.args);
 assert.notEqual(r.result.rows[0].status,'valid');
 assert.ok(r.result.rows.slice(1).every(x=>x.status==='not_run'));
 assert.equal(r.result.actual_model_calls,name==='malformed response'?null:0);
});

test('missing new policy binding blocks before creating an execution directory',async()=>{
 const p=prepared();delete p.plan.independent_failure_policy;
 p.args.planRef=p.store.append('missing-policy-plan',p.plan);p.control.plan=p.args.planRef;p.saveControl();
 p.policy.plan=p.args.planRef;p.args.policyRef=p.store.append('missing-policy-observation',p.policy);
 await assert.rejects(runPairSchedule(p.args));assert.equal(existsSync(p.args.directory),false);
});
