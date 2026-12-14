// Read-only parent observation for exactly pinned, local test server scripts.
// This is neither model execution authority nor a general Node exemption.
import fs from 'node:fs';import {join,resolve,relative,isAbsolute,basename} from 'node:path';import {randomUUID} from 'node:crypto';
import {isDeepStrictEqual as same} from 'node:util';
import {observationScope} from '../acceptance-observer-v01/contract.mjs';
import {hash,put,safePath} from './common.mjs';import {createJournal} from './journal.mjs';
const VERSION='N05-LOCAL-TRANSPORT-POLICY-0.1';
export const fixturePaths=['candidate/test/support/fake-appserver.mjs','candidate/test/support/p3c-fake-server.mjs','candidate/test/support/latency-appserver.mjs'];
const descriptor=(root,path)=>{const b=fs.readFileSync(safePath(root,path));return {path,sha256:hash(b),bytes:b.length};};
export function localTransportPolicy(root,files){
 return {schema_version:VERSION,scope:'owned_local_tests',actual_model_execution_allowed:false,
  executable:{path:process.execPath,sha256:hash(fs.readFileSync(process.execPath))},
  owners:files.map(p=>descriptor(root,relative(root,p).replaceAll('\\','/'))),
  fixtures:fixturePaths.filter(p=>fs.existsSync(join(root,p))).map(p=>descriptor(root,p))};
}
export function beginLocalTransport({executable,args,artifactDirectory,workingDirectory}){
 if(!process.env.N05_COLLECT_DIR||resolve(executable)!==resolve(process.execPath)||!args[0])return null;
 const scope=observationScope(),policy=scope.input.local_transport_policy;
 if(!policy)return null;
 const fixture=policy.fixtures?.find(p=>resolve(scope.root,p.path)===resolve(args[0]));if(!fixture)return null;
 if(policy.schema_version!==VERSION||policy.scope!=='owned_local_tests'||policy.actual_model_execution_allowed!==false)throw new Error('LOCAL_TRANSPORT_POLICY');
 const owner=policy.owners.find(p=>resolve(scope.root,p.path)===resolve(process.argv[1]??''));
 if(!owner||!scope.input.files.some(p=>resolve(p)===resolve(process.argv[1])))throw new Error('LOCAL_TRANSPORT_OWNER');
 for(const p of [owner,fixture])if(hash(fs.readFileSync(safePath(scope.root,p.path)))!==p.sha256)throw new Error('LOCAL_TRANSPORT_SOURCE_CHANGED');
 if(resolve(policy.executable.path)!==resolve(executable)||hash(fs.readFileSync(executable))!==policy.executable.sha256)throw new Error('LOCAL_TRANSPORT_EXECUTABLE');
 for(const p of [artifactDirectory,workingDirectory]){const rel=relative(scope.root,resolve(p));if(rel&&(rel.startsWith('..')||isAbsolute(rel)))throw new Error('LOCAL_TRANSPORT_PATH');}
 const id='local-transport-'+randomUUID(),directory=join(scope.directory,id);
 const intent={schema_version:'N05-LOCAL-TRANSPORT-INTENT-0.1',invocation_id:id,...scope.identity,
  input_sha256:scope.input_sha256,policy_sha256:hash(JSON.stringify(policy)),owner_pid:process.pid,owner_source:owner,
  executable:policy.executable,fixture,args_sha256:hash(JSON.stringify(args)),artifact_rel:relative(scope.root,artifactDirectory).replaceAll('\\','/'),
  actual_model_execution_allowed:false,expected_workers:0,expected_descendants:0};
 return lazyJournal(()=>createJournal({directory,intent}));
}
export function lazyJournal(factory){
 let journal=null;
 const requireJournal=()=>{if(!journal)throw new Error('LOCAL_TRANSPORT_ATTEMPT_REQUIRED');return journal;};
 return {attempt(){if(journal)throw new Error('LOCAL_TRANSPORT_DUPLICATE_ATTEMPT');journal=factory();return journal.attempt();},
  spawnThrow(...args){return requireJournal().spawnThrow(...args);},attach(...args){return requireJournal().attach(...args);},
  stop(...args){return requireJournal().stop(...args);},artifactFailure(...args){return journal?.artifactFailure(...args);},
  finish(...args){return journal?journal.finish(...args):{status:'not_started',actual_spawn_attempts:0};}};
}
export function assessLocalTransport({input,input_sha256,job,contexts,intent,complete,rows,hashes,resources_valid}){
 const errors=[],need=(v,code,status='failed')=>{if(!v)errors.push({code,status});};let pid=null;
 try{
  const p=input?.local_transport_policy;
  need(p?.schema_version===VERSION&&p.scope==='owned_local_tests'&&p.actual_model_execution_allowed===false,'LOCAL_TRANSPORT_POLICY');
  need(intent?.schema_version==='N05-LOCAL-TRANSPORT-INTENT-0.1'&&intent.actual_model_execution_allowed===false&&intent.expected_workers===0&&intent.expected_descendants===0,'LOCAL_TRANSPORT_INTENT');
  need(intent.run_id===input.bindings.run_id&&intent.shard_id===input.shard_id&&intent.bindings_sha256===input.bindings_sha256&&intent.input_sha256===input_sha256&&intent.policy_sha256===hash(JSON.stringify(p)),'LOCAL_TRANSPORT_BINDING');
  need(p.owners.some(x=>same(x,intent.owner_source))&&p.fixtures.some(x=>same(x,intent.fixture))&&fixturePaths.includes(intent.fixture.path)&&same(p.executable,intent.executable)&&resources_valid,'LOCAL_TRANSPORT_RESOURCES');
  const owner=contexts.find(c=>c.rows[0]?.pid===intent.owner_pid&&c.rows[0]?.main_thread===true);
  need(owner&&resolve(owner.rows[0].root_file??'')===resolve(input.root,intent.owner_source.path)&&input.files.some(f=>resolve(f)===resolve(input.root,intent.owner_source.path)),'LOCAL_TRANSPORT_OWNER');
  need(job.run_id===intent.run_id&&job.shard_id===intent.shard_id&&job.assigned_before_resume&&job.kill_on_close&&!job.breakaway_allowed&&job.owned_tree_observation_complete&&job.quiescent&&job.active_processes===0&&job.total_processes===job.processes.length,'LOCAL_TRANSPORT_JOB','unavailable');
  need(complete&&complete.invocation_id===intent.invocation_id&&complete.run_id===intent.run_id&&complete.shard_id===intent.shard_id&&complete.finalization_count===1&&complete.intent_sha256===hashes.intent&&complete.events_sha256===hashes.events&&complete.events_bytes===hashes.events_bytes&&complete.last_seq===rows.length&&complete.persistence_errors?.length===0,'LOCAL_TRANSPORT_JOURNAL','unavailable');
  need(rows.length>0&&rows.every((r,i)=>r.seq===i+1&&r.invocation_id===intent.invocation_id&&r.run_id===intent.run_id&&r.shard_id===intent.shard_id&&r.bindings_sha256===intent.bindings_sha256&&r.intent_sha256===hashes.intent&&r.owner_pid===intent.owner_pid&&r.owner_clock_id===rows[0].owner_clock_id&&Number.isFinite(r.owner_monotonic_ms)&&(i===0||r.owner_monotonic_ms>=rows[i-1].owner_monotonic_ms)),'LOCAL_TRANSPORT_EVENTS');
  const select=name=>rows.filter(r=>r.event===name),attempt=select('spawn_attempt'),spawns=select('spawn_observed'),exits=select('exit_observed'),closes=select('close_observed'),requests=select('control_requested'),controls=select('control_result');
  need(attempt.length===1&&rows[0].event==='spawn_attempt'&&spawns.length===1&&select('spawn_error').length===0,'LOCAL_TRANSPORT_SPAWN');
  pid=spawns[0]?.child_pid;
  need(Number.isSafeInteger(pid)&&pid>0&&pid!==intent.owner_pid&&pid!==job.root_pid&&!input.files.some(f=>contexts.some(c=>c.rows[0]?.pid===pid&&resolve(c.rows[0].root_file??'')===resolve(f))),'LOCAL_TRANSPORT_CHILD_ROLE');
  need(rows.filter(r=>r.event!=='spawn_attempt').every(r=>r.child_pid===pid),'LOCAL_TRANSPORT_PID');
  const processes=job.processes.filter(p=>p.pid===pid),child=processes[0];
  need(processes.length===1&&job.processes.some(p=>p.pid===intent.owner_pid),'LOCAL_TRANSPORT_MEMBERSHIP');
  need(child&&resolve(child.image??'')===resolve(intent.executable.path)&&child.in_owned_job===true&&typeof child.creation_filetime==='string'&&child.image_identity?.status==='verified'&&child.image_identity.sha256===intent.executable.sha256,'LOCAL_TRANSPORT_IMAGE');
  need(child&&Number.isFinite(child.exit_upper_bound_ms)&&child.exit_upper_bound_ms>=child.created_ms,'LOCAL_TRANSPORT_OS_EXIT','unavailable');
  const terminal=r=>r&&(Number.isInteger(r.code)&&r.signal===null||r.code===null&&typeof r.signal==='string');
  need(exits.length===1&&closes.length===1&&terminal(exits[0])&&terminal(closes[0])&&same([exits[0]?.code,exits[0]?.signal],[closes[0]?.code,closes[0]?.signal])&&spawns[0]?.seq<exits[0]?.seq&&exits[0]?.seq<closes[0]?.seq,'LOCAL_TRANSPORT_CLOSE','unavailable');
  need(new Set(requests.map(r=>r.control_id)).size===requests.length&&requests.length===controls.length,'LOCAL_TRANSPORT_CONTROL');
  for(const r of requests){const matches=controls.filter(c=>c.control_id===r.control_id);need(matches.length===1&&matches[0].seq>r.seq&&r.seq>spawns[0]?.seq&&['SIGTERM','SIGKILL','SIGINT'].includes(r.signal),'LOCAL_TRANSPORT_CONTROL');}
  for(const c of controls)need(c.result==='sent'?c.api_return===true&&c.api_invoked===true:c.result==='not_sent'?c.api_invoked===false?c.api_return===null&&controls.some(prior=>prior.control_id===c.reused_control_id&&prior.result==='sent'&&prior.seq<c.seq):c.api_return===false:c.result==='skipped_already_closed'?c.api_return===null&&c.api_invoked===false&&closes[0]?.seq<c.seq:c.result==='threw'&&c.api_return===null,'LOCAL_TRANSPORT_CONTROL_RESULT');
  for(const c of contexts.filter(c=>c.rows[0]?.pid===pid)){
   need(c.rows[0].main_thread&&c.rows[0].thread_id===0&&c.rows[0].parent_pid===intent.owner_pid&&!c.rows.some(r=>r.event.startsWith('worker_')),'LOCAL_TRANSPORT_CONTEXT');
   if(c.rows.at(-1).event!=='context_exit')need(controls.some(r=>r.result==='sent')&&closes.length===1,'LOCAL_TRANSPORT_MISSING_EXIT','unavailable');
   else need(c.rows.at(-1).worker_export_intact===true,'LOCAL_TRANSPORT_CONTEXT');
  }
  if(closes[0]?.signal===null&&child?.exit_code!==null)need(closes[0]?.code===child?.exit_code,'LOCAL_TRANSPORT_EXIT_CODE');
 }catch(e){errors.push({code:'LOCAL_TRANSPORT_MALFORMED',status:'failed',detail:e.message});}
 return {status:errors.some(e=>e.status==='failed')?'failed':errors.length?'unavailable':'passed',eligible_pid:errors.length?null:pid,errors,actual_model_calls:0,functional_status:'native_assertions_reported_separately'};
}
export function inspectLocalTransport(directory,{input,job,contexts}){
 const raw=[],errors=[],assessments=[],eligible=[];const read=(base,name,json=true)=>{const b=fs.readFileSync(safePath(base,name));if(base===directory)raw.push({path:name,sha256:hash(b),bytes:b.length});return {b,value:json?JSON.parse(b):b.toString('utf8')};};
 for(const name of fs.readdirSync(directory).filter(n=>n.startsWith('local-transport-'))){
  try{
   if(!/^local-transport-[a-f0-9-]{36}$/.test(name))throw new Error('Invalid invocation directory');
   const i=read(directory,name+'/intent.json'),e=read(directory,name+'/events.jsonl',false),c=read(directory,name+'/journal-complete.json');
   if(!e.value.endsWith('\n'))throw new Error('Partial journal');
   let valid=true;for(const pin of [i.value.owner_source,i.value.fixture])valid&&=hash(read(input.root,pin.path,false).b)===pin.sha256;
   valid&&=hash(fs.readFileSync(i.value.executable.path))===i.value.executable.sha256;
   const r=assessLocalTransport({input,input_sha256:hash(fs.readFileSync(join(directory,'input.json'))),job,contexts,intent:i.value,complete:c.value,rows:e.value.trimEnd().split('\n').filter(Boolean).map(JSON.parse),hashes:{intent:hash(i.b),events:hash(e.b),events_bytes:e.b.length},resources_valid:valid});
   assessments.push({id:name,...r});errors.push(...r.errors);if(r.eligible_pid!==null){if(eligible.includes(r.eligible_pid))errors.push({code:'LOCAL_TRANSPORT_DUPLICATE_PID',status:'failed'});eligible.push(r.eligible_pid);}
  }catch(e){errors.push({code:'LOCAL_TRANSPORT_RECORD_UNAVAILABLE',status:'unavailable',detail:e.message});}
 }
 return {errors,raw,assessments,eligible_pids:errors.length?[]:eligible};
}
