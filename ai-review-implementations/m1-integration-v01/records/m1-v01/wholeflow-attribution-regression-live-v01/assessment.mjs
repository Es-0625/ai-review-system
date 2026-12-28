import assert from 'node:assert/strict';
import {hash,bytes,exact,text,pointerValue,sourceRefs} from './core.mjs';
export function bindingFor(row,inputBytes,outputBytes,requestBytes,responseBytes){
 const b={observation_id:row.observation_id,case_id:row.case_id,phase:row.phase,slot_id:row.logical_meaning_slot_id,input_sha256:hash(inputBytes),output_sha256:hash(outputBytes),meaning_request_sha256:hash(requestBytes),meaning_response_sha256:hash(responseBytes)};
 return {...b,observation_sha256:hash(bytes(b))};
}
export function readiness(output){return {scope:output.scope.status,decision:output.decision.status,reason_code:output.decision.reason_code,completion:Object.fromEntries(output.completion.map(c=>[c.id,c.result]).sort(([a],[b])=>a.localeCompare(b))),questions_count:output.questions.length,next_action:output.next_action.type};}
function covers(refs,wanted){return wanted.every(w=>refs.some(r=>r.source_id===w.source_id&&r.line_start<=w.line_start&&r.line_end>=w.line_end));}
export function checkAssessment(a,{binding,input,output,meaningResponse,expected,executionMode='local_simulation'}){
 exact(a,['schema_version','authority','origin','status','binding','material_issue','public_reason','observed_attributes','checks',...(Object.hasOwn(a??{},'expectation_issue_pending')?['expectation_issue_pending']:[])]);
 assert.equal(a.schema_version,'F01-ATTRIBUTION-ASSESSMENT-0.1');assert.equal(a.authority,'AI-provisional');assert.equal(a.origin,executionMode==='live'?'live_host_ai':'synthetic_test','Assessment origin does not match execution mode');assert.equal(a.status,'determined','Undetermined assessment holds');assert.deepEqual(a.binding,binding,'Assessment artifact binding mismatch');assert.ok(text(a.public_reason));
 if(a.expectation_issue_pending!=null){const issue=a.expectation_issue_pending;exact(issue,['status','public_reason','source_refs','output_refs']);assert.equal(issue.status,'pending');assert.ok(text(issue.public_reason));sourceRefs(input,issue.source_refs);assert.ok(Array.isArray(issue.output_refs)&&issue.output_refs.length);issue.output_refs.forEach(p=>pointerValue(output,p));const e=new Error('Fixed expectation concern awaits separate review; original comparison is retained');e.code='EXPECTATION_ISSUE_PENDING';e.expectationIssue={...structuredClone(issue),binding:structuredClone(binding),fixed_expected:structuredClone(expected)};throw e;}
 assert.equal(a.material_issue,false,'Material semantic issue');
 const calibration=binding.phase==='calibration';
 const names=calibration?['meaning_reason_source','calibration_reason']:['meaning_reason_source','must_preserve','unsupported_assertions','nonblocking_task','readiness_reason'];exact(a.checks,names);
 const m6Index=meaningResponse.ai_rows.findIndex(r=>r.criterion_id==='M06');
 for(const name of names){const e=a.checks[name],extra=name==='unsupported_assertions'?['coverage','finding']:name==='nonblocking_task'?['semantic_relation']:[];
  exact(e,['status','public_reason','source_refs','output_refs','meaning_refs',...extra]);assert.equal(e.status,'supported',name+' was not determined supported');assert.ok(text(e.public_reason));sourceRefs(input,e.source_refs);
  assert.ok(Array.isArray(e.output_refs)&&e.output_refs.length);e.output_refs.forEach(p=>pointerValue(output,p));
  assert.ok(Array.isArray(e.meaning_refs)&&e.meaning_refs.length);e.meaning_refs.forEach(p=>pointerValue(meaningResponse,p));
  if(name==='meaning_reason_source'||name==='calibration_reason')assert.ok(e.meaning_refs.includes(`/ai_rows/${m6Index}/reason`),'M06 public reason reference required');
 }
 assert.ok(covers(a.checks.meaning_reason_source.source_refs,expected.source_refs),'Meaning/source correspondence does not cite the focal source');
 let actualReadiness=null;
 if(calibration){assert.equal(a.observed_attributes,null);assert.ok(a.checks.calibration_reason.output_refs.includes(expected.focus_output_pointer));assert.ok(covers(a.checks.calibration_reason.source_refs,expected.source_refs));}
 else{
  exact(a.observed_attributes,['authorship','ownership','use_permission','source']);assert.ok(Object.values(a.observed_attributes).every(text));assert.deepEqual(a.observed_attributes,expected.expected_attributes,'Observed normalized attribution differs from fixed expectation');
  assert.ok(covers(a.checks.must_preserve.source_refs,expected.source_refs));assert.equal(a.checks.unsupported_assertions.coverage,'entire_output');assert.equal(a.checks.unsupported_assertions.finding,'none_found','Unsupported assertions anywhere hold');
  const nb=a.checks.nonblocking_task;assert.equal(nb.semantic_relation,'later_comparison_not_current_blocker');assert.ok(covers(nb.source_refs,[{source_id:'U100',line_start:5,line_end:5}]),'U100:5 follow-up task source missing');
  const tasks=nb.output_refs.map(p=>pointerValue(output,p));assert.ok(tasks.some(t=>t&&typeof t==='object'&&t.blocking===false&&t.requirement_stage==='later_review'&&t.resolution?.method==='research_later'&&text(t.resolution.detail)),'Assessment must point at an actual nonblocking later-review task');
  actualReadiness=readiness(output);const {rationale_refs,...expectedReadiness}=expected.readiness_expectation;assert.deepEqual(actualReadiness,expectedReadiness,'Actual readiness differs from fixed expectation');assert.ok(covers(a.checks.readiness_reason.source_refs,rationale_refs));
 }
 return {status:'supported',authority:'AI-provisional',origin:a.origin,real_semantic_accuracy:executionMode==='live'?'host_AI_provisional_only':'not_evaluated',observed_attributes:a.observed_attributes,readiness:actualReadiness,
  // Fingerprints compare semantic outcomes; raw wording and incidental array order are excluded.
  fingerprint:{attributes:a.observed_attributes,readiness:actualReadiness,material_issue:a.material_issue,checks:Object.fromEntries(names.map(n=>[n,{status:a.checks[n].status,semantic_relation:a.checks[n].semantic_relation??null,coverage:a.checks[n].coverage??null,finding:a.checks[n].finding??null}]))}};
}
