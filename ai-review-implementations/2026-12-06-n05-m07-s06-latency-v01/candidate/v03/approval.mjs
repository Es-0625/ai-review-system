import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact} from '../src/artifacts.mjs';
import {ROOT,loadApprovedEvidence,readJSON,requireValue,resolveString} from './contracts.mjs';

function subjectRow(evidence,inputRef,outputRef){
 return evidence.sources.find(row=>row.input.sha256===inputRef.sha256&&row.input.bytes===inputRef.bytes&&row.output.sha256===outputRef.sha256&&row.output.bytes===outputRef.bytes&&row.scoped_application!==null)??null;
}
export function createScopedApprovalBinding({inputRef,outputRef}){
 readArtifact(inputRef,{roots:[ROOT]});readArtifact(outputRef,{roots:[ROOT]});
 const {refs,evidence}=loadApprovedEvidence(),row=subjectRow(evidence,inputRef,outputRef);
 if(!row)return null;
 return {schema_version:'N05-M07-SCOPED-BINDING-0.3',...refs,subjects:{input_sha256:inputRef.sha256,output_sha256:outputRef.sha256},decision_ids:structuredClone(row.scoped_application.decision_ids)};
}
export function inspectScopedApproval(binding,{inputRef,outputRef}){
 if(binding===null)return null;
 requireValue(binding&&typeof binding==='object'&&!Array.isArray(binding),'Explicit approval binding is malformed');
 // A supplied missing/forged approval is an error, never the normal no-approval path.
 for(const key of ['approval','evidence','user_message','criteria'])readArtifact(binding[key],{roots:[ROOT]});
 const expected=createScopedApprovalBinding({inputRef,outputRef});
 requireValue(expected!==null&&equal(binding,expected),'Explicit scoped approval does not match exact original subjects/current evidence/decision scope');
 const {approval,evidence}=loadApprovedEvidence(),row=subjectRow(evidence,inputRef,outputRef);
 const input=readJSON(inputRef),output=readJSON(outputRef);
 for(const ref of row.evidence){
  const target=ref.file.sha256===inputRef.sha256&&ref.file.bytes===inputRef.bytes?input:ref.file.sha256===outputRef.sha256&&ref.file.bytes===outputRef.bytes?output:null;
  const resolved=target&&resolveString(target,ref.pointer);
  requireValue(resolved&&typeof ref.quote==='string'&&ref.quote.trim()&&resolved.value.includes(ref.quote),'Approved source pointer/quote does not match exact bound original');
 }
 return {authority:'execution_owned_scoped_decisions',rules:structuredClone(approval.decision_ids),applied_decision_ids:structuredClone(row.scoped_application.decision_ids),binding:structuredClone(expected),approved_issues:structuredClone(row.scoped_application),physical_identity:structuredClone(row.N001),whole_output_user_final:'not_run',whole_m07_user_final:'not_run',other_checks_user_final:'not_run',new_model_evaluation:'not_run'};
}
