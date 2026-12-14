// Authored JSONL responder; fixed strings are protocol data, never model calls.
import fs from 'node:fs';
import {join} from 'node:path';
import {createInterface} from 'node:readline';
if(process.argv[2]!=='inflight')throw new Error('P2_FIXED_PROTOCOL_MODE_REQUIRED');
const artifacts=process.argv[3];
const emit=v=>process.stdout.write(JSON.stringify(v)+'\n');
createInterface({input:process.stdin}).on('line',line=>{
 const q=JSON.parse(line);
 if(q.method==='initialize')return emit({id:q.id,result:{userAgent:'authored-local-p2'}});
 if(q.method==='initialized')return;
 if(q.method==='config/read')return emit({id:q.id,result:{config:{mcp_servers:{}}}});
 if(q.method==='thread/start')return emit({id:q.id,result:{thread:{id:'authored-p2-thread'},model:'gpt-6.2-astra',reasoningEffort:'xhigh',serviceTier:'default'}});
 if(q.method==='turn/start'){
  fs.writeFileSync(join(artifacts,'fake-dispatch-observed.json'),JSON.stringify({evidence_origin:'actual_local_fake_server',pid:process.pid,method:q.method,dispatches:1,actual_model_calls:0})+'\n',{flag:'wx'});
  return emit({id:q.id,result:{turn:{id:'authored-p2-turn'}}});
 }
 throw new Error('P2_UNEXPECTED_LOCAL_METHOD');
});
