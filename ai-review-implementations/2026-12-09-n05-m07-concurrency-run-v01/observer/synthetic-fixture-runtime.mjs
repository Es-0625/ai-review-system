import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {readLaunchConfig} from './synthetic-fixtures.mjs';
function waitForSyntheticBarrier(file){
 if(fs.existsSync(file))return Promise.resolve();
 return new Promise((resolve,reject)=>{let watcher;const finish=error=>{clearTimeout(timer);watcher?.close();error?reject(error):resolve();};const timer=setTimeout(()=>finish(new Error('Authored synthetic barrier did not arrive within its 15s fixture guard')),15000);watcher=fs.watch(path.dirname(file),()=>{if(fs.existsSync(file))finish();});watcher.on('error',finish);if(fs.existsSync(file))finish();});
}
export async function runSyntheticFile(id){
 const config=readLaunchConfig(),file=config.files.find(f=>f.id===id);
 if(!file||path.resolve(process.argv[1])!==file.entry)throw new Error('Fixed synthetic entry identity required');
 if(file.role==='peer'){
  if(config.cell.arm==='B')await waitForSyntheticBarrier(path.join(config.barrier_directory,'target-exited'));
  for(const name of file.expected_names)test(name,()=>assert.equal(2+2,4));return;
 }
 const {mark}=await import('./synthetic-target-trace.mjs');
 if(config.scenario==='target_exit7')process.exit(7); // Intentionally authored negative synthetic fixture only.
 if(config.cell.arm==='B')await waitForSyntheticBarrier(path.join(config.barrier_directory,'all-files-spawned'));
 let index=0;
 for(const name of file.expected_names)test(name,async t=>{
  const context={test_name:name,test_id:`${process.pid}:${++index}`,fixture:'authored-local-synthetic'},emit=(event,detail={})=>mark(event,{...context,...detail});
  t.after(()=>{emit('after-hook.start');const controller=new AbortController();emit('scope.abort.start');controller.abort();emit('scope.abort.end',{aborted:controller.signal.aborted});emit('after-hook.body-quiescence-observed');emit('all-cleanups.start',{count:0});emit('all-cleanups.settled',{results:[]});emit('after-hook.end',{marker:'finally reached',poisoned:false});});
  emit('test.body.start');
  const worker=new Worker("require('node:worker_threads').parentPort.on('message', () => {});",{eval:true}),thread=worker.threadId,workerFields={worker_thread_id:thread,worker_mode:'authored_synthetic'};let workerError=null;
  emit('worker.created',workerFields);
  worker.on('error',error=>{workerError=error;emit('worker.error',{...workerFields,error:{name:error.name,message:error.message}});});
  worker.once('exit',code=>emit('worker.exit',{...workerFields,code,disposed:true}));
  emit('body.finally.start');emit('dispose.start');emit('worker.terminate.call',{...workerFields,owner:'synthetic.dispose',call:1});
  const termination=worker.terminate();emit('worker.terminate.return',{...workerFields,owner:'synthetic.dispose',call:1,return_kind:'promise'});
  const value=await termination;emit('worker.terminate.settled',{...workerFields,owner:'synthetic.dispose',call:1,status:'fulfilled',value});
  emit('dispose.end',{marker:'finally reached',disposed:true});emit('body.finally.end',{marker:'finally reached'});
  if(workerError)throw workerError;emit('test.body.quiescent',{status:'fulfilled'});
 });
}
