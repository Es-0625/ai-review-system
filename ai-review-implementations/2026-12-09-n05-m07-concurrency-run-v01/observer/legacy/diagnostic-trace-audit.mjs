import fs from 'node:fs';
import path from 'node:path';
import {hash,errorInfo} from './diagnostic-observer.mjs';

export function captureFileHashes(root,files){
 return files.map(file=>{try{const bytes=fs.readFileSync(path.join(root,file));return {path:file,bytes:bytes.length,sha256:hash(bytes),error:null};}catch(error){return {path:file,bytes:null,sha256:null,error:errorInfo(error)};}});
}
export function compareFileHashes(before,after){
 const differences=[];for(const file of new Set([...before,...after].map(f=>f.path))){const a=before.find(f=>f.path===file),b=after.find(f=>f.path===file);if(!a||!b||a.error||b.error||a.bytes!==b.bytes||a.sha256!==b.sha256)differences.push({path:file,before:a??null,after:b??null});}
 return {unchanged:differences.length===0,differences};
}

// This audit understands only this diagnostic's markers. Worker thread errors
// and exit 1 can be intentional; the separate main test-file process must exit 0.
export function auditTrace(directory,expectedNames,{runnerPid}){
 const issues=[],records=[],files=[],tests=[],processes=[],workers=[],terminations=[],phaseOrder=[],emptyWorkerFiles=[],optionalWorkerTraces=[];
 const issue=(code,detail={})=>issues.push({code,...detail});
 const point=r=>r?{file:r._file,line:r._line,sequence:r.sequence,pid:r.pid,thread_id:r.thread_id,event:r.event,code:r.code??null,status:r.status??null}:null;
 let entries=[];try{entries=fs.readdirSync(directory).sort();}catch(error){issue('TRACE_DIRECTORY_UNREADABLE',{error:errorInfo(error)});}
 if(!entries.length)issue('NO_TRACE_FILES');
 for(const file of entries){
  const identity=file.match(/^process-(\d+)-thread-(\d+)\.jsonl$/);if(!identity){issue('UNEXPECTED_TRACE_FILE',{file});continue;}
  let bytes;try{bytes=fs.readFileSync(path.join(directory,file));}catch(error){issue('TRACE_FILE_UNREADABLE',{file,error:errorInfo(error)});continue;}
  const text=bytes.toString('utf8'),lines=text.split('\n');files.push({file,bytes:bytes.length,sha256:hash(bytes)});
  if(!bytes.length){if(Number(identity[2])>0)emptyWorkerFiles.push({file,pid:Number(identity[1]),thread_id:Number(identity[2]),worker_key:identity[1]+':'+identity[2]});else issue('EMPTY_TRACE_FILE',{file});continue;}
  if(!text.endsWith('\n'))issue('JSONL_UNTERMINATED_LINE',{file,line:lines.length});
  let previous=0,clock=null;
  for(let index=0;index<lines.length;index++){
   const line=lines[index];if(index===lines.length-1&&line==='')continue;
   let row;try{row=JSON.parse(line);}catch(error){issue('JSONL_PARSE_ERROR',{file,line:index+1,error:error.message});continue;}
   if(!row||typeof row.event!=='string'||!Number.isSafeInteger(row.pid)||!Number.isSafeInteger(row.thread_id)||typeof row.is_main_thread!=='boolean'||!Number.isSafeInteger(row.sequence)||!/^\d+$/.test(row.monotonic_ns??'')||!Number.isFinite(Date.parse(row.wall_clock))){issue('INVALID_TRACE_RECORD',{file,line:index+1});continue;}
   if(row.pid!==Number(identity[1])||row.thread_id!==Number(identity[2])||row.is_main_thread!==(row.thread_id===0))issue('TRACE_IDENTITY_MISMATCH',{file,line:index+1,pid:row.pid,thread_id:row.thread_id});
   if(row.sequence!==previous+1)issue('TRACE_SEQUENCE_GAP',{file,line:index+1,previous,actual:row.sequence});previous=row.sequence;
   const now=BigInt(row.monotonic_ns);if(clock!==null&&now<clock)issue('TRACE_CLOCK_REVERSED',{file,line:index+1});clock=now;
   records.push({...row,_file:file,_line:index+1});
  }
 }
 const main=records.filter(r=>r.is_main_thread&&r.thread_id===0),testPids=new Set();
 for(const row of main.filter(r=>r.event==='test.body.start'&&!expectedNames.includes(r.test_name)))issue('UNEXPECTED_TEST_BODY',{test_name:row.test_name,evidence:point(row)});
 for(const name of expectedNames){
  const named=main.filter(r=>r.test_name===name),detail={test_name:name};
  const select=event=>named.filter(r=>r.event===event);
  const one=(event,label)=>{const found=select(event);if(found.length!==1)issue(found.length?'DUPLICATE_'+label:'MISSING_'+label,{...detail,count:found.length,evidence:found.map(point)});return found[0]??null;};
  const body=one('test.body.start','BODY_START'),quiet=one('test.body.quiescent','BODY_QUIESCENT'),afterStart=one('after-hook.start','AFTER_HOOK_START'),afterEnd=one('after-hook.end','AFTER_HOOK_END'),cleanupStart=one('all-cleanups.start','ALL_CLEANUPS_START'),cleanupEnd=one('all-cleanups.settled','ALL_CLEANUPS_SETTLED'),observed=one('after-hook.body-quiescence-observed','BODY_QUIESCENCE_OBSERVED');
  if(body){testPids.add(body.pid);if(body.pid===runnerPid)issue('TEST_FILE_IS_RUNNER_PARENT',{...detail,pid:body.pid});}
  const identities=new Set(named.map(r=>r.pid+':'+r.test_id));if(identities.size!==1||named.some(r=>typeof r.test_id!=='string'))issue('TEST_CONTEXT_MISMATCH',{...detail,identities:[...identities]});
  if(select('worker.created').length!==1)issue('TEST_WORKER_CREATION_COUNT',{...detail,count:select('worker.created').length});
  if(quiet&&quiet.status!=='fulfilled')issue('BODY_NOT_FULFILLED',{...detail,status:quiet.status,evidence:point(quiet),error:quiet.error??null});
  if(afterEnd&&(afterEnd.poisoned!==false||afterEnd.marker!=='finally reached'))issue('AFTER_HOOK_NOT_COMPLETED',{...detail,poisoned:afterEnd.poisoned,marker:afterEnd.marker,evidence:point(afterEnd)});
  if(select('after-hook.error').length)issue('AFTER_HOOK_ERROR',{...detail,evidence:select('after-hook.error').map(r=>({at:point(r),error:r.error}))});
  if(cleanupEnd){
   if(!Array.isArray(cleanupEnd.results)||cleanupEnd.results.length!==cleanupStart?.count)issue('CLEANUP_RESULT_COUNT_MISMATCH',{...detail,expected:cleanupStart?.count??null,actual:cleanupEnd.results?.length??null,evidence:point(cleanupEnd)});
   for(const [index,result] of (Array.isArray(cleanupEnd.results)?cleanupEnd.results:[]).entries())if(result.status!=='fulfilled')issue('CLEANUP_REJECTED',{...detail,index,status:result.status,error:result.error??null,evidence:point(cleanupEnd)});
  }
  const paired={};
  for(const prefix of ['body.finally','dispose','scope.abort']){
   const starts=select(prefix+'.start'),ends=select(prefix+'.end');paired[prefix]={starts:starts.map(point),ends:ends.map(point)};
   if(!starts.length||starts.length!==ends.length)issue('INCOMPLETE_PHASE',{...detail,phase:prefix,starts:starts.length,ends:ends.length});
   let depth=0;for(const row of named.filter(r=>r.event===prefix+'.start'||r.event===prefix+'.end')){depth+=row.event.endsWith('.start')?1:-1;if(depth<0)issue('PHASE_END_BEFORE_START',{...detail,phase:prefix,evidence:point(row)});}
   for(const row of ends)if(prefix==='scope.abort'?row.aborted!==true:row.marker!=='finally reached'||prefix==='dispose'&&row.disposed!==true)issue('PHASE_END_NOT_COMPLETED',{...detail,phase:prefix,evidence:point(row)});
  }
  for(const [first,last,label] of [[body,quiet,'body'],[quiet,observed,'body quiescence observed'],[afterStart,observed,'after hook body observation'],[observed,cleanupStart,'cleanup begins after body'],[cleanupStart,cleanupEnd,'cleanup settlement'],[cleanupEnd,afterEnd,'after hook completion']])if(first&&last&&(first.pid!==last.pid||first.sequence>=last.sequence))issue('TEST_PHASE_ORDER_INVALID',{...detail,phase:label,first:point(first),last:point(last)});
  const finalEnd=select('body.finally.end')[0];if(finalEnd&&quiet&&finalEnd.sequence>=quiet.sequence)issue('BODY_QUIESCENT_BEFORE_FINALLY_END',{...detail,finally_end:point(finalEnd),body_quiescent:point(quiet)});
  tests.push({test_name:name,test_id:body?.test_id??null,pid:body?.pid??null,fixture:quiet?.fixture??body?.fixture??null,body_start:point(body),body_quiescent:quiet?{...point(quiet),status:quiet.status}:null,after_hook_start:point(afterStart),after_hook_end:afterEnd?{...point(afterEnd),poisoned:afterEnd.poisoned,marker:afterEnd.marker}:null,all_cleanups_settled:cleanupEnd?{...point(cleanupEnd),results:cleanupEnd.results}:null,phases:paired});
 }
 if(testPids.size!==1)issue('TEST_FILE_PROCESS_COUNT',{expected:1,actual:testPids.size,pids:[...testPids]});
 for(const pid of testPids){
  const rows=main.filter(r=>r.pid===pid),starts=rows.filter(r=>r.event==='process.start'),exits=rows.filter(r=>r.event==='process.exit');
  if(starts.length!==1)issue('TEST_FILE_PROCESS_START_COUNT',{pid,count:starts.length});if(exits.length!==1)issue('TEST_FILE_PROCESS_EXIT_COUNT',{pid,count:exits.length});
  for(const exit of exits)if(exit.code!==0)issue('TEST_FILE_EXIT_NONZERO',{pid,exit_code:exit.code,evidence:point(exit)});
  for(const exit of exits)if(tests.some(t=>t.pid===pid&&t.after_hook_end&&t.after_hook_end.sequence>=exit.sequence))issue('TEST_FILE_EXIT_BEFORE_QUIESCENCE',{pid,evidence:point(exit)});
  for(const row of rows.filter(r=>r.event==='process.uncaughtExceptionMonitor'))issue('MAIN_THREAD_UNCAUGHT_ERROR',{pid,error:row.error??null,evidence:point(row)});
  processes.push({pid,spawned_runner_pid:runnerPid,start:point(starts[0]),exit:point(exits[0])});
  const ordered=tests.filter(t=>t.pid===pid&&t.body_start).sort((a,b)=>a.body_start.sequence-b.body_start.sequence);
  for(let i=1;i<ordered.length;i++){const previous=ordered[i-1],next=ordered[i],ok=Boolean(previous.after_hook_end&&previous.after_hook_end.sequence<next.body_start.sequence);const row={pid,previous_test:previous.test_name,next_test:next.test_name,previous_after_hook_end:previous.after_hook_end,next_body_start:next.body_start,ordered:ok};phaseOrder.push(row);if(!ok)issue('TEST_PHASE_OVERLAP',row);}
 }
 const workerRows=main.filter(r=>r.event.startsWith('worker.'));
 for(const row of workerRows)if(!Number.isSafeInteger(row.worker_thread_id)||row.worker_thread_id<1)issue('INVALID_WORKER_ID',{evidence:point(row),worker_thread_id:row.worker_thread_id??null});
 const keys=new Set(workerRows.map(r=>r.pid+':'+r.worker_thread_id));
 for(const key of keys){
  const rows=workerRows.filter(r=>r.pid+':'+r.worker_thread_id===key),created=rows.filter(r=>r.event==='worker.created'),exits=rows.filter(r=>r.event==='worker.exit'),first=rows[0],detail={worker_key:key,test_name:first.test_name,worker_mode:first.worker_mode};
  if(created.length!==1)issue('WORKER_CREATION_COUNT',{...detail,count:created.length});if(exits.length!==1)issue(exits.length?'DUPLICATE_WORKER_EXIT':'MISSING_WORKER_EXIT',{...detail,count:exits.length});
  if(created[0]&&exits[0]&&created[0].sequence>=exits[0].sequence)issue('WORKER_EXIT_BEFORE_CREATION',detail);
  workers.push({...detail,created:created.map(point),exits:exits.map(r=>({...point(r),code:r.code,disposed:r.disposed})),observed_errors:rows.filter(r=>['worker.error','worker.messageerror'].includes(r.event)).map(r=>({at:point(r),error:r.error})),interpretation:'Worker error or exit 1 alone is not a main test-file failure.'});
  const terminationRows=rows.filter(r=>r.event.startsWith('worker.terminate.'));
  if(!terminationRows.some(r=>r.event==='worker.terminate.call'))issue('MISSING_TERMINATE_CALL',detail);
  for(const call of new Set(terminationRows.map(r=>r.call))){
   const selected=terminationRows.filter(r=>r.call===call),calls=selected.filter(r=>r.event==='worker.terminate.call'),returns=selected.filter(r=>r.event==='worker.terminate.return'),settled=selected.filter(r=>r.event==='worker.terminate.settled'),context={...detail,call};
   if(!Number.isSafeInteger(call)||call<1)issue('INVALID_TERMINATE_CALL_ID',context);
   for(const [found,label] of [[calls,'TERMINATE_CALL'],[returns,'TERMINATE_RETURN'],[settled,'TERMINATE_SETTLEMENT']])if(found.length!==1)issue((found.length?'DUPLICATE_':'MISSING_')+label,{...context,count:found.length,evidence:found.map(point)});
   if(selected.some(r=>r.event==='worker.terminate.throw'))issue('TERMINATE_THROW',{...context,evidence:selected.filter(r=>r.event==='worker.terminate.throw').map(point)});
   for(const row of settled)if(row.status!=='fulfilled')issue('TERMINATE_REJECTED',{...context,status:row.status,error:row.error??null,evidence:point(row)});
   if(calls[0]&&returns[0]&&settled[0]&&!(calls[0].sequence<returns[0].sequence&&returns[0].sequence<settled[0].sequence))issue('TERMINATE_PHASE_ORDER_INVALID',context);
   terminations.push({...context,owner:calls[0]?.owner??null,call_event:point(calls[0]),return_event:point(returns[0]),settlement:settled[0]?{...point(settled[0]),status:settled[0].status,value:settled[0].value??null,error:settled[0].error??null}:null});
  }
 }
 for(const empty of emptyWorkerFiles){
  const owner=workers.find(w=>w.worker_key===empty.worker_key),calls=terminations.filter(t=>t.worker_key===empty.worker_key);
  const ownerComplete=owner&&owner.created.length===1&&owner.exits.length===1&&calls.length>0&&calls.every(t=>t.call_event&&t.return_event&&t.settlement?.status==='fulfilled')&&!issues.some(i=>i.worker_key===empty.worker_key);
  if(ownerComplete)optionalWorkerTraces.push({...empty,status:'unavailable_before_first_marker',termination_calls:calls.length,reason:'No Worker-internal marker was available after the file opened; termination before the first marker is compatible with the complete matched main-thread lifecycle. Internal phases remain unavailable.'});
  else{issue(owner?'EMPTY_WORKER_TRACE_OWNER_INCOMPLETE':'UNLINKED_EMPTY_WORKER_TRACE',empty);optionalWorkerTraces.push({...empty,status:owner?'owner_incomplete':'unlinked',termination_calls:calls.length,reason:'Empty Worker trace lacks complete matched main-thread creation, exit, and termination settlement evidence.'});}
 }
 return {schema_version:'M07-MONITOR-EXIT-TRACE-AUDIT-0.1',authority:false,product_test_proof:false,complete:issues.length===0,expected_test_count:expectedNames.length,trace_files:files,record_count:records.length,tests,test_file_processes:processes,workers,termination_calls:terminations,optional_worker_traces:optionalWorkerTraces,phase_order:phaseOrder,issues,interpretation:'Completeness of diagnostic markers only. No own-thread trace/online/job requirement for a Worker terminated before startup; intentional Worker errors and termination exit 1 are retained without classifying them as test-file failure.'};
}
