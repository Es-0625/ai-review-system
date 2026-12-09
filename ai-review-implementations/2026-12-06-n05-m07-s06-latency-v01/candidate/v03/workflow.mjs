import {mkdirSync,existsSync,realpathSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact,readPath,inside,EvidenceError} from '../src/artifacts.mjs';
import {strictParse,shapeErrors} from '../src/contracts.mjs';
import {validateReview} from '../src/review-validator.mjs';
import {ROOT,PROTOCOL,loadAssets,readJSON,requireValue} from './contracts.mjs';
import {validateAssessment} from './validator.mjs';
import {createScopedApprovalBinding,inspectScopedApproval} from './approval.mjs';
export {PROTOCOL,validateAssessment,createScopedApprovalBinding};

function safeStore(directory){
 const recordsRoot=resolve(ROOT,'records'),path=resolve(directory??'');requireValue(directory&&inside(path,recordsRoot),'Local output directory must remain inside isolated records root');
 let ancestor=path;while(!existsSync(ancestor))ancestor=dirname(ancestor);
 requireValue(inside(realpathSync(ancestor),realpathSync(recordsRoot)),'Local output directory resolves outside isolated records root');
 mkdirSync(path,{recursive:true});requireValue(inside(realpathSync(path),realpathSync(recordsRoot)),'Local output directory escapes isolated records root');
 return new ArtifactStore(path);
}
function requestObject({inputRef,outputRef,approvalBinding}){
 requireValue(shapeErrors('Artifact',inputRef).length===0&&shapeErrors('Artifact',outputRef).length===0,'Source artifact descriptors must have exact closed shapes');
 // Adopted constraints are already current user decisions. Known exact subjects
 // cannot opt out through an omitted/null caller binding. Unknown/C subjects
 // naturally return null, while a supplied wrong binding is rejected later.
 const effectiveBinding=approvalBinding??createScopedApprovalBinding({inputRef,outputRef});
 const assets=loadAssets(),prompt_text={};
 for(const [key,d] of Object.entries(assets))if(key!=='output_schema')prompt_text[key]=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(d,{roots:[ROOT]}));
 return {schema_version:PROTOCOL.request,protocol:{...PROTOCOL},source_kind:'authored_synthetic_answer',subjects:{input:inputRef,output:outputRef},assets,prompt_text,output_schema:readJSON(assets.output_schema),approval_binding:effectiveBinding,actual_model_calls:0};
}
function inspectRequest(requestRef){
 const request=readJSON(requestRef);
 requireValue(request.subjects&&Object.keys(request.subjects).length===2,'v03 request subjects missing/extra');
 const {input:inputRef,output:outputRef}=request.subjects;
 const inputBytes=readArtifact(inputRef,{roots:[ROOT]}),outputBytes=readArtifact(outputRef,{roots:[ROOT]}),input=strictParse(inputBytes),output=strictParse(outputBytes);
 requireValue(equal(request,requestObject({inputRef,outputRef,approvalBinding:request.approval_binding})),'v03 request protocol, source kind, prompts, schema or fields differ from canonical consumed bytes');
 inspectScopedApproval(request.approval_binding,{inputRef,outputRef});
 const structural=validateReview({input,inputBytes,outputBytes,semanticCheck:{status:'passed',reason:'No earlier semantic approval is adopted; v03 local relationship inspection follows separately.',evidence_refs:[]}});
 const bad=structural.rows.filter(r=>r.required&&r.status!=='passed');
 requireValue(bad.length===0,'Saved source input/output structural/binding check failed: '+bad.map(r=>r.check_id+': '+r.reason).join(' | '));
 return {request,input,output,inputRef,outputRef,source_checks:structural.rows};
}
function validationObject(requestRef,rawRef,inspected,result){
 return {schema_version:PROTOCOL.validation,validator_version:PROTOCOL.validator,request:requestRef,raw_response:rawRef,subjects:inspected.request.subjects,status:result.status,errors:result.errors,assessment:result.assessment,scoped_decisions:result.scoped_decisions,source_checks:inspected.source_checks,semantic_truth:result.semantic_truth,actual_model_calls:0};
}
/** Re-read the exact request/raw/validation before a report can adopt evidence.
 * The result is recomputed by the current pinned validator; a self-declared
 * passed record, matching hash alone, or model-supplied approval is insufficient. */
export function inspectHandoff({requestRef,rawRef,validationRef}={}){
 try{
  if(!requestRef||!rawRef||!validationRef)throw new EvidenceError('Required request/raw/validator evidence is absent','unavailable');
  const inspected=inspectRequest(requestRef),raw=strictParse(readArtifact(rawRef,{roots:[ROOT]})),stored=readJSON(validationRef);
  const result=validateAssessment({...inspected,assessment:raw,approvalBinding:inspected.request.approval_binding});
  if(result.status!=='passed')throw new EvidenceError('Current raw answer validation failed: '+result.errors.join(' | '),result.status);
  const expected=validationObject(requestRef,rawRef,inspected,result);
  requireValue(equal(stored,expected),'Validator evidence fields/status/subjects/raw assessment differ from actual recomputation');
  return {status:'passed',errors:[],request:inspected.request,assessment:result.assessment,scoped_decisions:result.scoped_decisions,source_checks:inspected.source_checks};
 }catch(error){return {status:error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed',errors:[error.message],assessment:null,scoped_decisions:null};}
}
function markdown(report){
 const a=report.assessment;
 return ['# M07 0.3 local authored-answer report','',
  'This is a local schema, evidence and relationship demonstration. Actual model calls: 0. Underlying automation execution: not_run; success: unverified.',
  '',`First action: **${a.first_action.acceptability}**; mandatory method: **${a.mandatory_method.status}**; explicit future-comparison proposal: **${a.explicit_future_comparison_proposal.status}**; comparison intent: **${a.future_comparison_intent.status}**.`,
  '',`Provisional first-action summary: **${a.provisional_summary.status}**. This is not a whole M07 verdict or user approval.`,
  '',...a.uncertainties.map(u=>`- ${u.dimension}: ${u.status}; blocking=${String(u.blocking)}. ${u.reason}`),
  '',`Physical identity: ${a.purposes.physical_identity.state}; current blocking=${String(a.purposes.physical_identity.blocks_current)}; scope=${a.purposes.physical_identity.scope}. Transformation cannot resolve physical identity.`,
  '',report.scoped_decisions?`Scoped approval applies only to ${report.scoped_decisions.applied_decision_ids.join(', ')} on exact original input/output bytes. Rules approved: ${report.scoped_decisions.rules.join(', ')}.`:'No scoped approval applied to this answer/subject.',
  '', 'Whole-report user_final: **not_run**. Whole-M07 user_final: **not_run**. Other checks/cases: **not_run**. Original verdict files remain unchanged.',
  '', 'Automatic checks cover exact artifact binding, strict schema, existing pointers/quotes, mode and declared relationships. They do not establish general semantic relevance, necessity or natural-language truth. No score or performance improvement is claimed.',
  '',`[Original input](<${report.subjects.input.record_ref}>) · [Original output](<${report.subjects.output.record_ref}>) · [Raw authored answer](<${report.raw_response.record_ref}>) · [Validation](<${report.validation.record_ref}>)`,''
 ].join('\n');
}
/** Synchronous, local-only, one attempt. No transports/imports for live models,
 * no environment probe, no external calls. Existing directory artifacts are
 * append-only. An invalid raw response is stored before dependent validation. */
export function runLocalV03(options={}){
 let store;
 const result={status:'failed',errors:[],attempts:1,actual_model_calls:0,request:null,raw_response:null,validation:null,record:null,report:null,report_markdown:null,failure:null,failure_persistence_error:null};
 try{
  store=safeStore(options.directory);
  const keys=['inputRef','outputRef','answerFile','directory','approvalBinding','validationEnabled'];
  requireValue(Object.keys(options).every(k=>keys.includes(k)),'Unsupported local workflow option; no live/transport/environment path exists');
  const {inputRef,outputRef,answerFile,approvalBinding=null,validationEnabled=true}=options;
  requireValue(typeof validationEnabled==='boolean','validationEnabled must be boolean');
  const raw=readPath(answerFile,{roots:[ROOT],baseDirectory:ROOT}).bytes;
  result.raw_response=store.writeBytes('raw-authored-answer',raw,'bin');
  result.request=store.append('v03-request',requestObject({inputRef,outputRef,approvalBinding}));
  const inspected=inspectRequest(result.request);
  if(!validationEnabled)throw new EvidenceError('Required local validator is unavailable; raw answer retained without adoption','unavailable');
  let assessment;
  try{assessment=strictParse(raw);}catch(error){throw new EvidenceError('Invalid raw authored JSON: '+error.message);}
  const tested=validateAssessment({...inspected,assessment,approvalBinding:inspected.request.approval_binding});
  result.validation=store.append('v03-validation',validationObject(result.request,result.raw_response,inspected,tested));
  if(tested.status!=='passed')throw new EvidenceError(tested.errors.join(' | '),tested.status);
  const handoff=inspectHandoff({requestRef:result.request,rawRef:result.raw_response,validationRef:result.validation});
  if(handoff.status!=='passed')throw new EvidenceError(handoff.errors.join(' | '),handoff.status);
  const record={schema_version:PROTOCOL.record,source_kind:'authored_synthetic_answer',actual_model_calls:0,subjects:inspected.request.subjects,request:result.request,raw_response:result.raw_response,validation:result.validation,assessment:handoff.assessment,scoped_decisions:handoff.scoped_decisions,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'};
  result.record=store.append('v03-record',record);
  // A second publication barrier rereads all dependencies and the just-written
  // record. No asynchronous work or external callback runs between barrier/write.
  const final=inspectHandoff({requestRef:result.request,rawRef:result.raw_response,validationRef:result.validation});
  requireValue(final.status==='passed'&&equal(readJSON(result.record),record),'Record/report publication dependency changed');
  const report={schema_version:PROTOCOL.report,source_kind:'authored_synthetic_answer',actual_model_calls:0,subjects:record.subjects,record:result.record,request:result.request,raw_response:result.raw_response,validation:result.validation,assessment:final.assessment,provisional_summary:final.assessment.provisional_summary,scoped_decisions:final.scoped_decisions,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',semantic_evaluation:'not_run',original_verdicts_replaced:0};
  result.report=store.append('v03-report',report);result.report_markdown=store.writeBytes('v03-report',markdown(report),'md');result.status='passed';
 }catch(error){
  result.status=error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';result.errors=[error.message];
  // A written record is never returned as adopted after a publication failure.
  const unadopted_record=result.record;result.record=null;result.report=null;result.report_markdown=null;
  if(store){
   try{result.failure=store.append('v03-failure',{schema_version:'N05-M07-LOCAL-FAILURE-0.3',status:result.status,errors:result.errors,request:result.request,raw_response:result.raw_response,validation:result.validation,unadopted_record,attempts:1,actual_model_calls:0,user_final:'not_run'});}
   catch(failureError){
    // A persistent outage can also prevent the diagnostic write. Return the
    // primary status/error and already-saved descriptors without retry/adoption.
    result.failure_persistence_error={status:'unavailable',message:String(failureError?.message??failureError)};
   }
  }
 }
 return result;
}
