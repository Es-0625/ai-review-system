import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {runMeaningComparison} from '../evaluation/comparison-runner.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {makeM07Verdicts} from './m07-fixtures.mjs';
const root=path.resolve(import.meta.dirname,'../..'),base=path.join(root,'records/comparison-review-tests');fs.mkdirSync(base,{recursive:true});
const fresh=()=>fs.mkdtempSync(path.join(base,'case-')),read=p=>JSON.parse(fs.readFileSync(p));
for(const terminal of ['confirmed','unconfirmed','missing'])test('adapter failure with '+terminal+' source terminal preserves the correct continuation boundary',async()=>{
 const directory=fresh(),abort=new AbortController();let factories=0,calls=0;
 const r=await runMeaningComparison({directory,planDirectory:path.join(root,'comparison-plan'),executionMode:'simulation',signal:abort.signal,transportFactory:({directory:wire})=>{
  factories++;if(factories===2)abort.abort();
  return createN05Transport({executionMode:'simulation',artifactDirectory:wire,workingDirectory:directory,runner:async a=>{
   calls++;await a.onEvent?.({type:'turn_started',dispatch_count:1});
   const source={kind:'synthetic_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false,output_sha256:null};
   if(terminal!=='missing')source.terminal_event_observed=terminal==='confirmed';
   const ref=new ArtifactStore(a.artifactDirectory).append('source-transport',source),error=new Error('Synthetic adapter failure with independently recorded terminal state');
   error.response={outputBytes:null,transport:{...source,record_ref:ref.record_ref},usage:null};throw error;
  }});
 }});
 const confirmed=terminal==='confirmed',first=r.rows[0];
 assert.equal(factories,confirmed?2:1);assert.equal(calls,1);assert.equal(first.status,confirmed?'failed':'unknown');assert.equal(first.validity,confirmed?'unavailable':'unknown');assert.equal(first.halt_remaining,!confirmed);
 assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,1);assert.equal(r.summary.simulated_model_calls,1);
});
test('dispatch with unknown terminal stops at first slot and preserves the known dispatch count',async()=>{
 const directory=fresh(),abort=new AbortController(),calls=[];
 const r=await runMeaningComparison({directory,planDirectory:path.join(root,'comparison-plan'),executionMode:'simulation',signal:abort.signal,transportFactory:({slot,directory:wire})=>({kind:'local_simulation',async invoke(a){
  calls.push(slot.slot_id);await a.onEvent?.({type:'turn_started',dispatch_count:1});if(calls.length===2)abort.abort();
  const transport_record=new ArtifactStore(wire).append('wire',{kind:'synthetic_app_server_transport',status:'failed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:null,turn_start_dispatch_count:1,turn_start_acknowledged_count:0,terminal_event_observed:false,start_uncertain:true,actual_model_calls:0,simulated_model_calls:1});
  const e=new Error('Synthetic lost terminal');e.response={status:'failed',outputBytes:null,transport_record,actual_model_calls:0,simulated_model_calls:1};throw e;
 }})});
 assert.equal(calls.length,1);assert.equal(r.rows[0].status,'unknown');assert.equal(r.rows[0].halt_remaining,true);assert.equal(r.rows.filter(x=>x.status==='not_run').length,35);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,1);assert.equal(r.summary.simulated_model_calls,1);
});
for(const mutation of ['missing','tampered'])test('adapter source receipt '+mutation+' lowers cached validity without a new invocation',async()=>{
 const directory=fresh(),abort=new AbortController();let calls=0;
 const options={directory,planDirectory:path.join(root,'comparison-plan'),executionMode:'simulation',signal:abort.signal,transportFactory:({slot,directory:wire})=>{
  if(slot.slot_id!=='D11-R1-B-E1-OLD')abort.abort();
  return createN05Transport({executionMode:'simulation',artifactDirectory:wire,workingDirectory:directory,runner:async a=>{
   calls++;await a.onEvent?.({type:'turn_started',dispatch_count:1});const outputBytes=jsonBytes({verdicts:makeM07Verdicts('violation')});
   const raw={kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,output_sha256:sha256(outputBytes)};
   const ref=new ArtifactStore(a.artifactDirectory).append('source-transport',raw);return {outputBytes,transport:{...raw,record_ref:ref.record_ref},usage:null};
  }});
 }};
 const original=await runMeaningComparison(options),row=original.rows[0];assert.equal(row.validity,'passed');
 const actor=read(read(row.evidence.ai.response.record_ref).actor_record.record_ref),wire=read(actor.transport_record.record_ref),source=wire.source_transport_record.record_ref;
 const finish=path.join(directory,'execution/slots',row.slot_id,'finished.json'),before=fs.readFileSync(finish);
 if(mutation==='missing')fs.renameSync(source,source+'.preserved');else fs.appendFileSync(source,' ');
 const current=await runMeaningComparison(options);assert.equal(calls,1);assert.equal(current.rows[0].validity,mutation==='missing'?'unavailable':'failed');assert.equal(current.rows[0].original_validity,'passed');assert.ok(current.summary.slots[0].validity_reason);assert.deepEqual(fs.readFileSync(finish),before);
});
test('failed evaluator reason is visible in the rendered comparison, not only in internal row.error',async()=>{
 const directory=fresh(),abort=new AbortController();let calls=0;
 const r=await runMeaningComparison({directory,planDirectory:path.join(root,'comparison-plan'),executionMode:'simulation',signal:abort.signal,transportFactory:({directory:wire})=>({kind:'local_simulation',async invoke(a){calls++;await a.onEvent?.({type:'turn_started',dispatch_count:1});if(calls===2)abort.abort();const outputBytes=jsonBytes({});const transport_record=new ArtifactStore(wire).append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:sha256(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});return {status:'completed',outputBytes,received_input_sha256:a.input_sha256,transport_record,actual_model_calls:0,simulated_model_calls:1};}})});
 assert.ok(r.summary.slots[0].validity_reason);assert.match(fs.readFileSync(r.comparison_report.record_ref,'utf8'),/의미 대조/);
});
for(const mutation of ['missing','tampered'])test('cached terminal result '+mutation+' returns a preserved current failure view without dispatch',async()=>{
 const directory=fresh(),abort=new AbortController();let calls=0;
 const options={directory,planDirectory:path.join(root,'comparison-plan'),executionMode:'simulation',signal:abort.signal,transportFactory:({slot,directory:wire})=>{
  if(slot.slot_id!=='D11-R1-B-E1-OLD')abort.abort();
  return {kind:'local_simulation',async invoke(a){calls++;await a.onEvent?.({type:'turn_started',dispatch_count:1});const outputBytes=jsonBytes({verdicts:makeM07Verdicts('violation')}),transport_record=new ArtifactStore(wire).append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:sha256(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});return {status:'completed',outputBytes,received_input_sha256:a.input_sha256,transport_record,actual_model_calls:0,simulated_model_calls:1};}};
 }};
 const initial=await runMeaningComparison(options),first=initial.rows[0],finish=path.join(directory,'execution/slots',first.slot_id,'finished.json'),finishedBytes=fs.readFileSync(finish),resultPath=read(finish).result.record_ref;
 if(mutation==='missing')fs.renameSync(resultPath,resultPath+'.preserved');else fs.appendFileSync(resultPath,' ');
 const current=await runMeaningComparison(options);assert.equal(calls,1);assert.equal(current.rows[0].validity,mutation==='missing'?'unavailable':'failed');assert.ok(current.rows[0].current_cache_check);assert.equal(current.rows[0].verdicts,null);assert.equal(current.simulated_model_calls,null);assert.equal(current.summary.paired_comparison.comparable_pairs,0);assert.deepEqual(fs.readFileSync(finish),finishedBytes);
});
