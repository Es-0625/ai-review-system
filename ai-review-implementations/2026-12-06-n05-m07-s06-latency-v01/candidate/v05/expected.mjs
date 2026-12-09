import {isDeepStrictEqual as equal} from 'node:util';
import {resolve} from 'node:path';
import {shapeErrors} from '../src/contracts.mjs';
import {EvidenceError} from '../src/artifacts.mjs';
import {loadAssets,readJSON,descriptor,PROTOCOL} from './contracts.mjs';
import {inspectCatalog,citationErrors} from './catalog.mjs';
import {existingTargets,exclusionCodes} from './other-relations.mjs';
import {diagnostic,sortDiagnostics,statusOf,triple,semanticLimit} from './diagnostics.mjs';

const validTriple=d=>d.route==='existing'?existingTargets.includes(d.target)&&d.exclusion_code===null:d.route==='excluded'?d.target===null&&exclusionCodes.includes(d.exclusion_code):['other','undetermined'].includes(d.route)&&d.target===null&&d.exclusion_code===null;
/** Binding and derivation checks only. The 204 semantic rationales were reviewed
 * against source context when authored; matching these bytes is not proof that
 * the language interpretation is true. No keyword classifier exists here. */
export function inspectExpected(args={}){
 let expected=null,audit=null,catalog=null,input=null,output=null,sourceId=args.source_id??null,failed=false,unavailable=false,ready=false;
 const errors=[],diagnostics=[];
 const issue=(code,field,want,actual,message,row=null)=>{
  if(code==='EXPECTED_UNAVAILABLE')unavailable=true;else failed=true;
  errors.push('V05-EXPECTED: '+message);
  diagnostics.push(diagnostic({code,source_id:sourceId,candidate_id:row?.candidate_id??null,field,expected:want,actual,rule_ids:row?.rule_ids??[],source_evidence:row?.source_evidence??[]}));
 };
 const binding=(ok,field,want,actual,message)=>{if(!ok)issue('EXPECTED_BINDING_MISMATCH',field,want,actual,message);};
 try{
  const assets=loadAssets();({catalog,input,output}=inspectCatalog(args));
  if(args.expectedRef==null)throw new EvidenceError('Required private expectation is absent','unavailable');
  binding(shapeErrors('Artifact',args.expectedRef).length===0,'expected_ref','closed artifact descriptor',args.expectedRef,'Malformed expected descriptor');
  if(failed)return finish();
  expected=readJSON(args.expectedRef);
  const shape=shapeErrors(readJSON(assets.expected_schema),expected);
  if(shape.length){issue('EXPECTED_BINDING_MISMATCH','expected.schema','N05-M07-OTHER-EXPECTED-0.2',expected?.schema_version,shape.join('; '));return finish();}
  for(const [field,want] of Object.entries({source_input_sha256:args.inputRef.sha256,source_output_sha256:args.outputRef.sha256,catalog_sha256:args.catalogRef.sha256,policy_version:PROTOCOL.policy,policy_sha256:assets.policy.sha256}))binding(expected[field]===want,'expected.'+field,want,expected[field],'Expected '+field+' differs from current source/catalog/policy');
  binding(resolve(expected.derivation_ref.record_ref)!==resolve(args.expectedRef.record_ref),'derivation_ref','one-way private audit reference',expected.derivation_ref.record_ref,'Expectation cannot reference itself');
  if(failed)return finish();
  audit=readJSON(expected.derivation_ref);
  const auditShape=shapeErrors(readJSON(assets.audit_schema),audit);
  if(auditShape.length){issue('EXPECTED_BINDING_MISMATCH','audit.schema','closed derivation schema 0.2',audit?.schema_version,auditShape.join('; '));return finish();}
  const index=readJSON(assets.subjects_index),pinned=index.subjects.find(s=>s.input.sha256===args.inputRef.sha256&&s.output.sha256===args.outputRef.sha256);
  if(pinned){
   sourceId=pinned.source_id;
   binding(args.source_id===undefined||args.source_id===pinned.source_id,'source_id',pinned.source_id,args.source_id??null,'Caller source identity differs from independently pinned source hashes');
  }else sourceId??=audit.source_id;
  binding(audit.source_id===sourceId,'audit.source_id',sourceId,audit.source_id,'Audit source identity differs');
  for(const field of ['source_input_sha256','source_output_sha256','catalog_sha256','policy_version','policy_sha256'])binding(audit[field]===expected[field],'audit.'+field,expected[field],audit[field],'Audit '+field+' differs from expectation');
  const ids=catalog.candidates.map(c=>c.candidate_id),expectedIds=expected.decisions.map(d=>d.candidate_id),auditIds=audit.decisions.map(d=>d.candidate_id);
  binding(equal(expectedIds,ids),'expected.candidate_ids',ids,expectedIds,'Expected IDs/order must exactly cover catalog');
  if(!equal(auditIds,ids))issue('EXPECTED_AUDIT_MISMATCH','audit.candidate_ids',ids,auditIds,'Audit IDs/order must exactly cover catalog');
  let old=null;
  if(pinned){binding(pinned.catalog.sha256===args.catalogRef.sha256,'catalog_sha256',pinned.catalog.sha256,args.catalogRef.sha256,'Fixed source requires unchanged pinned catalog');old=readJSON(descriptor(pinned.previous_expected));}
  for(const c of catalog.candidates){
   const row=audit.decisions.find(d=>d.candidate_id===c.candidate_id),e=expected.decisions.find(d=>d.candidate_id===c.candidate_id);
   if(!row||!e)continue;
   if(!validTriple(row.before)||!validTriple(row.after)||!validTriple(e))issue('EXPECTED_AUDIT_MISMATCH','decision.relationships','valid single route triple',{before:row.before,after:row.after,expected:triple(e)},'Route fields conflict in private preparation',row);
   if(!equal(row.source_evidence,c.evidence)||citationErrors(row.source_evidence,input,output,c.candidate_id).length)issue('EXPECTED_AUDIT_MISMATCH','source_evidence',c.evidence,row.source_evidence,'Audit source evidence differs from exact original catalog/source',row);
   if(!equal(row.after,triple(e)))issue('EXPECTED_AUDIT_MISMATCH','after',triple(e),row.after,'Audit-after differs from private expected decision',row);
   if(old){const before=old.decisions.find(d=>d.candidate_id===c.candidate_id);if(!before||!equal(row.before,triple(before)))issue('EXPECTED_AUDIT_MISMATCH','before',before?triple(before):null,row.before,'Audit-before differs from preserved historical expectation',row);}
   if(row.ai_review_status==='pending')issue('EXPECTED_UNAVAILABLE','ai_review_status','reviewed',row.ai_review_status,'Candidate preparation review is pending',row);
  }
  if(expected.catalog_gaps.length||expected.decisions.some(d=>d.route==='undetermined'))issue('EXPECTED_UNAVAILABLE','expected.preparation','resolved relevance and no catalog gaps',{catalog_gaps:expected.catalog_gaps,undetermined:expected.decisions.filter(d=>d.route==='undetermined').map(d=>d.candidate_id)},'Private preparation contains unresolved relevance or catalog gaps');
  ready=!failed;
 }catch(error){issue(statusOf(error)==='unavailable'?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH','private_assets','readable exact current assets',error.message,error.message);}
 return finish();
 function finish(){return {status:failed?'failed':unavailable?'unavailable':'passed',errors,diagnostics:sortDiagnostics(diagnostics),expected,audit,catalog,source_id:sourceId,comparison_ready:ready,semantic_truth:semanticLimit};}
}
