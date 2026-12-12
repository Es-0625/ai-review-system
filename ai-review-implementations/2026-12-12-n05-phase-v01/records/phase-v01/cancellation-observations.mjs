import fs from 'node:fs';
import {join} from 'node:path';
import {readTrace} from './trace-reader.mjs';
const HERE=import.meta.dirname,directory=join(HERE,'fixed-run-v01/traces');
const streams=fs.readdirSync(directory).filter(n=>n.endsWith('.jsonl')).map(n=>({name:n,...readTrace(join(directory,n))}));
const observations=[];
for(const stream of streams.filter(s=>s.rows[0]?.main_thread))for(const abort of stream.rows.filter(r=>r.stage==='test.signal_abort')){
 const rows=stream.rows.filter(r=>r.test_id===abort.test_id),enter=rows.find(r=>r.stage==='test.enter');
 const after=rows.filter(r=>r.stage==='worker.created'&&r.t_ms>abort.t_ms).map(created=>{
  const exit=rows.find(r=>r.stage==='worker.exit'&&r.meta.worker_thread_id===created.meta.worker_thread_id);
  return {worker_thread_id:created.meta.worker_thread_id,created_after_abort_ms:created.t_ms-abort.t_ms,exit_after_creation_ms:exit?exit.t_ms-created.t_ms:null,exit_observed:!!exit,internal_trace_present:streams.some(s=>s.rows[0]?.pid===created.pid&&s.rows[0]?.thread_id===created.meta.worker_thread_id)};
 });
 observations.push({case_id:abort.test_id,trace:stream.name,abort_after_enter_ms:abort.t_ms-enter.t_ms,workers_created_after_abort:after});
}
const result={schema_version:'N05-CANCEL-OBSERVATION-0.1',observations,after_abort_workers:observations.flatMap(r=>r.workers_created_after_abort).length,actual_model_calls:0,causal_claim:'The parent observed worker creation after test.signal_abort; internal Worker execution is unavailable when no stream exists. This does not establish model dispatch or a leak.',product_change:false};
fs.writeFileSync(join(HERE,'cancellation-observations.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({after_abort_workers:result.after_abort_workers,cases:observations.filter(r=>r.workers_created_after_abort.length)}));
