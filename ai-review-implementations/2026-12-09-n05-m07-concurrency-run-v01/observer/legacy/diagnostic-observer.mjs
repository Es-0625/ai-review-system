import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {spawn} from 'node:child_process';
export const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
export const stamp=()=>({wall_clock:new Date().toISOString(),monotonic_ns:process.hrtime.bigint().toString()});
export const writeJSON=(file,value)=>fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
export const errorInfo=error=>error?{name:error.name,message:error.message,code:error.code??null,errno:error.errno??null,syscall:error.syscall??null,stack:error.stack??null}:null;
const codes=code=>({code,code_signed32:Number.isInteger(code)?code|0:null,code_unsigned32:Number.isInteger(code)?code>>>0:null,code_hex32:Number.isInteger(code)?'0x'+(code>>>0).toString(16).padStart(8,'0'):null});

// These are the spawned node --test parent's events. A test-file child has a
// different PID; its exit metadata belongs to TAP wrappers and trace JSONL.
export async function observeChild({directory,cwd,argv,execPath=process.execPath,env=process.env}){
 fs.mkdirSync(directory);
 const eventFd=fs.openSync(path.join(directory,'events.jsonl'),'wx');
 const stdoutFd=fs.openSync(path.join(directory,'stdout.log'),'wx'),stderrFd=fs.openSync(path.join(directory,'stderr.log'),'wx');
 const result={schema_version:'M07-MONITOR-EXIT-OBSERVER-0.1',authority:false,product_test_proof:false,exec_path:execPath,node_version:process.version,cwd:path.resolve(cwd),argv:[...argv],observer_pid:process.pid,child_pid:null,platform:process.platform,arch:process.arch,events:[],spawn_error:null,exit:null,close:null,stdout:{bytes:0},stderr:{bytes:0}};
 const record=(event,detail={})=>{const row={event,...stamp(),...detail};result.events.push(row);fs.writeSync(eventFd,JSON.stringify(row)+'\n');return row;};
 record('spawn.request',{exec_path:execPath,argv,cwd:result.cwd});
 writeJSON(path.join(directory,'invocation.json'),{...result,environment:{inherited_node_options_present:Boolean(env.NODE_OPTIONS),inherited_node_options_sha256:env.NODE_OPTIONS?hash(env.NODE_OPTIONS):null,inherited_node_test_context_present:env.NODE_TEST_CONTEXT!==undefined,inherited_node_test_context_sha256:env.NODE_TEST_CONTEXT!==undefined?hash(env.NODE_TEST_CONTEXT):null,trace_directory:env.M07_MONITOR_EXIT_TRACE_DIR??null},stream_capture:'synchronous byte writes; no wallclock kill, retry, or force exit'});
 try{
  let child;
  try{child=spawn(execPath,argv,{cwd:result.cwd,env,stdio:['ignore','pipe','pipe'],windowsHide:true});result.child_pid=child.pid??null;}
  catch(error){result.spawn_error=errorInfo(error);record('spawn.throw',{error:result.spawn_error});}
  if(child){
   child.stdout.on('data',chunk=>{fs.writeSync(stdoutFd,chunk);result.stdout.bytes+=chunk.length;});
   child.stderr.on('data',chunk=>{fs.writeSync(stderrFd,chunk);result.stderr.bytes+=chunk.length;});
   child.once('spawn',()=>record('spawn',{child_pid:child.pid}));
   child.on('error',error=>{result.spawn_error=errorInfo(error);record('error',{error:result.spawn_error});});
   child.once('exit',(code,signal)=>{result.exit=record('exit',{...codes(code),signal});});
   await new Promise(resolve=>child.once('close',(code,signal)=>{result.close=record('close',{...codes(code),signal});resolve();}));
  }
  result.abnormal=Boolean(result.spawn_error||!result.exit||result.exit.code!==0||result.exit.signal||!result.close||result.close.code!==0||result.close.signal);
 }finally{fs.closeSync(stdoutFd);fs.closeSync(stderrFd);fs.closeSync(eventFd);}
 for(const stream of ['stdout','stderr'])result[stream].sha256=hash(fs.readFileSync(path.join(directory,stream+'.log')));
 writeJSON(path.join(directory,'result.json'),result);
 return result;
}

// Purposefully narrow TAP reader: named monitor tests and file-wrapper metadata.
// Raw TAP remains authoritative; no wrapper is counted as an individual test.
export function analyzeTap(text,expectedNames){
 const terminals=[],summary={};let current=null;
 for(const line of text.split(/\r?\n/)){
  const terminal=line.match(/^\s*(not ok|ok)\s+(\d+)(?:\s+-\s+)?(.*)$/);
  if(terminal){const parts=terminal[3].split(/\s+#\s+(?=SKIP|TODO)/i);current={ok:terminal[1]==='ok',number:Number(terminal[2]),name:parts[0].trim(),directive:parts[1]??null,raw_line:line,diagnostics:{}};terminals.push(current);continue;}
  const field=line.match(/^\s+(exitCode|signal|failureType|code):\s*(.*)$/);
  if(current&&field){const raw=field[2];current.diagnostics[field[1]]=raw==='~'||raw==='null'?null:/^-?\d+$/.test(raw)?Number(raw):raw.replace(/^['"]|['"]$/g,'');}
  const count=line.match(/^# (tests|suites|pass|fail|cancelled|skipped|todo|duration_ms) (\d+(?:\.\d+)?)$/);if(count)summary[count[1]]=Number(count[2]);
 }
 const selected=terminals.filter(t=>expectedNames.includes(t.name)),executed=selected.filter(t=>!t.directive);
 const missing=expectedNames.filter(name=>!executed.some(t=>t.name===name));
 const duplicates=expectedNames.filter(name=>executed.filter(t=>t.name===name).length>1);
 const wrappers=terminals.filter(t=>/(?:^|[\\/])m07-latency-monitor\.test\.mjs$/.test(t.name)).map(t=>({...t,exit_code:t.diagnostics.exitCode??null,exit_code_signed32:Number.isInteger(t.diagnostics.exitCode)?t.diagnostics.exitCode|0:null,exit_code_unsigned32:Number.isInteger(t.diagnostics.exitCode)?t.diagnostics.exitCode>>>0:null,exit_code_hex32:Number.isInteger(t.diagnostics.exitCode)?'0x'+(t.diagnostics.exitCode>>>0).toString(16).padStart(8,'0'):null,signal:t.diagnostics.signal??null}));
 return {individual:{expected_count:expectedNames.length,executed_terminal_count:executed.length,passed:executed.filter(t=>t.ok).length,failed:executed.filter(t=>!t.ok).length,missing,duplicates,complete:missing.length===0&&duplicates.length===0&&executed.length===expectedNames.length,terminals:selected},file_wrappers:wrappers,skipped_terminals:terminals.filter(t=>t.directive),unexpected_terminals:terminals.filter(t=>!expectedNames.includes(t.name)&&!wrappers.some(w=>w===t||w.raw_line===t.raw_line)),reporter_summary:summary};
}
