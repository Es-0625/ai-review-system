import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import cp from 'node:child_process';
import {syncBuiltinESMExports} from 'node:module';
import {join} from 'node:path';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {loadControllerPlan} from '../controller-v04/plan.mjs';
import {runControllerV04} from '../controller-v04/runner.mjs';
import {ArtifactStore,jsonBytes} from '../src/artifacts.mjs';
import {directory,setup,read,run} from './m07-other-controller-fixtures.mjs';

const original={},processAttempts=[];
for(const name of ['spawn','spawnSync','exec','execSync','execFile','execFileSync','fork']){original[name]=cp[name];cp[name]=()=>{processAttempts.push(name);throw new Error('Real process/runtime forbidden in storage-accounting tests');};}syncBuiltinESMExports();
test.after(()=>{for(const [name,value] of Object.entries(original))cp[name]=value;syncBuiltinESMExports();assert.deepEqual(processAttempts,[]);});

for(const corrupt of ['started','finished'])for(const outage of ['none','cache_failure','cache_and_result'])test('v04 malformed '+corrupt+' with '+outage+' storage preserves primary error and unknown accounting',async()=>{
 const dir=directory(),plan=loadControllerPlan(),slot=plan.schedule[0],slotDirectory=join(dir,'execution/slots',slot.slot_id);fs.mkdirSync(slotDirectory,{recursive:true});
 const binding={protocol:'m07-0.4',plan_sha256:plan.plan_sha256,candidate_sha256:candidateSnapshot().sha256,execution_mode:'simulation',authorization:null,local_proof:null,environment:null,control:null,transport_contract:'N05-M07-CONTROLLER-WIRE-0.4'};
 const startPath=join(slotDirectory,'started.json'),finishPath=join(slotDirectory,'finished.json'),broken=Buffer.from('{synthetic interrupted terminal bytes');
 fs.writeFileSync(startPath,corrupt==='started'?broken:jsonBytes({slot,binding}),{flag:'wx'});fs.writeFileSync(finishPath,broken,{flag:'wx'});
 const startBefore=fs.readFileSync(startPath),finishBefore=fs.readFileSync(finishPath),write=fs.writeFileSync;let factories=0,cacheWrites=0,resultWrites=0,result;
 fs.writeFileSync=function(file,...args){if(String(file).startsWith(dir)){if(outage!=='none'&&String(file).includes('comparison-cache-failure')){cacheWrites++;throw new Error('Synthetic cache failure artifact outage');}if(outage==='cache_and_result'&&String(file).includes('controller-result')){resultWrites++;throw new Error('Synthetic final result artifact outage');}}return write.call(this,file,...args);};syncBuiltinESMExports();
 try{result=await runControllerV04({protocol:'m07-0.4',executionMode:'simulation',directory:dir,transportFactory:()=>{factories++;throw new Error('No remaining factory may start');}});}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(factories,0);assert.equal(result.rows.length,6);assert.equal(result.simulated_model_calls,null);assert.equal(result.actual_model_calls,0);assert.equal(result.rows[0].simulated_model_calls,null);assert.match(result.rows[0].error,/object key/i);assert.equal(result.rows.filter(r=>r.status==='not_run').length,5);assert.equal(result.report,null);assert.deepEqual(fs.readFileSync(startPath),startBefore);assert.deepEqual(fs.readFileSync(finishPath),finishBefore);
 if(outage==='none'){assert.equal(result.cache_persistence_errors?.length??0,0);assert.ok(result.artifact);}else{assert.equal(cacheWrites,1);assert.equal(result.cache_persistence_errors.length,1);const saved=result.cache_persistence_errors[0];assert.match(saved.unpersisted_record.message,/object key/i);assert.match(saved.persistence_error.message,/cache failure artifact outage/);assert.equal(saved.record,null);}
 if(outage==='cache_and_result'){assert.equal(resultWrites,1);assert.equal(result.artifact,null);assert.match(result.persistence_error.message,/final result artifact outage/);}else assert.ok(result.artifact);
});
for(const change of ['wrapper_count','wrapper_mode','source_kind'])test('v04 fresh '+change+' contradiction keeps unknown accounting and exact raw',async()=>{
 const f=await setup(change==='source_kind'?{wireChange:t=>{t.kind='codex_app_server_transport';}}:{}),factory=f.options.transportFactory;
 if(change!=='source_kind')f.options.transportFactory=args=>{const transport=factory(args);return {...transport,async invoke(request){const response=await transport.invoke(request),wire=read(response.transport_record.record_ref);if(change==='wrapper_count')wire.turn_start_dispatch_count=99;else wire.execution_mode='live';response.transport_record=new ArtifactStore(args.directory).append('contradictory-wire',wire);return response;}};};
 const result=await run(f.options);assert.equal(f.calls.length,1);assert.equal(result.rows[0].simulated_model_calls,null);assert.equal(result.simulated_model_calls,null);assert.equal(result.actual_model_calls,0);assert.equal(result.rows[0].status,'unknown');assert.ok(result.rows[0].evidence.raw_response);assert.ok(result.rows[0].evidence.transport_record);assert.equal(result.rows.filter(r=>r.status==='not_run').length,5);assert.equal(result.report,null);
});
test('v04 fresh confirmed pre-dispatch failure retains zero calls',async()=>{const f=await setup(),factory=f.options.transportFactory;f.options.transportFactory=args=>{const transport=factory(args);return {...transport,invoke:request=>transport.invoke({...request,input_sha256:'0'.repeat(64)})};};const result=await run(f.options);assert.equal(f.calls.length,0);assert.equal(result.simulated_model_calls,0);assert.equal(result.actual_model_calls,0);assert.equal(result.rows[0].transport_terminal_unknown,false);assert.ok(result.rows[0].evidence.transport_record);assert.equal(result.report,null);});
test('v04 fresh confirmed terminal transport failure retains one dispatch and primary error',async()=>{const f=await setup({fail:true}),result=await run(f.options);assert.equal(f.calls.length,1);assert.equal(result.simulated_model_calls,1);assert.equal(result.rows[0].transport_terminal_unknown,false);assert.match(result.rows[0].error,/Primary synthetic transport failure/);assert.ok(result.rows[0].evidence.raw_response);assert.equal(result.report,null);});
