import {spawn} from 'node:child_process';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';

export const CODEX='<USER_HOME>/AppData/Local/Programs/OpenAI/Codex/bin/codex.exe';
const disabled=['apps','plugins','remote_plugin','shell_tool','unified_exec','shell_snapshot','multi_agent','multi_agent_v2','hooks','memories','browser_use','browser_use_external','browser_use_full_cdp_access','computer_use','image_generation','in_app_browser','code_mode','code_mode_host','goals','skill_search','skill_mcp_dependency_install','skill_env_var_dependency_prompt','workspace_dependencies','tool_suggest'];
export const sha256=b=>createHash('sha256').update(b).digest('hex');
/** Diagnostic files redact credentials; exact model output is retained separately. */
export function redactDiagnosticText(value,secrets=[]){
 const known=[...secrets].filter(secret=>typeof secret==='string'&&secret.length);
 const plain=text=>{
  const variants=new Set();
  for(const secret of known){
   // Embedded argument strings can contain another layer of JSON encoding.
   for(let encoded=secret;encoded.length<=text.length;){
    variants.add(encoded);const next=JSON.stringify(encoded).slice(1,-1);
    if(next===encoded)break;encoded=next;
   }
  }
  for(const secret of [...variants].sort((a,b)=>b.length-a.length))text=text.replaceAll(secret,'[REDACTED]');
  return text.replace(/\b(Bearer|Basic)\s+[A-Za-z0-9._~+\/-]+=*/gi,'$1 [REDACTED]');
 };
 const json=(text,depth=0)=>{
  try{JSON.parse(text);}catch{return null;}
  // Replace decoded string tokens only, then serialize each token safely. Raw
  // replacement across JSON syntax can miss escaped secrets or corrupt escapes.
  return text.replace(/"(?:[^"\\]|\\.)*"/g,token=>{
   const decoded=JSON.parse(token);
   const nested=depth<32&&/^\s*[\[{\"]/.test(decoded)?json(decoded,depth+1):null;
   return JSON.stringify(nested??plain(decoded));
  });
 };
 const text=String(value),structured=json(text);
 if(structured!==null)return structured;
 // JSONL keeps its line boundaries. Contiguous unstructured text is handled as
 // one block, so a plain-text credential containing a newline is still removed.
 let output='',unstructured='';
 for(const line of text.match(/[^\n]*\n|[^\n]+$/g)??[]){
  const clean=json(line);
  if(clean===null)unstructured+=line;
  else{output+=plain(unstructured)+clean;unstructured='';}
 }
 return output+plain(unstructured);
}
export function buildArguments({workingDirectory,instructionsFile,outputFile,provider={}}){
  const name=provider.id??'n02_openai';
  const args=['exec','--ignore-user-config','--ignore-rules','--strict-config','--ephemeral','--skip-git-repo-check','--sandbox','read-only','--json','--color','never','--cd',workingDirectory,'--model','gpt-6.2-astra','-o',outputFile];
  const settings={
    model_provider:JSON.stringify(name),
    [`model_providers.${name}.name`]:JSON.stringify(provider.displayName??'OpenAI'),
    [`model_providers.${name}.wire_api`]:'"responses"',
    [`model_providers.${name}.requires_openai_auth`]:provider.auth===false?'false':'true',
    [`model_providers.${name}.request_max_retries`]:'0',
    [`model_providers.${name}.stream_max_retries`]:'0',
    [`model_providers.${name}.supports_websockets`]:'false',
    model_reasoning_effort:'"xhigh"',service_tier:'"default"',
    model_instructions_file:JSON.stringify(instructionsFile.replaceAll('\\','/')),
    project_doc_max_bytes:'0','skills.include_instructions':'false',
    web_search:'"disabled"','history.persistence':'"none"',
    approval_policy:'"never"',mcp_servers:'{}',developer_instructions:'""',
  };
  if(provider.baseUrl)settings[`model_providers.${name}.base_url`]=JSON.stringify(provider.baseUrl);
  if(provider.syntheticBearer)settings[`model_providers.${name}.experimental_bearer_token`]=JSON.stringify(provider.syntheticBearer);
  for(const [k,v] of Object.entries(settings))args.push('-c',`${k}=${v}`);
  for(const feature of disabled)args.push('--disable',feature);
  return [...args,'-'];
}

export function parseEvents(bytes){
  const events=[];
  for(const line of bytes.toString('utf8').split(/\r?\n/).filter(l=>l.trim())){
    try{events.push(JSON.parse(line));}catch{throw new Error('Invalid JSONL event stream');}
  }
  const completed=events.filter(e=>e.type==='turn.completed');
  // A tool call is an isolation failure, even if the tool would have failed later.
  const harmless=new Set(['agent_message','reasoning','todo_list','error']);
  const toolEvents=events.filter(e=>e.item?.type&&!harmless.has(e.item.type));
  const failures=events.filter(e=>e.type==='turn.failed'||e.type==='error');
  const usage=completed.length===1&&completed[0].usage?completed[0].usage:null;
  return {events,usage,toolEvents,failures,completedTurns:completed.length};
}

export class TransportError extends Error{
  constructor(message,record,response){
   super(message);this.name='TransportError';this.record=record;
   if(response){this.response=response;this.outputBytes=response.outputBytes;this.transport=response.transport;this.usage=response.usage;}
  }
}

export async function runCodex({inputBytes,artifactDirectory,workingDirectory,instructionsFile,signal,executable=CODEX,prefixArgs=[],provider={}}){
  if(!Buffer.isBuffer(inputBytes))throw new TypeError('inputBytes must preserve supplied bytes in a Buffer');
  await mkdir(path.dirname(artifactDirectory),{recursive:true});
  await mkdir(artifactDirectory); // Existing run directories must never be reused.
  const outputFile=path.resolve(artifactDirectory,'output.raw.json');
  const args=[...prefixArgs,...buildArguments({workingDirectory,instructionsFile,outputFile,provider})];
  const started=new Date(), t0=performance.now();
  await writeFile(path.join(artifactDirectory,'input.raw.json'),inputBytes,{flag:'wx'});
  await writeFile(path.join(artifactDirectory,'invocation.json'),JSON.stringify({executable,args,workingDirectory,input_sha256:sha256(inputBytes),instructions_sha256:sha256(await readFile(instructionsFile).catch(()=>Buffer.alloc(0))),automatic_retries:0,generated_model_calls_not_started:true},null,2)+'\n',{flag:'wx'});
  const record={kind:'codex_cli_transport',started_at:started.toISOString(),ended_at:null,elapsed_ms:null,status:'failed',spawn_count:0,exit_code:null,signal:null,output_present:false,output_sha256:null,automatic_retries:0,tool_events:[],usage:null,usage_unavailable_reason:null,error:null};
  const out=[],err=[];let proc,aborted=!!signal?.aborted,spawnError=null;
  const abort=()=>{aborted=true;proc?.kill();};
  if(!aborted){
    await new Promise(resolve=>{
      try{
        proc=spawn(executable,args,{cwd:workingDirectory,windowsHide:true,shell:false,stdio:['pipe','pipe','pipe']});record.spawn_count=1;
        proc.stdout.on('data',b=>out.push(Buffer.from(b)));proc.stderr.on('data',b=>err.push(Buffer.from(b)));
        proc.on('error',e=>{spawnError=e.message;});
        proc.on('close',(code,sig)=>{record.exit_code=code;record.signal=sig;resolve();});
        proc.stdin.on('error',e=>{spawnError??=e.message;});
        signal?.addEventListener('abort',abort,{once:true});
        if(signal?.aborted)abort();else proc.stdin.end(inputBytes);
      }catch(e){spawnError=e.message;resolve();}
    });
  }
  signal?.removeEventListener('abort',abort);
  const stdout=Buffer.concat(out),stderr=Buffer.concat(err);
  await writeFile(path.join(artifactDirectory,'stdout.raw.jsonl'),stdout,{flag:'wx'});
  await writeFile(path.join(artifactDirectory,'stderr.raw.txt'),stderr,{flag:'wx'});
  let outputBytes=null;try{outputBytes=await readFile(outputFile);}catch(e){if(e.code!=='ENOENT')spawnError??=e.message;}
  record.output_present=outputBytes!==null;record.output_sha256=outputBytes===null?null:sha256(outputBytes);
  let parsed=null;try{parsed=parseEvents(stdout);}catch(e){spawnError??=e.message;}
  record.tool_events=parsed?.toolEvents??[];
  record.usage=parsed?.usage??null;
  record.usage_unavailable_reason=record.usage===null?'CLI did not report one completed turn with usage':null;
  record.ended_at=new Date().toISOString();record.elapsed_ms=performance.now()-t0;
  record.status=aborted?'cancelled':spawnError||record.exit_code!==0||!outputBytes||parsed?.failures.length||parsed?.toolEvents.length||parsed?.completedTurns!==1?'failed':'completed';
  record.error=aborted?'Cancelled by caller':spawnError??(record.exit_code!==0?'CLI process failed':parsed?.toolEvents.length?'Unexpected tool use in F01 transport':parsed?.failures.length?'CLI reported a turn failure':!outputBytes?'CLI did not produce an output file':parsed?.completedTurns!==1?'Expected exactly one completed model turn':null);
  const recordFile=path.join(artifactDirectory,'transport.json');
  await writeFile(recordFile,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
  if(record.status!=='completed')throw new TransportError(record.error, {...record,record_ref:recordFile});
  return {outputBytes,transport:{...record,record_ref:recordFile},usage:{...record.usage,cost:null,cost_unavailable_reason:'CLI does not expose a measured monetary charge',elapsed_ms:record.elapsed_ms,usage_source:recordFile}};
}
