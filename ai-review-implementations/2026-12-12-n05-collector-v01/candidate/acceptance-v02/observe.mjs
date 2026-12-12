// Read-only observation for the owned local runner. Does not add error handlers,
// timeouts or termination to a Worker, and does not change test outcomes.
import fs from 'node:fs';import {join,resolve,relative,isAbsolute} from 'node:path';
import wt from 'node:worker_threads';import {syncBuiltinESMExports} from 'node:module';import dc from 'node:diagnostics_channel';
const key=Symbol.for('N05-COLLECT-OBSERVER-0.1');
if(process.env.N05_COLLECT_DIR&&!globalThis[key]){
 globalThis[key]=true;const dir=resolve(process.env.N05_COLLECT_DIR),root=resolve(process.env.N05_COLLECT_ROOT),rel=relative(join(root,'records'),dir);
 if(!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('Collector records must be inside owned records');
 const fd=fs.openSync(join(dir,'context-'+process.pid+'-'+wt.threadId+'.jsonl'),'wx');let seq=0;
 const emit=(event,fields={})=>fs.writeSync(fd,JSON.stringify({seq:++seq,run_id:process.env.N05_ACCEPTANCE_RUN_ID,shard_id:process.env.N05_COLLECT_SHARD_ID,bindings_sha256:process.env.N05_COLLECT_BINDINGS_SHA,pid:process.pid,parent_pid:process.ppid,thread_id:wt.threadId,t_ms:performance.now(),event,...fields})+'\n');
 emit('context_start',{main_thread:wt.isMainThread,argv:process.argv,root_file:process.argv[1]??null});
 const Original=wt.Worker;
 class ObservedWorker extends Original{
  constructor(...args){super(...args);const id=this.threadId;emit('worker_create',{worker_thread_id:id});this.once('exit',code=>emit('worker_exit',{worker_thread_id:id,exit_code:code}));}
 }
 wt.Worker=ObservedWorker;syncBuiltinESMExports();
 for(const phase of ['start','end','error'])dc.subscribe('tracing:node.test:'+phase,data=>{
  emit('test_'+phase,{name:data.name,nesting:data.nesting,source_file:data.file??null,root_file:process.argv[1]??null,test_type:data.type,error:phase==='error'?String(data.error?.message??data.error):undefined});
  if(phase==='start'&&data.name===process.env.N05_COLLECT_T01_NAME)fs.appendFileSync(join(dir,'control.jsonl'),JSON.stringify({event:'t01_start',run_id:process.env.N05_ACCEPTANCE_RUN_ID,shard_id:process.env.N05_COLLECT_SHARD_ID,pid:process.pid})+'\n');
 });
 process.on('exit',code=>{emit('context_exit',{exit_code:code,worker_export_intact:wt.Worker===ObservedWorker});fs.closeSync(fd);});
}
