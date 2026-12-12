// Diagnostic synchronous aggregation only. No cached data or decision authority.
import fs from 'node:fs';
import {resolve,relative,isAbsolute,join,sep} from 'node:path';
import {performance} from 'node:perf_hooks';
import {threadId} from 'node:worker_threads';
const KEY=Symbol.for('N05_SYNCHRONOUS_DETAIL_0_1');
const state=globalThis[KEY]??={enabled:!!process.env.N05_DETAIL_FILE,fd:null,opened:false,errors:0,sequence:0,context:null};
function output(row){
 try{
  if(!state.opened){
   state.opened=true;const root=resolve(process.env.N05_DETAIL_ROOT??''),file=resolve(process.env.N05_DETAIL_FILE??''),rel=relative(join(root,'records'),file);
   if(!process.env.N05_DETAIL_ROOT||!isAbsolute(process.env.N05_DETAIL_FILE)||!rel||rel==='..'||rel.startsWith('..'+sep)||isAbsolute(rel))throw new Error('Trace outside records');
   for(let p=resolve(file,'..');;p=resolve(p,'..')){if(fs.lstatSync(p).isSymbolicLink())throw new Error('Trace alias');if(p===root)break;if(resolve(p,'..')===p)throw new Error('Trace outside root');}
   state.fd=fs.openSync(file,'wx');
  }
  if(state.fd===null)return;
  fs.writeSync(state.fd,JSON.stringify(row)+'\n');
 }catch{state.errors++;process.stderr.write('N05_DETAIL_WRITE_FAILED\n');}
}
export function detailSync(stage,fn){
 const c=state.context;if(!state.enabled||!c)return fn();
 const parent=c.frame,frame={children_ms:0},start=performance.now();c.frame=frame;let threw=false;
 try{const value=fn();if(value instanceof Promise)c.async_unsupported=true;return value;}
 catch(error){threw=true;throw error;}
 finally{
  const elapsed=performance.now()-start;c.frame=parent;parent.children_ms+=elapsed;
  const r=c.stages.get(stage)??{stage,calls:0,threw:0,inclusive_ms:0,observed_children_ms:0,exclusive_ms:0,max_ms:0};
  r.calls++;r.threw+=Number(threw);r.inclusive_ms+=elapsed;r.observed_children_ms+=frame.children_ms;r.exclusive_ms+=elapsed-frame.children_ms;r.max_ms=Math.max(r.max_ms,elapsed);c.stages.set(stage,r);
 }
}
export function detailRoot(stage,fn){
 if(!state.enabled)return fn();
 if(state.context)return detailSync('nested_root.'+stage,fn);
 const start=performance.now(),c={stages:new Map(),frame:{children_ms:0},async_unsupported:false};state.context=c;let status='returned';
 try{const value=fn();if(value instanceof Promise)c.async_unsupported=true;return value;}
 catch(error){status='threw';throw error;}
 finally{
  const end=performance.now();state.context=null;
  output({schema_version:'N05-EVIDENCE-DETAIL-0.1',sequence:++state.sequence,pid:process.pid,thread_id:threadId,clock:'performance.now:per_thread',case_id:/^[TU]\d{2}$/.test(process.env.N05_DETAIL_CASE??'')?process.env.N05_DETAIL_CASE:'unassigned',stage,status,start_ms:start,end_ms:end,duration_ms:end-start,root_observed_children_ms:c.frame.children_ms,root_unattributed_ms:end-start-c.frame.children_ms,async_unsupported:c.async_unsupported,previous_trace_errors:state.errors,stages:[...c.stages.values()].sort((a,b)=>a.stage.localeCompare(b.stage))});
 }
}
export function detailState(){return {enabled:state.enabled,errors:state.errors,sequence:state.sequence,active:!!state.context};}
