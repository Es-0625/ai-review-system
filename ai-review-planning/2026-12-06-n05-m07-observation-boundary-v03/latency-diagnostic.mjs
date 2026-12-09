// Isolated local diagnosis only. Never imports/invokes a model transport or runtime.
// The existing failed-run configuration is read as historical bound evidence,
// not as authority to run a new evaluation. No writes occur in that run.
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {syncBuiltinESMExports} from 'node:module';
import {createHook} from 'node:async_hooks';
import {performance} from 'node:perf_hooks';
const HERE=import.meta.dirname,ROOT=path.resolve(HERE,'../../ai-review-implementations/2026-12-06-n05-m07-live-connection-v01'),RUN=path.join(ROOT,'records/live-connection-v01/run-20261206-01');
const mod=relative=>import(pathToFileURL(path.join(ROOT,relative)).href);
const {loadLive18Plan,inspectPlanBytes}=await mod('candidate/controller-v06/plan.mjs');
const {candidateSnapshot}=await mod('candidate/evaluation/preflight.mjs');
const {inspectControl,inspectPermission,inspectLive18LocalProof,checkCurrent,currentBindings}=await mod('candidate/controller-v06/conditions.mjs');
const {inspectLive18Environment}=await mod('candidate/controller-v06/environment-proof.mjs');
const {monitorFor}=await mod('candidate/controller-v06/monitor.mjs');
const {createControlMonitor}=await mod('candidate/evaluation/control-monitor.mjs');
const save=(n,v)=>fs.writeFileSync(path.join(HERE,n),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const options={...JSON.parse(fs.readFileSync(path.join(RUN,'EP01-run-config.json'),'utf8')),executionMode:'live'};
const plan=loadLive18Plan(),codeHash=candidateSnapshot().sha256,binding=currentBindings(options,plan,codeHash);
const hypothesis={scope:'Local read-only subpath reproduction; no production fix, no runtime launch, no authentication read, no inference',hypothesis:'Repeated synchronous complete evidence checks on the 25 ms shared monitor block progress of asynchronous filesystem preparation.',arms:['no_monitor','current_monitor','control_only_contrast'],order:['no_monitor','current_monitor','control_only_contrast','control_only_contrast','current_monitor','no_monitor'],fixture_bytes:4*1024*1024,prime_delay_ms:40,diagnostic_guard_ms:45000,guard_scope:'Cancels this synthetic diagnostic read only; not an evaluation deadline',model_calls:0,runtime_spawns:0};
save('latency-experiment-plan.json',hypothesis);
const fixture=path.join(HERE,'synthetic-read-fixture.bin'),fixtureBytes=Buffer.alloc(hypothesis.fixture_bytes,0x5a);
fs.writeFileSync(fixture,fixtureBytes,{flag:'wx'});
const fixtureHash=crypto.createHash('sha256').update(fixtureBytes).digest('hex');
let capture=null;
const nativeRead=fs.readFileSync;
fs.readFileSync=function(...args){const begin=performance.now(),value=nativeRead.apply(this,args);if(capture){const key=String(args[0]);const entry=capture.reads.get(key)??{calls:0,bytes:0,ms:0};entry.calls++;entry.bytes+=Buffer.isBuffer(value)?value.length:Buffer.byteLength(value);entry.ms+=performance.now()-begin;capture.reads.set(key,entry);}return value;};
syncBuiltinESMExports();
const all=[];const hooks=new Map();
const hook=createHook({init(id,type){if(capture&&type==='FSREQPROMISE'){capture.async_fs_requests++;hooks.set(id,capture);}},before(id){const c=hooks.get(id);if(c){const now=performance.now();if(c.last_callback!==null)c.max_fs_callback_gap_ms=Math.max(c.max_fs_callback_gap_ms,now-c.last_callback);c.last_callback=now;}},destroy(id){hooks.delete(id);}});hook.enable();
function start(){capture={reads:new Map(),async_fs_requests:0,last_callback:null,max_fs_callback_gap_ms:0};return {time:performance.now(),cpu:process.cpuUsage(),capture};}
function stop(s){const elapsed=performance.now()-s.time,cpu=process.cpuUsage(s.cpu);capture=null;return {elapsed_ms:elapsed,cpu_ms:(cpu.user+cpu.system)/1000,sync_read_calls:[...s.capture.reads.values()].reduce((n,x)=>n+x.calls,0),sync_bytes:[...s.capture.reads.values()].reduce((n,x)=>n+x.bytes,0),sync_read_ms:[...s.capture.reads.values()].reduce((n,x)=>n+x.ms,0),async_fs_requests:s.capture.async_fs_requests,max_fs_callback_gap_ms:s.capture.max_fs_callback_gap_ms,top_sync_reads:[...s.capture.reads].map(([file,x])=>({file,...x})).sort((a,b)=>b.bytes-a.bytes).slice(0,8)};}
try{
 const components=[];
 const checks=[['candidate_snapshot',()=>candidateSnapshot()],['plan_bytes',()=>inspectPlanBytes(plan)],['local_proof',()=>inspectLive18LocalProof(options.localCheckRef,codeHash)],['permission',()=>inspectPermission({...options,plan,codeHash})],['environment_full_false',()=>inspectLive18Environment(options.environmentEvidenceRef,{...options,plan,codeHash,full:false})],['current_control',()=>inspectControl({...options,plan,codeHash})],['whole_current_full_false',()=>checkCurrent(options,plan,codeHash,{full:false})]];
 for(const [name,fn] of checks){const s=start();fn();components.push({component:name,...stop(s)});}
 save('latency-components.json',{model_calls:0,overlap:'Components overlap; do not sum them to represent checkCurrent',components});
 for(let index=0;index<hypothesis.order.length;index++){
  const arm=hypothesis.order[index],ac=new AbortController();let monitor=null,readStarted=null,readElapsed=null,timeoutFired=false;
  if(arm==='current_monitor')monitor=monitorFor({options:{...options,signal:ac.signal},plan,binding,store:{append(){throw Error('Diagnostic must not publish production checks');}}});
  if(arm==='control_only_contrast'){
   const read=()=>inspectControl({...options,plan,codeHash,signal:ac.signal}).control;
   monitor=createControlMonitor({enabled:true,signal:ac.signal,readCurrent:read,readPriority:read,updateCurrent:async()=>null,applyUpdate:()=>{},inspect:c=>({row:{status:c.action==='none'&&c.authorized?'passed':'unavailable'},reason_code:'diagnostic_control'})});
  }
  const guard=setTimeout(()=>{timeoutFired=true;ac.abort('synthetic diagnostic read guard');},hypothesis.diagnostic_guard_ms);
  const s=start();let error=null,bytes=null,sha=null;
  const io=async()=>{await new Promise(resolve=>setTimeout(resolve,hypothesis.prime_delay_ms));readStarted=performance.now();const b=await fsp.readFile(fixture,{signal:ac.signal});readElapsed=performance.now()-readStarted;bytes=b.length;sha=crypto.createHash('sha256').update(b).digest('hex');};
  try{if(monitor)await monitor.track(io);else await io();}catch(e){error={name:e.name,message:e.message};}finally{monitor?.dispose();clearTimeout(guard);}
  const row={index:index+1,arm,status:error?'diagnostic_incomplete':'observed',error,timeout_fired:timeoutFired,read_elapsed_ms:readElapsed,fixture_bytes:bytes,fixture_sha256:sha,fixture_matches:bytes===hypothesis.fixture_bytes&&sha===fixtureHash,...stop(s)};
  all.push(row);save('latency-arm-'+(index+1)+'.json',row);console.log(JSON.stringify({arm,index:index+1,status:row.status,elapsed_ms:row.elapsed_ms,read_elapsed_ms:row.read_elapsed_ms,sync_read_calls:row.sync_read_calls,async_fs_requests:row.async_fs_requests}));
 }
 save('latency-results.json',{schema_version:'M07-LOCAL-LATENCY-DIAGNOSTIC-0.1',model_calls:0,runtime_spawns:0,auth_reads:0,production_changes:0,candidate_sha256:codeHash,candidate_unchanged:candidateSnapshot().sha256===codeHash,fixture_sha256:fixtureHash,components,rows:all,limits:['Read-only synthetic 4 MiB subpath, not the complete 377861936-byte runtime preparation','Control-only arm is a contrast that omits integrity checks, not an acceptable replacement implementation','Diagnostic measures local mechanism; historical exact causal seconds remain uninstrumented']});
}catch(error){save('latency-diagnostic-failure-'+Date.now()+'.json',{error:error.stack,model_calls:0,rows:all});process.exitCode=1;}finally{capture=null;hook.disable();fs.readFileSync=nativeRead;syncBuiltinESMExports();}
