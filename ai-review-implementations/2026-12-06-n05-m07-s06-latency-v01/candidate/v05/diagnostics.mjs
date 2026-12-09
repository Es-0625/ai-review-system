// Private execution evidence only. None of these values is part of model input.
import {EvidenceError} from '../src/artifacts.mjs';
export const semanticLimit='not_established_by_automatic_checks';
export const comparisonScope='fixed_development_expectation';
export const triple=({route,target,exclusion_code})=>({route,target,exclusion_code});
export const statusOf=error=>error?.status==='failed'?'failed':error?.status==='unavailable'||['ENOENT','EACCES','EPERM'].includes(error?.code)?'unavailable':'failed';
export const combineStatus=states=>states.includes('failed')?'failed':states.every(s=>s==='passed')?'passed':'unavailable';
export function diagnostic({code,source_id=null,candidate_id=null,field,expected=null,actual=null,rule_ids=[],source_evidence=[]}){
 return {code,source_id,candidate_id,field,expected,actual,rule_ids:structuredClone(rule_ids),source_evidence:structuredClone(source_evidence),comparison_scope:comparisonScope,semantic_truth:semanticLimit};
}
export const sortDiagnostics=items=>items.sort((a,b)=>[a.source_id??'',a.candidate_id??'',a.field].join('\0').localeCompare([b.source_id??'',b.candidate_id??'',b.field].join('\0')));
// The same diagnostic may pass several private gates. Retain distinct failures
// while avoiding duplicate copies of an unchanged diagnostic at each layer.
export const mergeDiagnostics=(...groups)=>sortDiagnostics([...new Map(groups.flatMap(group=>group??[]).map(item=>[JSON.stringify(item),structuredClone(item)])).values()]);
export function failureDetails(error,{sourceId=null}={}){
 const status=statusOf(error),message=String(error?.message??error);
 const errors=[...new Set([...(error?.errors??[]),...(error?.preparation_errors??[]),message])];
 let diagnostics=mergeDiagnostics(error?.diagnostics);
 if(!diagnostics.length&&error?.asset_field)diagnostics=[diagnostic({code:status==='unavailable'?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH',source_id:error.source_id??sourceId,field:error.asset_field,expected:error.asset_ref??'readable exact pinned preparation assets',actual:message})];
 return {status,errors,diagnostics};
}
export function requirePassed(checked,message='Required validation did not pass'){
 if(checked.status==='passed')return checked;
 throw Object.assign(new EvidenceError(checked.errors?.join(' | ')||message,checked.status),{errors:structuredClone(checked.errors??[message]),diagnostics:mergeDiagnostics(checked.diagnostics),source_id:checked.source_id??null});
}
export function renderDiagnostics({status,errors=[],diagnostics=[]}){
 const lines=['# M07 0.5 private failure diagnostics','',`status=${status}; actual_model_calls=0 for local authored checks; user_final=not_run.`,
 'This is failure evidence, not an adopted assessment or a ready report. Fixed development agreement does not establish semantic truth. Excluded statements and their constraints remain binding.',''];
 for(const error of errors)lines.push('- '+error);
 for(const d of diagnostics){lines.push('',`## ${d.source_id??'unbound'} / ${d.candidate_id??'asset'} / ${d.field}`,'',`code=${d.code}`,`expected=${JSON.stringify(d.expected)}`,`actual=${JSON.stringify(d.actual)}`,`rule_ids=${d.rule_ids.join(', ')}`,`comparison_scope=${d.comparison_scope}`,`semantic_truth=${d.semantic_truth}`);for(const e of d.source_evidence)lines.push(`- ${e.document} ${e.pointer}: ${e.quote}`);}
 return lines.join('\n')+'\n';
}
