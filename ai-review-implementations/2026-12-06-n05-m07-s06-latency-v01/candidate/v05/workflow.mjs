import {mkdirSync,existsSync,realpathSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readPath,inside,EvidenceError} from '../src/artifacts.mjs';
import {renderDiagnostics,diagnostic as makeDiagnostic,combineStatus,statusOf as errorStatus,failureDetails,mergeDiagnostics,requirePassed} from './diagnostics.mjs';
import {ROOT,PROTOCOL,loadSubject,readJSON} from './contracts.mjs';
import {buildModelRequest} from './model-request.mjs';
import {createExecutionContext,evaluateLocalEvidence,inspectHandoff,createRecord,buildReport,renderReport,validateReport} from './report.mjs';
export {PROTOCOL,inspectHandoff};

const requireValue=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
function safeStore(directory){
 const recordsRoot=resolve(ROOT,'records'),path=resolve(directory??'');
 requireValue(typeof directory==='string'&&directory.length>0&&inside(path,recordsRoot),'Local output directory must remain inside isolated records root');
 let ancestor=path;while(!existsSync(ancestor))ancestor=dirname(ancestor);
 requireValue(inside(realpathSync(ancestor),realpathSync(recordsRoot)),'Local output directory resolves outside isolated records root');
 mkdirSync(path,{recursive:true});requireValue(inside(realpathSync(path),realpathSync(recordsRoot)),'Local output directory escapes isolated records root');
 return new ArtifactStore(path);
}

/** Synchronous, one-attempt local demonstration. Raw bytes are saved before
 * loading any subject/prompt/expected dependency. There is no live transport,
 * environment probe, generation call or retry path in this module. */
export function runLocalV05(options={}){
 let store,diagnostic=null,validationAttempted=false,preparingDependencies=false;
 const result={status:'failed',errors:[],attempts:1,actual_model_calls:0,request:null,context:null,raw_response:null,validation:null,record:null,report:null,report_markdown:null,failure:null,failure_markdown:null,diagnostics:[],validation_persistence_error:null,failure_persistence_error:null};
 const refs=()=>({requestRef:result.request,contextRef:result.context,rawRef:result.raw_response,validationRef:result.validation});
 const persistValidation=value=>{
  validationAttempted=true;
  try{result.validation=store.append('v05-validation',value);}
  catch(error){result.validation_persistence_error={status:errorStatus(error),message:String(error.message)};throw error;}
 };
 try{
  requireValue(options&&typeof options==='object'&&!Array.isArray(options),'Local workflow options must be an object');
  requireValue(Object.keys(options).every(k=>['sourceId','answerFile','directory','validationEnabled'].includes(k)),'Unsupported local workflow option; only pinned subjects and local authored files are accepted');
  requireValue(typeof options.sourceId==='string'&&options.sourceId.length>0,'A pinned sourceId is required');
  requireValue(options.validationEnabled===undefined||typeof options.validationEnabled==='boolean','validationEnabled must be boolean');
  store=safeStore(options.directory);
  const raw=readPath(options.answerFile,{roots:[ROOT],baseDirectory:ROOT}).bytes;
  result.raw_response=store.writeBytes('v05-raw-authored-answer',raw,'bin');
  preparingDependencies=true;
  const subject=loadSubject(options.sourceId);
  result.request=store.append('v05-model-request',buildModelRequest(subject));
  result.context=store.append('v05-execution-context',createExecutionContext(options.sourceId,result.request));
  preparingDependencies=false;
  diagnostic=evaluateLocalEvidence({...refs(),validationEnabled:options.validationEnabled??true});
  persistValidation(diagnostic);
  requirePassed(diagnostic);
  const handoff=inspectHandoff(refs());
  requirePassed(handoff);
  const record=createRecord({handoff,...refs()});result.record=store.append('v05-record',record);
  const final=inspectHandoff(refs());
  requirePassed(final,'Record/report publication dependency unavailable');
  requireValue(equal(readJSON(result.record),record),'Record/report publication dependency changed');
  const report=buildReport({handoff:final,recordRef:result.record,...refs()}),markdown=renderReport(report),display=validateReport(report,markdown);
  requirePassed(display);
  result.report=store.append('v05-report',report);result.report_markdown=store.writeBytes('v05-report',markdown,'md');result.status='passed';
 }catch(error){
  const failure=failureDetails(error,{sourceId:options.sourceId});
  result.status=diagnostic?.status==='failed'?'failed':failure.status;result.errors=[...new Set([...(diagnostic?.errors??[]),...failure.errors])];
  result.diagnostics=mergeDiagnostics(diagnostic?.diagnostics,diagnostic?.policy_coverage?.diagnostics,failure.diagnostics);
  const unadopted={unadopted_record:result.record,unadopted_report:result.report,unadopted_report_markdown:result.report_markdown};
  result.record=null;result.report=null;result.report_markdown=null;
  if(store){
   if(!result.validation&&result.raw_response&&!validationAttempted){
    diagnostic=evaluateLocalEvidence({...refs(),validationEnabled:options.validationEnabled??true});
    // A setup exception remains authoritative even when the raw itself parses.
    result.status=diagnostic.status==='failed'?'failed':result.status;
    result.errors=[...new Set([...result.errors,...diagnostic.errors])];
    if(preparingDependencies){
     const setupDiagnostics=failure.diagnostics.length?failure.diagnostics:[makeDiagnostic({code:errorStatus(error)==='unavailable'?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH',source_id:options.sourceId,field:'preparation_assets',expected:'readable pinned source, policy, expectation and context',actual:error.message})];
     diagnostic={...diagnostic,diagnostics:mergeDiagnostics(diagnostic.diagnostics,setupDiagnostics),policy_coverage:{...diagnostic.policy_coverage,status:combineStatus([diagnostic.policy_coverage.status,errorStatus(error)]),diagnostics:mergeDiagnostics(diagnostic.policy_coverage.diagnostics,setupDiagnostics)}};
    }
    diagnostic={...diagnostic,status:result.status,errors:result.errors,assessment:null,scoped_decisions:null};
    try{persistValidation(diagnostic);}catch{/* Recorded separately; still attempt independent failure storage. */}
   }
   result.diagnostics=mergeDiagnostics(result.diagnostics,diagnostic?.diagnostics,diagnostic?.policy_coverage?.diagnostics);
   try{
    result.failure=store.append('v05-failure',{schema_version:'N05-M07-LOCAL-FAILURE-0.5',status:result.status,errors:result.errors,diagnostics:result.diagnostics,request:result.request,context:result.context,raw_response:result.raw_response,validation:result.validation,...unadopted,validation_status:diagnostic?.status??null,validation_errors:diagnostic?.errors??[],validation_persistence_error:result.validation_persistence_error,relationship_validation:diagnostic?.relationship_validation??null,policy_coverage:diagnostic?.policy_coverage??null,catalog_gaps:diagnostic?.catalog_gaps??[],attempts:1,actual_model_calls:0,source_kind:'authored_synthetic_answer',whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'});
   }catch(failureError){result.failure_persistence_error={status:'unavailable',message:String(failureError?.message??failureError)};}
   try{result.failure_markdown=store.writeBytes('v05-failure-diagnostics',renderDiagnostics(result),'md');}catch(markdownError){result.failure_markdown_persistence_error={status:'unavailable',message:String(markdownError.message)};}
  }
 }
 return result;
}
