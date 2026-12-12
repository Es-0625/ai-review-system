import {spawn} from 'node:child_process';
import {setTimeout as pause} from 'node:timers/promises';
import {performance} from 'node:perf_hooks';
import {LIMITS} from './stages.mjs';
import fs from 'node:fs';import {join,resolve,relative,isAbsolute} from 'node:path';import {randomUUID} from 'node:crypto';
const alive=pid=>{try{process.kill(pid,0);return true;}catch(e){return e.code!=='ESRCH';}};
// Process containment for an owned local child only. An intervention is never
// converted to a passing case. Unknown descendants block acceptance elsewhere.
export async function supervise({args,cwd,env=process.env,containmentMs=LIMITS.external_case_containment,exitGraceMs=10000,signal,onRecord=()=>{}}){
 const records=[],started=performance.now();let closed=false,exit=null,error=null,kill=null,intervened=false,timer,intervention;
 const emit=row=>{const r={seq:records.length+1,t_ms:performance.now(),parent_pid:process.pid,...row};records.push(r);try{onRecord(r);}catch(e){error='Record unavailable: '+e.message;}};
 // This is a separately owned process, not an internal node:test worker.
 // Do not inherit the parent's private serialized test-output channel.
 const childEnv={...env};delete childEnv.NODE_TEST_CONTEXT;
 const child=spawn(process.execPath,args,{cwd,env:childEnv,windowsHide:true,detached:process.platform!=='win32',stdio:['ignore','pipe','pipe','ipc']});
 let stdout='',stderr='';const descendants=new Set();child.stdout.on('data',b=>stdout+=b);child.stderr.on('data',b=>stderr+=b);
 child.on('message',m=>{if(m?.type==='owned_child'&&m.owner_pid===child.pid&&Number.isInteger(m.pid)&&m.pid>0&&m.pid!==process.pid){descendants.add(m.pid);emit({event:'child_declared',pid:m.pid,owner_pid:child.pid});}});
 child.on('error',e=>{error=e.message;});
 const completed=new Promise(r=>child.once('close',(code,signal)=>{closed=true;exit={code,signal};emit({event:'root_closed',pid:child.pid,...exit});r();}));
 emit({event:'root_spawned',pid:child.pid,containment_ms:containmentMs});
 const stop=reason=>{
  if(intervention||closed)return intervention;
  intervened=true;emit({event:'containment_requested',pid:child.pid,reason});
  intervention=(async()=>{
   if(process.platform==='win32')kill=await new Promise(r=>{const k=spawn('taskkill',['/PID',String(child.pid),'/T','/F'],{windowsHide:true,stdio:'ignore'});k.once('error',e=>r({error:e.message}));k.once('close',code=>r({code}));});
   else{try{process.kill(-child.pid,'SIGKILL');kill={code:0};}catch(e){kill={error:e.message};}}
   emit({event:'containment_finished',pid:child.pid,...kill});
  })();return intervention;
 };
 const abort=()=>stop('user_cancel');signal?.addEventListener('abort',abort,{once:true});
 if(signal?.aborted)abort();timer=setTimeout(()=>stop('external_deadline'),containmentMs);
 // No automatic retry. A second bounded grace covers failure of the containment
 // command/root exit; an unavailable cleanup returns without claiming quiescence.
 let graceTimer;
 await Promise.race([completed,new Promise(r=>{graceTimer=setTimeout(r,containmentMs+exitGraceMs);})]);
 clearTimeout(timer);clearTimeout(graceTimer);signal?.removeEventListener('abort',abort);
 if(intervention){let interventionTimer;await Promise.race([intervention,new Promise(r=>{interventionTimer=setTimeout(r,exitGraceMs);})]);clearTimeout(interventionTimer);}
 const deadline=performance.now()+exitGraceMs;
 let survivors=[child.pid,...descendants].filter(Number.isInteger).filter(alive);
 while(closed&&survivors.length&&performance.now()<deadline){await pause(10);survivors=survivors.filter(alive);}
 const quiescent=closed&&survivors.length===0;
 emit({event:'cleanup_observed',pid:child.pid,quiescent,observed_survivors:survivors});
 if(process.env.N05_COLLECT_DIR){
  const root=resolve(import.meta.dirname,'../..'),dir=resolve(process.env.N05_COLLECT_DIR),rel=relative(join(root,'records'),dir);
  if(!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('Local child control record must stay inside owned records');
  fs.writeFileSync(join(dir,'aux-control-'+randomUUID()+'.json'),JSON.stringify({scope_kind:'owned_local_child_control',run_id:process.env.N05_ACCEPTANCE_RUN_ID,shard_id:process.env.N05_COLLECT_SHARD_ID,owner_pid:process.pid,root_pid:child.pid,declared_descendants:[...descendants],intervened,closed,quiescent,exit,observation_scope:'owned_root_and_declared_descendants',not_full_tree_proof:true})+'\n',{flag:'wx'});
 }
 return {status:intervened||error||exit?.code!==0?'failed':quiescent?'passed':'unavailable',pid:child.pid,parent_pid:process.pid,exit,closed,error,intervened,kill,quiescent,observed_survivors:survivors,declared_descendants:[...descendants],observation_scope:'owned_root_and_declared_descendants',owned_tree_observation_complete:false,elapsed_ms:performance.now()-started,stdout,stderr,records,full_proof_eligible:false};
}
