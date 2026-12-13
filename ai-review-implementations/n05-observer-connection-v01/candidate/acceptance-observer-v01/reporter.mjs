import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {readReporterIntent,requireValue,hash,put} from './contract.mjs';
const root=resolve(import.meta.dirname,'../..');
const {scope,intent,intent_sha256}=readReporterIntent(root);
// Load the original observer before reporting readiness. Do not emit the
// outer collector's terminal_summary control signal from a nested runner.
await import('../acceptance-v02/observe.mjs');
const first=JSON.parse(fs.readFileSync(join(scope.directory,'context-'+process.pid+'-0.jsonl'),'utf8').split('\n')[0]);
requireValue(first.event==='context_start'&&first.main_thread===true&&first.pid===process.pid&&first.parent_pid===process.ppid&&first.run_id===scope.identity.run_id&&first.bindings_sha256===scope.identity.bindings_sha256,'NESTED_OBSERVER_NOT_READY','Matching observer context must exist before reporter readiness');
const base={id:intent.id,identity:scope.identity,intent_sha256,pid:process.pid,parent_pid:process.ppid};
put(join(scope.directory,intent.id+'-ready.json'),{schema_version:'N05-NESTED-READY-0.1',...base,observer_ready:true,observer_start_sha256:hash(JSON.stringify(first)),modules:intent.modules});
const safe=(key,value)=>value instanceof Error?{name:value.name,message:value.message,code:value.code,failureType:value.failureType}:typeof value==='bigint'?String(value):value;
export default async function* reporter(source){
 let seq=0;yield JSON.stringify({...base,seq:++seq,type:'nested:start'})+'\n';
 for await(const event of source)yield JSON.stringify({...base,seq:++seq,type:event.type,data:event.data},safe)+'\n';
 yield JSON.stringify({...base,seq:++seq,type:'nested:end'})+'\n';
}
