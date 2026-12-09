import {dirname,join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,readPath,sha256} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {validateReview} from '../src/review-validator.mjs';
import {validateAssessment} from '../v03/validator.mjs';
import {createScopedApprovalBinding,inspectScopedApproval} from '../v03/approval.mjs';
import {readComparisonTransport} from '../evaluation/comparison-evidence.mjs';
import {ROOT,PROTOCOL,requireValue,readJSON,loadControllerPlan,payloadBytes,instructionsFor} from './plan.mjs';

export function controllerRequest({source,plan,executionMode,dataRef,approvalBinding=null}){
 const binding=approvalBinding??createScopedApprovalBinding(source);
 return {schema_version:'N05-M07-CONTROLLER-REQUEST-0.3',criteria_version:PROTOCOL.criteria,meaning_version:PROTOCOL.meaning,source_kind:executionMode==='live'?'model_transport':'local_transport',execution_mode:executionMode,plan_sha256:plan.plan_sha256,subjects:{input:source.inputRef,output:source.outputRef},data_artifact:dataRef,assets:plan.assets,prompt_text:plan.prompt_text,output_schema:plan.outputSchema,approval_binding:binding};
}
export function inspectControllerRequest({requestRef,source,plan,executionMode,roots=[ROOT]}){
 const current=loadControllerPlan(plan.directory);requireValue(current.plan_sha256===plan.plan_sha256,'Controller plan changed during request');
 const request=readJSON(requestRef,roots);
 requireValue(equal(request,controllerRequest({source,plan:current,executionMode,dataRef:request.data_artifact,approvalBinding:request.approval_binding})),'Controller request source/protocol/mode/prompt/schema/approval differs');
 requireValue(readArtifact(request.data_artifact,{roots}).equals(payloadBytes(source)),'Controller input bytes differ from exact original subjects');
 inspectScopedApproval(request.approval_binding,source);
 const inputBytes=readArtifact(source.inputRef,{roots}),outputBytes=readArtifact(source.outputRef,{roots}),input=strictParse(inputBytes),output=strictParse(outputBytes);
 const structural=validateReview({input,inputBytes,outputBytes,semanticCheck:{status:'passed',reason:'Structural source inspection only; current 0.3 evidence is validated separately.',evidence_refs:[]}});
 const bad=structural.rows.filter(r=>r.required&&r.status!=='passed');requireValue(bad.length===0,'Original source structural/input-output binding failed: '+bad.map(r=>r.reason).join(' | '));
 return {request,input,output,inputRef:source.inputRef,outputRef:source.outputRef,source_checks:structural.rows};
}
export function inspectControllerTransport({transportRef,rawRef,request,plan,executionMode,roots=[ROOT]}){
 const observation=readComparisonTransport(transportRef,{roots}),wire=observation.record,bytes=readArtifact(request.data_artifact,{roots}),raw=readArtifact(rawRef,{roots}),instructions=instructionsFor(plan),wrapper=Buffer.concat([Buffer.from(`INPUT_SHA256=${sha256(bytes)}\n\n`),bytes]);
 requireValue(!observation.terminal_unknown,'Transport dispatch/terminal remains unknown','unavailable');
 requireValue(wire.schema_version==='N05-TRANSPORT-0.1'&&wire.kind===(executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport')&&wire.execution_mode===executionMode,'Controller transport mode differs');
 requireValue(wire.status==='completed'&&wire.record_persisted===true&&wire.output_persisted===true&&wire.output_present===true&&wire.runner_invoked===true&&wire.automatic_retries===0,'Transport completion/persistence incomplete');
 requireValue(wire.input_sha256===sha256(bytes)&&wire.received_input_sha256===sha256(bytes)&&wire.wrapper_input_sha256===sha256(wrapper)&&wire.instructions_sha256===sha256(instructions)&&wire.output_sha256===sha256(raw),'Transport input/raw/prompt hashes differ');
 requireValue(wire.turn_start_dispatch_count===1&&wire.turn_start_acknowledged_count===1&&wire.start_uncertain===false&&wire.actual_model_calls===(executionMode==='live'?1:0)&&wire.simulated_model_calls===(executionMode==='simulation'?1:0),'Transport dispatch/acknowledgement/count differs');
 const source=readJSON(wire.source_transport_record,roots);
 requireValue(source.kind===(executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport'),'Source wire mode differs from controller execution mode');
 requireValue(source.status==='completed'&&source.turn_start_dispatch_count===1&&source.turn_start_acknowledged_count===1&&source.terminal_event_observed===true&&source.start_uncertain===false&&source.output_sha256===sha256(raw)&&source.automatic_retries===0,'Source wire terminal/output/count differs');
 const refs=[...observation.refs];
 for(const [name,expected] of [['model-input.raw.json',bytes],['request-wrapper.raw.txt',wrapper],['instructions.txt',Buffer.from(instructions)],['output.raw.json',raw]]){
  const observed=readPath(join(dirname(transportRef.record_ref),name),{roots});requireValue(observed.bytes.equals(expected),'Persisted transport bytes differ: '+name);refs.push(observed.descriptor);
 }
 if(executionMode==='live'){
  requireValue(source.kind==='codex_app_server_transport'&&source.probe_only===false,'Live controller requires actual inference transport, not probe/local evidence');
  const runtime=wire.runtime_observation;requireValue(runtime?.kind==='isolated_runtime_observation'&&runtime.probe_only===false&&runtime.evaluation_model_calls===1&&runtime.isolation?.cleanup_status==='passed'&&runtime.isolation?.source_auth_unchanged===true,'Live runtime observation incomplete');
  const base=dirname(wire.source_transport_record.record_ref),inv=readPath(join(base,'invocation.json'),{roots}),invocation=strictParse(inv.bytes);
  requireValue(invocation.input_sha256===sha256(wrapper)&&invocation.instructions_sha256===sha256(instructions),'Actual invocation bytes differ');refs.push(inv.descriptor);
  const sent=readPath(join(base,'stdin.raw.jsonl'),{roots}),messages=sent.bytes.toString('utf8').trim().split(/\r?\n/).filter(Boolean).map(s=>strictParse(Buffer.from(s))),turns=messages.filter(m=>m.method==='turn/start'),threads=messages.filter(m=>m.method==='thread/start');
  requireValue(turns.length===1&&turns[0].params.input?.length===1&&turns[0].params.input[0].text===wrapper.toString('utf8')&&threads.length===1&&threads[0].params.baseInstructions===instructions,'Actual sent model/prompt bytes differ');refs.push(sent.descriptor);
 }
 return {wire,refs};
}
export function controllerValidation({requestRef,rawRef,transportRef,inspected,transport,result}){
 return {schema_version:'N05-M07-CONTROLLER-VALIDATION-0.3',validator_version:PROTOCOL.validator,request:requestRef,raw_response:rawRef,transport_record:transportRef,subjects:inspected.request.subjects,status:result.status,errors:result.errors,assessment:result.assessment,scoped_decisions:result.scoped_decisions,source_checks:inspected.source_checks,transport_dependencies:transport.refs,actual_model_calls:transport.wire.actual_model_calls,simulated_model_calls:transport.wire.simulated_model_calls,semantic_truth:result.semantic_truth};
}
export function inspectControllerEvidence({evidence,source,plan,executionMode,roots=[ROOT]}){
 try{
  requireValue(evidence?.request&&evidence.raw_response&&evidence.validation&&evidence.transport_record,'Controller handoff request/raw/transport/validation missing','unavailable');
  const inspected=inspectControllerRequest({requestRef:evidence.request,source,plan,executionMode,roots}),transport=inspectControllerTransport({transportRef:evidence.transport_record,rawRef:evidence.raw_response,request:inspected.request,plan,executionMode,roots});
  const assessment=strictParse(readArtifact(evidence.raw_response,{roots})),result=validateAssessment({...inspected,assessment,approvalBinding:inspected.request.approval_binding});
  requireValue(result.status==='passed',result.errors.join(' | '),result.status);
  const expected=controllerValidation({requestRef:evidence.request,rawRef:evidence.raw_response,transportRef:evidence.transport_record,inspected,transport,result});
  requireValue(equal(readJSON(evidence.validation,roots),expected),'Stored controller validation differs from current raw/source/wire/approval recomputation');
  return {status:'passed',assessment:result.assessment,scoped_decisions:result.scoped_decisions,transport,source_checks:inspected.source_checks};
 }catch(error){return {status:error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed',errors:[error.message],assessment:null,scoped_decisions:null};}
}
