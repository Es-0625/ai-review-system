import fs from 'node:fs';
import path from 'node:path';
import {ChildProcess} from 'node:child_process';
import {errorMonitor} from 'node:events';
import {isMainThread} from 'node:worker_threads';
import {createRequire} from 'node:module';
import {readObserverConfig} from './observer-config.mjs';
const stamp=()=>({wall_clock:new Date().toISOString(),monotonic_ns:process.hrtime.bigint().toString()});
const errorInfo=error=>({name:error.name,message:error.message,code:error.code??null,stack:error.stack??null});
// Node may cache child_process.spawn before --import executes. Its cached
// function still invokes ChildProcess.prototype.spawn dynamically. Observe that
// method without replacing the child, return value, errors, or terminal events.
if(isMainThread){
 const config=readObserverConfig(),synthetic=config.kind==='internally_authored_local_synthetic';
 if(process.env.NODE_TEST_CONTEXT===undefined){
  if(process.ppid!==config.observer_pid||!process.execArgv.includes('--test'))throw new Error('Unknown parent role; only the internally observed synthetic node --test parent is allowed');
  const fd=fs.openSync(path.join(config.cell_directory,'file-events.jsonl'),'wx');let sequence=0,spawned=0;
  const record=(event,detail={})=>{fs.writeSync(fd,JSON.stringify({event,sequence:++sequence,pid:process.pid,parent_pid:process.ppid,nonce:config.nonce,...stamp(),...detail})+'\n');};
  record('runner.start');
  const original=ChildProcess.prototype.spawn;
  ChildProcess.prototype.spawn=function(options){
   const selected=config.files.filter(file=>options?.args?.includes(file.entry)),file=selected.length===1?selected[0]:null;
   if(!file){record('file.spawn.throw',{entry:null,role:'unknown',child_pid:null,error:{message:'Unknown direct child role is blocked'}});throw new Error('Unknown file child role blocked before spawn');}
   const context=(detail={})=>({entry:file.entry,role:file.role,child_pid:this.pid??null,...detail});
   this.once('spawn',()=>{record('file.spawn',context());spawned++;if(synthetic&&spawned===4)fs.writeFileSync(path.join(config.barrier_directory,'all-files-spawned'),'synthetic only\n',{flag:'wx'});});
   this.on(errorMonitor,error=>record('file.error',context({error:errorInfo(error)})));
   this.once('exit',(code,signal)=>{record('file.exit',context({code,signal}));if(synthetic&&file.role==='target')fs.writeFileSync(path.join(config.barrier_directory,'target-exited'),'synthetic only\n',{flag:'wx'});});
   this.once('close',(code,signal)=>record('file.close',context({code,signal})));
   const envPairs=[...(options.envPairs??[]).filter(pair=>!pair.startsWith('M07_LOCAL_SYNTHETIC_RUNNER_PID=')&&!pair.startsWith('M07_MONITOR_EXIT_TRACE_DIR=')),`M07_LOCAL_SYNTHETIC_RUNNER_PID=${process.pid}`];
   try{return Reflect.apply(original,this,[{...options,envPairs}]);}catch(error){record('file.spawn.throw',context({error:errorInfo(error)}));throw error;}
  };
  process.once('exit',code=>{record('runner.exit',{code,signal:null});fs.closeSync(fd);});
 }else{
  const entry=process.argv[1]?path.resolve(process.argv[1]):null,file=config.files.find(f=>f.entry===entry);
  if(!file||process.ppid!==Number(process.env.M07_LOCAL_SYNTHETIC_RUNNER_PID))throw new Error('Unknown synthetic file role or parent PID');
  if(file.role==='target')createRequire(import.meta.url)('./target-preload.mjs');
 }
}
