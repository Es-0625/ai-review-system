import test from 'node:test';
import assert from 'node:assert/strict';
import {sha256} from '../src/artifacts.mjs';
import {fixture,api,ROOT,fs,join,jsonBytes,readPath,change} from './m07-latency-fixtures.mjs';
async function prepared({alter,unknown=false,rawEvent,before}={}){
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs');f.calls=[];f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{
  if(before)await before(f,args);await args.beforeDispatch();args.finalCheck();f.calls.push(slot.slot_id);
  if(unknown){const e=new Error('Synthetic dispatch unknown');e.record={kind:'synthetic_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:null,turn_start_acknowledged_count:null,start_uncertain:true,terminal_event_observed:false};throw e;}
  await args.onEvent?.({type:'turn_started',dispatch_count:1});const assessment=JSON.parse(fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json')));alter?.(assessment,slot);
  const bytes=jsonBytes(assessment);return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0},usage:null};
 }});if(rawEvent)f.options.onEvent=e=>rawEvent(f,e);return f;
}
test('latency integrated pipeline runs explicit three batches of six and rechecks every predecessor',async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs');
 for(const batchId of ['EP01','EP02','EP03']){const result=await r.runLive18Batch({...f.options,batchId});assert.equal(result.status,'finished',result.errors.join('; '));assert.equal(result.simulated_model_calls,6);assert.equal(result.actual_model_calls,0);assert.equal(result.rows.length,6);assert.ok(result.rows.every(x=>x.validity==='passed'));assert.equal(result.m07_user_final,'not_run');}
 assert.equal(f.calls.length,18);const replay=await r.runLive18Batch({...f.options,batchId:'EP03'});assert.equal(replay.cache_reverified,true);assert.equal(f.calls.length,18);
 const raw=readBatchRaw(f,'EP01');fs.appendFileSync(raw,' ');const blocked=await r.runLive18Batch({...f.options,batchId:'EP03'});assert.notEqual(blocked.status,'finished');assert.equal(f.calls.length,18);
});
function readBatchRaw(f,batch){const d=join(f.directory,'batches',batch,'slots',batch+'-D11-R1-B-M07-V05','meaning');return join(d,fs.readdirSync(d).find(x=>x.includes('controller-raw-response')));}
for(const kind of ['invalid','unknown'])test('latency integrated '+kind+' first slot stops remaining and forbids replay',async()=>{
 const f=await prepared({unknown:kind==='unknown',alter:kind==='invalid'?x=>{x.schema_version='invalid';}:null}),r=await api('controller-latency-v01/runner.mjs');const result=await r.runLive18Batch(f.options);assert.equal(f.calls.length,1);assert.notEqual(result.status,'finished');assert.equal(result.rows.filter(x=>x.status==='not_run').length,5);if(kind==='unknown')assert.equal(result.simulated_model_calls,null);else assert.equal(result.validity,'failed');await r.runLive18Batch(f.options);await r.runLive18Batch({...f.options,batchId:'EP02'});assert.equal(f.calls.length,1);
});
test('latency integrated preparation change prevents dispatch and late raw change blocks adoption',async()=>{
 const r=await api('controller-latency-v01/runner.mjs'),f=await prepared({before:f=>change(f,{action:'pause'})});const first=await r.runLive18Batch(f.options);assert.equal(f.calls.length,0);assert.notEqual(first.status,'finished');
 const g=await prepared({rawEvent:(g,e)=>{if(e.type==='raw_preserved')change(g,{action:'pause'});}});const second=await r.runLive18Batch(g.options);assert.equal(g.calls.length,1);assert.equal(second.simulated_model_calls,1);assert.ok(second.rows[0].evidence.raw_response);assert.equal(second.rows[0].assessment,null);assert.notEqual(second.status,'finished');
});
test('latency exported runner refuses local request as live authority before runtime',async()=>{
 const f=fixture(),r=await api('controller-latency-v01/runner.mjs');const result=await r.runLive18Batch({...f.options,executionMode:'live',transportFactory:undefined});assert.notEqual(result.status,'finished');assert.equal(result.actual_model_calls,0);assert.match(result.errors.join(' '),/local.only|not.*enabled/i);
});
