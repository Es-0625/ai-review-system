import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {EventEmitter} from 'node:events';
import {auditClockBrackets} from './exposure.mjs';
import {writeJSON} from './io.mjs';

// Observe a supplied child, without launching anything. This same collector is
// exercised by authored EventEmitter cases and by the fixed local Node child.
export async function recordClockChild(directory,nonce,child){
 const events=[],samples=[],protocolIssues=[];let exit=null,close=null,spawnError=null,pending=null,finishing=false,finished=false,terminalScheduled=false;
 const out=fs.openSync(path.join(directory,'clock-stdout.log'),'wx'),err=fs.openSync(path.join(directory,'clock-stderr.log'),'wx'),eventFd=fs.openSync(path.join(directory,'clock-events.jsonl'),'wx');
 const record=(event,detail={})=>{const row={event,monotonic_ns:process.hrtime.bigint().toString(),...detail};events.push(row);fs.writeSync(eventFd,JSON.stringify(row)+'\n');};
 let settleTerminal;const terminal=new Promise(resolve=>{settleTerminal=resolve;});
 const settle=()=>{if(!terminalScheduled){terminalScheduled=true;queueMicrotask(settleTerminal);}};
 const finish=()=>{
  pending=null;
  if(close){finishing=true;settle();return;}
  if(finishing)return;finishing=true;
  if(child.connected===true&&typeof child.disconnect==='function'){
   try{record('disconnect.request');child.disconnect();return;}
   catch(error){protocolIssues.push({code:'CLOCK_DISCONNECT_FAILED',error:{name:error.name,message:error.message,code:error.code??null}});}
  }
  settle();
 };
 const onError=(error,phase='child.error')=>{if(finished)return;spawnError={name:error.name,message:error.message,code:error.code??null,phase};record('error',{error:spawnError});finish();};
 const send=message=>{try{child.send(message,error=>{if(error)onError(error,'send.callback');});}catch(error){onError(error,'send.throw');}};
 const request=sequence=>{if(finishing)return;const sent=process.hrtime.bigint().toString();pending={sequence,sent};record('request',{sequence,sent_ns:sent});send({event:'clock.request',sequence,nonce});};
 const onSpawn=()=>{record('spawn',{child_pid:child.pid??null});request(1);};
 const onMessage=reply=>{
  if(finished)return;const received=process.hrtime.bigint().toString();record('reply',{received_ns:received,raw:reply});
  if(!pending||reply?.event!=='clock.reply'||reply.sequence!==pending.sequence){protocolIssues.push({code:'CLOCK_UNEXPECTED_REPLY'});finish();return;}
  if(reply.child_pid!==child.pid||reply.parent_pid!==process.pid)protocolIssues.push({code:'CLOCK_CHILD_IDENTITY_MISMATCH'});
  samples.push({nonce:reply.nonce,parent_pid:reply.parent_pid,child_pid:reply.child_pid,parent_send_ns:pending.sent,child_ns:reply.child_ns,parent_receive_ns:received});pending=null;
  if(samples.length<2)request(2);else send({event:'clock.finish'});
 };
 const onExit=(code,signal)=>{exit={code,signal};record('exit',exit);if(pending||samples.length<2||code!==0||signal)finish();};
 const onClose=(code,signal)=>{close={code,signal};record('close',close);finish();};
 const onStdout=bytes=>fs.writeSync(out,bytes),onStderr=bytes=>fs.writeSync(err,bytes);
 // All terminal listeners exist before the first spawn or request can settle.
 child.on('error',onError);child.on('exit',onExit);child.on('close',onClose);child.on('message',onMessage);child.on('spawn',onSpawn);child.stdout?.on('data',onStdout);child.stderr?.on('data',onStderr);
 let audit;
 try{await terminal;}
 finally{
  finished=true;child.removeListener('error',onError);child.removeListener('exit',onExit);child.removeListener('close',onClose);child.removeListener('message',onMessage);child.removeListener('spawn',onSpawn);child.stdout?.removeListener('data',onStdout);child.stderr?.removeListener('data',onStderr);
  fs.closeSync(out);fs.closeSync(err);fs.closeSync(eventFd);
  audit=auditClockBrackets({samples,nonce});audit.issues.push(...protocolIssues);
  if(spawnError||exit?.code!==0||exit?.signal||close?.code!==0||close?.signal)audit.issues.push({code:'CLOCK_CHILD_LIFECYCLE_INCOMPLETE',spawn_error:spawnError,exit,close});
  audit.complete=audit.complete&&audit.issues.length===0;audit={...audit,evidence_status:audit.complete?'complete':'unavailable',events,exit,close,spawn_error:spawnError,synthetic:true};
  writeJSON(path.join(directory,'clock-check.json'),audit);
 }
 return audit;
}

export async function calibrateClock(directory,nonce){
 let child;
 try{child=spawn(process.execPath,[path.join(import.meta.dirname,'clock-child.mjs')],{stdio:['ignore','pipe','pipe','ipc'],windowsHide:true});}
 catch(error){child=new EventEmitter();const result=recordClockChild(directory,nonce,child);queueMicrotask(()=>child.emit('error',error));return result;}
 return recordClockChild(directory,nonce,child);
}
