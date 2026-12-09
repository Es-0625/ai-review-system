// Authored local simulations only. Never user authority or live observations.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve,dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {currentSignal,checkActive,ownMonitor} from './m07-latency-test-lifecycle.mjs';
export {fs,join,resolve,dirname,pathToFileURL,ArtifactStore,jsonBytes,readPath,sha256,candidateSnapshot};
export const ROOT=resolve(import.meta.dirname,'../..');
export const IDS=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
export const read=p=>JSON.parse(fs.readFileSync(typeof p==='string'?p:p.record_ref));
export async function api(name){
 checkActive();const file=join(ROOT,'candidate/controller-s06-latency-v01',name+'.mjs');
 assert.ok(fs.existsSync(file),'Missing semantic0.6 latency adapter '+name);
 const m=await import(pathToFileURL(file));checkActive();return name==='monitor'?{...m,monitorFor:args=>ownMonitor(m.monitorFor(args))}:m;
}
export async function fixture(){
 const {loadLive18Plan}=await api('plan'),plan=loadLive18Plan();
 const base=join(ROOT,'records/live-connection-v01/s06-latency-tests');fs.mkdirSync(base,{recursive:true});const directory=fs.mkdtempSync(join(base,'case-'));
 const store=new ArtifactStore(directory),requestRef=store.writeBytes('synthetic-local-request','Authored synthetic semantic0.6 latency check only. No model, probe, network, or expanded approval.','md');
 store.append('synthetic-origin',{origin:'authored_synthetic_simulation',actual_model_calls:0});
 const controlFile=join(directory,'control.json'),control={schema_version:'N05-M07-LIVE18-CONTROL-0.6',action:'none',authorized:true,revision:1,plan_sha256:plan.plan_sha256,candidate_sha256:candidateSnapshot().sha256,directory,request:requestRef};fs.writeFileSync(controlFile,jsonBytes(control));
 const options={executionMode:'simulation',directory,controlFile,requestRef,batchId:'EP01',signal:currentSignal(),transportFactory:()=>{throw new Error('No authored transport configured');}};
 const {currentBindings}=await api('current');return {plan,directory,store,controlFile,control,options,binding:currentBindings(options,plan,control.candidate_sha256)};
}
export function change(f,patch){fs.writeFileSync(f.controlFile,jsonBytes({...f.control,...patch}));}
export async function prepared({alter,unknown=false,missing=false,before,rawEvent,terminalError=false}={}){
 const f=await fixture(),{createN05Transport}=await import('../transport-latency-v01/n05.mjs');f.calls=[];
 f.options.transportFactory=({slot,directory})=>createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{
  try{await before?.(f,args,slot);await args.beforeDispatch();args.finalCheck();}
  catch(error){
   // This runner observes its own pre-dispatch boundary. Supply that evidence;
   // a missing source record must continue to mean unknown, never default zero.
   error.record={kind:'synthetic_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,start_uncertain:false,terminal_event_observed:false};throw error;
  }
  f.calls.push(slot.slot_id);
  if(unknown){const error=new Error('Authored unknown dispatch');error.record={kind:'synthetic_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:null,turn_start_acknowledged_count:null,start_uncertain:true,terminal_event_observed:false};throw error;}
  await args.onEvent?.({type:'turn_started',dispatch_count:1});let assessment=read(join(ROOT,'plan-v06/samples',slot.source_id+'.meaning.json'));assessment=alter?.(assessment,slot)??assessment;
  const bytes=jsonBytes(assessment),transport={kind:'synthetic_app_server_transport',status:terminalError?'failed':'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:!missing,output_sha256:missing?null:sha256(bytes),automatic_retries:0};
  if(terminalError){const error=new Error('Original authored transport rejection');error.record=transport;error.outputBytes=bytes;error.usage={authored_tokens:7};throw error;}
  return {outputBytes:missing?null:bytes,transport,usage:{authored_tokens:7}};
 }});
 if(rawEvent)f.options.onEvent=e=>rawEvent(f,e);return f;
}
export function rawFile(f,batch='EP01',id='D11-R1-B'){
 const slot=f.plan.batches.find(b=>b.batch_id===batch).schedule.find(s=>s.source_id===id),directory=join(f.directory,'batches',batch,'slots',slot.slot_id,'meaning');
 return join(directory,fs.readdirSync(directory).find(name=>name.includes('controller-raw-response')));
}
export async function isolated(){
 checkActive();const base=join(ROOT,'records/s06-latency-v01/isolated');fs.mkdirSync(base,{recursive:true});const copy=fs.mkdtempSync(join(base,'case-'));
 for(const e of fs.readdirSync(ROOT,{withFileTypes:true}))if(e.isDirectory()&&e.name!=='records')fs.cpSync(join(ROOT,e.name),join(copy,e.name),{recursive:true,errorOnExist:true,force:false});
 const mod=rel=>import(pathToFileURL(join(copy,'candidate',rel))),helpers=await mod('test/m07-s06-latency-fixtures.mjs'),f=await helpers.fixture();f.options.signal=currentSignal();f.copy=copy;
 f.monitor=async()=>{const m=await mod('controller-s06-latency-v01/monitor.mjs');return ownMonitor(m.monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store}));};return f;
}
