import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {isDeepStrictEqual as equal} from 'node:util';
import {shapeErrors} from '../src/contracts.mjs';
import {loadAssets,readJSON} from './contracts.mjs';
import {inspectCatalog} from './catalog.mjs';
import {inspectOtherRelations} from './other-relations.mjs';
import {validateAssessment as validateV03} from '../v03/validator.mjs';
import {createScopedApprovalBinding} from '../v03/approval.mjs';
import {normalizeAssessment} from './normalize.mjs';
// Internal projection reuses unchanged approved relationships. It is never a
// replacement raw response, historical reclassification, or new user approval.
function validateAssessmentDetailBody(args={}){
 const {inputRef,outputRef,catalogRef,assessment:a}=args;
 const errors=[];let failed=false,unavailable=false,scoped=null,normalized=null;
 try{
  const {input,output,catalog}=inspectCatalog({inputRef,outputRef,catalogRef});
  errors.push(...shapeErrors(readJSON(loadAssets().output_schema),a).map(x=>'V05-SHAPE: '+x));
  if(errors.length)return finish();
  if((args.input!==undefined&&!equal(args.input,input))||(args.output!==undefined&&!equal(args.output,output)))errors.push('V05-SUBJECT: supplied objects differ');
  errors.push(...inspectOtherRelations({catalog,catalogRef,input,output,assessment:a}));
  const derived=createScopedApprovalBinding({inputRef,outputRef});
  if(args.approvalBinding!=null&&!equal(args.approvalBinding,derived))errors.push('V05-APPROVAL: supplied binding differs from exact original scope');
  normalized=normalizeAssessment(a);
  const projected=structuredClone(normalized);delete projected.other_review;
  projected.schema_version='N05-M07-MEANING-0.3';projected.criteria_version='N05-M07-JUDGMENT-0.3';
  for(const u of projected.uncertainties)delete u.items;
  const base=validateV03({input,output,inputRef,outputRef,assessment:projected,approvalBinding:derived});
  if(base.status!=='passed'){
   // Frozen v03 appends exactly one V03-EVIDENCE error on its unavailable
   // catch path. Any earlier errors are already established relationships,
   // even though that legacy aggregate status reports unavailable.
   const onlyUnavailableEvidence=base.status==='unavailable'&&base.errors.length===1&&base.errors[0].startsWith('V03-EVIDENCE:');
   failed ||= errors.length>0 || !onlyUnavailableEvidence;
   errors.push(...base.errors);unavailable=base.status==='unavailable';
  }
  else scoped=base.scoped_decisions;
 }catch(e){failed ||= errors.length>0;errors.push('V05-EVIDENCE: '+e.message);unavailable=e.status==='unavailable'||['ENOENT','EACCES','EPERM'].includes(e.code);failed ||= !unavailable;}
 return finish();
 function finish(){return {status:errors.length?(failed||!unavailable?'failed':'unavailable'):'passed',errors,assessment:errors.length?null:normalized,scoped_decisions:errors.length?null:scoped,semantic_truth:'not_established_by_automatic_checks'};}
}

export function validateAssessment(...args){return detailSync('assessment.relationships',()=>validateAssessmentDetailBody(...args));}
