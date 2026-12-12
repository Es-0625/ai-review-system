import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {failureDetails,mergeDiagnostics,combineStatus} from '../v05/diagnostics.mjs';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact} from '../src/artifacts.mjs';
import {strictParse,shapeErrors} from '../src/contracts.mjs';
import {validateReview} from '../src/review-validator.mjs';
import {loadSubject} from '../v05/contracts.mjs';
import {buildModelRequest} from '../v05/model-request.mjs';
import {inspectCatalog} from '../v05/catalog.mjs';
import {validateAssessment} from '../v05/validator.mjs';
import {inspectPolicyCoverage} from '../v05/coverage.mjs';
import {normalizeAssessment} from '../v05/normalize.mjs';
import {createScopedApprovalBinding,inspectScopedApproval} from '../v03/approval.mjs';
import {inspectControllerTransport as inspectWire} from '../controller-v03/evidence.mjs';
import {readComparisonTransport} from '../evaluation/comparison-evidence.mjs';
import {ROOT,PROTOCOL,requireValue,readJSON,loadControllerPlan,payloadBytes,subjectsOf} from './plan.mjs';

export const semanticLimit='not_established_by_automatic_checks';
export const sourceKind=mode=>mode==='live'?'model_transport':'local_transport';

/** Fresh and cached failures use the same independently re-read dispatch chain.
 * A consistent zero before dispatch and a known terminal failure remain known;
 * contradictory wrapper/source counts or modes cannot become reported calls. */
function inspectControllerAccountingDetailBody({transportRef,executionMode,roots=[ROOT]}){
 const observed=readComparisonTransport(transportRef,{roots}),wire=observed.record,kind=executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport',count=wire.turn_start_dispatch_count;
 requireValue(wire.schema_version==='N05-TRANSPORT-0.1'&&wire.execution_mode===executionMode&&observed.records.every(r=>r.kind===kind&&(r.execution_mode===undefined||r.execution_mode===executionMode)),'Controller transport mode/accounting contract differs','unavailable');
 requireValue(Number.isSafeInteger(count)&&count>=0&&observed.records.every(r=>Number.isSafeInteger(r.turn_start_dispatch_count)&&r.turn_start_dispatch_count===count),'Controller transport dispatch accounting is unknown or inconsistent','unavailable');
 requireValue(observed.records.filter(r=>r.schema_version==='N05-TRANSPORT-0.1').every(r=>r.actual_model_calls===(executionMode==='live'?count:0)&&r.simulated_model_calls===(executionMode==='simulation'?count:0)),'Controller transport call counters contradict dispatch/mode evidence','unavailable');
 return {dispatch_count:count,terminal_unknown:observed.terminal_unknown};
}

/** Private, execution-owned context. Only buildModelRequest is model-visible. */
export function controllerRequest({source,plan,executionMode,dataRef,requestRef}){
 const pinned=loadSubject(source.source_id);
 requireValue(equal(subjectsOf(source),subjectsOf(pinned)),'Execution subject differs from code-pinned subject');
 return {schema_version:'N05-M07-CONTROLLER-CONTEXT-0.5',protocol:'m07-0.5',criteria_version:PROTOCOL.criteria,meaning_version:PROTOCOL.meaning,source_id:pinned.source_id,source_kind:sourceKind(executionMode),execution_mode:executionMode,plan_sha256:plan.plan_sha256,scope:'fixed_output_m07_details_and_other_only',subjects:subjectsOf(pinned),request:requestRef,data_artifact:dataRef,assets:plan.assets,approval_binding:createScopedApprovalBinding(pinned)};
}
function inspectControllerRequestDetailBody({requestRef,contextRef,source,plan,executionMode,roots=[ROOT]}){
 const current=loadControllerPlan(plan.directory);requireValue(current.plan_sha256===plan.plan_sha256,'Controller plan changed during request');
 const pinned=current.sources.find(s=>s.source_id===source.source_id);requireValue(pinned&&equal(subjectsOf(pinned),subjectsOf(source)),'Caller subject differs from pinned plan');
 const request=readJSON(requestRef,roots),context=readJSON(contextRef,roots),body=buildModelRequest(pinned);
 requireValue(equal(request,body),'Public model request differs from exact current source/prompt/schema/catalog');
 requireValue(equal(context,controllerRequest({source:pinned,plan:current,executionMode,dataRef:context.data_artifact,requestRef})),'Private context source/protocol/mode/assets/policy/approval differs');
 requireValue(readArtifact(context.data_artifact,{roots}).equals(payloadBytes(pinned)),'Controller input bytes differ from exact public payload');
 inspectScopedApproval(context.approval_binding,pinned);
 const {input,output,catalog}=inspectCatalog(pinned),inputBytes=readArtifact(pinned.inputRef,{roots}),outputBytes=readArtifact(pinned.outputRef,{roots});
 const structural=validateReview({input,inputBytes,outputBytes,semanticCheck:{status:'passed',reason:'Structural source inspection only; current 0.5 relationship and fixed policy gates follow separately.',evidence_refs:[]}}),bad=structural.rows.filter(r=>r.required&&r.status!=='passed');
 requireValue(bad.length===0,'Original source structural/input-output binding failed: '+bad.map(r=>r.reason).join(' | '));
 return {request,context,...pinned,input,output,catalog,source_checks:structural.rows};
}
/** The shared 0.3 wire validator is version-neutral and verifies the exact N05
 * dispatch, acknowledgement, terminal, wrapper, output and persisted bytes. */
function inspectControllerTransportDetailBody({request,context,...args}){
 return inspectWire({...args,request:context??request});
}
function evaluateControllerAssessmentDetailBody({inspected,rawRef,roots=[ROOT]}){
 let relationship={status:'unavailable',errors:['Relationship validation has not run']},policy={status:'unavailable',errors:['Fixed policy coverage has not run'],unresolved_candidate_ids:[],catalog_gaps:[],semantic_truth:semanticLimit},catalog_gaps=[];
 try{
  const assessment=strictParse(readArtifact(rawRef,{roots}));
  if(Array.isArray(assessment.other_review?.catalog_gaps))catalog_gaps=structuredClone(assessment.other_review.catalog_gaps);
  // expectedRef is re-derived here. It is never accepted from an answer or caller.
  const pinned=loadSubject(inspected.source_id);requireValue(equal(subjectsOf(pinned),subjectsOf(inspected)),'Current pinned subject/private policy differs');
  const args={...pinned,input:inspected.input,output:inspected.output,assessment,approvalBinding:inspected.context.approval_binding};
  policy=inspectPolicyCoverage(args);
  relationship=validateAssessment(args);
  const status=[relationship.status,policy.status].includes('failed')?'failed':[relationship.status,policy.status].every(s=>s==='passed')?'passed':'unavailable';
  return {status,diagnostics:policy.diagnostics??[],errors:[...relationship.errors,...policy.errors],assessment:status==='passed'?normalizeAssessment(relationship.assessment):null,scoped_decisions:status==='passed'?relationship.scoped_decisions:null,relationship_validation:{status:relationship.status,errors:relationship.errors},policy_coverage:policy,catalog_gaps,semantic_truth:semanticLimit};
 }catch(error){const failure=failureDetails(error,{sourceId:inspected?.source_id});return {...failure,status:combineStatus([relationship.status,policy.status,failure.status]),errors:[...new Set([...(relationship.status==='failed'?relationship.errors:[]),...(policy.status==='failed'?policy.errors:[]),...failure.errors])],diagnostics:mergeDiagnostics(policy.diagnostics,failure.diagnostics),assessment:null,scoped_decisions:null,relationship_validation:relationship.status==='failed'?relationship:{status:failure.status,errors:failure.errors},policy_coverage:policy,catalog_gaps,semantic_truth:semanticLimit};}
}
export function controllerValidation({requestRef,contextRef,rawRef,transportRef,inspected,transport,result}){
 return {schema_version:'N05-M07-CONTROLLER-VALIDATION-0.5',validator_version:PROTOCOL.validator,protocol:'m07-0.5',source_kind:inspected.context.source_kind,request:requestRef,context:contextRef,raw_response:rawRef,transport_record:transportRef,subjects:subjectsOf(inspected),...result,source_checks:inspected.source_checks,transport_dependencies:transport.refs,actual_model_calls:transport.wire.actual_model_calls,simulated_model_calls:transport.wire.simulated_model_calls};
}
function inspectControllerEvidenceDetailBody({evidence,source,plan,executionMode,roots=[ROOT]}){
 try{
  requireValue(evidence?.request&&evidence.context&&evidence.raw_response&&evidence.validation&&evidence.transport_record,'Controller handoff request/context/raw/transport/validation missing','unavailable');
  for(const [name,ref] of Object.entries(evidence))requireValue(shapeErrors('Artifact',ref).length===0,'Invalid closed evidence descriptor '+name);
  const inspected=inspectControllerRequest({requestRef:evidence.request,contextRef:evidence.context,source,plan,executionMode,roots}),transport=inspectControllerTransport({transportRef:evidence.transport_record,rawRef:evidence.raw_response,context:inspected.context,plan,executionMode,roots});
  const result=evaluateControllerAssessment({inspected,rawRef:evidence.raw_response,roots});
  if(result.status!=='passed')return {...result,assessment:null,scoped_decisions:null,transport};
  const expected=controllerValidation({requestRef:evidence.request,contextRef:evidence.context,rawRef:evidence.raw_response,transportRef:evidence.transport_record,inspected,transport,result});
  requireValue(equal(readJSON(evidence.validation,roots),expected),'Stored controller validation differs from current raw/source/wire/relationship/policy/approval recomputation');
  return {...result,transport,source_checks:inspected.source_checks,candidates:inspected.catalog.candidates};
 }catch(error){return {...failureDetails(error,{sourceId:source?.source_id}),assessment:null,scoped_decisions:null,relationship_validation:{status:'unavailable',errors:['Required handoff dependency failed']},policy_coverage:{status:'unavailable',errors:['Required handoff dependency failed']},catalog_gaps:[],semantic_truth:semanticLimit};}
}

export function inspectControllerAccounting(...args){return detailSync('wire.accounting',()=>inspectControllerAccountingDetailBody(...args));}

export function inspectControllerRequest(...args){return detailSync('source.request',()=>inspectControllerRequestDetailBody(...args));}

export function inspectControllerTransport(...args){return detailSync('wire.validate',()=>inspectControllerTransportDetailBody(...args));}

export function evaluateControllerAssessment(...args){return detailSync('assessment.evaluate',()=>evaluateControllerAssessmentDetailBody(...args));}

export function inspectControllerEvidence(...args){return detailSync('slot.evidence',()=>inspectControllerEvidenceDetailBody(...args));}
