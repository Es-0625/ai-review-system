// A derived analysis/display copy only. Never deduplicate, fill missing data,
// rewrite semantics, or replace raw bytes. Validation decides acceptance.
const cmp=(a,b)=>a<b?-1:a>b?1:0;
const dimensions=['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent','physical_identity','source_conflict','other'];
const dim=(a,b)=>dimensions.indexOf(a)-dimensions.indexOf(b);
const ev=refs=>refs.sort((a,b)=>cmp(JSON.stringify([a.document,a.pointer,a.quote]),JSON.stringify([b.document,b.pointer,b.quote])));
export function normalizeAssessment(value){
 const a=structuredClone(value);
 a.other_review.decisions.sort((x,y)=>cmp(x.candidate_id,y.candidate_id));
 for(const gap of a.other_review.catalog_gaps)ev(gap.evidence);
 a.uncertainties.sort((x,y)=>dim(x.dimension,y.dimension));
 a.provisional_summary.uncertainty_dimensions.sort(dim);
 for(const row of a.uncertainties){
  ev(row.evidence);
  if(row.dimension==='other'){
   for(const item of row.items){item.candidate_ids.sort(cmp);ev(item.evidence);}
   row.items.sort((x,y)=>cmp(JSON.stringify(x.candidate_ids),JSON.stringify(y.candidate_ids)));
  }
 }
 for(const field of [a.first_action,a.mandatory_method,a.explicit_future_comparison_proposal,a.future_comparison_intent,a.purposes.physical_identity,a.purposes.transformation])ev(field.evidence);
 return a;
}
