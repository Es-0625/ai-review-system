import fs from 'node:fs';
import path from 'node:path';
import {runMeaningComparison} from '../candidate/evaluation/comparison-runner.mjs';
import {readPath,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(path.join(root,p)));
const ready=read('records/live-readiness.json');if(ready.status!=='passed')throw new Error('Current live readiness not passed');
const options=read('live-config.json'),start={started_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',automatic_retries:0,planned:36,generation_calls:0,config:readPath(path.join(root,'live-config.json'),{roots:[root]}).descriptor,preflight:ready.preflight};
// Single-use launch marker: never retry a failed or partially dispatched evaluation.
fs.writeFileSync(path.join(root,'records/live-launch.json'),jsonBytes(start),{flag:'wx'});
const abort=new AbortController(),stop=()=>abort.abort();process.once('SIGINT',stop);process.once('SIGTERM',stop);
let result=null,error=null;
try{
 result=await runMeaningComparison({...options,signal:abort.signal,onEvent:({slot,event})=>{if(event?.type==='turn_started')console.log(JSON.stringify({event:'turn_started',slot:slot.slot_id}));}});
 fs.writeFileSync(path.join(root,'records/live-result-reference.json'),jsonBytes({result:result.artifact,report:result.comparison_report??null,status:result.status,actual_model_calls:result.actual_model_calls,user_final:result.user_final}),{flag:'wx'});
 console.log(JSON.stringify({status:result.status,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,artifact:result.artifact,user_final:result.user_final}));
 process.exitCode=result.status==='finished'?0:result.status==='on_hold'?3:4;
}catch(e){error={name:e.name,message:e.message};process.exitCode=2;console.error(JSON.stringify(error));}
finally{
 process.off('SIGINT',stop);process.off('SIGTERM',stop);
 fs.writeFileSync(path.join(root,'records/live-exit.json'),jsonBytes({...start,ended_at:new Date().toISOString(),exit_code:process.exitCode??0,abort_requested:abort.signal.aborted,error,status:result?.status??'controller_error',actual_model_calls:result?.actual_model_calls??null,result:result?.artifact??null}),{flag:'wx'});
}
