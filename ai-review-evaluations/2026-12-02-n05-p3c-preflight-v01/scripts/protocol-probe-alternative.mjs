// One-off inspection of the installed transport. No turn/start is allowed.
import {spawn} from 'node:child_process';
import {readFileSync,writeFileSync,mkdirSync,readdirSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {homedir} from 'node:os';
import {createHash} from 'node:crypto';
import {buildArguments,redactDiagnosticText} from '../../../ai-review-implementations/2026-12-02-n05-p3b-v01/candidate/transport/codex.mjs';
import {makeThreadParams} from '../../../ai-review-implementations/2026-12-02-n05-p3b-v01/candidate/transport/appserver.mjs';
const root=resolve(import.meta.dirname,'..'),dir=join(root,'records','protocol-'+Date.now());mkdirSync(dir);
const CODEX='C:/Program Files/WindowsApps/OpenAI.Codex_26.1120.6357.0_x64__2p2nqsd0c76g0/app/resources/codex.exe';
const sha=b=>createHash('sha256').update(b).digest('hex'),save=(name,value)=>writeFileSync(join(dir,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const instructions='Environment inspection only. Do not create a model turn or execute any tool.';
writeFileSync(join(dir,'instructions.txt'),instructions,{flag:'wx'});
const built=buildArguments({workingDirectory:root,instructionsFile:join(dir,'instructions.txt'),outputFile:'unused'}),overrides=[];
for(let i=0;i<built.length;i++)if(['-c','--disable'].includes(built[i]))overrides.push(built[i],built[++i]);
const args=['app-server','--stdio','--strict-config',...overrides];save('invocation.json',{executable:CODEX,args,cwd:root,evaluation_model_calls:0});
const schema=JSON.parse(readFileSync(join(root,'protocol-schema/ClientRequest.json'))),schemaMethods=new Set(schema.oneOf.flatMap(x=>x.properties?.method?.enum??[]));
const allowed=new Set(['initialize','config/read','account/read','model/list','thread/start','thread/read','mcpServerStatus/list','thread/unsubscribe']);
const pending=new Map(),requests=[],replies=[],notifications=[],stderr=[],secrets=new Set();let seq=0,carry='',proc,closing=false,threadId=null;
const clean=s=>redactDiagnosticText(s,secrets).replace(/\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/gi,'[EMAIL REDACTED]').replace(/\bsk-[A-Za-z0-9_-]+/g,'[REDACTED]');
function collect(v){if(!v||typeof v!=='object')return;for(const [k,x]of Object.entries(v)){if(/secret|password|token|api_key|authorization/i.test(k)&&typeof x==='string'&&x.length>3)secrets.add(x);else if(x&&typeof x==='object')collect(x);}}
const observation={kind:'alternative_installed_cli_diagnostic_not_candidate_activation',executable:CODEX,started_at:new Date().toISOString(),status:'running',evaluation_model_calls:0,turn_start_requests:0,ephemeral_contexts:0,user_owned_chats_created:0,code_modified:false,checks:{},errors:[],unknowns:['No inference turn; backend generation acceptance, response bytes and billed usage are not tested.','Pinned N05 candidate executable has not been switched.']};
const fail=e=>{for(const p of pending.values())p.reject(e);pending.clear();};
function send(value){if(value.method!=='initialized'&&(!allowed.has(value.method)||!schemaMethods.has(value.method)))throw new Error('Probe RPC allowlist rejected '+value.method);requests.push({...value,sent_at:new Date().toISOString()});proc.stdin.write(JSON.stringify(value)+'\n');}
const rpc=(method,params)=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject,method});try{send({id,method,params});}catch(e){pending.delete(id);reject(e);}});
try{
 proc=spawn(CODEX,args,{cwd:root,windowsHide:true,shell:false,stdio:['pipe','pipe','pipe']});
 proc.on('error',fail);proc.stdin.on('error',e=>{if(!closing)fail(e);});proc.stderr.on('data',b=>stderr.push(b));
 proc.on('close',(code,signal)=>{observation.process_exit_code=code;observation.process_signal=signal;if(!closing)fail(new Error('App Server closed before probe completed'));});
 proc.stdout.setEncoding('utf8');proc.stdout.on('data',chunk=>{
  carry+=chunk;for(let at;(at=carry.indexOf('\n'))>=0;){const raw=carry.slice(0,at);carry=carry.slice(at+1);if(!raw.trim())continue;
   let m;try{m=JSON.parse(raw);}catch{replies.push({unparsed_sha256:sha(raw),bytes:Buffer.byteLength(raw)});fail(new Error('Malformed protocol reply'));continue;}
   const p=pending.get(m.id);
   if(p){collect(m);replies.push({id:m.id,method:p.method,sha256:sha(raw),bytes:Buffer.byteLength(raw),error:m.error?clean(JSON.stringify(m.error)):null});pending.delete(m.id);if(m.error)p.reject(new Error(p.method+': '+clean(JSON.stringify(m.error))));else p.resolve(m.result);}
   else notifications.push({method:m.method??null,has_request_id:m.id!==undefined,sha256:sha(raw),bytes:Buffer.byteLength(raw)});
  }
 });
 observation.initialize=await rpc('initialize',{clientInfo:{name:'n05-p3c-preflight',version:'0.1'},capabilities:{experimentalApi:true}});send({method:'initialized'});
 const config=await rpc('config/read',{cwd:root,includeLayers:false});collect(config);
 const disabledMcp=Object.keys(config.config?.mcp_servers??{}),skills=[];
 function visit(d){let entries;try{entries=readdirSync(d,{withFileTypes:true});}catch(e){if(e.code==='ENOENT')return;throw e;}for(const x of entries){const p=join(d,x.name);if(x.isDirectory())visit(p);else if(x.isFile()&&x.name==='SKILL.md')skills.push(p.replaceAll('\\','/'));}}
 visit(join(homedir(),'.codex/skills'));visit(join(homedir(),'.agents/skills'));
 observation.config={model:config.config?.model??null,model_provider:config.config?.model_provider??null,features:config.config?.features??null,mcp_server_ids:disabledMcp,secret_values_omitted:true};
 const account=await rpc('account/read',{refreshToken:false});
 observation.authentication={requires_openai_auth:account.requiresOpenaiAuth??null,account_present:!!account.account,account_type:account.account?.type??null,email_omitted:true,token_refresh_requested:false};
 const catalog=[];let cursor;
 do{const page=await rpc('model/list',{includeHidden:true,limit:100,...(cursor?{cursor}:{})});catalog.push(...(page.data??[]));cursor=page.nextCursor;}while(cursor);
 observation.model_catalog={count:catalog.length,entries:catalog.map(x=>({id:x.id,model:x.model,display_name:x.displayName,supported_reasoning_efforts:x.supportedReasoningEfforts})),requested_model:'gpt-6.2-astra',matching:catalog.filter(x=>x.model==='gpt-6.2-astra'||x.id==='gpt-6.2-astra'),catalog_is_not_generation_proof:true};
 const params=makeThreadParams({instructions,workingDirectory:root,disabledMcp,disabledSkills:skills.sort()});save('thread-params.json',params);
 const thread=await rpc('thread/start',params);threadId=thread.thread.id;observation.ephemeral_contexts=1;
 observation.effective={thread_id:threadId,model:thread.model,reasoning_effort:thread.reasoningEffort,service_tier:thread.serviceTier,model_provider:thread.modelProvider,approval_policy:thread.approvalPolicy,sandbox:thread.sandbox,fields:Object.keys(thread),ephemeral_requested:params.ephemeral,environment_count:params.environments.length,dynamic_tool_count:params.dynamicTools.length,capability_root_count:params.selectedCapabilityRoots.length,explicitly_disabled_skill_paths:skills.length,explicitly_disabled_mcp_servers:disabledMcp.length};
 observation.instruction_sources={paths:thread.instructionSources??null,count:thread.instructionSources?.length??null};
 const inventory=await rpc('mcpServerStatus/list',{threadId,detail:'full',limit:100});
 observation.mcp_inventory={server_count:inventory.data?.length??null,servers:(inventory.data??[]).map(x=>({name:x.name,auth_status:x.authStatus,tool_count:Object.keys(x.tools??{}).length,resource_count:x.resources?.length,resource_template_count:x.resourceTemplates?.length,initialized_server_info_present:!!x.serverInfo,explicit_thread_enable:params.config['mcp_servers.'+x.name+'.enabled']})),tool_count:(inventory.data??[]).reduce((n,x)=>n+Object.keys(x.tools??{}).length,0),next_cursor_present:!!inventory.nextCursor};
 observation.checks.authentication=observation.authentication.account_present?'passed':'unavailable';
 observation.checks.catalog=observation.model_catalog.matching.length?'passed':'unavailable';
 observation.checks.effective_settings=thread.model==='gpt-6.2-astra'&&thread.reasoningEffort==='xhigh'&&thread.serviceTier==='default'?'passed':'failed';
 observation.checks.mcp_advertised_tools=observation.mcp_inventory.tool_count===0&&!inventory.nextCursor&&observation.mcp_inventory.servers.every(x=>x.explicit_thread_enable===false&&x.resource_count===0&&x.resource_template_count===0)?'passed':'unavailable';
 observation.checks.instruction_sources=observation.instruction_sources.count===0?'passed':'unavailable';
 observation.inventory_interpretation='Registered server names are not evidence of enabled tools. Check explicit per-thread disable flags plus returned tools/resources. This does not prove the complete eventual inference request.';
 observation.status=Object.values(observation.checks).every(x=>x==='passed')?'passed':'on_hold';
 const release=await rpc('thread/unsubscribe',{threadId});observation.ephemeral_release=release;threadId=null;
}catch(e){observation.status='failed';observation.errors.push(clean(e.message));}
finally{
 closing=true;proc?.stdin.end();proc?.kill();if(proc&&proc.exitCode===null&&proc.signalCode===null)await new Promise(resolve=>proc.once('close',resolve));
 observation.ended_at=new Date().toISOString();observation.rpc_methods=requests.filter(x=>x.method!=='initialized').map(x=>x.method);observation.turn_start_requests=requests.filter(x=>x.method==='turn/start').length;observation.evaluation_model_calls=observation.turn_start_requests;
 if(threadId)observation.ephemeral_release={status:'process_closed_without_model_turn'};
 save('requests.json',requests);save('response-digests.json',replies);save('notifications.json',notifications);writeFileSync(join(dir,'stderr.redacted.txt'),clean(Buffer.concat(stderr).toString('utf8')),{flag:'wx'});save('observation.json',observation);
 console.log(JSON.stringify({directory:dir,...observation}));
}
