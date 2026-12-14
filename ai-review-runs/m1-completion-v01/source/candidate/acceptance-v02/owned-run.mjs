import {localTransportPolicy} from '../auxiliary-v01/local-transport.mjs';
import {inspectEnvironment,HOST_KEYS} from '../auxiliary-p2-v01/environment-contract.mjs';
import {loadPolicy,inspectContext} from '../acceptance-v03/policy.mjs';
import {inspectPlan as inspectAuxiliaryPlan} from '../auxiliary-v01/common.mjs';
import fs from 'node:fs';import {join,resolve,relative,isAbsolute} from 'node:path';import {spawn} from 'node:child_process';import {createHash,randomUUID} from 'node:crypto';import {pathToFileURL} from 'node:url';
export const hash=value=>createHash('sha256').update(value).digest('hex');
export const put=(file,value)=>fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const ROOT=resolve(import.meta.dirname,'../..');
export async function ownedRun({root=ROOT,directory,files,bindings,shardId=randomUUID(),concurrency=1,pattern=null,localContainmentMs=null,cleanupGraceMs=5000,exitGraceMs=10000,t01ContainmentMs=70000,argsOverride=null,controllerPid=process.pid,diagnosticTraceCases=null,executionContext={scope:'local_check',policy_sha256:null,formal_guard:null},auxiliaryPlan=null,p2Case=null,p2EnvironmentContract=null,p2ProcessEvidence=false,pythonExecutable='python',signal}){
 const policy=loadPolicy(root),contextCheck=inspectContext(executionContext,policy);
 if(contextCheck.status!=='passed')throw new Error('Execution context blocks spawn: '+JSON.stringify(contextCheck));
 if(executionContext.scope==='formal_acceptance'&&(argsOverride||diagnosticTraceCases||localContainmentMs!==null||bindings.execution_scope!==executionContext.scope||bindings.execution_policy_sha256!==policy.sha256))throw new Error('Formal execution scope mismatch');
 if(auxiliaryPlan!==null)inspectAuxiliaryPlan(auxiliaryPlan,{root,execution_context:executionContext});
 if((auxiliaryPlan!==null||p2Case!==null)&&(executionContext.scope!=='diagnostic'||argsOverride!==null||typeof pythonExecutable!=='string'||!isAbsolute(pythonExecutable)))throw new Error('Pinned diagnostic auxiliary scope required');
 const dir=resolve(directory),rel=relative(join(root,'records'),dir);if(!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('Owned run folder required');fs.mkdirSync(dir);fs.mkdirSync(join(dir,'stages'));
 if(signal?.aborted){put(join(dir,'not-started.json'),{status:'not_run',reason:'cancel_before_spawn'});return {status:'not_run',tests_started:0};}
 const base=import.meta.dirname,bindingsSha=hash(JSON.stringify(bindings));
 const traceEnv={};
 if(diagnosticTraceCases!==null){
  if(!diagnosticTraceCases||typeof diagnosticTraceCases!=='object'||Array.isArray(diagnosticTraceCases)||!Object.keys(diagnosticTraceCases).length||!Object.entries(diagnosticTraceCases).every(([name,id])=>typeof name==='string'&&name.length>0&&typeof id==='string'&&/^[TU]\d{2}$/.test(id)))throw new Error('Explicit diagnostic trace case map required');
  const traceDirectory=join(dir,'phase');fs.mkdirSync(traceDirectory);Object.assign(traceEnv,{N05_PHASE_ROOT:root,N05_PHASE_TRACE_DIR:traceDirectory,N05_PHASE_CASE_MAP:JSON.stringify(diagnosticTraceCases)});
 }

 if(controllerPid!==process.pid&&(!argsOverride||localContainmentMs===null))throw new Error('Controller substitution is only an authored local boundary fixture');
 let delegation=null;
 if(process.env.N05_COLLECT_DIR){
  const outer=resolve(process.env.N05_COLLECT_DIR),r=relative(join(root,'records'),outer);if(!r||r.startsWith('..')||isAbsolute(r))throw new Error('Invalid enclosing observation scope');
  delegation={outer,id:randomUUID()};put(join(outer,'delegation-'+delegation.id+'-intent.json'),{parent_run_id:process.env.N05_ACCEPTANCE_RUN_ID,parent_shard_id:process.env.N05_COLLECT_SHARD_ID,owner_pid:process.pid,directory:dir,run_id:bindings.run_id,shard_id:shardId,scope_kind:'owned_local_test_control'});
 }
 const args=argsOverride??['--test','--test-concurrency='+concurrency,...(pattern?['--test-name-pattern='+pattern]:[]),'--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter=tap','--test-reporter-destination='+join(dir,'raw.tap'),'--test-reporter='+pathToFileURL(join(base,'reporter.mjs')).href,'--test-reporter-destination='+join(dir,'native-events.jsonl'),...files];
 const cfg={capture_all_identity:true,...(p2Case?{p2_environment_contract:p2EnvironmentContract,p2_environment_plan_sha256:p2Case.plan_sha256,p2_process_evidence:p2ProcessEvidence}:{}),directory:dir,cwd:root,executable:process.execPath,args,run_id:bindings.run_id,shard_id:shardId,controller_pid:controllerPid,local_containment_ms:localContainmentMs,cleanup_grace_ms:cleanupGraceMs,exit_grace_ms:exitGraceMs,t01_containment_ms:t01ContainmentMs,
  env_remove:[...(p2Case?HOST_KEYS:['NODE_TEST_CONTEXT']),...Object.keys(process.env).filter(k=>['N05_PHASE_','N05_DETAIL_','N05_COLLECT_','N05_ACCEPTANCE_'].some(p=>(p2Case?k.toUpperCase():k).startsWith(p)))],
  env_overrides:{...traceEnv,N05_ACCEPTANCE_EXECUTION_CONTEXT:JSON.stringify(executionContext),NODE_OPTIONS:'--import='+pathToFileURL(join(base,'observe.mjs')).href,N05_COLLECT_ROOT:root,N05_COLLECT_DIR:dir,N05_COLLECT_SHARD_ID:shardId,N05_COLLECT_BINDINGS_SHA:bindingsSha,N05_ACCEPTANCE_RUN_ID:bindings.run_id,N05_ACCEPTANCE_BINDINGS:JSON.stringify(bindings),N05_ACCEPTANCE_RECORD_DIR:join(dir,'stages'),N05_COLLECT_T01_NAME:'latency real worker preserves periodic full false and fresh required full true'}};
 let auxiliaryRef=null;if(auxiliaryPlan!==null){put(join(dir,'aux-plan.json'),auxiliaryPlan);auxiliaryRef={path:'aux-plan.json',sha256:hash(fs.readFileSync(join(dir,'aux-plan.json')))};}
 put(join(dir,'job-config.json'),cfg);put(join(dir,'input.json'),{local_transport_policy:localTransportPolicy(root,files),schema_version:'N05-OWNED-SHARD-0.1',root,files,bindings,bindings_sha256:bindingsSha,shard_id:shardId,concurrency,pattern,local_containment_ms:localContainmentMs,args_override:!!argsOverride,diagnostic_trace_cases:diagnosticTraceCases,execution_context:executionContext,...(auxiliaryRef?{aux_plan:auxiliaryRef}:{}),...(p2Case?{p2_case:p2Case}:{}),actual_model_calls:0});
 const env={...process.env};for(const k of Object.keys(env))if((p2Case?['NODE_OPTIONS',...HOST_KEYS]:['NODE_TEST_CONTEXT','NODE_OPTIONS']).includes(p2Case?k.toUpperCase():k))delete env[k];
 if(p2Case){
  const trace=inspectEnvironment('controller',process.env,p2EnvironmentContract,{run_id:bindings.run_id,shard_id:shardId,plan_sha256:p2Case.plan_sha256});
  put(join(dir,'environment-controller.json'),trace);
  if(trace.status!=='passed')throw Object.assign(new Error('P2_ENVIRONMENT_BINDING:controller'),{code:'P2_ENVIRONMENT_BINDING'});
 }
 const child=spawn(pythonExecutable,[join(base,'job-guard.py'),join(dir,'job-config.json')],{cwd:root,env,windowsHide:true,stdio:['ignore','pipe','pipe']});
 let out='',err='',spawnError=null;child.stdout.on('data',b=>out+=b);child.stderr.on('data',b=>err+=b);child.on('error',e=>spawnError=e.message);
 const abort=()=>{try{fs.writeFileSync(join(dir,'cancel.request'),'user cancellation\n',{flag:'wx'});}catch(e){if(e.code!=='EEXIST')throw e;}};signal?.addEventListener('abort',abort,{once:true});if(signal?.aborted)abort();
 const exit=await new Promise(r=>child.once('close',(code,signal)=>r({code,signal})));signal?.removeEventListener('abort',abort);
 fs.writeFileSync(join(dir,'helper.stdout.txt'),out,{flag:'wx'});fs.writeFileSync(join(dir,'helper.stderr.txt'),err,{flag:'wx'});
 put(join(dir,'helper-exit.json'),{pid:child.pid,parent_pid:process.pid,...exit,spawn_error:spawnError});
 let job;try{job=JSON.parse(fs.readFileSync(join(dir,'job-summary.json'),'utf8'));}catch(e){return {status:'unavailable',tests_started:child.pid?1:0,reason:'missing job summary',helper_exit:exit};}
 if(delegation)put(join(delegation.outer,'delegation-'+delegation.id+'-result.json'),{directory:dir,job_summary_sha256:hash(fs.readFileSync(join(dir,'job-summary.json'))),root_pid:job.root_pid,helper_pid:child.pid,helper_exit:exit,quiescent:job.quiescent,scope_kind:'owned_local_test_control'});
 return {status:job.status,tests_started:1,job,directory:dir,helper_exit:exit};
}
