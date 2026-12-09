import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact,readPath,jsonBytes,clone,sha256,aggregate} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {receive,inspectControl} from '../src/intake.mjs';
import {runLiveReview} from '../src/live-workflow.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {materializeCase} from './materialize.mjs';
import {createMeaningProvider} from './meaning.mjs';
import {createControlScenario} from './controls.mjs';
import {preflightEvaluation,loadPlan} from './preflight.mjs';
import {runSchedule,commonContentHash} from './controller.mjs';
import {createControlMonitor} from './control-monitor.mjs';

const sum=values=>values.some(v=>v===null)?null:values.reduce((s,v)=>s+(v??0),0);
export function aggregateCounts(rows,mode){
 const count=(r,key)=>Object.hasOwn(r,key)?r[key]:r.status==='not_run'?0:(key===(mode==='live'?'actual_model_calls':'simulated_model_calls')?null:0);
 return {actual_model_calls:sum(rows.map(r=>count(r,'actual_model_calls'))),simulated_model_calls:sum(rows.map(r=>count(r,'simulated_model_calls')))};
}
export async function runEvaluation(options){
 const {planDirectory,executionMode,signal}=options,root=resolve(options.directory);
 const preflight=await preflightEvaluation({...options,directory:root});
 const plan=loadPlan(planDirectory),store=new ArtifactStore(join(root,'records'));
 const result={schema_version:'N05-EVALUATION-RUN-0.1',execution_mode:executionMode,preflight,rows:[],actual_model_calls:0,simulated_model_calls:0,actual_semantic_accuracy:'not_evaluated',user_final:'not_run'};
 if(preflight.status!=='passed'){result.status='on_hold';result.artifact=store.append('evaluation-result',result);return result;}
 if(executionMode==='live'&&(options.slotIds!==undefined||options.controlIds!==undefined))throw new Error('Live evaluation may not shrink frozen schedule');
 if(executionMode==='simulation'&&typeof options.transportFactory!=='function')throw new Error('Simulation requires explicit synthetic transport factory');
 const cached=new Map(),materials=join(root,'materials');mkdirSync(materials,{recursive:true});
 try{
  for(const entry of plan.manifest.dataset.files){
   const path=join(materials,entry.case_id),cache=join(materials,entry.case_id+'-binding.json');let item;
   if(existsSync(cache))item=strictParse(readFileSync(cache));
   else{
    const raw=await materializeCase({caseId:entry.case_id,planDirectory,directory:path});
    item={manifest:raw.manifest,currentControl:raw.currentControl,roots:raw.roots,fixture_origin:raw.fixture_origin,source_refs:raw.source_refs};
    writeFileSync(cache,jsonBytes(item),{flag:'wx'});
   }
   const expectedRef=readPath(join(plan.directory,entry.fixture),{roots:[plan.directory]}),expected=strictParse(expectedRef.bytes);
   if(expected.case_id!==entry.case_id||!equal(item.roots.map(x=>resolve(x)),[resolve(path)])||item.fixture_origin!=='hand_authored_development_not_model_results'||!equal(item.source_refs?.[0],expectedRef.descriptor))throw new Error('Materialized cache case/origin/roots binding mismatch: '+entry.case_id);
   const prepared=strictParse(readArtifact(item.source_refs[1],{roots:[path]}));
   if(prepared.case_id!==entry.case_id||prepared.kind!=='local_fixture'||!equal(prepared.fixture,expectedRef.descriptor))throw new Error('Materialized preparation binding mismatch: '+entry.case_id);
   for(const k of ['input','output'])if(!readArtifact(item.manifest.f01_artifacts[k],{roots:[path]}).equals(jsonBytes(expected[k])))throw new Error('Materialized cache differs from exact planned '+k+': '+entry.case_id);
   if(item.manifest.request_identity.request_id!==expected.input.request_id||item.manifest.request_identity.turn_id!==expected.input.turn_id||item.manifest.request_identity.accepted_revision!==expected.intended_accepted_revision)throw new Error('Materialized request identity mismatch: '+entry.case_id);
   const intake=await receive({manifest:item.manifest,roots:item.roots,currentControl:item.currentControl});
   store.append('materialization-check',{case_id:entry.case_id,fixture_origin:item.fixture_origin,rows:intake.rows,status:aggregate(intake.rows),actual_model_calls:0});
   if(aggregate(intake.rows)!=='passed')throw new Error('Materialized intake failed: '+entry.case_id);
   cached.set(entry.case_id,item);
  }
 }catch(e){result.status='on_hold';result.materialization_error=e.message;result.artifact=store.append('evaluation-result',result);return result;}
 const filter=(id,ids)=>ids===undefined||ids==='all'||ids.includes(id);
 const semanticSlots=plan.schedule.filter(s=>filter(s.slot_id,options.slotIds)).map(s=>({...s,lane:'semantic'}));
 const controlSlots=plan.controls.filter(c=>filter(c.id,options.controlIds)).map(c=>({slot_id:c.id,case_id:c.base_case,arm:'candidate',repeat:1,lane:'control',scenario:c}));
 const slots=[...semanticSlots,...controlSlots],binding={plan_sha256:preflight.plan_sha256,candidate_sha256:preflight.candidate_sha256,execution_mode:executionMode};
 const defaultFactory=({directory})=>createN05Transport({executionMode,artifactDirectory:directory,workingDirectory:root,runtimeSelection:preflight.environment?.runtime_selection,liveAuthorized:preflight.checks.some(c=>c.id==='LIVE_AUTHORIZATION'&&c.status==='passed')});
 const factory=options.transportFactory??defaultFactory,meaningFactory=options.semanticTransportFactory??factory;
 const selected=new Set(slots.map(s=>s.slot_id));
 if(options.slotIds?.some?.(id=>!selected.has(id))||Array.isArray(options.controlIds)&&options.controlIds.some(id=>!selected.has(id)))throw new Error('Unknown requested local slot');
 const rows=await runSchedule({slots,directory:join(root,'execution'),binding,signal,execute:async(slot,slotDirectory)=>{
  const base=cached.get(slot.case_id),manifest=clone(base.manifest),current=clone(base.currentControl),slotStore=new ArtifactStore(join(slotDirectory,'events')),actors=[];
  const roots=[root,...base.roots,...(options.roots??[])],runId='N05-P3-'+slot.slot_id;
  manifest.request_identity.run_id=runId;
  const authorization=slotStore.append('authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:manifest.request_identity.request_id,revision:manifest.request_identity.accepted_revision,next_review:true,mode:executionMode,source:executionMode==='simulation'?'local_fixture':'user_message',source_ref:executionMode==='live'?options.authorizationRef:preflight.artifact});
  current.authorization_ref=authorization;manifest.current_control=clone(current);
  // Fault injection is a slot-local overlay. External providers never receive it.
  const testControl={};
  const fault=slot.lane==='control'?createControlScenario({scenario:slot.scenario,manifest,currentControl:testControl,store:slotStore,roots}):null;
  const inspect=control=>inspectControl({manifest,control,roots,executionMode});
  let externalInterrupted=false,externalObservationFailed=false,externalLatch=null;
  const readExternal=()=>{
   const observe=()=>{
    current.observed_at=new Date().toISOString();
    if(inspect(current).row.status!=='passed'){
     externalInterrupted=true;
     // A later neutral channel must not erase an already observed user stop.
     // Explicit cancellation takes priority if channels report different stops.
     if(externalLatch===null||current.control==='cancel'&&externalLatch.control!=='cancel')externalLatch=clone(current);
    }
   };
   try{
    if(signal?.aborted){current.control='cancel';observe();return clone(current);}
    observe();
    if(options.controlFile){
     const control=strictParse(readFileSync(options.controlFile));
     if(!control||typeof control!=='object'||Array.isArray(control))throw new Error('Control file must contain an object');
     for(const k of ['control','pending_change','pending_block','next_review_authorized','revision'])if(k in control)current[k]=control[k];
     observe();
    }
    if(options.finalControlProvider){
     const update=options.finalControlProvider({slot,current:clone(current)});
     if(update&&typeof update.then==='function'){Promise.resolve(update).catch(()=>{});throw new Error('Final control provider must be synchronous');}
     Object.assign(current,update);
    }
    if(signal?.aborted)current.control='cancel';
    observe();return clone(externalLatch??current);
   }catch(error){externalObservationFailed=true;throw error;}
  };
  const withTestControl=external=>inspect(external).row.status==='passed'?{...external,...clone(testControl)}:external;
  const hasExternalControl=!!(options.controlFile||options.controlProvider||options.finalControlProvider);
  // This monitor owns only external observation and its lifetime. A planned test
  // may abort the workflow's slot transport, never this monitor's async reads.
  const monitor=createControlMonitor({signal,enabled:hasExternalControl,readCurrent:readExternal,
   readPriority:readExternal,
   updateCurrent:async checkpoint=>{
    try{return await options.controlProvider?.({slot,checkpoint,current:clone(current)});}
    catch(error){externalObservationFailed=true;throw error;}
   },
   applyUpdate:update=>{try{Object.assign(current,update);}catch(error){externalObservationFailed=true;throw error;}},inspect});
  const externalSnapshot=()=>withTestControl(monitor.snapshot());
  const controlProvider=async({checkpoint})=>{
   fault?.checkpoint(checkpoint);
   return withTestControl(await monitor.observe(checkpoint));
  };
  const monitored=base=>({...base,invoke:args=>monitor.track(()=>base.invoke(args))});
  const event=async e=>{fault?.onEvent(e);await options.onEvent?.({slot,event:e});};
  try{
  let transport=factory({slot,role:'review',directory:join(slotDirectory,'transport'),executionMode,liveAuthorized:executionMode==='live'});
  if(fault)transport=fault.wrapTransport(transport);
  transport=monitored(transport);
  let semanticProvider=null;
  if(slot.lane==='semantic'){
   const oracle=strictParse(readFileSync(join(plan.directory,'oracles',slot.case_id+'.expected.json')));
   semanticProvider=createMeaningProvider({planDirectory,oracle,transport:monitored(meaningFactory({slot,role:'meaning',directory:join(slotDirectory,'meaning-transport'),executionMode,liveAuthorized:executionMode==='live'})),directory:join(slotDirectory,'meaning'),roots,trustedActors:actors,executionMode,signal:monitor.signal,beforeDispatch:()=>inspectControl({manifest,control:externalSnapshot(),roots,executionMode}).row.status==='passed',beforeRequest:async()=>inspectControl({manifest,control:externalSnapshot(),roots,executionMode}).row.status==='passed',onEvent:e=>options.onEvent?.({slot,role:'meaning',event:e})});
  }
  const readPrompt=name=>readFileSync(join(plan.directory,'prompts',name),'utf8');
  const prompt=readPrompt('shared-mandatory-rules.txt')+'\n'+readPrompt('shared-output-checks.txt')+'\n'+readPrompt(slot.arm==='candidate'?'candidate-review.txt':'baseline-review.txt');
  let commonHash=null;
  const hooks={
   afterInput:async({inputRef})=>{
    commonHash=commonContentHash(strictParse(readArtifact(inputRef,{roots})));
    const file=join(materials,slot.case_id+'-common.json');
    if(existsSync(file)){if(strictParse(readFileSync(file)).sha256!==commonHash)throw new Error('Shared semantic input changed between repetitions/arms');}
    else writeFileSync(file,jsonBytes({sha256:commonHash}),{flag:'wx'});
   },
   beforeOutputValidation:()=>fault?.checkpoint('before_output_validation')
  };
  const args={manifest,roots,runDirectory:join(slotDirectory,'run'),executionMode,controlProvider,finalControlProvider:externalSnapshot,transport,signal:monitor.signal,onEvent:event,semanticProvider,trustedActors:actors,promptText:prompt,hooks};
  if(fault?.validatorUnavailable)args.validator=null;
  const run=await runLiveReview(args);
  const generationStarts=executionMode==='simulation'?sum([run.simulated_model_calls,semanticProvider?.stats?.simulated_model_calls===null?null:-(semanticProvider?.stats?.simulated_model_calls??0)]):run.generation_model_calls;
  const controlObservation=fault?fault.finish(run.result,generationStarts):null;
  const canary=['D01-R1-C','D01-R1-B'].includes(slot.slot_id);
  const routeUnavailable=canary&&(run.result?.failures.some(x=>['TRANSPORT_ERROR','RECEIPT_INVALID','TRANSPORT_RECORD_INVALID'].includes(x.code))||run.persistence_error);
  const controlStopped=externalInterrupted||externalObservationFailed||monitor.interrupted||!!signal?.aborted;
  const testStopped=controlObservation?.reached&&run.result?.execution_status!=='completed';
  const controlProvenance={test_scenario:slot.lane==='control'?slot.slot_id:null,external_interrupted:externalInterrupted,external_observation_failed:externalObservationFailed,external_monitor_interrupted:monitor.interrupted,halt_scope:controlStopped?'evaluation':testStopped?'slot':'none'};
  return {status:run.result?.execution_status??'failed',case_id:slot.case_id,repeat:slot.repeat,arm:slot.arm,lane:slot.lane,run:run.result,run_artifact:run.artifact,notice_artifact:run.notice_artifact,candidate_report:run.candidate_report,actual_model_calls:run.actual_model_calls,simulated_model_calls:run.simulated_model_calls,meaning_usage:semanticProvider?.stats??null,transport_usage:run.transport_usage??null,common_input_sha256:commonHash,control_observation:controlObservation,control_provenance:controlProvenance,halt_remaining:!!(controlStopped||routeUnavailable),halt_reason:controlStopped?'현재 외부 제어/권한 또는 제어 관측 실패로 후속 슬롯 중단':routeUnavailable?'첫 후보/기준선 전송·설정·저장 확인 불가':null,synthetic:executionMode==='simulation'};
  }finally{monitor.dispose();}
 }});
 result.rows=rows;Object.assign(result,aggregateCounts(rows,executionMode));
 result.status=rows.some(r=>['unknown','not_run'].includes(r.status))?'incomplete':'finished';
 result.actual_semantic_accuracy=executionMode==='simulation'?'not_evaluated_simulation_only':'pending_user_confirmation';
 result.artifact=store.append('evaluation-result',result);return result;
}

