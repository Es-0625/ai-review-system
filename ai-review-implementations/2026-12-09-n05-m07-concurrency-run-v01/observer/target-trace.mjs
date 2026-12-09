import fs from 'node:fs';
import path from 'node:path';
import {auditTrace} from './legacy/diagnostic-trace-audit.mjs';
import {FOCUS_NAMES,auditTargetContainment} from './exposure.mjs';

function workerCompletionOrder(rows,targetPid){
 const main=rows.filter(row=>row.pid===targetPid&&row.is_main_thread&&row.thread_id===0),issues=[],order=[];
 for(const created of main.filter(row=>row.event==='worker.created')){
  const owner={test_name:created.test_name,test_id:created.test_id,pid:created.pid,worker_thread_id:created.worker_thread_id};
  const named=main.filter(row=>row.test_name===owner.test_name&&row.test_id===owner.test_id);
  const quiet=named.filter(row=>row.event==='test.body.quiescent'),ends=named.filter(row=>row.event==='after-hook.end');
  if(quiet.length!==1)issues.push({code:'WORKER_OWNER_BODY_QUIESCENCE_UNAVAILABLE',...owner});
  if(ends.length!==1)issues.push({code:'WORKER_OWNER_AFTER_HOOK_END_UNAVAILABLE',...owner});
  const terminals=main.filter(row=>row.worker_thread_id===owner.worker_thread_id&&['worker.exit','worker.terminate.settled'].includes(row.event));
  for(const terminal of terminals){
   if(terminal.test_name!==owner.test_name||terminal.test_id!==owner.test_id)issues.push({code:'WORKER_TEST_OWNERSHIP_MISMATCH',...owner,event:terminal.event,sequence:terminal.sequence,observed_test_name:terminal.test_name,observed_test_id:terminal.test_id});
   const within=ends.length===1&&Number.isSafeInteger(terminal.sequence)&&terminal.sequence<ends[0].sequence;
   if(ends.length===1&&!within)issues.push({code:terminal.event==='worker.exit'?'WORKER_EXIT_AFTER_OWNER_AFTER_HOOK_END':'WORKER_TERMINATE_SETTLEMENT_AFTER_OWNER_AFTER_HOOK_END',...owner,event:terminal.event,call:terminal.call??null,sequence:terminal.sequence,after_hook_end_sequence:ends[0].sequence});
   order.push({...owner,event:terminal.event,call:terminal.call??null,sequence:terminal.sequence,monotonic_ns:terminal.monotonic_ns,body_quiescent_sequence:quiet[0]?.sequence??null,after_hook_end_sequence:ends[0]?.sequence??null,within_owner_after_hook:within,phase:quiet.length!==1||ends.length!==1?'unavailable':terminal.sequence<quiet[0].sequence?'before_body_quiescence':within?'after_body_quiescence_before_after_hook_end':'after_after_hook_end'});
  }
 }
 return {issues,order};
}

export function auditTargetTrace({directory,expectedNames,targetPid,runnerPid,identity,expectedNonce,expectedEntry,targetLifetime}){
 const strict=auditTrace(directory,expectedNames,{runnerPid}),issues=[...strict.issues],rows=[];
 if(expectedNonce!==undefined&&(!identity||identity.pid!==targetPid||identity.parent_pid!==runnerPid||identity.nonce!==expectedNonce||identity.entry!==expectedEntry||identity.trace_directory!==directory))issues.push({code:'TARGET_IDENTITY_MISMATCH_OR_MISSING',identity:identity??null});
 try{for(const file of fs.readdirSync(directory).sort()){
  const identity=file.match(/^process-(\d+)-thread-(\d+)\.jsonl$/);if(identity&&Number(identity[1])!==targetPid)issues.push({code:'NON_TARGET_TRACE_PID',file,pid:Number(identity[1]),target_pid:targetPid});
  for(const line of fs.readFileSync(path.join(directory,file),'utf8').split('\n').filter(Boolean)){try{const row=JSON.parse(line);if(row.pid!==targetPid)issues.push({code:'NON_TARGET_TRACE_PID',file,pid:row.pid,target_pid:targetPid});if(expectedNonce!==undefined&&(row.cell_nonce!==undefined&&row.cell_nonce!==expectedNonce||row.parent_pid!==undefined&&row.parent_pid!==runnerPid||row.ppid!==undefined&&row.ppid!==runnerPid))issues.push({code:'TRACE_PARENT_OR_NONCE_MISMATCH',file});rows.push(row);}catch{/* The strict audit retains parse failures. */}}
 }}catch(error){issues.push({code:'TARGET_TRACE_READ_ERROR',message:error.message});}
 if(strict.test_file_processes.length!==1||strict.test_file_processes[0]?.pid!==targetPid)issues.push({code:'TARGET_FILE_PID_MISMATCH'});
 const windows=FOCUS_NAMES.map(test_name=>{const selected=rows.filter(r=>r.pid===targetPid&&r.thread_id===0&&r.test_name===test_name),starts=selected.filter(r=>r.event==='test.body.start'),ends=selected.filter(r=>r.event==='after-hook.end');if(starts.length!==1||ends.length!==1)issues.push({code:'FOCUS_TRACE_WINDOW_MISSING',test_name});return {test_name,pid:targetPid,entry:expectedEntry??targetLifetime?.entry??null,start_ns:starts[0]?.monotonic_ns??null,end_ns:ends[0]?.monotonic_ns??null};});
 const target_containment=auditTargetContainment({target:targetLifetime,windows,expectedPid:targetPid,expectedEntry});issues.push(...target_containment.issues);
 const completion=workerCompletionOrder(rows,targetPid);issues.push(...completion.issues);
 return {complete:issues.length===0,strict,issues,windows,target_containment,worker_completion_order:completion.order,worker_order_interpretation:'Parent-observed Worker exit and every terminate settlement must precede the owning test after-hook.end in that main-thread sequence. Completion after body quiescence is allowed when the hook owns cleanup; Worker own-thread trace absence is still governed by the unchanged strict audit.',scope:'target_file_only'};
}
