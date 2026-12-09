import fs from 'node:fs';
import path from 'node:path';
import {readLaunchConfig} from './synthetic-fixtures.mjs';
const config=readLaunchConfig();
const fd=fs.openSync(path.join(config.trace_directory,`process-${process.pid}-thread-0.jsonl`),'wx');let sequence=0;
export function mark(event,detail={}){fs.writeSync(fd,JSON.stringify({synthetic:true,event,pid:process.pid,parent_pid:process.ppid,cell_nonce:config.nonce,thread_id:0,is_main_thread:true,sequence:++sequence,wall_clock:new Date().toISOString(),monotonic_ns:process.hrtime.bigint().toString(),...detail})+'\n');}
mark('process.start');
process.on('uncaughtExceptionMonitor',(error,origin)=>mark('process.uncaughtExceptionMonitor',{origin,error:{name:error.name,message:error.message,stack:error.stack}}));
process.once('exit',code=>{mark('process.exit',{code});fs.closeSync(fd);});
