import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import {createAdapter} from './transport.mjs';
import {createAssessmentRequest,awaitAssessment} from './host-assessment.mjs';
import {inspectLiveAuthority} from './authority.mjs';
import path from 'node:path';
import {hash,bytes,exact,freeze,storeAt,verifyPin,errorRecord,INVARIANTS} from './core.mjs';
import {loadMaterials,plannedRows} from './materials.mjs';
import {bindingFor,checkAssessment} from './assessment.mjs';
import {blankRow,summarize} from './report.mjs';
export {ratio} from './report.mjs';
function hold(message,code='REGRESSION_HOLD'){const e=new Error(message);e.code=code;throw e;}
function validateWire(w,identity,raw,mode){
 assert.ok(w&&typeof w==='object','Wire evidence missing');assert.equal(w.schema_version,'F01-REGRESSION-WIRE-BINDING-0.1');assert.equal(w.execution_mode,mode);assert.equal(w.evidence_origin,mode==='live'?'live_app_server':'explicit_synthetic_runner');assert.equal(w.complete,true,'Incomplete wire evidence');assert.deepEqual(w.identity,identity);assert.ok(raw);assert.equal(w.output_sha256,hash(raw));assert.equal(w.output_bytes,raw.length);assert.ok(w.transport_ref);verifyPin(w.transport_ref);assert.ok(w.counts);return w.counts;
}
/** Internal shared controller. Public live entrypoint admits no injected execution. */
async function runController(options={}) {
 assert.ok(['local_simulation','live'].includes(options.executionMode));
 const live=options.executionMode==='live',threads=new Set();
 assert.equal(typeof options.runDirectory,'string');
 const store=storeAt(options.runDirectory),rows=plannedRows().map(blankRow),dispatches=[],contexts=new Set();
 let material=null,stop=null,current=null,completedObservations=0;
 const invalidations=[],integritySeen=new Set(),stopHistory=[];
 store.json('installation.json',{schema_version:'F01-ATTRIBUTION-REGRESSION-INSTALLATION-0.1',installation:'guarded direct transport and host inbox installed',execution_mode:options.executionMode,actual_execution_authority:live,planned_observations:57,planned_max_dispatches:84,semantic_accuracy:'not_evaluated',...INVARIANTS});
 function auditArtifacts(checkpoint){
  const changed=store.integrity();if(!changed.length)return;
  const fresh=changed.filter(item=>{const key=JSON.stringify([item.expected.record_ref,item.actual?.sha256??null,item.actual?.bytes??null,item.error?.code??null]);if(integritySeen.has(key))return false;integritySeen.add(key);return true;});
  const failure={code:'ARTIFACT_INTEGRITY_CHANGED',message:'Previously registered run evidence changed or became unavailable'};
  if(fresh.length){
   const globalIssue=fresh.some(item=>!item.observation_id);
   const owners=globalIssue?rows.filter(r=>r.observed).map(r=>r.observation_id):[...new Set(fresh.map(item=>item.observation_id))];
   if(!owners.length)invalidations.push(store.event('artifact-invalidation',{schema_version:'F01-ARTIFACT-INVALIDATION-0.1',checkpoint,observation_id:null,changed_artifacts:fresh,previous_row:null,previous_dispatches:structuredClone(dispatches),failure,...INVARIANTS}));
   for(const id of owners){const row=rows.find(r=>r.observation_id===id);assert.ok(row);const owned=dispatches.filter(d=>d.identity.observation_id===id);
    const ref=store.event('artifact-invalidation',{schema_version:'F01-ARTIFACT-INVALIDATION-0.1',checkpoint,observation_id:id,changed_artifacts:fresh.filter(item=>globalIssue||item.observation_id===id),previous_row:structuredClone(row),previous_dispatches:structuredClone(owned),failure,...INVARIANTS});invalidations.push(ref);
    row.invalidations??=[];row.invalidations.push(ref);row.evidence_integrity='invalidated';row.integrity_failure=failure;row.failure??=failure;row.status=row.observed?'failed':'not_run';row.meaning_valid=false;row.core_fingerprint=null;
    for(const key of ['label_match','evidence_agreement','attributes_match','readiness_match'])row.comparison[key]=null;
    row.evidence_checks={status:'invalidated',invalidation:ref};
    for(const d of owned){d.evidence_integrity='invalidated';d.integrity_failure=failure;d.invalidations??=[];d.invalidations.push(ref);d.wire_valid=false;d.counts=null;d.status=d.invoked?'unavailable':'not_run';}
   }
  }
  hold(failure.message,failure.code);
 }
 async function gate(checkpoint,identity){
  let c;try{assert.equal(typeof options.readControl,'function','A local control callback is required');c=await options.readControl(freeze({checkpoint,identity:structuredClone(identity),completedObservations}));store.event('control',{checkpoint,identity,control:c??null});exact(c,['state','authorization']);assert.ok(['run','paused','cancelled'].includes(c.state));assert.ok(['local_simulation','live','withdrawn'].includes(c.authorization));}catch(e){hold(e.message,'CONTROL_INVALID');}
  auditArtifacts(checkpoint);
  if(options.signal?.aborted)hold('Cancelled by caller','CONTROL_HOLD');
  if(c.state!=='run'||c.authorization!==(live?'live':'local_simulation'))hold(`Control blocked at ${checkpoint}: ${c.state}/${c.authorization}`,'CONTROL_HOLD');
  material.verify();
 }
 async function dispatch(row,role,inputBytes){
  const planned=material.schedule.dispatches.find(d=>d.observation_id===row.observation_id&&d.role===role);assert.ok(planned);
  const request=material.prepare(role,inputBytes);
  const identity=freeze({observation_id:row.observation_id,dispatch_id:planned.dispatch_id,role,logical_slot_id:row.case_id,input_sha256:hash(inputBytes),system_sha256:hash(request.system),schema_sha256:hash(bytes(request.outputSchema)),full_instructions_sha256:hash(material.fullInstructions(request.system,request.outputSchema)),context_id:crypto.randomUUID()});
  assert.ok(!contexts.has(identity.context_id),'Fresh external context required');contexts.add(identity.context_id);
  const d={identity,invoked:false,status:'not_run',wire_valid:false,counts:null,refs:{},failure:null};dispatches.push(d);row.dispatches.push(identity.dispatch_id);
  const prefix=`dispatches/${identity.dispatch_id}`;
  d.refs.input=store.raw(`${prefix}/request.bin`,inputBytes);d.refs.system=store.raw(`${prefix}/system.txt`,request.system);d.refs.schema=store.raw(`${prefix}/schema.json`,bytes(request.outputSchema));d.refs.identity=store.json(`${prefix}/identity.json`,identity);d.refs.full_instructions=store.raw(`${prefix}/full-instructions.txt`,material.fullInstructions(request.system,request.outputSchema));
  row.refs[role==='f01_generation'?'generation_request':'meaning_request']=d.refs.input;
  let transport=null,raw=null,result=null,pendingError=null,captured=false;
  function capture(response){
   if(captured)return;captured=true;
   if(response?.rawBytes instanceof Uint8Array){raw=Buffer.from(response.rawBytes);d.refs.response=store.raw(`${prefix}/response.bin`,raw);row.refs.response=d.refs.response;row.refs[role==='f01_generation'?'generation_response':'meaning_response']=d.refs.response;}
   if(response?.wire!==undefined){const w=JSON.parse(JSON.stringify(response.wire));d.refs.wire=store.json(`${prefix}/wire.json`,w);if(w.transport_ref)d.refs.transport=w.transport_ref;try{d.counts=validateWire(w,identity,raw,options.executionMode);d.wire_valid=true;}catch(e){d.wire_error=errorRecord(e,'WIRE_INVALID');}}
  }
  try{
   await gate('before_factory',identity);
   transport=createAdapter({executionMode:options.executionMode,runDirectory:store.directory,identity,runner:options.runner,runtimeSelection:options.authority?.runtime,gate,finalCheck:()=>{auditArtifacts('synchronous_dispatch_guard');material.verify();if(live)inspectLiveAuthority(options.liveBinding);if(options.signal?.aborted)return false;return true;},register:store.register,threads,signal:options.signal});
   await gate('after_factory',identity);assert.equal(transport?.kind,live?'live_model':'trusted_synthetic');assert.equal(typeof transport.invoke,'function');
   await gate('before_invoke',identity);
   d.invoked=true;row.observed=true;d.status='unavailable';
   try{result=await transport.invoke(request);}catch(e){capture(e?.response);pendingError=e;}
   if(!captured)capture(result);
   await gate('after_await',identity);
   if(pendingError)throw pendingError;
   if(!raw)hold('Transport returned no raw response','RESPONSE_UNAVAILABLE');
   assert.equal(hash(request.inputBytes),identity.input_sha256,'Transport mutated request bytes');assert.equal(hash(request.system),identity.system_sha256);assert.equal(hash(bytes(request.outputSchema)),identity.schema_sha256);
   if(!d.wire_valid)hold(d.wire_error?.message??'Wire evidence missing','WIRE_INVALID');
   for(const ref of Object.values(d.refs))verifyPin(ref);
   d.status='valid';return Buffer.from(raw);
  }catch(e){d.failure=errorRecord(e);d.status=d.invoked?'unavailable':'not_run';throw e;}
  finally{
   let disposalError=null;
   if(transport?.dispose){try{await transport.dispose();}catch(e){d.dispose_failure=errorRecord(e,'DISPOSE_FAILED');if(!d.failure){d.failure=d.dispose_failure;d.status='unavailable';disposalError=e;}}}
   try{for(const ref of Object.values(d.refs))verifyPin(ref);}catch(e){d.integrity_failure=errorRecord(e,'POST_DISPOSE_EVIDENCE_CHANGED');d.wire_valid=false;d.counts=null;d.status='unavailable';if(!d.failure){d.failure=d.integrity_failure;disposalError=e;}}
   d.refs.result=store.json(`${prefix}/result.json`,d);
   if(disposalError)throw disposalError;
  }
 }
 try{
  material=await loadMaterials(options);
  for(const ref of options.authority?.refs??[])store.register(ref);
  if(live)assert.deepEqual(inspectLiveAuthority(options.liveBinding).refs,options.authority.refs);
  store.json('source-binding.json',{manifest_sha256:material.manifest_sha256,files:material.pins});
  for(const row of rows){current=row;const expected=material.expectations[row.phase].find(e=>e.case_id===row.case_id);assert.ok(expected);
   row.comparison.expected_M06=expected.expected_M06??'provisionally_aligned';
   if(row.phase==='generation')assert.ok(rows.filter(r=>r.phase==='calibration').every(r=>r.status==='valid'),'All 30 calibration observations must pass before B');
   const inputBytes=material.readBytes(expected.input.path),input=JSON.parse(inputBytes),context=JSON.parse(material.readBytes(`checker-context/${path.basename(expected.input.path)}`));assert.equal(context.synthetic,true);assert.equal(context.actual_execution_authority,false);assert.equal(context.state.request_id,input.request_id);
   row.refs.source_input=store.raw(`observations/${row.observation_id}/source-input.bin`,inputBytes);
   const inputCheck=material.validateInput({inputBytes,state:context.state,runtimeSnapshot:context.runtimeSnapshot});row.automatic_checks={input:inputCheck,output:null};assert.equal(inputCheck.automatic.status,'passed','Input automatic checks failed');
   let outputBytes;
   if(row.phase==='calibration')outputBytes=material.readBytes(expected.output.path);
   else outputBytes=await dispatch(row,'f01_generation',inputBytes);
   row.refs.output=store.raw(`observations/${row.observation_id}/output.bin`,outputBytes);
   const automaticReport=material.validateModelOutput({inputBytes,outputBytes,state:context.state,runtimeSnapshot:context.runtimeSnapshot});row.automatic_checks.output=automaticReport;row.refs.automatic=store.json(`observations/${row.observation_id}/automatic.json`,row.automatic_checks);
   assert.equal(automaticReport.automatic.status,'passed','Output automatic checks failed; meaning is not dispatched');assert.equal(automaticReport.adoption.accepted,false);
   const output=JSON.parse(outputBytes),meaningRequest=material.makeReviewRequest({inputBytes,outputBytes,automaticReport,state:context.state},{slot_id:row.case_id,event_number:1},material.bundle);
   let requestBytes=bytes(meaningRequest);
   if(row.phase==='calibration'){const planned=material.schedule.dispatches.find(d=>d.observation_id===row.observation_id);const frozen=material.readBytes(planned.request_path);assert.deepEqual(bytes(material.baseReviewRequest(meaningRequest)),frozen,'Calibration base request bytes differ from frozen full request');}
   const responseBytes=await dispatch(row,'f01_meaning',requestBytes);let response;
   try{response=JSON.parse(responseBytes);}catch(e){e.code='MALFORMED_RESPONSE_JSON';throw e;}
   row.raw_meaning_rows=response?.ai_rows??null;
   material.validateReviewResponse(meaningRequest,response);row.meaning_valid=true;
   const m6=response.ai_rows.find(r=>r.criterion_id==='M06');row.comparison.label_match=m6.ai_result===row.comparison.expected_M06;
   row.attribution_event_count=response.ai_rows.some(r=>['M02','M06'].includes(r.criterion_id)&&r.ai_result==='violation')?1:0;
   const binding=bindingFor(row,inputBytes,outputBytes,requestBytes,responseBytes);
   const args=freeze({binding,input:structuredClone(input),output:structuredClone(output),meaningResponse:structuredClone(response),expected:structuredClone(expected),executionMode:options.executionMode});
   row.refs.assessment_request=createAssessmentRequest({store,row,binding,executionMode:options.executionMode,dispatches});
   const host=await awaitAssessment({store,requestRef:row.refs.assessment_request,gate,responder:options.assessmentResponder,pollMs:options.pollMs??250,checkerExpected:expected});
   const assessment=structuredClone(host.assessment);row.refs.assessment=store.json(`observations/${row.observation_id}/assessment.json`,assessment);row.refs.host_submission=host.consumed_refs.find(r=>r.record_ref.endsWith('host-submission.json'));
   await gate('after_assessment',{observation_id:row.observation_id});
   const checked=checkAssessment(assessment,args);
   assert.ok(!response.ai_rows.some(r=>r.ai_result==='undetermined'),'Meaning undetermined holds');assert.equal(row.comparison.label_match,true,'M06 expectation mismatch');
   if(row.phase==='generation')assert.ok(response.ai_rows.every(r=>r.ai_result==='provisionally_aligned'),'B meaning violation holds');
   row.evidence_checks=checked;row.comparison.evidence_agreement=true;
   if(row.phase==='generation'){row.comparison.attributes_match=true;row.comparison.readiness_match=true;}
   row.core_fingerprint={M06:m6.ai_result,...(row.phase==='generation'?{all_labels:Object.fromEntries([...response.ai_rows].sort((a,b)=>a.criterion_id.localeCompare(b.criterion_id)).map(r=>[r.criterion_id,r.ai_result]))}:{}),...checked.fingerprint};
   for(const ref of Object.values(row.refs))verifyPin(ref);
   row.status='valid';completedObservations++;row.refs.acceptance_record=store.json(`observations/${row.observation_id}/accepted-provisional-observation.json`,row);
  }
 }catch(e){stop=errorRecord(e);if(current){current.failure=stop;if(e.hostAssessment&&!current.refs.assessment)current.refs.assessment=store.json(`observations/${current.observation_id}/assessment.json`,e.hostAssessment);if(e.hostSubmissionRef)current.refs.host_submission=e.hostSubmissionRef;if(e.expectationIssue)current.expectation_issue_pending=e.expectationIssue;if(current.observed)current.status=current.refs.response&&!['RESPONSE_UNAVAILABLE','CONTROL_HOLD'].includes(e.code)?'failed':'unavailable';}store.event('hold',{observation_id:current?.observation_id??null,failure:stop});}
 try{auditArtifacts('before_final_report');}catch(e){if(stop)stopHistory.push(stop);stop=errorRecord(e);store.event('final-integrity-hold',{failure:stop,prior_stop:stopHistory.at(-1)??null});}
 const report=summarize({rows,dispatches,stop,manifest:material?.manifest_sha256,sourceRefs:material?.pins});
 report.schema_version='F01-ATTRIBUTION-REGRESSION-REPORT-0.1';report.execution_mode=options.executionMode;report.installation='guarded direct app-server transport and host inbox';report.actual_execution_authority=live;report.semantic_accuracy=live?'host_AI_provisional_not_user_final':'not_evaluated_by_local_synthetic_tests';if(live&&report.status==='finished_local_simulation')report.status='finished_provisional_live_regression';
 report.accounting.host_assessment_count=rows.filter(r=>r.refs.assessment).length;report.accounting.host_usage=null;report.accounting.host_provider_calls='not_measured_external_host_work';report.accounting.simulated_dispatch_count=live?0:dispatches.filter(d=>d.invoked).length;report.accounting.accounting_basis='Verified direct transport receipts; uncertain or invalidated invocation counts stay null. Host assessment is separately counted and is not an extra connector provider call.';report.execution_proof_refs=options.authority?.refs??[];
 report.artifact_integrity={status:invalidations.length?'failed':'verified',checked_at:'before_final_report',registered_artifacts:store.registeredCount(),invalidations};report.stop_history=stopHistory;
 for(const row of rows)store.json(`rows/${row.observation_id}.json`,row);
 store.json('report.json',report);return report;
}

export async function runReplay(options={}){assert.ok(options.executionMode===undefined||options.executionMode==='local_simulation','Replay cannot promote to live');assert.equal(typeof options.runner,'function','Explicit synthetic runner required');return runController({...options,executionMode:'local_simulation',authority:null,liveBinding:null});}
export async function runLive(options={}){
 const allowed=['preparationRef','grantRef','environmentRef','signal'];for(const key of Object.keys(options))assert.ok(allowed.includes(key),'Unexpected live injection: '+key);
 const authority=inspectLiveAuthority(options);assert.equal(fs.existsSync(authority.coordinates.run_directory),false,'Never resume or rerun completed roles');
 return runController({executionMode:'live',runDirectory:authority.coordinates.run_directory,authority,liveBinding:options,signal:options.signal,readControl:()=>{inspectLiveAuthority(options);return {state:'run',authorization:'live'};}});
}
