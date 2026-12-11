import {join} from 'node:path';
import {existsSync,readdirSync} from 'node:fs';
import {readPath,readArtifact,jsonBytes} from '../src/artifacts.mjs';
import {ArtifactStore,guardOutputTree,mkdirOutput,writeOutput,unlinkOutput} from '../controller-v06/storage.mjs';
import {strictParse} from '../src/contracts.mjs';
import {probeControllerEnvironment} from './probe-component.mjs';
import {ROOT,runDirectory,requireValue} from './plan.mjs';
import {currentBindings} from './current.mjs';
import {monitorFor} from './monitor.mjs';
import {readBatch} from './evidence.mjs';
import {inspectLive18EnvironmentEnvelope,inspectLive18Environment} from './environment-proof.mjs';
/** A probe has its own single-attempt lifecycle. Only its final receipt can
 * authorize a model batch; every earlier envelope remains unadopted evidence. */
export async function probeLive18Environment(options){
 const directory=runDirectory(options.directory),store=new ArtifactStore(join(directory,'records')),lock=join(directory,'.live18.lock');
 const result={schema_version:'N05-M07-LIVE18-PROBE-0.6',status:'unavailable',actual_model_calls:0,spawn_count:0,environmentEvidenceRef:null,component_result:null,errors:[],automatic_retry:false,live_evaluation_authorized:false,artifact:null};
 let monitor,attempted=false,outer,locked=false,started=null,probeDirectory=null,binding=null;
 function reject(error){
  result.errors.push(error.message);result.status=result.status==='failed'||error.status!=='unavailable'&&error.code!=='ENOENT'?'failed':'unavailable';
  if(started){
   try{const halted=join(probeDirectory,'probe-halted.json');if(!existsSync(halted))writeOutput(halted,jsonBytes({schema_version:'N05-M07-LIVE18-PROBE-HALT-0.6',started,binding,environment:result.environmentEvidenceRef,result:result.artifact,status:result.status,error:error.message,actual_model_calls:result.actual_model_calls,spawn_count:result.spawn_count}));}catch(e){result.halt_persistence_error=e.message;}
   if(outer)try{outer={...outer,status:result.status,publication_error:error.message};result.environmentEvidenceRef=store.append('live18-rejected-environment',outer);}catch(e){result.envelope_persistence_error=e.message;}
  }
 }
 try{
  requireValue(Object.keys(options).every(k=>['executionMode','directory','batchId','requestRef','controlFile','authorizationRef','localCheckRef','signal'].includes(k)),'Probe closed options forbid injected runtime/transport/observers');
  requireValue(options.executionMode==='live','Environment probe requires explicit live capability mode');
  requireValue(['EP01','EP02','EP03'].includes(options.batchId),'Explicit batch required');
  const control=strictParse(readPath(options.controlFile,{roots:[ROOT]}).bytes),identityLock=readPath(join(ROOT,'controller-plan-s06-live-v01/bundle-manifest.json'),{roots:[ROOT]}),pins=strictParse(identityLock.bytes);
  requireValue(pins.files?.length===1&&pins.files[0].path==='plan.json','Malformed plan identity');
  const pin=pins.files[0],manifest=strictParse(readArtifact({record_ref:join(ROOT,'controller-plan-s06-live-v01/plan.json'),sha256:pin.sha256,bytes:pin.bytes},{roots:[ROOT]}));
  const identity={plan_sha256:identityLock.descriptor.sha256,base:{plan_sha256:manifest.base_plan_sha256}},codeHash=control.candidate_sha256;
  binding=currentBindings(options,identity,codeHash);
  monitor=monitorFor({options:{...options,probeOnly:true},plan:identity,binding,store});await monitor.gate('initial_preparation');
  const {plan}=monitor.value,batch=plan.batches.find(b=>b.batch_id===options.batchId);requireValue(batch,'Explicit batch required');
  writeOutput(lock,jsonBytes({binding,batch_id:batch.batch_id,operation:'environment_probe'}));locked=true;
  await monitor.gate('before_probe_predecessors');
  for(const prior of plan.batches.slice(0,plan.batches.indexOf(batch))){const checked=readBatch({directory,batch:prior,plan,binding,executionMode:'live'});store.append('live18-probe-predecessor-check',{batch_id:prior.batch_id,...checked});requireValue(checked.complete,'Later probe requires complete independently valid predecessor '+prior.batch_id,'unavailable');}
  probeDirectory=guardOutputTree(join(directory,'batches',batch.batch_id,'probe'));
  if(existsSync(probeDirectory)&&readdirSync(probeDirectory).length){result.actual_model_calls=null;result.spawn_count=null;throw Object.assign(new Error('Prior probe lifecycle/evidence prevents automatic retry'),{status:'unavailable'});}
  await monitor.gate('before_environment_probe');mkdirOutput(probeDirectory);
  const startPath=join(probeDirectory,'probe-started.json');writeOutput(startPath,jsonBytes({schema_version:'N05-M07-LIVE18-PROBE-START-0.6',binding,batch_id:batch.batch_id}));started=readPath(startPath,{roots:[ROOT]}).descriptor;
  attempted=true;result.actual_model_calls=null;result.spawn_count=null;
  const component=await monitor.track(()=>probeControllerEnvironment({directory:probeDirectory,localCheckRef:options.localCheckRef,requestRef:options.requestRef,probeOnly:true,signal:monitor.signal,beforeDispatch:()=>monitor.gate('before_actual_probe'),finalCheck:()=>monitor.quickCheck(),operationalCapability:monitor.operationalCapability()}));
  result.component_result=component.artifact;result.actual_model_calls=component.actual_model_calls;result.spawn_count=component.spawn_count;
  requireValue(component.status==='passed'&&component.actual_model_calls===0&&component.spawn_count===1,'Fresh semantic0.6 component probe unavailable: '+component.errors.join(' | '),component.status==='failed'?'failed':'unavailable');
  await monitor.gate('after_component_probe');
  outer={schema_version:'N05-M07-LIVE18-ENVIRONMENT-0.6',status:'passed',source_kind:'fresh_s06_probe_with_outer_binding',directory,batch_id:batch.batch_id,plan_sha256:plan.plan_sha256,base_plan_sha256:plan.base.plan_sha256,candidate_sha256:codeHash,request:options.requestRef,permission:options.authorizationRef,local_check:options.localCheckRef,component_result:component.artifact,component_environment:component.environmentEvidenceRef,live_evaluation_authorized:false};
  result.environmentEvidenceRef=store.append('live18-environment',outer);
  inspectLive18EnvironmentEnvelope(result.environmentEvidenceRef,{...options,plan,codeHash,directory});await monitor.gate('before_environment_publication');result.status='passed';
  result.artifact=store.append('live18-environment-result',{...result,attempted});await monitor.gate('after_environment_result_publication');
  writeOutput(join(probeDirectory,'probe-completed.json'),jsonBytes({schema_version:'N05-M07-LIVE18-PROBE-COMPLETION-0.6',started,environment:result.environmentEvidenceRef,result:result.artifact}));
  await monitor.gate('after_environment_receipt_publication');inspectLive18Environment(result.environmentEvidenceRef,{...options,plan,codeHash,directory});await monitor.gate('after_final_environment_check');
 }catch(error){reject(error);try{result.artifact=store.append('live18-environment-result',{...result,attempted});}catch(e){result.result_persistence_error=e.message;}}
 finally{
  if(locked)try{unlinkOutput(lock);locked=false;}catch(error){reject(error);try{result.artifact=store.append('live18-environment-cleanup-failure',{...result,attempted});}catch(e){result.result_persistence_error=e.message;}}
  await monitor?.dispose();
 }
 return result;
}
