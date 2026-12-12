import {isDeepStrictEqual} from 'node:util';
import {countsOf} from '../scripts/test-run-profile-latency-v01.mjs';
import {LIMITS} from './stages.mjs';
const keys=['test_count','passed','failed','cancelled','skipped','todo'];
const equalSet=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(x=>b.includes(x));
const complete=c=>keys.every(k=>Number.isSafeInteger(c[k])&&c[k]>=0)&&c.test_count>0;
const knownBad=c=>['failed','cancelled','skipped','todo'].some(k=>c[k]>0);
export function validateStages(r,{expectedLimits=null}={}){
 const errors=[];const need=(v,m)=>{if(!v)errors.push(m);};
 need(r?.status==='passed'&&r.accepted===true,'T01 not passed');
 if(!r)return {status:'unavailable',errors};
 const phases=r.phases??{};
 for(const n of ['preparation','verification','cleanup']){const p=phases[n];need(p?.status==='passed'&&Number.isFinite(p.start_ms)&&Number.isFinite(p.end_ms)&&p.end_ms>=p.start_ms&&p.elapsed_ms===p.end_ms-p.start_ms&&p.limit_ms>0&&p.elapsed_ms<=p.limit_ms&&(!expectedLimits||p.limit_ms===expectedLimits[n]),'T01 phase invalid: '+n);}
 need(phases.preparation?.end_ms<=phases.verification?.start_ms&&phases.verification?.end_ms<=phases.cleanup?.start_ms,'T01 successful phase order invalid');
 const events=r.events??[];
 need(events.length>0&&events.every((e,i)=>e.seq===i+1&&e.run_id===r.run_id&&e.case_id===r.case_id&&e.pid===r.pid&&e.parent_pid===r.parent_pid&&(i===0||e.t_ms>=events[i-1].t_ms)),'Event identity/order invalid');
 for(const phase of ['preparation','verification','cleanup'])for(const event of ['start','settled','decision'])need(events.filter(e=>e.phase===phase&&e.event===event).length===1,'Missing/duplicate phase boundary '+phase+'/'+event);
 for(const phase of ['preparation','verification','cleanup']){const starts=events.filter(e=>e.phase===phase&&e.event==='start'),ends=events.filter(e=>e.phase===phase&&e.event==='settled'),decisions=events.filter(e=>e.phase===phase&&e.event==='decision');need(starts[0]?.seq<ends[0]?.seq&&ends[0]?.seq<decisions[0]?.seq,'Phase event ordering invalid');}
 need(Array.isArray(r.resources?.workers)&&r.resources.pid===r.pid,'Resource observations missing');
 if(r.resources?.workers)for(const w of r.resources.workers)need(Number.isInteger(w.thread_id)&&Number.isFinite(w.created_ms)&&Number.isFinite(w.exit_ms)&&w.exit_ms>=w.created_ms&&w.exit_ms<=phases.cleanup?.end_ms,'Worker exit invalid');
 need(Array.isArray(r.errors)&&r.errors.length===0,'Record errors present');
 need(r.verification_observed?.worker_jobs===4&&r.verification_observed?.behavior_assertions===6,'T01 original jobs/assertions not observed');
 return {status:errors.length?'failed':'passed',errors};
}
export function gateFull(fixed,bindings){
 const ids=Array.from({length:10},(_,i)=>'T'+String(i+1).padStart(2,'0'));
 const ok=fixed?.status==='passed'&&equalSet(fixed.cases?.map(x=>x.id),ids)&&fixed.cases.every(x=>x.status==='passed'&&x.quiescent===true)&&isDeepStrictEqual(fixed.bindings,bindings)&&fixed.file_concurrency===1&&fixed.repetitions===1&&fixed.automatic_retry===false;
 return {status:ok?'passed':'failed',full_starts_allowed:ok,automatic_retry:false,automatic_profile_change:false};
}
export async function startFullIfReady({fixed,bindings,start}){const gate=gateFull(fixed,bindings);return gate.full_starts_allowed?{gate,full_starts:1,result:await start()}:{gate,full_starts:0};}
export function aggregateFull(input){
 const errors=[];let failed=false,missing=false;
 const reject=(code,status='failed')=>{errors.push({code,status});failed||=status==='failed';missing||=status==='unavailable';};
 const need=(ok,code,status)=>{if(!ok)reject(code,status);};
 const {spec,tap,required_files,executed_files,processes,workers,bindings,candidate_before,candidate_after}=input;
 const s=countsOf(spec??''),t=countsOf((tap??'').replace(/^# /gm,''));
 for(const [kind,text] of [['spec',spec],['tap',(tap??'').replace(/^# /gm,'')]])for(const name of ['tests','pass','fail','cancelled','skipped','todo'])need(typeof text==='string'&&[...text.matchAll(new RegExp('^(?:ℹ\\s*)?'+name+'\\s+\\d+\\s*$','gm'))].length===1,'MISSING_OR_DUPLICATE_'+kind.toUpperCase()+'_'+name,'unavailable');
 if(knownBad(s)||knownBad(t))reject('KNOWN_TEST_FAILURE');
 need(complete(s)&&complete(t),'MISSING_FINAL_SUMMARY','unavailable');
 if(complete(s)&&complete(t))need(isDeepStrictEqual(s,t)&&s.passed===s.test_count,'SUMMARY_MISMATCH');
 need(equalSet(required_files,executed_files),'EXACT_FILE_COVERAGE');
 need(Array.isArray(input.file_results)&&equalSet(required_files,input.file_results.map(r=>r.file))&&input.file_results.every(r=>r.status==='passed'&&Number.isInteger(r.cases)&&r.cases>0)&&input.file_results.reduce((n,r)=>n+r.cases,0)===s.test_count,'CASE_TO_FILE_ACCOUNTING');
 need(typeof candidate_before==='string'&&/^[a-f0-9]{64}$/.test(candidate_before)&&candidate_before===candidate_after&&candidate_before===bindings?.candidate_sha256,'CODE_CHANGED_OR_UNBOUND');
 need(bindings&&['run_id','plan_sha256','test_inventory_sha256','dependency_inventory_sha256','runtime_version','executable_sha256'].every(k=>typeof bindings[k]==='string'&&bindings[k].length>0),'BINDINGS_MISSING','unavailable');
 need(isDeepStrictEqual(input.bindings_before,bindings)&&isDeepStrictEqual(input.bindings_after,bindings),'BINDINGS_CHANGED');
 need(input.preparation_status==='passed'&&gateFull(input.fixed,bindings).status==='passed','CURRENT_FIXED_OR_PREPARATION_REQUIRED');
 need(input.file_concurrency===4&&input.repetitions===1&&input.case_filter===null&&input.automatic_retry===false&&input.profile_changed===false,'PROFILE_CHANGED');
 need(Array.isArray(processes)&&processes.length>0,'PROCESS_RECORD_MISSING','unavailable');
 if(Array.isArray(processes))for(const p of processes){need(p.run_id===bindings?.run_id&&Number.isInteger(p.pid)&&p.pid>0&&Number.isInteger(p.parent_pid),'PROCESS_IDENTITY');need(p.closed===true&&p.exit_code===0&&p.signal===null&&!p.intervened&&p.quiescent===true,'PROCESS_NOT_QUIESCENT');need(p.owned_tree_observation_complete===true&&Array.isArray(p.observed_survivors)&&p.observed_survivors.length===0,'TREE_OBSERVATION_INCOMPLETE','unavailable');}
 need(Array.isArray(workers),'WORKER_RECORD_MISSING','unavailable');
 if(Array.isArray(workers)){need(new Set(workers.map(w=>w.pid+':'+w.thread_id)).size===workers.length,'WORKER_DUPLICATED');for(const w of workers)need(processes?.some(p=>p.pid===w.pid)&&w.run_id===bindings?.run_id&&Number.isInteger(w.thread_id)&&Number.isFinite(w.created_ms)&&Number.isFinite(w.exit_ms)&&w.exit_ms>=w.created_ms,'WORKER_EXIT_MISSING','unavailable');}
 const stage=validateStages(input.t01,{expectedLimits:LIMITS});need(stage.status==='passed','T01_STAGES_INVALID');
 need(input.t01?.resources?.workers?.length>0,'T01_WORKER_NOT_OBSERVED','unavailable');
 for(const w of input.t01?.resources?.workers??[])need(workers?.some(v=>v.pid===input.t01.pid&&v.thread_id===w.thread_id&&v.created_ms===w.created_ms&&v.exit_ms===w.exit_ms),'T01_WORKER_COVERAGE','unavailable');
 need(input.t01?.run_id===bindings?.run_id&&isDeepStrictEqual(input.t01?.bindings,bindings),'T01_BINDING_MISMATCH');
 const status=failed?'failed':missing?'unavailable':'passed';
 // This validates supplied evidence; it is deliberately not a proof writer.
 // Authored fixtures can exercise acceptance but never authorize execution.
 return {status,accepted:status==='passed',errors,spec_counts:s,tap_counts:t,t01:stage,provenance:input.provenance??'unverified',full_proof_issued:false,actual_model_calls:0,live_08_ready:false};
}
