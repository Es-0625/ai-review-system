import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {shapeErrors} from '../src/contracts.mjs';
import {EvidenceError} from '../src/artifacts.mjs';
import {loadAssets,readJSON,resolveString} from './contracts.mjs';
export const evidenceKey=r=>JSON.stringify([r.document,r.pointer,r.quote]);
export const evidenceSet=refs=>[...new Set(refs.map(evidenceKey))].sort();
export function citationErrors(refs,input,output,label){
 const errors=[];
 if(new Set(refs.map(evidenceKey)).size!==refs.length)errors.push('V05-EVIDENCE: duplicate citation in '+label);
 for(const r of refs){
  const found=resolveString(r.document==='input'?input:output,r.pointer);
  if(!found||!r.quote.trim()||!found.value.includes(r.quote))errors.push('V05-EVIDENCE: forged/noncanonical citation in '+label);
 }
 return errors;
}
function inspectCatalogDetailBody({inputRef,outputRef,catalogRef}={}){
 for(const [name,ref] of Object.entries({inputRef,outputRef,catalogRef}))if(ref==null)throw new EvidenceError('V05-CATALOG: required '+name+' absent','unavailable');
 const input=readJSON(inputRef),output=readJSON(outputRef),catalog=readJSON(catalogRef),assets=loadAssets();
 const errors=shapeErrors(readJSON(assets.catalog_schema),catalog).map(e=>'V05-CATALOG: '+e);
 if(errors.length)throw new EvidenceError(errors.join('; '));
 if(catalog.source_input_sha256!==inputRef.sha256||catalog.source_output_sha256!==outputRef.sha256)errors.push('V05-CATALOG: source hashes differ');
 const ids=catalog.candidates.map(c=>c.candidate_id);
 if(new Set(ids).size!==ids.length)errors.push('V05-CATALOG: duplicate candidate IDs');
 for(const c of catalog.candidates)errors.push(...citationErrors(c.evidence,input,output,c.candidate_id));
 if(errors.length)throw new EvidenceError(errors.join('; '));
 return {input,output,catalog};
}

export function inspectCatalog(...args){return detailSync('source.catalog',()=>inspectCatalogDetailBody(...args));}
