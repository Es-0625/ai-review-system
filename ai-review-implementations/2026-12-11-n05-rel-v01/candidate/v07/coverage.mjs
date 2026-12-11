import {isDeepStrictEqual as equal} from 'node:util';
import {inspectCatalog} from './catalog.mjs';
import {inspectOtherRelations,aggregate} from './other-relations.mjs';
import {validateAssessment} from './validator.mjs';
import {inspectExpected} from './expected.mjs';
import {diagnostic,sortDiagnostics,triple,semanticLimit,combineStatus,statusOf,diagnosticCounts} from './diagnostics.mjs';
export const decisionVector=ds=>ds.map(({candidate_id,route,target,exclusion_code})=>({candidate_id,route,target,exclusion_code})).sort((a,b)=>a.candidate_id.localeCompare(b.candidate_id));
export const itemVector=items=>items.map(({candidate_ids,relation,status,blocking})=>({candidate_ids:[...candidate_ids].sort(),relation,status,blocking})).sort((a,b)=>JSON.stringify(a.candidate_ids).localeCompare(JSON.stringify(b.candidate_ids)));
export function inspectPolicyCoverage(args={}){
 // Private version/hash/audit bindings precede structural relations and strict
 // vectors. Known failures take precedence over unavailable evidence.
 const prepared=inspectExpected(args),relational=validateAssessment(args),a=args.assessment;
 const result={status:combineStatus([prepared.status,relational.status]),errors:[...prepared.errors,...relational.errors],diagnostics:[...prepared.diagnostics],unresolved_candidate_ids:[],catalog_gaps:a?.other_review?.catalog_gaps??[],semantic_truth:semanticLimit,comparison_scope:'fixed_development_expectation'};
 const states=[prepared.status,relational.status],finish=()=>({...result,status:combineStatus(states),diagnostics:sortDiagnostics(result.diagnostics),...diagnosticCounts(result.diagnostics)});
 if(relational.status!=='passed'||!prepared.comparison_ready)return finish();
 try{
  const expected=prepared.expected,{input,output,catalog}=inspectCatalog(args);
  const target=structuredClone(a);target.other_review={catalog_sha256:expected.catalog_sha256,decisions:expected.decisions,catalog_gaps:expected.catalog_gaps};target.uncertainties=target.uncertainties.filter(x=>x.dimension!=='other');
  const union=refs=>[...new Map(refs.map(r=>[JSON.stringify([r.document,r.pointer,r.quote]),r])).values()];
  if(expected.items.length){const items=expected.items.map(x=>({...x,evidence:union(x.candidate_ids.flatMap(id=>catalog.candidates.find(c=>c.candidate_id===id)?.evidence??[]))}));target.uncertainties.push({dimension:'other',status:'open',blocking:aggregate(items),items,evidence:union(items.flatMap(i=>i.evidence))});}
  const expectedErrors=inspectOtherRelations({catalog,catalogRef:args.catalogRef,input,output,assessment:target});
  if(expectedErrors.length){states.push('failed');result.errors.push(...expectedErrors.map(e=>'V07-EXPECTED '+e));result.diagnostics.push(diagnostic({code:'EXPECTED_AUDIT_MISMATCH',source_id:prepared.source_id,field:'items.relationships',expected:'consistent exhaustive fixed expected groups',actual:expectedErrors}));return finish();}
  result.unresolved_candidate_ids=a.other_review.decisions.filter(d=>d.route==='undetermined').map(d=>d.candidate_id);
  const unresolved=new Set([...result.unresolved_candidate_ids,...expected.decisions.filter(d=>d.route==='undetermined').map(d=>d.candidate_id)]);
  if(result.catalog_gaps.length||expected.catalog_gaps.length||unresolved.size){
   states.push('unavailable');result.errors.push('V07-COVERAGE: unresolved relation or catalog gap; preparation incomplete');
   result.diagnostics.push(diagnostic({code:'EXPECTED_UNAVAILABLE',source_id:prepared.source_id,field:'preparation',expected:'resolved relevance and no catalog gaps',actual:{unresolved_candidate_ids:[...unresolved].sort(),catalog_gaps:result.catalog_gaps}}));
  }
  for(const e of expected.decisions){
   const actual=a.other_review.decisions.find(d=>d.candidate_id===e.candidate_id),row=prepared.audit.decisions.find(d=>d.candidate_id===e.candidate_id);
   if(unresolved.has(e.candidate_id))continue; // Unknown relevance is not target ambiguity.
   let code=null,field=null,want=null,got=null;
   if(actual.route!==e.route){code='ROUTING_ROUTE_MISMATCH';field='route';want=triple(e);got=triple(actual);}
   else if(actual.target!==e.target){code='ROUTING_TARGET_MISMATCH';field='target';want=e.target;got=actual.target;}
   else if(actual.exclusion_code!==e.exclusion_code){code='ROUTING_EXCLUSION_MISMATCH';field='exclusion_code';want=e.exclusion_code;got=actual.exclusion_code;}
   if(code){states.push('failed');result.errors.push('V07-COVERAGE: '+e.candidate_id+' '+field+' differs from AI development expectation');result.diagnostics.push(diagnostic({code,source_id:prepared.source_id,candidate_id:e.candidate_id,field,expected:want,actual:got,expected_reason:row.reason,actual_reason:actual.reason,rule_ids:row.rule_ids,source_evidence:row.source_evidence}));}
  }
  const decidable=items=>items.filter(i=>!i.candidate_ids.some(id=>unresolved.has(id)));
  const actualItems=itemVector(decidable(a.uncertainties.find(u=>u.dimension==='other')?.items??[])),expectedItems=itemVector(decidable(expected.items));
  if(!equal(actualItems,expectedItems)){
   states.push('failed');result.errors.push('V07-COVERAGE: fact grouping/relation/status/blocking differs from AI development expectation');
   const changed=[...expectedItems.filter(i=>!actualItems.some(a=>equal(a,i))),...actualItems.filter(i=>!expectedItems.some(e=>equal(e,i)))];
   result.diagnostics.push(diagnostic({code:'ROUTING_GROUP_MISMATCH',source_id:prepared.source_id,candidate_id:null,field:'items',expected:expectedItems,actual:actualItems,related_candidate_ids:changed.flatMap(i=>i.candidate_ids)}));
  }
 }catch(error){states.push(statusOf(error));result.errors.push('V07-EXPECTED: '+error.message);result.diagnostics.push(diagnostic({code:statusOf(error)==='unavailable'?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH',source_id:prepared.source_id,field:'comparison_dependency',expected:'readable exact comparison dependencies',actual:error.message}));}
 return finish();
}
