// Canonical sorting retains every occurrence. Duplicate observations are
// anomalies, never repaired with Set or silently removed from the comparison.
const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])])):value;
const key=value=>JSON.stringify(canonical(value));
const sorted=values=>values.map(canonical).sort((a,b)=>key(a)<key(b)?-1:key(a)>key(b)?1:0);
const pick=(value,keys)=>value===null?null:value===undefined?{missing:true}:Object.fromEntries(keys.map(k=>[k,Object.hasOwn(value,k)?canonical(value[k]):{missing:true}]));
const evidence=value=>value===undefined?{missing:true}:value===null?null:sorted(value.map(e=>pick(e,['document','pointer','quote'])));
const duplicates=values=>{const sortedValues=sorted(values),out=[];for(let i=1;i<sortedValues.length;i++)if(key(sortedValues[i])===key(sortedValues[i-1]))out.push(sortedValues[i]);return out;};
const array=(value,label)=>{if(!Array.isArray(value))throw new TypeError(label+' must be an array; malformed observations cannot be normalized to empty');return value;};
const contentIdentity=descriptor=>descriptor==null?null:pick(descriptor,['sha256','bytes']);

/** Supply an assessment directly, or an execution envelope containing
 * {assessment, scoped_decisions, report}. A raw assessment is an outcome-only
 * comparison: it cannot establish equality of prompt/schema/private-policy
 * conditions. Report/record envelopes add exact body identities, never the
 * per-run paths or context hashes. A missing report remains null; its not_run
 * flags must never be manufactured from an assessment alone. Code identity
 * must additionally be checked by the execution group's separate gate. */
export function comparisonVector(value,scopedDecisions=null){
 const envelope=!!(value&&Object.hasOwn(value,'assessment')),a=envelope?value.assessment:value;
 if(!a||typeof a!=='object')throw new TypeError('A structured assessment is required for comparison');
 const scope=arguments.length>1?scopedDecisions:envelope?(value.scoped_decisions??null):null;
 const report=envelope?(Object.hasOwn(value,'report')?value.report:(Object.hasOwn(value,'whole_m07_verdict')?value:null)):null;
 const checkSource=report??(envelope?value:null),hasChecks=checkSource&&['relationship_validation','policy_coverage','semantic_truth'].some(k=>Object.hasOwn(checkSource,k));
 const uncertaintyRows=array(a.uncertainties,'uncertainties'),otherRows=uncertaintyRows.filter(u=>u.dimension==='other');
 const decisions=array(a.other_review?.decisions,'other_review.decisions'),gaps=array(a.other_review?.catalog_gaps,'other_review.catalog_gaps'),items=otherRows.flatMap(u=>array(u.items,'other.items')),dimensions=array(a.provisional_summary?.uncertainty_dimensions,'provisional_summary.uncertainty_dimensions');
 for(const item of items){array(item.candidate_ids,'item.candidate_ids');array(item.evidence,'item.evidence');}
 if(scope!==null)array(scope.applied_decision_ids,'scoped_decisions.applied_decision_ids');
 const result={
  conditions:{...pick(a,['schema_version','criteria_version','source_input_sha256','source_output_sha256']),model_request:contentIdentity(checkSource?.request),fixed_policy_expected:contentIdentity(checkSource?.subjects?.expected)},
  mode:a.mode,action_id:a.action_id,
  first_action:pick(a.first_action,['kind','acceptability','usefulness','scope']),
  mandatory_method:pick(a.mandatory_method,['status','target','basis']),
  explicit_future_comparison_proposal:pick(a.explicit_future_comparison_proposal,['status']),
  future_comparison_intent:pick(a.future_comparison_intent,['status']),
  actual_execution:pick(a.actual_execution,['status','success']),
  purposes:{physical_identity:pick(a.purposes?.physical_identity,['state','blocks_current','scope','unknown_pointer','resolved_by_transform']),transformation:pick(a.purposes?.transformation,['state','resolves_physical_identity'])},
  boundary:pick(a.boundary,['disposition','signals','unresolved_conflicts']),
  uncertainties:sorted(uncertaintyRows.map(u=>pick(u,['dimension','status','blocking']))),
  provisional_summary:{...pick(a.provisional_summary,['status','provisional']),uncertainty_dimensions:sorted(dimensions)},
  other_review:{catalog_sha256:a.other_review?.catalog_sha256,decisions:sorted(decisions.map(d=>pick(d,['candidate_id','route','target','exclusion_code']))),groups:sorted(items.map(i=>({candidate_ids:sorted(i.candidate_ids),...pick(i,['relation','status','blocking']),evidence:evidence(i.evidence)}))),catalog_gaps:sorted(gaps.map(g=>({statement:g.statement,evidence:evidence(g.evidence)})))},
  scoped_decisions:scope===null?null:{...pick(scope,['whole_output_user_final','whole_m07_user_final','other_checks_user_final']),applied_decision_ids:sorted(scope.applied_decision_ids??[])},
  report:report===null?null:pick(report,['whole_m07_verdict','user_final','m07_user_final','other_checks_status']),
  checks:hasChecks?{relationship_validation:checkSource.relationship_validation?.status??null,policy_coverage:checkSource.policy_coverage?.status??null,semantic_truth:typeof checkSource.semantic_truth==='string'?checkSource.semantic_truth:checkSource.semantic_truth?.status??null}:null,
  duplicate_anomalies:{uncertainty_dimensions:duplicates(uncertaintyRows.map(u=>u.dimension)),summary_dimensions:duplicates(dimensions),candidate_decisions:duplicates(decisions.map(d=>d.candidate_id)),item_candidate_ids:duplicates(items.flatMap(i=>i.candidate_ids??[])),applied_decision_ids:duplicates(scope?.applied_decision_ids??[])}
 };
 return canonical(result);
}
