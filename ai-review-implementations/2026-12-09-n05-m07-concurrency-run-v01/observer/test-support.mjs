import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
export const root=path.resolve(import.meta.dirname,'..');
export const plan=JSON.parse(fs.readFileSync(path.join(root,'plan/comparison-plan-v01.json'),'utf8'));
export const names=plan.files.flatMap(f=>f.expected_names);
export const focus=plan.exposure.focus_names;
export const files=plan.files.map(f=>({...f,absolute_path:path.resolve(root,f.relative_path)})).sort((a,b)=>a.absolute_path.localeCompare(b.absolute_path));
export const hash=value=>crypto.createHash('sha256').update(value).digest('hex');
export const clone=value=>structuredClone(value);
export async function optional(name){const file=path.join(import.meta.dirname,name);return fs.existsSync(file)?import(pathToFileURL(file).href):{};}
export function fn(module,name){assert.equal(typeof module[name],'function',`Missing required behavior: ${name}`);return module[name];}
export function uniqueDirectory(label){const directory=path.join(root,'records',`${label}-${Date.now()}-${crypto.randomUUID()}`);fs.mkdirSync(directory,{recursive:true});return directory;}
export function tapText(selected=names,{skip=null,duplicate=false,failed=null,wrapper=false}={}){
 const terminal=selected.map((name,i)=>`${name===failed?'not ok':'ok'} ${i+1} - ${name}${name===skip?' # SKIP synthetic':''}`);
 if(duplicate)terminal.push(`ok ${terminal.length+1} - ${selected[0]}`);
 if(wrapper)terminal.push(`not ok ${terminal.length+1} - ${files[0].absolute_path}\n  ---\n  exitCode: 7\n  failureType: 'testCodeFailure'\n  ...`);
 const n=terminal.length,fail=(failed?1:0)+(wrapper?1:0),skipped=skip?1:0;
 return `TAP version 13\n${terminal.join('\n')}\n1..${n}\n# tests ${n}\n# suites 0\n# pass ${n-fail-skipped}\n# fail ${fail}\n# cancelled 0\n# skipped ${skipped}\n# todo 0\n# duration_ms 1\n`;
}
export function lifecycleFixture(){
 const nonce='synthetic-test-nonce',runnerPid=500,observerPid=400;
 const outer={observer_pid:observerPid,child_pid:runnerPid,spawn_error:null,events:[{event:'spawn',child_pid:runnerPid,monotonic_ns:'10'},{event:'exit',code:0,signal:null,monotonic_ns:'200'},{event:'close',code:0,signal:null,monotonic_ns:'201'}],exit:{code:0,signal:null},close:{code:0,signal:null}};
 const events=[{event:'runner.start',pid:runnerPid,parent_pid:observerPid,nonce,monotonic_ns:'11'}];
 files.forEach((file,i)=>{const common={entry:file.absolute_path,role:file.role,pid:runnerPid,parent_pid:observerPid,child_pid:600+i,nonce};events.push({...common,event:'file.spawn',monotonic_ns:String(20+i)});events.push({...common,event:'file.exit',monotonic_ns:String(160+i),code:0,signal:null});events.push({...common,event:'file.close',monotonic_ns:String(170+i),code:0,signal:null});});
 events.push({event:'runner.exit',pid:runnerPid,parent_pid:observerPid,nonce,monotonic_ns:'190',code:0,signal:null});
 events.sort((a,b)=>Number(BigInt(a.monotonic_ns)-BigInt(b.monotonic_ns)));
 events.forEach((e,i)=>e.sequence=i+1);
 return {outer,events,files,nonce};
}
export function exposureFixture(arm='B'){
 return {arm,target:{role:'target',entry:'synthetic-target',pid:600,start_ns:'90',end_ns:'170'},windows:focus.map((test_name,i)=>({test_name,pid:600,entry:'synthetic-target',start_ns:String(100+i*40),end_ns:String(120+i*40)})),peers:[1,2,3].map(i=>({entry:`synthetic-peer-${i}`,pid:600+i,start_ns:'80',end_ns:'180'})),clock:{complete:true,issues:[],source:'local_synthetic_request_reply'}};
}
export const traceTargetLifetime=()=>({role:'target',entry:files[0].absolute_path,pid:600,start_ns:'20',end_ns:'160'});
export function traceRows(expected=focus){
 const rows=[{event:'process.start',pid:600,thread_id:0,is_main_thread:true}];
 expected.forEach((name,i)=>{const common={pid:600,thread_id:0,is_main_thread:true,test_name:name,test_id:`600:${i}`,fixture:`synthetic-${i}`};const add=(event,extra={})=>rows.push({...common,event,...extra});
 add('test.body.start');add('worker.created',{worker_thread_id:i+1,worker_mode:'synthetic'});add('body.finally.start');add('dispose.start');add('worker.terminate.call',{worker_thread_id:i+1,call:1});add('worker.terminate.return',{worker_thread_id:i+1,call:1});add('worker.exit',{worker_thread_id:i+1,code:1,disposed:true});add('worker.terminate.settled',{worker_thread_id:i+1,call:1,status:'fulfilled'});add('dispose.end',{marker:'finally reached',disposed:true});add('body.finally.end',{marker:'finally reached'});add('test.body.quiescent',{status:'fulfilled'});add('after-hook.start');add('scope.abort.start');add('scope.abort.end',{aborted:true});add('after-hook.body-quiescence-observed');add('all-cleanups.start',{count:1});add('all-cleanups.settled',{results:[{status:'fulfilled'}]});add('after-hook.end',{marker:'finally reached',poisoned:false});});
 rows.push({event:'process.exit',pid:600,thread_id:0,is_main_thread:true,code:0});return rows.map((r,i)=>({...r,sequence:i+1,wall_clock:'2026-12-06T15:00:00.000Z',monotonic_ns:String(30+i*2)}));
}
export function writeTrace(rows=traceRows(),emptyWorker=false){const directory=uniqueDirectory('synthetic-trace');fs.writeFileSync(path.join(directory,'process-600-thread-0.jsonl'),rows.map(r=>JSON.stringify(r)).join('\n')+'\n',{flag:'wx'});if(emptyWorker)fs.writeFileSync(path.join(directory,'process-600-thread-2.jsonl'),'',{flag:'wx'});return directory;}
