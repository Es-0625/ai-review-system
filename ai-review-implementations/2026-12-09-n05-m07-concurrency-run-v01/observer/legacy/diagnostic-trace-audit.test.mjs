import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const root=fs.mkdtempSync(path.join(import.meta.dirname,'trace-audit-test-'));
const moduleFile=path.join(import.meta.dirname,'diagnostic-trace-audit.mjs');
const audit=fs.existsSync(moduleFile)?await import('./diagnostic-trace-audit.mjs'):{};
const names=['synthetic first test','synthetic second test'];
function completeRows(){
 const rows=[{event:'process.start',pid:10,thread_id:0,is_main_thread:true}];
 names.forEach((name,i)=>{
  const common={pid:10,thread_id:0,is_main_thread:true,test_name:name,test_id:'10:'+i,fixture:'synthetic-fixture-'+i};
  const push=(event,extra={})=>rows.push({...common,event,...extra});
  push('test.body.start');push('fixture.created');push('worker.created',{worker_thread_id:i+1,worker_mode:'throw'});
  push('worker.error',{worker_thread_id:i+1,worker_mode:'throw',error:{message:'expected synthetic worker error'}});
  push('body.finally.start');push('dispose.start',{already_disposed:false});
  push('worker.terminate.call',{worker_thread_id:i+1,worker_mode:'throw',owner:'monitor.dispose',call:1});
  push('worker.terminate.return',{worker_thread_id:i+1,worker_mode:'throw',owner:'monitor.dispose',call:1,return_kind:'promise'});
  push('worker.exit',{worker_thread_id:i+1,worker_mode:'throw',code:1,disposed:true});
  push('worker.terminate.settled',{worker_thread_id:i+1,worker_mode:'throw',owner:'monitor.dispose',call:1,status:'fulfilled',value:1});
  push('dispose.end',{marker:'finally reached',disposed:true});push('body.finally.end',{marker:'finally reached'});
  push('test.body.quiescent',{status:'fulfilled'});push('after-hook.start');push('scope.abort.start',{source:'after-hook'});push('scope.abort.end',{source:'after-hook',aborted:true});
  push('after-hook.body-quiescence-observed');push('all-cleanups.start',{count:1});push('all-cleanups.settled',{results:[{status:'fulfilled',error:null}]});push('after-hook.end',{marker:'finally reached',poisoned:false});
 });
 rows.push({event:'process.exit',pid:10,thread_id:0,is_main_thread:true,code:0});
 rows.push({event:'process.start',pid:10,thread_id:1,is_main_thread:false},{event:'process.uncaughtExceptionMonitor',pid:10,thread_id:1,is_main_thread:false,error:{message:'intentional worker throw'}},{event:'process.exit',pid:10,thread_id:1,is_main_thread:false,code:1});
 return rows;
}
function fixture(label,rows){
 const directory=path.join(root,label);fs.mkdirSync(directory);
 const grouped=new Map();for(const row of rows){const key=`process-${row.pid}-thread-${row.thread_id}.jsonl`;if(!grouped.has(key))grouped.set(key,[]);const list=grouped.get(key),sequence=list.length+1;list.push({...row,sequence,wall_clock:'2026-12-06T15:00:00.000Z',monotonic_ns:String(sequence*100)});}
 for(const [file,events] of grouped)fs.writeFileSync(path.join(directory,file),events.map(e=>JSON.stringify(e)).join('\n')+'\n',{flag:'wx'});
 return directory;
}
function run(directory){assert.equal(typeof audit.auditTrace,'function','Missing trace-completeness audit');return audit.auditTrace(directory,names,{runnerPid:99});}
const has=(result,code)=>result.issues.some(i=>i.code===code);

test('complete main-file trace accepts intentional Worker errors and termination exit 1',()=>{
 const result=run(fixture('complete',completeRows()));assert.equal(result.complete,true,JSON.stringify(result.issues));
 assert.equal(result.tests.length,2);assert.equal(result.test_file_processes[0].exit.code,0);assert.equal(result.workers.length,2);assert.equal(result.termination_calls.length,2);
});
test('empty early Worker thread trace is optional only when its main-thread ownership completed',()=>{
 const dir=fixture('early-empty-worker',completeRows());fs.writeFileSync(path.join(dir,'process-10-thread-2.jsonl'),'',{flag:'wx'});
 const result=run(dir);assert.equal(result.complete,true,JSON.stringify(result.issues));
 assert.equal(result.optional_worker_traces.length,1);assert.equal(result.optional_worker_traces[0].status,'unavailable_before_first_marker');
 assert.equal(result.optional_worker_traces[0].worker_key,'10:2');assert.match(result.optional_worker_traces[0].reason,/before.*first marker/i);
});
test('empty Worker thread trace without linked main-thread ownership remains blocking',()=>{
 const dir=fixture('unlinked-empty-worker',completeRows());fs.writeFileSync(path.join(dir,'process-10-thread-9.jsonl'),'',{flag:'wx'});
 const result=run(dir);assert.equal(result.complete,false);assert.ok(has(result,'UNLINKED_EMPTY_WORKER_TRACE'));
});
test('missing named after-hook end blocks continuation with the missing test identified',()=>{
 const rows=completeRows().filter(r=>!(r.test_name===names[0]&&r.event==='after-hook.end'));
 const result=run(fixture('missing-after',rows));assert.equal(result.complete,false);assert.ok(has(result,'MISSING_AFTER_HOOK_END'));assert.ok(result.issues.some(i=>i.test_name===names[0]));
});
test('truncated JSONL blocks continuation even when prior records appear complete',()=>{
 const dir=fixture('truncated',completeRows());fs.appendFileSync(path.join(dir,'process-10-thread-0.jsonl'),'{"event":');
 const result=run(dir);assert.equal(result.complete,false);assert.ok(has(result,'JSONL_PARSE_ERROR'));assert.ok(has(result,'JSONL_UNTERMINATED_LINE'));
});
test('rejected cleanup is reported independently of a superficially successful after-hook marker',()=>{
 const rows=completeRows();rows.find(r=>r.event==='all-cleanups.settled').results=[{status:'rejected',error:{message:'synthetic cleanup failure'}}];
 const result=run(fixture('rejected-cleanup',rows));assert.equal(result.complete,false);assert.ok(has(result,'CLEANUP_REJECTED'));
});
test('missing Worker settlement and missing Worker exit are distinct incomplete evidence',()=>{
 const rows=completeRows().filter(r=>!(r.worker_thread_id===1&&['worker.terminate.settled','worker.exit'].includes(r.event)));
 const result=run(fixture('missing-worker',rows));assert.equal(result.complete,false);assert.ok(has(result,'MISSING_TERMINATE_SETTLEMENT'));assert.ok(has(result,'MISSING_WORKER_EXIT'));
});
test('main test-file exit and main-thread unhandled errors block while Worker errors do not',()=>{
 const rows=completeRows();rows.find(r=>r.event==='process.exit'&&r.is_main_thread).code=1;rows.splice(1,0,{event:'process.uncaughtExceptionMonitor',pid:10,thread_id:0,is_main_thread:true,error:{message:'unexpected main error'}});
 const result=run(fixture('main-error',rows));assert.equal(result.complete,false);assert.ok(has(result,'TEST_FILE_EXIT_NONZERO'));assert.ok(has(result,'MAIN_THREAD_UNCAUGHT_ERROR'));
});
test('previous after-hook end must precede the next body in the same file process',()=>{
 const rows=completeRows(),end=rows.findIndex(r=>r.event==='after-hook.end'),next=rows.findIndex(r=>r.test_name===names[1]&&r.event==='test.body.start');[rows[end],rows[next]]=[rows[next],rows[end]];
 const result=run(fixture('overlap',rows));assert.equal(result.complete,false);assert.ok(has(result,'TEST_PHASE_OVERLAP'));
});
test('a test-file trace cannot be substituted by the spawned CLI parent trace',()=>{
 assert.equal(typeof audit.auditTrace,'function','Missing trace-completeness audit');const result=audit.auditTrace(fixture('same-parent',completeRows()),names,{runnerPid:10});assert.equal(result.complete,false);assert.ok(has(result,'TEST_FILE_IS_RUNNER_PARENT'));
});
test('actual after hashes report changed and deleted used helpers',()=>{
 assert.equal(typeof audit.captureFileHashes,'function','Missing helper byte capture');assert.equal(typeof audit.compareFileHashes,'function','Missing helper byte comparison');
 const dir=path.join(root,'hashes');fs.mkdirSync(dir);fs.writeFileSync(path.join(dir,'one.mjs'),'before',{flag:'wx'});fs.writeFileSync(path.join(dir,'two.mjs'),'retained',{flag:'wx'});
 const before=audit.captureFileHashes(dir,['one.mjs','two.mjs']);assert.equal(audit.compareFileHashes(before,audit.captureFileHashes(dir,['one.mjs','two.mjs'])).unchanged,true);
 fs.writeFileSync(path.join(dir,'one.mjs'),'after');fs.unlinkSync(path.join(dir,'two.mjs'));
 const after=audit.captureFileHashes(dir,['one.mjs','two.mjs']),compared=audit.compareFileHashes(before,after);
 assert.equal(compared.unchanged,false);assert.equal(compared.differences.length,2);assert.notEqual(before[0].sha256,after[0].sha256);assert.equal(after[1].sha256,null);assert.equal(after[1].error.code,'ENOENT');
});
