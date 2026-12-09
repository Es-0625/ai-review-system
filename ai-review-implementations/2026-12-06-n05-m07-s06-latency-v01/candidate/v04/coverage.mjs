import {isDeepStrictEqual as equal} from 'node:util';
import {shapeErrors} from '../src/contracts.mjs';
import {loadAssets,readJSON} from './contracts.mjs';
import {inspectCatalog} from './catalog.mjs';
import {inspectOtherRelations,aggregate} from './other-relations.mjs';
import {validateAssessment} from './validator.mjs';
export const decisionVector=ds=>ds.map(({candidate_id,route,target,exclusion_code})=>({candidate_id,route,target,exclusion_code})).sort((a,b)=>a.candidate_id.localeCompare(b.candidate_id));
export const itemVector=items=>items.map(({candidate_ids,relation,status,blocking})=>({candidate_ids:[...candidate_ids].sort(),relation,status,blocking})).sort((a,b)=>JSON.stringify(a.candidate_ids).localeCompare(JSON.stringify(b.candidate_ids)));
export function inspectPolicyCoverage(args={}){
 const relational=validateAssessment(args),a=args.assessment;
 const result={status:relational.status,errors:[...relational.errors],unresolved_candidate_ids:[],catalog_gaps:a?.other_review?.catalog_gaps??[],semantic_truth:'not_established_by_automatic_checks'};
 if(relational.status!=='passed')return result;
 try{
  const expected=readJSON(args.expectedRef),{input,output,catalog}=inspectCatalog(args),schema=readJSON(loadAssets().expected_schema);
  const errors=shapeErrors(schema,expected).map(e=>'V04-EXPECTED: '+e);
  if(errors.length)return {...result,status:'failed',errors};
  if(expected.source_input_sha256!==args.inputRef.sha256||expected.source_output_sha256!==args.outputRef.sha256||expected.catalog_sha256!==args.catalogRef.sha256)return {...result,status:'failed',errors:['V04-EXPECTED: source/catalog binding differs']};
  // Low-level caller supplies trusted expectedRef. The publication workflow
  // always resolves it from the code-pinned subject index, never from a model.
  const target=structuredClone(a);target.other_review={catalog_sha256:expected.catalog_sha256,decisions:expected.decisions,catalog_gaps:expected.catalog_gaps};
  target.uncertainties=target.uncertainties.filter(x=>x.dimension!=='other');
  const union=refs=>[...new Map(refs.map(r=>[JSON.stringify([r.document,r.pointer,r.quote]),r])).values()];
  if(expected.items.length){
   const items=expected.items.map(x=>({...x,evidence:union(x.candidate_ids.flatMap(id=>catalog.candidates.find(c=>c.candidate_id===id)?.evidence??[]))}));
   target.uncertainties.push({dimension:'other',status:'open',blocking:aggregate(items),items,evidence:union(items.flatMap(x=>x.evidence))});
  }
  errors.push(...inspectOtherRelations({catalog,catalogRef:args.catalogRef,input,output,assessment:target}).map(e=>'V04-EXPECTED '+e));
  if(errors.length)return {...result,status:'failed',errors};
  result.unresolved_candidate_ids=a.other_review.decisions.filter(d=>d.route==='undetermined').map(d=>d.candidate_id);
  if(result.catalog_gaps.length||expected.catalog_gaps.length||result.unresolved_candidate_ids.length||expected.decisions.some(d=>d.route==='undetermined'))return {...result,status:'unavailable',errors:['V04-COVERAGE: unresolved relation or catalog gap; preparation incomplete']};
  if(!equal(decisionVector(a.other_review.decisions),decisionVector(expected.decisions)))errors.push('V04-COVERAGE: candidate routing differs from AI development expectation');
  if(!equal(itemVector(a.uncertainties.find(u=>u.dimension==='other')?.items??[]),itemVector(expected.items)))errors.push('V04-COVERAGE: fact grouping/relation/status/blocking differs from AI development expectation');
  return {...result,status:errors.length?'failed':'passed',errors};
 }catch(e){return {...result,status:e.status==='unavailable'||e.code==='ENOENT'||args.expectedRef==null?'unavailable':'failed',errors:['V04-EXPECTED: '+e.message]};}
}
