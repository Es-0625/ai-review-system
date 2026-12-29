import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const ROOT=path.resolve(import.meta.dirname,'..');
async function api(name){const file=path.join(ROOT,name+'.mjs');assert.ok(fs.existsSync(file),'Missing required live connection module: '+name);return import(pathToFileURL(file));}
test('production entrypoint rejects all injectable live callbacks before effects',async()=>{
 const {runLive}=await api('index');let callbacks=0;
 for(const key of ['runner','transportFactory','assess','readControl'])await assert.rejects(()=>runLive({[key]:()=>callbacks++}),/injection|Unexpected|forbidden/i);
 assert.equal(callbacks,0);
});
test('missing live authority and missing probe permission cause zero runtime operations',async()=>{
 const {runLive}=await api('index');const {produceEnvironmentProbe}=await api('authority');
 await assert.rejects(()=>runLive({}),/preparation|required/i);await assert.rejects(()=>produceEnvironmentProbe({}),/preparation|required/i);
 assert.deepEqual(globalThis.localForbiddenAttempts,[]);
});
test('replay uses real artifact writer and parser for all 57 observations and 84 roles',async()=>{
 const {runReplay}=await api('index');const {replayOptions}=await api('tests/fixtures');
 const opts=replayOptions('full');const r=await runReplay(opts);
 assert.equal(r.status,'finished_local_simulation');assert.equal(r.rows.length,57);assert.equal(r.accounting.simulated_dispatch_count,84);
 assert.equal(r.accounting.actual_model_calls,0);assert.equal(r.accounting.actual_turn_start_count,0);assert.equal(r.accounting.host_assessment_count,57);
 assert.equal(r.accounting.host_usage,null);assert.equal(r.R3_B,'undetermined');assert.equal(r.user_final,'not_run');assert.equal(r.M1_complete,false);
 assert.equal(r.calibration.plan_fulfillment.numerator,30);assert.equal(r.generation.all_condition_pass.numerator,27);
 for(const d of r.dispatches){assert.equal(d.wire_valid,true);const wire=JSON.parse(fs.readFileSync(d.refs.transport.record_ref));assert.equal(wire.schema_version,'N05-TRANSPORT-0.1');assert.equal(wire.execution_mode,'simulation');assert.equal(wire.turn_start_dispatch_count,1);assert.ok(d.refs.full_instructions);}
 for(const row of r.rows){assert.equal(row.evidence_checks.origin,'synthetic_test');assert.ok(row.refs.assessment_request);const q=JSON.parse(fs.readFileSync(row.refs.assessment_request.record_ref));assert.equal(q.expected,undefined);assert.equal(q.checker_expectations,undefined);}
});
test('waiting host inbox does not pass and cancels without repeated model calls',async()=>{
 const {runReplay}=await api('index');const {replayOptions}=await api('tests/fixtures');let waiting=0;
 const r=await runReplay(replayOptions('wait',{assessmentResponder:undefined,pollMs:1,readControl:c=>{if(c.checkpoint==='assessment_wait')waiting++;return {state:waiting>2?'cancelled':'run',authorization:'local_simulation'};}}));
 assert.ok(waiting>2);assert.equal(r.status,'held');assert.equal(r.accounting.simulated_dispatch_count,1);assert.equal(r.accounting.host_assessment_count,0);assert.equal(r.rows[0].comparison.evidence_agreement,null);
});
test('transport failure preserves original bytes and receipt, unknown call count stays null',async()=>{
 const {runReplay}=await api('index');const {replayOptions}=await api('tests/fixtures');
 const r=await runReplay(replayOptions('transport-error',{runner:async()=>{const e=new Error('synthetic transport lost');e.response={outputBytes:Buffer.from('{bad'),transport:{kind:'synthetic_app_server_transport',status:'failed',spawn_count:null,turn_start_dispatch_count:null,turn_start_acknowledged_count:null}};throw e;}}));
 assert.equal(r.status,'held');assert.equal(r.accounting.actual_model_calls,null);assert.equal(r.dispatches.length,1);assert.equal(fs.readFileSync(r.dispatches[0].refs.response.record_ref,'utf8'),'{bad');assert.ok(r.dispatches[0].refs.transport);
});
test('previous external wire tamper blocks the next callback and invalidates accepted row',async()=>{
 const {runReplay}=await api('index');const {replayOptions}=await api('tests/fixtures');let changed=false;
 const opts=replayOptions('tamper');const control=c=>{if(c.checkpoint==='before_factory'&&c.identity?.observation_id==='AC02-R1'&&!changed){fs.appendFileSync(path.join(opts.runDirectory,'wire','AC01-R1-meaning','output.raw.json'),' ');changed=true;}return {state:'run',authorization:'local_simulation'};};
 const r=await runReplay({...opts,readControl:control});assert.equal(changed,true);assert.equal(r.accounting.simulated_dispatch_count,1);assert.equal(r.rows[0].status,'failed');assert.equal(r.artifact_integrity.status,'failed');
});
test.after(()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
