import {join} from 'node:path';
import {performance} from 'node:perf_hooks';
import {strictParse} from '../src/contracts.mjs';
import {readPath,readArtifact} from '../src/artifacts.mjs';
import {ArtifactStore} from '../controller-v06/storage.mjs';
import {ROOT,requireValue,runDirectory} from './plan.mjs';
import {currentBindings} from './current.mjs';
import {monitorFor} from './monitor.mjs';
// Main preparation reads only small identity/control descriptors. The fixed
// plan, all assets, current code and every full guard are loaded in the worker.
export async function inspectLive18(options){
 const directory=runDirectory(options.directory),store=new ArtifactStore(join(directory,'records'));
 const record={schema_version:'N05-M07-S07-LIVE-PREFLIGHT-0.1',status:'unavailable',actual_model_calls:0,errors:[],readiness_is_authority:false,main_identity_timing:null};let plan,binding,environment,monitor;
 try{
  requireValue(Object.keys(options).every(k=>['executionMode','directory','batchId','requestRef','controlFile','authorizationRef','localCheckRef','environmentEvidenceRef','transportFactory','signal','onEvent'].includes(k)),'Unknown latency option; worker/runtime overrides forbidden');
  requireValue(['live','simulation'].includes(options.executionMode),'Explicit mode required');
  requireValue(options.executionMode==='simulation'?typeof options.transportFactory==='function':options.transportFactory===undefined&&options.onEvent===undefined,'Injected live dependencies forbidden; explicit local simulation transport required');
  requireValue(['EP01','EP02','EP03'].includes(options.batchId),'Explicit batch required');
  const start_ms=performance.now();
  try{
   const control=strictParse(readPath(options.controlFile,{roots:[ROOT]}).bytes),lock=readPath(join(ROOT,'controller-plan-s07-live-v01/bundle-manifest.json'),{roots:[ROOT]}),pins=strictParse(lock.bytes);
   requireValue(pins.files?.length===1&&pins.files[0].path==='plan.json','Malformed plan identity');
   const pin=pins.files[0],manifest=strictParse(readArtifact({record_ref:join(ROOT,'controller-plan-s07-live-v01/plan.json'),sha256:pin.sha256,bytes:pin.bytes},{roots:[ROOT]}));
   const identity={plan_sha256:lock.descriptor.sha256,base:{plan_sha256:manifest.base_plan_sha256}};
   binding=currentBindings(options,identity,control.candidate_sha256);
   monitor=monitorFor({options,plan:identity,binding,store});
  }finally{const end_ms=performance.now();record.main_identity_timing={start_ms,end_ms,elapsed_ms:end_ms-start_ms};}
  await monitor.gate('initial_preparation');({plan,environment}=monitor.value);requireValue(plan,'Worker did not return verified bootstrap plan');
  record.status='passed';record.binding=binding;
 }catch(error){record.status=error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';record.errors.push(error.message);await monitor?.dispose();monitor=null;}
 try{return {record,artifact:store.append('latency-preflight',record),plan,binding,environment,monitor};}
 catch(error){await monitor?.dispose();throw error;}
}
