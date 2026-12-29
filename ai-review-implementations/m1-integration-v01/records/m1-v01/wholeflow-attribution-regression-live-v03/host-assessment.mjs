import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {bytes,descriptor,exact,hash,inside,read,sourceRefs,pointerValue,text,verifyPin,INVARIANTS} from './core.mjs';
import {bindingFor,checkAssessment} from './assessment.mjs';
import {ATTRIBUTE_POLICY_VERSION,attributeSchemaFor,renderAttributeInstructions,validateAssessmentVersion} from './attribute-policy.mjs';
import {meaningPolicyEnvelope,renderMeaningPolicy,validateMeaningPolicyRequest} from './meaning-judgment-policy.mjs';
const requestKeys=['schema_version','execution_mode','origin','binding','artifacts','dispatches','inbox','producer_path','instructions','attribute_policy_version','attribute_contract_schema','meaning_judgment_policy','created_at',...Object.keys(INVARIANTS)];
function publishExclusive(file,contents){
 const pending=path.join(path.dirname(file),'.pending-'+crypto.randomUUID());
 // A separate process only ever observes a complete final inode. link is exclusive.
 fs.writeFileSync(pending,contents,{flag:'wx'});
 try{fs.linkSync(pending,file);}finally{fs.unlinkSync(pending);}
}
export const HOST_INSTRUCTIONS='Read the exact source input, generated/calibration output, meaning request and all eight meaning rows. Independently assess public reasons against source ranges and output JSON pointers. Determine observed authorship, ownership, use permission and source from these actual materials; do not copy fixed expected attributes. Explain ambiguity as undetermined. Inspect the entire output for unsupported assertions, the nonblocking later-comparison task, and readiness grounds. Never treat user_final as confirmed. Return concise public reasons and references, never private reasoning. Host origin is a trusted local assertion, not proof of semantic truth or authenticated identity. Do not send additional provider requests through this connector.'+'\n\n'+renderAttributeInstructions()+'\n\n'+renderMeaningPolicy();
export function createAssessmentRequest({store,row,binding,executionMode,dispatches}){
 const prefix=`observations/${row.observation_id}`;
 const request={schema_version:'F01-HOST-ASSESSMENT-REQUEST-0.3',execution_mode:executionMode,origin:executionMode==='live'?'live_host_ai':'synthetic_test',binding,
  artifacts:{input:row.refs.source_input,output:row.refs.output,meaning_request:row.refs.meaning_request,meaning_response:row.refs.meaning_response},
  dispatches:dispatches.filter(d=>d.identity.observation_id===row.observation_id).map(d=>({identity:d.identity,transport:d.refs.transport,wire_binding:d.refs.wire})),
  inbox:path.join(store.directory,prefix,'host-submission.json'),producer_path:path.join(store.directory,prefix,'host-producer.json'),instructions:HOST_INSTRUCTIONS,attribute_policy_version:ATTRIBUTE_POLICY_VERSION,attribute_contract_schema:attributeSchemaFor(binding.phase),meaning_judgment_policy:meaningPolicyEnvelope(),created_at:new Date().toISOString(),...INVARIANTS};
 return store.json(`${prefix}/assessment-request.json`,request);
}
export function inspectAssessmentRequest(requestRef){
 verifyPin(requestRef);const q=read(requestRef.record_ref);exact(q,requestKeys);assert.equal(q.schema_version,'F01-HOST-ASSESSMENT-REQUEST-0.3');assert.ok(['live','local_simulation'].includes(q.execution_mode));assert.equal(q.origin,q.execution_mode==='live'?'live_host_ai':'synthetic_test');assert.equal(q.instructions,HOST_INSTRUCTIONS);assert.deepEqual(q.meaning_judgment_policy,meaningPolicyEnvelope());assert.equal(q.attribute_policy_version,ATTRIBUTE_POLICY_VERSION);assert.deepEqual(q.attribute_contract_schema,attributeSchemaFor(q.binding.phase));
 for(const [k,v] of Object.entries(INVARIANTS))assert.equal(q[k],v);exact(q.artifacts,['input','output','meaning_request','meaning_response']);
 const refs=[requestRef,...Object.values(q.artifacts)];refs.forEach(verifyPin);const raw=Object.fromEntries(Object.entries(q.artifacts).map(([k,r])=>[k,fs.readFileSync(r.record_ref)]));
 validateMeaningPolicyRequest(JSON.parse(raw.meaning_request));
 const binding=bindingFor({observation_id:q.binding.observation_id,case_id:q.binding.case_id,phase:q.binding.phase,logical_meaning_slot_id:q.binding.slot_id},raw.input,raw.output,raw.meaning_request,raw.meaning_response);assert.deepEqual(binding,q.binding);
 const expectedRoles=q.binding.phase==='generation'?['f01_generation','f01_meaning']:['f01_meaning'];assert.deepEqual(q.dispatches.map(d=>d.identity.role),expectedRoles);
 for(const d of q.dispatches){exact(d,['identity','transport','wire_binding']);verifyPin(d.transport);verifyPin(d.wire_binding);refs.push(d.transport,d.wire_binding);const wire=read(d.transport.record_ref),bound=read(d.wire_binding.record_ref);assert.equal(wire.execution_mode,q.execution_mode==='live'?'live':'simulation');assert.equal(wire.status,'completed');assert.equal(wire.turn_start_dispatch_count,1);assert.equal(bound.complete,true);assert.deepEqual(bound.identity,d.identity);assert.deepEqual(bound.transport_ref,d.transport);assert.equal(d.identity.observation_id,q.binding.observation_id);assert.equal(d.identity.logical_slot_id,q.binding.case_id);const expectedInput=d.identity.role==='f01_generation'?q.binding.input_sha256:q.binding.meaning_request_sha256;assert.equal(d.identity.input_sha256,expectedInput);assert.equal(wire.input_sha256,expectedInput);assert.equal(wire.received_input_sha256,expectedInput);assert.equal(bound.output_sha256,wire.output_sha256);assert.equal(wire.output_sha256,d.identity.role==='f01_generation'?q.binding.output_sha256:q.binding.meaning_response_sha256);}
 assert.equal(path.resolve(q.inbox),path.join(path.dirname(requestRef.record_ref),'host-submission.json'));assert.equal(path.resolve(q.producer_path),path.join(path.dirname(requestRef.record_ref),'host-producer.json'));
 return {q,refs,raw,input:JSON.parse(raw.input),output:JSON.parse(raw.output),meaningResponse:JSON.parse(raw.meaning_response)};
}
// Reuse the C30 checker for pending-issue shape/binding/reference validation.
// Publication has no checker gold. The waiter supplies it only for the held report.
function pendingConcernError(assessment,context,expected){
 if(assessment?.expectation_issue_pending==null)return null;
 try{checkAssessment(assessment,{binding:context.q.binding,input:context.input,output:context.output,meaningResponse:context.meaningResponse,expected,executionMode:context.q.execution_mode});}
 catch(error){if(error.code==='EXPECTATION_ISSUE_PENDING'&&error.expectationIssue)return error;throw error;}
 throw new Error('Pending concern was not held by the existing checker');
}
function validateMeaningRows(rows,context,hasPendingConcern=false){
 assert.ok(Array.isArray(rows));assert.deepEqual(rows.map(r=>r.criterion_id).sort(),Array.from({length:8},(_,i)=>`M0${i+1}`));
 for(const row of rows){exact(row,['criterion_id','status','public_reason','source_refs','output_refs','meaning_refs']);assert.ok(['supported','undetermined','disagreement'].includes(row.status));if(!hasPendingConcern&&(context.q.binding.phase==='generation'||row.criterion_id==='M06'))assert.equal(row.status,'supported','Unknown or disputed focal meaning row holds');assert.ok(text(row.public_reason));sourceRefs(context.input,row.source_refs);assert.ok(row.output_refs.length);row.output_refs.forEach(p=>pointerValue(context.output,p));const i=context.meaningResponse.ai_rows.findIndex(m=>m.criterion_id===row.criterion_id);assert.ok(row.meaning_refs.includes(`/ai_rows/${i}/reason`));row.meaning_refs.forEach(p=>pointerValue(context.meaningResponse,p));}
}
export function validateSubmission({requestRef,submissionRef}){
 const context=inspectAssessmentRequest(requestRef),{q}=context;verifyPin(submissionRef);assert.equal(path.resolve(submissionRef.record_ref),q.inbox);const s=read(submissionRef.record_ref);
 exact(s,['schema_version','origin','request_ref','producer_ref','assessment','meaning_rows','host_usage',...Object.keys(INVARIANTS)]);assert.equal(s.schema_version,'F01-HOST-ASSESSMENT-SUBMISSION-0.1');assert.equal(s.origin,q.origin,'Synthetic host record rejected by live route');assert.deepEqual(s.request_ref,requestRef);assert.equal(s.host_usage,null,'Usage remains unknown unless a future explicit measurement contract is installed');
 verifyPin(s.producer_ref);assert.equal(path.resolve(s.producer_ref.record_ref),q.producer_path);const p=read(s.producer_ref.record_ref);exact(p,['schema_version','origin','host_id','session_id','produced_at','request_ref','reviewed_refs','trust_boundary']);assert.equal(p.schema_version,'F01-HOST-PRODUCER-0.1');assert.equal(p.origin,q.origin);assert.ok(text(p.host_id)&&text(p.session_id));assert.equal(p.trust_boundary,'trusted_local_host_assertion');assert.deepEqual(p.request_ref,requestRef);assert.deepEqual(p.reviewed_refs,context.refs.slice(1));assert.ok(Number.isFinite(Date.parse(p.produced_at))&&Date.parse(p.produced_at)>=Date.parse(q.created_at));
 validateAssessmentVersion(s.assessment);assert.equal(s.assessment.origin,q.origin);assert.deepEqual(s.assessment.binding,q.binding);for(const [k,v] of Object.entries(INVARIANTS))assert.equal(s[k],v);const hasPendingConcern=pendingConcernError(s.assessment,context)!==null;validateMeaningRows(s.meaning_rows,context,hasPendingConcern);
 return {...context,assessment:s.assessment,submission:s,has_valid_pending_concern:hasPendingConcern,consumed_refs:[...context.refs,submissionRef,s.producer_ref]};
}
/** Writer never derives judgments or normalized attributes. The host supplies them. */
export function submitAssessment({requestRef,assessment,meaningRows,producer}){
 const {q,refs}=inspectAssessmentRequest(requestRef);exact(producer,['origin','host_id','session_id']);assert.equal(producer.origin,q.origin);assert.equal(assessment?.origin,q.origin);assert.deepEqual(assessment.binding,q.binding);
 const p={schema_version:'F01-HOST-PRODUCER-0.1',...producer,produced_at:new Date().toISOString(),request_ref:requestRef,reviewed_refs:refs.slice(1),trust_boundary:'trusted_local_host_assertion'};
 assert.equal(fs.existsSync(q.inbox),false,'Host submission is immutable');assert.equal(fs.existsSync(q.producer_path),false,'Host producer is immutable');
 publishExclusive(q.producer_path,bytes(p));const producerRef=descriptor(q.producer_path);
 publishExclusive(q.inbox,bytes({schema_version:'F01-HOST-ASSESSMENT-SUBMISSION-0.1',origin:q.origin,request_ref:requestRef,producer_ref:producerRef,assessment,meaning_rows:meaningRows,host_usage:null,...INVARIANTS}));
 const submissionRef=descriptor(q.inbox);validateSubmission({requestRef,submissionRef});return submissionRef;
}
export async function awaitAssessment({store,requestRef,gate,responder,pollMs=250,checkerExpected}){
 const {q}=inspectAssessmentRequest(requestRef);assert.ok(Number.isSafeInteger(pollMs)&&pollMs>=1&&pollMs<=1000);
 if(responder){assert.equal(q.execution_mode,'local_simulation','Live assessment injection forbidden');await responder(requestRef);}
 while(true){
  await gate('assessment_wait',{observation_id:q.binding.observation_id});verifyPin(requestRef);
  if(fs.existsSync(q.inbox)){
   // Capture submitted original bytes before parsing; malformed/partial records hold.
   const ref=store.register(descriptor(q.inbox),q.binding.observation_id);store.raw(`observations/${q.binding.observation_id}/submitted-host-original.bin`,fs.readFileSync(q.inbox));
   if(fs.existsSync(q.producer_path))store.register(descriptor(q.producer_path),q.binding.observation_id);
   const result=validateSubmission({requestRef,submissionRef:ref});for(const r of result.consumed_refs)store.register(r,q.binding.observation_id);
   if(result.has_valid_pending_concern){const error=pendingConcernError(result.assessment,result,checkerExpected);error.hostAssessment=structuredClone(result.assessment);error.hostSubmissionRef=ref;throw error;}
   return result;
  }
  await new Promise(resolve=>setTimeout(resolve,pollMs));
 }
}
