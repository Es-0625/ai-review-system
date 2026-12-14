import {inspectLocalTransport} from '../auxiliary-v01/local-transport.mjs';
import {inspectAuxiliaryDirectory} from '../auxiliary-v01/contract.mjs';
import fs from 'node:fs';import {join,resolve,basename,relative,isAbsolute} from 'node:path';import {isDeepStrictEqual as same} from 'node:util';
import {inspectNestedDirectory} from '../acceptance-observer-v01/contract.mjs';
import {countsOf} from '../scripts/test-run-profile-latency-v01.mjs';import {validateStages} from '../acceptance-v01/aggregate.mjs';import {LIMITS} from '../acceptance-v01/stages.mjs';import {hash} from './owned-run.mjs';
const keys=['test_count','passed','failed','cancelled','skipped','todo'],norm=c=>({test_count:c?.tests,passed:c?.passed,failed:c?.failed,cancelled:c?.cancelled,skipped:c?.skipped,todo:c?.todo});
const setSame=(a,b)=>a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(v=>b.includes(v));
const sig=x=>JSON.stringify([x.name,x.nesting,x.test_type??x.details?.type??'test']);
const multi=items=>items.reduce((m,v)=>(m[v]=(m[v]??0)+1,m),{});
export function collectShard(directory,options={}){try{return collectBody(directory,options);}catch(e){return {status:'failed',accepted:false,errors:[{code:'MALFORMED_COLLECTION_INPUT',status:'failed',detail:e.message}],actual_model_calls:0,full_proof_issued:false};}}
function collectBody(directory,{expectedBindings,expectedFiles,expectedPattern=null,expectedConcurrency,requireT01=false}={}){
 const errors=[],raw=[],dir=resolve(directory);let knownFailure=false;
 const reject=(code,status='failed',detail=null)=>{errors.push({code,status,detail});if(status==='failed')knownFailure=true;};
 const need=(ok,code,status,detail)=>{if(!ok)reject(code,status,detail);};
 const read=(rel,json=false)=>{try{const p=join(dir,rel);if(fs.lstatSync(p).isSymbolicLink())throw new Error('Record link forbidden');const b=fs.readFileSync(p);raw.push({path:rel,sha256:hash(b),bytes:b.length});return json?JSON.parse(b):b.toString('utf8');}catch(e){reject('RECORD_UNAVAILABLE','unavailable',{path:rel,message:e.message});return null;}};
 const lines=rel=>{const text=read(rel);if(text===null)return [];try{if(!text.endsWith('\n'))throw new Error('Truncated JSONL');return text.trim()?text.trimEnd().split('\n').map(JSON.parse):[];}catch(e){reject('EVENT_STREAM_INVALID','unavailable',{path:rel,message:e.message});return [];}};
 const input=read('input.json',true),job=read('job-summary.json',true),helper=read('helper-exit.json',true),spec=read('raw.spec.txt'),tap=read('raw.tap'),native=lines('native-events.jsonl');
 const bindings=expectedBindings??input?.bindings,files=(expectedFiles??input?.files??[]).map(p=>resolve(p)),pattern=expectedPattern;
 const identity=r=>r?.run_id===bindings?.run_id&&r?.shard_id===input?.shard_id;
 need(!!input&&same(input.bindings,bindings)&&input.bindings_sha256===hash(JSON.stringify(bindings)),'INPUT_BINDING',input?'failed':'unavailable');
 need(input&&setSame(input.files.map(p=>resolve(p)),files)&&input.pattern===pattern&&input.concurrency===(expectedConcurrency??input.concurrency),'INPUT_SELECTION',input?'failed':'unavailable');
 need(job&&identity(job)&&job.assigned_before_resume===true&&job.kill_on_close===true&&job.breakaway_allowed===false,'JOB_OWNERSHIP',job?'failed':'unavailable');
 need(job?.owned_tree_observation_complete===true&&job.quiescent===true&&job.active_processes===0&&job.total_processes>0&&job.total_processes===job.processes?.length,'JOB_TREE_INCOMPLETE','unavailable');
 need(helper?.code===0&&helper.signal===null&&!helper.spawn_error&&job?.root_exit_code===0&&!job?.interventions?.length&&job?.status==='passed','PROCESS_FAILURE',job&&helper?'failed':'unavailable');
 const jobPids=new Set(job?.processes?.map(p=>p.pid));
 const delegatedPids=new Set(),delegations=[];
 for(const n of fs.readdirSync(dir).filter(n=>/^delegation-.+-intent\.json$/.test(n))){
  const intent=read(n,true),result=read(n.replace('-intent.json','-result.json'),true);
  try{
   const rel=relative(join(input.root,'records'),resolve(intent.directory));need(intent.parent_run_id===bindings.run_id&&intent.parent_shard_id===input.shard_id&&jobPids.has(intent.owner_pid)&&rel&&!rel.startsWith('..')&&!isAbsolute(rel),'DELEGATION_OWNER');
   if(!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('Unsafe nested scope path');
   const p=join(intent.directory,'job-summary.json');if(fs.lstatSync(p).isSymbolicLink())throw new Error('Nested job alias');const b=fs.readFileSync(p),nested=JSON.parse(b);
   need(result?.directory===intent.directory&&result.job_summary_sha256===hash(b)&&result.quiescent===true&&nested.quiescent===true&&nested.owned_tree_observation_complete===true&&nested.run_id===intent.run_id&&nested.shard_id===intent.shard_id&&nested.active_processes===0&&nested.processes.every(p=>jobPids.has(p.pid))&&jobPids.has(result.helper_pid),'DELEGATION_NOT_QUIESCENT','unavailable');
   if(result?.job_summary_sha256===hash(b)&&nested.quiescent&&nested.owned_tree_observation_complete&&nested.processes.every(p=>jobPids.has(p.pid)))for(const p of nested.processes)delegatedPids.add(p.pid);
   delegations.push({intent:n,result:n.replace('-intent.json','-result.json'),job_summary_sha256:hash(b),processes:nested.processes.length,status:nested.status,quiescent:nested.quiescent});
  }catch(e){reject('DELEGATION_RECORD_UNAVAILABLE','unavailable',e.message);}
 }
 if(job?.processes)need(new Set(job.processes.map(p=>p.pid)).size===job.processes.length&&job.processes.every(p=>Number.isInteger(p.pid)&&Number.isFinite(p.created_ms)&&['completion_notification','kernel_job_active_zero'].includes(p.exit_observation)&&Number.isFinite(p.exit_upper_bound_ms)&&p.exit_upper_bound_ms>=p.created_ms),'PROCESS_ACCOUNTING');
 need(native.length>1&&native[0].type==='collector:start'&&native.at(-1).type==='collector:end','NATIVE_STREAM_INCOMPLETE','unavailable');
 need(native.every((e,i)=>e.seq===i+1&&identity(e)&&e.bindings_sha256===input?.bindings_sha256&&e.pid===job?.root_pid),'NATIVE_IDENTITY_OR_SEQUENCE');
 const s=countsOf(spec??''),t=countsOf((tap??'').replace(/^# /gm,''));
 for(const [kind,text] of [['spec',spec],['tap',tap?.replace(/^# /gm,'')]])for(const name of ['tests','pass','fail','cancelled','skipped','todo'])need(typeof text==='string'&&[...text.matchAll(new RegExp('^(?:ℹ\\s*)?'+name+'\\s+\\d+\\s*$','gm'))].length===1,'FINAL_SUMMARY_MISSING_OR_DUPLICATED','unavailable',kind+':'+name);
 need(keys.every(k=>Number.isInteger(s[k])&&s[k]>=0)&&s.test_count>0&&same(s,t),'SPEC_TAP_COUNTS',spec!==null&&tap!==null?'failed':'unavailable');
 if(['failed','cancelled','skipped','todo'].some(k=>s[k]>0||t[k]>0))reject('KNOWN_NATIVE_FAILURE');
 const totals=native.filter(e=>e.type==='test:summary'&&!e.data?.file);need(totals.length===1&&(spec===null||same(norm(totals[0]?.data?.counts),s))&&totals[0]?.data?.success===true,'NATIVE_TOTALS',totals.length?'failed':'unavailable');
 // test:pass/fail are declaration ordered. A per-file summary closes that
 // file's segment, including declarations located in a shared helper module.
 const fileResults=[];let pending=[];
 for(const e of native){
  if(['test:pass','test:fail'].includes(e.type))pending.push({...e.data,status:e.type==='test:pass'?'passed':'failed'});
  if(e.type==='test:summary'&&e.data?.file){
   const file=resolve(e.data.file),cases=pending.filter(c=>c.details?.type!=='suite');pending=[];
   need(cases.length===e.data.counts.tests&&new Set(cases.map(c=>c.testId)).size===cases.length,'CASE_FILE_COUNT_OR_DUPLICATE','failed',file);
   need(e.data.success===true&&cases.every(c=>c.status==='passed'&&!c.skip&&!c.todo&&!c.details?.attempt&&!c.details?.passed_on_attempt),'CASE_FILE_FAILURE','failed',file);
   fileResults.push({file,status:e.data.success?'passed':'failed',counts:norm(e.data.counts),cases});
  }
 }
 need(pending.length===0&&setSame(fileResults.map(r=>r.file),files),'EXACT_FILE_COVERAGE',native.length?'failed':'unavailable');
 if(spec!==null&&native.length)for(const key of keys)need(fileResults.reduce((n,r)=>n+(r.counts[key]??NaN),0)===s[key],'FILE_TOTAL_MISMATCH','failed',key);
 if(pattern){const only=fileResults.flatMap(r=>r.cases);need(only.length===1&&new RegExp(pattern).test(only[0].name),'FIXED_CASE_SELECTION');}
 const contexts=[];for(const n of fs.readdirSync(dir).filter(n=>/^context-\d+-\d+\.jsonl$/.test(n))){const rows=lines(n);contexts.push({path:n,rows});need(rows.length>0&&rows[0].event==='context_start'&&rows.every((r,i)=>r.seq===i+1&&identity(r)&&r.bindings_sha256===input?.bindings_sha256&&jobPids.has(r.pid)&&r.pid===rows[0].pid&&r.thread_id===rows[0].thread_id),'CONTEXT_IDENTITY','failed',n);}
 const hosts=contexts.filter(c=>c.rows[0]?.main_thread===true),workers=[];
 for(const f of fileResults){
  const matching=hosts.filter(c=>c.rows[0].root_file&&resolve(c.rows[0].root_file)===f.file);need(matching.length===1,'FILE_HOST_MISSING_OR_DUPLICATE','unavailable',f.file);
  if(matching.length===1){
   const c=matching[0],starts=c.rows.filter(e=>e.event==='test_start'&&e.test_type!=='suite'),ends=c.rows.filter(e=>e.event==='test_end'&&e.test_type!=='suite');
   const withoutInternalRoot=rows=>{const m=multi(rows.map(sig)),key=JSON.stringify(['<root>',0,'test']);if(m[key]){m[key]--;if(m[key]===0)delete m[key];}return m;};
   need(starts.every(e=>resolve(e.root_file)===f.file&&resolve(e.source_file)===f.file)&&ends.every(e=>resolve(e.root_file)===f.file)&&same(withoutInternalRoot(starts),multi(f.cases.map(sig)))&&same(withoutInternalRoot(ends),multi(f.cases.map(sig))),'CASE_HOST_CROSSCHECK','failed',f.file);f.host_pid=c.rows[0].pid;
  }
 }
 const fileHostPids=new Set(fileResults.map(f=>f.host_pid)),forcedAux=new Map(),auxiliaryControls=[];
 for(const n of fs.readdirSync(dir).filter(n=>/^aux-control-.+\.json$/.test(n))){
  const c=read(n,true),pids=c?[c.root_pid,...(c.declared_descendants??[])]:[];
  const valid=c&&identity(c)&&c.scope_kind==='owned_local_child_control'&&fileHostPids.has(c.owner_pid)&&c.closed===true&&c.quiescent===true&&pids.length>0&&pids.every(p=>Number.isInteger(p)&&jobPids.has(p)&&p!==job.root_pid&&!fileHostPids.has(p));
  need(valid,'AUXILIARY_CONTROL_BINDING','failed',n);
  if(valid&&c.intervened===true&&job.owned_tree_observation_complete&&job.active_processes===0)for(const pid of pids)forcedAux.set(pid,n);
  auxiliaryControls.push({record:n,valid:!!valid,intervened:c?.intervened,quiescent:c?.quiescent,pids});
 }
 const auxEvidence=inspectAuxiliaryDirectory(dir,{input,job,contexts});
 for(const e of auxEvidence.errors)reject(e.code,e.status);
 for(const r of auxEvidence.raw)if(!raw.some(x=>x.path===r.path))raw.push(r);
 const localTransport=inspectLocalTransport(dir,{input,job,contexts});
 for(const e of localTransport.errors)reject(e.code,e.status,e.detail);
 raw.push(...localTransport.raw);
 const eligibleAux=new Set([...auxEvidence.eligible_pids,...localTransport.eligible_pids]);
 const auxiliaryExits=[];
 for(const c of contexts){
  const first=c.rows[0];if(!first)continue;
  if(first.main_thread){
   const jsExit=c.rows.at(-1)?.event==='context_exit'&&c.rows.at(-1).worker_export_intact===true;
   if(!jsExit&&eligibleAux.has(first.pid))auxiliaryExits.push({pid:first.pid,js_exit_event_observed:false,exit_observation:'verified_parent_and_job'});
   else if(!jsExit&&forcedAux.has(first.pid))auxiliaryExits.push({pid:first.pid,js_exit_event_observed:false,exit_observation:'kernel_job_active_zero',exit_upper_bound_ms:job.processes.find(p=>p.pid===first.pid)?.exit_upper_bound_ms,control_record:forcedAux.get(first.pid)});
   else need(jsExit,'HOST_EXIT_OR_OBSERVER_MISSING','unavailable',c.path);
  }
  const created=c.rows.filter(r=>r.event==='worker_create'),exits=c.rows.filter(r=>r.event==='worker_exit');
  need(created.length===exits.length&&new Set(created.map(r=>r.worker_thread_id)).size===created.length,'WORKER_COUNT','unavailable',c.path);
  for(const w of created){const matches=exits.filter(r=>r.worker_thread_id===w.worker_thread_id);need(matches.length===1&&matches[0].t_ms>=w.t_ms,'WORKER_EXIT','unavailable',c.path);if(matches.length===1)workers.push({pid:w.pid,thread_id:w.worker_thread_id,observer_thread_id:w.thread_id,created_ms:w.t_ms,exit_ms:matches[0].t_ms,exit_code:matches[0].exit_code});}
 }
 // CLI's root does not run --import; it is identified by the reporter. Other
 // Node descendants must have a main-thread context, even if they exit quickly.
 for(const p of job?.processes??[])if(p.pid!==job.root_pid&&p.image&&basename(p.image).toLowerCase()==='node.exe')need(eligibleAux.has(p.pid)||delegatedPids.has(p.pid)||hosts.some(c=>c.rows[0]?.pid===p.pid),'NODE_DESCENDANT_CONTEXT_MISSING','unavailable',p.pid);
 let t01=null;
 if(requireT01){
  const stageRoot=join(dir,'stages'),names=fs.existsSync(stageRoot)?fs.readdirSync(stageRoot):[];need(names.length===1,'T01_RECORD_COUNT','unavailable');
  if(names.length===1){t01=read('stages/'+names[0]+'/summary.json',true);need(t01&&same(t01.bindings,bindings)&&t01.run_id===bindings?.run_id&&jobPids.has(t01.pid)&&validateStages(t01,{expectedLimits:LIMITS}).status==='passed','T01_STAGE_BINDING');
   for(const w of t01?.resources?.workers??[])need(workers.some(v=>v.pid===t01.pid&&v.thread_id===w.thread_id),'T01_WORKER_NOT_OBSERVED','unavailable');
  }
 }
 const nested=inspectNestedDirectory(dir,{input,job});
 for(const row of nested){for(const e of row.errors)reject(e.code,e.status,{id:row.id,detail:e.detail});for(const rec of row.raw)if(!raw.some(r=>r.path===rec.path))raw.push(rec);}
 const status=knownFailure?'failed':errors.length?'unavailable':'passed';
 return {schema_version:'N05-COLLECTED-SHARD-0.1',status,accepted:status==='passed',bindings,shard_id:input?.shard_id,files:fileResults,counts:s,tap_counts:t,job,workers,delegations,nested_observations:nested.map(({raw,...row})=>row),local_transport_evidence:localTransport.assessments,auxiliary_evidence:auxEvidence.assessments,auxiliary_controls:auxiliaryControls,auxiliary_control_exits:auxiliaryExits,t01,errors,raw,actual_model_calls:0,full_proof_issued:false};
}
