import fs from 'node:fs';
import {join,resolve,basename} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {hash,safePath,versions,events,inspectPlan} from './common.mjs';

const positive=n=>Number.isSafeInteger(n)&&n>0;
const terminal=r=>r&&(Number.isInteger(r.code)&&r.signal===null||r.code===null&&typeof r.signal==='string'&&r.signal.length>0);
const statusOf=errors=>errors.some(e=>e.status==='failed')?'failed':errors.length?'unavailable':'passed';

// Data evaluator has no I/O or process APIs. Disk evidence is checked separately.
export function assessAuxiliary(packet){
 const errors=[...(packet.read_errors??[])],need=(ok,code,status='failed')=>{if(!ok)errors.push({code,status});};
 const {input,input_sha256,plan,plan_sha256,job,job_events=[],contexts=[],intent,rows=[],complete,raw_hashes,resources_valid}=packet;
 let child=null,processObservation='unresolved',exitPrecision=null,expectation='unverified';
 try{
  inspectPlan(plan,input);
  const c=plan.cases.find(c=>c.case_id===intent?.case_id);
  need(!!c,'AUX_UNKNOWN_CASE');
  if(!c||!intent)return finish();
  need(intent.schema_version===versions.intent&&intent.role==='local_fixture_auxiliary','AUX_INTENT_SCHEMA');
  need(intent.run_id===input.bindings.run_id&&intent.shard_id===input.shard_id&&intent.bindings_sha256===input.bindings_sha256&&intent.input_sha256===input_sha256&&intent.plan_sha256===plan_sha256,'AUX_IDENTITY');
  need(['local_check','diagnostic'].includes(intent.scope)&&intent.scope===plan.scope,'AUX_SCOPE');
  need(/^[a-zA-Z0-9-]+$/.test(intent.invocation_id??'')&&positive(intent.owner_pid),'AUX_INVOCATION');
  for(const k of ['owner_source','executable','fixture','environment','argv_shape','artifact_rel','expectation_ref'])need(same(intent[k],c[k]),'AUX_DECLARED_'+k.toUpperCase());
  need(resources_valid===true,'AUX_RESOURCE_INTEGRITY');
  const host=contexts.find(x=>x.rows?.[0]?.pid===intent.owner_pid&&x.rows[0].main_thread===true);
  need(!!host&&resolve(host.rows[0].root_file??'')===resolve(input.root,c.owner_source.path)&&input.files.some(f=>resolve(f)===resolve(input.root,c.owner_source.path)),'AUX_OWNER');
  need(job?.run_id===intent.run_id&&job?.shard_id===intent.shard_id&&job?.assigned_before_resume===true&&job.kill_on_close===true&&job.breakaway_allowed===false,'AUX_JOB_IDENTITY');
  need(job?.owned_tree_observation_complete===true&&job.quiescent===true&&job.active_processes===0&&job.total_processes===job.processes?.length,'AUX_JOB_INCOMPLETE','unavailable');
  need(new Set(job?.processes?.map(p=>p.pid)).size===job?.processes?.length,'AUX_DUPLICATE_PID');
  need(job_events.length>0&&job_events.every((e,i)=>e.seq===i+1&&e.run_id===intent.run_id&&e.shard_id===intent.shard_id),'AUX_JOB_EVENT_IDENTITY');
  if(!complete){need(false,'AUX_JOURNAL_INCOMPLETE','unavailable');return finish();}
  need(complete.schema_version===versions.journal&&complete.invocation_id===intent.invocation_id&&complete.run_id===intent.run_id&&complete.shard_id===intent.shard_id&&complete.finalization_count===1,'AUX_FINALIZATION');
  need(complete.intent_sha256===raw_hashes?.intent&&complete.events_sha256===raw_hashes?.events&&complete.events_bytes===raw_hashes?.events_bytes&&complete.last_seq===rows.length,'AUX_JOURNAL_HASH');
  need(Array.isArray(complete.persistence_errors)&&complete.persistence_errors.length===0,'AUX_JOURNAL_STORAGE','unavailable');
  const identity=r=>r.run_id===intent.run_id&&r.shard_id===intent.shard_id&&r.bindings_sha256===intent.bindings_sha256&&r.invocation_id===intent.invocation_id&&r.intent_sha256===raw_hashes.intent&&r.owner_pid===intent.owner_pid;
  need(rows.length>0&&rows.every((r,i)=>r.schema_version===versions.event&&identity(r)&&r.seq===i+1&&events.has(r.event)&&typeof r.owner_clock_id==='string'&&r.owner_clock_id===rows[0].owner_clock_id&&Number.isFinite(r.owner_monotonic_ms)&&r.owner_monotonic_ms>=0&&(i===0||r.owner_monotonic_ms>=rows[i-1].owner_monotonic_ms)),'AUX_EVENT_IDENTITY_SEQUENCE');
  const all=name=>rows.filter(r=>r.event===name),one=name=>all(name)[0];
  const attempts=all('spawn_attempt'),spawns=all('spawn_observed'),spawnErrors=all('spawn_error'),exits=all('exit_observed'),closes=all('close_observed');
  need(attempts.length===1&&rows[0]?.event==='spawn_attempt','AUX_SPAWN_ATTEMPT');
  need(spawns.length+spawnErrors.length===1&&spawns.length<=1&&spawnErrors.length<=1,'AUX_SPAWN_RESULT');
  child=spawns[0]?.child_pid??null;
  need(rows.filter(r=>!['spawn_attempt','spawn_error'].includes(r.event)).every(r=>r.child_pid===child),'AUX_EVENT_PID');
  const controls=all('control_requested'),results=all('control_result');
  need(new Set(controls.map(r=>r.control_id)).size===controls.length&&results.length===controls.length,'AUX_CONTROL_COUNT');
  for(const c of controls){const matches=results.filter(r=>r.control_id===c.control_id);need(c.child_pid===child&&positive(child)&&c.seq>(spawns[0]?.seq??Infinity)&&typeof c.reason==='string'&&['SIGTERM','SIGKILL','SIGINT'].includes(c.signal),'AUX_CONTROL_REQUEST');need(matches.length===1&&matches[0].seq>c.seq&&['sent','not_sent','threw','skipped_already_closed'].includes(matches[0].result),'AUX_CONTROL_RESULT');if(matches[0]?.result==='skipped_already_closed')need(closes.length===1&&closes[0].seq<c.seq,'AUX_SKIP_BEFORE_CLOSE');}
  for(const r of results){
   if(r.result==='sent')need(r.api_return===true&&r.api_invoked!==false,'AUX_CONTROL_API_RESULT');
   if(r.result==='not_sent'&&r.api_invoked!==false)need(r.api_return===false,'AUX_CONTROL_API_RESULT');
   if(r.result==='not_sent'&&r.api_invoked===false)need(r.api_return===null&&results.some(prior=>prior.control_id===r.reused_control_id&&prior.result==='sent'&&prior.seq<r.seq),'AUX_REUSED_CONTROL');
   if(['threw','skipped_already_closed'].includes(r.result))need(r.api_return===null,'AUX_CONTROL_API_RESULT');
  }
  for(const e of all('process_error'))need(e.seq>(spawns[0]?.seq??Infinity)&&typeof e.code==='string'&&(e.control_id===null||controls.some(c=>c.control_id===e.control_id)),'AUX_PROCESS_ERROR');
  if(child!==null){
   need(positive(child)&&child!==intent.owner_pid&&child!==job?.root_pid&&!input.files.some(f=>contexts.some(x=>x.rows?.[0]?.pid===child&&resolve(x.rows[0].root_file??'')===resolve(f))),'AUX_CHILD_ROLE');
   const member=job?.processes?.filter(p=>p.pid===child)??[];need(member.length===1&&job.processes.some(p=>p.pid===intent.owner_pid),'AUX_CHILD_JOB');
   const created=job_events.filter(e=>e.event==='process_created'&&e.pid===child);need(created.length===1,'AUX_CREATION_IDENTITY');
   if(member.length===1){const p=member[0];need(resolve(p.image??'')===resolve(intent.executable.path),'AUX_IMAGE');need(Number.isFinite(p.exit_upper_bound_ms)&&p.exit_upper_bound_ms>=p.created_ms&&['completion_notification','kernel_job_active_zero'].includes(p.exit_observation),'AUX_OS_EXIT','unavailable');exitPrecision=p.exit_observation==='completion_notification'?'observed_notification':'upper_bound';if(p.exit_observation==='completion_notification')need(Number.isFinite(p.exit_ms),'AUX_OS_EXIT','unavailable');}
   need(exits.length===1&&closes.length===1,'AUX_CLOSE_MISSING','unavailable');
   if(exits.length&&closes.length){need(terminal(exits[0])&&terminal(closes[0])&&exits[0].seq>spawns[0].seq&&closes[0].seq>exits[0].seq&&same([exits[0].code,exits[0].signal],[closes[0].code,closes[0].signal]),'AUX_EXIT_CLOSE');if(closes[0].signal===null&&member[0]?.exit_code!==null&&member[0]?.exit_code!==undefined)need(closes[0].code===member[0].exit_code,'AUX_NATIVE_EXIT_MISMATCH');processObservation='exited';}
   const own=contexts.filter(x=>x.rows?.[0]?.pid===child);
   for(const ctx of own){const f=ctx.rows[0];need(f.main_thread===true&&f.thread_id===0&&f.parent_pid===intent.owner_pid&&ctx.rows.every((r,i)=>r.seq===i+1&&r.run_id===intent.run_id&&r.shard_id===intent.shard_id&&r.bindings_sha256===intent.bindings_sha256&&r.pid===child&&r.thread_id===0),'AUX_CONTEXT_CONTRADICTION');need(!ctx.rows.some(r=>r.event.startsWith('worker_')),'AUX_WORKER_CONTRADICTION');const ended=ctx.rows.at(-1);if(ended.event!=='context_exit')need(results.some(r=>r.result==='sent')&&closes.length===1,'AUX_JS_EXIT_MISSING','unavailable');else need(ended.worker_export_intact===true,'AUX_CONTEXT_CONTRADICTION');}
   const wanted=packet.expectation;
   if(wanted&&closes.length===1){expectation=same(wanted.terminal,{code:closes[0].code,signal:closes[0].signal})&&same(wanted.controls,results.map(r=>r.result))&&same(wanted.process_errors,all('process_error').map(r=>r.code))?'matched':'mismatched';}
  }else{
   need(c.executable.target_kind==='authored_missing_target'&&spawnErrors.length===1&&spawnErrors[0].child_pid===null&&typeof spawnErrors[0].code==='string'&&closes.length===1&&terminal(closes[0])&&closes[0].seq>spawnErrors[0].seq&&exits.length===0&&controls.length===0,'AUX_SPAWN_FAILURE');
   processObservation='spawn_failed';expectation=packet.expectation?.spawn_error===spawnErrors[0]?.code?'matched':'mismatched';
  }
  need(!rows.some(r=>r.event==='journal_failed'),'AUX_JOURNAL_STORAGE','unavailable');
 }catch(e){errors.push({code:e.code??'AUX_MALFORMED',status:'failed'});}
 return finish();
 function finish(){const status=statusOf(errors);return {schema_version:versions.assessment,invocation_id:intent?.invocation_id??null,case_id:intent?.case_id??null,evidence_status:status,eligible_pid:status==='passed'?child:null,process_observation:processObservation,control_outcome:rows.filter(r=>r.event==='control_result').length>1?'multiple':rows.find(r=>r.event==='control_result')?.result??'not_requested',error_events:rows.filter(r=>r.event==='process_error'),fixture_expectation:status==='passed'?expectation:'unverified',transport_status:complete?.transport_status??null,native_status:'reported_separately',exit_precision:exitPrecision,termination_attribution:rows.some(r=>r.event==='control_requested')?'undetermined':'not_requested',context_evidence_source:status==='passed'?'verified_parent_and_job':'unavailable',functional:{status:status!=='passed'?'unverified':expectation==='matched'?'passed':expectation==='mismatched'?'failed':'unverified'},safety:{status:job?.owned_tree_observation_complete&&job.quiescent&&job.active_processes===0?'settled':'unverified'},performance:{status:'not_assessed'},errors};}
}

export function inspectAuxiliaryDirectory(directory,{input,job,contexts=[]}={}){
 const dir=resolve(directory),errors=[],raw=[],assessments=[],eligible=new Set();
 const fail=(code,status='failed')=>errors.push({code,status});
 const read=(base,path,{json=true,required=true}={})=>{try{const p=safePath(base,path),b=fs.readFileSync(p);if(base===dir)raw.push({path,sha256:hash(b),bytes:b.length});return {bytes:b,value:json?JSON.parse(b):b.toString('utf8')};}catch(e){if(required)fail(e.code?.startsWith('AUX_PATH')?e.code:e.code==='ENOENT'?'AUX_RECORD_MISSING':'AUX_RECORD_INVALID',e.code==='ENOENT'?'unavailable':'failed');return null;}};
 const exists=fs.existsSync(join(dir,'aux'));if(!input?.aux_plan){if(exists)fail('AUX_UNDECLARED_DIRECTORY');return {errors,raw,assessments,eligible_pids:[]};}
 const p=read(dir,input.aux_plan.path),ib=read(dir,'input.json'),je=read(dir,'job-events.jsonl',{json:false});
 if(!p||!ib||!je)return {errors,raw,assessments,eligible_pids:[]};
 let plan=p.value,jobEvents=[];if(hash(p.bytes)!==input.aux_plan.sha256)fail('AUX_PLAN_HASH');
 try{inspectPlan(plan,input);jobEvents=je.value.trimEnd().split('\n').filter(Boolean).map(JSON.parse);if(!je.value.endsWith('\n'))fail('AUX_JOB_EVENTS_TRUNCATED','unavailable');}catch(e){fail(e.code??'AUX_PLAN_INVALID');return {errors,raw,assessments,eligible_pids:[]};}
 let names=[];try{names=fs.readdirSync(safePath(dir,'aux',{directory:true}));}catch(e){fail('AUX_DIRECTORY_MISSING','unavailable');}
 const used=new Set();
 for(const id of names){
  const start=errors.length;if(!/^[a-zA-Z0-9-]+$/.test(id)){fail('AUX_INVOCATION_PATH');continue;}
  const intent=read(dir,'aux/'+id+'/intent.json'),completionExists=fs.existsSync(join(dir,'aux',id,'journal-complete.json'));
  const complete=read(dir,'aux/'+id+'/journal-complete.json'),eventBytes=read(dir,'aux/'+id+'/events.jsonl',{json:false});
  let rows=[];
  if(eventBytes){try{if(!eventBytes.value.endsWith('\n'))throw new Error('partial');rows=eventBytes.value.trimEnd().split('\n').filter(Boolean).map(JSON.parse);}catch{fail('AUX_EVENTS_INVALID',completionExists?'failed':'unavailable');}}
  const c=plan.cases.find(c=>c.case_id===intent?.value?.case_id);let expectation=null,resourcesValid=true;
  if(c){if(used.has(c.case_id))fail('AUX_DUPLICATE_INVOCATION');used.add(c.case_id);
   for(const d of [c.owner_source,c.fixture,c.expectation_ref]){const f=read(input.root,d.path,{json:d===c.expectation_ref});if(!f||hash(f.bytes)!==d.sha256){resourcesValid=false;fail('AUX_RESOURCE_INTEGRITY');}if(d===c.expectation_ref)expectation=f?.value;}
   try{if(c.executable.target_kind==='authored_missing_target'){if(fs.existsSync(c.executable.path))throw new Error();}else if(hash(fs.readFileSync(c.executable.path))!==c.executable.sha256)throw new Error();safePath(input.root,c.artifact_rel,{missing:true});}catch{resourcesValid=false;fail('AUX_RESOURCE_INTEGRITY');}
  }
  const r=assessAuxiliary({input,input_sha256:hash(ib.bytes),plan,plan_sha256:hash(p.bytes),job,job_events:jobEvents,contexts,intent:intent?.value,rows,complete:complete?.value,raw_hashes:{intent:intent&&hash(intent.bytes),events:eventBytes&&hash(eventBytes.bytes),events_bytes:eventBytes?.bytes.length},resources_valid:resourcesValid,expectation,read_errors:errors.slice(start)});
  assessments.push(r);errors.push(...r.errors);if(r.evidence_status==='passed'&&r.fixture_expectation==='mismatched')fail('AUX_EXPECTATION_MISMATCH');if(r.eligible_pid!==null)eligible.add(r.eligible_pid);
 }
 for(const c of plan.cases)if(!used.has(c.case_id))fail('AUX_EXPECTED_INVOCATION_MISSING','unavailable');
 if(errors.length)eligible.clear();
 return {errors,raw,assessments,eligible_pids:[...eligible]};
}
