import fs from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {ordinaryFile} from '../acceptance-v01/readiness.mjs';
import {hash} from '../acceptance-v02/owned-run.mjs';
import {inspectPolicy,executionContext,SCOPES} from './policy.mjs';
const KEYS=['test_count','passed','failed','cancelled','skipped','todo'];
const OUTCOMES=new Set(['PROCESS_FAILURE','KNOWN_NATIVE_FAILURE','NATIVE_TOTALS','CASE_FILE_FAILURE']);
const validCounts=c=>!!c&&KEYS.every(k=>Number.isSafeInteger(c[k])&&c[k]>=0)&&c.test_count>0&&KEYS.slice(1).reduce((n,k)=>n+c[k],0)===c.test_count;
const has=(e,test)=>!!e&&typeof e==='object'&&(test(e)||has(e.cause,test));
const assertion=e=>has(e,v=>v.code==='ERR_ASSERTION'||v.name==='AssertionError');
const timeout=e=>has(e,v=>v.failureType==='testTimeoutFailure');
export function commonAssessment(c,{evidence,scope,policy,expectedBindings}={}){
 const errors=[],check=(ok,code)=>{if(!ok)errors.push(code);};
 check(evidence?.status==='passed','RAW_EVIDENCE_UNVERIFIED');
 check(SCOPES.includes(scope)&&evidence?.execution_context?.scope===scope,'EXECUTION_SCOPE_BINDING');
 check(same(c?.bindings,expectedBindings)&&!!expectedBindings?.run_id&&!!expectedBindings?.candidate_sha256,'BINDINGS');
 check(validCounts(c?.counts)&&same(c.counts,c.tap_counts),'COUNTS');
 const native=evidence?.native_summary;
 check(native?.count===1&&same(native.counts,c?.counts)&&native.success===(c?.counts?.failed===0&&c?.counts?.cancelled===0),'NATIVE_TOTALS_INTEGRITY');
 const foreign=(c?.errors??[]).filter(e=>!OUTCOMES.has(e.code));check(foreign.length===0,'COLLECTOR_EVIDENCE_ERRORS');
 check(Array.isArray(c?.files)&&c.files.length>0&&new Set(c.files.map(f=>f.file)).size===c.files.length,'FILE_COVERAGE');
 const rows=(c?.files??[]).flatMap(f=>(f.cases??[]).map(t=>({...t,owning_file:f.file,key:JSON.stringify([f.file,t.testId])})));
 check(rows.length===c?.counts?.test_count&&new Set(rows.map(t=>t.key)).size===rows.length&&rows.every(t=>t.testId!==undefined),'CASE_IDENTITY');
 for(const f of c?.files??[])check(validCounts(f.counts)&&f.cases?.length===f.counts.test_count,'FILE_COUNTS');
 for(const k of KEYS)check((c?.files??[]).reduce((n,f)=>n+(f.counts?.[k]??NaN),0)===c?.counts?.[k],'FILE_TOTAL_'+k);
 check(rows.every(t=>['passed','failed'].includes(t.status)&&Number.isFinite(t.details?.duration_ms)&&t.details.duration_ms>=0),'CASE_OUTCOME_OR_DURATION');
 check(!rows.some(t=>t.status==='passed'&&t.details?.error),'CONTRADICTORY_CASE');
 check(!rows.some(t=>t.details?.attempt||t.details?.passed_on_attempt),'UNDECLARED_RETRY');
 const ps=inspectPolicy(policy?.value);check(ps.errors.length===0,'POLICY_INVALID');
 if(scope==='formal_acceptance'){
  check(ps.status==='passed','FORMAL_POLICY_PENDING');
  check(!!policy?.value&&same(evidence?.execution_context,executionContext(policy)),'FORMAL_POLICY_BINDING');
  check(expectedBindings?.execution_scope===scope&&expectedBindings?.execution_policy_sha256===policy?.sha256,'FORMAL_BINDING');
 }
 const trustworthy=errors.length===0,job=c?.job;
 const settled=job?.quiescent===true&&job?.owned_tree_observation_complete===true&&job?.active_processes===0;
 const intervention=Array.isArray(job?.interventions)&&job.interventions.length>0;
 const safety={status:settled?(intervention?'forced_stop':'settled'):'unavailable',quiescent:settled,interventions:job?.interventions??[]};
 const cases=rows.map(t=>{
  let status='unverified',reason='record integrity not established';
  if(trustworthy){
   if(assertion(t.details?.error)){status='failed';reason='explicit assertion failure';}
   else if(timeout(t.details?.error)||['cancelledByParent','subtestsFailed'].includes(t.details?.error?.failureType)||t.skip||t.todo||intervention){status='not_completed';reason='interrupted or not executed';}
   else if(t.status==='passed'){status='passed';reason='native case completed';}
   else{status='failed';reason='native execution error';}
  }
  const req=policy?.value?.performance_requirement;
  const performance={status:'not_assessed',observed_duration_ms:trustworthy?t.details?.duration_ms:null};
  if(trustworthy&&status==='passed'&&req)performance.status=t.details.duration_ms<=req.limit?'passed':'failed';
  return {key:t.key,file:t.owning_file,test_id:t.testId,name:t.name,native_status:t.status,functional:{status,reason},performance};
 });
 const states=cases.map(t=>t.functional.status);
 const functional=states.includes('failed')?'failed':!trustworthy?'unverified':states.includes('not_completed')?'not_completed':states.length&&states.every(s=>s==='passed')?'passed':'unverified';
 const perf=cases.map(t=>t.performance.status),performance=perf.includes('failed')?'failed':perf.length&&perf.every(s=>s==='passed')?'passed':'not_assessed';
 const valid=trustworthy&&functional==='passed'&&performance!=='failed'&&safety.status==='settled'&&c.status==='passed';
 return {schema_version:'N05-COMMON-ASSESSMENT-0.3',scope,bindings:c?.bindings??null,policy_sha256:policy?.sha256??null,native_status:c?.status??'unavailable',native_counts:c?.counts??null,record_integrity:trustworthy?'passed':'unavailable',errors:[...new Set(errors)],collector_error_codes:(c?.errors??[]).map(e=>e.code),functional:{status:functional},performance:{status:performance,requirement:policy?.value?.performance_requirement??null},safety,cases,observation:{status:trustworthy?'passed':'unavailable',scope:'native totals, file/host/Worker ownership and termination; optional phase trace completeness is separate'},valid_for_scope:valid,formal_eligible:valid&&scope==='formal_acceptance',full_proof_issued:false,actual_model_calls:0,R3_B:'undetermined',user_final_semantic_review:'not_run',approval_ids_only:['DEC01','DEC02','DEC03'],approval_expanded:false};
}
export function buildCommonReport(directory,collected,{scope,policy,expectedBindings}){
 const errors=[];let input=null,native_summary=null;
 try{
  const paths=collected.raw?.map(r=>r.path)??[];
  if(!paths.length||new Set(paths).size!==paths.length||!['input.json','native-events.jsonl','job-summary.json','helper-exit.json','raw.spec.txt','raw.tap'].every(p=>paths.includes(p)))throw new Error('Required raw descriptors missing or duplicate');
  for(const row of collected.raw){const bytes=fs.readFileSync(ordinaryFile(directory,row.path));if(bytes.length!==row.bytes||hash(bytes)!==row.sha256)throw new Error('Raw descriptor mismatch: '+row.path);}
  input=JSON.parse(fs.readFileSync(join(directory,'input.json'),'utf8'));
  const stream=fs.readFileSync(join(directory,'native-events.jsonl'),'utf8');if(!stream.endsWith('\n'))throw new Error('Truncated native stream');
  const totals=stream.trimEnd().split('\n').map(JSON.parse).filter(e=>e.type==='test:summary'&&!e.data?.file);
  const n=totals[0]?.data?.counts;
  native_summary={count:totals.length,counts:{test_count:n?.tests,passed:n?.passed,failed:n?.failed,cancelled:n?.cancelled,skipped:n?.skipped,todo:n?.todo},success:totals[0]?.data?.success};
 }catch(e){errors.push(e.message);}
 const evidence={status:errors.length?'unavailable':'passed',execution_context:input?.execution_context,native_summary};
 const report=commonAssessment(collected,{evidence,scope,policy,expectedBindings});
 report.raw_verification={status:evidence.status,errors,files:collected.raw?.length??0};return report;
}
export function formalReportGate(reports,bindings,policy,{expectedCount}={}){
 return inspectPolicy(policy?.value).status==='passed'&&Number.isSafeInteger(expectedCount)&&expectedCount>0&&Array.isArray(reports)&&reports.length===expectedCount&&reports.every(r=>r?.schema_version==='N05-COMMON-ASSESSMENT-0.3'&&r.scope==='formal_acceptance'&&same(r.bindings,bindings)&&r.policy_sha256===policy.sha256&&r.formal_eligible===true&&r.record_integrity==='passed'&&r.native_status==='passed'&&r.functional?.status==='passed'&&r.performance?.status!=='failed'&&r.safety?.status==='settled'&&r.approval_expanded===false&&r.R3_B==='undetermined');
}
