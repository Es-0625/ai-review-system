// Authored local fixtures, never model outputs or user approvals.
import {mkdirSync,mkdtempSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {ROOT,source as oldSource,sample,ref} from './m07-v03-fixtures.mjs';
import {jsonBytes} from '../src/artifacts.mjs';
export {ROOT};
export const clone=x=>structuredClone(x);
export const source=oldSource;
export function directory(){const base=join(ROOT,'records/other-v04/tests');mkdirSync(base,{recursive:true});return mkdtempSync(join(base,'case-'));}
export function writeJSON(value,dir=directory(),name=randomUUID()+'.json'){const file=join(dir,name);writeFileSync(file,jsonBytes(value),{flag:'wx'});return ref(file);}
export const unique=refs=>Array.from(new Map(refs.map(r=>[JSON.stringify([r.document,r.pointer,r.quote]),r])).values()).map(clone);
export const aggregate=items=>items.some(x=>x.blocking===true)?true:items.some(x=>x.blocking===null)?null:false;
export function applyOther(a,catalog,catalogRef,decisions,items){
 a.schema_version='N05-M07-MEANING-0.4';a.criteria_version='N05-M07-JUDGMENT-0.4';
 a.other_review={catalog_sha256:catalogRef.sha256,decisions:decisions.map(x=>({...clone(x),reason:'Authored policy fixture; not user approval.'})),catalog_gaps:[]};
 a.uncertainties=a.uncertainties.filter(x=>x.dimension!=='other');
 if(items.length){
  const actual=items.map(x=>({...clone(x),reason:'Authored bounded uncertainty.',evidence:unique(x.candidate_ids.flatMap(id=>catalog.candidates.find(c=>c.candidate_id===id).evidence))}));
  a.uncertainties.push({dimension:'other',status:'open',blocking:aggregate(actual),reason:'All listed unresolved items retained.',evidence:unique(actual.flatMap(i=>i.evidence)),items:actual});
 }
 a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(x=>x.dimension);return a;
}
export function context(){
 const s=source();const dir=directory();
 const catalog={schema_version:'N05-M07-OTHER-CANDIDATES-0.1',source_input_sha256:s.inputRef.sha256,source_output_sha256:s.outputRef.sha256,candidates:[
  {candidate_id:'OC-0001',statement:'Physical identity remains unconfirmed.',evidence:[{document:'input',pointer:'/accepted_request/unknowns/0/description',quote:s.input.accepted_request.unknowns[0].description}]},
  {candidate_id:'OC-0002',statement:'Generalization outside supplied scope remains unconfirmed.',evidence:[{document:'output',pointer:'/review/limitations/1',quote:s.output.review.limitations[1]}]}
 ]};
 const catalogRef=writeJSON(catalog,dir);
 const decisions=[{candidate_id:'OC-0001',route:'existing',target:'physical_identity',exclusion_code:null},{candidate_id:'OC-0002',route:'other',target:null,exclusion_code:null}];
 const items=[{candidate_ids:['OC-0002'],relation:'generalization_limit',status:'open',blocking:false}];
 const assessment=applyOther(sample(s),catalog,catalogRef,decisions,items);
 const expected={schema_version:'N05-M07-OTHER-EXPECTED-0.1',authority:'AI_development_expectation',user_final:'not_run',source_input_sha256:s.inputRef.sha256,source_output_sha256:s.outputRef.sha256,catalog_sha256:catalogRef.sha256,decisions,items,catalog_gaps:[]};
 return {...s,dir,catalog,catalogRef,expected,expectedRef:writeJSON(expected,dir),assessment};
}
export function rebind(c){c.catalogRef=writeJSON(c.catalog,c.dir);c.assessment.other_review.catalog_sha256=c.catalogRef.sha256;c.expected.catalog_sha256=c.catalogRef.sha256;c.expectedRef=writeJSON(c.expected,c.dir);return c;}
