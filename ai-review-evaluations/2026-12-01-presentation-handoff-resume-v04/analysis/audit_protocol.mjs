import {readFile,readdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {prohibitedAppServerEvent} from '../candidate/transport/appserver.mjs';
const root=fileURLToPath(new URL('..',import.meta.url));
const read=async p=>JSON.parse(await readFile(p));
const hash=b=>createHash('sha256').update(b).digest('hex');
const lines=async p=>(await readFile(p,'utf8')).split(/\r?\n/).filter(x=>x.trim()).map(x=>JSON.parse(x));
const rows=[];
for(const slot of await readdir(path.join(root,'execution/slots'))){
 const folder=path.join(root,'execution/slots',slot);
 for(const name of (await readdir(folder)).filter(x=>x.startsWith('transport-'))){
  const f=path.join(folder,name),t=await read(path.join(f,'transport.json'));
  const row={slot,turn_directory:name,status:t.status,passed:false};
  try{
   const sent=await lines(path.join(f,'stdin.raw.jsonl')),received=await lines(path.join(f,'stdout.raw.jsonl'));
   const threads=sent.filter(x=>x.method==='thread/start'),turns=sent.filter(x=>x.method==='turn/start');
   assert.equal(threads.length,1);assert.equal(turns.length,1);assert.ok(!received.some(prohibitedAppServerEvent));
   const params=await read(path.join(f,'thread-params.json'));assert.deepEqual(threads[0].params,params);
   assert.equal(params.ephemeral,true);assert.equal(params.sandbox,'read-only');assert.deepEqual(params.dynamicTools,[]);
   assert.equal(params.model,'gpt-6.2-astra');assert.equal(params.serviceTier,'default');
   assert.equal(turns[0].params.effort,'xhigh');assert.equal(turns[0].params.model,'gpt-6.2-astra');assert.equal(turns[0].params.serviceTier,'default');
   const input=await readFile(path.join(f,'input.raw.json'));assert.deepEqual(turns[0].params.input,[{type:'text',text:input.toString('utf8'),text_elements:[]}]);
   const finals=received.filter(x=>x.method==='item/completed'&&x.params?.item?.type==='agentMessage'&&x.params.item.phase!=='commentary');
   const completes=received.filter(x=>x.method==='turn/completed');assert.equal(completes.length,1);assert.equal(completes[0].params.turn.status,t.status);
   if(t.output_present){assert.equal(finals.length,1);const output=await readFile(path.join(f,'output.raw.json'));assert.equal(hash(output),t.output_sha256);assert.deepEqual(Buffer.from(finals[0].params.item.text),output);}
   else{assert.equal(finals.length,0);assert.ok(!received.some(x=>x.method==='item/agentMessage/delta'&&x.params?.delta));assert.deepEqual(t.completed_response_ids,[]);assert.equal(completes[0].params.turn.error?.message,t.error);}
   row.thread_starts=threads.length;row.turn_starts=turns.length;row.completed_final_outputs=finals.length;row.passed=true;
  }catch(e){row.error=e.message;}
  rows.push(row);
 }
}
const result={date:'2026-12-01',status:rows.every(x=>x.passed)?'passed':'failed',transports:rows.length,thread_starts:rows.reduce((n,x)=>n+(x.thread_starts??0),0),turn_starts:rows.reduce((n,x)=>n+(x.turn_starts??0),0),outputs:rows.reduce((n,x)=>n+(x.completed_final_outputs??0),0),server_internal_retry_count:'not_proven_by_this_audit',rows};
await writeFile(path.join(root,'records/current-protocol-audit.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({...result,rows:rows.filter(x=>!x.passed)}));if(result.status!=='passed')process.exitCode=1;

