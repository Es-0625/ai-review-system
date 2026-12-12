// Private validation evidence. No value in this module is added to model input.
import {isDeepStrictEqual as equal} from 'node:util';
import {EvidenceError} from '../src/artifacts.mjs';
import {shapeErrors} from '../src/contracts.mjs';
import {readJSON} from './contracts.mjs';
export const semanticLimit='not_established_by_automatic_checks';
export const comparisonScope='fixed_development_expectation';
export const triple=({route,target,exclusion_code})=>({route,target,exclusion_code});
export const statusOf=error=>error?.status==='failed'?'failed':error?.status==='unavailable'||['ENOENT','EACCES','EPERM'].includes(error?.code)?'unavailable':'failed';
export const combineStatus=states=>states.includes('failed')?'failed':states.every(s=>s==='passed')?'passed':'unavailable';
export function diagnostic({code,source_id=null,candidate_id=null,field,expected=null,actual=null,expected_reason=null,actual_reason=null,related_candidate_ids=[],rule_ids=[],source_evidence=[]}){
 return {code,source_id,candidate_id,field,expected,actual,expected_reason,actual_reason,related_candidate_ids:[...new Set(related_candidate_ids)].sort(),rule_ids:structuredClone(rule_ids),source_evidence:structuredClone(source_evidence),comparison_scope:comparisonScope,semantic_truth:semanticLimit};
}
export const sortDiagnostics=items=>items.sort((a,b)=>[a.source_id??'',a.candidate_id??'',a.field].join('\0').localeCompare([b.source_id??'',b.candidate_id??'',b.field].join('\0')));
export const mergeDiagnostics=(...groups)=>sortDiagnostics([...new Map(groups.flatMap(group=>group??[]).map(item=>[JSON.stringify(item),structuredClone(item)])).values()]);
export function diagnosticCounts(diagnostics=[]){
 const ids=[...new Set(diagnostics.filter(d=>d.code.startsWith('ROUTING_')&&d.candidate_id!==null).map(d=>d.candidate_id))].sort();
 return {mismatch_candidate_ids:ids,mismatch_candidate_count:ids.length,group_mismatch_count:diagnostics.filter(d=>d.code==='ROUTING_GROUP_MISMATCH').length};
}
export const unknownSubjectCalls=()=>({validation_model_calls:0,subject_actual_model_calls:null,subject_call_status:'unknown'});
const retainedCalls=value=>value?.subject_call_status==='observed'&&Number.isSafeInteger(value.subject_actual_model_calls)&&value.subject_actual_model_calls>=0?{validation_model_calls:0,subject_actual_model_calls:value.subject_actual_model_calls,subject_call_status:'observed'}:unknownSubjectCalls();
/** A hash-bound execution-owned observation, independently tied to exact raw
 * bytes. Never read counts, counters or declarations from the model answer. */
export function readSubjectCallEvidence(evidenceRef=null,rawRef=null){
 if(evidenceRef===null)return unknownSubjectCalls();
 const check=(ok,message)=>{if(!ok)throw new EvidenceError('V08-SUBJECT-CALLS: '+message);};
 check(shapeErrors('Artifact',evidenceRef).length===0,'closed evidence descriptor required');
 const e=readJSON(evidenceRef),keys=['schema_version','record_kind','raw_response','subject_actual_model_calls','subject_call_status','source_kind'];
 check(e&&typeof e==='object'&&!Array.isArray(e)&&equal(Object.keys(e).sort(),keys.sort()),'closed execution-observation record required');
 check(e.schema_version==='N05-M07-SUBJECT-CALL-EVIDENCE-0.8'&&e.record_kind==='execution_observation','observation version/kind differs');
 check(['local_authored_no_dispatch','authored_synthetic_observation_not_live_runtime','observed_execution_evidence'].includes(e.source_kind),'execution-owned observation source required');
 check(shapeErrors('Artifact',e.raw_response).length===0&&equal(e.raw_response,rawRef),'observation must bind the exact subject raw descriptor');
 const count=e.subject_actual_model_calls;
 check(count===null||Number.isSafeInteger(count)&&count>=0,'observed count must be nonnegative or unknown');
 check(e.subject_call_status===(count===null?'unknown':'observed'),'unknown observation cannot become zero');
 check(e.source_kind!=='local_authored_no_dispatch'||count===0,'local no-dispatch observation must be zero');
 return {validation_model_calls:0,subject_actual_model_calls:count,subject_call_status:e.subject_call_status};
}
export function failureDetails(error,{sourceId=null}={}){
 const status=statusOf(error),message=String(error?.message??error),errors=[...new Set([...(error?.errors??[]),...(error?.preparation_errors??[]),message])];
 let diagnostics=mergeDiagnostics(error?.diagnostics);
 if(!diagnostics.length&&error?.asset_field)diagnostics=[diagnostic({code:status==='unavailable'?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH',source_id:error.source_id??sourceId,field:error.asset_field,expected:error.asset_ref??'readable exact pinned preparation assets',actual:message})];
 return {status,errors,diagnostics,...diagnosticCounts(diagnostics),...retainedCalls(error),subject_call_evidence:error?.subject_call_evidence??null};
}
export function requirePassed(checked,message='Required validation did not pass'){
 if(checked.status==='passed')return checked;
 throw Object.assign(new EvidenceError(checked.errors?.join(' | ')||message,checked.status),{errors:structuredClone(checked.errors??[message]),diagnostics:mergeDiagnostics(checked.diagnostics),source_id:checked.source_id??null,...diagnosticCounts(checked.diagnostics),...retainedCalls(checked),subject_call_evidence:checked.subject_call_evidence??null});
}
const fenced=content=>{const runs=content.match(/`+/g)??[],fence='`'.repeat(Math.max(3,...runs.map(s=>s.length+1)));return fence+'text\n'+content+'\n'+fence;};
export function renderDiagnostics({status,errors=[],diagnostics=[],validation_model_calls=0,subject_actual_model_calls=null,subject_call_status='unknown'}){
 const observed=subject_call_status==='observed'&&Number.isSafeInteger(subject_actual_model_calls)&&subject_actual_model_calls>=0;
 const calls=observed?subject_actual_model_calls:null,callStatus=observed?'observed':'unknown',counts=diagnosticCounts(diagnostics);
 const lines=['# M07 0.8 private validation diagnostics','',`status=${status}; validation_model_calls=${validation_model_calls}; subject_actual_model_calls=${calls}; subject_call_status=${callStatus}; user_final=not_run.`,
 `mismatch_candidate_count=${counts.mismatch_candidate_count}; group_mismatch_count=${counts.group_mismatch_count}.`,
 'This is validation evidence, not final meaning approval. Fixed development agreement does not establish semantic truth. Excluded statements and their constraints remain binding.',''];
 if(errors.length)lines.push(fenced(errors.join('\n')));
 for(const d of diagnostics){
  lines.push('',`## ${d.source_id??'unbound'} / ${d.candidate_id??'derived-or-asset'} / ${d.field}`,'',fenced([
   'code='+d.code,'expected='+JSON.stringify(d.expected),'actual='+JSON.stringify(d.actual),'expected_reason='+JSON.stringify(d.expected_reason),'actual_reason='+JSON.stringify(d.actual_reason),'related_candidate_ids='+JSON.stringify(d.related_candidate_ids??[]),'rule_ids='+JSON.stringify(d.rule_ids),'source_evidence='+JSON.stringify(d.source_evidence),'comparison_scope='+d.comparison_scope,'semantic_truth='+d.semantic_truth
  ].join('\n')));
 }
 return lines.join('\n')+'\n';
}
