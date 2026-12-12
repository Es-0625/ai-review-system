import fs from 'node:fs';import {join} from 'node:path';
const safe=(key,value)=>value instanceof Error?{name:value.name,message:value.message,code:value.code,failureType:value.failureType,cause:value.cause}:typeof value==='bigint'?String(value):value;
export default async function* reporter(source){
 let seq=0;const base={run_id:process.env.N05_ACCEPTANCE_RUN_ID,shard_id:process.env.N05_COLLECT_SHARD_ID,bindings_sha256:process.env.N05_COLLECT_BINDINGS_SHA,pid:process.pid};
 yield JSON.stringify({...base,seq:++seq,type:'collector:start'})+'\n';
 for await(const event of source){
  yield JSON.stringify({...base,seq:++seq,type:event.type,data:event.data},safe)+'\n';
  if(event.type==='test:summary'&&!event.data.file)fs.appendFileSync(join(process.env.N05_COLLECT_DIR,'control.jsonl'),JSON.stringify({event:'terminal_summary',...base})+'\n');
 }
 yield JSON.stringify({...base,seq:++seq,type:'collector:end'})+'\n';
}
