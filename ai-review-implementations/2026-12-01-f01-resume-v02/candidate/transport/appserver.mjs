import {spawn} from 'node:child_process';
import {mkdir,writeFile,readdir} from 'node:fs/promises';
import {homedir} from 'node:os';
import path from 'node:path';
import {CODEX,buildArguments,sha256,TransportError} from './codex.mjs';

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

export async function runAppServer({inputBytes,artifactDirectory,workingDirectory,instructions,signal,executable=CODEX,prefixArgs=[],provider={}}){
 if(!Buffer.isBuffer(inputBytes))throw new TypeError('inputBytes must be a Buffer');
 await mkdir(path.dirname(artifactDirectory),{recursive:true});await mkdir(artifactDirectory);
 const settingsArgs=buildArguments({workingDirectory,instructionsFile:path.join(artifactDirectory,'instructions.txt'),outputFile:'unused',provider});
 const overrides=[];
 for(let i=0;i<settingsArgs.length;i++)if(['-c','--disable'].includes(settingsArgs[i]))overrides.push(settingsArgs[i],settingsArgs[++i]);
 // Same installed executable, with no model filesystem environment. Each turn has a fresh ephemeral thread.
 const args=[...prefixArgs,'app-server','--stdio','--strict-config',...overrides];
 await writeFile(path.join(artifactDirectory,'input.raw.json'),inputBytes,{flag:'wx'});
 await writeFile(path.join(artifactDirectory,'instructions.txt'),instructions,{flag:'wx'});
 await writeFile(path.join(artifactDirectory,'invocation.json'),JSON.stringify({executable,args,workingDirectory,input_sha256:sha256(inputBytes),instructions_sha256:sha256(instructions),automatic_retries:0},null,2)+'\n',{flag:'wx'});
 const started=performance.now();
 const record={kind:'codex_app_server_transport',started_at:new Date().toISOString(),ended_at:null,elapsed_ms:null,spawn_count:0,status:'failed',exit_code:null,output_present:false,output_sha256:null,automatic_retries:0,thread_id:null,turn_id:null,usage:null,usage_unavailable_reason:null,warnings:[],tool_events:[],error:null};
 const pending=new Map(), configReadIds=new Set(), configReplies=new Set(), stdout=[],stderr=[],sent=[],rawUsages=new Map();let proc,seq=1,carry='',aborted=!!signal?.aborted,outputBytes=null,finished=false,childClosed=false,hasTotalUsage=false,fatalError=null,hostClosing=false;
 let finishResolve,finishReject;
 const completion=new Promise((resolve,reject)=>{finishResolve=resolve;finishReject=reject;});completion.catch(()=>{});
 const fail=error=>{fatalError??=error;for(const p of pending.values())p.reject(error);pending.clear();if(!finished){finished=true;finishReject(error);}};
 const abort=()=>{aborted=true;fail(new Error('Cancelled by caller'));proc?.kill();};
 const send=obj=>{
   if(fatalError||childClosed||!proc?.stdin?.writable){fail(fatalError??new Error('Cannot send to a closed App Server'));return false;}
   const line=JSON.stringify(obj)+'\n';sent.push(line);proc.stdin.write(line);return true;
 };
 const rpc=(method,params)=>new Promise((resolve,reject)=>{
   if(fatalError||childClosed||!proc?.stdin?.writable){reject(fatalError??new Error('App Server already closed'));return;}
   const id=seq++;if(method==='config/read')configReadIds.add(id);pending.set(id,{resolve,reject,method});send({id,method,params});
 });
 let closed=Promise.resolve();
 try{
  if(aborted)throw new Error('Cancelled before spawn');
  proc=spawn(executable,args,{cwd:workingDirectory,windowsHide:true,shell:false,stdio:['pipe','pipe','pipe']});record.spawn_count=1;
  closed=new Promise(resolve=>proc.once('close',code=>{childClosed=true;record.exit_code=code;if(!hostClosing)fail(new Error('App Server closed before completing protocol'));resolve();}));
  proc.on('error',e=>fail(e));proc.stdin.on('error',e=>{if(!hostClosing)fail(e);});
  proc.stderr.on('data',b=>stderr.push(Buffer.from(b)));
  proc.stdout.setEncoding('utf8');
  proc.stdout.on('data',chunk=>{
   carry+=chunk;
   for(let at;(at=carry.indexOf('\n'))>=0;){
    const line=carry.slice(0,at+1);carry=carry.slice(at+1);if(!line.trim())continue;
    let m;try{m=JSON.parse(line);}catch{stdout.push(line);fail(new Error('Invalid App Server JSONL'));proc.kill();continue;}
    if(!m||typeof m!=='object'||Array.isArray(m)){stdout.push(line);fail(new Error('Invalid App Server JSON-RPC envelope'));proc.kill();continue;}
    const waiting=m.id!==undefined?pending.get(m.id):null;
    // Do not persist full config: it may contain connector URLs or environment credentials.
    stdout.push(configReadIds.has(m.id)?JSON.stringify({id:m.id,config_response_redacted:true})+'\n':line);
    if(configReadIds.has(m.id))configReplies.add(m.id);
    if(m.method!==undefined&&typeof m.method!=='string'){fail(new Error('Invalid App Server method type'));proc.kill();continue;}
    if(waiting){pending.delete(m.id);m.error?waiting.reject(new Error(JSON.stringify(m.error))):waiting.resolve(m.result);continue;}
    const prohibited=prohibitedAppServerEvent(m);
    if(prohibited){
      if(prohibited.kind==='request')send({id:m.id,error:{code:-32601,message:'Tool requests disabled for F01'}});
      record.tool_events.push(prohibited.evidence);fail(new Error(prohibited.message));proc.kill();continue;
    }
    if(m.method==='error'||m.method==='warning')record.warnings.push(m.params);
    if(m.method==='item/completed'){
      const item=m.params?.item;
      if(item?.type==='agentMessage'&&item.phase!=='commentary'){
        if(typeof item.text!=='string'){fail(new Error('Invalid final message text'));proc.kill();continue;}
        if(outputBytes!==null){fail(new Error('Multiple final messages'));proc.kill();continue;}
        outputBytes=Buffer.from(item.text??'','utf8');
      }
    }
    if(m.method==='rawResponse/completed'&&m.params?.responseId&&m.params?.usage)rawUsages.set(m.params.responseId,m.params.usage);
    if(m.method==='thread/tokenUsage/updated'){
      if(m.params?.tokenUsage?.total){record.usage=m.params.tokenUsage.total;hasTotalUsage=true;}
      else if(!hasTotalUsage)record.usage=m.params?.tokenUsage?.last??null;
    }
    if(m.method==='turn/completed'){
      record.turn_id=m.params?.turn?.id??record.turn_id;
      if(m.params?.turn?.status!=='completed')fail(new Error(m.params?.turn?.error?.message??'Turn failed or interrupted'));
      else if(!finished){finished=true;finishResolve();}
    }
   }
  });
  signal?.addEventListener('abort',abort,{once:true});if(signal?.aborted)abort();
  await rpc('initialize',{clientInfo:{name:'n02-f01-local',version:'0.1'},capabilities:{experimentalApi:true}});send({method:'initialized'});
  const observed=await rpc('config/read',{cwd:workingDirectory,includeLayers:false});
  const disabledMcp=Object.keys(observed?.config?.mcp_servers??{});
  const disabledSkills=await localSkillPaths();
  const params=makeThreadParams({instructions,workingDirectory,disabledMcp,disabledSkills,provider});
  await writeFile(path.join(artifactDirectory,'thread-params.json'),JSON.stringify(params,null,2)+'\n',{flag:'wx'});
  const thread=await rpc('thread/start',params);record.thread_id=thread.thread.id;
  record.effective_model=thread.model;record.effective_effort=thread.reasoningEffort;record.effective_service_tier=thread.serviceTier;
  if(thread.model!=='gpt-6.2-astra'||thread.reasoningEffort!=='xhigh'||thread.serviceTier!=='default')throw new Error('Effective model, effort or service tier differs from the fixed candidate');
  const turn=await rpc('turn/start',{threadId:record.thread_id,input:[{type:'text',text:inputBytes.toString('utf8'),text_elements:[]}],effort:'xhigh',model:'gpt-6.2-astra',serviceTier:'default',environments:[],summary:'none'});
  record.turn_id=turn?.turn?.id??null;
  await completion;
  if(fatalError)throw fatalError;
  if(aborted)throw new Error('Cancelled by caller');
  if(!outputBytes)throw new Error('Completed turn without final message');
  if(record.tool_events.length)throw new Error('Unexpected tool events');
  record.status='completed';
 }catch(e){record.error=e.message;record.status=aborted?'cancelled':'failed';}
 finally{
  if(proc&&!childClosed){hostClosing=true;proc.stdin.end();proc.kill();await closed;}
 }
 if(fatalError){record.status=aborted?'cancelled':'failed';record.error=fatalError.message;}
 if(carry){
   // A final unterminated config response is still sensitive, even after failure cleared pending RPCs.
   let tail;try{tail=JSON.parse(carry);}catch{}
   if(configReadIds.has(tail?.id))stdout.push(JSON.stringify({id:tail.id,config_response_redacted:true,unterminated:true})+'\n');
   else if([...configReadIds].some(id=>!configReplies.has(id)))stdout.push(JSON.stringify({unparsed_config_fragment_redacted:true,sha256:sha256(carry),bytes:Buffer.byteLength(carry)})+'\n');
   else stdout.push(carry);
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
 record.usage_source=hasTotalUsage?'thread/tokenUsage.total':rawUsages.size?'rawResponse/completed deduplicated by responseId':record.usage?'thread/tokenUsage.last':'unavailable';
 record.ended_at=new Date().toISOString();record.elapsed_ms=performance.now()-started;
 record.output_present=outputBytes!==null;record.output_sha256=outputBytes===null?null:sha256(outputBytes);
 record.usage_unavailable_reason=record.usage===null?'App Server did not report token usage for this turn':null;
 if(outputBytes!==null)await writeFile(path.join(artifactDirectory,'output.raw.json'),outputBytes,{flag:'wx'});
 await writeFile(path.join(artifactDirectory,'stdout.raw.jsonl'),stdout.join(''),{flag:'wx'});
 await writeFile(path.join(artifactDirectory,'stdin.raw.jsonl'),sent.join(''),{flag:'wx'});
 await writeFile(path.join(artifactDirectory,'stderr.raw.txt'),Buffer.concat(stderr),{flag:'wx'});
 let recordFile=path.join(artifactDirectory,'transport.json');
 if(fatalError||signal?.aborted){record.status=signal?.aborted?'cancelled':'failed';record.error=fatalError?.message??'Cancelled during artifact persistence';}
 await writeFile(recordFile,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
 if(signal?.aborted&&record.status!=='cancelled'){
   record.status='cancelled';record.error='Cancelled after transport record was persisted';record.prior_transport_record_ref=recordFile;
   recordFile=path.join(artifactDirectory,'transport-cancelled-after-write.json');
   await writeFile(recordFile,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
 }
 signal?.removeEventListener('abort',abort);
 if(record.status!=='completed')throw new TransportError(record.error,{...record,record_ref:recordFile});
 const u=record.usage;
 return {outputBytes,transport:{...record,record_ref:recordFile},usage:{input_tokens:u?.inputTokens??null,cached_input_tokens:u?.cachedInputTokens??null,output_tokens:u?.outputTokens??null,reasoning_output_tokens:u?.reasoningOutputTokens??null,total_tokens:u?.totalTokens??null,cost:null,cost_unavailable_reason:'App Server does not report a measured charge',usage_unavailable_reason:record.usage_unavailable_reason,elapsed_ms:record.elapsed_ms,usage_source:recordFile}};
}
