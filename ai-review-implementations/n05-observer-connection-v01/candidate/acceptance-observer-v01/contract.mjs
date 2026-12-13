import fs from 'node:fs';
import {join,resolve,relative,isAbsolute,sep,basename} from 'node:path';
import {createHash} from 'node:crypto';
import {isDeepStrictEqual as same} from 'node:util';
export const hash=b=>createHash('sha256').update(b).digest('hex');
export const put=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
export const moduleNames=['candidate/acceptance-observer-v01/contract.mjs','candidate/acceptance-observer-v01/run.mjs','candidate/acceptance-observer-v01/reporter.mjs','candidate/acceptance-v02/observe.mjs'];
export const idPattern=/^nested-[a-f0-9-]{36}$/;
const environmentKeys=['N05_COLLECT_ROOT','N05_COLLECT_DIR','N05_COLLECT_SHARD_ID','N05_COLLECT_BINDINGS_SHA','N05_ACCEPTANCE_RUN_ID','N05_ACCEPTANCE_BINDINGS'];
export function requireValue(ok,code,message){if(!ok){const e=new Error(message);e.code=code;throw e;}}
export function ordinaryFile(base,name){
 const path=resolve(base,name),rel=relative(resolve(base),path);
 requireValue(rel&&!rel.startsWith('..'+sep)&&rel!=='..'&&!isAbsolute(rel),'NESTED_PATH_INVALID',name);
 let p=resolve(base);for(const part of rel.split(sep)){p=join(p,part);requireValue(!fs.lstatSync(p).isSymbolicLink(),'NESTED_PATH_ALIAS',name);}
 requireValue(fs.lstatSync(path).isFile(),'NESTED_PATH_NOT_FILE',name);return path;
}
export function moduleSnapshot(root){return moduleNames.map(path=>{const b=fs.readFileSync(ordinaryFile(root,path));return {path,bytes:b.length,sha256:hash(b)};});}
export function observationScope(env=process.env){
 if(!environmentKeys.some(k=>env[k]!==undefined))return null;
 requireValue(environmentKeys.every(k=>typeof env[k]==='string'&&env[k].length>0),'NESTED_SCOPE_INCOMPLETE','All observation identity fields are required');
 const root=resolve(env.N05_COLLECT_ROOT),directory=resolve(env.N05_COLLECT_DIR),rel=relative(join(root,'records'),directory);
 requireValue(rel&&rel!=='..'&&!rel.startsWith('..'+sep)&&!isAbsolute(rel),'NESTED_SCOPE_PATH','Observation directory must be in owned records');
 const inputPath=ordinaryFile(root,join('records',rel,'input.json')),input=JSON.parse(fs.readFileSync(inputPath,'utf8')),bindings=JSON.parse(env.N05_ACCEPTANCE_BINDINGS);
 requireValue(resolve(input.root)===root&&same(input.bindings,bindings)&&input.bindings_sha256===hash(JSON.stringify(bindings))&&input.bindings_sha256===env.N05_COLLECT_BINDINGS_SHA&&bindings.run_id===env.N05_ACCEPTANCE_RUN_ID&&input.shard_id===env.N05_COLLECT_SHARD_ID,'NESTED_SCOPE_BINDING','Observation environment differs from owned input');
 return {root,directory,input,input_sha256:hash(fs.readFileSync(inputPath)),identity:{run_id:bindings.run_id,shard_id:input.shard_id,bindings_sha256:input.bindings_sha256}};
}
export function readReporterIntent(root,env=process.env){
 const scope=observationScope(env);requireValue(scope,'NESTED_SCOPE_MISSING','Reporter requires owned observation');
 const path=resolve(env.N05_NESTED_OBSERVATION_INTENT??''),name=basename(path),id=name.replace(/-intent\.json$/,'');
 requireValue(idPattern.test(id)&&name===id+'-intent.json'&&resolve(scope.directory,name)===path,'NESTED_INTENT_PATH','Invalid invocation locator');
 const bytes=fs.readFileSync(ordinaryFile(scope.directory,name)),intent=JSON.parse(bytes);
 requireValue(intent.schema_version==='N05-NESTED-INTENT-0.1'&&intent.id===id&&intent.owner_pid===process.ppid&&resolve(intent.execution_root)===resolve(root)&&intent.input_sha256===scope.input_sha256&&same(intent.identity,scope.identity),'NESTED_INTENT_BINDING','Invocation owner or execution binding differs');
 requireValue(same(intent.modules,moduleSnapshot(root)),'NESTED_MODULE_CHANGED','Runtime modules changed after preparation');
 return {scope,intent,intent_sha256:hash(bytes)};
}
const keys=['test_count','passed','failed','cancelled','skipped','todo'];
const norm=c=>({test_count:c?.tests,passed:c?.passed,failed:c?.failed,cancelled:c?.cancelled,skipped:c?.skipped,todo:c?.todo});
const equalSet=(a,b)=>a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(v=>b.includes(v));

// The same evidence checks run after the synchronous child and after the Job
// settles. Only the latter can verify OS ownership; no Node PID is exempted.
export function inspectNested(directory,id,{input,job=null}={}){
 const errors=[],raw=[];const fail=(code,status='failed',detail=null)=>errors.push({code,status,detail});
 const need=(ok,code,status='failed',detail=null)=>{if(!ok)fail(code,status,detail);};
 const read=(name,kind='json')=>{
  try{const b=fs.readFileSync(ordinaryFile(directory,name));raw.push({path:name,bytes:b.length,sha256:hash(b)});const text=b.toString('utf8');
   if(kind==='lines'){if(!text.endsWith('\n'))throw new Error('Truncated event stream');return text.trim()?text.trimEnd().split('\n').map(JSON.parse):[];}
   return JSON.parse(text);
  }catch(e){fail('NESTED_RECORD_UNAVAILABLE','unavailable',{path:name,message:e.message});return null;}
 };
 if(!idPattern.test(id))return {id,status:'failed',errors:[{code:'NESTED_ID_INVALID',status:'failed'}],raw};
 const intent=read(id+'-intent.json'),ready=read(id+'-ready.json'),result=read(id+'-result.json'),eventRows=read(id+'-events.jsonl','lines');
 if(!intent||!ready||!result||eventRows===null){
  if(result&&(result.exit_code!==0||result.signal!==null||result.error!==null))fail('NESTED_PROCESS_FAILURE');
  return {id,status:errors.some(e=>e.status==='failed')?'failed':'unavailable',pid:result?.pid??null,owner_pid:intent?.owner_pid??null,files:intent?.files??[],counts:null,child_hosts:[],job_checked:!!job,errors,raw};
 }
 const events=eventRows;
 const identity={run_id:input?.bindings?.run_id,shard_id:input?.shard_id,bindings_sha256:input?.bindings_sha256};
 let hosts=[],counts=null;
 try{
  need(intent?.schema_version==='N05-NESTED-INTENT-0.1'&&intent.id===id&&same(intent.identity,identity)&&intent.input_sha256===hash(fs.readFileSync(ordinaryFile(directory,'input.json'))),'NESTED_INTENT_BINDING');
  need(Array.isArray(intent?.files)&&intent.files.length>0&&equalSet(intent.files,intent.files.map(resolveFile)),'NESTED_SELECTION');
  const intentHash=raw.find(r=>r.path===id+'-intent.json')?.sha256;
  const bound=r=>r?.id===id&&same(r?.identity,identity)&&r?.intent_sha256===intentHash;
  need(bound(ready)&&bound(result),'NESTED_ARTIFACT_BINDING');
  need(Number.isSafeInteger(result?.pid)&&result.pid>0&&result.owner_pid===intent.owner_pid&&ready?.pid===result.pid&&ready.parent_pid===intent.owner_pid,'NESTED_PROCESS_LINK');
  need(result?.exit_code===0&&result.signal===null&&result.error===null,'NESTED_PROCESS_FAILURE');
  need(ready?.observer_ready===true&&same(ready.modules,intent.modules),'NESTED_OBSERVER_NOT_READY');
  const context=read('context-'+result?.pid+'-0.jsonl','lines')??[];
  const validContext=(rows,pid,parent)=>rows.length>1&&rows[0].event==='context_start'&&rows[0].main_thread===true&&rows[0].pid===pid&&rows[0].parent_pid===parent&&rows.every((r,i)=>r.seq===i+1&&r.run_id===identity.run_id&&r.shard_id===identity.shard_id&&r.bindings_sha256===identity.bindings_sha256&&r.pid===pid&&r.thread_id===0)&&rows.at(-1).event==='context_exit'&&rows.at(-1).exit_code===0&&rows.at(-1).worker_export_intact===true;
  need(validContext(context,result?.pid,intent.owner_pid),'NESTED_CONTEXT_INCOMPLETE','unavailable');
  if(context.length)need(hash(JSON.stringify(context[0]))===ready?.observer_start_sha256,'NESTED_READY_CONTEXT_LINK');
  need(events.length>1&&events[0].type==='nested:start'&&events.at(-1).type==='nested:end','NESTED_REPORTER_INCOMPLETE','unavailable');
  need(events.every((e,i)=>bound(e)&&e.seq===i+1&&e.pid===result?.pid&&e.parent_pid===intent.owner_pid),'NESTED_REPORTER_IDENTITY');
  const totals=events.filter(e=>e.type==='test:summary'&&!e.data?.file),summaries=events.filter(e=>e.type==='test:summary'&&e.data?.file);
  need(totals.length===1,'NESTED_TOTAL_MISSING','unavailable');counts=norm(totals[0]?.data?.counts);
  if(totals.length===1)need(keys.every(k=>Number.isInteger(counts[k])&&counts[k]>=0)&&counts.test_count>0&&counts.passed===counts.test_count&&['failed','cancelled','skipped','todo'].every(k=>counts[k]===0)&&totals[0]?.data?.success===true,'NESTED_NATIVE_FAILURE');
  const fileCoverage=equalSet(summaries.map(s=>resolveFile(s.data.file)),intent.files);need(fileCoverage,'NESTED_FILE_COVERAGE','unavailable');
  if(fileCoverage&&totals.length===1)for(const k of keys)need(summaries.reduce((n,s)=>n+(norm(s.data.counts)[k]??NaN),0)===counts[k],'NESTED_FILE_TOTALS','failed',k);
  let pending=[];
  for(const e of events){
   if(['test:pass','test:fail'].includes(e.type))pending.push(e);
   if(e.type==='test:summary'&&e.data?.file){const cases=pending.filter(c=>c.data?.details?.type!=='suite');pending=[];need(cases.length===e.data.counts.tests&&new Set(cases.map(c=>c.data.testId)).size===cases.length&&cases.every(c=>c.type==='test:pass'&&!c.data.skip&&!c.data.todo&&!c.data.details?.attempt&&!c.data.details?.passed_on_attempt),'NESTED_CASE_SUMMARY');}
  }
  need(pending.length===0,'NESTED_CASE_SUMMARY');
  for(const name of fs.readdirSync(directory).filter(n=>/^context-\d+-0\.jsonl$/.test(n))){
   // Read only candidates whose parent is the target; other contexts remain
   // the original collector's responsibility.
   const path=ordinaryFile(directory,name),text=fs.readFileSync(path,'utf8');let first;
   try{first=JSON.parse(text.split('\n')[0]);}catch{continue;}
   if(first.parent_pid!==result?.pid)continue;
   const rows=read(name,'lines')??[];hosts.push({pid:first.pid,file:first.root_file?resolveFile(first.root_file):null});need(validContext(rows,first.pid,result.pid),'NESTED_CHILD_CONTEXT','unavailable',name);
  }
  need(equalSet(hosts.map(h=>h.file),intent.files),'NESTED_CHILD_COVERAGE','unavailable');
  if(job){
   const pids=[intent.owner_pid,result?.pid,...hosts.map(h=>h.pid)];
   need(job.run_id===identity.run_id&&job.shard_id===identity.shard_id&&job.quiescent===true&&job.owned_tree_observation_complete===true&&job.active_processes===0&&pids.every(pid=>job.processes?.some(p=>p.pid===pid&&p.exit_code===0)),'NESTED_JOB_OWNERSHIP','unavailable');
   need(intent.owner_pid!==result?.pid&&result?.pid!==job.root_pid,'NESTED_PROCESS_ROLE');
  }
 }catch(e){fail('NESTED_EVIDENCE_INVALID','failed',e.message);}
 return {id,status:errors.some(e=>e.status==='failed')?'failed':errors.length?'unavailable':'passed',pid:result?.pid??null,owner_pid:intent?.owner_pid??null,files:intent?.files??[],counts,child_hosts:hosts,job_checked:!!job,errors,raw};
}
function resolveFile(p){return resolve(p);}
export function inspectNestedDirectory(directory,{input,job}={}){
 const ids=new Set(fs.readdirSync(directory).filter(n=>/^nested-.+-(intent|ready|result|events)\.(json|jsonl)$/.test(n)).map(n=>n.replace(/-(intent|ready|result|events)\.(json|jsonl)$/,'')));
 return [...ids].sort().map(id=>inspectNested(directory,id,{input,job}));
}
