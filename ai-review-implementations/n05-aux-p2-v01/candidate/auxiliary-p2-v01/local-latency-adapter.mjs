// Derived test-owned adapter. Operational latency scope.mjs remains unchanged.
import {bindAuxiliary} from '../auxiliary-v01/journal.mjs';
import {createTiming} from '../latency-v01/timing.mjs';
import {requireLocalFixtureScope} from './runtime-scope.mjs';
import {spawn} from 'node:child_process';
import {mkdir,writeFile,readdir} from 'node:fs/promises';
import {homedir} from 'node:os';
import path from 'node:path';
import {CODEX,buildArguments,sha256,TransportError,redactDiagnosticText} from '../transport/codex.mjs';
const metadataWarningPattern=/failed to load models cache|unknown model|fallback model metadata/i;

/** Shared interpretation of the transport's existing forbidden tool/approval events. */
export function prohibitedAppServerEvent(message){
 if(message.id!==undefined&&message.method)return {kind:'request',evidence:{method:message.method},message:'Unexpected tool or approval request'};
 if(message.method?.startsWith('codex/event/')||message.method==='rawResponseItem/completed'){
  const raw=message.params?.msg?.item??message.params?.item;
  if(raw&&['function_call','custom_tool_call','local_shell_call','web_search_call'].includes(raw.type))return {kind:'raw',evidence:raw,message:'Unexpected raw tool call'};
 }
 const item=message.params?.item;
 if(message.method==='item/completed'&&item&&!['reasoning','agentMessage','userMessage'].includes(item.type))return {kind:'item',evidence:item,message:'Unexpected tool event'};
 return null;
}

export function makeThreadParams({instructions,workingDirectory,disabledMcp=[],disabledSkills=[],provider={}}){
 const config={
  'project_doc_max_bytes':0,'skills.include_instructions':false,
  'include_environment_context':false,'include_permissions_instructions':false,
  'include_collaboration_mode_instructions':false,'include_apps_instructions':false,
  'tools.update_plan.enabled':false,'tools.experimental_request_user_input.enabled':false,
  'skills.bundled.enabled':false,'skills.config':disabledSkills.map(p=>({path:p,enabled:false})),
  'orchestrator.skills.enabled':false,'orchestrator.mcp.enabled':false,
  'web_search':'disabled','model_reasoning_effort':'xhigh','developer_instructions':'',
 };
 for(const id of disabledMcp)config[`mcp_servers.${id}.enabled`]=false;
 return {model:'gpt-6.2-astra',allowProviderModelFallback:false,modelProvider:provider.id??'n02_openai',serviceTier:'default',cwd:workingDirectory,approvalPolicy:'never',sandbox:'read-only',ephemeral:true,experimentalRawEvents:true,baseInstructions:instructions,developerInstructions:'',environments:[],dynamicTools:[],selectedCapabilityRoots:[],config};
}

async function localSkillPaths(){
 const paths=[];
 async function visit(dir){
  let entries;try{entries=await readdir(dir,{withFileTypes:true});}catch(e){if(e.code==='ENOENT')return;throw e;}
  for(const e of entries){const p=path.join(dir,e.name);if(e.isDirectory())await visit(p);else if(e.isFile()&&e.name==='SKILL.md')paths.push(p.replaceAll('\\','/'));}
 }
 await visit(path.join(homedir(),'.codex','skills'));await visit(path.join(homedir(),'.agents','skills'));return paths.sort();
}

async function runAppServerCore({inputBytes,artifactDirectory,workingDirectory,instructions,signal,onEvent,beforeDispatch,finalCheck,timing,executable=CODEX,prefixArgs=[],provider={},environment=process.env,verifyEnvironment=false,probeOnly=false,secrets:runtimeSecrets=[],auxiliaryObservation=null}){
 if(!Buffer.isBuffer(inputBytes))throw new TypeError('inputBytes must be a Buffer');
 let args,secrets,redact;
 const dataStage=timing.start('appserver_data_prepare');
 try{
 await mkdir(path.dirname(artifactDirectory),{recursive:true});await mkdir(artifactDirectory);
 const settingsArgs=buildArguments({workingDirectory,instructionsFile:path.join(artifactDirectory,'instructions.txt'),outputFile:'unused',provider});
 const overrides=[];
 for(let i=0;i<settingsArgs.length;i++)if(['-c','--disable'].includes(settingsArgs[i]))overrides.push(settingsArgs[i],settingsArgs[++i]);
 if(verifyEnvironment)overrides.push('-c','cli_auth_credentials_store="file"');
 // Same installed executable, with no model filesystem environment. Each turn has a fresh ephemeral thread.
 args=[...prefixArgs,'app-server','--stdio','--strict-config',...overrides];
 await writeFile(path.join(artifactDirectory,'input.raw.json'),inputBytes,{flag:'wx'});
 await writeFile(path.join(artifactDirectory,'instructions.txt'),instructions,{flag:'wx'});
 secrets=new Set([provider.syntheticBearer,...runtimeSecrets].filter(Boolean));
 redact=text=>redactDiagnosticText(text,secrets);
 await writeFile(path.join(artifactDirectory,'invocation.json'),redact(JSON.stringify({executable,args,workingDirectory,input_sha256:sha256(inputBytes),instructions_sha256:sha256(instructions),automatic_retries:0},null,2)+'\n'),{flag:'wx'});
 dataStage.end();
 }catch(error){dataStage.end('failed');throw error;}
 const auxiliary=auxiliaryObservation===null?null:bindAuxiliary(auxiliaryObservation,{executable,args,environment,workingDirectory,artifactDirectory});
 const started=performance.now();
 const record={kind:'codex_app_server_transport',started_at:new Date().toISOString(),ended_at:null,elapsed_ms:null,spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,turn_start_response_count:0,turn_start_dispatched_at:null,turn_start_acknowledged_at:null,start_uncertain:false,model_call_count_source:'turn/start stdin dispatch, distinct from process spawn',terminal_event_observed:false,status:'failed',exit_code:null,output_present:false,output_sha256:null,automatic_retries:0,thread_id:null,turn_id:null,usage:null,usage_unavailable_reason:null,warnings:[],tool_events:[],error:null};
 const pending=new Map(), configReadIds=new Set(), configReplies=new Set(),turnStartIds=new Set(),turnStartReplies=new Set(), stdout=[],stderr=[],sent=[],rawUsages=new Map();let proc,seq=1,carry='',aborted=!!signal?.aborted,outputBytes=null,finished=false,childClosed=false,hasTotalUsage=false,fatalError=null,hostClosing=false;
 const accountReadIds=new Set(),accountReplies=new Set();record.probe_only=probeOnly;
 let metadataWarningObserved=false;
 const captureStdout=(raw,message,{unterminated=false}={})=>{
  // Classify sensitivity before envelope validation or any raw diagnostic logging.
  // These ID sets survive fail() clearing pending promises, so failure fragments stay protected.
  if(accountReadIds.has(message?.id)||[...accountReadIds].some(id=>!accountReplies.has(id))){
   const evidence={...(accountReadIds.has(message?.id)?{id:message.id,account_response_redacted:true}:{unparsed_account_fragment_redacted:true}),sha256:sha256(raw),bytes:Buffer.byteLength(raw)};stdout.push(JSON.stringify(evidence)+'\n');return evidence;
  }
  const isConfigReply=configReadIds.has(message?.id);
  if(isConfigReply||[...configReadIds].some(id=>!configReplies.has(id))){
   const evidence={...(isConfigReply?{id:message.id,config_response_redacted:true}:{unparsed_config_fragment_redacted:true}),sha256:sha256(raw),bytes:Buffer.byteLength(raw),...(unterminated?{unterminated:true}:{newline_terminated:true})};
   stdout.push(JSON.stringify(evidence)+'\n');return evidence;
  }
  stdout.push(raw);return null;
 };
 let finishResolve,finishReject;
 const completion=new Promise((resolve,reject)=>{finishResolve=resolve;finishReject=reject;});completion.catch(()=>{});
 let failureReject;const failureSignal=new Promise((resolve,reject)=>{failureReject=reject;});failureSignal.catch(()=>{});
 const fail=error=>{fatalError??=error;failureReject(error);for(const p of pending.values())p.reject(error);pending.clear();if(!finished){finished=true;finishReject(error);}};
 const stopChild=reason=>{if(!proc)return;if(auxiliary)return auxiliary.stop(proc,reason);return proc.kill();};
 const abort=()=>{aborted=true;fail(new Error('Cancelled by caller'));stopChild('caller_cancel');};
 const send=obj=>{
   if(fatalError||childClosed||!proc?.stdin?.writable){fail(fatalError??new Error('Cannot send to a closed App Server'));return false;}
   if(obj.method==='turn/start'){try{if(signal?.aborted)throw Object.assign(new Error('Cancelled before exact turn/start write'),{code:'CANCELLED'});if(typeof finalCheck!=='function'||finalCheck()!==true)throw new Error('Final current check missing or blocked');}catch(error){fail(error);return false;}}
   const line=JSON.stringify(obj)+'\n';
   try{
    if(obj.method==='turn/start')timing.measureSync('actual_dispatch',()=>proc.stdin.write(line));else proc.stdin.write(line);sent.push(line);
    if(obj.method==='turn/start'){turnStartIds.add(obj.id);record.turn_start_dispatch_count++;record.turn_start_dispatched_at=new Date().toISOString();}
    return true;
   }catch(error){fail(error);return false;}
 };
 const rpc=(method,params)=>new Promise((resolve,reject)=>{
   if(fatalError||childClosed||!proc?.stdin?.writable){reject(fatalError??new Error('App Server already closed'));return;}
   if(probeOnly&&method==='turn/start'){reject(new Error('Probe cannot dispatch model turns'));return;}
   const id=seq++;if(method==='config/read')configReadIds.add(id);if(method==='account/read')accountReadIds.add(id);pending.set(id,{resolve,reject,method});send({id,method,params});
 });
 let closed=Promise.resolve();
 try{
  if(aborted)throw new Error('Cancelled before spawn');
  auxiliary?.attempt();
  try{proc=spawn(executable,args,{cwd:workingDirectory,env:environment,windowsHide:true,shell:false,stdio:['pipe','pipe','pipe']});}catch(error){auxiliary?.spawnThrow(error);throw error;}
  auxiliary?.attach(proc);record.spawn_count=1;
  closed=new Promise(resolve=>proc.once('close',(code,exitSignal)=>{childClosed=true;record.exit_code=code;if(auxiliary)record.exit_signal=exitSignal;if(!hostClosing)fail(new Error('App Server closed before completing protocol'));resolve();}));
  proc.on('error',e=>fail(e));proc.stdin.on('error',e=>{if(!hostClosing)fail(e);});
  proc.stderr.on('data',b=>stderr.push(Buffer.from(b)));
  proc.stdout.setEncoding('utf8');
  proc.stdout.on('data',chunk=>{
   carry+=chunk;
   for(let at;(at=carry.indexOf('\n'))>=0;){
    const line=carry.slice(0,at+1);carry=carry.slice(at+1);if(!line.trim())continue;
    let m;try{m=JSON.parse(line);}catch{
     captureStdout(line);
     fail(new Error('Invalid App Server JSONL'));stopChild('protocol_rejection');continue;
    }
    const configEvidence=captureStdout(line,m);
    if(!m||typeof m!=='object'||Array.isArray(m)){fail(new Error('Invalid App Server JSON-RPC envelope'));stopChild('protocol_rejection');continue;}
    const waiting=m.id!==undefined?pending.get(m.id):null;
    if(accountReadIds.has(m.id)&&m.method===undefined&&!m.error&&m.result&&typeof m.result==='object')accountReplies.add(m.id);
    if(configReadIds.has(m.id)){
     // An invalid envelope or error is not a successfully consumed config response.
     if(m.method===undefined&&!m.error&&m.result?.config&&typeof m.result.config==='object'&&!Array.isArray(m.result.config))configReplies.add(m.id);
     const collect=(value,sensitive=false)=>{
      if(sensitive&&typeof value==='string'&&value.length){secrets.add(value);return;}
      if(value&&typeof value==='object')for(const [key,entry] of Object.entries(value))collect(entry,sensitive||/token|password|secret|api.?key|authorization|^env$/i.test(key));
     };
     collect(m.result?.config);
    }
    if(m.method!==undefined&&typeof m.method!=='string'){fail(new Error('Invalid App Server method type'));stopChild('protocol_rejection');continue;}
    // Classify in memory before protected diagnostics discard their text. Retain
    // only a latched boolean; no credential-bearing warning text is copied.
    if(m.method==='warning'||m.method==='error')metadataWarningObserved ||= metadataWarningPattern.test(JSON.stringify(m.params));
    // A failure clears pending promises, but cannot erase a later received RPC reply.
    if(turnStartIds.has(m.id)&&!turnStartReplies.has(m.id)&&m.method===undefined){
     turnStartReplies.add(m.id);record.turn_start_response_count++;
     if(!m.error){record.turn_start_acknowledged_count++;record.turn_start_acknowledged_at=new Date().toISOString();record.turn_id=m.result?.turn?.id??record.turn_id;}
    }
    if(waiting){
     pending.delete(m.id);
     m.error?waiting.reject(new Error(configEvidence?'App Server configuration response reported an error (details redacted)':JSON.stringify(m.error))):waiting.resolve(m.result);continue;
    }
    const prohibited=prohibitedAppServerEvent(m);
    if(prohibited){
      if(prohibited.kind==='request')send({id:m.id,error:{code:-32601,message:'Tool requests disabled for F01'}});
      record.tool_events.push(configEvidence??prohibited.evidence);fail(new Error(prohibited.message));stopChild('protocol_rejection');continue;
    }
    if(configEvidence){
     if(m.method==='error'||m.method==='warning')record.warnings.push(configEvidence);
     // Config-stage notifications cannot describe a dispatched model turn. Keep
     // their hashed observations instead of copying config data into output/usage.
     continue;
    }
    if(m.method==='error'||m.method==='warning')record.warnings.push(m.params);
    if(m.method==='item/completed'){
      const item=m.params?.item;
      if(item?.type==='agentMessage'&&item.phase!=='commentary'){
        if(typeof item.text!=='string'){fail(new Error('Invalid final message text'));stopChild('protocol_rejection');continue;}
        if(outputBytes!==null){fail(new Error('Multiple final messages'));stopChild('protocol_rejection');continue;}
        outputBytes=Buffer.from(item.text??'','utf8');
      }
    }
    if(m.method==='rawResponse/completed'&&m.params?.responseId&&m.params?.usage)rawUsages.set(m.params.responseId,m.params.usage);
    if(m.method==='thread/tokenUsage/updated'){
      if(m.params?.tokenUsage?.total){record.usage=m.params.tokenUsage.total;hasTotalUsage=true;}
      else if(!hasTotalUsage)record.usage=m.params?.tokenUsage?.last??null;
    }
    if(m.method==='turn/completed'){
      record.terminal_event_observed=true;
      record.turn_id=m.params?.turn?.id??record.turn_id;
      if(m.params?.turn?.status!=='completed')fail(new Error(m.params?.turn?.error?.message??'Turn failed or interrupted'));
      else if(!finished){finished=true;finishResolve();}
    }
   }
  });
  signal?.addEventListener('abort',abort,{once:true});if(signal?.aborted)abort();
  let params;
  const initialization=timing.start('initialization');
  try{
  await rpc('initialize',{clientInfo:{name:'n02-f01-local',version:'0.1'},capabilities:{experimentalApi:true}});send({method:'initialized'});
  const observed=await rpc('config/read',{cwd:workingDirectory,includeLayers:false});
  const disabledMcp=Object.keys(observed?.config?.mcp_servers??{});
  const disabledSkills=[]; // Authored local fixture: no host skill inventory
  params=makeThreadParams({instructions,workingDirectory,disabledMcp,disabledSkills,provider});
  await writeFile(path.join(artifactDirectory,'thread-params.json'),JSON.stringify(params,null,2)+'\n',{flag:'wx'});
  if(verifyEnvironment){
   const account=await rpc('account/read',{refreshToken:false});
   const models=[];let cursor;const seen=new Set();
   do{const page=await rpc('model/list',{includeHidden:true,limit:100,...(cursor?{cursor}:{})});models.push(...(page.data??[]));cursor=page.nextCursor;if(cursor&&seen.has(cursor))throw new Error('Repeated model catalog cursor');seen.add(cursor);}while(cursor);
   const matching=models.filter(m=>m.model==='gpt-6.2-astra'||m.id==='gpt-6.2-astra');
   record.environment={authentication:{account_present:!!account.account,account_type:account.account?.type??null,refresh_requested:false},catalog:{count:models.length,matching:matching.map(m=>({id:m.id,model:m.model,supported_reasoning_efforts:m.supportedReasoningEfforts}))},requested:{model:params.model,effort:'xhigh',service_tier:params.serviceTier,environments:params.environments,dynamic_tools:params.dynamicTools,capability_roots:params.selectedCapabilityRoots,instructions_sha256:sha256(instructions)}};
   if(!account.account)throw new Error('Current authentication unavailable');
   if(!matching.some(m=>m.supportedReasoningEfforts?.some(e=>e.reasoningEffort==='xhigh')))throw new Error('Target model or effort unavailable in model catalog');
  }
  initialization.end();
  }catch(error){initialization.end('failed');throw error;}
  const thread=await timing.measure('thread_prepare',()=>rpc('thread/start',params));record.thread_id=thread.thread.id;
  record.effective_model=thread.model;record.effective_effort=thread.reasoningEffort;record.effective_service_tier=thread.serviceTier;
  if(thread.model!=='gpt-6.2-astra'||thread.reasoningEffort!=='xhigh'||thread.serviceTier!=='default')throw new Error('Effective model, effort or service tier differs from the fixed candidate');
  if(verifyEnvironment){
   Object.assign(record.environment,{effective:{model:thread.model,effort:thread.reasoningEffort,service_tier:thread.serviceTier,provider:thread.modelProvider},instruction_sources:thread.instructionSources??null});
   if(!Array.isArray(thread.instructionSources)||thread.instructionSources.length)throw new Error('Additional instruction sources are loaded or unverified');
   const inventory=await rpc('mcpServerStatus/list',{threadId:record.thread_id,detail:'full',limit:100});
   const servers=(inventory.data??[]).map(s=>({name:s.name,explicitly_disabled:params.config['mcp_servers.'+s.name+'.enabled']===false,tool_count:Object.keys(s.tools??{}).length,resource_count:s.resources?.length??null,resource_template_count:s.resourceTemplates?.length??null}));
   record.environment.mcp_inventory={servers,next_cursor:inventory.nextCursor??null};
   if(!Array.isArray(inventory.data)||inventory.nextCursor||servers.some(s=>!s.explicitly_disabled||s.tool_count!==0||s.resource_count!==0||s.resource_template_count!==0))throw new Error('Advertised MCP tools/resources are not isolated');
   const diagnostic=Buffer.concat(stderr).toString('utf8')+JSON.stringify(record.warnings);
   record.environment.metadata_warning=metadataWarningObserved||metadataWarningPattern.test(diagnostic);
   if(record.environment.metadata_warning)throw new Error('Model metadata compatibility warning');
  }
  if(probeOnly){
   record.ephemeral_release=await rpc('thread/unsubscribe',{threadId:record.thread_id});
   record.status='completed';
  }else{
  if(typeof beforeDispatch!=='function')throw new Error('Fresh async beforeDispatch gate required');
  const dispatchAllowed=await Promise.race([Promise.resolve().then(()=>beforeDispatch()),failureSignal]);
  if(dispatchAllowed!==true)throw new Error('Fresh async beforeDispatch gate did not pass');
  if(signal?.aborted)throw Object.assign(new Error('Cancelled after dispatch preparation gate'),{code:'CANCELLED'});
  const turnPromise=rpc('turn/start',{threadId:record.thread_id,input:[{type:'text',text:inputBytes.toString('utf8'),text_elements:[]}],effort:'xhigh',model:'gpt-6.2-astra',serviceTier:'default',environments:[],summary:'none'});
  turnPromise.catch(()=>{});
  // This runs in protocol control flow immediately after stdin.write, never in a raw event listener.
  // Awaiting the hook is a barrier while the listener continues collecting all received bytes.
  if(record.turn_start_dispatch_count&&!finished&&!record.terminal_event_observed&&typeof onEvent==='function'){
   await Promise.race([Promise.resolve(onEvent({type:'turn_started',method:'turn/start',dispatch_count:record.turn_start_dispatch_count,acknowledged:false,dispatched_at:record.turn_start_dispatched_at,thread_id:record.thread_id})),failureSignal]);
  }
  const turn=await turnPromise;
  record.turn_id=turn?.turn?.id??null;
  await completion;
  if(fatalError)throw fatalError;
  if(aborted)throw new Error('Cancelled by caller');
  if(!outputBytes)throw new Error('Completed turn without final message');
  if(record.tool_events.length)throw new Error('Unexpected tool events');
  record.status='completed';
  }
 }catch(e){fail(e);record.error=e.message;record.status=aborted?'cancelled':'failed';}
 finally{
  if(proc&&!childClosed){hostClosing=true;proc.stdin.end();stopChild('cleanup');await closed;}
 }
 if(fatalError){record.status=aborted?'cancelled':'failed';record.error=fatalError.message;}
 if(verifyEnvironment&&(metadataWarningObserved||metadataWarningPattern.test(Buffer.concat(stderr).toString('utf8')+JSON.stringify(record.warnings)))){
  if(record.environment)record.environment.metadata_warning=true;
  record.status=aborted?'cancelled':'failed';record.error??='Model metadata compatibility warning';
 }
 if(carry){
   // A final unterminated config response is still sensitive, even after failure cleared pending RPCs.
   let tail;try{tail=JSON.parse(carry);}catch{}
   captureStdout(carry,tail,{unterminated:true});
   fail(new Error('Unterminated App Server JSONL fragment'));
 }
 if(!hasTotalUsage&&rawUsages.size){
   record.usage={};
   for(const key of ['inputTokens','outputTokens','cachedInputTokens','cacheWriteInputTokens','reasoningOutputTokens','totalTokens']){
     const values=[...rawUsages.values()].map(u=>u[key]);
     record.usage[key]=values.every(v=>Number.isFinite(v)&&v>=0)?values.reduce((a,b)=>a+b,0):null;
   }
 }
 record.completed_response_ids=[...rawUsages.keys()];
 record.start_uncertain=record.turn_start_dispatch_count>record.turn_start_acknowledged_count;
 record.usage_source=hasTotalUsage?'thread/tokenUsage.total':rawUsages.size?'rawResponse/completed deduplicated by responseId':record.usage?'thread/tokenUsage.last':'unavailable';
 record.ended_at=new Date().toISOString();record.elapsed_ms=performance.now()-started;
 record.output_present=outputBytes!==null;record.output_sha256=outputBytes===null?null:sha256(outputBytes);
 record.usage_unavailable_reason=record.usage===null?'App Server did not report token usage for this turn':null;
 record.output_persisted=false;record.persistence_errors=[];record.record_persisted=false;
 let recordFile=null,persistenceCause=null;
 const persist=async(name,bytes)=>{
  const file=path.join(artifactDirectory,name);
  try{await writeFile(file,bytes,{flag:'wx'});return file;}
  catch(error){
   persistenceCause??=error;auxiliary?.artifactFailure(error);
   record.persistence_errors.push({artifact:name,code:error.code??null,message:redact(error.message??String(error))});
   record.status=signal?.aborted?'cancelled':'failed';
   record.error??=`Failed to persist transport artifact: ${name}`;
   return null;
  }
 };
 const rawStage=timing.start('raw_persistence');
 try{
  // Persistence errors must not discard the already-received response in memory.
  // Continue independent evidence writes, but never retry a model turn or claim success.
  if(outputBytes!==null)record.output_persisted=(await persist('output.raw.json',outputBytes))!==null;
  await persist('stdout.raw.jsonl',redact(stdout.join('')));
  await persist('stdin.raw.jsonl',redact(sent.join('')));
  await persist('stderr.raw.txt',redact(Buffer.concat(stderr).toString('utf8')));
  if(fatalError||signal?.aborted){record.status=signal?.aborted?'cancelled':'failed';record.error=fatalError?.message??'Cancelled during artifact persistence';}
  Object.assign(record,JSON.parse(redact(JSON.stringify(record))));
  record.record_persisted=true;
  recordFile=await persist('transport.json',JSON.stringify(record,null,2)+'\n');
  record.record_persisted=recordFile!==null;
  if(signal?.aborted&&record.status!=='cancelled'){
   record.status='cancelled';record.error='Cancelled after transport record was persisted';record.prior_transport_record_ref=recordFile;
   record.record_persisted=true;
   recordFile=await persist('transport-cancelled-after-write.json',JSON.stringify(record,null,2)+'\n');
   record.record_persisted=recordFile!==null;
  }
 }finally{rawStage.end(persistenceCause?'failed':signal?.aborted?'cancelled':'passed');signal?.removeEventListener('abort',abort);}
 Object.assign(record,JSON.parse(redact(JSON.stringify(record))));
 if(auxiliary)record.auxiliary_observation=auxiliary.finish({transport_status:record.status});
 const u=record.usage;
 const response={outputBytes,transport:{...record,record_ref:recordFile},usage:{input_tokens:u?.inputTokens??null,cached_input_tokens:u?.cachedInputTokens??null,output_tokens:u?.outputTokens??null,reasoning_output_tokens:u?.reasoningOutputTokens??null,total_tokens:u?.totalTokens??null,cost:null,cost_unavailable_reason:'App Server does not report a measured charge',usage_unavailable_reason:record.usage_unavailable_reason,elapsed_ms:record.elapsed_ms,usage_source:recordFile}};
 if(record.status!=='completed'){
  const error=new TransportError(record.error,response.transport,response);
  error.code=persistenceCause?'ARTIFACT_PERSISTENCE_ERROR':record.status==='cancelled'?'CANCELLED':'TRANSPORT_ERROR';
  error.cause=persistenceCause??fatalError;throw error;
 }
 return response;
}

export async function runAppServer(options){
 requireLocalFixtureScope(options);
 const timing=options.timing??createTiming();
 try{const response=await runAppServerCore({...options,timing});response.timing=timing.snapshot();return response;}catch(error){error.timing=timing.snapshot();if(error.response)error.response.timing=error.timing;throw error;}
}
