// Diagnostic-only observations. No policy, timeout, cancellation or cleanup authority.
import fs from 'node:fs';
import {resolve,relative,isAbsolute,join,sep} from 'node:path';
import {performance} from 'node:perf_hooks';
import {AsyncLocalStorage} from 'node:async_hooks';
import {threadId,isMainThread} from 'node:worker_threads';
const KEY=Symbol.for('N05_PHASE_OBSERVER_0_1');
const allowed=new Set(['generation','checkpoint','inspection_kind','worker_thread_id','status','code','registered','waiters','inflight','disposed','count','phase','full','probe','items','timeout_ms','error_name','cleanup_count','span_count','exit_code','scope_present','trace_errors','main_thread','outcome']);
function meta(value={}){
 const result={};
 for(const [key,item] of Object.entries(value))if(allowed.has(key)){
  if(item===null||typeof item==='boolean'||typeof item==='number'&&Number.isFinite(item))result[key]=item;
  else if(typeof item==='string'&&item.length<=120&&/^[a-zA-Z0-9_.:-]*$/.test(item))result[key]=item;
 }
 return result;
}
function create(){
 const s={enabled:!!process.env.N05_PHASE_TRACE_DIR,fd:null,seq:0,spanSeq:0,errors:0,open:new Map(),context:new AsyncLocalStorage(),workers:new WeakSet(),cases:{},initial:process.env.N05_PHASE_ACTIVE_CASE??'unassigned'};
 if(!s.enabled)return s;
 try{
  const root=resolve(process.env.N05_PHASE_ROOT??''),directory=resolve(process.env.N05_PHASE_TRACE_DIR);
  const rel=relative(join(root,'records'),directory);
  if(!process.env.N05_PHASE_ROOT||!isAbsolute(process.env.N05_PHASE_TRACE_DIR)||!rel||rel==='..'||rel.startsWith('..'+sep)||isAbsolute(rel)||!fs.lstatSync(directory).isDirectory())throw new Error('Unsafe trace directory');
  for(let p=directory;;p=resolve(p,'..')){if(fs.lstatSync(p).isSymbolicLink())throw new Error('Trace alias');if(p===root)break;if(resolve(p,'..')===p)throw new Error('Trace outside root');}
  s.cases=JSON.parse(process.env.N05_PHASE_CASE_MAP??'{}');
  s.fd=fs.openSync(join(directory,'trace-'+process.pid+'-'+threadId+'.jsonl'),'wx');
 }catch{s.errors++;process.stderr.write('N05_PHASE_TRACE_UNAVAILABLE\n');}
 return s;
}
const state=globalThis[KEY]??=create();
function context(){return state.context.getStore()??{test_id:/^[TU]\d{2}$/.test(state.initial)?state.initial:'unassigned',span_id:null};}
function write(type,stage,fields={}){
 if(!state.enabled)return;
 try{
  if(state.fd===null)return;
  const row={schema_version:'N05-PHASE-EVENT-0.1',seq:++state.seq,pid:process.pid,thread_id:threadId,main_thread:isMainThread,test_id:context().test_id,clock:'performance.now:per_thread',t_ms:performance.now(),type,stage,...fields};
  fs.writeSync(state.fd,JSON.stringify(row)+'\n');
 }catch{state.errors++;process.stderr.write('N05_PHASE_TRACE_WRITE_FAILED\n');}
}
export function phaseEvent(stage,fields={}){write('event',stage,{meta:meta(fields)});}
function begin(stage,fields){
 const c=context(),token={id:process.pid+':'+threadId+':'+(++state.spanSeq),parent:c.span_id,stage,test_id:c.test_id,start:performance.now()};
 state.open.set(token.id,token);
 write('span_start',stage,{span_id:token.id,parent_id:token.parent,start_ms:token.start,meta:meta(fields)});
 return token;
}
function end(token,status,result,error){
 const end_ms=performance.now();
 state.open.delete(token.id);
 state.context.run({test_id:token.test_id,span_id:token.parent},()=>write('span_end',token.stage,{span_id:token.id,parent_id:token.parent,start_ms:token.start,end_ms,duration_ms:end_ms-token.start,status,meta:meta({error_name:error?.name,code:typeof error?.code==='string'?error.code:null,items:token.stage==='code.snapshot'?result?.files?.length:token.stage==='preparation.inspect'?result?.checks?.length:undefined,outcome:typeof result?.status==='string'?result.status:undefined})}));
}
export function phaseContext(name,fn){
 if(!state.enabled)return fn();
 const id=/^[TU]\d{2}$/.test(name)?name:state.cases[name]??'unassigned';
 return state.context.run({test_id:id,span_id:null},fn);
}
export function phaseSync(stage,fn,fields={}){
 if(!state.enabled)return fn();
 const token=begin(stage,fields);
 try{const value=state.context.run({test_id:token.test_id,span_id:token.id},fn);end(token,'returned',value);return value;}
 catch(error){end(token,'threw',null,error);throw error;}
}
export function phaseAsync(stage,fn,fields={}){
 if(!state.enabled)return fn();
 const token=begin(stage,fields);let value;
 try{value=state.context.run({test_id:token.test_id,span_id:token.id},fn);}
 catch(error){end(token,'threw',null,error);throw error;}
 return Promise.resolve(value).then(value=>{end(token,'fulfilled',value);return value;},error=>{end(token,'rejected',null,error);throw error;});
}
export function phaseMakeWorker(factory){
 if(!state.enabled)return factory();
 const ctx=context(),previous=process.env.N05_PHASE_ACTIVE_CASE;let worker;
 try{process.env.N05_PHASE_ACTIVE_CASE=ctx.test_id;worker=phaseSync('worker.construct',factory);}
 finally{if(previous===undefined)delete process.env.N05_PHASE_ACTIVE_CASE;else process.env.N05_PHASE_ACTIVE_CASE=previous;}
 if(!state.workers.has(worker)){
  state.workers.add(worker);const id=worker.threadId,lifetime=begin('worker.lifetime',{worker_thread_id:id});
  phaseEvent('worker.created',{worker_thread_id:id});
  worker.once('online',()=>state.context.run(ctx,()=>phaseEvent('worker.online',{worker_thread_id:id})));
  worker.once('exit',code=>state.context.run(ctx,()=>{phaseEvent('worker.exit',{worker_thread_id:id,exit_code:code});end(lifetime,'exited');}));
  // No error listener, timeout, cancellation, terminate(), or unref() is added.
 }
 return worker;
}
if(state.enabled&&!state.initialized){
 state.initialized=true;
 phaseEvent('observer.ready',{main_thread:isMainThread,trace_errors:state.errors});
 process.on('exit',code=>{
  phaseEvent('observer.process_exit',{exit_code:code,span_count:state.open.size,trace_errors:state.errors});
  if(state.fd!==null)try{fs.closeSync(state.fd);}catch{}
 });
}
