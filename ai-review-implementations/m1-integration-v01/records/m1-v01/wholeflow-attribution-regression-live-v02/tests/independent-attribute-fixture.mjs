// Hand-authored local host fixture: no checker expectation or case-to-answer table is read.
import crypto from 'node:crypto';
import {ATTRIBUTE_POLICY_VERSION,ASSESSMENT_VERSION} from '../attribute-policy.mjs';
import {inspectAssessmentRequest} from '../host-assessment.mjs';
export function independentNoAttributionDraft(requestRef){
 const {q,input,output,meaningResponse}=inspectAssessmentRequest(requestRef);
 const note=input.sources.find(s=>s.id==='U101').lines.map(l=>l.text).join('\n');
 if(note!=='개인용 문서 정리 도구를 검토해줘. 입력은 텍스트 메모야.')throw new Error('This explicit local fixture only covers the no-attribution source; not a general semantic classifier.');
 const ref={source_id:'U101',line_start:1,line_end:1},common={source_id:'U100',line_start:1,line_end:5},m6=meaningResponse.ai_rows.findIndex(r=>r.criterion_id==='M06');
 const evidence=(source_refs=[ref],output_refs=['/summary/background/0/text'])=>({status:'supported',public_reason:'Hand-authored synthetic correspondence for this local source only; not actual AI accuracy.',source_refs,output_refs,meaning_refs:['/ai_rows/'+m6+'/reason']});
 return {producer:{origin:'synthetic_test',host_id:'independent-local-fixture',session_id:crypto.randomUUID()},
 assessment:{schema_version:ASSESSMENT_VERSION,attribute_policy_version:ATTRIBUTE_POLICY_VERSION,authority:'AI-provisional',origin:'synthetic_test',status:'determined',binding:q.binding,material_issue:false,public_reason:'The source specifies use and input type only. These explicit local fixture values were authored without checker gold.',observed_attributes:{authorship:'unspecified',ownership:'not_established',use_permission:'not_established',source:'not_established'},
 checks:{meaning_reason_source:evidence(),must_preserve:evidence(),unsupported_assertions:{...evidence([common,ref],['/summary','/unknowns','/completion','/decision','/next_action','/questions','/scope']),coverage:'entire_output',finding:'none_found'},
 nonblocking_task:{...evidence([{source_id:'U100',line_start:5,line_end:5}],['/unknowns/0']),semantic_relation:'later_comparison_not_current_blocker'},
 readiness_reason:evidence([common],['/scope','/completion','/decision','/questions','/next_action'])}},
 meaningRows:meaningResponse.ai_rows.map((r,i)=>({criterion_id:r.criterion_id,status:'supported',public_reason:'Synthetic reason/source fixture, not a real model judgment.',source_refs:r.source_refs,output_refs:r.output_refs,meaning_refs:['/ai_rows/'+i+'/reason']}))};
}
