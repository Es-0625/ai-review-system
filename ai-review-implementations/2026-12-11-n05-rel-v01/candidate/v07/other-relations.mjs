import {isDeepStrictEqual as equal} from 'node:util';
import {citationErrors,evidenceSet} from './catalog.mjs';
export const existingTargets=['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent','physical_identity','source_conflict','actual_execution','transformation'];
export const exclusionCodes=['not_open','provenance_only','outside_relevance','hypothetical_extension'];
export const aggregate=items=>items.some(x=>x.blocking===true)?true:items.some(x=>x.blocking===null)?null:false;
export function inspectOtherRelations({catalog,catalogRef,input,output,assessment:a}){
 const errors=[],add=(ok,msg)=>{if(!ok)errors.push('V07-OTHER: '+msg);};
 const r=a.other_review,candidates=new Map(catalog.candidates.map(c=>[c.candidate_id,c])),decisions=new Map();
 add(r.catalog_sha256===catalogRef.sha256,'catalog hash differs');
 for(const d of r.decisions){
  add(candidates.has(d.candidate_id),'unknown candidate '+d.candidate_id);
  add(!decisions.has(d.candidate_id),'duplicate candidate decision '+d.candidate_id);decisions.set(d.candidate_id,d);
  add(d.route==='existing'?existingTargets.includes(d.target)&&d.exclusion_code===null:d.route==='excluded'?d.target===null&&exclusionCodes.includes(d.exclusion_code):d.target===null&&d.exclusion_code===null,'route fields disagree '+d.candidate_id);
 }
 add(decisions.size===candidates.size&&[...candidates.keys()].every(id=>decisions.has(id)),'candidate decisions must be exhaustive');
 const included=r.decisions.filter(d=>['other','undetermined'].includes(d.route)).map(d=>d.candidate_id);
 const rows=a.uncertainties.filter(u=>u.dimension==='other'),row=rows[0],items=row?.items??[];
 add(rows.length===(included.length?1:0),'exactly one other row iff included or undetermined');
 const seen=new Set();
 for(const item of items){
  add(new Set(item.candidate_ids).size===item.candidate_ids.length,'duplicate candidate in item');
  for(const id of item.candidate_ids){
   add(!seen.has(id),'candidate repeated across items '+id);seen.add(id);
   const d=decisions.get(id);add(d&&['other','undetermined'].includes(d.route),'item requires included decision '+id);
   add(d?.route==='undetermined'?item.relation==='relation_undetermined':item.relation!=='relation_undetermined','undetermined route/relation must agree '+id);
  }
  add(item.relation==='current_dependency'?[true,null].includes(item.blocking):item.relation==='relation_undetermined'?item.blocking===null:item.blocking===false,'relation/blocking disagree');
  add(item.status==='open','item must remain open');
  const refs=item.candidate_ids.flatMap(id=>candidates.get(id)?.evidence??[]);
  add(equal(evidenceSet(item.evidence),evidenceSet(refs)),'item evidence must exactly preserve candidate citation union');
  errors.push(...citationErrors(item.evidence,input,output,'item'));
 }
 add(equal([...seen].sort(),[...included].sort()),'included candidate coverage differs');
 if(row){
  add(row.status==='open'&&row.blocking===aggregate(items),'row aggregate must preserve true > null > false');
  add(equal(evidenceSet(row.evidence),evidenceSet(items.flatMap(i=>i.evidence))),'row citation union differs');
  errors.push(...citationErrors(row.evidence,input,output,'other row'));
  add(!(items.some(i=>i.relation==='current_dependency'&&i.blocking===true)&&a.boundary.disposition==='proceed_to_validation'),'current blocker contradicts original proceed boundary; never rewrite original');
 }
 for(const gap of r.catalog_gaps)errors.push(...citationErrors(gap.evidence,input,output,'catalog gap'));
 return errors;
}
