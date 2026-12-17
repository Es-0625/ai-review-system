import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {readArtifact,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {readBaselineMeaning} from '../wholeflow-baseline-meaning-proposal-v07/provider.mjs';
import {readBaselineOutcome} from '../wholeflow-baseline-workflow-proposal-v11/turn.mjs';
import {inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';

// These finite adapters correspond to the pinned original reader implementations.
// They capture exact descriptors BEFORE calling readers that do not expose their
// read set. Returned evidence from readers that do expose it is also registered.
// No directory enumeration, generic object graph crawl, fs monkeypatch or cache is
// used in production. Capturing evidence never substitutes for original validation.
export function createReaderEvidence(roots){
 const evidence=[],known=new Map(),readerKinds=new Set();
 function bytes(ref){
  const value=readArtifact(ref,{roots}),key=resolve(ref.record_ref),copy=structuredClone(ref);
  if(known.has(key))assert.deepEqual(known.get(key),copy,'One path cannot change artifact identity during observation');
  else{known.set(key,copy);evidence.push(copy);}return value;
 }
 const read=ref=>JSON.parse(bytes(ref)),refs=items=>{for(const ref of items??[])bytes(ref);};
 function path(recordRef){const found=readPath(recordRef,{roots});bytes(found.descriptor);return found;}
 function control(value){
  readerKinds.add('inspectControl');
  if(value?.authorization_ref){const authorization=read(value.authorization_ref);if(authorization.source_ref)bytes(authorization.source_ref);}
  if(value?.budget?.policy_ref)bytes(value.budget.policy_ref);
 }
 function bridge(ref){
  readerKinds.add('receipt_bound_bridge');const value=read(ref);if(value.transport_record)bytes(value.transport_record);refs(value.events);return value;
 }
 function baselineMeaningDeps(artifact){
  readerKinds.add('readBaselineMeaning');const value=read(artifact);
  refs([value.input_ref,value.output_ref,value.request_ref,value.raw_ref,value.validation_ref]);bridge(value.transport_ref);return value;
 }
 function baselineMeaning(args){baselineMeaningDeps(args.artifact);refs([args.inputRef,args.outputRef]);return readBaselineMeaning({...args,roots});}
 function baselineOutcome(ref){
  readerKinds.add('readBaselineOutcome');const value=read(ref);
  for(const key of ['input_ref','raw_output_ref','check_ref','report_ref','render_check_ref','delivery_ref'])if(value[key])bytes(value[key]);
  if(value.transport_ref)bridge(value.transport_ref);
  for(const ref of value.control_refs??[]){const captured=read(ref);control(captured.result?.control);}
  if(value.semantic_review?.required&&value.semantic_review.artifact)baselineMeaningDeps(value.semantic_review.artifact);
  return readBaselineOutcome(ref,roots);
 }
 function semanticAI({requestRef,responseRef,inputRef,outputRef}){
  readerKinds.add('inspectSemantic');refs([inputRef,outputRef]);const response=read(responseRef),actor=read(response.actor_record),request=read(requestRef);
  for(const subjects of [response.subjects,request.subjects])for(const key of ['model_input','raw_model_output','published_report'])if(subjects?.[key])bytes(subjects[key]);
  for(const ref of [request.data_artifact,actor.raw_response,actor.transport_record,actor.assessment_validation])if(ref)bytes(ref);
 }
 function intake(manifestRef,current){
  readerKinds.add('receive/inspectReviewEvidence');const value=read(manifestRef);bytes(value.f01_handoff);refs(Object.values(value.f01_artifacts));
  const acceptance=read(value.f01_artifacts.acceptance);path(acceptance.checker_ref);
  for(const ref of Object.values(value.review_evidence??{}))if(ref)bytes(ref);
  const report=read(value.f01_artifacts.model_report);for(const ref of Object.values(report.review_evidence??{}))if(ref)bytes(ref);
  control(current);return value;
 }
 function policy(args){
  readerKinds.add('inspectObservationPolicy');const value=read(args.policyRef);refs([args.planRef,args.permissionRef]);
  const source=read(args.sourceManifestRef);refs(source.files);const choice=read(value.user_choice);
  bytes({record_ref:resolve(import.meta.dirname,'../../../../..',choice.choice_document.path),sha256:choice.choice_document.sha256,bytes:choice.choice_document.bytes});
 }
 function plan(ref){
  readerKinds.add('inspectPlan');const value=read(ref);
  // Exact finite reads made by the pinned original plan reader, including cases
  // with no execution. Their admission evidence is shared by the entire plan.
  for(const c of value.cases){bytes(c.data);if(c.kind==='equivalent_expression'){const approval=read(c.equivalence_confirmation);bytes(approval.user_message);}}
  return inspectPlan(ref,roots);
 }
 function barrier(){for(const ref of evidence)readArtifact(ref,{roots});}
 return {evidence,bytes,read,refs,path,control,bridge,baselineMeaning,baselineOutcome,semanticAI,intake,policy,plan,barrier,
  summary:()=>({strategy:'Pinned reader adapters and original returned dependency descriptors',unique_artifacts:evidence.length,readers:[...readerKinds],directory_scan:false})};
}
